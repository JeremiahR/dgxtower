use clap::{Parser, Subcommand};
use dgx_ci::cluster::run_cluster_shards;
use dgx_ci::fluid_thermal::{
    default_enclosure_specs, verify_enclosure_physics, EnclosurePhysicsSummary,
};
use dgx_ci::slicer_ci::{audit_slicer_zero_support, SlicerConfig, SlicerReport};
use dgx_ci::stl::{ManifoldSummary, StlMesh};
use rayon::prelude::*;
use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};
use std::fs;
use std::path::{Path, PathBuf};
use std::process::ExitCode;
use std::time::Instant;

#[derive(Parser, Debug)]
#[command(
    name = "dgx-ci",
    version,
    about = "Deterministic Rust CAD 0.20mm Zero-Support Slicer & 3D Voxelized Fluid/Thermal Physics CI Engine"
)]
struct Cli {
    #[command(subcommand)]
    command: Commands,
}

#[derive(Subcommand, Debug)]
enum Commands {
    /// Audit ALL STLs in desktop_stack/stls/ and tower/stls/ at 0.20 mm layer height (exits non-zero if ANY fails)
    VerifyGeometry {
        #[arg(long, default_value = "..")]
        repo: PathBuf,
        #[arg(long)]
        out: Option<PathBuf>,
        #[arg(long, default_value_t = 0.20)]
        layer_height: f64,
        #[arg(long, default_value_t = 0.25)]
        xy_res: f64,
        #[arg(long)]
        shard_index: Option<usize>,
        #[arg(long)]
        shard_total: Option<usize>,
    },
    /// Run 3D voxelized Water + Airflow/40PPI + 3D CHT Thermal physics CI on all enclosures & export 2D fields
    VerifyPhysics {
        #[arg(long, default_value = "..")]
        repo: PathBuf,
        #[arg(long)]
        out: Option<PathBuf>,
        #[arg(long, default_value_t = 2.0)]
        dx: f64,
        /// Optional comma-separated subset of enclosure IDs (e.g. 1x_solo,tower_gb10)
        #[arg(long)]
        enclosures: Option<String>,
    },
    /// Run full Geometry + Physics CI and write deterministic SHA-256-fingerprinted ci_report.json
    VerifyAll {
        #[arg(long, default_value = "..")]
        repo: PathBuf,
        #[arg(long, default_value = "../ci_report.json")]
        out: PathBuf,
        #[arg(long, default_value_t = 0.20)]
        layer_height: f64,
        #[arg(long, default_value_t = 0.25)]
        xy_res: f64,
        #[arg(long, default_value_t = 2.0)]
        dx: f64,
    },
    /// Dispatch parallel verification shards across remote cluster nodes via SSH (e.g. spark-1,spark-4)
    ClusterRun {
        #[arg(long, value_delimiter = ',', default_value = "spark-1,spark-4")]
        hosts: Vec<String>,
        #[arg(long, default_value = "..")]
        repo: PathBuf,
        #[arg(long, default_value = "/tmp/dgxtower_ci_cluster")]
        remote_dir: String,
        #[arg(long)]
        out: Option<PathBuf>,
    },
}

