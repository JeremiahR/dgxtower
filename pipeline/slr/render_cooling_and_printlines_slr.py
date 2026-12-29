#!/usr/bin/env python3
"""
COOLING / AIRFLOW CUTAWAY, OPEN FAN-PLENUM & ARCHITECTURAL PRINT-LINES SLR RENDERER
(`/home/jeremiah/code/msa2frame/desktop_dual_spark/scripts/render_cooling_and_printlines_slr.py`)

Renders 3 focus-stacked `3200x1800` cinema SLR plates in parallel across `spark-1..3`:
  - `--plate cutaway`    -> `21_internal_cutaway_airflow_slr.png`
      True sliced cutaway of the Two-Tone Dark Gray / Charcoal / Signal Orange `Quad + MS-A2/Switch`
      on the oiled walnut desk showing 3x T30 blowers, 4x turning vanes, 45° V-chevrons & diamond
      vortex mixers, 4x Champagne-Gold GB10 Sparks, MS-A2, Switch on Orange Tray, and glowing 3D
      cold-blue -> warm-amber -> hot-crimson airflow streamlines!
  - `--plate fan_plenum` -> `22_fan_plenum_intake_view_slr.png`
      Open fan-chamber architectural view (Bezel + 40 PPI foam + Orange Retainer laid cleanly aside)
      exposing 3x Phanteks T30-120 LCP impellers, wall-anchored 45° captive M4 hex-nut bosses,
      zero-support 45° V-arch, and rear-left PWM chases.
  - `--plate printlines` -> `23_print_lines_architectural_detail_slr.png`
      Extreme raking-light macro right on the 3-way corner junction + hovered pyramidal foot where
      perpendicular 0.20 mm FDM print-layer orientations (+X flat Bezel & Signal Orange Retainer vs
      +Y upright Body & 45° V-grooves + 45° pyramidal foot terraces) meet as architectural texture!
"""

import argparse
import math
import os
import sys
import numpy as np
import bpy
import bmesh
from mathutils import Vector

ROOT = "/home/jeremiah/code/msa2frame"
OUT_DIR = os.path.join(ROOT, "desktop_dual_spark", "renders", "gallery_20_slr")
MM = 0.001

sys.path.insert(0, os.path.join(ROOT, "desktop_dual_spark", "scripts"))
sys.path.insert(0, os.path.join(ROOT, "video_pipeline"))
import render_hyperreal_4k as HR
import render_gallery_20_1080p as G20
import hardware_ports_and_cables as HPC


