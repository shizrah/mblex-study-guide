# Agent schedule, run budget, pause and resume

## Run budget

The owner capped the agents at **6 runs a day** in total (2026-12-10), because Claude can't read the plan's usage meter and so can't pause itself at a usage threshold. The schedule below stays within the cap: 5 runs on a normal day, 6 on the 1st of the month.

| Agent | When (UTC) | Runs a day | Scheduled task |
|---|---|---|---|
| Researcher | 00:08 and 12:08 daily | 2 | MBLEx researcher (every 12h) |
| Writer | 14:14 daily (two hours after the researcher) | 1 | MBLEx writer (daily) |
| Illustrator | 06:23 daily | 1 | MBLEx illustrator (daily) |
| Reviewer | 04:17 on odd days of the month | 0.5 | MBLEx reviewer (odd days) |
| Builder | 08:29 on even days of the month | 0.5 | MBLEx builder (even days) |
| Freshness | 04:13 on the 1st of the month | monthly | MBLEx freshness agent |

Each run is one Claude session in a new thread of the project. A run that finds its previous PR unfinished spends the run finishing it rather than starting more work (shared rule 0 in `README.md`).

To change the schedule, update this table, `docs/agents/README.md` and `dashboard/agents.json` in the same PR, and keep the daily total at 6 or fewer unless the owner raises the cap.

## Pause all

Ask Claude in the project: "pause agents". Claude lists the project's scheduled tasks (`list_triggers`) and switches off (`update_trigger enabled=false`) every enabled task whose name starts with "MBLEx". Nothing is deleted.

Or on claude.ai: open the project's scheduled tasks and switch each "MBLEx …" task off.

## Resume all

Claude's tools can switch a scheduled task off but not back on. Two ways:

1. **On claude.ai** (keeps run history): switch the tasks in the table above back on. Leave the older ones (weekly, "Wed/Fri", "Thu/Sat", "Mon/Sat", "every 12h" except the researcher) off; they are superseded.
2. **Ask Claude: "resume agents"**: Claude creates fresh copies of the tasks in the table, with the same names, times and prompts, each set to start a new thread per run with push notifications. The prompts follow one pattern: "<Agent> agent run for the repo shizrah/mblex-study-guide. Check out the latest main, read AGENTS.md, docs/agents/README.md and the agent's runbook, and follow them exactly for ONE run…". The paused copies stay off.

After either, check with `list_triggers` that exactly the six tasks in the table are enabled.
