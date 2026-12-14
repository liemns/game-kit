"""Reusable Blender 5.x toolkit for 0-bevel Sharp Voxel 3D models.

Zero external pip dependencies (Python stdlib + Blender bpy/bmesh/mathutils).
Implements SharpVoxelModel, coplanar overlap nudging, 15-axis 3D OBB SAT
connectivity verification, Armature + closed NLA Idle/Move clips, and 9-phase
independent GLB re-import QA.
"""

from __future__ import annotations

import hashlib
import math
import struct
import zlib
from pathlib import Path

import bpy
from mathutils import Euler, Matrix, Vector

FONT_5X7: dict[str, list[str]] = {
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11100", "10010", "10001", "10001", "10001", "10010", "11100"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "/": ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
}


def linear(v: float) -> float:
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def hex_to_linear_rgba(hex_str: str) -> tuple[float, float, float, float]:
    h = hex_str.lstrip("#")
    return (
        linear(int(h[0:2], 16) / 255.0),
        linear(int(h[2:4], 16) / 255.0),
        linear(int(h[4:6], 16) / 255.0),
        1.0,
    )


def reset_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = 24
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.preferences.filepaths.save_version = 0


# ==============================================================================
# SHARP VOXEL MODEL BUILDER
# ==============================================================================

class SharpVoxelModel:
    """Authoring helper for 0-bevel Crossy/Pokemon-Quest voxel models (X right, -Y front, Z up)."""

    def __init__(self, palette: dict[str, str]) -> None:
        self.palette = dict(palette)
        self.palette.setdefault("eye", "141618")
        self.parts: list[bpy.types.Object] = []
        self.materials: dict[str, bpy.types.Material] = {}
        self.bones: list[tuple[str, tuple[float, float, float], str | None]] = [("Body", (0.0, 0.0, 0.6), None)]

    def set_body_pivot(self, pos: tuple[float, float, float]) -> None:
        self.bones[0] = ("Body", pos, None)

    def add_bone(self, name: str, pos: tuple[float, float, float], parent: str = "Body") -> None:
        for i, (bn, _, _) in enumerate(self.bones):
            if bn == name:
                self.bones[i] = (name, pos, parent)
                return
        self.bones.append((name, pos, parent))

    def _mat(self, color_key: str) -> bpy.types.Material:
        if color_key not in self.materials:
            m = bpy.data.materials.new(color_key)
            m.use_nodes = True
            rgba = hex_to_linear_rgba(self.palette[color_key])
            m.diffuse_color = rgba
            bsdf = m.node_tree.nodes.get("Principled BSDF")
            bsdf.inputs["Base Color"].default_value = rgba
            bsdf.inputs["Roughness"].default_value = 0.28 if color_key == "eye" else 0.78
            bsdf.inputs["Metallic"].default_value = 0.0
            self.materials[color_key] = m
        return self.materials[color_key]

    def box(
        self,
        name: str,
        color_key: str,
        center: tuple[float, float, float],
        size: tuple[float, float, float],
        bone: str = "Body",
        rot_deg: tuple[float, float, float] = (0.0, 0.0, 0.0),
    ) -> bpy.types.Object:
        """Add a sharp 12-tri voxel box (0 bevels)."""
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=center)
        obj = bpy.context.object
        obj.name = name
        obj.scale = size
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        if any(abs(a) > 1e-4 for a in rot_deg):
            obj.rotation_euler = Euler([math.radians(a) for a in rot_deg], "XYZ")
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        for p in obj.data.polygons:
            p.use_smooth = False
        obj.data.materials.append(self._mat(color_key))
        obj.vertex_groups.new(name=bone).add(list(range(len(obj.data.vertices))), 1.0, "REPLACE")
        self.parts.append(obj)
        return obj

    def add_limb_seg(
        self,
        name: str,
        color_key: str,
        p0: tuple[float, float, float],
        p1: tuple[float, float, float],
        thickness_x: float,
        thickness_y: float,
        bone: str = "Body",
        pad: float = 0.02,
    ) -> bpy.types.Object:
        """Place and orient a 0-bevel box cleanly between 3D endpoints p0 and p1 with joint overlap."""
        v0 = Vector(p0)
        v1 = Vector(p1)
        delta = v1 - v0
        length = delta.length
        assert length > 1e-5, f"{name}: zero-length limb segment"
        center = (v0 + v1) * 0.5
        quat = Vector((0.0, 0.0, 1.0)).rotation_difference(delta.normalized())
        rot_deg = tuple(math.degrees(a) for a in quat.to_euler("XYZ"))
        return self.box(name, color_key, tuple(center), (thickness_x, thickness_y, length + pad), bone=bone, rot_deg=rot_deg)

    def eyes(
        self,
        x: float,
        y: float,
        z: float,
        w: float = 0.11,
        h: float = 0.10,
        d: float = 0.07,
        bone: str = "Head",
    ) -> None:
        """Black-only pixel eyes (#141618)."""
        for s, suf in [(-1, "L"), (1, "R")]:
            self.box(f"eye_{suf}", "eye", (s * x, y, z), (w, d, h), bone)


