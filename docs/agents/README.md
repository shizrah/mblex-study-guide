# The agent team

Six agents keep the study guide growing, an auditor keeps it fast and correct, and an eighth sends a daily digest. Each one is a Claude run that follows its own runbook in this folder, does one batch of work, opens one pull request, and merges it once the checks pass. They run on a schedule (Claude Code scheduled tasks; see [`schedule.md`](schedule.md) for the run budget and how to pause or resume them all) or on demand ("run the reviewer agent").

There is no separate software. An agent is Claude plus a runbook plus tools (Perplexity, web fetch, git, GitHub, a headless browser). Change an agent's behaviour by editing its runbook; every run reads it fresh from `main`.

| Agent | Runbook | Does each run | Writes | Default schedule (UTC) |
|---|---|---|---|---|
| Researcher | [`../research-agent.md`](../research-agent.md) | Researches 2 to 3 topics with verified sources, one research note each | `research/` | daily 00:08 |
| Writer | [`writer.md`](writer.md) | Turns every waiting research note into flashcards, questions, facts and study notes (exits at once if none) | `data/areas/`, `data/sources.json`, the note's status | daily 02:14 |
| Reviewer | [`reviewer.md`](reviewer.md) | Reviews up to 60 draft items and option rationales against the checklist and fixes or promotes them (exits at once if none) | `data/areas/`, `research/reviews/` | daily 04:17 |
| Illustrator | [`illustrator.md`](illustrator.md) | Redraws two existing diagrams realistically, or draws new realistic (often animated) ones | `data/diagrams/`, `data/diagrams.json`, `data/sources.json`, image items in `data/areas/` | daily 06:23 |
| Builder | [`builder.md`](builder.md) | Builds one interactive feature from the app backlog | `index.html`, `assets/`, `scripts/build.py`, `scripts/smoke_test.mjs`, `docs/agents/app-backlog.md` | even days 08:29 (pauses itself when its backlog is empty) |
| Digest | [`digest.md`](digest.md) | Sends one summary of the last 24 hours (the only agent that notifies) | nothing | daily 11:37 |
| Auditor | [`auditor.md`](auditor.md) | Fixes what the 12-hour site audit found (speed, accessibility, validator warnings, content cues), spot-checks 10 already-reviewed items, queues the rest | `data/rationales/`, small fixes in `data/areas/`, `index.html`, `assets/`, `scripts/build.py`, `docs/agents/app-backlog.md` (append), `research/audits/` | odd days 08:29 except the 1st; the no-AI audit workflow runs every 12 h (03:47, 15:47) |
| Freshness | [`freshness.md`](freshness.md) | Rechecks FSMTB exam facts and stale or broken source links | `research/exam/`, `data/sources.json`, `data/areas.json` (`checked` only) | 1st of month 04:13 |

See what each agent would pick next: `python3 scripts/agent_queue.py status`.

**Paused areas.** Areas listed under `pauseAreas` in [`focus.json`](focus.json) are off limits to every agent (the queues drop them).

**Weak spots.** When the owner names areas or topics they keep missing, Claude lists them in [`focus.json`](focus.json); the researcher, reviewer and illustrator queues then put those first.

## Rules every agent follows

