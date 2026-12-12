### Changed
- The reviewer agent now batches its independent Perplexity checks: `scripts/review_batch.py` lists each cited source once and packs up to 15 questions and flashcards (or 8 rationale entries) per call, with shuffled options and no key, then checks the replies against the key. A 60-item batch takes about 4 to 6 calls instead of one per item; every mismatch still gets a follow-up.
- Every agent run now checks the 6-runs-a-day cap with `scripts/agent_budget.py` (counts today's run-log entries) and stands down with outcome `over-cap` when it is reached.
- The schedule records each agent's model: writer, digest and freshness on Sonnet 5.5, the rest on Opus 5.5.
