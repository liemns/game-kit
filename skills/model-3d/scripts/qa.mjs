#!/usr/bin/env node
// Play a game build headless: console errors, draw calls/triangles, animation check, screenshots.
//   node qa.mjs <reskin.html> --original <source.html> --out <dir> [--concept key-art.png] [--seconds 10]
//   node qa.mjs <source.html> --inventory --out <dir>     scene materials/meshes before writing hook rules
//   --clean   <label>-portrait-clean.png / -landscape-clean.png: the 3D scene only (no 2D UI), at 2:3
//             and 3:2, the base images for concept edits. With --original the clean shots of both
//             builds are compared: the "visible change" check fails when the reskin barely differs.
//   --probe "#e6d6b0,#ffc53d"   paint each inventory colour magenta in turn and save
//             probe-<n>-<hex>.png: which surfaces use it, and whether changing it shows on screen
//             (a colour the shader ignores changes ~0% of the frame).
// The runtime kit is preloaded into pages that do not already embed it, so the original game is
// measured the same way and a reskin build is tested with the runtime it ships.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { launch, saveDataUrl } from './lib/browser.mjs';

const SKILL_ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2);
const opt = (n, d = null) => { const i = args.indexOf(n); return i >= 0 ? args[i + 1] : d; };
const target = args[0];
const outDir = opt('--out', 'qa');
const seconds = Number(opt('--seconds', '10'));
const viewports = [{ name: 'portrait', width: 430, height: 932 }, { name: 'landscape', width: 932, height: 430 }];
const MIN_VISIBLE_CHANGE = Number(opt('--min-change', '0.15'));
if (!target || target.startsWith('--')) {
  console.error('Usage: qa.mjs <game.html> [--original source.html] [--out dir] [--concept img.png] [--seconds 10] [--inventory] [--clean] [--probe "#hex,#hex"] [--min-change 0.15]');
  process.exit(2);
}
fs.mkdirSync(outDir, { recursive: true });
const runtime = fs.readFileSync(path.join(SKILL_ROOT, 'assets', 'reskin-runtime.js'), 'utf8');

// build.cjs injects the runtime as <script data-reskin="reskin-runtime.js"> before the first script.
function embedsRuntime(file) {
  const fd = fs.openSync(file, 'r');
  try { const buf = Buffer.alloc(4 << 20); const n = fs.readSync(fd, buf, 0, buf.length, 0); return buf.toString('utf8', 0, n).includes('data-reskin="reskin-runtime.js"'); }
  finally { fs.closeSync(fd); }
}

// Counts WebGL draw calls and triangles per animation frame (UI included; compared like for like).
const PROBE = `(() => {
  const st = window.__qa = { frames: 0, draws: 0, tris: 0, perFrame: [] };
  let fd = 0, ft = 0;
  const wrap = (proto, name, countArg, instArg) => {
    const f = proto[name]; if (!f) return;
    proto[name] = function () {
      const mode = arguments[0], count = arguments[countArg] || 0, inst = instArg ? (arguments[instArg] || 1) : 1;
      fd++; if (mode === 4) ft += Math.floor(count / 3) * inst; else if (mode === 5 || mode === 6) ft += Math.max(0, count - 2) * inst;
      return f.apply(this, arguments);
    };
  };
  for (const C of [window.WebGLRenderingContext, window.WebGL2RenderingContext]) {
    if (!C) continue;
    wrap(C.prototype, 'drawArrays', 2); wrap(C.prototype, 'drawElements', 1);
    wrap(C.prototype, 'drawArraysInstanced', 2, 3); wrap(C.prototype, 'drawElementsInstanced', 1, 4);
  }
  const raf = window.requestAnimationFrame.bind(window);
  window.requestAnimationFrame = cb => raf(t => {
    if (fd) { st.perFrame.push([fd, ft]); if (st.perFrame.length > 600) st.perFrame.shift(); st.frames++; }
    fd = 0; ft = 0; cb(t);
  });
})();`;

const averages = () => {
  const pf = window.__qa.perFrame;
  const avg = k => (pf.length ? pf.reduce((s, x) => s + x[k], 0) / pf.length : 0);
  return { frames: pf.length, drawCalls: Math.round(avg(0)), triangles: Math.round(avg(1)) };
};

