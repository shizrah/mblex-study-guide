### Changed
- Every agent run now starts with `scripts/agent_gate.py`, which checks pauses, run-now requests, the daily cap, the agent's own open PR, busy areas and the agent's queue in one call, and stops idle runs before any runbook is read.
- Researcher and writer now run on odd days and the illustrator on even days (about 4.5 scheduled runs a day instead of 6); the digest sends one line on a quiet day.
- The daily cap counts only runs that did work.
