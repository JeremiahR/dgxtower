# Duo Classic Stack Build Guide (`2× Duo Classic + MS-A2 Head` — Flush Monolith Tower)

> [← Home](../../README.md) · [← Desk Mount Chooser](../DESKTOP_STACK.md) · [12U Rack](../TOWER_12U.md) · [Full Desktop BOM](../../dgx_stack/docs/PARTS_LIST_BOM.md)

**Problem solved:** *"I want a clean, seamless flush vertical tower where every stacked tier shares the exact same outer footprint (`241 × 216 mm`)."*

<p align="center">
  <img src="../../dgx_stack/media/fit_tests/FIT_19_stack_2x_duo_classic_msa2_top_wired_fit.jpg" alt="Flagship B Flush Monolith Stack" width="48%">
  <img src="../../dgx_stack/media/fit_tests/FIT_05_duo_assembled_wires.jpg" alt="Single Duo Classic Wired" width="48%">
</p>

## Trade-Offs (Is This Right for You?)

- **Why pick Duo Classic Stack (Flagship B):** Perfectly flush vertical walls from desk to top (`401.2 mm` tall, uniform `241 × 216 mm` footprint), runs `~2.4°C` cooler than `Duo Slim` (`62.4°C` bare / `64.4°C` +filter) thanks to its roomier `6.67 L` plenum, and still fits **`1` spool per tier** (`~870 g` per Duo).
- **Trade-offs:** Slightly larger desk footprint and `+72 g` filament per Duo vs. `Duo Slim`, and places the `MS-A2 + Switch` on top (`Flagship B`) rather than as a weighted bottom base. If you want the lightest print with `MS-A2` on the bottom, pick [**Duo Slim Stack**](DUO_SLIM_STACK.md).

---

## 1. Download the STLs

Every file is pre-oriented flat on `Z = 0` (`0` supports). Print `2×` Duo Classic (or `3×` for `6` Sparks!) and `1×` `MS-A2 + Switch Head` for the top tier.

### A. Duo Classic Tier (`dgx_stack/stls/duo_classic/`) — Print `×1` (`2` Sparks) or `×2` (`4` Sparks)

| STL File | Qty (per tier) | Filament (`ASA`) | Role |
| :--- | :---: | :---: | :--- |
| [`DGX_Stack_Duo_Monolith_Body.stl`](../../dgx_stack/stls/duo_classic/DGX_Stack_Duo_Monolith_Body.stl) | `1` | `751.1 g` | Full-footprint `6.67 L` 2-Spark body (`128 mm` H, `45°` stacking pins) |
| [`DGX_Stack_Duo_Side40PPI_Bezel.stl`](../../dgx_stack/stls/duo_classic/DGX_Stack_Duo_Side40PPI_Bezel.stl) | `1` | `50.2 g` | Front louver bezel + `cosh` bellmouth + `40 PPI` filter slot |
| [`DGX_Stack_Duo_Orange_FilterGuard.stl`](../../dgx_stack/stls/duo_classic/DGX_Stack_Duo_Orange_FilterGuard.stl) | `1` | `22.0 g` | `3.4 mm` anti-suck-in filter guard & orange perimeter stripe |
| [`DGX_Stack_Duo_Rear_Cable_Gate.stl`](../../dgx_stack/stls/duo_classic/DGX_Stack_Duo_Rear_Cable_Gate.stl) | `1` | `46.9 g` | Tool-free `45°` drop-in Rear Cable Gate (`3` cable lanes) |
| [`DGX_Stack_Optional_NAFC1_Rear_Clip.stl`](../../dgx_stack/stls/duo_classic/DGX_Stack_Optional_NAFC1_Rear_Clip.stl) | *`1` per stack* | `10.7 g` | Print **only 1** for the bottom-most Duo Classic |

### B. Optional Top Tier: `MS-A2 + Switch Head` (`dgx_stack/stls/msa2_switch_head/`) — Print `×1`