# ==============================================================================
# COPLANAR OVERLAP & 15-AXIS 3D OBB SAT CONNECTIVITY
# ==============================================================================

def resolve_coplanar_overlaps(part_objs: list[bpy.types.Object], eps: float = 0.005, nudge: float = 0.008) -> None:
    """Nudge coplanar faces on smaller overlapping boxes outward to prevent z-fighting."""
    def _aabb(obj):
        pts = obj.data.vertices
        xs = [v.co.x for v in pts]
        ys = [v.co.y for v in pts]
        zs = [v.co.z for v in pts]
        return [min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)]

    def _vol(b):
        return max(1e-9, (b[1] - b[0]) * (b[3] - b[2]) * (b[5] - b[4]))

    ordered = sorted(part_objs, key=lambda o: _vol(_aabb(o)), reverse=True)
    for _ in range(2):
        aabbs = [_aabb(o) for o in ordered]
        for i in range(len(ordered)):
            ba = aabbs[i]
            for j in range(i + 1, len(ordered)):
                obj_b = ordered[j]
                bb = aabbs[j]
                for ax in range(3):
                    o1, o2 = (ax + 1) % 3, (ax + 2) % 3
                    ov1 = min(ba[2 * o1 + 1], bb[2 * o1 + 1]) - max(ba[2 * o1], bb[2 * o1])
                    ov2 = min(ba[2 * o2 + 1], bb[2 * o2 + 1]) - max(ba[2 * o2], bb[2 * o2])
                    if ov1 <= eps or ov2 <= eps:
                        continue
                    for side in (0, 1):
                        idx = 2 * ax + side
                        if abs(ba[idx] - bb[idx]) < eps:
                            target_val = bb[idx]
                            delta = -nudge if side == 0 else nudge
                            for v in obj_b.data.vertices:
                                if abs(v.co[ax] - target_val) < eps:
                                    v.co[ax] += delta
                            bb[idx] += delta
                            obj_b.data.update()


