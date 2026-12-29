#!/usr/bin/env python3
"""
TECHNICAL FLYAROUND & 3D THERMAL FLOW VIDEO PIPELINE (Cycles OPTIX on spark-1..4)
(`/home/jeremiah/code/msa2frame/desktop_dual_spark/scripts/render_technical_videos.py`)

Renders two clean, zero-marketing, engineering-focused 1080p @ 24fps technical videos
directly from the verified production STLs in `dgxtower_repo/` + Rust `dgx-ci` thermal data:

  1. `--video desktop` -> `dgxtower_repo/desktop_stack/media/videos/dgx_stack_launch_1080p.mp4` (40s, 960f)
       Shot 1 (0-10s):   360° flyaround — 4x Quad + MS-A2 & Switch/NIC Head-Unit (wrap-around 7.2mm louvers)
       Shot 2 (10-20s):  Modular family lineup (1x/2x/4x/MS-A2+SW) + animated interlock & full-length fascia seal
       Shot 3 (20-30s):  Cutaway 3D airflow & 120-min thermal soak — 4x Quad (560 W) & 2x Stack (280 W)
       Shot 4 (30-40s):  Cutaway 3D airflow & thermal flow — MS-A2 + Switch/NIC Head-Unit (175 W, 68.4 CFM)

  2. `--video tower`   -> `dgxtower_repo/tower/media/videos/dgxtower_launch_1080p.mp4` (40s, 960f)
       Shot 1 (0-10s):   360° flyaround — Complete 12U 10-inch rack cluster (4x GB10 + MS-A2 + SG108 + NA-FC1)
       Shot 2 (10-20s):  Animated exploded 2U GB10 shroud + 40 PPI dust filter & Rear LockBar assembly
       Shot 3 (20-30s):  Cutaway 3D airflow & 120-min 750.1 W thermal soak — 2U GB10 shroud (61.0°C vs 85°C bare)
       Shot 4 (30-40s):  Cutaway 3D dual-plenum MS-A2 shroud (64.0°C) + full 12U synchronized co-flow pullback

Stages:
  `--stage render --video <desktop|tower> --start F0 --end F1 --samples 24`  (inside blender-gb10:5.0.1 on spark-1..4)
  `--stage encode --video <desktop|tower>`                                   (host Python + Pillow HUD + ffmpeg H.264)
"""

import argparse
import json
import math
import os
import subprocess
import sys
import numpy as np

ROOT = "/home/jeremiah/code/msa2frame"
REPO = os.path.join(ROOT, "dgxtower_repo")
TOWER_ASM = os.path.join(ROOT, "video_pipeline", "build", "tower_zero_support_asm")
FONTS_DIR = os.path.join(ROOT, "video_pipeline", "fonts")
BUILD_DIR = os.path.join(ROOT, "desktop_dual_spark", "build", "tech_videos")

MM = 0.001
RES_W, RES_H = 1920, 1080
FPS = 24
TOTAL_FRAMES = 960  # 40.0 seconds @ 24 fps


def srgb_to_lin(rgb_255):
    return tuple((v / 255.0) / 12.92 if (v / 255.0) <= 0.04045 else (((v / 255.0) + 0.055) / 1.055) ** 2.4 for v in rgb_255)


