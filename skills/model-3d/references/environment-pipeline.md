# Environment pipeline

Approach (from hatch-drive): surfaces get small grey pixel textures painted in code and tinted with the concept palette; sky, fog and light colours follow the palette family only where the game makes that easy (optional; the kit has no helper for them). Shapes stay: added decoration (primitives merged per material) and shape swaps are opt-in, only when the user asks for them. No AI image is embedded as a texture.

## 1. Inventory

`qa.mjs <Game.html> --inventory` writes `source-inventory.json`: every live material (`type`, `name`, `color`, `textured`, how many meshes use it, sample mesh names, a sample world position `at`) and mesh names by count. Most builds leave meshes unnamed, so colour is usually the key. Do not guess which colour is which surface from the screenshots: `qa.mjs <Game.html> --label source --probe "#hex,..." --out <dir>` paints each colour magenta in a clean shot and prints how much of the view it covers. That names the surface (floor, wall, trim, prop) and proves that changing the material reaches the screen: a colour with materials but ~0% of the view is off-screen in the start view or drawn another way (vertex colours, baked or remapped colours, a game layer); in the second case a rule on it reports success while nothing changes. Probes paint and snapshot in one task, so the percentage is the colour alone, free of animation noise.

Skyforge also exposes `SF.makeMaterials`, `SF.makeFloorTexture`, `SF.makeBlockTexture`, `SF.RAW_COLORS`, `SF.Backdrop`: wrapping these (as `D:\GameflixProject\LaserHeroLabReskin\lab-environment.js` wraps `SF.defineWorld`) is more precise than colour rules.

## 2. Palette

`palette.mjs <environment-sheet.png> --k 8 --swatch swatch.png`, plus `--region` per zone (`0,0.6,1,0.4` for the ground band, `0,0,1,0.35` for the sky). Assign roles: ground, ground accent, wall, wall accent, trim, foliage, sky/fog, highlight. Keep the original value contrast between floor and walls so gameplay reads the same.

## 3. Runtime kit (`assets/reskin-runtime.js`)

Injected first. Hook files go after it (or after the game script they wrap) and use `window.ReskinKit`:

```js
(function () {
  var K = window.ReskinKit;
  K.palette = { ground: '#9fb4c7', wall: '#5b6d82', trim: '#2ec4b6' };

  // Grey 32x32 painters; the material colour tints them. n(x, y, seed) is deterministic noise.
  K.defineTexture('stone', function (x, y, n) {
    if (y % 8 === 0 || (x + (Math.floor(y / 8) % 2) * 4) % 8 === 0) return 150;   // mortar
    var v = n(x, y, 7); return v > 0.7 ? 235 : v < 0.25 ? 200 : 218;
  });

  // Rules run once per mesh (again if the game swaps its material); first match wins.
  K.rule({ name: 'floor', match: { color: ['#e6d6b0', '#cdb98f'], character: false }, apply: { color: K.palette.ground, texture: 'stone', repeat: [2, 2] } });
  K.rule({ name: 'trim', match: { color: '#ffc53d', materialType: 'MeshStandardMaterial', character: false }, apply: { color: K.palette.trim } });
  K.rule({ name: 'old-statues', match: { mesh: /Statue/ }, apply: { retire: true } });
  K.rule({ name: 'custom', match: { where: function (o) { return o.position.y > 20; } }, apply: function (o, K) { K.restyle(o, { color: '#ffffff' }); } });

  // Opt-in only (user asked for decoration): once the main scene has content; keep it outside play space and merged.
  K.onScene(function (scene, K) {
    var crates = [];
    for (var i = 0; i < 12; i++) crates.push(K.mesh(K.geo.box(1, 1, 1), null, { position: [-14, 0.5, i * 6] }));
    scene.add(K.merge(crates, K.material(null, { color: '#8d6e63', texture: 'stone' }), 'reskin-crates'));
  }, { minObjects: 50 });
})();
```

API:
- `rule({ name, match, apply, continue })`. `match`: `material` (name), `materialType`, `color` (`#rrggbb` as the inventory prints it), `mesh` (name), `parent` (parent name), `type`, `skinned`, `character` (`false` keeps the rule off characters and anything they carry: capes, hats, held props), `where(o)`. Environment rules should always carry `character: false`; colours repeat between scenery and costumes. Each takes a value, RegExp, array or function. `apply`: a spec for `restyle` or `function (mesh, K)`.
- `restyle(mesh, spec, match)`: spec `{ color, emissive, emissiveIntensity, texture, repeat, roughness, metalness, opacity, retire, clone }`. By default the material is changed in place (unless a character also wears it; then this mesh gets a copy): every mesh sharing it follows, and game layers that copy from the source material each frame (Skyforge `toon.js`) pick the change up. A textured material's colour multiplies its map. `clone: true` makes a cached per-source copy instead (also honours `type`), for when only some users of a material should change; it does not survive layers that re-derive materials from the source.
- `retire(mesh)`: hide through the material (survives culling that rewrites `visible`). Collision data is elsewhere and stays.
- `tint(root, { MaterialName: '#hex' })`: per-instance recolour by material name.
- `defineTexture(name, painter, { size, scale, smooth })`, `texture(name)`: painted on first use.
- `geo.box(w,h,d)`, `geo.cylinder(rTop,rBottom,h,seg)`, `geo.cone(r,h,seg)`, `geo.sphere(r,seg)`, `geo.lathe(profile,seg)`; `mesh(geo, specOrMaterial, { position, rotation, scale, shadow, name })`; `merge(meshes, material, name)`.
- `onScene(fn, { minObjects, filter })`, `onFrame(fn)`, `useThree(THREE)` (full namespace from a game hook), `color(hex)` (handles pre-r152 colour spaces), `stats()`, `inventory()`, `snapshot()` (PNG of the 3D scene without the 2D UI; used by `qa.mjs --clean`).
- Renderers are also taken from each render call, so builds that never announce theirs to the devtools hook (Skyforge r128 shares Phaser's canvas) still get colour-space handling. Before this, `color()` skipped the sRGB conversion on such builds: older hook files tuned by eye may look slightly darker now.
- Classes come from objects already in the scene (`ReskinKit.T`): a texture needs some textured material on screen, a new geometry needs some mesh. `stats().warnings` and the QA "runtime warnings" check say when something was missing; fix with `useThree` or by restyling instead of creating.

## 4. GLB-pack environments

For `r004/*`-style packs:
- Recolour and drop parts offline: `glb-edit.mjs inspect` then `apply` with `materials` / `remove` on the extracted GLB, and add the result to `swaps` in `reskin.json`. Accessories need a bone, so new shapes on props are runtime meshes instead.
- Shape changes (opt-in only): `retire` the old mesh in a rule and add a runtime mesh at the same world position, rotation and scale (`o.getWorldPosition`), or edit the GLB so its pivot and footprint stay the same.
- Guidance, upgrade tiles, billboards and currency are gameplay read-outs: keep their silhouette and colour coding, restyle only trim. The same goes for faces and damage states drawn on gameplay objects (Skyforge wall faces): check that broad colour rules leave them readable.

## 5. Budgets and checks

- Merge repeated decoration per material; prefer restyling existing meshes over adding.
- Draw calls and triangles: at most +20% versus the original in QA; file size at most +10%.
- Do not add colliders, move gameplay objects, or block the camera. Keep decoration away from the play lane and the camera's near plane.
- Confirm in QA screenshots: floor and walls read as the concept, gameplay objects stand out as clearly as before.
