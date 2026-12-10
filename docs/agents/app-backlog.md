# App backlog for the builder agent

The builder agent (`docs/agents/builder.md`) takes the first unchecked item, builds it, and ticks it in the same PR. Add, remove or reorder items freely. Keep each item small enough for one PR.

- [x] Zoom and pan for diagrams (pinch, scroll wheel, buttons, keyboard), so detailed realistic art is readable on phones.
- [x] Tap-a-structure quiz: "Tap the supraspinatus" on a realistic diagram, with hit areas that follow the structure's outline and the right answer outlined afterwards.
- [ ] Interactive body map: a realistic front and back figure (from the illustrator's realistic diagrams) where tapping a region shows its muscles, endangerment sites and related flashcards.
- [ ] Play/pause control for animated diagrams, plus a global "reduce motion" toggle saved in localStorage (respect `prefers-reduced-motion` by default).
- [x] Drag-and-drop label quiz: drag each label name onto its marker on a diagram; keyboard alternative (select label, then select marker).
- [ ] Spaced repetition for flashcards (Leitner boxes 1 to 5, due dates in localStorage, a "Due today" count per area).
- [ ] Matching game: pair 6 terms with 6 definitions from an area's flashcards against a timer.
- [ ] Muscle drill: for kinesiology cards tagged as muscles, quiz origin, insertion and action separately.
- [ ] Search box across study notes, flashcards and questions, with results grouped by area.
- [ ] Filter flashcards and questions by tag.
- [ ] Progress dashboard: a per-area chart of mastery over time and weakest areas first, plus a "today's plan" from `data/study-plan.json`.
- [ ] Scenario mode: a sequence of linked questions about one client (intake, assessment, treatment, documentation).
- [ ] Print view: study notes and flashcards per area in a clean printable layout.
- [ ] Export and import progress as a JSON file, so progress can move between devices.
- [ ] Keyboard shortcuts for flashcards and quizzes (space to flip, 1 to 4 to answer, arrow keys to move).
- [ ] Zoom follow-ups: a full-screen view for diagrams and atlas plates on phones, and a "zoom to marker" button in atlas quizzes so the asked structure is framed automatically.
- [ ] Find-it follow-ups: add `<path class="reg" data-for="Label">` outlines to the realistic body diagrams (illustrator job; the app already uses them as hit areas and outlines them after each answer), have `validate.py` check that each `data-for` names a label, and cover the Find it mode in `scripts/smoke_test.mjs`.
