use crate::stl::round2;
use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};
use std::collections::{BTreeMap, BTreeSet, HashMap, HashSet, VecDeque};
use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;
use std::time::{Instant, SystemTime, UNIX_EPOCH};

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum ExecutionKind {
    Local,
    ClusterShard,
    ClusterGpu,
}

impl Default for ExecutionKind {
    fn default() -> Self {
        Self::Local
    }
}

#[derive(Debug, Clone, Serialize, Deserialize, Default)]
pub struct NodeExecution {
    #[serde(default)]
    pub kind: ExecutionKind,
    /// Shard tokens fanned out round-robin across `--hosts` for `cluster_shard`
    #[serde(default)]
    pub shards: Vec<String>,
    /// Relative paths (from workspace root) rsynced to remote hosts before running
    #[serde(default)]
    pub sync_in: Vec<String>,
    /// Relative paths (from workspace root) rsynced back from remote hosts after running
    #[serde(default)]
    pub sync_out: Vec<String>,
    /// Optional command template for cluster shards (supports `{shard}`, `{shards_csv}`, `{shard_index}`, `{shard_total}`, `{host}`, `{remote_dir}`)
    #[serde(default)]
    pub shard_command: Option<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct DagNodeSpec {
    pub id: String,
    pub stage: String,
    pub description: String,
    #[serde(default)]
    pub deps: Vec<String>,
    #[serde(default)]
    pub inputs: Vec<String>,
    #[serde(default)]
    pub outputs: Vec<String>,
    /// Working directory relative to repo root (defaults to ".")
    #[serde(default = "default_cwd")]
    pub cwd: String,
    pub command: String,
    #[serde(default)]
    pub execution: NodeExecution,
}

fn default_cwd() -> String {
    ".".to_string()
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ClusterDefaults {
    #[serde(default)]
    pub default_hosts: Vec<String>,
    #[serde(default = "default_remote_dir")]
    pub remote_dir: String,
}

fn default_remote_dir() -> String {
    "/tmp/dgxtower_dag_cluster".to_string()
}

impl Default for ClusterDefaults {
    fn default() -> Self {
        Self {
            default_hosts: vec![
                "spark-1".into(),
                "spark-2".into(),
                "spark-3".into(),
                "spark-4".into(),
            ],
            remote_dir: default_remote_dir(),
        }
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct HardwareDagManifest {
    pub schema_version: u32,
    pub name: String,
    #[serde(default)]
    pub description: String,
    #[serde(default)]
    pub cluster: ClusterDefaults,
    pub nodes: Vec<DagNodeSpec>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct NodeStateRecord {
    pub input_sha256: String,
    pub output_sha256: String,
    pub last_run_unix_s: u64,
    pub elapsed_s: f64,
    pub execution_host: String,
    pub matched_inputs: usize,
}

#[derive(Debug, Clone, Serialize, Deserialize, Default)]
pub struct DagState {
    pub schema_version: u32,
    pub nodes: BTreeMap<String, NodeStateRecord>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct HostShardAssignment {
    pub host: String,
    pub shards: Vec<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct DagNodePlan {
    pub id: String,
    pub stage: String,
    pub level: usize,
    pub deps: Vec<String>,
    pub execution_kind: ExecutionKind,
    pub input_sha256: String,
    pub cached_sha256: Option<String>,
    pub matched_inputs: usize,
    pub dirty: bool,
    pub reason: String,
    pub host_assignments: Vec<HostShardAssignment>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct DagPlanReport {
    pub dag_name: String,
    pub manifest_path: String,
    pub state_path: String,
    pub target: Option<String>,
    pub hosts: Vec<String>,
    pub total_levels: usize,
    pub total_nodes: usize,
    pub dirty_nodes: usize,
    pub cached_nodes: usize,
    pub levels: Vec<Vec<String>>,
    pub nodes: Vec<DagNodePlan>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct DagNodeExecResult {
    pub id: String,
    pub level: usize,
    pub executed: bool,
    pub dry_run: bool,
    pub execution_mode: String,
    pub elapsed_s: f64,
    pub input_sha256: String,
    pub status: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct DagBuildReport {
    pub dag_name: String,
    pub dry_run: bool,
    pub force: bool,
    pub hosts: Vec<String>,
    pub executed_nodes: usize,
    pub skipped_cached_nodes: usize,
    pub elapsed_s: f64,
    pub all_ok: bool,
    pub results: Vec<DagNodeExecResult>,
}

impl HardwareDagManifest {
    pub fn load(path: &Path) -> Result<Self, String> {
        let raw = fs::read_to_string(path)
            .map_err(|e| format!("Failed to read DAG manifest {}: {}", path.display(), e))?;
        let manifest: Self = serde_json::from_str(&raw)
            .map_err(|e| format!("Failed to parse DAG manifest {}: {}", path.display(), e))?;
        manifest.validate()?;
        Ok(manifest)
    }

    pub fn validate(&self) -> Result<(), String> {
        let mut seen = HashSet::new();
        for n in &self.nodes {
            if !seen.insert(n.id.as_str()) {
                return Err(format!("Duplicate DAG node id '{}'", n.id));
            }
        }
        for n in &self.nodes {
            for dep in &n.deps {
                if !seen.contains(dep.as_str()) {
                    return Err(format!(
                        "DAG node '{}' depends on unknown node '{}'",
                        n.id, dep
                    ));
                }
            }
        }
        // Verify acyclicity by running topological level sort
        let _ = topological_levels(&self.nodes, None)?;
        Ok(())
    }
}

impl DagState {
    pub fn load(path: &Path) -> Self {
        if let Ok(raw) = fs::read_to_string(path) {
            if let Ok(st) = serde_json::from_str::<Self>(&raw) {
                return st;
            }
        }
        Self {
            schema_version: 1,
            nodes: BTreeMap::new(),
        }
    }

    pub fn save(&self, path: &Path) -> Result<(), String> {
        let js = serde_json::to_string_pretty(self)
            .map_err(|e| format!("Failed to serialize DAG state: {}", e))?;
        let tmp = path.with_extension("json.tmp");
        fs::write(&tmp, &js)
            .map_err(|e| format!("Failed to write {}: {}", tmp.display(), e))?;
        fs::rename(&tmp, path)
            .map_err(|e| format!("Failed to commit {}: {}", path.display(), e))?;
        Ok(())
    }
}

/// Deterministic Kahn topological layering: returns parallel waves (`Vec<Vec<String>>`)
/// where every node in wave `k` has all its dependencies strictly in waves `< k`.
/// If `target` is `Some(id)`, restricts the subgraph to `target` and all its transitive ancestors.
pub fn topological_levels(
    nodes: &[DagNodeSpec],
    target: Option<&str>,
) -> Result<Vec<Vec<String>>, String> {
    let by_id: HashMap<&str, &DagNodeSpec> = nodes.iter().map(|n| (n.id.as_str(), n)).collect();
    let order_idx: HashMap<&str, usize> = nodes
        .iter()
        .enumerate()
        .map(|(i, n)| (n.id.as_str(), i))
        .collect();

    // Determine active subset (either all nodes or transitive closure of `target`)
    let mut active: HashSet<&str> = HashSet::new();
    if let Some(t) = target {
        if !by_id.contains_key(t) {
            return Err(format!("Unknown DAG target node '{}'", t));
        }
        let mut stack = vec![t];
        while let Some(cur) = stack.pop() {
            if active.insert(cur) {
                if let Some(spec) = by_id.get(cur) {
                    for d in &spec.deps {
                        stack.push(d.as_str());
                    }
                }
            }
        }
    } else {
        for n in nodes {
            active.insert(n.id.as_str());
        }
    }

    let mut in_deg: HashMap<&str, usize> = HashMap::new();
    let mut children: HashMap<&str, Vec<&str>> = HashMap::new();
    for &id in &active {
        in_deg.insert(id, 0);
        children.insert(id, Vec::new());
    }

    for &id in &active {
        let spec = by_id[id];
        for dep in &spec.deps {
            if active.contains(dep.as_str()) {
                *in_deg.get_mut(id).unwrap() += 1;
                children.get_mut(dep.as_str()).unwrap().push(id);
            }
        }
    }

    let mut ready: Vec<&str> = in_deg
        .iter()
        .filter(|&(_, &deg)| deg == 0)
        .map(|(&id, _)| id)
        .collect();
    ready.sort_by_key(|id| order_idx[id]);

    let mut levels: Vec<Vec<String>> = Vec::new();
    let mut visited = 0usize;

    while !ready.is_empty() {
        let wave: Vec<&str> = std::mem::take(&mut ready);
        let mut next_ready: Vec<&str> = Vec::new();
        for &u in &wave {
            visited += 1;
            for &v in &children[u] {
                let d = in_deg.get_mut(v).unwrap();
                *d -= 1;
                if *d == 0 {
                    next_ready.push(v);
                }
            }
        }
        next_ready.sort_by_key(|id| order_idx[id]);
        levels.push(wave.into_iter().map(|s| s.to_string()).collect());
        ready = next_ready;
    }

    if visited != active.len() {
        return Err(format!(
            "Cycle detected in hardware DAG ({} of {} nodes resolved)",
            visited,
            active.len()
        ));
    }

    Ok(levels)
}

/// Deterministic round-robin assignment of `shards` across `hosts`.
pub fn assign_shards_round_robin(
    shards: &[String],
    hosts: &[String],
) -> Vec<HostShardAssignment> {
    if hosts.is_empty() || shards.is_empty() {
        return Vec::new();
    }
    let mut buckets: Vec<Vec<String>> = vec![Vec::new(); hosts.len()];
    for (idx, shard) in shards.iter().enumerate() {
        buckets[idx % hosts.len()].push(shard.clone());
    }
    hosts
        .iter()
        .zip(buckets)
        .filter(|(_, s)| !s.is_empty())
        .map(|(h, s)| HostShardAssignment {
            host: h.clone(),
            shards: s,
        })
        .collect()
}

/// Simple wildcard matcher supporting `*` and `?` on a single path segment or normalized string.
fn glob_segment_match(pattern: &str, text: &str) -> bool {
    let p: Vec<char> = pattern.chars().collect();
    let t: Vec<char> = text.chars().collect();
    let (mut pi, mut ti) = (0usize, 0usize);
    let (mut star_p, mut star_t) = (None, 0usize);

    while ti < t.len() {
        if pi < p.len() && (p[pi] == '?' || p[pi] == t[ti]) {
            pi += 1;
            ti += 1;
        } else if pi < p.len() && p[pi] == '*' {
            star_p = Some(pi);
            star_t = ti;
            pi += 1;
        } else if let Some(sp) = star_p {
            pi = sp + 1;
            star_t += 1;
            ti = star_t;
        } else {
            return false;
        }
    }
    while pi < p.len() && p[pi] == '*' {
        pi += 1;
    }
    pi == p.len()
}

/// Expand a relative path or glob pattern (`*`, `?`, `**`) rooted at `base_dir` into sorted existing files.
pub fn expand_input_pattern(base_dir: &Path, pattern: &str) -> Vec<PathBuf> {
    let norm = pattern.replace('\\', "/");
    if !norm.contains('*') && !norm.contains('?') {
        let p = base_dir.join(&norm);
        if p.is_file() {
            return vec![p];
        } else if p.is_dir() {
            let mut acc = Vec::new();
            walk_all_files(&p, &mut acc);
            acc.sort();
            return acc;
        }
        return Vec::new();
    }

    // Split off the static non-glob directory prefix
    let parts: Vec<&str> = norm.split('/').collect();
    let mut prefix_end = 0usize;
    while prefix_end < parts.len()
        && !parts[prefix_end].contains('*')
        && !parts[prefix_end].contains('?')
    {
        prefix_end += 1;
    }

    let mut search_root = base_dir.to_path_buf();
    for seg in &parts[..prefix_end] {
        search_root.push(seg);
    }
    if !search_root.exists() {
        return Vec::new();
    }

    let tail_parts = &parts[prefix_end..];
    let recursive = tail_parts.contains(&"**");
    let file_pat = tail_parts.last().copied().unwrap_or("*");

    let mut candidates = Vec::new();
    if recursive {
        walk_all_files(&search_root, &mut candidates);
        candidates.retain(|p| {
            p.file_name()
                .and_then(|s| s.to_str())
                .map(|name| glob_segment_match(file_pat, name))
                .unwrap_or(false)
        });
    } else if tail_parts.len() == 1 {
        if let Ok(rd) = fs::read_dir(&search_root) {
            for e in rd.flatten() {
                let p = e.path();
                if p.is_file() {
                    if let Some(name) = p.file_name().and_then(|s| s.to_str()) {
                        if glob_segment_match(file_pat, name) {
                            candidates.push(p);
                        }
                    }
                }
            }
        }
    } else {
        // Multi-segment pattern without `**`: walk from search_root and match segment-by-segment
        let mut queue: VecDeque<(PathBuf, usize)> = VecDeque::new();
        queue.push_back((search_root, 0));
        while let Some((dir, idx)) = queue.pop_front() {
            let pat = tail_parts[idx];
            if let Ok(rd) = fs::read_dir(&dir) {
                for e in rd.flatten() {
                    let p = e.path();
                    if let Some(name) = p.file_name().and_then(|s| s.to_str()) {
                        if glob_segment_match(pat, name) {
                            if idx + 1 == tail_parts.len() {
                                if p.is_file() {
                                    candidates.push(p);
                                }
                            } else if p.is_dir() {
                                queue.push_back((p, idx + 1));
                            }
                        }
                    }
                }
            }
        }
    }

    candidates.sort();
    candidates.dedup();
    candidates
}

fn walk_all_files(dir: &Path, acc: &mut Vec<PathBuf>) {
    if let Ok(rd) = fs::read_dir(dir) {
        for e in rd.flatten() {
            let p = e.path();
            if p.is_dir() {
                walk_all_files(&p, acc);
            } else if p.is_file() {
                acc.push(p);
            }
        }
    }
}

fn hash_file_bytes(path: &Path) -> Result<String, String> {
    let bytes = fs::read(path)
        .map_err(|e| format!("Failed to hash {}: {}", path.display(), e))?;
    let mut h = Sha256::new();
    h.update(&bytes);
    Ok(format!("{:x}", h.finalize()))
}

/// Compute deterministic content-addressed SHA-256 digest for a DAG node from:
/// - node id, cwd, command, execution kind & shards
/// - every upstream dependency's computed input_sha256
/// - every matched input file's relative path + file content SHA-256 (sorted)
pub fn compute_node_digest(
    repo_root: &Path,
    node: &DagNodeSpec,
    dep_digests: &HashMap<String, String>,
) -> Result<(String, usize), String> {
    let mut h = Sha256::new();
    h.update(b"dgx-dag-v1\n");
    h.update(format!("id:{}\ncwd:{}\ncmd:{}\n", node.id, node.cwd, node.command).as_bytes());
    h.update(format!("exec:{:?}\n", node.execution.kind).as_bytes());
    for s in &node.execution.shards {
        h.update(format!("shard:{}\n", s).as_bytes());
    }
    if let Some(sc) = &node.execution.shard_command {
        h.update(format!("shard_cmd:{}\n", sc).as_bytes());
    }

    // Include upstream dependency digests in deterministic sorted order
    let mut sorted_deps = node.deps.clone();
    sorted_deps.sort();
    for dep in &sorted_deps {
        let dd = dep_digests
            .get(dep)
            .map(|s| s.as_str())
            .unwrap_or("MISSING_DEP");
        h.update(format!("dep:{}={}\n", dep, dd).as_bytes());
    }

    // Expand all declared input files/globs deterministically
    let mut unique_files: BTreeSet<PathBuf> = BTreeSet::new();
    for pat in &node.inputs {
        h.update(format!("pattern:{}\n", pat).as_bytes());
        let expanded = expand_input_pattern(repo_root, pat);
        if expanded.is_empty() {
            h.update(format!("missing_pattern:{}\n", pat).as_bytes());
        } else {
            for f in expanded {
                unique_files.insert(f);
            }
        }
    }

    for f in &unique_files {
        let rel = f
            .strip_prefix(repo_root)
            .unwrap_or(f)
            .to_string_lossy()
            .replace('\\', "/");
        let fhash = hash_file_bytes(f)?;
        h.update(format!("file:{}={}\n", rel, fhash).as_bytes());
    }

    Ok((format!("{:x}", h.finalize()), unique_files.len()))
}

fn compute_outputs_digest(repo_root: &Path, node: &DagNodeSpec) -> (String, bool) {
    if node.outputs.is_empty() {
        return ("none".to_string(), true);
    }
    let mut h = Sha256::new();
    let mut all_present = true;
    for pat in &node.outputs {
        let files = expand_input_pattern(repo_root, pat);
        if files.is_empty() {
            all_present = false;
            h.update(format!("missing_out:{}\n", pat).as_bytes());
        } else {
            for f in files {
                let rel = f
                    .strip_prefix(repo_root)
                    .unwrap_or(&f)
                    .to_string_lossy()
                    .replace('\\', "/");
                if let Ok(fh) = hash_file_bytes(&f) {
                    h.update(format!("out:{}={}\n", rel, fh).as_bytes());
                } else {
                    all_present = false;
                }
            }
        }
    }
    (format!("{:x}", h.finalize()), all_present)
}

/// Resolve effective cluster hosts: explicit `--hosts` > `hardware_spec.json` / manifest defaults (when requested).
pub fn resolve_hosts(
    cli_hosts: Option<&[String]>,
    manifest: &HardwareDagManifest,
    use_default_cluster: bool,
) -> Vec<String> {
    if let Some(h) = cli_hosts {
        return h
            .iter()
            .map(|s| s.trim().to_string())
            .filter(|s| !s.is_empty())
            .collect();
    }
    if use_default_cluster {
        return manifest.cluster.default_hosts.clone();
    }
    Vec::new()
}

/// Build an incremental execution plan (topological waves, SHA-256 digests, dirty detection, and cluster shard assignments).
pub fn plan_dag(
    repo_root: &Path,
    manifest_path: &Path,
    state_path: &Path,
    target: Option<&str>,
    hosts: &[String],
    force: bool,
) -> Result<DagPlanReport, String> {
    let manifest = HardwareDagManifest::load(manifest_path)?;
    let state = DagState::load(state_path);
    let levels = topological_levels(&manifest.nodes, target)?;
    let by_id: HashMap<&str, &DagNodeSpec> =
        manifest.nodes.iter().map(|n| (n.id.as_str(), n)).collect();

    let mut digests: HashMap<String, String> = HashMap::new();
    let mut dirty_map: HashMap<String, bool> = HashMap::new();
    let mut plans: Vec<DagNodePlan> = Vec::new();

    for (lvl_idx, wave) in levels.iter().enumerate() {
        for id in wave {
            let spec = by_id[id.as_str()];
            let (digest, matched_inputs) = compute_node_digest(repo_root, spec, &digests)?;
            digests.insert(id.clone(), digest.clone());

            let cached = state.nodes.get(id);
            let cached_sha = cached.map(|r| r.input_sha256.clone());
            let (_, outputs_exist) = compute_outputs_digest(repo_root, spec);
            let upstream_dirty = spec
                .deps
                .iter()
                .any(|d| *dirty_map.get(d).unwrap_or(&false));

            let (dirty, reason) = if force {
                (true, "forced rebuild (--force)".to_string())
            } else if upstream_dirty {
                (true, "upstream dependency dirty".to_string())
            } else if cached_sha.as_deref() != Some(digest.as_str()) {
                if cached_sha.is_none() {
                    (true, "never built (cache miss)".to_string())
                } else {
                    (true, "input SHA-256 changed".to_string())
                }
            } else if !outputs_exist {
                (true, "declared output artifact missing".to_string())
            } else {
                (false, "up-to-date (SHA-256 cache hit)".to_string())
            };

            dirty_map.insert(id.clone(), dirty);

            let host_assignments = match spec.execution.kind {
                ExecutionKind::ClusterShard => {
                    let effective_hosts = if !hosts.is_empty() {
                        hosts.to_vec()
                    } else {
                        vec!["local".to_string()]
                    };
                    assign_shards_round_robin(&spec.execution.shards, &effective_hosts)
                }
                ExecutionKind::ClusterGpu => {
                    let target_host = hosts
                        .first()
                        .cloned()
                        .unwrap_or_else(|| "local".to_string());
                    vec![HostShardAssignment {
                        host: target_host,
                        shards: vec!["gpu-job".to_string()],
                    }]
                }
                ExecutionKind::Local => vec![HostShardAssignment {
                    host: "local".to_string(),
                    shards: Vec::new(),
                }],
            };

            plans.push(DagNodePlan {
                id: id.clone(),
                stage: spec.stage.clone(),
                level: lvl_idx,
                deps: spec.deps.clone(),
                execution_kind: spec.execution.kind.clone(),
                input_sha256: digest,
                cached_sha256: cached_sha,
                matched_inputs,
                dirty,
                reason,
                host_assignments,
            });
        }
    }

    let total_nodes = plans.len();
    let dirty_nodes = plans.iter().filter(|p| p.dirty).count();

    Ok(DagPlanReport {
        dag_name: manifest.name,
        manifest_path: manifest_path.to_string_lossy().to_string(),
        state_path: state_path.to_string_lossy().to_string(),
        target: target.map(|s| s.to_string()),
        hosts: hosts.to_vec(),
        total_levels: levels.len(),
        total_nodes,
        dirty_nodes,
        cached_nodes: total_nodes - dirty_nodes,
        levels,
        nodes: plans,
    })
}

fn run_local_shell(repo_root: &Path, cwd_rel: &str, command: &str) -> Result<(), String> {
    let cwd = repo_root.join(cwd_rel);
    let out = Command::new("sh")
        .arg("-c")
        .arg(command)
        .current_dir(&cwd)
        .output()
        .map_err(|e| format!("Failed to spawn local command '{}': {}", command, e))?;
    if !out.status.success() {
        return Err(format!(
            "Command '{}' exited with {:?}\nstdout:\n{}\nstderr:\n{}",
            command,
            out.status.code(),
            String::from_utf8_lossy(&out.stdout),
            String::from_utf8_lossy(&out.stderr)
        ));
    }
    Ok(())
}

fn rsync_to_host(repo_root: &Path, host: &str, remote_dir: &str, paths: &[String]) -> Result<(), String> {
    let mkdir_st = Command::new("ssh")
        .args(["-o", "BatchMode=yes", host, &format!("mkdir -p {}", remote_dir)])
        .status()
        .map_err(|e| format!("[{}] ssh mkdir failed: {}", host, e))?;
    if !mkdir_st.success() {
        return Err(format!("[{}] ssh mkdir failed ({:?})", host, mkdir_st.code()));
    }
    let sync_list: Vec<String> = if paths.is_empty() {
        vec![".".to_string()]
    } else {
        paths.to_vec()
    };
    for rel in sync_list {
        let local_p = repo_root.join(&rel);
        if !local_p.exists() {
            continue;
        }
        let mut cmd = Command::new("rsync");
        cmd.args([
            "-az",
            "--relative",
            "--exclude",
            "engine/target/",
            "--exclude",
            ".git/",
        ]);
        cmd.current_dir(repo_root);
        cmd.arg(&rel);
        cmd.arg(format!("{}:{}/", host, remote_dir));
        let st = cmd
            .status()
            .map_err(|e| format!("[{}] rsync in '{}' failed: {}", host, rel, e))?;
        if !st.success() {
            return Err(format!(
                "[{}] rsync in '{}' exited with {:?}",
                host,
                rel,
                st.code()
            ));
        }
    }
    Ok(())
}

fn rsync_from_host(repo_root: &Path, host: &str, remote_dir: &str, paths: &[String]) -> Result<(), String> {
    for rel in paths {
        let remote_src = format!("{}:{}/{}", host, remote_dir, rel);
        let local_dst = repo_root.join(rel);
        if let Some(parent) = local_dst.parent() {
            let _ = fs::create_dir_all(parent);
        }
        let st = Command::new("rsync")
            .args(["-az", &remote_src, &local_dst.to_string_lossy()])
            .status()
            .map_err(|e| format!("[{}] rsync out '{}' failed: {}", host, rel, e))?;
        if !st.success() {
            return Err(format!(
                "[{}] rsync out '{}' exited with {:?}",
                host,
                rel,
                st.code()
            ));
        }
    }
    Ok(())
}

fn execute_single_node(
    repo_root: &Path,
    spec: &DagNodeSpec,
    hosts: &[String],
    remote_dir: &str,
) -> Result<String, String> {
    match spec.execution.kind {
        ExecutionKind::Local => {
            run_local_shell(repo_root, &spec.cwd, &spec.command)?;
            Ok("local".to_string())
        }
        ExecutionKind::ClusterShard => {
            if hosts.is_empty() || spec.execution.shards.is_empty() {
                run_local_shell(repo_root, &spec.cwd, &spec.command)?;
                return Ok("local(fallback)".to_string());
            }
            let assignments = assign_shards_round_robin(&spec.execution.shards, hosts);
            let total_hosts = assignments.len();
            let mut results: Vec<Result<(), String>> = Vec::with_capacity(total_hosts);

            std::thread::scope(|scope| {
                let mut handles = Vec::with_capacity(total_hosts);
                for (host_idx, assign) in assignments.iter().enumerate() {
                    let host = assign.host.clone();
                    let shards = assign.shards.clone();
                    let sync_in = spec.execution.sync_in.clone();
                    let sync_out = spec.execution.sync_out.clone();
                    let tmpl = spec
                        .execution
                        .shard_command
                        .clone()
                        .unwrap_or_else(|| spec.command.clone());
                    let rdir = remote_dir.to_string();
                    let cwd_rel = spec.cwd.clone();

                    handles.push(scope.spawn(move || -> Result<(), String> {
                        rsync_to_host(repo_root, &host, &rdir, &sync_in)?;
                        let shards_csv = shards.join(",");
                        if tmpl.contains("{shard}") {
                            // Execute one command per shard token on this host
                            for sh in &shards {
                                let cmd_str = tmpl
                                    .replace("{shard}", sh)
                                    .replace("{shards_csv}", &shards_csv)
                                    .replace("{shard_index}", &host_idx.to_string())
                                    .replace("{shard_total}", &total_hosts.to_string())
                                    .replace("{host}", &host)
                                    .replace("{remote_dir}", &rdir);
                                let full_remote = format!(
                                    "export PATH=\"$HOME/.cargo/bin:$PATH\"; cd {}/{} && {}",
                                    rdir, cwd_rel, cmd_str
                                );
                                let out = Command::new("ssh")
                                    .args(["-o", "BatchMode=yes", &host, &full_remote])
                                    .output()
                                    .map_err(|e| format!("[{}] ssh shard '{}' failed: {}", host, sh, e))?;
                                if !out.status.success() {
                                    return Err(format!(
                                        "[{}] shard '{}' exited {:?}:\n{}",
                                        host,
                                        sh,
                                        out.status.code(),
                                        String::from_utf8_lossy(&out.stderr)
                                    ));
                                }
                            }
                        } else {
                            let cmd_str = tmpl
                                .replace("{shards_csv}", &shards_csv)
                                .replace("{shard_index}", &host_idx.to_string())
                                .replace("{shard_total}", &total_hosts.to_string())
                                .replace("{host}", &host)
                                .replace("{remote_dir}", &rdir);
                            let full_remote = format!(
                                "export PATH=\"$HOME/.cargo/bin:$PATH\"; cd {}/{} && {}",
                                rdir, cwd_rel, cmd_str
                            );
                            let out = Command::new("ssh")
                                .args(["-o", "BatchMode=yes", &host, &full_remote])
                                .output()
                                .map_err(|e| format!("[{}] ssh shard batch failed: {}", host, e))?;
                            if !out.status.success() {
                                return Err(format!(
                                    "[{}] shard batch exited {:?}:\n{}",
                                    host,
                                    out.status.code(),
                                    String::from_utf8_lossy(&out.stderr)
                                ));
                            }
                        }
                        rsync_from_host(repo_root, &host, &rdir, &sync_out)?;
                        Ok(())
                    }));
                }
                for h in handles {
                    results.push(h.join().map_err(|_| "Cluster shard thread panicked".to_string())?);
                }
                Ok::<(), String>(())
            })?;

            for r in results {
                r?;
            }
            Ok(format!("cluster_shard({})", hosts.join(",")))
        }
        ExecutionKind::ClusterGpu => {
            if hosts.is_empty() {
                run_local_shell(repo_root, &spec.cwd, &spec.command)?;
                return Ok("local(gpu-fallback)".to_string());
            }
            let host = &hosts[0];
            rsync_to_host(repo_root, host, remote_dir, &spec.execution.sync_in)?;
            let full_remote = format!(
                "export PATH=\"$HOME/.cargo/bin:$PATH\"; cd {}/{} && {}",
                remote_dir, spec.cwd, spec.command
            );
            let out = Command::new("ssh")
                .args(["-o", "BatchMode=yes", host, &full_remote])
                .output()
                .map_err(|e| format!("[{}] ssh gpu job failed: {}", host, e))?;
            if !out.status.success() {
                return Err(format!(
                    "[{}] gpu job exited {:?}:\n{}",
                    host,
                    out.status.code(),
                    String::from_utf8_lossy(&out.stderr)
                ));
            }
            rsync_from_host(repo_root, host, remote_dir, &spec.execution.sync_out)?;
            Ok(format!("cluster_gpu({})", host))
        }
    }
}

/// Execute dirty nodes in topological wave order, running independent nodes in the same level in parallel!
pub fn build_dag(
    repo_root: &Path,
    manifest_path: &Path,
    state_path: &Path,
    target: Option<&str>,
    hosts: &[String],
    remote_dir_override: Option<&str>,
    dry_run: bool,
    force: bool,
) -> Result<DagBuildReport, String> {
    let t_total = Instant::now();
    let manifest = HardwareDagManifest::load(manifest_path)?;
    let remote_dir = remote_dir_override.unwrap_or(&manifest.cluster.remote_dir);
    let plan = plan_dag(repo_root, manifest_path, state_path, target, hosts, force)?;
    let by_id: HashMap<&str, &DagNodeSpec> =
        manifest.nodes.iter().map(|n| (n.id.as_str(), n)).collect();
    let plan_by_id: HashMap<&str, &DagNodePlan> =
        plan.nodes.iter().map(|p| (p.id.as_str(), p)).collect();

    let mut state = DagState::load(state_path);
    let mut results: Vec<DagNodeExecResult> = Vec::with_capacity(plan.nodes.len());
    let mut executed_nodes = 0usize;
    let mut skipped_cached_nodes = 0usize;

    for (lvl_idx, wave) in plan.levels.iter().enumerate() {
        let mut dirty_wave: Vec<(&DagNodeSpec, &DagNodePlan)> = Vec::new();
        for id in wave {
            let p = plan_by_id[id.as_str()];
            if !p.dirty {
                skipped_cached_nodes += 1;
                results.push(DagNodeExecResult {
                    id: id.clone(),
                    level: lvl_idx,
                    executed: false,
                    dry_run,
                    execution_mode: format!("{:?}", p.execution_kind).to_lowercase(),
                    elapsed_s: 0.0,
                    input_sha256: p.input_sha256.clone(),
                    status: "CACHED".to_string(),
                });
            } else {
                dirty_wave.push((by_id[id.as_str()], p));
            }
        }

        if dirty_wave.is_empty() {
            continue;
        }

        if dry_run {
            for (_, p) in dirty_wave {
                executed_nodes += 1;
                results.push(DagNodeExecResult {
                    id: p.id.clone(),
                    level: lvl_idx,
                    executed: false,
                    dry_run: true,
                    execution_mode: format!("{:?}", p.execution_kind).to_lowercase(),
                    elapsed_s: 0.0,
                    input_sha256: p.input_sha256.clone(),
                    status: format!("WOULD_RUN ({})", p.reason),
                });
            }
            continue;
        }

        // Execute all dirty nodes in this wave IN PARALLEL via scoped threads!
        let mut wave_outcomes: Vec<Result<(String, String, f64, usize, String), String>> =
            Vec::with_capacity(dirty_wave.len());

        std::thread::scope(|scope| {
            let mut handles = Vec::with_capacity(dirty_wave.len());
            for (spec, p) in &dirty_wave {
                let id = p.id.clone();
                let digest = p.input_sha256.clone();
                let matched = p.matched_inputs;
                handles.push(scope.spawn(move || -> Result<(String, String, f64, usize, String), String> {
                    let t0 = Instant::now();
                    let mode = execute_single_node(repo_root, spec, hosts, remote_dir)?;
                    let dt = round2(t0.elapsed().as_secs_f64());
                    Ok((id, mode, dt, matched, digest))
                }));
            }
            for h in handles {
                wave_outcomes.push(h.join().map_err(|_| "DAG wave worker thread panicked".to_string())?);
            }
            Ok::<(), String>(())
        })?;

        let now_s = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .map(|d| d.as_secs())
            .unwrap_or(0);

        for outcome in wave_outcomes {
            let (id, mode, dt, matched, digest) = outcome?;
            let spec = by_id[id.as_str()];
            let (out_sha, _) = compute_outputs_digest(repo_root, spec);
            state.nodes.insert(
                id.clone(),
                NodeStateRecord {
                    input_sha256: digest.clone(),
                    output_sha256: out_sha,
                    last_run_unix_s: now_s,
                    elapsed_s: dt,
                    execution_host: mode.clone(),
                    matched_inputs: matched,
                },
            );
            executed_nodes += 1;
            results.push(DagNodeExecResult {
                id,
                level: lvl_idx,
                executed: true,
                dry_run: false,
                execution_mode: mode,
                elapsed_s: dt,
                input_sha256: digest,
                status: "OK".to_string(),
            });
        }

        state.save(state_path)?;
    }

    Ok(DagBuildReport {
        dag_name: plan.dag_name,
        dry_run,
        force,
        hosts: hosts.to_vec(),
        executed_nodes,
        skipped_cached_nodes,
        elapsed_s: round2(t_total.elapsed().as_secs_f64()),
        all_ok: true,
        results,
    })
}

/// Export a clean Mermaid `flowchart LR` diagram of the Hardware Build DAG with CACHED/DIRTY & cluster styling.
pub fn export_mermaid_graph(plan: &DagPlanReport) -> String {
    let mut out = String::new();
    out.push_str("flowchart LR\n");
    out.push_str("  classDef cached fill:#143d2b,stroke:#2ea043,color:#e6edf3;\n");
    out.push_str("  classDef dirty fill:#4a2b11,stroke:#d29922,color:#e6edf3;\n");
    out.push_str("  classDef cluster fill:#162d4c,stroke:#58a6ff,color:#e6edf3;\n\n");

    let sanitize = |id: &str| id.replace([':', '-'], "_");

    for p in &plan.nodes {
        let nid = sanitize(&p.id);
        let badge = match p.execution_kind {
            ExecutionKind::Local => "local",
            ExecutionKind::ClusterShard => "cluster_shard",
            ExecutionKind::ClusterGpu => "cluster_gpu",
        };
        let st = if p.dirty { "DIRTY" } else { "CACHED" };
        let short_sha = &p.input_sha256[..8.min(p.input_sha256.len())];
        out.push_str(&format!(
            "  {}[\"{} | {} | {} ({})\"]\n",
            nid, p.id, badge, st, short_sha
        ));
    }
    out.push('\n');
    for p in &plan.nodes {
        let dst = sanitize(&p.id);
        for dep in &p.deps {
            let src = sanitize(dep);
            out.push_str(&format!("  {} --> {}\n", src, dst));
        }
    }
    out.push('\n');
    for p in &plan.nodes {
        let nid = sanitize(&p.id);
        let cls = if !p.dirty {
            "cached"
        } else if p.execution_kind != ExecutionKind::Local {
            "cluster"
        } else {
            "dirty"
        };
        out.push_str(&format!("  class {} {};\n", nid, cls));
    }
    out
}

pub fn print_dag_plan(plan: &DagPlanReport) {
    let hosts_label = if plan.hosts.is_empty() {
        "local-only".to_string()
    } else {
        plan.hosts.join(",")
    };
    println!(
        "\n=== DGX-CI CONTENT-ADDRESSED HARDWARE BUILD DAG PLAN ({}) ===",
        plan.dag_name
    );
    println!(
        "Manifest: {}  |  Hosts: [{}]  |  Waves: {}  |  Dirty: {}/{}  |  Cached: {}/{}",
        plan.manifest_path,
        hosts_label,
        plan.total_levels,
        plan.dirty_nodes,
        plan.total_nodes,
        plan.cached_nodes,
        plan.total_nodes
    );
    println!(
        "{:<5} | {:<18} | {:<13} | {:<10} | {:<6} | {:<28} | {}",
        "Wave", "Node ID", "Exec Mode", "SHA-256", "State", "Reason", "Cluster / Host Plan"
    );
    println!("{}", "-".repeat(126));
    for p in &plan.nodes {
        let mode = match p.execution_kind {
            ExecutionKind::Local => "local",
            ExecutionKind::ClusterShard => "cluster_shard",
            ExecutionKind::ClusterGpu => "cluster_gpu",
        };
        let state_str = if p.dirty { "DIRTY" } else { "CACHED" };
        let short_sha = &p.input_sha256[..10.min(p.input_sha256.len())];
        let assign_str = if p.execution_kind == ExecutionKind::ClusterShard {
            p.host_assignments
                .iter()
                .map(|a| format!("{}: [{}]", a.host, a.shards.join(", ")))
                .collect::<Vec<_>>()
                .join("  ")
        } else if p.execution_kind == ExecutionKind::ClusterGpu {
            p.host_assignments
                .first()
                .map(|a| format!("{} (GPU)", a.host))
                .unwrap_or_else(|| "local".to_string())
        } else {
            "local".to_string()
        };
        println!(
            "L{:<4} | {:<18} | {:<13} | {:<10} | {:<6} | {:<28} | {}",
            p.level, p.id, mode, short_sha, state_str, p.reason, assign_str
        );
    }
    println!();
    for (li, wave) in plan.levels.iter().enumerate() {
        let par_note = if wave.len() > 1 {
            " (parallel wave)"
        } else {
            ""
        };
        println!("  Wave L{}: [{}]{}", li, wave.join(", "), par_note);
    }
}
