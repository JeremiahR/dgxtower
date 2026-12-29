#!/usr/bin/env python3
"""
PER-PRODUCT TECHNICAL FIT-TEST & EXPLODED ASSEMBLY RENDER SUITE
(`dgxtower_repo/pipeline/slr/render_fit_test_suite.py`)

Bright, high-contrast industrial-design technical studio photography (`1920x1080`, focus-stacked f/inf,
80 Cycles OptiX/CUDA samples) verifying mechanical fit, zero-clip cable routing, narrow standard 4-pin
PWM wire grooves (`6.2 x 6.4 mm`), rigid drop-in 45-deg L-hook Rear Gates (zero plastic flex!), captive
ISO 4032 M4 hex nuts, stacking interlocks, and hardware clearance across EVERY product in the repo!

Plates (`--plates FIT_01,FIT_02,...` or `--plate FIT_12`):
  Desktop Stack (`desktop_stack/media/fit_tests/`):
    - `FIT_01`: `FIT_01_solo80_assembled_wires.jpg`
    - `FIT_02`: `FIT_02_solo80_exploded_dropin.jpg`
    - `FIT_03`: `FIT_03_solo92_assembled_wires.jpg`
    - `FIT_04`: `FIT_04_solo92_exploded_dropin.jpg`
    - `FIT_05`: `FIT_05_duo_assembled_wires.jpg`
    - `FIT_06`: `FIT_06_duo_exploded_dropin.jpg`
    - `FIT_07`: `FIT_07_quad_assembled_wires.jpg`
    - `FIT_08`: `FIT_08_quad_exploded_dropin.jpg`
    - `FIT_09`: `FIT_09_head_msa2_switch_assembled_wires.jpg`
    - `FIT_10`: `FIT_10_head_msa2_switch_exploded_dropin.jpg`
    - `FIT_11`: `FIT_11_stack_configs_fit_comparison.jpg`
  12U Tower (`tower/media/fit_tests/`):
    - `FIT_12`: `FIT_12_tower_gb10_msa2_exploded_fit.jpg`
"""

import argparse
import math
import os
import sys
import numpy as np
import trimesh

try:
    import bpy
    import bmesh
    from mathutils import Vector, Euler
    HAS_BPY = True
except ImportError:
    bpy = bmesh = Vector = Euler = None
    HAS_BPY = False

from PIL import Image

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
ROOT = os.path.abspath(os.path.join(REPO, ".."))
RAW_DIR = os.path.join(ROOT, "video_pipeline", "renders", "fit_tests")
DESK_OUT = os.path.join(REPO, "desktop_stack", "media", "fit_tests")
TOWER_OUT = os.path.join(REPO, "tower", "media", "fit_tests")
MM = 0.001

if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

if HAS_BPY:
    import render_hyperreal_4k as HR
    import render_tower_slr as TWR
    import hardware_ports_and_cables as HPC

PLATE_SPECS = {
    "FIT_01": (DESK_OUT,  "FIT_01_solo80_assembled_wires.jpg"),
    "FIT_02": (DESK_OUT,  "FIT_02_solo80_exploded_dropin.jpg"),
    "FIT_03": (DESK_OUT,  "FIT_03_solo92_assembled_wires.jpg"),
    "FIT_04": (DESK_OUT,  "FIT_04_solo92_exploded_dropin.jpg"),
    "FIT_05": (DESK_OUT,  "FIT_05_duo_assembled_wires.jpg"),
    "FIT_06": (DESK_OUT,  "FIT_06_duo_exploded_dropin.jpg"),
    "FIT_07": (DESK_OUT,  "FIT_07_quad_assembled_wires.jpg"),
    "FIT_08": (DESK_OUT,  "FIT_08_quad_exploded_dropin.jpg"),
    "FIT_09": (DESK_OUT,  "FIT_09_head_msa2_switch_assembled_wires.jpg"),
    "FIT_10": (DESK_OUT,  "FIT_10_head_msa2_switch_exploded_dropin.jpg"),
    "FIT_11": (DESK_OUT,  "FIT_11_stack_configs_fit_comparison.jpg"),
    "FIT_12": (TOWER_OUT, "FIT_12_tower_gb10_msa2_exploded_fit.jpg"),
}

# Exact Desktop Stack module specs (all assembly coords in mm matching build_stackable_family_cad.py)
MOD_SPECS = {
    "solo": {
        "dir": "solo", "prefix": "DGX_Stack_Solo",
        "z_top": 84.0, "bays": [14.5], "gate_z_min": 0.8,
        "fans": [(-126.0, 42.0, 80.0, 25.0)], "foam_h": 72.0, "foam_w": 82.0,
        "fan_bolts": [(-126.0 + dy, 42.0 + dz) for dy in (-35.75, 35.75) for dz in (-35.75, 35.75)],
        "rear_bolts": [(+21.5, 14.0), (+21.5, 70.0)],
        "pwm_x": -86.9, "pwm_zs": [41.50],
    },
    "solo_92mm": {
        "dir": "solo_92mm", "prefix": "DGX_Stack_Solo_92mm",
        "z_top": 96.0, "bays": [18.5], "gate_z_min": 0.8,
        "fans": [(-126.0, 48.0, 92.0, 25.0)], "foam_h": 84.0, "foam_w": 94.0,
        "fan_bolts": [(-126.0 + dy, 48.0 + dz) for dy in (-41.25, 41.25) for dz in (-41.25, 41.25)],
        "rear_bolts": [(+21.5, 14.0), (+21.5, 82.0)],
        "pwm_x": -86.9, "pwm_zs": [47.50],
    },
    "duo": {
        "dir": "duo", "prefix": "DGX_Stack_Duo",
        "z_top": 144.0, "bays": [14.5, 83.5], "gate_z_min": 0.8,
        "fans": [(-126.0, 72.0, 140.0, 25.0)], "foam_h": 132.0, "foam_w": 136.0,
        "fan_bolts": [(-126.0 + dy, 72.0 + dz) for dy in (-62.25, 62.25) for dz in (-62.25, 62.25)],
        "rear_bolts": [(+22.0, 14.0), (+22.0, 130.0)],
        "pwm_x": -86.9, "pwm_zs": [37.75],
    },
    "quad": {
        "dir": "quad", "prefix": "DGX_Stack_Quad",
        "z_top": 246.6, "bays": [6.2, 66.7, 127.2, 187.7], "gate_z_min": 0.8,
        "fans": [(-124.0, 63.0, 120.0, 30.0), (-124.0, 183.0, 120.0, 30.0)], "foam_h": 234.0, "foam_w": 124.0,
        "fan_bolts": [(-124.0 + dy, cz + dz) for cz in (63.0, 183.0) for dy in (-52.5, 52.5) for dz in (-52.5, 52.5)],
        "rear_bolts": [(+21.5, 14.0), (+21.5, 123.3), (+21.5, 232.6)],
        "pwm_x": -86.9, "pwm_zs": [32.35, 153.35],
    },
    "head": {
        "dir": "msa2_switch_head", "prefix": "DGX_Stack_MSA2Switch",
        "z_top": 144.0, "bays": [], "gate_z_min": 7.5,
        "fans": [(-124.0, 72.0, 120.0, 30.0)], "foam_h": 118.0, "foam_w": 118.0,
        "fan_bolts": [(-124.0 + dy, 72.0 + dz) for dy in (-52.5, 52.5) for dz in (-52.5, 52.5)],
        "rear_bolts": [(+22.0, 14.0), (+22.0, 130.0)],
        "pwm_x": -119.3, "pwm_zs": [72.00],
    },
}


# =============================================================================
# BRIGHT TECHNICAL STUDIO SCENE & HIGH-CONTRAST ENGINEERING MATERIALS
# =============================================================================

