// Low-poly primitive meshes for rigid accessories: { positions, normals, indices } centred on the origin.

function lathe(profile, segments, capTop = false, capBottom = false) {
  // profile: [[radius, y], ...] from bottom to top.
  const pos = [], nor = [], idx = [];
  const rows = profile.length;
  for (let i = 0; i < rows; i++) {
    const [r, y] = profile[i];
    const prev = profile[Math.max(0, i - 1)], next = profile[Math.min(rows - 1, i + 1)];
    const dr = next[0] - prev[0], dy = next[1] - prev[1];
    const len = Math.hypot(dr, dy) || 1;
    for (let s = 0; s <= segments; s++) {
      const a = (s / segments) * Math.PI * 2, c = Math.cos(a), sn = Math.sin(a);
      pos.push(r * c, y, r * sn);
      nor.push((dy / len) * c, -dr / len, (dy / len) * sn);
    }
  }
  const w = segments + 1;
  for (let i = 0; i < rows - 1; i++) for (let s = 0; s < segments; s++) {
    const a = i * w + s, b = a + w;
    idx.push(a, b, a + 1, b, b + 1, a + 1);
  }
  const cap = (row, up) => {
    const [r, y] = profile[row];
    if (r <= 1e-6) return;
    const centre = pos.length / 3;
    pos.push(0, y, 0); nor.push(0, up ? 1 : -1, 0);
    const start = pos.length / 3;
    for (let s = 0; s <= segments; s++) {
      const a = (s / segments) * Math.PI * 2;
      pos.push(r * Math.cos(a), y, r * Math.sin(a)); nor.push(0, up ? 1 : -1, 0);
    }
    for (let s = 0; s < segments; s++) up ? idx.push(centre, start + s + 1, start + s) : idx.push(centre, start + s, start + s + 1);
  };
  if (capBottom) cap(0, false);
  if (capTop) cap(rows - 1, true);
  return { positions: pos, normals: nor, indices: idx };
}

export function box([w = 1, h = 1, d = 1] = []) {
  const pos = [], nor = [], idx = [];
  const faces = [
    [[1, 0, 0], [0, 0, -1], [0, 1, 0]], [[-1, 0, 0], [0, 0, 1], [0, 1, 0]],
    [[0, 1, 0], [1, 0, 0], [0, 0, -1]], [[0, -1, 0], [1, 0, 0], [0, 0, 1]],
    [[0, 0, 1], [1, 0, 0], [0, 1, 0]], [[0, 0, -1], [-1, 0, 0], [0, 1, 0]],
  ];
  const half = [w / 2, h / 2, d / 2];
  for (const [n, u, v] of faces) {
    const base = pos.length / 3;
    for (const [su, sv] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) {
      for (let k = 0; k < 3; k++) pos.push((n[k] + u[k] * su + v[k] * sv) * half[k]);
      nor.push(...n);
    }
    idx.push(base, base + 1, base + 2, base, base + 2, base + 3);
  }
  return { positions: pos, normals: nor, indices: idx };
}

export function sphere([r = 0.5] = [], segments = 16) {
  const rings = Math.max(6, Math.round(segments / 2));
  const profile = [];
  for (let i = 0; i <= rings; i++) {
    const a = -Math.PI / 2 + (i / rings) * Math.PI;
    profile.push([Math.cos(a) * r, Math.sin(a) * r]);
  }
  return lathe(profile, segments);
}

export function cylinder([rTop = 0.5, rBottom = 0.5, h = 1] = [], segments = 16) {
  return lathe([[rBottom, -h / 2], [rTop, h / 2]], segments, true, true);
}

export function cone([r = 0.5, h = 1] = [], segments = 16) {
  return lathe([[r, -h / 2], [0, h / 2]], segments, false, true);
}

export function torus([R = 0.5, r = 0.15] = [], segments = 20, tube = 8) {
  const pos = [], nor = [], idx = [];
  for (let i = 0; i <= segments; i++) {
    const u = (i / segments) * Math.PI * 2;
    for (let j = 0; j <= tube; j++) {
      const v = (j / tube) * Math.PI * 2;
      const cx = Math.cos(u), cz = Math.sin(u);
      pos.push((R + r * Math.cos(v)) * cx, r * Math.sin(v), (R + r * Math.cos(v)) * cz);
      nor.push(Math.cos(v) * cx, Math.sin(v), Math.cos(v) * cz);
    }
  }
  for (let i = 0; i < segments; i++) for (let j = 0; j < tube; j++) {
    const a = i * (tube + 1) + j, b = a + tube + 1;
    idx.push(a, a + 1, b, b, a + 1, b + 1);
  }
  return { positions: pos, normals: nor, indices: idx };
}

// params: [[radius, y], ...] bottom to top, e.g. a hat or a pot.
export function profile(points, segments = 16) {
  return lathe(points, segments, true, true);
}

export const SHAPES = { box, sphere, cylinder, cone, torus, lathe: profile };
