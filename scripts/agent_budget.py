#!/usr/bin/env python3
"""Enforce the agents' daily run cap (docs/agents/README.md rule 0, docs/agents/schedule.md).

Counts today's (UTC) `agent-run` comments that did work (not no-work, paused or over-cap) on the run log issue named in
dashboard/agents.json (control.runLog) and compares them with control.capPerDay.

    python3 scripts/agent_budget.py            # prints "N of CAP runs logged today"; exit 1 if the cap is reached
    python3 scripts/agent_budget.py --json

Exit codes: 0 = under the cap, go ahead; 1 = cap reached, log the run as "over-cap" and stop;
2 = the run log couldn't be read (carry on: the schedule itself stays within the cap).
Needs the `gh` CLI. Standard library only.
"""
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "shizrah/mblex-study-guide"


def main(argv):
    ctl = json.loads((ROOT / "dashboard" / "agents.json").read_text(encoding="utf-8"))["control"]
    cap, issue = int(ctl.get("capPerDay", 6)), int(ctl["runLog"])
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    runs = []
    for page in range(1, 6):
        url = f"repos/{REPO}/issues/{issue}/comments?since={today}T00:00:00Z&per_page=100&page={page}"
        try:
            out = subprocess.run(["gh", "api", url], capture_output=True, text=True, timeout=60, check=True).stdout
            batch = json.loads(out)
        except (OSError, subprocess.SubprocessError, ValueError) as e:
            print(f"run log unreadable ({e.__class__.__name__}); the schedule stays within the cap, carry on")
            sys.exit(2)
        for c in batch:
            body = (c.get("body") or "").strip()
            # `since` filters on update time, so check the creation date too
            if body.startswith("agent-run ") and (c.get("created_at") or "").startswith(today):
                try:
                    first = body.splitlines()[0]  # a footer may follow the JSON line
                    j = json.loads(first[len("agent-run "):].strip().strip("`"))
                except ValueError:
                    j = {}
                # runs that stopped at the gate did no work; don't count them
                if j.get("outcome") not in ("over-cap", "no-work", "paused"):
                    runs.append(j.get("ranAs") or j.get("agent") or "?")
        if len(batch) < 100:
            break
    left = max(cap - len(runs), 0)
    if "--json" in argv:
        print(json.dumps({"date": today, "cap": cap, "runs": len(runs), "left": left, "agents": runs}))
    else:
        print(f"{len(runs)} of {cap} runs logged today ({today} UTC): {', '.join(runs) or 'none'}")
    sys.exit(0 if left else 1)


if __name__ == "__main__":
    main(sys.argv[1:])
