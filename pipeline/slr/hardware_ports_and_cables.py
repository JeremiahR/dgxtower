#!/usr/bin/env python3
"""
SHARED PHYSICALLY ACCURATE REAR PORTS + CLOSED 4-NODE RING CABLING + PUNCHY COLOR GRADING
(`video_pipeline/hardware_ports_and_cables.py`)

Coordinate Convention (matching all Rev 3.0 STLs):
  - Front of 12U rack faces -Y (Y = 0 mm).
  - Rear of 12U rack faces +Y (Y = 198..240 mm).
  - Standing BEHIND the rack facing -Y (looking directly at the rear ports):
      * LEFT  of the machine = +X (high X: ~175..210 mm) -> POWER INPUTS (USB-C PD / 19V DC)
      * CENTER               = ~115..160 mm              -> HDMI, RJ-45 Ethernet, SFP+
      * RIGHT of the machine = -X (low X:  ~68..100 mm)  -> ConnectX-7 Dual QSFP28 Ring Ports!

Exact Hardware Port Order (Left -> Right looking at rear panel):
  1. NVIDIA DGX Spark / GB10:
     [Power Btn] -> [4x USB-C (leftmost = 240W PD Power)] -> [HDMI 2.1a] -> [10GbE RJ-45] -> [QSFP Port 0] [QSFP Port 1]
  2. Minisforum MS-A2 (Cluster Coordinator):
     [19V DC Barrel Power] -> [Dual 10G SFP+] -> [Dual 2.5GbE RJ-45] -> [HDMI + USB-C/A I/O]
  3. True 4-Node Closed Ring Topology:
     GB10 #1 (P0) -> GB10 #2 (P1), #2 (P0) -> #3 (P1), #3 (P0) -> #4 (P1), #4 (P0) -> #1 (P1) [CLOSES THE RING!]
"""

import math
import bpy
from mathutils import Vector

MM = 0.001


def apply_punchy_look(scene, exposure=-0.08, contrast_strength=1.0):
    """
    Eliminates the washed-out flat AgX default (pip bpy omits OCIO look presets!) by applying
    a true cinema S-curve via `view_settings.curve_mapping` + slightly richer gamma!
    Gives deep rich matte blacks, crisp metallic speculars, and vibrant glowing airflow/sunset tones.
    """
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.exposure = exposure
    scene.view_settings.gamma = 0.96
    scene.view_settings.use_curve_mapping = True
    cm = scene.view_settings.curve_mapping
    cm.use_clip = True
    c = cm.curves[3]  # Combined RGB luminance S-curve
    # Remove any extra points beyond endpoints
    while len(c.points) > 2:
        c.points.remove(c.points[1])
    c.points[0].location = (0.0, 0.0)
    c.points[-1].location = (1.0, 1.0)
    # Cinema S-curve: deepen shadows (0.20 -> 0.135) and lift crisp highlights (0.78 -> 0.855)
    s = max(0.0, min(1.5, float(contrast_strength)))
    c.points.new(0.20, max(0.05, 0.20 - 0.065 * s))
    c.points.new(0.50, 0.50)
    c.points.new(0.78, min(0.95, 0.78 + 0.072 * s))
    cm.update()
    return "AgX+SCurve"


def _make_mat(name, col, metallic=0.0, rough=0.35, emit=0.0):
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*col, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = rough
    if emit > 0.0 and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*col, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit
    return m


def _box(name, size_mm, pos_mm, mat, col):
    sx, sy, sz = size_mm
    px, py, pz = pos_mm
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=((px + sx * 0.5) * MM, (py + sy * 0.5) * MM, (pz + sz * 0.5) * MM))
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = (sx * MM, sy * MM, sz * MM)
    ob.data.materials.append(mat)
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    col.objects.link(ob)
    return ob


def _cyl(name, r_mm, d_mm, loc_mm, rot_deg, mat, col, verts=12):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=verts, radius=r_mm * MM, depth=d_mm * MM,
        location=(loc_mm[0] * MM, loc_mm[1] * MM, loc_mm[2] * MM),
        rotation=tuple(math.radians(a) for a in rot_deg),
    )
    ob = bpy.context.active_object
    ob.name = name
    ob.data.materials.append(mat)
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    col.objects.link(ob)
    return ob


