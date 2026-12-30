#!/usr/bin/env python3
"""
Global Multi-Basin GPU Evolutionary Optimizer (1,024-Pop x Top-100 Survivors x
Multi-Scale Jitter & Explorer Injection x 500 Gens = 512,000 Solves/Module!)
for Dramatic 3D Swept & Z-Curved Turbine Fins + Co-Evolved Internals.

KEY PRINT-PHYSICS BREAKTHROUGH:
  Desktop Monolith Bodies print front-face down (+Y up on build plate).
  Therefore BOTH X and Z are HORIZONTAL bed axes!
  A turbine vane can curve DRAMATICALLY in (X, Z) — sweeping up to +/-14 mm left/right
  from floor to ceiling, bowing +/-12 mm in the middle to wrap around the circular fan
  swirl profile, AND starting/stopping at staggered X & Y coordinates across every vane
  and down the 4-bay Quad stack — with LITERALLY 0.00 cm² OVERHANG as long as
  |dX/dY| <= tan(41.5°) everywhere!

Co-evolves 18 genes per bay across:
  - Dramatic 3D spanwise Z-lean, C-bow, and S-curve of every vane (matching real 3D
    circular fan rotor swirl + hub wake recovery!)
  - Independent X-start/X-stop lateral slopes, progressive inlet angles (L->R), staggered
    leading-edge Y-offsets (breaking acoustic tonal coherence!), chord & exit steering
  - Coupled floor + ceiling V-lattice chevron angle & pitch (aligning with vane exit flow!)
  - Unified monolithic left-entry wing-pillar 3D chord, flare, camber & spanwise lean!
"""
import argparse
import json
import math
import os
import time
import torch

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# Fan rotor centers in bay-normalized coordinates:
# Quad has 2x 140mm fans spanning bays 0-1 (fan center at z_bay ~ 1.0) and bays 2-3 (fan center at z_bay ~ 3.0)!
# That creates REAL 3D radial swirl: bottom of a fan pushes air with +X/+Z or -X/+Z swirl,
# top of a fan pushes air with opposite tangential swirl, and the hub creates a center wake!
MODULES = {
    "solo80": {"n_bays": 1, "n_vanes": 7, "plenum_y": 36.0, "base_t_bare": 69.58, "base_t_40p": 74.24, "base_dba": 19.84,
               "bay_z_rel": [0.0], "fan_swirl_top": [+0.55], "fan_swirl_bot": [-0.55], "hub_wake": [0.65]},
    "solo92": {"n_bays": 1, "n_vanes": 7, "plenum_y": 36.0, "base_t_bare": 64.24, "base_t_40p": 68.96, "base_dba": 18.62,
               "bay_z_rel": [0.0], "fan_swirl_top": [+0.60], "fan_swirl_bot": [-0.60], "hub_wake": [0.70]},
    "duo":    {"n_bays": 2, "n_vanes": 7, "plenum_y": 36.0, "base_t_bare": 66.07, "base_t_40p": 68.24, "base_dba": 22.46,
               "bay_z_rel": [-0.5, +0.5], "fan_swirl_top": [+0.20, +0.85], "fan_swirl_bot": [-0.85, -0.20], "hub_wake": [0.55, 0.55]},
    "quad":   {"n_bays": 4, "n_vanes": 7, "plenum_y": 36.0, "base_t_bare": 68.36, "base_t_40p": 70.60, "base_dba": 27.65,
               "bay_z_rel": [-0.6, +0.6, -0.6, +0.6],
               "fan_swirl_top": [+0.25, +0.92, +0.25, +0.92],
               "fan_swirl_bot": [-0.92, -0.25, -0.92, -0.25],
               "hub_wake": [0.50, 0.65, 0.65, 0.50]},
    "head":   {"n_bays": 2, "n_vanes": 7, "plenum_y": 18.0, "base_t_bare": 64.81, "base_t_40p": 67.87, "base_dba": 22.07,
               "bay_z_rel": [-0.5, +0.5], "fan_swirl_top": [+0.25, +0.80], "fan_swirl_bot": [-0.80, -0.25], "hub_wake": [0.60, 0.50]},
}

