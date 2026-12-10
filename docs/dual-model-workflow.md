# Dual-model workflow: Perplexity + Claude

Two models, each doing what it is best at, each checking the other.

| | Perplexity | Claude |
|---|---|---|
| Main job | Research and fact-checking with live citations | Building: JSON content, app code, validation, PRs |
| Strength | Current web sources, citations on every answer | Long-context editing, code, consistent formatting, item-writing quality |
| Weakness to guard against | Can cite weak or third-party pages; can drift from the schema | Can state textbook facts from memory without a source |
| Reads | `AGENTS.md`, `PERPLEXITY.md` | `AGENTS.md`, `CLAUDE.md` (auto-loaded by Claude Code) |
| Writes | `research/<area>/<date>-<topic>.md` | `data/`, `assets/`, `scripts/`, `docs/` |

`AGENTS.md` is the shared contract. Keep rules there so both models see the same thing.

## The loop

```
 1. Plan         You pick a target (e.g. "20 pathology questions") or open an issue.
 2. Research     Perplexity: sources + findings + proposed items  → research/path/2026-12-12-meds.md
 3. Build        Claude: note → data/areas/path.json, sources → data/sources.json, validate, build, PR
 4. Cross-review The model that did NOT draft an item reviews it with docs/content-review-checklist.md
 5. You approve  Skim the PR, try the built page, merge. Items move draft → reviewed.
```

### Sourcing the migrated v1 content

The first 176 items came from the original single-page guide without per-item citations, so they are `needs-source`. Work through them one area at a time, heaviest first (asmt, eth, ben, prac, path, kin, ap):

1. Ask Claude: "List the needs-source items in `asmt` as a Markdown table."
2. Paste the table into Perplexity with: "Find a supporting source for each, or flag it as wrong."
3. Save the reply as a research note; ask Claude to apply it. Items with good sources become `draft`; wrong ones get fixed or retired.

## Who reviews what

- Item drafted by **Perplexity** → Claude reviews wording, distractors, scope and schema.
- Item drafted by **Claude** → Perplexity verifies the keyed answer and the facts against sources.
- Anything about **exam logistics** (fees, timing, outline) → must cite FSMTB; you confirm.
- You are the final reviewer. Neither model's "reviewed" replaces your judgement or your school's textbooks.

## Tips

- Keep each research request to one topic and 10 to 20 items. Bigger batches get sloppier.
- Ask Perplexity for primary sources explicitly; it otherwise mixes in prep-company blogs.
- When the two models disagree, that item goes to you with both sources. Your textbook wins.
- This Claude workspace also has a Perplexity connector, so Claude can run quick searches itself. Use Perplexity directly for deeper research threads you want to keep.
