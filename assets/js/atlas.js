/*
 * Anatomy atlas: bones, muscles and nerves on realistic, properly licensed plates.
 * Data: data/atlas/*.json (structures) and data/atlas/plates.json (images + marker positions).
 * The single-file build inlines everything as window.MBLEX_ATLAS_DATA; in dev it is fetched.
 * Progress is saved in this browser under its own key, so it never collides with the main app.
 */
(async () => {
const root = document.getElementById('atlas');
if (!root) return;
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const sh = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

// Nothing here runs until the Atlas view first opens: the plates' pictures and outlines are a big
// share of the page, and most visits start on Today. The live-site build ships the plates as a
// separate script (MBLEX_ATLAS_DATA.platesSrc, loaded here); the single file has them inline.
// Until then MBLEX_ATLAS.show (search results) opens the view and remembers what to show.
let pending = null;
window.MBLEX_ATLAS = { show: id => { pending = id; window.MBLEX_VIEWS?.reveal(root); return true; } };
const opened = new Promise(res => {
  if (window.MBLEX_VIEWS?.current?.() === 'atlas') return res();
  const h = e => { if (e.detail === 'atlas') { document.removeEventListener('mblex:view', h); res(); } };
  document.addEventListener('mblex:view', h);
});

let loading = null;
async function load() {
  const A = window.MBLEX_ATLAS_DATA;
  if (A && A.plates) return A;
  if (A && A.platesSrc) return new Promise((res, rej) => {
    window.MBLEX_ATLAS_PLATES = plates => { A.plates = plates; delete window.MBLEX_ATLAS_PLATES; res(A); };
    const s = document.createElement('script'); s.src = A.platesSrc;
    s.onerror = () => { loading = null; s.remove(); rej(new Error("the atlas plates didn't download; check your connection and open Atlas again")); };
    document.head.append(s);
  });
  const get = p => fetch(p).then(r => { if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); });
  const idx = await get('data/atlas/index.json');
  const systems = await Promise.all(idx.systems.map(async s => ({ ...s, ...(await get('data/atlas/' + s.file)) })));
  const plates = (await get('data/atlas/plates.json')).plates;
  const src = (await get('data/sources.json')).sources;
  return { systems, plates, sources: src };
}
// shared with bodymap.js, so the plates load once
window.MBLEX_ATLAS_LOAD = () => (loading ||= load());
await opened;
let A;
try { A = await window.MBLEX_ATLAS_LOAD(); } catch (e) { root.innerHTML = `<p class="mut">The atlas couldn't load (${esc(e.message)}). Run a local server or open the built file.</p>`; return; }

const SRC = {}; (A.sources || []).forEach(s => { SRC[s.id] = s; });
const SYS = A.systems.map(s => {
  const items = (s.items || []).filter(x => x.status !== 'retired');
  const groups = s.groups || [];
  const G = {}; groups.forEach(g => { G[g.id] = g; });
  return { ...s, items, groups, G, I: Object.fromEntries(items.map(x => [x.id, x])) };
});
const PL = A.plates.map(p => ({ ...p, sys: SYS.find(s => s.id === p.system) })).filter(p => p.sys);

// saved state
const K = 'mblex-atlas-v1';
let S = {}; try { S = JSON.parse(localStorage.getItem(K)) || {}; } catch (e) { S = {}; }
S.known = S.known || {}; S.best = S.best || {}; S.miss = S.miss || {}; S.dr = S.dr || {};
const save = () => { try { localStorage.setItem(K, JSON.stringify(S)); } catch (e) { window.MBLEX_SAVEFAIL?.(e); } };

// view state
let sys = SYS[0], plate = PL.find(p => p.sys === sys), mode = 'explore', q = '', grp = '', sel = null, labels = false;
let quiz = null, drag = null, card = null, dq = null, dfield = 'mixed';
// 360 turntable: index into the system's spin frames (null = flat views); focus: fade and zoom to the group
let spin = null, focusOn = true, fitNext = false, playT = null;

const platesFor = s => PL.filter(p => p.sys === s && !p.spin);
const spinFrames = s => PL.filter(p => p.sys === s && p.spin).sort((a, b) => a.spin.deg - b.spin.deg);
const SPINNAME = { 0: 'Front', 90: 'Right side', 180: 'Back', 270: 'Left side' };
const spinName = p => SPINNAME[p.spin.deg] || `${p.spin.deg}°`;
// on the 360 turntable a structure counts as on the plate if any turn shows it
const onPlate = (p, id) => p.spin ? spinFrames(p.sys).some(f => f.markers[id]) : !!(p.markers && p.markers[id]);
const inGrp = (x, g) => !g || x.group === g || x.division === g || x.type === g || (x.tags || []).includes(g);
const match = x => {
  if (!inGrp(x, grp)) return false;
  if (!q) return true;
  const coll = (sys.filters || []).filter(f => inGrp(x, f.id)).map(f => f.name).join(' ');
  const t = (x.name + ' ' + (x.aka || []).join(' ') + ' ' + (x.landmarks || []).join(' ') + ' ' + (sys.G[x.group]?.name || '') + ' ' + coll).toLowerCase();
  return q.toLowerCase().split(/\s+/).every(w => t.includes(w));
};
const pool = () => sys.items.filter(x => onPlate(plate, x.id) && match(x));
// the selected structure: highlighted and described in Explore only, so it never leaks into a quiz as a hint
const selOn = id => mode === 'explore' && sel === id;
// drop a selection the current filter or search hides
const keepSel = () => { if (sel && !(sys.I[sel] && match(sys.I[sel]))) sel = null; };

// field display per system: [key, label]
const FIELDS = {
  bones: [['count', 'Number in the body'], ['division', 'Skeleton division'], ['group', 'Group'], ['type', 'Bone type'], ['location', 'Where'], ['landmarks', 'Landmarks to know']],
  muscles: [['group', 'Group'], ['origin', 'Origin'], ['insertion', 'Insertion'], ['action', 'Action'], ['innervation', 'Innervation'], ['notes', 'Massage notes']],
  nerves: [['division', 'Division'], ['group', 'Group'], ['kind', 'Type'], ['roots', 'Roots / origin'], ['supplies', 'Supplies'], ['function', 'Function'], ['notes', 'Massage notes']]
};
const val = (x, k) => {
  let v = x[k];
  if (k === 'group') v = sys.G[v]?.name || v;
  if (k === 'division' && sys.id === 'bones') v = sys.G[x.group]?.division;
  if (v === null || v === undefined || v === '' || (Array.isArray(v) && !v.length)) return '';
  if (Array.isArray(v)) return v.map(esc).join('; ');
  return esc(String(v).replace(/^./, c => c.toUpperCase()));
};
const details = x => {
  const rows = (FIELDS[sys.id] || []).map(([k, l]) => { const v = val(x, k); return v ? `<dt>${l}</dt><dd>${v}</dd>` : ''; }).join('');
  const src = (x.sources || []).map(s => { const r = SRC[s.id]; return r ? `<a href="${esc(r.url)}" target="_blank" rel="noopener">${esc(r.publisher ? r.publisher + ': ' : '')}${esc(r.title)}</a>${s.note ? ` <span class="mut">(${esc(s.note)})</span>` : ''}` : esc(s.id); }).join('<br>');
  const other = platesFor(sys).filter(p => p !== plate && onPlate(p, x.id));
  return `<div class="at-card"><div class="at-ch"><h3>${esc(x.name)}</h3><button class="at-x" data-a="clear" aria-label="Clear selection" title="Clear selection (Esc)"><span aria-hidden="true">&times;</span></button></div>${x.aka?.length ? `<p class="mut">Also called ${x.aka.map(esc).join(', ')}</p>` : ''}<dl>${rows}</dl>
  ${x.noPlate ? `<p class="mut">Not shown on a plate: ${esc(x.noPlate)}</p>` : ''}
  ${other.length ? `<div class="row">${other.map(p => `<button class="btn" data-plate="${p.id}">See on ${esc(p.title)}</button>`).join('')}</div>` : ''}
  <div class="row"><button class="btn${S.known[x.id] ? ' pri' : ''}" data-a="known" data-id="${x.id}" aria-pressed="${!!S.known[x.id]}">${S.known[x.id] ? 'Marked as known' : 'Mark as known'}</button></div>
  <p class="mut at-src">${x.status === 'needs-source' ? 'Needs a source. ' : ''}Sources: ${src || 'none yet'}</p></div>`;
};

// Focus: when a filter, a search or a selected structure narrows the picture, the rest of the plate is faded
// and the view zooms to the group. Ids on this plate that belong in focus, or null when everything does.
const focusSet = () => {
  if (mode === 'cards' || mode === 'drill' || !focusOn) return null;
  let ids = null;
  if (grp || q) ids = pool().map(x => x.id);
  else if (mode === 'explore' && sel && sys.I[sel] && onPlate(plate, sel)) { const g = sys.I[sel].group; ids = sys.items.filter(x => x.group === g && onPlate(plate, x.id)).map(x => x.id); }
  if (!ids || !ids.length) return null;
  return ids.length >= Object.keys(plate.markers).filter(id => sys.I[id]).length ? null : new Set(ids);
};
const BB = new Map();
// bounding box [x, y, w, h] of some structures on a plate, in the plate's own units (outlines if it has them, else markers)
const bbox = (p, ids) => {
  let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; const W = p.width, H = p.height;
  const add = (x, y) => { x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y); };
  ids.forEach(id => {
    if (p.regions?.[id]) { let b = BB.get(p.id + id); if (!b) { const n = p.regions[id].match(/-?\d+(?:\.\d+)?/g).map(Number); b = [1e9, 1e9, -1e9, -1e9]; for (let i = 0; i + 1 < n.length; i += 2) { b[0] = Math.min(b[0], n[i]); b[1] = Math.min(b[1], n[i + 1]); b[2] = Math.max(b[2], n[i]); b[3] = Math.max(b[3], n[i + 1]); } BB.set(p.id + id, b); } add(b[0], b[1]); add(b[2], b[3]); }
    else (p.markers[id] || []).forEach(([mx, my]) => add(mx / 100 * W, my / 100 * H));
  });
  if (x0 > x1) return null;
  // breathing room, and never tighter than a fifth of the plate so one small bone doesn't fill the screen
  const pad = Math.max(x1 - x0, y1 - y0) * 0.14 + Math.max(W, H) * 0.01, mw = W * 0.28, mh = H * 0.18;
  let w = Math.max(x1 - x0 + 2 * pad, mw), h = Math.max(y1 - y0 + 2 * pad, mh);
  return [(x0 + x1) / 2 - w / 2, (y0 + y1) / 2 - h / 2, w, h];
};
// where the zoom should go: the selected structure when asked, else the focus group
const fitRect = (one) => {
  if (one && sel && onPlate(plate, sel)) return bbox(plate, [sel]);
  const f = focusSet(); return f ? bbox(plate, [...f]) : null;
};

