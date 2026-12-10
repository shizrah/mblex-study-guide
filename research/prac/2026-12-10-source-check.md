# Professional practice source check (25 items)

- Area: prac
- Date: 2026-12-10
- Researcher: perplexity (via the Perplexity connector in Claude, `perplexity_reason` and `perplexity_search`), verified by claude
- Status: applied (25 items)
- Question asked: same format as `research/asmt/2026-12-10-source-check-prompt.md`, with the 25 `prac` items

## Summary

All 25 items now cite at least one verified page and are `draft`. Claude opened every proposed URL before citing it. Two items (`prac-c008`, `prac-q005`) were sourced in a second pass with `perplexity_search` restricted to irs.gov and ncbi.nlm.nih.gov.

## Main corrections

- **`prac-q003` draping.** Options are now genitals / back / feet / forearms, so the keyed answer (always draped) is unambiguous (ABMP 2017 sexual misconduct guidance).
- **`prac-f01`, `prac-c005` table height.** Now follows AMTA's body-mechanics guidance instead of a fixed "knuckle height" rule.
- **`prac-f05`, `prac-c002`, `prac-q006` disinfection.** Wording follows CDC definitions: disinfection kills many or all pathogens on surfaces but not bacterial spores; sterilization kills all microbial life.
- **`prac-f07`, `prac-q004` employee vs contractor.** Built around the IRS "right to control" test (behavioral, financial, relationship of the parties), not how or how often the worker is paid.
- **`prac-c008` tax forms.** Back now reads "W-2 for employees; 1099-NEC for independent contractors" (IRS FAQ).

## Sources (kept)

cdc-handwashing, cdc-disinfection-terms, cdc-standard-precautions, amta-body-mechanics, abmp-seated-body-mechanics, abmp-pour-dont-push, abmp-dance-body-mechanics, abmp-good-housekeeping, abmp-healthy-practice-toolkit, abmp-sexual-misconduct-2017, amta-appropriate-guidelines, sba-business-structure, irs-contractor-or-employee, openrn-medical-terminology, irs-1099-nec-faq, ncbi-nbk36548-abbrev. Full details are in `data/sources.json`.

## Sources (dropped or not used)

| Proposed | Why |
|---|---|
| Pennsylvania and Missouri massage board rules | Pages blocked or failed to load; state rules also vary, so a national source is better |
| Early Perplexity answers without primary links | Replaced with the primary pages above |

## Open follow-ups

- `ncbi-nbk36548-abbrev` is a generic abbreviation glossary. A massage or medical-terminology textbook (e.g. SOAP-note abbreviations) would be a stronger source for `prac-q005`.
- Recheck the IRS 1099-NEC threshold if a future item mentions dollar amounts (it changes for payments after 2025-12-31).
