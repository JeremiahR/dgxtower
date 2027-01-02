# Engineering & 3D-Printing Learnings (`v2.5.2`)

> [← Home](../README.md) · [Desktop Stack](DESKTOP_STACK.md) · [12U Rack](TOWER_12U.md) · [Thermals & OEM](THERMALS_AND_OEM.md) · [Learnings](ENGINEERING_LEARNINGS.md) · [Gallery](GALLERY_AND_MEDIA.md) · [Architecture & CI](ARCHITECTURE_AND_CI.md) · [Changelog](CHANGELOG.md)

Practical hardware, FDM printability, and CAD-CI lessons learned while auditing, slicing, and iterating on DGX Tower builds after `v2.5`.

---

## 1. Never Pierce a Pressurized Plenum Wall for Exterior Mounts

- Punching through-holes or keyhole slots into a pressurized intake plenum wall creates direct static-pressure air leaks before air reaches the compute fins.
- **Fix:** Keep the inner intake wall 100% solid (`>= 2.6–4.0 mm` sealed plastic) and add solid exterior cladding (`+4.2` to `+6.2 mm`) for any blind exterior mounts, extending the front bezel and filter guard by the exact same offset so seams stay dead-flush.

## 2. Prefer Symmetric Universal Gravity Cleats Over Thin Flexures

- Thin compliant snap-fit cantilevers (`~1.2–1.5 mm`) are sensitive to printer extrusion multiplier and third-party print-service tolerances.
- **Fix:** Use identical chunky `45°` drop-in gravity cleats at both top and bottom corners (`1` universal clip SKU, solid `>= 2.25 mm` shank, zero fragile flexures). In vertical stacks, the upper chassis sits `~0.6 mm` above the panel below, physically preventing accidental upward unseating.

## 3. Cap Blind Pockets with Knife-Edge `45°` Gables for True `0.00 cm²` Overhangs

- Running our `0.20 mm` Rust `slicer_ci` audit on blind pockets revealed that flat horizontal pocket ceilings (`90°`) create `4–21 cm²` of unsupported bridges and cantilever layers when printed flat on `Z = 0`.
- **Fix:** Replace every flat blind-pocket ceiling with a `45°` pitched gable roof meeting at a sharp knife-edge apex (`0.0 mm` flat cap). Overhang area drops from `>20 cm²` to **`0.00 cm²`** with **`0` cantilever layers** — print shops never need to dig supports out of blind pockets.

## 4. One Fan Controller (`NA-FC1`) Per 3-Tier Stack

- Every Desktop STL folder ships with a matching `NA-FC1` rear clip so standalone units work out of the box, **but a 3-tier tower only needs one `NA-FC1` controller on the bottom unit** paired with a simple 3-way 4-pin PWM splitter.
- Keeping a single dial at the base cleans up rear cable routing and synchronizes all three `Phanteks T30-120` fans at one uniform acoustic tone.

## 5. Audit Multi-Shell Rear Gates Before Sending to a Print Shop

- Always verify `shells == 1` (single connected component) alongside `is_watertight == True`. A mesh can be 100% watertight while still containing thin disconnected louvers or floating ribs that detach after slicing.
- Bridging thin horizontal louvers onto the flat rear bed spine guarantees `shells == 1` with zero added supports.

## 6. Always Add Negative Regression Guards to CAD Integration Tests

- Positive-only assembly tests can silently miss missing fasteners (`NO_JOIN`), plenum-piercing keyholes (`AIR_LEAK_THROUGH_HOLE`), or blocked drop-in paths (`BAD_GRAVITY_JOIN`).
- Every mechanical join test should include synthetic negative cases that deliberately inject an unjoined slab, a pierced wall, and a colliding drop-in trajectory — and assert that CI rejects all three.
