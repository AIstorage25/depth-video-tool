# Depth Video Tool · 通用深度视频转换工具

把普通视频转成灰度深度视频：近处偏白、远处偏黑，保留原始构图、帧率和音频。

Convert videos to grayscale depth videos (near = white, far = black) while keeping the original composition, frame rate and audio.

## 功能

- 批量选择一个或多个视频转换
- Depth Anything V2 Small（ONNX 量化模型，约 27 MB，首次运行自动从 Hugging Face 下载）
- 光流逐帧时序对齐，减少深度闪烁
- 灰度曲线保留近景白色与中景层次
- 输出自动混流原视频音频

## 使用（推荐：直接用 EXE，什么都不用装）

1. 到 [Releases](https://github.com/AIstorage25/depth-video-tool/releases) 下载 `DepthVideoTool.exe`，双击运行。
2. 首次运行会自动下载 Depth Anything V2 模型（约 27 MB）。
3. 点击“添加视频”选择文件，再点“开始转换”。
4. 输出写在原视频所在目录，命名为 `原文件名_depth.mp4`。

无需安装任何东西：ffmpeg 已内置在 EXE 里，下载即用。

## 源码运行（开发者）

1. 安装 Python 3.10+。
2. 双击 `scripts/run-from-source.bat`（首次会自动安装依赖）。
3. 或手动：`pip install -r requirements.txt`，再跑 `python src/depth_video_tool.py`。

## 从源码打包 EXE

双击 `scripts/build-exe.bat`，成品在 `dist/DepthVideoTool.exe`。

## 目录说明

- `src/`：桌面 GUI 与深度视频处理源码
- `scripts/`：源码运行与打包脚本
- `release/`：本地打包产物（EXE，不进仓库；正式版见 GitHub Releases）
- `requirements.txt`：Python 依赖
- `使用说明.txt`：中文简明说明
- `models/`：运行时自动下载的模型，已被 Git 忽略

## 依赖

- Python 3.10+（仅源码运行时需要）
- FFmpeg（已内置在 EXE 里；从源码运行时由 imageio-ffmpeg 提供后备）
- Python 包见 `requirements.txt`：numpy、opencv-python-headless、onnxruntime

## License

MIT