def init_tech_studio(samples=80, res=(1920, 1080), backend="OPTIX", floor_extent_m=18.0):
    TWR._MESH_CACHE.clear()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    HR.configure_razor_sharp_cycles(sc, samples=samples, res=res)
    sc.cycles.adaptive_threshold = 0.012
    sc.cycles.max_bounces = 8
    sc.cycles.diffuse_bounces = 4
    sc.cycles.glossy_bounces = 4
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

    # Bright clean architectural AgX look (rich saturated orange, crisp bevel contrast, legible 50 mm CAD grid!)
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        sc.view_settings.look = "None"
    sc.view_settings.exposure = -0.82
    sc.view_settings.gamma = 1.0

    # Soft bright architectural studio environment
    world = bpy.data.worlds.new("TechStudioWorld")
    sc.world = world
    world.use_nodes = True
    nt = world.node_tree
    bg = nt.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.76, 0.79, 0.84, 1.0)
    bg.inputs["Strength"].default_value = 0.42

    # Matte light-slate technical studio floor with subtle 50 mm CAD reference grid!
    m_floor = bpy.data.materials.new("TechStudioFloor")
    m_floor.use_nodes = True
    fnt = m_floor.node_tree
    fbsdf = fnt.nodes.get("Principled BSDF")
    tc = fnt.nodes.new("ShaderNodeTexCoord")
    sep = fnt.nodes.new("ShaderNodeSeparateXYZ")
    fnt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    # Crisp 50 mm procedural grid via abs(fract(coord / 0.05) - 0.5) > 0.485
    def _grid_axis(out_socket):
        div = fnt.nodes.new("ShaderNodeMath"); div.operation = "MULTIPLY"; div.inputs[1].default_value = 20.0
        frc = fnt.nodes.new("ShaderNodeMath"); frc.operation = "FRACT"
        sub = fnt.nodes.new("ShaderNodeMath"); sub.operation = "SUBTRACT"; sub.inputs[1].default_value = 0.5
        abv = fnt.nodes.new("ShaderNodeMath"); abv.operation = "ABSOLUTE"
        gt  = fnt.nodes.new("ShaderNodeMath"); gt.operation  = "GREATER_THAN"; gt.inputs[1].default_value = 0.486
        fnt.links.new(out_socket, div.inputs[0])
        fnt.links.new(div.outputs["Value"], frc.inputs[0])
        fnt.links.new(frc.outputs["Value"], sub.inputs[0])
        fnt.links.new(sub.outputs["Value"], abv.inputs[0])
        fnt.links.new(abv.outputs["Value"], gt.inputs[0])
        return gt.outputs["Value"]
    gx = _grid_axis(sep.outputs["X"])
    gy = _grid_axis(sep.outputs["Y"])
    gmax = fnt.nodes.new("ShaderNodeMath"); gmax.operation = "MAXIMUM"
    fnt.links.new(gx, gmax.inputs[0]); fnt.links.new(gy, gmax.inputs[1])
    mix_g = fnt.nodes.new("ShaderNodeMix"); mix_g.data_type = "RGBA"
    mix_g.inputs["A"].default_value = (0.64, 0.67, 0.72, 1.0)
    mix_g.inputs["B"].default_value = (0.42, 0.46, 0.52, 1.0)
    fnt.links.new(gmax.outputs["Value"], mix_g.inputs["Factor"])
    fnt.links.new(mix_g.outputs["Result"], fbsdf.inputs["Base Color"])
    fbsdf.inputs["Roughness"].default_value = 0.58
    fbsdf.inputs["Specular IOR Level"].default_value = 0.22

    bpy.ops.mesh.primitive_plane_add(size=floor_extent_m * 2.0, location=(0.0, 0.0, 0.0))
    fl = bpy.context.active_object; fl.name = "TechFloor"; fl.data.materials.append(m_floor)

    # 3-Point Bright Architectural Softbox Rig (crisp beveled edges, readable interior hooks & cables!)
    def add_area(name, loc, tgt, energy, sx, sy, col=(1.0, 1.0, 1.0)):
        ld = bpy.data.lights.new(name, type="AREA")
        ld.shape = "RECTANGLE"; ld.size = sx; ld.size_y = sy
        ld.energy = energy; ld.color = col
        lo = bpy.data.objects.new(name, ld)
        sc.collection.objects.link(lo)
        lo.location = Vector(loc)
        lo.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        return lo

    add_area("Tech_KeySoft",   (-1.35, -1.25, 1.35), (0.0, 0.0, 0.12), 210.0, 1.5, 1.2, (1.00, 0.98, 0.96))
    add_area("Tech_FillCool",  (+1.50, -1.10, 0.95), (0.0, 0.0, 0.10), 115.0, 1.6, 1.2, (0.90, 0.95, 1.00))
    add_area("Tech_TopSoft",   ( 0.00, +0.10, 1.85), (0.0, 0.0, 0.08),  95.0, 1.8, 1.4, (0.98, 0.99, 1.00))
    add_area("Tech_RimBack",   (+0.40, +1.45, 0.85), (0.0, 0.0, 0.12), 130.0, 1.2, 0.9, (1.00, 0.96, 0.90))

    cam_d = bpy.data.cameras.new("TechCam")
    cam_d.clip_end = 100.0
    cam_d.dof.use_dof = False  # Focus-stacked f/inf razor sharp!
    cam_o = bpy.data.objects.new("TechCam", cam_d)
    sc.collection.objects.link(cam_o)
    sc.camera = cam_o
    pm = HPC.make_port_and_cable_mats()
    return sc, cam_o, cam_d, pm


def make_fit_mats():
    return {
        "body":       HR.make_hyper_fdm_mat("Fit_BodyGraphite",  (58, 64, 72),    rough=0.40, cf_speckle=False, bevel_r=0.00028),
        "bezel":      HR.make_hyper_fdm_mat("Fit_BezelCharcoal", (24, 27, 33),    rough=0.42, cf_speckle=True,  bevel_r=0.00024),
        "orange":     HR.make_hyper_fdm_mat("Fit_SignalOrange",  (228, 70, 12),   rough=0.34, cf_speckle=False, bevel_r=0.00024),
        "clip_slate": HR.make_hyper_fdm_mat("Fit_ClipSlate",     (52, 58, 66),    rough=0.40, cf_speckle=False, bevel_r=0.00022),
        "spark_gold": HR.make_metal_mat("Fit_SparkGold",         (196, 170, 126), rough=0.22, metal=0.90, bevel_r=0.00035),
        "spark_trim": HR.make_metal_mat("Fit_SparkTrim",         (76, 65, 48),    rough=0.30, metal=0.82),
        "msa2_gun":   HR.make_metal_mat("Fit_MSA2Gun",           (42, 46, 54),    rough=0.25, metal=0.84, bevel_r=0.00035),
        "msa2_trim":  HR.make_metal_mat("Fit_MSA2Trim",          (22, 24, 29),    rough=0.36, metal=0.65),
        "sw_blk":     HR.make_metal_mat("Fit_SwitchBlk",         (30, 33, 40),    rough=0.30, metal=0.78),
        "fan_frame":  HR.make_simple_mat("Fit_FanFrame",         (22, 24, 28),    rough=0.40, metal=0.14),
        "fan_blade":  HR.make_simple_mat("Fit_FanBlade",         (30, 33, 40),    rough=0.34, metal=0.18),
        "noctua_brn": HR.make_metal_mat("Fit_NoctuaBrown",       (122, 64, 36),   rough=0.28, metal=0.45),
        "noctua_tan": HR.make_simple_mat("Fit_NoctuaTan",        (194, 174, 146), rough=0.42),
        "bolt_blk":   HR.make_metal_mat("Fit_BoltBlk",           (22, 24, 28),    rough=0.22, metal=0.92, bevel_r=0.00018),
        "bolt_hex":   HR.make_simple_mat("Fit_BoltHex",          (7, 8, 10),      rough=0.70),
        "nut_steel":  HR.make_metal_mat("Fit_NutSteel",          (208, 212, 218), rough=0.16, metal=0.96, bevel_r=0.00016),
        "nic_steel":  HR.make_metal_mat("Fit_NICBracket",        (196, 200, 206), rough=0.20, metal=0.94),
        "nic_pcb":    HR.make_simple_mat("Fit_NIC_PCB",          (16, 48, 32),    rough=0.36),
        "nic_copper": HR.make_metal_mat("Fit_NIC_Copper",        (198, 114, 58),  rough=0.22, metal=0.94),
        "rubber":     HR.make_simple_mat("Fit_Rubber",           (14, 15, 18),    rough=0.86),
        "foam_40ppi": TWR.make_40ppi_foam_mat("Fit_40PPI_Foam"),
        "pwm_blk":    HR.make_simple_mat("Fit_PWM_Black",        (18, 20, 24),    rough=0.46),
        "uplink_gry": HR.make_simple_mat("Fit_UplinkGray",       (172, 180, 192), rough=0.38),
        "led_green":  HR.make_simple_mat("Fit_LEDGreen",         (36, 245, 96),   rough=0.2, emit_rgb=(36, 245, 96), emit_str=4.2),
        "led_amber":  HR.make_simple_mat("Fit_LEDAmber",         (255, 165, 28),  rough=0.2, emit_rgb=(255, 165, 28), emit_str=3.5),
        "led_white":  HR.make_simple_mat("Fit_LEDWhite",         (235, 245, 255), rough=0.2, emit_rgb=(235, 245, 255), emit_str=4.0),
    }


