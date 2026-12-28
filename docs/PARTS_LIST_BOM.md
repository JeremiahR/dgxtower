# Complete DIY Parts List & Bill of Materials (Everything Except the 4× NVIDIA GB10s)

Everything you need to build the complete **12U Minimalist Monolith AI Cluster** around your **4× NVIDIA GB10** nodes (DGX Spark / ASUS Ascent GX10 / Acer Veriton GN100 / MSI EdgeXpert / HP ZGX Nano).

---

## 1. Rack Enclosure & Cluster Coordination Hardware

| Qty | Item / Exact Model | Role in 12U Stack | Est. Cost | Notes |
| :---: | :--- | :--- | :---: | :--- |
| **1×** | **DeskPi RackMate T2 (`DP-0048`)** — 10-inch 12U Mini Server Rack | Main aluminum frame + stock clear acrylic side panels | `$140` | Fits all 12U with `10.6–13.0 mm` rail clearance |
| **1×** | **Minisforum MS-A2** (AMD Ryzen 9 9955HX, dual 10GbE SFP+, 3× M.2 NVMe) | **U1–U2 Cluster Coordination Computer** | `~$900–$1,100` *(barebone/kit)* | Orchestration, storage, management & high-speed fabric coordinator |
| **1×** | **TP-Link TL-SG108** *(or 2.5GbE 8-port equivalent in `158×101×25 mm` chassis, e.g. `TL-SG108-M2` / `Zyxel MG-108`)* | **U3 Internal Management Switch** (mounted backward!) | `$20–$75` | Ports face rear so front stays 100% clean behind blind-embossed fascia |

---

## 2. Active Cooling & PWM Control (`~$85–$100`)

| Qty | Item / Exact Model | Role in 12U Stack | Est. Cost | Notes |
| :---: | :--- | :--- | :---: | :--- |
| **10×** | **ARCTIC P8 PWM PST Black (`80 × 80 × 25 mm`, `200–3,000 RPM`, `0.3 Sone`)** | 2× intake fans per bay across 4× GB10 + 1× MS-A2 | `$70` *(2× 5-packs)* | Built-in PST splitter lets L→R fans daisy-chain cleanly per bay |
| **1×** | **Noctua NA-FC1** 4-Pin PWM Fan Controller | **Front U12 Master Speed Dial** | `$22` | Holds `61.6°C` @ `75%` (`23.8 dBA`) or `67.4°C` @ `50%` (`20.4 dBA`); drops into U12 mount with tool-free snap clip |
| **1×** | **5-Way (or 1-to-5) 4-Pin PWM Fan Splitter Hub / Cable** + **SATA/USB-C 12V Power Adapter** | Joins all 5 front-right bay PWM leads into the U12 Noctua NA-FC1 | `$10` | Routes up cleanly behind front-right T2 post |

---

## 3. 3D Printing Filament (`~$75–$90` for full 12U kit)

All 9 release STLs in [`stls/`](stls/) print flat with **zero supports** on any standard `220 × 220 mm+` hobby printer (`0.20 mm` layer height, `3` walls, `15–20%` gyroid infill):

| Qty | Material | Total Filament Used | Est. Cost | Notes |
| :---: | :--- | :---: | :---: | :--- |
| **4× 1 kg spools** | **Dark Charcoal / Matte Black ASA** *(recommended, `Tg = 100°C`)* or **PETG-CF** (`Tg = 80°C`) | **`~3.30 kg`** total *(4× GB10 bodies `2,112 g` + 1× MS-A2 `590 g` + 5× Linear-Slot Front Plates `389 g` + 5× Rear Lock Bars `43 g` + 1U Router w/ snap-locks `140 g` + U12 Noctua `54 g`)* | `$80` | Do **not** use PLA (softens at `55–60°C` near rear exhaust) |
| *(Optional)* | Extra `170 g` Matte Black ASA | `10×` Optional Rear Rail Brackets (`5L + 5R`) | `+$4` | Only needed for travel/shipping support; cantilevered desk use already has `~40×` front bulkhead safety |

---

## 4. Fasteners & Hardware (All Matte-Black Oxide / Black Stainless, `~$20–$25`)

| Qty | Fastener Spec | Where Used | Notes |
| :---: | :--- | :--- | :--- |
| **40×** | **`M4 × 14 mm` Black Socket Cap Screws + `40×` M4 Black Nuts** | Mounts `10× ARCTIC P8` fans (`4` per fan) to back of the 5 Front Linear-Slot Plates | Standard 25mm fan flange mount |
| **30×** | **`M4 × 12 mm` Black Socket Cap Bolts** | Clamps all 5 Front Linear-Slot Plates into the `12.5 mm` solid front bulkheads (`6` per bay) | Direct-tap into solid ASA OR pair with optional brass inserts below |
| **10×** | **`M4 × 12 mm` Black Knurled Thumbscrews** | Fastens the 5 Closed-Chord Slotted Rear Lock Bars (`2` per bay) | Tool-free removal when swapping a node |
| **46×** | **`#10-32` Black Rack Screws** *(usually included with RackMate T2!)* | Secures all 5× 2U bays (`8` each) + U3 Router (`6`) + U12 Fan Tuner (`6`) to front T2 rails | Verify included pack in DeskPi T2 box |
| *(Optional)* **40×** | **`M4 × 6 mm × Ø6 mm` Brass Heat-Set Inserts** | Front bulkhead (`30×`) + rear lock bar bosses (`10×`) | Recommended for repeated swaps; strictly optional (direct-tap works!) |
| *(Optional)* | `+20× M4 × 12 mm` bolts + `+20×` M4 inserts + `+20× #10-32` screws | Only if printing the optional rear telescoping rail brackets | Not required for desktop use |

---

## 5. Internal Networking & Power Cabling (`~$60–$140` depending on fabric)

| Qty | Cable Spec | Purpose | Notes |
| :---: | :--- | :--- | :--- |
| **5×** | **Slim Cat6A Patch Cables (`0.3 m – 0.5 m`, matte dark blue or black)** | **2.5GbE Internal Management Network** (4× GB10 + 1× MS-A2 → backward U3 Switch) | Short `0.3–0.5 m` slim cables eliminate rear clutter |
| **4–6×** | **High-Speed Interconnect Cables (QSFP / ConnectX-7 200GbE DAC or 10GbE SFP+ DAC, `0.3 m – 0.5 m`)** | **High-Speed NVLink / Cluster Fabric** linking all 4× GB10 nodes & MS-A2 Coordinator | Use passive copper DACs (`0.3–0.5 m`) for tight, clean C-loops |
| **1×** | **Compact 6-Outlet PDU / Surge Strip + Velcro Cable Ties** | Consolidates the 4× GB10 USB-C/DC bricks + MS-A2 brick + switch DC adapter | Velcro-bundle down rear-left corner rail |

---

### Quick DIY Cooling Kit Cost Summary (Excluding Compute Nodes)
- **Cooling + Rack + Filament + Fasteners (`DeskPi T2 + 10× ARCTIC P8 + Noctua NA-FC1 + 4kg ASA + Black M4 Hardware`):** **`~$325–$360`** *(or **`~$255`** if you already own the DeskPi RackMate T2!)*
