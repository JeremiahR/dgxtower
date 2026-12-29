# 12U 10-Inch Rack Cooling System — Engineering Report

**Target Rack:** DeskPi RackMate T2 (`DP-0048`, 10-inch EIA 12U, `254.0 mm` front rack ears, `212.0 mm` internal rail clearance)  
**Target Compute Load (`750.1 W` simulated):** `4×` NVIDIA DGX Spark / GB10 (`140 W` continuous each) + `1×` Minisforum MS-A2 (`100–165 W`) + `1×` TP-Link TL-SG108 (`4.5 W`, rear-facing) + `1×` Noctua NA-FC1 PWM controller (U12) + `10×` ARCTIC P8 PWM PST fans  
**Shipped CAD Files:** `13` watertight, pre-oriented (`Z = 0`), `0.20 mm` zero-support CI-verified STLs in [`../stls/`](../stls/)  
**Validation Status:** All thermal, airflow, and acoustic metrics below are **3D GPU CHT simulation results** (not yet physically thermocouple-validated). See [`../../METHODOLOGY.md`](../../METHODOLOGY.md) for equations, calibration anchors, and limitations.

---

## 1. Architecture Summary

In a dense 10-inch rack, stacking four `140 W` GB10 nodes on bare open shelves causes severe thermal recirculation and vertical heat stacking. Front-mounted fans on open trays still lose over half their airflow to bypass leakage around the chassis sides and rear.

The `tower/` enclosure system isolates each 2U bay into a sealed front-to-back airflow tunnel:
- **Dual `80 × 25 mm` intake per bay (`10×` ARCTIC P8 total across `4×` GB10 + `1×` MS-A2):** Mounted behind a linear-slot intake plate (`75.2%` open area, `5.6 mm` slot gap, `1.6 mm` bar thickness, `5.6 mm` blade standoff, blocking `48/48` IEC `12.5 mm` finger-probe tests in CAD).
- **Sealed top/bottom/side plenums:** Directs intake air simultaneously into the node's internal intake and across its external aluminum chassis surfaces (`10.5–12.3 mm` bottom plenum on GB10; dual `15.5 mm` top/bottom plenums on MS-A2).
- **Internal convective features:** `45°` chevrons and staggered diamond vortex mixers increase simulated external skin heat transfer (`Nu_boost = 1.49` on GB10, `1.54` on MS-A2, contributing `-0.9°C` over a smooth sealed shroud).
- **Rear retention & cable routing:** Symmetric left/right rear cable chases route power and QSFP/Ethernet cables cleanly without blocking exhaust. Closed-chord slotted rear lock bars retain each node with `0.0%` top exhaust blockage and `+0.03°C` simulated thermal impact (`REAR_LOCKBAR_AIRFLOW_AND_THERMAL_AUDIT.json`).
- **1U accessories:** Rear-facing 1U rack mount for the TP-Link TL-SG108 switch (U3) and front-access 1U mount with retention clip for the Noctua NA-FC1 PWM fan controller (U12).

---

## 2. Simulated Thermal Performance (`750.1 W`, `24°C` Ambient)

Data sources: [`front_plate_and_geometry_audit.json`](front_plate_and_geometry_audit.json), [`jta2_10fan_cluster_sim.json`](jta2_10fan_cluster_sim.json), [`fanless_and_honeycomb_cht.json`](fanless_and_honeycomb_cht.json), and [`CUDA_THERMAL_AND_INTEGRATION_AUDIT.json`](CUDA_THERMAL_AND_INTEGRATION_AUDIT.json).

### 120-Minute Saturation & 8-Hour Steady-State Comparison

| Configuration | Top GB10 Die (Sim) | Sustained Clock (Sim) | MS-A2 CPU / NVMe (Sim) | Est. Noise (`10× P8`) |
| :--- | :---: | :---: | :---: | :---: |
| Bare shelves (no external fans) | `85.0°C` *(throttles @ 24 min)* | `70.2%` | `77.0°C` / `72.0°C` | Passive |
| Open front fan trays (no shrouds) | `85.0°C` *(throttles @ 52 min)* | `86.4%` | `76.2°C` / `70.0°C` | `24.1 dBA` |
| Sealed airflow shrouds (`tower/stls/`, `75%` PWM) | **`61.6°C`** | **`100.0%`** | **`57.5°C` / `47.5°C`** | `23.8 dBA` |
| Sealed airflow shrouds (`50%` PWM) | `68.0°C` | `100.0%` | `63.5°C` / `52.8°C` | `20.4 dBA` |
| Sealed airflow shrouds (`100%` PWM) | `58.8°C` | `100.0%` | `55.1°C` / `45.1°C` | `26.8 dBA` |

