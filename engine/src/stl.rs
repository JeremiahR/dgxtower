use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};
use std::collections::{HashMap, VecDeque};
use std::fs;
use std::path::Path;

pub type Vec3 = [f64; 3];

#[inline]
pub fn v_sub(a: Vec3, b: Vec3) -> Vec3 {
    [a[0] - b[0], a[1] - b[1], a[2] - b[2]]
}

#[inline]
pub fn v_add(a: Vec3, b: Vec3) -> Vec3 {
    [a[0] + b[0], a[1] + b[1], a[2] + b[2]]
}

#[inline]
pub fn v_scale(a: Vec3, s: f64) -> Vec3 {
    [a[0] * s, a[1] * s, a[2] * s]
}

#[inline]
pub fn v_cross(a: Vec3, b: Vec3) -> Vec3 {
    [
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    ]
}

#[inline]
pub fn v_dot(a: Vec3, b: Vec3) -> f64 {
    a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
}

#[inline]
pub fn v_norm(a: Vec3) -> f64 {
    v_dot(a, a).sqrt()
}

#[derive(Debug, Clone)]
pub struct Triangle {
    pub v: [Vec3; 3],
    pub normal: Vec3,
    pub area_mm2: f64,
    pub centroid: Vec3,
}

impl Triangle {
    pub fn new(v0: Vec3, v1: Vec3, v2: Vec3) -> Self {
        let e1 = v_sub(v1, v0);
        let e2 = v_sub(v2, v0);
        let c = v_cross(e1, e2);
        let len = v_norm(c);
        let normal = if len > 1e-18 {
            v_scale(c, 1.0 / len)
        } else {
            [0.0, 0.0, 0.0]
        };
        let area_mm2 = 0.5 * len;
        let centroid = [
            (v0[0] + v1[0] + v2[0]) / 3.0,
            (v0[1] + v1[1] + v2[1]) / 3.0,
            (v0[2] + v1[2] + v2[2]) / 3.0,
        ];
        Self {
            v: [v0, v1, v2],
            normal,
            area_mm2,
            centroid,
        }
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct BedFitReport {
    pub fits_250mm_straight: bool,
    pub fits_250mm_diag: bool,
    pub fits_256mm_straight: bool,
    pub bed_fit_ok: bool,
    pub note: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ManifoldSummary {
    pub triangles: usize,
    pub unique_vertices: usize,
    pub watertight: bool,
    pub boundary_edges: usize,
    pub non_manifold_edges: usize,
    pub mismatched_winding_edges: usize,
    pub connected_shells: usize,
    pub bbox_min_mm: [f64; 3],
    pub bbox_max_mm: [f64; 3],
    pub extents_mm: [f64; 3],
    pub z_min_mm: f64,
    pub pre_oriented_z0: bool,
    pub volume_cm3: f64,
    pub surface_area_cm2: f64,
    pub est_asa_solid_mass_g: f64,
    pub est_asa_fdm_mass_g: f64,
    pub bed_fit: BedFitReport,
}

#[derive(Debug, Clone)]
pub struct StlMesh {
    pub name: String,
    pub sha256: String,
    pub triangles: Vec<Triangle>,
    pub bbox_min: Vec3,
    pub bbox_max: Vec3,
    pub extents: Vec3,
    pub volume_mm3: f64,
    pub surface_area_mm2: f64,
    pub unique_vertices: usize,
    pub boundary_edges: usize,
    pub non_manifold_edges: usize,
    pub mismatched_winding_edges: usize,
    pub connected_shells: usize,
    pub watertight: bool,
}

impl StlMesh {
    pub fn load(path: &Path) -> Result<Self, String> {
        let bytes = fs::read(path)
            .map_err(|e| format!("Failed to read STL {}: {}", path.display(), e))?;
        let mut hasher = Sha256::new();
        hasher.update(&bytes);
        let sha256 = format!("{:x}", hasher.finalize());

        let name = path
            .file_name()
            .and_then(|s| s.to_str())
            .unwrap_or("unknown.stl")
            .to_string();

        let raw_tris = parse_stl_bytes(&bytes)
            .map_err(|e| format!("Failed to parse STL {}: {}", path.display(), e))?;

        let mut mesh = Self::from_triangles(name, raw_tris);
        mesh.sha256 = sha256;
        Ok(mesh)
    }

    pub fn from_triangles(name: String, raw_tris: Vec<[Vec3; 3]>) -> Self {
        let mut triangles = Vec::with_capacity(raw_tris.len());
        let mut bmin = [f64::INFINITY; 3];
        let mut bmax = [f64::NEG_INFINITY; 3];
        let mut signed_vol6 = 0.0_f64;
        let mut total_area = 0.0_f64;

        for [v0, v1, v2] in raw_tris {
            for v in &[v0, v1, v2] {
                for axis in 0..3 {
                    if v[axis] < bmin[axis] {
                        bmin[axis] = v[axis];
                    }
                    if v[axis] > bmax[axis] {
                        bmax[axis] = v[axis];
                    }
                }
            }
            signed_vol6 += v_dot(v0, v_cross(v1, v2));
            let tri = Triangle::new(v0, v1, v2);
            total_area += tri.area_mm2;
            triangles.push(tri);
        }

        if triangles.is_empty() {
            bmin = [0.0; 3];
            bmax = [0.0; 3];
        }

        let extents = [bmax[0] - bmin[0], bmax[1] - bmin[1], bmax[2] - bmin[2]];
        let volume_mm3 = signed_vol6 / 6.0;

        let (unique_vertices, boundary_edges, non_manifold_edges, mismatched_winding_edges, connected_shells) =
            check_manifold_winding(&triangles);

        let watertight = !triangles.is_empty()
            && boundary_edges == 0
            && non_manifold_edges == 0
            && mismatched_winding_edges == 0
            && volume_mm3 > 0.0;

        Self {
            name,
            sha256: String::new(),
            triangles,
            bbox_min: bmin,
            bbox_max: bmax,
            extents,
            volume_mm3,
            surface_area_mm2: total_area,
            unique_vertices,
            boundary_edges,
            non_manifold_edges,
            mismatched_winding_edges,
            connected_shells,
            watertight,
        }
    }

    pub fn transformed<F: Fn(Vec3) -> Vec3>(&self, f: F) -> Self {
        let raw_tris: Vec<[Vec3; 3]> = self
            .triangles
            .iter()
            .map(|t| [f(t.v[0]), f(t.v[1]), f(t.v[2])])
            .collect();
        let mut m = Self::from_triangles(self.name.clone(), raw_tris);
        m.sha256 = self.sha256.clone();
        m
    }

    pub fn manifold_summary(&self, strict_250mm_straight: bool) -> ManifoldSummary {
        let vol_cm3 = self.volume_mm3 / 1000.0;
        let area_cm2 = self.surface_area_mm2 / 100.0;
        let bed_fit = check_bed_fit(self.extents, strict_250mm_straight);
        ManifoldSummary {
            triangles: self.triangles.len(),
            unique_vertices: self.unique_vertices,
            watertight: self.watertight,
            boundary_edges: self.boundary_edges,
            non_manifold_edges: self.non_manifold_edges,
            mismatched_winding_edges: self.mismatched_winding_edges,
            connected_shells: self.connected_shells,
            bbox_min_mm: [
                round3(self.bbox_min[0]),
                round3(self.bbox_min[1]),
                round3(self.bbox_min[2]),
            ],
            bbox_max_mm: [
                round3(self.bbox_max[0]),
                round3(self.bbox_max[1]),
                round3(self.bbox_max[2]),
            ],
            extents_mm: [
                round2(self.extents[0]),
                round2(self.extents[1]),
                round2(self.extents[2]),
            ],
            z_min_mm: round3(self.bbox_min[2]),
            pre_oriented_z0: self.bbox_min[2].abs() <= 0.5,
            volume_cm3: round2(vol_cm3),
            surface_area_cm2: round2(area_cm2),
            est_asa_solid_mass_g: round1(vol_cm3 * 1.07),
            est_asa_fdm_mass_g: round1(vol_cm3 * 1.07 * 0.42),
            bed_fit,
        }
    }
}

pub fn check_bed_fit(extents: Vec3, strict_250mm_straight: bool) -> BedFitReport {
    let mut dims = extents;
    dims.sort_by(|a, b| a.total_cmp(b));
    let fits_250_straight = dims[2] <= 250.05;
    let fits_256_straight = dims[2] <= 256.05;

    let mut fits_250_diag = fits_250_straight;
    if !fits_250_diag {
        for hi in 0..3 {
            let h = dims[hi];
            let mut bd = [0.0; 2];
            let mut k = 0;
            for i in 0..3 {
                if i != hi {
                    bd[k] = dims[i];
                    k += 1;
                }
            }
            let diag_box = (bd[0] + bd[1]) / std::f64::consts::SQRT_2;
            if h <= 250.05 && diag_box <= 250.05 {
                fits_250_diag = true;
                break;
            }
        }
    }

    let (bed_fit_ok, note) = if fits_250_straight {
        (true, "straight fit <= 250 mm bed".to_string())
    } else if !strict_250mm_straight && (fits_250_diag || fits_256_straight) {
        (
            true,
            if fits_250_diag {
                "45 deg diagonal on 250 mm bed (or straight on 256 mm)".to_string()
            } else {
                "straight fit <= 256 mm bed (10-inch EIA rack width)".to_string()
            },
        )
    } else {
        (
            false,
            format!("exceeds bed limit (max extent {:.1} mm)", dims[2]),
        )
    };

    BedFitReport {
        fits_250mm_straight: fits_250_straight,
        fits_250mm_diag: fits_250_diag,
        fits_256mm_straight: fits_256_straight,
        bed_fit_ok,
        note,
    }
}

/// Weld vertices at 0.01 micron quantization (1e5 ticks/mm) and verify every directed
/// half-edge (u, v) appears exactly once and has an exact opposite twin (v, u).
fn check_manifold_winding(triangles: &[Triangle]) -> (usize, usize, usize, usize, usize) {
    if triangles.is_empty() {
        return (0, 0, 0, 0, 0);
    }

    let quant = |p: Vec3| -> (i64, i64, i64) {
        (
            (p[0] * 1e5).round() as i64,
            (p[1] * 1e5).round() as i64,
            (p[2] * 1e5).round() as i64,
        )
    };

    let mut vert_map: HashMap<(i64, i64, i64), u32> = HashMap::with_capacity(triangles.len());
    let mut tri_vids: Vec<[u32; 3]> = Vec::with_capacity(triangles.len());
    let mut directed_edges: HashMap<(u32, u32), u32> = HashMap::with_capacity(triangles.len() * 3);
    let mut undirected_adj: HashMap<(u32, u32), Vec<usize>> =
        HashMap::with_capacity(triangles.len() * 3 / 2);

    for (ti, tri) in triangles.iter().enumerate() {
        let mut ids = [0u32; 3];
        for k in 0..3 {
            let key = quant(tri.v[k]);
            let next_id = vert_map.len() as u32;
            let id = *vert_map.entry(key).or_insert(next_id);
            ids[k] = id;
        }
        tri_vids.push(ids);

        for k in 0..3 {
            let u = ids[k];
            let v = ids[(k + 1) % 3];
            if u == v {
                continue;
            }
            *directed_edges.entry((u, v)).or_insert(0) += 1;
            let ue = if u < v { (u, v) } else { (v, u) };
            undirected_adj.entry(ue).or_default().push(ti);
        }
    }

    let mut boundary_edges = 0usize;
    let mut non_manifold_edges = 0usize;
    let mut mismatched_winding_edges = 0usize;

    for (&(u, v), &cnt) in &directed_edges {
        if cnt > 1 {
            non_manifold_edges += (cnt - 1) as usize;
        }
        let twin = directed_edges.get(&(v, u)).copied().unwrap_or(0);
        if twin == 0 {
            if cnt == 1 {
                boundary_edges += 1;
            } else {
                // Same undirected edge traversed >=2 times in the same direction -> inverted winding
                mismatched_winding_edges += 1;
            }
        } else if twin != cnt {
            mismatched_winding_edges += 1;
        }
    }

    // Connected shells via shared undirected edges
    let mut visited = vec![false; triangles.len()];
    let mut shells = 0usize;
    let mut queue = VecDeque::new();
    for start in 0..triangles.len() {
        if visited[start] {
            continue;
        }
        shells += 1;
        visited[start] = true;
        queue.push_back(start);
        while let Some(t) = queue.pop_front() {
            let ids = tri_vids[t];
            for k in 0..3 {
                let u = ids[k];
                let v = ids[(k + 1) % 3];
                if u == v {
                    continue;
                }
                let ue = if u < v { (u, v) } else { (v, u) };
                if let Some(neighbors) = undirected_adj.get(&ue) {
                    for &nb in neighbors {
                        if !visited[nb] {
                            visited[nb] = true;
                            queue.push_back(nb);
                        }
                    }
                }
            }
        }
    }

    (
        vert_map.len(),
        boundary_edges,
        non_manifold_edges,
        mismatched_winding_edges,
        shells,
    )
}

fn parse_stl_bytes(bytes: &[u8]) -> Result<Vec<[Vec3; 3]>, String> {
    if bytes.len() >= 84 {
        let tri_count = u32::from_le_bytes([bytes[80], bytes[81], bytes[82], bytes[83]]) as usize;
        let expected_len = 84usize.saturating_add(tri_count.saturating_mul(50));
        if expected_len == bytes.len() && tri_count > 0 {
            return parse_binary_stl(bytes, tri_count);
        }
    }
    parse_ascii_stl(bytes)
}

fn parse_binary_stl(bytes: &[u8], tri_count: usize) -> Result<Vec<[Vec3; 3]>, String> {
    let mut tris = Vec::with_capacity(tri_count);
    let mut offset = 84usize;
    for _ in 0..tri_count {
        // Skip stored normal (12 bytes), recompute exact f64 normal from vertices
        offset += 12;
        let mut verts = [[0.0_f64; 3]; 3];
        for v in &mut verts {
            for coord in v.iter_mut() {
                let val = f32::from_le_bytes([
                    bytes[offset],
                    bytes[offset + 1],
                    bytes[offset + 2],
                    bytes[offset + 3],
                ]);
                if !val.is_finite() {
                    return Err("Non-finite coordinate in binary STL".to_string());
                }
                *coord = val as f64;
                offset += 4;
            }
        }
        offset += 2; // attribute byte count
        tris.push(verts);
    }
    Ok(tris)
}

fn parse_ascii_stl(bytes: &[u8]) -> Result<Vec<[Vec3; 3]>, String> {
    let text = std::str::from_utf8(bytes)
        .map_err(|_| "File is neither valid binary STL nor valid UTF-8 ASCII STL".to_string())?;
    let mut tris = Vec::new();
    let mut cur = [[0.0_f64; 3]; 3];
    let mut vi = 0usize;

    for line in text.lines() {
        let trimmed = line.trim();
        if let Some(rest) = trimmed.strip_prefix("vertex") {
            let mut parts = rest.split_whitespace();
            let x: f64 = parts
                .next()
                .ok_or("Missing vertex X")?
                .parse()
                .map_err(|_| "Invalid vertex X")?;
            let y: f64 = parts
                .next()
                .ok_or("Missing vertex Y")?
                .parse()
                .map_err(|_| "Invalid vertex Y")?;
            let z: f64 = parts
                .next()
                .ok_or("Missing vertex Z")?
                .parse()
                .map_err(|_| "Invalid vertex Z")?;
            if vi < 3 {
                cur[vi] = [x, y, z];
                vi += 1;
            }
            if vi == 3 {
                tris.push(cur);
                vi = 0;
            }
        }
    }

    if tris.is_empty() {
        return Err("No triangles parsed from ASCII STL".to_string());
    }
    Ok(tris)
}

#[inline]
pub fn round1(v: f64) -> f64 {
    (v * 10.0).round() / 10.0
}

#[inline]
pub fn round2(v: f64) -> f64 {
    (v * 100.0).round() / 100.0
}

#[inline]
pub fn round3(v: f64) -> f64 {
    (v * 1000.0).round() / 1000.0
}

/// Helper to build a watertight axis-aligned box for unit tests.
pub fn make_box_triangles(x0: f64, x1: f64, y0: f64, y1: f64, z0: f64, z1: f64) -> Vec<[Vec3; 3]> {
    let p = [
        [x0, y0, z0], // 0
        [x1, y0, z0], // 1
        [x1, y1, z0], // 2
        [x0, y1, z0], // 3
        [x0, y0, z1], // 4
        [x1, y0, z1], // 5
        [x1, y1, z1], // 6
        [x0, y1, z1], // 7
    ];
    let faces = [
        // Bottom (-Z)
        [0, 2, 1],
        [0, 3, 2],
        // Top (+Z)
        [4, 5, 6],
        [4, 6, 7],
        // Front (-Y)
        [0, 1, 5],
        [0, 5, 4],
        // Back (+Y)
        [3, 6, 2],
        [3, 7, 6],
        // Left (-X)
        [0, 4, 7],
        [0, 7, 3],
        // Right (+X)
        [1, 2, 6],
        [1, 6, 5],
    ];
    faces.iter().map(|&[a, b, c]| [p[a], p[b], p[c]]).collect()
}

/// Helper to build a watertight UV-sphere for unit tests.
pub fn make_sphere_triangles(center: Vec3, radius: f64, rings: usize, sectors: usize) -> Vec<[Vec3; 3]> {
    let mut tris = Vec::new();
    let pt = |theta: f64, phi: f64| -> Vec3 {
        [
            center[0] + radius * theta.sin() * phi.cos(),
            center[1] + radius * theta.sin() * phi.sin(),
            center[2] + radius * theta.cos(),
        ]
    };
    let north = [center[0], center[1], center[2] + radius];
    let south = [center[0], center[1], center[2] - radius];

    for r in 0..rings {
        let t0 = std::f64::consts::PI * (r as f64) / (rings as f64);
        let t1 = std::f64::consts::PI * ((r + 1) as f64) / (rings as f64);
        for s in 0..sectors {
            let p0 = 2.0 * std::f64::consts::PI * (s as f64) / (sectors as f64);
            let p1 = 2.0 * std::f64::consts::PI * ((s + 1) as f64) / (sectors as f64);
            if r == 0 {
                tris.push([north, pt(t1, p0), pt(t1, p1)]);
            } else if r + 1 == rings {
                tris.push([pt(t0, p0), south, pt(t0, p1)]);
            } else {
                let a = pt(t0, p0);
                let b = pt(t1, p0);
                let c = pt(t1, p1);
                let d = pt(t0, p1);
                tris.push([a, b, c]);
                tris.push([a, c, d]);
            }
        }
    }
    tris
}
