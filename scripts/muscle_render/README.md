# Deep-muscle plate renderer

Makes the atlas plates that show deep muscles (`mus-deep-back`, `mus-forearm-deep`, `mus-hip-deep` and the others) plus two bone plates for structures the BodyParts3D skeleton lacks (`bone-pelvis-back` for the coccyx, `bone-ossicles` for the malleus, incus and stapes). Images go to `data/images/zanatomy/<plate id>.webp`; outlines and label anchors go into `data/atlas/plates.json`. The app never runs this.

It is the nerve renderer (`scripts/nerve_render/`) pointed at muscles: same model, same three.js page, same outline tracing. Muscles are drawn over faded bones; muscles that would hide the target layer are simply left out of a view (for example the gluteus maximus and medius on the deep hip view).

**Model licence:** [Z-Anatomy](https://github.com/Z-Anatomy/Models-of-human-anatomy) (Gauthier Kervyn and Marcin Zielinski), CC BY-SA 4.0, building on BodyParts3D (© The Database Center for Life Science, CC BY-SA 2.1 Japan). The renders are shared under CC BY-SA 4.0.

## How labels are kept accurate

Each model object carries its Terminologia Anatomica name (`Inferior head of lateral pterygoid muscle.r`). `musmap.py` maps each name to one atlas id (`mus-*`); parts and heads of a muscle go to that muscle (the three scalenes to `mus-scalenes`, iliocostalis, longissimus and spinalis to `mus-erector-spinae`). Names with no atlas entry (extensor indicis, flexor digiti minimi) are drawn but not selectable. Outlines are traced from a flat-colour ID render, so a hotspot can only ever cover the muscle it names. Run `REPO=... python3 musmap.py` to check every atlas muscle has a model object.

## Run

Needs Python 3.11 with `bpy` 4.2 for the export, Node with Playwright, and Python with `numpy`, `scipy`, `pillow` and `opencv-python-headless`.

```bash
WORK=/tmp/muscle-render; mkdir -p $WORK && cp scripts/muscle_render/* $WORK && cd $WORK
python3 fetch.py                                    # Z-Anatomy/Startup.blend, checksummed
uv venv -p 3.11 bl && uv pip install -p bl/bin/python bpy==4.2.0 numpy
bl/bin/python export.py                             # geo/stl/*.stl + geo/meta.json
npm init -y && npm i three@0.170.0                  # link the global playwright into node_modules if needed
python3 views.py                                    # views.json
node drive.mjs views.json                           # renders into out/
REPO=/path/to/mblex-study-guide python3 proc.py     # webp plates + regions.json
REPO=/path/to/mblex-study-guide python3 plates.py   # writes these plates into plates.json
REPO=/path/to/mblex-study-guide python3 overlay.py mus-hip-deep   # optional check image out/<id>-ov.png
```

Camera directions use model coordinates (x: body's left, y: posterior, z: up, millimetres). `proc.py` keeps a muscle selectable on a plate only if at least 50 of its pixels are visible (30 for bones).
