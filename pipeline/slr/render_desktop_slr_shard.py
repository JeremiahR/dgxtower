#!/usr/bin/env python3
"""
Unified Desktop SLR Shard Dispatcher (`pipeline/slr/render_desktop_slr_shard.py`).

Single entry point for the `slr:desktop` DAG node: fans out all canonical Desktop renders
directly into `dgx_stack/media/renders/*.jpg` across `spark-1..4` with zero versioned
subdirectories.

Supported shard names:
  - `lineup`, `windtunnel`          -> 30_family_6_modules_lineup_slr.jpg, 31_windtunnel_6_modules_thermal_slr.jpg
  - `hero_1`, `hero_2`, `hero_3`, `hero_4` -> 10_hero_wide, 02_hero_front_34, 11_rear_34, 25_stacking_configurations
  - `suite_1`, `suite_2`, `suite_3`, `suite_5`, `suite_6`, `suite_7`, `suite_9` -> 32..38 canonical SLR plates
"""

import argparse
import os
import sys

SLR_DIR = os.path.dirname(os.path.abspath(__file__))
if SLR_DIR not in sys.path:
    sys.path.insert(0, SLR_DIR)

ALL_SHARDS = [
    "hero_0", "lineup", "windtunnel",
    "hero_1", "hero_2", "hero_3", "hero_4",
    "suite_1", "suite_2", "suite_3", "suite_5", "suite_6", "suite_7", "suite_9",
]


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--shards", default=",".join(ALL_SHARDS), help="Comma-separated desktop SLR shard IDs")
    ap.add_argument("--samples", type=int, default=160)
    args = ap.parse_args(argv)

    shards = [s.strip() for s in args.shards.split(",") if s.strip()]
    for tok in shards:
        if tok in ("lineup", "windtunnel"):
            import render_cat04_cat06_6up_v25 as C6
            C6.render_mode(tok, samples=args.samples, res=(3056, 750))
        elif tok.startswith("hero_"):
            import render_v25_flagship_wired as FW
            sid = int(tok.split("_", 1)[1])
            FW.HERO_SHOTS[sid](args.samples)
        elif tok.startswith("suite_"):
            import render_v25_suite as V25
            sid = int(tok.split("_", 1)[1])
            V25.SHOTS[sid](args.samples, (2400, 1800))
        else:
            raise ValueError(f"Unknown desktop SLR shard: {tok}")


if __name__ == "__main__":
    main()
