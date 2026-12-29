# 12U 10-Inch Rack System — Bill of Materials (BOM)

Complete non-GB10 parts list for building the 12U DeskPi RackMate T2 cooling rack around `4×` NVIDIA GB10 systems (*DGX Spark FE, ASUS Ascent GX10, Dell Pro Max GB10, Lenovo ThinkStation PGX, Acer Veriton GN100, MSI EdgeXpert, or HP ZGX Nano*).

---

## 1. Rack Frame & Coordination Hardware

| Qty | Item / Model | Rack Position & Role | Est. Cost | Notes |
| :---: | :--- | :--- | :---: | :--- |
| `1×` | DeskPi RackMate T2 (`DP-0048`), 10-inch 12U rack | Main aluminum frame + stock clear acrylic side panels | `$140` | `212 mm` internal rail width (`10.6–13.0 mm` shroud clearance) |
| `1×` | Minisforum MS-A2 | U1–U2 coordination host (orchestration, storage, 10GbE SFP+) | `$900–$1,100` | Fits `MSA2_Airflow_Case_Body_x1.stl` |
| `1×` | TP-Link TL-SG108 *(or `158 × 101 × 25 mm` 8-port equivalent, e.g. TL-SG108-M2)* | U3 management switch (mounted rear-facing) | `$20–$75` | Ports face rear to keep front airflow plane clear |

---

## 2. Fans, PWM Control & Optional Dust Filtration

| Qty | Item / Spec | Role | Est. Cost | Notes |
| :---: | :--- | :--- | :---: | :--- |
| `10×` | ARCTIC P8 PWM PST Black (`80 × 80 × 25 mm`, `200–3,000 RPM`) | `2×` intake fans per bay (`4×` GB10 + `1×` MS-A2) | `$70` *(2× 5-packs)* | Built-in PST daisy-chain links each bay's left/right fan |
| `1×` | Noctua NA-FC1 4-pin PWM fan controller | U12 front manual PWM control | `$22` | Drops into `FAN_CONTROLLER_Noctua_NA-FC1_1U_RackMount_x1.stl` |
| `1×` | 1-to-5 4-pin PWM splitter hub + 12V SATA/USB-C power adapter | Connects all 5 bay fan pairs to NA-FC1 | `$10` | Route along rear of front-right rack post |
| *(Optional)* `1×` | `40 PPI` washable open-cell reticulated polyurethane foam sheet (`24.5" × 12" × 0.37"` / `9.4 mm`) | Cut-to-fit intake dust filter media | `$23` | One sheet yields `21+` behind-fan pads (`75 × 75 mm`, `10` needed) or `11+` front-cassette strips (`168 × 80 mm`, `5` needed) |

---

## 3. 3D-Printed Parts & Filament (`tower/stls/`)

All `13` STL files are in [`../stls/`](../stls/), **pre-oriented flat on `Z = 0` (`+Z` print up)**, and verified at `0.20 mm` layer resolution via Rust `dgx-ci` (`0` floating islands, `0` thin-air cantilevers, `<= 0.06 cm²` `> 48°`). Print in **ASA** (`Tg ≈ 100°C`, recommended) or **PETG-CF** (`Tg ≈ 80°C`) at `0.20 mm` layer height, `3` walls, `15–20%` gyroid infill, **supports disabled**. Do not use PLA (softens at `55–60°C`).