### Optional `40 PPI` Dust Filter Front Plates (`REV32_DUST_FILTER_AUDIT.json`)

Both optional filter plates swap in place of `SHARED_Front_Fan_LockPlate_LinearSlots_x5.stl` with **zero modifications** to the GB10 or MS-A2 shroud bodies (`0.0000 mm³` CAD interference verified across all bays):

- **Behind-the-Fan Filter (`OPTIONAL_Front_Plate_BehindFan_Base_x5.stl` + `OPTIONAL_Front_Plate_BehindFan_Collar_x5.stl` + `OPTIONAL_BehindFan_40PPI_Foam_Cage_x10.stl`):** Two flat-printed zero-support halves clamped by the existing `6×` M4 bulkhead bolts shift the `80×25 mm` fans `10.0 mm` forward so two `75 × 75 × 9.4 mm` `40 PPI` foam pads sit on the discharge side inside the existing fan pocket.
- **Front Slide-Out Cassette (`OPTIONAL_Front_Plate_FrontCassette_Filter_x5.stl`):** Flat-printed bolt-on cassette bezel (`194 × 88 × 14 mm`) that mounts directly onto the existing `SHARED_Front_Fan_LockPlate_LinearSlots_x5.stl` (zero reprinting of the front plate) with a side-access slot holding one `168 × 80 × 9.4 mm` foam strip per bay (`8.9 mm` pre-blade standoff) for tool-free removal.

| Filter Configuration (`75%` PWM unless noted) | Airflow / Bay | Filter $\Delta P$ | Top GB10 Die (Sim) | MS-A2 CPU (Sim) | Est. Noise | Est. Dust Capture |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| No filter (baseline) | `30.3 CFM` | `0.0 Pa` | `61.6°C` | `57.5°C` | `23.8 dBA` | `0%` |
| Behind-fan `40 PPI × 9.4 mm` (clean) | `22.0 CFM` | `5.0 Pa` | `66.6°C` | `62.3°C` | `23.5 dBA` | `94.5%` |
| Behind-fan `40 PPI × 9.4 mm` (`50%` dust) | `18.8 CFM` | `6.5 Pa` | `69.5°C` | `65.1°C` | `23.6 dBA` | `97.2%` |
| Behind-fan `40 PPI × 9.4 mm` (`82%` PWM) | `24.2 CFM` | `5.8 Pa` | `65.0°C` | `60.7°C` | `24.6 dBA` | `94.5%` |
| Front cassette `40 PPI × 9.4 mm` (clean) | `22.0 CFM` | `5.0 Pa` | `66.8°C` | `62.4°C` | `24.5 dBA` | `95.0%` |
| Front cassette `40 PPI × 9.4 mm` (`50%` dust) | `18.8 CFM` | `6.5 Pa` | `69.7°C` | `65.2°C` | `25.0 dBA` | `97.5%` |

---

## 3. Mechanical Fit & Structural Analysis

### Universal 7-Model GB10 Partner Fit (`CUDA_THERMAL_AND_INTEGRATION_AUDIT.json`)
`GB10_Airflow_Case_Body_x4.stl` (`199.0 mm` outer width, `13.0 mm` total clearance inside the `212.0 mm` RackMate T2 inner rails) was checked for `0` triangle-AABB collisions against all seven published GB10 partner footprints:
- NVIDIA DGX Spark FE (`150 × 150 × 50.5 mm`)
- ASUS Ascent GX10 (`150 × 150 × 51.0 mm`)
- Dell Pro Max GB10 (`150 × 150 × 51.0 mm`)
- Lenovo ThinkStation PGX (`150 × 150 × 50.5 mm`)
- Acer Veriton GN100 (`150 × 150 × 50.5 mm`)
- MSI EdgeXpert (`151 × 151 × 52.0 mm`)
- HP ZGX Nano with feet (`150 × 150 × 54.5 mm`)

`MSA2_Airflow_Case_Body_x1.stl` has `201.4 mm` outer width (`10.6 mm` inner rail clearance).