#[derive(Debug, Clone, Serialize, Deserialize)]
struct StlAuditEntry {
    file: String,
    group: String,
    sha256: String,
    manifold: ManifoldSummary,
    slicer: SlicerReport,
    pass: bool,
    failure_reasons: Vec<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
struct GeometryReport {
    engine_version: String,
    layer_height_mm: f64,
    xy_res_mm: f64,
    total_stls: usize,
    passed_stls: usize,
    failed_stls: usize,
    desktop_stack_passed: usize,
    desktop_stack_total: usize,
    tower_passed: usize,
    tower_total: usize,
    elapsed_s: f64,
    all_pass: bool,
    stls: Vec<StlAuditEntry>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
struct PhysicsReport {
    engine_version: String,
    grid_dx_mm: f64,
    total_enclosures: usize,
    passed_enclosures: usize,
    elapsed_s: f64,
    all_pass: bool,
    enclosures: Vec<EnclosurePhysicsSummary>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
struct FullCiReport {
    engine_version: String,
    report_sha256: String,
    all_pass: bool,
    geometry: GeometryReport,
    physics: PhysicsReport,
}

fn collect_stls(dir: &Path) -> Vec<PathBuf> {
    let mut out = Vec::new();
    fn walk(d: &Path, acc: &mut Vec<PathBuf>) {
        if let Ok(entries) = fs::read_dir(d) {
            for e in entries.flatten() {
                let p = e.path();
                if p.is_dir() {
                    walk(&p, acc);
                } else if p
                    .extension()
                    .and_then(|s| s.to_str())
                    .map(|ext| ext.eq_ignore_ascii_case("stl"))
                    .unwrap_or(false)
                {
                    acc.push(p);
                }
            }
        }
    }
    walk(dir, &mut out);
    out.sort();
    out
}

fn run_geometry_audit(
    repo: &Path,
    layer_height: f64,
    xy_res: f64,
    shard_index: Option<usize>,
    shard_total: Option<usize>,
) -> Result<GeometryReport, String> {
    let t0 = Instant::now();
    let cfg = SlicerConfig {
        layer_height_mm: layer_height,
        xy_res_mm: xy_res,
        ..SlicerConfig::default()
    };

    let mut targets: Vec<(String, PathBuf)> = Vec::new();
    for (group, rel) in [
        ("desktop_stack", "desktop_stack/stls"),
        ("tower", "tower/stls"),
    ] {
        let dir = repo.join(rel);
        for p in collect_stls(&dir) {
            targets.push((group.to_string(), p));
        }
    }

    if let (Some(si), Some(st)) = (shard_index, shard_total) {
        if st > 0 {
            targets = targets
                .into_iter()
                .enumerate()
                .filter(|(i, _)| i % st == si)
                .map(|(_, v)| v)
                .collect();
        }
    }

    if targets.is_empty() {
        return Err(format!(
            "No STL files found under {}/desktop_stack/stls or {}/tower/stls",
            repo.display(),
            repo.display()
        ));
    }

    // Parallelize across STLs AND inside each STL's layers via rayon work-stealing
    let entries: Result<Vec<StlAuditEntry>, String> = targets
        .par_iter()
        .map(|(group, path)| {
            let mesh = StlMesh::load(path)?;
            let rel = path
                .strip_prefix(repo)
                .unwrap_or(path)
                .to_string_lossy()
                .replace('\\', "/");
            let strict_250 = group == "desktop_stack";
            let manifold = mesh.manifold_summary(strict_250);
            let slicer = audit_slicer_zero_support(&mesh, &cfg);

            let mut reasons = Vec::new();
            if !manifold.watertight {
                reasons.push(format!(
                    "not watertight (boundary={}, non_manifold={}, winding={})",
                    manifold.boundary_edges,
                    manifold.non_manifold_edges,
                    manifold.mismatched_winding_edges
                ));
            }
            if !manifold.pre_oriented_z0 {
                reasons.push(format!(
                    "not pre-oriented on Z=0 (z_min={:.2} mm)",
                    manifold.z_min_mm
                ));
            }
            if !manifold.bed_fit.bed_fit_ok {
                reasons.push(format!("bed fit failed: {}", manifold.bed_fit.note));
            }
            reasons.extend(slicer.failure_reasons.clone());

            let pass = reasons.is_empty();
            Ok(StlAuditEntry {
                file: rel,
                group: group.clone(),
                sha256: mesh.sha256,
                manifold,
                slicer,
                pass,
                failure_reasons: reasons,
            })
        })
        .collect();

    let stls = entries?;
    let total = stls.len();
    let passed = stls.iter().filter(|e| e.pass).count();
    let desk_tot = stls.iter().filter(|e| e.group == "desktop_stack").count();
    let desk_pass = stls
        .iter()
        .filter(|e| e.group == "desktop_stack" && e.pass)
        .count();
    let tow_tot = stls.iter().filter(|e| e.group == "tower").count();
    let tow_pass = stls.iter().filter(|e| e.group == "tower" && e.pass).count();

    Ok(GeometryReport {
        engine_version: env!("CARGO_PKG_VERSION").to_string(),
        layer_height_mm: layer_height,
        xy_res_mm: xy_res,
        total_stls: total,
        passed_stls: passed,
        failed_stls: total - passed,
        desktop_stack_passed: desk_pass,
        desktop_stack_total: desk_tot,
        tower_passed: tow_pass,
        tower_total: tow_tot,
        elapsed_s: ((t0.elapsed().as_secs_f64()) * 100.0).round() / 100.0,
        all_pass: passed == total,
        stls,
    })
}

fn print_geometry_table(rep: &GeometryReport) {
    println!(
        "\n=== DGX-CI GEOMETRY AUDIT ({:.2} mm Z layers, {:.2} mm XY grid) ===",
        rep.layer_height_mm, rep.xy_res_mm
    );
    for group in ["desktop_stack", "tower"] {
        let sub: Vec<&StlAuditEntry> = rep.stls.iter().filter(|e| e.group == group).collect();
        if sub.is_empty() {
            continue;
        }
        println!("\n--- {} ({} STLs) ---", group, sub.len());
        println!(
            "{:<58} | {:<3} | {:<3} | {:<17} | {:>7} | {:>4} | {:>5} | {:>6} | {}",
            "STL File", "WT", "Z0", "Extents (mm)", ">48°cm²", "Isl", "CantL", "Maxmm²", "Status"
        );
        println!("{}", "-".repeat(138));
        for e in sub {
            let short = e
                .file
                .strip_prefix(&format!("{}/stls/", group))
                .unwrap_or(&e.file);
            let ext = e.manifold.extents_mm;
            let ext_s = format!("{:.0}x{:.0}x{:.0}", ext[0], ext[1], ext[2]);
            let status = if e.pass {
                "PASS".to_string()
            } else {
                format!("FAIL: {}", e.failure_reasons.join("; "))
            };
            println!(
                "{:<58} | {:<3} | {:<3} | {:<17} | {:>7.2} | {:>4} | {:>5} | {:>6.1} | {}",
                short,
                if e.manifold.watertight { "OK" } else { "NO" },
                if e.manifold.pre_oriented_z0 { "YES" } else { "NO" },
                ext_s,
                e.slicer.face_histogram.overhang_gt48_cm2,
                e.slicer.floating_island_count,
                e.slicer.cantilever_layer_count,
                e.slicer.max_cantilever_area_mm2,
                status
            );
            if !e.slicer.floating_islands.is_empty() {
                for isl in e.slicer.floating_islands.iter().take(5) {
                    println!(
                        "    [ISLAND]     Z={:.2} mm  X={:.2} mm  Y={:.2} mm  area={:.2} mm²  bbox=([{:.1},{:.1}], [{:.1},{:.1}])",
                        isl.z_mm, isl.x_mm, isl.y_mm, isl.area_mm2,
                        isl.bbox_x_mm[0], isl.bbox_x_mm[1], isl.bbox_y_mm[0], isl.bbox_y_mm[1]
                    );
                }
            }
            if !e.slicer.cantilever_findings.is_empty() {
                for c in e.slicer.cantilever_findings.iter().take(4) {
                    println!(
                        "    [CANTILEVER] Z={:.2} mm  area={:.2} mm²  reach={:.2} mm  bbox=([{:.1},{:.1}], [{:.1},{:.1}])",
                        c.z_mm, c.area_mm2, c.max_reach_mm,
                        c.bbox_x_mm[0], c.bbox_x_mm[1], c.bbox_y_mm[0], c.bbox_y_mm[1]
                    );
                }
            }
        }
    }
    println!(
        "\nGeometry Summary ({:.2}s): {}/{} PASS  (desktop_stack: {}/{}, tower: {}/{})",
        rep.elapsed_s,
        rep.passed_stls,
        rep.total_stls,
        rep.desktop_stack_passed,
        rep.desktop_stack_total,
        rep.tower_passed,
        rep.tower_total
    );
}

fn run_physics_audit(
    repo: &Path,
    dx_mm: f64,
    enclosures_filter: Option<&str>,
) -> Result<PhysicsReport, String> {
    let t0 = Instant::now();
    let fields_dir = repo.join("ci_artifacts").join("fields");
    let mut specs = default_enclosure_specs();

    if let Some(filter) = enclosures_filter {
        let wanted: Vec<&str> = filter.split(',').map(|s| s.trim()).filter(|s| !s.is_empty()).collect();
        specs.retain(|s| wanted.contains(&s.id));
    }

    if specs.is_empty() {
        return Err("No matching enclosures selected for physics audit".to_string());
    }

    let mut summaries = Vec::with_capacity(specs.len());
    for spec in &specs {
        let res = verify_enclosure_physics(spec, repo, &fields_dir, dx_mm)?;
        summaries.push(res);
    }

    let total = summaries.len();
    let passed = summaries.iter().filter(|s| s.pass).count();

    Ok(PhysicsReport {
        engine_version: env!("CARGO_PKG_VERSION").to_string(),
        grid_dx_mm: dx_mm,
        total_enclosures: total,
        passed_enclosures: passed,
        elapsed_s: ((t0.elapsed().as_secs_f64()) * 100.0).round() / 100.0,
        all_pass: passed == total,
        enclosures: summaries,
    })
}

fn print_physics_table(rep: &PhysicsReport) {
    println!(
        "\n=== DGX-CI 3D VOXELIZED PHYSICS AUDIT (dx = {:.1} mm) ===",
        rep.grid_dx_mm
    );
    println!(
        "{:<18} | {:>6} | {:>5} | {:>6} | {:>6} | {:>6} | {:>6} | {:>7} | {:>7} | {:>6} | {}",
        "Enclosure",
        "Water%",
        "Dh_mm",
        "Wet%",
        "CFM",
        "40PPI",
        "Leak%",
        "Tdie°C",
        "+40PPI",
        "ΔBay°C",
        "Status"
    );
    println!("{}", "-".repeat(118));
    for e in &rep.enclosures {
        println!(
            "{:<18} | {:>5.1}% | {:>5.1} | {:>5.1}% | {:>6.1} | {:>6.1} | {:>5.1}% | {:>7.2} | {:>7.2} | {:>6.2} | {}",
            e.enclosure_id,
            e.water_test.channel_continuity_pct,
            e.water_test.hydraulic_diameter_mm,
            e.water_test.wetted_chassis_surface_pct,
            e.airflow_test.intake_cfm,
            e.airflow_test.filter_40ppi_clean_cfm,
            e.airflow_test.parasitic_leak_pct,
            e.thermal_test.peak_die_c,
            e.thermal_test.peak_die_40ppi_clean_c,
            e.thermal_test.bay_to_bay_delta_t_c,
            if e.pass { "PASS" } else { "FAIL" }
        );
    }
    println!(
        "\nPhysics Summary ({:.2}s): {}/{} PASS  (2D field JSONs written to ci_artifacts/fields/*.json)",
        rep.elapsed_s, rep.passed_enclosures, rep.total_enclosures
    );
}

fn main() -> ExitCode {
    let cli = Cli::parse();

    match cli.command {
        Commands::VerifyGeometry {
            repo,
            out,
            layer_height,
            xy_res,
            shard_index,
            shard_total,
        } => match run_geometry_audit(&repo, layer_height, xy_res, shard_index, shard_total) {
            Ok(rep) => {
                print_geometry_table(&rep);
                if let Some(out_path) = out {
                    if let Ok(js) = serde_json::to_string_pretty(&rep) {
                        if let Err(e) = fs::write(&out_path, js) {
                            eprintln!("Error writing {}: {}", out_path.display(), e);
                            return ExitCode::FAILURE;
                        }
                    }
                }
                if rep.all_pass {
                    ExitCode::SUCCESS
                } else {
                    ExitCode::FAILURE
                }
            }
            Err(e) => {
                eprintln!("ERROR: {}", e);
                ExitCode::FAILURE
            }
        },

        Commands::VerifyPhysics {
            repo,
            out,
            dx,
            enclosures,
        } => match run_physics_audit(&repo, dx, enclosures.as_deref()) {
            Ok(rep) => {
                print_physics_table(&rep);
                if let Some(out_path) = out {
                    if let Ok(js) = serde_json::to_string_pretty(&rep) {
                        if let Err(e) = fs::write(&out_path, js) {
                            eprintln!("Error writing {}: {}", out_path.display(), e);
                            return ExitCode::FAILURE;
                        }
                    }
                }
                if rep.all_pass {
                    ExitCode::SUCCESS
                } else {
                    ExitCode::FAILURE
                }
            }
            Err(e) => {
                eprintln!("ERROR: {}", e);
                ExitCode::FAILURE
            }
        },

        Commands::VerifyAll {
            repo,
            out,
            layer_height,
            xy_res,
            dx,
        } => {
            let geo = match run_geometry_audit(&repo, layer_height, xy_res, None, None) {
                Ok(g) => g,
                Err(e) => {
                    eprintln!("ERROR (geometry): {}", e);
                    return ExitCode::FAILURE;
                }
            };
            print_geometry_table(&geo);

            let phys = match run_physics_audit(&repo, dx, None) {
                Ok(p) => p,
                Err(e) => {
                    eprintln!("ERROR (physics): {}", e);
                    return ExitCode::FAILURE;
                }
            };
            print_physics_table(&phys);

            let all_pass = geo.all_pass && phys.all_pass;
            // Compute deterministic fingerprint over sorted STL SHA-256s + geometry/physics pass status
            let mut hasher = Sha256::new();
            for s in &geo.stls {
                hasher.update(s.file.as_bytes());
                hasher.update(b":");
                hasher.update(s.sha256.as_bytes());
                hasher.update(b"\n");
            }
            for e in &phys.enclosures {
                hasher.update(e.enclosure_id.as_bytes());
                hasher.update(format!(":{:.2}:{:.2}\n", e.airflow_test.intake_cfm, e.thermal_test.peak_die_c).as_bytes());
            }
            let report_sha256 = format!("{:x}", hasher.finalize());

            let full = FullCiReport {
                engine_version: env!("CARGO_PKG_VERSION").to_string(),
                report_sha256: report_sha256.clone(),
                all_pass,
                geometry: geo,
                physics: phys,
            };

            match serde_json::to_string_pretty(&full) {
                Ok(js) => {
                    if let Err(e) = fs::write(&out, js) {
                        eprintln!("Error writing {}: {}", out.display(), e);
                        return ExitCode::FAILURE;
                    }
                    println!(
                        "\nWrote deterministic CI report -> {} (SHA-256: {})",
                        out.display(),
                        &report_sha256[..16]
                    );
                }
                Err(e) => {
                    eprintln!("Serialization error: {}", e);
                    return ExitCode::FAILURE;
                }
            }

            if all_pass {
                ExitCode::SUCCESS
            } else {
                ExitCode::FAILURE
            }
        }

        Commands::ClusterRun {
            hosts,
            repo,
            remote_dir,
            out,
        } => match run_cluster_shards(&hosts, &repo, &remote_dir) {
            Ok(rep) => {
                println!("\n=== DGX-CI CLUSTER RUN ({:?}) ===", rep.hosts);
                for s in &rep.shards {
                    println!(
                        "\n[{}] arch={} rustc=\"{}\" shard={}/{} elapsed={:.2}s geo_rc={} phys_rc={}",
                        s.host, s.arch, s.rustc_version, s.shard_index + 1, s.shard_total,
                        s.elapsed_s, s.geometry_exit_code, s.physics_exit_code
                    );
                    println!("{}", s.geometry_stdout_summary);
                    println!("{}", s.physics_stdout_summary);
                }
                if let Some(out_path) = out {
                    if let Ok(js) = serde_json::to_string_pretty(&rep) {
                        let _ = fs::write(&out_path, js);
                    }
                }
                if rep.all_shards_passed {
                    ExitCode::SUCCESS
                } else {
                    ExitCode::FAILURE
                }
            }
            Err(e) => {
                eprintln!("CLUSTER ERROR: {}", e);
                ExitCode::FAILURE
            }
        },
    }
}

#[cfg(test)]
mod tests {
    use dgx_ci::fluid_thermal::{run_water_continuity_bfs, CellKind, IntakeSide, VoxelGrid};
    use dgx_ci::slicer_ci::{audit_slicer_zero_support, SlicerConfig};
    use dgx_ci::stl::{make_box_triangles, make_sphere_triangles, StlMesh};

