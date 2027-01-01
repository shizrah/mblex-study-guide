#!/usr/bin/env python3
"""Work out what the research agent should research next.

Reads data/ and research/ (standard library only) and prints a ranked
queue of gaps, highest priority first:

  1. Items still marked needs-source.
  2. Exam facts due for a recheck against FSMTB (areas.json "checked").
  3. Stale sources (accessed date older than research/targets.json allows).
  4. Uncovered topics in areas furthest below their question/flashcard
     targets, weighted by exam weight.
  5. Drafts no model has reviewed yet (counts only; the review itself is
     a separate step).

Research notes still marked "Status: new" are listed as waiting to be
applied; their topics are not offered again.

Usage:
    python3 scripts/research_queue.py           # Markdown report
    python3 scripts/research_queue.py --json    # machine-readable
    python3 scripts/research_queue.py --next    # just the top task, one line
    python3 scripts/research_queue.py --today 2026-12-10   # pin the date (tests)
"""
import json
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA, RESEARCH = ROOT / "data", ROOT / "research"


def load(p):
    return json.loads(p.read_text(encoding="utf-8"))


def days_since(s, today):
    try:
        return (today - date.fromisoformat(s)).days
    except (TypeError, ValueError):
        return None


def notes():
    """Every research note: area, path, slug, status."""
    out = []
    for p in sorted(RESEARCH.glob("*/*.md")):
        if p.parent.name.startswith("_"):
            continue
        m = re.search(r"^- Status:\s*(\S+)", p.read_text(encoding="utf-8"), re.M)
        out.append({"area": p.parent.name, "path": str(p.relative_to(ROOT)),
                    "slug": p.stem, "status": m.group(1).lower() if m else "unknown"})
    return out


def focus():
    """Weak spots the owner named (docs/agents/focus.json): areas and topic slugs."""
    p = ROOT / "docs" / "agents" / "focus.json"
    f = load(p) if p.exists() else {}
    return set(f.get("areas", [])), set(f.get("topics", []))


def paused():
    """Areas no agent may touch right now (docs/agents/focus.json pauseAreas)."""
    p = ROOT / "docs" / "agents" / "focus.json"
    return set((load(p) if p.exists() else {}).get("pauseAreas", []))


