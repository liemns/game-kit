"""Reusable Blender 5.x toolkit for flat-shaded Origami Papercraft 3D models.

Zero external pip dependencies (Python stdlib + Blender bpy/bmesh/mathutils).
Supports both Minimal Cute Papercraft (150-250 tris) and Predatory Boss Origami (400-750 tris).
"""

from __future__ import annotations

import math
import struct
import zlib
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

DEFAULT_ORIGAMI_PALETTE: dict[str, str] = {
    "paper": "#F2EBDE",
    "crease": "#EFE7D8",
    "belly": "#E6DDD0",
    "inner_ear": "#EC94AC",
    "cheek": "#EA6C86",
    "nose": "#DE5674",
    "smile": "#3C302E",
    "eye_white": "#FFFFFF",
    "eye_dark": "#232125",
    "tail": "#FFFFFF",
}

FONT_5X7: dict[str, list[str]] = {
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11100", "10010", "10001", "10001", "10001", "10010", "11100"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "0": ["01110", "10011", "10101", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "10000", "11110", "00001", "00001", "11110"],
    "6": ["01110", "10000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00001", "01110"],
    "/": ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    ":": ["00000", "00100", "00100", "00000", "00100", "00100", "00000"],
}


# ==============================================================================
# COLOR, SCENE & PURE-STDLIB PNG HELPERS
# ==============================================================================

def srgb_to_linear(c: float) -> float:
    c = max(0.0, min(1.0, c))
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_to_rgb8(hex_str: str) -> tuple[int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_linear_rgba(hex_str: str) -> tuple[float, float, float, float]:
    r, g, b = hex_to_rgb8(hex_str)
    return (srgb_to_linear(r / 255.0), srgb_to_linear(g / 255.0), srgb_to_linear(b / 255.0), 1.0)


def reset_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = 24
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.preferences.filepaths.save_version = 0


def _paeth(a: int, b: int, c: int) -> int:
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    return b if pb <= pc else c


def read_png_rgba(path: Path) -> tuple[int, int, bytearray]:
    raw = path.read_bytes()
    assert raw[:8] == b"\x89PNG\r\n\x1a\n"
    pos = 8
    w = h = bit_depth = color_type = 0
    idat = bytearray()
    while pos < len(raw):
        length = struct.unpack(">I", raw[pos:pos + 4])[0]
        tag = raw[pos + 4:pos + 8]
        data = raw[pos + 8:pos + 8 + length]
        pos += 12 + length
        if tag == b"IHDR":
            w, h, bit_depth, color_type, _, _, _ = struct.unpack(">IIBBBBB", data)
        elif tag == b"IDAT":
            idat.extend(data)
        elif tag == b"IEND":
            break
    assert bit_depth == 8 and color_type in (2, 6)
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
                row[i] = (row[i] + _paeth(left, up, ul)) & 0xFF
        prev = row
        row_off = y * w * 4
        if bpp == 4:
            out[row_off:row_off + w * 4] = row
        else:
            for x in range(w):
                si, di = x * 3, row_off + x * 4
                out[di:di + 4] = bytes((row[si], row[si + 1], row[si + 2], 255))
    return w, h, out


def write_png_rgba(path: Path, w: int, h: int, rgba: bytearray) -> None:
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


def fill_rect(buf: bytearray, w: int, h: int, x0: int, y0: int, rw: int, rh: int, color: tuple[int, int, int, int]) -> None:
    r, g, b, a = color
    for py in range(max(0, y0), min(h, y0 + rh)):
        for px in range(max(0, x0), min(w, x0 + rw)):
            off = (py * w + px) * 4
            buf[off:off + 4] = bytes((r, g, b, a))


def blit_rgba(dst: bytearray, dw: int, dh: int, src: bytearray, sw: int, sh: int, ox: int, oy: int) -> None:
    for py in range(sh):
        dy = oy + py
        if 0 <= dy < dh:
            for px in range(sw):
                dx = ox + px
                if 0 <= dx < dw:
                    so = (py * sw + px) * 4
                    do = (dy * dw + dx) * 4
                    dst[do:do + 4] = src[so:so + 4]


def draw_text(buf: bytearray, w: int, h: int, text: str, x0: int, y0: int, scale: int, color: tuple[int, int, int, int]) -> None:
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


# ==============================================================================
# CARDSTOCK PAPER TEXTURE CANVAS
# ==============================================================================

def _hash2(x: int, y: int) -> float:
    n = (x * 374761393 + y * 668265263) ^ 0x5BF03635
    n = (n ^ (n >> 13)) * 1274126177
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def _point_in_tri(px: float, py: float, a: tuple[float, float], b: tuple[float, float], c: tuple[float, float]) -> bool:
    def sign(p1, p2, p3):
        return (p1[0] - p3[0]) * (p2[1] - p3[1]) - (p2[0] - p3[0]) * (p1[1] - p3[1])
    d1 = sign((px, py), a, b)
    d2 = sign((px, py), b, c)
    d3 = sign((px, py), c, a)
    return not (((d1 < 0) or (d2 < 0) or (d3 < 0)) and ((d1 > 0) or (d2 > 0) or (d3 > 0)))


def _dist_point_to_seg(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> float:
    dx, dy = bx - ax, by - ay
    denom = dx * dx + dy * dy
    t = 0.0 if denom < 1e-12 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / denom))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


