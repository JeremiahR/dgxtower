# Thermals, Acoustics, Safety & OEM Compatibility

> [← Home](../README.md) · [Desktop Stack](DESKTOP_STACK.md) · [12U Rack](TOWER_12U.md) · [Thermals & OEM](THERMALS_AND_OEM.md) · [Learnings](ENGINEERING_LEARNINGS.md) · [Gallery](GALLERY_AND_MEDIA.md) · [Architecture & CI](ARCHITECTURE_AND_CI.md) · [Changelog](CHANGELOG.md)

**TL;DR:** Every enclosure runs `60–68°C` simulated die temperature at `18–28 dBA` (`24°C` ambient), stays `+13–20°C` below ASA's `95°C` HDT even under total fan failure (`0 CFM`), and fits all **9 published GB10 OEM SKUs** with `0` colliding triangles.

**Jump to:** [Polymer & Fan-Failure Safety](#polymer--fan-failure-safety) · [Psychoacoustics](#psychoacoustics--noise-ci) · [9-SKU OEM Compatibility Matrix](#oem-partner-compatibility-matrix) · [Solver Methodology](../METHODOLOGY.md)

---

## Polymer & Fan-Failure Safety

Solved on every `2.0 mm` enclosure voxel (`engine/src/fluid_thermal.rs`) under both continuous full load and a `0 CFM` stalled-fan emergency:

| Polymer | ISO 75-B HDT | Normal Full Load | Dead-Fan Soak (`85°C` / `95°C` trip) | Verdict |
| :--- | :---: | :---: | :---: | :--- |
| **PLA** | `55°C` | `42–56°C` *(Solo 50% dust already exceeds HDT)* | Warps & sags | **UNSAFE — Do not use** |
| **PETG / PETG-CF** | `70°C` | Safe on intake (`24–35°C`) & rear gates | Hits `70–74°C` on hot walls | **Intake bezel, filter guard & rear gates only** |
| **ASA** *(Recommended)* | `95°C` | `27–31°C` mean / `42–50°C` peak | `68–82°C` (`+13°C` to `+20°C` margin) | **SAFE (`6 / 6` enclosures PASS)** |

- **Total fan failure (`0 CFM`):** Silicon reaches `85°C` firmware throttle in `4.0–9.3 min` and drops to `45–63%` power (`86%` on MS-A2 Head), keeping ASA walls safely rigid.

<details>
<summary><strong>View Wall-Heating & Dead-Fan Safety Figure</strong></summary>
<p align="center"><img src="../dgx_stack/media/figures/fig7_printed_wall_heat_and_fan_failure.png" alt="Wall Heating and Dead-Fan Safety Audit" width="100%"></p>
</details>

---

## Psychoacoustics & Noise CI

Verified deterministically in [`engine/src/acoustics.rs`](../engine/src/acoustics.rs) using `RPM⁵` scaling, Darcy-Forchheimer `40 PPI` filter pressure shift, 8-band octave spectra (`63 Hz – 8 kHz`), and blade-pass frequency (BPF) checks:

- **Pass thresholds (`1.0 m`):** `<= 28.0 dBA` bare · `<= 30.0 dBA` with `40 PPI` foam filter.
- **Result:** All `6 / 6` enclosures PASS (`18.4 dBA` on Solo, `23.3–23.5 dBA` on Duo Slim / Classic, `26.5 dBA` on the 10-fan 12U Rack).

<details>
<summary><strong>View Octave-Band Spectral CI Figure</strong></summary>
<p align="center"><img src="../dgx_stack/media/figures/fig6_acoustics_and_spectral_ci.png" alt="Psychoacoustic Octave-Band CI" width="100%"></p>
</details>

---

## OEM Partner Compatibility Matrix

Tested automatically by `dgx-ci verify-partners` against all **9 published GB10 OEM SKUs** in [`partner_models.json`](../partner_models.json) (`36 / 36` GB10 combinations + MS-A2 = **`54 / 54` PASS**, `0` SAT collisions).

<details>
<summary><strong>View OEM Fit Cross-Sections Figure</strong></summary>
<p align="center"><img src="../dgx_stack/media/figures/fig5_partner_models_fit_and_thermals.png" alt="GB10 OEM Partner Fit Cross-Sections" width="100%"></p>
</details>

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
