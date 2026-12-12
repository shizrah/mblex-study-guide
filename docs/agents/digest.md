# Digest agent

Sends the owner one summary a day instead of a notification per pull request. It changes nothing in the repo. Follows the shared rules in [`README.md`](README.md) where they apply.

## One run

1. Check out the latest `main` and run `python3 scripts/agent_gate.py digest --log`. On a quiet day (no merges in 24 hours) it prints `SKIP no-work quiet day: …` with the open PR count: send that as a one-line digest and stop.
2. List PRs closed in the last 24 hours (`gh api 'repos/shizrah/mblex-study-guide/pulls?state=closed&sort=updated&direction=desc&per_page=100'`, keep those with `merged_at` in the window) and all open PRs.
3. Group merged PRs by agent (title prefix: `research:`, `content:`, `review:`, `diagram:`, `app:`, `chore: freshness`; anything else is "other work").
4. Run `python3 scripts/validate.py` (its last line has the totals) and `python3 scripts/agent_queue.py status`, and count diagrams with `"style": "realistic"` in `data/diagrams.json`.
5. Finish with a summary of at most 12 lines, plain words, no PR-by-PR detail unless something needs attention:
   - What changed: new topics researched, items added, items reviewed, diagrams made realistic, features shipped.
   - Totals now: questions, flashcards, diagrams (realistic / all), items still `needs-source`.
   - Needs the owner: PRs left open with the reason (failed checks, FSMTB fact changes, answer changes), and anything an agent flagged.
   - Next up: the next job for each agent from `agent_queue.py status`.
   - Working runs in the last 24 hours against the cap of 6 (`python3 scripts/agent_budget.py`), and any open `agent-control` issues (paused agents, queued run-now requests).
6. Don't open a PR, don't merge, don't edit files.