| STL File | Qty | Est. ASA Mass (`ea / total`) | Notes |
| :--- | :---: | :---: | :--- |
| [`GB10_Airflow_Case_Body_x4.stl`](../stls/GB10_Airflow_Case_Body_x4.stl) | `4×` | `539 g` / `2,154 g` | Pre-oriented flat on `Z = 0` (`199 × 88 × 208 mm`, `0.04 cm²` `> 48°`) |
| [`MSA2_Airflow_Case_Body_x1.stl`](../stls/MSA2_Airflow_Case_Body_x1.stl) | `1×` | `549 g` / `549 g` | Pre-oriented flat on `Z = 0` (`201 × 88 × 216 mm`, `0.06 cm²` `> 48°`) |
| [`SHARED_Front_Fan_LockPlate_LinearSlots_x5.stl`](../stls/SHARED_Front_Fan_LockPlate_LinearSlots_x5.stl) | `5×` | `78 g` / `390 g` | Standard unfiltered front plate (`0.00 cm²` `> 48°`, `254 mm` wide) |
| [`GB10_Airflow_Case_Rear_LockBar_x4.stl`](../stls/GB10_Airflow_Case_Rear_LockBar_x4.stl) | `4×` | `9.6 g` / `38 g` | Rear retention truss (`0.00 cm²` `> 48°`) |
| [`MSA2_Airflow_Case_Rear_LockBar_x1.stl`](../stls/MSA2_Airflow_Case_Rear_LockBar_x1.stl) | `1×` | `17.7 g` / `18 g` | Companion MS-A2 rear retention truss (`0.00 cm²` `> 48°`) |
| [`ROUTER_TL-SG108_1U_RackMount_x1.stl`](../stls/ROUTER_TL-SG108_1U_RackMount_x1.stl) | `1×` | `148 g` / `148 g` | U3 switch mount (`0.00 cm²` `> 48°`, `254 mm` wide) |
| [`FAN_CONTROLLER_Noctua_NA-FC1_1U_RackMount_x1.stl`](../stls/FAN_CONTROLLER_Noctua_NA-FC1_1U_RackMount_x1.stl) | `1×` | `59 g` / `59 g` | U12 controller mount + retention clip (`0.00 cm²` `> 48°`, `254 mm` wide) |
| *(Optional)* [`OPTIONAL_Front_Plate_BehindFan_Base_x5.stl`](../stls/OPTIONAL_Front_Plate_BehindFan_Base_x5.stl) + [`Collar_x5.stl`](../stls/OPTIONAL_Front_Plate_BehindFan_Collar_x5.stl) | `5×` pair | `50 g + 65 g` / `572 g` | 2-piece zero-support behind-fan filter plate (`0.00 cm²` `> 48°`; clamped by existing 6 M4 bolts) |
| *(Optional)* [`OPTIONAL_BehindFan_40PPI_Foam_Cage_x10.stl`](../stls/OPTIONAL_BehindFan_40PPI_Foam_Cage_x10.stl) | `10×` | `8.2 g` / `82 g` | Rear foam retention cage (`2×` per bay, `0.00 cm²` `> 48°`) |
| *(Optional)* [`OPTIONAL_Front_Plate_FrontCassette_Filter_x5.stl`](../stls/OPTIONAL_Front_Plate_FrontCassette_Filter_x5.stl) | `5×` | `59 g` / `296 g` | Flat-printed bolt-on front slide-out cassette bezel (`0.00 cm²` `> 48°`; bolts directly onto standard front plate) |
| *(Optional)* [`OPTIONAL_SHARED_Rear_Rail_Bracket_Left.stl`](../stls/OPTIONAL_SHARED_Rear_Rail_Bracket_Left.stl) / [`Right.stl`](../stls/OPTIONAL_SHARED_Rear_Rail_Bracket_Right.stl) | `5× L + 5× R` | `15.3 g` / `153 g` | Optional 4-post rear rail support for transport (`0.00 cm²` `> 48°`) |

- **Base 12U filament requirement:** `~3.36 kg` ASA (`4×` 1 kg spools, `~$80`).
- **With optional dust filters:** `~3.62 kg` ASA (behind-fan 2-piece kit) or `~3.65 kg` ASA (bolt-on front-cassette bezels on standard plates).

---

## 4. Fasteners & Hardware (Black Oxide / Black Stainless)

| Qty | Fastener Spec | Where Used | Notes |
| :---: | :--- | :--- | :--- |
| `40×` | `M4 × 14 mm` socket head cap screws + `40×` M4 nuts | Mounts `10×` ARCTIC P8 fans (`4` per fan) to front plates | Standard `80 × 25 mm` fan flange mount |
| `30×` | `M4 × 12 mm` socket head cap screws | Fastens `5×` front plates to front shroud bulkheads (`6` per bay) | Direct-tap into ASA or use heat-set inserts below |
| `10×` | `M4 × 12 mm` knurled thumbscrews | Fastens `5×` rear lock bars (`2` per bay) | Allows tool-free node removal |
| `46×` | `#10-32` rack screws | Mounts `5×` 2U bays (`8` each) + U3 switch (`6`) + U12 controller (`6`) | Check included hardware pack in DeskPi T2 box |
| *(Optional)* `40×` | `M4 × 6 mm × Ø6 mm` brass heat-set inserts | Front bulkheads (`30×`) + rear lock-bar bosses (`10×`) | Recommended if swapping nodes frequently |
| *(Optional)* `40×` | `M4 × 10 mm` screws | Mounts `10×` optional behind-fan foam cages to rear fan holes | Only needed for behind-fan filter option |
| *(Optional)* `20×` | `M4 × 12 mm` screws + `20×` M4 inserts + `20×` `#10-32` screws | Optional rear rack rail brackets | Only needed for 4-post transport mounting |

---

## 5. Internal Networking & Power Cabling

| Qty | Cable Spec | Purpose | Notes |
| :---: | :--- | :--- | :--- |
| `5×` | Slim Cat6A patch cables (`0.3–0.5 m`) | Management Ethernet (`4×` GB10 + `1×` MS-A2 to U3 switch) | Short lengths prevent rear airflow obstruction |
| `4–6×` | QSFP28 / ConnectX-7 passive copper DACs (`0.3–0.5 m`) + SFP+ DACs | High-speed cluster interconnect fabric | Tight passive DAC loops fit cleanly in rear chases |
| `1×` | Compact 6-outlet surge strip / PDU + hook-and-loop ties | Consolidates `4×` GB10 + `1×` MS-A2 + switch power adapters | Route down rear-left corner rail |

---

## Estimated Cooling & Enclosure Cost Summary (Excluding Compute Nodes & Cables)

| Scope | Estimated Cost |
| :--- | :---: |
| Rack + Fans + Controller + Filament + Fasteners (without filters) | `~$325–$360` |
| Cooling kit only (if you already own DeskPi RackMate T2) | `~$185–$220` |
| Optional `40 PPI` dust filter foam sheet | `+$23` |
