import os, sys, subprocess, tempfile
import tkinter as tk
from tkinter import filedialog, messagebox

# ffmpeg.exe ke app-er pashe rakhte hobe
BASE = os.path.dirname(sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__))
FFMPEG = os.path.join(BASE, "ffmpeg.exe")
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def run(args):
    r = subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error"] + args,
                       capture_output=True, text=True, encoding="utf-8",
                       errors="replace", creationflags=NO_WINDOW)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-800:])


def pick():
    path = filedialog.askopenfilename()
    if path:
        source.set(path)


def export(audio_only):
    src = source.get()
    parts = [line.split("-") for line in times.get("1.0", "end").split("\n") if line.strip()]
    if not src or not parts or any(len(p) != 2 for p in parts):
        messagebox.showerror("Error", "File select korun, ar protiti line e likhun: 00:01:00-00:05:30")
        return
    ext = ".mka" if audio_only else os.path.splitext(src)[1]
    out = filedialog.asksaveasfilename(defaultextension=ext, filetypes=[("Output", "*" + ext)])
    if not out:
        return
    if os.path.abspath(out) == os.path.abspath(src):
        messagebox.showerror("Error", "Original file er nam chara onno nam din")
        return
    streams = ["-map", "0:a:0"] if audio_only else ["-map", "0:v:0", "-map", "0:a?"]
    try:
        root.config(cursor="watch")
        root.update()
        with tempfile.TemporaryDirectory() as tmp:
            names = []
            for i, (start, end) in enumerate(parts):
                name = f"part{i}{ext}"
                run(["-ss", start.strip(), "-to", end.strip(), "-i", src] + streams
                    + ["-c", "copy", "-avoid_negative_ts", "make_zero", os.path.join(tmp, name)])
                names.append(f"file '{name}'")
            listing = os.path.join(tmp, "list.txt")
            with open(listing, "w") as f:
                f.write("\n".join(names))
            run(["-f", "concat", "-safe", "0", "-i", listing, "-map", "0", "-c", "copy", out])
        messagebox.showinfo("Done", "Export hoye geche:\n" + out)
    except Exception as e:
        messagebox.showerror("Error", str(e))
    finally:
        root.config(cursor="")


root = tk.Tk()
root.title("Lossless Trimmer")
source = tk.StringVar()

tk.Button(root, text="Video select korun", command=pick).pack(pady=8)
tk.Label(root, textvariable=source, wraplength=420).pack(padx=10)
tk.Label(root, text="Je ongsho RAKHBEN (protiti line e ekta: 00:01:00-00:05:30)").pack(pady=6)
times = tk.Text(root, height=8, width=50)
times.pack(padx=10)
tk.Button(root, text="Video export", command=lambda: export(False)).pack(pady=6)
tk.Button(root, text="Shudhu audio export", command=lambda: export(True)).pack(pady=(0, 10))
root.mainloop()
