#!/usr/bin/env node
// Build a reskinned copy of a single-file game. Dependency-free: the skill copies this file to
// reskin/vN/build.cjs so the version can be rebuilt without the skill installed.
//   node build.cjs [reskin.json]
// reskin.json (paths relative to that file):
// {
//   "source": "../../Game.html",
//   "output": "../../reskin_v1_Game.html",
//   "inject": [
//     { "before": "first-script", "files": ["runtime/reskin-runtime.js"] },
//     { "before": "<script>/* toon.js */", "files": ["hooks/environment.js"] }
//   ],
//   "swaps": [ { "sha256": "<payload hash from asset-map.json>", "file": "characters/hero.glb", "note": "boy -> knight" } ],
//   "budget": { "maxGrowth": 0.10 }
// }
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const vm = require('node:vm');

const configPath = path.resolve(process.argv[2] || path.join(__dirname, 'reskin.json'));
const dir = path.dirname(configPath);
const cfg = JSON.parse(fs.readFileSync(configPath, 'utf8'));
const at = p => path.resolve(dir, p);
const sha256 = v => crypto.createHash('sha256').update(v).digest('hex');
const fail = msg => { console.error(`BUILD FAILED: ${msg}`); process.exit(1); };

const B64 = new Uint8Array(128);
for (const c of 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/=') B64[c.charCodeAt(0)] = 1;
function payloads(html) {
  const out = [];
  let pos = 0;
  for (;;) {
    const i = html.indexOf(';base64,', pos);
    if (i < 0) break;
    const head = html.lastIndexOf('data:', i);
    let end = i + 8;
    while (end < html.length && html.charCodeAt(end) < 128 && B64[html.charCodeAt(end)]) end++;
    if (head >= 0 && i - head < 80) out.push({ mime: html.slice(head + 5, i), start: i + 8, end });
    pos = end;
  }
  return out;
}
// Code with every large base64 payload replaced by a token: equal masks mean equal code.
function mask(html) {
  let last = 0, s = '';
  for (const p of payloads(html)) {
    if (p.end - p.start < 256) continue;
    s += html.slice(last, p.start) + '<B64>';
    last = p.end;
  }
  return s + html.slice(last);
}

const sourcePath = at(cfg.source);
const outputPath = at(cfg.output);
if (sourcePath === outputPath) fail('output must not overwrite the source');
const original = fs.readFileSync(sourcePath, 'utf8');
let html = original;

// 1. Swap embedded assets by payload hash, every occurrence (some builds embed the page twice).
const swapReport = [];
if (cfg.swaps && cfg.swaps.length) {
  const wanted = new Map(cfg.swaps.map(s => [s.sha256, s]));
  const hits = new Map();
  let out = '', last = 0;
  for (const p of payloads(html)) {
    const hash = sha256(html.slice(p.start, p.end));
    const swap = wanted.get(hash);
    if (!swap) continue;
    const replacement = fs.readFileSync(at(swap.file)).toString('base64');
    out += html.slice(last, p.start) + replacement;
    last = p.end;
    hits.set(hash, (hits.get(hash) || 0) + 1);
  }
  html = out + html.slice(last);
  for (const s of cfg.swaps) {
    const n = hits.get(s.sha256) || 0;
    if (!n) fail(`asset ${s.sha256.slice(0, 12)} (${s.file}) not found in source`);
    swapReport.push({ file: s.file, sha256: s.sha256, occurrences: n, bytes: fs.statSync(at(s.file)).size, note: s.note || '' });
  }
}

// 2. Inject hook scripts, each wrapped so the check below can take them out again.
const injected = [];
for (const block of cfg.inject || []) {
  const scripts = block.files.map(f => {
    const source = fs.readFileSync(at(f), 'utf8');
    try { new vm.Script(source, { filename: f }); } catch (e) { fail(`${f}: ${e.message}`); }
    if (/<\/script/i.test(source)) fail(`${f} contains </script>`);
    injected.push(f);
    return `<script data-reskin="${path.basename(f)}">\n${source}\n</script>\n`;
  }).join('');
  let index;
  if (block.before === 'first-script') index = html.indexOf('<script');
  else {
    index = html.indexOf(block.before);
    if (index < 0) fail(`inject marker not found: ${block.before}`);
    if (html.indexOf(block.before, index + 1) >= 0) fail(`inject marker is not unique: ${block.before}`);
  }
  if (index < 0) fail('no <script> tag in source');
  html = html.slice(0, index) + scripts + html.slice(index);
}

// 3. Same code as the source, ignoring asset payloads and the injected hooks.
const stripped = html.replace(/<script data-reskin="[^"]*">[\s\S]*?<\/script>\n/g, '');
const codeUnchanged = sha256(mask(stripped)) === sha256(mask(original));
if (!codeUnchanged) fail('game code differs from the source after removing hooks and payloads');

fs.writeFileSync(outputPath, html);
const growth = Buffer.byteLength(html) / Buffer.byteLength(original) - 1;
const maxGrowth = (cfg.budget && cfg.budget.maxGrowth) ?? 0.10;
const report = {
  built: new Date().toISOString(),
  source: path.relative(dir, sourcePath), output: path.relative(dir, outputPath),
  sourceBytes: Buffer.byteLength(original), outputBytes: Buffer.byteLength(html),
  growth: +growth.toFixed(4), maxGrowth, withinBudget: growth <= maxGrowth,
  sourceSha256: sha256(original), outputSha256: sha256(html),
  maskedCodeSha256: sha256(mask(original)), codeUnchanged,
  injected, swaps: swapReport,
};
fs.writeFileSync(path.join(dir, 'build-report.json'), JSON.stringify(report, null, 2));
console.log(JSON.stringify(report, null, 2));
if (!report.withinBudget) { console.error(`WARNING: output grew ${(growth * 100).toFixed(1)}%, budget ${(maxGrowth * 100).toFixed(0)}%`); process.exit(3); }
