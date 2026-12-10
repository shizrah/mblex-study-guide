#!/usr/bin/env python3
"""Readable summary of what a pull request changes in the study content.

Compares the JSON in data/ between two git refs and prints Markdown, for
example "+14 questions in eth, 5 reworded, 2 sources changed", with a table per
area and a warning for every question whose correct answer changed.

Usage:
    python3 scripts/content_diff.py origin/main            # base..HEAD
    python3 scripts/content_diff.py BASE HEAD > summary.md

The PR workflow (.github/workflows/content-diff.yml) posts this as one comment
on the PR and updates it on each push.
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KINDS = [("questions", "questions"), ("flashcards", "flashcards"), ("facts", "facts"), ("topics", "study notes")]
TEXT = {"stem", "options", "explanation", "front", "back", "text", "title", "body"}
MARKER = "<!-- content-diff -->"


def show(ref, path):
    """JSON at ref:path, or None if the file is missing there."""
    r = subprocess.run(["git", "show", f"{ref}:{path}"], cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        return None
    try:
        return json.loads(r.stdout)
    except json.JSONDecodeError:
        return {"_unparsable": True}


def changed_files(base, head):
    r = subprocess.run(["git", "diff", "--name-only", f"{base}...{head}"], cwd=ROOT,
                       capture_output=True, text=True, check=True)
    return [f for f in r.stdout.splitlines() if f]


def by_id(items):
    return {o["id"]: o for o in items or [] if isinstance(o, dict) and "id" in o}


def live(o):
    return o is not None and o.get("status") != "retired"


def src_ids(o):
    return sorted(s.get("id", "") if isinstance(s, dict) else str(s) for s in o.get("sources", []))


def correct(q):
    try:
        return q["options"][q["answer"]]
    except (KeyError, IndexError, TypeError):
        return None


def diff_items(old, new):
    old, new = by_id(old), by_id(new)
    r = {"added": [], "retired": [], "reworded": [], "sources": [], "status": {}, "answer": []}
    for i in sorted(set(old) | set(new)):
        a, b = old.get(i), new.get(i)
        if not live(a) and live(b):
            r["added"].append(i)
            continue
        if live(a) and not live(b):
            r["retired"].append(i)
            continue
        if not (live(a) and live(b)):
            continue
        if any(a.get(k) != b.get(k) for k in TEXT):
            r["reworded"].append(i)
        if src_ids(a) != src_ids(b):
            r["sources"].append(i)
        if a.get("status") != b.get("status"):
            key = f"{a.get('status', '?')} → {b.get('status', '?')}"
            r["status"].setdefault(key, []).append(i)
        if "answer" in b and correct(a) != correct(b):
            r["answer"].append((i, correct(a), correct(b)))
    return r


def short(ids, n=6):
    ids = list(ids)
    return ", ".join(f"`{i}`" for i in ids[:n]) + (f" and {len(ids) - n} more" if len(ids) > n else "")


def summarise(base, head):
    files = changed_files(base, head)
    data_files = [f for f in files if f.startswith("data/")]
    areas_new = show(head, "data/areas.json") or {"areas": []}
    areas_old = show(base, "data/areas.json") or {"areas": []}
    area_files = {a["id"]: a["file"] for a in areas_old.get("areas", []) + areas_new.get("areas", [])}

    headline, sections, warnings = [], [], []
    rows = []
    totals = {"reworded": 0, "sources": 0, "retired": 0}
    for aid, f in area_files.items():
        path = f"data/{f}"
        if path not in data_files:
            continue
        old, new = show(base, path) or {}, show(head, path) or {}
        if new.get("_unparsable"):
            warnings.append(f"`{path}` is not valid JSON on this branch.")
            continue
        detail, plus = [], []
        for key, label in KINDS:
            d = diff_items(old.get(key), new.get(key))
            if d["added"]:
                plus.append(f"+{len(d['added'])} {label}")
            totals["reworded"] += len(d["reworded"])
            totals["sources"] += len(d["sources"])
            totals["retired"] += len(d["retired"])
            cells = [str(len(d["added"]) or ""), str(len(d["reworded"]) or ""), str(len(d["sources"]) or ""),
                     str(len(d["retired"]) or ""),
                     "; ".join(f"{k}: {len(v)}" for k, v in sorted(d["status"].items()))]
            if any(cells):
                rows.append(f"| {aid} | {label} | " + " | ".join(cells) + " |")
            if d["added"]:
                detail.append(f"- New {label}: {short(d['added'])}")
            if d["reworded"]:
                detail.append(f"- Reworded {label}: {short(d['reworded'])}")
            if d["retired"]:
                detail.append(f"- Retired {label}: {short(d['retired'])}")
            for i, a, b in d["answer"]:
                warnings.append(f"`{i}`: correct answer changed from “{a}” to “{b}”.")
        if plus:
            headline.append(f"{aid} " + " ".join(plus).replace(", +", " +"))
        if detail:
            sections.append(f"<details><summary>{aid}</summary>\n\n" + "\n".join(detail) + "\n\n</details>")

    if totals["reworded"]:
        headline.append(f"{totals['reworded']} reworded")
    if totals["retired"]:
        headline.append(f"{totals['retired']} retired")
    if totals["sources"]:
        headline.append(f"{totals['sources']} items with changed sources")

    # source registry
    if "data/sources.json" in data_files:
        o = {s["id"]: s for s in (show(base, "data/sources.json") or {}).get("sources", [])}
        n = {s["id"]: s for s in (show(head, "data/sources.json") or {}).get("sources", [])}
        added = [i for i in n if i not in o]
        removed = [i for i in o if i not in n]
        moved = [i for i in n if i in o and n[i].get("url") != o[i].get("url")]
        parts = [f"+{len(added)} sources" if added else "", f"{len(moved)} source URLs changed" if moved else "",
                 f"{len(removed)} sources removed" if removed else ""]
        headline += [p for p in parts if p]
        lines = []
        for i in added:
            lines.append(f"- Added `{i}`: {n[i].get('title', '')} ({n[i].get('publisher', '')})")
        for i in moved:
            lines.append(f"- URL changed for `{i}`: {o[i].get('url')} → {n[i].get('url')}")
        for i in removed:
            lines.append(f"- Removed `{i}`")
        if lines:
            sections.append("<details><summary>Sources</summary>\n\n" + "\n".join(lines[:40]) + "\n\n</details>")

    # diagrams
    if "data/diagrams.json" in data_files or any(f.startswith("data/diagrams/") for f in data_files):
        o = by_id((show(base, "data/diagrams.json") or {}).get("diagrams"))
        n = by_id((show(head, "data/diagrams.json") or {}).get("diagrams"))
        added = [i for i in n if i not in o]
        redrawn = sorted({Path(f).stem for f in data_files if f.startswith("data/diagrams/") and f.endswith(".svg")}
                         - set(added))
        if added:
            headline.append(f"+{len(added)} diagrams")
        if redrawn:
            headline.append(f"{len(redrawn)} diagrams redrawn")
        if added or redrawn:
            sections.append("<details><summary>Diagrams</summary>\n\n"
                            + (f"- New: {short(added, 20)}\n" if added else "")
                            + (f"- Changed art: {short(redrawn, 20)}\n" if redrawn else "") + "\n</details>")

    # atlas
    for f in [f for f in data_files if f.startswith("data/atlas/") and f.endswith(".json")]:
        name = Path(f).stem
        if name in ("index", "plates"):
            if name == "plates":
                headline.append("atlas plates changed")
            continue
        d = diff_items((show(base, f) or {}).get("items"), (show(head, f) or {}).get("items"))
        bits = [f"+{len(d['added'])}" if d["added"] else "", f"{len(d['reworded'])} edited" if d["reworded"] else ""]
        bits = [b for b in bits if b]
        if bits:
            headline.append(f"atlas {name} " + ", ".join(bits))

    research = [f for f in files if f.startswith("research/") and f.endswith(".md")
                and Path(f).name not in ("README.md", "_template.md")]
    if research:
        headline.append(f"{len(research)} research notes")
    app = [f for f in files if f == "index.html" or f.startswith("assets/")]
    if app:
        headline.append(f"app code ({len(app)} files)")

    out = [MARKER, "### Content changes", ""]
    out.append("**" + (", ".join(headline) if headline else "No study-content changes") + ".**")
    if warnings:
        out += ["", "> [!WARNING]", "> Check these before merging:"] + [f"> - {w}" for w in warnings[:20]]
    if rows:
        out += ["", "| Area | Kind | New | Reworded | Sources changed | Retired | Status changes |",
                "|---|---|---|---|---|---|---|"] + rows
    if sections:
        out += [""] + sections
    out += ["", f"<sub>Compared `{base[:12]}` with `{head[:12]}` by `scripts/content_diff.py`.</sub>"]
    return "\n".join(out)


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    base = argv[1]
    head = argv[2] if len(argv) > 2 else "HEAD"
    print(summarise(base, head))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
