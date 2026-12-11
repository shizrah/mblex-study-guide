# Organ, muscle and joint diagram renderer

Makes the 3D-rendered diagrams (`data/images/zanatomy/*.webp` plus their SVGs in `data/diagrams/`) from the Z-Anatomy model: heart flow, breathing, rotator cuff, joint types, body planes, plumb line, spinal curves and later ones. Run it only to change a picture; the app never runs it.

**Model licence:** [Z-Anatomy](https://github.com/Z-Anatomy/Models-of-human-anatomy) (Gauthier Kervyn and Marcin Zielinski), CC BY-SA 4.0, built on BodyParts3D (© The Database Center for Life Science, CC BY-SA 2.1 Japan). Rendered images are adaptations, shared under CC BY-SA 4.0; each diagram's `credit` says what was changed.

## How labels stay accurate

Every mesh carries its Terminologia Anatomica name. Each render also writes an ID pass (one flat colour per mesh), so `compose.py` knows which named structure every pixel shows: label anchors sit on the named structure, and the `reg` hit outlines (Find it mode) are traced from those pixels. Poses (joint movements, breathing, spinal deviations, upright plumb-line stance) are rigid rotations of whole meshes about pivots fitted to the joint surfaces (`joints.py` fits a sphere to the contact patch between two bones).

## Run

The scripts were written for a scratch folder at `/tmp/r3` (model export in `/tmp/za`); keep those paths or edit them.

```bash
mkdir -p /tmp/za /tmp/r3 && cp scripts/organ_render/{fetch.py,export.py} /tmp/za && cd /tmp/za
python3 fetch.py                                   # pinned Z-Anatomy template (checksummed)
uv venv -p 3.11 bl && uv pip install -p bl/bin/python bpy==4.2.0 numpy
bl/bin/python export.py                            # every mesh to geo2/stl (mm) + geo2/meta.json
cp /path/to/repo/scripts/organ_render/* /tmp/r3 && cd /tmp/r3 && ln -s /tmp/za/geo2 geo
npm init -y && npm i three@0.170.0                 # link the global playwright into node_modules
pip install numpy scipy pillow opencv-python-headless
python3 heart.py >/dev/null; python3 hl.py; node drive.mjs views.json   # then the view scripts below
python3 make_heart.py                              # writes webp + SVG into the repo; reg.py updates diagrams.json
```

Each diagram has a view script that writes `views.json` (`hl.py`, `breath2.py`, `rc.py`, `joints2.py`, `planes2.py`, `plumb.py`, `spine.py`), then `node drive.mjs views.json` renders it into `out/`, then the matching `make_*.py` composes the labelled SVG.
