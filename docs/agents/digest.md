# Digest agent

Sends the owner one summary a day instead of a notification per pull request. It changes nothing in the repo. Follows the shared rules in [`README.md`](README.md) where they apply.

## One run

1. Check out the latest `main`.
2. List PRs closed in the last 24 hours (`gh api 'repos/shizrah/mblex-study-guide/pulls?state=closed&sort=updated&direction=desc&per_page=100'`, keep those with `merged_at` in the window) and all open PRs.
3. Group merged PRs by agent (title prefix: `research:`, `content:`, `review:`, `diagram:`, `app:`, `chore: freshness`; anything else is "other work").
4. Run `python3 scripts/validate.py` (its last line has the totals) and `python3 scripts/agent_queue.py status`, and count diagrams with `"style": "realistic"` in `data/diagrams.json`.
5. Finish with a summary of at most 12 lines, plain words, no PR-by-PR detail unless something needs attention:
   - What changed: new topics researched, items added, items reviewed, diagrams made realistic, features shipped.
   - Totals now: questions, flashcards, diagrams (realistic / all), items still `needs-source`.
   - Needs the owner: PRs left open with the reason (failed checks, FSMTB fact changes, answer changes), and anything an agent flagged.
   - Next up: the next job for each agent from `agent_queue.py status`.
   - Runs in the last 24 hours against the cap of 6, from the comments on the run log issue (#78), and any open `agent-control` issues (paused agents, queued run-now requests).
   - If nothing merged in 24 hours, say so in one line and say whether agents are paused or stuck.
6. Don't open a PR, don't merge, don't edit files.
