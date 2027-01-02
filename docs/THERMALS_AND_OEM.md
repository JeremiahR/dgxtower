# Thermals, Acoustics, Safety & OEM Compatibility

> [← Back to README](../README.md) · [Desktop Stack](DESKTOP_STACK.md) · [12U Rack](TOWER_12U.md) · [Thermals & OEM](THERMALS_AND_OEM.md) · [Gallery & Media](GALLERY_AND_MEDIA.md) · [Architecture & CI](ARCHITECTURE_AND_CI.md) · [Changelog](CHANGELOG.md)

Full solver equations and calibration anchors live in [`METHODOLOGY.md`](../METHODOLOGY.md).

## 3. Psychoacoustics & Octave-Band Spectral CI (`dgx-ci verify-acoustics`)

Every enclosure's fan operating point is verified deterministically in [`engine/src/acoustics.rs`](../engine/src/acoustics.rs) using `RPM⁵` sound-power scaling, Darcy-Forchheimer `40 PPI` static-pressure loading shifts, 8-band octave spectra (`63 Hz – 8 kHz`), blade-pass frequency (BPF) checks, and incoherent multi-fan summation (`6 / 6` enclosures PASS `<= 28.0 dBA` bare / `<= 30.0 dBA` `+40 PPI` @ `1.0 m`):

<p align="center">
  <img src="../dgx_stack/media/figures/fig6_acoustics_and_spectral_ci.png" alt="Deterministic Rust Psychoacoustic CI: Octave-Band SPL, 40 PPI Filter Shift and RPM^5 Sweep" width="100%">
</p>

---

## 3B. 3D-Printed Enclosure Wall Heating & Total Fan-Failure Safety (`dgx-ci verify-physics`)

Every 2.0 mm voxel of the printed shell (`CellKind::EnclosureSolid`, `K_ASA = 0.18 W/m·K`) is solved in coupled 3D CHT alongside a deterministic **total external fan-failure (`0 CFM` stalled rotor) safety audit** in [`engine/src/fluid_thermal.rs`](../engine/src/fluid_thermal.rs) and enforced by `test_printed_wall_heat_and_fan_failure_safety`:

- **Normal Full-Load Operation (`24°C` ambient):** Mean printed walls sit at `27.1–30.5°C`, with the warmest rear exhaust ribs peaking at `42.2–50.4°C` bare (`46.4–55.6°C` with a 50%-clogged 40 PPI dust filter). Notice `1× Solo` at 50% dust reaches `55.6°C` — already exceeding **PLA's `55°C` HDT**.
- **Complete External Fan Failure (`0 CFM`):** Silicon hits `85°C` firmware throttle in **`4.0–9.3 min`** and throttles power down to `45–63%` (`86%` on MS-A2 Head). Peak printed contact walls plateau at **`67.5–73.8°C`** during a sustained throttled soak — or **`74.7–82.0°C`** even under a worst-case runaway to **`95°C` hardware emergency shutdown**.
- **Polymer Safety Spec (ISO 75-B HDT @ 0.45 MPa):**
  - **PLA (`55°C` HDT): UNSAFE (`0 / 6` PASS)** — warps and sags on fan failure (never print main bodies in PLA).
  - **PETG (`70°C` HDT): COOL-SIDE / NON-STRUCTURAL ONLY** — hits or exceeds `70°C` HDT on `Duo` (`70.0°C`), `Head` (`70.0°C`), and `Quad` (`73.8°C`) under dead-fan soak; safe for the `24–35°C` intake bezel & orange filter guard (and PETG-CF rear cable gates).
  - **ASA (`95°C` HDT, Vicat `~103°C`): SAFE (`6 / 6` PASS)** — keeps **`+13.0°C` to `+20.3°C` structural margin below HDT** even at a worst-case `95°C` hardware thermal trip.

<p align="center">
  <img src="../dgx_stack/media/figures/fig7_printed_wall_heat_and_fan_failure.png" alt="3D-Printed Enclosure Wall Heating and Total Fan-Failure Safety Audit vs PLA, PETG, and ASA HDT Limits" width="100%">
</p>

---

## 4. OEM Partner Model Compatibility & Thermal Matrix (`partner_models.json`)

