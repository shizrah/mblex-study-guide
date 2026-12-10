### Added
- Accessibility scan in the smoke test: with `axe-core` installed (CI installs it), every view the smoke test visits is scanned against WCAG 2.2 A/AA, and serious or critical violations fail the run.
- Image and page size budgets (`scripts/check_images.py`, run in CI): warns when an SVG passes 500 KB or a raster image 250 KB, fails over 1.5 MB / 1 MB, and watches the built guide (warn 8 MB, fail 15 MB). `--fix` shrinks files in place (SVG clean-up and coordinate rounding, PNG recompression, JPEG/WebP re-encode).

### Fixed
- White text on the gold (professional practice) and orange (kinesiology) pressed buttons and body-map tags was below 4.5:1 contrast; those backgrounds are now darkened.
- Diagrams in label-quiz, drag and Find it modes no longer use an `img` role around focusable markers, so screen readers can reach the markers.
