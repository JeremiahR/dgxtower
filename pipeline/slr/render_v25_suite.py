#!/usr/bin/env python3
"""
RELEASE v2.5 FULL 4K HASSELBLAD PHOTOGRAPHY & VOLUMETRIC THERMAL SUITE
(`/home/jeremiah/code/msa2frame/dgxtower_repo/pipeline/slr/render_v25_suite.py`)

Renders 9 bespoke 4:3 Hasselblad 4K (2400x1800 @ 160 spp Cycles OptiX) plates across spark-1..4:
  Product Shots (Uniform Apple White Cyclorama Studio + Golden-Hour Desk):
    1. V25_01_duo_slim_fanup_hero_white.jpg          - Duo Slim standing Fan-Up on +X desk feet
    2. V25_02_duo_slim_vs_duo_v24_compare_white.jpg  - Duo v2.4 (6.67L) vs Duo Slim v2.5 (5.96L) side-by-side
    3. V25_03_family_fanup_lineup_white.jpg          - Solo, Duo, Duo Slim, Quad ALL standing Fan-Up!
    4. V25_04_3duo_stack_840w_penthouse_desk.jpg     - Full 3x Duo (840W) Stack + Duo Top Cap on walnut desk
    5. V25_05_duo_slim_rear_nafc1_and_feet_macro.jpg - Rear macro: French-cleat Gate, NA-FC1 Clip & +X feet
  Interior & Volumetric Gas Thermal Shots:
    6. V25_06_duo_slim_interior_scimitar_cutaway.jpg - Top-sliced Duo Slim interior (2,500-gen scimitar fins + wispy gas)
    7. V25_07_duo_slim_fanup_downflow_volumetric.jpg - Translucent Fan-Up Duo Slim downward volumetric airflow
    8. V25_08_duo_top_thermal_break_and_coanda_cutaway.jpg - Duo #2 -> Duo Top (#3) 7.8mm thermal-break + Coanda hood cutaway
    9. V25_09_3duo_stack_840w_volumetric_heat_sim.jpg - Full 3x Duo (840W) translucent live volumetric heat simulation!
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
from mathutils import Vector, Matrix

ROOT = "/home/jeremiah/code/msa2frame"
REPO = os.path.join(ROOT, "dgxtower_repo")
SLR_DIR = os.path.join(REPO, "pipeline", "slr")
FILM_DIR = os.path.join(ROOT, "video_pipeline", "dgx_stack_v24_film")
STLS = os.path.join(REPO, "desktop_stack", "stls")
OUT_DIR = os.path.join(REPO, "desktop_stack", "media", "v25_release")
MM = 0.001

for d in (SLR_DIR, FILM_DIR):
    if d not in sys.path:
        sys.path.insert(0, d)

import render_hyperreal_4k as HR
import render_fit_test_suite as FIT
import render_cat06_windtunnel_4up as WT
import render_v24_gassy_clips as GAS
import studio_palette as SP
import render_tower_slr as TWR

os.makedirs(OUT_DIR, exist_ok=True)


def load_stl_transformed(rel_path: str, transform_fn):
    """Load pre-oriented print STL via trimesh and transform vertices into assembly mm coords."""
    tm = trimesh.load(os.path.join(STLS, rel_path))
    v = np.asarray(tm.vertices, dtype=np.float64)
    v2 = transform_fn(v)
    return v2, np.asarray(tm.faces, dtype=np.int32)


def _restore_body_mm(v, x_min=-148.0, y_min=-186.0, z_min=-3.2):
    r = np.column_stack([v[:, 0], v[:, 2], -v[:, 1]])
    r[:, 0] += x_min - r[:, 0].min()
    r[:, 1] += y_min - r[:, 1].min()
    r[:, 2] += z_min - r[:, 2].min()
    return r


def _restore_gate_mm(v, x_max=+83.2, y_max=+45.0, z_min=0.8):
    r = np.column_stack([v[:, 0], -v[:, 2], v[:, 1]])
    r[:, 0] += x_max - r[:, 0].max()
    r[:, 1] += y_max - r[:, 1].max()
    r[:, 2] += z_min - r[:, 2].min()
    return r


def _restore_bezel_mm(v, x_min=-158.0, y_front=-186.0, y_bez_end=-10.0, z_top=128.0):
    r = np.column_stack([v[:, 2], v[:, 1], -v[:, 0]])
    r[:, 0] += x_min - r[:, 0].min()
    y_mid = 0.5 * (y_front + y_bez_end)
    r[:, 1] += y_mid - 0.5 * (r[:, 1].min() + r[:, 1].max())
    r[:, 2] += 0.5 * z_top - 0.5 * (r[:, 2].min() + r[:, 2].max())
    return r


def _restore_clip_mm(v, x_max=-84.3, y_max=+59.4, z_min=44.0):
    r = np.column_stack([-v[:, 2], v[:, 1], v[:, 0]])
    r[:, 0] += x_max - r[:, 0].max()
    r[:, 1] += y_max - r[:, 1].max()
    r[:, 2] += z_min - r[:, 2].min()
    return r


def add_np_mesh(name, verts_mm, faces, mat, parent=None, offset_mm=(0.0, 0.0, 0.0)):
    ox, oy, oz = offset_mm
    vm = (verts_mm + np.array([ox, oy, oz], dtype=np.float64)) * MM
    me = bpy.data.meshes.new(name)
    me.from_pydata(vm.tolist(), [], faces.tolist())
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if mat is not None:
        ob.data.materials.append(mat)
    if parent is not None:
        ob.parent = parent
    return ob


def add_box_mm(name, x0, x1, y0, y1, z0, z1, mat, parent=None):
    cx, cy, cz = 0.5 * (x0 + x1) * MM, 0.5 * (y0 + y1) * MM, 0.5 * (z0 + z1) * MM
    sx, sy, sz = (x1 - x0) * MM, (y1 - y0) * MM, (z1 - z0) * MM
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cx, cy, cz))
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    ob.data.materials.append(mat)
    if parent is not None:
        ob.parent = parent
    return ob


def add_m4_bolts(tag, x_head, pts_yz, m_bolt, m_hex, parent):
    for i, (by, bz) in enumerate(pts_yz):
        sc = HR.add_cyl(f"{tag}_M4_{i}", 0, 0, 0, 3.5, 3.2, m_bolt, verts=20)
        sc.rotation_euler = (0.0, math.radians(90.0), 0.0)
        sc.location = (x_head * MM, by * MM, bz * MM)
        sc.parent = parent
        hx = HR.add_cyl(f"{tag}_M4H_{i}", 0, 0, 0, 1.75, 1.0, m_hex, verts=6)
        hx.rotation_euler = (0.0, math.radians(90.0), 0.0)
        hx.location = ((x_head - 1.3) * MM, by * MM, bz * MM)
        hx.parent = parent


def make_fresnel_glass_mat(name="GlassShell", tint=(0.62, 0.78, 0.94), alpha_core=0.14, alpha_edge=0.58):
    mat = bpy.data.materials.new(name); mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.28
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.clamp = True
    mr.inputs["To Min"].default_value = alpha_core
    mr.inputs["To Max"].default_value = alpha_edge
    nt.links.new(lw.outputs["Facing"], mr.inputs["Value"])
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Base Color"].default_value = (*tint, 1.0)
    bs.inputs["Roughness"].default_value = 0.18
    bs.inputs["Specular IOR Level"].default_value = 0.72
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mr.outputs["Result"], mix.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix.inputs[1])
    nt.links.new(bs.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return mat


def make_dark_studio(samples=160, res=(2400, 1800), exposure=-0.35, light_scale=1.0):
    TWR._MESH_CACHE.clear()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    HR.configure_razor_sharp_cycles(sc, samples=samples, res=res)
    sc.cycles.adaptive_threshold = 0.01
    sc.cycles.max_bounces = 8
    sc.cycles.volume_bounces = 0
    sc.cycles.volume_step_rate = 1.25
    sc.cycles.volume_max_steps = 72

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
        pass
    sc.view_settings.exposure = exposure

    world = bpy.data.worlds.new("ObsidianWorld")
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.005, 0.008, 0.014, 1.0)
    bg.inputs["Strength"].default_value = 0.25 * light_scale

    # Dark anodized wind-tunnel bench
    m_bench = WT.make_windtunnel_bench_mat()
    bpy.ops.mesh.primitive_plane_add(size=12.0, location=(0.0, 0.0, 0.0))
    flr = bpy.context.active_object; flr.name = "Bench"; flr.data.materials.append(m_bench)

    def add_light(nm, loc, tgt, energy, sx, sy, color=(1.0, 1.0, 1.0)):
        ld = bpy.data.lights.new(nm, type="AREA")
        ld.energy = energy * light_scale; ld.shape = "RECTANGLE"; ld.size = sx; ld.size_y = sy; ld.color = color
        lo = bpy.data.objects.new(nm, ld); sc.collection.objects.link(lo)
        lo.location = Vector(loc)
        lo.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()

    add_light("Key",  (-0.95, -1.15, 1.10), (0, 0, 0.14), 105, 0.9, 0.7, (0.94, 0.97, 1.0))
    add_light("RimR", ( 1.05,  0.75, 0.85), (0, 0, 0.14),  90, 0.8, 0.6, (0.92, 0.95, 1.0))
    add_light("Top",  ( 0.00, -0.10, 1.45), (0, 0, 0.14),  65, 1.2, 0.8, (1.00, 0.99, 0.98))
    return sc


def make_calibrated_flir_mat(name: str, peak_temp_c: float, emit_str: float = 0.62):
    """Rich non-clipping FLIR silicon chassis shader (cool cobalt -> vivid emerald -> warm amber-orange)."""
    m = WT.make_flir_core_mat(name, peak_temp_c)
    bs = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bs is not None:
        bs.inputs["Emission Strength"].default_value = emit_str
        bs.inputs["Metallic"].default_value = 0.35
        bs.inputs["Roughness"].default_value = 0.36
    return m


def build_module_assembly(
    tag: str,
    kind: str,
    mats: dict,
    translucent: bool = False,
    flir_temp: float = None,
    cutaway_z_mm: float = None,
    cutaway_x_mm: float = None,
    include_nafc1: bool = True,
    include_sparks: bool = True,
):
    """
    Build a complete accurate assembly for `solo`, `duo`, `duo_slim`, `duo_top`, or `quad`
    in its native horizontal assembly coords (Z_min = 0 or -3.2). Returns the root empty!
    """
    root = bpy.data.objects.new(f"Asm_{tag}", None)
    bpy.context.scene.collection.objects.link(root)

    m_body = make_fresnel_glass_mat(f"{tag}_Glass", (0.64, 0.78, 0.94), 0.13, 0.56) if translucent else mats["body_gray_asa"]
    m_bez  = make_fresnel_glass_mat(f"{tag}_BezG",  (0.35, 0.42, 0.52), 0.16, 0.58) if translucent else mats["bezel_blk_petgcf"]
    m_grd  = make_fresnel_glass_mat(f"{tag}_GrdG",  (1.00, 0.36, 0.04), 0.24, 0.75) if translucent else mats["guard_org_petg"]
    m_gate = make_fresnel_glass_mat(f"{tag}_GateG", (0.35, 0.42, 0.52), 0.15, 0.52) if translucent else mats["gate_blk_petgcf"]
    m_clip = mats["clip_blk_petgcf"]
    m_al   = make_calibrated_flir_mat(f"{tag}_FLIR", flir_temp, emit_str=0.62) if flir_temp is not None else HR.make_metal_mat(f"{tag}_Al", (188, 170, 134), rough=0.22, metal=0.88)
    m_fan  = HR.make_simple_mat(f"{tag}_Fan", (22, 24, 28), rough=0.38, metal=0.14)
    m_foam = HR.make_simple_mat(f"{tag}_Foam", (15, 17, 20), rough=0.95)
    m_bolt = HR.make_metal_mat(f"{tag}_Bolt", (26, 28, 32), rough=0.24, metal=0.92)
    m_hex  = HR.make_simple_mat(f"{tag}_Hex", (8, 9, 11), rough=0.65)
    m_nafc_body = HR.make_simple_mat(f"{tag}_NAFC", (18, 19, 22), rough=0.42)
    m_nafc_dial = HR.make_metal_mat(f"{tag}_Dial", (195, 145, 95), rough=0.28, metal=0.72)

    cfg = {
        "solo": dict(
            body="solo/DGX_Stack_Solo_Monolith_Body.stl",
            bez="solo/DGX_Stack_Solo_Side40PPI_Bezel.stl",
            grd="solo/DGX_Stack_Solo_Orange_FilterGuard.stl",
            gate="solo/DGX_Stack_Solo_Rear_Cable_Gate.stl",
            x_min=-148.0, x_max=+83.2, y_front=-186.0, y_rear=+30.0, y_bez=-30.0, z_min=-3.2, z_top=84.0, z_gmin=0.8,
            bays=[14.5], fan_c=[(-132.0, 42.0)], fan_sz=80.0, fan_x=-135.5,
            boss=[(-132+dy, 42+dz) for dy in (-35.75,35.75) for dz in (-35.75,35.75)] + [(-38.5,14.0),(-38.5,70.0)],
            clip_x=-94.9, clip_y=59.4, clip_z=24.0,
        ),
        "duo": dict(
            body="duo_classic/DGX_Stack_Duo_Monolith_Body.stl",
            bez="duo_classic/DGX_Stack_Duo_Side40PPI_Bezel.stl",
            grd="duo_classic/DGX_Stack_Duo_Orange_FilterGuard.stl",
            gate="duo_classic/DGX_Stack_Duo_Rear_Cable_Gate.stl",
            x_min=-148.0, x_max=+83.2, y_front=-186.0, y_rear=+30.0, y_bez=-10.0, z_min=-3.2, z_top=128.0, z_gmin=0.8,
            bays=[7.0, 68.6], fan_c=[(-121.0, 64.0)], fan_sz=120.0, fan_x=-135.0,
            boss=[(-121+dy, 64+dz) for dy in (-52.5,52.5) for dz in (-52.5,52.5)] + [(-18.5,14.0),(-18.5,114.0)],
            clip_x=-84.3, clip_y=59.4, clip_z=44.0,
        ),
        "duo_slim_horiz": dict(
            body="duo_slim/DGX_Stack_DuoSlim_Monolith_Body.stl",
            bez="duo_slim/DGX_Stack_DuoSlim_Side40PPI_Bezel.stl",
            grd="duo_slim/DGX_Stack_DuoSlim_Orange_FilterGuard.stl",
            gate="duo_slim/DGX_Stack_DuoSlim_Rear_Cable_Gate.stl",
            x_min=-143.0, x_max=+82.8, y_front=-181.6, y_rear=+20.0, y_bez=-12.0, z_min=-3.2, z_top=125.4, z_gmin=0.8,
            bays=[6.2, 67.5], fan_c=[(-117.5, 62.7)], fan_sz=120.0, fan_x=-130.0,
            boss=[(-117.5+dy, 62.7+dz) for dy in (-52.5,52.5) for dz in (-52.5,52.5)] + [(-20.5,14.0),(-20.5,111.4)],
            clip_x=-84.3, clip_y=49.4, clip_z=42.0,
        ),
        "duo_slim_sidemount": dict(
            body="duo_slim_vert/DGX_Stack_DuoSlimVert_Monolith_Body.stl",
            bez="duo_slim_vert/DGX_Stack_DuoSlimVert_Side40PPI_Bezel.stl",
            grd="duo_slim_vert/DGX_Stack_DuoSlimVert_Orange_FilterGuard.stl",
            gate="duo_slim_vert/DGX_Stack_DuoSlimVert_Rear_Cable_Gate.stl",
            x_min=-143.0, x_max=+82.8, y_front=-181.6, y_rear=+20.0, y_bez=-12.0, z_min=0.0, z_top=125.4, z_gmin=10.0,
            bays=[6.2, 67.5], fan_c=[(-117.5, 62.7)], fan_sz=120.0, fan_x=-130.0,
            boss=[(-117.5+dy, 62.7+dz) for dy in (-52.5,52.5) for dz in (-52.5,52.5)] + [(-20.5,14.0),(-20.5,111.4)],
            clip_x=-77.0, clip_y=49.4, clip_z=36.8, is_vert_clip=True,
        ),
        "duo_slim": dict(
            body="duo_slim_vert/DGX_Stack_DuoSlimVert_Monolith_Body.stl",
            bez="duo_slim_vert/DGX_Stack_DuoSlimVert_Side40PPI_Bezel.stl",
            grd="duo_slim_vert/DGX_Stack_DuoSlimVert_Orange_FilterGuard.stl",
            gate="duo_slim_vert/DGX_Stack_DuoSlimVert_Rear_Cable_Gate.stl",
            x_min=-143.0, x_max=+82.8, y_front=-181.6, y_rear=+20.0, y_bez=-12.0, z_min=0.0, z_top=125.4, z_gmin=10.0,
            bays=[6.2, 67.5], fan_c=[(-117.5, 62.7)], fan_sz=120.0, fan_x=-130.0,
            boss=[(-117.5+dy, 62.7+dz) for dy in (-52.5,52.5) for dz in (-52.5,52.5)] + [(-20.5,14.0),(-20.5,111.4)],
            clip_x=-77.0, clip_y=49.4, clip_z=36.8, is_vert_clip=True,
        ),
        "quad": dict(
            body="quad/DGX_Stack_Quad_Monolith_Body.stl",
            bez="quad/DGX_Stack_Quad_Side40PPI_Bezel.stl",
            grd="quad/DGX_Stack_Quad_Orange_FilterGuard.stl",
            gate="quad/DGX_Stack_Quad_Rear_Cable_Gate.stl",
            x_min=-148.0, x_max=+83.2, y_front=-186.0, y_rear=+30.0, y_bez=-10.0, z_min=-3.2, z_top=246.6, z_gmin=0.8,
            bays=[6.2, 66.7, 127.2, 187.7], fan_c=[(-121.0, 63.0), (-121.0, 183.0)], fan_sz=120.0, fan_x=-135.0,
            boss=[(-121+dy, cz+dz) for cz in (63.0,183.0) for dy in (-52.5,52.5) for dz in (-52.5,52.5)] + [(-18.5,14.0),(-18.5,123.3),(-18.5,232.6)],
            clip_x=-84.3, clip_y=59.4, clip_z=94.0,
        ),
    }[kind]

    vb, fb = load_stl_transformed(cfg["body"], lambda v: _restore_body_mm(v, cfg["x_min"], cfg["y_front"], cfg["z_min"]))
    vz, fz = load_stl_transformed(cfg["bez"],  lambda v: _restore_bezel_mm(v, cfg["x_min"] - 10.0, cfg["y_front"], cfg["y_bez"], cfg["z_top"]))
    vr, fr = load_stl_transformed(cfg["grd"],  lambda v: _restore_bezel_mm(v, cfg["x_min"] - 3.4,  cfg["y_front"], cfg["y_bez"], cfg["z_top"]))
    vg, fg = load_stl_transformed(cfg["gate"], lambda v: _restore_gate_mm(v, cfg["x_max"], cfg["y_rear"] + 15.0, cfg["z_gmin"]))

    ob_b = add_np_mesh(f"{tag}_Body", vb, fb, m_body, root)
    ob_z = add_np_mesh(f"{tag}_Bez",  vz, fz, m_bez,  root)
    ob_r = add_np_mesh(f"{tag}_Grd",  vr, fr, m_grd,  root)
    ob_g = add_np_mesh(f"{tag}_Gate", vg, fg, m_gate, root)

    # Optional clean architectural Boolean section cutaway (e.g. slice off top roof to reveal 2,500-gen scimitar fins!)
    cut_targets = [ob_b, ob_z, ob_r, ob_g]
    if cutaway_z_mm is not None:
        cutter = add_box_mm(f"{tag}_CutZ", -220, 150, -240, 100, cutaway_z_mm, 350, m_body, root)
        cutter.hide_render = True; cutter.hide_viewport = True
        for ob in cut_targets:
            mod = ob.modifiers.new("CutZ", "BOOLEAN")
            mod.operation = "DIFFERENCE"; mod.solver = "FLOAT"; mod.object = cutter
    if cutaway_x_mm is not None:
        cutter = add_box_mm(f"{tag}_CutX", cutaway_x_mm, 200, -240, 100, -30, 350, m_body, root)
        cutter.hide_render = True; cutter.hide_viewport = True
        for ob in cut_targets:
            mod = ob.modifiers.new("CutX", "BOOLEAN")
            mod.operation = "DIFFERENCE"; mod.solver = "FLOAT"; mod.object = cutter

    # Internal GB10 Sparks (skip bay if sliced away or empty architectural interior cutaway!)
    if include_sparks:
        for bi, zs in enumerate(cfg["bays"]):
            if cutaway_z_mm is not None and zs > cutaway_z_mm - 5.0:
                continue
            add_box_mm(f"{tag}_Spk{bi}", -75.0, +75.0, -148.0, +2.0, zs, zs + 50.5, m_al, root)

    # Internal Fans & 40 PPI Foam
    if not translucent or True:
        for fi, (fcy, fcz) in enumerate(cfg["fan_c"]):
            if cutaway_z_mm is not None and fcz > cutaway_z_mm + 20.0:
                continue
            if cfg["fan_sz"] >= 115.0:
                HR.add_real_t30_fan(f"{tag}_Fan{fi}", cfg["fan_x"], fcy, fcz, m_fan, m_fan, root)
            else:
                add_box_mm(f"{tag}_Fan{fi}", cfg["x_min"] - 2.0, cfg["x_min"] + 23.0, fcy - 40, fcy + 40, fcz - 40, fcz + 40, m_fan, root)
        if not translucent and cutaway_z_mm is None:
            add_box_mm(f"{tag}_Foam", cfg["x_min"] - 7.4, cfg["x_min"] - 3.6,
                       cfg["fan_c"][0][0] - 0.45 * cfg["fan_sz"], cfg["fan_c"][0][0] + 0.45 * cfg["fan_sz"],
                       cfg["bays"][0], cfg["z_top"] - 6.0, m_foam, root)

    # M4 Socket Head Bolts
    if cutaway_z_mm is None:
        add_m4_bolts(tag, cfg["x_min"] - 10.6, cfg["boss"], m_bolt, m_hex, root)

    # Universal or Dedicated Vertical NA-FC1 Rear Clip + Simulated Noctua Controller Body & Dial
    if include_nafc1 and cutaway_z_mm is None:
        if cfg.get("is_vert_clip", False):
            vc, fc = load_stl_transformed(
                "duo_slim_vert/DGX_Stack_DuoSlimVert_NAFC1_Rear_Clip.stl",
                lambda v: _restore_gate_mm(v, cfg["clip_x"], cfg["clip_y"], cfg["clip_z"]),
            )
            add_np_mesh(f"{tag}_NAFC1Clip", vc, fc, m_clip, root)
            # Noctua NA-FC1 controller seated inside vertical holster with rear-facing rotary dial!
            add_box_mm(f"{tag}_NAFCBody", -93.2, -79.4, 22.4, 47.2, 40.3, 88.3, m_nafc_body, root)
            dial = HR.add_cyl(f"{tag}_NAFCDial", 0, 0, 0, 7.5, 6.0, m_nafc_dial, verts=28)
            dial.rotation_euler = (math.radians(90.0), 0.0, 0.0)
            dial.location = (-86.5 * MM, 49.5 * MM, 64.3 * MM)
            dial.parent = root
        else:
            vc, fc = load_stl_transformed(
                "optional/DGX_Stack_Optional_NAFC1_Rear_Clip.stl",
                lambda v: _restore_clip_mm(v, cfg["clip_x"], cfg["clip_y"], cfg["clip_z"]),
            )
            add_np_mesh(f"{tag}_NAFC1Clip", vc, fc, m_clip, root)
            cx0 = cfg["clip_x"] - 17.5
            cy0 = cfg["clip_y"] - 27.4
            cz0 = cfg["clip_z"] + 2.6
            add_box_mm(f"{tag}_NAFCBody", cx0, cx0 + 13.5, cy0, cy0 + 24.5, cz0, cz0 + 46.5, m_nafc_body, root)
            dial = HR.add_cyl(f"{tag}_NAFCDial", 0, 0, 0, 7.5, 6.0, m_nafc_dial, verts=28)
            dial.rotation_euler = (0.0, math.radians(90.0), 0.0)
            dial.location = ((cx0 - 2.8) * MM, (cy0 + 12.2) * MM, (cz0 + 27.0) * MM)
            dial.parent = root

    return root, cfg


def orient_fanup(root, x_bottom_mm: float, x_desk_mm: float = 0.0, y_desk_mm: float = 0.0, rot_z_deg: float = 0.0):
    """
    Rotate assembly +90° about local Y so -X (fan louver face) faces STRAIGHT UP (+Z)
    and +X wall / feet (`x_bottom_mm`) sit flush at desk Z = 0!
    Math: Ry(-90°): (x, y, z) -> (-z, y, x)? Wait:
      In right-handed coords:
      Ry(+90°): x' = z, y' = y, z' = -x!
      YES!! Under Ry(+90°):
        - (-X) maps to (+Z) -> FAN BEZEL FACES STRAIGHT UP!!
        - (+X) maps to (-Z) -> +X WALL / FEET SIT ON DESK!!
        - To seat `x_bottom_mm` flush at world Z = 0: set `root.location.z = +x_bottom_mm * MM`!
    """
    root.rotation_euler = (0.0, math.radians(90.0), math.radians(rot_z_deg))
    # Compute exact world z shift from x_bottom_mm (since z_world = -x_local + z_loc)
    root.location = (x_desk_mm * MM, y_desk_mm * MM, x_bottom_mm * MM)


def add_volumetric_cloud(name, x0, x1, y0, y1, z0, z1, mat, parent=None):
    ob = add_box_mm(name, x0, x1, y0, y1, z0, z1, mat, parent)
    ob.visible_shadow = False
    return ob


def shoot(sc, fname, loc_m, tgt_m, lens_mm=50.0):
    cam_d = bpy.data.cameras.new("CamV25")
    cam_d.lens = lens_mm; cam_d.clip_end = 100.0; cam_d.dof.use_dof = False
    cam_o = bpy.data.objects.new("CamV25", cam_d)
    sc.collection.objects.link(cam_o)
    sc.camera = cam_o
    cam_o.location = Vector(loc_m)
    cam_o.rotation_euler = (Vector(tgt_m) - Vector(loc_m)).to_track_quat("-Z", "Y").to_euler()
    out_p = os.path.join(OUT_DIR, fname)
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 94
    sc.render.filepath = out_p
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"[V25 SHOT DONE] {fname} in {time.time() - t0:.1f}s -> {out_p}")


# =============================================================================
# ALL 9 RELEASE v2.5 PLATES
# =============================================================================

def render_shot_01(samples, res):
    """V25_01: Duo Slim standing vertically FAN-UP on its 4 integrated +X desk feet (Apple White Studio)."""
    sc = SP.init_apple_white_studio(samples=samples, res=res)[0]
    mats = SP.make_user_palette()
    root, _ = build_module_assembly("SlimHero", "duo_slim", mats)
    orient_fanup(root, x_bottom_mm=87.3, x_desk_mm=-62.7, y_desk_mm=+80.8, rot_z_deg=0.0)
    # Lower architectural 3/4 view so BOTH the top louver bezel/orange stripe AND the 4.5 mm +X desk feet gap read crisply!
    shoot(sc, "V25_01_duo_slim_fanup_hero_white.jpg", (-0.42, -0.58, 0.23), (0.0, -0.01, 0.115), lens_mm=60.0)


def render_shot_02(samples, res):
    """V25_02: Duo v2.4 (6.67 L) vs Duo Slim v2.5 (5.96 L) Horizontal + Fan-Up Comparison (Apple White Studio)."""
    sc = SP.init_apple_white_studio(samples=samples, res=res)[0]
    mats = SP.make_user_palette()
    # Clean 110 mm spacing between all 3 units (ZERO overlap!):
    # Left: Standard Duo v2.4 Horizontal (X_span ~241 mm -> centered at -310 mm)
    r_duo, _ = build_module_assembly("DuoV24", "duo", mats)
    r_duo.location = ((-310.0 + 37.4) * MM, 78.0 * MM, 3.2 * MM)
    r_duo.rotation_euler = (0.0, 0.0, math.radians(10.0))
    # Center: Duo Slim v2.5 Horizontal (-10.6% smaller, zero top sockets -> centered at +15 mm)
    r_slm, _ = build_module_assembly("DuoSlimH", "duo_slim", mats)
    r_slm.location = ((+15.0 + 35.0) * MM, 80.0 * MM, 0.0)
    r_slm.rotation_euler = (0.0, 0.0, math.radians(10.0))
    # Right: Second Duo Slim standing vertically FAN-UP on its +X feet (centered at +295 mm!)
    r_slv, _ = build_module_assembly("DuoSlimV", "duo_slim", mats)
    orient_fanup(r_slv, x_bottom_mm=87.3, x_desk_mm=+295.0 - 62.7, y_desk_mm=+80.8, rot_z_deg=0.0)
    shoot(sc, "V25_02_duo_slim_vs_duo_v24_compare_white.jpg", (0.00, -1.32, 0.36), (-0.01, 0.01, 0.105), lens_mm=54.0)


def render_shot_03(samples, res):
    """V25_03: Full Desktop Family Standing Vertically FAN-UP (Solo, Duo v2.4, Duo Slim v2.5, Quad)."""
    sc = SP.init_apple_white_studio(samples=samples, res=res)[0]
    mats = SP.make_user_palette()
    lineup = [
        ("Solo",    "solo",     83.2, -310.0, 84.0),
        ("DuoV24",  "duo",      83.2, -135.0, 128.0),
        ("DuoSlim", "duo_slim", 87.3,  +55.0, 125.4),
        ("Quad",    "quad",     83.2, +285.0, 246.6),
    ]
    for nm, kind, xb, xc, zt in lineup:
        r, _ = build_module_assembly(nm, kind, mats)
        orient_fanup(r, x_bottom_mm=xb, x_desk_mm=xc - 0.5 * zt, y_desk_mm=+80.0, rot_z_deg=0.0)
    shoot(sc, "V25_03_family_fanup_lineup_white.jpg", (-0.06, -1.32, 0.42), (0.01, -0.01, 0.125), lens_mm=52.0)


def make_oiled_walnut_mat():
    m = bpy.data.materials.new("OiledWalnutDesk"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Roughness"].default_value = 0.34
    bs.inputs["Coat Weight"].default_value = 0.22
    bs.inputs["Coat Roughness"].default_value = 0.24
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.6, 12.0, 2.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 4.2; n.inputs["Detail"].default_value = 8.0; n.inputs["Distortion"].default_value = 1.4
    nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.25; cr.color_ramp.elements[0].color = (0.048, 0.025, 0.013, 1.0)
    cr.color_ramp.elements[1].position = 0.78; cr.color_ramp.elements[1].color = (0.145, 0.082, 0.042, 1.0)
    nt.links.new(n.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bs.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.08; bump.inputs["Distance"].default_value = 0.001
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bs.inputs["Normal"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    return m


def render_shot_04(samples, res):
    """V25_04: NEW FLAGSHIP HERO — MS-A2 + Switch Base on BOTTOM + 2x Duo Slim on TOP (Walnut Desk)!"""
    import render_cat04_cat06_6up_v25 as C6
    sc = SP.init_apple_white_studio(samples=samples, res=res)[0]
    mats = SP.make_user_palette()
    m_walnut = make_oiled_walnut_mat()
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.45, -0.025))
    desk = bpy.context.active_object; desk.name = "WalnutDesk"
    desk.scale = (4.6, 2.8, 0.05); bpy.ops.object.transform_apply(scale=True)
    desk.data.materials.append(m_walnut)

    stack_root = bpy.data.objects.new("FlagshipMSA2Base2xSlim", None)
    sc.collection.objects.link(stack_root)
    stack_root.location = (0.032, 0.076, 3.2 * MM)
    stack_root.rotation_euler = (0.0, 0.0, math.radians(32.0))

    # Tier 1 (BOTTOM): MS-A2 + Switch Coordination Host (heavy weighted desk base, Z = 0..144.0)
    r_base, _ = C6.build_head_assembly("BaseMSA2", mats, translucent=False)
    r_base.parent = stack_root
    r_base.location = (0.0, 0.0, 0.0)

    # Tier 2 & Tier 3 (TOP): 2x Duo Slim Horizontal (Top-Stand) stacked cleanly on top of MS-A2 Base!
    # Centered subtly inside MS-A2's 241x216 deck (X shift -2.5 mm so left bezels step in cleanly, Y shift +0.0 mm)
    r_s1, _ = build_module_assembly("SlimT2", "duo_slim_horiz", mats, include_nafc1=True)
    r_s1.parent = stack_root
    r_s1.location = (-2.0 * MM, -2.0 * MM, (144.0 + 3.2) * MM)

    r_s2, _ = build_module_assembly("SlimT3", "duo_slim_horiz", mats, include_nafc1=False)
    r_s2.parent = stack_root
    r_s2.location = (-2.0 * MM, -2.0 * MM, (144.0 + 3.2 + 125.4 + 3.2) * MM)

    shoot(sc, "V25_04_flagship_msa2_bottom_2x_duo_slim_top.jpg", (-0.54, -0.86, 0.35), (0.01, 0.0, 0.205), lens_mm=50.0)


def render_shot_05(samples, res):
    """V25_05: Rear 3/4 Macro of Duo Slim Fan-Up showing Rear Gate, NA-FC1 Clip & +X Bottom Feet."""
    sc = SP.init_apple_white_studio(samples=samples, res=res)[0]
    mats = SP.make_user_palette()
    root, _ = build_module_assembly("SlimRear", "duo_slim_sidemount", mats, include_nafc1=True)
    orient_fanup(root, x_bottom_mm=87.3, x_desk_mm=-62.7, y_desk_mm=+80.8, rot_z_deg=0.0)
    shoot(sc, "V25_05_duo_slim_rear_nafc1_and_feet_macro.jpg", (-0.38, +0.58, 0.26), (0.0, +0.02, 0.115), lens_mm=54.0)


def render_shot_06(samples, res):
    """V25_06: Top-Sliced Interior Hero of Duo Slim showing 2,500-Gen 3D Scimitar Vanes + Organic S-Lattice + T30!"""
    sc = make_dark_studio(samples=samples, res=res, exposure=-0.28, light_scale=0.85)
    mats = SP.make_user_palette()
    root, _ = build_module_assembly(
        "SlimInt", "duo_slim_sidemount", mats, translucent=False, cutaway_z_mm=52.0, include_nafc1=False, include_sparks=False,
    )
    root.location = (0.032, 0.080, 0.0)
    m_in = WT.make_zone_gas_mat("SlimInGas", (0.04, 0.62, 1.00), (0.02, 0.94, 0.96), density=8.0, emit_str=3.2, axis="X")
    m_by, _ = WT.make_local_coflow_gas_mat("SlimBayGas", 64.3, density=5.5, emit_str=2.4, shape_mode="ellipsoid")
    m_ex = WT.make_zone_gas_mat("SlimExGas", (1.00, 0.64, 0.06), (1.00, 0.28, 0.04), density=9.5, emit_str=3.8, axis="Y")
    add_volumetric_cloud("GasIn", -148, -74, -176, -62, 10, 44, m_in, root)
    add_volumetric_cloud("GasBy", -70, +70, -144, +10, 12, 42, m_by, root)
    add_volumetric_cloud("GasEx", -68, +68, +14, +74, 10, 46, m_ex, root)
    shoot(sc, "V25_06_duo_slim_interior_scimitar_cutaway.jpg", (-0.26, -0.42, 0.40), (0.01, -0.01, 0.025), lens_mm=50.0)


def render_shot_07(samples, res):
    """V25_07: Translucent Vertical FAN-UP Duo Slim Volumetric Downflow Thermal Simulation."""
    sc = make_dark_studio(samples=samples, res=res, exposure=-0.38, light_scale=0.45)
    mats = SP.make_user_palette()
    root, _ = build_module_assembly("SlimFanUpSim", "duo_slim_sidemount", mats, translucent=True, flir_temp=64.5, include_nafc1=True)
    orient_fanup(root, x_bottom_mm=87.3, x_desk_mm=-62.7, y_desk_mm=+80.8, rot_z_deg=0.0)
    m_in = WT.make_zone_gas_mat("FUIn", (0.02, 0.48, 1.00), (0.02, 0.92, 0.98), density=22.0, emit_str=7.5, axis="X")
    m_by, _ = WT.make_local_coflow_gas_mat("FUBay", 64.5, density=17.0, emit_str=5.6, shape_mode="ellipsoid")
    m_ex = WT.make_zone_gas_mat("FUEx", (1.00, 0.62, 0.05), (1.00, 0.22, 0.02), density=24.0, emit_str=8.2, axis="Y")
    add_volumetric_cloud("FU_In", -235, -142, -172, -62, 8, 118, m_in, root)
    add_volumetric_cloud("FU_By", -138, +74, -175, +16, 8, 118, m_by, root)
    add_volumetric_cloud("FU_Ex", -74, +74, +14, +135, 8, 118, m_ex, root)
    shoot(sc, "V25_07_duo_slim_fanup_downflow_volumetric.jpg", (-0.54, -0.34, 0.30), (0.0, 0.04, 0.135), lens_mm=50.0)


def render_shot_08(samples, res):
    """V25_08: Twin Side-Mount 2x Duo Slim Fan-Up on MS-A2 Base + Duo Classic Clean Tower Comparison!"""
    import render_cat04_cat06_6up_v25 as C6
    sc = SP.init_apple_white_studio(samples=samples, res=res)[0]
    mats = SP.make_user_palette()
    m_walnut = make_oiled_walnut_mat()
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.45, -0.025))
    desk = bpy.context.active_object; desk.name = "WalnutDesk"
    desk.scale = (5.0, 2.8, 0.05); bpy.ops.object.transform_apply(scale=True)
    desk.data.materials.append(m_walnut)

    # Left: MS-A2 Base + 2x Duo Slim Side-Mount standing vertically side-by-side on top!
    l_root = bpy.data.objects.new("MSA2_TwinSideMount", None)
    sc.collection.objects.link(l_root)
    l_root.location = (-0.24, 0.076, 3.2 * MM)
    l_root.rotation_euler = (0.0, 0.0, math.radians(24.0))
    rb, _ = C6.build_head_assembly("L_MSA2", mats, translucent=False)
    rb.parent = l_root
    # Two Duo Slim Side-Mount standing vertically side-by-side on top of MS-A2 roof (Z = 144.0)!
    # Under orient_fanup: local Z (0..125.4) maps to X! Place left at X=-155..-29.6, right at X=-27.6..+97.8 -> centered on MS-A2 (-158..+83)!
    for si, x_sh in enumerate((-156.0, -28.0)):
        rs, _ = build_module_assembly(f"L_SlimSM{si}", "duo_slim_sidemount", mats, include_nafc1=False)
        rs.parent = l_root
        rs.rotation_euler = (0.0, math.radians(90.0), 0.0)
        rs.location = (x_sh * MM, -4.0 * MM, (144.0 + 87.3) * MM)

    # Right: Clean 3x Duo Classic Vertical Tower (840 W, flush interlocking monolith!)
    r_root = bpy.data.objects.new("DuoClassic3Tower", None)
    sc.collection.objects.link(r_root)
    r_root.location = (+0.26, 0.076, 3.2 * MM)
    r_root.rotation_euler = (0.0, 0.0, math.radians(24.0))
    for ti in range(3):
        rd, _ = build_module_assembly(f"R_DuoC{ti}", "duo", mats, include_nafc1=(ti == 0))
        rd.parent = r_root
        rd.location = (0.0, 0.0, ti * 128.4 * MM)

    shoot(sc, "V25_08_msa2_twin_sidemount_vs_duo_classic_tower.jpg", (0.00, -1.24, 0.40), (0.01, 0.0, 0.20), lens_mm=50.0)


def render_shot_09(samples, res):
    """V25_09: NEW FLAGSHIP 735 W LIVE VOLUMETRIC THERMAL SIM — MS-A2 Base + 2x Duo Slim Top!"""
    import render_cat04_cat06_6up_v25 as C6
    sc = make_dark_studio(samples=samples, res=res, exposure=-0.42, light_scale=0.42)
    mats = SP.make_user_palette()
    stack_root = bpy.data.objects.new("Flagship735WSim", None)
    sc.collection.objects.link(stack_root)
    stack_root.location = (0.032, 0.076, 3.2 * MM)
    stack_root.rotation_euler = (0.0, 0.0, math.radians(32.0))

    m_in = WT.make_zone_gas_mat("S3In", (0.02, 0.46, 1.00), (0.02, 0.92, 0.98), density=21.0, emit_str=7.2, axis="X")
    # Tier 1: MS-A2 + Switch Base
    r1, cfg1 = C6.build_head_assembly("T1_MSA2", mats, translucent=True, flir_temp=63.4)
    r1.parent = stack_root; r1.location = (0.0, 0.0, 0.0)
    # Tier 2 & 3: 2x Duo Slim Horizontal on Top!
    r2, cfg2 = build_module_assembly("T2_Slim", "duo_slim_horiz", mats, translucent=True, flir_temp=64.3, include_nafc1=True)
    r2.parent = stack_root; r2.location = (-2.0 * MM, -2.0 * MM, (144.0 + 3.2) * MM)
    r3, cfg3 = build_module_assembly("T3_Slim", "duo_slim_horiz", mats, translucent=True, flir_temp=64.5, include_nafc1=False)
    r3.parent = stack_root; r3.location = (-2.0 * MM, -2.0 * MM, (144.0 + 3.2 + 125.4 + 3.2) * MM)

    for nm, r, cfg, t_pk, is_slim in [
        ("T1", r1, cfg1, 63.4, False),
        ("T2", r2, cfg2, 64.3, True),
        ("T3", r3, cfg3, 64.5, True),
    ]:
        m_by, _ = WT.make_local_coflow_gas_mat(f"{nm}_BayG", t_pk, density=15.0, emit_str=5.2, shape_mode="ellipsoid")
        m_ex = WT.make_zone_gas_mat(f"{nm}_ExG", (1.00, 0.60, 0.05), (1.00, 0.22, 0.02), density=22.0, emit_str=7.6, axis="Y")
        z0, z1 = cfg["bays"][0], cfg["z_top"] - 4.0
        add_volumetric_cloud(f"{nm}_In", -240 if not is_slim else -232, -144, -175, -62, z0, z1, m_in, r)
        add_volumetric_cloud(f"{nm}_By", -140, +74, -176, +18, z0, z1, m_by, r)
        add_volumetric_cloud(f"{nm}_Ex", -74,  +74, +22, +148, z0, z1, m_ex, r)

    shoot(sc, "V25_09_flagship_msa2_bottom_2x_duo_slim_volumetric.jpg", (-0.68, -0.78, 0.38), (0.01, 0.02, 0.205), lens_mm=48.0)


SHOTS = {
    1: render_shot_01,
    2: render_shot_02,
    3: render_shot_03,
    4: render_shot_04,
    5: render_shot_05,
    6: render_shot_06,
    7: render_shot_07,
    8: render_shot_08,
    9: render_shot_09,
}


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--shots", required=True, help="Comma-separated shot numbers (1..9)")
    ap.add_argument("--samples", type=int, default=160)
    ap.add_argument("--w", type=int, default=2400)
    ap.add_argument("--h", type=int, default=1800)
    args = ap.parse_args(argv)
    for tok in args.shots.split(","):
        sid = int(tok.strip())
        SHOTS[sid](args.samples, (args.w, args.h))


if __name__ == "__main__":
    main()
