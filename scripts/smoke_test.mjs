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
// the page shows one view at a time (assets/js/views.js); open the one a block of checks needs
const view = v => page.evaluate(v => window.MBLEX_VIEWS.show(v), v);
const pane = p => page.evaluate(p => window.MBLEX_VIEWS.pane(p), p);
await page.waitForFunction(() => window.MBLEX_VIEWS && window.MBLEX_APP, null, { timeout: 10000 });
{ // first load: Atlas and body map wait for their view; backup tools and the save-failed hook are there
  await page.waitForTimeout(300);
  if (await page.$('#atlas .at-fig, #bodymap .bm-fig')) problems.push('atlas: drawn before the Atlas view was opened');
  if (!(await page.$('#backup [data-b=out]')) || !(await page.$('#backup input[type=file][data-b=in]'))) problems.push('backup: no download or load button on Sync and reset');
  if (!(await page.evaluate(() => typeof window.MBLEX_SAVEFAIL === 'function'))) problems.push('backup: MBLEX_SAVEFAIL missing');
}
{ // views: Today first, each nav link opens its view and hides the rest
  if (!(await page.isVisible('#today'))) problems.push('views: Today is not the first view');
  for (const v of ['study', 'practice', 'atlas', 'plan', 'today']) {
    await page.click(`#views a[data-v="${v}"]`);
    const shown = await page.$$eval('[data-view]', ss => ss.filter(s => !s.hidden).map(s => s.dataset.view));
    if (shown.join() !== v) problems.push(`views: ${v} link shows ${shown.join() || 'nothing'}`);
  }
  // the Progress view was folded into the others: no tab for it, and old #/progress links open Study
  if (await page.$('#views a[data-v="progress"]')) problems.push('views: the retired Progress tab is still in the bar');
  await page.evaluate(() => { location.hash = '#/progress'; });
  await page.waitForFunction(() => window.MBLEX_VIEWS.current() === 'study', null, { timeout: 3000 }).catch(() => problems.push('views: #/progress does not open Study'));
  if (!/#\/study$/.test(page.url())) problems.push(`views: #/progress was not redirected to #/study (${page.url()})`);
  // the header link opens Sync and reset (Drive sync and Reset progress)
  await page.click('.top a.set-l');
  if (await page.evaluate(() => window.MBLEX_VIEWS.current()) !== 'settings' || !(await page.isVisible('#reset [data-r="open"]'))) problems.push('views: header Sync & reset link does not open the reset panel');
  // the header About button opens the disclaimer dialog; Close shuts it and focus returns to the button
  await page.click('.top button.ab-l');
  if (!(await page.isVisible('#about')) || !/not affiliated with/.test(await page.textContent('#about'))) problems.push('about: header About button does not open the disclaimer');
  await page.click('#about form button.pri');
  if (await page.isVisible('#about')) problems.push('about: Close does not shut the disclaimer');
  if (!/not affiliated with FSMTB/.test(await page.textContent('footer'))) problems.push('about: footer disclaimer missing');
  // the footer Sources link opens the build-time source list, with counts and image credits
  await page.click('footer button.src-l');
  await page.waitForSelector('#src-body details', { timeout: 5000 }).catch(() => {});
  const srcN = await page.$$eval('#src-body .src-ul li', li => li.length);
  if (!(await page.isVisible('#sources')) || srcN < 50) problems.push(`sources: the Sources dialog lists ${srcN} entries`);
  if (!/cited by \d+ item/.test(await page.textContent('#src-body'))) problems.push('sources: no citation counts in the Sources dialog');
  await page.click('#sources form button');
  await view('today');
}
await view('study');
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
  // a tall diagram can leave the mode buttons a sliver under the sticky tab bar after the focus scroll, which trips
  // axe target-size (red on main since Dec 13); bring them into view so the scan checks the controls themselves
  await page.$eval(`#panel [data-a="dgm"][data-g="${g}"]`, b => b.scrollIntoView({ block: 'center' }));
  await a11y('find it');
  const fb = await page.textContent(`#panel .tqf[data-g="${g}"]`);
  if (!/Correct/.test(fb || '')) problems.push(`find it ${g}: choosing "${name}" was not marked correct`);
}
// Find it can be switched off in app.js (FIND_IT / FIND_IT_ON); then no diagram should offer it and the check is skipped
const findItOff = /const FIND_IT = false, FIND_IT_ON = \[\];/.test(readFileSync(new URL('../assets/js/app.js', import.meta.url), 'utf8'));
if (!found && !findItOff) problems.push('find it: no diagram offers the mode');
if (found && findItOff) problems.push('find it: switched off in app.js but a diagram still offers it');
if (findItOff) console.log('find it: switched off (FIND_IT in assets/js/app.js), check skipped');

// motion controls: a looping diagram pauses and resumes, step diagrams play and pause, and the
// header's Reduce motion toggle stops every animation, hides the pause buttons and is saved.
{
  let mo = null, moArea = 0, steps = null;
  for (let i = 0; i < areas.length && !(mo && steps); i++) {
    await page.click(`#nav button[data-i="${i}"]`);
    await page.click('#panel .tabs button[data-t="diagrams"]');
    if (!mo && await page.$('#panel figure.dg [data-mo]')) {
      mo = await page.$eval('#panel figure.dg [data-mo]', b => b.closest('figure').dataset.dg); moArea = i;
      const sel = `#panel figure.dg[data-dg="${mo}"]`;
      await page.click(`${sel} [data-mo]`);
      const st = await page.$eval(sel, f => ({ off: f.classList.contains('mo-off'), txt: f.querySelector('[data-mo]').textContent,
        ps: [...f.querySelectorAll('svg *')].map(e => getComputedStyle(e)).filter(c => c.animationName !== 'none').map(c => c.animationPlayState) }));
      if (!st.off || st.txt !== 'Resume motion') problems.push(`motion ${mo}: Pause motion did not pause the figure`);
      if (!st.ps.length) problems.push(`motion ${mo}: no running animation found in a diagram that offers Pause motion`);
      else if (st.ps.some(p => p !== 'paused')) problems.push(`motion ${mo}: animations still running after Pause motion`);
      await a11y('motion paused');
      await page.click(`${sel} [data-mo]`);
      if (await page.$eval(sel, f => f.classList.contains('mo-off'))) problems.push(`motion ${mo}: Resume motion did not resume`);
    }
    if (!steps && await page.$('#panel figure.dg [data-an="play"]')) {
      steps = await page.$eval('#panel figure.dg [data-an="play"]', b => b.closest('figure').dataset.dg);
      const b = `#panel figure.dg[data-dg="${steps}"] [data-an="play"]`;
      await page.click(b);
      if (await page.textContent(b) !== 'Pause steps') problems.push(`steps ${steps}: Play steps did not switch to Pause steps`);
      await page.click(b);
      if (await page.textContent(b) !== 'Play steps') problems.push(`steps ${steps}: Pause steps did not stop playback`);
    }
  }
  if (!mo) problems.push('motion: no diagram offers Pause motion');
  if (!steps) problems.push('motion: no animated diagram offers Play steps');
  if (mo) {
    await page.click(`#nav button[data-i="${moArea}"]`);
    await page.click('#panel .tabs button[data-t="diagrams"]');
    await page.click('#rm');
    const r = await page.evaluate(id => { const f = document.querySelector(`#panel figure.dg[data-dg="${id}"]`);
      return { rm: document.documentElement.classList.contains('rm'), saved: localStorage.getItem('mblex-motion-v1'), btn: f ? getComputedStyle(f.querySelector('[data-mo]')).display : '',
        running: f ? [...f.querySelectorAll('svg *')].filter(e => getComputedStyle(e).animationName !== 'none').length : -1 }; }, mo);
    if (!r.rm || r.saved !== 'reduce') problems.push(`reduce motion: toggle not applied or not saved ${JSON.stringify(r)}`);
    if (r.btn !== 'none') problems.push('reduce motion: Pause motion button still shown');
    if (r.running) problems.push(`reduce motion: ${r.running} animations still running`);
    await a11y('reduce motion');
    await page.click('#rm');
    if (await page.evaluate(() => document.documentElement.classList.contains('rm') || localStorage.getItem('mblex-motion-v1') !== null)) problems.push('reduce motion: turning it off did not return to the system setting');
  }
}

