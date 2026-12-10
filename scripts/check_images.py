#!/usr/bin/env python3
"""Keep images and the built guide small enough to load quickly on a phone.

Checks every SVG, PNG, JPEG, WebP and GIF under data/ and assets/, and the
built guide if it exists, against size budgets:

    kind           warn above   fail above
    SVG            500 KB       1.5 MB
    raster image   250 KB       1 MB
    built guide    8 MB         15 MB      (dist/mblex-study-guide.html)

Usage:
    python3 scripts/check_images.py           # report; exit 1 if anything is over a hard limit
    python3 scripts/check_images.py --fix     # also shrink files in place, losslessly where possible
    python3 scripts/check_images.py --github  # emit GitHub warning/error annotations (CI)

--fix on SVG: drops comments and metadata, drops line breaks between tags and
rounds coordinates with 3+ decimals to 2 (invisible at screen size). On PNG it
re-saves with maximum compression; on JPEG and WebP over the warning size it
re-encodes at quality 82. It needs Pillow for raster files and only writes a
file when the result is smaller. Generated diagrams (scripts/draw_realistic.py,
scripts/make_diagrams.py) are rewritten by their generator, so fix the
generator too if one of those keeps growing.
"""
import argparse
import io
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KB = 1024
BUDGET = {"svg": (500 * KB, 1536 * KB), "raster": (250 * KB, 1024 * KB), "guide": (8 * 1024 * KB, 15 * 1024 * KB)}
RASTER = {".png", ".jpg", ".jpeg", ".webp", ".gif"}


def human(n):
    return f"{n / 1024 / 1024:.1f} MB" if n >= 1024 * KB else f"{n // KB} KB"


def minify_svg(text):
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = re.sub(r"<metadata\b.*?</metadata>", "", text, flags=re.S)
    # line breaks between tags, but never inside <text> (whitespace there is rendered)
    parts = re.split(r"(<text\b.*?</text>)", text, flags=re.S)
    text = "".join(s if s.startswith("<text") else re.sub(r">\n\s*<", "><", s) for s in parts)

    def round_attr(m):
        return re.sub(r"(-?\d+\.\d{3,})", lambda n: f"{float(n.group(1)):.2f}".rstrip("0").rstrip("."), m.group(0))
    # only inside attribute values, never in <style> or text content
    return re.sub(r'=\"[^\"]*\d\.\d{3}[^\"]*\"', round_attr, text).strip() + "\n"


def fix_raster(path, size):
    try:
        from PIL import Image
    except ImportError:
        return None, "Pillow not installed (pip install Pillow)"
    ext = path.suffix.lower()
    if ext == ".gif":
        return None, "GIF left as is"
    img = Image.open(path)
    buf = io.BytesIO()
    if ext == ".png":
        img.save(buf, "PNG", optimize=True)
    elif size > BUDGET["raster"][0]:
        img.save(buf, "JPEG" if ext in (".jpg", ".jpeg") else "WEBP", quality=82, optimize=True)
    else:
        return None, "under budget"
    return buf.getvalue(), None


def files():
    for base in ("data", "assets"):
        for p in sorted((ROOT / base).rglob("*")):
            if p.is_file() and (p.suffix.lower() == ".svg" or p.suffix.lower() in RASTER):
                yield p


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--fix", action="store_true", help="shrink files in place")
    ap.add_argument("--github", action="store_true", help="GitHub annotations")
    args = ap.parse_args()

    warns, errors, saved, total = [], [], 0, 0
    for p in files():
        rel = p.relative_to(ROOT).as_posix()
        size = p.stat().st_size
        kind = "svg" if p.suffix.lower() == ".svg" else "raster"
        if args.fix:
            if kind == "svg":
                new = minify_svg(p.read_text(encoding="utf-8")).encode("utf-8")
                note = None
            else:
                new, note = fix_raster(p, size)
            if new is not None and len(new) < size:
                p.write_bytes(new)
                saved += size - len(new)
                print(f"fixed {rel}: {human(size)} -> {human(len(new))}")
                size = len(new)
            elif note and size > BUDGET[kind][0]:
                print(f"skip  {rel}: {note}")
        total += size
        warn_at, fail_at = BUDGET[kind]
        if size > fail_at:
            errors.append((rel, f"{human(size)} is over the {human(fail_at)} limit for {kind} files"))
        elif size > warn_at:
            warns.append((rel, f"{human(size)} is over the {human(warn_at)} budget for {kind} files"))

    guide = ROOT / "dist" / "mblex-study-guide.html"
    if guide.exists():
        size = guide.stat().st_size
        warn_at, fail_at = BUDGET["guide"]
        if size > fail_at:
            errors.append(("dist/mblex-study-guide.html", f"built guide is {human(size)}, over the {human(fail_at)} limit"))
        elif size > warn_at:
            warns.append(("dist/mblex-study-guide.html", f"built guide is {human(size)}, over the {human(warn_at)} budget"))

    hint = " Run python3 scripts/check_images.py --fix, or resize or simplify the image."
    for rel, msg in warns:
        print(f"::warning file={rel},title=Image size::{msg}.{hint}" if args.github else f"WARN  {rel}: {msg}")
    for rel, msg in errors:
        print(f"::error file={rel},title=Image size::{msg}.{hint}" if args.github else f"ERROR {rel}: {msg}")
    line = f"Images: {sum(1 for _ in files())} files, {human(total)} in all"
    if guide.exists():
        line += f"; built guide {human(guide.stat().st_size)}"
    if args.fix:
        line += f"; saved {human(saved)}"
    print(line + (f"; {len(warns)} over budget" if warns else "") + (f"; {len(errors)} over the limit" if errors else ""))
    print("FAILED" if errors else "OK")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
