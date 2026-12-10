#!/usr/bin/env python3
"""Changelog fragments: one small file per pull request, folded into CHANGELOG.md later.

Every PR used to add lines under `Unreleased` in CHANGELOG.md, so any two open
PRs conflicted on that one file. Now each PR adds its own file in `changes/`
(see changes/README.md) and nobody edits CHANGELOG.md until a release.

Usage:
    python3 scripts/changelog.py check            # fragments are well formed (validate.py runs this too)
    python3 scripts/changelog.py show             # print the combined Unreleased section
    python3 scripts/changelog.py fold             # move every fragment into Unreleased, delete the fragments
    python3 scripts/changelog.py release 0.3.0    # fold, then rename Unreleased to [0.3.0] - today
    python3 scripts/changelog.py pr-check BASE    # warn (never fail) if a PR edits CHANGELOG.md or adds no fragment

build.py writes the combined changelog to dist/CHANGELOG.md, so the published
build always carries every fragment without anyone touching CHANGELOG.md.
"""
import datetime
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHANGES = ROOT / "changes"
CHANGELOG = ROOT / "CHANGELOG.md"
SECTIONS = ["Added", "Changed", "Fixed", "Removed", "Research", "Security", "Deprecated"]
NAME = re.compile(r"^[a-z0-9][a-z0-9._-]*\.md$")


def fragment_files():
    if not CHANGES.is_dir():
        return []
    return sorted(p for p in CHANGES.glob("*.md") if p.name.lower() != "readme.md")


def parse(path):
    """Return ({section: [bullet, ...]}, [problems])."""
    out, problems, cur = {}, [], None
    if not NAME.match(path.name):
        problems.append(f"{path.name}: name must be lower-case letters, digits, '-', '_' or '.', ending .md")
    lines = path.read_text(encoding="utf-8").splitlines()
    for n, line in enumerate(lines, 1):
        if not line.strip():
            continue
        m = re.match(r"^###\s+(\S.*?)\s*$", line)
        if m:
            cur = m.group(1)
            if cur not in SECTIONS:
                problems.append(f"{path.name}:{n}: unknown heading '### {cur}' (use one of {', '.join(SECTIONS)})")
            out.setdefault(cur, [])
        elif line.startswith("- "):
            if cur is None:
                problems.append(f"{path.name}:{n}: bullet before any '### <Section>' heading")
            else:
                out[cur].append(line)
        elif line.startswith("  ") and cur and out[cur]:
            out[cur][-1] += "\n" + line  # continuation of the previous bullet
        else:
            problems.append(f"{path.name}:{n}: expected '### <Section>' or '- bullet', got: {line[:60]}")
    if not any(out.values()):
        problems.append(f"{path.name}: no bullets")
    return out, problems


def check():
    problems = []
    for p in fragment_files():
        problems += parse(p)[1]
    return problems


def merged_fragments():
    merged = {s: [] for s in SECTIONS}
    for p in fragment_files():
        sections, _ = parse(p)
        for s, bullets in sections.items():
            merged.setdefault(s, []).extend(bullets)
    return merged


def split_changelog():
    """(head up to and including '## [Unreleased]', unreleased body, rest from the next '## ')."""
    text = CHANGELOG.read_text(encoding="utf-8")
    m = re.search(r"^## \[Unreleased\][^\n]*\n", text, re.M)
    if not m:
        sys.exit("changelog: no '## [Unreleased]' heading in CHANGELOG.md")
    nxt = re.search(r"^## ", text[m.end():], re.M)
    end = m.end() + nxt.start() if nxt else len(text)
    return text[:m.end()], text[m.end():end], text[end:]


def render_fragments():
    blocks = []
    for s, bullets in merged_fragments().items():
        if bullets:
            blocks.append(f"### {s}\n" + "\n".join(bullets))
    return "\n\n".join(blocks)


def combined_text():
    """CHANGELOG.md with every fragment placed at the top of Unreleased."""
    head, body, rest = split_changelog()
    frag = render_fragments()
    body = body.strip("\n")
    parts = [p for p in (frag, body) if p]
    return head + "\n" + "\n\n".join(parts) + "\n\n" + rest if parts else head + "\n" + rest


def fold(version=None):
    problems = check()
    if problems:
        sys.exit("changelog: fix these first:\n" + "\n".join(problems))
    text = combined_text()
    if version:
        today = datetime.date.today().isoformat()
        text = text.replace("## [Unreleased]", f"## [Unreleased]\n\n## [{version}] - {today}", 1)
    CHANGELOG.write_text(text, encoding="utf-8")
    files = fragment_files()
    for p in files:
        p.unlink()
    print(f"Folded {len(files)} fragments into CHANGELOG.md" + (f" as {version}" if version else ""))


def pr_check(base):
    """GitHub annotations for a PR; warnings only, so an agent on an old runbook is nudged, not blocked."""
    diff = subprocess.run(["git", "diff", "--name-status", f"{base}...HEAD"], cwd=ROOT,
                          capture_output=True, text=True, check=True).stdout.splitlines()
    changed = {line.split("\t")[-1]: line.split("\t")[0] for line in diff if line}
    added = [f for f, st in changed.items() if f.startswith("changes/") and st.startswith(("A", "M", "R"))
             and not f.lower().endswith("readme.md")]
    if "CHANGELOG.md" in changed and not added:
        print("::warning file=CHANGELOG.md,title=Changelog fragment::Add a file in changes/ instead of editing "
              "CHANGELOG.md (see changes/README.md); that avoids merge conflicts between PRs.")
    elif not added and "CHANGELOG.md" not in changed:
        print("::notice title=Changelog fragment::No changes/*.md fragment in this PR. "
              "Add one unless the change is invisible to readers.")
    print(f"pr-check: {len(added)} fragment(s), CHANGELOG.md {'edited' if 'CHANGELOG.md' in changed else 'untouched'}")


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "check"
    if cmd == "check":
        problems = check()
        for p in problems:
            print(f"ERROR {p}")
        print("FAILED" if problems else f"OK ({len(fragment_files())} fragments)")
        return 1 if problems else 0
    if cmd == "show":
        _, body, _ = split_changelog()
        print("## [Unreleased]\n\n" + "\n\n".join(p for p in (render_fragments(), body.strip("\n")) if p))
        return 0
    if cmd == "fold":
        fold()
        return 0
    if cmd == "release" and len(argv) > 2:
        fold(argv[2].lstrip("v"))
        return 0
    if cmd == "pr-check" and len(argv) > 2:
        pr_check(argv[2])
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
