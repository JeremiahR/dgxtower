# Stackable Desktop Series (`dgx_stack/`) — Bill of Materials (BOM) (`v2.5 — Flagship MS-A2 + 2× Duo Slim, Duo Slim Vert w/ +X Locks & Unified Duo Classic`)

> [← Home](../../README.md) · [Desktop Stack](../../docs/DESKTOP_STACK.md) · [12U Rack](../../docs/TOWER_12U.md) · [Thermals & OEM](../../docs/THERMALS_AND_OEM.md) · [Learnings](../../docs/ENGINEERING_LEARNINGS.md)


Parts list for building the stackable desktop enclosure modules — led by the **marketed flagship `MS-A2 + Switch` on the BOTTOM + `2× Duo Slim` on TOP (`735 W`)** and our clean 3-folder Duo lineup (**`duo_classic/`** clean vertical tower, **`duo_slim/`** minimal-volume `5.96 L` Top-Stand horizontal with `-Z` feet, and **`duo_slim_vert/`** dedicated vertical Fan-Up Side-Mount with `+X` bottom feet & **re-oriented `+X`-gravity Rear Cable Gate + Vertical `NA-FC1` Remote Control Clip**), alongside `Solo`, `Quad`, and `MS-A2 + Switch Base/Head` — for NVIDIA DGX Spark / GB10 systems (*all 9 published OEM configurations in [`../../partner_models.json`](../../partner_models.json)*) and Minisforum MS-A2 + compact desktop switches.

**Consolidated 2-Fan Ecosystem Across Desktop + 12U Tower:**
- **`Phanteks T30-120` (`120 × 30 mm`, `M4 × 45 mm` + `M4 × 20 mm`):** Shared identically across **`Duo Classic` (`1×`), `Duo Slim` (`1×`), `Duo Slim Vert` (`1×`), `Quad` (`2×`), and `MS-A2 + Switch Base/Head` (`1×`)**!
- **`ARCTIC P8 PWM PST` (`80 × 25 mm`, `M4 × 40 mm` / `M4 × 14 mm`):** Shared identically across compact **`Solo` (`1×`, `84.0 mm` H)** and the **12U Tower (`10×`)**!

All **`32` production Desktop STL files** (`45` total incl. Tower — with the exact right `NA-FC1` remote clip cloned straight into EVERY enclosure folder!) live in [`../stls/`](../stls/), feature our signature **`38°` diagonal top & bottom pinstripes**, print **100% zero-support (`0` floating islands, `0` cantilevers)**, fit straight within a `250 × 250 × 250 mm` build volume, and are Rust-verified to stay locked in **BOTH Horizontal (`-Z` gravity) AND Side-Mount Fan-Up (`+X` gravity)** orientations!

---

## 1. Fans & Power Control (Per Module — Only 2 Fan SKUs Ecosystem-Wide!)

