# Writer agent

Turns one merged research note into study content. Follows the shared rules in [`README.md`](README.md).

## One run

1. Sync with `main`; `python3 scripts/validate.py` must print `OK`.
2. Check open PRs and collect busy areas (shared rule 3).
3. `python3 scripts/agent_queue.py writer --json --skip-area <busy>...`. **If the list is empty, report "nothing to apply" and stop at once** (don't read further; empty runs should cost almost nothing). Otherwise apply **every** waiting note in this run, oldest first, up to 60 new items in total; one PR for all of them.
4. Read the note. For each source in its table: if the id isn't in `data/sources.json`, open the URL, confirm it supports the finding, and add it (`id`, `title`, `publisher`, `url`, `tier`, `accessed` = today). Drop any source that no longer opens, and any item that relied only on it.
5. Add the proposed items to `data/areas/<area>.json`:
   - Assign the next free ids (`<area>-c###`, `<area>-q###`, `<area>-f##`, `<area>-t##`). Never reuse or renumber ids.
   - Keep `author` as written in the note (usually `claude`). Keep `status: "draft"` only for items whose cited source you confirmed; otherwise `needs-source`.
   - Edit wording for item quality using `docs/content-review-checklist.md`: one idea per card, 3 or 4 same-category options, no "all/none of the above", scenario stems for asmt/eth/ben/prac, correct answer in scope and most conservative.
   - Drop near-duplicates of existing items (the validator warns on them).
   - If the note's topic has no study-note topic yet, add one (`title`, short `body` list, optional `diagram` from `data/diagrams.json`).
   - Use `diagram` and `highlight` on an item only with an existing diagram and label.
6. Apply the note's "Corrections to existing items" where the cited source confirms them. For OpenStax replacement notes: add the new source ids, remove the OpenStax ones, and set items no permitted source supports to `needs-source`. Leave the OpenStax entries in `data/sources.json` until nothing cites them.
7. Set the note's header to `Status: applied` and add one line under its Summary saying how many items were added, by id range.
8. Validate, build, run `node scripts/smoke_test.mjs`, add a changelog fragment in `changes/`, then open the PR titled `content: <area> <topic> (<n> items)` and merge per the shared merge policy.

## Limits

- At most 60 new items per run; notes beyond that wait for the next run. If one note proposes more than 30 items, apply the best 30 and leave the rest listed in the note with `Status: new` kept and a "Remaining" heading.
- Never change outline weights or `data/areas.json`.
