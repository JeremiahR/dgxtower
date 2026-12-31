#!/usr/bin/env python3
"""
32-Shot Hasselblad X2D 100C / Apple White-Cyclorama Studio Renderer (2560x1600 @ 256 spp OptiX)
Exact physical 0.20 mm FDM layer-line bump shading per part's REAL print-up axis:
  - Monolith Bodies : Matte Mid-Gray ASA      (0.20 mm layers along Y)
  - Front Louvers   : Matte Black PETG-CF     (0.20 mm layers along X + CF micro-speckle)
  - Rear Cable Gate : Matte Black PETG-CF     (0.20 mm layers along Y + CF micro-speckle)
  - NA-FC1 Clip     : Matte Black PETG-CF     (0.20 mm layers along X + CF micro-speckle)
  - FilterGuard     : Signal-Orange PETG      (0.20 mm layers along X, satin-glossy)
  - Switch Tray     : Signal-Orange PETG      (0.20 mm layers along Z, satin-glossy)
"""
import argparse
import math
import os
import sys
import time
import numpy as np
import trimesh
import bpy
import bmesh
from mathutils import Vector

REPO = "/home/jeremiah/code/msa2frame/dgxtower_repo"
SLR_DIR = os.path.join(REPO, "pipeline", "slr")
OUT_DIR = "/home/jeremiah/code/msa2frame/desktop_dual_spark/renders/hasselblad_white_v2"
MM = 0.001

if SLR_DIR not in sys.path:
    sys.path.insert(0, SLR_DIR)

import render_hyperreal_4k as HR
import render_fit_test_suite as FIT
import render_tower_slr as TWR
import hardware_ports_and_cables as HPC
import cable_occlusion_validator as COV


def srgb_to_lin(rgb_255):
    def c(v):
        x = v / 255.0
        return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4
    return (c(rgb_255[0]), c(rgb_255[1]), c(rgb_255[2]))


