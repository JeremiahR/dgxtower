use crate::fluid_thermal::{
    default_enclosure_specs, orient_mesh_to_operating, solve_physics_on_base_grid,
    AirflowTestReport, EnclosureSpec, HardwareBaySpec, ThermalTestReport, VoxelGrid,
    WaterTestReport,
};
use crate::stl::{round2, StlMesh, Triangle};
use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};
use std::collections::HashMap;
use std::fs;
use std::path::Path;
use std::time::Instant;

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct EnvelopeUnion {
    pub max_width_mm: f64,
    pub max_depth_mm: f64,
    pub max_height_mm: f64,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct PartnerModel {
    pub id: String,
    pub name: String,
    pub oem: String,
    pub width_mm: f64,
    pub depth_mm: f64,
    pub height_mm: f64,
    pub foot_height_mm: f64,
    pub weight_kg: f64,
    pub soc_tdp_w: f64,
    pub psu_w: f64,
    pub intake_notes: String,
    pub source_url: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct PartnerModelsRegistry {
    pub schema_version: u32,
    pub platform: String,
    pub notes: String,
    pub envelope_union_mm: EnvelopeUnion,
    pub models: Vec<PartnerModel>,
}

impl PartnerModelsRegistry {
    pub fn load(path: &Path) -> Result<(Self, String), String> {
        let raw = fs::read(path)
            .map_err(|e| format!("Failed to read partner registry {}: {}", path.display(), e))?;
        let mut hasher = Sha256::new();
        hasher.update(&raw);
        let sha256 = format!("{:x}", hasher.finalize());
        let reg: Self = serde_json::from_slice(&raw)
            .map_err(|e| format!("Failed to parse {}: {}", path.display(), e))?;
        if reg.models.is_empty() {
            return Err(format!("Partner registry {} has no models", path.display()));
        }
        Ok((reg, sha256))
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct PartnerFitAudit {
    pub bays_checked: usize,
    pub body_colliding_triangles: usize,
    pub min_width_clearance_mm: f64,
    pub min_depth_clearance_mm: f64,
    pub min_height_clearance_mm: f64,
    pub fit_pass: bool,
    pub failure_reasons: Vec<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct PartnerMatrixEntry {
    pub enclosure_id: String,
    pub enclosure_label: String,
    pub partner_id: String,
    pub partner_name: String,
    pub oem: String,
    pub dims_mm: [f64; 3],
    pub foot_height_mm: f64,
    pub soc_tdp_w: f64,
    pub fit: PartnerFitAudit,
    pub water_test: WaterTestReport,
    pub airflow_test: AirflowTestReport,
    pub thermal_test: ThermalTestReport,
    pub pass: bool,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct PartnerMatrixReport {
    pub engine_version: String,
    pub registry_file: String,
    pub registry_sha256: String,
    pub grid_dx_mm: f64,
    pub partner_models_count: usize,
    pub enclosures_count: usize,
    pub total_combinations: usize,
    pub passed_combinations: usize,
    pub failed_combinations: usize,
    pub unique_physics_solves: usize,
    pub elapsed_s: f64,
    pub all_pass: bool,
    pub entries: Vec<PartnerMatrixEntry>,
}

/// Exact 13-axis Akenine-Moeller Separating Axis Theorem (SAT) triangle-AABB intersection test.
/// Returns `true` if `tri` intersects the closed box centered at `c` with half-extents `h`.
pub fn tri_intersects_aabb(tri: &Triangle, c: [f64; 3], h: [f64; 3]) -> bool {
    let u0 = [tri.v[0][0] - c[0], tri.v[0][1] - c[1], tri.v[0][2] - c[2]];
    let u1 = [tri.v[1][0] - c[0], tri.v[1][1] - c[1], tri.v[1][2] - c[2]];
    let u2 = [tri.v[2][0] - c[0], tri.v[2][1] - c[1], tri.v[2][2] - c[2]];

    // 1. Test 3 box face normals (X, Y, Z)
    for axis in 0..3 {
        let mn = u0[axis].min(u1[axis]).min(u2[axis]);
        let mx = u0[axis].max(u1[axis]).max(u2[axis]);
        if mn > h[axis] || mx < -h[axis] {
            return false;
        }
    }

    let f0 = [u1[0] - u0[0], u1[1] - u0[1], u1[2] - u0[2]];
    let f1 = [u2[0] - u1[0], u2[1] - u1[1], u2[2] - u1[2]];
    let f2 = [u0[0] - u2[0], u0[1] - u2[1], u0[2] - u2[2]];

    // 2. Test triangle plane normal
    let n = [
        f0[1] * f1[2] - f0[2] * f1[1],
        f0[2] * f1[0] - f0[0] * f1[2],
        f0[0] * f1[1] - f0[1] * f1[0],
    ];
    let r_plane = h[0] * n[0].abs() + h[1] * n[1].abs() + h[2] * n[2].abs();
    let d_plane = n[0] * u0[0] + n[1] * u0[1] + n[2] * u0[2];
    if d_plane.abs() > r_plane {
        return false;
    }

    // 3. Test 9 cross-product axes (e_i x f_j)
    let edges = [f0, f1, f2];
    for f in &edges {
        // a0 = (1, 0, 0) => a0 x f = (0, -f[2], f[1])
        {
            let p0 = -u0[1] * f[2] + u0[2] * f[1];
            let p1 = -u1[1] * f[2] + u1[2] * f[1];
            let p2 = -u2[1] * f[2] + u2[2] * f[1];
            let r = h[1] * f[2].abs() + h[2] * f[1].abs();
            if p0.min(p1).min(p2) > r || p0.max(p1).max(p2) < -r {
                return false;
            }
        }
        // a1 = (0, 1, 0) => a1 x f = (f[2], 0, -f[0])
        {
            let p0 = u0[0] * f[2] - u0[2] * f[0];
            let p1 = u1[0] * f[2] - u1[2] * f[0];
            let p2 = u2[0] * f[2] - u2[2] * f[0];
            let r = h[0] * f[2].abs() + h[2] * f[0].abs();
            if p0.min(p1).min(p2) > r || p0.max(p1).max(p2) < -r {
                return false;
            }
        }
        // a2 = (0, 0, 1) => a2 x f = (-f[1], f[0], 0)
        {
            let p0 = -u0[0] * f[1] + u0[1] * f[0];
            let p1 = -u1[0] * f[1] + u1[1] * f[0];
            let p2 = -u2[0] * f[1] + u2[1] * f[0];
            let r = h[0] * f[1].abs() + h[1] * f[0].abs();
            if p0.min(p1).min(p2) > r || p0.max(p1).max(p2) < -r {
                return false;
            }
        }
    }

    true
}

/// Exact continuous STL triangle-vs-AABB interference & clearance audit for one partner model
/// across all bays of an oriented enclosure mesh.
pub fn audit_partner_fit_on_mesh(
    op_mesh: &StlMesh,
    bays: &[HardwareBaySpec],
    partner: &PartnerModel,
) -> PartnerFitAudit {
    // Shrink test box inward by 0.05 mm on all 6 faces so exact zero-gap bottom seating contact
    // on rails does not trigger false positives, while ANY real interference >= 0.06 mm fails!
    let eps = 0.05;
    let domain_mm = op_mesh.extents;
    let mut total_collisions = 0usize;
    let mut min_clr_w = f64::INFINITY;
    let mut min_clr_d = f64::INFINITY;
    let mut min_clr_h = f64::INFINITY;
    let mut reasons = Vec::new();

    for bay in bays {
        let cx = if bay.desktop_coords {
            bay.center_rel_x
        } else {
            bay.center_rel_x * domain_mm[0]
        };
        let x0 = cx - 0.5 * partner.width_mm + eps;
        let x1 = cx + 0.5 * partner.width_mm - eps;
        let y0 = bay.y_start_mm + eps;
        let y1 = bay.y_start_mm + partner.depth_mm - eps;
        let z0 = bay.z_start_mm + eps;
        let z1 = bay.z_start_mm + partner.height_mm - eps;

        let c = [0.5 * (x0 + x1), 0.5 * (y0 + y1), 0.5 * (z0 + z1)];
        let h = [0.5 * (x1 - x0), 0.5 * (y1 - y0), 0.5 * (z1 - z0)];

        let mut bay_hits = 0usize;
        for tri in &op_mesh.triangles {
            if tri_intersects_aabb(tri, c, h) {
                bay_hits += 1;
            }
        }
        total_collisions += bay_hits;

        let clr_w = bay.bay_cav_w_mm - partner.width_mm;
        let clr_d = (bay.bay_rear_y_mm - bay.y_start_mm) - partner.depth_mm;
        let clr_h = (bay.bay_ceil_z_mm - bay.z_start_mm) - partner.height_mm;
        min_clr_w = min_clr_w.min(clr_w);
        min_clr_d = min_clr_d.min(clr_d);
        min_clr_h = min_clr_h.min(clr_h);

        if bay_hits > 0 {
            reasons.push(format!(
                "{}: {} STL triangles intersect partner envelope ({:.1}x{:.1}x{:.1} mm)",
                bay.label, bay_hits, partner.width_mm, partner.depth_mm, partner.height_mm
            ));
        }
        if clr_w < 0.2 {
            reasons.push(format!(
                "{}: insufficient width clearance ({:.2} mm < 0.20 mm)",
                bay.label, clr_w
            ));
        }
        if clr_d < 0.2 {
            reasons.push(format!(
                "{}: insufficient rear-gate depth clearance ({:.2} mm < 0.20 mm)",
                bay.label, clr_d
            ));
        }
        if clr_h < 0.2 {
            reasons.push(format!(
                "{}: insufficient vertical height clearance ({:.2} mm < 0.20 mm)",
                bay.label, clr_h
            ));
        }
    }

    let fit_pass = total_collisions == 0 && reasons.is_empty();
    PartnerFitAudit {
        bays_checked: bays.len(),
        body_colliding_triangles: total_collisions,
        min_width_clearance_mm: round2(min_clr_w),
        min_depth_clearance_mm: round2(min_clr_d),
        min_height_clearance_mm: round2(min_clr_h),
        fit_pass,
        failure_reasons: reasons,
    }
}

fn spec_with_partner(base: &EnclosureSpec, partner: &PartnerModel) -> EnclosureSpec {
    let mut s = base.clone();
    let n_bays = s.bays.len() as f64;
    s.total_tdp_w = partner.soc_tdp_w * n_bays;
    if s.id == "tower_gb10" {
        // 4x GB10 + 150 W MS-A2 + 40.1 W fans/switch
        s.cluster_total_w = 4.0 * partner.soc_tdp_w + 150.0 + 40.1;
    } else {
        s.cluster_total_w = s.total_tdp_w;
    }
    for bay in &mut s.bays {
        bay.size_mm = [partner.width_mm, partner.depth_mm, partner.height_mm];
        bay.foot_height_mm = partner.foot_height_mm;
        bay.tdp_w = partner.soc_tdp_w;
    }
    s
}

/// Run the full Partner Compatibility & Thermal CI Matrix across every GB10 enclosure x every partner
/// model in `partner_models.json`.
pub fn run_partner_matrix(
    repo_root: &Path,
    registry_rel: &Path,
    dx_mm: f64,
    enclosures_filter: Option<&str>,
) -> Result<PartnerMatrixReport, String> {
    let t0 = Instant::now();
    let reg_path = if registry_rel.is_absolute() {
        registry_rel.to_path_buf()
    } else {
        repo_root.join(registry_rel)
    };
    let (registry, reg_sha) = PartnerModelsRegistry::load(&reg_path)?;

    let mut specs: Vec<EnclosureSpec> = default_enclosure_specs()
        .into_iter()
        .filter(|s| s.supports_gb10_partners)
        .collect();

    if let Some(filter) = enclosures_filter {
        let wanted: Vec<&str> = filter
            .split(',')
            .map(|s| s.trim())
            .filter(|s| !s.is_empty())
            .collect();
        specs.retain(|s| wanted.contains(&s.id));
    }

    if specs.is_empty() {
        return Err("No GB10 partner-compatible enclosures selected".to_string());
    }

    let mut entries = Vec::with_capacity(specs.len() * registry.models.len());
    let mut unique_solves = 0usize;

    for spec in &specs {
        let stl_path = repo_root.join(spec.stl_rel_path);
        let raw_mesh = StlMesh::load(&stl_path)?;
        let op_mesh = orient_mesh_to_operating(&raw_mesh, spec.intake_side);
        let domain_mm = op_mesh.extents;

        // Also confirm companion rear gate / lockbar STL exists and is watertight
        if let Some(gate_rel) = spec.rear_gate_rel_path {
            let gate_mesh = StlMesh::load(&repo_root.join(gate_rel))?;
            if !gate_mesh.watertight {
                return Err(format!("Companion rear gate {} is not watertight", gate_rel));
            }
        }

        // Voxelize the enclosure STL ONCE, then reuse the exact voxel grid across all partner models!
        let base_grid = VoxelGrid::from_stl(&op_mesh, dx_mm);

        // Memoize identical (W, D, H, foot_h, TDP) physics tuples within this enclosure
        // (every partner model still executes its own independent exact SAT triangle-AABB fit check).
        type PhysKey = (i32, i32, i32, i32, i32);
        let mut phys_cache: HashMap<
            PhysKey,
            (WaterTestReport, AirflowTestReport, ThermalTestReport, bool),
        > = HashMap::new();

        for partner in &registry.models {
            let fit = audit_partner_fit_on_mesh(&op_mesh, &spec.bays, partner);
            let pkey: PhysKey = (
                (partner.width_mm * 10.0).round() as i32,
                (partner.depth_mm * 10.0).round() as i32,
                (partner.height_mm * 10.0).round() as i32,
                (partner.foot_height_mm * 10.0).round() as i32,
                (partner.soc_tdp_w * 10.0).round() as i32,
            );

            let (water_rep, air_rep, therm_rep, phys_pass) =
                if let Some(cached) = phys_cache.get(&pkey) {
                    cached.clone()
                } else {
                    let pspec = spec_with_partner(spec, partner);
                    let (w, a, t, _, _, ok) =
                        solve_physics_on_base_grid(&pspec, &base_grid, domain_mm, false);
                    unique_solves += 1;
                    phys_cache.insert(pkey, (w.clone(), a.clone(), t.clone(), ok));
                    (w, a, t, ok)
                };

            let pass = fit.fit_pass && phys_pass;
            entries.push(PartnerMatrixEntry {
                enclosure_id: spec.id.to_string(),
                enclosure_label: spec.label.to_string(),
                partner_id: partner.id.clone(),
                partner_name: partner.name.clone(),
                oem: partner.oem.clone(),
                dims_mm: [partner.width_mm, partner.depth_mm, partner.height_mm],
                foot_height_mm: partner.foot_height_mm,
                soc_tdp_w: partner.soc_tdp_w,
                fit,
                water_test: water_rep,
                airflow_test: air_rep,
                thermal_test: therm_rep,
                pass,
            });
        }
    }

    let total = entries.len();
    let passed = entries.iter().filter(|e| e.pass).count();
    let reg_rel_str = reg_path
        .strip_prefix(repo_root)
        .unwrap_or(&reg_path)
        .to_string_lossy()
        .replace('\\', "/");

    Ok(PartnerMatrixReport {
        engine_version: env!("CARGO_PKG_VERSION").to_string(),
        registry_file: reg_rel_str,
        registry_sha256: reg_sha,
        grid_dx_mm: dx_mm,
        partner_models_count: registry.models.len(),
        enclosures_count: specs.len(),
        total_combinations: total,
        passed_combinations: passed,
        failed_combinations: total - passed,
        unique_physics_solves: unique_solves,
        elapsed_s: ((t0.elapsed().as_secs_f64()) * 100.0).round() / 100.0,
        all_pass: passed == total,
        entries,
    })
}
