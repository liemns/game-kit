// Read the JSON chunk of a GLB without third-party dependencies.

const LIBRARY_RIG_JOINTS = ['Hip', 'Spine', 'Head', 'LeftUpLeg', 'RightUpLeg', 'LeftArm', 'RightArm'];

export function parseGlbJson(buf) {
  if (buf.length < 20 || buf.toString('latin1', 0, 4) !== 'glTF') throw new Error('Not a GLB file');
  const jsonLen = buf.readUInt32LE(12);
  if (buf.toString('latin1', 16, 20) !== 'JSON') throw new Error('First GLB chunk is not JSON');
  return JSON.parse(buf.toString('utf8', 20, 20 + jsonLen));
}

export function rigFamily(jointNames) {
  if (!jointNames.length) return 'none';
  return LIBRARY_RIG_JOINTS.every(n => jointNames.includes(n)) ? 'library-humanoid' : 'other';
}

export function glbSummary(buf) {
  const j = parseGlbJson(buf);
  const nodes = j.nodes || [];
  const skins = j.skins || [];
  const joints = skins.length ? skins[0].joints.map(i => nodes[i]?.name || `node${i}`) : [];
  const accessors = j.accessors || [];
  let triangles = 0;
  const meshes = (j.meshes || []).map(m => {
    const prims = m.primitives || [];
    for (const p of prims) {
      const count = p.indices !== undefined ? accessors[p.indices]?.count : accessors[p.attributes?.POSITION]?.count;
      if ((p.mode ?? 4) === 4) triangles += Math.floor((count || 0) / 3);
    }
    return {
      name: m.name || '',
      material: prims.map(p => j.materials?.[p.material]?.name ?? null),
      hasUV: prims.some(p => p.attributes && 'TEXCOORD_0' in p.attributes),
      skinned: prims.some(p => p.attributes && 'JOINTS_0' in p.attributes),
    };
  });
  const animations = (j.animations || []).map(a => {
    let duration = 0;
    for (const s of a.samplers || []) {
      const max = accessors[s.input]?.max?.[0];
      if (typeof max === 'number') duration = Math.max(duration, max);
    }
    return { name: a.name || '', duration: Math.round(duration * 100) / 100 };
  });
  return {
    bytes: buf.length,
    meshes,
    materials: (j.materials || []).map(m => m.name || ''),
    joints,
    rig: rigFamily(joints),
    animations,
    images: (j.images || []).length,
    nodes: nodes.length,
    triangles,
  };
}
