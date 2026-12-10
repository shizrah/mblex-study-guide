#!/usr/bin/env python3
"""Bundle the app and all data into one self-contained HTML file.

Output: dist/mblex-study-guide.html
It opens straight from disk (no server), works offline after fonts load,
and can be published as a Claude artifact or shared as a single file.

Usage:
    python3 scripts/build.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = ROOT / "dist" / "mblex-study-guide.html"


MIME = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp", ".gif": "image/gif", ".svg": "image/svg+xml"}


def inline_images(text):
    """Swap href="data/images/..." (licensed art, see AGENTS.md) for data: URIs so the build stays one file."""
    import base64, re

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
    css = (ROOT / "assets/css/styles.css").read_text(encoding="utf-8")
    art = (ROOT / "assets/js/art.js").read_text(encoding="utf-8")
    app = (ROOT / "assets/js/app.js").read_text(encoding="utf-8")

    replacements = {
        '<link rel="stylesheet" href="assets/css/styles.css">': f"<style>\n{css}</style>",
        "<!-- build:inline-data -->": f"<script>window.MBLEX_DATA={payload};</script>",
        '<script src="assets/js/art.js"></script>': f"<script>\n{art}</script>",
        '<script src="assets/js/app.js"></script>': f"<script>\n{app}</script>",
    }
    for old, new in replacements.items():
        if old not in html:
            sys.exit(f"build: marker not found in index.html: {old}")
        html = html.replace(old, new)

    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    print(f"Wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
