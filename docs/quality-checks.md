# Automated quality checks

Everything here runs on GitHub Actions with no AI, so none of it counts against the agents' run budget.

| Check | Where | When | What happens when it finds something |
|---|---|---|---|
| Validate, build, smoke test | `.github/workflows/validate.yml` | every PR and push to main | the `validate` check fails |
| Accessibility (axe-core, WCAG 2.2 A/AA) | inside `scripts/smoke_test.mjs` | same | fails on any **serious or critical** violation; minor ones are ignored so CI isn't flaky |
| Image and page size budgets | `scripts/check_images.py` (step in validate) | same | warning annotation over budget; fails over the hard limit. `--fix` shrinks files |
| Changelog fragments | `scripts/changelog.py` (run by `validate.py`) | same | malformed fragment fails validate; editing `CHANGELOG.md` or skipping a fragment only warns |
| Content diff comment | `.github/workflows/content-diff.yml`, `scripts/content_diff.py` | every PR | one comment on the PR, updated on each push; flags changed correct answers |
| Source links | `.github/workflows/source-links.yml`, `scripts/check_links.py` | Mondays 09:17 UTC, or Run workflow | one open issue labelled `source-links`; closed when all links are fine |
| Live-site health | `.github/workflows/site-health.yml`, `scripts/site_health.py` | daily 10:53 UTC, or Run workflow | one open issue labelled `site-health` (down, behind main by more than 6 hours, or failing the smoke test); closed when healthy |
| Site audit (speed, a11y, content cues) | `.github/workflows/site-audit.yml`, `scripts/site_audit.py` | every 12 h, 03:47 and 15:47 UTC, or Run workflow | rewrites one rolling issue labelled `site-audit` (title says how many things to fix); the Claude auditor agent works it ([`agents/auditor.md`](agents/auditor.md)) and the agent dashboard shows it |
| Code scanning | `.github/workflows/codeql.yml` | PRs and pushes touching code, Wednesdays | alerts under Security > Code scanning |
| Dependency updates | `.github/dependabot.yml` | Mondays | one grouped PR bumping GitHub Actions versions |
| Branch prune | `.github/workflows/prune-branches.yml` | Sundays 06:41 UTC, or Run workflow (dry run by default) | deletes branches whose PRs are closed (nothing pushed since, last commit over 3 days old) or that are already in main; never one with an open PR. The run summary lists every branch and why |

Run any of them locally:

```bash
python3 scripts/changelog.py check
python3 scripts/content_diff.py origin/main
python3 scripts/check_links.py --only ncbi      # some sites block bots; those are listed separately
python3 scripts/check_images.py
python3 scripts/site_health.py
python3 scripts/site_audit.py                   # add --lh-mobile/--lh-desktop Lighthouse JSON for speed scores
npm install --no-save axe-core@4 && node scripts/smoke_test.mjs
```

## How the site health check knows the live version

`scripts/build.py` stamps the page with `<meta name="mblex-build" content="<commit>">` (from `git rev-parse HEAD`). The health check reads it from the live page (falling back to the site's `deploy.json`), asks GitHub's compare API what main has changed since, and only counts files that ship (`data/`, `assets/`, `index.html`, `scripts/build.py`). The deploy itself is `deploy-site.yml` ([site-deploy.md](site-deploy.md)).
