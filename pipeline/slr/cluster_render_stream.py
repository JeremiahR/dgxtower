#!/usr/bin/env python3
"""
PERMANENT LIVE-STREAMING CLUSTER RENDER ORCHESTRATOR
(`dgxtower_repo/pipeline/slr/cluster_render_stream.py`)

Runs sharded Blender Cycles OptiX render jobs across `spark-1..4` and streams
EVERY completed image back into the stable local repo folder (`desktop_stack/media/...`)
within ~2 seconds of each frame finishing — NEVER waiting for the entire batch!

Usage:
  python3 pipeline/slr/cluster_render_stream.py \
    --script pipeline/slr/render_quad_hasselblad_30.py \
    --out-rel desktop_stack/media/interior \
    --glob 'INT_*.jpg' \
    --hosts spark-1,spark-2,spark-3,spark-4 \
    --shards 'INT_11..18;INT_19..26;INT_27..33;INT_34..40' \
    --extra-args '--samples 112 --res 3464x3464 --backend OPTIX'
"""
import argparse
import os
import subprocess
import sys
import threading
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def sync_from_hosts(hosts, out_dir: Path, pattern: str, start_ts: float, stop_evt: threading.Event, interval: float = 2.5):
    """Stream ONLY files created/modified on remote hosts AFTER start_ts so archived/deleted local files NEVER come back!"""
    seen = {}
    marker_epoch = int(start_ts) - 2
    while not stop_evt.is_set():
        for h in hosts:
            # Query remote files matching pattern with mtime >= marker_epoch
            q = f"python3 -c \"import glob,os; print('\\n'.join(os.path.basename(p) for p in glob.glob('{out_dir}/{pattern}') if os.path.getmtime(p) >= {marker_epoch}))\""
            res = subprocess.run(["ssh", "-o", "BatchMode=yes", h, q], capture_output=True, text=True)
            names = [n.strip() for n in res.stdout.splitlines() if n.strip()]
            if not names:
                continue
            cmd = ["rsync", "-az", "--files-from=-", f"{h}:{out_dir}/", f"{out_dir}/"]
            subprocess.run(cmd, input="\n".join(names) + "\n", text=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            for fn in names:
                lp = out_dir / fn
                if lp.exists():
                    mt = lp.stat().st_mtime
                    if fn not in seen or mt > seen[fn] + 0.5:
                        seen[fn] = mt
                        print(f"[STREAMED -> LOCAL] {lp} ({lp.stat().st_size // 1024} KB)", flush=True)
        stop_evt.wait(interval)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--script", required=True, help="Repo-relative Blender Python script")
    ap.add_argument("--out-rel", required=True, help="Repo-relative stable output folder")
    ap.add_argument("--glob", default="*.jpg")
    ap.add_argument("--hosts", default="spark-1,spark-2,spark-3,spark-4")
    ap.add_argument("--shards", required=True, help="Semicolon-separated --plates values per host")
    ap.add_argument("--extra-args", default="--samples 112 --backend OPTIX")
    ap.add_argument("--interval", type=float, default=2.5)
    args = ap.parse_args()

    hosts = [h.strip() for h in args.hosts.split(",") if h.strip()]
    shards = [s.strip() for s in args.shards.split(";")]
    out_dir = REPO / args.out_rel
    out_dir.mkdir(parents=True, exist_ok=True)
    script_abs = REPO / args.script
    start_ts = time.time()

    # 1. Sync script to all hosts
    for h in hosts:
        subprocess.run(["ssh", h, f"mkdir -p {script_abs.parent} {out_dir}"], check=True)
        subprocess.run(["scp", "-q", str(script_abs), f"{h}:{script_abs}"], check=True)

    # 2. Start live local streamer thread (strictly mtime >= start_ts!)
    stop_evt = threading.Event()
    t = threading.Thread(target=sync_from_hosts, args=(hosts, out_dir, args.glob, start_ts, stop_evt, args.interval), daemon=True)
    t.start()

    # 3. Launch Blender across hosts in parallel
    procs = []
    for h, sh in zip(hosts, shards):
        if not sh:
            continue
        remote_cmd = (
            f"/home/jeremiah/bin/blender-gb10 --background --python {script_abs} -- "
            f"--plates {sh} {args.extra_args}"
        )
        procs.append((h, subprocess.Popen(["ssh", h, remote_cmd])))

    rc = 0
    for h, p in procs:
        code = p.wait()
        if code != 0:
            print(f"[ERROR] {h} exited with {code}", file=sys.stderr)
            rc = code

    # 4. Final flush sync (strictly files touched during this run!)
    stop_evt.set()
    t.join(timeout=5.0)
    marker_epoch = int(start_ts) - 2
    for h in hosts:
        q = f"python3 -c \"import glob,os; print('\\n'.join(os.path.basename(p) for p in glob.glob('{out_dir}/{args.glob}') if os.path.getmtime(p) >= {marker_epoch}))\""
        res = subprocess.run(["ssh", "-o", "BatchMode=yes", h, q], capture_output=True, text=True)
        names = [n.strip() for n in res.stdout.splitlines() if n.strip()]
        if names:
            subprocess.run(
                ["rsync", "-az", "--files-from=-", f"{h}:{out_dir}/", f"{out_dir}/"],
                input="\n".join(names) + "\n", text=True,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
    sys.exit(rc)


if __name__ == "__main__":
    main()