class PaperTextureCanvas:
    """512x512 sRGB cardstock texture painter with deterministic fiber grain."""

    def __init__(self, size: int = 512, base_hex: str = "#F2EBDE", grain: float = 6.0) -> None:
        self.size = size
        self.buf = bytearray(size * size * 4)
        base_rgb = hex_to_rgb8(base_hex)
        for py in range(size):
            for px in range(size):
                g = (_hash2(px, py) - 0.5) * grain if grain else 0.0
                self.set_px(px, py, base_rgb, g)

    def set_px(self, px: int, py: int, rgb: tuple[int, int, int], grain: float = 0.0) -> None:
        if 0 <= px < self.size and 0 <= py < self.size:
            off = (py * self.size + px) * 4
            self.buf[off] = max(0, min(255, int(rgb[0] + grain)))
            self.buf[off + 1] = max(0, min(255, int(rgb[1] + grain)))
            self.buf[off + 2] = max(0, min(255, int(rgb[2] + grain)))
            self.buf[off + 3] = 255

    def fill_uv_rect(self, u0: float, u1: float, v0: float, v1: float, hex_col: str, grain: float = 4.0) -> None:
        rgb = hex_to_rgb8(hex_col)
        n = self.size - 1
        for py in range(self.size):
            v = 1.0 - (py / n)
            if not (v0 <= v <= v1):
                continue
            for px in range(self.size):
                u = px / n
                if u0 <= u <= u1:
                    g = (_hash2(px, py) - 0.5) * grain if grain else 0.0
                    self.set_px(px, py, rgb, g)

    def _iter_region(self, u0: float, u1: float, v0: float, v1: float, x_min: float, x_max: float, y_min: float, y_max: float):
        n = self.size - 1
        for py in range(self.size):
            v = 1.0 - (py / n)
            if not (v0 <= v <= v1):
                continue
            wy = y_min + ((v - v0) / (v1 - v0)) * (y_max - y_min)
            for px in range(self.size):
                u = px / n
                if not (u0 <= u <= u1):
                    continue
                wx = x_min + ((u - u0) / (u1 - u0)) * (x_max - x_min)
                yield px, py, wx, wy

    def draw_ellipse_in_region(
        self,
        uv_bounds: tuple[float, float, float, float],
        world_bounds: tuple[float, float, float, float],
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        hex_col: str,
        angle_rad: float = 0.0,
    ) -> None:
        rgb = hex_to_rgb8(hex_col)
        ca, sa = math.cos(angle_rad), math.sin(angle_rad)
        for px, py, wx, wy in self._iter_region(*uv_bounds, *world_bounds):
            dx, dy = wx - cx, wy - cy
            if angle_rad:
                dx, dy = dx * ca - dy * sa, dx * sa + dy * ca
            if (dx / rx) ** 2 + (dy / ry) ** 2 <= 1.0:
                self.set_px(px, py, rgb)

    def draw_tri_in_region(
        self,
        uv_bounds: tuple[float, float, float, float],
        world_bounds: tuple[float, float, float, float],
        a: tuple[float, float],
        b: tuple[float, float],
        c: tuple[float, float],
        hex_col: str,
    ) -> None:
        rgb = hex_to_rgb8(hex_col)
        for px, py, wx, wy in self._iter_region(*uv_bounds, *world_bounds):
            if _point_in_tri(wx, wy, a, b, c):
                self.set_px(px, py, rgb)

    def draw_segment_in_region(
        self,
        uv_bounds: tuple[float, float, float, float],
        world_bounds: tuple[float, float, float, float],
        a: tuple[float, float],
        b: tuple[float, float],
        radius: float,
        hex_col: str,
    ) -> None:
        rgb = hex_to_rgb8(hex_col)
        for px, py, wx, wy in self._iter_region(*uv_bounds, *world_bounds):
            if _dist_point_to_seg(wx, wy, a[0], a[1], b[0], b[1]) <= radius:
                self.set_px(px, py, rgb)

    def save(self, path: Path) -> Path:
        write_png_rgba(path, self.size, self.size, self.buf)
        return path


