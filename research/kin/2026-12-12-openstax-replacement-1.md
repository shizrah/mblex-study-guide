# OpenStax replacement sources: kinesiology (batch 1)

- Area: kin
- Date: 2026-12-12
- Researcher: claude (Perplexity connector, research agent)
- Status: applied
- Task: `replace-sources`, 18 kin items that cite OpenStax (on hold since 2026-12-10)
- Queries used: `perplexity_search` restricted to `ncbi.nlm.nih.gov` for body planes and movement terms; muscle roles (agonist, antagonist, synergist, fixator); epimysium/perimysium/endomysium; piriformis action; circumduction. One open web search for Gray's Anatomy (1918) on circumduction. Every source below was opened with `perplexity_context` (highlights) or read through a search extract of the page itself. No OpenStax page was opened.

## Summary

Every one of the 18 items can drop OpenStax. StatPearls (NCBI Bookshelf) covers joints, contraction types, muscle layers, the rotator cuff, serratus anterior and piriformis. Movement terms come from the StatPearls X-ray positioning chapter and Open RN Medical Terminology (CC BY 4.0). Which plane each movement happens in comes from a CC BY journal table (PMC9106069). Circumduction comes from Gray's Anatomy (1918, public domain). Two wording points need the writer's judgement. First, the "synergist" definition differs between sources. Second, no permitted source states the plane-and-axis "right angle" sentence in kin-t01 directly. Details are in the Corrections table.

## Sources

| id | Title | Publisher | URL | Tier | Accessed |
|---|---|---|---|---|---|
| statpearls-joints | Anatomy, Joints (StatPearls) | StatPearls / NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK507893/ | professional | 2026-12-12 |
| statpearls-muscle-contraction | Physiology, Muscle Contraction (StatPearls) | StatPearls / NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK537140/ | professional | 2026-12-12 |
| statpearls-skeletal-muscle-anatomy | Anatomy, Skeletal Muscle (StatPearls) | StatPearls / NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK537236/ | professional | 2026-12-12 |
| statpearls-skeletal-muscle-contraction | Physiology, Skeletal Muscle Contraction (StatPearls) | StatPearls / NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK559006/ | professional | 2026-12-12 |
| statpearls-rotator-cuff | Anatomy, Rotator Cuff (StatPearls) | StatPearls / NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK441844/ | professional | 2026-12-12 |
| statpearls-thorax-muscles | Anatomy, Thorax, Muscles (StatPearls) | StatPearls / NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK538321/ | professional | 2026-12-12 |
| statpearls-piriformis | Anatomy, Bony Pelvis and Lower Limb: Piriformis Muscle (StatPearls) | StatPearls / NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK519497/ | professional | 2026-12-12 |
| statpearls-hip | Anatomy, Bony Pelvis and Lower Limb, Hip (StatPearls) | StatPearls / NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK526019/ | professional | 2026-12-12 |
| statpearls-xray-positioning | X-ray Radiographic Patient Positioning (StatPearls) | StatPearls / NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK565865/ | professional | 2026-12-12 |
| openrn-medterm-ch2-whole-body | Medical Terminology, 2nd ed., Ch. 2 Medical Language Related to the Whole Body (Open RN, CC BY 4.0) | Chippewa Valley Technical College via NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK607445/ | textbook | 2026-12-12 |
| openrn-medterm-ch14-muscular | Medical Terminology, 2nd ed., Ch. 14 Muscular System Terminology (Open RN, CC BY 4.0) | Chippewa Valley Technical College via NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK607446/ | textbook | 2026-12-12 |
| ijerph-2022-movement-planes | Kim et al. 2022, The Development of ICT-Based Exercise Rehabilitation Service Contents..., Table 2 "Classification of joint movements by movement plane" (IJERPH, CC BY) | MDPI via PMC | https://pmc.ncbi.nlm.nih.gov/articles/PMC9106069/ | professional | 2026-12-12 |
| willmore-2015-scapular-dyskinesia | Willmore & Smith 2015, Scapular dyskinesia: evolution towards a systems-based approach, Table 2 "The varying roles of muscles" (Shoulder & Elbow) | SAGE via PMC | https://pmc.ncbi.nlm.nih.gov/articles/PMC4935167/ | professional | 2026-12-12 |
| gray-1918-anatomy | Gray, Anatomy of the Human Body, 20th ed. (1918), III. Syndesmology, 4. The Kind of Movement Admitted in Joints (public domain) | Internet Archive scan | https://archive.org/stream/anatomyofhumanbo1918gray/anatomyofhumanbo1918gray_djvu.txt | textbook | 2026-12-12 |
| statpearls-muscle-energy | Osteopathic Manipulative Treatment: Muscle Energy (StatPearls) | StatPearls / NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK559029/ | professional | already cited; not reopened |

