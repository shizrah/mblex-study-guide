#!/usr/bin/env python3
"""Build the live agent dashboard as one self-contained HTML file.

Output: dist/agents.html (dashboard/index.html with dashboard/agents.json inlined,
plus the research-note status of every outline topic for the coverage panel).

With --snapshot it also embeds a snapshot of recent GitHub activity, which the
page shows when it can't reach GitHub (for example as a Claude artifact, whose
sandbox blocks outside requests), including per-step CI results for the last
20 runs. Set GITHUB_TOKEN to avoid the anonymous
60-requests-an-hour limit while building.

Usage:
    python3 scripts/build_dashboard.py [--snapshot]
"""
import json
import os
import re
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
RUN_KEYS = ["id", "name", "status", "conclusion", "head_branch", "head_sha", "event", "display_title",
            "html_url", "created_at", "updated_at", "run_started_at"]


SKIP_STEP = re.compile(r"^(Set up job|Complete job|Post )")
STEP_NAMES = {"Run actions/checkout@v4": "Checkout", "Run actions/setup-python@v5": "Set up Python",
              "Run actions/setup-node@v4": "Set up Node"}


def step_name(n):
    """Same short names as stepName() in dashboard/index.html."""
    return STEP_NAMES.get(n) or re.sub(r" (data|the built page|single-file guide|still run)$", "", re.sub(r"^Run ", "", n))


def ms(stamp):
    return int(datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp() * 1000) if stamp else 0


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
    areas, weights, dg_area = {}, {}, {}
    for a in json.loads((ROOT / "data" / "areas.json").read_text(encoding="utf-8"))["areas"]:
        weights[a["id"]] = a["weight"]
    for d in diagrams:
        dg_area[d.get("area")] = dg_area.get(d.get("area"), 0) + 1
    for a in AREAS:
        body = json.loads((ROOT / "data" / "areas" / f"{a}.json").read_text(encoding="utf-8"))
        live = lambda k: [o for o in body.get(k, []) if o.get("status") != "retired"]
        mix = {}
        for o in live("questions") + live("flashcards"):
            mix[o.get("status")] = mix.get(o.get("status"), 0) + 1
        areas[a] = {"q": len(live("questions")), "c": len(live("flashcards")), "mix": mix}
    jobs, ann = {}, {}
    ci = reg.get("ci", {}).get("workflow")
    for r in [r for r in runs if not ci or r["name"] == ci][:20]:
        js = gh(f"{reg['repo']}/actions/runs/{r['id']}/jobs").get("jobs", [])
        if not js:
            continue
        j = js[0]
        jobs[r["id"]] = {"id": j["id"], "status": j["status"], "conclusion": j["conclusion"], "url": j["html_url"],
                         "s": ms(j.get("started_at")), "e": ms(j.get("completed_at")),
                         "steps": [{"name": step_name(x["name"]), "st": x["status"], "c": x["conclusion"],
                                    "s": ms(x.get("started_at")), "e": ms(x.get("completed_at"))}
                                   for x in j.get("steps", []) if not SKIP_STEP.match(x["name"])]}
        if r["status"] == "completed" and len(ann) < 5:
            notes = [a for a in gh(f"{reg['repo']}/check-runs/{j['id']}/annotations") if a.get("title") == "ci-summary"]
            try:
                ann[r["id"]] = json.loads(notes[0]["message"]) if notes else False
            except ValueError:
                ann[r["id"]] = False
    record = None
    try:
        rec_path = reg.get("deploy", {}).get("record", "mblex-study-guide/deploy.json")
        with urllib.request.urlopen(f"https://raw.githubusercontent.com/{reg['site']['repo']}/main/{rec_path}", timeout=30) as r:
            record = json.load(r)
    except Exception:  # no deploy yet, or offline
        pass
    issues = [{"number": i["number"], "title": i["title"], "state": i["state"], "html_url": i["html_url"],
               "created_at": i["created_at"], "user": {"login": (i.get("user") or {}).get("login")},
               "labels": [{"name": l["name"]} for l in i.get("labels", [])]}
              for i in gh(reg["repo"] + "/issues?state=open&per_page=50") if "pull_request" not in i]
    runlog, deps, dj = [], [], {}
    log_no = reg.get("control", {}).get("runLog")
    if log_no:
        runlog = [{"user": {"login": (c.get("user") or {}).get("login")}, "body": c.get("body", ""), "html_url": c["html_url"]}
                  for c in gh(f"{reg['repo']}/issues/{log_no}/comments?per_page=100")[-60:]]
    deps = [{k: r.get(k) for k in RUN_KEYS} for r in gh(reg["repo"] + "/actions/workflows/deploy-site.yml/runs?per_page=10")["workflow_runs"]]
    last = next((r for r in deps if r["status"] == "completed" and r["conclusion"] != "skipped"), None)
    if last:
        js = gh(f"{reg['repo']}/actions/runs/{last['id']}/jobs").get("jobs", [])
        if js:
            dj[last["id"]] = {"conclusion": js[0]["conclusion"],
                              "steps": [{"name": x["name"], "c": x["conclusion"], "e": ms(x.get("completed_at"))} for x in js[0].get("steps", [])]}
    hist = ROOT / "dist" / "history.json"  # run scripts/build_history.py first to include it
    history = json.loads(hist.read_text(encoding="utf-8")) if hist.exists() else None
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {"taken": now, "record": record, "history": history, "pulls": pulls, "runs": runs, "site": site, "jobs": jobs, "ann": ann,
            "issues": issues, "runlog": runlog, "deps": deps, "dj": dj,
            "content": {"at": None, "targets": targets, "diagrams": len(diagrams), "areas": areas,
                        "weights": weights, "dgArea": dg_area}}


def coverage():
    """Research-note status per outline topic, for the coverage panel (same rules as research_queue.py)."""
    notes = []
    for p in sorted((ROOT / "research").glob("*/*.md")):
        if p.parent.name.startswith("_") or p.name.startswith("_"):
            continue
        m = re.search(r"^- Status:\s*(\S+)", p.read_text(encoding="utf-8"), re.M)
        notes.append({"area": p.parent.name, "slug": p.stem, "status": m.group(1).lower() if m else "unknown"})
    return {"at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "notes": notes}


def inline(obj):
    return json.dumps(obj, separators=(",", ":")).replace("<", "\\u003c")


def main():
    reg = json.loads(REG.read_text(encoding="utf-8"))
    html = SRC.read_text(encoding="utf-8")
    html = html.replace("__REGISTRY__", inline(reg), 1)
    html = html.replace('<script id="cov" type="application/json">null</script>',
                        f'<script id="cov" type="application/json">{inline(coverage())}</script>', 1)
    if "--snapshot" in sys.argv:
        snap = inline(snapshot(reg))
        html = html.replace('<script id="snap" type="application/json">null</script>',
                            f'<script id="snap" type="application/json">{snap}</script>', 1)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} ({len(html) // 1024} KB)")


if __name__ == "__main__":
    main()
