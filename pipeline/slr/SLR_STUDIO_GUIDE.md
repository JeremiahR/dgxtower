# DGX Tower & Desktop Stack — SLR Photography Studio Guide

This directory contains the reproducible **Blender 5.0.1 Cycles OptiX** photorealistic studio photography pipeline used to generate every hero, architectural elevation, rear-cabling, exploded M4 hardware, 40 PPI filtration, internal airflow cutaway, and 0.20 mm print-line macro plate across both the **12U RackMate T2 Tower** (`render_tower_slr.py`) and the **Modular Desktop Stack** (`render_hyperreal_4k.py`, `render_gallery_20_1080p.py`, `render_cooling_and_printlines_slr.py`).

## 1. Visual World & Optical Standard

All Desktop Stack and 12U Tower SLR plates share one unified architectural world so both product lines read as a single museum-grade editorial catalog:

- **Studio Set**: Enclosed architectural penthouse desk environment — 42 mm oiled American Black Walnut slab desktop (`Z = 0`), brushed concrete knee-wall/ceiling bounce enclosure, dark steel window mullions, transparent low-reflectance architectural window pane, golden-hour urban skyline backdrop, botanical *Monstera deliciosa* in fluted stoneware planter, chilled Ø66 × 122 mm aluminum soda can with 3D condensation droplets for instant human-scale reference, and warm architectural desk lamp.
- **Photogrammetry PBR Surfaces**: 4K Poly Haven CC0 Diffuse + OpenGL Normal + Roughness maps (`walnut`, `concrete`, `stoneware`, `wool`) plus a 32-bit `sunset_urban_4k.exr` HDRI world environment (`strength = 0.52`, rotated `115°`).
- **3-Point Architectural Sunset Lighting**:
  1. Low golden-hour directional cross-sun (`energy = 2.6–2.9`, `color = (1.0, 0.58, 0.26)`, `angle = 2.8°`) raking across horizontal louvers, V-grooves, and 0.20 mm FDM print layers.
  2. Large soft architectural window key (`AREA`, `2.2 × 1.5 m`, `115 W`, warm sunset white).
  3. Neutral-cool interior fill (`AREA`, `2.0 × 1.4 m`, `62–96 W`, `(0.76, 0.86, 1.0)`) keeping rear I/O cages, copper QSFP28 boots, and shadow-side chamfers cleanly readable.
  4. Overhead ceiling bounce (`42 W`) + subtle rim light on botanical foliage.
- **Focus-Stacked Optics (`f/∞`)**:
  - `cam.dof.use_dof = False` (true architectural focus-stacking — razor-sharp front-to-back with zero macro blur).
  - `BLACKMAN_HARRIS` pixel filter at `filter_width = 0.85` (eliminates default 1.5 px softness).
  - `OPENIMAGEDENOISE` GPU prefilter (`ACCURATE`) with `RGB_ALBEDO_NORMAL` passes.
  - **Resolution & Sampling**: Native `3200 × 1800` PNG @ `256` Cycles OptiX samples (`adaptive_threshold = 0.006`), exported to git as `2400 × 1350` 4:4:4 (`subsampling=0`, `quality=94`) retina JPEGs.
- **Color Management**: `AgX` (`AgX - Medium High Contrast` look when available), `exposure = -0.38 EV`, `gamma = 1.0`, gentle filmic tone curve (`(0.16 → 0.135)`, `(0.48 → 0.505)`, `(0.80 → 0.795)`) protecting highlights without clipping.

## 2. Material & Print-Line Shader Language

