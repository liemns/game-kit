"""Runnable gold-standard Predatory Boss Origami Dragon (~680 tris, 512x512 UV).

CLI:
  blender -b --factory-startup --python-exit-code 1 -P origami_dragon_boss.py
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import bmesh
import bpy

SCRIPTS_DIR = Path(__file__).resolve().parents[2] / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import origami_kit as ok

OUT_DIR = Path.cwd() / "out_origami_dragon"

HEAD_Y_MIN, HEAD_Y_MAX = -1.66, -0.96
HEAD_Z_MIN, HEAD_Z_MAX = 0.88, 1.28
HEAD_R_UV = (0.04, 0.24, 0.54, 0.96)
HEAD_L_UV = (0.26, 0.46, 0.54, 0.96)

WING_X_MIN, WING_X_MAX = 0.14, 1.66
WING_Z_MIN, WING_Z_MAX = 0.16, 1.54
WING_UV = (0.54, 0.96, 0.54, 0.96)

BOX_FACES = [
    (0, 1, 2), (0, 2, 3), (0, 4, 5), (0, 5, 1), (1, 5, 6), (1, 6, 2),
    (2, 6, 7), (2, 7, 3), (3, 7, 4), (3, 4, 0), (4, 7, 6), (4, 6, 5),
]
PYR_FACES = [(0, 2, 1), (0, 3, 2), (0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]


def paint_boss_dragon_texture(tex_path: Path) -> None:
    canvas = ok.PaperTextureCanvas(size=512, base_hex="#2A4842", grain=8.0)
    # Top-right sage wing cardstock; bottom-half palette bands for obsidian, crimson, fangs, belly gold, emerald
    canvas.fill_uv_rect(0.50, 1.00, 0.50, 1.00, "#88A892", grain=8.0)
    canvas.fill_uv_rect(0.00, 0.25, 0.00, 0.50, "#1A191E", grain=4.0)
    canvas.fill_uv_rect(0.25, 0.45, 0.00, 0.50, "#6E1E2E", grain=5.0)
    canvas.fill_uv_rect(0.45, 0.63, 0.00, 0.50, "#F4F0E8", grain=3.0)
    canvas.fill_uv_rect(0.63, 0.81, 0.00, 0.50, "#CFC28A", grain=8.0)
    canvas.fill_uv_rect(0.81, 1.00, 0.00, 0.50, "#2A4842", grain=8.0)

    head_world = (HEAD_Y_MIN, HEAD_Y_MAX, HEAD_Z_MIN, HEAD_Z_MAX)
    for huv in (HEAD_R_UV, HEAD_L_UV):
        canvas.draw_segment_in_region(huv, head_world, (-1.32, 1.09), (-1.10, 1.17), 0.014, "#13201D")
        canvas.draw_ellipse_in_region(huv, head_world, -1.21, 1.10, 0.052, 0.024, "#FFDC28", angle_rad=0.28)
        canvas.draw_ellipse_in_region(huv, head_world, -1.21, 1.10, 0.011, 0.022, "#0E0E10", angle_rad=0.28)
        canvas.draw_segment_in_region(huv, head_world, (-1.58, 1.01), (-1.53, 1.03), 0.008, "#13201D")

    wing_world = (WING_X_MIN, WING_X_MAX, WING_Z_MIN, WING_Z_MAX)
    for p0, p1 in (((0.88, 1.38), (1.62, 0.34)), ((0.88, 1.38), (1.36, 0.24)), ((0.88, 1.38), (1.06, 0.34)), ((0.20, 0.72), (0.88, 1.38))):
        canvas.draw_segment_in_region(WING_UV, wing_world, p0, p1, 0.014, "#182522")

    canvas.save(tex_path)


def _make_ring(cx: float, cy: float, cz: float, rx: float, rz_top: float, rz_bot: float) -> list[tuple[float, float, float]]:
    return [
        (cx + rx * 0.42, cy, cz + rz_top), (cx + rx, cy, cz + rz_top * 0.25),
        (cx + rx * 0.85, cy, cz - rz_bot * 0.45), (cx + rx * 0.38, cy, cz - rz_bot),
        (cx - rx * 0.38, cy, cz - rz_bot), (cx - rx * 0.85, cy, cz - rz_bot * 0.45),
        (cx - rx, cy, cz + rz_top * 0.25), (cx - rx * 0.42, cy, cz + rz_top),
    ]


def _emit_shell(bm, verts, faces, cl, part_layer, pid: int, mirror_x: bool = False) -> None:
    prev = len(bm.faces)
    ok.add_faceted_shell(bm, verts, faces, ["#FFFFFF"] * len(faces), cl, mirror_x=mirror_x)
    bm.faces.ensure_lookup_table()
    for f in bm.faces[prev:]:
        f[part_layer] = pid


def _emit_loft(bm, rings, cl, part_layer, pid: int, front_tip, back_tip, belly_pid: int | None = None) -> None:
    prev = len(bm.faces)
    ok.add_lofted_rings(
        bm, rings, [["#FFFFFF"] * len(rings[0]) for _ in range(len(rings) - 1)],
        "#FFFFFF", "#FFFFFF", cl, front_tip=front_tip, back_tip=back_tip,
    )
    bm.faces.ensure_lookup_table()
    for f in bm.faces[prev:]:
        f[part_layer] = belly_pid if (belly_pid is not None and f.normal.z < -0.35) else pid


def build_boss_dragon(mat: bpy.types.Material) -> bpy.types.Object:
    bm = bmesh.new()
    cl = bm.loops.layers.color.new("COLOR_0")
    part_layer = bm.faces.layers.int.new("part_id")

    body_rings = [
        _make_ring(0.0, -1.04, 1.04, 0.09, 0.10, 0.10),
        _make_ring(0.0, -0.78, 0.86, 0.12, 0.14, 0.14),
        _make_ring(0.0, -0.52, 0.64, 0.17, 0.18, 0.20),
        _make_ring(0.0, -0.26, 0.56, 0.24, 0.22, 0.26),
        _make_ring(0.0, 0.14, 0.54, 0.19, 0.19, 0.20),
        _make_ring(0.0, 0.52, 0.52, 0.20, 0.19, 0.20),
        _make_ring(0.0, 0.94, 0.42, 0.10, 0.11, 0.11),
        _make_ring(0.10, 1.36, 0.36, 0.055, 0.06, 0.06),
        _make_ring(0.24, 1.72, 0.48, 0.025, 0.03, 0.03),
    ]
    _emit_loft(bm, body_rings, cl, part_layer, 0, (0.0, -1.14, 1.05), (0.30, 1.88, 0.56), belly_pid=6)

    spade = [(0.22, 1.68, 0.48), (0.40, 1.78, 0.46), (0.34, 2.04, 0.62), (0.14, 1.82, 0.48), (0.26, 1.80, 0.56), (0.26, 1.80, 0.42)]
    _emit_shell(bm, spade, [(4, 0, 1), (4, 1, 2), (4, 2, 3), (4, 3, 0), (5, 1, 0), (5, 2, 1), (5, 3, 2), (5, 0, 3)], cl, part_layer, 3)

    skull_rings = [
        _make_ring(0.0, -1.56, 1.01, 0.055, 0.055, 0.035),
        _make_ring(0.0, -1.32, 1.07, 0.095, 0.085, 0.045),
        _make_ring(0.0, -1.10, 1.10, 0.125, 0.105, 0.055),
        _make_ring(0.0, -0.96, 1.08, 0.120, 0.095, 0.065),
    ]
    _emit_loft(bm, skull_rings, cl, part_layer, 1, (0.0, -1.65, 0.99), (0.0, -0.90, 1.07))

    _emit_shell(bm, [(0.06, -1.04, 1.03), (0.09, -1.04, 0.97), (-0.09, -1.04, 0.97), (-0.06, -1.04, 1.03), (0.04, -1.56, 0.85), (0.05, -1.56, 0.80), (-0.05, -1.56, 0.80), (-0.04, -1.56, 0.85)], BOX_FACES, cl, part_layer, 0)
    _emit_shell(bm, [(0.06, -1.06, 1.04), (0.06, -1.06, 0.99), (-0.06, -1.06, 0.99), (-0.06, -1.06, 1.04), (0.03, -1.46, 0.88), (0.03, -1.46, 0.84), (-0.03, -1.46, 0.84), (-0.03, -1.46, 0.88)], BOX_FACES, cl, part_layer, 4)

    for fy, fz, fh in ((-1.52, 1.02, -0.12), (-1.36, 1.05, -0.105)):
        _emit_shell(bm, [(0.035, fy - 0.02, fz), (0.055, fy - 0.02, fz), (0.05, fy + 0.02, fz), (0.03, fy + 0.02, fz), (0.042, fy, fz + fh)], PYR_FACES, cl, part_layer, 5, mirror_x=True)
    _emit_shell(bm, [(0.03, -1.50, 0.83), (0.048, -1.50, 0.83), (0.045, -1.46, 0.83), (0.028, -1.46, 0.83), (0.038, -1.48, 0.90)], PYR_FACES, cl, part_layer, 5, mirror_x=True)

    _emit_shell(bm, [(0.06, -1.06, 1.15), (0.11, -1.06, 1.13), (0.10, -0.96, 1.10), (0.06, -0.96, 1.12), (0.20, -0.58, 1.46), (0.23, -0.58, 1.43), (0.22, -0.55, 1.41), (0.19, -0.55, 1.44)], BOX_FACES, cl, part_layer, 3, mirror_x=True)
    _emit_shell(bm, [(0.09, -1.02, 1.03), (0.12, -1.02, 1.00), (0.11, -0.96, 0.97), (0.08, -0.96, 1.00), (0.22, -0.78, 1.06)], PYR_FACES, cl, part_layer, 3, mirror_x=True)

    for spar in (
        [(0.14, -0.34, 0.66), (0.22, -0.34, 0.62), (0.22, -0.22, 0.62), (0.14, -0.22, 0.66), (0.46, -0.20, 1.24), (0.52, -0.18, 1.18), (0.50, -0.10, 1.16), (0.44, -0.12, 1.22)],
        [(0.44, -0.18, 1.22), (0.50, -0.16, 1.18), (0.48, -0.10, 1.16), (0.44, -0.12, 1.20), (0.86, -0.24, 1.40), (0.90, -0.22, 1.36), (0.88, -0.16, 1.34), (0.84, -0.18, 1.38)],
        [(0.84, -0.22, 1.38), (0.90, -0.20, 1.35), (0.88, -0.16, 1.33), (0.84, -0.18, 1.36), (1.62, 0.14, 0.34), (1.65, 0.16, 0.32), (1.63, 0.19, 0.31), (1.60, 0.17, 0.33)],
    ):
        _emit_shell(bm, spar, BOX_FACES, cl, part_layer, 0, mirror_x=True)
    _emit_shell(bm, [(0.85, -0.24, 1.39), (0.90, -0.24, 1.36), (0.88, -0.17, 1.35), (0.84, -0.17, 1.38), (0.95, -0.44, 1.50)], PYR_FACES, cl, part_layer, 3, mirror_x=True)

    wing_mem_verts = [
        (0.18, -0.22, 0.65), (0.18, 0.34, 0.56), (0.48, -0.14, 1.19), (0.88, -0.19, 1.37),
        (1.63, 0.16, 0.34), (1.36, 0.32, 0.24), (1.06, 0.38, 0.34), (0.68, 0.38, 0.44),
        (0.18, -0.22, 0.62), (0.18, 0.34, 0.53), (0.48, -0.14, 1.16), (0.88, -0.19, 1.34),
        (1.63, 0.16, 0.31), (1.36, 0.32, 0.21), (1.06, 0.38, 0.31), (0.68, 0.38, 0.41),
    ]
    wing_mem_faces = [
        (0, 2, 7), (0, 7, 1), (2, 3, 6), (2, 6, 7), (3, 5, 6), (3, 4, 5),
        (8, 15, 10), (8, 9, 15), (10, 14, 11), (10, 15, 14), (11, 14, 13), (11, 13, 12),
        (0, 8, 10), (0, 10, 2), (2, 10, 11), (2, 11, 3), (3, 11, 12), (3, 12, 4),
        (4, 12, 13), (4, 13, 5), (5, 13, 14), (5, 14, 6), (6, 14, 15), (6, 15, 7),
        (7, 15, 9), (7, 9, 1), (1, 9, 8), (1, 8, 0),
    ]
    _emit_shell(bm, wing_mem_verts, wing_mem_faces, cl, part_layer, 2, mirror_x=True)

    for leg in (
        [(0.16, -0.34, 0.50), (0.28, -0.34, 0.48), (0.27, -0.20, 0.48), (0.16, -0.20, 0.50), (0.20, -0.18, 0.24), (0.30, -0.18, 0.24), (0.29, -0.06, 0.24), (0.20, -0.06, 0.24)],
        [(0.20, -0.18, 0.28), (0.30, -0.18, 0.28), (0.29, -0.06, 0.28), (0.20, -0.06, 0.28), (0.22, -0.38, 0.00), (0.32, -0.38, 0.00), (0.31, -0.24, 0.00), (0.22, -0.24, 0.00)],
        [(0.14, 0.34, 0.52), (0.27, 0.34, 0.50), (0.25, 0.54, 0.48), (0.14, 0.54, 0.50), (0.17, 0.48, 0.24), (0.27, 0.48, 0.24), (0.26, 0.62, 0.24), (0.17, 0.62, 0.24)],
        [(0.17, 0.48, 0.28), (0.27, 0.48, 0.28), (0.26, 0.62, 0.28), (0.17, 0.62, 0.28), (0.18, 0.28, 0.00), (0.28, 0.28, 0.00), (0.27, 0.42, 0.00), (0.18, 0.42, 0.00)],
    ):
        _emit_shell(bm, leg, BOX_FACES, cl, part_layer, 0, mirror_x=True)

    for tx_off, ty_front in ((0.24, -0.36), (0.27, -0.36), (0.30, -0.36), (0.20, 0.30), (0.23, 0.30), (0.26, 0.30)):
        _emit_shell(bm, [(tx_off - 0.011, ty_front + 0.03, 0.06), (tx_off + 0.011, ty_front + 0.03, 0.06), (tx_off + 0.011, ty_front + 0.03, 0.004), (tx_off - 0.011, ty_front + 0.03, 0.004), (tx_off, ty_front - 0.11, 0.00)], PYR_FACES, cl, part_layer, 3, mirror_x=True)

    for sx, sy, sz, sh in ((0.0, -0.84, 1.00, 0.12), (0.0, -0.62, 0.84, 0.14), (0.0, -0.38, 0.76, 0.16), (0.0, -0.14, 0.72, 0.17), (0.0, 0.12, 0.68, 0.16), (0.0, 0.38, 0.66, 0.15), (0.0, 0.66, 0.60, 0.13), (0.04, 0.98, 0.48, 0.11), (0.11, 1.32, 0.40, 0.09), (0.20, 1.62, 0.46, 0.08)):
        _emit_shell(bm, [(sx, sy - 0.06, sz - 0.05), (sx + 0.03, sy, sz - 0.05), (sx, sy + 0.07, sz - 0.05), (sx - 0.03, sy, sz - 0.05), (sx, sy + 0.05, sz + sh)], PYR_FACES, cl, part_layer, 3)

    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    mesh = bpy.data.meshes.new("Origami_Boss_Dragon_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    ob = bpy.data.objects.new("Origami_Dragon", mesh)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat)

    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66.0), island_margin=0.03)
    bpy.ops.object.mode_set(mode="OBJECT")
    ob.select_set(False)

    me = ob.data
    part_attr = me.attributes["part_id"].data
    uv_layer = me.uv_layers.active.data
    for pi, poly in enumerate(me.polygons):
        pid = part_attr[pi].value
        c, n = poly.center, poly.normal
        if pid == 1 and abs(n.x) > 0.25:
            huv = HEAD_R_UV if c.x >= 0.0 else HEAD_L_UV
            for li in poly.loop_indices:
                vco = me.vertices[me.loops[li].vertex_index].co
                ty = (vco.y - HEAD_Y_MIN) / (HEAD_Y_MAX - HEAD_Y_MIN)
                tz = (vco.z - HEAD_Z_MIN) / (HEAD_Z_MAX - HEAD_Z_MIN)
                uv_layer[li].uv = (huv[0] + ty * (huv[1] - huv[0]), huv[2] + tz * (huv[3] - huv[2]))
        elif pid == 2 and abs(n.z) > 0.25:
            for li in poly.loop_indices:
                vco = me.vertices[me.loops[li].vertex_index].co
                tx = (abs(vco.x) - WING_X_MIN) / (WING_X_MAX - WING_X_MIN)
                tz = (vco.z - WING_Z_MIN) / (WING_Z_MAX - WING_Z_MIN)
                uv_layer[li].uv = (WING_UV[0] + tx * (WING_UV[1] - WING_UV[0]), WING_UV[2] + tz * (WING_UV[3] - WING_UV[2]))
        elif pid == 2:
            for li in poly.loop_indices:
                u, v = uv_layer[li].uv
                uv_layer[li].uv = (0.55 + u * 0.40, 0.54 + v * 0.08)
        else:
            band = {3: (0.04, 0.19), 4: (0.27, 0.16), 5: (0.47, 0.14), 6: (0.65, 0.14)}.get(pid, (0.83, 0.14))
            for li in poly.loop_indices:
                u, v = uv_layer[li].uv
                uv_layer[li].uv = (band[0] + u * band[1], 0.04 + v * 0.42)
    return ob


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    tex_path = OUT_DIR / "origami-dragon-tex.png"
    glb_path = OUT_DIR / "origami-dragon.glb"
    paint_boss_dragon_texture(tex_path)

    ok.reset_scene()
    mat = ok.make_textured_paper_material(tex_path, name="Origami_Boss_Dragon_Mat")
    ob = build_boss_dragon(mat)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_DIR / "origami-dragon.blend"))

    metrics = ok.export_and_verify_glb(ob, glb_path, max_tris=750)
    (OUT_DIR / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    ok.render_four_angle_sheet(glb_path, OUT_DIR / "origami-dragon-sheet.png", auto_frame=True)
    ok.render_wireframe(glb_path, OUT_DIR / "origami-dragon-wire.png", label=f"DRAGON {metrics['triangles']} TRIS")
    print("DONE:", json.dumps(metrics))


if __name__ == "__main__":
    main()