| Module | Qty | Recommended Fan(s) | PWM Power / Control | Notes |
| :--- | :---: | :--- | :--- | :--- |
| **Solo** (`solo/`) | `1×` | `80 × 25 mm` ARCTIC P8 PWM PST *(same fan as 12U Tower!)* | Cloned horizontal French-cleat `NA-FC1` clip in `solo/` | `140 W` compact single-node (`84.0 mm` H · **`614.9 g`** real FDM, `38°` top/bot pinstripes) |
| **Duo Slim `v2.5` [Interlocking / 6.24 L]** (`duo_slim/`) | `1×` | `120 × 30 mm` Phanteks T30 *(same fan & M4 kit!)* | Cloned horizontal French-cleat `NA-FC1` clip in `duo_slim/` | `280 W` · **`6.24 L`** · **`797.7 g` total (`701.6 g` body)** · **Exact `STACK_PINS_XY` `45°` pyramidal feet + top sockets** + `38°` top & bottom pinstripes (`64.83°C` bare / `66.99°C` +40 PPI, `24.01 dBA`) — **locks cleanly onto `MS-A2 Base` (`2×`) for Flagship Option A!** |
| **Duo Slim Vert `v2.5` [Fan-Up +X Locks]** (`duo_slim_vert/`) | `1×` | `120 × 30 mm` Phanteks T30 *(same fan & M4 kit!)* | Dedicated **`+X`-gravity Vertical `NA-FC1` Clip** (`7.7 g`) in `duo_slim_vert/` | `280 W` · **`5.96 L`** · **`777.3 g` total (`664.2 g` body)** · `4×` `41°` `+X` bottom feet + **`38°` pinstripes on both side facades** + **re-oriented `+X`-gravity Rear Gate & Vertical `NA-FC1` Clip** (`63.54°C` bare / `65.62°C` +40 PPI, `-6.7°C` dead-fan chimney!) |
| **Duo Classic [Clean Tower]** (`duo_classic/`) | `1×` | `120 × 30 mm` Phanteks T30 *(stack `2×`/`3×` vertical tower!)* | Cloned horizontal French-cleat `NA-FC1` clip in `duo_classic/` | `280 W` · `6.67 L` · `128.0 mm` H · **`870.2 g`** real FDM — **fits 1× 1 kg spool!** (`62.35°C` bare / `64.39°C` +40 PPI, `24.24 dBA`) |
| **MS-A2 + Switch Base/Head** (`msa2_switch_head/`) | `1×` | `120 × 30 mm` Phanteks T30 *(or `120 × 25 mm` Noctua NF-A12x25)* | Cloned horizontal French-cleat `NA-FC1` clip in `msa2_switch_head/` | `175 W` (`150 W` MS-A2 + `25 W` switch · **`919.6 g`** real FDM — **fits 1× 1 kg spool!**); Flagship bottom base under `2× Duo Slim`! |
| **Quad *(Optional Monolith)*** (`quad/`) | `2×` | `120 × 30 mm` Phanteks T30 *(or `2× 120 × 25 mm` fans)* | Cloned horizontal French-cleat `NA-FC1` clip in `quad/` | Optional seamless 4-bay alternative (`249.8 mm` · `1,534.2 g`, `66.59°C` bare / `68.78°C` +40 PPI) |

*v2.4 Bauhaus Exterior × Maximum-Aero Sculpted Interior Highlights:*
- **Universal Case-Mounted French-Cleat `NA-FC1` Clip + Clean Triangle-Free Rear Cable Gates:** The optional `Noctua NA-FC1` clip uses the exact same rigid `45°` drop-in French-cleat L-hook mechanism as the Rear Cable Gates (zero plastic flex, `0.00 cm²` overhang, prints flat on bed, `25.60 mm` Y-cavity + `20.4 mm` open dial/LED window) and mounts directly into matching recessed pockets on **all 4 Desktop Monolith Bodies** (`Solo`, `Duo`, `Quad`, `MS-A2+Switch Head`)—staying 100% independent of removing any Rear Cable Gate. All 4 Rear Cable Gates are solid, clean, triangle-free frames, all `26/26` body pockets maintain `>= 1.60 mm` solid walls, and the `Head` Bay 2 switch lip (`3.5 mm` @ `Z = 91.2 mm`) locks switches even with `2.5 mm` rubber feet while leaving all rear ports open.
- **Standard 4-Pin PWM Wire Groove:** Standard 26 AWG 4-pin PWM fan cables (`5.6 × 1.4 mm` flat ribbon or `Ø 3.0–3.5 mm` braided sleeve; Molex `47054-1000` connector stays outside the groove) route cleanly through a compact **`6.2 × 6.4 mm` (`39.7 mm² <= 45 mm²`)** recessed left-wall wire groove (`X = -90.0..-83.8 mm` on GB10; `X = -122.4..-116.2 mm` on Head-Unit) with `1.1 mm` `45°` upper/lower retaining guard lips directly into the optional case-mounted French-cleat `NA-FC1` clip tucked inside the rear-left alcove.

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

## 3. 3D-Printed Parts (`dgx_stack/stls/`, `32 / 32` Zero-Support Rust `0.20 mm` CI-Verified)

Recommended local-printable hero palette (**zero mid-print filament swaps!**): **Matte Gray ASA** (`Tg ≈ 100°C`) for the Monolith Body, **Signal-Orange PETG** for the `3.4 mm` sandwiched `Orange_FilterGuard.stl` anti-suck-in mesh (exposing a crisp orange stripe all the way around!), and **Matte Black PETG-CF** (`Tg ≈ 80°C`) for the `6.6 mm` outer louvered `Side40PPI_Bezel.stl` & Rear Cable Gate. Do not use PLA.  
Recommended slicer baseline: **`0.20 mm` layer height, `3` walls (`1.26 mm`), `18%` gyroid infill, supports disabled** (optional `5 mm` outer brim for ASA warp control on tall bodies). All `32` desktop STLs are **pre-oriented flat on `Z = 0` (`+Z` up)** — drop directly into your slicer without rotating, and EVERY folder includes the exact right `NA-FC1` remote clip!

