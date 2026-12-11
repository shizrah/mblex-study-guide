### Changed
- Live site loads about 4x less before first paint: the site build (`dist/site/`) ships pictures as separate files instead of inlined base64 (compressed page 2.4 MB to 0.6 MB). Lighthouse on a throttled phone: performance 53 to 72, first paint 13.5 s to 4.6 s; desktop 74 to 97. The single-file build is unchanged.
- Service worker keeps pictures in a long-lived cache and fetches the rest after the page loads, so the guide still works fully offline.
- Google sign-in script for Drive sync loads after the page instead of during it (right away if sync is on).
- Smaller layout shift on load (main area reserves the screen height); preconnect to the font host.
- CI smoke-tests the live-site variant too.
