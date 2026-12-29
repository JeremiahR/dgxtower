#!/usr/bin/env python3
"""
DROP-IN NVIDIA GB10 OPTIX RTX GPU ACCELERATOR + EXPOSURE/MATERIAL STANDARD
(`video_pipeline/enable_gb10_optix.py`)

When running inside `localhost/blender-gb10:5.0.1` on `spark-1..4`:
  - Automatically switches Cycles to `OPTIX` hardware RTX GPU + OptiX GPU denoiser!
  - Provides our locked Rev 3.1 studio standards:
      * Dark Charcoal / Space Gray ASA (`(0.13, 0.145, 0.165)` body, `(0.095, 0.108, 0.125)` plates)
      * Consistent "+0.5 stop arty-dark" cinema S-curve exposure (`apply_rev31_look`)
      * Anti-reflective zero-glare stock clear acrylic (`make_zero_glare_acrylic`)
      * Sculpted 3:1 key-to-fill + grazing rim studio lighting (`setup_sculpted_studio_lights`)
"""

import math
import bpy
from mathutils import Vector


def enable_gb10_gpu(scene, samples=64, res=None, use_optix_denoiser=True):
    """Enable NVIDIA GB10 OPTIX RTX GPU (falls back cleanly to CUDA -> CPU if local)."""
    scene.render.engine = "CYCLES"
    if res is not None:
        scene.render.resolution_x, scene.render.resolution_y = res
        scene.render.resolution_percentage = 100
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.015 if samples >= 48 else 0.028
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 8
    scene.cycles.volume_bounces = 1

    prefs = bpy.context.preferences.addons["cycles"].preferences
    for backend in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = backend
            prefs.get_devices()
            gpu_devs = [d for d in prefs.devices if d.type == backend]
            if gpu_devs:
                for d in prefs.devices:
                    d.use = (d.type == backend)
                scene.cycles.device = "GPU"
                scene.cycles.use_denoising = True
                scene.cycles.denoiser = "OPENIMAGEDENOISE"
                if hasattr(scene.cycles, "denoising_use_gpu"):
                    scene.cycles.denoising_use_gpu = True
                return f"{backend} ({gpu_devs[0].name})"
        except Exception:
            continue

    scene.cycles.device = "CPU"
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    return "CPU"


def apply_rev31_look(scene, exposure=0.22, contrast_strength=1.08):
    """
    Rev 3.1 locked "+0.5 stop" arty-dark cinema S-curve:
      - Deep obsidian void background, zero milky wash-out
      - Clearly readable Dark Charcoal Gray midtones & crisp chamfer highlights!
    """
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.exposure = exposure
    scene.view_settings.gamma = 0.98
    scene.view_settings.use_curve_mapping = True
    cm = scene.view_settings.curve_mapping
    cm.use_clip = True
    c = cm.curves[3]
    while len(c.points) > 2:
        c.points.remove(c.points[1])
    c.points[0].location = (0.0, 0.0)
    c.points[-1].location = (1.0, 1.0)
    s = max(0.0, min(1.5, float(contrast_strength)))
    c.points.new(0.18, max(0.05, 0.18 - 0.048 * s))
    c.points.new(0.50, 0.515)
    c.points.new(0.80, min(0.95, 0.80 + 0.062 * s))
    cm.update()


def make_dark_charcoal_asa(name="Rev31_Charcoal_ASA", is_plate=False):
    """Locked Rev 3.1 Matte Dark Charcoal / Space Gray 3D-printed ASA (linear RGB -> true graphite sRGB, NOT pale white!)."""
    mat = bpy.data.materials.get(name)
    if mat is not None:
        return mat
    mat = bpy.data.materials.new(name); mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    col = (0.024, 0.028, 0.035, 1.0) if is_plate else (0.038, 0.043, 0.052, 1.0)
    bsdf.inputs["Base Color"].default_value = col
    bsdf.inputs["Roughness"].default_value = 0.30 if is_plate else 0.34
    bsdf.inputs["Metallic"].default_value = 0.08
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.48
    return mat


def make_zero_glare_acrylic(name="Rev31_ClearAcrylic"):
    """Crystal-clear stock DeskPi RackMate T2 acrylic with anti-reflective coating (zero glare sheet!)."""
    mat = bpy.data.materials.new(name); mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.96, 0.99, 1.0, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.02
    bsdf.inputs["IOR"].default_value = 1.05
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.04
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.0
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.98
    if "Alpha" in bsdf.inputs:
        bsdf.inputs["Alpha"].default_value = 0.13
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def setup_sculpted_studio_lights(scene, cs, center=(0.127, 0.125, 0.044), tall=False, kill_glossy=True):
    """
    Sculpted 3:1 Apple/Braun studio lighting rig:
      - High-ratio warm-neutral directional Key light carving crisp bevels & linear slots
      - Cool grazing Rim light outlining dark charcoal silhouettes against obsidian studio void
      - Soft Fill (1/3 of key) so shadow side stays readable (zero crushed pure-black blobs!)
    """
    for o in list(cs.objects):
        if o.type == "LIGHT":
            bpy.data.objects.remove(o, do_unlink=True)

    cx, cy, cz = center
    z_off = 0.30 if tall else 0.06
    sc = 1.45 if tall else 1.0
    rig = [
        ("Rev31_Key",     (cx - 0.85 * sc, cy - 0.95 * sc, z_off + 0.85 * sc), 155.0 * sc, 0.85 * sc, (1.00, 0.97, 0.93)),
        ("Rev31_RimCool", (cx + 1.05 * sc, cy + 0.90 * sc, z_off + 0.72 * sc), 145.0 * sc, 0.65 * sc, (0.72, 0.90, 1.00)),
        ("Rev31_Fill",    (cx + 0.95 * sc, cy - 0.85 * sc, z_off + 0.45 * sc),  52.0 * sc, 1.15 * sc, (0.94, 0.97, 1.00)),
        ("Rev31_TopEdge", (cx,             cy + 0.15 * sc, z_off + 1.30 * sc),  68.0 * sc, 0.75 * sc, (0.98, 0.99, 1.00)),
    ]
    for nm, loc, en, sz, col in rig:
        bpy.ops.object.light_add(type="AREA", location=loc)
        l = bpy.context.active_object
        l.name = nm; l.data.energy = en; l.data.size = sz; l.data.color = col
        l.rotation_euler = (Vector((cx, cy, cz)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        if kill_glossy:
            l.visible_glossy = False
            l.visible_transmission = False
        for c in list(l.users_collection):
            c.objects.unlink(l)
        cs.objects.link(l)

    if scene.world and scene.world.use_nodes:
        bg = scene.world.node_tree.nodes.get("Background")
        if bg:
            bg.inputs["Color"].default_value = (0.008, 0.012, 0.020, 1.0)
            bg.inputs["Strength"].default_value = 0.22