// anatomy atlas: every system with data, every plate, every mode
let plates = 0;
if (await page.$('#atlas')) {
  await view('atlas'); await pane('structure');
  await page.waitForSelector('#atlas .at-fig', { timeout: 10000 });
  const sysPick = v => page.selectOption('#atlas #at-sys', v);
  const systems = await page.$$eval('#atlas #at-sys option:not([disabled])', os => os.map(o => o.value));
  for (const s of systems) {
    await sysPick(s);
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
  // drills (skeleton, muscle, nerve): three kinds of fact asked separately, with 3 or 4 distinct options
  const DRILL = { bones: ['location', 'type', 'landmarks'], muscles: ['origin', 'insertion', 'action'], nerves: ['supplies', 'function', 'roots'] };
  for (const s of systems) {
    await sysPick(s);
    if (!(await page.$('#atlas [data-mode="drill"]'))) { problems.push(`atlas drill: no drill button for ${s}`); continue; }
    await page.click('#atlas [data-mode="drill"]');
    for (const f of DRILL[s]) {
      await page.click(`#atlas [data-df="${f}"]`);
      const opts = await page.$$eval('#atlas .opt', bs => bs.map(b => b.textContent.trim()));
      if (opts.length < 3 || opts.length > 4 || new Set(opts).size !== opts.length) problems.push(`atlas drill ${s}/${f}: expected 3 or 4 distinct options, got ${opts.length}`);
    }
    if (s === 'muscles') await page.evaluate(() => window.scrollTo(0, 0)), await a11y('atlas drill'); // at the top so the sticky tab bar covers nothing
    await page.click('#atlas .opt');
    if (!(await page.$('#atlas .why .at-dl'))) problems.push(`atlas drill ${s}: no answer feedback after choosing an option`);
    await page.click('#atlas [data-a="dnext"]');
    if (await page.$('#atlas .why')) problems.push(`atlas drill ${s}: Next did not move on`);
  }
  if (!(await page.$eval('#atlas', r => Object.keys(JSON.parse(localStorage.getItem('mblex-atlas-v1') || '{}').dr || {}).length))) problems.push('atlas drill: answer not saved');
  await page.click('#atlas [data-mode="explore"]');
  await sysPick('bones');

  // group focus, zoom to selection and the 360 turntable (skeleton)
  { const st = () => page.evaluate(() => { const f = document.querySelector('#atlas .at-fig'); return { veil: !!f.querySelector('.veil'), vb: f.querySelector('svg').getAttribute('viewBox'), zl: f.querySelector('.zl')?.textContent }; });
    await page.click('#atlas .at-bar [data-plate="skel-front"]');
    await page.selectOption('#atlas #at-g', 'lower-limb');
    if (!(await st()).veil) problems.push('atlas focus: choosing a group did not fade the rest of the plate');
    await page.click('#atlas [data-a="focus"]');
    if ((await st()).veil) problems.push('atlas focus: Focus on group off still fades the plate');
    await page.click('#atlas [data-a="focus"]'); await page.selectOption('#atlas #at-g', '');
    if ((await st()).veil) problems.push('atlas focus: clearing the filter left the plate faded');
    await page.click('#atlas [data-pick="bone-femur"]');
    if (!(await st()).veil) problems.push('atlas focus: selecting a bone did not show its group');
    await page.click('#atlas [data-a="zfit"]'); await page.waitForTimeout(400);
    if ((await st()).zl === '100%') problems.push('atlas: Zoom to bone did not zoom');
    await page.click('#atlas [data-a="spin"]');
    const frames = await page.$$eval('#atlas #at-spin', i => +i[0].max + 1);
    if (frames !== 12) problems.push(`atlas 360: expected 12 turns, got ${frames}`);
    const hot = async () => (await page.$$('#atlas .at-fig g.mk.rg')).length;
    const h0 = await hot();
    await page.fill('#atlas #at-spin', '3'); await page.dispatchEvent('#atlas #at-spin', 'input');
    if (!(await hot()) || !(await page.$eval('#atlas #at-deg', o => /Right side/.test(o.textContent)))) problems.push('atlas 360: turning to 90 degrees drew no bones or no label');
    await page.click('#atlas [data-a="spin-r"]'); await page.click('#atlas [data-a="spin-l"]');
    if (!h0) problems.push('atlas 360: no bones on the first turn');
    await page.click('#atlas [data-a="spin"]');
    if (await page.$('#atlas #at-spin')) problems.push('atlas 360: Flat views did not leave the turntable');
    await page.click('#atlas [data-a="clear"]').catch(() => {});
    // the turntable exists for muscles and nerves too, and every turn has tappable outlines
    for (const sy of ['muscles', 'nerves']) {
      await sysPick(sy);
      await page.click('#atlas [data-a="spin"]');
      if ((await page.$$eval('#atlas #at-spin', i => +i[0].max + 1)) !== 12) problems.push(`atlas 360 ${sy}: expected 12 turns`);
      for (const i of [0, 4, 8]) { await page.fill('#atlas #at-spin', String(i)); await page.dispatchEvent('#atlas #at-spin', 'input'); if (!(await hot())) problems.push(`atlas 360 ${sy}: turn ${i} drew no outlines`); }
      await page.click('#atlas [data-a="spin"]');
    }
    await sysPick('bones');
    // marker plates: dots are as small as the outline plates' pins
    await sysPick('muscles'); await page.click('#atlas .at-bar [data-plate="mus-front"]');
    const r = await page.$eval('#atlas .at-fig g.mk .dot', c => +c.getAttribute('r') / Math.max(...document.querySelector('#atlas .at-fig svg').getAttribute('viewBox').split(' ').slice(2).map(Number)));
    if (r > 0.005) problems.push(`atlas: muscle dots still large (${r.toFixed(4)} of the plate)`);
    await sysPick('bones'); }

  // unselect: × button (focus returns to the part), tapping the selected name again, Esc, and a tap on an empty spot
  const first = () => page.$eval('#atlas .at-li:not(.off)', b => b.dataset.pick);
  const card = () => page.$('#atlas .at-card');
  const pickId = await first();
  await page.click(`#atlas [data-pick="${pickId}"]`);
  if (!(await card())) problems.push('atlas: picking a name did not select it');
  else {
    await page.evaluate(() => window.scrollTo(0, 0)); await a11y('atlas selected'); // scrolled to the top so the sticky tab bar covers nothing
    await page.click('#atlas .at-x');
    if (await card()) problems.push('atlas: the × button did not clear the selection');
    if (!(await page.evaluate(id => document.activeElement?.dataset?.id === id || document.activeElement?.dataset?.pick === id, pickId))) problems.push('atlas: focus did not return after clearing');
    await page.click(`#atlas [data-pick="${pickId}"]`); await page.click(`#atlas [data-pick="${pickId}"]`);
    if (await card()) problems.push('atlas: picking the selected name again did not unselect it');
    await page.click(`#atlas [data-pick="${pickId}"]`); await page.keyboard.press('Escape');
    if (await card()) problems.push('atlas: Esc did not unselect');
    await page.click(`#atlas [data-pick="${pickId}"]`);
    const pt = await page.evaluate(() => { const r = document.querySelector('#atlas .at-fig svg').getBoundingClientRect();
      for (let fy = 0.02; fy < 1; fy += 0.04) for (let fx = 0.02; fx < 1; fx += 0.04) { const x = r.left + r.width * fx, y = r.top + r.height * fy, el = document.elementFromPoint(x, y);
        if (el?.closest('.at-fig svg') && !el.closest('g.mk')) return [x, y]; } return null; });
    if (!pt) problems.push('atlas: found no empty spot on the plate to test');
    else { await page.mouse.click(pt[0], pt[1]); if (await card()) problems.push('atlas: tapping an empty spot did not unselect'); }
  }

  // Filter: every option's count matches the names it lists (bones are counted as bones, e.g. True ribs ×14)
  for (const s of systems) {
    await sysPick(s);
    const vals = await page.$$eval('#atlas #at-g option', os => os.map(o => o.value));
    for (const v of vals) {
      await page.selectOption('#atlas #at-g', v);
      const [txt, n] = await page.evaluate(() => {
        const o = document.querySelector('#atlas #at-g').selectedOptions[0];
        const n = [...document.querySelectorAll('#atlas .at-li')].reduce((t, b) => t + (+(/×(\d+)/.exec(b.textContent) || [, 1])[1]), 0);
        return [o.textContent, n];
      });
      const m = /\((\d+)(?: of (\d+))?/.exec(txt), want = m ? +(m[2] || m[1]) : NaN;
      if (want !== n) problems.push(`atlas filter ${s}/${v || 'all'}: option says ${want}, list shows ${n}`);
    }
    await page.selectOption('#atlas #at-g', '');
  }
}

// body map: two plates with selectable regions; choosing one (keyboard and list button) fills the info panel
let bmRegions = 0;
if (await page.$('#bodymap')) {
  await view('atlas'); await pane('region');
  await page.waitForSelector('#bodymap g.bm-r', { timeout: 10000 });
  if ((await page.$$('#bodymap figure.bm-fig image')).length !== 2) problems.push('body map: expected front and back plates');
  bmRegions = (await page.$$('#bodymap g.bm-r')).length;
  if (bmRegions < 10) problems.push(`body map: only ${bmRegions} regions`);
  await page.focus('#bodymap g.bm-r[data-r="f-neck"]'); await page.keyboard.press('Enter');
  if (!/Neck/.test((await page.textContent('#bodymap .bm-info h3').catch(() => '')) || '')) problems.push('body map: Enter on a region did not select it');
  if (!(await page.$$('#bodymap .bm-mus li')).length) problems.push('body map: neck shows no muscles');
  if (!(await page.$$('#bodymap .bm-site li')).length) problems.push('body map: neck shows no endangerment sites');
  if (!(await page.$$('#bodymap .bm-cond li')).length) problems.push('body map: neck shows no conditions');
  if (!(await page.$$('#bodymap [data-at]')).length) problems.push('body map: neck links nothing in By structure');
  if (!(await page.$('#bodymap [data-bm="practice"]'))) problems.push('body map: neck offers no practice questions');
  await page.click('#bodymap .bm-list [data-r="b-glute"]');
  if (!/Buttock/.test((await page.textContent('#bodymap .bm-info h3').catch(() => '')) || '')) problems.push('body map: list button did not select its region');
  if (!(await page.$$('#bodymap .bm-cards li')).length) problems.push('body map: no related flashcards for the buttock region');
  await page.click('#bodymap .bm-list [data-r="b-glute"]');
  if (await page.$('#bodymap .bm-info .at-x')) problems.push('body map: choosing the selected region again did not unselect it');
  await page.click('#bodymap .bm-list [data-r="b-glute"]'); await page.click('#bodymap .bm-info .at-x');
  if (await page.$('#bodymap g.bm-r.on')) problems.push('body map: the × button did not clear the region');
  await page.click('#bodymap .bm-list [data-r="b-glute"]'); await page.keyboard.press('Escape');
  if (await page.$('#bodymap g.bm-r.on')) problems.push('body map: Esc did not clear the region');
  await page.click('#bodymap .bm-list [data-r="b-glute"]');
  { const bx = await page.evaluate(() => { const r = document.querySelector('#bodymap figure.bm-fig svg').getBoundingClientRect();
      for (let fy = 0.02; fy < 1; fy += 0.04) for (let fx = 0.02; fx < 1; fx += 0.04) { const x = r.left + r.width * fx, y = r.top + r.height * fy, el = document.elementFromPoint(x, y);
        if (el?.closest('.bm-fig svg') && !el.closest('[data-r]')) return [x, y]; } return null; });
    if (bx) await page.mouse.click(bx[0], bx[1]); else problems.push('body map: found no empty spot to test'); }
  if (await page.$('#bodymap g.bm-r.on')) problems.push('body map: tapping an empty spot did not clear the region');
  // idle panel lists the ten sites; picking one selects its region with the site highlighted
  await page.click('#bodymap .bm-list [data-r="b-glute"]'); await page.click('#bodymap [data-bm="clear"]');
  if ((await page.$$('#bodymap .bm-sb')).length !== 10) problems.push('body map: expected ten endangerment site buttons');
  await page.click('#bodymap .bm-sb >> text=Popliteal');
  if (!/knee/i.test((await page.textContent('#bodymap .bm-info h3').catch(() => '')) || '') || !(await page.$('#bodymap .bm-sc.pick'))) problems.push('body map: a site button did not open its region');
  // drill: ten questions with feedback, then a score
  await page.click('#bodymap [data-bm="clear"]'); await page.click('#bodymap [data-bm="drill"][data-k="sites"]');
  for (let i = 0; i < 10; i++) {
    if (!(await page.$('#bodymap .bm-s.on'))) problems.push(`body map: site drill question ${i + 1} highlights nothing`);
    await page.click('#bodymap .bm-o >> nth=0');
    if (!(await page.$('#bodymap .bm-fb'))) problems.push('body map: drill gave no feedback');
    await page.click('#bodymap [data-bm="next"]');
  }
  if (!/of 10 correct/.test((await page.textContent('#bodymap .bm-info').catch(() => '')) || '')) problems.push('body map: drill showed no score');
  await page.click('#bodymap [data-bm="exit"] >> text=Back'); await page.click('#bodymap [data-bm="drill"][data-k="regions"]');
  for (let i = 0; i < 10; i++) { await page.click('#bodymap .bm-o >> nth=0'); await page.click('#bodymap [data-bm="next"]'); }
  if (!/of 10 correct/.test((await page.textContent('#bodymap .bm-info').catch(() => '')) || '')) problems.push('body map: region drill showed no score');
  await page.keyboard.press('Escape');
  if (await page.$('#bodymap .bm.bm-drill')) problems.push('body map: Esc did not leave the drill');
  await a11y('body map');
}

// Search and stars: a search finds a known muscle, a star shows up under Starred and on the flashcard,
// a flashcard result opens its card in the study panel, and read-aloud controls draw on the Flashcards tab.
let searchHits = 0;
{
  await page.fill('#find-q', 'psoas');
  await page.waitForSelector('#find .hit', { timeout: 5000 }).catch(() => {});
  searchHits = (await page.$$('#find .hit')).length;
  if (!searchHits) problems.push('search: no results for "psoas"');
  await a11y('search results');
  await page.fill('#find-q', 'origin insertion nonsensewordxyz');
  await page.waitForTimeout(300);
  if (!/No matches/.test(await page.textContent('#find .find-st'))) problems.push('search: a nonsense query did not say "No matches"');
  // a flashcard result: star it, open it
  await page.fill('#find-q', 'tendon');
  await page.waitForTimeout(300);
  await page.waitForSelector('#find .hit', { timeout: 5000 }).catch(() => {});
  await page.click('#find .find-f [data-t="card"]').catch(() => problems.push('search: no Flashcards filter for "tendon"'));
  const cardBtn = await page.$('#find .hit [data-open^="card:"]');
  if (cardBtn) {
    const id = (await cardBtn.getAttribute('data-open')).split(':')[1];
    await page.click(`#find .hit [data-star="${id}"]`);
    if (!/Starred \(1\)/.test(await page.textContent('#find [data-f=starred]'))) problems.push('stars: the Starred count did not go to 1');
    await cardBtn.click();
    if (await page.getAttribute('#panel .tabs [data-t="cards"]', 'aria-pressed') !== 'true') problems.push('search: opening a flashcard result did not switch to Flashcards');
    if (await page.getAttribute(`#panel [data-star="${id}"]`, 'aria-pressed') !== 'true') problems.push('stars: the opened card does not show as starred');
    if (await page.evaluate(() => 'speechSynthesis' in window) && !(await page.$('#au [data-au="listen"]'))) problems.push('read aloud: no Listen button on the Flashcards tab');
    await a11y('flashcards with read aloud');
    await page.fill('#find-q', '');
    await page.click('#find [data-f=starred]');
    await page.waitForTimeout(300);
    if ((await page.$$('#find .hit')).length !== 1) problems.push('stars: Starred does not list exactly the one starred card');
    await a11y('starred list');
    await page.click(`#find .hit [data-star="${id}"]`); // unstar: the list empties
    if ((await page.$$('#find .hit')).length) problems.push('stars: unstarring did not remove the item from Starred');
    await page.click('#find [data-f=starred]');
  } else problems.push('search: no flashcard results for "tendon"');
}

// Google Drive sync, with Google mocked: no network, no real account.
// Device A connects (picks the MBLEX folder, file created), then another device edits the file,
// and Sync now merges both ways: higher best score kept, the other device's new card and
// cleared miss arrive, and the page reloads with the merged progress.
let syncOk = false, resetOk = false;
{
  const ctx = await browser.newContext();
  await ctx.addInitScript(() => { window.MBLEX_SYNC_CONFIG = { clientId: 'test.apps.googleusercontent.com', apiKey: 'k', projectNumber: '1' }; });
  const cors = { 'access-control-allow-origin': '*', 'access-control-allow-headers': '*', 'access-control-allow-methods': '*' };
  const js = body => ({ status: 200, headers: { ...cors, 'content-type': 'application/javascript' }, body });
  await ctx.route('https://accounts.google.com/gsi/client', r => r.fulfill(js(`window.google = window.google || {};
    google.accounts = { oauth2: { initTokenClient: c => { const t = { callback: c.callback, requestAccessToken() { setTimeout(() => t.callback({ access_token: 'tok', expires_in: 3599 })); } }; return t; }, revoke: (t, cb) => cb && cb() } };`)));
  await ctx.route('https://apis.google.com/js/api.js', r => r.fulfill(js(`window.gapi = { load: (n, o) => { window.google = window.google || {};
    class V { constructor() {} setIncludeFolders() { return this; } setSelectFolderEnabled() { return this; } setMimeTypes() { return this; } setMode() { return this; } }
    class B { addView() { return this; } setOAuthToken() { return this; } setTitle() { return this; } setDeveloperKey() { return this; } setAppId() { return this; }
      setCallback(f) { this.f = f; return this; } build() { const f = this.f; return { setVisible: () => setTimeout(() => f({ action: 'picked', docs: [{ id: 'fold1', name: 'MBLEX' }] })) }; } }
    google.picker = { DocsView: V, PickerBuilder: B, ViewId: { FOLDERS: 'folders' }, DocsViewMode: { LIST: 'list' }, Action: { PICKED: 'picked', CANCEL: 'cancel' },
      Response: { ACTION: 'action', DOCUMENTS: 'docs' }, Document: { ID: 'id', NAME: 'name' } }; (o.callback || o)(); } };`)));
  const files = {}; let auth = true;
  await ctx.route('https://www.googleapis.com/**', async r => {
    const req = r.request(), u = new URL(req.url()), m = req.method();
    if (m === 'OPTIONS') return r.fulfill({ status: 204, headers: cors });
    if (req.headers().authorization !== 'Bearer tok') auth = false;
    const json = b => r.fulfill({ status: 200, headers: { ...cors, 'content-type': 'application/json' }, body: JSON.stringify(b) });
    const id = decodeURIComponent(u.pathname.split('/files/')[1] || '');
    if (u.pathname.startsWith('/upload/') && m === 'POST') {
      const parts = req.postData().split(/\r\n--[^\r\n]+/), meta = JSON.parse(parts[0].split('\r\n\r\n')[1]), body = parts[1].split('\r\n\r\n')[1];
      files.f1 = { meta, body }; return json({ id: 'f1' });
    }
    if (u.pathname.startsWith('/upload/') && m === 'PATCH') { files[id].body = req.postData(); return json({ id }); }
    if (!id) return json({ files: Object.keys(files).map(k => ({ id: k, parents: files[k].meta.parents })) });
    if (id === 'fold1') return json({ name: 'MBLEX' });
    if (!files[id]) return r.fulfill({ status: 404, headers: cors, body: '{}' });
    if (u.searchParams.get('alt') === 'media') return r.fulfill({ status: 200, headers: cors, body: files[id].body });
    return json({ id, trashed: false, parents: files[id].meta.parents });
  });
  const p = await ctx.newPage();
  p.on('pageerror', e => problems.push(`sync page error: ${e.message}`));
  await p.goto(pathToFileURL(file).href + '#/settings'); // the sync panel is on Sync and reset; reloads keep the address
  await p.evaluate(() => localStorage.setItem('mblex-guide-v1', JSON.stringify({ best: { asmt: 50 }, kc: { a: 1 }, miss: { q1: 1 } })));
  await p.reload(); await p.waitForSelector('#sync [data-s="sync"]', { timeout: 10000 });
  await p.click('#sync [data-s="sync"]');
  await p.waitForFunction(() => /saved to Google Drive/.test(document.querySelector('#sync').textContent), null, { timeout: 10000 }).catch(() => {});
  const first = files.f1 && JSON.parse(files.f1.body);
  if (!first || first.data?.guide?.best?.asmt !== 50) problems.push('sync: connecting did not save progress to the Drive file');
  else if (files.f1.meta.parents?.[0] !== 'fold1') problems.push('sync: file not created in the chosen folder');
  if (!/MBLEX/.test(await p.textContent('#sync'))) problems.push('sync: panel does not name the chosen folder');
  if (first) {
    first.data.guide = { best: { asmt: 40, eth: 90 }, kc: { a: 1, b: 1 }, miss: {} }; files.f1.body = JSON.stringify(first);
    await p.evaluate(() => { const s = JSON.parse(localStorage.getItem('mblex-guide-v1')); s.best.asmt = 70; localStorage.setItem('mblex-guide-v1', JSON.stringify(s)); });
    await Promise.all([p.waitForEvent('load', { timeout: 10000 }).catch(() => {}), p.click('#sync [data-s="sync"]')]);
    const g = await p.evaluate(() => JSON.parse(localStorage.getItem('mblex-guide-v1')));
    const remote = JSON.parse(files.f1.body).data.guide;
    if (g.best?.asmt !== 70 || g.best?.eth !== 90 || !g.kc?.b || g.miss?.q1) problems.push(`sync: merge wrong locally ${JSON.stringify(g)}`);
    else if (remote.best.asmt !== 70 || remote.best.eth !== 90) problems.push('sync: merged progress not written back to Drive');
    else syncOk = true;
    const mt = await p.evaluate(() => window.MBLEX_SYNC.merge3(undefined, { guide: { mt: { a: 40 }, best: { a: 60 } } }, { guide: { mt: { a: 30 }, best: { a: 80 } } }));
    if (mt.guide.mt.a !== 30 || mt.guide.best.a !== 80) { problems.push('sync: conflict rules wrong (match time should keep lower, best keep higher)'); syncOk = false; }
    const sr = await p.evaluate(() => window.MBLEX_SYNC.merge3(undefined, { srs: { c: { x: { i: 30, e: 2.6, t: 1 } } } }, { srs: { c: { x: { i: 1, e: 1.9, t: 2 } } } }));
    if (sr.srs.c.x.i !== 1 || sr.srs.c.x.e !== 1.9) { problems.push('sync: a flashcard schedule should come whole from the latest review'); syncOk = false; }
    // Reset progress (Sync and reset page): clears local progress, keeps the exam date, and replaces the Drive copy instead of merging
    await p.evaluate(() => { const s = JSON.parse(localStorage.getItem('mblex-guide-v1')); s.exam = '2027-04-20'; localStorage.setItem('mblex-guide-v1', JSON.stringify(s)); });
    await p.click('#reset [data-r="open"]');
    if (!/Google Drive sync is on/.test(await p.textContent('#reset'))) problems.push('reset: confirm step does not mention Drive sync');
    await Promise.all([p.waitForEvent('load', { timeout: 10000 }).catch(() => {}), p.click('#reset [data-r="yes"]')]);
    await p.waitForSelector('#reset [data-r="open"]', { timeout: 10000 });
    const lg = await p.evaluate(() => JSON.parse(localStorage.getItem('mblex-guide-v1') || '{}'));
    const rg = JSON.parse(files.f1.body).data.guide || {};
    if (Object.keys(lg.best || {}).length || Object.keys(lg.kc || {}).length || lg.exam !== '2027-04-20') problems.push(`reset: local progress not cleared or exam date lost ${JSON.stringify(lg)}`);
    else if (Object.keys(rg.best || {}).length || Object.keys(rg.kc || {}).length) problems.push(`reset: Drive copy still holds old progress ${JSON.stringify(rg)}`);
    else if (!/here and in Google Drive/.test(await p.textContent('#reset'))) problems.push('reset: no confirmation message after the reset');
    else resetOk = true;
  }
  if (!auth) problems.push('sync: a Drive call went out without the access token');
  await ctx.close();
}

// Today: SM-2 flashcards, weak-area practice (on Practice) with option rationales, readiness, day-by-day plan and .ics
let todayOk = false;
{
  const sm2 = await page.evaluate(() => { const f = window.MBLEX_STUDY.sm2, a = f(null, 4), b = f(a, 4), c = f(b, 4), d = f(c, 1); return [a.i, b.i, c.i, d.i, d.n, f(null, 1).e]; });
  if (JSON.stringify(sm2) !== '[1,6,15,1,0,1.96]') problems.push(`today: SM-2 intervals wrong ${JSON.stringify(sm2)}`);
  await view('today');
  // no start date until the person picks one: Today and Plan ask for it instead of showing a calendar
  {
    const pre = await page.evaluate(() => ({ s: window.MBLEX_STUDY.planStart(), n: window.MBLEX_STUDY.gen().length, td: document.querySelector('#today [aria-labelledby=td-plan]')?.textContent || '',
      inp: document.querySelector('#plan-dates [data-pd=start]')?.value, msg: document.getElementById('pd-msg')?.textContent || '', ics: !!document.querySelector('#dayplan a[download]') }));
    if (pre.s || pre.n || pre.inp) problems.push(`plan: a start date (${pre.s || pre.inp}) is set before the person chose one`);
    if (!/Choose your start date/.test(pre.td) || !/Choose your start date/.test(pre.msg)) problems.push('plan: no "Choose your start date" prompt');
    if (pre.ics) problems.push('plan: calendar download offered with no start date');
    await page.evaluate(() => { const d = window.MBLEX_APP.today(); window.MBLEX_STUDY.setStart(`${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`); });
  }
  await page.click('#today [data-s="cards"]');
  await page.click('#today .flip');
  await page.click('#today [data-r="4"]');
  const srs = await page.evaluate(() => JSON.parse(localStorage.getItem('mblex-srs-v1') || '{}'));
  if (Object.values(srs.c || {}).filter(r => r.t).length !== 1) problems.push('today: rating a card did not schedule it');
  await a11y('today flashcards');
  await page.click('#today [data-s="close"]');
  // weak-area practice lives on Practice; Today's one-line shortcut starts a round there
  await page.click('#today .td-weak [data-s="sp"]');
  if (await page.evaluate(() => window.MBLEX_VIEWS.current()) !== 'practice') problems.push('today: weak-area shortcut did not open Practice');
  const nq = await page.$$eval('#weak .opt', b => b.length);
  if (nq < 3) problems.push('weak areas: practice shows no question');
  await page.click('#weak .opt');
  if (!(await page.$('#weak .why'))) problems.push('weak areas: answering shows no explanation');
  await page.evaluate(() => scrollTo(0, 0)); // buttons left half under the sticky tab bar by the scroll would trip target-size
  await a11y('weak-area practice');
  await page.click('#weak [data-s=spnext]'); await page.click('#weak [data-s=spclose]');
  // rate two areas weak: rounds draw only from them, the rating is saved, and the partial exam's "My weak areas" picks them
  await page.check('#weak input[data-wk=kin][value="1"]'); await page.check('#weak input[data-wk=eth][value="2"]');
  const wsum = await page.textContent('#weak .wk-sum');
  if (!/Kinesiology/.test(wsum) || !/Ethics/.test(wsum) || /Pathology/.test(wsum)) problems.push(`weak areas: summary "${wsum}" is not Kinesiology and Ethics`);
  const wst = await page.evaluate(() => JSON.parse(localStorage.getItem('mblex-weak-v1') || '{}'));
  if (wst.r?.kin?.v !== 1 || wst.r?.eth?.v !== 2) problems.push('weak areas: ratings not saved');
  if (JSON.stringify(await page.evaluate(() => window.MBLEX_STUDY.focus().sort())) !== '["eth","kin"]') problems.push('weak areas: My weak areas does not use the ratings');
  await page.evaluate(() => scrollTo(0, 0));
  await a11y('weak-area ratings');
  await page.click('#weak [data-s=sp]');
  const wareas = new Set(); for (let i = 0; i < 6; i++) { wareas.add((await page.textContent('#weak .test > div > p.mut')).split('·')[2]?.trim()); await page.click('#weak .opt'); await page.click('#weak [data-s=spnext]'); }
  if ([...wareas].some(x => !/^(Kinesiology|Ethics)/.test(x || ''))) problems.push(`weak areas: round drew from ${[...wareas].join(', ')}`);
  await page.click('#weak [data-s=spclose]'); await page.click('#weak [data-s=wkclear]');
  if (await page.$('#weak input[data-wk]:checked')) problems.push('weak areas: Clear ratings left a rating');
  const st = await page.evaluate(() => Object.keys(JSON.parse(localStorage.getItem('mblex-stats-v1') || '{}').q || {}).length);
  if (st < 1) problems.push('today: answer not logged for readiness');
  // a wrong answer with a rationale shows it: asmt-q001 has one in data/rationales/asmt.json
  const why = await page.evaluate(() => { const A = window.MBLEX_APP, d = A.D.find(x => x.id === 'asmt'), q = d && d.q.find(x => x.id === 'asmt-q001'); if (!q) return 'skip';
    const m = A.mkQ(d, q), j = m.o.findIndex(o => !o.ok && o.n); return j < 0 ? '' : A.optsHTML(m, j); });
  if (why !== 'skip' && !/Why this is wrong/.test(why)) problems.push('rationales: wrong option shows no reason');
  // the day-by-day calendar is drawn only while Plan is open (study.js renderPlan)
  if (await page.$('#dayplan .dp > li')) problems.push('plan: calendar drawn while Plan is hidden');
  await view('plan');
  const plan = await page.evaluate(() => ({ n: document.querySelectorAll('#dayplan .dp > li').length, ics: window.MBLEX_STUDY.ics(), href: document.querySelector('#dayplan a[download]')?.getAttribute('href') || '' }));
  if (plan.n < 10) problems.push(`plan: only ${plan.n} days listed`);
  if (!/^BEGIN:VCALENDAR\r\n/.test(plan.ics) || !/SUMMARY:MBLEx exam day/.test(plan.ics) || (plan.ics.match(/BEGIN:VEVENT/g) || []).length < 10) problems.push('plan: .ics file malformed');
  if (plan.ics.split('\r\n').some(l => l.length > 75)) problems.push('plan: .ics has unfolded long lines');
  if (!plan.href.startsWith('blob:')) problems.push('plan: no .ics download link');
  await a11y('day plan');
  // plan dates: a picked start date rebuilds the day plan and the phases; a start on or after the exam is refused
  {
    await view('plan');
    const ex = await page.evaluate(() => { const A = window.MBLEX_APP; return A.S.exam || A.defaultExam; });
    const was = await page.evaluate(() => window.MBLEX_STUDY.planStart());
    const pick = await page.evaluate(ex => { const d = new Date(ex + 'T12:00'); d.setDate(d.getDate() - 60); return d.toISOString().slice(0, 10); }, ex);
    await page.fill('#plan-dates [data-pd=start]', pick); // fill fires change
    const got = await page.evaluate(() => ({ s: window.MBLEX_STUDY.planStart(), first: window.MBLEX_STUDY.gen()[0]?.date, saved: JSON.parse(localStorage.getItem('mblex-plan-v1') || '{}').start,
      ph: window.MBLEX_APP.phases().map(p => p.s.getTime()), msg: document.getElementById('pd-msg')?.textContent || '' }));
    if (got.s !== pick || got.saved !== pick) problems.push(`plan dates: start ${pick} not saved (got ${got.s}/${got.saved})`);
    if (!got.first || got.first < pick) problems.push(`plan dates: day plan starts ${got.first}, before ${pick}`);
    if (!got.ph.length || new Date(got.ph[0]).toDateString() !== new Date(pick + 'T00:00').toDateString()) problems.push('plan dates: phases do not start on the picked date');
    if (!/study day/.test(got.msg)) problems.push(`plan dates: summary "${got.msg}"`);
    await page.fill('#plan-dates [data-pd=start]', ex); // fill fires change
    const bad = await page.evaluate(() => ({ s: window.MBLEX_STUDY.planStart(), msg: document.getElementById('pd-msg')?.textContent || '' }));
    if (bad.s !== pick || !/before your exam/.test(bad.msg)) problems.push('plan dates: a start on the exam date was not refused');
    await a11y('plan dates');
    // header countdown follows the exam date picked here, and never shows a fixed default date
    const was2 = await page.evaluate(() => window.MBLEX_APP.S.exam || '');
    if (!was2 && !/^Set your exam date/.test(await page.textContent('#days'))) problems.push('countdown: no prompt when no exam date is set');
    await page.fill('#plan-dates [data-pd=exam]', '2030-06-03');
    const cdt = await page.textContent('#days');
    if (!/^\d+ days to your exam \(Jun 3, 2030\)$/.test(cdt)) problems.push(`countdown: "${cdt}" does not follow the picked exam date`);
    await page.evaluate(v => window.MBLEX_APP.setExam(v), was2);
    // Reset dates: start and exam cleared, ticks kept; Reset plan (under More, after a confirm) also clears ticks and settings
    {
      await page.evaluate(() => { const A = window.MBLEX_APP; A.setExam('2030-06-03'); window.MBLEX_STUDY.setStart('2030-01-07'); });
      await page.check('#dayplan input[data-p=done]');
      await page.click('#plan-dates [data-pd=reset]');
      const r1 = await page.evaluate(() => ({ s: window.MBLEX_STUDY.planStart(), ex: window.MBLEX_APP.S.exam || '', p: JSON.parse(localStorage.getItem('mblex-plan-v1') || '{}'), cd: document.getElementById('days').textContent }));
      if (r1.s || r1.ex || r1.p.start) problems.push(`plan reset: Reset dates left start ${r1.s}, exam ${r1.ex}`);
      if (!Object.keys(r1.p.done || {}).length) problems.push('plan reset: Reset dates cleared the done ticks');
      if (!/^Set your exam date/.test(r1.cd)) problems.push('plan reset: countdown did not ask for an exam date');
      await page.click('#plan-dates .pd-more summary'); await page.click('#plan-dates [data-pd=popen]');
      await a11y('plan reset confirm');
      await page.click('#plan-dates [data-pd=pno]');
      if (!(await page.$('#plan-dates [data-pd=popen]'))) problems.push('plan reset: Cancel did not close the confirm');
      const srs0 = await page.evaluate(() => localStorage.getItem('mblex-srs-v1')), st0 = await page.evaluate(() => localStorage.getItem('mblex-stats-v1'));
      await page.click('#plan-dates [data-pd=popen]'); await page.click('#plan-dates [data-pd=pyes]');
      const r2 = await page.evaluate(() => ({ p: JSON.parse(localStorage.getItem('mblex-plan-v1') || '{}'), srs: localStorage.getItem('mblex-srs-v1'), st: localStorage.getItem('mblex-stats-v1') }));
      if (Object.keys(r2.p.done || {}).length || r2.p.start || r2.p.at !== '19:00' || r2.p.days.join('') !== '0111111') problems.push('plan reset: Reset plan left old settings');
      if (r2.srs !== srs0 || r2.st !== st0) problems.push('plan reset: Reset plan touched flashcards or answers');
    }
    await page.evaluate(s => window.MBLEX_STUDY.setStart(s), was);
  }
  todayOk = !problems.some(p => /^(today|plan|rationales|weak)/.test(p));
}

// Today's plan tasks start their activity: a "Go to mock exam" or "Open notes" button switches view
{
  await view('today');
  const b = await page.$('#today .td-tasks [data-s="mock"], #today .td-tasks [data-s="go"]');
  if (b) { const want = (await b.getAttribute('data-s')) === 'mock' ? 'practice' : 'study'; await b.click();
    if (await page.evaluate(() => window.MBLEX_VIEWS.current()) !== want) problems.push(`today: plan task button did not open ${want}`); }
  // study notes open as a list of collapsible topics; Open all opens every one
  await page.evaluate(() => window.MBLEX_APP.go({ area: 'asmt', tab: 'notes' }));
  const closed = await page.$$eval('#panel details.topic:not([open])', d => d.length);
  if (!closed) problems.push('notes: topics are not collapsible');
  await page.click('#panel [data-a="topen"]');
  if (await page.$$eval('#panel details.topic:not([open])', d => d.length)) problems.push('notes: Open all left topics closed');
  await a11y('study notes');
  // the area Flashcards tab rates cards into the same spaced-repetition schedule as Today
  const before = await page.evaluate(() => Object.keys(JSON.parse(localStorage.getItem('mblex-srs-v1') || '{}').c || {}).length);
  await page.click('#panel .tabs button[data-t="cards"]');
  await page.click('#panel [data-a="show"]');
  await page.click('#panel [data-a="rate"][data-q="4"]');
  const after = await page.evaluate(() => Object.keys(JSON.parse(localStorage.getItem('mblex-srs-v1') || '{}').c || {}).length);
  if (after !== before + 1) problems.push('flashcards: rating on the area tab did not schedule the card');
  // progress lives where it is used: a strip at the top of the area, readiness on Today, mock history on Practice, atlas progress on Atlas
  await page.click('#panel .tabs button[data-t="notes"]');
  const ps = await page.textContent('#panel .ps').catch(() => '');
  if (!/Flashcards/.test(ps) || !/[1-9]\d* of \d+ learned/.test(ps)) problems.push(`progress: area strip missing or did not count the rated card (${ps.replace(/\s+/g, ' ').slice(0, 120)})`);
  if (!/\d+% learned/.test(await page.textContent('#nav button[aria-current="true"]'))) problems.push('progress: area list has no learned bar');
  await view('today');
  if (!/Readiness/.test(await page.textContent('#ready'))) problems.push('progress: no readiness estimate on Today');
  await page.click('#ready .td-more summary');
  if ((await page.$$('#ready .td-bars li')).length !== 7) problems.push('progress: readiness by area does not list 7 areas on Today');
  await a11y('today readiness');
  await view('atlas'); await pane('structure');
  await page.waitForSelector('#atlas .at-prog .pr', { timeout: 5000 }).catch(() => {});
  if (!(await page.$$('#atlas .at-prog .pr')).length || !(await page.isVisible('#atlas .at-prog'))) problems.push('progress: no atlas progress on the Atlas view');
  await view('settings');
  await a11y('sync and reset');
  await page.setViewportSize({ width: 390, height: 844 });
  if ((await page.evaluate(() => getComputedStyle(document.getElementById('views')).position)) !== 'fixed') problems.push('views: no bottom bar on a phone');
  await view('study');
  // phones pick the area from a one-line select instead of the button list: every area must be in it, it must
  // fit on screen, and choosing one must open that area
  const pickOk = await page.evaluate(() => { const s = document.getElementById('nav-sel'); if (!s) return 'no area picker';
    const r = s.getBoundingClientRect(); if (!r.width || r.right > innerWidth) return 'area picker does not fit on screen';
    if (s.options.length !== document.querySelectorAll('#nav button').length) return `area picker has ${s.options.length} areas`; return ''; });
  if (pickOk) problems.push(`phone: ${pickOk}`);
  else {
    const before = await page.textContent('#panel h2');
    await page.selectOption('#nav-sel', '2');
    if ((await page.textContent('#panel h2')) === before) problems.push('phone: choosing an area in the picker did not open it');
    await page.selectOption('#nav-sel', '0');
  }
  await a11y('phone study');
  await page.setViewportSize({ width: 1280, height: 900 });
}

// per-area "Due today": a card past its due date shows as a count on the area list and in its own deck,
// and rating it clears it. Uses its own browser context with one overdue card, so the main page is untouched.
let dueOk = false;
{
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 } });
  const p2 = await ctx.newPage();
  p2.on('pageerror', e => problems.push(`due: page error: ${e.message}`));
  await p2.goto(pathToFileURL(file).href);
  await p2.waitForFunction(() => window.MBLEX_STUDY && window.MBLEX_APP, null, { timeout: 10000 });
  // seed the first assessment card as overdue, then reload so study.js reads it
  const id = await p2.evaluate(() => { const d = window.MBLEX_APP.D.find(a => a.id === 'asmt'); const id = d.k[0].id;
    localStorage.setItem('mblex-srs-v1', JSON.stringify({ init: 1, lim: 15, nd: {}, c: { [id]: { e: 2.5, n: 1, i: 1, d: '2000-01-01', t: 0 } } })); return id; });
  await p2.reload();
  await p2.waitForFunction(() => window.MBLEX_STUDY && window.MBLEX_APP, null, { timeout: 10000 });
  if (!(await p2.evaluate(id => window.MBLEX_STUDY.isDue(id), id))) problems.push('due: an overdue card is not reported due');
  await p2.evaluate(() => { window.MBLEX_VIEWS.show('study'); window.MBLEX_APP.go({ area: 'asmt', tab: 'cards' }); });
  const badge = await p2.$$eval('#nav button', bs => bs.map(b => b.querySelector('.due')?.textContent || '').filter(Boolean));
  if (badge.join() !== '1 due') problems.push(`due: area list shows "${badge.join()}" instead of one "1 due" badge`);
  const btn = await p2.$('#panel [data-a="due"]');
  if (!btn || !/Due today \(1\)/.test(await btn.textContent())) problems.push('due: no "Due today (1)" button on the Flashcards tab');
  else {
    await btn.click();
    if (!/Card 1 of 1/.test(await p2.textContent('#panel'))) problems.push('due: the Due today deck does not hold just the due card');
    await p2.click('#panel [data-a="show"]');
    await p2.click('#panel [data-a="rate"][data-q="4"]');
    if (!/Nothing due in this area today/.test(await p2.textContent('#panel'))) problems.push('due: rating the due card did not clear the Due today deck');
    if (!/Next card due (tomorrow|in \d+ days) \(/.test(await p2.textContent('#panel'))) problems.push('due: the empty Due today deck does not show when the next card is due');
    if (await p2.$('#nav .due')) problems.push('due: the area badge stayed after the card was rated');
    dueOk = !problems.some(x => x.startsWith('due:'));
  }
  // filter the Flashcards tab to starred cards
  {
    await p2.evaluate(() => { window.MBLEX_APP.go({ area: 'asmt', tab: 'cards' }); });
    const sb = await p2.$('#panel [data-a="starf"]');
    if (!sb || !/Starred \(0\)/.test(await sb.textContent())) problems.push('card filter: no "Starred (0)" button on the Flashcards tab');
    else {
      await sb.click();
      if (!/No starred cards in this area/.test(await p2.textContent('#panel'))) problems.push('card filter: Starred shows cards before any are starred');
      await p2.click('#panel [data-a="all"]');
      await p2.click('#panel [data-star]');
      await p2.click('#panel [data-a="starf"]');
      if (!/Card 1 of 1/.test(await p2.textContent('#panel'))) problems.push('card filter: the Starred deck does not hold just the starred card');
      await p2.click('#panel [data-a="all"]');
    }
  }
  // filter the Quiz tab to starred questions
  {
    await p2.evaluate(() => { window.MBLEX_APP.go({ area: 'asmt', tab: 'quiz' }); });
    const qb = await p2.$('#panel [data-a="qstar"]');
    if (!qb || !/Starred \(0\)/.test(await qb.textContent())) problems.push('quiz filter: no "Starred (0)" button on the Quiz tab');
    else {
      await qb.click();
      if (!/No starred questions in this area/.test(await p2.textContent('#panel'))) problems.push('quiz filter: Starred shows questions before any are starred');
      await p2.click('#panel [data-a="qall"]');
      await p2.click('#panel .opt');
      await p2.click('#panel [data-star]');
      await p2.evaluate(() => { window.MBLEX_APP.go({ area: 'asmt', tab: 'quiz' }); });
      await p2.click('#panel [data-a="qstar"]');
      if (!/Question 1 of 1/.test(await p2.textContent('#panel'))) problems.push('quiz filter: the Starred quiz does not hold just the starred question');
      await p2.click('#panel [data-a="qall"]');
    }
  }
  // quiz keyboard: 1 answers, N moves on
  {
    await p2.evaluate(() => { document.activeElement?.blur?.(); window.MBLEX_APP.go({ area: 'asmt', tab: 'quiz' }); });
    await p2.keyboard.press('2');
    if (!(await p2.$('#panel .opt.right'))) problems.push('quiz keys: pressing 2 did not answer the question');
    await p2.keyboard.press('n');
    if (!/Question 2 of/.test(await p2.textContent('#panel'))) problems.push('quiz keys: pressing N did not go to question 2');
  }
  await ctx.close();
}

