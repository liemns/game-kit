#!/usr/bin/env node
// Inspect or restyle a rigged character GLB without touching its rig.
//   node glb-edit.mjs inspect <in.glb> [--json out.json]
//   node glb-edit.mjs apply <in.glb> <spec.json> <out.glb>
// The spec format is documented in references/character-pipeline.md.
import fs from 'node:fs';
import path from 'node:path';
import { prune } from '@gltf-transform/functions';
import { io } from './lib/io.mjs';
import { SHAPES } from './lib/primitives.mjs';
import { compose, decompose, hexToLinear, invert, linearToHex, multiply, quatFromEulerDeg } from './lib/math.mjs';

const [cmd, input, ...rest] = process.argv.slice(2);

function jointNodes(doc) {
  const set = new Set();
  for (const skin of doc.getRoot().listSkins()) for (const j of skin.listJoints()) set.add(j);
  return set;
}

async function inspect(file) {
  const doc = await io.read(file);
  const root = doc.getRoot();
  const joints = jointNodes(doc);
  const mats = root.listMaterials().map(m => ({
    name: m.getName(),
    color: linearToHex(m.getBaseColorFactor()),
    alpha: +m.getBaseColorFactor()[3].toFixed(2),
    roughness: m.getRoughnessFactor(), metalness: m.getMetallicFactor(),
    textured: !!m.getBaseColorTexture(),
  }));
  const meshes = [];
  let min = [Infinity, Infinity, Infinity], max = [-Infinity, -Infinity, -Infinity];
  for (const node of root.listNodes()) {
    const mesh = node.getMesh();
    if (!mesh) continue;
    const world = node.getWorldMatrix();
    for (const p of mesh.listPrimitives()) {
      const pos = p.getAttribute('POSITION');
      // Skinned vertices are already in model space; rigid ones follow their node.
      const skinned = !!p.getAttribute('JOINTS_0');
      for (const [corner] of [[pos.getMin([])], [pos.getMax([])]]) {
        const v = skinned ? corner : transformPoint(world, corner);
        for (let k = 0; k < 3; k++) { min[k] = Math.min(min[k], v[k]); max[k] = Math.max(max[k], v[k]); }
      }
      meshes.push({ node: node.getName(), mesh: mesh.getName(), material: p.getMaterial()?.getName() ?? null,
        skinned, hasUV: !!p.getAttribute('TEXCOORD_0'), vertices: pos.getCount() });
    }
  }
  const bones = [...joints].map(j => {
    const w = j.getWorldMatrix();
    return { name: j.getName(), world: [w[12], w[13], w[14]].map(n => +n.toFixed(4)), parent: j.getParentNode()?.getName() ?? null };
  });
  const result = {
    file: path.resolve(file),
    boundsBindPose: { min: min.map(n => +n.toFixed(4)), max: max.map(n => +n.toFixed(4)), height: +(max[1] - min[1]).toFixed(4) },
    materials: mats, meshes, bones,
    animations: root.listAnimations().map(a => a.getName()),
  };
  return result;
}

function transformPoint(m, [x, y, z]) {
  return [m[0] * x + m[4] * y + m[8] * z + m[12], m[1] * x + m[5] * y + m[9] * z + m[13], m[2] * x + m[6] * y + m[10] * z + m[14]];
}

function transformDir(m, [x, y, z]) {
  // Normals: rotation-and-scale part only (accessories use uniform or near-uniform scale).
  return [m[0] * x + m[4] * y + m[8] * z, m[1] * x + m[5] * y + m[9] * z, m[2] * x + m[6] * y + m[10] * z];
}

function setMaterial(m, spec) {
  if (spec.color) {
    const a = spec.opacity ?? m.getBaseColorFactor()[3];
    m.setBaseColorFactor([...hexToLinear(spec.color), a]);
  } else if (spec.opacity !== undefined) {
    const f = m.getBaseColorFactor(); m.setBaseColorFactor([f[0], f[1], f[2], spec.opacity]);
  }
  if (spec.opacity !== undefined && spec.opacity < 1) m.setAlphaMode('BLEND');
  if (spec.roughness !== undefined) m.setRoughnessFactor(spec.roughness);
  if (spec.metalness !== undefined) m.setMetallicFactor(spec.metalness);
  if (spec.emissive) m.setEmissiveFactor(hexToLinear(spec.emissive));
  if (spec.name) m.setName(spec.name);
}

