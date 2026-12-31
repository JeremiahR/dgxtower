#!/usr/bin/env python3
"""
4-GPU CLUSTER ORCHESTRATOR — DGX STACK & TOWER v2.5 RELEASE FILM (~91s, 1080p 24fps)
(`pipeline/video/run_v25_release_farm.py`)

Features:
  - `--preview`: Renders 2 key frames per new 3D clip across spark-1..4 in ~25s for visual QA.
  - Full run: Shards all 5 new v2.5 3D cinema clips evenly across spark-1..4, stitches lossless
    24fps MP4s, composites all 4 chapters (`03_build_chapters.py`), masters 48kHz stereo Bella+Nova
    + ambient Apple keynote score (`04_master_film.py`), and encodes a crisp GitHub-ready 1080p MP4!
"""

import argparse
import concurrent.futures
import json
import os
import queue
import subprocess
import time

ROOT = "/home/jeremiah/code/msa2frame"
REPO = os.path.join(ROOT, "dgxtower_repo")
PIPE = os.path.join(ROOT, "video_pipeline")
FILM = os.path.join(PIPE, "v25_release_film")
CFG_PATH = os.path.join(REPO, "pipeline", "video", "config_v25_release.json")
CLIPS_DIR = os.path.join(FILM, "clips")
PREVIEW_DIR = os.path.join(FILM, "preview_qa")
SPARKS = ["spark-1", "spark-2", "spark-3", "spark-4"]
FPS = 24

NEW_CLIPS = [
    "v25_04_duo_slim_reveal",
    "v25_05_duo_slim_vert",
    "v25_06_new_flagship_stack",
    "v25_07_solo_spotlight",
    "v25_08_whole_family_panout",
]


def run_ssh(host: str, cmd: str):
    p = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "ServerAliveInterval=30", host, cmd], text=True, capture_output=True)
    if p.returncode != 0:
        raise RuntimeError(f"[{host}] failed (rc={p.returncode}):\n{p.stdout[-1500:]}\n{p.stderr[-1500:]}")
    return p.stdout


