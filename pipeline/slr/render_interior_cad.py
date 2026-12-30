#!/usr/bin/env python3
"""
10-PLATE ARCHITECTURAL INTERIOR CAD RENDER SUITE — FLAT MATTE INTERNATIONAL ORANGE (#E84A0C)
(`dgxtower_repo/pipeline/slr/render_interior_cad.py`)

Modern industrial-design clay photography (`2400x1350` retina 4:4:4 JPEGs exported into
`desktop_stack/media/interior/INT_01..10*.jpg`) of the final v2.3 Option B production STLs:
  - `INT_01`: `INT_01_upward_plenum_vaults.jpg`
  - `INT_02`: `INT_02_fan_plenum_arches.jpg`
  - `INT_03`: `INT_03_progressive_vane_cascade.jpg`
  - `INT_04`: `INT_04_mirrored_floor_ceiling_lattice.jpg`
  - `INT_05`: `INT_05_m4_nut_pods_and_bores_macro.jpg`
  - `INT_06`: `INT_06_monolithic_wing_pillar_entry.jpg`
  - `INT_07`: `INT_07_exterior_scurve_alcove_grooves.jpg`
  - `INT_08`: `INT_08_twin_arch_elevation.jpg`
  - `INT_09`: `INT_09_cutaway_vertical_section.jpg`
  - `INT_10`: `INT_10_duo_and_tower_interior_study.jpg`
"""

import argparse
import math
import os
import sys
import numpy as np
import bpy
import bmesh
from mathutils import Vector
from PIL import Image

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
ROOT = os.path.abspath(os.path.join(REPO, ".."))
RAW_DIR = os.path.join(ROOT, "video_pipeline", "renders", "interior_cad")
OUT_DIR = os.path.join(REPO, "desktop_stack", "media", "interior")
MM = 0.001

if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import render_hyperreal_4k as HR
import render_cooling_and_printlines_slr as CPL
import render_tower_slr as TWR

PLATE_SPECS = {
    "INT_01": "INT_01_upward_plenum_vaults.jpg",
    "INT_02": "INT_02_fan_plenum_arches.jpg",
    "INT_03": "INT_03_progressive_vane_cascade.jpg",
    "INT_04": "INT_04_mirrored_floor_ceiling_lattice.jpg",
    "INT_05": "INT_05_m4_nut_pods_and_bores_macro.jpg",
    "INT_06": "INT_06_monolithic_wing_pillar_entry.jpg",
    "INT_07": "INT_07_exterior_scurve_alcove_grooves.jpg",
    "INT_08": "INT_08_twin_arch_elevation.jpg",
    "INT_09": "INT_09_cutaway_vertical_section.jpg",
    "INT_10": "INT_10_duo_and_tower_interior_study.jpg",
}


def make_international_orange_clay(name="Interior_DeepSafetyOrange_ASA", rgb_lin=(0.44, 0.045, 0.0004), layer_str=0.06):
    """
    Darker, Richer Prusa/Braun Industrial Safety-Amber Orange (#C84406 -> linear (0.56, 0.060, 0.0012)):
      - Deep crevice AO (`samples=16, distance=0.022 m`, ramp `0.24 -> 1.0`) carving every chevron, S-curve rib, bore & vane root
      - Tactile industrial matte-satin ASA sheen (`Roughness = 0.56`, `Specular IOR Level = 0.22`, zero subsurface/peach lift)
      - Crisp `0.22 mm` micro-bevel + refined `0.20 mm` micro-layer normal bump (`strength = 0.06`)
    """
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


