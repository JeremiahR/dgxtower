# Desk Mount Chooser (`dgx_stack/`)

> [← Home](../README.md) · [Desk Mount](DESKTOP_STACK.md) · [12U Rack](TOWER_12U.md) · [Desktop BOM](../dgx_stack/docs/PARTS_LIST_BOM.md) · [Thermals & OEM](THERMALS_AND_OEM.md) · [Learnings](ENGINEERING_LEARNINGS.md) · [Gallery](GALLERY_AND_MEDIA.md)

**Problem:** *"I want to desk mount my DGX Sparks."*  
Pick how you want them arranged on your desk below. Each link takes you **straight to that exact build's STL files, print settings, M4 hardware list, and step-by-step build instructions**.

---

## How Do You Want Them Arranged on Your Desk?

### 1. "I only have 1 DGX Spark — smallest & quietest desk box"
- **Trade-offs:** Shortest (`84 mm` tall), whisper-quiet (`18.4 dBA`), cheapest (`1× ARCTIC P8`, `~615 g` ASA). Holds only `1×` Spark — if you plan to add a second Spark soon, pick a `Duo` below instead.
- **👉 [Solo Build Guide, STLs & Print Settings →](builds/SOLO.md)**

### 2. "I want to stand 2 (or 4) Sparks vertically next to each other"
- **Trade-offs:** Narrowest desk width (`125 mm` per pair), smallest volume (`5.96 L`), and safest if a fan ever stops (`-6.7°C` vertical chimney convection). Uses dedicated **`+X`-gravity** rear locks so it does **not** stack vertically on top of an `MS-A2` base.
- **👉 [Duo Slim Vert Build Guide, STLs & Print Settings →](builds/DUO_SLIM_VERT.md)**

### 3. "I want to stack 2–4 Sparks vertically into a tower — compact & weighted base" *(Recommended)*
- **Trade-offs:** Best all-around choice. Heavy `MS-A2 + Switch` sits on the bottom for stability while `1–2× Duo Slim` (`~798 g`, `1` spool each) lock on top via `45°` pyramidal pins (zero screws). Also runs standalone without an `MS-A2`. Slight architectural step where the slimmer `Duo Slim` sits on the wider `MS-A2` base.
- **👉 [Duo Slim Stack Build Guide, STLs & Print Settings →](builds/DUO_SLIM_STACK.md)**

### 4. "I want a seamless flush vertical tower (all tiers identical footprint)"
- **Trade-offs:** Perfectly flat vertical walls from desk to top (`241 × 216 mm` on every tier — `2× Duo Classic` on bottom + `MS-A2 + Switch` on top) and runs `~2.4°C` cooler than `Duo Slim`. Uses `+72 g` more filament per Duo (still `1` spool) and places the heavier `MS-A2` on top.
- **👉 [Duo Classic Stack Build Guide, STLs & Print Settings →](builds/DUO_CLASSIC_STACK.md)**

### 5. "I want all 4 Sparks in one single solid block (no stacking)"
- **Trade-offs:** Zero horizontal seam between bays (`249.8 mm` tall). **Honest warning:** Harder to print (`~1,535 g` > `1` spool, maxes out a `250 mm` bed) and runs `2–4°C` warmer than `2× Duo`. Most builders prefer `Duo Slim Stack` or `Duo Classic Stack`.
- **👉 [Quad Monolith Build Guide, STLs & Print Settings →](builds/QUAD.md)**

---

## Side-by-Side Comparison

| Build | Arrangement | Capacity | Filament (`ASA`) | Fan(s) | Bare / `+40 PPI` Die | Noise (`1.0 m`) | Build & STLs |
| :--- | :--- | :---: | :---: | :--- | :---: | :---: | :--- |
| **Solo** | Horizontal single | `1×` Spark | `615 g` (`1` spool) | `1× P8` | `68.4°C` / `72.9°C` | `18.4 dBA` | [**Build Guide →**](builds/SOLO.md) |
| **Duo Slim Vert** | Standing vertically side-by-side | `2×` Spark *(or `2` units = `4`)* | `777 g` (`1` spool) | `1× T30` | `63.5°C` / `65.6°C` | `23.3 dBA` | [**Build Guide →**](builds/DUO_SLIM_VERT.md) |
| **Duo Slim Stack** *(Rec)* | Stacked vertically (weighted base) | `2–4×` Spark `+ MS-A2` | `798 g` / tier (`1` spool) | `1–3× T30` | `64.8°C` / `67.0°C` | `23.3–27.5 dBA` | [**Build Guide →**](builds/DUO_SLIM_STACK.md) |
| **Duo Classic Stack** | Stacked vertically (flush monolith) | `2–4×` Spark `+ MS-A2` | `870 g` / tier (`1` spool) | `1–3× T30` | `62.4°C` / `64.4°C` | `23.5–27.6 dBA` | [**Build Guide →**](builds/DUO_CLASSIC_STACK.md) |
| **Quad** *(Optional)* | Single solid 4-bay block | `4×` Spark | `1,534 g` (`2` spools) | `2× T30` | `66.6°C` / `68.8°C` | `26.4 dBA` | [**Build Guide →**](builds/QUAD.md) |

---

## Rules Shared by Every Desk Build

- **Zero supports, no rotation:** All `32` STLs in [`dgx_stack/stls/`](../dgx_stack/stls/) ship pre-oriented flat on `Z = 0` (`0` islands, `0` cantilevers) and fit a `250 × 250 × 250 mm` bed.
- **Material:** Print in **ASA** (recommended, `Tg ≈ 100°C`) or **PETG / PETG-CF** (`Tg ≈ 80°C`). **Never use PLA.** Baseline: `0.20 mm` layers · `3` walls · `18–20%` gyroid · Supports OFF.
- **100% M4 fasteners (zero heat-set inserts):** Standard ISO 4032 steel M4 hex nuts drop into captive `+Y` pockets.
- **One remote per stack:** Even for a 3-tier tower, you only need **1× `Noctua NA-FC1`** clipped to the bottom tier plus a simple `3-way` 4-pin PWM splitter.
- **Full BOM & Raw STL Folders:** [Desktop Parts List & BOM](../dgx_stack/docs/PARTS_LIST_BOM.md) · [`dgx_stack/stls/`](../dgx_stack/stls/)

<details>
<summary><strong>View Thermal Charts, P-Q Filter Curves & 3D CHT Figures</strong></summary>

<p align="center">
  <img src="../dgx_stack/media/figures/fig1_overhang_and_print_proof.png" alt="Overhang-Angle Distribution and Zero-Support Printability Audit" width="100%">
</p>
<p align="center">
  <img src="../dgx_stack/media/figures/fig3_pq_filter_and_evolution.png" alt="Desktop 2-Fan P-Q Operating Points and 40 PPI Filter Impedance" width="100%">
</p>
<p align="center">
  <img src="../dgx_stack/media/figures/fig4_rust_ci_water_air_thermal_fields.png" alt="Rust dgx-ci Fluid Streamlines and 3D CHT Temperature Fields" width="100%">
</p>

</details>
