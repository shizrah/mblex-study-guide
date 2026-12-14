# Offline, install and updates

The live site (https://shizrah.github.io/shizrah_dev/mblex-study-guide/) is a progressive web app (PWA): it can be installed to a phone's home screen or a computer's app list and opened with no signal.

## Files

| File | What it does |
|---|---|
| `sw.js` | Service worker. `scripts/build.py` stamps `VERSION` with the commit, so each deploy replaces the worker and deletes the old saved copy. |
| `manifest.webmanifest` | App name, colours and icons for installs. |
| `icons/` | App icons, drawn by `scripts/make_icons.mjs` (original artwork). |
| `assets/js/pwa.js` | Registers the worker, shows the offline/installed status in the footer, the **Install app** button (Chrome, Edge, Android) and the update bar. |

`scripts/build.py` copies `sw.js`, the manifest and the icons into `dist/`; `scripts/deploy_site.py` copies them next to the page on the site.

The live site uses its own build variant, `dist/site/`: the same page, but the pictures (everything under `data/images/`) stay separate files instead of being inlined as base64, plus `assets.json` listing them. That cuts the page a phone downloads before it can show anything from about 2.4 MB to about 0.6 MB (compressed). Since Dec 14, 2026 the diagrams leave the page too: each one is `data/diagrams/<id>.js` (a one-line `MBLEX_DG(id, svg)` script, so it also loads from disk), fetched when its placeholder nears the screen; the page carries only each diagram's shape, labels and flags. Only `path-endangerment` stays inline because the body map reads it at start (`EAGER` in `scripts/build.py`). That takes the compressed page from about 700 KB to about 385 KB. Diagram scripts are listed in `assets.json` and cached like pictures. `sw.js` keeps the pictures (and diagram scripts) in their own cache (`mblex-img`) that survives new versions, serves them from it and revalidates in the background, and once the page has loaded `pwa.js` asks it to fetch any it doesn't have, so the whole guide still works offline. The single file `dist/mblex-study-guide.html` still inlines everything, for the artifact and for opening from disk. `pwa.js` does nothing when the page is opened from disk or inside another page (a Claude artifact), so the single-file build behaves as before.

## How updates reach you

Freshness wins over speed, so a new deploy is never hidden behind an old copy:

1. **Network first.** Every visit asks the server for the page (a cheap "not modified" check when nothing changed). The saved copy is used only when the network fails, or takes more than 4 seconds to answer.
2. **Update bar.** The page knows the commit it was built from (`<meta name="mblex-build">`); the site's `deploy.json` names the commit being served. If the site is newer, a bar says *A newer version of the guide is ready* with **Reload**, which waits for the network instead of using the saved copy. Progress is kept: it lives in the browser's localStorage, which a reload doesn't touch.
3. **New worker on every deploy.** The worker activates at once (no "close every tab first"), and an installed app left open checks again when it comes back to the front after 30 minutes.

`deploy.json` and the agent dashboard (`agents/`) are never served from the saved copy.

## Installing

- **Android / Chrome / Edge:** the footer shows **Install app**, or use the browser menu's *Install app* / *Add to Home screen*.
- **iPhone / iPad (Safari):** Share, then *Add to Home Screen*.

## Troubleshooting

- *Stuck on an old version:* press **Reload** on the update bar, or reload the page while online. As a last resort, in Chrome: Settings, Privacy and security, Site settings, find shizrah.github.io, *Delete data*. That also deletes progress on that device unless Drive sync is on, so sync first.
- *Read aloud is silent:* it uses the device's own voices. On iPhone, the ring/silent switch can mute it; on a phone, keep the screen on while listening, because most phones pause speech when the screen locks.