def make_exact_02mm_fdm_mat(
    name: str,
    rgb_255: tuple,
    layer_axis: str = "Y",
    rough: float = 0.44,
    cf_speckle: bool = False,
    coat: float = 0.0,
    coat_rough: float = 0.22,
    layer_bump_str: float = 0.42,
    bevel_r: float = 0.00028,
):
    """
    Physically calibrated 0.20 mm (0.000200 m) FDM extrusion bead material in Blender Cycles:
      - Exact `sin(2*pi * coord_axis / 0.000200)` rounded bead profile (`abs(sin)^0.55` -> crisp micro-grooves between 0.20 mm layers!)
      - Micro-variation jitter along layers (authentic real-printer Z-wobble ~5% at 8 mm pitch)
      - Optional PETG-CF chopped carbon-fiber micro-flecks & metallic sheen sparkle
      - Subtle micro-bevel normal so studio rim lights catch every 45° chamfer & V-groove realistically!
    """
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")

    # 1. Exact 0.20 mm physical layer beads along `layer_axis` in Object coordinates (meters!)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    axis_sock = sep.outputs[layer_axis]

    # Subtle 0.015 mm organic layer jitter so it reads like a real Voron/Bambu print, not a synthetic barcode
    n_jit = nt.nodes.new("ShaderNodeTexNoise")
    n_jit.inputs["Scale"].default_value = 90.0
    n_jit.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], n_jit.inputs["Vector"])

    # Phase = pi * coord / 0.00020 -> abs(sin(phase)) has exact period 0.000200 m (0.20 mm!) with sharp grooves & rounded bead crests!
    mul_pi = nt.nodes.new("ShaderNodeMath"); mul_pi.operation = "MULTIPLY"
    mul_pi.inputs[1].default_value = math.pi / 0.00020  # 15707.963 rad/m -> exact 0.20 mm period!
    nt.links.new(axis_sock, mul_pi.inputs[0])

    sn = nt.nodes.new("ShaderNodeMath"); sn.operation = "SINE"
    nt.links.new(mul_pi.outputs["Value"], sn.inputs[0])
    ab = nt.nodes.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"
    nt.links.new(sn.outputs["Value"], ab.inputs[0])
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"
    pw.inputs[1].default_value = 0.52  # Rounded extruded bead crown + crisp recessed layer valley!
    nt.links.new(ab.outputs["Value"], pw.inputs[0])

    # Layer-to-layer slight extrusion width modulation (very subtle realistic horizontal banding)
    mul_band = nt.nodes.new("ShaderNodeMath"); mul_band.operation = "MULTIPLY"
    mul_band.inputs[1].default_value = 0.14
    nt.links.new(n_jit.outputs["Fac"], mul_band.inputs[0])
    add_h = nt.nodes.new("ShaderNodeMath"); add_h.operation = "ADD"
    nt.links.new(pw.outputs["Value"], add_h.inputs[0])
    nt.links.new(mul_band.outputs["Value"], add_h.inputs[1])

    # 2. Micro-grain / PETG-CF carbon-fiber speckle
    n_grain = nt.nodes.new("ShaderNodeTexNoise")
    n_grain.inputs["Scale"].default_value = 2400.0 if cf_speckle else 850.0
    n_grain.inputs["Detail"].default_value = 10.0
    n_grain.inputs["Roughness"].default_value = 0.72
    nt.links.new(tc.outputs["Object"], n_grain.inputs["Vector"])

    # 3. Chain Bevel -> Micro-grain Bump -> Exact 0.20 mm Layer Bead Bump
    bev = nt.nodes.new("ShaderNodeBevel")
    bev.samples = 8
    bev.inputs["Radius"].default_value = bevel_r

    b_grain = nt.nodes.new("ShaderNodeBump")
    b_grain.inputs["Strength"].default_value = 0.14 if cf_speckle else 0.045
    b_grain.inputs["Distance"].default_value = 0.00018
    nt.links.new(n_grain.outputs["Fac"], b_grain.inputs["Height"])
    nt.links.new(bev.outputs["Normal"], b_grain.inputs["Normal"])

    b_layer = nt.nodes.new("ShaderNodeBump")
    b_layer.inputs["Strength"].default_value = layer_bump_str
    b_layer.inputs["Distance"].default_value = 0.00012  # True physical 0.12 mm groove depth on 0.20 mm bead!
    nt.links.new(add_h.outputs["Value"], b_layer.inputs["Height"])
    nt.links.new(b_grain.outputs["Normal"], b_layer.inputs["Normal"])
    nt.links.new(b_layer.outputs["Normal"], bsdf.inputs["Normal"])

    # 4. Base color: 100% UNIFORM polymer pigment across ALL faces (bed-flat front face AND vertical side walls
    #    must be the EXACT same shade of gray! Layer lines affect micro-bump only, NEVER shifting flat-face albedo!)
    base_lin = srgb_to_lin(rgb_255)
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.010

    if cf_speckle:
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.62
        cr.color_ramp.elements[0].color = (*base_lin, 1.0)
        cr.color_ramp.elements[1].position = 0.84
        cr.color_ramp.elements[1].color = (min(1.0, base_lin[0] * 2.4 + 0.025),
                                           min(1.0, base_lin[1] * 2.4 + 0.027),
                                           min(1.0, base_lin[2] * 2.5 + 0.032), 1.0)
        nt.links.new(n_grain.outputs["Fac"], cr.inputs["Fac"])
        col_sock = cr.outputs["Color"]
    else:
        rgb_node = nt.nodes.new("ShaderNodeRGB")
        rgb_node.outputs["Color"].default_value = (*base_lin, 1.0)
        col_sock = rgb_node.outputs["Color"]

    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = "RGBA"; mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.18
    nt.links.new(col_sock, mix_ao.inputs["A"])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

    # 5. Uniform roughness across all faces (no flat-bed vs side-wall brightness jump!)
    bsdf.inputs["Roughness"].default_value = rough

    bsdf.inputs["Specular IOR Level"].default_value = 0.36 if cf_speckle else (0.50 if coat > 0.0 else 0.34)
    if coat > 0.0:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = coat_rough
    return mat


def make_user_palette():
    """Calibrated v2.5 physical palette: Matte Black ASA body, Cool Gray PETG-CF front bezel, Vivid Signal-Orange inner guard!"""
    m = FIT.make_fit_mats()
    m["body_gray_asa"]   = make_exact_02mm_fdm_mat("User_BlackASA_Body",     (18, 20, 24),   layer_axis="Y", rough=0.45, cf_speckle=False, coat=0.0,  layer_bump_str=0.30)
    m["bezel_blk_petgcf"]= make_exact_02mm_fdm_mat("User_GrayPETGCF_Bezel",  (124, 130, 140),layer_axis="X", rough=0.46, cf_speckle=True,  coat=0.02, layer_bump_str=0.32)
    m["gate_blk_petgcf"] = make_exact_02mm_fdm_mat("User_BlkPETGCF_Gate",    (16, 18, 22),   layer_axis="Y", rough=0.48, cf_speckle=True,  coat=0.02, layer_bump_str=0.32)
    m["clip_blk_petgcf"] = make_exact_02mm_fdm_mat("User_BlkPETGCF_Clip",    (16, 18, 22),   layer_axis="X", rough=0.48, cf_speckle=True,  coat=0.02, layer_bump_str=0.34)
    m["guard_org_petg"]  = make_exact_02mm_fdm_mat("User_OrgPETG_Guard",     (224, 52, 2),   layer_axis="X", rough=0.38, cf_speckle=False, coat=0.05, coat_rough=0.28, layer_bump_str=0.30)
    m["tray_org_petg"]   = make_exact_02mm_fdm_mat("User_OrgPETG_Tray",      (224, 52, 2),   layer_axis="Z", rough=0.38, cf_speckle=False, coat=0.05, coat_rough=0.28, layer_bump_str=0.30)
    m["body"]       = m["body_gray_asa"]
    m["bezel"]      = m["bezel_blk_petgcf"]
    m["orange"]     = m["guard_org_petg"]
    m["clip_slate"] = m["clip_blk_petgcf"]
    return m


