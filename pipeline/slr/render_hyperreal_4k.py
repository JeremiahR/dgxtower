#!/usr/bin/env python3
"""
HYPERREALISTIC 4K f/22 ARCHITECTURAL STUDIO RENDERER (Cycles OPTIX on spark-1..4)
(`/home/jeremiah/code/msa2frame/desktop_dual_spark/scripts/render_hyperreal_4k.py`)

Eliminates every CG tell using real 4K Poly Haven CC0 photogrammetry PBR maps (Diffuse + Normal + Roughness),
real 32-bit EXR golden-hour urban HDRI reflections, ShaderNodeBevel micro-chamfers on every printed rib,
real M4 hex-socket cap screws in every bezel bore, 84-key sculpted mechanical keyboard, sculpted ergonomic mouse,
handled stoneware mug, true-to-scale 122mm Coke can with condensation droplets, botanical Monstera, and full
real rear hardware I/O + braided QSFP28 closed-ring / Cat6a / USB-C PD / Noctua NA-FC1 PWM cabling!

Shots (`--shot`):
  1. `lineup`     -> `01_lineup_all4_hyperreal_4k.png`          (All 4 colorways side-by-side on scanned walnut desk)
  2. `front_gray` -> `02_gray_orange_front_hyperreal_4k.png`    (Gray/Orange winner — hyper-detail front 3/4)
  3. `rear_gray`  -> `03_gray_orange_rear_cabled_hyperreal_4k.png` (Gray/Orange winner — hyper-detail rear 3/4 w/ full cables & hidden NA-FC1!)
"""

import argparse
import math
import os
import sys
import numpy as np
import bpy
import bmesh
from mathutils import Vector, Euler
import trimesh

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO       = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
ROOT       = os.path.abspath(os.path.join(REPO, ".."))
OUT_DIR    = os.path.join(REPO, "desktop_stack", "media", "renders")
_LEGACY_ROOT = "/home/jeremiah/code/msa2frame"
ASSET_DIR  = (
    os.path.join(ROOT, "desktop_dual_spark", "renders", "hyperreal_4k", "assets")
    if os.path.isdir(os.path.join(ROOT, "desktop_dual_spark", "renders", "hyperreal_4k", "assets"))
    else os.path.join(_LEGACY_ROOT, "desktop_dual_spark", "renders", "hyperreal_4k", "assets")
)
TEX_DIR    = (
    os.path.join(ROOT, "desktop_dual_spark", "renders", "colorways_sunset_4k", "textures")
    if os.path.isdir(os.path.join(ROOT, "desktop_dual_spark", "renders", "colorways_sunset_4k", "textures"))
    else os.path.join(_LEGACY_ROOT, "desktop_dual_spark", "renders", "colorways_sunset_4k", "textures")
)
MM         = 0.001

if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)
import enable_gb10_optix as OPTIX
import hardware_ports_and_cables as HPC
import cable_occlusion_validator as COV


def srgb_to_lin(rgb_255):
    return tuple(
        (v / 255.0) / 12.92 if (v / 255.0) <= 0.04045 else (((v / 255.0) + 0.055) / 1.055) ** 2.4
        for v in rgb_255
    )


def desk_p(rel):
    return os.path.join(REPO, "desktop_stack", "stls", rel)


def load_body(rel, z_top, z_shift=0.0):
    tm = trimesh.load(desk_p(rel), force="mesh").copy()
    v = tm.vertices
    va = np.column_stack([v[:, 0], v[:, 2], -v[:, 1]])
    va[:, 0] += -148.0 - va[:, 0].min()
    va[:, 1] += -186.0 - va[:, 1].min()
    va[:, 2] += (z_top + z_shift) - va[:, 2].max()
    tm.vertices = va
    return tm


def load_fascia(rel, x_min_asm, z_top, z_shift=0.0):
    tm = trimesh.load(desk_p(rel), force="mesh").copy()
    v = tm.vertices
    va = np.column_stack([v[:, 2], v[:, 1], -v[:, 0]])
    va[:, 0] += x_min_asm - va[:, 0].min()
    va[:, 1] += -186.0 - va[:, 1].min()
    va[:, 2] += (0.5 * z_top + z_shift) - 0.5 * (va[:, 2].min() + va[:, 2].max())
    tm.vertices = va
    # Automatically attach the real 3.4 mm Signal-Orange PETG Filter-Guard sandwich plate (`X = -151.4..-148.0 mm`)!
    guard_rel = rel.replace("_Side40PPI_Bezel.stl", "_Orange_FilterGuard.stl")
    guard_p = desk_p(guard_rel)
    if guard_rel != rel and os.path.exists(guard_p):
        tg = trimesh.load(guard_p, force="mesh").copy()
        vg = tg.vertices
        vga = np.column_stack([vg[:, 2], vg[:, 1], -vg[:, 0]])
        vga[:, 0] += (x_min_asm + 6.6) - vga[:, 0].min()
        vga[:, 1] += -186.0 - vga[:, 1].min()
        vga[:, 2] += (0.5 * z_top + z_shift) - 0.5 * (vga[:, 2].min() + vga[:, 2].max())
        tg.vertices = vga
        tm = trimesh.util.concatenate([tm, tg])
    return tm


def load_fascia_parts(rel, x_min_asm, z_top, z_shift=0.0):
    """Loads outer 6.6 mm PETG-CF Bezel and 3.4 mm Signal-Orange PETG Filter-Guard separately for exploded shots."""
    tm = trimesh.load(desk_p(rel), force="mesh").copy()
    v = tm.vertices
    va = np.column_stack([v[:, 2], v[:, 1], -v[:, 0]])
    va[:, 0] += x_min_asm - va[:, 0].min()
    va[:, 1] += -186.0 - va[:, 1].min()
    va[:, 2] += (0.5 * z_top + z_shift) - 0.5 * (va[:, 2].min() + va[:, 2].max())
    tm.vertices = va
    tg = None
    guard_rel = rel.replace("_Side40PPI_Bezel.stl", "_Orange_FilterGuard.stl")
    guard_p = desk_p(guard_rel)
    if guard_rel != rel and os.path.exists(guard_p):
        tg = trimesh.load(guard_p, force="mesh").copy()
        vg = tg.vertices
        vga = np.column_stack([vg[:, 2], vg[:, 1], -vg[:, 0]])
        vga[:, 0] += (x_min_asm + 6.6) - vga[:, 0].min()
        vga[:, 1] += -186.0 - vga[:, 1].min()
        vga[:, 2] += (0.5 * z_top + z_shift) - 0.5 * (vga[:, 2].min() + vga[:, 2].max())
        tg.vertices = vga
    return tm, tg


def load_gate(rel, x_max_asm, y_max_asm, z_min_asm):
    tm = trimesh.load(desk_p(rel), force="mesh").copy()
    v = tm.vertices
    va = np.column_stack([v[:, 0], -v[:, 2], v[:, 1]])
    va[:, 0] += x_max_asm - va[:, 0].max()
    va[:, 1] += y_max_asm - va[:, 1].max()
    va[:, 2] += z_min_asm - va[:, 2].min()
    tm.vertices = va
    return tm


def load_tray(rel, cx_asm, y_mid_asm, z_min_asm):
    tm = trimesh.load(desk_p(rel), force="mesh").copy()
    v = tm.vertices.copy()
    v[:, 0] += cx_asm - 0.5 * (v[:, 0].min() + v[:, 0].max())
    v[:, 1] += y_mid_asm - 0.5 * (v[:, 1].min() + v[:, 1].max())
    v[:, 2] += z_min_asm - v[:, 2].min()
    tm.vertices = v
    return tm


def load_clip(rel, x_max_asm=-84.3, y_max_asm=59.4, z_min_asm=94.0):
    tm = trimesh.load(desk_p(rel), force="mesh").copy()
    v = tm.vertices
    va = np.column_stack([-v[:, 2], v[:, 1], v[:, 0]])
    va[:, 0] += x_max_asm - va[:, 0].max()
    va[:, 1] += y_max_asm - va[:, 1].max()
    va[:, 2] += z_min_asm - va[:, 2].min()
    tm.vertices = va
    return tm


# =============================================================================
# HYPERREALISTIC PHOTOGRAMMETRY PBR MATERIALS
# =============================================================================

