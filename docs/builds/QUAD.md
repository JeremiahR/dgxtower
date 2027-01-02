# Quad Build Guide (`4×` DGX Sparks — Single-Piece Monolith)

> [← Home](../../README.md) · [← Desk Mount Chooser](../DESKTOP_STACK.md) · [12U Rack](../TOWER_12U.md) · [Full Desktop BOM](../../dgx_stack/docs/PARTS_LIST_BOM.md)

**Problem solved:** *"I want all 4 DGX Sparks inside one single, seamless solid block with zero stacking seams."*

<p align="center">
  <img src="../../dgx_stack/media/fit_tests/FIT_07_quad_assembled_wires.jpg" alt="Quad Monolith Assembled" width="48%">
  <img src="../../dgx_stack/media/fit_tests/FIT_22_stack_quad_plus_msa2_top_fit.jpg" alt="Quad Plus MS-A2 Top" width="48%">
</p>

## Honest Trade-Offs (Read Before Printing!)

- **Why pick Quad:** Clean single-body `4`-Spark monolith (`246.6 mm` tall) with zero horizontal seam between bays and `2× Phanteks T30-120` fans behind one continuous front bezel. You can still stack the `MS-A2 + Switch Head` on top.
- **Why most builders pick `2× Duo` instead:**
  - **Harder print:** The Quad body alone is **`1,308 g`** (`>1` spool, `249.8 mm` tall on bed—maxing out a `250 mm` printer) vs. `2×` independent single-spool `Duo` prints.
  - **Runs `2–4°C` warmer:** `66.6°C` bare / `68.8°C` +filter vs. `62.4°C` / `64.4°C` on `2× Duo Classic`.
  - **Recommendation:** Unless you specifically want one seamless monolith, consider [**Duo Slim Stack**](DUO_SLIM_STACK.md) or [**Duo Classic Stack**](DUO_CLASSIC_STACK.md).

---

## 1. Download the STLs (`dgx_stack/stls/quad/`)

Every file is pre-oriented flat on `Z = 0` (`0` supports). If adding an `MS-A2 + Switch` on top, grab those STLs from [`dgx_stack/stls/msa2_switch_head/`](../../dgx_stack/stls/msa2_switch_head/).

| STL File | Qty | Filament (`ASA`) | Role |
| :--- | :---: | :---: | :--- |
| [`DGX_Stack_Quad_Monolith_Body.stl`](../../dgx_stack/stls/quad/DGX_Stack_Quad_Monolith_Body.stl) | `1` | `1,307.9 g` | Single-piece 4-bay monolith (`231.2 × 249.8 × 216.0 mm`) |
| [`DGX_Stack_Quad_Side40PPI_Bezel.stl`](../../dgx_stack/stls/quad/DGX_Stack_Quad_Side40PPI_Bezel.stl) | `1` | `91.6 g` | Twin-fan louver bezel + `cosh` bellmouths + `40 PPI` filter slot |
| [`DGX_Stack_Quad_Orange_FilterGuard.stl`](../../dgx_stack/stls/quad/DGX_Stack_Quad_Orange_FilterGuard.stl) | `1` | `39.1 g` | `3.4 mm` twin-fan anti-suck-in filter guard |
| [`DGX_Stack_Quad_Rear_Cable_Gate.stl`](../../dgx_stack/stls/quad/DGX_Stack_Quad_Rear_Cable_Gate.stl) | `1` | `95.6 g` | Full-height `8`-cleat Rear Cable Gate (`3` cable lanes) |
| [`DGX_Stack_Optional_NAFC1_Rear_Clip.stl`](../../dgx_stack/stls/quad/DGX_Stack_Optional_NAFC1_Rear_Clip.stl) | *Opt `1`* | `10.7 g` | Drop-in `45°` French-cleat clip for `Noctua NA-FC1` fan dial |

---

## 2. Print Settings (Zero Supports)

- **Build plate:** Barely fits a `250 × 250 × 250 mm` bed (`249.8 mm` max axis — disable purge lines in that edge zone). **Do not rotate STLs.**
- **Material:** **ASA** (recommended, `Tg ≈ 100°C`, enclosed printer strongly recommended to prevent warping on a `1.3 kg` print) or **PETG / PETG-CF**. **No PLA.**
- **Slicer baseline:** `0.20 mm` layer height · `3` walls (`1.26 mm`) · `18–20%` gyroid infill · **Supports OFF** · **`5–8 mm` outer brim recommended** for the body.
- **Total filament:** `~1,535 g` (`2× 1 kg` spools — ensure automatic spool changeover or a `2 kg+` spool for the body).

---

## 3. Hardware to Buy

- **Fans:** `2× Phanteks T30-120` (`120 × 120 × 30 mm`)
- **Fan control:** `1× Noctua NA-FC1` + `2-way` (or `3-way` with `MS-A2 Head`) 4-pin PWM splitter + `12V` adapter
- **Fasteners (100% M4, zero heat-set inserts):**
  - `8× M4 × 45 mm` socket-head cap screws (twin fans + guard + bezel)
  - `3× M4 × 20 mm` socket-head cap screws (rear bezel cheek)
  - `11× ISO 4032 M4` steel hex nuts
- **Optional dust filter:** `1×` strip of `40 PPI` washable reticulated foam (`6–10 mm` thick), cut to **`120 × 240 mm`**.

---

## 4. Step-by-Step Build Instructions

1. **Drop in `11×` captive M4 hex nuts:** Slide steel M4 nuts into the open `+Y` nut pockets along the front bulkhead.
2. **Slide in all `4×` DGX Sparks:** Insert all four Spark blades from the rear bay onto the internal isolation rails.
3. **Mount both `T30-120` fans, guard & bezel:** Seat both `Phanteks T30-120` fans in the front plenum, tuck their PWM wires down the left-wall wire groove, layer `Orange_FilterGuard` + `Side40PPI_Bezel`, and tighten `8× M4 × 45 mm` + `3× M4 × 20 mm` bolts.
4. **Insert filter & hang rear gate:** Drop the `120 × 240 mm` `40 PPI` foam strip into the top bezel slot, clip the `NA-FC1` into its rear-left alcove, connect the PWM splitter, and lower the `Quad_Rear_Cable_Gate` onto its `8×` `45°` cleats.

---

## 5. Simulated Thermals & Noise (`24°C` Ambient)

| Load | Fan Setting | Bare Die | `+40 PPI` Filter Die | `50%` Dust Die | Simulated Noise (`1.0 m`) |
| :---: | :--- | :---: | :---: | :---: | :---: |
| `560 W` (`4×` GB10) | `2× Phanteks T30-120` (`75%` PWM) | `66.6°C` | `68.8°C` | `70.2°C` | `26.4 dBA` |

*Want easier 1-spool printing and cooler temps? Compare with [**Duo Slim Stack**](DUO_SLIM_STACK.md) or [**Duo Classic Stack**](DUO_CLASSIC_STACK.md).*
