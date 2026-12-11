# Agent schedule, run budget, pause and resume

## Current status: all agents paused (since 2026-12-11)

The owner asked on 2026-12-11 to keep **every agent paused until they say to restart**. All "MBLEx" scheduled tasks are switched off, including the digest, freshness and the one-time "resume agents after sprint" task (so the sprint-end hand-off below did not run: `pauseAreas` in `focus.json` is unchanged). Control issue #94 (`pause: all`) is open, so any run that does start stops at rule 0a. Restart only on the owner's word, using "Resume all" below, and close #94 with a `resume: all` issue.

## Sprint, Dec 10 to Dec 11, 2026 (ends 2:00 PM ET / 19:00 UTC)

The owner approved a sprint to finish content: separate area threads brought ap, kin, path, ben and prac to target in parallel. The owner moved the end forward from Dec 20 to **Dec 11, 2026 at 2:00 PM Eastern (19:00 UTC)**. Until then those areas stay under `pauseAreas` in `focus.json`, so every agent queue leaves them out; the researcher and writer work on asmt, eth and cross-area tasks, the builder on app code only. All agents keep running on the schedule below. At the sprint end a one-time task ("MBLEx resume agents after sprint") wakes the agent-team thread to clear `pauseAreas` and shift the team toward review and polish: Pathology, Benefits, Practice, Kinesiology and A&P items, and the 946 option rationales in `data/rationales/`. The 6-runs-a-day cap doesn't cover the sprint threads.

## Run budget

Every run logs itself as a comment on the [Agent run log](https://github.com/shizrah/mblex-study-guide/issues/78) issue (shared rule 9), and the dashboard's **Usage** panel charts runs per day against the cap and time per run.

The owner capped the agents at **6 runs a day** in total (2026-12-10), because Claude can't read the plan's usage meter and so can't pause itself at a usage threshold. Each session has a fixed start-up cost (reading the repo, runbook and sources), so agents run once a day and do a batch of work per run. The schedule stays within the cap: 5 runs on odd days (6 on the 1st, with freshness), 6 on even days.

| Agent | When (UTC) | Work per run | Scheduled task |
|---|---|---|---|
| Researcher | 00:08 daily | 2 to 3 topics | MBLEx researcher (daily) |
| Writer | 02:14 daily | every waiting note, up to 60 items; exits at once if none | MBLEx writer (batched daily) |
| Reviewer | 04:17 daily | up to 40 items; exits at once if none | MBLEx reviewer (daily) |
| Illustrator | 06:23 daily | 2 diagrams | MBLEx illustrator (batched daily) |
| Builder | 08:29 on even days | 1 feature; pauses itself when the backlog is empty | MBLEx builder (batched even days) |
| Digest | 11:37 daily | one summary of the last 24 hours | MBLEx daily digest |
| Freshness | 04:13 on the 1st | exam facts and stale sources | MBLEx freshness agent |

Only the digest and freshness tasks send push notifications; the others run quietly and their results appear in the digest. Each run is a Claude session in a new thread of the project. A run that finds its previous PR unfinished spends the run finishing it rather than starting more work (shared rule 0 in `README.md`).

To change the schedule, update this table, `docs/agents/README.md` and `dashboard/agents.json` in the same PR, and keep the daily total at 6 or fewer unless the owner raises the cap.

## Pause, resume or run one agent from the dashboard

The [agent dashboard](https://shizrah.github.io/shizrah_dev/mblex-study-guide/agents/)'s **Controls** panel opens a prefilled GitHub issue (label `agent-control`): `pause: <agent|all>`, `resume: <agent|all>` or `run-now: <agent>`. Agents read open control issues when each run starts (shared rule 0a in `README.md`): a paused agent's run stops at once, and a run-now request is done by the next scheduled run of any agent, in place of its own job, so the daily cap holds. The **Agent control** workflow (`.github/workflows/agent-control.yml`) acknowledges each request, closes the pause issues when a resume arrives, and closes requests from anyone but the owner.

This is a soft pause: the scheduled tasks keep firing and each one exits within a minute. To stop the runs themselves, use "Pause all" below.

## Pause all

Ask Claude in the project: "pause agents". Claude lists the project's scheduled tasks (`list_triggers`) and switches off (`update_trigger enabled=false`) every enabled task whose name starts with "MBLEx". Nothing is deleted.

Or on claude.ai: open the project's scheduled tasks and switch each "MBLEx …" task off.

## Resume all

Claude's tools can switch a scheduled task off but not back on. Two ways:

1. **On claude.ai** (keeps run history): switch the tasks named in the table above back on. Leave every other "MBLEx" task off; they are superseded earlier schedules.
2. **Ask Claude: "resume agents"**: Claude creates fresh copies of the tasks in the table, with the same names, times and prompts, each set to start a new thread per run, push notifications only on the digest and freshness tasks. The prompts follow one pattern: "<Agent> agent run for the repo shizrah/mblex-study-guide. Check out the latest main, read AGENTS.md, docs/agents/README.md and the agent's runbook, and follow them exactly for ONE run…". The paused copies stay off.

After either, check with `list_triggers` that exactly the seven tasks in the table are enabled.
