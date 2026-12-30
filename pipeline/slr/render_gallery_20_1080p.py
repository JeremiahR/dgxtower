#!/usr/bin/env python3
"""
20-ANGLE CREATIVE 1080p f/22 HYPERREAL GALLERY RENDERER (Cycles OPTIX across spark-1..4)
(`/home/jeremiah/code/msa2frame/desktop_dual_spark/scripts/render_gallery_20_1080p.py`)

Renders 20 distinct, creatively framed 1920x1080 f/22 architectural photographs of the winner
`Gray Fascia / Signal Orange Seam / Matte White Body` build (plus the 4-colorway lineup) on the
oiled American Black Walnut penthouse desk!

Run per node (`--batch 1|2|3|4`):
  - Batch 1 (`spark-1`): 01_lineup_all4_colorways, 02_hero_front_34_desk, 03_hero_low_angle_monolith,
                         04_hero_right_side_wrap_grooves, 05_hero_top_down_architectural
  - Batch 2 (`spark-2`): 06_macro_fascia_bolts_seam, 07_macro_stacking_joint_reveal,
                         08_macro_coke_can_scale, 09_macro_louver_raking_light, 10_hero_wide_penthouse_workspace
  - Batch 3 (`spark-3`): 11_rear_34_full_cabled, 12_rear_straight_on_io, 13_macro_hidden_nafc1_and_pwm,
                         14_macro_qsfp28_copper_ring, 15_macro_msa2_switch_rear_ports
  - Batch 4 (`spark-4`): 16_disassembled_full_tabletop, 17_macro_exploded_bolts_and_nuts,
                         18_stacking_hover_interlock, 19_side_by_side_unstacked_pair, 20_moody_blue_hour_desk_lamp
"""

import argparse
import math
import os
import sys
import bpy
from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT       = "/home/jeremiah/code/msa2frame"
GAL_DIR    = os.path.join(ROOT, "desktop_dual_spark", "renders", "gallery_20_1080p")
MM         = 0.001

if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)
import render_hyperreal_4k as HR
import enable_gb10_optix as OPTIX
import hardware_ports_and_cables as HPC


def load_all_stls():
    """Loads the flagship `2x Duo (128 mm T30) + MS-A2/Switch Head (144 mm T30)` STL set!"""
    return (
        HR.load_body("duo/DGX_Stack_Duo_Monolith_Body.stl", 128.0),
        HR.load_fascia("duo/DGX_Stack_Duo_Side40PPI_Bezel.stl", -158.0, 128.0),
        HR.load_gate("duo/DGX_Stack_Duo_Rear_Cable_Gate.stl", +83.2, 45.0, 0.8),
        HR.load_body("msa2_switch_head/DGX_Stack_MSA2Switch_Monolith_Body.stl", 144.0),
        HR.load_fascia("msa2_switch_head/DGX_Stack_MSA2Switch_Side40PPI_Bezel.stl", -158.0, 144.0),
        HR.load_gate("msa2_switch_head/DGX_Stack_MSA2Switch_Rear_Gate.stl", +83.2, 45.0, 6.6),
        HR.load_tray("msa2_switch_head/DGX_Stack_MSA2Switch_Tray_Insert.stl", -16.5, -68.5, 85.5),
    )


def init_scene(samples: int, res=(1920, 1080), exposure=-0.38):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    HR.configure_razor_sharp_cycles(sc, samples=samples, res=res)
    HR.apply_cinema_grade(sc, exposure=exposure)
    cam_d = bpy.data.cameras.new("Cam1080")
    cam_d.clip_end = 100.0
    cam_d.dof.use_dof = False  # Focus-stacked product photography (f/inf tack-sharp edge-to-edge, zero macro blur!)
    cam_o = bpy.data.objects.new("Cam1080", cam_d)
    sc.collection.objects.link(cam_o)
    sc.camera = cam_o
    return sc, cam_o, cam_d


def shoot(sc, cam_o, cam_d, fname, loc_m, tgt_m, lens_mm=45.0, focus_m=None):
    cam_d.lens = lens_mm
    cam_o.location = Vector(loc_m)
    tgt = Vector(tgt_m)
    cam_o.rotation_euler = (tgt - cam_o.location).to_track_quat("-Z", "Y").to_euler()
    f_pt = Vector(focus_m) if focus_m is not None else tgt
    cam_d.dof.focus_distance = (f_pt - cam_o.location).length
    if sc.render.resolution_y >= 2160:
        fname = fname.replace("_1080p.png", "_4k.png")
    elif sc.render.resolution_y >= 1500:
        fname = fname.replace("_1080p.png", "_slr.png")
    out_p = os.path.join(GAL_DIR, fname)
    sc.render.filepath = out_p
    bpy.ops.render.render(write_still=True)
    print(f"[GALLERY SHOT DONE] {fname}")


