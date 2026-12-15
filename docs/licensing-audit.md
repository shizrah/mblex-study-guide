# Licensing audit of sources and images (2026-12-15)

Question asked: could this guide's content and images be used in a **commercial** product (for example, sold by an LLC), and which sources or assets stand in the way?

This is an engineering audit, not legal advice. Before selling anything, have a lawyer review the "Fix before selling" items. Snapshot: `main` at 507ddce, 395 entries in `data/sources.json`, 1,430 cited items across `data/areas`, `data/atlas`, `data/diagrams.json` and `data/rationales`.

## Short answer

- **Images: commercial use is allowed.** Every third-party image is public domain or CC BY-SA, and the credits are complete. CC BY-SA means anyone who buys a product with these plates may share them under the same licence. You can't lock them up.
- **Text: commercial use is allowed for our own wording.** Our questions, cards and notes are written in our own words. Copyright protects expression, not facts, and a non-commercial licence on a source we *cite* doesn't stop us selling our own text. A scan found no long passages quoted from any source.
- **The real exposure is how some text was produced, not the licences of what we cite.** Two sources have terms that forbid AI use of their content: OpenStax (CC BY-NC-SA plus a no-LLM clause) and Physiopedia (terms of service forbid text mining and AI use). Items written by an AI after reading those pages are the ones to re-source before any commercial release (75 items, listed below).
- **The repo licence is the biggest business question.** Everything is MIT and the repo is public. Anyone may already copy, resell or rebrand the guide, and that stays true for every version already released. A for-profit product would need a different licence for new content (and probably a private repo) from that point on.

## How sources are used

| Licence class | Sources | Cited | Citations | Examples | Commercial impact |
|---|---:|---:|---:|---|---|
| All rights reserved (professional bodies, publishers) | 115 | 108 | 843 | ABMP, AMTA, NCBTMB, FSMTB, Human Kinetics, Cleveland Clinic, IQWiG, National Academies | Cite as references only. Fine as long as wording stays ours (it does). |
| CC BY-NC-ND 4.0 | 134 | 133 | 783 | StatPearls (NCBI Bookshelf) | References only. Never copy or closely paraphrase. StatPearls Publishing sells its own question banks, so keep our questions clearly original. |
| Journal articles (each article has its own licence) | 37 | 37 | 167 | PMC, PLOS ONE, BMC, MDPI, JOSPT | References only. |
| U.S. government works (public domain) | 34 | 34 | 119 | CDC, NCCIH, NIAMS, NHLBI, NIDDK, MedlinePlus, NCI PDQ, IRS, SBA, EEOC, FTC | No restriction. |
| CC BY 4.0 | 12 | 12 | 80 | Open RN Medical Terminology 2e (Chippewa Valley Technical College) | Commercial use allowed with attribution. |
| CC BY-NC-SA 4.0 + no-AI clause | 54 | 15 | 131 | OpenStax A&P 2e, Biology 2e | **Fix before selling** (see below). 39 entries are unused. |
| Terms of service forbid AI/text mining | 1 | 1 | 6 | Physiopedia "End-Feel" | **Fix before selling** (see below). |
| Licensed images | 4 | 4 | 81 | Z-Anatomy, BodyParts3D, Häggström muscle plates | See the images section. |
| Public domain text | 2 | 1 | 1 | Gray's Anatomy (1918) | No restriction. |
| Third-party prep sites | 2 | 0 | 0 | Massage Exam Academy, Open Exam Prep | Unused. Delete the entries. |

