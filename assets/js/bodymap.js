/*
 * Interactive body map: the atlas's realistic front and back muscle plates, split into body regions.
 * Tap (or Tab + Enter) a region to see the muscles marked there, the endangerment sites inside it,
 * and flashcards from every area that mention the region or its muscles.
 * Nothing here is new content: muscles come from data/atlas (with their sources), endangerment sites
 * from the path-endangerment diagram (same plates, so its zones map straight across), cards from data/areas.
 * Region outlines are percent-of-image polygons drawn for these two plates. Saved state: last region and
 * which regions were explored, under its own localStorage key.
 */
(async () => {
const root = document.getElementById('bodymap');
if (!root) return;
const esc = t => String(t ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

async function load() {
  const get = (p, text) => fetch(p).then(r => { if (!r.ok) throw new Error(`${p}: ${r.status}`); return text ? r.text() : r.json(); });
  let main = window.MBLEX_DATA, atlas = window.MBLEX_ATLAS_DATA;
  if (!main) {
    const idx = await get('data/areas.json');
    const areas = await Promise.all(idx.areas.map(async a => ({ ...a, ...(await get('data/' + a.file)) })));
    const reg = await get('data/diagrams.json'), d = reg.diagrams.find(x => x.id === 'path-endangerment');
    main = { areas, diagrams: d ? [{ ...d, svg: await get('data/' + d.file, true) }] : [] };
  }
  if (window.MBLEX_ATLAS_LOAD) atlas = await window.MBLEX_ATLAS_LOAD(); // atlas.js: loads the plates once for both
  if (!atlas) {
    const idx = await get('data/atlas/index.json');
    const systems = await Promise.all(idx.systems.map(async s => ({ ...s, ...(await get('data/atlas/' + s.file)) })));
    atlas = { systems, plates: (await get('data/atlas/plates.json')).plates };
  }
  return { main, atlas };
}
// wait until the "By body region" pane is first shown: its two plates are pictures most visits never need
const pane = root.closest('[data-atlas-pane]');
const shown = () => window.MBLEX_VIEWS?.current?.() === 'atlas' && !(pane && pane.hidden);
await new Promise(res => {
  if (shown()) return res();
  const h = () => { if (!shown()) return; ['mblex:view', 'mblex:pane'].forEach(t => document.removeEventListener(t, h)); res(); };
  ['mblex:view', 'mblex:pane'].forEach(t => document.addEventListener(t, h));
});
let M;
try { M = await load(); } catch (e) { root.innerHTML = `<p class="mut">The body map couldn't load (${esc(e.message)}). Run a local server or open the built file.</p>`; return; }

const live = x => x.status !== 'retired';
const musSys = M.atlas.systems.find(s => s.id === 'muscles');
const MUS = {}; (musSys?.items || []).filter(live).forEach(x => { MUS[x.id] = x; });
const PLATE = { front: M.atlas.plates.find(p => p.id === 'mus-front'), back: M.atlas.plates.find(p => p.id === 'mus-back') };
if (!PLATE.front || !PLATE.back) { root.innerHTML = '<p class="mut">The body map needs the atlas muscle plates.</p>'; return; }

// regions: [id, view, name, polygons (x, y in percent of the plate image), extra words for finding flashcards]
const mir = ps => ps.map(([x, y]) => [100 - x, y]);
const ARM = ['arm', 'arms', 'upper arm', 'humerus', 'elbow'], HAND = ['forearm', 'wrist', 'wrists', 'hand', 'hands', 'carpal', 'finger', 'fingers', 'thumb', 'palm'];
const FOOT = ['foot', 'feet', 'ankle', 'ankles', 'toe', 'toes', 'heel', 'plantar', 'arch'];
const fSh = [[26, 17], [36, 17], [34, 22], [33, 26], [27, 26], [24, 23]], fUa = [[24, 23], [27, 26], [33, 26], [32, 31], [30, 36], [22, 36], [20, 32], [22, 27]];
const fFa = [[22, 36], [30, 36], [25, 44], [20, 49], [21, 57], [9, 57], [7, 51], [13, 46], [17, 40]];
const REG = [
  ['f-head', 'front', 'Head and face', [[[42, 1], [58, 1], [59, 8], [56, 13], [44, 13], [41, 8]]], ['head', 'face', 'facial', 'scalp', 'jaw', 'temporomandibular', 'TMJ', 'forehead', 'sinus', 'sinuses']],
  ['f-neck', 'front', 'Neck (front)', [[[44, 13], [56, 13], [60, 17.5], [40, 17.5]]], ['neck', 'cervical', 'throat', 'carotid', 'jugular']],
  ['f-shoulder', 'front', 'Shoulder', [fSh, mir(fSh)], ['shoulder', 'shoulders', 'glenohumeral', 'rotator cuff', 'clavicle', 'acromion']],
  ['f-chest', 'front', 'Chest and axilla', [[[36, 17], [64, 17], [66, 22], [67, 26], [64, 31], [36, 31], [33, 26], [34, 22]]], ['chest', 'thorax', 'thoracic', 'sternum', 'rib', 'ribs', 'rib cage', 'breast', 'axilla', 'armpit', 'xiphoid', 'pectoral']],
  ['f-arm', 'front', 'Upper arm and elbow', [fUa, mir(fUa)], ARM.concat(['antecubital', 'biceps'])],
  ['f-hand', 'front', 'Forearm and hand', [fFa, mir(fFa)], HAND],
  ['f-abdomen', 'front', 'Abdomen', [[[36, 31], [64, 31], [64, 40], [62, 44], [38, 44], [36, 40]]], ['abdomen', 'abdominal', 'belly', 'navel', 'umbilicus', 'digestion', 'constipation']],
  ['f-hip', 'front', 'Hip and groin', [[[36, 40], [38, 44], [62, 44], [64, 40], [66, 48], [60, 52], [40, 52], [34, 48]]], ['hip', 'hips', 'groin', 'pelvis', 'pelvic', 'inguinal', 'femoral triangle', 'iliac']],
  ['f-thigh', 'front', 'Thigh (front)', [[[34, 48], [40, 52], [60, 52], [66, 48], [66, 58], [63, 64], [37, 64], [34, 58]]], ['thigh', 'thighs', 'femur', 'quadriceps', 'adductor', 'adductors']],
  ['f-leg', 'front', 'Knee and lower leg', [[[37, 64], [63, 64], [61, 86], [39, 86], [35, 74]]], ['knee', 'knees', 'leg', 'legs', 'lower leg', 'shin', 'tibia', 'patella', 'varicose']],
  ['f-foot', 'front', 'Ankle and foot', [[[39, 86], [61, 86], [64, 100], [36, 100]]], FOOT],
  ['b-neck', 'back', 'Back of the head and neck', [[[38, 0], [52, 0], [53, 6], [56, 11], [45, 11], [34, 11], [38, 6]]], ['neck', 'cervical', 'occipital', 'suboccipital', 'skull', 'scalp']],
  ['b-shoulder', 'back', 'Shoulder (back)', [[[25, 11], [34, 11], [32, 17], [30, 19], [22, 19], [23, 14]], [[56, 11], [65, 11], [67, 14], [68, 19], [60, 19], [58, 17]]], ['shoulder', 'shoulders', 'rotator cuff', 'scapula', 'scapulae', 'shoulder blade']],
  ['b-upper', 'back', 'Upper back', [[[34, 11], [45, 11], [56, 11], [58, 17], [56, 26], [34, 26], [32, 17]]], ['upper back', 'back', 'scapula', 'shoulder blade', 'thoracic', 'kyphosis', 'spine', 'spinal', 'vertebrae']],
  ['b-arm', 'back', 'Upper arm and elbow (back)', [[[22, 19], [30, 19], [28, 24], [24, 28], [19, 26]], [[60, 19], [68, 19], [73, 25], [71, 29], [66, 28], [62, 24]]], ARM.concat(['olecranon', 'triceps', 'ulnar nerve', 'cubital'])],
  ['b-hand', 'back', 'Forearm and hand (back)', [[[19, 26], [24, 28], [14, 40], [10, 49], [2, 49], [2, 42], [10, 37]], [[71, 29], [73, 25], [80, 35], [90, 42], [93, 47], [84, 51], [80, 43]]], HAND],
  ['b-low', 'back', 'Low back', [[[34, 26], [56, 26], [57, 36], [33, 36]]], ['low back', 'lower back', 'back pain', 'lumbar', 'kidney', 'kidneys', 'lordosis', 'spine', 'spinal']],
  ['b-glute', 'back', 'Buttock and hip (back)', [[[33, 36], [57, 36], [58, 46], [32, 46]]], ['hip', 'hips', 'buttock', 'buttocks', 'gluteal', 'sacrum', 'sacral', 'sacroiliac', 'sciatic', 'sciatica']],
  ['b-thigh', 'back', 'Back of the thigh', [[[32, 46], [58, 46], [56, 60], [33, 60]]], ['hamstring', 'hamstrings', 'thigh', 'thighs', 'sciatic']],
  ['b-calf', 'back', 'Back of the knee and calf', [[[33, 60], [56, 60], [54, 82], [35, 82]]], ['knee', 'knees', 'popliteal', 'calf', 'calves', 'leg', 'legs', 'varicose', 'DVT', 'deep vein', 'thrombosis']],
  ['b-foot', 'back', 'Heel and foot (back)', [[[35, 82], [55, 82], [56, 100], [34, 100]]], FOOT.concat(['achilles', 'calcaneal'])]
].map(([id, view, name, polys, words]) => ({ id, view, name, polys, words }));

const inPoly = (x, y, ps) => { let c = false; for (let i = 0, j = ps.length - 1; i < ps.length; j = i++) { const [xi, yi] = ps[i], [xj, yj] = ps[j]; if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) c = !c; } return c; };
const inReg = (r, x, y) => r.polys.some(ps => inPoly(x, y, ps));

// muscles per region, from the plate markers
REG.forEach(r => {
  const p = PLATE[r.view];
  r.mus = Object.entries(p.markers || {}).filter(([id, pts]) => MUS[id] && pts.some(([x, y]) => inReg(r, x, y))).map(([id]) => MUS[id]);
});

// endangerment sites: the path-endangerment diagram draws its zones (<path class="reg" data-for>) on these
// same two plate images, so convert each zone to percent of its image and keep the ones inside a region.
const SITES = [];
const ed = (M.main.diagrams || []).find(d => d.id === 'path-endangerment');
if (ed) {
  const doc = new DOMParser().parseFromString(ed.svg, 'image/svg+xml');
  // in the built file hrefs are data: URIs, so fall back to order (the diagram draws the front plate first)
  const imgs = [...doc.querySelectorAll('image')].map((i, k) => {
    const h = i.getAttribute('href') || i.getAttribute('xlink:href') || '';
    return { view: /muscles-back/.test(h) ? 'back' : /muscles-front/.test(h) ? 'front' : k ? 'back' : 'front', x: +i.getAttribute('x'), y: +i.getAttribute('y'), w: +i.getAttribute('width'), h: +i.getAttribute('height') };
  });
  doc.querySelectorAll('path.reg[data-for]').forEach(p => {
    const m = /M\s*([\d.]+)[ ,]([\d.]+)\s*a\s*([\d.]+)[ ,]([\d.]+)/i.exec(p.getAttribute('d') || ''); if (!m) return;
    const cx = +m[1] + +m[3], cy = +m[2], rx = +m[3], ry = +m[4];
    const im = imgs.find(i => cx >= i.x && cx <= i.x + i.w && cy >= i.y && cy <= i.y + i.h); if (!im) return;
    SITES.push({ name: p.getAttribute('data-for'), view: im.view, x: (cx - im.x) / im.w * 100, y: (cy - im.y) / im.h * 100, rx: rx / im.w * 100, ry: ry / im.h * 100 });
  });
}
REG.forEach(r => { r.sites = SITES.filter(s => s.view === r.view && inReg(r, s.x, s.y)); });

// flashcards from every area that mention a region word, one of its muscles or one of its sites
const AREAS = M.main.areas.map(a => ({ id: a.id, name: a.short || a.name, color: a.color, cards: (a.flashcards || []).filter(live) }));
const rx = w => new RegExp(`(^|[^a-z])${w.toLowerCase().replace(/[.*+?^${}()|[\]\\]/g, '\\$&').replace(/\s+/g, '[\\s-]+')}(?=$|[^a-z])`, 'i');
REG.forEach(r => {
  const strong = r.mus.flatMap(x => [x.name, ...(x.aka || [])]).concat(r.sites.map(s => s.name.replace(/\s*\(.*\)$/, '')));
  const tests = strong.map(w => [rx(w), 3]).concat(r.words.map(w => [rx(w), 1]));
  if (r.sites.length) tests.push([/endangerment/i, 1]);
  r.cards = AREAS.flatMap(a => a.cards.map(k => { const t = `${k.front} ${k.back}`; return { a, k, s: tests.reduce((n, [re, w]) => n + (re.test(t) ? w : 0), 0) }; }))
    .filter(x => x.s > 0).sort((p, q) => q.s - p.s || p.k.id.localeCompare(q.k.id));
});

// saved state
const K = 'mblex-bodymap-v1';
let S = {}; try { S = JSON.parse(localStorage.getItem(K)) || {}; } catch (e) { S = {}; }
S.seen = S.seen || {};
const save = () => { try { localStorage.setItem(K, JSON.stringify(S)); } catch (e) { window.MBLEX_SAVEFAIL?.(e); } };
let cur = REG.find(r => r.id === S.last) || null, more = false;

const pts = (p, ps) => ps.map(([x, y]) => `${(x / 100 * p.width).toFixed(1)},${(y / 100 * p.height).toFixed(1)}`).join(' ');
const figure = view => {
  const p = PLATE[view], W = p.width, H = p.height;
  const regs = REG.filter(r => r.view === view).map(r => `<g class="bm-r${cur === r ? ' on' : ''}${S.seen[r.id] ? ' seen' : ''}" data-r="${r.id}" tabindex="0" role="button" aria-pressed="${cur === r}" aria-label="${esc(r.name)}: ${r.mus.length} muscles${r.sites.length ? `, ${r.sites.length} endangerment site${r.sites.length > 1 ? 's' : ''}` : ''}">${r.polys.map(ps => `<polygon points="${pts(p, ps)}"/>`).join('')}</g>`).join('');
  const sites = SITES.map((s, k) => s.view !== view ? '' : `<ellipse class="bm-s${cur && cur.sites.includes(s) ? ' on' : ''}" data-s="${k}" cx="${(s.x / 100 * W).toFixed(1)}" cy="${(s.y / 100 * H).toFixed(1)}" rx="${(s.rx / 100 * W).toFixed(1)}" ry="${(s.ry / 100 * H).toFixed(1)}"><title>${esc(s.name)}</title></ellipse>`).join('');
  return `<figure class="dg bm-fig" data-dg="bodymap-${view}"><svg viewBox="0 0 ${W} ${H}" role="group" aria-label="${esc(p.alt)} Body regions you can select."><image href="${esc(p.image)}" width="${W}" height="${H}"/>${regs}<g class="bm-sites" aria-hidden="true">${sites}</g></svg><figcaption><strong>${view === 'front' ? 'Front' : 'Back'}</strong>${/^Rendered for this guide/.test(p.credit || '') ? '' : ` · <span class="mut">${esc(p.credit)}</span>`}</figcaption></figure>`;
};
const info = () => {
  if (!cur) return `<p class="q">Tap a region of the body</p><p class="mut">Pick any part of the front or back figure, or a region from the list. Tap it again, tap an empty spot or press Esc to unselect. You'll see the muscles marked there in the atlas, any endangerment sites (red dashed zones), and flashcards that mention it.</p>`;
  const r = cur, cards = more ? r.cards : r.cards.slice(0, 6);
  const mus = r.mus.length ? `<ul class="bm-mus">${r.mus.map(x => `<li><details><summary>${esc(x.name)}</summary><dl>${[['Action', x.action], ['Origin', x.origin], ['Insertion', x.insertion], ['Innervation', x.innervation]].filter(([, v]) => v).map(([l, v]) => `<dt>${l}</dt><dd>${esc(v)}</dd>`).join('')}</dl></details></li>`).join('')}</ul>` : '<p class="mut">No atlas muscles are marked in this region on this view.</p>';
  const sites = r.sites.length ? `<ul class="bm-site">${r.sites.map(s => `<li>${esc(s.name)}</li>`).join('')}</ul><p class="mut">See Pathology &gt; Diagrams for the endangerment-site plate, and the flashcards below for how to work near them.</p>` : '<p class="mut">No endangerment sites are marked in this region.</p>';
  const kc = r.cards.length ? `<ul class="bm-cards">${cards.map(({ a, k }) => `<li style="--c:${esc(a.color)}"><details><summary><span class="bm-tag">${esc(a.name)}</span> ${esc(k.front)}</summary><p>${esc(k.back)}</p></details></li>`).join('')}</ul>${r.cards.length > 6 ? `<div class="row"><button class="btn" data-bm="more">${more ? 'Show fewer' : `Show all ${r.cards.length}`}</button></div>` : ''}` : '<p class="mut">No flashcards mention this region yet.</p>';
  return `<div class="at-ch"><h3>${esc(r.name)}</h3><button class="at-x" data-bm="clear" aria-label="Clear selected region" title="Clear selection (Esc)"><span aria-hidden="true">&times;</span></button></div><p class="mut">${r.view === 'front' ? 'Front' : 'Back'} view · ${r.mus.length} muscle${r.mus.length === 1 ? '' : 's'} · ${r.sites.length} endangerment site${r.sites.length === 1 ? '' : 's'} · ${r.cards.length} flashcard${r.cards.length === 1 ? '' : 's'}</p>
  <h4>Endangerment sites</h4>${sites}<h4>Muscles</h4>${mus}<h4>Related flashcards</h4>${kc}`;
};
const list = () => `<div class="bm-list" role="group" aria-label="Body regions">${['front', 'back'].map(v => `<div class="tabs"><span class="mut bm-lv">${v === 'front' ? 'Front' : 'Back'}</span>${REG.filter(r => r.view === v).map(r => `<button class="btn" data-r="${r.id}" aria-pressed="${cur === r}">${esc(r.name.replace(/ \((front|back)\)$/, ''))}${S.seen[r.id] ? ' <span aria-hidden="true">✓</span>' : ''}</button>`).join('')}</div>`).join('')}</div>`;
const progress = () => { const n = REG.filter(r => S.seen[r.id]).length; return `${n} of ${REG.length} regions explored`; };

// keep the figures (and their zoom) in place; re-render only what changes
root.innerHTML = `<div class="bm"><div class="bm-figs">${figure('front')}${figure('back')}</div><div class="bm-info" aria-live="polite"></div></div><p class="mut bm-prog"></p>${list()}`;
const paint = () => {
  root.querySelectorAll('.bm-r').forEach(g => { const on = cur?.id === g.dataset.r; g.classList.toggle('on', on); g.classList.toggle('seen', !!S.seen[g.dataset.r]); g.setAttribute('aria-pressed', on); });
  root.querySelectorAll('.bm-s').forEach(e => e.classList.toggle('on', !!cur?.sites.includes(SITES[+e.dataset.s])));
  root.querySelector('.bm-info').innerHTML = info();
  root.querySelector('.bm-prog').textContent = progress();
  root.querySelector('.bm-list').outerHTML = list();
};
// unselect: tap the region again, tap an empty spot on a figure, the × button or Esc; focus returns to the region's outline
const clear = () => {
  if (!cur) return; const id = cur.id; cur = null; more = false; delete S.last; save(); paint();
  root.querySelector(`g.bm-r[data-r="${id}"]`)?.focus({ preventScroll: true });
};
const choose = id => { const r = REG.find(x => x.id === id); if (!r) return; if (cur === r) { clear(); return; } cur = r; more = false; S.last = r.id; S.seen[r.id] = 1; save(); paint(); };
root.addEventListener('click', e => {
  const b = e.target.closest('[data-bm]'); if (b) { if (b.dataset.bm === 'clear') clear(); else { more = !more; paint(); } return; }
  const r = e.target.closest('[data-r]');
  if (!r && cur && e.target.closest('.bm-fig svg')) { clear(); return; } // a tap on a figure that misses every region
  if (r) { const k = r.matches('button') ? r : null; choose(r.dataset.r); if (k) root.querySelector(`.bm-list [data-r="${r.dataset.r}"]`)?.focus({ preventScroll: true }); }
});
root.addEventListener('keydown', e => { const g = e.target.closest?.('g.bm-r'); if (g && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); e.stopPropagation(); choose(g.dataset.r); root.querySelector(`g.bm-r[data-r="${g.dataset.r}"]`)?.focus({ preventScroll: true }); } });
const paneEl = root.closest('[data-atlas-pane]');
document.addEventListener('keydown', e => {
  if (e.key !== 'Escape' || e.defaultPrevented || !cur) return;
  if (window.MBLEX_VIEWS?.current?.() !== 'atlas' || paneEl?.hidden || document.querySelector('dialog[open]')) return;
  if (e.target.closest?.('input, select, textarea')) return;
  e.preventDefault(); clear();
});
paint();
})();