def place_stacked_with_gap(tag, stls, preset, x_desk_mm, y_desk_mm, rot_z_deg=32.0, z_gap_mm=0.6, full_rear_cables=False):
    """Places flagship `2x Duo (128 mm) + MS-A2/Switch Head (144 mm)` = 401.2 mm stack w/ 2 crisp 0.6 mm seams!"""
    m_b, m_f, m_r, m_g, m_t = HR.make_colorway_mats(preset)
    m_al   = HR.make_metal_mat(f"{tag}_Al",   (188, 170, 134), rough=0.22, metal=0.88)
    m_a2   = HR.make_metal_mat(f"{tag}_A2",   (32, 35, 42),    rough=0.28, metal=0.80)
    m_foam = HR.make_simple_mat(f"{tag}_Foam",(14, 16, 19),    rough=0.96, metal=0.0)
    m_fan  = HR.make_simple_mat(f"{tag}_Fan", (20, 22, 26),    rough=0.40, metal=0.14)
    m_bolt = HR.make_metal_mat(f"{tag}_Bolt", (26, 28, 32),    rough=0.24, metal=0.92)
    m_hex  = HR.make_simple_mat(f"{tag}_Hex", (8, 9, 11),      rough=0.65)

    root = bpy.data.objects.new(f"Stack_{tag}", None)
    bpy.context.scene.collection.objects.link(root)
    root.location = (x_desk_mm * MM, y_desk_mm * MM, 3.2 * MM)
    root.rotation_euler = (0.0, 0.0, math.radians(rot_z_deg))
    ox, oy = +32.0, +76.0

    def attach(obj):
        obj.parent = root
        return obj

    duo_b, duo_f, duo_g, hd_b, hd_f, hd_g, hd_t = stls

    # Lower Duo #1 (Z = 0.0 .. 128.0) & Upper Duo #2 (Z = z_d2 .. z_d2 + 128.0)
    z_d2 = 128.0 + (0.6 if z_gap_mm > 5.0 else z_gap_mm)
    for di, zd in enumerate((0.0, z_d2)):
        attach(HR.add_mesh(f"{tag}_D{di}B", duo_b, m_b, (ox, oy, zd)))
        attach(HR.add_bezel_two_tone(f"{tag}_D{di}F", duo_f, m_f, m_r, (ox, oy, zd)))
        attach(HR.add_mesh(f"{tag}_D{di}G", duo_g, m_g, (ox, oy, zd)))
        attach(HR.add_box(f"{tag}_FmD{di}", -153.0 + ox, -121.0 + oy, zd + 6.0, 5.4, 122.0, 116.0, m_foam))
        HR.add_real_t30_fan(f"{tag}_FD{di}", -133.0 + ox, -121.0 + oy, zd + 64.0, m_fan, m_fan, root)

    # Top Head-Unit (MS-A2 + Switch, Z = zh .. zh + 144.0)
    zh = z_d2 + 128.0 + z_gap_mm
    attach(HR.add_mesh(f"{tag}_HDB", hd_b, m_b, (ox, oy, zh)))
    attach(HR.add_bezel_two_tone(f"{tag}_HDF", hd_f, m_f, m_r, (ox, oy, zh)))
    attach(HR.add_mesh(f"{tag}_HDG", hd_g, m_g, (ox, oy, zh)))
    attach(HR.add_mesh(f"{tag}_HDT", hd_t, m_t, (ox, oy, zh)))
    attach(HR.add_box(f"{tag}_FmH", -153.0 + ox, -121.0 + oy, zh + 11.0, 5.4, 122.0, 122.0, m_foam))
    HR.add_real_t30_fan(f"{tag}_FH", -133.0 + ox, -121.0 + oy, zh + 72.0, m_fan, m_fan, root)

    # All 18 real black-oxide M4 socket-head screws (6 per module: 4x M4x45 + 2x M4x20)!
    x_head = -158.6 + ox
    d1_pts = [(-121.0 + dy, 64.0 + dz) for dy in (-52.5, 52.5) for dz in (-52.5, 52.5)] + [(-18.5, 14.0), (-18.5, 114.0)]
    d2_pts = [(-121.0 + dy, z_d2 + 64.0 + dz) for dy in (-52.5, 52.5) for dz in (-52.5, 52.5)] + [(-18.5, z_d2 + 14.0), (-18.5, z_d2 + 114.0)]
    h_pts  = [(-121.0 + dy, zh + 72.0 + dz) for dy in (-52.5, 52.5) for dz in (-52.5, 52.5)] + [(-18.5, zh + 14.0), (-18.5, zh + 130.0)]
    for i, (by, bz) in enumerate(d1_pts + d2_pts + h_pts):
        sc_o = HR.add_cyl(f"{tag}_M4_{i}", 0, 0, 0, 3.5, 3.2, m_bolt, verts=20)
        sc_o.rotation_euler = (0.0, math.radians(90.0), 0.0)
        sc_o.location = (x_head * MM, (by + oy) * MM, bz * MM); sc_o.parent = root
        hx = HR.add_cyl(f"{tag}_M4H_{i}", 0, 0, 0, 1.75, 1.0, m_hex, verts=6)
        hx.rotation_euler = (0.0, math.radians(90.0), 0.0)
        hx.location = ((x_head - 1.3) * MM, (by + oy) * MM, bz * MM); hx.parent = root

    if full_rear_cables:
        HR.add_duo2_head_rear_ports_and_cables(tag, ox, oy, root, z_gap_mm=z_gap_mm)
    else:
        for i, zs in enumerate([7.0, 68.6, z_d2 + 7.0, z_d2 + 68.6]):
            attach(HR.add_box(f"{tag}_Spk{i}", 0.0 + ox, -73.0 + oy, zs, 150.0, 150.0, 50.5, m_al, bevel_mm=1.8))
        attach(HR.add_box(f"{tag}_A2", -16.5 + ox, -68.5 + oy, zh + 14.5, 189.0, 196.0, 48.0, m_a2, bevel_mm=1.5))
        attach(HR.add_box(f"{tag}_SW", -16.5 + ox, -23.0 + oy, zh + 87.7, 158.0, 101.0, 25.0, m_al, bevel_mm=1.0))
    return root


