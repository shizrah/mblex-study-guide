#!/usr/bin/env python3
"""One cheap first step for every scheduled agent run (docs/agents/README.md rule 0).

    python3 scripts/agent_gate.py <agent> [--log]

Does, in one go, the checks every run used to do by hand before reading its runbook:
owner controls (rule 0a), the daily cap (agent_budget.py), this agent's own unfinished PR
(rule 0), areas busy in other open PRs (rule 3) and whether the agent's queue has work.

Prints one line, then a JSON context block:
    GO <agent> [<reason>]       read the runbook and do the run; use the context below
    SKIP <outcome> <reason>     stop now; with --log the run-log comment is already posted

Exit 0 = GO, 1 = SKIP, 2 = GitHub unreadable (carry on as if GO, doing the checks by hand).
Needs the gh CLI. Standard library only.
"""
import json
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import agent_queue as aq  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
REPO = "shizrah/mblex-study-guide"
NO_RUN_NOW = {"digest", "freshness"}  # these never take a run-now in place of their own job


def gh(path):
    out = subprocess.run(["gh", "api", path], capture_output=True, text=True, timeout=60, check=True).stdout
    return json.loads(out)


def registry():
    d = json.loads((ROOT / "dashboard" / "agents.json").read_text(encoding="utf-8"))
    return {a["id"]: a for a in d["agents"]}, d["control"]


def own_pr(agent, reg, pulls):
    a = reg.get(agent, {})
    for p in pulls:
        if (a.get("title") and re.search(a["title"], p["title"])) or \
                (a.get("match") and re.search(a["match"], p["head"]["ref"])):
            return p
    return None


def busy_areas(pulls):
    busy, app = set(), False
    for p in pulls:
        for f in gh(f"repos/{REPO}/pulls/{p['number']}/files?per_page=100"):
            m = re.match(r"data/areas/([a-z]+)\.json$", f["filename"])
            if m:
                busy.add(m.group(1))
            if f["filename"] == "index.html" or f["filename"].startswith("assets/"):
                app = True
    return busy, app


def queue(agent, skip, app_busy):
    """(has_work, short summary) for the agent's own job."""
    if agent in aq.AGENT_FUNCS:
        if agent == "builder" and app_busy:
            return False, "an open PR already changes index.html or assets/"
        res = aq.AGENT_FUNCS[agent](skip)
        return bool(res), aq.summary(agent, res)
    if agent == "digest":
        since = (datetime.now(timezone.utc) - timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M:%SZ")
        closed = gh(f"repos/{REPO}/pulls?state=closed&sort=updated&direction=desc&per_page=50")
        merged = [p for p in closed if (p.get("merged_at") or "") >= since]
        return bool(merged), f"{len(merged)} PRs merged in the last 24 hours"
    if agent == "auditor":
        return True, "site-audit issue plus 10 spot checks"
    return True, ""


def log(agent, ran_as, start, outcome, pr=0):
    body = "agent-run " + json.dumps({"agent": agent, "ranAs": ran_as, "start": start,
                                      "end": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                                      "outcome": outcome, "pr": pr}, separators=(",", ":"))
    subprocess.run(["gh", "api", f"repos/{REPO}/issues/{ctl['runLog']}/comments", "-f", f"body={body}"],
                   capture_output=True, text=True, timeout=60)


def finish(verdict, ctx, code):
    print(verdict)
    print(json.dumps(ctx, indent=1))
    sys.exit(code)


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or args[0].startswith("-"):
        print(__doc__)
        sys.exit(2)
    agent, do_log = args[0], "--log" in args
    start = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    reg, ctl = registry()
    ctx = {"agent": agent, "ranAs": agent, "start": start}
    try:
        issues = [i for i in gh(f"repos/{REPO}/issues?state=open&labels={ctl['label']}&per_page=50")
                  if i["user"]["login"] == ctl["owner"]]
        titles = sorted(((i["created_at"], i["title"].strip().lower(), i["number"]) for i in issues))
        pulls = gh(f"repos/{REPO}/pulls?state=open&per_page=100")
    except (OSError, subprocess.SubprocessError, ValueError) as e:
        finish(f"GO {agent} (GitHub unreadable: {e.__class__.__name__}; do rules 0 to 3 by hand)", ctx, 2)

    def skip(outcome, reason):
        if do_log:
            log(agent, ctx["ranAs"], start, outcome)
        finish(f"SKIP {outcome} {reason}" + (" (run logged)" if do_log else ""), ctx, 1)

    if any(t == "pause: all" for _, t, _ in titles):
        skip("paused", "pause: all is open")
    ran_as = agent
    if agent not in NO_RUN_NOW:
        paused = {t.split(":", 1)[1].strip() for _, t, _ in titles if t.startswith("pause:")}
        for _, t, n in titles:
            if t.startswith("run-now:"):
                other = t.split(":", 1)[1].strip()
                if other != agent and other in ctl["agents"] and other not in paused:
                    ran_as, ctx["runNowIssue"] = other, n
                    break
    ctx["ranAs"] = ran_as
    if ran_as == agent and any(t == f"pause: {agent}" for _, t, _ in titles):
        skip("paused", f"pause: {agent} is open")

    budget = subprocess.run([sys.executable, str(ROOT / "scripts" / "agent_budget.py"), "--json"],
                            capture_output=True, text=True, timeout=120)
    if budget.returncode == 1:
        ctx["budget"] = json.loads(budget.stdout)
        skip("over-cap", "6 runs already logged today")
    if budget.returncode == 0:
        ctx["budget"] = json.loads(budget.stdout)

    if agent != "digest":
        mine = own_pr(ran_as, reg, pulls)
        if mine:
            ctx["finishPR"] = {"number": mine["number"], "title": mine["title"], "branch": mine["head"]["ref"]}
            finish(f"GO {agent} finish own PR #{mine['number']} first (rule 0)", ctx, 0)

    try:
        others = [p for p in pulls if not own_pr(ran_as, reg, [p])]
        busy, app_busy = busy_areas(others)
        busy |= aq.rq.paused()
        work, summary = queue(ran_as, busy, app_busy)
    except (OSError, subprocess.SubprocessError, ValueError) as e:
        finish(f"GO {agent} (queue check failed: {e.__class__.__name__}; do rule 3 by hand)", ctx, 2)
    ctx["skipAreas"] = sorted(busy)
    ctx["queue"] = summary
    ctx["openPRs"] = [{"number": p["number"], "title": p["title"]} for p in pulls]
    if ran_as != agent:
        finish(f"GO {agent} as {ran_as} (run-now #{ctx['runNowIssue']}): {summary}", ctx, 0)
    if not work:
        if agent == "digest":
            skip("no-work", f"quiet day: {summary}; {len(pulls)} open PRs")
        skip("no-work", f"queue empty: {summary}")
    finish(f"GO {agent}: {summary}", ctx, 0)
