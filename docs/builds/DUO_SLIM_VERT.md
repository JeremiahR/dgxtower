# Duo Slim Vert Build Guide (`2–4×` Sparks — Standing Vertically Side-by-Side)

> [← Home](../../README.md) · [← Desk Mount Chooser](../DESKTOP_STACK.md) · [12U Rack](../TOWER_12U.md) · [Full Desktop BOM](../../dgx_stack/docs/PARTS_LIST_BOM.md)

**Problem solved:** *"I want my DGX Sparks to stand vertically next to each other for the narrowest desk footprint and natural upward chimney cooling."*

<p align="center">
  <img src="../../dgx_stack/media/fit_tests/FIT_15_duo_slim_vert_assembled_wires.jpg" alt="Duo Slim Vert Assembled" width="48%">
  <img src="../../dgx_stack/media/fit_tests/FIT_16_duo_slim_vert_exploded_dropin.jpg" alt="Duo Slim Vert Exploded" width="48%">
</p>

## Trade-Offs (Is This Right for You?)

- **Why pick Duo Slim Vert:** Narrowest desk width (`125.4 mm` per `2×` Sparks — `4×` Sparks fit side-by-side in `~255 mm`), smallest volume (`5.96 L`), `1×` spool print (`~777 g`), and **best passive safety** (`-6.7°C` cooler than horizontal if a fan ever stalls thanks to vertical chimney convection).
- **Trade-offs:** Designed to stand upright on its `+X` feet—it does **not** stack vertically on top of an `MS-A2 + Switch` base. If you want a single vertical 3-tier tower (`MS-A2` + `4×` Sparks), pick [**Duo Slim Stack**](DUO_SLIM_STACK.md) or [**Duo Classic Stack**](DUO_CLASSIC_STACK.md) instead.
- **Built for vertical gravity:** Uses dedicated **`+X`-gravity** Rear Cable Gate and Vertical `NA-FC1` Clip so nothing can slide out under vertical orientation.

---

## 1. Download the STLs (`dgx_stack/stls/duo_slim_vert/`)

Print **1 set** for `2×` Sparks, or **2 sets** side-by-side for `4×` Sparks. Every file is pre-oriented flat on `Z = 0` (`0` supports).

| STL File | Qty (2 Sparks / 4 Sparks) | Filament (`ASA`) | Role |
| :--- | :---: | :---: | :--- |
| [`DGX_Stack_DuoSlimVert_Monolith_Body.stl`](../../dgx_stack/stls/duo_slim_vert/DGX_Stack_DuoSlimVert_Monolith_Body.stl) | `1` / `2` | `664.2 g` ea | Vertical fan-up `5.96 L` body w/ `4×` `41°` bottom feet & `38°` pinstripes on both facades |
| [`DGX_Stack_DuoSlimVert_Side40PPI_Bezel.stl`](../../dgx_stack/stls/duo_slim_vert/DGX_Stack_DuoSlimVert_Side40PPI_Bezel.stl) | `1` / `2` | `45.4 g` ea | Top-facing louver bezel + `cosh` bellmouth + `40 PPI` filter slot |
| [`DGX_Stack_DuoSlimVert_Orange_FilterGuard.stl`](../../dgx_stack/stls/duo_slim_vert/DGX_Stack_DuoSlimVert_Orange_FilterGuard.stl) | `1` / `2` | `19.3 g` ea | `3.4 mm` anti-suck-in filter guard supporting foam flat under vertical gravity |
| [`DGX_Stack_DuoSlimVert_Rear_Cable_Gate.stl`](../../dgx_stack/stls/duo_slim_vert/DGX_Stack_DuoSlimVert_Rear_Cable_Gate.stl) | `1` / `2` | `40.7 g` ea | Re-oriented **`+X`-gravity** `45°` top French-cleat Rear Cable Gate |
| [`DGX_Stack_DuoSlimVert_NAFC1_Rear_Clip.stl`](../../dgx_stack/stls/duo_slim_vert/DGX_Stack_DuoSlimVert_NAFC1_Rear_Clip.stl) | *Opt `1`* | `7.7 g` | Dedicated **`+X`-gravity** vertical `Noctua NA-FC1` clip (only `1` needed even for `2×` units) |

---

## 2. Print Settings (Zero Supports)

- **Build plate:** Fits any `250 × 250 × 250 mm` printer (`230.3 × 125.4 × 201.6 mm` body). **Do not rotate STLs.**
- **Material:** **ASA** (recommended, `Tg ≈ 100°C`) or **PETG / PETG-CF** (`Tg ≈ 80°C`). **No PLA.**
- **Slicer baseline:** `0.20 mm` layer height · `3` walls (`1.26 mm`) · `18–20%` gyroid infill · **Supports OFF** · optional `5 mm` outer brim on the body.
- **Total filament:** `~777 g` per `2`-Spark unit (`1× 1 kg` spool per unit).

---

## 3. Hardware to Buy (Per `2`-Spark Unit)

- **Fan:** `1× Phanteks T30-120` (`120 × 120 × 30 mm`) *(double for `4×` Sparks)*
- **Fan control:** `1× Noctua NA-FC1` PWM controller + `12V` power adapter (add a `2-way` 4-pin PWM splitter if running `2×` units side-by-side from one dial)
- **Fasteners (100% M4, zero heat-set inserts):**
  - `4× M4 × 45 mm` socket-head cap screws (fan + guard + bezel)
  - `2× M4 × 20 mm` socket-head cap screws (rear bezel cheek)
  - `6× ISO 4032 M4` steel hex nuts
- **Optional dust filter:** `1×` pad of `40 PPI` washable reticulated foam (`6–10 mm` thick), cut to **`120 × 122 mm`** per unit.

---

## 4. Step-by-Step Build Instructions

1. **Drop in `6×` captive M4 hex nuts:** Slide steel M4 nuts into the open `+Y` bulkhead nut slots on the body.
2. **Mount the top fan, guard & bezel:** Place the `Phanteks T30-120` into the top fan plenum, tuck its PWM wire into the recessed left-wall wire groove, layer `Orange_FilterGuard` + `Side40PPI_Bezel`, and tighten `4× M4 × 45 mm` + `2× M4 × 20 mm` bolts.
3. **Stand the unit on its `+X` feet:** Flip the chassis upright onto its `4×` integral `41°` feet (`4.5 mm` intake clearance underneath).
4. **Slide in `2×` DGX Sparks:** Insert both Spark blades vertically from the rear bay; route power & QSFP28/Ethernet cables cleanly out the rear.
5. **Drop in the vertical rear gate & `NA-FC1` clip:** Hook `DuoSlimVert_Rear_Cable_Gate` (and `DuoSlimVert_NAFC1_Rear_Clip` on one unit) straight down into the top `+X`-gravity French cleats. Insert the optional `120 × 122 mm` `40 PPI` foam pad into the top bezel slot.

---

## 5. Simulated Thermals & Noise (`24°C` Ambient)

| Load (per unit) | Fan Setting | Bare Die | `+40 PPI` Filter Die | `50%` Dust Die | Simulated Noise (`1.0 m`) |
| :---: | :--- | :---: | :---: | :---: | :---: |
| `280 W` (`2×` GB10) | `1× Phanteks T30-120` (`75%` PWM) | **`63.5°C`** | **`65.6°C`** | **`67.0°C`** | **`23.3 dBA`** |

*Want to compare against horizontal stacking? See [Desk Mount Chooser](../DESKTOP_STACK.md) or [Thermals & OEM](../THERMALS_AND_OEM.md).*