def place_unstacked_pair(stls):
    """Side-by-side unstacked arrangement on the walnut desk: Duo on left, MS-A2+Switch Head on right + Coke can center!"""
    m_b, m_f, m_r, m_g, m_t = HR.make_colorway_mats("twotone_dark_gray_orange")
    m_foam = HR.make_simple_mat("Pair_Foam",(14, 16, 19),    rough=0.96, metal=0.0)
    m_fan  = HR.make_simple_mat("Pair_Fan", (20, 22, 26),    rough=0.40, metal=0.14)
    m_bolt = HR.make_metal_mat("Pair_Bolt", (26, 28, 32),    rough=0.24, metal=0.92)
    m_hex  = HR.make_simple_mat("Pair_Hex", (8, 9, 11),      rough=0.65)
    d2_b, d2_f, d2_g, hd_b, hd_f, hd_g, hd_t = stls
    ox, oy = +32.0, +76.0

    # Left: Duo (128.0 mm tall, single Phanteks T30-120 @ Z=64.0, 116 mm 40PPI foam, 6x M4 SHCS)
    qr = bpy.data.objects.new("Pair_Duo", None); bpy.context.scene.collection.objects.link(qr)
    qr.location = (-175.0 * MM, +20.0 * MM, 3.2 * MM); qr.rotation_euler = (0.0, 0.0, math.radians(32.0))
    HR.add_mesh("P_DB", d2_b, m_b, (ox, oy, 0.0)).parent = qr
    HR.add_bezel_two_tone("P_DF", d2_f, m_f, m_r, (ox, oy, 0.0)).parent = qr
    HR.add_mesh("P_DG", d2_g, m_g, (ox, oy, 0.0)).parent = qr
    HR.add_box("P_Fm2", -153.0 + ox, -121.0 + oy, 6.0, 5.4, 122.0, 116.0, m_foam).parent = qr
    HR.add_real_t30_fan("P_F2_64", -133.0 + ox, -121.0 + oy, 64.0, m_fan, m_fan, qr)
    for i, (by, bz) in enumerate([(-121.0 + dy, 64.0 + dz) for dy in (-52.5, 52.5) for dz in (-52.5, 52.5)] + [(-18.5, 14.0), (-18.5, 114.0)]):
        s = HR.add_cyl(f"PD_M4_{i}", 0, 0, 0, 3.5, 3.2, m_bolt, verts=20); s.rotation_euler = (0.0, math.radians(90.0), 0.0); s.location = ((-158.6 + ox) * MM, (by + oy) * MM, bz * MM); s.parent = qr
        h = HR.add_cyl(f"PD_H_{i}", 0, 0, 0, 1.75, 1.0, m_hex, verts=6); h.rotation_euler = (0.0, math.radians(90.0), 0.0); h.location = ((-159.9 + ox) * MM, (by + oy) * MM, bz * MM); h.parent = qr

    # Right: MS-A2 + Switch Head-Unit
    hr = bpy.data.objects.new("Pair_Head", None); bpy.context.scene.collection.objects.link(hr)
    hr.location = (+210.0 * MM, +20.0 * MM, 3.2 * MM); hr.rotation_euler = (0.0, 0.0, math.radians(24.0))
    HR.add_mesh("P_HB", hd_b, m_b, (ox, oy, 0.0)).parent = hr
    HR.add_bezel_two_tone("P_HF", hd_f, m_f, m_r, (ox, oy, 0.0)).parent = hr
    HR.add_mesh("P_HG", hd_g, m_g, (ox, oy, 0.0)).parent = hr
    HR.add_mesh("P_HT", hd_t, m_t, (ox, oy, 0.0)).parent = hr
    HR.add_box("P_FmH", -153.0 + ox, -121.0 + oy, 11.0, 5.4, 122.0, 122.0, m_foam).parent = hr
    HR.add_real_t30_fan("P_FH", -133.0 + ox, -121.0 + oy, 72.0, m_fan, m_fan, hr)
    for i, (by, bz) in enumerate([(-121.0 + dy, 72.0 + dz) for dy in (-52.5, 52.5) for dz in (-52.5, 52.5)] + [(-18.5, 14.0), (-18.5, 130.0)]):
        s = HR.add_cyl(f"PH_M4_{i}", 0, 0, 0, 3.5, 3.2, m_bolt, verts=20); s.rotation_euler = (0.0, math.radians(90.0), 0.0); s.location = ((-158.6 + ox) * MM, (by + oy) * MM, bz * MM); s.parent = hr
        h = HR.add_cyl(f"PH_H_{i}", 0, 0, 0, 1.75, 1.0, m_hex, verts=6); h.rotation_euler = (0.0, math.radians(90.0), 0.0); h.location = ((-159.9 + ox) * MM, (by + oy) * MM, bz * MM); h.parent = hr


