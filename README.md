# DGX Tower (`v2.5.4`)

**Zero-support, 100% M4-fastened, Rust CI-verified 3D-printable forced-airflow enclosures for NVIDIA DGX Spark / GB10 clusters.**

Every STL prints flat on `Z = 0` with **zero supports**, fits a `250 × 250 × 250 mm` bed, and keeps stacked GB10 clusters cool and quiet (`~60–67°C` simulated vs. `85°C` throttling bare) using only **two fan SKUs** across the entire ecosystem (`Phanteks T30-120` for Desktop, `ARCTIC P8` for the 12U Rack).

---

## Start Here: What Problem Are You Solving?

Pick your setup below — in **2 to 3 clicks**, you will land directly on the exact **STL downloads, print settings, hardware list, and build instructions** for your build.

### 1. "I want to desk mount my DGX Sparks"
- **Best for:** Quiet home/office desks (`18–27 dBA`), modular `1` to `4+` Sparks (+ optional `MS-A2` & switch), `1`-spool prints, no rack frame to buy.
- **👉 [Open the Desk Mount Chooser →](docs/DESKTOP_STACK.md)** *(compare standing vertically vs. stacking vertically, with plain-English trade-offs)*
- **Or jump straight to a desk build:**
  - *I only have `1` Spark (smallest & quietest)* → [**Solo Build & STLs**](docs/builds/SOLO.md)
  - *I want to stand `2–4` Sparks vertically side-by-side (narrowest footprint)* → [**Duo Slim Vert Build & STLs**](docs/builds/DUO_SLIM_VERT.md)
  - *I want to stack `2–4` Sparks vertically into a tower (weighted base, recommended)* → [**Duo Slim Stack Build & STLs**](docs/builds/DUO_SLIM_STACK.md)
  - *I want a seamless flush vertical tower (all tiers identical size)* → [**Duo Classic Stack Build & STLs**](docs/builds/DUO_CLASSIC_STACK.md)
  - *I want one single solid `4`-Spark block (no stacking)* → [**Quad Build & STLs**](docs/builds/QUAD.md)

### 2. "I want to rack mount my DGX Sparks (10-inch rack)"
- **Best for:** A dedicated lab/homelab `12U` `10-inch` rack (**DeskPi RackMate T2**) holding `4×` Sparks + `MS-A2` (with a low-profile PCIe x16 NIC) + `TL-SG108` switch + `Noctua NA-FC1` fan dial.
- **Trade-off vs. Desk Mount:** Runs `~3–4°C` cooler under `750 W` load and lets you slide out individual bays from the rear, at the cost of buying the rack frame + `10× ARCTIC P8` fans (`~2.53 kg` filament).
- **👉 [Open the 12U 10-Inch Rack Build Guide, STLs & Print Settings →](docs/TOWER_12U.md)**

<p align="center">
  <img src="catalog/CAT_01_cover_desk_reveal.jpg" alt="DGX Tower v2.5 Modular Family" width="100%">
</p>

---

## Desk Mount vs. 10-Inch Rack at a Glance

| Trade-Off | Desk Mount ([`docs/DESKTOP_STACK.md`](docs/DESKTOP_STACK.md)) | 12U 10-Inch Rack ([`docs/TOWER_12U.md`](docs/TOWER_12U.md)) |
| :--- | :--- | :--- |
| **Capacity** | `1–4×` Sparks (+ optional `MS-A2` & switch) | `4×` Sparks + `MS-A2` (w/ PCIe x16 NIC) + `TL-SG108` + `NA-FC1` |
| **Extra frame needed?** | None — sits directly on your desk | DeskPi RackMate T2 (`10"`, `12U`, `~$140`) |
| **Fans used** | `1–3× Phanteks T30-120` (`1× ARCTIC P8` for Solo) | `10× ARCTIC P8 PWM PST` (`2×` 5-packs) |
| **Filament (`ASA` / `PETG`)** | `~615–920 g` per module (`1` spool each) | `~2.53 kg` total (`3` spools) |
| **Simulated die (`735–750 W`, bare / +filter)** | `63.4–64.8°C` / `66.3–67.0°C` | **`60.3°C`** / **`64.0°C`** |
| **Simulated noise (`1.0 m`)** | `18.4–27.6 dBA` | `26.5–28.1 dBA` |
| **Hardware BOM** | [Desktop BOM](dgx_stack/docs/PARTS_LIST_BOM.md) | [12U Rack BOM](dgx_tower/docs/PARTS_LIST_BOM.md) |

---

## OEM Partner Compatibility (`9` GB10 SKUs)

Fit-verified (`0` colliding triangles) and thermally simulated across all **9 published GB10 OEM SKUs** ([`partner_models.json`](partner_models.json)):

*NVIDIA DGX Spark FE · ASUS Ascent GX10 · Dell Pro Max with GB10 · HP ZGX Nano G1n (bare & feet) · Lenovo ThinkStation PGX · Acer Veriton GN100 · MSI EdgeXpert MS-C931 · GIGABYTE AI TOP ATOM*

---

## Deep-Dive Documentation

- **Thermals, Noise & OEM Fit Matrix:** [Thermals & OEM](docs/THERMALS_AND_OEM.md) · [Simulation Methodology](METHODOLOGY.md)
- **Engineering & Print Learnings:** [Engineering Learnings](docs/ENGINEERING_LEARNINGS.md)
- **Visual Catalog, Photography & Videos:** [Gallery & Media](docs/GALLERY_AND_MEDIA.md) · [16-Page Catalog](catalog/)
- **Rust CI, Hardware DAG & Releases:** [Architecture & CI](docs/ARCHITECTURE_AND_CI.md) · [Changelog](docs/CHANGELOG.md)

## Verify Locally (Rust CI)

```bash
cargo test --release --locked
cargo run --release --locked -- verify-all --repo . --layer-height 0.20 --out ci_report.json
```

---

> **Simulation Notice:** Thermal, airflow, and acoustic figures are deterministic 3D Conjugate Heat Transfer (CHT) and `RPM⁵` simulations at `24°C` ambient — not yet thermocouple- or anechoic-chamber-validated. See [`METHODOLOGY.md`](METHODOLOGY.md).

> **License:** [`CC BY-NC-SA 4.0`](LICENSE) (**Non-Commercial**) — free to print and remix for personal use; commercial sales of printed parts, files, or modified derivatives are prohibited.
