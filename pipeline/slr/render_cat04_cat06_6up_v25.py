#!/usr/bin/env python3
"""
v2.5 6-UNIT PIXEL-LOCKED CATALOG HERO RENDERER (Page 04 Studio/Desk + Page 06 Wind-Tunnel)
(`/home/jeremiah/code/msa2frame/dgxtower_repo/pipeline/slr/render_cat04_cat06_6up_v25.py`)

Renders BOTH 4K (3840x2160) 6-unit lineups with IDENTICAL camera & horizontal X coordinates
so `CAT_04` (Product Lineup) and `CAT_06` (Wind-Tunnel Thermal Signature) align PIXEL-FOR-PIXEL:
  01 SOLO                 (-765 mm)  - 1x GB10 (84 mm H, 80mm P8)
  02 DUO SLIM [SIDEMOUNT] (-490 mm)  - 2x GB10 5.96 L Vertical Fan-Up (+X Bottom Feet!)
  03 DUO SLIM [TOP-STAND] (-205 mm)  - 2x GB10 5.96 L Minimal-Volume Horizontal (-Z Feet!)
  04 DUO CLASSIC [TOWER]  (+105 mm)  - 2x GB10 6.67 L Stackable Tower Primary (128 mm H)
  05 QUAD [560W MONOLITH] (+415 mm)  - 4x GB10 Monolith (246.6 mm H, 2x T30)
  06 MS-A2 + SWITCH BASE  (+735 mm)  - MS-A2 + Switch Coordination Host (144 mm H, 120mm T30)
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
OUT_DIR = os.path.join(REPO, "dgx_stack", "media", "renders")
MM = 0.001

for d in (FILM_DIR, SLR_DIR):
    if d not in sys.path:
        sys.path.insert(0, d)

import render_hyperreal_4k as HR
import render_cat06_windtunnel_4up as WT
import render_v25_suite as V25
import studio_palette as SP

os.makedirs(OUT_DIR, exist_ok=True)

UNIT_SPECS = [
    # (tag, kind, x_center_mm, rot_z_deg, is_fanup, flir_temp_c)
    ("01_Solo",        "solo",               -765.0, 20.0, False, 68.4),
    ("02_DuoSlimSM",   "duo_slim_sidemount", -490.0,  0.0, True,  64.5),  # Vertical Fan-Up on +X feet!
    ("03_DuoSlimHz",   "duo_slim_horiz",     -205.0, 20.0, False, 64.3),  # Minimal Horizontal (-Z feet!)
    ("04_DuoClassic",  "duo",                +105.0, 20.0, False, 62.4),  # Stackable Duo Classic!
    ("05_Quad",        "quad",               +415.0, 20.0, False, 66.6),  # 4-Bay Quad Monolith!
    ("06_MSA2Base",    "msa2_switch_head",   +735.0, 20.0, False, 63.4),  # MS-A2 + Switch Base/Head!
]

CAM_LOC = (0.00, -2.92, 0.44)
CAM_TGT = (0.00,  0.02, 0.135)
CAM_LENS = 44.0


def build_head_assembly(tag: str, mats: dict, translucent: bool = False, flir_temp: float = None):
    root = bpy.data.objects.new(f"Asm_{tag}", None)
    bpy.context.scene.collection.objects.link(root)

    m_body = V25.make_fresnel_glass_mat(f"{tag}_Glass", (0.64, 0.78, 0.94), 0.13, 0.56) if translucent else mats["body_gray_asa"]
    m_bez  = V25.make_fresnel_glass_mat(f"{tag}_BezG",  (0.35, 0.42, 0.52), 0.16, 0.58) if translucent else mats["bezel_blk_petgcf"]
    m_grd  = V25.make_fresnel_glass_mat(f"{tag}_GrdG",  (1.00, 0.36, 0.04), 0.24, 0.75) if translucent else mats["guard_org_petg"]
    m_gate = V25.make_fresnel_glass_mat(f"{tag}_GateG", (0.35, 0.42, 0.52), 0.15, 0.52) if translucent else mats["gate_blk_petgcf"]
    m_tray = V25.make_fresnel_glass_mat(f"{tag}_TrG",   (1.00, 0.36, 0.04), 0.22, 0.68) if translucent else mats["tray_org_petg"]
    m_al   = V25.make_calibrated_flir_mat(f"{tag}_FLIR", flir_temp, emit_str=0.62) if flir_temp is not None else HR.make_metal_mat(f"{tag}_A2", (36, 39, 46), rough=0.28, metal=0.80)
    m_fan  = HR.make_simple_mat(f"{tag}_Fan", (22, 24, 28), rough=0.38, metal=0.14)
    m_foam = HR.make_simple_mat(f"{tag}_Foam", (15, 17, 20), rough=0.95)
    m_bolt = HR.make_metal_mat(f"{tag}_Bolt", (26, 28, 32), rough=0.24, metal=0.92)
    m_hex  = HR.make_simple_mat(f"{tag}_Hex", (8, 9, 11), rough=0.65)

    vb, fb = V25.load_stl_transformed("msa2_switch_head/DGX_Stack_MSA2Switch_Monolith_Body.stl", lambda v: V25._restore_body_mm(v, -148.0, -186.0, -3.2))
    vz, fz = V25.load_stl_transformed("msa2_switch_head/DGX_Stack_MSA2Switch_Side40PPI_Bezel.stl", lambda v: V25._restore_bezel_mm(v, -158.0, -186.0, -10.0, 144.0))
    vr, fr = V25.load_stl_transformed("msa2_switch_head/DGX_Stack_MSA2Switch_Orange_FilterGuard.stl", lambda v: V25._restore_bezel_mm(v, -151.4, -186.0, -10.0, 144.0))
    vg, fg = V25.load_stl_transformed("msa2_switch_head/DGX_Stack_MSA2Switch_Rear_Gate.stl", lambda v: V25._restore_gate_mm(v, +83.2, +45.0, 6.6))
    V25.add_np_mesh(f"{tag}_Body", vb, fb, m_body, root)
    V25.add_np_mesh(f"{tag}_Bez",  vz, fz, m_bez,  root)
    V25.add_np_mesh(f"{tag}_Grd",  vr, fr, m_grd,  root)
    V25.add_np_mesh(f"{tag}_Gate", vg, fg, m_gate, root)

    V25.add_box_mm(f"{tag}_MSA2", -111.0, +78.0, -166.5, +29.5, 14.5, 62.5, m_al, root)
    V25.add_box_mm(f"{tag}_Sw",    -95.5, +62.5,  -76.0, +25.0, 88.0, 113.0, m_al, root)
    V25.add_box_mm(f"{tag}_Tray", -110.0, +77.0, -164.0, +26.0, 85.2, 87.4, m_tray, root)

    HR.add_real_t30_fan(f"{tag}_Fan0", -135.0, -121.0, 72.0, m_fan, m_fan, root)
    if not translucent:
        V25.add_box_mm(f"{tag}_Foam", -155.4, -151.6, -175.0, -67.0, 12.0, 134.0, m_foam, root)

    boss = [(-121.0 + dy, 72.0 + dz) for dy in (-52.5, 52.5) for dz in (-52.5, 52.5)] + [(-18.5, 14.0), (-18.5, 130.0)]
    V25.add_m4_bolts(tag, -158.6, boss, m_bolt, m_hex, root)
    return root, {"bays": [14.5, 85.5], "z_top": 144.0}


def place_all_6_units(mats: dict, translucent: bool = False, with_gas: bool = False):
    m_in = WT.make_zone_gas_mat("WT6In", (0.02, 0.46, 1.00), (0.02, 0.92, 0.98), density=19.0, emit_str=6.4, axis="X") if with_gas else None

    for tag, kind, xc, rot_z, is_fanup, t_pk in UNIT_SPECS:
        flir = t_pk if translucent else None
        if kind == "msa2_switch_head":
            r, cfg = build_head_assembly(tag, mats, translucent=translucent, flir_temp=flir)
        else:
            r, cfg = V25.build_module_assembly(tag, kind, mats, translucent=translucent, flir_temp=flir, include_nafc1=False)

        if is_fanup:
            V25.orient_fanup(r, x_bottom_mm=87.3, x_desk_mm=xc - 62.7, y_desk_mm=+80.8, rot_z_deg=0.0)
        else:
            cx_off = 35.1 if "duo_slim" in kind else 37.4
            r.location = ((xc + cx_off) * MM, +78.0 * MM, 3.2 * MM)
            r.rotation_euler = (0.0, 0.0, math.radians(rot_z))

        if with_gas:
            m_by, _ = WT.make_local_coflow_gas_mat(f"{tag}_ByG", t_pk, density=14.0, emit_str=4.8, shape_mode="ellipsoid")
            m_ex = WT.make_zone_gas_mat(f"{tag}_ExG", (1.00, 0.62, 0.05), (1.00, 0.22, 0.02), density=20.0, emit_str=6.8, axis="Y")
            z0 = cfg["bays"][0]
            z1 = cfg["z_top"] - 4.0
            if is_fanup:
                V25.add_volumetric_cloud(f"{tag}_In", -232, -142, -172, -62, 8, 118, m_in, r)
                V25.add_volumetric_cloud(f"{tag}_By", -138, +74, -175, +16, 8, 118, m_by, r)
                V25.add_volumetric_cloud(f"{tag}_Ex", -74,  +74, +14, +125, 8, 118, m_ex, r)
            else:
                x_in0 = -232 if "duo_slim" in kind else -238
                x_in1 = -142 if "duo_slim" in kind else -148
                V25.add_volumetric_cloud(f"{tag}_In", x_in0, x_in1, -175, -62, z0, z1, m_in, r)
                V25.add_volumetric_cloud(f"{tag}_By", -140, +74,  -176, +18, z0, z1, m_by, r)
                V25.add_volumetric_cloud(f"{tag}_Ex", -74,  +74,  +22, +135, z0, z1, m_ex, r)


def place_tower_windtunnel(mats: dict, x_center_mm: float = +885.0):
    """Places translucent Black-Frame 12U DGX Tower with glowing 2U FLIR cores & isolated volumetric plumes."""
    import render_tower_slr as TWR
    import hardware_ports_and_cables as HPC
    t_stls = TWR.load_all_tower_stls()
    t_mats = TWR.make_tower_mats(layer_strength=0.08)
    # Swap Tower shroud bodies & lockplates to crisp Fresnel glass so internal FLIR bays + orange rear hooks shine!
    t_mats["body"]    = V25.make_fresnel_glass_mat("TwrWT_BodyG", (0.58, 0.72, 0.90), 0.14, 0.56)
    t_mats["plate"]   = V25.make_fresnel_glass_mat("TwrWT_PltG",  (0.35, 0.42, 0.52), 0.18, 0.58)
    t_mats["lockbar"] = V25.make_fresnel_glass_mat("TwrWT_LckG",  (0.35, 0.42, 0.52), 0.16, 0.54)
    t_mats["spark_gold"] = V25.make_calibrated_flir_mat("TwrWT_GB10_FLIR", 60.3, emit_str=0.68)
    t_mats["msa2_gun"]   = V25.make_calibrated_flir_mat("TwrWT_MSA2_FLIR", 61.8, emit_str=0.65)
    t_pm = HPC.make_port_and_cable_mats()

    r_twr, _ = TWR.build_complete_12u_tower(
        t_stls, t_mats, t_pm,
        x_desk_mm=x_center_mm, y_desk_mm=+40.0, rot_z_deg=+22.0,
        include_acrylic_left=False, include_acrylic_right=False,
        include_rear_brackets=True, include_cables=False,
    )
    # Add crisp blue front intake & warm amber rear exhaust volumetric plumes across all 5 active 2U bays!
    m_in = WT.make_zone_gas_mat("TwrWT_In", (0.02, 0.46, 1.00), (0.02, 0.92, 0.98), density=17.0, emit_str=6.2, axis="Y")
    m_ex = WT.make_zone_gas_mat("TwrWT_Ex", (1.00, 0.62, 0.05), (1.00, 0.22, 0.02), density=18.0, emit_str=6.6, axis="Y")
    m_by, _ = WT.make_local_coflow_gas_mat("TwrWT_By", 60.8, density=12.0, emit_str=4.4, shape_mode="ellipsoid")
    # Tower local coords inside r_twr: X in [-127..+127], Y in [-125..+125], Z in [20..560]
    V25.add_volumetric_cloud("TwrWT_InCloud", -105, +105, -225, -115, 28, 505, m_in, r_twr)
    V25.add_volumetric_cloud("TwrWT_ByCloud",  -95,  +95, -110, +105, 28, 505, m_by, r_twr)
    V25.add_volumetric_cloud("TwrWT_ExCloud",  -95,  +95, +110, +235, 28, 505, m_ex, r_twr)
    return r_twr


def place_all_7_windtunnel_units(mats: dict):
    """Places ALL 6 Desktop Monoliths + 12U DGX Tower side-by-side in ONE 7-unit Wind-Tunnel Lineup!"""
    specs_7 = [
        ("01_Solo",       "solo",               -940.0, 22.0, False, 68.3),
        ("02_DuoSlimSM",  "duo_slim_sidemount", -660.0,  0.0, True,  63.5),
        ("03_DuoSlimHz",  "duo_slim_horiz",     -380.0, 22.0, False, 64.8),
        ("04_DuoClassic", "duo",                 -80.0, 22.0, False, 62.4),
        ("05_Quad",       "quad",               +225.0, 22.0, False, 66.6),
        ("06_MSA2Base",   "msa2_switch_head",   +535.0, 22.0, False, 63.4),
    ]
    m_in = WT.make_zone_gas_mat("WT7In", (0.02, 0.46, 1.00), (0.02, 0.92, 0.98), density=19.0, emit_str=6.4, axis="X")
    for tag, kind, xc, rot_z, is_fanup, t_pk in specs_7:
        if kind == "msa2_switch_head":
            r, cfg = build_head_assembly(tag, mats, translucent=True, flir_temp=t_pk)
        else:
            r, cfg = V25.build_module_assembly(tag, kind, mats, translucent=True, flir_temp=t_pk, include_nafc1=False)
        if is_fanup:
            V25.orient_fanup(r, x_bottom_mm=87.3, x_desk_mm=xc - 62.7, y_desk_mm=+80.8, rot_z_deg=0.0)
        else:
            cx_off = 35.1 if "duo_slim" in kind else 37.4
            r.location = ((xc + cx_off) * MM, +78.0 * MM, 3.2 * MM)
            r.rotation_euler = (0.0, 0.0, math.radians(rot_z))
        m_by, _ = WT.make_local_coflow_gas_mat(f"{tag}_ByG", t_pk, density=14.0, emit_str=4.8, shape_mode="ellipsoid")
        m_ex = WT.make_zone_gas_mat(f"{tag}_ExG", (1.00, 0.62, 0.05), (1.00, 0.22, 0.02), density=20.0, emit_str=6.8, axis="Y")
        z0, z1 = cfg["bays"][0], cfg["z_top"] - 4.0
        if is_fanup:
            V25.add_volumetric_cloud(f"{tag}_In", -232, -142, -172, -62, 8, 118, m_in, r)
            V25.add_volumetric_cloud(f"{tag}_By", -138, +74, -175, +16, 8, 118, m_by, r)
            V25.add_volumetric_cloud(f"{tag}_Ex", -74,  +74, +14, +125, 8, 118, m_ex, r)
        else:
            x_in0 = -232 if "duo_slim" in kind else -238
            x_in1 = -142 if "duo_slim" in kind else -148
            V25.add_volumetric_cloud(f"{tag}_In", x_in0, x_in1, -175, -62, z0, z1, m_in, r)
            V25.add_volumetric_cloud(f"{tag}_By", -140, +74,  -176, +18, z0, z1, m_by, r)
            V25.add_volumetric_cloud(f"{tag}_Ex", -74,  +74,  +22, +135, z0, z1, m_ex, r)

    place_tower_windtunnel(mats, x_center_mm=+895.0)


def render_mode(mode: str, samples: int, res: tuple):
    cam_loc, cam_tgt, cam_lens = CAM_LOC, CAM_TGT, CAM_LENS
    if mode == "lineup":
        sc = SP.init_apple_white_studio(samples=samples, res=res)[0]
        flr = bpy.data.objects.get("AppleStudioFloor")
        if flr is not None:
            bpy.data.objects.remove(flr, do_unlink=True)
        mats = SP.make_user_palette()
        m_walnut = V25.make_oiled_walnut_mat()
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.35, -0.025))
        desk = bpy.context.active_object; desk.name = "WalnutDesk6Up"
        desk.scale = (5.4, 2.8, 0.05); bpy.ops.object.transform_apply(scale=True)
        desk.data.materials.append(m_walnut)
        place_all_6_units(mats, translucent=False, with_gas=False)
        out_p = os.path.join(OUT_DIR, "30_family_6_modules_lineup_slr.jpg")
    else:
        sc = V25.make_dark_studio(samples=samples, res=res, exposure=-0.42, light_scale=0.48)
        # 7-unit lineup incl. 12U Tower (~900 objects): use CUDA GPU for crash-free BVH on GB10!
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "CUDA"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = (d.type == "CUDA")
        sc.cycles.volume_bounces = 0
        sc.cycles.volume_step_rate = 1.4
        sc.cycles.volume_max_steps = 48
        mats = SP.make_user_palette()
        place_all_7_windtunnel_units(mats)
        cam_loc = (+0.02, -3.76, 0.56)
        cam_tgt = (+0.04,  0.04, 0.258)
        cam_lens = 41.0
        out_p = os.path.join(OUT_DIR, "31_windtunnel_6_modules_thermal_slr.jpg")

    cam_d = bpy.data.cameras.new("Cam6Up")
    cam_d.lens = cam_lens; cam_d.clip_end = 100.0; cam_d.dof.use_dof = False
    cam_o = bpy.data.objects.new("Cam6Up", cam_d)
    sc.collection.objects.link(cam_o)
    sc.camera = cam_o
    cam_o.location = Vector(cam_loc)
    cam_o.rotation_euler = (Vector(cam_tgt) - Vector(cam_loc)).to_track_quat("-Z", "Y").to_euler()

    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 94
    sc.render.filepath = out_p
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"[6-UP {mode.upper()} DONE] {out_p} in {time.time() - t0:.1f}s")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["lineup", "windtunnel"], required=True)
    ap.add_argument("--samples", type=int, default=144)
    ap.add_argument("--w", type=int, default=3840)
    ap.add_argument("--h", type=int, default=2160)
    args = ap.parse_args(argv)
    render_mode(args.mode, args.samples, (args.w, args.h))


if __name__ == "__main__":
    main()
