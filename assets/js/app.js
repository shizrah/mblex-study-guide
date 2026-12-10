/*
 * MBLEx study guide app.
 * Content lives in /data (JSON + SVG diagrams). This file only renders it.
 * Data comes from window.MBLEX_DATA when the single-file build inlines it,
 * otherwise it is fetched from data/ (needs a local web server; see README).
 */
(async () => {
const $ = id => document.getElementById(id);

async function loadData() {
  if (window.MBLEX_DATA) return window.MBLEX_DATA;
  const get = (p, text) => fetch(p).then(r => { if (!r.ok) throw new Error(`${p}: ${r.status}`); return text ? r.text() : r.json(); });
  const index = await get('data/areas.json');
  const areas = await Promise.all(index.areas.map(async a => ({ ...a, ...(await get('data/' + a.file)) })));
  const plan = await get('data/study-plan.json');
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

const art = window.MBLEX_ART;
const live = x => x.status !== 'retired';
const DG = {}; (DATA.diagrams || []).forEach(d => { DG[d.id] = d; });
const D = DATA.areas.slice().sort((a, b) => b.weight - a.weight || a.order - b.order).map(a => ({
  id: a.id, n: a.name, s: a.short, w: a.weight, c: a.color,
  t: (a.topics || []).filter(live),
  f: a.facts.filter(live).map(x => x.text),
  k: a.flashcards.filter(live).map(x => ({ id: x.id, f: x.front, b: x.back, dg: x.diagram, hl: x.highlight })),
  q: a.questions.filter(live).map(x => ({ id: x.id, stem: x.stem, options: x.options, answer: x.answer, why: x.explanation, dg: x.diagram, hl: x.highlight })),
  g: (DATA.diagrams || []).filter(d => d.area === a.id)
}));
const byId = {}; D.forEach(d => d.q.forEach(q => { byId[q.id] = [d, q]; }));

// saved state (this browser only)
const K = 'mblex-guide-v1';
let S = {}; try { S = JSON.parse(localStorage.getItem(K)) || {}; } catch (e) { S = {}; }
S.best = S.best || {}; S.kc = S.kc || {}; S.miss = S.miss || {};
if (S.known && !S.kcMigrated) { // v1 stored known cards by position; convert to card ids once
  D.forEach(d => (S.known[d.id] || []).forEach(i => { if (d.k[i]) S.kc[d.k[i].id] = 1; }));
  S.kcMigrated = 1;
}
const save = () => { try { localStorage.setItem(K, JSON.stringify(S)); } catch (e) {} };
save();

const pl = (n, w) => `${n} ${w}${n === 1 ? '' : 's'}`;
const sh = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const svg = (d, cls) => `<svg viewBox="0 0 200 150" role="img" aria-label="${d.s} illustration"${cls ? ` class="${cls}"` : ''}>${art[d.id] ? art[d.id](d.c) : ''}</svg>`;
const pd = s => { const [y, m, d] = s.split('-').map(Number); return new Date(y, m - 1, d); };
const today = () => { const t = new Date(); return new Date(t.getFullYear(), t.getMonth(), t.getDate()); };
const mkQ = (d, q) => ({ d, id: q.id, text: q.stem, dg: q.dg, hl: q.hl, o: sh(q.options.map((t, i) => ({ t, ok: i === q.answer }))), why: q.why });
const missCount = d => d ? d.q.filter(q => S.miss[q.id]).length : Object.keys(S.miss).filter(id => byId[id]).length;
const record = (q, ok) => { if (ok) delete S.miss[q.id]; else S.miss[q.id] = 1; save(); if (!T && !MQ) tview(); };

// diagrams: mode 'show' (labels visible), 'quiz' (tap to reveal), 'hl' (one label marked, all text hidden)
const fig = (id, mode, hl) => {
  const g = DG[id]; if (!g) return '';
  const raw = g.svg.replace(/<\?xml[^>]*>/, '').replace('<svg ', `<svg role="img" aria-label="${g.alt.replace(/"/g, '&quot;')}" `);
  const n = (raw.match(/class="lbl"/g) || []).length;
  return `<figure class="dg ${mode === 'quiz' ? 'quiz' : mode === 'hl' ? 'hlm' : ''}" data-dg="${id}"${hl ? ` data-hl="${hl.replace(/"/g, '&quot;')}"` : ''}>${raw}
  <figcaption>${mode === 'hl' ? '' : `<strong>${g.title}</strong>`}${mode === 'quiz' ? ` · <span class="rv">0 of ${n} labels shown</span> · tap a marker to reveal it` : ''}${mode === 'show' ? ` · <span class="mut">${g.credit}</span>` : ''}</figcaption></figure>`;
};
const markHL = root => root.querySelectorAll('figure.hlm[data-hl]').forEach(f => f.querySelectorAll('.lbl').forEach(l => l.classList.toggle('hl', l.dataset.label === f.dataset.hl)));
const reveal = (f, all) => { const ls = f.querySelectorAll('.lbl'); if (all !== undefined) ls.forEach(l => l.classList.toggle('show', all)); const n = f.querySelectorAll('.lbl.show').length; const r = f.querySelector('.rv'); if (r) r.textContent = `${n} of ${ls.length} labels shown`; };
document.addEventListener('click', e => {
  const l = e.target.closest('figure.quiz .lbl'); if (l) { l.classList.toggle('show'); reveal(l.closest('figure')); }
});

// countdown
const ex = $('exam'); ex.value = S.exam || '';
const defaultExam = DATA.plan.examTargetDefault || '2027-04-15';
const cd = () => { const dt = S.exam ? pd(S.exam) : pd(defaultExam); const n = Math.round((dt - today()) / 864e5); $('days').textContent = S.exam ? (n >= 0 ? `${n} days to your exam` : 'Exam date has passed') : `About ${n} days to mid-April 2027`; };
ex.addEventListener('change', () => { S.exam = ex.value || undefined; save(); cd(); plan(); }); cd();

// shared quiz component (area quiz and misses review)
const quizHTML = (qz, d) => {
  if (!qz.qs.length) return `<p class="mut">${qz.misses ? 'No missed questions to review. Nice work.' : 'No quiz questions in this area yet.'}</p>`;
  if (qz.i >= qz.qs.length) { const p = Math.round(qz.right / qz.qs.length * 100);
    return `<p class="q">You scored ${qz.right} of ${qz.qs.length} (${p}%).</p>${d && !qz.misses ? `<p class="mut">Best so far: ${S.best[d.id] ?? p}%</p>` : ''}<div class="row"><button class="btn pri" data-a="retry">Try again</button>${missCount(d) ? `<button class="btn" data-a="misses">Review misses (${missCount(d)})</button>` : ''}${d ? '<button class="btn" data-a="tocards">Review flashcards</button>' : ''}</div>`; }
  const q = qz.qs[qz.i], a = qz.ans;
  return `<p class="mut">${qz.misses ? 'Reviewing misses · ' : ''}Question ${qz.i + 1} of ${qz.qs.length}${qz.misses ? ` · ${q.d.s}` : ''}</p>${q.dg ? fig(q.dg, q.hl && a < 0 ? 'hl' : 'show', q.hl) : ''}<p class="q">${q.text}</p><div class="opts">${q.o.map((o, j) => `<button class="opt${a < 0 ? '' : o.ok ? ' right' : j === a ? ' wrong' : ''}" data-o="${j}"${a < 0 ? '' : ' disabled'}>${o.t}</button>`).join('')}</div>
  ${a < 0 ? '' : `<div class="why"><strong>${q.o[a].ok ? 'Correct.' : 'Not quite.'}</strong> ${q.why}</div><div class="row"><span class="sp"></span><button class="btn pri" data-a="next">${qz.i + 1 < qz.qs.length ? 'Next question' : 'See score'}</button></div>`}`;
};
const newQuiz = (qs, misses) => ({ qs, misses, i: 0, right: 0, ans: -1 });

// nav + panel
let cur = 0, tab = 'notes', deck = [], ci = 0, fl = false, qz = null, onlyLearning = false;
const nav = () => { $('nav').innerHTML = D.map((d, i) => `<button style="--c:${d.c}" data-i="${i}" aria-current="${i === cur}">${svg(d)}<span class="nm">${d.s}</span><span class="bar"><i style="width:${d.w * 5}%"></i><em>${d.w}%</em></span></button>`).join(''); };
const startDeck = () => { const d = D[cur]; deck = sh(d.k.map((_, i) => i).filter(i => !onlyLearning || !S.kc[d.k[i].id])); ci = 0; fl = false; };
const startQuiz = misses => { const d = D[cur]; qz = newQuiz(sh(d.q.filter(q => !misses || S.miss[q.id])).map(q => mkQ(d, q)), misses); };
const TABS = [['notes', 'Study notes'], ['diagrams', 'Diagrams'], ['cards', 'Flashcards'], ['quiz', 'Quiz']];
const body = () => {
  const d = D[cur];
  if (tab === 'notes') {
    const topics = d.t.map(t => `<section class="topic"><h3>${t.title}</h3>${t.diagram ? fig(t.diagram, 'show') : ''}<ul>${t.body.map(x => `<li>${x}</li>`).join('')}</ul></section>`).join('');
    return `${topics}<section class="topic"><h3>Key facts</h3><ul class="cols">${d.f.map(x => `<li>${x}</li>`).join('')}</ul></section>`;
  }
  if (tab === 'diagrams') {
    if (!d.g.length) return '<p class="mut">Diagrams for this area are coming in a later batch.</p>';
    return `<p class="mut">Labels start hidden. Name each marker in your head, then tap it to check. Use the buttons to show or hide all labels.</p>${d.g.map(g => `${fig(g.id, 'quiz')}<div class="row"><button class="btn" data-a="showall" data-g="${g.id}">Show all labels</button><button class="btn" data-a="hideall" data-g="${g.id}">Hide all labels</button></div>`).join('<hr>')}`;
  }
  if (tab === 'cards') {
    const known = d.k.filter(k => S.kc[k.id]).length;
    const filt = `<div class="row" style="margin:0 0 14px"><button class="btn" data-a="all" aria-pressed="${!onlyLearning}">All cards (${d.k.length})</button><button class="btn" data-a="learning" aria-pressed="${onlyLearning}">Still learning (${d.k.length - known})</button></div>`;
    if (!deck.length) return filt + `<p class="mut">${onlyLearning ? 'Every card here is marked "Got it". Switch to All cards to keep reviewing.' : 'No flashcards in this area yet.'}</p>`;
    const k = d.k[deck[ci]];
    return `${filt}${k.dg ? fig(k.dg, k.hl ? 'hl' : 'show', k.hl) : ''}<button class="flip${fl ? ' back' : ''}" id="flip" aria-live="polite">${fl ? k.b : k.f}<small>${fl ? 'Answer' : 'Tap to flip'}</small></button>
    <div class="row"><span class="mut">Card ${ci + 1} of ${deck.length} · ${known} of ${d.k.length} marked known</span><span class="sp"></span>
    <button class="btn" data-a="again">Still learning</button><button class="btn pri" data-a="got">Got it</button><button class="btn" data-a="shuffle">Shuffle</button></div>`;
  }
  const m = missCount(d);
  return (qz.i === 0 && qz.ans < 0 && !qz.misses && m ? `<div class="row" style="margin:0 0 14px"><span class="mut">${m} missed question${m > 1 ? 's' : ''} in this area.</span><button class="btn" data-a="misses">Review misses</button></div>` : '') + quizHTML(qz, d);
};
const panel = () => {
  const d = D[cur], p = $('panel'); p.style.setProperty('--c', d.c);
  p.innerHTML = `<div class="ph">${svg(d)}<div class="pt"><h2>${d.n}</h2><div class="meta">${d.w}% of the exam, about ${d.w} of 100 questions · ${pl(d.t.length, 'topic')} · ${pl(d.g.length, 'diagram')} · ${pl(d.k.length, 'flashcard')} · ${pl(d.q.length, 'quiz question')}</div>
  <div class="tabs">${TABS.map(([t, l]) => `<button class="btn" data-t="${t}" aria-pressed="${tab === t}">${l}</button>`).join('')}</div></div></div><div class="pb">${body()}</div>`;
  markHL(p);
};
const pick = i => { cur = i; startDeck(); startQuiz(); nav(); panel(); };
$('nav').addEventListener('click', e => { const b = e.target.closest('button[data-i]'); if (b) { pick(+b.dataset.i); if (innerWidth <= 860) $('panel').scrollIntoView({ behavior: 'smooth', block: 'start' }); } });
$('panel').addEventListener('click', e => {
  const d = D[cur], b = e.target.closest('button'); if (!b) return;
  if (b.dataset.t) { tab = b.dataset.t; if (tab === 'quiz' && qz.misses) startQuiz(); panel(); return; }
  if (b.id === 'flip') { fl = !fl; panel(); $('flip').focus(); return; }
  if (b.dataset.o !== undefined && qz.ans < 0) { qz.ans = +b.dataset.o; const q = qz.qs[qz.i], ok = q.o[qz.ans].ok; if (ok) qz.right++; record(q, ok); panel(); return; }
  const a = b.dataset.a;
  if (a === 'showall' || a === 'hideall') { const f = $('panel').querySelector(`figure[data-dg="${b.dataset.g}"]`); if (f) reveal(f, a === 'showall'); return; }
  if (a === 'got' || a === 'again') { const id = d.k[deck[ci]].id; if (a === 'got') S.kc[id] = 1; else delete S.kc[id]; save(); ci = (ci + 1) % deck.length; fl = false; prog(); }
  if (a === 'all' || a === 'learning') { onlyLearning = a === 'learning'; startDeck(); }
  if (a === 'shuffle') startDeck();
  if (a === 'next') { qz.i++; qz.ans = -1; if (qz.i >= qz.qs.length && !qz.misses) { const p = Math.round(qz.right / qz.qs.length * 100); S.best[d.id] = Math.max(S.best[d.id] || 0, p); save(); prog(); } if (qz.i >= qz.qs.length) prog(); }
  if (a === 'retry') startQuiz(qz.misses);
  if (a === 'misses') startQuiz(true);
  if (a === 'tocards') { tab = 'cards'; startDeck(); }
  panel();
});
document.addEventListener('keydown', e => { if (tab !== 'cards' || !deck.length || e.target.tagName === 'INPUT') return; if (e.key === ' ' && document.activeElement?.id === 'flip') return; if (e.key === 'ArrowRight') { ci = (ci + 1) % deck.length; fl = false; panel(); } if (e.key === 'ArrowLeft') { ci = (ci - 1 + deck.length) % deck.length; fl = false; panel(); } });

// progress
const prog = () => { $('prog').innerHTML = D.map(d => { const k = d.k.filter(c => S.kc[c.id]).length, kp = d.k.length ? Math.round(k / d.k.length * 100) : 0, b = S.best[d.id], m = missCount(d);
  return `<div class="pr" style="--c:${d.c}"><span class="nm">${d.s} <span class="mut">${d.w}%</span></span><div><div class="bar"><span class="track" style="flex:1"><i style="width:${kp}%"></i></span><em>${k}/${d.k.length} cards</em></div><div class="bar"><span class="track" style="flex:1"><i style="width:${b || 0}%"></i></span><em>${b === undefined ? 'no quiz yet' : `best quiz ${b}%`}${m ? ` · ${m} to review` : ''}</em></div></div></div>`; }).join(''); };

// timed test: full exam (100, weighted like the MBLEx) or every question; plus untimed misses review
let T = null, tick = null, MQ = null;
const PER = 66; // seconds per question: 110 min / 100 questions
const bank = () => D.reduce((s, d) => s + d.q.length, 0);
const weighted = () => sh(D.flatMap(d => sh(d.q).slice(0, d.w).map(q => mkQ(d, q))));
const tview = () => {
  const el = $('test');
  if (MQ) { el.innerHTML = `<div class="test" style="--c:${MQ.qs[Math.min(MQ.i, MQ.qs.length - 1)]?.d.c || 'var(--ink)'}">${quizHTML(MQ, null)}${MQ.i >= MQ.qs.length || !MQ.qs.length ? '<div class="row"><button class="btn" data-a="mdone">Done</button></div>' : ''}</div>`; markHL(el); return; }
  if (!T) { const n = bank(), w = D.reduce((s, d) => s + Math.min(d.w, d.q.length), 0), m = missCount();
    el.innerHTML = `<div class="test"><p><strong>Full exam: ${w} questions · ${Math.round(w * PER / 60)} minutes</strong></p><p class="mut">${w < 100 ? `Drawn by exam weight (up to 17 Assessment, 16 Ethics … 11 A&amp;P). The bank has ${n} questions so far, so this test is shorter than 100 until it grows.` : 'Drawn by exam weight: 17 Assessment, 16 Ethics, 15 Benefits, 15 Practice, 14 Pathology, 12 Kinesiology, 11 A&amp;P.'}</p><p class="mut">${S.last ? `Last attempt: ${S.last}` : 'Results show a rating per area, like the diagnostic report FSMTB sends after a failed attempt.'}</p><div class="row"><button class="btn pri" data-a="start">Start full exam</button><button class="btn" data-a="startall">Every question (${n})</button>${m ? `<button class="btn" data-a="mreview">Review misses (${m})</button>` : ''}</div></div>`; return; }
  if (T.done) { const per = D.map(d => { const qs = T.qs.filter(q => q.d === d); if (!qs.length) return ''; const r = T.qs.reduce((s, q, i) => s + (q.d === d && T.a[i] !== undefined && q.o[T.a[i]].ok ? 1 : 0), 0), p = Math.round(r / qs.length * 100); return `<li>${d.s}: ${r}/${qs.length}, ${p >= 75 ? 'Good' : p >= 60 ? 'Borderline' : 'Poor'}</li>`; }).join('');
    el.innerHTML = `<div class="test"><p class="q">${T.score} of ${T.qs.length} correct (${Math.round(T.score / T.qs.length * 100)}%)${T.out ? ' · time ran out' : ''}</p><ul>${per}</ul><p class="mut">Good is 75% or more and Borderline 60 to 74% here; FSMTB doesn't publish its cut-offs.</p><div class="row"><button class="btn pri" data-a="reset">Done</button>${missCount() ? `<button class="btn" data-a="mreview">Review misses (${missCount()})</button>` : ''}</div></div>`; return; }
  const q = T.qs[T.i], s = Math.max(0, T.end - Date.now()) / 1000 | 0;
  el.innerHTML = `<div class="test" style="--c:${q.d.c}"><div class="row" style="margin:0 0 12px"><span class="mut">Question ${T.i + 1} of ${T.qs.length} · ${q.d.s}</span><span class="sp"></span><span class="timer" id="tm">${s / 60 | 0}:${String(s % 60).padStart(2, '0')}</span></div>${q.dg ? fig(q.dg, q.hl ? 'hl' : 'show', q.hl) : ''}<p class="q">${q.text}</p><div class="opts">${q.o.map((o, j) => `<button class="opt${T.a[T.i] === j ? ' sel' : ''}" data-o="${j}">${o.t}</button>`).join('')}</div><div class="row"><span class="sp"></span><button class="btn pri" data-a="tnext"${T.a[T.i] === undefined ? ' disabled' : ''}>${T.i + 1 < T.qs.length ? 'Next' : 'Finish'}</button></div></div>`;
  markHL(el);
};
const finish = out => { clearInterval(tick); T.done = true; T.out = out; T.score = T.qs.reduce((s, q, i) => { const ok = T.a[i] !== undefined && q.o[T.a[i]].ok; if (T.a[i] !== undefined) record(q, ok); return s + (ok ? 1 : 0); }, 0); const t = today(); S.last = `${T.score}/${T.qs.length} on ${t.toLocaleDateString(undefined, { month: 'short', day: 'numeric' })}`; save(); prog(); tview(); };
const begin = qs => { T = { qs, i: 0, a: [], end: Date.now() + qs.length * PER * 1000 }; tick = setInterval(() => { const s = Math.max(0, T.end - Date.now()) / 1000 | 0; const m = $('tm'); if (m) m.textContent = `${s / 60 | 0}:${String(s % 60).padStart(2, '0')}`; if (s <= 0) finish(true); }, 1000); tview(); };
const startMisses = () => { MQ = newQuiz(sh(Object.keys(S.miss).filter(id => byId[id]).map(id => mkQ(...byId[id]))), true); tview(); };
$('test').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; const a = b.dataset.a;
  if (MQ) {
    if (b.dataset.o !== undefined && MQ.ans < 0) { MQ.ans = +b.dataset.o; const q = MQ.qs[MQ.i], ok = q.o[MQ.ans].ok; if (ok) MQ.right++; record(q, ok); }
    if (a === 'next') { MQ.i++; MQ.ans = -1; if (MQ.i >= MQ.qs.length) prog(); }
    if (a === 'retry' || a === 'misses') { startMisses(); return; }
    if (a === 'mdone') { MQ = null; prog(); }
    tview(); return;
  }
  if (a === 'start') { begin(weighted()); return; }
  if (a === 'startall') { begin(sh(D.flatMap(d => d.q.map(q => mkQ(d, q))))); return; }
  if (a === 'mreview') { T = null; startMisses(); return; }
  if (b.dataset.o !== undefined) { T.a[T.i] = +b.dataset.o; tview(); return; }
  if (a === 'tnext') { if (T.i + 1 < T.qs.length) { T.i++; tview(); } else finish(false); return; }
  if (a === 'reset') { T = null; tview(); }
});

// plan
const plan = () => { const t = today(); $('plan').innerHTML = DATA.plan.phases.map(p => { const now = t >= pd(p.start) && t <= pd(p.end); return `<li class="${now ? 'now' : ''}"><span class="d">${p.label}</span><div><strong>${p.focus}</strong><p>${p.tasks}</p></div></li>`; }).join(''); };

pick(0); prog(); tview(); plan();
})();