def run_batch(batch: int, samples: int, res=(1920, 1080), verify_only: bool = False, refresh_props: bool = False, only_shots=None):
    os.makedirs(GAL_DIR, exist_ok=True)
    if verify_only:
        os.makedirs(os.path.join(GAL_DIR, "verify"), exist_ok=True)
    stls = load_all_stls()

    if refresh_props:
        if batch == 1:
            sc, cam_o, cam_d = init_scene(samples, res=res)
            HR.build_penthouse_studio("lineup")
            HR.setup_hdri_and_crosslight(sc, is_rear=False)
            xs = [-540.0, -180.0, +180.0, +540.0]
            for i, (px, pr) in enumerate(zip(xs, ["black_orange", "twotone_dark_gray_orange", "gray_orange", "gray_orange_white"])):
                place_stacked_with_gap(f"L{i}", stls, pr, px, +10.0, rot_z_deg=28.0, z_gap_mm=0.6)
            shoot(sc, cam_o, cam_d, "01_lineup_all4_colorways_1080p.png", (-0.02, -2.30, 0.42), (0.0, 0.05, 0.21), lens_mm=42.0)

            sc, cam_o, cam_d = init_scene(samples, res=res)
            HR.build_penthouse_studio("front_winner")
            HR.setup_hdri_and_crosslight(sc, is_rear=False)
            place_stacked_with_gap("Hero1", stls, "twotone_dark_gray_orange", +185.0, +15.0, rot_z_deg=32.0, z_gap_mm=0.6)
            shoot(sc, cam_o, cam_d, "02_hero_front_34_desk_1080p.png", (-0.30, -1.44, 0.35), (+0.18, +0.06, 0.21), lens_mm=45.0, focus_m=(+0.185, +0.015, 0.20))
        elif batch == 2:
            sc, cam_o, cam_d = init_scene(samples, res=res)
            HR.build_penthouse_studio("front_winner")
            HR.setup_hdri_and_crosslight(sc, is_rear=False)
            place_stacked_with_gap("Hero2", stls, "twotone_dark_gray_orange", +185.0, +15.0, rot_z_deg=32.0, z_gap_mm=0.6)
            shoot(sc, cam_o, cam_d, "07_macro_stacking_joint_reveal_1080p.png", (+0.02, -0.58, 0.26), (+0.17, -0.02, 0.25), lens_mm=85.0)
            shoot(sc, cam_o, cam_d, "08_macro_coke_can_scale_1080p.png", (+0.74, -0.54, 0.14), (+0.26, -0.02, 0.14), lens_mm=48.0)
            shoot(sc, cam_o, cam_d, "10_hero_wide_penthouse_workspace_1080p.png", (-0.10, -2.05, 0.44), (+0.05, +0.06, 0.22), lens_mm=32.0)
        elif batch == 3:
            sc, cam_o, cam_d = init_scene(samples, res=res)
            HR.build_penthouse_studio("rear_winner")
            HR.setup_hdri_and_crosslight(sc, is_rear=True)
            if "SodaCan_RearCan" in bpy.data.objects:
                bpy.data.objects["SodaCan_RearCan"].location = (-0.28, -0.32, 0.0)
            place_stacked_with_gap("RearHero", stls, "twotone_dark_gray_orange", +60.0, -230.0, rot_z_deg=194.0, z_gap_mm=0.6, full_rear_cables=True)
            shoot(sc, cam_o, cam_d, "11_rear_34_full_cabled_1080p.png", (-0.34, -1.42, 0.34), (+0.04, -0.24, 0.19), lens_mm=48.0)
            # Tighter rear architectural framing: shows unified sleeved umbilical dropping cleanly over the beveled walnut edge out of frame (no floor PSU box!)
            shoot(sc, cam_o, cam_d, "12_rear_to_floor_psu_wide_1080p.png", (-0.42, -1.66, 0.18), (+0.04, -0.28, 0.08), lens_mm=40.0)
        elif batch == 4:
            sc, cam_o, cam_d = init_scene(samples, res=res)
            HR.build_penthouse_studio("disassembled")
            HR.setup_hdri_and_crosslight(sc, is_rear=False)
            HR.place_disassembled_winner_showcase(stls)
            shoot(sc, cam_o, cam_d, "16_disassembled_full_tabletop_1080p.png", (+0.04, -1.78, 0.62), (+0.06, -0.02, 0.13), lens_mm=38.0)

            sc, cam_o, cam_d = init_scene(samples, res=res)
            HR.build_penthouse_studio("front_winner")
            HR.setup_hdri_and_crosslight(sc, is_rear=False)
            place_stacked_with_gap("HoverStack", stls, "twotone_dark_gray_orange", +185.0, +15.0, rot_z_deg=32.0, z_gap_mm=28.0)
            shoot(sc, cam_o, cam_d, "18_stacking_hover_interlock_1080p.png", (-0.22, -1.16, 0.30), (+0.18, +0.03, 0.24), lens_mm=50.0, focus_m=(+0.185, +0.015, 0.26))

            sc, cam_o, cam_d = init_scene(samples, res=res, exposure=-0.52)
            HR.build_penthouse_studio("front_winner")
            HR.setup_hdri_and_crosslight(sc, is_rear=False)
            place_stacked_with_gap("BlueHour", stls, "twotone_dark_gray_orange", +185.0, +15.0, rot_z_deg=32.0, z_gap_mm=0.6)
            if "SunsetCrossSun" in bpy.data.objects:
                bpy.data.objects["SunsetCrossSun"].data.energy = 0.85; bpy.data.objects["SunsetCrossSun"].data.color = (1.0, 0.42, 0.16)
            if "WarmCrossKey" in bpy.data.objects:
                bpy.data.objects["WarmCrossKey"].data.energy = 24.0
            if "CoolTwilightFill" in bpy.data.objects:
                bpy.data.objects["CoolTwilightFill"].data.energy = 58.0; bpy.data.objects["CoolTwilightFill"].data.color = (0.36, 0.56, 1.0)
            if "HeroLamp_Spot" in bpy.data.objects:
                bpy.data.objects["HeroLamp_Spot"].data.energy = 195.0; bpy.data.objects["HeroLamp_Spot"].data.color = (1.0, 0.66, 0.28)
            if "SunsetSkylinePhoto" in bpy.data.materials:
                for nd in bpy.data.materials["SunsetSkylinePhoto"].node_tree.nodes:
                    if nd.type == "EMISSION": nd.inputs["Strength"].default_value = 0.55
            if sc.world and sc.world.node_tree:
                for nd in sc.world.node_tree.nodes:
                    if nd.type == "BACKGROUND": nd.inputs["Strength"].default_value = 0.22
            shoot(sc, cam_o, cam_d, "20_moody_blue_hour_desk_lamp_1080p.png", (-0.28, -1.42, 0.34), (+0.18, +0.06, 0.21), lens_mm=44.0, focus_m=(+0.185, +0.015, 0.20))
        return

    if verify_only:
        if batch == 1:
            sc, cam_o, cam_d = init_scene(samples, res=res)
            HR.build_penthouse_studio("front_winner")
            HR.setup_hdri_and_crosslight(sc, is_rear=False)
            place_stacked_with_gap("VFront", stls, "twotone_dark_gray_orange", +185.0, +15.0, rot_z_deg=32.0, z_gap_mm=0.6)
            shoot(sc, cam_o, cam_d, "verify/v1_front_exposure.png", (-0.30, -1.44, 0.35), (+0.18, +0.06, 0.21), lens_mm=45.0, focus_m=(+0.185, +0.015, 0.20))
        elif batch == 2:
            sc, cam_o, cam_d = init_scene(samples, res=res)
            HR.build_penthouse_studio("rear_winner")
            HR.setup_hdri_and_crosslight(sc, is_rear=True)
            if "SodaCan_RearCan" in bpy.data.objects:
                bpy.data.objects["SodaCan_RearCan"].location = (-0.28, -0.32, 0.0)
            place_stacked_with_gap("VRear1", stls, "twotone_dark_gray_orange", +60.0, -230.0, rot_z_deg=194.0, z_gap_mm=0.6, full_rear_cables=True)
            shoot(sc, cam_o, cam_d, "verify/v2_rear_cable_gate.png", (-0.34, -1.42, 0.34), (+0.04, -0.24, 0.19), lens_mm=48.0)
        elif batch == 3:
            sc, cam_o, cam_d = init_scene(samples, res=res)
            HR.build_penthouse_studio("rear_winner")
            HR.setup_hdri_and_crosslight(sc, is_rear=True)
            if "SodaCan_RearCan" in bpy.data.objects:
                bpy.data.objects["SodaCan_RearCan"].location = (-0.28, -0.32, 0.0)
            place_stacked_with_gap("VRear2", stls, "twotone_dark_gray_orange", +60.0, -230.0, rot_z_deg=194.0, z_gap_mm=0.6, full_rear_cables=True)
            shoot(sc, cam_o, cam_d, "verify/v3_rear_to_floor_psu.png", (-0.54, -2.32, 0.12), (+0.04, -0.32, -0.10), lens_mm=30.0)
        elif batch == 4:
            sc, cam_o, cam_d = init_scene(samples, res=res)
            HR.build_penthouse_studio("rear_winner")
            HR.setup_hdri_and_crosslight(sc, is_rear=True)
            if "SodaCan_RearCan" in bpy.data.objects:
                bpy.data.objects["SodaCan_RearCan"].location = (-0.28, -0.32, 0.0)
            place_stacked_with_gap("VRear3", stls, "twotone_dark_gray_orange", +60.0, -230.0, rot_z_deg=194.0, z_gap_mm=0.6, full_rear_cables=True)
            shoot(sc, cam_o, cam_d, "verify/v4_macro_nafc1_and_trunk.png", (+0.38, -0.78, 0.16), (+0.14, -0.30, 0.12), lens_mm=72.0)
        return

    if batch == 1:
        def want(sid):
            return (only_shots is None) or (sid in only_shots)

        # Shot 01: Lineup of all 4 colorways on rich dark walnut desk
        if want("01"):
            sc, cam_o, cam_d = init_scene(samples, res=res)
            HR.build_penthouse_studio("lineup")
            HR.setup_hdri_and_crosslight(sc, is_rear=False)
            HR.setup_optical_compositor(sc)
            xs = [-540.0, -180.0, +180.0, +540.0]
            for i, (px, pr) in enumerate(zip(xs, ["black_orange", "twotone_dark_gray_orange", "gray_orange", "gray_orange_white"])):
                place_stacked_with_gap(f"L{i}", stls, pr, px, +10.0, rot_z_deg=28.0, z_gap_mm=0.6)
            shoot(sc, cam_o, cam_d, "01_lineup_all4_colorways_1080p.png", (-0.02, -2.30, 0.42), (0.0, 0.05, 0.21), lens_mm=42.0)

        # Shots 02–05: Hero front desk scene (4 diverse architectural angles!)
        if any(want(s) for s in ("02", "03", "04", "05")):
            sc, cam_o, cam_d = init_scene(samples, res=res)
            HR.build_penthouse_studio("front_winner")
            HR.setup_hdri_and_crosslight(sc, is_rear=False)
            HR.setup_optical_compositor(sc)
            place_stacked_with_gap("Hero1", stls, "twotone_dark_gray_orange", +185.0, +15.0, rot_z_deg=32.0, z_gap_mm=0.6)

            if want("02"):
                shoot(sc, cam_o, cam_d, "02_hero_front_34_desk_1080p.png",          (-0.30, -1.44, 0.35), (+0.18, +0.06, 0.21), lens_mm=45.0, focus_m=(+0.185, +0.015, 0.20))
            if want("03"):
                shoot(sc, cam_o, cam_d, "03_hero_low_angle_monolith_1080p.png",     (-0.18, -0.92, 0.10), (+0.20, +0.02, 0.23), lens_mm=34.0, focus_m=(+0.185, +0.015, 0.21))
            if want("04"):
                shoot(sc, cam_o, cam_d, "04_hero_right_side_wrap_grooves_1080p.png",(+0.62, -1.16, 0.32), (+0.16, +0.02, 0.20), lens_mm=48.0, focus_m=(+0.185, +0.015, 0.20))
            if want("05"):
                shoot(sc, cam_o, cam_d, "05_hero_top_down_architectural_1080p.png", (-0.22, -1.18, 0.96), (+0.08, -0.02, 0.16), lens_mm=36.0, focus_m=(+0.185, +0.015, 0.22))

    elif batch == 2:
        def want(sid):
            return (only_shots is None) or (sid in only_shots)

        # Shots 06–10: Macro details, raking light & wide editorial penthouse
        sc, cam_o, cam_d = init_scene(samples, res=res)
        HR.build_penthouse_studio("front_winner")
        HR.setup_hdri_and_crosslight(sc, is_rear=False)
        HR.setup_optical_compositor(sc)
        place_stacked_with_gap("Hero2", stls, "twotone_dark_gray_orange", +185.0, +15.0, rot_z_deg=32.0, z_gap_mm=0.6)

        if want("06"):
            shoot(sc, cam_o, cam_d, "06_macro_fascia_bolts_seam_1080p.png",       (-0.16, -0.62, 0.27), (+0.12, -0.02, 0.24), lens_mm=65.0)
        if want("07"):
            shoot(sc, cam_o, cam_d, "07_macro_stacking_joint_reveal_1080p.png",   (+0.02, -0.58, 0.26), (+0.17, -0.02, 0.25), lens_mm=85.0)
        if want("08"):
            shoot(sc, cam_o, cam_d, "08_macro_coke_can_scale_1080p.png",          (+0.68, -0.44, 0.11), (+0.24, -0.02, 0.18), lens_mm=50.0, focus_m=(+0.45, -0.095, 0.08))
        if want("09"):
            shoot(sc, cam_o, cam_d, "09_macro_louver_raking_light_1080p.png",     (-0.46, -0.46, 0.20), (+0.10, +0.01, 0.20), lens_mm=58.0)
        if want("10"):
            shoot(sc, cam_o, cam_d, "10_hero_wide_penthouse_workspace_1080p.png", (-0.10, -2.08, 0.45), (+0.05, +0.06, 0.225), lens_mm=32.0, focus_m=(+0.185, +0.015, 0.205))

    elif batch == 3:
        # Shots 11–15: Full cabled rear views + Integrated Aerodynamic Cable-Management Lock Gate + Floor PSU!
        # Stack positioned at y=-230 mm (rot=194°) so unified sleeved umbilical clears the beveled walnut desk edge
        # at Y=-460 mm with ZERO wood clipping and drops cleanly down into the ONE 1200W GaN Floor Power Supply!
        sc, cam_o, cam_d = init_scene(samples, res=res)
        HR.build_penthouse_studio("rear_winner")
        HR.setup_hdri_and_crosslight(sc, is_rear=True)
        HR.setup_optical_compositor(sc)
        # Keep Coke can clear beside the stack on the desk!
        if "SodaCan_RearCan" in bpy.data.objects:
            bpy.data.objects["SodaCan_RearCan"].location = (-0.28, -0.32, 0.0)
        place_stacked_with_gap("RearHero", stls, "twotone_dark_gray_orange", +60.0, -230.0, rot_z_deg=194.0, z_gap_mm=0.6, full_rear_cables=True)

        def want(sid):
            return (only_shots is None) or (sid in only_shots)

        if want("11"):
            shoot(sc, cam_o, cam_d, "11_rear_34_full_cabled_1080p.png",         (-0.34, -1.44, 0.35), (+0.04, -0.24, 0.20), lens_mm=47.0)
        if want("12"):
            shoot(sc, cam_o, cam_d, "12_rear_umbilical_drop_1080p.png",         (-0.36, -1.26, 0.25), (+0.03, -0.28, 0.16), lens_mm=45.0)
        if want("13"):
            shoot(sc, cam_o, cam_d, "13_macro_hidden_nafc1_and_pwm_1080p.png",  (+0.42, -0.76, 0.115), (+0.135, -0.335, 0.072), lens_mm=70.0)
        if want("14"):
            shoot(sc, cam_o, cam_d, "14_macro_qsfp28_and_trunk_1080p.png",      (+0.02, -0.88, 0.16), (+0.02, -0.32, 0.14), lens_mm=62.0)
        if want("15"):
            shoot(sc, cam_o, cam_d, "15_macro_msa2_switch_rear_ports_1080p.png",(+0.18, -0.90, 0.35), (+0.02, -0.32, 0.32), lens_mm=65.0)

    elif batch == 4:
        def want(sid):
            return (only_shots is None) or (sid in only_shots)

        # Shots 16–17: Polished disassembled tabletop + macro exploded bolts & captive M4 hex nuts!
        if want("16") or want("17"):
            sc, cam_o, cam_d = init_scene(samples, res=res)
            HR.build_penthouse_studio("disassembled")
            HR.setup_hdri_and_crosslight(sc, is_rear=False)
            HR.setup_optical_compositor(sc)
            HR.place_disassembled_winner_showcase(stls)
            if want("16"):
                shoot(sc, cam_o, cam_d, "16_disassembled_full_tabletop_1080p.png",    (+0.04, -1.78, 0.62), (+0.06, -0.02, 0.13), lens_mm=38.0)
            if want("17"):
                shoot(sc, cam_o, cam_d, "17_macro_exploded_bolts_and_nuts_1080p.png", (-0.18, -0.96, 0.36), (-0.28, +0.04, 0.195), lens_mm=58.0)

        if not (want("18") or want("19") or want("20")):
            return

        # Shot 18: Dramatic hovering stacking interlock shot (28 mm hover showing 45° pyramidal feet & top sockets!)
        sc, cam_o, cam_d = init_scene(samples, res=res)
        HR.build_penthouse_studio("front_winner")
        HR.setup_hdri_and_crosslight(sc, is_rear=False)
        HR.setup_optical_compositor(sc)
        place_stacked_with_gap("HoverStack", stls, "twotone_dark_gray_orange", +185.0, +15.0, rot_z_deg=32.0, z_gap_mm=28.0)
        shoot(sc, cam_o, cam_d, "18_stacking_hover_interlock_1080p.png", (-0.22, -1.16, 0.30), (+0.18, +0.03, 0.24), lens_mm=50.0, focus_m=(+0.185, +0.015, 0.26))

        # Shot 19: Clean side-by-side unstacked pair on the walnut desk!
        sc, cam_o, cam_d = init_scene(samples, res=res)
        HR.build_penthouse_studio("disassembled")
        HR.setup_hdri_and_crosslight(sc, is_rear=False)
        HR.setup_optical_compositor(sc)
        place_unstacked_pair(stls)
        # Reposition Coke can neatly centered between the two unstacked modules!
        if "SodaCan_DisCan" in bpy.data.objects:
            bpy.data.objects["SodaCan_DisCan"].location = (+12.0 * MM, -145.0 * MM, 0.0)
        shoot(sc, cam_o, cam_d, "19_side_by_side_unstacked_pair_1080p.png", (-0.06, -1.52, 0.38), (+0.02, +0.02, 0.13), lens_mm=42.0)

        # Shot 20: Creative Moody Blue-Hour Evening Lighting (warm brass desk lamp + glowing Omarchy OLED + deep twilight!)
        sc, cam_o, cam_d = init_scene(samples, res=res, exposure=-0.52)
        HR.build_penthouse_studio("front_winner")
        HR.setup_hdri_and_crosslight(sc, is_rear=False)
        HR.setup_optical_compositor(sc)
        place_stacked_with_gap("BlueHour", stls, "twotone_dark_gray_orange", +185.0, +15.0, rot_z_deg=32.0, z_gap_mm=0.6)
        # Dial sunset sun down to deep twilight & crank the warm tungsten brass desk lamp + cool dusk sky!
        if "SunsetCrossSun" in bpy.data.objects:
            bpy.data.objects["SunsetCrossSun"].data.energy = 0.85
            bpy.data.objects["SunsetCrossSun"].data.color = (1.0, 0.42, 0.16)
        if "WarmCrossKey" in bpy.data.objects:
            bpy.data.objects["WarmCrossKey"].data.energy = 24.0
        if "CoolTwilightFill" in bpy.data.objects:
            bpy.data.objects["CoolTwilightFill"].data.energy = 58.0
            bpy.data.objects["CoolTwilightFill"].data.color = (0.36, 0.56, 1.0)
        if "HeroLamp_Spot" in bpy.data.objects:
            bpy.data.objects["HeroLamp_Spot"].data.energy = 195.0
            bpy.data.objects["HeroLamp_Spot"].data.color = (1.0, 0.66, 0.28)
        if "SunsetSkylinePhoto" in bpy.data.materials:
            for nd in bpy.data.materials["SunsetSkylinePhoto"].node_tree.nodes:
                if nd.type == "EMISSION":
                    nd.inputs["Strength"].default_value = 0.55
        if sc.world and sc.world.node_tree:
            for nd in sc.world.node_tree.nodes:
                if nd.type == "BACKGROUND":
                    nd.inputs["Strength"].default_value = 0.22
        shoot(sc, cam_o, cam_d, "20_moody_blue_hour_desk_lamp_1080p.png", (-0.28, -1.42, 0.34), (+0.18, +0.06, 0.21), lens_mm=44.0, focus_m=(+0.185, +0.015, 0.20))


def main():
    global GAL_DIR
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--batch", type=int, required=True, choices=[1, 2, 3, 4])
    ap.add_argument("--samples", type=int, default=192)
    ap.add_argument("--res", default="3840x2160")
    ap.add_argument("--out-dir", default=None)
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--refresh-props", action="store_true")
    ap.add_argument("--only", default=None, help="Comma-separated shot IDs e.g. 11,13,14")
    args = ap.parse_args(argv)
    if args.out_dir:
        GAL_DIR = args.out_dir
    rw, rh = [int(x) for x in args.res.split("x")]
    only_shots = set(args.only.split(",")) if args.only else None
    run_batch(args.batch, args.samples, res=(rw, rh), verify_only=args.verify, refresh_props=args.refresh_props, only_shots=only_shots)


if __name__ == "__main__":
    main()
