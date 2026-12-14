#!/usr/bin/env node
// Index the team's character library (skins and pets sharing one humanoid rig).
//   node library.mjs set-path <libraryDir>        remember the library folder in config.local.json
//   node library.mjs index [--path dir] [--out catalog.json]
//   node library.mjs api <http://localhost:PORT> [--out catalog.json]   read a running START_LOCAL server
//   node library.mjs fetch-base [--out file.glb]  download the public base character (81 animations)
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { glbSummary } from './lib/glb-info.mjs';

const SKILL_ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const CONFIG = path.join(SKILL_ROOT, 'config.local.json');
const PUBLIC_BASE = 'https://sgp1.digitaloceanspaces.com/gameflix/previews/character-library';
const CATEGORY_FOLDERS = { skins: 'character', pets: 'pet' };

const [cmd, ...rest] = process.argv.slice(2);
const opt = name => { const i = rest.indexOf(name); return i >= 0 ? rest[i + 1] : null; };
const readConfig = () => (fs.existsSync(CONFIG) ? JSON.parse(fs.readFileSync(CONFIG, 'utf8')) : {});
const writeConfig = c => fs.writeFileSync(CONFIG, JSON.stringify(c, null, 2));

function walk(dir, out = []) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    if (e.name === 'node_modules' || e.name.startsWith('.')) continue;
    const p = path.join(dir, e.name);
    if (e.isDirectory()) walk(p, out);
    else if (/\.glb$/i.test(e.name)) out.push(p);
  }
  return out;
}

function entryFor(file, root) {
  const rel = path.relative(root, file).split(path.sep);
  const catIndex = rel.findIndex(part => CATEGORY_FOLDERS[part.toLowerCase()]);
  const category = catIndex >= 0 ? CATEGORY_FOLDERS[rel[catIndex].toLowerCase()] : 'base';
  const collection = rel.length > 1 ? rel[rel.length - 2] : 'root';
  const name = path.basename(file, path.extname(file));
  const thumb = ['.png', '.webp', '.jpg'].map(x => file.replace(/\.glb$/i, x)).find(f => fs.existsSync(f)) || null;
  const s = glbSummary(fs.readFileSync(file));
  return {
    id: `${collection}.${name}`.toLowerCase().replace(/\s+/g, '_'),
    category, collection, name, file, thumbnail: thumb,
    rig: s.rig, joints: s.joints.length, materials: s.materials, meshes: s.meshes.map(m => m.name),
    animations: s.animations.map(a => a.name), triangles: s.triangles, bytes: s.bytes,
  };
}

function index(root, out) {
  if (!root || !fs.existsSync(root)) throw new Error(`Library folder not found: ${root}. Run: node library.mjs set-path <dir>`);
  const entries = [];
  for (const f of walk(root)) {
    try { entries.push(entryFor(f, root)); } catch (e) { console.error(`skip ${f}: ${e.message}`); }
  }
  const catalog = { root: path.resolve(root), generated: new Date().toISOString(), entries };
  fs.writeFileSync(out, JSON.stringify(catalog, null, 2));
  const by = {};
  for (const e of entries) by[e.category] = (by[e.category] || 0) + 1;
  console.log(`Indexed ${entries.length} GLB files ${JSON.stringify(by)} -> ${out}`);
  for (const e of entries) console.log(`  ${e.category.padEnd(9)} ${e.id.padEnd(40)} rig=${e.rig} anims=${e.animations.length} mats=${e.materials.join(',')}`);
}

async function download(url, file) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`${res.status} ${url}`);
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file, Buffer.from(await res.arrayBuffer()));
}

// START_LOCAL serves /api/categories and /api/library?category=<id>; items carry a path
// relative to the category folder (or a url).
async function fromApi(base, out) {
  base = base.replace(/\/$/, '');
  let categories = [{ id: 'character', folder: 'skins' }, { id: 'pet', folder: 'pets' }];
  try {
    const r = await fetch(`${base}/api/categories`);
    if (r.ok) { const j = await r.json(); categories = j.categories || j.items || j; }
  } catch { /* keep defaults */ }
  const cache = path.join(SKILL_ROOT, '.library-cache');
  for (const c of categories) {
    const r = await fetch(`${base}/api/library?category=${encodeURIComponent(c.id)}`);
    if (!r.ok) { console.error(`category ${c.id}: HTTP ${r.status}`); continue; }
    const j = await r.json();
    for (const item of j.items || j || []) {
      const rel = item.path || `${item.collection || 'misc'}/${item.name}.glb`;
      const url = item.url ? new URL(item.url, `${base}/`).href : `${base}/${c.folder}/${rel}`;
      const file = path.join(cache, c.folder, ...rel.split('/'));
      if (!fs.existsSync(file)) await download(url, file);
    }
  }
  index(cache, out);
}

try {
  if (cmd === 'set-path') {
    const dir = path.resolve(rest[0] || '');
    if (!fs.existsSync(dir)) throw new Error(`Not found: ${dir}`);
    writeConfig({ ...readConfig(), libraryPath: dir });
    console.log(`libraryPath = ${dir}`);
  } else if (cmd === 'index') {
    index(opt('--path') || readConfig().libraryPath, opt('--out') || 'catalog.json');
  } else if (cmd === 'api') {
    await fromApi(rest[0], opt('--out') || 'catalog.json');
  } else if (cmd === 'fetch-base') {
    const out = opt('--out') || path.join(SKILL_ROOT, '.library-cache', 'Character_default.glb');
    await download(`${PUBLIC_BASE}/assets/Character_default.glb`, out);
    const s = glbSummary(fs.readFileSync(out));
    console.log(`${out}: rig=${s.rig}/${s.joints.length} animations=${s.animations.length}`);
    console.log(s.animations.map(a => `${a.name}(${a.duration}s)`).join(', '));
  } else if (cmd === 'where') {
    console.log(readConfig().libraryPath || '(not set)');
  } else {
    console.error('Commands: set-path <dir> | where | index [--path dir] [--out f] | api <url> [--out f] | fetch-base [--out f]');
    process.exit(2);
  }
} catch (e) {
  console.error(e.message);
  process.exit(1);
}
