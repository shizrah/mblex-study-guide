#!/usr/bin/env python3
"""Remind the owner about the site deploy token (.github/workflows/token-reminder.yml).

GitHub doesn't let workflows read a secret's expiry, so the owner records it in
dashboard/agents.json as deploy.tokenExpires (YYYY-MM-DD). This script keeps one
open issue labelled `deploy-token` while something needs doing:
  - the SITE_DEPLOY_TOKEN secret isn't set (env DEPLOY_CONFIGURED=false),
  - the token has expired or expires within deploy.renewDays (default 30),
  - the expiry date hasn't been recorded,
and closes it once none of those is true.
Env: REPO, GH_TOKEN, DEPLOY_CONFIGURED. --dry-run prints instead of writing; --today YYYY-MM-DD for tests.
"""
import json
import os
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LABEL = "deploy-token"
DEPLOY_VAR = "SITE_DEPLOY_TOKEN"  # the Actions secret this reminder is about (its name only)
DRY = "--dry-run" in sys.argv
FOOTER = "\n\n_Deploy token reminder workflow (`.github/workflows/token-reminder.yml`)._"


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


def problem(dep, configured, today):
    """(title, body) for what needs doing, or None when all is well."""
    renew, exp = int(dep.get("renewDays", 30)), dep.get("tokenExpires")
    steps = ("Steps: [docs/site-deploy.md](../blob/main/docs/site-deploy.md#one-time-setup-the-deploy-token-owner-only). "
             "Then put the new expiry date in `deploy.tokenExpires` in [dashboard/agents.json](../edit/main/dashboard/agents.json).")
    if not configured:
        return (f"Set the {DEPLOY_VAR} secret so merges reach the live site",
                f"`{DEPLOY_VAR}` isn't set in this repo, so the Deploy site workflow skips the push and the live site only "
                f"changes when someone deploys by hand.\n\n{steps}")
    if not exp:
        return ("Record when the site deploy token expires",
                f"`{DEPLOY_VAR}` is set, but its expiry date isn't recorded, so nothing can remind you before it stops "
                "working. Find the date under GitHub **Settings → Developer settings → Personal access tokens → "
                "Fine-grained tokens → mblex site deploy**, and put it in `deploy.tokenExpires` "
                "([edit dashboard/agents.json](../edit/main/dashboard/agents.json)), as `YYYY-MM-DD`.")
    left = (date.fromisoformat(exp) - today).days
    if left < 0:
        return (f"The site deploy token expired on {exp}",
                f"`{DEPLOY_VAR}` expired on {exp}, so site deploys now fail. Generate a new token and update the secret.\n\n{steps}")
    if left <= renew:
        return (f"Renew the site deploy token before {exp}",
                f"`{DEPLOY_VAR}` expires on {exp}, in {left} day{'s' if left != 1 else ''}. After that, merges stop reaching "
                f"the live site. Regenerate the token (or make a new one) and update the secret.\n\n{steps}")
    return None


def main():
    reg = json.loads((ROOT / "dashboard" / "agents.json").read_text(encoding="utf-8"))
    today = date.fromisoformat(sys.argv[sys.argv.index("--today") + 1]) if "--today" in sys.argv else date.today()
    found = problem(reg.get("deploy", {}), os.environ.get("DEPLOY_CONFIGURED") == "true", today)
    found = (str(found[0]), str(found[1])) if found else None
    repo = os.environ["REPO"]
    open_issues = [i for i in gh(f"repos/{repo}/issues?state=open&labels={LABEL}&per_page=50") if "pull_request" not in i]
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        Path(summary).open("a").write("### Deploy token\n" + (found[0] if found else "All good: the secret is set and not close to expiry.") + "\n")
    if not found:
        for i in open_issues:
            gh("-X", "POST", f"repos/{repo}/issues/{i['number']}/comments", data={"body": "All good now: the token is set and not close to expiry. Closing." + FOOTER})
            gh("-X", "PATCH", f"repos/{repo}/issues/{i['number']}", data={"state": "closed", "state_reason": "completed"})
        return print("ok")
    title, body = found
    print(f"::warning title=deploy-token::{title}")
    same = [i for i in open_issues if i["title"] == title]
    for i in open_issues:
        if i not in same:
            gh("-X", "PATCH", f"repos/{repo}/issues/{i['number']}", data={"state": "closed", "state_reason": "not_planned"})
    if not same:
        gh("-X", "POST", f"repos/{repo}/issues", data={"title": title, "body": body + FOOTER, "labels": [LABEL]})


if __name__ == "__main__":
    main()