Every GB10 enclosure in this repository (`Solo`, `Duo`, `Quad`, and `12U Tower GB10`) is continuously tested in Rust CI (`dgx-ci verify-partners`) against all **9 published NVIDIA GB10 OEM configurations** recorded in [`partner_models.json`](../partner_models.json) (**`36 / 36` combinations PASS**), alongside the stackable `MS-A2 + Switch/NIC` head-unit and `12U MS-A2` (**`6 / 6` total enclosures PASS**):

<p align="center">
  <img src="../dgx_stack/media/figures/fig5_partner_models_fit_and_thermals.png" alt="GB10 OEM Partner Fit Cross-Sections, MS-A2+Switch Head-Unit and Per-Model 3D CHT Thermal Matrix" width="100%">
</p>

| OEM Partner Model ([`partner_models.json`](../partner_models.json)) | Published `W × D × H` (`mm`) | `Solo` (`85%` P8) | `Duo` (`75%` 1×T30) | `Quad` (`75%` 2×T30) | `12U GB10` (`75%` 2×P8) | SAT Hits |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **NVIDIA DGX Spark (FE)** | `150.0 × 150.0 × 50.5` | `68.3°C` *(`72.9°C` +F)* | `62.4°C` *(`64.4°C` +F)* | `66.6°C` *(`68.8°C` +F)* | `60.3°C` *(`64.0°C` +F)* | `0` |
| **ASUS Ascent GX10** | `150.0 × 150.0 × 51.0` | `68.3°C` *(`72.9°C` +F)* | `62.4°C` *(`64.4°C` +F)* | `66.2°C` *(`68.4°C` +F)* | `60.3°C` *(`64.0°C` +F)* | `0` |
| **Dell Pro Max with GB10** | `150.0 × 150.0 × 51.0` | `68.3°C` *(`72.9°C` +F)* | `62.4°C` *(`64.4°C` +F)* | `66.2°C` *(`68.4°C` +F)* | `60.3°C` *(`64.0°C` +F)* | `0` |
| **HP ZGX Nano G1n (bare)** | `150.0 × 150.0 × 51.0` | `68.3°C` *(`72.9°C` +F)* | `62.4°C` *(`64.5°C` +F)* | `66.1°C` *(`68.2°C` +F)* | `60.3°C` *(`64.0°C` +F)* | `0` |
| **HP ZGX Nano G1n (w/ feet)** | `150.0 × 150.0 × 54.5` | `67.4°C` *(`71.9°C` +F)* | `64.7°C` *(`66.8°C` +F)* | `65.5°C` *(`67.5°C` +F)* | `59.1°C` *(`62.6°C` +F)* | `0` |
| **Lenovo ThinkStation PGX** | `150.0 × 150.0 × 50.5` | `68.3°C` *(`72.9°C` +F)* | `62.4°C` *(`64.4°C` +F)* | `66.6°C` *(`68.8°C` +F)* | `60.3°C` *(`64.0°C` +F)* | `0` |
| **Acer Veriton GN100** | `150.0 × 150.0 × 50.5` | `68.3°C` *(`72.9°C` +F)* | `62.4°C` *(`64.4°C` +F)* | `66.6°C` *(`68.8°C` +F)* | `60.3°C` *(`64.0°C` +F)* | `0` |
| **MSI EdgeXpert (MS-C931)** | `151.0 × 151.0 × 52.0` | `68.0°C` *(`72.6°C` +F)* | `63.0°C` *(`65.1°C` +F)* | `63.6°C` *(`65.6°C` +F)* | `60.5°C` *(`64.1°C` +F)* | `0` |
| **GIGABYTE AI TOP ATOM** | `150.0 × 150.0 × 50.5` | `68.3°C` *(`72.9°C` +F)* | `62.4°C` *(`64.4°C` +F)* | `66.6°C` *(`68.8°C` +F)* | `60.3°C` *(`64.0°C` +F)* | `0` |

*Notes: Table reports deterministic Rust `dgx-ci` voxelized CHT (`dx = 2.0 mm`, direct STL meshes, SHA-256 `38b390d5a7711516`). `+F` denotes clean expanded `40 PPI × 9.4 mm` reticulated PU foam filter (`dgx-ci` also verifies `50%` dust loading stays `< 85.0°C` on all `36/36` combinations).*

---
