### Changed
- Atlas nerve plates are now realistic renders of a 3D anatomy model (Z-Anatomy, CC BY-SA 4.0, built on BodyParts3D) instead of the old mix of diagrams and Gray's Anatomy engravings: whole body front and back, brain from the side, underside and midline, head and neck, brachial plexus, arm front and back, lumbar plexus, hip and thigh, leg and foot from behind and in front, and the spinal cord with the sympathetic trunk.
- Nerves and brain parts are selected by tapping the structure itself: each hotspot follows the nerve's own path (including its named branches), never overlaps a neighbour, and is widened a little into empty space so thin nerves are easy to tap. Labels sit in side columns with leader lines.
- Nerve facts checked against StatPearls: radial nerve roots (C5 to T1), musculocutaneous (C5 to C7, continues as the lateral antebrachial cutaneous nerve), suprascapular (upper trunk, C5 and C6), where each cranial nerve leaves the brainstem, the accessory nerve's spinal origin (C1 to C5), and skin supply of the superficial and deep fibular nerves.
- Prompts on nerve plates say "structure" instead of "bone".

### Added
- Six nerves shown on the new plates: genitofemoral, lateral femoral cutaneous, saphenous, sural, posterior femoral cutaneous and pudendal (all cite StatPearls).
- `scripts/nerve_render/`: reproducible renderer for the nerve plates and their outlines, with the name-to-atlas mapping used for every label.

### Removed
- The eight old nerve plate images. The model has no phrenic nerve, cervical plexus, inferior gluteal, subcostal or thoracoabdominal nerves and doesn't show the lumbar and sacral plexuses apart from their branches, so those (and the autonomic nervous system as a whole) no longer have a marker; they still appear in the nerve list.
