#!/usr/bin/env python3
"""Pack the reviewer's batch into a few large Perplexity prompts (docs/agents/reviewer.md).

Standard library only. Reads data/; writes only the key file you name.

    python3 scripts/review_batch.py prompts [--skip-area <id>]... [--size 15] [--keys /tmp/review-keys.json]
        Builds the reviewer queue batch once and prints:
          1. SOURCES: each cited source once, with its URL and the batch items that cite it,
             so every page is opened one time for the whole batch.
          2. COLD prompts: Claude-drafted questions (options shuffled, no key, no explanation)
             and flashcard fronts together, in balanced chunks of at most --size, one perplexity_ask call each.
          3. RATIONALE prompts: Claude-drafted rationale entries, 8 questions per prompt,
             asking for a true/false verdict on every wrong-option reason.
        The answer key for the shuffled options goes to --keys (outside the repo).

    python3 scripts/review_batch.py check <answers.txt> [--keys /tmp/review-keys.json]
        Compares Perplexity's replies (lines like "Q3: B" or "ben-q003: B") with the key and
        prints matches, mismatches and missing answers. Mismatches get a single follow-up call.
"""
import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import agent_queue as aq  # noqa: E402

DATA = aq.DATA
LETTERS = "ABCD"
RAT_SIZE = 8

COLD_HEAD = (
    "Answer each massage-therapy practice question on your own, from current professional sources. "
    "Reply with one line per question, exactly '<label>: <letter> - <one-sentence reason> [source URL]'. "
    "If no option is defensible, or two are, write '<label>: ? - <why>'.\n"
)
CARD_HEAD = (
    "Lines with no options are flashcard prompts: reply '<label>: <answer in under 20 words> [source URL]'.\n"
)
RAT_HEAD = (
    "For each massage-therapy practice question below, the correct answer is given. For every wrong "
    "option there is a reason it is wrong. Judge each reason against current professional sources. "
    "Reply one line per reason, exactly '<label>.<n>: true|partly|false - <short note> [source URL]'.\n"
)


def arg(argv, name, default):
    return argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else default


def load_batch(skip):
    res = aq.reviewer(skip | aq.rq.paused())
    if not res:
        return None, {}, {}
    area = next(a for a in aq.areas() if a["id"] == res["area"])
    d = aq.rq.load(DATA / area["file"])
    by_id = {i["id"]: (k, i) for k in ("questions", "flashcards", "facts", "topics") for i in d.get(k, [])}
    rat_file = DATA / "rationales" / f"{res['area']}.json"
    rats = {r["id"]: r for r in aq.rq.load(rat_file).get("rationales", [])} if rat_file.exists() else {}
    return res, by_id, rats


def sources_block(res, by_id, rats):
    reg = {s["id"]: s for s in aq.rq.load(DATA / "sources.json")["sources"]}
    uses = {}
    for e in res["batch"]:
        item = by_id.get(e["id"], (None, {}))[1]
        for s in item.get("sources", []):
            uses.setdefault(s["id"], []).append(e["id"] if e["kind"] != "rationale" else e["id"] + " (rationale)")
    lines = [f"SOURCES ({len(uses)} distinct; open each once with perplexity_context, several URLs per call)"]
    for sid, ids in sorted(uses.items(), key=lambda kv: -len(kv[1])):
        url = reg.get(sid, {}).get("url", "MISSING FROM data/sources.json")
        lines.append(f"- {sid} <{url}>: {', '.join(sorted(set(ids)))}")
    return "\n".join(lines)