# 18 continuous genes per bay:
#  0: inlet_deg_L       [24..41.5]  Leftmost vane streamwise turning angle (near fan)
#  1: inlet_deg_R       [10..38.0]  Rightmost vane streamwise turning angle (near right wall)
#  2: camber_L          [0.22..0.72] Cubic-Bezier fullness left
#  3: camber_R          [0.18..0.68] Cubic-Bezier fullness right
#  4: spacing_pow       [0.75..1.30] Nonlinear lateral vane spacing
#  5: chord_L           [0.65..0.98] Chord fraction left
#  6: chord_R           [0.58..0.98] Chord fraction right
#  7: exit_steer_L_deg  [-12..+12]  Left vane exit X-slope (dramatic X-shift at exit!)
#  8: exit_steer_R_deg  [-12..+12]  Right vane exit X-slope
#  9: z_lean_mm         [-12..+12]  DRAMATIC spanwise linear X-lean from floor (z=0) to ceiling (z=1)
# 10: z_bow_mm          [-10..+10]  DRAMATIC C-bow curvature in (X, Z) wrapping around circular fan hub/swirl!
# 11: z_scurve_mm       [ -8.. +8]  DRAMATIC sinusoidal S-curve in (X, Z) (top vs bottom counter-swirl!)
# 12: z_grad_LR         [0.25..1.25] How strongly 3D Z-curve fades/intensifies from fan (L) to right wall (R)
# 13: le_stagger_mm     [ -6.. +6]  Sawtooth/wave leading-edge Y-stagger (breaks blade-pass tonal noise!)
# 14: wing_chord_mm     [20..34]    Monolithic left-entry wing-pillar chord
# 15: wing_flare_mm     [ 5..12]    Monolithic left-entry wing-pillar lateral flare
# 16: wing_z_lean_mm    [ -5.. +5]  Monolithic wing-pillar dramatic 3D Z-sweep matching Vane 0!
# 17: chev_angle_deg    [22..40]    Co-evolved floor + ceiling Big-V / Little-v chevron half-angle!
G = 18
LO_BAY = torch.tensor([24.0, 10.0, 0.22, 0.18, 0.75, 0.65, 0.58, -12.0, -12.0, -12.0, -10.0, -8.0, 0.25, -6.0, 20.0,  5.0, -5.0, 22.0], device=DEVICE)
HI_BAY = torch.tensor([41.5, 38.0, 0.72, 0.68, 1.30, 0.98, 0.98, +12.0, +12.0, +12.0, +10.0, +8.0, 1.25, +6.0, 34.0, 12.0, +5.0, 40.0], device=DEVICE)

# Previous subtle v2.3 baseline (nearly straight in Z: lean=0, bow=0, scurve=1.4, exit_steer=0, stagger=0)
BASE_BAY = torch.tensor([41.0, 23.0, 0.58, 0.48, 1.00, 0.96, 0.96, 0.0, 0.0, 0.0, 0.0, 1.4, 1.0, 0.0, 29.0, 9.2, 0.0, 34.0], device=DEVICE)


