### Added
- Diagrams with looping animation get a **Pause motion** button that freezes the art in place (and Resume motion to restart it). Step-by-step diagrams' controls now read **Play steps** / **Pause steps** so the two kinds of playback aren't confused.
- A **Reduce motion** checkbox in the header. It starts from the device's system setting, is saved on this device only (`mblex-motion-v1`, not synced), and when on stops every animation and transition, hides the Pause motion buttons, and turns off eased zoom and smooth scrolling.

### Changed
- The smoke test checks Pause motion, Play steps and the Reduce motion toggle, with accessibility scans of both states.