def shoot_jpeg(sc, cam_o, cam_d, plate_key, loc_m, tgt_m, lens_mm=68.0):
    out_dir, jpg_name = PLATE_SPECS[plate_key]
    os.makedirs(RAW_DIR, exist_ok=True)
    os.makedirs(out_dir, exist_ok=True)
    cam_d.lens = lens_mm
    cam_o.location = Vector(loc_m)
    tgt = Vector(tgt_m)
    cam_o.rotation_euler = (tgt - cam_o.location).to_track_quat("-Z", "Y").to_euler()
    png_path = os.path.join(RAW_DIR, os.path.splitext(jpg_name)[0] + ".png")
    sc.render.filepath = png_path
    bpy.ops.render.render(write_still=True)
    jpg_path = os.path.join(out_dir, jpg_name)
    Image.open(png_path).convert("RGB").save(jpg_path, "JPEG", quality=94, subsampling=0, optimize=True)
    print(f"[FIT TEST DONE] {jpg_path} ({os.path.getsize(jpg_path)/1024:.0f} KB)", flush=True)


# =============================================================================
# DESKTOP MODULE LOADERS & REALISTIC HARDWARE / FAN / CABLE BUILDERS
# =============================================================================

def load_desktop_module(mod_key: str) -> dict:
    sp = MOD_SPECS[mod_key]
    d, pfx, z_top = sp["dir"], sp["prefix"], sp["z_top"]
    gate_fn = f"{d}/{pfx}_Rear_Gate.stl" if mod_key == "head" else f"{d}/{pfx}_Rear_Cable_Gate.stl"
    res = {
        "body":     HR.load_body(f"{d}/{pfx}_Monolith_Body.stl", z_top),
        "retainer": HR.load_fascia(f"{d}/{pfx}_Side40PPI_Retainer.stl", -152.0, z_top),
        "bezel":    HR.load_fascia(f"{d}/{pfx}_Side40PPI_Bezel.stl", -162.8, z_top),
        "gate":     HR.load_gate(gate_fn, +84.0, 45.0, sp["gate_z_min"]),
        "tray":     HR.load_tray(f"{d}/{pfx}_Tray_Insert.stl", -16.5, -70.0, 85.5) if mod_key == "head" else None,
        "spec":     sp,
    }
    return res


def add_pc_fan_x(tag, cx, cy, cz, size_mm, depth_mm, mats, parent, is_noctua=False):
    """Realistic square-frame PC fan (80x25, 92x25, 120x30, 140x25) oriented blowing +X."""
    hs = 0.5 * size_mm
    rim = 4.2 if size_mm < 110 else 5.2
    mf = mats["noctua_tan"] if is_noctua else mats["fan_frame"]
    mb = mats["noctua_brn"] if is_noctua else mats["fan_blade"]
    x0 = cx - 0.5 * depth_mm
    TWR.mk_box(f"{tag}_FT", x0, cy - hs, cz + hs - rim, depth_mm, size_mm, rim, mf, parent, bevel_mm=0.8)
    TWR.mk_box(f"{tag}_FB", x0, cy - hs, cz - hs,       depth_mm, size_mm, rim, mf, parent, bevel_mm=0.8)
    TWR.mk_box(f"{tag}_FL", x0, cy - hs, cz - hs + rim, depth_mm, rim, size_mm - 2.0 * rim, mf, parent, bevel_mm=0.8)
    TWR.mk_box(f"{tag}_FR", x0, cy + hs - rim, cz - hs + rim, depth_mm, rim, size_mm - 2.0 * rim, mf, parent, bevel_mm=0.8)
    hub_r = size_mm * 0.175
    TWR.mk_cyl_axis(f"{tag}_Hub", cx, cy, cz, hub_r, depth_mm * 0.86, "X", mb, parent, verts=28)
    n_b = 7 if size_mm >= 110 else 5
    bl_r = size_mm * 0.30
    bl_len = size_mm * 0.27
    for k in range(n_b):
        ang = k * (2.0 * math.pi / n_b) + 0.25
        by = cy + math.cos(ang) * bl_r
        bz = cz + math.sin(ang) * bl_r
        bl = HR.add_box(f"{tag}_Bl_{k}", 0, 0, 0, depth_mm * 0.55, bl_len, size_mm * 0.085, mb, bevel_mm=0.6)
        bl.location = (cx * MM, by * MM, bz * MM)
        bl.rotation_euler = (ang + 0.42, math.radians(26.0), 0.0)
        bl.parent = parent


def add_desktop_gb10(tag, z_seat, mats, pm, parent, dy_slide=0.0):
    """Champagne-Gold NVIDIA DGX Spark seated in Desktop bay (X=-75..+75, Y=-152..-2, Z=z_seat..z_seat+50.5)."""
    x0, y0, z0 = -75.0, -152.0 + dy_slide, z_seat
    TWR.mk_box(f"{tag}_Core", x0 + 3.0, y0 + 2.0, z0 + 3.0, 144.0, 146.0, 44.0, mats["msa2_trim"], parent)
    TWR.mk_box(f"{tag}_Top",  x0, y0, z0 + 42.5, 150.0, 150.0, 8.0, mats["spark_gold"], parent, bevel_mm=1.4)
    TWR.mk_box(f"{tag}_Bot",  x0, y0, z0,        150.0, 150.0, 6.5, mats["spark_gold"], parent, bevel_mm=1.2)
    TWR.mk_box(f"{tag}_Seam", x0 + 1.2, y0 + 0.8, z0 + 40.5, 147.6, 148.4, 2.2, mats["spark_trim"], parent)
    for sx in (x0, x0 + 144.0):
        TWR.mk_box(f"{tag}_CF_{int(sx)}", sx, y0,         z0 + 3.0, 6.0, 10.0, 44.0, mats["spark_gold"], parent)
        TWR.mk_box(f"{tag}_CR_{int(sx)}", sx, y0 + 140.0, z0 + 3.0, 6.0, 10.0, 44.0, mats["spark_gold"], parent)
    y_io = y0 + 149.8
    zc = z_seat + 17.5
    TWR.mk_box(f"{tag}_IOB", -71.0, y_io, zc - 10.0, 142.0, 1.8, 20.0, pm["io_bezel"], parent)
    for vx in range(-66, 68, 7):
        TWR.mk_box(f"{tag}_V{vx}", vx, y_io + 0.3, zc + 12.5, 4.2, 1.4, 9.5, pm["port_hole"], parent)
    TWR.mk_cyl_axis(f"{tag}_Pwr", +62.0, y_io + 1.4, zc, 3.2, 2.2, "Y", pm["cage_metal"], parent, verts=16)
    for ui, ux in enumerate((+51.0, +42.0, +33.0, +24.0)):
        TWR.mk_box(f"{tag}_UC{ui}", ux - 3.8, y_io + 0.8, zc - 1.8, 7.6, 1.8, 3.6, pm["cage_metal"], parent)
        TWR.mk_box(f"{tag}_UH{ui}", ux - 2.9, y_io + 1.3, zc - 1.0, 5.8, 1.6, 2.0, pm["port_hole"], parent)
    TWR.mk_box(f"{tag}_HD", +9.0 - 7.25, y_io + 0.8, zc - 2.75, 14.5, 1.8, 5.5, pm["cage_metal"], parent)
    TWR.mk_box(f"{tag}_RJ", -8.0 - 7.0,  y_io + 0.8, zc - 6.1,  14.0, 2.0, 12.2, pm["cage_metal"], parent)
    TWR.mk_box(f"{tag}_RL", -13.0,       y_io + 1.6, zc + 3.5,   1.8, 1.6,  1.8, mats["led_green"], parent)
    for qi, qx in enumerate((-32.0, -55.0)):
        TWR.mk_box(f"{tag}_QC{qi}", qx - 9.5, y_io + 0.8, zc - 5.4, 19.0, 2.6, 10.8, pm["cage_metal"], parent)
        TWR.mk_box(f"{tag}_QH{qi}", qx - 8.2, y_io + 1.5, zc - 4.1, 16.4, 2.2, 8.2,  pm["port_hole"], parent)
        TWR.mk_box(f"{tag}_QL{qi}", qx - 1.0, y_io + 1.8, zc + 5.8,  2.0, 1.6, 1.8,  mats["led_green"], parent)


