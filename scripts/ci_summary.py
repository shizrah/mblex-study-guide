#!/usr/bin/env python3
"""Summarise a CI run for people and for the live agent dashboard.

Run as the last step of .github/workflows/validate.yml (with `if: always()`).
It reads the outcome of each earlier step from environment variables, counts the
content, and then:

- writes a Markdown table to $GITHUB_STEP_SUMMARY (shown on the run's page), and
- prints one `::notice title=ci-summary::{json}` annotation. Annotations on a
  public repo can be read without signing in, so dashboard/index.html reads this
  JSON to show validation warnings and content counts per run.

Environment (all optional):
    STEP_<NAME>=success|failure|skipped|cancelled   outcome of each step
    VALIDATE_LOG=path   output of scripts/validate.py, to count WARN / ERROR lines
    GUIDE=path          the built guide, to report its size

Usage:
    python3 scripts/ci_summary.py
"""
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"


def counts():
    out = {"questions": 0, "flashcards": 0, "status": {}, "areas": {}}
    index = json.loads((DATA / "areas.json").read_text(encoding="utf-8"))
    for a in index["areas"]:
        body = json.loads((DATA / a["file"]).read_text(encoding="utf-8"))
        q = [o for o in body.get("questions", []) if o.get("status") != "retired"]
        c = [o for o in body.get("flashcards", []) if o.get("status") != "retired"]
        out["questions"] += len(q)
        out["flashcards"] += len(c)
        out["areas"][a["id"]] = [len(q), len(c)]
        for o in q + c:
            s = o.get("status", "?")
            out["status"][s] = out["status"].get(s, 0) + 1
    reg = DATA / "diagrams.json"
    out["diagrams"] = len(json.loads(reg.read_text(encoding="utf-8")).get("diagrams", [])) if reg.exists() else 0
    return out


def main():
    steps = {k[5:].lower(): v for k, v in sorted(os.environ.items()) if k.startswith("STEP_") and v}
    warnings, errors = [], 0
    log = os.environ.get("VALIDATE_LOG")
    if log and Path(log).exists():
        for line in Path(log).read_text(encoding="utf-8", errors="replace").splitlines():
            if line.startswith("WARN"):
                warnings.append(line[4:].strip()[:160])
            elif line.startswith("ERROR"):
                errors += 1
    guide = Path(os.environ.get("GUIDE", ROOT / "dist" / "mblex-study-guide.html"))
    try:
        c = counts()
    except Exception as e:  # a broken data file must not hide the summary
        c = {"error": str(e)[:200]}
    summary = {
        "v": 1,
        "steps": steps,
        "ok": all(v in ("success", "skipped") for v in steps.values()),
        "warnings": len(warnings),
        "warningText": warnings[:5],
        "errors": errors,
        "guideKB": guide.stat().st_size // 1024 if guide.exists() else None,
        "content": c,
    }

    md = ["### CI summary", "", "| Step | Result |", "|---|---|"]
    icon = {"success": "✅ passed", "failure": "❌ failed", "skipped": "⏭️ skipped", "cancelled": "⏹️ cancelled"}
    md += [f"| {k.replace('_', ' ')} | {icon.get(v, v)} |" for k, v in steps.items()]
    md += ["", f"Validation: {errors} errors, {len(warnings)} warnings."]
    md += [f"- {w}" for w in warnings[:5]]
    if "questions" in c:
        md += ["", f"Content: {c['questions']} questions, {c['flashcards']} flashcards, {c['diagrams']} diagrams. "
               + ", ".join(f"{k} {v}" for k, v in sorted(c["status"].items())) + "."]
    if summary["guideKB"]:
        md += [f"Built guide: {summary['guideKB']} KB."]
    out = os.environ.get("GITHUB_STEP_SUMMARY")
    if out:
        with open(out, "a", encoding="utf-8") as f:
            f.write("\n".join(md) + "\n")
    else:
        print("\n".join(md))
    # One line, no newlines; % and newlines would need escaping in workflow commands.
    print("::notice title=ci-summary::" + json.dumps(summary, separators=(",", ":")).replace("%", "%25"))


if __name__ == "__main__":
    main()
