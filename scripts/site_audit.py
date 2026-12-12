#!/usr/bin/env python3
"""Twice-daily site audit: speed, app quality and content checks, no AI.

Fills the gaps the other checks leave: CI's smoke test fails only on serious or
critical accessibility bugs, site-health only asks "is it up and current", and the
reviewer agent only reads items that are not reviewed yet. This script scores the
live page with Lighthouse (phone and desktop), collects validator and image-budget
warnings, and runs cheap content heuristics over every live question (duplicates,
answer-length cues, exam-weight mix). Findings over a budget are "fix"; the rest
are "info". The Claude auditor agent (docs/agents/auditor.md) works the "fix" list.

    python3 scripts/site_audit.py                       # content + validator checks only
    python3 scripts/site_audit.py --lh-mobile m.json --lh-desktop d.json \
        --md report.md --json audit.json                # what the workflow runs

Lighthouse JSON comes from `npx lighthouse <url> --output=json`; pass several runs
and the median is used (see
.github/workflows/site-audit.yml). Budgets are in BUDGET below; change them there.
Exit code is 0 either way; the workflow turns the report into one rolling issue
labelled "site-audit".
"""
import argparse
import datetime as dt
import difflib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

# Lighthouse budgets. Scores are 0-100. Phone numbers are Lighthouse's throttled
# mobile profile; PR #105 took the phone score from 53 to 72, so 70 is the floor.
BUDGET = {
    "mobile": {"performance": 70, "accessibility": 95, "best-practices": 90,
               "largest-contentful-paint": 4000, "cumulative-layout-shift": 0.1,
               "total-blocking-time": 600, "total-byte-weight": 1_500_000},
    "desktop": {"performance": 90, "accessibility": 95, "best-practices": 90,
                "largest-contentful-paint": 2500, "cumulative-layout-shift": 0.1,
                "total-blocking-time": 300, "total-byte-weight": 1_500_000},
}
METRICS = [("first-contentful-paint", "First paint", "ms"), ("largest-contentful-paint", "Largest paint", "ms"),
           ("total-blocking-time", "Blocking time", "ms"), ("cumulative-layout-shift", "Layout shift", ""),
           ("total-byte-weight", "Page weight", "bytes")]
LONGEST_CUE = 0.45     # share of questions where the right answer is clearly the longest option
NEAR_DUP = 0.92        # stem similarity that counts as a near-duplicate
MIX_SLACK = 3.0        # points an area's share of questions may drift from its exam weight
ABSOLUTE = re.compile(r"\b(always|never|all|none|only|every|must)\b", re.I)


def finding(level, kind, msg, ref=""):
    return {"level": level, "kind": kind, "msg": msg, "ref": ref}