# ==============================================================================
# ORIGAMI GEOMETRY BUILDERS
# ==============================================================================

def _resolve_color(palette: dict[str, str] | None, ckey: str) -> tuple[float, float, float, float]:
    pal = palette if palette is not None else DEFAULT_ORIGAMI_PALETTE
    val = pal.get(ckey, ckey)
    return hex_to_linear_rgba(val)


def add_faceted_shell(
    bm: bmesh.types.BMesh,
    ring_verts: list[tuple[float, float, float]],
    faces_idx: list[tuple[int, int, int]],
    face_color_keys: list[str],
    color_layer,
    mirror_x: bool = False,
    palette: dict[str, str] | None = None,
) -> None:
    """Create a closed, flat-shaded, triangulated origami sub-shell."""
    signs = (-1.0, 1.0) if mirror_x else (1.0,)
    for sx in signs:
        bverts = [bm.verts.new((sx * x, y, z)) for (x, y, z) in ring_verts]
        for tri, ckey in zip(faces_idx, face_color_keys):
            order = (tri[0], tri[2], tri[1]) if sx < 0 else tri
            f = bm.faces.new(tuple(bverts[i] for i in order))
            f.smooth = False
            rgba = _resolve_color(palette, ckey)
            for loop in f.loops:
                loop[color_layer] = rgba


