/*
 * Body regions: the atlas's realistic front and back muscle plates, split into regions the way an exam
 * (and a treatment plan) thinks about the body. Pick a region, or one of the ten endangerment sites, to get:
 * the endangerment sites first (what is at risk, why), conditions and cautions for the area, what lies
 * underneath (muscles, nerves, bones; each opens in By structure), related practice questions and
 * flashcards. A drill asks which site or region is highlighted, what is at risk there, or which muscle
 * lies in it.
 * Content: muscles come from data/atlas, the site and condition text from data/atlas/regions.json (each with
 * sources), the site zones from the path-endangerment diagram (same plates, so its zones map straight across),
 * cards and questions from data/areas. Region outlines are percent-of-image polygons drawn for these two
 * plates. Saved state: last region, regions explored and drill scores, under its own localStorage key.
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
  if (window.MBLEX_ATLAS_LOAD) { atlas = await window.MBLEX_ATLAS_LOAD(); if (!atlas.regions) atlas = { ...atlas, regions: await get('data/atlas/regions.json').catch(() => null) }; } // atlas.js: loads the plates once for both
  if (!atlas) {
    const idx = await get('data/atlas/index.json');
    const systems = await Promise.all(idx.systems.map(async s => ({ ...s, ...(await get('data/atlas/' + s.file)) })));
    atlas = { systems, plates: (await get('data/atlas/plates.json')).plates, regions: await get('data/atlas/regions.json').catch(() => null) };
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
const bonSys = M.atlas.systems.find(x => x.id === 'bones'), nrvSys = M.atlas.systems.find(x => x.id === 'nerves');
const BON = {}, NRV = {}; (bonSys?.items || []).filter(live).forEach(x => { BON[x.id] = x; }); (nrvSys?.items || []).filter(live).forEach(x => { NRV[x.id] = x; });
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

// region cards: site and condition text (data/atlas/regions.json). A site's zone comes from the diagram, its text from here.
const RD = M.atlas.regions || { sites: [], regions: [] };
const RDATA = {}; (RD.regions || []).forEach(x => { RDATA[x.id] = x; });
const siteKey = n => n.toLowerCase().replace(/\s*\(.*\)$/, '').trim();
SITES.forEach(s => { s.d = (RD.sites || []).find(x => siteKey(x.name) === siteKey(s.name)) || null; });
REG.forEach(r => {
  const d = RDATA[r.id] || {};
  r.nerves = (d.nerves || []).map(id => NRV[id]).filter(Boolean);
  r.bones = (d.bones || []).map(id => BON[id]).filter(Boolean);
  r.conds = d.conditions || [];
  // a site belongs to the region its text names; fall back to where its zone falls
  r.sites = SITES.filter(s => (s.d ? s.d.region === r.id : s.view === r.view && inReg(r, s.x, s.y)));
});
const REGOF = {}; REG.forEach(r => r.sites.forEach(s => { REGOF[s.name] = r; }));
const shortName = n => n.replace(/\s*\(.*\)$/, '');

// flashcards and practice questions from every area that mention a region word, one of its muscles or one of its sites
const AREAS = M.main.areas.map(a => ({ id: a.id, name: a.short || a.name, color: a.color, cards: (a.flashcards || []).filter(live), qs: (a.questions || []).filter(live) }));
const rx = w => new RegExp(`(^|[^a-z])${w.toLowerCase().replace(/[.*+?^${}()|[\]\\]/g, '\\$&').replace(/\s+/g, '[\\s-]+')}(?=$|[^a-z])`, 'i');
REG.forEach(r => {
  const strong = r.mus.flatMap(x => [x.name, ...(x.aka || [])]).concat(r.sites.map(s => shortName(s.name)), r.conds.map(c => c.name.replace(/\s*\(.*\)$/, '')));
  const tests = strong.map(w => [rx(w), 3]).concat(r.words.map(w => [rx(w), 1]));
  if (r.sites.length) tests.push([/endangerment/i, 1]);
  const score = t => tests.reduce((n, [re, w]) => n + (re.test(t) ? w : 0), 0);
  r.cards = AREAS.flatMap(a => a.cards.map(k => ({ a, k, s: score(`${k.front} ${k.back}`) })))
    .filter(x => x.s > 0).sort((p, q) => q.s - p.s || p.k.id.localeCompare(q.k.id));
  // questions need a firmer match than cards (a stray "hip" is not enough): 3 points, so a muscle, site or condition name
  r.qs = AREAS.flatMap(a => a.qs.map(k => ({ a, k, s: score(`${k.stem} ${k.options[k.answer]} ${k.explanation || ''}`) })))
    .filter(x => x.s >= 3).sort((p, q) => q.s - p.s || p.k.id.localeCompare(q.k.id)).slice(0, 12);
});

// saved state
const K = 'mblex-bodymap-v1';
let S = {}; try { S = JSON.parse(localStorage.getItem(K)) || {}; } catch (e) { S = {}; }
S.seen = S.seen || {}; S.drill = S.drill || {};
const save = () => { try { localStorage.setItem(K, JSON.stringify(S)); } catch (e) { window.MBLEX_SAVEFAIL?.(e); } };
let cur = REG.find(r => r.id === S.last) || null, more = false, curSite = null, mode = 'explore', D = null;

const KIND = { stop: ['Do not massage', 'bad'], local: ['Avoid the area', 'warn'], refer: ['Refer first', 'warn'], caution: ['Adapt', 'info'], know: ['Know it', 'mut'] };
const pts = (p, ps) => ps.map(([x, y]) => `${(x / 100 * p.width).toFixed(1)},${(y / 100 * p.height).toFixed(1)}`).join(' ');
const figure = view => {
  const p = PLATE[view], W = p.width, H = p.height;
  const regs = REG.filter(r => r.view === view).map(r => `<g class="bm-r${cur === r ? ' on' : ''}${S.seen[r.id] ? ' seen' : ''}" data-r="${r.id}" tabindex="0" role="button" aria-pressed="${cur === r}" aria-label="${esc(r.name)}: ${r.mus.length} muscles${r.sites.length ? `, ${r.sites.length} endangerment site${r.sites.length > 1 ? 's' : ''}` : ''}">${r.polys.map(ps => `<polygon points="${pts(p, ps)}"/>`).join('')}</g>`).join('');
  const sites = SITES.map((s, k) => s.view !== view ? '' : `<ellipse class="bm-s" data-s="${k}" cx="${(s.x / 100 * W).toFixed(1)}" cy="${(s.y / 100 * H).toFixed(1)}" rx="${(s.rx / 100 * W).toFixed(1)}" ry="${(s.ry / 100 * H).toFixed(1)}"><title>${esc(s.name)}</title></ellipse>`).join('');
  return `<figure class="dg bm-fig" data-dg="bodymap-${view}" data-view="${view}"><svg viewBox="0 0 ${W} ${H}" role="group" aria-label="${esc(p.alt)} Body regions you can select."><image href="${esc(p.image)}" width="${W}" height="${H}"/>${regs}<g class="bm-sites" aria-hidden="true">${sites}</g></svg><figcaption><strong>${view === 'front' ? 'Front' : 'Back'}</strong>${/^Rendered for this guide/.test(p.credit || '') ? '' : ` · <span class="mut">${esc(p.credit)}</span>`}</figcaption></figure>`;
};
const siteBtn = s => `<button class="btn bm-sb" data-site="${SITES.indexOf(s)}" aria-pressed="${curSite === s}">${esc(shortName(s.name))}</button>`;
const sitesIntro = `<p class="mut">Careless pressure here can injure nerves, vessels, lymph nodes or fragile bone. They are not no-touch zones: use broad, flat, light pressure and avoid sharp, sustained or intrusive pressure.</p>`;
const siteCard = s => s.d ? `<li class="bm-sc${curSite === s ? ' pick' : ''}"><strong>${esc(s.name)}</strong><dl><dt>At risk</dt><dd>${esc(s.d.atRisk)}</dd><dt>Why</dt><dd>${esc(s.d.why)}</dd></dl></li>` : `<li class="bm-sc"><strong>${esc(s.name)}</strong></li>`;
const qlink = (ids, label) => ids.length ? `<div class="row"><button class="btn pri" data-bm="practice" data-n="${ids.length}">Practice ${ids.length} question${ids.length === 1 ? '' : 's'}</button>${label ? `<span class="mut">${esc(label)}</span>` : ''}</div>` : '';
const chips = (xs, kind) => `<div class="bm-chips">${xs.map(x => `<button class="btn bm-chip" data-at="${esc(x.id)}" title="Open in By structure">${esc(x.name.replace(/\s*\(.*\)$/, ''))}</button>`).join('')}</div>`;

const idle = () => {
  const done = Object.values(S.drill).reduce((n, d) => n + (d.best != null ? 1 : 0), 0);
  return `<h3>Endangerment sites</h3>${sitesIntro}<div class="bm-chips">${SITES.map(siteBtn).join('')}</div>
  <p class="q">Or tap a region of the body</p><p class="mut">Each region shows its endangerment sites first, then conditions and cautions, what lies underneath, and related questions and flashcards. Tap it again, tap an empty spot or press Esc to unselect.</p>
  <div class="row"><button class="btn pri" data-bm="drill" data-k="sites">Drill the endangerment sites</button><button class="btn" data-bm="drill" data-k="regions">Drill regions and muscles</button></div>`;
};
const info = () => {
  if (!cur) return idle();
  const r = cur, cards = more ? r.cards : r.cards.slice(0, 6), qids = r.qs.map(x => x.k.id);
  const sites = r.sites.length ? `${sitesIntro}<ul class="bm-site">${r.sites.map(siteCard).join('')}</ul>` : '<p class="mut">No endangerment site is marked in this region. The conditions below still apply.</p>';
  const conds = r.conds.length ? `<ul class="bm-cond">${r.conds.map(c => { const [l, t] = KIND[c.kind] || KIND.know; return `<li><span class="bm-k ${t}">${l}</span> <strong>${esc(c.name)}</strong><br><span>${esc(c.note)}</span></li>`; }).join('')}</ul>` : '<p class="mut">No region-specific conditions are listed. The general contraindications still apply.</p>';
  const mus = r.mus.length ? `<ul class="bm-mus">${r.mus.map(x => `<li><details><summary>${esc(x.name)}</summary><dl>${[['Action', x.action], ['Origin', x.origin], ['Insertion', x.insertion], ['Innervation', x.innervation]].filter(([, v]) => v).map(([l, v]) => `<dt>${l}</dt><dd>${esc(v)}</dd>`).join('')}</dl><div class="row"><button class="btn bm-chip" data-at="${esc(x.id)}">Open in By structure</button></div></details></li>`).join('')}</ul>` : '<p class="mut">No atlas muscles are marked in this region on this view.</p>';
  const under = `${r.nerves.length ? `<h5>Nerves</h5>${chips(r.nerves)}` : ''}${r.bones.length ? `<h5>Bones</h5>${chips(r.bones)}` : ''}`;
  const kc = r.cards.length ? `<ul class="bm-cards">${cards.map(({ a, k }) => `<li style="--c:${esc(a.color)}"><details><summary><span class="bm-tag">${esc(a.name)}</span> ${esc(k.front)}</summary><p>${esc(k.back)}</p></details></li>`).join('')}</ul>${r.cards.length > 6 ? `<div class="row"><button class="btn" data-bm="more">${more ? 'Show fewer' : `Show all ${r.cards.length}`}</button></div>` : ''}` : '<p class="mut">No flashcards mention this region yet.</p>';
  return `<div class="at-ch"><h3>${esc(r.name)}</h3><button class="at-x" data-bm="clear" aria-label="Clear selected region" title="Clear selection (Esc)"><span aria-hidden="true">&times;</span></button></div><p class="mut">${r.view === 'front' ? 'Front' : 'Back'} view · ${r.sites.length} endangerment site${r.sites.length === 1 ? '' : 's'} · ${r.conds.length} condition${r.conds.length === 1 ? '' : 's'} · ${r.mus.length} muscle${r.mus.length === 1 ? '' : 's'} · ${r.qs.length} question${r.qs.length === 1 ? '' : 's'}</p>
  <h4>Endangerment sites</h4>${sites}<h4>Conditions and cautions</h4>${conds}<h4>Underneath</h4><h5>Muscles</h5>${mus}${under}
  <h4>Practice</h4>${qlink(qids, 'Questions from every area that mention this region.')}${qids.length ? '' : '<p class="mut">No practice questions mention this region yet.</p>'}<h5>Flashcards</h5>${kc}`;
};

// drill: ten questions, then a score. Sites: name the highlighted site, or what is at risk there. Regions: name the
// highlighted region, or pick the muscle that lies in it. Wrong answers are shown with the reason.
const shuf = a => { const b = a.slice(); for (let i = b.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [b[i], b[j]] = [b[j], b[i]]; } return b; };
const pick = (arr, n, not) => shuf(arr.filter(x => !not.includes(x))).slice(0, n);
const rcentre = r => { const p = r.polys.flat(); return [p.reduce((a, q) => a + q[0], 0) / p.length, p.reduce((a, q) => a + q[1], 0) / p.length]; };
const allMus = Object.values(MUS);
const markPts = id => ['front', 'back'].flatMap(v => (PLATE[v].markers?.[id] || []).map(([x, y]) => [v, x, y]));
function makeDrill(kind) {
  const qs = [];
  if (kind === 'sites') {
    const pool = shuf(SITES.filter(s => s.d)).slice(0, 10);
    pool.forEach((s, i) => {
      const others = SITES.filter(x => x.d && x !== s);
      if (i % 2 === 0) { const o = shuf([s.name, ...pick(others.map(x => x.name), 3, [s.name])]); qs.push({ site: s, view: s.view, text: 'Which endangerment site is highlighted?', opts: o.map(shortName), ans: o.indexOf(s.name), why: `${s.name}. At risk: ${s.d.atRisk}. ${s.d.why}` }); }
      else { const o = shuf([s.d.atRisk, ...pick(others.map(x => x.d.atRisk), 3, [s.d.atRisk])]); qs.push({ site: s, view: s.view, text: 'What is at risk at the highlighted site?', opts: o, ans: o.indexOf(s.d.atRisk), why: `${s.name}: ${s.d.atRisk}. ${s.d.why}` }); }
    });
  } else {
    const pool = shuf(REG.filter(r => r.mus.length >= 2)).slice(0, 10);
    pool.forEach((r, i) => {
      if (i % 2 === 0) { const o = shuf([r, ...pick(REG.filter(x => x.view === r.view), 3, [r])]); qs.push({ reg: r, view: r.view, text: 'Which body region is highlighted?', opts: o.map(x => x.name.replace(/ \((front|back)\)$/, '')), ans: o.indexOf(r), why: `${r.name}. Muscles marked here: ${r.mus.slice(0, 6).map(x => x.name).join(', ')}${r.mus.length > 6 ? '…' : ''}.` }); }
      else {
        const [cx, cy] = rcentre(r), mine = new Set(r.mus.map(x => x.id));
        const far = allMus.filter(m => !mine.has(m.id) && markPts(m.id).length && markPts(m.id).every(([v, x, y]) => !(v === r.view && (inReg(r, x, y) || Math.hypot(x - cx, y - cy) < 24))));
        const right = shuf(r.mus)[0], o = shuf([right, ...pick(far, 3, [])]);
        qs.push({ reg: r, view: r.view, text: 'Which of these muscles lies in the highlighted region?', opts: o.map(x => x.name), ans: o.indexOf(right), why: `${right.name} is marked in ${r.name}. Other muscles here: ${r.mus.filter(x => x !== right).slice(0, 5).map(x => x.name).join(', ') || 'none marked'}.` });
      }
    });
  }
  return { kind, qs, i: 0, score: 0, got: null, missed: [] };
}
const dName = k => k === 'sites' ? 'Endangerment sites' : 'Regions and muscles';
const drillHTML = () => {
  const d = D, head = `<div class="at-ch"><h3>Drill: ${dName(d.kind)}</h3><button class="at-x" data-bm="exit" aria-label="Leave the drill" title="Leave the drill (Esc)"><span aria-hidden="true">&times;</span></button></div>`;
  if (d.i >= d.qs.length) {
    const b = S.drill[d.kind] || {}, best = Math.max(b.best ?? 0, d.score);
    return `${head}<p class="q">${d.score} of ${d.qs.length} correct</p><p class="mut">Best so far: ${best} of ${d.qs.length}.</p>${d.missed.length ? `<h4>Review</h4><ul class="bm-miss">${d.missed.map(m => `<li>${esc(m)}</li>`).join('')}</ul>` : '<p>No misses. Nice.</p>'}<div class="row"><button class="btn pri" data-bm="drill" data-k="${d.kind}">Another round</button><button class="btn" data-bm="exit">Back to the regions</button></div>`;
  }
  const q = d.qs[d.i], ans = d.got != null;
  return `${head}<p class="mut">Question ${d.i + 1} of ${d.qs.length} · ${d.score} correct</p><p class="q" id="bm-dq">${esc(q.text)}</p>
  <div class="bm-opts" role="group" aria-labelledby="bm-dq">${q.opts.map((o, k) => `<button class="btn bm-o${ans ? (k === q.ans ? ' ok' : k === d.got ? ' no' : '') : ''}" data-o="${k}"${ans ? ' disabled' : ''}>${esc(o)}</button>`).join('')}</div>
  <div aria-live="polite">${ans ? `<p class="bm-fb ${d.got === q.ans ? 'ok' : 'no'}"><strong>${d.got === q.ans ? 'Correct.' : 'Not quite.'}</strong> ${esc(q.why)}</p><div class="row"><button class="btn pri" data-bm="next">${d.i + 1 < d.qs.length ? 'Next question' : 'See my score'}</button></div>` : ''}</div>`;
};
const list = () => `<div class="bm-list" role="group" aria-label="Body regions">${['front', 'back'].map(v => `<div class="tabs"><span class="mut bm-lv">${v === 'front' ? 'Front' : 'Back'}</span>${REG.filter(r => r.view === v).map(r => `<button class="btn" data-r="${r.id}" aria-pressed="${cur === r}">${esc(r.name.replace(/ \((front|back)\)$/, ''))}${S.seen[r.id] ? ' <span aria-hidden="true">✓</span>' : ''}</button>`).join('')}</div>`).join('')}</div>`;
const progress = () => { const n = REG.filter(r => S.seen[r.id]).length; const b = ['sites', 'regions'].filter(k => S.drill[k]?.best != null).map(k => `${dName(k)} drill best ${S.drill[k].best}/10`); return [`${n} of ${REG.length} regions explored`, ...b].join(' · '); };

// keep the figures (and their zoom) in place; re-render only what changes
root.innerHTML = `<div class="bm"><div class="bm-figs">${figure('front')}${figure('back')}</div><div class="bm-info" aria-live="polite"></div></div><p class="mut bm-prog"></p>${list()}`;
const bm = root.querySelector('.bm');
const paint = () => {
  const q = D && D.i < D.qs.length ? D.qs[D.i] : null;
  bm.classList.toggle('bm-drill', !!D);
  bm.dataset.dview = q ? q.view : '';
  root.querySelectorAll('.bm-r').forEach(g => { const on = !D && cur?.id === g.dataset.r || (q?.reg && q.reg.id === g.dataset.r); g.classList.toggle('on', !!on); g.classList.toggle('seen', !!S.seen[g.dataset.r]); g.setAttribute('aria-pressed', !D && cur?.id === g.dataset.r); });
  root.querySelectorAll('.bm-s').forEach(e => { const s = SITES[+e.dataset.s]; e.classList.toggle('on', D ? q?.site === s : !!cur?.sites.includes(s)); e.classList.toggle('pick', !D && curSite === s); });
  root.querySelector('.bm-info').innerHTML = D ? drillHTML() : info();
  root.querySelector('.bm-prog').textContent = progress();
  root.querySelector('.bm-list').outerHTML = list();
};
// unselect: tap the region again, tap an empty spot on a figure, the × button or Esc; focus returns to the region's outline
const clear = () => {
  if (!cur) return; const id = cur.id; cur = null; curSite = null; more = false; delete S.last; save(); paint();
  root.querySelector(`g.bm-r[data-r="${id}"]`)?.focus({ preventScroll: true });
};
const choose = (id, site) => { const r = REG.find(x => x.id === id); if (!r) return; D = null; if (cur === r && !site) { clear(); return; } cur = r; curSite = site || null; more = false; S.last = r.id; S.seen[r.id] = 1; save(); paint(); };
const startDrill = k => { D = makeDrill(k); cur = null; curSite = null; paint(); root.querySelector('.bm-info')?.scrollIntoView?.({ block: 'nearest', behavior: window.MBLEX_APP?.calm?.() ? 'auto' : 'smooth' }); };
const answer = k => {
  if (!D || D.got != null) return; const q = D.qs[D.i]; D.got = k;
  if (k === q.ans) D.score++; else D.missed.push(q.why);
  paint(); root.querySelector('[data-bm="next"]')?.focus({ preventScroll: true });
};
const next = () => {
  if (!D) return; D.i++; D.got = null;
  if (D.i >= D.qs.length) { const b = S.drill[D.kind] || (S.drill[D.kind] = {}); b.best = Math.max(b.best ?? 0, D.score); b.rounds = (b.rounds || 0) + 1; save(); }
  paint(); root.querySelector('.bm-o, [data-bm="drill"]')?.focus({ preventScroll: true });
};
root.addEventListener('click', e => {
  const o = e.target.closest('[data-o]'); if (o) { answer(+o.dataset.o); return; }
  const at = e.target.closest('[data-at]'); if (at) { window.MBLEX_ATLAS?.show?.(at.dataset.at); return; }
  const st = e.target.closest('[data-site]'); if (st) { const s = SITES[+st.dataset.site]; const r = REGOF[s.name] || REG.find(x => x.view === s.view && inReg(x, s.x, s.y)); if (r) { choose(r.id, s); root.querySelector('.bm-sc.pick')?.scrollIntoView?.({ block: 'nearest' }); } return; }
  const b = e.target.closest('[data-bm]');
  if (b) {
    const a = b.dataset.bm;
    if (a === 'clear') clear();
    else if (a === 'more') { more = !more; paint(); }
    else if (a === 'drill') startDrill(b.dataset.k);
    else if (a === 'exit') { D = null; paint(); }
    else if (a === 'next') next();
    else if (a === 'practice') { const ids = cur.qs.map(x => x.k.id); if (!window.MBLEX_APP?.quiz?.(ids, `Body region: ${cur.name}`)) b.insertAdjacentHTML('afterend', ' <span class="mut">Finish or leave the exam in progress on Practice first.</span>'); }
    return;
  }
  if (D) return;
  const r = e.target.closest('[data-r]');
  if (!r && cur && e.target.closest('.bm-fig svg')) { clear(); return; } // a tap on a figure that misses every region
  if (r) { const k = r.matches('button') ? r : null; choose(r.dataset.r); if (k) root.querySelector(`.bm-list [data-r="${r.dataset.r}"]`)?.focus({ preventScroll: true }); }
});
root.addEventListener('keydown', e => { const g = e.target.closest?.('g.bm-r'); if (g && !D && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); e.stopPropagation(); choose(g.dataset.r); root.querySelector(`g.bm-r[data-r="${g.dataset.r}"]`)?.focus({ preventScroll: true }); } });
const paneEl = root.closest('[data-atlas-pane]');
document.addEventListener('keydown', e => {
  if (e.key !== 'Escape' || e.defaultPrevented || !(cur || D)) return;
  if (window.MBLEX_VIEWS?.current?.() !== 'atlas' || paneEl?.hidden || document.querySelector('dialog[open]')) return;
  if (e.target.closest?.('input, select, textarea')) return;
  e.preventDefault(); if (D) { D = null; paint(); } else clear();
});
paint();
})();
