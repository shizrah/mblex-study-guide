# Live agent dashboard

A single page that shows the agents working on this repo in close to real time: who is working now, pull requests opening and merging, checks running, live-site deploys, and progress toward the 300-question and 450-flashcard targets.

- Live page: https://shizrah.github.io/shizrah_dev/mblex-study-guide/agents/
- Source: `dashboard/index.html` (the page) and `dashboard/agents.json` (the agent registry)
- Build: `python3 scripts/build_dashboard.py` writes `dist/agents.html` with the registry inlined. Add `--snapshot` to embed recent GitHub activity too (set `GITHUB_TOKEN` to avoid the anonymous rate limit while building).
- Dev: `python3 -m http.server 8000`, then open http://localhost:8000/dashboard/

## Where the data comes from

| Shown | Source | Label on the page |
|---|---|---|
| Pull requests, check runs, deploys | GitHub REST API, `api.github.com`, polled from the viewer's browser | Live |
| Which agent did it | The PR title (`title` regex) or branch name (`match` regex) in `dashboard/agents.json` | Inferred |
| "Active" | The agent touched GitHub in the last 15 minutes | Inferred |
| Next run | `schedule` in `dashboard/agents.json`, matching `docs/agents/README.md` | Scheduled |
| Question, flashcard and diagram counts | `data/areas/*.json`, `data/diagrams.json`, `research/targets.json` on `main` via `raw.githubusercontent.com` (cached up to 5 minutes) | |

Claude threads and scheduled runs can't be observed directly. An agent appears once it pushes a branch that triggers a check, or opens a pull request.

## Rate limit

Anonymous browsers get 60 GitHub API calls an hour per IP address. The page makes one to three calls per check, spaces its checks to stay inside what's left (never more often than every 75 seconds), pauses while the tab is hidden, and shows a "paused until" time if the limit is hit. Content counts use `raw.githubusercontent.com`, which doesn't count against the limit.

## Adding or renaming an agent

Edit `dashboard/agents.json` in a PR. The page reads it from `main` on every load, so no rebuild or redeploy is needed. Rules are checked in order: every agent's `title` regex first, then each `match` regex against the branch. Use `perBranch: true` for families of branches where each branch should be its own node (Claude threads).

## As a Claude artifact

Claude artifacts can't call outside hosts, so the artifact copy is built with `--snapshot` and shows that snapshot, clearly labelled with its time, with a link to the live page.