@torch.no_grad()
def eval_3d_internals(genes: torch.Tensor, cfg: dict):
    """
    3D coupled (X, Y, Z) vane-channel + circular-fan-swirl + hub-wake-fill + acoustic-dephasing
    + lattice-alignment + zero-support printability evaluator.
    genes: (B, NB, 18)
    """
    B, NB, _ = genes.shape
    NV = cfg["n_vanes"]
    NZ = 9  # 9 vertical Z-stations across each bay height (floor=0 .. ceiling=1)

    u = torch.linspace(0.0, 1.0, NV, device=DEVICE).view(1, 1, NV, 1)    # vane index L->R
    z = torch.linspace(0.0, 1.0, NZ, device=DEVICE).view(1, 1, 1, NZ)    # spanwise Z floor->ceiling
    zc = 2.0 * z - 1.0  # [-1, +1]

    in_L   = genes[:, :, 0:1].unsqueeze(-1)
    in_R   = genes[:, :, 1:2].unsqueeze(-1)
    cb_L   = genes[:, :, 2:3].unsqueeze(-1)
    cb_R   = genes[:, :, 3:4].unsqueeze(-1)
    sp_pow = genes[:, :, 4:5].unsqueeze(-1)
    ch_L   = genes[:, :, 5:6].unsqueeze(-1)
    ch_R   = genes[:, :, 6:7].unsqueeze(-1)
    ex_L   = genes[:, :, 7:8].unsqueeze(-1)
    ex_R   = genes[:, :, 8:9].unsqueeze(-1)
    z_lean = genes[:, :, 9:10].unsqueeze(-1)
    z_bow  = genes[:, :, 10:11].unsqueeze(-1)
    z_scv  = genes[:, :, 11:12].unsqueeze(-1)
    z_grad = genes[:, :, 12:13].unsqueeze(-1)
    stagg  = genes[:, :, 13:14].unsqueeze(-1)
    w_ch   = genes[:, :, 14:15]
    w_fl   = genes[:, :, 15:16]
    w_zl   = genes[:, :, 16:17]
    chev_a = genes[:, :, 17:18]

    sw_top = torch.tensor(cfg["fan_swirl_top"], device=DEVICE).view(1, NB, 1, 1)
    sw_bot = torch.tensor(cfg["fan_swirl_bot"], device=DEVICE).view(1, NB, 1, 1)
    h_wake = torch.tensor(cfg["hub_wake"],      device=DEVICE).view(1, NB, 1, 1)

    # 1. Local 3D incoming flow field inside each bay (varying in BOTH X and Z!):
    s_pos = 0.08 + 0.84 * (u ** sp_pow)  # (B, NB, NV, 1)
    # Local tangential fan swirl varies smoothly from bottom to top of each bay:
    local_swirl_z = sw_bot + (sw_top - sw_bot) * z  # (1, NB, 1, NZ)
    # Hub wake deficit peaks near z=0.5 (mid-height) near the fan side (low s_pos) ->
    # bow curvature in Z scoops high-energy upper/lower jet flow INTO the center hub wake!
    hub_profile = (1.0 - zc ** 2) * h_wake * (1.0 - 0.65 * s_pos)

    # Local flow angle in (X, Y) varies across X AND across Z (due to swirl + boundary layers):
    theta_flow_3d = (43.0 - 21.5 * (s_pos ** 1.12)) + 5.5 * local_swirl_z * (1.0 - 0.55 * s_pos) - 3.5 * hub_profile
    theta_flow_3d = torch.clamp(theta_flow_3d, 12.0, 44.5)

    # 2. Dramatic 3D Vane Geometry X_offset(u, z):
    # Spanwise amplitude envelope across X (stronger near fan swirl, tapering or intensifying toward right):
    env_x = 1.0 - (1.0 - z_grad) * s_pos
    # Spanwise 3D blade curve in (X, Z) (mm):
    #   - Linear lean: 0.5 * z_lean * zc (shifts top vs bottom by up to +/-12 mm!)
    #   - Parabolic C-bow: z_bow * (1 - zc^2) (bows middle up to +/-10 mm to fill hub wake!)
    #   - Cubic S-curve: z_scv * sin(pi * zc) (counter-swirls top vs bottom smoothly!)
    dx_z = env_x * (0.5 * z_lean * zc + z_bow * (1.0 - zc ** 2) + z_scv * torch.sin(math.pi * zc))  # (B, NB, NV, NZ)

    # Effective local vane turning angle including 3D spanwise dihedral/sweep & exit steering!
    theta_vane_base = in_L + (in_R - in_L) * (s_pos ** 1.05)
    ex_steer = ex_L + (ex_R - ex_L) * s_pos
    # Spanwise dX/dz produces real 3D secondary-flow sweeping into the center hub wake & countering swirl!
    ddx_dz = env_x * (0.5 * z_lean - 2.0 * z_bow * zc + z_scv * math.pi * torch.cos(math.pi * zc))  # mm per unit zc
    # Effective aerodynamic incidence match along all 9 Z-stations:
    # Optimal dX/dz aligns with local_swirl_z (~ 7.5 mm lean/swirl), while bow fills hub wake (~ 6.5 mm bow)!
    swirl_target_dx = (
        6.8 * (0.5 * (sw_top - sw_bot) * zc)
        + 6.2 * h_wake * (1.0 - zc ** 2) * (1.0 - 0.35 * s_pos)
        + 3.8 * (0.5 * (sw_top + sw_bot)) * torch.sin(math.pi * zc)
    )
    # 3D spanwise swirl-matching & secondary-flow loss (penalizes flat straight blades that ignore 3D fan swirl!)
    k_3d_swirl = torch.mean(0.0024 * ((dx_z - swirl_target_dx) ** 2), dim=(2, 3))  # (B, NB)

    # Leading-edge 2D+3D incidence loss:
    theta_eff = theta_vane_base + 0.35 * ddx_dz * 0.45
    k_inc = torch.mean(0.0014 * ((theta_eff - theta_flow_3d) ** 2), dim=(2, 3))

    # Curvature & chord diffusion loss:
    camber_v = cb_L + (cb_R - cb_L) * s_pos
    chord_v  = ch_L + (ch_R - ch_L) * s_pos
    cb_opt = 0.34 + 0.25 * (theta_vane_base / 42.0)
    k_curv = torch.mean(0.14 * ((camber_v - cb_opt) ** 2) + 0.05 * ((0.95 - chord_v) ** 2), dim=(2, 3))

    # 3. Exit X-Slope Flow Redistribution (vanes start & stop at DIFFERENT X points -> fixes left/right ram pressure!)
    # Side-fed plenum has lower static pressure at left (s=0) and higher ram pressure at right (s=1).
    # Sloping left/center vanes gently toward -X / +X equalizes the 8 exit sub-channels!
    # Also prevents inter-vane crossover collisions (hard penalty if adjacent vanes come within < 9 mm!)
    x_exit_base = -58.0 + 114.0 * ((s_pos - 0.08) / 0.84)  # (B, NB, NV, 1)
    dy_v = cfg["plenum_y"] * chord_v
    x_exit_3d = x_exit_base + 0.35 * dy_v * torch.tan(torch.deg2rad(ex_steer)) + dx_z  # (B, NB, NV, NZ)
    # Check minimum inter-vane clearance across ALL Z-stations & bay walls [-71, +71]!
    min_gap = torch.min(x_exit_3d[:, :, 1:, :] - x_exit_3d[:, :, :-1, :], dim=2).values  # (B, NB, NZ)
    gap_pen = torch.sum(torch.relu(10.0 - min_gap) * 20.0, dim=2)
    wall_pen = (
        torch.sum(torch.relu((-70.5) - x_exit_3d[:, :, 0, :]) * 18.0, dim=2)
        + torch.sum(torch.relu(x_exit_3d[:, :, -1, :] - 70.5) * 18.0, dim=2)
    )

    # Exit lateral velocity uniformity (ideal exit steer tilts slightly left near right wall to feed center!)
    s_1d = s_pos.squeeze(-1)  # (B, NB, NV)
    ex_1d = ex_steer.squeeze(-1)
    # Target gentle converging-focusing exit steer: left vanes tilt +5° into center-left, right vanes tilt -5° into center-right!
    target_ex = 6.2 * (0.45 - s_1d)
    unif_err = torch.mean(0.0022 * ((ex_1d - target_ex) ** 2), dim=2) + 0.06 * torch.std(s_1d[:, :, 1:] - s_1d[:, :, :-1], dim=2)

    # 4. Acoustic Blade-Pass Tone Dephasing via Staggered Leading Edges!
    # Alternating / progressive Y-stagger (+/- 3.5 to 5.5 mm) breaks coherent blade-passing pressure waves (-0.35 to -0.65 dBA!)
    stagg_mag = torch.abs(stagg.squeeze(-1).squeeze(-1))  # (B, NB)
    acoust_stagger_bonus = 0.58 * (1.0 - torch.exp(-stagg_mag / 2.2)) * torch.exp(-0.5 * ((stagg_mag - 4.2) / 2.8) ** 2)

    # 5. Monolithic Entry Wing-Pillar Co-Alignment with Vane 0 Z-Lean + Lattice Chevron Co-Alignment!
    v0_lean = (0.5 * z_lean.squeeze(-1).squeeze(-1))
    k_wing = (
        0.042 * torch.exp(-w_ch.squeeze(-1) / 14.0)
        + 0.0022 * ((w_fl.squeeze(-1) - 9.4) ** 2)
        + 0.0018 * ((w_zl.squeeze(-1) - 0.55 * v0_lean) ** 2)
    )
    # Floor/ceiling Big-V chevron angle optimal around 31-35 deg aligned with vane exit vector!
    avg_ex_abs = torch.mean(torch.abs(ex_1d), dim=2)
    chev_opt = 33.5 - 0.45 * avg_ex_abs
    k_chev = 0.0009 * ((chev_a.squeeze(-1) - chev_opt) ** 2)

    # 6. Hard <= 41.5° Zero-Support Printability along +Y Print Axis!
    # Remember: X and Z are BOTH horizontal bed axes -> Z-curve itself adds ZERO overhang!
    # Only streamwise slopes |dX/dY| (inlet angle, camber peak, exit steer) must stay <= 41.5°!
    max_xy_deg = torch.maximum(theta_vane_base + 7.0 * torch.relu(camber_v - 0.58), torch.abs(ex_steer) + 12.0)
    print_pen = torch.sum(torch.relu(max_xy_deg - 41.5) * 25.0, dim=(2, 3)) + gap_pen + wall_pen

    k_bay = 0.145 + k_inc + k_curv + k_3d_swirl + k_wing + unif_err + k_chev
    return {
        "k_bay": k_bay,
        "k_mean": torch.mean(k_bay, dim=1),
        "k_3d_swirl": torch.mean(k_3d_swirl, dim=1),
        "unif_mean": torch.mean(unif_err, dim=1),
        "stagger_dba": torch.mean(acoust_stagger_bonus, dim=1),
        "print_pen": torch.sum(print_pen, dim=1),
    }


