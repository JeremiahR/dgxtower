# Stackable Desktop Series (`desktop_stack/`) — Bill of Materials (BOM) (`v2.1`)

Parts list for building any of the **five** stackable desktop enclosure modules (`Solo 80mm`, optional `Solo 92mm`, `Duo`, `Quad`, or `MS-A2 + Switch/NIC` head-unit) plus the optional external snap-on `Noctua NA-FC1` back-mount clip for NVIDIA DGX Spark / GB10 systems (*all 9 published OEM configurations in [`../../partner_models.json`](../../partner_models.json)*) and Minisforum MS-A2 + compact desktop switches.

All `22` STL files live in [`../stls/`](../stls/) and fit straight within a `250 × 250 × 250 mm` build volume (`max 249.8 mm`).

---

## 1. Fans & Power Control (Per Module)

| Module | Qty | Recommended Fan(s) | PWM Power / Control | Notes |
| :--- | :---: | :--- | :--- | :--- |
| **Solo 80mm** (`solo/`) | `1×` | `80 × 25 mm` ARCTIC P8 PWM PST | 12V 4-pin PWM adapter or external snap-on `Noctua NA-FC1` clip | `140 W` single-node (`84.0 mm` H · `69.4°C` sim @ `19.6 dBA`) |
| **Solo 92mm** (`solo_92mm/`, *v2.1 Optional Upgrade*) | `1×` | `92 × 25 mm` Noctua NF-A9 PWM | 12V 4-pin PWM adapter or external snap-on `Noctua NA-FC1` clip | `+12 mm` taller (`96.0 mm` H · **`65.0°C`** sim @ `19.9 dBA`) |
| **Duo** (`duo/`) | `1×` | `140 × 25 mm` Noctua NF-A14x25 G2 *(or ARCTIC P14 Max)* | 12V 4-pin PWM adapter or external snap-on `Noctua NA-FC1` clip | `280 W` (`61.3°C` sim · `0.00°C` bay spread · `22.2 dBA`) |
| **Quad** (`quad/`) | `2×` | `120 × 30 mm` Phanteks T30 *(or `2× 120 × 25 mm` fans)* | 12V 4-pin PWM adapter + 2-way PWM splitter | `560 W` four-node monolith (`249.8 mm` · **`66.8°C`** sim · `0.44°C` bay spread) |
| **MS-A2 + Switch/NIC Head** (`msa2_switch_head/`) | `1×` | `120 × 30 mm` Phanteks T30 *(or `120 × 25 mm` Noctua NF-A12x25)* | Optional snap-on [`DGX_Stack_Optional_NAFC1_Rear_Clip.stl`](../stls/optional/DGX_Stack_Optional_NAFC1_Rear_Clip.stl) | `175 W` (`150 W` MS-A2 + `25 W` switch · **`60.3°C`** sim); matches `Quad` `120 mm` aperture (1× T30 3-pack!) |

*v2.2 Standard 4-Pin PWM Cable Routing:* Standard 26 AWG 4-pin PWM PC fan cables (`5.6 × 1.4 mm` flat ribbon or `Ø 3.0–3.5 mm` braided sleeve; Molex `47054-1000` connector passes through the open bay before dropping the slender wire sideways into the groove) route cleanly through a compact **`6.2 × 6.4 mm` (`39.7 mm²`)** recessed left-wall wire groove (`X = -90.0..-83.8 mm` on GB10 monoliths; `X = -122.4..-116.2 mm` on Head-Unit) with `1.1 mm` `45°` upper/lower retaining guard lips (`4.2 mm` side dip-in slot sealed at the rear by the Rear Cable Gate Left Spine) into the optional zero-flex slide-on `NA-FC1` clip — **`0.00 cm²` overhang, zero oversized holes, and 100% solid outer rear-left plenum cheek**.

---

## 2. Fasteners & Optional `40 PPI` Dust Filter Media

### Screws & Slide-In Captive Hex Nuts (Black Oxide / Stainless Steel — Zero Heat-Set Inserts Required)

Every mounting point across all 5 desktop modules features a **zero-support slide-in captive M4 hex-nut slot** (`3.6 × 7.4 mm`, opening upward along `+Y`) directly behind a `2.4 mm` solid clamping wall. Drop standard steel **ISO 4032 M4 hex nuts (`7.0 mm` AF × `3.2 mm` thick)** into each slot before bolting the `Bezel` (`10.8 mm`) + `Retainer` (`2.0 mm` recessed fan pocket / `4.0 mm` rear plate) + fan frame together — **no plastic self-tapping and no brass heat-set inserts required**.