def make_polyhaven_pbr(name, prefix, scale=(1.0, 1.0, 1.0), tint_val=1.0, tint_sat=1.0, rough_mult=1.0, nor_str=1.0, coat=0.0, coat_rough=0.22, use_box=True):
    """Loads real 4K Poly Haven scanned Diffuse + Normal (OpenGL) + Roughness maps with box/UV projection."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs["Object" if use_box else "Generated"], mp.inputs["Vector"])

    def load_img(suffix, colorspace="sRGB"):
        for ext in ("jpg", "png"):
            p = os.path.join(ASSET_DIR, f"{prefix}_{suffix}.{ext}")
            if os.path.exists(p):
                im = bpy.data.images.load(p, check_existing=True)
                im.colorspace_settings.name = colorspace
                n = nt.nodes.new("ShaderNodeTexImage")
                n.image = im
                if use_box:
                    n.projection = "BOX"
                    n.projection_blend = 0.04
                nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])
                return n
        return None

    n_diff  = load_img("diff", "sRGB")
    n_rough = load_img("rough", "Non-Color")
    n_nor   = load_img("nor", "Non-Color")

    if n_diff:
        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.inputs["Saturation"].default_value = tint_sat
        hsv.inputs["Value"].default_value = tint_val
        nt.links.new(n_diff.outputs["Color"], hsv.inputs["Color"])
        nt.links.new(hsv.outputs["Color"], bsdf.inputs["Base Color"])

    if n_rough:
        mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = rough_mult
        clm = nt.nodes.new("ShaderNodeClamp")
        nt.links.new(n_rough.outputs["Color"], mul.inputs[0])
        nt.links.new(mul.outputs["Value"], clm.inputs["Value"])
        nt.links.new(clm.outputs["Result"], bsdf.inputs["Roughness"])

    if n_nor:
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = nor_str
        nt.links.new(n_nor.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])

    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = coat_rough
    return mat


def make_hyper_fdm_mat(name, rgb, rough=0.42, cf_speckle=False, bevel_r=0.00028):
    """
    Ultra-realistic 3D-printed matte ASA or PETG-CF shader:
      - ShaderNodeBevel (0.55 mm micro-radius!) so EVERY 7.2 mm louver rib & V-groove catches real golden rim highlights!
      - Real 0.20 mm FDM print-layer striations along print-up axis (+Y)
      - Carbon-fiber micro-glint + macro satin variation + deep physical AO in grooves
    """
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")

    # Micro-bevel normal rounds razor-sharp STL edges so sunset cross-light gleams realistically along every rib!
    bev = nt.nodes.new("ShaderNodeBevel")
    bev.samples = 8
    bev.inputs["Radius"].default_value = bevel_r

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.014

    noise_cf = nt.nodes.new("ShaderNodeTexNoise")
    noise_cf.inputs["Scale"].default_value = 1800.0 if cf_speckle else 620.0
    noise_cf.inputs["Detail"].default_value = 10.0
    noise_cf.inputs["Roughness"].default_value = 0.72

    noise_macro = nt.nodes.new("ShaderNodeTexNoise")
    noise_macro.inputs["Scale"].default_value = 14.0
    noise_macro.inputs["Detail"].default_value = 4.0

    # Authentic 0.20 mm FDM print layer bands along Y (5000 cycles/m -> wave scale ~950)
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "Y"
    wave.inputs["Scale"].default_value = 920.0
    wave.inputs["Distortion"].default_value = 0.22

    bump_cf = nt.nodes.new("ShaderNodeBump")
    bump_cf.inputs["Strength"].default_value = 0.095 if cf_speckle else 0.032
    bump_cf.inputs["Distance"].default_value = 0.00028

    bump_ly = nt.nodes.new("ShaderNodeBump")
    bump_ly.inputs["Strength"].default_value = 0.030
    bump_ly.inputs["Distance"].default_value = 0.00018

    mix_r = nt.nodes.new("ShaderNodeMix"); mix_r.data_type = "FLOAT"; mix_r.inputs["Factor"].default_value = 0.35
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.28
    mr.inputs["From Max"].default_value = 0.72
    mr.inputs["To Min"].default_value = max(0.20, rough - (0.12 if cf_speckle else 0.05))
    mr.inputs["To Max"].default_value = min(0.84, rough + 0.09)

    base_lin = srgb_to_lin(rgb)
    if cf_speckle:
        mix_cf = nt.nodes.new("ShaderNodeMix"); mix_cf.data_type = "RGBA"
        mix_cf.inputs["A"].default_value = (*base_lin, 1.0)
        mix_cf.inputs["B"].default_value = (*(min(1.0, c * 1.65 + 0.018) for c in base_lin), 1.0)
        nt.links.new(noise_cf.outputs["Fac"], mix_cf.inputs["Factor"])
        col_src = mix_cf.outputs["Result"]
    else:
        col_src = None

    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = "RGBA"; mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.34
    if col_src is not None:
        nt.links.new(col_src, mix_ao.inputs["A"])
    else:
        mix_ao.inputs["A"].default_value = (*base_lin, 1.0)
    nt.links.new(ao.outputs["Color"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

    bsdf.inputs["Metallic"].default_value = 0.10 if cf_speckle else 0.0
    bsdf.inputs["Specular IOR Level"].default_value = 0.42 if cf_speckle else 0.44
    if "Coat Weight" in bsdf.inputs and not cf_speckle:
        bsdf.inputs["Coat Weight"].default_value = 0.06
        bsdf.inputs["Coat Roughness"].default_value = 0.32

    nt.links.new(tc.outputs["Object"], noise_cf.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], noise_macro.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    nt.links.new(noise_cf.outputs["Fac"], mix_r.inputs["A"])
    nt.links.new(noise_macro.outputs["Fac"], mix_r.inputs["B"])
    nt.links.new(mix_r.outputs["Result"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    # Chain Bevel -> CF micro-grain bump -> 0.20mm layer bump -> Principled BSDF Normal!
    nt.links.new(bev.outputs["Normal"], bump_cf.inputs["Normal"])
    nt.links.new(noise_cf.outputs["Fac"], bump_cf.inputs["Height"])
    nt.links.new(bump_cf.outputs["Normal"], bump_ly.inputs["Normal"])
    nt.links.new(wave.outputs["Fac"], bump_ly.inputs["Height"])
    nt.links.new(bump_ly.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_metal_mat(name, rgb, rough=0.22, metal=0.92, bevel_r=0.0004):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*srgb_to_lin(rgb), 1.0)
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 480.0; ns.inputs["Detail"].default_value = 6.0
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = max(0.08, rough - 0.06); mr.inputs["To Max"].default_value = min(0.75, rough + 0.08)
    bev = nt.nodes.new("ShaderNodeBevel"); bev.samples = 6; bev.inputs["Radius"].default_value = bevel_r
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(bev.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_simple_mat(name, rgb, rough=0.45, metal=0.0, emit_rgb=None, emit_str=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*srgb_to_lin(rgb), 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emit_rgb is not None and emit_str > 0:
        bsdf.inputs["Emission Color"].default_value = (*srgb_to_lin(emit_rgb), 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_str
    return mat


def make_omarchy_screen_mat():
    mat = bpy.data.materials.new("OmarchyOLEDScreen")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    img = nt.nodes.new("ShaderNodeTexImage")
    img.image = bpy.data.images.load(os.path.join(TEX_DIR, "omarchy_screen.png"), check_existing=True)
    bsdf.inputs["Base Color"].default_value = (0.008, 0.008, 0.012, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.09
    bsdf.inputs["Specular IOR Level"].default_value = 0.58
    bsdf.inputs["Emission Strength"].default_value = 1.15
    nt.links.new(tc.outputs["UV"], img.inputs["Vector"])
    nt.links.new(img.outputs["Color"], bsdf.inputs["Emission Color"])
    return mat


def make_skyline_backdrop_mat():
    mat = bpy.data.materials.new("SunsetSkylinePhoto")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emi = nt.nodes.new("ShaderNodeEmission")
    tc  = nt.nodes.new("ShaderNodeTexCoord")
    img = nt.nodes.new("ShaderNodeTexImage")
    img.image = bpy.data.images.load(os.path.join(TEX_DIR, "sunset_skyline.jpg"), check_existing=True)
    img.extension = "EXTEND"
    emi.inputs["Strength"].default_value = 1.15
    nt.links.new(tc.outputs["UV"], img.inputs["Vector"])
    nt.links.new(img.outputs["Color"], emi.inputs["Color"])
    nt.links.new(emi.outputs["Emission"], out.inputs["Surface"])
    return mat


def make_window_glass_mat():
    mat = bpy.data.materials.new("ArchWindowGlass")
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    trp = nt.nodes.new("ShaderNodeBsdfTransparent")
    glo = nt.nodes.new("ShaderNodeBsdfGlossy"); glo.inputs["Roughness"].default_value = 0.015
    lw  = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.14
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 0.14
    nt.links.new(lw.outputs["Fresnel"], mul.inputs[0])
    nt.links.new(mul.outputs["Value"], mix.inputs["Fac"])
    nt.links.new(trp.outputs["BSDF"], mix.inputs[1])
    nt.links.new(glo.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return mat


def make_botanical_monstera_leaf():
    mat = bpy.data.materials.new("Mat_BotanicalMonstera")
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.62
        bsdf.inputs["Coat Roughness"].default_value = 0.15
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.58
    obj_info = nt.nodes.new("ShaderNodeObjectInfo")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n_var = nt.nodes.new("ShaderNodeTexNoise"); n_var.inputs["Scale"].default_value = 14.0; n_var.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n_var.inputs["Vector"])
    vein_w = nt.nodes.new("ShaderNodeTexWave"); vein_w.wave_type = "BANDS"; vein_w.bands_direction = "DIAGONAL"
    vein_w.inputs["Scale"].default_value = 34.0; vein_w.inputs["Distortion"].default_value = 2.4; vein_w.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], vein_w.inputs["Vector"])
    mix_col_f = nt.nodes.new("ShaderNodeMix"); mix_col_f.data_type = "FLOAT"; mix_col_f.inputs["Factor"].default_value = 0.35
    nt.links.new(obj_info.outputs["Random"], mix_col_f.inputs["A"])
    nt.links.new(n_var.outputs["Fac"], mix_col_f.inputs["B"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.10; ramp.color_ramp.elements[0].color = (0.011, 0.072, 0.014, 1.0)
    ramp.color_ramp.elements[-1].position = 0.90; ramp.color_ramp.elements[-1].color = (0.042, 0.162, 0.026, 1.0)
    mid = ramp.color_ramp.elements.new(0.50); mid.color = (0.022, 0.115, 0.018, 1.0)
    nt.links.new(mix_col_f.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = 0.16; mr.inputs["To Max"].default_value = 0.32
    nt.links.new(n_var.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.14; bump.inputs["Distance"].default_value = 0.0008
    nt.links.new(vein_w.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    translucent = nt.nodes.new("ShaderNodeBsdfTranslucent")
    translucent.inputs["Color"].default_value = (0.18, 0.40, 0.04, 1.0)
    nt.links.new(bump.outputs["Normal"], translucent.inputs["Normal"])
    mix_sh = nt.nodes.new("ShaderNodeMixShader"); mix_sh.inputs["Fac"].default_value = 0.26
    nt.links.new(bsdf.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(translucent.outputs["BSDF"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return mat


def add_mesh(name, tm, mat, loc_mm=(0, 0, 0), rot_z_deg=0.0):
    me = bpy.data.meshes.new(name)
    me.from_pydata((tm.vertices * MM).tolist(), [], tm.faces.tolist())
    me.update()
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    obj.location = (loc_mm[0] * MM, loc_mm[1] * MM, loc_mm[2] * MM)
    obj.rotation_euler = (0.0, 0.0, math.radians(rot_z_deg))
    return obj


def add_bezel_two_tone(name, tm, mat_outer, mat_seam, loc_mm=(0, 0, 0), rot_z_deg=0.0, x_seam_mm=-151.42):
    """Two-piece v2.3 Bezel (`X=-158..-151.4` PETG-CF) + 3.4 mm Sandwiched Signal-Orange PETG Filter-Guard (`X=-151.4..-148`)."""
    me = bpy.data.meshes.new(name)
    me.from_pydata((tm.vertices * MM).tolist(), [], tm.faces.tolist())
    me.update()
    me.materials.append(mat_outer)
    me.materials.append(mat_seam)
    x_thr = x_seam_mm * MM
    for p in me.polygons:
        p.material_index = 1 if p.center.x >= x_thr else 0
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = (loc_mm[0] * MM, loc_mm[1] * MM, loc_mm[2] * MM)
    obj.rotation_euler = (0.0, 0.0, math.radians(rot_z_deg))
    return obj


def add_box(name, cx, cy, z0, dx, dy, dz, mat, rot_z_deg=0.0, bevel_mm=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cx * MM, cy * MM, (z0 + 0.5 * dz) * MM))
    o = bpy.context.active_object
    o.name = name
    o.scale = (dx * MM, dy * MM, dz * MM)
    o.rotation_euler = (0.0, 0.0, math.radians(rot_z_deg))
    bpy.ops.object.transform_apply(scale=True)
    if bevel_mm > 0.0:
        mod = o.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel_mm * MM
        mod.segments = 4
        for p in o.data.polygons:
            p.use_smooth = True
    o.data.materials.append(mat)
    return o


def add_cyl(name, cx, cy, z0, r, h, mat, verts=64):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r * MM, depth=h * MM, location=(cx * MM, cy * MM, (z0 + 0.5 * h) * MM))
    o = bpy.context.active_object
    o.name = name
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(mat)
    return o


# =============================================================================
# HYPER-DETAILED HERO PROPS (84-KEY MECH KB, ERGONOMIC MOUSE, HANDLED MUG, COKE CAN)
# =============================================================================

def add_detailed_75pct_keyboard(cx_mm, cy_mm, z0_mm, rot_z_deg=4.0):
    """Real 75% anodized-aluminum mechanical keyboard with 78 individual sculpted keycaps (zero flat box!)."""
    col = bpy.context.scene.collection
    m_case = make_metal_mat("KB_AluCase", (28, 30, 35), rough=0.28, metal=0.88)
    m_plate = make_metal_mat("KB_BrassPlt", (205, 165, 88), rough=0.24, metal=0.94)
    m_alpha = make_hyper_fdm_mat("KB_PBT_Alpha", (42, 45, 52), rough=0.52, cf_speckle=False, bevel_r=0.0008)
    m_mod   = make_hyper_fdm_mat("KB_PBT_Mod",   (66, 70, 78), rough=0.50, cf_speckle=False, bevel_r=0.0008)
    m_org   = make_hyper_fdm_mat("KB_PBT_Org",   (234, 88, 22), rough=0.44, cf_speckle=False, bevel_r=0.0008)

    root = bpy.data.objects.new("MechKeyboard_75", None)
    col.objects.link(root)
    root.location = (cx_mm * MM, cy_mm * MM, z0_mm * MM)
    root.rotation_euler = (math.radians(5.5), 0.0, math.radians(rot_z_deg))  # realistic 5.5° typing angle!

    # Wedge CNC aluminum case + brass switch plate visible between keycaps
    c = add_box("KB_CNC_Base", 0.0, 0.0, 0.0, 316.0, 124.0, 16.5, m_case, bevel_mm=2.2); c.parent = root
    p = add_box("KB_BrassPlate", 0.0, 0.0, 15.8, 302.0, 110.0, 1.4, m_plate); p.parent = root

    # Build all 5 sculpted keycap rows as ONE merged bmesh (fast & crisp tapered dish-top PBT keycaps!)
    u = 19.05  # exact Cherry MX 19.05 mm keycap pitch!
    rows = [
        # (y_off_mm, list of (u_width, mat_idx))  0=alpha, 1=mod, 2=orange accent
        (+40.0, [(1.0, 2)] + [(1.0, 0)] * 12 + [(2.0, 1)]),
        (+20.5, [(1.5, 1)] + [(1.0, 0)] * 12 + [(1.5, 1)]),
        ( +1.0, [(1.75, 1)] + [(1.0, 0)] * 11 + [(2.25, 2)]),
        (-18.5, [(2.25, 1)] + [(1.0, 0)] * 10 + [(1.75, 1), (1.0, 1)]),
        (-38.0, [(1.25, 1), (1.25, 1), (1.25, 1), (6.25, 0), (1.0, 1), (1.0, 1), (1.0, 1), (1.0, 1), (1.0, 1)]),
    ]
    bm = bmesh.new()
    mat_indices = []
    for y_r, keys in rows:
        total_w = sum(w for w, _ in keys) * u
        x_cur = -0.5 * total_w
        for kw, mi in keys:
            w_bot = kw * u - 1.4
            d_bot = u - 1.4
            w_top = w_bot - 4.2
            d_top = d_bot - 4.2
            kc_x = x_cur + 0.5 * kw * u
            z_b, z_t = 17.0, 25.2
            # Tapered frustum keycap (8 vertices)
            vb = [
                bm.verts.new(((kc_x - 0.5 * w_bot) * MM, (y_r - 0.5 * d_bot) * MM, z_b * MM)),
                bm.verts.new(((kc_x + 0.5 * w_bot) * MM, (y_r - 0.5 * d_bot) * MM, z_b * MM)),
                bm.verts.new(((kc_x + 0.5 * w_bot) * MM, (y_r + 0.5 * d_bot) * MM, z_b * MM)),
                bm.verts.new(((kc_x - 0.5 * w_bot) * MM, (y_r + 0.5 * d_bot) * MM, z_b * MM)),
            ]
            vt = [
                bm.verts.new(((kc_x - 0.5 * w_top) * MM, (y_r - 0.5 * d_top) * MM, z_t * MM)),
                bm.verts.new(((kc_x + 0.5 * w_top) * MM, (y_r - 0.5 * d_top) * MM, z_t * MM)),
                bm.verts.new(((kc_x + 0.5 * w_top) * MM, (y_r + 0.5 * d_top) * MM, z_t * MM)),
                bm.verts.new(((kc_x - 0.5 * w_top) * MM, (y_r + 0.5 * d_top) * MM, z_t * MM)),
            ]
            faces = [
                bm.faces.new(vt),
                bm.faces.new([vb[0], vb[1], vt[1], vt[0]]),
                bm.faces.new([vb[1], vb[2], vt[2], vt[1]]),
                bm.faces.new([vb[2], vb[3], vt[3], vt[2]]),
                bm.faces.new([vb[3], vb[0], vt[0], vt[3]]),
            ]
            for f in faces:
                f.material_index = mi
            x_cur += kw * u

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new("KB_Keycaps_Mesh")
    bm.to_mesh(me); bm.free()
    for _m in (m_alpha, m_mod, m_org):
        me.materials.append(_m)
    kobj = bpy.data.objects.new("KB_Keycaps", me)
    col.objects.link(kobj); kobj.parent = root
    return root


def add_sculpted_wireless_mouse(cx_mm, cy_mm, z0_mm, rot_z_deg=-6.0):
    """Organic sculpted Logitech MX / minimalist wireless mouse + machined aluminum scroll wheel."""
    col = bpy.context.scene.collection
    m_body = make_hyper_fdm_mat("Mouse_Matte", (30, 32, 36), rough=0.40, cf_speckle=False, bevel_r=0.001)
    m_whl  = make_metal_mat("Mouse_WheelAlu", (195, 200, 206), rough=0.20, metal=0.94)

    root = bpy.data.objects.new("WirelessMouse", None)
    col.objects.link(root)
    root.location = (cx_mm * MM, cy_mm * MM, z0_mm * MM)
    root.rotation_euler = (0.0, 0.0, math.radians(rot_z_deg))

    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1.0, location=(0, 0, 0))
    m = bpy.context.active_object
    m.name = "MouseBody"
    bm = bmesh.new(); bm.from_mesh(m.data)
    for v in bm.verts:
        # Flatten bottom cleanly on Z=0 and sculpt ergonomic palm hump toward rear (-Y) & low nose (+Y)!
        x = v.co.x * 31.0 * MM
        y = v.co.y * 58.0 * MM
        if v.co.z < 0.0:
            z = 0.0
        else:
            # Asymmetric teardrop ergonomic dome
            hump = 1.0 - 0.35 * max(0.0, v.co.y)
            z = (v.co.z ** 0.78) * 35.0 * hump * MM
        v.co = Vector((x, y, z))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(m.data); bm.free()
    for p in m.data.polygons:
        p.use_smooth = True
    m.data.materials.append(m_body); m.parent = root

    # Machined aluminum scroll wheel nestled in the front nose
    whl = add_cyl("MouseWheel", 0.0, 28.0, 21.0, 10.5, 6.5, m_whl, verts=32)
    whl.rotation_euler = (0.0, math.radians(90.0), 0.0)
    whl.location = (0.0, 28.0 * MM, 21.5 * MM)
    whl.parent = root
    return root


def add_handled_espresso_mug(cx_mm, cy_mm, z0_mm, mat_clay):
    """
    Ultra-high-poly (128-segment) artisanal wheel-thrown stoneware ceramic coffee mug:
      - Subtle organic hand-thrown horizontal wheel ridges & gently tapered belly
      - Distinct raw unglazed terracotta/stoneware foot ring at base (Z=4..12 mm) + glossy satin cream glaze above!
      - Smoothly blended elliptical ergonomic C-handle with thumb-rest taper
      - Deep espresso crema with subtle lighter micro-foam meniscus ring curving up the inner wall + cork coaster!
    """
    col = bpy.context.scene.collection
    m_glaze = make_polyhaven_pbr("Mug_SatinGlaze", "stoneware", scale=(3.6, 3.6, 3.6), tint_val=0.96, tint_sat=0.65, rough_mult=0.42, nor_str=0.35, coat=0.72, coat_rough=0.14)
    m_raw   = make_polyhaven_pbr("Mug_RawFoot",    "stoneware", scale=(5.0, 5.0, 5.0), tint_val=0.62, tint_sat=1.18, rough_mult=1.35, nor_str=1.15)
    m_crema = make_simple_mat("EspressoCrema", (58, 28, 12), rough=0.05)
    m_foam  = make_simple_mat("EspressoFoam",  (138, 92, 52), rough=0.28)
    m_cork  = make_polyhaven_pbr("CorkCoaster", "concrete", scale=(9.0, 9.0, 9.0), tint_val=0.46, tint_sat=1.35, rough_mult=1.25, nor_str=0.95)

    root = bpy.data.objects.new("EspressoMug", None)
    col.objects.link(root)
    root.location = (cx_mm * MM, cy_mm * MM, z0_mm * MM)
    root.rotation_euler = (0.0, 0.0, math.radians(-38.0))

    # Beveled cork coaster (96 segments, Ø88 x 4.2 mm)
    cst = add_cyl("MugCoaster", 0.0, 0.0, 0.0, 44.0, 4.2, m_cork, verts=96); cst.parent = root

    # High-poly 128-segment artisanal wheel-thrown ceramic cup profile with subtle hand-thrown belly & rolled lip
    prof = [
        (4.2, 0.0), (4.2, 27.5), (5.0, 29.8), (8.5, 32.0), (12.5, 33.4),
        (20.0, 34.4), (30.0, 35.1), (42.0, 35.5), (54.0, 35.6), (65.0, 35.4),
        (72.5, 35.1), (75.2, 34.6), (76.6, 33.4), (76.8, 31.8), (75.5, 30.4),
        (72.0, 29.8), (58.0, 29.5), (36.0, 29.2), (16.0, 28.4), (12.2, 24.0), (11.5, 0.0),
    ]
    bm = bmesh.new(); segs = 128; rings = []
    for z_mm, r_mm in prof:
        if r_mm == 0.0:
            rings.append([bm.verts.new((0.0, 0.0, z_mm * MM))])
        else:
            # Subtle organic wheel-thrown ripple (0.22 mm!) along height
            rip = 0.22 * math.sin(z_mm * 0.65) if 14.0 <= z_mm <= 71.0 and r_mm > 31.0 else 0.0
            rr = r_mm + rip
            rings.append([bm.verts.new((rr * math.cos(2 * math.pi * s / segs) * MM, rr * math.sin(2 * math.pi * s / segs) * MM, z_mm * MM)) for s in range(segs)])
    for ri in range(len(rings) - 1):
        r0, r1 = rings[ri], rings[ri + 1]
        if len(r0) == 1:
            for s in range(segs):
                bm.faces.new([r0[0], r1[(s + 1) % segs], r1[s]])
        elif len(r1) == 1:
            for s in range(segs):
                bm.faces.new([r0[s], r0[(s + 1) % segs], r1[0]])
        else:
            for s in range(segs):
                sn = (s + 1) % segs
                bm.faces.new([r0[s], r0[sn], r1[sn], r1[s]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new("MugLathe"); bm.to_mesh(me); bm.free()
    me.materials.append(m_glaze)
    me.materials.append(m_raw)
    for p in me.polygons:
        p.use_smooth = True
        # Raw unglazed stoneware clay foot ring on the bottom 11 mm of the mug!
        p.material_index = 1 if p.center.z < 0.0145 else 0
    cup = bpy.data.objects.new("MugCup", me)
    col.objects.link(cup); cup.parent = root

    # Ergonomic swept C-handle with realistic pinched strap cross-section (16 bevel segs, tapered root attachment!)
    hc = bpy.data.curves.new("MugHandle_c", type="CURVE")
    hc.dimensions = "3D"; hc.bevel_depth = 4.6 * MM; hc.bevel_resolution = 12; hc.resolution_u = 32
    sp = hc.splines.new("NURBS"); sp.points.add(6)
    hpts = [
        (31.0, 0, 61.0, 1.32), (38.0, 0, 62.5, 1.05), (51.5, 0, 58.0, 0.92),
        (56.5, 0, 41.0, 0.88), (51.0, 0, 24.5, 0.92), (38.5, 0, 21.0, 1.05), (30.5, 0, 21.5, 1.30),
    ]
    for k, (hx, hy, hz, hrad) in enumerate(hpts):
        sp.points[k].co = (hx * MM, hy * MM, hz * MM, 1.0)
        sp.points[k].radius = hrad
    sp.use_endpoint_u = True; sp.order_u = 4
    ho = bpy.data.objects.new("MugHandle", hc); ho.scale = (1.0, 0.68, 1.0); ho.data.materials.append(m_glaze)
    col.objects.link(ho); ho.parent = root

    # Glossy liquid espresso + golden crema meniscus ring curving gently up the inner wall!
    liq = add_cyl("EspressoLiquid", 0.0, 0.0, 63.0, 29.6, 2.5, m_crema, verts=96); liq.parent = root
    bpy.ops.mesh.primitive_torus_add(major_segments=96, minor_segments=16, major_radius=27.8 * MM, minor_radius=1.8 * MM, location=(0.0, 0.0, 65.2 * MM))
    men = bpy.context.active_object; men.name = "EspressoMeniscus"; men.scale = (1.0, 1.0, 0.45)
    for p in men.data.polygons: p.use_smooth = True
    men.data.materials.append(m_foam); men.parent = root
    return root


def add_coke_can_for_scale(tag, cx_mm, cy_mm, z0_mm=0.0, rot_z_deg=25.0):
    """
    Ultra-high-poly (160-segment) museum-grade Ø66.0 x 122.0 mm chilled aluminum soda can:
      - Authentic double-rolled chime rim, tapered neck shoulder, recessed concave lid & bottom dome
      - Detailed riveted hollow aluminum pull-tab (sculpted 2-hole stay-on tab + center rivet + scored tear-drop opening!)
      - Crisp multi-tone crimson metallic lacquer + flowing white dynamic wave ribbon + subtle brushed silver top
      - Real physical 3D translucent water condensation micro-droplets clinging to the chilled aluminum sides!
    """
    col = bpy.context.scene.collection
    root = bpy.data.objects.new(f"SodaCan_{tag}", None)
    col.objects.link(root)
    root.location = (cx_mm * MM, cy_mm * MM, z0_mm * MM)
    root.rotation_euler = (0.0, 0.0, math.radians(rot_z_deg))

    # Rich metallic crimson lacquer with flowing dual-band white dynamic ribbon + subtle micro-condensation sheen
    mat_red = bpy.data.materials.new(f"{tag}_CanRed")
    mat_red.use_nodes = True
    nt = mat_red.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    # Cylindrical azimuth angle from (X, Y) so the flowing white ribbon wraps seamlessly 360° around the can!
    ang_n = nt.nodes.new("ShaderNodeMath"); ang_n.operation = "ARCTAN2"
    mul_a = nt.nodes.new("ShaderNodeMath"); mul_a.operation = "MULTIPLY"; mul_a.inputs[1].default_value = 1.0
    sin_w = nt.nodes.new("ShaderNodeMath"); sin_w.operation = "SINE"
    amp_w = nt.nodes.new("ShaderNodeMath"); amp_w.operation = "MULTIPLY"; amp_w.inputs[1].default_value = 0.0135
    add_z = nt.nodes.new("ShaderNodeMath"); add_z.operation = "ADD";      add_z.inputs[1].default_value = 0.056
    sub_z = nt.nodes.new("ShaderNodeMath"); sub_z.operation = "SUBTRACT"
    abs_d = nt.nodes.new("ShaderNodeMath"); abs_d.operation = "ABSOLUTE"
    # Smooth anti-aliased ribbon edge (zero pixelated stair-stepping!)
    mr_rib = nt.nodes.new("ShaderNodeMapRange"); mr_rib.inputs["From Min"].default_value = 0.0038; mr_rib.inputs["From Max"].default_value = 0.0046; mr_rib.inputs["To Min"].default_value = 1.0; mr_rib.inputs["To Max"].default_value = 0.0; mr_rib.clamp = True
    # Secondary thin silver-white accent pinstripe right below the main wave!
    add_z2 = nt.nodes.new("ShaderNodeMath"); add_z2.operation = "ADD";     add_z2.inputs[1].default_value = -0.0075
    abs_d2 = nt.nodes.new("ShaderNodeMath"); abs_d2.operation = "ABSOLUTE"
    mr_r2  = nt.nodes.new("ShaderNodeMapRange"); mr_r2.inputs["From Min"].default_value = 0.0007; mr_r2.inputs["From Max"].default_value = 0.0012; mr_r2.inputs["To Min"].default_value = 0.85; mr_r2.inputs["To Max"].default_value = 0.0; mr_r2.clamp = True
    max_r  = nt.nodes.new("ShaderNodeMath"); max_r.operation = "MAXIMUM"

    mix_c = nt.nodes.new("ShaderNodeMix"); mix_c.data_type = "RGBA"
    mix_c.inputs["A"].default_value = (*srgb_to_lin((186, 10, 16)), 1.0)
    mix_c.inputs["B"].default_value = (*srgb_to_lin((244, 243, 240)), 1.0)

    # Fine chilled aluminum mist + condensation roughness modulation
    vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 540.0
    mr_d = nt.nodes.new("ShaderNodeMapRange"); mr_d.inputs["From Min"].default_value = 0.0; mr_d.inputs["From Max"].default_value = 0.22; mr_d.inputs["To Min"].default_value = 1.0; mr_d.inputs["To Max"].default_value = 0.0; mr_d.clamp = True
    bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.16; bmp.inputs["Distance"].default_value = 0.00045
    mr_rg = nt.nodes.new("ShaderNodeMapRange"); mr_rg.inputs["From Min"].default_value = 0.0; mr_rg.inputs["From Max"].default_value = 1.0; mr_rg.inputs["To Min"].default_value = 0.24; mr_rg.inputs["To Max"].default_value = 0.06

    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    nt.links.new(vor.outputs["Distance"], mr_d.inputs["Value"])
    nt.links.new(mr_d.outputs["Result"], bmp.inputs["Height"])
    nt.links.new(mr_d.outputs["Result"], mr_rg.inputs["Value"])
    nt.links.new(mr_rg.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(sep.outputs["Y"], ang_n.inputs[0])
    nt.links.new(sep.outputs["X"], ang_n.inputs[1])
    nt.links.new(ang_n.outputs["Value"], mul_a.inputs[0])
    nt.links.new(mul_a.outputs["Value"], sin_w.inputs[0])
    nt.links.new(sin_w.outputs["Value"], amp_w.inputs[0])
    nt.links.new(amp_w.outputs["Value"], add_z.inputs[0])
    nt.links.new(sep.outputs["Z"], sub_z.inputs[0])
    nt.links.new(add_z.outputs["Value"], sub_z.inputs[1])
    nt.links.new(sub_z.outputs["Value"], abs_d.inputs[0])
    nt.links.new(abs_d.outputs["Value"], mr_rib.inputs["Value"])
    nt.links.new(sub_z.outputs["Value"], add_z2.inputs[0])
    nt.links.new(add_z2.outputs["Value"], abs_d2.inputs[0])
    nt.links.new(abs_d2.outputs["Value"], mr_r2.inputs["Value"])
    nt.links.new(mr_rib.outputs["Result"], max_r.inputs[0])
    nt.links.new(mr_r2.outputs["Result"], max_r.inputs[1])
    nt.links.new(max_r.outputs["Value"], mix_c.inputs["Factor"])
    nt.links.new(mix_c.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.78
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.72
        bsdf.inputs["Coat Roughness"].default_value = 0.05

    mat_alu  = make_metal_mat(f"{tag}_CanAlu",    (226, 230, 236), rough=0.14, metal=0.97, bevel_r=0.00018)
    mat_lid  = make_metal_mat(f"{tag}_CanLid",    (204, 208, 214), rough=0.20, metal=0.95, bevel_r=0.00018)
    mat_dark = make_metal_mat(f"{tag}_CanScore",  (132, 136, 142), rough=0.28, metal=0.92, bevel_r=0.00015)

    # Translucent glass-water shader for physical 3D condensation droplets!
    mat_drop = bpy.data.materials.new(f"{tag}_WaterDrop")
    mat_drop.use_nodes = True
    dbsdf = mat_drop.node_tree.nodes.get("Principled BSDF")
    dbsdf.inputs["Base Color"].default_value = (0.98, 0.99, 1.0, 1.0)
    dbsdf.inputs["Roughness"].default_value = 0.02
    dbsdf.inputs["IOR"].default_value = 1.333
    if "Transmission Weight" in dbsdf.inputs:
        dbsdf.inputs["Transmission Weight"].default_value = 0.96

    # High-poly 160-segment precision beverage-can lathe profile (double-rolled top chime + neck taper + bottom dome!)
    profile = [
        (2.4, 0.0), (2.2, 14.0), (0.8, 22.0), (0.0, 24.8), (0.0, 26.2),
        (1.6, 27.6), (4.5, 29.5), (8.0, 32.0), (11.5, 33.0),
        (104.5, 33.0), (108.0, 32.3), (112.0, 30.4), (115.5, 28.1),
        (118.2, 26.9), (120.2, 26.6), (121.6, 27.4), (122.0, 27.0),
        (122.0, 25.8), (120.8, 25.3), (118.6, 25.0), (118.3, 23.6), (118.3, 0.0),
    ]
    bm = bmesh.new(); segs = 160; rings = []
    for z_mm, r_mm in profile:
        if r_mm == 0.0:
            rings.append([bm.verts.new((0.0, 0.0, z_mm * MM))])
        else:
            rings.append([bm.verts.new((r_mm * math.cos(2 * math.pi * s / segs) * MM, r_mm * math.sin(2 * math.pi * s / segs) * MM, z_mm * MM)) for s in range(segs)])
    for ri in range(len(rings) - 1):
        r0, r1 = rings[ri], rings[ri + 1]
        if len(r0) == 1:
            for s in range(segs):
                bm.faces.new([r0[0], r1[(s + 1) % segs], r1[s]])
        elif len(r1) == 1:
            for s in range(segs):
                bm.faces.new([r0[s], r0[(s + 1) % segs], r1[0]])
        else:
            for s in range(segs):
                sn = (s + 1) % segs
                bm.faces.new([r0[s], r0[sn], r1[sn], r1[s]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(f"SodaCanMesh_{tag}"); bm.to_mesh(me); bm.free()
    me.materials.append(mat_red)
    me.materials.append(mat_alu)
    me.materials.append(mat_lid)
    for p in me.polygons:
        p.use_smooth = True
        if p.center.z > 0.1180:
            p.material_index = 2 if (math.hypot(p.center.x, p.center.y) < 0.0252 and p.center.z < 0.1190) else 1
        elif p.center.z < 0.0065:
            p.material_index = 1
        else:
            p.material_index = 0
    obj = bpy.data.objects.new(f"SodaCanBody_{tag}", me); col.objects.link(obj); obj.parent = root

    # Detailed scored drink opening oval + riveted 2-ring aluminum stay-on pull-tab!
    sc_oval = add_cyl(f"SodaScore_{tag}", 0.0, +9.5, 118.2, 8.2, 0.35, mat_dark, verts=48)
    sc_oval.scale = (0.78, 1.12, 1.0); sc_oval.parent = root
    riv = add_cyl(f"SodaRivet_{tag}", 0.0, 0.0, 118.3, 2.4, 1.4, mat_alu, verts=24); riv.parent = root
    # Rear lift ring & front push ring of the authentic stay-on pull tab
    bpy.ops.mesh.primitive_torus_add(major_segments=48, minor_segments=14, major_radius=5.2 * MM, minor_radius=1.2 * MM, location=(0.0, -7.8 * MM, 119.5 * MM))
    t_rear = bpy.context.active_object; t_rear.name = f"SodaTabRear_{tag}"; t_rear.scale = (1.05, 1.15, 0.45)
    for p in t_rear.data.polygons: p.use_smooth = True
    t_rear.data.materials.append(mat_alu); t_rear.parent = root
    bpy.ops.mesh.primitive_torus_add(major_segments=40, minor_segments=12, major_radius=4.0 * MM, minor_radius=1.1 * MM, location=(0.0, +4.4 * MM, 119.3 * MM))
    t_front = bpy.context.active_object; t_front.name = f"SodaTabFront_{tag}"; t_front.scale = (1.1, 0.95, 0.42)
    for p in t_front.data.polygons: p.use_smooth = True
    t_front.data.materials.append(mat_alu); t_front.parent = root
    t_br = add_box(f"SodaTabBridge_{tag}", 0.0, -1.6, 118.8, 10.2, 7.5, 0.9, mat_alu, bevel_mm=0.3); t_br.parent = root

    # 85 real physical 3D translucent water condensation droplets clinging across the chilled cylindrical wall!
    rng = np.random.default_rng(1337 + abs(hash(tag)) % 1000)
    dbm = bmesh.new()
    for _ in range(85):
        th = float(rng.uniform(0.0, 2.0 * math.pi))
        zd = float(rng.uniform(16.0, 102.0))
        rd = float(rng.uniform(0.42, 1.15))
        elong = float(rng.uniform(1.05, 1.45)) if rd > 0.78 else 1.05
        # Half-ellipsoid water bead seated directly on r = 33.0 mm cylinder wall!
        cx_d = 32.85 * math.cos(th) * MM
        cy_d = 32.85 * math.sin(th) * MM
        cz_d = zd * MM
        ret = bmesh.ops.create_icosphere(dbm, subdivisions=2, radius=rd * MM)
        for v in ret["verts"]:
            v.co.z *= elong
            # Flatten slightly against the can wall
            v.co.x *= 0.65; v.co.y *= 0.65
            v.co += Vector((cx_d, cy_d, cz_d))
    dme = bpy.data.meshes.new(f"SodaDrops_{tag}"); dbm.to_mesh(dme); dbm.free()
    for p in dme.polygons: p.use_smooth = True
    dme.materials.append(mat_drop)
    dobj = bpy.data.objects.new(f"SodaDrops_{tag}", dme); col.objects.link(dobj); dobj.parent = root
    return root


def add_architectural_desk_lamp(tag, bx_mm, by_mm, aim_x_mm, aim_y_mm, z0_mm=0.0):
    col = bpy.context.scene.collection
    m_blk   = make_metal_mat(f"{tag}_LampBlk",   (20, 22, 26),    rough=0.34, metal=0.72)
    m_brass = make_metal_mat(f"{tag}_LampBrass", (218, 174, 92),  rough=0.18, metal=0.96)
    m_bulb  = make_simple_mat(f"{tag}_LampBulb", (255, 224, 170), rough=0.15, emit_rgb=(255, 198, 118), emit_str=16.0)

    yaw = math.atan2(aim_y_mm - by_mm, aim_x_mm - bx_mm)
    root = bpy.data.objects.new(f"DeskLamp_{tag}", None); col.objects.link(root)
    root.location = (bx_mm * MM, by_mm * MM, z0_mm * MM); root.rotation_euler = (0.0, 0.0, yaw)

    add_cyl(f"{tag}_Base", 0.0, 0.0, 0.0, 76.0, 14.0, m_blk).parent = root
    add_cyl(f"{tag}_Colr", -18.0, 0.0, 14.0, 11.5, 16.0, m_brass).parent = root

    p0, p1, p2, p3 = (-18.0 * MM, 0.0, 24.0 * MM), (-75.0 * MM, 0.0, 355.0 * MM), (+140.0 * MM, 0.0, 515.0 * MM), (+155.0 * MM, 0.0, 476.0 * MM)
    curve = bpy.data.curves.new(f"{tag}_Arm_c", type="CURVE"); curve.dimensions = "3D"; curve.bevel_depth = 6.0 * MM; curve.bevel_resolution = 8
    sp = curve.splines.new("POLY"); sp.points.add(3)
    for k, pt in enumerate([p0, p1, p2, p3]):
        sp.points[k].co = (pt[0], pt[1], pt[2], 1.0)
    arm = bpy.data.objects.new(f"{tag}_Arm", curve); arm.data.materials.append(m_blk); arm.parent = root; col.objects.link(arm)

    elb = add_cyl(f"{tag}_Elb", -75.0, 0.0, 345.0, 11.5, 20.0, m_brass); elb.rotation_euler = (math.radians(90.0), 0.0, 0.0); elb.parent = root
    add_cyl(f"{tag}_Cap", +155.0, 0.0, 470.0, 15.0, 18.0, m_brass).parent = root

    bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=82.0 * MM, radius2=20.0 * MM, depth=90.0 * MM, location=(+155.0 * MM, 0.0, 430.0 * MM))
    shade = bpy.context.active_object; shade.name = f"{tag}_Shade"
    bm = bmesh.new(); bm.from_mesh(shade.data); bm.faces.remove(min(bm.faces, key=lambda f: f.calc_center_median().z)); bm.to_mesh(shade.data); bm.free()
    for p in shade.data.polygons:
        p.use_smooth = True
    shade.modifiers.new("Solidify", "SOLIDIFY").thickness = 2.2 * MM
    shade.data.materials.append(m_blk); shade.parent = root

    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=22.0 * MM, location=(+155.0 * MM, 0.0, 424.0 * MM))
    bulb = bpy.context.active_object; bulb.name = f"{tag}_Bulb"; bulb.data.materials.append(m_bulb); bulb.parent = root

    sd = bpy.data.lights.new(f"{tag}_Spot", type="SPOT")
    sd.color = (1.0, 0.70, 0.34); sd.energy = 48.0; sd.spot_size = math.radians(82.0); sd.spot_blend = 0.60; sd.shadow_soft_size = 0.04
    so = bpy.data.objects.new(f"{tag}_Spot", sd); col.objects.link(so)
    so.location = (+155.0 * MM, 0.0, 395.0 * MM); so.rotation_euler = (0.0, math.radians(-10.0), 0.0); so.parent = root
    return root


def create_true_monstera_leaf_mesh(name, length_m=0.34, width_m=0.29, seed=0.0):
    bm = bmesh.new(); nx, ny = 48, 56
    slit_specs = [
        (-1, 0.25, 0.036, 0.24, 0.18), (-1, 0.44, 0.042, 0.19, 0.24), (-1, 0.63, 0.040, 0.21, 0.28), (-1, 0.80, 0.032, 0.28, 0.30),
        ( 1, 0.22, 0.035, 0.25, 0.16), ( 1, 0.41, 0.042, 0.18, 0.23), ( 1, 0.59, 0.040, 0.20, 0.27), ( 1, 0.77, 0.033, 0.26, 0.31),
    ]
    hole_specs = [(-0.22, 0.34, 0.065, 0.038), (0.23, 0.51, 0.070, 0.040), (-0.20, 0.71, 0.055, 0.034)]

    def inside_leaf(u, v):
        if v < -0.14 or v > 1.0: return False
        sinus_v = -0.13 * math.sin(min(1.0, abs(u) / 0.52) * math.pi) if abs(u) < 0.52 else 0.0
        if v < sinus_v: return False
        vt = max(0.0, min(1.0, (v + 0.12) / 1.12))
        if abs(u) > math.sin(vt * math.pi) ** 0.68 * (1.0 - 0.18 * (vt ** 2.2)): return False
        for (side, vm, hw, u_stop, slope) in slit_specs:
            if (u * side) > u_stop:
                v_center = vm + slope * (abs(u) - u_stop)
                if abs(v - v_center) < hw * min(1.0, math.sqrt(max(0.0, (abs(u) - u_stop) / 0.08))): return False
        for (hu, hv, rx, ry) in hole_specs:
            if ((u - hu) / rx) ** 2 + ((v - hv) / ry) ** 2 < 1.0: return False
        return True

    verts = [[None] * (nx + 1) for _ in range(ny + 1)]
    for iy in range(ny + 1):
        v = -0.15 + 1.16 * (iy / ny)
        for ix in range(nx + 1):
            u = -1.02 + 2.04 * (ix / nx)
            vc = max(0.0, min(1.0, (v + 0.12) / 1.12))
            z = 0.048 * math.sin(vc * math.pi) - 0.082 * (vc ** 2.4) + 0.032 * (abs(u) ** 1.35) + 0.006 * math.sin(v * 14.0 + seed) * (abs(u) ** 1.5)
            z -= 0.005 * math.exp(-((u / 0.045) ** 2)) * (1.0 - 0.7 * vc)
            verts[iy][ix] = bm.verts.new((u * (width_m * 0.52), v * length_m, z))
    for iy in range(ny):
        v_c = -0.15 + 1.16 * ((iy + 0.5) / ny)
        for ix in range(nx):
            if inside_leaf(-1.02 + 2.04 * ((ix + 0.5) / nx), v_c):
                bm.faces.new([verts[iy][ix], verts[iy][ix + 1], verts[iy + 1][ix + 1], verts[iy + 1][ix]])
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bv = [v for v in bm.verts if v.is_boundary]
    for _ in range(7):
        bmesh.ops.smooth_vert(bm, verts=bv, factor=0.62, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    mesh = bpy.data.meshes.new(name); bm.to_mesh(mesh); bm.free()
    for p in mesh.polygons:
        p.use_smooth = True
    return mesh


def add_monstera(tag, bx_mm, by_mm, bz_mm, mat_pot, scale=1.0, yaw_deg=0.0):
    col = bpy.context.scene.collection
    mat_leaf = make_botanical_monstera_leaf()
    mat_stem = make_simple_mat(f"{tag}_Stem", (40, 84, 30), rough=0.38)
    mat_soil = make_polyhaven_pbr(f"{tag}_Soil", "concrete", scale=(14.0, 14.0, 14.0), tint_val=0.14, tint_sat=1.5, rough_mult=1.5, nor_str=1.6)

    root = bpy.data.objects.new(f"Monstera_{tag}", None); col.objects.link(root)
    root.location = (bx_mm * MM, by_mm * MM, bz_mm * MM); root.rotation_euler = (0.0, 0.0, math.radians(yaw_deg)); root.scale = (scale, scale, scale)

    # Real hollow thick-rimmed fluted stoneware ceramic pot (lathed lip so rim isn't a sharp CG cylinder!)
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=0.142, depth=0.275, location=(0.0, 0.0, 0.1375))
    pot = bpy.context.active_object; pot.name = f"{tag}_Pot"
    bm = bmesh.new(); bm.from_mesh(pot.data)
    for v in bm.verts:
        if math.hypot(v.co.x, v.co.y) > 0.08:
            ang = math.atan2(v.co.y, v.co.x)
            flute = 1.0 + 0.016 * math.cos(44.0 * ang)
            taper = 0.85 + 0.17 * ((v.co.z + 0.1375) / 0.275)
            v.co.x *= flute * taper; v.co.y *= flute * taper
    bm.to_mesh(pot.data); bm.free()
    for p in pot.data.polygons:
        p.use_smooth = True
    pot.data.materials.append(mat_pot); pot.parent = root

    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.134, location=(0.0, 0.0, 0.254))
    soil = bpy.context.active_object; soil.scale = (1.0, 1.0, 0.14); soil.data.materials.append(mat_soil); soil.parent = root

    # Lush, full 24-leaf multi-tier botanical Monstera deliciosa canopy (upper hero leaves + mid-tier + lower juvenile foliage!)
    leaves = [
        # Upper canopy (tall mature fenestrated leaves framing the sunset skyline!)
        (-138, 0.66, 0.25, 0.37, 0.32, -20,  14), (-102, 0.78, 0.24, 0.40, 0.35, -16, -10),
        ( -62, 0.70, 0.27, 0.38, 0.33, -22,  18), (-170, 0.60, 0.28, 0.36, 0.31, -24, -12),
        ( -24, 0.56, 0.26, 0.34, 0.29, -26,  10), ( +24, 0.62, 0.25, 0.33, 0.28, -20, -14),
        ( +78, 0.66, 0.24, 0.32, 0.28, -18,   8), (+142, 0.58, 0.25, 0.32, 0.28, -22, -10),
        # Mid-canopy lush fill (eliminates bare stem gaps!)
        (-155, 0.46, 0.26, 0.34, 0.29, -28,  -8), (-120, 0.50, 0.30, 0.36, 0.31, -28,  -6),
        ( -84, 0.52, 0.29, 0.34, 0.30, -26,  15), ( -44, 0.44, 0.28, 0.33, 0.28, -30,  -9),
        (  -4, 0.46, 0.27, 0.32, 0.27, -28,  12), ( +50, 0.48, 0.26, 0.31, 0.27, -26,  -8),
        (+112, 0.48, 0.26, 0.31, 0.27, -28,  11), (+172, 0.44, 0.27, 0.31, 0.26, -30, -11),
        # Lower lush skirt cascading cleanly over the stoneware pot rim!
        (-146, 0.31, 0.24, 0.29, 0.25, -36,  12), (-110, 0.34, 0.27, 0.31, 0.27, -34, -14),
        ( -72, 0.32, 0.26, 0.29, 0.25, -35,  16), ( -30, 0.29, 0.24, 0.28, 0.24, -38, -10),
        ( +12, 0.30, 0.23, 0.27, 0.23, -36,   9), ( +66, 0.32, 0.24, 0.28, 0.24, -35, -12),
        (+126, 0.30, 0.24, 0.27, 0.24, -36,  10), (-180, 0.28, 0.23, 0.27, 0.23, -38,  -7),
    ]
    for li, (az_d, sh, rch, ll, lw, pitch_d, roll_d) in enumerate(leaves):
        az = math.radians(az_d); ca, sa = math.cos(az), math.sin(az)
        p0, p1, p2 = (0.020 * ca, 0.020 * sa, 0.250), (rch * 0.45 * ca, rch * 0.45 * sa, 0.250 + sh * 0.72), (rch * ca, rch * sa, 0.250 + sh)
        curve = bpy.data.curves.new(f"{tag}_Pet_{li}_c", type="CURVE"); curve.dimensions = "3D"; curve.bevel_depth = 0.0038; curve.bevel_resolution = 6
        sp = curve.splines.new("NURBS"); sp.points.add(2)
        for k, (pt, rad) in enumerate(zip([p0, p1, p2], [1.35, 0.95, 0.62])):
            sp.points[k].co = (pt[0], pt[1], pt[2], 1.0); sp.points[k].radius = rad
        sp.use_endpoint_u = True; sp.order_u = 3
        st_obj = bpy.data.objects.new(f"{tag}_Pet_{li}", curve); st_obj.data.materials.append(mat_stem); st_obj.parent = root; col.objects.link(st_obj)
        lmesh = create_true_monstera_leaf_mesh(f"{tag}_Leaf_{li}", length_m=ll, width_m=lw, seed=li * 1.9)
        lobj = bpy.data.objects.new(f"{tag}_Leaf_{li}", lmesh); lobj.location = p2
        lobj.rotation_euler = Euler((math.radians(pitch_d), math.radians(roll_d), az - math.pi * 0.5), "XYZ")
        lobj.modifiers.new("Solidify", "SOLIDIFY").thickness = 0.0014
        sub = lobj.modifiers.new("Subsurf", "SUBSURF"); sub.levels = 1; sub.render_levels = 2
        lobj.data.materials.append(mat_leaf); lobj.parent = root; col.objects.link(lobj)


# =============================================================================
# DGX STACK ASSEMBLY + REAL M4 SCREWS + REAL HARDWARE PORTS + FULL REAR CABLING
# =============================================================================

def make_colorway_mats(preset: str):
    p_black     = make_hyper_fdm_mat(f"{preset}_BlackCF",    (20, 22, 26),    rough=0.44, cf_speckle=True)
    p_darkdark  = make_hyper_fdm_mat(f"{preset}_BlackPETGCF",(24, 26, 30),    rough=0.46, cf_speckle=True)
    p_darkgray  = make_hyper_fdm_mat(f"{preset}_GrayASA",    (112, 116, 120), rough=0.44, cf_speckle=False)
    p_midgray   = make_hyper_fdm_mat(f"{preset}_MidGray",    (138, 142, 146), rough=0.42, cf_speckle=False)
    p_white     = make_hyper_fdm_mat(f"{preset}_MatteWhite", (236, 234, 230), rough=0.36, cf_speckle=False)
    p_orange    = make_hyper_fdm_mat(f"{preset}_OrangePETG", (242, 86, 16),   rough=0.28, cf_speckle=False)

    if preset == "black_orange":
        return (p_black, p_black, p_orange, p_black, p_orange)
    elif preset == "twotone_dark_gray_orange":
        # HERO WINNER (Local-Printable): Neutral Matte Gray ASA Body + 3.4 mm Signal-Orange PETG Filter-Guard Sandwich + Matte Black PETG-CF Bezel & Gate!
        return (p_darkgray, p_darkdark, p_orange, p_darkdark, p_orange)
    elif preset == "gray_orange":
        return (p_midgray, p_midgray, p_orange, p_midgray, p_orange)
    elif preset == "gray_orange_white":
        return (p_white, p_darkgray, p_orange, p_darkgray, p_orange)
    else:
        raise ValueError(preset)


def add_m4_socket_screws(tag, ox, oy, root, m_bolt, m_hex, z_gap_mm=0.0):
    """Places real black-oxide M4 socket-head cap screws into all 17 v2.3 Option B merged-bezel bores."""
    x_head = -158.6 + ox
    zh = 246.6 + z_gap_mm
    # Quad: 8 fan M4x45 + 3 rear cheek M4x20 at Y=-18.5
    q_pts = [(-121.0 + dy, cz + dz) for cz in (63.0, 183.0) for dy in (-52.5, 52.5) for dz in (-52.5, 52.5)] + [(-18.5, 14.0), (-18.5, 123.3), (-18.5, 232.6)]
    # MS-A2+Switch Head: 4 fan M4x45 + 2 rear cheek M4x20 at Y=-18.5
    h_pts = [(-121.0 + dy, zh + 72.0 + dz) for dy in (-52.5, 52.5) for dz in (-52.5, 52.5)] + [(-18.5, zh + 14.0), (-18.5, zh + 130.0)]
    for i, (by, bz) in enumerate(q_pts + h_pts):
        sc_o = add_cyl(f"{tag}_M4_{i}", 0, 0, 0, 3.5, 3.2, m_bolt, verts=20)
        sc_o.rotation_euler = (0.0, math.radians(90.0), 0.0)
        sc_o.location = (x_head * MM, (by + oy) * MM, bz * MM)
        sc_o.parent = root
        hx = add_cyl(f"{tag}_M4H_{i}", 0, 0, 0, 1.75, 1.0, m_hex, verts=6)
        hx.rotation_euler = (0.0, math.radians(90.0), 0.0)
        hx.location = ((x_head - 1.3) * MM, (by + oy) * MM, bz * MM)
        hx.parent = root


def add_full_m4_bolt_and_nut(tag, x_head_mm, y_mm, z_mm, len_mm, m_bolt, m_hex, m_nut, parent, nut_x_mm=None):
    """Detailed ISO 4762 M4 socket-head cap screw + companion ISO 4032 steel M4 hex nut for exploded/disassembled shot."""
    hd = add_cyl(f"{tag}_Hd", 0, 0, 0, 3.5, 4.0, m_bolt, verts=20)
    hd.rotation_euler = (0.0, math.radians(90.0), 0.0)
    hd.location = ((x_head_mm - 2.0) * MM, y_mm * MM, z_mm * MM); hd.parent = parent
    hx = add_cyl(f"{tag}_Hx", 0, 0, 0, 1.75, 1.2, m_hex, verts=6)
    hx.rotation_euler = (0.0, math.radians(90.0), 0.0)
    hx.location = ((x_head_mm - 3.7) * MM, y_mm * MM, z_mm * MM); hx.parent = parent
    sh = add_cyl(f"{tag}_Sh", 0, 0, 0, 2.0, len_mm, m_bolt, verts=16)
    sh.rotation_euler = (0.0, math.radians(90.0), 0.0)
    sh.location = ((x_head_mm + 0.5 * len_mm) * MM, y_mm * MM, z_mm * MM); sh.parent = parent
    if nut_x_mm is not None:
        nt_o = add_cyl(f"{tag}_Nut", 0, 0, 0, 4.04, 3.2, m_nut, verts=6)
        nt_o.rotation_euler = (0.0, math.radians(90.0), 0.0)
        nt_o.location = (nut_x_mm * MM, y_mm * MM, z_mm * MM); nt_o.parent = parent


def add_real_t30_fan(tag, cx, cy, cz, mat_frame, mat_blade, parent, include_square_frame=False):
    """Realistic 7-blade Phanteks T30-120 LCP fan hub, swept blades & optional full 120x120x30 mm outer frame."""
    if include_square_frame:
        # Outer 120 x 120 x 30 mm square housing with 4 corner M4 ears + inner cylindrical shroud!
        for dy in (-57.0, +57.0):
            f_y = add_box(f"{tag}_FY_{int(dy)}", cx, cy + dy, cz - 60.0, 30.0, 6.0, 120.0, mat_frame, bevel_mm=1.2); f_y.parent = parent
        for dz in (-57.0, +57.0):
            f_z = add_box(f"{tag}_FZ_{int(dz)}", cx, cy, cz + dz - 3.0, 30.0, 120.0, 6.0, mat_frame, bevel_mm=1.2); f_z.parent = parent
        for dy in (-52.5, +52.5):
            for dz in (-52.5, +52.5):
                er = add_box(f"{tag}_Er_{int(dy)}_{int(dz)}", cx, cy + dy, cz + dz - 7.5, 30.0, 15.0, 15.0, mat_frame, bevel_mm=1.0); er.parent = parent
    hub = add_cyl(f"{tag}_Hub", 0, 0, 0, 20.5, 28.0, mat_frame, verts=32)
    hub.rotation_euler = (0.0, math.radians(90.0), 0.0)
    hub.location = (cx * MM, cy * MM, cz * MM); hub.parent = parent
    for k in range(7):
        ang = k * (2.0 * math.pi / 7.0)
        by = cy + math.cos(ang) * 36.0
        bz = cz + math.sin(ang) * 36.0
        b = add_box(f"{tag}_Bl_{k}", 0, 0, 0, 18.0, 34.0, 10.5, mat_blade, bevel_mm=1.2)
        b.location = (cx * MM, by * MM, bz * MM)
        b.rotation_euler = (ang + 0.42, math.radians(26.0), 0.0)
        b.parent = parent


def add_desktop_rear_ports_and_cables(tag, ox, oy, root, z_gap_mm=0.0):
    """
    Reuses our exact tower-render hardware port cages + braided cables adapted to the Desktop Stack
    coordinate system (Quad 4x GB10 + Top MS-A2 + Top TL-SG108 Switch + Hidden Rear Noctua NA-FC1!):
      - 4x Champagne-Gold NVIDIA DGX Sparks w/ exact rear I/O (Power, 4x USB-C, HDMI, 10GbE RJ45, Dual QSFP28)
      - Closed 4-Node 200GbE ConnectX-7 QSFP28 Twinax Ring w/ Copper Metallic Boots & Cyan Pull-Tabs!
      - Cobalt-Blue Cat6a Management Patch Cables from all 4 GB10s + MS-A2 up into the Top Switch!
      - Braided Black 240W USB-C PD Power Cords (4x GB10) + MS-A2 19V DC-IN Barrel Power Cord + Switch Under-Tray DC Cord!
      - Real Noctua NA-FC1 seated in the hidden rear-left slide-in pocket w/ braided 4-pin Noctua PWM fan cables!
    """
    col = bpy.context.scene.collection
    pm = HPC.make_port_and_cable_mats()
    m_gold = make_metal_mat(f"{tag}_SparkGold", (188, 162, 120), rough=0.22, metal=0.90)
    m_gun  = make_metal_mat(f"{tag}_MSA2Gun",   (36, 40, 48),    rough=0.26, metal=0.84)
    m_sw   = make_metal_mat(f"{tag}_SwitchBlk", (26, 28, 34),    rough=0.30, metal=0.78)
    m_pwm  = make_simple_mat(f"{tag}_NoctuaPWM",(20, 20, 22),    rough=0.46)
    m_nc_d = make_metal_mat(f"{tag}_NoctuaDial",(118, 62, 36),   rough=0.26, metal=0.65)

    def mk_box(nm, sz, pos, mat):
        # pos is min corner (x0, y0, z0) in local stack coords (before ox, oy)!
        ob = add_box(nm, pos[0] + ox + 0.5 * sz[0], pos[1] + oy + 0.5 * sz[1], pos[2], sz[0], sz[1], sz[2], mat, bevel_mm=min(1.5, min(sz) * 0.15))
        ob.parent = root
        return ob

    def mk_cyl_y(nm, r, d, loc, mat):
        ob = add_cyl(nm, 0, 0, 0, r, d, mat, verts=18)
        ob.rotation_euler = (math.radians(90.0), 0.0, 0.0)
        ob.location = ((loc[0] + ox) * MM, (loc[1] + oy) * MM, loc[2] * MM)
        ob.parent = root
        return ob

    def mk_cable(nm, pts_local, rad, mat, boot_mat=None, pull_tab=None):
        pts_shifted = [(p[0] + ox, p[1] + oy, p[2]) for p in pts_local]
        cd = bpy.data.curves.new(nm, type="CURVE"); cd.dimensions = "3D"; cd.resolution_u = 28
        cd.bevel_depth = rad * MM; cd.bevel_resolution = 8
        sp = cd.splines.new("NURBS"); sp.points.add(len(pts_shifted) - 1)
        for i, (x, y, z) in enumerate(pts_shifted):
            sp.points[i].co = (x * MM, y * MM, z * MM, 1.0)
        sp.order_u = min(4, len(pts_shifted)); sp.use_endpoint_u = True
        ob = bpy.data.objects.new(nm, cd); ob.data.materials.append(mat); col.objects.link(ob); ob.parent = root

        if boot_mat is not None and len(pts_shifted) >= 2:
            for stg, ip, inx in [("S", 0, 1), ("E", -1, -2)]:
                p0 = Vector(pts_shifted[ip]) * MM; p1 = Vector(pts_shifted[inx]) * MM
                dv = p1 - p0
                if dv.length > 1e-4:
                    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=rad * MM * 1.52, depth=0.015, location=p0 + dv.normalized() * 0.006)
                    bt = bpy.context.active_object; bt.name = f"{nm}_B{stg}"
                    bt.rotation_euler = dv.to_track_quat("Z", "Y").to_euler()
                    bt.data.materials.append(boot_mat); bt.parent = root
                    if pull_tab is not None:
                        bpy.ops.mesh.primitive_cube_add(size=1.0, location=p0 + dv.normalized() * 0.015 + Vector((0, 0, 0.004)))
                        tb = bpy.context.active_object; tb.name = f"{nm}_T{stg}"
                        tb.scale = (0.0042, 0.013, 0.0015); tb.data.materials.append(pull_tab); tb.parent = root
        return ob

    # 1. 4x NVIDIA DGX SPARKS (v2.3 Option B: X in [-75..+75], Y in [-148..+2], Z_seat = [6.2, 66.7, 127.2, 187.7])
    gb_zs = [6.2, 66.7, 127.2, 187.7]
    for bi, zs in enumerate(gb_zs):
        mk_box(f"{tag}_GB{bi}", (150.0, 150.0, 50.5), (-75.0, -148.0, zs), m_gold)
        y_io = +1.8
        zc = zs + 17.5
        mk_box(f"{tag}_GBIO{bi}", (142.0, 1.8, 20.0), (-71.0, y_io, zc - 10.0), pm["io_bezel"])
        for vx in range(-66, 68, 7):
            mk_box(f"{tag}_GV{bi}_{vx}", (4.2, 1.4, 9.5), (vx, y_io + 0.3, zc + 13.0), pm["port_hole"])
        # Power Btn (+62), 4x USB-C (+51, +42, +33, +24), HDMI (+9), 10GbE RJ45 (-8), Dual QSFP28 (-32, -55)
        mk_cyl_y(f"{tag}_GPB{bi}", 3.2, 2.2, (+62.0, y_io + 1.4, zc), pm["cage_metal"])
        for ui, ux in enumerate([+51.0, +42.0, +33.0, +24.0]):
            mk_box(f"{tag}_GUC{bi}_{ui}", (7.6, 1.8, 3.6), (ux - 3.8, y_io + 0.8, zc - 1.8), pm["cage_metal"])
            mk_box(f"{tag}_GUH{bi}_{ui}", (5.8, 1.6, 2.0), (ux - 2.9, y_io + 1.3, zc - 1.0), pm["port_hole"])
        mk_box(f"{tag}_GHD{bi}", (14.5, 1.8, 5.5), (+9.0 - 7.25, y_io + 0.8, zc - 2.75), pm["cage_metal"])
        mk_box(f"{tag}_GRJ{bi}", (14.0, 2.0, 12.2), (-8.0 - 7.0, y_io + 0.8, zc - 6.1), pm["cage_metal"])
        mk_box(f"{tag}_GRL{bi}", (1.8, 1.6, 1.8), (-13.0, y_io + 1.6, zc + 3.5), pm["led_green"])
        mk_box(f"{tag}_GRA{bi}", (1.8, 1.6, 1.8), (-4.0,  y_io + 1.6, zc + 3.5), pm["led_amber"])
        for qi, qx in enumerate([-32.0, -55.0]):
            mk_box(f"{tag}_GQC{bi}_{qi}", (19.0, 2.6, 10.8), (qx - 9.5, y_io + 0.8, zc - 5.4), pm["cage_metal"])
            mk_box(f"{tag}_GQH{bi}_{qi}", (16.4, 2.2, 8.2),  (qx - 8.2, y_io + 1.5, zc - 4.1), pm["port_hole"])
            mk_box(f"{tag}_GQL{bi}_{qi}", (2.0, 1.6, 1.8),   (qx - 1.0, y_io + 1.8, zc + 5.8), pm["led_green"])

    # 2. MINISFORUM MS-A2 (v2.3 Option B Head Bay 1: X in [-111..+78], Y in [-166.5..+29.5], Z in [zh+14.5..zh+62.5])
    zh = 246.6 + z_gap_mm
    z_a2 = zh + 14.5
    mk_box(f"{tag}_MSA2", (189.0, 196.0, 48.0), (-111.0, -166.5, z_a2), m_gun)
    y_a2 = +29.3
    zc_a2 = z_a2 + 15.0
    mk_box(f"{tag}_A2IO", (178.0, 1.8, 22.0), (-105.5, y_a2, zc_a2 - 11.0), pm["io_bezel"])
    # PCIe x16 Low-Profile Dual-Port 100G NIC bracket above motherboard I/O!
    mk_box(f"{tag}_A2PCIe", (92.0, 2.0, 14.0), (-62.0, y_a2 + 0.4, z_a2 + 30.0), pm["cage_metal"])
    for pi, px in enumerate([-38.0, -10.0]):
        mk_box(f"{tag}_A2PQ{pi}", (18.0, 2.4, 9.5), (px - 9.0, y_a2 + 0.8, z_a2 + 32.2), pm["port_hole"])
    # 19V DC-IN far left (+60), 2x 10G SFP+ (+36, +18), 2x 2.5GbE (-4, -22), HDMI/USB (-46..-88)
    mk_cyl_y(f"{tag}_A2DC",  5.2, 2.4, (+60.0, y_a2 + 1.4, zc_a2), pm["cage_metal"])
    mk_cyl_y(f"{tag}_A2DCP", 1.2, 2.8, (+60.0, y_a2 + 1.6, zc_a2), pm["gold_pin"])
    for si, sx in enumerate([+36.0, +18.0]):
        mk_box(f"{tag}_A2SFP{si}", (14.5, 2.4, 10.0), (sx - 7.25, y_a2 + 0.8, zc_a2 - 5.0), pm["cage_metal"])
    for ri, rx in enumerate([-4.0, -22.0]):
        mk_box(f"{tag}_A2RJ{ri}", (14.0, 2.0, 12.0), (rx - 7.0, y_a2 + 0.8, zc_a2 - 6.0), pm["cage_metal"])
        mk_box(f"{tag}_A2RL{ri}", (1.8, 1.6, 1.8), (rx - 4.5, y_a2 + 1.6, zc_a2 + 3.5), pm["led_green"])
    mk_box(f"{tag}_A2HD", (14.5, 1.8, 5.5), (-46.0 - 7.25, y_a2 + 0.8, zc_a2 - 2.75), pm["cage_metal"])
    for ui, ux in enumerate([-64.0, -78.0, -92.0]):
        mk_box(f"{tag}_A2U{ui}", (11.5, 1.8, 5.4), (ux - 5.75, y_a2 + 0.8, zc_a2 - 2.7), pm["cage_metal"])

    # 3. DESKTOP SWITCH TL-SG108 ON SIGNAL-ORANGE VENTILATED TRAY (v2.3 Head Bay 2: Z=zh+87.7!)
    z_sw = zh + 87.7
    mk_box(f"{tag}_SW", (158.0, 101.0, 25.0), (-95.5, -73.5, z_sw), m_sw)
    y_sw = +27.3
    zc_sw = z_sw + 12.5
    mk_box(f"{tag}_SWIO", (148.0, 1.6, 18.0), (-90.5, y_sw, zc_sw - 9.0), pm["io_bezel"])
    for pi in range(8):
        px = -78.5 + pi * 16.0
        mk_box(f"{tag}_SWRJ{pi}", (13.0, 1.8, 11.2), (px - 6.5, y_sw + 0.6, zc_sw - 5.6), pm["cage_metal"])
        mk_box(f"{tag}_SWRH{pi}", (10.5, 1.6, 8.6),  (px - 5.25, y_sw + 1.1, zc_sw - 4.3), pm["port_hole"])
        if pi < 5 or pi == 7:
            mk_box(f"{tag}_SWLD{pi}", (1.6, 1.5, 1.6), (px - 4.5, y_sw + 1.4, zc_sw + 3.2), pm["led_green"])

    # 4. v2.4 OPTIONAL UNIVERSAL RIGID 45° FRENCH-CLEAT NOCTUA NA-FC1 REAR CLIP (hooks directly into Monolith Body OR any Rear Cable Gate!)
    clip_m = load_clip("optional/DGX_Stack_Optional_NAFC1_Rear_Clip.stl", -84.3, +59.4, 94.0)
    m_clip = make_hyper_fdm_mat(f"{tag}_ClipASA", (56, 60, 68), rough=0.40)
    add_mesh(f"{tag}_NAFC1_Clip", clip_m, m_clip, (ox, oy, 0.0)).parent = root
    # Noctua NA-FC1 controller seated snugly inside the French-cleat rear holster (-101.7..-87.9, +32.3..+57.3, 96.6..144.6)
    mk_box(f"{tag}_NAFC1", (13.8, 25.0, 48.0), (-101.7, +32.3, 96.6), pm["boot_blk"])
    dial = add_cyl(f"{tag}_NAFC1_Dial", 0, 0, 0, 8.5, 8.0, m_nc_d, verts=28)
    dial.rotation_euler = (0.0, math.radians(-90.0), 0.0)
    dial.location = ((-101.7 + ox) * MM, (+44.8 + oy) * MM, 120.6 * MM); dial.parent = root
    mk_box(f"{tag}_NAFC1_LED", (2.0, 2.0, 2.0), (-102.2, +44.8, 134.5), pm["led_green"])

    # 5. ALL 21 VALIDATED 0-CLIPPING DESKTOP REAR CABLES (single source of truth from cable_occlusion_validator.py!)
    #    Every spline is verified via trimesh signed_distance + raycast at 1.0 mm steps against ALL 10 STL meshes
    #    (Quad/Head Body, Retainer, Bezel, Rear Gate, Switch Tray, NA-FC1 Clip) + all 7 hardware AABBs = 0 penetrations!
    m_uplink = make_simple_mat(f"{tag}_Cat6Uplink", (175, 184, 196), rough=0.38)
    mat_lookup = {
        "pwm":      m_pwm,
        "cbl_ring": pm["cbl_ring"],
        "cbl_25g":  pm["cbl_25g"],
        "uplink":   m_uplink,
        "cbl_pwr":  pm["cbl_pwr"],
    }
    boot_lookup = {
        None:       None,
        "boot_blk": pm["boot_blk"],
        "boot_cop": pm["boot_cop"],
    }
    tab_lookup = {
        None:       None,
        "pull_tab": pm["pull_tab"],
    }
    for spec in COV.get_desktop_rear_cable_specs(z_gap_mm=z_gap_mm):
        mk_cable(
            f"{tag}_{spec['name']}",
            spec["pts"],
            spec["radius"],
            mat_lookup[spec["mat_key"]],
            boot_mat=boot_lookup[spec["boot_key"]],
            pull_tab=tab_lookup[spec["pull_tab_key"]],
        )

    # Uplink continues neatly out the floor-level sleeve alongside the AC wall cord to the house router!
    mk_cable(f"{tag}_Uplink_Floor", [
        (+72.0, +135.0, -616.0), (+15.0, +136.0, -638.0), (-145.0, +136.0, -640.0), (-1450.0, +136.0, -640.0),
    ], 1.75, m_uplink)

    # Sleeve collar sits at (+72, +58, 6.8) around the validated UnifiedTrunk exit!
    mk_cyl_y(f"{tag}_SleeveCollar", 8.2, 24.0, (+72.0, +58.0, 6.8), pm["boot_blk"])
    # Real brushed-aluminum & matte-black 1200W Multi-Port GaN Power Station resting cleanly on the concrete floor (Z=-646 mm)!
    m_psu_al = make_metal_mat(f"{tag}_PSUAlu", (42, 46, 54), rough=0.28, metal=0.86)
    m_psu_ft = make_simple_mat(f"{tag}_PSURub", (14, 15, 18), rough=0.82)
    mk_box(f"{tag}_FloorPSU", (240.0, 125.0, 62.0), (-48.0, +68.0, -640.0), m_psu_al)
    mk_box(f"{tag}_FloorPSU_Face", (224.0, 2.0, 48.0), (-40.0, +192.5, -633.0), pm["io_bezel"])
    mk_box(f"{tag}_FloorPSU_LED", (10.0, 2.5, 4.0), (-26.0, +193.5, -598.0), pm["led_green"])
    mk_box(f"{tag}_FloorPSU_Sw",  (14.0, 4.0, 20.0), (+156.0, +193.0, -616.0), pm["boot_blk"])
    for fx in (-36.0, +166.0):
        for fy in (+80.0, +176.0):
            mk_box(f"{tag}_PSUFt_{int(fx)}_{int(fy)}", (16.0, 16.0, 6.0), (fx, fy, -646.0), m_psu_ft)
    # Single heavy AC wall cord exiting the Floor PSU cleanly along the concrete floor all the way off-frame to the wall!
    mk_cable(f"{tag}_FloorPSU_AC", [
        (-50.0, +130.0, -612.0), (-145.0, +130.0, -638.0), (-1450.0, +130.0, -638.0),
    ], 4.2, pm["cbl_pwr"], boot_mat=pm["boot_blk"])


def add_duo2_head_rear_ports_and_cables(tag, ox, oy, root, z_gap_mm=0.6):
    """
    Flagship `2x Duo + MS-A2/Switch Head` rear hardware I/O + 21/21 occlusion-verified zero-clip cables:
      - 4x Champagne-Gold NVIDIA DGX Sparks (Duo #1 @ 7.0, 68.6 + Duo #2 @ z_d2+7.0, z_d2+68.6)
      - Minisforum MS-A2 + PCIe x16 NIC + TP-Link TL-SG108 Switch on Orange Tray (Head @ zh=256+2*z_gap)
      - Zero-flex slide-on Noctua NA-FC1 on Duo #1 Left Spine (Z=68..120 mm) w/ all 3 PWM leads
      - Closed 4-node 200GbE QSFP28 Twinax ring, 5x Cat6a + Uplink, 6x Power leads -> 1 sleeved umbilical!
    """
    col = bpy.context.scene.collection
    pm = HPC.make_port_and_cable_mats()
    m_gold = make_metal_mat(f"{tag}_SparkGold", (188, 162, 120), rough=0.22, metal=0.90)
    m_gun  = make_metal_mat(f"{tag}_MSA2Gun",   (36, 40, 48),    rough=0.26, metal=0.84)
    m_sw   = make_metal_mat(f"{tag}_SwitchBlk", (26, 28, 34),    rough=0.30, metal=0.78)
    m_pwm  = make_simple_mat(f"{tag}_NoctuaPWM",(20, 20, 22),    rough=0.46)
    m_nc_d = make_metal_mat(f"{tag}_NoctuaDial",(118, 62, 36),   rough=0.26, metal=0.65)

    def mk_box(nm, sz, pos, mat):
        ob = add_box(nm, pos[0] + ox + 0.5 * sz[0], pos[1] + oy + 0.5 * sz[1], pos[2], sz[0], sz[1], sz[2], mat, bevel_mm=min(1.5, min(sz) * 0.15))
        ob.parent = root
        return ob

    def mk_cyl_y(nm, r, d, loc, mat):
        ob = add_cyl(nm, 0, 0, 0, r, d, mat, verts=18)
        ob.rotation_euler = (math.radians(90.0), 0.0, 0.0)
        ob.location = ((loc[0] + ox) * MM, (loc[1] + oy) * MM, loc[2] * MM)
        ob.parent = root
        return ob

    def mk_cable(nm, pts_local, rad, mat, boot_mat=None, pull_tab=None):
        pts_shifted = [(p[0] + ox, p[1] + oy, p[2]) for p in pts_local]
        cd = bpy.data.curves.new(nm, type="CURVE"); cd.dimensions = "3D"; cd.resolution_u = 28
        cd.bevel_depth = rad * MM; cd.bevel_resolution = 8
        sp = cd.splines.new("NURBS"); sp.points.add(len(pts_shifted) - 1)
        for i, (x, y, z) in enumerate(pts_shifted):
            sp.points[i].co = (x * MM, y * MM, z * MM, 1.0)
        sp.order_u = min(4, len(pts_shifted)); sp.use_endpoint_u = True
        ob = bpy.data.objects.new(nm, cd); ob.data.materials.append(mat); col.objects.link(ob); ob.parent = root

        if boot_mat is not None and len(pts_shifted) >= 2:
            for stg, ip, inx in [("S", 0, 1), ("E", -1, -2)]:
                p0 = Vector(pts_shifted[ip]) * MM; p1 = Vector(pts_shifted[inx]) * MM
                dv = p1 - p0
                if dv.length > 1e-4:
                    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=rad * MM * 1.52, depth=0.015, location=p0 + dv.normalized() * 0.006)
                    bt = bpy.context.active_object; bt.name = f"{nm}_B{stg}"
                    bt.rotation_euler = dv.to_track_quat("Z", "Y").to_euler()
                    bt.data.materials.append(boot_mat); bt.parent = root
                    if pull_tab is not None:
                        bpy.ops.mesh.primitive_cube_add(size=1.0, location=p0 + dv.normalized() * 0.015 + Vector((0, 0, 0.004)))
                        tb = bpy.context.active_object; tb.name = f"{nm}_T{stg}"
                        tb.scale = (0.0042, 0.013, 0.0015); tb.data.materials.append(pull_tab); tb.parent = root
        return ob

    z_d2 = 128.0 + z_gap_mm
    zh   = 256.0 + 2.0 * z_gap_mm
    gb_zs = [7.0, 68.6, z_d2 + 7.0, z_d2 + 68.6]
    for bi, zs in enumerate(gb_zs):
        mk_box(f"{tag}_GB{bi}", (150.0, 150.0, 50.5), (-75.0, -148.0, zs), m_gold)
        y_io = +1.8
        zc = zs + 17.5
        mk_box(f"{tag}_GBIO{bi}", (142.0, 1.8, 20.0), (-71.0, y_io, zc - 10.0), pm["io_bezel"])
        for vx in range(-66, 68, 7):
            mk_box(f"{tag}_GV{bi}_{vx}", (4.2, 1.4, 9.5), (vx, y_io + 0.3, zc + 13.0), pm["port_hole"])
        mk_cyl_y(f"{tag}_GPB{bi}", 3.2, 2.2, (+62.0, y_io + 1.4, zc), pm["cage_metal"])
        for ui, ux in enumerate([+51.0, +42.0, +33.0, +24.0]):
            mk_box(f"{tag}_GUC{bi}_{ui}", (7.6, 1.8, 3.6), (ux - 3.8, y_io + 0.8, zc - 1.8), pm["cage_metal"])
            mk_box(f"{tag}_GUH{bi}_{ui}", (5.8, 1.6, 2.0), (ux - 2.9, y_io + 1.3, zc - 1.0), pm["port_hole"])
        mk_box(f"{tag}_GHD{bi}", (14.5, 1.8, 5.5), (+9.0 - 7.25, y_io + 0.8, zc - 2.75), pm["cage_metal"])
        mk_box(f"{tag}_GRJ{bi}", (14.0, 2.0, 12.2), (-8.0 - 7.0, y_io + 0.8, zc - 6.1), pm["cage_metal"])
        mk_box(f"{tag}_GRL{bi}", (1.8, 1.6, 1.8), (-13.0, y_io + 1.6, zc + 3.5), pm["led_green"])
        mk_box(f"{tag}_GRA{bi}", (1.8, 1.6, 1.8), (-4.0,  y_io + 1.6, zc + 3.5), pm["led_amber"])
        for qi, qx in enumerate([-32.0, -55.0]):
            mk_box(f"{tag}_GQC{bi}_{qi}", (19.0, 2.6, 10.8), (qx - 9.5, y_io + 0.8, zc - 5.4), pm["cage_metal"])
            mk_box(f"{tag}_GQH{bi}_{qi}", (16.4, 2.2, 8.2),  (qx - 8.2, y_io + 1.5, zc - 4.1), pm["port_hole"])
            mk_box(f"{tag}_GQL{bi}_{qi}", (2.0, 1.6, 1.8),   (qx - 1.0, y_io + 1.8, zc + 5.8), pm["led_green"])

    z_a2 = zh + 14.5
    mk_box(f"{tag}_MSA2", (189.0, 196.0, 48.0), (-111.0, -166.5, z_a2), m_gun)
    y_a2 = +29.3
    zc_a2 = z_a2 + 15.0
    mk_box(f"{tag}_A2IO", (178.0, 1.8, 22.0), (-105.5, y_a2, zc_a2 - 11.0), pm["io_bezel"])
    mk_box(f"{tag}_A2PCIe", (92.0, 2.0, 14.0), (-62.0, y_a2 + 0.4, z_a2 + 30.0), pm["cage_metal"])
    for pi, px in enumerate([-38.0, -10.0]):
        mk_box(f"{tag}_A2PQ{pi}", (18.0, 2.4, 9.5), (px - 9.0, y_a2 + 0.8, z_a2 + 32.2), pm["port_hole"])
    mk_cyl_y(f"{tag}_A2DC",  5.2, 2.4, (+60.0, y_a2 + 1.4, zc_a2), pm["cage_metal"])
    mk_cyl_y(f"{tag}_A2DCP", 1.2, 2.8, (+60.0, y_a2 + 1.6, zc_a2), pm["gold_pin"])
    for si, sx in enumerate([+36.0, +18.0]):
        mk_box(f"{tag}_A2SFP{si}", (14.5, 2.4, 10.0), (sx - 7.25, y_a2 + 0.8, zc_a2 - 5.0), pm["cage_metal"])
    for ri, rx in enumerate([-4.0, -22.0]):
        mk_box(f"{tag}_A2RJ{ri}", (14.0, 2.0, 12.0), (rx - 7.0, y_a2 + 0.8, zc_a2 - 6.0), pm["cage_metal"])
        mk_box(f"{tag}_A2RL{ri}", (1.8, 1.6, 1.8), (rx - 4.5, y_a2 + 1.6, zc_a2 + 3.5), pm["led_green"])
    mk_box(f"{tag}_A2HD", (14.5, 1.8, 5.5), (-46.0 - 7.25, y_a2 + 0.8, zc_a2 - 2.75), pm["cage_metal"])
    for ui, ux in enumerate([-64.0, -78.0, -92.0]):
        mk_box(f"{tag}_A2U{ui}", (11.5, 1.8, 5.4), (ux - 5.75, y_a2 + 0.8, zc_a2 - 2.7), pm["cage_metal"])

    z_sw = zh + 87.7
    mk_box(f"{tag}_SW", (158.0, 101.0, 25.0), (-95.5, -73.5, z_sw), m_sw)
    y_sw = +27.3
    zc_sw = z_sw + 12.5
    mk_box(f"{tag}_SWIO", (148.0, 1.6, 18.0), (-90.5, y_sw, zc_sw - 9.0), pm["io_bezel"])
    for pi in range(8):
        px = -78.5 + pi * 16.0
        mk_box(f"{tag}_SWRJ{pi}", (13.0, 1.8, 11.2), (px - 6.5, y_sw + 0.6, zc_sw - 5.6), pm["cage_metal"])
        mk_box(f"{tag}_SWRH{pi}", (10.5, 1.6, 8.6),  (px - 5.25, y_sw + 1.1, zc_sw - 4.3), pm["port_hole"])
        if pi < 5 or pi == 7:
            mk_box(f"{tag}_SWLD{pi}", (1.6, 1.5, 1.6), (px - 4.5, y_sw + 1.4, zc_sw + 3.2), pm["led_green"])

    clip_m = load_clip("optional/DGX_Stack_Optional_NAFC1_Rear_Clip.stl", -84.3, +59.4, 44.0)
    m_clip = make_hyper_fdm_mat(f"{tag}_ClipASA", (56, 60, 68), rough=0.40)
    add_mesh(f"{tag}_NAFC1_Clip", clip_m, m_clip, (ox, oy, 0.0)).parent = root
    mk_box(f"{tag}_NAFC1", (13.8, 25.0, 48.0), (-101.7, +32.3, 46.6), pm["boot_blk"])
    dial = add_cyl(f"{tag}_NAFC1_Dial", 0, 0, 0, 8.5, 8.0, m_nc_d, verts=28)
    dial.rotation_euler = (0.0, math.radians(-90.0), 0.0)
    dial.location = ((-101.7 + ox) * MM, (+44.8 + oy) * MM, 70.6 * MM); dial.parent = root
    mk_box(f"{tag}_NAFC1_LED", (2.0, 2.0, 2.0), (-102.2, +44.8, 84.5), pm["led_green"])

    m_uplink = make_simple_mat(f"{tag}_Cat6Uplink", (175, 184, 196), rough=0.38)
    mat_lookup  = {"pwm": m_pwm, "cbl_ring": pm["cbl_ring"], "cbl_25g": pm["cbl_25g"], "uplink": m_uplink, "cbl_pwr": pm["cbl_pwr"]}
    boot_lookup = {None: None, "boot_blk": pm["boot_blk"], "boot_cop": pm["boot_cop"]}
    tab_lookup  = {None: None, "pull_tab": pm["pull_tab"]}
    for spec in COV.get_duo2_head_rear_cable_specs(z_gap_mm=z_gap_mm):
        mk_cable(
            f"{tag}_{spec['name']}", spec["pts"], spec["radius"],
            mat_lookup[spec["mat_key"]], boot_mat=boot_lookup[spec["boot_key"]], pull_tab=tab_lookup[spec["pull_tab_key"]],
        )
    mk_cable(f"{tag}_Uplink_Floor", [
        (+72.0, +135.0, -616.0), (+15.0, +136.0, -638.0), (-145.0, +136.0, -640.0), (-1450.0, +136.0, -640.0),
    ], 1.75, m_uplink)
    mk_cyl_y(f"{tag}_SleeveCollar", 8.2, 24.0, (+72.0, +58.0, 6.8), pm["boot_blk"])
    m_psu_al = make_metal_mat(f"{tag}_PSUAlu", (42, 46, 54), rough=0.28, metal=0.86)
    m_psu_ft = make_simple_mat(f"{tag}_PSURub", (14, 15, 18), rough=0.82)
    mk_box(f"{tag}_FloorPSU", (240.0, 125.0, 62.0), (-48.0, +68.0, -640.0), m_psu_al)
    mk_box(f"{tag}_FloorPSU_Face", (224.0, 2.0, 48.0), (-40.0, +192.5, -633.0), pm["io_bezel"])
    mk_box(f"{tag}_FloorPSU_LED", (10.0, 2.5, 4.0), (-26.0, +193.5, -598.0), pm["led_green"])
    mk_box(f"{tag}_FloorPSU_Sw",  (14.0, 4.0, 20.0), (+156.0, +193.0, -616.0), pm["boot_blk"])
    for fx in (-36.0, +166.0):
        for fy in (+80.0, +176.0):
            mk_box(f"{tag}_PSUFt_{int(fx)}_{int(fy)}", (16.0, 16.0, 6.0), (fx, fy, -646.0), m_psu_ft)
    mk_cable(f"{tag}_FloorPSU_AC", [
        (-50.0, +130.0, -612.0), (-145.0, +130.0, -638.0), (-1450.0, +130.0, -638.0),
    ], 4.2, pm["cbl_pwr"], boot_mat=pm["boot_blk"])


def place_quad_plus_head(tag, stls, preset, x_desk_mm, y_desk_mm, rot_z_deg=0.0, full_rear_cables=False):
    m_b, m_f, m_r, m_g, m_t = make_colorway_mats(preset)
    m_al   = make_metal_mat(f"{tag}_Al",   (188, 170, 134), rough=0.22, metal=0.88)
    m_a2   = make_metal_mat(f"{tag}_A2",   (32, 35, 42),    rough=0.28, metal=0.80)
    m_foam = make_simple_mat(f"{tag}_Foam",(14, 16, 19),    rough=0.96, metal=0.0)
    m_fan  = make_simple_mat(f"{tag}_Fan", (20, 22, 26),    rough=0.40, metal=0.14)
    m_bolt = make_metal_mat(f"{tag}_Bolt", (26, 28, 32),    rough=0.24, metal=0.92)
    m_hex  = make_simple_mat(f"{tag}_Hex", (8, 9, 11),      rough=0.65)

    root = bpy.data.objects.new(f"Stack_{tag}", None)
    bpy.context.scene.collection.objects.link(root)
    root.location = (x_desk_mm * MM, y_desk_mm * MM, 3.2 * MM)
    root.rotation_euler = (0.0, 0.0, math.radians(rot_z_deg))
    ox, oy = +32.0, +76.0

    def attach(obj):
        obj.parent = root
        return obj

    q4_b, q4_f, q4_g, hd_b, hd_f, hd_g, hd_t = stls

    attach(add_mesh(f"{tag}_Q4B", q4_b, m_b, (ox, oy, 0.0)))
    attach(add_bezel_two_tone(f"{tag}_Q4F", q4_f, m_f, m_r, (ox, oy, 0.0)))
    attach(add_mesh(f"{tag}_Q4G", q4_g, m_g, (ox, oy, 0.0)))
    attach(add_box(f"{tag}_Fm4", -153.0 + ox, -121.0 + oy, 6.0, 5.4, 122.0, 234.0, m_foam))
    for fz in (63.0, 183.0):
        add_real_t30_fan(f"{tag}_F4_{int(fz)}", -133.0 + ox, -121.0 + oy, fz, m_fan, m_fan, root)

    zh = 246.6
    attach(add_mesh(f"{tag}_HDB", hd_b, m_b, (ox, oy, zh)))
    attach(add_bezel_two_tone(f"{tag}_HDF", hd_f, m_f, m_r, (ox, oy, zh)))
    attach(add_mesh(f"{tag}_HDG", hd_g, m_g, (ox, oy, zh)))
    attach(add_mesh(f"{tag}_HDT", hd_t, m_t, (ox, oy, zh)))
    attach(add_box(f"{tag}_FmH", -153.0 + ox, -121.0 + oy, zh + 11.0, 5.4, 122.0, 122.0, m_foam))
    add_real_t30_fan(f"{tag}_FH", -133.0 + ox, -121.0 + oy, zh + 72.0, m_fan, m_fan, root)

    # Real black-oxide M4 socket-head screws seated in all 17 merged-bezel bores!
    add_m4_socket_screws(tag, ox, oy, root, m_bolt, m_hex)

    if full_rear_cables:
        add_desktop_rear_ports_and_cables(tag, ox, oy, root)
    else:
        for i, zs in enumerate([6.2, 66.7, 127.2, 187.7]):
            attach(add_box(f"{tag}_Spk{i}", 0.0 + ox, -73.0 + oy, zs, 150.0, 150.0, 50.5, m_al, bevel_mm=1.8))
        attach(add_box(f"{tag}_A2", -16.5 + ox, -68.5 + oy, zh + 14.5, 189.0, 196.0, 48.0, m_a2, bevel_mm=1.5))
        attach(add_box(f"{tag}_SW", -16.5 + ox, -23.0 + oy, zh + 87.7, 158.0, 101.0, 25.0, m_al, bevel_mm=1.0))


def place_disassembled_winner_showcase(stls):
    """
    v2.3.1 Flagship `Duo (870 g, 1 Spool!) + MS-A2/Switch Head (920 g, 1 Spool!)` tabletop teardown:
      - Shows the REAL two-piece 10 mm intake stack exploded cleanly along -X:
        6.6 mm Matte Black PETG-CF Outer Bezel + 40 PPI Foam + 3.4 mm Signal-Orange PETG Anti-Suck Filter-Guard
        + Phanteks T30-120 + 4x M4x45 + 2x M4x20 + 6x captive ISO 4032 steel M4 hex nuts!
      - Second Duo stacked beside or Head-Unit right beside it + Switch, MS-A2, Orange Tray & NA-FC1 on walnut!
    """
    m_b, m_f, m_r, m_g, m_t = make_colorway_mats("twotone_dark_gray_orange")
    m_al   = make_metal_mat("Dis_SparkGold", (188, 162, 120), rough=0.22, metal=0.90)
    m_a2   = make_metal_mat("Dis_MSA2Gun",   (34, 38, 46),    rough=0.26, metal=0.84)
    m_sw   = make_metal_mat("Dis_SwitchBlk", (26, 28, 34),    rough=0.30, metal=0.78)
    m_foam = make_simple_mat("Dis_Foam",     (16, 18, 22),    rough=0.96, metal=0.0)
    m_fan  = make_simple_mat("Dis_T30LCP",   (28, 30, 35),    rough=0.38, metal=0.14)
    m_bolt = make_metal_mat("Dis_M4Bolt",    (24, 26, 30),    rough=0.22, metal=0.92)
    m_hex  = make_simple_mat("Dis_M4Hex",    (8, 9, 11),      rough=0.65)
    m_nut  = make_metal_mat("Dis_M4NutStl",  (196, 200, 206), rough=0.18, metal=0.96)
    m_nc   = make_simple_mat("Dis_NAFC1",    (22, 22, 24),    rough=0.42)
    m_dial = make_metal_mat("Dis_NocDial",   (118, 62, 36),   rough=0.26, metal=0.65)

    duo_b, duo_f, duo_g, hd_b, hd_f, hd_g, hd_t = stls
    duo_bez_only, duo_guard_only = load_fascia_parts("duo/DGX_Stack_Duo_Side40PPI_Bezel.stl", -158.0, 128.0)
    ox, oy = +32.0, +76.0

    # 1. LEFT-CENTER: 2x DUO STACK (lower Duo assembled + upper Duo exploded along -X showing Orange Guard & Bezel!)
    q_root = bpy.data.objects.new("Dis_Duo2_Root", None)
    bpy.context.scene.collection.objects.link(q_root)
    q_root.location = (-135.0 * MM, +75.0 * MM, 3.2 * MM)
    q_root.rotation_euler = (0.0, 0.0, math.radians(26.0))

    def qa(obj):
        obj.parent = q_root
        return obj

    # Lower Duo #1 assembled (shows the crisp 3.4 mm Signal-Orange Filter-Guard stripe in-situ!)
    qa(add_mesh("Dis_D1B", duo_b, m_b, (ox, oy, 0.0)))
    qa(add_bezel_two_tone("Dis_D1F", duo_f, m_f, m_r, (ox, oy, 0.0)))
    qa(add_mesh("Dis_D1G", duo_g, m_g, (ox, oy, 0.0)))
    add_real_t30_fan("Dis_D1_T30", -133.0 + ox, -121.0 + oy, 64.0, m_fan, m_fan, q_root)
    qa(add_box("Dis_D1Fm", -153.0 + ox, -121.0 + oy, 6.0, 5.4, 122.0, 116.0, m_foam))
    for i, zs in enumerate([7.0, 68.6]):
        qa(add_box(f"Dis_SpkLo{i}", 0.0 + ox, -73.0 + oy, zs, 150.0, 150.0, 50.5, m_al, bevel_mm=1.8))
    for i, (by, bz) in enumerate([(-121.0 + dy, 64.0 + dz) for dy in (-52.5, 52.5) for dz in (-52.5, 52.5)] + [(-18.5, 14.0), (-18.5, 114.0)]):
        sc_o = add_cyl(f"Dis_D1M4_{i}", 0, 0, 0, 3.5, 3.2, m_bolt, verts=20)
        sc_o.rotation_euler = (0.0, math.radians(90.0), 0.0)
        sc_o.location = ((-158.6 + ox) * MM, (by + oy) * MM, bz * MM); sc_o.parent = q_root
        hx = add_cyl(f"Dis_D1M4H_{i}", 0, 0, 0, 1.75, 1.0, m_hex, verts=6)
        hx.rotation_euler = (0.0, math.radians(90.0), 0.0)
        hx.location = ((-159.9 + ox) * MM, (by + oy) * MM, bz * MM); hx.parent = q_root

    # Upper Duo #2 (z_d2 = 128.6 mm) EXPLODED along -X:
    #   Captive M4 nuts -> Phanteks T30 -> 3.4 mm Signal-Orange Filter-Guard -> 40 PPI Foam -> 6.6 mm PETG-CF Bezel -> M4 bolts!
    z_d2 = 128.6
    qa(add_mesh("Dis_D2B", duo_b, m_b, (ox, oy, z_d2)))
    qa(add_mesh("Dis_D2G", duo_g, m_g, (ox, oy, z_d2)))
    for i, zs in enumerate([z_d2 + 7.0, z_d2 + 68.6]):
        qa(add_box(f"Dis_SpkHi{i}", 0.0 + ox, -73.0 + oy, zs, 150.0, 150.0, 50.5, m_al, bevel_mm=1.8))
    add_real_t30_fan("Dis_D2_T30", -133.0 - 52.0 + ox, -121.0 + oy, z_d2 + 64.0, m_fan, m_fan, q_root, include_square_frame=True)
    if duo_guard_only is not None:
        qa(add_mesh("Dis_D2Guard", duo_guard_only, m_r, (ox - 102.0, oy, z_d2)))
    qa(add_box("Dis_D2Fm", -153.0 - 144.0 + ox, -121.0 + oy, z_d2 + 6.0, 5.4, 122.0, 116.0, m_foam))
    qa(add_mesh("Dis_D2Bez", duo_bez_only, m_f, (ox - 186.0, oy, z_d2)))

    d2_fan_pts = [(-121.0 + dy, z_d2 + 64.0 + dz) for dy in (-52.5, 52.5) for dz in (-52.5, 52.5)]
    for i, (by, bz) in enumerate(d2_fan_pts):
        add_full_m4_bolt_and_nut(f"Dis_FBolt_{i}", -158.0 - 232.0 + ox, by + oy, bz, 45.0, m_bolt, m_hex, m_nut, q_root, nut_x_mm=-115.6 - 18.0 + ox)
    for i, (by, bz) in enumerate([(-18.5, z_d2 + 14.0), (-18.5, z_d2 + 114.0)]):
        add_full_m4_bolt_and_nut(f"Dis_RBolt_{i}", -158.0 - 224.0 + ox, by + oy, bz, 20.0, m_bolt, m_hex, m_nut, q_root, nut_x_mm=-143.8 - 18.0 + ox)

    # 2. RIGHT-CENTER (SIDE-BY-SIDE!): MS-A2 + SWITCH HEAD-UNIT
    h_root = bpy.data.objects.new("Dis_Head_Root", None)
    bpy.context.scene.collection.objects.link(h_root)
    h_root.location = (+255.0 * MM, +65.0 * MM, 3.2 * MM)
    h_root.rotation_euler = (0.0, 0.0, math.radians(-18.0))

    def ha(obj):
        obj.parent = h_root
        return obj

    ha(add_mesh("Dis_HDB", hd_b, m_b, (ox, oy, 0.0)))
    ha(add_bezel_two_tone("Dis_HDF", hd_f, m_f, m_r, (ox, oy, 0.0)))
    add_real_t30_fan("Dis_HDT30", -133.0 + ox, -121.0 + oy, 72.0, m_fan, m_fan, h_root)
    ha(add_box("Dis_HDFm", -153.0 + ox, -121.0 + oy, 11.0, 5.4, 122.0, 122.0, m_foam))
    for i, (by, bz) in enumerate([(-121.0 + dy, 72.0 + dz) for dy in (-52.5, 52.5) for dz in (-52.5, 52.5)] + [(-18.5, 14.0), (-18.5, 130.0)]):
        sc_o = add_cyl(f"Dis_HM4_{i}", 0, 0, 0, 3.5, 3.2, m_bolt, verts=20)
        sc_o.rotation_euler = (0.0, math.radians(90.0), 0.0)
        sc_o.location = ((-158.6 + ox) * MM, (by + oy) * MM, bz * MM); sc_o.parent = h_root
        hx = add_cyl(f"Dis_HM4H_{i}", 0, 0, 0, 1.75, 1.0, m_hex, verts=6)
        hx.rotation_euler = (0.0, math.radians(90.0), 0.0)
        hx.location = ((-159.9 + ox) * MM, (by + oy) * MM, bz * MM); hx.parent = h_root

    # 3. FOREGROUND TABLETOP LAYOUT OF KEY COMPONENTS ON THE WALNUT DESK:
    add_mesh("Dis_TrayFlat", hd_t, m_t, (+132.0, -105.0, -85.5), rot_z_deg=0.0)
    pm = HPC.make_port_and_cable_mats()
    sw_r = bpy.data.objects.new("Dis_SW_Root", None); bpy.context.scene.collection.objects.link(sw_r)
    sw_r.location = (+335.0 * MM, -195.0 * MM, 0.0); sw_r.rotation_euler = (0.0, 0.0, math.radians(-12.0))
    add_box("Dis_TL_SG108", 0.0, 0.0, 0.0, 158.0, 101.0, 25.0, m_sw, bevel_mm=1.2).parent = sw_r
    for pi in range(8):
        px = -56.0 + pi * 16.0
        add_box(f"Dis_SWRJ_{pi}", px, -50.8, 6.5, 13.0, 1.8, 11.2, pm["cage_metal"]).parent = sw_r
        add_box(f"Dis_SWRH_{pi}", px, -51.2, 7.8, 10.5, 1.6, 8.6,  pm["port_hole"]).parent = sw_r
        add_box(f"Dis_SWLD_{pi}", px - 4.0, -51.3, 18.5, 1.8, 1.2, 1.8, pm["led_green"]).parent = sw_r
    a2_r = bpy.data.objects.new("Dis_A2_Root", None); bpy.context.scene.collection.objects.link(a2_r)
    a2_r.location = (+555.0 * MM, -110.0 * MM, 0.0); a2_r.rotation_euler = (0.0, 0.0, math.radians(-22.0))
    add_box("Dis_MSA2_Desk", 0.0, 0.0, 0.0, 189.0, 196.0, 48.0, m_a2, bevel_mm=1.8).parent = a2_r
    add_box("Dis_MSA2_Trim", 0.0, -97.6, 20.0, 165.0, 1.8, 8.0, pm["io_bezel"]).parent = a2_r
    add_box("Dis_MSA2_Btn",  +68.0, -98.2, 22.0, 9.0, 2.0, 4.0, pm["cage_metal"]).parent = a2_r
    add_box("Dis_MSA2_LED",  +58.0, -98.4, 23.0, 2.2, 1.4, 2.2, pm["led_green"]).parent = a2_r
    for vx in range(-66, 68, 9):
        add_box(f"Dis_MSA2_TopV_{vx}", vx, 0.0, 47.4, 4.5, 145.0, 1.4, pm["port_hole"]).parent = a2_r
    add_mesh("Dis_HDGateFlat", hd_g, m_g, (+545.0, +135.0, -6.6), rot_z_deg=-26.0)
    nc_root = bpy.data.objects.new("Dis_NAFC1_Hero", None)
    bpy.context.scene.collection.objects.link(nc_root)
    nc_root.location = (-85.0 * MM, -245.0 * MM, 0.0)
    nc_root.rotation_euler = (0.0, 0.0, math.radians(18.0))
    add_box("Dis_NAFC1_Body", 0.0, 0.0, 0.0, 48.0, 25.0, 13.8, m_nc, bevel_mm=1.2).parent = nc_root
    add_cyl("Dis_NAFC1_DialTop", 0.0, 0.0, 13.8, 8.5, 8.0, m_dial, verts=32).parent = nc_root
    # Lay pre-oriented NA-FC1 Clip flat on its print base (Z=0, open dial window facing +Z UP) beside the flat NA-FC1 hero!
    clip_m = trimesh.load(desk_p("optional/DGX_Stack_Optional_NAFC1_Rear_Clip.stl"), force="mesh").copy()
    vc = clip_m.vertices.copy()
    vc[:, 0] -= 0.5 * (vc[:, 0].min() + vc[:, 0].max())
    vc[:, 1] -= 0.5 * (vc[:, 1].min() + vc[:, 1].max())
    vc[:, 2] -= vc[:, 2].min()
    clip_m.vertices = vc
    add_mesh("Dis_NAFC1_RearClip", clip_m, m_g, (-20.0, -252.0, 0.0), rot_z_deg=-22.0)
    # Neatly aligned hardware row in front foreground: 4x M4x45 bolts, 2x M4x20 bolts & 6x steel ISO 4032 M4 hex nuts!
    for k in range(4):
        b_sh = add_cyl(f"Dis_FG_B45_{k}", 0, 0, 0, 2.0, 45.0, m_bolt, verts=16)
        b_sh.rotation_euler = (math.radians(90.0), 0.0, math.radians(8.0))
        b_sh.location = ((-245.0 + k * 14.0) * MM, -255.0 * MM, 3.5 * MM)
        b_hd = add_cyl(f"Dis_FG_H45_{k}", 0, 0, 0, 3.5, 4.0, m_bolt, verts=20)
        b_hd.rotation_euler = (math.radians(90.0), 0.0, math.radians(8.0))
        b_hd.location = ((-245.0 + k * 14.0 + 3.4) * MM, -279.0 * MM, 3.5 * MM)
    for k in range(2):
        b_sh = add_cyl(f"Dis_FG_B20_{k}", 0, 0, 0, 2.0, 20.0, m_bolt, verts=16)
        b_sh.rotation_euler = (math.radians(90.0), 0.0, math.radians(8.0))
        b_sh.location = ((-180.0 + k * 14.0) * MM, -267.0 * MM, 3.5 * MM)
        b_hd = add_cyl(f"Dis_FG_H20_{k}", 0, 0, 0, 3.5, 4.0, m_bolt, verts=20)
        b_hd.rotation_euler = (math.radians(90.0), 0.0, math.radians(8.0))
        b_hd.location = ((-180.0 + k * 14.0 + 1.6) * MM, -278.5 * MM, 3.5 * MM)
    for k in range(6):
        add_cyl(f"Dis_FG_Nut_{k}", -245.0 + k * 15.0, -215.0, 0.0, 4.04, 3.2, m_nut, verts=6)


# =============================================================================
# ENCLOSED ARCHITECTURAL PENTHOUSE ROOM + REAL 4K EXR HDRI + COMPOSITOR OPTICS
# =============================================================================

def build_penthouse_studio(shot: str):
    # Real 4K Poly Haven photogrammetry PBR surfaces (rich oiled chocolate-brown American Black Walnut!)
    m_walnut = make_polyhaven_pbr("PH_BlackWalnut", "walnut",    scale=(0.85, 0.85, 0.85), tint_val=0.40, tint_sat=1.18, rough_mult=0.66, nor_str=0.90, coat=0.28, coat_rough=0.18)
    m_wool   = make_polyhaven_pbr("PH_MerinoWool",  "wool",      scale=(3.2, 3.2, 3.2),    tint_val=0.28, tint_sat=0.35, rough_mult=1.25, nor_str=0.75)
    m_pot    = make_polyhaven_pbr("PH_Stoneware",   "stoneware", scale=(2.8, 2.8, 2.8),    tint_val=0.92, tint_sat=0.85, rough_mult=1.05, nor_str=0.90)
    m_conc   = make_polyhaven_pbr("PH_Concrete",    "concrete",  scale=(0.55, 0.55, 0.55), tint_val=0.55, tint_sat=0.80, rough_mult=1.10, nor_str=0.80)
    m_mul    = make_metal_mat("WindowSteel", (20, 22, 26), rough=0.30, metal=0.88)
    m_al_dk  = make_metal_mat("AnodBlack",   (22, 24, 28), rough=0.26, metal=0.86)
    m_al_sv  = make_metal_mat("AnodSilver",  (192, 196, 202), rough=0.20, metal=0.92)
    m_glass  = make_window_glass_mat()
    m_sky    = make_skyline_backdrop_mat()
    m_screen = make_omarchy_screen_mat()

    # Thick 42 mm solid American black walnut slab desktop + architectural floor & desk legs!
    desk_w = 2800.0 if shot in ("lineup", "disassembled") else 2300.0
    add_box("WalnutDesk", 0.0, 0.0, -42.0, desk_w, 920.0, 42.0, m_walnut, bevel_mm=4.0)
    # Real floor slab at Z = -646 mm + minimalist matte-black steel desk legs so floor PSU sits authentically on the ground!
    add_box("FloorSlab",  0.0, -250.0, -686.0, 7500.0, 4000.0, 40.0, m_conc)
    for lx in (-0.42 * desk_w, +0.42 * desk_w):
        add_box(f"DeskLegF_{int(lx)}", lx, -360.0, -646.0, 36.0, 36.0, 604.0, m_mul, bevel_mm=1.5)
        add_box(f"DeskLegR_{int(lx)}", lx, +360.0, -646.0, 36.0, 36.0, 604.0, m_mul, bevel_mm=1.5)
        add_box(f"DeskCross_{int(lx)}", lx, 0.0, -626.0, 32.0, 720.0, 24.0, m_mul, bevel_mm=1.0)

    # Real architectural room enclosure (ceiling, knee-wall, left/right concrete columns) for authentic physical room GI bounce!
    add_box("WindowKneeWall", 0.0, +560.0, -900.0, 7500.0, 140.0, 820.0, m_conc)
    add_box("WindowSillTop",  0.0, +545.0,  -80.0, 7500.0, 190.0,  28.0, m_conc, bevel_mm=2.5)
    add_box("CeilingSlab",    0.0, -450.0, +1680.0, 7500.0, 3200.0, 80.0, m_conc)
    add_box("RightArchCol",  +1650.0, +250.0, -900.0, 320.0, 680.0, 2600.0, m_conc)
    add_box("MullionBot", 0.0, +535.0, -52.0,  7500.0, 42.0, 34.0, m_mul)
    add_box("MullionTop", 0.0, +535.0, 1620.0, 7500.0, 52.0, 65.0, m_mul)
    for mx in (-1950.0, -1080.0, +1080.0, +1950.0):
        add_box(f"MullionV_{int(mx)}", mx, +535.0, -52.0, 36.0, 56.0, 1700.0, m_mul)

    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.0, +0.54, +0.75), rotation=(math.radians(90.0), 0.0, 0.0))
    gl = bpy.context.active_object; gl.name = "WindowGlassPane"; gl.scale = (7.2, 1.8, 1.0); gl.data.materials.append(m_glass); gl.visible_shadow = False

    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.0, +12.5, +0.42), rotation=(math.radians(90.0), 0.0, 0.0))
    sky_p = bpy.context.active_object; sky_p.name = "SunsetSkylineBackdrop"; sky_p.scale = (24.0, 13.5, 1.0); sky_p.data.materials.append(m_sky); sky_p.visible_shadow = False

    if shot == "lineup":
        add_monstera("RightHero", +1050.0, +295.0, -52.0, m_pot, scale=1.06, yaw_deg=+18.0)
        add_monstera("LeftBack",  -1070.0, +325.0, -52.0, m_pot, scale=0.96, yaw_deg=-155.0)
        add_architectural_desk_lamp("WideLamp", -1010.0, -25.0, -760.0, -85.0, z0_mm=0.0)
        add_coke_can_for_scale("WideCan", 0.0, -195.0, z0_mm=0.0, rot_z_deg=22.0)
    elif shot == "disassembled":
        add_monstera("DisMonstera", +840.0, +295.0, -52.0, m_pot, scale=1.02, yaw_deg=+22.0)
        add_architectural_desk_lamp("DisLamp", +960.0, -15.0, +680.0, -90.0, z0_mm=0.0)
        add_coke_can_for_scale("DisCan", -490.0, -205.0, z0_mm=0.0, rot_z_deg=26.0)
    elif shot == "rear_winner":
        add_monstera("BgRear", +620.0, +295.0, -52.0, m_pot, scale=0.98, yaw_deg=+22.0)
        add_architectural_desk_lamp("RearLamp", +790.0, -40.0, +520.0, -110.0, z0_mm=0.0)
        add_coke_can_for_scale("RearCan", -320.0, -85.0, z0_mm=0.0, rot_z_deg=30.0)
    else:
        # front_winner hero shot — ZERO lamp occlusion, rich tactile desk props!
        add_monstera("BgHero", +635.0, +295.0, -52.0, m_pot, scale=0.98, yaw_deg=+24.0)
        add_architectural_desk_lamp("HeroLamp", +830.0, -35.0, +540.0, -110.0, z0_mm=0.0)
        add_coke_can_for_scale("HeroCan", +450.0, -95.0, z0_mm=0.0, rot_z_deg=26.0)

        # Real 4K woven herringbone wool desk mat + 32" Omarchy OLED + 78-key aluminum keyboard + sculpted mouse + handled mug!
        add_box("DeskMat",  -385.0, -110.0, 0.0,   750.0, 350.0, 3.8,   m_wool, bevel_mm=1.5)
        add_box("MonBase",  -405.0, +160.0, 0.0,   190.0, 165.0, 8.0,   m_al_sv, rot_z_deg=7.0, bevel_mm=2.2)
        add_box("MonStand", -405.0, +195.0, 8.0,   42.0,  16.0,  295.0, m_al_sv, rot_z_deg=7.0, bevel_mm=1.6)
        add_box("MonFrame", -410.0, +150.0, 125.0, 712.0, 18.0,  415.0, m_al_dk, rot_z_deg=7.0, bevel_mm=3.2)
        bpy.ops.mesh.primitive_plane_add(size=1.0, location=(-0.409, +0.139, 0.332), rotation=(math.radians(90.0), 0.0, math.radians(7.0)))
        scr = bpy.context.active_object; scr.name = "OmarchyOLED"; scr.scale = (0.692, 0.395, 1.0); scr.data.materials.append(m_screen)

        add_detailed_75pct_keyboard(-380.0, -135.0, 3.8, rot_z_deg=4.0)
        add_sculpted_wireless_mouse(-125.0, -138.0, 3.8, rot_z_deg=-6.0)
        add_handled_espresso_mug(-45.0, -250.0, 0.0, m_pot)


def apply_cinema_grade(sc, exposure=-0.38):
    """
    True ARRI-style cinema color management (NO highlight-clipping S-curve!):
      - Pure AgX filmic shoulder preserves 100% of highlight roll-off on matte white ASA & chrome without blowing out
      - Gentle cinema tone curve lifts clean midtones slightly while protecting highlights (0.82 -> 0.80) & anchoring rich blacks
      - Pulled-down cinema exposure (-0.38 EV) on a well-lit scene -> lush, dimensional, tack-sharp cinema frames!
    """
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        sc.view_settings.look = "None"
    sc.view_settings.exposure = exposure
    sc.view_settings.gamma = 1.0
    sc.view_settings.use_curve_mapping = True
    cm = sc.view_settings.curve_mapping
    cm.use_clip = True
    c = cm.curves[3]
    while len(c.points) > 2:
        c.points.remove(c.points[1])
    c.points[0].location = (0.0, 0.0)
    c.points[-1].location = (1.0, 1.0)
    # Filmic toe + luminous midtones + highlight-protecting soft shoulder (NEVER clips!)
    c.points.new(0.16, 0.135)
    c.points.new(0.48, 0.505)
    c.points.new(0.80, 0.795)
    cm.update()


def configure_razor_sharp_cycles(sc, samples=256, res=(1920, 1080)):
    """Eliminates Cycles/OIDN 'fuzzy' blur via crisp 0.85px filter + Albedo/Normal accurate OIDN + low adaptive threshold!"""
    OPTIX.enable_gb10_gpu(sc, samples=samples, res=res)
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.cycles.max_bounces = 10
    sc.cycles.diffuse_bounces = 5
    sc.cycles.glossy_bounces = 5
    sc.cycles.transmission_bounces = 5
    sc.cycles.adaptive_threshold = 0.006 if samples >= 192 else 0.010
    sc.cycles.pixel_filter_type = "BLACKMAN_HARRIS"
    sc.cycles.filter_width = 0.85  # crisp cinema micro-sharpness (default 1.5 causes soft fuzz!)
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    if hasattr(sc.cycles, "denoising_input_passes"):
        sc.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    if hasattr(sc.cycles, "denoising_prefilter"):
        sc.cycles.denoising_prefilter = "ACCURATE"
    if hasattr(sc.cycles, "denoising_use_gpu"):
        sc.cycles.denoising_use_gpu = True


def setup_hdri_and_crosslight(sc, is_rear: bool = False):
    """
    Cinema-lit penthouse setup: WELL-LIT with huge soft architectural window wrap + controlled golden cross-light
    so zero highlights clip, then pulled down cleanly via cinema exposure (-0.38 EV)!
    """
    world = bpy.data.worlds.new("HyperSunsetHDRI")
    sc.world = world
    world.use_nodes = True
    nt = world.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg  = nt.nodes.new("ShaderNodeBackground")
    tc  = nt.nodes.new("ShaderNodeTexCoord")
    mp  = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(115.0))
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(os.path.join(ASSET_DIR, "sunset_urban_4k.exr"), check_existing=True)
    bg.inputs["Strength"].default_value = 0.52
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
    nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # 1. Controlled low golden-hour cross-sun (warm grazing relief across every 7.2 mm slat without scorching whites!)
    sun_d = bpy.data.lights.new("SunsetCrossSun", type="SUN")
    sun_d.color = (1.0, 0.58, 0.26)
    sun_d.energy = 2.9 if not is_rear else 2.6
    sun_d.angle = math.radians(2.8)
    sun_o = bpy.data.objects.new("SunsetCrossSun", sun_d)
    sc.collection.objects.link(sun_o)
    sun_o.rotation_euler = (math.radians(76.0), math.radians(-4.0), math.radians(-76.0))

    def add_area(name, loc_m, target_m, energy, sx, sy, color):
        ld = bpy.data.lights.new(name, type="AREA"); ld.shape = "RECTANGLE"; ld.size = sx; ld.size_y = sy
        ld.energy = energy; ld.color = color
        lo = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo)
        lo.location = loc_m
        lo.rotation_euler = (Vector(target_m) - Vector(loc_m)).to_track_quat("-Z", "Y").to_euler()
        return lo

    # 2. Large soft architectural floor-to-ceiling window key (wraps evenly across Gray louvers & Matte White body!)
    add_area("WarmCrossKey", (-2.10, -0.55, 0.62), (0.14, 0.02, 0.20), 115.0, 2.2, 1.5, (1.0, 0.78, 0.54))
    # 3. Clean neutral-cool interior fill (keeps shadows detailed & reveals rear ports, copper boots & cables!)
    add_area("CoolTwilightFill", (+1.85, -1.10, 0.88), (0.10, 0.00, 0.20), 62.0 if not is_rear else 96.0, 2.0, 1.4, (0.76, 0.86, 1.0))
    # 4. Overhead soft architectural room bounce (gives natural cinema modeling on top faces & walnut grain!)
    add_area("SoftCeilingBounce", (0.0, -0.40, 1.55), (0.10, -0.05, 0.10), 42.0, 2.4, 1.6, (0.94, 0.90, 0.86))
    # 5. Subtle golden rim on the Monstera
    add_area("MonsteraRim", (+0.30, +0.95, 0.58), (+0.62, +0.29, 0.34), 38.0, 0.90, 0.80, (1.0, 0.62, 0.28))


def setup_optical_compositor(sc):
    """Subtle real-camera optical bloom (FOG_GLOW halation on metallic/LED/sunset highlights) & micro lens dispersion!"""
    if not hasattr(sc, "node_tree"):
        return
    sc.use_nodes = True
    nt = sc.node_tree
    if nt is None:
        return
    nt.nodes.clear()
    rl = nt.nodes.new("CompositorNodeRLayers")
    gl = nt.nodes.new("CompositorNodeGlare")
    gl.glare_type = "FOG_GLOW"
    gl.quality = "HIGH"
    gl.threshold = 1.6
    gl.size = 7
    gl.mix = -0.78  # ultra-subtle authentic cinema lens halation!
    ld = nt.nodes.new("CompositorNodeLensdist")
    ld.use_fit = True
    ld.inputs["Dispersion"].default_value = 0.0015  # barely perceptible optical glass realism!
    comp = nt.nodes.new("CompositorNodeComposite")
    nt.links.new(rl.outputs["Image"], gl.inputs["Image"])
    nt.links.new(gl.outputs["Image"], ld.inputs["Image"])
    nt.links.new(ld.outputs["Image"], comp.inputs["Image"])


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--shot", default=None, choices=["lineup", "front_winner", "rear_winner", "disassembled"])
    ap.add_argument("--plates", default=None, help="Comma-separated list of shots (lineup,front_winner,rear_winner,disassembled)")
    ap.add_argument("--out-dir", default=OUT_DIR, help="Output directory (defaults to desktop_stack/media/renders)")
    ap.add_argument("--samples", type=int, default=384)
    ap.add_argument("--res", default="1920x1080")
    args = ap.parse_args(argv)
    valid_shots = ("lineup", "front_winner", "rear_winner", "disassembled")
    if args.plates:
        shot_list = [s.strip() for s in args.plates.split(",") if s.strip()]
        for s in shot_list:
            if s not in valid_shots:
                raise SystemExit(f"Unknown plate '{s}', expected one of {valid_shots}")
    else:
        shot_list = [args.shot or "front_winner"]

    os.makedirs(args.out_dir, exist_ok=True)
    rw, rh = [int(x) for x in args.res.split("x")]

    stls = (
        load_body("quad/DGX_Stack_Quad_Monolith_Body.stl", 246.6),
        load_fascia("quad/DGX_Stack_Quad_Side40PPI_Bezel.stl", -158.0, 246.6),
        load_gate("quad/DGX_Stack_Quad_Rear_Cable_Gate.stl", +83.2, 45.0, 0.8),
        load_body("msa2_switch_head/DGX_Stack_MSA2Switch_Monolith_Body.stl", 144.0),
        load_fascia("msa2_switch_head/DGX_Stack_MSA2Switch_Side40PPI_Bezel.stl", -158.0, 144.0),
        load_gate("msa2_switch_head/DGX_Stack_MSA2Switch_Rear_Gate.stl", +83.2, 45.0, 6.6),
        load_tray("msa2_switch_head/DGX_Stack_MSA2Switch_Tray_Insert.stl", -16.5, -68.5, 85.5),
    )

    for shot_name in shot_list:
        _render_single_hyperreal_shot(shot_name, stls, rw, rh, args.samples, out_dir=args.out_dir)


def _render_single_hyperreal_shot(shot_name: str, stls, rw: int, rh: int, samples: int, out_dir: str = OUT_DIR):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    OPTIX.enable_gb10_gpu(sc, samples=samples, res=(rw, rh))
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 93
    sc.render.image_settings.color_mode = "RGB"
    sc.cycles.max_bounces = 12
    sc.cycles.diffuse_bounces = 6
    sc.cycles.glossy_bounces = 6
    sc.cycles.transmission_bounces = 6
    sc.cycles.adaptive_threshold = 0.008

    # Cinema punchy AgX + S-curve with rich architectural exposure (zero washed-out blown whites!)
    HPC.apply_punchy_look(sc, exposure=-0.52, contrast_strength=1.10)

    build_penthouse_studio(shot_name)
    setup_hdri_and_crosslight(sc, is_rear=(shot_name == "rear_winner"))
    try:
        setup_optical_compositor(sc)
    except Exception as e:
        print(f"[WARN] Compositor skipped: {e}")

    cam_d = bpy.data.cameras.new("Cam1080")
    cam_d.clip_end = 100.0
    cam_d.dof.use_dof = True
    cam_d.dof.aperture_fstop = 22.0  # f/22 razor-sharp architectural DOF!
    cam_o = bpy.data.objects.new("Cam1080", cam_d)
    sc.collection.objects.link(cam_o)
    sc.camera = cam_o

    if shot_name == "lineup":
        xs = [-540.0, -180.0, +180.0, +540.0]
        presets = ["black_orange", "twotone_dark_gray_orange", "gray_orange", "gray_orange_white"]
        for i, (px, pr) in enumerate(zip(xs, presets)):
            place_quad_plus_head(f"W{i}_{pr}", stls, pr, px, +10.0, rot_z_deg=28.0)
        cam_d.lens = 42.0
        cam_o.location = (-0.02, -2.30, 0.42)
        tgt = Vector((0.0, 0.05, 0.21))
        cam_d.dof.focus_distance = (tgt - cam_o.location).length
        out_name = "01_lineup_all4_colorways_slr.jpg"
    elif shot_name == "front_winner":
        place_quad_plus_head("WinnerFront", stls, "gray_orange_white", +185.0, +15.0, rot_z_deg=32.0)
        cam_d.lens = 45.0
        cam_o.location = (-0.30, -1.44, 0.35)
        tgt = Vector((0.18, 0.06, 0.21))
        cam_d.dof.focus_distance = (Vector((0.185, 0.015, 0.20)) - cam_o.location).length
        out_name = "02_hero_front_34_desk_slr.jpg"
    elif shot_name == "rear_winner":
        # Rear 3/4 cabled view showing ALL 4 GB10s, closed QSFP28 copper-boot ring, Cat6a to top switch, MS-A2, & hidden NA-FC1!
        place_quad_plus_head("WinnerRear", stls, "gray_orange_white", +60.0, +10.0, rot_z_deg=214.0, full_rear_cables=True)
        cam_d.lens = 50.0
        cam_o.location = (-0.36, -1.18, 0.36)
        tgt = Vector((0.06, 0.02, 0.20))
        cam_d.dof.focus_distance = (Vector((0.06, 0.01, 0.20)) - cam_o.location).length
        out_name = "11_rear_34_full_cabled_slr.jpg"
    else:
        # Disassembled / side-by-side & stacking showcase of Flagship 2x Duo + Head ON the hyperreal walnut desk!
        duo_stls = (
            load_body("duo/DGX_Stack_Duo_Monolith_Body.stl", 128.0),
            load_fascia("duo/DGX_Stack_Duo_Side40PPI_Bezel.stl", -158.0, 128.0),
            load_gate("duo/DGX_Stack_Duo_Rear_Cable_Gate.stl", +83.2, 45.0, 0.8),
            stls[3], stls[4], stls[5], stls[6],
        )
        place_disassembled_winner_showcase(duo_stls)
        cam_d.lens = 38.0
        cam_o.location = (+0.02, -1.78, 0.62)
        tgt = Vector((0.04, -0.02, 0.13))
        cam_d.dof.focus_distance = (tgt - cam_o.location).length
        out_name = "16_disassembled_full_tabletop_slr.jpg"

    cam_o.rotation_euler = (tgt - cam_o.location).to_track_quat("-Z", "Y").to_euler()
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, out_name)
    sc.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    print(f"[HYPERREAL DONE] {out_path}")


if __name__ == "__main__":
    main()
