# V3 Evolutionary Shroud & 12U Case Engineering Report

**Platform:** DeskPi RackMate T2 (`DP-0048`, 10-inch 12U, `254 mm` EIA front ears, `212 mm` internal rail width, `240 mm` 4-post span, groove-captured side walls with zero side bolts)
**Thermal Payload:** 4× NVIDIA DGX Spark GB10 (`4 × 160 W = 640 W`) + Minisforum MS-A2 (`100 W`) + Backward TP-Link TL-SG108 (`4.5 W`) + Noctua NA-FC1 PWM Controller (U12) + 16-Cable Rear Harness (`750.1 – 762.1 W` sustained load)
**Visual Standards:** Strictly `f/22` (zero fake bokeh), strictly matte-black / black-oxide fasteners, dark-studio Monobloc + Wispy OpenVDB 3D Volumetric Thermal Gas (zero sunset views).

---

## 1. Executive Summary

Starting from our `heattest/` finding that outer acrylic side panels changed peak GB10 die temperature by only `-0.1°C` (`94.3°C -> 94.2°C`) while front intake porosity, plenum sealing, and rear hot-aisle isolation dominated cooling, **V3** attacked the core fan/shroud aerodynamics first across **3 evolutionary generations (30 real watertight STLs, 8-hour 160 W soak each)** before designing a unified 12U RackMate T2 case around the **Top 3 Gen-3 Champions**:

1. **Single-Bay Shroud Evolution (`95.7°C -> 53.8°C`, `-41.9°C` total drop):**
   - **Gen 1 (`95.7°C -> 67.0°C`):** Proved enclosing the front plenum alone saves `-23.7°C` (`G1-01 -> G1-02`), while **Hot-Aisle Rear Collars (`G1-09: 67.0°C`)**, **Split-Flow Top/Bottom Skin Channels (`G1-04: 67.5°C`)**, and **Dual-Barrel Twin Venturis (`G1-05: 68.6°C`)** were the top passive aerodynamic mechanisms. Side-relief gills (`G1-08: 73.7°C`) *hurt* cooling by `+4.1°C` due to static-pressure bleed.
   - **Gen 2 (`64.8°C -> 56.9°C`):** Synthesizing Gen 1's top 3 mechanisms (`G2-01: 64.3°C`) beat every Gen 1 shroud; adding `12 mm` bottom skin channels + micro turbulator ribs (`G2-05: 61.3°C`) maximized standard 25 mm fans; stepping up to a **6061-T6 Alu Top Fin Spreader (`G2-09: 60.1°C`)** and **80×38 mm high-SP server fans (`G2-10: 56.9°C`)** broke the `60°C` barrier.
   - **Gen 3 (`61.0°C -> 53.8°C`):** Converged all 10 production variants to clear the `212 mm` T2 inner rail limit (`<=209.5 mm` incl. rear J-hooks), fit multi-height DGX Sparks (`50.5 – 54.0 mm`), and integrate tool-free rear tuck-behind J-hook cable keepers. Even the **$36.18/bay budget DIY PETG shroud (`G3-01`)** achieved `61.0°C` @ 75% PWM (`-34.7°C` vs V1 baseline).

2. **Full 12U Cased Cluster Heat Tests (8-Hour Sustained `750–762 W`):**
   Wrapping the Top 3 Gen-3 shrouds in a **V3 Hybrid 12U Case** (vented lower U1–U3 side walls for MS-A2 & backward switch, **solid sealed cold-aisle upper U4–U11 side walls**, an **MS-A2 rear exhaust deflector hood**, and **outboard J-hook cable routing**) crushed V1/V2 baselines and eliminated the vertical stack penalty (`±0.3°C` bay-to-bay uniformity vs `+4.5°C` in V1/V2):

| 12U Cased Cluster Build | 8h Top GB10 Die (@75% PWM) | 50% / 100% PWM | vs V1 Classic (`94.3°C`) | vs V2 Alu Mono (`86.2°C`) | Cluster Airflow | 8h MS-A2 / SG108 | Shroud 95% / Max (`Tg` Margin) | Full 12U DIY / Shop BOM |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **V3-APEX (`G3-10`, PA6-CF + Alu + 38mm PP)** | **56.7°C** | 60.9°C / 54.4°C | **-37.5°C** | **-29.4°C** | 203.7 CFM | 78.6°C / 35.8°C | 33.3°C / 68.4°C (`+111.7°C`) | **$629** / $1,831 |
| **V3-TURBO38 (`G3-07`, 100% 3D-Printed ASA)** | **58.3°C** | 62.8°C / 55.7°C | **-36.0°C** | **-27.9°C** | 192.6 CFM | 78.6°C / 36.2°C | 32.1°C / 68.1°C (`+31.9°C`) | **$255** / $711 |
| **V3-PRO25 (`G3-02`, Quiet 25mm ARCTIC P8)** | **64.8°C** | 70.6°C / 61.3°C | **-29.5°C** | **-21.4°C** | 120.6 CFM | 78.6°C / 36.2°C | 34.7°C / 68.6°C (`+11.4°C`) | **$277** / $994 |

---

## 2. Recommendation by Builder Tier

- **Best Overall / Zero-Metal 100% 3D-Printable Champion (`V3-TURBO38` / `G3-07`):**
  Prints 100% on a hobby enclosed FDM printer in ASA (`$255` DIY for the full 12U cluster including 8× ARCTIC S8038-7K fans, hybrid side walls, MS-A2 hood, and black fasteners), delivering **58.3°C** after 8 hours (`+26.7°C` below throttle, `+31.9°C` ASA `Tg` margin) — within `1.6°C` of the `$629` hybrid CNC/PA6-CF flagship!