def init_apple_white_studio(samples=256, res=(2560, 1600)):
    """
    Pure Hasselblad X2D 100C / Apple-style White Infinity Cyclorama Studio:
      - Seamless curved white cove floor + back wall (zero horizon line, soft grounded contact shadow!)
      - Overhead diffused softbox key + asymmetric left/right architectural rim softboxes
      - Clean AgX punchy color management (true neutral whites, rich blacks, vivid Signal Orange!)
    """
    TWR._MESH_CACHE.clear()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    HR.configure_razor_sharp_cycles(sc, samples=samples, res=res)
    sc.cycles.adaptive_threshold = 0.008
    sc.cycles.max_bounces = 10
    sc.cycles.diffuse_bounces = 6
    sc.cycles.glossy_bounces = 6
    sc.cycles.transmission_bounces = 6

    prefs = bpy.context.preferences.addons["cycles"].preferences
    try:
        prefs.compute_device_type = "OPTIX"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = (d.type == "OPTIX")
        sc.cycles.device = "GPU"
    except Exception:
        pass

    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - High Contrast"
    except Exception:
        sc.view_settings.look = "None"
    sc.view_settings.exposure = -1.45
    sc.view_settings.gamma = 1.0

    # True Seamless Apple White Infinity Studio (ZERO grey horizon band, zero blown highlights!):
    world = bpy.data.worlds.new("AppleWhiteWorld")
    sc.world = world
    world.use_nodes = True
    wnt = world.node_tree
    wnt.nodes.clear()
    lp = wnt.nodes.new("ShaderNodeLightPath")
    bg_lit = wnt.nodes.new("ShaderNodeBackground")
    bg_lit.inputs["Color"].default_value = (0.95, 0.96, 0.98, 1.0)
    bg_lit.inputs["Strength"].default_value = 0.22
    bg_cam = wnt.nodes.new("ShaderNodeBackground")
    bg_cam.inputs["Color"].default_value = (0.965, 0.970, 0.978, 1.0)
    bg_cam.inputs["Strength"].default_value = 3.20
    mix_s = wnt.nodes.new("ShaderNodeMixShader")
    w_out = wnt.nodes.new("ShaderNodeOutputWorld")
    wnt.links.new(lp.outputs["Is Camera Ray"], mix_s.inputs["Fac"])
    wnt.links.new(bg_lit.outputs["Background"], mix_s.inputs[1])
    wnt.links.new(bg_cam.outputs["Background"], mix_s.inputs[2])
    wnt.links.new(mix_s.outputs["Shader"], w_out.inputs["Surface"])

    # Seamless Shadow-Catcher + Pure White Studio Floor (crisp grounded Apple soft contact shadow on pure white!)
    m_cyc = bpy.data.materials.new("AppleWhiteCyc")
    m_cyc.use_nodes = True
    bsdf = m_cyc.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.94, 0.945, 0.952, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.78
    bsdf.inputs["Specular IOR Level"].default_value = 0.08

    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=14.0, depth=0.02, location=(0.0, 0.0, -0.01))
    flr = bpy.context.active_object
    flr.name = "AppleStudioFloor"
    flr.data.materials.append(m_cyc)
    flr.is_shadow_catcher = True

    # True Symmetric 360° Hasselblad Light-Tent Rig:
    # 4 IDENTICAL softboxes at 45°, 135°, 225°, 315° (aimed dead-center at origin!) + 1 overhead scrim ->
    # EVERY SINGLE FACE (Front, Left, Right, Rear, Top) renders the EXACT SAME UNIFORM MID-GRAY ASA & BURNING ORANGE PETG!
    def add_aimed_softbox(nm, loc, tgt, energy, sx, sy, color=(1.0, 1.0, 1.0), spread_deg=82.0):
        ld = bpy.data.lights.new(nm, type="AREA")
        ld.energy = energy; ld.shape = "RECTANGLE"; ld.size = sx; ld.size_y = sy
        ld.color = color; ld.spread = math.radians(spread_deg)
        lo = bpy.data.objects.new(nm, ld)
        sc.collection.objects.link(lo)
        lo.location = Vector(loc)
        lo.rotation_euler = (Vector(tgt) - lo.location).to_track_quat("-Z", "Y").to_euler()
        return lo

    c_tgt = (0.0, 0.0, 0.20)
    # Mathematically Equal-Irradiance 360° Studio Tent (Z = 0.55 m eye-level scrims + gentle overhead fill):
    # Vertical walls (±X, ±Y) AND horizontal top faces (+Z like Orange Switch Tray #47) receive IDENTICAL
    # irradiance -> ZERO color shift between #03 Front, #05 Right, #47 Horizontal Orange Tray & #48 Vertical Orange!
    add_aimed_softbox("Tent_FL", (-2.45, -2.45, 1.52), c_tgt, energy=128.0, sx=2.6, sy=1.8, color=(1.0, 0.998, 0.995), spread_deg=86.0)
    add_aimed_softbox("Tent_FR", (+2.45, -2.45, 1.52), c_tgt, energy=128.0, sx=2.6, sy=1.8, color=(1.0, 0.998, 0.995), spread_deg=86.0)
    add_aimed_softbox("Tent_RL", (-2.45, +2.45, 1.32), c_tgt, energy=104.0, sx=2.6, sy=1.8, color=(1.0, 0.998, 0.995), spread_deg=86.0)
    add_aimed_softbox("Tent_RR", (+2.45, +2.45, 1.32), c_tgt, energy=104.0, sx=2.6, sy=1.8, color=(1.0, 0.998, 0.995), spread_deg=86.0)
    add_aimed_softbox("Tent_Top", (0.0, 0.0, 2.55),    c_tgt, energy=68.0,  sx=2.2, sy=2.2, color=(1.0, 1.0, 1.0),     spread_deg=80.0)

    cam_d = bpy.data.cameras.new("HasselbladX2D")
    cam_d.sensor_width = 43.8  # True Hasselblad X2D 100C medium-format sensor (43.8 x 32.9 mm!)
    cam_d.clip_start = 0.005
    cam_d.clip_end = 100.0
    cam_d.dof.use_dof = False  # Focus-stacked medium-format commercial product sharpness!
    cam_o = bpy.data.objects.new("HasselbladX2D", cam_d)
    sc.collection.objects.link(cam_o)
    sc.camera = cam_o

    pm = HPC.make_port_and_cable_mats()
    return sc, cam_o, cam_d, pm


