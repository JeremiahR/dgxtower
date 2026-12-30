# Stackable Desktop Series (`desktop_stack/`) — Bill of Materials (BOM) (`v2.3 Option B — Unified Compact`)

Parts list for building the stackable desktop enclosure modules — led by the **recommended flagship `2× Duo + MS-A2/Switch Head` 4-node workstation stack** (`64.4°C` +40 PPI, `-4.4°C` cooler than a monolithic 4-bay chamber, every body `< 800 g` = single `1 kg` spool with zero mid-print filament swaps and minimal ASA warp risk!), plus compact `Solo` and an optional monolithic `Quad` alternative — for NVIDIA DGX Spark / GB10 systems (*all 9 published OEM configurations in [`../../partner_models.json`](../../partner_models.json)*) and Minisforum MS-A2 + compact desktop switches.

**Consolidated 2-Fan Ecosystem Across Desktop + 12U Tower:**
- **`Phanteks T30-120` (`120 × 30 mm`, `M4 × 45 mm` + `M4 × 20 mm`):** Shared identically across **`Duo` (`1×`), `Quad` (`2×`), and `MS-A2 + Switch Head` (`1×`)** — all three share the exact same `Y = -121.0 mm` fan axis, `176.0 mm` single-piece Bezel (`Y = -186..-10`), `48`-seg cubic-Bezier S-curve rear-left alcove, and M4 bolt kit!
- **`ARCTIC P8 PWM PST` (`80 × 25 mm`, `M4 × 40 mm` / `M4 × 14 mm`):** Shared identically across compact **`Solo` (`1×`, `84.0 mm` H)** and the **12U Tower (`10×`)**! *(Oversized `Solo 92mm` retired in v2.3 — `Solo` on `1× P8` now achieves low-70s°C +40 PPI thermals on its own!)*

All **`18` production Desktop STL files** (`6.6 mm` Matte Black PETG-CF `Side40PPI_Bezel.stl` + `3.4 mm` Sandwiched Signal-Orange PETG `Orange_FilterGuard.stl` anti-suck-in mesh = exact `10.0 mm` total!) live in [`../stls/`](../stls/), share the **Unified Compact `231.2 × 216.0 mm` (`241.2 × 216.0 mm` w/ Bezel + Guard, `-20 mm` depth vs v2.2)** architectural footprint, and fit straight within a `250 × 250 × 250 mm` build volume (`max 249.8 mm`).

---

## 1. Fans & Power Control (Per Module — Only 2 Fan SKUs Ecosystem-Wide!)

| Module | Qty | Recommended Fan(s) | PWM Power / Control | Notes |
| :--- | :---: | :--- | :--- | :--- |
| **Solo** (`solo/`) | `1×` | `80 × 25 mm` ARCTIC P8 PWM PST *(same fan as 12U Tower!)* | 12V 4-pin PWM adapter or optional slide-on `Noctua NA-FC1` clip | `140 W` compact single-node (`84.0 mm` H · **`614.9 g`** real FDM, **`-24.3%`** vs v2.2) |
| **Duo [Recommended Primary]** (`duo/`) | `1×` | `120 × 30 mm` Phanteks T30 *(stack `2× Duo + Head` = 1× T30 3-pack!)* | 12V 4-pin PWM adapter or optional slide-on `Noctua NA-FC1` clip | `280 W` (`560 W` as `2× Duo` · `64.4°C` +40 PPI · `0.35°C` spread!) · `128.0 mm` H · **`870.2 g`** real FDM — **fits 1× 1 kg spool with 130 g spare!**, **`-27.6%`** |
| **MS-A2 + Switch/NIC Head** (`msa2_switch_head/`) | `1×` | `120 × 30 mm` Phanteks T30 *(or `120 × 25 mm` Noctua NF-A12x25)* | Optional slide-on [`DGX_Stack_Optional_NAFC1_Rear_Clip.stl`](../stls/optional/DGX_Stack_Optional_NAFC1_Rear_Clip.stl) | `175 W` (`150 W` MS-A2 + `25 W` switch · **`919.6 g`** real FDM — **fits 1× 1 kg spool!**, **`-23.4%`**); aligns vertically w/ `2× Duo` `120 mm` fan & `176 mm` Bezel |
| **Quad *(Optional Monolith)*** (`quad/`) | `2×` | `120 × 30 mm` Phanteks T30 *(or `2× 120 × 25 mm` fans)* | 12V 4-pin PWM adapter + 2-way PWM splitter | Optional seamless 4-bay alternative (`249.8 mm` · `1,534.2 g`, requires >1 kg spool swap & runs `+4.4°C` warmer than `2× Duo`) |

