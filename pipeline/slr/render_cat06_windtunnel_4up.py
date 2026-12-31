#!/usr/bin/env python3
"""
CAT_06 WIND-TUNNEL 4-UP THERMAL SIGNATURE HERO RENDERER
(`/home/jeremiah/code/msa2frame/dgxtower_repo/pipeline/slr/render_cat06_windtunnel_4up.py`)

Matches `24_family_4_modules_lineup_slr.png` (`CAT_04`) PIXEL-FOR-PIXEL in horizontal unit alignment
and camera framing:
  01 SOLO (-540 mm) | 02 DUO (-180 mm) | 03 2x DUO (+180 mm) | 04 HEAD-UNIT (+540 mm)
  Camera: (0.0, -2.20, 0.36) -> (0.0, +0.04, 0.145), lens = 42.0 mm, 3840x2160

Renders a dark wind-tunnel test bench with translucent Fresnel-glass shells, calibrated at-load
FLIR hardware thermal signatures, and lush billowing 3D volumetric cold-blue intake -> emerald bay
-> warm amber/orange exhaust plumes across all 4 units simultaneously!
"""
import argparse
import math
import os
import sys
import time
import bpy
from mathutils import Vector

ROOT = "/home/jeremiah/code/msa2frame"
REPO = os.path.join(ROOT, "dgxtower_repo")
SLR_DIR = os.path.join(REPO, "pipeline", "slr")
FILM_DIR = os.path.join(ROOT, "video_pipeline", "dgx_stack_v24_film")
OUT_PNG = os.path.join(REPO, "desktop_stack", "media", "renders", "29_windtunnel_4_modules_thermal_slr.png")
MM = 0.001

for d in (SLR_DIR, FILM_DIR):
    if d not in sys.path:
        sys.path.insert(0, d)

import render_hyperreal_4k as HR
import render_cooling_and_printlines_slr as RC
import render_v24_gassy_clips as GAS
import studio_palette as SP
import render_tower_slr as TWR
import hardware_ports_and_cables as HPC


