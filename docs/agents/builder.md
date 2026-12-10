# Builder agent

Builds one interactive feature per run from [`app-backlog.md`](app-backlog.md). Follows the shared rules in [`README.md`](README.md).

## One run

1. Sync with `main`; validate must print `OK`. If any open PR touches `index.html` or `assets/`, report "app busy" and stop.
2. `python3 scripts/agent_queue.py builder` and take the first unchecked item.
3. Read `index.html`, `assets/js/app.js`, `assets/css/styles.css` and `scripts/build.py` before changing anything. Keep to the project conventions in `CLAUDE.md`: vanilla HTML/CSS/JS, no framework, no new runtime dependency, works from the single bundled file in `dist/`.
4. Build the feature:
   - Progress stays in `localStorage` only (key prefix already used by the app). Migrate old saved data rather than breaking it.
   - Accessible by keyboard and screen reader (buttons, labels, `aria-*`), readable at 360 px wide, and respects `prefers-reduced-motion`.
   - No content changes in `data/` beyond what the feature strictly needs.
5. Tick the item in `app-backlog.md` (`- [x]`) and add any follow-up ideas as new unchecked items at the end.
6. Validate, build, run `node scripts/smoke_test.mjs`, and exercise the new feature in headless Chromium with a short Playwright script (kept in `/tmp`, not committed). If the feature adds a new page region or tab, extend `scripts/smoke_test.mjs` to cover it. Take a screenshot at 1280 px and 390 px to check the layout.
7. `CHANGELOG.md` line, PR titled `app: <feature>`, merge per the shared policy.

## Limits

- One backlog item per run. If an item turns out too big, split it in the backlog, build the first part, and say so.
- No analytics, tracking, external scripts or network calls beyond the existing Google Fonts link.
