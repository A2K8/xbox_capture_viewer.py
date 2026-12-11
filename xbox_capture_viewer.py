import subprocess
import tkinter as tk
from tkinter import messagebox, ttk


def list_dshow_devices(ffplay_path: str) -> list[str]:
  ffmpeg_path = ffplay_path.replace("ffplay.exe", "ffmpeg.exe")
  try:
    proc = subprocess.run(
        [ffmpeg_path, "-list_devices", "true", "-f", "dshow", "-i", "dummy"],
        capture_output=True,
        text=True,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    devices = []
    for line in proc.stderr.splitlines():
      if "(video)" in line and '"' in line:
        parts = line.split('"')
        if len(parts) >= 2:
          devices.append(parts[1])
    return devices
  except Exception:
    return []


class CaptureLauncher:

  def __init__(self, root: tk.Tk):
    self.root = root
    self.root.title("Xbox Capture Viewer")
    self.root.geometry("360x220")
    self.root.resizable(False, False)

    self.ffplay_var = tk.StringVar(value="ffplay.exe")
    self.device_var = tk.StringVar()
    self.res_var = tk.StringVar(value="1920x1080")
    self.fps_var = tk.StringVar(value="60")

    pad = {"padx": 12, "pady": 6}

    ttk.Label(root, text="Capture Device:").grid(
        row=0, column=0, sticky="w", **pad
    )
    self.device_combo = ttk.Combobox(
        root, textvariable=self.device_var, width=28
    )
    self.device_combo.grid(row=0, column=1, **pad)

    ttk.Label(root, text="Resolution:").grid(row=1, column=0, sticky="w", **pad)
    ttk.Combobox(
        root,
        textvariable=self.res_var,
        values=["1920x1080", "1280x720", "2560x1440", "3840x2160"],
        width=28,
    ).grid(row=1, column=1, **pad)

    ttk.Label(root, text="Framerate:").grid(row=2, column=0, sticky="w", **pad)
    ttk.Combobox(
        root,
        textvariable=self.fps_var,
        values=["60", "120", "30"],
        width=28,
    ).grid(row=2, column=1, **pad)

    btn_frame = ttk.Frame(root)
    btn_frame.grid(row=3, column=0, columnspan=2, pady=14)

    ttk.Button(btn_frame, text="Refresh", command=self.refresh_devices).pack(
        side="left", padx=6
    )
    ttk.Button(btn_frame, text="Launch Feed", command=self.launch).pack(
        side="left", padx=6
    )

    self.refresh_devices()

  def refresh_devices(self):
    devs = list_dshow_devices(self.ffplay_var.get())
    self.device_combo["values"] = devs
    if devs and not self.device_var.get():
      self.device_var.set(devs[0])

  def launch(self):
    dev = self.device_var.get().strip()
    res = self.res_var.get().strip()
    fps = self.fps_var.get().strip()
    if not dev:
      messagebox.showwarning(
          "Missing Device", "Select or type your capture card name."
      )
      return

    cmd = [
        self.ffplay_var.get(),
        "-f",
        "dshow",
        "-video_size",
        res,
        "-framerate",
        fps,
        "-fflags",
        "nobuffer",
        "-flags",
        "low_delay",
        "-framedrop",
        "-i",
        f"video={dev}",
        "-window_title",
        f"Xbox - {dev} ({res}@{fps})",
    ]
    try:
      subprocess.Popen(cmd)
    except FileNotFoundError:
      messagebox.showerror(
          "ffplay not found",
          "Place ffplay.exe and ffmpeg.exe next to this .exe (or add FFmpeg to PATH).",
      )


if __name__ == "__main__":
  root = tk.Tk()
  app = CaptureLauncher(root)
  root.mainloop()
