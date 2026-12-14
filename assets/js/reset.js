/*
 * Reset progress: puts every started activity back to zero (Sync and reset page, #/settings, #reset).
 *
 * Clears: flashcard schedules and "known" marks, question history and misses, quiz and
 * mock exam scores, matching and find-it bests, atlas and body map progress, and the
 * study plan's ticked days (the plan restarts from today).
 * Keeps: the exam date, study days, reminder time, session length, new cards a day,
 * your weak-area confidence ratings,
 * device settings (motion, read-aloud) and, unless the box is ticked, starred items.
 *
 * Two steps (Reset progress, then Yes, reset) and no undo. With Google Drive sync on,
 * MBLEX_SYNC.afterReset() makes the next sync replace the Drive copy instead of merging
 * with it, so a reset isn't undone by progress pulled back from Drive.
 */
(() => {
const box = document.getElementById('reset');
if (!box) return;
const K = { guide: 'mblex-guide-v1', srs: 'mblex-srs-v1', stats: 'mblex-stats-v1', plan: 'mblex-plan-v1', atlas: 'mblex-atlas-v1', bodymap: 'mblex-bodymap-v1', stars: 'mblex-stars-v1' };
const read = k => { try { return JSON.parse(localStorage.getItem(K[k])) || {}; } catch (e) { return {}; } };
const write = (k, v) => { try { localStorage.setItem(K[k], JSON.stringify(v)); } catch (e) {} };
const n = o => Object.keys(o || {}).length;
const pl = (c, w) => `${c} ${w}${c === 1 ? '' : 's'}`;
const ymd = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;

// what would be cleared, in the person's words; empty when nothing has been started
const summary = () => {
  const g = read('guide'), r = read('srs'), s = read('stats'), p = read('plan'), a = read('atlas'), b = read('bodymap');
  const out = [];
  if (n(r.c)) out.push(pl(n(r.c), 'flashcard schedule'));
  if (n(s.q)) out.push(pl(n(s.q), 'answered question'));
  if (n(s.mocks)) out.push(pl(n(s.mocks), 'mock exam result'));
  if (n(g.best) || n(g.mt) || n(g.tap)) out.push('quiz, matching and find-it best scores');
  if (n(a.known) || n(a.best) || n(a.miss)) out.push('anatomy atlas progress');
  if (n(b.seen)) out.push(`${n(b.seen)} body ${n(b.seen) === 1 ? 'region' : 'regions'} visited`);
  if (n(p.done)) out.push(pl(n(p.done), 'ticked study day'));
  return out;
};

let open = false, msg = '';
const render = () => {
  const items = summary(), stars = n(read('stars'));
  box.innerHTML = `<div class="sync reset"><p><strong>Start over</strong></p>
    <p class="mut">Sets every flashcard, quiz, mock exam, atlas and plan tick back to zero. Your exam date, study days and settings stay.</p>
    ${open ? `<div class="rs-confirm" role="group" aria-labelledby="rs-h">
      <p id="rs-h"><strong>Reset all progress?</strong> This can't be undone.</p>
      ${items.length ? `<ul>${items.map(t => `<li>${t}</li>`).join('')}</ul>` : '<p class="mut">Nothing has been started yet, so there is nothing to clear.</p>'}
      ${stars ? `<label class="chk"><input type="checkbox" id="rs-stars"> Also remove my ${pl(stars, 'starred item')}</label>` : ''}
      ${window.MBLEX_SYNC && JSON.parse(localStorage.getItem('mblex-sync-v1') || '{}').on ? '<p class="mut">Google Drive sync is on: the reset also replaces the copy in Drive, so your other devices reset at their next sync.</p>' : ''}
      <div class="row"><button class="btn bad" data-r="yes">Yes, reset everything</button><button class="btn" data-r="no">Cancel</button></div></div>`
    : `<div class="row"><button class="btn" data-r="open">Reset progress…</button></div>`}
    <p class="mut sync-msg" role="status" aria-live="polite">${msg}</p></div>`;
};

const reset = async alsoStars => {
  const g = read('guide'), r = read('srs'), p = read('plan');
  write('guide', g.exam ? { exam: g.exam } : {});
  write('srs', { lim: r.lim || 15, init: 1 }); // init: skip the one-time "Got it" import, there is nothing to import now
  write('plan', { days: p.days, at: p.at, min: p.min, rem: p.rem, start: ymd(new Date()), done: {} });
  ['stats', 'atlas', 'bodymap'].forEach(k => { try { localStorage.removeItem(K[k]); } catch (e) {} });
  if (alsoStars) try { localStorage.removeItem(K.stars); } catch (e) {}
  let how = 'off';
  try { how = window.MBLEX_SYNC?.afterReset ? await Promise.race([window.MBLEX_SYNC.afterReset(), new Promise(ok => setTimeout(() => ok('pending'), 8000))]) : 'off'; } catch (e) { how = 'pending'; }
  try { sessionStorage.setItem('mblex-reset-msg', how); } catch (e) {}
  location.hash = '#/settings';
  location.reload(); // every module reloads its state from the cleared storage
};

box.addEventListener('click', e => {
  const b = e.target.closest('[data-r]'); if (!b) return;
  const a = b.dataset.r;
  if (a === 'open') { open = true; msg = ''; render(); box.querySelector('[data-r=no]')?.focus(); return; }
  if (a === 'no') { open = false; render(); box.querySelector('[data-r=open]')?.focus(); return; }
  if (a === 'yes') { b.disabled = true; b.textContent = 'Resetting…'; reset(!!box.querySelector('#rs-stars')?.checked); }
});

// after the reload: say what happened
try {
  const how = sessionStorage.getItem('mblex-reset-msg');
  if (how) {
    sessionStorage.removeItem('mblex-reset-msg');
    msg = how === 'pushed' ? 'Progress reset to zero here and in Google Drive.'
      : how === 'pending' ? 'Progress reset to zero on this device. Press Sync now above to reset the Drive copy too.'
      : 'Progress reset to zero.';
  }
} catch (e) {}
render();
})();
