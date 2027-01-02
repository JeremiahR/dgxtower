# Stackable Desktop Series (`dgx_stack/`)

> [← Back to README](../README.md) · [Desktop Stack](DESKTOP_STACK.md) · [12U Rack](TOWER_12U.md) · [Thermals & OEM](THERMALS_AND_OEM.md) · [Gallery & Media](GALLERY_AND_MEDIA.md) · [Architecture & CI](ARCHITECTURE_AND_CI.md) · [Changelog](CHANGELOG.md)

## 1. Stackable Desktop Series (`dgx_stack/`)

**Architectural compute for the desk — led by the flagship `2× Duo + MS-A2/Switch Head` stack.** Interlocking building blocks (`Solo`, `Duo` [primary], and `MS-A2 + Switch/NIC` Head-Unit — plus an optional monolithic `Quad` STL) scale from a single `140 W` node to a **`750 W` `4× DGX Spark + MS-A2 + 8-Port Switch` flagship stack (`2× Duo + Head`, `401.2 mm` H)** in one compact `241.2 × 216.0 mm` desk footprint. Stacking **`2× Duo`** instead of a single 4-bay chamber physically breaks vertical heat-stacking (**`62.4°C` bare / `64.4°C` +40 PPI, `-4.4°C` cooler than Quad!**), keeps **every body under `800 g` and `147 mm` tall** (1 spool per print, zero mid-print filament swaps, dramatically lower ASA warp risk), uses the exact same **1× `Phanteks T30-120` 3-pack**, and routes **one sleeved cord off the back of the desk** (`21/21` occlusion-verified zero-clip cables) — with zero supports, zero heat-set inserts, zero bendable clips, and honest `0.20 mm` perpendicular FDM layer craft.

### Live Rust `dgx-ci` 3D Voxelized CHT & Psychoacoustics Scorecard (`24°C` Ambient, SHA-256 `8eaaa8fac80d1965`)

Measured directly on the exported `v2.5` production STL meshes (`dx = 2.0 mm` 3D CHT + `RPM⁵` psychoacoustics; full evolutionary optimization artifacts in [`dgx_stack/docs/`](../dgx_stack/docs/)):

| Configuration | Load | Fan (`2-SKU Ecosystem`) | Bare CFM / Die | `+40 PPI` CFM / Die | `50%` Dust Die | Rust CI Noise (`1.0 m`) | Real FDM Mass |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| Bare `2×` stack (no fans) | `280 W` | None | `85.0°C` *(74.2%)* | — | Throttles | Passive | — |
| Conventional side-pull duct | `280 W` | `120×25 mm` | `89.7°C` *(est)* | — | `47.7%` leak | `23.2 dBA` | — |
| **Solo** (`solo/`, `84.0 mm` H) | `140 W` | `1× 80×25` ARCTIC P8 (`85%`) | `18.9` / **`68.35°C`** | `14.9` / **`72.93°C`** (`-4.84`) | **`75.67°C`** (`-6.14`) | **`18.44 dBA`** (`19.34` +F) | **`614.9 g`** (`1×` spool) |
| **Duo Slim `v2.5` [Interlocking / 6.24 L]** (`duo_slim/`) | `280 W` | `1× 120×30` Phanteks T30 (`75%`) | `43.0` / **`64.83°C`** | `37.8` / **`66.99°C`** (`STACK_PINS_XY`!) | **`68.40°C`** | **`23.27 dBA`** (`24.01` +F) | **`797.7 g`** (`1×` spool!) |
| **Duo Slim Vert `v2.5` [Fan-Up +X Locks]** (`duo_slim_vert/`) | `280 W` | `1× 120×30` Phanteks T30 (`75%`) | `42.9` / **`63.54°C`** | `37.7` / **`65.62°C`** *(chimney `-6.7°C`!)* | **`66.99°C`** | **`23.28 dBA`** (`24.02` +F) | **`777.3 g`** (`+Vert NA-FC1`) |
| **Duo Classic [Clean Tower]** (`duo_classic/`, `128 mm` H) | `280 W` | `1× 120×30` Phanteks T30 (`75%`) | `43.2` / **`62.35°C`** | `37.9` / **`64.39°C`** (`-1.73`) | **`65.73°C`** (`-1.96`) | **`23.49 dBA`** (`24.24` +F) | **`870.2 g`** (`1×` spool!) |
| **Flagship A (Hero): `MS-A2 Base + 2× Duo Slim Top`** | `735 W` | `3× 120×30` Phanteks T30 (`75%`) | `150.2` / **`64.83°C`** | `126.5` / **`66.99°C`** (`21/21` wired!) | **`68.40°C`** | **`27.5 dBA`** (`28.3` +F) | **`3×` 1-spool prints!** |
| **Flagship B (Tower): `2× Duo Classic + MS-A2 Top`** | `735 W` | `3× 120×30` Phanteks T30 (`75%`) | `150.6` / **`63.36°C`** | `126.7` / **`66.30°C`** (`401 mm` flush!) | **`68.00°C`** | **`27.6 dBA`** (`28.4` +F) | **`3×` 1-spool prints!** |
| **MS-A2 + Switch Base/Head** (`msa2_switch_head/`) | `175 W` | `1× 120×30` Phanteks T30 (`75%`) | `64.2` / **`63.36°C`** | `50.9` / **`66.30°C`** (`-3.68`) | **`68.00°C`** (`-4.38`) | **`20.68 dBA`** (`21.60` +F) | **`919.6 g`** (`1×` spool!) |
| *Quad (Optional Monolith)* (`quad/`, `246.6 mm`) | `560 W` | `2× 120×30` Phanteks T30 (`75%`) | `84.5` / `66.59°C` | `74.4` / `68.78°C` (`-3.26`) | `70.21°C` (`-3.79`) | `26.44 dBA` (`27.16` +F) | `1,534.2 g` (`>1 kg` swap) |

