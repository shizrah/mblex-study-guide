# MBLEx Study Guide

An interactive, self-hosted study guide for the **MBLEx** (Massage & Bodywork Licensing Examination), built for an April 2027 exam date. It covers all seven FSMTB content areas, weighted the way the exam weights them, with study notes, labelled and animated diagrams with tap-to-reveal and drag-and-drop label quizzes, a matching game, key facts, flashcards, quizzes, a full 100-question mock exam weighted like the exam, a "review my misses" mode, progress tracking and a week-by-week study plan.

Content is kept in plain JSON so it can grow over time, and the project is set up for a **dual-model workflow**: Perplexity for sourced research, Claude for building and editing.

> **Not official FSMTB material.** All flashcards and questions are original practice content written from standard massage textbook knowledge and public sources. They are not real MBLEx items and passing them does not predict your result. Exam facts were checked against the FSMTB Candidate Handbook 2026 on 2026-12-10; always confirm with [fsmtb.org](https://fsmtb.org) before your exam.

---

## Contents

- [Features](#features)
- [Quick start](#quick-start)
- [The exam at a glance](#the-exam-at-a-glance)
- [Project structure](#project-structure)
- [How content works](#how-content-works)
- [Dual-model workflow (Perplexity + Claude)](#dual-model-workflow-perplexity--claude)
- [Adding or editing content](#adding-or-editing-content)
- [Validating and building](#validating-and-building)
- [Publishing the guide](#publishing-the-guide)
- [Roadmap](#roadmap)
- [Contributing, license and credits](#contributing-license-and-credits)

## Features

- **Six views, one at a time**: Today (the daily hub: plan tasks with start buttons, due flashcards, a shortcut to weak-area practice), Study (areas, notes, diagrams, flashcards, quizzes), Practice (full mock exam, partial exam, weak-area practice with your own 1 to 5 confidence ratings per area), Atlas (by structure, or by body region), Progress (readiness, per-area and atlas progress, Drive sync) and Plan. A tab bar on laptops, a fixed bottom bar on phones; the address (`#/today`, `#/study`, ...) can be bookmarked.
- **Seven weighted content areas**, each with an original SVG illustration, ordered by exam weight.
- **Key facts** per area: the high-yield points prep courses drill.
- **Study notes** as a short list of collapsible topics, one open at a time (or Open all).
- **Flashcards** with flip, Again / Hard / Good / Easy ratings that feed the same spaced-repetition schedule as Today, shuffle, and arrow-key navigation (1 to 4 rate a flipped card).
- **Quizzes** per area with instant feedback and explanations; best score saved.
- **Full mock exam** (Practice view): 100 questions in 110 minutes drawn by FSMTB's area weights, at the real pace of 66 seconds a question, no going back, plus an "every question" run. Results show a Good / Borderline / Poor rating per area, mirroring FSMTB's fail report, and an answer review that explains every option.
- **Progress where you use it** and **exam countdown** (set your own date): each Study area opens with a progress strip (flashcards learned and due, question accuracy, best quiz, misses to review, your weak-area rating) and the area list shows a learned bar per area; Today shows the readiness estimate (once you have 30 answers across at least 4 areas) with a by-area breakdown; Practice shows mock exam history; Atlas shows atlas progress. **Sync & reset** in the header holds Drive sync and a **Reset progress** button that sets everything back to zero after a confirm step (exam date, plan settings and stars stay). Saved in your browser's localStorage; nothing leaves your device unless you turn on Drive sync.
- **Optional Google Drive sync**: connect your Google account and the guide keeps your progress in one file in a Drive folder you choose, so it follows you across devices. Off until configured; setup in [docs/drive-sync.md](docs/drive-sync.md).
- **Search and Starred**: one box searches study notes, key facts, flashcards, questions, diagram labels and the anatomy atlas (press `/` to jump to it). Star any card, question or result to keep it under Starred; starred questions can be quizzed together. Stars travel with Drive sync.
- **Read aloud**: on the Flashcards tab, *Read card* speaks the side showing and *Listen to the deck* plays front, pause, back, next card, hands-free, using the device's own voices (Web Speech API).
- **Installable and offline**: on the live site the guide is a progressive web app. Install it from the browser (or Share, Add to Home Screen on iPhone) and it opens with no signal. Updates are never stuck behind an old copy; see [docs/offline.md](docs/offline.md).
- **Study plan**: five phases that stretch or shrink to fit your exam date (current phase highlighted), plus a day-by-day calendar you can export as an .ics file.
- **Single-file build** that opens offline from disk or can be shared or published as one HTML file.

Current content (Dec 14, 2026; `python3 scripts/validate.py` prints the live counts): 63 study-note topics, 41 diagrams, 74 key facts, 569 flashcards and 403 quiz questions across 7 areas, plus an atlas of 63 bone entries (all 206 bones), 105 muscles and 73 nervous-system structures on 39 plates. The original targets (300 questions, 450 flashcards, 36 diagrams) are all met; see [docs/expansion-plan.md](docs/expansion-plan.md).

## Quick start

Requirements: a web browser and Python 3.9+ (preinstalled on macOS and most Linux; on Windows install from python.org or the Microsoft Store). No npm, no frameworks.

1. Clone the repo:
   ```bash
   git clone https://github.com/shizrah/mblex-study-guide.git
   cd mblex-study-guide
   ```
2. **Option A, develop with live data files:** start a local server, then open http://localhost:8000
   ```bash
   python3 -m http.server 8000
   ```
   (Opening `index.html` by double-click won't load the JSON; browsers block that for local files.)
3. **Option B, one file you can open anywhere:**
   ```bash
   python3 scripts/build.py
   ```
   then open `dist/mblex-study-guide.html` directly.

Verify it worked: the page opens on Today with today's plan and due flashcards; Study shows seven areas with Assessment selected, and Practice shows "Full exam: 100 questions · 110 minutes".

## The exam at a glance

| Item | Detail (FSMTB Candidate Handbook 2026, effective 2026-09-17) |
|---|---|
| Questions | 100 multiple choice, answered in order, no going back |
| Time | 110 minutes for the exam (120-minute appointment) |
| Format | Fixed-length computer-adaptive test (CAT), pass/fail |
| Fee | $265 per attempt |
| Where | Pearson VUE test centers only, no online proctoring |

| Area | id | Weight |
|---|---|---|
| Client Assessment, Reassessment & Treatment Planning | `asmt` | 17% |
| Ethics, Boundaries, Laws & Regulations | `eth` | 16% |
| Benefits & Effects of Soft Tissue Manipulation | `ben` | 15% |
| Guidelines for Professional Practice | `prac` | 15% |
| Pathology, Contraindications, Areas of Caution, Special Populations | `path` | 14% |
| Kinesiology | `kin` | 12% |
| Anatomy & Physiology | `ap` | 11% |

The full written guide, including the study plan, prep resources and sources, is in [`docs/study-guide.md`](docs/study-guide.md).

## Project structure

```
mblex-study-guide/
├── index.html                 App shell (loads CSS, art, app, data)
├── assets/
│   ├── css/styles.css         Styles ("anatomy wall chart" look)
│   └── js/
│       ├── art.js             Original SVG illustration per area
│       └── app.js             All app logic; renders whatever is in data/
├── data/
│   ├── areas.json             The 7 areas: name, weight, colour, file
│   ├── areas/<id>.json        Topics, facts, flashcards, questions per area
│   ├── diagrams.json          Diagram registry (title, alt text, credit, sources)
│   ├── diagrams/<id>.svg      Original labelled SVG diagrams
│   ├── sources.json           Citable source registry
│   ├── study-plan.json        Study plan phases
│   └── schema/area.schema.json JSON Schema for area files
├── dashboard/                 Live agent dashboard + agent registry (docs/agent-dashboard.md)
├── research/                  Research notes (Perplexity) → become content
│   ├── README.md
│   └── _template.md
├── scripts/
│   ├── validate.py            Content checks (stdlib Python)
│   └── build.py               Bundle into dist/mblex-study-guide.html
├── docs/
│   ├── study-guide.md         Written study guide (exported Claude Doc)
│   ├── dual-model-workflow.md How Perplexity and Claude split the work
│   ├── content-review-checklist.md
│   └── sources-and-citations.md
├── .github/                   CI validation, PR and issue templates
├── AGENTS.md                  Shared rules for every AI model (source of truth)
├── CLAUDE.md                  Claude-specific additions (imports AGENTS.md)
├── PERPLEXITY.md              Perplexity Project instructions to paste in
├── CONTRIBUTING.md
├── changes/                   Changelog fragments, one file per PR (folded into CHANGELOG.md at release)
├── CHANGELOG.md
└── LICENSE                    MIT
```

`dist/` is git-ignored; rebuild it whenever you need it.

## How content works

Each area file holds three lists. A question looks like this:

```json
{
  "id": "path-q001",
  "stem": "After a long flight a client has a warm, swollen, painful calf. Best action:",
  "options": ["Do not massage; refer to a physician right away", "Light effleurage toward the heart", "Apply heat and proceed", "Massage only the other leg"],
  "answer": 0,
  "explanation": "These are DVT red flags; massage could dislodge a clot.",
  "sources": [],
  "status": "needs-source"
}
```

- `answer` is the index of the correct option; the app shuffles options every time.
- `sources` cites ids from `data/sources.json`.
- `status` tracks the item's life: `needs-source` → `draft` (cited) → `reviewed` (passed the [review checklist](docs/content-review-checklist.md)). `retired` hides an item without deleting it.
- Ids are permanent. Flashcard progress and missed questions are stored by id, so retire items rather than deleting or renumbering them.
- Optional `diagram` (an id from `data/diagrams.json`) shows a diagram with a card or question. Add `highlight` (a label's `data-label`) to hide all label text and mark one label, for "which structure is marked?" items.

All 176 items migrated from the original guide start as `needs-source`. Sourcing them is the first job for the dual-model workflow.

## Dual-model workflow (Perplexity + Claude)

| | Perplexity | Claude |
|---|---|---|
| Role | Researcher and fact-checker | Builder and editor |
| Produces | Research notes with citations in `research/` | JSON content, app changes, validation, PRs |
| Instructions | [`PERPLEXITY.md`](PERPLEXITY.md) (paste into a Perplexity Project) | [`CLAUDE.md`](CLAUDE.md) (auto-loaded by Claude Code) |
| Shared rules | [`AGENTS.md`](AGENTS.md) | [`AGENTS.md`](AGENTS.md) |

The loop: plan a batch → Perplexity researches and drafts → Claude converts, validates and opens a PR → the model that didn't draft an item reviews it → you approve and merge. Details and example prompts: [`docs/dual-model-workflow.md`](docs/dual-model-workflow.md).

**Setting up Perplexity (one time):**

1. In Perplexity, open **Projects** (formerly Spaces) and create one named "MBLEx study guide". Available features depend on your plan.
2. Paste the "Project instructions" block from `PERPLEXITY.md` into the project's instructions.
3. Add `AGENTS.md`, `docs/sources-and-citations.md` and `research/_template.md` to the project's files if uploads are available.

**Setting up Claude:** Claude Code reads `CLAUDE.md` (and through it `AGENTS.md`) automatically. In a Claude project thread, add this repo under Project settings so new threads can work on it.

## Adding or editing content

1. Create a branch: `git checkout -b content/path-medications`.
2. Add a source to `data/sources.json` if it's new.
3. Add items to `data/areas/<id>.json` with the next free id (`path-q007`, …), `status: "draft"`, and `author`.
4. Run `python3 scripts/validate.py` until it prints `OK`.
5. Add a changelog fragment: a new file in `changes/` (see `changes/README.md`).
6. Commit, push, open a pull request, and run the [review checklist](docs/content-review-checklist.md).

## Validating and building

```bash
python3 scripts/validate.py            # errors fail; needs-source items are warnings
python3 scripts/validate.py --strict   # warnings fail too (use before a release)
python3 scripts/build.py               # writes dist/mblex-study-guide.html
```

The validator checks JSON structure, id format and uniqueness, answer indexes, option counts, unknown source ids, status rules, duplicate text, and that weights total 100. GitHub Actions runs it plus the build on every push and pull request (`.github/workflows/validate.yml`).

More automated checks (accessibility scan, image size budgets, a content summary comment on each PR, weekly source link check, nightly live-site health check, CodeQL and Dependabot) are listed in [`docs/quality-checks.md`](docs/quality-checks.md).

## Publishing the guide

- **Claude artifact:** the existing artifact (https://claude.ai/artifact/THUg1b31wS4D4rCUSrB5Mx) was the v0.1.0 source. To update it, run the build and ask Claude to publish `dist/mblex-study-guide.html` as a new version.
- **GitHub Pages:** works from `index.html` with no build. Pages on a **private** repo needs a paid GitHub plan (Pro or higher); on Free you'd have to make the repo public first.
- **Live site:** deploys itself after CI passes on main (`docs/site-deploy.md`); needs the `SITE_DEPLOY_TOKEN` secret once.
- **Agent dashboard:** a live view of the agents' pull requests, checks and deploys at https://shizrah.github.io/shizrah_dev/mblex-study-guide/agents/ (see `docs/agent-dashboard.md`).
- **Offline:** copy `dist/mblex-study-guide.html` to any device. Fonts fall back to system fonts without internet.

## Roadmap

- [ ] Source all `needs-source` items (heaviest areas first)
- [ ] Grow to 100+ questions so the timed test matches the real exam length and weighting
- [ ] More scenario questions for assessment, ethics and professional practice
- [ ] Review-my-misses mode and spaced repetition
- [ ] Track flashcard progress by id instead of position
- [ ] Recheck FSMTB outline and handbook in February 2027

## Contributing, license and credits

- See [`CONTRIBUTING.md`](CONTRIBUTING.md). Report a wrong fact with the "Content error" issue template.
- Licensed under the [MIT License](LICENSE), code and our own text, questions and original SVG art alike. Third-party images in `data/images/` (and the plates and diagrams built from them) are **not** MIT: each keeps its own licence (public domain, CC BY or CC BY-SA) and attribution, given in its `credit` field and its `data/sources.json` entry. CC BY-SA images, such as the atlas skeleton plates rendered from BodyParts3D (CC BY-SA 2.1 Japan) and the nerve plates rendered from Z-Anatomy (CC BY-SA 4.0), stay under CC BY-SA, including our edited versions.
- Exam facts: FSMTB MBLEx Candidate Handbook 2026 and FSMTB MBLEx FAQ. MBLEx is a product of the Federation of State Massage Therapy Boards; this project is not affiliated with or endorsed by FSMTB.
- Built with Claude, researched with Perplexity.
