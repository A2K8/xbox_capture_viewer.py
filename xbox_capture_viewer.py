import tkinter as tk
from tkinter import messagebox, ttk
import cv2


def scan_devices(max_index: int = 6) -> list[str]:
  found = []
  for i in range(max_index):
    cap = cv2.VideoCapture(i, cv2.CAP_DSHOW)
    if cap.isOpened():
      found.append(f"Device {i}")
      cap.release()
  return found


class StandaloneCaptureViewer:

  def __init__(self, root: tk.Tk):
    self.root = root
    self.root.title("Xbox Capture Viewer")
    self.root.geometry("340x210")
    self.root.resizable(False, False)

    self.dev_var = tk.StringVar()
    self.res_var = tk.StringVar(value="1920x1080")
    self.fps_var = tk.StringVar(value="60")

    pad = {"padx": 12, "pady": 6}

    ttk.Label(root, text="Capture Device:").grid(
        row=0, column=0, sticky="w", **pad
    )
    self.dev_combo = ttk.Combobox(
        root, textvariable=self.dev_var, state="readonly", width=22
    )
    self.dev_combo.grid(row=0, column=1, **pad)

    ttk.Label(root, text="Resolution:").grid(row=1, column=0, sticky="w", **pad)
    ttk.Combobox(
        root,
        textvariable=self.res_var,
        values=["1920x1080", "1280x720", "2560x1440", "3840x2160"],
        width=22,
    ).grid(row=1, column=1, **pad)

    ttk.Label(root, text="Framerate:").grid(row=2, column=0, sticky="w", **pad)
    ttk.Combobox(
        root,
        textvariable=self.fps_var,
        values=["60", "120", "30"],
        width=22,
    ).grid(row=2, column=1, **pad)

    btns = ttk.Frame(root)
    btns.grid(row=3, column=0, columnspan=2, pady=12)
    ttk.Button(btns, text="Refresh", command=self.refresh).pack(
        side="left", padx=6
    )
    ttk.Button(btns, text="Play (F = Fullscreen)", command=self.start).pack(
        side="left", padx=6
    )

    self.refresh()

  def refresh(self):
    devs = scan_devices()
    self.dev_combo["values"] = devs
    if devs:
      self.dev_var.set(devs[0])

  def start(self):
    sel = self.dev_var.get()
    if not sel:
      messagebox.showwarning("No Device", "No capture card detected.")
      return

    idx = int(sel.split()[-1])
    w, h = map(int, self.res_var.get().split("x"))
    fps = int(self.fps_var.get())

    cap = cv2.VideoCapture(idx, cv2.CAP_DSHOW)
    if not cap.isOpened():
      messagebox.showerror("Error", "Could not open capture device.")
      return

    cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, w)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, h)
    cap.set(cv2.CAP_PROP_FPS, fps)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

    win = f"Xbox ({w}x{h}@{fps}) - F: Fullscreen | ESC: Quit"
    cv2.namedWindow(win, cv2.WINDOW_NORMAL)
    fullscreen = False

    while True:
      ok, frame = cap.read()
      if not ok:
        break
      cv2.imshow(win, frame)
      key = cv2.waitKey(1) & 0xFF
      if key == 27 or cv2.getWindowProperty(win, cv2.WND_PROP_VISIBLE) < 1:
        break
      if key in (ord("f"), ord("F")):
        fullscreen = not fullscreen
        prop = cv2.WINDOW_FULLSCREEN if fullscreen else cv2.WINDOW_NORMAL
        cv2.setWindowProperty(win, cv2.WND_PROP_FULLSCREEN, prop)

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
  root = tk.Tk()
  StandaloneCaptureViewer(root)
  root.mainloop()
