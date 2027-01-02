/*
 * MBLEx study guide app.
 * Content lives in /data (JSON + SVG diagrams). This file only renders it.
 * Data comes from window.MBLEX_DATA when the single-file build inlines it,
 * otherwise it is fetched from data/ (needs a local web server; see README).
 */
(async () => {
const $ = id => document.getElementById(id);
// Content is plain text (validate.py rejects markup in it), so escape everything taken from data/ before it goes into innerHTML.
const esc = t => String(t ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

async function loadData() {
  if (window.MBLEX_DATA) return window.MBLEX_DATA;
  const get = (p, text) => fetch(p).then(r => { if (!r.ok) throw new Error(`${p}: ${r.status}`); return text ? r.text() : r.json(); });
  const index = await get('data/areas.json');
  const areas = await Promise.all(index.areas.map(async a => ({ ...a, ...(await get('data/' + a.file)) })));
  const plan = await get('data/study-plan.json');
  // why each wrong option is wrong: data/rationales/<area>.json, keyed by question id and option text
  await Promise.all(areas.map(async a => { try { a.rationales = (await get(`data/rationales/${a.id}.json`)).rationales; } catch (e) { a.rationales = []; } }));
  let diagrams = [];
  try {
    const reg = await get('data/diagrams.json');
    diagrams = await Promise.all(reg.diagrams.map(async d => ({ ...d, svg: await get('data/' + d.file, true) })));
  } catch (e) { console.warn('diagrams not loaded', e); }
  return { areas, plan, diagrams };
}

let DATA;
try { DATA = await loadData(); }
catch (e) {
  $('panel').innerHTML = `<p><strong>Couldn't load the study content.</strong></p><p class="mut">Opening index.html straight from disk blocks data files. Run <code>python3 -m http.server</code> in the repo folder and open http://localhost:8000, or open <code>dist/mblex-study-guide.html</code> instead. (${e.message})</p>`;
  return;
}
window.MBLEX_DATA = window.MBLEX_DATA || DATA; // search.js reads the same content in dev, where it was fetched

const art = window.MBLEX_ART;
const star = id => window.MBLEX_STARS ? window.MBLEX_STARS.btn(id) : ''; // assets/js/stars.js
const live = x => x.status !== 'retired';
const DG = {}; (DATA.diagrams || []).forEach(d => { DG[d.id] = d; });
const RN = {}; DATA.areas.forEach(a => (a.rationales || []).forEach(r => { RN[r.id] = r.why || {}; }));
const D = DATA.areas.slice().sort((a, b) => b.weight - a.weight || a.order - b.order).map(a => ({
  id: a.id, n: esc(a.name), s: esc(a.short), w: a.weight, c: esc(a.color),
  t: (a.topics || []).filter(live).map(x => ({ ...x, title: esc(x.title), body: (x.body || []).map(esc) })),
  f: a.facts.filter(live).map(x => esc(x.text)),
  k: a.flashcards.filter(live).map(x => ({ id: x.id, f: esc(x.front), b: esc(x.back), dg: x.diagram, hl: x.highlight, st: x.status, rb: x.reviewedBy, tg: Array.isArray(x.tags) ? x.tags : [], raw: x.front, tf: x.front, tb: x.back })),
  q: a.questions.filter(live).map(x => ({ id: x.id, stem: esc(x.stem), options: x.options.map(esc), notes: x.options.map(o => RN[x.id]?.[o] ? esc(RN[x.id][o]) : ''), answer: x.answer, why: esc(x.explanation), tg: Array.isArray(x.tags) ? x.tags : [], dg: x.diagram, hl: x.highlight, st: x.status, rb: x.reviewedBy, raw: x.stem })),
  g: (DATA.diagrams || []).filter(d => d.area === a.id)
}));
// review status badge and "flag this item" link (opens a prefilled GitHub issue labelled content-flag)
const REPO = 'https://github.com/shizrah/mblex-study-guide';
const badge = x => x.st === 'reviewed'
  ? `<span class="rvb ok" title="Passed the content review checklist${x.rb ? ` (checked by ${esc(x.rb)})` : ''}">&#10003; Reviewed</span>`
  : '<span class="rvb" title="Cited, but not yet through the full review checklist">Draft</span>';
// 3D-render credits (Z-Anatomy, BodyParts3D) are listed under About > Sources > Image credits, not under each picture
const RENDERED = /^Rendered for this guide/;
const flag = (x, area) => { const t = `Flag: ${x.id}`, b = `**Item:** \`${x.id}\` (${area})\n**Text:** ${String(x.raw || '').slice(0, 300)}\n\n**What looks wrong?**\n\n\n**Source or reason (optional):**\n`;
  return `<a class="flg" href="${esc(`${REPO}/issues/new?labels=content-flag&title=${encodeURIComponent(t)}&body=${encodeURIComponent(b)}`)}" target="_blank" rel="noopener" title="Report a possible error in this item (opens GitHub)">Flag this item</a>`; };
const byId = {}; D.forEach(d => d.q.forEach(q => { byId[q.id] = [d, q]; }));

// saved state (this browser only)
const K = 'mblex-guide-v1';
let S = {}; try { S = JSON.parse(localStorage.getItem(K)) || {}; } catch (e) { S = {}; }
S.best = S.best || {}; S.kc = S.kc || {}; S.miss = S.miss || {}; S.mt = S.mt || {}; S.tap = S.tap || {};
if (S.known && !S.kcMigrated) { // v1 stored known cards by position; convert to card ids once
  D.forEach(d => (S.known[d.id] || []).forEach(i => { if (d.k[i]) S.kc[d.k[i].id] = 1; }));
  S.kcMigrated = 1;
}
// motion: a per-device choice (not synced). Unset follows the system's reduced-motion setting;
// 'reduce' or 'full' overrides it. html.rm switches off every CSS animation and transition (styles.css).
const MK = 'mblex-motion-v1', osCalm = matchMedia('(prefers-reduced-motion: reduce)');
const motionPref = () => { try { return localStorage.getItem(MK); } catch (e) { return null; } };
const calm = () => { const p = motionPref(); return p === 'reduce' || (p !== 'full' && osCalm.matches); };
const applyMotion = () => { const c = calm(); document.documentElement.classList.toggle('rm', c); const b = $('rm'); if (b) b.checked = c; };
const setMotion = reduce => { try { if (reduce === osCalm.matches) localStorage.removeItem(MK); else localStorage.setItem(MK, reduce ? 'reduce' : 'full'); } catch (e) {} applyMotion(); };
osCalm.addEventListener?.('change', applyMotion);
$('rm')?.addEventListener('change', e => setMotion(e.target.checked));
applyMotion();
const PZ = new Set(); // diagrams whose looping motion is paused (this visit only)
const save = () => { try { localStorage.setItem(K, JSON.stringify(S)); } catch (e) { window.MBLEX_SAVEFAIL?.(e); } };
save();

const pl = (n, w) => `${n} ${w}${n === 1 ? '' : /(s|sh|ch|x)$/.test(w) ? 'es' : 's'}`;
const sh = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const svg = (d, cls) => `<svg viewBox="0 0 200 150" role="img" aria-label="${d.s} illustration"${cls ? ` class="${cls}"` : ''}>${art[d.id] ? art[d.id](d.c) : ''}</svg>`;
const pd = s => { const [y, m, d] = s.split('-').map(Number); return new Date(y, m - 1, d); };
const today = () => { const t = new Date(); return new Date(t.getFullYear(), t.getMonth(), t.getDate()); };
const mkQ = (d, q) => ({ d, id: q.id, text: q.stem, dg: q.dg, hl: q.hl, st: q.st, rb: q.rb, raw: q.raw, o: sh(q.options.map((t, i) => ({ t, ok: i === q.answer, n: q.notes?.[i] || '' }))), why: q.why });
// after answering: each option shows why it is right or wrong (rationale text is escaped at load)
// a: chosen index, -1 not answered yet (options live), -2 not answered but show the key (answer review)
const optsHTML = (q, a) => q.o.map((o, j) => `<button class="opt${a === -1 ? '' : o.ok ? ' right' : j === a ? ' wrong' : ''}" data-o="${j}"${a === -1 ? '' : ' disabled'}>${o.t}${a !== -1 && o.n && !o.ok ? `<span class="on"><b>${j === a ? 'Why this is wrong' : 'Why not'}:</b> ${o.n}</span>` : ''}</button>`).join('');
// answer history for weak-area targeting and the readiness estimate (assets/js/study.js reads it)
const SK = 'mblex-stats-v1';
const stats = () => { let x; try { x = JSON.parse(localStorage.getItem(SK)) || {}; } catch (e) { x = {}; } x.q = x.q || {}; x.mocks = x.mocks || {}; return x; };
const saveStats = x => { try { localStorage.setItem(SK, JSON.stringify(x)); } catch (e) { window.MBLEX_SAVEFAIL?.(e); } };
const logAnswer = (id, ok) => { const x = stats(), r = x.q[id] || { n: 0, r: 0 }; r.n++; if (ok) r.r++; r.ok = ok ? 1 : 0; r.t = Date.now(); x.q[id] = r; saveStats(x); };
const missCount = d => d ? d.q.filter(q => S.miss[q.id]).length : Object.keys(S.miss).filter(id => byId[id]).length;
const record = (q, ok) => { if (ok) delete S.miss[q.id]; else S.miss[q.id] = 1; save(); logAnswer(q.id, ok); document.dispatchEvent(new CustomEvent('mblex:answer')); if (!T && !MQ) tview(); };

// diagrams: mode 'show' (labels visible), 'quiz' (tap to reveal), 'drag' (drag names onto markers),
// 'tap' (find it: "Tap the axilla" on the bare art), 'hl' (one label marked, all text hidden). Diagrams with `steps` animate in 'show'/'anim' mode.
// On the live site most diagrams are not in the page: build.py ships each as data/diagrams/<id>.js
// (g.src) with its size, labels and flags. fig() then draws a same-size placeholder, loads the script
// once the placeholder nears the screen, and MBLEX_DG swaps every placeholder for the real figure when the art arrives.
const DGL = {};
const dgLoad = id => { const g = DG[id]; if (DGL[id]) return; DGL[id] = 1;
  const s = document.createElement('script'); s.src = g.src; s.async = true;
  s.onerror = () => { DGL[id] = 0; s.remove(); document.querySelectorAll(`.dgp[data-pend="${id}"]`).forEach(p => { p.classList.add('err'); p.innerHTML = `<button type="button" class="btn" data-dgr="${id}">Couldn't load this diagram. Try again</button>`; }); };
  document.head.appendChild(s); };
window.MBLEX_DG = (id, svg) => { const g = DG[id]; if (!g || g.svg) return; g.svg = svg;
  document.querySelectorAll(`.dgp[data-pend="${id}"]`).forEach(p => { const box = p.parentNode, t = document.createElement('template');
    t.innerHTML = fig(id, p.dataset.m, p.dataset.h || undefined); p.replaceWith(t.content); markHL(box); tapInit(box); }); };
// start loading a diagram when its placeholder comes near the screen, so hidden views and long pages don't fetch art nobody sees
const dgIO = 'IntersectionObserver' in window ? new IntersectionObserver(es => es.forEach(x => { if (x.isIntersecting) { dgIO.unobserve(x.target); dgLoad(x.target.dataset.pend); } }), { rootMargin: '800px 0px' }) : null;
const dgScan = root => (root.matches?.('.dgp') ? [root] : []).concat([...(root.querySelectorAll?.('.dgp') || [])]).forEach(p => dgIO ? dgIO.observe(p) : dgLoad(p.dataset.pend));
new MutationObserver(ms => ms.forEach(m => m.addedNodes.forEach(n => { if (n.nodeType === 1) dgScan(n); }))).observe(document.body, { childList: true, subtree: true });
document.addEventListener('click', e => { const b = e.target.closest('[data-dgr]'); if (!b) return; const p = b.closest('.dgp'); p.classList.remove('err'); p.textContent = ''; dgLoad(b.dataset.dgr); });
const fig = (id, mode, hl) => {
  const g = DG[id]; if (!g) return '';
  if (!g.svg) { if (!g.src) return ''; return `<div class="dgp" data-pend="${id}" data-m="${mode}"${hl ? ` data-h="${esc(hl)}"` : ''} style="aspect-ratio:${g.ar}" role="img" aria-label="${esc(g.alt)} (loading)"></div>`; }
  const an = g.steps && (mode === 'show' || mode === 'anim');
  // quiz, drag and find-it modes put focusable markers inside the svg, which an img role may not contain
  const role = mode === 'quiz' || mode === 'drag' || mode === 'tap' ? 'group' : 'img';
  let raw = g.svg.replace(/<\?xml[^>]*>/, '').replace('<svg ', `<svg role="${role}" aria-label="${esc(g.alt)}" `);
  if (an) raw = raw.replace(/class="an ([\w-]+)[^"]*"/, 'class="an $1 st1"');
  const n = (raw.match(/class="lbl"/g) || []).length;
  if (mode === 'quiz' || mode === 'drag') { let i = 0; raw = raw.replace(/<g class="lbl"/g, () => `<g class="lbl" tabindex="0" role="button" aria-label="Marker ${++i} of ${n}"`)
    // a larger see-through circle under each dot, so the dots are easy to hit with a finger (sized in CSS)
    .replace(/<circle class="dot" cx="([\d.]+)" cy="([\d.]+)"/g, '<circle class="hit" cx="$1" cy="$2" r="18"/>$&'); }
  const cls = ({ quiz: 'quiz', drag: 'quiz drag', tap: 'tap', hl: 'hlm' }[mode] || '') + (PZ.has(id) ? ' mo-off' : '');
  // looping art (CSS animation ... infinite) gets a Pause motion button; hidden when motion is reduced, since nothing loops then
  const mo = /animation:[^;}]*infinite/.test(g.svg) ? `<button type="button" class="btn mo" data-mo>${PZ.has(id) ? 'Resume motion' : 'Pause motion'}</button>` : '';
  const ctl = an ? `<div class="anc"><button class="btn" data-an="prev" disabled>Back</button><button class="btn pri" data-an="play">Play steps</button><button class="btn" data-an="next">Next</button><span class="mut stp">Step 1 of ${g.steps.length}</span>${mo}</div><p class="stc" aria-live="polite">${esc(g.steps[0])}</p>`
    : mo ? `<div class="anc lp">${mo}</div>` : '';
  const tip = mode === 'quiz' ? ` · <span class="rv">0 of ${n} labels shown</span> · tap a dot to reveal its name`
    : mode === 'drag' ? ` · <span class="rv">0 of ${n} placed</span> · drag each name onto its marker, or tap a name and then a marker` : '';
  return (mode === 'tap' ? `<div class="tq" data-g="${id}"></div>` : '') + `<figure class="dg ${cls}" data-dg="${id}"${hl ? ` data-hl="${esc(hl)}"` : ''}${an ? ' data-step="1"' : ''}>${raw}${ctl}
  <figcaption>${mode === 'hl' ? '' : `<strong>${esc(g.title)}</strong>`}${tip}${(mode === 'show' || mode === 'anim') && !RENDERED.test(g.credit || '') ? ` · <span class="mut">${esc(g.credit)}</span>` : ''}</figcaption></figure>`
    + (mode === 'tap' ? `<div class="tqf" data-g="${id}" aria-live="polite"></div>` : '')
    + (mode === 'drag' ? `<div class="bank" data-g="${id}">${sh([...raw.matchAll(/data-label="([^"]*)"/g)].map(m => m[1])).map(l => `<button class="chip" data-lab="${l}">${l}</button>`).join('')}</div>` : '');
};
const markHL = root => root.querySelectorAll('figure.hlm[data-hl]').forEach(f => f.querySelectorAll('.lbl').forEach(l => l.classList.toggle('hl', l.dataset.label === f.dataset.hl)));
const reveal = (f, all) => { const ls = f.querySelectorAll('.lbl'); if (all !== undefined) ls.forEach(l => l.classList.toggle('show', all)); const n = f.querySelectorAll('.lbl.show').length; const r = f.querySelector('.rv'); if (r) r.textContent = `${n} of ${ls.length} labels shown`; };

// find it ('tap' mode): "Tap the axilla" on the diagram itself, with every label hidden.
// Find it is switched off for now (Dec 14, 2026): the code, the diagrams' `reg` hit outlines and saved bests (S.tap) all stay.
// To bring it back on every diagram set FIND_IT = true; for only some, list their ids in FIND_IT_ON, e.g. ['asmt-soap'].
const FIND_IT = false, FIND_IT_ON = [];
const findItOn = id => FIND_IT || FIND_IT_ON.includes(id);
// Hit areas follow the structure: an optional outline in the SVG (<path class="reg" data-for="Label">)
// wins; otherwise the tap goes to the nearest label anchor (the structure end of its leader line, or
// its dot) within reach. Keyboard: Tab to each spot, Enter to choose. Best score per diagram is saved.
const TQ = {}, SVGNS = 'http://www.w3.org/2000/svg';
const tapPt = (sv, el, x, y) => { const a = el.getScreenCTM(), b = sv.getScreenCTM(); return a && b ? new DOMPoint(x, y).matrixTransform(a).matrixTransform(b.inverse()) : { x, y }; };
const tapInit = root => root.querySelectorAll('figure.tap').forEach(f => {
  const sv = f.querySelector(':scope > svg'), vb = (sv.getAttribute('viewBox') || '0 0 100 100').split(/[\s,]+/).map(Number), size = Math.max(vb[2], vb[3]);
  const regs = [...sv.querySelectorAll('.reg[data-for]')], tg = document.createElementNS(SVGNS, 'g'); tg.setAttribute('class', 'tgt');
  const T = [...f.querySelectorAll('.lbl')].map((l, k, all) => {
    const name = l.dataset.label, d = l.querySelector('.dot'), ln = l.querySelector('line, path, polyline'); let x = +d?.getAttribute('cx') || 0, y = +d?.getAttribute('cy') || 0;
    if (ln?.getTotalLength) { const e = [0, ln.getTotalLength()].map(t => ln.getPointAtLength(t)); ({ x, y } = e.sort((p, q) => Math.hypot(q.x - x, q.y - y) - Math.hypot(p.x - x, p.y - y))[0]); }
    let pt = tapPt(sv, l, x, y), el;
    const reg = regs.find(r => r.dataset.for === name), a = reg?.getScreenCTM(), b = sv.getScreenCTM();
    if (reg && a && b) { // copy the outline above the art, in root coordinates, so it takes taps and shows the answer on top
      const m = b.inverse().multiply(a), bb = reg.getBBox(); el = reg.cloneNode(false); el.removeAttribute('class'); el.classList.add('rg');
      el.setAttribute('transform', `matrix(${m.a} ${m.b} ${m.c} ${m.d} ${m.e} ${m.f})`); pt = new DOMPoint(bb.x + bb.width / 2, bb.y + bb.height / 2).matrixTransform(m);
    } else { el = document.createElementNS(SVGNS, 'circle'); el.setAttribute('cx', pt.x); el.setAttribute('cy', pt.y); el.setAttribute('r', size * 0.028); }
    tg.appendChild(el); el.classList.add('tt'); el.dataset.t = k; el.setAttribute('tabindex', '0'); el.setAttribute('role', 'button'); el.setAttribute('aria-label', `Spot ${k + 1} of ${all.length}`);
    return { name, l, el, x: pt.x, y: pt.y };
  });
  sv.appendChild(tg);
  const st = TQ[f.dataset.dg] = TQ[f.dataset.dg]?.order.length === T.length ? TQ[f.dataset.dg] : { order: sh(T.map((_, k) => k)), i: 0, right: 0 };
  f._tq = { st, T, reach: size * (regs.length ? 0.04 : 0.09) }; tapShow(f);
});
const tapNear = (f, p) => { let best = -1, bd = f._tq.reach; f._tq.T.forEach((t, k) => { const dd = Math.hypot(t.x - p.x, t.y - p.y); if (dd < bd) { bd = dd; best = k; } }); return best; };
const tapShow = f => {
  const { st, T } = f._tq, n = T.length, top = f.parentElement.querySelector(`.tq[data-g="${f.dataset.dg}"]`), box = f.parentElement.querySelector(`.tqf[data-g="${f.dataset.dg}"]`);
  T.forEach(t => { t.l.classList.remove('show', 'nol'); t.el.classList.remove('on', 'no'); });
  if (st.i >= n) { const p = Math.round(st.right / n * 100), id = f.dataset.dg, best = S.tap[id];
    if (!st.saved) { st.saved = 1; S.tap[id] = Math.max(best || 0, p); save(); }
    top.innerHTML = `<p class="mut">Find it · all ${n} done</p>`;
    box.innerHTML = `<p class="tq-q">You found ${st.right} of ${n} on the first try (${p}%).</p><div class="row"><span class="mut">Best so far ${S.tap[id]}%</span><button class="btn pri" data-tq="again">Try again</button></div>`; return; }
  const t = T[st.order[st.i]], w = st.wrong >= 0 ? T[st.wrong] : null;
  if (st.ans) { t.l.classList.add('show'); t.el.classList.add('on'); }
  if (w && !st.ans) { w.l.classList.add('show', 'nol'); w.el.classList.add('no'); }
  const msg = st.ans ? `<div class="why"><strong>${st.ok ? 'Correct.' : 'Here it is.'}</strong> The ${esc(t.name)} is outlined on the diagram.</div><div class="row"><span class="sp"></span><button class="btn pri" data-tq="next">${st.i + 1 < n ? 'Next' : 'See score'}</button></div>`
    : st.wrong === undefined ? '' : `<p class="mut">${w ? `Not that one: that's the ${esc(w.name)}.` : "That spot isn't one of the labelled structures."} Try again, or <button class="lnk" data-tq="show">show me</button>.</p>`;
  top.innerHTML = `<p class="mut">Find it · ${st.i + 1} of ${n} · ${st.right} right${S.tap[f.dataset.dg] !== undefined ? ` · best ${S.tap[f.dataset.dg]}%` : ''}</p><p class="tq-q">Tap the <strong>${esc(t.name)}</strong></p>`;
  box.innerHTML = msg;
};
const tapPick = (f, k) => { const st = f._tq?.st; if (!st || st.ans || st.i >= f._tq.T.length) return;
  if (k === st.order[st.i]) { st.ans = 1; st.ok = !st.missed; if (st.ok) st.right++; } else { st.missed = 1; st.wrong = k; }
  tapShow(f); if (st.ans) f.parentElement.querySelector(`.tqf[data-g="${f.dataset.dg}"] [data-tq=next]`)?.focus({ preventScroll: true }); };
const tapAct = (b, f) => { const st = f._tq.st, a = b.dataset.tq;
  if (a === 'show') { st.ans = 1; st.ok = false; }
  if (a === 'next') { st.i++; st.ans = 0; st.missed = 0; delete st.wrong; delete st.ok; }
  if (a === 'again') Object.assign(st, { order: sh(st.order), i: 0, right: 0, ans: 0, missed: 0, saved: 0, wrong: undefined, ok: undefined });
  tapShow(f); if (a !== 'show') f.querySelector('.tt')?.focus({ preventScroll: true }); };

// animated diagrams: step through with Back / Next, or Play to advance automatically
const setStep = (f, k) => {
  const g = DG[f.dataset.dg], n = g.steps.length; k = Math.max(1, Math.min(n, k)); f.dataset.step = k;
  const sv = f.querySelector('svg'), base = sv.getAttribute('class').split(' ').filter(c => !/^st\d+$/.test(c));
  for (let i = 1; i <= k; i++) base.push('st' + i);
  sv.setAttribute('class', base.join(' '));
  f.querySelector('.stc').textContent = g.steps[k - 1];
  f.querySelector('.stp').textContent = `Step ${k} of ${n}`;
  f.querySelector('[data-an=prev]').disabled = k === 1; f.querySelector('[data-an=next]').disabled = k === n;
};
const stopPlay = f => { clearInterval(f._t); f._t = null; const b = f.querySelector('[data-an=play]'); if (b) b.textContent = 'Play steps'; };

// drag-and-drop labelling
let sel = null, drag = null;
const nearLbl = (f, x, y) => { let best = null, bd = 44; const sr = f.querySelector('svg').getBoundingClientRect(); if (x < sr.left || x > sr.right || y < sr.top || y > sr.bottom) return null; f.querySelectorAll('.lbl:not(.show) .dot').forEach(d => { const r = d.getBoundingClientRect(), dd = Math.hypot(r.x + r.width / 2 - x, r.y + r.height / 2 - y); if (dd < bd) { bd = dd; best = d.closest('.lbl'); } }); return best; };
const dragStatus = f => { const ls = f.querySelectorAll('.lbl'), k = f.querySelectorAll('.lbl.show').length, m = +f.dataset.miss || 0, r = f.querySelector('.rv');
  if (r) r.textContent = k === ls.length ? `All ${ls.length} placed with ${pl(m, 'wrong try')}` : `${k} of ${ls.length} placed${m ? ` · ${pl(m, 'wrong try')}` : ''}`; };
const place = (chip, l) => {
  const f = l.closest('figure'); if (l.classList.contains('show')) return;
  if (chip.dataset.lab === l.dataset.label) { l.classList.add('show'); chip.remove(); sel = null; }
  else { f.dataset.miss = (+f.dataset.miss || 0) + 1; [l, chip].forEach(x => { x.classList.add('no'); setTimeout(() => x.classList.remove('no'), 650); }); }
  dragStatus(f);
};
const figOf = chip => document.querySelector(`figure.drag[data-dg="${chip.closest('.bank').dataset.g}"]`);
document.addEventListener('pointerdown', e => { const c = e.target.closest('.chip'); if (!c) return; drag = { c, x: e.clientX, y: e.clientY, moved: false }; c.setPointerCapture(e.pointerId); });
document.addEventListener('pointermove', e => { if (!drag) return;
  if (!drag.moved && Math.hypot(e.clientX - drag.x, e.clientY - drag.y) > 6) { drag.moved = true; drag.g = drag.c.cloneNode(true); drag.g.classList.add('ghost'); document.body.appendChild(drag.g); }
  if (drag.moved) { drag.g.style.left = e.clientX + 'px'; drag.g.style.top = e.clientY + 'px'; if (e.clientY > innerHeight - 50) scrollBy(0, 14); else if (e.clientY < 50) scrollBy(0, -14); } });
document.addEventListener('pointerup', e => { if (!drag) return; const { c, moved, g } = drag; drag = null;
  if (moved) { g.remove(); const f = figOf(c), l = f && nearLbl(f, e.clientX, e.clientY); if (l) place(c, l); return; }
  const on = sel !== c; document.querySelectorAll('.chip[aria-pressed=true]').forEach(x => x.setAttribute('aria-pressed', 'false')); sel = on ? c : null; if (on) c.setAttribute('aria-pressed', 'true'); });
document.addEventListener('pointercancel', () => { if (drag?.g) drag.g.remove(); drag = null; });
document.addEventListener('keydown', e => { const l = e.target.closest?.('figure.quiz .lbl[tabindex]'); if (!l || !(e.key === 'Enter' || e.key === ' ')) return; e.preventDefault();
  const f = l.closest('figure'); if (f.classList.contains('drag')) { if (sel && figOf(sel) === f) { const c = sel; place(c, l); if (l.classList.contains('show')) { const next = f.closest('.pb, .test')?.querySelector(`.bank[data-g="${f.dataset.dg}"] .chip`); (next || l).focus(); } } else { const b = document.querySelector(`.bank[data-g="${f.dataset.dg}"] .chip`); if (b) b.focus(); } }
  else { l.classList.toggle('show'); reveal(f); } });
// Find it by keyboard: focusing a spot scrolls it just under the sticky tab bar, which can leave the mode buttons and the
// "Tap the ..." prompt half hidden behind the bar. Bring them back into view when the focused spot still fits on screen.
document.addEventListener('focusin', e => { const t = e.target.closest?.('figure.tap .tt'); if (!t) return;
  requestAnimationFrame(() => { const f = t.closest('figure'), row = f.parentElement?.querySelector(`.row.dgm:has([data-g="${f.dataset.dg}"])`); if (!row) return;
    const bar = $('views'), top = bar && getComputedStyle(bar).position === 'sticky' ? bar.getBoundingClientRect().bottom : 0, r = row.getBoundingClientRect(), tr = t.getBoundingClientRect(), d = r.top - top - 8;
    if (d < 0 && r.bottom > 0 && tr.bottom - d < innerHeight) scrollBy({ top: d, behavior: 'instant' }); }); });
document.addEventListener('keydown', e => { const t = e.target.closest?.('figure.tap .tt'); if (t && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); tapPick(t.closest('figure'), +t.dataset.t); } });
document.addEventListener('keydown', e => { const c = e.target.closest?.('.chip'); if (c && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); document.querySelectorAll('.chip[aria-pressed=true]').forEach(x => x.setAttribute('aria-pressed', 'false')); sel = c; c.setAttribute('aria-pressed', 'true'); figOf(c)?.querySelector('.lbl:not(.show)')?.focus(); } });

