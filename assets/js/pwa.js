/*
 * Offline and install support for the live site (see sw.js), plus an update check.
 * Does nothing when the page is opened from disk or inside another page (a Claude
 * artifact), where service workers and installs don't apply.
 *
 * Update check: the page carries its build commit (<meta name="mblex-build">) and the live
 * site publishes deploy.json with the commit it is serving. If they differ, a bar offers
 * "Reload", which loads the new version straight from the network.
 */
(() => {
const box = document.getElementById('appbar');
if (!box || !/^https?:$/.test(location.protocol) || window.top !== window || !('serviceWorker' in navigator)) return;

const head = document.head, add = (tag, attrs) => { const el = document.createElement(tag); Object.entries(attrs).forEach(([k, v]) => el.setAttribute(k, v)); head.appendChild(el); };
add('link', { rel: 'manifest', href: 'manifest.webmanifest' });
add('link', { rel: 'apple-touch-icon', href: 'icons/apple-touch-icon.png' });

const build = document.querySelector('meta[name="mblex-build"]')?.content || '', built = document.querySelector('meta[name="mblex-built"]')?.content || '';
const standalone = () => matchMedia('(display-mode: standalone)').matches || navigator.standalone === true;
const ios = /iP(hone|ad|od)/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
let prompt = null, ready = false, newer = '', dismissed = false;

const draw = () => {
  const bits = [];
  if (newer && !dismissed) bits.push(`<div class="appbar-up" role="status"><span><strong>A newer version of the guide is ready.</strong> Your progress stays put.</span><button class="btn pri" data-pwa="reload">Reload</button><button class="btn" data-pwa="later">Later</button></div>`);
  const off = !navigator.onLine;
  const state = off ? 'You are offline. Everything here still works; Drive sync waits until you reconnect.'
    : ready ? 'Saved on this device for offline study.' : 'Saving for offline study…';
  const inst = standalone() ? '' : prompt ? '<button class="btn" data-pwa="install">Install app</button>'
    : ios ? '<span class="mut">To install: Share, then Add to Home Screen.</span>' : '';
  bits.push(`<p class="mut appbar-st"><span>${state}</span>${build ? ` <span>Version ${build.slice(0, 7)}.</span>` : ''} ${inst}</p>`);
  box.innerHTML = bits.join('');
};

navigator.serviceWorker.register('sw.js').then(reg => {
  const done = () => { ready = true; draw(); };
  if (reg.active) done(); else navigator.serviceWorker.ready.then(done);
  // then save the pictures (separate files on the live site) for offline use, after the page has loaded
  // skip the ~3 MB background download on Data Saver or a 2G link; pictures then load (and cache) as they are shown
  const cn = navigator.connection, thin = cn && (cn.saveData || /2g/.test(cn.effectiveType || ''));
  const warm = () => thin ? 0 : setTimeout(() => navigator.serviceWorker.ready.then(r => r.active?.postMessage('warm-images')), 2000);
  if (document.readyState === 'complete') warm(); else addEventListener('load', warm, { once: true });
  // an installed app can stay open for days: look for a new worker when it comes back to the front
  let lastCheck = Date.now();
  document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible' && Date.now() - lastCheck > 30 * 60e3) { lastCheck = Date.now(); reg.update().catch(() => {}); check(); } });
}).catch(() => {}); // private mode or blocked storage: the site still works online

const check = () => {
  if (!build || build === 'unknown' || !navigator.onLine) return;
  fetch('deploy.json', { cache: 'no-store' }).then(r => r.ok ? r.json() : null).then(d => {
    if (d?.commit && d.commit !== build && (!built || !d.builtAt || d.builtAt > built)) { newer = d.commit; draw(); } // an older deploy record never asks to go back
  }).catch(() => {});
};

addEventListener('beforeinstallprompt', e => { e.preventDefault(); prompt = e; draw(); });
addEventListener('appinstalled', () => { prompt = null; draw(); });
addEventListener('online', () => { draw(); check(); });
addEventListener('offline', draw);
box.addEventListener('click', e => {
  const a = e.target.closest('[data-pwa]')?.dataset.pwa;
  if (a === 'reload') { const u = new URL(location.href); u.searchParams.set('fresh', newer.slice(0, 7)); location.replace(u.href); }
  if (a === 'later') { dismissed = true; draw(); }
  if (a === 'install' && prompt) { prompt.prompt(); prompt.userChoice.finally(() => { prompt = null; draw(); }); }
});
// tidy the address bar after a "Reload" that added ?fresh=
if (new URL(location.href).searchParams.has('fresh')) { const u = new URL(location.href); u.searchParams.delete('fresh'); history.replaceState(null, '', u.href); }
draw(); check();
})();
