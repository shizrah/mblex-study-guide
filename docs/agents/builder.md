# Builder agent

Builds one interactive feature per run from [`app-backlog.md`](app-backlog.md). Follows the shared rules in [`README.md`](README.md).

## One run

1. Sync with `main`; validate must print `OK`. If any open PR touches `index.html` or `assets/`, report "app busy" and stop.
2. `python3 scripts/agent_queue.py builder` and take the first unchecked item. **If the backlog is empty, switch off this agent's own scheduled task** (list scheduled tasks and disable the enabled one named "MBLEx builder ...", if your tools allow it), report "app backlog done, builder paused", and stop. Add backlog items and ask Claude to "resume the builder" to restart it.
3. Read `index.html`, `assets/js/app.js`, `assets/css/styles.css` and `scripts/build.py` before changing anything. Keep to the project conventions in `CLAUDE.md`: vanilla HTML/CSS/JS, no framework, no new runtime dependency, works from the single bundled file in `dist/`.
4. Build the feature:
   - Progress stays in `localStorage` only (key prefix already used by the app). Migrate old saved data rather than breaking it.
   - Accessible by keyboard and screen reader (buttons, labels, `aria-*`), readable at 360 px wide, and respects `prefers-reduced-motion`.
   - No content changes in `data/` beyond what the feature strictly needs.
5. Tick the item in `app-backlog.md` (`- [x]`) and add any follow-up ideas as new unchecked items at the end.
6. Validate, build, run `node scripts/smoke_test.mjs`, and exercise the new feature in headless Chromium with a short Playwright script (kept in `/tmp`, not committed). Extend `scripts/smoke_test.mjs` to cover the new feature (it is in the builder's paths): at least that it renders and one interaction works without console errors. Only add checks; never remove or loosen an existing one. Install `axe-core` (`npm install --no-save axe-core@4`) so the smoke test's accessibility scan runs locally as it does in CI: it fails on serious or critical WCAG violations (contrast, missing names, focusable items inside an `img`). Take a screenshot at 1280 px and 390 px to check the layout.
7. changelog fragment in `changes/`, PR titled `app: <feature>`, merge per the shared policy.

## Realism

The owner asked (2026-12-10) for interactive components to look and feel realistic, not like flat widgets.

- Use the realistic art in `data/diagrams/` (entries with `"style": "realistic"`) as the stage for interactions: tap a muscle or region on the real figure, drag labels onto the real structure, highlight the actual shape rather than a dot.
- Hit areas follow the structure's outline (an SVG path or the label's region), not a square button.
- Motion mimics real movement: eased timing, anatomical ranges, a clear start and end. Always respect `prefers-reduced-motion` and the app's own reduce-motion setting.
- Give detailed art room: zoom and pan where it would otherwise be too small on a phone.
- Feedback looks like a study tool, not a game skin: calm colours from `styles.css`, clear right/wrong states, the correct structure shown after each answer.
- If a feature needs a realistic image that doesn't exist yet, add an entry to `visual-backlog.json` for the illustrator and build the feature against the best existing diagram.

## Limits

- One backlog item per run. If an item turns out too big, split it in the backlog, build the first part, and say so.
- No analytics, tracking, external scripts or network calls beyond the existing Google Fonts link.
