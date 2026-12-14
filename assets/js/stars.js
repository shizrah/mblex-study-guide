/*
 * Starred items (bookmarks): flashcards, questions, study notes, facts and atlas structures.
 * Saved in this browser as { "<item id>": 1 } under mblex-stars-v1, which Drive sync (sync.js) also carries.
 * Loads before app.js so the app can draw star buttons; any <button data-star="id"> on the page works.
 */
(() => {
const K = 'mblex-stars-v1';
let S = {}; try { S = JSON.parse(localStorage.getItem(K)) || {}; } catch (e) { S = {}; }
const save = () => { try { localStorage.setItem(K, JSON.stringify(S)); } catch (e) { window.MBLEX_SAVEFAIL?.(e); } };
const esc = t => String(t ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const has = id => !!S[id];
const label = id => has(id) ? 'Starred' : 'Star';
const btn = id => `<button class="btn star" data-star="${esc(id)}" aria-pressed="${has(id)}" title="Star to find it again under Starred"><span aria-hidden="true">${has(id) ? '★' : '☆'}</span> ${label(id)}</button>`;
const paint = id => document.querySelectorAll('button[data-star]').forEach(b => { if (b.dataset.star !== id) return;
  b.setAttribute('aria-pressed', has(id)); b.innerHTML = `<span aria-hidden="true">${has(id) ? '★' : '☆'}</span> ${label(id)}`; });
const toggle = id => { if (S[id]) delete S[id]; else S[id] = 1; save(); paint(id); document.dispatchEvent(new CustomEvent('mblex:stars', { detail: { id, on: has(id) } })); };
document.addEventListener('click', e => { const b = e.target.closest('button[data-star]'); if (!b) return; e.stopPropagation(); toggle(b.dataset.star); }, true);
window.MBLEX_STARS = { has, btn, toggle, ids: () => Object.keys(S), count: () => Object.keys(S).length };
})();