// what an outline hotspot is called in prompts
const noun = s => ({ bones: 'bone', muscles: 'muscle', nerves: 'structure' })[s.id] || 'structure';
// figure: plate image with an SVG overlay. Plates with `regions` get bone-shaped hotspots (outlines traced
// from the render, so they never overlap) plus a wide invisible edge so thin or small bones stay easy to tap;
// markers become label anchors. Other plates use round markers.
// greedy word wrap that keeps a bracketed part such as "(T1 to T12)" together
const wrap = (t, n) => { const out = []; let line = ''; (t.match(/\([^)]*\)|[^\s(]+/g) || [t]).forEach(w => { if (line && (line + ' ' + w).length > n) { out.push(line); line = w; } else line = line ? line + ' ' + w : w; }); if (line) out.push(line); return out; };
// labels in side gutters with leader lines; returns { svg, G } where G is the gutter width
const gutter = (p, ids, fs) => {
  const W = p.width, H = p.height, gap = fs * 0.35, lh = fs * 1.12;
  const L = [], R = [];
  // a bone drawn on both sides can be labelled from either gutter: those balance the two columns
  const all = ids.map(id => {
    const pts = p.markers[id].map(([x, y]) => [x / 100 * W, y / 100 * H]);
    const l = pts.filter(q => q[0] < W / 2), r = pts.filter(q => q[0] >= W / 2);
    return { id, l: l[0], r: r[r.length - 1], lines: wrap(p.sys.I[id].name, 18) };
  });
  const put = (c, left) => { const pt = (left ? c.l : c.r) || c.l || c.r; (left ? L : R).push({ id: c.id, lines: c.lines, ax: pt[0], ay: pt[1], h: c.lines.length * lh }); };
  const solo = all.filter(c => !(c.l && c.r)).sort((a, b) => (a.l || a.r)[0] - (b.l || b.r)[0]);
  solo.forEach((c, i) => put(c, i < solo.length / 2));
  all.filter(c => c.l && c.r).sort((a, b) => a.l[1] - b.l[1]).forEach(c => put(c, L.length <= R.length));
  const lay = col => {
    col.sort((a, b) => a.ay - b.ay);
    let y = 0; col.forEach(c => { c.y = Math.max(c.ay - c.h / 2, y); y = c.y + c.h + gap; });
    let lim = H; for (let i = col.length - 1; i >= 0; i--) { const c = col[i]; c.y = Math.min(c.y, lim - c.h); lim = c.y - gap; }
    if (col.length && col[0].y < 0) { let y2 = 0; col.forEach(c => { c.y = Math.max(c.y, y2); y2 = c.y + c.h + gap; }); }
  };
  lay(L); lay(R);
  const longest = Math.max(1, ...[...L, ...R].map(c => Math.max(...c.lines.map(l => l.length))));
  const G = Math.ceil(longest * fs * 0.55 + fs);
  const one = (c, left) => {
    const tx = left ? -fs * 0.5 : W + fs * 0.5, ly = c.y + c.h / 2, ex = left ? -fs * 0.2 : W + fs * 0.2;
    return `<g class="lb" data-id="${c.id}"><polyline points="${ex},${ly} ${left ? 0 : W},${ly} ${c.ax},${c.ay}"/><circle cx="${c.ax}" cy="${c.ay}" r="${fs * 0.22}"/><text x="${tx}" y="${c.y + fs * 0.88}" font-size="${fs}" text-anchor="${left ? 'end' : 'start'}">${c.lines.map((l, i) => `<tspan x="${tx}" dy="${i ? lh : 0}">${esc(l)}</tspan>`).join('')}</text></g>`;
  };
  return { svg: L.map(c => one(c, true)).join('') + R.map(c => one(c, false)).join(''), G };
};
// buttons above the picture, left of the zoom bar (which app.js adds): zoom to the selection, group focus, 360
const tools = () => {
  if (mode === 'cards' || mode === 'drill') return '';
  const f = focusSet(), canSel = mode === 'explore' && sel && onPlate(plate, sel);
  const b = [];
  if (canSel || f) b.push(`<button type="button" class="at-t" data-a="zfit">Zoom to ${canSel ? noun(sys) : 'group'}</button>`);
  if (grp || q || (mode === 'explore' && sel)) b.push(`<button type="button" class="at-t" data-a="focus" aria-pressed="${focusOn}" title="Fade everything outside the group and zoom to it">Focus on group</button>`);
  if (spinFrames(sys).length) b.push(`<button type="button" class="at-t" data-a="spin" aria-pressed="${spin !== null}">360&deg; turn</button>`);
  return b.length ? `<div class="at-tools" role="group" aria-label="Picture tools">${b.join('')}</div>` : '';
};
const fig = (p, opts = {}) => {
  const W = p.width, H = p.height, r0 = Math.max(W, H) * 0.0085, r = Math.max(W, H) * 0.0036; // dots match the outline plates' pins; r0 sizes labels and the tap target
  const ids = Object.keys(p.markers).filter(id => p.sys.I[id]);
  const vis = new Set((opts.only || ids));
  const cls = id => ['mk', vis.has(id) ? '' : 'dim', selOn(id) || opts.hl === id ? 'on' : '', opts.done?.[id] ? 'done' : '', opts.bad === id ? 'bad' : ''].join(' ');
  const lbl = id => opts.hideNames ? `${noun(p.sys)[0].toUpperCase()}${noun(p.sys).slice(1)} outline` : esc(p.sys.I[id].name);
  if (p.regions) {
    const rids = ids.filter(id => p.regions[id]);
    const hz = rids.map(id => `<g class="${cls(id)} hz" data-id="${id}" aria-hidden="true"><path d="${esc(p.regions[id])}"/></g>`).join('');
    const rg = rids.map(id => `<g class="${cls(id)} rg" data-id="${id}" tabindex="${opts.noTab || !vis.has(id) ? -1 : 0}" role="button" aria-label="${lbl(id)}"><path d="${esc(p.regions[id])}"/>${opts.hideNames ? '' : `<title>${esc(p.sys.I[id].name)}</title>`}</g>`).join('');
    const pr = Math.max(W, H) * 0.0036;
    const fo = opts.focus, fids = fo ? rids.filter(id => fo.has(id)) : [];
    const veil = fo ? `<mask id="atm"><rect x="${-W}" y="0" width="${3 * W}" height="${H}" fill="#fff"/><g fill="#000" stroke="#000" stroke-width="2">${fids.map(id => `<path d="${esc(p.regions[id])}"/>`).join('')}</g></mask><rect class="veil" x="${-W}" y="0" width="${3 * W}" height="${H}" mask="url(#atm)"/>` : '';
    const pins = rids.filter(id => vis.has(id) && (!fo || fo.has(id))).map(id => p.markers[id].map(([mx, my]) => `<circle class="pin${selOn(id) || opts.hl === id ? ' on' : ''}" data-id="${id}" cx="${mx / 100 * W}" cy="${my / 100 * H}" r="${pr}"/>`).join('')).join('');
    const show = rids.filter(id => (opts.labels && vis.has(id)) || opts.done?.[id]);
    const fs = Math.max(H * 0.019, W * 0.036);
    const g = show.length ? gutter(p, show, fs) : { svg: '', G: 0 };
    const vb = g.G ? `${-g.G} 0 ${W + 2 * g.G} ${H}` : `0 0 ${W} ${H}`;
    return `<figure class="at-fig rgn${opts.pins === false ? ' nopin' : ''}${spin !== null ? ' spun' : ''}">${tools()}<svg viewBox="${vb}" role="group" aria-label="${esc(p.alt)}"><image href="${p.image}" width="${W}" height="${H}"/>${veil}<g class="hzs">${hz}</g><g class="rgs">${rg}</g><g class="pins" aria-hidden="true">${pins}</g><g class="lbs" aria-hidden="true">${g.svg}</g></svg>${/^Rendered for this guide/.test(p.credit || '') ? '' : `<figcaption>${esc(p.credit)}</figcaption>`}</figure>`;
  }
  const marks = ids.map(id => {
    const x = p.sys.I[id];
    return p.markers[id].map(([mx, my], k) => {
      const cx = mx / 100 * W, cy = my / 100 * H;
      const showLbl = (opts.labels && vis.has(id)) || opts.done?.[id];
      const lx = mx < 50 ? cx - r0 * 1.8 : cx + r0 * 1.8, on = selOn(id) || opts.hl === id;
      return `<g class="${cls(id)}" data-id="${id}" tabindex="${k === 0 && !opts.noTab ? 0 : -1}" role="button" aria-label="${opts.hideNames ? 'Marker' : esc(x.name)}"><circle class="hit" cx="${cx}" cy="${cy}" r="${r0 * 2.2}"/><circle class="dot" cx="${cx}" cy="${cy}" r="${on ? r * 1.9 : r}"/>${showLbl ? `<text x="${lx}" y="${cy + r0 * 0.6}" font-size="${r0 * 2}" text-anchor="${mx < 50 ? 'end' : 'start'}">${esc(x.name)}</text>` : ''}${opts.hideNames ? '' : `<title>${esc(x.name)}</title>`}</g>`;
    }).join('');
  }).join('');
  return `<figure class="at-fig">${tools()}<svg viewBox="0 0 ${W} ${H}" role="group" aria-label="${esc(p.alt)}"><image href="${p.image}" width="${W}" height="${H}"/>${marks}</svg>${/^Rendered for this guide/.test(p.credit || '') ? '' : `<figcaption>${esc(p.credit)}</figcaption>`}</figure>`;
};

