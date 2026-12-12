# Taxes, bookkeeping and record retention (coverage check)

- Area: prac
- Date: 2026-12-12
- Researcher: claude (Perplexity connector, coverage sprint)
- Status: applied
- Kind: coverage (area already at target; checks existing items against current sources and fills gaps)
- Question asked: Card fact checks with perplexity_ask against IRS pages.

## Summary

Covered by prac-c028, c029, c038, c039, c050 and related questions. Two wording fixes after the IRS pages were compared.

## Sources

| id | Title | Publisher | URL | Tier | Accessed |
|---|---|---|---|---|---|
| irs-self-employment-tax | Self-employment tax (Social Security and Medicare taxes) | IRS | https://www.irs.gov/businesses/small-businesses-self-employed/self-employment-tax-social-security-and-medicare-taxes | professional | 2026-12-10 |
| irs-record-retention | How long should I keep records? | IRS | https://www.irs.gov/businesses/small-businesses-self-employed/how-long-should-i-keep-records | professional | 2026-12-10 |

## Findings

- Self-employment tax 15.3% (12.4% Social Security up to the wage base, 2.9% Medicare), owed on net earnings of $400 or more; Schedule C and Schedule SE. [irs-self-employment-tax]
- Keep most records 3 years; 6 years if more than 25% of gross income was omitted; employment tax records at least 4 years. [irs-record-retention]

## Applied

No new items needed.

## Corrections to existing items

prac-c028 now notes the wage-base cap; prac-c038 now says 'more than 25% of gross income was left off the return' (was 'under-reported').
