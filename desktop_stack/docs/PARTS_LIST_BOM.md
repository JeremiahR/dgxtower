# Stackable Desktop Series (`desktop_stack/`) — Bill of Materials (BOM)

Parts list for building any of the four stackable desktop enclosure modules (`Solo`, `Duo`, `Quad`, or `MS-A2 + Switch/NIC` head-unit) for NVIDIA DGX Spark / GB10 systems (*all 9 published OEM configurations in [`../../partner_models.json`](../../partner_models.json)*) plus Minisforum MS-A2 and compact desktop switches.

All `17` STL files are located in [`../stls/`](../stls/) and fit straight within a `250 × 250 × 250 mm` build volume (`max 249.8 mm`).

---

## 1. Fans & Power Control (Per Module)

| Module | Qty | Recommended Fan(s) | PWM Power / Control | Notes |
| :--- | :---: | :--- | :--- | :--- |
| **Solo** (`solo/`) | `1×` | `80 × 25 mm` ARCTIC P8 PWM PST | 12V 4-pin PWM adapter or Noctua NA-FC1 | `140 W` single-node load (`85%` PWM) |
| **Duo** (`duo/`) | `1×` | `140 × 25 mm` Noctua NF-A14x25 G2 *(or ARCTIC P14 Max)* | 12V 4-pin PWM adapter or Noctua NA-FC1 | Interlocks vertically (`Duo + Duo`, `Duo + Solo`, `Duo + MS-A2/Switch`) |
| **Quad** (`quad/`) | `2×` | `120 × 30 mm` Phanteks T30 *(or `2× 120 × 25 mm` fans)* | 12V 4-pin PWM adapter + 2-way PWM splitter | `560 W` four-node load in a single printed body (`249.8 mm`) |
| **MS-A2 + Switch/NIC Head** (`msa2_switch_head/`) | `1×` | `120 × 30 mm` Phanteks T30 *(or `120 × 25 mm` Noctua NF-A12x25)* | Integrated hidden rear `Noctua NA-FC1` bay (built into every monolith!) | `175 W` (`150 W` MS-A2 + `25 W` switch); matches `Quad` `120 mm` aperture (1× T30 3-pack!) |

---

## 2. Fasteners & Optional `40 PPI` Dust Filter Media

### Screws & Slide-In Captive Hex Nuts (Black Oxide / Stainless Steel — Zero Heat-Set Inserts Required)

Every mounting point across all 4 desktop modules features a **zero-support slide-in captive M4 hex-nut slot** (`3.6 × 7.4 mm`, opening upward along `+Y`) directly behind a `2.4 mm` solid clamping wall. Simply drop standard steel **ISO 4032 M4 hex nuts (`7.0 mm` AF × `3.2 mm` thick)** into each slot before bolting the `Bezel` (`10.8 mm`) + `Retainer` (`2.0 mm` recessed fan pocket / `4.0 mm` rear plate) + fan frame together — **no plastic self-tapping and no brass heat-set inserts required**.

| Module | Fan Bolts (ISO 4762 SHCS) | Rear-Cheek Bolts | Captive M4 Hex Nuts | Clamped Stack-Up |
| :--- | :---: | :---: | :---: | :--- |
| **Solo** (`80 × 25 mm`) | `4× M4 × 45 mm` | `2× M4 × 25 mm` | **`6×` M4 hex nuts** | `10.8` Bezel + `2.0` Retainer + `25.0` Fan + `2.4` Wall + `3.2` Nut = `43.4 mm` |
| **Duo** (`140 × 25 mm`) | `4× M4 × 45 mm` | `2× M4 × 25 mm` | **`6×` M4 hex nuts** | `10.8` Bezel + `2.0` Retainer + `25.0` Fan + `2.4` Wall + `3.2` Nut = `43.4 mm` |
| **Quad** (`2× 120 × 30 mm` T30) | `8× M4 × 50 mm` | `3× M4 × 25 mm` | **`11×` M4 hex nuts** | `10.8` Bezel + `2.0` Retainer + `30.0` Fan + `2.4` Wall + `3.2` Nut = `48.4 mm` |
| **MS-A2 + Switch Head** (`120 × 30 mm` T30) | `4× M4 × 50 mm` | `2× M4 × 25 mm` | **`6×` M4 hex nuts** | `10.8` Bezel + `2.0` Retainer + `30.0` Fan + `2.4` Wall + `3.2` Nut = `48.4 mm` |

