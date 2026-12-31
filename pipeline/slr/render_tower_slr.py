#!/usr/bin/env python3
"""
12U RACKMATE T2 TOWER — HYPERREALISTIC FOCUS-STACKED SLR PHOTOGRAPHY SUITE
(`dgxtower_repo/pipeline/slr/render_tower_slr.py`)

Matches the EXACT penthouse oiled walnut desk / sunset golden-hour skyline / Coke can scale /
Monstera / concrete architectural room / focus-stacked f/inf (`use_dof=False`, 256 samples,
3200x1800, Blender 5.0.1 OptiX on spark-1..4) production quality of the Desktop Stack SLR suite!

Renders 8 museum-grade 12U Tower SLR plates (`--plate T01..T08` or full plate name):
  - `T01` -> `T01_tower_hero_front_34_slr.png`
      Full 12U DeskPi RackMate T2 (brushed aluminum rails + clear acrylic side panels) populated with
      4x GB10 + MS-A2 + TL-SG108 + NA-FC1 on the penthouse walnut desk beside Coke can & Monstera.
  - `T02` -> `T02_tower_front_elevation_slr.png`
      Crisp front 3/4 architectural detail showing 2U linear-slat louvers, U12 Noctua NA-FC1 dial,
      U3 TL-SG108 V-grooves, and black-oxide M4 + M6 rack bolts.
  - `T03` -> `T03_tower_rear_full_cabled_slr.png`
      Full cabled 12U rear view showing 4x GB10 200GbE QSFP28 DAC closed ring, cobalt Cat6a cords into
      U3 TL-SG108, MS-A2 rear SFP28/PCIe NIC + 19V DC-IN, Rear LockBars, Signal-Orange Rear Rail Brackets
      bolted to the rear posts, braided PWM fan leads, and clean vertical PDU trunk.
  - `T04` -> `T04_tower_msa2_nic_slideout_slr.png`
      Hero close-up of Minisforum MS-A2 with an installed low-profile PCIe x16 dual-SFP28 NIC sliding
      halfway out of `MSA2_Airflow_Case_Body.stl` (52 mm bay clearance), Signal-Orange Rear Rail Brackets
      bolted into the M4 drop-in nut slots (`Z = 78.5 mm`), and Rear LockBar unbolted beside it.
  - `T05` -> `T05_tower_gb10_exploded_m4_slr.png`
      Exploded 2U GB10 shroud on the walnut desk showing `SHARED_Front_Fan_LockPlate_LinearSlots.stl`,
      dual 80x25 ARCTIC P8 fans, steel ISO 4032 M4 hex nuts hovering outside their 45-deg gable drop-in
      slots, black-oxide M4 bolts, Rear LockBar & Signal-Orange Rear Rail Brackets.
  - `T06` -> `T06_tower_40ppi_filters_compare_slr.png`
      Side-by-side comparison on the walnut desk of Option A (Front Slide-Out Cassette 40 PPI filter with
      porous foam strip partially slid out) vs Option B (Behind-Fan 2-Piece Base+Collar + Rear Foam Cages).
  - `T07` -> `T07_tower_internal_cutaway_airflow_slr.png`
      Dramatic cutaway of the 12U Tower showing glowing cold-blue -> warm-amber -> crimson co-flow streamlines
      through dual 80 mm P8 fans, 42-deg nose-cone splitter, 45-deg chevrons, and 4x GB10 + MS-A2.
  - `T08` -> `T08_tower_print_lines_m4_detail_slr.png`
      Macro architectural detail showing 0.20 mm perpendicular FDM layer lines, 45-deg gable drop-in M4
      hex-nut slot with steel M4 nut seated inside, and Rear Rail Bracket M4 engagement.
"""

import argparse
import math
import os
import sys
import numpy as np
try:
    import bpy
    import bmesh
    from mathutils import Vector, Euler
    HAS_BPY = True
except ImportError:
    bpy = None
    bmesh = None
    Vector = Euler = None
    HAS_BPY = False
import trimesh

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
ROOT = os.path.abspath(os.path.join(REPO, ".."))
STL_DIR = os.path.join(REPO, "dgx_tower", "stls")
DEFAULT_OUT_DIR = os.path.join(REPO, "dgx_tower", "media", "renders")
MM = 0.001

if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

if HAS_BPY:
    import render_hyperreal_4k as HR
    import render_cooling_and_printlines_slr as CPL
    import hardware_ports_and_cables as HPC

# Standard 12U RackMate T2 bay Z-offsets (mm, in Tower assembly local coordinates)
Z_A2 = 0.0
Z_U3 = 89.0
Z_GBS = (134.0, 223.0, 312.0, 401.0)
Z_U12 = 490.0

CLAMP_PTS_6 = [
    (36.5, 12.0), (36.5, 44.0), (36.5, 76.0),
    (217.5, 12.0), (217.5, 44.0), (217.5, 76.0),
]
CASSETTE_M4_PTS = [(217.5, 4.4), (217.5, 83.6)]
FAN_XS = (85.5, 168.5)
FAN_Z = 44.0
FAN_PITCH = 71.5
U1_HOLE_ZS = (6.15, 22.0, 37.85)
U2_HOLE_ZS = (5.9, 37.65, 50.35, 82.1)
RACK_HOLE_XS = (8.74, 245.26)
REAR_BRACKET_Z = 78.5
REAR_BRACKET_YS = (166.0, 192.0)

PLATE_FILES = {
    "T01": "T01_tower_hero_front_34_slr.jpg",
    "T02": "T02_tower_front_elevation_slr.jpg",
    "T03": "T03_tower_rear_full_cabled_slr.jpg",
    "T04": "T04_tower_msa2_nic_slideout_slr.jpg",
    "T05": "T05_tower_gb10_exploded_m4_slr.jpg",
    "T06": "T06_tower_40ppi_filters_compare_slr.jpg",
    "T07": "T07_tower_internal_cutaway_airflow_slr.jpg",
    "T08": "T08_tower_print_lines_m4_detail_slr.jpg",
    "T09": "T09_tower_dark_omarchy_hero_slr.jpg",
}

# Exact inverse print-orientation -> 12U assembly coordinate map for all 13 pre-oriented STLs
# Verified 100% det=+1 (preserves outward normals) against build_tower_zero_support_ci.py!
STL_ASM_SPECS = {
    "SHARED_Front_Fan_LockPlate_LinearSlots.stl":    ("y_up",   (0.0,   0.0,  0.0)),
    "GB10_Airflow_Case_Body.stl":                    ("y_up",   (27.5,  6.0,  0.0)),
    "MSA2_Airflow_Case_Body.stl":                    ("y_up",   (26.3,  6.0,  0.0)),
    "GB10_Airflow_Case_Rear_LockBar.stl":            ("z_up",   (32.0, 201.0, 13.0)),
    "MSA2_Airflow_Case_Rear_LockBar.stl":            ("z_up",   (27.5, 222.5,  8.0)),
    "OPTIONAL_SHARED_Rear_Rail_Bracket_Left.stl":    ("nx_up",  (0.0,  126.0, 44.0)),
    "OPTIONAL_SHARED_Rear_Rail_Bracket_Right.stl":   ("px_up",  (226.7, 126.0, 44.0)),
    "OPTIONAL_Front_Plate_BehindFan_Base.stl":       ("y_up",   (0.0,   0.0,  0.0)),
    "OPTIONAL_Front_Plate_BehindFan_Collar.stl":     ("y_up",   (30.0, -10.0, 0.0)),
    "OPTIONAL_BehindFan_40PPI_Foam_Cage.stl":        ("ny_up",  (-39.8, 0.0, -39.8)),
    "OPTIONAL_Front_Plate_FrontCassette_Filter.stl": ("y_up",   (30.0, -13.5, 0.0)),
    "ROUTER_TL-SG108_1U_RackMount.stl":              ("y_up",   (0.0,   0.0,  0.0)),
}


def _inv_orient(v: np.ndarray, mode: str) -> np.ndarray:
    """Exact det=+1 inverse rotation from pre-oriented slicer bed coords (+Z print up) back to 12U assembly coords."""
    if mode == "y_up":
        return np.column_stack([v[:, 0], v[:, 2], -v[:, 1]])
    if mode == "ny_up":
        return np.column_stack([v[:, 0], -v[:, 2], v[:, 1]])
    if mode == "nx_up":
        return np.column_stack([-v[:, 2], v[:, 1], v[:, 0]])
    if mode == "px_up":
        return np.column_stack([v[:, 2], v[:, 1], -v[:, 0]])
    return v.copy()


def load_tower_stl(fname: str) -> trimesh.Trimesh:
    path = os.path.join(STL_DIR, fname)
    tm = trimesh.load(path, force="mesh").copy()
    mode, min_xyz = STL_ASM_SPECS[fname]
    va = _inv_orient(tm.vertices, mode)
    va[:, 0] += min_xyz[0] - va[:, 0].min()
    va[:, 1] += min_xyz[1] - va[:, 1].min()
    va[:, 2] += min_xyz[2] - va[:, 2].min()
    tm.vertices = va
    return tm


def load_nafc1_panel_and_clip():
    """Splits the combined bed-flat NA-FC1 STL into its 1U rack panel and rear drop-in retention clip."""
    path = os.path.join(STL_DIR, "FAN_CONTROLLER_Noctua_NA-FC1_1U_RackMount.stl")
    tm = trimesh.load(path, force="mesh")
    parts = tm.split(only_watertight=False)
    panel = max(parts, key=lambda p: p.extents[0]).copy()
    clip = min(parts, key=lambda p: p.extents[0]).copy()

    vp = _inv_orient(panel.vertices, "y_up")
    vp[:, 0] += 0.0 - vp[:, 0].min()
    vp[:, 1] += 0.0 - vp[:, 1].min()
    vp[:, 2] += 0.0 - vp[:, 2].min()
    panel.vertices = vp

    vc = _inv_orient(clip.vertices, "ny_up")
    vc[:, 0] += 127.0 - 0.5 * (vc[:, 0].min() + vc[:, 0].max())
    vc[:, 1] += 19.1 - vc[:, 1].min()
    vc[:, 2] += 22.0 - 0.5 * (vc[:, 2].min() + vc[:, 2].max())
    clip.vertices = vc
    return panel, clip


# =============================================================================
# MATERIALS (COHESIVE WITH DESKTOP STACK SLR PALETTE)
# =============================================================================

