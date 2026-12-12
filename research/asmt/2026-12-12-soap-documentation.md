# SOAP notes and treatment documentation (coverage check)

- Area: asmt
- Date: 2026-12-12
- Researcher: claude (Perplexity connector, coverage sprint)
- Status: applied
- Kind: coverage (area already at target; checks existing items against current sources and fills small gaps)
- Question asked: `perplexity_search` (domains abmp.com, amtamassage.org): 'massage treatment plan goals SMART measurable reassessment progress documentation frequency of sessions'. Page text read from the search extracts of each ABMP page.

## Summary

The topic is already well covered by reviewed items (asmt-t01, f01, c001, c003, c021, c023, c024, c044, q001, q007, q008, q017, q018, q019). The current ABMP SOAP Charting page still says every session must be documented, even relaxation sessions, and still gives the symptom details (location, onset, duration, frequency, intensity) the items use. One gap: CARE notes, an alternative charting format ABMP publishes, were not covered. Added one card.

## Sources

| id | Title | Publisher | URL | Tier | Accessed |
|---|---|---|---|---|---|
| abmp-soap-charting | SOAP Charting (Massage & Bodywork, Jan/Feb 2021) | ABMP | https://www.abmp.com/massage-and-bodywork-magazine/issues/januaryfebruary-2021/soap-charting | professional | 2026-12-12 |
| abmp-care-notes | Documenting Massage Therapy with CARE Notes | ABMP | https://www.abmp.com/img/members/business_management/documenting_with_care_notes.pdf | professional | 2026-12-12 |

## Findings

- SOAP remains the most widely used charting format; wellness-only sessions still need documenting, in less detail. [abmp-soap-charting]
- Subjective data at later sessions records changes since the last session. Symptoms are recorded with location, onset, duration, frequency and intensity on a pain scale. [abmp-soap-charting]
- CARE notes: Condition of client, Action taken, Response of client, Evaluation (optional; plans and recommendations). Completed after every session. [abmp-care-notes]

## Applied

- Added asmt-c101 (CARE notes). Reviewed in this sprint (see `research/reviews/2026-12-12-asmt-coverage.md`).

## Corrections to existing items

None needed.