| Module | Fan Bolts (ISO 4762 SHCS) | Rear-Cheek Bolts | Captive M4 Hex Nuts | Clamped Stack-Up |
| :--- | :---: | :---: | :---: | :--- |
| **Solo 80mm** (`80 × 25 mm`) | `4× M4 × 45 mm` | `2× M4 × 25 mm` | **`6×` M4 hex nuts** | `10.8` Bezel + `2.0` Retainer + `25.0` Fan + `2.4` Wall + `3.2` Nut = `43.4 mm` |
| **Solo 92mm** (`92 × 25 mm`) | `4× M4 × 45 mm` | `2× M4 × 25 mm` | **`6×` M4 hex nuts** | `10.8` Bezel + `2.0` Retainer + `25.0` Fan + `2.4` Wall + `3.2` Nut = `43.4 mm` |
| **Duo** (`140 × 25 mm`) | `4× M4 × 45 mm` | `2× M4 × 25 mm` | **`6×` M4 hex nuts** | `10.8` Bezel + `2.0` Retainer + `25.0` Fan + `2.4` Wall + `3.2` Nut = `43.4 mm` |
| **Quad** (`2× 120 × 30 mm` T30) | `8× M4 × 50 mm` | `3× M4 × 25 mm` | **`11×` M4 hex nuts** | `10.8` Bezel + `2.0` Retainer + `30.0` Fan + `2.4` Wall + `3.2` Nut = `48.4 mm` |
| **MS-A2 + Switch Head** (`120 × 30 mm` T30) | `4× M4 × 50 mm` | `2× M4 × 25 mm` | **`6×` M4 hex nuts** | `10.8` Bezel + `2.0` Retainer + `30.0` Fan + `2.4` Wall + `3.2` Nut = `48.4 mm` |

*Rear-cheek stack-up (all 5 modules): `10.8` Bezel + `4.0` Retainer + `2.4` Body wall + `3.2` M4 nut = `20.4 mm` (`M4 × 25 mm` gives full thread engagement + `4.6 mm` blind relief).*

### Optional Dust Filter Foam

- **Material:** `40 PPI` washable open-cell reticulated polyurethane foam sheet, `8–10 mm` (`0.31–0.37"`) thick (snugly compressed in the `8.0 mm` top-loading Bezel cassette — one `24.5" × 12"` sheet covers multiple builds).
- **Cut-to-fit pad dimensions:**
  - Solo 80mm: `74 × 74 × 9.4 mm` (`1` pad)
  - Solo 92mm: `86 × 86 × 9.4 mm` (`1` pad)
  - Duo: `134 × 134 × 9.4 mm` (`1` pad; one sheet yields `8+` pads)
  - MS-A2 + Switch Head: `118 × 118 × 9.4 mm` (`1` pad)
  - Quad: `140 × 234 × 9.4 mm` (`1` strip)

---

## 3. 3D-Printed Parts (`desktop_stack/stls/`, `22 / 22` Zero-Support Rust CI-Verified)

Recommended filament: **ASA** (`Tg ≈ 100°C`) or **PETG-CF** (`Tg ≈ 80°C`). Do not use PLA (softens near `55–60°C`).  
Recommended slicer baseline: `0.20 mm` layer height, `3` perimeters, `18%` gyroid infill, **supports disabled** (optional `5 mm` outer brim for ASA warp control on tall bodies). All `22` desktop STLs are **pre-oriented flat on `Z = 0` (`+Z` up)** — drop directly into your slicer without rotating. Every Rear Cable Gate prints flat rear-face-down (`0.00 cm² > 48°`) with **rigid `45°` French-Cleat drop-in L-hooks** (zero plastic bending/flexing required: insert horizontally at `+5 mm` lift and drop straight down into matching body keyhole pockets!) and **3 continuous top-to-bottom cable channels + a `14.5 × 19.0 mm` bottom-rear umbilical exit portal**.