*Rear-cheek stack-up (all 4 modules): `10.8` Bezel + `4.0` Retainer + `2.4` Body wall + `3.2` M4 nut = `20.4 mm` (`M4 × 25 mm` gives full thread engagement + `4.6 mm` blind relief).*

### Optional Dust Filter Foam

- **Material:** `40 PPI` washable open-cell reticulated polyurethane foam sheet, `8–10 mm` (`0.31–0.37"`) thick (snugly compressed in the `8.0 mm` top-loading Bezel cassette — one `24.5" × 12"` sheet covers multiple builds).
- **Cut-to-fit pad dimensions:**
  - Solo: `74 × 74 × 9.4 mm` (`1` pad)
  - Duo: `134 × 134 × 9.4 mm` (`1` pad; one sheet yields `8+` pads)
  - MS-A2 + Switch Head: `118 × 118 × 9.4 mm` (`1` pad)
  - Quad: `140 × 234 × 9.4 mm` (`1` strip)

---

## 3. 3D-Printed Parts (`desktop_stack/stls/`)

Recommended filament: **ASA** (`Tg ≈ 100°C`) or **PETG-CF** (`Tg ≈ 80°C`). Do not use PLA (softens near `55–60°C`).  
Recommended slicer baseline: `0.20 mm` layer height, `3` perimeters, `18%` gyroid infill, **supports disabled** (optional `5 mm` outer brim for ASA warp control on tall bodies). All `17` desktop STLs are **pre-oriented flat on `Z = 0` (`+Z` up)** — drop directly into your slicer without rotating. Every monolith body includes a dedicated `8.0 × 13.0 mm` rear-left PWM fan-cable chase bridged directly into an **integrated hidden rear slide-in pocket for a Noctua NA-FC1 PWM fan controller** (no extra printed parts needed).

### Solo (`desktop_stack/stls/solo/`) — `~600 g` Total (`1×` 1 kg spool)
| STL File | Qty | Notes |
| :--- | :---: | :--- |
| [`DGX_Stack_Solo_Monolith_Body.stl`](../stls/solo/DGX_Stack_Solo_Monolith_Body.stl) | `1` | Front face flat on bed (`232 × 87 × 236 mm`) |
| [`DGX_Stack_Solo_Rear_Cable_Gate.stl`](../stls/solo/DGX_Stack_Solo_Rear_Cable_Gate.stl) | `1` | Rear face flat on bed (all ports accessible) |
| [`DGX_Stack_Solo_Side40PPI_Bezel.stl`](../stls/solo/DGX_Stack_Solo_Side40PPI_Bezel.stl) | `1` | Outer louver face flat on bed (full-length `236 mm` fascia) |
| [`DGX_Stack_Solo_Side40PPI_Retainer.stl`](../stls/solo/DGX_Stack_Solo_Side40PPI_Retainer.stl) | `1` | Anti-suck grid flat on bed (seals `45°` V-arch airtightly) |

### Duo (`desktop_stack/stls/duo/`) — `~800 g` Total (`1×` 1 kg spool per module)
| STL File | Qty | Notes |
| :--- | :---: | :--- |
| [`DGX_Stack_Duo_Monolith_Body.stl`](../stls/duo/DGX_Stack_Duo_Monolith_Body.stl) | `1` | Front face flat on bed (`232 × 147 × 236 mm`) |
| [`DGX_Stack_Duo_Rear_Cable_Gate.stl`](../stls/duo/DGX_Stack_Duo_Rear_Cable_Gate.stl) | `1` | Rear face flat on bed (all ports accessible) |
| [`DGX_Stack_Duo_Side40PPI_Bezel.stl`](../stls/duo/DGX_Stack_Duo_Side40PPI_Bezel.stl) | `1` | Outer louver face flat on bed (full-length `236 mm` fascia) |
| [`DGX_Stack_Duo_Side40PPI_Retainer.stl`](../stls/duo/DGX_Stack_Duo_Side40PPI_Retainer.stl) | `1` | Anti-suck grid flat on bed (seals `45°` V-arch airtightly) |