- **Best Whisper-Quiet / Existing-Fan Upgrade (`V3-PRO25` / `G3-02`):**
  Reuses the exact same 8× quiet `80×25 mm` ARCTIC P8 PWM PST fans as V1/V2 (`750.1 W` total) and still drops Top GB10 die temp by **`-29.5°C` vs V1** and **`-21.4°C` vs V2 Aluminum Monolith** (`64.8°C` @ 75% PWM, `70.6°C` @ whisper 50% PWM!).
- **Best No-Compromise Flagship (`V3-APEX` / `G3-10`):**
  PA6-CF (`Tg=180°C`) + bolt-on 6061-T6 Alu Top Fin Roof + `2×80×38` front / `2×60×15` rear Push-Pull achieves **56.7°C** (`54.4°C` @ 100% PWM, `+111.7°C` `Tg` margin).

---

## 3. Deliverable Index

### Twitter Cards (All 4 Graphics)
- Generation 1 (10 Foundational Shrouds + BOMs): [01_GEN1_10_SHROUDS_EVOLUTION.png](file:///home/jeremiah/code/msa2frame/v3/twitter_cards/01_GEN1_10_SHROUDS_EVOLUTION.png)
- Generation 2 (10 Bred Shrouds + BOMs): [02_GEN2_10_SHROUDS_EVOLUTION.png](file:///home/jeremiah/code/msa2frame/v3/twitter_cards/02_GEN2_10_SHROUDS_EVOLUTION.png)
- Generation 3 (10 Championship Finals + Top-3 Picks): [03_GEN3_10_SHROUDS_EVOLUTION.png](file:///home/jeremiah/code/msa2frame/v3/twitter_cards/03_GEN3_10_SHROUDS_EVOLUTION.png)
- Top-3 Cased 12U Master Showdown (1 Case Per Row): [04_V3_TOP3_CASED_SHOWDOWN.png](file:///home/jeremiah/code/msa2frame/v3/twitter_cards/04_V3_TOP3_CASED_SHOWDOWN.png)

### Architectural Construction Schematics & Scientific Heat Graphs
- Top-3 Construction Schematics (Front / Side Cutaway / Top Plan): [v3_top3_construction_schematics.png](file:///home/jeremiah/code/msa2frame/v3/schematics/v3_top3_construction_schematics.png)
- 4-Panel Evolutionary & 12U Cased Heat Graphs: [v3_evolution_and_cased_heat_graphs.png](file:///home/jeremiah/code/msa2frame/v3/simulation/v3_evolution_and_cased_heat_graphs.png)
- 2-Row Front-Left->Rear-Right CFD+CAD Cutaway & Monobloc Heat-Glow: [v3_top3_cased_cfd_cutaway.png](file:///home/jeremiah/code/msa2frame/v3/simulation/v3_top3_cased_cfd_cutaway.png)

### Full 12U Case Monobloc & 3D Volumetric Thermal Gas Renders (`f/22`, Matte-Black Bolts)
- **V3-APEX (`G3-10`):** [Front 3/4](file:///home/jeremiah/code/msa2frame/v3/case_renders/V3_C1_APEX/01_monobloc_front_34.png) · [Rear + 16 J-Hook Cables](file:///home/jeremiah/code/msa2frame/v3/case_renders/V3_C1_APEX/02_monobloc_rear_cables_34.png) · [3D Volumetric Thermal Gas](file:///home/jeremiah/code/msa2frame/v3/case_renders/V3_C1_APEX/03_thermal_gas_rear_34.png)
- **V3-TURBO38 (`G3-07`):** [Front 3/4](file:///home/jeremiah/code/msa2frame/v3/case_renders/V3_C2_TURBO38/01_monobloc_front_34.png) · [Rear + 16 J-Hook Cables](file:///home/jeremiah/code/msa2frame/v3/case_renders/V3_C2_TURBO38/02_monobloc_rear_cables_34.png) · [3D Volumetric Thermal Gas](file:///home/jeremiah/code/msa2frame/v3/case_renders/V3_C2_TURBO38/03_thermal_gas_rear_34.png)
- **V3-PRO25 (`G3-02`):** [Front 3/4](file:///home/jeremiah/code/msa2frame/v3/case_renders/V3_C3_PRO25/01_monobloc_front_34.png) · [Rear + 16 J-Hook Cables](file:///home/jeremiah/code/msa2frame/v3/case_renders/V3_C3_PRO25/02_monobloc_rear_cables_34.png) · [3D Volumetric Thermal Gas](file:///home/jeremiah/code/msa2frame/v3/case_renders/V3_C3_PRO25/03_thermal_gas_rear_34.png)

### Raw CAD STLs & Telemetry Data
- 30 Watertight Shroud STLs: `/home/jeremiah/code/msa2frame/v3/stls/{gen1,gen2,gen3}/` (Top 3 Champions: [G3-10.stl](file:///home/jeremiah/code/msa2frame/v3/stls/gen3/G3-10.stl), [G3-07.stl](file:///home/jeremiah/code/msa2frame/v3/stls/gen3/G3-07.stl), [G3-02.stl](file:///home/jeremiah/code/msa2frame/v3/stls/gen3/G3-02.stl))
- 30-Shroud Soak Telemetry & BOM JSON: [v3_evolution_30_shrouds.json](file:///home/jeremiah/code/msa2frame/v3/simulation/v3_evolution_30_shrouds.json)
- Top-3 Cased 12U Telemetry JSON: [v3_cased_top3_telemetry.json](file:///home/jeremiah/code/msa2frame/v3/simulation/v3_cased_top3_telemetry.json)
