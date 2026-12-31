# DGX Tower — Unified Open-Hardware Enclosures & Rust DAG Framework (`v2.5`)

**Zero-support, 100% M4-fastened, Rust CI-verified 3D-printable forced-airflow enclosures for NVIDIA DGX Spark / GB10 clusters** — pairing a **clean Bauhaus / Dieter Rams exterior** with a **multi-million-solve GPU-evolved 3D aerodynamic interior**, built end-to-end inside a deterministic, content-addressed **Hardware Engineering DAG** (`spec → CAD STLs → 0.20 mm slicer → mechanics/M4/occlusion/wires → 3D CHT thermals → psychoacoustics → 54-case OEM matrix → scientific figures → interior CAD, fit-test & penthouse SLR renders → editorial brochures → video`) with parallel handoff across a 4-node DGX Spark cluster.

Fit-verified (`0` colliding triangles) and 3D thermally simulated across all **9 published OEM partner SKUs** recorded in [`partner_models.json`](partner_models.json) (*NVIDIA DGX Spark FE, ASUS Ascent GX10, Dell Pro Max with GB10, HP ZGX Nano G1n bare & with feet, Lenovo ThinkStation PGX, Acer Veriton GN100, MSI EdgeXpert MS-C931, GIGABYTE AI TOP ATOM*).