| STL File | Qty | Filament (`ASA`) | Role |
| :--- | :---: | :---: | :--- |
| [`DGX_Stack_MSA2Switch_Monolith_Body.stl`](../../dgx_stack/stls/msa2_switch_head/DGX_Stack_MSA2Switch_Monolith_Body.stl) | `1` | `713.9 g` | Flush-matching `144 mm` head unit (`1×` MS-A2 + `1×` 8-port switch) |
| [`DGX_Stack_MSA2Switch_Side40PPI_Bezel.stl`](../../dgx_stack/stls/msa2_switch_head/DGX_Stack_MSA2Switch_Side40PPI_Bezel.stl) | `1` | `62.7 g` | Front louver bezel + `40 PPI` filter slot |
| [`DGX_Stack_MSA2Switch_Orange_FilterGuard.stl`](../../dgx_stack/stls/msa2_switch_head/DGX_Stack_MSA2Switch_Orange_FilterGuard.stl) | `1` | `30.3 g` | `3.4 mm` anti-suck-in filter guard |
| [`DGX_Stack_MSA2Switch_Rear_Gate.stl`](../../dgx_stack/stls/msa2_switch_head/DGX_Stack_MSA2Switch_Rear_Gate.stl) | `1` | `52.7 g` | Open-port drop-in rear frame |
| [`DGX_Stack_MSA2Switch_Tray_Insert.stl`](../../dgx_stack/stls/msa2_switch_head/DGX_Stack_MSA2Switch_Tray_Insert.stl) | `1` | `60.0 g` | Ventilated diamond switch shelf |

---

## 2. Print Settings (Zero Supports)

- **Build plate:** Every part fits a `250 × 250 × 250 mm` bed. **Do not rotate STLs.**
- **Material:** **ASA** (recommended, `Tg ≈ 100°C`) or **PETG / PETG-CF** (`Tg ≈ 80°C`). **No PLA.**
- **Slicer baseline:** `0.20 mm` layer height · `3` walls (`1.26 mm`) · `18–20%` gyroid infill · **Supports OFF** · optional `5 mm` outer brim on bodies.
- **Total filament:** `~870 g` per `Duo Classic` (`1` spool each) + `~920 g` for `MS-A2 Head` (`1` spool). Full 3-tier tower = **`3× 1 kg` spools**.

---

## 3. Hardware to Buy

| Item | `1× Duo Classic` (`2` Sparks) | Full 3-Tier Flagship B (`4` Sparks + `MS-A2`) |
| :--- | :--- | :--- |
| **Fans** | `1× Phanteks T30-120` | `3× Phanteks T30-120` *(buy the 3-pack!)* |
| **Fan control** | `1× Noctua NA-FC1` + `12V` adapter | `1× Noctua NA-FC1` + `3-way` 4-pin PWM splitter + `12V` adapter |
| **M4 bolts & nuts** *(zero heat-set inserts)* | `4× M4×45` · `2× M4×20` · `6× M4` hex nuts | `12× M4×45` · `6× M4×20` · `18× M4` hex nuts |
| **Optional `40 PPI` foam** (`6–10 mm`) | `1×` pad `120 × 122 mm` | `2×` pads `120 × 122 mm` + `1×` pad `120 × 130 mm` |

---

## 4. Step-by-Step Build Instructions

1. **Seat captive M4 hex nuts:** Slide `6×` steel M4 nuts into the open `+Y` front bulkhead slots of each printed body.
2. **Load compute hardware:** Slide `2×` Sparks into each `Duo Classic` body from the rear. Slide the MS-A2 + ventilated `Tray_Insert` + 8-port switch into the top `MS-A2` head unit.
3. **Bolt on fans, guards & bezels:** Place each `Phanteks T30-120` into the front plenum, tuck its PWM cable into the left-wall wire groove, layer `Orange_FilterGuard` + `Side40PPI_Bezel`, and tighten `4× M4 × 45 mm` + `2× M4 × 20 mm` bolts per tier. Drop in the optional `40 PPI` foam pads.
4. **Stack flush:** Place the two `Duo Classic` modules on the bottom and lower the `MS-A2 + Switch Head` onto the top `45°` pyramidal pins—the outer walls align flush from bottom to top.
5. **Wire & hang rear gates:** Clip **one** `NA-FC1` onto the bottom `Duo Classic`, tie all `3` fans together with the 3-way PWM splitter, dress the rear cables down the center lane, and drop each Rear Cable Gate into its `45°` cleats.

---

## 5. Simulated Thermals & Noise (`24°C` Ambient)

| Configuration | Load | Fan Setting | Bare Die | `+40 PPI` Filter Die | `50%` Dust Die | Simulated Noise (`1.0 m`) |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: |
| **Single Duo Classic** | `280 W` | `1× T30` (`75%`) | `62.4°C` | `64.4°C` | `65.7°C` | `23.5 dBA` |
| **Full 3-Tier Flagship B** | **`735 W`** | `3× T30` (`75%`) | **`63.4°C`** | **`66.3°C`** | **`68.0°C`** | **`27.6 dBA`** |

*Want a lower center of gravity with `MS-A2` on the bottom? See [**Duo Slim Stack**](DUO_SLIM_STACK.md).*
