# DGX Tower

3D-printable cooling enclosures for NVIDIA DGX Spark / GB10 systems (*DGX Spark FE, ASUS Ascent GX10, Dell Pro Max GB10, Lenovo ThinkStation PGX, Acer Veriton GN100, MSI EdgeXpert, HP ZGX Nano*).

Two architectures are included in this repository:
1. **[12U 10-Inch Rack System (`tower/`)](#1-12u-10-inch-rack-system-tower)** — for a DeskPi RackMate T2 (`DP-0048`) holding 4× GB10 + 1× Minisforum MS-A2 + 1× TP-Link TL-SG108 + 1× Noctua NA-FC1 (`750.1 W`).
2. **[Stackable Desktop Series (`desktop_stack/`)](#2-stackable-desktop-series-desktop_stack)** — modular `1×`, `2×`, and `4×` desktop enclosures using a single side intake fan, full rear port access, optional `40 PPI` foam filter, and interlocking stacking feet.

All thermal numbers below come from 3D finite-volume Conjugate Heat Transfer (CHT) GPU simulations at `24°C` ambient.

---

## 1. 12U 10-Inch Rack System (`tower/`)

### Launch Video (`1080p @ 24fps`)

https://github.com/JeremiahR/dgxtower/raw/main/tower/media/videos/dgxtower_launch_1080p.mp4

- [Launch video (`tower/media/videos/dgxtower_launch_1080p.mp4`)](https://github.com/JeremiahR/dgxtower/raw/main/tower/media/videos/dgxtower_launch_1080p.mp4)
- [3-column 750 W thermal soak video (`tower/media/videos/06_VIDEO_SATURATION_THERMAL_SOAK_1080p.mp4`)](https://github.com/JeremiahR/dgxtower/raw/main/tower/media/videos/06_VIDEO_SATURATION_THERMAL_SOAK_1080p.mp4)
- [Parts list / BOM (`tower/docs/PARTS_LIST_BOM.md`)](tower/docs/PARTS_LIST_BOM.md)

<p align="center">
  <img src="tower/media/posters/01_FEATURE_POSTER.jpg" alt="12U Rack System Overview" width="100%">
</p>

### Simulated `750.1 W` Thermal Soak (`10× ARCTIC P8 @ 75% PWM`, `0 → 120 min`)

| Configuration | Top GB10 Die | Sustained Speed | MS-A2 CPU / NVMe | Noise (`10× P8`) |
| :--- | :---: | :---: | :---: | :---: |
| Bare shelves (no fans) | `85.0°C` *(throttles @ 24m)* | `70.2%` | `77.0°C` / `72.0°C` | Passive |
| Open front fan trays (no shrouds) | `85.0°C` *(throttles @ 52m)* | `86.4%` | `76.2°C` / `70.0°C` | `24.1 dBA` |
| Sealed airflow shrouds (`tower/stls/`) | **`61.6°C`** | **`100.0%`** | **`57.5°C` / `47.5°C`** | `23.8 dBA` |

<p align="center">
  <img src="tower/media/posters/02_CLUSTER_SAFETY_AND_THERMALS.jpg" alt="12U Thermal Saturation Charts" width="100%">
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

### 12U Rack STLs (`tower/stls/`) & Zero-Support Print Orientation

Recommended print settings: **ASA** (`Tg = 100°C`) or **PETG-CF**, `0.20 mm` layer height, `3` perimeters, `15–20%` gyroid infill, **supports disabled**. Fits any `220 mm+` bed.

| STL File | Qty | Place Flat On Build Plate | Notes |
| :--- | :---: | :--- | :--- |
| [`tower/stls/GB10_Airflow_Case_Body_x4.stl`](tower/stls/GB10_Airflow_Case_Body_x4.stl) | `×4` | **Front face down** (`+Y` up) | Internal ridges, 45° chevrons & diamond mixers self-support vertically |
| [`tower/stls/GB10_Airflow_Case_Rear_LockBar_x4.stl`](tower/stls/GB10_Airflow_Case_Rear_LockBar_x4.stl) | `×4` | **Rear face flat on bed** | Prints flat; snaps onto rear lip to enclose side cable channels |
| [`tower/stls/MSA2_Airflow_Case_Body_x1.stl`](tower/stls/MSA2_Airflow_Case_Body_x1.stl) | `×1` | **Front face down** (`+Y` up) | Dual-plenum body for MS-A2 (U1–2 or U10–11) |
| [`tower/stls/MSA2_Airflow_Case_Rear_LockBar_x1.stl`](tower/stls/MSA2_Airflow_Case_Rear_LockBar_x1.stl) | `×1` | **Rear face flat on bed** | Companion MS-A2 rear lockbar |
| [`tower/stls/SHARED_Front_Fan_LockPlate_LinearSlots_x5.stl`](tower/stls/SHARED_Front_Fan_LockPlate_LinearSlots_x5.stl) | `×5` | **Outer louver face flat on bed** | Standard 6-bolt front plate (no filter) |
| [`tower/stls/ROUTER_TL-SG108_1U_RackMount_x1.stl`](tower/stls/ROUTER_TL-SG108_1U_RackMount_x1.stl) | `×1` | **Front faceplate flat on bed** | 1U clip-in mount for TP-Link TL-SG108 |
| [`tower/stls/FAN_CONTROLLER_Noctua_NA-FC1_1U_RackMount_x1.stl`](tower/stls/FAN_CONTROLLER_Noctua_NA-FC1_1U_RackMount_x1.stl) | `×1` | **Front faceplate flat on bed** | 1U clip-in mount + retention clip for Noctua NA-FC1 |
| [`tower/stls/OPTIONAL_Front_Plate_BehindFan_Filter_x5.stl`](tower/stls/OPTIONAL_Front_Plate_BehindFan_Filter_x5.stl) | *Opt* | **Outer louver face flat on bed** | Behind-fan `40 PPI` filter front collar |
| [`tower/stls/OPTIONAL_BehindFan_40PPI_Foam_Cage_x10.stl`](tower/stls/OPTIONAL_BehindFan_40PPI_Foam_Cage_x10.stl) | *Opt* | **Rear grid flat on bed** | Foam retention cage (`×2` per bay, `75×75×9.4 mm` pad) |
| [`tower/stls/OPTIONAL_Front_Plate_FrontCassette_Filter_x5.stl`](tower/stls/OPTIONAL_Front_Plate_FrontCassette_Filter_x5.stl) | *Opt* | **Outer louver face flat on bed** | Front slide-out `40 PPI` cassette plate |
| [`tower/stls/OPTIONAL_SHARED_Rear_Rail_Bracket_Left.stl`](tower/stls/OPTIONAL_SHARED_Rear_Rail_Bracket_Left.stl) / [`Right.stl`](tower/stls/OPTIONAL_SHARED_Rear_Rail_Bracket_Right.stl) | *Opt* | **Flat side on bed** | Rear rack rail brackets for 4-post mounting |

| Front 12U Assembly | Rear Cabling | Volumetric Airflow (Sim) | Top Cutaway |
| :---: | :---: | :---: | :---: |
| <img src="tower/media/renders/16_12u_cluster_minimalist_clear_acrylic_front_34.jpg" width="100%"> | <img src="tower/media/renders/23_12u_cluster_all_cabled_architecture.jpg" width="100%"> | <img src="tower/media/renders/12_12u_cluster_8h_volumetric_airflow_side.jpg" width="100%"> | <img src="tower/media/renders/22_internal_cross_section_heatflow_top_iso.jpg" width="100%"> |

---

## 2. Stackable Desktop Series (`desktop_stack/`)

Desktop enclosures for **1, 2, or 4 NVIDIA DGX Sparks** using pressurized side-intake co-flow (intake on the left side, exhaust straight out the rear), 4 curved turning vanes, 45° floor chevrons/diamonds, an all-ports rear cover, optional 2-piece `40 PPI` foam filter, and interlocking stacking feet.

### Launch Video (`1080p @ 24fps`, `1m 39s`)

https://github.com/JeremiahR/dgxtower/raw/main/desktop_stack/media/videos/dgx_stack_launch_1080p.mp4

- [Desktop launch video (`desktop_stack/media/videos/dgx_stack_launch_1080p.mp4`)](https://github.com/JeremiahR/dgxtower/raw/main/desktop_stack/media/videos/dgx_stack_launch_1080p.mp4)
- [3-column 280 W simulated thermal soak (`desktop_stack/media/videos/dgx_duo_280w_thermal_soak_1080p.mp4`)](https://github.com/JeremiahR/dgxtower/raw/main/desktop_stack/media/videos/dgx_duo_280w_thermal_soak_1080p.mp4)

| 280 W 3-Way Glow Comparison (Sim) | Internal Chambers, Vanes & 40 PPI Filter |
| :---: | :---: |
| <img src="desktop_stack/media/renders/01_two_spark_280w_glow_showdown.jpg" width="100%"> | <img src="desktop_stack/media/renders/02_inner_chambers_volumetric_cutaway.jpg" width="100%"> |

| 560 W `2× + 2×` Interlocked Stack (Sim) | `1×` Solo & `4×` Quad Modules |
| :---: | :---: |
| <img src="desktop_stack/media/renders/03_stacking_560w_interlock_glow.jpg" width="100%"> | <img src="desktop_stack/media/renders/04_family_1x_4x_pedestals.jpg" width="100%"> |

### 3D GPU Simulation Results (`24°C` Ambient)

Evaluated across 100 evolutionary designs (`19.86M` 3D CHT cells — full JSON data in [`desktop_stack/docs/`](desktop_stack/docs/)):

| Configuration | Load | Side Fan (`75%` PWM) | Simulated Peak Die | Notes | Noise |
| :--- | :---: | :--- | :---: | :--- | :---: |
| Bare `2×` stack (no fans) | `280 W` | None | `85.0°C` | Throttles to `74.2%` | Passive |
| Common online side-pull duct | `280 W` | `120×25 mm` | `81.7°C` | `47.7%` ambient short-circuit leak | `23.2 dBA` |
| `2×` Co-Flow (`120×30` T30) | `280 W` | `1× 120×30 mm` | **`64.0°C`** | `-17.7°C` vs side-pull • `6.3%` leak | `24.7 dBA` |
| `2×` Co-Flow (`140×25` A14 G2) | `280 W` | `1× 140×25 mm` | **`64.9°C`** | `-16.8°C` • `66.6°C` w/ `40 PPI` filter (`+1.7°C`) | `23.2 dBA` |
| Stackable `1×` Solo | `140 W` | `1× 80×25 mm` P8 | **`66.2°C`** | Single-Spark desktop enclosure | `18.2 dBA` |
| Interlocked `2× + 2×` stack | `560 W` | `2× 140×25 mm` | **`63.7 → 65.7°C`** | `+2.0°C` bottom-to-top rise (`Bare 4×: 84.7°C`) | `26.2 dBA` |
| Stackable `4×` Quad | `560 W` | `1× 200 mm` / `2× 120 mm` | **`63.5–66.9°C`** | `+1.2°C` internal ΔZ • fits `250 mm` bed | `19.8 dBA` *(200mm)* |

### How to Print Without Supports (`21 / 21` Desktop STLs Audited)

Every STL in [`desktop_stack/stls/`](desktop_stack/stls/) is watertight, fits on a `250 × 250 × 250 mm` build plate (`max 249.8 mm`), and passed a 6-axis overhang audit ([`FDM_ZERO_SUPPORT_PRINT_AUDIT.json`](desktop_stack/docs/FDM_ZERO_SUPPORT_PRINT_AUDIT.json)) with **`<= 0.14 cm²` total surface area over `48°`**.

**Why no supports are needed:**
- **Bodies:** Print **standing upright on their flat front face (`+Y` pointing up)**. The side-fan wing tapers back at `45°`, internal chevrons and diamond mixers are `45°`, inter-bay dividers start directly on the build plate, M4 screw bosses/bores are `45°` diamonds/teardrops, and the interlocking stacking feet/sockets are `45°` pyramids.
- **`40 PPI` Filter Cassettes:** Split into **two flat pieces** (`Bezel` + `Retainer`) so there is no bridged top filter slot. Both pieces print flat on the bed and clamp together around the foam using the existing 4× M4 fan screws.
- **All-Ports Rear Covers:** Completely flat on the rear face; snap tabs and the horizontal exhaust baffle extrude straight upward (`0°` overhang).

**Slicer settings:** ASA (`Tg = 100°C`, recommended) or PETG-CF, `0.20 mm` layers, `3` walls, `18%` gyroid infill, **supports OFF** (optional `5 mm` outer brim for ASA warp prevention on tall bodies).

| Part Type | Build-Plate Orientation (What Touches the Bed) | Print Height | Audited `>48°` Area |
| :--- | :--- | :---: | :---: |
| **`*_Monolith_Body.stl`** (`1×`, `2×`, `4×`, Duo) | **Flat front wall on bed** (rear open side facing UP, `+Y` up) | `236.0 mm` | `0.00–0.09 cm²` |
| **`*_Side_Fan_Plate_*.stl`** & **`*_Side40PPI_Bezel.stl`** | **Outer louver face flat on bed** (mounting bosses facing UP, `+X` up) | `7–13.5 mm` | `0.00–0.14 cm²` |
| **`*_Side40PPI_Retainer.stl`** | **Inner anti-suck grid flat on bed** (`+X` up) | `7–10 mm` | `0.00 cm²` |
| **`*_Rear_Cable_Gate.stl`** | **Flat rear port face on bed** (snap clips & baffle pointing UP, `-Y` up) | `11.2 mm` | `0.00 cm²` |
| **`*_BehindFan_40PPI_Foam_Cage_140mm.stl`** | **Rear spider grid flat on bed** (foam rim pointing UP, `-X` up) | `9.8 mm` | `0.00 cm²` |

### Desktop STL Folders (`desktop_stack/stls/`)

Pick the folder for the build you want — each folder contains the complete printable set for that size:

| Folder | Files | Included Parts |
| :--- | :---: | :--- |
| [`desktop_stack/stls/1x_solo/`](desktop_stack/stls/1x_solo/) | `4` | Stackable `1×` Body (`80mm` fan), 2-piece `40 PPI` Bezel + Retainer, All-Ports Rear Gate |
| [`desktop_stack/stls/2x_duo_stackable/`](desktop_stack/stls/2x_duo_stackable/) | `4` | Stackable `2×` Body (`140mm` fan, interlocking feet/sockets), 2-piece `40 PPI` Bezel + Retainer, Rear Gate |
| [`desktop_stack/stls/2x_duo_standalone/`](desktop_stack/stls/2x_duo_standalone/) | `9` | Flat-bottom non-stacking `2×` Body, `140mm` & `120mm` bare plates, `140mm` & `120mm` `40 PPI` cassettes, Behind-Fan cage, Rear Gate |
| [`desktop_stack/stls/4x_quad/`](desktop_stack/stls/4x_quad/) | `4` | Stackable `4×` Body (`200mm` / Dual `120mm`), 2-piece `40 PPI` Bezel + Retainer, Rear Gate |

| 100-Evolution Simulation Chart | `2× + 2×` Desktop Stack |
| :---: | :---: |
| <img src="desktop_stack/media/renders/06_evolution_100_pareto_chart.jpg" width="100%"> | <img src="desktop_stack/media/renders/05_sunset_desk_omarchy_hero.jpg" width="100%"> |

---

## 3. Simulation & Audit Data
- **12U Rack Audits:** [`tower/docs/`](tower/docs/) (`CUDA_THERMAL_AND_INTEGRATION_AUDIT.json`, `REV32_DUST_FILTER_AUDIT.json`, `BRAUN_MINIMALIST_MONOLITH_AUDIT.json`, `PARTS_LIST_BOM.md`)
- **Desktop Stack Audits:** [`desktop_stack/docs/`](desktop_stack/docs/) (`FDM_ZERO_SUPPORT_PRINT_AUDIT.json`, `EVOLUTION_100_GPU_CHT_RESULTS.json`, `DUST_FILTER_40PPI_AUDIT.json`, `STACKING_THERMAL_SIM.json`)
