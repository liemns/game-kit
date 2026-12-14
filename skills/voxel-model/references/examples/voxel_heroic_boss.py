"""Runnable gold-standard Heroic Boss Sharp Voxel models (Cursed Cathedral & Dragon Peaks).

CLI:
  blender -b --factory-startup --python-exit-code 1 -P voxel_heroic_boss.py -- --only crystal-dragon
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


def cc_crypt_bat() -> vk.SharpVoxelModel:
    m = vk.SharpVoxelModel({"plum": "786870", "wing": "907890", "dark": "584C54", "belly": "C8B898", "fang": "F4EFE6", "glow": "FF5068"})
    m.set_body_pivot((0, 0.0, 0.56))
    m.box("chest", "plum", (0, -0.04, 0.62), (0.52, 0.46, 0.44), "Body")
    m.box("waist", "dark", (0, 0.04, 0.42), (0.40, 0.36, 0.24), "Body")
    m.box("belly_top", "belly", (0, -0.24, 0.64), (0.36, 0.08, 0.24), "Body")
    m.box("belly_bot", "belly", (0, -0.22, 0.44), (0.28, 0.08, 0.18), "Body")
    m.box("back_ridge", "dark", (0, 0.20, 0.66), (0.14, 0.10, 0.32), "Body")
    for s, suf in [(-1, "L"), (1, "R")]:
        m.add_bone(f"Wing_{suf}", (s * 0.24, 0.02, 0.72))
        m.box(f"w_arm1_{suf}", "dark", (s * 0.54, -0.08, 0.88), (0.56, 0.10, 0.10), f"Wing_{suf}", rot_deg=(0, -s * 22, 0))
        m.box(f"w_mem1_{suf}", "wing", (s * 0.56, 0.04, 0.72), (0.56, 0.07, 0.40), f"Wing_{suf}", rot_deg=(0, -s * 18, 0))
        m.box(f"w_arm2_{suf}", "dark", (s * 1.00, -0.04, 1.08), (0.50, 0.09, 0.09), f"Wing_{suf}", rot_deg=(0, -s * 14, 0))
        m.box(f"w_mem2_{suf}", "wing", (s * 1.02, 0.06, 0.88), (0.48, 0.06, 0.38), f"Wing_{suf}", rot_deg=(0, -s * 12, 0))
        m.box(f"w_tip_{suf}", "wing", (s * 1.30, 0.08, 0.98), (0.24, 0.06, 0.28), f"Wing_{suf}")
        m.box(f"w_strut1_{suf}", "dark", (s * 0.80, 0.04, 0.78), (0.07, 0.08, 0.38), f"Wing_{suf}")
        m.box(f"w_strut2_{suf}", "dark", (s * 1.12, 0.06, 0.86), (0.07, 0.08, 0.34), f"Wing_{suf}")
        m.box(f"w_claw_{suf}", "fang", (s * 0.80, -0.18, 1.06), (0.08, 0.10, 0.14), f"Wing_{suf}")
        bn = f"Leg_{suf}"
        m.add_bone(bn, (s * 0.14, 0.04, 0.32))
        m.box(f"thigh_{suf}", "plum", (s * 0.14, 0.04, 0.22), (0.14, 0.16, 0.20), bn)
        m.box(f"shin_{suf}", "dark", (s * 0.14, 0.04, 0.10), (0.11, 0.12, 0.14), bn)
        m.box(f"talon_{suf}", "fang", (s * 0.14, -0.06, 0.04), (0.14, 0.12, 0.06), bn)
    m.add_bone("Head", (0, -0.08, 0.84))
    m.box("cranium", "plum", (0, -0.12, 1.02), (0.48, 0.42, 0.36), "Head")
    m.box("snout", "dark", (0, -0.34, 0.94), (0.28, 0.14, 0.16), "Head")
    m.box("nose_leaf", "plum", (0, -0.40, 1.02), (0.14, 0.08, 0.12), "Head")
    m.box("jaw", "belly", (0, -0.30, 0.84), (0.24, 0.16, 0.08), "Head")
    for s, suf in [(-1, "L"), (1, "R")]:
        m.box(f"brow_{suf}", "dark", (s * 0.14, -0.32, 1.12), (0.14, 0.10, 0.07), "Head")
        m.box(f"sock_{suf}", "dark", (s * 0.14, -0.33, 1.04), (0.11, 0.07, 0.09), "Head")
        m.box(f"eye_{suf}", "glow", (s * 0.15, -0.35, 1.04), (0.07, 0.05, 0.06), "Head")
        m.box(f"fang_{suf}", "fang", (s * 0.09, -0.38, 0.88), (0.05, 0.05, 0.08), "Head")
        m.box(f"ear_{suf}", "dark", (s * 0.20, -0.08, 1.28), (0.14, 0.10, 0.28), "Head")
        m.box(f"ear_in_{suf}", "belly", (s * 0.20, -0.14, 1.26), (0.08, 0.05, 0.18), "Head")
    return m


def cc_bone_warrior() -> vk.SharpVoxelModel:
    m = vk.SharpVoxelModel({"bone": "D8D0C0", "shade": "B8B0A0", "dark": "282830", "tan": "B09068", "blade": "9AA4B0", "glow": "FF5830"})
    m.set_body_pivot((0, 0.0, 0.62))
    m.box("torso_core", "dark", (0, 0.0, 0.82), (0.58, 0.40, 0.56), "Body")
    m.box("spine_col", "shade", (0, 0.16, 0.82), (0.16, 0.12, 0.54), "Body")
    for sz in [0.68, 0.82, 0.96]:
        m.box(f"rib_{sz}", "bone", (0, -0.19, sz), (0.52, 0.10, 0.08), "Body")
    m.box("sternum", "shade", (0, -0.24, 0.84), (0.14, 0.06, 0.34), "Body")
    m.box("belt", "tan", (0, 0.0, 0.52), (0.64, 0.44, 0.12), "Body")
    m.box("buckle", "blade", (0, -0.24, 0.52), (0.16, 0.06, 0.14), "Body")
    m.box("tasset_f", "dark", (0, -0.20, 0.40), (0.36, 0.08, 0.18), "Body")
    m.box("cloak_up", "tan", (0, 0.24, 0.84), (0.58, 0.08, 0.44), "Body")
    m.box("cloak_lo", "tan", (0, 0.27, 0.44), (0.64, 0.08, 0.42), "Body")
    for s, suf in [(-1, "L"), (1, "R")]:
        m.box(f"paul_{suf}", "bone", (s * 0.40, 0.0, 1.06), (0.28, 0.36, 0.20), "Body")
        m.box(f"paul_rim_{suf}", "dark", (s * 0.42, 0.0, 0.96), (0.26, 0.38, 0.06), "Body")
        m.box(f"sp_a_{suf}", "bone", (s * 0.44, -0.06, 1.22), (0.09, 0.09, 0.16), "Body")
        m.box(f"sp_b_{suf}", "shade", (s * 0.48, 0.08, 1.18), (0.08, 0.08, 0.12), "Body")
    m.add_bone("Head", (0, 0.0, 1.12))
    m.box("skull", "bone", (0, -0.02, 1.32), (0.48, 0.46, 0.40), "Head")
    m.box("brow", "shade", (0, -0.24, 1.40), (0.44, 0.08, 0.10), "Head")
    m.box("jaw", "bone", (0, -0.14, 1.10), (0.36, 0.28, 0.12), "Head")
    m.box("teeth", "shade", (0, -0.27, 1.16), (0.28, 0.06, 0.07), "Head")
    for s, suf in [(-1, "L"), (1, "R")]:
        m.box(f"sock_{suf}", "dark", (s * 0.14, -0.25, 1.32), (0.12, 0.07, 0.11), "Head")
        m.box(f"eye_{suf}", "glow", (s * 0.14, -0.27, 1.32), (0.07, 0.05, 0.07), "Head")
        m.box(f"horn_a_{suf}", "tan", (s * 0.26, -0.02, 1.54), (0.10, 0.12, 0.18), "Head")
        m.box(f"horn_b_{suf}", "bone", (s * 0.30, 0.04, 1.68), (0.07, 0.09, 0.14), "Head")
    for s, suf in [(-1, "L"), (1, "R")]:
        m.add_bone(f"Arm_{suf}", (s * 0.40, 0.0, 0.98))
        m.box(f"uarm_{suf}", "dark", (s * 0.44, -0.04, 0.82), (0.16, 0.18, 0.24), f"Arm_{suf}")
        m.box(f"vamb_{suf}", "bone", (s * 0.44, -0.08, 0.62), (0.18, 0.20, 0.22), f"Arm_{suf}")
        if s == 1:
            m.box("sword_hilt", "tan", (0.44, -0.22, 0.52), (0.22, 0.10, 0.08), "Arm_R")
            m.box("sword_blade", "blade", (0.44, -0.56, 0.52), (0.09, 0.60, 0.12), "Arm_R")
            m.box("sword_tip", "bone", (0.44, -0.90, 0.52), (0.06, 0.12, 0.08), "Arm_R")
        else:
            m.box("shield_body", "dark", (-0.56, -0.14, 0.72), (0.08, 0.38, 0.52), "Arm_L")
            m.box("shield_rim", "bone", (-0.60, -0.14, 0.72), (0.05, 0.42, 0.56), "Arm_L")
            m.box("shield_boss", "blade", (-0.63, -0.14, 0.72), (0.06, 0.16, 0.18), "Arm_L")
        bn = f"Leg_{suf}"
        m.add_bone(bn, (s * 0.18, 0.0, 0.46))
        m.box(f"thigh_{suf}", "dark", (s * 0.18, 0.0, 0.34), (0.18, 0.20, 0.24), bn)
        m.box(f"knee_{suf}", "bone", (s * 0.18, -0.04, 0.22), (0.20, 0.22, 0.10), bn)
        m.box(f"greave_{suf}", "bone", (s * 0.18, 0.0, 0.12), (0.18, 0.20, 0.16), bn)
        m.box(f"boot_{suf}", "dark", (s * 0.18, -0.06, 0.04), (0.20, 0.28, 0.08), bn)
    return m


def cc_bell_warden() -> vk.SharpVoxelModel:
    m = vk.SharpVoxelModel({
        "bell": "8E9E7E", "bell_d": "5C6A52", "bell_ox": "A48E72",
        "armor": "A85234", "armor_d": "7E3A26", "iron": "4A3832",
        "rope": "DFC896", "rope_d": "B89E6C",
        "stone": "827878", "stone_d": "625A5A", "void": "1A1618",
    })
    m.set_body_pivot((0, 0.0, 0.92))
    m.box("chest", "armor", (0, 0.0, 1.38), (0.86, 0.50, 0.58), "Body")
    m.box("waist", "armor_d", (0, 0.0, 1.02), (0.72, 0.44, 0.24), "Body")
    for r_idx, sz in enumerate([1.54, 1.38, 1.22]):
        for c_idx, sx in enumerate([-0.24, 0.0, 0.24]):
            col = "armor_d" if (r_idx + c_idx) % 2 == 0 else "iron"
            m.box(f"tile_f_{r_idx}_{c_idx}", col, (sx, -0.26, sz), (0.20, 0.05, 0.13), "Body")
            if r_idx < 2:
                m.box(f"tile_b_{r_idx}_{c_idx}", col, (sx, 0.26, sz), (0.20, 0.05, 0.13), "Body")
    m.box("skirt_f", "armor_d", (0, -0.22, 0.78), (0.68, 0.08, 0.26), "Body")
    m.box("skirt_b", "iron", (0, 0.22, 0.78), (0.68, 0.08, 0.26), "Body")
    for s, suf in [(-1, "L"), (1, "R")]:
        m.box(f"skirt_s_{suf}", "armor", (s * 0.36, 0.0, 0.78), (0.08, 0.42, 0.26), "Body")
    m.box("belt_main", "rope", (0, 0.0, 0.94), (0.82, 0.52, 0.11), "Body")
    m.box("belt_rib", "rope_d", (0, -0.27, 0.94), (0.76, 0.04, 0.05), "Body")
    m.box("belt_knot", "rope", (0, -0.29, 0.92), (0.18, 0.10, 0.16), "Body")
    m.box("cord_l", "rope_d", (-0.07, -0.28, 0.72), (0.07, 0.07, 0.28), "Body")
    m.box("cord_r", "rope", (0.07, -0.28, 0.68), (0.07, 0.07, 0.34), "Body")
    m.add_bone("Head", (0, 0.0, 1.68))
    m.box("void_neck", "void", (0, -0.04, 1.72), (0.44, 0.40, 0.22), "Head")
    m.box("bell_rim", "bell_d", (0, 0.0, 1.80), (0.74, 0.68, 0.14), "Head")
    m.box("bell_t2", "bell", (0, 0.0, 1.94), (0.64, 0.60, 0.16), "Head")
    m.box("bell_rib", "bell_ox", (0, 0.0, 2.04), (0.66, 0.62, 0.06), "Head")
    m.box("bell_t3", "bell", (0, 0.0, 2.14), (0.54, 0.50, 0.16), "Head")
    m.box("bell_t4", "bell_d", (0, 0.0, 2.26), (0.42, 0.40, 0.12), "Head")
    m.box("bell_cap", "bell_ox", (0, 0.0, 2.35), (0.28, 0.28, 0.08), "Head")
    m.box("bell_ring", "bell_d", (0, 0.0, 2.46), (0.16, 0.16, 0.14), "Head")
    m.box("ox_patch_f", "bell_ox", (-0.12, -0.31, 1.96), (0.22, 0.04, 0.16), "Head")
    m.box("ox_patch_s", "bell_ox", (0.28, 0.06, 2.12), (0.04, 0.20, 0.14), "Head")
    for s, suf in [(-1, "L"), (1, "R")]:
        m.add_bone(f"Arm_{suf}", (s * 0.46, 0.0, 1.56))
        m.box(f"paul_1_{suf}", "armor", (s * 0.52, 0.0, 1.62), (0.28, 0.38, 0.16), f"Arm_{suf}")
        m.box(f"paul_2_{suf}", "iron", (s * 0.56, 0.0, 1.48), (0.26, 0.34, 0.12), f"Arm_{suf}")
        m.box(f"uarm_{suf}", "stone", (s * 0.56, -0.02, 1.28), (0.22, 0.24, 0.28), f"Arm_{suf}")
        m.box(f"elbow_{suf}", "stone_d", (s * 0.56, -0.02, 1.12), (0.24, 0.26, 0.10), f"Arm_{suf}")
        m.box(f"farm_{suf}", "stone", (s * 0.56, -0.06, 0.94), (0.22, 0.24, 0.26), f"Arm_{suf}")
        m.box(f"fist_{suf}", "stone_d", (s * 0.56, -0.08, 0.74), (0.24, 0.26, 0.16), f"Arm_{suf}")
        bn = f"Leg_{suf}"
        m.add_bone(bn, (s * 0.22, 0.0, 0.72))
        m.box(f"thigh_{suf}", "stone", (s * 0.22, 0.0, 0.58), (0.26, 0.30, 0.28), bn)
        m.box(f"knee_{suf}", "stone_d", (s * 0.22, -0.04, 0.42), (0.28, 0.32, 0.12), bn)
        m.box(f"greave_{suf}", "stone", (s * 0.22, 0.0, 0.24), (0.24, 0.28, 0.24), bn)
        m.box(f"boot_{suf}", "stone_d", (s * 0.22, -0.06, 0.07), (0.28, 0.38, 0.14), bn)
    return m


def dp_crystal_dragon() -> vk.SharpVoxelModel:
    m = vk.SharpVoxelModel({
        "body": "80A0C0", "steel": "5E7898", "dark": "203848",
        "belly": "D8EEFF", "wing": "90E8FF", "wing_hi": "B8F4FF", "crys": "90E8FF", "fang": "F4FAFF",
    })
    m.set_body_pivot((0, 0.02, 0.72))
    m.box("chest", "body", (0, -0.08, 0.88), (0.76, 0.66, 0.56), "Body")
    m.box("waist", "steel", (0, 0.22, 0.72), (0.64, 0.56, 0.46), "Body")
    for sy, sz in [(-0.40, 1.00), (-0.42, 0.82), (-0.38, 0.66)]:
        m.box(f"plate_{sz}", "belly", (0, sy, sz), (0.48, 0.10, 0.14), "Body")
    m.box("plate_0.50", "belly", (0, 0.04, 0.50), (0.48, 0.50, 0.12), "Body")
    m.box("crys_b1", "crys", (-0.16, 0.04, 1.24), (0.14, 0.16, 0.30), "Body")
    m.box("crys_b2", "wing_hi", (0.18, 0.24, 1.14), (0.12, 0.14, 0.26), "Body")
    m.box("crys_sh_l", "crys", (-0.40, -0.10, 1.18), (0.14, 0.14, 0.24), "Body")
    m.box("crys_sh_r", "wing_hi", (0.42, -0.08, 1.22), (0.16, 0.14, 0.28), "Body")
    m.add_bone("Tail", (0, 0.44, 0.60))
    m.box("tail_1", "body", (0, 0.64, 0.56), (0.40, 0.44, 0.34), "Tail")
    m.box("tail_2", "steel", (0, 0.96, 0.50), (0.28, 0.32, 0.26), "Tail")
    m.box("tail_3", "body", (0, 1.22, 0.48), (0.20, 0.28, 0.20), "Tail")
    m.box("tail_4", "steel", (0, 1.46, 0.54), (0.14, 0.24, 0.14), "Tail")
    m.box("tail_crys_c", "crys", (0, 1.66, 0.58), (0.18, 0.26, 0.12), "Tail")
    m.box("tail_crys_s", "wing_hi", (0, 1.62, 0.60), (0.34, 0.14, 0.08), "Tail")
    for s, suf in [(-1, "L"), (1, "R")]:
        m.add_bone(f"Wing_{suf}", (s * 0.34, 0.08, 1.06))
        m.box(f"w_arm1_{suf}", "dark", (s * 0.58, 0.04, 1.38), (0.56, 0.10, 0.10), f"Wing_{suf}", rot_deg=(0, -s * 34, 0))
        m.box(f"w_mem1_{suf}", "wing", (s * 0.60, 0.12, 1.22), (0.52, 0.06, 0.38), f"Wing_{suf}", rot_deg=(0, -s * 28, 0))
        m.box(f"w_arm2_{suf}", "dark", (s * 1.06, 0.08, 1.42), (0.56, 0.09, 0.09), f"Wing_{suf}", rot_deg=(0, s * 24, 0))
        m.box(f"w_mem2_{suf}", "wing_hi", (s * 1.06, 0.14, 1.22), (0.52, 0.06, 0.38), f"Wing_{suf}", rot_deg=(0, s * 22, 0))
        m.box(f"w_tip_{suf}", "wing", (s * 1.36, 0.16, 1.12), (0.22, 0.06, 0.36), f"Wing_{suf}", rot_deg=(0, s * 26, 0))
        m.box(f"w_strut1_{suf}", "dark", (s * 0.82, 0.10, 1.24), (0.07, 0.08, 0.44), f"Wing_{suf}")
        m.box(f"w_strut2_{suf}", "dark", (s * 1.14, 0.12, 1.14), (0.07, 0.08, 0.40), f"Wing_{suf}")
        m.box(f"w_horn_{suf}", "crys", (s * 0.82, -0.02, 1.62), (0.08, 0.08, 0.18), f"Wing_{suf}")
    m.add_bone("Head", (0, -0.26, 1.08))
    m.box("neck_1", "body", (0, -0.34, 1.22), (0.40, 0.32, 0.26), "Head")
    m.box("neck_2", "steel", (0, -0.38, 1.44), (0.34, 0.28, 0.24), "Head")
    m.box("neck_3", "body", (0, -0.44, 1.66), (0.30, 0.26, 0.22), "Head")
    m.box("throat", "belly", (0, -0.52, 1.44), (0.20, 0.08, 0.52), "Head")
    for nz in [1.32, 1.52, 1.72]:
        m.box(f"nsp_{nz}", "crys", (0, -0.28, nz), (0.09, 0.16, 0.12), "Head")
    m.box("cranium", "body", (0, -0.60, 1.84), (0.50, 0.46, 0.34), "Head")
    m.box("snout", "steel", (0, -0.94, 1.78), (0.34, 0.30, 0.22), "Head")
    m.box("nose_tip", "dark", (0, -1.10, 1.80), (0.24, 0.08, 0.14), "Head")
    m.box("jaw", "belly", (0, -0.82, 1.62), (0.36, 0.42, 0.10), "Head")
    for s, suf in [(-1, "L"), (1, "R")]:
        m.box(f"brow_{suf}", "dark", (s * 0.20, -0.78, 1.94), (0.14, 0.26, 0.08), "Head")
        m.box(f"socket_{suf}", "dark", (s * 0.20, -0.84, 1.84), (0.12, 0.14, 0.10), "Head")
        m.box(f"glow_eye_{suf}", "crys", (s * 0.22, -0.86, 1.84), (0.08, 0.08, 0.07), "Head")
        m.box(f"fang_{suf}", "fang", (s * 0.12, -1.00, 1.68), (0.05, 0.05, 0.07), "Head")
        m.box(f"horn_a_{suf}", "crys", (s * 0.18, -0.44, 2.04), (0.10, 0.22, 0.12), "Head")
        m.box(f"horn_b_{suf}", "wing_hi", (s * 0.20, -0.30, 2.12), (0.09, 0.20, 0.10), "Head")
        m.box(f"cheek_sp_{suf}", "crys", (s * 0.28, -0.56, 1.76), (0.10, 0.16, 0.08), "Head")
    for end, ly, lx, lh in [("F", -0.22, 0.30, 0.54), ("B", 0.36, 0.28, 0.54)]:
        for s, suf in [(-1, "L"), (1, "R")]:
            bn = f"Leg_{end}{suf}"
            m.add_bone(bn, (s * lx, ly, lh))
            m.box(f"thigh_{end}{suf}", "body", (s * lx, ly, lh * 0.72), (0.24, 0.26, lh * 0.56), bn)
            m.box(f"shin_{end}{suf}", "steel", (s * lx, ly, lh * 0.27), (0.20, 0.22, lh * 0.50), bn)
            m.box(f"claw_{end}{suf}", "crys", (s * lx, ly - 0.14, 0.04), (0.20, 0.14, 0.08), bn)
    return m


BOSSES = {
    "crypt-bat": (cc_crypt_bat, "fly", 1.10),
    "bone-warrior": (cc_bone_warrior, "biped", 1.85),
    "bell-warden": (cc_bell_warden, "biped", 2.10),
    "crystal-dragon": (dp_crystal_dragon, "quad", 2.20),
}


def main() -> None:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", default="crystal-dragon")
    parser.add_argument("--out", default=str(Path.cwd() / "out_voxel_boss"))
    args = parser.parse_args(argv)

    out_dir = Path(args.out)
    for slug in [s.strip() for s in args.only.split(",") if s.strip()]:
        fn, gait, metres = BOSSES[slug]
        report = vk.build_and_export_voxel(slug, fn, out_dir, gait=gait, target_axis="height", target_metres=metres)
        vk.render_four_angle_sheet(out_dir / f"{slug}.glb", out_dir / f"{slug}-sheet.png")
        print(slug, json.dumps(report))


if __name__ == "__main__":
    main()