def _part_obb(obj: bpy.types.Object) -> tuple[Vector, list[Vector], list[float]]:
    """Compute oriented bounding box (center, 3 orthonormal axes, 3 half-extents) for a box mesh."""
    pts = [v.co.copy() for v in obj.data.vertices]
    center = sum(pts, Vector((0.0, 0.0, 0.0))) / len(pts)
    polys = obj.data.polygons
    axes: list[Vector] = []
    for p in polys:
        n = p.normal.normalized()
        if all(abs(n.dot(a)) < 0.95 for a in axes):
            axes.append(n)
        if len(axes) == 3:
            break
    while len(axes) < 3:
        fallback = [Vector((1.0, 0.0, 0.0)), Vector((0.0, 1.0, 0.0)), Vector((0.0, 0.0, 1.0))][len(axes)]
        if all(abs(fallback.dot(a)) < 0.95 for a in axes):
            axes.append(fallback)
        else:
            axes.append(axes[0].cross(Vector((0.0, 0.0, 1.0))).normalized() if abs(axes[0].z) < 0.9 else Vector((1.0, 0.0, 0.0)))
    # Gram-Schmidt orthonormalize
    u0 = axes[0].normalized()
    u1 = (axes[1] - u0 * axes[1].dot(u0)).normalized()
    u2 = u0.cross(u1).normalized()
    ortho = [u0, u1, u2]
    extents = [max(abs((p - center).dot(ax)) for p in pts) for ax in ortho]
    return center, ortho, extents


def _obb_penetration(obb_a, obb_b) -> float:
    """Return minimum penetration depth across 15 SAT axes (> 0 means overlapping)."""
    ca, ua, ea = obb_a
    cb, ub, eb = obb_b
    t = cb - ca
    test_axes = list(ua) + list(ub)
    for a in ua:
        for b in ub:
            c = a.cross(b)
            if c.length_squared > 1e-10:
                test_axes.append(c.normalized())

    min_pen = float("inf")
    for axis in test_axes:
        ra = sum(ea[i] * abs(ua[i].dot(axis)) for i in range(3))
        rb = sum(eb[i] * abs(ub[i].dot(axis)) for i in range(3))
        pen = (ra + rb) - abs(t.dot(axis))
        if pen < min_pen:
            min_pen = pen
        if min_pen <= 0.0:
            return min_pen
    return min_pen


