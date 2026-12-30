#!/usr/bin/env python3
"""
v2.2 (BEFORE) vs v2.3 (AFTER) SIDE-BY-SIDE ARCHITECTURAL EVOLUTION RENDERER
(`dgxtower_repo/pipeline/slr/render_v22_vs_v23_comparison.py`)

Pure native Blender 5.0 + stdlib (zero PIL / numpy / trimesh!).
Renders matched side-by-side Before (v2.2 slate-gray) vs After (v2.3 deep industrial orange)
studio comparison plates for the 11th Monograph Page (`CAT_11_v22_vs_v23_evolution.jpg`):
  - `CMP_01_solo_before_after.jpg`           : v2.2 Solo (236mm + Retainer, 813g) vs v2.3 Solo (216mm S-curve, 607g, -25.3%)
  - `CMP_02_duo_before_after.jpg`            : v2.2 Duo (144mm H, 140mm A14, 1,202g) vs v2.3 Duo (128mm H, 120mm T30, 860g, -28.4%)
  - `CMP_03_quad_before_after.jpg`           : v2.2 Quad (236mm boxy, 1,944g) vs v2.3 Quad (216mm S-curve + 38° deck, 1,516g, -22.0%)
  - `CMP_04_head_before_after.jpg`           : v2.2 Head (236mm + Retainer, 1,200g) vs v2.3 Head (216mm S-curve, 902g, -24.8%)
  - `CMP_05_internal_fairings_before_after.jpg` : Side-by-side cutaway showing v2.2 flat straight vanes + angular stops + teardrop holes vs v2.3 3D scimitar fins + crease-free cove-airfoils + organic S-lattice + hydrofoil petals + wall channels + circular M4 bores!
  - `CMP_06_bezier_trim_profile_before_after.jpg` : Overhead/3-4 rear-left comparison highlighting the -20mm depth trim, cubic-Bezier S-curve rear-left alcove, deleted Retainer slab, wrapped grooves & 38-deg top deck!
"""

import argparse
import math
import os
import struct
import sys
import bpy
import bmesh
from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
ROOT = os.path.abspath(os.path.join(REPO, ".."))
V22_DIR = os.path.join(ROOT, "video_pipeline", "v22_baseline_stls")
V23_DIR = os.path.join(REPO, "desktop_stack", "stls")
OUT_DIR = os.path.join(ROOT, "video_pipeline", "renders", "v22_vs_v23_compare")
MM = 0.001

PLATES = {
    "CMP_01": "CMP_01_solo_before_after.jpg",
    "CMP_02": "CMP_02_duo_before_after.jpg",
    "CMP_03": "CMP_03_quad_before_after.jpg",
    "CMP_04": "CMP_04_head_before_after.jpg",
    "CMP_05": "CMP_05_internal_fairings_before_after.jpg",
    "CMP_06": "CMP_06_bezier_trim_profile_before_after.jpg",
}


def load_stl_transformed(path: str, mode: str, x_align: float, y_front: float, z_top: float, x_shift: float = 0.0):
    with open(path, "rb") as f:
        f.read(80)
        n_tris = struct.unpack("<I", f.read(4))[0]
        raw = f.read(n_tris * 50)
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
                ax, ay, az = vx, vy, vz
            if ax < min_x: min_x = ax
            if ax > max_x: max_x = ax
            if ay < min_y: min_y = ay
            if ay > max_y: max_y = ay
            if az < min_z: min_z = az
            if az > max_z: max_z = az
            tri.append((ax, ay, az))
        tris.append(tri)
    dx = (x_align + x_shift) - min_x
    dy = y_front - min_y
    if mode == "body":
        dz = z_top - max_z
    else:
        dz = (0.5 * z_top) - 0.5 * (min_z + max_z)
    vmap = {}
    verts = []
    faces = []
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


def add_mesh(sc, name, verts, faces, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    ob.data.materials.append(mat)
    return ob


def slice_plane(obj, origin_mm, normal_vec, clear_outer=True):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.bisect_plane(
        bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
        plane_co=Vector(origin_mm) * MM, plane_no=Vector(normal_vec).normalized(),
        clear_outer=clear_outer, clear_inner=not clear_outer,
    )
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()


def make_clay(name, rgb_lin):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bev = nt.nodes.new("ShaderNodeBevel")
    bev.samples = 8
    bev.inputs["Radius"].default_value = 0.00022
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 16
    ao.inputs["Distance"].default_value = 0.024
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.24, 0.24, 0.24, 1.0)
    ramp.color_ramp.elements[-1].color = (1.0, 1.0, 1.0, 1.0)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    mix.inputs["A"].default_value = (*rgb_lin, 1.0)
    nt.links.new(ao.outputs["AO"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])

    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "Y"
    wave.wave_profile = "SIN"
    wave.inputs["Scale"].default_value = 480.0
    wave.inputs["Distortion"].default_value = 0.04
    b_ly = nt.nodes.new("ShaderNodeBump")
    b_ly.inputs["Strength"].default_value = 0.065
    b_ly.inputs["Distance"].default_value = 0.00020
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    nt.links.new(bev.outputs["Normal"], b_ly.inputs["Normal"])
    nt.links.new(wave.outputs["Fac"], b_ly.inputs["Height"])
    nt.links.new(b_ly.outputs["Normal"], bsdf.inputs["Normal"])

    bsdf.inputs["Roughness"].default_value = 0.60
    bsdf.inputs["Specular IOR Level"].default_value = 0.16
    return mat


