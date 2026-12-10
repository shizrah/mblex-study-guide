# Changelog fragments

Every pull request adds **one new file here** instead of editing `CHANGELOG.md`. Two PRs never touch the same file, so they never conflict.

- **Name:** `<yyyy-mm-dd>-<short-slug>.md`, lower case, for example `2026-12-10-eth-boundaries.md`. Agents use their branch slug, e.g. `2026-12-11-writer-asmt-consent.md`.
- **Content:** the same headings and bullets as `CHANGELOG.md`, nothing else:

  ```markdown
  ### Added
  - Twelve pathology questions on contraindications (path-q081 to q092).

  ### Fixed
  - The timed test no longer repeats a question.
  ```

  Headings allowed: `Added`, `Changed`, `Fixed`, `Removed`, `Research`, `Security`, `Deprecated`.
- **Don't edit someone else's fragment** to add your line; make your own.

`python3 scripts/validate.py` checks every fragment. `python3 scripts/changelog.py show` prints the combined Unreleased section, and `python3 scripts/build.py` writes it to `dist/CHANGELOG.md`. At release, `python3 scripts/changelog.py release X.Y.Z` folds the fragments into `CHANGELOG.md` and deletes them.
