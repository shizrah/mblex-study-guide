#!/usr/bin/env python3
"""Copy the built guide and agent dashboard into a checkout of the live site repo.

Used by .github/workflows/deploy-site.yml after CI passes on main; it can also
be run by hand. Run scripts/build.py and scripts/build_dashboard.py first.

    python3 scripts/deploy_site.py <site checkout> --commit <sha> [--run-url URL] [--message TEXT]

Writes, inside the site checkout:
    mblex-study-guide/index.html          the guide (dist/site/index.html), with a noindex robots meta added
    mblex-study-guide/agents/index.html   the agent dashboard
    mblex-study-guide/agents/history.json the dashboard's history (if dist/history.json exists)
    mblex-study-guide/data/images/, data/diagrams/, assets.json
                                          the pictures and diagrams, as separate files (dist/site/, from build.py), and their list for sw.js
    mblex-study-guide/sw.js, manifest.webmanifest, icons/
                                          offline and install support (from dist/, see sw.js)
    mblex-study-guide/deploy.json         the deploy record the dashboard and the guide's update check read:
        {"commit", "short", "message", "builtAt", "ciRunUrl", "guideKB", "history": [...last 30]}
Prints "changed" or "unchanged" (site files only, ignoring the record).
"""
import argparse
import hashlib
import json
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROBOTS = '<meta name="robots" content="noindex, nofollow">'


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("site")
    ap.add_argument("--commit", required=True)
    ap.add_argument("--message", default="")
    ap.add_argument("--run-url", default="")
    a = ap.parse_args()

    site = Path(a.site) / "mblex-study-guide"
    guide_out, dash_out, record = site / "index.html", site / "agents" / "index.html", site / "deploy.json"
    pwa = [Path("sw.js"), Path("manifest.webmanifest")] + sorted(p.relative_to(ROOT / "dist") for p in (ROOT / "dist" / "icons").glob("*.png"))
    imgs = lambda: sorted(p for sub in ("images", "diagrams") if (site / "data" / sub).exists() for p in (site / "data" / sub).rglob("*"))
    sums = lambda: (digest(guide_out) + digest(dash_out) + "".join(digest(site / f) for f in pwa)
                    + "".join(str(p.relative_to(site)) + digest(p) for p in imgs() if p.is_file()))
    before = sums()

    built = ROOT / "dist" / "site"  # build.py's live-site variant: pictures as files, not inlined
    guide = (built / "index.html").read_text(encoding="utf-8")
    if 'name="robots"' not in guide:
        guide, n = re.subn(r'(<meta name="viewport"[^>]*>)', r"\1\n" + ROBOTS, guide, count=1)
        if not n:
            guide = guide.replace("<head>", "<head>\n" + ROBOTS, 1)
    dash_out.parent.mkdir(parents=True, exist_ok=True)
    guide_out.write_text(guide, encoding="utf-8")
    dash_out.write_text((ROOT / "dist" / "agents.html").read_text(encoding="utf-8"), encoding="utf-8")
    hist = ROOT / "dist" / "history.json"
    if hist.exists():  # from scripts/build_history.py; the dashboard's History replay reads it
        (dash_out.parent / "history.json").write_text(hist.read_text(encoding="utf-8"), encoding="utf-8")
    for sub in ("images", "diagrams"):  # mirror, so renamed or dropped pictures and diagrams go
        shutil.rmtree(site / "data" / sub, ignore_errors=True)
        if (built / "data" / sub).is_dir():
            shutil.copytree(built / "data" / sub, site / "data" / sub)
    (site / "assets.json").write_bytes((built / "assets.json").read_bytes())
    for f in pwa:  # written by scripts/build.py
        (site / f).parent.mkdir(parents=True, exist_ok=True)
        (site / f).write_bytes((ROOT / "dist" / f).read_bytes())
    changed = before != sums()

    old = json.loads(record.read_text(encoding="utf-8")) if record.exists() else {}
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    entry = {"commit": a.commit, "short": a.commit[:7], "message": a.message.splitlines()[0][:200] if a.message else "",
             "builtAt": now, "ciRunUrl": a.run_url, "changed": changed,
             "guideKB": len(guide.encode("utf-8")) // 1024}
    history = [entry] + [h for h in old.get("history", []) if h.get("commit") != a.commit]
    record.write_text(json.dumps({**entry, "history": history[:30]}, indent=1) + "\n", encoding="utf-8")
    print("changed" if changed else "unchanged")


if __name__ == "__main__":
    main()
