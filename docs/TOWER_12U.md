# 12U 10-Inch Rack System (`dgx_tower/`)

> [← Back to README](../README.md) · [Desktop Stack](DESKTOP_STACK.md) · [12U Rack](TOWER_12U.md) · [Thermals & OEM](THERMALS_AND_OEM.md) · [Gallery & Media](GALLERY_AND_MEDIA.md) · [Architecture & CI](ARCHITECTURE_AND_CI.md) · [Changelog](CHANGELOG.md)

## 2. 12U 10-Inch Rack System (`dgx_tower/`, `40.40 L` · `750 W`)

Full 12U RackMate T2 architectural spreads (`CAT_13`–`CAT_16`) are unified directly inside the repo-root **[16-Page Monograph Catalog (`catalog/`)](../catalog/CAT_13_tower_12u_architecture.jpg)** and **[12-Slide Instagram Carousel (`catalog/instagram/`)](../catalog/instagram/IG_10_tower_12u_rack.jpg)** with identical verified Liters (`40.40 L` vs `19.98 L` Desktop Flagship), thermal (`60.3°C` bare / `64.0°C` +40 PPI GB10; `61.8°C` / `65.9°C` MS-A2), acoustic (`26.5` / `28.1 dBA`), and ASA dead-fan (`67.5°C` wall) telemetry.

| 12U Architecture (`40.40 L`) & Thermals (`CAT_13`–`CAT_14`) | 100% M4, MS-A2 NIC Dock & Master Spec (`CAT_15`–`CAT_16`) |
| :---: | :---: |
| <a href="../catalog/CAT_13_tower_12u_architecture.jpg"><img src="../catalog/CAT_13_tower_12u_architecture.jpg" alt="12U DGX Tower Architecture & 40.40 L Engineering Spec" width="100%"></a> | <a href="../catalog/CAT_14_tower_12u_thermals_vs_stack.jpg"><img src="../catalog/CAT_14_tower_12u_thermals_vs_stack.jpg" alt="12U Tower Thermals vs Desktop Flagships" width="100%"></a> |
| <a href="../catalog/CAT_15_tower_12u_m4_msa2_filters.jpg"><img src="../catalog/CAT_15_tower_12u_m4_msa2_filters.jpg" alt="12U Tower 100% M4, MS-A2 NIC Dock & Dual 40 PPI Filters" width="100%"></a> | <a href="../catalog/CAT_16_full_ecosystem_master_spec.jpg"><img src="../catalog/CAT_16_full_ecosystem_master_spec.jpg" alt="12U Tower Rear Cabling & Complete 9-Row Master Ecosystem Spec" width="100%"></a> |

### Technical Flyaround & 3D Thermal Video (`1080p @ 24fps`, `40s`)

https://github.com/JeremiahR/dgxtower/raw/main/dgx_tower/media/videos/dgxtower_launch_1080p.mp4

