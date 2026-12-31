#!/usr/bin/env python3
"""
STRICT 3D CABLE-SPLINE OCCLUSION & ZERO WALL-PENETRATION VALIDATOR
(`pipeline/slr/cable_occlusion_validator.py`)

Evaluates the EXACT clamped uniform B-spline (`order_u = min(4, len(pts))`, `use_endpoint_u = True`)
that Blender renders, samples every cable at <= 2.0 mm arc-length steps, and verifies against real
assembled STL meshes (`trimesh.proximity.signed_distance` + segment-triangle raycast) and hardware
AABBs that ZERO cables penetrate solid plastic walls, rear gates, brackets, clips, or hardware!

Reusable both:
  1. As an importable library (`validate_cables`, `sample_blender_nurbs`, `get_desktop_rear_cable_specs`)
     for `render_hyperreal_4k.py` and `render_tower_slr.py`.
  2. As a standalone CLI hard-gate:
     `uv run --with trimesh --with numpy --with scipy --with rtree python3 pipeline/slr/cable_occlusion_validator.py --mode desktop`
"""

import argparse
import os
import sys
import numpy as np
import trimesh


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))


# =============================================================================
# EXACT BLENDER CLAMPED UNIFORM NURBS / B-SPLINE EVALUATOR
# =============================================================================

def _bspline_basis(i: int, p: int, u: float, knots: np.ndarray) -> float:
    """Cox-de Boor recursion for B-spline basis function N_{i,p}(u)."""
    if p == 0:
        if knots[i] <= u < knots[i + 1]:
            return 1.0
        # Include right endpoint on the final non-zero knot span
        if u == knots[-1] and knots[i] < knots[i + 1] and knots[i + 1] == knots[-1]:
            return 1.0
        return 0.0
    d1 = knots[i + p] - knots[i]
    d2 = knots[i + p + 1] - knots[i + 1]
    t1 = ((u - knots[i]) / d1) * _bspline_basis(i, p - 1, u, knots) if d1 > 1e-12 else 0.0
    t2 = ((knots[i + p + 1] - u) / d2) * _bspline_basis(i + 1, p - 1, u, knots) if d2 > 1e-12 else 0.0
    return t1 + t2


def sample_blender_nurbs(pts, step_mm: float = 2.0, order_u: int = None, mode: str = "nurbs") -> tuple[np.ndarray, np.ndarray]:
    """
    Sample a 3D cable curve at <= `step_mm` arc-length intervals.
    Returns `(samples_xyz [N, 3], arc_s [N])` in mm.
    Matches Blender `sp.type='NURBS'`, `sp.order_u = min(4, len(pts))`, `sp.use_endpoint_u = True`.
    """
    ctrl = np.asarray(pts, dtype=np.float64)
    n = len(ctrl)
    if n < 2:
        return ctrl.copy(), np.zeros(n, dtype=np.float64)

    if mode == "polyline" or n == 2:
        out_pts = [ctrl[0]]
        for i in range(n - 1):
            seg = ctrl[i + 1] - ctrl[i]
            L = float(np.linalg.norm(seg))
            k = max(1, int(np.ceil(L / max(0.25, step_mm))))
            for j in range(1, k + 1):
                out_pts.append(ctrl[i] + seg * (j / k))
        arr = np.asarray(out_pts, dtype=np.float64)
        ds = np.linalg.norm(np.diff(arr, axis=0), axis=1)
        s = np.concatenate([[0.0], np.cumsum(ds)])
        return arr, s

    order = min(4, n) if order_u is None else min(order_u, n)
    p = order - 1
    # Clamped uniform knot vector matching Blender `use_endpoint_u = True`
    n_internal = n - order
    knots = np.concatenate([
        np.zeros(order, dtype=np.float64),
        np.arange(1, n_internal + 1, dtype=np.float64),
        np.full(order, float(n_internal + 1), dtype=np.float64),
    ])
    u_max = float(knots[-1])

    # Estimate total length from control polygon and oversample densely first
    poly_len = float(np.sum(np.linalg.norm(np.diff(ctrl, axis=0), axis=1)))
    n_dense = max(64, int(np.ceil(poly_len / max(0.5, step_mm * 0.5))) + 1)
    us = np.linspace(0.0, u_max, n_dense)
    dense = np.zeros((n_dense, 3), dtype=np.float64)
    for ui, u in enumerate(us):
        w = np.array([_bspline_basis(i, p, float(u), knots) for i in range(n)], dtype=np.float64)
        dense[ui] = w @ ctrl

    # Resample at uniform <= step_mm arc length
    ds = np.linalg.norm(np.diff(dense, axis=0), axis=1)
    s_dense = np.concatenate([[0.0], np.cumsum(ds)])
    total_len = float(s_dense[-1])
    if total_len < 1e-6:
        return dense[:1], np.zeros(1, dtype=np.float64)
    n_out = max(2, int(np.ceil(total_len / max(0.25, step_mm))) + 1)
    s_target = np.linspace(0.0, total_len, n_out)
    out = np.column_stack([np.interp(s_target, s_dense, dense[:, k]) for k in range(3)])
    return out, s_target


# =============================================================================
# CORE MESH + AABB OCCLUSION & PENETRATION VALIDATOR
# =============================================================================

def _point_aabb_signed_dist(pts: np.ndarray, bmin: np.ndarray, bmax: np.ndarray) -> np.ndarray:
    """
    Signed distance from points [N, 3] to axis-aligned box [bmin, bmax].
    Positive = INSIDE box (penetration depth), Negative = OUTSIDE (-distance to box).
    """
    d_low = pts - bmin[None, :]
    d_high = bmax[None, :] - pts
    inside_margin = np.minimum(d_low, d_high)  # >0 on all axes iff inside
    min_inside = np.min(inside_margin, axis=1)
    outside_vec = np.maximum(0.0, -inside_margin)
    outside_dist = np.linalg.norm(outside_vec, axis=1)
    return np.where(min_inside >= 0.0, min_inside, -outside_dist)