def add_lofted_rings(
    bm: bmesh.types.BMesh,
    rings: list[list[tuple[float, float, float]]],
    ring_colors: list[list[str]],
    cap_front_color: str,
    cap_back_color: str,
    color_layer,
    front_tip: tuple[float, float, float] | None = None,
    back_tip: tuple[float, float, float] | None = None,
    mirror_x: bool = False,
    palette: dict[str, str] | None = None,
) -> None:
    """Loft a sequence of N-gon rings into a watertight triangulated origami shell."""
    n = len(rings[0])
    assert all(len(r) == n for r in rings), "All lofted rings must have equal vertex count"
    signs = (-1.0, 1.0) if mirror_x else (1.0,)
    for sx in signs:
        b_rings = [[bm.verts.new((sx * x, y, z)) for (x, y, z) in ring] for ring in rings]

        def make_tri(v0, v1, v2, ckey: str):
            verts = (v0, v2, v1) if sx < 0 else (v0, v1, v2)
            f = bm.faces.new(verts)
            f.smooth = False
            rgba = _resolve_color(palette, ckey)
            for loop in f.loops:
                loop[color_layer] = rgba

        for ri in range(len(b_rings) - 1):
            r0, r1 = b_rings[ri], b_rings[ri + 1]
            cols = ring_colors[ri]
            for i in range(n):
                j = (i + 1) % n
                ck = cols[i]
                if (ri + i) % 2 == 0:
                    make_tri(r0[i], r0[j], r1[j], ck)
                    make_tri(r0[i], r1[j], r1[i], ck)
                else:
                    make_tri(r0[i], r0[j], r1[i], ck)
                    make_tri(r0[j], r1[j], r1[i], ck)

        r_first = b_rings[0]
        if front_tip is not None:
            vt = bm.verts.new((sx * front_tip[0], front_tip[1], front_tip[2]))
        else:
            vt = bm.verts.new((
                sum(v.co.x for v in r_first) / n,
                sum(v.co.y for v in r_first) / n,
                sum(v.co.z for v in r_first) / n,
            ))
        for i in range(n):
            make_tri(vt, r_first[(i + 1) % n], r_first[i], cap_front_color)

        r_last = b_rings[-1]
        if back_tip is not None:
            vt = bm.verts.new((sx * back_tip[0], back_tip[1], back_tip[2]))
        else:
            vt = bm.verts.new((
                sum(v.co.x for v in r_last) / n,
                sum(v.co.y for v in r_last) / n,
                sum(v.co.z for v in r_last) / n,
            ))
        for i in range(n):
            make_tri(vt, r_last[i], r_last[(i + 1) % n], cap_back_color)


def add_paper_disc(
    bm: bmesh.types.BMesh,
    center: tuple[float, float, float],
    normal: tuple[float, float, float],
    radius_u: float,
    radius_v: float,
    thickness: float,
    sides: int,
    ckey: str,
    color_layer,
    mirror_x: bool = False,
    rot_deg: float = 0.0,
    palette: dict[str, str] | None = None,
) -> None:
    """Create a closed flat paper-cutout prism oriented along `normal`."""
    signs = (-1.0, 1.0) if mirror_x else (1.0,)
    rgba = _resolve_color(palette, ckey)
    for sx in signs:
        n_vec = Vector((sx * normal[0], normal[1], normal[2])).normalized()
        up_ref = Vector((0.0, 0.0, 1.0)) if abs(n_vec.z) < 0.92 else Vector((0.0, 1.0, 0.0))
        u_vec = up_ref.cross(n_vec).normalized()
        v_vec = n_vec.cross(u_vec).normalized()
        c_vec = Vector((sx * center[0], center[1], center[2]))

        ang0 = math.radians(rot_deg)
        front_verts, back_verts = [], []
        for i in range(sides):
            ang = ang0 + (2.0 * math.pi * i) / sides
            offset = u_vec * (math.cos(ang) * radius_u) + v_vec * (math.sin(ang) * radius_v)
            front_verts.append(bm.verts.new(c_vec + offset + n_vec * (thickness * 0.5)))
            back_verts.append(bm.verts.new(c_vec + offset - n_vec * (thickness * 0.5)))

        cf = bm.verts.new(c_vec + n_vec * (thickness * 0.5))
        cb = bm.verts.new(c_vec - n_vec * (thickness * 0.5))

        def emit_tri(a, b, c):
            f = bm.faces.new((a, b, c))
            f.smooth = False
            for loop in f.loops:
                loop[color_layer] = rgba

        for i in range(sides):
            j = (i + 1) % sides
            emit_tri(cf, front_verts[i], front_verts[j])
            emit_tri(cb, back_verts[j], back_verts[i])
            emit_tri(front_verts[i], back_verts[i], back_verts[j])
            emit_tri(front_verts[i], back_verts[j], front_verts[j])


# ==============================================================================
# MATERIALS, DISJOINT UVs & EXPORT QA
# ==============================================================================