Two open-hardware architectures ship in this repository — **consolidated across the entire Desktop + 12U Tower ecosystem to just `2` fan SKUs (`Phanteks T30-120` + `ARCTIC P8`) and `45` zero-support STLs (`32` Desktop + `13` Tower, with the exact right `NA-FC1` remote clip cloned into every Desktop folder)**:
1. **[Stackable Desktop Series (`dgx_stack/`)](#1-stackable-desktop-series-desktop_stack)** — **6 architectural monoliths** (`Solo`, **`Duo Slim v2.5` Top-Stand `5.96 L`**, **`Duo Slim Vert v2.5` Vertical Fan-Up Side-Mount `5.96 L` w/ re-oriented `+X`-gravity Rear Gate & Vertical `NA-FC1` Remote Clip**, **`Duo Classic` clean vertical tower**, `Quad`, and `MS-A2 + Switch/NIC` Base/Head), led by the **marketed flagship `MS-A2 Bottom + 2× Duo Slim Top` (`735 W`)** — ALL featuring our signature **`38°` diagonal top & bottom pinstripes** and Rust-verified in **BOTH Horizontal (`-Z` gravity) AND Side-Mount Fan-Up (`+X` gravity)** orientations!
2. **[12U 10-Inch Rack System (`dgx_tower/`)](#2-12u-10-inch-rack-system-tower)** — for a DeskPi RackMate T2 (`DP-0048`) housing `4× GB10 + 1× Minisforum MS-A2 (with low-profile PCIe x16 NIC) + 1× TP-Link TL-SG108 + 1× Noctua NA-FC1` (`750.1 W`), clean restrained industrial design with **100% M4 everywhere** (zero M3 screws, zero heat-set inserts, pure circular M4 bores, `M4 × 20 mm` LockBar bolts), revolved `cosh` catenary front bellmouths, mirrored floor + upward-coffered ceiling relief, shared `Z = 78.5 mm` 4-post rear rail brackets, and dual `40 PPI` filter options.

> **Simulation Notice:** All thermal, airflow, and acoustic numbers below are **deterministic 3D finite-volume Conjugate Heat Transfer (CHT) and `RPM⁵` psychoacoustic simulations at `24°C` ambient** — they have not yet been physically thermocouple- or anechoic-chamber-validated. See [`METHODOLOGY.md`](METHODOLOGY.md) for solver equations, calibration anchors, and limitations (community measurements via Issues/PRs are welcome). Licensed under [`CC BY-NC-SA 4.0`](LICENSE) (**Non-Commercial**: free to print and remix for personal use; commercial sales of printed parts, files, or modified derivatives are prohibited).

---

## What's New in `v2.5` (`MS-A2 Base + 2× Duo Slim Top` Wired Flagship, `Duo Slim Vert` `+X` Locks, & `2× Duo Classic + MS-A2 Top`)

Evolved across **`2,500 generations × 1,024 candidates = 5,120,000` physics solves on NVIDIA GB10 CUDA** ([`pipeline/thermal/evolve_v25_duo_slim_2500gen.py`](pipeline/thermal/evolve_v25_duo_slim_2500gen.py), [`dgx_stack/docs/v25_duo_slim_2500gen.json`](dgx_stack/docs/v25_duo_slim_2500gen.json)) and verified across **`45/45` STLs (`32` Desktop + `13` Tower), `21/21` real 3D NURBS cable occlusion tests (`0` wall clips), `8/8` 3D CHT + Wall-Heat + Dead-Fan physics runs, `8/8` acoustics, `54/54` OEM partner cases, and `17/17` Rust unit/integration tests**:

- **Two Official `735 W` Interlocking Flagship Stacks (Same `MS-A2 + Switch` Module, Same `45°` `STACK_PINS_XY` Pyramidal Lock!):**
  1. **Flagship Option A (New Main Hero — Wired & Tested):** **`MS-A2 + Switch` on the BOTTOM + `2× Duo Slim` on TOP** (`398.4 mm` H · `241.2 × 216.0 mm` weighted host base + compact `235.8 × 208.2 mm` interlocking `Duo Slim`s on top). Anchors the desk with the Ryzen 9 + 8-Port Switch base while all `4×` DGX Sparks drop straight into Switch Ports 1–4 (`21/21` occlusion-verified cables -> `1` sleeved cord off the desk!).
  2. **Flagship Option B (Clean Flush Tower):** **`2× Duo Classic` on the BOTTOM + `MS-A2 + Switch` on TOP** (`401.2 mm` H · seamless flush `241.2 × 216.0 mm` vertical monolith tower).
- **Clean 3-Folder Duo Architecture (`duo_classic/`, `duo_slim/`, `duo_slim_vert/`) + Cloned Remote Clip in EVERY Folder:**
  - **`Duo Slim` (`dgx_stack/stls/duo_slim/`) — Interlocking Top-Stand (`6.24 L`, `797.7 g` total / `701.6 g` body ASA — 1 spool with `202 g` spare!):** Exact **`STACK_PINS_XY` `45°` pyramidal bottom feet + top sockets** so `MS-A2 Base ↔ Duo Slim #1 ↔ Duo Slim #2` lock mechanically against 4-way shear & tipping (`0` slip!), **signature `38°` Bauhaus diagonal pinstripes on BOTH Top & Bottom decks**, `1× Phanteks T30-120`, `40 PPI` top-loading filter + Signal-Orange guard, `-Z`-gravity Rear Cable Gate, cloned horizontal `NA-FC1` Remote Clip, and **all `9/9` OEM GB10 partner fit (`0` collisions)**.
  - **`Duo Slim Vert` (`dgx_stack/stls/duo_slim_vert/`) — Dedicated Vertical Fan-Up Side-Mount (`5.96 L`, `777.3 g` total / `664.2 g` body ASA):** Ultra-minimal `5.96 L` envelope with **`4×` integrated `41°` `+X` bottom desk feet** (`4.5 mm` breathing gap), **`38°` diagonal pinstripes on BOTH vertical side facades**, AND **RE-ORIENTED `+X`-GRAVITY `45°` FRENCH-CLEAT LOCKS** on BOTH `DGX_Stack_DuoSlimVert_Rear_Cable_Gate.stl` (`38.5 mm³` pull lock) AND `DGX_Stack_DuoSlimVert_NAFC1_Rear_Clip.stl` (`38.5 mm³` pull lock, `7.7 g`, `0.00 cm²` overhang) — both drop straight DOWN under vertical gravity (`+X`) and lift UP (`-X`) + pull OUT (`+Y`) independently!
  - **`Duo Classic` (`dgx_stack/stls/duo_classic/`) — Unified Clean Vertical Tower (`6.67 L`, `870.2 g` total):** Stackable `1× / 2× / 3×` (`840 W`) monolith with `45°` pyramidal interlock, `38°` top & bottom pinstripes, dual-orientation Rust certification, and cloned horizontal `NA-FC1` Remote Clip (`62.35°C` bare / `64.39°C` +40 PPI, `24.24 dBA`).
- **Full World-Space Wired Integration & Dual-Orientation Verification (`17/17` Rust Tests + `21/21` Cables PASS):**
  - New Rust integration test `test_flagship_msa2_bottom_plus_2x_duo_slim_top_wired_integration` proves `0` seated collisions, 4-way `±X / ±Y` pyramidal shear locks at BOTH seams (`Z = 144.0` & `271.2`), in-situ `1.0 mm` stepped lift-up-and-out removal of all 3 Rear Gates + mid-tier `NA-FC1` Clip, and open corridors for all `21/21` occlusion-verified NURBS cables (`4×` 200GbE QSFP28 closed ring + `5×` Cat6A into Bottom Switch + Uplink + `6×` Power + `4×` PWM + `1×` sleeved desk cord)!
  - **Fan-Up Dead-Fan Chimney Bonus (`-6.1°C` to `-6.9°C` cooler wall temps under `0 CFM` fan failure!):** With the `80–84%` louvered fan bezel facing straight UP, buoyant hot air vents passively out the top during a stalled-fan fault (`70.0°C → 63.6°C` on `Duo Classic`/`Duo Slim`), widening the ASA `95°C` HDT safety margin even further!

### 4K Wired Flagship Photography, Dual-Stack Comparison & Volumetric Simulations (`dgx_stack/media/renders/`)

<p align="center">
  <a href="dgx_stack/media/renders/10_hero_wide_penthouse_workspace_slr.jpg"><img src="dgx_stack/media/renders/10_hero_wide_penthouse_workspace_slr.jpg" alt="DGX Stack v2.5 New Main Hero — Wired MS-A2 + Switch Base on Bottom with 2x Interlocking Duo Slim on Top" width="100%"></a>
</p>

| Two Official Wired `735 W` Flagships (`MS-A2 Bottom + 2× Duo Slim` vs. `2× Duo Classic + MS-A2 Top`) | Full Wired Rear Harness (`21/21` Occlusion-Verified Cables -> `1` Desk Cord) |
| :---: | :---: |
| <a href="dgx_stack/media/renders/25_stacking_configurations_desk_slr.jpg"><img src="dgx_stack/media/renders/25_stacking_configurations_desk_slr.jpg" alt="Side-by-side wired comparison: MS-A2 Bottom + 2x Duo Slim Top vs 2x Duo Classic Bottom + MS-A2 Top" width="100%"></a> | <a href="dgx_stack/media/renders/11_rear_34_full_cabled_slr.jpg"><img src="dgx_stack/media/renders/11_rear_34_full_cabled_slr.jpg" alt="Full 21-cable wired rear proof of MS-A2 Base + 2x Duo Slim Top" width="100%"></a> |
| **`Duo Slim Vert` Side-Mount Fan-Up Hero (`+X` Feet & `38°` Pinstripes)** | **`Duo Slim Vert` Re-Oriented `+X`-Gravity Gate & Vertical `NA-FC1` Macro** |
| <a href="dgx_stack/media/renders/32_duo_slim_vert_fanup_hero_slr.jpg"><img src="dgx_stack/media/renders/32_duo_slim_vert_fanup_hero_slr.jpg" alt="Duo Slim Vert standing vertically Fan-Up on integrated +X desk feet with 38deg diagonal pinstripes" width="100%"></a> | <a href="dgx_stack/media/renders/35_duo_slim_vert_rear_locks_macro_slr.jpg"><img src="dgx_stack/media/renders/35_duo_slim_vert_rear_locks_macro_slr.jpg" alt="Duo Slim Vert Re-Oriented +X-Gravity Rear Cable Gate, Vertical NA-FC1 Clip and +X Feet Macro" width="100%"></a> |
| **`Duo Slim` Interior Cutaway (2,500-Gen Scimitar Fins + S-Lattice)** | **`Duo Classic` vs. `Duo Slim` vs. `Duo Slim Vert` Size Comparison** |
| <a href="dgx_stack/media/renders/36_duo_slim_interior_scimitar_cutaway_slr.jpg"><img src="dgx_stack/media/renders/36_duo_slim_interior_scimitar_cutaway_slr.jpg" alt="Duo Slim top-sliced interior showing 2,500-gen 3D scimitar fins and S-lattice" width="100%"></a> | <a href="dgx_stack/media/renders/33_duo_family_size_comparison_slr.jpg"><img src="dgx_stack/media/renders/33_duo_family_size_comparison_slr.jpg" alt="Duo Classic vs Duo Slim vs Duo Slim Vert size comparison" width="100%"></a> |
| **`Duo Slim Vert` Vertical Fan-Up Downflow Volumetric Sim** | **Flagship `MS-A2 Bottom + 2× Duo Slim Top` `735 W` Volumetric Sim** |
| <a href="dgx_stack/media/renders/37_duo_slim_fanup_downflow_volumetric_slr.jpg"><img src="dgx_stack/media/renders/37_duo_slim_fanup_downflow_volumetric_slr.jpg" alt="Duo Slim Vert Fan-Up downward volumetric thermal airflow simulation" width="100%"></a> | <a href="dgx_stack/media/renders/38_flagship_735w_volumetric_thermal_slr.jpg"><img src="dgx_stack/media/renders/38_flagship_735w_volumetric_thermal_slr.jpg" alt="Marketed Flagship MS-A2 Bottom plus 2x Duo Slim Top 735W Volumetric Thermal Simulation" width="100%"></a> |

<p align="center">
  <a href="dgx_stack/media/figures/fig8_v25_duo_slim_2500gen_and_fanup.png"><img src="dgx_stack/media/figures/fig8_v25_duo_slim_2500gen_and_fanup.png" alt="Figure 8 — 2,500-Gen GB10 Evolution Convergence, Volume/Mass Shrinkage, Dual-Orientation Fan-Up Chimney & 3x Duo 840W Thermal Leakage" width="100%"></a>
</p>

---

## Previous Milestone: `v2.4` (Universal French-Cleat `NA-FC1`, Clean Solid Gates, Structural & Gravity-Lock CI Hardening)

- **Universal Case-Mounted Rigid `45°` French-Cleat `Noctua NA-FC1` Rear Clip (`0.00 cm²` Overhang, Fits All 4 Desktop Enclosures):** Replaced the v2.3 rear-gate slide keyway with the exact same zero-flex rigid `45°` drop-in French-cleat L-hook mechanism used on our Rear Cable Gates. The clip prints flat on its right wall + L-hooks (`10.7 g`, `0.00 cm²` overhang, full XY-plane fiber continuity through the hook root -> `60.7 N` bend / `3.04×` SF under `20 N` finger push), fits directly into matching recessed pockets on **all 4 Desktop Monolith Bodies** (`Solo` `Z = 24–76 mm` w/ `27.2 mm` desk plug clearance, `Duo` `Z = 44–96 mm`, `Head` `Z = 54–106 mm`, `Quad` `Z = 94–146 mm`) tucked flush inside the rear-left alcove (`Y = +59.4 mm`), stays **100% independent of removing any Rear Cable Gate**, and widens its Y-cavity to `25.60 mm` (`+0.60 mm` over Noctua's `25.0 mm` spec) with a `20.4 mm` open dial/button/LED window.
- **Clean Triangle-Free Rear Cable Gates + `>= 1.60 mm` Solid Pocket Walls Everywhere (`26/26` Pockets PASS):** Removed all pointed catenary triangle cutouts from all 4 Desktop Rear Cable Gates (`Solo`, `Duo`, `Quad`, `Head`), squared the rear-right corner flush with the Rear Gate, feathered exterior Right-Wall V-grooves to zero at `Y = +12.5 mm`, and verified all `26/26` Desktop body pockets have `>= 1.60 mm` solid walls (0 breaches).
- **Hardened `Head` Bay 2 Switch Retention & `12U Tower` Captive M4 Nut Gravity Lock (`57/57` Nuts PASS):** Raised the `Head` Bay 2 rear retention lip to `Z = 91.2 mm` (`3.5 mm` solid lip above the switch tray, blocking switches even with `1.5–2.5 mm` rubber feet while leaving all `Z >= 91.4 mm` ports open), and shifted `MSA2_Airflow_Case_Body.stl`'s lower rear cable chases `9 mm` inboard so both Rear LockBar M4 nut bosses maintain a solid `2.35 mm` `-Z` gravity floor and `2.15 mm` inboard stop wall (`57/57` nuts pass `-Z` gravity + diagonal retention!).
- **Expanded Rust Structural, Gravity (`-Z`) & Up-and-Out Removal Verification (`14/14` Tests PASS):** Added comprehensive `-Z` gravity support, `+Y` pull-out lock, fine `1.0 mm` lift-and-pull (`+5 mm +Z` then `+Y`) removal sweeps across all 4 Desktop modules, 7 stacking pairs, the 3-tier flagship stack, and all 13 Tower STLs, plus STL-measured VDI 2230 bolt diagnostics, localized Z-layer impact / Euler buckling, and mount/hook strength verification:

| Subsystem | STL-Measured / VDI 2230 Structural Diagnostic (`v2.4`) | Status |
| :--- | :--- | :---: |
| **M4 Bolts & Captive Nuts** (`69` bolts / `57` nuts) | ISO 898-1 Class 12.9 (`6,427 N` thread-in-shear) / A2-70 (`3,688 N`); STL 3-sided ASA U-slot (`2.4–4.5 mm`) is governing element: Desktop Fascia **`SF = 43.4–70.8×`** (+20 N push); 12U Tower **`SF = 43.8×` (2-post) / `53.0×` (4-post)** @ 1g (**`14.6–17.7×` @ 3g shock**) | **PASS** |
| **Mounts, French-Cleat Hooks & Interlock** | `NA-FC1` 2× XY-flat L-hooks: **`60.7 N` bend (`SF = 3.04×` @ `20 N` push, `135×` static)**; Rear Gates (`2×–8×` L-hooks): **`36.5–146.0 N` bend (`SF = 16.2–16.7×` @ `90°` tip)**, pocket tear-out `712–2,847 N`; Pyramidal stack interlock: **`52.2–116.0 N` unbolted 45° cam-out** / **`2,829 N` (`288 kgf`)** 3w+18% shear; 12U Tower ears + 4× rear brackets: **`SF = 6.5×` (2-post) / `28.7×` (4-post)** | **PASS** |
| **Case Buckling & Impact Honesty** | Euler slender-wall buckling (`K=1.2`, `E=2.1 GPa`): **`SF = 4.0×` (`Head`) to `59.9×` (`Solo`)** under `9 kg` stack load; localized Z-layer bending-hinge impact: **desk-knock safe (`11–15 mm` rigid-floor drop / `24–33 mm` wood-desk impact), NOT hard-drop rated** (honest FDM Z-layer limit) | **PASS** |
| **Gravity (`-Z`) & Up-and-Out Sweep** | All 4 Desktop enclosures, 7 stacking pairs, flagship `2× Duo + Head`, & 13/13 Tower STLs locked against `-Z` gravity & straight `+Y` pull; Gates & `NA-FC1` require deliberate `+5 mm` lift + `+Y` pull (`0` collisions at `1.0 mm` steps); `57/57` M4 nuts gravity-captive | **PASS** |

## Built on `v2.3` (Bauhaus Exterior × Sagrada Família Interior)

> **v2.3 Designer Notes:** v2.3 is inspired by Antoni Gaudí's Sagrada Família. We ran over **3.75 million evolutionary iterations**, merging as many internal shapes as possible into parameterized curves and replacing abrupt right angles and straight baffles—keeping only what improved airflow while remaining strictly printable without supports on commodity 3D printers. In the **Quad** design, we removed **22% of the ASA mass** (`429 g`, down from `1,944 g` to `1,516 g`), cut filtered peak temperature rise by **6.8%** (`−3.3°C`, to `68.8°C` at `560 W`), and lowered acoustic sound power by **38%** (`−2.1 dBA`, to `27.2 dBA` at `1.0 m`). *It turns out great architecture is also great thermal design.*

- **Compact `216.0 mm` Option B Architecture + `3.4 mm` Signal-Orange PETG Anti-Suck Filter-Guard Sandwich (`-21.1%` to `-27.6%` Real FDM Mass):** Trimmed `20 mm` of dead front-to-rear depth (`236 → 216 mm`), carved a `48`-segment cubic-Bezier S-curve rear-left alcove (recessing the `NA-FC1` flush inside the footprint), and replaced v2.2's bulky `16.8 mm` Bezel+Retainer with a `10.0 mm` zero-support assembly: **`6.6 mm` Black PETG-CF `cosh`-bellmouth Bezel + `3.4 mm` Signal-Orange PETG Filter-Guard Sandwich** (`91.2%` open anti-suck-in mesh preventing foam sag into fan blades, zero AMS swaps, exact same M4 bolts!). **`Duo` (`870.2 g`, `-27.6%`) and `Head` (`919.6 g`, `-23.4%`) each still print on ONE single `1 kg` spool**, and **`Quad` drops `-410 g` (`1,534.2 g`)!**
- **Consolidated 2-Fan Ecosystem (`Phanteks T30-120` + `ARCTIC P8`) & `31` Total STLs (`18` Desktop + `13` Tower):**
  - **`Duo` unified to `1× Phanteks T30 120×30 mm` (`128.0 mm` tall — `-16 mm` slimmer than v2.2's `144 mm` 140mm Duo!):** Shares the exact same `T30` fan & `M4 × 45 mm` bolt kit as `Quad` and `Head`, yet runs **`-1.73°C` cooler** (`64.39°C` +40 PPI) and quieter (`24.24 dBA`) than v2.2's larger `140 mm` Duo!
  - **Compact `84 mm` `Solo` (`1× ARCTIC P8 80×25 mm`, same fan as 12U Tower) is now thermally rock-solid on its own** (`68.34°C` bare / `72.92°C` +40 PPI / `75.66°C` 50% dust at **`18.44 / 19.34 dBA`**) — retiring the oversized `96 mm` `solo_92mm` variant cleanly (`35 → 27` STLs!).
- **Multi-Million-Solve GPU-Evolved 3D Interior (`3.75M+` CUDA Solves on `spark-1..3`):**
  - **16-Station 3D Swept Scimitar/Crescent Turbine Fins:** Dramatic floor-to-ceiling `(X, Z)` lean (`+9.4 to +10.7 mm`) + parabolic C-bow + alternating bay-to-bay S-wave counter-swirl + curved in-and-out `(Y, Z)` crescent trailing edges (up to `13 mm` scoop) + staggered leading edges — cutting turning pressure loss, breaking blade-pass tones (**`-1.89 to -2.59 dBA`**), and shaving `-44 g` on `Quad` with **`0.00 cm²` overhang** along the `+Y` print axis!
  - **Crease-Free 28-Station 3D Cove-Airfoil Entry Fairings + Organic S-Curved Variable-Height Floor & Counter-Inflected Ceiling Relief:** Unified sweeping `18 mm`-radius cove-airfoils (zero `90°` L-bracket seams) feeding progressive boundary-layer S-curved floor chevrons, counter-inflected upward-coffered `40°` ceiling soffits, and streamlined `2.67×` NACA-teardrop hydrofoil petal islands.
- **Bauhaus Exterior Craft & Pure Circular `Ø 4.4 mm` M4 Bolt Bores:** `38°` minimal diagonal top/bottom deck pinstripes (framed inside a `16 mm` smooth stacking perimeter), continuous `45°` horizontal V-grooves wrapping cleanly around the exterior S-curve alcove, matching staggered interior horizontal sidewall V-channels (`>= 5.5 mm` wall thickness), sleek continuous 32-segment M4 nut pods, **universal case-mounted French-cleat `NA-FC1` pockets on all 4 Desktop enclosures (`Solo`, `Duo`, `Head`, `Quad`)**, and **zero teardrop bolt holes** (validated by `slicer_ci.rs`'s real two-sided `<= 2.6 mm` micro-bore bridge physics + `14/14` Rust unit & gravity/orientation integration tests PASS!).

---

## 1. Stackable Desktop Series (`dgx_stack/`)

**Architectural compute for the desk — led by the flagship `2× Duo + MS-A2/Switch Head` stack.** Interlocking building blocks (`Solo`, `Duo` [primary], and `MS-A2 + Switch/NIC` Head-Unit — plus an optional monolithic `Quad` STL) scale from a single `140 W` node to a **`750 W` `4× DGX Spark + MS-A2 + 8-Port Switch` flagship stack (`2× Duo + Head`, `401.2 mm` H)** in one compact `241.2 × 216.0 mm` desk footprint. Stacking **`2× Duo`** instead of a single 4-bay chamber physically breaks vertical heat-stacking (**`62.4°C` bare / `64.4°C` +40 PPI, `-4.4°C` cooler than Quad!**), keeps **every body under `800 g` and `147 mm` tall** (1 spool per print, zero mid-print filament swaps, dramatically lower ASA warp risk), uses the exact same **1× `Phanteks T30-120` 3-pack**, and routes **one sleeved cord off the back of the desk** (`21/21` occlusion-verified zero-clip cables) — with zero supports, zero heat-set inserts, zero bendable clips, and honest `0.20 mm` perpendicular FDM layer craft.

### 16-Page Unified Monograph Catalog (`catalog/` — Desktop Stack + 12U DGX Tower)

<p align="center">
  <img src="catalog/CAT_01_cover_desk_reveal.jpg" alt="DGX Stack & Tower v2.5 — 16-Page Unified Monograph Cover & Wide Desk Reveal" width="100%">
</p>

| Full-Family 7-Unit Wind-Tunnel Thermal Lineup (incl. `12U Tower`) | Flagship Architecture & Compact `19.98 L` Dimensions |
| :---: | :---: |
| <a href="catalog/CAT_02_full_family_thermals_lineup.jpg"><img src="catalog/CAT_02_full_family_thermals_lineup.jpg" alt="Page 02 — Complete 7-Model Wind-Tunnel Thermal Lineup incl. 12U DGX Tower" width="100%"></a> | <a href="catalog/CAT_03_hero_architecture_dims.jpg"><img src="catalog/CAT_03_hero_architecture_dims.jpg" alt="Page 03 — Flagship Architecture & Compact 19.98 L Dimensions" width="100%"></a> |
| **Complete 6-Module / 2-Fan Family Matrix (`4.38 L` – `12.85 L` + `40.40 L` Tower)** | **Stackability & `45°` Pyramidal Interlock (`19.98 L` vs `20.84 L`)** |
| <a href="catalog/CAT_04_modular_family_matrix.jpg"><img src="catalog/CAT_04_modular_family_matrix.jpg" alt="Page 04 — All 6 Real Modules & 2-Fan Ecosystem" width="100%"></a> | <a href="catalog/CAT_05_stacking_and_interlock.jpg"><img src="catalog/CAT_05_stacking_and_interlock.jpg" alt="Page 05 — Stacking Configurations & 45-Degree Interlock" width="100%"></a> |
| **Signature Black ASA + Cool Gray Front + Signal-Orange Inner Guard** | **Internal Airflow II & III + Open `3×120` Fan Plenum** |
| <a href="catalog/CAT_06_colorways_swatch_spread.jpg"><img src="catalog/CAT_06_colorways_swatch_spread.jpg" alt="Page 06 — Four Print-Ready Colorways" width="100%"></a> | <a href="catalog/CAT_07_airflow_deep_dive_bento.jpg"><img src="catalog/CAT_07_airflow_deep_dive_bento.jpg" alt="Page 07 — Rear Exhaust Plumes, Horizontal Section A-A & Open Plenum" width="100%"></a> |
| **Tool-Free Filter Cleaning, M4 Fastening & Teardown** | **Rear I/O, Rigid Drop-In L-Hook Gate & `21/21` Wired Harness** |
| <a href="catalog/CAT_08_maintenance_fastening_teardown.jpg"><img src="catalog/CAT_08_maintenance_fastening_teardown.jpg" alt="Page 08 — Filter Cleaning, Captive M4 Fastening & Teardown" width="100%"></a> | <a href="catalog/CAT_09_rear_cable_and_io.jpg"><img src="catalog/CAT_09_rear_cable_and_io.jpg" alt="Page 09 — Rear Cable Management, Zero-Flex Drop-In Gate & Slide-On NA-FC1" width="100%"></a> |
| **0.20 mm FDM Layer Craft & Rust `v2.5` CI Verification Colophon** | **Before (`v2.2`) vs After (`v2.3`) Evolution, Trim & Internal Fairings** |
| <a href="catalog/CAT_10_craft_and_colophon.jpg"><img src="catalog/CAT_10_craft_and_colophon.jpg" alt="Page 10 — 0.20 mm FDM Layer Craft & Rust CI Verification Colophon" width="100%"></a> | <a href="catalog/CAT_11_v22_vs_v23_evolution.jpg"><img src="catalog/CAT_11_v22_vs_v23_evolution.jpg" alt="Page 11 — Before (v2.2) vs After (v2.3) Evolution, External Trim & Internal Fairings" width="100%"></a> |
| **`v2.5` Dual Flagships, `Duo Slim Vert` (`+X` Locks) & `735 W` Volumetric Sim** | **12U DGX Tower Architecture (`40.40 L` RackMate T2 · `750 W`)** |
| <a href="catalog/CAT_12_v25_duo_slim_and_flagship.jpg"><img src="catalog/CAT_12_v25_duo_slim_and_flagship.jpg" alt="Page 12 — v2.5 Duo Slim Top-Stand, Duo Slim Vert (+X Locks) & Marketed Flagship MS-A2 Bottom + 2x Duo Slim Top" width="100%"></a> | <a href="catalog/CAT_13_tower_12u_architecture.jpg"><img src="catalog/CAT_13_tower_12u_architecture.jpg" alt="Page 13 — 12U DGX Tower Architecture, 40.40 L Volume & Unified Engineering Spec" width="100%"></a> |
| **12U Tower (`40.40 L`) vs. Desktop Flagships (`19.98 L` / `20.84 L`) Thermals** | **12U Tower 100% M4 Everywhere, MS-A2 NIC Dock & Dual `40 PPI` Filters** |
| <a href="catalog/CAT_14_tower_12u_thermals_vs_stack.jpg"><img src="catalog/CAT_14_tower_12u_thermals_vs_stack.jpg" alt="Page 14 — 12U Tower Isolated 2U Tunnels & Head-to-Head vs Desktop Flagships" width="100%"></a> | <a href="catalog/CAT_15_tower_12u_m4_msa2_filters.jpg"><img src="catalog/CAT_15_tower_12u_m4_msa2_filters.jpg" alt="Page 15 — 12U Tower 100% M4 Fastening, MS-A2 PCIe NIC Dock & Dual 40 PPI Filters" width="100%"></a> |

<p align="center">
  <a href="catalog/CAT_16_full_ecosystem_master_spec.jpg"><img src="catalog/CAT_16_full_ecosystem_master_spec.jpg" alt="Page 16 — 12U Tower Rear 4-Post Cabling & Complete 9-Row Master Ecosystem Specification Matrix (Liters, Temps, Noise & ASA Dead-Fan Safety)" width="100%"></a>
</p>

### 12-Slide Unified Instagram Square Carousel (`catalog/instagram/` — `v2.5` Complete Family)

- Browse all 12 Retina `1440×1440` slides in [`catalog/instagram/`](catalog/instagram/): [`IG_01_cover.jpg`](catalog/instagram/IG_01_cover.jpg) (`19.98 L` Hero) · [`IG_03_duo_slim_and_vert.jpg`](catalog/instagram/IG_03_duo_slim_and_vert.jpg) (`6.24 L` & `5.96 L`) · [`IG_04_modular_family.jpg`](catalog/instagram/IG_04_modular_family.jpg) (All 6 Desktop Monoliths) · [`IG_06_wind_tunnel_thermals.jpg`](catalog/instagram/IG_06_wind_tunnel_thermals.jpg) (All 7 Models incl. `40.40 L` Tower) · [`IG_10_tower_12u_rack.jpg`](catalog/instagram/IG_10_tower_12u_rack.jpg) (`12U Tower`) · [`IG_11_stack_vs_tower.jpg`](catalog/instagram/IG_11_stack_vs_tower.jpg) (`19.98 L` vs `40.40 L` Showdown) · [`IG_12_v25_open_source_cta.jpg`](catalog/instagram/IG_12_v25_open_source_cta.jpg) (`45/45` STLs).

### 12-MP Hasselblad 6×6 Architectural Study (`dgx_stack/media/interior/`, `10`-Frame Curated Edit)

Ten curated **`12.0 MP` (`3464 × 3464`, `56 × 56 mm` Hasselblad 6×6 medium-format)** deep burnt-orange Cycles OptiX plates sequenced from inside the 3D scimitar blade canyon out to the full Bauhaus monolith — inspired by Antoni Gaudí’s Sagrada Família and evolved across `3.75M+` GPU iterations:

| `01` Inside the Fins: Back-Right Blade Canyon (`INT_01`) | `02` Organic Floor Relief & Hydrofoil Petals (`INT_02`) |
| :---: | :---: |
| <a href="dgx_stack/media/interior/INT_01_inside_fins_back_right_canyon_12mp.jpg"><img src="dgx_stack/media/interior/INT_01_inside_fins_back_right_canyon_12mp.jpg" alt="01 — Inside the 3D Scimitar Fin Canyon" width="100%"></a> | <a href="dgx_stack/media/interior/INT_02_floor_scurve_hydrofoil_petals_12mp.jpg"><img src="dgx_stack/media/interior/INT_02_floor_scurve_hydrofoil_petals_12mp.jpg" alt="02 — Organic Floor S-Chevrons and Hydrofoil Petals" width="100%"></a> |
| **`03` Monolithic Wing-Pillar & Fan Portal (`INT_03`)** | **`04` Counter-Swirl Chamber Perspective (`INT_04`)** |
| <a href="dgx_stack/media/interior/INT_03_monolithic_wing_pillar_entry_12mp.jpg"><img src="dgx_stack/media/interior/INT_03_monolithic_wing_pillar_entry_12mp.jpg" alt="03 — Monolithic Wing-Pillar and Fan Portal Entry" width="100%"></a> | <a href="dgx_stack/media/interior/INT_04_bay1_counterswirl_down_chamber_12mp.jpg"><img src="dgx_stack/media/interior/INT_04_bay1_counterswirl_down_chamber_12mp.jpg" alt="04 — Bay 1 Counter-Swirl Down-Chamber Perspective" width="100%"></a> |
| **`05` Across the Fins: Front Cutaway Rake (`INT_05`)** | **`06` Upward Plenum Vaults (`INT_06`)** |
| <a href="dgx_stack/media/interior/INT_05_across_fins_left_to_right_rake_12mp.jpg"><img src="dgx_stack/media/interior/INT_05_across_fins_left_to_right_rake_12mp.jpg" alt="05 — Across-the-Fins Front Cutaway Rake" width="100%"></a> | <a href="dgx_stack/media/interior/INT_06_upward_plenum_vaults_12mp.jpg"><img src="dgx_stack/media/interior/INT_06_upward_plenum_vaults_12mp.jpg" alt="06 — Upward Plenum Vaults" width="100%"></a> |
| **`07` Orthographic Elevation: All 4 Chambers (`INT_07`)** | **`08` Orthographic YZ Centerline Section (`INT_08`)** |
| <a href="dgx_stack/media/interior/INT_07_rear_straight_down_all_4_chambers_12mp.jpg"><img src="dgx_stack/media/interior/INT_07_rear_straight_down_all_4_chambers_12mp.jpg" alt="07 — Rear Straight-Down Elevation of All 4 Chambers" width="100%"></a> | <a href="dgx_stack/media/interior/INT_08_cross_section_x0_yz_sinuous_blades_12mp.jpg"><img src="dgx_stack/media/interior/INT_08_cross_section_x0_yz_sinuous_blades_12mp.jpg" alt="08 — Exact X=0 YZ Centerline Cross-Section" width="100%"></a> |
| **`09` Orthographic Top-Down Plan Section (`INT_09`)** | **`10` Full Monolith Reveal (`INT_10`)** |
| <a href="dgx_stack/media/interior/INT_09_topdown_horizontal_section_bay1_12mp.jpg"><img src="dgx_stack/media/interior/INT_09_topdown_horizontal_section_bay1_12mp.jpg" alt="09 — Top-Down Horizontal Plan Section of Bay 1" width="100%"></a> | <a href="dgx_stack/media/interior/INT_10_monolith_cathedral_lantern_12mp.jpg"><img src="dgx_stack/media/interior/INT_10_monolith_cathedral_lantern_12mp.jpg" alt="10 — Quad Monolith Reveal with Cubic-Bezier Alcove" width="100%"></a> |

### Complete Per-Product & All-Stack-Config Technical Fit-Test Suite (`slr:fit_tests` DAG Node — `20` Plates)

Generated directly from exported `v2.5` STLs by [`pipeline/slr/render_fit_test_suite.py`](pipeline/slr/render_fit_test_suite.py) and sharded across `spark-1..4` via [`hardware_dag.json`](hardware_dag.json) (`slr:fit_tests`) — covering **every single model** (`Solo`, `Duo Classic`, `Duo Slim`, `Duo Slim Vert`, `Quad`, `MS-A2 Base/Head`, `12U Tower`) and **every single stacking configuration** (`0` wall-clipping cables):

| Assembled + Hardware + Routed Wires | Exploded Drop-In / Interlock Fit |
| :---: | :---: |
| <a href="dgx_stack/media/fit_tests/FIT_01_solo80_assembled_wires.jpg"><img src="dgx_stack/media/fit_tests/FIT_01_solo80_assembled_wires.jpg" alt="Solo Assembled + Wires" width="100%"></a><br>**Solo (`1× GB10`, `84 mm` H, `80mm` P8)** | <a href="dgx_stack/media/fit_tests/FIT_02_solo80_exploded_dropin.jpg"><img src="dgx_stack/media/fit_tests/FIT_02_solo80_exploded_dropin.jpg" alt="Solo Exploded Rigid Drop-In" width="100%"></a><br>**Solo Exploded Drop-In Fit (`615 g`)** |
| <a href="dgx_stack/media/fit_tests/FIT_05_duo_assembled_wires.jpg"><img src="dgx_stack/media/fit_tests/FIT_05_duo_assembled_wires.jpg" alt="Duo Classic Assembled + Wires" width="100%"></a><br>**Duo Classic (`duo_classic/`, `128 mm` H, `1× T30`)** | <a href="dgx_stack/media/fit_tests/FIT_06_duo_exploded_dropin.jpg"><img src="dgx_stack/media/fit_tests/FIT_06_duo_exploded_dropin.jpg" alt="Duo Classic Exploded Rigid Drop-In" width="100%"></a><br>**Duo Classic Exploded Drop-In Fit (`870 g` — 1 Spool!)** |
| <a href="dgx_stack/media/fit_tests/FIT_13_duo_slim_assembled_wires.jpg"><img src="dgx_stack/media/fit_tests/FIT_13_duo_slim_assembled_wires.jpg" alt="Duo Slim Interlocking Top-Stand Assembled + Wires" width="100%"></a><br>**Duo Slim (`duo_slim/`, `6.24 L`, `STACK_PINS_XY`)** | <a href="dgx_stack/media/fit_tests/FIT_14_duo_slim_exploded_dropin.jpg"><img src="dgx_stack/media/fit_tests/FIT_14_duo_slim_exploded_dropin.jpg" alt="Duo Slim Exploded Drop-In Fit" width="100%"></a><br>**Duo Slim Exploded Drop-In Fit (`798 g` — 1 Spool!)** |
| <a href="dgx_stack/media/fit_tests/FIT_15_duo_slim_vert_assembled_wires.jpg"><img src="dgx_stack/media/fit_tests/FIT_15_duo_slim_vert_assembled_wires.jpg" alt="Duo Slim Vert Fan-Up Assembled + Wires" width="100%"></a><br>**Duo Slim Vert (`duo_slim_vert/`, `5.96 L`, `+X` Locks)** | <a href="dgx_stack/media/fit_tests/FIT_16_duo_slim_vert_exploded_dropin.jpg"><img src="dgx_stack/media/fit_tests/FIT_16_duo_slim_vert_exploded_dropin.jpg" alt="Duo Slim Vert Exploded Vertical Drop-In" width="100%"></a><br>**Duo Slim Vert Exploded Vertical `-X` Lift & `+Y` Pull (`777 g`)** |
| <a href="dgx_stack/media/fit_tests/FIT_07_quad_assembled_wires.jpg"><img src="dgx_stack/media/fit_tests/FIT_07_quad_assembled_wires.jpg" alt="Quad Assembled + Wires" width="100%"></a><br>**Quad (`4× GB10`, `2× T30`, Alcove `NA-FC1`)** | <a href="dgx_stack/media/fit_tests/FIT_08_quad_exploded_dropin.jpg"><img src="dgx_stack/media/fit_tests/FIT_08_quad_exploded_dropin.jpg" alt="Quad Exploded Rigid Drop-In" width="100%"></a><br>**Quad Exploded Drop-In Fit (`1,534 g`)** |
| <a href="dgx_stack/media/fit_tests/FIT_09_head_msa2_switch_assembled_wires.jpg"><img src="dgx_stack/media/fit_tests/FIT_09_head_msa2_switch_assembled_wires.jpg" alt="MS-A2 + Switch Base/Head Assembled + Wires" width="100%"></a><br>**MS-A2 + PCIe NIC + Switch Base/Head (`1× T30`)** | <a href="dgx_stack/media/fit_tests/FIT_10_head_msa2_switch_exploded_dropin.jpg"><img src="dgx_stack/media/fit_tests/FIT_10_head_msa2_switch_exploded_dropin.jpg" alt="MS-A2 + Switch Exploded Drop-In" width="100%"></a><br>**MS-A2 Base/Head Exploded + Switch Tray (`920 g`)** |
| <a href="dgx_stack/media/fit_tests/FIT_17_stack_msa2_base_2x_duo_slim_wired_fit.jpg"><img src="dgx_stack/media/fit_tests/FIT_17_stack_msa2_base_2x_duo_slim_wired_fit.jpg" alt="Flagship A: MS-A2 Base + 2x Duo Slim Top Wired Fit" width="100%"></a><br>**Flagship A: `MS-A2 Base + 2× Duo Slim` (`21/21` Wired)** | <a href="dgx_stack/media/fit_tests/FIT_18_stack_msa2_base_2x_duo_slim_exploded_interlock.jpg"><img src="dgx_stack/media/fit_tests/FIT_18_stack_msa2_base_2x_duo_slim_exploded_interlock.jpg" alt="Flagship A Exploded Interlock Fit" width="100%"></a><br>**Flagship A Exploded `45°` Pyramidal Interlock (`398 mm`)** |
| <a href="dgx_stack/media/fit_tests/FIT_19_stack_2x_duo_classic_msa2_top_wired_fit.jpg"><img src="dgx_stack/media/fit_tests/FIT_19_stack_2x_duo_classic_msa2_top_wired_fit.jpg" alt="Flagship B: 2x Duo Classic + MS-A2 Top Wired Fit" width="100%"></a><br>**Flagship B: `2× Duo Classic + MS-A2 Top` (`21/21` Wired)** | <a href="dgx_stack/media/fit_tests/FIT_20_stack_3x_duo_classic_840w_fit.jpg"><img src="dgx_stack/media/fit_tests/FIT_20_stack_3x_duo_classic_840w_fit.jpg" alt="3x Duo Classic 840W Vertical Tower Fit" width="100%"></a><br>**`3× Duo Classic` (`840 W`, `6× GB10`) Clean Vertical Tower** |
| <a href="dgx_stack/media/fit_tests/FIT_21_stack_solo_and_duo_combos_fit.jpg"><img src="dgx_stack/media/fit_tests/FIT_21_stack_solo_and_duo_combos_fit.jpg" alt="Entry and Mid Stacking Combos Fit" width="100%"></a><br>**Entry/Mid Stacks (`2×Solo / Duo+Solo / Duo+MS-A2 / MS-A2+Slim`)** | <a href="dgx_stack/media/fit_tests/FIT_22_stack_quad_plus_msa2_top_fit.jpg"><img src="dgx_stack/media/fit_tests/FIT_22_stack_quad_plus_msa2_top_fit.jpg" alt="Quad + MS-A2 Top Wired Fit" width="100%"></a><br>**`Quad + MS-A2 Top` (`735 W`, `21` Wired)** |
| <a href="dgx_stack/media/fit_tests/FIT_11_stack_configs_fit_comparison.jpg"><img src="dgx_stack/media/fit_tests/FIT_11_stack_configs_fit_comparison.jpg" alt="Desktop Multi-Stack Fit Comparison" width="100%"></a><br>**All 4 Primary Stacks (`Solo+MS-A2 / Flagship A / Flagship B / Quad+MS-A2`)** | <a href="dgx_tower/media/fit_tests/FIT_12_tower_gb10_msa2_exploded_fit.jpg"><img src="dgx_tower/media/fit_tests/FIT_12_tower_gb10_msa2_exploded_fit.jpg" alt="12U Tower GB10 + MS-A2 Exploded Fit" width="100%"></a><br>**12U Tower `GB10` & `MS-A2 + PCIe NIC` Exploded Fit** |

### Release `v2.5` Keynote Film & 3D Thermal Simulation Videos (`1080p @ 24fps`)

https://github.com/JeremiahR/dgxtower/raw/main/dgx_stack/media/videos/dgx_v25_release_1080p.mp4

- [**Release `v2.5` 90-second Keynote Film** — ecosystem recap (Tower, Stack, Thermals), Duo Slim (`6.24 L`), Duo Slim Vert (`5.96 L`), new wired `MS-A2 Base + 2× Duo Slim` stack (`19.98 L`), Solo (`4.38 L`) & full 7-product family pan-out (`dgx_stack/media/videos/dgx_v25_release_1080p.mp4`, `1m 31s`)](https://github.com/JeremiahR/dgxtower/raw/main/dgx_stack/media/videos/dgx_v25_release_1080p.mp4)
- [DGX Stack `v2.4` deep-dive thermal film — heat problem, rear-pull comparison, side-push aerodynamics & 750 W stacked simulation (`dgx_stack/media/videos/dgx_stack_launch_1080p.mp4`, `1m 59s`)](https://github.com/JeremiahR/dgxtower/raw/main/dgx_stack/media/videos/dgx_stack_launch_1080p.mp4)
- [3-column 280 W simulated thermal soak (`dgx_stack/media/videos/dgx_duo_280w_thermal_soak_1080p.mp4`)](https://github.com/JeremiahR/dgxtower/raw/main/dgx_stack/media/videos/dgx_duo_280w_thermal_soak_1080p.mp4)
- [16-Page Unified Hardware Monograph Catalog (`catalog/CAT_01_cover_desk_reveal.jpg` – `CAT_16_full_ecosystem_master_spec.jpg`)](catalog/CAT_01_cover_desk_reveal.jpg)
- [12-Slide Unified Instagram Square Carousel (`instagram/IG_01_cover.jpg` – `IG_12_v25_open_source_cta.jpg`)](catalog/instagram/IG_01_cover.jpg)
- [Full Desktop Parts List, M4 Bolt Schedule & Real ASA BOM (`dgx_stack/docs/PARTS_LIST_BOM.md`)](dgx_stack/docs/PARTS_LIST_BOM.md)

<p align="center">
  <img src="dgx_stack/media/figures/fig2_ortho_section_dimensions.png" alt="True Orthographic Cross-Sections Sliced from v2.3 Production STLs" width="100%">
</p>

### Live Rust `dgx-ci` 3D Voxelized CHT & Psychoacoustics Scorecard (`24°C` Ambient, SHA-256 `8eaaa8fac80d1965`)

Measured directly on the exported `v2.5` production STL meshes (`dx = 2.0 mm` 3D CHT + `RPM⁵` psychoacoustics; full evolutionary optimization artifacts in [`dgx_stack/docs/`](dgx_stack/docs/)):

| Configuration | Load | Fan (`2-SKU Ecosystem`) | Bare CFM / Die | `+40 PPI` CFM / Die | `50%` Dust Die | Rust CI Noise (`1.0 m`) | Real FDM Mass |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| Bare `2×` stack (no fans) | `280 W` | None | `85.0°C` *(74.2%)* | — | Throttles | Passive | — |
| Conventional side-pull duct | `280 W` | `120×25 mm` | `89.7°C` *(est)* | — | `47.7%` leak | `23.2 dBA` | — |
| **Solo** (`solo/`, `84.0 mm` H) | `140 W` | `1× 80×25` ARCTIC P8 (`85%`) | `18.9` / **`68.35°C`** | `14.9` / **`72.93°C`** (`-4.84`) | **`75.67°C`** (`-6.14`) | **`18.44 dBA`** (`19.34` +F) | **`614.9 g`** (`1×` spool) |
| **Duo Slim `v2.5` [Interlocking / 6.24 L]** (`duo_slim/`) | `280 W` | `1× 120×30` Phanteks T30 (`75%`) | `43.0` / **`64.83°C`** | `37.8` / **`66.99°C`** (`STACK_PINS_XY`!) | **`68.40°C`** | **`23.27 dBA`** (`24.01` +F) | **`797.7 g`** (`1×` spool!) |
| **Duo Slim Vert `v2.5` [Fan-Up +X Locks]** (`duo_slim_vert/`) | `280 W` | `1× 120×30` Phanteks T30 (`75%`) | `42.9` / **`63.54°C`** | `37.7` / **`65.62°C`** *(chimney `-6.7°C`!)* | **`66.99°C`** | **`23.28 dBA`** (`24.02` +F) | **`777.3 g`** (`+Vert NA-FC1`) |
| **Duo Classic [Clean Tower]** (`duo_classic/`, `128 mm` H) | `280 W` | `1× 120×30` Phanteks T30 (`75%`) | `43.2` / **`62.35°C`** | `37.9` / **`64.39°C`** (`-1.73`) | **`65.73°C`** (`-1.96`) | **`23.49 dBA`** (`24.24` +F) | **`870.2 g`** (`1×` spool!) |
| **Flagship A (Hero): `MS-A2 Base + 2× Duo Slim Top`** | `735 W` | `3× 120×30` Phanteks T30 (`75%`) | `150.2` / **`64.83°C`** | `126.5` / **`66.99°C`** (`21/21` wired!) | **`68.40°C`** | **`27.5 dBA`** (`28.3` +F) | **`3×` 1-spool prints!** |
| **Flagship B (Tower): `2× Duo Classic + MS-A2 Top`** | `735 W` | `3× 120×30` Phanteks T30 (`75%`) | `150.6` / **`63.36°C`** | `126.7` / **`66.30°C`** (`401 mm` flush!) | **`68.00°C`** | **`27.6 dBA`** (`28.4` +F) | **`3×` 1-spool prints!** |
| **MS-A2 + Switch Base/Head** (`msa2_switch_head/`) | `175 W` | `1× 120×30` Phanteks T30 (`75%`) | `64.2` / **`63.36°C`** | `50.9` / **`66.30°C`** (`-3.68`) | **`68.00°C`** (`-4.38`) | **`20.68 dBA`** (`21.60` +F) | **`919.6 g`** (`1×` spool!) |
| *Quad (Optional Monolith)* (`quad/`, `246.6 mm`) | `560 W` | `2× 120×30` Phanteks T30 (`75%`) | `84.5` / `66.59°C` | `74.4` / `68.78°C` (`-3.26`) | `70.21°C` (`-3.79`) | `26.44 dBA` (`27.16` +F) | `1,534.2 g` (`>1 kg` swap) |

### Zero-Support Printing (`32 / 32` Desktop STLs Pre-Oriented & Rust CI-Audited)

Every STL in [`dgx_stack/stls/`](dgx_stack/stls/) is **pre-oriented flat on the build plate (`Z = 0`, `+Z` up)** — drag directly into Bambu Studio, OrcaSlicer, or PrusaSlicer and slice without rotating. All `32` Desktop files (`45` total incl. Tower — with the right `NA-FC1` remote clip cloned straight into EVERY enclosure folder!) are watertight, fit straight on a `250 × 250 × 250 mm` bed (`max 249.8 mm`), and pass the Rust `dgx-ci` `0.20 mm` layer-by-layer gate with **`0` floating mid-air islands and `0` thin-air cantilevers**.

**Recommended local-printable colorway (zero mid-print filament swaps!):** **Matte Gray ASA** (`Tg ≈ 100°C`) Body + **Signal-Orange PETG** `3.4 mm` Filter-Guard Sandwich + **Matte Black PETG-CF** (`Tg ≈ 80°C`) Outer Bezel & Rear Gate. Slice at `0.20 mm` layers, `3` walls, `18%` gyroid infill, **supports OFF** (optional `5 mm` outer brim on tall ASA bodies). Do not use PLA.

| Folder | Files | Included Parts (`Z = 0`, `+Z` Up, `0` Supports, `38°` Top/Bot Pinstripes, Right `NA-FC1` Clip Cloned Inside!) |
| :--- | :---: | :--- |
| [`dgx_stack/stls/solo/`](dgx_stack/stls/solo/) | `5` | Compact `1×` GB10 Body (`84 mm` H, `80mm` P8, `38°` top/bot pinstripes), `6.6 mm` Bellmouth Bezel, `3.4 mm` Orange Anti-Suck Filter-Guard, Rigid Drop-In Rear Gate + cloned `NA-FC1` Clip (`614.9 g`) |
| [`dgx_stack/stls/duo_classic/`](dgx_stack/stls/duo_classic/) | `5` | **Unified Stackable Clean Tower Duo (`128 mm` H, `6.67 L`, `1× 120mm` T30, `38°` top/bot pinstripes):** Body, Bellmouth Bezel, Orange Filter-Guard, Rigid Drop-In Rear Gate + cloned `NA-FC1` Clip (`870.2 g` — **1 spool!**) |
| [`dgx_stack/stls/duo_slim/`](dgx_stack/stls/duo_slim/) | `5` | **`v2.5` Interlocking Top-Stand Duo Slim (`6.24 L`, `797.7 g` — 1 spool!):** 2,500-gen evolved `7×` scimitar fins + S-lattice, **`38°` top & bottom pinstripes**, **exact `STACK_PINS_XY` `45°` pyramidal feet + top sockets** (locks directly onto `MS-A2 Base` & `2×` stack!), Bezel + Orange Guard + `-Z`-gravity Rear Gate + cloned `NA-FC1` Clip |
| [`dgx_stack/stls/duo_slim_vert/`](dgx_stack/stls/duo_slim_vert/) | `5` | **`v2.5` Dedicated Vertical Fan-Up Side-Mount Duo Slim Vert (`5.96 L`, `777.3 g`):** **`4×` `41°` `+X` bottom feet**, **`38°` pinstripes on both side facades**, Bezel + Orange Guard + **RE-ORIENTED `+X`-GRAVITY Vertical Rear Gate & Vertical `NA-FC1` Remote Clip (`38.5 mm³` lock each!)** |
| [`dgx_stack/stls/quad/`](dgx_stack/stls/quad/) | `5` | `4×` GB10 Monolith Body (`246.6 mm` H, `2× 120mm` T30, `38°` top/bot pinstripes), Bellmouth Bezel, Orange Filter-Guard, Rigid Drop-In Rear Gate + cloned `NA-FC1` Clip (`1,534.2 g`) |
| [`dgx_stack/stls/msa2_switch_head/`](dgx_stack/stls/msa2_switch_head/) | `6` | Stackable `MS-A2 + Switch/NIC` Base/Head (`144 mm` H, `1× 120mm` T30, `38°` top/bot pinstripes), Bellmouth Bezel, Orange Filter-Guard, Open-Port Rear Gate, Ventilated Switch Tray + cloned `NA-FC1` Clip (`919.6 g` — **1 spool!**) |
| [`dgx_stack/stls/optional/`](dgx_stack/stls/optional/) | `1` | Canonical Horizontal Rigid `45°` French-Cleat `Noctua NA-FC1` Rear Clip (`10.7 g`, `0.00 cm²` overhang — also pre-cloned into every horizontal folder above; `duo_slim_vert/` ships its own `+X`-gravity vertical clip!) |

<p align="center">
  <img src="dgx_stack/media/figures/fig1_overhang_and_print_proof.png" alt="27-STL FDM Overhang-Angle Distribution and Zero-Support Printability Audit" width="100%">
</p>

<p align="center">
  <img src="dgx_stack/media/figures/fig3_pq_filter_and_evolution.png" alt="Desktop 2-Fan P-Q Operating Points, Expanded 40 PPI Filter Impedance and 500/1000-Gen Ablations" width="100%">
</p>

<p align="center">
  <img src="dgx_stack/media/figures/fig4_rust_ci_water_air_thermal_fields.png" alt="Deterministic Rust dgx-ci Voxelized Fluid Streamlines, Water Continuity and 3D CHT Temperature Fields" width="100%">
</p>

---

## 2. 12U 10-Inch Rack System (`dgx_tower/`, `40.40 L` · `750 W`)

Full 12U RackMate T2 architectural spreads (`CAT_13`–`CAT_16`) are unified directly inside the repo-root **[16-Page Monograph Catalog (`catalog/`)](catalog/CAT_13_tower_12u_architecture.jpg)** and **[12-Slide Instagram Carousel (`catalog/instagram/`)](catalog/instagram/IG_10_tower_12u_rack.jpg)** with identical verified Liters (`40.40 L` vs `19.98 L` Desktop Flagship), thermal (`60.3°C` bare / `64.0°C` +40 PPI GB10; `61.8°C` / `65.9°C` MS-A2), acoustic (`26.5` / `28.1 dBA`), and ASA dead-fan (`67.5°C` wall) telemetry.

| 12U Architecture (`40.40 L`) & Thermals (`CAT_13`–`CAT_14`) | 100% M4, MS-A2 NIC Dock & Master Spec (`CAT_15`–`CAT_16`) |
| :---: | :---: |
| <a href="catalog/CAT_13_tower_12u_architecture.jpg"><img src="catalog/CAT_13_tower_12u_architecture.jpg" alt="12U DGX Tower Architecture & 40.40 L Engineering Spec" width="100%"></a> | <a href="catalog/CAT_14_tower_12u_thermals_vs_stack.jpg"><img src="catalog/CAT_14_tower_12u_thermals_vs_stack.jpg" alt="12U Tower Thermals vs Desktop Flagships" width="100%"></a> |
| <a href="catalog/CAT_15_tower_12u_m4_msa2_filters.jpg"><img src="catalog/CAT_15_tower_12u_m4_msa2_filters.jpg" alt="12U Tower 100% M4, MS-A2 NIC Dock & Dual 40 PPI Filters" width="100%"></a> | <a href="catalog/CAT_16_full_ecosystem_master_spec.jpg"><img src="catalog/CAT_16_full_ecosystem_master_spec.jpg" alt="12U Tower Rear Cabling & Complete 9-Row Master Ecosystem Spec" width="100%"></a> |

### Technical Flyaround & 3D Thermal Video (`1080p @ 24fps`, `40s`)

https://github.com/JeremiahR/dgxtower/raw/main/dgx_tower/media/videos/dgxtower_launch_1080p.mp4

- [12U Tower technical flyaround & 3D thermal flow (`dgx_tower/media/videos/dgxtower_launch_1080p.mp4`)](https://github.com/JeremiahR/dgxtower/raw/main/dgx_tower/media/videos/dgxtower_launch_1080p.mp4)
- [3-column 750 W thermal soak video (`dgx_tower/media/videos/06_VIDEO_SATURATION_THERMAL_SOAK_1080p.mp4`)](https://github.com/JeremiahR/dgxtower/raw/main/dgx_tower/media/videos/06_VIDEO_SATURATION_THERMAL_SOAK_1080p.mp4)
- [Parts list / 100% M4 BOM (`dgx_tower/docs/PARTS_LIST_BOM.md`)](dgx_tower/docs/PARTS_LIST_BOM.md)
- [Engineering report (`dgx_tower/docs/ENGINEERING_REPORT.md`)](dgx_tower/docs/ENGINEERING_REPORT.md)

<p align="center">
  <img src="dgx_tower/media/renders/sci_01_tower_printbed_overhang_proof.jpg" alt="12U Rack Tower Calibrated 250x250mm Print-Bed Overhang Proof" width="100%">
</p>

### Live Rust `dgx-ci` `750.1 W` Thermal & Acoustic Performance (`10× ARCTIC P8 @ 75% PWM`)

| Configuration | Bare CFM / Die | `+40 PPI` CFM / Die | `50%` Dust Die | Rust CI `10×` Noise (`1.0 m`) |
| :--- | :---: | :---: | :---: | :---: |
| Bare shelves (no fans) | `85.0°C` *(throttles @ 24m)* | — | Throttles | Passive |
| Open front fan trays (no shrouds) | `85.0°C` *(throttles @ 52m)* | — | Throttles | `27.7 dBA` |
| **v2.3 `12U GB10` Shroud (`×4`)** | `30.0` / **`60.32°C`** (`-1.39`) | `22.9` / **`63.98°C`** (`-2.17`) | **`66.14°C`** (`-2.56`) | **`26.53 dBA`** (`28.13` +40P, `10×` total!) |
| **v2.3 `12U MS-A2` Shroud (`×1`)** | `31.1` / **`61.76°C`** (`-1.78`) | `23.4` / **`65.85°C`** (`-2.71`) | **`68.24°C`** (`-3.15`) | `19.31 dBA` bay (`20.90` +40P) |

<p align="center">
  <img src="dgx_tower/media/figures/fig1_tower_saturation_and_filter_pq.png" alt="12U Rack 750.1 W Saturation Soak and v2.3 40 PPI Filter P-Q Trade-Off" width="100%">
</p>

### 12U Penthouse SLR Plates (`dgx_tower/media/renders/T01..T08`)

| Front 12U Hero (`T01`) | Full-Cabled Rear (`T03`, 0 Clips) | MS-A2 + PCIe NIC Slide-Out (`T04`) | Dual `40 PPI` Filters (`T06`) |
| :---: | :---: | :---: | :---: |
| <a href="dgx_tower/media/renders/T01_tower_hero_front_34_slr.jpg"><img src="dgx_tower/media/renders/T01_tower_hero_front_34_slr.jpg" alt="12U Tower Front 3/4 Hero SLR" width="100%"></a> | <a href="dgx_tower/media/renders/T03_tower_rear_full_cabled_slr.jpg"><img src="dgx_tower/media/renders/T03_tower_rear_full_cabled_slr.jpg" alt="12U Tower Full-Cabled Rear SLR" width="100%"></a> | <a href="dgx_tower/media/renders/T04_tower_msa2_nic_slideout_slr.jpg"><img src="dgx_tower/media/renders/T04_tower_msa2_nic_slideout_slr.jpg" alt="12U Tower MS-A2 + PCIe NIC Slide-Out SLR" width="100%"></a> | <a href="dgx_tower/media/renders/T06_tower_40ppi_filters_compare_slr.jpg"><img src="dgx_tower/media/renders/T06_tower_40ppi_filters_compare_slr.jpg" alt="12U Tower Side-by-Side 40 PPI Filters SLR" width="100%"></a> |

### 12U Rack STLs (`dgx_tower/stls/`, `13 / 13` Pre-Oriented, 100% M4 & Zero-Support CI-Verified, `~2.53 kg` Base ASA)

| STL File | Qty | Build-Plate Orientation (`Z = 0`, `+Z` Up) | Notes |
| :--- | :---: | :--- | :--- |
| [`dgx_tower/stls/GB10_Airflow_Case_Body.stl`](dgx_tower/stls/GB10_Airflow_Case_Body.stl) | `×4` | Front face flat on bed | `199 × 88 × 210 mm`; `0.03 cm²` `> 48°`; pure circular M4 bores, mirrored floor + coffered ceiling relief, 14× captive M4 nut slots, shared `Z=78.5 mm` rear bosses |
| [`dgx_tower/stls/GB10_Airflow_Case_Rear_LockBar.stl`](dgx_tower/stls/GB10_Airflow_Case_Rear_LockBar.stl) | `×4` | Bottom chin flat on bed | `0.00 cm²` `> 48°`; `M4 × 20 mm` captive lockbar (`+1.91 mm` nut exit protrusion) |
| [`dgx_tower/stls/MSA2_Airflow_Case_Body.stl`](dgx_tower/stls/MSA2_Airflow_Case_Body.stl) | `×1` | Front face flat on bed | `205 × 88 × 216 mm`; `0.06 cm²` `> 48°`; `52.0 mm` bay clears MS-A2 + feet + low-profile PCIe x16 NIC, pure circular M4 bores, mirrored floor/ceiling relief |
| [`dgx_tower/stls/MSA2_Airflow_Case_Rear_LockBar.stl`](dgx_tower/stls/MSA2_Airflow_Case_Rear_LockBar.stl) | `×1` | Bottom chin flat on bed | `0.00 cm²` `> 48°`; `184 × 49 mm` unobstructed rear I/O + 19V DC-IN + PCIe NIC window (`M4 × 20 mm`) |
| [`dgx_tower/stls/SHARED_Front_Fan_LockPlate_LinearSlots.stl`](dgx_tower/stls/SHARED_Front_Fan_LockPlate_LinearSlots.stl) | `×5` | Outer louver face flat on bed | `0.00 cm²` `> 48°`; `80%` open louvers + revolved `cosh` catenary bellmouth (`254 mm` EIA width) |
| [`dgx_tower/stls/ROUTER_TL-SG108_1U_RackMount.stl`](dgx_tower/stls/ROUTER_TL-SG108_1U_RackMount.stl) | `×1` | Front faceplate flat on bed | `0.00 cm²` `> 48°`; 1U TL-SG108 mount w/ `30.5 mm` front DC-plug bay, side cord exit portals & open rear `8× RJ45` |
| [`dgx_tower/stls/FAN_CONTROLLER_Noctua_NA-FC1_1U_RackMount.stl`](dgx_tower/stls/FAN_CONTROLLER_Noctua_NA-FC1_1U_RackMount.stl) | `×1` | Front faceplate flat on bed | `0.00 cm²` `> 48°`; 1U mount + retention clip for Noctua NA-FC1 (`254 mm` EIA width) |
| [`dgx_tower/stls/OPTIONAL_Front_Plate_BehindFan_Base.stl`](dgx_tower/stls/OPTIONAL_Front_Plate_BehindFan_Base.stl) + [`Collar.stl`](dgx_tower/stls/OPTIONAL_Front_Plate_BehindFan_Collar.stl) | *Opt* | Both halves flat on bed | `0.00 cm²` `> 48°`; 2-piece behind-fan `40 PPI` filter plate w/ catenary bellmouth |
| [`dgx_tower/stls/OPTIONAL_BehindFan_40PPI_Foam_Cage.stl`](dgx_tower/stls/OPTIONAL_BehindFan_40PPI_Foam_Cage.stl) | *Opt* | Rear grid flat on bed | `0.00 cm²` `> 48°`; foam retention cage (`×2` per bay, `75×75×9.4 mm` pad) |
| [`dgx_tower/stls/OPTIONAL_Front_Plate_FrontCassette_Filter.stl`](dgx_tower/stls/OPTIONAL_Front_Plate_FrontCassette_Filter.stl) | *Opt* | Outer louver face flat on bed | `0.00 cm²` `> 48°`; bolt-on front slide-out `40 PPI` cassette bezel w/ catenary bellmouth (`5× M4×30 SHCS`) |
| [`dgx_tower/stls/OPTIONAL_SHARED_Rear_Rail_Bracket_Left.stl`](dgx_tower/stls/OPTIONAL_SHARED_Rear_Rail_Bracket_Left.stl) / [`Right.stl`](dgx_tower/stls/OPTIONAL_SHARED_Rear_Rail_Bracket_Right.stl) | *Opt* | Arm flat on bed | `0.00 cm²` `> 48°`; identical Left/Right M4 brackets fitting BOTH `GB10` and `MS-A2` bodies (`Y = 214 / 240 / 264 mm` RackMate T2 rear posts) |

---

## 3. Psychoacoustics & Octave-Band Spectral CI (`dgx-ci verify-acoustics`)

Every enclosure's fan operating point is verified deterministically in [`engine/src/acoustics.rs`](engine/src/acoustics.rs) using `RPM⁵` sound-power scaling, Darcy-Forchheimer `40 PPI` static-pressure loading shifts, 8-band octave spectra (`63 Hz – 8 kHz`), blade-pass frequency (BPF) checks, and incoherent multi-fan summation (`6 / 6` enclosures PASS `<= 28.0 dBA` bare / `<= 30.0 dBA` `+40 PPI` @ `1.0 m`):

<p align="center">
  <img src="dgx_stack/media/figures/fig6_acoustics_and_spectral_ci.png" alt="Deterministic Rust Psychoacoustic CI: Octave-Band SPL, 40 PPI Filter Shift and RPM^5 Sweep" width="100%">
</p>

---

## 3B. 3D-Printed Enclosure Wall Heating & Total Fan-Failure Safety (`dgx-ci verify-physics`)

Every 2.0 mm voxel of the printed shell (`CellKind::EnclosureSolid`, `K_ASA = 0.18 W/m·K`) is solved in coupled 3D CHT alongside a deterministic **total external fan-failure (`0 CFM` stalled rotor) safety audit** in [`engine/src/fluid_thermal.rs`](engine/src/fluid_thermal.rs) and enforced by `test_printed_wall_heat_and_fan_failure_safety`:

- **Normal Full-Load Operation (`24°C` ambient):** Mean printed walls sit at `27.1–30.5°C`, with the warmest rear exhaust ribs peaking at `42.2–50.4°C` bare (`46.4–55.6°C` with a 50%-clogged 40 PPI dust filter). Notice `1× Solo` at 50% dust reaches `55.6°C` — already exceeding **PLA's `55°C` HDT**.
- **Complete External Fan Failure (`0 CFM`):** Silicon hits `85°C` firmware throttle in **`4.0–9.3 min`** and throttles power down to `45–63%` (`86%` on MS-A2 Head). Peak printed contact walls plateau at **`67.5–73.8°C`** during a sustained throttled soak — or **`74.7–82.0°C`** even under a worst-case runaway to **`95°C` hardware emergency shutdown**.
- **Polymer Safety Spec (ISO 75-B HDT @ 0.45 MPa):**
  - **PLA (`55°C` HDT): UNSAFE (`0 / 6` PASS)** — warps and sags on fan failure (never print main bodies in PLA).
  - **PETG (`70°C` HDT): COOL-SIDE / NON-STRUCTURAL ONLY** — hits or exceeds `70°C` HDT on `Duo` (`70.0°C`), `Head` (`70.0°C`), and `Quad` (`73.8°C`) under dead-fan soak; safe for the `24–35°C` intake bezel & orange filter guard (and PETG-CF rear cable gates).
  - **ASA (`95°C` HDT, Vicat `~103°C`): SAFE (`6 / 6` PASS)** — keeps **`+13.0°C` to `+20.3°C` structural margin below HDT** even at a worst-case `95°C` hardware thermal trip.

<p align="center">
  <img src="dgx_stack/media/figures/fig7_printed_wall_heat_and_fan_failure.png" alt="3D-Printed Enclosure Wall Heating and Total Fan-Failure Safety Audit vs PLA, PETG, and ASA HDT Limits" width="100%">
</p>

---

## 4. OEM Partner Model Compatibility & Thermal Matrix (`partner_models.json`)

Every GB10 enclosure in this repository (`Solo`, `Duo`, `Quad`, and `12U Tower GB10`) is continuously tested in Rust CI (`dgx-ci verify-partners`) against all **9 published NVIDIA GB10 OEM configurations** recorded in [`partner_models.json`](partner_models.json) (**`36 / 36` combinations PASS**), alongside the stackable `MS-A2 + Switch/NIC` head-unit and `12U MS-A2` (**`6 / 6` total enclosures PASS**):

<p align="center">
  <img src="dgx_stack/media/figures/fig5_partner_models_fit_and_thermals.png" alt="GB10 OEM Partner Fit Cross-Sections, MS-A2+Switch Head-Unit and Per-Model 3D CHT Thermal Matrix" width="100%">
</p>

| OEM Partner Model ([`partner_models.json`](partner_models.json)) | Published `W × D × H` (`mm`) | `Solo` (`85%` P8) | `Duo` (`75%` 1×T30) | `Quad` (`75%` 2×T30) | `12U GB10` (`75%` 2×P8) | SAT Hits |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **NVIDIA DGX Spark (FE)** | `150.0 × 150.0 × 50.5` | `68.3°C` *(`72.9°C` +F)* | `62.4°C` *(`64.4°C` +F)* | `66.6°C` *(`68.8°C` +F)* | `60.3°C` *(`64.0°C` +F)* | `0` |
| **ASUS Ascent GX10** | `150.0 × 150.0 × 51.0` | `68.3°C` *(`72.9°C` +F)* | `62.4°C` *(`64.4°C` +F)* | `66.2°C` *(`68.4°C` +F)* | `60.3°C` *(`64.0°C` +F)* | `0` |
| **Dell Pro Max with GB10** | `150.0 × 150.0 × 51.0` | `68.3°C` *(`72.9°C` +F)* | `62.4°C` *(`64.4°C` +F)* | `66.2°C` *(`68.4°C` +F)* | `60.3°C` *(`64.0°C` +F)* | `0` |
| **HP ZGX Nano G1n (bare)** | `150.0 × 150.0 × 51.0` | `68.3°C` *(`72.9°C` +F)* | `62.4°C` *(`64.5°C` +F)* | `66.1°C` *(`68.2°C` +F)* | `60.3°C` *(`64.0°C` +F)* | `0` |
| **HP ZGX Nano G1n (w/ feet)** | `150.0 × 150.0 × 54.5` | `67.4°C` *(`71.9°C` +F)* | `64.7°C` *(`66.8°C` +F)* | `65.5°C` *(`67.5°C` +F)* | `59.1°C` *(`62.6°C` +F)* | `0` |
| **Lenovo ThinkStation PGX** | `150.0 × 150.0 × 50.5` | `68.3°C` *(`72.9°C` +F)* | `62.4°C` *(`64.4°C` +F)* | `66.6°C` *(`68.8°C` +F)* | `60.3°C` *(`64.0°C` +F)* | `0` |
| **Acer Veriton GN100** | `150.0 × 150.0 × 50.5` | `68.3°C` *(`72.9°C` +F)* | `62.4°C` *(`64.4°C` +F)* | `66.6°C` *(`68.8°C` +F)* | `60.3°C` *(`64.0°C` +F)* | `0` |
| **MSI EdgeXpert (MS-C931)** | `151.0 × 151.0 × 52.0` | `68.0°C` *(`72.6°C` +F)* | `63.0°C` *(`65.1°C` +F)* | `63.6°C` *(`65.6°C` +F)* | `60.5°C` *(`64.1°C` +F)* | `0` |
| **GIGABYTE AI TOP ATOM** | `150.0 × 150.0 × 50.5` | `68.3°C` *(`72.9°C` +F)* | `62.4°C` *(`64.4°C` +F)* | `66.6°C` *(`68.8°C` +F)* | `60.3°C` *(`64.0°C` +F)* | `0` |

*Notes: Table reports deterministic Rust `dgx-ci` voxelized CHT (`dx = 2.0 mm`, direct STL meshes, SHA-256 `38b390d5a7711516`). `+F` denotes clean expanded `40 PPI × 9.4 mm` reticulated PU foam filter (`dgx-ci` also verifies `50%` dust loading stays `< 85.0°C` on all `36/36` combinations).*

---

## 5. Unified Rust Hardware DAG Framework & Cluster Orchestration (`engine/` + `pipeline/`)

Every single deliverable in this repository — STLs, zero-support slicer audits, 8-assembly mechanical/bolt/NIC/wire checks, 21/21 NURBS cable occlusion, 3D CHT thermals, psychoacoustics, 54/54 OEM partner matrix, scientific figures, architectural interior CAD plates (`slr:interior`), 20-plate per-model & all-stack fit-test renders (`slr:fit_tests`), 4K wired flagship & penthouse SLR photography, 12-page editorial monograph, and launch videos — is wired into one 18-node SHA-256 content-addressed DAG ([`hardware_dag.json`](hardware_dag.json), driven by [`hardware_spec.json`](hardware_spec.json) and executed by [`engine/src/dag.rs`](engine/src/dag.rs)). Editing any upstream spec or STL automatically invalidates only its affected downstream DAG frontier and fans sharded workloads across `spark-1..4` via SSH/rsync:

```mermaid
flowchart LR
  spec["spec | hardware_spec.json (v2.5)"]
  cad_desktop["cad:desktop | 32 STLs"]
  cad_tower["cad:tower | 13 STLs"]
  ci_geometry["ci:geometry | cluster_shard (45 STLs)"]
  ci_mechanics["ci:mechanics | 8 Assemblies · 17 Rust Tests"]
  ci_cables["ci:cables | 21/21 NURBS Occlusion"]
  ci_thermals["ci:thermals | cluster_gpu (8x 3D CHT)"]
  ci_acoustics["ci:acoustics | RPM^5 · 8-Band SPL"]
  ci_partners["ci:partners | cluster_shard (54 Matrix)"]
  sci_figures["sci:figures | 240/300 DPI Plots"]
  slr_interior["slr:interior | cluster_shard (10× 12MP Sq)"]
  slr_fit_tests["slr:fit_tests | cluster_shard (20 Plates: FIT_01..22)"]
  slr_desktop["slr:desktop | cluster_shard (13 Shards -> media/renders/)"]
  slr_tower["slr:tower | cluster_shard (T01..T08 SLR)"]
  magazine_catalog["magazine:catalog | 16-Page Root catalog/ (Desktop + 12U Tower)"]
  magazine_instagram["magazine:instagram | 12-Slide Root instagram/"]
  video_v25["video:v25_release | cluster_shard (90s v2.5 Release Film)"]
  video_launch["video:launch | cluster_gpu (1080p Technical Films)"]

  spec --> cad_desktop & cad_tower
  cad_desktop & cad_tower --> ci_geometry --> ci_mechanics
  ci_mechanics --> ci_cables & ci_thermals
  ci_thermals --> ci_acoustics --> ci_partners
  ci_cables --> ci_partners
  ci_partners --> sci_figures & slr_interior & slr_fit_tests
  sci_figures --> slr_desktop & slr_tower
  slr_desktop & slr_tower & slr_interior & slr_fit_tests --> magazine_catalog
  slr_desktop & slr_tower & slr_interior --> magazine_instagram
  magazine_catalog & magazine_instagram --> video_v25 & video_launch
```

### Reproduce Everything Locally or Across a DGX Cluster

```bash
# 1. Run all 17 Rust unit, dual-orientation gravity/stacking, wired flagship & structural diagnostic integration tests from repo root
cargo test --release --locked

# 2. Run the complete 45-STL + 8-Assembly Mechanics/Gravity/Orientation + 8-Thermal + 8-Acoustics + 54-OEM CI gate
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

- **Declarative Specs:** [`hardware_spec.json`](hardware_spec.json) (v2.4 Option B dimensions, universal case-mounted French-cleat NA-FC1, 2-fan unified ecosystem, 100% M4 policy, standard 26 AWG 4-pin PWM cable spec, zero-flex drop-in policy, acoustic limits), [`partner_models.json`](partner_models.json) (9 GB10 OEM partner SKUs), [`hardware_dag.json`](hardware_dag.json) (18-node content-addressed DAG).
- **Rust CI & DAG Engine ([`engine/`](engine/)):** `stl.rs`, `slicer_ci.rs` (`0.20 mm` zero-support gate + real two-sided `<= 2.6 mm` circular micro-bore bridge verification), `mechanics_ci.rs` (`8/8` assemblies: `57/57` captive M4 nuts `30°` anti-rotation & `-Z` gravity occluded, `69/69` ISO M4/EIA bolts, `26/26` body pockets `>= 1.60 mm` solid walls, `4/4` triangle-free rigid drop-in L-hook sweeps at `1.0 mm` steps + `-Z` gravity support, `4/4` universal case-mounted French-cleat `NA-FC1` clip checks on `Solo`/`Duo`/`Head`/`Quad` w/ `25.60 mm` cavity, `Ø 17 mm` dial clearance & independent Gate removal, `Head` Bay 2 switch `+1.5/+2.5 mm` rubber-foot `+Y` lock, `4/4` top-drop `40 PPI` filter gravity checks, `4/4` narrow `<= 45 mm²` PWM wire grooves, `MS-A2 + PCIe NIC` full slide-out, `39/39` 3D routed cable splines, `0` leak rays), `tests/assembly_gravity_orientation_integration.rs` (cross-module 7-pair stacking gravity/4-way shear + full 3-tier `2× Duo + Head` + 13/13 Tower STLs + VDI 2230 bolt, case impact/buckling & mount strength diagnostics), `fluid_thermal.rs` (`dx = 2.0 mm` water/air/3D CHT), `acoustics.rs` (`RPM⁵` + 8-band octave SPL), `partners.rs` (`36/36` SAT + CHT), `dag.rs` (SHA-256 cache + multi-host SSH/rsync cluster fan-out). Automated via [`.github/workflows/ci.yml`](.github/workflows/ci.yml).
- **End-to-End Pipeline Scripts ([`pipeline/`](pipeline/)):**
  - [`pipeline/cad/`](pipeline/cad/) — Manifold3D zero-support CAD builders for all `32` Desktop (`solo/`, `duo_classic/`, `duo_slim/`, `duo_slim_vert/`, `quad/`, `msa2_switch_head/`, `optional/`) & `13` Tower STLs
  - [`pipeline/thermal/`](pipeline/thermal/) — Multi-million-solve GPU evolutionary aerodynamic optimizers (`500`-gen Pareto, `1,000`-gen Gaudí/Risers/Cascade, `200×1,024` 3D Scimitar Fins, `250×1,024` Organic S-Lattice & Cove-Airfoils, `2,500×1,024` v2.5 Duo Slim CUDA evolution)
  - [`pipeline/scientific/`](pipeline/scientific/) — 240/300 DPI matplotlib scientific figure suite (`fig1`–`fig8` + Tower soak/P-Q)
  - [`pipeline/slr/`](pipeline/slr/) — Blender Cycles OptiX studio pipelines (`render_v25_suite.py`, `render_cat04_cat06_6up_v25.py`, `render_interior_cad.py`, `render_quad_hasselblad_30.py`, `render_v22_vs_v23_comparison.py`, `cluster_render_stream.py`, `render_hyperreal_4k.py`, `render_tower_slr.py`, `render_fit_test_suite.py`, `hardware_ports_and_cables.py`, `cable_occlusion_validator.py`, [`SLR_STUDIO_GUIDE.md`](pipeline/slr/SLR_STUDIO_GUIDE.md))
  - [`pipeline/brochure/`](pipeline/brochure/) — 12-page Desktop monograph (with 6-unit matrix, 6-unit wind-tunnel spec, `v2.2 → v2.3` evolution & `v2.5` flagship spread), 10-page 12U Tower monograph, and Instagram carousel generators
  - [`pipeline/video/`](pipeline/video/) — 1080p/4K technical flyaround & thermal showcase film pipeline
- **Verified CI Report & Field Slices:** [`ci_report.json`](ci_report.json) (**`45/45` STLs PASS, `17/17` Rust Unit, Wired Flagship, Dual-Orientation Gravity & Structural Diagnostic Integration Tests PASS, `21/21` Flagship NURBS Cables PASS, `8/8` Mechanics/0-Flex/M4/Wires PASS, `8/8` Physics + Wall-Heat + Dead-Fan PASS, `8/8` Acoustics PASS, `54/54` OEM Partner Matrix PASS — SHA-256 `8eaaa8fac80d1965`**) & [`ci_artifacts/fields/`](ci_artifacts/fields/)
- **Methodology & License:** [`METHODOLOGY.md`](METHODOLOGY.md) · [`LICENSE`](LICENSE) (CC BY-NC-SA 4.0 — Non-Commercial: free for personal printing; no commercial sales or reselling modified derivatives)
