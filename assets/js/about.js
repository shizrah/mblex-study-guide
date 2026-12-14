/*
 * About this guide: the disclaimer dialog (#about). Opened by the header "About" button and the
 * footer "About this guide" link (both .ab-l). Native <dialog>: Esc and the Close button close it,
 * focus returns to the button that opened it. A click on the backdrop also closes it.
 */
(() => {
const d = document.getElementById('about');
if (!d || typeof d.showModal !== 'function') return;
let from = null;
document.querySelectorAll('.ab-l').forEach(b => b.addEventListener('click', () => { from = b; d.showModal(); }));
d.addEventListener('click', e => { if (e.target === d) d.close(); }); // the backdrop counts as the dialog itself
d.addEventListener('close', () => { if (from) from.focus(); });
})();