def make_port_and_cable_mats():
    return {
        "io_bezel":   _make_mat("IO_Bezel_Matte",   (0.015, 0.017, 0.022), metallic=0.15, rough=0.42),
        "port_hole":  _make_mat("IO_Port_Cav",      (0.004, 0.005, 0.007), metallic=0.05, rough=0.65),
        "cage_metal": _make_mat("IO_Cage_Nickel",   (0.72,  0.75,  0.78),  metallic=0.92, rough=0.22),
        "gold_pin":   _make_mat("IO_Gold_Pin",      (0.88,  0.68,  0.22),  metallic=0.95, rough=0.22),
        "led_green":  _make_mat("IO_LED_Green",     (0.10,  0.95,  0.38),  emit=4.0),
        "led_amber":  _make_mat("IO_LED_Amber",     (1.00,  0.62,  0.08),  emit=3.5),
        "cbl_pwr":    _make_mat("Cbl_Power_Blk",    (0.014, 0.016, 0.020), metallic=0.04, rough=0.48),
        "cbl_25g":    _make_mat("Cbl_25GbE_Cobalt", (0.04,  0.38,  0.86),  metallic=0.06, rough=0.36),
        "cbl_ring":   _make_mat("Cbl_Ring_Twinax",  (0.026, 0.028, 0.034), metallic=0.12, rough=0.42),
        "boot_blk":   _make_mat("Boot_Mould_Blk",   (0.010, 0.012, 0.015), metallic=0.10, rough=0.28),
        "boot_cop":   _make_mat("Boot_QSFP_Copper", (0.86,  0.48,  0.14),  metallic=0.92, rough=0.22),
        "pull_tab":   _make_mat("QSFP_PullTab_Cyan",(0.06,  0.82,  0.96),  metallic=0.10, rough=0.30, emit=0.8),
    }