*v2.3 Bauhaus Exterior × Maximum-Aero Sculpted Interior Highlights:*
- **1.28M-Solve Organic S-Curved Lattice + 1.02M-Solve 3D Scimitar Turbine Fins:** Per-bay, per-vane `16`-Z-station × `48`-XY-segment sculpted 3D swept scimitar/crescent turbine fins (`(X, Z)` lean + C-bow + S-wave sweep + `(Y, Z)` crescent trailing-edge cutouts), **crease-free 28-station sculpted 3D cove-airfoil entry fairings** (`cove_radius ≈ 18 mm`, zero `90°` L-bracket crease on both left & right walls!), **organic 32-segment cubic-Bezier S-curved variable-height floor & counter-inflected upward-coffered ceiling vortex generators + streamlined `2.67×` NACA-teardrop hydrofoil petal islands**, continuous `32`-seg aerodynamic M4 nut pods w/ **pure clean circular `Ø 4.4 mm` M4 bolt bores (zero teardrops!)**, **Bauhaus Option 2 `38°` minimal diagonal pinstripe V-grooves** (`0.65 mm` deep, `9.0 mm` pitch, `16 mm` smooth perimeter border) on Top & Bottom decks, **matching staggered interior Left & Right sidewall horizontal `45°` V-channels**, continuous wrap-around `45°` horizontal V-grooves around Front, Right, AND `48`-seg exterior Cubic-Bezier S-Curve Rear-Left Alcove, revolved `16`-station true `cosh` catenary intake bellmouths (`0.00 cm²`), and catenary Rear Gate arcades.
- **Standard 4-Pin PWM Wire Groove:** Standard 26 AWG 4-pin PWM fan cables (`5.6 × 1.4 mm` flat ribbon or `Ø 3.0–3.5 mm` braided sleeve; Molex `47054-1000` connector stays outside the groove) route cleanly through a compact **`6.2 × 6.4 mm` (`39.7 mm² <= 45 mm²`)** recessed left-wall wire groove (`X = -90.0..-83.8 mm` on GB10; `X = -122.4..-116.2 mm` on Head-Unit) with `1.1 mm` `45°` upper/lower retaining guard lips directly into the optional vertical slide-on `NA-FC1` clip tucked inside the rear-left alcove.

---

## 2. Fasteners & Optional `40 PPI` Dust Filter Media

### Screws & Slide-In Captive Hex Nuts (Black Oxide / Stainless Steel — Zero Heat-Set Inserts Required)

Every mounting point across all 4 desktop modules features a **zero-support open-`+Y` slide-in captive M4 hex-nut slot** (`3.6 × 7.4 mm`) behind a `2.4 mm` solid ASA clamping wall — standard steel **ISO 4032 M4 hex nuts (`7.0 mm` AF × `3.2 mm` thick)** lock anti-rotationally with zero wrench required. Because v2.3 merges the old `Bezel` + `Retainer` into a single `10.0 mm` `Side40PPI_Bezel.stl` (`X = -158.0 .. -148.0`), **every bolt drops one standard ISO catalog length**:

| Module | Fan Bolts (ISO 4762 SHCS) | Rear-Cheek Bolts | Captive M4 Hex Nuts | Clamped Stack-Up (`>= +1.0 mm` past nut!) |
| :--- | :---: | :---: | :---: | :--- |
| **Solo** (`80 × 25 mm` P8) | **`4× M4 × 40 mm`** | **`2× M4 × 20 mm`** | **`6×` M4 hex nuts** | `8.0` Bezel pillar + `25.0` Fan + `0.2` clr + `2.4` Wall + `3.4` Nut = `39.0 mm` (`+1.0 mm`) |
| **Duo [Primary]** (`120 × 30 mm` T30) | **`4× M4 × 45 mm`** | **`2× M4 × 20 mm`** | **`6×` M4 hex nuts** | `8.0` Bezel+Guard + `30.0` Fan + `0.2` clr + `2.4` Wall + `3.4` Nut = `44.0 mm` (`+1.0 mm`) |
| **2× Duo + Head [Flagship 750 W]** | **`12× M4 × 45 mm`** | **`6× M4 × 20 mm`** | **`18×` M4 hex nuts** | 3 identical single-spool modules · 1× Phanteks T30 3-pack! |
| **MS-A2 + Switch Head** (`120 × 30 mm` T30) | **`4× M4 × 45 mm`** | **`2× M4 × 20 mm`** | **`6×` M4 hex nuts** | `8.0` Bezel+Guard + `30.0` Fan + `0.2` clr + `2.4` Wall + `3.4` Nut = `44.0 mm` (`+1.0 mm`) |
| **Quad *(Optional Monolith)*** (`2× T30`) | **`8× M4 × 45 mm`** | **`3× M4 × 20 mm`** | **`11×` M4 hex nuts** | `8.0` Bezel+Guard + `30.0` Fan + `0.2` clr + `2.4` Wall + `3.4` Nut = `44.0 mm` (`+1.0 mm`) |

