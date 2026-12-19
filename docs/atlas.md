# Anatomy atlas

The atlas sits under the main study panel. It shows realistic plates (licensed images) with clickable markers, and covers three systems: skeleton, muscles and nerves. The skeleton and nerve plates are rendered from 3D anatomy models, and each bone, nerve or brain part is its own outline-shaped hotspot. It supports the A&P (11%) and Kinesiology (12%) areas.

## Files

| Path | What it holds |
|---|---|
| `data/atlas/index.json` | The systems (id, label, file, colour) |
| `data/atlas/bones.json` | Bone groups and every bone (`bone-*` ids). `count` is how many of that bone the body has; the total must be 206 |
| `data/atlas/muscles.json` | 105 muscles (`mus-*`) in 19 regional groups, with origin, insertion, action and innervation; filters for named groups (rotator cuff, quadriceps, hamstrings, hip flexors, deep rotators, erector spinae, pes anserinus). Nerve supply checked against the cited StatPearls chapter (note "nerve supply") |
| `data/atlas/nerves.json` | 73 nervous-system entries (`nrv-*`) in 8 groups: CNS parts, PNS divisions (somatic, autonomic, sympathetic, parasympathetic, enteric), the 12 cranial nerves, spinal nerves and rami, plexuses, and major nerves of the upper limb, trunk and lower limb. Filters: CNS, PNS, autonomic, sensory, motor, mixed. All cite StatPearls |
| `data/atlas/plates.json` | Each plate: image path, size, alt text, credit, sources, and `markers` (structure id to a list of `[x, y]` percentages of width and height). Optional `regions` (structure id to an SVG path in plate pixels, M/L/Z only) turn the plate's markers into label anchors and its structures into outline hotspots |
| `scripts/skeleton_render/` | Renders the eight skeleton plates and traces their bone outlines from the BodyParts3D model (see its README) |
| `scripts/muscle_render/` | Renders the thirteen deep-muscle plates and the pelvis and ossicle bone plates from Z-Anatomy (see its README) |
| `scripts/nerve_render/` | Renders the fourteen nerve plates and traces their outlines from the Z-Anatomy model; `mapping.py` decides which model structure carries which atlas label (see its README) |
| `data/atlas/regions.json` | Content for the By body region pane (`assets/js/bodymap.js`): the ten endangerment sites (what is at risk, why, region) and, per region, the nerves and bones underneath (atlas ids) and conditions and cautions (wording taken from the Pathology notes, with sources). Checked by `atlas_check.py` |
| `data/images/ORIGIN/` | The images themselves, shared with `data/diagrams/`. Keep each small: the build inlines them |
| `assets/js/atlas.js`, `assets/css/atlas.css` | The module. It saves progress under its own `localStorage` key (`mblex-atlas-v1`) |
| `scripts/atlas_check.py` | Validation, run by `scripts/validate.py` |

## Rules

- Every structure cites sources from `data/sources.json`, like any other content item, and has a `status`.
- Images must be public domain, CC BY or CC BY-SA. Record the author and licence in the plate's `credit` and add the file page to `data/sources.json` (tier `image`). Remove baked-in labels so the plate can be quizzed.
- A structure can appear on several plates. Structures with no marker still show in the list.

## Adding a plate

1. Put the image in `data/images/ORIGIN/` (webp, roughly 600 to 900 px on the long side).
2. Add the plate to `plates.json` with `width` and `height` in pixels.
3. Place markers by eye on a gridded copy of the image, then check them in the built page.
4. Run `python3 scripts/validate.py`, `python3 scripts/build.py` and `node scripts/smoke_test.mjs`.

## Skeleton plates and hotspots

The eight bone plates (front, back, skull front, side and base, spine, hand, foot) come from `scripts/skeleton_render/`. Each bone's outline is traced from a render in which every mesh has its own colour, and every mesh carries its FMA name, so the hotspot, the label and the bone always match. On screen:

- Tapping anywhere on a bone selects it. Each outline also has an invisible 9 px margin into empty space, so thin and small bones are easy to hit on a phone; a bone's own area always wins over a neighbour's margin.
- Hover or keyboard focus shades the bone blue; the selected bone (and the bone asked about in Name it and Flashcards) is filled yellow; Drag labels marks placed bones green and wrong drops red. A small dot marks each selectable bone.
- Show all labels puts names in side columns with leader lines to each bone. A bone drawn on both sides can be labelled from either column.
- The coccyx and the ear ossicles are not in BodyParts3D, so they have their own plates rendered from Z-Anatomy: Pelvis (back) and Ear ossicles (enlarged). The palatine bone shows only on the skull base view.

