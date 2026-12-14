#!/usr/bin/env node
// Build a trimmed animation GLB that the game loads under the clip names it already asks for.
//   node anim-pack.mjs list <src.glb>
//   node anim-pack.mjs build <src.glb> <out.glb> --keep "Idle,Walking,Zombie_Run=Running"
//        [--target skin.glb] [--strip-meshes] [--clip new-clip.json ...]
// "A=B" keeps source clip A and stores it as B, so the game's code finds it by its old name.
// --target drops tracks for bones the target skin lacks (three.js warns on every such track).
// --clip adds a hand-keyed clip; format in references/character-pipeline.md.
import fs from 'node:fs';
import { prune, resample } from '@gltf-transform/functions';
import { io } from './lib/io.mjs';
import { quatFromEulerDeg, quatMul } from './lib/math.mjs';
import { parseGlbJson } from './lib/glb-info.mjs';

const [cmd, src, ...rest] = process.argv.slice(2);
const opts = name => rest.flatMap((a, i) => (a === name ? [rest[i + 1]] : []));
const flag = name => rest.includes(name);

function sampleQuat(input, output, t) {
  // Linear lookup of a quaternion track at time t (enough for picking a base pose).
  const times = input.getArray(), vals = output.getArray();
  let i = 0;
  while (i < times.length - 1 && times[i + 1] <= t) i++;
  return Array.from(vals.slice(i * 4, i * 4 + 4));
}

function addClip(doc, spec, buffer) {
  const root = doc.getRoot();
  const nodeByName = n => root.listNodes().find(x => x.getName() === n);
  const base = spec.base ? root.listAnimations().find(a => a.getName() === spec.base) : null;
  if (spec.base && !base) throw new Error(`Base clip not found: ${spec.base}`);
  const anim = doc.createAnimation(spec.name);
  const keyed = new Set((spec.keys || []).map(k => `${k.bone}:${k.rotation ? 'rotation' : 'translation'}`));
  const acc = (type, arr) => doc.createAccessor().setType(type).setArray(arr).setBuffer(buffer);

  // Copy the base clip's tracks for every bone the spec does not key itself, cut to the clip length.
  const duration = spec.duration ?? Math.max(0, ...(spec.keys || []).flatMap(k => k.times));
  if (base) {
    for (const ch of base.listChannels()) {
      const node = ch.getTargetNode();
      if (keyed.has(`${node.getName()}:${ch.getTargetPath()}`)) continue;
      const s = ch.getSampler();
      const times = s.getInput().getArray();
      let n = times.findIndex(t => t > duration + 1e-4);
      if (n < 0) n = times.length;
      n = Math.max(1, n);
      const width = s.getOutput().getElementSize() * (s.getInterpolation() === 'CUBICSPLINE' ? 3 : 1);
      const sampler = doc.createAnimationSampler().setInterpolation(s.getInterpolation())
        .setInput(acc('SCALAR', times.slice(0, n)))
        .setOutput(acc(s.getOutput().getType(), s.getOutput().getArray().slice(0, n * width)));
      anim.addSampler(sampler).addChannel(doc.createAnimationChannel().setTargetNode(node).setTargetPath(ch.getTargetPath()).setSampler(sampler));
    }
  }

  for (const k of spec.keys || []) {
    const node = nodeByName(k.bone);
    if (!node) throw new Error(`Bone not found: ${k.bone}`);
    const times = new Float32Array(k.times);
    let path, values;
    if (k.rotation) {
      // Deltas in degrees on top of the bone's pose: the base clip's pose at t=0, else its rest pose.
      const baseCh = base?.listChannels().find(c => c.getTargetNode() === node && c.getTargetPath() === 'rotation');
      const rest = baseCh ? sampleQuat(baseCh.getSampler().getInput(), baseCh.getSampler().getOutput(), 0) : node.getRotation();
      values = new Float32Array(k.rotation.flatMap(d => quatMul(rest, quatFromEulerDeg(d))));
      path = 'rotation';
    } else if (k.translation) {
      const rest = node.getTranslation();
      values = new Float32Array(k.translation.flatMap(d => [rest[0] + d[0], rest[1] + d[1], rest[2] + d[2]]));
      path = 'translation';
    } else throw new Error(`Key for ${k.bone} needs rotation or translation`);
    const sampler = doc.createAnimationSampler().setInterpolation('LINEAR')
      .setInput(acc('SCALAR', times)).setOutput(acc(path === 'rotation' ? 'VEC4' : 'VEC3', values));
    anim.addSampler(sampler).addChannel(doc.createAnimationChannel().setTargetNode(node).setTargetPath(path).setSampler(sampler));
  }
  return anim;
}

