# Rust Hardware DAG, CI Gates & Repository Architecture

> [← Back to README](../README.md) · [Desktop Stack](DESKTOP_STACK.md) · [12U Rack](TOWER_12U.md) · [Thermals & OEM](THERMALS_AND_OEM.md) · [Gallery & Media](GALLERY_AND_MEDIA.md) · [Architecture & CI](ARCHITECTURE_AND_CI.md) · [Changelog](CHANGELOG.md)

## 5. Unified Rust Hardware DAG Framework & Cluster Orchestration (`engine/` + `pipeline/`)

Every single deliverable in this repository — STLs, zero-support slicer audits, 8-assembly mechanical/bolt/NIC/wire checks, 21/21 NURBS cable occlusion, 3D CHT thermals, psychoacoustics, 54/54 OEM partner matrix, scientific figures, architectural interior CAD plates (`slr:interior`), 20-plate per-model & all-stack fit-test renders (`slr:fit_tests`), 4K wired flagship & penthouse SLR photography, 12-page editorial monograph, and launch videos — is wired into one 18-node SHA-256 content-addressed DAG ([`hardware_dag.json`](../hardware_dag.json), driven by [`hardware_spec.json`](../hardware_spec.json) and executed by [`engine/src/dag.rs`](../engine/src/dag.rs)). Editing any upstream spec or STL automatically invalidates only its affected downstream DAG frontier and fans sharded workloads across `spark-1..4` via SSH/rsync:

```mermaid
flowchart LR
  spec["spec | hardware_spec.json (v2.5)"]
  cad_desktop["cad:desktop | 32 STLs"]
  cad_tower["cad:tower | 13 STLs"]
  ci_geometry["ci:geometry | cluster_shard (45 STLs)"]
  ci_mechanics["ci:mechanics | 8 Assemblies · 17 Rust Tests"]
  ci_cables["ci:cables | 21/21 NURBS Occlusion"]
  ci_thermals["ci:thermals | cluster_gpu (8x 3D CHT)"]
  ci_acoustics["ci:acoustics | RPM^5 · 8-Band SPL"]
  ci_partners["ci:partners | cluster_shard (54 Matrix)"]
  sci_figures["sci:figures | 240/300 DPI Plots"]
  slr_interior["slr:interior | cluster_shard (10× 12MP Sq)"]
  slr_fit_tests["slr:fit_tests | cluster_shard (20 Plates: FIT_01..22)"]
  slr_desktop["slr:desktop | cluster_shard (13 Shards -> media/renders/)"]
  slr_tower["slr:tower | cluster_shard (T01..T08 SLR)"]
  magazine_catalog["magazine:catalog | 16-Page Root catalog/ (Desktop + 12U Tower)"]
  magazine_instagram["magazine:instagram | 12-Slide Root instagram/"]
  video_v25["video:v25_release | cluster_shard (90s v2.5 Release Film)"]
  video_launch["video:launch | cluster_gpu (1080p Technical Films)"]

  spec --> cad_desktop & cad_tower
  cad_desktop & cad_tower --> ci_geometry --> ci_mechanics
  ci_mechanics --> ci_cables & ci_thermals
  ci_thermals --> ci_acoustics --> ci_partners
  ci_cables --> ci_partners
  ci_partners --> sci_figures & slr_interior & slr_fit_tests
  sci_figures --> slr_desktop & slr_tower
  slr_desktop & slr_tower & slr_interior & slr_fit_tests --> magazine_catalog
  slr_desktop & slr_tower & slr_interior --> magazine_instagram
  magazine_catalog & magazine_instagram --> video_v25 & video_launch
```

### Reproduce Everything Locally or Across a DGX Cluster

```bash
# 1. Run all 17 Rust unit, dual-orientation gravity/stacking, wired flagship & structural diagnostic integration tests from repo root
cargo test --release --locked

# 2. Run the complete 45-STL + 8-Assembly Mechanics/Gravity/Orientation + 8-Thermal + 8-Acoustics + 54-OEM CI gate
cargo run --release --locked -- verify-all --repo . --layer-height 0.20 --out ci_report.json

# 3. Inspect individual verification gates
cargo run --release --locked -- verify-mechanics --repo .
cargo run --release --locked -- verify-acoustics --repo .
cargo run --release --locked -- verify-partners --repo .

# 4. Inspect the SHA-256 content-addressed Hardware DAG & DGX cluster shard assignments
cargo run --release --locked -- dag plan --repo . --hosts spark-1,spark-2,spark-3,spark-4

# 5. Incrementally rebuild any target (or the full DAG) locally or fanned out across spark-1..4
cargo run --release --locked -- dag build --repo . --target ci:partners --cluster --hosts spark-1,spark-2,spark-3,spark-4
```

### Repository Architecture

