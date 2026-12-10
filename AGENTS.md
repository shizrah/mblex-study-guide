# AGENTS.md: shared instructions for every AI model on this repo

This file is the single source of truth for how any AI assistant (Claude, Perplexity, or anything else) works on this project. Model-specific files (`CLAUDE.md`, `PERPLEXITY.md`) only add to it. If they ever disagree, this file wins.

## What this project is

An interactive study guide for the **MBLEx** (Massage & Bodywork Licensing Examination, run by FSMTB). One person is preparing for an exam in **April 2027**. The app is a static web page; all study content is JSON in `data/`.

## Hard rules

1. **Never present content as official FSMTB material.** FSMTB does not release live exam items. Everything here is original practice content written from textbooks and public sources. Never copy, paraphrase closely, or claim to reproduce real MBLEx questions, including "recalled" questions posted online.
2. **Cite or flag.** Every new fact, flashcard and question carries `sources` (ids from `data/sources.json`) or `status: "needs-source"`. Do not invent a source, URL, page number, statistic, or date. If you can't find support, say so and leave it `needs-source`.
3. **Stay in scope.** Content teaches what a massage therapist may do. Never write an item whose correct answer has the therapist diagnose, prescribe, or perform joint manipulation.
4. **Exam facts expire.** Fees, timing, outline weights and policies must cite an FSMTB source with an access date. The outline used here is the 2023 outline from the 2022 Job Task Analysis; check `fsmtb.org/exam-content` for changes before editing weights.
5. **Copyright.** Do not paste textbook passages or third-party question banks. Short factual statements in your own words are fine. Illustrations must be original, or openly licensed (public domain, CC0, CC BY) with the author, licence and file page credited.
6. **No secrets.** Never commit API keys or personal data. Progress data lives only in the user's browser.
7. **Validate before you finish.** Run `python3 scripts/validate.py`. It must print `OK`.

## Repository map

| Path | What it is | Who edits it |
|---|---|---|
| `data/areas.json` | The 7 content areas: id, name, weight %, colour, file | Rarely; only when FSMTB changes the outline |
| `data/areas/<id>.json` | Study-note topics, facts, flashcards, questions for one area | Most content work happens here |
| `data/diagrams.json`, `data/diagrams/` | Diagram registry and labelled SVGs (`scripts/make_diagrams.py` regenerates the originals). `steps` (2 to 8 captions) makes a diagram animated: elements with class `sN` appear at step N | Builders; licensed images need a credit and a source |
| `data/images/<origin>/` | Licensed third-party art (CC BY, CC BY-SA or public domain only), embedded in a wrapper SVG via `<image href="data/images/...">`; the build inlines it | Builders; credit names author, licence and changes, plus a `sources.json` entry |
| `data/atlas/` | Anatomy atlas: bones, muscles, nerves (`*.json`) and plates (`plates.json`: an image from `data/images/` + marker positions); see `docs/atlas.md` | Builders; every structure cites sources, every image has a credit and a source |
| `data/rationales/<id>.json` | Why each wrong option is wrong, keyed by question id and option text; inherits the question's sources (see `docs/rationales.md`) | Builders and reviewers |
| `data/sources.json` | Registry of citable sources | Add a source here before citing it |
| `data/study-plan.json` | Phases of the Dec 2026 to Apr 2027 plan | When the plan changes |
| `data/schema/area.schema.json` | JSON Schema for area files | When the data shape changes |
| `research/` | Research notes (mostly from Perplexity) waiting to become content | Researchers |
| `docs/` | Study guide export, workflow, review checklist, citation rules | As needed |
| `docs/agents/`, `docs/research-agent.md` | Runbooks for the six scheduled agents, shared rules, visual and app backlogs | Owner; agents tick backlogs |
| `index.html`, `assets/` | The app (HTML, CSS, vanilla JS, SVG art) | Builders |
| `scripts/validate.py` | Content checks (stdlib Python) | Builders |
| `scripts/build.py` | Bundles everything into `dist/mblex-study-guide.html` | Builders |
| `scripts/agent_queue.py`, `scripts/research_queue.py` | Pick each agent's next job (read-only) | Builders |
| `scripts/smoke_test.mjs` | Headless-browser check of the built page (`node scripts/smoke_test.mjs`) | Builders |

Area ids: `asmt` assessment 17%, `eth` ethics 16%, `ben` benefits & effects 15%, `prac` professional practice 15%, `path` pathology 14%, `kin` kinesiology 12%, `ap` anatomy & physiology 11%.

## Content format (short version; full schema in `data/schema/area.schema.json`)

Illustrative example; `werner-pathology-7e` would need adding to `data/sources.json` before it could be cited.

```json
{
  "id": "path-q007",
  "stem": "A client taking a corticosteroid long term needs which adjustment?",
  "options": ["Gentler pressure; skin and bones may be fragile", "Deeper pressure to reduce inflammation", "No massage anywhere", "Ice before every stroke"],
  "answer": 0,
  "explanation": "Long-term corticosteroids thin the skin and reduce bone density.",
  "sources": [{"id": "werner-pathology-7e", "note": "ch. 2, medications"}],
  "status": "draft",
  "author": "perplexity"
}
```

- Ids: `<area>-t01` study-note topics, `<area>-f01` facts, `<area>-c001` flashcards, `<area>-q001` questions. Never reuse or renumber an id; retire instead (`"status": "retired"`).
- `answer` is the zero-based index of the correct option. The app shuffles options.
- Topics (`title`, `body` list, optional `diagram`) are the Study notes tab. Cards and questions may add `diagram` and `highlight` (a label's `data-label`) for image-based items.
- Diagrams are original SVGs or public-domain / CC0 / CC BY images (embedded in an SVG with our own labels) with the licence in `credit` and the file page in `data/sources.json`. Every label must be supported by the diagram's `sources`. The target style is realistic (see `docs/agents/illustrator.md`); a redrawn diagram carries `"style": "realistic"`.
- 3 or 4 options. No "all of the above" / "none of the above". Distractors must be plausible and from the same category.
- `status`: `needs-source` → `draft` (cited) → `reviewed` (passed `docs/content-review-checklist.md`). `retired` hides an item.
- `author`: `claude`, `perplexity`, or a person's name. `reviewedBy` should be a different model or a person.

## Writing style for content

- Plain, direct, short. One idea per flashcard. Stems are complete questions or sentences to complete.
- Favour MBLEx-style scenario questions ("A client reports… What should the therapist do first?"), especially for the 63% of the exam that is assessment, ethics, practice and benefits.
- The correct answer protects the client, stays within scope, and follows the most conservative safe action.
- Spell out abbreviations at first use in explanations.

## Priorities (what to build next)

1. Source the 176 migrated items marked `needs-source` (see `docs/dual-model-workflow.md`).
2. Grow the question bank toward at least ~100 questions per full practice test, weighted like the exam (about 17/16/15/15/14/12/11).
3. Add scenario questions for assessment, ethics and professional practice.
4. App ideas: spaced-repetition scheduling, "review my misses" mode, filter by tag, print view.

## Definition of done for any change

- `python3 scripts/validate.py` prints `OK`.
- `python3 scripts/build.py` succeeds and `dist/mblex-study-guide.html` opens and works.
- A new changelog fragment in `changes/` (one file per PR, see `changes/README.md`). Don't edit `CHANGELOG.md` directly; fragments are folded in at release.
- New sources are in `data/sources.json` with an access date.
