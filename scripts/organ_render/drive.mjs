import { createRequire } from 'node:module'; const require = createRequire(import.meta.url);
const { chromium } = require('/opt/node22/lib/node_modules/playwright');
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const root = process.cwd();
const srv = http.createServer((q, r) => { const f = path.resolve(root, '.' + path.posix.normalize('/' + decodeURIComponent(q.url.split('?')[0]))); if (!f.startsWith(root + path.sep) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': f.endsWith('.js') ? 'text/javascript' : f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(8767);
const views = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const only = process.argv[3] ? process.argv[3].split(',') : null;
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const p = await b.newPage(); p.on('pageerror', e => console.log('err', e.message)); p.on('console', m => { if (m.type() === 'error') console.log('page:', m.text()); });
await p.goto('http://127.0.0.1:8767/page.html'); await p.waitForFunction(() => window.ready, null, { timeout: 300000 });
fs.mkdirSync('out', { recursive: true });
for (const v of views) {
  if (only && !only.includes(v.id)) continue;
  const t = Date.now(); const r = await p.evaluate(v => window.render(v), v);
  for (const k of ['fg', 'ids']) fs.writeFileSync(`out/${v.id}-${k}.png`, Buffer.from(r[k].split(',')[1], 'base64'));
  delete r.fg; delete r.ids; fs.writeFileSync(`out/${v.id}-view.json`, JSON.stringify(v)); fs.writeFileSync(`out/${v.id}-info.json`, JSON.stringify(r));
  console.log(v.id, r.W, r.H, Date.now() - t, 'ms');
}
await b.close(); srv.close();
