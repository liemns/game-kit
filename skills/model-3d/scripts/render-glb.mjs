#!/usr/bin/env node
// Render a character GLB from several angles into one sheet, optionally beside its concept image.
//   node render-glb.mjs <skin.glb> --out sheet.png [--anim pack.glb] [--clip Idle] [--time 0.3]
//        [--views front,side,back,threequarter] [--ref concept.png] [--size 512] [--facing +z]
//        [--clean] [--aspect 3:2]     concept base: no captions, padded to the image model's ratio
//        [--layout review]            character review sheet (assets/character-review-format.webp): a larger
//                                     3/4 view on the left, then front, side, back; tall tiles, light grey, no text.
//                                     With --ref, the concept sheet is stacked above the render at the same width.
import path from 'node:path';
import { IMPORT_MAP, saveDataUrl, withBrowser } from './lib/browser.mjs';

const args = process.argv.slice(2);
const opt = (n, d = null) => { const i = args.indexOf(n); return i >= 0 ? args[i + 1] : d; };
const skin = args[0];
if (!skin || skin.startsWith('--') || !opt('--out')) {
  console.error('Usage: render-glb.mjs <skin.glb> --out sheet.png [--anim pack.glb] [--clip Idle] [--time 0.3] [--views front,side,back] [--ref concept.png] [--size 512] [--facing +z]');
  process.exit(2);
}
const files = { skin: path.resolve(skin) };
if (opt('--anim')) files.anim = path.resolve(opt('--anim'));
if (opt('--ref')) files.ref = path.resolve(opt('--ref'));
const review = opt('--layout') === 'review';
const config = {
  review,
  views: review ? ['threequarter', 'front', 'side', 'back'] : opt('--views', 'front,side,back,threequarter').split(','),
  clip: opt('--clip', 'Idle'), time: Number(opt('--time', '0.3')), size: Number(opt('--size', '512')),
  facing: opt('--facing', '+z'), hasAnim: !!files.anim, hasRef: !!files.ref, label: path.basename(skin),
  // --clean: no captions (a concept base must carry no text). --aspect 3:2: pad the sheet with the
  // backdrop colour to that ratio, matching the image model's output size (1536x1024).
  clean: review || args.includes('--clean'), aspect: (opt('--aspect') || '').split(':').map(Number).filter(n => n > 0),
};

