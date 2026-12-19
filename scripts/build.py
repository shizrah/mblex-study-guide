#!/usr/bin/env python3
"""Bundle the app and all data into one self-contained HTML file.

Output: dist/mblex-study-guide.html (single file) and dist/site/ (live-site page + image files)
It opens straight from disk (no server), works offline after fonts load,
and can be published as a Claude artifact or shared as a single file.

Usage:
    python3 scripts/build.py
"""
import base64
import hashlib
import json
import re
import shutil
import sys
from datetime import datetime, timezone
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = ROOT / "dist" / "mblex-study-guide.html"
SITE = ROOT / "dist" / "site"  # the live-site variant: index.html + data/images/ + assets.json (for sw.js)


MIME = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp", ".gif": "image/gif", ".svg": "image/svg+xml"}  # one map for diagrams and atlas plates


def inline_images(text, inline=True):
    """Swap href="data/images/..." (licensed art, see AGENTS.md) for data: URIs so the build stays one file.
    With inline=False (the live-site build) the hrefs stay as file paths and the images ship next to the page."""
    if not inline:
        return text

    def sub(m):
        f = ROOT / m.group(2)
        b64 = base64.b64encode(f.read_bytes()).decode("ascii")
        return f'{m.group(1)}="data:{MIME.get(f.suffix.lower(), "application/octet-stream")};base64,{b64}"'
    return re.sub(r'((?:xlink:)?href)="(data/images/[^"]+)"', sub, text)


# Diagrams the live-site page keeps inline: the body map (assets/js/bodymap.js) reads this one's
# zones when it starts. Every other diagram ships as data/diagrams/<id>.js and is loaded the first
# time it is shown (assets/js/app.js fig()), which keeps about 1.8 MB out of the page itself.
EAGER = {"path-endangerment"}


def lazy_diagram(d, svg):
    """Live-site build: what the page needs about a diagram before its art loads, plus the art as a
    small script (a script, not fetch(), so it also loads when the saved page is opened from disk)."""
    m = re.search(r'viewBox="([^"]+)"', svg)
    vb = [float(x) for x in re.split(r"[\s,]+", m.group(1).strip())] if m else []
    labels = list(dict.fromkeys(unescape(x) for x in re.findall(r'data-label="([^"]*)"', svg)))
    src = f"data/diagrams/{d['id']}.js"
    js = "MBLEX_DG(" + json.dumps(d["id"]) + "," + json.dumps(svg, ensure_ascii=False).replace("</", "<\\/") + ");\n"
    return src, {"src": src, "ar": round(vb[2] / vb[3], 4) if len(vb) == 4 and vb[3] else 1.5,
                 "labels": labels, "nl": svg.count('class="lbl"'),
                 "mo": bool(re.search(r"animation:[^;}]*infinite", svg)), "_js": js}


def main():
    build(inline=True)
    build(inline=False)
    copy_pwa(build_commit())

    import changelog  # scripts/changelog.py: CHANGELOG.md plus every changes/*.md fragment
    (OUT.parent / "CHANGELOG.md").write_text(changelog.combined_text(), encoding="utf-8")


TIERS = {"official": "Official, regulatory and government sources", "textbook": "Open textbooks and reference texts",
         "professional": "Professional associations, research and health agencies", "image": "Image sources",
         "third-party": "Other sources"}