async function openGame(browser, file, vp) {
  const page = await browser.newPage({ viewport: { width: vp.width, height: vp.height }, deviceScaleFactor: 1, hasTouch: true });
  const errors = [];
  page.on('pageerror', e => errors.push(String(e.message || e)));
  page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
  if (!embedsRuntime(file)) await page.addInitScript(runtime);
  await page.addInitScript(PROBE);
  await page.goto(pathToFileURL(path.resolve(file)).href, { waitUntil: 'load', timeout: 120000 });
  // Wait until a 3D scene has real content (loading screens can take a while in software GL).
  // Some games wait for a tap on their splash screen: tap the centre now and then while waiting.
  let loaded = false;
  for (let t = 0; t < 120 && !loaded; t += 2) {
    loaded = await page.evaluate(() => !!window.ReskinKit && window.ReskinKit.stats().objects > 60);
    if (!loaded) { if (t >= 10 && t % 8 === 2) await page.mouse.click(vp.width / 2, vp.height / 2); await page.waitForTimeout(2000); }
  }
  if (!loaded) errors.push('QA: no populated 3D scene after 120 s');
  return { page, errors };
}

async function play(file, label, browser) {
  const result = { file: path.resolve(file), label, bytes: fs.statSync(file).size, errors: [], views: {}, embedsRuntime: embedsRuntime(file) };
  for (const vp of viewports) {
    const { page, errors } = await openGame(browser, file, vp);
    await page.waitForTimeout(1500);
    const shots = [];
    const shot = async name => { const f = path.join(outDir, `${label}-${vp.name}-${name}.png`); await page.screenshot({ path: f }); shots.push(f); };
    await shot('loaded');
    // Budget numbers come from this fixed window: same camera in both builds, before any input.
    await page.evaluate(() => { window.__qa.perFrame.length = 0; });
    await page.waitForTimeout(2500);
    const fixed = await page.evaluate(averages);
    // Generic input: tap to start, then circle a drag where virtual joysticks usually sit
    // (fixed bottom-left, then floating mid-screen).
    for (const y of [0.6, 0.75]) { await page.mouse.click(vp.width / 2, vp.height * y); await page.waitForTimeout(800); }
    await page.evaluate(() => { window.__qa.perFrame.length = 0; window.ReskinKit && window.ReskinKit.stats(); });
    const moveFor = Math.max(2000, (seconds * 1000) / 2);
    const pads = [[vp.width * 0.2, vp.height * 0.86], [vp.width / 2, vp.height * 0.65]];
    const steps = 12;
    for (const [pi, [cx, cy]] of pads.entries()) {
      await page.mouse.move(cx, cy); await page.mouse.down();
      for (let i = 0; i < steps; i++) {
        const a = (i / steps) * Math.PI * 2;
        await page.mouse.move(cx + Math.sin(a) * 50, cy - Math.cos(a) * 50, { steps: 4 });
        await page.waitForTimeout(moveFor / steps / pads.length);
        if (pi === 0 && i === steps / 2) await shot('moving');
      }
      await page.mouse.up();
    }
    await page.waitForTimeout(1000);
    await shot('after');
    const moving = await page.evaluate(averages);
    const kit = await page.evaluate(() => (window.ReskinKit ? window.ReskinKit.stats() : null));
    result.views[vp.name] = { fixed, moving, kit, screenshots: shots };
    result.errors.push(...errors.map(e => `[${vp.name}] ${e}`));
    if (args.includes('--inventory') && vp.name === 'portrait') {
      const inv = await page.evaluate(() => window.ReskinKit.inventory());
      fs.writeFileSync(path.join(outDir, `${label}-inventory.json`), JSON.stringify(inv, null, 2));
      result.inventory = path.join(outDir, `${label}-inventory.json`);
    }
    await page.close();
  }
  return result;
}

// Fraction of pixels that differ between two images (downscaled), plus a diff picture:
// changed pixels magenta over a dimmed copy of the first image.
async function diffImages(page, a, b) {
  return page.evaluate(async ([ua, ub]) => {
    const load = src => new Promise((res, rej) => { const i = new Image(); i.onload = () => res(i); i.onerror = rej; i.src = src; });
    const [ia, ib] = await Promise.all([load(ua), load(ub)]);
    const s = Math.min(1, 480 / Math.max(ia.width, ia.height)), w = Math.round(ia.width * s), h = Math.round(ia.height * s);
    const px = img => { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); g.drawImage(img, 0, 0, w, h); return g.getImageData(0, 0, w, h); };
    const da = px(ia), db = px(ib), out = new ImageData(w, h);
    let changed = 0;
    for (let i = 0; i < da.data.length; i += 4) {
      const d = Math.abs(da.data[i] - db.data[i]) + Math.abs(da.data[i + 1] - db.data[i + 1]) + Math.abs(da.data[i + 2] - db.data[i + 2]);
      if (d > 60) { changed++; out.data[i] = 255; out.data[i + 1] = 0; out.data[i + 2] = 255; }
      else { const v = (da.data[i] + da.data[i + 1] + da.data[i + 2]) / 6; out.data[i] = out.data[i + 1] = out.data[i + 2] = v; }
      out.data[i + 3] = 255;
    }
    const c = document.createElement('canvas'); c.width = w; c.height = h; c.getContext('2d').putImageData(out, 0, 0);
    return { fraction: changed / (w * h), url: c.toDataURL('image/png') };
  }, [a, b]);
}