### Solo 80mm (`desktop_stack/stls/solo/`) — `~600 g` Total (`1×` 1 kg spool)
| STL File | Qty | Notes |
| :--- | :---: | :--- |
| [`DGX_Stack_Solo_Monolith_Body.stl`](../stls/solo/DGX_Stack_Solo_Monolith_Body.stl) | `1` | Front face flat on bed (`232 × 87 × 236 mm`); airtight rear plenum + `6.2 × 6.4 mm` PWM wire groove |
| [`DGX_Stack_Solo_Rear_Cable_Gate.stl`](../stls/solo/DGX_Stack_Solo_Rear_Cable_Gate.stl) | `1` | Rear face flat on bed (rigid `45°` drop-in L-hooks + 3 continuous top-to-bottom lanes + bottom-rear exit portal) |
| [`DGX_Stack_Solo_Side40PPI_Bezel.stl`](../stls/solo/DGX_Stack_Solo_Side40PPI_Bezel.stl) | `1` | Outer louver face flat on bed (full-length `236 mm` fascia) |
| [`DGX_Stack_Solo_Side40PPI_Retainer.stl`](../stls/solo/DGX_Stack_Solo_Side40PPI_Retainer.stl) | `1` | Anti-suck grid flat on bed (seals `45°` V-arch airtightly) |

### Solo 92mm Optional Upgrade (`desktop_stack/stls/solo_92mm/`) — `~650 g` Total (`1×` 1 kg spool)
| STL File | Qty | Notes |
| :--- | :---: | :--- |
| [`DGX_Stack_Solo_92mm_Monolith_Body.stl`](../stls/solo_92mm/DGX_Stack_Solo_92mm_Monolith_Body.stl) | `1` | Front face flat on bed (`232 × 99 × 236 mm`); `92×25 mm` Noctua NF-A9 (`65.0°C` sim @ `19.9 dBA`) |
| [`DGX_Stack_Solo_92mm_Rear_Cable_Gate.stl`](../stls/solo_92mm/DGX_Stack_Solo_92mm_Rear_Cable_Gate.stl) | `1` | Rear face flat on bed (rigid `45°` drop-in L-hooks + 3 top-to-bottom lanes + bottom-rear exit portal) |
| [`DGX_Stack_Solo_92mm_Side40PPI_Bezel.stl`](../stls/solo_92mm/DGX_Stack_Solo_92mm_Side40PPI_Bezel.stl) | `1` | Outer louver face flat on bed (full-length `236 mm` fascia) |
| [`DGX_Stack_Solo_92mm_Side40PPI_Retainer.stl`](../stls/solo_92mm/DGX_Stack_Solo_92mm_Side40PPI_Retainer.stl) | `1` | Anti-suck grid flat on bed |

### Duo (`desktop_stack/stls/duo/`) — `~800 g` Total (`1×` 1 kg spool per module)
| STL File | Qty | Notes |
| :--- | :---: | :--- |
| [`DGX_Stack_Duo_Monolith_Body.stl`](../stls/duo/DGX_Stack_Duo_Monolith_Body.stl) | `1` | Front face flat on bed (`232 × 147 × 236 mm`); 6 graduated vanes + lower-bay balance lip |
| [`DGX_Stack_Duo_Rear_Cable_Gate.stl`](../stls/duo/DGX_Stack_Duo_Rear_Cable_Gate.stl) | `1` | Rear face flat on bed (rigid `45°` drop-in L-hooks + 3 top-to-bottom lanes + bottom-rear exit portal) |
| [`DGX_Stack_Duo_Side40PPI_Bezel.stl`](../stls/duo/DGX_Stack_Duo_Side40PPI_Bezel.stl) | `1` | Outer louver face flat on bed (full-length `236 mm` fascia) |
| [`DGX_Stack_Duo_Side40PPI_Retainer.stl`](../stls/duo/DGX_Stack_Duo_Side40PPI_Retainer.stl) | `1` | Anti-suck grid flat on bed (seals `45°` V-arch airtightly) |

