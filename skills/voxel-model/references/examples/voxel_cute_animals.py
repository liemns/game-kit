"""Runnable gold-standard Cute Sharp Voxel animals (Crossy / Pokemon Quest style).

CLI:
  blender -b --factory-startup --python-exit-code 1 -P voxel_cute_animals.py -- --only fox
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[2] / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import voxel_kit as vk


def forest_rabbit() -> vk.SharpVoxelModel:
    m = vk.SharpVoxelModel({"fur": "F2ECE0", "shade": "D8D0C2", "pink": "E6989C", "nose": "C86C74"})
    m.set_body_pivot((0, 0, 0.42))
    m.box("body", "fur", (0, 0.04, 0.44), (0.68, 0.66, 0.64), "Body")
    m.add_bone("Tail", (0, 0.34, 0.28))
    m.box("tail", "fur", (0, 0.44, 0.28), (0.24, 0.22, 0.24), "Tail")
    m.add_bone("Head", (0, -0.04, 0.76))
    m.box("head", "fur", (0, -0.08, 0.96), (0.76, 0.68, 0.58), "Head")
    m.eyes(0.18, -0.43, 0.98, w=0.11, h=0.11, bone="Head")
    m.box("nose", "nose", (0, -0.43, 0.86), (0.12, 0.08, 0.09), "Head")
    for s, suf in [(-1, "L"), (1, "R")]:
        m.box(f"ear_{suf}", "fur", (s * 0.22, 0.02, 1.46), (0.18, 0.16, 0.48), "Head")
        m.box(f"ear_in_{suf}", "pink", (s * 0.22, -0.05, 1.44), (0.10, 0.06, 0.34), "Head")
        m.add_bone(f"Leg_{suf}", (s * 0.24, 0, 0.20))
        m.box(f"foot_{suf}", "shade", (s * 0.24, -0.12, 0.08), (0.22, 0.44, 0.16), f"Leg_{suf}")
    return m


def forest_fox() -> vk.SharpVoxelModel:
    m = vk.SharpVoxelModel({"orange": "E27834", "white": "F4ECE0", "black": "24282C"})
    m.set_body_pivot((0, 0.04, 0.46))
    m.box("body", "orange", (0, 0.06, 0.48), (0.64, 0.92, 0.50), "Body")
    m.box("chest", "white", (0, -0.38, 0.46), (0.50, 0.14, 0.38), "Body")
    m.add_bone("Tail", (0, 0.48, 0.52))
    m.box("tail_base", "orange", (0, 0.70, 0.58), (0.36, 0.48, 0.34), "Tail")
    m.box("tail_tip", "white", (0, 1.00, 0.62), (0.32, 0.22, 0.30), "Tail")
    m.add_bone("Head", (0, -0.32, 0.66))
    m.box("head", "orange", (0, -0.48, 0.86), (0.72, 0.58, 0.36), "Head")
    m.box("cheek", "white", (0, -0.48, 0.60), (0.72, 0.58, 0.16), "Head")
    m.box("muzzle", "white", (0, -0.85, 0.64), (0.34, 0.16, 0.20), "Head")
    m.box("nose", "black", (0, -0.95, 0.69), (0.12, 0.06, 0.09), "Head")
    m.eyes(0.20, -0.78, 0.84, w=0.10, h=0.10, bone="Head")
    for s, suf in [(-1, "L"), (1, "R")]:
        m.box(f"ear_{suf}", "orange", (s * 0.24, -0.38, 1.14), (0.18, 0.16, 0.24), "Head")
        m.box(f"ear_tip_{suf}", "black", (s * 0.24, -0.38, 1.30), (0.16, 0.14, 0.12), "Head")
    for end, ly in [("F", -0.24), ("B", 0.38)]:
        for s, suf in [(-1, "L"), (1, "R")]:
            bn = f"Leg_{end}{suf}"
            m.add_bone(bn, (s * 0.20, ly, 0.28))
            m.box(f"leg_{end}{suf}", "black", (s * 0.20, ly, 0.14), (0.18, 0.20, 0.28), bn)
    return m


def forest_owl() -> vk.SharpVoxelModel:
    m = vk.SharpVoxelModel({"owl": "947A5C", "dark": "6A543E", "chest": "D4C4A8", "beak": "423832", "foot": "C89854"})
    m.set_body_pivot((0, 0, 0.46))
    m.box("body", "owl", (0, 0, 0.52), (0.78, 0.68, 0.76), "Body")
    m.box("chest", "chest", (0, -0.32, 0.46), (0.56, 0.10, 0.54), "Body")
    m.add_bone("Head", (0, 0, 0.86))
    m.box("head", "owl", (0, -0.02, 1.02), (0.82, 0.70, 0.48), "Head")
    m.box("face", "chest", (0, -0.35, 1.00), (0.64, 0.08, 0.32), "Head")
    m.eyes(0.18, -0.40, 1.04, w=0.12, h=0.12, bone="Head")
    m.box("beak", "beak", (0, -0.42, 0.92), (0.14, 0.14, 0.14), "Head")
    for s, suf in [(-1, "L"), (1, "R")]:
        m.box(f"tuft_{suf}", "dark", (s * 0.30, -0.12, 1.32), (0.18, 0.16, 0.18), "Head")
        m.add_bone(f"Wing_{suf}", (s * 0.38, 0, 0.64))
        m.box(f"wing_{suf}", "dark", (s * 0.45, 0.04, 0.54), (0.14, 0.46, 0.52), f"Wing_{suf}")
        m.add_bone(f"Leg_{suf}", (s * 0.20, 0, 0.18))
        m.box(f"foot_{suf}", "foot", (s * 0.20, -0.08, 0.07), (0.18, 0.28, 0.14), f"Leg_{suf}")
    return m


def forest_deer() -> vk.SharpVoxelModel:
    m = vk.SharpVoxelModel({"tan": "BE8E58", "cream": "F2E4C8", "antler": "6E5238", "hoof": "3B2D24"})
    m.set_body_pivot((0, 0.06, 0.80))
    m.box("body", "tan", (0, 0.10, 0.80), (0.74, 1.06, 0.58), "Body")
    m.box("chest", "cream", (0, -0.40, 0.76), (0.58, 0.14, 0.46), "Body")
    m.add_bone("Tail", (0, 0.60, 0.94))
    m.box("tail", "cream", (0, 0.68, 0.96), (0.18, 0.18, 0.20), "Tail")
    m.add_bone("Head", (0, -0.34, 1.08))
    m.box("neck", "tan", (0, -0.30, 1.20), (0.44, 0.36, 0.44), "Head")
    m.box("head", "tan", (0, -0.44, 1.54), (0.64, 0.60, 0.48), "Head")
    m.box("muzzle", "cream", (0, -0.76, 1.44), (0.36, 0.14, 0.22), "Head")
    m.box("nose", "hoof", (0, -0.84, 1.48), (0.14, 0.06, 0.10), "Head")
    m.eyes(0.20, -0.75, 1.58, w=0.10, h=0.10, bone="Head")
    for s, suf in [(-1, "L"), (1, "R")]:
        m.box(f"ear_{suf}", "tan", (s * 0.36, -0.32, 1.72), (0.18, 0.14, 0.22), "Head")
        m.box(f"ant_a_{suf}", "antler", (s * 0.20, -0.38, 1.96), (0.10, 0.10, 0.40), "Head")
        m.box(f"ant_b_{suf}", "antler", (s * 0.34, -0.38, 2.08), (0.22, 0.10, 0.12), "Head")
        m.box(f"ant_c_{suf}", "antler", (s * 0.40, -0.38, 2.22), (0.10, 0.10, 0.20), "Head")
    for end, ly in [("F", -0.26), ("B", 0.46)]:
        for s, suf in [(-1, "L"), (1, "R")]:
            bn = f"Leg_{end}{suf}"
            m.add_bone(bn, (s * 0.22, ly, 0.54))
            m.box(f"leg_{end}{suf}", "tan", (s * 0.22, ly, 0.32), (0.20, 0.20, 0.44), bn)
            m.box(f"hoof_{end}{suf}", "hoof", (s * 0.22, ly, 0.06), (0.20, 0.22, 0.12), bn)
    return m


def forest_frog() -> vk.SharpVoxelModel:
    m = vk.SharpVoxelModel({"green": "74BD42", "shade": "549432", "belly": "DCEAA4", "orange": "E87C38"})
    m.set_body_pivot((0, 0, 0.34))
    m.box("body", "green", (0, 0, 0.38), (0.94, 0.86, 0.54), "Body")
    m.box("belly", "belly", (0, -0.36, 0.28), (0.76, 0.18, 0.32), "Body")
    m.add_bone("Head", (0, -0.18, 0.48))
    m.box("mouth", "orange", (0, -0.45, 0.36), (0.74, 0.06, 0.07), "Head")
    for s, suf in [(-1, "L"), (1, "R")]:
        m.box(f"eyepod_{suf}", "orange", (s * 0.28, -0.26, 0.74), (0.24, 0.24, 0.22), "Head")
        m.box(f"eye_{suf}", "eye", (s * 0.28, -0.39, 0.74), (0.13, 0.06, 0.13), "Head")
        m.add_bone(f"Leg_{suf}", (s * 0.42, 0.12, 0.22))
        m.box(f"leg_{suf}", "shade", (s * 0.50, 0.08, 0.16), (0.22, 0.48, 0.30), f"Leg_{suf}")
        m.box(f"foot_{suf}", "shade", (s * 0.50, -0.18, 0.05), (0.28, 0.26, 0.10), f"Leg_{suf}")
    return m


SPECIES = {
    "rabbit": (forest_rabbit, "hop", 0.45),
    "fox": (forest_fox, "quad", 0.55),
    "owl": (forest_owl, "biped", 0.50),
    "deer": (forest_deer, "quad", 1.15),
    "frog": (forest_frog, "hop", 0.35),
}


def main() -> None:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", default="fox")
    parser.add_argument("--out", default=str(Path.cwd() / "out_voxel_cute"))
    args = parser.parse_args(argv)

    out_dir = Path(args.out)
    for slug in [s.strip() for s in args.only.split(",") if s.strip()]:
        fn, gait, metres = SPECIES[slug]
        report = vk.build_and_export_voxel(slug, fn, out_dir, gait=gait, target_axis="height", target_metres=metres)
        vk.render_four_angle_sheet(out_dir / f"{slug}.glb", out_dir / f"{slug}-sheet.png")
        print(slug, json.dumps(report))


if __name__ == "__main__":
    main()
