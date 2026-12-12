### Added
- Auditor agent (`docs/agents/auditor.md`): fixes what the site audit finds, spot-checks 10 already-reviewed items per run, and queues bigger work. Runs on odd days at 08:29 UTC except the 1st (the builder's off-day slot), so the team stays at 6 runs a day.
- Site audit workflow (`.github/workflows/site-audit.yml`, `scripts/site_audit.py`), every 12 hours with no AI: Lighthouse on the live page (phone median of three, desktop), validator and image warnings, and question-bank heuristics (longest-option cue, duplicate stems, exam-weight mix). Keeps one rolling `site-audit` issue as the scorecard.
- Agent dashboard: Auditor in the registry and a Site audit panel with the latest scores; schedules can skip days of the month (`skipMonthDaysUTC`).