### Quad (`desktop_stack/stls/quad/`) — `~1,280 g` Total (`2×` 1 kg spools)
| STL File | Qty | Notes |
| :--- | :---: | :--- |
| [`DGX_Stack_Quad_Monolith_Body.stl`](../stls/quad/DGX_Stack_Quad_Monolith_Body.stl) | `1` | Front face flat on bed (`232 × 250 × 236 mm`); 6 graduated vanes + Bay 1–2 vertical throat metering |
| [`DGX_Stack_Quad_Rear_Cable_Gate.stl`](../stls/quad/DGX_Stack_Quad_Rear_Cable_Gate.stl) | `1` | Rear face flat on bed (`8×` rigid `45°` drop-in L-hooks + 3 top-to-bottom lanes + bottom-rear exit portal) |
| [`DGX_Stack_Quad_Side40PPI_Bezel.stl`](../stls/quad/DGX_Stack_Quad_Side40PPI_Bezel.stl) | `1` | Outer louver face flat on bed (full-length `236 mm` fascia) |
| [`DGX_Stack_Quad_Side40PPI_Retainer.stl`](../stls/quad/DGX_Stack_Quad_Side40PPI_Retainer.stl) | `1` | Anti-suck grid flat on bed (seals `45°` V-arch airtightly) |

### MS-A2 + Switch/NIC Top Head-Unit (`desktop_stack/stls/msa2_switch_head/`) — `~820 g` Total (`1×` 1 kg spool)
| STL File | Qty | Notes |
| :--- | :---: | :--- |
| [`DGX_Stack_MSA2Switch_Monolith_Body.stl`](../stls/msa2_switch_head/DGX_Stack_MSA2Switch_Monolith_Body.stl) | `1` | Front face flat on bed (`232 × 147 × 236 mm`); 6 graduated vanes + `22 mm` Switch weir (`~78%` flow to MS-A2) |
| [`DGX_Stack_MSA2Switch_Rear_Gate.stl`](../stls/msa2_switch_head/DGX_Stack_MSA2Switch_Rear_Gate.stl) | `1` | `4×` rigid `45°` drop-in L-hooks + flush `188 mm` zero-port-block rear frame + aligned right trunk drop + under-tray DC cord slot |
| [`DGX_Stack_MSA2Switch_Side40PPI_Bezel.stl`](../stls/msa2_switch_head/DGX_Stack_MSA2Switch_Side40PPI_Bezel.stl) | `1` | Outer louver face flat on bed (full-length `236 mm` fascia) |
| [`DGX_Stack_MSA2Switch_Side40PPI_Retainer.stl`](../stls/msa2_switch_head/DGX_Stack_MSA2Switch_Side40PPI_Retainer.stl) | `1` | Anti-suck grid flat on bed |
| [`DGX_Stack_MSA2Switch_Tray_Insert.stl`](../stls/msa2_switch_head/DGX_Stack_MSA2Switch_Tray_Insert.stl) | `1` | Flat `2.6 mm` ventilated diamond switch shelf w/ front & rear DC cord slots |

### Optional Back-Mount Accessory (`desktop_stack/stls/optional/`) — `~14 g` Total
| STL File | Qty | Notes |
| :--- | :---: | :--- |
| [`DGX_Stack_Optional_NAFC1_Rear_Clip.stl`](../stls/optional/DGX_Stack_Optional_NAFC1_Rear_Clip.stl) | *Opt* | Prints flat `+Z` up (`0.03 cm² > 48°`); slides vertically down (`-Z`, zero flex!) into the Rear Gate Left Spine `45°` undercut keyway (`X = -83.5..-81.0`) to hold a `Noctua NA-FC1` externally with zero plenum holes |

---

## Estimated Cost Summary Per Build (Excluding Compute Nodes & Cables)

| Module | Filament (`ASA`) | Fan(s) + PWM Adapter | Fasteners | Optional `40 PPI` Foam | Total Est. |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Solo 80mm** | `~$15` | `~$20` | `~$5` | `+$23` *(multi-build sheet)* | `~$40–$63` |
| **Solo 92mm** (`NF-A9`) | `~$16` | `~$28` | `~$5` | `+$23` *(multi-build sheet)* | `~$49–$72` |
| **Duo** (`140 mm`) | `~$20` | `~$40–$50` | `~$6` | `+$23` *(multi-build sheet)* | `~$66–$99` |
| **Quad** (`2× 120 mm`) | `~$32` | `~$75–$90` | `~$8` | `+$23` *(multi-build sheet)* | `~$115–$153` |
| **MS-A2 + Switch/NIC Head** (`120 mm` T30) | `~$21` | `~$35–$45` | `~$6` | `+$23` *(multi-build sheet)* | `~$62–$95` |