### Solo (`dgx_stack/stls/solo/`) — **`614.9 g`** Real FDM (`1×` 1 kg spool · includes cloned `NA-FC1` Clip)
| STL File | Qty | Real FDM (`3w+18%`) | Notes |
| :--- | :---: | :---: | :--- |
| [`DGX_Stack_Solo_Monolith_Body.stl`](../stls/solo/DGX_Stack_Solo_Monolith_Body.stl) | `1` | `537.8 g` | Gray ASA · Front face flat on bed (`231.2 × 87.2 × 216.0 mm`, `0.08 cm² > 48°`); `7×` 3D scimitar fins + cove-airfoils + organic S-lattice & petals + `38°` Bauhaus top/bot decks |
| [`DGX_Stack_Solo_Side40PPI_Bezel.stl`](../stls/solo/DGX_Stack_Solo_Side40PPI_Bezel.stl) | `1` | `34.9 g` | Black PETG-CF · Outer louver face flat (`82.8 × 156.0 × 6.6 mm`, `0.00 cm²`); `78%` louvers + `cosh` catenary bellmouth + top-loading `40 PPI` foam slot |
| [`DGX_Stack_Solo_Orange_FilterGuard.stl`](../stls/solo/DGX_Stack_Solo_Orange_FilterGuard.stl) | `1` | `16.4 g` | **Signal-Orange PETG** · Guard mesh flat (`82.8 × 156.0 × 3.4 mm`, `0.00 cm²`); `91.0%` open anti-suck-in foam guard + fan collar + `3.4 mm` orange perimeter stripe |
| [`DGX_Stack_Solo_Rear_Cable_Gate.stl`](../stls/solo/DGX_Stack_Solo_Rear_Cable_Gate.stl) | `1` | `25.8 g` | Black PETG-CF · Rear face flat (`0.00 cm²`); rigid `45°` drop-in L-hooks + clean solid triangle-free frame + 3 continuous cable lanes |
| [`DGX_Stack_Optional_NAFC1_Rear_Clip.stl`](../stls/solo/DGX_Stack_Optional_NAFC1_Rear_Clip.stl) | *Opt* | `10.7 g` | Black PETG-CF · Cloned horizontal `-Z`-gravity `45°` French-cleat `Noctua NA-FC1` Remote Control Clip (`0.00 cm²`) |

### Duo Classic (`dgx_stack/stls/duo_classic/`) — **`870.2 g`** Real FDM (**`1×` 1 kg spool!** · Clean Vertical Tower · includes cloned `NA-FC1` Clip)
| STL File | Qty | Real FDM (`3w+18%`) | Notes |
| :--- | :---: | :---: | :--- |
| [`DGX_Stack_Duo_Monolith_Body.stl`](../stls/duo_classic/DGX_Stack_Duo_Monolith_Body.stl) | `1` | `751.1 g` | Gray ASA · Compact `128.0 mm` H (`231.2 × 131.2 × 216.0 mm`, `0.09 cm² > 48°`); `1×` Phanteks T30-120 + `7×` 3D scimitar fins + `38°` top/bot pinstripes |
| [`DGX_Stack_Duo_Side40PPI_Bezel.stl`](../stls/duo_classic/DGX_Stack_Duo_Side40PPI_Bezel.stl) | `1` | `50.2 g` | Black PETG-CF · Outer louver face flat (`126.8 × 176.0 × 6.6 mm`, `0.00 cm²`); `cosh` catenary bellmouth + top-loading `40 PPI` foam slot |
| [`DGX_Stack_Duo_Orange_FilterGuard.stl`](../stls/duo_classic/DGX_Stack_Duo_Orange_FilterGuard.stl) | `1` | `22.0 g` | **Signal-Orange PETG** · Guard mesh flat (`126.8 × 176.0 × 3.4 mm`, `0.00 cm²`); `91.2%` open anti-suck-in foam guard + fan collar + `3.4 mm` orange stripe |
| [`DGX_Stack_Duo_Rear_Cable_Gate.stl`](../stls/duo_classic/DGX_Stack_Duo_Rear_Cable_Gate.stl) | `1` | `46.9 g` | Black PETG-CF · Rear face flat (`0.00 cm²`); `4×` rigid `45°` drop-in L-hooks + 3 top-to-bottom lanes |
| [`DGX_Stack_Optional_NAFC1_Rear_Clip.stl`](../stls/duo_classic/DGX_Stack_Optional_NAFC1_Rear_Clip.stl) | *Opt* | `10.7 g` | Black PETG-CF · Cloned horizontal `-Z`-gravity `45°` French-cleat `Noctua NA-FC1` Remote Control Clip (`0.00 cm²`) |