def add_desktop_msa2_and_switch(tag, z_base, mats, pm, parent, dy_a2=0.0, dy_sw=0.0):
    """Minisforum MS-A2 + installed low-profile PCIe x16 dual-SFP28 NIC + TL-SG108 Switch in Head-Unit coords."""
    x0, y0, z0 = -111.0, -168.0 + dy_a2, z_base + 14.5
    TWR.mk_box(f"{tag}_A2Core", x0 + 4.0, y0 + 3.0, z0 + 3.0, 181.0, 190.0, 42.0, mats["msa2_trim"], parent)
    TWR.mk_box(f"{tag}_A2Bot",  x0, y0, z0, 189.0, 196.0, 5.5, mats["msa2_gun"], parent, bevel_mm=1.2)
    TWR.mk_box(f"{tag}_A2SL",   x0, y0, z0, 5.0, 196.0, 48.0, mats["msa2_gun"], parent)
    TWR.mk_box(f"{tag}_A2SR",   x0 + 184.0, y0, z0, 5.0, 196.0, 48.0, mats["msa2_gun"], parent)
    for ti in range(9):
        TWR.mk_box(f"{tag}_A2TL_{ti}", x0 + 5.0, y0 + 30.0 + ti * 15.5, z0 + 43.8, 179.0, 8.5, 4.2, mats["msa2_gun"], parent)
    y_io = y0 + 195.8
    zc = z0 + 15.0
    TWR.mk_box(f"{tag}_A2IO", -105.5, y_io, zc - 10.0, 178.0, 1.8, 20.0, pm["io_bezel"], parent)
    # Brushed stainless low-profile PCIe x16 Dual-SFP28 NIC bracket
    TWR.mk_box(f"{tag}_A2NIC", -62.0, y_io + 0.4, z0 + 29.0, 92.0, 2.0, 15.5, mats["nic_steel"], parent)
    for pi, px in enumerate((-38.0, -10.0)):
        TWR.mk_box(f"{tag}_A2NP{pi}", px - 8.5, y_io + 0.9, z0 + 31.8, 17.0, 2.8, 10.0, pm["cage_metal"], parent)
        TWR.mk_box(f"{tag}_A2NH{pi}", px - 6.8, y_io + 1.6, z0 + 33.0, 13.6, 2.2, 7.6,  pm["port_hole"], parent)
        TWR.mk_box(f"{tag}_A2NL{pi}", px + 6.5, y_io + 2.0, z0 + 42.5,  1.8, 1.5, 1.8,  mats["led_green"], parent)
    TWR.mk_cyl_axis(f"{tag}_A2DC", +60.0, y_io + 1.4, zc, 5.2, 2.4, "Y", pm["cage_metal"], parent, verts=16)
    TWR.mk_cyl_axis(f"{tag}_A2DP", +60.0, y_io + 1.7, zc, 1.1, 2.8, "Y", pm["gold_pin"],   parent, verts=10)
    for si, sx in enumerate((+36.0, +18.0)):
        TWR.mk_box(f"{tag}_A2SFP{si}", sx - 7.25, y_io + 0.8, zc - 5.0, 14.5, 2.4, 10.0, pm["cage_metal"], parent)
    for ri, rx in enumerate((-4.0, -22.0)):
        TWR.mk_box(f"{tag}_A2RJ{ri}", rx - 7.0, y_io + 0.8, zc - 6.0, 14.0, 2.0, 12.0, pm["cage_metal"], parent)
        TWR.mk_box(f"{tag}_A2RL{ri}", rx - 4.5, y_io + 1.6, zc + 3.5,  1.8, 1.6,  1.8, mats["led_green"], parent)

    # TP-Link TL-SG108 Switch sitting on Signal-Orange Ventilated Tray
    z_sw = z_base + 88.1
    y_s0 = -75.0 + dy_sw
    TWR.mk_box(f"{tag}_SW", -95.5, y_s0, z_sw, 158.0, 101.0, 25.0, mats["sw_blk"], parent, bevel_mm=1.0)
    y_sio = y_s0 + 100.8
    zc_sw = z_sw + 12.5
    TWR.mk_box(f"{tag}_SWIO", -90.5, y_sio, zc_sw - 9.0, 148.0, 1.6, 18.0, pm["io_bezel"], parent)
    for pi in range(8):
        px = -78.5 + pi * 16.0
        TWR.mk_box(f"{tag}_SWRJ{pi}", px - 6.5,  y_sio + 0.6, zc_sw - 5.6, 13.0, 1.8, 11.2, pm["cage_metal"], parent)
        TWR.mk_box(f"{tag}_SWRH{pi}", px - 5.25, y_sio + 1.1, zc_sw - 4.3, 10.5, 1.6, 8.6,  pm["port_hole"], parent)
        if pi < 5 or pi == 7:
            TWR.mk_box(f"{tag}_SWLD{pi}", px - 4.5, y_sio + 1.4, zc_sw + 3.2, 1.6, 1.5, 1.6, mats["led_green"], parent)


