# 12U 10-Inch Rack System — Bill of Materials (BOM) (`v2.3 Aero Upgrade`)

> [← Home](../../README.md) · [Desktop Stack](../../docs/DESKTOP_STACK.md) · [12U Rack](../../docs/TOWER_12U.md) · [Thermals & OEM](../../docs/THERMALS_AND_OEM.md) · [Learnings](../../docs/ENGINEERING_LEARNINGS.md)


Complete non-GB10 parts list for building the 12U DeskPi RackMate T2 cooling rack around `4×` NVIDIA GB10 systems (*all 9 published OEM configurations in [`../../partner_models.json`](../../partner_models.json), up to `151 × 151 × 56.0 mm`*) plus `1×` Minisforum MS-A2 coordination host.

**v2.3 Industrial Aero Upgrades:** `80%` high-open-area IEC finger-safe louvers (`bar_t = 1.45 mm`, `pitch = 7.20 mm`) + revolved `16`-station true `cosh` catenary intake bellmouths (`42.5°→0.0°` G1 throat tangent, `0.00 cm²` overhang!) on all front intake plates, **Mirrored Raised Floor + Upward-Coffered `40°` Ceiling Relief** (`Big V + Little v + 3 Micro-Diamonds`, `40 mm` pitch) inside both `GB10_Airflow_Case_Body.stl` and `MSA2_Airflow_Case_Body.stl`, pure clean circular M4 bolt bores (zero teardrops!), smooth cubic-Bezier swept risers, `cosh` PWM cable arches (`37.1°→43.2°`), and a `16`-station curved Bezier nose-cone splitter on MS-A2.

**Fastener standard: 100% M4 everywhere** — **zero M3 screws, zero brass heat-set inserts, and zero direct self-tapping into plastic**. Every threaded shroud joint across both GB10 and MS-A2 bays uses standard drop-in captive steel **ISO 4032 M4 hex nuts (`7.0 mm` AF × `3.2 mm` thick)** seated inside zero-support pockets (`42°` gable-roofed side-entry slots on front bulkheads and rear lockbars; staggered open-top `+Y` drop-in slots on side rear-rail bracket bosses).

---

## 1. Rack Frame & Coordination Hardware

