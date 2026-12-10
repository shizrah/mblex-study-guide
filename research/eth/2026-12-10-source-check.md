# Ethics area source check (all 24 items)

- Area: eth
- Date: 2026-12-10
- Researcher: perplexity (via the Perplexity connector in Claude, `perplexity_reason`), verified by claude
- Status: applied
- Question asked: same format as `research/asmt/2026-12-10-source-check-prompt.md`, with the 24 `eth` items

## Summary

Perplexity confirmed the keyed answer on all 6 questions. It flagged 6 items as overstated, mainly items that presented one state's rule or a code's rule as universal. Claude opened every cited page (Perplexity Context API, 2026-12-10) and kept 7 sources. Two were dropped. The Connecticut statute could not be fetched. The HHS HIPAA summary is real, but it only governs HIPAA covered entities and adds nothing the professional codes don't already say.

Main corrections:

- **Scope (`eth-f01`, `eth-c010`).** None of the verified sources says, nationwide, that therapists can't "prescribe" or do "joint manipulation". Scope is defined state by state. Both items now say only what the sources support: no diagnosing, stay within state scope and training, refer out, and don't psychoanalyze (ABMP).
- **Countertransference (`eth-f03`, `eth-c004`).** Now uses ABMP's definition: the therapist *lets their own unresolved feelings influence* the relationship.
- **Dual relationships (`eth-f04`).** Now framed as relationships that could impair judgment or exploit the client. Adds NCBTMB's 6-month minimum before any sexual relationship, and notes that state rules vary.
- **Confidentiality (`eth-f06`, `eth-c007`).** Now follows NCBTMB and ABMP wording: the client's written consent, medical necessity, or when required by law. The old list (court order, abuse, threat) was not a complete or universal set.
- **Sexual comments (`eth-f05`, `eth-c006`).** Now says pause and restate the boundary, end the session if the behavior continues, and document it (NCBTMB Standard VI(b), ABMP 2026). "Zero tolerance" now applies to the therapist's conduct, which is what the codes say.

State-specific: the Wisconsin statute is cited as one example of the consent and confidentiality rules, not as a national rule.

## Sources (kept)

| id | Title | Publisher | URL | Tier |
|---|---|---|---|---|
| ncbtmb-code-of-ethics | Code of Ethics | NCBTMB | https://ncbtmb.org/code-of-ethics/ | professional |
| ncbtmb-standards-of-practice | Standards of Practice | NCBTMB | https://ncbtmb.org/standards-of-practice/ | professional |
| abmp-code-of-ethics | ABMP's Code of Ethics for Massage Therapists | ABMP | https://www.abmp.com/abmp-s-code-of-ethics-for-massage-therapists | professional |
| abmp-transference | Transference and Countertransference | ABMP | https://www.abmp.com/massage-and-bodywork-magazine/issues/novemberdecember-2018/transference-and-countertransference | professional |
| abmp-sexual-assault-2026 | How Therapists Can Protect Themselves from Sexual Assault | ABMP / Massage Ethics Council | https://www.abmp.com/massage-and-bodywork-magazine/issues/autumn-2026/how-therapists-can-protect-themselves-from-sexual-assault | professional |
| fsmtb-model-practice-act | Model Massage Therapy Practice Act | FSMTB | https://fsmtb.org/wp-content/uploads/2024/03/model_massage_therapy_practice_act.pdf | official |
| wi-stat-460 | Wisconsin Statutes 460.11-460.12 | Wisconsin Legislature | https://docs.legis.wisconsin.gov/statutes/statutes/460/12 | official |

Also reused: `abmp-informed-consent` (sample form: "massage therapists do not diagnose").

## Sources (dropped)

| Proposed | Why dropped |
|---|---|
| Connecticut ch. 384a (cga.ct.gov) | Could not be fetched to verify |
| Pennsylvania 49 Pa. Code 20.41, Maryland COMAR 10.65 | Not verified this round; state-specific, not needed once professional codes covered the items |
| HHS Summary of the HIPAA Privacy Rule | Verified, but applies only to HIPAA covered entities; not needed |

## Results

| Item | Perplexity | Final | Change |
|---|---|---|---|
| eth-f01 | needs correction | draft | Scope wording limited to what sources support |
| eth-f02 | supported | draft | none |
| eth-f03 | supported | draft | Countertransference definition per ABMP |
| eth-f04 | needs correction | draft | Impair-judgment framing; NCBTMB 6-month rule |
| eth-f05 | needs correction | draft | Pause/restate/end/document; therapist-conduct framing |
| eth-f06 | needs correction | draft | Consent / medical necessity / required by law |
| eth-f07, eth-f08 | supported | draft | none |
| eth-c001, c002, c005, c008, c009 | supported | draft | none |
| eth-c003 | supported | draft | "unresolved feelings" wording |
| eth-c004 | needs correction | draft | ABMP definition |
| eth-c006 | supported | draft | Matches the NCBTMB/ABMP protocol |
| eth-c007 | needs correction | draft | Consent / medical necessity / required by law |
| eth-c010 | needs correction | draft | Diagnosing, psychoanalyzing, untrained techniques |
| eth-q001 to q006 | supported | draft | none (keyed answers confirmed) |

## Open follow-ups

- Find an official source (FSMTB or several state acts) on prescribing and spinal/joint manipulation being outside massage scope. These are commonly tested, so a sourced flashcard is worth adding.
- Consider a "check your state" note in the app for state-specific rules.
