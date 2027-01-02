# Simulation & Verification Methodology

> [← Home](README.md) · [Desktop Stack](docs/DESKTOP_STACK.md) · [12U Rack](docs/TOWER_12U.md) · [Thermals & OEM](docs/THERMALS_AND_OEM.md) · [Learnings](docs/ENGINEERING_LEARNINGS.md) · [Architecture & CI](docs/ARCHITECTURE_AND_CI.md)


This document describes the numerical models, boundary conditions, calibration anchors, porous-media filter equations, and geometric printability checks used to evaluate the `dgx_tower/` (12U 10-inch rack) and `dgx_stack/` (`1×`/`2×`/`4×` desktop) enclosures.

---

## Limitations & Validation Status

**All thermal, airflow, and acoustic figures in this repository are numerical simulation results — they have NOT yet been physically validated with thermocouples, hot-wire anemometers, or calibrated sound-level meters on production prints.**

Specifically:
- Thermal predictions come from a GPU-accelerated 3D finite-volume Conjugate Heat Transfer (CHT) solver coupled to empirical fan P–Q curves and algebraic pressure-loss networks, not a full Navier-Stokes RANS/LES CFD solve with resolved blade geometry.
- Acoustic values (`dBA` at 1 m) are estimated from manufacturer fan curves plus empirical standoff/filter deltas, not anechoic chamber measurements.
- Printability, geometry integrity, channel continuity, and voxelized airflow/thermal checks are verified deterministically against the exported STL meshes by the Rust CI engine in [`engine/`](engine/) (`cargo run --release --manifest-path engine/Cargo.toml -- verify-all`).

**Community measurements are welcome.** If you print and run any enclosure in this repository, please open a GitHub Issue or Pull Request with:
- Ambient room temperature (`°C`), fan model, and PWM duty cycle / RPM
- Workload (e.g., sustained watts via `nvidia-smi` or wall meter) and soak duration
- Logged GPU/SoC die temperatures (`nvidia-smi` / `sensors`) and intake/exhaust air temperatures
- Any fitment or printability findings on your specific GB10 partner chassis or slicer

---

## 1. 3D Finite-Volume Conjugate Heat Transfer (CHT) Solver

### Governing Equations & Discretization
Each candidate geometry is voxelized onto a uniform 3D Cartesian grid in PyTorch on an NVIDIA GB10 GPU (`cuda:0`):
- **12U Rack bay sweeps (`dgx_tower/docs/CUDA_THERMAL_AND_INTEGRATION_AUDIT.json`):** `64 × 96 × 36` = `221,184` cells per bay (`180 × 210 × 88 mm` domain).
- **Desktop 100-design optimization (`dgx_stack/docs/EVOLUTION_100_GPU_CHT_RESULTS.json`):** `64 × 64 × 48` = `196,608` cells per candidate across `101` candidates (`19,857,408` total cells solved).
- **Desktop multi-tier stacking (`dgx_stack/docs/STACKING_THERMAL_SIM.json`):** `48 × 48 × (24 × N_sparks)` cells (up to `221,184` cells for 4-node stacks).

The explicit finite-volume update solves coupled solid conduction, upwind fluid advection, buoyant vertical transport, and convective heat exchange:

- **Solid cells** (aluminum chassis + silicon compute core):
  $$T^{n+1} = T^n + \alpha_s \nabla^2 T^n + \dot{q}_{\text{core}} \cdot s_{\text{throttle}} - h_{\text{core}}(T^n - T_{\text{in}})$$
  with fixed junction-to-coldplate thermal resistance $\Delta T_{jc} = 14.5\text{ }^\circ\text{C}$ at `140 W` (`R_jc ≈ 0.104 °C/W`).
- **Fluid cells** (air plenums):
  $$T^{n+1} = T^n + \alpha_f \nabla^2 T^n + c_y (T^n_{\text{up},y} - T^n) + c_z (T^n_{\text{up},z} - T^n)$$
  with Dirichlet inlet boundary condition $T_{\text{inlet}} = 24.0\text{ }^\circ\text{C}$ (`T_amb`).