def add_realistic_gb10_model(prefix, z_bay_mm, col, pm=None, thermal_mat=None, dx_mm=0.0, dy_mm=0.0, parent=None, add_ports=True):
    """
    Photorealistic NVIDIA DGX Spark (GB10) 3D Hardware Model (150 x 148 x 50.5 mm, seated at X=52..202, Y=50.5..198.5, Z=z_bay+15.5..66.0):
      - Iconic brushed champagne-gold anodized aluminum unibody lid & sculpted beveled body
      - Signature stepped diamond/chevron sculpted front & side intake fascia over dark recessed plenum
      - Subtle NVIDIA emerald power-status micro-LED bar on front-left edge
      - Optional live thermal-load internal core glowing softly through the side/rear vents
      - Exact verified rear I/O panel (Power Btn | 4x USB-C PD | HDMI | 10GbE RJ45 | Dual ConnectX-7 QSFP28)
    """
    pm = pm or make_port_and_cable_mats()
    m_gold = _make_mat("DGX_Spark_ChampagneGold", (0.58, 0.49, 0.34), metallic=0.88, rough=0.23)
    m_dark = _make_mat("DGX_Spark_DarkCore",      (0.022, 0.025, 0.030), metallic=0.35, rough=0.45)
    m_trim = _make_mat("DGX_Spark_DarkBronze",    (0.24, 0.20, 0.14), metallic=0.85, rough=0.28)
    m_led  = _make_mat("DGX_Spark_StatusLED",     (0.18, 0.96, 0.28), emit=4.5)

    x0 = 52.0 + dx_mm
    y0 = 50.5 + dy_mm
    z0 = z_bay_mm + 15.5
    objs = []

    def mk_box(nm, sz, pos, mat):
        ob = _box(nm, sz, pos, mat, col)
        if parent is not None:
            ob.parent = parent
        objs.append(ob)
        return ob

    # Inner thermal-emitting or matte-dark core recessed 3mm inside the champagne shell
    core_mat = thermal_mat if thermal_mat is not None else m_dark
    mk_box(f"{prefix}_Core", (144.0, 144.0, 44.0), (x0 + 3.0, y0 + 2.0, z0 + 3.0), core_mat)
    # Brushed champagne-gold top & bottom machined unibody plates (iconically stepped!)
    mk_box(f"{prefix}_TopPlate", (150.0, 148.0, 7.5), (x0, y0, z0 + 43.0), m_gold)
    mk_box(f"{prefix}_BotPlate", (150.0, 148.0, 6.5), (x0, y0, z0),        m_gold)
    # Recessed dark shadow groove directly under top lid (iconic DGX Spark floating-lid seam!)
    mk_box(f"{prefix}_Seam",     (147.6, 146.4, 2.2), (x0 + 1.2, y0 + 0.8, z0 + 41.0), m_trim)
    # Sculpted champagne-gold vertical corner pillars + signature side horizontal cooling blades (4 ribs per side!)
    for sx in (x0, x0 + 144.0):
        mk_box(f"{prefix}_CF_{sx:.0f}", (6.0, 10.0, 44.0), (sx, y0, z0 + 3.0), m_gold)
        mk_box(f"{prefix}_CR_{sx:.0f}", (6.0, 10.0, 44.0), (sx, y0 + 138.0, z0 + 3.0), m_gold)
        for ri, rz in enumerate((11.0, 19.5, 28.0, 36.5)):
            mk_box(f"{prefix}_SR_{sx:.0f}_{ri}", (3.2, 128.0, 3.6), (sx + (0.0 if sx == x0 else 2.8), y0 + 10.0, z0 + rz), m_gold)
    # Signature sculpted DGX Spark front honeycomb/louver fascia (horizontal champagne micro-bars + center badge bar!)
    for fi, fz in enumerate((10.5, 17.5, 24.5, 31.5, 38.5)):
        mk_box(f"{prefix}_FR_{fi}", (138.0, 3.0, 2.8), (x0 + 6.0, y0 - 0.5, z0 + fz), m_gold)
    mk_box(f"{prefix}_Badge", (32.0, 3.4, 6.0), (x0 + 59.0, y0 - 0.8, z0 + 22.5), m_trim)
    mk_box(f"{prefix}_LED",   (12.0, 2.2, 1.6), (x0 + 12.0, y0 - 0.6, z0 + 44.2), m_led)
    # Subtle rear-face champagne surround framing the rear I/O strip cleanly
    mk_box(f"{prefix}_RearTop", (150.0, 2.6, 9.0), (x0, y0 + 145.6, z0 + 35.0), m_gold)
    mk_box(f"{prefix}_RearBot", (150.0, 2.6, 7.5), (x0, y0 + 145.6, z0 + 6.0),  m_gold)

    if add_ports and dx_mm == 0.0 and dy_mm == 0.0 and parent is None:
        add_gb10_rear_ports(prefix, z_bay_mm, col, pm)
    return objs