def check_obb_connectivity(part_objs: list[bpy.types.Object], min_penetration: float = 0.002) -> dict:
    """Check whether all box parts form 1 connected component via 15-axis 3D OBB SAT."""
    if not part_objs:
        return {"connected": False, "components": 0, "detached_parts": []}
    obbs = [_part_obb(o) for o in part_objs]
    n = len(part_objs)
    adj: list[list[int]] = [[] for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            if _obb_penetration(obbs[i], obbs[j]) >= min_penetration:
                adj[i].append(j)
                adj[j].append(i)

    visited = [False] * n
    comps: list[list[int]] = []
    for i in range(n):
        if visited[i]:
            continue
        stack = [i]
        comp = []
        visited[i] = True
        while stack:
            cur = stack.pop()
            comp.append(cur)
            for nb in adj[cur]:
                if not visited[nb]:
                    visited[nb] = True
                    stack.append(nb)
        comps.append(comp)

    comps.sort(key=len, reverse=True)
    detached = [part_objs[idx].name for comp in comps[1:] for idx in comp]
    return {"connected": len(comps) == 1, "components": len(comps), "detached_parts": detached}


# ==============================================================================
# BUILD, RIG, ANIMATE, EXPORT & 9-PHASE GLB RE-IMPORT QA
# ==============================================================================

def build_and_export_voxel(
    slug: str,
    author_fn,
    out_dir: Path,
    gait: str = "biped",
    target_axis: str = "height",
    target_metres: float = 0.8,
    units_per_metre: float = 1.4,
    min_height: float = 0.6125,
    max_tris: int = 1000,
    require_connected: bool = True,
    animate: bool = True,
) -> dict:
    """Run author_fn() -> SharpVoxelModel, ground, scale, verify OBBs, rig, export & verify GLB."""
    reset_scene()
    m: SharpVoxelModel = author_fn()
    parts = m.parts
    assert parts, f"{slug}: no parts authored"

    xs = [v.co.x for p in parts for v in p.data.vertices]
    ys = [v.co.y for p in parts for v in p.data.vertices]
    zs = [v.co.z for p in parts for v in p.data.vertices]
    cx = (min(xs) + max(xs)) * 0.5
    cy = (min(ys) + max(ys)) * 0.5
    z_min = min(zs)
    dims = (max(xs) - min(xs), max(ys) - min(ys), max(zs) - z_min)
    axis_idx = {"wingspan": 0, "length": 1, "height": 2}[target_axis]
    factor = max(target_metres * units_per_metre / max(1e-6, dims[axis_idx]), min_height / max(1e-6, dims[2]))

    for p in parts:
        for v in p.data.vertices:
            v.co.x = (v.co.x - cx) * factor
            v.co.y = (v.co.y - cy) * factor
            v.co.z = (v.co.z - z_min) * factor
        p.data.update()

    resolve_coplanar_overlaps(parts)
    conn = check_obb_connectivity(parts)
    if require_connected:
        assert conn["connected"], f"{slug}: detached parts {conn['detached_parts']} ({conn['components']} components)"

    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    mesh = bpy.context.object
    mesh.name = f"{slug}_Skin"
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    col_attr = mesh.data.color_attributes.new(name="Palette", type="BYTE_COLOR", domain="CORNER")
    for face in mesh.data.polygons:
        rgba = mesh.data.materials[face.material_index].diffuse_color
        for li in face.loop_indices:
            col_attr.data[li].color = rgba
    mesh.data.color_attributes.active_color = col_attr
    mesh.data.color_attributes.render_color_index = 0

    mat = bpy.data.materials.new("Animal_VertexPalette")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.78
    bsdf.inputs["Metallic"].default_value = 0.0
    vcol = mat.node_tree.nodes.new("ShaderNodeVertexColor")
    vcol.layer_name = "Palette"
    mat.node_tree.links.new(vcol.outputs["Color"], bsdf.inputs["Base Color"])
    mesh.data.materials.clear()
    mesh.data.materials.append(mat)
    for face in mesh.data.polygons:
        face.material_index = 0

    out_dir.mkdir(parents=True, exist_ok=True)
    blend_path = out_dir / f"{slug}.blend"
    glb_path = out_dir / f"{slug}.glb"

    if animate:
        arm_data = bpy.data.armatures.new(f"{slug}_Skeleton")
        rig = bpy.data.objects.new(slug.replace("-", "_"), arm_data)
        bpy.context.collection.objects.link(rig)
        bpy.ops.object.select_all(action="DESELECT")
        rig.select_set(True)
        bpy.context.view_layer.objects.active = rig
        bpy.ops.object.mode_set(mode="EDIT")
        for bname, pos, parent in m.bones:
            eb = arm_data.edit_bones.new(bname)
            eb.head = Vector(((pos[0] - cx) * factor, (pos[1] - cy) * factor, (pos[2] - z_min) * factor))
            eb.tail = eb.head + Vector((0.0, 0.0, 0.25 * factor))
            if parent:
                eb.parent = arm_data.edit_bones[parent]
        bpy.ops.object.mode_set(mode="OBJECT")

        mesh.parent = rig
        mod = mesh.modifiers.new("Animal_Skin", "ARMATURE")
        mod.object = rig

        rig.animation_data_create()
        rig.animation_data.use_nla = False
        for clip, last in [("Idle", 49), ("Move", 41)]:
            action = bpy.data.actions.new(clip)
            rig.animation_data.action = action
            for frame in range(1, last + 1, 2):
                bpy.context.scene.frame_set(frame)
                t = (frame - 1) / (last - 1)
                wave = math.sin(t * math.tau)
                for pb in rig.pose.bones:
                    pb.rotation_mode = "XYZ"
                    pb.location = (0.0, 0.0, 0.0)
                    pb.rotation_euler = (0.0, 0.0, 0.0)
                    pb.scale = (1.0, 1.0, 1.0)
                    if clip == "Idle":
                        if pb.name == "Body":
                            pb.rotation_euler.x = 0.015 * wave
                        elif pb.name == "Head":
                            pb.rotation_euler.x = 0.025 * wave
                        elif pb.name == "Tail":
                            pb.rotation_euler.z = 0.04 * wave
                        elif pb.name.startswith("Arm_"):
                            s = -1 if pb.name.endswith("L") else 1
                            pb.rotation_euler.y = s * 0.03 * wave
                        elif pb.name.startswith("Wing_"):
                            s = -1 if pb.name.endswith("L") else 1
                            pb.rotation_euler.y = s * 0.05 * wave
                    else:
                        if pb.name == "Body":
                            hop = 0.05 * factor if gait == "hop" else 0.028 * factor
                            pb.location.y = hop * (wave * wave)
                            pb.rotation_euler.x = (0.05 if gait == "hop" else 0.03) * abs(wave)
                        elif pb.name == "Head":
                            pb.rotation_euler.x = -0.025 * wave
                        elif pb.name == "Tail":
                            pb.rotation_euler.z = 0.12 * wave
                        elif pb.name.startswith("Arm_"):
                            s = -1 if pb.name.endswith("L") else 1
                            pb.rotation_euler.x = 0.14 * wave * s
                        elif pb.name.startswith("Wing_"):
                            s = -1 if pb.name.endswith("L") else 1
                            pb.rotation_euler.y = s * 0.18 * wave
                        elif pb.name.startswith("Leg_"):
                            s = -1 if pb.name.endswith("L") else 1
                            if gait == "hop":
                                pb.rotation_euler.x = 0.14 * wave
                            else:
                                if pb.name.startswith("Leg_B"):
                                    s = -s
                                pb.rotation_euler.x = -0.14 * wave * s
                    for ch in ("location", "rotation_euler", "scale"):
                        pb.keyframe_insert(ch, frame=frame)
                bpy.context.view_layer.update()
                ev = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get())
                tmp = ev.to_mesh()
                floor_z = min((ev.matrix_world @ v.co).z for v in tmp.vertices)
                ev.to_mesh_clear()
                rig.pose.bones["Body"].location.y -= floor_z
                rig.pose.bones["Body"].keyframe_insert("location", frame=frame)

            slot = rig.animation_data.action_slot
            for layer in action.layers:
                for strip in layer.strips:
                    bag = strip.channelbag(slot)
                    if bag:
                        for fc in bag.fcurves:
                            for kp in fc.keyframe_points:
                                kp.interpolation = "LINEAR"
            track = rig.animation_data.nla_tracks.new()
            track.name = clip
            track.strips.new(clip, 1, action)

        rig.animation_data.action = None
        rig.animation_data.use_nla = True
        bpy.context.scene.frame_set(1)

        bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
        bpy.ops.object.select_all(action="DESELECT")
        mesh.select_set(True)
        rig.select_set(True)
        bpy.context.view_layer.objects.active = rig
        bpy.ops.export_scene.gltf(
            filepath=str(glb_path),
            export_format="GLB",
            use_selection=True,
            export_animations=True,
            export_animation_mode="NLA_TRACKS",
            export_skins=True,
            export_yup=True,
            export_apply=False,
            export_optimize_animation_size=True,
            export_optimize_animation_keep_anim_armature=False,
        )
    else:
        bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
        bpy.ops.object.select_all(action="DESELECT")
        mesh.select_set(True)
        bpy.context.view_layer.objects.active = mesh
        bpy.ops.export_scene.gltf(filepath=str(glb_path), export_format="GLB", use_selection=True, export_yup=True)

    # Independent re-import verification
    reset_scene()
    bpy.ops.import_scene.gltf(filepath=str(glb_path))
    if animate:
        meshes = [o for o in bpy.context.scene.objects if o.type == "MESH" and any(m_.type == "ARMATURE" for m_ in o.modifiers)]
        rigs = [o for o in bpy.context.scene.objects if o.type == "ARMATURE"]
        assert len(meshes) == 1 and len(rigs) == 1, f"{slug}: expected 1 rigged mesh + 1 rig"
        emesh, erig = meshes[0], rigs[0]
    else:
        meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
        assert len(meshes) == 1, f"{slug}: expected 1 mesh"
        emesh, erig = meshes[0], None

    ev = emesh.evaluated_get(bpy.context.evaluated_depsgraph_get())
    data = ev.to_mesh()
    data.calc_loop_triangles()
    tris = len(data.loop_triangles)
    vs = [emesh.matrix_world @ v.co for v in data.vertices]
    ev.to_mesh_clear()

    assert tris <= max_tris, f"{slug}: exceeded {max_tris} tris ({tris})"
    assert len(emesh.data.materials) == 1, f"{slug}: expected 1 material"
    edims = [round(max(v[a] for v in vs) - min(v[a] for v in vs), 4) for a in range(3)]

    anim_names = []
    if animate and erig is not None:
        for track in erig.animation_data.nla_tracks:
            erig.animation_data.use_nla = False
            erig.animation_data.action = track.strips[0].action
            erig.animation_data.action_slot = track.strips[0].action_slot
            end_f = int(round(track.strips[0].action_frame_end))
            coords = []
            for phase in range(9):
                f = 1.0 + (end_f - 1) * phase / 8.0
                bpy.context.scene.frame_set(int(f), subframe=f - int(f))
                bpy.context.view_layer.update()
                em = emesh.evaluated_get(bpy.context.evaluated_depsgraph_get())
                td = em.to_mesh()
                coords.append([tuple(em.matrix_world @ v.co) for v in td.vertices])
                em.to_mesh_clear()
            loop_err = max(max(abs(a - b) for a, b in zip(p0, p1)) for p0, p1 in zip(coords[0], coords[-1]))
            motion = max(max(max(abs(a - b) for a, b in zip(p0, p1)) for p0, p1 in zip(coords[0], c)) for c in coords[1:-1])
            assert loop_err < 1e-3, f"{slug} {track.name}: open loop ({loop_err})"
            assert motion > 1e-4, f"{slug} {track.name}: static clip ({motion})"
            anim_names.append(track.name)

    raw = glb_path.read_bytes()
    return {
        "file": glb_path.name,
        "blend": blend_path.name,
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "triangles": tris,
        "meshes": 1,
        "materials": [emesh.data.materials[0].name],
        "dimensions": edims,
        "bones": len(erig.data.bones) if erig else 0,
        "animations": anim_names,
        "obb_connectivity": conn,
    }


