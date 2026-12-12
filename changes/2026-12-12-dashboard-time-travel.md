### Added
- Agent dashboard: a Time travel bar under the headline rewinds the agent board, CI and Site nodes and the figures to any past moment. It has an activity strip to drag along (busier hours are taller, merges green), a day picker, one-hour steps and Play, which replays the board with sparks.
- `scripts/build_history.py` now also records every CI run and site build in `history.json`, so a rewound board shows which checks were running.

### Changed
- Claude thread nodes on the dashboard are named after the first pull request their branch opened (for example "Add auditor agent and 12-hour site audit workflow") instead of `project-thread-xxxxxx`. Set by `nameFromPR` in `dashboard/agents.json`; the branch name shows on hover.