def add_realistic_msa2_model(prefix, z_bay_mm, col, pm=None, thermal_mat=None, dx_mm=0.0, dy_mm=0.0, parent=None, add_ports=True):
    """
    Photorealistic Minisforum MS-A2 Workstation 3D Model (189 x 196 x 48 mm, seated at X=32.5..221.5, Y=42.5..238.5, Z=z_bay+19.5..67.5):
      - Sleek gunmetal-anodized aluminum unibody with chamfered dark-titanium frame
      - Signature top perforated vent grille revealing glowing CPU thermal signature under load
      - Detailed front bezel: illuminated white ring power button + 2x USB-A + 3.5mm audio + intake slit
      - Exact verified rear I/O panel (19V DC Left | Dual 10G SFP+ | Dual 2.5GbE RJ45 | HDMI + USB)
    """
    pm = pm or make_port_and_cable_mats()
    m_gun  = _make_mat("MSA2_Gunmetal_Alu", (0.105, 0.118, 0.138), metallic=0.82, rough=0.25)
    m_trim = _make_mat("MSA2_DarkTi_Trim",  (0.042, 0.048, 0.058), metallic=0.65, rough=0.32)
    m_led  = _make_mat("MSA2_WhiteLED",     (0.92,  0.96,  1.00),  emit=4.2)

    x0 = 32.5 + dx_mm
    y0 = 42.5 + dy_mm
    z0 = z_bay_mm + 19.5
    objs = []

    def mk_box(nm, sz, pos, mat):
        ob = _box(nm, sz, pos, mat, col)
        if parent is not None:
            ob.parent = parent
        objs.append(ob)
        return ob

    # Inner chassis core (glowing thermal core when under load!)
    core_mat = thermal_mat if thermal_mat is not None else m_trim
    mk_box(f"{prefix}_Core", (181.0, 190.0, 42.0), (x0 + 4.0, y0 + 3.0, z0 + 3.0), core_mat)
    # Machined gunmetal aluminum top surround, bottom tray & side walls
    mk_box(f"{prefix}_Bot",   (189.0, 196.0, 5.5),  (x0, y0, z0), m_gun)
    mk_box(f"{prefix}_SideL", (5.0,   196.0, 48.0), (x0, y0, z0), m_gun)
    mk_box(f"{prefix}_SideR", (5.0,   196.0, 48.0), (x0 + 184.0, y0, z0), m_gun)
    # Top frame + signature perforated cooling louver deck across CPU zone!
    mk_box(f"{prefix}_TopF",  (189.0, 26.0,  5.5),  (x0, y0, z0 + 42.5), m_gun)
    mk_box(f"{prefix}_TopR",  (189.0, 26.0,  5.5),  (x0, y0 + 170.0, z0 + 42.5), m_gun)
    for ti in range(9):
        ty = y0 + 30.0 + ti * 15.5
        mk_box(f"{prefix}_TL_{ti}", (179.0, 8.5, 4.2), (x0 + 5.0, ty, z0 + 43.8), m_gun)
    # Detailed front bezel (stepped dark-titanium fascia + power button w/ LED ring + 2x USB-A + audio)
    mk_box(f"{prefix}_Front", (181.0, 3.0, 38.0), (x0 + 4.0, y0 - 0.5, z0 + 5.0), m_trim)
    mk_box(f"{prefix}_PwrLED",(9.0,   2.2, 2.2),  (x0 + 18.0, y0 - 1.0, z0 + 23.0), m_led)
    for ui, ux in enumerate((48.0, 66.0)):
        mk_box(f"{prefix}_FUSB_{ui}", (13.0, 2.2, 5.5), (x0 + ux, y0 - 0.9, z0 + 21.0), pm["cage_metal"])
        mk_box(f"{prefix}_FUSH_{ui}", (10.5, 2.0, 3.6), (x0 + ux + 1.25, y0 - 1.2, z0 + 22.0), pm["port_hole"])
    # Subtle side vent slits on both flanks
    for sx in (x0 - 0.4, x0 + 188.0):
        for si in range(3):
            mk_box(f"{prefix}_SV_{sx:.0f}_{si}", (1.4, 110.0, 3.2), (sx, y0 + 42.0, z0 + 14.0 + si * 9.0), pm["port_hole"])

    if add_ports and dx_mm == 0.0 and dy_mm == 0.0 and parent is None:
        add_msa2_rear_ports(prefix, z_bay_mm, col, pm)
    return objs