- **Wetted chassis skin cells** (top, bottom, left, and right external aluminum surfaces):
  $$h_{\text{skin}} \propto Q_{\text{skin}}^{0.76} \cdot \mathrm{Nu}_{\text{boost}}^{1.15}$$
  where $\mathrm{Nu}_{\text{boost}}$ captures convective boundary-layer disruption from internal `45°` chevrons and staggered diamond vortex mixers (`1.00` smooth baseline, `1.18` ribs, `1.30–1.38` `45°` chevrons, `1.44–1.49` chevrons + diamonds).
- **Closed-loop `85.0°C` thermal throttling governor:**
  Every 6–8 iterations after initial ramp (`it >= 80–100`), if peak die temperature $T_{\text{peak}} > 85.0\text{ }^\circ\text{C}$, the power scaling factor $s_{\text{throttle}}$ is reduced via:
  $$s_{\text{throttle}} \leftarrow \max\!\left(s_{\min},\; s_{\text{throttle}} \cdot \left(\frac{84.8}{T_{\text{peak}}}\right)^{0.55}\right)$$
  Sustained compute performance is reported as `100 × s_throttle` (`%`).

### Thermal Payload & Ambient Assumptions
- **NVIDIA DGX Spark / GB10:** `140 W` continuous per node (`280 W` for `2×`, `560 W` for `4×`; `750.1 W` total in the 12U cluster including `4× GB10`, `1× Minisforum MS-A2`, `1× TP-Link TL-SG108`, and fan power).
- **Ambient temperature:** `24.0°C` steady inlet (with gradual room-envelope rise modeled to `27.25°C` at `8 h` in the full-rack saturation logs `p8_12u_production_results.json` and `fanless_and_honeycomb_cht.json`).
- **Thermal throttle ceiling:** `85.0°C` GB10 die temperature.

### Calibration Anchors
Solver conductance and heat-source coefficients were calibrated against three reference operating regimes at `24°C` ambient (`140 W` per GB10):
1. **Bare stacked fanless reference (`0` external fans):** Pins at the `85.0°C` governor ceiling and throttles to `~70–74%` sustained power.
2. **Unshrouded open-tray / side-pull reference duct (`120×25 mm` fan, open rear port bay):** Exhibits `~47.7%` parasitic ambient short-circuit leakage around the open port area, reaching `81.7°C` simulated peak die (`2×` desktop) or `85.0°C` (`86.4%` sustained) in open 12U fan trays.
3. **Sealed co-flow plenum (`dgx_tower/` `2× 80×25 mm` ARCTIC P8 per bay @ `75%` PWM):** `30.3 CFM/bay` effective airflow, `61.6°C` simulated GB10 die (`0%` throttling), `57.5°C` MS-A2 CPU, `47.5°C` MS-A2 NVMe.

---

## 2. Fan P–Q Curve & Hydraulic Network Model

Fan operating points are solved by bisection at the intersection of manufacturer P–Q static-pressure curves and quadratic system impedance:

$$P_{\text{fan}}(Q) = P_{\max}\left[1 - \left(\frac{Q}{Q_{\max}}\right)^{1.65}\right] = \Delta P_{\text{sys}}(Q) + \Delta P_{\text{filter}}(Q)$$

### Reference Fan Parameters (`75%` PWM unless noted)
| Fan Model | Diameter × Depth | $Q_{\max}$ (`CFM`) | $P_{\max}$ (`Pa`) | Base Noise (`dBA`) | Used In |
| :--- | :---: | :---: | :---: | :---: | :--- |
| ARCTIC P8 PWM PST (`2×` per bay) | `80 × 25 mm` | `35.6` *(pair)* | `11.6` | `23.8` *(10-fan stack)* | `dgx_tower/`, `dgx_stack/ 1×` |
| Noctua NF-A12x25 | `120 × 25 mm` | `54.5` | `21.8` | `20.4` | Desktop reference |
| Phanteks T30 | `120 × 30 mm` | `71.0` | `31.5` | `23.2` | `dgx_stack/ 2×`, `4×` |
| Noctua NF-A14x25 G2 | `140 × 25 mm` | `84.5` | `24.6` | `21.5` | `dgx_stack/ 2×` |
| ARCTIC P14 Max | `140 × 27 mm` | `89.0` | `29.8` | `23.8` | Desktop evolution sweep |

