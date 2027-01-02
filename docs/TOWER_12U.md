# 12U 10-Inch Rack System (`dgx_tower/`)

> [← Home](../README.md) · [Desktop Stack](DESKTOP_STACK.md) · [12U Rack](TOWER_12U.md) · [Thermals & OEM](THERMALS_AND_OEM.md) · [Learnings](ENGINEERING_LEARNINGS.md) · [Gallery](GALLERY_AND_MEDIA.md) · [Architecture & CI](ARCHITECTURE_AND_CI.md) · [Changelog](CHANGELOG.md)

**What we built:** A `40.4 L`, `750 W` 10-inch rack enclosure built for the **DeskPi RackMate T2 (`DP-0048`)**. It stacks `4×` NVIDIA DGX Sparks, `1×` Minisforum MS-A2 (with room for a low-profile PCIe x16 NIC), `1×` TP-Link `TL-SG108` switch, and `1×` Noctua `NA-FC1` fan controller — cooled by `10× ARCTIC P8` fans with **100% M4 fasteners** (zero M3 screws, zero heat-set inserts) and **zero print supports**.

**Jump to:** [How to Print It](#how-to-print-it-zero-supports) · [Step-by-Step Build](#step-by-step-assembly) · [Hardware BOM](../dgx_tower/docs/PARTS_LIST_BOM.md) · [All 13 STL Files](#all-13-stl-files) · [Simulated Thermals](#simulated-750-w-thermal--acoustic-performance) · [Engineering Report](../dgx_tower/docs/ENGINEERING_REPORT.md)

<p align="center">
  <img src="../dgx_tower/media/renders/T01_tower_hero_front_34_slr.jpg" alt="12U 10-Inch Rack Hero Render" width="72%">
</p>

---

## How to Print It (Zero Supports)

All **13 STLs** in [`dgx_tower/stls/`](../dgx_tower/stls/) ship pre-oriented flat on `Z = 0` and pass the Rust `dgx-ci` `0.20 mm` zero-support gate (`0` floating islands, `0` cantilevers).

- **Total filament (base kit):** `~2.53 kg` **ASA** (recommended) or **PETG**. Do not use PLA.
- **Slicer settings:** `0.20 mm` layer height · `3` walls · `20%` gyroid infill · **Supports OFF** · optional `5 mm` outer brim on the 5 chassis bodies.
- **Core print counts:** `4×` GB10 Body + `4×` GB10 Rear LockBar + `1×` MS-A2 Body + `1×` MS-A2 Rear LockBar + `5×` Shared Front Fan LockPlates + `1×` TL-SG108 1U Mount + `1×` NA-FC1 1U Mount.
- **Optional add-ons:** Choose either the front slide-out `40 PPI` filter cassette OR the 2-piece behind-fan filter plate, plus optional Left/Right 4-post rear rail brackets (`Y = 214 / 240 / 264 mm` RackMate T2 posts).

---

## Step-by-Step Assembly

Complete bolt lengths, nut counts, and fan/rack shopping list: [**12U Rack Parts List & BOM →**](../dgx_tower/docs/PARTS_LIST_BOM.md)

1. **Load captive M4 nuts:** Press standard M4 hex nuts into the side/front/rear pockets of each body (`14×` per body). Zero M3 screws or heat-set inserts anywhere.
2. **Bolt front fans & lockplates:** Mount `2× ARCTIC P8` fans (`10×` total) behind each `SHARED_Front_Fan_LockPlate_LinearSlots` (or optional filter plate) using M4 bolts.
3. **Slide in compute & lock the rear:** Slide each DGX Spark (or MS-A2 + low-profile PCIe NIC) into its shroud and secure the Rear LockBar with `M4 × 20 mm` bolts.
4. **Mount 1U switch & fan controller:** Snap the `TL-SG108` switch and `Noctua NA-FC1` into their 1U faceplates (use a 10-way PWM hub to drive all `10× P8` fans from the single NA-FC1 dial).
5. **Install into DeskPi RackMate T2:** Bolt front EIA ears into the 12U rails (plus optional shared Left/Right rear rail brackets for 4-post rigidity).

---

## All 13 STL Files (`dgx_tower/stls/`)

| STL File | Qty | Bed Face (`Z = 0`) | Purpose |
| :--- | :---: | :--- | :--- |
| [`GB10_Airflow_Case_Body.stl`](../dgx_tower/stls/GB10_Airflow_Case_Body.stl) | `×4` | Front face | `199 × 88 × 210 mm` GB10 shroud (`14×` captive M4 nut slots) |
| [`GB10_Airflow_Case_Rear_LockBar.stl`](../dgx_tower/stls/GB10_Airflow_Case_Rear_LockBar.stl) | `×4` | Bottom chin | Captive rear retainer (`M4 × 20 mm`) |
| [`MSA2_Airflow_Case_Body.stl`](../dgx_tower/stls/MSA2_Airflow_Case_Body.stl) | `×1` | Front face | `205 × 88 × 216 mm` shroud clearing MS-A2 + low-profile PCIe x16 NIC |
| [`MSA2_Airflow_Case_Rear_LockBar.stl`](../dgx_tower/stls/MSA2_Airflow_Case_Rear_LockBar.stl) | `×1` | Bottom chin | Open `184 × 49 mm` I/O, 19V DC-IN & PCIe NIC window |
| [`SHARED_Front_Fan_LockPlate_LinearSlots.stl`](../dgx_tower/stls/SHARED_Front_Fan_LockPlate_LinearSlots.stl) | `×5` | Outer louvers | `254 mm` EIA front fan faceplate w/ revolved `cosh` bellmouth |
| [`ROUTER_TL-SG108_1U_RackMount.stl`](../dgx_tower/stls/ROUTER_TL-SG108_1U_RackMount.stl) | `×1` | Front face | 1U rack mount for TP-Link TL-SG108 (`8× RJ45` rear open) |
| [`FAN_CONTROLLER_Noctua_NA-FC1_1U_RackMount.stl`](../dgx_tower/stls/FAN_CONTROLLER_Noctua_NA-FC1_1U_RackMount.stl) | `×1` | Front face | 1U rack mount + retention clip for Noctua NA-FC1 |
| [`OPTIONAL_Front_Plate_FrontCassette_Filter.stl`](../dgx_tower/stls/OPTIONAL_Front_Plate_FrontCassette_Filter.stl) | *Opt* | Outer louvers | Bolt-on front slide-out `40 PPI` filter cassette (`5× M4×30`) |
| [`OPTIONAL_Front_Plate_BehindFan_Base.stl`](../dgx_tower/stls/OPTIONAL_Front_Plate_BehindFan_Base.stl) + [`Collar.stl`](../dgx_tower/stls/OPTIONAL_Front_Plate_BehindFan_Collar.stl) | *Opt* | Flat on bed | 2-piece behind-fan `40 PPI` filter plate |
| [`OPTIONAL_BehindFan_40PPI_Foam_Cage.stl`](../dgx_tower/stls/OPTIONAL_BehindFan_40PPI_Foam_Cage.stl) | *Opt* | Rear grid | Foam retention cage (`×2` per bay, `75 × 75 × 9.4 mm` pad) |
| [`OPTIONAL_SHARED_Rear_Rail_Bracket_Left.stl`](../dgx_tower/stls/OPTIONAL_SHARED_Rear_Rail_Bracket_Left.stl) / [`Right.stl`](../dgx_tower/stls/OPTIONAL_SHARED_Rear_Rail_Bracket_Right.stl) | *Opt* | Arm flat | Shared 4-post rear brackets fitting both GB10 & MS-A2 bodies |

---

## Simulated `750 W` Thermal & Acoustic Performance

Simulated at `24°C` ambient (`10× ARCTIC P8 @ 75% PWM`, `750.1 W` continuous load — see [`METHODOLOGY.md`](../METHODOLOGY.md)):

| Module | Bare CFM / Die | `+40 PPI` Filter CFM / Die | `50%` Dust Die | Simulated Noise (`1.0 m`) |
| :--- | :---: | :---: | :---: | :---: |
| **12U GB10 Shroud (`×4`)** | `30.0` / **`60.3°C`** | `22.9` / **`64.0°C`** | **`66.1°C`** | **`26.5 dBA`** (`28.1` +Filter, all `10×` fans) |
| **12U MS-A2 Shroud (`×1`)** | `31.1` / **`61.8°C`** | `23.4` / **`65.9°C`** | **`68.2°C`** | `19.3 dBA` single bay |

<details>
<summary><strong>View 12U Rack Renders, Soak Chart & Flyaround Video</strong></summary>

| Rear Cabled (`T03`) | MS-A2 + PCIe NIC Slide-Out (`T04`) | Dual `40 PPI` Filters (`T06`) |
| :---: | :---: | :---: |
| <a href="../dgx_tower/media/renders/T03_tower_rear_full_cabled_slr.jpg"><img src="../dgx_tower/media/renders/T03_tower_rear_full_cabled_slr.jpg" alt="12U Rear Cabled" width="100%"></a> | <a href="../dgx_tower/media/renders/T04_tower_msa2_nic_slideout_slr.jpg"><img src="../dgx_tower/media/renders/T04_tower_msa2_nic_slideout_slr.jpg" alt="12U MS-A2 Slide-Out" width="100%"></a> | <a href="../dgx_tower/media/renders/T06_tower_40ppi_filters_compare_slr.jpg"><img src="../dgx_tower/media/renders/T06_tower_40ppi_filters_compare_slr.jpg" alt="12U Filter Options" width="100%"></a> |

- **Thermal Soak & Filter P-Q Curve:** [`fig1_tower_saturation_and_filter_pq.png`](../dgx_tower/media/figures/fig1_tower_saturation_and_filter_pq.png)
- **1080p Launch & Flyaround Video:** [`dgxtower_launch_1080p.mp4`](../dgx_tower/media/videos/dgxtower_launch_1080p.mp4)
- **1080p Thermal Soak Video:** [`06_VIDEO_SATURATION_THERMAL_SOAK_1080p.mp4`](../dgx_tower/media/videos/06_VIDEO_SATURATION_THERMAL_SOAK_1080p.mp4)

</details>