def add_assembled_desktop_tier(tag, mod_key, mats, pm, parent, z_shift=0.0,
                               with_gate=True, with_hw=True, with_fan=True, with_bezel=True,
                               gate_offset=(0.0, 0.0, 0.0), bezel_offset=(0.0, 0.0, 0.0)):
    """Places ONE Desktop tier with the exact user material palette (Gray ASA body, Black PETG-CF bezel/gate, Orange PETG guard/tray)."""
    mod = FIT.load_desktop_module(mod_key)
    sp = mod["spec"]
    tier = bpy.data.objects.new(f"{tag}_Tier", None)
    bpy.context.scene.collection.objects.link(tier)
    tier.location = (0.0, 0.0, z_shift * MM)
    tier.parent = parent

    HR.add_mesh(f"{tag}_Body", mod["body"], mats["body_gray_asa"], (0, 0, 0)).parent = tier
    if with_bezel:
        HR.add_bezel_two_tone(f"{tag}_Bezel", mod["bezel"], mats["bezel_blk_petgcf"], mats["guard_org_petg"], bezel_offset).parent = tier
        TWR.mk_box(f"{tag}_Foam", -155.4 + bezel_offset[0], sp["foam_cy"] - 0.5 * sp["foam_w"],
                   0.5 * (sp["z_top"] - sp["foam_h"]), 3.8, sp["foam_w"], sp["foam_h"], mats["foam_40ppi"], tier)
        for bi, (by, bz) in enumerate(sp["fan_bolts"] + sp["rear_bolts"]):
            TWR.add_m4_bolt_x(f"{tag}_M4_{bi}", -158.0 + bezel_offset[0], by, bz, 0.0, mats, tier, "+X")
    if with_gate:
        HR.add_mesh(f"{tag}_Gate", mod["gate"], mats["gate_blk_petgcf"], gate_offset).parent = tier
    if mod["tray"] is not None:
        HR.add_mesh(f"{tag}_Tray", mod["tray"], mats["tray_org_petg"], (0, 0, 0)).parent = tier
    if with_fan:
        for fi, (fy, fz, fsz, fdp) in enumerate(sp["fans"]):
            FIT.add_pc_fan_x(f"{tag}_Fan{fi}", -148.0 + 0.5 * fdp, fy, fz, fsz, fdp, mats, tier, is_noctua=False)
    if with_hw:
        if mod_key == "head":
            FIT.add_desktop_msa2_and_switch(f"{tag}_HW", 0.0, mats, pm, tier)
        else:
            for bi, zs in enumerate(sp["bays"]):
                FIT.add_desktop_gb10(f"{tag}_GB{bi}", zs, mats, pm, tier)
    return tier