document.addEventListener('click', e => {
  const tb = e.target.closest('.tqf [data-tq]');
  if (tb) { const bx = tb.closest('.tqf'), f = bx.parentElement.querySelector(`figure.tap[data-dg="${bx.dataset.g}"]`); if (f?._tq) tapAct(tb, f); return; }
  const tf = e.target.closest('figure.tap');
  if (tf?._tq && e.target.closest('svg')) { const sv = tf.querySelector(':scope > svg'), r = e.target.closest('.tt.rg'), p = zPt(sv, e.clientX, e.clientY); if (r || p) tapPick(tf, r ? +r.dataset.t : tapNear(tf, p)); return; }
  const mb = e.target.closest('figure [data-mo]');
  if (mb) { const f = mb.closest('figure'), off = !f.classList.contains('mo-off'); f.classList.toggle('mo-off', off); if (off) PZ.add(f.dataset.dg); else PZ.delete(f.dataset.dg); mb.textContent = off ? 'Resume motion' : 'Pause motion'; return; }
  const ab = e.target.closest('figure [data-an]');
  if (ab) { const f = ab.closest('figure'), a = ab.dataset.an, n = DG[f.dataset.dg].steps.length;
    if (a === 'play') { if (f._t) { stopPlay(f); return; } if (+f.dataset.step >= n) setStep(f, 1); ab.textContent = 'Pause steps';
      f._t = setInterval(() => { if (!f.isConnected || +f.dataset.step >= n) return stopPlay(f); setStep(f, +f.dataset.step + 1); }, 3800); return; }
    stopPlay(f); setStep(f, +f.dataset.step + (a === 'next' ? 1 : -1)); return; }
  const df = e.target.closest('figure.drag');
  if (df) { if (!sel || figOf(sel) !== df) return; const l = e.target.closest('.lbl') || nearLbl(df, e.clientX, e.clientY); if (l) place(sel, l); return; }
  const l = e.target.closest('figure.quiz .lbl'); if (l) { l.classList.toggle('show'); reveal(l.closest('figure')); }
});

