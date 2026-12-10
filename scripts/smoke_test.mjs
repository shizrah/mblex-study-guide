#!/usr/bin/env node
// Smoke test for the built single-file guide. Run after `python3 scripts/build.py`.
//
//   node scripts/smoke_test.mjs [dist/mblex-study-guide.html]
//
// Opens the page in headless Chromium (Playwright), clicks every content area
// and every tab inside it, starts the timed test, and fails on any page error,
// console error, or an area panel that renders empty. Agents run this before
// merging any change to the app or to data/.
//
// Accessibility: with axe-core installed (`npm install --no-save axe-core@4`), it also
// scans each view against WCAG 2.2 A/AA and fails on any serious or critical
// violation (contrast, names and labels, focusable content hidden from screen readers).
// Without axe-core it prints a note and skips that part, unless A11Y_REQUIRED=1 (CI).
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const file = resolve(process.argv[2] || 'dist/mblex-study-guide.html');
const problems = [];

let axeSource = null;
try { axeSource = readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8'); }
catch { if (process.env.A11Y_REQUIRED === '1') problems.push('a11y: axe-core is not installed (npm install --no-save axe-core@4)'); }
const a11yViolations = new Map(); // rule|target -> message, so one bug seen in many views is reported once
let a11yScans = 0;
async function a11y(view) {
  if (!axeSource) return;
  if (!(await page.evaluate(() => !!window.axe))) await page.addScriptTag({ content: axeSource });
  const found = await page.evaluate(async () => {
    const r = await window.axe.run(document, {
      runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'] },
      resultTypes: ['violations'],
    });
    return r.violations.filter(v => v.impact === 'serious' || v.impact === 'critical')
      .flatMap(v => v.nodes.map(n => ({ id: v.id, impact: v.impact, help: v.help, target: n.target.join(' '), why: (n.failureSummary || '').split('\n')[1]?.trim() || '' })));
  });
  a11yScans++;
  for (const v of found) {
    const key = `${v.id}|${v.target}`;
    if (!a11yViolations.has(key)) a11yViolations.set(key, `a11y ${v.impact} ${v.id} in ${view}: ${v.help}. ${v.target} ${v.why}`.trim());
  }
}

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
page.on('pageerror', e => problems.push(`page error: ${e.message}`));
page.on('console', m => {
  // The page links Google Fonts; a blocked font request is not an app bug.
  if (m.type() === 'error' && !/fonts\.(googleapis|gstatic)/.test(m.text() + (m.location()?.url || ''))) {
    problems.push(`console error: ${m.text()}`);
  }
});

await page.goto(pathToFileURL(file).href);
await page.waitForSelector('#nav button', { timeout: 10000 });
const areas = await page.$$('#nav button');
if (areas.length !== 7) problems.push(`expected 7 area buttons, found ${areas.length}`);
await a11y('home');

for (let i = 0; i < areas.length; i++) {
  await page.click(`#nav button[data-i="${i}"]`);
  const tabs = await page.$$eval('#panel .tabs button', bs => bs.map(b => b.dataset.t));
  if (!tabs.length) problems.push(`area ${i}: no tabs rendered`);
  for (const t of tabs) {
    await page.click(`#panel .tabs button[data-t="${t}"]`);
    const text = (await page.textContent('#panel .pb')) || '';
    const hasSvg = await page.$('#panel .pb svg');
    if (!text.trim() && !hasSvg) problems.push(`area ${i} tab ${t}: empty panel`);
    // every tab of the first area; in the others, the tabs whose colours come from the area
    if (i === 0 || t === 'cards' || t === 'diagrams' || t === 'quiz') await a11y(`area ${i} ${t}`);
  }
}

// diagrams "Find it" mode: prompt renders and choosing the named spot by keyboard marks it correct
let found = 0;
for (let i = 0; i < areas.length && !found; i++) {
  await page.click(`#nav button[data-i="${i}"]`);
  await page.click('#panel .tabs button[data-t="diagrams"]');
  const tap = await page.$('#panel [data-a="dgm"][data-m="tap"]');
  if (!tap) continue;
  const g = await tap.getAttribute('data-g'); await tap.click(); found++;
  const name = await page.$eval(`#panel .tq[data-g="${g}"] strong`, e => e.textContent).catch(() => '');
  if (!name) { problems.push(`find it ${g}: no prompt`); break; }
  await page.$eval(`#panel figure.tap[data-dg="${g}"]`, (f, nm) => { const k = [...f.querySelectorAll('.lbl')].findIndex(l => l.dataset.label === nm); f.querySelector(`.tt[data-t="${k}"]`)?.focus(); }, name);
  await page.keyboard.press('Enter');
  await a11y('find it');
  const fb = await page.textContent(`#panel .tqf[data-g="${g}"]`);
  if (!/Correct/.test(fb || '')) problems.push(`find it ${g}: choosing "${name}" was not marked correct`);
}
if (!found) problems.push('find it: no diagram offers the mode');

// anatomy atlas: every system with data, every plate, every mode
let plates = 0;
if (await page.$('#atlas')) {
  await page.waitForSelector('#atlas .at-fig', { timeout: 10000 });
  const systems = await page.$$eval('#atlas [data-sys]:not([disabled])', bs => bs.map(b => b.dataset.sys));
  for (const s of systems) {
    await page.click(`#atlas [data-sys="${s}"]`);
    const ids = await page.$$eval('#atlas [data-plate]', bs => bs.map(b => b.dataset.plate));
    for (const id of ids) {
      await page.click(`#atlas .at-bar [data-plate="${id}"]`); plates++;
      for (const m of ['explore', 'name', 'find', 'drag', 'cards']) {
        await page.click(`#atlas [data-mode="${m}"]`);
        if (!(await page.$('#atlas .at-fig image'))) problems.push(`atlas ${s}/${id}/${m}: no plate image`);
        if (!(await page.$$('#atlas g.mk')).length) problems.push(`atlas ${s}/${id}/${m}: no markers`);
        if (plates === 1) await a11y(`atlas ${m}`);
      }
      await page.click('#atlas [data-mode="name"]');
      const opt = await page.$('#atlas .opt'); if (opt) await opt.click(); else problems.push(`atlas ${s}/${id}: name-it quiz has no options`);
    }
  }
  await page.click('#atlas [data-mode="explore"]');
}

// body map: two plates with selectable regions; choosing one (keyboard and list button) fills the info panel
let bmRegions = 0;
if (await page.$('#bodymap')) {
  await page.waitForSelector('#bodymap g.bm-r', { timeout: 10000 });
  if ((await page.$$('#bodymap figure.bm-fig image')).length !== 2) problems.push('body map: expected front and back plates');
  bmRegions = (await page.$$('#bodymap g.bm-r')).length;
  if (bmRegions < 10) problems.push(`body map: only ${bmRegions} regions`);
  await page.focus('#bodymap g.bm-r[data-r="f-neck"]'); await page.keyboard.press('Enter');
  if (!/Neck/.test((await page.textContent('#bodymap .bm-info h3').catch(() => '')) || '')) problems.push('body map: Enter on a region did not select it');
  if (!(await page.$$('#bodymap .bm-mus li')).length) problems.push('body map: neck shows no muscles');
  if (!(await page.$$('#bodymap .bm-site li')).length) problems.push('body map: neck shows no endangerment sites');
  await page.click('#bodymap .bm-list [data-r="b-glute"]');
  if (!/Buttock/.test((await page.textContent('#bodymap .bm-info h3').catch(() => '')) || '')) problems.push('body map: list button did not select its region');
  if (!(await page.$$('#bodymap .bm-cards li')).length) problems.push('body map: no related flashcards for the buttock region');
  await a11y('body map');
}

const start = await page.$('#test button');
if (start) { await start.click(); await a11y('timed test'); }
else problems.push('timed test: no start button');
problems.push(...a11yViolations.values());

await browser.close();
if (problems.length) {
  console.error(problems.map(p => `FAIL ${p}`).join('\n'));
  process.exit(1);
}
console.log(`OK smoke test: ${areas.length} areas, all tabs rendered, find-it quiz works, ${plates} atlas plates, body map ${bmRegions} regions, ${axeSource ? `${a11yScans} accessibility scans clean` : 'accessibility scan skipped (no axe-core)'}, no errors`);
