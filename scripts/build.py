#!/usr/bin/env python3
"""Bundle the app and all data into one self-contained HTML file.

Output: dist/mblex-study-guide.html
It opens straight from disk (no server), works offline after fonts load,
and can be published as a Claude artifact or shared as a single file.

Usage:
    python3 scripts/build.py
"""
import base64
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = ROOT / "dist" / "mblex-study-guide.html"


MIME = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp", ".gif": "image/gif", ".svg": "image/svg+xml"}  # one map for diagrams and atlas plates


def inline_images(text):
    """Swap href="data/images/..." (licensed art, see AGENTS.md) for data: URIs so the build stays one file."""
    import re

    def sub(m):
        f = ROOT / m.group(2)
        b64 = base64.b64encode(f.read_bytes()).decode("ascii")
        return f'{m.group(1)}="data:{MIME.get(f.suffix.lower(), "application/octet-stream")};base64,{b64}"'
    return re.sub(r'((?:xlink:)?href)="(data/images/[^"]+)"', sub, text)


def main():
    index = json.loads((DATA / "areas.json").read_text(encoding="utf-8"))
    areas = []
    for a in index["areas"]:
        body = json.loads((DATA / a["file"]).read_text(encoding="utf-8"))
        rat = DATA / "rationales" / f"{a['id']}.json"  # why each wrong option is wrong, merged by question id
        body["rationales"] = json.loads(rat.read_text(encoding="utf-8"))["rationales"] if rat.exists() else []
        areas.append({**a, **body})
    plan = json.loads((DATA / "study-plan.json").read_text(encoding="utf-8"))
    diagrams = []
    reg = DATA / "diagrams.json"
    if reg.exists():
        for d in json.loads(reg.read_text(encoding="utf-8"))["diagrams"]:
            svg = inline_images((DATA / d["file"]).read_text(encoding="utf-8"))
            diagrams.append({**d, "svg": svg})
    payload = json.dumps({"areas": areas, "plan": plan, "diagrams": diagrams}, ensure_ascii=False, separators=(",", ":"))
    payload = payload.replace("</", "<\\/")  # keep </script> out of the inline JSON

    html = (ROOT / "index.html").read_text(encoding="utf-8")
    html = inline_atlas(html)
    css = (ROOT / "assets/css/styles.css").read_text(encoding="utf-8")
    art = (ROOT / "assets/js/art.js").read_text(encoding="utf-8")
    app = (ROOT / "assets/js/app.js").read_text(encoding="utf-8")
    bodymap = (ROOT / "assets/js/bodymap.js").read_text(encoding="utf-8")
    study = (ROOT / "assets/js/study.js").read_text(encoding="utf-8")
    sync_cfg = (ROOT / "assets/js/sync-config.js").read_text(encoding="utf-8")
    sync_js = (ROOT / "assets/js/sync.js").read_text(encoding="utf-8")
    addons = {n: (ROOT / f"assets/js/{n}.js").read_text(encoding="utf-8") for n in ("stars", "reset", "speech", "search", "views", "pwa")}

    replacements = {
        '<link rel="stylesheet" href="assets/css/styles.css">': f"<style>\n{css}</style>",
        "<!-- build:inline-data -->": f"<script>window.MBLEX_DATA={payload};</script>",
        '<script src="assets/js/art.js"></script>': f"<script>\n{art}</script>",
        '<script src="assets/js/app.js"></script>': f"<script>\n{app}</script>",
        '<script src="assets/js/bodymap.js"></script>': f"<script>\n{bodymap}</script>",
        '<script src="assets/js/study.js"></script>': f"<script>\n{study}</script>",
        '<script src="assets/js/sync-config.js"></script>': f"<script>\n{sync_cfg}</script>",
        '<script src="assets/js/sync.js"></script>': f"<script>\n{sync_js}</script>",
        **{f'<script src="assets/js/{n}.js"></script>': f"<script>\n{js}</script>" for n, js in addons.items()},
        # the favicon goes inline so the single file shows it anywhere (the live site also gets icons/ for installs)
        '<link rel="icon" type="image/png" href="icons/favicon-32.png">': '<link rel="icon" type="image/png" href="data:image/png;base64,'
        + base64.b64encode((ROOT / "icons/favicon-32.png").read_bytes()).decode("ascii") + '">',
    }
    for old, new in replacements.items():
        if old not in html:
            sys.exit(f"build: marker not found in index.html: {old}")
        html = html.replace(old, new)

    # Build stamp: the commit this page was built from. The nightly site health check
    # (scripts/site_health.py) reads it from the live page to tell whether the site is behind main.
    built = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    html = html.replace('<meta charset="utf-8">', f'<meta charset="utf-8">\n<meta name="mblex-build" content="{build_commit()}">\n<meta name="mblex-built" content="{built}">', 1)

    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    print(f"Wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size // 1024} KB)")

    copy_pwa(build_commit())

    import changelog  # scripts/changelog.py: CHANGELOG.md plus every changes/*.md fragment
    (OUT.parent / "CHANGELOG.md").write_text(changelog.combined_text(), encoding="utf-8")



