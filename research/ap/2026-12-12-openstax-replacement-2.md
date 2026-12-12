# OpenStax replacement sources: anatomy and physiology (batches 2 and 3 of 3)

- Area: ap
- Date: 2026-12-12
- Researcher: claude (Perplexity connector, coverage sprint)
- Status: applied
- Task: `replace-sources` for the remaining 72 ap items that cited OpenStax (ap-q001 to q003, q005, q007 to q035; ap-c032 to c070). Batch 1 (`-1`) was applied in the same PR.
- Queries used: `perplexity_context` highlights on StatPearls Physiology, Integument (NBK554386), Anatomy, Bones (NBK537199) and Open RN Medical Terminology ch. 16 (NBK607437); `perplexity_search` restricted to `ncbi.nlm.nih.gov` for endocrine vs nervous signalling speed, the skeletal muscle pump, blood formed elements, arrector pili and nociceptors. No OpenStax page was opened.

## Summary

All 72 items now cite permitted sources only (StatPearls, Open RN CC BY chapters, NCBI Bookshelf textbooks, PMC). No ap item cites OpenStax any more. Eleven flashcards were reworded where the replacement source says something narrower than the card did. Every item was then answered cold or fact-checked by Perplexity (see research/reviews/2026-12-12-ap-coverage.md).

## Sources