For PWM speeds other than `75%`, fan affinity laws scale $Q_{\max} \propto (\text{PWM}/75)$ and $P_{\max} \propto (\text{PWM}/75)^2$.

In the desktop side-intake geometry, elbow and manifold minor loss coefficients follow Idelchik-style reductions from a sharp unguided `90°` turn ($K_{\text{elbow}} = 1.68$) down to $K_{\text{elbow}} \approx 0.48\text{–}0.51$ using curved turning vanes (`4` vanes) and a volute scroll. Useful cooling flow is $Q_{\text{useful}} = Q_{\text{total}}(1 - f_{\text{leak}})$.

---

## 3. Darcy–Forchheimer Porous-Media Dust Filter Model

Pressure drop across cut-to-fit washable open-cell reticulated polyurethane filter foam (`40 PPI` or `30 PPI`, nominal thickness $L = 9.4\text{ mm}$ or $5.0\text{ mm}$) is modeled using the Darcy–Forchheimer equation:

$$\Delta P_{\text{filter}} = (1 + 1.45\, d_{\text{load}})\left(\frac{\mu}{K}\, v_{\text{face}}\, L + \beta\, \rho\, v_{\text{face}}^2\, L\right)$$

where:
- Air properties at `24°C`: dynamic viscosity $\mu = 1.84 \times 10^{-5}\text{ Pa}\cdot\text{s}$, density $\rho = 1.184\text{ kg/m}^3$.
- Face velocity: $v_{\text{face}} = \dot{V} / A_{\text{face}}$ (e.g., $A_{\text{face}} = 2 \pi (0.038)^2 = 0.009073\text{ m}^2$ for dual `80 mm` bays in `dgx_tower/`).
- Reticulated PU foam permeability and inertial coefficients:
  - **`40 PPI`** (pore diameter $\approx 0.64\text{ mm}$, porosity $\varepsilon \approx 0.965$): $K = 1.35 \times 10^{-7}\text{ m}^2$, $\beta = 240\text{ m}^{-1}$.
  - **`30 PPI`** (pore diameter $\approx 0.85\text{ mm}$, porosity $\varepsilon \approx 0.972$): $K = 2.40 \times 10^{-7}\text{ m}^2$, $\beta = 155\text{ m}^{-1}$.
- **Dust loading factor:** $d_{\text{load}} = 0.0$ (clean) or $d_{\text{load}} = 0.5$ (`50%` dust loading, increasing pressure drop by `1.725×`).

Die-temperature shifts under reduced airflow $Q_{\text{op}}$ are anchored to the un-filtered operating point via bulk air enthalpy rise ($\dot{Q}/(\rho c_p \dot{V})$) plus convective resistance scaling $(Q_0 / Q_{\text{op}})^{0.32}(\mathrm{Nu}_0 / \mathrm{Nu})^{0.35}$.

---

## 4. Verifiable Rust CAD & Physics CI Engine (`engine/` / `dgx-ci`)

Every STL in `dgx_tower/stls/` and `dgx_stack/stls/` can be independently audited locally or in GitHub Actions using the deterministic Rust CI engine in [`engine/`](engine/):

```bash
# Run unit tests (synthetic cube, floating sphere, flat bridge, blocked pipe)
cargo test --release --manifest-path engine/Cargo.toml

# Run full geometry + physics verification and emit SHA-256-fingerprinted ci_report.json
cargo run --release --manifest-path engine/Cargo.toml -- verify-all --repo . --out ci_report.json

# Individual gates:
cargo run --release --manifest-path engine/Cargo.toml -- verify-geometry --repo .
cargo run --release --manifest-path engine/Cargo.toml -- verify-physics --repo .
cargo run --release --manifest-path engine/Cargo.toml -- verify-partners --repo .
```

The Rust engine (`f64` precision, `rayon`-parallelized) executes six deterministic checks directly on the shipped STL files:

