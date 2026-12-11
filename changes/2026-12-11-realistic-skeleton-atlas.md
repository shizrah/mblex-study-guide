### Changed
- Atlas skeleton plates are now realistic renders of a 3D model of a real adult skeleton (BodyParts3D, CC BY-SA 2.1 Japan) instead of flat cartoon drawings: front, back, skull front and side, hand and foot.
- Bones are selected by tapping the bone itself: each hotspot is the bone's own outline, traced from the 3D model so it fits the bone, never overlaps a neighbour, and has an invisible margin so thin and small bones are easy to tap on a phone. Hover, focus, selected, right and wrong states shade the whole bone.
- "Show all labels" on skeleton plates puts names in side columns with leader lines to each bone.
- Clearer wording for the false ribs (ribs 11 and 12 are false ribs too) and the talus.

### Added
- Two new skeleton views: the base of the skull (palatine bone, vomer and occipital bone around the foramen magnum) and the spine from the side (atlas, axis, C3 to C6, C7, thoracic and lumbar vertebrae, sacrum).
- `scripts/skeleton_render/`: reproducible renderer for the skeleton plates and their bone outlines.

### Removed
- The six old skeleton drawings. The coccyx is no longer marked (the 3D model has no coccyx); it still appears in the bone list.