def init_interior_scene(samples=192, res=(3200, 1800), backend="OPTIX", exposure=-1.65):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    HR.configure_razor_sharp_cycles(sc, samples=samples, res=res)
    sc.cycles.adaptive_threshold = 0.006
    sc.cycles.max_bounces = 12
    sc.cycles.diffuse_bounces = 6
    sc.cycles.glossy_bounces = 6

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

    # Dark charcoal #0E1014 studio cyclorama sweep (sRGB #0E1014 -> linear ~(0.0044, 0.0052, 0.0069))
    world = bpy.data.worlds.new("InteriorStudioWorld")
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.0044, 0.0052, 0.0069, 1.0)
    bg.inputs["Strength"].default_value = 0.32

    # Matte dark-slate subtly reflective studio floor (Hasselblad architectural tabletop look!)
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

    cam_d = bpy.data.cameras.new("InteriorCam")
    cam_d.clip_start = 0.002
    cam_d.clip_end = 50.0
    cam_d.dof.use_dof = False  # Focus-stacked f/16 razor-sharp front-to-back!
    cam_o = bpy.data.objects.new("InteriorCam", cam_d)
    sc.collection.objects.link(cam_o)
    sc.camera = cam_o
    return sc, cam_o, cam_d


def add_area_light(sc, name, loc_mm, tgt_mm, energy, sx_m, sy_m, color, spread_deg=85.0):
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


def add_soft_bounce(sc, name, loc_mm, energy, color, radius_mm=55.0):
    ld = bpy.data.lights.new(name, type="POINT")
    ld.energy = energy
    ld.color = color
    ld.shadow_soft_size = radius_mm * MM
    lo = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(lo)
    lo.location = Vector(loc_mm) * MM
    return lo


def shoot_interior(sc, cam_o, cam_d, plate_key, loc_mm, tgt_mm, lens_mm=34.0):
    os.makedirs(RAW_DIR, exist_ok=True)
    os.makedirs(OUT_DIR, exist_ok=True)
    jpg_name = PLATE_SPECS[plate_key]
    cam_d.lens = lens_mm
    cam_o.location = Vector(loc_mm) * MM
    tgt = Vector(tgt_mm) * MM
    cam_o.rotation_euler = (tgt - cam_o.location).to_track_quat("-Z", "Y").to_euler()

    png_path = os.path.join(RAW_DIR, os.path.splitext(jpg_name)[0] + ".png")
    sc.render.filepath = png_path
    bpy.ops.render.render(write_still=True)

    im = Image.open(png_path).convert("RGB")
    if im.size != (2400, 1350):
        im = im.resize((2400, 1350), Image.Resampling.LANCZOS)
    jpg_path = os.path.join(OUT_DIR, jpg_name)
    im.save(jpg_path, "JPEG", quality=94, subsampling=0, optimize=True)
    print(f"[INTERIOR DONE] {jpg_path} ({os.path.getsize(jpg_path)/1024:.0f} KB)", flush=True)


def setup_hasselblad_rig(sc, key_loc_mm, tgt_mm, fill_loc_mm, rim_loc_mm,
                         key_e=48.0, fill_e=7.5, rim_e=26.0, strip_loc_mm=None, strip_tgt_mm=None, strip_e=14.0):
    """
    Hasselblad Architectural Sculptural Lighting Rig:
      1. Grazing/Raking Key Softbox (spread=58 deg, 5000K warm-neutral) positioned 40-55 deg cross-raking
         so every bevel, S-curve rib, circular bore & ceiling relief catches a crisp edge & deep dark-orange shadow!
      2. Low cool-neutral shadow fill (NO flat front washout!) preserving deep industrial orange chiaroscuro.
      3. Crisp 6000K hairlight rim behind/above the opposite silhouette carving the orange monolith off #0E1014.
      4. Optional narrow grazing skylight/interior strip light aimed cleanly through fan arches / bay openings.
    """
    def _far_pos(pt_mm, tgt_p, min_dist_mm=1650.0):
        v = Vector(pt_mm) - Vector(tgt_p)
        L = v.length
        if L < min_dist_mm and L > 1e-3:
            return tuple(Vector(tgt_p) + v * (min_dist_mm / L))
        return pt_mm

    k_pos = _far_pos(key_loc_mm,  tgt_mm, 1650.0)
    f_pos = _far_pos(fill_loc_mm, tgt_mm, 1950.0)
    r_pos = _far_pos(rim_loc_mm,  tgt_mm, 1650.0)

    add_area_light(sc, "Hass_RakeKey",  k_pos, tgt_mm, key_e,  0.95, 0.70, (1.00, 0.95, 0.89), spread_deg=58.0)
    add_area_light(sc, "Hass_CoolFill", f_pos, tgt_mm, fill_e, 1.80, 1.40, (0.82, 0.90, 1.00), spread_deg=110.0)
    add_area_light(sc, "Hass_HairRim",  r_pos, tgt_mm, rim_e,  0.85, 0.55, (0.90, 0.95, 1.00), spread_deg=54.0)
    if strip_loc_mm is not None and strip_tgt_mm is not None:
        s_pos = _far_pos(strip_loc_mm, strip_tgt_mm, 950.0)
        add_area_light(sc, "Hass_SkylightStrip", s_pos, strip_tgt_mm, strip_e * 0.55, 0.22, 0.70, (1.00, 0.96, 0.90), spread_deg=54.0)