def add_point(sc, name, loc_mm, energy, color, radius_mm=34.0):
    ld = bpy.data.lights.new(name, type="POINT")
    ld.energy = energy
    ld.color = color
    ld.shadow_soft_size = radius_mm * MM
    lo = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(lo)
    lo.location = Vector(loc_mm) * MM


def init_scene(samples=112, res=(2400, 1350), backend="OPTIX", exposure=-1.92):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 95
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.014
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
    sc.view_settings.exposure = exposure
    world = bpy.data.worlds.new("CompareWorld")
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.0045, 0.0055, 0.0075, 1.0)
    bg.inputs["Strength"].default_value = 0.26

    m_fl = bpy.data.materials.new("Floor")
    m_fl.use_nodes = True
    b = m_fl.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (0.008, 0.009, 0.012, 1.0)
    b.inputs["Roughness"].default_value = 0.30
    bpy.ops.mesh.primitive_plane_add(size=10.0, location=(0, 0, -0.0032))
    bpy.context.active_object.data.materials.append(m_fl)

    cam_d = bpy.data.cameras.new("Cam")
    cam_d.sensor_width = 36.0
    cam_d.clip_start = 0.002
    cam_o = bpy.data.objects.new("Cam", cam_d)
    sc.collection.objects.link(cam_o)
    sc.camera = cam_o
    return sc, cam_o, cam_d


def add_area(sc, name, loc_mm, tgt_mm, energy, sx, sy, color, spread=60.0):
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


