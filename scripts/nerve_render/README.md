# Nerve plate renderer

Makes the atlas nerve plates (`data/images/zanatomy/*.webp`) and their outlines (`regions` and `markers` of the `nerves` plates in `data/atlas/plates.json`) from the Z-Anatomy 3D model. Run it only to change a view; the app never runs it.

**Model licence:** [Z-Anatomy](https://github.com/Z-Anatomy/Models-of-human-anatomy) (Gauthier Kervyn and Marcin Zielinski), CC BY-SA 4.0, which builds on BodyParts3D (© The Database Center for Life Science, CC BY-SA 2.1 Japan). The template is pinned by SHA-256 in `fetch.py`. The rendered images are adaptations and are shared under CC BY-SA 4.0.

## How labels are kept accurate

Every object in the model carries its Terminologia Anatomica name (for example `Superficial branch of radial nerve.r`). `mapping.py` maps each name to one atlas id (`nrv-*`): a nerve's own branches go to that nerve (the superficial branch of the radial nerve is part of `nrv-radial`), names with no atlas entry (for example the medial antebrachial cutaneous nerve, the cauda equina, the optic chiasm) are drawn but never selectable. `split.py` separates the olfactory tract from the true olfactory nerve fibres, which the model stores together. A second render paints each object in a flat colour, so every pixel is known to belong to one named structure; outlines are traced from that map. Each outline is then grown into empty space by a few pixels (never into a neighbour), so thin nerves are easy to tap and outlines never overlap. Label anchors sit on the structure itself.

Before adding a mapping, check the structure against a reliable source (StatPearls; not OpenStax) and cite it in `data/atlas/nerves.json`.

## Run

Needs Python 3.11 with `bpy` (Blender as a module, for the export), Node with Playwright (Chromium), and Python with `numpy`, `scipy`, `pillow` and `opencv-python-headless`.

```bash
WORK=/tmp/nerve-render; mkdir -p $WORK && cp scripts/nerve_render/* $WORK && cd $WORK
python3 fetch.py                                   # about 87 MB zip, checksummed; unpacks Z-Anatomy/Startup.blend (about 300 MB)
uv venv -p 3.11 bl && uv pip install -p bl/bin/python bpy==4.2.0 numpy
bl/bin/python export.py                            # meshes to geo/stl/*.stl, nerve centre lines to geo/meta.json (millimetres)
python3 split.py                                   # model fix-ups
npm init -y && npm i three@0.170.0                 # plus playwright (link the global one into node_modules if needed)
python3 views.py                                   # writes views.json
node drive.mjs views.json                          # beauty, background and id renders into out/
REPO=/path/to/mblex-study-guide python3 proc.py    # webp plates + regions.json
REPO=/path/to/mblex-study-guide python3 plates.py  # writes the nerve plates into plates.json
python3 overlay.py nrv-arm-front                   # optional: out/<id>-ov.png shows outlines and anchors for checking
```

`views.py` sets each view: camera direction and up vector in model coordinates (x: body's left, y: posterior, z: up, millimetres), the faded background (bones) and the selectable foreground (nervous system), tube radius, crop box, and clipping (the cranial nerves on the brain underside are cut to stumps within 14 mm of the brainstem; the midline view is cut at x = 0). `proc.py` sets the minimum visible size for a structure to be selectable on each plate, the growth margin, and which structures the two whole-body plates offer.
