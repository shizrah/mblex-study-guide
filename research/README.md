# research/

Research notes waiting to become content, mostly produced with Perplexity.

- One note per topic: `research/<area-id>/<yyyy-mm-dd>-<topic>.md` (area ids: asmt, eth, ben, prac, path, kin, ap; use `exam/` for exam logistics).
- Start from `_template.md`.
- After Claude applies a note to `data/`, set `Status: applied` in its header and keep it as the paper trail. Don't delete notes.
- `research/_scratch/` is git-ignored for throwaway work.
- `targets.json` holds the per-area targets and topic list the research agent works through. See `docs/research-agent.md`; run `python3 scripts/research_queue.py` to see what's next.
