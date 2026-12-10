#!/usr/bin/env python3
"""Validate MBLEx study content in data/.

Standard library only, so it runs anywhere Python 3.9+ is installed.

Errors (exit 1): broken structure, duplicate ids, bad answer index,
unknown source ids, weights not totalling 100.
Warnings (exit 0): items still marked needs-source, near-duplicate text.

Usage:
    python3 scripts/validate.py            # full report
    python3 scripts/validate.py --strict   # treat warnings as errors
"""
import json
import re
import sys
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

    index = load(DATA / "areas.json")
    if not index:
        return finish(strict)
    total = sum(a["weight"] for a in index["areas"])
    if total != 100:
        err(f"areas.json: weights total {total}, expected 100")

    seen_ids, seen_text = set(), {}
    counts = {"facts": 0, "flashcards": 0, "questions": 0}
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
        extra = set(d) - {"id", "facts", "flashcards", "questions"}
        if extra:
            err(f"{rel}: unexpected keys {sorted(extra)}")
        prefixes = {"facts": "f", "flashcards": "c", "questions": "q"}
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
                if kind == "facts":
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

    plan = load(DATA / "study-plan.json")
    if plan:
        for p in plan.get("phases", []):
            for k in ("label", "start", "end", "focus", "tasks"):
                if k not in p:
                    err(f"study-plan.json: phase missing '{k}'")

    print(f"Content: {counts['facts']} facts, {counts['flashcards']} flashcards, "
          f"{counts['questions']} questions, {len(source_ids)} sources")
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