// zoom and pan for diagrams and atlas plates: buttons, Ctrl/pinch + wheel, two-finger pinch,
// drag to pan when zoomed, keyboard (+ - 0 and arrows while focus is in the figure).
// Works on the SVG viewBox, so labels stay crisp and hit areas keep following the art.
const ZM = new Map(), ZMAX = 6, ZSEL = 'figure.dg, figure.at-fig';
const zKey = f => f.dataset.dg || f.querySelector(':scope > svg')?.getAttribute('aria-label') || '';
const zSvg = f => f.querySelector(':scope > svg');
const zApply = f => { const z = f._z, sv = zSvg(f), b = z.vb, w = b[2] / z.s, h = b[3] / z.s;
  z.x = Math.min(Math.max(z.x, b[0]), b[0] + b[2] - w); z.y = Math.min(Math.max(z.y, b[1]), b[1] + b[3] - h);
  sv.setAttribute('viewBox', `${z.x} ${z.y} ${w} ${h}`);
  f.classList.toggle('zoomed', z.s > 1.001); if (z.s > 1.001) sv.setAttribute('tabindex', '0'); else sv.removeAttribute('tabindex');
  f.querySelector('.zl').textContent = `${Math.round(z.s * 100)}%`;
  f.querySelector('[data-zm=out]').disabled = z.s <= 1.001; f.querySelector('[data-zm=in]').disabled = z.s >= ZMAX - .001; f.querySelector('[data-zm=reset]').disabled = z.s <= 1.001;
  ZM.set(zKey(f), { s: z.s, x: z.x, y: z.y }); };
// go to scale s with the view's top-left at (x, y), animated unless motion is reduced
const zGo = (f, s, x, y, animate) => { const z = f._z; s = Math.min(ZMAX, Math.max(1, s)); cancelAnimationFrame(f._za);
  if (!animate || calm()) { z.s = s; z.x = x; z.y = y; zApply(f); return; }
  const a = { s: z.s, x: z.x, y: z.y }, t0 = performance.now(), ease = t => 1 - Math.pow(1 - t, 3);
  const step = now => { const t = Math.min(1, (now - t0) / 220), e = ease(t); z.s = a.s + (s - a.s) * e; z.x = a.x + (x - a.x) * e; z.y = a.y + (y - a.y) * e; zApply(f); if (t < 1) f._za = requestAnimationFrame(step); };
  f._za = requestAnimationFrame(step); };
// zoom to scale s, keeping svg point (px, py) fixed on screen (defaults to the view centre)
const zTo = (f, s, px, py, animate) => { const z = f._z, b = z.vb; s = Math.min(ZMAX, Math.max(1, s));
  const w0 = b[2] / z.s, h0 = b[3] / z.s; if (px === undefined) { px = z.x + w0 / 2; py = z.y + h0 / 2; }
  const k = z.s / s; zGo(f, s, px - (px - z.x) * k, py - (py - z.y) * k, animate); };