def sources_list(areas, diagrams):
    """The About > Sources dialog: every source an item, diagram or atlas structure cites (data/sources.json),
    with how many items cite it and in which areas, plus the image credits. Built here so it never drifts."""
    reg = json.loads((DATA / "sources.json").read_text(encoding="utf-8"))["sources"]
    n, where = {}, {}
    def cite(x, place):
        if x.get("status") == "retired":
            return
        for s in x.get("sources", []):
            n[s["id"]] = n.get(s["id"], 0) + 1
            where.setdefault(s["id"], set()).add(place)
    for a in areas:
        for k in ("topics", "facts", "flashcards", "questions"):
            for x in a.get(k, []):
                cite(x, a["name"])
    for d in diagrams:
        cite(d, "Diagrams")
    atlas = DATA / "atlas"
    plates = []
    if (atlas / "index.json").exists():
        for sy in json.loads((atlas / "index.json").read_text(encoding="utf-8"))["systems"]:
            for x in json.loads((atlas / sy["file"]).read_text(encoding="utf-8")).get("items", []):
                cite(x, "Atlas")
        plates = json.loads((atlas / "plates.json").read_text(encoding="utf-8"))["plates"]
        for p in plates:
            cite(p, "Atlas")
    groups = []
    for tier, name in TIERS.items():
        rows = sorted(({"t": r["title"], "p": r.get("publisher", ""), "u": r["url"], "a": r.get("accessed", ""),
                        "n": n[r["id"]], "w": sorted(where[r["id"]])} for r in reg if r.get("tier") == tier and r["id"] in n),
                      key=lambda r: (r["p"].lower(), r["t"].lower()))
        if rows:
            groups.append({"name": name, "rows": rows})
    credits = {}  # credit text -> image titles; renders' credits are not shown under the pictures, so this list is their attribution
    for x in [*diagrams, *plates]:
        c = (x.get("credit") or "").strip()
        if c and "original" not in c.lower()[:40]:
            credits.setdefault(c, []).append(x["title"])
    return {"groups": groups, "credits": sorted(({"t": sorted(set(t), key=str.lower), "c": c} for c, t in credits.items()), key=lambda c: c["t"][0].lower()),
            "total": sum(len(g["rows"]) for g in groups), "listed": len(reg)}