- **Declarative Specs:** [`hardware_spec.json`](../hardware_spec.json) (v2.4 Option B dimensions, universal case-mounted French-cleat NA-FC1, 2-fan unified ecosystem, 100% M4 policy, standard 26 AWG 4-pin PWM cable spec, zero-flex drop-in policy, acoustic limits), [`partner_models.json`](../partner_models.json) (9 GB10 OEM partner SKUs), [`hardware_dag.json`](../hardware_dag.json) (18-node content-addressed DAG).
- **Rust CI & DAG Engine ([`engine/`](../engine/)):** `stl.rs`, `slicer_ci.rs` (`0.20 mm` zero-support gate + real two-sided `<= 2.6 mm` circular micro-bore bridge verification), `mechanics_ci.rs` (`8/8` assemblies: `57/57` captive M4 nuts `30°` anti-rotation & `-Z` gravity occluded, `69/69` ISO M4/EIA bolts, `26/26` body pockets `>= 1.60 mm` solid walls, `4/4` triangle-free rigid drop-in L-hook sweeps at `1.0 mm` steps + `-Z` gravity support, `4/4` universal case-mounted French-cleat `NA-FC1` clip checks on `Solo`/`Duo`/`Head`/`Quad` w/ `25.60 mm` cavity, `Ø 17 mm` dial clearance & independent Gate removal, `Head` Bay 2 switch `+1.5/+2.5 mm` rubber-foot `+Y` lock, `4/4` top-drop `40 PPI` filter gravity checks, `4/4` narrow `<= 45 mm²` PWM wire grooves, `MS-A2 + PCIe NIC` full slide-out, `39/39` 3D routed cable splines, `0` leak rays), `tests/assembly_gravity_orientation_integration.rs` (cross-module 7-pair stacking gravity/4-way shear + full 3-tier `2× Duo + Head` + 13/13 Tower STLs + VDI 2230 bolt, case impact/buckling & mount strength diagnostics), `fluid_thermal.rs` (`dx = 2.0 mm` water/air/3D CHT), `acoustics.rs` (`RPM⁵` + 8-band octave SPL), `partners.rs` (`36/36` SAT + CHT), `dag.rs` (SHA-256 cache + multi-host SSH/rsync cluster fan-out). Automated via [`.github/workflows/ci.yml`](../.github/workflows/ci.yml).
- **End-to-End Pipeline Scripts ([`pipeline/`](../pipeline/)):**
  - [`pipeline/cad/`](../pipeline/cad/) — Manifold3D zero-support CAD builders for all `32` Desktop (`solo/`, `duo_classic/`, `duo_slim/`, `duo_slim_vert/`, `quad/`, `msa2_switch_head/`, `optional/`) & `13` Tower STLs
  - [`pipeline/thermal/`](../pipeline/thermal/) — Multi-million-solve GPU evolutionary aerodynamic optimizers (`500`-gen Pareto, `1,000`-gen Gaudí/Risers/Cascade, `200×1,024` 3D Scimitar Fins, `250×1,024` Organic S-Lattice & Cove-Airfoils, `2,500×1,024` v2.5 Duo Slim CUDA evolution)
  - [`pipeline/scientific/`](../pipeline/scientific/) — 240/300 DPI matplotlib scientific figure suite (`fig1`–`fig8` + Tower soak/P-Q)
  - [`pipeline/slr/`](../pipeline/slr/) — Blender Cycles OptiX studio pipelines (`render_v25_suite.py`, `render_cat04_cat06_6up_v25.py`, `render_interior_cad.py`, `render_quad_hasselblad_30.py`, `render_v22_vs_v23_comparison.py`, `cluster_render_stream.py`, `render_hyperreal_4k.py`, `render_tower_slr.py`, `render_fit_test_suite.py`, `hardware_ports_and_cables.py`, `cable_occlusion_validator.py`, [`SLR_STUDIO_GUIDE.md`](../pipeline/slr/SLR_STUDIO_GUIDE.md))
  - [`pipeline/brochure/`](../pipeline/brochure/) — 12-page Desktop monograph (with 6-unit matrix, 6-unit wind-tunnel spec, `v2.2 → v2.3` evolution & `v2.5` flagship spread), 10-page 12U Tower monograph, and Instagram carousel generators
  - [`pipeline/video/`](../pipeline/video/) — 1080p/4K technical flyaround & thermal showcase film pipeline
- **Verified CI Report & Field Slices:** [`ci_report.json`](../ci_report.json) (**`45/45` STLs PASS, `17/17` Rust Unit, Wired Flagship, Dual-Orientation Gravity & Structural Diagnostic Integration Tests PASS, `21/21` Flagship NURBS Cables PASS, `8/8` Mechanics/0-Flex/M4/Wires PASS, `8/8` Physics + Wall-Heat + Dead-Fan PASS, `8/8` Acoustics PASS, `54/54` OEM Partner Matrix PASS — SHA-256 `8eaaa8fac80d1965`**) & [`ci_artifacts/fields/`](../ci_artifacts/fields/)
- **Methodology & License:** [`METHODOLOGY.md`](../METHODOLOGY.md) · [`LICENSE`](../LICENSE) (CC BY-NC-SA 4.0 — Non-Commercial: free for personal printing; no commercial sales or reselling modified derivatives)
