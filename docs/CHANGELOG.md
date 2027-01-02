# Release History

> [← Home](../README.md) · [Desktop Stack](DESKTOP_STACK.md) · [12U Rack](TOWER_12U.md) · [Thermals & OEM](THERMALS_AND_OEM.md) · [Learnings](ENGINEERING_LEARNINGS.md) · [Gallery](GALLERY_AND_MEDIA.md) · [Architecture & CI](ARCHITECTURE_AND_CI.md) · [Changelog](CHANGELOG.md)

Summary of public releases on `main`.

---

## `v2.5.4` — Problem-First Decision Tree & Dedicated Build Guides

- Rewrote `README.md` to open directly with the user's problem (*"I want to desk mount my DGX Sparks"* vs. *"I want to rack mount my DGX Sparks"*) with plain-English trade-offs and 2–3 click navigation straight to STLs, print settings, and build instructions.
- Rewrote `docs/DESKTOP_STACK.md` into a desk-arrangement chooser (`1` Spark, standing vertically side-by-side, stacking vertically with a weighted base vs. flush monolith, or single 4-Spark block) and refined `docs/TOWER_12U.md` with immediate trade-offs, direct STL downloads, hardware quick list, and assembly steps.
- Added 5 self-contained build guides under `docs/builds/` (`SOLO.md`, `DUO_SLIM_VERT.md`, `DUO_SLIM_STACK.md`, `DUO_CLASSIC_STACK.md`, `QUAD.md`) with direct clickable `.stl` links, exact print settings, M4 bolt/nut counts, foam cut sizes, and 5-step build instructions.

## `v2.5.3` — Documentation Overhaul & Self-Audit

- Rewrote `README.md` into a concise landing page explaining every enclosure model with direct top links to Desktop and 12U Rack build instructions.
- Split long technical sections into focused guides in `docs/` (`DESKTOP_STACK.md`, `TOWER_12U.md`, `THERMALS_AND_OEM.md`, `ENGINEERING_LEARNINGS.md`, `GALLERY_AND_MEDIA.md`, `ARCHITECTURE_AND_CI.md`, `CHANGELOG.md`).
- Added consistent top navigation bars across all guides, BOMs, and `METHODOLOGY.md`, and verified zero broken links or wall-of-text blocks.

## `v2.5.2` — Engineering Learnings & Link Fixes

- Added [`docs/ENGINEERING_LEARNINGS.md`](ENGINEERING_LEARNINGS.md) documenting airtight exterior cladding, symmetric gravity cleats, knife-edge `45°` gabled zero-support blind pockets, single-remote 3-tier stacks, single-shell gate audits, and negative CI join regression guards.
- Simplified `docs/THERMALS_AND_OEM.md` and `docs/ARCHITECTURE_AND_CI.md`, added top navigation to BOMs and `METHODOLOGY.md`, and fixed 12U video links.

## `v2.5.1` — Model Chooser & Top Build Guides

- Simplified `docs/DESKTOP_STACK.md` and `docs/TOWER_12U.md` with plain-English model explainers, zero-support print settings, and 5-step assembly instructions right at the top.

## `v2.5` — Wired Flagship Stacks & `Duo Slim Vert`

- Evolved `Duo Slim` (`6.24 L`, `798 g`) and `Duo Slim Vert` (`5.96 L`, `+X`-gravity rear gate & vertical `NA-FC1` clip) across `5.12M` GPU physics solves on GB10 CUDA.
- Added two interlocking `735 W` 3-tier flagships (`MS-A2 Base + 2× Duo Slim Top` and `2× Duo Classic + MS-A2 Top`) with `21/21` occlusion-verified 3D NURBS cables exiting into one cord.
- Consolidated the entire Desktop + 12U ecosystem to `2` fan SKUs (`Phanteks T30-120` and `ARCTIC P8`) and `45` zero-support STLs (`32` Desktop + `13` Tower), licensed under `CC BY-NC-SA 4.0`.

## `v2.4` — Universal French-Cleat `NA-FC1` & Structural CI

- Added universal rigid `45°` French-cleat `Noctua NA-FC1` rear mount across all Desktop enclosures (`0` bendable clips, `0` flex).
- Hardened Rust `dgx-ci` with VDI 2230 bolt-strength diagnostics, `0.20 mm` slicer micro-bore bridge checks, wall-heating & dead-fan polymer safety audits, and 9-SKU OEM compatibility checks.

## `v2.3` — Bauhaus Exterior × Evolved Aerodynamic Interior

- Introduced clean Bauhaus / Dieter Rams facades paired with GPU-evolved `7×` scimitar internal ducts, `38°` diagonal top/bottom pinstripes, and `100% M4` fastening across the Desktop and 12U Rack lines.