### Duo Slim `v2.5` Interlocking Top-Stand (`dgx_stack/stls/duo_slim/`) — **`797.7 g`** Real FDM (**`1×` 1 kg spool with `202 g` spare!** · **Locks Directly onto `MS-A2 Base` & `2×` Stack!**)
| STL File | Qty | Real FDM (`3w+18%`) | Notes |
| :--- | :---: | :---: | :--- |
| [`DGX_Stack_DuoSlim_Monolith_Body.stl`](../stls/duo_slim/DGX_Stack_DuoSlim_Monolith_Body.stl) | `1` | `701.6 g` | Gray ASA · Front face flat (`225.8 × 130.4 × 208.2 mm`, `0` islands, `0` cantilevers); 2,500-gen evolved `7×` 3D scimitar fins + S-lattice, **`38°` top & bottom pinstripes**, **exact `STACK_PINS_XY` `45°` pyramidal feet + top sockets** (`MS-A2 Base` interlock!), universal `-Z`-gravity `NA-FC1` pockets |
| [`DGX_Stack_DuoSlim_Side40PPI_Bezel.stl`](../stls/duo_slim/DGX_Stack_DuoSlim_Side40PPI_Bezel.stl) | `1` | `46.5 g` | Black PETG-CF · Outer louver face flat (`126.0 × 170.2 × 6.6 mm`, `0.00 cm²`); `83.5%` IEC finger-safe louvers + `cosh` bellmouth + `40 PPI` foam slot |
| [`DGX_Stack_DuoSlim_Orange_FilterGuard.stl`](../stls/duo_slim/DGX_Stack_DuoSlim_Orange_FilterGuard.stl) | `1` | `20.7 g` | **Signal-Orange PETG** · Guard mesh flat (`126.0 × 170.2 × 3.4 mm`, `0.00 cm²`); `91.2%` open anti-suck-in guard |
| [`DGX_Stack_DuoSlim_Rear_Cable_Gate.stl`](../stls/duo_slim/DGX_Stack_DuoSlim_Rear_Cable_Gate.stl) | `1` | `28.9 g` | Black PETG-CF · Rear face flat (`0.00 cm²`); `4×` rigid `-Z`-gravity `45°` drop-in L-hooks (`68.7 mm³` lock) |
| [`DGX_Stack_Optional_NAFC1_Rear_Clip.stl`](../stls/duo_slim/DGX_Stack_Optional_NAFC1_Rear_Clip.stl) | *Opt* | `10.7 g` | Black PETG-CF · Cloned horizontal `-Z`-gravity `45°` French-cleat `Noctua NA-FC1` Remote Control Clip (`0.00 cm²`) |