def prompts(argv):
    skip = {argv[i + 1] for i, a in enumerate(argv) if a == "--skip-area" and i + 1 < len(argv)}
    size = int(arg(argv, "--size", "15"))
    keys_path = Path(arg(argv, "--keys", "/tmp/review-keys.json"))
    res, by_id, rats = load_batch(skip)
    if not res:
        print("nothing to review")
        return
    rnd = random.Random(res["area"] + str(len(res["batch"])))
    claude = [e for e in res["batch"] if e["author"] in ("claude", "?")]
    qs = [by_id[e["id"]][1] for e in claude if e["kind"] == "questions" and e["id"] in by_id]
    cards = [by_id[e["id"]][1] for e in claude if e["kind"] == "flashcards" and e["id"] in by_id]
    rat_items = [(rats[e["id"]], by_id.get(e["id"], (None, {}))[1]) for e in claude
                 if e["kind"] == "rationale" and e["id"] in rats]

    keys = {"area": res["area"], "questions": {}}
    out = [f"Area {res['area']}: {len(res['batch'])} entries, {len(claude)} need the Perplexity check "
           f"({len(qs)} questions, {len(cards)} flashcards, {len(rat_items)} rationale entries).", "",
           sources_block(res, by_id, rats), ""]

    # questions and flashcards share prompts, in balanced chunks of at most --size
    cold = qs + cards
    chunks = -(-len(cold) // size) if cold else 0
    per = -(-len(cold) // chunks) if chunks else 0
    n = 0
    for start in range(0, len(cold), per or 1):
        n += 1
        part = cold[start:start + per]
        body = [COLD_HEAD + (CARD_HEAD if any("front" in i for i in part) else "")]
        for it in part:
            if "front" in it:
                body.append(f"{it['id']}: {it['front']}")
                continue
            order = list(range(len(it["options"])))
            rnd.shuffle(order)
            keys["questions"][it["id"]] = LETTERS[order.index(it["answer"])]
            opts = "  ".join(f"{LETTERS[j]}) {it['options'][o]}" for j, o in enumerate(order))
            img = " (image item: judge from the stem only)" if it.get("diagram") else ""
            body.append(f"{it['id']}: {it['stem']}{img}\n   {opts}")
        out += [f"=== COLD PROMPT {n} ({len(part)} items; compare flashcard answers with each card's back) ===",
                "\n".join(body), ""]
    for start in range(0, len(rat_items), RAT_SIZE):
        n += 1
        body = [RAT_HEAD]
        for r, q in rat_items[start:start + RAT_SIZE]:
            right = q["options"][q["answer"]] if q.get("options") else "?"
            body.append(f"{r['id']}: {q.get('stem', '?')}\n   Correct: {right}")
            for k, (opt, why) in enumerate(r.get("why", {}).items(), 1):
                body.append(f"   {r['id']}.{k} Wrong option '{opt}': {why}")
        out += [f"=== RATIONALE PROMPT {n} ===", "\n".join(body), ""]

    keys_path.write_text(json.dumps(keys, indent=1), encoding="utf-8")
    out.append(f"{n} Perplexity calls for the batch. Answer key: {keys_path} (don't commit it).")
    print("\n".join(out))


def check(argv):
    if len(argv) < 2:
        print(__doc__)
        sys.exit(2)
    keys = json.loads(Path(arg(argv, "--keys", "/tmp/review-keys.json")).read_text(encoding="utf-8"))["questions"]
    got = {}
    for line in Path(argv[1]).read_text(encoding="utf-8").splitlines():
        m = re.match(r"\s*\**([a-z]+-q\d+)\**\s*[:.)-]\s*\**([A-D?])\b", line, re.I)
        if m:
            got[m.group(1).lower()] = m.group(2).upper()
    match = [i for i in keys if got.get(i) == keys[i]]
    wrong = [i for i in keys if i in got and got[i] != keys[i]]
    missing = [i for i in keys if i not in got]
    print(f"{len(match)} match, {len(wrong)} disagree, {len(missing)} missing")
    for i in wrong:
        print(f"  DISAGREE {i}: key {keys[i]}, Perplexity {got[i]}")
    for i in missing:
        print(f"  MISSING {i}")
    sys.exit(1 if wrong or missing else 0)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "prompts":
        prompts(a)
    elif a and a[0] == "check":
        check(a)
    else:
        print(__doc__)
        sys.exit(2)
