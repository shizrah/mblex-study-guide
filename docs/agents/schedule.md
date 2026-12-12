# Agent schedule, run budget, pause and resume

## Review and polish (from Dec 11, 2026, 2:00 PM ET)

The content sprint (Dec 10 to 11) brought every area to target: 322 of 300 questions and 467 of 450 flashcards. It ended on Dec 11 at 2:00 PM Eastern (19:00 UTC), and `pauseAreas` in `focus.json` is now empty, so every agent works in all seven areas again. The team is now in review and polish:

- **Reviewer:** up to 60 items a run. The queue mixes draft items with option rationales (`data/rationales/`, 322 questions' worth, none reviewed yet) and picks the area with the most weighted unreviewed work, so Pathology, Benefits, Practice, Kinesiology and A&P come up first.
- **Researcher:** gaps first: `needs-source` items, then `replace-sources` (items citing OpenStax, on hold), then depth topics.
- **Illustrator:** realism upgrades, then new diagrams for areas still short of the plan (path, ben and prac; four entries added to `visual-backlog.json` from `docs/expansion-plan.md`), then Find it hit-area outlines.
- **Freshness:** flagged sources (`flag` in `data/sources.json`) and exam facts.

## Run budget

Every run logs itself as a comment on the [Agent run log](https://github.com/shizrah/mblex-study-guide/issues/78) issue (shared rule 9), and the dashboard's **Usage** panel charts runs per day against the cap and time per run.

The owner capped the agents at **6 runs a day** in total (2026-12-10), because Claude can't read the plan's usage meter and so can't pause itself at a usage threshold. Each session has a fixed start-up cost (reading the repo, runbook and sources), so agents run once a day and do a batch of work per run. The schedule stays within the cap: 6 runs every day. Odd days have the auditor in the builder's slot, except the 1st, which has freshness instead.

Day by day (since 2026-12-12, to save usage now that every area is at target): odd days run researcher, writer, reviewer, auditor and digest (5; on the 1st freshness takes the auditor's place); even days run reviewer, illustrator, builder and digest (4). That is about 4.5 scheduled runs a day, down from 6. Every run starts with `python3 scripts/agent_gate.py <agent> --log` (shared rule 0), which stops it within a minute, before any runbook is read, when the agent is paused, has no queued work, or the day's 6 working runs are used up; those short runs don't count toward the cap. The digest sends a one-line note on a day with no merges.

**Models (2026-12-12, owner's choice):** writer, digest and freshness run on Sonnet 5.5 (`claude-sonnet-5-5`), which costs less per token and is enough for applying notes, summarising and checking dates. Researcher, reviewer, illustrator, builder and auditor stay on Opus 5.5. Neither Claude's tools nor the claude.ai task settings could set a task's model (checked 2026-12-12), so the writer, digest and freshness tasks start with this line: "The owner chose Sonnet 5.5 for this agent. As your very first step, call the switch_model tool with model "claude-sonnet-5-5" (load it with ToolSearch if it is deferred). If that tool is missing or refuses, carry on and say so in your report." The run switches itself to Sonnet from its next step. Keep that line when recreating these tasks, and keep the Model column in step.

| Agent | When (UTC) | Work per run | Scheduled task | Model |
|---|---|---|---|---|
| Researcher | 00:08 odd days | 2 to 3 topics | MBLEx researcher (daily) | Opus 5.5 |
| Writer | 02:14 odd days | every waiting note, up to 60 items; exits at once if none | MBLEx writer (batched daily) | Sonnet 5.5 |
| Reviewer | 04:17 daily | up to 60 items (drafts and option rationales), cold checks batched about 15 per Perplexity call; exits at once if none | MBLEx reviewer (daily) | Opus 5.5 |
| Illustrator | 06:23 even days | 2 diagrams | MBLEx illustrator (batched daily) | Opus 5.5 |
| Builder | 08:29 on even days | 1 feature; pauses itself when the backlog is empty | MBLEx builder (batched even days) | Opus 5.5 |
| Auditor | 08:29 on odd days except the 1st (cron `29 8 3-31/2 * *`) | fixes from the site-audit issue + 10 reviewed items spot-checked | MBLEx auditor (odd days) | Opus 5.5 |
| Digest | 11:37 daily | one summary of the last 24 hours | MBLEx daily digest | Sonnet 5.5 |
| Freshness | 04:13 on the 1st | exam facts and stale sources | MBLEx freshness agent | Sonnet 5.5 |

The auditor's mechanical half, the **Site audit** workflow (`.github/workflows/site-audit.yml`), runs every 12 hours at 03:47 and 15:47 UTC on GitHub Actions. It uses no AI and doesn't count toward the cap; it rewrites the rolling `site-audit` issue that the auditor run works from (see [`auditor.md`](auditor.md)).

Only the digest and freshness tasks send push notifications; the others run quietly and their results appear in the digest. Each run is a Claude session in a new thread of the project. A run that finds its previous PR unfinished spends the run finishing it rather than starting more work (shared rule 0 in `README.md`).

To change the schedule, update this table, `docs/agents/README.md` and `dashboard/agents.json` in the same PR, and keep the daily total at 6 or fewer unless the owner raises the cap. Cron: researcher `8 0 1-31/2 * *`, writer `14 2 1-31/2 * *`, reviewer `17 4 * * *`, illustrator `23 6 2-30/2 * *`, builder `29 8 2-30/2 * *`, auditor `29 8 3-31/2 * *`, digest `37 11 * * *`, freshness `13 4 1 * *`.

## Pause, resume or run one agent from the dashboard

The [agent dashboard](https://shizrah.github.io/shizrah_dev/mblex-study-guide/agents/)'s **Controls** panel opens a prefilled GitHub issue (label `agent-control`): `pause: <agent|all>`, `resume: <agent|all>` or `run-now: <agent>`. Agents read open control issues when each run starts (shared rule 0a in `README.md`): a paused agent's run stops at once, and a run-now request is done by the next scheduled run of any agent, in place of its own job, so the daily cap holds. The **Agent control** workflow (`.github/workflows/agent-control.yml`) acknowledges each request, closes the pause issues when a resume arrives, and closes requests from anyone but the owner.

This is a soft pause: the scheduled tasks keep firing and each one exits within a minute. To stop the runs themselves, use "Pause all" below.

## Pause all

Ask Claude in the project: "pause agents". Claude lists the project's scheduled tasks (`list_triggers`) and switches off (`update_trigger enabled=false`) every enabled task whose name starts with "MBLEx". Nothing is deleted.

Or on claude.ai: open the project's scheduled tasks and switch each "MBLEx …" task off.

## Resume all

Claude's tools can switch a scheduled task off but not back on. Two ways:

1. **On claude.ai** (keeps run history): switch the tasks named in the table above back on. Leave every other "MBLEx" task off; they are superseded earlier schedules.
2. **Ask Claude: "resume agents"**: Claude creates fresh copies of the tasks in the table, with the same names, times and prompts, each set to start a new thread per run, push notifications only on the digest and freshness tasks. Writer, digest and freshness copies keep their switch_model first line (see Models above). The prompts follow one pattern: "<Agent> agent run for the repo shizrah/mblex-study-guide. Check out the latest main and run python3 scripts/agent_gate.py <agent> --log first; if it prints SKIP, stop and report that line. Otherwise read AGENTS.md, docs/agents/README.md and the agent's runbook, and follow them exactly for ONE run…". The paused copies stay off.

After either, check with `list_triggers` that exactly the eight tasks in the table are enabled.
