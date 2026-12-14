// Headless Chromium plus a tiny static server for three.js pages and whitelisted local files.
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';

const SKILL_ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
const TYPES = { '.js': 'text/javascript', '.mjs': 'text/javascript', '.html': 'text/html', '.glb': 'model/gltf-binary',
  '.png': 'image/png', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.json': 'application/json' };

// Playwright's own Chromium first; without it (`npx playwright install chromium` not run yet)
// fall back to an installed Chrome or Edge.
export async function launch() {
  const args = ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'];
  let first;
  for (const channel of [undefined, 'chrome', 'msedge']) {
    try { return await chromium.launch({ channel, args }); } catch (e) { first ??= e; }
  }
  throw new Error(`No browser for Playwright. Run "npx playwright install chromium" in the skill folder.\n${first.message.split('\n')[0]}`);
}

// files: { id: absolutePath } served at /f/<id>; three.js served at /three/...
export async function withBrowser({ files = {}, html = '', viewport = { width: 1024, height: 1024 } }, fn) {
  const server = http.createServer((req, res) => {
    const url = decodeURIComponent(req.url.split('?')[0]);
    let file = null;
    if (url === '/favicon.ico') { res.writeHead(204); res.end(); return; }
    if (url === '/' || url === '/index.html') { res.writeHead(200, { 'content-type': 'text/html' }); res.end(html); return; }
    if (url.startsWith('/three/')) file = path.join(SKILL_ROOT, 'node_modules', 'three', url.slice(7));
    else if (url.startsWith('/f/')) file = files[url.slice(3)];
    if (!file || !fs.existsSync(file)) { res.writeHead(404); res.end(); return; }
    res.writeHead(200, { 'content-type': TYPES[path.extname(file).toLowerCase()] || 'application/octet-stream' });
    fs.createReadStream(file).pipe(res);
  });
  await new Promise(r => server.listen(0, '127.0.0.1', r));
  const base = `http://127.0.0.1:${server.address().port}`;
  const browser = await launch();
  try {
    const page = await browser.newPage({ viewport });
    const errors = [];
    page.on('pageerror', e => errors.push(String(e)));
    page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
    return await fn({ page, base, errors, browser });
  } finally {
    await browser.close();
    server.close();
  }
}

export const IMPORT_MAP = `<script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/addons/":"/three/examples/jsm/"}}</script>`;

export function saveDataUrl(dataUrl, out) {
  fs.mkdirSync(path.dirname(path.resolve(out)), { recursive: true });
  fs.writeFileSync(out, Buffer.from(dataUrl.split(',')[1], 'base64'));
}
