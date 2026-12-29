# Stackable Desktop Series (`desktop_stack/`) — Bill of Materials (BOM)

Parts list for building any of the four desktop enclosure configurations (`1×` Solo, `2×` Duo Stackable, `2×` Duo Standalone, or `4×` Quad) for NVIDIA DGX Spark / GB10 systems (*DGX Spark FE, ASUS Ascent GX10, Dell Pro Max GB10, Lenovo ThinkStation PGX, Acer Veriton GN100, MSI EdgeXpert, or HP ZGX Nano*).

All `21` STL files are located in [`../stls/`](../stls/) and fit within a `250 × 250 × 250 mm` build volume.

---

## 1. Fans & Power Control (Per Module)

| Build | Qty | Recommended Fan(s) | PWM Power / Control | Notes |
| :--- | :---: | :--- | :--- | :--- |
| **`1×` Solo** (`1x_solo/`) | `1×` | `80 × 25 mm` ARCTIC P8 PWM PST | 12V 4-pin PWM adapter or Noctua NA-FC1 | `140 W` single-node load |
| **`2×` Duo Stackable** (`2x_duo_stackable/`) | `1×` | `140 × 25 mm` Noctua NF-A14x25 G2 *(or ARCTIC P14 Max)* | 12V 4-pin PWM adapter or Noctua NA-FC1 | Interlocks vertically (`2× + 2×` = `4` nodes with `2×` fans + 2-way PWM splitter) |
| **`2×` Duo Standalone — 140 mm** (`2x_duo_standalone/`) | `1×` | `140 × 25 mm` Noctua NF-A14x25 G2 *(or ARCTIC P14 Max)* | 12V 4-pin PWM adapter or Noctua NA-FC1 | Flat bottom (non-stacking); supports bare plate, front cassette, or behind-fan cage |
| **`2×` Duo Standalone — 120 mm** (`2x_duo_standalone/`) | `1×` | `120 × 30 mm` Phanteks T30 *(or `120 × 25 mm` Noctua NF-A12x25)* | 12V 4-pin PWM adapter or Noctua NA-FC1 | Uses the `120mm` side fan plate or 2-piece `120mm` filter cassette |
| **`4×` Quad** (`4x_quad/`) | `2×` | `120 × 30 mm` Phanteks T30 *(or `2× 120 × 25 mm` fans)* | 12V 4-pin PWM adapter + 2-way PWM splitter | `560 W` four-node load in a single printed body |

---

## 2. Fasteners & Optional `40 PPI` Dust Filter Media

### Screws (Black Oxide / Black Stainless Steel)

| Build | Qty | Fastener Spec | Purpose |
| :--- | :---: | :--- | :--- |
| **`1×` Solo** | `4×` | `M4 × 45 mm` socket head cap screws (`+ 4× M4` washers) | Clamps 2-piece `40 PPI` bezel (`13.5 mm`) + retainer (`7.0 mm`) + `25 mm` fan into body M4 bores |
| **`2×` Duo Stackable** | `4×` | `M4 × 45 mm` socket head cap screws (`+ 4× M4` washers) | Clamps 2-piece `40 PPI` bezel (`13.5 mm`) + retainer (`7.0 mm`) + `25 mm` fan into body M4 bores |
| **`2×` Duo Standalone (140 mm bare plate)** | `4×` | `M4 × 35 mm` socket head cap screws (`+ 4× M4` washers) | Clamps `7.0 mm` side fan plate + `25 mm` fan into body M4 bores |
| **`2×` Duo Standalone (140 mm front cassette)** | `4×` | `M4 × 45 mm` socket head cap screws (`+ 4× M4` washers) | Clamps `13.5 mm` bezel + `7.0 mm` retainer + `25 mm` fan |
| **`2×` Duo Standalone (140 mm behind-fan cage)** | `4×` + `4×` | `4× M4 × 35 mm` (front) + `4× M4 × 12 mm` (rear cage) | Mounts bare plate + fan, plus `DGX_Duo_BehindFan_40PPI_Foam_Cage_140mm.stl` to rear fan holes |
| **`2×` Duo Standalone (120 mm bare / cassette)** | `4×` + `4×` | `4× M4 × 25 mm` (plate/cassette to body) + `4× M4 × 35 mm` (`30 mm` fan) or `M4 × 30 mm` (`25 mm` fan) + `4× M4` nuts | Bolts `140 mm` outer bezel/retainer to body and mounts `120 mm` fan on inner `105 mm` pitch holes |
| **`4×` Quad** | `8×` | `M4 × 50 mm` socket head cap screws (`+ 8× M4` washers) | Clamps 2-piece `40 PPI` bezel + retainer + dual `120 × 30 mm` fans (use `M4 × 45 mm` for `25 mm` fans) |
| *(Optional)* | `4–8×` | `M4 × 6 mm × Ø6 mm` brass heat-set inserts | Optional for repeated fan swaps; M4 screws also direct-tap into ASA |

