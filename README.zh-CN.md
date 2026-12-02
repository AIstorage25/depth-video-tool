[English](README.md) | 中文

# Depth Video Tool（深度视频转换工具）

把任意视频转成灰度**深度视频**——近处显示白色，远处显示黑色。保留原构图、帧率和音频。

[![GitHub release](https://img.shields.io/github/v/release/AIstorage25/depth-video-tool)](https://github.com/AIstorage25/depth-video-tool/releases)
[![License: MIT](https://img.shields.io/github/license/AIstorage25/depth-video-tool)](LICENSE)
![Platform: Windows](https://img.shields.io/badge/platform-Windows-blue)
![FFmpeg: bundled](https://img.shields.io/badge/ffmpeg-bundled-green)

## 效果演示

![演示：左边是原视频，右边是深度视频](assets/demo-side-by-side.gif)

*左：原视频。右：深度视频。片段：Big Buck Bunny © Blender Foundation，CC BY 3.0。*

完整画质对照视频：[demo-side-by-side.mp4](assets/demo-side-by-side.mp4)

### 转换前后

| 原视频 | 深度视频 |
| --- | --- |
| ![原视频画面](assets/demo-original.jpg) | ![深度视频画面](assets/demo-depth.jpg) |

## 功能

- **一键转换**——添加视频，点开始转换，每个视频旁边生成 `*_depth.mp4`。
- **真正的深度**——Depth Anything V2（小型量化 ONNX）逐像素估计深度，近白远黑。
- **时序稳定**——光流对齐把上一帧的深度融合进当前帧，深度不闪烁。
- **什么都不丢**——原分辨率、帧率和音轨全部保留。
- **零配置**——Windows EXE（约 116 MB）已内置 ffmpeg，不用另外安装。深度模型（约 27 MB）首次运行时自动下载。

## 快速开始（Windows）

1. 从 [Releases](https://github.com/AIstorage25/depth-video-tool/releases) 下载 `DepthVideoTool.exe`。
2. 双击运行。无需安装，不用装 ffmpeg。
3. 添加一个或多个视频（MP4 / MOV / M4V / AVI / MKV），点**开始转换**，每个视频旁边会生成 `*_depth.mp4`。

## 从源码运行

需要 Python 3.10+。

```bash
git clone https://github.com/AIstorage25/depth-video-tool.git
cd depth-video-tool
pip install -r requirements.txt
python src/depth_video_tool.py
```

自己打包 Windows EXE：

```bat
scripts\build-exe.bat
```

## 原理

1. 每一帧经 Depth Anything V2 Small（量化 ONNX，CPU 推理）得到原始深度图。
2. 深度图归一化（1.5–99 百分位）、轻微模糊、再经一条柔和曲线整形，让近处保持白色，同时保留中段深度的细节。
3. 光流（Farneback，四分之一分辨率）把上一帧的深度 warp 到当前帧，按 78% 新帧 / 22% 上一帧融合，消除闪烁。
4. ffmpeg 把深度视频与原音频（AAC，192k）混流，写出 `*_depth.mp4`（H.264，CRF 17，faststart）。

ffmpeg 查找顺序：先找系统 PATH 里的 `ffmpeg`，没有则用 EXE 内置的版本（经 `imageio-ffmpeg` 提供）。

## 说明

- 首次运行会从 Hugging Face 下载 Depth Anything V2 模型（约 27 MB），缓存在程序旁边。
- 转换在 CPU 上运行，10 秒 720p 片子一般需要几分钟，具体看机器。
- 演示片段：*Big Buck Bunny* © Blender Foundation，CC BY 3.0 许可。

## 许可证

MIT — 见 [LICENSE](LICENSE)。