def make_windtunnel_bench_mat():
    """Dark anodized wind-tunnel test bench with crisp 50 mm subtle measurement grid."""
    m = bpy.data.materials.new("WindTunnelBench"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs  = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Metallic"].default_value = 0.10
    bs.inputs["Roughness"].default_value = 0.44
    bs.inputs["Specular IOR Level"].default_value = 0.24

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (20.0, 20.0, 20.0)  # 50 mm grid cells!
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = 1.0
    br.inputs["Row Height"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.018
    br.inputs["Mortar Smooth"].default_value = 0.15
    br.inputs["Color1"].default_value = (0.008, 0.012, 0.020, 1.0)
    br.inputs["Color2"].default_value = (0.008, 0.012, 0.020, 1.0)
    br.inputs["Mortar"].default_value = (0.045, 0.115, 0.165, 1.0)
    nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], bs.inputs["Base Color"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_flir_core_mat(name: str, peak_temp_c: float):
    """
    Calibrated FLIR thermal-signature shader for internal compute hardware at full load:
      - Front (-Y intake side): cool deep blue/teal (40-44°C)
      - Core/Rear (+Y exhaust side): calibrated to real Rust 3D CHT peak die temperature
        (Solo 68.4°C warmer coral-orange; Duo/2xDuo 62.4°C cooler emerald-gold; Head 63.4°C cool teal-amber!)
    """
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs  = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Metallic"].default_value = 0.55
    bs.inputs["Roughness"].default_value = 0.30

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])

    # Calibrated FLIR core hotspot: cool cyan front-left intake -> glowing emerald/gold/amber silicon core -> hot rear exhaust!
    heat_k = max(0.45, min(1.0, (peak_temp_c - 58.0) / 11.5))
    # Blend Y (front->rear) + 0.35*X (fan-side->far-side) so real thermal gradient is clearly visible from 3/4 camera!
    m_x = nt.nodes.new("ShaderNodeMath"); m_x.operation = "MULTIPLY"; m_x.inputs[1].default_value = 0.35
    nt.links.new(sep.outputs["X"], m_x.inputs[0])
    m_add = nt.nodes.new("ShaderNodeMath"); m_add.operation = "ADD"
    nt.links.new(sep.outputs["Y"], m_add.inputs[0]); nt.links.new(m_x.outputs["Value"], m_add.inputs[1])

    mr = nt.nodes.new("ShaderNodeMapRange"); mr.clamp = True
    mr.inputs["From Min"].default_value = 0.10
    mr.inputs["From Max"].default_value = 1.05
    mr.inputs["To Min"].default_value = 0.18 if peak_temp_c >= 66.0 else 0.06
    mr.inputs["To Max"].default_value = heat_k
    nt.links.new(m_add.outputs["Value"], mr.inputs["Value"])

    ramp = nt.nodes.new("ShaderNodeValToRGB"); cr = ramp.color_ramp
    cr.elements[0].position = 0.00; cr.elements[0].color = (0.04, 0.54, 1.00, 1.0)
    cr.elements[1].position = 1.00; cr.elements[1].color = (1.00, 0.18, 0.02, 1.0)
    e1 = cr.elements.new(0.32);     e1.color = (0.06, 0.90, 0.62, 1.0)
    e2 = cr.elements.new(0.62);     e2.color = (1.00, 0.68, 0.05, 1.0)

    nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bs.inputs["Base Color"])
    nt.links.new(ramp.outputs["Color"], bs.inputs["Emission Color"])
    bs.inputs["Emission Strength"].default_value = 1.75 + 1.10 * heat_k
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_local_coflow_gas_mat(name: str, peak_temp_c: float, density=17.5, emit_str=5.2, shape_mode="ellipsoid"):
    """
    Per-unit local-space 3D Volumetric Wind-Tunnel Gas Shader!
    Uses Generated/Object coords for local thermal gradient along the unit's own intake (-X/-Y) -> exhaust (+Y)
    so ALL 4 rotated units at different X positions get identical crisp cold-blue -> emerald -> warm-amber plumes!
    """
    mat = bpy.data.materials.new(name); mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Anisotropy"].default_value = 0.28

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    tc   = nt.nodes.new("ShaderNodeTexCoord")

    # Seamless world-space 3D turbulence wisps
    tex_map = nt.nodes.new("ShaderNodeMapping")
    tex_map.inputs["Scale"].default_value = (18.0, 14.0, 20.0)
    nt.links.new(geom.outputs["Position"], tex_map.inputs["Vector"])
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.75
    noise.inputs["Detail"].default_value = 5.0
    noise.inputs["Roughness"].default_value = 0.58
    noise.inputs["Distortion"].default_value = 0.35
    nt.links.new(tex_map.outputs["Vector"], noise.inputs["Vector"])

    # Local temperature coordinate along unit axis (Generated Y goes 0->1 inside each gas domain;
    # we set color_min/max per domain: intake = 0..0.30, bay = 0.25..0.72, exhaust = 0.65..1.0!)
    # Here `grad_min`/`grad_max` are overridden by domain material variants!
    sep_g = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep_g.inputs["Vector"])

    mix_t = nt.nodes.new("ShaderNodeMix"); mix_t.data_type = "FLOAT"
    mix_t.inputs["Factor"].default_value = 0.18
    nt.links.new(sep_g.outputs["Y"], mix_t.inputs["A"])
    nt.links.new(noise.outputs["Fac"], mix_t.inputs["B"])

    ramp = nt.nodes.new("ShaderNodeValToRGB"); cr = ramp.color_ramp
    # Slightly warmer amber peak for Solo (68.4C) vs cooler cyan/amber for Duo/Head (62-63C)
    hot_r, hot_g, hot_b = (1.00, 0.20, 0.03) if peak_temp_c >= 66.0 else (1.00, 0.42, 0.05)
    cr.elements[0].position = 0.00; cr.elements[0].color = (0.04, 0.46, 1.00, 1.0)
    cr.elements[1].position = 1.00; cr.elements[1].color = (hot_r, hot_g, hot_b, 1.0)
    e1 = cr.elements.new(0.30); e1.color = (0.02, 0.90, 0.96, 1.0)
    e2 = cr.elements.new(0.58); e2.color = (0.14, 0.94, 0.52, 1.0)
    e3 = cr.elements.new(0.82); e3.color = (1.00, 0.68, 0.06, 1.0)
    nt.links.new(mix_t.outputs["Result"], ramp.inputs["Fac"])

    d_ramp = nt.nodes.new("ShaderNodeValToRGB"); dr = d_ramp.color_ramp
    dr.elements[0].position = 0.36; dr.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    dr.elements[1].position = 0.72; dr.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(noise.outputs["Fac"], d_ramp.inputs["Fac"])

    env_out = GAS._organic_radial_envelope(nt, tc.outputs["Generated"], noise.outputs["Fac"], shape_mode=shape_mode, turb_edge=0.38)
    mul_env = nt.nodes.new("ShaderNodeMath"); mul_env.operation = "MULTIPLY"
    nt.links.new(d_ramp.outputs["Color"], mul_env.inputs[0])
    nt.links.new(env_out, mul_env.inputs[1])

    mul_d = nt.nodes.new("ShaderNodeMath"); mul_d.operation = "MULTIPLY"; mul_d.inputs[1].default_value = density
    nt.links.new(mul_env.outputs["Value"], mul_d.inputs[0])
    mul_e = nt.nodes.new("ShaderNodeMath"); mul_e.operation = "MULTIPLY"; mul_e.inputs[1].default_value = emit_str
    nt.links.new(mul_env.outputs["Value"], mul_e.inputs[0])

    nt.links.new(ramp.outputs["Color"], vol.inputs["Color"])
    nt.links.new(ramp.outputs["Color"], vol.inputs["Emission Color"])
    nt.links.new(mul_d.outputs["Value"], vol.inputs["Density"])
    nt.links.new(mul_e.outputs["Value"], vol.inputs["Emission Strength"])
    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    return mat, ramp


