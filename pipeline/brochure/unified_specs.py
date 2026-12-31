#!/usr/bin/env python3
"""
SINGLE SOURCE OF TRUTH — UNIFIED HARDWARE SPECS (LITERS, TEMPS, NOISE, WALL HEAT, DEAD-FAN)
(`pipeline/brochure/unified_specs.py`)

Consumed by:
  - `pipeline/brochure/apply_catalog_callouts.py` (Repo-root `catalog/`, Pages 01-16 incl. 12U Tower)
  - `pipeline/brochure/build_instagram_carousel.py` (Repo-root `catalog/instagram/`, 12-slide v2.5 Carousel)

Guarantees that EVERY SINGLE PAGE of the catalog and EVERY SINGLE IG slide reports the EXACT SAME
CAD external volume (Liters), verified `ci_report.json` thermal/acoustic/wall-heat/dead-fan telemetry,
mass, and STL/OEM counts across all 7 hardware products + both 735 W Flagship stacks!
"""

import json
import math
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def _sum_dba(values):
    return 10.0 * math.log10(sum(10.0 ** (v / 10.0) for v in values))


def load_unified_specs(repo: Path = REPO) -> dict:
    ci = json.loads((repo / "ci_report.json").read_text())
    phys = {e["enclosure_id"]: e for e in ci["physics"]["enclosures"]}
    ac = {e["enclosure_id"]: e for e in ci["acoustics"]["enclosures"]}

    def _row(key, name, subtitle, eid, dims_mm, liters, mass_g, fan_str, folder):
        p = phys[eid]
        a = ac[eid]
        af = p["airflow_test"]
        th = p["thermal_test"]
        return {
            "key": key,
            "name": name,
            "subtitle": subtitle,
            "eid": eid,
            "dims_mm": dims_mm,
            "liters": liters,
            "liters_str": f"{liters:.2f} L",
            "mass_g": mass_g,
            "tdp_w": th["enclosure_tdp_w"],
            "fan": fan_str,
            "rpm": a["rpm_operating"],
            "pwm_pct": a["pwm_pct"],
            "cfm_bare": af["intake_cfm"],
            "cfm_40p": af["filter_40ppi_clean_cfm"],
            "die_bare": th["peak_die_c"],
            "die_40p": th["peak_die_40ppi_clean_c"],
            "die_dust": th["peak_die_40ppi_50dust_c"],
            "dba_bare": a["spl_bare_1m_dba"],
            "dba_40p": a["spl_40ppi_clean_1m_dba"],
            "wall_bare": th["peak_printed_wall_c"],
            "wall_mean": th["mean_printed_wall_c"],
            "wall_dust": th["peak_printed_wall_40ppi_50dust_c"],
            "dead_t85_min": th["fan_fail_time_to_throttle_min"],
            "dead_pwr_pct": th["fan_fail_sustained_power_pct"],
            "dead_wall_85": th["fan_fail_peak_wall_throttled_c"],
            "dead_wall_95": th["fan_fail_peak_wall_shutdown_c"],
            "asa_margin": th["asa_hdt_margin_fan_fail_c"],
            "folder": folder,
        }

    u = {}
    u["solo"] = _row(
        "solo", "SOLO", "1× GB10 · 84 mm H", "1x_solo",
        "241 × 216 × 84 mm", 4.38, 615, "1× 80mm P8", "solo/",
    )
    u["duo_slim_vert"] = _row(
        "duo_slim_vert", "DUO SLIM VERT", "2× GB10 · Vertical Fan-Up", "2x_duo_slim_sidemount",
        "125 × 202 × 240 mm", 5.96, 777, "1× 120mm T30", "duo_slim_vert/",
    )
    u["duo_slim_vert"]["dead_wall_fanup"] = 63.6  # -6.7°C passive chimney bonus

    u["duo_slim"] = _row(
        "duo_slim", "DUO SLIM", "2× GB10 · Interlocking Top-Stand", "2x_duo_slim_horiz",
        "236 × 208 × 127 mm", 6.24, 798, "1× 120mm T30", "duo_slim/",
    )
    u["duo_classic"] = _row(
        "duo_classic", "DUO CLASSIC", "2× GB10 · Flush Vertical Tower", "2x_duo_stackable",
        "241 × 216 × 128 mm", 6.67, 875, "1× 120mm T30", "duo_classic/",
    )
    u["quad"] = _row(
        "quad", "QUAD MONOLITH", "4× GB10 · 560 W Monolith", "4x_quad",
        "241 × 216 × 247 mm", 12.85, 1534, "2× 120mm T30", "quad/",
    )
    u["msa2_base"] = _row(
        "msa2_base", "MS-A2 + SWITCH", "Host + PCIe NIC + 8P Switch", "msa2_switch_head",
        "241 × 216 × 144 mm", 7.50, 922, "1× 120mm T30", "msa2_switch_head/",
    )

    # 12U DGX Tower (DeskPi RackMate T2: 282 × 254 × 564 mm = 40.40 L external chassis!)
    t_gb = _row(
        "tower_gb10", "12U TOWER (GB10 BAY)", "2U Isolated GB10 Bay", "tower_gb10",
        "199 × 216 × 88 mm", 3.78, 345, "2× 80mm P8", "dgx_tower/stls/",
    )
    t_a2 = _row(
        "tower_msa2", "12U TOWER (MS-A2 BAY)", "2U MS-A2 + PCIe NIC Bay", "tower_msa2",
        "205 × 216 × 88 mm", 3.90, 260, "2× 80mm P8", "dgx_tower/stls/",
    )
    u["tower_gb10"] = t_gb
    u["tower_msa2"] = t_a2
    u["tower_12u"] = {
        "key": "tower_12u",
        "name": "12U DGX TOWER",
        "subtitle": "RackMate T2 · 4× GB10 + MS-A2 + SW",
        "dims_mm": "282 × 254 × 564 mm",
        "liters": 40.40,
        "liters_str": "40.40 L",
        "mass_g": 2530,
        "tdp_w": 750.1,
        "fan": "10× 80mm P8",
        "rpm": t_gb["rpm"],
        "pwm_pct": t_gb["pwm_pct"],
        "cfm_bare": 4 * t_gb["cfm_bare"] + t_a2["cfm_bare"],
        "cfm_40p": 4 * t_gb["cfm_40p"] + t_a2["cfm_40p"],
        "die_bare": t_gb["die_bare"],
        "die_40p": t_gb["die_40p"],
        "die_dust": t_gb["die_dust"],
        "msa2_die_bare": t_a2["die_bare"],
        "msa2_die_40p": t_a2["die_40p"],
        "dba_bare": _sum_dba([t_gb["dba_bare"]] * 4 + [t_a2["dba_bare"]]),
        "dba_40p": _sum_dba([t_gb["dba_40p"]] * 4 + [t_a2["dba_40p"]]),
        "wall_bare": max(t_gb["wall_bare"], t_a2["wall_bare"]),
        "wall_dust": max(t_gb["wall_dust"], t_a2["wall_dust"]),
        "dead_t85_min": min(t_gb["dead_t85_min"], t_a2["dead_t85_min"]),
        "dead_wall_85": max(t_gb["dead_wall_85"], t_a2["dead_wall_85"]),
        "dead_wall_95": max(t_gb["dead_wall_95"], t_a2["dead_wall_95"]),
        "asa_margin": min(t_gb["asa_margin"], t_a2["asa_margin"]),
        "folder": "dgx_tower/stls/",
    }

    # Two Official 735 W Flagship Desktop Stacks
    u["flagship_a"] = {
        "key": "flagship_a",
        "name": "FLAGSHIP A (HERO)",
        "subtitle": "MS-A2 Base + 2× Duo Slim Top",
        "dims_mm": "241 × 216 × 398 mm",
        "liters": round(u["msa2_base"]["liters"] + 2 * u["duo_slim"]["liters"], 2),  # 19.98 L
        "liters_str": "19.98 L",
        "mass_g": u["msa2_base"]["mass_g"] + 2 * u["duo_slim"]["mass_g"],
        "tdp_w": 735.0,
        "fan": "3× 120mm T30",
        "rpm": u["duo_slim"]["rpm"],
        "cfm_bare": u["msa2_base"]["cfm_bare"] + 2 * u["duo_slim"]["cfm_bare"],
        "cfm_40p": u["msa2_base"]["cfm_40p"] + 2 * u["duo_slim"]["cfm_40p"],
        "die_bare": u["duo_slim"]["die_bare"],
        "die_40p": u["duo_slim"]["die_40p"],
        "die_dust": u["duo_slim"]["die_dust"],
        "msa2_die_bare": u["msa2_base"]["die_bare"],
        "msa2_die_40p": u["msa2_base"]["die_40p"],
        "dba_bare": _sum_dba([u["duo_slim"]["dba_bare"]] * 2 + [u["msa2_base"]["dba_bare"]]),
        "dba_40p": _sum_dba([u["duo_slim"]["dba_40p"]] * 2 + [u["msa2_base"]["dba_40p"]]),
        "wall_bare": u["duo_slim"]["wall_bare"],
        "wall_dust": u["duo_slim"]["wall_dust"],
        "dead_t85_min": u["duo_slim"]["dead_t85_min"],
        "dead_wall_85": u["duo_slim"]["dead_wall_85"],
        "asa_margin": u["duo_slim"]["asa_margin"],
    }
    u["flagship_b"] = {
        "key": "flagship_b",
        "name": "FLAGSHIP B (TOWER)",
        "subtitle": "2× Duo Classic + MS-A2 Top",
        "dims_mm": "241 × 216 × 401 mm",
        "liters": round(u["msa2_base"]["liters"] + 2 * u["duo_classic"]["liters"], 2),  # 20.84 L
        "liters_str": "20.84 L",
        "mass_g": u["msa2_base"]["mass_g"] + 2 * u["duo_classic"]["mass_g"],
        "tdp_w": 735.0,
        "fan": "3× 120mm T30",
        "rpm": u["duo_classic"]["rpm"],
        "cfm_bare": u["msa2_base"]["cfm_bare"] + 2 * u["duo_classic"]["cfm_bare"],
        "cfm_40p": u["msa2_base"]["cfm_40p"] + 2 * u["duo_classic"]["cfm_40p"],
        "die_bare": u["duo_classic"]["die_bare"],
        "die_40p": u["duo_classic"]["die_40p"],
        "die_dust": u["duo_classic"]["die_dust"],
        "msa2_die_bare": u["msa2_base"]["die_bare"],
        "msa2_die_40p": u["msa2_base"]["die_40p"],
        "dba_bare": _sum_dba([u["duo_classic"]["dba_bare"]] * 2 + [u["msa2_base"]["dba_bare"]]),
        "dba_40p": _sum_dba([u["duo_classic"]["dba_40p"]] * 2 + [u["msa2_base"]["dba_40p"]]),
        "wall_bare": u["duo_classic"]["wall_bare"],
        "wall_dust": u["duo_classic"]["wall_dust"],
        "dead_t85_min": u["duo_classic"]["dead_t85_min"],
        "dead_wall_85": u["duo_classic"]["dead_wall_85"],
        "asa_margin": u["duo_classic"]["asa_margin"],
    }

    geo = ci["geometry"]
    pmat = ci["partner_matrix"]
    u["meta"] = {
        "total_stls": geo["total_stls"],
        "passed_stls": geo["passed_stls"],
        "desktop_stls": sum(1 for s in geo["stls"] if s["group"] == "dgx_stack"),
        "tower_stls": sum(1 for s in geo["stls"] if s["group"] == "tower"),
        "total_oem": pmat["total_combinations"],
        "passed_oem": pmat["passed_combinations"],
        "ci_sha": ci.get("report_sha256", "")[:16],
    }
    return u


if __name__ == "__main__":
    sp = load_unified_specs()
    for k in ("solo", "duo_slim_vert", "duo_slim", "duo_classic", "msa2_base", "quad", "flagship_a", "flagship_b", "tower_12u"):
        r = sp[k]
        print(f"{r['name']:22s} | {r['liters_str']:8s} | {r['tdp_w']:5.0f}W | die={r['die_bare']:.1f}/{r['die_40p']:.1f}C | dBA={r['dba_bare']:.1f}/{r['dba_40p']:.1f} | wall={r['wall_bare']:.1f}C | dead={r['dead_wall_85']:.1f}C")