def validate_cables(
    cables: list[dict],
    solid_meshes: dict[str, trimesh.Trimesh],
    hardware_aabbs: dict[str, tuple] = None,
    step_mm: float = 2.0,
    clearance_mm: float = 0.0,
    hw_endpoint_trim_mm: float = 4.0,
    raise_on_fail: bool = True,
    verbose: bool = True,
) -> dict:
    """
    Validate every cable spline against all solid STL meshes and optional hardware AABBs.

    Each item in `cables` is a dict:
      {
        "name": str,
        "pts": list[(x, y, z)],        # mm in assembly coords
        "radius": float,               # cable outer radius in mm
        "mode": "nurbs" | "polyline",  # default "nurbs"
        "mesh_trim_start_mm": float,   # optional (default 0.0 — never trim against plastic!)
        "mesh_trim_end_mm": float,     # optional (default 0.0)
        "hw_trim_start_mm": float,     # optional (default hw_endpoint_trim_mm)
        "hw_trim_end_mm": float,       # optional (default hw_endpoint_trim_mm)
        "ignore_meshes": set[str],     # optional
        "ignore_hw": set[str],         # optional
      }

    Returns a summary dict with per-cable results and any violations.
    Raises RuntimeError if `raise_on_fail=True` and any violation is found.
    """
    hardware_aabbs = hardware_aabbs or {}

    # Precompute mesh bounds & proximity/ray helpers once
    mesh_info = {}
    for mname, tm in solid_meshes.items():
        if not tm.is_watertight:
            # Still usable via proximity/ray, but warn loudly
            if verbose:
                print(f"  [WARN] Solid mesh '{mname}' is not watertight!", flush=True)
        mesh_info[mname] = (tm, np.asarray(tm.bounds[0], dtype=np.float64), np.asarray(tm.bounds[1], dtype=np.float64))

    hw_info = {
        hname: (np.asarray(b[0], dtype=np.float64), np.asarray(b[1], dtype=np.float64))
        for hname, b in hardware_aabbs.items()
    }

    all_violations = []
    cable_reports = []

    for c in cables:
        name = c["name"]
        pts_ctrl = c["pts"]
        rad = float(c["radius"])
        mode = c.get("mode", "nurbs")
        m_trim_s = float(c.get("mesh_trim_start_mm", 0.0))
        m_trim_e = float(c.get("mesh_trim_end_mm", 0.0))
        h_trim_s = float(c.get("hw_trim_start_mm", hw_endpoint_trim_mm))
        h_trim_e = float(c.get("hw_trim_end_mm", hw_endpoint_trim_mm))
        ignore_meshes = set(c.get("ignore_meshes", ()))
        ignore_hw = set(c.get("ignore_hw", ()))

        samples, arc_s = sample_blender_nurbs(pts_ctrl, step_mm=step_mm, mode=mode)
        total_len = float(arc_s[-1]) if len(arc_s) else 0.0

        # Active sample mask for plastic meshes
        m_mask = (arc_s >= m_trim_s - 1e-6) & (arc_s <= total_len - m_trim_e + 1e-6)
        m_pts = samples[m_mask]
        m_s = arc_s[m_mask]

        # Active sample mask for hardware AABBs
        h_mask = (arc_s >= h_trim_s - 1e-6) & (arc_s <= total_len - h_trim_e + 1e-6)
        h_pts = samples[h_mask]
        h_s = arc_s[h_mask]

        c_viols = []
        min_plastic_gap = float("inf")
        closest_obstacle = None

        # 1. Check against EVERY solid plastic STL mesh
        for mname, (tm, bmin, bmax) in mesh_info.items():
            if mname in ignore_meshes or len(m_pts) == 0:
                continue
            pad = rad + clearance_mm + 0.5
            in_bb = np.all((m_pts >= (bmin - pad)[None, :]) & (m_pts <= (bmax + pad)[None, :]), axis=1)
            if np.any(in_bb):
                sub_pts = m_pts[in_bb]
                sub_s = m_s[in_bb]
                # trimesh.proximity.signed_distance: >0 INSIDE mesh, <0 OUTSIDE mesh
                sd = trimesh.proximity.signed_distance(tm, sub_pts)
                # Penetration depth > 0 means cable surface (sphere of radius `rad`) penetrates solid (or violates clearance)
                pen = sd + rad + clearance_mm
                gap = -sd - rad
                min_g = float(np.min(gap))
                if min_g < min_plastic_gap:
                    min_plastic_gap = min_g
                    closest_obstacle = mname

                hit_idx = np.where(pen > 1e-3)[0]
                if len(hit_idx) > 0:
                    worst_i = hit_idx[int(np.argmax(pen[hit_idx]))]
                    wp = sub_pts[worst_i]
                    c_viols.append({
                        "cable": name,
                        "obstacle": mname,
                        "kind": "solid_mesh",
                        "hit_samples": int(len(hit_idx)),
                        "max_penetration_mm": round(float(pen[worst_i]), 3),
                        "signed_dist_mm": round(float(sd[worst_i]), 3),
                        "worst_xyz_mm": [round(float(wp[0]), 2), round(float(wp[1]), 2), round(float(wp[2]), 2)],
                        "arc_s_mm": round(float(sub_s[worst_i]), 1),
                    })

            # Segment-vs-triangle raycast check (catches any thin wall between consecutive 2 mm samples!)
            if len(m_pts) >= 2:
                p0 = m_pts[:-1]
                p1 = m_pts[1:]
                seg_min = np.minimum(p0, p1)
                seg_max = np.maximum(p0, p1)
                seg_bb = np.all((seg_max >= bmin[None, :]) & (seg_min <= bmax[None, :]), axis=1)
                if np.any(seg_bb):
                    idxs = np.where(seg_bb)[0]
                    dirs = p1[idxs] - p0[idxs]
                    lens = np.linalg.norm(dirs, axis=1)
                    valid = lens > 1e-6
                    if np.any(valid):
                        idxs = idxs[valid]
                        origins = p0[idxs]
                        unit_dirs = dirs[valid] / lens[valid, None]
                        seg_lens = lens[valid]
                        locs, idx_ray, _ = tm.ray.intersects_location(
                            ray_origins=origins,
                            ray_directions=unit_dirs,
                            multiple_hits=True,
                        )
                        if len(idx_ray) > 0:
                            hit_d = np.linalg.norm(locs - origins[idx_ray], axis=1)
                            inside_seg = (hit_d > 1e-4) & (hit_d < seg_lens[idx_ray] - 1e-4)
                            if np.any(inside_seg) and not any(v["obstacle"] == mname for v in c_viols):
                                first_loc = locs[inside_seg][0]
                                c_viols.append({
                                    "cable": name,
                                    "obstacle": mname,
                                    "kind": "mesh_ray_crossing",
                                    "hit_samples": int(np.sum(inside_seg)),
                                    "max_penetration_mm": round(rad, 3),
                                    "signed_dist_mm": 0.0,
                                    "worst_xyz_mm": [round(float(first_loc[0]), 2), round(float(first_loc[1]), 2), round(float(first_loc[2]), 2)],
                                    "arc_s_mm": round(float(m_s[idxs[idx_ray[inside_seg][0]]]), 1),
                                })

        # 2. Check against hardware AABBs
        for hname, (bmin, bmax) in hw_info.items():
            if hname in ignore_hw or len(h_pts) == 0:
                continue
            sd = _point_aabb_signed_dist(h_pts, bmin, bmax)
            pen = sd + rad + clearance_mm
            hit_idx = np.where(pen > 1e-3)[0]
            if len(hit_idx) > 0:
                worst_i = hit_idx[int(np.argmax(pen[hit_idx]))]
                wp = h_pts[worst_i]
                c_viols.append({
                    "cable": name,
                    "obstacle": hname,
                    "kind": "hardware_aabb",
                    "hit_samples": int(len(hit_idx)),
                    "max_penetration_mm": round(float(pen[worst_i]), 3),
                    "signed_dist_mm": round(float(sd[worst_i]), 3),
                    "worst_xyz_mm": [round(float(wp[0]), 2), round(float(wp[1]), 2), round(float(wp[2]), 2)],
                    "arc_s_mm": round(float(h_s[worst_i]), 1),
                })

        status = "PASS" if not c_viols else "FAIL"
        cable_reports.append({
            "cable": name,
            "radius_mm": rad,
            "length_mm": round(total_len, 1),
            "samples": int(len(samples)),
            "min_plastic_gap_mm": round(min_plastic_gap, 3) if np.isfinite(min_plastic_gap) else None,
            "closest_obstacle": closest_obstacle,
            "status": status,
            "violations": c_viols,
        })
        all_violations.extend(c_viols)

        if verbose:
            gap_str = f"{min_plastic_gap:+6.2f}mm ({closest_obstacle})" if np.isfinite(min_plastic_gap) else "  free"
            print(f"  [{status}] {name:26s} | r={rad:4.2f}mm | L={total_len:6.1f}mm | min_gap={gap_str}", flush=True)
            for v in c_viols:
                print(
                    f"         -> CLIP [{v['kind']}] vs {v['obstacle']} | "
                    f"pen={v['max_penetration_mm']:.2f}mm (sd={v['signed_dist_mm']:+.2f}mm, {v['hit_samples']} pts) "
                    f"@ XYZ={v['worst_xyz_mm']} mm (s={v['arc_s_mm']}mm)",
                    flush=True,
                )

    n_pass = sum(1 for r in cable_reports if r["status"] == "PASS")
    report = {
        "passed": len(all_violations) == 0,
        "cables_total": len(cable_reports),
        "cables_passed": n_pass,
        "violations_total": len(all_violations),
        "cables": cable_reports,
        "violations": all_violations,
    }
    if verbose:
        print(
            f"=== CABLE OCCLUSION SUMMARY: {n_pass}/{len(cable_reports)} PASS "
            f"({len(all_violations)} penetrations) ===",
            flush=True,
        )

    if raise_on_fail and all_violations:
        lines = [f"CABLE OCCLUSION FAILED ({len(all_violations)} penetrations across {len(cable_reports) - n_pass} cables):"]
        for v in all_violations:
            lines.append(
                f"  - {v['cable']} clips {v['obstacle']} ({v['kind']}): "
                f"pen={v['max_penetration_mm']:.2f} mm @ XYZ={v['worst_xyz_mm']} mm"
            )
        raise RuntimeError("\n".join(lines))

    return report


# =============================================================================
# DESKTOP STACK (QUAD + MS-A2/SWITCH HEAD + NA-FC1 CLIP) SINGLE SOURCE OF TRUTH
# =============================================================================

