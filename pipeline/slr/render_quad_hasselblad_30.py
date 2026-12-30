#!/usr/bin/env python3
"""
30-PLATE HASSELBLAD 6x6 MEDIUM-FORMAT (12 MP SQUARE, 3464x3464) QUAD ARCHITECTURAL SUITE
(`dgxtower_repo/pipeline/slr/render_quad_hasselblad_30.py`)

100% self-contained pure Blender 5.0 + NumPy (zero PIL / trimesh dependency!).
Adds 30 new 12-Megapixel (3464x3464 exact 1:1 square, 56mm medium-format sensor) studio
photographs (`INT_11..INT_40*.jpg`) of `DGX_Stack_Quad_Monolith_Body.stl` into
`desktop_stack/media/interior/` WITHOUT touching existing `INT_01..INT_10*.jpg`.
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
OUT_DIR = os.path.join(REPO, "desktop_stack", "media", "interior")
QUAD_STL = os.path.join(REPO, "desktop_stack", "stls", "quad", "DGX_Stack_Quad_Monolith_Body.stl")
MM = 0.001

# Exact Quad bay intervals (mm): (z_flr, z_seat, z_ceil, z_mid)
BAYS = [
    (3.2,   6.2,   61.5,  32.35),   # Bay 0
    (63.7,  66.7,  122.0, 92.85),   # Bay 1
    (124.2, 127.2, 182.5, 153.35),  # Bay 2
    (184.7, 187.7, 243.0, 213.85),  # Bay 3
]

PLATE_SPECS = {
    # Round 2 Curated 12-MP Square Hasselblad Conversions of Favorites (INT_01..09)
    "INT_01":  "INT_01_upward_plenum_vaults_12mp.jpg",
    "INT_04":  "INT_04_mirrored_floor_ceiling_lattice_12mp.jpg",
    "INT_05":  "INT_05_m4_nut_pods_and_bores_macro_12mp.jpg",
    "INT_06":  "INT_06_monolithic_wing_pillar_entry_12mp.jpg",
    "INT_07":  "INT_07_exterior_scurve_alcove_grooves_12mp.jpg",
    "INT_08":  "INT_08_twin_arch_rotated90_right_12mp.jpg",
    "INT_09":  "INT_09_cutaway_vertical_section_wide_12mp.jpg",

    # Group A: Hero straight-down chamber & down-the-chamber fin perspectives
    "INT_11":  "INT_11_rear_straight_down_all_4_chambers_12mp.jpg",
    "INT_12":  "INT_12_left_fan_side_elevated_all_bays_12mp.jpg",
    "INT_13":  "INT_13_bay0_down_chamber_all_7_fins_12mp.jpg",
    "INT_14":  "INT_14_bay1_counterswirl_down_chamber_12mp.jpg",
    "INT_15":  "INT_15_bay2_ceiling_coffers_to_fins_12mp.jpg",
    "INT_16":  "INT_16_bay3_diagonal_sweep_to_arch_12mp.jpg",
    "INT_16B": "INT_16B_bay2_low_corner_upward_diagonal_12mp.jpg",
    "INT_16C": "INT_16C_bay1_arch_to_cove_diagonal_sweep_12mp.jpg",
    "INT_17":  "INT_17_floor_skimming_ultra_low_drama_12mp.jpg",
    "INT_18":  "INT_18_split_level_dual_bay_counterswirl_12mp.jpg",

    # Group B: Across the fins & YZ centerline cross-sections
    "INT_19":  "INT_19_cross_section_x0_yz_sinuous_blades_12mp.jpg",
    "INT_20":  "INT_20_cross_section_x_neg32_fan_side_yz_12mp.jpg",
    "INT_21":  "INT_21_topdown_horizontal_section_bay1_12mp.jpg",
    "INT_22":  "INT_22_across_fins_left_to_right_rake_12mp.jpg",
    "INT_23":  "INT_23_across_fins_right_low_hero_sweep_12mp.jpg",
    "INT_24":  "INT_24_macro_between_scimitar_blades_12mp.jpg",
    "INT_24B": "INT_24B_inside_fins_back_right_canyon_12mp.jpg",
    "INT_25":  "INT_25_telephoto_28_scimitar_blades_grid_12mp.jpg",
    "INT_26":  "INT_26_rear_right_oblique_across_crescents_12mp.jpg",

    # Group C: Exterior & rotated cathedral hero portraits
    "INT_27":  "INT_27_cathedral_rotated90_full_lit_elevation_12mp.jpg",
    "INT_28":  "INT_28_ext_rotated_ribbed_corner_hero_12mp.jpg",
    "INT_29":  "INT_29_ext_front_bauhaus_face_straight_elevation_12mp.jpg",
    "INT_30":  "INT_30_ext_top_deck_38deg_pinstripes_plan_12mp.jpg",
    "INT_31":  "INT_31_ext_bottom_deck_full_box_low_exp_12mp.jpg",
    "INT_32":  "INT_32_ext_corner_front_left_34_portrait_12mp.jpg",
    "INT_33":  "INT_33_ext_corner_bezier_scurve_hero_12mp.jpg",
    "INT_34":  "INT_34_ext_corner_rear_left_scurve_deep_orange_12mp.jpg",
    "INT_35":  "INT_35_ext_corner_rear_right_open_bays_12mp.jpg",

    # Group D: Internal sculpture macros & 90-deg vaults
    "INT_36":  "INT_36_macro_right_crease_free_cove_airfoil_12mp.jpg",
    "INT_37":  "INT_37_macro_left_wing_pillar_arch_portal_12mp.jpg",
    "INT_38":  "INT_38_macro_floor_scurve_hydrofoil_petals_12mp.jpg",
    "INT_39":  "INT_39_symmetric_floor_ceiling_corridor_12mp.jpg",
    "INT_40":  "INT_40_45deg_diagonal_full_stack_cutaway_12mp.jpg",
    "INT_41":  "INT_41_rotated90_fan_arches_colonnade_low_12mp.jpg",
    "INT_42":  "INT_42_rotated90_fan_arches_34_vault_glow_12mp.jpg",

    # Bespoke Frame 10 Closer Candidates (rendered into edit/closer_options/)
    "CLOSER_10A": "edit/closer_options/10A_cathedral_lantern_low_angle_12mp.jpg",
    "CLOSER_10A_OMINOUS": "edit/closer_options/10A_ominous_matched_12mp.jpg",
    "CLOSER_10B": "edit/closer_options/10B_leica_rim_silhouette_12mp.jpg",
    "CLOSER_10C": "edit/closer_options/10C_monumental_telephoto_120mm_12mp.jpg",
    "CLOSER_10C_OMINOUS": "edit/closer_options/10C_ominous_matched_12mp.jpg",
    "CLOSER_10C_DARK":    "edit/closer_options/10C_ultra_ominous_12mp.jpg",
    "CLOSER_10D": "edit/closer_options/10D_assembled_obsidian_bezel_glow_12mp.jpg",
}

QUAD_BEZEL_STL = os.path.join(REPO, "desktop_stack", "stls", "quad", "DGX_Stack_Quad_Side40PPI_Bezel.stl")


def load_binary_stl_asm(path: str, z_top: float = 246.6):
    """Pure-stdlib binary STL loader transformed directly to assembled m coords (zero numpy!)."""
    with open(path, "rb") as f:
        f.read(80)
        n_tris = struct.unpack("<I", f.read(4))[0]
        raw = f.read(n_tris * 50)
    # First pass: read transformed raw vertices & find bbox mins/max
    xs, ys, zs = [], [], []
    tris_raw = []
    min_x = min_y = 1e30
    max_z = -1e30
    for rec in struct.iter_unpack("<12fH", raw):
        tri = []
        for k in (3, 6, 9):
            vx, vy, vz = rec[k], rec[k + 1], rec[k + 2]
            ax, ay, az = vx, vz, -vy
            if ax < min_x: min_x = ax
            if ay < min_y: min_y = ay
            if az > max_z: max_z = az
            tri.append((ax, ay, az))
        tris_raw.append(tri)
    dx = -148.0 - min_x
    dy = -186.0 - min_y
    dz = z_top - max_z
    vmap = {}
    u_verts = []
    faces = []
    for tri in tris_raw:
        f_idx = []
        for ax, ay, az in tri:
            px, py, pz = ax + dx, ay + dy, az + dz
            key = (int(round(px * 1e4)), int(round(py * 1e4)), int(round(pz * 1e4)))
            idx = vmap.get(key)
            if idx is None:
                idx = len(u_verts)
                vmap[key] = idx
                u_verts.append((px * MM, py * MM, pz * MM))
            f_idx.append(idx)
        faces.append((f_idx[0], f_idx[1], f_idx[2]))
    return u_verts, faces


def load_fascia_stl_asm(path: str, x_min_asm: float = -158.0, z_top: float = 246.6):
    """Pure-stdlib binary STL loader for Quad Side40PPI Bezel aligned directly onto body."""
    with open(path, "rb") as f:
        f.read(80)
        n_tris = struct.unpack("<I", f.read(4))[0]
        raw = f.read(n_tris * 50)
    tris_raw = []
    min_x = min_y = min_z = 1e30
    max_z = -1e30
    for rec in struct.iter_unpack("<12fH", raw):
        tri = []
        for k in (3, 6, 9):
            vx, vy, vz = rec[k], rec[k + 1], rec[k + 2]
            ax, ay, az = vz, vy, -vx
            if ax < min_x: min_x = ax
            if ay < min_y: min_y = ay
            if az < min_z: min_z = az
            if az > max_z: max_z = az
            tri.append((ax, ay, az))
        tris_raw.append(tri)
    dx = x_min_asm - min_x
    dy = -186.0 - min_y
    dz = 0.5 * z_top - 0.5 * (min_z + max_z)
    vmap, u_verts, faces = {}, [], []
    for tri in tris_raw:
        f_idx = []
        for ax, ay, az in tri:
            px, py, pz = ax + dx, ay + dy, az + dz
            key = (int(round(px * 1e4)), int(round(py * 1e4)), int(round(pz * 1e4)))
            idx = vmap.get(key)
            if idx is None:
                idx = len(u_verts)
                vmap[key] = idx
                u_verts.append((px * MM, py * MM, pz * MM))
            f_idx.append(idx)
        faces.append((f_idx[0], f_idx[1], f_idx[2]))
    return u_verts, faces


def make_matte_obsidian_asa(name="MatteObsidianASA"):
    """Sleek satin carbon-black FDM ASA for the merged cosh catenary bezel."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bev = nt.nodes.new("ShaderNodeBevel")
    bev.samples = 8
    bev.inputs["Radius"].default_value = 0.00020
    bsdf.inputs["Base Color"].default_value = (0.016, 0.018, 0.022, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.44
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Specular IOR Level"].default_value = 0.36
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
    wave.wave_profile = "SIN"
    wave.inputs["Scale"].default_value = 480.0
    b_ly = nt.nodes.new("ShaderNodeBump")
    b_ly.inputs["Strength"].default_value = 0.075
    b_ly.inputs["Distance"].default_value = 0.00020
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    nt.links.new(bev.outputs["Normal"], b_ly.inputs["Normal"])
    nt.links.new(wave.outputs["Fac"], b_ly.inputs["Height"])
    nt.links.new(b_ly.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def add_quad_mesh(sc, name: str, verts_m, faces, mat, flip_upside_down: bool = False, rotate_y_deg: float = 0.0):
    me = bpy.data.meshes.new(name)
    if flip_upside_down:
        cx, cz = -32.4 * MM, 123.3 * MM
        v_tmp = [(2.0 * cx - x, y, 2.0 * cz - z) for (x, y, z) in verts_m]
        min_z = min(p[2] for p in v_tmp)
        v = [(x, y, z - min_z) for (x, y, z) in v_tmp]
    elif abs(rotate_y_deg) > 1e-3:
        # Rotate around Y axis (e.g. +90° puts Left fan-arch face at BOTTOM/FRONT or -90° puts arches facing UP/DOWN like a bridge colonnade!)
        rad = math.radians(rotate_y_deg)
        ca, sa = math.cos(rad), math.sin(rad)
        cx, cz = -32.4 * MM, 123.3 * MM
        v_tmp = []
        for (x, y, z) in verts_m:
            dx, dz = x - cx, z - cz
            nx = cx + dx * ca + dz * sa
            nz = cz - dx * sa + dz * ca
            v_tmp.append((nx, y, nz))
        min_z = min(p[2] for p in v_tmp)
        v = [(x, y, z - min_z) for (x, y, z) in v_tmp]
    else:
        v = verts_m
    me.from_pydata(v, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    ob.data.materials.append(mat)
    return ob


def slice_mesh_plane(obj, origin_mm, normal_vec, clear_outer=True, fill_cap=False):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    co = Vector(origin_mm) * MM
    no = Vector(normal_vec).normalized()
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(
        bm, geom=geom, plane_co=co, plane_no=no,
        clear_outer=clear_outer, clear_inner=not clear_outer,
    )
    if fill_cap:
        bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()


def make_deep_industrial_orange_clay(name="Quad_Hasselblad_DeepOrange", rgb_lin=(0.44, 0.045, 0.0004), layer_str=0.055):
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
    ao.inputs["Distance"].default_value = 0.022

    ramp_ao = nt.nodes.new("ShaderNodeValToRGB")
    ramp_ao.color_ramp.elements[0].position = 0.0
    ramp_ao.color_ramp.elements[0].color = (0.24, 0.24, 0.24, 1.0)
    ramp_ao.color_ramp.elements[-1].position = 1.0
    ramp_ao.color_ramp.elements[-1].color = (1.0, 1.0, 1.0, 1.0)

    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 1.0
    mix_ao.inputs["A"].default_value = (*rgb_lin, 1.0)
    nt.links.new(ao.outputs["AO"], ramp_ao.inputs["Fac"])
    nt.links.new(ramp_ao.outputs["Color"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = 0.62
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Specular IOR Level"].default_value = 0.14
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.0
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = 0.0

    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "Y"
    wave.wave_profile = "SIN"
    wave.inputs["Scale"].default_value = 480.0
    wave.inputs["Distortion"].default_value = 0.04

    b_ly = nt.nodes.new("ShaderNodeBump")
    b_ly.inputs["Strength"].default_value = layer_str
    b_ly.inputs["Distance"].default_value = 0.00020

    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    nt.links.new(bev.outputs["Normal"], b_ly.inputs["Normal"])
    nt.links.new(wave.outputs["Fac"], b_ly.inputs["Height"])
    nt.links.new(b_ly.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def init_hasselblad_scene(samples=112, res=(3464, 3464), backend="OPTIX", exposure=-1.68):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.render.resolution_x = res[0]
    sc.render.resolution_y = res[1]
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 95
    sc.render.image_settings.color_mode = "RGB"

    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.014
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPTIX" if backend == "OPTIX" else "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.max_bounces = 10
    sc.cycles.diffuse_bounces = 5
    sc.cycles.glossy_bounces = 5
    sc.cycles.filter_width = 1.0

    if backend in ("CUDA", "OPTIX"):
        prefs = bpy.context.preferences.addons["cycles"].preferences
        try:
            prefs.compute_device_type = backend
            prefs.get_devices()
            gdevs = [d for d in prefs.devices if d.type == backend]
            if gdevs:
                for d in prefs.devices:
                    d.use = (d.type == backend)
                sc.cycles.device = "GPU"
        except Exception:
            pass

    sc.view_settings.view_transform = "AgX"
    for look_name in ("AgX - Medium High Contrast", "AgX - Medium Contrast", "None"):
        try:
            sc.view_settings.look = look_name
            break
        except Exception:
            continue
    sc.view_settings.exposure = exposure
    sc.view_settings.gamma = 1.0
    sc.view_settings.use_curve_mapping = False

    world = bpy.data.worlds.new("HasselbladStudioWorld")
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.0044, 0.0052, 0.0069, 1.0)
    bg.inputs["Strength"].default_value = 0.30

    # Matte dark-slate subtly reflective studio floor
    m_ped = bpy.data.materials.new("StudioDarkSlateFloor")
    m_ped.use_nodes = True
    nt = m_ped.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 28.0
    ns.inputs["Detail"].default_value = 6.0
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.24
    mr.inputs["To Max"].default_value = 0.40
    bsdf.inputs["Base Color"].default_value = (0.0075, 0.0085, 0.0110, 1.0)
    bsdf.inputs["Specular IOR Level"].default_value = 0.42
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    bpy.ops.mesh.primitive_plane_add(size=10.0, location=(0.0, 0.0, -0.0032))
    fl = bpy.context.active_object
    fl.name = "StudioFloor"
    fl.data.materials.append(m_ped)

    # True Hasselblad 6x6 Medium-Format camera (56 x 56 mm sensor!)
    cam_d = bpy.data.cameras.new("Hasselblad6x6")
    cam_d.sensor_width = 56.0
    cam_d.sensor_fit = "AUTO"
    cam_d.clip_start = 0.002
    cam_d.clip_end = 50.0
    cam_d.dof.use_dof = False  # Focus-stacked f/16 razor-sharp front-to-back!
    cam_o = bpy.data.objects.new("Hasselblad6x6", cam_d)
    sc.collection.objects.link(cam_o)
    sc.camera = cam_o
    return sc, cam_o, cam_d


def add_area_light(sc, name, loc_mm, tgt_mm, energy, sx_m, sy_m, color, spread_deg=58.0):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.shape = "RECTANGLE"
    ld.size = sx_m
    ld.size_y = sy_m
    ld.energy = energy
    ld.color = color
    if hasattr(ld, "spread"):
        ld.spread = math.radians(spread_deg)
    lo = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(lo)
    lo.location = Vector(loc_mm) * MM
    lo.rotation_euler = (Vector(tgt_mm) * MM - lo.location).to_track_quat("-Z", "Y").to_euler()
    return lo


def add_soft_bounce(sc, name, loc_mm, energy, color, radius_mm=34.0):
    ld = bpy.data.lights.new(name, type="POINT")
    ld.energy = energy
    ld.color = color
    ld.shadow_soft_size = radius_mm * MM
    lo = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(lo)
    lo.location = Vector(loc_mm) * MM
    return lo


def setup_rig(sc, key_loc_mm, tgt_mm, fill_loc_mm, rim_loc_mm,
              key_e=52.0, fill_e=8.0, rim_e=26.0, strip_loc_mm=None, strip_tgt_mm=None, strip_e=14.0):
    def _far_pos(pt_mm, tgt_p, min_dist_mm=1650.0):
        v = Vector(pt_mm) - Vector(tgt_p)
        L = v.length
        if L < min_dist_mm and L > 1e-3:
            return tuple(Vector(tgt_p) + v * (min_dist_mm / L))
        return pt_mm

    add_area_light(sc, "Hass_RakeKey",  _far_pos(key_loc_mm,  tgt_mm, 1650.0), tgt_mm, key_e,  0.95, 0.70, (1.00, 0.95, 0.89), spread_deg=58.0)
    add_area_light(sc, "Hass_CoolFill", _far_pos(fill_loc_mm, tgt_mm, 1950.0), tgt_mm, fill_e, 1.80, 1.40, (0.82, 0.90, 1.00), spread_deg=110.0)
    add_area_light(sc, "Hass_HairRim",  _far_pos(rim_loc_mm,  tgt_mm, 1650.0), tgt_mm, rim_e,  0.85, 0.55, (0.90, 0.95, 1.00), spread_deg=54.0)
    if strip_loc_mm is not None and strip_tgt_mm is not None:
        add_area_light(sc, "Hass_Strip", _far_pos(strip_loc_mm, strip_tgt_mm, 950.0), strip_tgt_mm, strip_e * 0.55, 0.22, 0.70, (1.00, 0.96, 0.90), spread_deg=54.0)


def add_bay_grazing_lights(sc, bay_idx: int, arch_e=0.16, rear_e=0.06, center_e=0.0):
    zf, zs, zc, zm = BAYS[bay_idx]
    add_soft_bounce(sc, f"ArchGlow_B{bay_idx}", (-78.0, -154.0, zm + 3.0), arch_e, (1.00, 0.95, 0.88), radius_mm=32.0)
    add_soft_bounce(sc, f"RearTouch_B{bay_idx}", (+26.0, +56.0, zm - 1.0), rear_e, (0.85, 0.92, 1.00), radius_mm=52.0)
    if center_e > 0.0:
        add_soft_bounce(sc, f"MidBounce_B{bay_idx}", (+22.0, -124.0, zc - 10.0), center_e, (1.00, 0.94, 0.86), radius_mm=28.0)


def shoot(sc, cam_o, cam_d, plate_key, loc_mm, tgt_mm, lens_mm=80.0, up_axis="Y"):
    jpg_path = os.path.join(OUT_DIR, PLATE_SPECS[plate_key])
    os.makedirs(os.path.dirname(jpg_path), exist_ok=True)
    cam_d.lens = lens_mm
    cam_o.location = Vector(loc_mm) * MM
    tgt = Vector(tgt_mm) * MM
    d = tgt - cam_o.location
    if abs(d.normalized().z) > 0.995:
        # Pure top-down nadir camera: align image top toward +Y (rear)!
        cam_o.rotation_euler = (0.0, 0.0, 0.0)
    else:
        cam_o.rotation_euler = d.to_track_quat("-Z", up_axis).to_euler()
    sc.render.filepath = jpg_path
    bpy.ops.render.render(write_still=True)
    print(f"[HASSELBLAD 12MP] {jpg_path} ({os.path.getsize(jpg_path)/1024:.0f} KB)", flush=True)


def add_viaduct_mesh(sc, name: str, verts_m, faces, mat):
    """Exact 90-deg CW rotated viaduct pose: old +Z -> +X (4 bays side-by-side),
    old +Y (S-curve canopy) -> +Z (TOP), old -X (fan arches) -> -Y (facing camera!)."""
    v_col = [((z - 123.3 * MM), (x + 32.4 * MM), (y + 186.0 * MM)) for (x, y, z) in verts_m]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v_col, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    ob.data.materials.append(mat)
    return ob


def render_plate(plate_key: str, verts_m, faces, samples: int, res: tuple, backend: str = "OPTIX"):
    sc, cam_o, cam_d = init_hasselblad_scene(samples=samples, res=res, backend=backend, exposure=-1.68)
    m_clay = make_deep_industrial_orange_clay()

    # =========================================================================
    # ROUND 2 CURATED SQUARE HASSELBLAD VERSIONS OF FAVORITES (INT_01..09)
    # =========================================================================
    if plate_key == "INT_01":
        # SHOT 6: Upward plenum vaults — killed hot peach wash on left arch cheeks, raking grazing light + glowing ceiling chevrons & fins inside!
        sc.view_settings.exposure = -2.06
        add_quad_mesh(sc, "Quad", verts_m, faces, m_clay)
        # Move key off the left arch cheeks into a steeper grazing rim so arches stay rich burnt orange (no salmon washout!)
        add_area_light(sc, "Vlt_RakeKey",  (-520, -780, 920), (-95, -108, 165), 28.0, 0.70, 0.85, (1.00, 0.94, 0.86), spread_deg=50.0)
        add_area_light(sc, "Vlt_CoolFill", (-420, +820, 260), (-95, -108, 165),  5.0, 1.60, 1.30, (0.82, 0.90, 1.00), spread_deg=105.0)
        add_area_light(sc, "Vlt_HairRim",  (+460, +720, 780), (-95, -108, 165), 20.0, 0.80, 0.55, (0.90, 0.95, 1.00), spread_deg=54.0)
        # Sculpted warm interior bay lights so the underside S-chevrons & curved scimitar fins glow richly inside the vaults!
        for bi in range(4):
            zf, zs, zc, zm = BAYS[bi]
            add_soft_bounce(sc, f"VltArch_B{bi}", (-74.0, -152.0, zm + 3.0), 0.30, (1.00, 0.92, 0.80), radius_mm=32.0)
            add_soft_bounce(sc, f"VltBay_B{bi}",  (+18.0,  -88.0, zm + 2.0), 0.18, (1.00, 0.90, 0.76), radius_mm=38.0)
        shoot(sc, cam_o, cam_d, plate_key, (-228.0, -138.0, 16.0), (-90.0, -108.0, 196.0), lens_mm=34.0)

    elif plate_key == "INT_04":
        # Hero interior bay mirrored floor & ceiling S-lattice + sidewall channels + scimitar fins (INT_14 golden lighting!)
        add_quad_mesh(sc, "Quad", verts_m, faces, m_clay)
        setup_rig(sc, (-1050, -320, 520), (0, -90, 153), (+340, +1150, 320), (-820, -560, 280),
                  key_e=56.0, fill_e=8.5, rim_e=24.0, strip_loc_mm=(-480, -148, 220), strip_tgt_mm=(+10, -148, 153), strip_e=16.0)
        add_bay_grazing_lights(sc, 2, arch_e=0.16, rear_e=0.065)
        shoot(sc, cam_o, cam_d, plate_key, (-4.0, +98.0, 153.35), (+3.0, -152.0, 153.35), lens_mm=38.0)

    elif plate_key == "INT_05":
        # Pure circular M4 bolt bores & streamlined continuous aerodynamic M4 nut pod macro (12-MP square!)
        sc.view_settings.exposure = -2.02
        add_quad_mesh(sc, "Quad", verts_m, faces, m_clay)
        setup_rig(sc, (-820, -760, 580), (-120, -68.5, 122), (-720, +620, 200), (+280, +580, 620),
                  key_e=42.0, fill_e=6.5, rim_e=22.0, strip_loc_mm=(-520, -150, 260), strip_tgt_mm=(-118, -68.5, 122), strip_e=10.0)
        add_bay_grazing_lights(sc, 1, arch_e=0.14, rear_e=0.05)
        add_bay_grazing_lights(sc, 2, arch_e=0.14, rear_e=0.05)
        shoot(sc, cam_o, cam_d, plate_key, (-325.0, -138.0, 134.0), (-118.0, -68.5, 122.0), lens_mm=98.0)

    elif plate_key == "INT_06":
        # Low-angle organic S-lattice, hydrofoil petals & monolithic wing-pillar portal (INT_14 lighting + pure black portal void!)
        bpy.data.objects["StudioFloor"].hide_render = True
        add_quad_mesh(sc, "Quad", verts_m, faces, m_clay)
        setup_rig(sc, (-1050, -340, 480), (-65, -148, 94), (+480, +980, 280), (-820, -620, 260),
                  key_e=56.0, fill_e=8.5, rim_e=24.0, strip_loc_mm=(-480, -150, 160), strip_tgt_mm=(-40, -148, 94), strip_e=16.0)
        add_bay_grazing_lights(sc, 1, arch_e=0.16, rear_e=0.06)
        shoot(sc, cam_o, cam_d, plate_key, (+58.0, +72.0, 92.8), (-76.0, -148.0, 93.0), lens_mm=44.0)

    elif plate_key == "INT_07":
        # Bauhaus exterior 38-deg top deck & wrapped S-curve V-grooves (deep burnt orange — zero ice cream!)
        sc.view_settings.exposure = -2.26
        add_quad_mesh(sc, "Quad", verts_m, faces, m_clay)
        setup_rig(sc, (-920, +980, 520), (-72, -62, 145), (-1050, -560, 240), (+640, +880, 620),
                  key_e=32.0, fill_e=5.2, rim_e=18.0)
        for bi in range(4):
            add_bay_grazing_lights(sc, bi, arch_e=0.22, rear_e=0.08)
        shoot(sc, cam_o, cam_d, plate_key, (-540.0, +315.0, 420.0), (-68.0, -72.0, 148.0), lens_mm=76.0)

    elif plate_key == "INT_08":
        # Twin inverted-catenary fan arches ROTATED 90 DEGREES RIGHT (CW!) — heroic horizontal colonnade!
        sc.view_settings.exposure = -2.02
        add_viaduct_mesh(sc, "Quad_Int08_Rot90R", verts_m, faces, m_clay)
        setup_rig(sc, (-880, -960, 680), (0, -40, 108), (+960, -880, 240), (0, +920, 720),
                  key_e=38.0, fill_e=6.5, rim_e=22.0, strip_loc_mm=(0, -560, 160), strip_tgt_mm=(0, +40, 110), strip_e=16.0)
        for bi in range(4):
            zf, zs, zc, zm = BAYS[bi]
            bx_c = zm - 123.3
            add_soft_bounce(sc, f"Int08Glow_B{bi}", (bx_c, +18.0, 104.0), 0.34, (1.00, 0.94, 0.85), radius_mm=38.0)
            add_soft_bounce(sc, f"Int08Fin_B{bi}",  (bx_c, -26.0, 32.0),  0.22, (1.00, 0.95, 0.88), radius_mm=28.0)
        # Low dramatic framing matching INT_08 energy, rotated 90 deg right so twin vaults soar across the frame!
        shoot(sc, cam_o, cam_d, plate_key, (0.0, -555.0, 56.0), (0.0, -25.0, 118.0), lens_mm=74.0)

    elif plate_key == "INT_09":
        # 4-Bay Vertical Cutaway ZOOMED OUT into full 6x6 square crop with generous studio breathing room!
        sc.view_settings.exposure = -2.02
        qb = add_quad_mesh(sc, "Quad_Cutaway", verts_m, faces, m_clay)
        slice_mesh_plane(qb, (0.0, -180.5, 0.0), (0.0, -1.0, 0.0), clear_outer=True)
        setup_rig(sc, (-960, -1020, 680), (-28, -92, 123), (+980, -840, 260), (+460, +920, 720),
                  key_e=42.0, fill_e=6.5, rim_e=24.0, strip_loc_mm=(-580, -320, 300), strip_tgt_mm=(+10, -110, 123), strip_e=12.0)
        shoot(sc, cam_o, cam_d, plate_key, (-305.0, -910.0, 198.0), (-28.0, -88.0, 123.0), lens_mm=74.0)

    # =========================================================================
    # GROUP A — HERO STRAIGHT-DOWN CHAMBERS & DOWN-THE-CHAMBER FINS (INT_11..18)
    # =========================================================================
    elif plate_key == "INT_11":
        # EXACT HERO MATCH TO USER IMAGE 2: Straight down ALL 4 open rear chambers (+Y -> -Y)
        # showing all 28 curved 3D scimitar fins, interior sidewall channels, S-lattices & S-curve alcove!
        add_quad_mesh(sc, "Quad", verts_m, faces, m_clay)
        setup_rig(sc, (-1050, +380, 880), (-26, -60, 123), (+980, +820, 320), (-780, -820, 620),
                  key_e=56.0, fill_e=8.5, rim_e=26.0, strip_loc_mm=(-580, -148, 280), strip_tgt_mm=(+10, -148, 123), strip_e=18.0)
        for bi in range(4):
            add_bay_grazing_lights(sc, bi, arch_e=0.16, rear_e=0.045)
        shoot(sc, cam_o, cam_d, plate_key, (-26.0, +720.0, 123.3), (-26.0, -90.0, 123.3), lens_mm=115.0)

    elif plate_key == "INT_12":
        # EXACT HERO MATCH TO USER IMAGE 1: Straight into LEFT fan side (-X -> +X, slightly elevated)
        # showing wrapped S-curve horizontal grooves, all 4 bays w/ S-lattices + petals + pods + circular M4 bores + fins!
        add_quad_mesh(sc, "Quad", verts_m, faces, m_clay)
        setup_rig(sc, (-980, -860, 960), (-92, -82, 123), (-960, +760, 260), (+560, -82, 860),
                  key_e=54.0, fill_e=8.0, rim_e=28.0, strip_loc_mm=(-640, -120, 380), strip_tgt_mm=(-70, -100, 123), strip_e=14.0)
        for bi in range(4):
            add_bay_grazing_lights(sc, bi, arch_e=0.09, rear_e=0.05)
        shoot(sc, cam_o, cam_d, plate_key, (-690.0, -48.0, 162.0), (-82.0, -82.0, 122.0), lens_mm=96.0)

    elif plate_key == "INT_13":
        # Bay 0 (bottom) straight down the chamber showing all 7 scimitar fins, S-lattice & wall channels
        add_quad_mesh(sc, "Quad", verts_m, faces, m_clay)
        setup_rig(sc, (-1050, -320, 420), (0, -90, 32), (+320, +1150, 220), (-820, -560, 240),
                  key_e=56.0, fill_e=8.5, rim_e=24.0, strip_loc_mm=(-480, -150, 120), strip_tgt_mm=(+10, -145, 32), strip_e=16.0)
        add_bay_grazing_lights(sc, 0, arch_e=0.17, rear_e=0.065)
        shoot(sc, cam_o, cam_d, plate_key, (-4.0, +94.0, 31.5), (+2.0, -152.0, 32.0), lens_mm=38.0)

    elif plate_key == "INT_14":
        # Bay 1 (mid-lower) opposing counter-swirl straight down the chamber
        add_quad_mesh(sc, "Quad", verts_m, faces, m_clay)
        setup_rig(sc, (-1050, -320, 480), (0, -90, 93), (+340, +1150, 280), (-820, -560, 280),
                  key_e=56.0, fill_e=8.5, rim_e=24.0, strip_loc_mm=(-480, -148, 180), strip_tgt_mm=(+10, -148, 93), strip_e=16.0)
        add_bay_grazing_lights(sc, 1, arch_e=0.16, rear_e=0.065)
        shoot(sc, cam_o, cam_d, plate_key, (-2.0, +96.0, 92.8), (+3.0, -154.0, 92.8), lens_mm=38.0)

    elif plate_key == "INT_15":
        # Bay 2 high ceiling-soffit perspective looking down across ceiling coffers into all 7 scimitar fins
        add_quad_mesh(sc, "Quad", verts_m, faces, m_clay)
        setup_rig(sc, (-1050, -320, 560), (0, -95, 154), (+320, +1150, 340), (-820, -560, 320),
                  key_e=58.0, fill_e=8.5, rim_e=24.0, strip_loc_mm=(-480, -148, 240), strip_tgt_mm=(+10, -148, 154), strip_e=16.0)
        add_bay_grazing_lights(sc, 2, arch_e=0.17, rear_e=0.065)
        shoot(sc, cam_o, cam_d, plate_key, (+4.0, +82.0, 173.5), (+0.0, -155.0, 152.0), lens_mm=36.0)

    elif plate_key == "INT_16":
        # Bay 3 (top) diagonal corner-to-corner sweep down across ALL 7 fins into fan arch portal
        add_quad_mesh(sc, "Quad", verts_m, faces, m_clay)
        setup_rig(sc, (-1050, -320, 620), (-15, -105, 214), (+380, +1150, 380), (-820, -560, 360),
                  key_e=58.0, fill_e=8.5, rim_e=24.0, strip_loc_mm=(-480, -148, 300), strip_tgt_mm=(-10, -148, 214), strip_e=16.0)
        add_bay_grazing_lights(sc, 3, arch_e=0.17, rear_e=0.06)
        shoot(sc, cam_o, cam_d, plate_key, (+58.0, +68.0, 218.0), (-36.0, -156.0, 211.0), lens_mm=36.0)

    elif plate_key == "INT_16B":
        # NEW sibling angle to INT_16: Steep dramatic upward diagonal from Bay 2 low right corner across scimitar waves into ceiling coffers & glowing arch (INT_14 lighting!)
        add_quad_mesh(sc, "Quad", verts_m, faces, m_clay)
        setup_rig(sc, (-1050, -320, 520), (-10, -105, 154), (+340, +1150, 300), (-820, -560, 280),
                  key_e=56.0, fill_e=8.5, rim_e=24.0, strip_loc_mm=(-480, -148, 220), strip_tgt_mm=(+10, -148, 154), strip_e=16.0)
        add_bay_grazing_lights(sc, 2, arch_e=0.17, rear_e=0.065)
        shoot(sc, cam_o, cam_d, plate_key, (+60.0, +24.0, 134.0), (-42.0, -158.0, 168.0), lens_mm=34.0)

    elif plate_key == "INT_16C":
        # NEW sibling angle to INT_16: Left-to-right counter-diagonal from rear-left arch entrance across all 7 fins into sculpted right cove-airfoil (INT_14 lighting!)
        add_quad_mesh(sc, "Quad", verts_m, faces, m_clay)
        setup_rig(sc, (-1050, -320, 480), (+15, -110, 93), (+340, +1150, 280), (-820, -560, 280),
                  key_e=56.0, fill_e=8.5, rim_e=24.0, strip_loc_mm=(-480, -148, 180), strip_tgt_mm=(+20, -148, 93), strip_e=16.0)
        add_bay_grazing_lights(sc, 1, arch_e=0.16, rear_e=0.065)
        shoot(sc, cam_o, cam_d, plate_key, (-58.0, +52.0, 98.0), (+46.0, -156.0, 90.0), lens_mm=36.0)

    elif plate_key == "INT_17":
        # UPGRADED: ULTRA-LOW & CLOSER TO FLOOR (literally 4mm off Bay 1 deck right behind leading petal -> monumental cathedral scale + INT_14 lighting!)
        add_quad_mesh(sc, "Quad", verts_m, faces, m_clay)
        setup_rig(sc, (-1050, -320, 480), (0, -115, 92), (+340, +1150, 280), (-820, -560, 280),
                  key_e=56.0, fill_e=8.5, rim_e=24.0, strip_loc_mm=(-480, -148, 180), strip_tgt_mm=(+10, -148, 93), strip_e=16.0)
        add_bay_grazing_lights(sc, 1, arch_e=0.17, rear_e=0.065)
        shoot(sc, cam_o, cam_d, plate_key, (0.0, -28.0, 68.0), (+2.0, -158.0, 96.0), lens_mm=32.0)

    elif plate_key == "INT_18":
        # Split-level double-bay perspective right at Bay 1 / Bay 2 divider showing opposing counter-swirl fins stacked!
        add_quad_mesh(sc, "Quad", verts_m, faces, m_clay)
        setup_rig(sc, (-1050, -320, 560), (0, -110, 123), (+320, +1150, 320), (-820, -560, 300),
                  key_e=58.0, fill_e=8.5, rim_e=24.0, strip_loc_mm=(-480, -150, 220), strip_tgt_mm=(+5, -150, 123), strip_e=18.0)
        add_bay_grazing_lights(sc, 1, arch_e=0.16, rear_e=0.055)
        add_bay_grazing_lights(sc, 2, arch_e=0.16, rear_e=0.055)
        shoot(sc, cam_o, cam_d, plate_key, (+4.0, +158.0, 123.1), (+2.0, -152.0, 123.1), lens_mm=50.0)

    # =========================================================================
    # GROUP B — ACROSS THE FINS & YZ CROSS-SECTIONS (INT_19..26)
    # =========================================================================
    elif plate_key == "INT_19":
        # EXACT YZ Centerline Cross-Section (X = 0.0) looking -X — exposure-matched deep burnt orange (zero salmon lift!)
        sc.view_settings.exposure = -2.06
        qb = add_quad_mesh(sc, "Quad_X0_Section", verts_m, faces, m_clay)
        slice_mesh_plane(qb, (0.0, 0.0, 0.0), (+1.0, 0.0, 0.0), clear_outer=True)
        setup_rig(sc, (+1050, -680, 720), (-24, -84, 123), (+980, +820, 260), (-580, +680, 740),
                  key_e=42.0, fill_e=6.0, rim_e=20.0, strip_loc_mm=(+560, -160, 240), strip_tgt_mm=(-30, -160, 123), strip_e=12.0)
        for bi in range(4):
            add_bay_grazing_lights(sc, bi, arch_e=0.14, rear_e=0.045)
        shoot(sc, cam_o, cam_d, plate_key, (+640.0, -78.0, 123.3), (-30.0, -78.0, 123.3), lens_mm=105.0)

    elif plate_key == "INT_20":
        # Second YZ vertical cross-section near fan intake (`X = -32.0`) at dramatic slight 3/4!
        qb = add_quad_mesh(sc, "Quad_Xneg32_Section", verts_m, faces, m_clay)
        slice_mesh_plane(qb, (-32.0, 0.0, 0.0), (+1.0, 0.0, 0.0), clear_outer=True)
        setup_rig(sc, (+980, -780, 880), (-68, -110, 123), (+920, +780, 280), (-640, +720, 780),
                  key_e=54.0, fill_e=8.5, rim_e=26.0, strip_loc_mm=(+520, -165, 240), strip_tgt_mm=(-60, -160, 123), strip_e=16.0)
        shoot(sc, cam_o, cam_d, plate_key, (+440.0, -235.0, 152.0), (-64.0, -108.0, 122.0), lens_mm=86.0)

    elif plate_key == "INT_21":
        # SHOT 9: TOP-DOWN Horizontal Plan on PURE BLACK VOID — lifted +0.34 EV to match Shots 7 & 8 punchy molten burnt orange!
        sc.view_settings.exposure = -1.84
        bpy.data.objects["StudioFloor"].hide_render = True
        qb = add_quad_mesh(sc, "Quad_HorizCut", verts_m, faces, m_clay)
        slice_mesh_plane(qb, (0.0, 0.0, 118.0), (0.0, 0.0, 1.0), clear_outer=True)
        setup_rig(sc, (-980, -480, 400), (-32, -78, 76), (+920, +680, 340), (+380, -960, 420),
                  key_e=44.0, fill_e=6.8, rim_e=24.0)
        add_bay_grazing_lights(sc, 1, arch_e=0.22, rear_e=0.07)
        shoot(sc, cam_o, cam_d, plate_key, (-32.4, -78.0, 610.0), (-32.4, -78.0, 76.0), lens_mm=80.0)

    elif plate_key == "INT_22":
        # Front cutaway tight Left-to-Right across-the-fins rake (Bays 0 & 1)
        qb = add_quad_mesh(sc, "Quad_FrontCut", verts_m, faces, m_clay)
        slice_mesh_plane(qb, (0.0, -181.2, 0.0), (0.0, -1.0, 0.0), clear_outer=True)
        setup_rig(sc, (-920, -820, 620), (+10, -162, 62), (+720, -900, 180), (+480, +680, 560),
                  key_e=50.0, fill_e=7.5, rim_e=26.0, strip_loc_mm=(-580, -240, 240), strip_tgt_mm=(+30, -162, 62), strip_e=12.0)
        shoot(sc, cam_o, cam_d, plate_key, (-210.0, -355.0, 56.0), (+16.0, -160.0, 64.0), lens_mm=68.0)

    elif plate_key == "INT_23":
        # REPLACED: Clean flattering low-angle Right-to-Left architectural sweep across Bays 1 & 2 scimitar ribbons!
        sc.view_settings.exposure = -1.92
        qb = add_quad_mesh(sc, "Quad_FrontCut", verts_m, faces, m_clay)
        slice_mesh_plane(qb, (0.0, -181.2, 0.0), (0.0, -1.0, 0.0), clear_outer=True)
        setup_rig(sc, (+960, -780, 560), (-10, -158, 123), (-780, -880, 220), (-480, +680, 620),
                  key_e=44.0, fill_e=6.5, rim_e=24.0, strip_loc_mm=(+540, -240, 280), strip_tgt_mm=(-20, -158, 123), strip_e=12.0)
        add_bay_grazing_lights(sc, 1, arch_e=0.14, rear_e=0.05)
        add_bay_grazing_lights(sc, 2, arch_e=0.14, rear_e=0.05)
        shoot(sc, cam_o, cam_d, plate_key, (+265.0, -455.0, 112.0), (-12.0, -156.0, 126.0), lens_mm=72.0)

    elif plate_key == "INT_24":
        # Extreme macro RIGHT BETWEEN scimitar blades looking straight across the 3D ribbon cascade!
        qb = add_quad_mesh(sc, "Quad_FrontCut", verts_m, faces, m_clay)
        slice_mesh_plane(qb, (0.0, -181.2, 0.0), (0.0, -1.0, 0.0), clear_outer=True)
        setup_rig(sc, (-820, -760, 560), (+24, -164, 153), (+680, -760, 220), (+420, +580, 520),
                  key_e=48.0, fill_e=7.5, rim_e=26.0, strip_loc_mm=(-480, -240, 260), strip_tgt_mm=(+25, -164, 153), strip_e=12.0)
        add_bay_grazing_lights(sc, 2, arch_e=0.14, rear_e=0.05)
        shoot(sc, cam_o, cam_d, plate_key, (-72.0, -250.0, 152.0), (+38.0, -158.0, 154.0), lens_mm=62.0)

    elif plate_key == "INT_24B":
        # NEW: VIEW FROM INSIDE THE FINS, tucked in the back-right corner peering THROUGH the curved scimitar canyon toward the glowing fan arch!
        add_quad_mesh(sc, "Quad", verts_m, faces, m_clay)
        setup_rig(sc, (-1050, -320, 520), (-20, -162, 154), (+340, +1150, 300), (-820, -560, 280),
                  key_e=56.0, fill_e=8.5, rim_e=24.0, strip_loc_mm=(-480, -158, 220), strip_tgt_mm=(-10, -162, 154), strip_e=18.0)
        # Golden backlight pouring from the left fan arch between the curved scimitar blades!
        add_soft_bounce(sc, "FinArchBacklight", (-92.0, -164.0, 156.0), 0.55, (1.00, 0.94, 0.84), radius_mm=34.0)
        add_soft_bounce(sc, "FinCanyonFill",    (+18.0, -138.0, 148.0), 0.08, (0.88, 0.92, 1.00), radius_mm=36.0)
        shoot(sc, cam_o, cam_d, plate_key, (+52.0, -142.0, 143.0), (-68.0, -166.0, 156.0), lens_mm=28.0)

    elif plate_key == "INT_25":
        # Telephoto 120mm Makro-Planar compression framing ALL 28 stacked alternating counter-swirl scimitar blades!
        qb = add_quad_mesh(sc, "Quad_FrontCut", verts_m, faces, m_clay)
        slice_mesh_plane(qb, (0.0, -181.2, 0.0), (0.0, -1.0, 0.0), clear_outer=True)
        setup_rig(sc, (-980, -920, 820), (0, -158, 123), (+980, -880, 280), (+420, +880, 740),
                  key_e=52.0, fill_e=8.0, rim_e=26.0, strip_loc_mm=(-580, -280, 320), strip_tgt_mm=(+10, -158, 123), strip_e=12.0)
        shoot(sc, cam_o, cam_d, plate_key, (-58.0, -680.0, 134.0), (+4.0, -158.0, 123.0), lens_mm=120.0)

    elif plate_key == "INT_26":
        # Deep rear-right interior oblique rake across the trailing-edge crescent wave (Vane 6 -> Vane 0)
        add_quad_mesh(sc, "Quad", verts_m, faces, m_clay)
        setup_rig(sc, (-1050, -320, 560), (-20, -154, 153), (+320, +1150, 320), (-820, -560, 320),
                  key_e=58.0, fill_e=8.5, rim_e=24.0, strip_loc_mm=(-480, -150, 240), strip_tgt_mm=(-10, -154, 153), strip_e=18.0)
        add_bay_grazing_lights(sc, 2, arch_e=0.18, rear_e=0.06, center_e=0.08)
        shoot(sc, cam_o, cam_d, plate_key, (+64.0, -82.0, 156.0), (-36.0, -158.0, 151.0), lens_mm=44.0)

    # =========================================================================
    # GROUP C — EVERY EXTERNAL SIDE, CORNER, TOP & BOTTOM PRODUCT SHOT (INT_27..35)
    # =========================================================================
    elif plate_key == "INT_27":
        # UPGRADED: FLIPPED 90 DEGREES (grand horizontal 4-nave cathedral!) + RICH FULL-CATHEDRAL INTERIOR LIGHT!
        sc.view_settings.exposure = -2.04
        add_viaduct_mesh(sc, "Quad_Int27_Cathedral90", verts_m, faces, m_clay)
        setup_rig(sc, (-920, -960, 620), (0, -30, 108), (+960, -880, 260), (0, +920, 740),
                  key_e=36.0, fill_e=6.0, rim_e=20.0, strip_loc_mm=(0, -560, 150), strip_tgt_mm=(0, +40, 108), strip_e=16.0)
        # Warm golden nave illumination inside all 4 vaulted chambers so EVERY scimitar fin, S-chevron & wall channel shines!
        for bi in range(4):
            zf, zs, zc, zm = BAYS[bi]
            bx_c = zm - 123.3
            add_soft_bounce(sc, f"CathNave_B{bi}", (bx_c, +36.0, 118.0), 0.72, (1.00, 0.94, 0.84), radius_mm=42.0)
            add_soft_bounce(sc, f"CathMid_B{bi}",  (bx_c,  -4.0,  86.0), 0.42, (1.00, 0.95, 0.86), radius_mm=34.0)
            add_soft_bounce(sc, f"CathFin_B{bi}",  (bx_c, -28.0,  32.0), 0.48, (1.00, 0.95, 0.88), radius_mm=28.0)
        shoot(sc, cam_o, cam_d, plate_key, (0.0, -720.0, 112.0), (0.0, -10.0, 108.0), lens_mm=98.0)

    elif plate_key == "INT_28":
        # REPLACED boring flat side: Dramatic low-angle ROTATED BOX corner portrait of the Bauhaus ribbed monolith!
        sc.view_settings.exposure = -2.26
        add_quad_mesh(sc, "Quad", verts_m, faces, m_clay)
        setup_rig(sc, (+980, -820, 480), (-10, -90, 124), (-780, -920, 220), (-540, +880, 620),
                  key_e=32.0, fill_e=5.0, rim_e=18.0)
        shoot(sc, cam_o, cam_d, plate_key, (+465.0, -495.0, 168.0), (-26.0, -92.0, 124.0), lens_mm=78.0)

    elif plate_key == "INT_29":
        # Pure Straight-On FRONT Bauhaus Monolith Face Elevation (-Y -> +Y dead-on!)
        sc.view_settings.exposure = -1.98
        add_quad_mesh(sc, "Quad", verts_m, faces, m_clay)
        setup_rig(sc, (-880, -980, 960), (-32, -186, 123), (+920, -960, 280), (-32, +680, 860),
                  key_e=42.0, fill_e=7.0, rim_e=24.0)
        shoot(sc, cam_o, cam_d, plate_key, (-32.4, -840.0, 123.3), (-32.4, -186.0, 123.3), lens_mm=105.0)

    elif plate_key == "INT_30":
        # Pure Straight-On TOP Deck Architectural Plan View (+Z -> -Z dead-on, low raking light -> rich deep orange!)
        sc.view_settings.exposure = -2.42
        add_quad_mesh(sc, "Quad", verts_m, faces, m_clay)
        setup_rig(sc, (-980, -780, 390), (-32, -78, 246), (+960, +720, 340), (+420, -920, 420),
                  key_e=28.0, fill_e=4.5, rim_e=14.0)
        shoot(sc, cam_o, cam_d, plate_key, (-32.4, -78.0, 860.0), (-32.4, -78.0, 246.0), lens_mm=110.0)

    elif plate_key == "INT_31":
        # UPGRADED: Bottom Deck & 45-deg Pyramidal Feet — LOWER EXPOSURE (deep burnt orange) + ZOOMED OUT TO SHOW WHOLE BOX!
        sc.view_settings.exposure = -2.28
        add_quad_mesh(sc, "Quad_Inverted", verts_m, faces, m_clay, flip_upside_down=True)
        setup_rig(sc, (-980, -860, 460), (-32, -78, 210), (+920, +760, 340), (+560, -880, 480),
                  key_e=29.0, fill_e=4.8, rim_e=15.0)
        shoot(sc, cam_o, cam_d, plate_key, (-465.0, -485.0, 680.0), (-32.0, -78.0, 140.0), lens_mm=68.0)

    elif plate_key == "INT_32":
        # Front-Left Corner 3/4 Product Portrait (deep rich burnt orange matching INT_33 + glowing interior bays!)
        sc.view_settings.exposure = -2.24
        add_quad_mesh(sc, "Quad", verts_m, faces, m_clay)
        setup_rig(sc, (-980, -960, 520), (-45, -90, 130), (+780, -880, 240), (+480, +880, 580),
                  key_e=32.0, fill_e=5.5, rim_e=18.0)
        for bi in range(4):
            zf, zs, zc, zm = BAYS[bi]
            add_soft_bounce(sc, f"InBay32_B{bi}", (+16.0, -80.0, zm + 2.0), 0.75, (1.00, 0.94, 0.85), radius_mm=40.0)
        shoot(sc, cam_o, cam_d, plate_key, (-540.0, -560.0, 340.0), (-42.0, -92.0, 128.0), lens_mm=88.0)

    elif plate_key == "INT_33":
        # UPGRADED: Hero corner portrait from the sculpted CUBIC-BEZIER S-CURVE side with INT_33's moody deep burnt-orange light!
        sc.view_settings.exposure = -2.26
        add_quad_mesh(sc, "Quad", verts_m, faces, m_clay)
        setup_rig(sc, (-960, +940, 520), (-75, -52, 126), (+820, +880, 240), (-860, -820, 580),
                  key_e=30.0, fill_e=5.0, rim_e=18.0)
        for bi in range(4):
            add_bay_grazing_lights(sc, bi, arch_e=0.26, rear_e=0.07)
        shoot(sc, cam_o, cam_d, plate_key, (-485.0, +280.0, 158.0), (-82.0, -72.0, 124.0), lens_mm=80.0)

    elif plate_key == "INT_34":
        # UPGRADED: Rear-Left S-Curve Alcove + 4 Open Bays — FIXED OVEREXPOSURE (deep burnt orange, ZERO ice cream!)
        sc.view_settings.exposure = -2.30
        add_quad_mesh(sc, "Quad", verts_m, faces, m_clay)
        setup_rig(sc, (-920, +960, 480), (-62, -62, 134), (-1050, -580, 220), (+640, +880, 540),
                  key_e=28.0, fill_e=4.5, rim_e=16.0)
        for bi in range(4):
            add_bay_grazing_lights(sc, bi, arch_e=0.36, rear_e=0.08)
        shoot(sc, cam_o, cam_d, plate_key, (-355.0, +575.0, 215.0), (-48.0, -72.0, 126.0), lens_mm=82.0)

    elif plate_key == "INT_35":
        # Rear-Right Corner 3/4 Product Portrait (glowing 4-bay open rear + ribbed right side + 38-deg top deck!)
        add_quad_mesh(sc, "Quad", verts_m, faces, m_clay)
        setup_rig(sc, (+920, +960, 960), (-16, -66, 134), (+1050, -580, 280), (-640, +880, 820),
                  key_e=54.0, fill_e=8.5, rim_e=28.0)
        for bi in range(4):
            add_bay_grazing_lights(sc, bi, arch_e=0.14, rear_e=0.04)
        shoot(sc, cam_o, cam_d, plate_key, (+495.0, +415.0, 335.0), (-20.0, -72.0, 130.0), lens_mm=84.0)

    # =========================================================================
    # GROUP D — INTERNAL SCULPTURE MACROS & 45-DEG DIAGONAL SECTION (INT_36..40)
    # =========================================================================
    elif plate_key == "INT_36":
        # Macro portrait of the Crease-Free 28-Station Right Cove-Airfoil melting into floor rail & horizontal sidewall channels
        qb = add_quad_mesh(sc, "Quad_HorizCut", verts_m, faces, m_clay)
        slice_mesh_plane(qb, (0.0, 0.0, 118.0), (0.0, 0.0, 1.0), clear_outer=True)
        setup_rig(sc, (-780, -520, 760), (+66, -144, 78), (+580, +720, 420), (+320, -880, 680),
                  key_e=50.0, fill_e=7.5, rim_e=24.0)
        add_bay_grazing_lights(sc, 1, arch_e=0.10, rear_e=0.05)
        shoot(sc, cam_o, cam_d, plate_key, (-32.0, -32.0, 148.0), (+68.0, -146.0, 76.0), lens_mm=78.0)

    elif plate_key == "INT_37":
        # Macro portrait of Unified Left Monolithic Wing-Pillar + Vane 0 Z-lean + catenary arch portal
        qb = add_quad_mesh(sc, "Quad_HorizCut", verts_m, faces, m_clay)
        slice_mesh_plane(qb, (0.0, 0.0, 118.0), (0.0, 0.0, 1.0), clear_outer=True)
        setup_rig(sc, (-880, -480, 780), (-68, -146, 78), (+680, +680, 420), (-620, +720, 680),
                  key_e=50.0, fill_e=7.5, rim_e=24.0)
        shoot(sc, cam_o, cam_d, plate_key, (+48.0, -28.0, 146.0), (-68.0, -150.0, 76.0), lens_mm=72.0)

    elif plate_key == "INT_38":
        # SHOT 2: Grazing diagonal arch-light matching Shots 1 & 3, pure black top strip (no gray floor sliver!),
        # long sculptural chevron shadows + warm rim light kissing all 7 curved scimitar fins!
        sc.view_settings.exposure = -1.96
        bpy.data.objects["StudioFloor"].hide_render = True
        qb = add_quad_mesh(sc, "Quad_HorizCut", verts_m, faces, m_clay)
        slice_mesh_plane(qb, (0.0, 0.0, 112.0), (0.0, 0.0, 1.0), clear_outer=True)
        # Low directional raking key from the fan-arch side (-X) matching Shots 1 & 3's dramatic light pool & shadow falloff!
        add_area_light(sc, "S2_ArchRake",  (-1080, -240, 260), (+8, -104, 66), 46.0, 0.55, 0.65, (1.00, 0.94, 0.86), spread_deg=44.0)
        add_area_light(sc, "S2_CoolTouch", (+920, +560, 380),  (-8, -96, 66),   4.0, 1.60, 1.30, (0.82, 0.90, 1.00), spread_deg=105.0)
        add_area_light(sc, "S2_FinRim",    (-380, -1050, 340), (+4, -155, 86), 20.0, 0.70, 0.45, (1.00, 0.93, 0.84), spread_deg=48.0)
        # Warm internal arch glow grazing the vertical curved faces of all 7 scimitar fins!
        add_soft_bounce(sc, "S2_ArchGlow", (-86.0, -152.0, 88.0), 0.36, (1.00, 0.92, 0.80), radius_mm=30.0)
        shoot(sc, cam_o, cam_d, plate_key, (+42.0, +46.0, 148.0), (-4.0, -98.0, 64.0), lens_mm=72.0)

    elif plate_key == "INT_39":
        # UPGRADED: EXACT TOP-TO-BOTTOM SYMMETRY down Bay 2 centerline (mirrored floor S-chevrons + counter-inflected ceiling relief + INT_14 lighting!)
        add_quad_mesh(sc, "Quad", verts_m, faces, m_clay)
        setup_rig(sc, (-1050, -320, 520), (0, -95, 153.35), (+340, +1150, 320), (-820, -560, 280),
                  key_e=56.0, fill_e=8.5, rim_e=24.0, strip_loc_mm=(-480, -148, 220), strip_tgt_mm=(+10, -148, 153.35), strip_e=16.0)
        add_bay_grazing_lights(sc, 2, arch_e=0.17, rear_e=0.065)
        shoot(sc, cam_o, cam_d, plate_key, (0.0, +34.0, 153.35), (0.0, -158.0, 153.35), lens_mm=34.0)

    elif plate_key == "INT_40":
        # Dramatic 45-deg Diagonal Full-Stack Cutaway revealing top 38-deg deck, 4 rows of 3D scimitar fins, S-lattices & wall channels!
        qb = add_quad_mesh(sc, "Quad_DiagCut", verts_m, faces, m_clay)
        slice_mesh_plane(qb, (-42.0, -160.0, 123.0), (-0.52, -0.85, 0.0), clear_outer=True)
        setup_rig(sc, (-980, -980, 960), (-10, -92, 123), (+980, -720, 320), (+460, +940, 820),
                  key_e=54.0, fill_e=8.5, rim_e=28.0, strip_loc_mm=(-580, -340, 340), strip_tgt_mm=(+10, -110, 123), strip_e=12.0)
        shoot(sc, cam_o, cam_d, plate_key, (-365.0, -610.0, 285.0), (-10.0, -92.0, 122.0), lens_mm=84.0)

    elif plate_key == "INT_41":
        # CREATIVE 90-DEG ROTATED COLONNADE (Fan arches facing DOWN/HORIZONTAL like a monumental bridge viaduct,
        # wrapped S-curve roof sweeping overhead, glowing S-lattices & 3D scimitar blades inside all 4 vaulted bays!)
        # Rotate +90° around Y: old -X (fan face) points UP (+Z)! Wait: let's check sign!
        # In our rotate_y_deg (+90°): nx = cx + dz, nz = cz - dx. Old X_min (-148, dx = -115.6) -> nz = cz + 115.6 (TOP!).
        # So rotate_y_deg = -90° puts old -X (fan face) at BOTTOM (nz = cz - 115.6) AND +90° puts fan face at TOP!
        # Wait: to have the fan arches standing UPRIGHT like a grand horizontal arcade (old +Z = X across screen,
        # old -X fan opening facing toward camera -Y, old +Y rear pointing UP +Z): rotate +90° around Y then look from +Y/+Z!
        # Even cleaner: rotate_y_deg = -90.0 puts old Z along -X (horizontal!) and old -X (fan opening) facing DOWN into the dark slate floor reflection!
        # Wait: if fan opening faces DOWN onto the floor, you see the arches from a low angle reflecting in the dark slate floor!
        # Even better: let's do INT_41 = rotated so the 4 bays stand SIDE-BY-SIDE horizontally with the arches crowning the TOP (like a cathedral colonnade, matching user's uploaded_media_0 orientation!),
        # and INT_42 = rotated 90° so the fan chamber faces DOWN toward the glossy dark slate floor casting glowing arch reflections!
        sc.view_settings.exposure = -1.96
        add_quad_mesh(sc, "Quad_Rot90_Colonnade", verts_m, faces, m_clay, rotate_y_deg=-90.0)
        # Under rotate_y_deg=-90: old (x, y, z) -> (cx - (z - cz), y, (x - (-148))) -> X_span ~ [-156..+91], Y ~ [-186..+30], Z ~ [0..231.2] (old -X fan face sits at Z=0!)
        # Wait: let's inspect exact orientation: old +Y (+30 rear) is at Y=+30, old -X (-148 fan arches) sits at Z=0, old -Y (-186 front) sits at Y=-186!
        # Wait: looking from Y = +460 low near the floor (Z=65) shows the 4 vaulted bays side-by-side horizontally!
        # Actually, for the arches to face the camera cleanly like user's uploaded_media_0 (lying horizontally on the front ribbed wall, wrapped S-curve roof on top, arches spanning left-to-right!),
        # that's rotating around X by -90° (so old -Y front wall sits on floor Z=0, old +Y rear-S-curve sits at TOP Z=216, old +Z stacks horizontally!) -> wait: rotate_z + rotate_x!
        # Let's build that exact orientation cleanly right here using direct vertex transform:
        bpy.data.objects.remove(bpy.data.objects["Quad_Rot90_Colonnade"], do_unlink=True)
        # Exact cathedral-viaduct pose: old -Y (front) -> bottom Z=0; old +Y (rear S-curve) -> TOP Z=216;
        # old +Z (4 bays) -> horizontal left-to-right along X! old -X (fan arches) -> facing FRONT (-Y) toward camera!
        v_col = [((z - 123.3 * MM), (x + 32.4 * MM), (y + 186.0 * MM)) for (x, y, z) in verts_m]
        me = bpy.data.meshes.new("Quad_ArchViaduct")
        me.from_pydata(v_col, [], faces)
        me.update()
        ob = bpy.data.objects.new("Quad_ArchViaduct", me)
        sc.collection.objects.link(ob)
        ob.data.materials.append(m_clay)
        # Now X in [-123.3, +123.3] (4 bays side-by-side!), Y in [-115.6, +115.6] (fan arches face -Y!), Z in [0, 216] (S-curve canopy at TOP!)
        setup_rig(sc, (-880, -960, 820), (0, -40, 108), (+960, -880, 260), (0, +920, 780),
                  key_e=44.0, fill_e=7.5, rim_e=24.0, strip_loc_mm=(0, -560, 160), strip_tgt_mm=(0, +40, 110), strip_e=18.0)
        for bi in range(4):
            zf, zs, zc, zm = BAYS[bi]
            bx_c = zm - 123.3
            add_soft_bounce(sc, f"ViaductGlow_B{bi}", (bx_c, +18.0, 96.0), 0.16, (1.00, 0.94, 0.85), radius_mm=38.0)
            add_soft_bounce(sc, f"ViaductFin_B{bi}",  (bx_c, -26.0, 32.0), 0.11, (1.00, 0.95, 0.88), radius_mm=28.0)
        shoot(sc, cam_o, cam_d, plate_key, (-120.0, -640.0, 128.0), (0.0, -20.0, 106.0), lens_mm=90.0)

    elif plate_key == "INT_42":
        # CREATIVE 90-DEG ROTATED ARCHES FACING DOWNWARD INTO DARK SLATE FLOOR REFLECTION (monumental low-angle!)
        # Flip the viaduct pose vertically: old +Y (S-curve canopy) at Z=0, old -Y (fins) at TOP Z=216,
        # OR arches facing DOWN (camera low looking UP under the sweeping inverted-catenary vaults & glowing S-lattices!)
        sc.view_settings.exposure = -1.94
        v_col = [((z - 123.3 * MM), (x + 32.4 * MM), (30.0 * MM - y)) for (x, y, z) in verts_m]
        me = bpy.data.meshes.new("Quad_ArchInverted")
        me.from_pydata(v_col, [], faces)
        me.update()
        ob = bpy.data.objects.new("Quad_ArchInverted", me)
        sc.collection.objects.link(ob)
        ob.data.materials.append(m_clay)
        # Now X in [-123.3, +123.3] (4 bays side-by-side!), Y in [-115.6, +115.6] (fan arches face -Y!),
        # Z=0 is the rear S-curve edge and Z=216 is the front wall — so the pointed catenary arches point DOWNWARD toward the floor like stalactite vaults!
        setup_rig(sc, (+880, -960, 780), (0, -30, 108), (-960, -880, 260), (0, +920, 780),
                  key_e=44.0, fill_e=7.5, rim_e=24.0, strip_loc_mm=(0, -540, 140), strip_tgt_mm=(0, +30, 110), strip_e=18.0)
        for bi in range(4):
            zf, zs, zc, zm = BAYS[bi]
            bx_c = zm - 123.3
            add_soft_bounce(sc, f"VaultGlow_B{bi}", (bx_c, +18.0, 118.0), 0.17, (1.00, 0.94, 0.85), radius_mm=38.0)
            add_soft_bounce(sc, f"VaultFin_B{bi}",  (bx_c, -26.0, 182.0), 0.12, (1.00, 0.95, 0.88), radius_mm=28.0)
        shoot(sc, cam_o, cam_d, plate_key, (+165.0, -610.0, 88.0), (0.0, -25.0, 108.0), lens_mm=88.0)

    # =========================================================================
    # BESPOKE FRAME 10 CLOSER CANDIDATES (CLOSER_10A..10D)
    # =========================================================================
    elif plate_key == "CLOSER_10A":
        # 10A — LOW-ANGLE MONOLITH + GLOWING CATHEDRAL CORE ("Cathedral Lantern")
        sc.view_settings.exposure = -2.26
        add_quad_mesh(sc, "Quad", verts_m, faces, m_clay)
        add_area_light(sc, "Lantern_EdgeKey", (-1150, +980, 420), (-75, -55, 130), 22.0, 0.55, 1.10, (1.00, 0.94, 0.86), spread_deg=38.0)
        add_area_light(sc, "Lantern_TopRim",  (+380, +1150, 780), (-55, -75, 180), 28.0, 0.90, 0.45, (0.94, 0.96, 1.00), spread_deg=42.0)
        add_area_light(sc, "Lantern_LowFill", (-1050, -680, 180), (-75, -80, 120),  3.0, 1.60, 1.20, (0.80, 0.88, 1.00), spread_deg=95.0)
        for bi in range(4):
            zf, zs, zc, zm = BAYS[bi]
            add_soft_bounce(sc, f"CoreFin_B{bi}", (-52.0, -152.0, zm + 4.0), 1.45, (1.00, 0.88, 0.70), radius_mm=30.0)
            add_soft_bounce(sc, f"CoreMid_B{bi}", (+16.0,  -92.0, zm + 3.0), 1.05, (1.00, 0.90, 0.74), radius_mm=38.0)
        shoot(sc, cam_o, cam_d, plate_key, (-465.0, +380.0, 56.0), (-58.0, -70.0, 128.0), lens_mm=74.0)

    elif plate_key == "CLOSER_10A_OMINOUS":
        # 10A EXACT EXPOSURE MATCH TO FRAMES 1-9 (rich deep molten orange, brooding raking shadows, NOT underexposed!)
        sc.view_settings.exposure = -2.14
        sc.world.node_tree.nodes.get("Background").inputs["Strength"].default_value = 0.22
        add_quad_mesh(sc, "Quad", verts_m, faces, m_clay)
        add_area_light(sc, "LanOm_GrazingKey", (+580, +1150, 680), (-62, -64, 130), 22.0, 0.72, 0.90, (1.00, 0.92, 0.82), spread_deg=54.0)
        add_area_light(sc, "LanOm_EdgeKiss",   (-1220, -420, 420), (-112, -82, 140), 12.0, 0.48, 0.90, (1.00, 0.91, 0.80), spread_deg=50.0)
        add_area_light(sc, "LanOm_Fill",       (-1050, -680, 220), (-75, -75, 120),   2.2, 1.60, 1.20, (0.82, 0.90, 1.00), spread_deg=95.0)
        for bi in range(4):
            zf, zs, zc, zm = BAYS[bi]
            add_soft_bounce(sc, f"LanOmFin_B{bi}", (-54.0, -156.0, zm + 3.0), 0.72, (1.00, 0.84, 0.64), radius_mm=28.0)
            add_soft_bounce(sc, f"LanOmMid_B{bi}", (+22.0, -100.0, zm + 2.0), 0.22, (1.00, 0.86, 0.68), radius_mm=34.0)
        shoot(sc, cam_o, cam_d, plate_key, (-465.0, +380.0, 56.0), (-58.0, -70.0, 128.0), lens_mm=74.0)

    elif plate_key == "CLOSER_10B":
        # 10B — LEICA / PORSCHE GRAZING RIM-LIGHT SILHOUETTE
        sc.view_settings.exposure = -2.42
        add_quad_mesh(sc, "Quad", verts_m, faces, m_clay)
        add_area_light(sc, "Leica_SpineStrip", (+280, +1150, 740), (-68, -60, 155), 48.0, 0.28, 1.25, (1.00, 0.95, 0.88), spread_deg=28.0)
        add_area_light(sc, "Leica_ArchRazor",  (-1180, -320, 340), (-105, -90, 130), 26.0, 0.32, 0.95, (1.00, 0.93, 0.84), spread_deg=30.0)
        add_area_light(sc, "Leica_HintFill",   (-980, +980, 220),  (-65, -70, 120),  2.2, 1.60, 1.20, (0.82, 0.90, 1.00), spread_deg=90.0)
        for bi in range(4):
            zf, zs, zc, zm = BAYS[bi]
            add_soft_bounce(sc, f"Ember_B{bi}", (-48.0, -148.0, zm + 3.0), 0.72, (1.00, 0.86, 0.68), radius_mm=30.0)
        shoot(sc, cam_o, cam_d, plate_key, (-515.0, +335.0, 192.0), (-62.0, -68.0, 132.0), lens_mm=84.0)

    elif plate_key == "CLOSER_10C":
        # 10C — HEROIC 118MM TELEPHOTO TIGHT ARCHITECTURAL MONUMENT
        sc.view_settings.exposure = -2.20
        add_quad_mesh(sc, "Quad", verts_m, faces, m_clay)
        add_area_light(sc, "Mono_Key",  (-1080, +960, 480), (-70, -62, 135), 26.0, 0.75, 0.90, (1.00, 0.95, 0.88), spread_deg=44.0)
        add_area_light(sc, "Mono_Rim",  (+420, +1100, 760), (-50, -75, 165), 24.0, 0.85, 0.55, (0.92, 0.95, 1.00), spread_deg=48.0)
        add_area_light(sc, "Mono_Fill", (-1050, -620, 220), (-75, -75, 120),  3.8, 1.60, 1.30, (0.82, 0.90, 1.00), spread_deg=100.0)
        for bi in range(4):
            zf, zs, zc, zm = BAYS[bi]
            add_soft_bounce(sc, f"MonoGlow_B{bi}", (-46.0, -150.0, zm + 3.0), 1.15, (1.00, 0.90, 0.74), radius_mm=32.0)
            add_soft_bounce(sc, f"MonoMid_B{bi}",  (+18.0,  -88.0, zm + 2.0), 0.75, (1.00, 0.92, 0.78), radius_mm=38.0)
        shoot(sc, cam_o, cam_d, plate_key, (-605.0, +475.0, 88.0), (-58.0, -70.0, 126.0), lens_mm=118.0)

    elif plate_key == "CLOSER_10C_OMINOUS":
        # 10C EXACT EXPOSURE MATCH TO FRAMES 1-9 (rich molten burnt orange matching INT_11/INT_14/INT_19/INT_21,
        # brooding grazing shadows down the wrapped S-curve, glowing scimitar core — NOT underexposed!)
        sc.view_settings.exposure = -2.14
        sc.world.node_tree.nodes.get("Background").inputs["Strength"].default_value = 0.22
        add_quad_mesh(sc, "Quad", verts_m, faces, m_clay)
        add_area_light(sc, "Om_GrazingKey", (+580, +1150, 680), (-62, -64, 130), 22.0, 0.72, 0.90, (1.00, 0.92, 0.82), spread_deg=54.0)
        add_area_light(sc, "Om_EdgeKiss",   (-1220, -420, 420), (-110, -80, 140), 12.0, 0.48, 0.90, (1.00, 0.91, 0.80), spread_deg=50.0)
        add_area_light(sc, "Om_Fill",       (-1050, -680, 220), (-75, -75, 120),   2.2, 1.60, 1.20, (0.82, 0.90, 1.00), spread_deg=95.0)
        for bi in range(4):
            zf, zs, zc, zm = BAYS[bi]
            add_soft_bounce(sc, f"OmFin_B{bi}", (-54.0, -156.0, zm + 3.0), 0.72, (1.00, 0.84, 0.64), radius_mm=28.0)
            add_soft_bounce(sc, f"OmMid_B{bi}", (+22.0, -100.0, zm + 2.0), 0.22, (1.00, 0.86, 0.68), radius_mm=34.0)
        shoot(sc, cam_o, cam_d, plate_key, (-605.0, +475.0, 82.0), (-58.0, -70.0, 128.0), lens_mm=118.0)

    elif plate_key == "CLOSER_10C_DARK":
        # 10C ULTRA-OMINOUS (Monolith Out of Darkness): Pure brooding shadow monolith emerging from obsidian black!
        sc.view_settings.exposure = -2.52
        sc.world.node_tree.nodes.get("Background").inputs["Strength"].default_value = 0.06
        add_quad_mesh(sc, "Quad", verts_m, faces, m_clay)
        add_area_light(sc, "Dk_GrazingKey", (+740, +1120, 740), (-64, -64, 134), 13.0, 0.65, 0.85, (1.00, 0.88, 0.74), spread_deg=52.0)
        add_area_light(sc, "Dk_EdgeKiss",   (-1280, -560, 460), (-115, -85, 145), 6.0, 0.40, 0.85, (1.00, 0.86, 0.72), spread_deg=48.0)
        for bi in range(4):
            zf, zs, zc, zm = BAYS[bi]
            add_soft_bounce(sc, f"DkFin_B{bi}", (-56.0, -160.0, zm + 3.0), 0.30, (1.00, 0.74, 0.48), radius_mm=24.0)
            add_soft_bounce(sc, f"DkMid_B{bi}", (+24.0, -106.0, zm + 2.0), 0.07, (1.00, 0.76, 0.52), radius_mm=30.0)
        shoot(sc, cam_o, cam_d, plate_key, (-605.0, +475.0, 74.0), (-58.0, -70.0, 128.0), lens_mm=118.0)

    elif plate_key == "CLOSER_10D":
        # 10D — ASSEMBLED STEALTH REVEAL: Matte Obsidian Merged Cosh-Catenary Bezel + Molten Burnt-Orange Gaudí Interior Glowing Through the 80% Louvers!
        sc.view_settings.exposure = -2.16
        add_quad_mesh(sc, "Quad_Body", verts_m, faces, m_clay)
        bv, bf = load_fascia_stl_asm(QUAD_BEZEL_STL, -158.0, 246.6)
        m_obs = make_matte_obsidian_asa()
        me_b = bpy.data.meshes.new("Quad_ObsidianBezel")
        me_b.from_pydata(bv, [], bf)
        me_b.update()
        ob_b = bpy.data.objects.new("Quad_ObsidianBezel", me_b)
        sc.collection.objects.link(ob_b)
        ob_b.data.materials.append(m_obs)
        quad_guard_stl = QUAD_BEZEL_STL.replace("_Side40PPI_Bezel.stl", "_Orange_FilterGuard.stl")
        if os.path.exists(quad_guard_stl):
            gv, gf = load_fascia_stl_asm(quad_guard_stl, -151.4, 246.6)
            me_g = bpy.data.meshes.new("Quad_OrangeGuard")
            me_g.from_pydata(gv, [], gf)
            me_g.update()
            ob_g = bpy.data.objects.new("Quad_OrangeGuard", me_g)
            sc.collection.objects.link(ob_g)
            ob_g.data.materials.append(m_clay)
        add_area_light(sc, "Stealth_Key",   (-1050, -980, 480), (-60, -95, 130), 34.0, 0.85, 0.75, (1.00, 0.96, 0.90), spread_deg=46.0)
        add_area_light(sc, "Stealth_Rim",   (+680, +920, 760),  (-35, -90, 150), 28.0, 0.90, 0.55, (0.90, 0.95, 1.00), spread_deg=50.0)
        add_area_light(sc, "Stealth_Fill",  (+880, -920, 260),  (-35, -90, 125),  5.5, 1.60, 1.30, (0.82, 0.90, 1.00), spread_deg=105.0)
        for bi in range(4):
            zf, zs, zc, zm = BAYS[bi]
            add_soft_bounce(sc, f"GrillGlow_B{bi}", (-56.0, -138.0, zm + 3.0), 1.65, (1.00, 0.88, 0.68), radius_mm=34.0)
            add_soft_bounce(sc, f"GrillDeep_B{bi}", (+14.0,  -86.0, zm + 2.0), 1.05, (1.00, 0.90, 0.74), radius_mm=40.0)
        shoot(sc, cam_o, cam_d, plate_key, (-515.0, -455.0, 96.0), (-44.0, -92.0, 124.0), lens_mm=84.0)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--plates", default="all")
    ap.add_argument("--samples", type=int, default=112)
    ap.add_argument("--res", default="3464x3464")
    ap.add_argument("--backend", default="OPTIX", choices=["OPTIX", "CUDA"])
    args = ap.parse_args(argv)

    keys = list(PLATE_SPECS.keys()) if args.plates == "all" else [x.strip().upper() for x in args.plates.split(",") if x.strip()]
    rw, rh = [int(x) for x in args.res.split("x")]
    verts_m, faces = load_binary_stl_asm(QUAD_STL, 246.6)
    print(f"[LOADED QUAD STL] {len(verts_m)} verts, {len(faces)} tris", flush=True)
    for k in keys:
        if k not in PLATE_SPECS:
            raise SystemExit(f"Unknown plate '{k}'")
        render_plate(k, verts_m, faces, args.samples, (rw, rh), backend=args.backend)


if __name__ == "__main__":
    main()