*Note: An interlocked `Duo + Duo` 4-node stack prints two full Duo sets (`~1.6 kg` total, `2×` 1 kg spools).*

### Quad (`desktop_stack/stls/quad/`) — `~1,280 g` Total (`2×` 1 kg spools)
| STL File | Qty | Notes |
| :--- | :---: | :--- |
| [`DGX_Stack_Quad_Monolith_Body.stl`](../stls/quad/DGX_Stack_Quad_Monolith_Body.stl) | `1` | Front face flat on bed (`232 × 250 × 236 mm`) |
| [`DGX_Stack_Quad_Rear_Cable_Gate.stl`](../stls/quad/DGX_Stack_Quad_Rear_Cable_Gate.stl) | `1` | Rear face flat on bed (all ports accessible) |
| [`DGX_Stack_Quad_Side40PPI_Bezel.stl`](../stls/quad/DGX_Stack_Quad_Side40PPI_Bezel.stl) | `1` | Outer louver face flat on bed (full-length `236 mm` fascia) |
| [`DGX_Stack_Quad_Side40PPI_Retainer.stl`](../stls/quad/DGX_Stack_Quad_Side40PPI_Retainer.stl) | `1` | Anti-suck grid flat on bed (seals `45°` V-arch airtightly) |

### MS-A2 + Switch/NIC Top Head-Unit (`desktop_stack/stls/msa2_switch_head/`) — `~820 g` Total (`1×` 1 kg spool)
| STL File | Qty | Notes |
| :--- | :---: | :--- |
| [`DGX_Stack_MSA2Switch_Monolith_Body.stl`](../stls/msa2_switch_head/DGX_Stack_MSA2Switch_Monolith_Body.stl) | `1` | Front face flat on bed (`232 × 147 × 236 mm`); stacks on Solo/Duo/Quad |
| [`DGX_Stack_MSA2Switch_Rear_Gate.stl`](../stls/msa2_switch_head/DGX_Stack_MSA2Switch_Rear_Gate.stl) | `1` | Flush `188 mm` zero-port-block rear frame + under-tray DC cord slot |
| [`DGX_Stack_MSA2Switch_Side40PPI_Bezel.stl`](../stls/msa2_switch_head/DGX_Stack_MSA2Switch_Side40PPI_Bezel.stl) | `1` | Outer louver face flat on bed (full-length `236 mm` fascia) |
| [`DGX_Stack_MSA2Switch_Side40PPI_Retainer.stl`](../stls/msa2_switch_head/DGX_Stack_MSA2Switch_Side40PPI_Retainer.stl) | `1` | Anti-suck grid flat on bed |
| [`DGX_Stack_MSA2Switch_Tray_Insert.stl`](../stls/msa2_switch_head/DGX_Stack_MSA2Switch_Tray_Insert.stl) | `1` | Flat `2.6 mm` ventilated diamond switch shelf w/ front & rear DC cord slots |

---

## Estimated Cost Summary Per Build (Excluding Compute Nodes & Cables)

| Module | Filament (`ASA`) | Fan(s) + PWM Adapter | Fasteners | Optional `40 PPI` Foam | Total Est. |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Solo** | `~$15` | `~$20` | `~$5` | `+$23` *(multi-build sheet)* | `~$40–$63` |
| **Duo** (`140 mm`) | `~$20` | `~$40–$50` | `~$6` | `+$23` *(multi-build sheet)* | `~$66–$99` |
| **Quad** (`2× 120 mm`) | `~$32` | `~$75–$90` | `~$8` | `+$23` *(multi-build sheet)* | `~$115–$153` |
| **MS-A2 + Switch/NIC Head** (`120 mm` T30) | `~$21` | `~$35–$45` | `~$6` | `+$23` *(multi-build sheet)* | `~$62–$95` |
