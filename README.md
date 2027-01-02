# DGX Tower (`v2.5.2`)

**Zero-support, 100% M4-fastened, Rust CI-verified 3D-printable forced-airflow enclosures for NVIDIA DGX Spark / GB10 clusters.**

Clean Bauhaus exterior outside. GPU-evolved 3D forced-airflow ducts inside (`5.12M` physics solves). Every STL prints flat on `Z = 0` with **zero supports**, using only **two fan SKUs** across the entire ecosystem (`Phanteks T30-120` for Desktop, `ARCTIC P8` for the 12U Rack).

<p align="center">
  <img src="catalog/CAT_01_cover_desk_reveal.jpg" alt="DGX Tower v2.5 Modular Family" width="100%">
</p>

---

## Start Here

| System | What It Holds | Guide & Print Settings | Hardware BOM |
| :--- | :--- | :--- | :--- |
| **Stackable Desktop Series** (`dgx_stack/`) | `1–4×` DGX Spark + optional `MS-A2` & 8-port switch (`Phanteks T30-120`) | [**Desktop Models & Build Guide →**](docs/DESKTOP_STACK.md) | [Desktop BOM](dgx_stack/docs/PARTS_LIST_BOM.md) |
| **12U 10-Inch Rack System** (`dgx_tower/`) | `4×` DGX Spark + `MS-A2` (PCIe NIC) + `TL-SG108` + `NA-FC1` in DeskPi RackMate T2 (`ARCTIC P8`) | [**12U Rack Models & Build Guide →**](docs/TOWER_12U.md) | [12U Rack BOM](dgx_tower/docs/PARTS_LIST_BOM.md) |

### More Documentation

- **Thermals, Noise & OEM Fit (`9` GB10 SKUs):** [Thermals, Acoustics & OEM Matrix](docs/THERMALS_AND_OEM.md) · [Methodology](METHODOLOGY.md)
- **Visual Catalog, Photography & Videos:** [Gallery & Media](docs/GALLERY_AND_MEDIA.md) · [16-Page Catalog](catalog/)
- **Engineering & Print Learnings:** [Engineering Learnings](docs/ENGINEERING_LEARNINGS.md)
- **Rust CI, Hardware DAG & Contributing:** [Architecture & CI](docs/ARCHITECTURE_AND_CI.md) · [Changelog](docs/CHANGELOG.md)

---

## Which Enclosure Should I Build?

| Model | Capacity | Orientation | Best For | Files |
| :--- | :--- | :--- | :--- | :--- |
| **Solo** | `1×` GB10 | Horizontal desk | Quietest single-node desk unit (`80 mm` P8 fan) | [`dgx_stack/stls/solo/`](dgx_stack/stls/solo/) |
| **Duo Slim** *(Recommended)* | `2×` GB10 | Horizontal stackable | Compact `6.24 L` 1-spool block; stacks `2×` on top of `MS-A2 Base` | [`dgx_stack/stls/duo_slim/`](dgx_stack/stls/duo_slim/) |
| **Duo Slim Vert** | `2×` GB10 | Vertical (fan-up) | Narrowest footprint + passive chimney cooling (`+X` gravity locks) | [`dgx_stack/stls/duo_slim_vert/`](dgx_stack/stls/duo_slim_vert/) |
| **Duo Classic** | `2×` GB10 | Horizontal flush tower | Uniform `241 × 216 mm` flush stack under `MS-A2 Head` | [`dgx_stack/stls/duo_classic/`](dgx_stack/stls/duo_classic/) |
| **MS-A2 + Switch Head** | `1×` MS-A2 + Switch | Horizontal stackable | Base or top module linking `4×` Sparks into one cord | [`dgx_stack/stls/msa2_switch_head/`](dgx_stack/stls/msa2_switch_head/) |
| **Quad** *(Optional)* | `4×` GB10 | Single monolith | One-piece 4-node block (`>1 kg` print; `2× Duo` prints easier & runs cooler) | [`dgx_stack/stls/quad/`](dgx_stack/stls/quad/) |
| **12U 10" Rack** | `4×` GB10 + `MS-A2` + Switch | 10-inch DeskPi T2 rack | Rack-mounted `750 W` lab tower (`10× ARCTIC P8`, `100% M4`) | [`dgx_tower/stls/`](dgx_tower/stls/) |

---

## OEM Partner Compatibility

Fit-verified (`0` colliding triangles) and thermally simulated across all **9 published GB10 OEM SKUs** ([`partner_models.json`](partner_models.json)):

*NVIDIA DGX Spark FE · ASUS Ascent GX10 · Dell Pro Max with GB10 · HP ZGX Nano G1n (bare & feet) · Lenovo ThinkStation PGX · Acer Veriton GN100 · MSI EdgeXpert MS-C931 · GIGABYTE AI TOP ATOM*

---

## Verify Locally (Rust CI)

```bash
cargo test --release --locked
cargo run --release --locked -- verify-all --repo . --layer-height 0.20 --out ci_report.json
```

---

> **Simulation Notice:** Thermal, airflow, and acoustic figures are deterministic 3D Conjugate Heat Transfer (CHT) and `RPM⁵` simulations at `24°C` ambient — not yet thermocouple- or anechoic-chamber-validated. See [`METHODOLOGY.md`](METHODOLOGY.md).

> **License:** [`CC BY-NC-SA 4.0`](LICENSE) (**Non-Commercial**) — free to print and remix for personal use; commercial sales of printed parts, files, or modified derivatives are prohibited.
