# DGX Tower

3D-printable cooling enclosures for NVIDIA DGX Spark / GB10 systems — CI-verified for fit and 3D thermal performance across all 9 published OEM partner configurations recorded in [`partner_models.json`](partner_models.json) (*NVIDIA DGX Spark FE, ASUS Ascent GX10, Dell Pro Max with GB10, HP ZGX Nano G1n bare & with feet, Lenovo ThinkStation PGX, Acer Veriton GN100, MSI EdgeXpert MS-C931, GIGABYTE AI TOP ATOM*).

Two architectures are included in this repository:
1. **[12U 10-Inch Rack System (`tower/`)](#1-12u-10-inch-rack-system-tower)** — for a DeskPi RackMate T2 (`DP-0048`) holding 4× GB10 + 1× Minisforum MS-A2 + 1× TP-Link TL-SG108 + 1× Noctua NA-FC1 (`750.1 W`).
2. **[Stackable Desktop Series (`desktop_stack/`)](#2-stackable-desktop-series-desktop_stack)** — modular `1×`, `2×`, and `4×` GB10 desktop monoliths plus a stackable **`MS-A2 + Switch/NIC` top head-unit**, all sharing one `232 × 236 mm` interlocking footprint, a unified full-length horizontal louvered side fascia, full rear port access, and optional `40 PPI` foam filtration.

All thermal, airflow, and acoustic figures below are **3D finite-volume Conjugate Heat Transfer (CHT) GPU simulations at `24°C` ambient** — they have not yet been physically thermocouple-validated. See [`METHODOLOGY.md`](METHODOLOGY.md) for solver equations, calibration anchors, and limitations (community measurements via Issues/PRs are welcome). Licensed under [`MIT`](LICENSE).

---

## 1. 12U 10-Inch Rack System (`tower/`)

### Technical Flyaround & 3D Thermal Video (`1080p @ 24fps`, `40s`)

https://github.com/JeremiahR/dgxtower/raw/main/tower/media/videos/dgxtower_launch_1080p.mp4

- [12U Tower technical flyaround & 3D thermal flow (`tower/media/videos/dgxtower_launch_1080p.mp4`)](https://github.com/JeremiahR/dgxtower/raw/main/tower/media/videos/dgxtower_launch_1080p.mp4)
- [3-column 750 W thermal soak video (`tower/media/videos/06_VIDEO_SATURATION_THERMAL_SOAK_1080p.mp4`)](https://github.com/JeremiahR/dgxtower/raw/main/tower/media/videos/06_VIDEO_SATURATION_THERMAL_SOAK_1080p.mp4)
- [Parts list / BOM (`tower/docs/PARTS_LIST_BOM.md`)](tower/docs/PARTS_LIST_BOM.md)
- [Engineering report (`tower/docs/ENGINEERING_REPORT.md`)](tower/docs/ENGINEERING_REPORT.md)

<p align="center">
  <img src="tower/media/renders/sci_01_tower_printbed_overhang_proof.jpg" alt="12U Rack Tower Calibrated 250x250mm Print-Bed Overhang Proof" width="100%">
</p>

### Simulated `750.1 W` Thermal Soak (`10× ARCTIC P8 @ 75% PWM`, `0 → 120 min`)

| Configuration | Top GB10 Die | Sustained Speed | MS-A2 CPU / NVMe | Noise (`10× P8`) |
| :--- | :---: | :---: | :---: | :---: |
| Bare shelves (no fans) | `85.0°C` *(throttles @ 24m)* | `70.2%` | `77.0°C` / `72.0°C` | Passive |
| Open front fan trays (no shrouds) | `85.0°C` *(throttles @ 52m)* | `86.4%` | `76.2°C` / `70.0°C` | `24.1 dBA` |
| Sealed airflow shrouds (`tower/stls/`) | **`61.6°C`** | **`100.0%`** | **`57.5°C` / `47.5°C`** | `23.8 dBA` |

<p align="center">
  <img src="tower/media/figures/fig1_tower_saturation_and_filter_pq.png" alt="12U Rack 750.1 W Saturation Soak and 40 PPI Filter P-Q Trade-Off" width="100%">
</p>

### Optional `40 PPI` Dust Filter Front Plates (No Shroud Body Changes)

Uses cut-to-fit `40 PPI` open-cell reticulated polyurethane foam (`9.4 mm` thick). Swap only the front plate:

| Behind-the-Fan Option | Front Slide-Out Cassette Option |
| :---: | :---: |
| <img src="tower/media/renders/25_optional_behindfan_40ppi_dust_filter_retrofit.jpg" alt="Behind-the-Fan 40 PPI Filter" width="100%"> | <img src="tower/media/renders/26_optional_front_cassette_40ppi_dust_filter.jpg" alt="Front Slide-Out 40 PPI Filter" width="100%"> |

| Configuration (`75% PWM` unless noted) | Airflow | Pressure Drop | Top GB10 Die | Noise | Dust Capture |
| :--- | :---: | :---: | :---: | :---: | :---: |
| No filter | `30.3 CFM` | `0.0 Pa` | `61.6°C` | `23.8 dBA` | `0%` |
| Behind-the-fan `40 PPI × 9.4 mm` (clean) | `22.0 CFM` | `5.0 Pa` | `66.6°C` | `23.5 dBA` | `94.5%` |
| Behind-the-fan `40 PPI × 9.4 mm` (50% dust) | `18.8 CFM` | `6.5 Pa` | `69.5°C` | `23.6 dBA` | `97.2%` |
| Behind-the-fan `40 PPI × 9.4 mm` (`82% PWM`) | `24.2 CFM` | `5.8 Pa` | `65.0°C` | `24.6 dBA` | `94.5%` |
| Front slide-out cassette `40 PPI × 9.4 mm` | `22.0 CFM` | `5.0 Pa` | `66.8°C` | `24.5 dBA` | `95.0%` |

### 12U Rack STLs (`tower/stls/`, `13 / 13` Pre-Oriented & Zero-Support CI-Verified)

Recommended print settings: **ASA** (`Tg ≈ 100°C`) or **PETG-CF** (`Tg ≈ 80°C`), `0.20 mm` layer height, `3` perimeters, `15–20%` gyroid infill, **supports disabled**. Do not use PLA.
- **Bed fit:** Shroud bodies (`199 × 88 × 210 mm` / `201 × 88 × 216 mm`) fit `220 mm+` beds. Standard 10-inch EIA rack faceplates (`254 mm` wide) fit straight on `256 mm` beds or rotated `45°` diagonally on `250 × 250 mm` beds.
- **Pre-oriented & CI-verified:** All `13` STLs sit flat on `Z = 0` (`+Z` print up — drag straight into your slicer without rotating) and pass the Rust `dgx-ci` `0.20 mm` layer-by-layer gate (`0` floating mid-air islands, `0` thin-air cantilevers, `<= 0.06 cm²` `> 48°`).
- **Fan PWM cable routing:** Each 2U shroud (`GB10` & `MS-A2`) includes a `45°` gothic center PST daisy-chain bridge between the dual `80 mm` fans and a `45°` right-wall exit arch (`11 × 14.5 mm`) into the side clearance channel between the `199 mm` shroud and the DeskPi RackMate T2 rail (`212 mm` opening), routing cleanly up to the 1U Noctua NA-FC1 controller and out the rear.

| STL File | Qty | Build-Plate Orientation (`Z = 0`, `+Z` Up) | Notes |
| :--- | :---: | :--- | :--- |
| [`tower/stls/GB10_Airflow_Case_Body.stl`](tower/stls/GB10_Airflow_Case_Body.stl) | `×4` | Front face flat on bed | `199 × 88 × 210 mm`; `0.04 cm²` `> 48°`; universal 9-SKU GB10 fit (`152.0 × 152.5 × 56.5 mm` bay) |
| [`tower/stls/GB10_Airflow_Case_Rear_LockBar.stl`](tower/stls/GB10_Airflow_Case_Rear_LockBar.stl) | `×4` | Bottom chin flat on bed | `0.00 cm²` `> 48°`; snaps onto rear lip to enclose cable chases |
| [`tower/stls/MSA2_Airflow_Case_Body.stl`](tower/stls/MSA2_Airflow_Case_Body.stl) | `×1` | Front face flat on bed | `201 × 88 × 216 mm`; `0.06 cm²` `> 48°`; dual-plenum MS-A2 body |
| [`tower/stls/MSA2_Airflow_Case_Rear_LockBar.stl`](tower/stls/MSA2_Airflow_Case_Rear_LockBar.stl) | `×1` | Bottom chin flat on bed | `0.00 cm²` `> 48°`; `184 × 46 mm` clear rear I/O + 19V DC-IN + PCIe NIC window |
| [`tower/stls/SHARED_Front_Fan_LockPlate_LinearSlots.stl`](tower/stls/SHARED_Front_Fan_LockPlate_LinearSlots.stl) | `×5` | Outer louver face flat on bed | `0.00 cm²` `> 48°`; standard 6-bolt front plate (`254 mm` wide) |
| [`tower/stls/ROUTER_TL-SG108_1U_RackMount.stl`](tower/stls/ROUTER_TL-SG108_1U_RackMount.stl) | `×1` | Front faceplate flat on bed | `0.00 cm²` `> 48°`; 1U TL-SG108 mount w/ `30.5 mm` front DC-plug bay, side cord exit portals & open rear `8× RJ45` |
| [`tower/stls/FAN_CONTROLLER_Noctua_NA-FC1_1U_RackMount.stl`](tower/stls/FAN_CONTROLLER_Noctua_NA-FC1_1U_RackMount.stl) | `×1` | Front faceplate flat on bed | `0.00 cm²` `> 48°`; 1U mount + retention clip for Noctua NA-FC1 (`254 mm` wide) |
| [`tower/stls/OPTIONAL_Front_Plate_BehindFan_Base.stl`](tower/stls/OPTIONAL_Front_Plate_BehindFan_Base.stl) + [`Collar.stl`](tower/stls/OPTIONAL_Front_Plate_BehindFan_Collar.stl) | *Opt* | Both halves flat on bed | `0.00 cm²` `> 48°`; 2-piece behind-fan `40 PPI` filter plate (clamped by existing 6 M4 bolts) |
| [`tower/stls/OPTIONAL_BehindFan_40PPI_Foam_Cage.stl`](tower/stls/OPTIONAL_BehindFan_40PPI_Foam_Cage.stl) | *Opt* | Rear grid flat on bed | `0.00 cm²` `> 48°`; foam retention cage (`×2` per bay, `75×75×9.4 mm` pad) |
| [`tower/stls/OPTIONAL_Front_Plate_FrontCassette_Filter.stl`](tower/stls/OPTIONAL_Front_Plate_FrontCassette_Filter.stl) | *Opt* | Outer louver face flat on bed | `0.00 cm²` `> 48°`; bolt-on front slide-out `40 PPI` cassette bezel (mounts onto standard plate) |
| [`tower/stls/OPTIONAL_SHARED_Rear_Rail_Bracket_Left.stl`](tower/stls/OPTIONAL_SHARED_Rear_Rail_Bracket_Left.stl) / [`Right.stl`](tower/stls/OPTIONAL_SHARED_Rear_Rail_Bracket_Right.stl) | *Opt* | Arm flat on bed | `0.00 cm²` `> 48°`; rear rack rail brackets for 4-post transport mounting |

| Front 12U Assembly | Rear Cabling | Top Cutaway |
| :---: | :---: | :---: |
| <img src="tower/media/renders/16_12u_cluster_minimalist_clear_acrylic_front_34.jpg" width="100%"> | <img src="tower/media/renders/23_12u_cluster_all_cabled_architecture.jpg" width="100%"> | <img src="tower/media/renders/22_internal_cross_section_heatflow_top_iso.jpg" width="100%"> |

---

## 2. Stackable Desktop Series (`desktop_stack/`)

Modular stackable desktop enclosures for **1, 2, or 4 NVIDIA DGX Sparks** plus a matching **2-bay `MS-A2 + Switch/NIC` top head-unit** (`Minisforum MS-A2` with internal PCIe NIC + universal desktop switch bay up to `190 × 196 × 48 mm`). Every module shares the identical `232 × 236 mm` (`246.8 × 236.0 mm` w/ fascia) interlocking footprint, pressurized side-intake co-flow, 4 curved turning vanes, `45°` floor chevrons/diamonds, full-length continuous horizontal louvered side fascia, tool-free top-loading `40 PPI` foam filtration, captive slide-in steel M4 hex-nut slots, a hidden rear `Noctua NA-FC1` bay, 3-lane aerodynamic rear cable-management lock gates, and `45°` pyramidal stacking feet/sockets.

### 10-Page Visual Catalog (`desktop_stack/media/catalog/`)

<p align="center">
  <img src="desktop_stack/media/catalog/CAT_01_cover_desk_reveal.jpg" alt="DGX Stack — 10-Page Monograph Cover & Wide Desk Reveal" width="100%">
</p>

| Architecture & Dimensions | Material & Filament Colorways |
| :---: | :---: |
| <a href="desktop_stack/media/catalog/CAT_02_hero_architecture_dims.jpg"><img src="desktop_stack/media/catalog/CAT_02_hero_architecture_dims.jpg" alt="Page 02 — Hero Architecture & Dimensions" width="100%"></a> | <a href="desktop_stack/media/catalog/CAT_03_colorways_swatch_spread.jpg"><img src="desktop_stack/media/catalog/CAT_03_colorways_swatch_spread.jpg" alt="Page 03 — Four Print-Ready Colorways" width="100%"></a> |
| **Modular Family (Solo · Duo · Quad · Head-Unit)** | **Stackability & 45° Pyramidal Interlock** |
| <a href="desktop_stack/media/catalog/CAT_04_modular_family_matrix.jpg"><img src="desktop_stack/media/catalog/CAT_04_modular_family_matrix.jpg" alt="Page 04 — Four Modular Building Blocks & Spec Matrix" width="100%"></a> | <a href="desktop_stack/media/catalog/CAT_05_stacking_and_interlock.jpg"><img src="desktop_stack/media/catalog/CAT_05_stacking_and_interlock.jpg" alt="Page 05 — 5 Stacking Configurations & 45-Degree Interlock" width="100%"></a> |
| **Internal Airflow I & 3D CHT Thermal Chart** | **Internal Airflow II & III + Open 3×120 Fan Plenum** |
| <a href="desktop_stack/media/catalog/CAT_06_airflow_and_thermals.jpg"><img src="desktop_stack/media/catalog/CAT_06_airflow_and_thermals.jpg" alt="Page 06 — Internal Airflow Cutaway & 3D CHT Thermal Chart" width="100%"></a> | <a href="desktop_stack/media/catalog/CAT_07_airflow_deep_dive_bento.jpg"><img src="desktop_stack/media/catalog/CAT_07_airflow_deep_dive_bento.jpg" alt="Page 07 — Rear Exhaust Plumes, Horizontal Section A-A & Open Plenum" width="100%"></a> |
| **Tool-Free Filter Cleaning, M4 Fastening & Teardown** | **Rear I/O, 3-Lane Lock Gate & Hidden NA-FC1** |
| <a href="desktop_stack/media/catalog/CAT_08_maintenance_fastening_teardown.jpg"><img src="desktop_stack/media/catalog/CAT_08_maintenance_fastening_teardown.jpg" alt="Page 08 — Filter Cleaning, Captive M4 Fastening & Teardown" width="100%"></a> | <a href="desktop_stack/media/catalog/CAT_09_rear_cable_and_io.jpg"><img src="desktop_stack/media/catalog/CAT_09_rear_cable_and_io.jpg" alt="Page 09 — Rear Cable Management, Switch & MS-A2 I/O & Hidden NA-FC1" width="100%"></a> |

<p align="center">
  <a href="desktop_stack/media/catalog/CAT_10_craft_and_colophon.jpg"><img src="desktop_stack/media/catalog/CAT_10_craft_and_colophon.jpg" alt="Page 10 — 0.20 mm FDM Layer Craft & Rust CI Verification Colophon" width="100%"></a>
</p>

<p align="center">
  <img src="desktop_stack/media/renders/sci_04_quad_plus_msa2_switch_stack.jpg" alt="Unified Stackable Desktop Monolith — 4x GB10 Quad plus MS-A2 and Switch/NIC Head-Unit" width="100%">
</p>

<p align="center">
  <img src="desktop_stack/media/renders/sci_05_stacking_configurations_lineup.jpg" alt="DGX Stack Modular Family — 6 Interlocking Stacking Configurations (1x, 1+1, 2+1, 2+2, 2+MS-A2/Switch, 4+MS-A2/Switch)" width="100%">
</p>

### Technical Flyaround & 3D Thermal Video (`1080p @ 24fps`, `40s`)

https://github.com/JeremiahR/dgxtower/raw/main/desktop_stack/media/videos/dgx_stack_launch_1080p.mp4

- [Desktop Stack technical flyaround & 3D thermal flow (`desktop_stack/media/videos/dgx_stack_launch_1080p.mp4`)](https://github.com/JeremiahR/dgxtower/raw/main/desktop_stack/media/videos/dgx_stack_launch_1080p.mp4)
- [3-column 280 W simulated thermal soak (`desktop_stack/media/videos/dgx_duo_280w_thermal_soak_1080p.mp4`)](https://github.com/JeremiahR/dgxtower/raw/main/desktop_stack/media/videos/dgx_duo_280w_thermal_soak_1080p.mp4)
- [Parts list / BOM (`desktop_stack/docs/PARTS_LIST_BOM.md`)](desktop_stack/docs/PARTS_LIST_BOM.md)

<p align="center">
  <img src="desktop_stack/media/renders/sci_01_desktop_printbed_overhang_proof.jpg" alt="Desktop 2x Stackable Calibrated 250x250mm Print-Bed Overhang Proof" width="100%">
</p>

<p align="center">
  <img src="desktop_stack/media/renders/sci_02_desktop_ortho_cutaway_mechanics.jpg" alt="Desktop 2x Stackable Matte CAD Cutaway, Pyramidal Interlock & All-Ports Rear Cover" width="100%">
</p>

<p align="center">
  <img src="desktop_stack/media/figures/fig2_ortho_section_dimensions.png" alt="True Orthographic Cross-Sections Sliced from Production STLs" width="100%">
</p>

### 3D GPU Simulation Results (`24°C` Ambient)

Evaluated across 100 evolutionary designs (`19.86M` 3D CHT cells — full JSON data in [`desktop_stack/docs/`](desktop_stack/docs/)):

| Configuration | Load | Side Fan (`75%` PWM) | Simulated Peak Die | Notes | Noise |
| :--- | :---: | :--- | :---: | :--- | :---: |
| Bare `2×` stack (no fans) | `280 W` | None | `85.0°C` | Throttles to `74.2%` | Passive |
| Side-pull reference duct | `280 W` | `120×25 mm` | `81.7°C` | `47.7%` ambient short-circuit leak | `23.2 dBA` |
| `2×` Co-Flow (`120×30` T30) | `280 W` | `1× 120×30 mm` | **`64.0°C`** | `-17.7°C` vs side-pull • `6.3%` leak | `24.7 dBA` |
| `2×` Co-Flow (`140×25` A14 G2) | `280 W` | `1× 140×25 mm` | **`64.9°C`** | `-16.8°C` • `66.6°C` w/ `40 PPI` filter (`+1.7°C`) | `23.2 dBA` |
| Stackable `1×` Solo | `140 W` | `1× 80×25 mm` P8 | **`66.2°C`** | Single-Spark desktop enclosure | `18.2 dBA` |
| Interlocked `2× + 2×` stack | `560 W` | `2× 140×25 mm` | **`63.7 → 65.7°C`** | `+2.0°C` bottom-to-top rise (`Bare 4×: 84.7°C`) | `26.2 dBA` |
| Stackable `4×` Quad | `560 W` | `2× 120×30 mm` T30 | **`67.7–73.0°C`** | Universal 9-SKU GB10 fit • `249.8 mm` (fits `250 mm` bed) | `24.7 dBA` |
| Stackable `MS-A2 + Switch` Head | `175 W` | `1× 120×30 mm` T30 | **`65.5°C`** *(MS-A2)* | `62.4 CFM` • `70.0°C` w/ `40 PPI` filter • matches `Quad` `120 mm` fan (1× 3-pack!) | `23.5 dBA` |

### Zero-Support Printing (`17 / 17` Desktop STLs Pre-Oriented & Layer-Audited)

Every STL in [`desktop_stack/stls/`](desktop_stack/stls/) is **pre-oriented flat on the build plate (`Z = 0`, `+Z` up)** — drag directly into Bambu Studio, OrcaSlicer, or PrusaSlicer and slice without rotating. All `17` files are watertight, fit straight on a `250 × 250 × 250 mm` bed (`max 249.8 mm`), and pass the Rust `dgx-ci` `0.20 mm` layer-by-layer gate ([`FDM_ZERO_SUPPORT_PRINT_AUDIT.json`](desktop_stack/docs/FDM_ZERO_SUPPORT_PRINT_AUDIT.json), independently reproducible via `cargo run --release --manifest-path engine/Cargo.toml -- verify-all --repo .`) with **`0` floating mid-air islands, `0` thin-air cantilevers, and `<= 0.08 cm²` surface area over `48°`**.

**Design details enabling support-free printing:**
- **Bodies & Captive M4 Hex-Nut Fasteners:** Exported standing upright on their flat front wall (`Z = 0`). The side-fan window closes upward via a **`45°` triangular Gothic/V-arch** and matching `45°` inner divider ramp (`0 mm` bridging), internal chevrons and diamond mixers have `45°` lead-in ramps, inter-bay dividers start on the build plate, and interlocking stacking feet/sockets are `45°` pyramids. Every fan boss (positioned strictly behind the full `25 mm` or `30 mm` fan frame) and every rear-cheek bore includes an **open-top `+Y` slide-in captive ISO 4032 M4 hex-nut slot** (`3.6 × 7.4 mm`, `0.00 cm²` overhang) — standard steel M4 hex nuts slide straight in for full metal-on-metal clamping (`M4 × 45 mm` for `25 mm` fans, `M4 × 50 mm` for `30 mm` T30 fans, `M4 × 25 mm` for rear cheek; zero plastic tapping, zero heat-set inserts).
- **Why the printed body has a triangular cutout — and how the unified louvered fascia hides & seals it:** When sliced upright on its flat front face, a square fan opening would force a `120–140 mm` horizontal bridge into thin air. Using a `45°` V-arch lets the body print with zero supports. Once printed, the companion flat-printed **Full-Length `232 mm` Louvered Side Fascia** (`*_Side40PPI_Retainer.stl` + `*_Side40PPI_Bezel.stl`) spans the **entire left wall front-to-rear with zero step-down shelf** — open `7.2 mm` horizontal louver slats over the fan circles seamlessly continued by matching `45°` V-grooves (`0.00 cm²` overhang) across the rear half, completely hiding the V-arch and sealing it airtightly (`0.0%` side bypass leak).
- **`40 PPI` Filter Cassettes:** Split into **two flat pieces** (`Bezel` + `Retainer`) so there is no bridged filter slot. Both pieces print flat on `Z = 0` (`0.00 cm² > 48°`) and clamp around the washable foam using the M4 side screws.
- **All-Ports Rear Covers, Switch Tray, Fan PWM Chase & Hidden `NA-FC1` Mount:** Rear covers print flat rear-face-down on `Z = 0` (`0°` overhang); the `MS-A2 + Switch` rear gate leaves a flush `188.0 mm` opening (`0.0 mm` bottom lip) for 100% access to the MS-A2 `19V DC-IN` power jack, `2× 10G SFP+`, `2× 2.5GbE`, USB-C/HDMI/USB-A, and top PCIe NIC slot, plus tray drop-through & `140 × 6.5 mm` under-tray DC cord exit slots for opposite-side-power switches. Every monolith body includes a vertical-print `8.0 × 13.0 mm` rear-left PWM cable chase (`0.00 cm²` overhang, hidden behind the flush louvered side fascia) bridged directly into an **integrated zero-extra-part slide-in rear pocket for a Noctua NA-FC1 PWM fan controller** (`47.5 × 24.5 × 13.5 mm`, tool-free friction ribs, completely hidden from front/sides/top with fingertip dial access from the rear).

<p align="center">
  <img src="desktop_stack/media/renders/sci_03_side_arch_zero_support_seal.jpg" alt="Why the Side-Fan Window Has a 45-Degree Triangular Cutout — Zero-Support Arch and Unified Louvered Fascia" width="100%">
</p>

**Slicer settings:** ASA (`Tg ≈ 100°C`, recommended) or PETG-CF (`Tg ≈ 80°C`), `0.20 mm` layers, `3` walls, `18%` gyroid infill, **supports OFF** (optional `5 mm` outer brim for ASA warp prevention on tall bodies).

| Part Type | Exported Orientation (`Z = 0` on Bed) | Print Height (`Z`) | Audited `> 48°` Area | Floating Islands (`0.20 mm` Rust CI) |
| :--- | :--- | :---: | :---: | :---: |
| **`*_Monolith_Body.stl`** (`1×`, `2×`, `4×`, `MSA2Switch`) | Flat front wall on bed (rear open side facing `+Z`) | `236.0 mm` | `0.10–0.12 cm²` | `0` |
| **`*_Side40PPI_Bezel.stl`** (Full-length `236 mm` louvered fascia) | Outer louver face flat on bed (`+Z` up) | `10.8 mm` | `0.00 cm²` | `0` |
| **`*_Side40PPI_Retainer.stl`** (Full-length `236 mm` seal plate) | Anti-suck grid flat on bed (`+Z` up) | `6.0 mm` | `0.00 cm²` | `0` |
| **`*_Rear_Cable_Gate.stl`** / **`*_Rear_Gate.stl`** | Flat rear port face on bed (snap clips pointing `+Z`) | `10.5–26.0 mm` | `0.00 cm²` | `0` |
| **`DGX_Stack_MSA2Switch_Tray_Insert.stl`** | Flat ventilated diamond shelf (`+Z` up) | `2.6 mm` | `0.00 cm²` | `0` |

### Desktop STL Folders (`desktop_stack/stls/`)

Every desktop module is stackable and shares the same `232 × 236 mm` interlocking footprint and full-length louvered side design:

| Folder | Files | Included Parts |
| :--- | :---: | :--- |
| [`desktop_stack/stls/solo/`](desktop_stack/stls/solo/) | `4` | Stackable `1×` GB10 Body (`80mm` fan), Full-Length Louvered `40 PPI` Bezel + Retainer, All-Ports Rear Gate |
| [`desktop_stack/stls/duo/`](desktop_stack/stls/duo/) | `4` | Stackable `2×` GB10 Body (`140mm` fan), Full-Length Louvered `40 PPI` Bezel + Retainer, All-Ports Rear Gate |
| [`desktop_stack/stls/quad/`](desktop_stack/stls/quad/) | `4` | Stackable `4×` GB10 Body (`2× 120mm` T30, `249.8 mm`), Full-Length Louvered `40 PPI` Bezel + Retainer, Rear Gate |
| [`desktop_stack/stls/msa2_switch_head/`](desktop_stack/stls/msa2_switch_head/) | `5` | Stackable `MS-A2 + Switch/NIC` Top Head-Unit (`120×30mm` T30 / `120×25mm`, matches `Quad`), Full-Length Louvered Bezel + Retainer, Open-Port Rear Gate, Ventilated Diamond Switch Tray |

<p align="center">
  <img src="desktop_stack/media/figures/fig1_overhang_and_print_proof.png" alt="34-STL FDM Overhang-Angle Distribution and Zero-Support Printability Audit" width="100%">
</p>

<p align="center">
  <img src="desktop_stack/media/figures/fig3_pq_filter_and_evolution.png" alt="Desktop Fan P-Q Operating Points, 40 PPI Filter Impedance and 100-Evolution CHT Convergence" width="100%">
</p>

<p align="center">
  <img src="desktop_stack/media/figures/fig4_rust_ci_water_air_thermal_fields.png" alt="Deterministic Rust dgx-ci Voxelized Fluid Streamlines, Water Continuity and 3D CHT Temperature Fields" width="100%">
</p>

---

## 3. OEM Partner Model Compatibility & Thermal Matrix (`partner_models.json`)

Every GB10 enclosure in this repository (`1× Solo`, `2× Stackable`, `4× Quad`, and `12U Tower GB10`) is continuously tested in Rust CI (`dgx-ci verify-partners`) against all **9 published NVIDIA GB10 OEM configurations** recorded in [`partner_models.json`](partner_models.json) (`36 / 36` combinations PASS), alongside the stackable `MS-A2 + Switch/NIC` head-unit (`6 / 6` total enclosures PASS):
- **Exact STL Fit Gate:** 13-axis Separating Axis Theorem (SAT) triangle-vs-AABB interference test directly against the exported STL triangles (`0` colliding triangles across every bay, verified clearance margins against both the widest/deepest `151.0 × 151.0 × 52.0 mm` MSI EdgeXpert and tallest `150.0 × 150.0 × 54.5 mm` HP ZGX Nano with feet).
- **Per-Partner 3D Thermal Gate (`dx = 2.0 mm`, `24°C` ambient, unvalidated physically):** Runs the full voxelized water-analog continuity, fan P–Q / Darcy–Forchheimer `40 PPI` airflow, and 3D CHT thermal solve with each partner SKU's published `(W, D, H, foot_height, TDP)` inside the STL cavity.

<p align="center">
  <img src="desktop_stack/media/figures/fig5_partner_models_fit_and_thermals.png" alt="GB10 OEM Partner Fit Cross-Sections, MS-A2+Switch Head-Unit and Per-Model 3D CHT Thermal Matrix" width="100%">
</p>

| OEM Partner Model ([`partner_models.json`](partner_models.json)) | Published `W × D × H` (`mm`) | `1× Solo` (`85%` P8) | `2× Stack` (`75%` A14) | `4× Quad` (`75%` 2×T30) | `12U GB10` (`75%` 2×P8) | SAT Hits |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **NVIDIA DGX Spark (FE)** | `150.0 × 150.0 × 50.5` | `70.2°C` *(`77.4°C` +F)* | `63.2°C` *(`65.5°C` +F)* | `73.0°C` *(`76.3°C` +F)* | `61.0°C` *(`65.4°C` +F)* | `0` |
| **ASUS Ascent GX10** | `150.0 × 150.0 × 51.0` | `70.2°C` *(`77.4°C` +F)* | `63.6°C` *(`66.1°C` +F)* | `69.2°C` *(`72.2°C` +F)* | `61.0°C` *(`65.4°C` +F)* | `0` |
| **Dell Pro Max with GB10** | `150.0 × 150.0 × 51.0` | `70.2°C` *(`77.4°C` +F)* | `63.6°C` *(`66.1°C` +F)* | `69.2°C` *(`72.2°C` +F)* | `61.0°C` *(`65.4°C` +F)* | `0` |
| **HP ZGX Nano G1n (bare)** | `150.0 × 150.0 × 51.0` | `70.2°C` *(`77.4°C` +F)* | `63.2°C` *(`65.6°C` +F)* | `72.5°C` *(`75.7°C` +F)* | `61.0°C` *(`65.4°C` +F)* | `0` |
| **HP ZGX Nano G1n (w/ feet)** | `150.0 × 150.0 × 54.5` | `68.8°C` *(`75.7°C` +F)* | `69.4°C` *(`72.0°C` +F)* | `68.8°C` *(`71.7°C` +F)* | `59.7°C` *(`63.8°C` +F)* | `0` |
| **Lenovo ThinkStation PGX** | `150.0 × 150.0 × 50.5` | `70.2°C` *(`77.4°C` +F)* | `63.2°C` *(`65.5°C` +F)* | `73.0°C` *(`76.3°C` +F)* | `61.0°C` *(`65.4°C` +F)* | `0` |
| **Acer Veriton GN100** | `150.0 × 150.0 × 50.5` | `70.2°C` *(`77.4°C` +F)* | `63.2°C` *(`65.5°C` +F)* | `73.0°C` *(`76.3°C` +F)* | `61.0°C` *(`65.4°C` +F)* | `0` |
| **MSI EdgeXpert (MS-C931)** | `151.0 × 151.0 × 52.0` | `70.0°C` *(`77.1°C` +F)* | `63.3°C` *(`65.6°C` +F)* | `67.7°C` *(`70.5°C` +F)* | `61.2°C` *(`65.5°C` +F)* | `0` |
| **GIGABYTE AI TOP ATOM** | `150.0 × 150.0 × 50.5` | `70.2°C` *(`77.4°C` +F)* | `63.2°C` *(`65.5°C` +F)* | `73.0°C` *(`76.3°C` +F)* | `61.0°C` *(`65.4°C` +F)* | `0` |

*Notes: `+F` denotes clean `40 PPI × 9.4 mm` reticulated PU foam filter (`dgx-ci` also verifies `50%` dust loading stays `< 85.0°C` on all `36/36` combinations). Worst-case clearances across all 9 SKUs: Desktop `1×/2×/4×` `ΔX >= 2.0 mm`, `ΔY >= 5.0 mm`, `ΔZ >= 0.8–9.5 mm`; 12U Tower GB10 `ΔX >= 1.0 mm`, `ΔY >= 1.5 mm`, `ΔZ >= 2.0 mm`.*

---

## 4. Verifiable Rust CI Engine, Methodology & License

Independently verify every STL's watertightness, SHA-256 digest, `Z = 0` pre-orientation, `0.20 mm` layer-by-layer zero-support printability (`0` floating islands, `0` cantilevers), water-analog channel continuity, voxelized airflow/thermal behavior, and the full 36-case OEM partner compatibility matrix:

```bash
cargo test --release --locked --manifest-path engine/Cargo.toml
cargo run --release --locked --manifest-path engine/Cargo.toml -- verify-all --repo . --out ci_report.json
# Run only the OEM partner fit & thermal matrix:
cargo run --release --locked --manifest-path engine/Cargo.toml -- verify-partners --repo .
# Optional multi-node cluster execution (verified bit-for-bit identical across x86_64 and aarch64):
cargo run --release --locked --manifest-path engine/Cargo.toml -- cluster-run --hosts spark-1,spark-4 --repo .
```

- **Partner Registry:** [`partner_models.json`](partner_models.json) (all 9 published GB10 OEM chassis envelopes & thermal specs, SHA-256-tracked in CI)
- **Rust CI Engine:** [`engine/`](engine/) (`dgx-ci` — deterministic `f64` `0.20 mm` slicer + `dx = 2.0 mm` voxelized water/air/thermal solver + SAT partner fit checker, automated via [`.github/workflows/ci.yml`](.github/workflows/ci.yml))
- **Verified CI Report & Field Slices:** [`ci_report.json`](ci_report.json) (`30/30` STLs PASS, `6/6` enclosures PASS, `36/36` OEM partner cases PASS) & [`ci_artifacts/fields/`](ci_artifacts/fields/)
- **Methodology & Limitations:** [`METHODOLOGY.md`](METHODOLOGY.md) (3D CHT solver equations, calibration anchors, Darcy–Forchheimer filter model, Rust CI checks, and physical validation status)
- **12U Rack Docs & Data:** [`tower/docs/`](tower/docs/) ([`ENGINEERING_REPORT.md`](tower/docs/ENGINEERING_REPORT.md), [`PARTS_LIST_BOM.md`](tower/docs/PARTS_LIST_BOM.md), `CUDA_THERMAL_AND_INTEGRATION_AUDIT.json`, `REV32_DUST_FILTER_AUDIT.json`, `front_plate_and_geometry_audit.json`, `alu_vs_asa_thermal_sim.json`)
- **Desktop Stack Docs & Data:** [`desktop_stack/docs/`](desktop_stack/docs/) ([`PARTS_LIST_BOM.md`](desktop_stack/docs/PARTS_LIST_BOM.md), `FDM_ZERO_SUPPORT_PRINT_AUDIT.json`, `EVOLUTION_100_GPU_CHT_RESULTS.json`, `DUST_FILTER_40PPI_AUDIT.json`, `STACKING_THERMAL_SIM.json`)
- **License:** [`LICENSE`](LICENSE) (MIT — covers all STL files, Rust CI engine, simulation data, and documentation)