// 360 turntable controls: slider, step buttons, play, and a jump to each side
const spinBar = () => {
  const fr = spinFrames(sys), p = fr[spin], rm = window.MBLEX_APP?.calm?.();
  const jump = [0, 90, 180, 270].map(d => { const i = fr.findIndex(f => f.spin.deg === d); return `<button class="btn" data-spin="${i}" aria-pressed="${i === spin}">${SPINNAME[d]}</button>`; }).join('');
  return `<div class="at-row at-spin"><span class="at-lab" id="at-lab-spin">360&deg;</span><div class="at-turn" role="group" aria-labelledby="at-lab-spin">
    <button class="btn" data-a="spin-l" aria-label="Turn left 30 degrees">&#9664;</button>
    <input type="range" id="at-spin" min="0" max="${fr.length - 1}" step="1" value="${spin}" aria-label="Turn the skeleton" aria-valuetext="${esc(spinName(p))}, ${p.spin.deg} degrees">
    <button class="btn" data-a="spin-r" aria-label="Turn right 30 degrees">&#9654;</button>
    <span class="at-pl">${rm ? '' : `<button class="btn" data-a="spin-play" aria-pressed="${!!playT}">${playT ? 'Pause' : 'Play'}</button>`}<output id="at-deg" class="mut" aria-live="off">${esc(spinName(p))}</output></span></div>
    <div class="tabs at-jump" role="group" aria-label="Jump to a side">${jump}<button class="btn" data-a="spin">Flat views</button></div></div>`;
};
const bar = () => {
  const sysSel = `<label class="at-view"><span class="mut">View</span><select id="at-sys">${SYS.map(s => `<option value="${s.id}"${s === sys ? ' selected' : ''}${s.items.length ? '' : ' disabled'}>${esc(s.label)}${s.items.length ? '' : ' (coming soon)'}</option>`).join('')}</select></label>`;
  const pBtns = platesFor(sys).map(p => `<button class="btn" data-plate="${p.id}" aria-pressed="${p === plate}">${esc(p.title)}</button>`).join('');
  const modes = [['explore', 'Explore'], ['name', 'Name it'], ['find', 'Find it'], ['drag', 'Drag labels'], ['cards', 'Flashcards'], ['drill', DRILLS[sys.id].name]];
  // each option says how many of its structures this view can show; in quiz modes an option with none here is disabled
  // (the muscle drill asks about every muscle, marked on a plate or not, so it filters like Explore)
  const quizzing = mode !== 'explore' && mode !== 'drill';
  const bones = sys.id === 'bones', n1 = xs => bones ? xs.reduce((n, x) => n + (x.count || 1), 0) : xs.length;
  const opt = ([v, l]) => {
    const all = sys.items.filter(x => inGrp(x, v)), on = all.filter(x => onPlate(plate, x.id)), here = on.length;
    const t = n1(all), u = bones ? (t === 1 ? ' bone' : ' bones') : '';
    const n = here === all.length ? `${t}${u}` : `${n1(on)} of ${t}${u} on this view`;
    return `<option value="${v}"${v === grp ? ' selected' : ''}${quizzing && !here && v !== grp ? ' disabled' : ''}>${esc(l)} (${n})</option>`;
  };
  const og = (label, xs) => xs.length ? `<optgroup label="${esc(label)}">${xs.map(opt).join('')}</optgroup>` : '';
  // three labelled rows so filters (what to show) read differently from activities (what to do)
  const row = (id, label, cls, btns) => `<div class="at-row${cls}"><span class="at-lab" id="at-lab-${id}">${label}</span><div class="tabs" role="group" aria-labelledby="at-lab-${id}">${btns}</div></div>`;
  return `<div class="at-bar"><div class="at-filt">${sysSel}
  <label class="at-flt"><span class="mut">Filter</span><select id="at-g">${opt(['', `All ${sys.label.toLowerCase()}`])}${og('Collections', (sys.filters || []).map(f => [f.id, f.name]))}${og('Groups', sys.groups.map(g => [g.id, g.name]))}</select></label>
  <label class="at-srch"><span class="mut">Search</span><input type="search" id="at-q" value="${esc(q)}" placeholder="e.g. scapula, tarsal, landmark"></label></div>
  ${spin === null ? row('view', 'Picture', ' at-views', pBtns) : spinBar()}
  ${row('mode', 'Activity', ' at-modes', modes.map(([m, l]) => `<button class="btn" data-mode="${m}" aria-pressed="${mode === m}">${l}</button>`).join(''))}</div>`;
};

