# Sources and citations

## Source tiers

| Tier | Examples | Use |
|---|---|---|
| `official` | FSMTB handbook, FSMTB website, state massage boards | Required for anything about the exam itself |
| `professional` | AMTA, ABMP, NIH / MedlinePlus, CDC, peer-reviewed journals | Good for clinical and safety facts |
| `textbook` | Werner *Pathology*, Biel *Trail Guide to the Body*, Fritz *Mosby's Fundamentals*, Salvo *Massage Therapy* | Good for anatomy, kinesiology, techniques; give edition and page in `note` |
| `third-party` | Prep companies, blogs, forums, YouTube | Leads only. Never the sole source for a fact |

## OpenStax on hold

**OpenStax is on hold** (2026-12-10): its pages now show CC BY-NC-SA and restrict feeding content into AI tools without permission. Until the owner confirms the licence, don't read OpenStax pages for new content and don't use OpenStax images. Existing citations stay as they are. Prefer StatPearls / NCBI Bookshelf, NIH and CDC pages, public-domain *Gray's Anatomy* (1918), and Wikimedia Commons files marked public domain, CC0 or CC BY.

## Adding a source

Add it to `data/sources.json` first:

```json
{"id": "werner-pathology-7e", "title": "A Massage Therapist's Guide to Pathology, 7th ed.", "publisher": "Books of Discovery", "url": "https://www.booksofdiscovery.com/", "tier": "textbook", "accessed": "2026-12-12"}
```

- `id`: lowercase, hyphenated, short and stable. Include edition or year when it matters.
- `url`: the real page or PDF, never a Perplexity or chat link. For print textbooks, the publisher page is fine.
- `accessed`: the date someone actually opened it (YYYY-MM-DD).

(The example above is illustrative; check the edition and publisher before adding it.)

## Citing in an item

```json
"sources": [{"id": "fsmtb-handbook-2026", "note": "p. 12, content outline"}]
```

`note` is optional but encouraged: page, section, or a few words that locate the claim.

## Research notes

Research notes in `research/` use footnote-style ids that match `data/sources.json` ids, so Claude can carry them over directly. See `research/_template.md`.