await view('practice');
const start = await page.$('#test button');
if (start) { await start.click(); await a11y('timed test');
  // End test asks once, then scores what was answered; an early full exam stays out of the mock history
  await page.click('#test .opt'); await page.click('#test [data-a=tend]'); await a11y('timed test end confirm'); await page.click('#test [data-a=tquit]');
  if (!/ended early with 1 answered/.test(await page.textContent('#test'))) problems.push('timed test: End test did not score the test');
  const mk = await page.evaluate(() => Object.keys(JSON.parse(localStorage.getItem('mblex-stats-v1') || '{}').mocks || {}).length);
  if (mk) problems.push('timed test: a full exam ended early was saved as a mock exam'); }
else problems.push('timed test: no start button');
// Practice keys: 1 to 4 answer, N moves on, and a hint line is shown
{ await page.reload(); await view('practice');
  const st = await page.$('#test [data-a=start]');
  if (st) { await st.click();
    if (!/1 to 4 pick an answer/.test(await page.textContent('#test'))) problems.push('exam keys: no key hint under the question');
    await page.keyboard.press('2');
    if (!(await page.$('#test .opt.sel'))) problems.push('exam keys: pressing 2 did not pick an answer');
    await page.keyboard.press('n');
    if (!/Question 2 of/.test(await page.textContent('#test'))) problems.push('exam keys: pressing N did not go to question 2');
    await page.click('#test [data-a=tend]'); await page.click('#test [data-a=tquit]'); }
  else problems.push('exam keys: no start button'); }

