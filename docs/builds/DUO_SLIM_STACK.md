# Duo Slim Stack Build Guide (`2–4×` Sparks + Optional `MS-A2` Base — Flagship Weighted Tower)

> [← Home](../../README.md) · [← Desk Mount Chooser](../DESKTOP_STACK.md) · [12U Rack](../TOWER_12U.md) · [Full Desktop BOM](../../dgx_stack/docs/PARTS_LIST_BOM.md)

**Problem solved:** *"I want to stack 2 or 4 DGX Sparks vertically on my desk (optionally on top of a heavy MS-A2 + switch base) using 1-spool prints."*

<p align="center">
  <img src="../../dgx_stack/media/fit_tests/FIT_17_stack_msa2_base_2x_duo_slim_wired_fit.jpg" alt="Flagship A Weighted Base 3-Tier Stack" width="48%">
  <img src="../../dgx_stack/media/fit_tests/FIT_13_duo_slim_assembled_wires.jpg" alt="Single Duo Slim Wired" width="48%">
</p>

## Trade-Offs (Is This Right for You?)

- **Why pick Duo Slim Stack *(Recommended)*:** Lowest center of gravity (heavy `MS-A2 + Switch` sits on the bottom), lightest 2-Spark module (`6.24 L`, `~798 g` — leaves `200 g` spare on a `1 kg` spool), and self-centering `45°` pyramidal pins lock tiers together with zero screws. Works equally well as a standalone `2`-Spark box, a `2× Duo Slim` (`4`-Spark) stack, or the full `735 W` 3-tier **Flagship A** (`398.4 mm` tall).
- **Trade-offs:** Because `Duo Slim` is trimmed narrower than the `MS-A2` base (`225.8 mm` vs. `231.2 mm`), the 3-tier stack has a subtle architectural step above the base. If you prefer every tier to share the exact same outer walls, pick [**Duo Classic Stack**](DUO_CLASSIC_STACK.md).

---

## 1. Download the STLs

Every file is pre-oriented flat on `Z = 0` (`0` supports). Print `1×` Duo Slim for `2` Sparks, `2×` Duo Slim for `4` Sparks, and add the `MS-A2 + Switch` base if you want the full 3-tier tower.

### A. Duo Slim Tier (`dgx_stack/stls/duo_slim/`) — Print `×1` (`2` Sparks) or `×2` (`4` Sparks)

| STL File | Qty (per tier) | Filament (`ASA`) | Role |
| :--- | :---: | :---: | :--- |
| [`DGX_Stack_DuoSlim_Monolith_Body.stl`](../../dgx_stack/stls/duo_slim/DGX_Stack_DuoSlim_Monolith_Body.stl) | `1` | `701.6 g` | Interlocking `6.24 L` 2-Spark body w/ `45°` pyramidal pins + top sockets |
| [`DGX_Stack_DuoSlim_Side40PPI_Bezel.stl`](../../dgx_stack/stls/duo_slim/DGX_Stack_DuoSlim_Side40PPI_Bezel.stl) | `1` | `46.5 g` | Front louver bezel + `cosh` bellmouth + `40 PPI` filter slot |
| [`DGX_Stack_DuoSlim_Orange_FilterGuard.stl`](../../dgx_stack/stls/duo_slim/DGX_Stack_DuoSlim_Orange_FilterGuard.stl) | `1` | `20.7 g` | `3.4 mm` anti-suck-in filter guard & orange perimeter stripe |
| [`DGX_Stack_DuoSlim_Rear_Cable_Gate.stl`](../../dgx_stack/stls/duo_slim/DGX_Stack_DuoSlim_Rear_Cable_Gate.stl) | `1` | `28.9 g` | Tool-free `45°` drop-in Rear Cable Gate (`3` vertical cable lanes) |
| [`DGX_Stack_Optional_NAFC1_Rear_Clip.stl`](../../dgx_stack/stls/duo_slim/DGX_Stack_Optional_NAFC1_Rear_Clip.stl) | *`1` per stack* | `10.7 g` | Print **only 1** for the bottom-most unit (skip if using MS-A2 Base below) |

### B. Optional Bottom Base: `MS-A2 + Switch` (`dgx_stack/stls/msa2_switch_head/`) — Print `×1` for Flagship A