const zPt = (sv, x, y) => { const m = sv.getScreenCTM(); return m ? new DOMPoint(x, y).matrixTransform(m.inverse()) : null; };
const zPan = (f, dx, dy) => { const m = zSvg(f).getScreenCTM(); if (!m) return; f._z.x -= dx / m.a; f._z.y -= dy / m.d; zApply(f); };
const zInit = f => { const sv = zSvg(f); if (!sv || f._z) return; const vb = (sv.getAttribute('viewBox') || '').trim().split(/[\s,]+/).map(Number); if (vb.length !== 4 || vb.some(isNaN)) return;
  f._z = { vb, s: 1, x: vb[0], y: vb[1] }; f.style.position = 'relative';
  const nm = esc(f.querySelector('figcaption strong')?.textContent || sv.getAttribute('aria-label') || 'diagram');
  f.insertAdjacentHTML('afterbegin', `<div class="zm" role="group" aria-label="Zoom ${nm}" title="Pinch or Ctrl + scroll to zoom, drag to pan, + − 0 and arrow keys"><button type="button" data-zm="out" aria-label="Zoom out">&minus;</button><span class="zl" aria-live="polite">100%</span><button type="button" data-zm="in" aria-label="Zoom in">+</button><button type="button" data-zm="reset" aria-label="Reset zoom">&#x21BA;</button></div>`);
  const was = ZM.get(zKey(f)); if (was) Object.assign(f._z, was); zApply(f); };
const zScan = root => (root.matches?.(ZSEL) ? [root] : []).concat([...(root.querySelectorAll?.(ZSEL) || [])]).forEach(zInit);
new MutationObserver(ms => ms.forEach(m => m.addedNodes.forEach(n => { if (n.nodeType === 1) zScan(n); }))).observe(document.body, { childList: true, subtree: true });
// atlas: fit the view to a rectangle [x, y, w, h] in svg units, or back to 100% when r is null
window.MBLEX_ZOOM = { fit: (f, r, animate) => { if (!f) return false; zInit(f); if (!f._z) return false; const b = f._z.vb;
  const s = r ? Math.min(b[2] / r[2], b[3] / r[3]) : 1;
  if (!r || s < 1.15) { zGo(f, 1, b[0], b[1], animate); return true; }
  const k = Math.min(ZMAX, s), w = b[2] / k, h = b[3] / k; zGo(f, k, r[0] + r[2] / 2 - w / 2, r[1] + r[3] / 2 - h / 2, animate); return true; } };
document.addEventListener('click', e => { const b = e.target.closest('[data-zm]'); if (!b) return; e.stopPropagation(); const f = b.closest(ZSEL);
  const a = b.dataset.zm; zTo(f, a === 'reset' ? 1 : f._z.s * (a === 'in' ? 1.6 : 1 / 1.6), undefined, undefined, true); }, true);
document.addEventListener('wheel', e => { if (!(e.ctrlKey || e.metaKey)) return; const sv = e.target.closest?.('figure > svg'), f = sv?.parentElement; if (!f?._z) return;
  e.preventDefault(); const p = zPt(sv, e.clientX, e.clientY); zTo(f, f._z.s * Math.exp(-e.deltaY * (e.deltaMode ? 0.05 : 0.0025)), p?.x, p?.y); }, { passive: false });
// pointers: one pointer pans when zoomed, two pointers pinch
const zp = new Map(); let zg = null;
const zMid = () => { const [a, b] = [...zp.values()]; return { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2, d: Math.hypot(a.x - b.x, a.y - b.y) }; };
document.addEventListener('pointerdown', e => { const sv = e.target.closest?.('figure > svg'), f = sv?.parentElement; if (!f?._z || (e.pointerType === 'mouse' && e.button)) return;
  if (zg && zg.f !== f) return; zp.set(e.pointerId, { x: e.clientX, y: e.clientY });
  if (zp.size === 2) { const m = zMid(); zg = { f, pinch: true, d: m.d, s: f._z.s, moved: true }; [...zp.keys()].forEach(id => { try { sv.setPointerCapture(id); } catch (_) {} }); }
  else if (zp.size === 1) zg = { f, x: e.clientX, y: e.clientY, moved: false, id: e.pointerId }; });
document.addEventListener('pointermove', e => { if (!zg || !zp.has(e.pointerId)) return; const f = zg.f, sv = zSvg(f), last = zp.get(e.pointerId); zp.set(e.pointerId, { x: e.clientX, y: e.clientY });
  if (zg.pinch && zp.size === 2) { const m = zMid(), p = zPt(sv, m.x, m.y); if (zg.d > 0) zTo(f, zg.s * m.d / zg.d, p?.x, p?.y); return; }
  if (f._z.s <= 1.001) return;
  if (!zg.moved && Math.hypot(e.clientX - zg.x, e.clientY - zg.y) > 6) { zg.moved = true; try { sv.setPointerCapture(e.pointerId); } catch (_) {} f.classList.add('panning'); }
  if (zg.moved) zPan(f, e.clientX - last.x, e.clientY - last.y); });
const zUp = e => { if (!zp.delete(e.pointerId) || !zg) return; const g = zg;
  if (zp.size === 1 && g.pinch) { const [[id, p]] = [...zp]; zg = { f: g.f, x: p.x, y: p.y, moved: true, id }; return; }
  if (!zp.size) { g.f.classList.remove('panning'); zg = null; if (g.moved) { const stop = ev => { ev.stopPropagation(); ev.preventDefault(); }; document.addEventListener('click', stop, { capture: true, once: true }); setTimeout(() => document.removeEventListener('click', stop, true), 0); } } };
document.addEventListener('pointerup', zUp); document.addEventListener('pointercancel', zUp);
document.addEventListener('keydown', e => { const f = e.target.closest?.(ZSEL); if (!f?._z || !(e.target.closest('.zm') || e.target === zSvg(f)) || e.altKey || e.ctrlKey || e.metaKey) return;
  const k = e.key, st = 40; let done = true;
  if (k === '+' || k === '=') zTo(f, f._z.s * 1.6, undefined, undefined, true);
  else if (k === '-' || k === '_') zTo(f, f._z.s / 1.6, undefined, undefined, true);
  else if (k === '0') zTo(f, 1, undefined, undefined, true);
  else if (f._z.s > 1.001 && k.startsWith('Arrow')) zPan(f, k === 'ArrowLeft' ? st : k === 'ArrowRight' ? -st : 0, k === 'ArrowUp' ? st : k === 'ArrowDown' ? -st : 0);
  else done = false;
  if (done) { e.preventDefault(); e.stopImmediatePropagation(); } });

// countdown
const ex = $('exam'); ex.value = S.exam || '';
const defaultExam = DATA.plan.examTargetDefault || '2027-04-15';
// countdown from the exam date the person set; with none set, ask for one instead of guessing
const cd = () => { const el = $('days'); if (!S.exam) { el.textContent = 'Set your exam date to start the countdown'; return; }
  const n = Math.round((pd(S.exam) - today()) / 864e5), on = pd(S.exam).toLocaleDateString(undefined, { month: 'short', day: 'numeric', year: 'numeric' });
  el.textContent = n > 1 ? `${n} days to your exam (${on})` : n === 1 ? `1 day to your exam (${on})` : n === 0 ? `Your exam is today (${on})` : `Your exam date (${on}) has passed`; };
ex.addEventListener('change', () => { S.exam = ex.value || undefined; save(); cd(); plan(); }); cd();

// shared quiz component (area quiz and misses review)
const quizHTML = (qz, d) => {
  if (!qz.qs.length) return `<p class="mut">${qz.misses ? 'No missed questions to review. Nice work.' : qz.part ? (qf === 'star' ? 'No starred questions in this area yet. Star a question after answering it, then come back here.' : 'No questions with that tag in this area.') : 'No quiz questions in this area yet.'}</p>`;
  if (qz.i >= qz.qs.length) { const p = Math.round(qz.right / qz.qs.length * 100);
    const left = missCount(d), redo = qz.misses && !qz.ids; // a misses review: "try again" and "review misses" were the same action
    return `<p class="q">You scored ${qz.right} of ${qz.qs.length} (${p}%).</p>${d && !qz.misses ? `<p class="mut">Best so far: ${S.best[d.id] ?? p}%</p>` : redo ? `<p class="mut">${left ? `${pl(left, 'question')} still to clear. A question leaves this list once you answer it correctly.` : 'Every missed question is cleared.'}</p>` : ''}<div class="row">${redo ? (left ? `<button class="btn pri" data-a="misses">Review remaining misses (${left})</button>` : '') + (d ? '<button class="btn" data-a="full">Take the full quiz</button>' : '')
      : `<button class="btn pri" data-a="retry">Try again</button>${left ? `<button class="btn" data-a="misses">Review misses (${left})</button>` : ''}`}${d ? '<button class="btn" data-a="tocards">Review flashcards</button>' : ''}</div>`; }
  const q = qz.qs[qz.i], a = qz.ans;
  return `<p class="mut">${qz.misses ? `${qz.label || 'Reviewing misses'} · ` : ''}Question ${qz.i + 1} of ${qz.qs.length}${qz.misses ? ` · ${q.d.s}` : ''} ${badge(q)}</p>${q.dg ? fig(q.dg, q.hl && a < 0 ? 'hl' : 'show', q.hl) : ''}<p class="q">${q.text}</p><div class="opts">${optsHTML(q, a)}</div>
  ${a < 0 ? '' : `<div class="why"><strong>${q.o[a].ok ? 'Correct.' : 'Not quite.'}</strong> ${q.why}</div><div class="row">${star(q.id)}${flag(q, q.d.id)}<span class="sp"></span><button class="btn pri" data-a="next">${qz.i + 1 < qz.qs.length ? 'Next question' : 'See score'}</button></div>`}`;
};
const newQuiz = (qs, misses, label, ids) => ({ qs, misses, label, ids, i: 0, right: 0, ans: -1 });

// nav + panel
const openT = new Set();
let cur = 0, tab = 'notes', deck = [], ci = 0, fl = false, qz = null, cf = 'all', qf = 'all', MT = null; // cf: flashcard filter 'all' | 'learning' (not known yet) | 'due' (due today)
const dgMode = {};
// cards due today come from the SM-2 schedule in study.js (null until it has loaded)
const nextDueNote = d => { const n = window.MBLEX_STUDY?.nextDue?.(d.k.map(k => k.id)); if (!n) return ''; const dt = new Date(...n.date.split('-').map((v, i) => i === 1 ? v - 1 : +v)); return ` Next card due ${n.days === 1 ? 'tomorrow' : 'in ' + n.days + ' days'} (${dt.toLocaleDateString(undefined, { weekday: 'short', month: 'short', day: 'numeric' })}).`; };
const isDue = id => !!window.MBLEX_STUDY?.isDue?.(id), dueN = d => d.k.filter(k => isDue(k.id)).length;
// phones get a one-line area picker (select) in place of the wrapped area buttons; both stay in the DOM and CSS shows one
// progress per area: flashcards rated Good or Easy last time, and the last answer to each question (same rule as readiness)
const learned = d => d.k.filter(c => S.kc[c.id]).length, pct = (a, b) => b ? Math.round(a / b * 100) : 0;
const qStats = d => { const st = stats().q; let m = 0, ok = 0; d.q.forEach(q => { const r = st[q.id]; if (r) { m++; if (r.ok) ok++; } }); return { m, ok }; };
const navPick = () => `<label class="nav-pick" style="--c:${D[cur].c}"><span class="mut">Content area</span><select id="nav-sel">${D.map((d, i) => { const n = dueN(d); return `<option value="${i}"${i === cur ? ' selected' : ''}>${esc(d.s)} (${d.w}%) · ${pct(learned(d), d.k.length)}% learned${n ? ` · ${n} due` : ''}</option>`; }).join('')}</select></label>`;
const nav = () => { $('nav').innerHTML = navPick() + D.map((d, i) => { const n = dueN(d), kp = pct(learned(d), d.k.length), q = qStats(d);
  return `<button style="--c:${d.c}" data-i="${i}" aria-current="${i === cur}">${svg(d)}<span class="nm">${d.s} <span class="wt">${d.w}%</span>${n ? ` <span class="due">${n} due</span>` : ''}</span><span class="bar"><span class="track"><i style="width:${kp}%"></i></span><em>${kp}% learned${q.m ? ` · ${pct(q.ok, q.m)}% right` : ''}</em></span></button>`; }).join(''); };