def render_interior_plate(plate_key: str, samples: int, res: tuple, backend: str = "OPTIX"):
    sc, cam_o, cam_d = init_interior_scene(samples=samples, res=res, backend=backend, exposure=-1.65)
    m_clay = make_international_orange_clay("Interior_DeepSafetyOrange_ASA", rgb_lin=(0.44, 0.045, 0.0004), layer_str=0.06)
    m_clay_hi = make_international_orange_clay("Interior_DeepSafetyOrange_ASA2", rgb_lin=(0.46, 0.048, 0.0005), layer_str=0.06)

    quad_tm = HR.load_body("quad/DGX_Stack_Quad_Monolith_Body.stl", 246.6)

    if plate_key == "INT_01":
        HR.add_mesh("Quad_Interior", quad_tm, m_clay, (0, 0, 0))
        setup_hasselblad_rig(
            sc,
            key_loc_mm=(-850, -520, 920), tgt_mm=(-105, -112, 165),
            fill_loc_mm=(-420, +680, 120), rim_loc_mm=(+420, +720, 820),
            key_e=52.0, fill_e=7.5, rim_e=28.0,
            strip_loc_mm=(-580, -120, 480), strip_tgt_mm=(-80, -110, 150), strip_e=12.0,
        )
        shoot_interior(sc, cam_o, cam_d, plate_key, (-216, -138, 16), (-90, -108, 196), lens_mm=22.0)

    elif plate_key == "INT_02":
        HR.add_mesh("Quad_Interior", quad_tm, m_clay, (0, 0, 0))
        setup_hasselblad_rig(
            sc,
            key_loc_mm=(-950, -980, 760), tgt_mm=(-105, -106, 124),
            fill_loc_mm=(-680, +820, 260), rim_loc_mm=(+540, +760, 720),
            key_e=54.0, fill_e=8.0, rim_e=30.0,
            strip_loc_mm=(-720, -120, 320), strip_tgt_mm=(-60, -110, 124), strip_e=10.0,
        )
        shoot_interior(sc, cam_o, cam_d, plate_key, (-580, -280, 120), (-100, -104, 124), lens_mm=46.0)

    elif plate_key == "INT_03":
        qb3 = HR.add_mesh("Quad_VaneCascade", quad_tm, m_clay, (0, 0, 0))
        CPL.slice_mesh_cutaway(qb3, y_cut_local_mm=-181.5, keep_y_gt=True)
        setup_hasselblad_rig(
            sc,
            key_loc_mm=(-920, -780, 680), tgt_mm=(-10, -160, 108),
            fill_loc_mm=(+680, -900, 180), rim_loc_mm=(+480, +680, 620),
            key_e=52.0, fill_e=7.5, rim_e=28.0,
            strip_loc_mm=(-580, -220, 260), strip_tgt_mm=(+30, -160, 110), strip_e=14.0,
        )
        shoot_interior(sc, cam_o, cam_d, plate_key, (-215.0, -375.0, 96.0), (+18.0, -156.0, 118.0), lens_mm=46.0)

    elif plate_key == "INT_04":
        HR.add_mesh("Quad_Interior", quad_tm, m_clay, (0, 0, 0))
        setup_hasselblad_rig(
            sc,
            key_loc_mm=(-1050, -320, 520), tgt_mm=(0, -85, 153),
            fill_loc_mm=(+320, +1150, 320), rim_loc_mm=(-820, -560, 280),
            key_e=58.0, fill_e=9.0, rim_e=24.0,
            strip_loc_mm=(-480, -145, 220), strip_tgt_mm=(+10, -140, 153), strip_e=16.0,
        )
        # Grazing interior micro-skylight raking across the ceiling & floor chevrons from the left fan arch!
        add_soft_bounce(sc, "GrazingArch_Glow", (-76, -154, 156.0), 0.14, (1.00, 0.96, 0.90), radius_mm=34.0)
        add_soft_bounce(sc, "RearCool_Touch",   (+24,  +55, 152.0), 0.06, (0.86, 0.92, 1.00), radius_mm=55.0)
        shoot_interior(sc, cam_o, cam_d, plate_key, (-6.0, +104.0, 153.35), (+4.0, -148.0, 153.35), lens_mm=26.0)

    elif plate_key == "INT_05":
        HR.add_mesh("Quad_Interior", quad_tm, m_clay, (0, 0, 0))
        setup_hasselblad_rig(
            sc,
            key_loc_mm=(-820, -760, 680), tgt_mm=(-120, -68.5, 122),
            fill_loc_mm=(-720, +620, 220), rim_loc_mm=(+280, +580, 680),
            key_e=50.0, fill_e=7.5, rim_e=26.0,
            strip_loc_mm=(-520, -150, 280), strip_tgt_mm=(-118, -68.5, 122), strip_e=10.0,
        )
        shoot_interior(sc, cam_o, cam_d, plate_key, (-325, -138, 134), (-118, -68.5, 122), lens_mm=68.0)

    elif plate_key == "INT_06":
        HR.add_mesh("Quad_Interior", quad_tm, m_clay, (0, 0, 0))
        setup_hasselblad_rig(
            sc,
            key_loc_mm=(-1050, -340, 480), tgt_mm=(-65, -148, 94),
            fill_loc_mm=(+480, +980, 280), rim_loc_mm=(-820, -620, 260),
            key_e=56.0, fill_e=8.5, rim_e=24.0,
            strip_loc_mm=(-480, -150, 160), strip_tgt_mm=(-40, -148, 94), strip_e=16.0,
        )
        add_soft_bounce(sc, "GrazingPortal_Glow", (-88, -152, 96.0), 0.14, (1.00, 0.96, 0.90), radius_mm=34.0)
        add_soft_bounce(sc, "RearBay_Cool",       (+32,  -40, 92.0), 0.05, (0.86, 0.92, 1.00), radius_mm=50.0)
        shoot_interior(sc, cam_o, cam_d, plate_key, (+58.0, +72.0, 92.8), (-76.0, -148.0, 93.0), lens_mm=30.0)

    elif plate_key == "INT_07":
        # Elevated architectural study showcasing BOTH Option 2 38° diagonal top-deck pinstripes AND wrapped S-curve V-grooves!
        HR.add_mesh("Quad_Interior", quad_tm, m_clay, (0, 0, 0))
        setup_hasselblad_rig(
            sc,
            key_loc_mm=(-880, +980, 960), tgt_mm=(-72, -62, 145),
            fill_loc_mm=(-1050, -560, 320), rim_loc_mm=(+640, +880, 820),
            key_e=56.0, fill_e=8.5, rim_e=28.0,
        )
        shoot_interior(sc, cam_o, cam_d, plate_key, (-510, +345, 325), (-68, -68, 134), lens_mm=48.0)

    elif plate_key == "INT_08":
        HR.add_mesh("Quad_Interior", quad_tm, m_clay, (0, 0, 0))
        setup_hasselblad_rig(
            sc,
            key_loc_mm=(-980, -820, 860), tgt_mm=(-104, -121, 130),
            fill_loc_mm=(-960, +680, 240), rim_loc_mm=(+480, -121, 780),
            key_e=54.0, fill_e=8.0, rim_e=28.0,
            strip_loc_mm=(-640, -121, 360), strip_tgt_mm=(-80, -121, 130), strip_e=10.0,
        )
        shoot_interior(sc, cam_o, cam_d, plate_key, (-605, -121.0, 52.0), (-102, -121.0, 132.0), lens_mm=46.0)

    elif plate_key == "INT_09":
        qb = HR.add_mesh("Quad_Cutaway", quad_tm, m_clay, (0, 0, 0))
        CPL.slice_mesh_cutaway(qb, y_cut_local_mm=-180.5, keep_y_gt=True)
        setup_hasselblad_rig(
            sc,
            key_loc_mm=(-960, -1020, 860), tgt_mm=(-28, -92, 123),
            fill_loc_mm=(+980, -840, 320), rim_loc_mm=(+460, +920, 780),
            key_e=56.0, fill_e=8.5, rim_e=30.0,
            strip_loc_mm=(-580, -320, 340), strip_tgt_mm=(+10, -110, 123), strip_e=12.0,
        )
        shoot_interior(sc, cam_o, cam_d, plate_key, (-262, -740, 182), (-28, -88, 123), lens_mm=52.0)

    elif plate_key == "INT_10":
        duo_tm = HR.load_body("duo/DGX_Stack_Duo_Monolith_Body.stl", 128.0)
        twr_tm = TWR.load_tower_stl("GB10_Airflow_Case_Body.stl")

        r_duo = bpy.data.objects.new("Int10_DuoRoot", None)
        sc.collection.objects.link(r_duo)
        r_duo.location = (-145.0 * MM, 0.0, 0.0)
        r_duo.rotation_euler = (0.0, 0.0, math.radians(-128.0))
        d_ob = HR.add_mesh("Int10_DuoBody", duo_tm, m_clay, (+32.0, +76.0, 0.0))
        d_ob.parent = r_duo

        r_twr = bpy.data.objects.new("Int10_TwrRoot", None)
        sc.collection.objects.link(r_twr)
        r_twr.location = (+168.0 * MM, -10.0 * MM, -3.2 * MM)
        r_twr.rotation_euler = (0.0, 0.0, math.radians(-162.0))
        t_ob = HR.add_mesh("Int10_TwrBody", twr_tm, m_clay_hi, (-127.0, -108.0, 0.0))
        t_ob.parent = r_twr

        setup_hasselblad_rig(
            sc,
            key_loc_mm=(-980, -1050, 980), tgt_mm=(0, 0, 80),
            fill_loc_mm=(+1100, -780, 380), rim_loc_mm=(+120, +1100, 860),
            key_e=58.0, fill_e=9.0, rim_e=32.0,
        )
        shoot_interior(sc, cam_o, cam_d, plate_key, (0, -785, 330), (0, -5, 78), lens_mm=50.0)


