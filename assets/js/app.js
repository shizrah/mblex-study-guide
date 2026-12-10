/*
 * MBLEx study guide app.
 * Content lives in /data (JSON). This file only renders it.
 * Data comes from window.MBLEX_DATA when the single-file build inlines it,
 * otherwise it is fetched from data/*.json (needs a local web server; see README).
 */
(async () => {
const $ = id => document.getElementById(id);

async function loadData() {
  if (window.MBLEX_DATA) return window.MBLEX_DATA;
  const get = p => fetch(p).then(r => { if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); });
  const index = await get('data/areas.json');
  const areas = await Promise.all(index.areas.map(async a => ({ ...a, ...(await get('data/' + a.file)) })));
  const plan = await get('data/study-plan.json');
  return { areas, plan };
}

let DATA;
try { DATA = await loadData(); }
catch (e) {
  $('panel').innerHTML = `<p><strong>Couldn't load the study content.</strong></p><p class="mut">Opening index.html straight from disk blocks data files. Run <code>python3 -m http.server</code> in the repo folder and open http://localhost:8000, or open <code>dist/mblex-study-guide.html</code> instead. (${e.message})</p>`;
  return;
}

const art = window.MBLEX_ART;
const live = x => x.status !== 'retired';
const D = DATA.areas.slice().sort((a, b) => b.weight - a.weight || a.order - b.order).map(a => ({
  id: a.id, n: a.name, s: a.short, w: a.weight, c: a.color,
  f: a.facts.filter(live).map(x => x.text),
  k: a.flashcards.filter(live).map(x => [x.front, x.back]),
  q: a.questions.filter(live).map(x => ({ stem: x.stem, options: x.options, answer: x.answer, why: x.explanation }))
}));

const K = 'mblex-guide-v1';
let S = {}; try { S = JSON.parse(localStorage.getItem(K)) || {}; } catch (e) { S = {}; }
S.known = S.known || {}; S.best = S.best || {};
const save = () => { try { localStorage.setItem(K, JSON.stringify(S)); } catch (e) {} };
const sh = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const svg = (d, cls) => `<svg viewBox="0 0 200 150" role="img" aria-label="${d.s} illustration"${cls ? ` class="${cls}"` : ''}>${art[d.id] ? art[d.id](d.c) : ''}</svg>`;
const pd = s => { const [y, m, d] = s.split('-').map(Number); return new Date(y, m - 1, d); };
const today = () => { const t = new Date(); return new Date(t.getFullYear(), t.getMonth(), t.getDate()); };
const mkQ = (d, q) => ({ d, text: q.stem, o: sh(q.options.map((t, i) => ({ t, ok: i === q.answer }))), why: q.why });

// countdown
const ex = $('exam'); ex.value = S.exam || '';
const defaultExam = DATA.plan.examTargetDefault || '2027-04-15';
const cd = () => { const dt = S.exam ? pd(S.exam) : pd(defaultExam); const n = Math.round((dt - today()) / 864e5); $('days').textContent = S.exam ? (n >= 0 ? `${n} days to your exam` : 'Exam date has passed') : `About ${n} days to mid-April 2027`; };
ex.addEventListener('change', () => { S.exam = ex.value || undefined; save(); cd(); plan(); }); cd();

// nav + panel
let cur = 0, tab = 'facts', deck = [], ci = 0, fl = false, qz = null;
const nav = () => { $('nav').innerHTML = D.map((d, i) => `<button style="--c:${d.c}" data-i="${i}" aria-current="${i === cur}">${svg(d)}<span class="nm">${d.s}</span><span class="bar"><i style="width:${d.w * 5}%"></i><em>${d.w}%</em></span></button>`).join(''); };
const startDeck = () => { deck = sh(D[cur].k.map((_, i) => i)); ci = 0; fl = false; };
const startQuiz = () => { qz = { qs: sh(D[cur].q).map(q => mkQ(D[cur], q)), i: 0, right: 0, ans: -1 }; };
const body = () => {
  const d = D[cur], kn = S.known[d.id] || [];
  if (tab === 'facts') return `<ul>${d.f.map(x => `<li>${x}</li>`).join('')}</ul>`;
  if (tab === 'cards') {
    if (!deck.length) return '<p class="mut">No flashcards in this area yet.</p>';
    const k = d.k[deck[ci]];
    return `<button class="flip${fl ? ' back' : ''}" id="flip" aria-live="polite">${fl ? k[1] : k[0]}<small>${fl ? 'Answer' : 'Tap to flip'}</small></button>
    <div class="row"><span class="mut">Card ${ci + 1} of ${deck.length} · ${kn.length} marked known</span><span class="sp"></span>
    <button class="btn" data-a="again">Still learning</button><button class="btn pri" data-a="got">Got it</button><button class="btn" data-a="shuffle">Shuffle</button></div>`;
  }
  if (!qz.qs.length) return '<p class="mut">No quiz questions in this area yet.</p>';
  if (qz.i >= qz.qs.length) { const p = Math.round(qz.right / qz.qs.length * 100);
    return `<p class="q">You scored ${qz.right} of ${qz.qs.length} (${p}%).</p><p class="mut">Best so far: ${S.best[d.id] ?? p}%</p><div class="row"><button class="btn pri" data-a="retry">Try again</button><button class="btn" data-a="tocards">Review flashcards</button></div>`; }
  const q = qz.qs[qz.i], a = qz.ans;
  return `<p class="mut">Question ${qz.i + 1} of ${qz.qs.length}</p><p class="q">${q.text}</p><div class="opts">${q.o.map((o, j) => `<button class="opt${a < 0 ? '' : o.ok ? ' right' : j === a ? ' wrong' : ''}" data-o="${j}"${a < 0 ? '' : ' disabled'}>${o.t}</button>`).join('')}</div>
  ${a < 0 ? '' : `<div class="why"><strong>${q.o[a].ok ? 'Correct.' : 'Not quite.'}</strong> ${q.why}</div><div class="row"><span class="sp"></span><button class="btn pri" data-a="next">${qz.i + 1 < qz.qs.length ? 'Next question' : 'See score'}</button></div>`}`;
};
const panel = () => {
  const d = D[cur], p = $('panel'); p.style.setProperty('--c', d.c);
  p.innerHTML = `<div class="ph">${svg(d)}<div class="pt"><h2>${d.n}</h2><div class="meta">${d.w}% of the exam, about ${d.w} of 100 questions · ${d.k.length} flashcards · ${d.q.length} quiz questions</div>
  <div class="tabs">${[['facts', 'Key facts'], ['cards', 'Flashcards'], ['quiz', 'Quiz']].map(([t, l]) => `<button class="btn" data-t="${t}" aria-pressed="${tab === t}">${l}</button>`).join('')}</div></div></div><div class="pb">${body()}</div>`;
};
const pick = i => { cur = i; startDeck(); startQuiz(); nav(); panel(); };
$('nav').addEventListener('click', e => { const b = e.target.closest('button[data-i]'); if (b) { pick(+b.dataset.i); if (innerWidth <= 860) $('panel').scrollIntoView({ behavior: 'smooth', block: 'start' }); } });
$('panel').addEventListener('click', e => {
  const d = D[cur], b = e.target.closest('button'); if (!b) return;
  if (b.dataset.t) { tab = b.dataset.t; panel(); return; }
  if (b.id === 'flip') { fl = !fl; panel(); $('flip').focus(); return; }
  if (b.dataset.o !== undefined && qz.ans < 0) { qz.ans = +b.dataset.o; if (qz.qs[qz.i].o[qz.ans].ok) qz.right++; panel(); return; }
  const a = b.dataset.a, kn = new Set(S.known[d.id] || []);
  if (a === 'got' || a === 'again') { a === 'got' ? kn.add(deck[ci]) : kn.delete(deck[ci]); S.known[d.id] = [...kn]; save(); ci = (ci + 1) % deck.length; fl = false; prog(); }
  if (a === 'shuffle') startDeck();
  if (a === 'next') { qz.i++; qz.ans = -1; if (qz.i >= qz.qs.length) { const p = Math.round(qz.right / qz.qs.length * 100); S.best[d.id] = Math.max(S.best[d.id] || 0, p); save(); prog(); } }
  if (a === 'retry') startQuiz();
  if (a === 'tocards') { tab = 'cards'; startDeck(); }
  panel();
});
document.addEventListener('keydown', e => { if (tab !== 'cards' || !deck.length || e.target.tagName === 'INPUT') return; if (e.key === ' ' && document.activeElement?.id === 'flip') return; if (e.key === 'ArrowRight') { ci = (ci + 1) % deck.length; fl = false; panel(); } if (e.key === 'ArrowLeft') { ci = (ci - 1 + deck.length) % deck.length; fl = false; panel(); } });

// progress
const prog = () => { $('prog').innerHTML = D.map(d => { const k = (S.known[d.id] || []).length, kp = d.k.length ? Math.round(k / d.k.length * 100) : 0, b = S.best[d.id];
  return `<div class="pr" style="--c:${d.c}"><span class="nm">${d.s} <span class="mut">${d.w}%</span></span><div><div class="bar"><span class="track" style="flex:1"><i style="width:${kp}%"></i></span><em>${k}/${d.k.length} cards</em></div><div class="bar"><span class="track" style="flex:1"><i style="width:${b || 0}%"></i></span><em>${b === undefined ? 'no quiz yet' : `best quiz ${b}%`}</em></div></div></div>`; }).join(''); };

// timed test
let T = null, tick = null;
const PER = 66; // seconds per question: 110 min / 100 questions
const tview = () => {
  const el = $('test');
  if (!T) { const n = D.reduce((s, d) => s + d.q.length, 0); el.innerHTML = `<div class="test"><p><strong>${n} questions · ${Math.round(n * PER / 60)} minutes</strong></p><p class="mut">${S.last ? `Last attempt: ${S.last}` : 'Results show a rating per area, like the diagnostic report FSMTB sends after a failed attempt.'}</p><div class="row"><button class="btn pri" data-a="start">Start test</button></div></div>`; return; }
  if (T.done) { const per = D.map(d => { const qs = T.qs.filter(q => q.d === d), r = T.qs.reduce((s, q, i) => s + (q.d === d && T.a[i] !== undefined && q.o[T.a[i]].ok ? 1 : 0), 0), p = qs.length ? Math.round(r / qs.length * 100) : 0; return `<li>${d.s}: ${r}/${qs.length}, ${p >= 75 ? 'Good' : p >= 60 ? 'Borderline' : 'Poor'}</li>`; }).join('');
    el.innerHTML = `<div class="test"><p class="q">${T.score} of ${T.qs.length} correct (${Math.round(T.score / T.qs.length * 100)}%)${T.out ? ' · time ran out' : ''}</p><ul>${per}</ul><p class="mut">Good is 75% or more and Borderline 60 to 74% here; FSMTB doesn't publish its cut-offs.</p><div class="row"><button class="btn pri" data-a="reset">Done</button></div></div>`; return; }
  const q = T.qs[T.i], s = Math.max(0, T.end - Date.now()) / 1000 | 0;
  el.innerHTML = `<div class="test" style="--c:${q.d.c}"><div class="row" style="margin:0 0 12px"><span class="mut">Question ${T.i + 1} of ${T.qs.length} · ${q.d.s}</span><span class="sp"></span><span class="timer" id="tm">${s / 60 | 0}:${String(s % 60).padStart(2, '0')}</span></div><p class="q">${q.text}</p><div class="opts">${q.o.map((o, j) => `<button class="opt${T.a[T.i] === j ? ' sel' : ''}" data-o="${j}">${o.t}</button>`).join('')}</div><div class="row"><span class="sp"></span><button class="btn pri" data-a="tnext"${T.a[T.i] === undefined ? ' disabled' : ''}>${T.i + 1 < T.qs.length ? 'Next' : 'Finish'}</button></div></div>`;
};
const finish = out => { clearInterval(tick); T.done = true; T.out = out; T.score = T.qs.reduce((s, q, i) => s + (T.a[i] !== undefined && q.o[T.a[i]].ok ? 1 : 0), 0); const t = today(); S.last = `${T.score}/${T.qs.length} on ${t.toLocaleDateString(undefined, { month: 'short', day: 'numeric' })}`; save(); tview(); };
$('test').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return;
  if (b.dataset.a === 'start') { const qs = sh(D.flatMap(d => d.q.map(q => mkQ(d, q)))); T = { qs, i: 0, a: [], end: Date.now() + qs.length * PER * 1000 }; tick = setInterval(() => { const s = Math.max(0, T.end - Date.now()) / 1000 | 0; const m = $('tm'); if (m) m.textContent = `${s / 60 | 0}:${String(s % 60).padStart(2, '0')}`; if (s <= 0) finish(true); }, 1000); tview(); return; }
  if (b.dataset.o !== undefined) { T.a[T.i] = +b.dataset.o; tview(); return; }
  if (b.dataset.a === 'tnext') { if (T.i + 1 < T.qs.length) { T.i++; tview(); } else finish(false); return; }
  if (b.dataset.a === 'reset') { T = null; tview(); }
});

// plan
const plan = () => { const t = today(); $('plan').innerHTML = DATA.plan.phases.map(p => { const now = t >= pd(p.start) && t <= pd(p.end); return `<li class="${now ? 'now' : ''}"><span class="d">${p.label}</span><div><strong>${p.focus}</strong><p>${p.tasks}</p></div></li>`; }).join(''); };

pick(0); prog(); tview(); plan();
})();