def add_gb10_rear_ports(prefix, z_bay_mm, col, pm=None):
    """
    Exact NVIDIA DGX Spark / GB10 rear faceplate (Y = 198.5mm, X in [52..202]mm).
    Left (+X) to Right (-X) looking from rear:
      Power Btn (189) | 4x USB-C (178=240W PD Power, 169, 160, 151) | HDMI (136) | 10GbE RJ45 (119) | QSFP P0 (95) | QSFP P1 (72)
    """
    pm = pm or make_port_and_cable_mats()
    y0 = 198.2
    zc = z_bay_mm + 34.0  # lower-mid rear I/O strip of the 50.5mm-tall GB10 (Z = z_bay + 15.5..66.0)
    # Recessed matte-black I/O strip + subtle top ventilation louvers
    _box(f"{prefix}_IOStrip", (142.0, 1.8, 20.0), (56.0, y0, zc - 10.0), pm["io_bezel"], col)
    # Exhaust honeycomb/slit vent strip above ports
    for vx in range(60, 194, 7):
        _box(f"{prefix}_V{vx}", (4.2, 1.4, 9.5), (vx, y0 + 0.3, zc + 13.0), pm["port_hole"], col)
    # 1. Power button (far LEFT when facing rear = X=189mm)
    _cyl(f"{prefix}_PwrBtn", 3.2, 2.2, (189.0, y0 + 1.4, zc), (90, 0, 0), pm["cage_metal"], col, verts=16)
    # 2. 4x USB-C ports (X=178 = 240W PD Power Input, X=169, 160, 151)
    for ui, ux in enumerate([178.0, 169.0, 160.0, 151.0]):
        _box(f"{prefix}_USBC_C{ui}", (7.6, 1.8, 3.6), (ux - 3.8, y0 + 0.8, zc - 1.8), pm["cage_metal"], col)
        _box(f"{prefix}_USBC_H{ui}", (5.8, 1.6, 2.0), (ux - 2.9, y0 + 1.3, zc - 1.0), pm["port_hole"], col)
    # 3. HDMI 2.1a (X=136mm)
    _box(f"{prefix}_HDMI_C", (14.5, 1.8, 5.5), (136.0 - 7.25, y0 + 0.8, zc - 2.75), pm["cage_metal"], col)
    _box(f"{prefix}_HDMI_H", (12.2, 1.6, 3.5), (136.0 - 6.1,  y0 + 1.3, zc - 1.75), pm["port_hole"], col)
    # 4. RJ-45 10GbE Ethernet (X=119mm) + green/amber link LEDs
    _box(f"{prefix}_RJ45_C", (14.0, 2.0, 12.2), (119.0 - 7.0, y0 + 0.8, zc - 6.1), pm["cage_metal"], col)
    _box(f"{prefix}_RJ45_H", (11.2, 1.8, 9.2),  (119.0 - 5.6, y0 + 1.3, zc - 4.6), pm["port_hole"], col)
    _box(f"{prefix}_RJ_L1",  (1.6,  1.6, 1.6),  (119.0 - 5.2, y0 + 1.6, zc + 3.6), pm["led_green"], col)
    _box(f"{prefix}_RJ_L2",  (1.6,  1.6, 1.6),  (119.0 + 3.6, y0 + 1.6, zc + 3.6), pm["led_amber"], col)
    # 5. Dual ConnectX-7 QSFP28 200GbE / NVLink-Class Ring Cages (Port 0 = 95mm, Port 1 = 72mm on RIGHT!)
    for qi, qx in enumerate([95.0, 72.0]):
        _box(f"{prefix}_QSFP_C{qi}", (19.0, 2.6, 10.8), (qx - 9.5, y0 + 0.8, zc - 5.4), pm["cage_metal"], col)
        _box(f"{prefix}_QSFP_H{qi}", (16.4, 2.2, 8.2),  (qx - 8.2, y0 + 1.5, zc - 4.1), pm["port_hole"], col)
        _box(f"{prefix}_QSFP_L{qi}", (2.0,  1.6, 1.6),  (qx - 1.0, y0 + 1.8, zc + 5.8), pm["led_green"], col)


