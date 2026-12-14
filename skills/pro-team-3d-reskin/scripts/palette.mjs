#!/usr/bin/env node
// Extract a colour palette from a concept image with k-means.
//   node palette.mjs <image.png> [--k 8] [--region x,y,w,h] [--out palette.json] [--swatch swatch.png]
// --region takes fractions of the image (0-1), e.g. 0,0.6,1,0.4 for the bottom 40% (the ground).
import fs from 'node:fs';
import path from 'node:path';
import { saveDataUrl, withBrowser } from './lib/browser.mjs';

const args = process.argv.slice(2);
const opt = (n, d = null) => { const i = args.indexOf(n); return i >= 0 ? args[i + 1] : d; };
const image = args[0];
if (!image || image.startsWith('--')) {
  console.error('Usage: palette.mjs <image> [--k 8] [--region x,y,w,h] [--out palette.json] [--swatch swatch.png]');
  process.exit(2);
}
const k = Number(opt('--k', '8'));
const region = (opt('--region', '0,0,1,1')).split(',').map(Number);

const html = `<!doctype html><meta charset="utf-8"><body><script>
window.extract = async (k, region) => {
  const img = new Image(); img.src = '/f/img'; await img.decode();
  const [rx, ry, rw, rh] = region;
  const sw = Math.max(1, Math.round(img.width * rw)), sh = Math.max(1, Math.round(img.height * rh));
  const scale = Math.min(1, 160 / Math.max(sw, sh));
  const w = Math.max(1, Math.round(sw * scale)), h = Math.max(1, Math.round(sh * scale));
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const g = c.getContext('2d'); g.drawImage(img, img.width * rx, img.height * ry, sw, sh, 0, 0, w, h);
  const d = g.getImageData(0, 0, w, h).data, px = [];
  for (let i = 0; i < d.length; i += 4) if (d[i + 3] > 200) px.push([d[i], d[i + 1], d[i + 2]]);
  // k-means++ seeding with a fixed pseudo-random sequence, so runs repeat.
  let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const dist = (a, b) => (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2;
  const cs = [px[Math.floor(rnd() * px.length)]];
  while (cs.length < k) {
    const ds = px.map(p => Math.min(...cs.map(c => dist(p, c))));
    let t = rnd() * ds.reduce((s, x) => s + x, 0), i = 0;
    while (t > ds[i] && i < ds.length - 1) t -= ds[i++];
    cs.push(px[i]);
  }
  let assign = new Array(px.length).fill(0);
  for (let it = 0; it < 20; it++) {
    assign = px.map(p => { let b = 0, bd = Infinity; cs.forEach((c, j) => { const dd = dist(p, c); if (dd < bd) { bd = dd; b = j; } }); return b; });
    const sum = cs.map(() => [0, 0, 0, 0]);
    px.forEach((p, i) => { const s = sum[assign[i]]; s[0] += p[0]; s[1] += p[1]; s[2] += p[2]; s[3]++; });
    sum.forEach((s, j) => { if (s[3]) cs[j] = [s[0] / s[3], s[1] / s[3], s[2] / s[3]]; });
  }
  const counts = cs.map(() => 0); assign.forEach(a => counts[a]++);
  const hex = c => '#' + c.map(v => Math.round(v).toString(16).padStart(2, '0')).join('');
  const colors = cs.map((c, j) => ({ hex: hex(c), share: +(counts[j] / px.length).toFixed(3),
    lightness: +((0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]) / 255).toFixed(2) }))
    .filter(c => c.share > 0).sort((a, b) => b.share - a.share);
  const sw2 = document.createElement('canvas'); sw2.width = 80 * colors.length; sw2.height = 100;
  const g2 = sw2.getContext('2d'); g2.font = '12px sans-serif';
  colors.forEach((c, i) => { g2.fillStyle = c.hex; g2.fillRect(i * 80, 0, 80, 80); g2.fillStyle = '#000'; g2.fillText(c.hex, i * 80 + 6, 94); });
  return { colors, swatch: sw2.toDataURL('image/png') };
};
window.ready = true;
</script>`;

await withBrowser({ files: { img: path.resolve(image) }, html }, async ({ page, base }) => {
  await page.goto(base);
  await page.waitForFunction(() => window.ready === true);
  const r = await page.evaluate(([kk, rr]) => window.extract(kk, rr), [k, region]);
  const result = { image: path.resolve(image), region, colors: r.colors };
  if (opt('--out')) fs.writeFileSync(opt('--out'), JSON.stringify(result, null, 2));
  if (opt('--swatch')) saveDataUrl(r.swatch, opt('--swatch'));
  for (const c of r.colors) console.log(`${c.hex}  ${(c.share * 100).toFixed(1)}%  L=${c.lightness}`);
});
