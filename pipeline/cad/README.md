# Parametric CAD Builders (`pipeline/cad/`)

Deterministic `manifold3d` CAD generators for all **35 zero-support, pre-oriented STLs** in this repository (`22` Desktop Stack + `13` 12U Tower). Every script auto-detects the repository root relative to `__file__` and verifies 3D Boolean hardware clearances (`0.0000 mm³` collision) and layer-by-layer printability before writing STLs.

## Scripts

| Script | Outputs | Description |
| :--- | :--- | :--- |
| [`build_stackable_family_cad.py`](build_stackable_family_cad.py) | `desktop_stack/stls/{solo,solo_92mm,duo,quad,msa2_switch_head,optional}/*.stl` (`22` STLs) + `desktop_stack/docs/STACKABLE_FAMILY_CAD_AUDIT.json` | Builds the complete `v2.1` stackable desktop monolith family with `45°` pyramidal interlocks, `40 PPI` slide-in filtration, and captive ISO 4032 M4 hex-nut slots. |
| [`build_winner_cad.py`](build_winner_cad.py) | Shared geometry & FDM slicer-audit library (also runnable standalone to temp dir) | Core `manifold3d` extrusion, `45°` louver/teardrop primitives, `pre_orient_for_print`, and 6-axis overhang/slicer helpers imported by `build_stackable_family_cad.py`. |
| [`build_tower_zero_support_ci.py`](build_tower_zero_support_ci.py) | `tower/stls/*.stl` (`13` STLs) | Builds the complete 12U DeskPi RackMate T2 Tower (`4×` GB10, `1×` MS-A2 w/ `52 mm` PCIe NIC bay, U3 TL-SG108, U12 NA-FC1, shared `Z = 78.5 mm` Rear Rail Brackets, dual `40 PPI` filter options) with **100% M4 everywhere** (all drop-in captive ISO 4032 M4 hex nuts) and **103/103** 3D Boolean collision checks. |

## Usage (from Repository Root)

```bash
# Rebuild all 13 12U Tower STLs into tower/stls/
uv run --with manifold3d --with trimesh --with numpy --with scipy --with shapely \
  python3 pipeline/cad/build_tower_zero_support_ci.py

# Rebuild all 22 Desktop Stack STLs into desktop_stack/stls/
uv run --with manifold3d --with trimesh --with numpy --with scipy --with shapely \
  python3 pipeline/cad/build_stackable_family_cad.py

# Verify all 35/35 STLs at 0.20 mm layer height with the Rust CI engine
cargo run --release --locked --manifest-path engine/Cargo.toml -- \
  verify-geometry --repo . --layer-height 0.20
```