def get_desktop_rear_cable_specs(z_gap_mm: float = 0.0) -> list[dict]:
    """
    Single source of truth for EVERY Desktop Stack v2.3 Option B rear cable spline (in local stack mm coordinates).
    Used identically by BOTH `render_hyperreal_4k.py` (Blender) and `cable_occlusion_validator.py`!
    """
    gb_zs = [6.2, 66.7, 127.2, 187.7]
    zh = 246.6 + z_gap_mm
    z_a2 = zh + 14.5
    zc_a2 = z_a2 + 15.0
    z_sw = zh + 87.7
    zc_sw = z_sw + 12.5

    specs = []

    # 1. PWM Fan Leads -> Routed dead-center through the sleek v2.3 6.2 x 6.4 mm (39.7 mm²) standard 4-pin PWM wire grooves!
    #    - Quad Bay 0 groove: X=-90.0..-83.8 (center -86.9), Z=29.15..35.55 (center 32.35)
    #    - Quad Bay 2 groove: X=-90.0..-83.8 (center -86.9), Z=150.15..156.55 (center 153.35)
    #    - Head Bay 0 groove: X=-122.4..-116.2 (center -119.3), Z=zh+35.60..zh+42.00 (center zh+38.80)
    specs.append({
        "name": "PWM_Quad_Bot",
        "pts": [
            (-86.9, -30.0, 32.35), (-86.9, +20.0, 32.35), (-86.9, +32.0, 32.35), (-86.9, +39.0, 32.35),
            (-92.0, +43.5, 56.0), (-94.5, +44.0, 95.5),
        ],
        "radius": 1.55,
        "mat_key": "pwm",
        "boot_key": "boot_blk",
        "pull_tab_key": None,
        "hw_trim_start_mm": 0.0,
        "hw_trim_end_mm": 6.0,
    })
    specs.append({
        "name": "PWM_Quad_Top",
        "pts": [
            (-86.9, -30.0, 153.35), (-86.9, +20.0, 153.35), (-86.9, +32.0, 153.35), (-86.9, +37.0, 153.35),
            (-92.5, +42.5, 150.5), (-96.5, +44.0, 145.0),
        ],
        "radius": 1.55,
        "mat_key": "pwm",
        "boot_key": "boot_blk",
        "pull_tab_key": None,
        "hw_trim_start_mm": 0.0,
        "hw_trim_end_mm": 6.0,
    })
    # Head-Unit PWM exits dead-center through the v2.3 Bay 0 smooth-Gothic groove X=-119.3, Z=zh+38.80,
    # stays strictly LEFT of Head_Gate (X_min=-116.0) down past zh+0.0 inside the rear-left alcove, then sweeps to NA-FC1 top!
    specs.append({
        "name": "PWM_Head",
        "pts": [
            (-119.3, -40.0, zh + 38.80), (-119.3, +20.0, zh + 38.80), (-119.3, +32.0, zh + 38.80), (-119.3, +39.5, zh + 38.80),
            (-120.5, +44.5, zh + 18.0), (-120.5, +44.5, zh + 0.0),
            (-112.0, +45.0, 212.0), (-99.0, +45.0, 174.0), (-92.5, +45.0, 145.0),
        ],
        "radius": 1.55,
        "mat_key": "pwm",
        "boot_key": "boot_blk",
        "pull_tab_key": None,
        "hw_trim_start_mm": 0.0,
        "hw_trim_end_mm": 6.0,
    })
    # NA-FC1 12V power lead: exits bottom pass-through slot -> stays outside Left Spine (X=-95) down to Z=4.6 ->
    # enters open left end of Bottom Horizontal Transfer U-Trough (Z=2.2..7.0, Y=30.0..42.4) -> Right Exit Portal!
    specs.append({
        "name": "PWM_12V",
        "pts": [
            (-95.0, +44.0, 95.5), (-95.0, +42.0, 62.0), (-95.0, +36.2, 22.0),
            (-95.0, +36.2, 4.6), (-86.0, +36.2, 4.6), (-76.0, +36.2, 4.6),
            (-10.0, +36.2, 4.6), (+64.0, +36.2, 4.6), (+70.0, +36.2, 4.6),
            (+71.5, +46.0, 5.5), (+72.0, +62.0, 6.8),
        ],
        "radius": 1.50,
        "mat_key": "pwm",
        "boot_key": "boot_blk",
        "pull_tab_key": None,
        "hw_trim_start_mm": 6.0,
        "hw_trim_end_mm": 0.0,
    })

    # 2. Closed 4-Node 200GbE ConnectX-7 QSFP28 Twinax Ring
    #    v2.3 Option B: GB10 rear face at Y=+2.0 -> plugs start at Y=+4.0, exit horizontally out open QSFP28 window!
    for i in range(3):
        z_lo = gb_zs[i] + 17.5
        z_hi = gb_zs[i + 1] + 17.5
        arc_y = +62.0 + (i % 2) * 4.0
        specs.append({
            "name": f"QSFP_{i}to{i+1}",
            "pts": [
                (-32.0, +4.0, z_lo), (-32.0, +24.0, z_lo), (-32.0, +44.0, z_lo), (-32.0, +56.0, z_lo),
                (-43.5, arc_y, 0.5 * (z_lo + z_hi)),
                (-55.0, +56.0, z_hi), (-55.0, +44.0, z_hi), (-55.0, +24.0, z_hi), (-55.0, +4.0, z_hi),
            ],
            "radius": 2.9,
            "mat_key": "cbl_ring",
            "boot_key": "boot_cop",
            "pull_tab_key": "pull_tab",
        })

    # Ring closer (#4 P0 -> #1 P1): drops cleanly through the REAL Left QSFP28 Vertical Raceway
    # (`X = -53.0..-33.0, Y = +30.0..+42.4`, 100% open top-to-bottom inside Quad_Gate!)
    specs.append({
        "name": "QSFP_Closer",
        "pts": [
            (-32.0, +4.0, gb_zs[3] + 17.5), (-32.0, +24.0, gb_zs[3] + 17.5),
            (-43.0, +36.2, gb_zs[3] + 17.5), (-43.0, +36.2, 165.0),
            (-43.0, +36.2, 68.0), (-43.0, +36.2, gb_zs[0] + 17.5),
            (-55.0, +24.0, gb_zs[0] + 17.5), (-55.0, +4.0, gb_zs[0] + 17.5),
        ],
        "radius": 2.8,
        "mat_key": "cbl_ring",
        "boot_key": "boot_cop",
        "pull_tab_key": "pull_tab",
    })

    # 3. Cobalt-Blue Cat6a Management Ribbon (4x GB10 + MS-A2 -> Top Switch)
    for gi, zs in enumerate(gb_zs):
        zp = zs + 17.5
        px = -78.5 + gi * 16.0
        lane_x = -5.4 + gi * 3.6  # -5.4, -1.8, +1.8, +5.4 -> comfortably inside [-10.0..+10.0]!
        specs.append({
            "name": f"Cat6_GB{gi}",
            "pts": [
                (-8.0, +4.0, zp), (-8.0, +24.0, zp),
                (lane_x, +36.2, zp),
                (lane_x, +36.2, 224.0),
                (lane_x, +51.0, 244.0),
                (px, +51.0, zc_sw - 4.0), (px, +51.0, zc_sw),
                (px, +36.0, zc_sw), (px, +28.5, zc_sw),
            ],
            "radius": 1.45,
            "mat_key": "cbl_25g",
            "boot_key": "boot_blk",
            "pull_tab_key": None,
        })
    specs.append({
        "name": "Cat6_MSA2",
        "pts": [
            (-4.0, +30.5, zc_a2), (-4.0, +51.0, zc_a2),
            (-14.5, +51.0, zc_sw - 4.0), (-14.5, +51.0, zc_sw),
            (-14.5, +36.0, zc_sw), (-14.5, +28.5, zc_sw),
        ],
        "radius": 1.50,
        "mat_key": "cbl_25g",
        "boot_key": "boot_blk",
        "pull_tab_key": None,
    })
    # Switch Port-8 Uplink: sweeps horizontally at Z=zc_sw (inside Bay 2 open window) into Right Drop Channel
    specs.append({
        "name": "Cat6_Uplink",
        "pts": [
            (+33.5, +28.5, zc_sw), (+52.0, +36.0, zc_sw),
            (+67.5, +36.0, zc_sw), (+67.5, +36.0, zc_sw - 26.0),
            (+67.5, +36.0, 160.0), (+67.5, +36.0, 24.0),
            (+67.5, +36.0, 11.5), (+70.0, +48.0, 8.5), (+72.0, +62.0, 6.8),
        ],
        "radius": 1.65,
        "mat_key": "uplink",
        "boot_key": "boot_blk",
        "pull_tab_key": None,
    })

    # 4. Unified Right-Side Power Trunk (`X = +63.0..+77.5, Y = +30.0..+42.4` -> Bottom-Rear Exit Portal `Z = 0.3..19.3`)
    for gi, zs in enumerate(gb_zs):
        zp = zs + 17.5
        z_notch = zs + 10.0
        tx = +68.0 + (gi % 2) * 3.5   # +68.0 / +71.5 -> strictly inside [+63.0..+77.5]!
        ty = +34.5 + (gi // 2) * 2.8  # +34.5 / +37.3 -> strictly inside [+30.0..+42.4]!
        if gi == 0:
            pts = [
                (+51.0, +4.0, zp), (+51.0, +24.0, zp - 2.0),
                (+55.0, +36.0, z_notch), (tx, ty, z_notch),
                (tx, ty, 11.0), (+70.5, +48.0, 8.0), (+72.0, +62.0, 6.8),
            ]
        else:
            pts = [
                (+51.0, +4.0, zp), (+51.0, +24.0, zp - 2.0),
                (+55.0, +36.0, z_notch), (tx, ty, z_notch),
                (tx, ty, z_notch - 16.0), (tx, ty, 24.0), (tx, ty, 11.0),
                (+70.5, +48.0, 8.0), (+72.0, +62.0, 6.8),
            ]
        specs.append({
            "name": f"Pwr_GB{gi}",
            "pts": pts,
            "radius": 1.85,
            "mat_key": "cbl_pwr",
            "boot_key": "boot_blk",
            "pull_tab_key": None,
        })
    # MS-A2 19V DC-IN drops cleanly into the aligned Right Drop Channel (`X = +72.5, Y = +36.2`)!
    specs.append({
        "name": "Pwr_MSA2",
        "pts": [
            (+60.0, +30.5, zc_a2), (+60.0, +35.0, zc_a2),
            (+72.5, +36.2, zc_a2), (+72.5, +36.2, zc_a2 - 20.0),
            (+72.5, +36.2, 160.0), (+72.5, +36.2, 24.0),
            (+72.5, +36.2, 10.5), (+72.0, +48.0, 8.0), (+72.0, +62.0, 6.8),
        ],
        "radius": 2.15,
        "mat_key": "cbl_pwr",
        "boot_key": "boot_blk",
        "pull_tab_key": None,
    })
    # Switch Under-Tray DC Cord exits horizontally through Head_Gate's under-tray DC slot (`X <= +53.5, Z = zh + 81.2`)
    specs.append({
        "name": "Pwr_Switch",
        "pts": [
            (+36.0, +18.0, zh + 81.2), (+36.0, +38.0, zh + 81.2), (+36.0, +51.0, zh + 81.2),
            (+44.0, +52.5, zh + 76.0), (+66.0, +51.0, zh + 50.0), (+74.0, +50.0, zh + 16.0),
            (+74.0, +50.0, 244.0), (+74.0, +36.2, 224.0), (+74.0, +36.2, 160.0), (+74.0, +36.2, 24.0),
            (+74.0, +36.2, 11.0), (+73.0, +48.0, 8.0), (+72.0, +62.0, 6.8),
        ],
        "radius": 1.45,
        "mat_key": "cbl_pwr",
        "boot_key": "boot_blk",
        "pull_tab_key": None,
    })

    # 5. Unified Sleeved Umbilical exiting the collar cleanly off the desk
    specs.append({
        "name": "UnifiedTrunk",
        "pts": [
            (+72.0, +52.0, 6.8), (+72.0, +115.0, 6.8), (+72.0, +158.0, 3.0),
            (+72.0, +176.0, -32.0), (+72.0, +168.0, -180.0),
            (+72.0, +148.0, -450.0), (+72.0, +135.0, -612.0),
        ],
        "radius": 6.4,
        "mat_key": "pwm",
        "boot_key": None,
        "pull_tab_key": None,
        "hw_trim_start_mm": 0.0,
        "hw_trim_end_mm": 8.0,
    })

    return specs


# =============================================================================
# FLAGSHIP 2x DUO + MS-A2/SWITCH HEAD STACK — ZERO-CLIPPING CABLE SPECS
# =============================================================================

def get_duo2_head_rear_cable_specs(z_gap_mm: float = 0.6) -> list[dict]:
    """
    Single source of truth for EVERY `2x Duo + MS-A2/Switch Head` flagship rear cable spline (mm).
    Modules:
      - Duo #1 : Z = 0.0 .. 128.0        (GB0 @ 7.0,   GB1 @ 68.6,  PWM @ 33.0)
      - Duo #2 : Z = z_d2 .. z_d2+128.0  (GB2 @ +7.0,  GB3 @ +68.6, PWM @ +33.0)
      - Head   : Z = zh .. zh+144.0      (MS-A2 @ +14.5, Switch @ +87.7, PWM @ +38.8)
    """
    z_d2 = 128.0 + z_gap_mm
    zh   = 256.0 + 2.0 * z_gap_mm
    gb_zs = [7.0, 68.6, z_d2 + 7.0, z_d2 + 68.6]
    z_a2 = zh + 14.5
    zc_a2 = z_a2 + 15.0
    z_sw = zh + 87.7
    zc_sw = z_sw + 12.5
    z_clip = 44.0  # NA-FC1 rear holster gravity-stopped on Duo #1 Left Spine (Z = 44..96 mm, 100% gate engaged!)

    specs = []

    # 1. Three PWM Fan Leads -> routed dead-center through the sleek 6.2 x 6.4 mm PWM grooves!
    specs.append({
        "name": "PWM_Duo1",
        "pts": [
            (-86.9, -30.0, 33.0), (-86.9, +20.0, 33.0), (-86.9, +32.0, 33.0), (-86.9, +39.0, 33.0),
            (-92.0, +43.5, 39.0), (-94.5, +44.0, z_clip + 1.5),
        ],
        "radius": 1.55, "mat_key": "pwm", "boot_key": "boot_blk", "pull_tab_key": None,
        "hw_trim_start_mm": 0.0, "hw_trim_end_mm": 6.0,
    })
    specs.append({
        "name": "PWM_Duo2",
        "pts": [
            (-86.9, -30.0, z_d2 + 33.0), (-86.9, +20.0, z_d2 + 33.0), (-86.9, +32.0, z_d2 + 33.0), (-86.9, +39.0, z_d2 + 33.0),
            (-94.5, +44.0, z_d2 + 10.0), (-96.5, +44.0, z_clip + 51.0),
        ],
        "radius": 1.55, "mat_key": "pwm", "boot_key": "boot_blk", "pull_tab_key": None,
        "hw_trim_start_mm": 0.0, "hw_trim_end_mm": 6.0,
    })
    specs.append({
        "name": "PWM_Head",
        "pts": [
            (-119.3, -40.0, zh + 38.80), (-119.3, +20.0, zh + 38.80), (-119.3, +32.0, zh + 38.80), (-119.3, +39.5, zh + 38.80),
            (-120.5, +44.5, zh + 18.0), (-120.5, +44.5, zh),
            (-112.0, +45.0, z_d2 + 80.0), (-102.0, +45.0, z_d2 + 15.0), (-92.5, +45.0, z_clip + 51.0),
        ],
        "radius": 1.55, "mat_key": "pwm", "boot_key": "boot_blk", "pull_tab_key": None,
        "hw_trim_start_mm": 0.0, "hw_trim_end_mm": 6.0,
    })
    specs.append({
        "name": "PWM_12V",
        "pts": [
            (-95.0, +44.0, z_clip + 1.5), (-95.0, +41.5, 28.0), (-95.0, +36.2, 14.0),
            (-95.0, +36.2, 4.6), (-86.0, +36.2, 4.6), (-76.0, +36.2, 4.6),
            (-10.0, +36.2, 4.6), (+64.0, +36.2, 4.6), (+70.0, +36.2, 4.6),
            (+71.5, +46.0, 5.5), (+72.0, +62.0, 6.8),
        ],
        "radius": 1.50, "mat_key": "pwm", "boot_key": "boot_blk", "pull_tab_key": None,
        "hw_trim_start_mm": 6.0, "hw_trim_end_mm": 0.0,
    })

    # 2. Closed 4-Node 200GbE ConnectX-7 QSFP28 Twinax Ring across Duo #1 & Duo #2!
    for i in range(3):
        z_lo = gb_zs[i] + 17.5
        z_hi = gb_zs[i + 1] + 17.5
        arc_y = +62.0 + (i % 2) * 4.0
        specs.append({
            "name": f"QSFP_{i}to{i+1}",
            "pts": [
                (-32.0, +4.0, z_lo), (-32.0, +24.0, z_lo), (-32.0, +44.0, z_lo), (-32.0, +56.0, z_lo),
                (-43.5, arc_y, 0.5 * (z_lo + z_hi)),
                (-55.0, +56.0, z_hi), (-55.0, +44.0, z_hi), (-55.0, +24.0, z_hi), (-55.0, +4.0, z_hi),
            ],
            "radius": 2.9, "mat_key": "cbl_ring", "boot_key": "boot_cop", "pull_tab_key": "pull_tab",
        })
    # Ring closer (#4 P0 -> #1 P1): drops cleanly straight down the aligned Left QSFP28 Vertical Raceway (Y = +36.2)!
    specs.append({
        "name": "QSFP_Closer",
        "pts": [
            (-32.0, +4.0, gb_zs[3] + 17.5), (-32.0, +24.0, gb_zs[3] + 17.5),
            (-43.0, +36.2, gb_zs[3] + 17.5), (-43.0, +36.2, z_d2 + 40.0),
            (-43.0, +36.2, 68.0), (-43.0, +36.2, gb_zs[0] + 17.5),
            (-55.0, +24.0, gb_zs[0] + 17.5), (-55.0, +4.0, gb_zs[0] + 17.5),
        ],
        "radius": 2.8, "mat_key": "cbl_ring", "boot_key": "boot_cop", "pull_tab_key": "pull_tab",
    })

    # 3. Cobalt-Blue Cat6a Management Ribbon (4x GB10 + MS-A2 -> Top Switch)
    for gi, zs in enumerate(gb_zs):
        zp = zs + 17.5
        px = -78.5 + gi * 16.0
        lane_x = -5.4 + gi * 3.6
        pts = [
            (-8.0, +4.0, zp), (-8.0, +24.0, zp),
            (lane_x, +36.2, zp),
            (lane_x, +36.2, z_d2 + 106.0),
            (lane_x, +51.0, zh),
            (px, +51.0, zc_sw - 4.0), (px, +51.0, zc_sw),
            (px, +36.0, zc_sw), (px, +28.5, zc_sw),
        ]
        specs.append({
            "name": f"Cat6_GB{gi}", "pts": pts,
            "radius": 1.45, "mat_key": "cbl_25g", "boot_key": "boot_blk", "pull_tab_key": None,
        })
    specs.append({
        "name": "Cat6_MSA2",
        "pts": [
            (-4.0, +30.5, zc_a2), (-4.0, +51.0, zc_a2),
            (-14.5, +51.0, zc_sw - 4.0), (-14.5, +51.0, zc_sw),
            (-14.5, +36.0, zc_sw), (-14.5, +28.5, zc_sw),
        ],
        "radius": 1.50, "mat_key": "cbl_25g", "boot_key": "boot_blk", "pull_tab_key": None,
    })
    specs.append({
        "name": "Cat6_Uplink",
        "pts": [
            (+33.5, +28.5, zc_sw), (+52.0, +36.0, zc_sw),
            (+67.5, +36.0, zc_sw), (+67.5, +36.0, zc_sw - 26.0),
            (+67.5, +36.0, z_d2 + 40.0), (+67.5, +36.0, 24.0),
            (+67.5, +36.0, 11.5), (+70.0, +48.0, 8.5), (+72.0, +62.0, 6.8),
        ],
        "radius": 1.65, "mat_key": "uplink", "boot_key": "boot_blk", "pull_tab_key": None,
    })

    # 4. Unified Right-Side Power Trunk (`X = +63.0..+77.5, Y = +30.0..+42.4` -> Bottom-Rear Exit Portal `Z = 0.3..19.3`)
    for gi, zs in enumerate(gb_zs):
        zp = zs + 17.5
        z_notch = zs + 10.0
        tx = +68.0 + (gi % 2) * 3.5
        ty = +34.5 + (gi // 2) * 2.8
        if gi == 0:
            pts = [
                (+51.0, +4.0, zp), (+51.0, +24.0, zp - 2.0),
                (+55.0, +36.0, z_notch), (tx, ty, z_notch),
                (tx, ty, 11.0), (+70.5, +48.0, 8.0), (+72.0, +62.0, 6.8),
            ]
        else:
            pts = [
                (+51.0, +4.0, zp), (+51.0, +24.0, zp - 2.0),
                (+55.0, +36.0, z_notch), (tx, ty, z_notch),
                (tx, ty, z_notch - 16.0), (tx, ty, 24.0), (tx, ty, 11.0),
                (+70.5, +48.0, 8.0), (+72.0, +62.0, 6.8),
            ]
        specs.append({
            "name": f"Pwr_GB{gi}", "pts": pts,
            "radius": 1.85, "mat_key": "cbl_pwr", "boot_key": "boot_blk", "pull_tab_key": None,
        })
    specs.append({
        "name": "Pwr_MSA2",
        "pts": [
            (+60.0, +30.5, zc_a2), (+60.0, +35.0, zc_a2),
            (+72.5, +36.2, zc_a2), (+72.5, +36.2, zc_a2 - 20.0),
            (+72.5, +36.2, z_d2 + 40.0), (+72.5, +36.2, 24.0),
            (+72.5, +36.2, 10.5), (+72.0, +48.0, 8.0), (+72.0, +62.0, 6.8),
        ],
        "radius": 2.15, "mat_key": "cbl_pwr", "boot_key": "boot_blk", "pull_tab_key": None,
    })
    specs.append({
        "name": "Pwr_Switch",
        "pts": [
            (+36.0, +18.0, zh + 81.2), (+36.0, +38.0, zh + 81.2), (+36.0, +51.0, zh + 81.2),
            (+44.0, +52.5, zh + 76.0), (+66.0, +51.0, zh + 50.0), (+74.0, +50.0, zh + 16.0),
            (+74.0, +50.0, zh - 4.0), (+74.0, +36.2, z_d2 + 104.0), (+74.0, +36.2, z_d2 + 24.0), (+74.0, +36.2, 24.0),
            (+74.0, +36.2, 11.0), (+73.0, +48.0, 8.0), (+72.0, +62.0, 6.8),
        ],
        "radius": 1.45, "mat_key": "cbl_pwr", "boot_key": "boot_blk", "pull_tab_key": None,
    })

    # 5. Unified Sleeved Umbilical exiting the collar cleanly off the desk
    specs.append({
        "name": "UnifiedTrunk",
        "pts": [
            (+72.0, +52.0, 6.8), (+72.0, +115.0, 6.8), (+72.0, +158.0, 3.0),
            (+72.0, +176.0, -32.0), (+72.0, +168.0, -180.0),
            (+72.0, +148.0, -450.0), (+72.0, +135.0, -612.0),
        ],
        "radius": 6.4, "mat_key": "pwm", "boot_key": None, "pull_tab_key": None,
        "hw_trim_start_mm": 0.0, "hw_trim_end_mm": 8.0,
    })
    return specs


def _load_duo2_head_stack_meshes(repo_root: str, z_gap_mm: float = 0.6) -> tuple[dict, dict]:
    def desk_p(rel):
        return os.path.join(repo_root, "desktop_stack", "stls", rel)

    def load_body(rel, z_top, z_shift=0.0):
        tm = trimesh.load(desk_p(rel), force="mesh").copy()
        v = tm.vertices
        va = np.column_stack([v[:, 0], v[:, 2], -v[:, 1]])
        va[:, 0] += -148.0 - va[:, 0].min()
        va[:, 1] += -186.0 - va[:, 1].min()
        va[:, 2] += (z_top + z_shift) - va[:, 2].max()
        tm.vertices = va
        return tm

    def load_fascia(rel, x_min_asm, z_top, z_shift=0.0):
        tm = trimesh.load(desk_p(rel), force="mesh").copy()
        v = tm.vertices
        va = np.column_stack([v[:, 2], v[:, 1], -v[:, 0]])
        va[:, 0] += x_min_asm - va[:, 0].min()
        va[:, 1] += -186.0 - va[:, 1].min()
        va[:, 2] += (0.5 * z_top + z_shift) - 0.5 * (va[:, 2].min() + va[:, 2].max())
        tm.vertices = va
        return tm

    def load_gate(rel, x_max_asm, y_max_asm, z_min_asm):
        tm = trimesh.load(desk_p(rel), force="mesh").copy()
        v = tm.vertices
        va = np.column_stack([v[:, 0], -v[:, 2], v[:, 1]])
        va[:, 0] += x_max_asm - va[:, 0].max()
        va[:, 1] += y_max_asm - va[:, 1].max()
        va[:, 2] += z_min_asm - va[:, 2].min()
        tm.vertices = va
        return tm

    def load_tray(rel, cx_asm, y_mid_asm, z_min_asm):
        tm = trimesh.load(desk_p(rel), force="mesh").copy()
        v = tm.vertices.copy()
        v[:, 0] += cx_asm - 0.5 * (v[:, 0].min() + v[:, 0].max())
        v[:, 1] += y_mid_asm - 0.5 * (v[:, 1].min() + v[:, 1].max())
        v[:, 2] += z_min_asm - v[:, 2].min()
        tm.vertices = v
        return tm

    def load_clip(rel, x_max_asm=-84.3, y_max_asm=59.4, z_min_asm=44.0):
        tm = trimesh.load(desk_p(rel), force="mesh").copy()
        v = tm.vertices
        va = np.column_stack([-v[:, 2], v[:, 1], v[:, 0]])
        va[:, 0] += x_max_asm - va[:, 0].max()
        va[:, 1] += y_max_asm - va[:, 1].max()
        va[:, 2] += z_min_asm - va[:, 2].min()
        tm.vertices = va
        return tm

    z_d2 = 128.0 + z_gap_mm
    zh   = 256.0 + 2.0 * z_gap_mm
    meshes = {
        "Duo1_Body":  load_body("duo/DGX_Stack_Duo_Monolith_Body.stl", 128.0, 0.0),
        "Duo1_Bezel": load_fascia("duo/DGX_Stack_Duo_Side40PPI_Bezel.stl", -158.0, 128.0, 0.0),
        "Duo1_Guard": load_fascia("duo/DGX_Stack_Duo_Orange_FilterGuard.stl", -151.4, 128.0, 0.0),
        "Duo1_Gate":  load_gate("duo/DGX_Stack_Duo_Rear_Cable_Gate.stl", +83.2, 45.0, 0.8),
        "Duo2_Body":  load_body("duo/DGX_Stack_Duo_Monolith_Body.stl", 128.0, z_d2),
        "Duo2_Bezel": load_fascia("duo/DGX_Stack_Duo_Side40PPI_Bezel.stl", -158.0, 128.0, z_d2),
        "Duo2_Guard": load_fascia("duo/DGX_Stack_Duo_Orange_FilterGuard.stl", -151.4, 128.0, z_d2),
        "Duo2_Gate":  load_gate("duo/DGX_Stack_Duo_Rear_Cable_Gate.stl", +83.2, 45.0, z_d2 + 0.8),
        "Head_Body":  load_body("msa2_switch_head/DGX_Stack_MSA2Switch_Monolith_Body.stl", 144.0, zh),
        "Head_Bezel": load_fascia("msa2_switch_head/DGX_Stack_MSA2Switch_Side40PPI_Bezel.stl", -158.0, 144.0, zh),
        "Head_Guard": load_fascia("msa2_switch_head/DGX_Stack_MSA2Switch_Orange_FilterGuard.stl", -151.4, 144.0, zh),
        "Head_Gate":  load_gate("msa2_switch_head/DGX_Stack_MSA2Switch_Rear_Gate.stl", +83.2, 45.0, zh + 6.6),
        "Head_Tray":  load_tray("msa2_switch_head/DGX_Stack_MSA2Switch_Tray_Insert.stl", -16.5, -68.5, zh + 85.5),
        "NAFC1_Clip": load_clip("optional/DGX_Stack_Optional_NAFC1_Rear_Clip.stl", -84.3, 59.4, 44.0),
    }
    hw_aabbs = {
        "GB0":   ((-75.0, -148.0, 7.0),           (+75.0, +2.0, 57.5)),
        "GB1":   ((-75.0, -148.0, 68.6),          (+75.0, +2.0, 119.1)),
        "GB2":   ((-75.0, -148.0, z_d2 + 7.0),    (+75.0, +2.0, z_d2 + 57.5)),
        "GB3":   ((-75.0, -148.0, z_d2 + 68.6),   (+75.0, +2.0, z_d2 + 119.1)),
        "MSA2":  ((-111.0, -166.5, zh + 14.5),    (+78.0, +29.5, zh + 62.5)),
        "SW":    ((-95.5, -73.5, zh + 87.7),      (+62.5, +27.5, zh + 112.7)),
        "NAFC1": ((-101.7, +32.3, 46.6),          (-87.9, +57.3, 94.6)),
    }
    return meshes, hw_aabbs


# =============================================================================
# DESKTOP STACK v2.3 OPTION B STL LOADER (NO RETAINER STL — SINGLE-PIECE BEZEL!)
# =============================================================================

def _load_desktop_stack_meshes(repo_root: str, z_gap_mm: float = 0.0) -> tuple[dict, dict]:
    def desk_p(rel):
        return os.path.join(repo_root, "desktop_stack", "stls", rel)

    def load_body(rel, z_top, z_shift=0.0):
        tm = trimesh.load(desk_p(rel), force="mesh").copy()
        v = tm.vertices
        va = np.column_stack([v[:, 0], v[:, 2], -v[:, 1]])
        va[:, 0] += -148.0 - va[:, 0].min()
        va[:, 1] += -186.0 - va[:, 1].min()
        va[:, 2] += (z_top + z_shift) - va[:, 2].max()
        tm.vertices = va
        return tm

    def load_fascia(rel, x_min_asm, z_top, z_shift=0.0):
        tm = trimesh.load(desk_p(rel), force="mesh").copy()
        v = tm.vertices
        va = np.column_stack([v[:, 2], v[:, 1], -v[:, 0]])
        va[:, 0] += x_min_asm - va[:, 0].min()
        va[:, 1] += -186.0 - va[:, 1].min()
        va[:, 2] += (0.5 * z_top + z_shift) - 0.5 * (va[:, 2].min() + va[:, 2].max())
        tm.vertices = va
        return tm

    def load_gate(rel, x_max_asm, y_max_asm, z_min_asm):
        tm = trimesh.load(desk_p(rel), force="mesh").copy()
        v = tm.vertices
        va = np.column_stack([v[:, 0], -v[:, 2], v[:, 1]])
        va[:, 0] += x_max_asm - va[:, 0].max()
        va[:, 1] += y_max_asm - va[:, 1].max()
        va[:, 2] += z_min_asm - va[:, 2].min()
        tm.vertices = va
        return tm

    def load_tray(rel, cx_asm, y_mid_asm, z_min_asm):
        tm = trimesh.load(desk_p(rel), force="mesh").copy()
        v = tm.vertices.copy()
        v[:, 0] += cx_asm - 0.5 * (v[:, 0].min() + v[:, 0].max())
        v[:, 1] += y_mid_asm - 0.5 * (v[:, 1].min() + v[:, 1].max())
        v[:, 2] += z_min_asm - v[:, 2].min()
        tm.vertices = v
        return tm

    def load_clip(rel, x_max_asm=-84.3, y_max_asm=59.4, z_min_asm=94.0):
        tm = trimesh.load(desk_p(rel), force="mesh").copy()
        v = tm.vertices
        va = np.column_stack([-v[:, 2], v[:, 1], v[:, 0]])
        va[:, 0] += x_max_asm - va[:, 0].max()
        va[:, 1] += y_max_asm - va[:, 1].max()
        va[:, 2] += z_min_asm - va[:, 2].min()
        tm.vertices = va
        return tm

    zh = 246.6 + z_gap_mm
    meshes = {
        "Quad_Body":  load_body("quad/DGX_Stack_Quad_Monolith_Body.stl", 246.6, 0.0),
        "Quad_Bezel": load_fascia("quad/DGX_Stack_Quad_Side40PPI_Bezel.stl", -158.0, 246.6, 0.0),
        "Quad_Guard": load_fascia("quad/DGX_Stack_Quad_Orange_FilterGuard.stl", -151.4, 246.6, 0.0),
        "Quad_Gate":  load_gate("quad/DGX_Stack_Quad_Rear_Cable_Gate.stl", +83.2, 45.0, 0.8),
        "Head_Body":  load_body("msa2_switch_head/DGX_Stack_MSA2Switch_Monolith_Body.stl", 144.0, zh),
        "Head_Bezel": load_fascia("msa2_switch_head/DGX_Stack_MSA2Switch_Side40PPI_Bezel.stl", -158.0, 144.0, zh),
        "Head_Guard": load_fascia("msa2_switch_head/DGX_Stack_MSA2Switch_Orange_FilterGuard.stl", -151.4, 144.0, zh),
        "Head_Gate":  load_gate("msa2_switch_head/DGX_Stack_MSA2Switch_Rear_Gate.stl", +83.2, 45.0, zh + 6.6),
        "Head_Tray":  load_tray("msa2_switch_head/DGX_Stack_MSA2Switch_Tray_Insert.stl", -16.5, -68.5, zh + 85.5),
        "NAFC1_Clip": load_clip("optional/DGX_Stack_Optional_NAFC1_Rear_Clip.stl", -84.3, 59.4, 94.0),
    }

    hw_aabbs = {
        "GB0":   ((-75.0, -148.0, 6.2),   (+75.0, +2.0, 56.7)),
        "GB1":   ((-75.0, -148.0, 66.7),  (+75.0, +2.0, 117.2)),
        "GB2":   ((-75.0, -148.0, 127.2), (+75.0, +2.0, 177.7)),
        "GB3":   ((-75.0, -148.0, 187.7), (+75.0, +2.0, 238.2)),
        "MSA2":  ((-111.0, -166.5, zh + 14.5), (+78.0, +29.5, zh + 62.5)),
        "SW":    ((-95.5, -73.5, zh + 87.7),   (+62.5, +27.5, zh + 112.7)),
        "NAFC1": ((-101.7, +32.3, 96.6),       (-87.9, +57.3, 144.6)),
    }
    return meshes, hw_aabbs


def _validate_fit_test_modules(repo_root: str, step_mm: float = 2.0, clearance_mm: float = 0.0):
    if SCRIPT_DIR not in sys.path:
        sys.path.insert(0, SCRIPT_DIR)
    import render_fit_test_suite as FIT

    def desk_p(rel):
        return os.path.join(repo_root, "desktop_stack", "stls", rel)

    def load_body(rel, z_top):
        tm = trimesh.load(desk_p(rel), force="mesh").copy()
        v = tm.vertices
        va = np.column_stack([v[:, 0], v[:, 2], -v[:, 1]])
        va[:, 0] += -148.0 - va[:, 0].min()
        va[:, 1] += -186.0 - va[:, 1].min()
        va[:, 2] += z_top - va[:, 2].max()
        tm.vertices = va
        return tm

    def load_fascia(rel, x_min_asm, z_top):
        tm = trimesh.load(desk_p(rel), force="mesh").copy()
        v = tm.vertices
        va = np.column_stack([v[:, 2], v[:, 1], -v[:, 0]])
        va[:, 0] += x_min_asm - va[:, 0].min()
        va[:, 1] += -186.0 - va[:, 1].min()
        va[:, 2] += 0.5 * z_top - 0.5 * (va[:, 2].min() + va[:, 2].max())
        tm.vertices = va
        return tm

    def load_gate(rel, x_max_asm, y_max_asm, z_min_asm):
        tm = trimesh.load(desk_p(rel), force="mesh").copy()
        v = tm.vertices
        va = np.column_stack([v[:, 0], -v[:, 2], v[:, 1]])
        va[:, 0] += x_max_asm - va[:, 0].max()
        va[:, 1] += y_max_asm - va[:, 1].max()
        va[:, 2] += z_min_asm - va[:, 2].min()
        tm.vertices = va
        return tm

    def load_tray(rel, cx_asm, y_mid_asm, z_min_asm):
        tm = trimesh.load(desk_p(rel), force="mesh").copy()
        v = tm.vertices.copy()
        v[:, 0] += cx_asm - 0.5 * (v[:, 0].min() + v[:, 0].max())
        v[:, 1] += y_mid_asm - 0.5 * (v[:, 1].min() + v[:, 1].max())
        v[:, 2] += z_min_asm - v[:, 2].min()
        tm.vertices = v
        return tm

    def load_clip(rel, x_max_asm=-84.3, y_max_asm=59.4, z_min_asm=94.0):
        tm = trimesh.load(desk_p(rel), force="mesh").copy()
        v = tm.vertices
        va = np.column_stack([-v[:, 2], v[:, 1], v[:, 0]])
        va[:, 0] += x_max_asm - va[:, 0].max()
        va[:, 1] += y_max_asm - va[:, 1].max()
        va[:, 2] += z_min_asm - va[:, 2].min()
        tm.vertices = va
        return tm

    for mk in ("solo", "duo", "quad", "head"):
        sp = FIT.MOD_SPECS[mk]
        d, pfx, z_top = sp["dir"], sp["prefix"], sp["z_top"]
        gate_fn = f"{d}/{pfx}_Rear_Gate.stl" if mk == "head" else f"{d}/{pfx}_Rear_Cable_Gate.stl"
        meshes = {
            f"{mk}_Body":  load_body(f"{d}/{pfx}_Monolith_Body.stl", z_top),
            f"{mk}_Bezel": load_fascia(f"{d}/{pfx}_Side40PPI_Bezel.stl", -158.0, z_top),
            f"{mk}_Guard": load_fascia(f"{d}/{pfx}_Orange_FilterGuard.stl", -151.4, z_top),
            f"{mk}_Gate":  load_gate(gate_fn, +83.2, 45.0, sp["gate_z_min"]),
        }
        hw = {}
        if mk == "head":
            meshes["head_Tray"] = load_tray(f"{d}/{pfx}_Tray_Insert.stl", -16.5, -68.5, 85.5)
            hw["MSA2"] = ((-111.0, -166.5, 14.5), (+78.0, +29.5, 62.5))
            hw["SW"]   = ((-95.5, -73.5, 87.7),   (+62.5, +27.5, 112.7))
        else:
            for bi, zs in enumerate(sp["bays"]):
                hw[f"GB{bi}"] = ((-75.0, -148.0, zs), (+75.0, +2.0, zs + 50.5))
        has_nafc1 = mk in ("duo", "quad")
        if has_nafc1:
            zc_fit = 44.0 if mk == "duo" else 94.0
            meshes["NAFC1_Clip"] = load_clip("optional/DGX_Stack_Optional_NAFC1_Rear_Clip.stl", -84.3, 59.4, zc_fit)
            hw["NAFC1"] = ((-101.7, +32.3, zc_fit + 2.6), (-87.9, +57.3, zc_fit + 50.6))
        cables = FIT.get_desktop_module_cables(mk, z_base=0.0, include_nafc1=has_nafc1)
        for c in cables:
            if c["name"].endswith("_PWM_12V"):
                c.setdefault("hw_trim_start_mm", 6.0)
                c.setdefault("hw_trim_end_mm", 0.0)
            else:
                c.setdefault("hw_trim_start_mm", 0.0 if "PWM" in c["name"] else 4.0)
                c.setdefault("hw_trim_end_mm", 6.0 if ("PWM" in c["name"] and has_nafc1) else 4.0)
        print(f"\n=== FIT-TEST MODULE CABLE AUDIT: {mk} ===", flush=True)
        validate_cables(cables, meshes, hardware_aabbs=hw, step_mm=step_mm, clearance_mm=clearance_mm, raise_on_fail=True, verbose=True)


def get_flagship_msa2_bottom_2x_duo_slim_cable_specs(z_gap_mm: float = 0.0) -> list[dict]:
    """
    Single source of truth for EVERY `MS-A2 + Switch Base (Bottom) + 2x Duo Slim (Top)` flagship rear cable spline (mm).
    Modules (all mechanically interlocked via exact STACK_PINS_XY 45° pyramids!):
      - Tier 1 (Bottom): MS-A2 + Switch Base : Z = 0.0 .. 144.0          (MS-A2 @ 14.5, Switch @ 87.7, PWM @ 38.80, Gate Y=+30.2..+45.0)
      - Tier 2 (Mid)   : Duo Slim #1         : Z = z_s1 .. z_s1 + 127.2  (GB0 @ +6.2, GB1 @ +67.5, PWM @ +32.05, Gate Y=+26.2..+41.0, NA-FC1 @ +42.0)
      - Tier 3 (Top)   : Duo Slim #2         : Z = z_s2 .. z_s2 + 127.2  (GB2 @ +6.2, GB3 @ +67.5, PWM @ +32.05, Gate Y=+26.2..+41.0)
    Total: 21 real 3D NURBS cables (4x PWM + 4x 200GbE QSFP28 Ring + 6x Cat6A Ethernet/Uplink + 6x Power + 1x Sleeved Trunk).
    """
    z_s1 = 144.0 + z_gap_mm
    z_s2 = 144.0 + 127.2 + 2.0 * z_gap_mm
    gb_zs = [z_s1 + 6.2, z_s1 + 67.5, z_s2 + 6.2, z_s2 + 67.5]
    z_a2 = 14.5
    zc_a2 = z_a2 + 15.0   # 29.5
    z_sw = 87.7
    zc_sw = z_sw + 12.5   # 100.2
    z_clip = z_s1 + 42.0  # NA-FC1 holster on Duo Slim #1 (Z = 186.0 .. 238.0, Y = +26.2 .. +55.4)

    specs = []

    # 1. Three PWM Fan Leads -> routed dead-center through the real 6.2 x 6.4 mm PWM grooves into NA-FC1 on Duo Slim #1!
    specs.append({
        "name": "PWM_MSA2Base",
        "pts": [
            (-119.3, -40.0, 38.80), (-119.3, +20.0, 38.80), (-119.3, +32.0, 38.80), (-119.3, +42.0, 38.80),
            (-121.0, +48.5, 92.0), (-121.0, +48.5, 148.0), (-106.0, +47.0, 174.0), (-94.5, +40.0, z_clip + 1.5),
        ],
        "radius": 1.55, "mat_key": "pwm", "boot_key": "boot_blk", "pull_tab_key": None,
        "hw_trim_start_mm": 0.0, "hw_trim_end_mm": 6.0,
    })
    specs.append({
        "name": "PWM_Slim1",
        "pts": [
            (-86.9, -30.0, z_s1 + 32.05), (-86.9, +18.0, z_s1 + 32.05), (-86.9, +29.0, z_s1 + 32.05), (-86.9, +35.0, z_s1 + 32.05),
            (-92.0, +39.0, z_s1 + 37.5), (-94.5, +40.0, z_clip + 1.5),
        ],
        "radius": 1.55, "mat_key": "pwm", "boot_key": "boot_blk", "pull_tab_key": None,
        "hw_trim_start_mm": 0.0, "hw_trim_end_mm": 6.0,
    })
    specs.append({
        "name": "PWM_Slim2",
        "pts": [
            (-86.9, -30.0, z_s2 + 32.05), (-86.9, +18.0, z_s2 + 32.05), (-86.9, +29.0, z_s2 + 32.05), (-86.9, +35.0, z_s2 + 32.05),
            (-94.5, +40.0, z_s2 + 8.0), (-96.5, +40.0, z_clip + 51.0),
        ],
        "radius": 1.55, "mat_key": "pwm", "boot_key": "boot_blk", "pull_tab_key": None,
        "hw_trim_start_mm": 0.0, "hw_trim_end_mm": 6.0,
    })
    # NA-FC1 12V power lead: stays strictly clear of MSA2_Gate (X <= -121, Y >= +48.5) down to bottom exit!
    specs.append({
        "name": "PWM_12V",
        "pts": [
            (-95.0, +40.0, z_clip + 1.5), (-112.0, +49.0, 162.0), (-121.5, +49.0, 148.0),
            (-121.5, +49.0, 20.0), (-118.0, +50.0, 6.8), (-40.0, +51.0, 6.8),
            (+52.0, +51.0, 6.8), (+70.0, +54.0, 6.8), (+72.0, +62.0, 6.8),
        ],
        "radius": 1.50, "mat_key": "pwm", "boot_key": "boot_blk", "pull_tab_key": None,
        "hw_trim_start_mm": 6.0, "hw_trim_end_mm": 0.0,
    })

    # 2. Closed 4-Node 200GbE ConnectX-7 QSFP28 Twinax Ring across Duo Slim #1 & #2!
    for i in range(3):
        z_lo = gb_zs[i] + 17.5
        z_hi = gb_zs[i + 1] + 17.5
        arc_y = +56.0 + (i % 2) * 4.0
        specs.append({
            "name": f"QSFP_{i}to{i+1}",
            "pts": [
                (-32.0, +4.0, z_lo), (-32.0, +22.0, z_lo), (-32.0, +40.0, z_lo), (-32.0, +50.0, z_lo),
                (-43.5, arc_y, 0.5 * (z_lo + z_hi)),
                (-55.0, +50.0, z_hi), (-55.0, +40.0, z_hi), (-55.0, +22.0, z_hi), (-55.0, +4.0, z_hi),
            ],
            "radius": 2.9, "mat_key": "cbl_ring", "boot_key": "boot_cop", "pull_tab_key": "pull_tab",
        })
    specs.append({
        "name": "QSFP_Closer",
        "pts": [
            (-32.0, +4.0, gb_zs[3] + 17.5), (-32.0, +20.0, gb_zs[3] + 17.5),
            (-43.0, +32.0, gb_zs[3] + 17.5), (-43.0, +32.0, z_s2 + 24.0),
            (-43.0, +32.0, z_s1 + 76.0), (-43.0, +32.0, gb_zs[0] + 17.5),
            (-55.0, +20.0, gb_zs[0] + 17.5), (-55.0, +4.0, gb_zs[0] + 17.5),
        ],
        "radius": 2.8, "mat_key": "cbl_ring", "boot_key": "boot_cop", "pull_tab_key": "pull_tab",
    })

    # 3. Cobalt-Blue Cat6A Ethernet: 4x Sparks (TOP) exit cleanly above Slim1_Gate's bottom bar (Z >= 158 mm)
    #    and drop cleanly down Y=+51.5 into Bottom 8-Port Switch Ports 1..4 (Z = 100.2 mm)!
    for gi, zs in enumerate(gb_zs):
        zp = zs + 17.5
        px = -78.5 + gi * 16.0  # Switch Ports 1..4 (-78.5, -62.5, -46.5, -30.5)
        lane_x = -5.4 + gi * 3.6
        if gi == 0:
            pts = [
                (-8.0, +4.0, zp), (-8.0, +22.0, zp),
                (lane_x, +34.0, zp), (lane_x, +51.5, zp - 2.0),
                (lane_x, +51.5, 134.0),
                (px, +51.5, zc_sw + 6.0), (px, +51.5, zc_sw),
                (px, +36.0, zc_sw), (px, +28.5, zc_sw),
            ]
        else:
            pts = [
                (-8.0, +4.0, zp), (-8.0, +20.0, zp),
                (lane_x, +32.2, zp),
                (lane_x, +32.2, z_s1 + 38.0),
                (lane_x, +32.2, z_s1 + 20.0),
                (lane_x, +51.5, z_s1 + 16.0),
                (lane_x, +51.5, 134.0),
                (px, +51.5, zc_sw + 6.0), (px, +51.5, zc_sw),
                (px, +36.0, zc_sw), (px, +28.5, zc_sw),
            ]
        specs.append({
            "name": f"Cat6_GB{gi}",
            "pts": pts,
            "radius": 1.45, "mat_key": "cbl_25g", "boot_key": "boot_blk", "pull_tab_key": None,
        })
    specs.append({
        "name": "Cat6_MSA2",
        "pts": [
            (-4.0, +30.5, zc_a2), (-4.0, +50.0, zc_a2),
            (-14.5, +50.0, zc_sw - 4.0), (-14.5, +50.0, zc_sw),
            (-14.5, +36.0, zc_sw), (-14.5, +28.5, zc_sw),
        ],
        "radius": 1.50, "mat_key": "cbl_25g", "boot_key": "boot_blk", "pull_tab_key": None,
    })
    # Switch Port-8 Uplink drops down Right Channel & exits cleanly through open Bay 0 window (Z=20 mm > bottom bar Z=11.5)!
    specs.append({
        "name": "Cat6_Uplink",
        "pts": [
            (+33.5, +28.5, zc_sw), (+52.0, +36.0, zc_sw),
            (+67.5, +36.0, zc_sw), (+67.5, +36.0, 48.0),
            (+67.5, +36.0, 22.0), (+69.5, +52.0, 18.0), (+72.0, +58.0, 8.5), (+72.0, +62.0, 6.8),
        ],
        "radius": 1.65, "mat_key": "uplink", "boot_key": "boot_blk", "pull_tab_key": None,
    })

    # 4. Unified Right-Side Power Trunk (4x Spark USB-C PD + Switch DC + MS-A2 19V DC -> open Bay 0 exit Z=20 -> desk trunk!)
    for gi, zs in enumerate(gb_zs):
        zp = zs + 17.5
        z_notch = zs + 10.0
        tx = +67.5 + (gi % 2) * 3.5   # +67.5 / +71.0
        ty = +31.8 + (gi // 2) * 2.4  # +31.8 / +34.2
        specs.append({
            "name": f"Pwr_GB{gi}",
            "pts": [
                (+51.0, +4.0, zp), (+51.0, +20.0, zp - 2.0),
                (+55.0, +32.0, z_notch), (tx, ty, z_notch),
                (tx, ty, z_s1 + 10.0), (tx, ty + 2.5, 118.0),
                (tx, ty + 2.5, 28.0), (tx, +52.0, 20.0),
                (+71.0, +56.0, 9.0), (+72.0, +62.0, 6.8),
            ],
            "radius": 1.85, "mat_key": "cbl_pwr", "boot_key": "boot_blk", "pull_tab_key": None,
        })
    specs.append({
        "name": "Pwr_Switch",
        "pts": [
            (+36.0, +18.0, 81.2), (+36.0, +38.0, 81.2), (+36.0, +50.0, 81.2),
            (+48.0, +51.0, 74.0), (+73.5, +50.0, 48.0), (+73.5, +52.0, 18.0),
            (+72.5, +56.0, 8.5), (+72.0, +62.0, 6.8),
        ],
        "radius": 1.45, "mat_key": "cbl_pwr", "boot_key": "boot_blk", "pull_tab_key": None,
    })
    specs.append({
        "name": "Pwr_MSA2",
        "pts": [
            (+60.0, +30.5, zc_a2), (+60.0, +35.0, zc_a2),
            (+72.5, +36.2, zc_a2), (+72.5, +52.0, 21.0),
            (+72.0, +56.0, 9.0), (+72.0, +62.0, 6.8),
        ],
        "radius": 2.15, "mat_key": "cbl_pwr", "boot_key": "boot_blk", "pull_tab_key": None,
    })

    # 5. Single Unified Sleeved Desk Umbilical exiting the bottom-rear collar off the desk!
    specs.append({
        "name": "UnifiedTrunk",
        "pts": [
            (+72.0, +52.0, 6.8), (+72.0, +115.0, 6.8), (+72.0, +158.0, 3.0),
            (+72.0, +176.0, -32.0), (+72.0, +168.0, -180.0),
            (+72.0, +148.0, -450.0), (+72.0, +135.0, -612.0),
        ],
        "radius": 6.4, "mat_key": "pwm", "boot_key": None, "pull_tab_key": None,
        "hw_trim_start_mm": 0.0, "hw_trim_end_mm": 8.0,
    })
    return specs


def _load_flagship_msa2_bottom_2x_duo_slim_meshes(repo_root: str, z_gap_mm: float = 0.0):
    def desk_p(rel):
        return os.path.join(repo_root, "desktop_stack", "stls", rel)

    def load_body(rel, x_min, y_front, z_top, z_off=0.0):
        tm = trimesh.load(desk_p(rel), force="mesh").copy()
        v = tm.vertices
        va = np.column_stack([v[:, 0], v[:, 2], -v[:, 1]])
        va[:, 0] += x_min - va[:, 0].min()
        va[:, 1] += y_front - va[:, 1].min()
        va[:, 2] += (z_top + z_off) - va[:, 2].max()
        tm.vertices = va
        return tm

    def load_fascia(rel, x_min, y_front, z_top, z_off=0.0):
        tm = trimesh.load(desk_p(rel), force="mesh").copy()
        v = tm.vertices
        va = np.column_stack([v[:, 2], v[:, 1], -v[:, 0]])
        va[:, 0] += x_min - va[:, 0].min()
        va[:, 1] += y_front - va[:, 1].min()
        va[:, 2] += (z_off + 0.5 * z_top) - 0.5 * (va[:, 2].min() + va[:, 2].max())
        tm.vertices = va
        return tm

    def load_gate(rel, x_max, y_max, z_min):
        tm = trimesh.load(desk_p(rel), force="mesh").copy()
        v = tm.vertices
        va = np.column_stack([v[:, 0], -v[:, 2], v[:, 1]])
        va[:, 0] += x_max - va[:, 0].max()
        va[:, 1] += y_max - va[:, 1].max()
        va[:, 2] += z_min - va[:, 2].min()
        tm.vertices = va
        return tm

    def load_tray(rel, cx_asm, y_mid_asm, z_min_asm):
        tm = trimesh.load(desk_p(rel), force="mesh").copy()
        v = tm.vertices.copy()
        v[:, 0] += cx_asm - 0.5 * (v[:, 0].min() + v[:, 0].max())
        v[:, 1] += y_mid_asm - 0.5 * (v[:, 1].min() + v[:, 1].max())
        v[:, 2] += z_min_asm - v[:, 2].min()
        tm.vertices = v
        return tm

    def load_clip(rel, x_max_asm, y_max_asm, z_min_asm):
        tm = trimesh.load(desk_p(rel), force="mesh").copy()
        v = tm.vertices
        va = np.column_stack([-v[:, 2], v[:, 1], v[:, 0]])
        va[:, 0] += x_max_asm - va[:, 0].max()
        va[:, 1] += y_max_asm - va[:, 1].max()
        va[:, 2] += z_min_asm - va[:, 2].min()
        tm.vertices = va
        return tm

    z_s1 = 144.0 + z_gap_mm
    z_s2 = 144.0 + 127.2 + 2.0 * z_gap_mm
    z_clip = z_s1 + 42.0

    meshes = {
        "MSA2_Body":  load_body("msa2_switch_head/DGX_Stack_MSA2Switch_Monolith_Body.stl", -148.0, -186.0, 144.0, 0.0),
        "MSA2_Bezel": load_fascia("msa2_switch_head/DGX_Stack_MSA2Switch_Side40PPI_Bezel.stl", -158.0, -186.0, 144.0, 0.0),
        "MSA2_Guard": load_fascia("msa2_switch_head/DGX_Stack_MSA2Switch_Orange_FilterGuard.stl", -151.4, -186.0, 144.0, 0.0),
        "MSA2_Gate":  load_gate("msa2_switch_head/DGX_Stack_MSA2Switch_Rear_Gate.stl", +83.2, 45.0, 6.6),
        "MSA2_Tray":  load_tray("msa2_switch_head/DGX_Stack_MSA2Switch_Tray_Insert.stl", -16.5, -68.5, 85.5),
        "Slim1_Body": load_body("duo_slim/DGX_Stack_DuoSlim_Monolith_Body.stl", -143.0, -182.2, 127.2, z_s1),
        "Slim1_Bez":  load_fascia("duo_slim/DGX_Stack_DuoSlim_Side40PPI_Bezel.stl", -153.0, -182.2, 127.2, z_s1),
        "Slim1_Grd":  load_fascia("duo_slim/DGX_Stack_DuoSlim_Orange_FilterGuard.stl", -146.4, -182.2, 127.2, z_s1),
        "Slim1_Gate": load_gate("duo_slim/DGX_Stack_DuoSlim_Rear_Cable_Gate.stl", +82.8, 41.0, z_s1 + 0.8),
        "NAFC1_Clip": load_clip("duo_slim/DGX_Stack_Optional_NAFC1_Rear_Clip.stl", -84.3, 55.4, z_clip),
        "Slim2_Body": load_body("duo_slim/DGX_Stack_DuoSlim_Monolith_Body.stl", -143.0, -182.2, 127.2, z_s2),
        "Slim2_Bez":  load_fascia("duo_slim/DGX_Stack_DuoSlim_Side40PPI_Bezel.stl", -153.0, -182.2, 127.2, z_s2),
        "Slim2_Grd":  load_fascia("duo_slim/DGX_Stack_DuoSlim_Orange_FilterGuard.stl", -146.4, -182.2, 127.2, z_s2),
        "Slim2_Gate": load_gate("duo_slim/DGX_Stack_DuoSlim_Rear_Cable_Gate.stl", +82.8, 41.0, z_s2 + 0.8),
    }
    hw_aabbs = {
        "MSA2":  ((-111.0, -166.5, 14.5), (+78.0, +29.5, 62.5)),
        "SW":    ((-95.5, -73.5, 87.7),   (+62.5, +27.5, 112.7)),
        "GB0":   ((-75.0, -148.0, z_s1 + 6.2),  (+75.0, +2.0, z_s1 + 56.7)),
        "GB1":   ((-75.0, -148.0, z_s1 + 67.5), (+75.0, +2.0, z_s1 + 118.0)),
        "GB2":   ((-75.0, -148.0, z_s2 + 6.2),  (+75.0, +2.0, z_s2 + 56.7)),
        "GB3":   ((-75.0, -148.0, z_s2 + 67.5), (+75.0, +2.0, z_s2 + 118.0)),
        "NAFC1": ((-101.7, +28.3, z_clip + 2.6), (-87.9, +53.3, z_clip + 50.6)),
    }
    return meshes, hw_aabbs


def main():
    ap = argparse.ArgumentParser(description="Strict 3D Cable-Spline Occlusion & Zero Wall-Clipping Validator")
    ap.add_argument("--mode", choices=["desktop", "duo2", "flagship_msa2_slim", "fit", "tower", "all"], default="desktop")
    ap.add_argument("--repo", default=REPO_ROOT)
    ap.add_argument("--z-gap", type=float, default=0.6, help="Stacking gap in mm (default 0.6 matches gallery renders)")
    ap.add_argument("--step", type=float, default=2.0, help="Arc-length sample step in mm")
    ap.add_argument("--clearance", type=float, default=0.0, help="Extra required surface clearance in mm")
    args = ap.parse_args()

    if args.mode in ("flagship_msa2_slim", "all"):
        print(f"=== NEW FLAGSHIP MS-A2 BASE + 2x DUO SLIM TOP v2.5 CABLE OCCLUSION AUDIT (z_gap={args.z_gap}mm, step={args.step}mm) ===", flush=True)
        meshes, hw_aabbs = _load_flagship_msa2_bottom_2x_duo_slim_meshes(args.repo, z_gap_mm=args.z_gap)
        cables = get_flagship_msa2_bottom_2x_duo_slim_cable_specs(z_gap_mm=args.z_gap)
        validate_cables(
            cables,
            meshes,
            hardware_aabbs=hw_aabbs,
            step_mm=args.step,
            clearance_mm=args.clearance,
            raise_on_fail=True,
            verbose=True,
        )

    if args.mode in ("duo2", "all"):
        print(f"=== FLAGSHIP 2x DUO + HEAD v2.3 CABLE OCCLUSION AUDIT (z_gap={args.z_gap}mm, step={args.step}mm) ===", flush=True)
        meshes, hw_aabbs = _load_duo2_head_stack_meshes(args.repo, z_gap_mm=args.z_gap)
        cables = get_duo2_head_rear_cable_specs(z_gap_mm=args.z_gap)
        validate_cables(
            cables,
            meshes,
            hardware_aabbs=hw_aabbs,
            step_mm=args.step,
            clearance_mm=args.clearance,
            raise_on_fail=True,
            verbose=True,
        )

    if args.mode in ("desktop", "all"):
        print(f"=== DESKTOP STACK v2.3 CABLE OCCLUSION AUDIT (z_gap={args.z_gap}mm, step={args.step}mm) ===", flush=True)
        meshes, hw_aabbs = _load_desktop_stack_meshes(args.repo, z_gap_mm=args.z_gap)
        cables = get_desktop_rear_cable_specs(z_gap_mm=args.z_gap)
        validate_cables(
            cables,
            meshes,
            hardware_aabbs=hw_aabbs,
            step_mm=args.step,
            clearance_mm=args.clearance,
            raise_on_fail=True,
            verbose=True,
        )

    if args.mode in ("fit", "all"):
        _validate_fit_test_modules(args.repo, step_mm=args.step, clearance_mm=args.clearance)

    if args.mode in ("tower", "all"):
        if SCRIPT_DIR not in sys.path:
            sys.path.insert(0, SCRIPT_DIR)
        import render_tower_slr as TWR
        print(f"\n=== 12U TOWER v2.3 CABLE OCCLUSION AUDIT (step={args.step}mm) ===", flush=True)
        stls = TWR.load_all_tower_stls()
        TWR.validate_tower_cables(stls, step_mm=args.step, verbose=True)


if __name__ == "__main__":
    main()