def build(today):
    focus_areas, focus_topics = focus()
    index = load(DATA / "areas.json")
    targets = load(RESEARCH / "targets.json")
    sources = load(DATA / "sources.json")["sources"]
    on_hold = {s["id"] for s in sources
               if "openstax" in s["id"] or "openstax.org" in s.get("url", "")}
    # Sources whose page moved or went generic and need a replacement (targets.json "heldSources").
    on_hold |= set(targets.get("heldSources", []))
    all_notes = notes()
    tasks, pending, unreviewed, coverage = [], [], {}, []

    # 1. needs-source items
    for a in index["areas"]:
        d = load(DATA / a["file"])
        missing = [i["id"] for k in ("facts", "flashcards", "questions")
                   for i in d.get(k, []) if i.get("status") == "needs-source"]
        if missing:
            tasks.append({"priority": 1, "kind": "source-items", "area": a["id"],
                          "topic": "source-check", "items": missing,
                          "why": f"{len(missing)} item(s) still need a source"})
        # OpenStax is on hold (docs/sources-and-citations.md): items citing it need
        # a permitted replacement source. Batches of 40 per research note.
        held = [i["id"] for k in ("topics", "facts", "flashcards", "questions")
                for i in d.get(k, []) if i.get("status") != "retired"
                and any(s.get("id") in on_hold for s in i.get("sources", []))]
        if held:
            tasks.append({"priority": 2, "kind": "replace-sources", "area": a["id"],
                          "topic": "openstax-replacement", "items": held[:40],
                          "why": f"{len(held)} item(s) cite OpenStax, which is on hold"})
        live = {k: [i for i in d.get(k, []) if i.get("status") != "retired"]
                for k in ("facts", "flashcards", "questions")}
        unreviewed[a["id"]] = sum(1 for k in live for i in live[k] if i.get("status") == "draft")
        t = targets["areas"].get(a["id"], {})
        q, c = len(live["questions"]), len(live["flashcards"])
        qt, ct = t.get("questions", q), t.get("flashcards", c)
        gap = max(qt - q, 0) / max(qt, 1) + max(ct - c, 0) / max(ct, 1)
        coverage.append({"area": a["id"], "weight": a["weight"], "questions": q,
                         "questionTarget": qt, "flashcards": c, "flashcardTarget": ct,
                         "score": round(gap * a["weight"], 2)})

    # 2. exam facts recheck
    age = days_since(index.get("checked"), today)
    if age is None or age >= targets.get("examFactsRecheckDays", 60):
        tasks.append({"priority": 2, "kind": "exam-facts", "area": "exam",
                      "topic": "exam-facts-recheck",
                      "why": f"outline and exam facts last checked {index.get('checked')} ({age} days ago)"})

    # 2b. sources a reviewer flagged for replacement (archived, retracted, weak)
    flagged = [x["id"] for x in sources if x.get("flag")]
    if flagged:
        tasks.append({"priority": 2, "kind": "flagged-sources", "area": "sources",
                      "topic": "source-replace", "items": flagged,
                      "why": f"{len(flagged)} source(s) flagged for replacement (see each source's 'flag')"})

    # 3. stale sources
    stale_cfg = targets.get("staleDays", {})
    stale = []
    for s in sources:
        limit = stale_cfg.get(s.get("tier"), stale_cfg.get("default", 365))
        a = days_since(s.get("accessed"), today)
        if a is None or a >= limit:
            stale.append(s["id"])
    if stale:
        tasks.append({"priority": 3, "kind": "stale-sources", "area": "sources",
                      "topic": "source-recheck", "items": stale,
                      "why": f"{len(stale)} source(s) past their recheck age"})

    # 4. uncovered topics, areas furthest below target first
    for n in all_notes:
        if n["status"] == "new":
            pending.append(n)
    for cov in sorted(coverage, key=lambda c: -c["score"]):
        # Areas at target still get their uncovered topics researched, ranked after
        # every below-target area ("depth": more practice beyond the minimum).
        depth = cov["score"] <= 0
        base = cov["weight"] / 100 if depth else cov["score"]
        slugs = [n["slug"] for n in all_notes if n["area"] == cov["area"]]
        k = 0
        for slug, title in targets["areas"].get(cov["area"], {}).get("topics", []):
            if any(slug in s for s in slugs):
                continue
            tasks.append({"priority": 5 if depth else 4, "kind": "depth" if depth else "new-content",
                          "area": cov["area"],
                          "topic": slug, "title": title,
                          # spread work across areas: each later topic in the same area ranks lower
                          "score": round(base / (k + 1)
                                         * (10 if slug in focus_topics else 3 if cov["area"] in focus_areas else 1), 2),
                          "why": (f"{cov['area']} has {cov['questions']}/{cov['questionTarget']} questions, "
                                  f"{cov['flashcards']}/{cov['flashcardTarget']} flashcards")})
            k += 1

    stop = paused()
    tasks = [t for t in tasks if t["area"] not in stop]
    tasks.sort(key=lambda t: (t["priority"], -t.get("score", 0)))
    return {"today": today.isoformat(), "tasks": tasks, "pendingNotes": pending,
            "unreviewedDrafts": unreviewed, "coverage": coverage}


def markdown(r):
    out = [f"# Research queue ({r['today']})", ""]
    if r["pendingNotes"]:
        out += ["## Notes waiting to be applied (don't re-research these)", ""]
        out += [f"- `{n['path']}`" for n in r["pendingNotes"]] + [""]
    out += ["## Next tasks", "", "| # | Area | Topic | Why |", "|---|---|---|---|"]
    for i, t in enumerate(r["tasks"][:15], 1):
        out.append(f"| {i} | {t['area']} | {t.get('title', t['topic'])} | {t['why']} |")
    if len(r["tasks"]) > 15:
        out.append(f"\n{len(r['tasks']) - 15} more task(s) not shown (use --json).")
    out += ["", "## Coverage", "", "| Area | Weight | Questions | Flashcards | Unreviewed drafts |",
            "|---|---|---|---|---|"]
    for c in sorted(r["coverage"], key=lambda c: -c["weight"]):
        out.append(f"| {c['area']} | {c['weight']}% | {c['questions']}/{c['questionTarget']} | "
                   f"{c['flashcards']}/{c['flashcardTarget']} | {r['unreviewedDrafts'][c['area']]} |")
    return "\n".join(out)


def main(argv):
    today = date.today()
    if "--today" in argv:
        today = date.fromisoformat(argv[argv.index("--today") + 1])
    r = build(today)
    if "--json" in argv:
        print(json.dumps(r, indent=2))
    elif "--next" in argv:
        t = r["tasks"][0] if r["tasks"] else None
        print(f"{t['area']}\t{t['topic']}\t{t['why']}" if t else "nothing to do")
    else:
        print(markdown(r))


if __name__ == "__main__":
    main(sys.argv[1:])
