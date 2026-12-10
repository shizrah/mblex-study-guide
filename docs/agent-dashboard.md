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

## History replay

Replays every pull request since the project began: one lane per agent, bars that grow while a PR is open, merges that drop into `main`, site deploys underneath, and the figures, growth chart and merged-PRs-by-agent bars climbing with the playhead. It plays once when you scroll to it; Play, Now, the speed buttons and the slider control it. At "now", PRs that are still open pulse.

The data is precomputed by `scripts/build_history.py` (every PR from the API, and question, flashcard, reviewed and diagram counts at each commit on main from git history). The Deploy site workflow runs it and publishes `mblex-study-guide/agents/history.json` beside the dashboard, so the replay costs no API calls. The page adds the newest PRs from its live polling on top.

## Live site section

Follows the newest commit on `main` through five steps: merged, CI on main, build and push (`Deploy site` workflow), Pages deploy (in `shizrah_dev`) and live, with the time each step finished after the merge. "Live" compares the commit in the served `deploy.json` record (read from the site itself on github.io, or from the site repo elsewhere) with main, and warns when main is ahead. See `docs/site-deploy.md`.

## CI checks panel

The page shows the `validate` workflow in more detail:

- **Step pipeline** for the selected run (the running one by default): each step's result and duration, with the running step pulsing. Click a bar in the history to pick another run.
- **History** of the last 20 runs: bar height is duration, colour is result, with pass count, median and slowest run.
- **Step matrix**: one row per step, one cell per run, so you can see which step fails and how long each usually takes.
- **CI summary**: the last workflow step, `scripts/ci_summary.py`, writes a job summary on the run's GitHub page and a `ci-summary` annotation with validation error and warning counts, content counts at that commit and the built guide's size. Annotations on a public repo can be read without signing in, so the dashboard shows them under the pipeline. Runs from before this step have no summary.

Step details come from `GET /repos/{repo}/actions/runs/{id}/jobs` and annotations from `GET /repos/{repo}/check-runs/{job id}/annotations`. Finished runs never change, so the page keeps them in the browser (`localStorage`) and only fetches new ones, a few per check, fewer when the hourly allowance runs low.

## Rate limit

Anonymous browsers get 60 GitHub API calls an hour per IP address. The page makes two to six calls per check (more on the first visit while it fills the CI history), spaces its checks to stay inside what's left (never more often than every 75 seconds), pauses while the tab is hidden, and shows a "paused until" time if the limit is hit. Content counts use `raw.githubusercontent.com`, which doesn't count against the limit.

## Adding or renaming an agent

Edit `dashboard/agents.json` in a PR. The page reads it from `main` on every load, so no rebuild or redeploy is needed. Rules are checked in order: every agent's `title` regex first, then each `match` regex against the branch. Use `perBranch: true` for families of branches where each branch should be its own node (Claude threads).

## As a Claude artifact

Claude artifacts can't call outside hosts, so the artifact copy is built with `--snapshot` and shows that snapshot, clearly labelled with its time, with a link to the live page.