def make_zone_gas_mat(name: str, c0, c1, density=17.5, emit_str=5.2, axis="X"):
    """Pure organic turbulent ellipsoidal gas cloud for dedicated Intake (cold blue-cyan) or Exhaust (warm amber-orange) plume!"""
    mat = bpy.data.materials.new(name); mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Anisotropy"].default_value = 0.28

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    tc   = nt.nodes.new("ShaderNodeTexCoord")

    tex_map = nt.nodes.new("ShaderNodeMapping")
    tex_map.inputs["Scale"].default_value = (16.0, 14.0, 18.0)
    nt.links.new(geom.outputs["Position"], tex_map.inputs["Vector"])
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.70
    noise.inputs["Detail"].default_value = 5.0
    noise.inputs["Roughness"].default_value = 0.58
    noise.inputs["Distortion"].default_value = 0.35
    nt.links.new(tex_map.outputs["Vector"], noise.inputs["Vector"])

    sep_g = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep_g.inputs["Vector"])
    mix_t = nt.nodes.new("ShaderNodeMix"); mix_t.data_type = "FLOAT"
    mix_t.inputs["Factor"].default_value = 0.28
    nt.links.new(sep_g.outputs[axis], mix_t.inputs["A"])
    nt.links.new(noise.outputs["Fac"], mix_t.inputs["B"])

    ramp = nt.nodes.new("ShaderNodeValToRGB"); cr = ramp.color_ramp
    cr.elements[0].position = 0.0; cr.elements[0].color = (*c0, 1.0)
    cr.elements[1].position = 1.0; cr.elements[1].color = (*c1, 1.0)
    nt.links.new(mix_t.outputs["Result"], ramp.inputs["Fac"])

    d_ramp = nt.nodes.new("ShaderNodeValToRGB"); dr = d_ramp.color_ramp
    dr.elements[0].position = 0.36; dr.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    dr.elements[1].position = 0.72; dr.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(noise.outputs["Fac"], d_ramp.inputs["Fac"])

    env_out = GAS._organic_radial_envelope(nt, tc.outputs["Generated"], noise.outputs["Fac"], shape_mode="ellipsoid", turb_edge=0.40)
    mul_env = nt.nodes.new("ShaderNodeMath"); mul_env.operation = "MULTIPLY"
    nt.links.new(d_ramp.outputs["Color"], mul_env.inputs[0])
    nt.links.new(env_out, mul_env.inputs[1])

    mul_d = nt.nodes.new("ShaderNodeMath"); mul_d.operation = "MULTIPLY"; mul_d.inputs[1].default_value = density
    nt.links.new(mul_env.outputs["Value"], mul_d.inputs[0])
    mul_e = nt.nodes.new("ShaderNodeMath"); mul_e.operation = "MULTIPLY"; mul_e.inputs[1].default_value = emit_str
    nt.links.new(mul_env.outputs["Value"], mul_e.inputs[0])

    nt.links.new(ramp.outputs["Color"], vol.inputs["Color"])
    nt.links.new(ramp.outputs["Color"], vol.inputs["Emission Color"])
    nt.links.new(mul_d.outputs["Value"], vol.inputs["Density"])
    nt.links.new(mul_e.outputs["Value"], vol.inputs["Emission Strength"])
    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    return mat


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--samples", type=int, default=64)
    ap.add_argument("--res", default="3840x2160")
    ap.add_argument("--out", default=OUT_PNG)
    args = ap.parse_args(argv)
    w, h = [int(x) for x in args.res.split("x")]

    t0 = time.time()
    sc, cam_o, cam_d, pm = GAS.init_dark_obsidian_studio(samples=args.samples, res=(w, h), exposure=-1.05)
    # Replace floor with crisp dark anodized wind-tunnel bench with 50 mm measurement grid
    fl = bpy.data.objects.get("ObsidianFloor")
    if fl:
        fl.data.materials.clear()
        fl.data.materials.append(make_windtunnel_bench_mat())

    # Broad clean studio top/key/rim lights across the full 1.5 m wide 4-unit lineup
    for obj in list(sc.collection.objects):
        if obj.type == "LIGHT":
            bpy.data.objects.remove(obj, do_unlink=True)

    def add_l(nm, loc, tgt, energy, sx, sy, col=(0.95, 0.98, 1.0)):
        ld = bpy.data.lights.new(nm, type="AREA")
        ld.energy = energy; ld.shape = "RECTANGLE"; ld.size = sx; ld.size_y = sy; ld.color = col
        lo = bpy.data.objects.new(nm, ld); sc.collection.objects.link(lo)
        lo.location = Vector(loc)
        lo.rotation_euler = (Vector(tgt) - lo.location).to_track_quat("-Z", "Y").to_euler()

    add_l("WT_KeyL", (-1.50, -1.80, 1.20), (0.0, 0.0, 0.14), 72.0, 2.2, 1.0, (0.92, 0.97, 1.00))
    add_l("WT_FillR", (+1.50, -1.60, 1.00), (0.0, 0.0, 0.14), 48.0, 2.2, 1.0, (1.00, 0.96, 0.92))
    add_l("WT_RimB",  ( 0.00, +1.85, 1.05), (0.0, 0.0, 0.14), 68.0, 2.8, 0.8, (0.86, 0.95, 1.00))
    add_l("WT_Top",   ( 0.00, -0.10, 2.10), (0.0, 0.0, 0.14), 22.0, 2.8, 1.4, (0.95, 0.98, 1.00))

    sp_mats = SP.make_user_palette()
    m_glass  = GAS.make_fresnel_glass_mat("WT_GlassShell", tint_rgb=(0.34, 0.44, 0.56), alpha_base=0.15)
    m_fascia = sp_mats["bezel_blk_petgcf"]
    m_orange = sp_mats["guard_org_petg"]
    m_tray   = sp_mats["guard_org_petg"]
    m_fan    = sp_mats.get("fan_frame", sp_mats["bezel_blk_petgcf"])
    m_foam   = sp_mats["foam_40ppi"]
    m_bolt   = sp_mats.get("bolt_blk", sp_mats.get("m4_bolt", sp_mats["bezel_blk_petgcf"]))
    m_hex    = sp_mats.get("bolt_hex", m_bolt)

    cache = {k: RC.load_module_stls(k) for k in ("solo", "duo", "head")}
    mats_pack = (m_glass, m_fascia, m_orange, m_tray, m_fan, m_foam, m_bolt, m_hex)

    # Dedicated volumetric gas materials: bold icy cold intake mist + billowing warm rear exhaust plumes clearly visible above & behind all 4 units!
    m_cold_in = make_zone_gas_mat("WT_ColdIntake", (0.03, 0.44, 1.00), (0.02, 0.92, 0.98), density=22.0, emit_str=6.4, axis="X")
    m_mid_bay = make_zone_gas_mat("WT_MidBay",     (0.04, 0.88, 0.90), (0.20, 0.96, 0.46), density=14.0, emit_str=4.2, axis="Y")
    m_exh_hot = make_zone_gas_mat("WT_ExhHot",     (1.00, 0.58, 0.04), (1.00, 0.16, 0.02), density=24.0, emit_str=7.8, axis="Y")
    m_exh_cool= make_zone_gas_mat("WT_ExhCool",    (1.00, 0.68, 0.06), (1.00, 0.30, 0.04), density=22.0, emit_str=6.8, axis="Y")

    # EXACT SAME 4-UNIT ALIGNMENT AS `CAT_04_modular_family_matrix.jpg`!
    lineup = [
        ("Solo80", ["solo"],       -540.0, 68.4, m_exh_hot),
        ("Duo",    ["duo"],        -180.0, 62.4, m_exh_cool),
        ("Duo2",   ["duo", "duo"], +180.0, 62.4, m_exh_cool),
        ("Head",   ["head"],       +540.0, 63.4, m_exh_cool),
    ]
    ox, oy = +32.0, +76.0
    for tag, mks, px, t_peak, m_exh in lineup:
        root = RC.place_module_stack(tag, mks, cache, mats_pack, px, +20.0, rot_z_deg=28.0)
        m_flir = make_flir_core_mat(f"FLIR_{tag}", t_peak)
        z_cur = 0.0
        for mi, mk in enumerate(mks):
            if mk == "solo":
                zh, bzs, fan_y, in_h = 84.0, [14.0], -132.0, 74.0
                for bi, zb in enumerate(bzs):
                    TWR.mk_box(f"{tag}_HW_{mi}_{bi}", -75.0 + ox, -148.0 + oy, z_cur + zb, 150.0, 150.0, 50.5, m_flir, root, bevel_mm=1.2)
            elif mk == "duo":
                zh, bzs, fan_y, in_h = 128.0, [7.0, 68.6], -121.0, 114.0
                for bi, zb in enumerate(bzs):
                    TWR.mk_box(f"{tag}_HW_{mi}_{bi}", -75.0 + ox, -148.0 + oy, z_cur + zb, 150.0, 150.0, 50.5, m_flir, root, bevel_mm=1.2)
            else:
                zh, fan_y, in_h = 144.0, -121.0, 126.0
                TWR.mk_box(f"{tag}_MSA2_{mi}", -92.0 + ox, -162.0 + oy, z_cur + 14.5, 190.0, 195.0, 48.0, m_flir, root, bevel_mm=1.2)
                TWR.mk_box(f"{tag}_SW_{mi}",   -79.0 + ox, -110.0 + oy, z_cur + 90.0, 158.0, 101.0, 25.0, m_flir, root, bevel_mm=1.0)

            zc = z_cur + 0.5 * zh
            # Cold blue/cyan wind-tunnel intake mist streaming cleanly into the left-side louvered bezel (-X)
            GAS.add_gas_domain(f"{tag}_In_{mi}",  (-206.0 + ox, fan_y + oy, zc), (142.0, 148.0, in_h + 22.0), m_cold_in, root)
            # Swirling cyan-emerald interior cooling mist bathing the bays
            GAS.add_gas_domain(f"{tag}_Bay_{mi}", ( -12.0 + ox, -76.0 + oy, zc), (195.0, 172.0, zh - 10.0),   m_mid_bay, root)
            # Lush billowing warm amber/orange rear exhaust plume streaming out & gently rising behind each unit so it's unmistakable!
            GAS.add_gas_domain(f"{tag}_Out_{mi}", ( +14.0 + ox, +106.0 + oy, zc + 34.0), (220.0, 220.0, zh + 64.0), m_exh, root)
            z_cur += zh + 0.6

    # EXACT SAME CAMERA FRAMING AS `24_family_4_modules_lineup_slr.png`!
    GAS.aim_cam(cam_o, cam_d, (0.0, -2.20, 0.36), (0.0, +0.04, 0.145), lens_mm=42.0)
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    sc.render.filepath = args.out
    bpy.ops.render.render(write_still=True)
    print(f"[CAT06 WIND-TUNNEL 4-UP OK] {args.out} ({w}x{h} @ {args.samples} spp) in {time.time()-t0:.1f}s!", flush=True)


if __name__ == "__main__":
    main()
