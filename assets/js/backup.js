/*
 * Keeping progress safe. Progress lives only in this browser (localStorage), which can lose it:
 * Safari deletes a site's saved data after 7 days without a visit unless the guide is added to the
 * Home Screen, and a full or private-mode browser can refuse to save at all. This file:
 * - asks the browser to keep the data (navigator.storage.persist(); Safari and Chrome decide for
 *   themselves and never prompt; skipped in Firefox, which would show a permission prompt on load);
 * - adds "Back up or restore" to the Sync and reset page (#backup): download every progress key as
 *   one JSON file, or load such a file back (it replaces this browser's progress, then reloads);
 * - on an iPhone or iPad in Safari (not the Home Screen app) with Drive sync off, shows a note on
 *   Today until it is dismissed;
 * - shows a bar when a save fails. Other scripts call window.MBLEX_SAVEFAIL(error) in their catch.
 * Loads before the other scripts so MBLEX_SAVEFAIL exists when they run.
 */
(() => {
// every progress key (the same set Drive sync carries, assets/js/sync.js KEYS); device settings stay out
const KEYS = { guide: 'mblex-guide-v1', atlas: 'mblex-atlas-v1', bodymap: 'mblex-bodymap-v1', stars: 'mblex-stars-v1', srs: 'mblex-srs-v1', stats: 'mblex-stats-v1', plan: 'mblex-plan-v1', weak: 'mblex-weak-v1' };
const APP = 'mblex-study-guide', NUDGE = 'mblex-nudge-v1';
const get = k => { try { return localStorage.getItem(k); } catch (e) { return null; } };
const read = k => { try { return JSON.parse(get(k)) || {}; } catch (e) { return {}; } };
const isObj = v => v && typeof v === 'object' && !Array.isArray(v);
const syncOn = () => !!read('mblex-sync-v1').on;

// ---------- a save failed: say so once per visit, with what to do ----------
let warned = false;
window.MBLEX_SAVEFAIL = err => {
  if (warned) return; warned = true;
  console.warn('progress not saved', err);
  const bar = document.createElement('div');
  bar.className = 'savefail'; bar.setAttribute('role', 'alert');
  bar.innerHTML = '<p><strong>Your progress isn\'t being saved.</strong> This browser refused to store it (storage may be full, or this is a private window). Download a backup from <a href="#/settings">Sync and reset</a>, or open the guide in a normal window.</p><button class="btn" type="button">Dismiss</button>';
  bar.querySelector('button').addEventListener('click', () => bar.remove());
  bar.querySelector('a').addEventListener('click', () => bar.remove());
  document.body.prepend(bar);
};

// ---------- ask the browser to keep the data ----------
const st = navigator.storage;
let kept = null; // true / false once known; null where the browser can't say
const ask = async () => {
  if (!st?.persist || /firefox/i.test(navigator.userAgent)) { kept = st?.persisted ? await st.persisted().catch(() => null) : null; return; }
  try { kept = (await st.persisted()) || (await st.persist()); } catch (e) { kept = null; }
};

// ---------- back up and restore (Sync and reset page) ----------
const box = document.getElementById('backup');
let msg = '';
const render = () => {
  if (!box) return;
  box.innerHTML = `<div class="sync backup"><p><strong>Back up or restore</strong></p>
    <p class="mut">Your progress is saved in this browser only${syncOn() ? ' (and in Google Drive, since sync is on)' : ''}. Download a backup file now and then, and keep it somewhere safe. Loading a backup replaces the progress in this browser.</p>
    <div class="row"><button class="btn pri" type="button" data-b="out">Download backup</button><label class="btn bk-in">Load a backup…<input type="file" accept="application/json,.json" data-b="in"></label></div>
    ${kept === true ? '<p class="mut">This browser has agreed to keep your saved progress.</p>' : kept === false ? '<p class="mut">This browser may clear saved progress when it runs short of space or after a long break. A backup file or Drive sync protects it.</p>' : ''}
    <p class="mut sync-msg" role="status" aria-live="polite">${msg}</p></div>`;
};
const download = () => {
  const data = Object.fromEntries(Object.entries(KEYS).map(([n, k]) => [n, read(k)]));
  const file = JSON.stringify({ app: APP, v: 1, saved: new Date().toISOString(), data }, null, 1);
  const url = URL.createObjectURL(new Blob([file], { type: 'application/json' }));
  const a = document.createElement('a'); a.href = url; a.download = `mblex-progress-${new Date().toISOString().slice(0, 10)}.json`;
  document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(url), 10e3);
  msg = 'Backup downloaded.'; render(); box.querySelector('[data-b=out]')?.focus();
};
const restore = async file => {
  let f;
  try { f = JSON.parse(await file.text()); } catch (e) { f = null; }
  if (!isObj(f) || f.app !== APP || !isObj(f.data) || !Object.keys(f.data).some(n => KEYS[n])) {
    msg = "That file isn't a study guide backup, so nothing changed."; render(); box.querySelector('[data-b=in]')?.focus(); return;
  }
  const when = f.saved && !isNaN(Date.parse(f.saved)) ? new Date(f.saved).toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' }) : 'an unknown date';
  if (!confirm(`Replace the progress in this browser with the backup from ${when}? This can't be undone.`)) { msg = 'Nothing changed.'; render(); return; }
  try {
    Object.entries(KEYS).forEach(([n, k]) => { if (isObj(f.data[n])) localStorage.setItem(k, JSON.stringify(f.data[n])); });
  } catch (e) { msg = "This browser refused to save the backup (storage may be full or this is a private window). Nothing was restored."; render(); return; }
  try { sessionStorage.setItem('mblex-backup-msg', when); } catch (e) {}
  location.hash = '#/settings'; location.reload(); // every module reloads its state from the restored storage
};
box?.addEventListener('click', e => { if (e.target.closest('[data-b=out]')) download(); });
box?.addEventListener('change', e => { const i = e.target.closest('[data-b=in]'); if (i?.files?.[0]) { restore(i.files[0]); i.value = ''; } });
try { const w = sessionStorage.getItem('mblex-backup-msg'); if (w) { sessionStorage.removeItem('mblex-backup-msg'); msg = `Progress restored from the backup of ${w}.`; } } catch (e) {}

// ---------- iPhone and iPad Safari: say how to keep progress, once, on Today ----------
const ios = /iP(hone|ad|od)/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
const homeScreen = navigator.standalone === true || matchMedia('(display-mode: standalone)').matches;
const nudge = () => {
  const today = document.getElementById('today'); if (!today || !ios || homeScreen || syncOn() || get(NUDGE)) return;
  const n = document.createElement('div');
  n.className = 'nudge'; n.setAttribute('role', 'note');
  n.innerHTML = '<p><strong>Keep your progress safe on this device.</strong> Safari clears a site\'s saved data after 7 days without a visit. Add the guide to your Home Screen (Share, then Add to Home Screen), turn on Drive sync, or download a backup in <a href="#/settings">Sync and reset</a>.</p><button class="btn" type="button">Got it</button>';
  n.querySelector('button').addEventListener('click', () => { try { localStorage.setItem(NUDGE, '1'); } catch (e) {} n.remove(); });
  today.before(n);
};

const start = () => { render(); nudge(); ask().then(render); };
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start, { once: true }); else start();
})();