def build(inline):
    """inline=True: the single-file guide (OUT), works anywhere, incl. as a Claude artifact.
    inline=False: the live-site page (SITE), same page with images as separate files, so phones
    download about a third as much up front and only fetch a picture when it is shown."""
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
    lazy = {}  # live-site build: diagram file -> script text, written next to the page
    if reg.exists():
        for d in json.loads(reg.read_text(encoding="utf-8"))["diagrams"]:
            svg = inline_images((DATA / d["file"]).read_text(encoding="utf-8"), inline)
            if inline or d["id"] in EAGER:
                diagrams.append({**d, "svg": svg})
            else:
                src, meta = lazy_diagram(d, svg)
                lazy[src] = meta.pop("_js")
                diagrams.append({**d, **meta})
    payload = json.dumps({"areas": areas, "plan": plan, "diagrams": diagrams}, ensure_ascii=False, separators=(",", ":"))
    payload = payload.replace("</", "<\\/")  # keep </script> out of the inline JSON

    html = (ROOT / "index.html").read_text(encoding="utf-8")
    html = inline_atlas(html, inline, lazy)
    srcs = json.dumps(sources_list(areas, diagrams), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    if inline:
        srcs_tag = f"<script>window.MBLEX_SOURCES={srcs};</script>"
    else:  # live site: a small script loaded when the Sources dialog first opens; the hash keeps caches honest
        rel = f"data/diagrams/sources-{hashlib.sha1(srcs.encode()).hexdigest()[:10]}.js"
        lazy[rel] = f"window.MBLEX_SOURCES={srcs};\n"
        srcs_tag = f"<script>window.MBLEX_SOURCES_SRC={json.dumps(rel)};</script>"
    css = (ROOT / "assets/css/styles.css").read_text(encoding="utf-8")
    art = (ROOT / "assets/js/art.js").read_text(encoding="utf-8")
    app = (ROOT / "assets/js/app.js").read_text(encoding="utf-8")
    bodymap = (ROOT / "assets/js/bodymap.js").read_text(encoding="utf-8")
    study = (ROOT / "assets/js/study.js").read_text(encoding="utf-8")
    sync_cfg = (ROOT / "assets/js/sync-config.js").read_text(encoding="utf-8")
    sync_js = (ROOT / "assets/js/sync.js").read_text(encoding="utf-8")
    addons = {n: (ROOT / f"assets/js/{n}.js").read_text(encoding="utf-8") for n in ("backup", "stars", "reset", "about", "speech", "search", "views", "pwa")}

    replacements = {
        '<link rel="stylesheet" href="assets/css/styles.css">': f"<style>\n{css}</style>",
        "<!-- build:sources -->": srcs_tag,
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

    out = OUT if inline else SITE / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    note = ""
    if not inline:
        imgs = sorted(set(re.findall(r'(data/images/[^"\\]+?\.(?:webp|png|jpe?g|gif|svg))', html + "".join(lazy.values()))))
        shutil.rmtree(SITE / "data", ignore_errors=True)
        for rel in imgs:
            (SITE / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / rel, SITE / rel)
        for rel, js in lazy.items():
            (SITE / rel).parent.mkdir(parents=True, exist_ok=True)
            (SITE / rel).write_text(js, encoding="utf-8")
        imgs = sorted(imgs + list(lazy))  # sw.js saves both for offline use
        (SITE / "assets.json").write_text(json.dumps(imgs, indent=0) + "\n", encoding="utf-8")
        note = f" + {len(imgs) - len(lazy)} images, {sum((ROOT / r).stat().st_size for r in imgs if r not in lazy) // 1024} KB + {len(lazy)} diagrams loaded when shown, {sum(len(j.encode()) for j in lazy.values()) // 1024} KB"
    print(f"Wrote {out.relative_to(ROOT)} ({out.stat().st_size // 1024} KB{note})")



def copy_pwa(version):
    """Offline and install files that sit next to the page on the live site (assets/js/pwa.js loads them)."""
    sw = (ROOT / "sw.js").read_text(encoding="utf-8")
    if "const VERSION = 'dev';" not in sw:
        sys.exit("build: VERSION marker not found in sw.js")
    for dist in (OUT.parent, SITE):  # dist/site/ is then a complete copy of the live site's guide folder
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


def inline_atlas(html, inline=True, lazy=None):
    """Inline the anatomy atlas (data/atlas, assets/js/atlas.js, assets/css/atlas.css) if index.html uses it.
    Live-site build (inline=False): the plates (pictures, markers and region outlines, most of the atlas
    data) go to their own script, data/diagrams/atlas-plates-<hash>.js, added to `lazy`; atlas.js loads it
    when the Atlas view first opens. The hash in the name keeps a cached copy from pairing with newer
    structure data after a deploy (sw.js keeps data/diagrams/ files in its long-lived cache)."""
    marker = "<!-- build:atlas-data -->"
    if marker not in html:
        return html
    atlas = DATA / "atlas"
    index = json.loads((atlas / "index.json").read_text(encoding="utf-8"))
    systems = [{**s, **json.loads((atlas / s["file"]).read_text(encoding="utf-8"))} for s in index["systems"]]
    plates = json.loads((atlas / "plates.json").read_text(encoding="utf-8"))["plates"]
    for p in plates:
        img = ROOT / p["image"]
        if inline:
            p["image"] = f"data:{MIME[img.suffix.lower()]};base64," + base64.b64encode(img.read_bytes()).decode()
    regions = json.loads((atlas / "regions.json").read_text(encoding="utf-8")) if (atlas / "regions.json").exists() else None
    cited = {s["id"] for sy in systems for x in sy.get("items", []) for s in x.get("sources", [])}
    if regions:  # the body-region pane's endangerment sites and conditions (assets/js/bodymap.js)
        cited |= {s["id"] for x in regions["sites"] for s in x.get("sources", [])}
        cited |= {s["id"] for r in regions["regions"] for c in r.get("conditions", []) for s in c.get("sources", [])}
    cited |= {s["id"] for p in plates for s in p.get("sources", [])}
    sources = [s for s in json.loads((DATA / "sources.json").read_text(encoding="utf-8"))["sources"] if s["id"] in cited]
    data = {"systems": systems, "plates": plates, "sources": sources, **({"regions": regions} if regions else {})}
    if not inline and lazy is not None:
        js = "MBLEX_ATLAS_PLATES(" + json.dumps(plates, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + ");\n"
        src = f"data/diagrams/atlas-plates-{hashlib.sha1(js.encode()).hexdigest()[:10]}.js"
        lazy[src] = js
        data = {"systems": systems, "platesSrc": src, "sources": sources, **({"regions": regions} if regions else {})}
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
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
