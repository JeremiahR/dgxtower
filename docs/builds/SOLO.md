# Solo Build Guide (`1×` DGX Spark — Smallest & Quietest Desk Box)

> [← Home](../../README.md) · [← Desk Mount Chooser](../DESKTOP_STACK.md) · [12U Rack](../TOWER_12U.md) · [Full Desktop BOM](../../dgx_stack/docs/PARTS_LIST_BOM.md)

**Problem solved:** *"I only have 1 DGX Spark and want the smallest, quietest forced-airflow box for my desk."*

<p align="center">
  <img src="../../dgx_stack/media/fit_tests/FIT_01_solo80_assembled_wires.jpg" alt="DGX Stack Solo Assembled" width="48%">
  <img src="../../dgx_stack/media/fit_tests/FIT_02_solo80_exploded_dropin.jpg" alt="DGX Stack Solo Exploded" width="48%">
</p>

## Trade-Offs (Is This Right for You?)

- **Why pick Solo:** Shortest height (`84 mm`), whisper-quiet (`18.4 dBA`), cheapest build (`~$38–$61` total), and prints in `~615 g` (well under `1` spool).
- **Trade-offs:** Holds only `1×` Spark. If you plan to buy a second Spark soon, [**Duo Slim**](DUO_SLIM_STACK.md) or [**Duo Slim Vert**](DUO_SLIM_VERT.md) cools `2×` Sparks with a single `120 mm` fan for nearly the same effort.
- **Compatibility:** Fits all `9` GB10 OEM SKUs (`NVIDIA`, `ASUS`, `Dell`, `HP`, `Lenovo`, `Acer`, `MSI`, `GIGABYTE`).

---

## 1. Download the STLs (`dgx_stack/stls/solo/`)

Every file is pre-oriented flat on `Z = 0` and passes `0.20 mm` zero-support CI (`0` islands, `0` cantilevers).

| STL File | Qty | Filament (`ASA`) | Role |
| :--- | :---: | :---: | :--- |
| [`DGX_Stack_Solo_Monolith_Body.stl`](../../dgx_stack/stls/solo/DGX_Stack_Solo_Monolith_Body.stl) | `1` | `537.8 g` | Main `84 mm`-tall forced-airflow chassis (`231.2 × 87.2 × 216.0 mm`) |
| [`DGX_Stack_Solo_Side40PPI_Bezel.stl`](../../dgx_stack/stls/solo/DGX_Stack_Solo_Side40PPI_Bezel.stl) | `1` | `34.9 g` | Front louver bezel + top-loading `40 PPI` filter slot |
| [`DGX_Stack_Solo_Orange_FilterGuard.stl`](../../dgx_stack/stls/solo/DGX_Stack_Solo_Orange_FilterGuard.stl) | `1` | `16.4 g` | `3.4 mm` anti-suck-in filter guard & accent stripe |
| [`DGX_Stack_Solo_Rear_Cable_Gate.stl`](../../dgx_stack/stls/solo/DGX_Stack_Solo_Rear_Cable_Gate.stl) | `1` | `25.8 g` | Tool-free `45°` drop-in rear cable gate (`3` cable lanes) |
| [`DGX_Stack_Optional_NAFC1_Rear_Clip.stl`](../../dgx_stack/stls/solo/DGX_Stack_Optional_NAFC1_Rear_Clip.stl) | *Opt `1`* | `10.7 g` | Drop-in French-cleat clip for `Noctua NA-FC1` fan dial |

---

## 2. Print Settings (Zero Supports)

- **Build plate:** Fits any `250 × 250 × 250 mm` printer. **Do not rotate STLs.**
- **Material:** **ASA** (recommended, `Tg ≈ 100°C`) or **PETG / PETG-CF** (`Tg ≈ 80°C`). **No PLA.**
- **Slicer baseline:** `0.20 mm` layer height · `3` walls (`1.26 mm`) · `18–20%` gyroid infill · **Supports OFF** · optional `5 mm` outer brim on the body.
- **Total filament:** `~615 g` (`1× 1 kg` spool). Optional colorway: Gray/White ASA Body + Signal-Orange PETG Filter Guard + Black PETG-CF Bezel & Gate.

---

## 3. Hardware to Buy

- **Fan:** `1× ARCTIC P8 PWM PST` (`80 × 80 × 25 mm`)
- **Fan control:** `1× Noctua NA-FC1` PWM controller + `12V` USB-C/SATA adapter (optional if driving PWM externally)
- **Fasteners (100% M4, zero heat-set inserts):**
  - `4× M4 × 40 mm` socket-head cap screws (fan + guard + bezel)
  - `2× M4 × 20 mm` socket-head cap screws (rear bezel cheek)
  - `6× ISO 4032 M4` steel hex nuts
- **Optional dust filter:** `1×` pad of `40 PPI` washable reticulated foam (`6–10 mm` thick), cut to **`90 × 78 mm`**.

---

## 4. Step-by-Step Build Instructions

1. **Drop in `6×` captive M4 hex nuts:** Slide standard steel M4 nuts into the open `+Y` nut slots on the front bulkhead of the printed body.
2. **Slide in the DGX Spark:** Insert your Spark/GB10 cleanly from the open rear bay until it seats on the internal rails.
3. **Route the fan wire & mount the `80 mm` fan:** Seat the `ARCTIC P8` in the front plenum (blowing *into* the case) and tuck its 4-pin PWM wire into the left-wall wire groove.
4. **Bolt on guard & bezel:** Layer the `Orange_FilterGuard` + `Side40PPI_Bezel` over the fan and tighten `4× M4 × 40 mm` + `2× M4 × 20 mm` bolts into the captive nuts. Drop the `90 × 78 mm` `40 PPI` foam pad into the top slot if desired.
5. **Hang the rear gate & `NA-FC1` clip:** Lower the `Rear_Cable_Gate` (and optional `NA-FC1` clip) straight down into the rear `45°` French cleats—tool-free lift-off for servicing.

---

## 5. Simulated Thermals & Noise (`24°C` Ambient)

| Load | Fan Setting | Bare Die | `+40 PPI` Filter Die | `50%` Dust Die | Simulated Noise (`1.0 m`) |
| :---: | :--- | :---: | :---: | :---: | :---: |
| `140 W` | `1× ARCTIC P8` (`85%` PWM) | `68.4°C` | `72.9°C` | `75.7°C` | **`18.4 dBA`** |

*Need full specs or OEM fit tables? See [Thermals & OEM](../THERMALS_AND_OEM.md) and [Desktop BOM](../../dgx_stack/docs/PARTS_LIST_BOM.md).*