# ==============================================================================
# STUDIO RENDERING (4-ANGLE SHEET)
# ==============================================================================

def _write_png_rgba(path: Path, w: int, h: int, rgba: bytearray) -> None:
    def chunk(tag: bytes, payload: bytes) -> bytes:
        return struct.pack(">I", len(payload)) + tag + payload + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF)

    raw_rows = bytearray()
    stride = w * 4
    for y in range(h):
        raw_rows.append(0)
        raw_rows.extend(rgba[y * stride:(y + 1) * stride])
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw_rows), 6)) + chunk(b"IEND", b"")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(png)


def _read_png_rgba(path: Path) -> tuple[int, int, bytearray]:
    raw = path.read_bytes()
    pos = 8
    w = h = color_type = 0
    idat = bytearray()
    while pos < len(raw):
        length = struct.unpack(">I", raw[pos:pos + 4])[0]
        tag = raw[pos + 4:pos + 8]
        data = raw[pos + 8:pos + 8 + length]
        pos += 12 + length
        if tag == b"IHDR":
            w, h, _, color_type, _, _, _ = struct.unpack(">IIBBBBB", data)
        elif tag == b"IDAT":
            idat.extend(data)
        elif tag == b"IEND":
            break
    bpp = 4 if color_type == 6 else 3
    decomp = zlib.decompress(bytes(idat))
    stride = w * bpp
    out = bytearray(w * h * 4)
    prev = bytearray(stride)
    idx = 0
    for y in range(h):
        ftype = decomp[idx]
        idx += 1
        row = bytearray(decomp[idx:idx + stride])
        idx += stride
        if ftype == 1:
            for i in range(bpp, stride):
                row[i] = (row[i] + row[i - bpp]) & 0xFF
        elif ftype == 2:
            for i in range(stride):
                row[i] = (row[i] + prev[i]) & 0xFF
        elif ftype == 3:
            for i in range(stride):
                left = row[i - bpp] if i >= bpp else 0
                row[i] = (row[i] + ((left + prev[i]) >> 1)) & 0xFF
        elif ftype == 4:
            for i in range(stride):
                left = row[i - bpp] if i >= bpp else 0
                up = prev[i]
                ul = prev[i - bpp] if i >= bpp else 0
                p = left + up - ul
                pa, pb, pc = abs(p - left), abs(p - up), abs(p - ul)
                pred = left if pa <= pb and pa <= pc else (up if pb <= pc else ul)
                row[i] = (row[i] + pred) & 0xFF
        prev = row
        row_off = y * w * 4
        if bpp == 4:
            out[row_off:row_off + w * 4] = row
        else:
            for x in range(w):
                si, di = x * 3, row_off + x * 4
                out[di:di + 4] = bytes((row[si], row[si + 1], row[si + 2], 255))
    return w, h, out