def add_msa2_rear_ports(prefix, z_bay_mm, col, pm=None):
    """
    Exact Minisforum MS-A2 rear faceplate (Y = 238.2mm, X in [32.5..221.5]mm).
    Left (+X) to Right (-X) looking from rear:
      19V DC Barrel (204) | Dual 10G SFP+ (178, 160) | Dual 2.5GbE RJ45 (138, 120) | HDMI + USB-C/A (98..56)
    """
    pm = pm or make_port_and_cable_mats()
    y0 = 238.0
    zc = z_bay_mm + 40.0
    _box(f"{prefix}_IOStrip", (178.0, 1.8, 24.0), (38.0, y0, zc - 12.0), pm["io_bezel"], col)
    # 1. 19V DC Barrel Power Input (far LEFT when facing rear = X=204mm)
    _cyl(f"{prefix}_DC_Out", 5.2, 2.4, (204.0, y0 + 1.4, zc), (90, 0, 0), pm["cage_metal"], col, verts=16)
    _cyl(f"{prefix}_DC_In",  3.0, 2.6, (204.0, y0 + 1.6, zc), (90, 0, 0), pm["port_hole"],  col, verts=14)
    _cyl(f"{prefix}_DC_Pin", 0.9, 2.8, (204.0, y0 + 1.7, zc), (90, 0, 0), pm["gold_pin"],   col, verts=10)
    # 2. Dual 10GbE SFP+ Cages (X=178, 160mm)
    for si, sx in enumerate([178.0, 160.0]):
        _box(f"{prefix}_SFP_C{si}", (14.5, 2.4, 10.0), (sx - 7.25, y0 + 0.8, zc - 5.0), pm["cage_metal"], col)
        _box(f"{prefix}_SFP_H{si}", (12.2, 2.0, 7.6),  (sx - 6.1,  y0 + 1.4, zc - 3.8), pm["port_hole"], col)
    # 3. Dual 2.5GbE RJ-45 Ports (X=138, 120mm)
    for ri, rx in enumerate([138.0, 120.0]):
        _box(f"{prefix}_RJ_C{ri}", (14.0, 2.0, 12.0), (rx - 7.0, y0 + 0.8, zc - 6.0), pm["cage_metal"], col)
        _box(f"{prefix}_RJ_H{ri}", (11.2, 1.8, 9.2),  (rx - 5.6, y0 + 1.3, zc - 4.6), pm["port_hole"], col)
        _box(f"{prefix}_RJ_L{ri}", (1.6,  1.6, 1.6),  (rx - 5.0, y0 + 1.6, zc + 3.6), pm["led_green"], col)
    # 4. HDMI + USB-C/A Rear I/O Cluster (X=98, 84, 70, 56mm)
    _box(f"{prefix}_HDMI_C", (14.5, 1.8, 5.5), (98.0 - 7.25, y0 + 0.8, zc - 2.75), pm["cage_metal"], col)
    _box(f"{prefix}_HDMI_H", (12.2, 1.6, 3.5), (98.0 - 6.1,  y0 + 1.3, zc - 1.75), pm["port_hole"], col)
    for ui, ux in enumerate([82.0, 68.0, 54.0]):
        _box(f"{prefix}_USB_C{ui}", (11.5, 1.8, 5.4), (ux - 5.75, y0 + 0.8, zc - 2.7), pm["cage_metal"], col)
        _box(f"{prefix}_USB_H{ui}", (9.6,  1.6, 3.6), (ux - 4.8,  y0 + 1.3, zc - 1.8), pm["port_hole"], col)


def add_u3_switch_rear_ports(z_u3_mm, col, pm=None):
    """8x RJ-45 ports facing backward (+Y) on the U3 TL-SG108 switch."""
    pm = pm or make_port_and_cable_mats()
    y0 = 106.2
    zc = z_u3_mm + 21.5
    _box("U3_IOStrip", (148.0, 1.6, 18.0), (53.0, y0, zc - 9.0), pm["io_bezel"], col)
    for pi in range(8):
        px = 64.0 + pi * 16.0
        _box(f"U3_RJ_C{pi}", (13.0, 1.8, 11.2), (px - 6.5, y0 + 0.6, zc - 5.6), pm["cage_metal"], col)
        _box(f"U3_RJ_H{pi}", (10.5, 1.6, 8.6),  (px - 5.25, y0 + 1.1, zc - 4.3), pm["port_hole"], col)
        if pi < 5:
            _box(f"U3_LED{pi}", (1.5, 1.5, 1.5), (px - 4.5, y0 + 1.4, zc + 3.2), pm["led_green"], col)