# ---------- Lighthouse ----------
def lighthouse(path, form):
    rep = json.loads(Path(path).read_text())
    if rep.get("runtimeError"):
        return None, [finding("fix", "perf", f"Lighthouse ({form}) failed: {rep['runtimeError'].get('message', '')}")]
    cats = {k: round((v.get("score") or 0) * 100) for k, v in rep.get("categories", {}).items()}
    au = rep.get("audits", {})
    metrics = {k: au[k].get("numericValue") for k, _, _ in METRICS if k in au}
    out, b = [], BUDGET[form]
    for c in ("performance", "accessibility", "best-practices"):
        if c in cats and cats[c] < b[c]:
            out.append(finding("fix", "perf" if c == "performance" else "a11y" if c == "accessibility" else "app",
                               f"{form.title()} {c} score {cats[c]} is under the budget of {b[c]}"))
    for k, label, unit in METRICS:
        v = metrics.get(k)
        if v is not None and k in b and v > b[k]:
            out.append(finding("fix", "perf", f"{form.title()} {label.lower()} {fmt(v, unit)} is over the budget of {fmt(b[k], unit)}"))
    # what Lighthouse says would help most (phone only, to keep the list short)
    opps = []
    for k, a in au.items():
        d = a.get("details") or {}
        save = d.get("overallSavingsMs") or (a.get("metricSavings") or {}).get("LCP") or 0
        if a.get("score") is not None and a["score"] < 0.9 and d.get("type") == "opportunity" and save >= 150:
            opps.append((save, k, a.get("title", k), d.get("overallSavingsBytes") or 0))
    opps.sort(reverse=True)
    # failing accessibility audits, including minor ones CI ignores
    a11y = []
    for ref in rep.get("categories", {}).get("accessibility", {}).get("auditRefs", []):
        a = au.get(ref["id"], {})
        if ref.get("weight", 0) > 0 and a.get("score") is not None and a["score"] < 1:
            n = len((a.get("details") or {}).get("items") or [])
            a11y.append((ref["id"], a.get("title", ref["id"]), n))
    for k, t, n in a11y:
        out.append(finding("fix", "a11y", f"{form.title()}: {t} ({n} element{'s' if n != 1 else ''})", k))
    bp = []
    for ref in rep.get("categories", {}).get("best-practices", {}).get("auditRefs", []):
        a = au.get(ref["id"], {})
        if ref.get("weight", 0) > 0 and a.get("score") is not None and a["score"] < 1:
            bp.append((ref["id"], a.get("title", ref["id"])))
    for k, t in bp:
        out.append(finding("info", "app", f"{form.title()} best practice: {t}", k))
    return {"scores": cats, "metrics": metrics, "opportunities": [
        {"id": k, "title": t, "ms": round(s), "bytes": round(by)} for s, k, t, by in opps[:6]],
        "fetchTime": rep.get("fetchTime"), "url": rep.get("finalDisplayedUrl") or rep.get("finalUrl")}, out