async function apply(file, specFile, out) {
  const spec = JSON.parse(fs.readFileSync(specFile, 'utf8'));
  const doc = await io.read(file);
  const root = doc.getRoot();
  const log = [];
  const nodeByName = name => root.listNodes().find(n => n.getName() === name);
  const matByName = name => root.listMaterials().find(m => m.getName() === name);

  // 1. Material colours and finish.
  for (const [name, m] of Object.entries(spec.materials || {})) {
    const mat = matByName(name);
    if (!mat) { log.push(`WARN material not found: ${name}`); continue; }
    setMaterial(mat, m);
    log.push(`material ${name} <- ${JSON.stringify(m)}`);
  }

  // 2. Remove parts, by node/mesh name or by material.
  const remove = spec.remove || {};
  for (const node of root.listNodes()) {
    const mesh = node.getMesh();
    if (!mesh) continue;
    if ((remove.nodes || []).includes(node.getName()) || (remove.meshes || []).includes(mesh.getName())) {
      node.setMesh(null); log.push(`removed mesh on node ${node.getName()}`); continue;
    }
    for (const p of mesh.listPrimitives()) {
      if ((remove.materials || []).includes(p.getMaterial()?.getName())) { p.dispose(); log.push(`removed ${mesh.getName()} part using ${remove.materials}`); }
    }
    // glTF requires at least one primitive per mesh: detach meshes that lost them all.
    if (!mesh.listPrimitives().length) { node.setMesh(null); log.push(`removed empty mesh on node ${node.getName()}`); }
  }

  // 3. Bone scale in the bind pose; children inherit it.
  for (const [bone, s] of Object.entries(spec.boneScale || {})) {
    const node = nodeByName(bone);
    if (!node) { log.push(`WARN bone not found: ${bone}`); continue; }
    const k = Array.isArray(s) ? s : [s, s, s];
    if (k.some(v => v < 0.8 || v > 1.2)) log.push(`WARN boneScale ${bone} ${k} is outside the agreed ±20%`);
    const cur = node.getScale();
    node.setScale([cur[0] * k[0], cur[1] * k[1], cur[2] * k[2]]);
    const scaled = root.listAnimations().some(a => a.listChannels().some(c => c.getTargetNode() === node && c.getTargetPath() === 'scale'));
    log.push(`boneScale ${bone} x${k.join(',')}${scaled ? ' WARN: an animation in this file keys this bone\'s scale and will override it' : ''}`);
  }

  // 4. Accessories that follow one bone. position/rotation are in model space at the bind pose
  //    (read bone positions with `inspect`), so the numbers match what a render shows.
  //    Default "skinned": every vertex weighted 1.0 to the bone, so the accessory is an ordinary
  //    skinned part of the character. Games that bake library characters into one vertex-coloured
  //    mesh (Skyforge's LibrarySkinMerged) skip the bake when any part is not skinned.
  //    "rigid": a plain mesh node parented to the bone.
  const buffer = root.listBuffers()[0] || doc.createBuffer();
  const skin = root.listSkins()[0];
  const skinnedHost = root.listNodes().find(n => n.getSkin() && n.getMesh());
  for (const acc of spec.accessories || []) {
    const make = SHAPES[acc.shape];
    if (!make) throw new Error(`Unknown shape ${acc.shape}; use ${Object.keys(SHAPES).join(', ')}`);
    const bone = nodeByName(acc.bone);
    if (!bone) throw new Error(`Bone not found: ${acc.bone}`);
    const g = make(acc.params || [], acc.segments || 16);
    const mat = acc.material && matByName(acc.material) ? matByName(acc.material) : doc.createMaterial(`acc_${acc.name}`);
    if (!acc.material || !matByName(acc.material)) setMaterial(mat, { roughness: 0.8, metalness: 0, ...acc, name: `acc_${acc.name}` });
    const desired = compose(acc.position || [0, 0, 0], quatFromEulerDeg(acc.rotation || [0, 0, 0]), acc.scale || [1, 1, 1]);
    const jointIndex = skin ? skin.listJoints().indexOf(bone) : -1;
    const mode = acc.mode || (jointIndex >= 0 && skinnedHost ? 'skinned' : 'rigid');
    const vec3 = arr => doc.createAccessor().setType('VEC3').setArray(new Float32Array(arr)).setBuffer(buffer);
    const prim = doc.createPrimitive()
      .setIndices(doc.createAccessor().setType('SCALAR').setArray(new Uint16Array(g.indices)).setBuffer(buffer))
      .setMaterial(mat);
    const node = doc.createNode(`acc_${acc.name}`);
    if (mode === 'skinned') {
      if (jointIndex < 0) throw new Error(`${acc.bone} is not a joint of the skin; use "mode": "rigid"`);
      // Skinning maps a vertex v to jointWorld * inverseBind * v, so bake the inverse of that
      // product into the vertices to land them at the desired bind-pose position.
      const ibm = skin.getInverseBindMatrices().getElement(jointIndex, []);
      const toRaw = multiply(invert(multiply(bone.getWorldMatrix(), ibm)), desired);
      const pos = [], nor = [];
      for (let i = 0; i < g.positions.length; i += 3) {
        pos.push(...transformPoint(toRaw, g.positions.slice(i, i + 3)));
        const n = transformDir(toRaw, g.normals.slice(i, i + 3));
        const len = Math.hypot(...n) || 1;
        nor.push(n[0] / len, n[1] / len, n[2] / len);
      }
      const count = pos.length / 3;
      const joints = new Uint16Array(count * 4), weights = new Float32Array(count * 4);
      for (let i = 0; i < count; i++) { joints[i * 4] = jointIndex; weights[i * 4] = 1; }
      prim.setAttribute('POSITION', vec3(pos)).setAttribute('NORMAL', vec3(nor))
        .setAttribute('JOINTS_0', doc.createAccessor().setType('VEC4').setArray(joints).setBuffer(buffer))
        .setAttribute('WEIGHTS_0', doc.createAccessor().setType('VEC4').setArray(weights).setBuffer(buffer));
      // Sit beside an existing skinned part so loaders bind it the same way.
      node.setSkin(skin).setTranslation(skinnedHost.getTranslation()).setRotation(skinnedHost.getRotation()).setScale(skinnedHost.getScale());
      const parent = skinnedHost.getParentNode();
      if (parent) parent.addChild(node);
      else root.listScenes()[0].addChild(node);
    } else {
      prim.setAttribute('POSITION', vec3(g.positions)).setAttribute('NORMAL', vec3(g.normals));
      const local = decompose(multiply(invert(bone.getWorldMatrix()), desired));
      node.setTranslation(local.t).setRotation(local.q).setScale(local.s);
      bone.addChild(node);
    }
    node.setMesh(doc.createMesh(`acc_${acc.name}`).addPrimitive(prim));
    log.push(`accessory ${acc.name} (${acc.shape}, ${mode}) on ${acc.bone}`);
  }

  // 5. Base colour textures for parts that have UVs.
  for (const t of spec.textures || []) {
    const mat = matByName(t.material);
    if (!mat) { log.push(`WARN material not found: ${t.material}`); continue; }
    const usesUV = root.listMeshes().some(m => m.listPrimitives().some(p => p.getMaterial() === mat && p.getAttribute('TEXCOORD_0')));
    if (!usesUV) { log.push(`WARN ${t.material} has no UVs; texture skipped`); continue; }
    const tex = doc.createTexture(`tex_${t.material}`).setImage(fs.readFileSync(t.image)).setMimeType('image/png');
    mat.setBaseColorTexture(tex);
    if (!t.keepColor) mat.setBaseColorFactor([1, 1, 1, mat.getBaseColorFactor()[3]]);
    log.push(`texture ${path.basename(t.image)} -> ${t.material}`);
  }

  await doc.transform(prune());
  await io.write(out, doc);
  const before = fs.statSync(file).size, after = fs.statSync(out).size;
  log.push(`wrote ${out} (${(before / 1024).toFixed(0)}KB -> ${(after / 1024).toFixed(0)}KB)`);
  console.log(log.join('\n'));
}

