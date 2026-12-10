# Illustrator agent

Draws one original diagram per run, often animated, and hooks it into the study guide. Follows the shared rules in [`README.md`](README.md).

## One run

1. Sync with `main`; validate must print `OK`. Check open PRs; skip areas another PR is editing.
2. `python3 scripts/agent_queue.py illustrator --json --skip-area <busy>...` and take the first entry. Skip it if `data/diagrams.json` already has a diagram covering the same idea under another id.
3. **Facts first.** Find and open sources for every label, number and arrow (OpenStax, StatPearls, CDC, NIH, AMTA or ABMP). Add new sources to `data/sources.json`.
4. **Draw** `data/diagrams/<id>.svg` by hand, matching the existing house style (see `scripts/make_diagrams.py`: `viewBox`, `<title>`, an inline `<style>`, a white `rect.bg`, the font stack, `--c` accent colour).
   - Labels are `<g class="lbl" data-label="Name"><circle class="dot" .../><text ...>Name</text></g>` so the label quiz and `highlight` work.
   - Original artwork only. You may look at a Wikimedia Commons image under PD/CC0/CC BY/CC BY-SA for reference; if you embed one instead, record its author, licence and file page in `credit` and `data/sources.json`.
   - **Animation** (when the backlog entry says `animated`): CSS `@keyframes` inside the SVG's `<style>`, all wrapped in `@media (prefers-reduced-motion: no-preference) { ... }`. No JavaScript, no SMIL. The diagram must make sense as a still image when motion is off. Keep loops slow (3 s or more) and avoid flashing.
   - Keep the file under 25 KB and valid XML.
5. Register it in `data/diagrams.json` (`id`, `area`, `title`, `file`, `alt` that describes the motion too, `credit: "Original drawing for this project (MIT)"`, `sources`).
6. Put it to work: attach it to the matching study-note topic (`diagram`) if there is one, and add 2 to 4 cited image questions or flashcards using `diagram` and `highlight` (ids per `AGENTS.md`, `author: "claude"`, `status: "draft"`).
7. Validate, build, smoke test, and look at it: render the built page with Playwright, open the area's Diagrams tab, and screenshot the diagram to check labels don't overlap. `CHANGELOG.md` line, PR titled `diagram: <title>`, merge per the shared policy.

## Limits

- One diagram per run. Don't edit other diagrams or `scripts/make_diagrams.py`.
- Never draw anything that implies diagnosis, or depict real people.
