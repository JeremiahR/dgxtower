# Thermal & Aerodynamic GPU CHT Pipeline

CUDA-accelerated 3D finite-volume Conjugate Heat Transfer (CHT) and Darcy–Forchheimer airflow optimization scripts used to evolve the `DGX Stack` and `12U Tower` enclosures on the 4-node NVIDIA GB10 cluster (`spark-1..4`).

> **Note on Validation Status:** All thermal values produced by these solvers are 3D GPU CHT simulations (`24 °C` ambient, `140 W` continuous per GB10, `150–165 W` MS-A2, `85 °C` die throttle model) and have not yet been physically thermocouple-validated. Deterministic production CI verification is implemented in Rust (`engine/src/fluid_thermal.rs`).

## Scripts

| Script | Purpose | Target System |
| :--- | :--- | :--- |
| `evolve_all4_stack_100gen.py` | 100-generation × 24-population genetic 3D CHT + aerodynamic optimizer (`9,600` PDE solves across 4 GB10 GPUs) for Solo, Duo, Quad, and MS-A2+Switch Head-Unit, including empty-remote leakage and Quad fan shootouts. | Desktop Stack (`1×/2×/4×/Head`) |
| `evolve_100_gpu_cht.py` | 100-evolution 3D elliptic pressure-flow + upwind CHT optimizer (`64×64×48 = 196,608` voxels/design) benchmarking pressurized side-fan ducts against conventional side-pull reference ducts. | Desktop Stack (`2× Duo`) |
| `sim_stacking_thermals_gpu.py` | Multi-tier 3D GPU CHT stacking crosstalk simulator (`1×`, `1+1`, `2×`, `2+2`, `4×` monolith, `140 W`–`560 W`), modeling roof-to-foot conduction and rear buoyant plume entrainment. | Desktop Stack (Stacked) |
| `cuda_thermal_and_parts_integration.py` | Fast CUDA 3D CHT solver + GPU triangle-AABB collision audit verifying 12U Tower shrouds against all GB10 OEM partner footprints and cable-chase clearances. | 12U Tower (`750.1 W`) |

## Usage

Requires PyTorch with CUDA (`torch`) and `numpy`:

```bash
# Example: run multi-tier stacking simulation
python3 pipeline/thermal/sim_stacking_thermals_gpu.py

# Example: run 100-generation GA on a single module
python3 pipeline/thermal/evolve_all4_stack_100gen.py --module quad
```

For deterministic, dependency-free production verification of exported STLs (without CUDA), use the Rust engine:

```bash
cargo run --release --manifest-path engine/Cargo.toml -- verify-all --repo .
```
