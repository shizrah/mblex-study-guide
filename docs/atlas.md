# Anatomy atlas

The atlas sits under the main study panel. It shows realistic plates (licensed images) with clickable markers, and covers three systems: skeleton, muscles and nerves. The skeleton plates are rendered from a 3D model of a real skeleton, and each bone is its own bone-shaped hotspot. It supports the A&P (11%) and Kinesiology (12%) areas.

## Files

| Path | What it holds |
|---|---|
| `data/atlas/index.json` | The systems (id, label, file, colour) |
| `data/atlas/bones.json` | Bone groups and every bone (`bone-*` ids). `count` is how many of that bone the body has; the total must be 206 |
| `data/atlas/muscles.json` | 105 muscles (`mus-*`) in 19 regional groups, with origin, insertion, action and innervation; filters for named groups (rotator cuff, quadriceps, hamstrings, hip flexors, deep rotators, erector spinae, pes anserinus). Nerve supply checked against the cited StatPearls chapter (note "nerve supply") |
| `data/atlas/nerves.json` | 67 nervous-system entries (`nrv-*`) in 8 groups: CNS parts, PNS divisions (somatic, autonomic, sympathetic, parasympathetic, enteric), the 12 cranial nerves, spinal nerves and rami, plexuses, and major nerves of the upper limb, trunk and lower limb. Filters: CNS, PNS, autonomic, sensory, motor, mixed. All cite StatPearls |
| `data/atlas/plates.json` | Each plate: image path, size, alt text, credit, sources, and `markers` (structure id to a list of `[x, y]` percentages of width and height). Optional `regions` (structure id to an SVG path in plate pixels, M/L/Z only) turn the plate's markers into label anchors and its structures into outline hotspots |
| `scripts/skeleton_render/` | Renders the eight skeleton plates and traces their bone outlines from the BodyParts3D model (see its README) |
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
- Not on any plate: the coccyx and the ear ossicles (not in the source model). The palatine bone shows only on the skull base view.

## Licences

The repository's MIT licence covers code and our own text only. Each plate image keeps its own licence and attribution (see the plate's `credit` and its source entry): the skeleton plates (`data/images/bodyparts3d/`, rendered from BodyParts3D, © The Database Center for Life Science) are CC BY-SA 2.1 Japan, and the nervous-system plate (`nervous-system.webp`) is CC BY-SA 4.0; our edited versions are shared under the same licences. The two brain plates (Patrick J. Lynch) are CC BY 2.5. The other plates are public domain, including the Gray's Anatomy nerve plates.

Plates use only public-domain or CC BY / CC BY-SA art (Wikimedia Commons, and BodyParts3D for the skeleton). Do not use OpenStax figures: OpenStax A&P 2e is now CC BY-NC-SA 4.0 and its terms forbid feeding the content into AI tools without permission. Existing OpenStax citations in `bones.json` stay as references; verify new atlas facts against StatPearls or other sources.