- **Shroud Bodies (`GB10`, `MS-A2`, Desktop Monolith Bodies)**: Darker Graphite Gray ASA (`sRGB (74, 80, 88)`–`(84, 90, 98)`), `ShaderNodeBevel` (`0.28 mm` micro-chamfer), physical AO, and directional `0.20 mm` FDM extrusion bands perpendicular to the part's actual build-plate print axis (`+Y` for upright bodies).
- **Front Faceplates, Louvers & 1U Rack Mounts**: Matte Dark Charcoal CF-ASA (`sRGB (28, 31, 37)`) with fine carbon-fiber micro-glint.
- **Mechanical Accents & Optional Accessories**: Signal Orange ASA (`sRGB (232, 84, 20)`) on Desktop filter retainers/switch trays and Tower Optional Rear Rail Brackets / Rear Foam Cages / Cassette pull-tabs.
- **Hardware & Fasteners**:
  - DeskPi RackMate T2: Bead-blasted anodized aluminum `(202, 206, 212)` + anti-reflective clear acrylic side panels.
  - NVIDIA DGX Spark (GB10): Brushed champagne-gold anodized aluminum `(192, 166, 122)`.
  - Minisforum MS-A2: Gunmetal anodized aluminum `(38, 42, 50)` + brushed stainless low-profile PCIe x16 dual-SFP28 NIC bracket.
  - Fasteners: Black-oxide ISO 4762 M4 socket-head cap screws + bright zinc/steel ISO 4032 M4 hex nuts (100% M4 everywhere — zero M3 screws, zero brass heat-set inserts).
  - 40 PPI Washable Foam: Voronoi `DISTANCE_TO_EDGE` open-cell reticulated polyurethane shader (`Scale = 950`, deep micro-bump).

## 3. Script Inventory (`pipeline/slr/`)

| File | Role |
|---|---|
| `render_tower_slr.py` | 8-plate 12U RackMate T2 Tower SLR photography suite (`T01`–`T08`) |
| `render_hyperreal_4k.py` | Shared penthouse studio, Poly Haven PBR loaders, hero props & Desktop 4K renderer |
| `render_gallery_20_1080p.py` | 20-angle Desktop Stack architectural SLR gallery & scene initializer |
| `render_cooling_and_printlines_slr.py` | Directional 0.20 mm FDM layer shader, mesh cutaway bisection & 3D thermal streamlines |
| `hardware_ports_and_cables.py` | Verified rear I/O port cages, NURBS cabling & AgX S-curve helpers |
| `enable_gb10_optix.py` | NVIDIA GB10 Blackwell OptiX / CUDA GPU auto-enabler for Blender 5.0.1 |

## 4. Parallel 4-Spark Cluster Dispatch (`spark-1..4`)

All 8 Tower SLR plates render in parallel (2 plates per NVIDIA GB10 Spark) using the containerized `localhost/blender-gb10:5.0.1` OptiX image:

```bash
# 1. Sync final STLs & SLR pipeline to all 4 Sparks
for h in spark-1 spark-2 spark-3 spark-4; do
  rsync -az /home/jeremiah/code/msa2frame/dgxtower_repo/dgx_tower/stls/ $h:/home/jeremiah/code/msa2frame/dgxtower_repo/dgx_tower/stls/
  rsync -az /home/jeremiah/code/msa2frame/dgxtower_repo/pipeline/slr/ $h:/home/jeremiah/code/msa2frame/dgxtower_repo/pipeline/slr/
done

# 2. Dispatch 2 plates per Spark in parallel (3200x1800, 256 samples, focus-stacked OptiX)
ssh spark-1 'for p in T01 T05; do podman run --rm --device nvidia.com/gpu=all \
  -v $HOME/blender-gb10/build_linux:/blender:ro \
  -v $HOME/blender-gb10/py_deps:/py_deps:ro \
  -v $HOME/blender-gb10/cycles_cache:/root/.cache \
  -v $HOME/blender-gb10/nv_cache:/root/.nv \
  -v /home/jeremiah/code/msa2frame:/home/jeremiah/code/msa2frame \
  -e PYTHONPATH=/py_deps localhost/blender-gb10:5.0.1 -b --python-use-system-env --python-exit-code 1 \
  -P /home/jeremiah/code/msa2frame/dgxtower_repo/pipeline/slr/render_tower_slr.py \
  -- --plate $p --samples 256 --res 3200x1800; done'
# Repeat concurrently for spark-2 (T02, T06), spark-3 (T03, T07), spark-4 (T04, T08)
```

Raw `3200 × 1800` PNGs write outside git to `/home/jeremiah/code/msa2frame/video_pipeline/renders/tower_slr/`. Export retina `2400 × 1350` 4:4:4 JPEGs into `dgxtower_repo/dgx_tower/media/renders/` for repository & monograph brochure use.