def make_textured_paper_material(
    tex_path: Path,
    name: str = "Origami_Paper_Tex",
    roughness: float = 0.88,
    specular: float = 0.25,
) -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (420, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (120, 0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = 0.0
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = specular

    img = bpy.data.images.load(str(tex_path), check_existing=True)
    img.colorspace_settings.name = "sRGB"
    img.pack()

    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.location = (-220, 40)

    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_vertex_color_paper_material(
    name: str = "Origami_Paper_VCol",
    color_layer: str = "COLOR_0",
    roughness: float = 0.88,
    specular: float = 0.25,
) -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (420, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (120, 0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = 0.0
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = specular

    vcol = nt.nodes.new("ShaderNodeVertexColor")
    vcol.layer_name = color_layer
    vcol.location = (-220, 40)

    nt.links.new(vcol.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def project_hero_and_pack_rest(obj: bpy.types.Object, hero_mapper_fn=None) -> None:
    """Smart-project mesh into bottom UV half [0.04..0.96, 0.04..0.46], delegating hero faces."""
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66.0), island_margin=0.03)
    bpy.ops.object.mode_set(mode="OBJECT")
    obj.select_set(False)

    me = obj.data
    uv_layer = me.uv_layers.active.data
    for poly in me.polygons:
        mapped_hero = False
        if hero_mapper_fn is not None:
            probe = hero_mapper_fn(poly, me.vertices[me.loops[poly.loop_indices[0]].vertex_index].co)
            if probe is not None:
                for li in poly.loop_indices:
                    vco = me.vertices[me.loops[li].vertex_index].co
                    uv_layer[li].uv = hero_mapper_fn(poly, vco)
                mapped_hero = True
        if not mapped_hero:
            for li in poly.loop_indices:
                u, v = uv_layer[li].uv
                uv_layer[li].uv = (0.04 + u * 0.92, 0.04 + v * 0.42)


def export_and_verify_glb(obj: bpy.types.Object, glb_path: Path, max_tris: int = 750) -> dict:
    """Export object to GLB and run clean-scene re-import QA."""
    glb_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=str(glb_path),
        export_format="GLB",
        use_selection=True,
        export_yup=True,
    )

    reset_scene()
    bpy.ops.import_scene.gltf(filepath=str(glb_path))
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    assert len(meshes) == 1, f"Expected 1 mesh in GLB, got {len(meshes)}"
    ob = meshes[0]
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    bm.edges.ensure_lookup_table()
    bm.faces.ensure_lookup_table()

    nonmanifold = sum(1 for e in bm.edges if not e.is_manifold)
    boundary = sum(1 for e in bm.edges if e.is_boundary)
    degen = sum(1 for f in bm.faces if f.calc_area() < 1e-8)
    ngons = sum(1 for f in bm.faces if len(f.verts) > 4)

    xs = [v.co.x for v in bm.verts]
    ys = [v.co.y for v in bm.verts]
    zs = [v.co.z for v in bm.verts]
    bm.free()

    tris = sum(len(p.vertices) - 2 for p in me.polygons)
    assert len(me.materials) == 1, f"Expected 1 material, got {len(me.materials)}"
    assert nonmanifold == 0, f"Found {nonmanifold} non-manifold edges"
    assert degen == 0, f"Found {degen} degenerate faces"
    assert ngons == 0, f"Found {ngons} n-gons"
    assert tris <= max_tris, f"Exceeded max_tris {max_tris}: {tris}"

    return {
        "glb_bytes": glb_path.stat().st_size,
        "meshes": len(meshes),
        "materials": len(me.materials),
        "has_color_0": len(me.color_attributes) > 0,
        "has_uv": len(me.uv_layers) > 0,
        "vertices": len(me.vertices),
        "triangles": tris,
        "dimensions": [round(max(xs) - min(xs), 4), round(max(ys) - min(ys), 4), round(max(zs) - min(zs), 4)],
        "min_z": round(min(zs), 5),
        "nonmanifold_edges": nonmanifold,
        "boundary_edges": boundary,
        "degenerate_faces": degen,
        "ngons": ngons,
    }


# ==============================================================================
# STUDIO RENDERING (4-ANGLE SHEET & WIREFRAME)
# ==============================================================================

def setup_studio(bg_color: tuple[float, float, float] = (0.78, 0.82, 0.88), floor_z: float = 0.0) -> bpy.types.Object:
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
    scene.view_settings.exposure = 0.0

    world = bpy.data.worlds.new("Studio_World")
    scene.world = world
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (bg_color[0], bg_color[1], bg_color[2], 1.0)
        bg.inputs["Strength"].default_value = 0.65

    bpy.ops.mesh.primitive_plane_add(size=24.0, location=(0.0, 0.0, floor_z))
    floor = bpy.context.active_object
    floor.name = "Studio_Floor"
    floor.is_shadow_catcher = True

    def add_area(name: str, loc: tuple[float, float, float], rot_deg: tuple[float, float, float], energy: float, size: float, color=(1.0, 1.0, 1.0)):
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.energy = energy
        ldata.size = size
        ldata.color = color
        lobj = bpy.data.objects.new(name, ldata)
        scene.collection.objects.link(lobj)
        lobj.location = loc
        lobj.rotation_euler = tuple(math.radians(a) for a in rot_deg)

    add_area("Key_Light", (3.6, -3.2, 4.2), (48.0, 0.0, 48.0), energy=420.0, size=2.2, color=(1.0, 0.98, 0.95))
    add_area("Fill_Light", (-3.8, -2.5, 2.4), (62.0, 0.0, -55.0), energy=140.0, size=3.5, color=(0.88, 0.93, 1.0))
    add_area("Rim_Light", (-1.5, 4.2, 3.6), (-52.0, 0.0, -160.0), energy=260.0, size=2.0, color=(1.0, 1.0, 1.0))

    cam_data = bpy.data.cameras.new("Studio_Cam")
    cam_data.lens = 48.0
    cam_obj = bpy.data.objects.new("Studio_Cam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    return cam_obj


def aim_camera(cam_obj: bpy.types.Object, location: tuple[float, float, float], target: tuple[float, float, float]) -> None:
    cam_obj.location = Vector(location)
    direction = Vector(target) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def render_to_file(path: Path, res_x: int, res_y: int) -> None:
    scene = bpy.context.scene
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def _compute_bounds(obj: bpy.types.Object) -> tuple[Vector, float]:
    pts = [obj.matrix_world @ v.co for v in obj.data.vertices]
    xs = [p.x for p in pts]
    ys = [p.y for p in pts]
    zs = [p.z for p in pts]
    center = Vector(((min(xs) + max(xs)) * 0.5, (min(ys) + max(ys)) * 0.5, (min(zs) + max(zs)) * 0.5))
    radius = max(0.3, max(max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)) * 0.5)
    return center, radius


def render_four_angle_sheet(glb_path: Path, out_png: Path, auto_frame: bool = True) -> None:
    reset_scene()
    cam = setup_studio()
    bpy.ops.import_scene.gltf(filepath=str(glb_path))
    ob = [o for o in bpy.data.objects if o.type == "MESH"][0]
    center, radius = _compute_bounds(ob) if auto_frame else (Vector((0.0, 0.0, 0.68)), 0.72)
    dist = radius * 3.8

    views = [
        ("3/4 FRONT", (center.x + dist * 0.58, center.y - dist * 0.82, center.z + dist * 0.25)),
        ("FRONT", (center.x, center.y - dist, center.z + dist * 0.08)),
        ("SIDE PROFILE", (center.x + dist, center.y, center.z + dist * 0.08)),
        ("3/4 BACK", (center.x - dist * 0.58, center.y + dist * 0.82, center.z + dist * 0.25)),
    ]

    sheet = bytearray(1200 * 1200 * 4)
    fill_rect(sheet, 1200, 1200, 0, 0, 1200, 1200, (214, 222, 232, 255))
    positions = [(0, 0), (600, 0), (0, 600), (600, 600)]
    tmp_tile = out_png.with_name("_tmp_origami_tile.png")

    for (label, loc), (ox, oy) in zip(views, positions):
        aim_camera(cam, loc, tuple(center))
        render_to_file(tmp_tile, 600, 600)
        tw, th, trgba = read_png_rgba(tmp_tile)
        tile_bg = bytearray(tw * th * 4)
        fill_rect(tile_bg, tw, th, 0, 0, tw, th, (218, 225, 235, 255))
        for i in range(0, len(trgba), 4):
            a = trgba[i + 3] / 255.0
            inv = 1.0 - a
            tile_bg[i] = int(trgba[i] * a + tile_bg[i] * inv)
            tile_bg[i + 1] = int(trgba[i + 1] * a + tile_bg[i + 1] * inv)
            tile_bg[i + 2] = int(trgba[i + 2] * a + tile_bg[i + 2] * inv)
            tile_bg[i + 3] = 255
        fill_rect(tile_bg, tw, th, 16, 16, max(220, len(label) * 18 + 28), 36, (28, 34, 44, 255))
        draw_text(tile_bg, tw, th, label, 28, 25, 3, (255, 255, 255, 255))
        blit_rgba(sheet, 1200, 1200, tile_bg, tw, th, ox, oy)

    fill_rect(sheet, 1200, 1200, 598, 0, 4, 1200, (170, 180, 194, 255))
    fill_rect(sheet, 1200, 1200, 0, 598, 1200, 4, (170, 180, 194, 255))
    write_png_rgba(out_png, 1200, 1200, sheet)
    tmp_tile.unlink(missing_ok=True)


def render_wireframe(glb_path: Path, out_png: Path, label: str = "WIREFRAME") -> None:
    reset_scene()
    cam = setup_studio()
    bpy.ops.import_scene.gltf(filepath=str(glb_path))
    ob = [o for o in bpy.data.objects if o.type == "MESH"][0]
    center, radius = _compute_bounds(ob)
    dist = radius * 3.8

    wire_obj = ob.copy()
    wire_obj.data = ob.data.copy()
    bpy.context.collection.objects.link(wire_obj)
    wmat = bpy.data.materials.new("Wire_Dark")
    wmat.use_nodes = True
    bsdf = wmat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.06, 0.08, 0.12, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.9
    wire_obj.data.materials.clear()
    wire_obj.data.materials.append(wmat)
    wmod = wire_obj.modifiers.new("Wireframe", "WIREFRAME")
    wmod.thickness = 0.006
    wmod.use_replace = True
    wmod.use_even_offset = True

    aim_camera(cam, (center.x + dist * 0.58, center.y - dist * 0.82, center.z + dist * 0.25), tuple(center))
    tmp_wire = out_png.with_name("_tmp_origami_wire.png")
    render_to_file(tmp_wire, 800, 800)
    ww, wh, wrgba = read_png_rgba(tmp_wire)
    wbg = bytearray(ww * wh * 4)
    fill_rect(wbg, ww, wh, 0, 0, ww, wh, (218, 225, 235, 255))
    for i in range(0, len(wrgba), 4):
        a = wrgba[i + 3] / 255.0
        inv = 1.0 - a
        wbg[i] = int(wrgba[i] * a + wbg[i] * inv)
        wbg[i + 1] = int(wrgba[i + 1] * a + wbg[i + 1] * inv)
        wbg[i + 2] = int(wrgba[i + 2] * a + wbg[i + 2] * inv)
        wbg[i + 3] = 255
    fill_rect(wbg, ww, wh, 18, 18, max(240, len(label) * 18 + 36), 38, (28, 34, 44, 255))
    draw_text(wbg, ww, wh, label, 30, 28, 3, (255, 255, 255, 255))
    write_png_rgba(out_png, ww, wh, wbg)
    tmp_wire.unlink(missing_ok=True)
