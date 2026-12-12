#!/usr/bin/env python3
"""Nightly health check of the published study guide.

Checks that the live page loads and looks like the guide, finds the commit it was
built from (the page's <meta name="mblex-build">, else the site's deploy.json),
and asks GitHub whether main has changed anything that ships since then.

    down    the page doesn't answer 200, or isn't the guide (missing app data)
    stale   main has shipping changes (data/, assets/, index.html, scripts/build.py)
            older than --stale-hours that the live page doesn't have
    ok      otherwise

Usage:
    python3 scripts/site_health.py [--url URL] [--save page.html] [--json out.json]

GITHUB_TOKEN, if set, is used for the GitHub API (higher rate limit).
Exit code is 0 either way; .github/workflows/site-health.yml turns the result
into one GitHub issue labelled "site-health". Deploys themselves are done by
.github/workflows/deploy-site.yml (see docs/site-deploy.md).
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

URL = "https://shizrah.github.io/shizrah_dev/mblex-study-guide/"
REPO = os.environ.get("GITHUB_REPOSITORY", "shizrah/mblex-study-guide")
SHIPS = ("data/", "assets/", "index.html", "scripts/build.py")
UA = "Mozilla/5.0 (compatible; site-health-check/1.0)"


def get(url, api=False):
    headers = {"User-Agent": UA, "Cache-Control": "no-cache"}
    if api:
        headers["Accept"] = "application/vnd.github+json"
        if os.environ.get("GITHUB_TOKEN"):
            headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, b""
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        return 0, str(getattr(e, "reason", e)).encode()


def ago(iso):
    t = dt.datetime.fromisoformat(iso.replace("Z", "+00:00"))
    return (dt.datetime.now(dt.timezone.utc) - t).total_seconds() / 3600


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--url", default=URL)
    ap.add_argument("--stale-hours", type=float, default=6)
    ap.add_argument("--save", help="write the live page here (for the smoke test)")
    ap.add_argument("--json", help="write the result as JSON here")
    args = ap.parse_args()
    url = args.url if args.url.endswith("/") else args.url + "/"
    res = {"url": url, "state": "ok", "problems": [], "notes": []}

    code, body = get(url)
    html = body.decode("utf-8", "replace")
    res["http"] = code
    res["kb"] = len(body) // 1024
    if code != 200:
        res["state"] = "down"
        res["problems"].append(f"The page answered HTTP {code or 'nothing'}" + (f" ({html[:120]})" if not code else "") + ".")
    elif "window.MBLEX_DATA=" not in html or len(body) < 300_000:
        res["state"] = "down"
        res["problems"].append(f"The page loads ({res['kb']} KB) but doesn't contain the study guide's data.")
    elif args.save:
        save = Path(args.save)
        save.write_bytes(body)
        # Since the live site keeps pictures as separate files (assets.json lists them), fetch them
        # next to the saved page so the smoke test, which opens it from disk, can load them too.
        c, b = get(url + "assets.json")
        try:
            assets = json.loads(b) if c == 200 else []
        except ValueError:
            assets = []
        missing = []
        for rel in assets:
            if not isinstance(rel, str) or rel.startswith(("/", "\\")) or ".." in rel.split("/"):
                continue
            c, b = get(url + rel)
            if c == 200:
                dest = save.parent / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(b)
            else:
                missing.append(rel)
        if missing:
            res["state"] = "down"
            res["problems"].append(f"{len(missing)} of {len(assets)} pictures in assets.json don't load "
                                   f"(first: `{missing[0]}`).")

    m = re.search(r'<meta name="mblex-build" content="([0-9a-f]{7,40})"', html)
    commit, how = (m.group(1), "page stamp") if m else (None, None)
    if not commit:
        c2, b2 = get(url + "deploy.json")
        try:
            commit, how = json.loads(b2)["commit"], "deploy.json"
            res["deployedAt"] = json.loads(b2).get("builtAt")
        except (ValueError, KeyError, TypeError):
            pass
    res["commit"], res["commitFrom"] = commit, how

    code, agents = get(url + "agents/")
    if code != 200:
        res["notes"].append(f"The agent dashboard page ({url}agents/) answered HTTP {code or 'nothing'}.")

    if commit:
        code, b = get(f"https://api.github.com/repos/{REPO}/compare/{commit}...main", api=True)
        if code == 200:
            cmp = json.loads(b)
            res["behindBy"] = cmp.get("ahead_by", 0)
            commits = cmp.get("commits", [])
            files = [f["filename"] for f in cmp.get("files", []) if f["filename"].startswith(SHIPS)]
            res["shippingFiles"] = len(files)
            if files and commits:
                # every push to main triggers a deploy, so the first commit the site lacks dates the lag
                oldest = commits[0]["commit"]["committer"]["date"]
                hours = ago(oldest)
                res["oldestUnshippedHours"] = round(hours, 1)
                if hours > args.stale_hours and res["state"] == "ok":
                    res["state"] = "stale"
                    res["problems"].append(
                        f"The live page is built from `{commit[:7]}` ({how}); main is {res['behindBy']} commits ahead, "
                        f"with {len(files)} changed files that ship, the oldest {hours:.0f} hours ago. "
                        "Check the latest run of the deploy workflow.")
                elif files:
                    res["notes"].append(f"main has {len(files)} shipping files not yet live ({hours:.1f} h); "
                                        "within the grace period.")
        elif code == 404:
            res["notes"].append(f"Commit `{commit[:12]}` from the {how} isn't on GitHub; can't compare with main.")
        else:
            res["notes"].append(f"GitHub compare API answered HTTP {code}; staleness not checked.")
    elif res["state"] == "ok":
        res["notes"].append("Couldn't tell which commit the live page was built from (no build stamp, no deploy.json).")

    icon = {"ok": "✅ Live site is healthy", "down": "🔴 Live site is down or broken", "stale": "🟠 Live site is behind main"}
    out = [f"**{icon[res['state']]}** · {url}", ""]
    out += [f"- {p}" for p in res["problems"]]
    if commit:
        out.append(f"- Built from `{commit[:7]}` ({how}), {res['kb']} KB" + (f", {res.get('behindBy', 0)} commits behind main" if "behindBy" in res else "") + ".")
    out += [f"- {n}" for n in res["notes"]]
    print("\n".join(out))
    if args.json:
        Path(args.json).write_text(json.dumps(res, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