def _fill_rect(buf: bytearray, w: int, h: int, x0: int, y0: int, rw: int, rh: int, color: tuple[int, int, int, int]) -> None:
    r, g, b, a = color
    for py in range(max(0, y0), min(h, y0 + rh)):
        for px in range(max(0, x0), min(w, x0 + rw)):
            off = (py * w + px) * 4
            buf[off:off + 4] = bytes((r, g, b, a))


def _draw_text(buf: bytearray, w: int, h: int, text: str, x0: int, y0: int, scale: int, color: tuple[int, int, int, int]) -> None:
    r, g, b, a = color
    cx = x0
    for ch in text.upper():
        glyph = FONT_5X7.get(ch, FONT_5X7[" "])
        for row_i, row in enumerate(glyph):
            for col_i, bit in enumerate(row):
                if bit == "1":
                    for dy in range(scale):
                        py = y0 + row_i * scale + dy
                        if 0 <= py < h:
                            for dx in range(scale):
                                px = cx + col_i * scale + dx
                                if 0 <= px < w:
                                    off = (py * w + px) * 4
                                    buf[off:off + 4] = bytes((r, g, b, a))
        cx += 6 * scale


def render_four_angle_sheet(glb_path: Path, out_png: Path) -> None:
    """Render a 1200x1200 Cycles AgX 4-angle studio sheet (3/4 FRONT, FRONT, SIDE, 3/4 BACK)."""
    reset_scene()
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 48
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium Contrast"
    except TypeError:
        pass

    world = bpy.data.worlds.new("Studio_World")
    scene.world = world
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.78, 0.82, 0.88, 1.0)
        bg.inputs["Strength"].default_value = 0.65

    bpy.ops.mesh.primitive_plane_add(size=24.0, location=(0.0, 0.0, 0.0))
    floor = bpy.context.active_object
    floor.is_shadow_catcher = True

    for name, loc, rot_deg, energy, size, col in (
        ("Key_Light", (3.6, -3.2, 4.2), (48.0, 0.0, 48.0), 420.0, 2.2, (1.0, 0.98, 0.95)),
        ("Fill_Light", (-3.8, -2.5, 2.4), (62.0, 0.0, -55.0), 140.0, 3.5, (0.88, 0.93, 1.0)),
        ("Rim_Light", (-1.5, 4.2, 3.6), (-52.0, 0.0, -160.0), 260.0, 2.0, (1.0, 1.0, 1.0)),
    ):
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.energy = energy
        ldata.size = size
        ldata.color = col
        lobj = bpy.data.objects.new(name, ldata)
        scene.collection.objects.link(lobj)
        lobj.location = loc
        lobj.rotation_euler = tuple(math.radians(a) for a in rot_deg)

    cam_data = bpy.data.cameras.new("Studio_Cam")
    cam_data.lens = 48.0
    cam_obj = bpy.data.objects.new("Studio_Cam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    bpy.ops.import_scene.gltf(filepath=str(glb_path))
    ob = [o for o in bpy.data.objects if o.type == "MESH"][0]
    pts = [ob.matrix_world @ v.co for v in ob.data.vertices]
    xs, ys, zs = [p.x for p in pts], [p.y for p in pts], [p.z for p in pts]
    center = Vector(((min(xs) + max(xs)) * 0.5, (min(ys) + max(ys)) * 0.5, (min(zs) + max(zs)) * 0.5))
    radius = max(0.3, max(max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)) * 0.5)
    dist = radius * 3.8

    views = [
        ("3/4 FRONT", (center.x + dist * 0.58, center.y - dist * 0.82, center.z + dist * 0.25)),
        ("FRONT", (center.x, center.y - dist, center.z + dist * 0.08)),
        ("SIDE", (center.x + dist, center.y, center.z + dist * 0.08)),
        ("3/4 BACK", (center.x - dist * 0.58, center.y + dist * 0.82, center.z + dist * 0.25)),
    ]

    sheet = bytearray(1200 * 1200 * 4)
    _fill_rect(sheet, 1200, 1200, 0, 0, 1200, 1200, (214, 222, 232, 255))
    positions = [(0, 0), (600, 0), (0, 600), (600, 600)]
    tmp_tile = out_png.with_name("_tmp_voxel_tile.png")

    for (label, loc), (ox, oy) in zip(views, positions):
        cam_obj.location = Vector(loc)
        cam_obj.rotation_euler = (center - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.resolution_x = 600
        scene.render.resolution_y = 600
        scene.render.resolution_percentage = 100
        scene.render.image_settings.file_format = "PNG"
        scene.render.image_settings.color_mode = "RGBA"
        scene.render.filepath = str(tmp_tile)
        bpy.ops.render.render(write_still=True)

        tw, th, trgba = _read_png_rgba(tmp_tile)
        tile_bg = bytearray(tw * th * 4)
        _fill_rect(tile_bg, tw, th, 0, 0, tw, th, (218, 225, 235, 255))
        for i in range(0, len(trgba), 4):
            a = trgba[i + 3] / 255.0
            inv = 1.0 - a
            tile_bg[i] = int(trgba[i] * a + tile_bg[i] * inv)
            tile_bg[i + 1] = int(trgba[i + 1] * a + tile_bg[i + 1] * inv)
            tile_bg[i + 2] = int(trgba[i + 2] * a + tile_bg[i + 2] * inv)
            tile_bg[i + 3] = 255
        _fill_rect(tile_bg, tw, th, 16, 16, max(160, len(label) * 18 + 28), 36, (28, 34, 44, 255))
        _draw_text(tile_bg, tw, th, label, 28, 25, 3, (255, 255, 255, 255))
        for py in range(th):
            for px in range(tw):
                so = (py * tw + px) * 4
                do = ((oy + py) * 1200 + (ox + px)) * 4
                sheet[do:do + 4] = tile_bg[so:so + 4]

    _fill_rect(sheet, 1200, 1200, 598, 0, 4, 1200, (170, 180, 194, 255))
    _fill_rect(sheet, 1200, 1200, 0, 598, 1200, 4, (170, 180, 194, 255))
    _write_png_rgba(out_png, 1200, 1200, sheet)
    tmp_tile.unlink(missing_ok=True)
