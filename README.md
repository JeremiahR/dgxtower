# DGX Tower — Unified Open-Hardware Enclosures & Rust DAG Framework (`v2.2`)

**Zero-support, 100% M4-fastened, Rust CI-verified 3D-printable forced-airflow enclosures for NVIDIA DGX Spark / GB10 clusters** — built inside a single deterministic, content-addressed **Hardware Engineering DAG** (`spec → CAD STLs → 0.20 mm slicer → 9-assembly mechanics/M4/occlusion/wires → 3D CHT thermals → psychoacoustics → 45-case OEM matrix → scientific figures → fit-test & SLR studio renders → editorial brochures → video`) with seamless parallel handoff to a 4-node DGX Spark cluster.

Fit-verified (`0` colliding triangles) and 3D thermally simulated across all **9 published OEM partner SKUs** recorded in [`partner_models.json`](partner_models.json) (*NVIDIA DGX Spark FE, ASUS Ascent GX10, Dell Pro Max with GB10, HP ZGX Nano G1n bare & with feet, Lenovo ThinkStation PGX, Acer Veriton GN100, MSI EdgeXpert MS-C931, GIGABYTE AI TOP ATOM*).

Two open-hardware architectures ship in this repository:
1. **[Stackable Desktop Series (`desktop_stack/`)](#1-stackable-desktop-series-desktop_stack)** — **5 interlocking architectural monoliths** (`Solo 80mm`, `Solo 92mm`, `Duo`, `Quad`, and `MS-A2 + Switch/NIC` Top Head-Unit) sharing one `232 × 236 mm` (`246.8 × 236.0 mm` w/ fascia) desk footprint, `7.20 mm` wrap-around grooves, tool-free top-loading `40 PPI` dust filtration, **100% captive steel ISO 4032 M4 hex nuts**, **zero-flex rigid `45°` drop-in L-hook 3-lane rear cable gates**, sleek **`6.2 × 6.4 mm`** standard 4-pin PWM wire grooves, and a rigid vertical-slide external `Noctua NA-FC1` clip.
2. **[12U 10-Inch Rack System (`tower/`)](#2-12u-10-inch-rack-system-tower)** — for a DeskPi RackMate T2 (`DP-0048`) housing `4× GB10 + 1× Minisforum MS-A2 (with low-profile PCIe x16 NIC) + 1× TP-Link TL-SG108 + 1× Noctua NA-FC1` (`750.1 W`), upgraded to **100% M4 everywhere** (zero M3 screws, zero brass heat-set inserts), shared `Z = 78.5 mm` 4-post rear rail brackets, and dual `40 PPI` filter options.

> **Simulation Notice:** All thermal, airflow, and acoustic numbers below are **deterministic 3D finite-volume Conjugate Heat Transfer (CHT) and `RPM⁵` psychoacoustic simulations at `24°C` ambient** — they have not yet been physically thermocouple- or anechoic-chamber-validated. See [`METHODOLOGY.md`](METHODOLOGY.md) for solver equations, calibration anchors, and limitations (community measurements via Issues/PRs are welcome). Licensed under [`MIT`](LICENSE).

---

## What's New in `v2.2`

- **Sleek `6.2 × 6.4 mm` (`39.7 mm²`) Standard 4-Pin PWM Wire Groove (No Oversized Holes):** Sized specifically to published 26 AWG 4-pin PWM fan cable standards (`5.2–5.6 × 1.3–1.4 mm` flat ribbon / `Ø 3.0–3.5 mm` braided sleeve, recorded in [`hardware_spec.json`](hardware_spec.json)) with `45°` upper/lower retaining guard lips (`4.2 mm` side dip-in slot) right outboard of the Rear Gate spine. Rust CI (`dgx-ci verify-mechanics`) enforces **both** unobstructed wire sweep **and** an upper aperture bound (`<= 49 mm²`) so oversized plenum holes fail CI automatically.
- **Zero-Flex Rigid `45°` French-Cleat Drop-In L-Hook Gates (Zero Bendable Plastic Anywhere):** ASA and PETG-CF are high-modulus structural plastics — every cantilever push-in snap clip has been replaced with rigid `45°` drop-in L-hooks (insert horizontally lifted `+5.0 mm`, drop straight down `-5.0 mm` onto solid catch ledges) and a rigid `45°` undercut vertical-slide keyway for [`DGX_Stack_Optional_NAFC1_Rear_Clip.stl`](desktop_stack/stls/optional/DGX_Stack_Optional_NAFC1_Rear_Clip.stl). Rust CI sweeps every Rear Gate STL along the full rigid L-path asserting **`0` collisions (`0.00 mm` plastic flex)** plus positive rigid pull-out lock (`38.5–154.2 mm³`).
- **12U Tower 100% M4 Everywhere + Full MS-A2 PCIe NIC Slide-Out + 10-Page Editorial Monograph:** Every Tower bay (`GB10` and `MS-A2`) now uses zero-support `45°` gabled captive steel ISO 4032 M4 hex-nut slots (zero M3 screws, zero heat-set inserts), a `52.0 mm` MS-A2 bay clearing the factory feet + installed low-profile PCIe x16 NIC across a full slide-in/out sweep, shared `Z = 78.5 mm` 4-post rear rail brackets across all 5 bays, an 8-plate penthouse SLR photo suite (`T01`–`T08`), and a 10-page monograph brochure (`TOWER_01`–`TOWER_10`).
- **Unified Rust Hardware DAG + Psychoacoustics CI + 12-Plate Per-Product Fit-Test Suite:** Every CAD builder, CUDA thermal optimizer, scientific figure script, occlusion-checked SLR renderer (`cable_occlusion_validator.py`), brochure builder, and video script now lives inside [`pipeline/`](pipeline/), orchestrated by [`engine/`](engine/) (`dgx-ci dag plan` / `dgx-ci dag build --cluster`) with deterministic `RPM⁵` + 8-band octave psychoacoustics (`7/7` PASS) and 12 clean CAD-grid fit-test plates (`FIT_01`–`FIT_12`).

---

## 1. Stackable Desktop Series (`desktop_stack/`)

**Architectural compute for the desk.** Five interlocking building blocks (`Solo 80mm`, `Solo 92mm`, `Duo`, `Quad`, and `MS-A2 + Switch/NIC` Head-Unit) scale from a single `140 W` node to a `750 W` 4-Spark + MS-A2 + 8-Port Switch workstation in one `246.8 × 236.0 mm` desk footprint — **one sleeved cord off the back of the desk**, **zero supports**, **zero heat-set inserts**, **zero bendable clips**, and **honest `0.20 mm` perpendicular FDM layer craft**.

### 10-Page Curated Monograph Catalog (`desktop_stack/media/catalog/`)

<p align="center">
  <img src="desktop_stack/media/catalog/CAT_01_cover_desk_reveal.jpg" alt="DGX Stack — 10-Page Monograph Cover & Wide Desk Reveal" width="100%">
</p>

| Architecture & Dimensions | Material & Filament Colorways |
| :---: | :---: |
| <a href="desktop_stack/media/catalog/CAT_02_hero_architecture_dims.jpg"><img src="desktop_stack/media/catalog/CAT_02_hero_architecture_dims.jpg" alt="Page 02 — Hero Architecture & Dimensions" width="100%"></a> | <a href="desktop_stack/media/catalog/CAT_03_colorways_swatch_spread.jpg"><img src="desktop_stack/media/catalog/CAT_03_colorways_swatch_spread.jpg" alt="Page 03 — Four Print-Ready Colorways" width="100%"></a> |
| **Modular Family (Solo 80 · Solo 92 · Duo · Quad · Head)** | **Stackability & `45°` Pyramidal Interlock** |
| <a href="desktop_stack/media/catalog/CAT_04_modular_family_matrix.jpg"><img src="desktop_stack/media/catalog/CAT_04_modular_family_matrix.jpg" alt="Page 04 — Five Modular Building Blocks & Spec Matrix" width="100%"></a> | <a href="desktop_stack/media/catalog/CAT_05_stacking_and_interlock.jpg"><img src="desktop_stack/media/catalog/CAT_05_stacking_and_interlock.jpg" alt="Page 05 — 5 Stacking Configurations & 45-Degree Interlock" width="100%"></a> |
| **Internal Airflow I & 100-Gen Thermal Chart** | **Internal Airflow II & III + Open `3×120` Fan Plenum** |
| <a href="desktop_stack/media/catalog/CAT_06_airflow_and_thermals.jpg"><img src="desktop_stack/media/catalog/CAT_06_airflow_and_thermals.jpg" alt="Page 06 — Internal Airflow Cutaway & 3D CHT Thermal Chart" width="100%"></a> | <a href="desktop_stack/media/catalog/CAT_07_airflow_deep_dive_bento.jpg"><img src="desktop_stack/media/catalog/CAT_07_airflow_deep_dive_bento.jpg" alt="Page 07 — Rear Exhaust Plumes, Horizontal Section A-A & Open Plenum" width="100%"></a> |
| **Tool-Free Filter Cleaning, M4 Fastening & Teardown** | **Rear I/O, Rigid Drop-In L-Hook Gate & `6.2×6.4 mm` PWM Notch** |
| <a href="desktop_stack/media/catalog/CAT_08_maintenance_fastening_teardown.jpg"><img src="desktop_stack/media/catalog/CAT_08_maintenance_fastening_teardown.jpg" alt="Page 08 — Filter Cleaning, Captive M4 Fastening & Teardown" width="100%"></a> | <a href="desktop_stack/media/catalog/CAT_09_rear_cable_and_io.jpg"><img src="desktop_stack/media/catalog/CAT_09_rear_cable_and_io.jpg" alt="Page 09 — Rear Cable Management, Zero-Flex Drop-In Gate & Slide-On NA-FC1" width="100%"></a> |

<p align="center">
  <a href="desktop_stack/media/catalog/CAT_10_craft_and_colophon.jpg"><img src="desktop_stack/media/catalog/CAT_10_craft_and_colophon.jpg" alt="Page 10 — 0.20 mm FDM Layer Craft & Rust CI Verification Colophon" width="100%"></a>
</p>

### Per-Product Technical Fit-Test & Exploded Assembly Suite (`slr:fit_tests` DAG Node)

Generated directly from exported STLs by [`pipeline/slr/render_fit_test_suite.py`](pipeline/slr/render_fit_test_suite.py) with **`0` wall-clipping wires** (`35/35` occlusion-checked via [`pipeline/slr/cable_occlusion_validator.py`](pipeline/slr/cable_occlusion_validator.py)) showing every module assembled with hardware & cables alongside its exploded zero-flex drop-in fit:

| Assembled + Hardware + Routed Wires | Exploded Fit (Rigid Drop-In L-Hooks + Captive M4 + Filter) |
| :---: | :---: |
| <a href="desktop_stack/media/fit_tests/FIT_01_solo80_assembled_wires.jpg"><img src="desktop_stack/media/fit_tests/FIT_01_solo80_assembled_wires.jpg" alt="Solo 80mm Assembled + Wires" width="100%"></a><br>**Solo 80mm (`1× GB10`, `80mm` P8)** | <a href="desktop_stack/media/fit_tests/FIT_02_solo80_exploded_dropin.jpg"><img src="desktop_stack/media/fit_tests/FIT_02_solo80_exploded_dropin.jpg" alt="Solo 80mm Exploded Rigid Drop-In" width="100%"></a><br>**Solo 80mm Exploded Drop-In Fit** |
| <a href="desktop_stack/media/fit_tests/FIT_03_solo92_assembled_wires.jpg"><img src="desktop_stack/media/fit_tests/FIT_03_solo92_assembled_wires.jpg" alt="Solo 92mm Assembled + Wires" width="100%"></a><br>**Solo 92mm (`1× GB10`, `92mm` NF-A9)** | <a href="desktop_stack/media/fit_tests/FIT_04_solo92_exploded_dropin.jpg"><img src="desktop_stack/media/fit_tests/FIT_04_solo92_exploded_dropin.jpg" alt="Solo 92mm Exploded Rigid Drop-In" width="100%"></a><br>**Solo 92mm Exploded Drop-In Fit** |
| <a href="desktop_stack/media/fit_tests/FIT_05_duo_assembled_wires.jpg"><img src="desktop_stack/media/fit_tests/FIT_05_duo_assembled_wires.jpg" alt="Duo Assembled + Wires" width="100%"></a><br>**Duo (`2× GB10`, `140mm` A14 G2)** | <a href="desktop_stack/media/fit_tests/FIT_06_duo_exploded_dropin.jpg"><img src="desktop_stack/media/fit_tests/FIT_06_duo_exploded_dropin.jpg" alt="Duo Exploded Rigid Drop-In" width="100%"></a><br>**Duo Exploded Drop-In Fit** |
| <a href="desktop_stack/media/fit_tests/FIT_07_quad_assembled_wires.jpg"><img src="desktop_stack/media/fit_tests/FIT_07_quad_assembled_wires.jpg" alt="Quad Assembled + Wires + Slide-On NA-FC1" width="100%"></a><br>**Quad (`4× GB10`, `2× T30`, Slide-On `NA-FC1`)** | <a href="desktop_stack/media/fit_tests/FIT_08_quad_exploded_dropin.jpg"><img src="desktop_stack/media/fit_tests/FIT_08_quad_exploded_dropin.jpg" alt="Quad Exploded Rigid Drop-In" width="100%"></a><br>**Quad Exploded Drop-In Fit** |
| <a href="desktop_stack/media/fit_tests/FIT_09_head_msa2_switch_assembled_wires.jpg"><img src="desktop_stack/media/fit_tests/FIT_09_head_msa2_switch_assembled_wires.jpg" alt="MS-A2 + Switch Head Assembled + Wires" width="100%"></a><br>**MS-A2 + PCIe NIC + Switch Head-Unit** | <a href="desktop_stack/media/fit_tests/FIT_10_head_msa2_switch_exploded_dropin.jpg"><img src="desktop_stack/media/fit_tests/FIT_10_head_msa2_switch_exploded_dropin.jpg" alt="MS-A2 + Switch Head Exploded Drop-In" width="100%"></a><br>**Head-Unit Exploded Drop-In + Switch Tray** |
| <a href="desktop_stack/media/fit_tests/FIT_11_stack_configs_fit_comparison.jpg"><img src="desktop_stack/media/fit_tests/FIT_11_stack_configs_fit_comparison.jpg" alt="Desktop Multi-Stack Fit Comparison" width="100%"></a><br>**Desktop Multi-Stack Interlock (`Solo 92 / Duo / Quad + Head`)** | <a href="tower/media/fit_tests/FIT_12_tower_gb10_msa2_exploded_fit.jpg"><img src="tower/media/fit_tests/FIT_12_tower_gb10_msa2_exploded_fit.jpg" alt="12U Tower GB10 + MS-A2 Exploded Fit" width="100%"></a><br>**12U Tower `GB10` & `MS-A2 + PCIe NIC` Exploded Fit** |

### Technical Flyaround & 3D Thermal Videos (`1080p @ 24fps`)

https://github.com/JeremiahR/dgxtower/raw/main/desktop_stack/media/videos/dgx_stack_launch_1080p.mp4

- [Desktop Stack technical flyaround & 3D thermal flow (`desktop_stack/media/videos/dgx_stack_launch_1080p.mp4`)](https://github.com/JeremiahR/dgxtower/raw/main/desktop_stack/media/videos/dgx_stack_launch_1080p.mp4)
- [3-column 280 W simulated thermal soak (`desktop_stack/media/videos/dgx_duo_280w_thermal_soak_1080p.mp4`)](https://github.com/JeremiahR/dgxtower/raw/main/desktop_stack/media/videos/dgx_duo_280w_thermal_soak_1080p.mp4)
- [Full Desktop Parts List & BOM (`desktop_stack/docs/PARTS_LIST_BOM.md`)](desktop_stack/docs/PARTS_LIST_BOM.md)

<p align="center">
  <img src="desktop_stack/media/figures/fig2_ortho_section_dimensions.png" alt="True Orthographic Cross-Sections Sliced from v2.2 Production STLs" width="100%">
</p>

### 100-Gen 3D CHT Simulation Results (`24°C` Ambient)

Evaluated across `38,400` coupled 3D CHT GPU solves on `spark-1..4` (full audit data in [`desktop_stack/docs/`](desktop_stack/docs/)):

| Configuration | Load | Side Fan (`75%` PWM) | Peak Die (Bare) | `+40 PPI` Foam | Bay Spread / Notes | Rust CI Noise (`1.0 m`) |
| :--- | :---: | :--- | :---: | :---: | :--- | :---: |
| Bare `2×` stack (no fans) | `280 W` | None | `85.0°C` | — | Throttles to `74.2%` | Passive |
| Conventional side-pull duct | `280 W` | `120×25 mm` | `89.7°C` *(est)* / `81.7°C` | — | `47.7%` short-circuit leak | `23.2 dBA` |
| **Solo 80mm** (`solo/`) | `140 W` | `1× 80×25` ARCTIC P8 (`85%`) | **`69.4°C`** | `73.8°C` | `84.0 mm` H · compact single-Spark | `20.0 dBA` (`21.9` +F) |
| **Solo 92mm** (`solo_92mm/`) | `140 W` | `1× 92×25` Noctua NF-A9 | **`65.0°C`** | `68.9°C` | `96.0 mm` H · **`-4.3°C`** quieter upgrade | **`18.0 dBA`** (`20.9` +F) |
| **Duo** (`duo/`) | `280 W` | `1× 140×25` Noctua A14 G2 | **`61.3°C`** | `64.1°C` | **`0.00°C`** bay spread · 6× turning vanes | `23.0 dBA` (`24.3` +F) |
| **Quad** (`quad/`) | `560 W` | `2× 120×30` Phanteks T30 | **`66.8°C`** | `69.7°C` | **`0.44°C`** bay spread · `249.8 mm` bed fit | `27.9 dBA` (`29.2` +F) |
| **MS-A2 + Switch Head** | `175 W` | `1× 120×30` Phanteks T30 | **`60.3°C`** *(MS-A2)* | `63.6°C` | Switch `38.9°C` · `22 mm` weir (`78%` Bay 1) | `22.2 dBA` (`24.0` +F) |

### Zero-Support Printing (`22 / 22` Desktop STLs Pre-Oriented & Rust CI-Audited)

Every STL in [`desktop_stack/stls/`](desktop_stack/stls/) is **pre-oriented flat on the build plate (`Z = 0`, `+Z` up)** — drag directly into Bambu Studio, OrcaSlicer, or PrusaSlicer and slice without rotating. All `22` files are watertight, fit straight on a `250 × 250 × 250 mm` bed (`max 249.8 mm`), and pass the Rust `dgx-ci` `0.20 mm` layer-by-layer gate with **`0` floating mid-air islands, `0` thin-air cantilevers, and `<= 0.09 cm²` surface area over `48°`**.

**Slicer settings:** **ASA** (`Tg ≈ 100°C`, recommended) or **PETG-CF** (`Tg ≈ 80°C`), `0.20 mm` layers, `3` walls, `18%` gyroid infill, **supports OFF** (optional `5 mm` outer brim for ASA warp prevention on tall bodies). Do not use PLA.

| Folder | Files | Included Parts (`Z = 0`, `+Z` Up, `0` Supports, `0` Bendable Clips) |
| :--- | :---: | :--- |
| [`desktop_stack/stls/solo/`](desktop_stack/stls/solo/) | `4` | Stackable `1×` GB10 Body (`80mm` P8, `84 mm` H, `6.2×6.4 mm` PWM notch), Full-Length Louvered `40 PPI` Bezel + Retainer, Rigid Drop-In L-Hook 3-Lane Rear Gate |
| [`desktop_stack/stls/solo_92mm/`](desktop_stack/stls/solo_92mm/) | `4` | High-Efficiency `1×` GB10 Body (`92mm` NF-A9, `96 mm` H), Full-Length Louvered Bezel + Retainer, Rigid Drop-In L-Hook 3-Lane Rear Gate |
| [`desktop_stack/stls/duo/`](desktop_stack/stls/duo/) | `4` | Stackable `2×` GB10 Body (`140mm` A14 G2, `144 mm` H), Full-Length Louvered Bezel + Retainer, Rigid Drop-In L-Hook 3-Lane Rear Gate |
| [`desktop_stack/stls/quad/`](desktop_stack/stls/quad/) | `4` | Stackable `4×` GB10 Body (`2× 120mm` T30, `249.8 mm` H), Full-Length Louvered Bezel + Retainer, Rigid Drop-In L-Hook 3-Lane Rear Gate |
| [`desktop_stack/stls/msa2_switch_head/`](desktop_stack/stls/msa2_switch_head/) | `5` | Stackable `MS-A2 + Switch/NIC` Head (`120mm` T30, `144 mm` H), Bezel + Retainer, Rigid Drop-In Open-Port Rear Gate, Ventilated Diamond Switch Tray |
| [`desktop_stack/stls/optional/`](desktop_stack/stls/optional/) | `1` | Optional Zero-Flex Vertical-Slide `Noctua NA-FC1` Rear Clip (`~14 g`, slides down `45°` undercut keyway on any Rear Gate Left Spine with `0%` plenum leak) |

<p align="center">
  <img src="desktop_stack/media/figures/fig1_overhang_and_print_proof.png" alt="35-STL FDM Overhang-Angle Distribution and Zero-Support Printability Audit" width="100%">
</p>

<p align="center">
  <img src="desktop_stack/media/figures/fig3_pq_filter_and_evolution.png" alt="Desktop Fan P-Q Operating Points, 40 PPI Filter Impedance and 100-Evolution CHT Convergence" width="100%">
</p>

<p align="center">
  <img src="desktop_stack/media/figures/fig4_rust_ci_water_air_thermal_fields.png" alt="Deterministic Rust dgx-ci Voxelized Fluid Streamlines, Water Continuity and 3D CHT Temperature Fields" width="100%">
</p>

---

## 2. 12U 10-Inch Rack System (`tower/`)

### 10-Page 12U Tower Editorial Monograph (`tower/media/brochure/`)

<p align="center">
  <img src="tower/media/brochure/TOWER_01_cover_12u_reveal.jpg" alt="DGX Tower — 10-Page 12U Rack Monograph Cover" width="100%">
</p>

| 12U Rack Architecture & Dimensions | 100% M4 Everywhere (Zero M3 · Zero Inserts) |
| :---: | :---: |
| <a href="tower/media/brochure/TOWER_02_rack_architecture_dims.jpg"><img src="tower/media/brochure/TOWER_02_rack_architecture_dims.jpg" alt="Page 02 — 12U RackMate T2 Architecture & Dimensions" width="100%"></a> | <a href="tower/media/brochure/TOWER_03_m4_everywhere_fastening.jpg"><img src="tower/media/brochure/TOWER_03_m4_everywhere_fastening.jpg" alt="Page 03 — 100% M4 Captive Hex-Nut Stack-Up" width="100%"></a> |
| **MS-A2 + Low-Profile PCIe x16 NIC Slide-Out Dock** | **750.1 W Internal Cutaway & Thermal Soak** |
| <a href="tower/media/brochure/TOWER_04_msa2_nic_slideout_dock.jpg"><img src="tower/media/brochure/TOWER_04_msa2_nic_slideout_dock.jpg" alt="Page 04 — MS-A2 + PCIe NIC Slide-Out & Shared Z=78.5mm Rear Brackets" width="100%"></a> | <a href="tower/media/brochure/TOWER_05_airflow_750w_thermals.jpg"><img src="tower/media/brochure/TOWER_05_airflow_750w_thermals.jpg" alt="Page 05 — 12U Internal Cutaway & 750.1 W Thermal Soak" width="100%"></a> |
| **Live Rust CI Acoustics & Octave-Band Spectra** | **Dual Zero-Support `40 PPI` Filtration Options** |
| <a href="tower/media/brochure/TOWER_06_acoustics_and_psychoacoustics.jpg"><img src="tower/media/brochure/TOWER_06_acoustics_and_psychoacoustics.jpg" alt="Page 06 — Psychoacoustics & RPM^5 Sweep" width="100%"></a> | <a href="tower/media/brochure/TOWER_07_dual_40ppi_filtration.jpg"><img src="tower/media/brochure/TOWER_07_dual_40ppi_filtration.jpg" alt="Page 07 — Front Cassette vs Behind-Fan 40 PPI Filters" width="100%"></a> |
| **Full-Cabled Zero-Occlusion Rear Architecture** | **0.20 mm FDM Craft & `45°` Gabled M4 Nut Slots** |
| <a href="tower/media/brochure/TOWER_08_rear_cabling_and_brackets.jpg"><img src="tower/media/brochure/TOWER_08_rear_cabling_and_brackets.jpg" alt="Page 08 — Zero-Occlusion Rear Cabling & 4-Post Brackets" width="100%"></a> | <a href="tower/media/brochure/TOWER_09_print_craft_and_m4_slots.jpg"><img src="tower/media/brochure/TOWER_09_print_craft_and_m4_slots.jpg" alt="Page 09 — 0.20 mm Layer Craft & Drop-In M4 Nut Macro" width="100%"></a> |

<p align="center">
  <a href="tower/media/brochure/TOWER_10_colophon_and_rust_ci.jpg"><img src="tower/media/brochure/TOWER_10_colophon_and_rust_ci.jpg" alt="Page 10 — Colophon & Live Rust Hardware DAG CI Scorecard" width="100%"></a>
</p>

### Technical Flyaround & 3D Thermal Video (`1080p @ 24fps`, `40s`)

https://github.com/JeremiahR/dgxtower/raw/main/tower/media/videos/dgxtower_launch_1080p.mp4

- [12U Tower technical flyaround & 3D thermal flow (`tower/media/videos/dgxtower_launch_1080p.mp4`)](https://github.com/JeremiahR/dgxtower/raw/main/tower/media/videos/dgxtower_launch_1080p.mp4)
- [3-column 750 W thermal soak video (`tower/media/videos/06_VIDEO_SATURATION_THERMAL_SOAK_1080p.mp4`)](https://github.com/JeremiahR/dgxtower/raw/main/tower/media/videos/06_VIDEO_SATURATION_THERMAL_SOAK_1080p.mp4)
- [Parts list / 100% M4 BOM (`tower/docs/PARTS_LIST_BOM.md`)](tower/docs/PARTS_LIST_BOM.md)
- [Engineering report (`tower/docs/ENGINEERING_REPORT.md`)](tower/docs/ENGINEERING_REPORT.md)

<p align="center">
  <img src="tower/media/renders/sci_01_tower_printbed_overhang_proof.jpg" alt="12U Rack Tower Calibrated 250x250mm Print-Bed Overhang Proof" width="100%">
</p>

### Simulated `750.1 W` Thermal Soak (`10× ARCTIC P8 @ 75% PWM`, `0 → 120 min`)

| Configuration | Top GB10 Die | Sustained Speed | MS-A2 CPU / NVMe | Rust CI Noise (`10× P8 @ 1.0 m`) |
| :--- | :---: | :---: | :---: | :---: |
| Bare shelves (no fans) | `85.0°C` *(throttles @ 24m)* | `70.2%` | `77.0°C` / `72.0°C` | Passive |
| Open front fan trays (no shrouds) | `85.0°C` *(throttles @ 52m)* | `86.4%` | `76.2°C` / `70.0°C` | `27.7 dBA` |
| Sealed airflow shrouds (`tower/stls/`) | **`61.6°C`** | **`100.0%`** | **`57.5°C` / `47.5°C`** | **`27.4 dBA`** (`29.4` +40 PPI) |

<p align="center">
  <img src="tower/media/figures/fig1_tower_saturation_and_filter_pq.png" alt="12U Rack 750.1 W Saturation Soak and 40 PPI Filter P-Q Trade-Off" width="100%">
</p>

### 12U Penthouse SLR Plates (`tower/media/renders/T01..T08`) & Optional `40 PPI` Filters

| Front 12U Hero (`T01`) | Full-Cabled Rear (`T03`, 0 Clips) | MS-A2 + PCIe NIC Slide-Out (`T04`) | Dual `40 PPI` Filters (`T06`) |
| :---: | :---: | :---: | :---: |
| <a href="tower/media/renders/T01_tower_hero_front_34_slr.jpg"><img src="tower/media/renders/T01_tower_hero_front_34_slr.jpg" alt="12U Tower Front 3/4 Hero SLR" width="100%"></a> | <a href="tower/media/renders/T03_tower_rear_full_cabled_slr.jpg"><img src="tower/media/renders/T03_tower_rear_full_cabled_slr.jpg" alt="12U Tower Full-Cabled Rear SLR" width="100%"></a> | <a href="tower/media/renders/T04_tower_msa2_nic_slideout_slr.jpg"><img src="tower/media/renders/T04_tower_msa2_nic_slideout_slr.jpg" alt="12U Tower MS-A2 + PCIe NIC Slide-Out SLR" width="100%"></a> | <a href="tower/media/renders/T06_tower_40ppi_filters_compare_slr.jpg"><img src="tower/media/renders/T06_tower_40ppi_filters_compare_slr.jpg" alt="12U Tower Side-by-Side 40 PPI Filters SLR" width="100%"></a> |

| Configuration (`75% PWM` unless noted) | Airflow | Pressure Drop | Top GB10 Die | Rust CI `10×` Noise (`1.0 m`) | Dust Capture |
| :--- | :---: | :---: | :---: | :---: | :---: |
| No filter | `30.3 CFM` | `0.0 Pa` | `61.6°C` | `27.4 dBA` | `0%` |
| Behind-the-fan `40 PPI × 9.4 mm` (clean) | `22.0 CFM` | `5.0 Pa` | `66.6°C` | `29.1 dBA` | `94.5%` |
| Behind-the-fan `40 PPI × 9.4 mm` (50% dust) | `18.8 CFM` | `6.5 Pa` | `69.5°C` | `29.3 dBA` | `97.2%` |
| Behind-the-fan `40 PPI × 9.4 mm` (`82% PWM`) | `24.2 CFM` | `5.8 Pa` | `65.0°C` | `30.3 dBA` | `94.5%` |
| Front slide-out cassette `40 PPI × 9.4 mm` | `22.0 CFM` | `5.0 Pa` | `66.8°C` | `29.4 dBA` | `95.0%` |

### 12U Rack STLs (`tower/stls/`, `13 / 13` Pre-Oriented, 100% M4 & Zero-Support CI-Verified)

| STL File | Qty | Build-Plate Orientation (`Z = 0`, `+Z` Up) | Notes |
| :--- | :---: | :--- | :--- |
| [`tower/stls/GB10_Airflow_Case_Body.stl`](tower/stls/GB10_Airflow_Case_Body.stl) | `×4` | Front face flat on bed | `199 × 88 × 210 mm`; `0.03 cm²` `> 48°`; 14× captive M4 nut slots, shared `Z=78.5 mm` rear bracket bosses, 9-SKU GB10 bay |
| [`tower/stls/GB10_Airflow_Case_Rear_LockBar.stl`](tower/stls/GB10_Airflow_Case_Rear_LockBar.stl) | `×4` | Bottom chin flat on bed | `0.00 cm²` `> 48°`; M4 captive lockbar enclosing rear cable chases |
| [`tower/stls/MSA2_Airflow_Case_Body.stl`](tower/stls/MSA2_Airflow_Case_Body.stl) | `×1` | Front face flat on bed | `205 × 88 × 216 mm`; `0.06 cm²` `> 48°`; `52.0 mm` bay clears MS-A2 + factory feet + low-profile PCIe x16 NIC, shared `Z=78.5 mm` rear bracket M4 slots |
| [`tower/stls/MSA2_Airflow_Case_Rear_LockBar.stl`](tower/stls/MSA2_Airflow_Case_Rear_LockBar.stl) | `×1` | Bottom chin flat on bed | `0.00 cm²` `> 48°`; `184 × 49 mm` unobstructed rear I/O + 19V DC-IN + PCIe NIC window |
| [`tower/stls/SHARED_Front_Fan_LockPlate_LinearSlots.stl`](tower/stls/SHARED_Front_Fan_LockPlate_LinearSlots.stl) | `×5` | Outer louver face flat on bed | `0.00 cm²` `> 48°`; standard 6× M4 front plate (`254 mm` EIA width) |
| [`tower/stls/ROUTER_TL-SG108_1U_RackMount.stl`](tower/stls/ROUTER_TL-SG108_1U_RackMount.stl) | `×1` | Front faceplate flat on bed | `0.00 cm²` `> 48°`; 1U TL-SG108 mount w/ `30.5 mm` front DC-plug bay, side cord exit portals & open rear `8× RJ45` |
| [`tower/stls/FAN_CONTROLLER_Noctua_NA-FC1_1U_RackMount.stl`](tower/stls/FAN_CONTROLLER_Noctua_NA-FC1_1U_RackMount.stl) | `×1` | Front faceplate flat on bed | `0.00 cm²` `> 48°`; 1U mount + retention clip for Noctua NA-FC1 (`254 mm` EIA width) |
| [`tower/stls/OPTIONAL_Front_Plate_BehindFan_Base.stl`](tower/stls/OPTIONAL_Front_Plate_BehindFan_Base.stl) + [`Collar.stl`](tower/stls/OPTIONAL_Front_Plate_BehindFan_Collar.stl) | *Opt* | Both halves flat on bed | `0.00 cm²` `> 48°`; 2-piece behind-fan `40 PPI` filter plate (clamped by existing 6× M4 bolts) |
| [`tower/stls/OPTIONAL_BehindFan_40PPI_Foam_Cage.stl`](tower/stls/OPTIONAL_BehindFan_40PPI_Foam_Cage.stl) | *Opt* | Rear grid flat on bed | `0.00 cm²` `> 48°`; foam retention cage (`×2` per bay, `75×75×9.4 mm` pad) |
| [`tower/stls/OPTIONAL_Front_Plate_FrontCassette_Filter.stl`](tower/stls/OPTIONAL_Front_Plate_FrontCassette_Filter.stl) | *Opt* | Outer louver face flat on bed | `0.00 cm²` `> 48°`; bolt-on front slide-out `40 PPI` cassette bezel (5× M4×30 SHCS, zero M3) |
| [`tower/stls/OPTIONAL_SHARED_Rear_Rail_Bracket_Left.stl`](tower/stls/OPTIONAL_SHARED_Rear_Rail_Bracket_Left.stl) / [`Right.stl`](tower/stls/OPTIONAL_SHARED_Rear_Rail_Bracket_Right.stl) | *Opt* | Arm flat on bed | `0.00 cm²` `> 48°`; identical Left/Right M4 brackets fitting BOTH `GB10` and `MS-A2` bodies (`Y = 214 / 240 / 264 mm` RackMate T2 rear posts) |

---

## 3. Psychoacoustics & Octave-Band Spectral CI (`dgx-ci verify-acoustics`)

Every enclosure's fan operating point is verified deterministically in [`engine/src/acoustics.rs`](engine/src/acoustics.rs) using `RPM⁵` sound-power scaling, Darcy-Forchheimer `40 PPI` static-pressure loading shifts, 8-band octave spectra (`63 Hz – 8 kHz`), blade-pass frequency (BPF) checks, and incoherent multi-fan summation (`7 / 7` enclosures PASS `<= 28.0 dBA` bare / `<= 30.0 dBA` `+40 PPI` @ `1.0 m`):

<p align="center">
  <img src="desktop_stack/media/figures/fig6_acoustics_and_spectral_ci.png" alt="Deterministic Rust Psychoacoustic CI: Octave-Band SPL, 40 PPI Filter Shift and RPM^5 Sweep" width="100%">
</p>

---

## 4. OEM Partner Model Compatibility & Thermal Matrix (`partner_models.json`)

Every GB10 enclosure in this repository (`Solo 80mm`, `Solo 92mm`, `Duo`, `Quad`, and `12U Tower GB10`) is continuously tested in Rust CI (`dgx-ci verify-partners`) against all **9 published NVIDIA GB10 OEM configurations** recorded in [`partner_models.json`](partner_models.json) (**`45 / 45` combinations PASS**), alongside the stackable `MS-A2 + Switch/NIC` head-unit and `12U MS-A2` (**`7 / 7` total enclosures PASS**):

<p align="center">
  <img src="desktop_stack/media/figures/fig5_partner_models_fit_and_thermals.png" alt="GB10 OEM Partner Fit Cross-Sections, MS-A2+Switch Head-Unit and Per-Model 3D CHT Thermal Matrix" width="100%">
</p>

| OEM Partner Model ([`partner_models.json`](partner_models.json)) | Published `W × D × H` (`mm`) | `Solo 80` (`85%` P8) | `Solo 92` (`75%` A9) | `Duo` (`75%` A14) | `Quad` (`75%` 2×T30) | `12U GB10` (`75%` 2×P8) | SAT Hits |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **NVIDIA DGX Spark (FE)** | `150.0 × 150.0 × 50.5` | `70.7°C` *(`78.0°C` +F)* | `65.7°C` *(`72.7°C` +F)* | `63.6°C` *(`66.1°C` +F)* | `69.3°C` *(`72.5°C` +F)* | `61.0°C` *(`65.4°C` +F)* | `0` |
| **ASUS Ascent GX10** | `150.0 × 150.0 × 51.0` | `70.7°C` *(`78.0°C` +F)* | `65.7°C` *(`72.7°C` +F)* | `64.3°C` *(`66.9°C` +F)* | `69.0°C` *(`72.1°C` +F)* | `61.0°C` *(`65.4°C` +F)* | `0` |
| **Dell Pro Max with GB10** | `150.0 × 150.0 × 51.0` | `70.7°C` *(`78.0°C` +F)* | `65.7°C` *(`72.7°C` +F)* | `64.3°C` *(`66.9°C` +F)* | `69.0°C` *(`72.1°C` +F)* | `61.0°C` *(`65.4°C` +F)* | `0` |
| **HP ZGX Nano G1n (bare)** | `150.0 × 150.0 × 51.0` | `70.7°C` *(`78.0°C` +F)* | `65.7°C` *(`72.7°C` +F)* | `63.7°C` *(`66.1°C` +F)* | `68.8°C` *(`71.8°C` +F)* | `61.0°C` *(`65.4°C` +F)* | `0` |
| **HP ZGX Nano G1n (w/ feet)** | `150.0 × 150.0 × 54.5` | `69.7°C` *(`76.8°C` +F)* | `64.6°C` *(`71.3°C` +F)* | `70.3°C` *(`73.1°C` +F)* | `67.8°C` *(`70.7°C` +F)* | `59.7°C` *(`63.8°C` +F)* | `0` |
| **Lenovo ThinkStation PGX** | `150.0 × 150.0 × 50.5` | `70.7°C` *(`78.0°C` +F)* | `65.7°C` *(`72.7°C` +F)* | `63.6°C` *(`66.1°C` +F)* | `69.3°C` *(`72.5°C` +F)* | `61.0°C` *(`65.4°C` +F)* | `0` |
| **Acer Veriton GN100** | `150.0 × 150.0 × 50.5` | `70.7°C` *(`78.0°C` +F)* | `65.7°C` *(`72.7°C` +F)* | `63.6°C` *(`66.1°C` +F)* | `69.3°C` *(`72.5°C` +F)* | `61.0°C` *(`65.4°C` +F)* | `0` |
| **MSI EdgeXpert (MS-C931)** | `151.0 × 151.0 × 52.0` | `70.5°C` *(`77.7°C` +F)* | `65.5°C` *(`72.4°C` +F)* | `64.0°C` *(`66.4°C` +F)* | `66.4°C` *(`69.3°C` +F)* | `61.2°C` *(`65.5°C` +F)* | `0` |
| **GIGABYTE AI TOP ATOM** | `150.0 × 150.0 × 50.5` | `70.7°C` *(`78.0°C` +F)* | `65.7°C` *(`72.7°C` +F)* | `63.6°C` *(`66.1°C` +F)* | `69.3°C` *(`72.5°C` +F)* | `61.0°C` *(`65.4°C` +F)* | `0` |

*Notes: Table reports deterministic Rust `dgx-ci` voxelized CHT (`dx = 2.0 mm`, direct STL meshes). `+F` denotes clean `40 PPI × 9.4 mm` reticulated PU foam filter (`dgx-ci` also verifies `50%` dust loading stays `< 85.0°C` on all `45/45` combinations).*

---

## 5. Unified Rust Hardware DAG Framework & Cluster Orchestration (`engine/` + `pipeline/`)

Every single deliverable in this repository — STLs, zero-support slicer audits, 9-assembly mechanical/bolt/NIC/wire checks, 3D CHT thermals, psychoacoustics, OEM partner matrix, scientific figures, per-product fit-test renders, penthouse SLR photography, 10-page editorial monographs, and launch videos — is wired into one SHA-256 content-addressed DAG ([`hardware_dag.json`](hardware_dag.json), driven by [`hardware_spec.json`](hardware_spec.json) and executed by [`engine/src/dag.rs`](engine/src/dag.rs)). Editing any upstream spec or STL automatically invalidates only its affected downstream DAG frontier and fans sharded workloads across `spark-1..4` via SSH/rsync:

```mermaid
flowchart LR
  spec["spec | hardware_spec.json"]
  cad_desktop["cad:desktop | 22 STLs"]
  cad_tower["cad:tower | 13 STLs"]
  ci_geometry["ci:geometry | cluster_shard (35 STLs)"]
  ci_mechanics["ci:mechanics | 9 Assemblies · M4 · 0-Flex · Wires"]
  ci_thermals["ci:thermals | cluster_gpu (3D CHT)"]
  ci_acoustics["ci:acoustics | RPM^5 · 8-Band SPL"]
  ci_partners["ci:partners | cluster_shard (45 Matrix)"]
  sci_figures["sci:figures | 240 DPI Plots"]
  slr_fit_tests["slr:fit_tests | cluster_shard (FIT_01..12)"]
  slr_desktop["slr:desktop | cluster_shard (Penthouse SLR)"]
  slr_tower["slr:tower | cluster_shard (T01..T08 SLR)"]
  magazine_desktop["magazine:desktop | 10-Page + IG"]
  magazine_tower["magazine:tower | 10-Page Monograph"]
  video_launch["video:launch | cluster_gpu (1080p/4K)"]

  spec --> cad_desktop & cad_tower
  cad_desktop & cad_tower --> ci_geometry --> ci_mechanics --> ci_thermals --> ci_acoustics --> ci_partners
  ci_partners --> sci_figures & slr_fit_tests
  sci_figures --> slr_desktop & slr_tower
  slr_desktop --> magazine_desktop --> video_launch
  slr_tower --> magazine_tower --> video_launch
```

### Reproduce Everything Locally or Across a DGX Cluster

```bash
# 1. Run all Rust unit tests from repo root (slicer, zero-flex drop-in, PWM tightness, ISO M4 lengths + wrenchless nut anti-rotation, acoustics, DAG)
cargo test --release --locked

# 2. Run the complete 35-STL + 9-Assembly Mechanics + 7-Thermal + 7-Acoustics + 45-OEM CI gate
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

- **Declarative Specs:** [`hardware_spec.json`](hardware_spec.json) (dimensions, 100% M4 policy, standard 26 AWG 4-pin PWM cable spec, zero-flex drop-in policy, acoustic limits), [`partner_models.json`](partner_models.json) (9 GB10 OEM partner SKUs), [`hardware_dag.json`](hardware_dag.json) (15-node content-addressed DAG).
- **Rust CI & DAG Engine ([`engine/`](engine/)):** `stl.rs`, `slicer_ci.rs` (`0.20 mm` zero-support gate), `mechanics_ci.rs` (9/9 assemblies: `63/63` captive M4 nuts, `75/75` M4/EIA bolts, `5/5` zero-flex rigid drop-in L-hook sweeps, `5/5` narrow `<= 49 mm²` PWM wire groove checks, `MS-A2 + PCIe NIC` full slide-out, `44/44` 3D routed cable splines, `0` leak rays), `fluid_thermal.rs` (`dx = 2.0 mm` water/air/3D CHT), `acoustics.rs` (`RPM⁵` + 8-band octave SPL), `partners.rs` (`45/45` SAT + CHT), `dag.rs` (SHA-256 cache + multi-host SSH/rsync cluster fan-out). Automated via [`.github/workflows/ci.yml`](.github/workflows/ci.yml).
- **End-to-End Pipeline Scripts ([`pipeline/`](pipeline/)):**
  - [`pipeline/cad/`](pipeline/cad/) — Manifold3D zero-support CAD builders for all 22 Desktop & 13 Tower STLs
  - [`pipeline/thermal/`](pipeline/thermal/) — 100-generation GPU 3D CHT aerodynamic optimizers
  - [`pipeline/scientific/`](pipeline/scientific/) — 240 DPI matplotlib scientific figure suite (`fig1`–`fig6` + Tower soak/P-Q)
  - [`pipeline/slr/`](pipeline/slr/) — Blender Cycles OptiX studio pipelines (`render_hyperreal_4k.py`, `render_tower_slr.py`, `render_fit_test_suite.py`, `hardware_ports_and_cables.py`, `cable_occlusion_validator.py`, [`SLR_STUDIO_GUIDE.md`](pipeline/slr/SLR_STUDIO_GUIDE.md))
  - [`pipeline/brochure/`](pipeline/brochure/) — 10-page Desktop monograph, 10-page 12U Tower monograph, and Instagram carousel generators
  - [`pipeline/video/`](pipeline/video/) — 1080p/4K technical flyaround & thermal showcase film pipeline
- **Verified CI Report & Field Slices:** [`ci_report.json`](ci_report.json) (**`35/35` STLs PASS, `9/9` Mechanics/0-Flex/M4/Wires PASS, `7/7` Physics PASS, `7/7` Acoustics PASS, `45/45` OEM Partner Matrix PASS**) & [`ci_artifacts/fields/`](ci_artifacts/fields/)
- **Methodology & License:** [`METHODOLOGY.md`](METHODOLOGY.md) · [`LICENSE`](LICENSE) (MIT)