Licence evidence (checked 2026-12-15):
- StatPearls: "distributed under the terms of the Creative Commons Attribution-NonCommercial-NoDerivatives 4.0 International (CC BY-NC-ND 4.0) … provided that the article is not altered or used commercially" (book front matter, https://www.ncbi.nlm.nih.gov/books/NBK430685/).
- OpenStax: all books CC BY-NC-SA; "OpenStax content is free to use and adapt, but not for commercial purposes" (https://help.openstax.org/s/article/Commercial-use-under-the-Creative-Commons-License). Book pages also bar use in training or as input to LLMs and generative AI without written permission (seen 2026-12-10, already recorded in `data/sources.json` titles).
- Physiopedia: terms of service section 10 forbid derivative works, "automated analytical technique[s]" on its text, and use of content in developing or training AI systems (https://www.physio-pedia.com/Physiopedia:Terms_of_Service; see also https://www.physio-pedia.com/Physiopedia:AI_Training_Model_Licensing_Policy_An_Open_Letter).
- Open RN: "All Open RN materials have CC-BY 4.0 Creative Commons licensing" (https://www.ncbi.nlm.nih.gov/books/NBK590025/).
- Z-Anatomy: "All the code and content shared by 'Z-Anatomy' is under Creative Commons Attribution-ShareAlike 4.0", models derived from BodyParts3D (CC BY-SA 2.1 Japan) (https://github.com/Z-Anatomy/Models-of-human-anatomy).

## Images

| Origin | Files | Licence | Where used | Credit complete? |
|---|---:|---|---|---|
| Z-Anatomy renders (`data/images/zanatomy/`) | 85 files (29 plate uses, 10 diagrams) | CC BY-SA 4.0 (builds on BodyParts3D, CC BY-SA 2.1 JP) | Nerve and muscle plates, 10 diagrams | Yes. Credits name both upstreams, the changes, and "shared under CC BY-SA 4.0". |
| BodyParts3D renders (`data/images/bodyparts3d/`) | 8 | CC BY-SA 2.1 Japan | Skeleton plates | Yes. |
| Mikael Häggström muscle plates (`data/images/wikimedia/`) | 2 | Public domain | Muscle plates, `ap-directional` | Yes. |
| Original drawings (`data/diagrams/*.svg` without `<image>`) | 29 of 41 | Ours (MIT today) | Diagrams | n/a |
| Icons, app art | — | Ours | App | n/a |
| Fonts (Archivo, Source Sans 3 via Google Fonts) | — | SIL Open Font License | App | Commercial use allowed. |

Notes:
- Removed earlier and confirmed gone: OpenStax art and the Gray fig. 111 scan. Their `sources.json` entries (`commons-planes-of-body-unlabeled`, `commons-gray-111`) are now unused.
- Hiding "Rendered for this guide…" credits under pictures (PR #146) is still compliant because About > Sources > Image credits lists them. Keep that page in any commercial build; CC BY-SA requires the credit to be reasonably reachable.
- Original drawings `ben-strokes`, `prac-body-mechanics` and `ben-modality-tree` cite a Human Kinetics excerpt for facts. They're original drawings, but before selling, have someone eyeball them against the excerpt's figures to confirm nothing was traced.
- Share-alike reach: SVG diagrams that embed a Z-Anatomy render are adaptations and stay CC BY-SA 4.0 as a whole (their credits already say so). Purely original SVGs are not affected.

## Fix before selling

1. **OpenStax-dependent items (69 items, 65 of them cite only OpenStax).**
   - `data/atlas/bones.json`: 63 bone entries cite `openstax-ap2e-6-2`, `-7-2`, `-7-3`, `-7-4`, `-8-1` to `-8-4`, `-14-1` and `openstax-bio2e-38-terms`; 62 cite nothing else.
   - Diagrams citing only OpenStax: `ap-sliding-filament`, `kin-planes-motion`, `ap-lymph-flow`. `kin-planes`, `kin-movements` and `ap-directional` also cite OpenStax alongside other sources.
   - Fix: re-verify each fact against StatPearls or Open RN (as PR #106 and #116 did for the area files), swap the citation, then delete the 39 unused `openstax-*` entries.
2. **Physiopedia-dependent items (6 items):** `asmt-t08`, `asmt-c050`, `asmt-c051`, `asmt-c052`, `asmt-q043`, `asmt-q044` (end-feel). Three cite nothing else. Fix: re-source end-feel to StatPearls or a PMC article, drop `physiopedia-end-feel`, and add Physiopedia to the "avoid" list in `docs/sources-and-citations.md`.
3. **Licence for new work.** MIT on a public repo means competitors can resell this guide legally. For a commercial product, pick a licence for content going forward (for example, keep code MIT but put new questions, cards and notes under "all rights reserved" or CC BY-NC), make the product repo private, and accept that versions already published stay MIT. This is the owner's decision.
4. **Trademark.** "MBLEx" belongs to FSMTB. The guide already says it isn't affiliated with or endorsed by FSMTB. Keep that disclaimer on any paid product and don't use FSMTB logos or put "MBLEx" in a product or company name without advice.

## Good practice to keep

- Treat StatPearls (CC BY-NC-ND) and ABMP/AMTA codes (all rights reserved) as references only: our own words, no close paraphrase, no copied tables. The content style rules already require this.
- Never import a question from a prep site or a "recalled" MBLEx item (AGENTS.md hard rule 1). The two prep-site entries in `sources.json` are unused and can go.
- When adding a source, record its licence in the title the way the OpenStax entries do, so the next audit is mechanical.

## Method

1. Classified every `data/sources.json` entry by publisher into the licence classes above.
2. Walked every JSON file under `data/` (excluding the schema) and counted citations per source on non-retired items, and which items rely only on restricted sources.
3. Checked every SVG under `data/diagrams/` for embedded `<image>` files, every plate in `data/atlas/plates.json`, and their `credit` text.
4. Searched area, atlas and rationale text for quoted passages of 40+ characters. All 14 hits were our own scenario dialogue, not source text.
5. Verified licence terms on the publishers' own pages (links above).