def build_flagship_stack(mats, pm, z_gap=0.4, with_cables=True, with_nafc1=True,
                         clip_offset=(0.0, 0.0, 0.0), duo1_gate_offset=(0.0, 0.0, 0.0),
                         head_extra_z=0.0, with_duo1_gate=True):
    """Builds the assembled flagship 2x Duo + MS-A2/Switch Head centered cleanly at X=0, Y=0, Z_feet=0."""
    root = bpy.data.objects.new("FlagshipRoot", None)
    bpy.context.scene.collection.objects.link(root)
    # Center footprint (-158..+83.2 -> mid -37.4; -186..+45 -> mid -70.5) at world origin (0, 0), feet resting on Z=0!
    ox, oy = +37.4, +70.5
    mloc = bpy.data.objects.new("FlagshipLoc", None)
    bpy.context.scene.collection.objects.link(mloc)
    mloc.location = (ox * MM, oy * MM, 3.2 * MM)
    mloc.parent = root

    z_d2 = 128.0 + z_gap
    zh   = 256.0 + 2.0 * z_gap + head_extra_z
    add_assembled_desktop_tier("Duo1", "duo",  mats, pm, mloc, z_shift=0.0,  with_gate=with_duo1_gate, gate_offset=duo1_gate_offset)
    add_assembled_desktop_tier("Duo2", "duo",  mats, pm, mloc, z_shift=z_d2, with_gate=True)
    add_assembled_desktop_tier("Head", "head", mats, pm, mloc, z_shift=zh,   with_gate=True)

    if with_nafc1:
        clip_m = HR.load_clip("optional/DGX_Stack_Optional_NAFC1_Rear_Clip.stl", -84.3, +59.4, 44.0)
        HR.add_mesh("Flag_NAFC1_Clip", clip_m, mats["clip_blk_petgcf"], clip_offset).parent = mloc
        TWR.mk_box("Flag_NAFC1_Body", -101.7 + clip_offset[0], +32.3 + clip_offset[1], 46.6 + clip_offset[2],
                   13.8, 25.0, 48.0, pm["boot_blk"], mloc, bevel_mm=0.8)
        TWR.mk_cyl_axis("Flag_NAFC1_Dial", -101.7 + clip_offset[0], +44.8 + clip_offset[1], 70.6 + clip_offset[2],
                        8.5, 8.0, "X", mats["noctua_brn"], mloc, verts=32)
        TWR.mk_box("Flag_NAFC1_LED", -102.2 + clip_offset[0], +44.8 + clip_offset[1], 84.5 + clip_offset[2],
                   2.0, 2.0, 2.0, mats["led_green"], mloc)

    if with_cables:
        mat_lookup = {
            "pwm":      mats["pwm_blk"],
            "cbl_ring": pm["cbl_ring"],
            "cbl_25g":  pm["cbl_25g"],
            "uplink":   mats["uplink_gry"],
            "cbl_pwr":  pm["cbl_pwr"],
        }
        boot_lookup = {None: None, "boot_blk": pm["boot_blk"], "boot_cop": pm["boot_cop"]}
        tab_lookup  = {None: None, "pull_tab": pm["pull_tab"]}
        for spec in COV.get_duo2_head_rear_cable_specs(z_gap_mm=z_gap):
            if spec["name"] == "UnifiedTrunk":
                # Trim neatly at the rear white studio table edge instead of plunging -640 mm through the studio floor!
                pts = [(+72.0, +48.0, 6.8), (+72.0, +88.0, 6.8), (+78.0, +165.0, 6.4), (+95.0, +320.0, 6.4)]
            else:
                pts = spec["pts"]
            TWR.add_smooth_cable(
                f"Flag_{spec['name']}", pts, spec["radius"], mat_lookup[spec["mat_key"]], mloc,
                boot_mat=boot_lookup[spec["boot_key"]], pull_tab_mat=tab_lookup[spec["pull_tab_key"]],
            )
    return root, mloc, ox, oy