def shoot(sc, cam_o, cam_d, plate_key, loc_mm, tgt_mm, lens=52.0):
    os.makedirs(OUT_DIR, exist_ok=True)
    p = os.path.join(OUT_DIR, PLATES[plate_key])
    cam_d.lens = lens
    cam_o.location = Vector(loc_mm) * MM
    cam_o.rotation_euler = (Vector(tgt_mm) * MM - cam_o.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
    print(f"[CMP DONE] {p} ({os.path.getsize(p)/1024:.0f} KB)", flush=True)


def render_pair_module(plate_key, folder, prefix, h_v22, h_v23, samples, res, backend):
    sc, cam_o, cam_d = init_scene(samples, res, backend, exposure=-1.92)
    # Rich complementary Steel-Blue clay for BEFORE v2.2 vs deep Burnt Industrial Orange for AFTER v2.3 —
    # IDENTICAL sculptural raking light + identical internal bay illumination on BOTH sides!
    m_v22 = make_clay("v22_SteelBlue", (0.042, 0.110, 0.210))
    m_v22_ret = make_clay("v22_RetainerBlue", (0.024, 0.058, 0.115))
    m_v23 = make_clay("v23_DeepOrange", (0.44, 0.045, 0.0004))
    m_v23_bez = make_clay("v23_BezelCharcoal", (0.045, 0.050, 0.058))

    # Camera sits at +Y looking -Y, so +X is LEFT of image (BEFORE v2.2) and -X is RIGHT of image (AFTER v2.3)!
    xL = +165.0
    v, f = load_stl_transformed(os.path.join(V22_DIR, folder, f"{prefix}_Monolith_Body.stl"), "body", -148.0, -186.0, h_v22, x_shift=xL)
    add_mesh(sc, "v22_Body", v, f, m_v22)
    v, f = load_stl_transformed(os.path.join(V22_DIR, folder, f"{prefix}_Side40PPI_Retainer.stl"), "fascia", -155.8, -186.0, h_v22, x_shift=xL)
    add_mesh(sc, "v22_Retainer", v, f, m_v22_ret)
    v, f = load_stl_transformed(os.path.join(V22_DIR, folder, f"{prefix}_Side40PPI_Bezel.stl"), "fascia", -162.8, -186.0, h_v22, x_shift=xL)
    add_mesh(sc, "v22_Bezel", v, f, m_v22_ret)

    # Right of image (-X): v2.3 (After — 216mm compact, S-curve wrapped alcove, 38° top deck, single-piece merged Bezel!)
    xR = -165.0
    v, f = load_stl_transformed(os.path.join(V23_DIR, folder, f"{prefix}_Monolith_Body.stl"), "body", -148.0, -186.0, h_v23, x_shift=xR)
    add_mesh(sc, "v23_Body", v, f, m_v23)
    v, f = load_stl_transformed(os.path.join(V23_DIR, folder, f"{prefix}_Side40PPI_Bezel.stl"), "fascia", -158.0, -186.0, h_v23, x_shift=xR)
    add_mesh(sc, "v23_Bezel", v, f, m_v23_bez)
    guard_p = os.path.join(V23_DIR, folder, f"{prefix}_Orange_FilterGuard.stl")
    if os.path.exists(guard_p):
        v, f = load_stl_transformed(guard_p, "fascia", -151.4, -186.0, h_v23, x_shift=xR)
        add_mesh(sc, "v23_Guard", v, f, m_v23)

    zm = 0.5 * max(h_v22, h_v23)
    # Matched symmetrical dual-rake studio lighting so BOTH v2.2 (left) and v2.3 (right) read with identical dramatic clarity!
    add_area(sc, "KeyL", (+1150, +980, 920),  (+140, -70, zm), 46.0, 1.1, 0.85, (1.00, 0.96, 0.91), 54.0)
    add_area(sc, "KeyR", (-1150, +980, 920),  (-140, -70, zm), 46.0, 1.1, 0.85, (1.00, 0.96, 0.91), 54.0)
    add_area(sc, "Rim",  (0, -1350, 980),     (0, -70, zm),    34.0, 1.6, 0.65, (0.90, 0.95, 1.00), 56.0)
    # Soft internal chamber lights inside BOTH models so internal fins & baffles are clearly visible!
    n_bays = 4 if h_v22 > 200 else (2 if h_v22 > 110 else 1)
    for bi in range(n_bays):
        zb = (bi + 0.5) * (h_v23 / n_bays)
        add_point(sc, f"BayL_{bi}", (xL - 30.0, -85.0, zb), 0.36, (0.95, 0.97, 1.00), 38.0)
        add_point(sc, f"BayR_{bi}", (xR - 30.0, -85.0, zb), 0.36, (1.00, 0.94, 0.85), 38.0)

    dist = 760.0 if h_v22 < 160 else 940.0
    shoot(sc, cam_o, cam_d, plate_key, (-195.0, +dist, zm + 255.0), (-15.0, -72.0, zm * 0.92), lens=50.0)


def render_plate(pk, samples, res, backend):
    if pk == "CMP_01":
        render_pair_module(pk, "solo", "DGX_Stack_Solo", 84.0, 84.0, samples, res, backend)
    elif pk == "CMP_02":
        render_pair_module(pk, "duo", "DGX_Stack_Duo", 144.0, 128.0, samples, res, backend)
    elif pk == "CMP_03":
        render_pair_module(pk, "quad", "DGX_Stack_Quad", 246.6, 246.6, samples, res, backend)
    elif pk == "CMP_04":
        render_pair_module(pk, "msa2_switch_head", "DGX_Stack_MSA2Switch", 144.0, 144.0, samples, res, backend)
    elif pk == "CMP_05":
        # Side-by-side OPEN-CHAMBER INTERNAL COMPARISON (looking +Y -> -Y straight into Bays 1 & 2 — ZERO front wall blocking!):
        # Left (+X): v2.2 Quad (Steel-Blue) showing flat straight vanes, blank flat floors/walls & angular 90° stops!
        # Right (-X): v2.3 Quad (Burnt Orange) showing 3D swept scimitar fins, crease-free cove-airfoils, organic S-chevrons & sidewall V-channels!
        sc, cam_o, cam_d = init_scene(samples, res, backend, exposure=-1.82)
        m_v22 = make_clay("v22_SteelBlue", (0.048, 0.125, 0.240))
        m_v23 = make_clay("v23_DeepOrange", (0.44, 0.045, 0.0004))

        # Camera at +Y looking -Y: +X is LEFT of image (BEFORE v2.2), -X is RIGHT of image (AFTER v2.3)!
        # Align BOTH bodies so their inner bay cavities sit cleanly side-by-side with equal front-wall depth (y_front=-186.0)!
        xL, xR = +126.0, -126.0
        v22, f22 = load_stl_transformed(os.path.join(V22_DIR, "quad", "DGX_Stack_Quad_Monolith_Body.stl"), "body", -148.0, -186.0, 246.6, x_shift=xL)
        add_mesh(sc, "v22_QuadOpen", v22, f22, m_v22)
        v23, f23 = load_stl_transformed(os.path.join(V23_DIR, "quad", "DGX_Stack_Quad_Monolith_Body.stl"), "body", -148.0, -186.0, 246.6, x_shift=xR)
        add_mesh(sc, "v23_QuadOpen", v23, f23, m_v23)

        # Symmetrical studio lighting + matched warm/cool grazing interior lights inside ALL 4 bays of BOTH models!
        add_area(sc, "KeyL", (+1100, +980, 820), (+100, -120, 123), 46.0, 1.1, 0.85, (1.00, 0.96, 0.91), 54.0)
        add_area(sc, "KeyR", (-1100, +980, 820), (-140, -120, 123), 46.0, 1.1, 0.85, (1.00, 0.96, 0.91), 54.0)
        add_area(sc, "Rim",  (0, -1250, 780),    (-20, -120, 123),  30.0, 1.6, 0.70, (0.90, 0.95, 1.00), 56.0)
        for bi, zm in enumerate((32.35, 92.85, 153.35, 213.85)):
            # Identical arch-side grazing light inside BOTH v2.2 & v2.3 so every vane, stop, floor & wall channel reads crystal-clear!
            add_point(sc, f"InArchL_{bi}", (xL - 76.0, -152.0, zm + 3.0), 0.34, (0.95, 0.97, 1.00), 30.0)
            add_point(sc, f"InMidL_{bi}",  (xL + 10.0,  -60.0, zm + 2.0), 0.16, (0.90, 0.94, 1.00), 42.0)
            add_point(sc, f"InArchR_{bi}", (xR - 76.0, -152.0, zm + 3.0), 0.34, (1.00, 0.94, 0.86), 30.0)
            add_point(sc, f"InMidR_{bi}",  (xR + 10.0,  -60.0, zm + 2.0), 0.16, (1.00, 0.92, 0.84), 42.0)
        # Tight orthographic-feeling telephoto peering straight down all 4 open bays of BOTH models side by side!
        shoot(sc, cam_o, cam_d, pk, (-28.0, +790.0, 126.0), (-28.0, -110.0, 123.3), lens=64.0)
    elif pk == "CMP_06":
        # Overhead 3/4 BEZIER TRIM & FOOTPRINT REDUCTION: v2.2 Quad (Left, Steel-Blue, 236mm boxy)
        # vs v2.3 Quad (Right, Burnt Orange, 216mm S-curve + 38° deck) under IDENTICAL raking light!
        sc, cam_o, cam_d = init_scene(samples, res, backend, exposure=-2.04)
        m_v22 = make_clay("v22_SteelBlue", (0.044, 0.114, 0.218))
        m_v23 = make_clay("v23_DeepOrange", (0.44, 0.045, 0.0004))

        # Camera sits at +Y looking -Y: +X is LEFT of image (BEFORE v2.2) and -X is RIGHT of image (AFTER v2.3)!
        v22, f22 = load_stl_transformed(os.path.join(V22_DIR, "quad", "DGX_Stack_Quad_Monolith_Body.stl"), "body", -148.0, -186.0, 246.6, x_shift=+155.0)
        add_mesh(sc, "v22_QuadTop", v22, f22, m_v22)
        v23, f23 = load_stl_transformed(os.path.join(V23_DIR, "quad", "DGX_Stack_Quad_Monolith_Body.stl"), "body", -148.0, -186.0, 246.6, x_shift=-155.0)
        add_mesh(sc, "v23_QuadTop", v23, f23, m_v23)

        # Low-angle raking overhead lighting so BOTH the boxy v2.2 slab and v2.3's 38° top pinstripes & S-curve carve crisp shadows!
        add_area(sc, "KeyL", (+1150, +680, 680), (+130, -70, 220), 42.0, 1.1, 0.85, (1.00, 0.96, 0.91), 54.0)
        add_area(sc, "KeyR", (-1150, +680, 680), (-180, -70, 220), 42.0, 1.1, 0.85, (1.00, 0.96, 0.91), 54.0)
        add_area(sc, "Rim",  (0, -1250, 780),    (-25, -70, 200),  28.0, 1.6, 0.70, (0.90, 0.95, 1.00), 56.0)
        shoot(sc, cam_o, cam_d, pk, (-26.0, +465.0, 795.0), (-26.0, -74.0, 165.0), lens=54.0)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--plates", default="all")
    ap.add_argument("--samples", type=int, default=112)
    ap.add_argument("--res", default="2400x1350")
    ap.add_argument("--backend", default="OPTIX", choices=["OPTIX", "CUDA"])
    args = ap.parse_args(argv)
    keys = list(PLATES.keys()) if args.plates == "all" else [x.strip().upper() for x in args.plates.split(",") if x.strip()]
    rw, rh = [int(x) for x in args.res.split("x")]
    for k in keys:
        render_plate(k, args.samples, (rw, rh), args.backend)


if __name__ == "__main__":
    main()