def smoothstep(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


# =============================================================================
# STAGE 1: BLENDER CYCLES OPTIX RENDERING (runs on spark-1..4)
# =============================================================================

def run_render_stage(video: str, f_start: int, f_end: int, samples: int):
    import bpy
    from mathutils import Vector
    import trimesh

    sys.path.insert(0, os.path.join(ROOT, "video_pipeline"))
    import enable_gb10_optix as OPTIX

    out_dir = os.path.join(BUILD_DIR, video, "raw_frames")
    os.makedirs(out_dir, exist_ok=True)

    # Helpers for loading pre-oriented Desktop STLs into canonical operating coordinates
    def desk_p(rel):
        return os.path.join(REPO, "desktop_stack", "stls", rel)

    def load_desk_body(rel, z_top, z_shift=0.0):
        tm = trimesh.load(desk_p(rel), force="mesh").copy()
        v = tm.vertices
        va = np.column_stack([v[:, 0], v[:, 2], -v[:, 1]])
        va[:, 0] += -148.0 - va[:, 0].min()
        va[:, 1] += -206.0 - va[:, 1].min()
        va[:, 2] += (z_top + z_shift) - va[:, 2].max()
        tm.vertices = va
        return tm

    def load_desk_fascia(rel, x_min_asm, z_top, z_shift=0.0):
        tm = trimesh.load(desk_p(rel), force="mesh").copy()
        v = tm.vertices
        va = np.column_stack([v[:, 2], v[:, 1], -v[:, 0]])
        va[:, 0] += x_min_asm - va[:, 0].min()
        va[:, 1] += -206.0 - va[:, 1].min()
        va[:, 2] += (0.5 * z_top + z_shift) - 0.5 * (va[:, 2].min() + va[:, 2].max())
        tm.vertices = va
        return tm

    def load_desk_gate(rel, cx_asm, y_max_asm, z_min_asm):
        tm = trimesh.load(desk_p(rel), force="mesh").copy()
        v = tm.vertices
        va = np.column_stack([v[:, 0], -v[:, 2], v[:, 1]])
        va[:, 0] += cx_asm - 0.5 * (va[:, 0].min() + va[:, 0].max())
        va[:, 1] += y_max_asm - va[:, 1].max()
        va[:, 2] += z_min_asm - va[:, 2].min()
        tm.vertices = va
        return tm

    def load_desk_tray(rel, cx_asm, y_mid_asm, z_min_asm):
        tm = trimesh.load(desk_p(rel), force="mesh").copy()
        v = tm.vertices.copy()
        v[:, 0] += cx_asm - 0.5 * (v[:, 0].min() + v[:, 0].max())
        v[:, 1] += y_mid_asm - 0.5 * (v[:, 1].min() + v[:, 1].max())
        v[:, 2] += z_min_asm - v[:, 2].min()
        tm.vertices = v
        return tm

    def load_tower_asm(fn, z_shift=0.0):
        tm = trimesh.load(os.path.join(TOWER_ASM, fn), force="mesh").copy()
        # Center rack X around 0 (RACK_W = 254 -> -127), Y around -105 (depth ~215)
        tm.apply_translation([-127.0, -108.0, z_shift])
        return tm

    def clip_mesh_x_gt(tm: trimesh.Trimesh, x_cut: float):
        """Fast crisp planar face-cull cutaway keeping triangles with centroid X >= x_cut (or Y >= y_cut)."""
        mask = tm.triangles_center[:, 0] >= x_cut
        if not np.any(mask):
            return tm
        return trimesh.Trimesh(vertices=tm.vertices.copy(), faces=tm.faces[mask].copy(), process=False)

    def clip_mesh_z_lt(tm: trimesh.Trimesh, z_cut: float):
        mask = tm.triangles_center[:, 2] <= z_cut
        if not np.any(mask):
            return tm
        return trimesh.Trimesh(vertices=tm.vertices.copy(), faces=tm.faces[mask].copy(), process=False)

    def clear_and_setup(bg_rgb=(238, 242, 247), dark_mode=False):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = bpy.context.scene
        OPTIX.enable_gb10_gpu(sc, samples=samples, res=(RES_W, RES_H))
        sc.render.image_settings.file_format = "PNG"
        sc.render.image_settings.color_mode = "RGB"
        sc.cycles.max_bounces = 6
        sc.cycles.diffuse_bounces = 2
        sc.cycles.glossy_bounces = 2
        sc.cycles.transmission_bounces = 4
        sc.cycles.transparent_max_bounces = 8
        sc.cycles.adaptive_threshold = 0.025
        sc.view_settings.view_transform = "Standard"
        sc.view_settings.exposure = 0.0
        sc.view_settings.gamma = 1.0

        world = bpy.data.worlds.new("StudioW")
        sc.world = world
        world.use_nodes = True
        bg = world.node_tree.nodes.get("Background")
        if dark_mode:
            bg.inputs["Color"].default_value = (*srgb_to_lin((18, 22, 29)), 1.0)
            bg.inputs["Strength"].default_value = 0.45
        else:
            bg.inputs["Color"].default_value = (*srgb_to_lin(bg_rgb), 1.0)
            bg.inputs["Strength"].default_value = 0.65
        return sc

    def make_mat(name, rgb, rough=0.42, metal=0.0, alpha=1.0, emit_rgb=None, emit_str=0.0):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = (*srgb_to_lin(rgb), 1.0)
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        bsdf.inputs["Specular IOR Level"].default_value = 0.30
        if alpha < 0.999:
            bsdf.inputs["Alpha"].default_value = alpha
        if emit_rgb is not None and emit_str > 0.0:
            bsdf.inputs["Emission Color"].default_value = (*srgb_to_lin(emit_rgb), 1.0)
            bsdf.inputs["Emission Strength"].default_value = emit_str
        return mat

    def make_airflow_ribbon_mat(name, cold_rgb=(18, 195, 255), mid_rgb=(255, 190, 42), hot_rgb=(255, 58, 18), strength=3.0):
        """Animated glowing gradient airflow stream (cold cyan intake -> golden amber -> hot orange exhaust)
        with scrolling pulse bands along curve UV X!"""
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()

        out = nt.nodes.new("ShaderNodeOutputMaterial")
        mix = nt.nodes.new("ShaderNodeMixShader")
        trp = nt.nodes.new("ShaderNodeBsdfTransparent")
        emi = nt.nodes.new("ShaderNodeEmission")
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        uv = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")

        # Color ramp along stream progress U (0 = intake cyan, 0.55 = golden amber, 0.90 = hot exhaust orange-red)
        cr = ramp.color_ramp
        cr.elements[0].position = 0.08
        cr.elements[0].color = (*srgb_to_lin(cold_rgb), 1.0)
        cr.elements[-1].position = 0.92
        cr.elements[-1].color = (*srgb_to_lin(hot_rgb), 1.0)
        e1 = cr.elements.new(0.55)
        e1.color = (*srgb_to_lin(mid_rgb), 1.0)

        # Animated pulse wave along U: sin(2*pi*(U*3.0 - phase))
        val_phase = nt.nodes.new("ShaderNodeValue")
        val_phase.name = "FlowPhase"
        val_phase.outputs[0].default_value = 0.0

        mul_u = nt.nodes.new("ShaderNodeMath"); mul_u.operation = "MULTIPLY"; mul_u.inputs[1].default_value = 3.2
        sub_p = nt.nodes.new("ShaderNodeMath"); sub_p.operation = "SUBTRACT"
        mul_2pi = nt.nodes.new("ShaderNodeMath"); mul_2pi.operation = "MULTIPLY"; mul_2pi.inputs[1].default_value = 2.0 * math.pi
        sin_n = nt.nodes.new("ShaderNodeMath"); sin_n.operation = "SINE"
        map_r = nt.nodes.new("ShaderNodeMapRange")
        map_r.inputs["From Min"].default_value = -1.0
        map_r.inputs["From Max"].default_value = 1.0
        map_r.inputs["To Min"].default_value = 0.28
        map_r.inputs["To Max"].default_value = 0.95

        emi.inputs["Strength"].default_value = strength

        nt.links.new(uv.outputs["UV"], sep.inputs["Vector"])
        nt.links.new(sep.outputs["X"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], emi.inputs["Color"])

        nt.links.new(sep.outputs["X"], mul_u.inputs[0])
        nt.links.new(mul_u.outputs[0], sub_p.inputs[0])
        nt.links.new(val_phase.outputs[0], sub_p.inputs[1])
        nt.links.new(sub_p.outputs[0], mul_2pi.inputs[0])
        nt.links.new(mul_2pi.outputs[0], sin_n.inputs[0])
        nt.links.new(sin_n.outputs[0], map_r.inputs["Value"])

        nt.links.new(map_r.outputs["Result"], mix.inputs["Fac"])
        nt.links.new(trp.outputs["BSDF"], mix.inputs[1])
        nt.links.new(emi.outputs["Emission"], mix.inputs[2])
        nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
        return mat, val_phase

    def add_mesh(name, tm, mat, loc=(0, 0, 0)):
        me = bpy.data.meshes.new(name)
        me.from_pydata((tm.vertices * MM).tolist(), [], tm.faces.tolist())
        me.update()
        obj = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(obj)
        obj.data.materials.append(mat)
        obj.location = (loc[0] * MM, loc[1] * MM, loc[2] * MM)
        return obj

    def add_box(name, x0, y0, z0, dx, dy, dz, mat):
        tm = trimesh.creation.box([dx, dy, dz])
        tm.apply_translation([x0 + 0.5 * dx, y0 + 0.5 * dy, z0 + 0.5 * dz])
        return add_mesh(name, tm, mat)

    def add_flow_tube(name, pts_mm, radius_mm, mat):
        cd = bpy.data.curves.new(name, type="CURVE")
        cd.dimensions = "3D"
        cd.resolution_u = 16
        cd.bevel_depth = radius_mm * MM
        cd.bevel_resolution = 5
        sp = cd.splines.new("NURBS")
        sp.points.add(len(pts_mm) - 1)
        for i, pt in enumerate(pts_mm):
            sp.points[i].co = (pt[0] * MM, pt[1] * MM, pt[2] * MM, 1.0)
        sp.use_endpoint_u = True
        sp.order_u = min(3, len(pts_mm))
        obj = bpy.data.objects.new(name, cd)
        bpy.context.scene.collection.objects.link(obj)
        obj.data.materials.append(mat)
        return obj

    def add_light(name, loc, target, energy, size, color=(1.0, 1.0, 1.0)):
        ld = bpy.data.lights.new(name, type="AREA")
        ld.energy = energy; ld.size = size; ld.color = color
        lo = bpy.data.objects.new(name, ld)
        bpy.context.scene.collection.objects.link(lo)
        lo.location = loc
        lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        return lo

    def make_cam(sc, lens=48.0):
        cd = bpy.data.cameras.new("Cam")
        cd.lens = lens
        co = bpy.data.objects.new("Cam", cd)
        sc.collection.objects.link(co)
        sc.camera = co
        return co

    def aim_cam(cam, loc_mm, target_mm, lens=None):
        if lens is not None:
            cam.data.lens = lens
        cam.location = (loc_mm[0] * MM, loc_mm[1] * MM, loc_mm[2] * MM)
        direction = Vector((target_mm[0] * MM, target_mm[1] * MM, target_mm[2] * MM)) - cam.location
        cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

    def add_studio_floor(z_mm=-3.5, dark=False):
        bpy.ops.mesh.primitive_plane_add(size=12.0, location=(0.0, 0.0, z_mm * MM))
        col = (24, 29, 38) if dark else (216, 222, 230)
        bpy.context.active_object.data.materials.append(make_mat("StudioFlr", col, rough=0.82))

    def render_frame(sc, frame_idx: int):
        fp = os.path.join(out_dir, f"frame_{frame_idx:04d}.png")
        if os.path.exists(fp) and os.path.getsize(fp) > 10000:
            return
        sc.render.filepath = fp
        bpy.ops.render.render(write_still=True)

    # Group requested frames by shot (0..3) so we only build each shot's Blender scene ONCE per worker!
    req_frames = list(range(f_start, min(f_end, TOTAL_FRAMES)))
    by_shot = {0: [], 1: [], 2: [], 3: []}
    for f in req_frames:
        by_shot[min(3, f // 240)].append(f)

    # =========================================================================
    # VIDEO 1: DESKTOP STACK TECHNICAL FLYAROUND & THERMAL FLOW
    # =========================================================================
    if video == "desktop":
        # Preload current wrap-around STLs
        q1_b = load_desk_body("1x_solo/DGX_Stack_1x_Monolith_Body.stl", 84.0)
        q1_r = load_desk_fascia("1x_solo/DGX_Stack_1x_Side40PPI_Retainer.stl", -150.4, 84.0)
        q1_f = load_desk_fascia("1x_solo/DGX_Stack_1x_Side40PPI_Bezel.stl", -162.8, 84.0)
        q1_g = load_desk_gate("1x_solo/DGX_Stack_1x_Rear_Cable_Gate.stl", 0.0, 30.0, 14.5)

        q2_b = load_desk_body("2x_duo_stackable/DGX_Stack_2x_Monolith_Body.stl", 144.0)
        q2_r = load_desk_fascia("2x_duo_stackable/DGX_Stack_2x_Side40PPI_Retainer.stl", -150.4, 144.0)
        q2_f = load_desk_fascia("2x_duo_stackable/DGX_Stack_2x_Side40PPI_Bezel.stl", -162.8, 144.0)
        q2_g = load_desk_gate("2x_duo_stackable/DGX_Stack_2x_Rear_Cable_Gate.stl", 0.0, 30.0, 14.5)

        q4_b = load_desk_body("4x_quad/DGX_Stack_4x_Monolith_Body.stl", 246.6)
        q4_r = load_desk_fascia("4x_quad/DGX_Stack_4x_Side40PPI_Retainer.stl", -150.4, 246.6)
        q4_f = load_desk_fascia("4x_quad/DGX_Stack_4x_Side40PPI_Bezel.stl", -162.8, 246.6)
        q4_g = load_desk_gate("4x_quad/DGX_Stack_4x_Rear_Cable_Gate.stl", 0.0, 30.0, 6.2)

        hd_b = load_desk_body("msa2_switch_head/DGX_Stack_MSA2Switch_Monolith_Body.stl", 144.0)
        hd_r = load_desk_fascia("msa2_switch_head/DGX_Stack_MSA2Switch_Side40PPI_Retainer.stl", -150.4, 144.0)
        hd_f = load_desk_fascia("msa2_switch_head/DGX_Stack_MSA2Switch_Side40PPI_Bezel.stl", -162.8, 144.0)
        hd_g = load_desk_gate("msa2_switch_head/DGX_Stack_MSA2Switch_Rear_Gate.stl", -16.5, 32.5, 14.5)
        hd_t = load_desk_tray("msa2_switch_head/DGX_Stack_MSA2Switch_Tray_Insert.stl", -16.5, -70.0, 85.5)

        # --- SHOT 0 (0-10s): 360° Flyaround of 4x Quad + MS-A2/Switch Head-Unit ---
        if by_shot[0]:
            sc = clear_and_setup(dark_mode=False)
            add_studio_floor(-3.3, dark=False)
            m_b = make_mat("ASA_Body", (62, 70, 82), 0.44)
            m_f = make_mat("ASA_Fascia", (40, 46, 56), 0.40)
            m_r = make_mat("ASA_Ret", (26, 142, 126), 0.38)
            m_g = make_mat("ASA_Gate", (76, 86, 100), 0.46)
            m_hw = make_mat("HW_Al", (184, 192, 202), 0.24, 0.78)
            m_a2 = make_mat("HW_A2", (36, 40, 48), 0.34, 0.55)

            # Center stack at XY = (0, 0) by shifting (+32, +88, 0)
            ox, oy = +32.0, +88.0
            add_mesh("Q4B", q4_b, m_b, (ox, oy, 0)); add_mesh("Q4R", q4_r, m_r, (ox, oy, 0))
            add_mesh("Q4F", q4_f, m_f, (ox, oy, 0)); add_mesh("Q4G", q4_g, m_g, (ox, oy, 0))
            for i, zs in enumerate([6.2, 66.7, 127.2, 187.7]):
                add_box(f"SPK{i}", -75+ox, -152+oy, zs, 150, 150, 50.5, m_hw)

            zh = 246.6
            add_mesh("HDB", hd_b, m_b, (ox, oy, zh)); add_mesh("HDR", hd_r, m_r, (ox, oy, zh))
            add_mesh("HDF", hd_f, m_f, (ox, oy, zh)); add_mesh("HDG", hd_g, m_g, (ox, oy, zh))
            add_mesh("HDT", hd_t, m_r, (ox, oy, zh))
            add_box("A2D", -111+ox, -168+oy, zh+14.5, 189, 196, 48, m_a2)
            add_box("SWD", -95.5+ox, -75+oy, zh+88.1, 158, 101, 25, m_hw)

            add_light("K", (-1.15, -1.05, 1.15), (0, 0, 0.20), 58, 1.35)
            add_light("F", (+1.10, +0.90, 0.80), (0, 0, 0.20), 34, 1.25, (0.94, 0.97, 1.0))
            add_light("R", (0.0, +1.2, 0.95), (0, 0, 0.20), 24, 1.10)
            cam = make_cam(sc, lens=42.0)

            for f in by_shot[0]:
                t = (f - 0) / 239.0
                ang = math.radians(-135.0 + 360.0 * t)
                rad = 1180.0 - 50.0 * math.sin(math.pi * t)
                cz = 285.0 + 75.0 * math.sin(2.0 * math.pi * t)
                aim_cam(cam, (rad * math.cos(ang), rad * math.sin(ang), cz), (0.0, 0.0, 195.0))
                render_frame(sc, f)

        # --- SHOT 1 (10-20s): Family Lineup (1x, 2x, 4x) + Animated Head-Unit Interlock & Fascia Seal ---
        if by_shot[1]:
            sc = clear_and_setup(dark_mode=False)
            add_studio_floor(-3.3, dark=False)
            m_b = make_mat("ASA_Body", (62, 70, 82), 0.44)
            m_f = make_mat("ASA_Fascia", (40, 46, 56), 0.40)
            m_r = make_mat("ASA_Ret", (26, 142, 126), 0.38)
            m_g = make_mat("ASA_Gate", (76, 86, 100), 0.46)

            # Place 1x (left, X=-370), 2x (center, X=-30), 4x (right, X=+360) with generous clearance for exploded fascia!
            for tag, b, r, f_m, g, sx in [
                ("M1", q1_b, q1_r, q1_f, q1_g, -370.0),
                ("M2", q2_b, q2_r, q2_f, q2_g,  -30.0),
            ]:
                add_mesh(f"{tag}B", b, m_b, (sx+32, 88, 0))
                add_mesh(f"{tag}R", r, m_r, (sx+32, 88, 0))
                add_mesh(f"{tag}F", f_m, m_f, (sx+32, 88, 0))
                add_mesh(f"{tag}G", g, m_g, (sx+32, 88, 0))

            # Animated 4x + MS-A2 Head-Unit & exploded Retainer/Bezel sealing on right (X=+360)
            sx4 = +360.0
            add_mesh("M4B", q4_b, m_b, (sx4+32, 88, 0))
            add_mesh("M4G", q4_g, m_g, (sx4+32, 88, 0))
            o4_r = add_mesh("M4R", q4_r, m_r, (sx4+32, 88, 0))
            o4_f = add_mesh("M4F", q4_f, m_f, (sx4+32, 88, 0))

            oh_b = add_mesh("HDB", hd_b, m_b, (sx4+32, 88, 246.6))
            oh_r = add_mesh("HDR", hd_r, m_r, (sx4+32, 88, 246.6))
            oh_f = add_mesh("HDF", hd_f, m_f, (sx4+32, 88, 246.6))
            oh_g = add_mesh("HDG", hd_g, m_g, (sx4+32, 88, 246.6))

            add_light("K", (-1.3, -1.2, 1.35), (0, 0, 0.18), 68, 1.45)
            add_light("F", (+1.2, +0.9, 0.85), (0, 0, 0.18), 36, 1.35, (0.94, 0.97, 1.0))
            cam = make_cam(sc, lens=40.0)

            for f in by_shot[1]:
                t = (f - 240) / 239.0
                # First half (t=0..0.58): fascia & head-unit slide smoothly into locked flush position!
                k_exp = 1.0 - smoothstep((t - 0.10) / 0.52)
                dx_ret = -44.0 * k_exp
                dx_bez = -88.0 * k_exp
                dz_hd  = +58.0 * k_exp

                o4_r.location.x = (sx4 + 32 + dx_ret) * MM
                o4_f.location.x = (sx4 + 32 + dx_bez) * MM
                for oh in (oh_b, oh_r, oh_f, oh_g):
                    oh.location.z = (246.6 + dz_hd) * MM

                ang = math.radians(-122.0 + 54.0 * smoothstep(t))
                rad = 1520.0 - 140.0 * smoothstep(t)
                aim_cam(cam, (rad * math.cos(ang), rad * math.sin(ang), 410.0 + 40.0 * t), (15.0 + 55.0 * t, 0.0, 185.0))
                render_frame(sc, f)

        # --- SHOT 2 (20-30s): 4x Quad Thermal & Airflow Cutaway (560 W, 81.0 CFM, 73.0°C) ---
        if by_shot[2]:
            sc = clear_and_setup(dark_mode=True)
            add_studio_floor(-3.3, dark=True)
            m_shell = make_mat("ShellGlass", (82, 96, 114), rough=0.36, alpha=0.34)
            m_solid = make_mat("ShellSolid", (54, 62, 74), rough=0.45)
            m_gate  = make_mat("GateDark", (68, 78, 92), rough=0.44)
            m_flow, flow_phase = make_airflow_ribbon_mat("Air4x", strength=3.0)

            # Glowing silicon-heated GB10 chassis materials (warm up smoothly over 0 -> 120 min!)
            m_spks = [make_mat(f"SpkTherm{i}", (175, 185, 198), rough=0.30, metal=0.65,
                               emit_rgb=(255, 130, 42), emit_str=0.2) for i in range(4)]

            ox, oy = +32.0, +88.0
            # Show body semi-translucent so all 4 glowing Sparks, turning vanes & 3D airflow ribbons shine through!
            add_mesh("Q4B", q4_b, m_shell, (ox, oy, 0))
            add_mesh("Q4F", q4_f, m_solid, (ox, oy, 0))
            add_mesh("Q4G", q4_g, m_gate,  (ox, oy, 0))

            bay_zs = [6.2, 66.7, 127.2, 187.7]
            for i, zs in enumerate(bay_zs):
                add_box(f"SPK{i}", -75+ox, -152+oy, zs, 150, 150, 50.5, m_spks[i])
                # 3 glowing 3D airflow streamlines per bay: Side intake -> Front turning vanes -> Under/Over chassis -> Rear exhaust!
                for k, x_lane in enumerate([-45.0, 0.0, +45.0]):
                    z_air = zs - 1.5 if k == 1 else (zs + 52.8 if k == 2 else zs + 24.0)
                    pts = [
                        (-185+ox, -135+oy + 18*(k-1), zs + 26.0),
                        (-125+ox, -162+oy + 8*k,      zs + 24.0),
                        (-92+ox,  -185+oy,            z_air),
                        (x_lane+ox, -172+oy,          z_air),
                        (x_lane+ox, -80+oy,           z_air),
                        (x_lane+ox, +18+oy,           zs + 42.0),
                        (x_lane+ox, +85+oy,           zs + 48.0),
                    ]
                    add_flow_tube(f"Flow_{i}_{k}", pts, 3.0, m_flow)

            add_light("K", (-0.8, -0.9, 0.85), (0, 0, 0.13), 48, 0.85, (0.90, 0.95, 1.0))
            add_light("R", (+0.8, +0.8, 0.55), (0, 0, 0.13), 26, 0.80, (1.0, 0.92, 0.84))
            cam = make_cam(sc, lens=48.0)

            for f in by_shot[2]:
                t = (f - 480) / 239.0
                flow_phase.outputs[0].default_value = t * 5.0
                # Animate thermal glow warming from 24°C -> 73.0°C across the soak
                warm = 1.0 - math.exp(-t * 3.5)
                for i, ms in enumerate(m_spks):
                    bsdf = ms.node_tree.nodes.get("Principled BSDF")
                    bsdf.inputs["Emission Strength"].default_value = 0.08 + (1.15 + 0.12 * i) * warm
                ang = math.radians(-145.0 + 185.0 * t)
                rad = 680.0
                aim_cam(cam, (rad * math.cos(ang), rad * math.sin(ang), 195.0 + 55.0 * math.sin(math.pi * t)), (0.0, 0.0, 128.0))
                render_frame(sc, f)

        # --- SHOT 3 (30-40s): MS-A2 + Switch/NIC Head-Unit Cutaway Thermal Flow (175 W, 68.4 CFM, 64.4°C) ---
        if by_shot[3]:
            sc = clear_and_setup(dark_mode=True)
            add_studio_floor(-3.3, dark=True)
            m_shell = make_mat("ShellGlass2", (82, 96, 114), rough=0.36, alpha=0.34)
            m_solid = make_mat("ShellSolid2", (54, 62, 74), rough=0.45)
            m_teal  = make_mat("TrayTeal", (26, 148, 132), rough=0.40)
            m_a2    = make_mat("MSA2Therm", (44, 50, 60), rough=0.34, metal=0.55, emit_rgb=(255, 115, 36), emit_str=0.95)
            m_sw    = make_mat("SWTherm", (170, 180, 192), rough=0.28, metal=0.72, emit_rgb=(64, 210, 190), emit_str=0.35)
            m_flow, flow_phase = make_airflow_ribbon_mat("AirHead", strength=3.0)

            ox, oy = +32.0, +88.0
            add_mesh("HDB", hd_b, m_shell, (ox, oy, 0))
            add_mesh("HDF", hd_f, m_solid, (ox, oy, 0))
            add_mesh("HDG", hd_g, m_solid, (ox, oy, 0))
            add_mesh("HDT", hd_t, m_teal,  (ox, oy, 0))
            add_box("A2D", -111+ox, -168+oy, 14.5, 189, 196, 48, m_a2)
            add_box("SWD", -95.5+ox, -75+oy, 88.1, 158, 101, 25, m_sw)

            # Airflow streams through lower MS-A2 dual plenums (top CPU + bottom PCIe/NVMe) & upper Switch bay!
            for idx_z, z_air in enumerate([9.5, 68.0, 96.0, 126.0]):
                for k, x_lane in enumerate([-72.0, -16.5, +42.0]):
                    pts = [
                        (-185+ox, -130+oy + 18*(k-1), 72.0 + 18*(idx_z-1.5)),
                        (-130+ox, -172+oy + 6*k,      z_air),
                        (x_lane+ox, -184+oy,          z_air),
                        (x_lane+ox, -80+oy,           z_air),
                        (x_lane+ox, +25+oy,           z_air),
                        (x_lane+ox, +95+oy,           z_air + 6.0),
                    ]
                    add_flow_tube(f"HFlow_{idx_z}_{k}", pts, 2.8, m_flow)

            add_light("K", (-0.8, -0.8, 0.75), (0, 0, 0.08), 46, 0.85, (0.90, 0.95, 1.0))
            add_light("R", (+0.8, +0.8, 0.55), (0, 0, 0.08), 26, 0.80, (1.0, 0.92, 0.84))
            cam = make_cam(sc, lens=48.0)

            for f in by_shot[3]:
                t = (f - 720) / 239.0
                flow_phase.outputs[0].default_value = t * 5.0
                ang = math.radians(-140.0 + 190.0 * t)
                rad = 560.0
                aim_cam(cam, (rad * math.cos(ang), rad * math.sin(ang), 155.0 + 40.0 * math.sin(math.pi * t)), (0.0, 0.0, 74.0))
                render_frame(sc, f)

    # =========================================================================
    # VIDEO 2: 12U RACK TOWER TECHNICAL FLYAROUND & THERMAL FLOW
    # =========================================================================
    elif video == "tower":
        t_gb_b  = load_tower_asm("GB10_Airflow_Case_Body_x4.stl")
        t_gb_l  = load_tower_asm("GB10_Airflow_Case_Rear_LockBar_x4.stl")
        t_a2_b  = load_tower_asm("MSA2_Airflow_Case_Body_x1.stl")
        t_a2_l  = load_tower_asm("MSA2_Airflow_Case_Rear_LockBar_x1.stl")
        t_fp    = load_tower_asm("SHARED_Front_Fan_LockPlate_LinearSlots_x5.stl")
        t_bf_b  = load_tower_asm("OPTIONAL_Front_Plate_BehindFan_Base_x5.stl")
        t_bf_c  = load_tower_asm("OPTIONAL_Front_Plate_BehindFan_Collar_x5.stl")
        t_cage  = trimesh.load(os.path.join(TOWER_ASM, "OPTIONAL_BehindFan_40PPI_Foam_Cage_x10.stl"), force="mesh").copy()
        t_brk_l = load_tower_asm("OPTIONAL_SHARED_Rear_Rail_Bracket_Left.stl")
        t_brk_r = load_tower_asm("OPTIONAL_SHARED_Rear_Rail_Bracket_Right.stl")
        t_sg    = load_tower_asm("ROUTER_TL-SG108_1U_RackMount_x1.stl")
        # NA-FC1 STL is pre-oriented flat on Z=0 with ears at Y in [-45.8, -1.9] and loose clip at Y > 0;
        # crop faceplate (Y <= 0) and rotate +90° around X so it mounts flush on the top 1U front rail!
        _fc_raw = trimesh.load(os.path.join(TOWER_ASM, "FAN_CONTROLLER_Noctua_NA-FC1_1U_RackMount_x1.stl"), force="mesh").copy()
        _fc_mask = _fc_raw.triangles_center[:, 1] <= 0.0
        t_fc = trimesh.Trimesh(vertices=_fc_raw.vertices.copy(), faces=_fc_raw.faces[_fc_mask].copy(), process=False)
        _v = t_fc.vertices
        t_fc.vertices = np.column_stack([_v[:, 0], _v[:, 2] - 108.0, _v[:, 1] - (-45.8)])

        def build_full_12u_rack(sc, translucent=False):
            m_body = make_mat("TBody", (60, 68, 80), 0.44, alpha=0.35 if translucent else 1.0)
            m_fp   = make_mat("TPlate", (42, 48, 58), 0.40)
            m_lock = make_mat("TLock", (76, 86, 100), 0.46)
            m_rail = make_mat("TRail", (168, 176, 188), 0.28, 0.85)
            m_hw   = make_mat("THW", (184, 192, 202), 0.24, 0.78,
                              emit_rgb=(255, 130, 42) if translucent else None,
                              emit_str=0.85 if translucent else 0.0)
            m_a2   = make_mat("TA2", (38, 42, 50), 0.34, 0.55,
                              emit_rgb=(255, 115, 36) if translucent else None,
                              emit_str=0.85 if translucent else 0.0)

            # 4x aluminum 12U vertical rack posts (DeskPi RackMate T2: 254 mm outer, 533 mm tall!)
            for px in (-121.0, +115.0):
                for py in (-112.0, +126.0):
                    add_box(f"Post_{px}_{py}", px, py, 0.0, 8.0, 8.0, 536.0, m_rail)
            # Top & bottom cross-frames
            for pz in (0.0, 528.0):
                add_box(f"CF_F_{pz}", -127, -112, pz, 254, 12, 8, m_rail)
                add_box(f"CF_R_{pz}", -127, +122, pz, 254, 12, 8, m_rail)
                add_box(f"CF_L_{pz}", -127, -112, pz, 12, 246, 8, m_rail)
                add_box(f"CF_Rt_{pz}", +115, -112, pz, 12, 246, 8, m_rail)

            # Bay stack (bottom to top, 44.45 mm/U):
            # 0-2U: MS-A2 (Z=4), 2-10U: 4x GB10 (Z=93, 182, 271, 360), 10-11U: SG108 (Z=449), 11-12U: NA-FC1 (Z=493)
            z_a2 = 6.0
            add_mesh("A2B", t_a2_b, m_body, (0, 0, z_a2))
            add_mesh("A2L", t_a2_l, m_lock, (0, 0, z_a2))
            add_mesh("A2F", t_fp,   m_fp,   (0, 0, z_a2))
            add_box("A2HW", -94.5, 42.5-108, z_a2+19.5, 189, 196, 48, m_a2)

            gb_zs = [95.0, 184.0, 273.0, 362.0]
            for i, zg in enumerate(gb_zs):
                add_mesh(f"GBB{i}", t_gb_b, m_body, (0, 0, zg))
                add_mesh(f"GBL{i}", t_gb_l, m_lock, (0, 0, zg))
                add_mesh(f"GBF{i}", t_fp,   m_fp,   (0, 0, zg))
                add_mesh(f"BRKL{i}", t_brk_l, m_lock, (0, 0, zg))
                add_mesh(f"BRKR{i}", t_brk_r, m_lock, (0, 0, zg))
                add_box(f"GBHW{i}", -75.0, 48.5-108, zg+15.5, 150, 150, 50.5, m_hw)

            add_mesh("SG108", t_sg, m_fp, (0, 0, 451.0))
            add_mesh("NAFC1", t_fc, m_fp, (0, 0, 495.5))
            return gb_zs, z_a2

        # --- SHOT 0 (0-10s): 360° Flyaround of Complete 12U Rack Cluster ---
        if by_shot[0]:
            sc = clear_and_setup(dark_mode=False)
            add_studio_floor(-1.0, dark=False)
            build_full_12u_rack(sc, translucent=False)
            add_light("K", (-1.2, -1.2, 1.35), (0, 0, 0.27), 62, 1.40)
            add_light("F", (+1.2, +1.0, 0.95), (0, 0, 0.27), 36, 1.30, (0.94, 0.97, 1.0))
            add_light("R", (0.0, +1.3, 1.05), (0, 0, 0.27), 24, 1.10)
            cam = make_cam(sc, lens=42.0)

            for f in by_shot[0]:
                t = (f - 0) / 239.0
                ang = math.radians(-125.0 + 360.0 * t)
                rad = 1480.0 - 60.0 * math.sin(math.pi * t)
                cz = 360.0 + 75.0 * math.sin(2.0 * math.pi * t)
                aim_cam(cam, (rad * math.cos(ang), rad * math.sin(ang), cz), (0.0, 0.0, 268.0))
                render_frame(sc, f)

        # --- SHOT 1 (10-20s): Animated Exploded 2U GB10 Shroud + 40 PPI Filter & Rear LockBar ---
        if by_shot[1]:
            sc = clear_and_setup(dark_mode=False)
            add_studio_floor(-1.0, dark=False)
            m_body = make_mat("EBody", (60, 68, 80), 0.44)
            m_fp   = make_mat("EPlate", (42, 48, 58), 0.40)
            m_teal = make_mat("EFilter", (24, 148, 132), 0.38)
            m_lock = make_mat("ELock", (76, 86, 100), 0.46)
            m_hw   = make_mat("EHW", (184, 192, 202), 0.24, 0.78)

            add_mesh("GBB", t_gb_b, m_body)
            o_base = add_mesh("BFB", t_bf_b, m_fp)
            o_col  = add_mesh("BFC", t_bf_c, m_teal)
            o_cL   = add_mesh("CGL", t_cage, m_teal, (85.5-127, 21.0-108, 44.0))
            o_cR   = add_mesh("CGR", t_cage, m_teal, (168.5-127, 21.0-108, 44.0))
            o_lock = add_mesh("GBL", t_gb_l, m_lock)
            o_hw   = add_box("GBHW", -75.0, 48.5-108, 15.5, 150, 150, 50.5, m_hw)

            add_light("K", (-0.95, -0.95, 0.85), (0, 0, 0.044), 48, 1.15)
            add_light("F", (+0.95, +0.80, 0.65), (0, 0, 0.044), 28, 1.10, (0.94, 0.97, 1.0))
            cam = make_cam(sc, lens=45.0)

            for f in by_shot[1]:
                t = (f - 240) / 239.0
                # Explode out smoothly then snap back into locked assembly!
                k = math.sin(math.pi * smoothstep(t))
                o_col.location.y  = (-95.0 * k) * MM
                o_base.location.y = (-45.0 * k) * MM
                o_cL.location.y   = (21.0 - 108.0 - 25.0 * k) * MM
                o_cR.location.y   = (21.0 - 108.0 - 25.0 * k) * MM
                o_lock.location.y = (+80.0 * k) * MM
                o_hw.location.y   = (+35.0 * k) * MM

                ang = math.radians(-135.0 + 170.0 * t)
                rad = 640.0 + 70.0 * k
                aim_cam(cam, (rad * math.cos(ang), rad * math.sin(ang), 205.0), (0.0, 0.0, 44.0))
                render_frame(sc, f)

        # --- SHOT 2 (20-30s): 2U GB10 Shroud 120-min Thermal Soak & 3D Co-Flow Cutaway (61.0°C) ---
        if by_shot[2]:
            sc = clear_and_setup(dark_mode=True)
            add_studio_floor(-1.0, dark=True)
            m_shell = make_mat("TGlass", (82, 96, 114), rough=0.36, alpha=0.32)
            m_fp    = make_mat("TFP", (46, 54, 66), rough=0.42)
            m_hw    = make_mat("GBTherm", (175, 185, 198), rough=0.28, metal=0.68, emit_rgb=(255, 128, 40), emit_str=0.2)
            m_flow, flow_phase = make_airflow_ribbon_mat("AirGB", strength=3.1)

            add_mesh("GBB", t_gb_b, m_shell)
            add_mesh("FP",  t_fp,   m_fp)
            add_mesh("GBL", t_gb_l, m_fp)
            add_box("GBHW", -75.0, 48.5-108, 15.5, 150, 150, 50.5, m_hw)

            # Dual 80mm intake -> under-floor chevron plenum + over-ceiling diamond tubercle plenum -> rear diffuser!
            for fx in (-41.5, +41.5):
                for z_air in (8.5, 42.0, 72.5):
                    x_mid = fx * (1.2 if z_air == 42.0 else 0.85)
                    pts = [
                        (fx,    -158.0, 44.0 + 0.35*(z_air - 44.0)),
                        (fx,    -92.0,  z_air),
                        (x_mid, -25.0,  z_air),
                        (x_mid, +55.0,  z_air),
                        (fx,    +108.0, 44.0 + 0.55*(z_air - 44.0)),
                        (fx,    +165.0, 44.0 + 0.65*(z_air - 44.0)),
                    ]
                    add_flow_tube(f"GBF_{fx}_{z_air}", pts, 3.0, m_flow)

            add_light("K", (-0.8, -0.8, 0.70), (0, 0, 0.044), 44, 0.80, (0.90, 0.95, 1.0))
            add_light("R", (+0.8, +0.8, 0.50), (0, 0, 0.044), 24, 0.75, (1.0, 0.92, 0.84))
            cam = make_cam(sc, lens=50.0)

            for f in by_shot[2]:
                t = (f - 480) / 239.0
                flow_phase.outputs[0].default_value = t * 5.5
                warm = 1.0 - math.exp(-t * 3.5)
                m_hw.node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"].default_value = 0.08 + 1.15 * warm
                ang = math.radians(-145.0 + 185.0 * t)
                rad = 520.0
                aim_cam(cam, (rad * math.cos(ang), rad * math.sin(ang), 165.0 + 35.0 * math.sin(math.pi * t)), (0.0, 0.0, 44.0))
                render_frame(sc, f)

        # --- SHOT 3 (30-40s): Full 12U Synchronized 750.1 W Co-Flow Pullback (MS-A2 + 4x GB10) ---
        if by_shot[3]:
            sc = clear_and_setup(dark_mode=True)
            add_studio_floor(-1.0, dark=True)
            gb_zs, z_a2 = build_full_12u_rack(sc, translucent=True)
            m_flow, flow_phase = make_airflow_ribbon_mat("Air12U", strength=3.0)

            for bi, zb in enumerate([z_a2] + gb_zs):
                for fx in (-41.5, +41.5):
                    for dz in (12.0, 72.0):
                        pts = [
                            (fx, -168.0, zb + dz + (12.0 if dz < 44 else -12.0)),
                            (fx, -110.0, zb + dz),
                            (fx, +10.0,  zb + dz),
                            (fx, +105.0, zb + 0.5*(44.0 + dz)),
                            (fx, +172.0, zb + 0.5*(44.0 + dz) + 6.0),
                        ]
                        add_flow_tube(f"T12F_{bi}_{fx}_{dz}", pts, 2.6, m_flow)

            add_light("K", (-1.1, -1.0, 1.15), (0, 0, 0.27), 55, 1.15, (0.90, 0.95, 1.0))
            add_light("R", (+1.1, +1.0, 0.85), (0, 0, 0.27), 32, 1.10, (1.0, 0.92, 0.84))
            cam = make_cam(sc, lens=42.0)

            for f in by_shot[3]:
                t = (f - 720) / 239.0
                flow_phase.outputs[0].default_value = t * 5.5
                # Start close on bottom MS-A2 dual-plenum shroud, smoothly pull back to show full 12U tower!
                k = smoothstep(t)
                ang = math.radians(-138.0 + 160.0 * t)
                rad = 700.0 + 840.0 * k
                cz = 140.0 + 250.0 * k
                tz = 85.0 + 185.0 * k
                aim_cam(cam, (rad * math.cos(ang), rad * math.sin(ang), cz), (0.0, 0.0, tz))
                render_frame(sc, f)

    print(f"[RENDER DONE] video={video} frames={f_start}..{f_end} ({len(req_frames)} frames)")


# =============================================================================
# STAGE 2: CLEAN TECHNICAL HUD COMPOSITING & H.264 ENCODING (runs locally)
# =============================================================================

def run_encode_stage(video: str):
    from PIL import Image, ImageDraw, ImageFont

    ci_rep = json.loads(open(os.path.join(REPO, "ci_report.json")).read())
    phys_by_id = {e["enclosure_id"]: e for e in ci_rep["physics"]["enclosures"]}
    sha_short = ci_rep["report_sha256"][:12]

    def load_font(name, size):
        for path in [
            os.path.join(FONTS_DIR, name),
            f"/usr/share/fonts/truetype/liberation/{name}",
            f"/usr/share/fonts/TTF/{name}",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if "Bold" in name else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]:
            if os.path.exists(path):
                return ImageFont.truetype(path, size)
        return ImageFont.load_default()

    f_hdr  = load_font("LiberationSans-Bold.ttf", 24)
    f_sub  = load_font("LiberationSans-Regular.ttf", 16)
    f_mono = load_font("LiberationSans-Bold.ttf", 16)
    f_sm   = load_font("LiberationSans-Regular.ttf", 14)

    raw_dir = os.path.join(BUILD_DIR, video, "raw_frames")
    hud_dir = os.path.join(BUILD_DIR, video, "hud_frames")
    os.makedirs(hud_dir, exist_ok=True)

    p4  = phys_by_id["4x_quad"]
    p2  = phys_by_id["2x_duo_stackable"]
    ph  = phys_by_id["msa2_switch_head"]
    pgb = phys_by_id["tower_gb10"]
    pa2 = phys_by_id["tower_msa2"]

    for f in range(TOTAL_FRAMES):
        shot = min(3, f // 240)
        t_shot = (f % 240) / 239.0
        img = Image.open(os.path.join(raw_dir, f"frame_{f:04d}.png")).convert("RGBA")
        ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
        dr = ImageDraw.Draw(ov)

        dark = (shot >= 2)
        bg_bar = (15, 23, 42, 215) if dark else (255, 255, 255, 226)
        bd_bar = (71, 85, 105, 220) if dark else (203, 213, 225, 235)
        fg_pri = (248, 250, 252, 255) if dark else (15, 23, 42, 255)
        fg_sec = (148, 163, 184, 255) if dark else (71, 85, 105, 255)
        fg_acc = (56, 189, 248, 255) if dark else (15, 118, 110, 255)

        if video == "desktop":
            titles = [
                ("DGX STACK DESKTOP — UNIFIED LOUVERED MONOLITH", "4× GB10 Quad (560 W) + MS-A2 & Switch/NIC Head-Unit (175 W) · 232 × 236 × 390.6 mm · Zero-Support FDM"),
                ("MODULAR INTERLOCK & FULL-LENGTH FASCIA SEAL", "1× / 2× / 4× / MS-A2+Switch · 45° Pyramidal Feet · 236 mm Louvered Fascia Seals 45° V-Arch Airtightly"),
                ("3D CHT THERMAL SOAK & AIRFLOW — 4× QUAD (560 W)", "2× Phanteks T30 @ 75% PWM · 4× Curved Turning Vanes · 45° Floor Chevrons · 24 °C Ambient (Unvalidated Sim)"),
                ("MS-A2 + SWITCH/NIC TOP HEAD-UNIT — 3D THERMAL FLOW", "Minisforum MS-A2 w/ PCIe NIC (150 W) + Desktop Switch (25 W) · 1× NF-A14x25 G2 @ 75% PWM (Unvalidated Sim)"),
            ]
            if shot == 0:
                tele = [
                    "FOOTPRINT:  232 × 236 mm (fits 250 mm bed)",
                    "STACK:      4× GB10 + MS-A2 + Switch (735 W)",
                    "STLs CI:    17/17 PASS (0.20 mm, 0 islands)",
                    "PARTNERS:   9/9 OEM GB10 SKUs (0 SAT hits)",
                ]
            elif shot == 1:
                tele = [
                    "INTERLOCK:  4× 45° Pyramidal Feet (0.00 mm³)",
                    "SIDE SEAL:  236 mm Louvered Bezel + Retainer",
                    "WRAP LINES: 7.2 mm 40° V-grooves (L/F/R)",
                    "OVERHANG:   0.00 cm² Fascia · 0.08 cm² Body",
                ]
            elif shot == 2:
                soak_min = int(round(120.0 * t_shot))
                t_now = 24.0 + (p4["thermal_test"]["peak_die_c"] - 24.0) * (1.0 - math.exp(-soak_min / 24.0))
                t_bare = min(85.0, 24.0 + 79.0 * (1.0 - math.exp(-soak_min / 16.5)))
                tele = [
                    f"SOAK TIME:  {soak_min:3d} / 120 min  (24.0 °C ambient)",
                    f"4× QUAD:    {t_now:4.1f} °C  ({p4['airflow_test']['intake_cfm']:.1f} CFM · +40PPI: {p4['thermal_test']['peak_die_40ppi_clean_c']:.1f}°C)",
                    f"2× STACK:   {p2['thermal_test']['peak_die_c']:4.1f} °C  ({p2['airflow_test']['intake_cfm']:.1f} CFM · +40PPI: {p2['thermal_test']['peak_die_40ppi_clean_c']:.1f}°C)",
                    f"BARE STACK: {t_bare:4.1f} °C  (throttles @ 85 °C)",
                ]
            else:
                tele = [
                    f"MS-A2 DIE:  {ph['thermal_test']['peak_die_c']:.1f} °C bare · {ph['thermal_test']['peak_die_40ppi_clean_c']:.1f} °C +40PPI",
                    f"AIRFLOW:    {ph['airflow_test']['intake_cfm']:.1f} CFM bare · {ph['airflow_test']['filter_40ppi_clean_cfm']:.1f} CFM +40PPI",
                    f"WATER BFS:  {ph['water_test']['channel_continuity_pct']:.1f}% continuity · 0% throttle",
                    f"CI DIGEST:  dgx-ci SHA-256 {sha_short} · dgxtower.com",
                ]
        else:
            titles = [
                ("DGX TOWER 12U — 10-INCH RACK CLUSTER (750.1 W)", "4× GB10 Shrouds + MS-A2 Shroud + 1U TL-SG108 + 1U NA-FC1 · DeskPi RackMate T2 · Zero-Support FDM"),
                ("2U GB10 SHROUD & 40 PPI DUST FILTER ASSEMBLY", "210 mm Bay Depth (Clears 151 mm MSI & 54.5 mm HP) · 2-Piece Behind-Fan 40 PPI Filter · Open Rear LockBar"),
                ("120-MIN 750.1 W THERMAL SOAK — 2U GB10 SHROUD", "2× ARCTIC P8 @ 75% PWM · 45° Floor Chevrons & Ceiling Diamond Tubercles · 24 °C Ambient (Unvalidated Sim)"),
                ("DUAL-PLENUM MS-A2 SHROUD & FULL 12U CO-FLOW", "42° Center Splitter (CPU + PCIe/NVMe Plenums) · 10× ARCTIC P8 Synchronized Front-to-Rear Co-Flow (Sim)"),
            ]
            if shot == 0:
                tele = [
                    "RACK SPEC:  12U 10-inch EIA (DeskPi RackMate T2)",
                    "PAYLOAD:    4× GB10 + MS-A2 + Switch (750.1 W)",
                    "STLs CI:    13/13 PASS (0.20 mm, 0 islands)",
                    "PARTNERS:   9/9 OEM GB10 SKUs (0 SAT hits)",
                ]
            elif shot == 1:
                tele = [
                    "GB10 BAY:   152.0 × 152.5 × 56.5 mm clearance",
                    "FILTER:     40 PPI × 9.4 mm washable PU foam",
                    "LOCKBAR:    0% port blockage · 45° diamond truss",
                    "COLLISIONS: 43/43 Boolean checks = 0.0000 mm³",
                ]
            elif shot == 2:
                soak_min = int(round(120.0 * t_shot))
                t_sh = 24.0 + (pgb["thermal_test"]["peak_die_c"] - 24.0) * (1.0 - math.exp(-soak_min / 22.0))
                t_br = min(85.0, 24.0 + 79.0 * (1.0 - math.exp(-soak_min / 16.5)))
                tele = [
                    f"SOAK TIME:  {soak_min:3d} / 120 min  (750.1 W cluster)",
                    f"SHROUDED:   {t_sh:4.1f} °C  ({pgb['airflow_test']['intake_cfm']:.1f} CFM · +40PPI: {pgb['thermal_test']['peak_die_40ppi_clean_c']:.1f}°C)",
                    f"BARE RACK:  {t_br:4.1f} °C  (throttles @ 24m -> 70.2%)",
                    f"WATER BFS:  {pgb['water_test']['channel_continuity_pct']:.1f}% continuity · 0% throttle",
                ]
            else:
                tele = [
                    f"MS-A2 BAY:  {pa2['thermal_test']['peak_die_c']:.1f} °C bare · {pa2['thermal_test']['peak_die_40ppi_clean_c']:.1f} °C +40PPI",
                    f"GB10 BAYS:  {pgb['thermal_test']['peak_die_c']:.1f} °C bare · {pgb['thermal_test']['peak_die_40ppi_clean_c']:.1f} °C +40PPI",
                    f"AIRFLOW:    {pa2['airflow_test']['intake_cfm']:.1f} / {pgb['airflow_test']['intake_cfm']:.1f} CFM per 2U bay",
                    f"CI DIGEST:  dgx-ci SHA-256 {sha_short} · dgxtower.com",
                ]

        # Top-left clean technical header card
        hdr_t, hdr_s = titles[shot]
        dr.rounded_rectangle([28, 24, 1020, 96], radius=8, fill=bg_bar, outline=bd_bar, width=2)
        dr.text((46, 34), hdr_t, fill=fg_pri, font=f_hdr)
        dr.text((46, 66), hdr_s, fill=fg_sec, font=f_sub)

        # Bottom-right crisp telemetry box
        bx0, by0, bx1, by1 = 1345, 926, 1892, 1052
        dr.rounded_rectangle([bx0, by0, bx1, by1], radius=8, fill=bg_bar, outline=bd_bar, width=2)
        for i, ln in enumerate(tele):
            dr.text((bx0 + 16, by0 + 14 + i * 26), ln, fill=fg_acc if i == 1 else fg_pri, font=f_mono if i <= 1 else f_sm)

        # Subtle bottom-left progress + simulation disclaimer
        dr.rounded_rectangle([28, 1018, 565, 1052], radius=6, fill=bg_bar, outline=bd_bar, width=1)
        sec_now = f / FPS
        dr.text((42, 1026), f"Shot {shot+1}/4  ·  {sec_now:04.1f}s / 40.0s  ·  3D CHT Simulation (Unvalidated Physically)", fill=fg_sec, font=f_sm)

        comp = Image.alpha_composite(img, ov).convert("RGB")
        comp.save(os.path.join(hud_dir, f"frame_{f:04d}.png"), "PNG", compress_level=1)

    out_mp4 = (
        os.path.join(REPO, "desktop_stack", "media", "videos", "dgx_stack_launch_1080p.mp4")
        if video == "desktop"
        else os.path.join(REPO, "tower", "media", "videos", "dgxtower_launch_1080p.mp4")
    )
    cmd = [
        "ffmpeg", "-y", "-framerate", str(FPS),
        "-i", os.path.join(hud_dir, "frame_%04d.png"),
        "-c:v", "libx264", "-preset", "slow", "-crf", "18",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        out_mp4,
    ]
    subprocess.run(cmd, check=True)
    sz_mb = os.path.getsize(out_mp4) / (1024.0 * 1024.0)
    print(f"[ENCODE DONE] {out_mp4} ({sz_mb:.2f} MB, {TOTAL_FRAMES} frames @ {FPS}fps)")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["render", "encode"], required=True)
    ap.add_argument("--video", choices=["desktop", "tower"], required=True)
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--end", type=int, default=TOTAL_FRAMES)
    ap.add_argument("--samples", type=int, default=24)
    args = ap.parse_args(argv)
    if args.stage == "render":
        run_render_stage(args.video, args.start, args.end, args.samples)
    else:
        run_encode_stage(args.video)


if __name__ == "__main__":
    main()