### Optional Dust Filter Foam

- **Material:** `40 PPI` washable open-cell reticulated polyurethane foam sheet, `9.4 mm` (`0.37"`) thick (standard `24.5" × 12" × 0.37"` sheet, `~$23` — one sheet covers multiple builds).
- **Cut-to-fit pad dimensions:**
  - `1×` Solo: `74 × 74 × 9.4 mm` (`1` pad)
  - `2×` Duo (`140 mm` or `120 mm` cassette): `134 × 134 × 9.4 mm` (`1` pad; one sheet yields `8+` pads)
  - `2×` Duo Behind-Fan Cage (`140 mm`): `124 × 124 × 9.4 mm` (`1` pad)
  - `4×` Quad: `140 × 234 × 9.4 mm` (`1` strip)

---

## 3. 3D-Printed Parts & Estimated Filament Mass (`desktop_stack/stls/`)

Recommended filament: **ASA** (`Tg ≈ 100°C`) or **PETG-CF** (`Tg ≈ 80°C`). Do not use PLA (softens near `55–60°C`).  
Recommended slicer baseline: `0.20 mm` layer height, `3` perimeters, `18%` gyroid infill, **supports disabled** (optional `5 mm` outer brim for ASA warp control on tall bodies). All `21` desktop STLs are **pre-oriented flat on `Z = 0` (`+Z` up)** — drop directly into your slicer without rotating.

Estimated ASA masses below are computed from exact STL solid volumes at `1.07 g/cm³` with `~42%` effective print fill (`3` walls + `18%` infill). Actual mass varies slightly with slicer wall/infill settings.

### `1×` Solo (`desktop_stack/stls/1x_solo/`) — `~593 g` Total (`1×` 1 kg spool)
| STL File | Solid Vol. (`cm³`) | Est. ASA Mass |
| :--- | :---: | :---: |
| [`DGX_Stack_1x_Monolith_Body.stl`](../stls/1x_solo/DGX_Stack_1x_Monolith_Body.stl) | `1,259` | `~566 g` |
| [`DGX_Stack_1x_Rear_Cable_Gate.stl`](../stls/1x_solo/DGX_Stack_1x_Rear_Cable_Gate.stl) | `17` | `~8 g` |
| [`DGX_Stack_1x_Side40PPI_Bezel.stl`](../stls/1x_solo/DGX_Stack_1x_Side40PPI_Bezel.stl) | `16` | `~7 g` |
| [`DGX_Stack_1x_Side40PPI_Retainer.stl`](../stls/1x_solo/DGX_Stack_1x_Side40PPI_Retainer.stl) | `27` | `~12 g` |

### `2×` Duo Stackable (`desktop_stack/stls/2x_duo_stackable/`) — `~781 g` Total (`1×` 1 kg spool per module)
| STL File | Solid Vol. (`cm³`) | Est. ASA Mass |
| :--- | :---: | :---: |
| [`DGX_Stack_2x_Monolith_Body.stl`](../stls/2x_duo_stackable/DGX_Stack_2x_Monolith_Body.stl) | `1,599` | `~718 g` |
| [`DGX_Stack_2x_Rear_Cable_Gate.stl`](../stls/2x_duo_stackable/DGX_Stack_2x_Rear_Cable_Gate.stl) | `36` | `~16 g` |
| [`DGX_Stack_2x_Side40PPI_Bezel.stl`](../stls/2x_duo_stackable/DGX_Stack_2x_Side40PPI_Bezel.stl) | `39` | `~17 g` |
| [`DGX_Stack_2x_Side40PPI_Retainer.stl`](../stls/2x_duo_stackable/DGX_Stack_2x_Side40PPI_Retainer.stl) | `68` | `~30 g` |

*Note: A `2× + 2×` interlocked 4-node stack prints two full `2×` sets (`~1.56 kg` total, `2×` 1 kg spools).*

