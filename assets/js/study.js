/*
 * Today: spaced repetition, smart practice, readiness, and the day-by-day study plan.
 *
 * - Flashcards are scheduled with SM-2 (the SuperMemo 2 algorithm): each rating sets the
 *   card's next due date, so each day shows a short "due today" stack plus a few new cards.
 *   Saved in localStorage 'mblex-srs-v1'.
 * - Weak-area practice (Practice view, #weak) lets you rate your confidence in each area
 *   from 1 to 5 (saved in 'mblex-weak-v1'). Smart practice draws from the areas you rate
 *   1 or 2, plus any your scores say are weak, in proportion to exam weight times weakness.
 *   Your rating stands in for answers until you have some, then your scores take over.
 *   With nothing rated, it draws from every area. Today keeps a one-line shortcut.
 * - The readiness estimate weights your accuracy per area by the official outline weights.
 *   Answer history comes from app.js ('mblex-stats-v1').
 * - The day-by-day plan runs from the start date you pick on the Plan view (today on first
 *   visit) to your exam date and exports to a calendar file (.ics). The phase list (app.js
 *   phases()) is scaled to the same two dates. Settings and ticked days are in 'mblex-plan-v1'.
 * All four keys are included in the optional Google Drive sync (assets/js/sync.js).
 */
