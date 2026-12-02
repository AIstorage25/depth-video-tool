English | [中文](README.zh-CN.md)

# Depth Video Tool

Turn any video into a grayscale **depth video** — near objects white, far objects black. Composition, frame rate and audio are preserved.

[![GitHub release](https://img.shields.io/github/v/release/AIstorage25/depth-video-tool)](https://github.com/AIstorage25/depth-video-tool/releases)
[![License: MIT](https://img.shields.io/github/license/AIstorage25/depth-video-tool)](LICENSE)
![Platform: Windows](https://img.shields.io/badge/platform-Windows-blue)
![FFmpeg: bundled](https://img.shields.io/badge/ffmpeg-bundled-green)

## Demo

![Demo — original video on the left, depth video on the right](assets/demo-side-by-side.gif)

*Left: original. Right: depth output. Clip: Big Buck Bunny © Blender Foundation, CC BY 3.0.*

Full-quality side-by-side clip: [demo-side-by-side.mp4](assets/demo-side-by-side.mp4)

### Before / after

| Original | Depth |
| --- | --- |
| ![Original frame](assets/demo-original.jpg) | ![Depth frame](assets/demo-depth.jpg) |

## Features

- **One click** — add videos, hit convert, get `*_depth.mp4` next to each source file.
- **True depth** — Depth Anything V2 (small, quantized ONNX) estimates per-pixel depth; near is white, far is black.
- **Stable over time** — optical-flow alignment blends each frame with the previous one, so the depth does not flicker.
- **Nothing lost** — original resolution, frame rate and audio track are kept.
- **No setup** — the Windows EXE (~116 MB) bundles ffmpeg; nothing else to install. The depth model (~27 MB) downloads automatically on first run.

## Quick start (Windows)

1. Download `DepthVideoTool.exe` from [Releases](https://github.com/AIstorage25/depth-video-tool/releases).
2. Double-click it. No installation, no ffmpeg to set up.
3. Add one or more videos (MP4 / MOV / M4V / AVI / MKV), click **开始转换** (Start Conversion), and find `*_depth.mp4` next to each source video.

## Run from source

Requires Python 3.10+.

```bash
git clone https://github.com/AIstorage25/depth-video-tool.git
cd depth-video-tool
pip install -r requirements.txt
python src/depth_video_tool.py
```

Build the Windows EXE yourself:

```bat
scripts\build-exe.bat
```

## How it works

1. Each frame is run through Depth Anything V2 Small (quantized ONNX, CPU) to get a raw depth map.
2. The map is normalized (1.5–99th percentile), lightly blurred, and shaped with a gentle curve so near objects stay white while mid-depth detail survives.
3. Optical flow (Farneback, quarter resolution) warps the previous frame's depth onto the current frame and blends it in (78% new / 22% warped), removing flicker.
4. ffmpeg muxes the depth video with the original audio track (AAC, 192k) and writes `*_depth.mp4` (H.264, CRF 17, faststart).

ffmpeg resolution order: system `ffmpeg` on PATH first, otherwise the copy bundled with the EXE (via `imageio-ffmpeg`).

## Notes

- First run downloads the Depth Anything V2 model (~27 MB) from Hugging Face and caches it next to the program.
- Conversion runs on CPU; a 10-second 720p clip takes a few minutes depending on your machine.
- Demo clip: *Big Buck Bunny* © Blender Foundation, licensed CC BY 3.0.

## License

MIT — see [LICENSE](LICENSE).