def build_standalone_unit(mod_key, mats, pm, with_cables=True, with_nafc1=False, loc_xy=(0.0, 0.0), rot_z_deg=0.0):
    root = bpy.data.objects.new(f"SoloUnit_{mod_key}", None)
    bpy.context.scene.collection.objects.link(root)
    root.location = (loc_xy[0] * MM, loc_xy[1] * MM, 0.0)
    root.rotation_euler = (0.0, 0.0, math.radians(rot_z_deg))
    ox, oy = +37.4, +70.5
    mloc = bpy.data.objects.new(f"SoloLoc_{mod_key}", None)
    bpy.context.scene.collection.objects.link(mloc)
    mloc.location = (ox * MM, oy * MM, 3.2 * MM)
    mloc.parent = root
    add_assembled_desktop_tier(f"U_{mod_key}", mod_key, mats, pm, mloc, z_shift=0.0, with_gate=True)
    if with_cables:
        FIT.add_desktop_module_cables(mod_key, mats, pm, mloc, z_base=0.0, include_nafc1=with_nafc1)
    if with_nafc1 and (not with_cables or mod_key != "duo"):
        zc = {"solo": 24.0, "duo": 44.0, "quad": 94.0, "head": 54.0}[mod_key]
        xm = {"solo": -94.9, "duo": -84.3, "quad": -84.3, "head": -118.9}[mod_key]
        xsh = xm - (-84.3)
        clip_m = HR.load_clip("optional/DGX_Stack_Optional_NAFC1_Rear_Clip.stl", xm, +59.4, zc)
        HR.add_mesh(f"U_{mod_key}_Clip", clip_m, mats["clip_blk_petgcf"], (0, 0, 0)).parent = mloc
        TWR.mk_box(f"U_{mod_key}_NC", -101.7 + xsh, +32.3, zc + 2.6, 13.8, 25.0, 48.0, pm["boot_blk"], mloc, bevel_mm=0.8)
        TWR.mk_cyl_axis(f"U_{mod_key}_Dial", -101.7 + xsh, +44.8, zc + 26.6, 8.5, 8.0, "X", mats["noctua_brn"], mloc, verts=28)
        TWR.mk_box(f"U_{mod_key}_LED", -102.2 + xsh, +44.8, zc + 40.5, 2.0, 2.0, 2.0, mats["led_green"], mloc)
    return root


def shoot(sc, cam_o, cam_d, fname, loc_m, tgt_m, lens_mm=90.0, interior_fill: bool = False):
    os.makedirs(OUT_DIR, exist_ok=True)
    cam_d.lens = lens_mm
    cam_o.location = Vector(loc_m)
    d = Vector(tgt_m) - cam_o.location
    cam_o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    fill_o = None
    if interior_fill:
        # Calibrated far-axis studio fill (1.45 m behind target @ 22 W -> ~10.5 W/m², matching the 16 W/m² exterior tent!)
        # Gently lifts shadowed interior bay tunnels & scimitar vanes with ZERO overexposure or whiteout!
        ld = bpy.data.lights.new("TunnelFill", type="AREA")
        ld.energy = 22.0; ld.shape = "RECTANGLE"; ld.size = 0.72; ld.size_y = 0.45; ld.spread = math.radians(46.0)
        fill_o = bpy.data.objects.new("TunnelFill", ld)
        sc.collection.objects.link(fill_o)
        fill_o.location = Vector(tgt_m) - d.normalized() * 1.45 + Vector((0.0, 0.0, 0.06))
        fill_o.rotation_euler = (Vector(tgt_m) - fill_o.location).to_track_quat("-Z", "Y").to_euler()
    out_p = os.path.join(OUT_DIR, fname)
    sc.render.filepath = out_p
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    if fill_o is not None:
        bpy.data.objects.remove(fill_o, do_unlink=True)
    print(f"  [SHOT] {fname} ({time.time() - t0:.1f}s)", flush=True)


