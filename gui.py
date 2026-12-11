"""Get Going Fast native Windows interface for RelayVSR."""
from pathlib import Path
from queue import Queue, Empty
import os
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import filedialog, ttk
import webbrowser

import download_weights
from windows_run import upscale

ROOT = Path(__file__).resolve().parent
BG, PANEL, INK, MUTED, GOLD = "#07101f", "#111c2f", "#e8eef9", "#9db0cc", "#f5b942"

class Studio:
    def __init__(self, window, initial=None):
        self.window = window
        self.events = Queue()
        self.busy = False
        self.output = None
        window.title("Get Going Fast | RelayVSR")
        window.configure(bg=BG)
        window.geometry("820x520")
        window.minsize(590, 450)
        style = ttk.Style(window)
        style.theme_use("clam")
        style.configure("TFrame", background=PANEL)
        style.configure("TNotebook", background=BG, borderwidth=0)
        style.configure("TNotebook.Tab", padding=(18, 8), background=BG, foreground=MUTED)
        style.map("TNotebook.Tab", background=[("selected", PANEL)], foreground=[("selected", GOLD)])
        style.configure("TLabel", background=PANEL, foreground=INK, font=("Segoe UI", 10))
        style.configure("TButton", padding=(12, 7), font=("Segoe UI", 10))
        style.configure("Primary.TButton", background=GOLD, foreground="#111827")
        header = tk.Frame(window, bg="#142345", padx=18, pady=12)
        header.pack(fill="x", padx=12, pady=(12, 8))
        self.logo = tk.PhotoImage(file=str(ROOT / "assets" / "ggf-brain-logo.png"))
        tk.Label(header, image=self.logo, bg="#142345").pack(side="right")
        tk.Label(header, text="GET GOING FAST  ·  LOCAL AI", bg="#142345", fg=GOLD, font=("Segoe UI", 9, "bold")).pack(anchor="w")
        tk.Label(header, text="RelayVSR", bg="#142345", fg=GOLD, font=("Segoe UI", 23, "bold")).pack(anchor="w")
        ttk.Button(header, text="GetGoingFast.pro ↗", command=lambda: webbrowser.open("https://getgoingfast.pro/tools/relayvsr/")).pack(anchor="w")
        self.tabs = ttk.Notebook(window)
        self.tabs.pack(fill="both", expand=True, padx=12)
        self.video = ttk.Frame(self.tabs, padding=18)
        self.settings = ttk.Frame(self.tabs, padding=18)
        self.tabs.add(self.video, text="Upscale video")
        self.tabs.add(self.settings, text="Settings")
        ttk.Label(self.video, text="Source video").pack(anchor="w")
        row = ttk.Frame(self.video)
        row.pack(fill="x", pady=(5, 12))
        self.source = tk.StringVar(value=initial or "")
        ttk.Entry(row, textvariable=self.source).pack(side="left", expand=True, fill="x")
        ttk.Button(row, text="Browse…", command=self.choose).pack(side="right", padx=(8, 0))
        ttk.Label(self.video, text="Saves a silent 4× MP4 beside the original, at its original frame rate.").pack(anchor="w")
        self.render = ttk.Button(self.video, text="Upscale video", style="Primary.TButton", command=self.generate)
        self.render.pack(anchor="w", pady=14)
        self.progress_value = tk.DoubleVar(value=0)
        self.progress_label = tk.StringVar(value="Ready to upscale.")
        ttk.Progressbar(self.video, maximum=100, variable=self.progress_value).pack(fill="x", pady=(2, 4))
        ttk.Label(self.video, textvariable=self.progress_label).pack(anchor="w")
        self.open_output = ttk.Button(self.video, text="Open output folder", command=self.open_output_folder)
        self.open_output.pack(anchor="w", pady=(12, 0))
        ttk.Label(self.settings, text="Video upscaling models", font=("Segoe UI", 15, "bold")).pack(anchor="w")
        ttk.Label(self.settings, text="Wan and Flash checkpoints  ·  10.2 GB total").pack(anchor="w", pady=5)
        self.inventory = tk.StringVar()
        ttk.Label(self.settings, textvariable=self.inventory).pack(anchor="w")
        self.install = ttk.Button(self.settings, text="Install / verify models", style="Primary.TButton", command=self.download)
        self.install.pack(anchor="w", pady=12)
        self.status = tk.StringVar(value="Ready." if download_weights.available() else "Open Settings to install the models.")
        tk.Label(window, textvariable=self.status, bg=BG, fg=INK, wraplength=730, anchor="w", justify="left").pack(fill="x", padx=18, pady=12)
        self.refresh()
        if not download_weights.available():
            self.tabs.select(self.settings)
        self.window.after(120, self.poll)

    def refresh(self):
        available = download_weights.available()
        self.inventory.set("\n".join(f"{name}   ·   {state}" for name, state in download_weights.inventory()))
        self.render.configure(state="normal" if available and not self.busy else "disabled")
        self.install.configure(state="disabled" if self.busy else "normal")
        self.open_output.configure(state="normal" if self.output and self.output.is_file() else "disabled")

    def choose(self):
        name = filedialog.askopenfilename(title="Choose a source video", filetypes=[("Video", "*.mp4 *.mkv *.mov *.avi *.webm *.m4v"), ("All files", "*.*")])
        if name:
            self.source.set(name)

    def run(self, operation, message, task="install"):
        if self.busy:
            return
        self.busy = True
        self.status.set(message)
        self.refresh()
        def worker():
            try:
                result = operation()
            except Exception as exc:
                self.events.put(("error", (task, str(exc))))
            else:
                self.events.put(("done", (task, result)))
        threading.Thread(target=worker, daemon=True).start()

    def download(self):
        def install():
            download_weights.install(lambda msg: self.events.put(("download_progress", msg)))
            return "Models verified. Open Upscale video and choose a clip."
        self.run(install, "Preparing model download…")

    def generate(self):
        source = Path(self.source.get().strip().strip('"'))
        if not source.is_file():
            self.status.set("Choose a video file first.")
            return
        self.output = None
        self.progress_value.set(0)
        self.progress_label.set("Reading source video…")
        self.run(lambda: upscale(source, lambda done, total: self.events.put(("frame_progress", (done, total)))),
                 "Upscaling video…", task="upscale")

    def open_output_folder(self):
        if self.output and self.output.is_file():
            os.startfile(str(self.output.parent))

    def poll(self):
        try:
            while True:
                kind, value = self.events.get_nowait()
                if kind == "frame_progress":
                    done, total = value
                    self.progress_value.set(min(99, 100 * done / total))
                    self.progress_label.set(f"{done:,} of {total:,} frames processed ({min(99, int(100 * done / total))}%)")
                    continue
                if kind == "download_progress":
                    self.status.set(value)
                    continue
                task, result = value
                if kind == "error":
                    self.status.set(result)
                    if task == "upscale":
                        self.progress_label.set("Upscale stopped. See the console for details.")
                elif task == "upscale":
                    self.output = Path(result)
                    self.progress_value.set(100)
                    self.progress_label.set("Complete. Your video is saved beside the source.")
                    self.status.set(f"Saved {self.output}")
                else:
                    self.status.set(str(result))
                self.busy = False
                self.refresh()
        except Empty:
            pass
        self.window.after(120, self.poll)

def main(initial=None):
    window = tk.Tk()
    Studio(window, initial)
    window.mainloop()
