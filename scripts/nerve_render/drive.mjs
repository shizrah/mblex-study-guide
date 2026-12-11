import { chromium } from 'playwright';
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const root = process.cwd();
const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0])); if (!f.startsWith(root) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': f.endsWith('.js') ? 'text/javascript' : f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(8766);
const views = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const only = process.argv[3] ? process.argv[3].split(',') : null;
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const p = await b.newPage(); p.on('console', m => console.log('page:', m.text())); p.on('pageerror', e => console.log('err', e.message));
await p.goto('http://127.0.0.1:8766/page.html'); await p.waitForFunction(() => window.ready, null, { timeout: 300000 });
fs.mkdirSync('out', { recursive: true });
for (const v of views) {
  if (only && !only.includes(v.id)) continue;
  const t = Date.now(); const r = await p.evaluate(v => window.render(v), v);
  for (const k of ['bg', 'fg', 'ids']) if (r[k]) fs.writeFileSync(`out/${v.id}-${k}.png`, Buffer.from(r[k].split(',')[1], 'base64'));
  fs.writeFileSync(`out/${v.id}-info.json`, JSON.stringify({ W: r.W, H: r.H, SS: r.SS, box: r.box }));
  console.log(v.id, r.W, r.H, Date.now() - t, 'ms');
}
await b.close(); srv.close();