### Duo Slim Vert `v2.5` Side-Mount Fan-Up (`dgx_stack/stls/duo_slim_vert/`) — **`777.3 g`** Real FDM (**`1×` 1 kg spool!** · **Re-Oriented `+X`-Gravity Locks!**)
| STL File | Qty | Real FDM (`3w+18%`) | Notes |
| :--- | :---: | :---: | :--- |
| [`DGX_Stack_DuoSlimVert_Monolith_Body.stl`](../stls/duo_slim_vert/DGX_Stack_DuoSlimVert_Monolith_Body.stl) | `1` | `664.2 g` | Gray ASA · Front face flat (`230.3 × 125.4 × 201.6 mm`, `0` islands, `0` cantilevers); **`4×` `41°` `+X` bottom feet** (`4.5 mm` gap), **`38°` diagonal pinstripes on both side facades**, & **re-oriented `+X`-gravity top bulkhead pockets**! |
| [`DGX_Stack_DuoSlimVert_Side40PPI_Bezel.stl`](../stls/duo_slim_vert/DGX_Stack_DuoSlimVert_Side40PPI_Bezel.stl) | `1` | `45.4 g` | Black PETG-CF · Outer louver face flat (`124.2 × 169.6 × 6.6 mm`, `0.00 cm²`); top-facing `83.5%` louvers + `cosh` bellmouth + `40 PPI` foam slot |
| [`DGX_Stack_DuoSlimVert_Orange_FilterGuard.stl`](../stls/duo_slim_vert/DGX_Stack_DuoSlimVert_Orange_FilterGuard.stl) | `1` | `19.3 g` | **Signal-Orange PETG** · Guard mesh flat (`124.2 × 169.6 × 3.4 mm`, `0.00 cm²`); supports `40 PPI` foam flat under vertical `+X` gravity! |
| [`DGX_Stack_DuoSlimVert_Rear_Cable_Gate.stl`](../stls/duo_slim_vert/DGX_Stack_DuoSlimVert_Rear_Cable_Gate.stl) | `1` | `40.7 g` | Black PETG-CF · Rear face flat (`0.00 cm²`); **RE-ORIENTED `+X`-gravity `45°` top French-cleat L-hooks (`38.5 mm³` lock)** + interior rear-tail locating tongues |
| [`DGX_Stack_DuoSlimVert_NAFC1_Rear_Clip.stl`](../stls/duo_slim_vert/DGX_Stack_DuoSlimVert_NAFC1_Rear_Clip.stl) | *Opt* | `7.7 g` | Black PETG-CF · Rear dial-face flat (`0.00 cm²`); **RE-ORIENTED `+X`-gravity Vertical `NA-FC1` Remote Control Clip (`38.5 mm³` lock)** — removes independently of Rear Gate! |

### Quad (`dgx_stack/stls/quad/`) — **`1,534.2 g`** Real FDM (`2×` 1 kg spools · **`-409.9 g` / `-21.1%`** vs `1,944.1 g` v2.2)
| STL File | Qty | Real FDM (`3w+18%`) | Notes |
| :--- | :---: | :---: | :--- |
| [`DGX_Stack_Quad_Monolith_Body.stl`](../stls/quad/DGX_Stack_Quad_Monolith_Body.stl) | `1` | `1,307.9 g` | Gray ASA · Front face flat (`231.2 × 249.8 × 216.0 mm`, `0.10 cm² > 48°`); 4-bay `7×` 3D scimitar fins + cove-airfoils + organic S-lattice & petals + `38°` Bauhaus decks |
| [`DGX_Stack_Quad_Side40PPI_Bezel.stl`](../stls/quad/DGX_Stack_Quad_Side40PPI_Bezel.stl) | `1` | `91.6 g` | Black PETG-CF · Outer louver face flat (`245.4 × 176.0 × 6.6 mm`, `0.00 cm²`); twin `cosh` catenary bellmouths + `40 PPI` foam slot |
| [`DGX_Stack_Quad_Orange_FilterGuard.stl`](../stls/quad/DGX_Stack_Quad_Orange_FilterGuard.stl) | `1` | `39.1 g` | **Signal-Orange PETG** · Guard mesh flat (`245.4 × 176.0 × 3.4 mm`, `0.00 cm²`); `91.2%` open anti-suck-in foam guard + twin fan collars + `3.4 mm` orange stripe |
| [`DGX_Stack_Quad_Rear_Cable_Gate.stl`](../stls/quad/DGX_Stack_Quad_Rear_Cable_Gate.stl) | `1` | `95.6 g` | Black PETG-CF · Rear face flat (`0.00 cm²`); `8×` rigid `45°` drop-in L-hooks + 3 top-to-bottom lanes + bottom-rear exit portal |