// the progress strip at the top of each area: cards learned and due, question accuracy and misses, best quiz, self-rating
const strip = d => { const N = x => esc(Math.round(Number(x)) || 0); // every number escaped: it is drawn as HTML
  const k = learned(d), n = dueN(d), q = qStats(d), m = missCount(d), b = S.best[d.id], r = window.MBLEX_STUDY?.rating?.(d.id);
  return `<div class="ps" role="group" aria-label="Your progress in ${d.n}">
  <div class="ps-i"><span class="ps-k">Flashcards</span><span class="track" aria-hidden="true"><i style="width:${N(pct(k, d.k.length))}%"></i></span><span class="ps-v"><b>${N(k)}</b> of ${N(d.k.length)} learned${n ? ` · <button class="lnk" data-a="psdue">${N(n)} due today</button>` : ''}</span></div>
  <div class="ps-i"><span class="ps-k">Questions</span><span class="track" aria-hidden="true"><i style="width:${q.m ? N(pct(q.ok, q.m)) : 0}%"></i></span><span class="ps-v">${q.m ? `<b>${N(pct(q.ok, q.m))}%</b> right · ${N(q.m)} of ${N(d.q.length)} answered` : 'None answered yet'}${b !== undefined ? ` · best quiz ${N(b)}%` : ''}${m ? ` · <button class="lnk" data-a="psmiss">${N(m)} to review</button>` : ''}</span></div>
  ${r ? `<div class="ps-i ps-r"><span class="ps-k">Your rating</span><span class="ps-v">${r.v ? `<b>${esc(r.label)}</b> (${N(r.v)} of 5)` : 'Not rated'}${r.flag ? ` · <span class="ps-f">${esc(r.flag)}</span>` : ''} · <a href="#weak" class="lnk">${r.v ? 'Change' : 'Rate it'}</a></span></div>` : ''}</div>`; };
const upStrip = () => { const w = $('panel').querySelector('.ps-w'); if (w) w.innerHTML = strip(D[cur]); };
const stars = () => window.MBLEX_STARS;
const inCf = (k, f = cf) => f === 'learning' ? !S.kc[k.id] : f === 'due' ? isDue(k.id) : f === 'star' ? !!stars()?.has(k.id) : f.startsWith('tag:') ? k.tg.includes(f.slice(4)) : true;
const startDeck = () => { const d = D[cur]; if (!cfOk(d)) cf = 'all'; deck = sh(d.k.map((_, i) => i).filter(i => inCf(d.k[i]))); ci = 0; fl = false; };
const areaTags = d => [...new Set(d.k.flatMap(k => k.tg))].sort(); // tags a card carries in data/areas (none yet; chips appear once content has them)
const cfOk = d => !cf.startsWith('tag:') || areaTags(d).includes(cf.slice(4));
const inQf = q => qf === 'star' ? !!stars()?.has(q.id) : qf.startsWith('tag:') ? q.tg.includes(qf.slice(4)) : true;
const qTags = d => [...new Set(d.q.flatMap(q => q.tg))].sort();
const startQuiz = misses => { const d = D[cur]; if (qf.startsWith('tag:') && !qTags(d).includes(qf.slice(4))) qf = 'all'; qz = newQuiz(sh(d.q.filter(q => misses ? S.miss[q.id] : inQf(q))).map(q => mkQ(d, q)), misses); qz.part = !misses && qf !== 'all'; };
const qFilt = d => `<div class="row" style="margin:0 0 8px"><button class="btn" data-a="qall" aria-pressed="${qf === 'all'}">All questions (${d.q.length})</button>${stars() ? `<button class="btn" data-a="qstar" aria-pressed="${qf === 'star'}">Starred (${d.q.filter(q => stars().has(q.id)).length})</button>` : ''}${qTags(d).map(t => `<button class="btn" data-a="qtag" data-tg="${esc(t)}" aria-pressed="${qf === 'tag:' + t}">${esc(t)} (${d.q.filter(q => q.tg.includes(t)).length})</button>`).join('')}</div>`;
const TABS = [['notes', 'Study notes'], ['diagrams', 'Diagrams'], ['cards', 'Flashcards'], ['match', 'Match'], ['quiz', 'Quiz']];
// matching game: pair 6 flashcard fronts with their backs
const mm = t => `${t / 60 | 0}:${String(t % 60).padStart(2, '0')}`;
const startMatch = () => { const d = D[cur], seen = new Set();
  let pool = sh(d.k.filter(k => !k.dg && k.b.length <= 110 && k.f.length <= 110)); if (pool.length < 4) pool = sh(d.k);
  const p = pool.filter(k => !seen.has(k.b) && seen.add(k.b)).slice(0, 6);
  MT = { p, L: sh(p.map((_, i) => i)), R: sh(p.map((_, i) => i)), ok: new Set(), miss: 0, sl: null, sr: null, bad: null, t0: Date.now(), end: null }; };
const matchHTML = d => {
  if (!MT || MT.p.length < 2) return '<p class="mut">Not enough flashcards in this area for a matching round yet.</p>';
  const best = S.mt[d.id], n = MT.p.length, tile = (side, i) => { const k = MT.p[i], on = MT.ok.has(i), pick = side === 'l' ? MT.sl === i : MT.sr === i, bad = MT.bad && MT.bad[side === 'l' ? 0 : 1] === i;
    return `<button class="mt${on ? ' ok' : ''}${bad ? ' bad' : ''}" data-m${side}="${i}" aria-pressed="${pick}"${on ? ' disabled' : ''}>${side === 'l' ? k.f : k.b}</button>`; };
  return `<p class="mut">Tap a prompt on the left, then its answer on the right. Matched pairs lock in.${best ? ` Best time here: ${mm(best)}.` : ''}</p>
  <div class="match"><div class="mcol">${MT.L.map(i => tile('l', i)).join('')}</div><div class="mcol">${MT.R.map(i => tile('r', i)).join('')}</div></div>
  <div class="row"><span class="mut" aria-live="polite">${MT.end ? `<strong>All ${n} matched in ${mm(MT.end)} with ${pl(MT.miss, 'miss')}.</strong>` : `${MT.ok.size} of ${n} matched${MT.miss ? ` · ${pl(MT.miss, 'miss')}` : ''}`}</span><span class="sp"></span><button class="btn${MT.end ? ' pri' : ''}" data-a="mnew">New round</button></div>`;
};
// flashcard ratings go through the spaced-repetition scheduler in study.js (window.MBLEX_STUDY), so a card
// rated here and on Today shares one schedule; S.kc ("known") follows the last rating (Good or Easy)
const ivl = (id, q) => { const n = window.MBLEX_STUDY?.preview?.(id, q); return n ? `<small class="mut"> ${n}</small>` : ''; };
const rateCard = q => { const id = D[cur].k[deck[ci]].id, st = window.MBLEX_STUDY;
  if (st?.rateCard) st.rateCard(id, q); else { if (q >= 4) S.kc[id] = 1; else if (q < 3) delete S.kc[id]; save(); }
  if (cf === 'due') { // a rated card leaves the due stack; Again brings it back a few cards later, as on Today
    const j = deck.splice(ci, 1)[0]; if (q < 3) deck.splice(Math.min(ci + 3, deck.length), 0, j); if (ci >= deck.length) ci = 0;
  } else ci = (ci + 1) % deck.length;
  fl = false; prog(); nav(); };
