#!/usr/bin/env python3
"""
STEP 4 — MASTER AUDIO + FILM ASSEMBLY (`video_pipeline/04_master_film.py`)
1. Generates a clean, minimal Apple-Keynote ambient pad score (warm C-major / A-minor harmonic synth)
   in stereo 48kHz WAV, softly ducked under narration at `music_volume_db`.
2. Builds the exact synced narration timeline matching all chapter crossfades.
3. Stitches all chapters with smooth `crossfade_s` xfade transitions + mastered AAC 192k stereo audio
   -> outputs final 1080p (or 4K!) MP4 + crisp 16:9 poster frame!
"""

import argparse
import json
import math
import os
import subprocess
import wave
import numpy as np

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
ROOT = os.path.abspath(os.path.join(REPO, ".."))
PIPE = os.path.join(ROOT, "video_pipeline")
ARGS = None
CFG  = None
BDIR = None
VO_M = None
CH_DIR = None
AUD_DIR = None


def probe_dur(p: str) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", p]
    ).decode().strip()
    return float(out)


def read_wav_stereo(p: str) -> np.ndarray:
    with wave.open(p, "rb") as wf:
        sr = wf.getframerate()
        assert sr == 48000, f"Expected 48kHz, got {sr}"
        n = wf.getnframes()
        raw = np.frombuffer(wf.readframes(n), dtype=np.int16).astype(np.float32) / 32768.0
        ch = wf.getnchannels()
        if ch == 1:
            return np.stack([raw, raw], axis=1)
        return raw.reshape(-1, ch)[:, :2]


