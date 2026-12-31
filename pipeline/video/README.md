# Technical Video & Film Pipeline

Scripts for rendering Cycles OptiX 3D technical flyaround/airflow animations on the NVIDIA GB10 cluster (`spark-1..4`) and assembling mastered H.264 MP4 releases with synchronized audio and technical HUD overlays.

## Scripts

| Script | Purpose |
| :--- | :--- |
| `render_technical_videos.py` | Two-stage (`--stage render` in Blender 5.0.1 Cycles OptiX, `--stage encode` via Pillow HUD + `ffmpeg`) 1080p @ 24 fps technical video pipeline generating `dgx_stack/media/videos/dgx_stack_launch_1080p.mp4` and `dgx_tower/media/videos/dgxtower_launch_1080p.mp4` directly from verified STLs and `ci_report.json`. |
| `04_master_film.py` | Final audio/video mastering stage: synthesizes 48 kHz stereo ambient harmonic underscore ducked under narration, aligns chapter crossfades (`xfade`), and encodes mastered 1080p/4K MP4 (CPU `libx264` or `--nvenc` hardware `h264_nvenc`) plus a 16:9 poster frame. |

## Usage

```bash
# Stage 1 (on GPU cluster with Blender 5.0.1 OptiX):
blender -b -P pipeline/video/render_technical_videos.py -- \
  --stage render --video tower --start 0 --end 960 --samples 24

# Stage 2 (host encode with telemetry HUD):
python3 pipeline/video/render_technical_videos.py --stage encode --video tower

# Chapter + audio mastering:
python3 pipeline/video/04_master_film.py --config config.json
```
