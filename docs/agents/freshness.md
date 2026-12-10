# Freshness agent

Keeps exam facts and sources current. Follows the shared rules in [`README.md`](README.md).

## One run

1. Sync with `main`; validate must print `OK`.
2. **Exam facts.** Open fsmtb.org's MBLEx pages (exam content outline, candidate handbook, fees and scheduling) with `perplexity_context` or a direct fetch. Compare with `data/areas.json` (weights, outline version), the stats in `index.html` (100 questions, 110 minutes, pass/fail, fee) and `docs/study-guide.md`.
   - Nothing changed: set `checked` in `data/areas.json` to today.
   - Something changed: write `research/exam/<yyyy-mm-dd>-exam-facts.md` with old value, new value, page and handbook effective date. Do **not** change weights, fees or the app; leave those for the owner and leave the PR open (it touches nothing outside this agent's paths, but say "needs owner decision" at the top of the PR body and do not merge).
3. **Sources.** `python3 scripts/agent_queue.py freshness --json` lists sources past their recheck age. Open each URL (up to 40 per run, official tier first):
   - Works and still supports its use: update `accessed` to today.
   - Moved: update `url` to the new page if it is clearly the same content; note it in the PR body.
   - Gone or changed meaning: leave the entry, list it in the PR body under "Broken sources" with the items that cite it (search `data/areas/`), so the reviewer or researcher can replace it.
4. Validate, build, `CHANGELOG.md` line, PR titled `chore: freshness check <yyyy-mm-dd>`, merge per the shared policy unless step 2 found a change.

## Limits

- Never edit study items' wording; report problems instead.
- If fsmtb.org can't be reached, say so and only do the source check.