def get_desktop_module_cables(mod_key, z_base=0.0, include_nafc1=False):
    """Single-source-of-truth zero-clip cable list for any standalone Desktop module (validated 0 penetrations!)."""
    sp = MOD_SPECS[mod_key]
    bays = sp["bays"]
    cables = []

    # 1. Narrow standard 4-pin PWM fan wire(s) staying dead-center inside the 6.2x6.4 mm groove past Y=+36!
    px = sp["pwm_x"]
    for pi, pz in enumerate(sp["pwm_zs"]):
        if include_nafc1 and mod_key == "quad":
            z_tgt = 99.5 if pi == 0 else 149.0
            pts = [
                (px, -30.0, z_base + pz), (px, +16.0, z_base + pz),
                (px, +34.0, z_base + pz), (px, +42.0, z_base + pz),
                (-94.5, +44.0, z_base + 0.5 * (pz + z_tgt)), (-94.5, +44.0, z_base + z_tgt),
            ]
        else:
            pts = [
                (px, -30.0, z_base + pz), (px, +16.0, z_base + pz),
                (px, +34.0, z_base + pz), (px, +44.0, z_base + pz),
                (px - 6.0, +52.0, max(6.0, z_base + pz - 16.0)),
                (px - 8.0, +62.0, max(6.0, z_base + 6.0)),
            ]
        cables.append({"name": f"{mod_key}_PWM_{pi}", "pts": pts, "radius": 1.45, "mat": "pwm", "boot": "blk", "tab": False})

    if mod_key == "head":
        zc_a2 = z_base + 14.5 + 15.0
        zc_sw = z_base + 88.1 + 12.5
        cables.append({
            "name": "Head_Pwr_A2", "radius": 2.05, "mat": "pwr", "boot": "blk", "tab": False,
            "pts": [
                (+60.0, +29.0, zc_a2), (+60.0, +35.0, zc_a2),
                (+72.5, +36.2, zc_a2), (+72.5, +36.2, z_base + 12.0),
                (+72.5, +36.2, z_base + 2.5), (+72.5, +48.0, z_base + 2.5), (+72.5, +68.0, z_base + 3.0),
            ],
        })
        cables.append({
            "name": "Head_Pwr_SW", "radius": 1.40, "mat": "pwr", "boot": "blk", "tab": False,
            "pts": [
                (+36.0, +18.0, z_base + 81.8), (+36.0, +38.0, z_base + 81.8), (+36.0, +52.0, z_base + 81.8),
                (+46.0, +53.0, z_base + 72.0), (+68.0, +52.0, z_base + 36.0),
                (+74.0, +52.0, z_base + 12.0), (+74.0, +72.0, z_base + 5.0),
            ],
        })
        cables.append({
            "name": "Head_Cat6_A2", "radius": 1.50, "mat": "cat6", "boot": "blk", "tab": False,
            "pts": [
                (-4.0, +29.0, zc_a2), (-4.0, +51.0, zc_a2),
                (-14.5, +51.0, zc_sw - 4.0), (-14.5, +51.0, zc_sw),
                (-14.5, +36.0, zc_sw), (-14.5, +27.5, zc_sw),
            ],
        })
        cables.append({
            "name": "Head_Uplink", "radius": 1.60, "mat": "uplink", "boot": "blk", "tab": False,
            "pts": [
                (+33.5, +27.5, zc_sw), (+52.0, +36.0, zc_sw),
                (+67.5, +36.0, zc_sw), (+67.5, +36.0, zc_sw - 26.0),
                (+67.5, +36.0, z_base + 12.0), (+67.5, +36.0, z_base + 2.5),
                (+67.5, +48.0, z_base + 2.5), (+67.5, +68.0, z_base + 3.0),
            ],
        })
        cables.append({
            "name": "Head_NIC_SFP0", "radius": 2.20, "mat": "ring", "boot": "cop", "tab": True,
            "pts": [(-38.0, +29.5, z_base + 51.0), (-44.0, +54.0, z_base + 48.0), (-58.0, +74.0, z_base + 24.0)],
        })
        return cables

    # GB10 bays (Solo / Solo 92 / Duo / Quad): exact stanchion notches + open vertical raceways!
    for bi, zs in enumerate(bays):
        zp = z_base + zs + 17.5
        z_notch = z_base + zs + 10.0
        tx = +68.0 + (bi % 2) * 3.5
        ty = +34.5 + (bi // 2) * 2.8
        if bi == 0:
            p_pts = [
                (+51.0, 0.0, zp), (+51.0, +24.0, zp - 2.0),
                (+55.0, +36.0, z_notch), (tx, ty, z_notch),
                (tx, ty, z_base + 11.0), (+70.5, +50.0, z_base + 8.0), (+72.0, +68.0, z_base + 6.8),
            ]
        else:
            p_pts = [
                (+51.0, 0.0, zp), (+51.0, +24.0, zp - 2.0),
                (+55.0, +36.0, z_notch), (tx, ty, z_notch),
                (tx, ty, z_notch - 16.0), (tx, ty, z_base + 24.0), (tx, ty, z_base + 11.0),
                (+70.5, +50.0, z_base + 8.0), (+72.0, +68.0, z_base + 6.8),
            ]
        cables.append({"name": f"{mod_key}_Pwr_{bi}", "pts": p_pts, "radius": 1.80, "mat": "pwr", "boot": "blk", "tab": False})
        # Cobalt Cat6a strictly inside Center Cat6a Vertical Raceway (X=-5.4..+5.4, Y=+36.2) -> exits horizontally through Bay 0 open RJ45 window!
        lx = -5.4 + bi * 3.6
        z_exit = z_base + bays[0] + 15.0
        if bi == 0:
            c_pts = [
                (-8.0, 0.0, zp), (-8.0, +24.0, zp),
                (lx, +36.2, z_exit), (lx, +54.0, z_exit), (lx, +72.0, z_base + 6.5),
            ]
        else:
            c_pts = [
                (-8.0, 0.0, zp), (-8.0, +24.0, zp),
                (lx, +36.2, zp), (lx, +36.2, z_exit + 6.0),
                (lx, +36.2, z_exit), (lx, +54.0, z_exit), (lx, +72.0, z_base + 6.5),
            ]
        cables.append({"name": f"{mod_key}_Cat6_{bi}", "pts": c_pts, "radius": 1.45, "mat": "cat6", "boot": "blk", "tab": False})

    # 200GbE QSFP28 Twinax DAC links (horizontally clear of Y=+45 gate before curving!)
    if len(bays) == 1:
        zp = z_base + bays[0] + 17.5
        cables.append({
            "name": f"{mod_key}_QSFP0", "radius": 2.75, "mat": "ring", "boot": "cop", "tab": True,
            "pts": [(-32.0, 0.0, zp), (-32.0, +28.0, zp), (-36.0, +48.0, zp), (-44.0, +70.0, z_base + 12.0)],
        })
    else:
        for i in range(len(bays) - 1):
            z_lo = z_base + bays[i] + 17.5
            z_hi = z_base + bays[i + 1] + 17.5
            arc_y = +60.0 + (i % 2) * 4.0
            cables.append({
                "name": f"{mod_key}_QSFP_{i}", "radius": 2.80, "mat": "ring", "boot": "cop", "tab": True,
                "pts": [
                    (-32.0, 0.0, z_lo), (-32.0, +24.0, z_lo), (-32.0, +44.0, z_lo), (-32.0, +56.0, z_lo),
                    (-43.5, arc_y, 0.5 * (z_lo + z_hi)),
                    (-55.0, +56.0, z_hi), (-55.0, +44.0, z_hi), (-55.0, +24.0, z_hi), (-55.0, 0.0, z_hi),
                ],
            })
        if len(bays) == 4:
            cables.append({
                "name": f"{mod_key}_QSFP_Close", "radius": 2.70, "mat": "ring", "boot": "cop", "tab": True,
                "pts": [
                    (-32.0, 0.0, z_base + bays[3] + 17.5), (-32.0, +24.0, z_base + bays[3] + 17.5),
                    (-43.0, +36.2, z_base + bays[3] + 17.5), (-43.0, +36.2, z_base + 165.0),
                    (-43.0, +36.2, z_base + 68.0), (-43.0, +36.2, z_base + bays[0] + 17.5),
                    (-55.0, +24.0, z_base + bays[0] + 17.5), (-55.0, 0.0, z_base + bays[0] + 17.5),
                ],
            })

    if include_nafc1 and mod_key == "quad":
        cables.append({
            "name": "Quad_PWM_12V", "radius": 1.45, "mat": "pwm", "boot": "blk", "tab": False,
            "pts": [
                (-95.0, +44.0, z_base + 99.5), (-95.0, +42.0, z_base + 62.0), (-95.0, +36.2, z_base + 22.0),
                (-95.0, +36.2, z_base + 4.6), (-86.0, +36.2, z_base + 4.6), (-76.0, +36.2, z_base + 4.6),
                (-10.0, +36.2, z_base + 4.6), (+64.0, +36.2, z_base + 4.6), (+70.0, +36.2, z_base + 4.6),
                (+71.5, +46.0, z_base + 5.5), (+72.0, +68.0, z_base + 6.8),
            ],
        })
    return cables


def add_desktop_module_cables(mod_key, mats, pm, parent, z_base=0.0, include_nafc1=False):
    """Places all zero-clip validated cables (+ optional NA-FC1 slide-on clip on Quad) into Blender."""
    mat_map = {
        "pwm": mats["pwm_blk"], "pwr": pm["cbl_pwr"], "cat6": pm["cbl_25g"],
        "ring": pm["cbl_ring"], "uplink": mats["uplink_gry"],
    }
    boot_map = {"blk": pm["boot_blk"], "cop": pm["boot_cop"], None: None}
    for c in get_desktop_module_cables(mod_key, z_base=z_base, include_nafc1=include_nafc1):
        TWR.add_smooth_cable(
            c["name"], c["pts"], c["radius"], mat_map[c["mat"]], parent,
            boot_mat=boot_map[c["boot"]], pull_tab_mat=(pm["pull_tab"] if c["tab"] else None),
        )
    if include_nafc1 and mod_key == "quad":
        clip_m = HR.load_clip("optional/DGX_Stack_Optional_NAFC1_Rear_Clip.stl", -104.0, +30.2, 98.0)
        HR.add_mesh("Quad_NAFC1_Clip", clip_m, mats["clip_slate"], (0.0, 0.0, z_base)).parent = parent
        TWR.mk_box("Quad_NAFC1_Body", -101.2, +32.4, z_base + 100.6, 13.5, 24.5, 47.5, pm["boot_blk"], parent, bevel_mm=0.8)
        TWR.mk_cyl_axis("Quad_NAFC1_Dial", -101.2, +44.6, z_base + 124.3, 8.5, 8.0, "X", mats["noctua_brn"], parent, verts=28)
        TWR.mk_box("Quad_NAFC1_LED", -95.5, +56.8, z_base + 138.0, 2.0, 2.0, 2.0, mats["led_green"], parent)


def place_desktop_fit_unit(tag, mod_key, mats, pm, loc_mm=(0, 0, 3.2), rot_z_deg=214.0,
                           exploded=False, with_wires=True, with_nafc1=False):
    """Places any Desktop module either ASSEMBLED (with routed wires!) or EXPLODED (showing rigid drop-in +5mm/+45mm Rear Gate L-hooks & M4 hardware!)."""
    mod = load_desktop_module(mod_key)
    sp = mod["spec"]
    root = bpy.data.objects.new(f"Fit_{tag}", None)
    bpy.context.scene.collection.objects.link(root)
    root.location = (loc_mm[0] * MM, loc_mm[1] * MM, loc_mm[2] * MM)
    root.rotation_euler = (0.0, 0.0, math.radians(rot_z_deg))
    ox, oy = +32.0, +88.0
    mloc = bpy.data.objects.new(f"Fit_{tag}_Loc", None)
    bpy.context.scene.collection.objects.link(mloc)
    mloc.location = (ox * MM, oy * MM, 0.0)
    mloc.parent = root

    # Body
    HR.add_mesh(f"{tag}_Body", mod["body"], mats["body"], (0, 0, 0)).parent = mloc

    if not exploded:
        # Assembled unit: seated Retainer, 40 PPI foam, Bezel, M4 screws, Fans, Rigid Drop-In Orange Rear Gate, Devices & Wires!
        HR.add_mesh(f"{tag}_Ret",   mod["retainer"], mats["orange"], (0, 0, 0)).parent = mloc
        HR.add_mesh(f"{tag}_Bezel", mod["bezel"],    mats["bezel"],  (0, 0, 0)).parent = mloc
        HR.add_mesh(f"{tag}_Gate",  mod["gate"],     mats["orange"], (0, 0, 0)).parent = mloc
        if mod["tray"] is not None:
            HR.add_mesh(f"{tag}_Tray", mod["tray"], mats["orange"], (0, 0, 0)).parent = mloc
        TWR.mk_box(f"{tag}_Foam", -159.0, -125.0 - 0.5 * sp["foam_w"], 6.0, 6.5, sp["foam_w"], sp["foam_h"], mats["foam_40ppi"], mloc)
        for fi, (fy, fz, fsz, fdp) in enumerate(sp["fans"]):
            add_pc_fan_x(f"{tag}_Fan{fi}", -135.0, fy, fz, fsz, fdp, mats, mloc, is_noctua=(fsz in (92.0, 140.0)))
        for bi, (by, bz) in enumerate(sp["fan_bolts"] + sp["rear_bolts"]):
            TWR.add_m4_bolt_x(f"{tag}_M4_{bi}", -162.8, by, bz, 0.0, mats, mloc, "+X")
        if mod_key == "head":
            add_desktop_msa2_and_switch(f"{tag}_HW", 0.0, mats, pm, mloc)
        else:
            for bi, zs in enumerate(sp["bays"]):
                add_desktop_gb10(f"{tag}_GB{bi}", zs, mats, pm, mloc)
        if with_wires:
            add_desktop_module_cables(mod_key, mats, pm, mloc, z_base=0.0, include_nafc1=with_nafc1)
    else:
        # EXPLODED FIT VIEW:
        #  - Rigid Drop-In Signal-Orange Rear Gate lifted +5.0 mm UP and pulled +56 mm REARWARD so the rigid 45-deg L-hooks & keyhole pockets are unmistakable!
        #  - Devices slid +28 mm rearward out of bays (or MS-A2 + Switch + Orange Tray neatly stepped out!)
        #  - Side Fan(s) (-52 mm), Signal-Orange Retainer (-108 mm), 40 PPI Foam (-150 mm), Bezel (-194 mm), M4 bolts (-235 mm) + silver steel M4 hex nuts hovering outside slots!
        HR.add_mesh(f"{tag}_GateExp", mod["gate"], mats["orange"], (0.0, +58.0, +5.0)).parent = mloc
        if mod["tray"] is not None:
            HR.add_mesh(f"{tag}_TrayExp", mod["tray"], mats["orange"], (0.0, +48.0, 0.0)).parent = mloc
        for fi, (fy, fz, fsz, fdp) in enumerate(sp["fans"]):
            add_pc_fan_x(f"{tag}_Fan{fi}", -135.0 - 52.0, fy, fz, fsz, fdp, mats, mloc, is_noctua=(fsz in (92.0, 140.0)))
        HR.add_mesh(f"{tag}_RetExp",   mod["retainer"], mats["orange"], (-108.0, 0.0, 0.0)).parent = mloc
        TWR.mk_box(f"{tag}_FoamExp", -159.0 - 150.0, -125.0 - 0.5 * sp["foam_w"], 6.0, 6.5, sp["foam_w"], sp["foam_h"], mats["foam_40ppi"], mloc)
        HR.add_mesh(f"{tag}_BezelExp", mod["bezel"],    mats["bezel"],  (-196.0, 0.0, 0.0)).parent = mloc
        for bi, (by, bz) in enumerate(sp["fan_bolts"]):
            TWR.add_m4_bolt_x(f"{tag}_FB_{bi}", -162.8 - 236.0, by, bz, 48.0, mats, mloc, "+X")
            TWR.add_m4_hex_nut(f"{tag}_FN_{bi}", -118.0 - 16.0, by, bz, "X", mats, mloc)
        for bi, (by, bz) in enumerate(sp["rear_bolts"]):
            TWR.add_m4_bolt_x(f"{tag}_RB_{bi}", -162.8 - 232.0, by, bz, 25.0, mats, mloc, "+X")
            TWR.add_m4_hex_nut(f"{tag}_RN_{bi}", -144.0 - 16.0, by, bz, "X", mats, mloc)
        if mod_key == "head":
            add_desktop_msa2_and_switch(f"{tag}_HW", 0.0, mats, pm, mloc, dy_a2=+24.0, dy_sw=+54.0)
        else:
            for bi, zs in enumerate(sp["bays"]):
                add_desktop_gb10(f"{tag}_GB{bi}", zs, mats, pm, mloc, dy_slide=+24.0)
        if with_nafc1 and mod_key == "quad":
            # Show optional slide-on NA-FC1 Rear Clip hovering +22 mm UP along its zero-flex vertical slide-on axis!
            clip_m = HR.load_clip("optional/DGX_Stack_Optional_NAFC1_Rear_Clip.stl", -104.0, +30.2, 98.0)
            HR.add_mesh(f"{tag}_ClipExp", clip_m, mats["clip_slate"], (0.0, +58.0, +36.0)).parent = mloc
            TWR.mk_box(f"{tag}_NC_Exp", -101.2, +90.4, 136.6, 13.5, 24.5, 47.5, pm["boot_blk"], mloc, bevel_mm=0.8)
            TWR.mk_cyl_axis(f"{tag}_NCD_Exp", -101.2, +102.6, 160.3, 8.5, 8.0, "X", mats["noctua_brn"], mloc, verts=24)

    return root


# =============================================================================
# 12-PLATE FIT-TEST RENDERER
# =============================================================================

def render_fit_plate(plate_key: str, samples: int, res: tuple, backend: str = "OPTIX"):
    sc, cam_o, cam_d, pm = init_tech_studio(samples=samples, res=res, backend=backend)
    mats = make_fit_mats()

    if plate_key == "FIT_01":
        # Solo 80mm assembled rear-left 3/4: BOTH narrow 6.2x6.4mm PWM groove + rigid Orange Gate (left) AND louvered intake bezel (right)!
        place_desktop_fit_unit("Solo80_Asm", "solo", mats, pm, loc_mm=(0, 0, 3.2), rot_z_deg=142.0, exploded=False, with_wires=True)
        shoot_jpeg(sc, cam_o, cam_d, plate_key, (+0.12, -0.84, 0.30), (0.0, 0.0, 0.052), lens_mm=66.0)

    elif plate_key == "FIT_02":
        # Solo 80mm exploded: Rigid Drop-In Orange Gate lifted +5mm & pulled +58mm (left) + Fan/Retainer/Foam/Bezel/M4 hardware (right)!
        place_desktop_fit_unit("Solo80_Exp", "solo", mats, pm, loc_mm=(-35, 0, 3.2), rot_z_deg=134.0, exploded=True, with_wires=False)
        shoot_jpeg(sc, cam_o, cam_d, plate_key, (+0.12, -1.16, 0.44), (+0.02, -0.02, 0.052), lens_mm=60.0)

    elif plate_key == "FIT_03":
        # Solo 92mm assembled rear-left 3/4 with Noctua NF-A9, narrow PWM groove, rigid drop-in Orange Gate & cables
        place_desktop_fit_unit("Solo92_Asm", "solo_92mm", mats, pm, loc_mm=(0, 0, 3.2), rot_z_deg=142.0, exploded=False, with_wires=True)
        shoot_jpeg(sc, cam_o, cam_d, plate_key, (+0.12, -0.86, 0.32), (0.0, 0.0, 0.058), lens_mm=66.0)

    elif plate_key == "FIT_04":
        # Solo 92mm exploded showing Noctua NF-A9, narrow PWM groove, rigid drop-in Rear Gate lifted +5mm & M4 nuts/bolts
        place_desktop_fit_unit("Solo92_Exp", "solo_92mm", mats, pm, loc_mm=(-35, 0, 3.2), rot_z_deg=134.0, exploded=True, with_wires=False)
        shoot_jpeg(sc, cam_o, cam_d, plate_key, (+0.12, -1.18, 0.46), (+0.02, -0.02, 0.058), lens_mm=60.0)

    elif plate_key == "FIT_05":
        # Duo assembled rear-left 3/4 with 2x GB10, 140mm Noctua NF-A14 G2, rigid drop-in Rear Gate, narrow PWM & zero-clip cables
        place_desktop_fit_unit("Duo_Asm", "duo", mats, pm, loc_mm=(0, 0, 3.2), rot_z_deg=142.0, exploded=False, with_wires=True)
        shoot_jpeg(sc, cam_o, cam_d, plate_key, (+0.14, -0.96, 0.36), (0.0, 0.0, 0.080), lens_mm=64.0)

    elif plate_key == "FIT_06":
        # Duo exploded showing 140mm NF-A14 G2, 2x GB10, rigid drop-in Rear Gate +5mm/+58mm & M4 nuts/bolts
        place_desktop_fit_unit("Duo_Exp", "duo", mats, pm, loc_mm=(-35, 0, 3.2), rot_z_deg=134.0, exploded=True, with_wires=False)
        shoot_jpeg(sc, cam_o, cam_d, plate_key, (+0.14, -1.26, 0.48), (+0.02, -0.02, 0.080), lens_mm=58.0)

    elif plate_key == "FIT_07":
        # Quad assembled rear-left 3/4: 4x GB10, 2x T30, 2x narrow PWM leads -> slide-on NA-FC1 Clip, closed QSFP28 ring & all cables!
        place_desktop_fit_unit("Quad_Asm", "quad", mats, pm, loc_mm=(0, 0, 3.2), rot_z_deg=144.0, exploded=False, with_wires=True, with_nafc1=True)
        shoot_jpeg(sc, cam_o, cam_d, plate_key, (+0.18, -1.16, 0.44), (0.0, 0.0, 0.130), lens_mm=62.0)

    elif plate_key == "FIT_08":
        # Quad exploded: 2x T30, 4x GB10, rigid drop-in Rear Gate +5mm/+58mm, hovering slide-on NA-FC1 Clip & M4 nuts/bolts!
        place_desktop_fit_unit("Quad_Exp", "quad", mats, pm, loc_mm=(-35, 0, 3.2), rot_z_deg=136.0, exploded=True, with_wires=False, with_nafc1=True)
        shoot_jpeg(sc, cam_o, cam_d, plate_key, (+0.16, -1.42, 0.56), (+0.02, -0.02, 0.132), lens_mm=56.0)

    elif plate_key == "FIT_09":
        # MS-A2 + PCIe NIC + TL-SG108 Head-Unit assembled rear-left 3/4: Signal-Orange Tray, rigid drop-in Gate, narrow PWM & all cables!
        place_desktop_fit_unit("Head_Asm", "head", mats, pm, loc_mm=(0, 0, 3.2), rot_z_deg=142.0, exploded=False, with_wires=True)
        shoot_jpeg(sc, cam_o, cam_d, plate_key, (+0.14, -0.98, 0.36), (0.0, 0.0, 0.080), lens_mm=64.0)

    elif plate_key == "FIT_10":
        # MS-A2 + Switch Head-Unit exploded: MS-A2+PCIe NIC, Switch + Orange Tray, T30, rigid drop-in Gate & M4 nuts/bolts!
        place_desktop_fit_unit("Head_Exp", "head", mats, pm, loc_mm=(-35, 0, 3.2), rot_z_deg=134.0, exploded=True, with_wires=False)
        shoot_jpeg(sc, cam_o, cam_d, plate_key, (+0.14, -1.30, 0.50), (+0.02, -0.02, 0.080), lens_mm=58.0)

    elif plate_key == "FIT_11":
        # Seamless bright studio infinity cyclorama wall (100% bright studio sweep, ZERO grey horizon band!)
        m_cyc = bpy.data.materials.new("TechStudioCyclorama")
        m_cyc.use_nodes = True
        cnt = m_cyc.node_tree
        cbsdf = cnt.nodes.get("Principled BSDF")
        cbsdf.inputs["Base Color"].default_value = (0.86, 0.88, 0.91, 1.0)
        cbsdf.inputs["Roughness"].default_value = 0.78
        cbsdf.inputs["Specular IOR Level"].default_value = 0.08

        bm = bmesh.new()
        w_half = 8.0
        y_start, rad, z_top_wall = 1.15, 0.85, 4.20
        profile = []
        n_arc = 20
        for i in range(n_arc + 1):
            ang = i * (0.5 * math.pi / n_arc)
            profile.append((y_start + rad * math.sin(ang), rad * (1.0 - math.cos(ang))))
        profile.append((y_start + rad, z_top_wall))
        rows = []
        for py, pz in profile:
            v_l = bm.verts.new((-w_half, py, pz))
            v_r = bm.verts.new((+w_half, py, pz))
            rows.append((v_l, v_r))
        for i in range(len(rows) - 1):
            bm.faces.new((rows[i][0], rows[i][1], rows[i + 1][1], rows[i + 1][0]))
        cyc_mesh = bpy.data.meshes.new("TechCyclorama")
        bm.to_mesh(cyc_mesh)
        bm.free()
        for p in cyc_mesh.polygons:
            p.use_smooth = True
        cyc_obj = bpy.data.objects.new("TechCyclorama", cyc_mesh)
        sc.collection.objects.link(cyc_obj)
        cyc_obj.data.materials.append(m_cyc)

        # Dedicated soft backdrop wash light so the infinity sweep stays evenly bright & pure!
        ld_sw = bpy.data.lights.new("Tech_SweepWash", type="AREA")
        ld_sw.shape = "RECTANGLE"; ld_sw.size = 4.2; ld_sw.size_y = 1.8
        ld_sw.energy = 260.0; ld_sw.color = (0.98, 0.99, 1.00)
        lo_sw = bpy.data.objects.new("Tech_SweepWash", ld_sw)
        sc.collection.objects.link(lo_sw)
        lo_sw.location = Vector((0.0, -0.35, 1.75))
        lo_sw.rotation_euler = (Vector((0.0, 1.85, 0.95)) - lo_sw.location).to_track_quat("-Z", "Y").to_euler()

        # Side-by-side stacking fit comparison:
        #   Left  (Solo 92 + Head): FLUSH SEATED (0.0 mm gap -> crisp architectural shadow-seam!)
        #   Center(Duo + Head):     FLUSH SEATED (0.0 mm gap -> crisp architectural shadow-seam!)
        #   Right (Quad + Head):    INTENTIONAL +28.0 mm exploded-interlock lift with signal-orange
        #                           45-deg pyramidal foot highlight caps & alignment guide ticks!
        configs = [
            ("S92_Hd", ["solo_92mm", "head"], -355.0,  0.0),
            ("Duo_Hd", ["duo",       "head"],    0.0,  0.0),
            ("Qd_Hd",  ["quad",      "head"], +355.0, 28.0),
        ]
        stack_pins_xy = [(-98.0, -192.0), (+72.0, -192.0), (+72.0, +18.0), (-79.5, +18.0)]
        for tag, mks, x_pos, head_gap in configs:
            z_cur = 3.2
            for mi, mk in enumerate(mks):
                gap = head_gap if mi == 1 else 0.0
                unit_root = place_desktop_fit_unit(
                    f"{tag}_{mi}", mk, mats, pm, loc_mm=(x_pos, 0.0, z_cur + gap),
                    rot_z_deg=32.0, exploded=False, with_wires=False,
                )
                if mi == 1 and head_gap > 0.0:
                    # Highlight the 4x 45-deg pyramidal interlock feet + subtle dashed alignment guides!
                    mloc = unit_root.children[0]
                    for pi, (px, py) in enumerate(stack_pins_xy):
                        # Crisp signal-orange 45-deg pyramidal foot highlight shell matching the real foot geometry
                        bm_p = bmesh.new()
                        r_top, r_bot, fh = 3.3, 0.55, 3.25
                        vt = [
                            bm_p.verts.new(((px - r_top) * MM, (py - r_top) * MM, +0.1 * MM)),
                            bm_p.verts.new(((px + r_top) * MM, (py - r_top) * MM, +0.1 * MM)),
                            bm_p.verts.new(((px + r_top) * MM, (py + r_top) * MM, +0.1 * MM)),
                            bm_p.verts.new(((px - r_top) * MM, (py + r_top) * MM, +0.1 * MM)),
                        ]
                        vb = [
                            bm_p.verts.new(((px - r_bot) * MM, (py - r_bot) * MM, -fh * MM)),
                            bm_p.verts.new(((px + r_bot) * MM, (py - r_bot) * MM, -fh * MM)),
                            bm_p.verts.new(((px + r_bot) * MM, (py + r_bot) * MM, -fh * MM)),
                            bm_p.verts.new(((px - r_bot) * MM, (py + r_bot) * MM, -fh * MM)),
                        ]
                        bm_p.faces.new((vt[0], vt[1], vt[2], vt[3]))
                        bm_p.faces.new((vb[3], vb[2], vb[1], vb[0]))
                        for k in range(4):
                            kn = (k + 1) % 4
                            bm_p.faces.new((vt[k], vb[k], vb[kn], vt[kn]))
                        pm_m = bpy.data.meshes.new(f"{tag}_PyrFoot_{pi}")
                        bm_p.to_mesh(pm_m); bm_p.free()
                        po = bpy.data.objects.new(f"{tag}_PyrFoot_{pi}", pm_m)
                        sc.collection.objects.link(po)
                        po.data.materials.append(mats["orange"])
                        po.parent = mloc
                        # Subtle dashed orange drop-axis ticks from foot tip down into Quad's top socket
                        for ti, tz in enumerate((-7.5, -14.5, -21.5)):
                            TWR.mk_cyl_axis(f"{tag}_Align_{pi}_{ti}", px, py, tz, 0.75, 4.0, "Z", mats["orange"], mloc, verts=12)
                z_cur += MOD_SPECS[mk]["z_top"]
        shoot_jpeg(sc, cam_o, cam_d, plate_key, (-0.10, -2.02, 0.68), (0.0, 0.0, 0.19), lens_mm=58.0)

    elif plate_key == "FIT_12":
        # 12U Tower GB10 2U + MS-A2 (w/ PCIe NIC) 2U technical exploded fit side-by-side in bright studio!
        stls = TWR.load_all_tower_stls()
        twr_mats = {
            "body":       mats["body"],
            "plate":      mats["bezel"],
            "lockbar":    mats["orange"],
            "orange_x":   mats["orange"],
            "orange_y":   mats["orange"],
            "spark_gold": mats["spark_gold"],
            "spark_trim": mats["spark_trim"],
            "msa2_gun":   mats["msa2_gun"],
            "msa2_trim":  mats["msa2_trim"],
            "fan_frame":  mats["fan_frame"],
            "fan_blade":  mats["fan_blade"],
            "bolt_blk":   mats["bolt_blk"],
            "bolt_hex":   mats["bolt_hex"],
            "nut_steel":  mats["nut_steel"],
            "nic_steel":  mats["nic_steel"],
            "nic_pcb":    mats["nic_pcb"],
            "nic_copper": mats["nic_copper"],
            "rubber":     mats["rubber"],
            "led_green":  mats["led_green"],
            "led_amber":  mats["led_amber"],
            "led_white":  mats["led_white"],
        }

        # LEFT: 2U Tower GB10 Exploded Fit
        r_gb = bpy.data.objects.new("Fit12_GB10", None); sc.collection.objects.link(r_gb)
        r_gb.location = (-235.0 * MM, 0.0, 0.0); r_gb.rotation_euler = (0.0, 0.0, math.radians(34.0))
        gl = bpy.data.objects.new("Fit12_GB10_Loc", None); sc.collection.objects.link(gl)
        gl.location = (-127.0 * MM, -108.0 * MM, 0.0); gl.parent = r_gb
        HR.add_mesh("F12_GB_Body", stls["gb10_body"], twr_mats["body"],     (0, 0, 0)).parent = gl
        TWR.add_detailed_gb10("F12_GB_HW", 0.0, twr_mats, pm, gl, dy_slide=+46.0, add_ports=True)
        for fi, fx in enumerate(TWR.FAN_XS):
            TWR.add_arctic_p8_fan(f"F12_GB_P8_{fi}", fx, -56.0, TWR.FAN_Z, twr_mats, gl, include_frame=True)
        HR.add_mesh("F12_GB_FP",   stls["front_lp"],  twr_mats["plate"],    (0, -118.0, 0)).parent = gl
        HR.add_mesh("F12_GB_Lock", stls["gb10_lock"], twr_mats["lockbar"],  (0, +115.0, 0)).parent = gl
        HR.add_mesh("F12_GB_BrkL", stls["brk_l"],     twr_mats["orange_x"], (-44.0, 0, 0)).parent = gl
        HR.add_mesh("F12_GB_BrkR", stls["brk_r"],     twr_mats["orange_x"], (+44.0, 0, 0)).parent = gl
        for ci, (cx, cz) in enumerate(TWR.CLAMP_PTS_6):
            TWR.add_m4_bolt_y(f"F12_GCB_{ci}", cx, -148.0, cz, 16.0, twr_mats, gl, "+Y")
            TWR.add_m4_hex_nut(f"F12_GCN_{ci}", 18.0 if cx < 127.0 else 236.0, 12.2, cz, "Y", twr_mats, gl)
        for bi, by in enumerate(TWR.REAR_BRACKET_YS):
            TWR.add_m4_bolt_x(f"F12_GSBL_{bi}", -36.0, by, TWR.REAR_BRACKET_Z, 16.0, twr_mats, gl, "+X")
            TWR.add_m4_bolt_x(f"F12_GSBR_{bi}", 290.0, by, TWR.REAR_BRACKET_Z, 16.0, twr_mats, gl, "-X")

        # RIGHT: 2U Tower MS-A2 + PCIe x16 Dual-SFP28 NIC Exploded Fit
        r_a2 = bpy.data.objects.new("Fit12_MSA2", None); sc.collection.objects.link(r_a2)
        r_a2.location = (+235.0 * MM, 0.0, 0.0); r_a2.rotation_euler = (0.0, 0.0, math.radians(212.0))
        al = bpy.data.objects.new("Fit12_MSA2_Loc", None); sc.collection.objects.link(al)
        al.location = (-127.0 * MM, -115.0 * MM, 0.0); al.parent = r_a2
        HR.add_mesh("F12_A2_Body", stls["msa2_body"], twr_mats["body"],     (0, 0, 0)).parent = al
        TWR.add_detailed_msa2_with_pcie_nic("F12_A2_HW", 0.0, twr_mats, pm, al, dy_slide=+76.0, add_ports=True)
        for fi, fx in enumerate(TWR.FAN_XS):
            TWR.add_arctic_p8_fan(f"F12_A2_P8_{fi}", fx, -52.0, TWR.FAN_Z, twr_mats, al, include_frame=True)
        HR.add_mesh("F12_A2_FP",   stls["front_lp"],  twr_mats["plate"],    (0, -108.0, 0)).parent = al
        HR.add_mesh("F12_A2_Lock", stls["msa2_lock"], twr_mats["lockbar"],  (0, +114.0, 0)).parent = al
        HR.add_mesh("F12_A2_BrkL", stls["brk_l"],     twr_mats["orange_x"], (-42.0, 0, 0)).parent = al
        HR.add_mesh("F12_A2_BrkR", stls["brk_r"],     twr_mats["orange_x"], (+42.0, 0, 0)).parent = al
        for bi, (by, x_nl, x_nr) in enumerate([(TWR.REAR_BRACKET_YS[0], 36.2, 217.8), (TWR.REAR_BRACKET_YS[1], 31.8, 222.2)]):
            TWR.add_m4_bolt_x(f"F12_ASBL_{bi}", -34.0, by, TWR.REAR_BRACKET_Z, 16.0, twr_mats, al, "+X")
            TWR.add_m4_bolt_x(f"F12_ASBR_{bi}", 288.0, by, TWR.REAR_BRACKET_Z, 16.0, twr_mats, al, "-X")
            TWR.add_m4_hex_nut(f"F12_ASNL_{bi}", x_nl, by + 20.0, TWR.REAR_BRACKET_Z, "X", twr_mats, al)
            TWR.add_m4_hex_nut(f"F12_ASNR_{bi}", x_nr, by + 20.0, TWR.REAR_BRACKET_Z, "X", twr_mats, al)

        shoot_jpeg(sc, cam_o, cam_d, plate_key, (0.0, -1.78, 0.68), (0.0, 0.0, 0.055), lens_mm=58.0)


def resolve_plate_key(raw: str) -> str:
    s = raw.strip()
    if s.upper() in PLATE_SPECS:
        return s.upper()
    for k, (_, fn) in PLATE_SPECS.items():
        if s == fn or s == os.path.splitext(fn)[0] or s.lower() in fn.lower():
            return k
    raise SystemExit(f"Unknown plate '{raw}'. Expected one of {list(PLATE_SPECS.keys())}")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--plate", default=None)
    ap.add_argument("--plates", default=None, help="Comma-separated list e.g. FIT_01,FIT_02")
    ap.add_argument("--samples", type=int, default=80)
    ap.add_argument("--res", default="1920x1080")
    ap.add_argument("--backend", default="OPTIX", choices=["OPTIX", "CUDA"])
    args = ap.parse_args(argv)

    raw_list = []
    if args.plates:
        raw_list.extend([x for x in args.plates.split(",") if x.strip()])
    if args.plate:
        raw_list.append(args.plate)
    if not raw_list:
        raw_list = list(PLATE_SPECS.keys())

    rw, rh = [int(x) for x in args.res.split("x")]
    for rp in raw_list:
        pk = resolve_plate_key(rp)
        # Use CUDA for multi-unit FIT_11 / FIT_12 to guarantee 100% BVH stability on GB10
        b = "CUDA" if pk in ("FIT_11", "FIT_12") else args.backend
        render_fit_plate(pk, args.samples, (rw, rh), backend=b)


if __name__ == "__main__":
    main()
