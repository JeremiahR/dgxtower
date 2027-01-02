# 12U 10-Inch Rack Build Guide (`dgx_tower/`)

> [← Home](../README.md) · [Desk Mount Chooser](DESKTOP_STACK.md) · [12U Rack](TOWER_12U.md) · [12U Rack BOM](../dgx_tower/docs/PARTS_LIST_BOM.md) · [Thermals & OEM](THERMALS_AND_OEM.md) · [Learnings](ENGINEERING_LEARNINGS.md)

**Problem solved:** *"I want to rack mount `4×` NVIDIA DGX Sparks + `1×` Minisforum MS-A2 (with a low-profile PCIe x16 NIC) + an 8-port switch + fan controller inside a 10-inch DeskPi RackMate T2."*

<p align="center">
  <img src="../dgx_tower/media/renders/T01_tower_hero_front_34_slr.jpg" alt="12U 10-Inch Rack Hero Render" width="72%">
</p>

## Trade-Offs vs. Desk Mount

- **Why pick the 12U Rack:** Lowest die temperatures under full `750 W` load (`60.3°C` bare / `64.0°C` +filter), fits an `MS-A2` with a full low-profile **PCIe x16 NIC** installed, and lets you pull any single Spark or the MS-A2 out the back without unstacking other bays.
- **Trade-offs:** Requires buying a **DeskPi RackMate T2 (`DP-0048`)** (`~$140`) + `10× ARCTIC P8` fans (`~$70`) + `~2.53 kg` ASA filament (`3` spools). If you want a simpler, rack-free setup on your desk, open the [**Desk Mount Chooser →**](DESKTOP_STACK.md).