def add_smooth_nurbs_cable(name, ctrl_pts_mm, radius_mm, mat, col, boot_mat=None, pull_tab_mat=None):
    cd = bpy.data.curves.new(name=name, type="CURVE")
    cd.dimensions = "3D"; cd.resolution_u = 24
    cd.bevel_depth = radius_mm * MM; cd.bevel_resolution = 6
    sp = cd.splines.new("NURBS"); sp.points.add(len(ctrl_pts_mm) - 1)
    for i, (x, y, z) in enumerate(ctrl_pts_mm):
        sp.points[i].co = (x * MM, y * MM, z * MM, 1.0)
    sp.order_u = min(4, len(ctrl_pts_mm)); sp.use_endpoint_u = True
    ob = bpy.data.objects.new(name, cd); ob.data.materials.append(mat)
    col.objects.link(ob)

    if boot_mat is not None and len(ctrl_pts_mm) >= 2:
        for tag, ip, inx in [("S", 0, 1), ("E", -1, -2)]:
            p0 = Vector(ctrl_pts_mm[ip]) * MM; p1 = Vector(ctrl_pts_mm[inx]) * MM
            dv = p1 - p0
            if dv.length > 1e-4:
                bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=radius_mm * MM * 1.48, depth=0.014, location=p0 + dv.normalized() * 0.005)
                bt = bpy.context.active_object; bt.name = f"{name}_B{tag}"
                bt.rotation_euler = dv.to_track_quat("Z", "Y").to_euler()
                bt.data.materials.append(boot_mat)
                for c in list(bt.users_collection):
                    c.objects.unlink(bt)
                col.objects.link(bt)
                if pull_tab_mat is not None:
                    bpy.ops.mesh.primitive_cube_add(size=1.0, location=p0 + dv.normalized() * 0.014 + Vector((0, 0, 0.004)))
                    tb = bpy.context.active_object; tb.name = f"{name}_Tab{tag}"
                    tb.scale = (0.004, 0.012, 0.0014)
                    tb.data.materials.append(pull_tab_mat)
                    for c in list(tb.users_collection):
                        c.objects.unlink(tb)
                    col.objects.link(tb)
    return ob


