# Assessment area source check (all 24 items)

- Area: asmt
- Date: 2026-12-10
- Researcher: perplexity (via the Perplexity connector in Claude, `perplexity_reason`), verified by claude
- Status: applied
- Question asked: `research/asmt/2026-12-10-source-check-prompt.md`

## Summary

Perplexity found support for all 24 items and flagged `asmt-f01` for a wording fix. Claude then opened each cited source (Perplexity Context API, 2026-12-10). Of the 11 sources Perplexity proposed, 9 were confirmed and kept. Two were dropped. The Washington WAC page blocked automated fetching, and the "Textbook of Remedial Massage" PDF on a third-party site failed to load and may not be an authorized copy.

Claude's verification produced four changes beyond Perplexity's:

- **Palpation (`asmt-f07`, `asmt-c008`).** The confirmed ABMP source lists texture, tone, temperature and **hydration**, not tenderness. Both items were reworded to match. Tenderness is widely taught, but it needs its own source before it comes back.
- **Goals in SOAP (`asmt-c002`).** ABMP puts functional goals under Assessment, not Subjective. "Goals" was removed from the S-section answer.
- **Plumb line (`asmt-f03`, `asmt-c004`).** Reworded to "shoulder joint" and "slightly anterior", following Kendall & McCreary as quoted in Peterson 1997.
- **SOAP sections vary.** Where treatment details go (Objective vs. a separate "actions taken" line) depends on the form and the state. This is noted on `asmt-c003`.

State-specific: intake, consent and record rules differ by state. Massachusetts 269 CMR 5.00 is cited as one example, not as a national rule.

## Sources (kept)

| id | Title | Publisher | URL | Tier | Accessed |
|---|---|---|---|---|---|
| fsmtb-content-outline | MBLEx Content Outline | FSMTB | https://fsmtb.org/wp-content/uploads/2025/12/MBLEx-Content-Outline.pdf | official | 2026-12-10 |
| amta-soap-notes | Massage Therapy SOAP Notes | AMTA | https://www.amtamassage.org/resources/forms-templates/soap-notes/ | professional | 2026-12-10 |
| abmp-soap-charting | SOAP Charting | ABMP | https://www.abmp.com/massage-and-bodywork-magazine/issues/januaryfebruary-2021/soap-charting | professional | 2026-12-10 |
| abmp-informed-consent | Informed Consent | ABMP | https://www.abmp.com/massage-and-bodywork-magazine/issues/januaryfebruary-2014/informed-consent | professional | 2026-12-10 |
| ma-269-cmr-5 | 269 CMR 5.00 Code of Professional Ethics and Standards | Massachusetts Board of Registration of Massage Therapy | https://www.mass.gov/doc/269-cmr-5-code-of-professional-ethics-and-standards-of-ethical-practice/download | official | 2026-12-10 |
| peterson-1997-jospt | Four Objective Techniques for Measuring Forward Shoulder Posture | JOSPT | https://www.jospt.org/doi/pdf/10.2519/jospt.1997.25.1.34 | professional | 2026-12-10 |
| chang-2023-ucs-review | Treatment of Upper Crossed Syndrome: A Narrative Systematic Review | Healthcare (PMC) | https://pmc.ncbi.nlm.nih.gov/articles/PMC10454745/ | professional | 2026-12-10 |
| ghaffari-2026-lcs-rct | NASM corrective exercises in women with lower cross syndrome (RCT) | PLOS ONE | https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0337804 | professional | 2026-12-10 |
| racgp-2021-gait | Gait assessment in general practice | RACGP / AJGP | https://www1.racgp.org.au/ajgp/2021/november/gait-assessment-in-general-practice | professional | 2026-12-10 |

## Sources (dropped)

| Proposed id | URL | Why dropped |
|---|---|---|
| wa-recordkeeping | https://app.leg.wa.gov/wac/default.aspx?cite=246-830-565 | Could not be fetched to verify; claims are covered by ABMP and Massachusetts sources instead |
| remedial-massage-text | maa.org.au PDF of *Textbook of Remedial Massage* | Fetch failed (503); third-party hosting of a textbook, authorization unclear |

## Results

| Item | Perplexity verdict | Final | Sources | Change made |
|---|---|---|---|---|
| asmt-f01 | needs correction | draft | amta-soap-notes, abmp-soap-charting | Assessment = progress toward goals, treatment effectiveness |
| asmt-f02 | supported | draft | ma-269-cmr-5, abmp-informed-consent | none |
| asmt-f03 | supported | draft | peterson-1997-jospt | "shoulder joint", "slightly in front of" |
| asmt-f04 | supported | draft | chang-2023-ucs-review | none |
| asmt-f05 | supported | draft | ghaffari-2026-lcs-rct | none |
| asmt-f06 | supported | draft | racgp-2021-gait, abmp-soap-charting | none |
| asmt-f07 | supported | draft | abmp-soap-charting | tenderness → hydration (source wording) |
| asmt-f08 | supported | draft | fsmtb-content-outline, ma-269-cmr-5 | none |
| asmt-c001 | supported | draft | amta-soap-notes | none |
| asmt-c002 | supported | draft | abmp-soap-charting | removed "goals" from S |
| asmt-c003 | supported | draft | abmp-soap-charting | none (placement varies, noted) |
| asmt-c004 | supported | draft | peterson-1997-jospt | "shoulder joint", "slightly anterior" |
| asmt-c005 | supported | draft | chang-2023-ucs-review | none |
| asmt-c006 | supported | draft | ghaffari-2026-lcs-rct | none |
| asmt-c007 | supported | draft | racgp-2021-gait | none |
| asmt-c008 | supported | draft | abmp-soap-charting | now "texture, tone, temperature, hydration" |
| asmt-c009 | supported | draft | fsmtb-content-outline | none ("first step" is a study sequence, not a legal rule) |
| asmt-c010 | supported | draft | fsmtb-content-outline | none |
| asmt-q001 | supported | draft | abmp-soap-charting | none |
| asmt-q002 | supported | draft | abmp-soap-charting | none |
| asmt-q003 | supported | draft | chang-2023-ucs-review | none |
| asmt-q004 | supported | draft | fsmtb-content-outline, ma-269-cmr-5 | none |
| asmt-q005 | supported | draft | ghaffari-2026-lcs-rct | none |
| asmt-q006 | supported | draft | abmp-soap-charting, ma-269-cmr-5 | none |

## Open follow-ups

- Find a professional or textbook source that lists tenderness as a palpation finding, then consider restoring it.
- Items stay `draft` until you review the PR. Once you approve, they can move to `reviewed`.