const heads = xs => { const b = xs.reduce((n, x) => n + (x.count || 1), 0); return b > xs.length ? `${xs.length} ${xs.length === 1 ? 'entry' : 'entries'}, ${b} bones` : `${xs.length}`; };
const list = items => {
  const by = {}; sys.groups.forEach(g => { by[g.id] = []; }); items.forEach(x => { (by[x.group] = by[x.group] || []).push(x); });
  return Object.entries(by).filter(([, xs]) => xs.length).map(([g, xs]) => `<details open><summary>${esc(sys.G[g]?.name || g)} <span class="mut">(${heads(xs)})</span></summary><ul>${xs.map(x => `<li><button class="at-li${sel === x.id ? ' on' : ''}${S.known[x.id] ? ' kn' : ''}${onPlate(plate, x.id) ? '' : ' off'}" aria-pressed="${sel === x.id}" data-pick="${x.id}">${esc(x.name)}${x.count > 1 ? ` <span class="mut">×${x.count}</span>` : ''}</button></li>`).join('')}</ul></details>`).join('');
};

// quizzes
const newQuiz = kind => { const items = sh(pool()); return { kind, items, i: 0, right: 0, ans: -1, opts: null, wrong: null }; };
const optsFor = x => {
  const same = sys.items.filter(y => y.id !== x.id && y.group === x.group);
  const rest = sys.items.filter(y => y.id !== x.id && y.group !== x.group);
  const d = sh(same).slice(0, 3); if (d.length < 3) d.push(...sh(rest).slice(0, 3 - d.length));
  return sh([x, ...d]);
};
// a best score counts only for a whole view (no filter or search), so a 1-question filtered quiz can't post 100% for the system
const finishQuiz = () => { if (grp || q) return; const k = `${sys.id}:${quiz.kind}`, p = Math.round(quiz.right / quiz.items.length * 100); S.best[k] = Math.max(S.best[k] || 0, p); save(); };
const record = (id, ok) => { if (ok) delete S.miss[id]; else S.miss[id] = 1; save(); };