def make_40ppi_foam_mat(name="Tower_40PPI_Foam"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.feature = "DISTANCE_TO_EDGE"
    vor.inputs["Scale"].default_value = 980.0
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.0
    mr.inputs["From Max"].default_value = 0.14
    mr.inputs["To Min"].default_value = 0.048
    mr.inputs["To Max"].default_value = 0.008
    mr.clamp = True
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.88
    bmp.inputs["Distance"].default_value = 0.0009
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    nt.links.new(vor.outputs["Distance"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(vor.outputs["Distance"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.94
    return mat


def make_clear_acrylic_mat(name="Tower_ClearAcrylic"):
    """Anti-reflective clear cast acrylic with crisp edge Fresnel glint (zero milky glare!)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    trp = nt.nodes.new("ShaderNodeBsdfTransparent")
    trp.inputs["Color"].default_value = (0.97, 0.99, 1.0, 1.0)
    glo = nt.nodes.new("ShaderNodeBsdfGlossy")
    glo.inputs["Color"].default_value = (0.94, 0.98, 1.0, 1.0)
    glo.inputs["Roughness"].default_value = 0.022
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.20
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 0.22
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "ADD"
    add.inputs[1].default_value = 0.035
    nt.links.new(lw.outputs["Fresnel"], mul.inputs[0])
    nt.links.new(mul.outputs["Value"], add.inputs[0])
    nt.links.new(add.outputs["Value"], mix.inputs["Fac"])
    nt.links.new(trp.outputs["BSDF"], mix.inputs[1])
    nt.links.new(glo.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return mat


def make_tower_mats(layer_strength=0.11):
    return {
        "body":       CPL.make_directional_fdm_mat("Twr_BodyASA",    (68, 74, 82),   print_axis="Y", rough=0.40, cf_speckle=False, layer_strength=layer_strength),
        "plate":      CPL.make_directional_fdm_mat("Twr_PlateCF",    (28, 31, 37),   print_axis="Y", rough=0.42, cf_speckle=True,  layer_strength=layer_strength),
        "lockbar":    CPL.make_directional_fdm_mat("Twr_LockASA",    (46, 51, 58),   print_axis="Z", rough=0.40, cf_speckle=False, layer_strength=layer_strength),
        "orange_x":   CPL.make_directional_fdm_mat("Twr_OrangeX",    (234, 86, 20),  print_axis="X", rough=0.33, cf_speckle=False, layer_strength=layer_strength),
        "orange_y":   CPL.make_directional_fdm_mat("Twr_OrangeY",    (234, 86, 20),  print_axis="Y", rough=0.33, cf_speckle=False, layer_strength=layer_strength),
        "alu_t2":     HR.make_metal_mat("Twr_RackAlu",     (18, 20, 24),    rough=0.28, metal=0.88, bevel_r=0.00035),
        "alu_rail":   HR.make_metal_mat("Twr_RackRailBlk", (32, 35, 40),    rough=0.32, metal=0.84, bevel_r=0.00025),
        "acrylic":    make_clear_acrylic_mat("Twr_ClearAcrylic"),
        "rubber":     HR.make_simple_mat("Twr_RubberFoot", (14, 15, 18),    rough=0.86),
        "spark_gold": HR.make_metal_mat("Twr_SparkGold",   (192, 166, 122), rough=0.22, metal=0.90, bevel_r=0.00035),
        "spark_trim": HR.make_metal_mat("Twr_SparkTrim",   (76, 65, 48),    rough=0.30, metal=0.82),
        "msa2_gun":   HR.make_metal_mat("Twr_MSA2Gun",     (38, 42, 50),    rough=0.25, metal=0.84, bevel_r=0.00035),
        "msa2_trim":  HR.make_metal_mat("Twr_MSA2Trim",    (22, 24, 29),    rough=0.36, metal=0.65),
        "sw_blk":     HR.make_metal_mat("Twr_SwitchBlk",   (26, 29, 35),    rough=0.30, metal=0.78),
        "fan_frame":  HR.make_simple_mat("Twr_P8Frame",    (20, 22, 26),    rough=0.40, metal=0.12),
        "fan_blade":  HR.make_simple_mat("Twr_P8Blade",    (28, 30, 36),    rough=0.34, metal=0.18),
        "bolt_blk":   HR.make_metal_mat("Twr_M4BoltBlk",   (22, 24, 28),    rough=0.22, metal=0.92, bevel_r=0.00018),
        "bolt_hex":   HR.make_simple_mat("Twr_M4HexCav",   (7, 8, 10),      rough=0.70),
        "nut_steel":  HR.make_metal_mat("Twr_M4NutSteel",  (204, 208, 214), rough=0.17, metal=0.96, bevel_r=0.00016),
        "nic_steel":  HR.make_metal_mat("Twr_NICBracket",  (196, 200, 206), rough=0.20, metal=0.94, bevel_r=0.00015),
        "nic_pcb":    HR.make_simple_mat("Twr_NIC_PCB",    (16, 46, 30),    rough=0.36, metal=0.10),
        "nic_copper": HR.make_metal_mat("Twr_NIC_Copper",  (198, 114, 58),  rough=0.22, metal=0.94),
        "noctua_brn": HR.make_metal_mat("Twr_NoctuaDial",  (124, 66, 38),   rough=0.26, metal=0.58),
        "pdu_blk":    HR.make_metal_mat("Twr_PDUBody",     (22, 24, 28),    rough=0.34, metal=0.78),
        "foam_40ppi": make_40ppi_foam_mat("Twr_40PPI_Foam"),
        "led_green":  HR.make_simple_mat("Twr_LEDGreen",   (36, 245, 96),   rough=0.2, emit_rgb=(36, 245, 96), emit_str=4.5),
        "led_white":  HR.make_simple_mat("Twr_LEDWhite",   (235, 245, 255), rough=0.2, emit_rgb=(235, 245, 255), emit_str=4.2),
        "led_amber":  HR.make_simple_mat("Twr_LEDAmber",   (255, 165, 28),  rough=0.2, emit_rgb=(255, 165, 28), emit_str=3.8),
        "led_red":    HR.make_simple_mat("Twr_LEDRed",     (255, 48, 32),   rough=0.2, emit_rgb=(255, 48, 32), emit_str=4.0),
    }


# =============================================================================
# GEOMETRY BUILDERS (FANS, FASTENERS, HARDWARE DEVICES, RACKMATE T2, CABLES)
# =============================================================================

def mk_box(name, x0, y0, z0, dx, dy, dz, mat, parent, bevel_mm=0.0):
    # Skip Bevel modifier on tiny sub-4mm geometry to keep OptiX BVH lean and 100% crash-free
    bev = bevel_mm if (bevel_mm >= 0.4 and min(dx, dy, dz) >= 4.0) else 0.0
    ob = HR.add_box(name, x0 + 0.5 * dx, y0 + 0.5 * dy, z0, dx, dy, dz, mat, bevel_mm=bev)
    ob.parent = parent
    return ob


def mk_cyl_axis(name, cx, cy, cz, r, h, axis, mat, parent, verts=24):
    ob = HR.add_cyl(name, 0, 0, 0, r, h, mat, verts=verts)
    if axis == "X":
        ob.rotation_euler = (0.0, math.radians(90.0), 0.0)
    elif axis == "Y":
        ob.rotation_euler = (math.radians(90.0), 0.0, 0.0)
    ob.location = (cx * MM, cy * MM, cz * MM)
    if parent is not None:
        ob.parent = parent
    return ob


_MESH_CACHE = {}


def _get_cached_stl_mesh(key: str, tm: trimesh.Trimesh, mat):
    ck = ("stl", key, mat.name)
    me = _MESH_CACHE.get(ck)
    if me is None or me.name not in bpy.data.meshes:
        me = bpy.data.meshes.new(f"M_{key}_{mat.name}")
        me.from_pydata((tm.vertices * MM).tolist(), [], tm.faces.tolist())
        me.update()
        me.materials.append(mat)
        _MESH_CACHE[ck] = me
    return me


def add_stl_inst(name, key, tm, mat, loc_mm=(0, 0, 0), parent=None, unique=False):
    if unique:
        me = bpy.data.meshes.new(name)
        me.from_pydata((tm.vertices * MM).tolist(), [], tm.faces.tolist())
        me.update()
        me.materials.append(mat)
    else:
        me = _get_cached_stl_mesh(key, tm, mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = (loc_mm[0] * MM, loc_mm[1] * MM, loc_mm[2] * MM)
    if parent is not None:
        ob.parent = parent
    return ob


def _get_bolt_mesh(cache_key: str, r_head: float, h_head: float, r_hex: float, shank_len: float, m_bolt, m_hex, washer_r: float = 0.0):
    """Builds ONE clean multi-material bmesh socket-head cap screw along +Z (cached for GPU instancing!)."""
    ck = ("bolt", cache_key, round(shank_len, 2), m_bolt.name)
    me = _MESH_CACHE.get(ck)
    if me is not None and me.name in bpy.data.meshes:
        return me
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=20, radius1=r_head * MM, radius2=r_head * MM, depth=h_head * MM)
    for v in bm.verts:
        v.co.z -= 0.5 * h_head * MM
    if washer_r > 0.0:
        ret = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=20, radius1=washer_r * MM, radius2=washer_r * MM, depth=1.1 * MM)
        for v in ret["verts"]:
            v.co.z -= 0.55 * MM
    if shank_len > 0.1:
        ret = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=16, radius1=1.98 * MM, radius2=1.98 * MM, depth=shank_len * MM)
        for v in ret["verts"]:
            v.co.z += 0.5 * shank_len * MM
    ret_h = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=6, radius1=r_hex * MM, radius2=r_hex * MM, depth=0.6 * MM)
    hex_verts = set(ret_h["verts"])
    for v in hex_verts:
        v.co.z -= (h_head + 0.1) * MM
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces:
        f.material_index = 1 if all(v in hex_verts for v in f.verts) else 0
    me = bpy.data.meshes.new(f"BoltMesh_{cache_key}_{int(shank_len)}")
    bm.to_mesh(me); bm.free()
    me.materials.append(m_bolt)
    me.materials.append(m_hex)
    _MESH_CACHE[ck] = me
    return me


def add_m4_bolt_y(tag, cx, y_head, cz, shank_len, mats, parent, direction="+Y"):
    """ISO 4762 M4 black-oxide socket-head cap screw oriented along Y (instanced mesh!)."""
    me = _get_bolt_mesh("m4", 3.5, 3.6, 1.75, shank_len, mats["bolt_blk"], mats["bolt_hex"])
    ob = bpy.data.objects.new(tag, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = (cx * MM, y_head * MM, cz * MM)
    ob.rotation_euler = (math.radians(-90.0 if direction == "+Y" else 90.0), 0.0, 0.0)
    if parent is not None:
        ob.parent = parent
    return ob


def add_m4_bolt_x(tag, x_head, cy, cz, shank_len, mats, parent, direction="+X"):
    """ISO 4762 M4 black-oxide socket-head cap screw oriented along X (instanced mesh!)."""
    me = _get_bolt_mesh("m4", 3.5, 3.6, 1.75, shank_len, mats["bolt_blk"], mats["bolt_hex"])
    ob = bpy.data.objects.new(tag, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = (x_head * MM, cy * MM, cz * MM)
    ob.rotation_euler = (0.0, math.radians(90.0 if direction == "+X" else -90.0), 0.0)
    if parent is not None:
        ob.parent = parent
    return ob


def add_m4_hex_nut(tag, cx, cy, cz, axis, mats, parent):
    """Bright zinc/steel ISO 4032 M4 hex nut (7.0 mm AF, 3.2 mm thick, instanced mesh!)."""
    ck = ("nut_m4", mats["nut_steel"].name)
    me = _MESH_CACHE.get(ck)
    if me is None or me.name not in bpy.data.meshes:
        r_ac = 7.0 / math.sqrt(3.0)
        bm = bmesh.new()
        h = 1.6 * MM
        r_in = 1.95 * MM
        r_out = r_ac * MM
        n_s = 6
        v_ob = [bm.verts.new((r_out * math.cos(k * math.pi / 3.0), r_out * math.sin(k * math.pi / 3.0), -h)) for k in range(n_s)]
        v_ot = [bm.verts.new((r_out * math.cos(k * math.pi / 3.0), r_out * math.sin(k * math.pi / 3.0), +h)) for k in range(n_s)]
        v_ib = [bm.verts.new((r_in  * math.cos(k * math.pi / 3.0), r_in  * math.sin(k * math.pi / 3.0), -h)) for k in range(n_s)]
        v_it = [bm.verts.new((r_in  * math.cos(k * math.pi / 3.0), r_in  * math.sin(k * math.pi / 3.0), +h)) for k in range(n_s)]
        for k in range(n_s):
            kn = (k + 1) % n_s
            bm.faces.new([v_ob[k], v_ob[kn], v_ot[kn], v_ot[k]])
            bm.faces.new([v_it[k], v_it[kn], v_ib[kn], v_ib[k]])
            bm.faces.new([v_ot[k], v_ot[kn], v_it[kn], v_it[k]])
            bm.faces.new([v_ib[k], v_ib[kn], v_ob[kn], v_ob[k]])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        me = bpy.data.meshes.new("M4_ISO4032_NutMesh")
        bm.to_mesh(me); bm.free()
        me.materials.append(mats["nut_steel"])
        _MESH_CACHE[ck] = me
    ob = bpy.data.objects.new(tag, me)
    bpy.context.scene.collection.objects.link(ob)
    if axis == "Y":
        ob.rotation_euler = (math.radians(90.0), 0.0, 0.0)
    elif axis == "X":
        ob.rotation_euler = (0.0, math.radians(90.0), 0.0)
    ob.location = (cx * MM, cy * MM, cz * MM)
    if parent is not None:
        ob.parent = parent
    return ob


def add_m6_rack_bolt(tag, cx, y_head, cz, mats, parent, direction="+Y"):
    me = _get_bolt_mesh("m6", 4.4, 3.6, 2.2, 0.0, mats["bolt_blk"], mats["bolt_hex"], washer_r=5.2)
    ob = bpy.data.objects.new(tag, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = (cx * MM, y_head * MM, cz * MM)
    ob.rotation_euler = (math.radians(-90.0 if direction == "+Y" else 90.0), 0.0, 0.0)
    if parent is not None:
        ob.parent = parent
    return ob


def add_arctic_p8_fan(tag, cx, y_front, cz, mats, parent, include_frame=True):
    """Realistic 80 x 80 x 25 mm ARCTIC P8 PWM PST static-pressure fan (5 swept blades + square frame)."""
    cy = y_front + 12.5
    if include_frame:
        # Outer 80x80x25mm housing perimeter (top, bottom, left, right rails + 4 corner ears)
        mk_box(f"{tag}_FT", cx - 39.8, y_front, cz + 35.8, 79.6, 24.8, 4.0, mats["fan_frame"], parent, bevel_mm=0.8)
        mk_box(f"{tag}_FB", cx - 39.8, y_front, cz - 39.8, 79.6, 24.8, 4.0, mats["fan_frame"], parent, bevel_mm=0.8)
        mk_box(f"{tag}_FL", cx - 39.8, y_front, cz - 36.0, 4.0, 24.8, 72.0, mats["fan_frame"], parent, bevel_mm=0.8)
        mk_box(f"{tag}_FR", cx + 35.8, y_front, cz - 36.0, 4.0, 24.8, 72.0, mats["fan_frame"], parent, bevel_mm=0.8)
        for dx in (-35.75, 35.75):
            for dz in (-35.75, 35.75):
                mk_box(f"{tag}_Er_{int(dx)}_{int(dz)}", cx + dx - 4.2, y_front, cz + dz - 4.2, 8.4, 24.8, 8.4, mats["fan_frame"], parent, bevel_mm=0.6)
    # Central motor hub + 5 swept pressure-optimized ARCTIC P8 blades
    mk_cyl_axis(f"{tag}_Hub", cx, cy, cz, 14.5, 22.0, "Y", mats["fan_frame"], parent, verts=28)
    for k in range(5):
        ang = k * (2.0 * math.pi / 5.0) + 0.3
        bx = cx + math.cos(ang) * 23.0
        bz = cz + math.sin(ang) * 23.0
        bl = HR.add_box(f"{tag}_Bl_{k}", 0, 0, 0, 24.0, 14.0, 6.2, mats["fan_blade"], bevel_mm=0.8)
        bl.location = (bx * MM, cy * MM, bz * MM)
        bl.rotation_euler = (math.radians(28.0), ang + 0.35, 0.0)
        bl.parent = parent


def add_detailed_gb10(tag, z_bay, mats, pm, parent, dy_slide=0.0, add_ports=True):
    """Photorealistic Champagne-Gold NVIDIA DGX Spark (150 x 148 x 50.5 mm at X=52..202, Y=50.5..198.5, Z=z_bay+15.5..66.0)."""
    x0, y0, z0 = 52.0, 50.5 + dy_slide, z_bay + 15.5
    mk_box(f"{tag}_Core", x0 + 3.0, y0 + 2.0, z0 + 3.0, 144.0, 144.0, 44.0, mats["msa2_trim"], parent)
    mk_box(f"{tag}_Top",  x0, y0, z0 + 42.5, 150.0, 148.0, 8.0, mats["spark_gold"], parent, bevel_mm=1.6)
    mk_box(f"{tag}_Bot",  x0, y0, z0,        150.0, 148.0, 6.5, mats["spark_gold"], parent, bevel_mm=1.4)
    mk_box(f"{tag}_Seam", x0 + 1.2, y0 + 0.8, z0 + 40.5, 147.6, 146.4, 2.2, mats["spark_trim"], parent)
    for sx in (x0, x0 + 144.0):
        mk_box(f"{tag}_CF_{int(sx)}", sx, y0,         z0 + 3.0, 6.0, 10.0, 44.0, mats["spark_gold"], parent, bevel_mm=0.8)
        mk_box(f"{tag}_CR_{int(sx)}", sx, y0 + 138.0, z0 + 3.0, 6.0, 10.0, 44.0, mats["spark_gold"], parent, bevel_mm=0.8)
        for ri, rz in enumerate((11.0, 19.5, 28.0, 36.5)):
            mk_box(f"{tag}_SR_{int(sx)}_{ri}", sx + (0.0 if sx == x0 else 2.8), y0 + 10.0, z0 + rz, 3.2, 128.0, 3.4, mats["spark_gold"], parent, bevel_mm=0.4)
    for fi, fz in enumerate((11.0, 18.0, 25.0, 32.0, 39.0)):
        mk_box(f"{tag}_FR_{fi}", x0 + 6.0, y0 - 0.4, z0 + fz, 138.0, 2.8, 2.6, mats["spark_gold"], parent, bevel_mm=0.3)
    mk_box(f"{tag}_LED", x0 + 12.0, y0 - 0.5, z0 + 44.0, 12.0, 2.0, 1.6, mats["led_green"], parent)

    if add_ports:
        y_io = y0 + 147.8
        zc = z_bay + 34.0
        mk_box(f"{tag}_IOB", 56.0, y_io, zc - 10.0, 142.0, 1.8, 20.0, pm["io_bezel"], parent)
        for vx in range(60, 194, 7):
            mk_box(f"{tag}_V{vx}", vx, y_io + 0.3, zc + 12.5, 4.2, 1.4, 9.5, pm["port_hole"], parent)
        mk_cyl_axis(f"{tag}_Pwr", 189.0, y_io + 1.4, zc, 3.2, 2.2, "Y", pm["cage_metal"], parent, verts=16)
        for ui, ux in enumerate((178.0, 169.0, 160.0, 151.0)):
            mk_box(f"{tag}_UC{ui}", ux - 3.8, y_io + 0.8, zc - 1.8, 7.6, 1.8, 3.6, pm["cage_metal"], parent)
            mk_box(f"{tag}_UH{ui}", ux - 2.9, y_io + 1.3, zc - 1.0, 5.8, 1.6, 2.0, pm["port_hole"], parent)
        mk_box(f"{tag}_HD", 136.0 - 7.25, y_io + 0.8, zc - 2.75, 14.5, 1.8, 5.5, pm["cage_metal"], parent)
        mk_box(f"{tag}_RJ", 119.0 - 7.0, y_io + 0.8, zc - 6.1, 14.0, 2.0, 12.2, pm["cage_metal"], parent)
        mk_box(f"{tag}_RH", 119.0 - 5.6, y_io + 1.3, zc - 4.6, 11.2, 1.8, 9.2, pm["port_hole"], parent)
        mk_box(f"{tag}_RL1", 119.0 - 5.2, y_io + 1.6, zc + 3.6, 1.6, 1.6, 1.6, mats["led_green"], parent)
        mk_box(f"{tag}_RL2", 119.0 + 3.6, y_io + 1.6, zc + 3.6, 1.6, 1.6, 1.6, mats["led_amber"], parent)
        for qi, qx in enumerate((95.0, 72.0)):
            mk_box(f"{tag}_QC{qi}", qx - 9.5, y_io + 0.8, zc - 5.4, 19.0, 2.6, 10.8, pm["cage_metal"], parent)
            mk_box(f"{tag}_QH{qi}", qx - 8.2, y_io + 1.5, zc - 4.1, 16.4, 2.2, 8.2, pm["port_hole"], parent)
            mk_box(f"{tag}_QL{qi}", qx - 1.0, y_io + 1.8, zc + 5.8, 2.0, 1.6, 1.6, mats["led_green"], parent)


def add_detailed_msa2_with_pcie_nic(tag, z_bay, mats, pm, parent, dy_slide=0.0, add_ports=True):
    """
    Photorealistic Minisforum MS-A2 (189 x 196 x 48 mm + 1.5 mm rubber feet = 49.5 mm total inside 52 mm bay!)
    WITH an installed low-profile PCIe x16 dual-SFP28 25GbE/100GbE NIC cleanly visible at the upper-rear slot!
    """
    x0 = 32.5
    y0 = 42.5 + dy_slide
    z_foot = z_bay + 19.5
    z0 = z_foot + 1.5  # 1.5 mm rubber feet -> top of chassis at z_bay + 69.0 mm (strictly < 71.5 mm bay ceiling!)

    # 4 rubber feet under chassis
    for fx in (x0 + 14.0, x0 + 161.0):
        for fy in (y0 + 14.0, y0 + 168.0):
            mk_cyl_axis(f"{tag}_Ft_{int(fx)}_{int(fy)}", fx + 7.0, fy + 7.0, z_foot + 0.75, 6.5, 1.5, "Z", mats["rubber"], parent, verts=16)

    # Inner dark core + machined gunmetal aluminum outer shell + perforated top deck
    mk_box(f"{tag}_Core",  x0 + 4.0, y0 + 3.0, z0 + 3.0, 181.0, 190.0, 42.0, mats["msa2_trim"], parent)
    mk_box(f"{tag}_Bot",   x0, y0, z0, 189.0, 196.0, 5.5, mats["msa2_gun"], parent, bevel_mm=1.2)
    mk_box(f"{tag}_SideL", x0, y0, z0, 5.0, 196.0, 48.0, mats["msa2_gun"], parent, bevel_mm=1.0)
    mk_box(f"{tag}_SideR", x0 + 184.0, y0, z0, 5.0, 196.0, 48.0, mats["msa2_gun"], parent, bevel_mm=1.0)
    mk_box(f"{tag}_TopF",  x0, y0, z0 + 42.5, 189.0, 26.0, 5.5, mats["msa2_gun"], parent, bevel_mm=1.0)
    mk_box(f"{tag}_TopR",  x0, y0 + 170.0, z0 + 42.5, 189.0, 26.0, 5.5, mats["msa2_gun"], parent, bevel_mm=1.0)
    for ti in range(9):
        ty = y0 + 30.0 + ti * 15.5
        mk_box(f"{tag}_TL_{ti}", x0 + 5.0, ty, z0 + 43.8, 179.0, 8.5, 4.2, mats["msa2_gun"], parent, bevel_mm=0.4)
    # Front bezel w/ LED ring & USB-A
    mk_box(f"{tag}_Front", x0 + 4.0, y0 - 0.5, z0 + 5.0, 181.0, 3.0, 38.0, mats["msa2_trim"], parent)
    mk_box(f"{tag}_PwrLED", x0 + 18.0, y0 - 1.0, z0 + 23.0, 9.0, 2.2, 2.2, mats["led_white"], parent)
    for ui, ux in enumerate((48.0, 66.0)):
        mk_box(f"{tag}_FU{ui}", x0 + ux, y0 - 0.9, z0 + 21.0, 13.0, 2.2, 5.5, pm["cage_metal"], parent)

    # Installed Low-Profile PCIe x16 Dual-SFP28 NIC inside upper-right expansion bay (visible through top louver & rear!)
    # Low-profile bracket (79.2 x 18.4 mm) seated flush at rear Y = y0 + 195.8, X = 46..126, Z = z0 + 26.0..44.4
    mk_box(f"{tag}_NIC_PCB",  52.0, y0 + 82.0, z0 + 30.0, 68.0, 112.0, 2.0, mats["nic_pcb"], parent)
    for fi in range(7):
        mk_box(f"{tag}_NIC_Fin{fi}", 58.0 + fi * 8.0, y0 + 112.0, z0 + 32.0, 2.4, 52.0, 8.5, mats["nic_copper"], parent)
    # Brushed stainless low-profile PCIe face bracket + ventilation slots + dual metallic SFP28 cages!
    y_io = y0 + 195.8
    mk_box(f"{tag}_NIC_Brk", 44.0, y_io + 0.3, z0 + 26.5, 84.0, 2.0, 18.0, mats["nic_steel"], parent, bevel_mm=0.25)
    for qi, qx in enumerate((64.0, 92.0)):
        mk_box(f"{tag}_NIC_SFP{qi}", qx - 8.5, y_io + 0.9, z0 + 30.0, 17.0, 3.2, 10.6, pm["cage_metal"], parent, bevel_mm=0.2)
        mk_box(f"{tag}_NIC_SFH{qi}", qx - 6.8, y_io + 1.8, z0 + 31.3, 13.6, 2.6, 8.0,  pm["port_hole"], parent)
        mk_box(f"{tag}_NIC_LED{qi}", qx + 6.5, y_io + 2.2, z0 + 41.2, 1.8, 1.6, 1.8, mats["led_green"], parent)
    for vi in range(4):
        mk_box(f"{tag}_NIC_Vent{vi}", 108.0 + vi * 4.2, y_io + 0.7, z0 + 30.5, 2.2, 1.8, 10.0, pm["port_hole"], parent)

    if add_ports:
        zc = z0 + 14.0  # lower motherboard I/O strip below the low-profile PCIe NIC!
        mk_box(f"{tag}_IOB", 38.0, y_io, zc - 9.0, 178.0, 1.8, 18.0, pm["io_bezel"], parent)
        # 19V DC-IN far left (+X = 204 mm)
        mk_cyl_axis(f"{tag}_DC_O", 204.0, y_io + 1.4, zc, 5.2, 2.4, "Y", pm["cage_metal"], parent, verts=16)
        mk_cyl_axis(f"{tag}_DC_I", 204.0, y_io + 1.6, zc, 3.0, 2.6, "Y", pm["port_hole"], parent, verts=14)
        mk_cyl_axis(f"{tag}_DC_P", 204.0, y_io + 1.7, zc, 0.9, 2.8, "Y", pm["gold_pin"], parent, verts=10)
        # Dual onboard 10G SFP+ (178, 160)
        for si, sx in enumerate((178.0, 160.0)):
            mk_box(f"{tag}_SFPC{si}", sx - 7.25, y_io + 0.8, zc - 4.8, 14.5, 2.4, 9.6, pm["cage_metal"], parent)
            mk_box(f"{tag}_SFPH{si}", sx - 6.1,  y_io + 1.4, zc - 3.6, 12.2, 2.0, 7.2, pm["port_hole"], parent)
        # Dual 2.5GbE RJ45 (138, 120)
        for ri, rx in enumerate((138.0, 120.0)):
            mk_box(f"{tag}_RJC{ri}", rx - 7.0, y_io + 0.8, zc - 5.8, 14.0, 2.0, 11.6, pm["cage_metal"], parent)
            mk_box(f"{tag}_RJH{ri}", rx - 5.6, y_io + 1.3, zc - 4.4, 11.2, 1.8, 8.8, pm["port_hole"], parent)
            mk_box(f"{tag}_RJL{ri}", rx - 5.0, y_io + 1.6, zc + 3.4, 1.6, 1.6, 1.6, mats["led_green"], parent)
        # HDMI + USB-C/A (98, 82, 68, 54)
        mk_box(f"{tag}_HD", 98.0 - 7.25, y_io + 0.8, zc - 2.6, 14.5, 1.8, 5.2, pm["cage_metal"], parent)
        for ui, ux in enumerate((82.0, 68.0, 54.0)):
            mk_box(f"{tag}_US{ui}", ux - 5.75, y_io + 0.8, zc - 2.6, 11.5, 1.8, 5.2, pm["cage_metal"], parent)


def add_u3_switch_hardware(z_u3, mats, pm, parent):
    """TP-Link TL-SG108 seated at exact shifted bay position Y = 35.5..136.5 mm (rear 8x RJ45 at Y=136.5!)."""
    mk_box("U3_SG108", 48.0, 35.5, z_u3 + 9.2, 158.0, 101.0, 25.0, mats["sw_blk"], parent, bevel_mm=1.0)
    y0 = 136.3
    zc = z_u3 + 21.7
    mk_box("U3_IOStrip", 53.0, y0, zc - 9.0, 148.0, 1.6, 18.0, pm["io_bezel"], parent)
    for pi in range(8):
        px = 64.0 + pi * 16.0
        mk_box(f"U3_RJ_C{pi}", px - 6.5,  y0 + 0.6, zc - 5.6, 13.0, 1.8, 11.2, pm["cage_metal"], parent)
        mk_box(f"U3_RJ_H{pi}", px - 5.25, y0 + 1.1, zc - 4.3, 10.5, 1.6, 8.6,  pm["port_hole"], parent)
        if pi < 6:
            mk_box(f"U3_LED{pi}", px - 4.5, y0 + 1.4, zc + 3.2, 1.5, 1.5, 1.5, mats["led_green"], parent)


def add_u12_nafc1_hardware(z_u12, mats, parent):
    """Noctua NA-FC1 PWM controller seated inside U12 pocket with bronze knurled rotary dial protruding cleanly out front!"""
    mk_box("U12_NAFC1_Body", 127.0 - 23.75, 5.2, z_u12 + 22.0 - 12.25, 47.5, 13.5, 24.5, mats["pdu_blk"], parent, bevel_mm=0.8)
    # Iconic Noctua warm-bronze knurled rotary PWM dial + metallic pointer line + green status LED!
    mk_cyl_axis("U12_NAFC1_Dial", 121.0, -3.5, z_u12 + 22.0, 8.6, 11.0, "Y", mats["noctua_brn"], parent, verts=32)
    mk_cyl_axis("U12_NAFC1_Cap",  121.0, -9.2, z_u12 + 22.0, 7.6, 1.2,  "Y", mats["bolt_blk"], parent, verts=32)
    mk_box("U12_NAFC1_LED", 137.5, 1.0, z_u12 + 26.0, 2.4, 2.2, 2.4, mats["led_green"], parent)


def add_rackmate_t2_frame(mats, parent, include_acrylic_left=True, include_acrylic_right=True):
    """Museum-grade DeskPi RackMate T2 12U 10-inch rack chassis (brushed anodized aluminum + black EIA rails + clear acrylic + top handles + rubber feet)."""
    # 4 brushed aluminum corner posts (outside 0..254 mm EIA faceplates!)
    for px, py in [(-14.0, -2.0), (254.0, -2.0), (-14.0, 238.0), (254.0, 238.0)]:
        mk_box(f"T2_Post_{int(px)}_{int(py)}", px, py, -14.0, 14.0, 14.0, 564.0, mats["alu_t2"], parent, bevel_mm=1.2)
    # Top & bottom brushed aluminum horizontal perimeter rails
    for pz in (-14.0, 536.0):
        mk_box(f"T2_XF_{int(pz)}", -14.0, -2.0,  pz, 282.0, 14.0, 14.0, mats["alu_t2"], parent, bevel_mm=1.0)
        mk_box(f"T2_XR_{int(pz)}", -14.0, 238.0, pz, 282.0, 14.0, 14.0, mats["alu_t2"], parent, bevel_mm=1.0)
        mk_box(f"T2_YL_{int(pz)}", -14.0, -2.0,  pz, 14.0, 254.0, 14.0, mats["alu_t2"], parent, bevel_mm=1.0)
        mk_box(f"T2_YR_{int(pz)}", 254.0, -2.0,  pz, 14.0, 254.0, 14.0, mats["alu_t2"], parent, bevel_mm=1.0)
    # Front & Rear matte-black anodized EIA 10" vertical mounting rails (strictly outside 212 mm inner opening!)
    for rx in (0.0, 233.5):
        mk_box(f"T2_RailF_{int(rx)}", rx, 6.2,   -10.0, 20.5, 3.2, 550.0, mats["alu_rail"], parent, bevel_mm=0.3)
        mk_box(f"T2_RailR_{int(rx)}", rx, 240.2, -10.0, 20.5, 3.2, 550.0, mats["alu_rail"], parent, bevel_mm=0.3)
    # Top tubular brushed aluminum carry handles
    for hx in (-7.0, 261.0):
        mk_cyl_axis(f"T2_HF_{int(hx)}", hx, 52.0,  564.0, 5.2, 30.0, "Z", mats["alu_t2"], parent, verts=20)
        mk_cyl_axis(f"T2_HR_{int(hx)}", hx, 198.0, 564.0, 5.2, 30.0, "Z", mats["alu_t2"], parent, verts=20)
        mk_cyl_axis(f"T2_HB_{int(hx)}", hx, 125.0, 579.0, 5.6, 156.0, "Y", mats["alu_t2"], parent, verts=20)
    # 4 rubber feet (Z = -20..-14 -> tower root placed at Z = +20.0 mm sits dead-flush on Z=0 walnut desk!)
    for fx in (6.0, 248.0):
        for fy in (20.0, 230.0):
            mk_cyl_axis(f"T2_Foot_{int(fx)}_{int(fy)}", fx, fy, -17.0, 11.0, 6.0, "Z", mats["rubber"], parent, verts=24)
    # Crystal-clear anti-reflective acrylic side panels + corner knurled black thumbscrews
    for flag, sx_p, sx_th, tag in [
        (include_acrylic_left,  -17.0, -18.5, "L"),
        (include_acrylic_right, 268.0, 272.5, "R"),
    ]:
        if flag:
            mk_box(f"T2_Acrylic_{tag}", sx_p, 12.0, -6.0, 3.0, 226.0, 546.0, mats["acrylic"], parent, bevel_mm=0.5)
            for ty in (26.0, 224.0):
                for tz in (12.0, 524.0):
                    mk_cyl_axis(f"T2_Thumb_{tag}_{int(ty)}_{int(tz)}", sx_th, ty, tz, 4.8, 5.0, "X", mats["bolt_blk"], parent, verts=20)


def add_bay_front_fasteners(tag, z_bay, mats, parent, is_1u=False):
    """Places real black-oxide M6 rack-ear bolts + 6x M4 clamp bolts + 8x M4 fan bolts on every front plate!"""
    if is_1u:
        for rx in RACK_HOLE_XS:
            for rz in U1_HOLE_ZS:
                add_m6_rack_bolt(f"{tag}_M6_{int(rx)}_{int(rz)}", rx, 0.0, z_bay + rz, mats, parent, "+Y")
        return
    for rx in RACK_HOLE_XS:
        for rz in U2_HOLE_ZS:
            add_m6_rack_bolt(f"{tag}_M6_{int(rx)}_{int(rz)}", rx, 0.0, z_bay + rz, mats, parent, "+Y")
    for ci, (cx, cz) in enumerate(CLAMP_PTS_6):
        add_m4_bolt_y(f"{tag}_C{ci}", cx, 0.0, z_bay + cz, 0.0, mats, parent, "+Y")
    mo = 0.5 * FAN_PITCH
    for fi, fx in enumerate(FAN_XS):
        for di, (dx, dz) in enumerate([(-mo, -mo), (mo, -mo), (-mo, mo), (mo, mo)]):
            add_m4_bolt_y(f"{tag}_F{fi}_{di}", fx + dx, 0.0, z_bay + FAN_Z + dz, 0.0, mats, parent, "+Y")


def add_smooth_cable(name, pts_mm, radius_mm, mat, parent, boot_mat=None, pull_tab_mat=None):
    col = bpy.context.scene.collection
    cd = bpy.data.curves.new(name=name, type="CURVE")
    cd.dimensions = "3D"
    cd.resolution_u = 28
    cd.bevel_depth = radius_mm * MM
    cd.bevel_resolution = 8
    sp = cd.splines.new("NURBS")
    sp.points.add(len(pts_mm) - 1)
    for i, (x, y, z) in enumerate(pts_mm):
        sp.points[i].co = (x * MM, y * MM, z * MM, 1.0)
    sp.order_u = min(4, len(pts_mm))
    sp.use_endpoint_u = True
    ob = bpy.data.objects.new(name, cd)
    ob.data.materials.append(mat)
    col.objects.link(ob)
    ob.parent = parent

    if boot_mat is not None and len(pts_mm) >= 2:
        for tag, ip, inx in [("S", 0, 1), ("E", -1, -2)]:
            p0 = Vector(pts_mm[ip]) * MM
            p1 = Vector(pts_mm[inx]) * MM
            dv = p1 - p0
            if dv.length > 1e-4:
                bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=radius_mm * MM * 1.48, depth=0.015, location=p0 + dv.normalized() * 0.0055)
                bt = bpy.context.active_object
                bt.name = f"{name}_B{tag}"
                bt.rotation_euler = dv.to_track_quat("Z", "Y").to_euler()
                bt.data.materials.append(boot_mat)
                bt.parent = parent
                if pull_tab_mat is not None:
                    bpy.ops.mesh.primitive_cube_add(size=1.0, location=p0 + dv.normalized() * 0.015 + Vector((0, 0, 0.004)))
                    tb = bpy.context.active_object
                    tb.name = f"{name}_T{tag}"
                    tb.scale = (0.0042, 0.012, 0.0014)
                    tb.data.materials.append(pull_tab_mat)
                    tb.parent = parent
    return ob


def get_tower_rear_cable_specs():
    """
    Single-source-of-truth 12U Tower rear cable specs — mathematically verified 19/19 PASS (0 wall penetrations!)
    by `cable_occlusion_validator.py` against all assembled Tower STLs + hardware AABBs!
    """
    cables = []
    # 1. Power cords -> vertical 0U Rack PDU at X=238..264, Y=245..269
    cables.append({
        "name": "Pwr_MSA2", "radius": 2.2, "kind": "pwr", "boot": "blk", "tab": False,
        "pts": [
            (204.0, 240.0, Z_A2 + 35.0), (218.0, 256.0, Z_A2 + 35.0),
            (238.0, 268.0, 42.0), (250.0, 271.0, 42.0),
        ],
    })
    for gi, zb in enumerate(Z_GBS):
        zp = zb + 34.0
        oz = (178.0, 256.0, 344.0, 428.0)[gi]
        cables.append({
            "name": f"Pwr_GB{gi+1}", "radius": 1.9, "kind": "pwr", "boot": "blk", "tab": False,
            "pts": [
                (178.0, 200.5, zp), (190.0, 214.0, zp),
                (214.0, 244.0, oz), (242.0, 268.0, oz), (250.0, 271.0, oz),
            ],
        })

    # 2. Cobalt-Blue Cat6a Management Spine -> centered inside Left C-gate (X=183..193, Y=211.5) -> U3 TL-SG108 (Y=136.5)!
    z_sw = Z_U3 + 21.7
    cables.append({
        "name": "Cat6_MSA2", "radius": 1.65, "kind": "cat6", "boot": "blk", "tab": False,
        "pts": [
            (138.0, 240.0, Z_A2 + 35.0), (168.0, 256.0, Z_A2 + 52.0),
            (184.0, 248.0, Z_U3 + 12.0), (166.0, 185.0, z_sw), (128.0, 138.5, z_sw),
        ],
    })
    for gi, zb in enumerate(Z_GBS):
        zp = zb + 34.0
        px = 64.0 + gi * 16.0
        x_lane = 183.5 + gi * 2.5
        pts = [
            (119.0, 200.5, zp), (160.0, 211.5, zp),
            (x_lane, 211.5, zb + 26.0), (x_lane, 211.5, zb + 14.0),
        ]
        for low_i in range(gi - 1, -1, -1):
            pts.append((x_lane, 211.5, Z_GBS[low_i] + 44.0))
            pts.append((x_lane, 211.5, Z_GBS[low_i] + 16.0))
        pts.extend([
            (x_lane, 208.0, Z_U3 + 30.0), (x_lane - 16.0, 180.0, z_sw),
            (px, 154.0, z_sw), (px, 138.5, z_sw),
        ])
        cables.append({"name": f"Cat6_GB{gi+1}", "radius": 1.55, "kind": "cat6", "boot": "blk", "tab": False, "pts": pts})

    # 3. Closed 4-Node 200GbE ConnectX-7 QSFP28 Twinax DAC Ring (Copper Boots + Cyan Pull-Tabs!)
    for i in range(3):
        z_lo = Z_GBS[i] + 34.0
        z_hi = Z_GBS[i + 1] + 34.0
        cables.append({
            "name": f"QSFP_Ring_{i}to{i+1}", "radius": 2.85, "kind": "ring", "boot": "cop", "tab": True,
            "pts": [
                (95.0, 200.5, z_lo), (95.0, 224.0, z_lo + 6.0),
                (86.0, 238.0 + (i % 2) * 5.0, 0.5 * (z_lo + z_hi)),
                (72.0, 228.0, z_hi), (72.0, 200.5, z_hi),
            ],
        })
    cables.append({
        "name": "QSFP_Ring_Closer", "radius": 2.85, "kind": "ring", "boot": "cop", "tab": True,
        "pts": [
            (95.0, 200.5, Z_GBS[3] + 34.0), (74.0, 211.5, Z_GBS[3] + 34.0),
            (66.0, 211.5, Z_GBS[3] + 24.0), (66.0, 211.5, Z_GBS[2] + 34.0),
            (66.0, 211.5, Z_GBS[1] + 34.0), (66.0, 211.5, Z_GBS[0] + 34.0),
            (72.0, 200.5, Z_GBS[0] + 34.0),
        ],
    })

    # 4. Braided Black PWM Fan Harness -> exits right PWM gothic arch (Y=26, Z=zb+11.5) -> outer right rail gap (X=235.5) ->
    #    sweeps cleanly behind shrouds (Y=230) -> climbs vertical rear lane (X=205..217) -> enters open U12 NA-FC1 cavity!
    for bi, zb in enumerate((Z_A2,) + Z_GBS):
        x_up = 205.0 + bi * 3.0
        z_out = zb + 24.0
        if bi == 0:
            pts = [
                (206.0, 26.0, zb + 11.5), (228.0, 26.0, zb + 11.5),
                (235.5, 42.0, z_out), (235.5, 130.0, z_out), (235.5, 228.0, z_out),
                (235.5, 232.0, Z_U3 + 22.0), (x_up, 230.0, Z_U3 + 34.0),
                (x_up, 230.0, 496.0), (x_up, 228.0, Z_U12 + 22.0),
                (182.0, 120.0, Z_U12 + 22.0), (148.0, 32.0, Z_U12 + 22.0),
            ]
        else:
            pts = [
                (206.0, 26.0, zb + 11.5), (228.0, 26.0, zb + 11.5),
                (235.5, 42.0, z_out), (235.5, 130.0, z_out), (235.5, 220.0, z_out),
                (x_up, 230.0, z_out + 10.0), (x_up, 230.0, 496.0), (x_up, 228.0, Z_U12 + 22.0),
                (182.0, 120.0, Z_U12 + 22.0), (148.0, 32.0, Z_U12 + 22.0),
            ]
        cables.append({"name": f"PWM_Lead_{bi}", "radius": 1.25, "kind": "pwm", "boot": None, "tab": False, "pts": pts})
    return cables


def validate_tower_cables(stls, step_mm=2.0, verbose=True):
    """Hard-gate 3D cable-vs-STL signed-distance + raycast occlusion audit before rendering any cabled Tower shot!"""
    import cable_occlusion_validator as COV

    def _shift(m, dz):
        mc = m.copy()
        mc.vertices = mc.vertices + np.array([0.0, 0.0, dz])
        return mc

    meshes = {
        "U1_MSA2_Body": _shift(stls["msa2_body"], Z_A2),
        "U1_MSA2_Lock": _shift(stls["msa2_lock"], Z_A2),
        "U1_BrkL":      _shift(stls["brk_l"], Z_A2),
        "U1_BrkR":      _shift(stls["brk_r"], Z_A2),
        "U3_Router":    _shift(stls["router"], Z_U3),
    }
    for gi, zb in enumerate(Z_GBS):
        meshes[f"GB{gi}_Body"] = _shift(stls["gb10_body"], zb)
        meshes[f"GB{gi}_Lock"] = _shift(stls["gb10_lock"], zb)
        meshes[f"GB{gi}_BrkL"] = _shift(stls["brk_l"], zb)
        meshes[f"GB{gi}_BrkR"] = _shift(stls["brk_r"], zb)

    hw = {
        "HW_MSA2":    ((32.5, 42.5, Z_A2 + 19.5), (221.5, 238.5, Z_A2 + 69.0)),
        "HW_SG108":   ((48.0, 35.5, Z_U3 + 9.2),  (206.0, 136.5, Z_U3 + 34.2)),
        "T2_Post_RR": ((254.0, 238.0, -14.0), (268.0, 252.0, 550.0)),
        "T2_Post_RL": ((-14.0, 238.0, -14.0), (0.0,   252.0, 550.0)),
        "T2_RailR_R": ((233.5, 240.2, -10.0), (254.0, 243.4, 540.0)),
        "T2_RailR_L": ((0.0,   240.2, -10.0), (20.5,  243.4, 540.0)),
    }
    for gi, zb in enumerate(Z_GBS):
        hw[f"HW_GB{gi+1}"] = ((52.0, 50.5, zb + 15.5), (202.0, 198.5, zb + 66.0))

    cables = get_tower_rear_cable_specs()
    return COV.validate_cables(cables, meshes, hw, step_mm=step_mm, raise_on_fail=True, verbose=verbose)


def add_full_12u_rear_cabling_and_pdu(stls, mats, pm, parent, validate=True, ac_exit_mode="toward_window_rear"):
    """
    Complete collision-free 12U rear cabling (19/19 cables validated with ZERO plastic/hardware penetrations!).
    """
    if validate:
        try:
            validate_tower_cables(stls, step_mm=2.0, verbose=True)
        except ModuleNotFoundError as e:
            if "rtree" in str(e):
                print("[INFO] Skipping in-container rtree cable audit (run host `--validate-cables` preflight).", flush=True)
            else:
                raise

    # 1. Vertical 0U Rack PDU strip mounted cleanly along rear +X side (LEFT side when facing rear!)
    mk_box("PDU_Body", 238.0, 245.0, 12.0, 26.0, 24.0, 476.0, mats["pdu_blk"], parent, bevel_mm=1.2)
    mk_box("PDU_Switch", 246.0, 268.2, 456.0, 10.0, 2.5, 16.0, mats["led_red"], parent)
    for oi, oz in enumerate((42.0, 112.0, 178.0, 256.0, 344.0, 428.0)):
        mk_box(f"PDU_Out_{oi}", 243.0, 268.0, oz - 10.0, 16.0, 2.0, 20.0, pm["io_bezel"], parent)
        mk_box(f"PDU_SlotL_{oi}", 247.0, 269.2, oz - 4.0, 2.2, 1.5, 8.0, pm["port_hole"], parent)
        mk_box(f"PDU_SlotR_{oi}", 253.0, 269.2, oz - 4.0, 2.2, 1.5, 8.0, pm["port_hole"], parent)
    if ac_exit_mode == "toward_window_rear":
        # T03 (rotated 208 deg): sweep smoothly along outer left side (-Y_local = toward window!), 100% clear of Coke can!
        ac_pts = [
            (251.0, 256.0, 14.0), (262.0, 254.0, -8.0),
            (276.0, 224.0, -15.5), (278.0, 120.0, -15.5), (278.0, -120.0, -15.5), (278.0, -340.0, -15.5),
        ]
    else:
        # T01 (rotated +26 deg): sweep straight rearward (+Y_local = toward window!) cleanly behind the rack!
        ac_pts = [
            (251.0, 256.0, 14.0), (251.0, 266.0, -8.0),
            (251.0, 295.0, -15.5), (251.0, 420.0, -15.5), (251.0, 580.0, -15.5),
        ]
    add_smooth_cable("PDU_MainAC", ac_pts, 4.2, pm["cbl_pwr"], parent, boot_mat=pm["boot_blk"])

    mat_map = {"pwr": pm["cbl_pwr"], "cat6": pm["cbl_25g"], "ring": pm["cbl_ring"], "pwm": pm["cbl_pwr"]}
    boot_map = {"blk": pm["boot_blk"], "cop": pm["boot_cop"], None: None}
    for c in get_tower_rear_cable_specs():
        add_smooth_cable(
            c["name"], c["pts"], c["radius"], mat_map[c["kind"]], parent,
            boot_mat=boot_map[c["boot"]],
            pull_tab_mat=(pm["pull_tab"] if c["tab"] else None),
        )


def build_complete_12u_tower(stls, mats, pm, x_desk_mm, y_desk_mm, rot_z_deg=26.0,
                             include_acrylic_left=True, include_acrylic_right=True,
                             include_rear_brackets=True, include_cables=False,
                             cutaway_x_mm=None, ac_exit_mode="toward_window_front"):
    """Builds the complete populated 12U RackMate T2 Tower seated flush on the Z=0 walnut desk!"""
    root = bpy.data.objects.new("Tower12U_Root", None)
    bpy.context.scene.collection.objects.link(root)
    root.location = (x_desk_mm * MM, y_desk_mm * MM, 0.0)
    root.rotation_euler = (0.0, 0.0, math.radians(rot_z_deg))

    # Inner offset aligns RackMate T2 geometric center to (0, 0) and rubber feet dead-flush at Z = 0.0 mm!
    tloc = bpy.data.objects.new("Tower12U_Local", None)
    bpy.context.scene.collection.objects.link(tloc)
    tloc.location = (-127.0 * MM, -125.0 * MM, +20.0 * MM)
    tloc.parent = root

    add_rackmate_t2_frame(mats, tloc, include_acrylic_left=include_acrylic_left, include_acrylic_right=include_acrylic_right)

    def add_stl_part(name, key, mat, dz=0.0, dx=0.0, dy=0.0, cut=False):
        ob = add_stl_inst(name, key, stls[key], mat, (dx, dy, dz), parent=tloc, unique=(cut and cutaway_x_mm is not None))
        if cut and cutaway_x_mm is not None:
            CPL.slice_mesh_cutaway(ob, x_cut_local_mm=cutaway_x_mm, keep_x_lt=False)
        return ob

    # U1-U2: MS-A2
    add_stl_part("U1_MSA2_Body",  "msa2_body", mats["body"],    dz=Z_A2, cut=True)
    add_stl_part("U1_MSA2_Plate", "front_lp",  mats["plate"],   dz=Z_A2, cut=True)
    add_stl_part("U1_MSA2_Lock",  "msa2_lock", mats["lockbar"], dz=Z_A2, cut=True)
    add_detailed_msa2_with_pcie_nic("HW_MSA2", Z_A2, mats, pm, tloc, add_ports=True)
    for fi, fx in enumerate(FAN_XS):
        if cutaway_x_mm is None or fx > cutaway_x_mm - 10.0:
            add_arctic_p8_fan(f"Fan_A2_{fi}", fx, 6.2, Z_A2 + FAN_Z, mats, tloc, include_frame=True)
    if cutaway_x_mm is None:
        add_bay_front_fasteners("BF_A2", Z_A2, mats, tloc)

    # U3: TL-SG108 1U Switch
    add_stl_part("U3_Router_Mount", "router", mats["plate"], dz=Z_U3, cut=True)
    add_u3_switch_hardware(Z_U3, mats, pm, tloc)
    if cutaway_x_mm is None:
        add_bay_front_fasteners("BF_U3", Z_U3, mats, tloc, is_1u=True)

    # U4-U11: 4x NVIDIA DGX Spark (GB10)
    for gi, zb in enumerate(Z_GBS):
        add_stl_part(f"GB{gi}_Body",  "gb10_body", mats["body"],    dz=zb, cut=True)
        add_stl_part(f"GB{gi}_Plate", "front_lp",  mats["plate"],   dz=zb, cut=True)
        add_stl_part(f"GB{gi}_Lock",  "gb10_lock", mats["lockbar"], dz=zb, cut=True)
        add_detailed_gb10(f"HW_GB{gi+1}", zb, mats, pm, tloc, add_ports=True)
        for fi, fx in enumerate(FAN_XS):
            if cutaway_x_mm is None or fx > cutaway_x_mm - 10.0:
                add_arctic_p8_fan(f"Fan_GB{gi}_{fi}", fx, 6.2, zb + FAN_Z, mats, tloc, include_frame=True)
        if cutaway_x_mm is None:
            add_bay_front_fasteners(f"BF_GB{gi}", zb, mats, tloc)

    # U12: Noctua NA-FC1 1U Fan Controller
    add_stl_part("U12_NAFC1_Panel", "nafc1_panel", mats["plate"], dz=Z_U12, cut=False)
    add_stl_part("U12_NAFC1_Clip",  "nafc1_clip",  mats["orange_y"], dz=Z_U12, cut=False)
    add_u12_nafc1_hardware(Z_U12, mats, tloc)
    add_bay_front_fasteners("BF_U12", Z_U12, mats, tloc, is_1u=True)

    # Optional Shared Signal-Orange Rear Rail Brackets on every 2U bay (bolted to rear T2 rails Y=240 & side M4 bosses Z=78.5!)
    if include_rear_brackets:
        for bi, zb in enumerate((Z_A2,) + Z_GBS):
            if cutaway_x_mm is None:
                add_stl_part(f"BrkL_{bi}", "brk_l", mats["orange_x"], dz=zb)
                for by in REAR_BRACKET_YS:
                    add_m4_bolt_x(f"BrkLB_{bi}_{int(by)}", 22.8, by, zb + REAR_BRACKET_Z, 0.0, mats, tloc, "+X")
                for rz in (50.35, 82.10):
                    add_m6_rack_bolt(f"BrkLM6_{bi}_{int(rz)}", RACK_HOLE_XS[0], 240.0, zb + rz, mats, tloc, "-Y")
            add_stl_part(f"BrkR_{bi}", "brk_r", mats["orange_x"], dz=zb)
            for by in REAR_BRACKET_YS:
                add_m4_bolt_x(f"BrkRB_{bi}_{int(by)}", 231.2, by, zb + REAR_BRACKET_Z, 0.0, mats, tloc, "-X")
            for rz in (50.35, 82.10):
                add_m6_rack_bolt(f"BrkRM6_{bi}_{int(rz)}", RACK_HOLE_XS[1], 240.0, zb + rz, mats, tloc, "-Y")
            # Rear LockBar M4 bolts
            if bi == 0:
                for bx in (34.0, 220.0):
                    add_m4_bolt_y(f"RLB_A2_{int(bx)}", bx, 228.0, zb + 13.5, 0.0, mats, tloc, "-Y")
            else:
                for bx in (39.0, 215.0):
                    add_m4_bolt_y(f"RLB_GB{bi}_{int(bx)}", bx, 206.5, zb + 18.5, 0.0, mats, tloc, "-Y")

    if include_cables:
        add_full_12u_rear_cabling_and_pdu(stls, mats, pm, tloc, validate=True, ac_exit_mode=ac_exit_mode)

    return root, tloc


# =============================================================================
# STUDIO SETUP & 8-PLATE DISPATCHER
# =============================================================================

def init_tower_studio(samples, res, studio_mode="front_winner", is_rear=False, exposure=-0.38, backend="AUTO"):
    _MESH_CACHE.clear()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    HR.configure_razor_sharp_cycles(sc, samples=samples, res=res)
    if backend in ("CUDA", "OPTIX"):
        prefs = bpy.context.preferences.addons["cycles"].preferences
        try:
            prefs.compute_device_type = backend
            prefs.get_devices()
            gdevs = [d for d in prefs.devices if d.type == backend]
            if gdevs:
                for d in prefs.devices:
                    d.use = (d.type == backend)
                sc.cycles.device = "GPU"
        except Exception:
            pass
    HR.apply_cinema_grade(sc, exposure=exposure)
    HR.build_penthouse_studio(studio_mode)
    HR.setup_hdri_and_crosslight(sc, is_rear=is_rear)

    # Raise ceiling slightly & scale skyline nicely so tall 582 mm 12U Tower shots have rich golden-hour skyline behind them!
    if "SunsetSkylineBackdrop" in bpy.data.objects:
        bpy.data.objects["SunsetSkylineBackdrop"].location.z = 0.56

    cam_d = bpy.data.cameras.new("TowerSLRCam")
    cam_d.clip_end = 100.0
    cam_d.dof.use_dof = False  # Focus-stacked f/inf razor-sharp product photography!
    cam_o = bpy.data.objects.new("TowerSLRCam", cam_d)
    sc.collection.objects.link(cam_o)
    sc.camera = cam_o
    pm = HPC.make_port_and_cable_mats()
    return sc, cam_o, cam_d, pm


def shoot(sc, cam_o, cam_d, out_dir, fname, loc_m, tgt_m, lens_mm=45.0):
    os.makedirs(out_dir, exist_ok=True)
    cam_d.lens = lens_mm
    cam_o.location = Vector(loc_m)
    tgt = Vector(tgt_m)
    cam_o.rotation_euler = (tgt - cam_o.location).to_track_quat("-Z", "Y").to_euler()
    out_p = os.path.join(out_dir, fname)
    if out_p.lower().endswith((".jpg", ".jpeg")):
        sc.render.image_settings.file_format = "JPEG"
        sc.render.image_settings.quality = 93
    else:
        sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = out_p
    bpy.ops.render.render(write_still=True)
    print(f"[TOWER SLR DONE] {out_p}", flush=True)


def load_all_tower_stls():
    nafc1_panel, nafc1_clip = load_nafc1_panel_and_clip()
    return {
        "front_lp":    load_tower_stl("SHARED_Front_Fan_LockPlate_LinearSlots.stl"),
        "gb10_body":   load_tower_stl("GB10_Airflow_Case_Body.stl"),
        "msa2_body":   load_tower_stl("MSA2_Airflow_Case_Body.stl"),
        "gb10_lock":   load_tower_stl("GB10_Airflow_Case_Rear_LockBar.stl"),
        "msa2_lock":   load_tower_stl("MSA2_Airflow_Case_Rear_LockBar.stl"),
        "brk_l":       load_tower_stl("OPTIONAL_SHARED_Rear_Rail_Bracket_Left.stl"),
        "brk_r":       load_tower_stl("OPTIONAL_SHARED_Rear_Rail_Bracket_Right.stl"),
        "bf_base":     load_tower_stl("OPTIONAL_Front_Plate_BehindFan_Base.stl"),
        "bf_collar":   load_tower_stl("OPTIONAL_Front_Plate_BehindFan_Collar.stl"),
        "bf_cage":     load_tower_stl("OPTIONAL_BehindFan_40PPI_Foam_Cage.stl"),
        "fc_bezel":    load_tower_stl("OPTIONAL_Front_Plate_FrontCassette_Filter.stl"),
        "router":      load_tower_stl("ROUTER_TL-SG108_1U_RackMount.stl"),
        "nafc1_panel": nafc1_panel,
        "nafc1_clip":  nafc1_clip,
    }


def render_plate(plate_key: str, samples: int, res: tuple, out_dir: str, backend: str = "AUTO"):
    stls = load_all_tower_stls()
    fname = PLATE_FILES[plate_key]
    # Full 12U assemblies (~800+ objects) use CUDA GPU for 100% crash-free BVH builds on Blackwell GB10;
    # single/dual-shroud plates use OPTIX hardware RT cores!
    eff_backend = ("CUDA" if plate_key in ("T01", "T02", "T03", "T07", "T09") else "OPTIX") if backend == "AUTO" else backend

    if plate_key == "T01":
        # T01: Full 12U RackMate T2 Tower Hero Front 3/4 beside Coke can, Monstera & Omarchy workstation!
        sc, cam_o, cam_d, pm = init_tower_studio(samples, res, studio_mode="front_winner", is_rear=False, exposure=-0.36, backend=eff_backend)
        mats = make_tower_mats(layer_strength=0.10)
        build_complete_12u_tower(stls, mats, pm, x_desk_mm=+205.0, y_desk_mm=+55.0, rot_z_deg=26.0,
                                 include_acrylic_left=True, include_acrylic_right=True,
                                 include_rear_brackets=True, include_cables=True)
        # Shift desk props slightly so the 12U Tower owns center-right cleanly without overlapping Coke can or monitor!
        if "SodaCan_HeroCan" in bpy.data.objects:
            bpy.data.objects["SodaCan_HeroCan"].location = (+0.48, -0.10, 0.0)
        if "Monstera_BgHero" in bpy.data.objects:
            bpy.data.objects["Monstera_BgHero"].location = (+0.80, +0.32, -0.052)
        if "DeskLamp_HeroLamp" in bpy.data.objects:
            bpy.data.objects["DeskLamp_HeroLamp"].location = (+0.98, -0.04, 0.0)
        if "EspressoMug" in bpy.data.objects:
            bpy.data.objects["EspressoMug"].location = (-0.09, -0.25, 0.0)
        shoot(sc, cam_o, cam_d, out_dir, fname, (-0.28, -1.84, 0.43), (+0.16, +0.05, 0.305), lens_mm=40.0)

    elif plate_key == "T02":
        # T02: Crisp Front 3/4 Architectural Elevation showing linear louvers, U12 NA-FC1 dial, U3 V-grooves & black M4/M6 bolts!
        sc, cam_o, cam_d, pm = init_tower_studio(samples, res, studio_mode="rear_winner", is_rear=False, exposure=-0.36, backend=eff_backend)
        mats = make_tower_mats(layer_strength=0.12)
        build_complete_12u_tower(stls, mats, pm, x_desk_mm=+40.0, y_desk_mm=+35.0, rot_z_deg=15.0,
                                 include_acrylic_left=True, include_acrylic_right=True,
                                 include_rear_brackets=True, include_cables=False)
        if "SodaCan_RearCan" in bpy.data.objects:
            bpy.data.objects["SodaCan_RearCan"].location = (-0.26, -0.10, 0.0)
        if "Monstera_BgRear" in bpy.data.objects:
            bpy.data.objects["Monstera_BgRear"].location = (+0.68, +0.32, -0.052)
        shoot(sc, cam_o, cam_d, out_dir, fname, (-0.28, -1.72, 0.36), (+0.04, +0.03, 0.305), lens_mm=48.0)

    elif plate_key == "T03":
        # T03: Full Cabled 12U Rear View (4x GB10 200GbE QSFP28 ring, Cat6a into U3, MS-A2 SFP28/NIC+DC-IN, Rear Brackets, PDU!)
        sc, cam_o, cam_d, pm = init_tower_studio(samples, res, studio_mode="rear_winner", is_rear=True, exposure=-0.32, backend=eff_backend)
        mats = make_tower_mats(layer_strength=0.10)
        build_complete_12u_tower(stls, mats, pm, x_desk_mm=+45.0, y_desk_mm=+20.0, rot_z_deg=208.0,
                                 include_acrylic_left=True, include_acrylic_right=True,
                                 include_rear_brackets=True, include_cables=True, ac_exit_mode="toward_window_rear")
        if "SodaCan_RearCan" in bpy.data.objects:
            bpy.data.objects["SodaCan_RearCan"].location = (-0.30, -0.08, 0.0)
        if "Monstera_BgRear" in bpy.data.objects:
            bpy.data.objects["Monstera_BgRear"].location = (+0.70, +0.32, -0.052)
        # Subtle warm rear-cavity lift so every QSFP28 copper boot, RJ45 LED & MS-A2 NIC bracket gleams!
        ld = bpy.data.lights.new("RearIOCatchLight", type="AREA")
        ld.shape = "RECTANGLE"; ld.size = 0.90; ld.size_y = 0.90; ld.energy = 42.0; ld.color = (0.92, 0.95, 1.0)
        lo = bpy.data.objects.new("RearIOCatchLight", ld); sc.collection.objects.link(lo)
        lo.location = Vector((-0.45, -1.25, 0.55))
        lo.rotation_euler = (Vector((+0.04, +0.02, 0.28)) - lo.location).to_track_quat("-Z", "Y").to_euler()
        shoot(sc, cam_o, cam_d, out_dir, fname, (-0.34, -1.72, 0.38), (+0.04, +0.02, 0.30), lens_mm=44.0)

    elif plate_key == "T04":
        # T04: Hero Close-Up — MS-A2 with installed low-profile PCIe x16 dual-SFP28 NIC sliding halfway out of 52 mm bay!
        sc, cam_o, cam_d, pm = init_tower_studio(samples, res, studio_mode="rear_winner", is_rear=True, exposure=-0.34, backend=eff_backend)
        mats = make_tower_mats(layer_strength=0.14)
        root = bpy.data.objects.new("T04_Root", None); sc.collection.objects.link(root)
        root.location = (-35.0 * MM, +15.0 * MM, 0.0)
        root.rotation_euler = (0.0, 0.0, math.radians(214.0))
        tloc = bpy.data.objects.new("T04_Loc", None); sc.collection.objects.link(tloc)
        tloc.location = (-127.0 * MM, -135.0 * MM, 0.0); tloc.parent = root

        HR.add_mesh("T04_MSA2Body",  stls["msa2_body"], mats["body"],     (0, 0, 0)).parent = tloc
        HR.add_mesh("T04_FrontLP",   stls["front_lp"],  mats["plate"],    (0, 0, 0)).parent = tloc
        HR.add_mesh("T04_BrkL",      stls["brk_l"],     mats["orange_x"], (0, 0, 0)).parent = tloc
        HR.add_mesh("T04_BrkR",      stls["brk_r"],     mats["orange_x"], (0, 0, 0)).parent = tloc
        for fi, fx in enumerate(FAN_XS):
            add_arctic_p8_fan(f"T04_P8_{fi}", fx, 6.2, FAN_Z, mats, tloc, include_frame=True)
        # MS-A2 + Low-Profile PCIe x16 Dual-SFP28 NIC sliding halfway out (+112 mm rearward!)
        add_detailed_msa2_with_pcie_nic("T04_MSA2_Slide", 0.0, mats, pm, tloc, dy_slide=+112.0, add_ports=True)
        # Real black-oxide M4 bolts & silver steel ISO 4032 M4 hex nuts seated in MS-A2 upper-rear M4 slots (Z=78.5)!
        for by, x_nl, x_nr in [(REAR_BRACKET_YS[0], 36.2, 217.8), (REAR_BRACKET_YS[1], 31.8, 222.2)]:
            add_m4_bolt_x(f"T04_BL_{int(by)}", 22.8, by, REAR_BRACKET_Z, 16.0, mats, tloc, "+X")
            add_m4_bolt_x(f"T04_BR_{int(by)}", 231.2, by, REAR_BRACKET_Z, 16.0, mats, tloc, "-X")
            add_m4_hex_nut(f"T04_NL_{int(by)}", x_nl, by, REAR_BRACKET_Z, "X", mats, tloc)
            add_m4_hex_nut(f"T04_NR_{int(by)}", x_nr, by, REAR_BRACKET_Z, "X", mats, tloc)

        # Unbolted MS-A2 Rear LockBar resting cleanly on the walnut desk beside the shroud + 2 M4 bolts & 2 steel M4 hex nuts!
        lb_root = bpy.data.objects.new("T04_LockBar_Aside", None); sc.collection.objects.link(lb_root)
        lb_root.location = (+212.0 * MM, -182.0 * MM, 0.0)
        lb_root.rotation_euler = (0.0, 0.0, math.radians(150.0))
        lb_loc = bpy.data.objects.new("T04_LB_Loc", None); sc.collection.objects.link(lb_loc)
        lb_loc.location = (-127.0 * MM, -240.0 * MM, -8.0 * MM); lb_loc.parent = lb_root
        HR.add_mesh("T04_MSA2Lock", stls["msa2_lock"], mats["lockbar"], (0, 0, 0)).parent = lb_loc
        # Companion M4x16 bolts & steel ISO 4032 M4 hex nuts resting cleanly in front of the unbolted LockBar
        for k, bx in enumerate((+142.0, +166.0)):
            b = HR.add_cyl(f"T04_SpareBolt_{k}", 0, 0, 0, 2.0, 18.0, mats["bolt_blk"], verts=16)
            b.rotation_euler = (math.radians(90.0), 0.0, math.radians(-18.0)); b.location = (bx * MM, -220.0 * MM, 3.5 * MM)
            h = HR.add_cyl(f"T04_SpareHead_{k}", 0, 0, 0, 3.5, 3.6, mats["bolt_blk"], verts=20)
            h.rotation_euler = (math.radians(90.0), 0.0, math.radians(-18.0)); h.location = ((bx - 3.2) * MM, -230.0 * MM, 3.5 * MM)
            add_m4_hex_nut(f"T04_SpareNut_{k}", bx + 46.0, -222.0 + k * 14.0, 1.6, "Z", mats, None)

        if "SodaCan_RearCan" in bpy.data.objects:
            bpy.data.objects["SodaCan_RearCan"].location = (+0.32, +0.16, 0.0)
        shoot(sc, cam_o, cam_d, out_dir, fname, (+0.08, -0.84, 0.295), (+0.05, -0.05, 0.055), lens_mm=47.0)

    elif plate_key == "T05":
        # T05: Exploded 2U GB10 Shroud on the walnut desk — 100% M4 Everywhere + Hovering ISO 4032 Steel M4 Hex Nuts!
        sc, cam_o, cam_d, pm = init_tower_studio(samples, res, studio_mode="disassembled", is_rear=False, exposure=-0.36, backend=eff_backend)
        mats = make_tower_mats(layer_strength=0.14)
        root = bpy.data.objects.new("T05_Root", None); sc.collection.objects.link(root)
        root.location = (+15.0 * MM, +5.0 * MM, 0.0)
        root.rotation_euler = (0.0, 0.0, math.radians(52.0))
        tloc = bpy.data.objects.new("T05_Loc", None); sc.collection.objects.link(tloc)
        tloc.location = (-127.0 * MM, -108.0 * MM, 0.0); tloc.parent = root

        # Center: GB10 Airflow Case Body + Champagne-Gold GB10 sliding slightly out the rear (+54 mm)!
        HR.add_mesh("T05_GB10Body", stls["gb10_body"], mats["body"], (0, 0, 0)).parent = tloc
        add_detailed_gb10("T05_Spark", 0.0, mats, pm, tloc, dy_slide=+54.0, add_ports=True)

        # Exploded Forward (-Y): Dual ARCTIC P8 fans -> Front LinearSlots LockPlate -> 6x M4 clamp + 8x M4 fan bolts!
        for fi, fx in enumerate(FAN_XS):
            add_arctic_p8_fan(f"T05_P8_{fi}", fx, -62.0, FAN_Z, mats, tloc, include_frame=True)
        HR.add_mesh("T05_FrontLP", stls["front_lp"], mats["plate"], (0, -138.0, 0)).parent = tloc
        for ci, (cx, cz) in enumerate(CLAMP_PTS_6):
            add_m4_bolt_y(f"T05_CB_{ci}", cx, -172.0, cz, 16.0, mats, tloc, "+Y")
            # Steel ISO 4032 M4 hex nuts hovering cleanly just outside their 45-deg gable side-entry slots!
            nx = 16.0 if cx < 127.0 else 238.0
            add_m4_hex_nut(f"T05_CN_{ci}", nx, 12.2, cz, "Y", mats, tloc)
        mo = 0.5 * FAN_PITCH
        for fi, fx in enumerate(FAN_XS):
            for di, (dx, dz) in enumerate([(-mo, -mo), (mo, -mo), (-mo, mo), (mo, mo)]):
                add_m4_bolt_y(f"T05_FB_{fi}_{di}", fx + dx, -166.0, FAN_Z + dz, 32.0, mats, tloc, "+Y")

        # Exploded Rear (+Y): GB10 Rear LockBar + 2x M4x20 bolts + hovering steel M4 hex nuts!
        HR.add_mesh("T05_RearLock", stls["gb10_lock"], mats["lockbar"], (0, +135.0, 0)).parent = tloc
        for ri, bx in enumerate((39.0, 215.0)):
            add_m4_bolt_y(f"T05_RLB_{ri}", bx, 372.0, 18.5, 20.0, mats, tloc, "-Y")
            nx = 20.0 if bx < 127.0 else 234.0
            add_m4_hex_nut(f"T05_RLN_{ri}", nx, 190.0, 18.5, "Y", mats, tloc)

        # Exploded Sides (±X): Signal-Orange Rear Rail Brackets + side M4 bolts + drop-in steel M4 nuts hovering above slots!
        HR.add_mesh("T05_BrkL", stls["brk_l"], mats["orange_x"], (-58.0, 0, 0)).parent = tloc
        HR.add_mesh("T05_BrkR", stls["brk_r"], mats["orange_x"], (+58.0, 0, 0)).parent = tloc
        for bi, (by, x_nl, x_nr) in enumerate([(REAR_BRACKET_YS[0], 36.2, 217.8), (REAR_BRACKET_YS[1], 31.8, 222.2)]):
            add_m4_bolt_x(f"T05_SBL_{bi}", -50.0, by, REAR_BRACKET_Z, 16.0, mats, tloc, "+X")
            add_m4_bolt_x(f"T05_SBR_{bi}", 304.0, by, REAR_BRACKET_Z, 16.0, mats, tloc, "-X")
            add_m4_hex_nut(f"T05_SNL_{bi}", x_nl, by + 26.0, REAR_BRACKET_Z, "X", mats, tloc)
            add_m4_hex_nut(f"T05_SNR_{bi}", x_nr, by + 26.0, REAR_BRACKET_Z, "X", mats, tloc)

        if "SodaCan_DisCan" in bpy.data.objects:
            bpy.data.objects["SodaCan_DisCan"].location = (+0.45, +0.08, 0.0)
        shoot(sc, cam_o, cam_d, out_dir, fname, (-0.22, -1.06, 0.48), (+0.02, +0.03, 0.05), lens_mm=44.0)

    elif plate_key == "T06":
        # T06: Side-by-Side 40 PPI Washable Dust Filter Comparison on the oiled walnut desk!
        sc, cam_o, cam_d, pm = init_tower_studio(samples, res, studio_mode="lineup", is_rear=False, exposure=-0.36, backend=eff_backend)
        mats = make_tower_mats(layer_strength=0.14)

        # LEFT — Option A: Tool-Free Front Slide-Out Cassette (foam strip with Signal-Orange pull-tab slid halfway OUT!)
        r_left = bpy.data.objects.new("T06_OptA_Root", None); sc.collection.objects.link(r_left)
        r_left.location = (-240.0 * MM, +15.0 * MM, 0.0)
        r_left.rotation_euler = (0.0, 0.0, math.radians(22.0))
        l_loc = bpy.data.objects.new("T06_OptA_Loc", None); sc.collection.objects.link(l_loc)
        l_loc.location = (-127.0 * MM, -100.0 * MM, 0.0); l_loc.parent = r_left
        HR.add_mesh("T06_A_Body", stls["gb10_body"], mats["body"],  (0, 0, 0)).parent = l_loc
        HR.add_mesh("T06_A_LP",   stls["front_lp"],  mats["plate"], (0, 0, 0)).parent = l_loc
        HR.add_mesh("T06_A_Cass", stls["fc_bezel"],  mats["plate"], (0, 0, 0)).parent = l_loc
        for fi, fx in enumerate(FAN_XS):
            add_arctic_p8_fan(f"T06_A_P8_{fi}", fx, 6.2, FAN_Z, mats, l_loc, include_frame=True)
        # Black porous 40 PPI foam strip (172 x 70 x 9.4 mm) + Signal-Orange finger pull-tab slid +80 mm OUT the right wash slot!
        mk_box("T06_A_FoamStrip", 44.0 + 80.0, -10.2, 9.0, 172.0, 9.2, 70.0, mats["foam_40ppi"], l_loc, bevel_mm=0.6)
        mk_box("T06_A_PullTab",   216.0 + 80.0, -10.6, 22.0, 4.0, 10.0, 44.0, mats["orange_y"], l_loc, bevel_mm=0.8)
        # M4 clamp bolts (3 left shared + 2 right top/bottom cassette M4!)
        for ci, (cx, cz) in enumerate([(36.5, 12.0), (36.5, 44.0), (36.5, 76.0), (217.5, 4.4), (217.5, 83.6)]):
            add_m4_bolt_y(f"T06_A_M4_{ci}", cx, -13.5, cz, 0.0, mats, l_loc, "+Y")

        # RIGHT — Option B: Behind-Fan 2-Piece Base + Collar + Dual Rear Foam Cages (exploded slightly forward so every layer shines!)
        r_right = bpy.data.objects.new("T06_OptB_Root", None); sc.collection.objects.link(r_right)
        r_right.location = (+240.0 * MM, +25.0 * MM, 0.0)
        r_right.rotation_euler = (0.0, 0.0, math.radians(-18.0))
        r_loc = bpy.data.objects.new("T06_OptB_Loc", None); sc.collection.objects.link(r_loc)
        r_loc.location = (-127.0 * MM, -100.0 * MM, 0.0); r_loc.parent = r_right
        HR.add_mesh("T06_B_Body",   stls["gb10_body"], mats["body"],  (0, 0, 0)).parent = r_loc
        HR.add_mesh("T06_B_Base",   stls["bf_base"],   mats["plate"], (0, -28.0, 0)).parent = r_loc
        HR.add_mesh("T06_B_Collar", stls["bf_collar"], mats["plate"], (0, -68.0, 0)).parent = r_loc
        # Shifted dual ARCTIC P8 fans + Signal-Orange Behind-Fan 40 PPI Foam Cages packed with porous 40 PPI foam!
        for fi, fx in enumerate(FAN_XS):
            add_arctic_p8_fan(f"T06_B_P8_{fi}", fx, -48.0, FAN_Z, mats, r_loc, include_frame=True)
            HR.add_mesh(f"T06_B_Cage_{fi}", stls["bf_cage"], mats["orange_y"], (fx, -12.0, FAN_Z)).parent = r_loc
            mk_box(f"T06_B_Foam_{fi}", fx - 37.0, -10.8, FAN_Z - 37.0, 74.0, 8.2, 74.0, mats["foam_40ppi"], r_loc, bevel_mm=0.5)
        for ci, (cx, cz) in enumerate(CLAMP_PTS_6):
            add_m4_bolt_y(f"T06_B_M4_{ci}", cx, -92.0, cz, 25.0, mats, r_loc, "+Y")

        # Hero foreground foam cage + spare 40 PPI foam square laid flat on the desk right in front of Option B!
        cage_fg = HR.add_mesh("T06_FG_Cage", stls["bf_cage"], mats["orange_y"], (0, 0, 0))
        cage_fg.rotation_euler = (math.radians(90.0), 0.0, math.radians(-14.0))
        cage_fg.location = (+0.14, -0.22, 0.010)
        HR.add_box("T06_FG_FoamPad", +48.0, -218.0, 0.0, 74.0, 74.0, 9.4, mats["foam_40ppi"], rot_z_deg=12.0, bevel_mm=0.6)

        if "SodaCan_WideCan" in bpy.data.objects:
            bpy.data.objects["SodaCan_WideCan"].location = (+0.02, +0.16, 0.0)
        shoot(sc, cam_o, cam_d, out_dir, fname, (0.0, -1.12, 0.37), (0.0, -0.02, 0.055), lens_mm=43.0)

    elif plate_key == "T07":
        # T07: Dramatic 12U Tower Internal Cutaway + Glowing Thermal Airflow Streamlines (cold blue -> warm amber -> crimson)!
        sc, cam_o, cam_d, pm = init_tower_studio(samples, res, studio_mode="front_winner", is_rear=False, exposure=-0.38, backend=eff_backend)
        mats = make_tower_mats(layer_strength=0.10)
        # Cutaway X < 96 mm off all 5 shrouds & front plates + omit left acrylic so the 42-deg nose cone, 45-deg chevrons & bays shine!
        root, tloc = build_complete_12u_tower(
            stls, mats, pm, x_desk_mm=+190.0, y_desk_mm=+45.0, rot_z_deg=44.0,
            include_acrylic_left=False, include_acrylic_right=True,
            include_rear_brackets=True, include_cables=False,
            cutaway_x_mm=96.0,
        )
        # Build physically routed glowing thermal streamlines (24C cyan intake -> 36C teal nose-cone/plenum -> 55C amber -> 61.6C crimson exhaust!)
        m_flow = CPL.make_thermal_stream_mat("Tower_ThermalStream", y_cold_m=-0.035, y_hot_m=+0.265, strength=6.2)

        def add_stream(nm, pts_mm, r_mm=2.05):
            col = bpy.context.scene.collection
            cd = bpy.data.curves.new(nm, type="CURVE")
            cd.dimensions = "3D"; cd.resolution_u = 36
            cd.bevel_depth = r_mm * MM; cd.bevel_resolution = 8
            sp = cd.splines.new("NURBS"); sp.points.add(len(pts_mm) - 1)
            for idx, (x, y, z) in enumerate(pts_mm):
                sp.points[idx].co = (x * MM, y * MM, z * MM, 1.0)
                t = idx / max(1, len(pts_mm) - 1)
                sp.points[idx].radius = 0.80 + 0.42 * math.sin(t * math.pi)
            sp.order_u = min(4, len(pts_mm)); sp.use_endpoint_u = True
            ob = bpy.data.objects.new(nm, cd); ob.data.materials.append(m_flow)
            col.objects.link(ob); ob.parent = tloc

        # U1-U2 MS-A2: Dual-plenum split around 42-deg nose cone (upper CPU plenum Z=74 + lower NVMe plenum Z=12!)
        for si, x_l in enumerate((104.0, 134.0, 168.0)):
            add_stream(f"Flow_A2_Top_{si}", [
                (x_l, -42.0, Z_A2 + 52.0), (x_l, 12.0, Z_A2 + 52.0),
                (x_l, 42.0, Z_A2 + 73.5), (x_l, 125.0, Z_A2 + 74.5),
                (x_l, 215.0, Z_A2 + 73.5), (x_l, 275.0, Z_A2 + 78.0),
            ], r_mm=1.95)
            add_stream(f"Flow_A2_Bot_{si}", [
                (x_l, -42.0, Z_A2 + 32.0), (x_l, 12.0, Z_A2 + 30.0),
                (x_l, 42.0, Z_A2 + 12.5), (x_l, 125.0, Z_A2 + 12.0),
                (x_l, 215.0, Z_A2 + 12.5), (x_l, 275.0, Z_A2 + 16.0),
            ], r_mm=1.75)
        # U4-U11: 4x GB10 Co-Flow upper + lower chevron plenums
        for bi, zb in enumerate(Z_GBS):
            for si, x_l in enumerate((104.0, 134.0, 168.0)):
                add_stream(f"Flow_GB{bi}_T_{si}", [
                    (x_l, -42.0, zb + 54.0), (x_l, 14.0, zb + 56.0),
                    (x_l, 54.0, zb + 72.5), (x_l, 130.0, zb + 73.5),
                    (x_l, 205.0, zb + 72.0), (x_l, 268.0, zb + 76.0),
                ], r_mm=1.95)
                add_stream(f"Flow_GB{bi}_B_{si}", [
                    (x_l, -42.0, zb + 28.0), (x_l, 14.0, zb + 26.0),
                    (x_l, 54.0, zb + 10.5), (x_l, 130.0, zb + 10.0),
                    (x_l, 205.0, zb + 11.0), (x_l, 268.0, zb + 15.0),
                ], r_mm=1.70)

        if "SodaCan_HeroCan" in bpy.data.objects:
            bpy.data.objects["SodaCan_HeroCan"].location = (+0.48, -0.12, 0.0)
        if "Monstera_BgHero" in bpy.data.objects:
            bpy.data.objects["Monstera_BgHero"].location = (+0.80, +0.32, -0.052)
        shoot(sc, cam_o, cam_d, out_dir, fname, (-0.54, -1.62, 0.43), (+0.15, +0.05, 0.295), lens_mm=42.0)

    elif plate_key == "T08":
        # T08: Extreme Raking-Light Macro on ONE single GB10_Airflow_Case_Body (-X flank!) showing simultaneously:
        #   - Foreground-right: 45-deg gable drop-in M4 hex-nut slots (Z=12, 44, 76 mm) with steel M4 hex nuts seated inside
        #     (middle nut halfway sliding in!) + black-oxide M4 bolts engaging through Front LockPlate (slid 8 mm forward)!
        #   - Center: Glistening perpendicular 0.20 mm vertical FDM print lines crossing horizontal 45-deg shadow-line flutes!
        #   - Midground-left: Signal-Orange Rear Rail Bracket (perpendicular -X print strata!) bolted into the upper-rear
        #     open-top drop-in M4 hex-nut boss (Z=78.5) with black-oxide M4 bolts & silver steel M4 hex nuts!
        sc, cam_o, cam_d, pm = init_tower_studio(samples, res, studio_mode="rear_winner", is_rear=False, exposure=-0.38, backend=eff_backend)
        mats = make_tower_mats(layer_strength=0.22)

        r_a = bpy.data.objects.new("T08_SingleHero_Root", None); sc.collection.objects.link(r_a)
        r_a.location = (+8.0 * MM, +28.0 * MM, 0.0)
        r_a.rotation_euler = (0.0, 0.0, math.radians(+68.0))
        a_loc = bpy.data.objects.new("T08_A_Loc", None); sc.collection.objects.link(a_loc)
        a_loc.location = (-36.0 * MM, -102.0 * MM, 0.0); a_loc.parent = r_a

        HR.add_mesh("T08_Body",  stls["gb10_body"], mats["body"],     (0, 0, 0)).parent = a_loc
        HR.add_mesh("T08_Plate", stls["front_lp"],  mats["plate"],    (0, -8.0, 0)).parent = a_loc
        HR.add_mesh("T08_BrkL",  stls["brk_l"],     mats["orange_x"], (0, 0, 0)).parent = a_loc

        # Front 45-deg gable drop-in M4 hex-nut slots: top & bottom seated inside, mid nut sliding halfway IN (X=30.2)!
        add_m4_hex_nut("T08_NutTop", 36.5, 12.2, 76.0, "Y", mats, a_loc)
        add_m4_hex_nut("T08_NutMid", 30.2, 12.2, 44.0, "Y", mats, a_loc)
        add_m4_hex_nut("T08_NutBot", 36.5, 12.2, 12.0, "Y", mats, a_loc)
        add_m4_bolt_y("T08_BoltTop", 36.5, -8.5,  76.0, 22.0, mats, a_loc, "+Y")
        add_m4_bolt_y("T08_BoltMid", 36.5, -14.5, 44.0, 20.0, mats, a_loc, "+Y")
        add_m4_bolt_y("T08_BoltBot", 36.5, -8.5,  12.0, 22.0, mats, a_loc, "+Y")

        # Rear Rail Bracket M4 bolts + steel ISO 4032 M4 hex nuts seated in staggered open-top drop-in slots (Z=78.5)!
        add_m4_bolt_x("T08_B_M4_1", 22.8, REAR_BRACKET_YS[0], REAR_BRACKET_Z, 16.0, mats, a_loc, "+X")
        add_m4_bolt_x("T08_B_M4_2", 22.8, REAR_BRACKET_YS[1], REAR_BRACKET_Z, 16.0, mats, a_loc, "+X")
        add_m4_hex_nut("T08_B_Nut1", 36.2, REAR_BRACKET_YS[0], REAR_BRACKET_Z, "X", mats, a_loc)
        add_m4_hex_nut("T08_B_Nut2", 31.8, REAR_BRACKET_YS[1] + 5.5, REAR_BRACKET_Z, "X", mats, a_loc)

        # Controlled grazing golden rim light (16 W) so 0.20 mm print strata glisten while Signal-Orange stays rich & saturated!
        ld = bpy.data.lights.new("MacroLayerRake", type="AREA")
        ld.shape = "RECTANGLE"; ld.size = 0.55; ld.size_y = 0.35; ld.energy = 16.0; ld.color = (1.0, 0.72, 0.40)
        lo = bpy.data.objects.new("MacroLayerRake", ld); sc.collection.objects.link(lo)
        lo.location = Vector((+0.34, -0.34, 0.26))
        lo.rotation_euler = (Vector((0.0, 0.02, 0.052)) - lo.location).to_track_quat("-Z", "Y").to_euler()

        if "SodaCan_RearCan" in bpy.data.objects:
            bpy.data.objects["SodaCan_RearCan"].location = (-0.42, +0.28, 0.0)
        shoot(sc, cam_o, cam_d, out_dir, fname, (+0.13, -0.50, 0.148), (+0.01, +0.02, 0.048), lens_mm=68.0)

    elif plate_key == "T09":
        # T09: Dramatic Dark-Background Black-Frame 12U DGX Tower Hero (matching Orange & Black Omarchy aesthetic!)
        _MESH_CACHE.clear()
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = bpy.context.scene
        HR.configure_razor_sharp_cycles(sc, samples=samples, res=res)
        sc.cycles.adaptive_threshold = 0.008
        sc.cycles.max_bounces = 8
        sc.cycles.diffuse_bounces = 4
        sc.cycles.glossy_bounces = 4
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "CUDA"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = (d.type == "CUDA")
        sc.cycles.device = "GPU"
        sc.view_settings.view_transform = "AgX"
        try:
            sc.view_settings.look = "AgX - High Contrast"
        except Exception:
            pass
        sc.view_settings.exposure = -0.78

        # Deep obsidian dark studio world
        world = bpy.data.worlds.new("OmarchyDarkWorld")
        sc.world = world
        world.use_nodes = True
        bg = world.node_tree.nodes.get("Background")
        bg.inputs["Color"].default_value = (0.012, 0.010, 0.010, 1.0)
        bg.inputs["Strength"].default_value = 0.25

        # Dark charcoal matte obsidian architectural tabletop (zero blown highlights!)
        m_desk = bpy.data.materials.new("DarkObsidianDesk")
        m_desk.use_nodes = True
        bs = m_desk.node_tree.nodes.get("Principled BSDF")
        bs.inputs["Base Color"].default_value = (0.018, 0.018, 0.020, 1.0)
        bs.inputs["Roughness"].default_value = 0.42
        bs.inputs["Metallic"].default_value = 0.06
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.40, -0.025))
        desk = bpy.context.active_object; desk.name = "ObsidianDesk"
        desk.scale = (5.0, 2.8, 0.05); bpy.ops.object.transform_apply(scale=True)
        desk.data.materials.append(m_desk)

        # Giant Authentic Omarchy Ristretto Dark-Orange-and-Black Architectural Wall Backdrop!
        bg_path = os.path.join(SCRIPT_DIR, "assets", "omarchy_dark_orange_bg.png")
        m_wall = bpy.data.materials.new("OmarchyBackdrop")
        m_wall.use_nodes = True
        wnt = m_wall.node_tree; wnt.nodes.clear()
        w_out = wnt.nodes.new("ShaderNodeOutputMaterial")
        w_em = wnt.nodes.new("ShaderNodeEmission")
        w_em.inputs["Strength"].default_value = 0.46  # Rich moody dark-orange Omarchy glow behind the black tower!
        w_img = wnt.nodes.new("ShaderNodeTexImage")
        if os.path.exists(bg_path):
            w_img.image = bpy.data.images.load(bg_path, check_existing=True)
            w_img.extension = "EXTEND"
            wnt.links.new(w_img.outputs["Color"], w_em.inputs["Color"])
        else:
            w_em.inputs["Color"].default_value = (0.04, 0.02, 0.01, 1.0)
        wnt.links.new(w_em.outputs["Emission"], w_out.inputs["Surface"])

        bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.0, 1.05, 0.34))
        wall = bpy.context.active_object; wall.name = "OmarchyWall"
        wall.scale = (3.40, 1.92, 1.0)
        wall.rotation_euler = (math.radians(90.0), 0.0, 0.0)
        bpy.ops.object.transform_apply(scale=True)
        wall.data.materials.append(m_wall)
        wall.visible_shadow = False

        # Build the complete Black-Frame 12U DGX Tower angled +36 deg so BOTH front fans & all 5 Signal-Orange back hooks shine!
        mats = make_tower_mats(layer_strength=0.10)
        pm = HPC.make_port_and_cable_mats()
        build_complete_12u_tower(
            stls, mats, pm, x_desk_mm=+30.0, y_desk_mm=+40.0, rot_z_deg=36.0,
            include_acrylic_left=True, include_acrylic_right=True,
            include_rear_brackets=True, include_cables=True,
        )

        # Sculpted Dark-Studio Lighting: crisp key + warm amber rim with ZERO white glare sheet on clear acrylic!
        def add_l(nm, loc, tgt, e, sx, sy, col, glossy=True):
            ld = bpy.data.lights.new(nm, type="AREA")
            ld.shape = "RECTANGLE"; ld.size = sx; ld.size_y = sy; ld.energy = e; ld.color = col
            ld.spread = math.radians(74.0)
            lo = bpy.data.objects.new(nm, ld); sc.collection.objects.link(lo)
            lo.location = Vector(loc)
            lo.rotation_euler = (Vector(tgt) - lo.location).to_track_quat("-Z", "Y").to_euler()
            lo.visible_glossy = glossy

        t_mid = (0.03, 0.04, 0.29)
        add_l("KeyFrontRight", (+1.10, -1.25, 0.85), t_mid, 92.0, 0.90, 1.25, (0.96, 0.98, 1.00), glossy=True)
        add_l("KeyFrontLeft",  (-1.30, -0.85, 1.05), t_mid, 56.0, 0.85, 1.15, (1.00, 0.95, 0.90), glossy=False)
        add_l("OrangeHookRim", (-0.95, +0.42, 0.56), t_mid, 72.0, 0.65, 1.10, (1.00, 0.46, 0.14), glossy=False)
        add_l("TopStrip",      (+0.04, -0.22, 1.48), t_mid, 42.0, 0.70, 0.55, (1.00, 0.98, 0.96), glossy=True)

        cam_d = bpy.data.cameras.new("CamT09")
        cam_d.sensor_width = 36.0; cam_d.clip_end = 100.0; cam_d.dof.use_dof = False
        cam_o = bpy.data.objects.new("CamT09", cam_d)
        sc.collection.objects.link(cam_o); sc.camera = cam_o
        shoot(sc, cam_o, cam_d, out_dir, fname, (-0.28, -1.68, 0.36), (+0.02, +0.04, 0.295), lens_mm=50.0)


def resolve_plate_key(raw: str) -> str:
    s = raw.strip()
    if s.upper() in PLATE_FILES:
        return s.upper()
    for k, fn in PLATE_FILES.items():
        if s == fn or s == os.path.splitext(fn)[0] or s.lower() in fn.lower():
            return k
    raise SystemExit(f"Unknown --plate '{raw}'. Expected one of {list(PLATE_FILES.keys())} or plate filenames.")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--plate", default=None, help="Single plate T01..T08 or full plate name")
    ap.add_argument("--plates", default=None, help="Comma-separated plates (e.g. T01,T05) for DAG cluster sharding")
    ap.add_argument("--samples", type=int, default=256)
    ap.add_argument("--res", default="3200x1800")
    ap.add_argument("--out-dir", default=DEFAULT_OUT_DIR)
    ap.add_argument("--backend", default="AUTO", choices=["AUTO", "CUDA", "OPTIX"])
    ap.add_argument("--validate-cables", action="store_true", help="Run 3D cable-vs-STL occlusion audit and exit")
    args = ap.parse_args(argv)

    if args.validate_cables:
        stls = load_all_tower_stls()
        rep = validate_tower_cables(stls, step_mm=2.0, verbose=True)
        print(f"[TOWER CABLE AUDIT PASS] {rep['passed']}/{len(rep['cables'])} cables verified with 0 penetrations!")
        return

    raw_list = []
    if args.plates:
        raw_list.extend([x for x in args.plates.split(",") if x.strip()])
    if args.plate:
        raw_list.append(args.plate)
    if not raw_list:
        raw_list = list(PLATE_FILES.keys())

    rw, rh = [int(x) for x in args.res.split("x")]
    for raw_p in raw_list:
        plate_key = resolve_plate_key(raw_p)
        render_plate(plate_key, args.samples, (rw, rh), args.out_dir, backend=args.backend)


if __name__ == "__main__":
    main()