| STL File | Qty | Filament (`ASA`) | Role |
| :--- | :---: | :---: | :--- |
| [`DGX_Stack_MSA2Switch_Monolith_Body.stl`](../../dgx_stack/stls/msa2_switch_head/DGX_Stack_MSA2Switch_Monolith_Body.stl) | `1` | `713.9 g` | `144 mm`-tall weighted base for `1×` MS-A2 + `1×` 8-port switch |
| [`DGX_Stack_MSA2Switch_Side40PPI_Bezel.stl`](../../dgx_stack/stls/msa2_switch_head/DGX_Stack_MSA2Switch_Side40PPI_Bezel.stl) | `1` | `62.7 g` | Front louver bezel + `40 PPI` filter slot |
| [`DGX_Stack_MSA2Switch_Orange_FilterGuard.stl`](../../dgx_stack/stls/msa2_switch_head/DGX_Stack_MSA2Switch_Orange_FilterGuard.stl) | `1` | `30.3 g` | `3.4 mm` anti-suck-in filter guard |
| [`DGX_Stack_MSA2Switch_Rear_Gate.stl`](../../dgx_stack/stls/msa2_switch_head/DGX_Stack_MSA2Switch_Rear_Gate.stl) | `1` | `52.7 g` | Open-port drop-in rear frame (zero port occlusion) |
| [`DGX_Stack_MSA2Switch_Tray_Insert.stl`](../../dgx_stack/stls/msa2_switch_head/DGX_Stack_MSA2Switch_Tray_Insert.stl) | `1` | `60.0 g` | Ventilated diamond switch shelf w/ front & rear DC cord slots |
| [`DGX_Stack_Optional_NAFC1_Rear_Clip.stl`](../../dgx_stack/stls/msa2_switch_head/DGX_Stack_Optional_NAFC1_Rear_Clip.stl) | `1` | `10.7 g` | Single `NA-FC1` clip on the bottom base controls all `3` fans |

---

## 2. Print Settings (Zero Supports)

- **Build plate:** Every part fits a `250 × 250 × 250 mm` bed. **Do not rotate STLs.**
- **Material:** **ASA** (recommended, `Tg ≈ 100°C`) or **PETG / PETG-CF** (`Tg ≈ 80°C`). **No PLA.**
- **Slicer baseline:** `0.20 mm` layer height · `3` walls (`1.26 mm`) · `18–20%` gyroid infill · **Supports OFF** · optional `5 mm` outer brim on bodies.
- **Total filament:** `~798 g` per `Duo Slim` (`1` spool each) + `~920 g` for `MS-A2 + Switch` (`1` spool). Full 3-tier tower = **`3× 1 kg` spools**.

---

## 3. Hardware to Buy

| Item | `1× Duo Slim` (`2` Sparks) | Full 3-Tier Flagship A (`4` Sparks + `MS-A2`) |
| :--- | :--- | :--- |
| **Fans** | `1× Phanteks T30-120` | `3× Phanteks T30-120` *(buy the 3-pack!)* |
| **Fan control** | `1× Noctua NA-FC1` + `12V` adapter | `1× Noctua NA-FC1` + `3-way` 4-pin PWM splitter + `12V` adapter |
| **M4 bolts & nuts** *(zero heat-set inserts)* | `4× M4×45` · `2× M4×20` · `6× M4` hex nuts | `12× M4×45` · `6× M4×20` · `18× M4` hex nuts |
| **Optional `40 PPI` foam** (`6–10 mm`) | `1×` pad `120 × 122 mm` | `2×` pads `120 × 122 mm` + `1×` pad `120 × 130 mm` |

---

## 4. Step-by-Step Build Instructions

1. **Seat captive M4 hex nuts:** Slide `6×` steel M4 nuts into the open `+Y` front bulkhead pockets of each printed body.
2. **Load compute hardware:** Slide `2×` DGX Sparks into each `Duo Slim` body from the rear. For the `MS-A2` base, slide the MS-A2 into the bottom bay, then slide the ventilated `Tray_Insert` + 8-port switch into the upper bay.
3. **Bolt on fans, guards & bezels:** Place each `Phanteks T30-120` into the front plenum, tuck its PWM wire down the left-wall wire groove, layer `Orange_FilterGuard` + `Side40PPI_Bezel`, and tighten `4× M4 × 45 mm` + `2× M4 × 20 mm` bolts per tier. Drop in the optional `40 PPI` foam pads from the top slot.
4. **Stack the tiers (no screws):** Place the `MS-A2 + Switch` base on your desk, then lower the first and second `Duo Slim` modules straight onto the `45°` pyramidal interlocking pins.
5. **Wire & hang the rear gates:** Clip **one** `NA-FC1` onto the bottom base, connect all fans with the 3-way PWM splitter, run power/QSFP28/Cat6A neatly down the rear umbilical, and drop each Rear Cable Gate into its `45°` French cleats.

---

## 5. Simulated Thermals & Noise (`24°C` Ambient)

| Configuration | Load | Fan Setting | Bare Die | `+40 PPI` Filter Die | `50%` Dust Die | Simulated Noise (`1.0 m`) |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: |
| **Single Duo Slim** | `280 W` | `1× T30` (`75%`) | `64.8°C` | `67.0°C` | `68.4°C` | `23.3 dBA` |
| **MS-A2 + Switch Base** | `175 W` | `1× T30` (`75%`) | `63.4°C` | `66.3°C` | `68.0°C` | `20.7 dBA` |
| **Full 3-Tier Flagship A** | **`735 W`** | `3× T30` (`75%`) | **`64.8°C`** | **`67.0°C`** | **`68.4°C`** | **`27.5 dBA`** |

*Prefer an identical flush footprint on every tier? Compare with [**Duo Classic Stack**](DUO_CLASSIC_STACK.md).*