**Jump to:** [1. Download STLs](#1-download-the-stls-13-files-in-dgxtowerstls) · [2. Print Settings](#2-print-settings-zero-supports) · [3. Hardware Quick List](#3-hardware-quick-list) · [4. Step-by-Step Build](#4-step-by-step-build-instructions) · [5. Thermals](#5-simulated-750-w-thermal--acoustic-performance)

---

## 1. Download the STLs (`13` Files in `dgx_tower/stls/`)

All `13` STLs ship pre-oriented flat on `Z = 0` (`0` floating islands, `0` cantilevers). Print the **7 core files** first; add optional filters or 4-post rear brackets if desired.

| STL File | Qty | Filament (`ASA`) | Role |
| :--- | :---: | :---: | :--- |
| [`GB10_Airflow_Case_Body.stl`](../dgx_tower/stls/GB10_Airflow_Case_Body.stl) | `×4` | `383.7 g` ea | `199 × 88 × 210 mm` GB10 shroud (`14×` captive M4 nut pockets) |
| [`GB10_Airflow_Case_Rear_LockBar.stl`](../dgx_tower/stls/GB10_Airflow_Case_Rear_LockBar.stl) | `×4` | `10.9 g` ea | Captive rear retainer (`M4 × 20 mm` thumbscrews or SHCS) |
| [`MSA2_Airflow_Case_Body.stl`](../dgx_tower/stls/MSA2_Airflow_Case_Body.stl) | `×1` | `411.9 g` | `205 × 88 × 216 mm` shroud clearing MS-A2 + low-profile PCIe x16 NIC |
| [`MSA2_Airflow_Case_Rear_LockBar.stl`](../dgx_tower/stls/MSA2_Airflow_Case_Rear_LockBar.stl) | `×1` | `17.9 g` | Open `184 × 49 mm` rear I/O, 19V DC-IN & PCIe NIC window |
| [`SHARED_Front_Fan_LockPlate_LinearSlots.stl`](../dgx_tower/stls/SHARED_Front_Fan_LockPlate_LinearSlots.stl) | `×5` | `66.9 g` ea | `254 mm` 10" EIA front fan faceplate w/ `cosh` bellmouth |
| [`ROUTER_TL-SG108_1U_RackMount.stl`](../dgx_tower/stls/ROUTER_TL-SG108_1U_RackMount.stl) | `×1` | `135.2 g` | U3 1U rack mount for TP-Link TL-SG108 (`8× RJ45` rear open) |
| [`FAN_CONTROLLER_Noctua_NA-FC1_1U_RackMount.stl`](../dgx_tower/stls/FAN_CONTROLLER_Noctua_NA-FC1_1U_RackMount.stl) | `×1` | `50.9 g` | U12 1U rack mount + drop-in clip for Noctua NA-FC1 |
| [`OPTIONAL_Front_Plate_FrontCassette_Filter.stl`](../dgx_tower/stls/OPTIONAL_Front_Plate_FrontCassette_Filter.stl) | *Opt `×5`* | `57.5 g` ea | Bolt-on front slide-out `40 PPI` filter cassette (`5× M4×30`) |
| [`OPTIONAL_Front_Plate_BehindFan_Base.stl`](../dgx_tower/stls/OPTIONAL_Front_Plate_BehindFan_Base.stl) + [`Collar.stl`](../dgx_tower/stls/OPTIONAL_Front_Plate_BehindFan_Collar.stl) | *Opt `×5`* | `97.2 g` pair | 2-piece behind-fan `40 PPI` filter plate (replaces standard plate) |
| [`OPTIONAL_BehindFan_40PPI_Foam_Cage.stl`](../dgx_tower/stls/OPTIONAL_BehindFan_40PPI_Foam_Cage.stl) | *Opt `×10`* | `9.4 g` ea | Rear `40 PPI` foam retention cage (`2×` per bay, `75 × 75 × 9.4 mm` pad) |
| [`OPTIONAL_SHARED_Rear_Rail_Bracket_Left.stl`](../dgx_tower/stls/OPTIONAL_SHARED_Rear_Rail_Bracket_Left.stl) / [`Right.stl`](../dgx_tower/stls/OPTIONAL_SHARED_Rear_Rail_Bracket_Right.stl) | *Opt `×5` pr* | `13.1 g` ea | Shared 4-post rear rail brackets (`Y = 214–264 mm` T2 posts) |

---

## 2. Print Settings (Zero Supports)

- **Build plate:** Fits a standard `250 × 250 × 250 mm` bed (`254 mm` EIA plates rotate diagonally if needed on a `250 mm` plate, or print straight on `>= 256 mm` plates like Bambu X1/P1). **Do not flip off `Z = 0`.**
- **Material:** **ASA** (recommended, `Tg ≈ 100°C`) or **PETG / PETG-CF** (`Tg ≈ 80°C`). **No PLA.**
- **Slicer baseline:** `0.20 mm` layer height · `3` walls (`1.26 mm`) · `18–20%` gyroid infill · **Supports OFF** · optional `5 mm` outer brim on the 5 chassis bodies.
- **Total filament (base kit):** `~2.53 kg` real ASA (`3× 1 kg` spools).

---

## 3. Hardware Quick List

Complete part numbers and optional upgrade fasteners live in [**12U Rack Parts List & BOM →**](../dgx_tower/docs/PARTS_LIST_BOM.md).

- **Rack & network:** `1× DeskPi RackMate T2 (DP-0048)` · `1× TP-Link TL-SG108` (or `158 × 101 × 25 mm` 8-port equivalent)
- **Cooling:** `10× ARCTIC P8 PWM PST` (`2×` 5-packs) · `1× Noctua NA-FC1` · `1×` 1-to-5 4-pin PWM splitter hub + `12V` power adapter
- **Fasteners (100% M4 — zero M3, zero heat-set inserts):**
  - `40× M4 × 14 mm` SHCS (fans to front plates)
  - `30× M4 × 16 mm` SHCS (front plates to bodies)
  - `10× M4 × 20 mm` thumbscrews or SHCS (rear lockbars)
  - `80× ISO 4032 M4` steel hex nuts + `46× #10-32` rack screws (included with DeskPi T2)
- **Optional `40 PPI` filter foam:** `1×` sheet (`9.4 mm` thick) cut to `10×` behind-fan pads (`75 × 75 mm`) or `5×` front-cassette strips (`176 × 71 mm`).

---

## 4. Step-by-Step Build Instructions

1. **Seat captive M4 hex nuts:** Press steel M4 hex nuts into the front bulkhead (`6×` per bay) and rear lockbar (`2×` per bay) pockets of all 5 shroud bodies.
2. **Bolt fans & front plates:** Mount `2× ARCTIC P8` fans behind each `SHARED_Front_Fan_LockPlate_LinearSlots` (`40× M4 × 14 mm`), daisy-chain each pair via PST, and bolt each front plate to its body (`30× M4 × 16 mm`). Route fan cables through the internal Gothic arches and right-side clips.
3. **Slide in compute & lock the rear:** Slide all `4×` DGX Sparks and `1×` MS-A2 (with optional low-profile PCIe x16 NIC already installed) in from the rear, then secure each Rear LockBar (`10× M4 × 20 mm`).
4. **Prep 1U switch & fan dial:** Drop the `TL-SG108` switch and `Noctua NA-FC1` into their 1U mounts, and connect all `5` fan pairs to the `NA-FC1` via the 1-to-5 PWM hub.
5. **Mount in DeskPi RackMate T2:** Bolt the `5×` 2U bays, U3 switch, and U12 `NA-FC1` into the front rails (`#10-32` screws), plus optional Left/Right rear rail brackets for 4-post stiffness.

---

## 5. Simulated `750 W` Thermal & Acoustic Performance

Simulated at `24°C` ambient (`10× ARCTIC P8 @ 75% PWM`, `750.1 W` continuous load — see [`METHODOLOGY.md`](../METHODOLOGY.md) & [Engineering Report](../dgx_tower/docs/ENGINEERING_REPORT.md)):

| Module | Bare CFM / Die | `+40 PPI` Filter CFM / Die | `50%` Dust Die | Simulated Noise (`1.0 m`) |
| :--- | :---: | :---: | :---: | :---: |
| **12U GB10 Shroud (`×4`)** | `30.0` / **`60.3°C`** | `22.9` / **`64.0°C`** | **`66.1°C`** | **`26.5 dBA`** (`28.1` +Filter, all `10×` fans) |
| **12U MS-A2 Shroud (`×1`)** | `31.1` / **`61.8°C`** | `23.4` / **`65.9°C`** | **`68.2°C`** | `19.3 dBA` single bay |

<details>
<summary><strong>View 12U Rack Renders, Soak Chart & Flyaround Videos</strong></summary>

| Rear Cabled (`T03`) | MS-A2 + PCIe NIC Slide-Out (`T04`) | Dual `40 PPI` Filters (`T06`) |
| :---: | :---: | :---: |
| <a href="../dgx_tower/media/renders/T03_tower_rear_full_cabled_slr.jpg"><img src="../dgx_tower/media/renders/T03_tower_rear_full_cabled_slr.jpg" alt="12U Rear Cabled" width="100%"></a> | <a href="../dgx_tower/media/renders/T04_tower_msa2_nic_slideout_slr.jpg"><img src="../dgx_tower/media/renders/T04_tower_msa2_nic_slideout_slr.jpg" alt="12U MS-A2 Slide-Out" width="100%"></a> | <a href="../dgx_tower/media/renders/T06_tower_40ppi_filters_compare_slr.jpg"><img src="../dgx_tower/media/renders/T06_tower_40ppi_filters_compare_slr.jpg" alt="12U Filter Options" width="100%"></a> |

- **Thermal Soak & Filter P-Q Curve:** [`fig1_tower_saturation_and_filter_pq.png`](../dgx_tower/media/figures/fig1_tower_saturation_and_filter_pq.png)
- **1080p Launch & Flyaround Video:** [`dgxtower_launch_1080p.mp4`](../dgx_tower/media/videos/dgxtower_launch_1080p.mp4)
- **1080p Thermal Soak Video:** [`06_VIDEO_SATURATION_THERMAL_SOAK_1080p.mp4`](../dgx_tower/media/videos/06_VIDEO_SATURATION_THERMAL_SOAK_1080p.mp4)

</details>
