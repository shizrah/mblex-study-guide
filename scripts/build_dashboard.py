#!/usr/bin/env python3
"""Build the live agent dashboard as one self-contained HTML file.

Output: dist/agents.html (dashboard/index.html with dashboard/agents.json inlined).

With --snapshot it also embeds a snapshot of recent GitHub activity, which the
page shows when it can't reach GitHub (for example as a Claude artifact, whose
sandbox blocks outside requests). Set GITHUB_TOKEN to avoid the anonymous
60-requests-an-hour limit while building.

Usage:
    python3 scripts/build_dashboard.py [--snapshot]
"""
import json
import os
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "dashboard" / "index.html"
REG = ROOT / "dashboard" / "agents.json"
OUT = ROOT / "dist" / "agents.html"
AREAS = ["asmt", "eth", "ben", "prac", "path", "kin", "ap"]
PR_KEYS = ["number", "title", "state", "html_url", "created_at", "updated_at", "closed_at", "merged_at"]
RUN_KEYS = ["id", "name", "status", "conclusion", "head_branch", "event", "display_title",
            "html_url", "created_at", "updated_at", "run_started_at"]


def gh(path):
    req = urllib.request.Request("https://api.github.com/repos/" + path,
                                 headers={"Accept": "application/vnd.github+json", "User-Agent": "mblex-dashboard-build"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", "Bearer " + token)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def snapshot(reg):
    pulls = [{**{k: p.get(k) for k in PR_KEYS}, "head": {"ref": p["head"]["ref"]}}
             for p in gh(reg["repo"] + "/pulls?state=all&sort=updated&direction=desc&per_page=40")]
    runs = [{k: r.get(k) for k in RUN_KEYS} for r in gh(reg["repo"] + "/actions/runs?per_page=30")["workflow_runs"]]
    site = [{k: r.get(k) for k in RUN_KEYS} for r in gh(reg["site"]["repo"] + "/actions/runs?per_page=15")["workflow_runs"]]
    targets = json.loads((ROOT / "research" / "targets.json").read_text(encoding="utf-8"))["areas"]
    diagrams = json.loads((ROOT / "data" / "diagrams.json").read_text(encoding="utf-8")).get("diagrams", [])
    areas = {}
    for a in AREAS:
        body = json.loads((ROOT / "data" / "areas" / f"{a}.json").read_text(encoding="utf-8"))
        live = lambda k: [o for o in body.get(k, []) if o.get("status") != "retired"]
        mix = {}
        for o in live("questions") + live("flashcards"):
            mix[o.get("status")] = mix.get(o.get("status"), 0) + 1
        areas[a] = {"q": len(live("questions")), "c": len(live("flashcards")), "mix": mix}
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {"taken": now, "pulls": pulls, "runs": runs, "site": site,
            "content": {"at": None, "targets": targets, "diagrams": len(diagrams), "areas": areas}}


def inline(obj):
    return json.dumps(obj, separators=(",", ":")).replace("<", "\\u003c")


def main():
    reg = json.loads(REG.read_text(encoding="utf-8"))
    html = SRC.read_text(encoding="utf-8")
    html = html.replace("__REGISTRY__", inline(reg), 1)
    if "--snapshot" in sys.argv:
        snap = inline(snapshot(reg))
        html = html.replace('<script id="snap" type="application/json">null</script>',
                            f'<script id="snap" type="application/json">{snap}</script>', 1)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} ({len(html) // 1024} KB)")


if __name__ == "__main__":
    main()
