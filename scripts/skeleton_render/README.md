# Skeleton plate renderer

Makes the atlas skeleton plates (`data/images/bodyparts3d/*.webp`) and their bone outlines (`regions` and `markers` in `data/atlas/plates.json`) from the BodyParts3D 3D model. Run it only to change a view; the app never runs it.

**Model licence:** BodyParts3D, © The Database Center for Life Science, CC BY-SA 2.1 Japan (release 3.0, STL copy in the [Kevin-Mattheus-Moerman/BodyParts3D](https://github.com/Kevin-Mattheus-Moerman/BodyParts3D) mirror, pinned by SHA-256 in `inputs.json`; mesh selection follows [organui/skeleton-3d](https://github.com/organui/skeleton-3d)). The rendered images are adaptations and stay under CC BY-SA 2.1 Japan.

## How labels are kept accurate

Every mesh carries its Foundational Model of Anatomy (FMA) name from the BodyParts3D parts list (`structs.json`: `el` is the FMA id, `name` the FMA name, `bone` our `bone-*` id, `side` the body side). A second render paints each mesh in a unique flat colour, so every pixel of the plate is known to belong to one named bone. Outlines are traced from that map, which is why hotspots follow each bone's real shape and never overlap, and each label anchor sits inside its own bone. Costal cartilage, discs and sesamoids are drawn but not selectable. The model has no coccyx or ear ossicles.

## Run

Needs Node with Playwright (Chromium), and Python with `numpy`, `pillow` and `opencv-python-headless`.

```bash
WORK=/tmp/skeleton-render; mkdir -p $WORK && cp scripts/skeleton_render/* $WORK && cd $WORK
python3 fetch.py                      # about 105 MB of STL, checksummed
npm init -y && npm i three@0.170.0    # plus playwright (link the global one into node_modules if needed)
mkdir -p out && node drive.mjs views.json   # beauty + id renders into out/
REPO=/path/to/mblex-study-guide python3 proc.py     # webp plates + regions.json
REPO=/path/to/mblex-study-guide python3 plates.py   # writes the bone plates into plates.json
```

`views.json` sets each view: camera direction and up vector in BodyParts3D coordinates (x: body's left, y: posterior, z: up, millimetres), the meshes shown and framed, image width, and `jaw` (degrees to close the open mandible of the source model). `proc.py` sets which bones are selectable on each plate (a minimum visible area, plus bones left out because they are hidden or too small at that scale).

## 360 turntable frames

`drive2.mjs` (with `page.html`'s `fixed` camera option and `window.bounds`) renders 12 frames, 30 degrees apart, at 640 px wide with one fixed frame so they line up; `proc2.py` writes `skel-rNNN.webp` and the outlines. The frames are added to `plates.json` with a `spin` key.
