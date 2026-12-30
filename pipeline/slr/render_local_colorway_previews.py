#!/usr/bin/env python3
"""
QUICK LOCAL-PRINTABLE COLORWAY PREVIEWS (Gray ASA + Orange PETG / PETG-CF)
Pure native Blender 5.0 + stdlib (zero PIL / numpy / trimesh).
Renders 4 assembled Quad colorway candidates (`HERO_A..HERO_D`) at 2048x1365 across spark-1..4.
"""
import argparse
import math
import os
import struct
import sys
import bpy
from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
ROOT = os.path.abspath(os.path.join(REPO, ".."))
QUAD_DIR = os.path.join(REPO, "desktop_stack", "stls", "quad")
OUT_DIR = os.path.join(ROOT, "video_pipeline", "renders", "local_colorway_previews")
MM = 0.001

PLATES = {
    "HERO_A": "HERO_A_gray_asa_body_orange_petg_bezel.jpg",
    "HERO_B": "HERO_B_gray_asa_body_petgcf_bezel_orange_seam.jpg",
    "HERO_C": "HERO_C_light_gray_asa_orange_petg_bezel_cf_accent.jpg",
    "HERO_D": "HERO_D_dark_gray_asa_orange_petg_seam_petgcf_bezel.jpg",
}


def load_stl(path, mode, x_ref, y_ref, z_ref):
    with open(path, "rb") as f:
        f.read(80)
        n = struct.unpack("<I", f.read(4))[0]
        raw = f.read(n * 50)
    tris = []
    min_x = min_y = min_z = 1e30
    max_x = max_y = max_z = -1e30
    for rec in struct.iter_unpack("<12fH", raw):
        tri = []
        for k in (3, 6, 9):
            vx, vy, vz = rec[k], rec[k + 1], rec[k + 2]
            if mode == "body":
                ax, ay, az = vx, vz, -vy
            elif mode == "fascia":
                ax, ay, az = vz, vy, -vx
            else:
                ax, ay, az = vx, -vz, vy
            if ax < min_x: min_x = ax
            if ax > max_x: max_x = ax
            if ay < min_y: min_y = ay
            if ay > max_y: max_y = ay
            if az < min_z: min_z = az
            if az > max_z: max_z = az
            tri.append((ax, ay, az))
        tris.append(tri)
    if mode == "body":
        dx, dy, dz = x_ref - min_x, y_ref - min_y, z_ref - max_z
    elif mode == "fascia":
        dx, dy, dz = x_ref - min_x, y_ref - min_y, (0.5 * z_ref) - 0.5 * (min_z + max_z)
    else:
        dx, dy, dz = x_ref - max_x, y_ref - max_y, z_ref - min_z
    vmap, verts, faces = {}, [], []
    for tri in tris:
        fi = []
        for ax, ay, az in tri:
            px, py, pz = ax + dx, ay + dy, az + dz
            key = (int(round(px * 1e4)), int(round(py * 1e4)), int(round(pz * 1e4)))
            idx = vmap.get(key)
            if idx is None:
                idx = len(verts)
                vmap[key] = idx
                verts.append((px * MM, py * MM, pz * MM))
            fi.append(idx)
        faces.append((fi[0], fi[1], fi[2]))
    return verts, faces


