# The agent team

Six agents keep the study guide growing, an auditor keeps it fast and correct, and an eighth sends a daily digest. Each one is a Claude run that follows its own runbook in this folder, does one batch of work, opens one pull request, and merges it once the checks pass. They run on a schedule (Claude Code scheduled tasks; see [`schedule.md`](schedule.md) for the run budget and how to pause or resume them all) or on demand ("run the reviewer agent").

There is no separate software. An agent is Claude plus a runbook plus tools (Perplexity, web fetch, git, GitHub, a headless browser). Change an agent's behaviour by editing its runbook; every run reads it fresh from `main`.

| Agent | Runbook | Does each run | Writes | Default schedule (UTC) |
|---|---|---|---|---|
| Researcher | [`../research-agent.md`](../research-agent.md) | Researches 2 to 3 topics with verified sources, one research note each | `research/` | odd days 00:08 (exits at the gate if nothing is queued) |
| Writer | [`writer.md`](writer.md) | Turns every waiting research note into flashcards, questions, facts and study notes (exits at once if none) | `data/areas/`, `data/sources.json`, the note's status | odd days 02:14, after the researcher |
| Reviewer | [`reviewer.md`](reviewer.md) | Reviews up to 60 draft items and option rationales against the checklist and fixes or promotes them (exits at once if none) | `data/areas/`, `data/rationales/`, `research/reviews/` | daily 04:17 |
| Illustrator | [`illustrator.md`](illustrator.md) | Redraws two existing diagrams realistically, or draws new realistic (often animated) ones | `data/diagrams/`, `data/diagrams.json`, `data/sources.json`, image items in `data/areas/` | even days 06:23 |
| Builder | [`builder.md`](builder.md) | Builds one interactive feature from the app backlog | `index.html`, `assets/`, `scripts/build.py`, `scripts/smoke_test.mjs`, `docs/agents/app-backlog.md` | even days 08:29 (pauses itself when its backlog is empty) |
| Digest | [`digest.md`](digest.md) | Sends one summary of the last 24 hours (the only agent that notifies) | nothing | daily 11:37 (one line on a quiet day) |
| Auditor | [`auditor.md`](auditor.md) | Fixes what the 12-hour site audit found (speed, accessibility, validator warnings, content cues), spot-checks 10 already-reviewed items, queues the rest | `data/rationales/`, small fixes in `data/areas/`, `index.html`, `assets/`, `scripts/build.py`, `docs/agents/app-backlog.md` (append), `research/audits/` | odd days 08:29 except the 1st; the no-AI audit workflow runs every 12 h (03:47, 15:47) |
| Freshness | [`freshness.md`](freshness.md) | Rechecks FSMTB exam facts and stale or broken source links | `research/exam/`, `data/sources.json`, `data/areas.json` (`checked` only) | 1st of month 04:13 |

See what each agent would pick next: `python3 scripts/agent_queue.py status`.

**Paused areas.** Areas listed under `pauseAreas` in [`focus.json`](focus.json) are off limits to every agent (the queues drop them).

**Weak spots.** When the owner names areas or topics they keep missing, Claude lists them in [`focus.json`](focus.json); the researcher, reviewer and illustrator queues then put those first.

## Rules every agent follows

0. **Gate first, every run.** Before reading anything else, run `python3 scripts/agent_gate.py <agent> --log`. In one call it checks the owner's control issues (rule 0a), the daily cap (`scripts/agent_budget.py`), this agent's own unfinished PR, which areas other open PRs are editing (rule 3), and whether this agent's queue has work. If it prints `SKIP …`, the run is already logged: stop with that line as the report, without reading any runbook. If it prints `GO …`, use its JSON (`finishPR`, `skipAreas`, `ranAs`, `runNowIssue`, `queue`, `openPRs`) instead of repeating those checks by hand, then read the runbook. Exit code 2 means GitHub couldn't be read: do rules 0a and 3 by hand.

    **Run budget.** The owner capped the team at **6 runs a day that do work** (2026-12-10); runs that stop at the gate (`no-work`, `paused`, `over-cap`) take about a minute and don't count. Never start extra runs on your own; on-demand runs ("run the reviewer agent") go through the gate too. **One run at a time:** if the gate reports `finishPR`, spend this run finishing that PR (fix checks, merge `main` in, merge per the policy below), or report what blocks it, and do **not** start a new job.