    #[test]
    fn test_synthetic_cube_passes_strict_zero_support() {
        let tris = make_box_triangles(-10.0, 10.0, -10.0, 10.0, 0.0, 20.0);
        let mesh = StlMesh::from_triangles("cube.stl".into(), tris);
        assert!(mesh.watertight, "Synthetic cube must be watertight");
        assert!((mesh.volume_mm3 - 8000.0).abs() < 1e-6);

        let rep = audit_slicer_zero_support(&mesh, &SlicerConfig::default());
        assert_eq!(rep.floating_island_count, 0);
        assert_eq!(rep.cantilever_layer_count, 0);
        assert_eq!(rep.face_histogram.overhang_gt48_cm2, 0.0);
        assert!(rep.zero_support_pass, "Synthetic cube must pass zero-support CI");
    }

    #[test]
    fn test_floating_sphere_fails_with_islands_gt_zero() {
        let mut tris = make_box_triangles(-12.0, 12.0, -12.0, 12.0, 0.0, 4.0);
        // Floating sphere suspended at Z = 16 mm (radius 5 mm -> starts at Z = 11 mm in thin air!)
        tris.extend(make_sphere_triangles([2.0, -1.0, 16.0], 5.0, 16, 24));
        let mesh = StlMesh::from_triangles("floating_sphere.stl".into(), tris);
        assert!(mesh.watertight);

        let rep = audit_slicer_zero_support(&mesh, &SlicerConfig::default());
        assert!(
            rep.floating_island_count > 0,
            "Floating sphere MUST trigger floating_island_count > 0"
        );
        assert!(!rep.zero_support_pass);
        let isl = &rep.floating_islands[0];
        assert!(
            (isl.z_mm - 11.2).abs() < 1.0,
            "Floating island Z expected ~11.2 mm, got {}",
            isl.z_mm
        );
        assert!((isl.x_mm - 2.0).abs() < 1.0);
        assert!((isl.y_mm - (-1.0)).abs() < 1.0);
    }

