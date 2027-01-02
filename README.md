# DGX Tower (`v2.5`)

**Zero-support, 100% M4-fastened, Rust CI-verified 3D-printable enclosures for NVIDIA DGX Spark / GB10 clusters.**

Clean Bauhaus exterior outside. GPU-evolved 3D forced-airflow ducts inside (`5.12M` physics solves). Print every part flat with **zero supports** using just **two fan SKUs** (`Phanteks T30-120` for Desktop, `ARCTIC P8` for the 12U Rack).

<p align="center">
  <img src="catalog/CAT_01_cover_desk_reveal.jpg" alt="DGX Tower v2.5 Modular Family" width="100%">
</p>

---

## Quick Navigation

| What do you want to do? | Start Here |
| :--- | :--- |
| **Print the Stackable Desktop Enclosures** (`Solo`, `Duo Slim`, `Duo Classic`, `Quad`, `MS-A2 Head`) | [Desktop Stack Guide & 32 STLs](docs/DESKTOP_STACK.md) · [Desktop BOM](dgx_stack/docs/PARTS_LIST_BOM.md) |
| **Print the 12U 10-Inch Rack System** (`DeskPi RackMate T2`, `4× GB10 + MS-A2 + Switch`) | [12U Rack Guide & 13 STLs](docs/TOWER_12U.md) · [12U Rack BOM](dgx_tower/docs/PARTS_LIST_BOM.md) |
| **Check Thermal, Noise & OEM Partner Compatibility** (`9` GB10 OEM SKUs / `54` cases) | [Thermals, Acoustics & OEM Matrix](docs/THERMALS_AND_OEM.md) · [Methodology](METHODOLOGY.md) |
| **Browse Photography, 16-Page Catalog, Fit-Tests & Videos** | [Gallery & Media](docs/GALLERY_AND_MEDIA.md) · [16-Page Catalog](catalog/) |
| **Run the Rust CI Verification & Hardware DAG** | [Architecture, CI & Reproduce](docs/ARCHITECTURE_AND_CI.md) |
| **Read Release Notes (`v2.5`, `v2.4`, `v2.3`)** | [Changelog](docs/CHANGELOG.md) |

---

## Two Open-Hardware Systems

| System | Best For | Modules | Fan SKU | STLs (0 Supports) | Simulated Thermals (`24°C` amb.) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **[Stackable Desktop](docs/DESKTOP_STACK.md)** (`dgx_stack/`) | Quiet desk clusters & interlocking 3-tier towers | `Solo`, `Duo Slim` (Horiz & Vert), `Duo Classic`, `Quad`, `MS-A2 + Switch` | `Phanteks T30-120` | `32 / 32` | `62.4°C` · `24.2 dBA` (`Duo Slim`) |
| **[12U 10" Rack](docs/TOWER_12U.md)** (`dgx_tower/`) | DeskPi RackMate T2 (`40.4 L` · `750 W`) | `4× GB10 + MS-A2 (PCIe NIC) + TL-SG108 + NA-FC1` | `ARCTIC P8` | `13 / 13` | `66.1°C` · `36.8 dBA` (`750 W`) |

### Highlighted Desktop Flagship (`v2.5`)

- **Option A — Wired Flagship (`735 W`):** `MS-A2 + Switch` on the bottom + `2× Duo Slim` on top (`398.4 mm` tall). Interlocks via `45°` pyramidal pins; `21/21` 3D-routed cables exit cleanly into one sleeved cord.
- **Option B — Flush Vertical Monolith (`735 W`):** `2× Duo Classic` on the bottom + `MS-A2 + Switch` on top (`401.2 mm` tall, uniform `241.2 × 216.0 mm` footprint).

---

## Quick Start (Print & Build)

1. **Choose your chassis** from the [Desktop Stack](docs/DESKTOP_STACK.md) or [12U Rack](docs/TOWER_12U.md) STL tables.
2. **Slice with zero supports:** Every STL ships pre-oriented flat on `Z = 0` (`0.20 mm` layers, `3` walls, `18–20%` gyroid infill, ASA or PETG — see the [Desktop BOM](dgx_stack/docs/PARTS_LIST_BOM.md) or [12U Rack BOM](dgx_tower/docs/PARTS_LIST_BOM.md)).
3. **Assemble with M4 hardware:** Zero M3 screws and zero heat-set inserts — pure captive M4 nuts, socket-head M4 bolts, drop-in `40 PPI` filter foam, and tool-free French-cleat rear gates & `NA-FC1` controller mount.

---

## OEM Partner Compatibility

Fit-verified (`0` colliding triangles) and 3D thermally simulated across all **9 published GB10 OEM SKUs** ([`partner_models.json`](partner_models.json)):

*NVIDIA DGX Spark FE · ASUS Ascent GX10 · Dell Pro Max with GB10 · HP ZGX Nano G1n (bare & feet) · Lenovo ThinkStation PGX · Acer Veriton GN100 · MSI EdgeXpert MS-C931 · GIGABYTE AI TOP ATOM*

See the full 54-case compatibility matrix in [Thermals, Acoustics & OEM Matrix](docs/THERMALS_AND_OEM.md).

---

## Reproduce & Verify Locally

The entire repo is guarded by a deterministic Rust verification engine (`engine/`) and 18-node content-addressed Hardware DAG:

```bash
# Run all 17 Rust unit, gravity/stacking, wired-flagship & structural integration tests
cargo test --release --locked

# Run the full 45-STL, mechanics, 3D CHT thermal, acoustics & 54-OEM CI gate
cargo run --release --locked -- verify-all --repo . --layer-height 0.20 --out ci_report.json
```

See [Architecture, CI & Reproduce](docs/ARCHITECTURE_AND_CI.md) for individual gates, DAG planning, and multi-node cluster builds.

---

> **Simulation Notice:** All thermal, airflow, and acoustic figures are deterministic 3D finite-volume Conjugate Heat Transfer (CHT) and `RPM⁵` psychoacoustic simulations at `24°C` ambient — not yet physically thermocouple- or anechoic-chamber-validated. See [`METHODOLOGY.md`](METHODOLOGY.md) for solver equations, calibration anchors, and limitations. Community measurements via Issues/PRs are welcome.

> **License:** [`CC BY-NC-SA 4.0`](LICENSE) (**Non-Commercial**) — free to print and remix for personal use; commercial sales of printed parts, files, or modified derivatives are prohibited.