def resolve_plate_key(raw: str) -> str:
    s = raw.strip()
    if s.upper() in PLATE_SPECS:
        return s.upper()
    for k, fn in PLATE_SPECS.items():
        if s == fn or s == os.path.splitext(fn)[0] or s.lower() in fn.lower():
            return k
    raise SystemExit(f"Unknown plate '{raw}'. Expected one of {list(PLATE_SPECS.keys())}")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--plate", default=None)
    ap.add_argument("--plates", default=None, help="Comma-separated list e.g. INT_01,INT_02")
    ap.add_argument("--samples", type=int, default=256)
    ap.add_argument("--res", default="3200x1800")
    ap.add_argument("--backend", default="OPTIX", choices=["OPTIX", "CUDA"])
    args = ap.parse_args(argv)

    raw_list = []
    if args.plates:
        raw_list.extend([x for x in args.plates.split(",") if x.strip()])
    if args.plate:
        raw_list.append(args.plate)
    if not raw_list:
        raw_list = list(PLATE_SPECS.keys())

    rw, rh = [int(x) for x in args.res.split("x")]
    for rp in raw_list:
        pk = resolve_plate_key(rp)
        render_interior_plate(pk, args.samples, (rw, rh), backend=args.backend)


if __name__ == "__main__":
    main()