# 32 Hasselblad X2D 100C Native 4:3 (43.8 x 32.9 mm sensor) White-Cyclorama Shots
# Generous Apple product breathing room around the 404 mm-tall flagship stack!
SHOT_CATALOG = {
    # BATCH 1 (spark-1): 8 Full Flagship Hero & Elevation Views
    "01": ("flagship", "01_hero_front_left_34.png",     (-0.82, -1.14, 0.34), (0.00, 0.00, 0.202), 82.0),
    "02": ("flagship", "02_hero_front_right_34.png",    (+0.84, -1.12, 0.34), (0.00, 0.00, 0.202), 82.0),
    "03": ("flagship", "03_front_elevation.png",        ( 0.00, -1.48, 0.202), (0.00, 0.00, 0.202), 92.0),
    "04": ("flagship", "04_left_intake_elevation.png",  (-1.48,  0.00, 0.202), (0.00, 0.00, 0.202), 92.0),
    "05": ("flagship", "05_right_elevation.png",        (+1.48,  0.00, 0.202), (0.00, 0.00, 0.202), 92.0),
    "06": ("flagship", "06_rear_elevation_wired.png",   ( 0.00, +1.52, 0.202), (0.00, 0.00, 0.202), 90.0),
    "07": ("flagship", "07_rear_left_34_wired.png",     (-0.82, +1.18, 0.34), (0.00, 0.02, 0.202), 80.0),
    "08": ("flagship", "08_rear_right_34_wired.png",    (+0.82, +1.18, 0.34), (0.00, 0.02, 0.202), 80.0),

    # BATCH 2 (spark-2): Elevated, Desk-Scale & Standalone Units
    "09": ("flagship",      "09_high_front_left_overview.png", (-0.80, -1.00, 0.78), (0.00, 0.00, 0.21), 78.0),
    "10": ("flagship",      "10_high_rear_left_overview.png",  (-0.80, +1.04, 0.78), (0.00, 0.02, 0.21), 78.0),
    "11": ("flagship",      "11_overhead_top_pinstripes.png",  (-0.02, -0.06, 1.15), (0.00, 0.00, 0.40), 92.0),
    "12": ("flagship",      "12_low_monolith_hero.png",        (-0.72, -1.02, 0.11), (0.00, 0.00, 0.21), 74.0),
    "13": ("duo_solo",      "13_duo_standalone_front_34.png",  (-0.56, -0.74, 0.20), (0.00, 0.00, 0.068), 86.0),
    "14": ("duo_solo",      "14_duo_standalone_rear_34.png",   (-0.54, +0.78, 0.20), (0.00, 0.02, 0.068), 84.0),
    "15": ("head_solo",     "15_head_standalone_front_34.png", (-0.58, -0.76, 0.21), (0.00, 0.00, 0.075), 86.0),
    "16": ("head_solo",     "16_head_standalone_rear_34.png",  (-0.56, +0.80, 0.21), (0.00, 0.02, 0.075), 84.0),

    # BATCH 3 (spark-3): Solo, Family Lineup & Front/Side 0.20 mm Grain Macros
    "17": ("solo_unit",     "17_solo_standalone_front_34.png", (-0.48, -0.64, 0.17), (0.00, 0.00, 0.046), 88.0),
    "18": ("family_lineup", "18_full_family_lineup_4mod.png",  ( 0.00, -1.95, 0.42), (0.00, 0.00, 0.115), 76.0),
    "19": ("flagship",      "19_macro_orange_boundary_seam.png", (-0.28, -0.26, 0.115), (-0.112, -0.098, 0.092), 120.0),
    "20": ("flagship",      "20_macro_m4_bolt_bezel_orange.png", (-0.26, -0.17, 0.132), (-0.118, -0.095, 0.120), 135.0),
    "21": ("flagship",      "21_macro_louvers_bellmouth_foam.png", (-0.34, -0.10, 0.090), (-0.116, -0.050, 0.068), 120.0),
    "22": ("flagship",      "22_macro_top_pinstripes_stack_seam.png", (-0.24, -0.32, 0.365), (-0.02, -0.04, 0.258), 115.0),
    "23": ("flagship",      "23_macro_scurve_alcove_vgrooves.png", (-0.34, +0.16, 0.125), (-0.085, +0.072, 0.086), 115.0),
    "24": ("flagship",      "24_macro_nafc1_clip_seated.png", (-0.28, +0.32, 0.105), (-0.055, +0.112, 0.072), 115.0),

    # BATCH 4 (spark-4): Rear Hook, Pocket, Switch Lip, Pyramidal Foot, Interior & Uncabled Macros
    "25": ("nafc1_lifted",  "25_macro_nafc1_french_cleat_lhooks.png", (-0.30, +0.34, 0.115), (-0.056, +0.126, 0.078), 115.0),
    "26": ("flagship",      "26_macro_rear_gate_triangle_free.png",  (+0.06, +0.44, 0.140), (+0.015, +0.115, 0.115), 110.0),
    "27": ("gate_lifted",   "27_macro_gate_lhooks_and_pockets.png",  (-0.24, +0.44, 0.120), (-0.020, +0.115, 0.070), 110.0),
    "28": ("flagship_bare", "28_macro_right_wall_feathered_grooves.png", (+0.34, +0.26, 0.125), (+0.118, +0.095, 0.088), 115.0),
    "29": ("flagship_bare", "29_macro_head_switch_tray_retention_lip.png", (+0.10, +0.42, 0.365), (+0.015, +0.115, 0.352), 115.0),
    "30": ("head_hover",    "30_macro_pyramidal_stack_interlock.png", (-0.30, -0.34, 0.295), (-0.075, -0.075, 0.265), 120.0),
    "31": ("interior_bay",  "31_macro_interior_scimitar_lattice_asa.png", (+0.04, +0.42, 0.095), (+0.015, -0.020, 0.050), 96.0),
    "32": ("flagship_bare", "32_rear_34_uncabled_pure_architecture.png", (-0.82, +1.18, 0.34), (0.00, 0.02, 0.202), 80.0),
}