// Partial exam: pick length and areas; one area means every question comes from it; untimed hides the clock
await page.evaluate(() => document.querySelector('#test [data-a=reset]')?.click());
if (!(await page.$('#pt'))) problems.push('partial exam: no setup panel on Practice');
else { await page.evaluate(() => scrollTo(0, 0)); // the last test's scroll can leave the full-exam buttons a sliver under the sticky tab bar
  await a11y('partial exam setup');
  await page.click('#pt [data-a=ptnone]');
  if (!(await page.$eval('#pt [data-a=pstart]', b => b.disabled))) problems.push('partial exam: Start is enabled with no area picked');
  await page.check('#pt [data-pt=a][value=eth]'); await page.check('#pt [data-pt=n][value="10"]'); await page.uncheck('#pt [data-pt=tm]');
  if (!/10 questions · untimed/.test(await page.textContent('#pt .pt-sum'))) problems.push('partial exam: summary does not show 10 untimed questions');
  await page.click('#pt [data-a=pstart]');
  const hd = await page.textContent('#test .row .mut');
  if (!/Question 1 of 10 · Ethics/.test(hd || '')) problems.push(`partial exam: run header "${hd}" is not 10 Ethics questions`);
  if (await page.$('#test #tm')) problems.push('partial exam: untimed run shows a timer');
  const seen = new Set(); for (let i = 0; i < 10; i++) { seen.add((await page.textContent('#test .row .mut')).split('·')[1]?.trim()); await page.click('#test .opt'); await page.click('#test [data-a=tnext]'); }
  if (seen.size !== 1) problems.push(`partial exam: questions came from ${[...seen].join(', ')}, not just Ethics`);
  if (!/Partial exam · Ethics/.test(await page.textContent('#test'))) problems.push('partial exam: results do not name the partial exam');
  const mk2 = await page.evaluate(() => Object.keys(JSON.parse(localStorage.getItem('mblex-stats-v1') || '{}').mocks || {}).length);
  if (mk2) problems.push('partial exam: a partial exam was saved as a full mock exam');
  // mock exam history sits on Practice, above the full exam's Start button (two saved mocks, newest first, with the change)
  await page.evaluate(() => { const k = 'mblex-stats-v1', x = JSON.parse(localStorage.getItem(k) || '{}'); x.mocks = { [Date.now() - 864e6]: { s: 60, n: 100, a: {} }, [Date.now() - 864e5]: { s: 72, n: 100, a: {} } }; localStorage.setItem(k, JSON.stringify(x)); });
  await page.click('#test [data-a=reset]');
  const hist = await page.textContent('#test .mk').catch(() => '');
  if (!/latest 72%.*up 12/.test(hist) || (await page.$$('#test .mk-hist li')).length !== 2) problems.push(`practice: mock exam history missing or wrong (${hist.replace(/\s+/g, ' ').slice(0, 100)})`);
  await page.evaluate(() => { const k = 'mblex-stats-v1', x = JSON.parse(localStorage.getItem(k)); x.mocks = {}; localStorage.setItem(k, JSON.stringify(x)); });
  // several areas: split by exam weight (Assessment 17 vs A&P 11 -> 6 and 4 of 10)
  await page.click('#pt [data-a=ptnone]'); await page.check('#pt [data-pt=a][value=asmt]'); await page.check('#pt [data-pt=a][value=ap]');
  const sum = await page.textContent('#pt .pt-sum');
  if (!/6 Assessment, 4 Anatomy/.test(sum)) problems.push(`partial exam: two areas not split by weight: "${sum}"`);
  await page.click('#pt [data-a=ptweak]');
  if ((await page.$$eval('#pt [data-pt=a]:checked', c => c.length)) !== 3) problems.push('partial exam: My 3 weakest did not pick three areas');
  await page.click('#pt [data-a=ptall]'); }
