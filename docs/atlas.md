# Anatomy atlas

The atlas sits under the main study panel. It shows realistic plates (licensed images) with clickable markers, and covers three systems: skeleton, muscles and nerves. It supports the A&P (11%) and Kinesiology (12%) areas.

## Files

| Path | What it holds |
|---|---|
| `data/atlas/index.json` | The systems (id, label, file, colour) |
| `data/atlas/bones.json` | Bone groups and every bone (`bone-*` ids). `count` is how many of that bone the body has; the total must be 206 |
| `data/atlas/muscles.json` | 105 muscles (`mus-*`) in 19 regional groups, with origin, insertion, action and innervation; filters for named groups (rotator cuff, quadriceps, hamstrings, hip flexors, deep rotators, erector spinae, pes anserinus). Nerve supply checked against the cited StatPearls chapter (note "nerve supply") |
| `data/atlas/nerves.json` | 67 nervous-system entries (`nrv-*`) in 8 groups: CNS parts, PNS divisions (somatic, autonomic, sympathetic, parasympathetic, enteric), the 12 cranial nerves, spinal nerves and rami, plexuses, and major nerves of the upper limb, trunk and lower limb. Filters: CNS, PNS, autonomic, sensory, motor, mixed. All cite StatPearls |
| `data/atlas/plates.json` | Each plate: image path, size, alt text, credit, sources, and `markers` (structure id to a list of `[x, y]` percentages of width and height) |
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

## Licences

The repository's MIT licence covers code and our own text only. Each plate image keeps its own licence and attribution (see the plate's `credit` and its source entry): the foot plate (`foot-bones.webp`, from Ospied-en.svg) is CC BY-SA 3.0 and the nervous-system plate (`nervous-system.webp`) is CC BY-SA 4.0; our edited versions are shared under the same licences. The two brain plates (Patrick J. Lynch) are CC BY 2.5. The other plates are public domain, including the Gray's Anatomy nerve plates.

Plates use only public-domain or CC BY / CC BY-SA art from Wikimedia Commons. Do not use OpenStax figures: OpenStax A&P 2e is now CC BY-NC-SA 4.0 and its terms forbid feeding the content into AI tools without permission. Existing OpenStax citations in `bones.json` stay as references; verify new atlas facts against StatPearls or other sources.
