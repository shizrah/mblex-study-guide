#!/usr/bin/env python3
"""Pick the next piece of work for each study-guide agent (see docs/agents/).

Standard library only. Reads data/, research/ and docs/agents/; changes nothing.

Usage:
    python3 scripts/agent_queue.py status              # one line per agent
    python3 scripts/agent_queue.py writer [--json]     # merged research notes to apply
    python3 scripts/agent_queue.py reviewer [--json]   # next batch of unreviewed drafts
    python3 scripts/agent_queue.py illustrator [--json]
    python3 scripts/agent_queue.py builder [--json]
    python3 scripts/agent_queue.py freshness [--json]
    python3 scripts/agent_queue.py researcher [--json] # same as research_queue.py --json

Add --skip-area <id> (repeatable) to leave out areas that another open PR is
already editing.
"""
import json
import re
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import research_queue as rq  # noqa: E402

ROOT = rq.ROOT
DATA, RESEARCH, AGENTS = ROOT / "data", ROOT / "research", ROOT / "docs" / "agents"
BATCH = 20


def areas():
    return sorted(rq.load(DATA / "areas.json")["areas"], key=lambda a: -a["weight"])


def writer(skip):
    """Research notes marked 'Status: new', oldest first, outside skipped areas."""
    ids = {a["id"] for a in areas()}
    out = [n for n in rq.notes()
           if n["status"] == "new" and n["area"] in ids and n["area"] not in skip]
    return sorted(out, key=lambda n: n["slug"])


def reviewer(skip):
    """The area with the most weighted unreviewed drafts, and its next batch."""
    best = None
    for a in areas():
        if a["id"] in skip:
            continue
        d = rq.load(DATA / a["file"])
        items = [{"kind": k, "id": i["id"], "author": i.get("author", "?")}
                 for k in ("questions", "flashcards", "facts", "topics")
                 for i in d.get(k, []) if i.get("status") == "draft"]
        score = len(items) * a["weight"]
        if items and (best is None or score > best["score"]):
            best = {"area": a["id"], "score": score, "remaining": len(items), "batch": items[:BATCH]}
    return best


def illustrator(skip):
    """Backlog diagrams not yet in data/diagrams.json, in backlog order."""
    have = {d["id"] for d in rq.load(DATA / "diagrams.json").get("diagrams", [])}
    titles = {d.get("title", "").lower() for d in rq.load(DATA / "diagrams.json").get("diagrams", [])}
    items = rq.load(AGENTS / "visual-backlog.json")["items"]
    return [i for i in items if i["id"] not in have and i["title"].lower() not in titles
            and i["area"] not in skip]


def builder(_skip):
    """Unchecked items in docs/agents/app-backlog.md, in order."""
    text = (AGENTS / "app-backlog.md").read_text(encoding="utf-8")
    return [m.group(1).strip() for m in re.finditer(r"^- \[ \] (.+)$", text, re.M)]


def freshness(_skip):
    """Exam-facts recheck and stale sources, from the research queue rules."""
    r = rq.build(date.today())
    return [t for t in r["tasks"] if t["kind"] in ("exam-facts", "stale-sources")]


def researcher(skip):
    r = rq.build(date.today())
    return [t for t in r["tasks"] if t["area"] not in skip]


AGENT_FUNCS = {"researcher": researcher, "writer": writer, "reviewer": reviewer,
               "illustrator": illustrator, "builder": builder, "freshness": freshness}


def summary(name, res):
    if not res:
        return "nothing to do"
    if name == "reviewer":
        return f"{res['area']}: {len(res['batch'])} of {res['remaining']} unreviewed drafts"
    first = res[0]
    if isinstance(first, str):
        label = first
    else:
        label = first.get("path") or first.get("title") or first.get("topic")
        label = f"{first.get('area', '')} {label}".strip()
    return f"{len(res)} waiting; next: {label}"


def main(argv):
    if not argv or argv[0] not in list(AGENT_FUNCS) + ["status"]:
        print(__doc__)
        sys.exit(2)
    skip = {argv[i + 1] for i, a in enumerate(argv) if a == "--skip-area" and i + 1 < len(argv)}
    if argv[0] == "status":
        for name, fn in AGENT_FUNCS.items():
            print(f"{name:12} {summary(name, fn(skip))}")
        return
    res = AGENT_FUNCS[argv[0]](skip)
    if "--json" in argv:
        print(json.dumps(res, indent=2))
    else:
        print(summary(argv[0], res))


if __name__ == "__main__":
    main(sys.argv[1:])
