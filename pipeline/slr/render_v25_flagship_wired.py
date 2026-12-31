#!/usr/bin/env python3
"""
v2.5 NEW WIRED FLAGSHIP HERO & DUAL-FLAGSHIP STUDIO RENDERER
(`/home/jeremiah/code/msa2frame/dgxtower_repo/pipeline/slr/render_v25_flagship_wired.py`)

Renders 4 high-resolution Cycles OptiX plates of the FULLY WIRED v2.5 flagship architectures
using the EXACT 21/21 occlusion-verified 3D NURBS cable harnesses from `cable_occlusion_validator.py`:
  1. 10_hero_wide_penthouse_workspace_slr.jpg (3840x2160) — Main Cover & README Hero: MS-A2 Base + 2x Duo Slim Top (Wired!)
  2. 02_hero_front_34_desk_slr.jpg            (3840x2160) — Page 02 Hero Architecture: MS-A2 Base + 2x Duo Slim Top (Wired!)
  3. 11_rear_34_full_cabled_slr.jpg           (2400x1800) — Page 09 Wired Rear Proof: All 21 Cables (QSFP28, Cat6A->Bottom SW, PWM, Power)
  4. 25_stacking_configurations_desk_slr.jpg  (3840x2160) — Page 05 & 12 Dual-Flagship Comparison:
                                                              LEFT:  MS-A2 Bottom + 2x Duo Slim Top (398.4 mm H, Interlocked, Wired)
                                                              RIGHT: 2x Duo Classic Bottom + MS-A2 Top (401.2 mm H, Interlocked, Wired)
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
import render_v25_suite as V25
import render_cat04_cat06_6up_v25 as C6
import cable_occlusion_validator as COV
import hardware_ports_and_cables as HPC
import studio_palette as SP

os.makedirs(OUT_DIR, exist_ok=True)


def add_nurbs_cable(name: str, pts_mm: list, radius_mm: float, mat, parent, boot_mat=None, pull_tab_mat=None):
    """Exact Blender clamped uniform NURBS curve matching `cable_occlusion_validator.py`."""
    cd = bpy.data.curves.new(name, "CURVE")
    cd.dimensions = "3D"
    cd.bevel_depth = radius_mm * MM
    cd.bevel_resolution = 8
    cd.resolution_u = 16
    sp = cd.splines.new("NURBS")
    sp.points.add(len(pts_mm) - 1)
    for i, (px, py, pz) in enumerate(pts_mm):
        sp.points[i].co = (px * MM, py * MM, pz * MM, 1.0)
    sp.order_u = min(4, len(pts_mm))
    sp.use_endpoint_u = True
    ob = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(mat)
    ob.parent = parent

    if boot_mat is not None and len(pts_mm) >= 2:
        for ei, (pa, pb) in enumerate([(pts_mm[0], pts_mm[1]), (pts_mm[-1], pts_mm[-2])]):
            # Only add boots at interior port ends (skip far desk drop Z < 0)
            if pa[2] < 2.0 or pa[1] > 60.0:
                continue
            v = Vector((pb[0] - pa[0], pb[1] - pa[1], pb[2] - pa[2]))
            if v.length < 1e-3:
                continue
            v.normalize()
            b_len = 13.0 if radius_mm >= 2.5 else 9.0
            b_r = radius_mm * 1.45
            cx = (pa[0] + v.x * 0.45 * b_len) * MM
            cy = (pa[1] + v.y * 0.45 * b_len) * MM
            cz = (pa[2] + v.z * 0.45 * b_len) * MM
            cyl = HR.add_cyl(f"{name}_Boot{ei}", 0, 0, 0, b_r, b_len, boot_mat, verts=16)
            cyl.location = (cx, cy, cz)
            cyl.rotation_euler = v.to_track_quat("Z", "Y").to_euler()
            cyl.parent = parent
            if pull_tab_mat is not None:
                tb = HR.add_cyl(f"{name}_Tab{ei}", 0, 0, 0, b_r * 0.65, 5.0, pull_tab_mat, verts=12)
                tb.location = ((pa[0] + v.x * (b_len + 2.0)) * MM, (pa[1] + v.y * (b_len + 2.0)) * MM, (pa[2] + v.z * (b_len + 2.0)) * MM)
                tb.rotation_euler = v.to_track_quat("Z", "Y").to_euler()
                tb.parent = parent
    return ob


def add_rear_io_ports_msa2_switch(tag: str, z_off: float, pm: dict, parent):
    """Detailed RJ45 switch ports (w/ green link LEDs) + MS-A2 rear I/O strip."""
    y_sw = +27.5
    zc_sw = z_off + 87.7 + 12.5
    V25.add_box_mm(f"{tag}_SWFace", -94.0, +61.0, y_sw - 0.5, y_sw + 1.0, zc_sw - 10.0, zc_sw + 10.0, pm["io_bezel"], parent)
    for pi in range(8):
        px = -78.5 + pi * 16.0
        V25.add_box_mm(f"{tag}_SWP{pi}", px - 6.0, px + 6.0, y_sw + 0.2, y_sw + 1.5, zc_sw - 5.5, zc_sw + 5.5, pm["cage_metal"], parent)
        V25.add_box_mm(f"{tag}_SWH{pi}", px - 4.4, px + 4.4, y_sw + 0.8, y_sw + 1.9, zc_sw - 4.0, zc_sw + 4.0, pm["port_hole"], parent)
        if pi in (0, 1, 2, 3, 4, 7):
            V25.add_box_mm(f"{tag}_SWL{pi}", px - 5.0, px - 3.2, y_sw + 1.0, y_sw + 2.1, zc_sw + 3.0, zc_sw + 4.6, pm["led_green"], parent)
    y_a2 = +29.5
    zc_a2 = z_off + 14.5 + 15.0
    V25.add_box_mm(f"{tag}_A2Face", -104.0, +72.0, y_a2 - 0.5, y_a2 + 1.0, zc_a2 - 12.0, zc_a2 + 12.0, pm["io_bezel"], parent)
    for sx in (+16.0, +34.0, -4.0, -20.0):
        V25.add_box_mm(f"{tag}_A2P_{sx:.0f}", sx - 5.5, sx + 5.5, y_a2 + 0.3, y_a2 + 1.5, zc_a2 - 4.8, zc_a2 + 4.8, pm["cage_metal"], parent)


def add_rear_io_ports_gb10(tag: str, z_seats: list, pm: dict, parent):
    """Detailed DGX Spark rear port strip (QSFP28 cages, RJ45, USB-C PD)."""
    for bi, zs in enumerate(z_seats):
        zp = zs + 17.5
        V25.add_box_mm(f"{tag}_GBFace{bi}", -68.0, +68.0, +1.5, +2.8, zp - 9.0, zp + 9.0, pm["io_bezel"], parent)
        for qx in (-55.0, -32.0):
            V25.add_box_mm(f"{tag}_Q{bi}_{qx:.0f}", qx - 7.5, qx + 7.5, +2.2, +3.6, zp - 5.0, zp + 5.0, pm["cage_metal"], parent)
        V25.add_box_mm(f"{tag}_RJ{bi}", -14.0, -2.0, +2.2, +3.5, zp - 4.8, zp + 4.8, pm["cage_metal"], parent)
        V25.add_box_mm(f"{tag}_USB{bi}", +46.0, +56.0, +2.2, +3.5, zp - 2.6, zp + 2.6, pm["cage_metal"], parent)


def make_cable_mat_lookups(tag: str):
    pm = HPC.make_port_and_cable_mats()
    m_pwm = HR.make_simple_mat(f"{tag}_PWM", (20, 22, 26), rough=0.58)
    m_uplink = HR.make_simple_mat(f"{tag}_Uplink", (180, 190, 204), rough=0.38)
    mat_lookup = {
        "pwm": m_pwm,
        "cbl_ring": pm["cbl_ring"],
        "cbl_25g": pm["cbl_25g"],
        "uplink": m_uplink,
        "cbl_pwr": pm["cbl_pwr"],
    }
    boot_lookup = {None: None, "boot_blk": pm["boot_blk"], "boot_cop": pm["boot_cop"]}
    tab_lookup = {None: None, "pull_tab": pm["pull_tab"]}
    return pm, mat_lookup, boot_lookup, tab_lookup


def build_wired_msa2_bottom_2x_duo_slim(tag: str, mats: dict, clip_trunk_desk: bool = True):
    """Build complete WIRED Flagship Option A: MS-A2 + Switch Base (BOTTOM) + 2x Interlocking Duo Slim (TOP)."""
    root = bpy.data.objects.new(f"Wired_{tag}", None)
    bpy.context.scene.collection.objects.link(root)

    r_base, _ = C6.build_head_assembly(f"{tag}_Base", mats, translucent=False)
    r_base.parent = root
    r_base.location = (0.0, 0.0, 0.0)

    r_s1, _ = V25.build_module_assembly(f"{tag}_S1", "duo_slim_horiz", mats, include_nafc1=True)
    r_s1.parent = root
    r_s1.location = (0.0, 0.0, 144.0 * MM)

    r_s2, _ = V25.build_module_assembly(f"{tag}_S2", "duo_slim_horiz", mats, include_nafc1=False)
    r_s2.parent = root
    r_s2.location = (0.0, 0.0, (144.0 + 127.2) * MM)

    pm, mat_lu, boot_lu, tab_lu = make_cable_mat_lookups(tag)
    add_rear_io_ports_msa2_switch(tag, 0.0, pm, root)
    add_rear_io_ports_gb10(tag, [144.0 + 6.2, 144.0 + 67.5, 271.2 + 6.2, 271.2 + 67.5], pm, root)

    for sp in COV.get_flagship_msa2_bottom_2x_duo_slim_cable_specs(z_gap_mm=0.0):
        pts = list(sp["pts"])
        if clip_trunk_desk and sp["name"] == "UnifiedTrunk":
            pts = [(+72.0, +52.0, 6.8), (+72.0, +240.0, 6.8), (+72.0, +900.0, 6.8), (+72.0, +2100.0, 6.8)]
        add_nurbs_cable(
            f"{tag}_{sp['name']}", pts, sp["radius"],
            mat_lu[sp["mat_key"]], root,
            boot_mat=boot_lu[sp["boot_key"]], pull_tab_mat=tab_lu[sp["pull_tab_key"]],
        )
    # Strain-relief collar on the single desk umbilical
    col_ob = HR.add_cyl(f"{tag}_Collar", 0, 0, 0, 8.2, 24.0, pm["boot_blk"], verts=20)
    col_ob.rotation_euler = (math.radians(90.0), 0.0, 0.0)
    col_ob.location = (72.0 * MM, 62.0 * MM, 6.8 * MM)
    col_ob.parent = root
    return root


def build_wired_2x_duo_classic_plus_msa2_top(tag: str, mats: dict, clip_trunk_desk: bool = True):
    """Build complete WIRED Flagship Option B: 2x Duo Classic (BOTTOM) + MS-A2 + Switch Head (TOP)."""
    root = bpy.data.objects.new(f"Wired_{tag}", None)
    bpy.context.scene.collection.objects.link(root)

    r_d1, _ = V25.build_module_assembly(f"{tag}_D1", "duo", mats, include_nafc1=True)
    r_d1.parent = root
    r_d1.location = (0.0, 0.0, 0.0)

    r_d2, _ = V25.build_module_assembly(f"{tag}_D2", "duo", mats, include_nafc1=False)
    r_d2.parent = root
    r_d2.location = (0.0, 0.0, 128.0 * MM)

    r_hd, _ = C6.build_head_assembly(f"{tag}_Head", mats, translucent=False)
    r_hd.parent = root
    r_hd.location = (0.0, 0.0, 256.0 * MM)

    pm, mat_lu, boot_lu, tab_lu = make_cable_mat_lookups(tag)
    add_rear_io_ports_msa2_switch(tag, 256.0, pm, root)
    add_rear_io_ports_gb10(tag, [7.0, 68.6, 128.0 + 7.0, 128.0 + 68.6], pm, root)

    for sp in COV.get_duo2_head_rear_cable_specs(z_gap_mm=0.0):
        pts = list(sp["pts"])
        if clip_trunk_desk and sp["name"] == "UnifiedTrunk":
            pts = [(+72.0, +52.0, 6.8), (+72.0, +240.0, 6.8), (+72.0, +900.0, 6.8), (+72.0, +2100.0, 6.8)]
        add_nurbs_cable(
            f"{tag}_{sp['name']}", pts, sp["radius"],
            mat_lu[sp["mat_key"]], root,
            boot_mat=boot_lu[sp["boot_key"]], pull_tab_mat=tab_lu[sp["pull_tab_key"]],
        )
    col_ob = HR.add_cyl(f"{tag}_Collar", 0, 0, 0, 8.2, 24.0, pm["boot_blk"], verts=20)
    col_ob.rotation_euler = (math.radians(90.0), 0.0, 0.0)
    col_ob.location = (72.0 * MM, 62.0 * MM, 6.8 * MM)
    col_ob.parent = root
    return root


def add_walnut_desk(sc, width=4.8, depth=2.8, y_center=0.42):
    flr = bpy.data.objects.get("AppleStudioFloor")
    if flr is not None:
        bpy.data.objects.remove(flr, do_unlink=True)
    m_walnut = V25.make_oiled_walnut_mat()
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, y_center, -0.025))
    desk = bpy.context.active_object
    desk.name = "WalnutDesk"
    desk.scale = (width, depth, 0.05)
    bpy.ops.object.transform_apply(scale=True)
    desk.data.materials.append(m_walnut)
    return desk


def render_hero_00(samples: int):
    """Hero 00: 4K FULL-FAMILY COVER ON OILED WALNUT TABLE (ALL Models + Stacked DGX Stack + Black-Frame 12U DGX Tower!)."""
    import render_tower_slr as TWR
    sc = SP.init_apple_white_studio(samples=samples, res=(3840, 2160))[0]
    for lnm in ("Tent_FL", "Tent_FR", "Tent_RL", "Tent_RR", "Tent_Top"):
        lo = bpy.data.objects.get(lnm)
        if lo and lo.data:
            lo.data.spread = math.radians(125.0)
            if lnm != "Tent_Top":
                lo.location.x *= 1.45
                lo.location.y *= 1.35
                lo.location.z = 1.45
                lo.data.energy *= 1.35
    # Full 12U Tower + 6 Desktop assemblies (~900+ objects): use CUDA GPU for 100% crash-free BVH builds on GB10!
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "CUDA"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == "CUDA")
    mats = SP.make_user_palette()
    add_walnut_desk(sc, width=6.4, depth=3.2, y_center=0.55)

    # 1. Solo (4.38 L)
    r_solo, _ = V25.build_module_assembly("Cov_Solo", "solo", mats, include_nafc1=False)
    r_solo.location = (-0.820, 0.095, 3.2 * MM)
    r_solo.rotation_euler = (0.0, 0.0, math.radians(32.0))

    # 2. Duo Slim Vert (5.96 L, Fan-Up on +X feet!)
    r_vert, _ = V25.build_module_assembly("Cov_Vert", "duo_slim_sidemount", mats, include_nafc1=False)
    V25.orient_fanup(r_vert, x_bottom_mm=87.3, x_desk_mm=-545.0 - 62.7, y_desk_mm=+90.0, rot_z_deg=24.0)

    # 3. Duo Slim (6.24 L, interlocking top-stand)
    r_slim, _ = V25.build_module_assembly("Cov_Slim", "duo_slim_horiz", mats, include_nafc1=False)
    r_slim.location = (-0.285, 0.090, 3.2 * MM)
    r_slim.rotation_euler = (0.0, 0.0, math.radians(32.0))

    # 4. CENTER HERO: Interlocking Flagship MS-A2 Base + 2x Duo Slim Top (19.98 L, 735 W)!
    r_flag = bpy.data.objects.new("Cov_Flagship", None)
    sc.collection.objects.link(r_flag)
    r_flag.location = (+0.035, 0.085, 3.2 * MM)
    r_flag.rotation_euler = (0.0, 0.0, math.radians(32.0))
    rb, _ = C6.build_head_assembly("Cov_FBase", mats, translucent=False)
    rb.parent = r_flag; rb.location = (0.0, 0.0, 0.0)
    rs1, _ = V25.build_module_assembly("Cov_FS1", "duo_slim_horiz", mats, include_nafc1=True)
    rs1.parent = r_flag; rs1.location = (0.0, 0.0, 144.0 * MM)
    rs2, _ = V25.build_module_assembly("Cov_FS2", "duo_slim_horiz", mats, include_nafc1=False)
    rs2.parent = r_flag; rs2.location = (0.0, 0.0, (144.0 + 127.2) * MM)

    # 5. Duo Classic (6.67 L)
    r_cls, _ = V25.build_module_assembly("Cov_Classic", "duo", mats, include_nafc1=False)
    r_cls.location = (+0.365, 0.090, 3.2 * MM)
    r_cls.rotation_euler = (0.0, 0.0, math.radians(32.0))

    # 6. Quad (12.85 L, 560 W)
    r_quad, _ = V25.build_module_assembly("Cov_Quad", "quad", mats, include_nafc1=False)
    r_quad.location = (+0.675, 0.095, 3.2 * MM)
    r_quad.rotation_euler = (0.0, 0.0, math.radians(32.0))

    # 7. Black-Frame 12U DGX Tower (40.40 L, with Signal-Orange rear hooks visible!)
    t_stls = TWR.load_all_tower_stls()
    t_mats = TWR.make_tower_mats()
    t_pm = HPC.make_port_and_cable_mats()
    TWR.build_complete_12u_tower(
        t_stls, t_mats, t_pm,
        x_desk_mm=+1060.0, y_desk_mm=+45.0, rot_z_deg=26.0,
        include_acrylic_left=True, include_acrylic_right=True,
        include_rear_brackets=True, include_cables=False,
    )

    V25.shoot(sc, "00_cover_full_family_walnut_table_slr.jpg", (+0.06, -2.75, 0.62), (+0.11, 0.04, 0.245), lens_mm=40.0)


def render_hero_01(samples: int):
    """Hero 01: Wide 16:9 Penthouse Desk Reveal (CAT_01 Main Cover & README Hero)."""
    sc = SP.init_apple_white_studio(samples=samples, res=(3840, 2160))[0]
    mats = SP.make_user_palette()
    add_walnut_desk(sc, width=5.4, depth=3.0, y_center=0.52)

    root = build_wired_msa2_bottom_2x_duo_slim("HeroWide", mats, clip_trunk_desk=True)
    root.location = (0.040, 0.095, 3.2 * MM)
    root.rotation_euler = (0.0, 0.0, math.radians(33.0))

    V25.shoot(sc, "10_hero_wide_penthouse_workspace_slr.jpg", (-0.66, -1.10, 0.54), (0.015, 0.01, 0.195), lens_mm=44.0)


def render_hero_02(samples: int):
    """Hero 02: 16:9 Front-3/4 Architecture Hero (CAT_02 Hero Architecture & Dimensions)."""
    sc = SP.init_apple_white_studio(samples=samples, res=(3840, 2160))[0]
    mats = SP.make_user_palette()
    add_walnut_desk(sc, width=4.8, depth=2.8, y_center=0.45)

    root = build_wired_msa2_bottom_2x_duo_slim("HeroArch", mats, clip_trunk_desk=True)
    root.location = (0.028, 0.080, 3.2 * MM)
    root.rotation_euler = (0.0, 0.0, math.radians(34.0))

    V25.shoot(sc, "02_hero_front_34_desk_slr.jpg", (-0.60, -0.88, 0.50), (0.01, 0.00, 0.200), lens_mm=48.0)


def render_hero_03(samples: int):
    """Hero 03: 4:3 Rear-3/4 Full Wired Harness Macro (ALL 21 Occlusion-Verified Cables!)."""
    sc = SP.init_apple_white_studio(samples=samples, res=(2400, 1800))[0]
    mats = SP.make_user_palette()
    add_walnut_desk(sc, width=4.6, depth=2.8, y_center=0.10)

    root = build_wired_msa2_bottom_2x_duo_slim("HeroRear", mats, clip_trunk_desk=True)
    root.location = (0.028, 0.040, 3.2 * MM)
    root.rotation_euler = (0.0, 0.0, math.radians(0.0))

    V25.shoot(sc, "11_rear_34_full_cabled_slr.jpg", (-0.34, +0.76, 0.31), (0.01, +0.05, 0.195), lens_mm=48.0)


def render_hero_04(samples: int):
    """Hero 04: 16:9 Side-by-Side Dual-Flagship Comparison (MS-A2 Bottom + 2x Duo Slim vs 2x Duo Classic + MS-A2 Top)."""
    sc = SP.init_apple_white_studio(samples=samples, res=(3840, 2160))[0]
    mats = SP.make_user_palette()
    add_walnut_desk(sc, width=5.6, depth=3.0, y_center=0.50)

    # LEFT (NEW HERO): MS-A2 Base (BOTTOM) + 2x Interlocking Duo Slim (TOP) — Wired!
    r_left = build_wired_msa2_bottom_2x_duo_slim("FlagA_MSA2Bot", mats, clip_trunk_desk=True)
    r_left.location = (-0.235, 0.090, 3.2 * MM)
    r_left.rotation_euler = (0.0, 0.0, math.radians(28.0))

    # RIGHT (CLEAN TOWER): 2x Duo Classic (BOTTOM) + MS-A2 Head (TOP) — Wired!
    r_right = build_wired_2x_duo_classic_plus_msa2_top("FlagB_MSA2Top", mats, clip_trunk_desk=True)
    r_right.location = (+0.235, 0.090, 3.2 * MM)
    r_right.rotation_euler = (0.0, 0.0, math.radians(28.0))

    V25.shoot(sc, "25_stacking_configurations_desk_slr.jpg", (-0.42, -1.20, 0.56), (0.01, 0.01, 0.200), lens_mm=46.0)


HERO_SHOTS = {
    0: render_hero_00,
    1: render_hero_01,
    2: render_hero_02,
    3: render_hero_03,
    4: render_hero_04,
}


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--shots", required=True, help="Comma-separated hero shot numbers (1..4)")
    ap.add_argument("--samples", type=int, default=160)
    args = ap.parse_args(argv)
    for tok in args.shots.split(","):
        sid = int(tok.strip())
        HERO_SHOTS[sid](args.samples)


if __name__ == "__main__":
    main()
