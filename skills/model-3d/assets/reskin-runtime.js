/* reskin-runtime.js: visual reskin hooks for single-file three.js games.
 * Injected before the game bundle. three.js announces every Scene and WebGLRenderer it creates to
 * window.__THREE_DEVTOOLS__; this script listens there, so it needs no change to the game's code.
 * Hook scripts call ReskinKit.rule(...) / ReskinKit.onScene(...); see references/environment-pipeline.md.
 * It only swaps materials, hides meshes through their materials and adds decoration: gameplay data,
 * positions and collision stay with the game. */
(function () {
  'use strict';
  if (window.ReskinKit) return;

  var NEAREST = 1003, LINEAR = 1006, LINEAR_MIPMAP_LINEAR = 1008, REPEAT = 1000, SRGB_ENCODING = 3001;
  var scenes = [], renderers = [], rules = [], sceneHooks = [], frameHooks = [], warnings = [];
  var textures = {}, materialCache = {}, applied = {}, dirty = true, frame = 0, lastScan = -99, rulesVersion = 0, T = {};
  var boneSnapshots = new WeakMap();

  var kit = window.ReskinKit = {
    revision: null, scenes: scenes, renderers: renderers, T: T, palette: {}, scanEvery: 20,
    warn: function (m) { if (warnings.indexOf(m) < 0) { warnings.push(m); console.warn('[reskin] ' + m); } }
  };

  // ---- capture scenes and renderers -------------------------------------------------------
  var previous = window.__THREE_DEVTOOLS__;
  var dev = new EventTarget();
  dev.addEventListener('register', function (e) { kit.revision = +(e.detail && e.detail.revision) || kit.revision; forward(e); });
  dev.addEventListener('observe', function (e) {
    var o = e.detail;
    if (o && o.isScene) addScene(o);
    else if (isRenderer(o) && renderers.indexOf(o) < 0) renderers.push(o);
    forward(e);
  });
  // `isWebGLRenderer` only exists from r129 on; older builds are recognised by their methods.
  function isRenderer(o) { return !!o && (o.isWebGLRenderer || (typeof o.render === 'function' && typeof o.getContext === 'function' && typeof o.setRenderTarget === 'function')); }
  function forward(e) { if (previous && previous.dispatchEvent) previous.dispatchEvent(new CustomEvent(e.type, { detail: e.detail })); }
  window.__THREE_DEVTOOLS__ = dev;

  function addScene(scene) {
    scenes.push(scene);
    harvest(scene);
    var original = scene.onBeforeRender;
    scene.onBeforeRender = function (renderer, s, camera) {
      // Some builds never announce their renderer to the devtools hook (it shares Phaser's canvas):
      // take it, and the camera, from the render call itself.
      if (isRenderer(renderer)) {
        if (renderers.indexOf(renderer) < 0) renderers.push(renderer);
        if (camera && camera.isCamera) scene.userData.reskinRender = { renderer: renderer, scene: scene, camera: camera };
      }
      if (original) original.apply(this, arguments);
      tick(scene);
    };
    // Object3D.prototype.add: mark the scene graph dirty so new objects are styled next frame.
    var proto = Object.getPrototypeOf(Object.getPrototypeOf(scene));
    if (proto && proto.add && !proto.add.__reskin) {
      var add = proto.add;
      proto.add = function () { dirty = true; return add.apply(this, arguments); };
      proto.add.__reskin = true;
    }
  }

  // ---- classes taken from live objects (the bundle keeps THREE private) ---------------------
  function harvest(o) {
    if (!o) return;
    if (o.isScene && !T.Scene) { T.Scene = o.constructor; T.Object3D = Object.getPrototypeOf(o.constructor); }
    if (o.position && !T.Vector3) T.Vector3 = o.position.constructor;
    if (o.quaternion && !T.Quaternion) T.Quaternion = o.quaternion.constructor;
    if (o.matrix && !T.Matrix4) T.Matrix4 = o.matrix.constructor;
    if (o.isGroup && !T.Group) T.Group = o.constructor;
    if (o.isMesh && !o.isSkinnedMesh && !o.isInstancedMesh && !T.Mesh) T.Mesh = o.constructor;
    if (o.geometry && o.geometry.isBufferGeometry) {
      if (!T.BufferGeometry) T.BufferGeometry = o.geometry.constructor;
      var p = o.geometry.attributes && o.geometry.attributes.position;
      if (p && p.isBufferAttribute && !p.isInterleavedBufferAttribute && !T.BufferAttribute) T.BufferAttribute = p.constructor;
    }
    var mats = o.material ? (Array.isArray(o.material) ? o.material : [o.material]) : [];
    for (var i = 0; i < mats.length; i++) {
      var m = mats[i];
      if (!m) continue;
      if (m.type && !T[m.type]) T[m.type] = m.constructor;
      if (m.color && !T.Color) T.Color = m.color.constructor;
      if (m.map && m.map.isTexture && !T.Texture) T.Texture = textureClass(m.map);
    }
  }
  // A class that accepts `new C(canvas)`: step past subclasses with other constructor arguments.
  function textureClass(t) {
    var odd = t.isDataTexture || t.isCompressedTexture || t.isCubeTexture || t.isDepthTexture || t.isVideoTexture ||
      t.isFramebufferTexture || t.isData3DTexture || t.isDataArrayTexture || t.isDataTexture3D || t.isDataTexture2DArray;
    return odd ? Object.getPrototypeOf(t.constructor) : t.constructor;
  }
  function anyMaterialClass() {
    var order = ['MeshStandardMaterial', 'MeshToonMaterial', 'MeshLambertMaterial', 'MeshPhongMaterial', 'MeshBasicMaterial'];
    for (var i = 0; i < order.length; i++) if (T[order[i]]) return T[order[i]];
    return null;
  }
  // A full THREE namespace, when the game hands one over (e.g. Skyforge's SF.defineWorld(three)).
  kit.useThree = function (three) { for (var k in three) if (/^[A-Z]/.test(k) && typeof three[k] === 'function') T[k] = three[k]; };

  // ---- frame loop -------------------------------------------------------------------------
  function tick(scene) {
    frame++;
    for (var i = 0; i < sceneHooks.length; i++) {
      var h = sceneHooks[i];
      if (!h.done && countObjects(scene) >= h.minObjects && (!h.filter || h.filter(scene))) {
        h.done = true;
        try { h.fn(scene, kit); } catch (e) { kit.warn('onScene hook failed: ' + e.message); }
        dirty = true;
      }
    }
    // A dirty graph is rescanned at most every 3 frames, so games that spawn objects each frame stay cheap.
    if ((dirty && frame - lastScan >= 3) || frame - lastScan >= kit.scanEvery) { dirty = false; lastScan = frame; scan(scene); }
    for (var j = 0; j < frameHooks.length; j++) frameHooks[j](scene, kit, frame);
  }
  function countObjects(scene) { var n = 0; scene.traverse(function () { n++; }); return n; }

  // Materials worn by characters; an environment rule must not change them in place.
  var characterMaterials = {};
  function scan(scene) {
    characterMaterials = {};
    if (rules.length) scene.traverse(function (o) {
      if (!o.material || !kit.isCharacterPart(o)) return;
      (Array.isArray(o.material) ? o.material : [o.material]).forEach(function (m) { if (m) characterMaterials[m.uuid] = true; });
    });
    scene.traverse(function (o) {
      harvest(o);
      if (!o.material || o.userData.reskinSkip) return;
      var sig = rulesVersion + ':' + materialSignature(o.material);
      if (o.userData.reskinSig === sig) return;
      for (var i = 0; i < rules.length; i++) {
        var r = rules[i];
        if (!matches(r.match, o)) continue;
        try { r.apply(o, kit); } catch (e) { kit.warn('rule ' + r.name + ' failed: ' + e.message); continue; }
        applied[r.name] = (applied[r.name] || 0) + 1;
        if (!r.continue) break;
      }
      o.userData.reskinSig = rulesVersion + ':' + materialSignature(o.material);
    });
  }
  function materialSignature(m) { return Array.isArray(m) ? m.map(function (x) { return x && x.uuid; }).join(',') : m.uuid; }

  // ---- rules ------------------------------------------------------------------------------
  function test(cond, value) {
    if (cond === undefined) return true;
    if (value === undefined || value === null) return false;
    if (cond instanceof RegExp) return cond.test(value);
    if (Array.isArray(cond)) return cond.some(function (c) { return test(c, value); });
    if (typeof cond === 'function') return !!cond(value);
    return cond === value;
  }
  function hexOf(m) { return m && m.color ? '#' + m.color.getHexString() : null; }
  function matches(match, o) {
    if (!match) return true;
    if (match.type && !test(match.type, o.type)) return false;
    if (match.mesh && !test(match.mesh, o.name)) return false;
    if (match.parent && !(o.parent && test(match.parent, o.parent.name))) return false;
    if (match.skinned !== undefined && !!o.isSkinnedMesh !== match.skinned) return false;
    if (match.character !== undefined && kit.isCharacterPart(o) !== match.character) return false;
    if (match.where && !match.where(o)) return false;
    var mats = Array.isArray(o.material) ? o.material : [o.material];
    if (match.material || match.materialType || match.color) {
      return mats.some(function (m) {
        return m && !(m.userData && m.userData.reskin) && test(match.material, m.name) && test(match.materialType, m.type) && test(match.color, hexOf(m));
      });
    }
    return true;
  }
  // True for skinned meshes and anything carried by a character (costume pieces on bones, props in a
  // character group): an ancestor is a bone or has a skinned mesh or bone among its children.
  kit.isCharacterPart = function (o) {
    if (o.userData.reskinCharacter !== undefined) return o.userData.reskinCharacter;
    var hit = !!o.isSkinnedMesh;
    for (var p = o.parent, depth = 0; !hit && p && depth < 8; p = p.parent, depth++) {
      if (p.isBone || p.isScene) { hit = !!p.isBone; break; }
      for (var i = 0; i < p.children.length; i++) if (p.children[i].isSkinnedMesh || p.children[i].isBone) { hit = true; break; }
    }
    return (o.userData.reskinCharacter = hit);
  };
  // rule({ name, match: { material, materialType, color, mesh, parent, type, skinned, character, where }, apply })
  // apply: function (mesh, kit) or a spec handed to kit.restyle (e.g. { color: '#88aacc', texture: 'stone' }).
  kit.rule = function (r) {
    var spec = r.apply;
    rules.push({ name: r.name || 'rule' + rules.length, match: r.match, continue: r.continue,
      apply: typeof spec === 'function' ? spec : function (o) { kit.restyle(o, spec, r.match); } });
    rulesVersion++; dirty = true;
  };
  kit.onScene = function (fn, opts) { opts = opts || {}; sceneHooks.push({ fn: fn, minObjects: opts.minObjects || 20, filter: opts.filter }); };
  kit.onFrame = function (fn) { frameHooks.push(fn); };

  // ---- colours, textures, materials -------------------------------------------------------
  // The main view: of the scenes rendered so far, the one with the most top-level children (games
  // also render small helper scenes, sometimes with another renderer, that must not decide colours).
  kit.main = function () {
    var best = null;
    for (var i = 0; i < scenes.length; i++) {
      var R = scenes[i].userData.reskinRender;
      if (R && (!best || scenes[i].children.length > best.scene.children.length)) best = R;
    }
    return best;
  };
  function mainRenderer() { var M = kit.main(); return M ? M.renderer : renderers[0]; }
  kit.color = function (hex) {
    var c = new T.Color(hex);
    var r = mainRenderer();
    // Before r152 colours are not converted automatically; match an sRGB output by hand.
    if ((kit.revision || 0) < 152 && r && r.outputEncoding === SRGB_ENCODING && c.convertSRGBToLinear) c.convertSRGBToLinear();
    return c;
  };
  kit.noise = function (x, y, seed) {
    var h = (x * 374761393 + y * 668265263 + (seed || 0) * 2147483647) | 0;
    h = (h ^ (h >>> 13)) * 1274126177 | 0;
    return ((h ^ (h >>> 16)) >>> 0) / 4294967295;
  };
  // texture(name, painter, { size: 32, scale: 4, smooth: false }): painter(x, y, noise) returns a CSS
  // colour or a 0-255 grey. Paint in greys and tint through the material colour (hatch-drive style).
  // Textures are painted on first use, once a Texture class has been seen in the scene.
  var painters = {};
  kit.texture = function (name, painter, opts) {
    if (textures[name]) return textures[name];
    if (painter) painters[name] = { painter: painter, opts: opts };
    var def = painters[name];
    if (!def) { kit.warn('texture ' + name + ' is not defined'); return null; }
    if (!T.Texture) { kit.warn('no Texture class captured yet; texture ' + name + ' skipped (call ReskinKit.useThree or texture a material first)'); return null; }
    painter = def.painter; opts = def.opts || {};
    var size = opts.size || 32, scale = opts.scale || 4;
    var canvas = document.createElement('canvas');
    canvas.width = canvas.height = size * scale;
    var g = canvas.getContext('2d');
    for (var y = 0; y < size; y++) for (var x = 0; x < size; x++) {
      var v = painter(x, y, function (a, b, s) { return kit.noise(a, b, s); });
      g.fillStyle = typeof v === 'number' ? 'rgb(' + v + ',' + v + ',' + v + ')' : v;
      g.fillRect(x * scale, y * scale, scale, scale);
    }
    var tex = new T.Texture(canvas);
    tex.wrapS = tex.wrapT = REPEAT;
    tex.magFilter = opts.smooth ? LINEAR : NEAREST;
    tex.minFilter = LINEAR_MIPMAP_LINEAR;
    // Painted greys are sRGB values: tag them so the palette tint lands on the approved colour
    // (untagged, r152+ reads them as linear and surfaces come out lighter than the palette).
    if ((kit.revision || 0) >= 152) tex.colorSpace = 'srgb';
    else if (mainRenderer() && mainRenderer().outputEncoding === SRGB_ENCODING) tex.encoding = SRGB_ENCODING;
    tex.needsUpdate = true;
    tex.name = 'reskin:' + name;
    return (textures[name] = tex);
  };
  kit.defineTexture = function (name, painter, opts) { painters[name] = { painter: painter, opts: opts }; };

  // A restyled clone of `source`, cached per source material and spec so meshes keep sharing.
  // spec: { color, emissive, emissiveIntensity, texture, repeat: [u, v], roughness, metalness, opacity, type }
  kit.material = function (source, spec) {
    var key = (source ? source.uuid : 'new') + JSON.stringify(spec);
    if (materialCache[key]) return materialCache[key];
    var m;
    if (spec.type && T[spec.type] && (!source || source.type !== spec.type)) {
      m = new T[spec.type]();
      if (source && source.side !== undefined) m.side = source.side;
    } else if (source) m = source.clone();
    else {
      var M = anyMaterialClass();
      if (!M) { kit.warn('no material class captured yet'); return null; }
      m = new M();
    }
    if (spec.color) m.color = kit.color(spec.color);
    if (spec.emissive && m.emissive) { m.emissive = kit.color(spec.emissive); m.emissiveIntensity = spec.emissiveIntensity || 1; }
    if (spec.roughness !== undefined && 'roughness' in m) m.roughness = spec.roughness;
    if (spec.metalness !== undefined && 'metalness' in m) m.metalness = spec.metalness;
    if (spec.opacity !== undefined) { m.opacity = spec.opacity; m.transparent = spec.opacity < 1; }
    if (spec.texture) {
      var t = kit.texture(spec.texture);
      if (t) {
        if (spec.repeat) { t = t.clone(); t.repeat.set(spec.repeat[0], spec.repeat[1]); t.needsUpdate = true; }
        m.map = t;
      }
    }
    m.name = (source ? source.name : 'reskin') + '+reskin';
    // Material.clone() copies userData through JSON, which turns the Colors and Vectors games keep
    // there into plain objects (then "userData.base.setHex is not a function"). Copy them properly.
    var ud = {};
    if (source) for (var key in source.userData) {
      var val = source.userData[key];
      ud[key] = val && typeof val.clone === 'function' ? val.clone() : val;
    }
    m.userData = Object.assign(ud, { reskin: true, cached: true });
    m.needsUpdate = true;
    return (materialCache[key] = m);
  };
  // Change a material where it is. Every mesh sharing it follows, and so do game layers that copy
  // from it each frame (Skyforge's toon.js mirrors colour and map from the source material).
  function mutate(m, spec) {
    if (spec.color && m.color) m.color.copy(kit.color(spec.color));
    if (spec.emissive && m.emissive) { m.emissive.copy(kit.color(spec.emissive)); m.emissiveIntensity = spec.emissiveIntensity || 1; }
    if (spec.roughness !== undefined && 'roughness' in m) m.roughness = spec.roughness;
    if (spec.metalness !== undefined && 'metalness' in m) m.metalness = spec.metalness;
    if (spec.opacity !== undefined) { m.opacity = spec.opacity; m.transparent = spec.opacity < 1; }
    if (spec.texture) {
      var t = kit.texture(spec.texture);
      if (t && spec.repeat) { t = t.clone(); t.repeat.set(spec.repeat[0], spec.repeat[1]); t.needsUpdate = true; }
      if (t) m.map = t;
    }
    m.userData.reskin = true;
    m.needsUpdate = true;
    return m;
  }
  // Restyle the materials on a mesh that satisfy `match` (all of them when match is absent).
  // Default: in place (shared materials change everywhere). spec.clone: a per-source copy instead,
  // for when only some meshes using a material should change.
  kit.restyle = function (o, spec, match) {
    if (spec.retire) return kit.retire(o);
    var only = match && (match.material || match.materialType || match.color) ? match : null;
    var swap = function (m) {
      if (!m || (m.userData && m.userData.reskin) || (only && !(test(only.material, m.name) && test(only.materialType, m.type) && test(only.color, hexOf(m))))) return m;
      // Shared with a character: give this mesh its own copy so the character keeps its look.
      var copy = spec.clone || (characterMaterials[m.uuid] && !kit.isCharacterPart(o));
      return copy ? kit.material(m, spec) : mutate(m, spec);
    };
    o.material = Array.isArray(o.material) ? o.material.map(swap) : swap(o.material);
  };
  // Hide a mesh for good. Some games rewrite Object3D.visible every frame (culling), so hide the
  // material instead; collision data lives elsewhere and is untouched.
  kit.retire = function (o) {
    var hide = function (m) { var c = kit.material(m, { __hidden: true }); c.visible = false; return c; };
    o.material = Array.isArray(o.material) ? o.material.map(hide) : hide(o.material);
    o.castShadow = false;
  };
  // Hatch-drive style variety: recolour a character's materials by name, per instance.
  kit.tint = function (root, colorsByMaterialName) {
    root.traverse(function (o) {
      if (!o.material) return;
      var swap = function (m) { var hex = m && colorsByMaterialName[m.name]; return hex ? kit.material(m, { color: hex }) : m; };
      o.material = Array.isArray(o.material) ? o.material.map(swap) : swap(o.material);
    });
  };

  // ---- geometry for decoration ------------------------------------------------------------
  function geometry(pos, nor, idx, uv) {
    if (!T.BufferGeometry || !T.BufferAttribute) { kit.warn('no BufferGeometry captured yet'); return null; }
    var g = new T.BufferGeometry();
    g.setAttribute('position', new T.BufferAttribute(new Float32Array(pos), 3));
    g.setAttribute('normal', new T.BufferAttribute(new Float32Array(nor), 3));
    if (uv) g.setAttribute('uv', new T.BufferAttribute(new Float32Array(uv), 2));
    g.setIndex(idx);
    g.computeBoundingSphere();
    return g;
  }
  function lathe(profile, seg, capTop, capBottom) {
    var pos = [], nor = [], uv = [], idx = [], rows = profile.length, s, i;
    for (i = 0; i < rows; i++) {
      var r = profile[i][0], y = profile[i][1], a0 = profile[Math.max(0, i - 1)], a1 = profile[Math.min(rows - 1, i + 1)];
      var dr = a1[0] - a0[0], dy = a1[1] - a0[1], len = Math.hypot(dr, dy) || 1;
      for (s = 0; s <= seg; s++) {
        var a = s / seg * Math.PI * 2, c = Math.cos(a), sn = Math.sin(a);
        pos.push(r * c, y, r * sn); nor.push(dy / len * c, -dr / len, dy / len * sn); uv.push(s / seg, i / (rows - 1));
      }
    }
    for (i = 0; i < rows - 1; i++) for (s = 0; s < seg; s++) { var p = i * (seg + 1) + s, q = p + seg + 1; idx.push(p, q, p + 1, q, q + 1, p + 1); }
    function cap(row, up) {
      var r = profile[row][0], y = profile[row][1];
      if (r <= 1e-6) return;
      var centre = pos.length / 3; pos.push(0, y, 0); nor.push(0, up ? 1 : -1, 0); uv.push(0.5, 0.5);
      var start = pos.length / 3;
      for (s = 0; s <= seg; s++) { var a = s / seg * Math.PI * 2; pos.push(r * Math.cos(a), y, r * Math.sin(a)); nor.push(0, up ? 1 : -1, 0); uv.push(0.5 + Math.cos(a) / 2, 0.5 + Math.sin(a) / 2); }
      for (s = 0; s < seg; s++) up ? idx.push(centre, start + s + 1, start + s) : idx.push(centre, start + s, start + s + 1);
    }
    if (capBottom) cap(0, false);
    if (capTop) cap(rows - 1, true);
    return geometry(pos, nor, idx, uv);
  }
  kit.geo = {
    box: function (w, h, d) {
      var pos = [], nor = [], uv = [], idx = [], half = [w / 2, h / 2, d / 2];
      var faces = [[[1,0,0],[0,0,-1],[0,1,0]], [[-1,0,0],[0,0,1],[0,1,0]], [[0,1,0],[1,0,0],[0,0,-1]],
        [[0,-1,0],[1,0,0],[0,0,1]], [[0,0,1],[1,0,0],[0,1,0]], [[0,0,-1],[-1,0,0],[0,1,0]]];
      faces.forEach(function (f) {
        var base = pos.length / 3;
        [[-1,-1],[1,-1],[1,1],[-1,1]].forEach(function (c) {
          for (var k = 0; k < 3; k++) pos.push((f[0][k] + f[1][k] * c[0] + f[2][k] * c[1]) * half[k]);
          nor.push(f[0][0], f[0][1], f[0][2]); uv.push((c[0] + 1) / 2, (c[1] + 1) / 2);
        });
        idx.push(base, base + 1, base + 2, base, base + 2, base + 3);
      });
      return geometry(pos, nor, idx, uv);
    },
    cylinder: function (rTop, rBottom, h, seg) { return lathe([[rBottom, -h / 2], [rTop, h / 2]], seg || 12, true, true); },
    cone: function (r, h, seg) { return lathe([[r, -h / 2], [0, h / 2]], seg || 12, false, true); },
    sphere: function (r, seg) {
      seg = seg || 12; var prof = [], rings = Math.max(6, seg >> 1);
      for (var i = 0; i <= rings; i++) { var a = -Math.PI / 2 + i / rings * Math.PI; prof.push([Math.cos(a) * r, Math.sin(a) * r]); }
      return lathe(prof, seg);
    },
    lathe: function (profile, seg) { return lathe(profile, seg || 12, true, true); }
  };
  // mesh(geometry, materialSpecOrMaterial, { position, rotation, scale, shadow })
  kit.mesh = function (geo, mat, opts) {
    if (!T.Mesh || !geo) { kit.warn('no Mesh class captured yet'); return null; }
    opts = opts || {};
    var m = new T.Mesh(geo, mat && mat.isMaterial ? mat : kit.material(null, mat || {}));
    if (opts.position) m.position.set(opts.position[0], opts.position[1], opts.position[2]);
    if (opts.rotation) m.rotation.set(opts.rotation[0], opts.rotation[1], opts.rotation[2]);
    if (opts.scale) typeof opts.scale === 'number' ? m.scale.setScalar(opts.scale) : m.scale.set(opts.scale[0], opts.scale[1], opts.scale[2]);
    m.castShadow = !!opts.shadow; m.receiveShadow = opts.receiveShadow !== false;
    m.userData.reskinSkip = true; m.name = opts.name || 'reskin-decor';
    return m;
  };
  // Bake many meshes that share one material into one mesh: one draw call for a row of props.
  kit.merge = function (meshes, material, name) {
    var pos = [], nor = [], uv = [], idx = [], v = new T.Vector3(), n = new T.Vector3();
    meshes.forEach(function (m) {
      m.updateMatrix();
      var g = m.geometry, base = pos.length / 3, P = g.attributes.position, N = g.attributes.normal, U = g.attributes.uv;
      var e = m.matrix.elements;
      for (var i = 0; i < P.count; i++) {
        v.set(P.getX(i), P.getY(i), P.getZ(i)).applyMatrix4(m.matrix); pos.push(v.x, v.y, v.z);
        n.set(N.getX(i), N.getY(i), N.getZ(i));
        // Rotation-and-uniform-scale assumption: transform the normal by the upper 3x3, renormalise.
        var nx = e[0] * n.x + e[4] * n.y + e[8] * n.z, ny = e[1] * n.x + e[5] * n.y + e[9] * n.z, nz = e[2] * n.x + e[6] * n.y + e[10] * n.z;
        var l = Math.hypot(nx, ny, nz) || 1; nor.push(nx / l, ny / l, nz / l);
        uv.push(U ? U.getX(i) : 0, U ? U.getY(i) : 0);
      }
      var I = g.index;
      for (var j = 0; j < (I ? I.count : P.count); j++) idx.push(base + (I ? I.getX(j) : j));
    });
    return kit.mesh(geometry(pos, nor, idx, uv), material || meshes[0].material, { name: name || 'reskin-merged' });
  };

  // ---- inspection for the skill's QA and inventory steps ----------------------------------
  kit.stats = function () {
    var skinned = 0, animating = 0, objects = 0;
    scenes.forEach(function (s) {
      s.traverse(function (o) {
        objects++;
        if (!o.isSkinnedMesh || !o.skeleton) return;
        skinned++;
        var now = 0;
        for (var i = 0; i < o.skeleton.bones.length; i++) { var q = o.skeleton.bones[i].quaternion; now += q.x * (i + 1) + q.y * (i + 2) + q.z * (i + 3); }
        var before = boneSnapshots.get(o);
        if (before !== undefined && Math.abs(before - now) > 1e-5) animating++;
        boneSnapshots.set(o, now);
      });
    });
    return { revision: kit.revision, scenes: scenes.length, objects: objects, skinned: skinned, animating: animating,
      rulesApplied: applied, warnings: warnings.slice(), classes: Object.keys(T) };
  };
  // The 3D scene alone, without the 2D UI drawn over it (Phaser often shares the same canvas):
  // re-render the last frame's scene and camera into the default framebuffer and read it back in the
  // same task, before the UI layer can draw again. Returns a PNG data URL, or null.
  kit.snapshot = function () {
    var L = kit.main();
    if (!L) { kit.warn('snapshot: no rendered frame captured yet'); return null; }
    var r = L.renderer, gl = r.getContext();
    var prevTarget = r.getRenderTarget(), prevAutoClear = r.autoClear;
    if (r.resetState) r.resetState();
    r.setRenderTarget(null);
    r.autoClear = true;
    r.clear(true, true, true);
    r.render(L.scene, L.camera);
    var w = gl.drawingBufferWidth, h = gl.drawingBufferHeight, px = new Uint8Array(w * h * 4);
    gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, px);
    r.autoClear = prevAutoClear;
    r.setRenderTarget(prevTarget);
    if (r.resetState) r.resetState();
    var c = document.createElement('canvas'); c.width = w; c.height = h;
    var g = c.getContext('2d'), img = g.createImageData(w, h), row = w * 4;
    for (var y = 0; y < h; y++) img.data.set(px.subarray((h - 1 - y) * row, (h - y) * row), y * row);
    for (var i = 3; i < img.data.length; i += 4) img.data[i] = 255;   // transparent clear colour -> opaque
    g.putImageData(img, 0, 0);
    return c.toDataURL('image/png');
  };
  // Materials and mesh names in the live scenes, most used first: the input for writing rules.
  kit.inventory = function () {
    var mats = {}, meshes = {};
    scenes.forEach(function (s, si) {
      s.traverse(function (o) {
        if (!o.material) return;
        var key = (o.isSkinnedMesh ? 'skinned:' : '') + (o.name || '(unnamed)');
        meshes[key] = (meshes[key] || 0) + 1;
        (Array.isArray(o.material) ? o.material : [o.material]).forEach(function (m) {
          if (!m) return;
          var k = m.type + '|' + (m.name || '') + '|' + (hexOf(m) || '') + '|' + (m.map ? 'map' : '');
          var e = mats[k] || (mats[k] = { type: m.type, name: m.name || '', color: hexOf(m), textured: !!m.map, meshes: 0, skinned: 0, scene: si, samples: [] });
          e.meshes++; if (o.isSkinnedMesh) e.skinned++;
          if (e.samples.length < 4 && e.samples.indexOf(o.name) < 0) e.samples.push(o.name || '(unnamed)');
          if (!e.at && T.Vector3) { var w = new T.Vector3(); o.getWorldPosition(w); e.at = [+w.x.toFixed(1), +w.y.toFixed(1), +w.z.toFixed(1)]; }
        });
      });
    });
    var list = Object.keys(mats).map(function (k) { return mats[k]; }).sort(function (a, b) { return b.meshes - a.meshes; });
    var names = Object.keys(meshes).map(function (k) { return [k, meshes[k]]; }).sort(function (a, b) { return b[1] - a[1]; });
    return { materials: list, meshNames: names.slice(0, 300) };
  };
})();