### `2×` Duo Standalone (`desktop_stack/stls/2x_duo_standalone/`) — `~769–815 g` Total (`1×` 1 kg spool)
| STL File | Solid Vol. (`cm³`) | Est. ASA Mass | Notes |
| :--- | :---: | :---: | :--- |
| [`DGX_Duo_Monolith_Body.stl`](../stls/2x_duo_standalone/DGX_Duo_Monolith_Body.stl) | `1,599` | `~719 g` | Flat-bottom non-stacking body |
| [`DGX_Duo_Rear_Cable_Gate.stl`](../stls/2x_duo_standalone/DGX_Duo_Rear_Cable_Gate.stl) | `36` | `~16 g` | All-ports rear cover |
| [`DGX_Duo_Side_Fan_Plate_140mm.stl`](../stls/2x_duo_standalone/DGX_Duo_Side_Fan_Plate_140mm.stl) | `75` | `~34 g` | *Pick one side-plate option:* bare `140 mm` |
| [`DGX_Duo_Side_Fan_Plate_120mm.stl`](../stls/2x_duo_standalone/DGX_Duo_Side_Fan_Plate_120mm.stl) | `137` | `~62 g` | *Or:* bare `120 mm` |
| [`DGX_Duo_40PPI_FrontCassette_Bezel_140mm.stl`](../stls/2x_duo_standalone/DGX_Duo_40PPI_FrontCassette_Bezel_140mm.stl) + [`Retainer_140mm.stl`](../stls/2x_duo_standalone/DGX_Duo_40PPI_FrontCassette_Retainer_140mm.stl) | `39 + 68` | `~47 g` | *Or:* 2-piece `140 mm` `40 PPI` front cassette |
| [`DGX_Duo_40PPI_FrontCassette_Bezel_120mm.stl`](../stls/2x_duo_standalone/DGX_Duo_40PPI_FrontCassette_Bezel_120mm.stl) + [`Retainer_120mm.stl`](../stls/2x_duo_standalone/DGX_Duo_40PPI_FrontCassette_Retainer_120mm.stl) | `47 + 131` | `~80 g` | *Or:* 2-piece `120 mm` `40 PPI` front cassette |
| [`DGX_Duo_BehindFan_40PPI_Foam_Cage_140mm.stl`](../stls/2x_duo_standalone/DGX_Duo_BehindFan_40PPI_Foam_Cage_140mm.stl) | `16` | `~7 g` | *Optional:* behind-fan cage (pairs with bare `140 mm` plate) |

### `4×` Quad (`desktop_stack/stls/4x_quad/`) — `~1,254 g` Total (`2×` 1 kg spools)
| STL File | Solid Vol. (`cm³`) | Est. ASA Mass |
| :--- | :---: | :---: |
| [`DGX_Stack_4x_Monolith_Body.stl`](../stls/4x_quad/DGX_Stack_4x_Monolith_Body.stl) | `2,479` | `~1,114 g` |
| [`DGX_Stack_4x_Rear_Cable_Gate.stl`](../stls/4x_quad/DGX_Stack_4x_Rear_Cable_Gate.stl) | `72` | `~32 g` |
| [`DGX_Stack_4x_Side40PPI_Bezel.stl`](../stls/4x_quad/DGX_Stack_4x_Side40PPI_Bezel.stl) | `76` | `~34 g` |
| [`DGX_Stack_4x_Side40PPI_Retainer.stl`](../stls/4x_quad/DGX_Stack_4x_Side40PPI_Retainer.stl) | `165` | `~74 g` |

---

## Estimated Cost Summary Per Build (Excluding Compute Nodes & Cables)

| Build | Filament (`ASA`) | Fan(s) + PWM Adapter | Fasteners | Optional `40 PPI` Foam | Total Est. |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`1×` Solo** | `~$15` | `~$20` | `~$5` | `+$23` *(multi-build sheet)* | `~$40–$63` |
| **`2×` Duo** (`140 mm` or `120 mm`) | `~$20` | `~$40–$50` | `~$6` | `+$23` *(multi-build sheet)* | `~$66–$99` |
| **`2× + 2×` Interlocked Stack** | `~$40` | `~$80–$95` | `~$10` | `+$23` *(multi-build sheet)* | `~$130–$168` |
| **`4×` Quad** (`2× 120 mm`) | `~$32` | `~$75–$90` | `~$8` | `+$23` *(multi-build sheet)* | `~$115–$153` |