def sync_to_sparks():
    print("[v2.5 FARM] Syncing repo scripts & STLs to spark-1..4...", flush=True)
    def _one(h):
        run_ssh(h, f"mkdir -p {REPO}/pipeline/video {REPO}/pipeline/slr {FILM}/frames {FILM}/clips {FILM}/preview_qa")
        subprocess.run(["rsync", "-az", "--delete", f"{REPO}/pipeline/video/", f"{h}:{REPO}/pipeline/video/"], check=True)
        subprocess.run(["rsync", "-az", f"{REPO}/pipeline/slr/", f"{h}:{REPO}/pipeline/slr/"], check=True)
        subprocess.run(["rsync", "-az", f"{REPO}/desktop_stack/stls/", f"{h}:{REPO}/desktop_stack/stls/"], check=True)
        subprocess.run(["rsync", "-az", f"{REPO}/tower/stls/", f"{h}:{REPO}/tower/stls/"], check=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        list(ex.map(_one, SPARKS))
    print("  [SYNC OK] spark-1..4 synchronized.", flush=True)


def get_shot_frame_plan():
    cfg = json.load(open(CFG_PATH))
    vo_m = json.load(open(os.path.join(FILM, "build", "vo_manifest.json")))
    plan = {}
    for ch in cfg["chapters"]:
        cid = ch["id"]
        for sh, dur in zip(ch["shots"], vo_m[cid]["shot_durs"]):
            plan[sh["id"]] = (max(48, int(round(dur * FPS))), dur)
    return plan


def blender_cmd(clip: str, total_f: int, f0: int, f1: int, r_out_dir: str, samples: int, res: str):
    return (
        f"podman run --rm --device nvidia.com/gpu=all "
        f"-e HOME=$HOME -e OPTIX_CACHE_PATH=$HOME/.cache/optix -e CUDA_CACHE_PATH=$HOME/.cache/nv "
        f"-e PYTHONPATH=$HOME/blender-gb10/py_deps "
        f"-v $HOME/blender-gb10/build_linux:/blender:ro -v $HOME:$HOME "
        f"localhost/blender-gb10:5.0.1 -b --python-use-system-env --python-exit-code 1 "
        f"-P {REPO}/pipeline/video/render_v25_release_clips.py -- "
        f"--clip {clip} --total-frames {total_f} --start-frame {f0} --end-frame {f1} "
        f"--out-dir {r_out_dir} --samples {samples} --res {res}"
    )


def run_preview_qa(samples=16):
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    sync_to_sparks()
    # Render 2 representative frames per clip (start/mid & end) fanned across spark-1..4
    jobs = [
        ("v25_04_duo_slim_reveal",     100, 15, 16, "04_a"),
        ("v25_04_duo_slim_reveal",     100, 85, 86, "04_b"),
        ("v25_05_duo_slim_vert",       100, 54, 55, "05_a_locks"),
        ("v25_05_duo_slim_vert",       100, 84, 85, "05_b_chimney"),
        ("v25_06_new_flagship_stack",  100, 14, 15, "06_a_drop"),
        ("v25_06_new_flagship_stack",  100, 95, 96, "06_b_dual"),
        ("v25_07_solo_spotlight",      100, 50, 51, "07_solo"),
        ("v25_08_whole_family_panout", 100, 96, 97, "08_family_end"),
    ]
    q = queue.Queue()
    for j in jobs:
        q.put(j)

    def _worker(h):
        while True:
            try:
                clip, tf, f0, f1, tag = q.get_nowait()
            except queue.Empty:
                break
            rdir = f"{FILM}/preview_qa/{tag}"
            run_ssh(h, f"mkdir -p {rdir} && " + blender_cmd(clip, tf, f0, f1, rdir, samples, "1280x720"))
            subprocess.run(["scp", "-q", f"{h}:{rdir}/f_{f0:04d}.png", os.path.join(PREVIEW_DIR, f"{tag}.png")], check=True)
            print(f"  [PREVIEW OK] {tag}.png on {h}", flush=True)
            q.task_done()

    t0 = time.time()
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        list(ex.map(_worker, SPARKS))
    print(f"[PREVIEW DONE] All {len(jobs)} QA frames rendered in {time.time() - t0:.1f}s -> {PREVIEW_DIR}", flush=True)


def render_sharded_clip(clip: str, total_frames: int, samples: int, chunk_size: int = 20, force: bool = False):
    os.makedirs(CLIPS_DIR, exist_ok=True)
    out_mp4 = os.path.join(CLIPS_DIR, f"{clip}.mp4")
    if not force and os.path.exists(out_mp4) and os.path.getsize(out_mp4) > 200_000:
        print(f"  [SKIP] {clip}.mp4 already rendered.", flush=True)
        return

    t0 = time.time()
    r_fdir = f"{FILM}/frames/{clip}"
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        list(ex.map(lambda h: run_ssh(h, f"rm -rf {r_fdir} && mkdir -p {r_fdir}"), SPARKS))

    q = queue.Queue()
    for f0 in range(0, total_frames, chunk_size):
        q.put((f0, min(total_frames, f0 + chunk_size)))

    def _worker(h):
        while True:
            try:
                f0, f1 = q.get_nowait()
            except queue.Empty:
                break
            run_ssh(h, blender_cmd(clip, total_frames, f0, f1, r_fdir, samples, "1920x1080"))
            q.task_done()

    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        list(ex.map(_worker, SPARKS))

    for h in SPARKS[1:]:
        run_ssh("spark-1", f"rsync -az {h}:{r_fdir}/ {r_fdir}/")
    cnt = int(run_ssh("spark-1", f"ls -1 {r_fdir}/f_*.png | wc -l").strip())
    assert cnt == total_frames, f"{clip}: expected {total_frames} frames, got {cnt}!"
    r_mp4 = f"{FILM}/clips/{clip}.mp4"
    run_ssh("spark-1", (
        f"ffmpeg -y -v error -framerate {FPS} -i {r_fdir}/f_%04d.png "
        f"-c:v libx264 -preset fast -crf 15 -pix_fmt yuv420p -movflags +faststart {r_mp4}"
    ))
    subprocess.run(["scp", "-q", f"spark-1:{r_mp4}", out_mp4], check=True)
    print(f"  [CLIP OK] {clip}.mp4 ({total_frames}f @ {samples} spp) in {time.time() - t0:.1f}s!", flush=True)


def master_film():
    cfg = json.load(open(CFG_PATH))
    raw_out = os.path.join(FILM, "DGX_v2.5_Release_Master_Raw_1080p.mp4")
    final_out = cfg["output_video"]
    os.makedirs(os.path.dirname(final_out), exist_ok=True)

    # Temporarily write master raw output then re-encode cleanly to GitHub-friendly <=35 MB 1080p!
    print("[v2.5 FARM] Compositing 4 chapters with Apple typography & timed callouts...", flush=True)
    subprocess.run([
        "uv", "run", "--with", "pillow", "--with", "numpy", "python3",
        os.path.join(PIPE, "03_build_chapters.py"), "--config", CFG_PATH,
    ], check=True)

    print("[v2.5 FARM] Mastering 48kHz stereo score + Bella+Nova VO + xfade film...", flush=True)
    subprocess.run([
        "uv", "run", "--with", "numpy", "python3",
        os.path.join(PIPE, "04_master_film.py"), "--config", CFG_PATH,
    ], check=True)

    # Optimize final repo MP4 bitrate for crisp GitHub streaming (~25-32 MB for ~91s 1080p!)
    os.replace(final_out, raw_out)
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", raw_out,
        "-c:v", "libx264", "-preset", "slow", "-crf", "20",
        "-maxrate", "2800k", "-bufsize", "5600k", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart",
        final_out,
    ], check=True)
    sz_mb = os.path.getsize(final_out) / (1024 * 1024)
    print(f"[ALL DONE] Mastered v2.5 Release Film -> {final_out} ({sz_mb:.1f} MB)!", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--samples", type=int, default=20)
    ap.add_argument("--only", default=None)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--master-only", action="store_true")
    args = ap.parse_args()

    if args.preview:
        run_preview_qa(samples=16)
        return

    if args.master_only:
        master_film()
        return

    plan = get_shot_frame_plan()
    print("[v2.5 FARM PLAN] Exact 1:1 VO-locked frame counts:", flush=True)
    for k, (nf, dur) in plan.items():
        print(f"  {k:32s} : {nf:4d}f ({dur:5.2f}s)", flush=True)

    sync_to_sparks()
    only_set = set(x.strip() for x in args.only.split(",")) if args.only else None
    for clip in NEW_CLIPS:
        if only_set is not None and clip not in only_set:
            continue
        render_sharded_clip(clip, plan[clip][0], samples=args.samples, chunk_size=20, force=args.force)

    master_film()


if __name__ == "__main__":
    main()
