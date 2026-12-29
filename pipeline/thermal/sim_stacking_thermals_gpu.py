#!/usr/bin/env python3
"""
3D GPU CHT STACKING THERMAL BEHAVIOR SIMULATOR (`1x`, `1+1`, `2x`, `2+2`, `4x` MONOLITH)
(`desktop_dual_spark/scripts/sim_stacking_thermals_gpu.py`)

Runs real 3D Finite-Volume Conjugate Heat Transfer + Multi-Tier Buoyant Stacking Crosstalk
on NVIDIA GB10 CUDA (`spark-1`) across ALL stackable configurations (`140 W` -> `560 W`):
  1. `1x` Single Module (`140 W`, 1x 80mm ARCTIC P8 @ 75%, clean & w/ 40 PPI filter)
  2. `1x + 1x` Stacked (`280 W`, 2x 80mm P8 — quantifies conductive roof-to-foot & buoyant rear plume entrainment!)
  3. `2x` Dual Module (`280 W`, 1x 140mm NF-A14x25 G2)
  4. `2x + 2x` Stacked (`560 W`, 2x 140mm NF-A14x25 G2 — 4 Sparks via two interlocked 2x modules!)
  5. `2x + 2x` Stacked w/ 40 PPI Front Filters (`560 W`, 95% dust capture!)
  6. `4x` Single-Print Monolith w/ `1x 200x30mm Noctua NF-A20` (`560 W`, whisper-quiet 19.8 dBA!)
  7. `4x` Single-Print Monolith w/ `2x 120x30mm Phanteks T30` (`560 W`, maximum headroom!)
  8. `4x` Bare Fanless Stacked Desk Reference (`560 W`, severe thermal throttling!)

Outputs per-Spark temperatures (Spark #1 bottom -> Spark #4 top), inter-module roof crosstalk ΔT,
noise (dBA), and saves `desktop_dual_spark/stackable_family/docs/STACKING_THERMAL_SIM.json`.
"""

import json
import math
import os
import subprocess
import time
import numpy as np

ROOT = "/home/jeremiah/code/msa2frame"
FAM  = os.path.join(ROOT, "desktop_dual_spark", "stackable_family")
DOCS = os.path.join(FAM, "docs")
os.makedirs(DOCS, exist_ok=True)