// print view: the button builds #print-sheet (notes, facts, flashcards) and calls print; the sheet is hidden on screen
{ await page.setViewportSize({ width: 1280, height: 900 }); await view('study');
  await page.evaluate(() => { window.__printed = 0; window.print = () => { window.__printed++; window.__sheet = document.getElementById('print-sheet')?.innerHTML || ''; }; });
  const pb = await page.$('#panel [data-a=print]');
  if (!pb) problems.push('print: no "Print notes and cards" button on the Study notes tab');
  else { await pb.click();
    const r = await page.evaluate(() => ({ n: window.__printed, h: /<h1>/.test(window.__sheet) && /Key facts/.test(window.__sheet) && /<table>/.test(window.__sheet), vis: getComputedStyle(document.getElementById('print-sheet')).display }));
    if (r.n !== 1 || !r.h) problems.push('print: sheet not built or print not called');
    if (r.vis !== 'none') problems.push('print: sheet is visible on screen'); }
  for (const [a, re, name] of [['printfacts', /Key facts/, 'cheat sheet'], ['printq', /\(correct\)/, 'questions and answers']]) {
    const b = await page.$(`#panel [data-a=${a}]`);
    if (!b) { problems.push(`print: no ${name} button`); continue; }
    await b.click();
    const h = await page.evaluate(() => window.__sheet);
    if (!re.test(h) || (a === 'printfacts' && /<table>/.test(h))) problems.push(`print: ${name} sheet has the wrong content`); } }