const body = () => {
  const d = D[cur];
  if (tab === 'notes') {
    // one collapsible section per topic, so the area opens as a short list; open ones stay open across re-renders (openT)
    const open = d.t.filter(t => openT.has(t.id)).length, kf = `${d.id}:facts`;
    const topics = d.t.map((t, i) => `<details class="topic" id="topic-${esc(t.id)}" data-t="${esc(t.id)}"${openT.has(t.id) ? ' open' : ''}><summary><span class="tn">${i + 1}</span><h3>${t.title}</h3>${t.diagram ? '<span class="mut tdg">diagram</span>' : ''}</summary>${t.diagram ? fig(t.diagram, 'show') : ''}<ul>${t.body.map(x => `<li>${x}</li>`).join('')}</ul></details>`).join('');
    return `<div class="row toc"><span class="mut">${pl(d.t.length, 'topic')} · ${open} open. Read one at a time, then test yourself under Flashcards and Quiz.</span><span class="sp"></span><button class="btn" data-a="topen">Open all</button><button class="btn" data-a="tclose">Close all</button><button class="btn" data-a="print" title="Print this area's notes, key facts and flashcards">Print notes and cards</button><button class="btn" data-a="printfacts" title="Print only this area's key facts">Print cheat sheet</button><button class="btn" data-a="printq" title="Print this area's quiz questions with answers and explanations">Print questions and answers</button></div>${topics}<details class="topic" data-t="${kf}"${openT.has(kf) ? ' open' : ''}><summary><span class="tn">★</span><h3>Key facts</h3><span class="mut tdg">${d.f.length}</span></summary><ul class="cols">${d.f.map(x => `<li>${x}</li>`).join('')}</ul></details>`;
  }
  if (tab === 'diagrams') {
    if (!d.g.length) return '<p class="mut">Diagrams for this area are coming in a later batch.</p>';
    const modes = g => (g.steps ? [['anim', 'Watch']] : []).concat([['quiz', 'Reveal labels'], ['drag', 'Drag labels']], findItOn(g.id) && (g.svg ? (g.svg.match(/class="lbl"/g) || []).length : g.nl) > 1 ? [['tap', 'Find it']] : []);
    return `<p class="mut">Animated diagrams play step by step. For label practice, pick <em>Reveal labels</em> (say each dot's name, then tap the dot to check)${d.g.some(g => findItOn(g.id)) ? ',' : ' or'} <em>Drag labels</em> (drop each name on its dot)${d.g.some(g => findItOn(g.id)) ? ' or <em>Find it</em> (tap the named structure on the bare diagram)' : ''}.</p>${d.g.map(g => { const m = (dgMode[g.id] === 'tap' && !findItOn(g.id) ? 0 : dgMode[g.id]) || (g.steps ? 'anim' : 'quiz');
      return `<div class="row dgm" role="group" aria-label="Practice mode"><span class="mut dgm-l">Practice mode:</span>${modes(g).map(([k, l]) => `<button class="btn" data-a="dgm" data-g="${g.id}" data-m="${k}" aria-pressed="${m === k}">${l}</button>`).join('')}</div>${m === 'quiz' ? '<p class="dgh">Tap a dot on the diagram to see its name.</p>' : m === 'drag' ? '<p class="dgh">Drag each name below onto its dot, or tap a name and then a dot.</p>' : ''}${fig(g.id, m)}${m === 'quiz' ? `<div class="row"><button class="btn" data-a="showall" data-g="${g.id}">Show all labels</button><button class="btn" data-a="hideall" data-g="${g.id}">Hide all labels</button></div>` : ''}`; }).join('<hr>')}`;
  }
  if (tab === 'match') return matchHTML(d);
  if (tab === 'cards') {
    const known = d.k.filter(k => S.kc[k.id]).length;
    const filt = `<div class="row" style="margin:0 0 8px"><button class="btn" data-a="all" aria-pressed="${cf === 'all'}">All cards (${d.k.length})</button><button class="btn" data-a="learning" aria-pressed="${cf === 'learning'}">Not known yet (${d.k.length - known})</button><button class="btn" data-a="due" aria-pressed="${cf === 'due'}">Due today (${dueN(d)})</button>${stars() ? `<button class="btn" data-a="starf" aria-pressed="${cf === 'star'}">Starred (${d.k.filter(k => stars().has(k.id)).length})</button>` : ''}${areaTags(d).map(t => `<button class="btn" data-a="tagf" data-tg="${esc(t)}" aria-pressed="${cf === 'tag:' + t}">${esc(t)} (${d.k.filter(k => k.tg.includes(t)).length})</button>`).join('')}<span class="mut">${d.k.filter(x => x.st === 'reviewed').length} of ${d.k.length} reviewed</span></div><p class="mut" style="margin:0 0 14px">Your rating schedules the card in your daily flashcards on Today, the same as rating it there.</p>`;
    if (!deck.length) return filt + `<p class="mut">${cf === 'learning' ? 'You rated every card here Good or Easy last time. Switch to All cards to keep reviewing.' : cf === 'star' ? 'No starred cards in this area yet. Star a card while studying, then come back here to review just those.' : cf.startsWith('tag:') ? 'No cards with that tag in this area.' : cf === 'due' ? `Nothing due in this area today.${window.MBLEX_STUDY?.isDue ? ' Cards you rate come back here on their due date.' : ''}${nextDueNote(d)} Switch to All cards to study ahead.` : 'No flashcards in this area yet.'}</p>`;
    const k = d.k[deck[ci]];
    return `${filt}${k.dg ? fig(k.dg, k.hl ? 'hl' : 'show', k.hl) : ''}<button class="flip${fl ? ' back' : ''}" id="flip" aria-live="polite">${fl ? k.b : k.f}<small>${fl ? 'Answer' : 'Tap to flip'}</small></button>
    <div class="row">${fl ? [[1, 'Again'], [3, 'Hard'], [4, 'Good'], [5, 'Easy']].map(([q, l]) => `<button class="btn${q === 4 ? ' pri' : ''}" data-a="rate" data-q="${q}">${l}${ivl(k.id, q)}</button>`).join('') : '<button class="btn pri" data-a="show">Show answer</button>'}<span class="sp"></span><button class="btn" data-a="shuffle">Shuffle</button>${star(k.id)}</div>
    <div class="row"><span class="mut">Card ${ci + 1} of ${deck.length} · ${known} of ${d.k.length} known</span>${badge(k)}${flag(k, d.id)}</div><div id="au"></div>`;
  }
  const m = missCount(d);
  return (!qz.misses ? qFilt(d) : '') + (qz.i === 0 && qz.ans < 0 && !qz.misses && m ? `<div class="row" style="margin:0 0 14px"><span class="mut">${m} missed question${m > 1 ? 's' : ''} in this area.</span><button class="btn" data-a="misses">Review misses</button></div>` : '') + quizHTML(qz, d);
};
const panel = () => {
  const d = D[cur], p = $('panel'); p.style.setProperty('--c', d.c);
  p.innerHTML = `<div class="ph">${svg(d)}<div class="pt"><h2>${d.n}</h2><div class="meta">${d.w}% of the exam, about ${d.w} of 100 questions · ${pl(d.t.length, 'topic')} · ${pl(d.g.length, 'diagram')} · ${pl(d.k.length, 'flashcard')} · ${pl(d.q.length, 'quiz question')}</div>
  <div class="tabs">${TABS.map(([t, l]) => `<button class="btn" data-t="${t}" aria-pressed="${tab === t}">${l}</button>`).join('')}</div></div></div><div class="ps-w">${strip(d)}</div><div class="pb">${body()}</div>`;
  markHL(p); tapInit(p); onRender.forEach(f => f());
};
const onRender = [];
// print view: study notes, key facts and flashcards of one area in a plain layout (only #print-sheet shows in print)
const printArea = (d, mode) => {
  document.getElementById('print-sheet')?.remove();
  const el = document.createElement('div'); el.id = 'print-sheet';
  const head = `<h1>${d.n} (${esc(d.w)}% of the exam)</h1><p class="pr-n">Original study notes for MBLEx preparation. Not official FSMTB material.</p>`;
  const facts = `<h2>Key facts</h2><ul>${d.f.map(x => `<li>${x}</li>`).join('')}</ul>`;
  const qa = `<h2>Quiz questions with answers (${esc(d.q.length)})</h2><ol>${d.q.map(q => `<li class="pr-q">${q.stem}<ul class="pr-o">${q.options.map((o, i) => `<li>${esc('ABCD'[i])}. ${o}${i === q.answer ? ' (correct)' : ''}</li>`).join('')}</ul>${q.why ? `<p class="pr-n">${q.why}</p>` : ''}</li>`).join('')}</ol>`;
  el.innerHTML = head + (mode === 'facts' ? facts : mode === 'q' ? qa
    : d.t.map((t, i) => `<h2>${esc(i + 1)}. ${t.title}</h2><ul>${t.body.map(x => `<li>${x}</li>`).join('')}</ul>`).join('') + facts
    + `<h2>Flashcards (${esc(d.k.length)})</h2><table><thead><tr><th>Front</th><th>Back</th></tr></thead><tbody>${d.k.map(k => `<tr><td>${k.f}</td><td>${k.b}</td></tr>`).join('')}</tbody></table>`);
  document.body.appendChild(el);
  window.addEventListener('afterprint', () => el.remove(), { once: true });
  window.print();
};
const pick = i => { cur = Math.max(0, D.findIndex((_, j) => j === Number(i))); // a fresh index, not the select or button value
  i = cur; if (!D[i].t.some(t => openT.has(t.id)) && D[i].t[0]) openT.add(D[i].t[0].id); startDeck(); startQuiz(); startMatch(); nav(); panel(); };
$('nav').addEventListener('change', e => { if (e.target.id === 'nav-sel') { pick(+e.target.value); $('nav-sel')?.focus(); } });
$('nav').addEventListener('click', e => { const b = e.target.closest('button[data-i]'); if (b) { pick(+b.dataset.i); if (innerWidth <= 860) $('panel').scrollIntoView({ behavior: 'smooth', block: 'start' }); } });
$('panel').addEventListener('toggle', e => { const t = e.target; if (!t.matches?.('details.topic')) return; if (t.open) openT.add(t.dataset.t); else openT.delete(t.dataset.t);
  const m = $('panel').querySelector('.toc .mut'), d = D[cur]; if (m) m.textContent = m.textContent.replace(/\d+ open/, `${d.t.filter(x => openT.has(x.id)).length} open`); }, true);
$('panel').addEventListener('click', e => {
  const d = D[cur], b = e.target.closest('button'); if (!b) return;
  if (b.dataset.t) { tab = b.dataset.t; if (tab === 'quiz' && qz.misses) startQuiz(); panel(); return; }
  if (b.closest('figure, .tqf') || b.classList.contains('chip')) return;
  if (b.dataset.ml !== undefined || b.dataset.mr !== undefined) {
    if (MT.end || MT.bad) return;
    if (b.dataset.ml !== undefined) MT.sl = +b.dataset.ml; else MT.sr = +b.dataset.mr;
    if (MT.sl !== null && MT.sr !== null) {
      if (MT.sl === MT.sr) { MT.ok.add(MT.sl); if (MT.ok.size === MT.p.length) { MT.end = Math.max(1, Math.round((Date.now() - MT.t0) / 1000)); if (!S.mt[d.id] || MT.end < S.mt[d.id]) { S.mt[d.id] = MT.end; save(); } } }
      else { MT.miss++; MT.bad = [MT.sl, MT.sr]; const m = MT; setTimeout(() => { m.bad = null; if (MT === m && tab === 'match') panel(); }, 700); }
      MT.sl = MT.sr = null;
    }
    panel(); return;
  }
  if (b.id === 'flip') { fl = !fl; panel(); $('flip').focus(); return; }
  if (b.dataset.o !== undefined && qz.ans < 0) { qz.ans = +b.dataset.o; const q = qz.qs[qz.i], ok = q.o[qz.ans].ok; if (ok) qz.right++; record(q, ok); panel(); return; }
  const a = b.dataset.a;
  if (a === 'psdue') { tab = 'cards'; cf = 'due'; startDeck(); panel(); $('panel').querySelector('.pb')?.scrollIntoView({ block: 'nearest' }); return; }
  if (a === 'psmiss') { tab = 'quiz'; startQuiz(true); panel(); $('panel').querySelector('.pb')?.scrollIntoView({ block: 'nearest' }); return; }
  if (a === 'dgm') { dgMode[b.dataset.g] = b.dataset.m; panel(); return; }
  if (a === 'print') { printArea(d); return; }
  if (a === 'printfacts') { printArea(d, 'facts'); return; }
  if (a === 'printq') { printArea(d, 'q'); return; }
  if (a === 'topen' || a === 'tclose') { d.t.forEach(t => a === 'topen' ? openT.add(t.id) : openT.delete(t.id)); if (a === 'topen') openT.add(`${d.id}:facts`); else openT.delete(`${d.id}:facts`); }
  if (a === 'mnew') startMatch();
  if (a === 'showall' || a === 'hideall') { const f = $('panel').querySelector(`figure[data-dg="${b.dataset.g}"]`); if (f) reveal(f, a === 'showall'); return; }
  if (a === 'show') { fl = true; panel(); $('panel').querySelector('[data-a=rate][data-q="4"]')?.focus(); return; }
  if (a === 'rate') { rateCard(+b.dataset.q); panel(); $('flip')?.focus(); return; }
  if (a === 'all' || a === 'learning' || a === 'due') { cf = a; startDeck(); }
  if (a === 'qall' || a === 'qstar' || a === 'qtag') { qf = a === 'qall' ? 'all' : a === 'qstar' ? 'star' : 'tag:' + b.dataset.tg; startQuiz(); }
  if (a === 'starf') { cf = 'star'; startDeck(); }
  if (a === 'tagf') { cf = 'tag:' + b.dataset.tg; startDeck(); }
  if (a === 'shuffle') startDeck();
  if (a === 'next') { qz.i++; qz.ans = -1; if (qz.i >= qz.qs.length && !qz.misses && !qz.part) { const p = Math.round(qz.right / qz.qs.length * 100); S.best[d.id] = Math.max(S.best[d.id] || 0, p); save(); prog(); } if (qz.i >= qz.qs.length) prog(); }
  if (a === 'retry') startQuiz(qz.misses);
  if (a === 'misses') startQuiz(true);
  if (a === 'full') startQuiz();
  if (a === 'tocards') { tab = 'cards'; startDeck(); }
  panel();
});
document.addEventListener('keydown', e => { if (tab !== 'cards' || !deck.length || e.altKey || e.ctrlKey || e.metaKey || e.target.closest?.('input, select, textarea, [contenteditable], #atlas, #test, figure')) return; if (e.key === ' ' && document.activeElement?.id === 'flip') return; if (fl && '1234'.includes(e.key) && e.key) { rateCard([1, 3, 4, 5][+e.key - 1]); panel(); return; } if (e.key === 'ArrowRight') { ci = (ci + 1) % deck.length; fl = false; panel(); } if (e.key === 'ArrowLeft') { ci = (ci - 1 + deck.length) % deck.length; fl = false; panel(); } });

