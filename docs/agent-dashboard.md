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

## Controls

Pause, Resume and Run now buttons, for all agents or one. They are links that open a prefilled GitHub issue labelled `agent-control` (`pause: writer`, `resume: all`, `run-now: reviewer`); you submit it on GitHub, so the page itself never needs a token. The panel lists the open requests.

- Agents read open control issues at the start of every run (shared rule 0a in `docs/agents/README.md`) and only trust ones opened by the owner. A paused run stops at once; a run-now is done by the next scheduled run of any agent in place of its own job, so the cap of 6 runs a day holds. It is not instant: for an immediate run, ask Claude in the project.
- The **Agent control** workflow (`.github/workflows/agent-control.yml`, `scripts/agent_control.py`) comments on each request, closes the pause issues when a resume arrives, closes duplicates, and closes requests from anyone else.
- Pausing here is soft: scheduled tasks still fire and exit within a minute. "pause agents" in the project chat switches the tasks off instead (`docs/agents/schedule.md`).

## Usage

Runs per day for the last 7 days, stacked by agent, against the cap (`control.capPerDay`), with today's scheduled runs, the median run time and a time-per-run table. Every agent run ends by commenting one `agent-run {json}` line on the run log issue (`control.runLog`, #78; shared rule 9), including runs that were paused or found no work. Only comments by the owner's account count (scheduled runs act as the owner). Days before the first log entry fall back to agent pull requests, shown faded and labelled inferred; their times are PR open to merge, not run length.

## Content coverage

A heatmap with one row per outline area: questions and flashcards against `research/targets.json`, diagrams against a share of the ~36 target split by exam weight (`data/areas.json`), the share of items that are cited and reviewed, and the share of outline topics that have a research note. Below it, one square per outline topic coloured by its note's status. Topic status is computed when the page is built (`scripts/build_dashboard.py` embeds it), the counts live from `main`.

## Deploy token

In the Live site section: whether `SITE_DEPLOY_TOKEN` works (from the steps of the last Deploy site run: pushed, skipped because the secret is missing, or the site checkout refused), a countdown to the expiry date you record in `deploy.tokenExpires`, and any open `deploy-token` reminder issue. The **Deploy token reminder** workflow keeps that issue open while something needs doing (see `docs/site-deploy.md`).

## Time travel

The bar under the headline rewinds the top of the page (the agent board, the CI and Site nodes, the headline and the six figures) to any past moment. Drag along the activity strip (one bar per time slice, taller = more PRs, checks and deploys, green = merges), press -1 h / +1 h, pick a day, or press the round orange play button beside the strip to animate the board forward from the strip's start (or from where you paused), with sparks on the wires. 1×, 4× and 16× set the speed: 1× crosses the whole strip in a minute. 24 h / 7 days / All set what the strip covers; Live (or dragging to the right end) returns to the live board. The rest of the page stays live.

A rewound board is rebuilt from `history.json` (every PR, every `Validate content` run, every `Deploy site` build and every Pages deploy) plus what live polling has seen since, with the same rules as live: a running check or activity in the last 15 minutes makes an agent "working", an open PR shows as "PR #n open". It costs no API calls.

Claude thread branches (`claude/project-thread-xxxxxx`) are named after the first PR they opened, because the branch name says nothing. A name in the registry's `branches` map wins; hover a pill to see the branch.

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

## Animations on different devices

The sparks, pulses and replays follow each device's "reduce motion" setting (Windows: Settings > Accessibility > Visual effects > Animation effects; macOS: System Settings > Accessibility > Display > Reduce motion; iPhone/iPad: Settings > Accessibility > Motion > Reduce Motion; Android: Remove animations, under Settings > Accessibility, location varies by phone). A device with it on used to show a still board with no way to change it. The **Animations on/off** button in the top bar now shows the current state and overrides the device setting for that browser (saved as `agdash-motion`; pressing it back to the device default clears the override). **Replay** replays the eight latest events on the board at any time.

On first load every device now replays the latest events from the past week, not only events from the last hour, so two devices opened at different times start with the same show. After that, sparks fire only for events that arrive while the page is open. Devices on the same network share GitHub's 60-calls-an-hour anonymous limit, so a second device can briefly show "Paused" and miss live sparks until the limit resets.

## Rate limit

Anonymous browsers get 60 GitHub API calls an hour per IP address. The page makes two to six calls per check, plus one or two for control issues and the run log every third check and one for deploy runs every fifth (more on the first visit while it fills the CI history), spaces its checks to stay inside what's left (never more often than every 75 seconds), pauses while the tab is hidden, and shows a "paused until" time if the limit is hit. Content counts use `raw.githubusercontent.com`, which doesn't count against the limit.

## Adding or renaming an agent

Edit `dashboard/agents.json` in a PR. The page reads it from `main` on every load, so no rebuild or redeploy is needed. Rules are checked in order: every agent's `title` regex first, then each `match` regex against the branch. Use `perBranch: true` for families of branches where each branch should be its own node (Claude threads).

## As a Claude artifact

Claude artifacts can't call outside hosts, so the artifact copy is built with `--snapshot` and shows that snapshot, clearly labelled with its time, with a link to the live page.