// Concept bases: the 3D scene alone (no 2D UI), at 2:3 and 3:2 so image models can edit them
// without padding or re-framing. Probes run on the portrait page.
const CLEAN_VIEWS = [{ name: 'portrait', width: 683, height: 1024 }, { name: 'landscape', width: 1024, height: 683 }];
async function cleanShots(file, label, browser, { views = CLEAN_VIEWS, probes = [] } = {}) {
  const shots = {}, probeResults = [];
  for (const vp of views) {
    const { page } = await openGame(browser, file, vp);
    for (const y of [0.6, 0.75]) { await page.mouse.click(vp.width / 2, vp.height * y); await page.waitForTimeout(800); }
    await page.waitForTimeout(2000);
    const url = await page.evaluate(() => window.ReskinKit.snapshot());
    if (!url) { console.error(`clean ${vp.name}: no 3D frame captured`); await page.close(); continue; }
    const f = path.join(outDir, `${label}-${vp.name}-clean.png`); saveDataUrl(url, f); shots[vp.name] = f;
    if (vp.name === 'portrait') {
      for (const [n, hex] of probes.entries()) {
        // Base snapshot, paint, snapshot and restore in one task: both images show the same instant
        // (no animation noise), and the game never renders the magenta frame itself.
        const r = await page.evaluate(h => {
          const K = window.ReskinKit, saved = [], base = K.snapshot();
          K.scenes.forEach(s => s.traverse(o => {
            if (!o.material) return;
            (Array.isArray(o.material) ? o.material : [o.material]).forEach(m => {
              if (m && m.color && '#' + m.color.getHexString() === h && !saved.some(x => x[0] === m)) { saved.push([m, m.color.getHex()]); m.color.setHex(0xff00ff); }
            });
          }));
          const shot = saved.length ? K.snapshot() : null;
          saved.forEach(([m, v]) => m.color.setHex(v));
          return { materials: saved.length, shot, base };
        }, hex.toLowerCase());
        const entry = { color: hex, materials: r.materials, visibleFraction: 0, file: null };
        if (r.shot) {
          entry.file = path.join(outDir, `probe-${n}-${hex.replace('#', '')}.png`);
          saveDataUrl(r.shot, entry.file);
          entry.visibleFraction = +(await diffImages(page, r.base, r.shot)).fraction.toFixed(4);
        }
        probeResults.push(entry);
      }
    }
    await page.close();
  }
  return { shots, probes: probeResults };
}

async function compareSheet(browser, concept, shot, out) {
  const page = await browser.newPage({ viewport: { width: 400, height: 300 } });
  const toUrl = f => `data:image/png;base64,${fs.readFileSync(f).toString('base64')}`;
  const png = await page.evaluate(async ([a, b]) => {
    const load = src => new Promise((res, rej) => { const i = new Image(); i.onload = () => res(i); i.onerror = rej; i.src = src; });
    const [ia, ib] = await Promise.all([load(a), load(b)]);
    const h = 720, wa = Math.round(ia.width * h / ia.height), wb = Math.round(ib.width * h / ib.height);
    const c = document.createElement('canvas'); c.width = wa + wb + 16; c.height = h + 30;
    const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height);
    g.drawImage(ia, 0, 0, wa, h); g.drawImage(ib, wa + 16, 0, wb, h);
    g.fillStyle = '#222'; g.font = '18px sans-serif'; g.fillText('concept', 8, h + 22); g.fillText('in game', wa + 24, h + 22);
    return c.toDataURL('image/png');
  }, [toUrl(concept), toUrl(shot)]);
  saveDataUrl(png, out);
  await page.close();
}

