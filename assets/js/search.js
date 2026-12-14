/*
 * Site-wide search and the Starred list.
 * Searches study notes, key facts, flashcards, quiz questions, diagram labels and the
 * anatomy atlas, all in the browser (no server, works offline). Every word typed must
 * appear; matches in a title or a flashcard front rank first. Press "/" to jump here.
 * Stars come from assets/js/stars.js; "Starred" lists them, and starred questions can be
 * quizzed in the practice test panel.
 */
(() => {
const box = document.getElementById('find'); if (!box) return;
const esc = t => String(t ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const norm = t => String(t ?? '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
const live = x => x && x.status !== 'retired';
const ST = () => window.MBLEX_STARS;
const TYPES = [['all', 'All'], ['topic', 'Notes'], ['card', 'Flashcards'], ['question', 'Questions'], ['diagram', 'Diagrams'], ['atlas', 'Atlas']];
const TNAME = { topic: 'Study note', fact: 'Key fact', card: 'Flashcard', question: 'Question', diagram: 'Diagram', atlas: 'Atlas' };
const PAGE = 30;

let IX = null, building = null, q = '', type = 'all', starred = false, shown = PAGE;

async function atlasData() {
  if (window.MBLEX_ATLAS_DATA) return window.MBLEX_ATLAS_DATA;
  try { // dev server: same files atlas.js fetches
    const get = p => fetch(p).then(r => { if (!r.ok) throw new Error(p); return r.json(); });
    const index = await get('data/atlas/index.json');
    return { systems: await Promise.all(index.systems.map(async s => ({ ...s, ...(await get('data/atlas/' + s.file)) }))) };
  } catch (e) { return { systems: [] }; }
}

// one flat list of searchable entries: { type, id, area, c (colour), title, text, more, hay, ht }
async function build() {
  if (!window.MBLEX_DATA) await new Promise(r => document.addEventListener('mblex:ready', r, { once: true })); // dev: app.js is still fetching
  const D = window.MBLEX_DATA, out = [];
  const add = (e) => { e.ht = norm(e.title); e.hay = e.ht + ' \n ' + norm(e.text) + ' ' + norm(e.more || ''); out.push(e); };
  (D?.areas || []).forEach(a => {
    const ar = { area: a.id, an: a.short || a.name, c: a.color };
    (a.topics || []).filter(live).forEach(t => add({ ...ar, type: 'topic', id: t.id, title: t.title, text: (t.body || []).join(' · ') }));
    (a.facts || []).filter(live).forEach(f => add({ ...ar, type: 'fact', id: f.id, title: f.text, text: '' }));
    (a.flashcards || []).filter(live).forEach(k => add({ ...ar, type: 'card', id: k.id, title: k.front, text: k.back }));
    (a.questions || []).filter(live).forEach(x => add({ ...ar, type: 'question', id: x.id, title: x.stem, text: x.explanation, more: x.options.join(' '), opts: x.options, answer: x.answer }));
  });
  const areas = Object.fromEntries((D?.areas || []).map(a => [a.id, a]));
  (D?.diagrams || []).forEach(g => { const a = areas[g.area] || {};
    const labels = g.labels || [...new Set([...String(g.svg || '').matchAll(/data-label="([^"]*)"/g)].map(m => m[1].replace(/&(amp|#39|quot);/g, (_, e) => ({ amp: '&', '#39': "'", quot: '"' }[e]))))];
    add({ type: 'diagram', id: g.id, area: g.area, an: a.short || a.name || '', c: a.color, title: g.title, text: labels.join(' · '), more: g.alt || '' }); });
  const at = await atlasData();
  (at.systems || []).forEach(s => (s.items || []).filter(live).forEach(x => {
    const rows = [['Also called', (x.aka || []).join(', ')], ['Location', x.location], ['Landmarks', (x.landmarks || []).join(', ')], ['Origin', x.origin], ['Insertion', x.insertion], ['Action', x.action], ['Innervation', x.innervation], ['Roots', x.roots], ['Supplies', x.supplies], ['Function', x.function]].filter(r => r[1]);
    add({ type: 'atlas', id: x.id, area: s.id, an: s.label, c: s.color, title: x.name, text: rows.map(r => r[1]).join(' · '), rows });
  }));
  return out;
}
const ensure = () => IX ? Promise.resolve(IX) : (building = building || build().then(x => (IX = x)));

const words = s => norm(s).split(/[^a-z0-9]+/).filter(w => w.length > 0);
const score = (e, ws, phrase) => {
  let n = 0;
  for (const w of ws) {
    const t = e.ht.indexOf(w); if (t < 0 && e.hay.indexOf(w) < 0) return 0;
    n += t < 0 ? 1 : (t === 0 || /[^a-z0-9]/.test(e.ht[t - 1]) ? 4 : 2);
  }
  if (phrase && e.ht.includes(phrase)) n += 6;
  if (e.ht === phrase) n += 10;
  return n + (e.type === 'atlas' || e.type === 'card' ? 0.5 : 0);
};
const search = () => {
  const ws = words(q), phrase = norm(q).trim();
  let hits = IX || [];
  if (starred) hits = hits.filter(e => ST()?.has(e.id));
  if (ws.length) hits = hits.map(e => [score(e, ws, phrase), e]).filter(r => r[0] > 0).sort((a, b) => b[0] - a[0]).map(r => r[1]);
  else if (!starred) hits = [];
  return hits;
};

// highlight every typed word in already-plain text
const mark = (text, ws) => {
  text = String(text ?? ''); if (!ws.length) return esc(text);
  const re = new RegExp(`(${ws.map(w => w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|')})`, 'ig');
  return text.split(re).map((p, i) => i % 2 ? `<mark>${esc(p)}</mark>` : esc(p)).join('');
};
const snip = (text, ws, n = 170) => {
  text = String(text ?? ''); if (text.length <= n) return text;
  const lo = norm(text); let at = Math.min(...ws.map(w => lo.indexOf(w)).filter(i => i >= 0), Infinity); if (at === Infinity) at = 0;
  const s = Math.max(0, at - 60), e = Math.min(text.length, s + n);
  return (s ? '… ' : '') + text.slice(s, e).trim() + (e < text.length ? ' …' : '');
};

const item = (e, ws) => {
  const open = { topic: 'Open notes', fact: 'Open notes', card: 'Open card', question: 'Practice it', diagram: 'Open diagram', atlas: 'Show in atlas' }[e.type];
  let body = '';
  if (e.type === 'topic') body = `<p>${mark(snip(e.text, ws), ws)}</p>`;
  if (e.type === 'card') body = `<details><summary>Show answer</summary><p>${mark(e.text, ws)}</p></details>`;
  if (e.type === 'question') body = `<details><summary>Show answer</summary><ul class="hit-opts">${e.opts.map((o, i) => `<li${i === e.answer ? ' class="ok"' : ''}>${i === e.answer ? '<span class="vh">Correct answer: </span>✓ ' : ''}${mark(o, ws)}</li>`).join('')}</ul><p>${mark(e.text, ws)}</p></details>`;
  if (e.type === 'diagram') body = e.text ? `<p class="mut">Labels: ${mark(snip(e.text, ws), ws)}</p>` : '';
  if (e.type === 'atlas') body = `<details${ws.length && !e.ht.includes(norm(q).trim()) ? ' open' : ''}><summary>Details</summary><dl>${e.rows.map(([k, v]) => `<dt>${k}</dt><dd>${mark(v, ws)}</dd>`).join('')}</dl></details>`;
  return `<li class="hit" style="--c:${esc(e.c || 'var(--ink)')}"><p class="hit-tag">${TNAME[e.type]} · ${esc(e.an)}</p><p class="hit-t">${mark(e.title, ws)}</p>${body}
    <div class="row"><button class="btn" data-open="${esc(e.type)}:${esc(e.id)}">${open}</button>${ST() ? ST().btn(e.id) : ''}</div></li>`;
};

const view = () => {
  const res = box.querySelector('.find-res'); if (!res) return;
  const all = search(), ws = words(q);
  const kind = e => e.type === 'fact' ? 'topic' : e.type;
  const count = t => t === 'all' ? all.length : all.filter(e => kind(e) === t).length;
  const hits = type === 'all' ? all : all.filter(e => kind(e) === type);
  const sb = box.querySelector('[data-f=starred]'); const n = ST()?.count() || 0;
  if (sb) { sb.setAttribute('aria-pressed', starred); sb.textContent = `Starred (${n})`; }
  let status, html = '';
  if (!ws.length && !starred) { status = ''; res.innerHTML = ''; box.querySelector('.find-st').textContent = ''; return; }
  if (!IX) status = 'Loading…';
  else if (starred && !all.length) status = ws.length ? `No starred items match “${q.trim()}”.` : 'Nothing starred yet. Tap ☆ Star on a flashcard, a question or any search result to keep it here.';
  else if (!all.length) status = `No matches for “${q.trim()}”. Try fewer or shorter words.`;
  else status = `${all.length === 1 ? '1 result' : `${all.length} results`}${starred ? ' in Starred' : ''}${ws.length ? ` for “${q.trim()}”` : ''}${type !== 'all' ? ` · showing ${hits.length} ${TYPES.find(t => t[0] === type)[1].toLowerCase()}` : ''}`;
  if (all.length) {
    const qs = starred ? all.filter(e => e.type === 'question').map(e => e.id) : [];
    html += `<div class="row find-f" role="group" aria-label="Filter results">${TYPES.filter(([t]) => t === 'all' || count(t)).map(([t, l]) => `<button class="btn" data-t="${t}" aria-pressed="${type === t}">${l} (${count(t)})</button>`).join('')}${qs.length ? `<span class="sp"></span><button class="btn pri" data-quiz="${qs.join(' ')}">Quiz starred questions (${qs.length})</button>` : ''}</div>`;
    html += `<ol class="hits">${hits.slice(0, shown).map(e => item(e, ws)).join('')}</ol>`;
    if (hits.length > shown) html += `<div class="row"><button class="btn" data-more>Show ${Math.min(PAGE, hits.length - shown)} more of ${hits.length - shown}</button></div>`;
  }
  box.querySelector('.find-st').textContent = status;
  res.innerHTML = html;
};

// index.html already has the bar (so the page doesn't jump when this runs); build it only if a page left it out
if (!box.querySelector('#find-q')) box.innerHTML = `<div class="find-bar" role="search">
  <label for="find-q" class="find-l">Search</label>
  <input type="search" id="find-q" placeholder="Notes, flashcards, questions, diagrams, atlas…" autocomplete="off" spellcheck="false" enterkeyhint="search" aria-describedby="find-hint">
  <button class="btn" data-f="starred" aria-pressed="false">Starred (${ST()?.count() || 0})</button></div>
  <p class="mut find-hint" id="find-hint">Every word you type must match. Press <kbd>/</kbd> to jump here from anywhere.</p>
  <p class="mut find-st" aria-live="polite"></p><div class="find-res"></div>`;
const input = box.querySelector('#find-q');
{ const sb = box.querySelector('[data-f=starred]'); if (sb) sb.textContent = `Starred (${ST()?.count() || 0})`; }
let deb;
input.addEventListener('input', () => { clearTimeout(deb); deb = setTimeout(() => { q = input.value; shown = PAGE; type = 'all'; ensure().then(view); view(); }, 120); });
input.addEventListener('focus', () => { ensure(); }, { once: true });
input.addEventListener('keydown', e => { if (e.key === 'Escape' && input.value) { e.preventDefault(); input.value = ''; q = ''; view(); } });
document.addEventListener('keydown', e => {
  if (e.key !== '/' || e.ctrlKey || e.metaKey || e.altKey || e.target.closest?.('input, select, textarea, [contenteditable]')) return;
  e.preventDefault(); input.focus(); input.select(); input.scrollIntoView({ block: 'center', behavior: (window.MBLEX_APP?.calm ? window.MBLEX_APP.calm() : matchMedia('(prefers-reduced-motion: reduce)').matches) ? 'auto' : 'smooth' });
});
box.addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b) return;
  if (b.dataset.f === 'starred') { starred = !starred; shown = PAGE; type = 'all'; ensure().then(view); view(); return; }
  if (b.dataset.t) { type = b.dataset.t; shown = PAGE; view(); box.querySelector(`.find-f [data-t="${type}"]`)?.focus(); return; }
  if (b.dataset.more !== undefined) { const k = shown; shown += PAGE; view(); box.querySelectorAll('.hit')[k]?.querySelector('button, summary')?.focus(); return; }
  if (b.dataset.quiz) { if (!window.MBLEX_APP?.quiz(b.dataset.quiz.split(' '), 'Starred questions')) box.querySelector('.find-st').textContent = 'Finish the timed test first, then quiz your starred questions.'; return; }
  if (b.dataset.open) {
    const [t, id] = b.dataset.open.split(':'), e2 = IX.find(x => x.type === t && x.id === id), app = window.MBLEX_APP; if (!e2) return;
    if (t === 'atlas') { window.MBLEX_ATLAS?.show(id); return; }
    if (!app) return;
    if (t === 'question') { if (!app.quiz([id], 'Practice question')) box.querySelector('.find-st').textContent = 'Finish the timed test first, then practice this question.'; return; }
    app.go({ area: e2.area, tab: { topic: 'notes', fact: 'notes', card: 'cards', diagram: 'diagrams' }[t], card: t === 'card' ? id : undefined, topic: t === 'topic' ? id : undefined });
    if (t === 'diagram') document.querySelector(`#panel figure[data-dg="${CSS.escape(id)}"]`)?.scrollIntoView({ block: 'start' });
  }
});
// keep the Starred count (and the Starred list) current when a star changes anywhere on the page
document.addEventListener('mblex:stars', () => { const sb = box.querySelector('[data-f=starred]'); if (sb) sb.textContent = `Starred (${ST()?.count() || 0})`; if (starred && IX) { const f = document.activeElement; view(); if (f && !f.isConnected) input.focus(); } });
})();