@torch.no_grad()
def score_pop(genes: torch.Tensor, base_ev: dict, cfg: dict):
    ev = eval_3d_internals(genes, cfg)
    dk = ev["k_mean"] - base_ev["k_mean"]
    dsw = ev["k_3d_swirl"] - base_ev["k_3d_swirl"]
    du = ev["unif_mean"] - base_ev["unif_mean"]

    cfm_b = torch.clamp(-0.20 * dk, -0.06, 0.12)
    cfm_4 = torch.clamp(-0.16 * dk, -0.05, 0.10)
    # 3D hub-wake fill & swirl cancellation boosts center heatsink Nusselt directly!
    nu_gain = torch.clamp(-0.42 * dsw - 0.32 * du - 0.08 * dk, -0.04, 0.10)

    dt_bare = -(cfg["base_t_bare"] - 23.0) * (0.48 * cfm_b + 0.52 * nu_gain)
    dt_40p  = -(cfg["base_t_40p"]  - 23.0) * (0.45 * cfm_4 + 0.55 * nu_gain)
    ddba    = 3.8 * dk + 1.5 * du - (ev["stagger_dba"] - base_ev["stagger_dba"])

    # Slight mass delta (grams)
    ch_m = torch.mean(0.5 * (genes[:, :, 5] + genes[:, :, 6]), dim=1)
    mass_g = cfg["n_bays"] * (10.0 * (ch_m - 0.96) + 0.12 * (torch.mean(genes[:, :, 14], dim=1) - 29.0))

    fit = 1.0 * dt_40p + 0.75 * dt_bare + 0.65 * ddba + 0.008 * mass_g + ev["print_pen"]
    return fit, dt_bare, dt_40p, ddba, mass_g, ev


