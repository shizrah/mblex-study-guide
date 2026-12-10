# Changelog

All notable changes to this project are recorded here. Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Changed
- OpenStax put on hold for agents (its pages now show CC BY-NC-SA and restrict AI use): no new reading or images until the licence is clarified; runbooks and `docs/sources-and-citations.md` point to StatPearls, NIH/CDC, Gray's Anatomy (PD) and Wikimedia PD/CC BY instead.

### Added
- Anatomy & physiology (`ap`) at target: 35 questions (+27), 70 flashcards (+59), 9 study-note topics (+8) covering planes and cavities, tissues and homeostasis, skin, bones, muscle tissue, nervous system, heart, blood and lymph, breathing, digestion, hormones and kidneys. 29 new OpenStax Anatomy and Physiology 2e sources, each claim checked against the section text.
- Benefits & effects (`ben`) at target: 45 questions (+37), 55 flashcards (+43), 8 study-note topics (+7). Covers mechanical vs reflexive effects, stress response and research evidence, hot and cold, session flow and stroke variations, clinical and stretching techniques (MFR, MLD, PNF, MET, counterstrain), Eastern and energy approaches, and adapting for athletes, older adults and cancer. The last 3 unsourced `ben` items are now cited. 23 new sources.
- Pathology sprint, batch 1: 8 study-note topics (contraindications and medications, circulatory, musculoskeletal, nervous system, skin and contagious illness, respiratory and endocrine, cancer and lymphedema, inflammation and healing), 68 flashcards and 34 questions, bringing `path` to 9 topics, 80 cards and 43 questions. 36 new sources (StatPearls, ABMP, AMTA, Singapore Med J). Research note: `research/path/2026-12-10-sprint-batch1.md`.
- Realism pass, part 1: body planes now use the OpenStax planes-of-the-body figure (CC BY 4.0) with our labels; spinal curves use Gray's Anatomy fig. 111 (public domain, mirrored, labels removed) beside shaded vertebral columns with discs and spinous processes; a new shaded, draped anatomical figure replaces the flat silhouette in directional terms and endangerment sites (site markers re-placed on the new anatomy). All four are marked `"style": "realistic"`. Art lives in `data/images/`. 2 new sources (Commons file pages).
- `pauseAreas` in `docs/agents/focus.json`: agent queues skip those areas. Researcher, writer and builder run again during the sprint, outside the five sprint areas. Areas already at target get "depth" research topics, ranked after below-target areas.
- Anatomy atlas, batch 1 (skeleton): all 206 bones in 63 entries (`data/atlas/bones.json`) grouped into 10 groups (axial 80, appendicular 126), with bone type, location and palpable landmarks, cited to OpenStax A&P 2e. Six realistic plates (full skeleton front and back, skull side and front, hand and wrist, foot) from public-domain and CC BY-SA Wikimedia art with labels removed (`data/images/wikimedia/`, `data/atlas/plates.json`). Explore, search and filter (by group, division or bone type), plus Name it, Find it, Drag labels and Flashcards modes with progress saved in the browser (`assets/js/atlas.js`, `assets/css/atlas.css`). `scripts/atlas_check.py` (run by `validate.py`) checks the 206/80/126 totals, ids, groups, sources, images and marker positions; the smoke test clicks every plate and mode. 15 new sources.
- Sprint note in `docs/agents/schedule.md`: researcher, writer and builder paused Dec 10 to 20 while area threads finish content; resume set for Dec 21.
- Professional practice sprint, batch 1: 6 study-note topics (hygiene and standard precautions, draping, therapist self-care, client safety and emergencies, business structures and taxes, planning, marketing, hiring and policies), 20 flashcards and 20 scenario questions; 19 new sources (CDC, IRS, SBA, EEOC, FTC, MedlinePlus, AMTA, ABMP).
- Batched daily agent runs: researcher 2 to 3 topics, writer every waiting note, reviewer 40 items, illustrator 2 diagrams; writer and reviewer exit at once when idle; builder pauses itself when its backlog is empty. New digest agent sends one daily summary (`docs/agents/digest.md`); per-run notifications are off. `docs/agents/focus.json` lets the owner's weak areas jump the queues.
- Run budget: at most 6 agent runs a day (researcher twice daily, writer and illustrator daily, reviewer and builder on alternate days, freshness monthly); an agent with an unfinished PR finishes it instead of starting new work. Pause/resume procedure in `docs/agents/schedule.md`.
- Illustrator queue skips diagram ids reserved by another thread (`reserved` in `docs/agents/visual-backlog.json`); runbook notes the stepped-animation classes to keep.
- Researcher, writer, reviewer, illustrator and builder agents now run every 12 hours, staggered two hours apart; freshness stays monthly. The dashboard understands several runs a day (`hoursUTC`).
- Interactive batch: 5 animated, step-by-step diagrams (sliding filament contraction, movement in the three planes, tissue healing phases, lymph flow, stretch reflex arc) with Back / Play / Next and captions; motion respects reduced-motion settings. Drag-and-drop labelling on every diagram (drag a name onto its marker, or tap a name and then a marker) alongside tap-to-reveal. New Match tab: pair 6 flashcard prompts with their answers, with best time per area. Licensed images can live in `data/images/` and are inlined by the build; `validate.py` checks image paths and animation steps. 2 new sources (OpenStax 10.3, StatPearls deep tendon reflexes).
- Researcher, writer and illustrator agents now run three times a week; the agent dashboard understands multi-day schedules (`weekdaysUTC`).
- Realism: the illustrator agent now upgrades every existing diagram to a realistic style (licensed OpenStax, Gray's Anatomy or Servier art with our own labels, or detailed shaded SVG) before drawing new ones; diagrams marked `"style": "realistic"` are skipped by `make_diagrams.py`. The builder agent's runbook and backlog now favour realistic interactions (body map, zoom and pan, tap-a-structure quiz).
- Live agent dashboard (`dashboard/`, `docs/agent-dashboard.md`, `scripts/build_dashboard.py`): animated view of each agent's pull requests, checks and deploys polled from the GitHub API, a timeline, an activity feed and progress toward the content targets. Agents are defined in `dashboard/agents.json`.
- Agent team (`docs/agents/`): writer, reviewer, illustrator, builder and freshness runbooks alongside the researcher, with shared rules (no collisions, verified sources only, merge after checks pass), a visual backlog of 16 diagrams (11 animated) and an app backlog of 12 interactive features. `scripts/agent_queue.py` picks each agent's next job; `scripts/smoke_test.mjs` checks the built page in headless Chromium.
- Ethics (`eth`) at target: 48 questions (+42), 50 flashcards (+40), 9 study-note topics (+8) and 4 new diagrams (professional boundaries, transference and countertransference, scope-of-practice decision flow, confidentiality). Covers boundaries, dual relationships, power differential, consent and draping, confidentiality and HIPAA, scope, reporting and business ethics. 2 new sources (HHS HIPAA covered entities, StatPearls medical ethics).
- Assessment (`asmt`) at target: 51 questions (+43), 55 flashcards (+45), 9 study-note topics (+8) and 5 new diagrams (session flow, plumb line, spinal curves, gait cycle, active/passive/resisted ROM). Covers session organization, informed consent, intake and pain scales, SOAP goals, posture, spinal curves, gait, palpation, ROM and end feel, and clinical reasoning. 5 new sources (StatPearls vertebral column, kyphosis and pain assessment; Open RN musculoskeletal assessment; Physiopedia end feel).
- Research agent now merges its own research PRs once the `validate` check passes, only when every change is under `research/`.
- Research agent: `docs/research-agent.md` (the procedure a scheduled or on-demand Claude run follows), `scripts/research_queue.py` (ranks gaps: needs-source items, exam-facts recheck, stale sources, under-target topics) and `research/targets.json` (targets and topic list). The agent only writes research notes and opens PRs; it never edits `data/` or merges.
- Expansion plan (`docs/expansion-plan.md`): targets of 300 questions, 450 flashcards and 36 diagrams, scaled by exam weight, delivered in five batches.
- Study notes tab: per-area topics (`topics` in area files) with an embedded diagram each; key facts now sit under the notes.
- Diagrams tab with a label quiz (labels hidden, tap a marker to reveal; show/hide all). Seven original SVG diagrams: directional terms, body planes, movement terms, endangerment sites, SOAP notes, Swedish strokes, body mechanics (`data/diagrams/`, `data/diagrams.json`, `scripts/make_diagrams.py`).
- Image questions: cards and questions can show a diagram, and `highlight` marks one label for "which structure is marked?" items. 15 new cited questions (`ap-q007`–`q008`, `asmt-q007`–`q008`, `ben-q007`–`q008`, `kin-q007`–`q010`, `path-q007`–`q009`, `prac-q007`–`q008`) and 7 topics.
- Weighted full exam: the timed test now draws questions by FSMTB area weight (up to 100), with "every question" still available.
- Review my misses: wrong answers are saved per question and can be reviewed per area or across all areas; a "Still learning" flashcard filter.
- Source `openstax-ap2e-9-5` (OpenStax Types of Body Movements).
- `validate.py` checks topics, the diagram registry, SVG well-formedness, labels, and every `diagram`/`highlight` reference.

### Changed
- Flashcard progress is now stored by card id (old position-based progress is migrated once).
- Sourced all 25 Professional practice (`prac`) items: 16 new sources (CDC, IRS, SBA, AMTA, ABMP, Open RN, NCBI Bookshelf). Draping question now keys "genitals"; table height follows AMTA; disinfection wording follows CDC. Research note: `research/prac/2026-12-10-source-check.md`.
- Sourced all 26 Pathology (`path`) items: 21 new sources (MedlinePlus, NHLBI, NIAMS, NIDDK, StatPearls, AMTA, ABMP, peer-reviewed reviews). Endangerment sites now framed as "broad, light pressure" rather than no-go; pregnancy positioning uses the 20-week threshold; corticosteroid card no longer claims fragile bones. Research note: `research/path/2026-12-10-source-check.md`.
- Sourced all 26 Kinesiology (`kin`) items: 16 new sources (OpenStax Anatomy and Physiology, StatPearls, ABMP). Supraspinatus card now notes the first ~15 degrees; passive vs resisted ROM wording follows ABMP. Research note: `research/kin/2026-12-10-source-check.md`.
- Sourced all 25 Anatomy & physiology (`ap`) items: 19 new sources (OpenStax, StatPearls, InformedHealth, peer-reviewed massage studies, IOM CAM appendix). Lymph wording now explains what moves lymph; healing phases note hemostasis; energetic anatomy framed as traditional concepts. Research note: `research/ap/2026-12-10-source-check.md`.
- Sourced 23 of 26 Benefits & effects (`ben`) items: 14 new sources (AMTA, NIH/NCCIH, MedlinePlus, StatPearls, AAPM&R, peer-reviewed reviews). Cold, lymphatic drainage, effleurage and pre-event wording tightened. Research note: `research/ben/2026-12-10-source-check.md`.
- Sourced all 24 Ethics (`eth`) items: 7 new sources (NCBTMB, ABMP, FSMTB Model Practice Act, Wisconsin statute). Scope, dual-relationship, confidentiality and countertransference wording corrected to match sources. Research note: `research/eth/2026-12-10-source-check.md`.
- Sourced all 24 Assessment (`asmt`) items: 9 new sources, items moved from `needs-source` to `draft`. Palpation, SOAP-goals and plumb-line wording corrected to match sources. Research note: `research/asmt/2026-12-10-source-check.md`.
- Perplexity setup now refers to Projects (Perplexity's new name for Spaces), with setup steps in `PERPLEXITY.md`.
- Added `research/asmt/` with the first source-check prompt for the Assessment area.

## [0.1.0] - 2026-12-10

### Added
- Interactive study guide migrated from the original single-file Claude artifact: 7 weighted content areas with original SVG illustrations, key facts, flashcards, per-area quizzes, timed practice test, progress tracking, exam countdown and study plan.
- Content split into JSON: `data/areas.json`, `data/areas/<id>.json` (56 facts, 78 flashcards, 42 questions), `data/sources.json` (10 sources), `data/study-plan.json`, and a JSON Schema.
- `scripts/validate.py` content checks and `scripts/build.py` single-file bundler.
- Dual-model guidance: `AGENTS.md`, `CLAUDE.md`, `PERPLEXITY.md`, `docs/dual-model-workflow.md`, `docs/content-review-checklist.md`, `docs/sources-and-citations.md`, `research/` template.
- Written study guide export in `docs/study-guide.md`.
- GitHub Actions validation workflow, PR template and issue templates.
- MIT license.

### Notes
- All migrated items are marked `needs-source`; per-item citations are the next milestone.