def make_directional_fdm_mat(name, rgb, print_axis="Y", rough=0.40, cf_speckle=False, layer_strength=0.14, bevel_r=0.00024):
    """
    Physically accurate directional 0.20 mm FDM layer-line material!
      - `print_axis="Y"`: upright-printed Monolith Body (layers stack along +Y front-to-back -> crisp vertical
                          striations crossing the horizontal 7.2 mm V-grooves + contour terraces on 45° chamfers!)
      - `print_axis="X"`: flat-printed Bezel & Retainer (layers stack along +X depth-wise -> crisp edge strata
                          meeting the Body perpendicular at the Signal Orange seam + PEI textured outer face!)
      - `print_axis="Z"`: flat-printed Ventilated Switch Tray (layers stack along +Z!)
    """
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")

    bev = nt.nodes.new("ShaderNodeBevel"); bev.samples = 8; bev.inputs["Radius"].default_value = bevel_r
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 0.012

    # Fine carbon/PEI micro-grain
    noise_cf = nt.nodes.new("ShaderNodeTexNoise")
    noise_cf.inputs["Scale"].default_value = 1850.0 if cf_speckle else 820.0
    noise_cf.inputs["Detail"].default_value = 10.0
    noise_cf.inputs["Roughness"].default_value = 0.72

    # TRUE 0.20 mm FDM layer striations strictly perpendicular to each part's actual build-plate axis!
    # 0.20 mm pitch = 5000 lines/m -> Wave Texture Scale = 795 cycles/(2pi) ≈ 820 in Blender Object coords!
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = print_axis
    wave.wave_profile = "SIN"
    wave.inputs["Scale"].default_value = 420.0  # tuned so 0.20-0.25 mm layers read cleanly at SLR macro scale!
    wave.inputs["Distortion"].default_value = 0.08
    wave.inputs["Detail"].default_value = 1.0

    # Slight gloss/color modulation per extrusion bead (authentic specular shimmer across real 3D-printed layers!)
    base_lin = HR.srgb_to_lin(rgb)
    mix_ly = nt.nodes.new("ShaderNodeMix"); mix_ly.data_type = "RGBA"
    mix_ly.inputs["A"].default_value = (*(c * 0.90 for c in base_lin), 1.0)
    mix_ly.inputs["B"].default_value = (*(min(1.0, c * 1.12 + 0.004) for c in base_lin), 1.0)
    nt.links.new(wave.outputs["Fac"], mix_ly.inputs["Factor"])

    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = "RGBA"; mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.34
    nt.links.new(mix_ly.outputs["Result"], mix_ao.inputs["A"])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

    # Roughness variation between layer crest (glossy) and layer trough (matte)
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = max(0.18, rough - 0.11)
    mr.inputs["To Max"].default_value = min(0.78, rough + 0.10)
    nt.links.new(wave.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    bsdf.inputs["Metallic"].default_value = 0.10 if cf_speckle else 0.0
    bsdf.inputs["Specular IOR Level"].default_value = 0.48

    bump_cf = nt.nodes.new("ShaderNodeBump")
    bump_cf.inputs["Strength"].default_value = 0.085 if cf_speckle else 0.032
    bump_cf.inputs["Distance"].default_value = 0.00022

    bump_ly = nt.nodes.new("ShaderNodeBump")
    bump_ly.inputs["Strength"].default_value = layer_strength
    bump_ly.inputs["Distance"].default_value = 0.00032

    nt.links.new(tc.outputs["Object"], noise_cf.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    nt.links.new(bev.outputs["Normal"], bump_cf.inputs["Normal"])
    nt.links.new(noise_cf.outputs["Fac"], bump_cf.inputs["Height"])
    nt.links.new(bump_cf.outputs["Normal"], bump_ly.inputs["Normal"])
    nt.links.new(wave.outputs["Fac"], bump_ly.inputs["Height"])
    nt.links.new(bump_ly.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def slice_mesh_cutaway(obj, x_cut_local_mm=None, y_cut_local_mm=None, z_cut_local_mm=None, keep_x_lt=True, keep_y_gt=True, keep_z_lt=True):
    """Cleanly bisects a Blender mesh object in local coordinates for a crisp architectural CAD cutaway!"""
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode="EDIT")
    bm = bmesh.from_edit_mesh(obj.data)
    if x_cut_local_mm is not None:
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(
            bm, geom=geom,
            plane_co=(x_cut_local_mm * MM, 0.0, 0.0),
            plane_no=(1.0 if keep_x_lt else -1.0, 0.0, 0.0),
            clear_outer=True, clear_inner=False,
        )
    if y_cut_local_mm is not None:
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(
            bm, geom=geom,
            plane_co=(0.0, y_cut_local_mm * MM, 0.0),
            plane_no=(0.0, -1.0 if keep_y_gt else 1.0, 0.0),
            clear_outer=True, clear_inner=False,
        )
    if z_cut_local_mm is not None:
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(
            bm, geom=geom,
            plane_co=(0.0, 0.0, z_cut_local_mm * MM),
            plane_no=(0.0, 0.0, 1.0 if keep_z_lt else -1.0),
            clear_outer=True, clear_inner=False,
        )
    bmesh.update_edit_mesh(obj.data)
    bpy.ops.object.mode_set(mode="OBJECT")


def make_thermal_stream_mat(name, y_cold_m=-0.088, y_hot_m=+0.155, strength=5.2):
    """
    Physically accurate Object-Y thermal airflow gradient (works natively in Blender 5.0 curves!):
      24°C cold intake cobalt-cyan -> 34°C pressurized plenum cool teal ->
      48°C mid-bay warm gold/amber -> 58-72°C hot rear exhaust crimson-orange!
    """
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    trp = nt.nodes.new("ShaderNodeBsdfTransparent")
    emi = nt.nodes.new("ShaderNodeEmission"); emi.inputs["Strength"].default_value = strength
    tc  = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mr  = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = y_cold_m
    mr.inputs["From Max"].default_value = y_hot_m
    mr.inputs["To Min"].default_value = 0.0
    mr.inputs["To Max"].default_value = 1.0
    mr.clamp = True
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    e0 = ramp.color_ramp.elements[0]; e0.position = 0.00; e0.color = (0.02, 0.56, 1.00, 1.0)    # 24°C cold intake cobalt-cyan
    e1 = ramp.color_ramp.elements.new(0.32); e1.color = (0.04, 0.90, 0.86, 1.0)               # pressurized plenum cool teal
    e2 = ramp.color_ramp.elements.new(0.62); e2.color = (1.00, 0.72, 0.10, 1.0)               # heated compute bay warm amber
    e3 = ramp.color_ramp.elements[-1]; e3.position = 0.92; e3.color = (1.00, 0.18, 0.04, 1.0) # 58°C hot rear exhaust crimson-orange
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Y"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], emi.inputs["Color"])
    mix.inputs["Fac"].default_value = 0.86
    nt.links.new(trp.outputs["BSDF"], mix.inputs[1])
    nt.links.new(emi.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return mat


def add_3d_airflow_streamlines(ox, oy, root):
    """Adds physically routed 3D streamlines showing pressurized side-intake -> 90° curved turning vanes -> co-flow bays -> rear exhaust!"""
    col = bpy.context.scene.collection
    m_flow = make_thermal_stream_mat("Airflow_ThermalStream")

    def add_ribbon(nm, pts_local, rad_mm=1.65):
        cd = bpy.data.curves.new(nm, type="CURVE")
        cd.dimensions = "3D"; cd.resolution_u = 36
        cd.bevel_depth = rad_mm * MM; cd.bevel_resolution = 8
        sp = cd.splines.new("NURBS"); sp.points.add(len(pts_local) - 1)
        for i, (x, y, z) in enumerate(pts_local):
            sp.points[i].co = ((x + ox) * MM, (y + oy) * MM, z * MM, 1.0)
            # Slightly thinner at intake & billowing slightly at exhaust
            t = i / max(1, len(pts_local) - 1)
            sp.points[i].radius = 0.85 + 0.35 * math.sin(t * math.pi)
        sp.order_u = min(4, len(pts_local)); sp.use_endpoint_u = True
        ob = bpy.data.objects.new(nm, cd); ob.data.materials.append(m_flow)
        col.objects.link(ob); ob.parent = root
        return ob

    # Quad 4x GB10 bays (Z_seat = 6.2, 66.7, 127.2, 187.7): 3 streamlines per bay!
    for bi, zs in enumerate([6.2, 66.7, 127.2, 187.7]):
        for si, (x_lane, dz_bay) in enumerate([(-48.0, 52.8), (0.0, 53.4), (+46.0, 52.8)]):
            z_in = zs + 24.0 + (si - 1) * 9.0
            pts = [
                (-176.0, -134.0 + si * 10.0, z_in),
                (-135.0, -142.0 + si * 6.0,  z_in),
                (-102.0, -182.0 + si * 4.0,  zs + 38.0),
                (x_lane - 14.0, -186.0,      zs + dz_bay),
                (x_lane,        -150.0,      zs + dz_bay),
                (x_lane,         -68.0,      zs + dz_bay),
                (x_lane,         +12.0,      zs + dz_bay - 2.0),
                (x_lane + 4.0,   +62.0,      zs + dz_bay + 4.0),
            ]
            add_ribbon(f"Flow_GB{bi}_{si}", pts, rad_mm=1.75)

    # Top MS-A2 + Switch Head-Unit (zh = 247.2): MS-A2 upper/lower plenums + Switch diamond-tray updraft!
    zh = 247.2
    for si, x_lane in enumerate([-62.0, -16.0, +34.0]):
        # MS-A2 upper CPU plenum (Z = zh + 66.0)
        add_ribbon(f"Flow_A2_{si}", [
            (-176.0, -132.0 + si * 10.0, zh + 54.0),
            (-135.0, -144.0 + si * 6.0,  zh + 58.0),
            (-98.0,  -184.0,             zh + 64.0),
            (x_lane, -172.0,             zh + 67.0),
            (x_lane,  -72.0,             zh + 67.5),
            (x_lane,  +20.0,             zh + 66.5),
            (x_lane,  +66.0,             zh + 69.0),
        ], rad_mm=1.80)
        # Switch Bay 2 through diamond tray (Z = zh + 122.0)
        add_ribbon(f"Flow_SW_{si}", [
            (-176.0, -130.0 + si * 9.0,  zh + 96.0),
            (-135.0, -140.0 + si * 6.0,  zh + 102.0),
            (x_lane, -175.0,             zh + 114.0),
            (x_lane,  -80.0,             zh + 121.0),
            (x_lane,  +18.0,             zh + 123.0),
            (x_lane,  +64.0,             zh + 126.0),
        ], rad_mm=1.65)


def load_module_stls(mod_key: str):
    if mod_key == "solo":
        return (
            HR.load_body("solo/DGX_Stack_Solo_Monolith_Body.stl", 84.0),
            HR.load_fascia("solo/DGX_Stack_Solo_Side40PPI_Retainer.stl", -152.0, 84.0),
            HR.load_fascia("solo/DGX_Stack_Solo_Side40PPI_Bezel.stl", -162.8, 84.0),
            HR.load_gate("solo/DGX_Stack_Solo_Rear_Cable_Gate.stl", +84.0, 45.0, 0.8),
            None, 84.0,
            [(-126.0 + dy, 42.0 + dz) for dy in (-35.75, 35.75) for dz in (-35.75, 35.75)] + [(+21.5, 14.0), (+21.5, 70.0)],
            [(-126.0, 42.0, 36.0)],
        )
    elif mod_key == "solo_92mm":
        return (
            HR.load_body("solo_92mm/DGX_Stack_Solo_92mm_Monolith_Body.stl", 96.0),
            HR.load_fascia("solo_92mm/DGX_Stack_Solo_92mm_Side40PPI_Retainer.stl", -152.0, 96.0),
            HR.load_fascia("solo_92mm/DGX_Stack_Solo_92mm_Side40PPI_Bezel.stl", -162.8, 96.0),
            HR.load_gate("solo_92mm/DGX_Stack_Solo_92mm_Rear_Cable_Gate.stl", +84.0, 45.0, 0.8),
            None, 96.0,
            [(-126.0 + dy, 48.0 + dz) for dy in (-41.25, 41.25) for dz in (-41.25, 41.25)] + [(+21.5, 14.0), (+21.5, 82.0)],
            [(-126.0, 48.0, 42.0)],
        )
    elif mod_key == "duo":
        return (
            HR.load_body("duo/DGX_Stack_Duo_Monolith_Body.stl", 144.0),
            HR.load_fascia("duo/DGX_Stack_Duo_Side40PPI_Retainer.stl", -152.0, 144.0),
            HR.load_fascia("duo/DGX_Stack_Duo_Side40PPI_Bezel.stl", -162.8, 144.0),
            HR.load_gate("duo/DGX_Stack_Duo_Rear_Cable_Gate.stl", +84.0, 45.0, 0.8),
            None, 144.0,
            [(-126.0 + dy, 72.0 + dz) for dy in (-62.25, 62.25) for dz in (-62.25, 62.25)] + [(+22.0, 14.0), (+22.0, 130.0)],
            [(-126.0, 72.0, 64.0)],
        )
    elif mod_key == "quad":
        return (
            HR.load_body("quad/DGX_Stack_Quad_Monolith_Body.stl", 246.6),
            HR.load_fascia("quad/DGX_Stack_Quad_Side40PPI_Retainer.stl", -152.0, 246.6),
            HR.load_fascia("quad/DGX_Stack_Quad_Side40PPI_Bezel.stl", -162.8, 246.6),
            HR.load_gate("quad/DGX_Stack_Quad_Rear_Cable_Gate.stl", +84.0, 45.0, 0.8),
            None, 246.6,
            [(-124.0 + dy, cz + dz) for cz in (63.0, 183.0) for dy in (-52.5, 52.5) for dz in (-52.5, 52.5)] + [(+21.5, 14.0), (+21.5, 123.3), (+21.5, 232.6)],
            [(-124.0, 63.0, 56.0), (-124.0, 183.0, 56.0)],
        )
    else:
        return (
            HR.load_body("msa2_switch_head/DGX_Stack_MSA2Switch_Monolith_Body.stl", 144.0),
            HR.load_fascia("msa2_switch_head/DGX_Stack_MSA2Switch_Side40PPI_Retainer.stl", -152.0, 144.0),
            HR.load_fascia("msa2_switch_head/DGX_Stack_MSA2Switch_Side40PPI_Bezel.stl", -162.8, 144.0),
            HR.load_gate("msa2_switch_head/DGX_Stack_MSA2Switch_Rear_Gate.stl", +84.0, 45.0, 7.5),
            HR.load_tray("msa2_switch_head/DGX_Stack_MSA2Switch_Tray_Insert.stl", -16.5, -70.0, 85.5), 144.0,
            [(-124.0 + dy, 72.0 + dz) for dy in (-52.5, 52.5) for dz in (-52.5, 52.5)] + [(+22.0, 14.0), (+22.0, 130.0)],
            [(-124.0, 72.0, 56.0)],
        )


def place_module_stack(tag, mod_keys, cache, mats, x_desk_mm, y_desk_mm, rot_z_deg=28.0):
    """Stacks any sequence of modules (bottom -> top) with crisp 0.6 mm horizontal reveal seam & real M4 bolts!"""
    m_body, m_fascia, m_orange, m_tray, m_fan, m_foam, m_bolt, m_hex = mats
    root = bpy.data.objects.new(f"ModStack_{tag}", None)
    bpy.context.scene.collection.objects.link(root)
    root.location = (x_desk_mm * MM, y_desk_mm * MM, 3.2 * MM)
    root.rotation_euler = (0.0, 0.0, math.radians(rot_z_deg))
    ox, oy = +32.0, +88.0
    z_cur = 0.0
    for mi, mk in enumerate(mod_keys):
        b_m, r_m, f_m, g_m, t_m, z_top, b_pts, fans = cache[mk]
        HR.add_mesh(f"{tag}_{mi}_B", b_m, m_body,   (ox, oy, z_cur)).parent = root
        HR.add_mesh(f"{tag}_{mi}_R", r_m, m_orange, (ox, oy, z_cur)).parent = root
        HR.add_mesh(f"{tag}_{mi}_F", f_m, m_fascia, (ox, oy, z_cur)).parent = root
        HR.add_mesh(f"{tag}_{mi}_G", g_m, m_fascia, (ox, oy, z_cur)).parent = root
        if t_m is not None:
            HR.add_mesh(f"{tag}_{mi}_T", t_m, m_tray, (ox, oy, z_cur)).parent = root
        # Dark acoustic foam + fan hubs behind louvers
        f_h = z_top - 16.0
        HR.add_box(f"{tag}_{mi}_Fm", -156.0 + ox, -124.0 + oy, z_cur + 8.0, 6.5, 118.0 if mk != "duo" else 136.0, f_h, m_foam).parent = root
        for fi, (fy, fz, fr) in enumerate(fans):
            hb = HR.add_cyl(f"{tag}_{mi}_Hub{fi}", 0, 0, 0, fr * 0.34, 24.0, m_fan, verts=24)
            hb.rotation_euler = (0.0, math.radians(90.0), 0.0)
            hb.location = ((-135.0 + ox) * MM, (fy + oy) * MM, (z_cur + fz) * MM); hb.parent = root
        # Black-oxide M4 socket-head screws
        for bi, (by, bz) in enumerate(b_pts):
            sc_o = HR.add_cyl(f"{tag}_{mi}_M4_{bi}", 0, 0, 0, 3.5, 3.2, m_bolt, verts=16)
            sc_o.rotation_euler = (0.0, math.radians(90.0), 0.0)
            sc_o.location = ((-163.6 + ox) * MM, (by + oy) * MM, (z_cur + bz) * MM); sc_o.parent = root
            hx = HR.add_cyl(f"{tag}_{mi}_Hx_{bi}", 0, 0, 0, 1.75, 1.0, m_hex, verts=6)
            hx.rotation_euler = (0.0, math.radians(90.0), 0.0)
            hx.location = ((-164.9 + ox) * MM, (by + oy) * MM, (z_cur + bz) * MM); hx.parent = root
        z_cur += z_top + 0.6
    return root


def render_plate(plate: str, samples: int, res=(3200, 1800)):
    os.makedirs(OUT_DIR, exist_ok=True)
    G20.GAL_DIR = OUT_DIR
    stls = G20.load_all_stls()
    q4_b, q4_r, q4_f, q4_g, hd_b, hd_r, hd_f, hd_g, hd_t = stls

    sc, cam_o, cam_d = G20.init_scene(samples, res=res, exposure=-0.38)
    studio_mode = (
        "lineup" if plate in ("family_4", "stack_configs", "filter_slide")
        else ("disassembled" if plate == "fan_plenum"
              else ("rear_winner" if plate == "airflow_rear_exhaust" else "front_winner"))
    )
    HR.build_penthouse_studio(studio_mode)
    HR.setup_hdri_and_crosslight(sc, is_rear=(plate == "airflow_rear_exhaust"))

    ox, oy = +32.0, +88.0
    m_body   = make_directional_fdm_mat("Dir_Body",   (84, 90, 98),  print_axis="Y", rough=0.40, cf_speckle=False, layer_strength=0.14)
    m_fascia = make_directional_fdm_mat("Dir_Fascia", (30, 33, 39),  print_axis="X", rough=0.42, cf_speckle=True,  layer_strength=0.16)
    m_orange = make_directional_fdm_mat("Dir_Orange", (236, 86, 20), print_axis="X", rough=0.33, cf_speckle=False, layer_strength=0.15)
    m_tray   = make_directional_fdm_mat("Dir_Tray",   (236, 86, 20), print_axis="Z", rough=0.34, cf_speckle=False, layer_strength=0.12)
    m_al     = HR.make_metal_mat("Cut_SparkGold", (188, 162, 120), rough=0.22, metal=0.90)
    m_a2     = HR.make_metal_mat("Cut_MSA2Gun",   (36, 40, 48),    rough=0.26, metal=0.84)
    m_sw     = HR.make_metal_mat("Cut_SwitchBlk", (26, 28, 34),    rough=0.30, metal=0.78)
    m_fan    = HR.make_simple_mat("Cut_T30",      (22, 24, 29),    rough=0.38, metal=0.14)
    m_foam   = HR.make_simple_mat("Cut_Foam",     (14, 16, 19),    rough=0.96, metal=0.0)
    m_bolt   = HR.make_metal_mat("Cut_Bolt",      (24, 26, 30),    rough=0.22, metal=0.92)
    m_hex    = HR.make_simple_mat("Cut_Hex",      (8, 9, 11),      rough=0.65)
    m_nut    = HR.make_metal_mat("Cut_Nut",       (196, 200, 206), rough=0.18, metal=0.96)

    if plate == "cutaway":
        root = bpy.data.objects.new("Cutaway_Root", None)
        bpy.context.scene.collection.objects.link(root)
        root.location = (+185.0 * MM, +15.0 * MM, 3.2 * MM)
        root.rotation_euler = (0.0, 0.0, math.radians(38.0))
        zh = 247.2

        # Slice the FRONT wall off (keep Y > -186 mm in stack local coords, i.e., Y_mesh > -186 + oy = -98 mm!)
        # so the turning vanes, 45° chevrons, 4x Champagne-Gold Sparks, MS-A2, Switch & 3x T30s are 100% exposed!
        qb = HR.add_mesh("Cut_Q4B", q4_b, m_body, (ox, oy, 0.0)); qb.parent = root
        slice_mesh_cutaway(qb, x_cut_local_mm=None, y_cut_local_mm=-182.0, keep_y_gt=True)
        hb = HR.add_mesh("Cut_HDB", hd_b, m_body, (ox, oy, zh)); hb.parent = root
        slice_mesh_cutaway(hb, x_cut_local_mm=None, y_cut_local_mm=-182.0, keep_y_gt=True)

        # Keep rear gates & switch tray intact + slice side bezel/retainer slightly back to reveal T30 impellers!
        HR.add_mesh("Cut_Q4G", q4_g, m_fascia, (ox, oy, 0.0)).parent = root
        HR.add_mesh("Cut_HDG", hd_g, m_fascia, (ox, oy, zh)).parent = root
        HR.add_mesh("Cut_HDT", hd_t, m_tray,   (ox, oy, zh)).parent = root

        qr = HR.add_mesh("Cut_Q4R", q4_r, m_orange, (ox, oy, 0.0)); qr.parent = root
        slice_mesh_cutaway(qr, y_cut_local_mm=-145.0, keep_y_gt=True)
        qf = HR.add_mesh("Cut_Q4F", q4_f, m_fascia, (ox, oy, 0.0)); qf.parent = root
        slice_mesh_cutaway(qf, y_cut_local_mm=-145.0, keep_y_gt=True)
        hr = HR.add_mesh("Cut_HDR", hd_r, m_orange, (ox, oy, zh)); hr.parent = root
        slice_mesh_cutaway(hr, y_cut_local_mm=-145.0, keep_y_gt=True)
        hf = HR.add_mesh("Cut_HDF", hd_f, m_fascia, (ox, oy, zh)); hf.parent = root
        slice_mesh_cutaway(hf, y_cut_local_mm=-145.0, keep_y_gt=True)

        # Full 3x Phanteks T30-120 blowers + 4x Champagne-Gold GB10s + MS-A2 + Switch + glowing 3D airflow streamlines!
        for fz in (63.0, 183.0):
            HR.add_real_t30_fan(f"Cut_T30_{int(fz)}", -135.0 + ox, -124.0 + oy, fz, m_fan, m_fan, root, include_square_frame=True)
        HR.add_real_t30_fan("Cut_T30_H", -135.0 + ox, -124.0 + oy, zh + 72.0, m_fan, m_fan, root, include_square_frame=True)
        for i, zs in enumerate([6.2, 66.7, 127.2, 187.7]):
            HR.add_box(f"Cut_Spk{i}", 0.0 + ox, -77.0 + oy, zs, 150.0, 150.0, 50.5, m_al, bevel_mm=1.8).parent = root
        HR.add_box("Cut_A2", -16.5 + ox, -70.0 + oy, zh + 14.5, 189.0, 196.0, 48.0, m_a2, bevel_mm=1.6).parent = root
        HR.add_box("Cut_SW", -16.5 + ox, -24.5 + oy, zh + 88.1, 158.0, 101.0, 25.0, m_sw, bevel_mm=1.2).parent = root

        add_3d_airflow_streamlines(ox, oy, root)

        G20.shoot(sc, cam_o, cam_d, "21_internal_cutaway_airflow_slr.png", (+0.12, -1.26, 0.36), (+0.18, +0.02, 0.21), lens_mm=44.0)

    elif plate == "fan_plenum":
        # Open Fan-Plenum Architectural View: Quad + MS-A2/Switch stacked with Bezel, 40 PPI Foam & Orange Retainer
        # cleanly opened aside on the left so all 3 T30 blowers, 45° V-arch, and captive M4 hex-nut bosses shine!
        root = bpy.data.objects.new("FanView_Root", None)
        bpy.context.scene.collection.objects.link(root)
        root.location = (+120.0 * MM, +30.0 * MM, 3.2 * MM)
        root.rotation_euler = (0.0, 0.0, math.radians(18.0))
        zh = 247.2

        HR.add_mesh("FV_Q4B", q4_b, m_body,   (ox, oy, 0.0)).parent = root
        HR.add_mesh("FV_Q4G", q4_g, m_fascia, (ox, oy, 0.0)).parent = root
        HR.add_mesh("FV_HDB", hd_b, m_body,   (ox, oy, zh)).parent = root
        HR.add_mesh("FV_HDG", hd_g, m_fascia, (ox, oy, zh)).parent = root
        HR.add_mesh("FV_HDT", hd_t, m_tray,   (ox, oy, zh)).parent = root
        for i, zs in enumerate([6.2, 66.7, 127.2, 187.7]):
            HR.add_box(f"FV_Spk{i}", 0.0 + ox, -77.0 + oy, zs, 150.0, 150.0, 50.5, m_al, bevel_mm=1.8).parent = root
        HR.add_box("FV_A2", -16.5 + ox, -70.0 + oy, zh + 14.5, 189.0, 196.0, 48.0, m_a2, bevel_mm=1.6).parent = root
        HR.add_box("FV_SW", -16.5 + ox, -24.5 + oy, zh + 88.1, 158.0, 101.0, 25.0, m_sw, bevel_mm=1.2).parent = root

        # 3x Phanteks T30-120 blowers seated flush in their chambers (top Head-Unit fan slid 32 mm out to reveal bosses!)
        HR.add_real_t30_fan("FV_T30_0", -135.0 + ox, -124.0 + oy, 63.0, m_fan, m_fan, root, include_square_frame=True)
        HR.add_real_t30_fan("FV_T30_1", -135.0 + ox, -124.0 + oy, 183.0, m_fan, m_fan, root, include_square_frame=True)
        HR.add_real_t30_fan("FV_T30_H", -135.0 - 48.0 + ox, -124.0 + oy, zh + 72.0, m_fan, m_fan, root, include_square_frame=True)

        # Lay the Signal Orange Retainer, 40 PPI Foam & Dark Charcoal Louvered Bezel cleanly exploded to the left!
        HR.add_mesh("FV_Q4R", q4_r, m_orange, (ox - 125.0, oy, 0.0)).parent = root
        HR.add_mesh("FV_HDR", hd_r, m_orange, (ox - 125.0, oy, zh)).parent = root
        HR.add_box("FV_Fm4", -156.0 - 180.0 + ox, -124.0 + oy, 6.0, 7.0, 124.0, 234.0, m_foam).parent = root
        HR.add_box("FV_FmH", -156.0 - 180.0 + ox, -124.0 + oy, zh + 14.0, 7.0, 118.0, 118.0, m_foam).parent = root
        HR.add_mesh("FV_Q4F", q4_f, m_fascia, (ox - 235.0, oy, 0.0)).parent = root
        HR.add_mesh("FV_HDF", hd_f, m_fascia, (ox - 235.0, oy, zh)).parent = root

        # Steel M4 hex nuts hovering just behind the open top Head-Unit bosses so the slide-in slot mechanism is crystal clear!
        for i, (by, bz) in enumerate([(-124.0 + dy, zh + 72.0 + dz) for dy in (-52.5, 52.5) for dz in (-52.5, 52.5)]):
            HR.add_full_m4_bolt_and_nut(f"FV_HB_{i}", -162.8 - 275.0 + ox, by + oy, bz, 50.0, m_bolt, m_hex, m_nut, root, nut_x_mm=-115.6 - 12.0 + ox)

        # Position Coke can neatly to the right for scale
        if "SodaCan_DisCan" in bpy.data.objects:
            bpy.data.objects["SodaCan_DisCan"].location = (+0.42, -0.14, 0.0)

        G20.shoot(sc, cam_o, cam_d, "22_fan_plenum_intake_view_slr.png", (-0.52, -1.26, 0.34), (-0.02, +0.02, 0.21), lens_mm=44.0)

    elif plate == "printlines":
        # Extreme raking-light macro RIGHT on the 3-way corner junction + slight 8 mm hover showing:
        #   - Bezel (+X flat layers)
        #   - Signal Orange Retainer (+X flat layers)
        #   - Monolith Body (+Y upright layers perpendicular to the 7.2 mm horizontal 45° V-grooves!)
        #   - 45° pyramidal interlocking foot & top socket edge!
        root = bpy.data.objects.new("PrintLines_Root", None)
        bpy.context.scene.collection.objects.link(root)
        root.location = (+185.0 * MM, +15.0 * MM, 3.2 * MM)
        root.rotation_euler = (0.0, 0.0, math.radians(32.0))
        zh = 246.6 + 6.5  # crisp 6.5 mm architectural reveal showing the 45° pyramidal foot dipping into top socket!

        HR.add_mesh("PL_Q4B", q4_b, m_body,   (ox, oy, 0.0)).parent = root
        HR.add_mesh("PL_Q4R", q4_r, m_orange, (ox, oy, 0.0)).parent = root
        HR.add_mesh("PL_Q4F", q4_f, m_fascia, (ox, oy, 0.0)).parent = root
        HR.add_mesh("PL_HDB", hd_b, m_body,   (ox, oy, zh)).parent = root
        HR.add_mesh("PL_HDR", hd_r, m_orange, (ox, oy, zh)).parent = root
        HR.add_mesh("PL_HDF", hd_f, m_fascia, (ox, oy, zh)).parent = root
        for fz in (63.0, 183.0):
            HR.add_real_t30_fan(f"PL_F4_{int(fz)}", -135.0 + ox, -124.0 + oy, fz, m_fan, m_fan, root)
        HR.add_real_t30_fan("PL_FH", -135.0 + ox, -124.0 + oy, zh + 72.0, m_fan, m_fan, root)

        x_head = -163.6 + ox
        q_pts = [(-124.0 + dy, cz + dz) for cz in (63.0, 183.0) for dy in (-52.5, 52.5) for dz in (-52.5, 52.5)] + [(+21.5, 14.0), (+21.5, 102.0), (+21.5, 232.6)]
        h_pts = [(-124.0 + dy, zh + 72.0 + dz) for dy in (-52.5, 52.5) for dz in (-52.5, 52.5)] + [(+22.0, zh + 14.0), (+22.0, zh + 130.0)]
        for i, (by, bz) in enumerate(q_pts + h_pts):
            s = HR.add_cyl(f"PL_M4_{i}", 0, 0, 0, 3.5, 3.2, m_bolt, verts=24); s.rotation_euler = (0.0, math.radians(90.0), 0.0); s.location = (x_head * MM, (by + oy) * MM, bz * MM); s.parent = root
            h = HR.add_cyl(f"PL_H_{i}",  0, 0, 0, 1.75, 1.0, m_hex, verts=6); h.rotation_euler = (0.0, math.radians(90.0), 0.0); h.location = ((x_head - 1.3) * MM, (by + oy) * MM, bz * MM); h.parent = root

        # Add a gentle raking rim light to make the perpendicular 0.20 mm print striations glisten crisply!
        ld = bpy.data.lights.new("LayerRakeRim", type="AREA"); ld.shape = "RECTANGLE"; ld.size = 0.65; ld.size_y = 0.45
        ld.energy = 36.0; ld.color = (1.0, 0.72, 0.42)
        lo = bpy.data.objects.new("LayerRakeRim", ld); sc.collection.objects.link(lo)
        lo.location = Vector((-0.25, -0.42, 0.36))
        lo.rotation_euler = (Vector((+0.16, -0.02, 0.25)) - lo.location).to_track_quat("-Z", "Y").to_euler()

        G20.shoot(sc, cam_o, cam_d, "23_print_lines_architectural_detail_slr.png", (+0.01, -0.52, 0.26), (+0.165, -0.02, 0.252), lens_mm=88.0)

    elif plate == "family_4":
        # v2.1 Magazine Lineup of ALL 5 Modular Building Blocks on the oiled walnut desk:
        #   Solo 80mm (84mm) | Solo 92mm (96mm, NEW!) | Duo (144mm) | Quad (246.6mm) | MS-A2 + Switch Head-Unit (144mm)
        cache = {k: load_module_stls(k) for k in ("solo", "solo_92mm", "duo", "quad", "head")}
        mats = (m_body, m_fascia, m_orange, m_tray, m_fan, m_foam, m_bolt, m_hex)
        for tag, mk, px in [
            ("Solo80", "solo",      -660.0),
            ("Solo92", "solo_92mm", -330.0),
            ("Duo",    "duo",          0.0),
            ("Quad",   "quad",      +330.0),
            ("Head",   "head",      +660.0),
        ]:
            place_module_stack(tag, [mk], cache, mats, px, +20.0, rot_z_deg=28.0)
        if "SodaCan_WideCan" in bpy.data.objects:
            bpy.data.objects["SodaCan_WideCan"].location = (-0.50, -0.24, 0.0)
        G20.shoot(sc, cam_o, cam_d, "24_family_4_modules_lineup_slr.png", (0.0, -2.38, 0.37), (0.0, +0.04, 0.14), lens_mm=40.0)

    elif plate == "stack_configs":
        # Magazine Lineup of 5 Real-World Interlocking Stacking Configurations across the wide walnut desk:
        #   Solo+Solo (2x) | Duo+Solo (3x) | Duo+Duo (4x) | Duo+MS-A2/Switch | Quad+MS-A2/Switch (Flagship 750W!)
        cache = {k: load_module_stls(k) for k in ("solo", "duo", "quad", "head")}
        mats = (m_body, m_fascia, m_orange, m_tray, m_fan, m_foam, m_bolt, m_hex)
        configs = [
            ("S1_1p1",  ["solo", "solo"], -720.0),
            ("S2_2p1",  ["duo",  "solo"], -360.0),
            ("S3_2p2",  ["duo",  "duo"],     0.0),
            ("S4_2pHD", ["duo",  "head"], +360.0),
            ("S5_4pHD", ["quad", "head"], +720.0),
        ]
        for tag, mks, px in configs:
            place_module_stack(tag, mks, cache, mats, px, +25.0, rot_z_deg=26.0)
        # Widen walnut desk slightly & push side plants/lamp gracefully outward to frame all 5 stacks cleanly!
        if "WalnutDesk" in bpy.data.objects:
            bpy.data.objects["WalnutDesk"].scale.x = 1.25
        if "Monstera_RightHero" in bpy.data.objects:
            bpy.data.objects["Monstera_RightHero"].location.x = +1.28
        if "Monstera_LeftBack" in bpy.data.objects:
            bpy.data.objects["Monstera_LeftBack"].location.x = -1.28
        if "DeskLamp_WideLamp" in bpy.data.objects:
            bpy.data.objects["DeskLamp_WideLamp"].location.x = -1.22
        if "SodaCan_WideCan" in bpy.data.objects:
            bpy.data.objects["SodaCan_WideCan"].location = (-0.54, -0.22, 0.0)
        G20.shoot(sc, cam_o, cam_d, "25_stacking_configurations_desk_slr.png", (0.0, -2.72, 0.44), (0.0, +0.05, 0.21), lens_mm=40.0)


    elif plate == "filter_slide":
        # Magazine Plate: Tool-Free Top-Loading 40 PPI Washable Air Filter Slide-Out Cleaning Process!
        # Shows BOTH the stacked Quad+Head-Unit (top 118x118 mm 40 PPI foam pad sliding halfway UP out of the top cassette!)
        # AND a standalone Duo (140 mm) right beside it with its 134x134 mm 40 PPI foam pad sliding halfway UP out of the top slot!
        cache = {k: load_module_stls(k) for k in ("duo", "quad", "head")}
        # High-detail open-cell 40 PPI reticulated PU foam shader (true Voronoi pore micro-bump so it looks like real washable filter foam!)
        mat_p40 = bpy.data.materials.new("Real40PPI_Foam")
        mat_p40.use_nodes = True
        nt = mat_p40.node_tree; bsdf = nt.nodes.get("Principled BSDF")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.feature = "DISTANCE_TO_EDGE"; vor.inputs["Scale"].default_value = 950.0
        mr_c = nt.nodes.new("ShaderNodeMapRange"); mr_c.inputs["From Min"].default_value = 0.0; mr_c.inputs["From Max"].default_value = 0.14; mr_c.inputs["To Min"].default_value = 0.045; mr_c.inputs["To Max"].default_value = 0.008; mr_c.clamp = True
        bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.85; bmp.inputs["Distance"].default_value = 0.0009
        nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
        nt.links.new(vor.outputs["Distance"], mr_c.inputs["Value"])
        nt.links.new(mr_c.outputs["Result"], bsdf.inputs["Base Color"])
        nt.links.new(vor.outputs["Distance"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
        bsdf.inputs["Roughness"].default_value = 0.94

        mats = (m_body, m_fascia, m_orange, m_tray, m_fan, mat_p40, m_bolt, m_hex)

        # Left-center: Standalone Duo (144 mm) with its 40 PPI foam pad pulled 68 mm straight UP out of the top bezel cassette!
        r_duo = place_module_stack("Flt_Duo", ["duo"], cache, mats, -165.0, +20.0, rot_z_deg=32.0)
        # Remove the inner flush foam box and replace with the half-extracted sliding foam pad!
        for ch in list(r_duo.children):
            if ch.name.endswith("_Fm"):
                bpy.data.objects.remove(ch, do_unlink=True)
        HR.add_box("Flt_Duo_SlidingPad", -156.2 + ox, -126.0 + oy, 76.0, 7.2, 134.0, 134.0, mat_p40, bevel_mm=0.8).parent = r_duo

        # Right-center: Stacked Quad + MS-A2/Switch with the top Head-Unit's 40 PPI foam pad pulled 64 mm straight UP!
        r_stk = place_module_stack("Flt_Stack", ["quad", "head"], cache, mats, +225.0, +20.0, rot_z_deg=26.0)
        for ch in list(r_stk.children):
            if ch.name == "Flt_Stack_1_Fm":
                bpy.data.objects.remove(ch, do_unlink=True)
        HR.add_box("Flt_Head_SlidingPad", -156.2 + ox, -124.0 + oy, 247.2 + 78.0, 7.2, 118.0, 118.0, mat_p40, bevel_mm=0.8).parent = r_stk

        # Put a spare clean cut-to-fit 40 PPI pad resting neatly on the walnut desk in front + Coke can for scale!
        HR.add_box("Flt_SparePadDesk", -15.0, -210.0, 0.0, 134.0, 134.0, 9.4, mat_p40, rot_z_deg=-10.0, bevel_mm=0.8)
        if "SodaCan_WideCan" in bpy.data.objects:
            bpy.data.objects["SodaCan_WideCan"].location = (-0.42, -0.18, 0.0)

        G20.shoot(sc, cam_o, cam_d, "26_filter_slide_out_cleaning_slr.png", (-0.08, -1.68, 0.44), (+0.03, +0.02, 0.23), lens_mm=44.0)


    elif plate == "interlock_foot":
        # Crystal-clear focus-stacked hero macro of BOTH the 45° pyramidal interlocking feet under the Head-Unit
        # AND the 4 matching recessed 45° pyramidal top sockets on the Quad roof, with accurate Darker Graphite Gray color!
        root = bpy.data.objects.new("InterlockHero_Root", None)
        bpy.context.scene.collection.objects.link(root)
        root.location = (+185.0 * MM, +15.0 * MM, 3.2 * MM)
        root.rotation_euler = (0.0, 0.0, math.radians(32.0))
        zh = 246.6 + 44.0  # crisp 44 mm vertical hover revealing feet AND top sockets simultaneously!

        HR.add_mesh("IH_Q4B", q4_b, m_body,   (ox, oy, 0.0)).parent = root
        HR.add_mesh("IH_Q4R", q4_r, m_orange, (ox, oy, 0.0)).parent = root
        HR.add_mesh("IH_Q4F", q4_f, m_fascia, (ox, oy, 0.0)).parent = root
        HR.add_mesh("IH_HDB", hd_b, m_body,   (ox, oy, zh)).parent = root
        HR.add_mesh("IH_HDR", hd_r, m_orange, (ox, oy, zh)).parent = root
        HR.add_mesh("IH_HDF", hd_f, m_fascia, (ox, oy, zh)).parent = root
        for fz in (63.0, 183.0):
            HR.add_real_t30_fan(f"IH_F4_{int(fz)}", -135.0 + ox, -124.0 + oy, fz, m_fan, m_fan, root)
        HR.add_real_t30_fan("IH_FH", -135.0 + ox, -124.0 + oy, zh + 72.0, m_fan, m_fan, root)

        x_head = -163.6 + ox
        q_pts = [(-124.0 + dy, cz + dz) for cz in (63.0, 183.0) for dy in (-52.5, 52.5) for dz in (-52.5, 52.5)] + [(+21.5, 14.0), (+21.5, 102.0), (+21.5, 232.6)]
        h_pts = [(-124.0 + dy, zh + 72.0 + dz) for dy in (-52.5, 52.5) for dz in (-52.5, 52.5)] + [(+22.0, zh + 14.0), (+22.0, zh + 130.0)]
        for i, (by, bz) in enumerate(q_pts + h_pts):
            s = HR.add_cyl(f"IH_M4_{i}", 0, 0, 0, 3.5, 3.2, m_bolt, verts=20); s.rotation_euler = (0.0, math.radians(90.0), 0.0); s.location = (x_head * MM, (by + oy) * MM, bz * MM); s.parent = root
            h = HR.add_cyl(f"IH_H_{i}",  0, 0, 0, 1.75, 1.0, m_hex, verts=6); h.rotation_euler = (0.0, math.radians(90.0), 0.0); h.location = ((x_head - 1.3) * MM, (by + oy) * MM, bz * MM); h.parent = root

        # Subtle warm grazing bounce (6.5 W) that lifts the underside feet cleanly without washing out the Graphite Gray wall!
        ld = bpy.data.lights.new("FootGapFill", type="AREA"); ld.shape = "RECTANGLE"; ld.size = 0.65; ld.size_y = 0.30
        ld.energy = 6.5; ld.color = (1.0, 0.86, 0.72)
        lo = bpy.data.objects.new("FootGapFill", ld); sc.collection.objects.link(lo)
        lo.location = Vector((+0.26, -0.74, 0.20))
        lo.rotation_euler = (Vector((+0.18, +0.02, 0.275)) - lo.location).to_track_quat("-Z", "Y").to_euler()

        # Elevated 3/4 view looking slightly down onto Quad's 4 recessed top sockets AND clearly under Head-Unit's 45° feet!
        G20.shoot(sc, cam_o, cam_d, "18_stacking_hover_interlock_slr.png", (+0.05, -0.84, 0.365), (+0.185, +0.02, 0.268), lens_mm=50.0)

    elif plate == "airflow_rear_exhaust":
        # INTERNAL AIRFLOW SHOT #2: Rear-3/4 Thermal Exhaust Cutaway!
        # Shows true 24°C cold-cyan -> 45°C golden-amber -> 58°C hot crimson-orange airflow sweeping across
        # 4x GB10 + MS-A2 + Switch and shooting cleanly out the 40 mm rear aerodynamic exhaust splitter hoods!
        root = bpy.data.objects.new("RearAirflow_Root", None)
        bpy.context.scene.collection.objects.link(root)
        root.location = (+85.0 * MM, +25.0 * MM, 3.2 * MM)
        root.rotation_euler = (0.0, 0.0, math.radians(-136.0))
        zh = 247.2

        # Slice the right cheek wall off (keep X < +68 mm in mesh coords -> exposes full bay depth & hot exhaust plumes!)
        qb = HR.add_mesh("RA_Q4B", q4_b, m_body, (ox, oy, 0.0)); qb.parent = root
        slice_mesh_cutaway(qb, x_cut_local_mm=+68.0, keep_x_lt=True)
        hb = HR.add_mesh("RA_HDB", hd_b, m_body, (ox, oy, zh)); hb.parent = root
        slice_mesh_cutaway(hb, x_cut_local_mm=+68.0, keep_x_lt=True)

        HR.add_mesh("RA_Q4R", q4_r, m_orange, (ox, oy, 0.0)).parent = root
        HR.add_mesh("RA_Q4F", q4_f, m_fascia, (ox, oy, 0.0)).parent = root
        HR.add_mesh("RA_Q4G", q4_g, m_fascia, (ox, oy, 0.0)).parent = root
        HR.add_mesh("RA_HDR", hd_r, m_orange, (ox, oy, zh)).parent = root
        HR.add_mesh("RA_HDF", hd_f, m_fascia, (ox, oy, zh)).parent = root
        HR.add_mesh("RA_HDG", hd_g, m_fascia, (ox, oy, zh)).parent = root
        HR.add_mesh("RA_HDT", hd_t, m_tray,   (ox, oy, zh)).parent = root

        for fz in (63.0, 183.0):
            HR.add_real_t30_fan(f"RA_T30_{int(fz)}", -135.0 + ox, -124.0 + oy, fz, m_fan, m_fan, root, include_square_frame=True)
        HR.add_real_t30_fan("RA_T30_H", -135.0 + ox, -124.0 + oy, zh + 72.0, m_fan, m_fan, root, include_square_frame=True)

        for i, zs in enumerate([6.2, 66.7, 127.2, 187.7]):
            HR.add_box(f"RA_Spk{i}", 0.0 + ox, -77.0 + oy, zs, 150.0, 150.0, 50.5, m_al, bevel_mm=1.8).parent = root
        HR.add_box("RA_A2", -16.5 + ox, -70.0 + oy, zh + 14.5, 189.0, 196.0, 48.0, m_a2, bevel_mm=1.6).parent = root
        HR.add_box("RA_SW", -16.5 + ox, -24.5 + oy, zh + 88.1, 158.0, 101.0, 25.0, m_sw, bevel_mm=1.2).parent = root

        # Extended rear-exhaust thermal streamlines (cool cyan front -> warm gold mid -> hot orange-crimson plume exiting rear hoods!)
        col = bpy.context.scene.collection
        m_flow = make_thermal_stream_mat("Airflow_RearThermal", y_cold_m=(-165.0 + oy) * MM, y_hot_m=(+88.0 + oy) * MM, strength=5.8)

        def add_rear_ribbon(nm, pts_local, rad_mm=1.95):
            cd = bpy.data.curves.new(nm, type="CURVE")
            cd.dimensions = "3D"; cd.resolution_u = 40
            cd.bevel_depth = rad_mm * MM; cd.bevel_resolution = 8
            sp = cd.splines.new("NURBS"); sp.points.add(len(pts_local) - 1)
            for idx, (x, y, z) in enumerate(pts_local):
                sp.points[idx].co = ((x + ox) * MM, (y + oy) * MM, z * MM, 1.0)
                t = idx / max(1, len(pts_local) - 1)
                sp.points[idx].radius = 0.85 + 0.55 * (t ** 1.4)
            sp.order_u = min(4, len(pts_local)); sp.use_endpoint_u = True
            ob = bpy.data.objects.new(nm, cd); ob.data.materials.append(m_flow)
            col.objects.link(ob); ob.parent = root

        for bi, zs in enumerate([6.2, 66.7, 127.2, 187.7]):
            for si, (x_lane, dz_bay) in enumerate([(-42.0, 52.8), (+6.0, 53.5), (+56.0, 52.4)]):
                pts = [
                    (-135.0, -144.0 + si * 6.0, zs + 26.0),
                    (-88.0,  -178.0,            zs + 42.0),
                    (x_lane, -155.0,            zs + dz_bay),
                    (x_lane,  -62.0,            zs + dz_bay),
                    (x_lane,  +24.0,            zs + dz_bay - 1.5),
                    (x_lane + 6.0, +72.0,       zs + dz_bay + 2.0),
                    (x_lane + 14.0, +118.0,     zs + dz_bay + 11.0),
                ]
                add_rear_ribbon(f"RF_GB{bi}_{si}", pts, rad_mm=1.85)
        for si, x_lane in enumerate([-52.0, +2.0, +52.0]):
            add_rear_ribbon(f"RF_A2_{si}", [
                (-135.0, -142.0, zh + 56.0),
                (-82.0,  -176.0, zh + 64.0),
                (x_lane, -140.0, zh + 67.5),
                (x_lane,  -48.0, zh + 68.0),
                (x_lane,  +28.0, zh + 67.0),
                (x_lane + 8.0, +76.0, zh + 70.0),
                (x_lane + 16.0, +118.0, zh + 78.0),
            ], rad_mm=1.90)
            add_rear_ribbon(f"RF_SW_{si}", [
                (-135.0, -138.0, zh + 102.0),
                (x_lane, -140.0, zh + 118.0),
                (x_lane,  -40.0, zh + 122.0),
                (x_lane,  +28.0, zh + 123.0),
                (x_lane + 10.0, +112.0, zh + 132.0),
            ], rad_mm=1.70)

        G20.shoot(sc, cam_o, cam_d, "27_internal_airflow_rear_exhaust_slr.png", (-0.18, -1.24, 0.36), (+0.08, +0.02, 0.21), lens_mm=44.0)

    elif plate == "airflow_topdown_section":
        # INTERNAL AIRFLOW SHOT #3: Elevated Top-Down Horizontal Architectural Section Cut!
        # Slices Quad cleanly at Z = 59.5 mm (just below Bay 1 divider -> Bay 0 100% open from above!)
        # Exposes Phanteks T30, 40 PPI filter, Signal Orange Retainer, 90° Curved Turning Vane,
        # 45° Chevron Vortex-Mixers, Champagne-Gold GB10 & Rear 40 mm Exhaust Splitter Hood!
        root = bpy.data.objects.new("TopSection_Root", None)
        bpy.context.scene.collection.objects.link(root)
        root.location = (+80.0 * MM, +10.0 * MM, 3.2 * MM)
        root.rotation_euler = (0.0, 0.0, math.radians(18.0))
        z_cut = 59.5

        qb = HR.add_mesh("TS_Q4B", q4_b, m_body,   (ox, oy, 0.0)); qb.parent = root
        slice_mesh_cutaway(qb, z_cut_local_mm=z_cut, keep_z_lt=True)
        qr = HR.add_mesh("TS_Q4R", q4_r, m_orange, (ox, oy, 0.0)); qr.parent = root
        slice_mesh_cutaway(qr, z_cut_local_mm=z_cut, keep_z_lt=True)
        qf = HR.add_mesh("TS_Q4F", q4_f, m_fascia, (ox, oy, 0.0)); qf.parent = root
        slice_mesh_cutaway(qf, z_cut_local_mm=z_cut, keep_z_lt=True)
        qg = HR.add_mesh("TS_Q4G", q4_g, m_fascia, (ox, oy, 0.0)); qg.parent = root
        slice_mesh_cutaway(qg, z_cut_local_mm=z_cut, keep_z_lt=True)

        # Sliced 40 PPI foam pad + lower half of Phanteks T30-120 + intact Bay 0 Champagne-Gold GB10!
        HR.add_box("TS_Foam", -156.0 + ox, -124.0 + oy, 6.0, 7.0, 122.0, z_cut - 6.0, m_foam).parent = root
        HR.add_real_t30_fan("TS_T30", -135.0 + ox, -124.0 + oy, 63.0, m_fan, m_fan, root, include_square_frame=True)
        # Slice every T30 mesh child cleanly at Z = z_cut in root space (transforming plane into each child's local space!)
        for ch in list(root.children):
            if ch.name.startswith("TS_T30") and ch.type == "MESH":
                inv = ch.matrix_local.inverted()
                p_co = inv @ Vector((0.0, 0.0, z_cut * MM))
                p_no = (inv.to_3x3() @ Vector((0.0, 0.0, 1.0))).normalized()
                bpy.context.view_layer.objects.active = ch
                bpy.ops.object.mode_set(mode="EDIT")
                bm = bmesh.from_edit_mesh(ch.data)
                geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
                bmesh.ops.bisect_plane(bm, geom=geom, plane_co=p_co, plane_no=p_no, clear_outer=True, clear_inner=False)
                bmesh.update_edit_mesh(ch.data)
                bpy.ops.object.mode_set(mode="OBJECT")
        HR.add_box("TS_Spk0", 0.0 + ox, -77.0 + oy, 6.2, 150.0, 150.0, 50.5, m_al, bevel_mm=1.8).parent = root

        # 6 crisp glowing horizontal-plane airflow ribbons showing side-entry -> 90° curved turning vane ->
        # co-flow acceleration across GB10 top fin plane -> warm amber-orange exit out the rear exhaust!
        col = bpy.context.scene.collection
        m_flow = make_thermal_stream_mat("Airflow_TopSection", y_cold_m=(-172.0 + oy) * MM, y_hot_m=(+82.0 + oy) * MM, strength=6.0)
        lanes = [
            (-56.0, -158.0, 58.2),
            (-34.0, -148.0, 58.6),
            (-12.0, -138.0, 58.8),
            (+12.0, -126.0, 58.8),
            (+36.0, -114.0, 58.6),
            (+58.0, -102.0, 58.2),
        ]
        for li, (x_lane, y_in, z_h) in enumerate(lanes):
            pts = [
                (-192.0, y_in,           z_h - 4.0),
                (-148.0, y_in - 6.0,     z_h - 1.5),
                (-104.0, -172.0 - li*2.0, z_h),
                (x_lane - 18.0, -178.0 + li*1.5, z_h),
                (x_lane, -148.0,         z_h),
                (x_lane, -72.0,          z_h),
                (x_lane, +12.0,          z_h),
                (x_lane + 2.0, +68.0,    z_h + 1.5),
                (x_lane + 5.0, +104.0,   z_h + 3.0),
            ]
            cd = bpy.data.curves.new(f"TS_Flow_{li}", type="CURVE")
            cd.dimensions = "3D"; cd.resolution_u = 42
            cd.bevel_depth = 2.1 * MM; cd.bevel_resolution = 8
            sp = cd.splines.new("NURBS"); sp.points.add(len(pts) - 1)
            for idx, (x, y, z) in enumerate(pts):
                sp.points[idx].co = ((x + ox) * MM, (y + oy) * MM, z * MM, 1.0)
                t = idx / max(1, len(pts) - 1)
                sp.points[idx].radius = 0.85 + 0.40 * math.sin(t * math.pi)
            sp.order_u = 4; sp.use_endpoint_u = True
            ob = bpy.data.objects.new(f"TS_Flow_{li}", cd); ob.data.materials.append(m_flow)
            col.objects.link(ob); ob.parent = root

        # Position Coke can neatly to the left-front for crisp scale!
        if "SodaCan_HeroCan" in bpy.data.objects:
            bpy.data.objects["SodaCan_HeroCan"].location = (-0.24, -0.14, 0.0)
        if "CoffeeMug_HeroMug" in bpy.data.objects:
            bpy.data.objects["CoffeeMug_HeroMug"].location = (-0.36, -0.20, 0.0)

        G20.shoot(sc, cam_o, cam_d, "28_internal_airflow_topdown_section_slr.png", (-0.06, -0.62, 0.62), (+0.07, +0.01, 0.045), lens_mm=44.0)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--plate", required=True, choices=["cutaway", "fan_plenum", "printlines", "family_4", "stack_configs", "filter_slide", "interlock_foot", "airflow_rear_exhaust", "airflow_topdown_section"])
    ap.add_argument("--samples", type=int, default=256)
    ap.add_argument("--res", default="3200x1800")
    args = ap.parse_args(argv)
    rw, rh = [int(x) for x in args.res.split("x")]
    render_plate(args.plate, args.samples, res=(rw, rh))


if __name__ == "__main__":
    main()
