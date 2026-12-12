# Diabetes and thyroid conditions (coverage check)

- Area: path
- Date: 2026-12-12
- Researcher: claude (Perplexity connector, coverage sprint)
- Status: applied
- Kind: coverage (area already at target; checks existing items against current sources and fills gaps)
- Question asked: ABMP diabetes article re-read with perplexity_context; ABMP hypothyroidism article (Spring 2026) found with perplexity_search; gap filled.

## Summary

Diabetes was well covered. Thyroid conditions had no items. Added three hypothyroidism cards. Fixed c068: the source says schedule mid insulin cycle and 'not right after they've eaten or when they are very hungry', not 'not right after an injection'.

## Sources

| id | Title | Publisher | URL | Tier | Accessed |
|---|---|---|---|---|---|
| abmp-diabetes-complications-2023 | Diabetes Complications (Massage & Bodywork, Nov/Dec 2023) | ABMP | https://www.abmp.com/massage-and-bodywork-magazine/issues/novemberdecember-2023/diabetes-complications | professional | 2026-12-10 |
| abmp-hypothyroidism-2026 | Working with Clients with Hypothyroidism (Massage & Bodywork, Spring 2026) | ABMP | https://www.abmp.com/massage-and-bodywork-magazine/issues/spring-2026/working-with-clients-with-hypothyroidism | professional | 2026-12-12 |
| statpearls-hypoglycemia | Hypoglycemia (StatPearls) | StatPearls Publishing (NCBI Bookshelf) | https://www.ncbi.nlm.nih.gov/books/NBK534841/ | textbook | 2026-12-10 |

## Findings

- Don't rub an insulin injection site; schedule mid-cycle when levels are stable; agree a hypoglycemia plan in advance. [abmp-diabetes-complications-2023]
- Hypothyroidism, most often Hashimoto thyroiditis: fatigue, brain fog, weight gain, sluggish digestion, dry skin; raised heart disease risk. [abmp-hypothyroidism-2026]

## Applied

Added path-c087 to c089 (reviewed the same day).

## Corrections to existing items

path-c068 corrected to match the source.