async function build(out) {
  const doc = await io.read(src);
  const root = doc.getRoot();
  const buffer = root.listBuffers()[0];
  const wanted = new Map();
  for (const item of opts('--keep').join(',').split(',').map(s => s.trim()).filter(Boolean)) {
    const [from, to] = item.split('=').map(s => s.trim());
    wanted.set(from, to || from);
  }
  const log = [];

  // Hand-keyed clips may build on source clips that are not kept, so add them first.
  for (const file of opts('--clip')) {
    const spec = JSON.parse(fs.readFileSync(file, 'utf8'));
    addClip(doc, spec, buffer);
    wanted.set(spec.name, spec.name);
    log.push(`authored clip ${spec.name}${spec.base ? ` (from ${spec.base})` : ''}`);
  }

  const available = root.listAnimations().map(a => a.getName());
  for (const from of wanted.keys()) if (!available.includes(from)) throw new Error(`Clip not in source: ${from}`);
  const targets = [...wanted.values()];
  if (new Set(targets).size !== targets.length) throw new Error('Two clips would get the same name');
  for (const a of root.listAnimations()) {
    // Dispose samplers too: an orphaned sampler still holds its accessors, and prune keeps them.
    if (!wanted.has(a.getName())) { a.listSamplers().forEach(s => s.dispose()); a.dispose(); continue; }
    const to = wanted.get(a.getName());
    if (to !== a.getName()) log.push(`clip ${a.getName()} -> ${to}`);
    a.setName(to);
  }

  const targetFile = opts('--target')[0];
  if (targetFile) {
    const j = parseGlbJson(fs.readFileSync(targetFile));
    const names = new Set((j.nodes || []).map(n => n.name));
    let dropped = 0;
    for (const a of root.listAnimations()) for (const ch of a.listChannels()) {
      if (!names.has(ch.getTargetNode()?.getName())) { ch.getSampler()?.dispose(); ch.dispose(); dropped++; }
    }
    log.push(`dropped ${dropped} tracks for bones missing from ${targetFile}`);
  }

  if (flag('--strip-meshes')) {
    for (const n of root.listNodes()) if (n.getMesh()) n.setMesh(null);
    log.push('stripped meshes (skeleton and clips only)');
  }
  // resample() drops keyframes that linear interpolation already reproduces.
  await doc.transform(resample(), prune({ keepLeaves: true }));
  await io.write(out, doc);
  log.push(`wrote ${out} ${(fs.statSync(src).size / 1024).toFixed(0)}KB -> ${(fs.statSync(out).size / 1024).toFixed(0)}KB, clips: ${root.listAnimations().map(a => a.getName()).join(', ')}`);
  console.log(log.join('\n'));
}

try {
  if (cmd === 'list' && src) {
    const doc = await io.read(src);
    for (const a of doc.getRoot().listAnimations()) {
      const dur = Math.max(0, ...a.listSamplers().map(s => s.getInput().getMax([])[0] || 0));
      console.log(`${a.getName().padEnd(44)} ${dur.toFixed(2)}s  ${a.listChannels().length} tracks`);
    }
  } else if (cmd === 'build' && src && rest[0] && !rest[0].startsWith('--')) {
    await build(rest[0]);
  } else {
    console.error('Usage: anim-pack.mjs list <src.glb> | build <src.glb> <out.glb> --keep "A,B=C" [--target skin.glb] [--strip-meshes] [--clip spec.json]');
    process.exit(2);
  }
} catch (e) {
  console.error(e.stack || e.message);
  process.exit(1);
}