(() => {
const start = () => {
const A = window.MBLEX_APP, box = document.getElementById('today'), dayBox = document.getElementById('dayplan');
if (!A || !box) return;
const { D, S, esc } = A;
const datesBox = document.getElementById('plan-dates');
const RK = 'mblex-srs-v1', PK = 'mblex-plan-v1', WK = 'mblex-weak-v1';
const weakBox = document.getElementById('weak');
const read = k => { try { return JSON.parse(localStorage.getItem(k)) || {}; } catch (e) { return {}; } };
const write = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { window.MBLEX_SAVEFAIL?.(e); } };
const ymd = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
const add = (d, n) => new Date(d.getFullYear(), d.getMonth(), d.getDate() + n);
const T0 = () => ymd(A.today());
const unesc = t => String(t).replace(/&(amp|lt|gt|quot|#39);/g, (_, c) => ({ amp: '&', lt: '<', gt: '>', quot: '"', '#39': "'" }[c]));
const pl = (n, w) => `${n} ${w}${n === 1 ? '' : 's'}`;
const fmt = (s, o) => A.pd(s).toLocaleDateString(undefined, o || { weekday: 'short', month: 'short', day: 'numeric' });

// ---------- spaced repetition (SM-2) ----------
let R = read(RK); R.c = R.c || {}; R.nd = R.nd || {}; R.lim = R.lim || 15;
const saveR = () => write(RK, R);
const CARDS = D.flatMap(d => d.k.map(k => ({ d, k })));
if (!R.init) { // first run: cards already marked "Got it" start as young reviews spread over the next week
  let j = 0; CARDS.forEach(({ k }) => { if (S.kc[k.id] && !R.c[k.id]) R.c[k.id] = { e: 2.5, n: 1, i: 1, d: ymd(add(A.today(), 1 + (j++ % 7))), t: 0 }; });
  R.init = 1; saveR();
}
// q: 1 again, 3 hard, 4 good, 5 easy. Classic SM-2 intervals (1 day, 6 days, then interval x ease) with a bonus for easy.
const sm2 = (rec, q, now = A.today()) => {
  const r = { e: 2.5, n: 0, i: 0, ...(rec || {}) };
  if (q < 3) { r.n = 0; r.i = 1; }
  else { r.i = r.n === 0 ? 1 : r.n === 1 ? 6 : Math.round(r.i * r.e); if (q === 5) r.i = Math.max(r.i + 1, Math.round(r.i * 1.3)); r.n++; }
  r.e = Math.max(1.3, Math.round((r.e + 0.1 - (5 - q) * (0.08 + (5 - q) * 0.02)) * 100) / 100);
  r.d = ymd(add(now, r.i)); r.t = Date.now();
  return r;
};
const ivl = n => n <= 1 ? '1 day' : n < 30 ? `${n} days` : n < 365 ? `${Math.round(n / 30)} mo` : `${(n / 365).toFixed(1)} yr`;
const dueList = () => { const t = T0(); return CARDS.filter(x => R.c[x.k.id] && R.c[x.k.id].d <= t).sort((a, b) => R.c[a.k.id].d.localeCompare(R.c[b.k.id].d)); };
const newLeft = () => Math.max(0, R.lim - (R.nd[T0()] || 0));
const newList = () => { // today's plan area first, then every area interleaved by weight
  const focus = todayItem()?.area, fresh = CARDS.filter(x => !R.c[x.k.id]);
  const byArea = D.map(d => fresh.filter(x => x.d === d)), out = [];
  if (focus) { const i = D.findIndex(d => d.id === focus); if (i >= 0) out.push(...byArea[i].splice(0)); }
  const credit = D.map(() => 0);
  while (byArea.some(a => a.length)) { D.forEach((d, i) => { credit[i] += d.w; }); let b = -1; byArea.forEach((a, i) => { if (a.length && (b < 0 || credit[i] > credit[b])) b = i; }); credit[b] -= 100; out.push(byArea[b].shift()); }
  return out;
};
const mature = () => Object.values(R.c).filter(r => r.i >= 21).length;

let FS = null; // flashcard session { q: [card], i, fl, seen, again }
const startCards = area => { const due = dueList().filter(x => !area || x.d.id === area), nw = area ? [] : newList().slice(0, newLeft()); FS = { q: [...A.sh(due), ...nw], i: 0, fl: false, reviewed: 0 }; };
// one rating path for Today's stack and the area Flashcards tab (app.js calls MBLEX_STUDY.rateCard)
const rateId = (id, q) => {
  const was = R.c[id], t = T0();
  if (!was) R.nd[t] = (R.nd[t] || 0) + 1;
  R.c[id] = sm2(was, q);
  Object.keys(R.nd).forEach(k => { if (k < ymd(add(A.today(), -30))) delete R.nd[k]; });
  saveR();
  if (q >= 4) S.kc[id] = 1; else if (q < 3) delete S.kc[id];
  A.save();
};
const rate = q => {
  const x = FS.q[FS.i]; rateId(x.k.id, q); FS.reviewed++; A.refresh();
  if (q < 3) FS.q.splice(Math.min(FS.i + 4, FS.q.length), 0, x); // see it again later in this session
  FS.i++; FS.fl = false;
};
const dueByArea = () => { const n = {}; dueList().forEach(x => { n[x.d.id] = (n[x.d.id] || 0) + 1; });
  const rows = D.filter(d => n[d.id]); if (rows.length < 2) return '';
  return `<p class="mut">Or clear one area's due cards only:</p><div class="row td-due">${rows.map(d => `<button class="btn sm" style="--c:${esc(d.c)}" data-s="cards" data-area="${esc(d.id)}">${esc(d.s)} <b>${esc(String(n[d.id]))}</b></button>`).join('')}</div>`; };
const cardsHTML = () => {
  if (!FS) { const due = dueList().length, nw = Math.min(newLeft(), CARDS.filter(x => !R.c[x.k.id]).length);
    return `<p class="q">${due || nw ? `${pl(due, 'card')} due and ${nw} new` : 'Nothing due right now'}</p><p class="mut">${due || nw ? 'Rate each card honestly: Again brings it back soon, Easy pushes it weeks out.' : `Come back tomorrow. ${pl(dueTomorrow(), 'card')} due then.`}</p>
    <div class="row">${due || nw ? '<button class="btn pri" style="--c:var(--hd)" data-s="cards">Start flashcards</button>' : ''}<label class="mut">New cards a day <select data-s="lim">${[5, 10, 15, 20, 30, 50].map(n => `<option${n === R.lim ? ' selected' : ''}>${n}</option>`).join('')}</select></label></div>${dueByArea()}`; }
  if (FS.i >= FS.q.length) return `<p class="q">Stack cleared: ${pl(FS.reviewed, 'review')} today.</p><p class="mut">${pl(dueTomorrow(), 'card')} due tomorrow. ${mature()} of ${CARDS.length} cards are now mature (next review 3 weeks or more away).</p><div class="row"><button class="btn" data-s="close">Done</button></div>`;
  const x = FS.q[FS.i], rec = R.c[x.k.id], isNew = !rec;
  const btn = (q, l) => `<button class="btn${q === 4 ? ' pri' : ''}" data-r="${q}" style="--c:${x.d.c}">${l}<small class="mut"> ${ivl(sm2(rec, q).i)}</small></button>`;
  return `<div style="--c:${x.d.c}"><p class="mut">Card ${FS.i + 1} of ${FS.q.length} · ${x.d.s}${isNew ? ' · new' : ''}</p>${x.k.dg ? A.fig(x.k.dg, x.k.hl ? 'hl' : 'show', x.k.hl) : ''}
  <button class="flip${FS.fl ? ' back' : ''}" data-s="flip" aria-live="polite">${FS.fl ? x.k.b : x.k.f}<small>${FS.fl ? 'How well did you know it?' : 'Tap to flip, or press Space'}</small></button>
  <div class="row">${FS.fl ? btn(1, 'Again') + btn(3, 'Hard') + btn(4, 'Good') + btn(5, 'Easy') : '<button class="btn pri" data-s="flip">Show answer</button>'}<span class="sp"></span><button class="btn" data-s="close">Stop for now</button></div></div>`;
};
const dueTomorrow = () => { const t = ymd(add(A.today(), 1)); return Object.values(R.c).filter(r => r.d <= t).length; };

// ---------- accuracy, weak areas, readiness ----------
const PRIOR = 0.6, PW = 3; // shrink small samples toward 60% so one lucky answer doesn't look like mastery
const areaStats = () => { const st = A.stats();
  return D.map(d => { let m = 0, ok = 0; d.q.forEach(q => { const r = st.q[q.id]; if (r) { m++; ok += r.ok ? 1 : 0; } });
    return { d, m, ok, total: d.q.length, raw: m ? ok / m : null, acc: (ok + PRIOR * PW) / (m + PW) }; }); };
const TARGET = 75, MIN_AREAS = 4, MIN_PER = 5;
const readiness = () => {
  const as = areaStats(), N = as.reduce((s, a) => s + a.m, 0), st = A.stats();
  const est = as.reduce((s, a) => s + a.d.w * a.acc, 0); // weights add up to 100, so this is a percentage
  const p = est / 100, half = N ? Math.min(25, 196 * Math.sqrt(p * (1 - p) / N)) : 25;
  const mocks = Object.entries(st.mocks).sort((a, b) => b[0] - a[0]).map(([t, m]) => ({ t: +t, pct: Math.round(m.s / m.n * 100), n: m.n }));
  // an estimate needs 30 answers spread over at least 4 areas, so one well-practised area can't stand in for the rest
  const areas = as.filter(a => a.m >= MIN_PER).length, ok = N >= 30 && areas >= MIN_AREAS;
  return { as, N, areas, ok, est: Math.round(est), lo: Math.max(0, Math.round(est - half)), hi: Math.min(100, Math.round(est + half)), mocks };
};
// self-ratings (1 very weak .. 5 strong): each rating is {v, t} so Drive sync keeps the latest one
let W = read(WK); W.r = W.r || {}; if (![10, 20, 30].includes(W.n)) W.n = 20;
const saveW = () => write(WK, W);
const rated = id => W.r[id]?.v || 0;
const RLAB = ['', 'Very weak', 'Weak', 'OK', 'Good', 'Strong'];
const SELF = [0, 0.45, 0.55, 0.65, 0.75, 0.85], SW = 6, MIN_SHOW = 10; // a rating counts like 6 answers at that accuracy
const focusAcc = a => { const r = rated(a.d.id); return r ? (a.ok + SELF[r] * SW) / (a.m + SW) : a.acc; };
// where your rating and your score disagree, once there are enough answers to say so
const mismatch = a => { const r = rated(a.d.id); if (!r || a.m < MIN_SHOW) return '';
  if (r >= 4 && a.raw < 0.65) return 'low'; if (r <= 2 && a.raw >= 0.8) return 'high'; return ''; };
const need = a => a.d.w * (1 - focusAcc(a) + 0.1) * (1 + 0.5 * (1 - Math.min(1, a.m / Math.max(1, a.total))));
const weakest = () => areaStats().sort((a, b) => need(b) - need(a));
// the areas weak-area practice draws from: rated 1 or 2, plus any your scores flag; none picked means every area
const pool = () => { const as = weakest().filter(a => a.d.q.length), p = as.filter(a => (rated(a.d.id) && rated(a.d.id) <= 2) || mismatch(a) === 'low');
  return { as: p.length ? p : as, picked: p.length > 0 }; };
// for the partial exam's "My weak areas": your picks, or the 3 weakest when nothing is picked
const focus = () => { const p = pool(); return (p.picked ? p.as : p.as.slice(0, 3)).map(a => a.d.id); };

// ---------- smart practice ----------
let SP = null;
const pickQs = (d, n) => { const st = A.stats().q, missed = [], unseen = [], seen = [];
  A.sh(d.q).forEach(q => (S.miss[q.id] ? missed : !st[q.id] ? unseen : seen).push(q));
  seen.sort((a, b) => (st[a.id].ok - st[b.id].ok) || (st[a.id].t - st[b.id].t)); // wrong last time first, then least recent
  return [...missed, ...unseen, ...seen].slice(0, n).map(q => A.mkQ(d, q)); };
const startSP = areaId => {
  let qs;
  if (areaId) { const d = D.find(x => x.id === areaId); qs = pickQs(d, 10); }
  else { const as = pool().as, w = as.map(need), tot = w.reduce((s, x) => s + x, 0), n = W.n;
    const raw = w.map(x => x / tot * n), alloc = raw.map(Math.floor); let left = n - alloc.reduce((s, x) => s + x, 0);
    raw.map((x, i) => [x - alloc[i], i]).sort((a, b) => b[0] - a[0]).slice(0, left).forEach(([, i]) => alloc[i]++);
    qs = A.sh(as.flatMap((a, i) => pickQs(a.d, alloc[i]))); }
  SP = { qs, i: 0, ans: -1, right: 0, area: areaId };
};
const spHTML = () => {
  if (!SP.qs.length) return '<p class="mut">No questions available yet.</p><div class="row"><button class="btn" data-s="spclose">Close</button></div>';
  if (SP.i >= SP.qs.length) { const p = Math.round(SP.right / SP.qs.length * 100);
    return `<p class="q">${SP.right} of ${SP.qs.length} right (${p}%).</p><p class="mut">Your weak-area ranking and readiness estimate have been updated.</p><div class="row"><button class="btn pri" data-s="sp" data-area="${SP.area || ''}">Another round</button><button class="btn" data-s="spclose">Done</button></div>`; }
  const q = SP.qs[SP.i], a = SP.ans;
  return `<div style="--c:${q.d.c}"><p class="mut">${SP.area ? `${q.d.s} practice` : 'Weak-area practice'} · question ${SP.i + 1} of ${SP.qs.length} · ${q.d.s} ${A.badge ? A.badge(q) : ''}</p>${q.dg ? A.fig(q.dg, q.hl && a < 0 ? 'hl' : 'show', q.hl) : ''}<p class="q">${q.text}</p><div class="opts">${A.optsHTML(q, a)}</div>
  ${a < 0 ? `<div class="row"><span class="sp"></span><button class="btn sm" data-s="spclose">Stop this round</button></div>` : `<div class="why"><strong>${q.o[a].ok ? 'Correct.' : 'Not quite.'}</strong> ${q.why}</div><div class="row">${A.star ? A.star(q.id) : ''}${A.flag ? A.flag(q, q.d.id) : ''}<span class="sp"></span><button class="btn pri" data-s="spnext">${SP.i + 1 < SP.qs.length ? 'Next question' : 'See score'}</button></div>`}</div>`;
};

// ---------- day-by-day plan ----------
let P = read(PK); P.days = Array.isArray(P.days) && P.days.length === 7 ? P.days : [0, 1, 1, 1, 1, 1, 1]; // Sun..Sat, Sunday off by default
P.at = P.at || '19:00'; P.min = P.min || 60; P.done = P.done || {}; if (P.rem === undefined) P.rem = 1;
// the start date is the person's choice: no default. v2 drops the start that earlier versions filled in with the day of the first visit
if (P.v !== 2) { delete P.start; P.v = 2; }
if (P.start && !/^\d{4}-\d{2}-\d{2}$/.test(P.start)) delete P.start;
const saveP = () => { write(PK, P); A.setPlanStart?.(P.start || null); };
saveP();
const ORDER = ['ap', 'kin', 'path', 'ben', 'asmt', 'eth', 'prac']; // same order as the phase plan: sciences first, the 48% block last
const examDate = () => S.exam || A.defaultExam;
const MILESTONES = [ // from data/study-plan.json; days before the exam
  [70, 'Apply to FSMTB now if you have not yet (check fsmtb.org for the current steps)'],
  [42, 'Book your Pearson VUE appointment once your Authorization to Test arrives'],
  [21, 'Recheck fsmtb.org for any change to the exam content outline'],
  [3, 'Check that both of your IDs match the name on your application'],
];
let GEN = null, GENKEY = '';
const gen = () => {
  const key = JSON.stringify([examDate(), P.start || '', P.days]); if (GEN && key === GENKEY) return GEN;
  if (!P.start) { GENKEY = key; GEN = []; return GEN; } // nothing to build until a start date is chosen
  const exam = A.pd(examDate()), first = A.pd(P.start), items = [];
  const study = []; for (let d = first; d < exam; d = add(d, 1)) if (P.days[d.getDay()]) study.push(d);
  const N = study.length;
  const areas = ORDER.map(id => D.find(d => d.id === id)).filter(Boolean);
  const rev = N < 14 ? N : Math.max(6, Math.min(24, Math.round(N * 0.18)));
  const base = N >= 14 ? 1 : 0, mid = N - rev - base;
  // days per area in proportion to exam weight (largest remainder)
  const tw = areas.reduce((s, d) => s + d.w, 0), raw = areas.map(d => d.w / tw * Math.max(mid, 0)), alloc = raw.map(Math.floor);
  raw.map((x, i) => [x - alloc[i], i]).sort((a, b) => b[0] - a[0]).slice(0, Math.max(mid, 0) - alloc.reduce((s, x) => s + x, 0)).forEach(([, i]) => alloc[i]++);
  let k = 0;
  if (base) items.push({ date: ymd(study[k++]), title: 'Baseline mock exam', tasks: ['Take the full mock exam cold (100 questions, 110 minutes) to see where you start', 'Note your two weakest areas from the report'] });
  areas.forEach((d, ai) => { for (let j = 0; j < alloc[ai]; j++) {
    const top = d.t.length ? d.t[j % d.t.length].title : null, last = j === alloc[ai] - 1, smart = (k - base) % 6 === 5;
    items.push({ date: ymd(study[k++]), area: d.id, topic: d.t.length ? d.t[j % d.t.length].id : null, title: d.s, tasks: [top ? `Read the study notes: ${top}` : `Read the ${d.s} study notes`, "Flashcards: clear today's due stack",
      last ? `Take the ${d.s} quiz until you score 80% or more` : smart ? 'Smart practice: 20 questions from your weakest areas' : `Quiz: 10 ${d.s} questions, then review your misses`] });
  } });
  for (let j = 0; k < N; j++) {
    const left = N - k, mock = left > 2 && j % 6 === 0;
    items.push({ date: ymd(study[k++]), title: left <= 2 ? 'Light review' : mock ? 'Mock exam' : 'Timed review',
      tasks: left <= 2 ? ['Flashcards only, nothing new', 'Early night'] : mock ? ['Full mock exam, timed, in one sitting', 'Read the answer review for every miss'] : ['Smart practice: 30 questions from your weakest areas', "Flashcards: clear today's due stack", 'Review misses'] });
  }
  MILESTONES.forEach(([n, text]) => { const t = ymd(add(exam, -n)); const it = items.find(x => x.date >= t); if (it && t >= P.start) it.tasks.push(text); });
  items.push({ date: ymd(exam), title: 'Exam day', exam: 1, tasks: ['Bring the IDs named on your application', 'Arrive early at the Pearson VUE centre'] });
  GENKEY = key; GEN = items; return items;
};
const todayItem = () => gen().find(x => x.date === T0());

const ics = () => {
  const L = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//MBLEx study guide//study plan//EN', 'CALSCALE:GREGORIAN', 'METHOD:PUBLISH', 'X-WR-CALNAME:MBLEx study plan'];
  const tx = s => unesc(s).replace(/\\/g, '\\\\').replace(/;/g, '\\;').replace(/,/g, '\\,').replace(/\n/g, '\\n');
  const stamp = new Date().toISOString().replace(/[-:]/g, '').replace(/\.\d+/, '');
  const [hh, mm] = P.at.split(':');
  gen().filter(x => x.date >= T0()).forEach(x => {
    const day = x.date.replace(/-/g, '');
    L.push('BEGIN:VEVENT', `UID:mblex-${day}@mblex-study-guide`, `DTSTAMP:${stamp}`);
    if (x.exam) L.push(`DTSTART;VALUE=DATE:${day}`, `DTEND;VALUE=DATE:${ymd(add(A.pd(x.date), 1)).replace(/-/g, '')}`, 'SUMMARY:MBLEx exam day');
    else L.push(`DTSTART:${day}T${hh}${mm}00`, `DURATION:PT${P.min}M`, `SUMMARY:${tx(`MBLEx: ${x.title}`)}`);
    L.push(`DESCRIPTION:${tx(x.tasks.map(t => '- ' + t).join('\n'))}`);
    if (P.rem && !x.exam) L.push('BEGIN:VALARM', 'ACTION:DISPLAY', `DESCRIPTION:${tx(`MBLEx: ${x.title}`)}`, 'TRIGGER:-PT10M', 'END:VALARM');
    L.push('END:VEVENT');
  });
  L.push('END:VCALENDAR');
  // fold lines longer than 75 characters (RFC 5545); the text here is plain ASCII apart from rare symbols
  return L.map(l => { let o = ''; while (l.length > 74) { o += l.slice(0, 74) + '\r\n '; l = l.slice(74); } return o + l; }).join('\r\n') + '\r\n';
};

const DAYN = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
// start and exam dates at the top of the Plan view; the start must come before the exam, and no
// more than two years before it (the plan is built one day at a time)
const MAXBACK = 730;
let dErr = '', dMsg = '', moreOpen = false, rOpen = false;
const startOk = (st, ex) => !!st && st < ex && st >= ymd(add(A.pd(ex), -MAXBACK));
const renderDates = () => {
  if (!datesBox) return;
  const ex = examDate(), set = !!S.exam, has = !!P.start, bad = has && P.start >= ex, n = gen().filter(x => !x.exam).length;
  const keep = document.activeElement?.closest?.('#plan-dates') ? document.activeElement.dataset.pd : null;
  datesBox.innerHTML = `<fieldset class="dp-set dp-dates"><legend>Your plan dates</legend>
    <div class="row"><label class="mut">Start date <input type="date" data-pd="start" value="${esc(P.start || '')}" max="${esc(ymd(add(A.pd(ex), -1)))}" min="${esc(ymd(add(A.pd(ex), -MAXBACK)))}" aria-describedby="pd-msg"></label>
    <label class="mut">Exam date <input type="date" data-pd="exam" value="${esc(S.exam || '')}" aria-describedby="pd-msg"></label>
    <button class="btn" data-pd="today"${P.start === T0() ? ' disabled' : ''}>Start today</button>
    <button class="btn" data-pd="reset"${!has && !S.exam ? ' disabled' : ''}>Reset dates</button></div>
    <p class="mut" id="pd-msg" role="status">${dMsg ? `<strong>${esc(dMsg)}</strong> ` : ''}${dErr ? `<strong class="pd-err">${esc(dErr)}</strong> ` : ''}${!has ? `<strong>Choose your start date</strong> to build your plan: the first day you'll study. Start today fills in today's date.${set ? '' : ' Then set your exam date.'}` : bad ? `<strong class="pd-err">Your start date is on or after your exam date, so there is nothing to plan. Pick an earlier start or a later exam.</strong>`
      : `${pl(n, 'study day')} from ${fmt(P.start, { weekday: 'short', month: 'short', day: 'numeric', year: 'numeric' })} to ${set ? 'your exam on' : 'a placeholder exam date of'} ${fmt(ex, { weekday: 'short', month: 'short', day: 'numeric', year: 'numeric' })}.${set ? '' : ' Set your real exam date once you book it.'} Changing either date rebuilds the plan. Days you ticked as done stay ticked.`}</p>
    <details class="pd-more"${moreOpen ? ' open' : ''}><summary>More</summary>
      <p class="mut">Reset dates clears your start and exam dates so you can choose them again. Your done ticks, study days and reminder settings stay.</p>
      ${rOpen ? `<div class="rs-confirm" role="group" aria-labelledby="pr-h"><p id="pr-h"><strong>Reset the whole plan?</strong> This clears your start and exam dates, every day ticked as done, your study days, reminder time, alert and session length. Your flashcards, quiz and mock exam history are not touched. This can't be undone.</p>
        <div class="row"><button class="btn bad" data-pd="pyes">Yes, reset plan</button><button class="btn" data-pd="pno">Cancel</button></div></div>`
      : `<div class="row"><button class="btn" data-pd="popen">Reset plan…</button></div>`}
    </details>
  </fieldset>`;
  if (keep) datesBox.querySelector(`[data-pd="${keep}"]`)?.focus({ preventScroll: true });
};
const setStart = v => {
  { const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(v || ''); v = m ? ymd(new Date(+m[1], +m[2] - 1, +m[3])) : ''; } // keep only a real date
  if (!startOk(v, examDate())) {
    dErr = !v ? 'Pick a start date.' : v >= examDate() ? `The start date has to be before your exam date (${fmt(examDate(), { month: 'short', day: 'numeric', year: 'numeric' })}).` : 'The start date can be at most two years before your exam.';
    renderDates(); return;
  }
  dErr = ''; P.start = v; saveP(); renderAll();
};
const setExamD = v => {
  { const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(v || ''); v = m ? ymd(new Date(+m[1], +m[2] - 1, +m[3])) : ''; }
  if (v && P.start && v <= P.start) { dErr = `The exam date has to be after your start date (${fmt(P.start, { month: 'short', day: 'numeric', year: 'numeric' })}).`; renderDates(); return; }
  dErr = ''; A.setExam(v); if (P.start && !startOk(P.start, examDate())) { delete P.start; saveP(); dErr = 'Your start date was more than two years before that exam date, so it was cleared. Choose a new one.'; } renderAll();
};
const renderAll = () => { renderDates(); renderPlan(); render(); };
// the day-by-day calendar is most of the page's elements: draw it only while Plan is open, and
// catch up when Plan opens (views.js sends mblex:view before anything scrolls to #dayplan)
let planStale = true;
const renderPlan = () => { if (!dayBox) return; if (dayBox.closest('[hidden]')) { planStale = true; return; } planStale = false; drawPlan(); };
document.addEventListener('mblex:view', e => { if (e.detail === 'plan' && planStale) renderPlan(); });
const drawPlan = () => {
  if (dayBox._url && !P.start) { URL.revokeObjectURL(dayBox._url); dayBox._url = null; }
  const items = gen(), t = T0(), upcoming = items.filter(x => x.date >= t), past = items.filter(x => x.date < t && !x.exam);
  const doneN = past.filter(x => P.done[x.date]).length + (P.done[t] ? 1 : 0);
  const weeks = []; upcoming.forEach(x => { const d = A.pd(x.date), mon = ymd(add(d, -((d.getDay() + 6) % 7))); let w = weeks[weeks.length - 1]; if (!w || w.mon !== mon) weeks.push(w = { mon, items: [] }); w.items.push(x); });
  const blob = P.start ? URL.createObjectURL(new Blob([ics()], { type: 'text/calendar' })) : '';
  if (blob) { if (dayBox._url) URL.revokeObjectURL(dayBox._url); dayBox._url = blob; }
  dayBox.innerHTML = `<h3 class="dp-h">Day by day</h3>
  <p class="mut">${!P.start ? 'Choose your start date above and your day-by-day plan appears here.' : upcoming.length ? `${pl(items.filter(x => !x.exam).length, 'study day')} from ${fmt(P.start, { month: 'short', day: 'numeric' })} to your exam on ${fmt(examDate(), { weekday: 'long', month: 'long', day: 'numeric', year: 'numeric' })}. ${doneN} ticked off so far.` : 'Your exam date has passed. Set a new one at the top of the page.'}</p>
  <fieldset class="dp-set"><legend>Plan settings</legend>
    <div class="row"><span class="mut">Study on</span>${[1, 2, 3, 4, 5, 6, 0].map(i => `<label class="chk"><input type="checkbox" data-p="day" value="${i}"${P.days[i] ? ' checked' : ''}> ${DAYN[i]}</label>`).join('')}</div>
    <div class="row"><label class="mut">Reminder time <input type="time" data-p="at" value="${esc(P.at)}"></label><label class="mut">Session length <select data-p="min">${[30, 45, 60, 90, 120].map(n => `<option value="${n}"${n === P.min ? ' selected' : ''}>${n} min</option>`).join('')}</select></label><label class="chk"><input type="checkbox" data-p="rem"${P.rem ? ' checked' : ''}> Alert 10 min before</label></div>
    ${blob ? `<div class="row"><a class="btn pri" href="${blob}" download="mblex-study-plan.ics">Download calendar (.ics)</a></div>
    <p class="mut">The file adds one event per study day at your reminder time, plus your exam day. Google Calendar: on a computer, open Settings, then Import &amp; export, and import the file into a calendar of its own (it may use that calendar's default notifications instead of the alert in the file). Apple Calendar and Outlook open the file directly. Re-download after changing the plan; events keep the same ids, so importing again updates them in most apps.</p>` : ''}
  </fieldset>
  ${weeks.map((w, i) => `<details class="dp-wk"${i === 0 ? ' open' : ''}><summary>Week of ${fmt(w.mon, { month: 'short', day: 'numeric' })} · ${w.items.map(x => x.exam ? 'Exam' : x.title).filter((v, j, a) => a.indexOf(v) === j).join(', ')}</summary><ol class="dp">${w.items.map(x => `<li class="${x.date === t ? 'now' : ''}${x.exam ? ' ex' : ''}"><span class="d">${fmt(x.date)}</span><div><strong>${x.title}</strong><ul>${x.tasks.map(s => `<li>${s}</li>`).join('')}</ul></div>${x.exam ? '' : `<label class="chk"><input type="checkbox" data-p="done" value="${x.date}"${P.done[x.date] ? ' checked' : ''}> Done</label>`}</li>`).join('')}</ol></details>`).join('')}`;
};

// ---------- Today ----------
// each task in Today's plan gets a button that starts it (matched on the task wording gen() writes)
const act = (it, task) => {
  const b = (attrs, l) => `<button class="btn sm" ${attrs}>${l}</button>`;
  if (/^Read the .*study notes/.test(task) && it.area) return b(`data-s="go" data-area="${it.area}" data-topic="${esc(it.topic || '')}"`, 'Open notes');
  if (/^Flashcards: clear/.test(task)) return b('data-s="cards"', 'Start');
  if (/^(Quiz: |Take the .* quiz)/.test(task) && it.area) return b(`data-s="go" data-area="${it.area}" data-tab="quiz"`, 'Open quiz');
  if (/^Smart practice/.test(task)) return b('data-s="sp"', 'Start');
  if (/mock exam/i.test(task)) return b('data-s="mock"', 'Go to mock exam');
  if (/^Review misses/.test(task)) return b('data-s="misses"', 'Start');
  return '';
};
// what's still missing before readiness shows a number
const notYet = r => r.N < 30 ? `Answer ${30 - r.N} more questions (or take a mock exam) for an estimate.`
  : `Your answers so far cover ${r.areas} of 7 areas. Answer at least ${MIN_PER} questions in ${MIN_AREAS - r.areas} more ${MIN_AREAS - r.areas === 1 ? 'area' : 'areas'} (or take a mock exam) for an estimate.`;
// readiness on Today: the estimate, and the per-area bars behind it in a fold that stays open across redraws
let byOpen = false;
const readyTile = () => { const r = readiness();
  const short = r.ok ? `<p class="big">${r.est}%<small> range ${r.lo} to ${r.hi}%</small></p><p class="mut">${r.lo >= TARGET ? 'On track: even the low end of the range clears the 75% target.' : r.est >= TARGET ? 'Close: your estimate clears the 75% target, but the range still dips under it.' : `Not there yet: aim for ${TARGET}% across the weighted areas.`}</p>`
    : `<p class="big na">No estimate yet</p><p class="mut">${notYet(r)}</p>`;
  return `<section class="td" aria-labelledby="td-ready" id="ready"><h3 id="td-ready">Readiness</h3>${short}
  <details class="td-more"${byOpen ? ' open' : ''}><summary>By area</summary>
    <ul class="td-bars">${r.as.map(a => `<li style="--c:${a.d.c}"><span>${a.d.s}</span><span class="track"><i style="width:${a.raw === null ? 0 : Math.round(a.raw * 100)}%"></i><b style="left:${TARGET}%"></b></span><em>${a.raw === null ? 'not yet' : `${Math.round(a.raw * 100)}% of ${a.m}`}</em></li>`).join('')}</ul>
    <p class="mut">Weighted by the official outline (A&amp;P 11% up to Assessment 17%), using your last answer to each question. The line marks 75%. FSMTB doesn't publish a passing percentage, and these are original practice items, so treat 75% as a safety margin, not a guarantee. Flashcards and quiz scores for each area are at the top of that area in <a href="#/study" class="lnk">Study</a>; mock exam history is on <a href="#/practice" class="lnk">Practice</a>.</p>
  </details></section>`; };
const tiles = () => {
  const it = todayItem();
  return `<div class="td-tiles">
  <section class="td" aria-labelledby="td-plan"><h3 id="td-plan">Today's plan</h3>${it ? `<p class="q">${it.title}</p><ul class="td-tasks">${it.tasks.map(s => `<li><span>${s}</span>${it.exam ? '' : act(it, s)}</li>`).join('')}</ul>${it.exam ? '' : `<label class="chk"><input type="checkbox" data-p="done" value="${it.date}"${P.done[it.date] ? ' checked' : ''}> Mark today done</label>`}` : `<p class="mut">${!P.start ? 'Choose your start date on the <a href="#/plan" class="lnk">Plan</a> view to build your day-by-day plan.' : gen().length && T0() < examDate() ? 'Rest day. Clear any due flashcards if you feel like it.' : 'Set your exam date to build a plan.'}</p>`}<p><a href="#/plan" class="lnk">See the whole plan</a></p></section>
  ${readyTile()}
  </div>${weakLine()}`;
};
// Today's one-line shortcut to weak-area practice on the Practice view
const weakLine = () => { const p = pool(), r = readiness(), top = p.as.slice(0, 3).map(a => `<strong style="color:color-mix(in srgb,${a.d.c} 70%,var(--ink))">${a.d.s}</strong>`).join(', ');
  return `<section class="td td-weak" aria-labelledby="td-weak"><h3 id="td-weak" class="vh">Weak-area practice</h3><p><span>${p.picked ? 'Your weak areas' : r.N ? 'Weakest right now' : 'Most heavily weighted'}: ${top}${p.as.length > 3 ? ` and ${p.as.length - 3} more` : ''}</span>
    <span class="td-weak-go"><button class="btn pri sm" style="--c:var(--hd)" data-s="sp">Start ${W.n} questions</button><a href="#weak" class="lnk">${Object.keys(W.r).some(rated) ? 'Change ratings' : 'Rate your areas'}</a></span></p></section>`; };
const renderReady = () => { const el = box.querySelector('#ready'); if (el) el.outerHTML = readyTile(); };
box.addEventListener('toggle', e => { if (e.target.matches?.('.td-more')) byOpen = e.target.open; }, true);
const render = () => {
  box.innerHTML = `${tiles()}<section class="td td-work" aria-labelledby="td-work"><h3 id="td-work">Flashcards due today</h3>${cardsHTML()}</section>`;
  A.markHL(box);
};
// ---------- weak-area practice (Practice view) ----------
const pickHTML = () => { const p = pool(), n = Math.min(W.n, p.as.reduce((s, a) => s + a.d.q.length, 0));
  return p.picked ? `Next round: ${n} questions from ${p.as.map(a => a.d.s).join(', ')}${p.as.length > 1 ? `, most from ${p.as[0].d.s}` : ''}.`
    : `Nothing rated 1 or 2 yet, so a round draws from every area, most from ${p.as.slice(0, 2).map(a => a.d.s).join(' and ')} (${readiness().N ? 'your weakest scores' : 'the most heavily weighted'}).`; };
const weakHTML = () => {
  if (SP) return `<div class="test wk" style="--c:var(--hd)"><h3 id="wk-h">Weak-area practice</h3>${spHTML()}</div>`;
  const as = areaStats();
  return `<div class="test wk"><h3 id="wk-h">Weak-area practice</h3>
  <p class="mut">Rate how confident you feel in each area. A round draws from the areas you rate 1 or 2, weighted toward the weakest and by exam weight: missed questions first, then ones you haven't seen. Your rating counts until you've answered some questions, then your scores take over. Once an area has ${MIN_SHOW} answers, your score shows beside it.</p>
  <fieldset class="wk-set"><legend>How confident are you? <span class="mut">1 very weak, 5 strong</span></legend><ul class="wk-list">${as.map(a => { const r = rated(a.d.id), mm = mismatch(a), sc = a.m >= MIN_SHOW ? `${Math.round(a.raw * 100)}% of ${a.m}` : a.m ? `${a.m} answered` : 'no answers yet';
    return `<li style="--c:${a.d.c}"${r && r <= 2 ? ' class="on"' : ''}><span class="nm" id="wk-${a.d.id}">${a.d.s} <span class="mut">${a.d.w}%</span></span>
    <span class="wk-r" role="radiogroup" aria-labelledby="wk-${a.d.id}">${[1, 2, 3, 4, 5].map(v => `<label title="${RLAB[v]}"><input type="radio" name="wk-${a.d.id}" data-wk="${a.d.id}" value="${v}"${r === v ? ' checked' : ''} aria-label="${v}, ${RLAB[v]}"><span aria-hidden="true">${v}</span></label>`).join('')}</span>
    <em class="wk-sc">${r ? `<span class="wk-lab">${RLAB[r]}</span> · ` : ''}${sc}</em>
    ${mm === 'low' ? `<p class="wk-flag">You rated ${a.d.s} ${RLAB[r].toLowerCase()}, but you're at ${Math.round(a.raw * 100)}%. It's included in your rounds until your score comes up.</p>` : mm === 'high' ? `<p class="wk-flag ok">You rated ${a.d.s} ${RLAB[r].toLowerCase()}, but you're at ${Math.round(a.raw * 100)}%. You may be stronger here than you think.</p>` : ''}</li>`; }).join('')}</ul></fieldset>
  <p class="wk-sum" aria-live="polite">${pickHTML()}</p>
  <div class="row"><button class="btn pri" style="--c:var(--hd)" data-s="sp">Practice my weak areas</button><label class="mut">Questions <select data-wk="n">${[10, 20, 30].map(n => `<option${n === W.n ? ' selected' : ''}>${n}</option>`).join('')}</select></label>${Object.keys(W.r).some(rated) ? '<button class="btn" data-s="wkclear">Clear ratings</button>' : ''}</div></div>`;
};
const renderWeak = () => { if (!weakBox) return; weakBox.innerHTML = weakHTML(); if (SP) A.markHL(weakBox); };
const practiceBusy = () => document.getElementById('practice-band')?.classList.contains('running');
// start a round (or just open the panel) on the Practice view; a running timed test is shown instead
const goWeak = start => {
  if (!weakBox) return;
  if (practiceBusy()) { A.practice(); return; }
  if (start) startSP(null);
  renderWeak(); window.MBLEX_VIEWS?.reveal(weakBox);
  weakBox.scrollIntoView({ block: 'start', behavior: A.calm && A.calm() ? 'auto' : 'smooth' });
  weakBox.querySelector(start ? '.opt' : '[data-wk]')?.focus({ preventScroll: true });
};
const refocus = sel => box.querySelector(sel)?.focus({ preventScroll: true });
box.addEventListener('click', e => {
  const b = e.target.closest('button, a'); if (!b || b.closest('figure')) return;
  const s = b.dataset.s, r = b.dataset.r;
  if (r) { rate(+r); render(); refocus('[data-s=flip]'); return; }
  if (s === 'cards') { SP = null; startCards(b.dataset.area || null); render(); box.querySelector('.td-work').scrollIntoView({ block: 'nearest' }); refocus('[data-s=flip]'); return; }
  if (s === 'go') { A.go({ area: b.dataset.area, tab: b.dataset.tab, topic: b.dataset.topic || undefined }); return; }
  if (s === 'mock') { A.practice(); return; }
  if (s === 'misses') { if (!A.misses()) A.practice(); return; } // a timed test is running: show it rather than do nothing
  if (s === 'flip') { FS.fl = !FS.fl; render(); refocus(FS.fl ? '[data-r="4"]' : '[data-s=flip]'); return; }
  if (s === 'close') { FS = null; render(); return; }
  if (s === 'sp') { goWeak(true); return; }
});
weakBox?.addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b || b.closest('figure')) return;
  const s = b.dataset.s, f = sel => weakBox.querySelector(sel)?.focus({ preventScroll: true });
  if (s === 'sp') { startSP(b.dataset.area || null); renderWeak(); weakBox.scrollIntoView({ block: 'nearest' }); f('.opt'); return; }
  if (s === 'spclose') { SP = null; renderWeak(); render(); f('[data-s=sp]'); return; }
  if (s === 'spnext') { SP.i++; SP.ans = -1; renderWeak(); f('.opt, [data-s=sp]'); return; }
  if (s === 'wkclear') { Object.keys(W.r).forEach(id => { W.r[id] = { v: 0, t: Date.now() }; }); saveW(); renderWeak(); render(); f('[data-s=sp]'); return; }
  if (b.dataset.o !== undefined && SP && SP.ans < 0) { SP.ans = +b.dataset.o; const q = SP.qs[SP.i], ok = q.o[SP.ans].ok; if (ok) SP.right++; A.record(q, ok); renderWeak(); f('[data-s=spnext]'); }
});
weakBox?.addEventListener('change', e => { const t = e.target, k = t.dataset.wk; if (!k) return;
  if (k === 'n') W.n = +t.value; else W.r[k] = { v: +t.value, t: Date.now() };
  saveW(); renderWeak(); render(); weakBox.querySelector(k === 'n' ? '[data-wk=n]' : `[data-wk="${k}"]:checked`)?.focus({ preventScroll: true }); });
box.addEventListener('change', e => { if (e.target.dataset.s === 'lim') { R.lim = +e.target.value; saveR(); render(); } });
box.addEventListener('keydown', e => {
  if (!FS || FS.i >= FS.q.length || e.altKey || e.ctrlKey || e.metaKey || e.target.closest('select, input')) return;
  if (e.key === ' ' && e.target.dataset?.s !== 'flip') { e.preventDefault(); FS.fl = !FS.fl; render(); refocus(FS.fl ? '[data-r="4"]' : '[data-s=flip]'); }
  else if (FS.fl && '1234'.includes(e.key) && e.key) { rate([1, 3, 4, 5][+e.key - 1]); render(); refocus('[data-s=flip]'); }
});
const onPlan = e => { const el = e.target, p = el.dataset.p; if (!p) return;
  if (p === 'done') { if (el.checked) P.done[el.value] = 1; else delete P.done[el.value]; }
  if (p === 'day') { P.days[+el.value] = el.checked ? 1 : 0; if (!P.days.some(Boolean)) P.days[+el.value] = 1; }
  if (p === 'at' && el.value) P.at = el.value;
  if (p === 'min') P.min = +el.value;
  if (p === 'rem') P.rem = el.checked ? 1 : 0;
  saveP(); renderDates(); renderPlan(); render(); };
document.addEventListener('change', e => { if (e.target.closest?.('#dayplan, #today') && e.target.dataset.p) onPlan(e); });
datesBox?.addEventListener('change', e => { const k = e.target.dataset?.pd; if (k === 'start') setStart(e.target.value); else if (k === 'exam') setExamD(e.target.value); });
datesBox?.addEventListener('toggle', e => { if (e.target.classList?.contains('pd-more')) { moreOpen = e.target.open; if (!moreOpen) rOpen = false; } }, true);
datesBox?.addEventListener('click', e => { const k = e.target.closest?.('[data-pd]')?.dataset.pd; if (!k) return;
  const fo = sel => datesBox.querySelector(sel)?.focus({ preventScroll: true });
  if (k !== 'popen' && k !== 'pno') dMsg = '';
  if (k === 'today') { setStart(T0()); fo('[data-pd=start]'); }
  // keeps done ticks, study days and reminder settings
  if (k === 'reset') { dErr = ''; delete P.start; saveP(); A.setExam(''); dMsg = 'Dates cleared.'; renderAll(); fo('[data-pd=start]'); }
  if (k === 'popen') { rOpen = true; renderDates(); fo('[data-pd=pno]'); }
  if (k === 'pno') { rOpen = false; renderDates(); fo('[data-pd=popen]'); }
  // the whole plan back to first-visit defaults; flashcards (mblex-srs-v1) and answers (mblex-stats-v1) are separate keys and stay
  if (k === 'pyes') { dErr = ''; rOpen = false; moreOpen = false;
    P = { v: 2, days: [0, 1, 1, 1, 1, 1, 1], at: '19:00', min: 60, rem: 1, done: {} }; saveP(); A.setExam('');
    dMsg = 'Plan reset: dates, ticks, study days and reminders are back to their defaults.'; renderAll(); fo('[data-pd=start]'); }
});
document.getElementById('exam')?.addEventListener('change', () => { dErr = ''; renderAll(); });
['mblex:answer', 'mblex:progress'].forEach(ev => document.addEventListener(ev, () => { render(); if (!SP) renderWeak(); }));

render(); renderDates(); renderPlan(); renderWeak();
window.MBLEX_STUDY = { sm2, gen, ics, setStart, planStart: () => P.start || '', readiness, weakest, focus, weak: goWeak,
  // self-rating for the progress strip in Study: {v: 0 (not rated) to 5, label, flag where scores disagree}
  rating: id => { const a = areaStats().find(x => x.d.id === id); if (!a) return null; const v = [1, 2, 3, 4, 5].find(n => n === Number(rated(id))) || 0, mm = mismatch(a); // a plain 0 to 5, whatever was stored
    return { v, label: RLAB[v] || '', flag: mm === 'low' ? `your score is ${Math.round(a.raw * 100)}%` : mm === 'high' ? `your score is ${Math.round(a.raw * 100)}%, maybe stronger than you think` : '' }; },
  rateCard: (id, q) => { rateId(id, q); A.prog(); if (!FS) render(); else renderReady(); },
  preview: (id, q) => ivl(sm2(R.c[id], q).i),
  isDue: id => !!R.c[id] && R.c[id].d <= T0(),
  // earliest future due date among these card ids: {date: 'YYYY-MM-DD', days} or null when none is scheduled ahead
  nextDue: ids => { const t = T0(), f = ids.map(i => R.c[i] && R.c[i].d).filter(d => d && d > t).sort()[0]; if (!f) return null; const [y, m, d] = f.split('-').map(Number); return { date: f, days: Math.round((new Date(y, m - 1, d) - new Date(...t.split('-').map((v, i) => i === 1 ? v - 1 : +v))) / 864e5) }; } };
document.dispatchEvent(new Event('mblex:srs')); // app.js redraws the area list with due counts
};
if (window.MBLEX_APP) start(); else document.addEventListener('mblex:ready', start, { once: true });
})();
