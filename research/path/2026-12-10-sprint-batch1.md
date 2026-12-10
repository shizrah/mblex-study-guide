# Pathology sprint, batch 1 (sources for new items)

- Area: path
- Date: 2026-12-10
- Researcher: perplexity (via the Perplexity connector in Claude: domain-restricted `perplexity_search`, then `perplexity_context` highlights on the cited pages), verified and written by claude
- Status: applied (path-t02 to t09, path-c013 to c080, path-q010 to q043)

## Method

One domain-restricted search per condition (ncbi.nlm.nih.gov for StatPearls; abmp.com and amtamassage.org for massage-specific accommodations). Each item's claim was checked against the returned page text, not an AI summary. NCBI pages could not be fetched directly from the build container (reCAPTCHA), so they were read through `perplexity_context`.

## Sources added

StatPearls: varicose veins, multiple sclerosis, Parkinson disease, Bell palsy, fibromyalgia, tinea corporis, scabies, HSV-1, cellulitis, psoriasis, herpes zoster, asthma, COPD, hypoglycemia, lymphedema, plantar fasciitis, bursitis, lateral epicondylitis, thoracic outlet syndrome, sciatica, ischemic stroke, edema.
Peer-reviewed: Singapore Med J, bilateral lower limb oedema (pitting vs nonpitting; referral).
ABMP: oncology massage (2013), diabetes (two 2023 articles), safety first (2013), blood pressure (2015), osteoporosis (2024), lymphatic function (2016), MS (2022), spasticity (2024).
AMTA: clients with cancer, wellness (NCCIH cancer precautions), skin conditions (2022), MS (2018).

## Not used

| Proposed | Why |
|---|---|
| StatPearls Osteoporosis (NBK441901) | Marked archived, "historical reference only"; ABMP 2024 covers the massage points |
| d10-web-app.abmp.com pocket pathology | Non-canonical ABMP hostname |
| AMTA-NY chapter CE handouts (Werner) | Course handouts; AMTA and ABMP articles cover the same points |

## Open follow-ups

- Respiratory accommodations (positioning for asthma or COPD, scented products) are not yet sourced, so no items claim them.
- A massage pathology textbook (e.g. Werner) would strengthen the contraindication items now cited to ABMP and AMTA articles.
- Items are `draft`; Perplexity cold-answer review pending (reviewer agent).
