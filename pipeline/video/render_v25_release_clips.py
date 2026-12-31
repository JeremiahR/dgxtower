#!/usr/bin/env python3
"""
DGX STACK & TOWER v2.5 RELEASE FILM — 1080p CYCLES OPTIX 3D CINEMA CLIP RENDERER
(`pipeline/video/render_v25_release_clips.py`)

Renders all 5 bespoke v2.5 3D animated studio sequences directly from the verified v2.5 STLs
(`dgx_stack/stls/` & `dgx_tower/stls/`), sharded across `spark-1..4`:
  1. `v25_04_duo_slim_reveal`     - Duo Classic vs Duo Slim reveal, orbiting onto 38deg top pinstripes & 45deg sockets
  2. `v25_05_duo_slim_vert`       - Duo Slim Vert Fan-Up orbit -> rear +X-gravity gate & NA-FC1 lift -> passive chimney plume
  3. `v25_06_new_flagship_stack`  - 2x Duo Slim drop onto MS-A2+Switch base (21/21 wired) -> sweep to Dual-Flagship wide
  4. `v25_07_solo_spotlight`      - Solo (4.38 L, 84mm) architectural studio turntable showcasing 38deg top & orange guard
  5. `v25_08_whole_family_panout` - Grand Apple-keynote pull-back & crane pan revealing ALL 7 v2.5 products (Solo -> 12U Tower!)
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
FILM24_DIR = os.path.join(ROOT, "video_pipeline", "dgx_stack_v24_film")
MM = 0.001

for d in (SLR_DIR, FILM24_DIR):
    if d not in sys.path:
        sys.path.insert(0, d)

import render_hyperreal_4k as HR
import render_v25_suite as V25
import render_v25_flagship_wired as FW
import render_cat04_cat06_6up_v25 as C6
import render_cat06_windtunnel_4up as WT
import render_tower_slr as TWR
import hardware_ports_and_cables as HPC
import studio_palette as SP


def ease(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return u * u * (3.0 - 2.0 * u)


def smootherstep(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return u * u * u * (u * (u * 6.0 - 15.0) + 10.0)


def lerp(a: float, b: float, u: float) -> float:
    return a + (b - a) * u


def lerp3(a, b, u: float):
    return (lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(a[2], b[2], u))


def setup_cam(sc, lens_mm=48.0):
    cam_d = bpy.data.cameras.new("CamV25Film")
    cam_d.lens = lens_mm
    cam_d.clip_end = 100.0
    cam_d.dof.use_dof = False
    cam_o = bpy.data.objects.new("CamV25Film", cam_d)
    sc.collection.objects.link(cam_o)
    sc.camera = cam_o
    return cam_o


def aim_cam(cam_o, loc_m, tgt_m, lens_mm=None):
    cam_o.location = Vector(loc_m)
    cam_o.rotation_euler = (Vector(tgt_m) - Vector(loc_m)).to_track_quat("-Z", "Y").to_euler()
    if lens_mm is not None:
        cam_o.data.lens = lens_mm


def fast_volume_settings(sc):
    sc.cycles.volume_bounces = 0
    sc.cycles.volume_step_rate = 1.4
    sc.cycles.volume_max_steps = 48
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 3


def add_walnut_stage(sc, width=6.0, depth=3.2, y_center=0.45):
    m_walnut = V25.make_oiled_walnut_mat()
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, y_center, -0.025))
    desk = bpy.context.active_object
    desk.name = "WalnutStage"
    desk.scale = (width, depth, 0.05)
    bpy.ops.object.transform_apply(scale=True)
    desk.data.materials.append(m_walnut)
    return desk


def render_frame_range(sc, out_dir, start_f, end_f, total_f, update_fn):
    os.makedirs(out_dir, exist_ok=True)
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    t0 = time.time()
    for fi in range(start_f, end_f):
        u = fi / float(max(1, total_f - 1))
        update_fn(u, fi)
        sc.render.filepath = os.path.join(out_dir, f"f_{fi:04d}.png")
        bpy.ops.render.render(write_still=True)
    print(f"[V25 FILM] Rendered frames [{start_f}..{end_f}) of {total_f} in {time.time() - t0:.1f}s", flush=True)


# =============================================================================
# CLIP 1 (v25_04_duo_slim_reveal): Duo Classic vs Duo Slim -> Orbit Top Pinstripes
# =============================================================================
def run_duo_slim_reveal(start_f, end_f, total_f, out_dir, samples, res):
    sc = SP.init_apple_white_studio(samples=samples, res=res)[0]
    fast_volume_settings(sc)
    mats = SP.make_user_palette()
    add_walnut_stage(sc, width=5.0, depth=2.8, y_center=0.45)

    # Left: Duo Classic (subtle reference), Right/Center-Hero: Duo Slim (6.24 L)
    r_cls, _ = V25.build_module_assembly("DuoClassicRef", "duo", mats, include_nafc1=False)
    r_cls.location = (-0.245, 0.090, 3.2 * MM)
    r_cls.rotation_euler = (0.0, 0.0, math.radians(16.0))

    r_slm, _ = V25.build_module_assembly("DuoSlimHero", "duo_slim_horiz", mats, include_nafc1=True)
    r_slm.location = (+0.115, 0.075, 3.2 * MM)
    r_slm.rotation_euler = (0.0, 0.0, math.radians(24.0))

    cam = setup_cam(sc, lens_mm=50.0)

    def _upd(u, _fi):
        if u < 0.42:
            # Phase A: Wide comparison pulling smoothly into Duo Slim!
            k = smootherstep(u / 0.42)
            loc = lerp3((-0.14, -1.06, 0.30), (-0.18, -0.62, 0.24), k)
            tgt = lerp3((-0.03, 0.00, 0.068), (+0.085, 0.00, 0.068), k)
            lens = lerp(48.0, 52.0, k)
        else:
            # Phase B: Silky orbit rising up over Duo Slim's 38deg top pinstripes & 45deg interlock sockets!
            k = smootherstep((u - 0.42) / 0.58)
            ang = lerp(math.radians(-115.0), math.radians(-35.0), k)
            rad = lerp(0.62, 0.54, k)
            cx, cy = 0.085, 0.00
            loc = (cx + rad * math.cos(ang), cy + rad * math.sin(ang), lerp(0.24, 0.36, k))
            tgt = (cx, cy, lerp(0.068, 0.078, k))
            lens = lerp(52.0, 54.0, k)
        aim_cam(cam, loc, tgt, lens_mm=lens)

    render_frame_range(sc, out_dir, start_f, end_f, total_f, _upd)


# =============================================================================
# CLIP 2 (v25_05_duo_slim_vert): Fan-Up Orbit -> Rear +X Locks Lift -> Chimney Cut
# =============================================================================
def run_duo_slim_vert(start_f, end_f, total_f, out_dir, samples, res):
    # Split cleanly at u = 0.68:
    #   Frames with u < 0.68  -> Bright Apple White Studio: Fan-Up orbit to rear + animated +X-gravity lock lift!
    #   Frames with u >= 0.68 -> Dark Obsidian Studio: Translucent Fan-Up passive chimney thermal plume!
    split_f = int(round(0.68 * total_f))

    # --- PART A: Bright Apple White Studio (frames < split_f) ---
    a0, a1 = start_f, min(end_f, split_f)
    if a0 < a1:
        sc = SP.init_apple_white_studio(samples=samples, res=res)[0]
        fast_volume_settings(sc)
        mats = SP.make_user_palette()
        root, _ = V25.build_module_assembly("VertHero", "duo_slim_sidemount", mats, include_nafc1=True)
        V25.orient_fanup(root, x_bottom_mm=87.3, x_desk_mm=-62.7, y_desk_mm=+80.8, rot_z_deg=0.0)

        # Grab Gate & Clip objects so we can smoothly demonstrate the +X-gravity lift-up-and-out (-X local)!
        gate_ob = bpy.data.objects.get("VertHero_Gate")
        clip_obs = [ob for ob in bpy.data.objects if ob.name.startswith("VertHero_NAFC")]
        gate_base_loc = gate_ob.location.copy() if gate_ob else None
        clip_base_locs = [(ob, ob.location.copy()) for ob in clip_obs]

        cam = setup_cam(sc, lens_mm=54.0)

        def _upd_a(u, _fi):
            k = smootherstep(u / 0.68)
            # Orbit smoothly from front-left (-130 deg) around left side to rear-left (+132 deg)!
            # Keep camera sweeping around the -X (bezel/side) or +X side so we see bezel -> 38deg side -> rear locks!
            ang = lerp(math.radians(-128.0), math.radians(-232.0), k)
            rad = lerp(0.72, 0.68, k)
            z_cam = lerp(0.22, 0.24, math.sin(math.pi * k))
            aim_cam(cam, (rad * math.cos(ang), rad * math.sin(ang), z_cam), (0.0, 0.0, 0.120), lens_mm=lerp(52.0, 48.0, k))

            # Subtle mechanical demo of +X-gravity vertical lift (-X in local coords = straight UP in world!)
            # Active between u = 0.44 and u = 0.64!
            lift_mm, pull_mm = 0.0, 0.0
            if 0.44 <= u <= 0.64:
                p = (u - 0.44) / 0.20
                bell = math.sin(math.pi * p) ** 1.3
                lift_mm = 8.0 * bell
                pull_mm = 10.0 * max(0.0, math.sin(math.pi * p) - 0.25) / 0.75
            if gate_ob is not None:
                gate_ob.location = (gate_base_loc.x - lift_mm * MM, gate_base_loc.y + pull_mm * MM, gate_base_loc.z)
            for ob, bl in clip_base_locs:
                ob.location = (bl.x - lift_mm * MM, bl.y + pull_mm * MM, bl.z)

        render_frame_range(sc, out_dir, a0, a1, total_f, _upd_a)

    # --- PART B: Dark Obsidian Studio Passive Chimney Plume (frames >= split_f) ---
    b0, b1 = max(start_f, split_f), end_f
    if b0 < b1:
        sc = V25.make_dark_studio(samples=samples, res=res, exposure=-0.36, light_scale=0.45)
        fast_volume_settings(sc)
        mats = SP.make_user_palette()
        root, _ = V25.build_module_assembly("VertChimney", "duo_slim_sidemount", mats, translucent=True, flir_temp=63.6, include_nafc1=True)
        V25.orient_fanup(root, x_bottom_mm=87.3, x_desk_mm=-62.7, y_desk_mm=+80.8, rot_z_deg=0.0)

        m_in = WT.make_zone_gas_mat("ChIn", (0.02, 0.50, 1.00), (0.02, 0.94, 0.98), density=20.0, emit_str=7.0, axis="X")
        m_by, _ = WT.make_local_coflow_gas_mat("ChBy", 63.6, density=16.0, emit_str=5.4, shape_mode="ellipsoid")
        m_ex = WT.make_zone_gas_mat("ChEx", (1.00, 0.62, 0.06), (1.00, 0.24, 0.02), density=22.0, emit_str=7.8, axis="Y")
        # Rising passive chimney plume venting straight UP out of the top louvered bezel (local -X -> world +Z!)
        m_chim = WT.make_zone_gas_mat("ChUp", (1.00, 0.55, 0.08), (0.18, 0.85, 0.96), density=19.0, emit_str=6.8, axis="X")

        V25.add_volumetric_cloud("C_In", -235, -142, -172, -62, 8, 118, m_in, root)
        V25.add_volumetric_cloud("C_By", -138, +74, -175, +16, 8, 118, m_by, root)
        V25.add_volumetric_cloud("C_Ex", -74, +74, +14, +135, 8, 118, m_ex, root)
        V25.add_volumetric_cloud("C_Up", -280, -150, -150, -40, 12, 112, m_chim, root)

        # Animate volume noise coordinates if present
        noise_maps = []
        for mat in (m_in, m_by, m_ex, m_chim):
            if mat and mat.use_nodes:
                for nd in mat.node_tree.nodes:
                    if nd.type == "MAPPING":
                        noise_maps.append(nd)

        cam = setup_cam(sc, lens_mm=50.0)

        def _upd_b(u, _fi):
            k = smootherstep((u - 0.68) / 0.32)
            loc = lerp3((-0.60, -0.50, 0.31), (-0.52, -0.62, 0.36), k)
            tgt = lerp3((0.0, 0.02, 0.145), (0.0, 0.01, 0.165), k)
            aim_cam(cam, loc, tgt, lens_mm=lerp(48.0, 46.0, k))
            for mp in noise_maps:
                mp.inputs["Location"].default_value = (k * 1.4, -k * 0.9, -k * 1.8)

        render_frame_range(sc, out_dir, b0, b1, total_f, _upd_b)


# =============================================================================
# CLIP 3 (v25_06_new_flagship_stack): Wired MS-A2 Base + 2x Duo Slim Drop -> Dual Flagships
# =============================================================================
def run_new_flagship_stack(start_f, end_f, total_f, out_dir, samples, res):
    sc = SP.init_apple_white_studio(samples=samples, res=res)[0]
    fast_volume_settings(sc)
    mats = SP.make_user_palette()
    add_walnut_stage(sc, width=6.2, depth=3.2, y_center=0.50)

    # Left Hero: Wired MS-A2 Base + 2x Interlocking Duo Slim Top!
    r_left = FW.build_wired_msa2_bottom_2x_duo_slim("FilmFlagA", mats, clip_trunk_desk=True)
    r_left.location = (-0.235, 0.090, 3.2 * MM)
    r_left.rotation_euler = (0.0, 0.0, math.radians(28.0))

    # Right Twin: Wired 2x Duo Classic + MS-A2 Top!
    r_right = FW.build_wired_2x_duo_classic_plus_msa2_top("FilmFlagB", mats, clip_trunk_desk=True)
    r_right.location = (+0.235, 0.090, 3.2 * MM)
    r_right.rotation_euler = (0.0, 0.0, math.radians(28.0))

    # Grab Duo Slim tier 1 & tier 2 roots inside r_left for crisp interlock drop-in (u = 0.0..0.32)!
    s1_root = bpy.data.objects.get("Asm_FilmFlagA_Slim1")
    s2_root = bpy.data.objects.get("Asm_FilmFlagA_Slim2")
    s1_z0 = s1_root.location.z if s1_root else 144.0 * MM
    s2_z0 = s2_root.location.z if s2_root else (144.0 + 127.2) * MM

    cam = setup_cam(sc, lens_mm=48.0)

    def _upd(u, _fi):
        # Phase 1 (0.00..0.34): Duo Slim #1 & #2 glide smoothly down onto MS-A2 Base 45deg sockets!
        if u < 0.34:
            k = smootherstep(u / 0.34)
            dz1 = 42.0 * (1.0 - ease(min(1.0, u / 0.24))) * MM
            dz2 = 78.0 * (1.0 - ease(max(0.0, (u - 0.06) / 0.28))) * MM
            if s1_root:
                s1_root.location.z = s1_z0 + dz1
            if s2_root:
                s2_root.location.z = s2_z0 + dz2
            loc = lerp3((-0.90, -0.94, 0.44), (-0.84, -0.86, 0.46), k)
            tgt = (-0.235, 0.06, 0.205)
            aim_cam(cam, loc, tgt, lens_mm=lerp(46.0, 45.0, k))
        elif u < 0.66:
            # Phase 2 (0.34..0.66): Settle locked + sweep around left side toward rear 21-cable harness!
            if s1_root:
                s1_root.location.z = s1_z0
            if s2_root:
                s2_root.location.z = s2_z0
            k = smootherstep((u - 0.34) / 0.32)
            # Orbit smoothly from front-left (-130 deg) to rear-left (+130 deg) around Flagship A!
            ang = lerp(math.radians(-128.0), math.radians(-225.0), k)
            rad = lerp(0.88, 0.84, k)
            loc = (-0.235 + rad * math.cos(ang), 0.06 + rad * math.sin(ang), lerp(0.44, 0.34, k))
            tgt = (-0.235, 0.06, 0.200)
            aim_cam(cam, loc, tgt, lens_mm=46.0)
        else:
            # Phase 3 (0.66..1.00): Pull smoothly around front-wide to reveal BOTH Flagship A & Flagship B!
            if s1_root:
                s1_root.location.z = s1_z0
            if s2_root:
                s2_root.location.z = s2_z0
            k = smootherstep((u - 0.66) / 0.34)
            loc = lerp3((-0.62, -0.96, 0.48), (-0.34, -1.24, 0.54), k)
            tgt = lerp3((-0.14, 0.04, 0.200), (+0.01, 0.02, 0.200), k)
            aim_cam(cam, loc, tgt, lens_mm=46.0)

    render_frame_range(sc, out_dir, start_f, end_f, total_f, _upd)


# =============================================================================
# CLIP 4 (v25_07_solo_spotlight): Solo (4.38 L, 84mm) Architectural Studio Turntable
# =============================================================================
def run_solo_spotlight(start_f, end_f, total_f, out_dir, samples, res):
    sc = SP.init_apple_white_studio(samples=samples, res=res)[0]
    fast_volume_settings(sc)
    mats = SP.make_user_palette()
    add_walnut_stage(sc, width=4.6, depth=2.8, y_center=0.45)

    r_solo, _ = V25.build_module_assembly("SoloHero", "solo", mats, include_nafc1=True)
    r_solo.location = (0.032, 0.080, 3.2 * MM)
    r_solo.rotation_euler = (0.0, 0.0, math.radians(18.0))

    cam = setup_cam(sc, lens_mm=56.0)

    def _upd(u, _fi):
        k = smootherstep(u)
        ang = lerp(math.radians(-136.0), math.radians(-52.0), k)
        rad = lerp(0.58, 0.52, k)
        z_cam = lerp(0.16, 0.29, k)
        aim_cam(cam, (rad * math.cos(ang), rad * math.sin(ang), z_cam), (0.005, 0.00, 0.046), lens_mm=lerp(56.0, 52.0, k))

    render_frame_range(sc, out_dir, start_f, end_f, total_f, _upd)


# =============================================================================
# CLIP 5 (v25_08_whole_family_panout): Grand Apple Pull-Back Revealing ALL 7 Products!
# =============================================================================
def run_whole_family_panout(start_f, end_f, total_f, out_dir, samples, res):
    sc = SP.init_apple_white_studio(samples=samples, res=res)[0]
    # Full 12U Tower + 6 Desktop assemblies (~900+ objects): use CUDA GPU for 100% crash-free BVH builds on GB10!
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "CUDA"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == "CUDA")
    fast_volume_settings(sc)
    mats = SP.make_user_palette()
    # Pure seamless Apple White Infinity Cyclorama (no dark wide slab clipping the studio lighting!)

    # Full v2.5 Family Lineup across the seamless studio stage (left -> right, zero overlap!):
    # 1. Solo (4.38 L)
    r_solo, _ = V25.build_module_assembly("Fam_Solo", "solo", mats, include_nafc1=False)
    r_solo.location = (-0.820, 0.095, 3.2 * MM)
    r_solo.rotation_euler = (0.0, 0.0, math.radians(32.0))

    # 2. Duo Slim Vert (5.96 L, standing Fan-Up on +X feet!)
    r_vert, _ = V25.build_module_assembly("Fam_Vert", "duo_slim_sidemount", mats, include_nafc1=False)
    V25.orient_fanup(r_vert, x_bottom_mm=87.3, x_desk_mm=-545.0 - 62.7, y_desk_mm=+90.0, rot_z_deg=24.0)

    # 3. Duo Slim (6.24 L, interlocking top-stand)
    r_slim, _ = V25.build_module_assembly("Fam_Slim", "duo_slim_horiz", mats, include_nafc1=False)
    r_slim.location = (-0.285, 0.090, 3.2 * MM)
    r_slim.rotation_euler = (0.0, 0.0, math.radians(32.0))

    # 4. CENTER HERO: Interlocking Flagship MS-A2 Base + 2x Duo Slim Top (20.0 L, 735 W)!
    r_flag = bpy.data.objects.new("Fam_Flagship", None)
    sc.collection.objects.link(r_flag)
    r_flag.location = (+0.035, 0.085, 3.2 * MM)
    r_flag.rotation_euler = (0.0, 0.0, math.radians(32.0))
    rb, _ = C6.build_head_assembly("Fam_FBase", mats, translucent=False)
    rb.parent = r_flag; rb.location = (0.0, 0.0, 0.0)
    rs1, _ = V25.build_module_assembly("Fam_FS1", "duo_slim_horiz", mats, include_nafc1=True)
    rs1.parent = r_flag; rs1.location = (0.0, 0.0, 144.0 * MM)
    rs2, _ = V25.build_module_assembly("Fam_FS2", "duo_slim_horiz", mats, include_nafc1=False)
    rs2.parent = r_flag; rs2.location = (0.0, 0.0, (144.0 + 127.2) * MM)

    # 5. Duo Classic (6.67 L)
    r_cls, _ = V25.build_module_assembly("Fam_Classic", "duo", mats, include_nafc1=False)
    r_cls.location = (+0.365, 0.090, 3.2 * MM)
    r_cls.rotation_euler = (0.0, 0.0, math.radians(32.0))

    # 6. Quad (12.85 L, 560 W)
    r_quad, _ = V25.build_module_assembly("Fam_Quad", "quad", mats, include_nafc1=False)
    r_quad.location = (+0.675, 0.095, 3.2 * MM)
    r_quad.rotation_euler = (0.0, 0.0, math.radians(32.0))

    # 7. 12U DGX Tower (40.4 L, RackMate T2 — real Tower STL assembly!)
    t_stls = TWR.load_all_tower_stls()
    t_mats = TWR.make_tower_mats()
    t_pm = HPC.make_port_and_cable_mats()
    TWR.build_complete_12u_tower(
        t_stls, t_mats, t_pm,
        x_desk_mm=+1065.0, y_desk_mm=+45.0, rot_z_deg=-18.0,
        include_acrylic_left=True, include_acrylic_right=True,
        include_rear_brackets=True, include_cables=False,
    )

    cam = setup_cam(sc, lens_mm=52.0)

    def _upd(u, _fi):
        if u < 0.22:
            # Hold & gentle push-out from the Flagship centerpiece
            k = smootherstep(u / 0.22)
            loc = lerp3((-0.18, -0.86, 0.28), (-0.14, -1.12, 0.32), k)
            tgt = lerp3((+0.03, 0.02, 0.205), (+0.03, 0.02, 0.215), k)
            lens = lerp(52.0, 48.0, k)
        else:
            # Breathtaking grand pull-back & crane-up revealing ALL 7 products (Solo -> 12U Tower)!
            k = smootherstep((u - 0.22) / 0.78)
            loc = lerp3((-0.14, -1.12, 0.32), (+0.08, -2.95, 0.62), k)
            tgt = lerp3((+0.03, 0.02, 0.215), (+0.10, 0.04, 0.230), k)
            lens = lerp(48.0, 38.0, k)
        aim_cam(cam, loc, tgt, lens_mm=lens)

    render_frame_range(sc, out_dir, start_f, end_f, total_f, _upd)


CLIPS = {
    "v25_04_duo_slim_reveal":     run_duo_slim_reveal,
    "v25_05_duo_slim_vert":       run_duo_slim_vert,
    "v25_06_new_flagship_stack":  run_new_flagship_stack,
    "v25_07_solo_spotlight":      run_solo_spotlight,
    "v25_08_whole_family_panout": run_whole_family_panout,
}


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--clip", required=True, choices=list(CLIPS.keys()))
    ap.add_argument("--total-frames", type=int, required=True)
    ap.add_argument("--start-frame", type=int, required=True)
    ap.add_argument("--end-frame", type=int, required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--samples", type=int, default=20)
    ap.add_argument("--res", default="1920x1080")
    args = ap.parse_args(argv)
    w, h = [int(x) for x in args.res.lower().split("x")]
    CLIPS[args.clip](args.start_frame, args.end_frame, args.total_frames, args.out_dir, args.samples, (w, h))


if __name__ == "__main__":
    main()
