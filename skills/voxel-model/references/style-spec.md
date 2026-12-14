# Sharp Voxel 3D Style Specification

This specification defines how to author 0-bevel Crossy Road / Pokémon Quest-style sharp voxel 3D models in Blender 5.x using `scripts/voxel_kit.py`.

## 1. Core Geometry Rules

- **0-Bevel Sharp Boxes**: Every primitive is a sharp 12-triangle box (`m.box(...)`) with `use_smooth = False`. Never apply Bevel modifiers or Subdivision Surface.
- **Axes & Grounding**: Blender coordinates (`+X` right, `-Y` front-facing, `+Z` up). Grounded so `min_z == 0.0`.
- **Triangle Budget**: Strict `<= 1000` triangles on independent GLB re-import.
  - Standard/cute creatures: `140–450` tris.
  - Heroic boss creatures: `350–850` tris.

## 2. Eye & Face Rules

- **Black-Only Pixel Eyes**: Use `m.eyes(x, y, z, ...)` which places `#141618` (`eye`) voxel blocks.
- **NEVER** add white sclera, white eye glints, or glossy spheres unless explicitly requested by the project owner.

## 3. Proportions, Anatomy & Connectivity

- **Distinct Silhouettes & Limb Counts**: Match the species' true limb count (`0/2/4/6/8`) and clear silhouette without generic placeholders.
- **Thick Connected Necks & Roots**: Neck, head, limb, wing, horn, and tail boxes MUST overlap their parent support box by `>= 0.015` (no flush or floating parts).
- **Angled Limbs / Wings**: Use `m.add_limb_seg(name, color_key, p0, p1, thickness_x, thickness_y, bone, pad=0.02)` so rotated segments meet cleanly at knees/elbows without gaps.
- **15-Axis 3D OBB SAT Check**: `check_obb_connectivity(parts, min_penetration=0.002)` verifies that all boxes form `1` connected component (`detached_parts == []`).

## 4. Material, Color & Anti-Z-Fighting

- **Single Mesh & Single Material**: All boxes are joined into 1 mesh with 1 `Principled BSDF` material named `Animal_VertexPalette` (`Roughness = 0.78`, `Metallic = 0.0`) reading a `BYTE_COLOR` `CORNER` color attribute named `Palette`.
- **Linear Color Space**: Hex palette entries are converted from sRGB to linear RGBA before writing to `Palette`.
- **Anti-Z-Fighting**: Always run `resolve_coplanar_overlaps(parts, eps=0.005, nudge=0.008)` before joining so overlapping boxes never share coplanar faces.

## 5. Physical Sizing, Rigging & NLA Animation

- **Uniform Physical Sizing**: Scale uniformly to `target_metres * units_per_metre` (`1.4 units/m`, `playerHeight = 2.45`), clamped to `min_height = 0.6125` (25% of player height).
- **Armature**: Root bone `Body` with child bones (`Head`, `Tail`, `Leg_L`/`Leg_R`/`Leg_FL`/`Leg_FR`/`Leg_BL`/`Leg_BR`, `Arm_L`/`Arm_R`, `Wing_L`/`Wing_R`).
- **Closed 24 fps NLA Clips**:
  - `Idle`: frames `1..49`
  - `Move`: frames `1..41`
  - Both clips use `LINEAR` keyframe interpolation on Blender 5.x `action_slot` channelbags and clamp `Body` height per frame so the lowest vertex stays at `z == 0`.
- **Independent GLB Re-Import QA**: Re-import the exported `.glb` into a clean scene, assert `1` rigged mesh, `1` armature, `1` material, `<= 1000` tris, and verify all 9 phases (`0..8`) of each NLA track by binding `action` and `action_slot` (`loop_err < 1e-3`, `motion > 1e-4`).

## 6. Why LLMs Fail & What to Avoid

- **Do NOT** add bevels, smooth shading, or high-poly spheres.
- **Do NOT** add white eye sclera or glints; keep eyes `#141618` black-only pixel boxes.
- **Do NOT** stack coplanar patches (stripes, spots, eyes) on top of a body box without `resolve_coplanar_overlaps`.
- **Do NOT** leave rotated limbs/wings disconnected from their parent box; use `add_limb_seg` and verify with `check_obb_connectivity`.
- **Do NOT** rely on NLA evaluation alone for QA; explicitly bind `action` + `action_slot` during the 9-phase re-import check.

## 7. Visual References & Runnable Gold-Standard Examples

Always inspect these bundled reference boards before writing geometry, and compare your rendered 4-angle studio sheet against them:

- **Visual Reference Boards (`references/images/`)**:
  - `references/images/ref-voxel-cute-sheet.png` — 4x2 grid of **Cute Sharp Voxel** creatures (`RABBIT`, `FOX`, `OWL`, `DEER`, `FROG`, `BEAR`, `BADGER`, `SNAIL`): chunky cubic head-to-body ratios (`~1:1` head-to-torso width), stubby limbs, broad clean color blocks, `#141618` black-only pixel eyes.
  - `references/images/ref-voxel-boss-sheet.png` — 4x2 grid of **Heroic Boss Sharp Voxel** creatures (`BONE WARRIOR`, `BELL WARDEN`, `CRYPT BAT`, `GLASS ANGEL`, `WESTERN DRAGON`, `CRYSTAL DRAGON`, `VIOLET DRAGON`, `HORNED DRAGON`): `500–920` tris, layered armor/ribs/pauldrons, arched wing frames, glowing accents, thick connected necks.
- **Runnable Blender Examples (`references/examples/`)**:
  - `references/examples/voxel_cute_animals.py` — complete runnable builders for `rabbit`, `fox`, `owl`, `deer`, `frog` using `voxel_kit.py`.
  - `references/examples/voxel_heroic_boss.py` — complete runnable builders for `crypt-bat`, `bone-warrior`, `bell-warden`, `crystal-dragon` using `voxel_kit.py`.

## 8. Minimal Blender Script Template

```python
import sys
from pathlib import Path

KIT_DIR = Path("<plugin-root>/skills/voxel-model/scripts")
sys.path.insert(0, str(KIT_DIR))
import voxel_kit as vk

def build_fox():
    m = vk.SharpVoxelModel({
        "fur": "#E86A28",
        "cream": "#F4EFE6",
        "dark": "#222428",
    })
    m.set_body_pivot((0.0, 0.0, 0.36))
    m.add_bone("Head", (0.0, -0.30, 0.52), "Body")
    m.box("body", "fur", (0.0, 0.06, 0.40), (0.50, 0.68, 0.42), "Body")
    m.box("head", "fur", (0.0, -0.34, 0.68), (0.56, 0.50, 0.46), "Head")
    m.eyes(0.18, -0.58, 0.72, bone="Head")
    # Legs, ears, snout, tail...
    return m

report = vk.build_and_export_voxel(
    slug="fox",
    author_fn=build_fox,
    out_dir=Path("out"),
    gait="quad",
    target_axis="height",
    target_metres=0.55,
)
vk.render_four_angle_sheet(Path("out/fox.glb"), Path("out/fox-sheet.png"))
```
