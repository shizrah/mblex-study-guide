# Pathology source check (26 items)

- Area: path
- Date: 2026-12-10
- Researcher: perplexity (via the Perplexity connector in Claude, `perplexity_search` restricted to official and professional domains, plus `perplexity_context`), verified by claude
- Status: applied (26 items)

## Method

Instead of one large `perplexity_reason` prompt, Claude ran one domain-restricted search per topic cluster (DVT, endangerment sites, medications, contraindications, sprain/strain, pregnancy, autonomic dysreflexia, carpal tunnel, arthritis, impetigo, diabetic neuropathy). Every cited claim was read in the returned page text, not in an AI summary.

## Main corrections

- **`path-f01` general contraindications.** Dropped "medical emergency" (true but unsourced) and added that many conditions call for adapting the session (Werner 2018). Intoxication is sourced to ABMP's ethics skill list ("refuse a client... under the influence").
- **`path-f02` local contraindications.** "Undiagnosed lumps" became "tumor sites": the sources support avoiding firm pressure over tumors, not the referral wording. Follow-up below.
- **`path-f03`, `path-c001` DVT signs.** Wording matches MedlinePlus/NHLBI (pain or tenderness, warmth, redness, swelling, usually one side); referral matches NHLBI ("call your provider right away").
- **`path-f04` endangerment sites.** Added Werner's point that these are not no-go areas; broad, flat, light pressure is the accommodation. Replaced "sciatic notch" with sites the article names.
- **`path-f06`, `path-c009` pregnancy.** Added the 20-week threshold and left side preference (StatPearls; ABMP 2015).
- **`path-c006` corticosteroids.** "Fragile bones" removed; AMTA supports thin skin, bruising, avoiding injection sites and gentle strokes.
- **`path-c008` RA vs OA.** OA now "cartilage breaking down with wear or injury" (NIAMS), not just "wear".
- **`path-c012`** reworded: general = no massage this session; local = avoid the area and adapt.

## Sources (kept)

abmp-endangerment-sites-2020, abmp-endangerment-course, amta-massage-and-medication, abmp-medications-matter-2014, abmp-indications-contraindications-2018, abmp-ethics-iq-3-2017, abmp-right-of-refusal-2025, abmp-moms-to-be-2015, ijspt-2018-roller-massage, wjm-2001-massage-therapies, medlineplus-dvt, nhlbi-dvt, medlineplus-sprains-strains, niams-sports-injuries, statpearls-supine-hypotension, statpearls-autonomic-dysreflexia, niams-carpal-tunnel, niams-rheumatoid-arthritis, niams-healthy-joints, medlineplus-impetigo, niddk-peripheral-neuropathy.

## Sources (not used)

| Proposed | Why |
|---|---|
| ABMP member-site brochure (massagebylucy.abmp.com) | Individual practitioner's page, third-party |
| wakemedical.massagetherapy.com contraindications | Individual practice page, third-party |
| NCBTMB pregnancy course PDF on an AMTA chapter site | Course handout; ABMP 2015 and StatPearls cover the same points |
| www-k.abmp.com / d10-web-app.abmp.com mirrors | Non-canonical hostnames; canonical abmp.com pages used instead |

## Open follow-ups

- `ijspt-2018-roller-massage` is about roller massage, so it supports the contraindication list only by analogy. A massage pathology text (e.g. Werner, *A Massage Therapist's Guide to Pathology*) would be a stronger source for `path-f01`, `path-f02`, `path-q004`.
- Find a professional source for "refer an undiagnosed lump before massaging the area" and restore it to `path-f02` if found.
