/*
 * About this guide (#about) and Sources (#sources) dialogs.
 * About opens from the header "About" button and the footer link (.ab-l); Sources from the button in
 * About and the footer link (.src-l). Native <dialog>: Esc and Close shut it, focus returns to the opener,
 * a click on the backdrop also closes it.
 *
 * The source list is made by scripts/build.py (sources_list): every source an item, diagram or atlas
 * structure cites, grouped by tier, with how many items cite it and where, plus image credits.
 * Single-file build: window.MBLEX_SOURCES is inline. Live site: window.MBLEX_SOURCES_SRC names a small
 * script loaded on first open. Dev (unbuilt index.html): data/sources.json without counts.
 */
(() => {
const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const url = u => /^https?:\/\//i.test(u) ? u : '#';
const body = document.getElementById('src-body');
let drawn = false;

const draw = S => {
  const g = S.groups.map((grp, i) => `<details${i === 0 ? ' open' : ''}><summary>${esc(grp.name)} <span class="mut">(${esc(grp.rows.length)})</span></summary><ul class="src-ul">${grp.rows.map(r =>
    `<li><a href="${esc(url(r.u))}" target="_blank" rel="noopener">${esc(r.t)}</a><span class="mut">${r.p ? ` · ${esc(r.p)}` : ''}${r.n ? ` · cited by ${esc(r.n)} item${r.n === 1 ? '' : 's'}` : ''}${r.w && r.w.length ? ` (${esc(r.w.join(', '))})` : ''}${r.a ? ` · checked ${esc(r.a)}` : ''}</span></li>`).join('')}</ul></details>`).join('');
  const c = (S.credits || []).length ? `<details><summary>Image credits <span class="mut">(${esc(S.credits.length)})</span></summary><ul class="src-ul">${S.credits.map(x => `<li><strong>${esc([].concat(x.t).join(', '))}</strong>: ${esc(x.c)}</li>`).join('')}</ul></details>` : '';
  body.innerHTML = `<p>${S.total ? `${esc(S.total)} sources are cited by the notes, flashcards, questions, diagrams and atlas. ` : ''}Licences are named in the image credits and, for open textbooks, in the source title. Drawings without a credit below are original to this guide. The 3D-rendered diagrams and atlas pictures are credited only here.</p>${g}${c}`;
  drawn = true;
};
const fail = () => { body.innerHTML = '<p>The source list could not load. Check your connection and open Sources again.</p>'; };
const load = () => {
  if (drawn) return;
  if (window.MBLEX_SOURCES) return draw(window.MBLEX_SOURCES);
  if (window.MBLEX_SOURCES_SRC) {
    const s = document.createElement('script'); s.src = window.MBLEX_SOURCES_SRC; s.async = true;
    s.onload = () => window.MBLEX_SOURCES ? draw(window.MBLEX_SOURCES) : fail(); s.onerror = fail;
    return document.head.appendChild(s);
  }
  fetch('data/sources.json').then(r => r.json()).then(d => draw({ groups: [{ name: 'All sources (dev view, no counts)', rows: d.sources.map(r => ({ t: r.title, p: r.publisher, u: r.url, a: r.accessed })) }], credits: [], total: 0 })).catch(fail);
};

const wire = (id, sel, before) => {
  const d = document.getElementById(id);
  if (!d || typeof d.showModal !== 'function') return;
  let from = null;
  document.querySelectorAll(sel).forEach(b => b.addEventListener('click', () => {
    from = b; if (before) before();
    const open = document.querySelector('dialog[open]'); if (open && open !== d) open.close();
    d.showModal();
  }));
  d.addEventListener('click', e => { if (e.target === d) d.close(); }); // the backdrop counts as the dialog itself
  d.addEventListener('close', () => { if (from && from.isConnected && from.offsetParent !== null) from.focus(); else { const h = document.querySelector('.top button.ab-l'); if (h) h.focus(); } });
};
wire('about', '.ab-l');
wire('sources', '.src-l', load);
})();