// area quiz keys: 1 to 4 pick an answer; N, Enter or the right arrow go to the next question (clicks the same buttons)
document.addEventListener('keydown', e => { if (tab !== 'quiz' || !qz || e.altKey || e.ctrlKey || e.metaKey || e.shiftKey || e.target.closest?.('input, select, textarea, button, a, [contenteditable], #atlas, #test, figure')) return;
  if (!$('panel')?.offsetParent) return;
  let b = null;
  if (qz.ans < 0 && '1234'.includes(e.key) && e.key.length === 1) b = $('panel').querySelector(`.opts .opt[data-o="${+e.key - 1}"]`);
  else if (qz.ans >= 0 && (e.key === 'n' || e.key === 'N' || e.key === 'Enter' || e.key === 'ArrowRight')) b = $('panel').querySelector('[data-a="next"]');
  if (b) { e.preventDefault(); b.click(); } });

// Practice view keys (full exam, partial exam, misses review): 1 to 4 pick an answer; N, Enter or the right arrow move on (clicks the same buttons)
document.addEventListener('keydown', e => { const run = MQ || (T && !T.done && !T.rev ? T : null); if (!run || e.altKey || e.ctrlKey || e.metaKey || e.shiftKey || e.target.closest?.('input, select, textarea, button, a, [contenteditable], #atlas, figure')) return;
  const el = $('test'); if (!el?.offsetParent) return;
  const k = e.key, nxt = k === 'n' || k === 'N' || k === 'Enter' || k === 'ArrowRight'; let b = null;
  if ('1234'.includes(k) && k.length === 1) { if (MQ ? MQ.ans < 0 : true) b = el.querySelector(`.opts .opt[data-o="${+k - 1}"]`); }
  else if (nxt) b = el.querySelector(MQ ? '[data-a="next"]' : '[data-a="tnext"]:not([disabled])');
  if (b) { e.preventDefault(); b.click(); } });

// progress: shown in the area list and the strip at the top of the open area (there is no separate Progress view)
const prog = () => { nav(); upStrip(); };

// timed test: full exam (100, weighted like the MBLEx) or every question; plus untimed misses review
let T = null, tick = null, MQ = null;
const PER = 66; // seconds per question: 110 min / 100 questions
const bank = () => D.reduce((s, d) => s + d.q.length, 0);
const weighted = () => sh(D.flatMap(d => sh(d.q).slice(0, d.w).map(q => mkQ(d, q))));
// partial exam: a chosen length from chosen areas, split by outline weight (largest share still owed goes next)
const PL = [10, 25, 50, 75];
const ptSet = () => { const p = S.pt = S.pt || {}; if (!Array.isArray(p.a)) p.a = D.map(d => d.id); p.a = p.a.filter(id => D.some(d => d.id === id && d.q.length)); p.n = Math.round(Number(p.n)); if (!(p.n > 0)) p.n = 25; p.tm = p.tm === 0 ? 0 : 1; return p; };
const ptAlloc = (ids, n) => { const ds = D.filter(d => ids.includes(d.id) && d.q.length), W = ds.reduce((s, d) => s + d.w, 0), got = new Map(ds.map(d => [d, 0]));
  n = Math.min(n, ds.reduce((s, d) => s + d.q.length, 0));
  for (let i = 0; i < n; i++) { let best = null, bv = -Infinity; ds.forEach(d => { if (got.get(d) >= d.q.length) return; const v = d.w / W * (i + 1) - got.get(d); if (v > bv) { bv = v; best = d; } }); got.set(best, got.get(best) + 1); }
  return ds.map(d => [d, got.get(d)]).filter(x => x[1]); };
const ptQs = p => sh(ptAlloc(p.a, p.n).flatMap(([d, k]) => sh(d.q).slice(0, k).map(q => mkQ(d, q))));
const ptSum = () => { const p = ptSet(), al = ptAlloc(p.a, p.n), n = al.reduce((s, x) => s + x[1], 0);
  if (!n) return '<strong>Pick at least one area.</strong>';
  return `<strong>${pl(n, 'question')}${p.tm ? ` · ${Math.max(1, Math.round(n * PER / 60))} minutes` : ' · untimed'}</strong>${n < p.n ? ` (the areas you picked have ${n} so far)` : ''}: ${al.map(([d, k]) => `${k} ${d.s}`).join(', ')}`; };
const ptHTML = () => { const p = ptSet(), cust = !PL.includes(p.n);
  return `<div class="test pt" id="pt"><p><strong>Partial exam</strong></p><p class="mut">A shorter test from the areas you pick. With more than one area, questions are split by FSMTB's exam weights. Same report and answer review as the full exam.</p>
  <fieldset class="pt-set"><legend>Length</legend><div class="pt-opts">${PL.map(k => `<label class="chk"><input type="radio" name="pt-n" data-pt="n" value="${k}"${p.n === k ? ' checked' : ''}> ${k}</label>`).join('')}<label class="chk">Other <input type="number" class="pt-num" data-pt="nc" min="1" max="${bank()}" inputmode="numeric" value="${cust ? Number(p.n) : ''}" aria-label="Other number of questions"></label></div></fieldset>
  <fieldset class="pt-set"><legend>Content areas</legend><div class="pt-ar">${D.map(d => `<label class="chk" style="--c:${d.c}"><input type="checkbox" data-pt="a" value="${d.id}"${p.a.includes(d.id) ? ' checked' : ''}${d.q.length ? '' : ' disabled'}> ${d.s} <span class="mut">${d.w}% · ${d.q.length}</span></label>`).join('')}</div>
  <div class="row"><button class="btn" data-a="ptall">All areas</button><button class="btn" data-a="ptnone">Clear</button><button class="btn" data-a="ptweak">My weak areas</button></div></fieldset>
  <label class="chk"><input type="checkbox" data-pt="tm"${p.tm ? ' checked' : ''}> Timed at exam pace (66 seconds a question)</label>
  <p class="pt-sum" aria-live="polite">${ptSum()}</p>
  <div class="row"><button class="btn pri" data-a="pstart"${p.a.length ? '' : ' disabled'}>Start partial exam</button></div></div>`; };
const ptSync = () => { const el = $('pt'); if (!el) return; const p = ptSet(); el.querySelector('.pt-sum').innerHTML = ptSum(); el.querySelector('[data-a=pstart]').disabled = !p.a.length;
  el.querySelectorAll('[data-pt=a]').forEach(c => { c.checked = p.a.includes(c.value); }); };
// mock exam history (full exams finished, not ended early), newest first
const mockHist = () => { const ms = Object.entries(stats().mocks).sort((a, b) => b[0] - a[0]), dm = t => new Date(+t).toLocaleDateString(undefined, { month: 'short', day: 'numeric' });
  if (!ms.length) return `<p class="mut">${S.last ? `Last attempt: ${S.last}. ` : ''}Results show a rating per area, like the diagnostic report FSMTB sends after a failed attempt. Each full exam you finish is added to your history here.</p>`;
  const p = m => Math.round(m.s / m.n * 100), [t0, m0] = ms[0], prev = ms[1]?.[1], dlt = prev ? p(m0) - p(prev) : null;
  return `<div class="mk"><p class="mut"><strong class="mk-h">Mock exam history</strong> · latest ${p(m0)}% on ${dm(t0)}${dlt === null ? '' : dlt ? ` (${dlt > 0 ? 'up' : 'down'} ${Math.abs(dlt)} from the one before)` : ' (same as the one before)'}</p>
  <ul class="mk-hist">${ms.slice(0, 8).map(([t, m]) => `<li><span>${dm(t)}</span><span class="track" aria-hidden="true"><i style="width:${p(m)}%"></i></span><em>${p(m)}% of ${m.n}${m.out ? ' · time ran out' : ''}</em></li>`).join('')}</ul>${ms.length > 8 ? `<p class="mut">And ${ms.length - 8} earlier.</p>` : ''}</div>`; };
const kHint = el => { if (!(MQ ? MQ.i < MQ.qs.length : T && !T.done && !T.rev)) return; el.querySelector('.test')?.insertAdjacentHTML('beforeend', '<p class="mut kh">Keys: 1 to 4 pick an answer, N or Enter for the next question.</p>'); };
const tview0 = () => {
  const el = $('test'); $('practice-band')?.classList.toggle('running', !!(T && !T.done));
  if (MQ) { el.innerHTML = `<div class="test" style="--c:${MQ.qs[Math.min(MQ.i, MQ.qs.length - 1)]?.d.c || 'var(--ink)'}">${quizHTML(MQ, null)}${MQ.i >= MQ.qs.length || !MQ.qs.length ? '<div class="row"><button class="btn" data-a="mdone">Done</button></div>' : ''}</div>`; markHL(el); return; }
  if (!T) { const n = bank(), w = D.reduce((s, d) => s + Math.min(d.w, d.q.length), 0), m = missCount();
    el.innerHTML = `<div class="test"><p><strong>Full exam: ${w} questions · ${Math.round(w * PER / 60)} minutes</strong></p><p class="mut">${w < 100 ? `Drawn by exam weight (up to 17 Assessment, 16 Ethics … 11 A&amp;P). The bank has ${n} questions so far, so this test is shorter than 100 until it grows.` : 'Drawn by exam weight: 17 Assessment, 16 Ethics, 15 Benefits, 15 Practice, 14 Pathology, 12 Kinesiology, 11 A&amp;P.'}</p>${mockHist()}<div class="row"><button class="btn pri" data-a="start">Start full exam</button><button class="btn" data-a="startall">Every question (${n})</button>${m ? `<button class="btn" data-a="mreview">Review misses (${m})</button>` : ''}</div></div>${ptHTML()}`; return; }
  if (T.done) { if (T.rev) { el.innerHTML = `<div class="test"><p class="q">Answer review</p><p class="mut">Every question from this test, with why each option is right or wrong.</p><ol class="rev">${T.qs.map((q, i) => `<li style="--c:${q.d.c}"><p class="mut">${q.d.s}${T.a[i] === undefined ? ' · not answered' : q.o[T.a[i]].ok ? ' · correct' : ' · missed'}</p>${q.dg ? fig(q.dg, 'show', q.hl) : ''}<p class="q">${q.text}</p><div class="opts">${optsHTML(q, T.a[i] ?? -2)}</div><div class="why">${q.why}</div><div class="row">${star(q.id)}${flag(q, q.d.id)}</div></li>`).join('')}</ol><div class="row"><button class="btn pri" data-a="revclose">Back to results</button></div></div>`; return; }
    const per = D.map(d => { const qs = T.qs.filter(q => q.d === d); if (!qs.length) return ''; const r = T.qs.reduce((s, q, i) => s + (q.d === d && T.a[i] !== undefined && q.o[T.a[i]].ok ? 1 : 0), 0), p = Math.round(r / qs.length * 100); return `<li>${d.s}: ${r}/${qs.length}, ${p >= 75 ? 'Good' : p >= 60 ? 'Borderline' : 'Poor'}</li>`; }).join('');
    el.innerHTML = `<div class="test">${T.part ? `<p class="mut">Partial exam · ${T.part}</p>` : ''}<p class="q">${T.score} of ${T.qs.length} correct (${Math.round(T.score / T.qs.length * 100)}%)${T.out ? ' · time ran out' : T.early ? ` · ended early with ${T.a.filter(x => x !== undefined).length} answered` : ''}</p><ul>${per}</ul><p class="mut">Good is 75% or more and Borderline 60 to 74% here; FSMTB doesn't publish its cut-offs. Unanswered questions count as wrong in this score. Every question you answered updates your readiness estimate on Today and your numbers in each Study area${T.full && !T.early ? ', and this exam is added to your mock exam history' : T.full ? '. A full exam ended early is not added to your mock exam history' : ''}.</p><div class="row"><button class="btn pri" data-a="reset">Done</button><button class="btn" data-a="review">Review answers</button>${missCount() ? `<button class="btn" data-a="mreview">Review misses (${missCount()})</button>` : ''}</div></div>`; return; }
  const q = T.qs[T.i], s = T.nt ? 0 : Math.max(0, T.end - Date.now()) / 1000 | 0;
  el.innerHTML = `<div class="test" style="--c:${q.d.c}"><div class="row" style="margin:0 0 12px"><span class="mut">Question ${T.i + 1} of ${T.qs.length} · ${q.d.s}</span><span class="sp"></span>${T.nt ? '<span class="mut">Untimed</span>' : `<span class="timer" id="tm">${s / 60 | 0}:${String(s % 60).padStart(2, '0')}</span>`}</div>${q.dg ? fig(q.dg, q.hl ? 'hl' : 'show', q.hl) : ''}<p class="q">${q.text}</p><div class="opts">${q.o.map((o, j) => `<button class="opt${T.a[T.i] === j ? ' sel' : ''}" data-o="${j}">${o.t}</button>`).join('')}</div><div class="row">${T.quit ? '<span class="mut">End now? Unanswered questions count as wrong.</span><button class="btn" data-a="tquit">End and score</button><button class="btn" data-a="tkeep">Keep going</button>' : '<button class="btn" data-a="tend">End test</button>'}<span class="sp"></span><button class="btn pri" data-a="tnext"${T.a[T.i] === undefined ? ' disabled' : ''}>${T.i + 1 < T.qs.length ? 'Next' : 'Finish'}</button></div></div>`;
  markHL(el);
};
const tview = () => { tview0(); kHint($('test')); };
const finish = (out, early) => { clearInterval(tick); T.done = true; T.out = out; T.early = early; T.score = T.qs.reduce((s, q, i) => { const ok = T.a[i] !== undefined && q.o[T.a[i]].ok; if (T.a[i] !== undefined) record(q, ok); return s + (ok ? 1 : 0); }, 0); const t = today();
  if (T.full && !early) { const x = stats(), a = {}; T.qs.forEach((q, i) => { const r = a[q.d.id] = a[q.d.id] || [0, 0]; r[1]++; if (T.a[i] !== undefined && q.o[T.a[i]].ok) r[0]++; }); x.mocks[Date.now()] = { s: T.score, n: T.qs.length, a, out: out ? 1 : 0 }; saveStats(x); }
  document.dispatchEvent(new CustomEvent('mblex:progress')); S.last = `${T.score}/${T.qs.length} on ${t.toLocaleDateString(undefined, { month: 'short', day: 'numeric' })}`; save(); prog(); tview(); };