- [12U Tower technical flyaround & 3D thermal flow (`dgx_tower/media/videos/dgxtower_launch_1080p.mp4`)](https://github.com/JeremiahR/dgxtower/raw/main/dgx_tower/media/videos/dgxtower_launch_1080p.mp4)
- [3-column 750 W thermal soak video (`dgx_tower/media/videos/06_VIDEO_SATURATION_THERMAL_SOAK_1080p.mp4`)](https://github.com/JeremiahR/dgxtower/raw/main/dgx_tower/media/videos/06_VIDEO_SATURATION_THERMAL_SOAK_1080p.mp4)
- [Parts list / 100% M4 BOM (`dgx_tower/docs/PARTS_LIST_BOM.md`)](../dgx_tower/docs/PARTS_LIST_BOM.md)
- [Engineering report (`dgx_tower/docs/ENGINEERING_REPORT.md`)](../dgx_tower/docs/ENGINEERING_REPORT.md)

<p align="center">
  <img src="../dgx_tower/media/renders/sci_01_tower_printbed_overhang_proof.jpg" alt="12U Rack Tower Calibrated 250x250mm Print-Bed Overhang Proof" width="100%">
</p>

### Live Rust `dgx-ci` `750.1 W` Thermal & Acoustic Performance (`10× ARCTIC P8 @ 75% PWM`)

| Configuration | Bare CFM / Die | `+40 PPI` CFM / Die | `50%` Dust Die | Rust CI `10×` Noise (`1.0 m`) |
| :--- | :---: | :---: | :---: | :---: |
| Bare shelves (no fans) | `85.0°C` *(throttles @ 24m)* | — | Throttles | Passive |
| Open front fan trays (no shrouds) | `85.0°C` *(throttles @ 52m)* | — | Throttles | `27.7 dBA` |
| **v2.3 `12U GB10` Shroud (`×4`)** | `30.0` / **`60.32°C`** (`-1.39`) | `22.9` / **`63.98°C`** (`-2.17`) | **`66.14°C`** (`-2.56`) | **`26.53 dBA`** (`28.13` +40P, `10×` total!) |
| **v2.3 `12U MS-A2` Shroud (`×1`)** | `31.1` / **`61.76°C`** (`-1.78`) | `23.4` / **`65.85°C`** (`-2.71`) | **`68.24°C`** (`-3.15`) | `19.31 dBA` bay (`20.90` +40P) |

<p align="center">
  <img src="../dgx_tower/media/figures/fig1_tower_saturation_and_filter_pq.png" alt="12U Rack 750.1 W Saturation Soak and v2.3 40 PPI Filter P-Q Trade-Off" width="100%">
</p>

### 12U Penthouse SLR Plates (`dgx_tower/media/renders/T01..T08`)

| Front 12U Hero (`T01`) | Full-Cabled Rear (`T03`, 0 Clips) | MS-A2 + PCIe NIC Slide-Out (`T04`) | Dual `40 PPI` Filters (`T06`) |
| :---: | :---: | :---: | :---: |
| <a href="../dgx_tower/media/renders/T01_tower_hero_front_34_slr.jpg"><img src="../dgx_tower/media/renders/T01_tower_hero_front_34_slr.jpg" alt="12U Tower Front 3/4 Hero SLR" width="100%"></a> | <a href="../dgx_tower/media/renders/T03_tower_rear_full_cabled_slr.jpg"><img src="../dgx_tower/media/renders/T03_tower_rear_full_cabled_slr.jpg" alt="12U Tower Full-Cabled Rear SLR" width="100%"></a> | <a href="../dgx_tower/media/renders/T04_tower_msa2_nic_slideout_slr.jpg"><img src="../dgx_tower/media/renders/T04_tower_msa2_nic_slideout_slr.jpg" alt="12U Tower MS-A2 + PCIe NIC Slide-Out SLR" width="100%"></a> | <a href="../dgx_tower/media/renders/T06_tower_40ppi_filters_compare_slr.jpg"><img src="../dgx_tower/media/renders/T06_tower_40ppi_filters_compare_slr.jpg" alt="12U Tower Side-by-Side 40 PPI Filters SLR" width="100%"></a> |

### 12U Rack STLs (`dgx_tower/stls/`, `13 / 13` Pre-Oriented, 100% M4 & Zero-Support CI-Verified, `~2.53 kg` Base ASA)

| STL File | Qty | Build-Plate Orientation (`Z = 0`, `+Z` Up) | Notes |
| :--- | :---: | :--- | :--- |
| [`dgx_tower/stls/GB10_Airflow_Case_Body.stl`](../dgx_tower/stls/GB10_Airflow_Case_Body.stl) | `×4` | Front face flat on bed | `199 × 88 × 210 mm`; `0.03 cm²` `> 48°`; pure circular M4 bores, mirrored floor + coffered ceiling relief, 14× captive M4 nut slots, shared `Z=78.5 mm` rear bosses |
| [`dgx_tower/stls/GB10_Airflow_Case_Rear_LockBar.stl`](../dgx_tower/stls/GB10_Airflow_Case_Rear_LockBar.stl) | `×4` | Bottom chin flat on bed | `0.00 cm²` `> 48°`; `M4 × 20 mm` captive lockbar (`+1.91 mm` nut exit protrusion) |
| [`dgx_tower/stls/MSA2_Airflow_Case_Body.stl`](../dgx_tower/stls/MSA2_Airflow_Case_Body.stl) | `×1` | Front face flat on bed | `205 × 88 × 216 mm`; `0.06 cm²` `> 48°`; `52.0 mm` bay clears MS-A2 + feet + low-profile PCIe x16 NIC, pure circular M4 bores, mirrored floor/ceiling relief |
| [`dgx_tower/stls/MSA2_Airflow_Case_Rear_LockBar.stl`](../dgx_tower/stls/MSA2_Airflow_Case_Rear_LockBar.stl) | `×1` | Bottom chin flat on bed | `0.00 cm²` `> 48°`; `184 × 49 mm` unobstructed rear I/O + 19V DC-IN + PCIe NIC window (`M4 × 20 mm`) |
| [`dgx_tower/stls/SHARED_Front_Fan_LockPlate_LinearSlots.stl`](../dgx_tower/stls/SHARED_Front_Fan_LockPlate_LinearSlots.stl) | `×5` | Outer louver face flat on bed | `0.00 cm²` `> 48°`; `80%` open louvers + revolved `cosh` catenary bellmouth (`254 mm` EIA width) |
| [`dgx_tower/stls/ROUTER_TL-SG108_1U_RackMount.stl`](../dgx_tower/stls/ROUTER_TL-SG108_1U_RackMount.stl) | `×1` | Front faceplate flat on bed | `0.00 cm²` `> 48°`; 1U TL-SG108 mount w/ `30.5 mm` front DC-plug bay, side cord exit portals & open rear `8× RJ45` |
| [`dgx_tower/stls/FAN_CONTROLLER_Noctua_NA-FC1_1U_RackMount.stl`](../dgx_tower/stls/FAN_CONTROLLER_Noctua_NA-FC1_1U_RackMount.stl) | `×1` | Front faceplate flat on bed | `0.00 cm²` `> 48°`; 1U mount + retention clip for Noctua NA-FC1 (`254 mm` EIA width) |
| [`dgx_tower/stls/OPTIONAL_Front_Plate_BehindFan_Base.stl`](../dgx_tower/stls/OPTIONAL_Front_Plate_BehindFan_Base.stl) + [`Collar.stl`](../dgx_tower/stls/OPTIONAL_Front_Plate_BehindFan_Collar.stl) | *Opt* | Both halves flat on bed | `0.00 cm²` `> 48°`; 2-piece behind-fan `40 PPI` filter plate w/ catenary bellmouth |
| [`dgx_tower/stls/OPTIONAL_BehindFan_40PPI_Foam_Cage.stl`](../dgx_tower/stls/OPTIONAL_BehindFan_40PPI_Foam_Cage.stl) | *Opt* | Rear grid flat on bed | `0.00 cm²` `> 48°`; foam retention cage (`×2` per bay, `75×75×9.4 mm` pad) |
| [`dgx_tower/stls/OPTIONAL_Front_Plate_FrontCassette_Filter.stl`](../dgx_tower/stls/OPTIONAL_Front_Plate_FrontCassette_Filter.stl) | *Opt* | Outer louver face flat on bed | `0.00 cm²` `> 48°`; bolt-on front slide-out `40 PPI` cassette bezel w/ catenary bellmouth (`5× M4×30 SHCS`) |
| [`dgx_tower/stls/OPTIONAL_SHARED_Rear_Rail_Bracket_Left.stl`](../dgx_tower/stls/OPTIONAL_SHARED_Rear_Rail_Bracket_Left.stl) / [`Right.stl`](../dgx_tower/stls/OPTIONAL_SHARED_Rear_Rail_Bracket_Right.stl) | *Opt* | Arm flat on bed | `0.00 cm²` `> 48°`; identical Left/Right M4 brackets fitting BOTH `GB10` and `MS-A2` bodies (`Y = 214 / 240 / 264 mm` RackMate T2 rear posts) |

---