0a. **Owner controls.** The owner pauses, resumes and queues agents from the dashboard's Controls panel, which opens GitHub issues labelled `agent-control`; only issues by `shizrah` (`control.owner` in `dashboard/agents.json`) count. The gate applies them: an open `pause: all` or `pause: <agent>` stops the run; the oldest open `run-now: <other agent>` (never taken by the digest or freshness) makes this run do **that agent's** job (`ranAs`), following its runbook, branch and PR conventions. When done, comment on the run-now issue with the PR link and close it (`gh api -X PATCH repos/shizrah/mblex-study-guide/issues/<n> -f state=closed`). One run-now per run. If there is an open `run-now: <your agent>`, close it with your PR link when done. `resume:` issues are handled by the Agent control workflow, not by agents.
1. **Read first.** `AGENTS.md` (hard rules), then the agent's runbook. The hard rules always win.
2. **One job per run, one PR per run.** Start from the latest `main`. Branch `agent/<agent>/<yyyy-mm-dd>-<slug>`, or the branch the session is required to use.
3. **Don't collide.** The gate lists open PRs and their files for you (`skipAreas`). Skip any area whose `data/areas/<id>.json` an open PR changes (pass `--skip-area <id>` to `scripts/agent_queue.py`). The builder stops if an open PR touches `index.html` or `assets/`. Never edit another agent's open branch.
4. **Sources.** Use only sources that can be verified and cited (below). Open every URL before citing it. Add each new source to `data/sources.json` with today's access date. Never cite a Perplexity or chat link.
4a. **Read only what you need.** Load a data file once (in one Python session) and print just the items you are working on rather than reading whole files into the conversation. Don't re-read a file you already have, don't re-run a check that passed when nothing changed since, and open each source page once per run.
5. **Checks before merging.** `python3 scripts/validate.py` prints `OK`; `python3 scripts/build.py` succeeds; `node scripts/smoke_test.mjs` prints `OK` (any run that touches `data/`, `index.html` or `assets/`; CI also runs its axe-core accessibility scan and `scripts/check_images.py`). Add a changelog fragment: a **new** file `changes/<yyyy-mm-dd>-<agent>-<slug>.md` with `### Added` / `### Changed` / `### Fixed` / `### Research` headings and bullets (see [`../../changes/README.md`](../../changes/README.md)). **Never edit `CHANGELOG.md` itself**; that file only changes at a release, which keeps parallel PRs from conflicting.
6. **Merge policy.** The owner asked (2026-12-10) for PRs to merge without asking. An agent merges its own PR once the `validate` check passes on GitHub and its local checks passed, **only if every changed file is in that agent's "Writes" column above** (plus its own `changes/*.md` fragment). Otherwise, or if any check fails, leave the PR open and say why in the PR body and the run summary. Merge with `gh api -X PUT repos/shizrah/mblex-study-guide/pulls/<n>/merge -f merge_method=squash`. Never push to `main` directly. If the merge is refused for a conflict, merge `main` into the branch, re-run the checks, and try once more. (With fragments, conflicts should only come from two PRs editing the same data file; if one is in `CHANGELOG.md`, the branch is on an old runbook: move its lines into a fragment and take `main`'s `CHANGELOG.md`.)
7. **Report.** End every run with three lines: what was done, the PR link and whether it merged, and anything needing the owner's judgement.
8. **Stop rather than guess.** If a needed tool (for example the Perplexity connector) is missing, a check fails twice, or the job would break a hard rule, stop and report.
9. **Log the run.** As the very last step of every run that passed the gate, add one comment (the gate logs the runs it stops) to the run log issue (`control.runLog` in `dashboard/agents.json`, issue #78). The body is one line, `agent-run ` followed by JSON on the same line:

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