def copy_pwa(version):
    """Offline and install files that sit next to the page on the live site (assets/js/pwa.js loads them)."""
    dist = OUT.parent
    sw = (ROOT / "sw.js").read_text(encoding="utf-8")
    if "const VERSION = 'dev';" not in sw:
        sys.exit("build: VERSION marker not found in sw.js")
    (dist / "sw.js").write_text(sw.replace("const VERSION = 'dev';", f"const VERSION = '{version[:12]}';"), encoding="utf-8")
    shutil.copyfile(ROOT / "manifest.webmanifest", dist / "manifest.webmanifest")
    shutil.copytree(ROOT / "icons", dist / "icons", dirs_exist_ok=True)


def build_commit():
    """The checked-out commit. `git rev-parse HEAD` first: in a workflow_run job GITHUB_SHA can name a newer main."""
    import os
    import subprocess
    try:
        sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
        if sha:
            return sha
    except (OSError, subprocess.CalledProcessError):
        pass
    return os.environ.get("GITHUB_SHA", "unknown")


def inline_atlas(html):
    """Inline the anatomy atlas (data/atlas, assets/js/atlas.js, assets/css/atlas.css) if index.html uses it."""
    marker = "<!-- build:atlas-data -->"
    if marker not in html:
        return html
    atlas = DATA / "atlas"
    index = json.loads((atlas / "index.json").read_text(encoding="utf-8"))
    systems = [{**s, **json.loads((atlas / s["file"]).read_text(encoding="utf-8"))} for s in index["systems"]]
    plates = json.loads((atlas / "plates.json").read_text(encoding="utf-8"))["plates"]
    for p in plates:
        img = ROOT / p["image"]
        p["image"] = f"data:{MIME[img.suffix.lower()]};base64," + base64.b64encode(img.read_bytes()).decode()
    cited = {s["id"] for sy in systems for x in sy.get("items", []) for s in x.get("sources", [])}
    cited |= {s["id"] for p in plates for s in p.get("sources", [])}
    sources = [s for s in json.loads((DATA / "sources.json").read_text(encoding="utf-8"))["sources"] if s["id"] in cited]
    payload = json.dumps({"systems": systems, "plates": plates, "sources": sources}, ensure_ascii=False, separators=(",", ":"))
    payload = payload.replace("</", "<\\/")
    css = (ROOT / "assets/css/atlas.css").read_text(encoding="utf-8")
    js = (ROOT / "assets/js/atlas.js").read_text(encoding="utf-8")
    for old, new in {
        marker: f"<script>window.MBLEX_ATLAS_DATA={payload};</script>",
        '<link rel="stylesheet" href="assets/css/atlas.css">': f"<style>\n{css}</style>",
        '<script src="assets/js/atlas.js"></script>': f"<script>\n{js}</script>",
    }.items():
        if old not in html:
            sys.exit(f"build: marker not found in index.html: {old}")
        html = html.replace(old, new)
    return html


if __name__ == "__main__":
    main()
