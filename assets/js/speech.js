/*
 * Read flashcards aloud with the browser's own speech engine (Web Speech API), for
 * commute and gym study. Nothing is sent anywhere by this page; the voices are the
 * device's own (on some systems the browser may use an online voice).
 *
 * "Read card" reads the side that is showing. "Listen" plays the deck hands-free:
 * front, a pause to answer in your head, back, then the next card, to the end of the deck.
 * Any other tap in the study panel stops it. Speed and pause are saved in this browser.
 */
(() => {
if (!('speechSynthesis' in window) || typeof SpeechSynthesisUtterance === 'undefined') return; // no speech engine: no buttons
const synth = window.speechSynthesis;
const PK = 'mblex-speech-v1';
let P = {}; try { P = JSON.parse(localStorage.getItem(PK)) || {}; } catch (e) { P = {}; }
P.rate = P.rate || 1; P.think = P.think || 4;
const saveP = () => { try { localStorage.setItem(PK, JSON.stringify(P)); } catch (e) { window.MBLEX_SAVEFAIL?.(e); } };

let A = null, token = 0, voice = null, held = null; // A: hands-free run { timer, msg }; held keeps the playing utterance referenced (Chrome drops onend if it is garbage-collected)
const pickVoice = () => { const v = synth.getVoices(); voice = v.find(x => /^en[-_]US/i.test(x.lang) && x.localService) || v.find(x => /^en[-_]US/i.test(x.lang)) || v.find(x => /^en/i.test(x.lang)) || null; };
pickVoice(); synth.addEventListener?.('voiceschanged', pickVoice);

// Speak, then call done once it finishes. Starting anything new bumps the token, so a cancelled utterance's end is ignored.
const say = (text, done) => {
  const my = ++token; synth.cancel();
  const u = new SpeechSynthesisUtterance(text.replace(/\s*\/\s*/g, ' or ')); // "flexion/extension" reads better as "or"
  u.rate = P.rate; u.lang = voice?.lang || 'en-US'; if (voice) u.voice = voice;
  // Some engines never fire 'end' (or drop an utterance nothing references), so keep a reference and a generous watchdog.
  let fired = false; const fin = () => { if (fired) return; fired = true; clearTimeout(dog); if (my === token && done) done(); };
  const dog = setTimeout(fin, 4000 + text.length * 120 / P.rate);
  u.onend = u.onerror = fin; held = u;
  synth.speak(u);
  if (synth.paused) synth.resume(); // Chrome can come back from a background tab paused
};
const stop = msg => { token++; synth.cancel(); if (A) { clearTimeout(A.timer); A = null; } if (msg !== undefined) last = msg; draw(); };
let last = '';

const app = () => window.MBLEX_APP;
const step = phase => {
  if (!A) return;
  const c = app()?.card(); if (!c) return stop('');
  if (phase === 'front') { app().flip(false); A.msg = `Card ${c.n} of ${c.of}: question`; draw(); say(c.front, () => { if (A) A.timer = setTimeout(() => step('back'), P.think * 1000); }); }
  else { app().flip(true); A.msg = `Card ${c.n} of ${c.of}: answer`; draw(); say(c.back, () => { if (!A) return; A.timer = setTimeout(() => { if (!A) return; if (app().next()) step('front'); else stop(`Finished all ${c.of} cards.`); }, 1500); }); }
};

const opt = (v, cur, txt) => `<option value="${v}"${+cur === v ? ' selected' : ''}>${txt}</option>`;
const draw = () => {
  const box = document.getElementById('au'); if (!box) return;
  box.innerHTML = `<div class="au" role="group" aria-label="Read aloud">
    <button class="btn" data-au="read">Read card</button>
    <button class="btn${A ? ' pri' : ''}" data-au="listen" aria-pressed="${!!A}">${A ? 'Stop listening' : 'Listen to the deck'}</button>
    <label>Speed <select data-au="rate">${[[0.8, 'Slow'], [1, 'Normal'], [1.25, 'Fast'], [1.5, 'Faster']].map(([v, t]) => opt(v, P.rate, t)).join('')}</select></label>
    <label>Pause <select data-au="think">${[2, 4, 6, 10].map(v => opt(v, P.think, `${v} s`)).join('')}</select></label>
    <span class="mut au-msg" aria-live="polite">${A ? A.msg : last}</span></div>`;
};

document.addEventListener('click', e => {
  const b = e.target.closest('#au [data-au]');
  if (b?.tagName === 'BUTTON') {
    if (b.dataset.au === 'listen') { if (A) return stop(''); last = ''; A = { msg: '' }; synth.cancel(); step(app()?.card()?.flipped ? 'back' : 'front'); return; }
    if (b.dataset.au === 'read') { stop(''); const c = app()?.card(); if (c) say(c.flipped ? c.back : c.front); return; }
  }
  // any other tap in the study panel (flip, Got it, another tab or area) ends a hands-free run
  if (A && e.target.closest('#panel button, #nav button') && !e.target.closest('#au, [data-star]')) stop('');
}, true);
document.addEventListener('change', e => { const s = e.target.closest('#au select[data-au]'); if (!s) return; P[s.dataset.au] = +s.value; saveP(); });
document.addEventListener('keydown', e => { if (A && (e.key === 'ArrowLeft' || e.key === 'ArrowRight') && !e.target.closest?.('#au')) stop(''); }, true);
addEventListener('pagehide', () => stop());

const hook = () => { if (app()) app().onRender(() => { if (!app().card() && A) stop(''); draw(); }); };
if (window.MBLEX_APP) hook(); else document.addEventListener('mblex:ready', hook, { once: true });
})();