const quizView = () => {
  if (!quiz.items.length) return `<p class="mut">Nothing matches on this view. Clear the search or filter, or pick another view.</p>`;
  if (quiz.i >= quiz.items.length) return `<p class="q">You scored ${quiz.right} of ${quiz.items.length} (${Math.round(quiz.right / quiz.items.length * 100)}%).</p>${grp || q ? '<p class="mut">Quizzes with a filter or search don\'t change your best score on Progress.</p>' : ''}<div class="row"><button class="btn pri" data-a="again">Try again</button></div>`;
  const x = quiz.items[quiz.i];
  const head = `<p class="mut">${quiz.kind === 'name' ? 'Name the highlighted structure' : `Tap the ${plate.regions ? noun(sys) : 'marker'} for this structure`} · ${quiz.i + 1} of ${quiz.items.length} · ${quiz.right} right</p>`;
  if (quiz.kind === 'name') {
    quiz.opts = quiz.opts || optsFor(x);
    return head + `<div class="opts">${quiz.opts.map((o, j) => `<button class="opt${quiz.ans < 0 ? '' : o.id === x.id ? ' right' : j === quiz.ans ? ' wrong' : ''}" data-o="${j}"${quiz.ans < 0 ? '' : ' disabled'}>${esc(o.name)}</button>`).join('')}</div>${quiz.ans < 0 ? '' : after(x)}`;
  }
  return head + `<p class="q">${esc(x.name)}</p>${quiz.ans < 0 ? (quiz.wrong ? `<p class="mut">Not that one (that's ${esc(sys.I[quiz.wrong].name)}). Try again or <button class="lnk" data-a="reveal">show me</button>.</p>` : '') : after(x)}`;
};
const after = x => `<div class="why"><strong>${quiz.ok ? 'Correct.' : 'Not quite.'}</strong> ${esc(x.name)}: ${val(x, sys.id === 'bones' ? 'location' : sys.id === 'muscles' ? 'action' : 'function')}</div><div class="row"><span class="sp"></span><button class="btn pri" data-a="next">${quiz.i + 1 < quiz.items.length ? 'Next' : 'See score'}</button></div>`;

const newDrag = () => { const items = sh(pool()).slice(0, 6); return { items, done: {}, pick: null, bad: null, tries: 0 }; };
const dragView = () => {
  if (!drag.items.length) return `<p class="mut">Nothing matches on this view.</p>`;
  const left = drag.items.filter(x => !drag.done[x.id]);
  if (!left.length) return `<p class="q">All ${drag.items.length} placed with ${drag.tries} wrong ${drag.tries === 1 ? 'try' : 'tries'}.</p><div class="row"><button class="btn pri" data-a="again">New set</button></div>`;
  return `<p class="mut">Drag each name onto its ${plate.regions ? noun(sys) : 'marker'}. No mouse? Select a name, then select the ${plate.regions ? noun(sys) : 'marker'}.</p><div class="at-tray">${left.map(x => `<button class="chip${drag.pick === x.id ? ' on' : ''}" draggable="true" data-chip="${x.id}">${esc(x.name)}</button>`).join('')}</div>`;
};

const newCards = () => ({ items: sh(pool()), i: 0, flip: false });
const cardView = () => {
  if (!card.items.length) return `<p class="mut">Nothing matches on this view.</p>`;
  const x = card.items[card.i];
  return `<button class="flip${card.flip ? ' back' : ''}" data-a="flip" aria-live="polite">${card.flip ? `<span>${esc(x.name)}<small style="display:block;text-align:left">${(FIELDS[sys.id] || []).filter(([k]) => k !== 'group').map(([k, l]) => { const v = val(x, k); return v ? `<b>${l}:</b> ${v}` : ''; }).filter(Boolean).join('<br>')}</small></span>` : `What is the highlighted structure?<small>Tap to flip</small>`}</button>
  <div class="row"><span class="mut">Card ${card.i + 1} of ${card.items.length}</span><span class="sp"></span><button class="btn" data-a="cnext" data-k="0">Still learning</button><button class="btn pri" data-a="cnext" data-k="1">Got it</button></div>`;
};

// drill: three kinds of fact per system, asked one at a time, 12 per round. S.dr['<id>:<field>'] keeps the
// last answer (1 right, 0 wrong) so misses come back first, then facts never tried, then ones already right.
const DRILLS = {
  muscles: { name: 'Muscle drill', f: [['origin', 'Origin', n => `Where does the ${n} originate?`], ['insertion', 'Insertion', n => `Where does the ${n} insert?`], ['action', 'Action', n => `What is the main action of the ${n}?`]] },
  bones: { name: 'Skeleton drill', f: [['location', 'Where', n => `Where is the ${n}?`], ['type', 'Bone type', n => `Which type of bone is the ${n}?`], ['landmarks', 'Landmark', n => `Which landmark is found on the ${n}?`]] },
  nerves: { name: 'Nerve drill', f: [['supplies', 'Supplies', n => `What does the ${n} supply?`], ['function', 'Function', n => `What is the main function of the ${n}?`], ['roots', 'Origin', n => `Where does the ${n} originate?`]] }
};
const DF = () => DRILLS[sys.id].f;
// one text per fact: the first landmark stands for the list; a bone type reads as a word
const fact = (x, f) => { const v = Array.isArray(x[f]) ? x[f][0] : x[f]; return v === undefined || v === null || v === '' ? '' : f === 'type' ? String(v).replace(/^./, c => c.toUpperCase()) : String(v); };
const norm = t => String(t || '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
const dkey = (id, f) => `${id}:${f}`;
const newDrill = () => {
  const fs = dfield === 'mixed' || !DF().some(([f]) => f === dfield) ? DF().map(([f]) => f) : [dfield];
  const pairs = sh(sys.items.filter(match).flatMap(x => fs.filter(f => fact(x, f)).map(f => ({ x, f }))));
  const rank = p => { const v = S.dr[dkey(p.x.id, p.f)]; return v === 0 ? 0 : v === undefined ? 1 : 2; };
  pairs.sort((a, b) => rank(a) - rank(b)); // stable, so each rank stays shuffled
  return { items: pairs.slice(0, 12), i: 0, right: 0, ans: -1, opts: null };
};
// distractors: the same field from other muscles, up to two from the same group (the plausible ones), never a
// duplicate of the answer or a wording that contains it (two muscles can share an origin or an action)
// "near" also catches rewordings: content words shared by half the union, or three quarters of the shorter text
const STOP = new Set('a an and of the to with from its it on in at by or via'.split(' '));
const toks = t => new Set(norm(t).split(' ').filter(w => w && !STOP.has(w)));
const near = (a, b) => { let n = 0; a.forEach(w => { if (b.has(w)) n++; }); return n / (a.size + b.size - n) >= 0.5 || n / Math.min(a.size, b.size) >= 0.75; };
const drillOpts = ({ x, f }) => {
  // a landmark must not be offered if it is on this bone too, so every one of the bone's landmarks counts as the answer
  const seen = [].concat(x[f]).map(v => toks(v)), d = [];
  const fresh = y => { const v = fact(y, f), t = toks(v); if (!v || !t.size || seen.some(s => near(s, t))) return false; seen.push(t); return true; };
  const same = sh(sys.items.filter(y => y.id !== x.id && y.group === x.group)), rest = sh(sys.items.filter(y => y.group !== x.group));
  for (const y of same) { if (d.length >= 2) break; if (fresh(y)) d.push(fact(y, f)); }
  for (const y of rest) { if (d.length >= 3) break; if (fresh(y)) d.push(fact(y, f)); }
  return sh([{ t: fact(x, f), ok: true }, ...d.map(t => ({ t, ok: false }))]);
};
const drillTally = s => { const all = s.items.flatMap(x => DRILLS[s.id].f.filter(([f]) => fact(x, f)).map(([f]) => dkey(x.id, f))); return { right: all.filter(k => S.dr[k] === 1).length, all: all.length }; };
// keep the asked muscle in view: switch to a plate that marks it when the current one doesn't
const frame = () => { const x = dq?.items[dq.i]?.x; if (x && !onPlate(plate, x.id)) plate = platesFor(sys).find(p => onPlate(p, x.id)) || plate; };
const drillView = () => {
  const fb = [['mixed', 'All three'], ...DF()].map(([f, l]) => `<button class="btn" data-df="${f}" aria-pressed="${dfield === f}">${l}</button>`).join('');
  const tally = DF().map(([f, l]) => { const ms = sys.items.filter(x => fact(x, f)); return `${l} ${ms.filter(x => S.dr[dkey(x.id, f)] === 1).length}/${ms.length}`; }).join(' · ');
  const top = `<div class="tabs at-df" role="group" aria-label="Drill on">${fb}</div><p class="mut">Right last time: ${tally}. Misses come back first.</p>`;
  if (!dq.items.length) return top + `<p class="mut">Nothing matches. Clear the search or filter.</p>`;
  if (dq.i >= dq.items.length) return top + `<p class="q">You got ${dq.right} of ${dq.items.length} (${Math.round(dq.right / dq.items.length * 100)}%).</p><div class="row"><button class="btn pri" data-a="again">New round</button></div>`;
  const it = dq.items[dq.i], { x, f } = it, L = DF().find(d => d[0] === f)[1];
  dq.opts = dq.opts || drillOpts(it);
  const done = dq.ans >= 0;
  const opts = dq.opts.map((o, j) => `<button class="opt${done ? (o.ok ? ' right' : j === dq.ans ? ' wrong' : '') : ''}" data-do="${j}"${done ? ' disabled' : ''}>${esc(o.t)}</button>`).join('');
  const why = done ? `<div class="why" role="status"><strong>${dq.opts[dq.ans].ok ? 'Correct.' : 'Not quite.'}</strong> ${esc(x.name)}<dl class="at-dl">${DF().map(([k, l]) => fact(x, k) ? `<dt${k === f ? ' class="on"' : ''}>${l}</dt><dd>${val(x, k)}</dd>` : '').join('')}</dl>${x.noPlate && !onPlate(plate, x.id) ? `<p class="mut">Not marked on a plate: ${esc(x.noPlate)}</p>` : ''}</div><div class="row"><span class="sp"></span><button class="btn pri" data-a="dnext">${dq.i + 1 < dq.items.length ? 'Next' : 'See score'}</button></div>` : '';
  return top + `<p class="mut">${L} · ${dq.i + 1} of ${dq.items.length} · ${dq.right} right</p><p class="q">${esc(DF().find(d => d[0] === f)[2](x.name))}</p><div class="opts">${opts}</div>${why}`;
};

const progress = () => SYS.filter(s => s.items.length).map(s => {
  const k = s.items.filter(x => S.known[x.id]).length, best = ['name', 'find'].map(m => S.best[`${s.id}:${m}`]).filter(v => v !== undefined);
  const row = `<div class="pr" style="--c:${s.color}"><span class="nm">${esc(s.label)}</span><div class="bar"><span class="track" style="flex:1"><i style="width:${Math.round(k / s.items.length * 100)}%"></i></span><em>${k}/${s.items.length} known${best.length ? ` · best quiz ${Math.max(...best)}%` : ''}</em></div></div>`;
  const t = drillTally(s); if (!t.all) return row;
  return row + `<div class="pr" style="--c:${s.color}"><span class="nm">${esc(DRILLS[s.id].name)}</span><div class="bar"><span class="track" style="flex:1"><i style="width:${Math.round(t.right / t.all * 100)}%"></i></span><em>${t.right}/${t.all} drill facts right</em></div></div>`;
}).join('');

// what this activity puts on the picture and in the side panel
const view = () => {
  const items = pool();
  let side = '', opts = { labels, only: items.map(x => x.id) };
  if (mode === 'explore') side = (sel && sys.I[sel] ? details(sys.I[sel]) : `<p class="mut">Hover or tap ${plate.regions ? `a ${noun(sys)}` : 'a marker'} to see its name, or pick from the list. Names in grey aren't marked on this view; picking one switches to a view that shows it. To unselect, tap it again, tap an empty spot on the picture, use &times; or press Esc.</p>`) + `<div class="row"><button class="btn" data-a="labels" aria-pressed="${labels}">${labels ? 'Hide' : 'Show'} all labels</button></div><div class="at-list">${list(sys.items.filter(match))}</div>`;
  if (mode === 'name' || mode === 'find') {
    const x = quiz.items[quiz.i];
    opts = { only: items.map(y => y.id), hideNames: true, noTab: mode === 'name' };
    if (x && mode === 'name') opts.hl = x.id;
    if (x && mode === 'find' && quiz.ans >= 0) opts.hl = x.id;
    if (mode === 'find') opts.bad = quiz.wrong;
    side = quizView();
  }
  if (mode === 'drag') { opts = { only: drag.items.map(x => x.id), hideNames: true, done: drag.done, bad: drag.bad }; side = dragView(); }
  if (mode === 'cards') { const x = card.items[card.i]; opts = { only: x ? [x.id] : [], hl: x?.id, hideNames: !card.flip }; side = cardView(); }
  if (mode === 'drill') { const x = dq.items[dq.i]?.x; opts = { only: x ? [x.id] : [], hl: x?.id, noTab: true }; side = drillView(); }
  opts.focus = focusSet();
  return { opts, side };
};
// redraw only the picture (the 360 slider must keep focus and its drag while the skeleton turns)
const drawStage = () => {
  const st = root.querySelector('.at-stage'); if (!st) return;
  const { opts } = view(); st.innerHTML = fig(plate, opts);
  if (spin !== null) { const p = plate, i = root.querySelector('#at-spin'); if (i) { i.value = spin; i.setAttribute('aria-valuetext', `${spinName(p)}, ${p.spin.deg} degrees`); } const o = root.querySelector('#at-deg'); if (o) o.textContent = spinName(p); root.querySelectorAll('[data-spin]').forEach(b => b.setAttribute('aria-pressed', String(+b.dataset.spin === spin))); }
};
const render = () => {
  const { opts, side } = view();
  const missed = Object.keys(S.miss).filter(id => sys.I[id]).length;
  root.innerHTML = `${bar()}<div class="at-main${mode === 'drill' ? ' drill' : ''}" style="--c:${sys.color}"><div class="at-stage">${fig(plate, opts)}</div><div class="at-side">${side}</div></div>
  <div class="at-prog"><h3>Atlas progress</h3><p class="mut">Saved in this browser only.${missed ? ` ${missed} ${sys.label.toLowerCase()} missed in quizzes; they come up first next time.` : ''}</p><div class="prog">${progress()}</div></div>`;
  if (fitNext) { fitNext = false; const f = root.querySelector('.at-fig'); window.MBLEX_ZOOM?.fit(f, fitRect(false), true); }
};

const reset = () => {
  const missFirst = a => [...a.filter(x => S.miss[x.id]), ...a.filter(x => !S.miss[x.id])];
  if (mode === 'name' || mode === 'find') { quiz = newQuiz(mode); quiz.items = missFirst(quiz.items); }
  if (mode === 'drag') drag = newDrag();
  if (mode === 'cards') { card = newCards(); card.items = missFirst(card.items); }
  if (mode === 'drill') { dq = newDrill(); frame(); }
};
const go = () => { reset(); render(); };

// unselect (Explore): tap the part again, tap an empty spot on the picture, the × button or Esc.
// Focus goes back to the part on the picture (or the list name) so keyboard users keep their place.
const clear = () => {
  if (!sel) return; const id = sel; sel = null; fitNext = true; render();
  const back = root.querySelector(`.at-fig g.mk.rg[data-id="${id}"], .at-fig g.mk[data-id="${id}"][tabindex="0"]`) || root.querySelector(`[data-pick="${id}"]`);
  back?.focus({ preventScroll: true });
};

// 360: stop the autoplay, leave the turntable, turn to the nearest frame that shows a structure
const stopPlay = () => { clearInterval(playT); playT = null; };
const exitSpin = () => { if (spin === null) return; stopPlay(); const deg = plate.spin?.deg ?? 0; spin = null; const fl = platesFor(sys); plate = (deg > 90 && deg < 270 ? fl.find(p => /back/.test(p.id)) : null) || fl[0]; };
const turnTo = id => { if (spin === null || plate.markers[id]) return; const fr = spinFrames(sys), n = fr.length; for (let d = 1; d <= n / 2; d++) for (const j of [(spin + d) % n, (spin - d + n) % n]) if (fr[j].markers[id]) { spin = j; plate = fr[j]; return; } };
const setSpin = i => { const fr = spinFrames(sys); spin = (i + fr.length) % fr.length; plate = fr[spin]; };
const pick = id => {
  if (mode === 'explore') { if (sel === id) { clear(); return; } sel = id; turnTo(id); fitNext = true; render(); return; }
  if (mode === 'find' && quiz.ans < 0) {
    const x = quiz.items[quiz.i]; if (!x) return;
    if (id === x.id) { quiz.ans = 1; quiz.ok = !quiz.wrong; if (quiz.ok) quiz.right++; record(x.id, quiz.ok); }
    else { quiz.wrong = id; }
    if (quiz.ans >= 0 && quiz.i + 1 >= quiz.items.length) finishQuiz();
    render(); return;
  }
  if (mode === 'drag' && drag.pick) place(drag.pick, id);
};
const place = (chip, id) => {
  if (chip === id) { drag.done[id] = 1; drag.bad = null; record(id, true); }
  else { drag.tries++; drag.bad = id; record(chip, false); }
  drag.pick = null; render();
};

root.addEventListener('click', e => {
  const b = e.target.closest('button, g.mk');
  // a tap on the picture that misses every part clears the selection (a drag to pan never gets here)
  if (!b) { if (mode === 'explore' && sel && e.target.closest('.at-fig svg')) clear(); return; }
  const d = b.dataset;
  if (d.plate) { exitSpin(); plate = PL.find(p => p.id === d.plate); fitNext = true; go(); return; }
  if (d.mode) { mode = d.mode; if (mode === 'cards' || mode === 'drill') exitSpin(); go(); return; }
  if (d.spin !== undefined) { setSpin(+d.spin); drawStage(); return; }
  if (d.pick && mode === 'explore' && sel === d.pick) { clear(); return; }
  if (d.pick) { const x = sys.I[d.pick]; if (!onPlate(plate, x.id)) { exitSpin(); plate = platesFor(sys).find(p => onPlate(p, x.id)) || plate; } if (mode === 'cards' || mode === 'drill') exitSpin(); sel = x.id; turnTo(x.id); mode = 'explore'; fitNext = true; render(); root.querySelector('.at-stage')?.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); return; }
  if (d.id && b.matches('g.mk')) { pick(d.id); return; }
  if (d.df) { dfield = d.df; go(); return; }
  if (d.do !== undefined && dq && dq.ans < 0) { const it = dq.items[dq.i]; dq.ans = +d.do; const ok = dq.opts[dq.ans].ok; if (ok) dq.right++; S.dr[dkey(it.x.id, it.f)] = ok ? 1 : 0; save(); render(); root.querySelector('[data-a="dnext"]')?.focus({ preventScroll: true }); return; }
  if (d.chip) { drag.pick = drag.pick === d.chip ? null : d.chip; render(); return; }
  if (d.o !== undefined && quiz && quiz.ans < 0) { const x = quiz.items[quiz.i]; quiz.ans = +d.o; quiz.ok = quiz.opts[quiz.ans].id === x.id; if (quiz.ok) quiz.right++; record(x.id, quiz.ok); if (quiz.i + 1 >= quiz.items.length) finishQuiz(); render(); return; }
  const a = d.a;
  if (a === 'clear') { clear(); return; }
  if (a === 'known') { if (S.known[d.id]) delete S.known[d.id]; else S.known[d.id] = 1; save(); render(); }
  if (a === 'labels') { labels = !labels; render(); }
  if (a === 'focus') { focusOn = !focusOn; fitNext = true; render(); }
  if (a === 'zfit') { window.MBLEX_ZOOM?.fit(root.querySelector('.at-fig'), fitRect(true), true); }
  if (a === 'spin') { if (spin === null) { const fr = spinFrames(sys), back = /back/.test(plate.id) ? 180 : 0; setSpin(Math.max(0, fr.findIndex(f => f.spin.deg === back))); turnTo(sel); } else exitSpin(); fitNext = true; render(); }
  if (a === 'spin-l' || a === 'spin-r') { stopPlay(); setSpin(spin + (a === 'spin-r' ? 1 : -1)); drawStage(); }
  if (a === 'spin-play') { if (playT) stopPlay(); else playT = setInterval(() => { if (!root.isConnected || window.MBLEX_VIEWS?.current?.() !== 'atlas' || spin === null) return stopPlay(); setSpin(spin + 1); drawStage(); }, 240); render(); root.querySelector('[data-a="spin-play"]')?.focus({ preventScroll: true }); }
  if (a === 'next') { quiz.i++; quiz.ans = -1; quiz.opts = null; quiz.wrong = null; quiz.ok = undefined; render(); }
  if (a === 'again') go();
  if (a === 'reveal') { const x = quiz.items[quiz.i]; quiz.ans = 0; quiz.ok = false; record(x.id, false); if (quiz.i + 1 >= quiz.items.length) finishQuiz(); render(); }
  if (a === 'dnext') { dq.i++; dq.ans = -1; dq.opts = null; frame(); render(); root.querySelector('.opt, [data-a="again"]')?.focus({ preventScroll: true }); }
  if (a === 'flip') { card.flip = !card.flip; render(); }
  if (a === 'cnext') { const x = card.items[card.i]; if (d.k === '1') { S.known[x.id] = 1; delete S.miss[x.id]; } else { delete S.known[x.id]; S.miss[x.id] = 1; } save(); card.i = (card.i + 1) % card.items.length; card.flip = false; render(); }
});
root.addEventListener('keydown', e => { const g = e.target.closest?.('g.mk'); if (g && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); pick(g.dataset.id); } });
// hover shading for mouse and pen only: on touch the tap selects, and a hover left behind would mark the wrong bone
root.addEventListener('pointerover', e => { if (e.pointerType === 'touch') return; const g = e.target.closest?.('g.mk'); root.querySelectorAll('g.mk.hov').forEach(x => x.classList.remove('hov')); if (g) root.querySelectorAll(`g.mk[data-id="${g.dataset.id}"]`).forEach(x => x.classList.add('hov')); });
root.addEventListener('input', e => {
  if (e.target.id === 'at-spin') { stopPlay(); setSpin(+e.target.value); drawStage(); return; }
  if (e.target.id === 'at-q') { q = e.target.value; const pos = e.target.selectionStart; keepSel(); reset(); fitNext = true; render(); const i = document.getElementById('at-q'); i.focus(); i.setSelectionRange(pos, pos); }
});
root.addEventListener('change', e => {
  if (e.target.id === 'at-g') { grp = e.target.value; keepSel(); fitNext = true; go(); }
  if (e.target.id === 'at-sys') { exitSpin(); sys = SYS.find(s => s.id === e.target.value) || sys; plate = platesFor(sys)[0]; sel = null; grp = ''; q = ''; dfield = 'mixed'; fitNext = true; go(); root.querySelector('#at-sys')?.focus({ preventScroll: true }); }
});
// drag sideways on the picture to turn the skeleton (when it isn't zoomed, so a drag never fights panning)
let turn = null;
root.addEventListener('pointerdown', e => { const sv = e.target.closest?.('.at-fig.spun > svg'); if (!sv || sv.parentElement.classList.contains('zoomed') || (e.pointerType === 'mouse' && e.button)) return; turn = { id: e.pointerId, x: e.clientX, i: spin, moved: false }; });
root.addEventListener('pointermove', e => { if (!turn || e.pointerId !== turn.id || spin === null) return; const dx = e.clientX - turn.x;
  if (!turn.moved && Math.abs(dx) > 12) { turn.moved = true; stopPlay(); }
  if (turn.moved) { const k = Math.round(dx / 26), n = spinFrames(sys).length, j = ((turn.i + k) % n + n) % n; if (j !== spin) { setSpin(j); drawStage(); } } });
