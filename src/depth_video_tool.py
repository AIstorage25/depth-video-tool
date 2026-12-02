import os
import sys
import shutil
import queue
import threading
import subprocess
import urllib.request
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import cv2
import numpy as np
import onnxruntime as ort

MODEL_URL = "https://huggingface.co/onnx-community/depth-anything-v2-small/resolve/main/onnx/model_quantized.onnx?download=true"
APP_DIR = os.path.dirname(sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__))
MODEL_PATH = os.path.join(APP_DIR, "models", "depth_anything_v2_small_q.onnx")


def ensure_model(log):
    if os.path.isfile(MODEL_PATH) and os.path.getsize(MODEL_PATH) > 1_000_000:
        return
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    log("首次运行：正在下载 Depth Anything V2 模型（约 27 MB）…")
    urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)


def get_ffmpeg():
    found = shutil.which("ffmpeg")
    if found:
        return found
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        raise RuntimeError("找不到 ffmpeg。请先安装 ffmpeg 并加入系统 PATH。")


def make_depth_video(src, log):
    ffmpeg = get_ffmpeg()
    ensure_model(log)
    cap = cv2.VideoCapture(src)
    if not cap.isOpened():
        raise RuntimeError("无法打开视频：" + src)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total = max(1, int(cap.get(cv2.CAP_PROP_FRAME_COUNT)))
    root, ext = os.path.splitext(src)
    out = root + "_depth.mp4"
    temp = root + "_depth_noaudio_temp.mp4"

    try:
        session = ort.InferenceSession(MODEL_PATH, providers=["CPUExecutionProvider"])
        writer = cv2.VideoWriter(temp, cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h), True)
        if not writer.isOpened():
            raise RuntimeError("无法创建临时视频文件。")
        previous_depth = None
        previous_gray = None
        done = 0
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            scale = 280.0 / min(h, w)
            ih = int(round(h * scale / 14) * 14)
            iw = int(round(w * scale / 14) * 14)
            small = cv2.resize(frame, (iw, ih), interpolation=cv2.INTER_AREA)
            rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
            rgb = (rgb - np.array([0.485, 0.456, 0.406], np.float32)) / np.array([0.229, 0.224, 0.225], np.float32)
            depth = session.run(None, {"pixel_values": np.transpose(rgb, (2, 0, 1))[None, ...]})[0][0]
            depth = cv2.resize(depth, (w, h), interpolation=cv2.INTER_CUBIC)
            low, high = np.percentile(depth, (1.5, 99.0))
            depth = np.clip((depth - low) / max(high - low, 1e-6), 0, 1)
            depth = cv2.GaussianBlur(depth, (0, 0), 1.1)
            gray_now = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            if previous_depth is not None:
                flow_scale = 0.25
                prev_small = cv2.resize(previous_gray, (int(w * flow_scale), int(h * flow_scale)))
                now_small = cv2.resize(gray_now, (int(w * flow_scale), int(h * flow_scale)))
                flow = cv2.calcOpticalFlowFarneback(prev_small, now_small, None, 0.45, 3, 15, 3, 5, 1.1, 0)
                sw, sh = now_small.shape[1], now_small.shape[0]
                old_small = cv2.resize(previous_depth, (sw, sh))
                gx, gy = np.meshgrid(np.arange(sw, dtype=np.float32), np.arange(sh, dtype=np.float32))
                warped = cv2.remap(old_small, gx + flow[..., 0], gy + flow[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
                warped = cv2.resize(warped, (w, h), interpolation=cv2.INTER_LINEAR)
                depth = 0.78 * depth + 0.22 * warped
            previous_gray = gray_now
            previous_depth = depth
            # A gentle curve keeps the nearest objects white while restoring mid-depth detail.
            gray = np.clip((depth ** 1.25) * 255.0, 0, 255).astype(np.uint8)
            writer.write(cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR))
            done += 1
            if done % 5 == 0 or done == total:
                log(f"{os.path.basename(src)}：{done}/{total} 帧")
        cap.release()
        writer.release()
        subprocess.run([ffmpeg, "-y", "-i", temp, "-i", src,
                        "-map", "0:v:0", "-map", "1:a?", "-c:v", "libx264",
                        "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "192k", "-shortest",
                        "-movflags", "+faststart", out],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return out
    finally:
        cap.release()
        if os.path.exists(temp):
            os.remove(temp)


class App:
    def __init__(self, window):
        self.window = window
        self.window.title("通用深度视频转换工具")
        self.window.geometry("720x480")
        self.window.minsize(620, 420)
        self.files = []
        self.messages = queue.Queue()
        self.processing = False

        top = ttk.Frame(window, padding=12)
        top.pack(fill="both", expand=True)
        ttk.Label(top, text="深度视频转换", font=("Microsoft YaHei UI", 16, "bold")).pack(anchor="w")
        ttk.Label(top, text="近处显示白色，远处显示黑色；保留原构图、帧率和音频。", padding=(0, 4, 0, 10)).pack(anchor="w")
        buttons = ttk.Frame(top)
        buttons.pack(fill="x")
        self.add_button = ttk.Button(buttons, text="添加视频", command=self.add_files)
        self.add_button.pack(side="left")
        self.start_button = ttk.Button(buttons, text="开始转换", command=self.start, state="disabled")
        self.start_button.pack(side="left", padx=8)
        ttk.Button(buttons, text="清空列表", command=self.clear).pack(side="left")
        self.listbox = tk.Listbox(top, height=9)
        self.listbox.pack(fill="both", expand=True, pady=10)
        self.progress = ttk.Progressbar(top, mode="indeterminate")
        self.progress.pack(fill="x")
        self.status = ttk.Label(top, text="请选择一个或多个 MP4/MOV 视频。")
        self.status.pack(anchor="w", pady=(8, 0))
        self.window.after(150, self.poll)

    def add_files(self):
        paths = filedialog.askopenfilenames(title="选择视频", filetypes=[("视频", "*.mp4 *.mov *.m4v *.avi *.mkv"), ("所有文件", "*.*")])
        for path in paths:
            if path not in self.files:
                self.files.append(path)
                self.listbox.insert("end", path)
        self.start_button.config(state="normal" if self.files else "disabled")

    def clear(self):
        if not self.processing:
            self.files.clear()
            self.listbox.delete(0, "end")
            self.start_button.config(state="disabled")

    def start(self):
        if not self.files:
            return
        files = self.files[:]
        self.processing = True
        self.add_button.config(state="disabled")
        self.start_button.config(state="disabled")
        self.progress.start(12)
        threading.Thread(target=self.worker, args=(files,), daemon=True).start()

    def worker(self, files):
        results = []
        try:
            for path in files:
                results.append(make_depth_video(path, lambda msg: self.messages.put(("status", msg))))
            self.messages.put(("done", results))
        except Exception as exc:
            self.messages.put(("error", str(exc)))

    def poll(self):
        try:
            while True:
                kind, value = self.messages.get_nowait()
                if kind == "status":
                    self.status.config(text=value)
                elif kind == "done":
                    self.processing = False
                    self.progress.stop()
                    self.add_button.config(state="normal")
                    self.start_button.config(state="normal" if self.files else "disabled")
                    self.status.config(text="全部转换完成。")
                    messagebox.showinfo("完成", "已生成：\n" + "\n".join(value))
                elif kind == "error":
                    self.processing = False
                    self.progress.stop()
                    self.add_button.config(state="normal")
                    self.start_button.config(state="normal" if self.files else "disabled")
                    self.status.config(text="转换失败")
                    messagebox.showerror("转换失败", value)
        except queue.Empty:
            pass
        self.window.after(150, self.poll)


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