### Cantilever Structural Analysis (`EVOLUTIONARY_STRENGTH_AND_HEAT_AUDIT.json`)
Assuming printed ASA (`yield ≈ 35 MPa`) mounted solely by the front EIA rack rails (cantilevered desktop rack):
- **GB10 body:** `1g` tip deflection `0.005 mm`, `5g` shock deflection `0.02 mm`, peak `5g` von Mises stress `0.25 MPa` (`SF ≈ 140` at `5g`).
- **MS-A2 body:** `1g` tip deflection `0.006 mm`, `5g` shock deflection `0.03 mm`, peak `5g` von Mises stress `0.29 MPa` (`SF ≈ 120` at `5g`).

Optional left/right rear rack rail brackets (`OPTIONAL_SHARED_Rear_Rail_Bracket_Left.stl`, `Right.stl`) are included for 4-post mounting or transport.

---

## 4. Printability & Slicer Verification (`engine/` Rust CI)

All STLs in `tower/stls/` are verified deterministically by the Rust CAD & Physics CI engine (`cargo run --release --manifest-path engine/Cargo.toml -- verify-all --repo .`) for watertightness, `Z = 0` pre-oriented build-plate seating, `0.20 mm` layer-by-layer zero floating islands, and zero thin-air cantilevers:

- **Bed size:** Shroud bodies (`199.0 × 207.5 × 88.0 mm` and `201.4 × 216.0 × 88.0 mm`) fit `220 mm+` beds. Standard 10-inch EIA rack faceplates (`254.0 mm` wide) fit straight on `256 mm` beds (e.g., Bambu P1S/X1C/A1) or rotated `45°` diagonally on `250 × 250 mm` beds.
- **Slicer settings:** Print in **ASA** (`Tg ≈ 100°C`, recommended) or **PETG-CF** (`Tg ≈ 80°C`), `0.20 mm` layers, `3` perimeters, `15–20%` gyroid infill, **supports disabled** (parts are pre-oriented flat on `Z = 0` with `+Z` print-up). Do not use PLA; exhaust air and chassis surfaces near the rear of the rack can exceed `55–65°C`.
- **Verification command:** Run `cargo run --release --manifest-path engine/Cargo.toml -- verify-geometry --repo .` to reproduce the exact per-STL `0.20 mm` slicer audit and overhang histogram before slicing.

---

## 5. Supporting Data Files

| File | Contents |
| :--- | :--- |
| [`front_plate_and_geometry_audit.json`](front_plate_and_geometry_audit.json) | Watertightness, mass, linear-slot open area (`75.2%`), IEC finger-probe check, and coupled 8h simulated temps |
| [`CUDA_THERMAL_AND_INTEGRATION_AUDIT.json`](CUDA_THERMAL_AND_INTEGRATION_AUDIT.json) | 7-model GB10 collision audit, cable-chase clearance check, and 6-case CUDA 3D CHT sweep |
| [`REV32_DUST_FILTER_AUDIT.json`](REV32_DUST_FILTER_AUDIT.json) | Behind-fan and front-cassette CAD collision checks and 9-case Darcy–Forchheimer filter sweep |
| [`REAR_LOCKBAR_AIRFLOW_AND_THERMAL_AUDIT.json`](REAR_LOCKBAR_AIRFLOW_AND_THERMAL_AUDIT.json) | Rear lock bar exhaust-area blockage and coupled pressure/thermal impact |
| [`EVOLUTIONARY_STRENGTH_AND_HEAT_AUDIT.json`](EVOLUTIONARY_STRENGTH_AND_HEAT_AUDIT.json) | Cantilever deflection, `1g`/`5g` von Mises stress, and lateral rigidity (`I_zz`) |
| [`jta2_10fan_cluster_sim.json`](jta2_10fan_cluster_sim.json) | `50%` / `75%` / `100%` PWM 10-fan cluster simulation and `0–480 min` thermal time series |
| [`p8_12u_production_results.json`](p8_12u_production_results.json) | 8-hour `750.1 W` cluster soak telemetry (`ARCTIC P8`) |
| [`fanless_and_honeycomb_cht.json`](fanless_and_honeycomb_cht.json) | Fanless bare-rack reference simulation |
| [`alu_vs_asa_thermal_sim.json`](alu_vs_asa_thermal_sim.json) | Comparative thermal study: CNC aluminum heat spreader vs 3D-printed ASA internal fluidics |
| [`v4_tournament_results.json`](v4_tournament_results.json) | Earlier shroud geometry tournament logs |
| [`PARTS_LIST_BOM.md`](PARTS_LIST_BOM.md) | Complete hardware, fan, filament, fastener, and cabling bill of materials |
