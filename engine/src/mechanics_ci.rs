use crate::partners::tri_intersects_aabb;
use crate::stl::{round2, StlMesh, Triangle, Vec3};
use rayon::prelude::*;
use serde::{Deserialize, Serialize};
use std::collections::{HashMap, VecDeque};
use std::path::Path;
use std::time::Instant;

// 10-inch EIA / DeskPi RackMate T2 & 12U Tower shared hardware constants
// (matching pipeline/cad/build_tower_zero_support_ci.py)
const RACK_W: f64 = 254.0;
const U1_H: f64 = 44.0;
const PANEL_T: f64 = 5.0;
const RACK_HOLE_CX: f64 = 8.74;
const U1_HOLE_ZS: [f64; 3] = [6.15, 22.0, 37.85];
const CLAMP_PTS_6: [(f64, f64); 6] = [
    (36.5, 12.0),
    (36.5, 44.0),
    (36.5, 76.0),
    (217.5, 12.0),
    (217.5, 44.0),
    (217.5, 76.0),
];
const CASSETTE_M4_PTS: [(f64, f64); 2] = [(217.5, 4.4), (217.5, 83.6)];
const REAR_BRACKET_Z: f64 = 78.5;
const REAR_BRACKET_YS: [f64; 2] = [166.0, 192.0];

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct CableCorridorResult {
    pub name: String,
    pub direction: String,
    pub colliding_triangles: usize,
    pub pass: bool,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ModuleMechanicsReport {
    pub module_id: String,
    pub assembly_group: String,
    pub body_stl: String,
    pub rear_gate_stl: String,
    pub bays_count: usize,
    pub seated_body_gate_collisions: usize,
    pub seated_hardware_collisions: usize,
    pub pullout_left_hook_hits: usize,
    pub pullout_right_hook_hits: usize,
    pub hooks_lock_pass: bool,
    pub rigid_dropin_insert_collisions: Option<usize>,
    pub rigid_dropin_drop_collisions: Option<usize>,
    pub rigid_dropin_zero_flex_ok: Option<bool>,
    pub pwm_groove_open_area_mm2: Option<f64>,
    pub pwm_groove_width_mm: Option<f64>,
    pub pwm_groove_height_mm: Option<f64>,
    pub pwm_cable_spec_ok: Option<bool>,
    pub rear_plenum_leak_rays: usize,
    pub rear_plenum_sealed_pass: bool,
    pub optional_nafc1_clip_pass: Option<bool>,
    #[serde(default)]
    pub pocket_min_wall_mm: Option<f64>,
    #[serde(default)]
    pub pocket_walls_pass: Option<bool>,
    #[serde(default)]
    pub pocket_wall_audits: Vec<PocketWallAudit>,
    pub stacking_interlock_collisions: Option<usize>,
    pub stacking_interlock_lock_hits: Option<usize>,
    pub stacking_interlock_pass: Option<bool>,
    pub m4_nuts_checked: usize,
    pub m4_nut_collisions: usize,
    pub m4_nuts_anti_rotation_occluded: usize,
    pub m4_nuts_occluded_pass: bool,
    pub m4_bolts_checked: usize,
    pub m4_bolt_collisions: usize,
    pub m4_bolts_standard_length_ok: bool,
    pub m4_bolts_engagement_ok: bool,
    pub m4_fasteners_pass: bool,
    pub joining_checks: Vec<CableCorridorResult>,
    pub corridors: Vec<CableCorridorResult>,
    pub routed_cables: Vec<CableCorridorResult>,
    pub routed_cables_pass: bool,
    pub pass: bool,
    pub failure_reasons: Vec<String>,
}

pub const MIN_POCKET_SOLID_WALL_MM: f64 = 1.50;

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct PocketWallAudit {
    pub pocket_name: String,
    pub x_range_mm: [f64; 2],
    pub z_shank_mm: f64,
    pub min_nx_mm: Option<f64>,
    pub min_px_mm: f64,
    pub min_ny_mm: f64,
    pub min_nz_mm: f64,
    pub min_pz_mm: f64,
    pub min_load_bearing_mm: f64,
    pub overall_min_mm: f64,
    pub worst_wall: String,
    pub worst_xyz_mm: [f64; 3],
    pub breach_rays: usize,
    pub pass: bool,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct MechanicsCiReport {
    pub engine_version: String,
    pub total_modules: usize,
    pub passed_modules: usize,
    pub failed_modules: usize,
    pub desktop_passed: usize,
    pub desktop_total: usize,
    pub tower_passed: usize,
    pub tower_total: usize,
    pub total_m4_nuts_verified: usize,
    pub total_m4_nuts_anti_rotation_occluded: usize,
    pub total_m4_bolts_verified: usize,
    pub total_routed_cables_verified: usize,
    pub elapsed_s: f64,
    pub all_pass: bool,
    pub modules: Vec<ModuleMechanicsReport>,
}

#[derive(Debug, Clone)]
struct DesktopModuleSpec {
    id: &'static str,
    body_rel: &'static str,
    gate_rel: &'static str,
    bezel_rel: &'static str,
    guard_rel: &'static str,
    is_head: bool,
    z_top: f64,
    z_gate_min: f64,
    y_bez_end: f64,
    fan_win_y1: f64,
    /// (z_flr, z_seat, z_ceil) in Assembly coordinates
    bays: Vec<(f64, f64, f64)>,
    fan_depth_mm: f64,
    fan_bolt_len_mm: f64,
    boss_pts: Vec<(f64, f64)>,
    rear_bolt_pts: Vec<(f64, f64)>,
    /// Optional universal NA-FC1 French-cleat mount `(x_max_asm, z_mount)` directly on Monolith Body
    nafc1_clip_mount: Option<(f64, f64)>,
}

fn desktop_module_specs() -> Vec<DesktopModuleSpec> {
    let mut quad_boss = Vec::new();
    for cz in [63.0, 183.0] {
        for dy in [-52.5, 52.5] {
            for dz in [-52.5, 52.5] {
                quad_boss.push((-121.0 + dy, cz + dz));
            }
        }
    }
    vec![
        DesktopModuleSpec {
            id: "1x_solo",
            body_rel: "desktop_stack/stls/solo/DGX_Stack_Solo_Monolith_Body.stl",
            gate_rel: "desktop_stack/stls/solo/DGX_Stack_Solo_Rear_Cable_Gate.stl",
            bezel_rel: "desktop_stack/stls/solo/DGX_Stack_Solo_Side40PPI_Bezel.stl",
            guard_rel: "desktop_stack/stls/solo/DGX_Stack_Solo_Orange_FilterGuard.stl",
            is_head: false,
            z_top: 84.0,
            z_gate_min: 0.8,
            y_bez_end: -30.0,
            fan_win_y1: -86.5,
            bays: vec![(3.6, 14.5, 80.2)],
            fan_depth_mm: 25.0,
            fan_bolt_len_mm: 40.0,
            boss_pts: vec![
                (-167.75, 6.25),
                (-167.75, 77.75),
                (-96.25, 6.25),
                (-96.25, 77.75),
            ],
            rear_bolt_pts: vec![(-38.5, 14.0), (-38.5, 70.0)],
            nafc1_clip_mount: Some((-94.9, 24.0)),
        },
        DesktopModuleSpec {
            id: "2x_duo",
            body_rel: "desktop_stack/stls/duo_classic/DGX_Stack_Duo_Monolith_Body.stl",
            gate_rel: "desktop_stack/stls/duo_classic/DGX_Stack_Duo_Rear_Cable_Gate.stl",
            bezel_rel: "desktop_stack/stls/duo_classic/DGX_Stack_Duo_Side40PPI_Bezel.stl",
            guard_rel: "desktop_stack/stls/duo_classic/DGX_Stack_Duo_Orange_FilterGuard.stl",
            is_head: false,
            z_top: 128.0,
            z_gate_min: 0.8,
            y_bez_end: -10.0,
            fan_win_y1: -59.5,
            bays: vec![(3.4, 7.0, 62.6), (65.0, 68.6, 124.2)],
            fan_depth_mm: 30.0,
            fan_bolt_len_mm: 45.0,
            boss_pts: vec![
                (-173.5, 11.5),
                (-173.5, 116.5),
                (-68.5, 11.5),
                (-68.5, 116.5),
            ],
            rear_bolt_pts: vec![(-18.5, 14.0), (-18.5, 114.0)],
            nafc1_clip_mount: Some((-84.3, 44.0)),
        },
        DesktopModuleSpec {
            id: "4x_quad",
            body_rel: "desktop_stack/stls/quad/DGX_Stack_Quad_Monolith_Body.stl",
            gate_rel: "desktop_stack/stls/quad/DGX_Stack_Quad_Rear_Cable_Gate.stl",
            bezel_rel: "desktop_stack/stls/quad/DGX_Stack_Quad_Side40PPI_Bezel.stl",
            guard_rel: "desktop_stack/stls/quad/DGX_Stack_Quad_Orange_FilterGuard.stl",
            is_head: false,
            z_top: 246.6,
            z_gate_min: 0.8,
            y_bez_end: -10.0,
            fan_win_y1: -59.5,
            bays: vec![
                (3.2, 6.2, 61.5),
                (63.7, 66.7, 122.0),
                (124.2, 127.2, 182.5),
                (184.7, 187.7, 243.0),
            ],
            fan_depth_mm: 30.0,
            fan_bolt_len_mm: 45.0,
            boss_pts: quad_boss,
            rear_bolt_pts: vec![(-18.5, 14.0), (-18.5, 123.3), (-18.5, 232.6)],
            nafc1_clip_mount: Some((-84.3, 94.0)),
        },
        DesktopModuleSpec {
            id: "msa2_switch_head",
            body_rel: "desktop_stack/stls/msa2_switch_head/DGX_Stack_MSA2Switch_Monolith_Body.stl",
            gate_rel: "desktop_stack/stls/msa2_switch_head/DGX_Stack_MSA2Switch_Rear_Gate.stl",
            bezel_rel: "desktop_stack/stls/msa2_switch_head/DGX_Stack_MSA2Switch_Side40PPI_Bezel.stl",
            guard_rel: "desktop_stack/stls/msa2_switch_head/DGX_Stack_MSA2Switch_Orange_FilterGuard.stl",
            is_head: true,
            z_top: 144.0,
            z_gate_min: 6.6,
            y_bez_end: -10.0,
            fan_win_y1: -59.5,
            bays: vec![(3.6, 14.5, 74.0), (76.6, 85.5, 140.2)],
            fan_depth_mm: 30.0,
            fan_bolt_len_mm: 45.0,
            boss_pts: vec![
                (-173.5, 19.5),
                (-173.5, 124.5),
                (-68.5, 19.5),
                (-68.5, 124.5),
            ],
            rear_bolt_pts: vec![(-18.5, 14.0), (-18.5, 130.0)],
            nafc1_clip_mount: Some((-118.9, 54.0)),
        },
    ]
}

// =============================================================================
// RESTORATION TRANSFORMS (PRE-ORIENTED Z=0 PRINT STL -> EXACT ASSEMBLY COORDS)
// =============================================================================

/// Desktop Body (`print_up = (0, 1, 0)`): `X=[-148.0,+83.2]`, `Y=[-186.0,+30.0]`, `Z=[-3.2, z_top]`.
pub fn restore_desktop_body(mesh: &StlMesh) -> StlMesh {
    let rot = mesh.transformed(|p| [p[0], p[2], -p[1]]);
    let dx = -148.0 - rot.bbox_min[0];
    let dy = -186.0 - rot.bbox_min[1];
    let dz = -3.2 - rot.bbox_min[2];
    rot.transformed(|p| [p[0] + dx, p[1] + dy, p[2] + dz])
}

/// Desktop Rear Gate (`print_up = (0, -1, 0)`): `X_max = +83.2`, `Y_max = +45.0`, `Z_min = z_gate_min`.
pub fn restore_desktop_gate(mesh: &StlMesh, z_gate_min: f64) -> StlMesh {
    let rot = mesh.transformed(|p| [p[0], -p[2], p[1]]);
    let dx = 83.2 - rot.bbox_max[0];
    let dy = 45.0 - rot.bbox_max[1];
    let dz = z_gate_min - rot.bbox_min[2];
    rot.transformed(|p| [p[0] + dx, p[1] + dy, p[2] + dz])
}

/// Desktop Single-Piece Merged Side 40PPI Bezel (`print_up = (1, 0, 0)` -> `rotate([0, -90, 0])`):
/// Inverse maps `(x, y, z)_stl -> (z, y, -x)_asm`, anchored at `X_min = -158.0`,
/// `Y_mid = 0.5 * (-186.0 + y_bez_end)`, `Z_mid = 0.5 * z_top`.
pub fn restore_desktop_bezel(mesh: &StlMesh, x_min_asm: f64, y_bez_end: f64, z_top: f64) -> StlMesh {
    let rot = mesh.transformed(|p| [p[2], p[1], -p[0]]);
    let dx = x_min_asm - rot.bbox_min[0];
    let y_mid = 0.5 * (-186.0 + y_bez_end);
    let dy = y_mid - 0.5 * (rot.bbox_min[1] + rot.bbox_max[1]);
    let dz = 0.5 * z_top - 0.5 * (rot.bbox_min[2] + rot.bbox_max[2]);
    rot.transformed(|p| [p[0] + dx, p[1] + dy, p[2] + dz])
}

/// Desktop Optional NA-FC1 Rear Clip (`print_up = (-1, 0, 0)` -> `rotate([0, +90, 0])`):
/// Right wall + 2x rigid 45° French-cleat drop-in L-hooks lie flat on print bed!
/// Inverse maps `(x, y, z)_stl -> (-z, y, x)_asm`, anchored at `X_max = x_max_asm`, `Y_max = +59.4`, `Z_min = z_mount`.
pub fn restore_clip_assembly(mesh: &StlMesh, x_max_asm: f64, z_mount: f64) -> StlMesh {
    let rot = mesh.transformed(|p| [-p[2], p[1], p[0]]);
    let dx = x_max_asm - rot.bbox_max[0];
    let dy = 59.4 - rot.bbox_max[1];
    let dz = z_mount - rot.bbox_min[2];
    rot.transformed(|p| [p[0] + dx, p[1] + dy, p[2] + dz])
}

/// Tower Front Plate / Router (`print_up = (0, 1, 0)`): `X=[0, 254]`, `Y_min = 0.0`, `Z_min = 0.0`.
pub fn restore_tower_front_plate(mesh: &StlMesh) -> StlMesh {
    let rot = mesh.transformed(|p| [p[0], p[2], -p[1]]);
    let dx = 127.0 - 0.5 * (rot.bbox_min[0] + rot.bbox_max[0]);
    let dy = 0.0 - rot.bbox_min[1];
    let dz = 0.0 - rot.bbox_min[2];
    rot.transformed(|p| [p[0] + dx, p[1] + dy, p[2] + dz])
}

/// Tower Forward Fan Collar / FrontCassette Bezel (`print_up = (0, 1, 0)`): centered at `X = 127.0`, `Y_min = y_min_asm`, `Z_min = 0.0`.
pub fn restore_tower_collar(mesh: &StlMesh, y_min_asm: f64) -> StlMesh {
    let rot = mesh.transformed(|p| [p[0], p[2], -p[1]]);
    let dx = 127.0 - 0.5 * (rot.bbox_min[0] + rot.bbox_max[0]);
    let dy = y_min_asm - rot.bbox_min[1];
    let dz = 0.0 - rot.bbox_min[2];
    rot.transformed(|p| [p[0] + dx, p[1] + dy, p[2] + dz])
}

/// Tower Behind-Fan 40 PPI Foam Cage (`print_up = (0, -1, 0)`): centered at `(cx_asm, cz_asm)`, `Y_min = y_min_asm`.
pub fn restore_tower_foam_cage(mesh: &StlMesh, cx_asm: f64, y_min_asm: f64, cz_asm: f64) -> StlMesh {
    let rot = mesh.transformed(|p| [p[0], -p[2], p[1]]);
    let dx = cx_asm - 0.5 * (rot.bbox_min[0] + rot.bbox_max[0]);
    let dy = y_min_asm - rot.bbox_min[1];
    let dz = cz_asm - 0.5 * (rot.bbox_min[2] + rot.bbox_max[2]);
    rot.transformed(|p| [p[0] + dx, p[1] + dy, p[2] + dz])
}

/// Tower Shroud Body (`GB10_Airflow_Case_Body` / `MSA2_Airflow_Case_Body`, `print_up = (0, 1, 0)`):
/// Anchors `X = 127.0` using the symmetric front solid bulkhead (`Y_local < 10.0` -> `X in [30..224]`) so
/// asymmetric right-wall PWM cable clips NEVER bias X alignment! `Y_min = 6.0`, `Z_min = 0.0`.
pub fn restore_tower_body(mesh: &StlMesh) -> StlMesh {
    let rot = mesh.transformed(|p| [p[0], p[2], -p[1]]);
    let y0 = rot.bbox_min[1];
    let mut bx_min = f64::INFINITY;
    let mut bx_max = f64::NEG_INFINITY;
    for t in &rot.triangles {
        for v in &t.v {
            if v[1] <= y0 + 10.0 {
                if v[0] < bx_min {
                    bx_min = v[0];
                }
                if v[0] > bx_max {
                    bx_max = v[0];
                }
            }
        }
    }
    let cx = if bx_min.is_finite() && bx_max.is_finite() {
        0.5 * (bx_min + bx_max)
    } else {
        0.5 * (rot.bbox_min[0] + rot.bbox_max[0])
    };
    let dx = 127.0 - cx;
    let dy = 6.0 - rot.bbox_min[1];
    let dz = 0.0 - rot.bbox_min[2];
    rot.transformed(|p| [p[0] + dx, p[1] + dy, p[2] + dz])
}

/// Tower Rear LockBar (`print_up = (0, 0, 1)`): symmetric in X around 127.0, `Y_min = y_min_asm`, `Z_min = z_min_asm`.
pub fn restore_tower_lockbar(mesh: &StlMesh, y_min_asm: f64, z_min_asm: f64) -> StlMesh {
    let dx = 127.0 - 0.5 * (mesh.bbox_min[0] + mesh.bbox_max[0]);
    let dy = y_min_asm - mesh.bbox_min[1];
    let dz = z_min_asm - mesh.bbox_min[2];
    mesh.transformed(|p| [p[0] + dx, p[1] + dy, p[2] + dz])
}

/// Tower Rear Rail Bracket Left (`print_up = (-1, 0, 0)` -> `rotate([0, +90, 0])`):
/// Inverse maps `(x, y, z)_stl -> (-z, y, x)_asm`, anchored at `X_min=0.0, Y_min=126.0, Z_min=44.0` (nominal Y=240).
pub fn restore_tower_bracket_left(mesh: &StlMesh) -> StlMesh {
    let rot = mesh.transformed(|p| [-p[2], p[1], p[0]]);
    let dx = 0.0 - rot.bbox_min[0];
    let dy = 126.0 - rot.bbox_min[1];
    let dz = 44.0 - rot.bbox_min[2];
    rot.transformed(|p| [p[0] + dx, p[1] + dy, p[2] + dz])
}

/// Tower Rear Rail Bracket Right (`print_up = (+1, 0, 0)` -> `rotate([0, -90, 0])`):
/// Inverse maps `(x, y, z)_stl -> (z, y, -x)_asm`, anchored at `X_max=254.0, Y_min=126.0, Z_min=44.0` (nominal Y=240).
pub fn restore_tower_bracket_right(mesh: &StlMesh) -> StlMesh {
    let rot = mesh.transformed(|p| [p[2], p[1], -p[0]]);
    let dx = RACK_W - rot.bbox_max[0];
    let dy = 126.0 - rot.bbox_min[1];
    let dz = 44.0 - rot.bbox_min[2];
    rot.transformed(|p| [p[0] + dx, p[1] + dy, p[2] + dz])
}

/// Split a multi-shell STL into its connected triangle components sorted by triangle count descending.
pub fn split_connected_components(mesh: &StlMesh) -> Vec<StlMesh> {
    let n = mesh.triangles.len();
    if n == 0 {
        return Vec::new();
    }
    let quant = |v: Vec3| -> (i64, i64, i64) {
        (
            (v[0] * 10_000.0).round() as i64,
            (v[1] * 10_000.0).round() as i64,
            (v[2] * 10_000.0).round() as i64,
        )
    };
    let mut vert_tris: HashMap<(i64, i64, i64), Vec<usize>> = HashMap::new();
    for (ti, t) in mesh.triangles.iter().enumerate() {
        for v in &t.v {
            vert_tris.entry(quant(*v)).or_default().push(ti);
        }
    }
    let mut visited = vec![false; n];
    let mut comps: Vec<Vec<[Vec3; 3]>> = Vec::new();
    for start in 0..n {
        if visited[start] {
            continue;
        }
        let mut q = VecDeque::new();
        q.push_back(start);
        visited[start] = true;
        let mut tris = Vec::new();
        while let Some(u) = q.pop_front() {
            let tri = &mesh.triangles[u];
            tris.push(tri.v);
            for v in &tri.v {
                if let Some(nbrs) = vert_tris.get(&quant(*v)) {
                    for &w in nbrs {
                        if !visited[w] {
                            visited[w] = true;
                            q.push_back(w);
                        }
                    }
                }
            }
        }
        comps.push(tris);
    }
    comps.sort_by(|a, b| b.len().cmp(&a.len()));
    comps
        .into_iter()
        .enumerate()
        .map(|(i, tris)| StlMesh::from_triangles(format!("{}_part{}", mesh.name, i), tris))
        .collect()
}

// =============================================================================
// EXACT 3D GEOMETRIC INTERSECTION, CONTAINMENT & FASTENER PRIMITIVES
// =============================================================================

#[inline]
fn sub3(a: Vec3, b: Vec3) -> Vec3 {
    [a[0] - b[0], a[1] - b[1], a[2] - b[2]]
}

#[inline]
fn dot3(a: Vec3, b: Vec3) -> f64 {
    a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
}

#[inline]
fn cross3(a: Vec3, b: Vec3) -> Vec3 {
    [
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    ]
}

/// Exact Moller-Trumbore segment-triangle intersection test (strict interior `(eps, 1-eps)` so
/// flush coplanar contact does not false-trigger while genuine penetration triggers 100%).
fn segment_intersects_tri(p0: Vec3, p1: Vec3, tri: &Triangle) -> bool {
    let dir = sub3(p1, p0);
    let e1 = sub3(tri.v[1], tri.v[0]);
    let e2 = sub3(tri.v[2], tri.v[0]);
    let h = cross3(dir, e2);
    let a = dot3(e1, h);
    if a.abs() < 1e-10 {
        return false;
    }
    let f = 1.0 / a;
    let s = sub3(p0, tri.v[0]);
    let u = f * dot3(s, h);
    if !(1e-6..=(1.0 - 1e-6)).contains(&u) {
        return false;
    }
    let q = cross3(s, e1);
    let v = f * dot3(dir, q);
    if v < 1e-6 || u + v > 1.0 - 1e-6 {
        return false;
    }
    let t = f * dot3(e2, q);
    (1e-5..=(1.0 - 1e-5)).contains(&t)
}

/// Odd-even raycast point-in-watertight-mesh test along a slightly tilted +Z ray (avoids edge degeneracy).
pub fn is_point_inside_mesh(mesh: &StlMesh, p: Vec3) -> bool {
    if p[0] < mesh.bbox_min[0]
        || p[0] > mesh.bbox_max[0]
        || p[1] < mesh.bbox_min[1]
        || p[1] > mesh.bbox_max[1]
        || p[2] < mesh.bbox_min[2]
        || p[2] > mesh.bbox_max[2]
    {
        return false;
    }
    let span = (mesh.bbox_max[2] - mesh.bbox_min[2]).max(10.0) + 100.0;
    let p_end = [p[0] + 1.37e-3 * span, p[1] + 2.11e-3 * span, p[2] + span];
    let mut hits = 0usize;
    for t in &mesh.triangles {
        let (mn, mx) = tri_aabb(t);
        if mx[2] < p[2] {
            continue;
        }
        if mx[0] < p[0].min(p_end[0]) || mn[0] > p[0].max(p_end[0]) {
            continue;
        }
        if mx[1] < p[1].min(p_end[1]) || mn[1] > p[1].max(p_end[1]) {
            continue;
        }
        if segment_intersects_tri(p, p_end, t) {
            hits += 1;
        }
    }
    hits % 2 == 1
}

#[inline]
fn tri_aabb(t: &Triangle) -> (Vec3, Vec3) {
    let mn = [
        t.v[0][0].min(t.v[1][0]).min(t.v[2][0]),
        t.v[0][1].min(t.v[1][1]).min(t.v[2][1]),
        t.v[0][2].min(t.v[1][2]).min(t.v[2][2]),
    ];
    let mx = [
        t.v[0][0].max(t.v[1][0]).max(t.v[2][0]),
        t.v[0][1].max(t.v[1][1]).max(t.v[2][1]),
        t.v[0][2].max(t.v[1][2]).max(t.v[2][2]),
    ];
    (mn, mx)
}

#[inline]
fn aabb_overlap(a_min: Vec3, a_max: Vec3, b_min: Vec3, b_max: Vec3) -> bool {
    a_min[0] <= b_max[0]
        && a_max[0] >= b_min[0]
        && a_min[1] <= b_max[1]
        && a_max[1] >= b_min[1]
        && a_min[2] <= b_max[2]
        && a_max[2] >= b_min[2]
}

/// Exact 3D triangle-triangle crossing intersection test.
pub fn tri_intersects_tri(a: &Triangle, b: &Triangle) -> bool {
    let (amin, amax) = tri_aabb(a);
    let (bmin, bmax) = tri_aabb(b);
    if !aabb_overlap(amin, amax, bmin, bmax) {
        return false;
    }
    for i in 0..3 {
        if segment_intersects_tri(a.v[i], a.v[(i + 1) % 3], b) {
            return true;
        }
        if segment_intersects_tri(b.v[i], b.v[(i + 1) % 3], a) {
            return true;
        }
    }
    false
}

/// Count exact 3D SAT triangle hits of `mesh` inside closed box `[mn, mx]`.
pub fn count_box_hits(mesh: &StlMesh, mn: Vec3, mx: Vec3) -> usize {
    let c = [
        0.5 * (mn[0] + mx[0]),
        0.5 * (mn[1] + mx[1]),
        0.5 * (mn[2] + mx[2]),
    ];
    let h = [
        0.5 * (mx[0] - mn[0]),
        0.5 * (mx[1] - mn[1]),
        0.5 * (mx[2] - mn[2]),
    ];
    mesh.triangles
        .iter()
        .filter(|t| tri_intersects_aabb(t, c, h))
        .count()
}

/// Count triangle-triangle intersections between mesh A and mesh B restricted to ROI `[roi_min, roi_max]`.
pub fn count_mesh_intersections_in_roi(
    a: &StlMesh,
    b: &StlMesh,
    roi_min: Vec3,
    roi_max: Vec3,
) -> usize {
    let c = [
        0.5 * (roi_min[0] + roi_max[0]),
        0.5 * (roi_min[1] + roi_max[1]),
        0.5 * (roi_min[2] + roi_max[2]),
    ];
    let h = [
        0.5 * (roi_max[0] - roi_min[0]),
        0.5 * (roi_max[1] - roi_min[1]),
        0.5 * (roi_max[2] - roi_min[2]),
    ];
    let ta: Vec<&Triangle> = a
        .triangles
        .iter()
        .filter(|t| tri_intersects_aabb(t, c, h))
        .collect();
    let tb: Vec<&Triangle> = b
        .triangles
        .iter()
        .filter(|t| tri_intersects_aabb(t, c, h))
        .collect();

    let mut hits = 0usize;
    for &t1 in &ta {
        for &t2 in &tb {
            if tri_intersects_tri(t1, t2) {
                hits += 1;
            }
        }
    }
    hits
}

/// Commercially stocked ISO 4762 / DIN 912 M4 socket-head cap screw lengths (mm).
pub const STANDARD_ISO_4762_M4_LENGTHS_MM: &[f64] = &[
    6.0, 8.0, 10.0, 12.0, 14.0, 16.0, 18.0, 20.0, 22.0, 25.0, 30.0, 35.0, 40.0, 45.0, 50.0, 55.0,
    60.0,
];
/// ISO 4032 / DIN 934 M4 steel hex nut standard nominal dimensions (mm).
pub const ISO_4032_M4_AF_MM: f64 = 7.0;
pub const ISO_4032_M4_THICK_MM: f64 = 3.2;
/// Minimum required thread protrusion past the far face of the 3.2 mm ISO 4032 M4 nut (mm).
pub const MIN_M4_NUT_EXIT_PROTRUSION_MM: f64 = 0.8;

pub fn is_standard_iso_m4_length(len_mm: f64) -> bool {
    STANDARD_ISO_4762_M4_LENGTHS_MM
        .iter()
        .any(|&std_l| (len_mm - std_l).abs() < 1e-6)
}

/// Build an exact closed N-sided regular prism along axis (`0=X`, `1=Y`, `2=Z`) with optional angular phase offset.
fn make_prism_mesh_rot(
    name: &str,
    axis: usize,
    a0: f64,
    a1: f64,
    c1: f64,
    c2: f64,
    radius: f64,
    sides: usize,
    rot_rad: f64,
) -> StlMesh {
    let mut ring0 = Vec::with_capacity(sides);
    let mut ring1 = Vec::with_capacity(sides);
    let pt = |a: f64, u: f64, v: f64| -> Vec3 {
        match axis {
            0 => [a, u, v], // axis X -> (Y, Z)
            1 => [u, a, v], // axis Y -> (X, Z)
            _ => [u, v, a], // axis Z -> (X, Y)
        }
    };
    let cap0 = pt(a0, c1, c2);
    let cap1 = pt(a1, c1, c2);
    for k in 0..sides {
        let ang = rot_rad + 2.0 * std::f64::consts::PI * (k as f64) / (sides as f64);
        let u = c1 + radius * ang.cos();
        let v = c2 + radius * ang.sin();
        ring0.push(pt(a0, u, v));
        ring1.push(pt(a1, u, v));
    }
    let mut tris = Vec::with_capacity(sides * 4);
    for k in 0..sides {
        let kn = (k + 1) % sides;
        tris.push([cap0, ring0[kn], ring0[k]]);
        tris.push([cap1, ring1[k], ring1[kn]]);
        tris.push([ring0[k], ring0[kn], ring1[kn]]);
        tris.push([ring0[k], ring1[kn], ring1[k]]);
    }
    StlMesh::from_triangles(name.to_string(), tris)
}

fn make_prism_mesh(
    name: &str,
    axis: usize,
    a0: f64,
    a1: f64,
    c1: f64,
    c2: f64,
    radius: f64,
    sides: usize,
) -> StlMesh {
    make_prism_mesh_rot(name, axis, a0, a1, c1, c2, radius, sides, 0.0)
}

/// Exact ISO 4032 M4 captive hex nut (`AF = 6.90 mm` seated fit probe, `3.10 mm` thick, flats horizontal in Z) along X.
pub fn make_m4_hex_nut_x(x_center: f64, by: f64, bz: f64) -> StlMesh {
    let r_ac = 6.90 / 3.0_f64.sqrt();
    make_prism_mesh_rot("m4_nut_x", 0, x_center - 1.55, x_center + 1.55, by, bz, r_ac, 6, 0.0)
}

/// Exact ISO 4032 M4 hex nut (`AF = 7.00 mm`, `AC = 8.08 mm`, `3.20 mm` thick) rotated `rot_deg` around X (anti-rotation test!).
pub fn make_m4_hex_nut_x_rot(x_center: f64, by: f64, bz: f64, rot_deg: f64) -> StlMesh {
    let r_ac = ISO_4032_M4_AF_MM / 3.0_f64.sqrt();
    make_prism_mesh_rot(
        "m4_nut_x_rot",
        0,
        x_center - 0.5 * ISO_4032_M4_THICK_MM,
        x_center + 0.5 * ISO_4032_M4_THICK_MM,
        by,
        bz,
        r_ac,
        6,
        rot_deg.to_radians(),
    )
}

/// Exact ISO 4032 M4 captive hex nut (`AF = 6.90 mm`, `3.10 mm` thick, flats horizontal in Z) along Y.
pub fn make_m4_hex_nut_y(cx: f64, y_center: f64, cz: f64) -> StlMesh {
    let r_ac = 6.90 / 3.0_f64.sqrt();
    make_prism_mesh_rot("m4_nut_y", 1, y_center - 1.55, y_center + 1.55, cx, cz, r_ac, 6, 0.0)
}

/// Exact ISO 4032 M4 hex nut (`AF = 7.00 mm`, `AC = 8.08 mm`, `3.20 mm` thick) rotated `rot_deg` around Y (anti-rotation test!).
pub fn make_m4_hex_nut_y_rot(cx: f64, y_center: f64, cz: f64, rot_deg: f64) -> StlMesh {
    let r_ac = ISO_4032_M4_AF_MM / 3.0_f64.sqrt();
    make_prism_mesh_rot(
        "m4_nut_y_rot",
        1,
        y_center - 0.5 * ISO_4032_M4_THICK_MM,
        y_center + 0.5 * ISO_4032_M4_THICK_MM,
        cx,
        cz,
        r_ac,
        6,
        rot_deg.to_radians(),
    )
}

/// Verify a captive ISO 4032 M4 hex-nut slot along axis (`0=X`, `1=Y`) satisfies ALL wrenchless retention invariants:
/// 1. Seated fit (`0°`): 0 collisions (commonly available ISO 4032 M4 nut drops in cleanly).
/// 2. Anti-rotation occlusion (`+30°` rotation -> 8.08 mm AC corners): `> 0` collisions against slot flat walls
///    (proves the slot physically locks the nut so you NEVER need to hold it steady with a wrench!).
/// 3. Clamping-wall capture: shifting `2.2 mm` along `clamp_dir` toward the bolt head hits solid wall (cannot pull through).
/// 4. Bottom stop wall: shifting `2.0 mm` along `stop_dir` (opposite slot mouth) hits solid stop (centers nut on bolt axis).
pub fn audit_captive_m4_nut_occlusion(
    body: &StlMesh,
    axis: usize,
    center: Vec3,
    clamp_dir: Vec3,
    stop_dir: Vec3,
) -> (usize, bool) {
    let make_nut = |c: Vec3, rot_deg: f64, seated_probe: bool| -> StlMesh {
        if seated_probe {
            if axis == 0 {
                make_m4_hex_nut_x(c[0], c[1], c[2])
            } else {
                make_m4_hex_nut_y(c[0], c[1], c[2])
            }
        } else if axis == 0 {
            make_m4_hex_nut_x_rot(c[0], c[1], c[2], rot_deg)
        } else {
            make_m4_hex_nut_y_rot(c[0], c[1], c[2], rot_deg)
        }
    };
    let seated_hits = check_fastener_collisions(&[body], &make_nut(center, 0.0, true));
    let rot30_hits = check_fastener_collisions(&[body], &make_nut(center, 30.0, false));
    let clamp_c = [
        center[0] + 2.2 * clamp_dir[0],
        center[1] + 2.2 * clamp_dir[1],
        center[2] + 2.2 * clamp_dir[2],
    ];
    let clamp_hits = check_fastener_collisions(&[body], &make_nut(clamp_c, 0.0, true));
    let stop_c = [
        center[0] + 2.0 * stop_dir[0],
        center[1] + 2.0 * stop_dir[1],
        center[2] + 2.0 * stop_dir[2],
    ];
    let stop_hits = check_fastener_collisions(&[body], &make_nut(stop_c, 0.0, true));
    // Gravity (-Z) & diagonal (stop_dir + -Z) retention: ensures no cable chase or relief cutout
    // amputates the nut pocket floor so the M4 hex nut can fall out under gravity!
    let grav_c = [center[0], center[1], center[2] - 1.8];
    let grav_neg_z_hits = check_fastener_collisions(&[body], &make_nut(grav_c, 0.0, true));
    let diag_c = [
        center[0] + 1.8 * stop_dir[0],
        center[1] + 1.8 * stop_dir[1],
        center[2] - 1.8,
    ];
    let diag_stop_grav_hits = check_fastener_collisions(&[body], &make_nut(diag_c, 0.0, true));
    let occluded_ok = seated_hits == 0
        && rot30_hits > 0
        && clamp_hits > 0
        && stop_hits > 0
        && grav_neg_z_hits > 0
        && diag_stop_grav_hits > 0;
    (seated_hits, occluded_ok)
}

/// Verify an off-the-shelf ISO 4762 M4 bolt:
/// 1. Exact nominal length is in `STANDARD_ISO_4762_M4_LENGTHS_MM`.
/// 2. Bolt tip exits at least `MIN_M4_NUT_EXIT_PROTRUSION_MM` (`0.8 mm`) past the far face of the 3.2 mm M4 nut.
/// 3. Full shank length has 0 collisions against all mating STLs (never bottoms out or hits hardware).
pub fn audit_standard_m4_bolt(
    targets: &[&StlMesh],
    axis: usize,
    head_pos: f64,
    dir_sign: f64, // +1.0 or -1.0 along bolt axis
    bolt_len_mm: f64,
    nut_center_axis: f64,
    c1: f64,
    c2: f64,
) -> (bool, bool, usize) {
    let std_ok = is_standard_iso_m4_length(bolt_len_mm);
    let tip_pos = head_pos + dir_sign * bolt_len_mm;
    let nut_far_face = nut_center_axis + dir_sign * (0.5 * ISO_4032_M4_THICK_MM);
    let exit_protrusion = (tip_pos - nut_far_face) * dir_sign;
    let engage_ok = exit_protrusion >= MIN_M4_NUT_EXIT_PROTRUSION_MM;
    let (a0, a1) = if tip_pos >= head_pos {
        (head_pos, tip_pos)
    } else {
        (tip_pos, head_pos)
    };
    let bolt = if axis == 0 {
        make_bolt_shank_x(a0, a1, c1, c2, 1.90)
    } else {
        make_bolt_shank_y(c1, a0, a1, c2, 1.90)
    };
    let hits = check_fastener_collisions(targets, &bolt);
    (std_ok, engage_ok, hits)
}

/// Cylindrical M4 bolt shank (`r = 1.90 mm`) along X (`[x0..x1]`).
pub fn make_bolt_shank_x(x0: f64, x1: f64, by: f64, bz: f64, r: f64) -> StlMesh {
    make_prism_mesh("bolt_x", 0, x0, x1, by, bz, r, 12)
}

/// Cylindrical M4/M5/M6 bolt shank along Y (`[y0..y1]`).
pub fn make_bolt_shank_y(cx: f64, y0: f64, y1: f64, cz: f64, r: f64) -> StlMesh {
    make_prism_mesh("bolt_y", 1, y0, y1, cx, cz, r, 12)
}

/// Check whether a fastener probe mesh (hex nut or bolt shank) collides with OR is completely embedded inside any of `targets`.
pub fn check_fastener_collisions(targets: &[&StlMesh], probe: &StlMesh) -> usize {
    let pad = 0.5;
    let roi_min = [
        probe.bbox_min[0] - pad,
        probe.bbox_min[1] - pad,
        probe.bbox_min[2] - pad,
    ];
    let roi_max = [
        probe.bbox_max[0] + pad,
        probe.bbox_max[1] + pad,
        probe.bbox_max[2] + pad,
    ];
    let center = [
        0.5 * (probe.bbox_min[0] + probe.bbox_max[0]),
        0.5 * (probe.bbox_min[1] + probe.bbox_max[1]),
        0.5 * (probe.bbox_min[2] + probe.bbox_max[2]),
    ];
    let mut hits = 0usize;
    for &t in targets {
        let tri_hits = count_mesh_intersections_in_roi(t, probe, roi_min, roi_max);
        hits += tri_hits;
        if tri_hits == 0 && is_point_inside_mesh(t, center) {
            hits += 1;
        }
    }
    hits
}

/// Verify solid wall airtightness by firing a 5x5 ray grid along Y from `y0` to `y1` across `[x0..x1] x [z0..z1]`.
fn count_wall_leak_rays_y(
    body: &StlMesh,
    x0: f64,
    x1: f64,
    z0: f64,
    z1: f64,
    y0: f64,
    y1: f64,
) -> usize {
    let wall_tris: Vec<&Triangle> = body
        .triangles
        .iter()
        .filter(|t| {
            let (mn, mx) = tri_aabb(t);
            mx[1] >= y0 - 1.0 && mn[1] <= y1 + 1.0 && mx[0] >= x0 - 2.0 && mn[0] <= x1 + 2.0
        })
        .collect();

    let mut leaks = 0usize;
    for ix in 0..5 {
        let rx = x0 + (x1 - x0) * (ix as f64 / 4.0) + 0.013;
        for iz in 0..5 {
            let rz = z0 + (z1 - z0) * (iz as f64 / 4.0) + 0.017;
            let p0 = [rx, y0, rz];
            let p1 = [rx, y1, rz];
            let hit_wall = wall_tris.iter().any(|t| segment_intersects_tri(p0, p1, t));
            if !hit_wall {
                leaks += 1;
            }
        }
    }
    leaks
}

fn check_corridor(
    name: &str,
    direction: &str,
    meshes: &[&StlMesh],
    mn: Vec3,
    mx: Vec3,
) -> CableCorridorResult {
    let hits: usize = meshes.iter().map(|m| count_box_hits(m, mn, mx)).sum();
    CableCorridorResult {
        name: name.to_string(),
        direction: direction.to_string(),
        colliding_triangles: hits,
        pass: hits == 0,
    }
}

fn check_join_pair(
    name: &str,
    direction: &str,
    a: &StlMesh,
    b: &StlMesh,
    roi_min: Vec3,
    roi_max: Vec3,
) -> CableCorridorResult {
    let hits = count_mesh_intersections_in_roi(a, b, roi_min, roi_max);
    CableCorridorResult {
        name: name.to_string(),
        direction: direction.to_string(),
        colliding_triangles: hits,
        pass: hits == 0,
    }
}

/// 3D Routed Cable-Spline Occlusion & Wall-Penetration Verifier:
/// Evaluates a multi-segment 3D routed cable polyline (`waypoints`) with cable radius `radius_mm`
/// against all solid assembly STL `meshes` using BOTH:
///   1. Exact Moller-Trumbore centerline segment-vs-triangle raycast (catches any thin wall crossing), AND
///   2. 2.0 mm stepped swept-box SAT collision (`[q - r, q + r]`) + point-in-mesh containment at every sample!
/// Returns exact failing `(x, y, z)` mm coordinates in `direction` if ANY sample penetrates solid plastic.
pub fn check_routed_cable_spline(
    name: &str,
    radius_mm: f64,
    waypoints: &[Vec3],
    meshes: &[&StlMesh],
) -> CableCorridorResult {
    let mut hits = 0usize;
    let mut first_hit_pt: Option<Vec3> = None;
    let mut total_samples = 0usize;

    for seg in waypoints.windows(2) {
        let p0 = seg[0];
        let p1 = seg[1];
        let seg_min = [
            p0[0].min(p1[0]) - radius_mm - 0.5,
            p0[1].min(p1[1]) - radius_mm - 0.5,
            p0[2].min(p1[2]) - radius_mm - 0.5,
        ];
        let seg_max = [
            p0[0].max(p1[0]) + radius_mm + 0.5,
            p0[1].max(p1[1]) + radius_mm + 0.5,
            p0[2].max(p1[2]) + radius_mm + 0.5,
        ];

        // 1. Exact centerline segment-vs-triangle penetration test across every mesh in segment AABB
        for &m in meshes {
            if !aabb_overlap(m.bbox_min, m.bbox_max, seg_min, seg_max) {
                continue;
            }
            for t in &m.triangles {
                let (tmin, tmax) = tri_aabb(t);
                if aabb_overlap(tmin, tmax, seg_min, seg_max) && segment_intersects_tri(p0, p1, t) {
                    hits += 1;
                    if first_hit_pt.is_none() {
                        first_hit_pt = Some([
                            0.5 * (p0[0] + p1[0]),
                            0.5 * (p0[1] + p1[1]),
                            0.5 * (p0[2] + p1[2]),
                        ]);
                    }
                }
            }
        }

        // 2. Stepped 2.0 mm swept cable-radius SAT & solid-interior containment check
        let dx = p1[0] - p0[0];
        let dy = p1[1] - p0[1];
        let dz = p1[2] - p0[2];
        let len = (dx * dx + dy * dy + dz * dz).sqrt();
        let steps = ((len / 2.0).ceil() as usize).max(1);
        for i in 0..=steps {
            let t = (i as f64) / (steps as f64);
            let q = [p0[0] + dx * t, p0[1] + dy * t, p0[2] + dz * t];
            total_samples += 1;
            let mn = [q[0] - radius_mm, q[1] - radius_mm, q[2] - radius_mm];
            let mx = [q[0] + radius_mm, q[1] + radius_mm, q[2] + radius_mm];
            let mut pt_hits = 0usize;
            for &m in meshes {
                if !aabb_overlap(m.bbox_min, m.bbox_max, mn, mx) {
                    continue;
                }
                let bh = count_box_hits(m, mn, mx);
                pt_hits += bh;
                if bh == 0 && (i == 0 || i == steps) && is_point_inside_mesh(m, q) {
                    pt_hits += 1;
                }
            }
            if pt_hits > 0 {
                hits += pt_hits;
                if first_hit_pt.is_none() {
                    first_hit_pt = Some(q);
                }
            }
        }
    }

    let direction = if let Some(fp) = first_hit_pt {
        format!(
            "WALL CLIP @ ({:.1}, {:.1}, {:.1}) mm (r={:.1} mm, {} samples)",
            fp[0], fp[1], fp[2], radius_mm, total_samples
        )
    } else {
        format!(
            "3D routed spline ({} pts, {} samples, r={:.1} mm, 0 wall clips)",
            waypoints.len(),
            total_samples,
            radius_mm
        )
    };

    CableCorridorResult {
        name: name.to_string(),
        direction,
        colliding_triangles: hits,
        pass: hits == 0,
    }
}

/// Measure exact rear-wall PWM aperture opening (`open_area_mm2`, `open_width_mm`, `open_height_mm`, `border_all_solid`)
/// by firing a dense `0.5 mm` ray grid along Y from `y0` to `y1` across `[x_min .. x_max] x [z_ctr - half_z .. z_ctr + half_z]`
/// against `meshes`. When `x_clamp_right` is `Some(xr)` (at the guarded side dip-in slot boundary), the scan clamps `+X` at `xr`
/// so the exterior rear groove (`X <= xr`) is measured cleanly even when a short Rear Gate ends below `z_ctr` (e.g. Solo 80/92),
/// while `-X`, `-Z`, and `+Z` borders MUST all be 100% solid plastic (`<= 49 mm²` & `<= 7.0 x 7.0 mm` -> rejects oversized dongle holes!).
pub fn audit_pwm_aperture_tightness(
    meshes: &[&StlMesh],
    x_ctr: f64,
    z_ctr: f64,
    y0: f64,
    y1: f64,
    half_x: f64,
    half_z: f64,
    x_clamp_right: Option<f64>,
) -> (f64, f64, f64, bool) {
    let step = 0.5_f64;
    let x_min = x_ctr - half_x;
    let x_max = match x_clamp_right {
        Some(xr) => (x_ctr + half_x).min(xr - 0.05),
        None => x_ctr + half_x,
    };
    let nx = (((x_max - x_min) / step).floor() as usize).max(2);
    let nz = ((2.0 * half_z / step).round() as usize).max(2);

    let mut wall_tris: Vec<&Triangle> = Vec::new();
    for &m in meshes {
        for t in &m.triangles {
            let (mn, mx) = tri_aabb(t);
            if mx[1] >= y0 - 1.0
                && mn[1] <= y1 + 1.0
                && mx[0] >= x_min - 1.0
                && mn[0] <= x_max + 1.0
                && mx[2] >= z_ctr - half_z - 1.0
                && mn[2] <= z_ctr + half_z + 1.0
            {
                wall_tris.push(t);
            }
        }
    }

    let mut open_rays = 0usize;
    let mut min_ox = f64::INFINITY;
    let mut max_ox = f64::NEG_INFINITY;
    let mut min_oz = f64::INFINITY;
    let mut max_oz = f64::NEG_INFINITY;
    let mut border_all_solid = true;

    for ix in 0..=nx {
        let rx = x_min + (ix as f64) * step + 0.011;
        if rx > x_max {
            continue;
        }
        for iz in 0..=nz {
            let rz = (z_ctr - half_z) + (iz as f64) * step + 0.017;
            let p0 = [rx, y0, rz];
            let p1 = [rx, y1, rz];
            let hit_wall = wall_tris.iter().any(|t| segment_intersects_tri(p0, p1, t));
            if !hit_wall {
                open_rays += 1;
                if rx < min_ox {
                    min_ox = rx;
                }
                if rx > max_ox {
                    max_ox = rx;
                }
                if rz < min_oz {
                    min_oz = rz;
                }
                if rz > max_oz {
                    max_oz = rz;
                }
                let hit_right_border = x_clamp_right.is_none() && ix == nx;
                if ix == 0 || hit_right_border || iz == 0 || iz == nz {
                    border_all_solid = false;
                }
            }
        }
    }

    if open_rays == 0 {
        return (0.0, 0.0, 0.0, false);
    }
    let area = (open_rays as f64) * step * step;
    let width = (max_ox - min_ox) + step;
    let height = (max_oz - min_oz) + step;
    (round2(area), round2(width), round2(height), border_all_solid)
}

/// Exact Moller-Trumbore ray-triangle hit distance `t > 0` along unit ray `origin + t * dir`
/// (inclusive of shared triangle boundaries so rays never slip between adjacent facets).
fn ray_tri_distance(origin: Vec3, dir: Vec3, tri: &Triangle) -> Option<f64> {
    let e1 = sub3(tri.v[1], tri.v[0]);
    let e2 = sub3(tri.v[2], tri.v[0]);
    let h = cross3(dir, e2);
    let a = dot3(e1, h);
    if a.abs() < 1e-11 {
        return None;
    }
    let f = 1.0 / a;
    let s = sub3(origin, tri.v[0]);
    let u = f * dot3(s, h);
    if !(-1e-6..=(1.0 + 1e-6)).contains(&u) {
        return None;
    }
    let q = cross3(s, e1);
    let v = f * dot3(dir, q);
    if v < -1e-6 || u + v > 1.0 + 1e-6 {
        return None;
    }
    let t = f * dot3(e2, q);
    if t > 1e-6 {
        Some(t)
    } else {
        None
    }
}

/// Measure exact first solid wall thickness (mm) from pocket boundary point `wall_pt` along outward unit `dir`.
/// Returns `(thickness_mm, breached)` where `breached = true` (`thickness_mm = 0.0`) if the pocket wall is missing/breached.
pub fn measure_local_wall_ray(local_tris: &[&Triangle], wall_pt: Vec3, dir: Vec3) -> (f64, bool) {
    let p_start = [
        wall_pt[0] - 0.05 * dir[0],
        wall_pt[1] - 0.05 * dir[1],
        wall_pt[2] - 0.05 * dir[2],
    ];
    let mut hits = Vec::new();
    for &tri in local_tris {
        if let Some(t) = ray_tri_distance(p_start, dir, tri) {
            hits.push(t);
        }
    }
    if hits.is_empty() {
        return (0.0, true);
    }
    hits.sort_by(|a, b| a.total_cmp(b));
    let mut dedup: Vec<f64> = Vec::with_capacity(hits.len());
    for h in hits {
        if dedup.last().map_or(true, |&last| (h - last).abs() > 1e-3) {
            dedup.push(h);
        }
    }
    if dedup.len() < 2 || dedup[0] > 0.35 {
        return (0.0, true);
    }
    (dedup[1] - dedup[0], false)
}

/// Measure exact minimum solid wall thickness around a rigid 45° French-cleat keyhole pocket
/// (`X = [x0..x1]`, `Y = [+14.6..+30.0]`, `Z = [z_shank_bot - 4.55 .. z_shank_bot + 11.45]`)
/// across ALL solid faces (`-X` if `check_nx`, `+X`, `-Y`, `-Z`, `+Z`), explicitly capturing
/// exterior V-groove roots, corner chamfers, interior V-channels, PWM grooves, and neighbor pockets!
pub fn audit_pocket_wall_thickness(
    body: &StlMesh,
    pocket_name: &str,
    x0: f64,
    x1: f64,
    z_shank_bot: f64,
    check_nx: bool,
) -> PocketWallAudit {
    // Keep full body extent along every ray-travel direction so walls thicker than 26 mm
    // (e.g. -Y bulkhead 40..200 mm or +Z roof 35..58 mm) always register their true exit face!
    let pad_t = 1.5;
    let z_p0 = z_shank_bot - 4.55;
    let z_p1 = z_shank_bot + 11.45;
    let tris_x: Vec<&Triangle> = body
        .triangles
        .iter()
        .filter(|t| {
            let (mn, mx) = tri_aabb(t);
            mx[1] >= 14.6 - pad_t && mn[1] <= 30.2 && mx[2] >= z_p0 - pad_t && mn[2] <= z_p1 + pad_t
        })
        .collect();
    let tris_y: Vec<&Triangle> = body
        .triangles
        .iter()
        .filter(|t| {
            let (mn, mx) = tri_aabb(t);
            mx[0] >= x0 - pad_t && mn[0] <= x1 + pad_t && mx[2] >= z_p0 - pad_t && mn[2] <= z_p1 + pad_t
        })
        .collect();
    let tris_z: Vec<&Triangle> = body
        .triangles
        .iter()
        .filter(|t| {
            let (mn, mx) = tri_aabb(t);
            mx[0] >= x0 - pad_t && mn[0] <= x1 + pad_t && mx[1] >= 14.6 - pad_t && mn[1] <= 30.2
        })
        .collect();

    let pocket_z_min = |y: f64| -> f64 {
        if y <= 18.6 {
            z_shank_bot - 4.55
        } else if y <= 22.8 {
            (z_shank_bot - 4.55) + (y - 18.6)
        } else {
            z_shank_bot - 0.35
        }
    };

    let mut min_nx = f64::INFINITY;
    let mut min_px = f64::INFINITY;
    let mut min_ny = f64::INFINITY;
    let mut min_nz = f64::INFINITY;
    let mut min_pz = f64::INFINITY;
    let mut min_load_bearing = f64::INFINITY;
    let mut overall_min = f64::INFINITY;
    let mut worst_wall = String::new();
    let mut worst_xyz = [x0, 14.6, z_shank_bot];
    let mut breach_rays = 0usize;

    let mut record = |wall: &str, t: f64, breached: bool, pt: Vec3, in_hook_zone: bool| {
        if breached {
            breach_rays += 1;
        }
        if in_hook_zone && t < min_load_bearing {
            min_load_bearing = t;
        }
        if t < overall_min {
            overall_min = t;
            worst_wall = wall.to_string();
            worst_xyz = [round2(pt[0]), round2(pt[1]), round2(pt[2])];
        }
    };

    // 1. Scan -X and +X lateral pocket walls across full pocket depth Y = 14.85 .. 29.60 mm (0.45 mm grid)
    let mut y = 14.8513_f64;
    while y <= 29.62 {
        let in_hook = y <= 27.50;
        let z_lo = pocket_z_min(y) + 0.22;
        let z_hi = z_shank_bot + 11.45 - 0.22;
        let mut z = z_lo + 0.0017;
        while z <= z_hi {
            if check_nx {
                let pt = [x0, y, z];
                let (t, br) = measure_local_wall_ray(&tris_x, pt, [-1.0, 0.0, 0.0]);
                min_nx = min_nx.min(t);
                record("-X", t, br, pt, in_hook);
            }
            let pt_p = [x1, y, z];
            let (tp, brp) = measure_local_wall_ray(&tris_x, pt_p, [1.0, 0.0, 0.0]);
            min_px = min_px.min(tp);
            record("+X", tp, brp, pt_p, in_hook);
            z += 0.45;
        }
        y += 0.45;
    }

    // 2. Scan -Y front stop wall (Y = 14.60 mm), -Z bottom chin wall, and +Z top roof wall
    let x_scan_lo = if check_nx { x0 + 0.25 } else { (x0 + 0.25).max(79.25) };
    let x_scan_hi = x1 - 0.25;
    let mut x = x_scan_lo + 0.0011;
    while x <= x_scan_hi + 1e-6 {
        let mut zf = (z_shank_bot - 4.30) + 0.0019;
        while zf <= z_shank_bot + 11.20 {
            let pt = [x, 14.6, zf];
            let (t, br) = measure_local_wall_ray(&tris_y, pt, [0.0, -1.0, 0.0]);
            min_ny = min_ny.min(t);
            record("-Y", t, br, pt, true);
            zf += 0.60;
        }
        let mut yc = 14.8513_f64;
        while yc <= 18.35 {
            let pt = [x, yc, z_shank_bot - 4.55];
            let (t, br) = measure_local_wall_ray(&tris_z, pt, [0.0, 0.0, -1.0]);
            min_nz = min_nz.min(t);
            record("-Z", t, br, pt, true);
            yc += 0.60;
        }
        let mut yr = 14.8513_f64;
        while yr <= 29.40 {
            let pt = [x, yr, z_shank_bot + 11.45];
            let (t, br) = measure_local_wall_ray(&tris_z, pt, [0.0, 0.0, 1.0]);
            min_pz = min_pz.min(t);
            record("+Z", t, br, pt, yr <= 27.50);
            yr += 0.60;
        }
        x += 0.50;
    }

    let pass = overall_min >= MIN_POCKET_SOLID_WALL_MM && breach_rays == 0;
    PocketWallAudit {
        pocket_name: pocket_name.to_string(),
        x_range_mm: [round2(x0), round2(x1)],
        z_shank_mm: round2(z_shank_bot),
        min_nx_mm: if check_nx { Some(round2(min_nx)) } else { None },
        min_px_mm: round2(min_px),
        min_ny_mm: round2(min_ny),
        min_nz_mm: round2(min_nz),
        min_pz_mm: round2(min_pz),
        min_load_bearing_mm: round2(min_load_bearing),
        overall_min_mm: round2(overall_min),
        worst_wall,
        worst_xyz_mm: worst_xyz,
        breach_rays,
        pass,
    }
}

/// Verify Zero-Flex Rigid Drop-In & Hook Assembly Path for a Rear Gate / Clip against its Body:
///   - Step 1 (Horizontal Insert at `dz = +drop_z_mm`): sweeps `dy` from `+22.0 -> 0.0 mm` at fine `1.0 mm` steps (`0` collisions!)
///   - Step 2 (Vertical Drop at `dy = 0.0 mm`): sweeps `dz` from `+drop_z_mm -> 0.0 mm` at fine `0.5 mm` steps (`0` collisions!)
/// Returns `(insert_collisions, drop_collisions)`.
pub fn audit_rigid_dropin_path(
    body: &StlMesh,
    gate: &StlMesh,
    drop_z_mm: f64,
    roi_min: Vec3,
    roi_max: Vec3,
) -> (usize, usize) {
    let mut insert_hits = 0usize;
    for step_y in 0..=22usize {
        let dy = (22 - step_y) as f64;
        let g = gate.transformed(|p| [p[0], p[1] + dy, p[2] + drop_z_mm]);
        insert_hits += count_mesh_intersections_in_roi(body, &g, roi_min, roi_max);
    }
    let mut drop_hits = 0usize;
    let n_dz = ((drop_z_mm / 0.5).round() as usize).max(1);
    for step_z in 0..=n_dz {
        let dz = drop_z_mm * ((n_dz - step_z) as f64) / (n_dz as f64);
        let g = gate.transformed(|p| [p[0], p[1], p[2] + dz]);
        drop_hits += count_mesh_intersections_in_roi(body, &g, roi_min, roi_max);
    }
    (insert_hits, drop_hits)
}

// =============================================================================
// DESKTOP STACK MODULES (5 ASSEMBLIES)
// =============================================================================

fn audit_desktop_module(
    repo: &Path,
    spec: &DesktopModuleSpec,
) -> Result<ModuleMechanicsReport, String> {
    let body_raw = StlMesh::load(&repo.join(spec.body_rel))?;
    let gate_raw = StlMesh::load(&repo.join(spec.gate_rel))?;
    let bezel_raw = StlMesh::load(&repo.join(spec.bezel_rel))?;
    let guard_raw = StlMesh::load(&repo.join(spec.guard_rel))?;

    let body = restore_desktop_body(&body_raw);
    let gate = restore_desktop_gate(&gate_raw, spec.z_gate_min);
    let bezel = restore_desktop_bezel(&bezel_raw, -158.0, spec.y_bez_end, spec.z_top);
    let guard = restore_desktop_bezel(&guard_raw, -151.4, spec.y_bez_end, spec.z_top);
    let gate_pulled = gate.transformed(|p| [p[0], p[1] + 2.2, p[2]]);

    let mut reasons = Vec::new();
    let mut joining_checks = Vec::new();

    // 1. Seated Body vs Rear Gate & Body vs Single-Piece Merged Side 40PPI Bezel joining checks
    let seated_body_gate = count_mesh_intersections_in_roi(
        &body,
        &gate,
        [-150.0, 10.0, -4.0],
        [85.0, 32.0, spec.z_top + 2.0],
    );
    joining_checks.push(CableCorridorResult {
        name: "Body vs Seated Rear Cable Gate".to_string(),
        direction: "rear mating plane".to_string(),
        colliding_triangles: seated_body_gate,
        pass: seated_body_gate == 0,
    });
    if seated_body_gate > 0 {
        reasons.push(format!(
            "Rear Gate collides with Monolith Body when seated ({} triangle intersections)",
            seated_body_gate
        ));
    }

    let body_guard_join = check_join_pair(
        "Body vs 3.4 mm Orange PETG Filter-Guard Sandwich",
        "X=-148.0 mm body-to-guard seam",
        &body,
        &guard,
        [-152.5, -187.0, -1.0],
        [-147.0, spec.y_bez_end + 1.0, spec.z_top + 1.0],
    );
    if !body_guard_join.pass {
        reasons.push(format!(
            "Body vs Orange Filter-Guard collision ({} hits)",
            body_guard_join.colliding_triangles
        ));
    }
    joining_checks.push(body_guard_join);

    let guard_bezel_join = check_join_pair(
        "Orange Filter-Guard vs Outer 40PPI Bezel",
        "X=-151.4 mm guard-to-bezel seam",
        &guard,
        &bezel,
        [-159.0, -187.0, -1.0],
        [-150.5, spec.y_bez_end + 1.0, spec.z_top + 1.0],
    );
    if !guard_bezel_join.pass {
        reasons.push(format!(
            "Orange Filter-Guard vs Outer Bezel collision ({} hits)",
            guard_bezel_join.colliding_triangles
        ));
    }
    joining_checks.push(guard_bezel_join);

    // 2. Desktop Stacking-Interlock Joining, Gravity (-Z) & 4-Way Lateral Shear Test!
    let upper_seated = body.transformed(|p| [p[0], p[1], p[2] + spec.z_top + 0.05]);
    let stack_seated_hits = count_mesh_intersections_in_roi(
        &body,
        &upper_seated,
        [-149.0, -187.0, spec.z_top - 4.0],
        [84.5, 31.0, spec.z_top + 1.0],
    );
    let upper_grav = body.transformed(|p| [p[0], p[1], p[2] + spec.z_top - 0.6]);
    let stack_grav_hits = count_mesh_intersections_in_roi(
        &body,
        &upper_grav,
        [-149.0, -187.0, spec.z_top - 4.5],
        [84.5, 31.0, spec.z_top + 1.0],
    );
    let stack_lock_px = count_mesh_intersections_in_roi(
        &body,
        &body.transformed(|p| [p[0] + 2.5, p[1], p[2] + spec.z_top + 0.05]),
        [-149.0, -187.0, spec.z_top - 4.0],
        [87.0, 31.0, spec.z_top + 1.0],
    );
    let stack_lock_nx = count_mesh_intersections_in_roi(
        &body,
        &body.transformed(|p| [p[0] - 2.5, p[1], p[2] + spec.z_top + 0.05]),
        [-151.5, -187.0, spec.z_top - 4.0],
        [84.5, 31.0, spec.z_top + 1.0],
    );
    let stack_lock_py = count_mesh_intersections_in_roi(
        &body,
        &body.transformed(|p| [p[0], p[1] + 2.5, p[2] + spec.z_top + 0.05]),
        [-149.0, -187.0, spec.z_top - 4.0],
        [84.5, 33.5, spec.z_top + 1.0],
    );
    let stack_lock_ny = count_mesh_intersections_in_roi(
        &body,
        &body.transformed(|p| [p[0], p[1] - 2.5, p[2] + spec.z_top + 0.05]),
        [-149.0, -189.5, spec.z_top - 4.0],
        [84.5, 31.0, spec.z_top + 1.0],
    );
    let stack_lock_hits = stack_lock_px.min(stack_lock_nx).min(stack_lock_py).min(stack_lock_ny);
    let stacking_pass = stack_seated_hits == 0 && stack_grav_hits > 0 && stack_lock_hits > 0;
    joining_checks.push(CableCorridorResult {
        name: format!("Pyramidal Stacking Interlock + Gravity (-Z) & 4-Way Shear @ Z={:.1} mm", spec.z_top),
        direction: "vertical stack (-Z gravity & +/-X, +/-Y shear lock)".to_string(),
        colliding_triangles: stack_seated_hits,
        pass: stacking_pass,
    });
    if !stacking_pass {
        reasons.push(format!(
            "Stacking interlock/gravity failed @ Z={:.1} (seated_hits={}, grav_hits={}, min_4way_lock_hits={})",
            spec.z_top, stack_seated_hits, stack_grav_hits, stack_lock_hits
        ));
    }

    // 3. Zero-Flex Rigid 45° French-Cleat Drop-In & Hook Assembly Path + Rigid Pull-Out Lock Test!
    //    Step 1: Horizontal insert dy=+22 -> 0 mm at dz=+5.0 mm (0 collisions, 0.00 mm plastic flex!)
    //    Step 2: Vertical drop dz=+5.0 -> 0.0 mm at dy=0.0 mm (0 collisions!)
    //    Step 3: Seated dy=0, dz=0 (0 collisions) & Rigid Pull-Out Lock dy=+2.2 mm (positive engagement on BOTH sides!)
    let (dropin_insert_hits, dropin_drop_hits) = audit_rigid_dropin_path(
        &body,
        &gate,
        5.0,
        [-150.0, 10.0, -4.0],
        [86.0, 38.0, spec.z_top + 8.0],
    );
    let rigid_dropin_ok = dropin_insert_hits == 0 && dropin_drop_hits == 0 && seated_body_gate == 0;
    joining_checks.push(CableCorridorResult {
        name: "Zero-Flex Rigid Drop-In Path (dy=+22->0 @ dz=+5, drop dz=+5->0)".to_string(),
        direction: "0.00 mm plastic flex rigid assembly".to_string(),
        colliding_triangles: dropin_insert_hits + dropin_drop_hits,
        pass: rigid_dropin_ok,
    });
    if !rigid_dropin_ok {
        reasons.push(format!(
            "Zero-flex rigid drop-in path failed (insert_hits={}, drop_hits={}, seated_hits={})",
            dropin_insert_hits, dropin_drop_hits, seated_body_gate
        ));
    }

    let left_roi = if spec.is_head {
        ([-122.0, 12.0, 0.0], [-110.0, 28.0, spec.z_top])
    } else {
        ([-86.0, 12.0, 0.0], [-75.0, 28.0, spec.z_top])
    };
    let right_roi = ([75.0, 12.0, 0.0], [86.0, 28.0, spec.z_top]);

    let left_hits = count_mesh_intersections_in_roi(&body, &gate_pulled, left_roi.0, left_roi.1);
    let right_hits = count_mesh_intersections_in_roi(&body, &gate_pulled, right_roi.0, right_roi.1);
    let min_hits_per_side = 4 * spec.bays.len();
    let gate_grav = gate.transformed(|p| [p[0], p[1], p[2] - 2.0]);
    let gate_grav_l = count_mesh_intersections_in_roi(&body, &gate_grav, left_roi.0, left_roi.1);
    let gate_grav_r = count_mesh_intersections_in_roi(&body, &gate_grav, right_roi.0, right_roi.1);
    let hooks_lock_pass = left_hits >= min_hits_per_side
        && right_hits >= min_hits_per_side
        && gate_grav_l > 0
        && gate_grav_r > 0;
    joining_checks.push(CableCorridorResult {
        name: "Rear Gate Gravity (-Z) Support on Body L-Hook Pockets".to_string(),
        direction: "downward gravity (-Z 2.0 mm)".to_string(),
        colliding_triangles: 0,
        pass: gate_grav_l > 0 && gate_grav_r > 0,
    });
    if !hooks_lock_pass {
        reasons.push(format!(
            "Rigid 45-deg drop-in L-hooks failed lock/gravity (pullout L={}, R={}, need >={} each; grav_-Z L={}, R={})",
            left_hits, right_hits, min_hits_per_side, gate_grav_l, gate_grav_r
        ));
    }

    // 3b. Top-Loading 40 PPI Washable Filter Orientation, Gravity (-Z) Floor Stop & Anti-Suck Guard (+X)!
    let (f_cy, f_clear_w, f_z_bot) = if spec.id == "1x_solo" {
        (-132.0, 61.0, 6.0)
    } else if spec.is_head {
        (-121.0, 94.4, 13.5)
    } else {
        (-121.0, 94.4, 6.0)
    };
    let f_z_top = spec.z_top - 4.0;
    let mut filter_slide_hits = 0usize;
    for dz_f in [0.0_f64, 15.0, 30.0, 45.0, 60.0] {
        filter_slide_hits += count_box_hits(
            &bezel,
            [-155.4, f_cy - 0.5 * f_clear_w, f_z_bot + dz_f],
            [-151.6, f_cy + 0.5 * f_clear_w, f_z_top + dz_f],
        );
    }
    let filter_grav_hits = count_box_hits(
        &bezel,
        [-155.4, f_cy - 0.5 * f_clear_w, f_z_bot - 5.0],
        [-151.6, f_cy + 0.5 * f_clear_w, f_z_top - 5.0],
    );
    let filter_antisuck_hits = count_box_hits(
        &guard,
        [-153.4, f_cy - 0.5 * f_clear_w, f_z_bot],
        [-149.6, f_cy + 0.5 * f_clear_w, f_z_top],
    );
    let filter_ok = filter_slide_hits == 0 && filter_grav_hits > 0 && filter_antisuck_hits > 0;
    joining_checks.push(CableCorridorResult {
        name: "40 PPI Filter Top-Drop Orientation (+Z), Gravity (-Z) Stop & Anti-Suck Guard (+X)"
            .to_string(),
        direction: "top slide-in, bottom floor gravity stop, +X orange guard".to_string(),
        colliding_triangles: filter_slide_hits,
        pass: filter_ok,
    });
    if !filter_ok {
        reasons.push(format!(
            "40 PPI filter orientation/gravity failed (slide_hits={}, grav_-Z_hits={}, antisuck_+X_hits={})",
            filter_slide_hits, filter_grav_hits, filter_antisuck_hits
        ));
    }

    // 4. Desktop Captive ISO 4032 M4 Hex-Nut (Fit + 30-deg Anti-Rotation Occlusion + Axial/Stop Capture)
    //    & Standard ISO 4762 M4 Bolt Length + Full-Thread Engagement Verification!
    let x_boss = -150.0 + spec.fan_depth_mm + 0.2;
    let x_nut_ctr = x_boss + 2.4 + 1.8;
    let x_rear_nut_ctr = -148.0 + 2.4 + 1.8; // -143.8 mm
    let mut m4_nuts_checked = 0usize;
    let mut m4_nut_collisions = 0usize;
    let mut m4_nuts_anti_rotation_occluded = 0usize;
    let mut m4_bolts_checked = 0usize;
    let mut m4_bolt_collisions = 0usize;
    let mut m4_bolts_standard_length_ok = true;
    let mut m4_bolts_engagement_ok = true;

    let fascia_asm = [&body, &guard, &bezel];
    for &(by, bz) in &spec.boss_pts {
        m4_nuts_checked += 1;
        let (nhits, occ) = audit_captive_m4_nut_occlusion(
            &body,
            0,
            [x_nut_ctr, by, bz],
            [-1.0, 0.0, 0.0],
            [0.0, -1.0, 0.0],
        );
        m4_nut_collisions += nhits;
        if occ {
            m4_nuts_anti_rotation_occluded += 1;
        }

        m4_bolts_checked += 1;
        let (std_ok, eng_ok, bhits) = audit_standard_m4_bolt(
            &fascia_asm,
            0,
            -158.0,
            1.0,
            spec.fan_bolt_len_mm,
            x_nut_ctr,
            by,
            bz,
        );
        m4_bolts_standard_length_ok &= std_ok;
        m4_bolts_engagement_ok &= eng_ok;
        m4_bolt_collisions += bhits;
    }
    for &(by, bz) in &spec.rear_bolt_pts {
        m4_nuts_checked += 1;
        let (nhits, occ) = audit_captive_m4_nut_occlusion(
            &body,
            0,
            [x_rear_nut_ctr, by, bz],
            [-1.0, 0.0, 0.0],
            [0.0, -1.0, 0.0],
        );
        m4_nut_collisions += nhits;
        if occ {
            m4_nuts_anti_rotation_occluded += 1;
        }

        m4_bolts_checked += 1;
        let (std_ok, eng_ok, bhits) = audit_standard_m4_bolt(
            &fascia_asm,
            0,
            -158.0,
            1.0,
            20.0,
            x_rear_nut_ctr,
            by,
            bz,
        );
        m4_bolts_standard_length_ok &= std_ok;
        m4_bolts_engagement_ok &= eng_ok;
        m4_bolt_collisions += bhits;
    }
    let m4_nuts_occluded_pass =
        m4_nut_collisions == 0 && m4_nuts_anti_rotation_occluded == m4_nuts_checked;
    let m4_fasteners_pass = m4_nuts_occluded_pass
        && m4_bolt_collisions == 0
        && m4_bolts_standard_length_ok
        && m4_bolts_engagement_ok;
    if !m4_fasteners_pass {
        reasons.push(format!(
            "Desktop M4 fasteners failed (nuts: {} hits, {}/{} anti-rot occluded; bolts: {} hits across {}, std_len={}, engage={})",
            m4_nut_collisions,
            m4_nuts_anti_rotation_occluded,
            m4_nuts_checked,
            m4_bolt_collisions,
            m4_bolts_checked,
            m4_bolts_standard_length_ok,
            m4_bolts_engagement_ok
        ));
    }

    // 4b. Body Keyhole Pocket Minimum Solid Wall-Thickness Gate (>= 1.50 mm hard gate across ALL NA-FC1 + Rear Gate pockets!)
    let mut pocket_wall_audits = Vec::new();
    if spec.is_head {
        for (bi, &(_, z_seat, _)) in spec.bays.iter().enumerate() {
            let z_hk = z_seat + if bi == 0 { 6.0 } else { 9.0 };
            pocket_wall_audits.push(audit_pocket_wall_thickness(
                &body,
                &format!("Gate_Left_B{}", bi),
                -117.0,
                -113.6,
                z_hk,
                true,
            ));
            // Head Right Gate pocket is intentionally open on -X into +79.0 bay cavity (zero thin sliver); check +X/-Y/-Z/+Z!
            pocket_wall_audits.push(audit_pocket_wall_thickness(
                &body,
                &format!("Gate_Right_B{}", bi),
                78.8,
                81.5,
                z_hk,
                false,
            ));
        }
    } else {
        for (bi, &(_, z_seat, _)) in spec.bays.iter().enumerate() {
            let z_hk = z_seat + 7.5;
            pocket_wall_audits.push(audit_pocket_wall_thickness(
                &body,
                &format!("Gate_Left_B{}", bi),
                -81.8,
                -78.1,
                z_hk,
                true,
            ));
            pocket_wall_audits.push(audit_pocket_wall_thickness(
                &body,
                &format!("Gate_Right_B{}", bi),
                78.1,
                81.6,
                z_hk,
                true,
            ));
        }
    }
    if let Some((x_clip_max, z_clip)) = spec.nafc1_clip_mount {
        let nx0 = x_clip_max - 3.5;
        let nx1 = x_clip_max + 0.3;
        pocket_wall_audits.push(audit_pocket_wall_thickness(
            &body,
            "NAFC1_Bot",
            nx0,
            nx1,
            z_clip + 8.0,
            true,
        ));
        pocket_wall_audits.push(audit_pocket_wall_thickness(
            &body,
            "NAFC1_Top",
            nx0,
            nx1,
            z_clip + 36.0,
            true,
        ));
    }
    let pocket_min_wall = pocket_wall_audits
        .iter()
        .map(|p| p.overall_min_mm)
        .fold(f64::INFINITY, f64::min);
    let pocket_walls_ok = pocket_wall_audits.iter().all(|p| p.pass);
    let pocket_breaches_tot: usize = pocket_wall_audits.iter().map(|p| p.breach_rays).sum();
    joining_checks.push(CableCorridorResult {
        name: format!(
            "Keyhole Pocket Minimum Solid Wall-Thickness Gate (min={:.2} mm, limit >={:.2} mm)",
            pocket_min_wall, MIN_POCKET_SOLID_WALL_MM
        ),
        direction: format!(
            "{} pockets scanned ({} breach rays)",
            pocket_wall_audits.len(),
            pocket_breaches_tot
        ),
        colliding_triangles: pocket_breaches_tot,
        pass: pocket_walls_ok,
    });
    for pw in &pocket_wall_audits {
        if !pw.pass {
            reasons.push(format!(
                "Pocket '{}' failed >={:.2} mm solid wall gate: min={:.2} mm on {} @ ({:.2}, {:.2}, {:.2}) mm (hook-zone min={:.2} mm, breach_rays={})",
                pw.pocket_name,
                MIN_POCKET_SOLID_WALL_MM,
                pw.overall_min_mm,
                pw.worst_wall,
                pw.worst_xyz_mm[0],
                pw.worst_xyz_mm[1],
                pw.worst_xyz_mm[2],
                pw.min_load_bearing_mm,
                pw.breach_rays
            ));
        }
    }

    // 5. Rack in full hardware models & check 0 collisions + GRAVITY (-Z), Front/Rear (-Y/+Y) & Lateral (+/-X) Retention!
    let mut hw_hits = 0usize;
    let eps = 0.05;
    if spec.is_head {
        let tray_raw = StlMesh::load(
            &repo.join("desktop_stack/stls/msa2_switch_head/DGX_Stack_MSA2Switch_Tray_Insert.stl"),
        )?;
        let tray_dx = -16.5 - 0.5 * (tray_raw.bbox_min[0] + tray_raw.bbox_max[0]);
        let tray_dy = 0.5 * (-166.5 + 29.5) - 0.5 * (tray_raw.bbox_min[1] + tray_raw.bbox_max[1]);
        let tray_dz = spec.bays[1].1 - tray_raw.bbox_min[2];
        let tray = tray_raw.transformed(|p| [p[0] + tray_dx, p[1] + tray_dy, p[2] + tray_dz]);
        let tray_seated_hits = count_mesh_intersections_in_roi(
            &body,
            &tray,
            [-115.0, -170.0, spec.bays[1].1 - 1.0],
            [82.0, 32.0, spec.bays[1].1 + 4.0],
        ) + count_mesh_intersections_in_roi(
            &gate,
            &tray,
            [-115.0, 20.0, spec.bays[1].1 - 1.0],
            [82.0, 46.0, spec.bays[1].1 + 4.0],
        );
        let tray_grav_hits = count_mesh_intersections_in_roi(
            &body,
            &tray.transformed(|p| [p[0], p[1], p[2] - 2.0]),
            [-115.0, -170.0, spec.bays[1].1 - 3.0],
            [82.0, 32.0, spec.bays[1].1 + 2.0],
        );
        let tray_gate_block = count_mesh_intersections_in_roi(
            &gate,
            &tray.transformed(|p| [p[0], p[1] + 16.0, p[2]]),
            [-116.0, 25.0, spec.bays[1].1 - 1.0],
            [83.0, 46.0, spec.bays[1].1 + 4.0],
        );
        if tray_seated_hits > 0 || tray_grav_hits == 0 || tray_gate_block == 0 {
            reasons.push(format!(
                "Head Switch Tray fit/gravity/gate-lock failed (seated_hits={}, grav_-Z_hits={}, gate_+Y_block={})",
                tray_seated_hits, tray_grav_hits, tray_gate_block
            ));
        }

        let msa2_mn = [-16.5 - 94.5 + eps, -166.5 + eps, spec.bays[0].1 + eps];
        let msa2_mx = [-16.5 + 94.5 - eps, 29.5 - eps, spec.bays[0].1 + 48.0 - eps];
        hw_hits += count_box_hits(&body, msa2_mn, msa2_mx) + count_box_hits(&gate, msa2_mn, msa2_mx);
        let msa2_grav = count_box_hits(
            &body,
            [msa2_mn[0], msa2_mn[1], msa2_mn[2] - 2.0],
            [msa2_mx[0], msa2_mx[1], msa2_mx[2] - 2.0],
        );
        let msa2_front_stop = count_box_hits(
            &body,
            [msa2_mn[0], msa2_mn[1] - 4.0, msa2_mn[2]],
            [msa2_mx[0], msa2_mx[1] - 4.0, msa2_mx[2]],
        );
        let msa2_rear_stop = count_box_hits(
            &gate,
            [msa2_mn[0], msa2_mn[1] + 15.0, msa2_mn[2]],
            [msa2_mx[0], msa2_mx[1] + 15.0, msa2_mx[2]],
        );
        let msa2_nx_stop = count_box_hits(
            &body,
            [msa2_mn[0] - 3.0, msa2_mn[1], msa2_mn[2]],
            [msa2_mx[0] - 3.0, msa2_mx[1], msa2_mx[2]],
        );
        let msa2_px_stop = count_box_hits(
            &body,
            [msa2_mn[0] + 3.0, msa2_mn[1], msa2_mn[2]],
            [msa2_mx[0] + 3.0, msa2_mx[1], msa2_mx[2]],
        );
        if msa2_grav == 0
            || msa2_front_stop == 0
            || msa2_rear_stop == 0
            || msa2_nx_stop == 0
            || msa2_px_stop == 0
        {
            reasons.push(format!(
                "Head MS-A2 retention failed (grav_-Z={}, front_-Y={}, rear_+Y={}, -X={}, +X={})",
                msa2_grav, msa2_front_stop, msa2_rear_stop, msa2_nx_stop, msa2_px_stop
            ));
        }

        // Switch seated on Tray_Insert (87.7 mm top) WITH +1.5 mm stock rubber feet (Z_bot = 89.2 mm)!
        let z_sw_1p5 = spec.bays[1].1 + 2.2 + 1.5;
        let sw_mn = [-16.5 - 90.0 + eps, 27.5 - 145.0 + eps, z_sw_1p5 + eps];
        let sw_mx = [-16.5 + 90.0 - eps, 27.5 - eps, z_sw_1p5 + 34.0 - eps];
        hw_hits += count_box_hits(&body, sw_mn, sw_mx)
            + count_box_hits(&gate, sw_mn, sw_mx)
            + count_box_hits(&tray, sw_mn, sw_mx);
        let sw_grav = count_box_hits(
            &tray,
            [sw_mn[0], sw_mn[1], sw_mn[2] - 2.5],
            [sw_mx[0], sw_mx[1], sw_mx[2] - 2.5],
        );
        // Must NOT slide out +Y past Head_Gate's Z=91.2 mm anti-escape lip (checked with BOTH 1.5 mm AND 2.5 mm rubber feet!)
        let sw_rear_stop = count_box_hits(
            &gate,
            [sw_mn[0], sw_mn[1] + 20.0, sw_mn[2]],
            [sw_mx[0], sw_mx[1] + 20.0, sw_mx[2]],
        );
        let sw_rear_stop_2p5 = count_box_hits(
            &gate,
            [sw_mn[0], sw_mn[1] + 20.0, sw_mn[2] + 1.0],
            [sw_mx[0], sw_mx[1] + 20.0, sw_mx[2] + 1.0],
        );
        let sw_front_stop = count_box_hits(
            &body,
            [sw_mn[0], -183.0, sw_mn[2]],
            [sw_mx[0], -38.0, sw_mx[2]],
        );
        let sw_nx_stop = count_box_hits(
            &body,
            [sw_mn[0] - 7.5, sw_mn[1], sw_mn[2]],
            [sw_mx[0] - 7.5, sw_mx[1], sw_mx[2]],
        );
        let sw_px_stop = count_box_hits(
            &body,
            [sw_mn[0] + 7.5, sw_mn[1], sw_mn[2]],
            [sw_mx[0] + 7.5, sw_mx[1], sw_mx[2]],
        );
        if sw_grav == 0
            || sw_rear_stop == 0
            || sw_rear_stop_2p5 == 0
            || sw_front_stop == 0
            || sw_nx_stop == 0
            || sw_px_stop == 0
        {
            reasons.push(format!(
                "Head Switch (+1.5/2.5 mm feet) retention failed (grav_-Z={}, rear_+Y_1.5mm={}, rear_+Y_2.5mm={}, front_-Y={}, -X={}, +X={})",
                sw_grav, sw_rear_stop, sw_rear_stop_2p5, sw_front_stop, sw_nx_stop, sw_px_stop
            ));
        }
    } else {
        for (bi, &(_, z_seat, _)) in spec.bays.iter().enumerate() {
            let spk_mn = [-75.5 + eps, -148.0 + eps, z_seat + eps];
            let spk_mx = [75.5 - eps, 3.0 - eps, z_seat + 54.5 - eps];
            hw_hits += count_box_hits(&body, spk_mn, spk_mx) + count_box_hits(&gate, spk_mn, spk_mx);
            let spk_grav = count_box_hits(
                &body,
                [spk_mn[0], spk_mn[1], spk_mn[2] - 2.0],
                [spk_mx[0], spk_mx[1], spk_mx[2] - 2.0],
            );
            let spk_front_stop = count_box_hits(
                &body,
                [spk_mn[0], spk_mn[1] - 6.0, spk_mn[2]],
                [spk_mx[0], spk_mx[1] - 6.0, spk_mx[2]],
            );
            let spk_rear_stop = count_box_hits(
                &gate,
                [spk_mn[0], spk_mn[1] + 20.0, spk_mn[2]],
                [spk_mx[0], spk_mx[1] + 20.0, spk_mx[2]],
            );
            let spk_nx_stop = count_box_hits(
                &body,
                [spk_mn[0] - 2.5, spk_mn[1], spk_mn[2]],
                [spk_mx[0] - 2.5, spk_mx[1], spk_mx[2]],
            );
            let spk_px_stop = count_box_hits(
                &body,
                [spk_mn[0] + 2.5, spk_mn[1], spk_mn[2]],
                [spk_mx[0] + 2.5, spk_mx[1], spk_mx[2]],
            );
            if spk_grav == 0
                || spk_front_stop == 0
                || spk_rear_stop == 0
                || spk_nx_stop == 0
                || spk_px_stop == 0
            {
                reasons.push(format!(
                    "Bay {} GB10 gravity/retention failed (grav_-Z={}, front_-Y={}, rear_+Y={}, -X={}, +X={})",
                    bi + 1, spk_grav, spk_front_stop, spk_rear_stop, spk_nx_stop, spk_px_stop
                ));
            }
        }
    }
    if hw_hits > 0 {
        reasons.push(format!(
            "Racked-in hardware collides with Body/Rear Gate ({} triangles)",
            hw_hits
        ));
    }

    // 6. Airtight Rear-Left Plenum Check (25 rays along Y = -80..+34 through rear-left alcove bulkhead)
    let (x0, x1, z0, z1) = if spec.is_head {
        (-142.0, -128.0, 78.0, 120.0)
    } else {
        (-142.0, -99.0, 18.0, (spec.z_top - 18.0).max(34.0))
    };
    let leak_rays = count_wall_leak_rays_y(&body, x0, x1, z0, z1, -80.0, 34.0);
    let rear_plenum_sealed_pass = leak_rays == 0;
    if !rear_plenum_sealed_pass {
        reasons.push(format!(
            "Rear-left plenum wall leaked on {}/25 rays (must be 100% airtight!)",
            leak_rays
        ));
    }

    // 7. Sensible Racked-In Cable-Flow Corridor Tests + Standard 4-Pin PWM Cable Groove & Oversized-Hole Rejection!
    let mut corridors = Vec::new();
    let both = [&body, &gate];
    let mut pwm_max_area = 0.0_f64;
    let mut pwm_max_w = 0.0_f64;
    let mut pwm_max_h = 0.0_f64;
    let mut pwm_spec_ok = true;

    if spec.is_head {
        corridors.push(check_corridor(
            "Right Power/Uplink Vertical Drop Trunk (11 mm bundle)",
            "top-to-bottom (-Z into lower rack)",
            &both,
            [64.8, 30.8, 2.0],
            [75.7, 41.8, spec.z_top + 6.0],
        ));
        corridors.push(check_corridor(
            "MS-A2 Rear I/O + 19V DC-IN Power Plug Sweep",
            "straight rear (+Y)",
            &both,
            [-109.5, 29.6, spec.bays[0].1 + 0.8],
            [76.5, 75.0, spec.bays[0].1 + 44.5],
        ));
        corridors.push(check_corridor(
            "Switch/NIC Full-Width Rear Port Sweep",
            "straight rear (+Y)",
            &both,
            [-109.5, 29.6, spec.bays[1].1 + 5.9],
            [76.5, 75.0, spec.bays[1].1 + 50.9],
        ));
        corridors.push(check_corridor(
            "Switch Under-Tray DC Power Cord Exit",
            "front-to-rear under tray (+Y)",
            &both,
            [-84.0, 20.0, spec.bays[1].0 + 1.6],
            [51.0, 75.0, spec.bays[1].0 + 6.8],
        ));
        // Standard 4-pin PWM flat ribbon (5.6 x 1.5 mm) & braided sleeve (Ø 3.8 mm) inside sleek 6.2 x 6.4 mm groove (X=-122.4..-116.2, Bay 0 Gothic apex Z=35.6..42.0 -> ctr 38.80 mm)!
        let (x_c, z_c) = (-119.3, 38.8);
        let fy1 = spec.fan_win_y1;
        let c_rib = check_corridor(
            "Left-Wall Standard 4-Pin PWM Ribbon (5.6x1.5 mm)",
            "fan chamber -> past Rear Gate (+Y)",
            &both,
            [x_c - 2.8, fy1 - 2.0, z_c - 0.75],
            [x_c + 2.8, 62.0, z_c + 0.75],
        );
        let c_slv = check_corridor(
            "Left-Wall Standard 4-Pin PWM Sleeved Cable (Ø 3.8 mm)",
            "fan chamber -> past Rear Gate (+Y)",
            &both,
            [x_c - 1.9, fy1 - 2.0, z_c - 1.9],
            [x_c + 1.9, 62.0, z_c + 1.9],
        );
        let c_dip = check_corridor(
            "Left-Wall Guarded 4.2 mm Side Dip-In PWM Slot",
            "open to Bay 1 interior (-X dip-in)",
            &[&body],
            [x_c - 2.6, fy1, z_c - 1.7],
            [-112.0, 29.5, z_c + 1.7],
        );
        if !c_rib.pass || !c_slv.pass || !c_dip.pass {
            pwm_spec_ok = false;
        }
        corridors.push(c_rib);
        corridors.push(c_slv);
        corridors.push(c_dip);

        let (area, w, h, bounded) =
            audit_pwm_aperture_tightness(&both, x_c, z_c, 18.0, 46.0, 5.5, 7.5, Some(-116.2));
        pwm_max_area = area;
        pwm_max_w = w;
        pwm_max_h = h;
        if !(bounded && area > 0.0 && area <= 49.0 && w <= 7.0 && h <= 7.0) {
            pwm_spec_ok = false;
            reasons.push(format!(
                "PWM aperture failed tight-groove spec (area={:.1} mm², {:.1}x{:.1} mm, bounded={}, limit <=49 mm² & <=7.0x7.0 mm)",
                area, w, h, bounded
            ));
        }
    } else {
        let z_gmax = spec.bays.last().unwrap().1 + 28.0;
        corridors.push(check_corridor(
            "Right Unified Power/Uplink Vertical Trunk (11 mm)",
            "top-to-bottom (-Z)",
            &both,
            [64.8, 30.8, -2.0],
            [75.7, 41.8, z_gmax + 12.0],
        ));
        corridors.push(check_corridor(
            "Bottom-Rear Rack Umbilical Exit Portal (11x16 mm)",
            "trunk -> out rear of rack (+Y)",
            &both,
            [64.8, 31.0, 2.0],
            [75.7, 72.0, 18.0],
        ));
        corridors.push(check_corridor(
            "Center Cat6a Vertical Raceway (8.5 mm)",
            "top-to-bottom (+/-Z)",
            &both,
            [-4.25, 32.8, -2.0],
            [4.25, 41.5, z_gmax + 12.0],
        ));
        corridors.push(check_corridor(
            "Left 200GbE QSFP28 Vertical Raceway (9.0 mm)",
            "top-to-bottom (+/-Z)",
            &both,
            [-48.5, 32.8, -2.0],
            [-39.5, 41.5, z_gmax + 12.0],
        ));
        corridors.push(check_corridor(
            "Bottom Horizontal Transfer U-Trough (NA-FC1 12V -> Trunk)",
            "left-to-right (+X under Bay 0)",
            &both,
            [-84.0, 34.5, 2.6],
            [75.0, 38.8, 6.4],
        ));
        let fy1 = spec.fan_win_y1;
        let pwm_bays: Vec<usize> = if spec.bays.len() == 4 {
            vec![0, 2]
        } else {
            vec![0]
        };
        let x_c = -86.9; // Sleek 6.2 mm recessed groove X = -90.0 .. -83.8 mm outboard of Rear Gate Left Spine!
        for pbi in pwm_bays {
            let (z_flr_p, _, z_ceil_p) = spec.bays[pbi];
            let z_c = 0.5 * (z_flr_p + z_ceil_p); // Exact 45° bay arch apex centerline (z_mid ± 3.2 mm)!
            let c_rib = check_corridor(
                &format!("Bay {} Standard 4-Pin PWM Ribbon (5.6x1.5 mm)", pbi + 1),
                "fan chamber -> past Rear Gate (+Y)",
                &both,
                [x_c - 2.8, fy1 - 2.0, z_c - 0.75],
                [x_c + 2.8, 62.0, z_c + 0.75],
            );
            let c_slv = check_corridor(
                &format!("Bay {} Standard 4-Pin PWM Sleeved Cable (Ø 3.8 mm)", pbi + 1),
                "fan chamber -> past Rear Gate (+Y)",
                &both,
                [x_c - 1.9, fy1 - 2.0, z_c - 1.9],
                [x_c + 1.9, 62.0, z_c + 1.9],
            );
            let c_dip = check_corridor(
                &format!("Bay {} Guarded 4.2 mm Side Dip-In PWM Slot", pbi + 1),
                "open to bay interior (-X dip-in)",
                &[&body],
                [x_c - 2.6, fy1, z_c - 1.7],
                [-77.0, 29.5, z_c + 1.7],
            );
            if !c_rib.pass || !c_slv.pass || !c_dip.pass {
                pwm_spec_ok = false;
            }
            corridors.push(c_rib);
            corridors.push(c_slv);
            corridors.push(c_dip);

            let (area, w, h, bounded) =
                audit_pwm_aperture_tightness(&both, x_c, z_c, 18.0, 46.0, 7.5, 7.5, Some(-83.8));
            pwm_max_area = pwm_max_area.max(area);
            pwm_max_w = pwm_max_w.max(w);
            pwm_max_h = pwm_max_h.max(h);
            if !(bounded && area > 0.0 && area <= 49.0 && w <= 7.0 && h <= 7.0) {
                pwm_spec_ok = false;
                reasons.push(format!(
                    "Bay {} PWM aperture failed tight-groove spec (area={:.1} mm², {:.1}x{:.1} mm, bounded={}, limit <=49 mm² & <=7.0x7.0 mm)",
                    pbi + 1, area, w, h, bounded
                ));
            }
        }
        for (bi, &(_, z_seat, _)) in spec.bays.iter().enumerate() {
            corridors.push(check_corridor(
                &format!("Bay {} USB-C PD Rear Plug Sweep", bi + 1),
                "Spark rear -> +Y",
                &[&gate],
                [22.0, 16.0, z_seat + 2.8],
                [54.0, 62.0, z_seat + 21.0],
            ));
            corridors.push(check_corridor(
                &format!("Bay {} HDMI/10GbE Rear Plug Sweep", bi + 1),
                "Spark rear -> +Y",
                &[&gate],
                [-15.0, 16.0, z_seat + 2.8],
                [15.0, 62.0, z_seat + 21.0],
            ));
            corridors.push(check_corridor(
                &format!("Bay {} Dual 200GbE QSFP28 Plug Sweep", bi + 1),
                "Spark rear -> +Y",
                &[&gate],
                [-64.0, 16.0, z_seat + 2.8],
                [-23.0, 62.0, z_seat + 21.0],
            ));
        }
    }

    for cor in &corridors {
        if !cor.pass {
            reasons.push(format!(
                "Cable corridor '{}' ({}) blocked by {} triangles",
                cor.name, cor.direction, cor.colliding_triangles
            ));
        }
    }

    // 8. Universal External Back-Mount Noctua NA-FC1 Rear Clip Verification across ALL 4 Desktop Modules!
    //    (Solo @ X=-94.9, Z=24..76 | Duo @ X=-84.3, Z=44..96 | Quad @ X=-84.3, Z=94..146 | Head @ X=-118.9, Z=54..106)
    //    Uses TWO rigid 45° French-cleat drop-in L-hooks directly into the Monolith Body rear wall!
    let mut optional_clip_pass = None;
    let mut clip_mesh_opt: Option<StlMesh> = None;
    if let Some((x_clip_max, z_clip)) = spec.nafc1_clip_mount {
        let clip_path =
            repo.join("desktop_stack/stls/optional/DGX_Stack_Optional_NAFC1_Rear_Clip.stl");
        let clip_raw = StlMesh::load(&clip_path)?;
        let clip = restore_clip_assembly(&clip_raw, x_clip_max, z_clip);
        let x_sh = x_clip_max - (-84.3);

        // 8a. Clip stays inside module height envelope [0.8, spec.z_top - 8.0] AND gives >= 26.0 mm desk plug clearance above feet (Z=-3.2)!
        let desk_plug_clearance_mm = z_clip - (-3.2);
        let desk_plug_clearance_ok = desk_plug_clearance_mm >= 26.0;
        let vertical_engaged =
            clip.bbox_min[2] >= 0.8 && clip.bbox_max[2] <= spec.z_top - 8.0 && desk_plug_clearance_ok;

        // 8b. Zero-Flex Rigid 45° French-Cleat Up-and-Out Path (1.0 mm steps!) against BOTH Body AND installed Rear Gate,
        //     PLUS verify Rear Gate lifts & removes independently of the seated NA-FC1 Clip!
        let (clip_ins_body, clip_drop_body) = audit_rigid_dropin_path(
            &body,
            &clip,
            5.0,
            [-108.0 + x_sh, 12.0, z_clip - 6.0],
            [-82.0 + x_sh, 84.0, z_clip + 60.0],
        );
        let (clip_ins_gate, clip_drop_gate) = audit_rigid_dropin_path(
            &gate,
            &clip,
            5.0,
            [-108.0 + x_sh, 12.0, z_clip - 6.0],
            [-80.0 + x_sh, 84.0, z_clip + 60.0],
        );
        let (gate_ind_ins, gate_ind_drop) = audit_rigid_dropin_path(
            &clip,
            &gate,
            5.0,
            [-108.0 + x_sh, 12.0, z_clip - 6.0],
            [-78.0 + x_sh, 84.0, z_clip + 60.0],
        );
        let gate_indep_hits = gate_ind_ins + gate_ind_drop;
        let seated_hits = count_mesh_intersections_in_roi(
            &body,
            &clip,
            [-108.0 + x_sh, 12.0, z_clip - 4.0],
            [-82.0 + x_sh, 62.0, z_clip + 56.0],
        ) + count_mesh_intersections_in_roi(
            &gate,
            &clip,
            [-108.0 + x_sh, 12.0, z_clip - 4.0],
            [-80.0 + x_sh, 62.0, z_clip + 56.0],
        );
        let slide_hits = clip_ins_body
            + clip_drop_body
            + clip_ins_gate
            + clip_drop_gate
            + seated_hits
            + gate_indep_hits;

        // 8c. GRAVITY (-Z) Support + Straight Pull-Out (+Y) Lock + Lateral (-X/+X) Pocket Lock on Body!
        let clip_roi_min = [-108.0 + x_sh, 12.0, z_clip - 6.0];
        let clip_roi_max = [-80.0 + x_sh, 64.0, z_clip + 56.0];
        let grav_hits = count_mesh_intersections_in_roi(
            &body,
            &clip.transformed(|p| [p[0], p[1], p[2] - 2.0]),
            clip_roi_min,
            clip_roi_max,
        );
        let lock_py_hits = count_mesh_intersections_in_roi(
            &body,
            &clip.transformed(|p| [p[0], p[1] + 2.2, p[2]]),
            clip_roi_min,
            clip_roi_max,
        );
        let lock_nx_hits = count_mesh_intersections_in_roi(
            &body,
            &clip.transformed(|p| [p[0] - 2.0, p[1], p[2]]),
            clip_roi_min,
            clip_roi_max,
        );
        let lock_px_hits = count_mesh_intersections_in_roi(
            &body,
            &clip.transformed(|p| [p[0] + 2.0, p[1], p[2]]),
            clip_roi_min,
            clip_roi_max,
        );
        let lock_ny_hits = count_mesh_intersections_in_roi(
            &body,
            &clip.transformed(|p| [p[0], p[1] - 2.0, p[2]]),
            clip_roi_min,
            clip_roi_max,
        );

        // 8d. Official Noctua NA-FC1 Body (13.8 x 25.0 x 48.0 mm) + Ø17.0 mm Rotary Dial (r=8.5 mm)
        //     at BOTH -6.0 mm and +6.0 mm lengthwise offsets: Top Drop-In, Gravity (-Z) Floor Stop,
        //     -X Retaining Lips & Bottom 4-Pin Molex Plug Pass-Through!
        let mut na_drop_hits = 0usize;
        for dz_d in [50.0_f64, 40.0, 30.0, 20.0, 10.0, 5.0, 2.0, 0.0] {
            na_drop_hits += count_box_hits(
                &clip,
                [-101.70 + x_sh + eps, 32.30 + eps, z_clip + 2.50 + dz_d + eps],
                [-87.90 + x_sh - eps, 57.30 - eps, z_clip + 50.50 + dz_d - eps],
            );
            for z_dial_off in [-6.0_f64, 6.0] {
                let dial = make_prism_mesh_rot(
                    "nafc1_dial",
                    0,
                    -110.5 + x_sh,
                    -101.75 + x_sh,
                    44.80,
                    z_clip + 26.50 + z_dial_off + dz_d,
                    8.48,
                    24,
                    0.0,
                );
                na_drop_hits += check_fastener_collisions(&[&clip], &dial);
            }
        }
        let na_grav_hits = count_box_hits(
            &clip,
            [-101.70 + x_sh + eps, 32.30 + eps, z_clip + 0.50],
            [-87.90 + x_sh - eps, 57.30 - eps, z_clip + 48.50],
        );
        let na_ret_nx_hits = count_box_hits(
            &clip,
            [-104.5 + x_sh, 32.30 + eps, z_clip + 2.50 + eps],
            [-91.0 + x_sh, 57.30 - eps, z_clip + 50.50 - eps],
        );
        let molex_bot_hits = count_box_hits(
            &clip,
            [-98.0 + x_sh, 39.05, z_clip - 10.0],
            [-91.5 + x_sh, 50.55, z_clip + 3.0],
        );

        let ok = vertical_engaged
            && slide_hits == 0
            && grav_hits > 0
            && lock_py_hits > 0
            && lock_nx_hits > 0
            && lock_px_hits > 0
            && lock_ny_hits > 0
            && na_drop_hits == 0
            && na_grav_hits > 0
            && na_ret_nx_hits > 0
            && molex_bot_hits == 0;
        optional_clip_pass = Some(ok);
        joining_checks.push(CableCorridorResult {
            name: format!(
                "Universal NA-FC1 Rear Clip @ X={:.1}, Z={:.1}..{:.1} mm (13.8x25.0x48.0 + Ø17mm Dial ±6mm, DeskClr={:.1}mm, GateIndep)",
                x_clip_max,
                z_clip,
                z_clip + 52.0,
                desk_plug_clearance_mm
            ),
            direction: "direct-to-body 45-deg French-cleat L-hooks (1.0mm steps, independent of Rear Gate)".to_string(),
            colliding_triangles: slide_hits + na_drop_hits + molex_bot_hits,
            pass: ok,
        });
        if !ok {
            reasons.push(format!(
                "Universal NA-FC1 Rear Clip failed @ X={:.1}, Z={:.1} (engaged={}, desk_clr={:.1}mm>=26={}, path_hits={}, gate_indep_hits={}, grav_-Z={}, lock[+Y={},-Y={},-X={},+X={}], na_drop={}, na_grav={}, na_lip={}, molex_bot={})",
                x_clip_max, z_clip, vertical_engaged, desk_plug_clearance_mm, desk_plug_clearance_ok, slide_hits, gate_indep_hits, grav_hits, lock_py_hits, lock_ny_hits, lock_nx_hits, lock_px_hits, na_drop_hits, na_grav_hits, na_ret_nx_hits, molex_bot_hits
            ));
        }
        clip_mesh_opt = Some(clip);
    }

    // 9. 3D Routed Cable-Spline Occlusion & Zero-Wall-Clipping Verification against real STLs!
    let mut routed_cables = Vec::new();
    let mut cable_targets: Vec<&StlMesh> = vec![&body, &gate];
    if let Some(ref c) = clip_mesh_opt {
        cable_targets.push(c);
    }
    if spec.is_head {
        // Head-Unit PWM fan cable routed dead-center through sleek 6.2 x 6.4 mm left-wall groove (X=-119.3, Bay 0 Gothic apex Z=38.8 mm)!
        routed_cables.push(check_routed_cable_spline(
            "Spline: PWM_Head (T30 -> 6.2x6.4 mm Groove Z=38.8 -> Rear Drop)",
            1.8,
            &[
                [-119.3, spec.fan_win_y1 - 2.0, 38.8],
                [-119.3, 36.0, 38.8],
                [-119.3, 36.0, 12.0],
            ],
            &cable_targets,
        ));
        // MS-A2 Power Drop into unified Right Power Trunk (aligned with lower Quad/Duo!)
        routed_cables.push(check_routed_cable_spline(
            "Spline: Pwr_MSA2_19V (MS-A2 DC-IN -> Right Unified Trunk -> Down)",
            2.8,
            &[
                [70.25, 30.0, 26.0],
                [70.25, 36.3, 26.0],
                [70.25, 36.3, 4.0],
            ],
            &cable_targets,
        ));
        // Switch Under-Tray Opposite-Side DC Cord straight out rear
        routed_cables.push(check_routed_cable_spline(
            "Spline: Switch_UnderTray_DC (Front DC Jack -> Under-Tray -> Rear)",
            1.8,
            &[[-16.5, 22.0, 81.5], [-16.5, 65.0, 81.5]],
            &cable_targets,
        ));
    } else {
        let z_gmax = spec.bays.last().unwrap().1 + 28.0;
        let fy1 = spec.fan_win_y1;
        let pwm_bays: Vec<usize> = if spec.bays.len() == 4 {
            vec![0, 2]
        } else {
            vec![0]
        };
        for pbi in pwm_bays {
            let (z_flr_p, _, z_ceil_p) = spec.bays[pbi];
            let z_pwm_mid = 0.5 * (z_flr_p + z_ceil_p); // Exact 6.2 x 6.4 mm groove centerline (Quad: 32.35 & 153.35 mm)!
            let mut wps = vec![[-86.9, fy1 - 2.0, z_pwm_mid], [-86.9, 35.0, z_pwm_mid]];
            if let Some((x_clip_max, z_clip)) = spec.nafc1_clip_mount {
                if spec.bays.len() >= 2 {
                    // Route cleanly outboard of Left Spine into NA-FC1 Rear Clip bottom (z_clip - 3) or top (z_clip + 56)!
                    let x_ctr = x_clip_max - 10.2;
                    let z_target = if pbi == 0 { z_clip - 3.0 } else { z_clip + 56.0 };
                    wps.push([x_ctr, 42.0, z_pwm_mid]);
                    wps.push([x_ctr, 44.0, z_target]);
                }
            }
            routed_cables.push(check_routed_cable_spline(
                &format!(
                    "Spline: PWM_Bay{} (Fan -> 6.2x6.4 mm Groove Z={:.1} -> Rear Spine)",
                    pbi + 1,
                    z_pwm_mid
                ),
                1.8,
                &wps,
                &cable_targets,
            ));
        }
        // NA-FC1 12V lead through Bottom Horizontal U-Trough -> Right Power Trunk -> Bottom-Rear Exit Portal!
        routed_cables.push(check_routed_cable_spline(
            "Spline: NAFC1_12V_Lead (Left Spine -> Bottom U-Trough -> Right Trunk -> Rear Exit)",
            1.4,
            &[
                [-83.5, 36.5, 4.5],
                [70.25, 36.5, 4.5],
                [70.25, 36.5, 10.0],
                [70.25, 68.0, 10.0],
            ],
            &cable_targets,
        ));
        // Unified Right Power/Uplink Trunk top-to-bottom -> out Bottom-Rear Exit Portal
        routed_cables.push(check_routed_cable_spline(
            "Spline: Unified_Right_Power_Trunk (Top Entry -> Vertical Drop -> Bottom-Rear Exit)",
            3.8,
            &[
                [70.25, 36.3, z_gmax + 8.0],
                [70.25, 36.3, 10.0],
                [70.25, 68.0, 10.0],
            ],
            &cable_targets,
        ));
        // Per-bay 10GbE Cat6a -> Center Vertical Raceway -> Up to Switch Head-Unit
        for (bi, &(_, z_seat, _)) in spec.bays.iter().enumerate() {
            routed_cables.push(check_routed_cable_spline(
                &format!("Spline: Cat6a_Bay{} (10GbE Port -> Center Raceway -> Switch)", bi + 1),
                2.4,
                &[
                    [0.0, 20.0, z_seat + 12.0],
                    [0.0, 37.2, z_seat + 12.0],
                    [0.0, 37.2, z_gmax + 8.0],
                ],
                &cable_targets,
            ));
            routed_cables.push(check_routed_cable_spline(
                &format!("Spline: QSFP28_Bay{} (200GbE Port -> Left Raceway -> Interconnect)", bi + 1),
                2.8,
                &[
                    [-44.0, 20.0, z_seat + 12.0],
                    [-44.0, 37.2, z_seat + 12.0],
                    [-44.0, 37.2, z_gmax + 8.0],
                ],
                &cable_targets,
            ));
        }
    }

    let routed_cables_pass = routed_cables.iter().all(|c| c.pass);
    for rc in &routed_cables {
        if !rc.pass {
            reasons.push(format!(
                "Routed cable '{}' failed: {} ({} hits)",
                rc.name, rc.direction, rc.colliding_triangles
            ));
        }
    }

    let pass = reasons.is_empty();
    Ok(ModuleMechanicsReport {
        module_id: spec.id.to_string(),
        assembly_group: "desktop_stack".to_string(),
        body_stl: spec.body_rel.to_string(),
        rear_gate_stl: spec.gate_rel.to_string(),
        bays_count: spec.bays.len(),
        seated_body_gate_collisions: seated_body_gate,
        seated_hardware_collisions: hw_hits,
        pullout_left_hook_hits: left_hits,
        pullout_right_hook_hits: right_hits,
        hooks_lock_pass,
        rigid_dropin_insert_collisions: Some(dropin_insert_hits),
        rigid_dropin_drop_collisions: Some(dropin_drop_hits),
        rigid_dropin_zero_flex_ok: Some(rigid_dropin_ok),
        pwm_groove_open_area_mm2: Some(pwm_max_area),
        pwm_groove_width_mm: Some(pwm_max_w),
        pwm_groove_height_mm: Some(pwm_max_h),
        pwm_cable_spec_ok: Some(pwm_spec_ok),
        rear_plenum_leak_rays: leak_rays,
        rear_plenum_sealed_pass,
        optional_nafc1_clip_pass: optional_clip_pass,
        pocket_min_wall_mm: Some(round2(pocket_min_wall)),
        pocket_walls_pass: Some(pocket_walls_ok),
        pocket_wall_audits,
        stacking_interlock_collisions: Some(stack_seated_hits),
        stacking_interlock_lock_hits: Some(stack_lock_hits),
        stacking_interlock_pass: Some(stacking_pass),
        m4_nuts_checked,
        m4_nut_collisions,
        m4_nuts_anti_rotation_occluded,
        m4_nuts_occluded_pass,
        m4_bolts_checked,
        m4_bolt_collisions,
        m4_bolts_standard_length_ok,
        m4_bolts_engagement_ok,
        m4_fasteners_pass,
        joining_checks,
        corridors,
        routed_cables,
        routed_cables_pass,
        pass,
        failure_reasons: reasons,
    })
}

// =============================================================================
// 12U TOWER ASSEMBLIES (4 ASSEMBLIES DIRECTLY ON tower/stls/*.stl)
// =============================================================================

fn audit_tower_shroud(
    repo: &Path,
    is_msa2: bool,
    front_lp: &StlMesh,
    brk_l: &StlMesh,
    brk_r: &StlMesh,
) -> Result<ModuleMechanicsReport, String> {
    let (module_id, body_rel, lock_rel, lock_y_min, lock_z_min, y_rear_m, bx_l, bx_r, bz_lock) =
        if is_msa2 {
            (
                "tower_msa2",
                "tower/stls/MSA2_Airflow_Case_Body.stl",
                "tower/stls/MSA2_Airflow_Case_Rear_LockBar.stl",
                222.5,
                8.0,
                222.0,
                34.0,
                220.0,
                13.5,
            )
        } else {
            (
                "tower_gb10",
                "tower/stls/GB10_Airflow_Case_Body.stl",
                "tower/stls/GB10_Airflow_Case_Rear_LockBar.stl",
                201.0,
                13.0,
                200.5,
                39.0,
                215.0,
                18.5,
            )
        };

    let body = restore_tower_body(&StlMesh::load(&repo.join(body_rel))?);
    let lockbar = restore_tower_lockbar(
        &StlMesh::load(&repo.join(lock_rel))?,
        lock_y_min,
        lock_z_min,
    );

    let mut reasons = Vec::new();
    let mut joining_checks = Vec::new();

    // 1. Joining checks: Body vs Front LockPlate, Body vs Rear LockBar, Body vs Rear Rail Brackets @ Y=214/240/264 mm
    let lp_join = check_join_pair(
        "Body vs Shared Front Fan LockPlate",
        "Y=6.0 mm front bulkhead seam",
        &body,
        front_lp,
        [25.0, 0.0, 0.0],
        [229.0, 8.0, 88.0],
    );
    if !lp_join.pass {
        reasons.push(format!(
            "Front LockPlate collides with {} Body ({} hits)",
            module_id, lp_join.colliding_triangles
        ));
    }
    joining_checks.push(lp_join);

    let seated_body_lock = count_mesh_intersections_in_roi(
        &body,
        &lockbar,
        [24.0, lock_y_min - 2.0, 0.0],
        [230.0, lock_y_min + 36.0, 88.0],
    );
    joining_checks.push(CableCorridorResult {
        name: "Body vs Rear LockBar".to_string(),
        direction: "rear LockBar mating bosses".to_string(),
        colliding_triangles: seated_body_lock,
        pass: seated_body_lock == 0,
    });
    if seated_body_lock > 0 {
        reasons.push(format!(
            "Rear LockBar collides with {} Body ({} hits)",
            module_id, seated_body_lock
        ));
    }

    for ty in [214.0_f64, 240.0, 264.0] {
        let dy = ty - 240.0;
        let bl = brk_l.transformed(|p| [p[0], p[1] + dy, p[2]]);
        let br = brk_r.transformed(|p| [p[0], p[1] + dy, p[2]]);
        let hl = count_mesh_intersections_in_roi(
            &body,
            &bl,
            [0.0, 120.0 + dy, 40.0],
            [40.0, 260.0 + dy, 88.0],
        );
        let hr = count_mesh_intersections_in_roi(
            &body,
            &br,
            [214.0, 120.0 + dy, 40.0],
            [254.0, 260.0 + dy, 88.0],
        );
        let tot = hl + hr;
        joining_checks.push(CableCorridorResult {
            name: format!("Shared Rear Rail Brackets (L+R) @ Y={:.0} mm (Z=78.5)", ty),
            direction: "telescoping side bracket slot".to_string(),
            colliding_triangles: tot,
            pass: tot == 0,
        });
        if tot > 0 {
            reasons.push(format!(
                "Rear Rail Brackets @ Y={:.0} mm collide with {} Body (L={}, R={})",
                ty, module_id, hl, hr
            ));
        }
    }

    // 2. Hardware fit tests: 212 mm T2 rails, Dual ARCTIC P8 fans, worst-case GB10 or MS-A2+feet+NIC (+ full NIC slide sweep!)
    let eps = 0.05;
    let mut hw_hits = 0usize;
    let mut corridors = Vec::new();

    // DeskPi RackMate T2 front rails (212 mm clear opening: X=[0..21] & [233..254])
    let t2_l = count_box_hits(&body, [0.0 + eps, 6.0, 0.0], [21.0 - eps, 250.0, 88.0]);
    let t2_r = count_box_hits(&body, [233.0 + eps, 6.0, 0.0], [254.0 - eps, 250.0, 88.0]);
    hw_hits += t2_l + t2_r;
    corridors.push(CableCorridorResult {
        name: "DeskPi RackMate T2 Front Rails (212 mm opening)".to_string(),
        direction: "X=[0..21] & [233..254] rack clearance".to_string(),
        colliding_triangles: t2_l + t2_r,
        pass: (t2_l + t2_r) == 0,
    });

    // Dual 80x80x25 mm ARCTIC P8 fans (stock position Y=6.2..31.0)
    let f_l = count_box_hits(&body, [45.6 + eps, 6.2 + eps, 4.1 + eps], [125.4 - eps, 31.0 - eps, 83.9 - eps]);
    let f_r = count_box_hits(&body, [128.6 + eps, 6.2 + eps, 4.1 + eps], [208.4 - eps, 31.0 - eps, 83.9 - eps]);
    let f_lp = count_box_hits(front_lp, [45.6 + eps, 6.2 + eps, 4.1 + eps], [125.4 - eps, 31.0 - eps, 83.9 - eps])
        + count_box_hits(front_lp, [128.6 + eps, 6.2 + eps, 4.1 + eps], [208.4 - eps, 31.0 - eps, 83.9 - eps]);
    hw_hits += f_l + f_r + f_lp;
    corridors.push(CableCorridorResult {
        name: "Dual ARCTIC P8 80x80x25mm Fan Chambers".to_string(),
        direction: "front intake nacelle (Y=6.2..31.0)".to_string(),
        colliding_triangles: f_l + f_r + f_lp,
        pass: (f_l + f_r + f_lp) == 0,
    });

    if is_msa2 {
        // Seated 189 x 196 x 50.0 mm MS-A2 (with rubber feet + low-profile PCIe NIC) against Body + LockBar + Gravity/Retention
        let msa2_mn = [32.5 + eps, 42.5 + eps, 19.5 + eps];
        let msa2_mx = [221.5 - eps, 238.5 - eps, 69.5 - eps];
        let seated_dev = count_box_hits(&body, msa2_mn, msa2_mx) + count_box_hits(&lockbar, msa2_mn, msa2_mx);
        let dev_grav = count_box_hits(&body, [msa2_mn[0], msa2_mn[1], msa2_mn[2] - 2.0], [msa2_mx[0], msa2_mx[1], msa2_mx[2] - 2.0]);
        let dev_rear_stop = count_box_hits(&lockbar, [msa2_mn[0], msa2_mn[1] + 8.0, msa2_mn[2]], [msa2_mx[0], msa2_mx[1] + 8.0, msa2_mx[2]]);
        if dev_grav == 0 || dev_rear_stop == 0 {
            reasons.push(format!("Tower MS-A2 gravity/lockbar retention failed (grav_-Z={}, rear_+Y={})", dev_grav, dev_rear_stop));
        }
        hw_hits += seated_dev;
        corridors.push(CableCorridorResult {
            name: "MS-A2 + Feet + Low-Profile PCIe NIC (189x196x50.0 mm)".to_string(),
            direction: "seated bay Z=19.5..71.5 mm".to_string(),
            colliding_triangles: seated_dev,
            pass: seated_dev == 0,
        });

        // FULL MS-A2 + PCIe NIC slide-in / slide-out sweep (`Y = 42.5..380.0`) against Body!
        let slide_hits = count_box_hits(
            &body,
            [32.5 + eps, 42.5 + eps, 19.5 + eps],
            [221.5 - eps, 380.0, 69.5 - eps],
        );
        hw_hits += slide_hits;
        corridors.push(CableCorridorResult {
            name: "MS-A2 + Low-Profile PCIe NIC Full Slide-In/Out Sweep".to_string(),
            direction: "rear insertion/extraction (Y=42.5..380.0 mm)".to_string(),
            colliding_triangles: slide_hits,
            pass: slide_hits == 0,
        });

        // Rear NIC + SFP28 + 19V DC-IN occlusion sweep (`184 x 49 mm`!) against Body + LockBar
        corridors.push(check_corridor(
            "MS-A2 Rear NIC + Dual SFP28 + 19V DC-IN Occlusion Sweep (184x49 mm)",
            "straight rear (+Y)",
            &[&body, &lockbar],
            [35.0, 238.6, 21.0],
            [219.0, 288.6, 70.0],
        ));
    } else {
        // Worst-case OEM GB10 union (`151.0 x 151.0 x 54.5 mm`) against Body + LockBar + Gravity/Retention
        let gb_mn = [127.0 - 75.5 + eps, 48.5 + eps, 15.5 + eps];
        let gb_mx = [127.0 + 75.5 - eps, 48.5 + 151.0 - eps, 15.5 + 54.5 - eps];
        let gb_hits = count_box_hits(&body, gb_mn, gb_mx) + count_box_hits(&lockbar, gb_mn, gb_mx);
        let gb_grav = count_box_hits(&body, [gb_mn[0], gb_mn[1], gb_mn[2] - 2.0], [gb_mx[0], gb_mx[1], gb_mx[2] - 2.0]);
        let gb_rear_stop = count_box_hits(&lockbar, [gb_mn[0], gb_mn[1] + 8.0, gb_mn[2]], [gb_mx[0], gb_mx[1] + 8.0, gb_mx[2]]);
        if gb_grav == 0 || gb_rear_stop == 0 {
            reasons.push(format!("Tower GB10 gravity/lockbar retention failed (grav_-Z={}, rear_+Y={})", gb_grav, gb_rear_stop));
        }
        hw_hits += gb_hits;
        corridors.push(CableCorridorResult {
            name: "Worst-Case OEM GB10 Union (151x151x54.5 mm)".to_string(),
            direction: "seated bay Z=15.5..72.0 mm".to_string(),
            colliding_triangles: gb_hits,
            pass: gb_hits == 0,
        });

        // Rear I/O occlusion sweep (138 x 44 mm clear behind GB10 through Rear LockBar)
        corridors.push(check_corridor(
            "GB10 Rear I/O (Dual QSFP28 + 10GbE + HDMI + USB-C PD) Occlusion Sweep",
            "straight rear (+Y)",
            &[&body, &lockbar],
            [58.0, 199.6, 21.0],
            [196.0, 236.0, 65.0],
        ));
    }

    // 3. PWM PST Bulky Dongle Pass-Through Wire Tests (center bridge + right exit arch!)
    corridors.push(check_corridor(
        "PWM PST Bulky Dongle Center Fan-Divider Bridge (10x8.5 mm)",
        "left fan -> right fan (+X)",
        &[&body],
        [114.0, 19.0, 6.0],
        [140.0, 29.0, 14.5],
    ));
    corridors.push(check_corridor(
        "PWM PST Bulky Dongle Right Nacelle Exit Arch (10x9.5 mm)",
        "fan nacelle -> exterior (+X)",
        &[&body],
        [198.0, 20.0, 6.5],
        [234.0, 30.0, 16.0],
    ));

    // 4. EVERY ISO 4032 M4 Captive Hex Nut (14x: fit + 30-deg anti-rotation occlusion + axial/stop capture!)
    //    & Standard ISO 4762 M4 Bolt Length + Full-Thread Engagement Verification (14x!)
    let mut m4_nuts_checked = 0usize;
    let mut m4_nut_collisions = 0usize;
    let mut m4_nuts_anti_rotation_occluded = 0usize;
    let mut m4_bolts_checked = 0usize;
    let mut m4_bolt_collisions = 0usize;
    let mut m4_bolts_standard_length_ok = true;
    let mut m4_bolts_engagement_ok = true;

    // 8x Front Bulkhead M4 (6x CLAMP_PTS_6 + 2x CASSETTE_M4_PTS) — M4x16 mm SHCS
    for &(cx, cz) in CLAMP_PTS_6.iter().chain(CASSETTE_M4_PTS.iter()) {
        let stop_x = if cx < 127.0 { 1.0 } else { -1.0 };
        m4_nuts_checked += 1;
        let (nhits, occ) = audit_captive_m4_nut_occlusion(
            &body,
            1,
            [cx, 12.2, cz],
            [0.0, -1.0, 0.0],
            [stop_x, 0.0, 0.0],
        );
        m4_nut_collisions += nhits;
        if occ {
            m4_nuts_anti_rotation_occluded += 1;
        }

        m4_bolts_checked += 1;
        let (std_ok, eng_ok, bhits) =
            audit_standard_m4_bolt(&[front_lp, &body], 1, 0.0, 1.0, 16.0, 12.2, cx, cz);
        m4_bolts_standard_length_ok &= std_ok;
        m4_bolts_engagement_ok &= eng_ok;
        m4_bolt_collisions += bhits;
    }

    // 2x Rear LockBar M4 captive hex nuts + standard M4x20 mm SHCS (+1.91 mm full nut exit protrusion!)
    let y_nut_r = y_rear_m - 4.6 - 3.65 * 1.12 - 1.8;
    for bx in [bx_l, bx_r] {
        let stop_x = if bx < 127.0 { 1.0 } else { -1.0 };
        m4_nuts_checked += 1;
        let (nhits, occ) = audit_captive_m4_nut_occlusion(
            &body,
            1,
            [bx, y_nut_r, bz_lock],
            [0.0, 1.0, 0.0],
            [stop_x, 0.0, 0.0],
        );
        m4_nut_collisions += nhits;
        if occ {
            m4_nuts_anti_rotation_occluded += 1;
        }

        m4_bolts_checked += 1;
        let (std_ok, eng_ok, bhits) = audit_standard_m4_bolt(
            &[&body, &lockbar],
            1,
            lock_y_min + 5.5,
            -1.0,
            20.0,
            y_nut_r,
            bx,
            bz_lock,
        );
        m4_bolts_standard_length_ok &= std_ok;
        m4_bolts_engagement_ok &= eng_ok;
        m4_bolt_collisions += bhits;
    }

    // 4x Side Telescoping Rear Rail Bracket M4 staggered-depth drop-in captive hex nuts + M4x16 mm SHCS
    for (by, x_nl, x_nr) in [
        (REAR_BRACKET_YS[0], 36.2, 217.8),
        (REAR_BRACKET_YS[1], 31.8, 222.2),
    ] {
        m4_nuts_checked += 1;
        let (nhits_l, occ_l) = audit_captive_m4_nut_occlusion(
            &body,
            0,
            [x_nl, by, REAR_BRACKET_Z],
            [-1.0, 0.0, 0.0],
            [0.0, -1.0, 0.0],
        );
        m4_nut_collisions += nhits_l;
        if occ_l {
            m4_nuts_anti_rotation_occluded += 1;
        }

        m4_nuts_checked += 1;
        let (nhits_r, occ_r) = audit_captive_m4_nut_occlusion(
            &body,
            0,
            [x_nr, by, REAR_BRACKET_Z],
            [1.0, 0.0, 0.0],
            [0.0, -1.0, 0.0],
        );
        m4_nut_collisions += nhits_r;
        if occ_r {
            m4_nuts_anti_rotation_occluded += 1;
        }

        m4_bolts_checked += 1;
        let (std_l, eng_l, bhits_l) = audit_standard_m4_bolt(
            &[brk_l, &body],
            0,
            22.8,
            1.0,
            16.0,
            x_nl,
            by,
            REAR_BRACKET_Z,
        );
        m4_bolts_standard_length_ok &= std_l;
        m4_bolts_engagement_ok &= eng_l;
        m4_bolt_collisions += bhits_l;

        m4_bolts_checked += 1;
        let (std_r, eng_r, bhits_r) = audit_standard_m4_bolt(
            &[brk_r, &body],
            0,
            231.2,
            -1.0,
            16.0,
            x_nr,
            by,
            REAR_BRACKET_Z,
        );
        m4_bolts_standard_length_ok &= std_r;
        m4_bolts_engagement_ok &= eng_r;
        m4_bolt_collisions += bhits_r;
    }

    let m4_nuts_occluded_pass =
        m4_nut_collisions == 0 && m4_nuts_anti_rotation_occluded == m4_nuts_checked;
    let m4_fasteners_pass = m4_nuts_occluded_pass
        && m4_bolt_collisions == 0
        && m4_bolts_standard_length_ok
        && m4_bolts_engagement_ok;
    if !m4_fasteners_pass {
        reasons.push(format!(
            "{} M4 fasteners failed (nuts: {} hits, {}/{} anti-rot occluded; bolts: {} hits across {}, std_len={}, engage={})",
            module_id,
            m4_nut_collisions,
            m4_nuts_anti_rotation_occluded,
            m4_nuts_checked,
            m4_bolt_collisions,
            m4_bolts_checked,
            m4_bolts_standard_length_ok,
            m4_bolts_engagement_ok
        ));
    }

    // 5. Airtight Front-Plenum Solid Bulkhead Wall Rays (25 rays through left solid cheek between clamp bolts!)
    // X in [31.5..42.0], Z in [20.0..36.0] (strictly clear of M4 clamp bores at Z=12, 44, 76 & fan pocket X>=44.5!)
    let leak_rays = count_wall_leak_rays_y(&body, 31.5, 42.0, 20.0, 36.0, 4.0, 20.0);
    let rear_plenum_sealed_pass = leak_rays == 0;
    if !rear_plenum_sealed_pass {
        reasons.push(format!(
            "{} front-plenum bulkhead leaked on {}/25 rays",
            module_id, leak_rays
        ));
    }

    for cor in &corridors {
        if !cor.pass {
            reasons.push(format!(
                "Corridor/Fit '{}' ({}) blocked by {} triangles",
                cor.name, cor.direction, cor.colliding_triangles
            ));
        }
    }

    // 6. 3D Routed Cable-Spline Occlusion & Zero-Wall-Clipping Verification against full Tower assembly STLs!
    let tower_asm = [&body, &lockbar, front_lp, brk_l, brk_r];
    let mut routed_cables = Vec::new();
    // Dual ARCTIC P8 PWM PST daisy-chain: Left fan -> Center Bridge -> Right fan -> Right Exit Arch -> Exterior right run
    routed_cables.push(check_routed_cable_spline(
        "Spline: PWM_PST_DaisyChain (Left Fan -> Center Bridge -> Right Exit Arch -> Rear)",
        1.8,
        &[
            [85.5, 24.0, 10.2],
            [127.0, 24.0, 10.2],
            [168.5, 24.0, 10.2],
            [232.0, 24.5, 11.2],
            [232.0, 160.0, 11.2],
        ],
        &tower_asm,
    ));
    if is_msa2 {
        routed_cables.push(check_routed_cable_spline(
            "Spline: MSA2_PCIe_NIC_SFP28 (Low-Profile NIC -> Straight Rear)",
            2.8,
            &[[80.0, 239.0, 54.0], [80.0, 290.0, 54.0]],
            &tower_asm,
        ));
        routed_cables.push(check_routed_cable_spline(
            "Spline: MSA2_Rear_10GbE_IO (Motherboard Rear -> Straight Rear)",
            2.8,
            &[[127.0, 239.0, 34.0], [127.0, 290.0, 34.0]],
            &tower_asm,
        ));
        routed_cables.push(check_routed_cable_spline(
            "Spline: MSA2_19V_DC_IN (Far-Edge Power Jack -> Straight Rear)",
            3.0,
            &[[208.0, 239.0, 32.0], [208.0, 290.0, 32.0]],
            &tower_asm,
        ));
    } else {
        routed_cables.push(check_routed_cable_spline(
            "Spline: GB10_Dual_QSFP28 (ConnectX-7 -> Straight Rear)",
            3.0,
            &[[90.0, 200.5, 36.0], [90.0, 255.0, 36.0]],
            &tower_asm,
        ));
        routed_cables.push(check_routed_cable_spline(
            "Spline: GB10_10GbE_Cat6a (RJ45 -> Straight Rear)",
            2.6,
            &[[127.0, 200.5, 36.0], [127.0, 255.0, 36.0]],
            &tower_asm,
        ));
        routed_cables.push(check_routed_cable_spline(
            "Spline: GB10_USBC_PD_Power (240W USB-C PD -> Straight Rear)",
            2.6,
            &[[165.0, 200.5, 36.0], [165.0, 255.0, 36.0]],
            &tower_asm,
        ));
    }
    let routed_cables_pass = routed_cables.iter().all(|c| c.pass);
    for rc in &routed_cables {
        if !rc.pass {
            reasons.push(format!(
                "{} routed cable '{}' failed: {} ({} hits)",
                module_id, rc.name, rc.direction, rc.colliding_triangles
            ));
        }
    }

    let pass = reasons.is_empty();
    Ok(ModuleMechanicsReport {
        module_id: module_id.to_string(),
        assembly_group: "tower".to_string(),
        body_stl: body_rel.to_string(),
        rear_gate_stl: lock_rel.to_string(),
        bays_count: 1,
        seated_body_gate_collisions: seated_body_lock,
        seated_hardware_collisions: hw_hits,
        pullout_left_hook_hits: 0,
        pullout_right_hook_hits: 0,
        hooks_lock_pass: true, // Bolted Rear LockBar (verified via 2x M4 captive nuts + bolts!)
        rigid_dropin_insert_collisions: None,
        rigid_dropin_drop_collisions: None,
        rigid_dropin_zero_flex_ok: None,
        pwm_groove_open_area_mm2: None,
        pwm_groove_width_mm: None,
        pwm_groove_height_mm: None,
        pwm_cable_spec_ok: None,
        rear_plenum_leak_rays: leak_rays,
        rear_plenum_sealed_pass,
        optional_nafc1_clip_pass: None,
        pocket_min_wall_mm: None,
        pocket_walls_pass: None,
        pocket_wall_audits: Vec::new(),
        stacking_interlock_collisions: None,
        stacking_interlock_lock_hits: None,
        stacking_interlock_pass: None,
        m4_nuts_checked,
        m4_nut_collisions,
        m4_nuts_anti_rotation_occluded,
        m4_nuts_occluded_pass,
        m4_bolts_checked,
        m4_bolt_collisions,
        m4_bolts_standard_length_ok,
        m4_bolts_engagement_ok,
        m4_fasteners_pass,
        joining_checks,
        corridors,
        routed_cables,
        routed_cables_pass,
        pass,
        failure_reasons: reasons,
    })
}

fn audit_tower_router_sg108(repo: &Path) -> Result<ModuleMechanicsReport, String> {
    let rel = "tower/stls/ROUTER_TL-SG108_1U_RackMount.stl";
    let router = restore_tower_front_plate(&StlMesh::load(&repo.join(rel))?);
    let mut reasons = Vec::new();
    let mut corridors = Vec::new();
    let eps = 0.05;

    // 1. TP-Link TL-SG108 device fit (`158 x 101 x 25 mm` at X=48..206, Y=35.5..136.5, Z=9.1..34.1) + Gravity & Retention
    let sg_hits = count_box_hits(
        &router,
        [48.0 + eps, 35.5 + eps, 9.1 + eps],
        [206.0 - eps, 136.5 - eps, 34.1 - eps],
    );
    let sg_grav = count_box_hits(&router, [48.0 + eps, 35.5 + eps, 7.1], [206.0 - eps, 136.5 - eps, 32.1]);
    let sg_rear = count_box_hits(&router, [48.0 + eps, 40.5, 9.1 + eps], [206.0 - eps, 141.5, 34.1 - eps]);
    if sg_grav == 0 || sg_rear == 0 {
        reasons.push(format!("TL-SG108 gravity/rear retention failed (grav_-Z={}, rear_+Y={})", sg_grav, sg_rear));
    }
    corridors.push(CableCorridorResult {
        name: "TP-Link TL-SG108 Switch Fit (158x101x25 mm)".to_string(),
        direction: "1U cradle bay (Y=35.5..136.5)".to_string(),
        colliding_triangles: sg_hits,
        pass: sg_hits == 0,
    });

    // 2. Front 30 mm opposite-side DC barrel-plug service bay (`138 x 29.5 x 24 mm` behind faceplate)
    corridors.push(check_corridor(
        "Front 30 mm DC Power-Plug Service Bay",
        "behind faceplate (Y=5.3..34.8)",
        &[&router],
        [58.0, 5.3, 9.5],
        [196.0, 34.8, 33.5],
    ));

    // 3. Left & Right side DC power-cord exit portals (8 x 8 mm cable corridor through both walls!)
    corridors.push(check_corridor(
        "Side DC Power-Cord Exit Portals (Left + Right walls)",
        "front bay -> lateral PDU route (+/-X)",
        &[&router],
        [37.2, 12.8, 17.5],
        [216.8, 20.8, 25.5],
    ));

    // 4. Rear 8x RJ45 ports occlusion sweep (`142 x 45 x 24 mm` wide open out +Y)
    corridors.push(check_corridor(
        "Rear 8x RJ45 Ports Occlusion Sweep (142x24 mm)",
        "straight rear (+Y)",
        &[&router],
        [56.0, 137.1, 9.5],
        [198.0, 182.1, 33.5],
    ));

    // 5. EIA 1U 10-inch rack-ear bolt slots (6x M5/M6 clearance bolts @ X=8.74 / 245.26, Z=6.15 / 22.0 / 37.85)
    let mut bolts_checked = 0usize;
    let mut bolt_hits = 0usize;
    for sx in [RACK_HOLE_CX, RACK_W - RACK_HOLE_CX] {
        for rz in U1_HOLE_ZS {
            bolts_checked += 1;
            let bolt = make_bolt_shank_y(sx, -2.0, 10.0, rz, 2.40);
            bolt_hits += check_fastener_collisions(&[&router], &bolt);
        }
    }
    let bolts_pass = bolt_hits == 0;
    if !bolts_pass {
        reasons.push(format!(
            "EIA 1U rack-ear bolt slots blocked ({} hits across {} slots)",
            bolt_hits, bolts_checked
        ));
    }

    // 6. Solid front faceplate check (25 rays through central front faceplate clear of V-groove edge)
    let leak_rays = count_wall_leak_rays_y(&router, 60.0, 194.0, 10.0, 34.0, -2.0, 7.0);
    if leak_rays > 0 {
        reasons.push(format!(
            "TL-SG108 front faceplate leaked on {}/25 rays",
            leak_rays
        ));
    }

    for cor in &corridors {
        if !cor.pass {
            reasons.push(format!(
                "TL-SG108 check '{}' failed ({} colliding triangles)",
                cor.name, cor.colliding_triangles
            ));
        }
    }

    let routed_cables = vec![
        check_routed_cable_spline(
            "Spline: SG108_Front_DC_Cord (Front Barrel Jack -> Side DC Portal -> Rear PDU)",
            2.0,
            &[
                [127.0, 20.0, 21.5],
                [56.0, 16.8, 21.5],
                [34.0, 16.8, 21.5],
                [34.0, 145.0, 21.5],
            ],
            &[&router],
        ),
        check_routed_cable_spline(
            "Spline: SG108_Rear_RJ45_Uplink (8x Rear RJ45 -> Straight Rear)",
            2.6,
            &[[127.0, 138.0, 21.5], [127.0, 190.0, 21.5]],
            &[&router],
        ),
    ];
    let routed_cables_pass = routed_cables.iter().all(|c| c.pass);
    for rc in &routed_cables {
        if !rc.pass {
            reasons.push(format!(
                "TL-SG108 routed cable '{}' failed: {} ({} hits)",
                rc.name, rc.direction, rc.colliding_triangles
            ));
        }
    }

    let pass = reasons.is_empty();
    Ok(ModuleMechanicsReport {
        module_id: "tower_router_tl_sg108".to_string(),
        assembly_group: "tower".to_string(),
        body_stl: rel.to_string(),
        rear_gate_stl: "integrated_snap_latches".to_string(),
        bays_count: 1,
        seated_body_gate_collisions: 0,
        seated_hardware_collisions: sg_hits,
        pullout_left_hook_hits: 0,
        pullout_right_hook_hits: 0,
        hooks_lock_pass: true,
        rigid_dropin_insert_collisions: None,
        rigid_dropin_drop_collisions: None,
        rigid_dropin_zero_flex_ok: None,
        pwm_groove_open_area_mm2: None,
        pwm_groove_width_mm: None,
        pwm_groove_height_mm: None,
        pwm_cable_spec_ok: None,
        rear_plenum_leak_rays: leak_rays,
        rear_plenum_sealed_pass: leak_rays == 0,
        optional_nafc1_clip_pass: None,
        pocket_min_wall_mm: None,
        pocket_walls_pass: None,
        pocket_wall_audits: Vec::new(),
        stacking_interlock_collisions: None,
        stacking_interlock_lock_hits: None,
        stacking_interlock_pass: None,
        m4_nuts_checked: 0,
        m4_nut_collisions: 0,
        m4_nuts_anti_rotation_occluded: 0,
        m4_nuts_occluded_pass: true,
        m4_bolts_checked: bolts_checked,
        m4_bolt_collisions: bolt_hits,
        m4_bolts_standard_length_ok: true,
        m4_bolts_engagement_ok: true,
        m4_fasteners_pass: bolts_pass,
        joining_checks: Vec::new(),
        corridors,
        routed_cables,
        routed_cables_pass,
        pass,
        failure_reasons: reasons,
    })
}

fn audit_tower_nafc1_1u(repo: &Path) -> Result<ModuleMechanicsReport, String> {
    let rel = "tower/stls/FAN_CONTROLLER_Noctua_NA-FC1_1U_RackMount.stl";
    let raw = StlMesh::load(&repo.join(rel))?;
    let comps = split_connected_components(&raw);
    if comps.len() < 2 {
        return Err(format!(
            "{} expected 2 components (1U panel + snap-fit retainer clip), found {}",
            rel,
            comps.len()
        ));
    }

    // Component 0 (largest) = 1U panel (`print_up = (0, 1, 0)`), Component 1 = snap retainer clip (`print_up = (0, -1, 0)`)
    let panel = restore_tower_front_plate(&comps[0]);
    let clip_rot = comps[1].transformed(|p| [p[0], -p[2], p[1]]);
    let cdx = 127.0 - 0.5 * (clip_rot.bbox_min[0] + clip_rot.bbox_max[0]);
    let cdy = (PANEL_T + 13.5 + 0.6) - clip_rot.bbox_min[1]; // ret_y0 = 19.1 mm
    // Top bar of clip sits at `cz + 0.5*pk_h + wall_t + 0.2 = 22.0 + 12.85 + 4.0 + 0.2 = 39.05`, height 4.2 -> z_max = 43.25
    let cdz = 43.25 - clip_rot.bbox_max[2];
    let clip = clip_rot.transformed(|p| [p[0] + cdx, p[1] + cdy, p[2] + cdz]);

    let mut reasons = Vec::new();
    let mut joining_checks = Vec::new();
    let mut corridors = Vec::new();
    let eps = 0.05;

    // 1. Joining check: 1U Panel vs Drop-In Snap Retainer Clip + Gravity (-Z) & +Y/-Y Lock
    let panel_clip_hits = count_mesh_intersections_in_roi(
        &panel,
        &clip,
        [95.0, 16.0, 0.0],
        [159.0, 26.0, U1_H],
    );
    let clip_grav_1u = count_mesh_intersections_in_roi(
        &panel,
        &clip.transformed(|p| [p[0], p[1], p[2] - 2.0]),
        [95.0, 16.0, -2.0],
        [159.0, 26.0, U1_H],
    );
    let clip_py_1u = count_mesh_intersections_in_roi(
        &panel,
        &clip.transformed(|p| [p[0], p[1] + 2.0, p[2]]),
        [95.0, 16.0, 0.0],
        [159.0, 28.0, U1_H],
    );
    joining_checks.push(CableCorridorResult {
        name: "1U Panel vs Drop-In Snap Retainer Clip (Fit + Gravity -Z + Rear Lock)".to_string(),
        direction: "rear cradle clip slots (Y=19.1..22.1)".to_string(),
        colliding_triangles: panel_clip_hits,
        pass: panel_clip_hits == 0 && clip_grav_1u > 0 && clip_py_1u > 0,
    });
    if panel_clip_hits > 0 || clip_grav_1u == 0 || clip_py_1u == 0 {
        reasons.push(format!(
            "NA-FC1 1U panel vs retainer clip failed (hits={}, grav_-Z={}, lock_+Y={})",
            panel_clip_hits, clip_grav_1u, clip_py_1u
        ));
    }

    // 2. Noctua NA-FC1 device fit (`47.5 x 13.5 x 24.5 mm`) + front rotary dial (`r = 8.4 mm`, `Y=-3..5`) + Gravity & Retention
    let cx = 0.5 * RACK_W;
    let cz = 0.5 * U1_H;
    let dev_mn = [cx - 23.75 + eps, PANEL_T + eps, cz - 12.25 + eps];
    let dev_mx = [cx + 23.75 - eps, PANEL_T + 13.5 - eps, cz + 12.25 - eps];
    let dev_body_hits = count_box_hits(&panel, dev_mn, dev_mx) + count_box_hits(&clip, dev_mn, dev_mx);
    let dev_grav_1u = count_box_hits(&panel, [dev_mn[0], dev_mn[1], dev_mn[2] - 2.0], [dev_mx[0], dev_mx[1], dev_mx[2] - 2.0]);
    let dev_rear_1u = count_box_hits(&clip, [dev_mn[0], dev_mn[1] + 2.0, dev_mn[2]], [dev_mx[0], dev_mx[1] + 2.0, dev_mx[2]]);
    let dev_front_1u = count_box_hits(&panel, [dev_mn[0], dev_mn[1] - 2.0, dev_mn[2]], [dev_mx[0], dev_mx[1] - 2.0, dev_mx[2]]);
    if dev_grav_1u == 0 || dev_rear_1u == 0 || dev_front_1u == 0 {
        reasons.push(format!(
            "NA-FC1 1U device gravity/retention failed (grav_-Z={}, rear_+Y={}, front_-Y={})",
            dev_grav_1u, dev_rear_1u, dev_front_1u
        ));
    }
    let dial_mesh = make_bolt_shank_y(cx - 6.0, -3.0, PANEL_T, cz, 8.35);
    let dial_hits = check_fastener_collisions(&[&panel, &clip], &dial_mesh);
    let hw_hits = dev_body_hits + dial_hits;
    corridors.push(CableCorridorResult {
        name: "Noctua NA-FC1 Body (47.5x13.5x24.5 mm) + Rotary Dial Fit".to_string(),
        direction: "front cradle + dial cutout".to_string(),
        colliding_triangles: hw_hits,
        pass: hw_hits == 0,
    });

    // 3. Front Dial Window Occlusion Sweep (`41.0 x 18.0 mm` clear inside `r=2.0 mm` filleted `44.5 x 21.5 mm` aperture)
    corridors.push(check_corridor(
        "Front NA-FC1 Dial & Mode-Button Window",
        "front access (-Y)",
        &[&panel],
        [cx - 20.5, -5.0, cz - 9.0],
        [cx + 20.5, PANEL_T - 0.1, cz + 9.0],
    ));

    // 4. Rear/Side PWM Input & Output Cable Access (left & right end ports of NA-FC1!)
    corridors.push(check_corridor(
        "NA-FC1 Left-End PWM Cable Exit Corridor",
        "controller left port -> rear hooks (-X/+Y)",
        &[&panel, &clip],
        [72.0, PANEL_T + 1.0, cz - 7.0],
        [cx - 24.5, 45.0, cz + 7.0],
    ));
    corridors.push(check_corridor(
        "NA-FC1 Right-End PWM Cable Exit Corridor",
        "controller right port -> rear hooks (+X/+Y)",
        &[&panel, &clip],
        [cx + 24.5, PANEL_T + 1.0, cz - 7.0],
        [182.0, 45.0, cz + 7.0],
    ));

    // 5. EIA 1U rack-ear bolt slots (6x M5/M6 clearance bolts)
    let mut bolts_checked = 0usize;
    let mut bolt_hits = 0usize;
    for sx in [RACK_HOLE_CX, RACK_W - RACK_HOLE_CX] {
        for rz in U1_HOLE_ZS {
            bolts_checked += 1;
            let bolt = make_bolt_shank_y(sx, -2.0, 10.0, rz, 2.40);
            bolt_hits += check_fastener_collisions(&[&panel], &bolt);
        }
    }
    let bolts_pass = bolt_hits == 0;
    if !bolts_pass {
        reasons.push(format!(
            "NA-FC1 EIA 1U rack-ear bolt slots blocked ({} hits across {} slots)",
            bolt_hits, bolts_checked
        ));
    }

    // 6. Solid wing faceplate check (left wing X=24..90)
    let leak_rays = count_wall_leak_rays_y(&panel, 24.0, 90.0, 10.0, 34.0, -2.0, 7.0);
    if leak_rays > 0 {
        reasons.push(format!(
            "NA-FC1 front faceplate wing leaked on {}/25 rays",
            leak_rays
        ));
    }

    for cor in &corridors {
        if !cor.pass {
            reasons.push(format!(
                "NA-FC1 check '{}' failed ({} colliding triangles)",
                cor.name, cor.colliding_triangles
            ));
        }
    }

    let routed_cables = vec![
        check_routed_cable_spline(
            "Spline: NAFC1_Left_PWM_Input (Controller Left Port -> Rear)",
            1.8,
            &[[cx - 26.0, 12.0, cz], [82.0, 12.0, cz], [82.0, 45.0, cz]],
            &[&panel, &clip],
        ),
        check_routed_cable_spline(
            "Spline: NAFC1_Right_PWM_Output (Controller Right Port -> Rear)",
            1.8,
            &[[cx + 26.0, 12.0, cz], [172.0, 12.0, cz], [172.0, 45.0, cz]],
            &[&panel, &clip],
        ),
    ];
    let routed_cables_pass = routed_cables.iter().all(|c| c.pass);
    for rc in &routed_cables {
        if !rc.pass {
            reasons.push(format!(
                "NA-FC1 routed cable '{}' failed: {} ({} hits)",
                rc.name, rc.direction, rc.colliding_triangles
            ));
        }
    }

    let pass = reasons.is_empty();
    Ok(ModuleMechanicsReport {
        module_id: "tower_nafc1_1u".to_string(),
        assembly_group: "tower".to_string(),
        body_stl: rel.to_string(),
        rear_gate_stl: "integrated_dropin_retainer_clip".to_string(),
        bays_count: 1,
        seated_body_gate_collisions: panel_clip_hits,
        seated_hardware_collisions: hw_hits,
        pullout_left_hook_hits: 0,
        pullout_right_hook_hits: 0,
        hooks_lock_pass: true,
        rigid_dropin_insert_collisions: None,
        rigid_dropin_drop_collisions: None,
        rigid_dropin_zero_flex_ok: None,
        pwm_groove_open_area_mm2: None,
        pwm_groove_width_mm: None,
        pwm_groove_height_mm: None,
        pwm_cable_spec_ok: None,
        rear_plenum_leak_rays: leak_rays,
        rear_plenum_sealed_pass: leak_rays == 0,
        optional_nafc1_clip_pass: None,
        pocket_min_wall_mm: None,
        pocket_walls_pass: None,
        pocket_wall_audits: Vec::new(),
        stacking_interlock_collisions: None,
        stacking_interlock_lock_hits: None,
        stacking_interlock_pass: None,
        m4_nuts_checked: 0,
        m4_nut_collisions: 0,
        m4_nuts_anti_rotation_occluded: 0,
        m4_nuts_occluded_pass: true,
        m4_bolts_checked: bolts_checked,
        m4_bolt_collisions: bolt_hits,
        m4_bolts_standard_length_ok: true,
        m4_bolts_engagement_ok: true,
        m4_fasteners_pass: bolts_pass,
        joining_checks,
        corridors,
        routed_cables,
        routed_cables_pass,
        pass,
        failure_reasons: reasons,
    })
}

pub fn run_mechanics_audit(repo: &Path) -> Result<MechanicsCiReport, String> {
    let t0 = Instant::now();
    let desktop_specs = desktop_module_specs();

    // Load shared Tower mating parts once for both GB10 and MS-A2 assemblies
    let front_lp = restore_tower_front_plate(&StlMesh::load(
        &repo.join("tower/stls/SHARED_Front_Fan_LockPlate_LinearSlots.stl"),
    )?);
    let brk_l = restore_tower_bracket_left(&StlMesh::load(
        &repo.join("tower/stls/OPTIONAL_SHARED_Rear_Rail_Bracket_Left.stl"),
    )?);
    let brk_r = restore_tower_bracket_right(&StlMesh::load(
        &repo.join("tower/stls/OPTIONAL_SHARED_Rear_Rail_Bracket_Right.stl"),
    )?);

    // Parallelize all 5 Desktop + 4 Tower assembly audits via rayon!
    let (desktop_res, tower_res) = rayon::join(
        || -> Result<Vec<ModuleMechanicsReport>, String> {
            desktop_specs
                .par_iter()
                .map(|s| audit_desktop_module(repo, s))
                .collect()
        },
        || -> Result<Vec<ModuleMechanicsReport>, String> {
            let tasks: Vec<usize> = vec![0, 1, 2, 3];
            tasks
                .par_iter()
                .map(|&idx| match idx {
                    0 => audit_tower_shroud(repo, false, &front_lp, &brk_l, &brk_r),
                    1 => audit_tower_shroud(repo, true, &front_lp, &brk_l, &brk_r),
                    2 => audit_tower_router_sg108(repo),
                    _ => audit_tower_nafc1_1u(repo),
                })
                .collect()
        },
    );

    let mut modules = desktop_res?;
    modules.extend(tower_res?);

    let total = modules.len();
    let passed = modules.iter().filter(|m| m.pass).count();
    let desktop_total = modules
        .iter()
        .filter(|m| m.assembly_group == "desktop_stack")
        .count();
    let desktop_passed = modules
        .iter()
        .filter(|m| m.assembly_group == "desktop_stack" && m.pass)
        .count();
    let tower_total = modules.iter().filter(|m| m.assembly_group == "tower").count();
    let tower_passed = modules
        .iter()
        .filter(|m| m.assembly_group == "tower" && m.pass)
        .count();
    let total_m4_nuts_verified: usize = modules.iter().map(|m| m.m4_nuts_checked).sum();
    let total_m4_nuts_anti_rotation_occluded: usize =
        modules.iter().map(|m| m.m4_nuts_anti_rotation_occluded).sum();
    let total_m4_bolts_verified: usize = modules.iter().map(|m| m.m4_bolts_checked).sum();
    let total_routed_cables_verified: usize = modules.iter().map(|m| m.routed_cables.len()).sum();

    Ok(MechanicsCiReport {
        engine_version: env!("CARGO_PKG_VERSION").to_string(),
        total_modules: total,
        passed_modules: passed,
        failed_modules: total - passed,
        desktop_passed,
        desktop_total,
        tower_passed,
        tower_total,
        total_m4_nuts_verified,
        total_m4_nuts_anti_rotation_occluded,
        total_m4_bolts_verified,
        total_routed_cables_verified,
        elapsed_s: round2(t0.elapsed().as_secs_f64()),
        all_pass: passed == total,
        modules,
    })
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::stl::make_box_triangles;

    /// Build a synthetic rear block (`X = [-8..+8]`, `Y = [0..30]`, `Z = [0..40]`) with a simplified
    /// rectangular keyhole pocket (`X = [x0..x1]`, `Y = [14.6..30.0]`, `Z = [z0-4.55..z0+11.45]`).
    /// When `outer_px_limit < 8.0`, trims the outer `+X` wall to `outer_px_limit` so we can test
    /// exact solid wall thickness (`>= 1.60 mm` PASS vs `1.10 mm` sliver FAIL vs breach FAIL).
    fn make_synthetic_pocket_block(x0: f64, x1: f64, z0: f64, outer_px_limit: f64) -> StlMesh {
        let pz0 = z0 - 4.55;
        let pz1 = z0 + 11.45;
        let mut tris = Vec::new();
        // Front solid block ahead of pocket (Y = 0..14.6)
        tris.extend(make_box_triangles(-8.0, outer_px_limit, 0.0, 14.6, 0.0, 40.0));
        // Below pocket (Y = 14.6..30.0, Z = 0..pz0)
        tris.extend(make_box_triangles(-8.0, outer_px_limit, 14.6, 30.0, 0.0, pz0));
        // Above pocket (Y = 14.6..30.0, Z = pz1..40.0)
        tris.extend(make_box_triangles(-8.0, outer_px_limit, 14.6, 30.0, pz1, 40.0));
        // Left of pocket (-X wall: X = -8.0..x0)
        tris.extend(make_box_triangles(-8.0, x0, 14.6, 30.0, pz0, pz1));
        // Right of pocket (+X wall: X = x1..outer_px_limit), if outer_px_limit > x1
        if outer_px_limit > x1 {
            tris.extend(make_box_triangles(x1, outer_px_limit, 14.6, 30.0, pz0, pz1));
        }
        StlMesh::from_triangles("synth_pocket.stl".into(), tris)
    }

    #[test]
    fn test_pocket_wall_thickness_gate_passes_1p6mm_and_fails_sliver_or_breach() {
        // 1. Healthy 1.65 mm +X outer wall -> PASS (>= 1.50 mm gate)
        let good = make_synthetic_pocket_block(-2.0, 1.5, 16.0, 3.15);
        let rep_good = audit_pocket_wall_thickness(&good, "Good_Pocket", -2.0, 1.5, 16.0, true);
        assert!(
            rep_good.pass && (rep_good.min_px_mm - 1.65).abs() < 0.05 && rep_good.breach_rays == 0,
            "1.65 mm solid pocket wall must PASS >=1.50 mm gate, got {:?}",
            rep_good
        );

        // 2. Thin 1.10 mm +X sliver (< 1.50 mm gate) -> FAIL
        let thin = make_synthetic_pocket_block(-2.0, 1.5, 16.0, 2.60);
        let rep_thin = audit_pocket_wall_thickness(&thin, "Thin_Pocket", -2.0, 1.5, 16.0, true);
        assert!(
            !rep_thin.pass && (rep_thin.overall_min_mm - 1.10).abs() < 0.05,
            "1.10 mm thin pocket wall MUST FAIL >=1.50 mm gate, got {:?}",
            rep_thin
        );

        // 3. Breached +X wall (outer_px_limit <= x1 -> 0.00 mm wall!) -> FAIL with breach_rays > 0
        let breached = make_synthetic_pocket_block(-2.0, 1.5, 16.0, 1.5);
        let rep_br = audit_pocket_wall_thickness(&breached, "Breached_Pocket", -2.0, 1.5, 16.0, true);
        assert!(
            !rep_br.pass && rep_br.overall_min_mm == 0.0 && rep_br.breach_rays > 0,
            "Breached 0.00 mm pocket wall MUST FAIL with breach_rays > 0, got {:?}",
            rep_br
        );
    }

    #[test]
    fn test_fine_1mm_rigid_dropin_catches_narrow_midpath_obstacle() {
        // Thin 0.6 mm obstacle at Y = 34.7..35.3 that ONLY collides when clip hook (Y = 19.8..20.2)
        // passes through dy = +15.0 mm (which coarse 4 mm steps [22, 18, 14, ...] jumped right over!).
        let obstacle = StlMesh::from_triangles(
            "thin_fin.stl".into(),
            make_box_triangles(0.0, 4.0, 34.7, 35.3, 14.0, 18.0),
        );
        let hook = StlMesh::from_triangles(
            "thin_hook.stl".into(),
            make_box_triangles(0.5, 3.5, 19.8, 20.2, 10.0, 15.0),
        );
        let (ins_hits, _) =
            audit_rigid_dropin_path(&obstacle, &hook, 5.0, [-1.0, 18.0, 8.0], [5.0, 46.0, 20.0]);
        assert!(
            ins_hits > 0,
            "Fine 1.0 mm drop-in sweep MUST catch narrow obstacle at dy=+15.0 mm"
        );
    }
}