| id | Title | Publisher | URL | Tier | Accessed |
|---|---|---|---|---|---|
| diego-field-moderate-pressure | Moderate pressure massage elicits a parasympathetic nervous system response (PubMed abstract) | Diego and Field, via PubMed | https://pubmed.ncbi.nlm.nih.gov/19283590/ | professional | 2026-12-10 |
| nap-cam-appendix-a | Complementary and Alternative Medicine in the United States, Appendix A: CAM Therapies, Practices, and Systems (IOM 2005) | National Academies Press via NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK83796/ | official | 2026-12-10 |
| ncbi-skeletal-muscle-circulation-ch3 | Skeletal Muscle Circulation, Ch. 3 Regulation of Vascular Tone in Skeletal Muscle (3.11 The muscle pump) | Morgan & Claypool Life Sciences via NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK57142/ | textbook | 2026-12-12 |
| openrn-medterm-ch10-blood | Medical Terminology, 2nd ed., Ch. 10 Blood Terminology (Open RN, CC BY 4.0) | Chippewa Valley Technical College via NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK607436/ | textbook | 2026-12-12 |
| openrn-medterm-ch14-muscular | Medical Terminology, 2nd ed., Ch. 14 Muscular System Terminology (Open RN, CC BY 4.0) | Chippewa Valley Technical College via NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK607446/ | textbook | 2026-12-12 |
| openrn-medterm-ch16-nervous | Medical Terminology, 2nd ed., Ch. 16 Nervous System Terminology (Open RN, CC BY 4.0) | Chippewa Valley Technical College via NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK607437/ | textbook | 2026-12-12 |
| openrn-medterm-ch17-endocrine | Medical Terminology, 2nd ed., Ch. 17 Endocrine System Terminology (Open RN, CC BY 4.0) | Chippewa Valley Technical College via NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK607443/ | textbook | 2026-12-12 |
| openrn-medterm-ch2-whole-body | Medical Terminology, 2nd ed., Ch. 2 Medical Language Related to the Whole Body (Open RN, CC BY 4.0) | Chippewa Valley Technical College via NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK607445/ | textbook | 2026-12-12 |
| openrn-medterm-ch4-respiratory | Medical Terminology, 2nd ed., Ch. 4 Respiratory System Terminology (Open RN, CC BY 4.0) | Chippewa Valley Technical College via NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK607438/ | textbook | 2026-12-12 |
| pmc-1998-endocrine-overview | The Endocrine System: An Overview (Hiller-Sturmhöfel and Bartke, Alcohol Health & Research World 1998;22(3):153) | PubMed Central | https://pmc.ncbi.nlm.nih.gov/articles/PMC6761896/ | professional | 2026-12-12 |
| statpearls-alternative-medicine | Alternative Medicine (StatPearls): acupuncture, Ayurveda doshas | StatPearls / NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK538520/ | professional | 2026-12-10 |
| statpearls-ans | Anatomy, Autonomic Nervous System (StatPearls) | StatPearls / NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK539845/ | professional | 2026-12-10 |
| statpearls-appendicular-skeleton | Anatomy, Appendicular Skeleton (StatPearls) | StatPearls / NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK535397/ | professional | 2026-12-12 |
| statpearls-bones | Anatomy, Bones (StatPearls) | StatPearls / NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK537199/ | professional | 2026-12-12 |
| statpearls-cardiac-muscle-physiology | Physiology, Cardiac Muscle (StatPearls) | StatPearls / NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK572070/ | professional | 2026-12-12 |
| statpearls-cartilage | Anatomy, Cartilage (StatPearls) | StatPearls / NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK532964/ | professional | 2026-12-12 |
| statpearls-deep-tendon-reflexes | Physiology, Deep Tendon Reflexes (StatPearls) | StatPearls Publishing (NCBI Bookshelf) | https://www.ncbi.nlm.nih.gov/books/NBK562238/ | textbook | 2026-12-10 |
| statpearls-epidermis | Anatomy, Skin (Integument), Epidermis (StatPearls) | StatPearls / NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK470464/ | professional | 2026-12-12 |
| statpearls-epithelial-cell | Histology, Epithelial Cell (StatPearls) | StatPearls / NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK559063/ | professional | 2026-12-12 |
| statpearls-hair-follicle | Anatomy, Hair Follicle (StatPearls) | StatPearls / NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK470321/ | professional | 2026-12-12 |
| statpearls-heart-anatomy | Anatomy, Thorax, Heart (StatPearls) | StatPearls / NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK470256/ | professional | 2026-12-10 |
| statpearls-heart-muscles | Anatomy, Thorax, Heart Muscles (StatPearls) | StatPearls / NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK545195/ | professional | 2026-12-12 |
| statpearls-homeostasis | Physiology, Homeostasis (StatPearls) | StatPearls / NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK559138/ | professional | 2026-12-12 |
| statpearls-integument-physiology | Physiology, Integument (StatPearls) | StatPearls / NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK554386/ | professional | 2026-12-12 |
| statpearls-kidneys | Anatomy, Abdomen and Pelvis: Kidneys (StatPearls) | StatPearls / NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK482385/ | professional | 2026-12-11 |
| statpearls-lymphatic-system | Anatomy, Lymphatic System (StatPearls) | StatPearls / NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK513247/ | professional | 2026-12-10 |
| statpearls-muscle-contraction | Physiology, Muscle Contraction (StatPearls) | StatPearls / NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK537140/ | professional | 2026-12-10 |
| statpearls-muscle-energy | Physiology, Muscle Energy (StatPearls): muscle spindles, Golgi tendon organs, reciprocal inhibition | StatPearls / NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK559029/ | professional | 2026-12-10 |
| statpearls-sciatic-nerve | Anatomy, Sciatic Nerve (StatPearls) | StatPearls / NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK482431/ | professional | 2026-12-10 |
| statpearls-skeletal-muscle-anatomy | Anatomy, Skeletal Muscle (StatPearls) | StatPearls / NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK537236/ | professional | 2026-12-12 |
| statpearls-skeletal-muscle-contraction | Physiology, Skeletal Muscle Contraction (StatPearls) | StatPearls / NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK559006/ | professional | 2026-12-10 |
| statpearls-skin | Anatomy, Skin (Integument) (StatPearls) | StatPearls / NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK441980/ | professional | 2026-12-12 |
| statpearls-thorax-muscles | Anatomy, Thorax, Muscles (StatPearls) | StatPearls / NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK538321/ | professional | 2026-12-10 |
| statpearls-venous-insufficiency | Venous Insufficiency (StatPearls) | StatPearls / NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK430975/ | professional | 2026-12-12 |
| statpearls-xray-positioning | X-ray Radiographic Patient Positioning (StatPearls) | StatPearls / NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK565865/ | professional | 2026-12-12 |

