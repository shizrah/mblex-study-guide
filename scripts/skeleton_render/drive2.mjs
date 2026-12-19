import { chromium } from 'playwright';
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const root = process.cwd();
const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0])); if (!f.startsWith(root) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': f.endsWith('.js') ? 'text/javascript' : f.endsWith('.html') ? 'text/html' : 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(8765);
let views = [];
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const p = await b.newPage(); p.on('console', m => console.log('page:', m.text())); p.on('pageerror', e => console.log('err', e.message));
await p.goto('http://127.0.0.1:8765/page.html'); await p.waitForFunction(() => window.ready, null, { timeout: 300000 });
const N = 12, ang = [...Array(N).keys()].map(i => i * 2 * Math.PI / N);
const bd = await p.evaluate(a => window.bounds(a), ang); console.log('bounds', JSON.stringify(bd));
const padz = 0.02 * (bd.zmax - bd.zmin); bd.zmin -= padz; bd.zmax += padz; bd.hw *= 1.03;
views = ang.map((t, i) => ({ id: `skel-r${String(i * 30).padStart(3, '0')}`, dir: [Math.sin(t), Math.cos(t), 0], up: [0, 0, 1], focus: 'all', show: 'all', width: 640, jaw: -14, fixed: bd }));
for (const v of views) {
  const t = Date.now(); const r = await p.evaluate(v => window.render(v), v);
  fs.writeFileSync(`out/${v.id}-beauty.png`, Buffer.from(r.beauty.split(',')[1], 'base64'));
  fs.writeFileSync(`out/${v.id}-ids.png`, Buffer.from(r.ids.split(',')[1], 'base64'));
  console.log(v.id, r.W, r.H, Date.now() - t, 'ms');
}
await b.close(); srv.close();
