# Contributing

Thanks for helping. This is a personal study project, so the bar is: accurate, sourced, original, and easy to study from.

## Ground rules

Read [`AGENTS.md`](AGENTS.md). It applies to people and AI models alike. The short version:

- Original content only. Never copy real or "recalled" MBLEx questions, textbook passages, or other question banks.
- Cite sources from `data/sources.json`, or mark the item `needs-source`.
- Keep answers within massage scope of practice.

## Workflow

1. Open an issue (content error, new content, or app idea) or pick one.
2. Branch from `main`: `content/<area>-<topic>`, `app/<feature>`, `docs/<topic>`, or `fix/<thing>`.
3. Make the change. For content, see "Adding or editing content" in the README.
4. Run `python3 scripts/validate.py` (must print `OK`) and `python3 scripts/build.py`.
5. Add a changelog fragment, a new file in `changes/` (see `changes/README.md`). Don't edit `CHANGELOG.md` directly.
6. Open a pull request using the template. Content PRs need the [review checklist](docs/content-review-checklist.md) filled in by someone (or some model) other than the author.

## Commit messages

Short, imperative, with a prefix: `content: add 10 kinesiology flashcards`, `app: add review-misses mode`, `docs: clarify sourcing tiers`, `fix: wrong answer index in eth-q004`.

## Versioning

[Semantic Versioning](https://semver.org/), loosely: minor for new content batches or features, patch for fixes, major if the data format changes in a breaking way. Tag releases `vX.Y.Z` and run `python3 scripts/changelog.py release X.Y.Z`, which folds the `changes/` fragments and the **Unreleased** notes under the new version in `CHANGELOG.md`.
