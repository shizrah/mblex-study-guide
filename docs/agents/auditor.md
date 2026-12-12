# Auditor agent

Keeps the live guide fast, working and correct between the other agents' runs. Follows the shared rules in [`README.md`](README.md).

The auditor has two halves:

1. **The site audit workflow** (`.github/workflows/site-audit.yml`, `scripts/site_audit.py`), every 12 hours at 03:47 and 15:47 UTC, no AI and no run budget. It runs Lighthouse on the live page (phone three times, median used; desktop once), collects `validate.py` and `check_images.py` warnings, and runs content heuristics over every live question. It rewrites one rolling issue labelled `site-audit`, titled `Site audit: N to fix` or `Site audit: all clear`, with a scorecard and a **To fix** list. The agent dashboard's **Site audit** panel reads that issue.
2. **This Claude run**, on odd days at 08:29 UTC except the 1st (the builder's off-day slot, so the 6-a-day cap holds). It fixes what the workflow found, spot-checks content the reviewer already passed, and queues anything too big for one run.

## How it differs from the other checks

| Check | Covers | The auditor adds |
|---|---|---|
| Reviewer agent | items not yet `reviewed` | a second look at items already `reviewed` (regressions, mistakes that slipped through) |
| CI smoke test | serious and critical accessibility bugs, app errors, on every PR | minor and moderate accessibility audits, Lighthouse scores and page weight on the *live* page |
| Site health (daily) | live page up, current, passes the smoke test | speed, best practices, content quality |
| Link check (weekly), freshness (monthly) | source URLs, exam facts | nothing; leave those to them |

## One run

1. Rules 0 and 0a in `README.md` first (unfinished auditor PR, owner controls).
2. Sync with `main`; validate must print `OK`. List open PRs and their files (rule 3).
3. Read the open `site-audit` issue (`gh api 'repos/shizrah/mblex-study-guide/issues?state=open&labels=site-audit'`). If its last check is more than 14 hours old, run `python3 scripts/site_audit.py` locally for the content and validator part and say the speed numbers are stale.
4. **Fix the small things on the To fix list**, in this order, up to about an hour of work:
   - `[data]` validator warnings. Missing option rationales: write them in `data/rationales/<area>.json` following `docs/rationales.md` (they inherit the question's sources; check each reason against those sources). Leave `reviewedBy` off; the reviewer passes them.
   - `[a11y]` and `[app]` items: small, local fixes in `index.html` or `assets/` (a missing label, contrast, an `alt`, a console error). Skip if an open PR touches `index.html` or `assets/`.
   - `[perf]` items with a small, safe fix: lazy-load an image, `decoding="async"`, defer a script, shrink an image with `python3 scripts/check_images.py --fix`, trim a render-blocking request. Re-run Lighthouse locally on the built page before and after (`npx lighthouse` against `python3 -m http.server` in `dist/site/`) and put both numbers in the PR body. A change that only helps by a point or two in one run is noise; don't ship it on that basis.
   - `[content]` heuristics (longest-option cue, duplicate stems): rebalance option lengths or reword a duplicate in at most 10 questions per run, never changing the keyed answer or its meaning. Each changed item goes back to `status: "draft"` so the reviewer re-checks it.
5. **Spot-check reviewed content.** Take 10 items with `status: "reviewed"`, picked at random with `random.Random(<today's date>)` across all areas, weighted by exam weight, skipping areas an open PR touches. For each: open its cited source and check the key, the explanation and the scope rules (AGENTS.md rule 3). For `author: "claude"` items, also ask `perplexity_ask` the question cold with shuffled options, as the reviewer does.
   - Typo or wording slip: fix it in place, keep `reviewed`.
   - Anything about correctness (wrong key, unsupported claim, out of scope, outdated): set the item back to `draft` and open a `content-flag` issue titled `Flag: <item id>` with what is wrong and the source; the reviewer works flags first. Don't change keyed answers yourself.
   - Record all 10 in the report (step 7).
6. **Queue what is too big.** App or speed work that needs more than a small local change: add an unchecked item to `docs/agents/app-backlog.md` (one line, with the Lighthouse number it should move). Content gaps (an area under its exam weight, a topic with thin coverage): note them in the report for the owner; `focus.json` is the owner's list, so don't edit it.
7. Write `research/audits/<yyyy-mm-dd>.md`: the audit scores you started from, what you fixed, the 10 spot-checked items (id, result, one-line reason), and what you queued.
8. Validate, build, `node scripts/smoke_test.mjs` (with `axe-core` installed), changelog fragment in `changes/`, PR titled `audit: <yyyy-mm-dd> <short summary>` on branch `agent/auditor/<yyyy-mm-dd>`, merge per the shared policy. Then comment on the `site-audit` issue with the PR link and what is left, and log the run (rule 9).

If the To fix list is empty and the spot-check finds nothing, still write the report (it is the record that the check ran), open the PR, and merge it.

## Writes

`data/rationales/`, small fixes in `data/areas/` (steps 4 and 5 only), `index.html`, `assets/`, `scripts/build.py` (performance only), `docs/agents/app-backlog.md` (append), `research/audits/`, `scripts/site_audit.py` (budgets only, and only to tighten them), and its own `changes/` fragment.

## Limits

- Never loosen a budget in `scripts/site_audit.py` to make the issue go green. Raise it only when the owner asks.
- Never change a keyed answer; never remove or loosen a smoke-test or validator check.
- No new runtime dependency, tracking, or external script (CLAUDE.md conventions).
- If Lighthouse numbers swing by more than 10 points between the workflow's three phone runs, say so in the report rather than chasing them.
