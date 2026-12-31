use clap::{Parser, Subcommand};
use dgx_ci::acoustics::{run_acoustics_audit, AcousticsReport};
use dgx_ci::cluster::run_cluster_shards;
use dgx_ci::dag::{
    build_dag, export_mermaid_graph, plan_dag, print_dag_plan, resolve_hosts, DagState,
    HardwareDagManifest,
};
use dgx_ci::fluid_thermal::{
    default_enclosure_specs, verify_enclosure_physics, EnclosurePhysicsSummary,
};
use dgx_ci::mechanics_ci::{run_mechanics_audit, MechanicsCiReport};
use dgx_ci::partners::{run_partner_matrix, PartnerMatrixReport};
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
    about = "Unified Deterministic Rust Hardware Engineering, Physics, Acoustics & Content-Addressed DAG Framework"
)]
struct Cli {
    #[command(subcommand)]
    command: Commands,
}

#[derive(Subcommand, Debug)]
enum DagSubcommand {
    /// Compute SHA-256 content-addressed DAG waves, dirty vs cached status, and cluster shard assignments
    Plan {
        #[arg(long, default_value = "..")]
        repo: PathBuf,
        #[arg(long, default_value = "hardware_dag.json")]
        manifest: PathBuf,
        #[arg(long, default_value = ".dgx_dag_state.json")]
        state: PathBuf,
        #[arg(long)]
        target: Option<String>,
        /// Comma-separated cluster hosts for cluster_shard / cluster_gpu handoff (e.g. spark-1,spark-2,spark-3,spark-4)
        #[arg(long, value_delimiter = ',')]
        hosts: Option<Vec<String>>,
        /// Use default cluster hosts from hardware_dag.json / hardware_spec.json
        #[arg(long, default_value_t = false)]
        cluster: bool,
        #[arg(long, default_value_t = false)]
        force: bool,
        #[arg(long)]
        out: Option<PathBuf>,
    },
    /// Execute only dirty DAG nodes + downstream dependents in parallel waves (local or cluster SSH/rsync)
    Build {
        #[arg(long, default_value = "..")]
        repo: PathBuf,
        #[arg(long, default_value = "hardware_dag.json")]
        manifest: PathBuf,
        #[arg(long, default_value = ".dgx_dag_state.json")]
        state: PathBuf,
        #[arg(long)]
        target: Option<String>,
        #[arg(long, value_delimiter = ',')]
        hosts: Option<Vec<String>>,
        #[arg(long, default_value_t = false)]
        cluster: bool,
        #[arg(long)]
        remote_dir: Option<String>,
        #[arg(long, default_value_t = false)]
        dry_run: bool,
        #[arg(long, default_value_t = false)]
        force: bool,
        #[arg(long)]
        out: Option<PathBuf>,
    },
    /// Export the Hardware Build DAG as a Mermaid flowchart (colored by CACHED / DIRTY / CLUSTER)
    Graph {
        #[arg(long, default_value = "..")]
        repo: PathBuf,
        #[arg(long, default_value = "hardware_dag.json")]
        manifest: PathBuf,
        #[arg(long, default_value = ".dgx_dag_state.json")]
        state: PathBuf,
        #[arg(long)]
        target: Option<String>,
        #[arg(long)]
        out: Option<PathBuf>,
    },
    /// Show concise cached vs dirty SHA-256 status table for all DAG nodes
    Status {
        #[arg(long, default_value = "..")]
        repo: PathBuf,
        #[arg(long, default_value = "hardware_dag.json")]
        manifest: PathBuf,
        #[arg(long, default_value = ".dgx_dag_state.json")]
        state: PathBuf,
        #[arg(long, value_delimiter = ',')]
        hosts: Option<Vec<String>>,
        #[arg(long, default_value_t = false)]
        cluster: bool,
    },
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
    /// Run deterministic f64 psychoacoustic & fan-noise verification across all 7 enclosures (bare & +40 PPI)
    VerifyAcoustics {
        #[arg(long, default_value = "..")]
        repo: PathBuf,
        #[arg(long)]
        out: Option<PathBuf>,
        /// Optional comma-separated subset of enclosure IDs
        #[arg(long)]
        enclosures: Option<String>,
    },
    /// Verify ALL 9 assemblies (5 Desktop + 4 Tower): joining, occlusion, fit, M4 captive nuts/bolts, NIC slide & wires
    VerifyMechanics {
        #[arg(long, default_value = "..")]
        repo: PathBuf,
        #[arg(long)]
        out: Option<PathBuf>,
    },
    /// Run full Geometry + Mechanics(9/9) + Physics(7/7) + Acoustics(7/7) + OEM Partner Matrix(54/54) CI
    VerifyAll {
        #[arg(long, default_value = "..")]
        repo: PathBuf,
        #[arg(long, default_value = "../ci_report.json")]
        out: PathBuf,
        #[arg(long, default_value = "partner_models.json")]
        partners: PathBuf,
        #[arg(long, default_value_t = 0.20)]
        layer_height: f64,
        #[arg(long, default_value_t = 0.25)]
        xy_res: f64,
        #[arg(long, default_value_t = 2.0)]
        dx: f64,
    },
    /// Verify exact CAD fit (0 colliding triangles) and 3D Water/Air/CHT thermal performance across all GB10 OEM partner models
    VerifyPartners {
        #[arg(long, default_value = "..")]
        repo: PathBuf,
        #[arg(long, default_value = "partner_models.json")]
        partners: PathBuf,
        #[arg(long)]
        out: Option<PathBuf>,
        #[arg(long, default_value_t = 2.0)]
        dx: f64,
        /// Optional comma-separated subset of GB10 enclosure IDs (e.g. 1x_solo,4x_quad,tower_gb10)
        #[arg(long)]
        enclosures: Option<String>,
    },
    /// Content-addressed (SHA-256) incremental Hardware Build DAG with seamless DGX Spark cluster fan-out
    Dag {
        #[command(subcommand)]
        action: DagSubcommand,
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
    mechanics: MechanicsCiReport,
    physics: PhysicsReport,
    acoustics: AcousticsReport,
    partner_matrix: PartnerMatrixReport,
}

fn resolve_repo_file(repo: &Path, p: &Path) -> PathBuf {
    if p.is_absolute() {
        p.to_path_buf()
    } else {
        repo.join(p)
    }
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
    let tow_pass = stls
        .iter()
        .filter(|e| e.group == "tower" && e.pass)
        .count();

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
        let wanted: Vec<&str> = filter
            .split(',')
            .map(|s| s.trim())
            .filter(|s| !s.is_empty())
            .collect();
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

fn print_acoustics_table(rep: &AcousticsReport) {
    println!(
        "\n=== DGX-CI PSYCHOACOUSTIC & FAN-NOISE AUDIT (Gate: <= {:.1} dBA bare, <= {:.1} dBA +40 PPI @ 1.0 m) ===",
        rep.max_bare_1m_limit_dba, rep.max_40ppi_1m_limit_dba
    );
    println!(
        "{:<18} | {:>4} | {:>5} | {:>6} | {:>6} | {:>7} | {:>7} | {:>7} | {:>7} | {}",
        "Enclosure",
        "Fans",
        "PWM%",
        "RPM",
        "BPF Hz",
        "1m Bare",
        "1m+40P",
        "0.5mBr",
        "Δ40PPI",
        "Status"
    );
    println!("{}", "-".repeat(108));
    for e in &rep.enclosures {
        let status = if e.pass {
            "PASS".to_string()
        } else {
            format!("FAIL: {}", e.failure_reasons.join("; "))
        };
        println!(
            "{:<18} | {:>4} | {:>4.0}% | {:>6.0} | {:>6.1} | {:>7.2} | {:>7.2} | {:>7.2} | {:>+7.2} | {}",
            e.enclosure_id,
            e.fan_count,
            e.pwm_pct,
            e.rpm_operating,
            e.bpf_hz,
            e.spl_bare_1m_dba,
            e.spl_40ppi_clean_1m_dba,
            e.spl_bare_0_5m_dba,
            e.foam_40ppi_net_delta_dba,
            status
        );
    }
    println!(
        "\nAcoustics Summary ({:.2}s): {}/{} PASS  |  12U 10-Fan Cluster @ 1.0 m: {:.2} dBA bare / {:.2} dBA +40 PPI",
        rep.elapsed_s,
        rep.passed_enclosures,
        rep.total_enclosures,
        rep.tower_10fan_cluster_bare_1m_dba,
        rep.tower_10fan_cluster_40ppi_1m_dba
    );
}

fn print_partner_table(rep: &PartnerMatrixReport) {
    println!(
        "\n=== DGX-CI GB10 OEM PARTNER FIT & THERMAL MATRIX ({} models x {} enclosures = {} cases, dx = {:.1} mm) ===",
        rep.partner_models_count, rep.enclosures_count, rep.total_combinations, rep.grid_dx_mm
    );
    println!(
        "{:<18} | {:<26} | {:<13} | {:>5} | {:>5} | {:>5} | {:>4} | {:>6} | {:>7} | {:>7} | {}",
        "Enclosure",
        "Partner Model",
        "W×D×H (mm)",
        "ΔX",
        "ΔY",
        "ΔZ",
        "Hit",
        "CFM",
        "Tdie°C",
        "+40PPI",
        "Status"
    );
    println!("{}", "-".repeat(134));
    for e in &rep.entries {
        let dim_s = format!("{:.0}x{:.0}x{:.1}", e.dims_mm[0], e.dims_mm[1], e.dims_mm[2]);
        let short_p: String = e.partner_name.chars().take(26).collect();
        let status = if e.pass {
            "PASS".to_string()
        } else if !e.fit.fit_pass {
            format!("FIT FAIL: {}", e.fit.failure_reasons.join("; "))
        } else {
            "THERMAL FAIL".to_string()
        };
        println!(
            "{:<18} | {:<26} | {:<13} | {:>5.1} | {:>5.1} | {:>5.1} | {:>4} | {:>6.1} | {:>7.2} | {:>7.2} | {}",
            e.enclosure_id,
            short_p,
            dim_s,
            e.fit.min_width_clearance_mm,
            e.fit.min_depth_clearance_mm,
            e.fit.min_height_clearance_mm,
            e.fit.body_colliding_triangles,
            e.airflow_test.intake_cfm,
            e.thermal_test.peak_die_c,
            e.thermal_test.peak_die_40ppi_clean_c,
            status
        );
    }
    println!(
        "\nPartner Matrix Summary ({:.2}s, {} unique 3D CHT solves): {}/{} PASS  (registry: {}, SHA-256: {})",
        rep.elapsed_s,
        rep.unique_physics_solves,
        rep.passed_combinations,
        rep.total_combinations,
        rep.registry_file,
        &rep.registry_sha256[..16]
    );
}

fn print_mechanics_table(rep: &MechanicsCiReport) {
    println!(
        "\n=== DGX-CI MECHANICS, JOINING, OCCLUSION, M4 FASTENERS & WIRE-FLOW AUDIT ({} Assemblies) ===",
        rep.total_modules
    );
    println!(
        "{:<22} | {:<7} | {:>5} | {:>5} | {:>9} | {:>9} | {:>6} | {:>7} | {:>7} | {:>8} | {:>8} | {}",
        "Assembly",
        "Group",
        "Join",
        "HWHit",
        "M4 Nuts",
        "M4 Bolts",
        "Stack",
        "DropIn",
        "PWMmm²",
        "Corridor",
        "Splines",
        "Status"
    );
    println!("{}", "-".repeat(146));
    for m in &rep.modules {
        let cor_ok = m.corridors.iter().filter(|c| c.pass).count();
        let cor_tot = m.corridors.len();
        let spl_ok = m.routed_cables.iter().filter(|c| c.pass).count();
        let spl_tot = m.routed_cables.len();
        let join_ok = m.joining_checks.iter().filter(|j| j.pass).count();
        let join_tot = m.joining_checks.len();
        let join_s = if join_tot > 0 {
            format!("{}/{}", join_ok, join_tot)
        } else {
            "-".to_string()
        };
        let nuts_s = if m.m4_nuts_checked > 0 {
            format!("{}/{}", m.m4_nuts_checked - m.m4_nut_collisions.min(m.m4_nuts_checked), m.m4_nuts_checked)
        } else {
            "-".to_string()
        };
        let bolts_s = if m.m4_bolts_checked > 0 {
            format!("{}/{}", m.m4_bolts_checked - m.m4_bolt_collisions.min(m.m4_bolts_checked), m.m4_bolts_checked)
        } else {
            "-".to_string()
        };
        let stack_s = match m.stacking_interlock_pass {
            Some(true) => "LOCK",
            Some(false) => "FAIL",
            None => "EIA",
        };
        let drop_s = match m.rigid_dropin_zero_flex_ok {
            Some(true) => "0-FLEX",
            Some(false) => "FAIL",
            None => "BOLTED",
        };
        let pwm_s = match (m.pwm_groove_open_area_mm2, m.pwm_cable_spec_ok) {
            (Some(a), Some(true)) => format!("{:.1}", a),
            (Some(a), Some(false)) => format!("!{:.1}", a),
            _ => "-".to_string(),
        };
        let status = if m.pass {
            "PASS".to_string()
        } else {
            format!("FAIL: {}", m.failure_reasons.join("; "))
        };
        println!(
            "{:<22} | {:<7} | {:>5} | {:>5} | {:>9} | {:>9} | {:>6} | {:>7} | {:>7} | {:>4}/{:<3} | {:>3}/{:<4} | {}",
            m.module_id,
            if m.assembly_group == "desktop_stack" { "desktop" } else { "tower" },
            join_s,
            m.seated_hardware_collisions,
            nuts_s,
            bolts_s,
            stack_s,
            drop_s,
            pwm_s,
            cor_ok,
            cor_tot,
            spl_ok,
            spl_tot,
            status
        );
    }
    println!(
        "\nMechanics & Fasteners Summary ({:.2}s): {}/{} PASS  (desktop: {}/{}, tower: {}/{}, M4 nuts: {}/{} anti-rot occluded, M4/EIA bolts: {} ISO std+engaged, 3D cable splines: {})",
        rep.elapsed_s,
        rep.passed_modules,
        rep.total_modules,
        rep.desktop_passed,
        rep.desktop_total,
        rep.tower_passed,
        rep.tower_total,
        rep.total_m4_nuts_anti_rotation_occluded,
        rep.total_m4_nuts_verified,
        rep.total_m4_bolts_verified,
        rep.total_routed_cables_verified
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

        Commands::VerifyAcoustics {
            repo,
            out,
            enclosures,
        } => {
            // Pull live P-Q operating points from ci_artifacts/physics_report.json (or ci_report.json fallback)
            let cached_phys: Option<Vec<EnclosurePhysicsSummary>> =
                fs::read_to_string(repo.join("ci_artifacts/physics_report.json"))
                    .ok()
                    .and_then(|s| serde_json::from_str::<serde_json::Value>(&s).ok())
                    .and_then(|v| serde_json::from_value(v.get("enclosures")?.clone()).ok())
                    .or_else(|| {
                        fs::read_to_string(repo.join("ci_report.json"))
                            .ok()
                            .and_then(|s| serde_json::from_str::<serde_json::Value>(&s).ok())
                            .and_then(|v| {
                                serde_json::from_value(v.get("physics")?.get("enclosures")?.clone())
                                    .ok()
                            })
                    });

            match run_acoustics_audit(cached_phys.as_deref(), enclosures.as_deref()) {
                Ok(rep) => {
                    print_acoustics_table(&rep);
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
                    eprintln!("ERROR (acoustics): {}", e);
                    ExitCode::FAILURE
                }
            }
        }

        Commands::VerifyPartners {
            repo,
            partners,
            out,
            dx,
            enclosures,
        } => match run_partner_matrix(&repo, &partners, dx, enclosures.as_deref()) {
            Ok(rep) => {
                print_partner_table(&rep);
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
                eprintln!("ERROR (partners): {}", e);
                ExitCode::FAILURE
            }
        },

        Commands::VerifyMechanics { repo, out } => match run_mechanics_audit(&repo) {
            Ok(rep) => {
                print_mechanics_table(&rep);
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
                eprintln!("ERROR (mechanics): {}", e);
                ExitCode::FAILURE
            }
        },

        Commands::VerifyAll {
            repo,
            out,
            partners,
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

            let mech = match run_mechanics_audit(&repo) {
                Ok(m) => m,
                Err(e) => {
                    eprintln!("ERROR (mechanics): {}", e);
                    return ExitCode::FAILURE;
                }
            };
            print_mechanics_table(&mech);

            let phys = match run_physics_audit(&repo, dx, None) {
                Ok(p) => p,
                Err(e) => {
                    eprintln!("ERROR (physics): {}", e);
                    return ExitCode::FAILURE;
                }
            };
            print_physics_table(&phys);

            let acou = match run_acoustics_audit(Some(&phys.enclosures), None) {
                Ok(a) => a,
                Err(e) => {
                    eprintln!("ERROR (acoustics): {}", e);
                    return ExitCode::FAILURE;
                }
            };
            print_acoustics_table(&acou);

            let pmat = match run_partner_matrix(&repo, &partners, dx, None) {
                Ok(m) => m,
                Err(e) => {
                    eprintln!("ERROR (partners): {}", e);
                    return ExitCode::FAILURE;
                }
            };
            print_partner_table(&pmat);

            let all_pass =
                geo.all_pass && mech.all_pass && phys.all_pass && acou.all_pass && pmat.all_pass;

            let mut hasher = Sha256::new();
            for s in &geo.stls {
                hasher.update(s.file.as_bytes());
                hasher.update(b":");
                hasher.update(s.sha256.as_bytes());
                hasher.update(b"\n");
            }
            for m in &mech.modules {
                hasher.update(
                    format!(
                        "mech:{}:{}:{}:{}:{}:{}:{}\n",
                        m.module_id,
                        m.seated_body_gate_collisions,
                        m.pullout_left_hook_hits,
                        m.pullout_right_hook_hits,
                        m.rear_plenum_leak_rays,
                        m.m4_nut_collisions,
                        m.m4_bolt_collisions
                    )
                    .as_bytes(),
                );
            }
            for e in &phys.enclosures {
                hasher.update(e.enclosure_id.as_bytes());
                hasher.update(
                    format!(
                        ":{:.2}:{:.2}\n",
                        e.airflow_test.intake_cfm, e.thermal_test.peak_die_c
                    )
                    .as_bytes(),
                );
            }
            for a in &acou.enclosures {
                hasher.update(
                    format!(
                        "acou:{}:{:.2}:{:.2}:{:.1}\n",
                        a.enclosure_id, a.spl_bare_1m_dba, a.spl_40ppi_clean_1m_dba, a.bpf_hz
                    )
                    .as_bytes(),
                );
            }
            hasher.update(b"partners:");
            hasher.update(pmat.registry_sha256.as_bytes());
            hasher.update(b"\n");
            for pe in &pmat.entries {
                hasher.update(
                    format!(
                        "{}:{}:{}:{:.2}:{:.2}\n",
                        pe.enclosure_id,
                        pe.partner_id,
                        pe.fit.body_colliding_triangles,
                        pe.airflow_test.intake_cfm,
                        pe.thermal_test.peak_die_c
                    )
                    .as_bytes(),
                );
            }
            let report_sha256 = format!("{:x}", hasher.finalize());

            let full = FullCiReport {
                engine_version: env!("CARGO_PKG_VERSION").to_string(),
                report_sha256: report_sha256.clone(),
                all_pass,
                geometry: geo,
                mechanics: mech,
                physics: phys,
                acoustics: acou,
                partner_matrix: pmat,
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

        Commands::Dag { action } => match action {
            DagSubcommand::Plan {
                repo,
                manifest,
                state,
                target,
                hosts,
                cluster,
                force,
                out,
            } => {
                let m_path = resolve_repo_file(&repo, &manifest);
                let s_path = resolve_repo_file(&repo, &state);
                let mf = match HardwareDagManifest::load(&m_path) {
                    Ok(m) => m,
                    Err(e) => {
                        eprintln!("DAG ERROR: {}", e);
                        return ExitCode::FAILURE;
                    }
                };
                let eff_hosts = resolve_hosts(hosts.as_deref(), &mf, cluster);
                match plan_dag(&repo, &m_path, &s_path, target.as_deref(), &eff_hosts, force) {
                    Ok(plan) => {
                        print_dag_plan(&plan);
                        if let Some(out_path) = out {
                            if let Ok(js) = serde_json::to_string_pretty(&plan) {
                                let _ = fs::write(&out_path, js);
                            }
                        }
                        ExitCode::SUCCESS
                    }
                    Err(e) => {
                        eprintln!("DAG PLAN ERROR: {}", e);
                        ExitCode::FAILURE
                    }
                }
            }
            DagSubcommand::Build {
                repo,
                manifest,
                state,
                target,
                hosts,
                cluster,
                remote_dir,
                dry_run,
                force,
                out,
            } => {
                let m_path = resolve_repo_file(&repo, &manifest);
                let s_path = resolve_repo_file(&repo, &state);
                let mf = match HardwareDagManifest::load(&m_path) {
                    Ok(m) => m,
                    Err(e) => {
                        eprintln!("DAG ERROR: {}", e);
                        return ExitCode::FAILURE;
                    }
                };
                let eff_hosts = resolve_hosts(hosts.as_deref(), &mf, cluster);
                match build_dag(
                    &repo,
                    &m_path,
                    &s_path,
                    target.as_deref(),
                    &eff_hosts,
                    remote_dir.as_deref(),
                    dry_run,
                    force,
                ) {
                    Ok(rep) => {
                        println!(
                            "\n=== DGX-CI DAG BUILD ({}) | dry_run={} | executed={} | cached={} | elapsed={:.2}s ===",
                            rep.dag_name, rep.dry_run, rep.executed_nodes, rep.skipped_cached_nodes, rep.elapsed_s
                        );
                        for r in &rep.results {
                            println!(
                                "  L{:<2} {:<18} | {:<24} | {:>6.2}s | {} ({})",
                                r.level,
                                r.id,
                                r.execution_mode,
                                r.elapsed_s,
                                r.status,
                                &r.input_sha256[..10]
                            );
                        }
                        if let Some(out_path) = out {
                            if let Ok(js) = serde_json::to_string_pretty(&rep) {
                                let _ = fs::write(&out_path, js);
                            }
                        }
                        if rep.all_ok {
                            ExitCode::SUCCESS
                        } else {
                            ExitCode::FAILURE
                        }
                    }
                    Err(e) => {
                        eprintln!("DAG BUILD ERROR: {}", e);
                        ExitCode::FAILURE
                    }
                }
            }
            DagSubcommand::Graph {
                repo,
                manifest,
                state,
                target,
                out,
            } => {
                let m_path = resolve_repo_file(&repo, &manifest);
                let s_path = resolve_repo_file(&repo, &state);
                match plan_dag(&repo, &m_path, &s_path, target.as_deref(), &[], false) {
                    Ok(plan) => {
                        let mmd = export_mermaid_graph(&plan);
                        println!("{}", mmd);
                        if let Some(out_path) = out {
                            if let Err(e) = fs::write(&out_path, &mmd) {
                                eprintln!("Error writing {}: {}", out_path.display(), e);
                                return ExitCode::FAILURE;
                            }
                        }
                        ExitCode::SUCCESS
                    }
                    Err(e) => {
                        eprintln!("DAG GRAPH ERROR: {}", e);
                        ExitCode::FAILURE
                    }
                }
            }
            DagSubcommand::Status {
                repo,
                manifest,
                state,
                hosts,
                cluster,
            } => {
                let m_path = resolve_repo_file(&repo, &manifest);
                let s_path = resolve_repo_file(&repo, &state);
                let mf = match HardwareDagManifest::load(&m_path) {
                    Ok(m) => m,
                    Err(e) => {
                        eprintln!("DAG ERROR: {}", e);
                        return ExitCode::FAILURE;
                    }
                };
                let eff_hosts = resolve_hosts(hosts.as_deref(), &mf, cluster);
                let st = DagState::load(&s_path);
                match plan_dag(&repo, &m_path, &s_path, None, &eff_hosts, false) {
                    Ok(plan) => {
                        println!(
                            "\n=== DGX-CI DAG STATUS ({}) — {}/{} cached, {}/{} dirty ===",
                            plan.dag_name,
                            plan.cached_nodes,
                            plan.total_nodes,
                            plan.dirty_nodes,
                            plan.total_nodes
                        );
                        println!(
                            "{:<18} | {:<6} | {:<10} | {:<10} | {:>7} | {}",
                            "Node ID", "State", "Cur SHA", "Cached SHA", "Last(s)", "Host / Reason"
                        );
                        println!("{}", "-".repeat(96));
                        for p in &plan.nodes {
                            let rec = st.nodes.get(&p.id);
                            let c_sha = rec
                                .map(|r| r.input_sha256[..10.min(r.input_sha256.len())].to_string())
                                .unwrap_or_else(|| "none".to_string());
                            let last_s = rec.map(|r| format!("{:.2}", r.elapsed_s)).unwrap_or_else(|| "-".to_string());
                            let host_or_reason = if !p.dirty {
                                rec.map(|r| r.execution_host.clone())
                                    .unwrap_or_else(|| "cached".to_string())
                            } else {
                                p.reason.clone()
                            };
                            println!(
                                "{:<18} | {:<6} | {:<10} | {:<10} | {:>7} | {}",
                                p.id,
                                if p.dirty { "DIRTY" } else { "CACHED" },
                                &p.input_sha256[..10],
                                c_sha,
                                last_s,
                                host_or_reason
                            );
                        }
                        ExitCode::SUCCESS
                    }
                    Err(e) => {
                        eprintln!("DAG STATUS ERROR: {}", e);
                        ExitCode::FAILURE
                    }
                }
            }
        },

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
                        "\n[{}] arch={} rustc=\"{}\" shard={}/{} elapsed={:.2}s geo_rc={} phys_rc={} part_rc={}",
                        s.host, s.arch, s.rustc_version, s.shard_index + 1, s.shard_total,
                        s.elapsed_s, s.geometry_exit_code, s.physics_exit_code, s.partners_exit_code
                    );
                    println!("{}", s.geometry_stdout_summary);
                    println!("{}", s.physics_stdout_summary);
                    println!("{}", s.partners_stdout_summary);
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
    use dgx_ci::acoustics::{
        evaluate_acoustics, rpm5_shift_dba, run_acoustics_audit, sum_incoherent_dba,
        FanAcousticInput,
    };
    use dgx_ci::dag::{
        assign_shards_round_robin, build_dag, plan_dag, topological_levels, ClusterDefaults,
        DagNodeSpec, ExecutionKind, HardwareDagManifest, NodeExecution,
    };
    use dgx_ci::fluid_thermal::{run_water_continuity_bfs, CellKind, IntakeSide, VoxelGrid};
    use dgx_ci::mechanics_ci::{
        audit_pwm_aperture_tightness, audit_rigid_dropin_path, check_fastener_collisions,
        check_routed_cable_spline, count_box_hits, count_mesh_intersections_in_roi,
        make_m4_hex_nut_x, run_mechanics_audit,
    };
    use dgx_ci::slicer_ci::{audit_slicer_zero_support, SlicerConfig};
    use dgx_ci::stl::{make_box_triangles, make_sphere_triangles, StlMesh};
    use std::fs;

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
        assert!((isl.z_mm - 11.2).abs() < 1.0);
        assert!((isl.x_mm - 2.0).abs() < 1.0);
        assert!((isl.y_mm - (-1.0)).abs() < 1.0);
    }

    #[test]
    fn test_flat_horizontal_bridge_fails_cantilever_check() {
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

        // Helper: exact watertight rectangular block X=[0..len_x], Y=[-half..+half], Z=[0..2*half]
        // pierced horizontally along X by a 32-segment circular bore of radius `r` centered at (Y=0, Z=half).
        let make_block_with_horiz_bore = |name: &str, len_x: f64, half: f64, r: f64| -> StlMesh {
            let n = 32usize;
            let cz = half;
            let mut ring_y = Vec::with_capacity(n);
            let mut ring_z = Vec::with_capacity(n);
            let mut outer_y = Vec::with_capacity(n);
            let mut outer_z = Vec::with_capacity(n);
            for k in 0..n {
                let ang = 2.0 * std::f64::consts::PI * (k as f64) / (n as f64);
                let ca = ang.cos();
                let sa = ang.sin();
                ring_y.push(r * ca);
                ring_z.push(cz + r * sa);
                let scale = half / ca.abs().max(sa.abs());
                outer_y.push(scale * ca);
                outer_z.push(cz + scale * sa);
            }
            let mut t = Vec::new();
            for k in 0..n {
                let kn = (k + 1) % n;
                // Inner bore cylinder (normals pointing INWARD toward bore axis)
                let i0 = [0.0, ring_y[k], ring_z[k]];
                let i1 = [0.0, ring_y[kn], ring_z[kn]];
                let i2 = [len_x, ring_y[kn], ring_z[kn]];
                let i3 = [len_x, ring_y[k], ring_z[k]];
                t.push([i0, i2, i1]);
                t.push([i0, i3, i2]);
                // Outer square shell (normals pointing OUTWARD)
                let o0 = [0.0, outer_y[k], outer_z[k]];
                let o1 = [0.0, outer_y[kn], outer_z[kn]];
                let o2 = [len_x, outer_y[kn], outer_z[kn]];
                let o3 = [len_x, outer_y[k], outer_z[k]];
                t.push([o0, o1, o2]);
                t.push([o0, o2, o3]);
                // X=0 annulus cap (normal -X)
                t.push([o0, i1, o1]);
                t.push([o0, i0, i1]);
                // X=len_x annulus cap (normal +X)
                t.push([o3, o2, i2]);
                t.push([o3, i2, i3]);
            }
            StlMesh::from_triangles(name.into(), t)
        };

        // Small horizontal circular M4 bolt bore (Ø 4.4 mm, r=2.2 mm) MUST PASS as a self-bridging micro-bore!
        let m4_bore = make_block_with_horiz_bore("m4_bore_4p4mm.stl", 10.0, 7.0, 2.2);
        assert!(m4_bore.watertight, "Synthetic M4 circular bore block must be watertight");
        let rep_m4 = audit_slicer_zero_support(&m4_bore, &SlicerConfig::default());
        assert_eq!(rep_m4.floating_island_count, 0);
        assert_eq!(
            rep_m4.cantilever_layer_count, 0,
            "Ø 4.4 mm circular M4 bolt bore must self-bridge cleanly (got {:?})",
            rep_m4.cantilever_findings
        );
        assert_eq!(
            rep_m4.face_histogram.overhang_gt48_cm2, 0.0,
            "Ø 4.4 mm circular M4 bore crown must be recognized as micro-bore bridge"
        );
        assert!(
            rep_m4.face_histogram.micro_bore_bridge_cm2 > 0.2,
            "Micro-bore bridge area must be recorded"
        );
        assert!(rep_m4.zero_support_pass, "Ø 4.4 mm M4 circular bore must pass zero-support CI");

        // Oversized horizontal circular bore (Ø 9.0 mm, r=4.5 mm) MUST STILL FAIL!
        let big_bore = make_block_with_horiz_bore("big_bore_9mm.stl", 12.0, 9.0, 4.5);
        assert!(big_bore.watertight);
        let rep_big = audit_slicer_zero_support(&big_bore, &SlicerConfig::default());
        assert!(
            !rep_big.zero_support_pass && rep_big.face_histogram.deg_gt_60_cm2 > 0.25,
            "Oversized Ø 9.0 mm horizontal hole MUST still fail zero-support CI (got {:?})",
            rep_big
        );

        // One-sided 2.0 mm open cantilever ledge (NOT two-sided anchored) MUST STILL FAIL!
        let mut cant_tris = make_box_triangles(0.0, 6.0, 0.0, 12.0, 0.0, 10.0);
        cant_tris.extend(make_box_triangles(0.0, 8.2, 0.0, 12.0, 10.0, 14.0));
        let one_sided = StlMesh::from_triangles("one_sided_cantilever.stl".into(), cant_tris);
        let rep_one = audit_slicer_zero_support(&one_sided, &SlicerConfig::default());
        assert!(
            !rep_one.zero_support_pass && rep_one.cantilever_layer_count > 0,
            "One-sided 2.2 mm open cantilever MUST still fail cantilever check"
        );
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
                        if x < 2 || x >= nx - 2 || z < 2 || z >= nz - 2 {
                            cells[id] = CellKind::EnclosureSolid;
                        }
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
        assert!(!blocked_rep.unobstructed_path);
        assert!(!blocked_rep.pass);

        let open_grid = build_pipe(false);
        let (open_rep, _, _, _) = run_water_continuity_bfs(&open_grid, IntakeSide::FrontY, 0);
        assert!(open_rep.unobstructed_path);
        assert!((open_rep.channel_continuity_pct - 100.0).abs() < 1e-6);
        assert!(open_rep.pass);
    }

    #[test]
    fn test_partner_fit_check_passes_valid_and_fails_oversized_models() {
        use dgx_ci::fluid_thermal::HardwareBaySpec;
        use dgx_ci::partners::{audit_partner_fit_on_mesh, PartnerModel};

        let mut tris = Vec::new();
        tris.extend(make_box_triangles(0.0, 163.0, 0.0, 210.0, 0.0, 10.0));
        tris.extend(make_box_triangles(0.0, 163.0, 0.0, 210.0, 65.3, 70.0));
        tris.extend(make_box_triangles(0.0, 5.0, 0.0, 210.0, 10.0, 65.3));
        tris.extend(make_box_triangles(158.0, 163.0, 0.0, 210.0, 10.0, 65.3));
        let mesh = StlMesh::from_triangles("synthetic_bay.stl".into(), tris);

        let bay = HardwareBaySpec {
            label: "Test Bay".to_string(),
            tdp_w: 140.0,
            size_mm: [150.0, 150.0, 50.5],
            foot_height_mm: 0.0,
            center_rel_x: 81.5,
            y_start_mm: 54.0,
            z_start_mm: 10.0,
            bay_ceil_z_mm: 65.3,
            bay_rear_y_mm: 210.0,
            bay_cav_w_mm: 153.0,
            desktop_coords: true,
        };

        let make_partner = |w: f64, d: f64, h: f64| PartnerModel {
            id: "test".into(),
            name: "Test".into(),
            oem: "Test".into(),
            width_mm: w,
            depth_mm: d,
            height_mm: h,
            foot_height_mm: 0.0,
            weight_kg: 1.2,
            soc_tdp_w: 140.0,
            psu_w: 240.0,
            intake_notes: String::new(),
            source_url: String::new(),
        };

        let ok = audit_partner_fit_on_mesh(&mesh, &[bay.clone()], &make_partner(151.0, 151.0, 54.5));
        assert!(ok.fit_pass);
        assert_eq!(ok.body_colliding_triangles, 0);

        let too_wide = audit_partner_fit_on_mesh(&mesh, &[bay.clone()], &make_partner(155.0, 150.0, 50.5));
        assert!(!too_wide.fit_pass);
        assert!(too_wide.body_colliding_triangles > 0);

        let too_tall = audit_partner_fit_on_mesh(&mesh, &[bay], &make_partner(150.0, 150.0, 56.5));
        assert!(!too_tall.fit_pass);
        assert!(too_tall.body_colliding_triangles > 0);
    }

    #[test]
    fn test_acoustics_rpm5_fan_doubling_40ppi_and_fail_gate() {
        // 1. RPM^5 monotonicity: 50% < 75% < 100% PWM
        let s50 = rpm5_shift_dba(50.0, 100.0);
        let s75 = rpm5_shift_dba(75.0, 100.0);
        let s100 = rpm5_shift_dba(100.0, 100.0);
        assert!(s50 < s75 && s75 < s100, "RPM^5 law must be strictly monotonic");
        assert!((s100 - 0.0).abs() < 1e-9);
        assert!((s50 - (50.0 * 0.5_f64.log10())).abs() < 1e-9);

        // 2. Exact +3.0103 dBA incoherent fan-doubling law
        let one = sum_incoherent_dba(&[22.0]);
        let two = sum_incoherent_dba(&[22.0, 22.0]);
        assert!(
            ((two - one) - 3.0103).abs() < 1e-3,
            "Doubling identical incoherent fans must add +3.01 dBA, got {}",
            two - one
        );

        // 3. 40 PPI filter impedance loading vs porous attenuation shift & octave-band energy closure
        let base_inp = FanAcousticInput {
            enclosure_id: "synth_quiet".into(),
            label: "Synthetic Quiet Fan".into(),
            fan_model: "Test 120mm".into(),
            fan_count: 1,
            blade_count: 7,
            rpm_max: 2000.0,
            pwm_pct: 75.0,
            pwm_ref_pct: 100.0,
            spl_ref_single_1m_dba: 24.0,
            p_max_pa: 20.0,
            operating_dp_bare_pa: 4.0,
            filter_40ppi_clean_dp_pa: 3.5,
            filter_40ppi_50dust_dp_pa: 6.0,
            grille_inflow_dba: 1.8,
            duct_insertion_loss_dba: -1.5,
            foam_40ppi_insertion_attenuation_dba: -1.2,
        };
        let r1 = evaluate_acoustics(&base_inp);
        assert!(r1.pass, "Quiet fan must pass acoustic compliance gate");
        assert!(r1.foam_40ppi_impedance_shift_dba > 0.0, "40 PPI filter must raise P-Q impedance");
        assert!(
            r1.spl_40ppi_50dust_1m_dba > r1.spl_40ppi_clean_1m_dba,
            "50%-dust 40 PPI filter must be louder than clean 40 PPI"
        );
        assert!(
            (r1.spectrum_bare_1m.overall_dba - r1.spl_bare_1m_dba).abs() < 0.05,
            "Octave-band A-weighted sum must match overall SPL"
        );
        assert!(
            ((r1.spl_bare_0_5m_dba - r1.spl_bare_1m_dba) - 6.02).abs() < 0.05,
            "0.5 m desk distance must be +6.02 dBA over 1.0 m"
        );

        // Doubling fan count on identical input adds +3.01 dBA
        let mut two_inp = base_inp.clone();
        two_inp.fan_count = 2;
        let r2 = evaluate_acoustics(&two_inp);
        assert!(
            ((r2.spl_bare_1m_dba - r1.spl_bare_1m_dba) - 3.01).abs() < 0.05,
            "2x fan enclosure must be +3.01 dBA over 1x"
        );

        // 4. Loud-fan fail gate (> 28.0 dBA bare MUST fail!)
        let mut loud_inp = base_inp;
        loud_inp.spl_ref_single_1m_dba = 34.0;
        loud_inp.pwm_pct = 100.0;
        let rloud = evaluate_acoustics(&loud_inp);
        assert!(!rloud.pass, "Loud 100% server fan (>28 dBA) MUST fail compliance gate");
        assert!(!rloud.failure_reasons.is_empty());

        // 5. All 8 real enclosures (incl. v2.5 Duo Slim & Duo Top-Cap) pass acoustic compliance gate!
        let full = run_acoustics_audit(None, None).expect("run_acoustics_audit failed");
        assert_eq!(full.total_enclosures, 8);
        assert!(full.all_pass, "All 8 enclosures must pass acoustic gate: {:?}", full);
    }

    #[test]
    fn test_mechanics_ci_desktop_and_tower_9_of_9_and_synthetics() {
        // 1. Synthetic hook pull-out check
        let catch_wall = StlMesh::from_triangles(
            "wall.stl".into(),
            make_box_triangles(2.0, 5.0, 20.5, 25.0, 0.0, 10.0),
        );
        let straight_bar = StlMesh::from_triangles(
            "nobarb.stl".into(),
            make_box_triangles(0.0, 1.8, 15.0, 30.0, 1.0, 9.0),
        );
        let hooked_bar = StlMesh::from_triangles(
            "hook.stl".into(),
            [
                make_box_triangles(0.0, 1.8, 15.0, 30.0, 1.0, 9.0),
                make_box_triangles(1.8, 3.4, 17.0, 20.0, 1.0, 9.0),
            ]
            .concat(),
        );
        assert_eq!(
            count_mesh_intersections_in_roi(&catch_wall, &hooked_bar, [-1.0, 14.0, 0.0], [6.0, 26.0, 10.0]),
            0
        );
        let nobarb_pull = straight_bar.transformed(|p| [p[0], p[1] + 2.2, p[2]]);
        assert_eq!(
            count_mesh_intersections_in_roi(&catch_wall, &nobarb_pull, [-1.0, 14.0, 0.0], [6.0, 26.0, 10.0]),
            0
        );
        let hook_pull = hooked_bar.transformed(|p| [p[0], p[1] + 2.2, p[2]]);
        assert!(
            count_mesh_intersections_in_roi(&catch_wall, &hook_pull, [-1.0, 14.0, 0.0], [6.0, 26.0, 10.0]) > 0
        );

        // 2. Synthetic blocked vertical cable channel MUST be caught
        let blocked_gate = StlMesh::from_triangles(
            "blocked.stl".into(),
            make_box_triangles(60.0, 80.0, 30.0, 44.0, 40.0, 43.0),
        );
        assert!(count_box_hits(&blocked_gate, [64.8, 30.8, 0.0], [75.7, 41.8, 80.0]) > 0);

        // 3. Synthetic M4 hex nut collision fail (both intersecting & completely embedded inside solid plastic!)
        let solid_boss = StlMesh::from_triangles(
            "solid_boss.stl".into(),
            make_box_triangles(25.0, 45.0, 150.0, 180.0, 68.0, 88.0),
        );
        let buried_nut = make_m4_hex_nut_x(35.0, 166.0, 78.5);
        assert!(
            check_fastener_collisions(&[&solid_boss], &buried_nut) > 0,
            "M4 hex nut embedded inside solid boss MUST fail fastener collision test"
        );
        let free_nut = make_m4_hex_nut_x(100.0, 166.0, 78.5);
        assert_eq!(
            check_fastener_collisions(&[&solid_boss], &free_nut),
            0,
            "Clear M4 hex nut in open air must have 0 collisions"
        );

        // 4. Synthetic NIC slide-out blockage fail (protruding ceiling rib blocks MS-A2+NIC sweep at Z=68!)
        let blocked_shroud = StlMesh::from_triangles(
            "blocked_nic.stl".into(),
            make_box_triangles(110.0, 140.0, 180.0, 210.0, 66.0, 72.0),
        );
        assert!(
            count_box_hits(&blocked_shroud, [32.55, 42.55, 19.55], [221.45, 380.0, 69.45]) > 0,
            "Protruding obstacle in MS-A2+NIC slide-out sweep (Z=66..72) MUST fail sweep check"
        );

        // 4b. Synthetic 3D Routed Cable-Spline wall-clipping check (poking through solid wall MUST fail!)
        let solid_wall = StlMesh::from_triangles(
            "wall_clip.stl".into(),
            make_box_triangles(-120.0, -80.0, 24.0, 30.0, 0.0, 80.0),
        );
        let clipping_wire = check_routed_cable_spline(
            "Bad_PWM_Wire",
            2.0,
            &[[-91.0, -10.0, 10.0], [-91.0, 40.0, 10.0]],
            &[&solid_wall],
        );
        assert!(
            !clipping_wire.pass && clipping_wire.colliding_triangles > 0,
            "3D cable spline poking through solid wall MUST fail with wall-clip error"
        );
        let clear_wire = check_routed_cable_spline(
            "Good_PWM_Wire",
            2.0,
            &[[-91.0, -10.0, 95.0], [-91.0, 40.0, 95.0]],
            &[&solid_wall],
        );
        assert!(clear_wire.pass, "Unobstructed 3D cable spline must pass");

        // 4c. Synthetic Standard 4-Pin PWM Groove Tightness & Oversized-Hole Rejection test!
        //     Build a wall Y=[20..30] with (a) sleek 6.2x6.4 mm hole -> PASS, vs (b) giant 14x12 mm dongle hole -> FAIL!
        let make_wall_with_hole = |hx: f64, hz: f64| -> StlMesh {
            let mut tris = Vec::new();
            tris.extend(make_box_triangles(-20.0, -hx, 20.0, 30.0, -20.0, 20.0)); // left
            tris.extend(make_box_triangles(hx, 20.0, 20.0, 30.0, -20.0, 20.0)); // right
            tris.extend(make_box_triangles(-hx, hx, 20.0, 30.0, -20.0, -hz)); // bottom
            tris.extend(make_box_triangles(-hx, hx, 20.0, 30.0, hz, 20.0)); // top
            StlMesh::from_triangles("pwm_wall.stl".into(), tris)
        };
        let sleek_wall = make_wall_with_hole(3.1, 3.2); // 6.2 x 6.4 mm = 39.7 mm²
        let (a_ok, w_ok, h_ok, b_ok) =
            audit_pwm_aperture_tightness(&[&sleek_wall], 0.0, 0.0, 18.0, 32.0, 7.5, 7.5, None);
        assert!(
            b_ok && a_ok > 30.0 && a_ok <= 49.0 && w_ok <= 7.0 && h_ok <= 7.0,
            "Sleek 6.2x6.4 mm PWM groove MUST pass tightness gate (got area={}, {}x{}, bounded={})",
            a_ok, w_ok, h_ok, b_ok
        );
        let giant_hole_wall = make_wall_with_hole(7.0, 6.0); // 14.0 x 12.0 mm = 168 mm² dongle hole!
        let (a_bad, w_bad, h_bad, _) =
            audit_pwm_aperture_tightness(&[&giant_hole_wall], 0.0, 0.0, 18.0, 32.0, 9.0, 9.0, None);
        assert!(
            a_bad > 49.0 || w_bad > 7.0 || h_bad > 7.0,
            "Oversized 14x12 mm dongle hole MUST FAIL tight PWM aperture gate (got area={}, {}x{})",
            a_bad, w_bad, h_bad
        );

        // 4d. Synthetic Zero-Flex Rigid Drop-In vs Bendable Snap-Fit test!
        //     Keyhole catch ledge sits at Y=[20..25], Z=[0..10]; upper slot Y=[20..25], Z=[10..20] is OPEN.
        //     - Rigid drop-in L-hook: inserts horizontally at dz=+5 (Z=[11..15] clears Z=[0..10] catch!),
        //       drops vertically -5 mm at dy=0 so its downward tooth seats at Y=[15..19.5], Z=[6..10] -> 0 insert/drop hits, >0 pull-out lock!
        //     - Bendable snap-fit barb: protrudes at Z=[1..9], X=[2.0..3.5] across the wall -> COLLIDES during rigid insert!
        let keyhole_body = StlMesh::from_triangles(
            "keyhole.stl".into(),
            make_box_triangles(0.0, 4.0, 20.0, 25.0, 0.0, 10.0),
        );
        let rigid_l_hook = StlMesh::from_triangles(
            "rigid_l.stl".into(),
            [
                make_box_triangles(0.5, 3.5, 16.0, 30.0, 10.5, 13.5), // horizontal top stem
                make_box_triangles(0.5, 3.5, 16.0, 19.5, 6.0, 10.5),  // downward catch tooth behind Y=20 ledge!
            ]
            .concat(),
        );
        let (ins_ok, drp_ok) = audit_rigid_dropin_path(
            &keyhole_body,
            &rigid_l_hook,
            5.0,
            [-1.0, 14.0, -1.0],
            [5.0, 55.0, 22.0],
        );
        assert_eq!(ins_ok, 0, "Rigid drop-in L-hook must have 0 horizontal insert collisions");
        assert_eq!(drp_ok, 0, "Rigid drop-in L-hook must have 0 vertical drop collisions");
        let rigid_pull = rigid_l_hook.transformed(|p| [p[0], p[1] + 2.2, p[2]]);
        assert!(
            count_mesh_intersections_in_roi(&keyhole_body, &rigid_pull, [-1.0, 14.0, 0.0], [5.0, 26.0, 14.0]) > 0,
            "Rigid drop-in L-hook must positively lock on +2.2 mm pull-out"
        );
        // Bendable snap-fit barb collides with the catch ledge even at dz=+5 mm!
        let bendy_snap = StlMesh::from_triangles(
            "bendy_snap.stl".into(),
            make_box_triangles(0.5, 3.5, 16.0, 30.0, 1.0, 4.0),
        );
        let (ins_bad, _) = audit_rigid_dropin_path(
            &keyhole_body,
            &bendy_snap,
            5.0,
            [-1.0, 14.0, -1.0],
            [5.0, 55.0, 22.0],
        );
        assert!(
            ins_bad > 0,
            "Bendable snap-fit clip colliding on horizontal insert MUST FAIL zero-flex drop-in test"
        );

        // 4b. Synthetic Standard ISO 4762 M4 Bolt Length + Full-Thread Engagement + Wrenchless Anti-Rotation Nut Occlusion Checks!
        use dgx_ci::mechanics_ci::{
            audit_captive_m4_nut_occlusion, audit_standard_m4_bolt, is_standard_iso_m4_length,
        };
        assert!(is_standard_iso_m4_length(16.0));
        assert!(is_standard_iso_m4_length(20.0));
        assert!(is_standard_iso_m4_length(25.0));
        assert!(is_standard_iso_m4_length(45.0));
        assert!(is_standard_iso_m4_length(50.0));
        assert!(
            !is_standard_iso_m4_length(17.5),
            "Non-standard M4x17.5 bolt MUST be rejected"
        );
        assert!(
            !is_standard_iso_m4_length(43.0),
            "Non-standard M4x43 bolt MUST be rejected"
        );
        // Proper 7.4 mm wide captive M4 slot (Z = [-3.7..+3.7], clamping wall X=[-5.0..-1.8], stop wall Y=[-6.5..-4.35]):
        // 0-deg ISO 4032 M4 nut (7.0 mm AF) fits with 0 hits; 30-deg rotated nut (8.08 mm AC) locks against BOTH Z walls!
        let good_nut_slot = StlMesh::from_triangles(
            "good_nut_slot.stl".into(),
            [
                make_box_triangles(-5.0, 2.5, -6.5, 6.0, 3.7, 7.0),   // top anti-rot wall
                make_box_triangles(-5.0, 2.5, -6.5, 6.0, -7.0, -3.7), // bottom anti-rot wall
                make_box_triangles(-5.0, -1.8, -6.5, 6.0, -3.7, 3.7), // front clamping wall (-X)
                make_box_triangles(-1.8, 2.5, -6.5, -4.35, -3.7, 3.7), // bottom seat stop (-Y)
            ]
            .concat(),
        );
        let (good_hits, good_occ) = audit_captive_m4_nut_occlusion(
            &good_nut_slot,
            0,
            [0.0, 0.0, 0.0],
            [-1.0, 0.0, 0.0],
            [0.0, -1.0, 0.0],
        );
        assert_eq!(good_hits, 0, "ISO 4032 M4 nut must fit cleanly at 0 deg");
        assert!(
            good_occ,
            "Proper 7.4 mm slot must lock M4 nut against 30-deg rotation + axial/stop capture"
        );
        // Oversized 9.0 mm wide slot (Z = [-4.5..+4.5]): nut spins freely at 30 deg -> MUST FAIL occlusion!
        let loose_nut_slot = StlMesh::from_triangles(
            "loose_nut_slot.stl".into(),
            [
                make_box_triangles(-5.0, 2.5, -6.5, 6.0, 4.5, 7.0),
                make_box_triangles(-5.0, 2.5, -6.5, 6.0, -7.0, -4.5),
                make_box_triangles(-5.0, -1.8, -6.5, 6.0, -4.5, 4.5),
                make_box_triangles(-1.8, 2.5, -6.5, -4.35, -4.5, 4.5),
            ]
            .concat(),
        );
        let (loose_hits, loose_occ) = audit_captive_m4_nut_occlusion(
            &loose_nut_slot,
            0,
            [0.0, 0.0, 0.0],
            [-1.0, 0.0, 0.0],
            [0.0, -1.0, 0.0],
        );
        assert_eq!(loose_hits, 0);
        assert!(
            !loose_occ,
            "Oversized 9.0 mm slot where M4 nut can spin MUST FAIL wrenchless anti-rotation check"
        );
        // Under-engaged M4x16 bolt that fails to exit far side of nut by >=0.8 mm MUST FAIL engagement!
        let (std_short, eng_short, _) =
            audit_standard_m4_bolt(&[], 0, -18.0, 1.0, 16.0, 0.0, 0.0, 0.0);
        assert!(std_short);
        assert!(
            !eng_short,
            "Bolt stopping short of nut far face + 0.8 mm MUST FAIL thread engagement check"
        );

        // 5. LIVE 8/8 REPO AUDIT across ALL 4 Desktop Stack + 4 12U Tower assemblies!
        let repo = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).parent().unwrap();
        let rep = run_mechanics_audit(repo).expect("run_mechanics_audit failed");
        assert_eq!(rep.total_modules, 8, "Expected 8 assemblies (4 Desktop + 4 Tower)");
        assert_eq!(rep.desktop_total, 4);
        assert_eq!(rep.tower_total, 4);
        assert_eq!(
            rep.total_m4_nuts_anti_rotation_occluded, rep.total_m4_nuts_verified,
            "Every single captive M4 hex nut across Desktop & Tower must be anti-rotation occluded!"
        );
        assert!(
            rep.total_routed_cables_verified >= 30,
            "Expected >= 30 routed 3D cable splines across all 9 assemblies, got {}",
            rep.total_routed_cables_verified
        );
        assert!(
            rep.all_pass,
            "Live 9/9 repo mechanics/joining/M4/occlusion/wire CI failed: {:?}",
            rep.modules
                .iter()
                .filter(|m| !m.pass)
                .map(|m| (&m.module_id, &m.failure_reasons))
                .collect::<Vec<_>>()
        );
    }

    #[test]
    fn test_dag_level_parallel_clustering_cache_and_dirty_invalidation() {
        // 1. Test level-parallel topological grouping (diamond DAG: spec -> [cad:a, cad:b] -> merge)
        let nodes = vec![
            DagNodeSpec {
                id: "spec".into(),
                stage: "spec".into(),
                description: "Spec".into(),
                deps: vec![],
                inputs: vec!["spec.txt".into()],
                outputs: vec!["out_spec.txt".into()],
                cwd: ".".into(),
                command: "cp spec.txt out_spec.txt".into(),
                execution: NodeExecution::default(),
            },
            DagNodeSpec {
                id: "cad:a".into(),
                stage: "cad".into(),
                description: "CAD A".into(),
                deps: vec!["spec".into()],
                inputs: vec!["a.txt".into()],
                outputs: vec!["out_a.txt".into()],
                cwd: ".".into(),
                command: "cat out_spec.txt a.txt > out_a.txt".into(),
                execution: NodeExecution::default(),
            },
            DagNodeSpec {
                id: "cad:b".into(),
                stage: "cad".into(),
                description: "CAD B".into(),
                deps: vec!["spec".into()],
                inputs: vec!["b.txt".into()],
                outputs: vec!["out_b.txt".into()],
                cwd: ".".into(),
                command: "cat out_spec.txt b.txt > out_b.txt".into(),
                execution: NodeExecution::default(),
            },
            DagNodeSpec {
                id: "slr:tower".into(),
                stage: "slr".into(),
                description: "SLR".into(),
                deps: vec!["cad:a".into(), "cad:b".into()],
                inputs: vec![],
                outputs: vec!["out_final.txt".into()],
                cwd: ".".into(),
                command: "cat out_a.txt out_b.txt > out_final.txt".into(),
                execution: NodeExecution {
                    kind: ExecutionKind::ClusterShard,
                    shards: (1..=8).map(|i| format!("T0{}", i)).collect(),
                    sync_in: vec![],
                    sync_out: vec![],
                    shard_command: None,
                },
            },
        ];

        let levels = topological_levels(&nodes, None).expect("topological_levels failed");
        assert_eq!(levels.len(), 3, "Diamond DAG must have 3 topological waves");
        assert_eq!(levels[0], vec!["spec"]);
        assert_eq!(
            levels[1],
            vec!["cad:a", "cad:b"],
            "Independent nodes cad:a and cad:b MUST be scheduled in the same parallel wave"
        );
        assert_eq!(levels[2], vec!["slr:tower"]);

        // 2. Test round-robin cluster shard assignment across spark-1..4
        let hosts: Vec<String> = ["spark-1", "spark-2", "spark-3", "spark-4"]
            .iter()
            .map(|s| s.to_string())
            .collect();
        let shards: Vec<String> = (1..=8).map(|i| format!("T0{}", i)).collect();
        let assigns = assign_shards_round_robin(&shards, &hosts);
        assert_eq!(assigns.len(), 4);
        assert_eq!(assigns[0].host, "spark-1");
        assert_eq!(assigns[0].shards, vec!["T01", "T05"]);
        assert_eq!(assigns[1].host, "spark-2");
        assert_eq!(assigns[1].shards, vec!["T02", "T06"]);
        assert_eq!(assigns[2].host, "spark-3");
        assert_eq!(assigns[2].shards, vec!["T03", "T07"]);
        assert_eq!(assigns[3].host, "spark-4");
        assert_eq!(assigns[3].shards, vec!["T04", "T08"]);

        // 3. Test real incremental build, 100% cache hit when unchanged, and targeted downstream dirty invalidation!
        let tmp = std::env::temp_dir().join(format!("dgx_dag_test_{}", std::process::id()));
        let _ = fs::remove_dir_all(&tmp);
        fs::create_dir_all(&tmp).unwrap();
        fs::write(tmp.join("spec.txt"), "v1\n").unwrap();
        fs::write(tmp.join("a.txt"), "a1\n").unwrap();
        fs::write(tmp.join("b.txt"), "b1\n").unwrap();

        let manifest = HardwareDagManifest {
            schema_version: 1,
            name: "unit-test-dag".into(),
            description: "temp".into(),
            cluster: ClusterDefaults::default(),
            nodes,
        };
        let mf_path = tmp.join("hardware_dag.json");
        let st_path = tmp.join(".dgx_dag_state.json");
        fs::write(&mf_path, serde_json::to_string_pretty(&manifest).unwrap()).unwrap();

        // First build: all 4 nodes dirty -> all 4 execute locally
        let b1 = build_dag(&tmp, &mf_path, &st_path, None, &[], None, false, false).unwrap();
        assert_eq!(b1.executed_nodes, 4);
        assert_eq!(b1.skipped_cached_nodes, 0);

        // Second plan with no file changes: 0 dirty, 4 cached!
        let p2 = plan_dag(&tmp, &mf_path, &st_path, None, &hosts, false).unwrap();
        assert_eq!(p2.dirty_nodes, 0, "Unchanged workspace must yield 100% SHA-256 cache hits");
        assert_eq!(p2.cached_nodes, 4);
        let slr_plan = p2.nodes.iter().find(|n| n.id == "slr:tower").unwrap();
        assert_eq!(slr_plan.host_assignments.len(), 4);
        assert_eq!(slr_plan.host_assignments[0].shards, vec!["T01", "T05"]);

        // Mutate ONLY `a.txt` -> `spec` and `cad:b` stay CACHED, while `cad:a` and downstream `slr:tower` turn DIRTY!
        fs::write(tmp.join("a.txt"), "a2-mutated\n").unwrap();
        let p3 = plan_dag(&tmp, &mf_path, &st_path, None, &hosts, false).unwrap();
        let is_dirty = |id: &str| p3.nodes.iter().find(|n| n.id == id).unwrap().dirty;
        assert!(!is_dirty("spec"), "Unchanged upstream spec must stay CACHED");
        assert!(!is_dirty("cad:b"), "Unrelated branch cad:b must stay CACHED");
        assert!(is_dirty("cad:a"), "Mutated node cad:a MUST turn DIRTY");
        assert!(is_dirty("slr:tower"), "Downstream dependent slr:tower MUST turn DIRTY");
        assert_eq!(p3.dirty_nodes, 2);
        assert_eq!(p3.cached_nodes, 2);

        let _ = fs::remove_dir_all(&tmp);
    }
}