## Findings

- Skin: epidermis has no blood supply; hypodermis is areolar and adipose tissue that cushions and insulates; eccrine glands regulate temperature; sebum forms a protective film and prevents fluid loss; Meissner corpuscles detect movement across the skin, Pacinian high-frequency vibration; UV light converts 7-dehydrocholesterol to vitamin D3. [statpearls-integument-physiology]
- Arrector pili are smooth muscle; sympathetic stimulation contracts them in the cold (goosebumps). [statpearls-hair-follicle] Skin has nociceptors for potentially damaging stimuli. [statpearls-epidermis]
- Bones: functions; osteoblasts build, osteoclasts resorb; periosteum covers all bones and supplies nerves and blood; diaphysis holds the medulla with yellow marrow, epiphysis red marrow; carpals as short bones. [statpearls-bones]
- Nervous system: CNS = brain and spinal cord; PNS = cranial and spinal nerves; dendrites receive, axon projects to targets; myelin from neuroglia; 12 cranial nerve pairs; meninges dura, arachnoid, pia; hypothalamus coordinates the ANS and pituitary; C5 to T1 form the brachial plexus. [openrn-medterm-ch16-nervous]
- Hormones travel in the blood, so endocrine signalling is slower and longer lasting than nerve signalling. [pmc-1998-endocrine-overview]
- Rhythmic muscle contraction compresses veins and, with valves, pushes blood toward the heart (muscle pump). [ncbi-skeletal-muscle-circulation-ch3] [statpearls-venous-insufficiency]
- Blood = plasma plus formed elements (erythrocytes, leukocytes, thrombocytes), made mainly in red marrow. [openrn-medterm-ch10-blood]

## Proposed items

None. This is a source-replacement task.

## Corrections to existing items

OpenStax sources dropped from every row; the listed sources are what each item now cites.