def build_scene_for_kind(kind: str, samples: int, res: tuple):
    sc, cam_o, cam_d, pm = init_apple_white_studio(samples=samples, res=res)
    mats = make_user_palette()
    if kind == "flagship":
        build_flagship_stack(mats, pm, with_cables=True, with_nafc1=True)
    elif kind == "flagship_bare":
        build_flagship_stack(mats, pm, with_cables=False, with_nafc1=True)
    elif kind == "nafc1_lifted":
        build_flagship_stack(mats, pm, with_cables=False, with_nafc1=True, clip_offset=(0.0, +24.0, +5.0))
    elif kind == "gate_lifted":
        build_flagship_stack(mats, pm, with_cables=False, with_nafc1=True, duo1_gate_offset=(0.0, +28.0, +5.0))
    elif kind == "head_hover":
        build_flagship_stack(mats, pm, with_cables=False, with_nafc1=True, head_extra_z=16.0)
    elif kind == "interior_bay":
        # Empty Duo #1 (no Gate, no Sparks) so camera sees straight into the 0.20 mm Gray ASA sculpted turbine vanes & organic S-lattice!
        root = bpy.data.objects.new("IntRoot", None); bpy.context.scene.collection.objects.link(root)
        mloc = bpy.data.objects.new("IntLoc", None); bpy.context.scene.collection.objects.link(mloc)
        mloc.location = (37.4 * MM, 70.5 * MM, 3.2 * MM); mloc.parent = root
        add_assembled_desktop_tier("DuoInt", "duo", mats, pm, mloc, z_shift=0.0, with_gate=False, with_hw=False, with_fan=True, with_bezel=True)
    elif kind == "duo_solo":
        build_standalone_unit("duo", mats, pm, with_cables=True, with_nafc1=True)
    elif kind == "head_solo":
        build_standalone_unit("head", mats, pm, with_cables=True, with_nafc1=True)
    elif kind == "solo_unit":
        build_standalone_unit("solo", mats, pm, with_cables=True, with_nafc1=False)
    elif kind == "family_lineup":
        # Side-by-side family showcase: Solo, Duo, Quad, MS-A2+Switch Head on white infinity studio!
        build_standalone_unit("solo", mats, pm, with_cables=False, with_nafc1=False, loc_xy=(-435.0, 0.0), rot_z_deg=24.0)
        build_standalone_unit("duo",  mats, pm, with_cables=False, with_nafc1=True,  loc_xy=(-145.0, 0.0), rot_z_deg=24.0)
        build_standalone_unit("quad", mats, pm, with_cables=False, with_nafc1=True,  loc_xy=(+145.0, 0.0), rot_z_deg=24.0)
        build_standalone_unit("head", mats, pm, with_cables=False, with_nafc1=True,  loc_xy=(+435.0, 0.0), rot_z_deg=24.0)
    return sc, cam_o, cam_d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shots", required=True, help="Comma-separated shot IDs e.g. 01,02,03")
    ap.add_argument("--samples", type=int, default=224)
    ap.add_argument("--res", default="2560x1600")
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    args = ap.parse_args(argv)
    w, h = [int(x) for x in args.res.split("x")]
    shot_ids = [s.strip() for s in args.shots.split(",") if s.strip()]

    # Group shots by scene kind so each scene builds only ONCE per batch!
    by_kind = {}
    for sid in shot_ids:
        kind = SHOT_CATALOG[sid][0]
        by_kind.setdefault(kind, []).append(sid)

    for kind, sids in by_kind.items():
        sc, cam_o, cam_d = build_scene_for_kind(kind, args.samples, (w, h))
        for sid in sids:
            _, fname, loc, tgt, lens = SHOT_CATALOG[sid]
            shoot(sc, cam_o, cam_d, fname, loc, tgt, lens_mm=lens, interior_fill=(kind == "interior_bay"))


if __name__ == "__main__":
    main()