0. **Run budget and one run at a time.** The owner capped the team at **6 runs a day** in total (2026-12-10); the schedule in [`schedule.md`](schedule.md) stays within it, so never start extra runs on your own. **Check the cap first:** right after rule 0a's pause check, run `python3 scripts/agent_budget.py`. It counts today's (UTC) entries in the run log (rule 9). If it exits 1 (6 runs already logged today, for example after an on-demand run), log this run with outcome `over-cap` and stop without doing any work; `over-cap` entries don't count toward the cap. Exit 2 (log unreadable) means carry on. On-demand runs ("run the reviewer agent") follow the same check. Before starting new work, look for this agent's own unfinished work: an open PR whose branch starts with `agent/<agent>/` (the researcher's also `research/`) or whose title has this agent's prefix. If one exists, spend this run finishing it (fix checks, merge `main` in, merge per the policy below), or report what blocks it, and do **not** start a new job.
0a. **Owner controls (check first, every run).** The owner pauses, resumes and queues agents from the dashboard's Controls panel, which opens GitHub issues labelled `agent-control`. Before anything else, list them: `gh api 'repos/shizrah/mblex-study-guide/issues?state=open&labels=agent-control&per_page=50'`. **Only count issues whose `user.login` is `shizrah`** (the owner in `dashboard/agents.json` `control.owner`); ignore everyone else's. Titles are `pause: <agent|all>`, `resume: <agent|all>` and `run-now: <agent>`, with agent ids from `control.agents`. Then, in this order:
    1. An open `pause: all`: log the run as `paused` (rule 9) and stop.
    2. An open `run-now: <other agent>` (oldest first) whose agent isn't paused, and you are not the digest or freshness agent: do **that agent's** run instead of your own, following its runbook, branch and PR conventions. Rule 0 applies to that agent. When done, comment on the issue with the PR link and close it (`gh api -X PATCH repos/shizrah/mblex-study-guide/issues/<n> -f state=closed`). Log `ranAs` as that agent. One run-now per run.
    3. An open `pause: <your agent>`: log `paused` and stop.
    4. Otherwise do your own run. If there is an open `run-now: <your agent>`, close it with your PR link when done.

    A paused agent's scheduled task still starts, so a paused run still counts toward the cap; it just ends within a minute. `resume:` issues are handled by the Agent control workflow, not by agents.
1. **Read first.** `AGENTS.md` (hard rules), then the agent's runbook. The hard rules always win.
2. **One job per run, one PR per run.** Start from the latest `main`. Branch `agent/<agent>/<yyyy-mm-dd>-<slug>`, or the branch the session is required to use.
3. **Don't collide.** List open PRs first (`gh api 'repos/shizrah/mblex-study-guide/pulls?state=open'` plus each PR's `/files`). Skip any area whose `data/areas/<id>.json` an open PR changes (pass `--skip-area <id>` to `scripts/agent_queue.py`). The builder stops if an open PR touches `index.html` or `assets/`. Never edit another agent's open branch.
4. **Sources.** Use only sources that can be verified and cited (below). Open every URL before citing it. Add each new source to `data/sources.json` with today's access date. Never cite a Perplexity or chat link.
5. **Checks before merging.** `python3 scripts/validate.py` prints `OK`; `python3 scripts/build.py` succeeds; `node scripts/smoke_test.mjs` prints `OK` (any run that touches `data/`, `index.html` or `assets/`; CI also runs its axe-core accessibility scan and `scripts/check_images.py`). Add a changelog fragment: a **new** file `changes/<yyyy-mm-dd>-<agent>-<slug>.md` with `### Added` / `### Changed` / `### Fixed` / `### Research` headings and bullets (see [`../../changes/README.md`](../../changes/README.md)). **Never edit `CHANGELOG.md` itself**; that file only changes at a release, which keeps parallel PRs from conflicting.
6. **Merge policy.** The owner asked (2026-12-10) for PRs to merge without asking. An agent merges its own PR once the `validate` check passes on GitHub and its local checks passed, **only if every changed file is in that agent's "Writes" column above** (plus its own `changes/*.md` fragment). Otherwise, or if any check fails, leave the PR open and say why in the PR body and the run summary. Merge with `gh api -X PUT repos/shizrah/mblex-study-guide/pulls/<n>/merge -f merge_method=squash`. Never push to `main` directly. If the merge is refused for a conflict, merge `main` into the branch, re-run the checks, and try once more. (With fragments, conflicts should only come from two PRs editing the same data file; if one is in `CHANGELOG.md`, the branch is on an old runbook: move its lines into a fragment and take `main`'s `CHANGELOG.md`.)
7. **Report.** End every run with three lines: what was done, the PR link and whether it merged, and anything needing the owner's judgement.
8. **Stop rather than guess.** If a needed tool (for example the Perplexity connector) is missing, a check fails twice, or the job would break a hard rule, stop and report.
9. **Log the run.** As the very last step of every run, including runs that stop at rule 0a or find nothing to do, add one comment to the run log issue (`control.runLog` in `dashboard/agents.json`, issue #78). The body is one line, `agent-run ` followed by JSON on the same line:

    ```bash
    gh api repos/shizrah/mblex-study-guide/issues/78/comments -f body='agent-run {"agent":"writer","ranAs":"writer","start":"2026-12-11T02:14:30Z","end":"2026-12-11T02:41:02Z","outcome":"merged","pr":81}'
    ```

    `agent` is the scheduled agent, `ranAs` the job actually done (they differ only for run-now), `start` the time you began (note it with `date -u +%FT%TZ` as your first command) and `end` now, both UTC. `outcome` is one of `merged`, `pr-open`, `no-work`, `paused`, `over-cap`, `failed`; `pr` is the PR number or `0`. The dashboard's Usage panel counts these against the 6-a-day cap.

## Sources agents may use

| Kind | Examples | Use for |
|---|---|---|
| Official | fsmtb.org (handbook, exam content, Model Practice Act), state massage board sites | Exam facts (required), laws and scope |
| Professional and government | AMTA, ABMP, NCBTMB, CDC, NIH (MedlinePlus, NCCIH, NIAMS, NHLBI, NIDDK), NCBI Bookshelf / StatPearls, PubMed abstracts | Clinical, safety, ethics, benefits |
| Open textbooks | Open RN; StatPearls and NCBI Bookshelf (see professional row). OpenStax is on hold, see below | Anatomy, physiology, kinesiology |
| Open images | Gray's Anatomy 1918 plates (public domain), Servier Medical Art (CC BY 4.0), other Wikimedia Commons files marked public domain, CC0 or CC BY (record author, licence and file page) | Realistic diagrams with our own labels, or references for tracing |
| Leads only | Prep company blogs, YouTube, forums | Finding primary sources; never cited alone |
| Never | Paywalled textbook text, third-party question banks, "recalled" MBLEx questions, Quizlet sets | Not used at all |

> **OpenStax is on hold** (2026-12-10): its pages now show CC BY-NC-SA and restrict feeding content into AI tools without permission. Until the owner confirms the licence, don't read OpenStax pages for new content and don't use OpenStax images. Existing citations stay as they are.

Search with the Perplexity connector (`perplexity_search` with domain filters works best), read pages with `perplexity_context` or a direct fetch, and use web search as a fallback.