const endTurn = () => { if (turn?.moved) { const stop = ev => { ev.stopPropagation(); ev.preventDefault(); }; document.addEventListener('click', stop, { capture: true, once: true }); setTimeout(() => document.removeEventListener('click', stop, true), 0); } turn = null; };
root.addEventListener('pointerup', endTurn); root.addEventListener('pointercancel', endTurn);
// Esc unselects while the By structure pane is showing (not while typing, and not when Esc is closing a dialog)
const paneEl = root.closest('[data-atlas-pane]');
document.addEventListener('keydown', e => {
  if (e.key !== 'Escape' || e.defaultPrevented || mode !== 'explore' || !sel) return;
  if (window.MBLEX_VIEWS?.current?.() !== 'atlas' || paneEl?.hidden || document.querySelector('dialog[open]')) return;
  if (e.target.closest?.('input, select, textarea')) return;
  e.preventDefault(); clear();
});
// drag and drop for label chips
root.addEventListener('dragstart', e => { const c = e.target.closest?.('[data-chip]'); if (c) { e.dataTransfer.setData('text/plain', c.dataset.chip); drag.pick = c.dataset.chip; } });
root.addEventListener('dragover', e => { if (e.target.closest?.('g.mk')) e.preventDefault(); });
root.addEventListener('drop', e => { const g = e.target.closest?.('g.mk'); if (!g || mode !== 'drag') return; e.preventDefault(); place(e.dataTransfer.getData('text/plain') || drag.pick, g.dataset.id); });

// expose a tiny API for other modules (e.g. a future global search)
window.MBLEX_ATLAS = { systems: SYS.map(s => ({ id: s.id, label: s.label, count: s.items.length })), progress: () => progress(),
  // search.js: open one structure in Explore mode on a plate that shows it
  show: id => { const s = SYS.find(y => y.I[id]); if (!s) return false;
    exitSpin(); sys = s; grp = ''; q = ''; mode = 'explore'; plate = platesFor(sys).find(p => onPlate(p, id)) || platesFor(sys)[0]; go(); sel = id; fitNext = true; render();
    const el = root.querySelector('.at-stage') || root; window.MBLEX_VIEWS?.reveal(el); el.scrollIntoView({ block: 'start' }); return true; } };
go();
if (pending) { window.MBLEX_ATLAS.show(pending); pending = null; }
})();