const begin = (qs, full, o = {}) => { T = { qs, full, i: 0, a: [], end: Date.now() + qs.length * PER * 1000, nt: !!o.nt, part: o.part }; if (!T.nt) tick = setInterval(() => { const s = Math.max(0, T.end - Date.now()) / 1000 | 0; const m = $('tm'); if (m) m.textContent = `${s / 60 | 0}:${String(s % 60).padStart(2, '0')}`; if (s <= 0) finish(true); }, 1000); tview(); };
const keepInView = () => { const el = $('test'), r = el.getBoundingClientRect(); if (r.top < 0 || r.top > innerHeight * 0.5) el.scrollIntoView({ block: 'start', behavior: calm() ? 'auto' : 'smooth' }); };
const startList = (ids, label) => { MQ = newQuiz(sh(ids.filter(id => byId[id]).map(id => mkQ(...byId[id]))), true, label, ids); tview(); };
const startMisses = () => { MQ = newQuiz(sh(Object.keys(S.miss).filter(id => byId[id]).map(id => mkQ(...byId[id]))), true); tview(); };
$('test').addEventListener('change', e => { const t = e.target, k = t.dataset?.pt; if (!k || T || MQ) return; const p = ptSet();
  if (k === 'n') { p.n = PL.find(x => String(x) === t.value) || 25; const c = $('pt').querySelector('.pt-num'); if (c) c.value = ''; }
  if (k === 'nc') { const v = Math.round(+t.value); if (v > 0) { p.n = Math.min(v, bank()); t.value = p.n; $('pt').querySelectorAll('[data-pt=n]').forEach(r => { r.checked = r.value == p.n; }); } }
  if (k === 'a') { const v = t.value; p.a = D.filter(d => d.id === v ? t.checked : p.a.includes(d.id)).map(d => d.id); }
  if (k === 'tm') p.tm = t.checked ? 1 : 0;
  save(); ptSync(); });
$('test').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; const a = b.dataset.a;
  if (MQ) {
    if (b.dataset.o !== undefined && MQ.ans < 0) { MQ.ans = +b.dataset.o; const q = MQ.qs[MQ.i], ok = q.o[MQ.ans].ok; if (ok) MQ.right++; record(q, ok); }
    if (a === 'next') { MQ.i++; MQ.ans = -1; if (MQ.i >= MQ.qs.length) prog(); }
    if (a === 'retry' && MQ.ids) { startList(MQ.ids, MQ.label); return; }
    if (a === 'retry' || a === 'misses') { startMisses(); return; }
    if (a === 'mdone') { MQ = null; prog(); }
    tview(); return;
  }
  if (a === 'start') { begin(weighted(), true); return; }
  if (a === 'pstart') { const p = ptSet(), qs = ptQs(p); if (!qs.length) return; begin(qs, false, { nt: !p.tm, part: ptAlloc(p.a, p.n).map(x => x[0].s).join(', ') }); keepInView(); return; }
  if (a === 'ptall' || a === 'ptnone' || a === 'ptweak') { const p = ptSet(); p.a = a === 'ptall' ? D.filter(d => d.q.length).map(d => d.id) : a === 'ptnone' || !window.MBLEX_STUDY?.focus ? [] : window.MBLEX_STUDY.focus(); save(); ptSync(); return; }
  if (a === 'review' || a === 'revclose') { T.rev = a === 'review'; tview(); $('test').scrollIntoView({ block: 'start' }); return; }
  if (a === 'startall') { begin(sh(D.flatMap(d => d.q.map(q => mkQ(d, q))))); return; }
  if (a === 'mreview') { T = null; startMisses(); return; }
  if (b.dataset.o !== undefined) { T.a[T.i] = +b.dataset.o; tview(); return; }
  if (a === 'tnext') { if (T.i + 1 < T.qs.length) { T.i++; T.quit = false; tview(); } else finish(false); keepInView(); return; }
  if (a === 'tend' || a === 'tkeep') { T.quit = a === 'tend'; tview(); return; }
  if (a === 'tquit') { finish(false, true); keepInView(); return; }
  if (a === 'reset') { T = null; tview(); }
});

// plan
// phases are written for the default exam date; stretch or squeeze them to run from the plan start
// (set on the Plan view, study.js) to the exam date the person set
let planStart = null;
const phases = () => {
  if (!planStart) return DATA.plan.phases.map((p, i) => ({ ...p, s: null, e: null, label: `Phase ${i + 1}` })); // no dates until a start is chosen
  const P = DATA.plan.phases, S0 = pd(P[0].start), E0 = pd(defaultExam), E = pd(S.exam || defaultExam), U = planStart ? pd(planStart) : S0;
  const span0 = (E0 - S0) / 864e5, span = Math.round((E - U) / 864e5), dm = d => d.toLocaleDateString(undefined, { month: 'short', day: 'numeric' });
  if (span < 1) return [];
  const last = P[P.length - 1];
  if (span < 14) return [{ ...last, s: U, e: E, label: `${dm(U)} to exam` }]; // too short for phases: straight to timed review
  const at = d => { const f = Math.min(1, (d - S0) / 864e5 / span0); return new Date(U.getFullYear(), U.getMonth(), U.getDate() + Math.round(f * span)); };
  return P.map((p, i) => { const s = at(pd(p.start)), end = i === P.length - 1, e = end ? E : new Date(at(new Date(pd(p.end).getTime() + 864e5)) - 864e5);
    return { ...p, s, e, label: `${dm(s)} to ${end ? 'exam' : dm(e)}` }; }).filter(p => p.s <= p.e);
};
const plan = () => { const t = today(), ph = phases(); $('plan').innerHTML = ph.length ? ph.map(p => { const now = p.s && t >= p.s && t <= p.e; return `<li class="${now ? 'now' : ''}"><span class="d">${esc(p.label)}</span><div><strong>${esc(p.focus)}</strong><p>${esc(p.tasks)}</p></div></li>`; }).join('') : ''; };

pick(0); prog(); tview(); plan();

// small API for the add-on scripts: search.js (open a result, quiz starred questions) and speech.js (read flashcards aloud)
// also: Today, spaced repetition, smart practice and the day-by-day plan (study.js)
window.MBLEX_APP = {
  D, S, save, badge, flag, star, prog, esc, sh, mkQ, optsHTML, record, fig, markHL, today, pd, stats, saveStats, defaultExam, phases,
  setPlanStart: v => { planStart = v; plan(); },
  // rebuilt from numbers so only a real yyyy-mm-dd date reaches S (and nothing from the input is stored as typed)
  setExam: v => { const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(v || ''), d = m && new Date(+m[1], +m[2] - 1, +m[3]);
    const val = d && !isNaN(d) ? `${String(d.getFullYear()).padStart(4, '0')}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}` : '';
    ex.value = val; S.exam = val || undefined; save(); cd(); plan(); },
  refresh: () => { prog(); nav(); if (tab === 'cards') panel(); },
  onRender: f => { onRender.push(f); f(); },
  calm,
  go: ({ area, tab: t, card, topic }) => {
    const i = D.findIndex(d => d.id === area); if (i < 0) return;
    if (i !== cur) pick(i);
    tab = t || 'notes';
    if (card) { cf = 'all'; startDeck(); const at = deck.findIndex(j => D[cur].k[j].id === card); if (at >= 0) ci = at; }
    if (tab === 'quiz' && qz.misses) startQuiz();
    if (topic) openT.add(topic);
    nav(); panel();
    const el = (topic && document.getElementById('topic-' + topic)) || $('panel');
    window.MBLEX_VIEWS?.reveal(el);
    el.scrollIntoView({ behavior: calm() ? 'auto' : 'smooth', block: 'start' });
  },
  // Today's plan buttons: open the mock exam page, or review every missed question there
  practice: () => { window.MBLEX_VIEWS?.show('practice'); },
  misses: () => { if (T && !T.done) return false; T = null; clearInterval(tick); startMisses(); window.MBLEX_VIEWS?.show('practice'); return true; },
  card: () => { if (tab !== 'cards' || !deck.length) return null; const k = D[cur].k[deck[ci]]; return { id: k.id, front: k.tf, back: k.tb, flipped: fl, n: ci + 1, of: deck.length }; },
  flip: v => { if (tab !== 'cards' || !deck.length) return; fl = v; panel(); },
  next: () => { if (tab !== 'cards' || !deck.length) return false; ci = (ci + 1) % deck.length; fl = false; panel(); return ci !== 0; },
  quiz: (ids, label) => { if (T && !T.done) return false; T = null; clearInterval(tick); startList(ids, label); window.MBLEX_VIEWS?.reveal($('test')); $('test').scrollIntoView({ behavior: calm() ? 'auto' : 'smooth', block: 'start' }); return true; },
};
document.addEventListener('mblex:srs', () => { nav(); if (tab === 'cards') panel(); else upStrip(); });
// ratings change on Practice and answers on Today: bring the area list and strip up to date when Study opens
document.addEventListener('mblex:view', e => { if (e.detail === 'study') prog(); });
document.dispatchEvent(new Event('mblex:ready'));
})();
