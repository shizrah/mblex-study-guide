#!/usr/bin/env python3
"""Precompute the agent dashboard's history: every pull request and the growth of
the content on main over time.

Writes dist/history.json (deploy-site.yml publishes it next to the dashboard as
mblex-study-guide/agents/history.json). Needs the full git history
(actions/checkout with fetch-depth: 0) and reads pull requests from the GitHub
API; set GITHUB_TOKEN to avoid the anonymous rate limit.

    python3 scripts/build_history.py [--no-api]

Output:
    {"built": iso, "prs": [{n, title, branch, created, merged, closed}],
     "growth": [{t, sha, q, c, rev, dia, real}],     one point per commit on main
     "deploys": [{t, title}],                          live-site Pages runs
     "ci": [{s, e, c, b, t, sha}],                    Validate content runs (start, end,
                                                       conclusion or null if running, branch, title)
     "builds": [{s, e, c, sha}]}                       Deploy site runs (not skipped)
The dashboard's time bar uses prs, ci, builds and deploys to redraw the agent
board at any past moment.
"""
import json
import os
import subprocess
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "shizrah/mblex-study-guide"
SITE = "shizrah/shizrah_dev"


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout


def show(sha, path):
    try:
        return json.loads(git("show", f"{sha}:{path}"))
    except (subprocess.CalledProcessError, ValueError):
        return None


def gh(path):
    req = urllib.request.Request("https://api.github.com/repos/" + path,
                                 headers={"Accept": "application/vnd.github+json", "User-Agent": "mblex-history-build"})
    if os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def workflow_runs(name, pages=10):
    """Every run of one workflow in this repo, oldest first (100 per page, newest pages first)."""
    wf = next((w for w in gh(f"{REPO}/actions/workflows?per_page=100").get("workflows", []) if w["name"] == name), None)
    if not wf:
        return []
    runs = []
    for page in range(1, pages + 1):
        batch = gh(f"{REPO}/actions/workflows/{wf['id']}/runs?per_page=100&page={page}").get("workflow_runs", [])
        runs += batch
        if len(batch) < 100:
            break
    return list(reversed(runs))


def run_times(r):
    done = r["status"] == "completed"
    return {"s": r.get("run_started_at") or r["created_at"], "e": r["updated_at"] if done else None,
            "c": r["conclusion"] if done else None}


def counts(sha):
    index = show(sha, "data/areas.json")
    if not index:
        return None
    q = c = rev = 0
    for a in index.get("areas", []):
        body = show(sha, "data/" + a["file"]) or {}
        for kind in ("questions", "flashcards"):
            live = [o for o in body.get(kind, []) if o.get("status") != "retired"]
            if kind == "questions":
                q += len(live)
            else:
                c += len(live)
            rev += sum(1 for o in live if o.get("status") == "reviewed")
    dia = (show(sha, "data/diagrams.json") or {}).get("diagrams", [])
    return {"q": q, "c": c, "rev": rev, "dia": len(dia), "real": sum(1 for d in dia if d.get("style") == "realistic")}


def iso(stamp):
    return datetime.fromisoformat(stamp).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def main():
    growth, last = [], None
    for line in reversed(git("log", "--first-parent", "--format=%H %cI", "HEAD").split("\n")):
        if not line.strip():
            continue
        sha, stamp = line.split()
        n = counts(sha)
        if n and n != last:
            growth.append({"t": iso(stamp), "sha": sha[:7], **n})
            last = n
    prs, deploys, ci, builds = [], [], [], []
    if "--no-api" not in sys.argv:
        page = 1
        while True:
            batch = gh(f"{REPO}/pulls?state=all&sort=created&direction=asc&per_page=100&page={page}")
            prs += [{"n": p["number"], "title": p["title"], "branch": p["head"]["ref"], "created": p["created_at"],
                     "merged": p["merged_at"], "closed": p["closed_at"]} for p in batch]
            if len(batch) < 100 or page >= 10:
                break
            page += 1
        runs = gh(f"{SITE}/actions/runs?per_page=100").get("workflow_runs", [])
        deploys = [{"t": r["updated_at"], "title": r["display_title"]} for r in reversed(runs)
                   if r["status"] == "completed" and r["conclusion"] == "success" and "mblex" in r["display_title"].lower()]
        ci = [{**run_times(r), "b": r["head_branch"], "t": r["display_title"], "sha": r["head_sha"][:7]}
              for r in workflow_runs("Validate content")]
        builds = [{**run_times(r), "sha": r["head_sha"][:7]} for r in workflow_runs("Deploy site")
                  if r["conclusion"] != "skipped"]
    out = ROOT / "dist" / "history.json"
    out.parent.mkdir(exist_ok=True)
    built = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    out.write_text(json.dumps({"built": built, "prs": prs, "growth": growth, "deploys": deploys,
                               "ci": ci, "builds": builds}, separators=(",", ":")), encoding="utf-8")
    print(f"wrote {out.relative_to(ROOT)}: {len(prs)} PRs, {len(growth)} growth points, {len(deploys)} deploys, "
          f"{len(ci)} CI runs, {len(builds)} site builds")


if __name__ == "__main__":
    main()