1. **Manifold Integrity & SHA-256 Fingerprint (`src/stl.rs`):** Parses binary/ASCII STLs in `f64`, computes SHA-256 digests, checks watertightness via directed half-edge twin pairing, verifies positive enclosed volume (`cm³`) and estimated ASA mass, and validates pre-oriented build-plate seating (`Z_min ≈ 0.0 mm`, `+Z` print-up) and bed-envelope fit (`<= 250 mm` desktop; `<= 254 mm` 10-inch EIA rack standard width).
2. **`0.20 mm` Layer-by-Layer Slicer Zero-Support CI (`src/slicer_ci.rs`):** Slices every STL as-exported (`+Z` up, `Z = 0` build plate) at true FDM `0.20 mm` layer height using exact triangle-plane intersections rasterized onto a `0.25 mm` XY scanline grid:
   - **Floating mid-air island gate:** Runs 8-connected component labeling on every layer $k$; any component ($\ge 0.25\text{ mm}^2$) with zero contact to a `1-pixel` (`0.25 mm`) dilation of layer $k-1$ fails CI with exact `(Z, X, Y, area)` coordinates. Pass criterion: `0` floating islands.
   - **Thin-air cantilever / unsupported overhang gate:** Every solid pixel on layer $k$ must lie within $h_{\text{layer}} \tan(48^\circ) + 0.15\text{ mm}$ of solid plastic on layer $k-1$. Any layer exceeding `2.0 mm²` unsupported overhang fails CI with exact `(Z, area, bbox)`.
   - **Face-normal overhang histogram:** Bins triangle surface area (`cm²`) across `0–30°`, `30–45°`, `45–48°`, `48–60°`, and `> 60°` (where $\theta = \arcsin(-\hat{n} \cdot \hat{u})$ above the bed), alongside bed contact area (`cm²`).
3. **Water-Analog Channel Continuity & Stagnation Test (`src/fluid_thermal.rs`):** Voxelizes each enclosure STL (`dx = 2.0 mm`) with internal GB10 / MS-A2 solids and runs a 3D BFS flood-fill from intake to exhaust, verifying `100%` unobstructed fluid continuity, hydraulic diameter $D_h$, wetted chassis fraction, and dead-zone ratio.
4. **Voxelized Airflow & Darcy–Forchheimer `40 PPI` Filter Test (`src/fluid_thermal.rs`):** Solves 3D potential-pressure / viscous-drag flow coupled to real fan P–Q curves (`ARCTIC P8`, `NF-A14x25 G2`, `Phanteks T30`, `NF-A20`) with and without `40 PPI` porous media, reporting intake CFM, useful cooling CFM, parasitic leak `%`, filter $\Delta P$ (`Pa`), and velocity uniformity.
5. **3D CHT Thermal Saturation Test & Field Export (`src/fluid_thermal.rs`):** Solves 3D advection–diffusion plus calibrated $R_{jc}$ die temperature (`140 W` / `280 W` / `560 W` / `750 W` at `24°C` ambient) and exports mid-plane velocity, pressure, temperature, and solid-mask slices to `ci_artifacts/fields/*.json` for direct plotting and inspection.
6. **OEM Partner Fit & Per-Model Thermal Matrix (`src/partners.rs` + [`partner_models.json`](partner_models.json)):** Loads all published NVIDIA GB10 partner chassis envelopes (`W × D × H`, rubber foot height, SoC TDP) from `partner_models.json` and evaluates every GB10 enclosure (`1× Solo`, `2× Stackable`, `4× Quad`, `12U Tower GB10`) × every partner model (`36` total combinations, alongside `msa2_switch_head` and `tower_msa2` in the 6-enclosure physics suite):
   - **Exact STL Interference Gate:** Runs a 13-axis Akenine-Möller Separating Axis Theorem (SAT) triangle-vs-AABB test directly on the oriented enclosure STL triangles (`0` colliding triangles required per bay) and enforces `>= 0.20 mm` clearance margins in width (`ΔX`), rear-gate depth (`ΔY`), and vertical height (`ΔZ`).
   - **Per-Model 3D Fluid/Thermal Solve:** Stamps each partner model's exact chassis dimensions and under-foot clearance into the voxelized STL grid (`dx = 2.0 mm`) and executes the full water-analog BFS, Darcy–Forchheimer `40 PPI` airflow, and 3D CHT thermal solve, verifying `T_die < 85.0°C` both bare and under clean & `50%` dust-loaded `40 PPI` filtration.