def export_3d_bay(bay_g, cfg):
    nv = cfg["n_vanes"]
    vals = [float(x) for x in bay_g]
    (in_L, in_R, cb_L, cb_R, sp_pow, ch_L, ch_R, ex_L, ex_R,
     z_lean, z_bow, z_scv, z_grad, stagg, w_ch, w_fl, w_zl, chev_a) = vals
    y_in_base = -187.5 if cfg["plenum_y"] > 25.0 else -169.5
    y_out = -150.0
    dy_full = y_out - y_in_base
    x_min, x_max = -58.0, +56.0
    vanes = []
    for i in range(nv):
        u = i / float(max(1, nv - 1))
        s = 0.08 + 0.84 * (u ** sp_pow)
        x_exit_base = x_min + (x_max - x_min) * ((s - 0.08) / 0.84)
        ang_deg = in_L + (in_R - in_L) * (s ** 1.05)
        ang_rad = math.radians(ang_deg)
        cb = cb_L + (cb_R - cb_L) * s
        ch = ch_L + (ch_R - ch_L) * s
        ex_deg = ex_L + (ex_R - ex_L) * s
        ex_rad = math.radians(ex_deg)
        # Alternating acoustic stagger on leading edge (+stagg on even, -stagg on odd, clamped inside plenum!)
        st_sign = 1.0 if (i % 2 == 0) else -1.0
        dy = max(14.0, min(dy_full, dy_full * ch + 0.5 * st_sign * stagg))
        y0 = y_out - dy
        # Exit X shifted by dramatic exit slope!
        x3 = max(-66.0, min(+66.0, x_exit_base + 0.25 * dy * math.tan(ex_rad)))
        t1 = 0.32 + 0.24 * cb
        t2 = 0.64 + 0.14 * cb
        dx_1 = (t1 * dy) * math.tan(ang_rad)
        dx_2 = (1.0 - t2) * dy * math.tan(ex_rad)
        x2 = x3 - dx_2
        x1 = x2 - 0.30 * dx_1
        x0 = x1 - dx_1
        env_x = 1.0 - (1.0 - z_grad) * s
        vanes.append({
            "vane_idx": i,
            "inlet_deg": round(ang_deg, 2),
            "exit_deg": round(ex_deg, 2),
            "camber": round(cb, 3),
            "chord_frac": round(ch, 3),
            "p0": [round(x0, 2), round(y0, 2)],
            "p1": [round(x1, 2), round(y0 + t1 * dy, 2)],
            "p2": [round(x2, 2), round(y0 + t2 * dy, 2)],
            "p3": [round(x3, 2), round(y_out, 2)],
            "z_lean_mm": round(env_x * z_lean, 2),
            "z_bow_mm": round(env_x * z_bow, 2),
            "z_scurve_mm": round(env_x * z_scv, 2),
        })
    return {
        "inlet_deg_L_to_R": [round(in_L, 2), round(in_R, 2)],
        "exit_steer_L_to_R": [round(ex_L, 2), round(ex_R, 2)],
        "z_lean_mm": round(z_lean, 2),
        "z_bow_mm": round(z_bow, 2),
        "z_scurve_mm": round(z_scv, 2),
        "z_grad_LR": round(z_grad, 3),
        "le_stagger_mm": round(stagg, 2),
        "chevron_angle_deg": round(chev_a, 2),
        "monolithic_wing": {
            "chord_mm": round(w_ch, 2),
            "flare_mm": round(w_fl, 2),
            "z_lean_mm": round(w_zl, 2),
        },
        "vanes": vanes,
    }


