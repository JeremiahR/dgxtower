use serde::{Deserialize, Serialize};
use std::path::Path;
use std::process::Command;

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ClusterShardResult {
    pub host: String,
    pub arch: String,
    pub rustc_version: String,
    pub shard_index: usize,
    pub shard_total: usize,
    pub geometry_exit_code: i32,
    pub physics_exit_code: i32,
    pub partners_exit_code: i32,
    pub elapsed_s: f64,
    pub geometry_stdout_summary: String,
    pub physics_stdout_summary: String,
    pub partners_stdout_summary: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ClusterRunReport {
    pub hosts: Vec<String>,
    pub remote_dir: String,
    pub shards: Vec<ClusterShardResult>,
    pub all_shards_passed: bool,
}

/// Dispatch parallel verification shards across remote cluster nodes (e.g. spark-1, spark-4)
/// over SSH, building `dgx-ci --release` natively on each host (`aarch64` / `x86_64`) and
/// verifying identical deterministic results.
pub fn run_cluster_shards(
    hosts: &[String],
    repo_root: &Path,
    remote_dir: &str,
) -> Result<ClusterRunReport, String> {
    if hosts.is_empty() {
        return Err("At least one host is required for cluster-run".to_string());
    }
    let repo_abs = repo_root
        .canonicalize()
        .map_err(|e| format!("Failed to canonicalize repo path: {}", e))?;

    let n_hosts = hosts.len();
    let mut results: Vec<Result<ClusterShardResult, String>> = Vec::with_capacity(n_hosts);

    // Split enclosures across hosts evenly
    let all_enclosures = [
        "1x_solo",
        "1x_solo_92mm",
        "2x_duo_stackable",
        "4x_quad",
        "msa2_switch_head",
        "tower_gb10",
        "tower_msa2",
    ];

    std::thread::scope(|scope| {
        let mut handles = Vec::with_capacity(n_hosts);
        for (idx, host) in hosts.iter().enumerate() {
            let host_s = host.clone();
            let repo_str = repo_abs.to_string_lossy().to_string();
            let remote_s = remote_dir.to_string();
            let enc_shard: Vec<&str> = all_enclosures
                .iter()
                .enumerate()
                .filter(|(i, _)| i % n_hosts == idx)
                .map(|(_, &e)| e)
                .collect();
            let enc_arg = enc_shard.join(",");

            handles.push(scope.spawn(move || -> Result<ClusterShardResult, String> {
                let t0 = std::time::Instant::now();

                // 1. Ensure remote directory exists & rsync engine + STLs (excluding target/ and .git/)
                let mkdir_st = Command::new("ssh")
                    .args(["-o", "BatchMode=yes", &host_s, &format!("mkdir -p {}", remote_s)])
                    .status()
                    .map_err(|e| format!("[{}] ssh mkdir failed: {}", host_s, e))?;
                if !mkdir_st.success() {
                    return Err(format!("[{}] ssh mkdir exited with {:?}", host_s, mkdir_st.code()));
                }

                let rsync_st = Command::new("rsync")
                    .args([
                        "-az",
                        "--delete",
                        "--exclude",
                        "engine/target/",
                        "--exclude",
                        ".git/",
                        "--exclude",
                        "**/media/",
                        &format!("{}/", repo_str),
                        &format!("{}:{}/", host_s, remote_s),
                    ])
                    .status()
                    .map_err(|e| format!("[{}] rsync failed: {}", host_s, e))?;
                if !rsync_st.success() {
                    return Err(format!("[{}] rsync exited with {:?}", host_s, rsync_st.code()));
                }

                // 2. Query host arch & rustc version and build release binary on remote host
                let build_cmd = format!(
                    "export PATH=\"$HOME/.cargo/bin:$PATH\"; uname -m; rustc --version; cd {}/engine && cargo build --release --quiet",
                    remote_s
                );
                let build_out = Command::new("ssh")
                    .args(["-o", "BatchMode=yes", &host_s, &build_cmd])
                    .output()
                    .map_err(|e| format!("[{}] remote cargo build failed: {}", host_s, e))?;
                if !build_out.status.success() {
                    return Err(format!(
                        "[{}] remote cargo build failed:\n{}",
                        host_s,
                        String::from_utf8_lossy(&build_out.stderr)
                    ));
                }
                let build_lines: Vec<String> = String::from_utf8_lossy(&build_out.stdout)
                    .lines()
                    .map(|l| l.trim().to_string())
                    .filter(|l| !l.is_empty())
                    .collect();
                let arch = build_lines.first().cloned().unwrap_or_else(|| "unknown".into());
                let rustc_version = build_lines.get(1).cloned().unwrap_or_else(|| "unknown".into());

                // 3. Run geometry shard
                let geo_cmd = format!(
                    "cd {}/engine && ./target/release/dgx-ci verify-geometry --repo .. --shard-index {} --shard-total {}",
                    remote_s, idx, n_hosts
                );
                let geo_out = Command::new("ssh")
                    .args(["-o", "BatchMode=yes", &host_s, &geo_cmd])
                    .output()
                    .map_err(|e| format!("[{}] remote verify-geometry failed: {}", host_s, e))?;
                let geo_code = geo_out.status.code().unwrap_or(-1);
                let geo_summary = String::from_utf8_lossy(&geo_out.stdout)
                    .lines()
                    .rev()
                    .take(6)
                    .collect::<Vec<_>>()
                    .into_iter()
                    .rev()
                    .collect::<Vec<_>>()
                    .join("\n");

                // 4. Run physics shard (if assigned enclosures)
                let (phys_code, phys_summary) = if !enc_arg.is_empty() {
                    let phys_cmd = format!(
                        "cd {}/engine && ./target/release/dgx-ci verify-physics --repo .. --enclosures {}",
                        remote_s, enc_arg
                    );
                    let phys_out = Command::new("ssh")
                        .args(["-o", "BatchMode=yes", &host_s, &phys_cmd])
                        .output()
                        .map_err(|e| format!("[{}] remote verify-physics failed: {}", host_s, e))?;
                    let code = phys_out.status.code().unwrap_or(-1);
                    let sum = String::from_utf8_lossy(&phys_out.stdout)
                        .lines()
                        .rev()
                        .take(6)
                        .collect::<Vec<_>>()
                        .into_iter()
                        .rev()
                        .collect::<Vec<_>>()
                        .join("\n");
                    (code, sum)
                } else {
                    (0, "No physics enclosures assigned to this shard".to_string())
                };

                // 5. Run partner fit & thermal matrix shard (for GB10 enclosures assigned to this host)
                let gb10_shard: Vec<&str> = enc_shard
                    .iter()
                    .copied()
                    .filter(|&e| e != "tower_msa2" && e != "msa2_switch_head")
                    .collect();
                let (part_code, part_summary) = if !gb10_shard.is_empty() {
                    let part_cmd = format!(
                        "cd {}/engine && ./target/release/dgx-ci verify-partners --repo .. --enclosures {}",
                        remote_s,
                        gb10_shard.join(",")
                    );
                    let part_out = Command::new("ssh")
                        .args(["-o", "BatchMode=yes", &host_s, &part_cmd])
                        .output()
                        .map_err(|e| format!("[{}] remote verify-partners failed: {}", host_s, e))?;
                    let code = part_out.status.code().unwrap_or(-1);
                    let sum = String::from_utf8_lossy(&part_out.stdout)
                        .lines()
                        .rev()
                        .take(4)
                        .collect::<Vec<_>>()
                        .into_iter()
                        .rev()
                        .collect::<Vec<_>>()
                        .join("\n");
                    (code, sum)
                } else {
                    (0, "No GB10 partner enclosures assigned to this shard".to_string())
                };

                Ok(ClusterShardResult {
                    host: host_s,
                    arch,
                    rustc_version,
                    shard_index: idx,
                    shard_total: n_hosts,
                    geometry_exit_code: geo_code,
                    physics_exit_code: phys_code,
                    partners_exit_code: part_code,
                    elapsed_s: ((t0.elapsed().as_secs_f64()) * 100.0).round() / 100.0,
                    geometry_stdout_summary: geo_summary,
                    physics_stdout_summary: phys_summary,
                    partners_stdout_summary: part_summary,
                })
            }));
        }

        for h in handles {
            results.push(
                h.join()
                    .map_err(|_| "Cluster worker thread panicked".to_string())?,
            );
        }
        Ok::<(), String>(())
    })?;

    let mut shards = Vec::with_capacity(n_hosts);
    for r in results {
        shards.push(r?);
    }
    let all_passed = shards.iter().all(|s| {
        s.geometry_exit_code == 0 && s.physics_exit_code == 0 && s.partners_exit_code == 0
    });

    Ok(ClusterRunReport {
        hosts: hosts.to_vec(),
        remote_dir: remote_dir.to_string(),
        shards,
        all_shards_passed: all_passed,
    })
}