try {
  if (cmd === 'inspect' && input) {
    const r = await inspect(input);
    const i = rest.indexOf('--json');
    if (i >= 0) fs.writeFileSync(rest[i + 1], JSON.stringify(r, null, 2));
    console.log(`Bounds (bind pose): ${JSON.stringify(r.boundsBindPose)}`);
    console.log('Materials:'); for (const m of r.materials) console.log(`  ${m.name.padEnd(28)} ${m.color} a=${m.alpha} r=${m.roughness} m=${m.metalness}${m.textured ? ' textured' : ''}`);
    console.log('Meshes:'); for (const m of r.meshes) console.log(`  ${m.node.padEnd(24)} mat=${m.material} ${m.skinned ? 'skinned' : 'rigid'}${m.hasUV ? ' uv' : ''} v=${m.vertices}`);
    console.log('Bones (model-space position):'); for (const b of r.bones) console.log(`  ${b.name.padEnd(20)} ${b.world.join(', ')}  <- ${b.parent}`);
    if (r.animations.length) console.log(`Animations: ${r.animations.join(', ')}`);
  } else if (cmd === 'apply' && input && rest.length >= 2) {
    await apply(input, rest[0], rest[1]);
  } else {
    console.error('Usage: glb-edit.mjs inspect <in.glb> [--json out.json] | apply <in.glb> <spec.json> <out.glb>');
    process.exit(2);
  }
} catch (e) {
  console.error(e.stack || e.message);
  process.exit(1);
}