New ids to add to `data/sources.json`: `statpearls-skeletal-muscle-anatomy`, `statpearls-piriformis`, `statpearls-xray-positioning`, `openrn-medterm-ch2-whole-body`, `openrn-medterm-ch14-muscular`, `ijerph-2022-movement-planes`, `willmore-2015-scapular-dyskinesia`, `gray-1918-anatomy`. The rest are already registered. Update their `accessed` to 2026-12-12 if you like.

Dropped: none failed. Not used: the 1800s "Provincial Medical & Surgical Journal" scan and a fish-anatomy table, which turned up in the circumduction search. Both were poor fits.

Licence note: Open RN chapters are CC BY 4.0 and do not carry OpenStax's AI restriction. Several Open RN figures and passages are adapted from OpenStax, though, so cite Open RN only for statements Open RN makes in its own text, as done here.

## Findings

- Sagittal plane divides right from left (midsagittal = equal halves, parasagittal = unequal); frontal (coronal) divides anterior from posterior; transverse (axial) divides upper from lower and gives cross-sections. [openrn-medterm-ch2-whole-body]
- Flexion and extension happen in the sagittal plane. Abduction, adduction, lateral flexion, inversion and eversion happen in the frontal plane. Medial and lateral rotation (and spinal rotation) happen in the transverse plane. [ijerph-2022-movement-planes, Table 2]
- Flexion decreases the joint angle and extension increases it. Abduction moves a limb away from the midline and adduction moves it toward the midline. Pronation turns the palm to face posteriorly and supination turns it anteriorly. Inversion moves the sole toward the median plane and eversion moves it away. [statpearls-xray-positioning]
- Dorsiflexion moves the foot up toward the knee and plantar flexion moves it down (pressing a gas pedal). Internal rotation turns toward the centre of the body and external rotation turns away from it. [openrn-medterm-ch14-muscular, Table 14.5]
- Circumduction: the bone circumscribes a cone, with its distal end tracing the base and the apex at the joint. It is best seen at the shoulder and hip. [gray-1918-anatomy]
- Six synovial joint types: hinge, saddle, planar, pivot, condyloid, ball-and-socket. The trapezium–first metacarpal (thumb carpometacarpal) joint is a saddle joint. [statpearls-joints]
- Isometric: tension with no change in length. Concentric: the muscle shortens (standing up from a squat). Eccentric: the muscle lengthens under tension to decelerate or resist gravity (for example downhill walking). [statpearls-muscle-contraction]
- Epimysium surrounds the whole muscle, perimysium each fascicle, endomysium each fibre. Fibres contain myofibrils, which are built of sarcomeres of actin and myosin. [statpearls-skeletal-muscle-anatomy; statpearls-skeletal-muscle-contraction]
- Muscle roles: agonist = prime or assistant mover; antagonist = must relax or work eccentrically; stabilizer (fixator) = steadies a part so the mover has a firm base; synergist = cancels an unwanted movement the mover would otherwise produce. [willmore-2015-scapular-dyskinesia, Table 2] Open RN also says muscles work in antagonistic pairs: as one contracts, the other relaxes. [openrn-medterm-ch14-muscular]
- Rotator cuff: subscapularis, infraspinatus, teres minor, supraspinatus. [statpearls-rotator-cuff]
- Serratus anterior "primarily protracts and rotates the scapula" (the boxer's muscle). [statpearls-thorax-muscles] (StatPearls' shoulder chapter only says it fixes the scapula to the thoracic wall and helps rotate it, so don't cite that chapter for protraction.)
- Piriformis is a short external rotator. It laterally rotates the extended thigh and helps abduct the flexed thigh. [statpearls-piriformis] Both divisions of the sciatic nerve usually pass beneath it, and in some people part of the nerve passes through or over it. [statpearls-hip]

## Proposed items

None. This is a source-replacement task.

## Corrections to existing items

For every row, **drop all OpenStax sources** (`openstax-ap2e-*`, `openstax-ap-10-4`) and add the listed ones. "As worded" means no text change is needed.

| Item id | Problem | Suggested fix | Source |
|---|---|---|---|
| kin-t01 | Cites OpenStax 1.6, 9.5 | Keep bullets 1 to 3 as worded. Bullet 4 ("turns around an axis at a right angle to that plane") is not stated directly by any permitted source checked. Either drop it or keep it and mark the topic for a later source check | openrn-medterm-ch2-whole-body (planes); ijerph-2022-movement-planes (which movements go in which plane) |
| kin-t02 | Cites OpenStax 9.5 | As worded | statpearls-xray-positioning (flexion/extension, ab/adduction, pronation/supination, inversion/eversion); openrn-medterm-ch14-muscular (dorsiflexion, plantar flexion, medial/lateral rotation); gray-1918-anatomy (circumduction); ijerph-2022-movement-planes (lateral flexion) |
| kin-t05 | Cites OpenStax 11.1 for roles | Small rewording advised: "Synergist: assists the agonist, often by cancelling an unwanted movement." Keep statpearls-muscle-energy for spindles, GTOs and inhibition | willmore-2015-scapular-dyskinesia; statpearls-muscle-energy (keep) |
| kin-f01 | Cites OpenStax 10.2 | As worded | statpearls-skeletal-muscle-anatomy; statpearls-skeletal-muscle-contraction |
| kin-f02 | Cites OpenStax 10.4 | As worded | statpearls-muscle-contraction |
| kin-f03 | Cites OpenStax 11.1 | As worded | willmore-2015-scapular-dyskinesia (lists "stabilizer"; add the note "fixator = stabilizer") |
| kin-f07 | Cites OpenStax 9.4 | As worded | statpearls-joints |
| kin-f08 | Cites OpenStax 11.5 | As worded | statpearls-rotator-cuff |
| kin-c001 | Cites OpenStax 11.5 | As worded | statpearls-rotator-cuff |
| kin-c006 | Cites OpenStax 10.4 | As worded | statpearls-muscle-contraction |
| kin-c011 | Cites OpenStax 11.5 Table 11.8 | As worded | statpearls-thorax-muscles |
| kin-c012 | Cites OpenStax 9.4 | As worded | statpearls-joints (trapezium–1st metacarpal saddle joint) |
| kin-q001 | Cites OpenStax 11.6 for piriformis action | As worded; keep statpearls-sciatic-nerve | statpearls-piriformis; statpearls-hip (nerve passes beneath or through) |
| kin-q002 | Cites OpenStax 10.4 | As worded. The source gives "standing up from a squat" as concentric and resisting gravity as eccentric. Lowering is the reverse, so it is eccentric | statpearls-muscle-contraction |
| kin-q007 | Cites OpenStax 1.6, 9.5 | As worded (image question) | openrn-medterm-ch2-whole-body; ijerph-2022-movement-planes |
| kin-q008 | Cites OpenStax 9.5 | As worded (image question) | openrn-medterm-ch14-muscular |
| kin-q009 | Cites OpenStax 9.5 | As worded | statpearls-xray-positioning |
| kin-q010 | Cites OpenStax 9.5 | As worded | statpearls-xray-positioning (pronation brings the palm to face posteriorly) |

No item is left without a permitted source. Only kin-t01's last bullet needs a decision.

## Cross-check

`perplexity_ask` answered kin-q001, q002, q009, q010, a text version of q007 (transverse plane), and a plantar-flexion version of q008 cold, with shuffled options. All six matched the keyed answers. q007 and q008 are image questions, so only their text versions were checked.

## Follow-ups

- If OpenStax stays on hold, later kin batches (if the queue finds more) can reuse the same ids.
