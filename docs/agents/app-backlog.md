# App backlog for the builder agent

The builder agent (`docs/agents/builder.md`) takes the first unchecked item, builds it, and ticks it in the same PR. Add, remove or reorder items freely. Keep each item small enough for one PR.

- [x] Zoom and pan for diagrams (pinch, scroll wheel, buttons, keyboard), so detailed realistic art is readable on phones.
- [x] Tap-a-structure quiz: "Tap the supraspinatus" on a realistic diagram, with hit areas that follow the structure's outline and the right answer outlined afterwards.
- [x] Interactive body map: a realistic front and back figure (from the illustrator's realistic diagrams) where tapping a region shows its muscles, endangerment sites and related flashcards.
- [x] Play/pause control for animated diagrams, plus a global "reduce motion" toggle saved in localStorage (respect `prefers-reduced-motion` by default).
- [x] Drag-and-drop label quiz: drag each label name onto its marker on a diagram; keyboard alternative (select label, then select marker).
- [x] Spaced repetition for flashcards (Leitner boxes 1 to 5, due dates in localStorage, a "Due today" count per area). Built as SM-2 on Today (study.js); the per-area "N due" badge and "Due today" deck on the Flashcards tab came 2026-12-12.
- [x] Matching game: pair 6 terms with 6 definitions from an area's flashcards against a timer. (Already built: the area Match tab, with a best time per area.)
- [x] Muscle drill: for kinesiology cards tagged as muscles, quiz origin, insertion and action separately. (Built 2026-12-14 as the atlas Muscles "Muscle drill" activity: kinesiology flashcards carry no tags, so it drills the 105 atlas muscle records, which hold origin, insertion and action fields.)
- [x] Search box across study notes, flashcards and questions, with results grouped by area. (Already built: assets/js/search.js, filtered by type rather than grouped by area.)
- [x] Filter flashcards and questions by tag. (Built 2026-12-16 for flashcards only: a Starred filter, plus a chip per `tags` value once any card carries one; no item in `data/areas` has tags yet.)
- [x] Quiz tab Starred and tag filters (2026-12-17; filtered quizzes don't change the area's best score).
- [ ] Tag content: the writer/reviewer add `tags` (topic names) to cards and questions in `data/areas`; the filter chips on both tabs appear by themselves once tags exist.
- [ ] Progress dashboard: a per-area chart of mastery over time and weakest areas first, plus a "today's plan" from `data/study-plan.json`.
- [ ] Scenario mode: a sequence of linked questions about one client (intake, assessment, treatment, documentation).
- [x] Print view: study notes, key facts and flashcards per area in a clean printable layout (2026-12-26; Study notes tab, "Print notes and cards"; questions are left out on purpose).
- [x] Print view follow-up: an optional questions-with-answers page and a facts-only cheat-sheet option (2026-12-28; two more buttons on the Study notes tab).
- [x] Export and import progress as a JSON file, so progress can move between devices. (Already built: assets/js/backup.js, #backup in Settings.)
- [x] Keyboard shortcuts for flashcards and quizzes (space to flip, 1 to 4 to answer, arrow keys to move). Flashcards already had them; the area Quiz tab got 1 to 4 and N/Enter/right arrow on 2026-12-22.
- [x] Keyboard shortcut follow-up: the same keys for the Practice view's full-exam, partial-exam and misses quizzes (`#test`), and a visible hint line (2026-12-24).
- [ ] Zoom follow-ups: a full-screen view for diagrams and atlas plates on phones, and a "zoom to marker" button in atlas quizzes so the asked structure is framed automatically.
- [ ] Find-it follow-up: have `validate.py` check that each `reg` `data-for` names a label in the same diagram (outlines themselves are queued for the illustrator as `outline` tasks).
- [ ] Body map follow-ups: deep-layer muscles that have no marker on the two muscle plates (for example the foot and back-of-hand regions show none yet; needs atlas markers), a "quiz me on this region" button that starts the atlas Name-it quiz filtered to the region's muscles, and region outlines traced along the figure's real edges (`<path class="reg">`-style) instead of the current polygons.
- [ ] Motion follow-up: when someone turns Reduce motion off while their system asks for reduced motion, the looping diagram art still stays still, because each SVG gates its own animation on the system setting. Switching the SVGs to a class hook (for example animating only under `svg:not(.rm-sys)`) would let the in-app choice win; needs the illustrator to change the SVG styles.
- [ ] Due-today follow-up (first half built 2026-12-30: Today shows a button per area with cards due, starting a stack of just that area; still open: let the area "Due today" deck show the next due date when it is empty).
- [ ] Phone speed (auditor, 2026-12-13): live phone Lighthouse is 66 (budget 70), largest paint 5.0 s (budget 4.0 s), layout shift 0.103 (budget 0.10). Lighthouse's biggest saving is render-blocking resources (about 0.7 s): inline the critical CSS for the first view and load the rest without blocking, and reserve space for whatever moves during load (header/phone bar) so the shift drops under 0.1. Should move phone performance past 70 and largest paint under 4 s. Wait for the open header PR (#122) to merge first.
- [ ] Muscle drill follow-ups: add innervation as a fourth field, show the drill's missed facts on Today, and once the reviewer has passed the atlas muscle records (all still `draft`), mention that status in the drill.
