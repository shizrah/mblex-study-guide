#!/usr/bin/env python3
"""Handle an owner's agent-control issue (.github/workflows/agent-control.yml).

Titles: "pause: <agent|all>", "resume: <agent|all>", "run-now: <agent>".
- pause:   acknowledge and leave open. Agents read open pause issues at the start of each run.
- resume:  close the matching open pause issues, then close this issue.
- run-now: acknowledge and leave open. The next agent run does that job, then closes it.
Issues from anyone but the owner in dashboard/agents.json, or with an unknown command, are closed.

Reads the issue from the API (never from the event text) and only calls `gh api`.
Env: REPO, NUMBER, GH_TOKEN. Use --dry-run to print what it would do.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARK = "<!-- agent-control -->"
FOOTER = "\n\n_Agent control workflow. Rules: docs/agents/README.md, shared rules 0a and 9._"
DRY = "--dry-run" in sys.argv


def gh(*args, data=None):
    cmd = ["gh", "api", *args]
    if DRY and any(a in ("POST", "PATCH") for a in args):
        print("would run:", " ".join(cmd), json.dumps(data) if data else "")
        return {}
    if data is not None:
        cmd += ["--input", "-"]
    out = subprocess.run(cmd, input=json.dumps(data) if data is not None else None,
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out) if out.strip() else {}


def parse(title, agents):
    m = re.fullmatch(r"(pause|resume|run-now):\s*([a-z-]+)", (title or "").strip().lower())
    if not m or (m.group(2) != "all" and m.group(2) not in agents) or (m.group(1) == "run-now" and m.group(2) == "all"):
        return None
    return m.group(1), m.group(2)


def main():
    reg = json.loads((ROOT / "dashboard" / "agents.json").read_text(encoding="utf-8"))
    ctl = reg.get("control", {})
    label, owner, agents = ctl.get("label", "agent-control"), ctl.get("owner"), ctl.get("agents", [])
    repo, num = os.environ["REPO"], os.environ["NUMBER"]
    issue = gh(f"repos/{repo}/issues/{num}")
    if issue.get("state") != "open" or label not in [l["name"] for l in issue.get("labels", [])]:
        return print("not an open control issue; nothing to do")
    if any(MARK in (c.get("body") or "") for c in gh(f"repos/{repo}/issues/{num}/comments?per_page=100")):
        return print("already handled")

    def say(text, close=False):
        gh("-X", "POST", f"repos/{repo}/issues/{num}/comments", data={"body": MARK + "\n" + text + FOOTER})
        if close:
            gh("-X", "PATCH", f"repos/{repo}/issues/{num}", data={"state": "closed", "state_reason": "completed"})

    if (issue.get("user") or {}).get("login") != owner:
        return say(f"Only the owner ({owner}) can control the agents, so this request is ignored and closed.", close=True)
    cmd = parse(issue.get("title"), agents)
    if not cmd:
        return say("I couldn't read this request. Use a title like `pause: all`, `pause: writer`, `resume: all` "
                   f"or `run-now: reviewer`. Agents: {', '.join(agents)}. Closing it.", close=True)
    verb, who = cmd
    others = [i for i in gh(f"repos/{repo}/issues?state=open&labels={label}&per_page=100")
              if "pull_request" not in i and str(i["number"]) != str(num) and (i.get("user") or {}).get("login") == owner]
    name = "every agent" if who == "all" else f"the {who} agent"
    if verb == "pause":
        dup = [i for i in others if parse(i["title"], agents) == ("pause", who)]
        if dup:
            return say(f"{name.capitalize()} is already paused by #{dup[0]['number']}. Closing this duplicate.", close=True)
        return say(f"Paused {name}. Scheduled runs read this at start-up and stop without working while it's open. "
                   "Close this issue, or press Resume on the dashboard, to undo it.")
    if verb == "run-now":
        dup = [i for i in others if parse(i["title"], agents) == ("run-now", who)]
        if dup:
            return say(f"A run of {name} is already queued in #{dup[0]['number']}. Closing this duplicate.", close=True)
        return say(f"Queued {name}. The next scheduled agent run does this job instead of its own, so the daily cap "
                   f"of {ctl.get('capPerDay', 6)} still holds, then closes this issue with its pull request. "
                   "For a run right now, ask Claude in the project.")
    closed = []
    for i in others:
        p = parse(i["title"], agents)
        if p and p[0] == "pause" and (who == "all" or p[1] == who):
            gh("-X", "POST", f"repos/{repo}/issues/{i['number']}/comments",
               data={"body": f"{MARK}\nResumed by #{num}.{FOOTER}"})
            gh("-X", "PATCH", f"repos/{repo}/issues/{i['number']}", data={"state": "closed", "state_reason": "completed"})
            closed.append(f"#{i['number']}")
    still = [i for i in others if parse(i["title"], agents) == ("pause", "all")] if who != "all" else []
    msg = f"Resumed {name}: closed {', '.join(closed)}." if closed else f"Nothing to resume: {name} wasn't paused."
    if still:
        msg += f" Note: #{still[0]['number']} still pauses every agent."
    say(msg, close=True)


if __name__ == "__main__":
    main()
