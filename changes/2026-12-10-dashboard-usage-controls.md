### Added
- Agent dashboard: Controls panel with pause, resume and run-now buttons that open owner-only `agent-control` issues; agents honour them at the start of each run (shared rule 0a), and the new Agent control workflow acknowledges, resumes and closes them.
- Agent dashboard: Usage panel (runs per day against the cap of 6, time per run) from a run log issue that every agent run now comments on (shared rule 9).
- Agent dashboard: content coverage heatmap per outline area against targets, plus research status of every outline topic.
- Agent dashboard: deploy-token panel, and a weekly Deploy token reminder workflow that opens a `deploy-token` issue when `SITE_DEPLOY_TOKEN` is missing, has no recorded expiry, or expires within 30 days.
