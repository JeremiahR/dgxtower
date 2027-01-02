# Rust Hardware DAG, CI Gates & Repository Architecture

> [← Home](../README.md) · [Desktop Stack](DESKTOP_STACK.md) · [12U Rack](TOWER_12U.md) · [Thermals & OEM](THERMALS_AND_OEM.md) · [Learnings](ENGINEERING_LEARNINGS.md) · [Gallery](GALLERY_AND_MEDIA.md) · [Architecture & CI](ARCHITECTURE_AND_CI.md) · [Changelog](CHANGELOG.md)

**TL;DR:** Every STL, slicer audit, mechanical check, 3D CHT thermal solve, acoustic model, OEM fit check, figure, render, and catalog is tracked inside an 18-node SHA-256 content-addressed Rust DAG ([`hardware_dag.json`](../hardware_dag.json)).

---

## Reproduce Locally (or on a Cluster)

```bash
# 1. Run all Rust unit, gravity/stacking, wired-flagship & structural integration tests
cargo test --release --locked

# 2. Run the full 45-STL, mechanics, 3D CHT thermal, acoustics & 54-OEM CI gate
cargo run --release --locked -- verify-all --repo . --layer-height 0.20 --out ci_report.json

# 3. Run individual verification gates
cargo run --release --locked -- verify-mechanics --repo .
cargo run --release --locked -- verify-acoustics --repo .
cargo run --release --locked -- verify-partners --repo .

# 4. Inspect the SHA-256 DAG plan or fan out across a cluster
cargo run --release --locked -- dag plan --repo . --hosts spark-1,spark-2,spark-3,spark-4
cargo run --release --locked -- dag build --repo . --target ci:partners --cluster --hosts spark-1,spark-2,spark-3,spark-4
```

---

## Hardware Engineering DAG

```mermaid
flowchart LR
  spec["spec · hardware_spec.json"]
  cad_desktop["cad:desktop · 32 STLs"]
  cad_tower["cad:tower · 13 STLs"]
  ci_geometry["ci:geometry · 0.20mm Slicer"]
  ci_mechanics["ci:mechanics · M4 & Gravity"]
  ci_cables["ci:cables · 21/21 NURBS"]
  ci_thermals["ci:thermals · 3D CHT"]
  ci_acoustics["ci:acoustics · RPM^5 SPL"]
  ci_partners["ci:partners · 54 OEM Matrix"]
  media["figures · renders · catalog · video"]

  spec --> cad_desktop & cad_tower
  cad_desktop & cad_tower --> ci_geometry --> ci_mechanics
  ci_mechanics --> ci_cables & ci_thermals
  ci_thermals --> ci_acoustics --> ci_partners
  ci_cables --> ci_partners
  ci_partners --> media
```

---

## Repository Map

| Path | Responsibility |
| :--- | :--- |
| [`hardware_spec.json`](../hardware_spec.json) | Single source of truth for dimensions, 2-fan policy, 100% M4 policy, and acoustic limits |
| [`partner_models.json`](../partner_models.json) | Published dimensions for all 9 NVIDIA GB10 OEM partner SKUs |
| [`hardware_dag.json`](../hardware_dag.json) | 18-node content-addressed build DAG & cluster shard definitions |
| [`engine/`](../engine/) | Rust CI engine (`stl.rs`, `slicer_ci.rs`, `mechanics_ci.rs`, `fluid_thermal.rs`, `acoustics.rs`, `partners.rs`, `dag.rs`) |
| [`engine/tests/`](../engine/tests/) | Integration tests covering stacking pins, gravity locks, VDI 2230 bolt strength & dead-fan safety |
| [`pipeline/cad/`](../pipeline/cad/) | Manifold3D zero-support STL builders for all `32` Desktop + `13` Tower parts |
| [`pipeline/thermal/`](../pipeline/thermal/) | GPU evolutionary aerodynamic optimizers (`5.12M` CUDA physics solves) |
| [`pipeline/slr/`](../pipeline/slr/) | Blender Cycles studio & fit-test renderers ([`SLR_STUDIO_GUIDE.md`](../pipeline/slr/SLR_STUDIO_GUIDE.md)) |
| [`pipeline/scientific/`](../pipeline/scientific/) | Matplotlib scientific plot generators (`fig1`–`fig8`) |
| [`pipeline/brochure/`](../pipeline/brochure/) & [`pipeline/video/`](../pipeline/video/) | Catalog spreads, Instagram slides, and 1080p technical showcase films |
| [`ci_report.json`](../ci_report.json) & [`ci_artifacts/fields/`](../ci_artifacts/fields/) | Committed verified CI report & 3D thermal field slices |
