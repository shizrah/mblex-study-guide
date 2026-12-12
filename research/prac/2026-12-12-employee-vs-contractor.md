# Employee vs independent contractor (coverage check)

- Area: prac
- Date: 2026-12-12
- Researcher: claude (Perplexity connector, coverage sprint)
- Status: applied
- Kind: coverage (area already at target; checks existing items against current sources and fills gaps)
- Question asked: IRS 'Independent contractor (self-employed) or employee?' page checked with perplexity_ask; gap filled.

## Summary

Existing items covered the tax forms (c008, W-2 vs 1099-NEC) but not the IRS common-law test. Added a card and a question on the three categories of evidence.

## Sources

| id | Title | Publisher | URL | Tier | Accessed |
|---|---|---|---|---|---|
| irs-contractor-or-employee | Independent contractor (self-employed) or employee? | IRS | https://www.irs.gov/businesses/small-businesses-self-employed/independent-contractor-self-employed-or-employee | official | 2026-12-10 |
| irs-1099-nec-faq | Form 1099-NEC and independent contractors (FAQ: W-2 vs 1099-NEC) | IRS | https://www.irs.gov/faqs/small-business-self-employed-other-business/form-1099-nec-and-independent-contractors | official | 2026-12-10 |

## Findings

- IRS common-law rules group evidence into behavioral control, financial control and the type of relationship. [irs-contractor-or-employee]
- Employees receive a W-2; contractors paid $600 or more get a 1099-NEC. [irs-1099-nec-faq]

## Applied

Added prac-q049 and prac-c055 (reviewed the same day).

## Corrections to existing items

None needed.
