# Benefits & effects source check (26 items)

- Area: ben
- Date: 2026-12-10
- Researcher: perplexity (via the Perplexity connector in Claude, `perplexity_reason`), verified by claude
- Status: applied (23 items); 3 items still need a source
- Question asked: same format as `research/asmt/2026-12-10-source-check-prompt.md`, with the 26 `ben` items

## Summary

Perplexity confirmed all 6 keyed answers and flagged 6 items as overstated. Claude opened 17 proposed pages and kept 14 sources. Three items remain `needs-source`:

- **`ben-f04`, `ben-c005` (general → specific → general; superficial → deep → superficial).** The only page that says this is a Hands On Online Education PDF on a content-delivery network. It is third-party, so it can't be the sole source under our rules.
- **`ben-c004` (tapotement: hacking, cupping, tapping).** The verified sources only say "percussion". The named strokes and the "stimulating" effect still need a source.

## Main corrections

- **`ben-f01` physiological effects.** Added a caveat that evidence strength varies. The supported effects are lower heart rate and blood pressure, a vagal/parasympathetic shift, local circulation, and pain relief (Field 2014; UW CME).
- **`ben-f06` cold.** Changed "24 to 72 hours" to "the first day or two", per MedlinePlus ankle-sprain aftercare. Added that cold should be avoided with Raynaud's or impaired sensation (Physiotherapy Canada; UW CME).
- **`ben-f07`, `ben-c010` lymphatic drainage.** "Toward the nodes" was not supported. The item now says the Vodder method uses a very light touch instead of heavy pressure (Buckley 2009).
- **`ben-c002` effleurage.** Now "distal to proximal (toward the heart)".
- **`ben-c003` petrissage.** Now "kneading: lifting and wringing".
- **`ben-c012` pre-event.** Now "short, quick and light, no deep tissue work" (AMTA).

## Sources (kept)

field-2014-massage-review, sherman-2006-massage-taxonomy, hk-common-massage-techniques, aapmr-thermal-modalities, medlineplus-ankle-sprain, physiocan-2010-epa-contraindications, uw-physical-agents, buckley-2009-mld-review, statpearls-myofascial-pain, brummitt-2008-sports-massage, amta-post-event, amta-event-day, nccih-reflexology, cleveland-reflexology. Full details are in `data/sources.json`.

## Sources (dropped or not used)

| Proposed | Why |
|---|---|
| Hands On Online Education MT6.pdf (rackcdn.com) | Third-party CDN copy; can't be a sole source |
| Goats 1994, BJSM Part 2 | Verified, but the highlights didn't show specific claims; not needed |
| PMC9131957 (Vodder vs Casley-Smith), PMC6159489 (pre-event review) | Not verified this round; not needed |

## Open follow-ups

- Find a textbook or professional source for session sequencing (general → specific → general) and for the tapotement strokes.