## Nerve plates and hotspots

The fourteen nerve plates come from `scripts/nerve_render/`, rendered from the Z-Anatomy model (CC BY-SA 4.0), which adds nerves to BodyParts3D. Every model object carries its Terminologia Anatomica name, and `mapping.py` assigns each one to an atlas entry: a nerve's own named branches belong to it (the palmar digital branches are part of the median or ulnar nerve), the roots, trunks, divisions and posterior cord are the brachial plexus, and spinal nerve roots and ganglia are split by level into cervical, thoracic and lumbar nerves. Structures with no atlas entry are drawn but not selectable. On screen they behave like the bone plates: the hotspot is the structure's own outline, grown a few pixels into empty space (never into a neighbour) so thin nerves are easy to hit, plus the same invisible tap margin.

- Bones on nerve plates are faded and drawn behind the nerves, so nerves on the far side of a limb still show; regional plates show only the nerves of that view (for example the hip and thigh view from behind leaves out the femoral nerve).
- The brain underside shows the cranial nerves cut to short stumps; the olfactory tracts are drawn pink and are not the olfactory nerve, which is the short bundle of fibres at their front ends.
- Not on any plate: the phrenic nerve, cervical, lumbar, sacral and coccygeal plexuses as plexuses, inferior gluteal, subcostal and thoracoabdominal nerves, dorsal and ventral rami, sacral and coccygeal nerves (the model has no separate objects for them), and the system-level entries (PNS, somatic, autonomic, parasympathetic, enteric, meninges). Each carries a `noPlate` sentence saying why, which the app shows in its details.

## Deep-muscle plates

The two full-body muscle plates are public-domain drawings that show only the surface layer. Thirteen more plates, rendered from Z-Anatomy by `scripts/muscle_render/`, show the deeper layers with the covering muscles left out: deep back, shoulder (front, ribs removed), forearm extensors, deep forearm, hand (palm and back), pterygoids, deep neck, deep trunk, deep hip, deep thigh, deep calf and the outer leg. Like the nerve plates, each muscle's hotspot is its own outline traced from an ID render, and the label comes from the model object's anatomical name, so every muscle in the atlas is on at least one plate.

## Structures with no plate

A structure that can't be drawn (a functional division such as the PNS, or something the source model lacks) gets `"noPlate": "<one sentence why>"` in its atlas file. `validate.py` then stops warning about it, and errors if the structure also has a marker. Don't use it for something that is only hard to place; render or mark it instead.

## Licences

The repository's MIT licence covers code and our own text only. Each plate image keeps its own licence and attribution (see the plate's `credit` and its source entry): the skeleton plates (`data/images/bodyparts3d/`, rendered from BodyParts3D, © The Database Center for Life Science) are CC BY-SA 2.1 Japan, and the nerve plates (`data/images/zanatomy/`, rendered from Z-Anatomy by Gauthier Kervyn and Marcin Zielinski, which builds on BodyParts3D) are CC BY-SA 4.0; our renders are shared under the same licences. The muscle plates are public domain.

Plates use only public-domain or CC BY / CC BY-SA art (Wikimedia Commons, BodyParts3D for the skeleton and Z-Anatomy for the nerves). Do not use OpenStax figures: OpenStax A&P 2e is now CC BY-NC-SA 4.0 and its terms forbid feeding the content into AI tools without permission. Existing OpenStax citations in `bones.json` stay as references; verify new atlas facts against StatPearls or other sources.

## View menu, drills, focus and the 360 turntable

- The **View** menu (`#at-sys`) picks Skeleton, Muscles or Nerves. **Picture** buttons pick the plate, **Activity** the mode.
- Each system has its own drill (`DRILLS` in `atlas.js`): three facts per structure, asked one at a time with distractors from the same field.
- **Focus on group**: when a filter, a search or a selected structure narrows the plate, everything outside the group is veiled (an SVG mask built from the outlines) and the view zooms to it through `MBLEX_ZOOM.fit` in `app.js`. **Zoom to bone / group** repeats the zoom after the person has panned.
- **360 turn**: plates with `"spin": {"set": "bones", "deg": N}` are the turntable frames; they are not listed as Picture buttons. `scripts/skeleton_render/` draws them with a fixed camera so frames line up (see its README).

The muscle and nerve turntables (`mus-turnNNN`, `nrv-turnNNN`) come from `scripts/muscle_render/` and `scripts/nerve_render/`: `gen360.py kind` (run with `PYTHONPATH=.`) writes `views360.json`, which `drive.mjs` renders and `proc360.py` traces (set `VIEWS=views360.json`). The muscle frames leave out fascia so the muscles show.
