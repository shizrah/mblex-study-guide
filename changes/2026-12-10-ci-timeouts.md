### Fixed
- CI: Playwright install is its own step with a 12-minute cap, the smoke test a 5-minute cap and the whole job 20 minutes, so a slow apt mirror (one run on main spent 7.5 minutes downloading Chromium's system libraries) can't hold the deploy indefinitely.