| Item id | Change | Sources now |
|---|---|---|
| ap-q001 | As worded | statpearls-lymphatic-system |
| ap-q002 | As worded | diego-field-moderate-pressure; statpearls-ans; openrn-medterm-ch16-nervous |
| ap-q003 | As worded | openrn-medterm-ch2-whole-body |
| ap-q005 | As worded | statpearls-integument-physiology |
| ap-q006 | As worded | nap-cam-appendix-a; statpearls-alternative-medicine |
| ap-q007 | As worded | openrn-medterm-ch2-whole-body; statpearls-xray-positioning |
| ap-q008 | As worded | openrn-medterm-ch2-whole-body; statpearls-xray-positioning |
| ap-q009 | As worded | statpearls-kidneys |
| ap-q010 | As worded | openrn-medterm-ch2-whole-body |
| ap-q011 | As worded | pmc-1998-endocrine-overview |
| ap-q012 | As worded | openrn-medterm-ch2-whole-body |
| ap-q013 | As worded | statpearls-homeostasis |
| ap-q014 | As worded | statpearls-epithelial-cell |
| ap-q015 | As worded | statpearls-cartilage |
| ap-q016 | As worded | statpearls-integument-physiology |
| ap-q017 | As worded | statpearls-integument-physiology |
| ap-q018 | As worded | statpearls-hair-follicle |
| ap-q019 | As worded | statpearls-bones; openrn-medterm-ch10-blood |
| ap-q020 | As worded | statpearls-bones; statpearls-appendicular-skeleton |
| ap-q021 | As worded | statpearls-bones |
| ap-q022 | As worded | openrn-medterm-ch14-muscular; statpearls-cardiac-muscle-physiology |
| ap-q023 | As worded | openrn-medterm-ch14-muscular |
| ap-q024 | As worded | statpearls-skeletal-muscle-anatomy |
| ap-q025 | As worded | statpearls-skeletal-muscle-contraction |
| ap-q026 | As worded | openrn-medterm-ch16-nervous |
| ap-q027 | As worded | openrn-medterm-ch16-nervous |
| ap-q028 | As worded | statpearls-sciatic-nerve |
| ap-q029 | As worded | statpearls-deep-tendon-reflexes |
| ap-q030 | As worded | statpearls-heart-anatomy |
| ap-q031 | As worded | statpearls-heart-anatomy |
| ap-q032 | As worded | ncbi-skeletal-muscle-circulation-ch3; statpearls-venous-insufficiency |
| ap-q033 | As worded | openrn-medterm-ch4-respiratory |
| ap-q034 | As worded | openrn-medterm-ch17-endocrine |
| ap-q035 | As worded | openrn-medterm-ch16-nervous |
| ap-c032 | As worded | statpearls-integument-physiology |
| ap-c033 | As worded | statpearls-integument-physiology |
| ap-c034 | Back now says sebum "prevents fluid loss" (the source) instead of "waterproofs" | statpearls-integument-physiology |
| ap-c035 | As worded | statpearls-hair-follicle |
| ap-c036 | Back adds "movement across the skin" (the source wording) | statpearls-integument-physiology |
| ap-c037 | As worded | statpearls-integument-physiology |
| ap-c038 | As worded | statpearls-integument-physiology |
| ap-c039 | Dropped "fat storage" (not in the source) | statpearls-bones |
| ap-c040 | Yellow marrow described by location (diaphysis), as the source does | statpearls-bones; openrn-medterm-ch10-blood |
| ap-c041 | As worded | ncbi-skeletal-muscle-circulation-ch3; statpearls-venous-insufficiency |
| ap-c042 | Front changed from "only short bones" to "main groups" | statpearls-bones; statpearls-appendicular-skeleton |
| ap-c043 | As worded | statpearls-appendicular-skeleton |
| ap-c044 | As worded | statpearls-bones |
| ap-c045 | Cortex adds "other steroid hormones" | openrn-medterm-ch17-endocrine |
| ap-c046 | Dropped "tendons and ligaments attach to it"; now "carries the bone's blood and nerve supply" | statpearls-bones |
| ap-c047 | As worded | statpearls-bones |
| ap-c048 | As worded | openrn-medterm-ch4-respiratory; statpearls-thorax-muscles |
| ap-c049 | As worded | openrn-medterm-ch14-muscular |
| ap-c050 | As worded | openrn-medterm-ch14-muscular; statpearls-muscle-contraction |
| ap-c051 | As worded | statpearls-cardiac-muscle-physiology |
| ap-c052 | As worded | openrn-medterm-ch14-muscular |
| ap-c053 | As worded | statpearls-cardiac-muscle-physiology; statpearls-heart-anatomy |
| ap-c054 | As worded | statpearls-skeletal-muscle-anatomy |
| ap-c055 | As worded | statpearls-skeletal-muscle-contraction |
| ap-c056 | PNS = cranial and spinal nerves outside the CNS | openrn-medterm-ch16-nervous |
| ap-c057 | As worded | openrn-medterm-ch16-nervous; statpearls-ans |
| ap-c058 | Dropped "single" axon | openrn-medterm-ch16-nervous |
| ap-c059 | As worded | openrn-medterm-ch16-nervous |
| ap-c060 | As worded | openrn-medterm-ch16-nervous; statpearls-skin |
| ap-c061 | As worded | openrn-medterm-ch16-nervous |
| ap-c062 | As worded | openrn-medterm-ch16-nervous |
| ap-c063 | As worded | openrn-medterm-ch16-nervous |
| ap-c064 | As worded | statpearls-sciatic-nerve |
| ap-c065 | GTO senses tension, not "tendon stretch" | statpearls-deep-tendon-reflexes; statpearls-muscle-energy |
| ap-c066 | Nociceptor = receptor for potentially damaging stimuli | statpearls-epidermis |
| ap-c067 | As worded | statpearls-heart-anatomy |
| ap-c068 | As worded | statpearls-heart-anatomy |
| ap-c069 | As worded | statpearls-heart-muscles |
| ap-c070 | As worded | openrn-medterm-ch10-blood |