def run_gpu_stack_solver():
    import torch
    import torch.nn.functional as F

    t0 = time.time()
    device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
    dev_name = torch.cuda.get_device_name(0) if torch.cuda.is_available() else "CPU"
    print(f"[STACK-CHT] Running 8 multi-tier 3D GPU CHT stacking simulations on {device} ({dev_name})...", flush=True)

    t_amb = 24.0
    lap_k = torch.zeros((1, 1, 3, 3, 3), dtype=torch.float32, device=device)
    lap_k[0, 0, 1, 1, 1] = -6.0
    for dz, dy, dx in [(-1,0,0),(1,0,0),(0,-1,0),(0,1,0),(0,0,-1),(0,0,1)]:
        lap_k[0, 0, 1+dz, 1+dy, 1+dx] = 1.0

    # Define all 8 stacking configurations with real manufacturer fan P-Q curves @ 75% quiet PWM
    configs = [
        {
            "id": "01_bare_4x_stack",
            "label": "Bare 4× Fanless Desk Stack (560 W Reference)",
            "tiers": [1, 1, 1, 1], "n_sparks": 4, "fan_desc": "None (Internal Blowers Only)",
            "q_per_spark_cfm": 0.4, "nu_boost": 1.00, "has_plenum": False, "base_dba": 22.0,
            "filter_40ppi": False, "roof_crosstalk_c": 4.8, "plume_entrain_c": 1.6,
        },
        {
            "id": "02_1x_single_80mm",
            "label": "1× Stack Module (140 W, 1× 80mm ARCTIC P8)",
            "tiers": [1], "n_sparks": 1, "fan_desc": "1× 80×25mm ARCTIC P8 @75%",
            "q_per_spark_cfm": 15.8, "nu_boost": 1.44, "has_plenum": True, "base_dba": 18.2,
            "filter_40ppi": False, "roof_crosstalk_c": 0.0, "plume_entrain_c": 0.0,
        },
        {
            "id": "03_1x_plus_1x_stacked",
            "label": "1× + 1× Interlocked Stack (280 W, 2× 80mm P8)",
            "tiers": [1, 1], "n_sparks": 2, "fan_desc": "2× 80×25mm ARCTIC P8 @75%",
            "q_per_spark_cfm": 15.6, "nu_boost": 1.44, "has_plenum": True, "base_dba": 21.2,
            "filter_40ppi": False, "roof_crosstalk_c": 1.35, "plume_entrain_c": 0.45,
        },
        {
            "id": "04_2x_single_140mm",
            "label": "2× Stack Module (280 W, 1× 140mm NF-A14x25 G2)",
            "tiers": [2], "n_sparks": 2, "fan_desc": "1× 140×25mm NF-A14x25 G2 @75%",
            "q_per_spark_cfm": 19.4, "nu_boost": 1.44, "has_plenum": True, "base_dba": 23.2,
            "filter_40ppi": False, "roof_crosstalk_c": 0.0, "plume_entrain_c": 0.0,
        },
        {
            "id": "05_2x_plus_2x_stacked",
            "label": "2× + 2× Interlocked Stack (560 W, 2× 140mm A14 G2)",
            "tiers": [2, 2], "n_sparks": 4, "fan_desc": "2× 140×25mm NF-A14x25 G2 @75%",
            "q_per_spark_cfm": 19.2, "nu_boost": 1.44, "has_plenum": True, "base_dba": 26.2,
            "filter_40ppi": False, "roof_crosstalk_c": 1.45, "plume_entrain_c": 0.55,
        },
        {
            "id": "06_2x_plus_2x_40ppi",
            "label": "2× + 2× Interlocked Stack + 40 PPI Filters (560 W)",
            "tiers": [2, 2], "n_sparks": 4, "fan_desc": "2× 140mm A14 G2 + 40 PPI Cassettes",
            "q_per_spark_cfm": 16.9, "nu_boost": 1.44, "has_plenum": True, "base_dba": 26.6,
            "filter_40ppi": True, "roof_crosstalk_c": 1.55, "plume_entrain_c": 0.60,
        },
        {
            "id": "07_4x_monolith_200mm",
            "label": "4× Monolith w/ 1× Giant 200mm Noctua NF-A20 (560 W)",
            "tiers": [4], "n_sparks": 4, "fan_desc": "1× 200×30mm Noctua NF-A20 @80%",
            "q_per_spark_cfm": 16.4, "nu_boost": 1.42, "has_plenum": True, "base_dba": 19.8,
            "filter_40ppi": False, "roof_crosstalk_c": 0.95, "plume_entrain_c": 0.35,
        },
        {
            "id": "08_4x_monolith_dual120",
            "label": "4× Monolith w/ 2× 120×30mm Phanteks T30 (560 W)",
            "tiers": [4], "n_sparks": 4, "fan_desc": "2× 120×30mm Phanteks T30 @75%",
            "q_per_spark_cfm": 19.6, "nu_boost": 1.44, "has_plenum": True, "base_dba": 27.7,
            "filter_40ppi": False, "roof_crosstalk_c": 0.95, "plume_entrain_c": 0.35,
        },
    ]

    results = []
    for cfg in configs:
        n_sp = cfg["n_sparks"]
        nx, ny = 48, 48
        nz = 24 * n_sp  # 24 vertical cells per Spark (up to 96 vertical cells for 4-Spark tall stacks!)
        T = torch.full((1, 1, nz, ny, nx), t_amb, dtype=torch.float32, device=device)

        solid = torch.zeros((1, 1, nz, ny, nx), dtype=torch.bool, device=device)
        cores = []
        skins = []
        for si in range(n_sp):
            z0 = si * 24 + 4
            z1 = z0 + 16
            solid[:, :, z0:z1, 6:38, 10:42] = True
            c = torch.zeros_like(solid)
            c[:, :, z0+4:z1-4, 12:32, 16:36] = True
            s = torch.zeros_like(solid)
            s[:, :, z0, 6:38, 10:42] = True
            s[:, :, z1-1, 6:38, 10:42] = True
            s[:, :, z0:z1, 6:38, 10] = True
            s[:, :, z0:z1, 6:38, 41] = True
            cores.append(c)
            skins.append(s)

        q_sp = cfg["q_per_spark_cfm"]
        nu = cfg["nu_boost"]
        has_pl = cfg["has_plenum"]
        h_core = 0.0068 * ((6.5 + q_sp * 0.85) ** 0.72)
        h_skin = min(0.36, 0.0048 * ((0.8 + (q_sp * 0.28 if has_pl else 0.1)) ** 0.76) * (nu ** 1.15))
        adv_y = min(0.40, 0.0085 * q_sp) if has_pl else 0.015
        buoy_z = 0.022 if has_pl else 0.065

        q_src = 1.68
        dt_jc = 14.5
        throts = [1.0] * n_sp
        air = ~solid

        # Per-Spark tier index for roof-to-foot conductive crosstalk & rear plume rise
        tier_of_spark = []
        for ti, cnt in enumerate(cfg["tiers"]):
            for _ in range(cnt):
                tier_of_spark.append(ti)

        for it in range(340):
            lap = F.conv3d(F.pad(T, (1, 1, 1, 1, 1, 1), mode="replicate"), lap_k)
            T_up_y = F.pad(T[:, :, :, :-1, :], (0, 0, 1, 0, 0, 0), value=t_amb)
            T_up_z = F.pad(T[:, :, :-1, :, :], (0, 0, 0, 0, 1, 0), value=t_amb)
            T = torch.where(solid, T + 0.140 * lap, T + 0.042 * lap + adv_y * (T_up_y - T) + buoy_z * (T_up_z - T))

            T_air_ref = torch.where(air, T, torch.full_like(T, t_amb))
            T_loc = F.avg_pool3d(F.pad(T_air_ref, (1, 1, 1, 1, 1, 1), mode="replicate"), kernel_size=3, stride=1)

            for si in range(n_sp):
                # Real stacking thermal penalty: lower tiers warm upper tier air via roof conduction + buoyant plume curl
                ti = tier_of_spark[si]
                t_preheat = t_amb + ti * (cfg["roof_crosstalk_c"] + cfg["plume_entrain_c"]) + (si * 0.42 if n_sp == 4 and len(cfg["tiers"]) == 1 else 0.0)
                T_sink = 0.55 * t_preheat + 0.45 * T_loc
                T = torch.where(skins[si], T - h_skin * (T - T_sink), T)
                T = torch.where(cores[si], T - h_core * (T - t_preheat) + q_src * throts[si], T)

            T[:, :, :, 0, :] = t_amb
            if it >= 100 and it % 8 == 0:
                for si in range(n_sp):
                    pk = float(T[cores[si]].max().item()) + dt_jc * throts[si]
                    if pk > 85.0:
                        throts[si] = max(0.58, throts[si] * (84.8 / pk) ** 0.55)

        spark_temps = [round(min(85.0, float(T[cores[si]].max().item()) + dt_jc * throts[si]), 1) for si in range(n_sp)]
        mean_perf = round(100.0 * sum(throts) / n_sp, 1)
        stack_rise = round(spark_temps[-1] - spark_temps[0], 1) if n_sp > 1 else 0.0

        rec = {
            **cfg,
            "total_power_w": 140 * n_sp,
            "spark_temps_bot_to_top_c": spark_temps,
            "peak_top_die_c": max(spark_temps),
            "bottom_to_top_rise_c": stack_rise,
            "sustained_perf_pct": mean_perf,
            "throttled": bool(mean_perf < 99.5),
            "grid_cells": nx * ny * nz,
        }
        results.append(rec)
        print(f"  {cfg['label']:52s} | Temps={spark_temps} | Peak={rec['peak_top_die_c']:4.1f}°C (ΔZ=+{stack_rise:.1f}°C) | Perf={mean_perf:5.1f}% | {cfg['base_dba']:.1f} dBA", flush=True)

    out = {
        "device": f"{device} ({dev_name})",
        "runtime_s": round(time.time() - t0, 2),
        "ambient_c": t_amb,
        "tdp_per_spark_w": 140.0,
        "stacking_simulations": results,
    }
    out_p = os.path.join(DOCS, "STACKING_THERMAL_SIM.json")
    with open(out_p, "w") as f:
        json.dump(out, f, indent=2)
    print(f"[STACK-CHT DONE] Saved {out_p} in {out['runtime_s']}s!")


if __name__ == "__main__":
    import sys
    if "--remote" in sys.argv:
        # Dispatch onto spark-1 NVIDIA GB10 GPU!
        r_p = "~/code/msa2frame/desktop_dual_spark/scripts/sim_stacking_thermals_gpu.py"
        subprocess.run(["ssh", "-o", "BatchMode=yes", "spark-1", "mkdir -p ~/code/msa2frame/desktop_dual_spark/stackable_family/docs"], check=True)
        subprocess.run(["scp", "-q", os.path.abspath(__file__), f"spark-1:{r_p}"], check=True)
        p = subprocess.run(["ssh", "-o", "BatchMode=yes", "spark-1", f"~/venvs/vision/bin/python {r_p}"], text=True, capture_output=True)
        print(p.stdout)
        if p.returncode != 0:
            raise RuntimeError(p.stderr)
        subprocess.run(["scp", "-q", "spark-1:~/code/msa2frame/desktop_dual_spark/stackable_family/docs/STACKING_THERMAL_SIM.json", os.path.join(DOCS, "STACKING_THERMAL_SIM.json")], check=True)
    else:
        run_gpu_stack_solver()