| Qty | Item / Model | Rack Position & Role | Est. Cost | Notes |
| :---: | :--- | :--- | :---: | :--- |
| `1×` | DeskPi RackMate T2 (`DP-0048`), 10-inch 12U rack | Main aluminum frame + stock clear acrylic side panels | `$140` | `212 mm` internal rail opening (`254 mm` 10" EIA faceplate width) |
| `1×` | Minisforum MS-A2 *(with optional low-profile PCIe x16 NIC)* | U1–U2 coordination host (orchestration, storage, 10/25GbE SFP+/SFP28) | `$900–$1,100` | Fits `MSA2_Airflow_Case_Body.stl` (`52.0 mm` internal bay clears `48 mm` chassis + `1.5 mm` rubber feet + installed low-profile PCIe NIC for full rear slide-in/slide-out servicing `Y = 42.5..380 mm`) |
| `1×` | TP-Link TL-SG108 *(or `158 × 101 × 25 mm` 8-port equivalent, e.g. TL-SG108-M2)* | U3 management switch (mounted rear-facing) | `$20–$75` | `30 mm` front DC barrel-plug service bay + dual side DC cord exit portals keep all 8× rear RJ45 ports and front airflow plane completely clear |

---

## 2. Fans, PWM Control & Optional Dust Filtration

| Qty | Item / Spec | Role | Est. Cost | Notes |
| :---: | :--- | :--- | :---: | :--- |
| `10×` | ARCTIC P8 PWM PST Black (`80 × 80 × 25 mm`, `200–3,000 RPM`) | `2×` intake fans per bay (`4×` GB10 + `1×` MS-A2) | `$70` *(2× 5-packs)* | Both GB10 & MS-A2 shrouds include smooth `32`-segment cubic-Bezier Gothic pass-through arches sized for the bulky ARCTIC P8 PST daisy-chain dongle (`12.5 × 9.5 mm`) through the center divider and right exit wall, plus `3×` right-side upward-swept PWM cable clips (`X <= 231.3 mm` inside T2 rails) |
| `1×` | Noctua NA-FC1 4-pin PWM fan controller | U12 front manual PWM control | `$22` | Tool-free drop-in clip inside `FAN_CONTROLLER_Noctua_NA-FC1_1U_RackMount.stl` |
| `1×` | 1-to-5 4-pin PWM splitter hub + 12V SATA/USB-C power adapter | Connects all 5 bay fan pairs to NA-FC1 | `$10` | Route down rear of front-right rack post |
| *(Optional)* `1×` | `40 PPI` washable open-cell reticulated polyurethane foam sheet (`24.5" × 12" × 0.37"` / `9.4 mm`) | Cut-to-fit intake dust filter media | `$23` | One sheet yields `21+` behind-fan pads (`75 × 75 × 9.4 mm`, `10` needed) or `11+` front-cassette strips (`176 × 71 × 9.4 mm`, `5` needed) |

---

## 3. 3D-Printed Parts & Filament (`dgx_tower/stls/`, `13 / 13` Zero-Support Rust `0.20 mm` CI-Verified)

All `13` STL files are in [`../stls/`](../stls/), **pre-oriented flat on `Z = 0` (`+Z` print up)**, and verified at `0.20 mm` layer resolution via Rust `dgx-ci` (`0` floating islands, `0` thin-air cantilevers, `11/13` strictly `0.00 cm²`, max `0.06 cm² > 48°`) and **103/103** 3D Boolean collision checks (`0.0000 mm³`). Print in **ASA** (`Tg ≈ 100°C`, recommended) or **PETG-CF** (`Tg ≈ 80°C`) at `0.20 mm` layer height, `3` walls (`1.26 mm`), `18%` gyroid infill, **supports disabled**. Masses below are **real measured 3-wall + 18%-infill ASA slicer grams**.

| STL File | Qty | Real ASA (`ea / total`, `3w+18%`) | Notes |
| :--- | :---: | :---: | :--- |
| [`GB10_Airflow_Case_Body.stl`](../stls/GB10_Airflow_Case_Body.stl) | `4×` | `383.7 g` / `1,535 g` | Pre-oriented flat on `Z = 0` (`199 × 88 × 210 mm`, `0.03 cm² > 48°`); clean industrial intake + smooth cubic-Bezier swept risers + pure circular `Ø4.5 mm` M4 bores + mirrored floor & upward-coffered `40°` ceiling relief |
| [`MSA2_Airflow_Case_Body.stl`](../stls/MSA2_Airflow_Case_Body.stl) | `1×` | `411.9 g` / `412 g` | Pre-oriented flat on `Z = 0` (`205 × 88 × 216 mm`, `0.06 cm² > 48°`); `52.0 mm` tall internal bay (`Z = 19.5–71.5 mm`) for MS-A2 + rubber feet + PCIe NIC slide-out; clean industrial intake + smooth Bezier risers + circular `Ø4.5 mm` M4 bores |
| [`SHARED_Front_Fan_LockPlate_LinearSlots.stl`](../stls/SHARED_Front_Fan_LockPlate_LinearSlots.stl) | `5×` | `66.9 g` / `335 g` | `v2.3` `80%` high-open-area IEC louvers (`1.45 mm` @ `7.20 mm`) + revolved `16`-station `cosh` catenary bellmouth (`254 × 88 × 6 mm`, `0.00 cm² > 48°`) |
| [`GB10_Airflow_Case_Rear_LockBar.stl`](../stls/GB10_Airflow_Case_Rear_LockBar.stl) | `4×` | `10.9 g` / `44 g` | Rear retention truss (`190 × 18 × 33 mm`, `0.00 cm² > 48°`); `2×` pure circular `Ø4.6 mm` M4 bores + zero rear I/O occlusion |
| [`MSA2_Airflow_Case_Rear_LockBar.stl`](../stls/MSA2_Airflow_Case_Rear_LockBar.stl) | `1×` | `17.9 g` / `18 g` | Companion MS-A2 rear retention truss (`199 × 35 × 42 mm`, `0.00 cm² > 48°`); `2×` pure circular `Ø4.6 mm` M4 bores + `184 × 49 mm` clear window for PCIe NIC, SFP28 & `19V` DC-IN |
| [`ROUTER_TL-SG108_1U_RackMount.stl`](../stls/ROUTER_TL-SG108_1U_RackMount.stl) | `1×` | `135.2 g` / `135 g` | U3 switch mount (`254 × 44 × 148 mm`, `0.00 cm² > 48°`); `30 mm` front DC plug bay + dual side DC cord exits |
| [`FAN_CONTROLLER_Noctua_NA-FC1_1U_RackMount.stl`](../stls/FAN_CONTROLLER_Noctua_NA-FC1_1U_RackMount.stl) | `1×` | `50.9 g` / `51 g` | U12 controller mount + tool-free drop-in clip (`254 × 92 × 26 mm`, `0.00 cm² > 48°`) |
| *(Optional)* [`OPTIONAL_Front_Plate_BehindFan_Base.stl`](../stls/OPTIONAL_Front_Plate_BehindFan_Base.stl) + [`Collar.stl`](../stls/OPTIONAL_Front_Plate_BehindFan_Collar.stl) | `5×` pair | `40.4 g + 56.8 g` / `486 g` | 2-piece zero-support behind-fan filter plate (`0.00 cm² > 48°`; `v2.3` `80%` louvers + revolved `cosh` catenary bellmouth; clamps with `6× M4 × 25 mm`) |
| *(Optional)* [`OPTIONAL_BehindFan_40PPI_Foam_Cage.stl`](../stls/OPTIONAL_BehindFan_40PPI_Foam_Cage.stl) | `10×` | `9.4 g` / `94 g` | Rear `40 PPI` foam retention cage (`80 × 80 × 10 mm`, `2×` per bay, `0.00 cm² > 48°`) |
| *(Optional)* [`OPTIONAL_Front_Plate_FrontCassette_Filter.stl`](../stls/OPTIONAL_Front_Plate_FrontCassette_Filter.stl) | `5×` | `57.5 g` / `288 g` | Tool-free slide-out front cassette bezel (`194 × 88 × 14 mm`, `0.00 cm² > 48°`; `v2.3` `80%` louvers + revolved `cosh` catenary bellmouth; `5× M4 × 30 mm`, zero M3!) |
| *(Optional)* [`OPTIONAL_SHARED_Rear_Rail_Bracket_Left.stl`](../stls/OPTIONAL_SHARED_Rear_Rail_Bracket_Left.stl) / [`Right.stl`](../stls/OPTIONAL_SHARED_Rear_Rail_Bracket_Right.stl) | `5× L + 5× R` | `13.1 g` / `131 g` | Shared telescoping 4-post rear rail brackets (`214–264 mm` depth, `0.00 cm² > 48°`); identical `Z = 78.5 mm` bolt axis on **both** GB10 & MS-A2 (strictly above `52 mm` MS-A2 bay ceiling `Z = 71.5 mm`) |

- **Base 12U filament requirement (`3` walls, `18%` gyroid):** **`~2.53 kg` real ASA** (`3×` 1 kg spools, `~$60`).
- **With optional dust filters:** `~2.77 kg` ASA (behind-fan 2-piece kit) or `~2.81 kg` ASA (bolt-on front-cassette bezels on standard plates — still `3×` 1 kg spools!).
- **With optional 4-post rear rail brackets:** `+0.13 kg` ASA.

---

## 4. Fasteners & Hardware — 100% M4 Everywhere (Zero M3, Zero Heat-Set Inserts)

All metric fasteners are **black-oxide or black stainless M4** paired with standard **steel ISO 4032 M4 hex nuts (`7.0 mm` AF × `3.2 mm` thick)**. No M3 screws and no brass heat-set inserts are used anywhere in the 12U Tower.

### Base 12U Build Fasteners

| Qty | Fastener Spec | Where Used | Captive Nut Pocket / Stack-Up |
| :---: | :--- | :--- | :--- |
| `40×` | `M4 × 14 mm` SHCS + `40×` ISO 4032 M4 hex nuts | Mounts `10×` ARCTIC P8 fans (`4` per fan) to front plates | Standard `80 × 25 mm` fan flange mount (`6.0 mm` plate + flange + M4 nut) |
| `30×` | `M4 × 16 mm` SHCS + `30×` ISO 4032 M4 hex nuts | Fastens `5×` standard front plates to front shroud bulkheads (`6` per bay at `X = 36.5 / 217.5, Z = 12 / 44 / 76 mm`) | `6.0 mm` plate + `4.5 mm` solid ASA wall + `3.2 mm` captive steel M4 nut inside `42°` gable side-entry pocket (`13.7 mm` stack) |
| `10×` | `M4 × 20 mm` knurled thumbscrews *(or SHCS)* + `10×` ISO 4032 M4 hex nuts | Fastens `5×` rear lock bars (`2` per bay: GB10 @ `Z = 18.5 mm`, MS-A2 @ `Z = 13.5 mm`) | `5.5 mm` LockBar + `8.7 mm` gable clamping wall + `3.2 mm` captive steel M4 nut (`18.1 mm` stack → `+1.9 mm` full thread exit past nut, `1.3 mm` bore clearance); tool-free node removal |
| `46×` | `#10-32` rack screws | Mounts `5×` 2U bays (`8` each) + U3 switch (`6`) + U12 controller (`6`) | Check included hardware pack in DeskPi T2 box |

*Base M4 hex-nut count: **`80×` ISO 4032 M4 steel hex nuts** (`40×` fan mount + `30×` captive front bulkhead + `10×` captive rear lockbar).*

### Optional Upgrade Fasteners (Still 100% M4!)

| Option | Qty | Fastener Spec | Notes |
| :--- | :---: | :--- | :--- |
| **Shared Rear Rail Brackets** *(4-post support, all 5 bays)* | `20×` | `M4 × 16 mm` SHCS + `20×` ISO 4032 M4 hex nuts + `20× #10-32` rack screws | `4×` M4 per bay (`2` Left + `2` Right at `Y = 166 & 192 mm, Z = 78.5 mm`) into staggered open-top (`+Y`) drop-in captive M4 hex-nut slots on both GB10 & MS-A2 bodies |
| **Front Slide-Out Cassette Filter** *(bolts onto standard plates)* | `25×` | `25× M4 × 30 mm` SHCS *(replaces `15×` left `M4 × 16`)* + `10×` additional ISO 4032 M4 hex nuts | Uses `3×` left shared clamp points (`X = 36.5`) + `2×` right top/bottom M4 points (`X = 217.5, Z = 4.4 / 83.6 mm`) per bay (`27.2 mm` stack); **zero M3 screws** |
| **Behind-Fan 2-Piece Filter Kit** *(replaces standard plates)* | `30×` + `40×` | `30× M4 × 25 mm` SHCS *(replaces `30× M4 × 16`)* + `40× M4 × 12 mm` SHCS *(rear cages)* | Clamps `10.0 mm` Collar + `6.0 mm` Base + `4.5 mm` bulkhead wall into the same `30×` captive front M4 hex nuts (`23.7 mm` stack); `40× M4 × 12 mm` bolts the `10×` rear foam cages |

---

## 5. Internal Networking & Power Cabling

| Qty | Cable Spec | Purpose | Notes |
| :---: | :--- | :--- | :--- |
| `5×` | Slim Cat6A patch cables (`0.3–0.5 m`) | Management Ethernet (`4×` GB10 + `1×` MS-A2 to U3 switch) | Short lengths prevent rear airflow obstruction |
| `4–6×` | QSFP28 / ConnectX-7 passive copper DACs (`0.3–0.5 m`) + SFP+/SFP28 DACs | High-speed cluster interconnect fabric (GB10 ring + MS-A2 low-profile PCIe NIC) | Tight passive DAC loops fit cleanly in rear chases without unbolting Rear Rail Brackets |
| `1×` | Compact 6-outlet surge strip / PDU + hook-and-loop ties | Consolidates `4×` GB10 + `1×` MS-A2 (`19V` DC-IN) + switch power adapters | Route down rear-left corner rail |

---

## Estimated Cooling & Enclosure Cost Summary (Excluding Compute Nodes & Cables)

| Scope | Estimated Cost |
| :--- | :---: |
| Rack + Fans + Controller + Real ASA Filament (`3` spools) + 100% M4 Fasteners (without filters) | `~$305–$335` |
| Cooling kit only (if you already own DeskPi RackMate T2) | `~$165–$195` |
| Optional `40 PPI` dust filter foam sheet | `+$23` |
