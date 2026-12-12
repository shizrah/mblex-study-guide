/*
 * Views: the page is split into six views (Today, Study, Practice, Atlas, Progress, Plan) shown one
 * at a time, with a tab bar on wide screens and a bottom bar on phones (styles.css .views).
 * The address is #/<view>, so the back button and bookmarks work. Older links to an element id
 * (#dayplan, #topic-...) still work: the view that holds the element opens and it scrolls into view.
 *
 * Other scripts call window.MBLEX_VIEWS.reveal(el) before scrolling to something that may sit in a
 * hidden view (search results, atlas links, "start the mock exam" on Today). The Atlas view has two
 * panes, By structure (atlas.js) and By body region (bodymap.js); reveal() switches panes too.
 */
(() => {
const VIEWS = ['today', 'study', 'practice', 'atlas', 'progress', 'plan'];
const bar = document.getElementById('views'); if (!bar) return;
const sec = {}; document.querySelectorAll('[data-view]').forEach(s => { sec[s.dataset.view] = s; });
const panes = [...document.querySelectorAll('[data-atlas-pane]')], paneBtns = [...document.querySelectorAll('.at-sw [data-pane]')];
let cur = null;
const calm = () => (window.MBLEX_APP?.calm ? window.MBLEX_APP.calm() : matchMedia('(prefers-reduced-motion: reduce)').matches);

// laptop: if the reader has scrolled past the bar, bring the new view's top back up to it.
// phone (bar fixed at the bottom): open the new view at its top, past the header but with the
// (compact) search bar still showing above it, so search stays one tap away on every view.
const main = document.getElementById('main'), find = document.querySelector('.band.find') || main;
const toTop = () => { const fixed = getComputedStyle(bar).position === 'fixed';
  const y = fixed ? find.getBoundingClientRect().top + scrollY : bar.getBoundingClientRect().top + scrollY;
  if (fixed || scrollY > y) scrollTo({ top: y, behavior: 'auto' }); };

const atlasProg = () => { const el = document.getElementById('atlas-prog'), A = window.MBLEX_ATLAS;
  if (el) el.innerHTML = A?.progress ? A.progress() : '<p class="mut">The atlas is still loading.</p>'; };

const show = (v, opts = {}) => {
  if (!sec[v]) v = 'today';
  if (v !== cur) {
    VIEWS.forEach(n => { if (sec[n]) sec[n].hidden = n !== v; });
    bar.querySelectorAll('a[data-v]').forEach(a => { if (a.dataset.v === v) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current'); });
    cur = v; document.documentElement.dataset.on = v;
    if (opts.scroll !== false) toTop();
  }
  if (v === 'progress') atlasProg();
  if (opts.hash !== false && location.hash !== '#/' + v) history.pushState(null, '', '#/' + v);
  document.dispatchEvent(new CustomEvent('mblex:view', { detail: v }));
};

const pane = p => {
  panes.forEach(x => { x.hidden = x.dataset.atlasPane !== p; });
  paneBtns.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.pane === p)));
};
paneBtns.forEach(b => b.addEventListener('click', () => pane(b.dataset.pane)));

// open whatever view (and atlas pane) holds el, without scrolling: the caller scrolls to el itself
const reveal = el => {
  if (!el) return;
  const p = el.closest?.('[data-atlas-pane]'); if (p && p.hidden) pane(p.dataset.atlasPane);
  const s = el.closest?.('[data-view]'); if (s) show(s.dataset.view, { scroll: false });
};

const fromHash = () => {
  const h = decodeURIComponent(location.hash.slice(1));
  if (h.startsWith('/')) { show(h.slice(1), { hash: false }); return; }
  const el = h && document.getElementById(h);
  if (el && el.closest('[data-view]')) { reveal(el); el.scrollIntoView({ block: 'start', behavior: calm() ? 'auto' : 'smooth' }); return; }
  show('today', { hash: false, scroll: false });
};
addEventListener('hashchange', fromHash);
addEventListener('popstate', fromHash);
bar.addEventListener('click', e => { const a = e.target.closest('a[data-v]'); if (!a) return; e.preventDefault(); show(a.dataset.v); });
document.addEventListener('mblex:progress', () => { if (cur === 'progress') atlasProg(); });

window.MBLEX_VIEWS = { show: v => show(v), reveal, pane, current: () => cur };
fromHash();
})();