const browser = await launch();
try {
  const label = opt('--label', args.includes('--inventory') && !opt('--original') ? 'source' : 'reskin');
  const probes = (opt('--probe') || '').split(',').map(s => s.trim()).filter(Boolean);
  const report = { target: await play(target, label, browser) };
  if (opt('--original')) report.original = await play(opt('--original'), 'original', browser);
  const wantClean = args.includes('--clean') || probes.length || opt('--original');
  if (wantClean) {
    const c = await cleanShots(target, label, browser, { probes, views: args.includes('--clean') ? CLEAN_VIEWS : CLEAN_VIEWS.slice(0, 1) });
    report.target.clean = c.shots;
    if (probes.length) report.probes = c.probes;
  }
  const checks = [];
  const check = (name, ok, detail, warnOnly = false) => checks.push({ name, ok, detail, ...(warnOnly ? { warnOnly: true } : {}) });
  const t = report.target, o = report.original;
  const portrait = r => r.views.portrait;
  check('page runs', portrait(t).fixed.frames + portrait(t).moving.frames > 30, `${portrait(t).fixed.frames + portrait(t).moving.frames} rendered frames sampled`);
  const known = new Set((o?.errors || []).map(e => e.replace(/^\[\w+\] /, '')));
  const fresh = t.errors.filter(e => !known.has(e.replace(/^\[\w+\] /, '')));
  check('no new console errors', fresh.length === 0, fresh.slice(0, 10).join(' | ') || 'none');
  const kit = portrait(t).kit;
  if (kit) {
    const origSkinned = o ? portrait(o).kit?.skinned || 0 : kit.skinned;
    check('characters present', !origSkinned || kit.skinned > 0, `${kit.skinned} skinned meshes (original ${origSkinned})`);
    check('characters animate', !kit.skinned || kit.animating > 0, `${kit.animating} of ${kit.skinned} skinned meshes moved`);
    check('runtime warnings', kit.warnings.length === 0, kit.warnings.join(' | ') || 'none');
  }
  if (o) {
    const growth = t.bytes / o.bytes - 1;
    check('file size within +10%', growth <= 0.10, `${(growth * 100).toFixed(1)}%`);
    for (const vp of viewports) {
      // Budgets use the fixed pre-input window; the moving numbers depend on where play wandered.
      const a = t.views[vp.name].fixed, b = o.views[vp.name].fixed;
      if (!b.drawCalls) continue;
      const dc = a.drawCalls / b.drawCalls - 1, tr = b.triangles ? a.triangles / b.triangles - 1 : 0;
      check(`${vp.name} draw calls within +20%`, a.frames > 0 && dc <= 0.20, `${b.drawCalls} -> ${a.drawCalls} (${(dc * 100).toFixed(0)}%, fixed view)`);
      check(`${vp.name} triangles within +20%`, a.frames > 0 && tr <= 0.20, `${b.triangles} -> ${a.triangles} (${(tr * 100).toFixed(0)}%, fixed view)`);
    }
    // A reskin whose rules hit meshes the player never sees still "applies"; only pixels prove it.
    const oc = await cleanShots(o.file, 'original', browser, { views: CLEAN_VIEWS.slice(0, 1) });
    if (t.clean?.portrait && oc.shots.portrait) {
      const page = await browser.newPage();
      const toUrl = f => `data:image/png;base64,${fs.readFileSync(f).toString('base64')}`;
      const d = await diffImages(page, toUrl(oc.shots.portrait), toUrl(t.clean.portrait));
      await page.close();
      report.visibleChange = { fraction: +d.fraction.toFixed(4), diff: path.join(outDir, 'visible-change.png') };
      saveDataUrl(d.url, report.visibleChange.diff);
      check('visible change from original', d.fraction >= MIN_VISIBLE_CHANGE, `${(d.fraction * 100).toFixed(1)}% of the 3D view changed (minimum ${(MIN_VISIBLE_CHANGE * 100).toFixed(0)}%), see visible-change.png`, true);
    } else check('visible change from original', false, 'clean shots missing; cannot compare', true);
  }
  if (opt('--concept')) {
    for (const vp of viewports) {
      const out = path.join(outDir, `compare-${vp.name}.png`);
      await compareSheet(browser, opt('--concept'), t.views[vp.name].screenshots[1], out);
      report.compare = [...(report.compare || []), out];
    }
  }
  report.checks = checks;
  report.passed = checks.every(c => c.ok || c.warnOnly);
  report.warnings = checks.filter(c => !c.ok && c.warnOnly).map(c => c.name);
  fs.writeFileSync(path.join(outDir, 'qa-report.json'), JSON.stringify(report, null, 2));
  for (const c of checks) console.log(`${c.ok ? 'PASS' : c.warnOnly ? 'WARN' : 'FAIL'}  ${c.name}: ${c.detail}`);
  for (const p of report.probes || []) console.log(`probe ${p.color}: ${p.materials} material(s), ${(p.visibleFraction * 100).toFixed(1)}% of the view${p.materials && p.visibleFraction < 0.005 ? '  <- not visible in this view: off-screen here, or drawn without its material colour' : ''}${p.file ? '  ' + p.file : ''}`);
  if (report.target.inventory) console.log(`inventory: ${report.target.inventory}`);
  if (report.target.clean) console.log(`clean shots: ${Object.values(report.target.clean).join(', ') || 'none (see errors above)'}`);
  console.log(`report: ${path.join(outDir, 'qa-report.json')}`);
  process.exit(report.passed ? 0 : 1);
} finally {
  await browser.close();
}
