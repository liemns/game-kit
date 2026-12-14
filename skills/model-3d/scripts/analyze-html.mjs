#!/usr/bin/env node
// Profile a single-file Three.js game build: scripts, hook points and every embedded asset.
// Usage: node analyze-html.mjs <game.html> [--out asset-map.json] [--extract <dir>]
import fs from 'node:fs';
import path from 'node:path';
import { findDataUris, groupAssets, listScripts, maskPayloads, sha256 } from './lib/html-assets.mjs';
import { glbSummary } from './lib/glb-info.mjs';

const args = process.argv.slice(2);
const opt = name => { const i = args.indexOf(name); return i >= 0 ? args[i + 1] : null; };
const input = args.find(a => !a.startsWith('--') && a !== opt('--out') && a !== opt('--extract'));
if (!input) {
  console.error('Usage: node analyze-html.mjs <game.html> [--out asset-map.json] [--extract <dir>]');
  process.exit(2);
}

const html = fs.readFileSync(input, 'utf8');
const occurrences = findDataUris(html);
const assets = groupAssets(html, occurrences);
const firstOccurrence = new Map();
for (const o of occurrences) {
  const hash = sha256(html.slice(o.start, o.end));
  if (!firstOccurrence.has(hash)) firstOccurrence.set(hash, o);
}

const EXT = { 'model/gltf-binary': 'glb', 'image/png': 'png', 'image/webp': 'webp', 'image/jpeg': 'jpg', 'audio/mpeg': 'mp3', 'font/woff2': 'woff2', 'font/ttf': 'ttf' };
const extractDir = opt('--extract');
if (extractDir) fs.mkdirSync(extractDir, { recursive: true });

let index = 0;
for (const a of assets) {
  a.index = index++;
  const o = firstOccurrence.get(a.sha256);
  const needBytes = a.mime === 'model/gltf-binary' || (extractDir && /^image\//.test(a.mime));
  if (!needBytes) continue;
  const bytes = Buffer.from(html.slice(o.start, o.end), 'base64');
  a.bytes = bytes.length;
  if (a.mime === 'model/gltf-binary') {
    try {
      a.glb = glbSummary(bytes);
      const g = a.glb;
      const skinned = g.joints.length > 0;
      a.role = skinned && g.animations.length >= 8 ? 'animation-pack'
        : skinned && g.animations.length ? 'character-animated'
        : skinned ? 'character-skin' : 'prop';
    } catch (e) {
      a.glbError = e.message;
    }
  }
  if (extractDir && EXT[a.mime]) {
    const slug = (a.keys[0] || 'asset').replace(/[^\w.-]+/g, '_').slice(-60);
    a.file = path.join(extractDir, `${String(a.index).padStart(3, '0')}-${slug}.${EXT[a.mime]}`);
    fs.writeFileSync(a.file, bytes);
  }
}

const code = maskPayloads(html);
const count = re => (code.match(re) || []).length;
const sfHooks = [...new Set((code.match(/\bSF\.([A-Za-z_$][\w$]*)\s*=/g) || []).map(s => s.replace(/\s*=$/, '')))];
const geometryCalls = {};
for (const m of code.matchAll(/\b(\w+Geometry)\(/g)) geometryCalls[m[1]] = (geometryCalls[m[1]] || 0) + 1;
const models = assets.filter(a => a.mime === 'model/gltf-binary');
const byRole = role => models.filter(a => a.role === role).length;

const report = {
  file: path.resolve(input),
  bytes: Buffer.byteLength(html),
  sha256: sha256(html),
  title: (html.match(/<title>([\s\S]*?)<\/title>/) || [])[1]?.trim() || null,
  // Minified builds rename REVISION, so try the labels builds tend to leave behind.
  threeRevision: (code.match(/threeRevision\s*:\s*["'](\d+)/) || code.match(/Three\.js r(\d+)/i)
    || code.match(/\bREVISION\s*=\s*["'](\d+)["']/) || code.match(/__THREE__\s*=\s*["'](\d+)/) || [])[1] || null,
  hooks: {
    threeDevtools: code.includes('__THREE_DEVTOOLS__'),
    sfGlobal: /window\.SF\s*=/.test(code),
    sfHooks,
    phaser: count(/Phaser/g) > 0,
  },
  scripts: listScripts(html).map(s => ({ ...s, marker: s.marker.slice(0, 120) })),
  counts: {
    characterSkins: byRole('character-skin') + byRole('character-animated'),
    animationPacks: byRole('animation-pack'),
    propModels: byRole('prop'),
    images: assets.filter(a => /^image\//.test(a.mime)).length,
    audio: assets.filter(a => /^audio\//.test(a.mime)).length,
  },
  geometryCalls,
  assets,
};
// Environment style drives which adapter the skill uses.
report.environmentStyle = report.counts.propModels >= 8 ? 'glb-pack'
  : Object.values(geometryCalls).reduce((s, n) => s + n, 0) >= 20 ? 'procedural' : 'unknown';

const out = opt('--out');
if (out) fs.writeFileSync(out, JSON.stringify(report, null, 2));

console.log(`Title: ${report.title}`);
console.log(`Size: ${(report.bytes / 1048576).toFixed(1)} MB  three r${report.threeRevision}  devtools hook: ${report.hooks.threeDevtools}  SF hooks: ${sfHooks.join(', ') || 'none'}`);
console.log(`Environment style: ${report.environmentStyle}  counts: ${JSON.stringify(report.counts)}`);
console.log('Scripts:');
for (const s of report.scripts) console.log(`  @${s.offset} ${s.length} chars ${s.attrs || ''} ${s.label ? `/* ${s.label} */` : ''}`);
console.log('Models:');
for (const a of models) {
  const g = a.glb || {};
  console.log(`  #${a.index} ${a.role || 'error'} ${(a.bytes / 1024).toFixed(0)}KB x${a.occurrences} ${a.keys.join(' | ') || '(no key)'}` +
    (g.joints?.length ? `  rig=${g.rig}/${g.joints.length}` : '') +
    (g.animations?.length ? `  anims=${g.animations.length}` : '') +
    `  mats=${(g.materials || []).length} tris=${g.triangles ?? '?'}`);
}
if (out) console.log(`Asset map written to ${out}`);
