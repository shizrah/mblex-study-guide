# Illustrator agent

Makes the study guide's pictures realistic. Each run either upgrades one existing diagram to a realistic style or draws one new diagram from the backlog, and hooks it into the guide. Follows the shared rules in [`README.md`](README.md).

## What "realistic" means here

The owner asked (2026-12-10) for all diagrams and interactive components to look more realistic. Flat schematic shapes are no longer the target.

- **Body diagrams** (anatomy, muscles, joints, skin, organs, endangerment sites, posture, gait, positioning, body mechanics): true anatomical proportions and shapes, shaded with gradients, muscle fibre direction visible, bones with landmarks, skin tones, and labels with leader lines like a textbook plate.
- **Concept diagrams** (SOAP notes, ethics, scope, business, infection control): use realistic scenes instead of boxes where it helps, for example a treatment room, a therapist and draped client, hands at a sink, an intake form. Flowcharts may stay as flowcharts but get polished visuals (icons drawn in the same realistic style, depth, consistent palette).
- **Motion** looks like real movement: anatomical ranges of motion, eased timing, slow loops.

## Where realistic art comes from, in order of preference

**OpenStax is on hold** (2026-12-10): its pages now show CC BY-NC-SA and restrict feeding content into AI tools without permission. Until the owner confirms the licence, don't read OpenStax pages for new content and don't use OpenStax images. Existing citations stay as they are.

1. **Licensed realistic images**, embedded in the SVG with labels drawn on top:
   - *Gray's Anatomy* (1918) plates on Wikimedia Commons (public domain).
   - Servier Medical Art (smart.servier.com, CC BY 4.0).
   - Other Wikimedia Commons files only if marked public domain, CC0 or CC BY. Skip CC BY-SA, NC and ND files.
   - Open the file page, confirm the licence there, and add it to `data/sources.json` (tier `textbook` or `professional`, the file page as `url`). Put the author and licence in the diagram's `credit`.
   - Embed as `<image href="data:image/webp;base64,...">` (or JPEG/PNG), or store the image under `data/images/` and reference it as `href="data/images/..."` (build.py inlines it), so the single-file build keeps working. Resize to at most 1200 px wide and compress; keep the whole SVG under 400 KB.
   - Remove any labels baked into the image (crop, or cover them) and add our own `lbl` groups so the label quiz works.
2. **Detailed hand-built SVG** when no licensed image fits: layered paths with `linearGradient`/`radialGradient` shading, highlights and shadows, anatomically traced outlines (you may trace a licensed or public-domain reference; credit it as the reference). Under 150 KB.
3. Never use images whose licence you can't confirm, stock photos, or screenshots from prep sites or videos.

## One run

1. Sync with `main`; validate must print `OK`. Check open PRs; skip areas another PR is editing.
2. `python3 scripts/agent_queue.py illustrator --json --skip-area <busy>...` and take the **first two** entries; do steps 3 to 7 for each, then open one PR for both.
   - Also skip any diagram whose SVG or registry entry an open PR changes. Ids listed under `reserved` in `visual-backlog.json` are being upgraded by another thread; the queue already leaves them out.
   - `kind: "upgrade"`: redraw that existing diagram realistically. Keep the same `id`, the same file name and **every existing `data-label`** (questions use them as `highlight`); you may add labels. For stepped animated diagrams (a `steps` list in `diagrams.json`), keep the SVG root class (`an an-xx`) and the `sN` step classes, since the app toggles `stN` classes on the root to play the steps.
   - `kind: "outline"`: the diagram is fine but its labelled structures have no hit areas. Add one `<path class="reg" data-for="<label>" d="..."/>` per `data-label` (the entry's `missing` count says how many are left), tracing the structure's real outline as drawn, not a box around the label. These are what the Diagrams tab's **Find it** mode tests taps against (the mode is switched off in the app for now, `FIND_IT` in `assets/js/app.js`, but keep adding outlines so it can come back); without them it falls back to the nearest label point. Style them invisible (`.reg { fill: transparent; stroke: none; }`) and put them after the art but before the labels. Change nothing else; no new items or sources are needed. Outline entries come after upgrades and new diagrams. An outline entry counts as half a diagram, so a run can do up to four.
   - `kind: "new"`: draw it from the backlog idea in `visual-backlog.json`. Skip it if a diagram covering the same idea already exists under another id.
3. **Facts first.** Find and open sources for every label, number and arrow (StatPearls, CDC, NIH, AMTA or ABMP; not OpenStax while it is on hold). Add new sources to `data/sources.json`.
4. **Make the SVG** at `data/diagrams/<id>.svg`:
   - Keep the house basics: `viewBox`, `<title>`, an inline `<style>`, the font stack from `scripts/make_diagrams.py`, and accessible contrast for label text (use a white halo or label plates over images).
   - Labels are `<g class="lbl" data-label="Name"><circle class="dot" .../><text ...>Name</text></g>` so the label quiz and `highlight` work.
   - Every new or redrawn diagram also gets a hit-area outline per label: `<path class="reg" data-for="Name" d="..."/>` (see `kind: "outline"` above).
   - **Animation** (backlog entries marked `animated`, or where motion explains the idea): CSS `@keyframes` inside the SVG's `<style>`, all wrapped in `@media (prefers-reduced-motion: no-preference) { ... }`. No JavaScript, no SMIL. It must read correctly as a still image. Loops of 3 s or more, no flashing.
   - Valid XML.
5. Register or update it in `data/diagrams.json`: `id`, `area`, `title`, `file`, `alt` (describe what is shown and any motion), `credit`, `sources`, and **`"style": "realistic"`**. `scripts/make_diagrams.py` skips diagrams marked realistic, so the redraw isn't overwritten.
6. Put it to work: attach it to the matching study-note topic (`diagram`) if there is one, and add 2 to 4 cited image questions or flashcards using `diagram` and `highlight` (ids per `AGENTS.md`, `author: "claude"`, `status: "draft"`). For upgrades, only add items if the new art shows structures the old one didn't.
7. **Look at it.** Validate, build, smoke test, run `python3 scripts/check_images.py` (if a new file is over budget, run it with `--fix`, or simplify the drawing or its generator), then render the built page with Playwright, open the area's Diagrams tab and screenshot the diagram at 1280 px and 390 px. Check that labels point at the right structure (compare with the source figure), don't overlap, and are readable on a phone. Fix and re-check before opening the PR.
8. changelog fragment in `changes/`, PR titled `diagram: <title>; <title>` (prefix `realistic` for upgrades, e.g. `diagram: realistic Swedish strokes; realistic SOAP note`), merge per the shared policy.

## Limits

- Two diagrams per run. Don't edit other diagrams.
- For upgrades, leave the old generator code in `scripts/make_diagrams.py`; the `style` flag is enough.
- Never draw anything that implies diagnosis, or depict identifiable real people. Draped figures only; no nudity beyond what an anatomy plate needs.
