# Confidentiality, HIPAA and records (coverage check)

- Area: eth
- Date: 2026-12-12
- Researcher: claude (Perplexity connector, coverage sprint)
- Status: applied
- Kind: coverage (area already at target; checks existing items against current sources and fills gaps)
- Question asked: `perplexity_search` (domains abmp.com, amtamassage.org, hhs.gov): 'massage client records how long keep, client right to access records, release of information signed, HIPAA covered entity electronic billing'. Page text read from search extracts.

## Summary

Reviewed items already cover confidentiality exceptions, releasing records with written consent, minors and who must follow HIPAA (eth-t07, c007, c033, c034, q004, q030, q032). ABMP's HIPAA and billing articles add what PHI is, business associates, and the rule never to release a chart to an attorney without the client's signed release. Added 1 question and 2 cards. Record-retention periods vary by state and setting, so no item states a number.

## Sources

| id | Title | Publisher | URL | Tier | Accessed |
|---|---|---|---|---|---|
| abmp-hipaa-2019 | HIPAA: Privacy Laws and Protected Health Information (Massage & Bodywork, Jul/Aug 2019) | ABMP | https://www.abmp.com/massage-and-bodywork-magazine/issues/julyaugust-2019/hipaa-privacy-laws-and-protected-health-information | professional | 2026-12-12 |
| abmp-bill-or-not-2015 | To Bill Or Not to Bill (Massage & Bodywork, May/Jun 2015) | ABMP | http://www.abmp.com/massage-and-bodywork-magazine/issues/mayjune-2015/bill-or-not-bill | professional | 2026-12-12 |
| hhs-hipaa-covered-entities | Covered Entities and Business Associates | U.S. Department of Health and Human Services | https://www.hhs.gov/hipaa/for-professionals/covered-entities/index.html | official | 2026-12-10 |

## Findings

- HIPAA protects individually identifiable health information held or sent by a covered entity in any form: electronic, paper or oral. Business associates (billing firms, data backup, collection agencies) may handle PHI and the practice can be liable for them. Store paper records where only you and your staff can reach them. [abmp-hipaa-2019]
- HIPAA's transaction rules matter when a therapist bills insurance or sends billing information electronically; privacy duties then apply. Never release chart notes or billing records to an attorney without the client's signed release. [abmp-bill-or-not-2015]
- Retention periods in federal rules differ by setting (5 to 6 years or state law); massage-specific retention is set by states, so items avoid a single number.

## Applied

Added eth-q072, eth-c075, eth-c076 (c076 reworded after the Perplexity check to note that subpoenas and court orders follow their own rules).

## Corrections to existing items

None needed.