### Zero-Support Printing (`32 / 32` Desktop STLs Pre-Oriented & Rust CI-Audited)

Every STL in [`dgx_stack/stls/`](../dgx_stack/stls/) is **pre-oriented flat on the build plate (`Z = 0`, `+Z` up)** — drag directly into Bambu Studio, OrcaSlicer, or PrusaSlicer and slice without rotating. All `32` Desktop files (`45` total incl. Tower — with the right `NA-FC1` remote clip cloned straight into EVERY enclosure folder!) are watertight, fit straight on a `250 × 250 × 250 mm` bed (`max 249.8 mm`), and pass the Rust `dgx-ci` `0.20 mm` layer-by-layer gate with **`0` floating mid-air islands and `0` thin-air cantilevers**.

**Recommended local-printable colorway (zero mid-print filament swaps!):** **Matte Gray ASA** (`Tg ≈ 100°C`) Body + **Signal-Orange PETG** `3.4 mm` Filter-Guard Sandwich + **Matte Black PETG-CF** (`Tg ≈ 80°C`) Outer Bezel & Rear Gate. Slice at `0.20 mm` layers, `3` walls, `18%` gyroid infill, **supports OFF** (optional `5 mm` outer brim on tall ASA bodies). Do not use PLA.

| Folder | Files | Included Parts (`Z = 0`, `+Z` Up, `0` Supports, `38°` Top/Bot Pinstripes, Right `NA-FC1` Clip Cloned Inside!) |
| :--- | :---: | :--- |
| [`dgx_stack/stls/solo/`](../dgx_stack/stls/solo/) | `5` | Compact `1×` GB10 Body (`84 mm` H, `80mm` P8, `38°` top/bot pinstripes), `6.6 mm` Bellmouth Bezel, `3.4 mm` Orange Anti-Suck Filter-Guard, Rigid Drop-In Rear Gate + cloned `NA-FC1` Clip (`614.9 g`) |
| [`dgx_stack/stls/duo_classic/`](../dgx_stack/stls/duo_classic/) | `5` | **Unified Stackable Clean Tower Duo (`128 mm` H, `6.67 L`, `1× 120mm` T30, `38°` top/bot pinstripes):** Body, Bellmouth Bezel, Orange Filter-Guard, Rigid Drop-In Rear Gate + cloned `NA-FC1` Clip (`870.2 g` — **1 spool!**) |
| [`dgx_stack/stls/duo_slim/`](../dgx_stack/stls/duo_slim/) | `5` | **`v2.5` Interlocking Top-Stand Duo Slim (`6.24 L`, `797.7 g` — 1 spool!):** 2,500-gen evolved `7×` scimitar fins + S-lattice, **`38°` top & bottom pinstripes**, **exact `STACK_PINS_XY` `45°` pyramidal feet + top sockets** (locks directly onto `MS-A2 Base` & `2×` stack!), Bezel + Orange Guard + `-Z`-gravity Rear Gate + cloned `NA-FC1` Clip |
| [`dgx_stack/stls/duo_slim_vert/`](../dgx_stack/stls/duo_slim_vert/) | `5` | **`v2.5` Dedicated Vertical Fan-Up Side-Mount Duo Slim Vert (`5.96 L`, `777.3 g`):** **`4×` `41°` `+X` bottom feet**, **`38°` pinstripes on both side facades**, Bezel + Orange Guard + **RE-ORIENTED `+X`-GRAVITY Vertical Rear Gate & Vertical `NA-FC1` Remote Clip (`38.5 mm³` lock each!)** |
| [`dgx_stack/stls/quad/`](../dgx_stack/stls/quad/) | `5` | `4×` GB10 Monolith Body (`246.6 mm` H, `2× 120mm` T30, `38°` top/bot pinstripes), Bellmouth Bezel, Orange Filter-Guard, Rigid Drop-In Rear Gate + cloned `NA-FC1` Clip (`1,534.2 g`) |
| [`dgx_stack/stls/msa2_switch_head/`](../dgx_stack/stls/msa2_switch_head/) | `6` | Stackable `MS-A2 + Switch/NIC` Base/Head (`144 mm` H, `1× 120mm` T30, `38°` top/bot pinstripes), Bellmouth Bezel, Orange Filter-Guard, Open-Port Rear Gate, Ventilated Switch Tray + cloned `NA-FC1` Clip (`919.6 g` — **1 spool!**) |
| [`dgx_stack/stls/optional/`](../dgx_stack/stls/optional/) | `1` | Canonical Horizontal Rigid `45°` French-Cleat `Noctua NA-FC1` Rear Clip (`10.7 g`, `0.00 cm²` overhang — also pre-cloned into every horizontal folder above; `duo_slim_vert/` ships its own `+X`-gravity vertical clip!) |

<p align="center">
  <img src="../dgx_stack/media/figures/fig1_overhang_and_print_proof.png" alt="27-STL FDM Overhang-Angle Distribution and Zero-Support Printability Audit" width="100%">
</p>

<p align="center">
  <img src="../dgx_stack/media/figures/fig3_pq_filter_and_evolution.png" alt="Desktop 2-Fan P-Q Operating Points, Expanded 40 PPI Filter Impedance and 500/1000-Gen Ablations" width="100%">
</p>

<p align="center">
  <img src="../dgx_stack/media/figures/fig4_rust_ci_water_air_thermal_fields.png" alt="Deterministic Rust dgx-ci Voxelized Fluid Streamlines, Water Continuity and 3D CHT Temperature Fields" width="100%">
</p>

---