    #[test]
    fn test_flat_horizontal_bridge_fails_cantilever_check() {
        // Two vertical pillars at X=[-15,-10] and X=[10,15], height 16 mm,
        // spanned by a flat horizontal 20 mm bridge slab at Z=[12,16]
        let mut tris = Vec::new();
        tris.extend(make_box_triangles(-15.0, -10.0, -6.0, 6.0, 0.0, 12.0));
        tris.extend(make_box_triangles(10.0, 15.0, -6.0, 6.0, 0.0, 12.0));
        tris.extend(make_box_triangles(-15.0, 15.0, -6.0, 6.0, 12.0, 16.0));
        let mesh = StlMesh::from_triangles("flat_bridge.stl".into(), tris);

        let rep = audit_slicer_zero_support(&mesh, &SlicerConfig::default());
        assert!(
            rep.cantilever_layer_count > 0,
            "Flat horizontal bridge MUST trigger cantilever_layer_count > 0"
        );
        assert!(!rep.zero_support_pass);
        assert!(rep.max_cantilever_area_mm2 > 100.0);
    }

    #[test]
    fn test_blocked_pipe_fails_water_test_and_open_pipe_passes() {
        let build_pipe = |blocked: bool| -> VoxelGrid {
            let (nx, ny, nz) = (20, 40, 20);
            let mut cells = vec![CellKind::Fluid; nx * ny * nz];
            for z in 0..nz {
                for y in 0..ny {
                    for x in 0..nx {
                        let id = (z * ny + y) * nx + x;
                        // Solid outer pipe wall
                        if x < 2 || x >= nx - 2 || z < 2 || z >= nz - 2 {
                            cells[id] = CellKind::EnclosureSolid;
                        }
                        // Solid blocking baffle halfway down Y if blocked == true
                        if blocked && (y == ny / 2 || y == ny / 2 + 1) {
                            cells[id] = CellKind::EnclosureSolid;
                        }
                    }
                }
            }
            VoxelGrid {
                nx,
                ny,
                nz,
                dx_mm: 2.0,
                cells,
                bay_id: vec![-1; nx * ny * nz],
            }
        };

        let blocked_grid = build_pipe(true);
        let (blocked_rep, _, _, _) = run_water_continuity_bfs(&blocked_grid, IntakeSide::FrontY, 0);
        assert!(
            !blocked_rep.unobstructed_path,
            "Blocked pipe MUST fail water-analog continuity test"
        );
        assert!(!blocked_rep.pass);

        let open_grid = build_pipe(false);
        let (open_rep, _, _, _) = run_water_continuity_bfs(&open_grid, IntakeSide::FrontY, 0);
        assert!(open_rep.unobstructed_path, "Open pipe must pass water test");
        assert!((open_rep.channel_continuity_pct - 100.0).abs() < 1e-6);
        assert!(open_rep.pass);
    }
}
