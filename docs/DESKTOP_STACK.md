# Stackable Desktop Series (`dgx_stack/`)

> [← Home](../README.md) · [Desktop Stack](DESKTOP_STACK.md) · [12U Rack](TOWER_12U.md) · [Thermals & OEM](THERMALS_AND_OEM.md) · [Learnings](ENGINEERING_LEARNINGS.md) · [Gallery](GALLERY_AND_MEDIA.md) · [Architecture & CI](ARCHITECTURE_AND_CI.md) · [Changelog](CHANGELOG.md)

**What we built:** Interlocking, single-spool, zero-support desktop enclosures for `1` to `4` NVIDIA DGX Sparks plus a Minisforum MS-A2 & 8-port switch. Every unit prints flat with zero supports, bolts together with standard M4 hardware, and cools quietly with a single `Phanteks T30-120` fan (`ARCTIC P8` on Solo).

**Jump to:** [Choose Your Model](#choose-your-model) · [Print Settings](#how-to-print-zero-supports) · [Build Instructions](#step-by-step-build-instructions) · [Hardware BOM](../dgx_stack/docs/PARTS_LIST_BOM.md) · [STL Files](#stl-file-directory-32-files) · [Simulated Thermals](#simulated-thermal--acoustic-scorecard)

---

## Choose Your Model

| Model | Folder | What It Is & When to Pick It | Filament | Fan |
| :--- | :--- | :--- | :---: | :--- |
| **Duo Slim** *(Flagship)* | [`duo_slim/`](../dgx_stack/stls/duo_slim/) | Compact `6.24 L` 2-Spark block with interlocking `45°` pyramidal stacking pins. Pick this to stack **`2× Duo Slim` on top of `MS-A2 Base`** (`735 W` flagship). | `~800 g` (1 spool) | `1× Phanteks T30-120` |
| **Duo Slim Vert** | [`duo_slim_vert/`](../dgx_stack/stls/duo_slim_vert/) | Vertical fan-up `5.96 L` 2-Spark unit with dedicated `+X`-gravity rear gate & clip. Pick this for the narrowest desk footprint and strongest passive chimney cooling. | `~780 g` (1 spool) | `1× Phanteks T30-120` |
| **Duo Classic** | [`duo_classic/`](../dgx_stack/stls/duo_classic/) | Full-footprint (`241 × 216 mm`) 2-Spark block. Pick this if you want a **seamless flush vertical tower** (`2× Duo Classic` on bottom + `MS-A2 Head` on top). | `~870 g` (1 spool) | `1× Phanteks T30-120` |
| **MS-A2 + Switch** | [`msa2_switch_head/`](../dgx_stack/stls/msa2_switch_head/) | Houses `1×` Minisforum MS-A2 + `1×` 8-port switch (with ventilated tray) so all 4 Sparks network into one desk cord. Stacks on the bottom (`Flagship A`) or top (`Flagship B`). | `~920 g` (1 spool) | `1× Phanteks T30-120` |
| **Solo** | [`solo/`](../dgx_stack/stls/solo/) | Ultra-compact `84 mm` tall single-Spark enclosure. Pick this for a single whisper-quiet (`18.4 dBA`) node. | `~615 g` (1 spool) | `1× ARCTIC P8` |
| **Quad** *(Optional)* | [`quad/`](../dgx_stack/stls/quad/) | Single-piece `4×` Spark monolith (`246.6 mm` tall). Only pick if you specifically want one solid print — stacking `2× Duo` prints in single spools and runs `2–4°C` cooler. | `~1,535 g` (>1 spool) | `2× Phanteks T30-120` |

### Two Recommended `735 W` 3-Tier Stacks

1. **Flagship A (Weighted Base):** `MS-A2 + Switch` on bottom + `2× Duo Slim` on top (`398.4 mm` tall).
2. **Flagship B (Flush Monolith):** `2× Duo Classic` on bottom + `MS-A2 + Switch` on top (`401.2 mm` tall).

---

## How to Print (Zero Supports)

Every STL in [`dgx_stack/stls/`](../dgx_stack/stls/) is **pre-oriented flat on `Z = 0`** and fits a standard `250 × 250 × 250 mm` build plate. Do not rotate before slicing.

- **Material:** **ASA** (recommended, `Tg ≈ 100°C`) or **PETG / PETG-CF** (`Tg ≈ 80°C`). **Do not use PLA** (softens under load).
- **Slicer settings:** `0.20 mm` layer height · `3` walls · `18–20%` gyroid infill · **Supports OFF** · optional `5 mm` outer brim for tall ASA bodies.
- **Suggested no-AMS colorway:** Matte Gray or Matte White ASA Body + Signal Orange PETG Filter Guard & Rear Gate + Matte Black or matching ASA Front Bezel.

---

## Step-by-Step Build Instructions

Full hardware shopping list (exact M4 lengths, foam dimensions, and fan SKUs): [**Desktop Parts List & BOM →**](../dgx_stack/docs/PARTS_LIST_BOM.md)

1. **Seat captive M4 nuts:** Drop standard M4 hex nuts into the body's front U-slots (`6` per Solo/Duo/Head, `11` per Quad). Zero heat-set inserts required.
2. **Install hardware inside the body:** Slide your DGX Spark blade(s) — or the MS-A2 + ventilated Switch Tray + 8-port switch — cleanly in from the rear bay.
3. **Mount the front fan, filter & bezel:** Place the `Phanteks T30-120` (or `ARCTIC P8` on Solo) into the front plenum, layer the `40 PPI` reticulated filter foam + `3.4 mm` Filter Guard + Front Bezel, and tighten the M4 socket-head bolts.
4. **Clip on the rear gate & fan controller:** Hook the rigid Rear Cable Gate into the rear `45°` French cleats (tool-free lift-and-drop). Route the fan PWM wire through the dedicated rear groove.
   - **Tip for 3-tier stacks:** You only need **one** `Noctua NA-FC1` remote clip on the bottom unit plus a simple 3-way 4-pin PWM splitter to control all three fans together.
5. **Stack (if building a tower):** Lower upper units vertically onto the `45°` pyramidal stacking pins — they self-center and lock against horizontal shear with zero screws.

---

## STL File Directory (`32` Files)

All `32` STLs pass the Rust `dgx-ci` `0.20 mm` zero-support gate (`0` floating islands, `0` cantilevers). Every enclosure folder includes its body, bezel, filter guard, rear gate, and matching `NA-FC1` clip.

| Folder | Count | Included STLs |
| :--- | :---: | :--- |
| [`dgx_stack/stls/solo/`](../dgx_stack/stls/solo/) | `5` | Body (`84 mm` H), Bellmouth Bezel, Filter Guard, Rear Gate, `NA-FC1` Clip |
| [`dgx_stack/stls/duo_slim/`](../dgx_stack/stls/duo_slim/) | `5` | Interlocking `6.24 L` Body (`STACK_PINS_XY`), Bezel, Filter Guard, Rear Gate, `NA-FC1` Clip |
| [`dgx_stack/stls/duo_slim_vert/`](../dgx_stack/stls/duo_slim_vert/) | `5` | Vertical Fan-Up `5.96 L` Body (`+X` feet), Bezel, Filter Guard, `+X`-Gravity Rear Gate & Vertical `NA-FC1` Clip |
| [`dgx_stack/stls/duo_classic/`](../dgx_stack/stls/duo_classic/) | `5` | Flush Tower `6.67 L` Body (`128 mm` H), Bezel, Filter Guard, Rear Gate, `NA-FC1` Clip |
| [`dgx_stack/stls/msa2_switch_head/`](../dgx_stack/stls/msa2_switch_head/) | `6` | Stackable `144 mm` Body, Bezel, Filter Guard, Open-Port Rear Gate, Ventilated Switch Tray, `NA-FC1` Clip |
| [`dgx_stack/stls/quad/`](../dgx_stack/stls/quad/) | `5` | `4×` Monolith Body (`246.6 mm` H), Dual-Fan Bezel, Filter Guard, Rear Gate, `NA-FC1` Clip |
| [`dgx_stack/stls/optional/`](../dgx_stack/stls/optional/) | `1` | Standalone Horizontal `45°` French-Cleat `Noctua NA-FC1` Clip (`10.7 g`) |

---

## Simulated Thermal & Acoustic Scorecard

Measured by Rust `dgx-ci` directly on exported `v2.5` STLs at `24°C` ambient (`dx = 2.0 mm` 3D CHT + `RPM⁵` acoustics — see [`METHODOLOGY.md`](../METHODOLOGY.md)):

| Configuration | Load | Fan | Bare Die | `+40 PPI` Filter Die | `50%` Dust Die | Noise (`1.0 m`) | Mass |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| Bare `2×` stack (no fan) | `280 W` | None | `85.0°C` *(throttles)* | — | Throttles | Passive | — |
| **Solo** | `140 W` | `1× P8` (`85%`) | `68.4°C` | `72.9°C` | `75.7°C` | `18.4 dBA` | `615 g` |
| **Duo Slim** | `280 W` | `1× T30` (`75%`) | `64.8°C` | `67.0°C` | `68.4°C` | `23.3 dBA` | `798 g` |
| **Duo Slim Vert** | `280 W` | `1× T30` (`75%`) | `63.5°C` | `65.6°C` | `67.0°C` | `23.3 dBA` | `777 g` |
| **Duo Classic** | `280 W` | `1× T30` (`75%`) | `62.4°C` | `64.4°C` | `65.7°C` | `23.5 dBA` | `870 g` |
| **MS-A2 + Switch** | `175 W` | `1× T30` (`75%`) | `63.4°C` | `66.3°C` | `68.0°C` | `20.7 dBA` | `920 g` |
| **Flagship A (`MS-A2 + 2× Duo Slim`)** | `735 W` | `3× T30` (`75%`) | `64.8°C` | `67.0°C` | `68.4°C` | `27.5 dBA` | `3×` 1-spool |
| **Flagship B (`2× Duo Classic + MS-A2`)** | `735 W` | `3× T30` (`75%`) | `63.4°C` | `66.3°C` | `68.0°C` | `27.6 dBA` | `3×` 1-spool |
| *Quad (Optional)* | `560 W` | `2× T30` (`75%`) | `66.6°C` | `68.8°C` | `70.2°C` | `26.4 dBA` | `1,534 g` |

<details>
<summary><strong>View Printability, P-Q Filter Curve & 3D CHT Figures</strong></summary>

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
