#!/usr/bin/env python3
"""Validate MBLEx study content in data/.

Standard library only, so it runs anywhere Python 3.9+ is installed.

Errors (exit 1): broken structure, duplicate ids, bad answer index,
unknown source ids, weights not totalling 100, missing or malformed
diagrams, diagram references or highlights that don't exist.
Warnings (exit 0): items still marked needs-source, near-duplicate text.

Usage:
    python3 scripts/validate.py            # full report
    python3 scripts/validate.py --strict   # treat warnings as errors
"""
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
STATUSES = {"needs-source", "draft", "reviewed", "retired"}
errors, warnings = [], []


def err(msg):
    errors.append(msg)


def warn(msg):
    warnings.append(msg)


def load(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        err(f"{path.relative_to(ROOT)}: invalid JSON ({e})")
        return None


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def check_sources(where, item, source_ids):
    srcs = item.get("sources")
    if not isinstance(srcs, list):
        err(f"{where}: 'sources' must be a list")
        return
    for s in srcs:
        if not isinstance(s, dict) or "id" not in s:
            err(f"{where}: each source must be an object with an 'id'")
        elif s["id"] not in source_ids:
            err(f"{where}: unknown source id '{s['id']}' (add it to data/sources.json)")
    status = item.get("status")
    if status not in STATUSES:
        err(f"{where}: status '{status}' must be one of {sorted(STATUSES)}")
    if status in ("draft", "reviewed") and not srcs:
        err(f"{where}: status '{status}' needs at least one source")
    if status == "needs-source":
        warn(f"{where}: needs a source")


ACTIVE_SVG_TAGS = {"script", "foreignobject", "iframe", "object", "embed", "handler", "listener"}


def check_svg_safe(where, root):
    """The app inlines diagram SVGs into the page, so reject anything that can run code or load from elsewhere."""
    for el in root.iter():
        tag = el.tag.rsplit("}", 1)[-1].lower() if isinstance(el.tag, str) else ""
        if tag in ACTIVE_SVG_TAGS:
            err(f"{where}: <{tag}> is not allowed in a diagram SVG")
        for name, value in el.attrib.items():
            local = name.rsplit("}", 1)[-1].lower()
            if local.startswith("on"):
                err(f"{where}: event attribute '{local}' is not allowed in a diagram SVG")
            elif local == "href" and not value.startswith(("#", "data/images/", "data:image/")):
                err(f"{where}: href must be #id, data/images/... or a data:image URI (got '{value[:40]}')")
            elif "javascript:" in value.lower().replace(" ", ""):
                err(f"{where}: 'javascript:' is not allowed in a diagram SVG")


def check_diagrams(source_ids):
    """Check data/diagrams.json and each SVG it names. Returns {id: set(labels)}."""
    path = DATA / "diagrams.json"
    if not path.exists():
        return {}
    reg = load(path) or {"diagrams": []}
    out = {}
    for d in reg.get("diagrams", []):
        did = d.get("id", "?")
        where = f"diagrams.json {did}"
        for k in ("id", "area", "title", "file", "alt", "credit", "sources"):
            if k not in d:
                err(f"{where}: missing '{k}'")
        if did in out:
            err(f"{where}: duplicate diagram id")
        if not re.fullmatch(r"[a-z]+-[a-z0-9-]+", str(did)) or not str(did).startswith(f"{d.get('area')}-"):
            err(f"{where}: id should start with its area, e.g. kin-planes")
        for s in d.get("sources", []):
            if s.get("id") not in source_ids:
                err(f"{where}: unknown source id '{s.get('id')}'")
        f = DATA / d.get("file", "")
        labels = set()
        if not f.is_file():
            err(f"{where}: file {d.get('file')} not found")
        elif f.suffix == ".svg":
            try:
                root = ET.parse(f).getroot()
            except ET.ParseError as e:
                err(f"{where}: SVG is not well-formed ({e})")
            else:
                if not root.get("viewBox"):
                    err(f"{where}: SVG needs a viewBox")
                check_svg_safe(where, root)
                for g in root.iter("{http://www.w3.org/2000/svg}g"):
                    if "lbl" in (g.get("class") or "").split():
                        lab = g.get("data-label")
                        if not lab:
                            err(f"{where}: label group without data-label")
                        elif lab in labels:
                            err(f"{where}: duplicate label '{lab}'")
                        labels.add(lab)
                for el in root.iter("{http://www.w3.org/2000/svg}image"):
                    href = el.get("href") or el.get("{http://www.w3.org/1999/xlink}href") or ""
                    if href.startswith("data/images/") and not (ROOT / href).is_file():
                        err(f"{where}: image {href} not found")
                    elif not href.startswith(("data/images/", "data:image/")):
                        err(f"{where}: image href must be data/images/... or a data:image URI (got '{href[:40]}')")
                steps = d.get("steps")
                if steps is not None:
                    if not (isinstance(steps, list) and 2 <= len(steps) <= 8 and all(isinstance(x, str) and x.strip() for x in steps)):
                        err(f"{where}: 'steps' must be 2 to 8 non-empty captions")
                    elif "an" not in (root.get("class") or "").split():
                        err(f"{where}: animated diagram SVG needs class=\"an ...\" on the root")
                if not labels:
                    warn(f"{where}: no labels, so it can't be used for a label quiz")
        out[did] = labels
    return out


def check_diagram_ref(where, item, diagrams):
    ref, hl = item.get("diagram"), item.get("highlight")
    if ref is None:
        if hl is not None:
            err(f"{where}: 'highlight' needs a 'diagram'")
        return
    if ref not in diagrams:
        err(f"{where}: unknown diagram '{ref}' (add it to data/diagrams.json)")
    elif hl is not None and hl not in diagrams[ref]:
        err(f"{where}: highlight '{hl}' is not a label in diagram '{ref}'")


def check_rationales(index):
    """data/rationales/<area>.json: why each wrong option is wrong, keyed by question id and option text.

    They inherit the question's sources. A key that no longer matches an option (the option was
    reworded) is an error, so a rationale can never sit beside the wrong option.
    """
    rdir = DATA / "rationales"
    if not rdir.exists():
        return
    known = {a["id"] for a in index["areas"]}
    for f in sorted(rdir.glob("*.json")):
        rel = f.relative_to(ROOT)
        if f.stem not in known:
            err(f"{rel}: no area with id '{f.stem}'")
            continue
        r = load(f)
        area = load(DATA / next(a["file"] for a in index["areas"] if a["id"] == f.stem))
        if r is None or area is None:
            continue
        if set(r) - {"area", "rationales"} or r.get("area") != f.stem:
            err(f"{rel}: expected keys 'area' (= '{f.stem}') and 'rationales'")
        qs = {q["id"]: q for q in area.get("questions", [])}
        seen = set()
        for i, e in enumerate(r.get("rationales", [])):
            qid = e.get("id", f"#{i}")
            where = f"{rel} {qid}"
            if set(e) - {"id", "why", "author", "reviewedBy"}:
                err(f"{where}: unexpected keys {sorted(set(e) - {'id', 'why', 'author', 'reviewedBy'})}")
            if qid in seen:
                err(f"{where}: duplicate entry")
            seen.add(qid)
            q = qs.get(qid)
            if not q:
                err(f"{where}: no such question in {area.get('id')}")
                continue
            why = e.get("why")
            if not isinstance(why, dict) or not why:
                err(f"{where}: 'why' must map option text to a reason")
                continue
            opts = q.get("options", [])
            correct = opts[q["answer"]] if isinstance(q.get("answer"), int) and 0 <= q["answer"] < len(opts) else None
            for opt, reason in why.items():
                if opt not in opts:
                    err(f"{where}: option '{opt}' not found (was the option reworded?)")
                elif opt == correct:
                    err(f"{where}: the correct option is explained by 'explanation', not here")
                if not isinstance(reason, str) or not reason.strip():
                    err(f"{where}: empty reason for '{opt}'")
                elif re.search(r"<[a-zA-Z/!]", reason):
                    err(f"{where}: plain text only, no markup")
            if not e.get("author"):
                err(f"{where}: author is required")
            gaps = [o for o in opts if o != correct and o not in why]
            if gaps and q.get("status") != "retired":
                warn(f"{where}: no reason for {len(gaps)} wrong option(s)")
        # a question without rationales shows no "Why not" notes after answering, unlike the rest of the bank
        bare = [qid for qid, q in qs.items() if qid not in seen and q.get("status") != "retired"]
        if bare:
            warn(f"{rel}: {len(bare)} question(s) have no option rationales: {', '.join(bare[:8])}{'…' if len(bare) > 8 else ''}")


def main():
    strict = "--strict" in sys.argv
    sources = load(DATA / "sources.json") or {"sources": []}
    source_ids = set()
    for s in sources["sources"]:
        for k in ("id", "title", "url", "tier", "accessed"):
            if k not in s:
                err(f"sources.json: source {s.get('id', '?')} missing '{k}'")
        if s.get("id") in source_ids:
            err(f"sources.json: duplicate source id {s['id']}")
        source_ids.add(s.get("id"))

    diagrams = check_diagrams(source_ids)

    index = load(DATA / "areas.json")
    if not index:
        return finish(strict)
    total = sum(a["weight"] for a in index["areas"])
    if total != 100:
        err(f"areas.json: weights total {total}, expected 100")

    seen_ids, seen_text = set(), {}
    counts = {"topics": 0, "facts": 0, "flashcards": 0, "questions": 0}
    for area in index["areas"]:
        path = DATA / area["file"]
        if not path.exists():
            err(f"areas.json: {area['id']} points to missing file {area['file']}")
            continue
        d = load(path)
        if d is None:
            continue
        rel = path.relative_to(ROOT)
        if d.get("id") != area["id"]:
            err(f"{rel}: id '{d.get('id')}' does not match areas.json '{area['id']}'")
        extra = set(d) - {"id", "topics", "facts", "flashcards", "questions"}
        if extra:
            err(f"{rel}: unexpected keys {sorted(extra)}")
        prefixes = {"topics": "t", "facts": "f", "flashcards": "c", "questions": "q"}
        for kind, letter in prefixes.items():
            for i, item in enumerate(d.get(kind, [])):
                iid = item.get("id", f"#{i}")
                where = f"{rel} {iid}"
                if not re.fullmatch(rf"{area['id']}-{letter}\d+", str(iid)):
                    err(f"{where}: id should look like {area['id']}-{letter}NNN")
                if iid in seen_ids:
                    err(f"{where}: duplicate id")
                seen_ids.add(iid)
                check_sources(where, item, source_ids)
                if item.get("status") != "retired":
                    counts[kind] += 1
                check_diagram_ref(where, item, diagrams)
                if kind == "topics":
                    text = item.get("title", "")
                    body = item.get("body")
                    if not item.get("title") or not isinstance(body, list) or not body or not all(isinstance(b, str) and b.strip() for b in body):
                        err(f"{where}: topics need a title and a non-empty body list of strings")
                elif kind == "facts":
                    text = item.get("text", "")
                elif kind == "flashcards":
                    text = item.get("front", "")
                    if not item.get("front") or not item.get("back"):
                        err(f"{where}: front and back are required")
                else:
                    text = item.get("stem", "")
                    opts = item.get("options", [])
                    if not 3 <= len(opts) <= 4:
                        err(f"{where}: needs 3 or 4 options (MBLEx uses both)")
                    if len(set(map(norm, opts))) != len(opts):
                        err(f"{where}: duplicate options")
                    ans = item.get("answer")
                    if not isinstance(ans, int) or not 0 <= ans < len(opts):
                        err(f"{where}: answer index {ans} out of range")
                    if not item.get("explanation"):
                        err(f"{where}: explanation is required")
                    if any(o.lower() in ("all of the above", "none of the above") for o in opts):
                        warn(f"{where}: avoid 'all/none of the above' (MBLEx style)")
                key = (kind, norm(text))
                if key in seen_text:
                    warn(f"{where}: same text as {seen_text[key]}")
                seen_text[key] = iid

    check_rationales(index)

    plan = load(DATA / "study-plan.json")
    if plan:
        for p in plan.get("phases", []):
            for k in ("label", "start", "end", "focus", "tasks"):
                if k not in p:
                    err(f"study-plan.json: phase missing '{k}'")

    import atlas_check  # scripts/atlas_check.py
    atlas = atlas_check.check(ROOT, DATA, source_ids, check_sources, err, warn)

    import changelog  # scripts/changelog.py: changes/*.md fragments
    for problem in changelog.check():
        err(f"changelog fragment {problem}")

    print(f"Content: {counts['topics']} topics, {counts['facts']} facts, {counts['flashcards']} flashcards, "
          f"{counts['questions']} questions, {len(diagrams)} diagrams, {len(source_ids)} sources; {atlas}")
    return finish(strict)


def finish(strict):
    needs = [w for w in warnings if w.endswith("needs a source")]
    other = [w for w in warnings if not w.endswith("needs a source")]
    for w in other:
        print(f"WARN  {w}")
    if needs:
        print(f"WARN  {len(needs)} items still marked needs-source "
              "(see docs/dual-model-workflow.md to source them)")
    for e in errors:
        print(f"ERROR {e}")
    failed = bool(errors) or (strict and warnings)
    print("FAILED" if failed else "OK")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
