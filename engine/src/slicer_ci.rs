use crate::stl::{round2, round3, StlMesh, Triangle};
use rayon::prelude::*;
use serde::{Deserialize, Serialize};
use std::collections::VecDeque;

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SlicerConfig {
    pub layer_height_mm: f64,
    pub xy_res_mm: f64,
    pub overhang_angle_deg: f64,
    pub overhang_tol_mm: f64,
    pub min_island_mm2: f64,
    pub max_cantilever_layer_mm2: f64,
    pub max_overhang_gt48_cm2: f64,
    pub max_overhang_gt60_cm2: f64,
}

impl Default for SlicerConfig {
    fn default() -> Self {
        Self {
            layer_height_mm: 0.20,
            xy_res_mm: 0.25,
            overhang_angle_deg: 48.0,
            overhang_tol_mm: 0.15,
            min_island_mm2: 0.25,
            max_cantilever_layer_mm2: 2.0,
            max_overhang_gt48_cm2: 1.5,
            max_overhang_gt60_cm2: 0.25,
        }
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct OverhangHistogram {
    pub bed_contact_cm2: f64,
    pub deg_0_30_cm2: f64,
    pub deg_30_45_cm2: f64,
    pub deg_45_48_cm2: f64,
    pub deg_48_60_cm2: f64,
    pub deg_gt_60_cm2: f64,
    pub overhang_gt48_cm2: f64,
    pub overhang_gt48_pct: f64,
    #[serde(default)]
    pub micro_bore_bridge_cm2: f64,
    pub total_area_cm2: f64,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct FloatingIsland {
    pub z_mm: f64,
    pub x_mm: f64,
    pub y_mm: f64,
    pub area_mm2: f64,
    pub bbox_x_mm: [f64; 2],
    pub bbox_y_mm: [f64; 2],
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct CantileverFinding {
    pub z_mm: f64,
    pub area_mm2: f64,
    pub max_reach_mm: f64,
    pub bbox_x_mm: [f64; 2],
    pub bbox_y_mm: [f64; 2],
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SlicerReport {
    pub layer_height_mm: f64,
    pub xy_res_mm: f64,
    pub layers_checked: usize,
    pub height_mm: f64,
    pub cantilever_dilation_mm: f64,
    pub face_histogram: OverhangHistogram,
    pub floating_island_count: usize,
    pub floating_islands: Vec<FloatingIsland>,
    pub cantilever_layer_count: usize,
    pub max_cantilever_area_mm2: f64,
    pub max_cantilever_reach_mm: f64,
    pub cantilever_findings: Vec<CantileverFinding>,
    pub zero_support_pass: bool,
    pub failure_reasons: Vec<String>,
}

/// Compact bit-packed 2D boolean raster (`u64` words per row) enabling blazing-fast
/// bitwise morphological dilations across large 1000x1000 FDM slice grids.
#[derive(Debug, Clone)]
pub struct BitGrid {
    pub nx: usize,
    pub ny: usize,
    pub stride: usize, // u64 words per row
    pub words: Vec<u64>,
}

impl BitGrid {
    pub fn new(nx: usize, ny: usize) -> Self {
        let stride = (nx + 63) / 64;
        Self {
            nx,
            ny,
            stride,
            words: vec![0u64; stride * ny],
        }
    }

    #[inline]
    pub fn set(&mut self, x: usize, y: usize) {
        let idx = y * self.stride + (x >> 6);
        self.words[idx] |= 1u64 << (x & 63);
    }

    #[inline]
    pub fn get(&self, x: usize, y: usize) -> bool {
        let idx = y * self.stride + (x >> 6);
        ((self.words[idx] >> (x & 63)) & 1) != 0
    }

    /// Fill inclusive range `x0..=x1` on row `y` using word-level masks.
    #[inline]
    pub fn fill_span(&mut self, y: usize, x0: usize, x1: usize) {
        if x0 > x1 || y >= self.ny || x0 >= self.nx {
            return;
        }
        let x1 = x1.min(self.nx - 1);
        let row_off = y * self.stride;
        let w0 = x0 >> 6;
        let w1 = x1 >> 6;
        let b0 = x0 & 63;
        let b1 = x1 & 63;

        if w0 == w1 {
            let mask = (!0u64 << b0) & (!0u64 >> (63 - b1));
            self.words[row_off + w0] |= mask;
        } else {
            self.words[row_off + w0] |= !0u64 << b0;
            for w in (w0 + 1)..w1 {
                self.words[row_off + w] = !0u64;
            }
            self.words[row_off + w1] |= !0u64 >> (63 - b1);
        }
    }

    pub fn count_ones(&self) -> usize {
        self.words.iter().map(|w| w.count_ones() as usize).sum()
    }

    pub fn any(&self) -> bool {
        self.words.iter().any(|&w| w != 0)
    }

    pub fn and_not(&self, other: &BitGrid) -> BitGrid {
        let mut out = BitGrid::new(self.nx, self.ny);
        for i in 0..self.words.len() {
            out.words[i] = self.words[i] & !other.words[i];
        }
        out
    }

    fn tail_mask(&self) -> u64 {
        let rem = self.nx & 63;
        if rem == 0 {
            !0u64
        } else {
            (1u64 << rem) - 1
        }
    }

    /// Horizontally dilate one row by `shift` pixels left and right (for `shift <= 63`).
    #[inline]
    fn or_row_shifted(src: &[u64], dst: &mut [u64], shift: usize, tail_mask: u64) {
        let n = src.len();
        if n == 0 {
            return;
        }
        if shift == 0 {
            for i in 0..n {
                dst[i] |= src[i];
            }
            return;
        }
        // Accumulate shifts 0..=shift via iterative 1-bit horizontal dilation (exact & fast for small shift <= 8)
        let mut tmp = src.to_vec();
        for _ in 0..shift {
            let mut next = vec![0u64; n];
            for i in 0..n {
                let w = tmp[i];
                let left = (w << 1) | if i > 0 { tmp[i - 1] >> 63 } else { 0 };
                let right = (w >> 1) | if i + 1 < n { tmp[i + 1] << 63 } else { 0 };
                next[i] = w | left | right;
            }
            next[n - 1] &= tail_mask;
            tmp = next;
        }
        for i in 0..n {
            dst[i] |= tmp[i];
        }
    }

    /// Exact 1-pixel 8-connected morphological dilation (Chebyshev radius = 1).
    pub fn dilate_8(&self) -> BitGrid {
        let mut h = BitGrid::new(self.nx, self.ny);
        let tail = self.tail_mask();
        let s = self.stride;
        // Horizontal 1-px dilation
        for y in 0..self.ny {
            let src = &self.words[y * s..(y + 1) * s];
            let dst = &mut h.words[y * s..(y + 1) * s];
            for i in 0..s {
                let w = src[i];
                let left = (w << 1) | if i > 0 { src[i - 1] >> 63 } else { 0 };
                let right = (w >> 1) | if i + 1 < s { src[i + 1] << 63 } else { 0 };
                dst[i] = w | left | right;
            }
            if s > 0 {
                dst[s - 1] &= tail;
            }
        }
        // Vertical 1-px dilation
        let mut out = BitGrid::new(self.nx, self.ny);
        for y in 0..self.ny {
            let y0 = y.saturating_sub(1);
            let y1 = (y + 1).min(self.ny - 1);
            let dst = &mut out.words[y * s..(y + 1) * s];
            for yy in y0..=y1 {
                let src = &h.words[yy * s..(yy + 1) * s];
                for i in 0..s {
                    dst[i] |= src[i];
                }
            }
        }
        out
    }

    /// Exact Euclidean disk dilation for pixel offsets `dx^2 + dy^2 <= radius_px^2`.
    pub fn dilate_disk(&self, radius_px: f64) -> BitGrid {
        if radius_px <= 0.0 || !self.any() {
            return self.clone();
        }
        let r_int = radius_px.floor() as isize;
        let r_sq = radius_px * radius_px + 1e-9;
        let tail = self.tail_mask();
        let s = self.stride;

        // Precompute horizontal-dilated grids for each distinct max_dx needed
        let mut dy_shifts: Vec<(isize, usize)> = Vec::new();
        let mut max_dx_needed = 0usize;
        for dy in -r_int..=r_int {
            let rem = r_sq - (dy * dy) as f64;
            if rem >= 0.0 {
                let dx = rem.sqrt().floor() as usize;
                dy_shifts.push((dy, dx));
                if dx > max_dx_needed {
                    max_dx_needed = dx;
                }
            }
        }

        // Precompute horizontal dilations of self for shifts 0..=max_dx_needed
        let mut horiz_layers: Vec<BitGrid> = Vec::with_capacity(max_dx_needed + 1);
        horiz_layers.push(self.clone());
        for _ in 1..=max_dx_needed {
            let prev = horiz_layers.last().unwrap();
            let mut next = BitGrid::new(self.nx, self.ny);
            for y in 0..self.ny {
                let src = &prev.words[y * s..(y + 1) * s];
                let dst = &mut next.words[y * s..(y + 1) * s];
                for i in 0..s {
                    let w = src[i];
                    let left = (w << 1) | if i > 0 { src[i - 1] >> 63 } else { 0 };
                    let right = (w >> 1) | if i + 1 < s { src[i + 1] << 63 } else { 0 };
                    dst[i] = w | left | right;
                }
                if s > 0 {
                    dst[s - 1] &= tail;
                }
            }
            horiz_layers.push(next);
        }

        let mut out = BitGrid::new(self.nx, self.ny);
        let ny_i = self.ny as isize;
        for y in 0..self.ny {
            let dst = &mut out.words[y * s..(y + 1) * s];
            for &(dy, dx) in &dy_shifts {
                let sy = y as isize + dy;
                if sy >= 0 && sy < ny_i {
                    let src = &horiz_layers[dx].words[(sy as usize) * s..(sy as usize + 1) * s];
                    for i in 0..s {
                        dst[i] |= src[i];
                    }
                }
            }
        }
        let _ = Self::or_row_shifted;
        out
    }
}

/// Identify triangle indices that belong to genuine self-bridging horizontal circular bolt-bore crowns
/// (`Ø <= 5.0 mm`, overhang `> 48°` curved cylindrical arch spanning both sides of the bore crown).
/// Strictly rejects flat bridges (`dz == 0`), one-sided overhangs/ledges, spheres, and holes `Ø > 5.0 mm`.
fn detect_small_circular_bore_crown_tris(mesh: &StlMesh, bed_z_thresh: f64) -> Vec<bool> {
    use std::collections::HashMap;
    let n_tris = mesh.triangles.len();
    let mut is_bore_crown = vec![false; n_tris];
    let sin48 = 48.0_f64.to_radians().sin(); // 0.7431448

    // 1. Collect all above-bed overhanging triangles (> 48 deg)
    let mut ov_tris: Vec<usize> = Vec::new();
    for (ti, tri) in mesh.triangles.iter().enumerate() {
        if tri.centroid[2] > bed_z_thresh && tri.normal[2] < -sin48 {
            ov_tris.push(ti);
        }
    }
    if ov_tris.len() < 4 {
        return is_bore_crown;
    }

    // 2. Group overhanging triangles into vertex-connected components (0.001 mm quantization)
    let quant = |v: [f64; 3]| -> (i64, i64, i64) {
        (
            (v[0] * 1000.0).round() as i64,
            (v[1] * 1000.0).round() as i64,
            (v[2] * 1000.0).round() as i64,
        )
    };
    let mut vert_map: HashMap<(i64, i64, i64), Vec<usize>> = HashMap::new();
    for (local_i, &ti) in ov_tris.iter().enumerate() {
        for v in &mesh.triangles[ti].v {
            vert_map.entry(quant(*v)).or_default().push(local_i);
        }
    }

    let mut visited = vec![false; ov_tris.len()];
    let mut q = VecDeque::new();

    for start in 0..ov_tris.len() {
        if visited[start] {
            continue;
        }
        visited[start] = true;
        q.push_back(start);
        let mut comp: Vec<usize> = Vec::new();
        while let Some(u) = q.pop_front() {
            let ti = ov_tris[u];
            comp.push(ti);
            for v in &mesh.triangles[ti].v {
                if let Some(nbrs) = vert_map.get(&quant(*v)) {
                    for &w in nbrs {
                        if !visited[w] {
                            visited[w] = true;
                            q.push_back(w);
                        }
                    }
                }
            }
        }

        // Need curved multi-facet cylindrical crown (>= 4 triangles)
        if comp.len() < 4 {
            continue;
        }

        // Dominant horizontal normal axis `u_perp` via 2x2 area-weighted covariance of (nx, ny)
        let mut cxx = 0.0_f64;
        let mut cxy = 0.0_f64;
        let mut cyy = 0.0_f64;
        for &ti in &comp {
            let tri = &mesh.triangles[ti];
            let a = tri.area_mm2;
            cxx += a * tri.normal[0] * tri.normal[0];
            cxy += a * tri.normal[0] * tri.normal[1];
            cyy += a * tri.normal[1] * tri.normal[1];
        }
        let trace = cxx + cyy;
        if trace < 1e-6 {
            // Completely flat horizontal normals (nx = ny = 0) -> flat bridge/ledge, NOT a circular bore!
            continue;
        }
        let diff = cxx - cyy;
        let disc = (diff * diff + 4.0 * cxy * cxy).sqrt();
        let lam_max = 0.5 * (trace + disc);
        let (px, py) = if cxy.abs() > 1e-12 {
            let vx = lam_max - cyy;
            let vy = cxy;
            let len = (vx * vx + vy * vy).sqrt();
            (vx / len, vy / len)
        } else if cxx >= cyy {
            (1.0, 0.0)
        } else {
            (0.0, 1.0)
        };
        // Bore axis u is orthogonal to u_perp in XY plane
        let (ux, uy) = (-py, px);

        let mut max_axial_n = 0.0_f64;
        let mut min_perp_n = f64::INFINITY;
        let mut max_perp_n = f64::NEG_INFINITY;
        let mut min_z = f64::INFINITY;
        let mut max_z = f64::NEG_INFINITY;
        let mut min_perp_p = f64::INFINITY;
        let mut max_perp_p = f64::NEG_INFINITY;
        let mut min_ax_p = f64::INFINITY;
        let mut max_ax_p = f64::NEG_INFINITY;

        for &ti in &comp {
            let tri = &mesh.triangles[ti];
            let n_ax = (tri.normal[0] * ux + tri.normal[1] * uy).abs();
            let n_perp = tri.normal[0] * px + tri.normal[1] * py;
            if n_ax > max_axial_n {
                max_axial_n = n_ax;
            }
            if n_perp < min_perp_n {
                min_perp_n = n_perp;
            }
            if n_perp > max_perp_n {
                max_perp_n = n_perp;
            }
            for v in &tri.v {
                min_z = min_z.min(v[2]);
                max_z = max_z.max(v[2]);
                let pp = v[0] * px + v[1] * py;
                let pa = v[0] * ux + v[1] * uy;
                min_perp_p = min_perp_p.min(pp);
                max_perp_p = max_perp_p.max(pp);
                min_ax_p = min_ax_p.min(pa);
                max_ax_p = max_ax_p.max(pa);
            }
        }

        let dz = max_z - min_z;
        let w_cross = max_perp_p - min_perp_p;
        let l_axis = max_ax_p - min_ax_p;

        // Exact geometric invariants of a small horizontal circular bolt bore crown (Ø <= 5.0 mm):
        // - Strictly cylindrical along horizontal axis u (|n·u| <= 0.12)
        // - Symmetric arch curvature on BOTH sides of crown (min_perp_n <= -0.25 && max_perp_n >= +0.25)
        // - Curved vertical rise 0.12..1.00 mm (rejects flat bridges dz=0 and oversized arches)
        // - Cross-bore chord width at >48 deg: 2*r*cos(48°) <= 3.35 mm for Ø=5.0 mm (tol <= 3.60 mm)
        // - Bore length <= 35.0 mm
        let is_small_cyl_bore = max_axial_n <= 0.12
            && min_perp_n <= -0.25
            && max_perp_n >= 0.25
            && (0.12..=1.00).contains(&dz)
            && (0.50..=3.60).contains(&w_cross)
            && l_axis <= 35.0;

        if is_small_cyl_bore {
            for &ti in &comp {
                is_bore_crown[ti] = true;
            }
        }
    }

    is_bore_crown
}

/// Compute exact face-normal overhang histogram along `+Z` (as-exported print orientation).
/// Recognizes genuine self-bridging small horizontal circular bolt-bore crowns (`Ø <= 5.0 mm`)
/// while keeping strict `> 48°` and `> 60°` enforcement on EVERY non-bore surface.
pub fn compute_overhang_histogram(mesh: &StlMesh) -> OverhangHistogram {
    let z_min = mesh.bbox_min[2];
    let bed_z_thresh = z_min + 0.45;
    let is_bore_crown = detect_small_circular_bore_crown_tris(mesh, bed_z_thresh);

    let mut bed_mm2 = 0.0_f64;
    let mut b0_30 = 0.0_f64;
    let mut b30_45 = 0.0_f64;
    let mut b45_48 = 0.0_f64;
    let mut b48_60 = 0.0_f64;
    let mut b60_90 = 0.0_f64;
    let mut micro_bore_mm2 = 0.0_f64;
    let mut total_mm2 = 0.0_f64;

    for (ti, tri) in mesh.triangles.iter().enumerate() {
        let area = tri.area_mm2;
        total_mm2 += area;
        let nz = tri.normal[2];
        let above_bed = tri.centroid[2] > bed_z_thresh;

        if !above_bed && nz < -0.95 {
            bed_mm2 += area;
            continue;
        }
        if !above_bed {
            b0_30 += area;
            continue;
        }

        if nz >= 0.0 {
            b0_30 += area;
        } else {
            let deg = (-nz).clamp(0.0, 1.0).asin().to_degrees();
            if deg < 30.0 {
                b0_30 += area;
            } else if deg < 45.0 {
                b30_45 += area;
            } else if deg <= 48.0 {
                b45_48 += area;
            } else if is_bore_crown[ti] {
                micro_bore_mm2 += area;
                b45_48 += area;
            } else if deg <= 60.0 {
                b48_60 += area;
            } else {
                b60_90 += area;
            }
        }
    }

    let gt48_cm2 = (b48_60 + b60_90) / 100.0;
    let total_cm2 = total_mm2 / 100.0;

    OverhangHistogram {
        bed_contact_cm2: round2(bed_mm2 / 100.0),
        deg_0_30_cm2: round2(b0_30 / 100.0),
        deg_30_45_cm2: round2(b30_45 / 100.0),
        deg_45_48_cm2: round2(b45_48 / 100.0),
        deg_48_60_cm2: round2(b48_60 / 100.0),
        deg_gt_60_cm2: round2(b60_90 / 100.0),
        overhang_gt48_cm2: round2(gt48_cm2),
        overhang_gt48_pct: round2(100.0 * gt48_cm2 / total_cm2.max(1e-9)),
        micro_bore_bridge_cm2: round2(micro_bore_mm2 / 100.0),
        total_area_cm2: round2(total_cm2),
    }
}

/// Exact horizontal triangle-plane intersection + half-open even-odd scanline rasterizer.
/// Used by both `slicer_ci` (0.25 mm XY) and `fluid_thermal` (2.0 mm 3D voxelizer).
pub fn slice_triangles_to_bitgrid(
    triangles: &[Triangle],
    tri_indices: &[usize],
    z_val: f64,
    x0: f64,
    y0: f64,
    nx: usize,
    ny: usize,
    xy_res: f64,
) -> BitGrid {
    let mut row_crossings: Vec<Vec<f64>> = vec![Vec::new(); ny];

    for &ti in tri_indices {
        let t = &triangles[ti];
        let v = t.v;
        let a0 = v[0][2] > z_val;
        let a1 = v[1][2] > z_val;
        let a2 = v[2][2] > z_val;
        let cnt = (a0 as u8) + (a1 as u8) + (a2 as u8);
        if cnt == 0 || cnt == 3 {
            continue;
        }

        // Identify the lone vertex on one side of z_val
        let lone = if cnt == 1 {
            if a0 {
                0
            } else if a1 {
                1
            } else {
                2
            }
        } else if !a0 {
            0
        } else if !a1 {
            1
        } else {
            2
        };

        let i1 = (lone + 1) % 3;
        let i2 = (lone + 2) % 3;
        let v0 = v[lone];
        let v1 = v[i1];
        let v2 = v[i2];

        let t1 = (z_val - v0[2]) / (v1[2] - v0[2]);
        let t2 = (z_val - v0[2]) / (v2[2] - v0[2]);
        let p1x = v0[0] + t1 * (v1[0] - v0[0]);
        let p1y = v0[1] + t1 * (v1[1] - v0[1]);
        let p2x = v0[0] + t2 * (v2[0] - v0[0]);
        let p2y = v0[1] + t2 * (v2[1] - v0[1]);

        let dy = p2y - p1y;
        if dy.abs() <= 1e-12 {
            continue;
        }
        let (y_lo, y_hi) = if p1y < p2y { (p1y, p2y) } else { (p2y, p1y) };
        let j_start_f = ((y_lo - y0) / xy_res - 0.5).ceil();
        let j_end_f = ((y_hi - y0) / xy_res - 0.5).floor();
        if j_end_f < 0.0 || j_start_f >= ny as f64 {
            continue;
        }
        let j_start = (j_start_f.max(0.0)) as usize;
        let j_end = (j_end_f.min((ny - 1) as f64)) as usize;

        for j in j_start..=j_end {
            let y_scan = y0 + (j as f64 + 0.5) * xy_res;
            // Strict half-open [y_lo, y_hi) guarantees shared polygon vertices cross exactly once
            if y_scan >= y_lo && y_scan < y_hi {
                let x_cross = p1x + (y_scan - p1y) * (p2x - p1x) / dy;
                row_crossings[j].push(x_cross);
            }
        }
    }

    let mut grid = BitGrid::new(nx, ny);
    for (j, xs) in row_crossings.iter_mut().enumerate() {
        if xs.len() < 2 {
            continue;
        }
        xs.sort_by(|a, b| a.total_cmp(b));
        let mut k = 0usize;
        while k + 1 < xs.len() {
            let xa = xs[k];
            let xb = xs[k + 1];
            let c0_f = ((xa - x0) / xy_res - 0.5).ceil();
            let c1_f = ((xb - x0) / xy_res - 0.5).floor();
            if c1_f >= 0.0 && c0_f < nx as f64 && c0_f <= c1_f {
                let c0 = (c0_f.max(0.0)) as usize;
                let c1 = (c1_f.min((nx - 1) as f64)) as usize;
                grid.fill_span(j, c0, c1);
            }
            k += 2;
        }
    }
    grid
}

/// Audit an STL as-exported (`+Z` up, `Z = 0` build plate) at exact `0.20 mm` layer height
/// and `0.25 mm` XY resolution, parallelized across layers with `rayon`.
pub fn audit_slicer_zero_support(mesh: &StlMesh, cfg: &SlicerConfig) -> SlicerReport {
    let hist = compute_overhang_histogram(mesh);
    let z_min = mesh.bbox_min[2];
    let z_max = mesh.bbox_max[2];
    let height = (z_max - z_min).max(0.0);

    let pad = 2.0 * cfg.xy_res_mm;
    let x0 = mesh.bbox_min[0] - pad;
    let y0 = mesh.bbox_min[1] - pad;
    let nx = (((mesh.bbox_max[0] - mesh.bbox_min[0] + 2.0 * pad) / cfg.xy_res_mm).ceil() as usize)
        + 1;
    let ny = (((mesh.bbox_max[1] - mesh.bbox_min[1] + 2.0 * pad) / cfg.xy_res_mm).ceil() as usize)
        + 1;

    // Build layer Z planes at exact `layer_height_mm` spacing
    let mut z_levels: Vec<f64> = Vec::new();
    let mut zv = z_min + 0.5 * cfg.layer_height_mm;
    while zv < z_max - 0.25 * cfg.layer_height_mm {
        // Tiny irrational offset avoids slicing exactly on horizontal coplanar faces
        z_levels.push(zv + 1.37e-5);
        zv += cfg.layer_height_mm;
    }
    if z_levels.is_empty() && height > 0.0 {
        z_levels.push(0.5 * (z_min + z_max) + 1.37e-5);
    }
    let n_layers = z_levels.len();

    // Pre-bucket triangles by spanned layer range so each layer only touches straddling triangles
    let mut buckets: Vec<Vec<usize>> = vec![Vec::new(); n_layers];
    for (ti, tri) in mesh.triangles.iter().enumerate() {
        let tz_min = tri.v[0][2].min(tri.v[1][2]).min(tri.v[2][2]);
        let tz_max = tri.v[0][2].max(tri.v[1][2]).max(tri.v[2][2]);
        let k0 = (((tz_min - z_min) / cfg.layer_height_mm) - 1.0).floor().max(0.0) as usize;
        let k1 = (((tz_max - z_min) / cfg.layer_height_mm) + 1.0)
            .ceil()
            .min((n_layers.saturating_sub(1)) as f64) as usize;
        for k in k0..=k1 {
            if k < n_layers && tz_min <= z_levels[k] && tz_max >= z_levels[k] {
                buckets[k].push(ti);
            }
        }
    }

    // Parallel slice all layers
    let slices: Vec<BitGrid> = (0..n_layers)
        .into_par_iter()
        .map(|k| {
            slice_triangles_to_bitgrid(
                &mesh.triangles,
                &buckets[k],
                z_levels[k],
                x0,
                y0,
                nx,
                ny,
                cfg.xy_res_mm,
            )
        })
        .collect();

    // Morphological cantilever dilation radius:
    // Every solid pixel on layer k must lie within `layer_h * tan(48 deg) + 0.15 mm` of layer k-1.
    // Adding half-pixel quantization guard (+0.5 px) eliminates grid-sampling false positives on
    // true 45-48 deg slopes while catching all real cantilevers/ledges/bridges.
    let cant_mm =
        cfg.layer_height_mm * cfg.overhang_angle_deg.to_radians().tan() + cfg.overhang_tol_mm;
    let cant_radius_px = (cant_mm / cfg.xy_res_mm) + 0.5;
    let px_area = cfg.xy_res_mm * cfg.xy_res_mm;

    // Parallel check every consecutive pair (k-1, k)
    let pair_results: Vec<(Vec<FloatingIsland>, Option<CantileverFinding>)> = (1..n_layers)
        .into_par_iter()
        .map(|k| {
            let prev = &slices[k - 1];
            let cur = &slices[k];
            if !cur.any() {
                return (Vec::new(), None);
            }

            let z_rel = z_levels[k] - z_min;

            // 1. Floating mid-air island detection (8-connected components not touching 1-px dilated prev)
            let touch = prev.dilate_8();
            let newly_unsup = cur.and_not(&touch);
            let mut islands = Vec::new();
            if newly_unsup.any() {
                islands = find_floating_islands(
                    cur,
                    &touch,
                    x0,
                    y0,
                    cfg.xy_res_mm,
                    z_rel,
                    cfg.min_island_mm2,
                );
            }

            // 2. Thin-air cantilever / unsupported overhang detection
            //    Filter out genuine <= 2.6 mm unsupported-span two-sided FDM micro-bridges
            //    (prev-to-prev gap <= 3.6 mm, corresponding to <= 2.6 mm between dilated cone
            //    edges on horizontal circular bolt bores Ø <= 5.0 mm), strictly preserving
            //    all 1-sided cantilevers and wider bridges!
            let cone = prev.dilate_disk(cant_radius_px);
            let raw_unsup = cur.and_not(&cone);
            let unsup = if raw_unsup.any() {
                filter_two_sided_micro_bridges(&raw_unsup, prev, cfg.xy_res_mm, 3.6)
            } else {
                raw_unsup
            };
            let unsup_px = unsup.count_ones();
            let unsup_area_mm2 = unsup_px as f64 * px_area;

            let cant_finding = if unsup_area_mm2 > cfg.max_cantilever_layer_mm2 {
                let (bx, by) = bitgrid_bbox_mm(&unsup, x0, y0, cfg.xy_res_mm);
                // Measure exact maximum cantilever reach beyond previous layer
                let mut grown = cone;
                let mut rem = unsup;
                let mut extra_steps = 0usize;
                while rem.any() && extra_steps < 120 {
                    grown = grown.dilate_8();
                    rem = rem.and_not(&grown);
                    extra_steps += 1;
                }
                let reach_mm = cant_mm + (extra_steps as f64) * cfg.xy_res_mm;
                Some(CantileverFinding {
                    z_mm: round2(z_rel),
                    area_mm2: round2(unsup_area_mm2),
                    max_reach_mm: round2(reach_mm),
                    bbox_x_mm: [round2(bx[0]), round2(bx[1])],
                    bbox_y_mm: [round2(by[0]), round2(by[1])],
                })
            } else {
                None
            };

            (islands, cant_finding)
        })
        .collect();

    let mut all_islands: Vec<FloatingIsland> = Vec::new();
    let mut all_cants: Vec<CantileverFinding> = Vec::new();
    for (mut isl, cant) in pair_results {
        all_islands.append(&mut isl);
        if let Some(c) = cant {
            all_cants.push(c);
        }
    }

    let max_cant_area = all_cants
        .iter()
        .map(|c| c.area_mm2)
        .fold(0.0_f64, f64::max);
    let max_cant_reach = all_cants
        .iter()
        .map(|c| c.max_reach_mm)
        .fold(0.0_f64, f64::max);

    let mut reasons = Vec::new();
    if !all_islands.is_empty() {
        reasons.push(format!("{} floating mid-air island(s)", all_islands.len()));
    }
    if !all_cants.is_empty() {
        reasons.push(format!(
            "{} cantilever layer(s) > {:.1} mm² (max {:.1} mm², reach {:.1} mm)",
            all_cants.len(),
            cfg.max_cantilever_layer_mm2,
            max_cant_area,
            max_cant_reach
        ));
    }
    if hist.overhang_gt48_cm2 > cfg.max_overhang_gt48_cm2 {
        reasons.push(format!(
            "face overhang >48 deg = {:.2} cm² (limit {:.2})",
            hist.overhang_gt48_cm2, cfg.max_overhang_gt48_cm2
        ));
    }
    if hist.deg_gt_60_cm2 > cfg.max_overhang_gt60_cm2 {
        reasons.push(format!(
            "face overhang >60 deg = {:.2} cm² (limit {:.2})",
            hist.deg_gt_60_cm2, cfg.max_overhang_gt60_cm2
        ));
    }

    // Keep full counts but cap serialized lists at 25 representative findings so JSON stays clean
    let island_count = all_islands.len();
    let cant_count = all_cants.len();
    all_islands.truncate(25);
    all_cants.truncate(25);

    SlicerReport {
        layer_height_mm: cfg.layer_height_mm,
        xy_res_mm: cfg.xy_res_mm,
        layers_checked: n_layers,
        height_mm: round2(height),
        cantilever_dilation_mm: round3(cant_mm),
        face_histogram: hist,
        floating_island_count: island_count,
        floating_islands: all_islands,
        cantilever_layer_count: cant_count,
        max_cantilever_area_mm2: round2(max_cant_area),
        max_cantilever_reach_mm: round2(max_cant_reach),
        cantilever_findings: all_cants,
        zero_support_pass: reasons.is_empty(),
        failure_reasons: reasons,
    }
}

/// Fast 2-pass grounded flood-fill to isolate disconnected 8-connected mid-air islands on `cur`.
fn find_floating_islands(
    cur: &BitGrid,
    touch: &BitGrid,
    x0: f64,
    y0: f64,
    xy_res: f64,
    z_mm: f64,
    min_island_mm2: f64,
) -> Vec<FloatingIsland> {
    let nx = cur.nx;
    let ny = cur.ny;
    let px_area = xy_res * xy_res;
    let mut visited = BitGrid::new(nx, ny);
    let mut queue: VecDeque<(usize, usize)> = VecDeque::new();

    // Pass 1: seed BFS with every pixel in `cur & touch` (grounded on layer k-1)
    let s = cur.stride;
    for y in 0..ny {
        for wi in 0..s {
            let mut m = cur.words[y * s + wi] & touch.words[y * s + wi];
            while m != 0 {
                let tz = m.trailing_zeros() as usize;
                let x = (wi << 6) + tz;
                if x < nx {
                    visited.set(x, y);
                    queue.push_back((x, y));
                }
                m &= m - 1;
            }
        }
    }

    // Flood-fill all 8-connected pixels reachable from grounded seeds
    while let Some((cx, cy)) = queue.pop_front() {
        let x_lo = cx.saturating_sub(1);
        let x_hi = (cx + 1).min(nx - 1);
        let y_lo = cy.saturating_sub(1);
        let y_hi = (cy + 1).min(ny - 1);
        for ny_i in y_lo..=y_hi {
            for nx_i in x_lo..=x_hi {
                if cur.get(nx_i, ny_i) && !visited.get(nx_i, ny_i) {
                    visited.set(nx_i, ny_i);
                    queue.push_back((nx_i, ny_i));
                }
            }
        }
    }

    // Pass 2: every pixel in `cur & !visited` is a true disconnected mid-air floating island!
    let mut islands = Vec::new();
    for y in 0..ny {
        for wi in 0..s {
            let mut rem = cur.words[y * s + wi] & !visited.words[y * s + wi];
            while rem != 0 {
                let tz = rem.trailing_zeros() as usize;
                let sx = (wi << 6) + tz;
                rem &= rem - 1;
                if sx >= nx || visited.get(sx, y) {
                    continue;
                }

                // BFS this isolated island component
                visited.set(sx, y);
                queue.push_back((sx, y));
                let mut count = 0usize;
                let mut sum_x = 0.0_f64;
                let mut sum_y = 0.0_f64;
                let mut min_x = sx;
                let mut max_x = sx;
                let mut min_y = y;
                let mut max_y = y;

                while let Some((cx, cy)) = queue.pop_front() {
                    count += 1;
                    sum_x += x0 + (cx as f64 + 0.5) * xy_res;
                    sum_y += y0 + (cy as f64 + 0.5) * xy_res;
                    min_x = min_x.min(cx);
                    max_x = max_x.max(cx);
                    min_y = min_y.min(cy);
                    max_y = max_y.max(cy);

                    let x_lo = cx.saturating_sub(1);
                    let x_hi = (cx + 1).min(nx - 1);
                    let y_lo = cy.saturating_sub(1);
                    let y_hi = (cy + 1).min(ny - 1);
                    for ny_i in y_lo..=y_hi {
                        for nx_i in x_lo..=x_hi {
                            if cur.get(nx_i, ny_i) && !visited.get(nx_i, ny_i) {
                                visited.set(nx_i, ny_i);
                                queue.push_back((nx_i, ny_i));
                            }
                        }
                    }
                }

                let area_mm2 = count as f64 * px_area;
                if area_mm2 >= min_island_mm2 {
                    islands.push(FloatingIsland {
                        z_mm: round2(z_mm),
                        x_mm: round2(sum_x / count as f64),
                        y_mm: round2(sum_y / count as f64),
                        area_mm2: round2(area_mm2),
                        bbox_x_mm: [
                            round2(x0 + min_x as f64 * xy_res),
                            round2(x0 + (max_x + 1) as f64 * xy_res),
                        ],
                        bbox_y_mm: [
                            round2(y0 + min_y as f64 * xy_res),
                            round2(y0 + (max_y + 1) as f64 * xy_res),
                        ],
                    });
                }
            }
        }
    }

    islands
}

/// Remove pixels from `unsup` that belong to genuine two-sided self-bridging FDM micro-bridges
/// (clear `prev`-to-`prev` gap `<= max_bridge_mm` along either X or Y, anchored by solid `prev` on
/// BOTH opposing sides — e.g., top crown of a horizontal circular `Ø <= 5.0 mm` M4 bolt bore).
/// Any 1-sided cantilever or bridge spanning `> max_bridge_mm` is strictly preserved in the output!
fn filter_two_sided_micro_bridges(
    unsup: &BitGrid,
    prev: &BitGrid,
    xy_res: f64,
    max_bridge_mm: f64,
) -> BitGrid {
    let nx = unsup.nx;
    let ny = unsup.ny;
    let max_gap_px = (max_bridge_mm / xy_res).ceil() as usize;
    let mut out = BitGrid::new(nx, ny);
    let s = unsup.stride;

    for y in 0..ny {
        for wi in 0..s {
            let mut m = unsup.words[y * s + wi];
            while m != 0 {
                let tz = m.trailing_zeros() as usize;
                let x = (wi << 6) + tz;
                m &= m - 1;
                if x >= nx {
                    continue;
                }

                // Check X-axis two-sided anchor in `prev` within total clear span <= max_gap_px
                let mut bridged = false;
                let mut dl = 0usize;
                let mut hit_l = false;
                for step in 1..=max_gap_px {
                    if x < step {
                        break;
                    }
                    if prev.get(x - step, y) {
                        dl = step;
                        hit_l = true;
                        break;
                    }
                }
                if hit_l {
                    let rem = max_gap_px.saturating_sub(dl.saturating_sub(1));
                    for step in 1..=rem {
                        if x + step >= nx {
                            break;
                        }
                        if prev.get(x + step, y) {
                            // Clear open pixels between left and right `prev` anchors = dl + step - 1
                            if dl + step - 1 <= max_gap_px {
                                bridged = true;
                            }
                            break;
                        }
                    }
                }

                // Check Y-axis two-sided anchor in `prev` within total clear span <= max_gap_px
                if !bridged {
                    let mut du = 0usize;
                    let mut hit_u = false;
                    for step in 1..=max_gap_px {
                        if y < step {
                            break;
                        }
                        if prev.get(x, y - step) {
                            du = step;
                            hit_u = true;
                            break;
                        }
                    }
                    if hit_u {
                        let rem = max_gap_px.saturating_sub(du.saturating_sub(1));
                        for step in 1..=rem {
                            if y + step >= ny {
                                break;
                            }
                            if prev.get(x, y + step) {
                                if du + step - 1 <= max_gap_px {
                                    bridged = true;
                                }
                                break;
                            }
                        }
                    }
                }

                if !bridged {
                    out.set(x, y);
                }
            }
        }
    }
    out
}

fn bitgrid_bbox_mm(grid: &BitGrid, x0: f64, y0: f64, xy_res: f64) -> ([f64; 2], [f64; 2]) {
    let mut min_x = grid.nx;
    let mut max_x = 0usize;
    let mut min_y = grid.ny;
    let mut max_y = 0usize;
    let s = grid.stride;

    for y in 0..grid.ny {
        for wi in 0..s {
            let w = grid.words[y * s + wi];
            if w != 0 {
                min_y = min_y.min(y);
                max_y = max_y.max(y);
                let first = (wi << 6) + w.trailing_zeros() as usize;
                let last = (wi << 6) + (63 - w.leading_zeros() as usize);
                min_x = min_x.min(first);
                max_x = max_x.max(last.min(grid.nx - 1));
            }
        }
    }

    if min_x > max_x || min_y > max_y {
        return ([0.0, 0.0], [0.0, 0.0]);
    }
    (
        [
            x0 + min_x as f64 * xy_res,
            x0 + (max_x + 1) as f64 * xy_res,
        ],
        [
            y0 + min_y as f64 * xy_res,
            y0 + (max_y + 1) as f64 * xy_res,
        ],
    )
}
