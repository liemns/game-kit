"""Runnable gold-standard Minimal Cute Origami Rabbit (164 tris, 512x512 cardstock UV).

CLI:
  blender -b --factory-startup --python-exit-code 1 -P origami_rabbit_cute.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import bmesh
import bpy

SCRIPTS_DIR = Path(__file__).resolve().parents[2] / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import origami_kit as ok

OUT_DIR = Path.cwd() / "out_origami_rabbit"

# Disjoint top-half UV bounds (0% overlap with bottom-half Smart UV Project)
FACE_X_MIN, FACE_X_MAX = -0.34, 0.34
FACE_Z_MIN, FACE_Z_MAX = 0.14, 0.86
FACE_UV = (0.04, 0.46, 0.54, 0.96)

EAR_X_MIN, EAR_X_MAX = 0.09, 0.39
EAR_Z_MIN, EAR_Z_MAX = 0.76, 1.46
EAR_R_UV = (0.54, 0.73, 0.54, 0.96)
EAR_L_UV = (0.77, 0.96, 0.54, 0.96)


def paint_rabbit_texture(tex_path: Path) -> None:
    canvas = ok.PaperTextureCanvas(size=512, base_hex="#F2EBDE", grain=6.0)
    face_world = (FACE_X_MIN, FACE_X_MAX, FACE_Z_MIN, FACE_Z_MAX)

    # Rosy cheeks
    for sx in (-1.0, 1.0):
        canvas.draw_ellipse_in_region(FACE_UV, face_world, sx * 0.210, 0.385, 0.056, 0.036, "#EA6C86")
        # Big expressive papercraft eyes + dark iris + white sparkle glint
        canvas.draw_ellipse_in_region(FACE_UV, face_world, sx * 0.178, 0.515, 0.068, 0.062, "#FFFFFF")
        canvas.draw_ellipse_in_region(FACE_UV, face_world, sx * 0.174, 0.514, 0.046, 0.044, "#232125")
        canvas.draw_ellipse_in_region(FACE_UV, face_world, sx * 0.156, 0.533, 0.017, 0.016, "#FFFFFF")

    # Upside-down coral-pink triangle nose + minimal 'w' smile
    canvas.draw_tri_in_region(FACE_UV, face_world, (-0.044, 0.470), (0.044, 0.470), (0.0, 0.415), "#DE5674")
    for a, b in (
        ((0.0, 0.415), (-0.022, 0.390)),
        ((-0.022, 0.390), (-0.042, 0.402)),
        ((0.0, 0.415), (0.022, 0.390)),
        ((0.022, 0.390), (0.042, 0.402)),
    ):
        canvas.draw_segment_in_region(FACE_UV, face_world, a, b, 0.0055, "#3C302E")

    # Pastel-pink inner-ear paper cutouts
    ear_world = (EAR_X_MIN, EAR_X_MAX, EAR_Z_MIN, EAR_Z_MAX)
    ear_p0, ear_p1, ear_p2, ear_p3, ear_tip = (0.145, 0.85), (0.215, 0.84), (0.225, 1.13), (0.330, 1.11), (0.305, 1.35)
    for ear_uv in (EAR_R_UV, EAR_L_UV):
        canvas.draw_tri_in_region(ear_uv, ear_world, ear_p0, ear_p2, ear_p3, "#EC94AC")
        canvas.draw_tri_in_region(ear_uv, ear_world, ear_p0, ear_p3, ear_p1, "#EC94AC")
        canvas.draw_tri_in_region(ear_uv, ear_world, ear_p2, ear_tip, ear_p3, "#EC94AC")

    canvas.save(tex_path)


def rabbit_hero_uv(poly, vco):
    c, n = poly.center, poly.normal
    if c.y < -0.45 and c.z > 0.14 and n.y < -0.25:
        tx = (vco.x - FACE_X_MIN) / (FACE_X_MAX - FACE_X_MIN)
        tz = (vco.z - FACE_Z_MIN) / (FACE_Z_MAX - FACE_Z_MIN)
        return (FACE_UV[0] + tx * (FACE_UV[1] - FACE_UV[0]), FACE_UV[2] + tz * (FACE_UV[3] - FACE_UV[2]))
    if c.z > 0.82 and abs(c.x) > 0.08 and n.y < -0.10:
        uv_box = EAR_R_UV if c.x > 0.0 else EAR_L_UV
        tx = (abs(vco.x) - EAR_X_MIN) / (EAR_X_MAX - EAR_X_MIN)
        tz = (vco.z - EAR_Z_MIN) / (EAR_Z_MAX - EAR_Z_MIN)
        return (uv_box[0] + tx * (uv_box[1] - uv_box[0]), uv_box[2] + tz * (uv_box[3] - uv_box[2]))
    return None


def build_origami_rabbit(mat: bpy.types.Material) -> bpy.types.Object:
    bm = bmesh.new()
    cl = bm.loops.layers.color.new("COLOR_0")

    # 1. Unified chubby papercraft body + head (80 tris)
    body_rings = [
        [(0.09, -0.65, 0.58), (0.17, -0.64, 0.49), (0.16, -0.65, 0.35), (0.08, -0.66, 0.28),
         (-0.08, -0.66, 0.28), (-0.16, -0.65, 0.35), (-0.17, -0.64, 0.49), (-0.09, -0.65, 0.58)],
        [(0.17, -0.44, 0.84), (0.31, -0.44, 0.67), (0.31, -0.45, 0.34), (0.18, -0.45, 0.16),
         (-0.18, -0.45, 0.16), (-0.31, -0.45, 0.34), (-0.31, -0.44, 0.67), (-0.17, -0.44, 0.84)],
        [(0.18, -0.14, 0.88), (0.34, -0.14, 0.68), (0.33, -0.14, 0.30), (0.19, -0.14, 0.14),
         (-0.19, -0.14, 0.14), (-0.33, -0.14, 0.30), (-0.34, -0.14, 0.68), (-0.18, -0.14, 0.88)],
        [(0.17, 0.22, 0.78), (0.34, 0.22, 0.60), (0.33, 0.22, 0.28), (0.18, 0.22, 0.14),
         (-0.18, 0.22, 0.14), (-0.33, 0.22, 0.28), (-0.34, 0.22, 0.60), (-0.17, 0.22, 0.78)],
        [(0.12, 0.50, 0.64), (0.25, 0.50, 0.49), (0.24, 0.50, 0.28), (0.12, 0.50, 0.17),
         (-0.12, 0.50, 0.17), (-0.24, 0.50, 0.28), (-0.25, 0.50, 0.49), (-0.12, 0.50, 0.64)],
    ]
    ok.add_lofted_rings(
        bm, body_rings, [["paper"] * 8 for _ in range(4)],
        cap_front_color="paper", cap_back_color="paper", color_layer=cl,
        front_tip=(0.0, -0.69, 0.43), back_tip=(0.0, 0.60, 0.39),
    )

    # 2. Wide flat-folded ears (28 tris)
    ear_verts = [
        (0.11, -0.26, 0.80), (0.24, -0.30, 0.78), (0.18, -0.32, 0.80), (0.17, -0.24, 0.78),
        (0.19, -0.28, 1.15), (0.37, -0.32, 1.12), (0.27, -0.31, 1.14), (0.28, -0.24, 1.13),
        (0.32, -0.37, 1.44),
    ]
    ear_faces = [
        (0, 2, 1), (0, 1, 3), (0, 4, 6), (0, 6, 2), (2, 6, 5), (2, 5, 1),
        (1, 5, 7), (1, 7, 3), (3, 7, 4), (3, 4, 0), (4, 8, 6), (6, 8, 5), (5, 8, 7), (7, 8, 4),
    ]
    ok.add_faceted_shell(bm, ear_verts, ear_faces, ["paper"] * 14, cl, mirror_x=True)

    # 3. Four stubby paper-tab legs (48 tris)
    leg_faces = [
        (0, 1, 2), (0, 2, 3), (0, 4, 5), (0, 5, 1), (1, 5, 6), (1, 6, 2),
        (2, 6, 7), (2, 7, 3), (3, 7, 4), (3, 4, 0), (4, 7, 6), (4, 6, 5),
    ]
    front_leg_verts = [
        (0.11, -0.34, 0.22), (0.24, -0.32, 0.22), (0.23, -0.18, 0.22), (0.11, -0.18, 0.22),
        (0.12, -0.36, 0.00), (0.22, -0.34, 0.00), (0.21, -0.22, 0.00), (0.12, -0.22, 0.00),
    ]
    back_leg_verts = [
        (0.12, 0.20, 0.24), (0.27, 0.22, 0.24), (0.25, 0.40, 0.24), (0.12, 0.40, 0.24),
        (0.13, 0.14, 0.00), (0.24, 0.16, 0.00), (0.23, 0.36, 0.00), (0.13, 0.36, 0.00),
    ]
    ok.add_faceted_shell(bm, front_leg_verts, leg_faces, ["paper"] * 12, cl, mirror_x=True)
    ok.add_faceted_shell(bm, back_leg_verts, leg_faces, ["paper"] * 12, cl, mirror_x=True)

    # 4. Compact folded puff tail (8 tris)
    tail_verts = [
        (0.0, 0.72, 0.40), (0.0, 0.56, 0.52), (0.12, 0.56, 0.39),
        (0.0, 0.57, 0.27), (-0.12, 0.56, 0.39), (0.0, 0.48, 0.39),
    ]
    tail_faces = [(0, 2, 1), (0, 3, 2), (0, 4, 3), (0, 1, 4), (5, 1, 2), (5, 2, 3), (5, 3, 4), (5, 4, 1)]
    ok.add_faceted_shell(bm, tail_verts, tail_faces, ["paper"] * 8, cl)

    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    mesh = bpy.data.meshes.new("Origami_Rabbit_Tex_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new("Origami_Rabbit_Textured", mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    ok.project_hero_and_pack_rest(obj, rabbit_hero_uv)
    return obj


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    tex_path = OUT_DIR / "origami-rabbit-tex.png"
    glb_path = OUT_DIR / "origami-rabbit-textured.glb"
    paint_rabbit_texture(tex_path)

    ok.reset_scene()
    mat = ok.make_textured_paper_material(tex_path)
    ob = build_origami_rabbit(mat)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_DIR / "origami-rabbit-textured.blend"))

    metrics = ok.export_and_verify_glb(ob, glb_path, max_tris=250)
    (OUT_DIR / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    ok.render_four_angle_sheet(glb_path, OUT_DIR / "origami-rabbit-sheet.png", auto_frame=False)
    ok.render_wireframe(glb_path, OUT_DIR / "origami-rabbit-wire.png", label=f"RABBIT {metrics['triangles']} TRIS")
    print("DONE:", json.dumps(metrics))


if __name__ == "__main__":
    main()