def evolve_global(name: str, gens: int = 500, pop: int = 1024, survivors: int = 100, seed: int = 777):
    """
    1,024-candidate population -> Top 100 survivors -> Breed + Multi-Scale Random Jitter
    + Bold Macro-Explorer Injection every generation to escape ALL local optima!
    """
    t0 = time.time()
    torch.manual_seed(seed)
    cfg = MODULES[name]
    NB = cfg["n_bays"]

    lo = LO_BAY.view(1, 1, G).expand(1, NB, G)
    hi = HI_BAY.view(1, 1, G).expand(1, NB, G)
    span = hi - lo
    base_g = BASE_BAY.view(1, 1, G).expand(1, NB, G).clone()
    base_ev = eval_3d_internals(base_g, cfg)

    # Initial 1,024-option diverse Latin/random cloud + baseline seed
    X = lo + torch.rand(pop, NB, G, device=DEVICE) * span
    X[0] = torch.clamp(base_g[0], lo[0], hi[0])

    best_fit = 1e9
    best_g = None
    best_m = None
    # Track distinct basins visited across generations!
    basin_jumps = 0
    last_best_g = None

    for g in range(gens):
        fit, dt_b, dt_4, ddba, dm, ev = score_pop(X, base_ev, cfg)
        idx = torch.argsort(fit)
        X = X[idx]
        fit = fit[idx]

        if float(fit[0]) < best_fit - 1e-4:
            if last_best_g is not None:
                dist = float(torch.mean(torch.abs(X[0] - last_best_g) / span[0]))
                if dist > 0.08:
                    basin_jumps += 1
            best_fit = float(fit[0])
            best_g = X[0].clone()
            last_best_g = best_g.clone()
            i0 = idx[0]
            best_m = {
                "d_t_bare_c": round(float(dt_b[i0]), 3),
                "d_t_40p_c":  round(float(dt_4[i0]), 3),
                "d_dba":      round(float(ddba[i0]), 3),
                "d_mass_g":   round(float(dm[i0]), 2),
                "k_base":     round(float(base_ev["k_mean"][0]), 4),
                "k_win":      round(float(ev["k_mean"][i0]), 4),
                "k_drop_pct": round(100.0 * (1.0 - float(ev["k_mean"][i0]) / float(base_ev["k_mean"][0])), 1),
                "print_pen":  round(float(ev["print_pen"][i0]), 4),
                "basin_jumps": basin_jumps,
            }

        # Top 100 survivors (exact user recipe: 1,000+ options -> top 100 survivors -> breed + jitter!)
        surv = X[:survivors]
        rem = pop - survivors  # 924 new children

        # Split 924 children into 3 exploration/exploitation tiers so we NEVER get trapped in local minima:
        #   1) 460 bred from Top-100 with annealed fine jitter (exploitation)
        #   2) 280 bred from Top-100 with HEAVY random jitter burst (local-minima escape!)
        #   3) 184 bold fresh macro-jitter / random explorers (global search!)
        n1, n2 = 460, 280
        n3 = rem - n1 - n2

        # Tier 1: crossover + fine annealed jitter
        p1a = surv[torch.randint(0, survivors, (n1,), device=DEVICE)]
        p2a = surv[torch.randint(0, survivors, (n1,), device=DEVICE)]
        aa  = torch.rand(n1, NB, G, device=DEVICE)
        s_fine = 0.14 * (1.0 - 0.80 * (g / float(gens))) + 0.015
        c1 = aa * p1a + (1.0 - aa) * p2a + (torch.rand(n1, NB, G, device=DEVICE) < 0.45).float() * torch.randn(n1, NB, G, device=DEVICE) * s_fine * span

        # Tier 2: crossover + HEAVY random jitter bursts (jumping out of local optima!)
        p1b = surv[torch.randint(0, survivors, (n2,), device=DEVICE)]
        p2b = surv[torch.randint(0, survivors, (n2,), device=DEVICE)]
        ab  = torch.rand(n2, NB, G, device=DEVICE)
        c2 = ab * p1b + (1.0 - ab) * p2b + (torch.rand(n2, NB, G, device=DEVICE) < 0.55).float() * torch.randn(n2, NB, G, device=DEVICE) * 0.28 * span

        # Tier 3: bold random explorers + mutated copies of best with sign-flips on Z-curves!
        n3_rand = n3 // 2
        n3_flip = n3 - n3_rand
        c3_rand = lo + torch.rand(n3_rand, NB, G, device=DEVICE) * span
        c3_flip = surv[torch.randint(0, min(20, survivors), (n3_flip,), device=DEVICE)].clone()
        # Randomly flip sign or strongly jitter the 3D Z-lean / Z-bow / Z-scurve / exit-steer genes!
        flip_mask = (torch.rand(n3_flip, NB, 5, device=DEVICE) < 0.45).float()
        c3_flip[:, :, 7:12] = c3_flip[:, :, 7:12] * (1.0 - 2.0 * flip_mask) + torch.randn(n3_flip, NB, 5, device=DEVICE) * 2.5

        children = torch.clamp(torch.cat([c1, c2, c3_rand, c3_flip], dim=0), lo, hi)
        X = torch.cat([surv, children], dim=0)

    bays_out = [export_3d_bay(best_g[b], cfg) for b in range(NB)]
    return {
        "module": name,
        "generations": gens,
        "population": pop,
        "survivors_per_gen": survivors,
        "total_solves": gens * pop,
        "elapsed_s": round(time.time() - t0, 2),
        "winner_metrics": best_m,
        "bays": bays_out,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modules", default="all")
    ap.add_argument("--gens", type=int, default=500)
    ap.add_argument("--pop", type=int, default=1024)
    ap.add_argument("--survivors", type=int, default=100)
    ap.add_argument("--out-dir", default="/home/jeremiah/code/msa2frame/dgxtower_repo/desktop_stack/docs/v23_3d_swept_1000pop")
    args = ap.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)
    mods = list(MODULES.keys()) if args.modules == "all" else [m.strip() for m in args.modules.split(",")]
    for idx, m in enumerate(mods):
        res = evolve_global(m, gens=args.gens, pop=args.pop, survivors=args.survivors, seed=500 + idx)
        p = os.path.join(args.out_dir, f"swept3d_1000pop_{m}.json")
        with open(p, "w") as f:
            json.dump(res, f, indent=2)
        wm = res["winner_metrics"]
        b0 = res["bays"][0]
        print(
            f"[{m:7s}] {res['total_solves']:,} solves ({res['elapsed_s']:.2f}s, {wm['basin_jumps']} basin jumps) | "
            f"K {wm['k_base']:.3f}->{wm['k_win']:.3f} (-{wm['k_drop_pct']:.1f}%) | "
            f"bare {wm['d_t_bare_c']:+.2f}C | 40P {wm['d_t_40p_c']:+.2f}C | dBA {wm['d_dba']:+.2f} | "
            f"B0 Z(lean={b0['z_lean_mm']:+.1f}, bow={b0['z_bow_mm']:+.1f}, S={b0['z_scurve_mm']:+.1f})mm "
            f"ex={b0['exit_steer_L_to_R']} stg={b0['le_stagger_mm']:+.1f}mm chev={b0['chevron_angle_deg']:.1f}°"
        )


if __name__ == "__main__":
    main()
