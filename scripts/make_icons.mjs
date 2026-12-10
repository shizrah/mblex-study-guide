import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
// Draws the app icons in icons/ (run: node scripts/make_icons.mjs icons). Original artwork, no third-party assets.
const out = process.argv[2] || "icons";
const svg = (mask) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">
 ${mask ? '<rect width="512" height="512" fill="#7d1f2b"/>' : '<rect width="512" height="512" rx="112" fill="#7d1f2b"/>'}
 <g transform="${mask ? 'translate(256 256) scale(.78) translate(-256 -256)' : ''}">
  <rect x="96" y="352" width="320" height="22" rx="11" fill="#f2b8a0"/>
  <text x="256" y="300" text-anchor="middle" font-family="DejaVu Sans, Arial, sans-serif" font-weight="800" font-size="170" letter-spacing="-8" fill="#fff">MB</text>
  <text x="256" y="440" text-anchor="middle" font-family="DejaVu Sans, Arial, sans-serif" font-weight="700" font-size="62" letter-spacing="2" fill="#f5dfe2">LEx</text>
 </g></svg>`;
const b = await chromium.launch(); const p = await b.newPage();
for (const [name, size, mask] of [['icon-192.png',192,0],['icon-512.png',512,0],['icon-maskable-512.png',512,1],['apple-touch-icon.png',180,1],['favicon-32.png',32,0]]) {
  await p.setViewportSize({ width: size, height: size });
  await p.setContent(`<style>html,body{margin:0;background:transparent}svg{display:block;width:${size}px;height:${size}px}</style>${svg(mask)}`);
  await p.screenshot({ path: `${out}/${name}`, omitBackground: true });
}
await b.close();