### MS-A2 + Switch/NIC Top Head-Unit (`dgx_stack/stls/msa2_switch_head/`) — **`919.6 g`** Real FDM (**`1×` 1 kg spool!** · **`-23.4%`** vs `1,200.0 g` v2.2)
| STL File | Qty | Real FDM (`3w+18%`) | Notes |
| :--- | :---: | :---: | :--- |
| [`DGX_Stack_MSA2Switch_Monolith_Body.stl`](../stls/msa2_switch_head/DGX_Stack_MSA2Switch_Monolith_Body.stl) | `1` | `713.9 g` | Gray ASA · Front face flat (`231.2 × 147.2 × 216.0 mm`, `0.09 cm² > 48°`); `7×` 3D scimitar fins + cove-airfoils + organic S-lattice + `22 mm` airfoil weir |
| [`DGX_Stack_MSA2Switch_Side40PPI_Bezel.stl`](../stls/msa2_switch_head/DGX_Stack_MSA2Switch_Side40PPI_Bezel.stl) | `1` | `62.7 g` | Black PETG-CF · Outer louver face flat (`142.8 × 176.0 × 6.6 mm`, `0.00 cm²`); `cosh` catenary bellmouth + `40 PPI` foam slot |
| [`DGX_Stack_MSA2Switch_Orange_FilterGuard.stl`](../stls/msa2_switch_head/DGX_Stack_MSA2Switch_Orange_FilterGuard.stl) | `1` | `30.3 g` | **Signal-Orange PETG** · Guard mesh flat (`142.8 × 176.0 × 3.4 mm`, `0.00 cm²`); `91.2%` open anti-suck-in foam guard + fan collar + `3.4 mm` orange stripe |
| [`DGX_Stack_MSA2Switch_Rear_Gate.stl`](../stls/msa2_switch_head/DGX_Stack_MSA2Switch_Rear_Gate.stl) | `1` | `52.7 g` | Black PETG-CF · Weight-relieved (`0.00 cm²`); `4×` rigid `45°` drop-in L-hooks + zero-port-block rear frame |
| [`DGX_Stack_MSA2Switch_Tray_Insert.stl`](../stls/msa2_switch_head/DGX_Stack_MSA2Switch_Tray_Insert.stl) | `1` | `60.0 g` | Signal-Orange PETG · Lightweight `2.2 mm` high-open-area diamond switch shelf w/ front & rear DC cord slots |

### Optional Back-Mount Accessory (`dgx_stack/stls/optional/`) — **`10.7 g`** Real ASA / PETG-CF
| STL File | Qty | Real FDM (`3w+18%`) | Notes |
| :--- | :---: | :---: | :--- |
| [`DGX_Stack_Optional_NAFC1_Rear_Clip.stl`](../stls/optional/DGX_Stack_Optional_NAFC1_Rear_Clip.stl) | *Opt* | `10.7 g` | Prints flat on Right wall + L-hooks (`0.00 cm² > 48°`, full XY-plane layer continuity through hook root!); rigid `45°` French-cleat drop-in L-hooks mount directly onto **all 4 Desktop Bodies** (`Solo` `Z=24–76 mm`, `Duo` `Z=44–96 mm`, `Head` `Z=54–106 mm`, `Quad` `Z=94–146 mm`) independently of the Rear Gate, with `25.60 mm` Y-cavity (`+0.60 mm` over Noctua `25.0 mm` spec), `20.4 mm` open dial/LED window, and `14.0 mm` bottom cable slot |

---

## Estimated Cost Summary Per Build (Excluding Compute Nodes & Cables)

| Module | Real ASA (`3w+18%`) | Spools (`1 kg`) | Filament (`ASA`) | Fan(s) + PWM Adapter | Fasteners | Optional `40 PPI` Foam | Total Est. |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Solo** (`80 mm` P8) | `621 g` (`-23.6%`) | `1` | `~$13` | `~$20` | `~$5` | `+$23` *(multi-build sheet)* | `~$38–$61` |
| **Duo** (`120 mm` T30) | `875 g` (`-27.2%`) | **`1`** *(was 2!)* | `~$19` | `~$35–$45` | `~$6` | `+$23` *(multi-build sheet)* | `~$60–$93` |
| **Quad** (`2× 120 mm` T30) | `1,543 g` (`-20.7%`) | `2` | `~$34` | `~$75–$90` | `~$8` | `+$23` *(multi-build sheet)* | `~$117–$155` |
| **MS-A2 + Switch Head** (`120 mm` T30) | `922 g` (`-23.2%`) | **`1`** *(was 2!)* | `~$20` | `~$35–$45` | `~$6` | `+$23` *(multi-build sheet)* | `~$61–$94` |
