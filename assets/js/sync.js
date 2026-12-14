/*
 * Optional Google Drive sync of study progress (docs/drive-sync.md).
 *
 * Progress stays in localStorage, as before. When the person connects Google
 * Drive, this module copies the progress keys into one JSON file,
 * mblex-progress.json, in a Drive folder they choose once with the Google
 * Picker (their MBLEX folder). It uses the narrow drive.file scope, so the app
 * can only see files it created or that the person picked, never the rest of
 * their Drive. Everything runs in the browser: Google Identity Services for the
 * access token, the Drive REST API for the file, no server.
 *
 * Merging is three-way against the copy from the last sync on this device, so
 * changes made on either side since then both survive, and deletions (a missed
 * question answered correctly, a card moved back to "still learning") carry
 * over. When both sides changed the same value: best scores keep the higher,
 * matching-game times keep the lower, a flashcard schedule or question record
 * keeps whichever was reviewed last, anything else keeps this device's value.
 */
(() => {
const CFG = window.MBLEX_SYNC_CONFIG || {};
const box = document.getElementById('sync');
if (!box || !CFG.clientId) return; // not configured: stay hidden, nothing loads from Google

const esc = t => String(t ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const KEYS = { guide: 'mblex-guide-v1', atlas: 'mblex-atlas-v1', bodymap: 'mblex-bodymap-v1', stars: 'mblex-stars-v1', srs: 'mblex-srs-v1', stats: 'mblex-stats-v1', plan: 'mblex-plan-v1', weak: 'mblex-weak-v1' };
const MK = 'mblex-sync-v1'; // this device's sync record: file id, folder name, last synced copy
const FILE = 'mblex-progress.json';
const SCOPE = 'https://www.googleapis.com/auth/drive.file';
const API = 'https://www.googleapis.com/drive/v3/files';
const UP = 'https://www.googleapis.com/upload/drive/v3/files';

const read = k => { try { return JSON.parse(localStorage.getItem(k)) || {}; } catch (e) { return {}; } };
let M = read(MK);
const saveM = () => { try { localStorage.setItem(MK, JSON.stringify(M)); } catch (e) { window.MBLEX_SAVEFAIL?.(e); } };
const local = () => Object.fromEntries(Object.entries(KEYS).map(([n, k]) => [n, read(k)]));
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const isObj = v => v && typeof v === 'object' && !Array.isArray(v);

// three-way merge; base is undefined on a device's first sync, which makes it a union
const pick = (path, a, b) => {
  if (typeof a === 'number' && typeof b === 'number') return path[0] === 'guide' && path[1] === 'mt' ? Math.min(a, b) : Math.max(a, b);
  return a;
};
const merge3 = (base, a, b, path = []) => {
  if (same(a, b)) return a;
  if (same(a, base)) return b;
  if (same(b, base)) return a;
  // a flashcard's schedule (srs.c.<id>), a question's answer record (stats.q.<id>) or an area's self-rating (weak.r.<id>) is one unit: the more recent one wins whole
  if (isObj(a) && isObj(b) && path.length === 3 && ((path[0] === 'srs' && path[1] === 'c') || (path[0] === 'stats' && path[1] === 'q') || (path[0] === 'weak' && path[1] === 'r'))) return (b.t || 0) > (a.t || 0) ? b : a;
  if (isObj(a) && isObj(b)) {
    const o = {}, bs = isObj(base) ? base : {};
    new Set([...Object.keys(a), ...Object.keys(b)]).forEach(k => {
      const v = merge3(bs[k], a[k], b[k], [...path, k]);
      if (v !== undefined) o[k] = v;
    });
    return o;
  }
  if (a === undefined || b === undefined) return a; // changed on one side, deleted on the other: this device wins
  return pick(path, a, b);
};

// Google scripts load only once sync is configured, and only from Google's own hosts
const loadScript = src => new Promise((ok, no) => {
  if (document.querySelector(`script[src="${src}"]`)) return ok();
  const s = document.createElement('script'); s.src = src; s.async = true;
  s.onload = () => ok(); s.onerror = () => no(new Error(`could not load ${src}`));
  document.head.appendChild(s);
});
// Google's sign-in script is ~100 KB: fetch it at once if sync is already on, otherwise as soon as the sync
// panel comes into view, still before anyone can press Sync, so the sign-in popup opens from the click and isn't blocked.
let gisP = null;
const gis = () => { if (!gisP) { gisP = loadScript('https://accounts.google.com/gsi/client'); gisP.catch(() => {}); } return gisP; }; // errors are reported when the button is pressed

let token = null, tokenExp = 0, client = null, busy = false, msg = '', timer = null, lastSent = '';
const live = () => token && Date.now() < tokenExp - 60e3;
// keep the short-lived token for this tab only, so a refresh after a merge doesn't stop automatic sync
try { const t = JSON.parse(sessionStorage.getItem(MK) || 'null'); if (t && M.on) { token = t.token; tokenExp = t.exp; } } catch (e) {}
const keepToken = () => { try { token ? sessionStorage.setItem(MK, JSON.stringify({ token, exp: tokenExp })) : sessionStorage.removeItem(MK); } catch (e) {} };

const getToken = () => new Promise((ok, no) => {
  if (!window.google?.accounts?.oauth2) return no(new Error('Google sign-in did not load'));
  client = client || google.accounts.oauth2.initTokenClient({ client_id: CFG.clientId, scope: SCOPE, callback: () => {} });
  client.callback = r => {
    if (r.error) return no(new Error(r.error_description || r.error));
    token = r.access_token; tokenExp = Date.now() + (Number(r.expires_in) || 3600) * 1000; keepToken(); ok();
  };
  client.error_callback = e => no(new Error(e?.type === 'popup_closed' ? 'Sign-in window closed' : (e?.message || 'Sign-in failed')));
  client.requestAccessToken({ prompt: M.fileId ? '' : 'consent' });
});

const drive = async (url, opt = {}) => {
  const r = await fetch(url, { ...opt, headers: { Authorization: `Bearer ${token}`, ...(opt.headers || {}) } });
  if (r.status === 401) { token = null; keepToken(); throw new Error('Google sign-in expired'); }
  if (!r.ok) throw Object.assign(new Error(`Drive error ${r.status}`), { status: r.status });
  return r;
};

// the app's own progress file, from any device (drive.file lists only files this app made)
const findFile = async () => {
  if (M.fileId) {
    try {
      const f = await (await drive(`${API}/${encodeURIComponent(M.fileId)}?fields=id,trashed`)).json();
      if (!f.trashed) return M.fileId;
    } catch (e) { if (e.status !== 404) throw e; }
  }
  const q = encodeURIComponent(`name = '${FILE}' and trashed = false`);
  const { files = [] } = await (await drive(`${API}?q=${q}&orderBy=modifiedTime desc&fields=files(id,parents)&spaces=drive`)).json();
  return files[0]?.id || null;
};

const folderName = async id => {
  try { return (await (await drive(`${API}/${encodeURIComponent(id)}?fields=name`)).json()).name || ''; } catch (e) { return ''; }
};

// one-time folder choice with the Google Picker; picking the folder grants drive.file access to it
const chooseFolder = async () => {
  await loadScript('https://apis.google.com/js/api.js');
  await new Promise((ok, no) => window.gapi ? gapi.load('picker', { callback: ok, onerror: () => no(new Error('Folder picker did not load')) }) : no(new Error('Folder picker did not load')));
  const P = google.picker;
  return new Promise(ok => {
    const view = new P.DocsView(P.ViewId.FOLDERS).setIncludeFolders(true).setSelectFolderEnabled(true)
      .setMimeTypes('application/vnd.google-apps.folder').setMode(P.DocsViewMode.LIST);
    const b = new P.PickerBuilder().addView(view).setOAuthToken(token).setTitle('Choose the folder for your study progress')
      .setCallback(d => {
        const a = d[P.Response.ACTION];
        if (a === P.Action.PICKED) { const f = d[P.Response.DOCUMENTS][0]; ok({ id: f[P.Document.ID], name: f[P.Document.NAME] }); }
        else if (a === P.Action.CANCEL) ok(null);
      });
    if (CFG.apiKey) b.setDeveloperKey(CFG.apiKey);
    if (CFG.projectNumber) b.setAppId(String(CFG.projectNumber));
    b.build().setVisible(true);
  });
};

const createFile = async (folder, data) => {
  const bd = 'mblex' + Math.random().toString(36).slice(2);
  const meta = { name: FILE, mimeType: 'application/json', parents: [folder] };
  const body = `--${bd}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n${JSON.stringify(meta)}\r\n--${bd}\r\nContent-Type: application/json\r\n\r\n${JSON.stringify(data)}\r\n--${bd}--`;
  return (await (await drive(`${UP}?uploadType=multipart&fields=id`, { method: 'POST', headers: { 'Content-Type': `multipart/related; boundary=${bd}` }, body })).json()).id;
};
const upload = (id, data) => drive(`${UP}/${encodeURIComponent(id)}?uploadType=media`, { method: 'PATCH', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) });
const download = async id => {
  const t = await (await drive(`${API}/${encodeURIComponent(id)}?alt=media`)).text();
  try { const j = JSON.parse(t); return isObj(j?.data) ? j.data : {}; } catch (e) { return {}; }
};
const wrap = data => ({ app: 'mblex-study-guide', version: 1, savedAt: new Date().toISOString(), data });

// the whole sync: pull, merge, write locally, push
const sync = async ({ interactive }) => {
  if (busy) return; busy = true; render();
  try {
    if (!live()) { if (!interactive) return; await getToken(); }
    const mine = local();
    let id = await findFile();
    if (!id) {
      const f = await chooseFolder();
      if (!f) { msg = 'No folder chosen, so nothing was synced.'; return; }
      id = await createFile(f.id, wrap(mine));
      Object.assign(M, { fileId: id, folder: f.name || '', base: mine, at: Date.now(), on: 1 }); saveM();
      lastSent = JSON.stringify(mine); msg = 'Progress saved to Google Drive.'; return;
    }
    if (M.reset) { // this device was reset to zero: its copy replaces the Drive file instead of merging, so old progress can't come back
      await upload(id, wrap(mine));
      Object.assign(M, { fileId: id, base: mine, at: Date.now(), on: 1 }); delete M.reset; saveM();
      lastSent = JSON.stringify(mine); msg = 'Progress reset here and in Google Drive.'; return;
    }
    const theirs = await download(id);
    const merged = merge3(M.base, mine, theirs);
    if (!same(merged, theirs)) await upload(id, wrap(merged));
    if (!M.folder || M.fileId !== id) {
      const f = await (await drive(`${API}/${encodeURIComponent(id)}?fields=parents`)).json();
      M.folder = f.parents?.[0] ? await folderName(f.parents[0]) : '';
    }
    Object.assign(M, { fileId: id, base: merged, at: Date.now(), on: 1 }); saveM();
    lastSent = JSON.stringify(merged);
    if (!same(merged, mine)) {
      Object.entries(KEYS).forEach(([n, k]) => { try { localStorage.setItem(k, JSON.stringify(merged[n] || {})); } catch (e) { window.MBLEX_SAVEFAIL?.(e); } });
      msg = 'Loaded progress from your other devices. Refreshing…'; render();
      setTimeout(() => location.reload(), 600); return;
    }
    msg = 'Up to date.';
  } catch (e) {
    msg = e.message === 'Google sign-in expired' ? 'Google sign-in expired. Press Sync now to continue.' : `Sync failed: ${e.message}`;
  } finally { busy = false; render(); }
};

// while signed in, push changes every minute and when the tab is hidden
const auto = () => {
  clearInterval(timer);
  timer = setInterval(() => { if (live() && JSON.stringify(local()) !== lastSent) sync({ interactive: false }); }, 60e3);
};
document.addEventListener('visibilitychange', () => {
  if (document.visibilityState === 'hidden' && live() && M.fileId && JSON.stringify(local()) !== lastSent) sync({ interactive: false });
});

const disconnect = () => {
  if (token && window.google?.accounts?.oauth2) google.accounts.oauth2.revoke(token, () => {});
  token = null; keepToken(); clearInterval(timer); M = {}; saveM(); msg = 'Disconnected. Progress stays in this browser and in the Drive file.'; render();
};

const when = t => { if (!t) return ''; const d = new Date(t); return d.toLocaleString(undefined, { month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' }); };
function render() {
  const note = document.getElementById('prog-note');
  if (note) note.textContent = M.on ? 'Saved in this browser and synced with Google Drive.' : 'Saved in this browser only; connect Google Drive below to use it on other devices.';
  const where = M.folder ? `the ${esc(M.folder)} folder` : 'your Google Drive';
  box.innerHTML = `<div class="sync">${M.on
    ? `<p><strong>Google Drive sync</strong> · saving to ${where}${M.at ? ` · last synced ${esc(when(M.at))}` : ''}${live() ? ' · syncing automatically' : ''}</p>
      <div class="row"><button class="btn pri" data-s="sync"${busy ? ' disabled' : ''}>${busy ? 'Syncing…' : 'Sync now'}</button><button class="btn" data-s="off"${busy ? ' disabled' : ''}>Disconnect</button></div>`
    : `<p><strong>Use your progress on other devices</strong></p><p class="mut">Sign in with Google and choose your MBLEX folder once. The guide saves one small file there, ${FILE}, and can't see anything else in your Drive.</p>
      <div class="row"><button class="btn pri" data-s="sync"${busy ? ' disabled' : ''}>${busy ? 'Connecting…' : 'Connect Google Drive'}</button></div>`}
    ${M.on && M.reset ? '<p class="mut">You reset your progress on this device. The next sync replaces the Drive copy with it.</p>' : ''}
    <p class="mut sync-msg" role="status" aria-live="polite">${esc(msg)}</p></div>`;
}
box.addEventListener('click', e => {
  const b = e.target.closest('[data-s]'); if (!b) return;
  if (b.dataset.s === 'off') return disconnect();
  msg = ''; gis().then(() => sync({ interactive: true }).then(() => { if (M.on) auto(); }), err => { msg = `Sync failed: ${err.message}`; render(); });
});
render();
if (M.on) gis();
else if ('IntersectionObserver' in window) new IntersectionObserver((es, o) => { if (es.some(x => x.isIntersecting)) { o.disconnect(); gis(); } }).observe(box);
else addEventListener('load', () => setTimeout(gis, 1500), { once: true });
if (live()) { lastSent = JSON.stringify(M.base || {}); auto(); }
// after a progress reset (assets/js/reset.js): the next sync overwrites the Drive file with this device's
// zeroed copy. Pushes now when signed in; otherwise it waits for the next Sync now on this device.
const afterReset = async () => {
  if (!M.on) return 'off';
  M.reset = 1; saveM();
  if (!live()) return 'pending';
  await sync({ interactive: false });
  return M.reset ? 'pending' : 'pushed';
};
window.MBLEX_SYNC = { merge3, afterReset }; // merge3 for tests
})();