def median_report(paths):
    """Lighthouse scores wobble a few points run to run; use the median run."""
    scored = []
    for p in paths:
        try:
            rep = json.loads(Path(p).read_text())
            scored.append(((rep.get("categories", {}).get("performance", {}).get("score") or 0), p))
        except (OSError, ValueError):
            continue
    if not scored:
        return paths[0]
    scored.sort()
    return scored[len(scored) // 2][1]


def fmt(v, unit):
    if unit == "ms":
        return f"{v / 1000:.1f} s"
    if unit == "bytes":
        return f"{v / 1e6:.2f} MB" if v >= 1e6 else f"{v / 1e3:.0f} KB"
    return f"{v:.3f}" if isinstance(v, float) else str(v)


# ---------- validator and image warnings ----------
def tool_warnings():
    out = []
    for cmd, kind in ((["scripts/validate.py"], "data"), (["scripts/check_images.py"], "perf")):
        try:
            r = subprocess.run([sys.executable, *cmd], cwd=ROOT, capture_output=True, text=True, timeout=600)
        except subprocess.TimeoutExpired:
            out.append(finding("fix", kind, f"{cmd[0]} timed out"))
            continue
        text = r.stdout + r.stderr
        for line in text.splitlines():
            if line.startswith(("WARN", "ERROR")):
                out.append(finding("fix", kind, line.split(None, 1)[1] if " " in line else line, cmd[0]))
        if r.returncode != 0 and not any(l.startswith("ERROR") for l in text.splitlines()):
            out.append(finding("fix", kind, f"{cmd[0]} failed (exit {r.returncode})", cmd[0]))
    return out


# ---------- content heuristics ----------
def norm(s):
    return re.sub(r"[^a-z0-9 ]", "", re.sub(r"\s+", " ", s.lower())).strip()


def content():
    areas = json.loads((DATA / "areas.json").read_text())["areas"]
    out, stats, qs = [], {}, []
    for a in areas:
        d = json.loads((DATA / a["file"]).read_text())
        live = [q for q in d.get("questions", []) if q.get("status") != "retired"]
        cards = [c for c in d.get("flashcards", []) if c.get("status") != "retired"]
        longest = absolute = 0
        for q in live:
            qs.append((a["id"], q))
            opts, ans = q.get("options", []), q.get("answer", 0)
            if not (0 <= ans < len(opts)):
                continue
            right, others = len(opts[ans]), [len(o) for i, o in enumerate(opts) if i != ans]
            if others and right > 1.2 * max(others):
                longest += 1
            if not ABSOLUTE.search(opts[ans]) and any(ABSOLUTE.search(o) for i, o in enumerate(opts) if i != ans):
                absolute += 1
            for i, o in enumerate(opts):
                if i != ans and norm(o) == norm(opts[ans]):
                    out.append(finding("fix", "content", f"{q['id']}: distractor \"{o[:50]}\" is the same as the answer", q["id"]))
            if len(q.get("explanation", "")) < 30:
                out.append(finding("info", "content", f"{q['id']}: explanation is very short", q["id"]))
        items = live + cards
        rev = sum(1 for x in items if x.get("status") == "reviewed")
        stats[a["id"]] = {"weight": a["weight"], "questions": len(live), "flashcards": len(cards),
                          "reviewedPct": round(100 * rev / len(items)) if items else 0,
                          "longestPct": round(100 * longest / len(live)) if live else 0,
                          "absolutePct": round(100 * absolute / len(live)) if live else 0}
        if live and longest / len(live) > LONGEST_CUE:
            out.append(finding("fix", "content", f"{a['short']}: the right answer is clearly the longest option in {stats[a['id']]['longestPct']}% of questions, a test-taking cue (balance the option lengths)", a["id"]))
    total = sum(s["questions"] for s in stats.values()) or 1
    for aid, s in stats.items():
        share = 100 * s["questions"] / total
        s["sharePct"] = round(share, 1)
        if abs(share - s["weight"]) > MIX_SLACK:
            how = "under-represented: write more here" if share < s["weight"] else "over-represented: favour other areas"
            out.append(finding("info", "content", f"{aid}: {share:.1f}% of questions against an exam weight of {s['weight']}% ({how})", aid))
    # duplicate and near-duplicate stems across the whole bank
    seen = {}
    normed = [(aid, q, norm(q.get("stem", ""))) for aid, q in qs]
    for aid, q, n in normed:
        if n in seen:
            out.append(finding("fix", "content", f"{q['id']} has the same stem as {seen[n]}", q["id"]))
        else:
            seen[n] = q["id"]
    for i in range(len(normed)):
        for j in range(i + 1, len(normed)):
            a, b = normed[i][2], normed[j][2]
            if a == b or abs(len(a) - len(b)) > 0.2 * max(len(a), len(b), 1):
                continue
            m = difflib.SequenceMatcher(None, a, b)
            if m.real_quick_ratio() > NEAR_DUP and m.quick_ratio() > NEAR_DUP and m.ratio() > NEAR_DUP:
                if set(normed[i][1].get("options", [])) == set(normed[j][1].get("options", [])):
                    out.append(finding("fix", "content", f"{normed[i][1]['id']} and {normed[j][1]['id']} are near-duplicates (same options, nearly the same stem)", normed[i][1]["id"]))
                else:
                    out.append(finding("info", "content", f"{normed[i][1]['id']} and {normed[j][1]['id']} have nearly the same stem", normed[i][1]["id"]))
    return stats, out


# ---------- report ----------
def report(res, url):
    fixes = [f for f in res["findings"] if f["level"] == "fix"]
    infos = [f for f in res["findings"] if f["level"] == "info"]
    L = []
    head = "🟢 **All clear**" if not fixes else f"🟠 **{len(fixes)} thing{'s' if len(fixes) != 1 else ''} to fix**"
    L.append(f"{head} · {url}")
    L.append("")
    lh = res.get("lighthouse") or {}
    if lh:
        L += ["### Speed and quality (Lighthouse)", "", "| | Phone | Desktop |", "|---|---|---|"]
        for c, name in (("performance", "Performance"), ("accessibility", "Accessibility"), ("best-practices", "Best practices")):
            row = [name]
            for form in ("mobile", "desktop"):
                v = (lh.get(form) or {}).get("scores", {}).get(c)
                row.append("n/a" if v is None else f"{v}{' ⚠️' if v < BUDGET[form][c] else ''} (budget {BUDGET[form][c]})")
            L.append("| " + " | ".join(row) + " |")
        for k, label, unit in METRICS:
            row = [label]
            for form in ("mobile", "desktop"):
                v = (lh.get(form) or {}).get("metrics", {}).get(k)
                over = v is not None and k in BUDGET[form] and v > BUDGET[form][k]
                row.append("n/a" if v is None else fmt(v, unit) + (" ⚠️" if over else ""))
            L.append("| " + " | ".join(row) + " |")
        opps = (lh.get("mobile") or {}).get("opportunities") or []
        if opps:
            L += ["", "Biggest phone savings Lighthouse suggests:"]
            L += [f"- {o['title']} (about {o['ms'] / 1000:.1f} s{', ' + fmt(o['bytes'], 'bytes') if o['bytes'] else ''})" for o in opps]
        L.append("")
    else:
        L += ["Lighthouse did not run this time, so speed scores are missing.", ""]
    if fixes:
        L += ["### To fix", ""] + [f"- [{f['kind']}] {f['msg']}" for f in fixes[:60]]
        if len(fixes) > 60:
            L.append(f"- …and {len(fixes) - 60} more (see the workflow run's audit.json)")
        L.append("")
    L += ["### Content mix", "", "| Area | Questions | Share / weight | Reviewed | Longest-is-right | Absolute words only in distractors |", "|---|---|---|---|---|---|"]
    for aid, s in res["content"].items():
        L.append(f"| {aid} | {s['questions']} | {s['sharePct']}% / {s['weight']}% | {s['reviewedPct']}% | {s['longestPct']}% | {s['absolutePct']}% |")
    L.append("")
    if infos:
        L += ["<details><summary>Notes (" + str(len(infos)) + ")</summary>", ""] + [f"- [{f['kind']}] {f['msg']}" for f in infos[:80]] + ["", "</details>", ""]
    L.append("The Claude auditor agent works the *To fix* list (docs/agents/auditor.md). Budgets live in `scripts/site_audit.py`.")
    summary = {"at": res["at"], "fix": len(fixes), "info": len(infos),
               "scores": {f: (lh.get(f) or {}).get("scores", {}) for f in ("mobile", "desktop")},
               "metrics": {f: {k: round(v, 3) if isinstance(v, float) else v for k, v in ((lh.get(f) or {}).get("metrics") or {}).items()} for f in ("mobile", "desktop")},
               "kinds": {k: sum(1 for f in fixes if f["kind"] == k) for k in ("perf", "a11y", "app", "data", "content")}}
    L.append("")
    L.append("<!-- site-audit " + json.dumps(summary, separators=(",", ":")) + " -->")
    return "\n".join(L), summary


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--lh-mobile", nargs="+", help="one or more Lighthouse phone reports; the median by performance is used")
    ap.add_argument("--lh-desktop", nargs="+", help="one or more Lighthouse desktop reports; the median is used")
    ap.add_argument("--url", default="https://shizrah.github.io/shizrah_dev/mblex-study-guide/")
    ap.add_argument("--md", help="write the markdown report here (default: stdout)")
    ap.add_argument("--json", help="write the full result here")
    args = ap.parse_args()
    res = {"at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "url": args.url, "findings": [], "lighthouse": {}}
    for form, paths in (("mobile", args.lh_mobile), ("desktop", args.lh_desktop)):
        path = median_report(paths) if paths else None
        if path and Path(path).exists():
            try:
                data, f = lighthouse(path, form)
            except (ValueError, KeyError) as e:
                data, f = None, [finding("fix", "perf", f"Lighthouse ({form}) report unreadable: {e}")]
            if data:
                res["lighthouse"][form] = data
            res["findings"] += f
        elif path:
            res["findings"].append(finding("fix", "perf", f"Lighthouse ({form}) produced no report"))
    res["findings"] += tool_warnings()
    res["content"], f = content()
    res["findings"] += f
    md, res["summary"] = report(res, args.url)
    if args.md:
        Path(args.md).write_text(md + "\n")
    else:
        print(md)
    if args.json:
        Path(args.json).write_text(json.dumps(res, indent=1) + "\n")
    print(f"site audit: {res['summary']['fix']} to fix, {res['summary']['info']} notes", file=sys.stderr)


if __name__ == "__main__":
    main()
