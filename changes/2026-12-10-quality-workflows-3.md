### Added
- Nightly live-site health check (`.github/workflows/site-health.yml`, `scripts/site_health.py`, 10:53 UTC): loads the published guide, runs the smoke test on it, and compares its build stamp with main. Keeps one issue labelled `site-health` open while the site is down, broken or more than 6 hours behind main.
- CodeQL code scanning for JavaScript, Python and the workflows, and Dependabot for GitHub Actions versions (weekly, one grouped PR).
- `docs/quality-checks.md` lists every automated check and how to run it locally.
