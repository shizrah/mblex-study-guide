# Expansion plan: diagrams, flashcards, study notes and quiz bank

Status: **complete** (Dec 12, 2026). Targets agreed 2026-12-10 (300 questions, 450 flashcards, 36 diagrams) were all met in the Dec 10 to 12 sprints; the tables below are the original plan, kept for the reasoning behind the per-area numbers. `python3 scripts/validate.py` prints current counts. Targets are scaled by the FSMTB 2023 outline weights (see `data/areas.json`).

## Targets per area

The quiz target is three full, non-overlapping 100-question practice tests (300 questions), weighted like the exam. Flashcard targets lean heavier in Kinesiology, A&P and Pathology because those areas are memorisation-heavy (muscles, structures, conditions), even though their exam weight is lower.

| Area | Weight | Questions now → target | Flashcards now → target | Study-note topics | Diagrams |
|---|---|---|---|---|---|
| Assessment (`asmt`) | 17% | 6 → 51 | 10 → 55 | 8 | 5 |
| Ethics (`eth`) | 16% | 6 → 48 | 10 → 50 | 8 | 4 |
| Benefits & effects (`ben`) | 15% | 6 → 45 | 12 → 55 | 7 | 5 |
| Professional practice (`prac`) | 15% | 6 → 45 | 11 → 50 | 7 | 4 |
| Pathology (`path`) | 14% | 6 → 42 | 12 → 80 | 9 | 5 |
| Kinesiology (`kin`) | 12% | 6 → 36 | 12 → 90 | 8 | 7 |
| Anatomy & physiology (`ap`) | 11% | 6 → 33 | 11 → 70 | 9 | 6 |
| **Total** | 100% | **42 → 300** | **78 → 450** | **56** | **36** |

Questions favour scenario items ("A client reports… what should the therapist do first?") for the 63% of the exam that is assessment, ethics, benefits and practice. Recall items dominate in A&P, kinesiology and pathology.

## Diagram list

All schematic diagrams are original SVGs drawn for this project. Where an accurate anatomical rendering is needed (muscle maps, skeleton), use a public-domain or CC0/CC BY image from Wikimedia Commons, with the file page, author and licence recorded in `data/sources.json`. Every diagram gets a label-quiz mode (labels hidden, tap a marker to reveal).

### Assessment (5)
1. SOAP note anatomy: what goes in S, O, A, P (with examples)
2. Posture plumb line, lateral view: ear, shoulder, hip, knee, ankle landmarks
3. Common postural deviations: kyphosis, lordosis, scoliosis, anterior pelvic tilt
4. Range-of-motion testing: active vs passive vs resisted, and what each tests
5. Positioning and bolstering: supine, prone, side-lying, semi-reclined (pregnancy)

### Ethics (4)
1. Boundary types: physical, emotional, sexual, financial, informational
2. Power differential and transference / countertransference
3. Scope-of-practice decision flow: in scope, refer, or stop
4. Informed consent cycle: explain, ask, document, recheck

### Benefits & effects (5)
1. Swedish strokes: effleurage, petrissage, friction, tapotement, vibration (direction and hand position)
2. Autonomic nervous system: sympathetic vs parasympathetic effects
3. Lymphatic drainage map: superficial pathways toward the terminus
4. Hot vs cold: physiological effects and when to use each
5. Modality family tree: Swedish, deep tissue, myofascial, trigger point, sports, reflexology, lymphatic drainage

### Professional practice (4)
1. Body mechanics: bow (archer) and horse stances, table height
2. Infection control ladder: clean, sanitise, disinfect, sterilise
3. Hand hygiene steps (CDC)
4. Business structures and contractor vs employee (IRS factors)

### Pathology (5)
1. Endangerment sites, anterior and posterior body maps
2. Contraindication triage: absolute / general vs local / caution with modification
3. DVT warning signs in the lower leg
4. Inflammation and tissue healing timeline
5. Pitting edema grades and swelling assessment

### Kinesiology (7)
1. Planes of motion and axes, with the movements in each
2. Movement terms: flexion, extension, abduction, adduction, rotation, circumduction, and special movements (ankle, forearm, scapula)
3. Synovial joint types: ball-and-socket, hinge, pivot, saddle, condyloid, plane
4. Muscle structure from epimysium to sarcomere
5. Rotator cuff (SITS) and shoulder girdle
6. Major superficial muscles, anterior and posterior (licensed image or original)
7. Contraction types and muscle roles (agonist, antagonist, synergist, fixator)

### Anatomy & physiology (6)
1. Anatomical position, directional terms and body regions
2. Body planes and cavities
3. Skeleton: axial vs appendicular, major bones (licensed image or original)
4. Skin layers and receptors
5. Neuron and reflex arc
6. Heart and circulation path

## App changes

1. **Study notes tab** per area: short topic sections with an embedded diagram each, replacing the single facts list (facts stay, grouped under topics).
2. **Diagram viewer** with a label-quiz mode.
3. **Image questions**: questions and flashcards may reference a diagram (`"diagram": "kin-planes"`), e.g. "Which plane is shown?".
4. **Weighted 100-question practice test** drawn by exam weight, plus the existing all-questions mode once the bank is large.
5. **Review my misses** mode and per-card "still learning" queue.

Data shape: a new optional `topics` array in each area file (`id`, `title`, `body`, `diagram`, `sources`, `status`) and an optional `diagram` field on flashcards and questions. Diagrams live in `data/diagrams/` (original SVG, registered in `data/diagrams.json`) and licensed images in `data/images/`; the build inlines them.

## Batches

Each batch is one PR, validated and built, for review before merge. Since 2026-12-10 the live site deploys itself after CI passes on main (`docs/site-deploy.md`).

1. **App + first diagrams**: topics/diagram support, schema and validator, label-quiz, weighted test, review-misses; diagrams for planes, movement terms, directional terms, endangerment sites, SOAP, Swedish strokes, body mechanics.
2. **Assessment + Ethics** to targets (heaviest weights first), with their diagrams.
3. **Benefits + Professional practice** to targets.
4. **Pathology** to target.
5. **Kinesiology + A&P** to targets, including licensed muscle and skeleton images.

Every new item is cited from `data/sources.json` (verified URL and access date) or left `needs-source`. Items are original practice content, not FSMTB material.