def add_all_accurate_cables(col, gb_zs=(134.0, 223.0, 312.0, 401.0), z_a2=0.0, z_u3=89.0, pm=None):
    """
    REV 3.1 ZERO-COLLISION CHUTE-CHASE CABLE ROUTING (NO EXTERNAL LOCKBAR CLIPS NEEDED!):
      Every cable routes cleanly through the generous carved rear-lip pass-through chases of the
      GB10 (`X=176..210` Left Power+2.5GbE chase, `X=48..66` Right QSFP chase, `Y=198.5..216`)
      and MS-A2 (`X=186..224`, `Y=206..226`) chutes — ZERO wall pass-through, ZERO protruding clips!
    """
    pm = pm or make_port_and_cable_mats()

    # 1. LEFT POWER TRUNK (drops straight down through GB10 Left Chase X=196..207, Y=207 -> MS-A2 Left Chase X=202..218, Y=216!)
    z_a2p = z_a2 + 40.0
    add_smooth_nurbs_cable("Pwr_MSA2", [
        (204.0, 240.0, z_a2p), (216.0, 246.0, z_a2 + 24.0), (220.0, 224.0, 6.0),
    ], 2.25, pm["cbl_pwr"], col, boot_mat=pm["boot_blk"])

    for gi, zb in enumerate(gb_zs):
        zp = zb + 34.0
        x_ch = 194.2 + gi * 1.75  # 194.2..199.5mm -> 100% collision-free inside Left C-Gate (X=184..202, Y=201.6..214.8)!
        pts_p = [
            (178.0, 200.0, zp),
            (188.0, 208.5, zp - 4.0),
            (x_ch,  208.5, zb + 6.0),  # passes cleanly through carved bottom floor chase!
        ]
        for low_i in range(gi - 1, -1, -1):
            pts_p.append((x_ch, 208.5, gb_zs[low_i] + 44.0))
            pts_p.append((x_ch, 208.5, gb_zs[low_i] + 6.0))
        # Drops straight through open U3 rear space (Z=110) into carved MS-A2 Left C-Gate (X=194..216, Y=216) -> floor!
        x_a2 = 198.0 + gi * 3.0
        pts_p.extend([
            (x_a2, 214.0, 108.0),
            (x_a2, 216.0, 82.0),  # enters carved MS-A2 top roof chase!
            (x_a2, 216.0, 8.0),   # exits carved MS-A2 bottom floor chase cleanly to floor!
        ])
        add_smooth_nurbs_cable(f"Pwr_GB{gi+1}", pts_p, 1.90, pm["cbl_pwr"], col, boot_mat=pm["boot_blk"])

    # 2. 2.5GbE MANAGEMENT SPINE (runs down inside GB10 Left Chase X=178..190 -> turns forward cleanly in OPEN U3 Bay Z=110.5!)
    z_sw = z_u3 + 21.5
    add_smooth_nurbs_cable("Eth_MSA2", [
        (138.0, 240.0, z_a2p),
        (178.0, 248.0, z_a2 + 48.0),
        (190.0, 245.0, 88.0),         # clears MS-A2 rear edge cleanly!
        (188.0, 218.0, z_sw),         # enters wide-open U3 air space!
        (156.0, 165.0, z_sw), (128.0, 120.0, z_sw), (128.0, 107.0, z_sw),
    ], 1.70, pm["cbl_25g"], col, boot_mat=pm["boot_blk"])

    for gi, zb in enumerate(gb_zs):
        zp = zb + 34.0
        px = 64.0 + gi * 16.0
        x_eth = 186.5 + gi * 1.6  # 186.5..191.3mm -> 100% collision-free inside Left C-Gate (X=184..202, Y=201.6..214.8)!
        pts_e = [
            (119.0, 200.0, zp),
            (150.0, 207.0, zp - 5.0),
            (x_eth, 207.0, zb + 6.0),
        ]
        for low_i in range(gi - 1, -1, -1):
            pts_e.append((x_eth, 207.0, gb_zs[low_i] + 44.0))
            pts_e.append((x_eth, 207.0, gb_zs[low_i] + 6.0))
        pts_e.extend([
            (x_eth, 206.0, 126.0),
            (x_eth - 8.0, 196.0, z_sw),  # turns forward strictly inside open U3 rear bay!
            (px + 24.0, 148.0, z_sw),
            (px, 120.0, z_sw), (px, 107.0, z_sw),
        ])
        add_smooth_nurbs_cable(f"Eth_GB{gi+1}", pts_e, 1.45, pm["cbl_25g"], col, boot_mat=pm["boot_blk"])

    # 3. TRUE CLOSED 4-NODE QSFP RING (Port 0 = X=95, Port 1 = X=72!)
    for i in range(3):
        z_lo = gb_zs[i] + 34.0
        z_hi = gb_zs[i + 1] + 34.0
        arc_y = 222.0 + (i % 2) * 5.0
        add_smooth_nurbs_cable(f"NVL_Ring_{i+1}to{i+2}", [
            (95.0, 200.0, z_lo), (94.0, 216.0, z_lo + 6.0),
            (83.5, arc_y, 0.5 * (z_lo + z_hi)),
            (73.0, 216.0, z_hi - 6.0), (72.0, 200.0, z_hi),
        ], 2.90, pm["cbl_ring"], col, boot_mat=pm["boot_cop"], pull_tab_mat=pm["pull_tab"])

    # Ring Closer #4 -> #1: runs straight down DEAD-CENTER of Right C-Gate (X=61.0 inside [52..70], Y=207.5mm)!
    z_top = gb_zs[3] + 34.0
    z_bot = gb_zs[0] + 34.0
    add_smooth_nurbs_cable("NVL_Ring_4to1_Closer", [
        (95.0, 200.0, z_top), (82.0, 212.0, z_top + 2.0),
        (61.0, 207.5, gb_zs[3] + 6.0),
        (61.0, 207.5, gb_zs[2] + 44.0),
        (61.0, 207.5, gb_zs[2] + 6.0),
        (61.0, 207.5, gb_zs[1] + 44.0),
        (61.0, 207.5, gb_zs[1] + 6.0),
        (61.0, 207.5, gb_zs[0] + 44.0),
        (64.0, 212.0, z_bot - 4.0), (72.0, 200.0, z_bot),
    ], 2.85, pm["cbl_ring"], col, boot_mat=pm["boot_cop"], pull_tab_mat=pm["pull_tab"])