problems.push(...a11yViolations.values());

{
  // due cards from two areas: Today offers a per-area button that starts a stack of just that area
  await page.evaluate(() => { const r = JSON.parse(localStorage.getItem('mblex-srs-v1') || '{}'); r.c = r.c || {};
    for (const id of ['asmt-c001', 'eth-c001']) r.c[id] = { e: 2.5, n: 1, i: 1, d: '2000-01-01', t: 1 };
    localStorage.setItem('mblex-srs-v1', JSON.stringify(r)); });
  await page.reload(); await view('today');
  const dueBtns = await page.$$('#today .td-due [data-area]');
  if (dueBtns.length < 2) problems.push('today: no per-area due buttons with cards due in two areas');
  else {
    await page.click('#today .td-due [data-area="eth"]');
    const info = await page.textContent('#today .td-work');
    if (!/Card 1 of 1 · /.test(info)) problems.push(`today: per-area stack not limited to one area (${info.slice(0, 60)})`);
    await page.click('#today [data-s="close"]');
  }
}
await browser.close();
if (problems.length) {
  console.error(problems.map(p => `FAIL ${p}`).join('\n'));
  process.exit(1);
}
console.log(`OK smoke test: ${areas.length} areas, all tabs rendered, ${findItOff ? 'find-it off' : 'find-it quiz works'}, search ${searchHits ? 'finds' : 'fails'}, ${plates} atlas plates, body map ${bmRegions} regions, partial exam ${problems.some(p => /^partial/.test(p)) ? 'broken' : 'works'}, Today ${todayOk ? "works" : "broken"}, due-today deck ${dueOk ? 'works' : 'broken'}, Drive sync ${syncOk ? 'merges' : 'untested'}, reset ${resetOk ? 'clears and replaces the Drive copy' : 'untested'}, ${axeSource ? `${a11yScans} accessibility scans clean` : 'accessibility scan skipped (no axe-core)'}, no errors`);