def make_fdm_mat(name, rgb_lin, rough=0.52, spec=0.22, coat=0.0, cf_fleck=False, layer_dir="Y"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bev = nt.nodes.new("ShaderNodeBevel")
    bev.samples = 8
    bev.inputs["Radius"].default_value = 0.00020

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 16
    ao.inputs["Distance"].default_value = 0.022
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.30, 0.30, 0.30, 1.0)
    ramp.color_ramp.elements[-1].color = (1.0, 1.0, 1.0, 1.0)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    mix.inputs["A"].default_value = (*rgb_lin, 1.0)
    nt.links.new(ao.outputs["AO"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Specular IOR Level"].default_value = spec
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat

    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = layer_dir
    wave.wave_profile = "SIN"
    wave.inputs["Scale"].default_value = 480.0
    wave.inputs["Distortion"].default_value = 0.05

    b_ly = nt.nodes.new("ShaderNodeBump")
    b_ly.inputs["Strength"].default_value = 0.075
    b_ly.inputs["Distance"].default_value = 0.00020
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    nt.links.new(bev.outputs["Normal"], b_ly.inputs["Normal"])
    nt.links.new(wave.outputs["Fac"], b_ly.inputs["Height"])

    if cf_fleck:
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = 1800.0
        ns.inputs["Detail"].default_value = 8.0
        b_cf = nt.nodes.new("ShaderNodeBump")
        b_cf.inputs["Strength"].default_value = 0.14
        b_cf.inputs["Distance"].default_value = 0.00012
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        nt.links.new(b_ly.outputs["Normal"], b_cf.inputs["Normal"])
        nt.links.new(ns.outputs["Fac"], b_cf.inputs["Height"])
        nt.links.new(b_cf.outputs["Normal"], bsdf.inputs["Normal"])
    else:
        nt.links.new(b_ly.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def add_mesh(sc, name, verts, faces, mat, mat_seam=None, x_seam_mm=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    me.materials.append(mat)
    if mat_seam is not None and x_seam_mm is not None:
        me.materials.append(mat_seam)
        thr = x_seam_mm * MM
        for p in me.polygons:
            if max(me.vertices[vi].co.x for vi in p.vertices) >= thr and p.center.x >= (thr - 0.0045):
                p.material_index = 1
            else:
                p.material_index = 0
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    return ob


def add_area(sc, name, loc_mm, tgt_mm, energy, sx, sy, color, spread=58.0):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.shape = "RECTANGLE"
    ld.size, ld.size_y = sx, sy
    ld.energy, ld.color = energy, color
    if hasattr(ld, "spread"):
        ld.spread = math.radians(spread)
    lo = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(lo)
    lo.location = Vector(loc_mm) * MM
    lo.rotation_euler = (Vector(tgt_mm) * MM - lo.location).to_track_quat("-Z", "Y").to_euler()


def add_pt(sc, name, loc_mm, energy, color, rad_mm=34.0):
    ld = bpy.data.lights.new(name, type="POINT")
    ld.energy, ld.color = energy, color
    ld.shadow_soft_size = rad_mm * MM
    lo = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(lo)
    lo.location = Vector(loc_mm) * MM


def render_variant(pk, samples, res, backend):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 94
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.015
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPTIX" if backend == "OPTIX" else "OPENIMAGEDENOISE"
    except Exception:
        pass
    if backend in ("CUDA", "OPTIX"):
        prefs = bpy.context.preferences.addons["cycles"].preferences
        try:
            prefs.compute_device_type = backend
            prefs.get_devices()
            for d in prefs.devices:
                d.use = (d.type == backend)
            sc.cycles.device = "GPU"
        except Exception:
            pass
    sc.view_settings.view_transform = "AgX"
    for lk in ("AgX - Medium High Contrast", "AgX - Medium Contrast", "None"):
        try:
            sc.view_settings.look = lk
            break
        except Exception:
            continue
    sc.view_settings.exposure = -1.90

    world = bpy.data.worlds.new("WarmStudioWorld")
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.014, 0.015, 0.018, 1.0)
    bg.inputs["Strength"].default_value = 0.55

    # Warm walnut-slate architectural tabletop
    m_fl = bpy.data.materials.new("StudioTable")
    m_fl.use_nodes = True
    b = m_fl.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (0.022, 0.023, 0.026, 1.0)
    b.inputs["Roughness"].default_value = 0.36
    bpy.ops.mesh.primitive_plane_add(size=10.0, location=(0, 0, -0.0032))
    bpy.context.active_object.data.materials.append(m_fl)

    # Real local filament shaders
    m_mid_gray_asa   = make_fdm_mat("MidGray_ASA",    (0.165, 0.172, 0.182), rough=0.58, spec=0.18)
    m_light_gray_asa = make_fdm_mat("LightGray_ASA",  (0.320, 0.325, 0.320), rough=0.56, spec=0.18)
    m_dark_gray_asa  = make_fdm_mat("DarkGray_ASA",   (0.068, 0.072, 0.078), rough=0.56, spec=0.20)
    m_petg_orange    = make_fdm_mat("SignalOrange_PETG", (0.58, 0.072, 0.002), rough=0.28, spec=0.45, coat=0.22, layer_dir="X")
    m_petg_cf_black  = make_fdm_mat("Black_PETG_CF",  (0.018, 0.020, 0.024), rough=0.50, spec=0.28, cf_fleck=True, layer_dir="X")

    bv, bf = load_stl(os.path.join(QUAD_DIR, "DGX_Stack_Quad_Monolith_Body.stl"), "body", -148.0, -186.0, 246.6)
    fv, ff = load_stl(os.path.join(QUAD_DIR, "DGX_Stack_Quad_Side40PPI_Bezel.stl"), "fascia", -158.0, -186.0, 246.6)
    ov, of = load_stl(os.path.join(QUAD_DIR, "DGX_Stack_Quad_Orange_FilterGuard.stl"), "fascia", -151.4, -186.0, 246.6)
    gv, gf = load_stl(os.path.join(QUAD_DIR, "DGX_Stack_Quad_Rear_Cable_Gate.stl"), "gate", +83.2, 45.0, 0.8)

    if pk == "HERO_A":
        # Mid-Gray ASA Body + full Signal-Orange PETG Bezel & Guard (0 filament swaps!)
        add_mesh(sc, "Body", bv, bf, m_mid_gray_asa)
        add_mesh(sc, "Bezel", fv, ff, m_petg_orange)
        add_mesh(sc, "Guard", ov, of, m_petg_orange)
        add_mesh(sc, "Gate", gv, gf, m_mid_gray_asa)
    elif pk == "HERO_B":
        # Mid-Gray ASA Body + Matte Black PETG-CF Bezel + 3.4mm Signal-Orange PETG FilterGuard Sandwich!
        add_mesh(sc, "Body", bv, bf, m_mid_gray_asa)
        add_mesh(sc, "Bezel", fv, ff, m_petg_cf_black)
        add_mesh(sc, "Guard", ov, of, m_petg_orange)
        add_mesh(sc, "Gate", gv, gf, m_petg_cf_black)
    elif pk == "HERO_C":
        # Light Architectural Gray ASA Body + Signal-Orange PETG Bezel & Guard + Black PETG-CF Rear Gate
        add_mesh(sc, "Body", bv, bf, m_light_gray_asa)
        add_mesh(sc, "Bezel", fv, ff, m_petg_orange)
        add_mesh(sc, "Guard", ov, of, m_petg_orange)
        add_mesh(sc, "Gate", gv, gf, m_petg_cf_black)
    elif pk == "HERO_D":
        # Dark Graphite-Gray ASA Body + Black PETG-CF Bezel + 3.4mm Signal-Orange PETG FilterGuard Sandwich!
        add_mesh(sc, "Body", bv, bf, m_dark_gray_asa)
        add_mesh(sc, "Bezel", fv, ff, m_petg_cf_black)
        add_mesh(sc, "Guard", ov, of, m_petg_orange)
        add_mesh(sc, "Gate", gv, gf, m_petg_cf_black)

    # Crisp 3-point studio product lighting showing BOTH the louver bezel + horizontal ribbed gray ASA flanks + 38° top deck!
    add_area(sc, "Key",  (-980, -960, 820), (-45, -88, 125), 54.0, 1.0, 0.85, (1.00, 0.96, 0.92), 54.0)
    add_area(sc, "Fill", (+960, -880, 380), (-45, -88, 125), 14.0, 1.6, 1.20, (0.86, 0.92, 1.00), 105.0)
    add_area(sc, "Rim",  (+480, +980, 860), (-45, -88, 145), 34.0, 1.1, 0.60, (0.94, 0.97, 1.00), 54.0)
    # Subtle warm interior peek behind the louvers so you can see the Gaudí vaults inside!
    for bi, zm in enumerate((32.35, 92.85, 153.35, 213.85)):
        add_pt(sc, f"In_{bi}", (-65.0, -130.0, zm + 2.0), 0.35, (1.00, 0.95, 0.88), 32.0)

    cam_d = bpy.data.cameras.new("Cam")
    cam_d.sensor_width = 36.0
    cam_d.lens = 50.0
    cam_d.clip_start = 0.002
    cam_o = bpy.data.objects.new("Cam", cam_d)
    sc.collection.objects.link(cam_o)
    sc.camera = cam_o
    cam_o.location = Vector((-565.0, -585.0, 295.0)) * MM
    cam_o.rotation_euler = (Vector((-42.0, -90.0, 122.0)) * MM - cam_o.location).to_track_quat("-Z", "Y").to_euler()

    os.makedirs(OUT_DIR, exist_ok=True)
    p = os.path.join(OUT_DIR, PLATES[pk])
    sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
    print(f"[PREVIEW] {p} ({os.path.getsize(p)/1024:.0f} KB)", flush=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--plates", default="all")
    ap.add_argument("--samples", type=int, default=96)
    ap.add_argument("--res", default="1920x1280")
    ap.add_argument("--backend", default="OPTIX")
    args = ap.parse_args(argv)
    keys = list(PLATES.keys()) if args.plates == "all" else [x.strip().upper() for x in args.plates.split(",") if x.strip()]
    rw, rh = [int(x) for x in args.res.split("x")]
    for k in keys:
        render_variant(k, args.samples, (rw, rh), args.backend)


if __name__ == "__main__":
    main()