def write_wav_stereo(p: str, data: np.ndarray, sr=48000):
    clipped = np.clip(data, -0.98, 0.98)
    pcm = (clipped * 32767.0).astype(np.int16)
    with wave.open(p, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def synth_apple_ambient_pad(total_s: float, sr=48000) -> np.ndarray:
    """Warm, minimal Apple Keynote ambient harmonic pad (pure math, zero copyright issues!)."""
    n = int(round(total_s * sr))
    t = np.arange(n, dtype=np.float32) / float(sr)
    # Slow, hypnotic 4-chord Apple hardware progression (Cadd9 -> Am7 -> Fmaj7 -> G6), 8s per chord
    chords = [
        [130.81, 196.00, 261.63, 293.66, 329.63],  # Cadd9
        [110.00, 164.81, 220.00, 261.63, 329.63],  # Am7
        [ 87.31, 174.61, 220.00, 261.63, 329.63],  # Fmaj7
        [ 98.00, 196.00, 246.94, 293.66, 329.63],  # G6
    ]
    bar_s = 8.0
    out_l = np.zeros(n, dtype=np.float32)
    out_r = np.zeros(n, dtype=np.float32)
    n_bars = int(math.ceil(total_s / bar_s))
    for b in range(n_bars):
        i0 = int(b * bar_s * sr)
        i1 = min(n, int((b + 1) * bar_s * sr))
        if i0 >= n:
            break
        tb = t[i0:i1] - b * bar_s
        dur = (i1 - i0) / float(sr)
        # Smooth Hann-like swell per bar so chords glide seamlessly
        env = np.sin(np.pi * np.clip(tb / max(0.1, dur), 0.0, 1.0)) ** 0.55
        notes = chords[b % len(chords)]
        seg_l = np.zeros(i1 - i0, dtype=np.float32)
        seg_r = np.zeros(i1 - i0, dtype=np.float32)
        for ni, f in enumerate(notes):
            w = 0.22 / (1.0 + 0.22 * ni)
            # Gentle stereo chorus detune (+0.25Hz / -0.25Hz)
            seg_l += w * np.sin(2.0 * np.pi * (f - 0.22) * tb + ni * 0.9)
            seg_r += w * np.sin(2.0 * np.pi * (f + 0.22) * tb + ni * 1.4)
            # Soft warm octave shimmer
            seg_l += 0.04 * w * np.sin(2.0 * np.pi * (f * 2.0) * tb)
            seg_r += 0.04 * w * np.sin(2.0 * np.pi * (f * 2.0) * tb + 0.5)
        # Subtle pulse shimmer (gentle 120bpm muted sine)
        pulse = 0.14 * (0.5 + 0.5 * np.sin(2.0 * np.pi * 0.5 * tb)) * np.sin(2.0 * np.pi * notes[0] * 0.5 * tb)
        out_l[i0:i1] += (seg_l + pulse) * env
        out_r[i0:i1] += (seg_r + pulse) * env

    # Global 2.0s fade-in and 3.5s fade-out
    fi = min(n, int(2.0 * sr))
    fo = min(n, int(3.5 * sr))
    out_l[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)
    out_r[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)
    out_l[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)
    out_r[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)
    return np.stack([out_l, out_r], axis=1)


def master():
    chs = CFG["chapters"]
    xf = float(CFG.get("crossfade_s", 0.45))
    ch_files = [os.path.join(CH_DIR, f"{c['id']}.mp4") for c in chs]
    durs = [probe_dur(p) for p in ch_files]

    # Exact video start timestamps accounting for xfade overlaps
    starts = []
    cur = 0.0
    for idx, d in enumerate(durs):
        starts.append(cur)
        cur += d - (xf if idx < len(durs) - 1 else 0.0)
    total_s = cur
    print(f"[MASTER] {len(chs)} chapters -> total film duration: {total_s:.2f}s ({total_s/60.0:.2f} min)", flush=True)

    # 1. Build mastered audio track (48kHz stereo: narration + subtle ducked Apple ambient bed!)
    sr = 48000
    n_tot = int(round((total_s + 0.25) * sr))
    vo_bus = np.zeros((n_tot, 2), dtype=np.float32)
    vo_mask = np.zeros(n_tot, dtype=np.float32)

    for idx, ch in enumerate(chs):
        cid = ch["id"]
        wdata = read_wav_stereo(VO_M[cid]["wav"])
        # Start narration 0.25s into each chapter so crossfades breathe cleanly
        i0 = int(round((starts[idx] + (0.35 if idx == 0 else 0.22)) * sr))
        i1 = min(n_tot, i0 + len(wdata))
        vo_bus[i0:i1] += wdata[:i1 - i0] * 0.96
        vo_mask[i0:i1] = 1.0

    # Smooth ducking envelope (music swells gently +5dB in chapter breaths, sits at music_volume_db under voice)
    music = synth_apple_ambient_pad((n_tot) / float(sr), sr=sr)
    base_gain = 10.0 ** (float(CFG.get("music_volume_db", -23.0)) / 20.0)
    # Moving-average smooth of vo_mask (0.35s window)
    win = int(0.35 * sr)
    csum = np.cumsum(np.insert(vo_mask, 0, 0.0))
    smooth_vo = (csum[win:] - csum[:-win]) / float(win)
    env_vo = np.pad(smooth_vo, (win // 2, n_tot - len(smooth_vo) - win // 2), mode="edge")
    music_gain = base_gain * (1.85 - 0.85 * env_vo)
    master_aud = vo_bus + music * music_gain[:, None]

    aud_wav = os.path.join(AUD_DIR, "master_mix.wav")
    write_wav_stereo(aud_wav, master_aud, sr=sr)
    print(f"  [AUDIO] Mastered stereo mix -> {aud_wav}", flush=True)

    # 2. Stitch chapters with smooth xfade video filter + mastered AAC 192k stereo!
    out_mp4 = CFG["output_video"]
    out_poster = CFG["output_poster"]
    os.makedirs(os.path.dirname(out_mp4), exist_ok=True)

    cmd = ["ffmpeg", "-y"]
    for p in ch_files:
        cmd += ["-i", p]
    cmd += ["-i", aud_wav]

    # Chain xfade transitions cleanly
    fc = []
    prev = "[0:v]"
    acc_off = durs[0] - xf
    for idx in range(1, len(ch_files)):
        nxt = f"[{idx}:v]"
        lbl = f"[v{idx}]" if idx < len(ch_files) - 1 else "[vout]"
        fc.append(f"{prev}{nxt}xfade=transition=fade:duration={xf:.3f}:offset={acc_off:.3f}{lbl}")
        prev = lbl
        if idx < len(ch_files) - 1:
            acc_off += durs[idx] - xf

    if ARGS.nvenc:
        v_enc = ["-c:v", "h264_nvenc", "-preset", "p6", "-rc", "vbr", "-cq", "15", "-b:v", "38M", "-maxrate", "60M", "-profile:v", "high", "-level", "5.1"]
    else:
        v_enc = ["-c:v", "libx264", "-preset", "medium", "-crf", "15", "-profile:v", "high", "-level", "5.1"]
    cmd += [
        "-filter_complex", ";".join(fc),
        "-map", "[vout]",
        "-map", f"{len(ch_files)}:a",
        *v_enc,
        "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
        "-shortest", "-movflags", "+faststart", out_mp4,
    ]
    subprocess.run(cmd, check=True)
    mb = os.path.getsize(out_mp4) / (1024 * 1024)
    print(f"[DONE] Product Video ({total_s:.1f}s, {mb:.1f} MB) -> {out_mp4}", flush=True)

    if out_poster:
        p_idx = min(3, len(starts) - 1)
        poster_t = starts[p_idx] + durs[p_idx] * 0.55
        subprocess.run(
            ["ffmpeg", "-y", "-ss", f"{poster_t:.2f}", "-i", out_mp4, "-vframes", "1", out_poster],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        print(f"[POSTER] Updated hero poster frame -> {out_poster}", flush=True)


def main():
    global ARGS, CFG, BDIR, VO_M, CH_DIR, AUD_DIR
    ap0 = argparse.ArgumentParser()
    ap0.add_argument("--config", default=os.path.join(PIPE, "config.json"))
    ap0.add_argument("--nvenc", action="store_true", help="Use NVIDIA h264_nvenc hardware encoder on spark cluster")
    ARGS = ap0.parse_args()
    if not os.path.exists(ARGS.config):
        raise SystemExit(f"Master film config not found: {ARGS.config} (pass --config <path>)")
    with open(ARGS.config, "r", encoding="utf-8") as fh:
        CFG = json.load(fh)
    cfg_dir = os.path.dirname(os.path.abspath(ARGS.config))
    BDIR = os.path.join(cfg_dir, CFG.get("build_dir", "build"))
    vo_path = os.path.join(BDIR, "vo_manifest.json")
    if not os.path.exists(vo_path):
        raise SystemExit(f"Narration manifest not found: {vo_path}")
    with open(vo_path, "r", encoding="utf-8") as fh:
        VO_M = json.load(fh)
    CH_DIR = os.path.join(BDIR, "chapters")
    AUD_DIR = os.path.join(BDIR, "audio")
    os.makedirs(AUD_DIR, exist_ok=True)
    master()


if __name__ == "__main__":
    main()
