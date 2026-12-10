# CLAUDE.md

@AGENTS.md

The shared rules above apply in full. This file adds what is specific to Claude.

## Claude's role in the dual-model workflow

Claude is the **builder and editor**: turning research notes into valid JSON content, writing and reviewing questions for item quality, changing the app, running validation and the build, and opening pull requests. Perplexity is the **researcher**: finding and citing current sources. See `docs/dual-model-workflow.md`.

- When you turn a note from `research/` into content, carry its citations into `sources` and set `author` to whoever drafted the wording.
- When you draft content without a source in hand, mark it `needs-source`. Don't mark it `draft` from memory alone.
- If the Perplexity connector is available in your session, you may use it to find sources, but record the real source URL in `data/sources.json`, never a Perplexity answer link.
- When reviewing items Perplexity drafted, apply `docs/content-review-checklist.md` and set `reviewedBy: "claude"` only for items that pass.

## Commands

```bash
python3 scripts/validate.py           # must print OK
python3 scripts/validate.py --strict  # also fails on warnings (use before tagging a release)
python3 scripts/build.py              # writes dist/mblex-study-guide.html
node scripts/smoke_test.mjs           # headless check of the built page (Playwright)
python3 scripts/agent_queue.py status # what each agent would do next (docs/agents/)
python3 -m http.server 8000           # then open http://localhost:8000
```

## Conventions

- Vanilla HTML/CSS/JS, no framework, no build step needed to run in dev. Keep it that way unless asked.
- Keep the app working from a single bundled file (`dist/`), so it can be published as a Claude artifact.
- Commits: short imperative subject, e.g. `content: add 12 pathology questions`, `app: add review-misses mode`, `docs: ...`, `fix: ...`.
- Work on a branch and open a PR; the person reviews and merges.