*Rear-cheek stack-up (all 4 modules): `10.0` Bezel + `2.4` Body wall + `3.4` M4 nut = `15.8 mm` (`M4 × 20 mm` gives `+4.2 mm` full thread exit past nut with `>= 3.0 mm` blind bore relief; nuts drop straight in from the open `+Y` rear-left alcove!).*

### Optional Dust Filter Foam (Expanded-Area Top-Loading Cassette)

- **Material:** `40 PPI` washable open-cell reticulated polyurethane foam sheet, `6–10 mm` thick (snugly seated in the Bezel's `5.6 mm` top-loading expanded-area filter slot ahead of the fan frame at `X = -150.0`).
- **Cut-to-fit expanded pad dimensions (`+10 mm` wider face area vs v2.2):**
  - Solo: `90 × 78 mm` (`1` pad)
  - Duo: `120 × 122 mm` (`1` pad)
  - MS-A2 + Switch Head: `120 × 130 mm` (`1` pad)
  - Quad: `120 × 240 mm` (`1` strip)

---

## 3. 3D-Printed Parts (`desktop_stack/stls/`, `18 / 18` Zero-Support Rust `0.20 mm` CI-Verified)

Recommended local-printable hero palette (**zero mid-print filament swaps!**): **Matte Gray ASA** (`Tg ≈ 100°C`) for the Monolith Body, **Signal-Orange PETG** for the `3.4 mm` sandwiched `Orange_FilterGuard.stl` anti-suck-in mesh (exposing a crisp orange stripe all the way around!), and **Matte Black PETG-CF** (`Tg ≈ 80°C`) for the `6.6 mm` outer louvered `Side40PPI_Bezel.stl` & Rear Cable Gate. Do not use PLA.  
Recommended slicer baseline: **`0.20 mm` layer height, `3` walls (`1.26 mm`), `18%` gyroid infill, supports disabled** (optional `5 mm` outer brim for ASA warp control on tall bodies). All `18` desktop STLs are **pre-oriented flat on `Z = 0` (`+Z` up)** — drop directly into your slicer without rotating. Masses below are **real measured 3-wall + 18%-infill slicer grams** compared directly against `v2.2`.

### Solo (`desktop_stack/stls/solo/`) — **`614.9 g`** Real FDM (`1×` 1 kg spool · **`-24.3%`** vs `812.8 g` v2.2)
| STL File | Qty | Real FDM (`3w+18%`) | Notes |
| :--- | :---: | :---: | :--- |
| [`DGX_Stack_Solo_Monolith_Body.stl`](../stls/solo/DGX_Stack_Solo_Monolith_Body.stl) | `1` | `537.8 g` | Gray ASA · Front face flat on bed (`231.2 × 87.2 × 216.0 mm`, `0.08 cm² > 48°`); `7×` 3D scimitar fins + cove-airfoils + organic S-lattice & petals + `38°` Bauhaus decks |
| [`DGX_Stack_Solo_Side40PPI_Bezel.stl`](../stls/solo/DGX_Stack_Solo_Side40PPI_Bezel.stl) | `1` | `34.9 g` | Black PETG-CF · Outer louver face flat (`82.8 × 156.0 × 6.6 mm`, `0.00 cm²`); `78%` louvers + `cosh` catenary bellmouth + top-loading `40 PPI` foam slot |
| [`DGX_Stack_Solo_Orange_FilterGuard.stl`](../stls/solo/DGX_Stack_Solo_Orange_FilterGuard.stl) | `1` | `16.4 g` | **Signal-Orange PETG** · Guard mesh flat (`82.8 × 156.0 × 3.4 mm`, `0.00 cm²`); `91.0%` open anti-suck-in foam guard + fan collar + `3.4 mm` orange perimeter stripe |
| [`DGX_Stack_Solo_Rear_Cable_Gate.stl`](../stls/solo/DGX_Stack_Solo_Rear_Cable_Gate.stl) | `1` | `25.8 g` | Black PETG-CF · Rear face flat (`0.00 cm²`); rigid `45°` drop-in L-hooks + catenary arcades + 3 continuous cable lanes |

### Duo (`desktop_stack/stls/duo/`) — **`870.2 g`** Real FDM (**`1×` 1 kg spool!** · **`-27.6%`** vs `1,201.6 g` v2.2)
| STL File | Qty | Real FDM (`3w+18%`) | Notes |
| :--- | :---: | :---: | :--- |
| [`DGX_Stack_Duo_Monolith_Body.stl`](../stls/duo/DGX_Stack_Duo_Monolith_Body.stl) | `1` | `751.1 g` | Gray ASA · Compact `128.0 mm` H (`231.2 × 131.2 × 216.0 mm`, `0.09 cm² > 48°`); `1×` Phanteks T30-120 + `7×` 3D scimitar fins + cove-airfoils + organic S-lattice |
| [`DGX_Stack_Duo_Side40PPI_Bezel.stl`](../stls/duo/DGX_Stack_Duo_Side40PPI_Bezel.stl) | `1` | `50.2 g` | Black PETG-CF · Outer louver face flat (`126.8 × 176.0 × 6.6 mm`, `0.00 cm²`); `cosh` catenary bellmouth + top-loading `40 PPI` foam slot |
| [`DGX_Stack_Duo_Orange_FilterGuard.stl`](../stls/duo/DGX_Stack_Duo_Orange_FilterGuard.stl) | `1` | `22.0 g` | **Signal-Orange PETG** · Guard mesh flat (`126.8 × 176.0 × 3.4 mm`, `0.00 cm²`); `91.2%` open anti-suck-in foam guard + fan collar + `3.4 mm` orange stripe |
| [`DGX_Stack_Duo_Rear_Cable_Gate.stl`](../stls/duo/DGX_Stack_Duo_Rear_Cable_Gate.stl) | `1` | `46.9 g` | Black PETG-CF · Rear face flat (`0.00 cm²`); `4×` rigid `45°` drop-in L-hooks + 3 top-to-bottom lanes |

### Quad (`desktop_stack/stls/quad/`) — **`1,534.2 g`** Real FDM (`2×` 1 kg spools · **`-409.9 g` / `-21.1%`** vs `1,944.1 g` v2.2)
| STL File | Qty | Real FDM (`3w+18%`) | Notes |
| :--- | :---: | :---: | :--- |
| [`DGX_Stack_Quad_Monolith_Body.stl`](../stls/quad/DGX_Stack_Quad_Monolith_Body.stl) | `1` | `1,307.9 g` | Gray ASA · Front face flat (`231.2 × 249.8 × 216.0 mm`, `0.10 cm² > 48°`); 4-bay `7×` 3D scimitar fins + cove-airfoils + organic S-lattice & petals + `38°` Bauhaus decks |
| [`DGX_Stack_Quad_Side40PPI_Bezel.stl`](../stls/quad/DGX_Stack_Quad_Side40PPI_Bezel.stl) | `1` | `91.6 g` | Black PETG-CF · Outer louver face flat (`245.4 × 176.0 × 6.6 mm`, `0.00 cm²`); twin `cosh` catenary bellmouths + `40 PPI` foam slot |
| [`DGX_Stack_Quad_Orange_FilterGuard.stl`](../stls/quad/DGX_Stack_Quad_Orange_FilterGuard.stl) | `1` | `39.1 g` | **Signal-Orange PETG** · Guard mesh flat (`245.4 × 176.0 × 3.4 mm`, `0.00 cm²`); `91.2%` open anti-suck-in foam guard + twin fan collars + `3.4 mm` orange stripe |
| [`DGX_Stack_Quad_Rear_Cable_Gate.stl`](../stls/quad/DGX_Stack_Quad_Rear_Cable_Gate.stl) | `1` | `95.6 g` | Black PETG-CF · Rear face flat (`0.00 cm²`); `8×` rigid `45°` drop-in L-hooks + 3 top-to-bottom lanes + bottom-rear exit portal |

### MS-A2 + Switch/NIC Top Head-Unit (`desktop_stack/stls/msa2_switch_head/`) — **`919.6 g`** Real FDM (**`1×` 1 kg spool!** · **`-23.4%`** vs `1,200.0 g` v2.2)
| STL File | Qty | Real FDM (`3w+18%`) | Notes |
| :--- | :---: | :---: | :--- |
| [`DGX_Stack_MSA2Switch_Monolith_Body.stl`](../stls/msa2_switch_head/DGX_Stack_MSA2Switch_Monolith_Body.stl) | `1` | `713.9 g` | Gray ASA · Front face flat (`231.2 × 147.2 × 216.0 mm`, `0.09 cm² > 48°`); `7×` 3D scimitar fins + cove-airfoils + organic S-lattice + `22 mm` airfoil weir |
| [`DGX_Stack_MSA2Switch_Side40PPI_Bezel.stl`](../stls/msa2_switch_head/DGX_Stack_MSA2Switch_Side40PPI_Bezel.stl) | `1` | `62.7 g` | Black PETG-CF · Outer louver face flat (`142.8 × 176.0 × 6.6 mm`, `0.00 cm²`); `cosh` catenary bellmouth + `40 PPI` foam slot |
| [`DGX_Stack_MSA2Switch_Orange_FilterGuard.stl`](../stls/msa2_switch_head/DGX_Stack_MSA2Switch_Orange_FilterGuard.stl) | `1` | `30.3 g` | **Signal-Orange PETG** · Guard mesh flat (`142.8 × 176.0 × 3.4 mm`, `0.00 cm²`); `91.2%` open anti-suck-in foam guard + fan collar + `3.4 mm` orange stripe |
| [`DGX_Stack_MSA2Switch_Rear_Gate.stl`](../stls/msa2_switch_head/DGX_Stack_MSA2Switch_Rear_Gate.stl) | `1` | `52.7 g` | Black PETG-CF · Weight-relieved (`0.00 cm²`); `4×` rigid `45°` drop-in L-hooks + zero-port-block rear frame |
| [`DGX_Stack_MSA2Switch_Tray_Insert.stl`](../stls/msa2_switch_head/DGX_Stack_MSA2Switch_Tray_Insert.stl) | `1` | `60.0 g` | Signal-Orange PETG · Lightweight `2.2 mm` high-open-area diamond switch shelf w/ front & rear DC cord slots |

### Optional Back-Mount Accessory (`desktop_stack/stls/optional/`) — **`11.1 g`** Real ASA
| STL File | Qty | Real ASA (`3w+18%`) | Notes |
| :--- | :---: | :---: | :--- |
| [`DGX_Stack_Optional_NAFC1_Rear_Clip.stl`](../stls/optional/DGX_Stack_Optional_NAFC1_Rear_Clip.stl) | *Opt* | `11.1 g` | Prints flat `+Z` up (`0.03 cm² > 48°`); zero-flex vertical `-Z` slide into `Duo` (`Z = 44–96 mm`) or `Quad` (`Z = 94–146 mm`) Rear Gate Left Spine blind-bottom gravity-stopped `45°` undercut keyway (`X = -83.5..-80.0`), widened `18.6 mm` dial window, tucked cleanly inside the rear-left alcove |

---

## Estimated Cost Summary Per Build (Excluding Compute Nodes & Cables)

| Module | Real ASA (`3w+18%`) | Spools (`1 kg`) | Filament (`ASA`) | Fan(s) + PWM Adapter | Fasteners | Optional `40 PPI` Foam | Total Est. |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Solo** (`80 mm` P8) | `615 g` (`-24.3%`) | `1` | `~$13` | `~$20` | `~$5` | `+$23` *(multi-build sheet)* | `~$38–$61` |
| **Duo** (`120 mm` T30) | `870 g` (`-27.6%`) | **`1`** *(was 2!)* | `~$19` | `~$35–$45` | `~$6` | `+$23` *(multi-build sheet)* | `~$60–$93` |
| **Quad** (`2× 120 mm` T30) | `1,534 g` (`-21.1%`) | `2` | `~$34` | `~$75–$90` | `~$8` | `+$23` *(multi-build sheet)* | `~$117–$155` |
| **MS-A2 + Switch Head** (`120 mm` T30) | `920 g` (`-23.4%`) | **`1`** *(was 2!)* | `~$20` | `~$35–$45` | `~$6` | `+$23` *(multi-build sheet)* | `~$61–$94` |