const html = `<!doctype html><html><head><meta charset="utf-8"></head><body style="margin:0;background:#fff">${IMPORT_MAP}
<script type="module">
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
const C = ${JSON.stringify(config)};
window.render = async () => {
  const loader = new GLTFLoader();
  const gltf = await loader.loadAsync('/f/skin');
  const root = gltf.scene;
  const clips = [...gltf.animations];
  if (C.hasAnim) clips.push(...(await loader.loadAsync('/f/anim')).animations);
  const clip = clips.find(c => c.name === C.clip);
  const notes = [];
  if (clip) {
    const mixer = new THREE.AnimationMixer(root);
    mixer.clipAction(clip).play();
    mixer.setTime(Math.min(C.time, clip.duration));
  } else notes.push('clip ' + C.clip + ' not found; bind pose');
  root.updateMatrixWorld(true);
  const box = new THREE.Box3().setFromObject(root, true);
  const centre = box.getCenter(new THREE.Vector3()), dims = box.getSize(new THREE.Vector3());
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0xe9eef3);
  scene.add(new THREE.HemisphereLight(0xffffff, 0x8899aa, 1.6));
  const sun = new THREE.DirectionalLight(0xffffff, 1.8); sun.position.set(2, 4, 3); scene.add(sun);
  scene.add(root);
  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setSize(C.size, C.size);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  const cam = new THREE.PerspectiveCamera(30, 1, 0.01, 1000);
  const dist = Math.max(dims.y, dims.x, dims.z) * 0.62 / Math.tan(THREE.MathUtils.degToRad(15));
  const sign = C.facing === '-z' ? -1 : 1;
  const angles = { front: 0, side: 90, back: 180, threequarter: 35, left: -90 };
  const tiles = [];
  if (C.review) {
    // Tall tiles: the 3/4 hero view at full height, the turnaround at 82%, bottom-aligned like the format image.
    const tileH = C.size, tileW = Math.round(tileH * 0.62), small = 0.82;
    renderer.setSize(tileW, tileH);
    cam.aspect = tileW / tileH; cam.updateProjectionMatrix();
    const tanV = Math.tan(THREE.MathUtils.degToRad(15)), tanH = tanV * cam.aspect;
    const rdist = Math.max(dims.y * 0.56 / tanV, Math.max(dims.x, dims.z) * 0.56 / tanH);
    for (const v of C.views) {
      const a = THREE.MathUtils.degToRad(angles[v] ?? 0);
      cam.position.set(centre.x + Math.sin(a) * rdist * sign, centre.y + dims.y * 0.05, centre.z + Math.cos(a) * rdist * sign);
      cam.lookAt(centre);
      // Key light follows the camera (upper left of the view) so the back view is lit like the front.
      const side = new THREE.Vector3().crossVectors(new THREE.Vector3(0, 1, 0), cam.position.clone().sub(centre)).normalize();
      sun.position.copy(cam.position).addScaledVector(side, -rdist * 0.5).add(new THREE.Vector3(0, rdist * 0.8, 0));
      renderer.render(scene, cam);
      const img = new Image(); img.src = renderer.domElement.toDataURL('image/png'); await img.decode();
      tiles.push([v, img]);
    }
    const sizes = tiles.map(([v]) => v === 'threequarter' ? 1 : small);
    const gap = Math.round(tileW * 0.08);
    const rowW = sizes.reduce((s, k) => s + Math.round(tileW * k), 0) + gap * (tiles.length - 1);
    let ref = null, refH = 0;
    if (C.hasRef) { ref = new Image(); ref.src = '/f/ref'; await ref.decode(); refH = Math.round(ref.height * rowW / ref.width); }
    const contentW = rowW, contentH = refH + (ref ? gap : 0) + tileH;
    let W = contentW, H = contentH;
    if (C.aspect.length === 2) { const r = C.aspect[0] / C.aspect[1]; if (W / H > r) H = Math.round(W / r); else W = Math.round(H * r); }
    const ox = Math.round((W - contentW) / 2), oy = Math.round((H - contentH) / 2);
    const sheet = document.createElement('canvas');
    sheet.width = W; sheet.height = H;
    const g = sheet.getContext('2d');
    g.fillStyle = '#e9eef3'; g.fillRect(0, 0, W, H);
    if (ref) g.drawImage(ref, ox, oy, rowW, refH);
    let x = ox; const base = oy + contentH;
    tiles.forEach(([, img], i) => {
      const w = Math.round(tileW * sizes[i]), h = Math.round(tileH * sizes[i]);
      g.drawImage(img, x, base - h, w, h); x += w + gap;
    });
    return { png: sheet.toDataURL('image/png'), height: +dims.y.toFixed(3), clips: clips.map(c => c.name), notes };
  }
  for (const v of C.views) {
    const a = THREE.MathUtils.degToRad(angles[v] ?? 0);
    cam.position.set(centre.x + Math.sin(a) * dist * sign, centre.y + dims.y * 0.05, centre.z + Math.cos(a) * dist * sign);
    cam.lookAt(centre);
    renderer.render(scene, cam);
    const img = new Image(); img.src = renderer.domElement.toDataURL('image/png'); await img.decode();
    tiles.push([v, img]);
  }
  let ref = null;
  if (C.hasRef) { ref = new Image(); ref.src = '/f/ref'; await ref.decode(); }
  const refW = ref ? Math.round(ref.width * C.size / ref.height) : 0;
  const contentW = refW + tiles.length * C.size, contentH = C.size + (C.clean ? 0 : 28);
  let W = contentW, H = contentH;
  if (C.aspect.length === 2) { const r = C.aspect[0] / C.aspect[1]; if (W / H > r) H = Math.round(W / r); else W = Math.round(H * r); }
  const ox = Math.round((W - contentW) / 2), oy = Math.round((H - contentH) / 2);
  const sheet = document.createElement('canvas');
  sheet.width = W; sheet.height = H;
  const g = sheet.getContext('2d');
  g.fillStyle = C.clean ? '#e9eef3' : '#fff'; g.fillRect(0, 0, W, H);
  if (ref) g.drawImage(ref, ox, oy, refW, C.size);
  tiles.forEach(([v, img], i) => g.drawImage(img, ox + refW + i * C.size, oy));
  if (!C.clean) {
    g.fillStyle = '#222'; g.font = '16px sans-serif';
    if (ref) g.fillText('concept', ox + 8, oy + C.size + 20);
    tiles.forEach(([v], i) => g.fillText(v, ox + refW + i * C.size + 8, oy + C.size + 20));
    g.fillText(C.label + (clip ? ' · ' + C.clip + ' @' + C.time + 's' : ''), ox + contentW - 360, oy + C.size + 20);
  }
  return { png: sheet.toDataURL('image/png'), height: +dims.y.toFixed(3), clips: clips.map(c => c.name), notes };
};
window.ready = true;
</script></body></html>`;

await withBrowser({ files, html }, async ({ page, base, errors }) => {
  await page.goto(base);
  await page.waitForFunction(() => window.ready === true);
  const r = await page.evaluate(() => window.render());
  saveDataUrl(r.png, opt('--out'));
  console.log(`wrote ${opt('--out')}  height=${r.height}  clips=${r.clips.join(',') || 'none'}${r.notes.length ? '  NOTE ' + r.notes.join('; ') : ''}`);
  if (errors.length) console.log('page errors:\n  ' + errors.join('\n  '));
});
