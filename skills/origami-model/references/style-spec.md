# Origami Papercraft 3D Style Specification

This specification defines how to author flat-shaded origami papercraft 3D models in Blender 5.x using `scripts/origami_kit.py`.

## 1. Sub-Styles & Triangle Budgets

Choose the variant explicitly before modeling:

1. **Minimal Cute Papercraft** (Tearaway-inspired)
   - Silhouette: chubby loaf body+head built from 8-point lofted rings, wide flat-folded ears/fins, stubby paper-tab feet, compact folded puff tail.
   - Triangle budget: `150–250` tris (textured hero-UV mode) or `~400` tris (vertex-color cutout mode).
2. **Predatory Boss Origami**
   - Silhouette: sleek narrow skull, long S-curved neck, lean torso, jointed crouched limbs with talons, multi-finger folded wings, dorsal spikes, whip tail with blade tip.
   - Triangle budget: `400–750` tris (textured hero-UV mode).

## 2. Coordinate & Geometry Rules

- **Axes**: Blender space (`+X` right, `-Y` front-facing, `+Z` up). Grounded so `min_z == 0.0`.
- **Lofted Folded Shells**: Construct volumes with `add_lofted_rings(...)` using N-gon rings connected with alternating diagonal triangulation `(ri + i) % 2` to form crisp diamond origami creases. Use `add_faceted_shell(...)` for ears, limbs, spikes, wings, and tails.
- **Flat Shading**: Every polygon MUST have `smooth = False` (`f.smooth = False`). Never use Subdivision Surface, smooth shading, or UV/ico spheres.
- **Watertight Cleanliness**: Run `bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)` and `bmesh.ops.recalc_face_normals(bm, faces=bm.faces)`. Exported GLB must have:
  - `meshes == 1`
  - `materials == 1`
  - `nonmanifold_edges == 0`
  - `degenerate_faces == 0`
  - `ngons == 0`

## 3. Cardstock Material & Reference Palettes

- **Material**: Single `Principled BSDF` material with:
  - `Roughness = 0.88`
  - `Specular IOR Level = 0.25`
  - `Metallic = 0.0`
- **Texture**: `512x512` sRGB PNG generated via `PaperTextureCanvas(size=512, base_hex=..., grain=6.0)` with subtle deterministic fiber grain, packed into `.blend` and exported into GLB.
- **Minimal Cute Reference Palette** (calibrated for sRGB + AgX):
  - Cardstock paper: `#F2EBDE`
  - Rosy cheeks: `#EA6C86`
  - Coral nose: `#DE5674`
  - Inner ear: `#EC94AC`
  - Eye iris: `#232125` (with crisp `#FFFFFF` paper sclera & sparkle glint)
  - Minimal `w` smile: `#3C302E`
- **Predatory Boss Reference Palette** (Dragon):
  - Emerald body paper: `#2A4842`
  - Sage wing paper: `#88A892`
  - Wing rib / brow: `#182522` / `#13201D`
  - Obsidian horns/claws: `#1A191E`
  - Belly gold: `#CFC28A`
  - Predatory slit eye: `#FFDC28` glow + `#0E0E10` slit

## 4. Disjoint Hero UV Layout (0% Overlap)

Instead of spending 200+ triangles on geometric eye/cheek/ear cutouts, paint hero panels on the `512x512` texture and map them with zero overlap:

1. Run `bpy.ops.uv.smart_project(angle_limit=math.radians(66.0), island_margin=0.03)`.
2. Remap all non-hero faces into the bottom half of UV space: `U ∈ [0.04, 0.96]`, `V ∈ [0.04, 0.46]`.
3. Map hero panels (e.g. front face `V ∈ [0.54, 0.96], U ∈ [0.04, 0.46]` and left/right ears `U ∈ [0.54, 0.73]` / `[0.77, 0.96]`, or boss side-profile skull + wings) directly into disjoint top-half regions `V ∈ [0.54, 0.96]` using the exact inverse coordinate mapping used when painting `PaperTextureCanvas`.

## 5. Why LLMs Fail & What to Avoid

- **Do NOT** use `primitive_ico_sphere_add`, `primitive_uv_sphere_add`, or Subdivision Surface — they destroy the crisp folded-paper silhouette.
- **Do NOT** leave smooth normals enabled; every facet must catch light cleanly as a flat paper plane.
- **Do NOT** model eyes/cheeks/inner-ears as floating coplanar geometry when textured mode is selected; use `PaperTextureCanvas` + `project_hero_and_pack_rest`.
- **Do NOT** let hero UV islands overlap Smart UV Project islands; keep non-hero UVs strictly below `V = 0.46` and hero UVs strictly above `V = 0.54`.
- **Do NOT** skip `export_and_verify_glb` or Cycles AgX 3-point studio inspection (`render_four_angle_sheet`, `render_wireframe`).

## 6. Visual References & Runnable Gold-Standard Examples

Always inspect these bundled references before writing geometry, and compare your rendered 4-angle studio sheet against them:

- **Visual Reference Sheets (`references/images/`)**:
  - `references/images/ref-origami-cute-rabbit.png` — 4-angle studio reference for **Minimal Cute Papercraft** (164 tris, chubby Tearaway loaf body+head, wide flat-folded ears, stubby paper-tab feet, puff tail).
  - `references/images/ref-origami-cute-crab.png` — 4-angle studio reference for **Minimal Cute Papercraft** (192 tris, flat folded shell + pincers + stubby legs).
  - `references/images/ref-origami-uv-texture.png` — `512x512` cardstock texture layout showing disjoint top-half hero face/ear islands and subtle paper fiber grain.
  - `references/images/ref-origami-boss-dragon.png` — 4-angle studio reference for **Predatory Boss Origami** (680 tris, sleek narrow skull, long S-neck, lean torso, crouched limbs with talons, 4-finger scalloped wings, dorsal spikes, whip tail).
- **Runnable Blender Examples (`references/examples/`)**:
  - `references/examples/origami_rabbit_cute.py` — complete runnable 164-tri Minimal Cute Origami Rabbit builder using `origami_kit.py`.
  - `references/examples/origami_dragon_boss.py` — complete runnable ~680-tri Predatory Boss Origami Dragon builder using `origami_kit.py`.

## 7. Minimal Blender Script Template

```python
import sys
from pathlib import Path
import bmesh, bpy

KIT_DIR = Path("<plugin-root>/skills/origami-model/scripts")
sys.path.insert(0, str(KIT_DIR))
import origami_kit as ok

ok.reset_scene()
canvas = ok.PaperTextureCanvas(size=512, base_hex="#F2EBDE", grain=6.0)
# Paint hero regions in canvas...
tex_path = Path("out/model-tex.png")
tex_path.parent.mkdir(parents=True, exist_ok=True)
canvas.save(tex_path)

bm = bmesh.new()
# Build shells with ok.add_lofted_rings(...) and ok.add_faceted_shell(...)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

mesh = bpy.data.meshes.new("Origami_Mesh")
bm.to_mesh(mesh)
bm.free()

obj = bpy.data.objects.new("Origami_Model", mesh)
bpy.context.collection.objects.link(obj)
obj.data.materials.append(ok.make_textured_paper_material(tex_path))

ok.project_hero_and_pack_rest(obj, hero_mapper_fn)
metrics = ok.export_and_verify_glb(obj, Path("out/model.glb"), max_tris=250)
ok.render_four_angle_sheet(Path("out/model.glb"), Path("out/model-sheet.png"))
ok.render_wireframe(Path("out/model.glb"), Path("out/model-wire.png"))
```
