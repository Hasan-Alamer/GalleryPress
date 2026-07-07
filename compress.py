import subprocess, sys, os, zipfile, shutil, threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk


# ── auto-install required libraries ───────────────────────────
def auto_install(package, import_name=None):
    import_name = import_name or package
    try:
        __import__(import_name)
    except ImportError:
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", package, "-q"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )

auto_install("pillow",      "PIL")
auto_install("pillow-heif", "pillow_heif")

from PIL import Image
try:
    import pillow_heif
    pillow_heif.register_heif_opener()
except ImportError:
    pass

EXTS = (".jpg", ".jpeg", ".png", ".heic", ".webp")


# ══════════════════════════════════════════════════════════════
# Compress Tab
# ══════════════════════════════════════════════════════════════
class CompressTab(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#f5f5f5", padx=20, pady=16)

        self._src     = tk.StringVar()
        self._quality = tk.IntVar(value=82)
        self._status  = tk.StringVar(value="Select a photos folder to get started")

        bg        = "#f5f5f5"
        font_main = ("Segoe UI", 11)
        font_bold = ("Segoe UI", 11, "bold")
        font_sm   = ("Segoe UI", 9)

        # ─ source folder
        tk.Label(self, text="Photos folder:", font=font_bold, bg=bg).grid(
            row=0, column=0, sticky="w", pady=(0, 10), padx=(0, 8))
        frm = tk.Frame(self, bg=bg)
        frm.grid(row=0, column=1, sticky="we", pady=(0, 10))
        tk.Entry(frm, textvariable=self._src, width=38, font=font_main).pack(side="left", padx=(0, 6))
        tk.Button(frm, text="Browse…", command=self._pick, font=font_main).pack(side="left")

        # ─ quality
        tk.Label(self, text="Quality:", font=font_bold, bg=bg).grid(
            row=1, column=0, sticky="w", pady=(0, 10), padx=(0, 8))
        frm2 = tk.Frame(self, bg=bg)
        frm2.grid(row=1, column=1, sticky="we", pady=(0, 10))
        tk.Scale(frm2, variable=self._quality, from_=60, to=95,
                 orient="horizontal", length=180, bg=bg, font=font_main).pack(side="left")
        tk.Label(frm2, textvariable=self._quality, width=3, font=font_bold, bg=bg).pack(side="left")
        tk.Label(frm2, text="(82 = default  |  higher = better quality, larger file)",
                 font=font_sm, fg="#777", bg=bg).pack(side="left", padx=6)

        # ─ progress + status + button
        self._bar = ttk.Progressbar(self, length=500, mode="determinate")
        self._bar.grid(row=2, column=0, columnspan=2, pady=(8, 4))

        tk.Label(self, textvariable=self._status, font=("Segoe UI", 10),
                 fg="#444", bg=bg, wraplength=500, justify="center").grid(
            row=3, column=0, columnspan=2, pady=(0, 12))

        self._btn = tk.Button(
            self, text="Compress & Package",
            font=font_bold, bg="#1a73e8", fg="white",
            padx=20, pady=8, relief="flat", command=self._start)
        self._btn.grid(row=4, column=0, columnspan=2)

    def _pick(self):
        path = filedialog.askdirectory(title="Select photos folder")
        if path:
            self._src.set(path)

    def _start(self):
        src = self._src.get().strip()
        if not src or not os.path.isdir(src):
            messagebox.showerror("Error", "Please select a valid photos folder.")
            return
        files = sorted(f for f in os.listdir(src) if f.lower().endswith(EXTS))
        if not files:
            messagebox.showerror("Error", "No supported images found in that folder.\n(jpg, png, heic, webp)")
            return
        out_path = filedialog.asksaveasfilename(
            title="Save archive as",
            defaultextension=".cbz",
            filetypes=[("Comic Book Archive", "*.cbz")],
            initialfile=os.path.basename(src) + ".cbz",
            initialdir=os.path.dirname(src),
        )
        if not out_path:
            return
        self._btn.config(state="disabled")
        self._bar["value"] = 0
        threading.Thread(target=self._run, args=(src, files, out_path), daemon=True).start()

    def _run(self, src, files, out_archive):
        quality = self._quality.get()
        tmp = out_archive + "_tmp"
        os.makedirs(tmp, exist_ok=True)
        total_before = total_after = 0
        compressed = []
        try:
            for i, name in enumerate(files, 1):
                self._status.set(f"Compressing {i}/{len(files)}: {name}")
                self._bar["value"] = (i - 1) / len(files) * 90
                self.update_idletasks()

                src_path = os.path.join(src, name)
                out_name = os.path.splitext(name)[0] + ".webp"
                out_path = os.path.join(tmp, out_name)

                size_before = os.path.getsize(src_path)
                Image.open(src_path).convert("RGB").save(out_path, "webp", quality=quality, method=6)
                size_after = os.path.getsize(out_path)

                total_before += size_before
                total_after  += size_after
                compressed.append((out_path, out_name))

            self._status.set("Packaging into CBZ…")
            self._bar["value"] = 95
            self.update_idletasks()

            with zipfile.ZipFile(out_archive, "w", zipfile.ZIP_STORED) as z:
                for path, name in compressed:
                    z.write(path, name)

            shutil.rmtree(tmp)
            self._bar["value"] = 100

            saved     = (1 - total_after / total_before) * 100 if total_before else 0
            before_mb = total_before / 1024 / 1024
            after_mb  = total_after  / 1024 / 1024
            self._status.set(f"Done! {len(files)} images — {before_mb:.1f} MB → {after_mb:.1f} MB  (saved {saved:.1f}%)")
            messagebox.showinfo("Success!", (
                f"{len(files)} images processed\n"
                f"Size: {before_mb:.1f} MB → {after_mb:.1f} MB\n"
                f"Saved: {saved:.1f}%\n\n"
                f"Archive:\n{out_archive}"
            ))
        except Exception as e:
            shutil.rmtree(tmp, ignore_errors=True)
            self._status.set(f"Error: {e}")
            messagebox.showerror("Error", str(e))
        finally:
            self._btn.config(state="normal")


# ══════════════════════════════════════════════════════════════
# Extract Tab
# ══════════════════════════════════════════════════════════════
class ExtractTab(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#f5f5f5", padx=20, pady=16)

        self._cbz    = tk.StringVar()
        self._out    = tk.StringVar()
        self._status = tk.StringVar(value="Select a CBZ file to get started")

        bg        = "#f5f5f5"
        font_main = ("Segoe UI", 11)
        font_bold = ("Segoe UI", 11, "bold")

        # ─ CBZ file
        tk.Label(self, text="CBZ file:", font=font_bold, bg=bg).grid(
            row=0, column=0, sticky="w", pady=(0, 10), padx=(0, 8))
        frm = tk.Frame(self, bg=bg)
        frm.grid(row=0, column=1, sticky="we", pady=(0, 10))
        tk.Entry(frm, textvariable=self._cbz, width=38, font=font_main).pack(side="left", padx=(0, 6))
        tk.Button(frm, text="Browse…", command=self._pick_cbz, font=font_main).pack(side="left")

        # ─ output folder
        tk.Label(self, text="Save to:", font=font_bold, bg=bg).grid(
            row=1, column=0, sticky="w", pady=(0, 10), padx=(0, 8))
        frm2 = tk.Frame(self, bg=bg)
        frm2.grid(row=1, column=1, sticky="we", pady=(0, 10))
        tk.Entry(frm2, textvariable=self._out, width=38, font=font_main).pack(side="left", padx=(0, 6))
        tk.Button(frm2, text="Browse…", command=self._pick_out, font=font_main).pack(side="left")

        # ─ progress + status + button
        self._bar = ttk.Progressbar(self, length=500, mode="determinate")
        self._bar.grid(row=2, column=0, columnspan=2, pady=(8, 4))

        tk.Label(self, textvariable=self._status, font=("Segoe UI", 10),
                 fg="#444", bg=bg, wraplength=500, justify="center").grid(
            row=3, column=0, columnspan=2, pady=(0, 12))

        self._btn = tk.Button(
            self, text="Extract",
            font=font_bold, bg="#2e7d32", fg="white",
            padx=20, pady=8, relief="flat", command=self._start)
        self._btn.grid(row=4, column=0, columnspan=2)

    def _pick_cbz(self):
        path = filedialog.askopenfilename(
            title="Select CBZ file",
            filetypes=[("Comic Book Archive", "*.cbz"), ("All files", "*.*")],
        )
        if path:
            self._cbz.set(path)
            if not self._out.get():
                self._out.set(os.path.join(
                    os.path.dirname(path),
                    os.path.splitext(os.path.basename(path))[0]
                ))

    def _pick_out(self):
        path = filedialog.askdirectory(title="Select output folder")
        if path:
            self._out.set(path)

    def _start(self):
        cbz = self._cbz.get().strip()
        out = self._out.get().strip()
        if not cbz or not os.path.isfile(cbz):
            messagebox.showerror("Error", "Please select a valid CBZ file.")
            return
        if not out:
            messagebox.showerror("Error", "Please select an output folder.")
            return
        self._btn.config(state="disabled")
        self._bar["value"] = 0
        threading.Thread(target=self._run, args=(cbz, out), daemon=True).start()

    def _run(self, cbz, out_dir):
        try:
            os.makedirs(out_dir, exist_ok=True)
            with zipfile.ZipFile(cbz, "r") as z:
                names = [n for n in z.namelist() if not n.endswith("/")]
                total = len(names)
                if total == 0:
                    messagebox.showerror("Error", "The archive is empty or corrupted.")
                    return
                for i, name in enumerate(names, 1):
                    self._status.set(f"Extracting {i}/{total}: {os.path.basename(name)}")
                    self._bar["value"] = i / total * 100
                    self.update_idletasks()
                    z.extract(name, out_dir)

            self._bar["value"] = 100
            self._status.set(f"Done! {total} images extracted.")
            messagebox.showinfo("Success!", f"{total} images extracted to:\n{out_dir}")

        except zipfile.BadZipFile:
            self._status.set("File is corrupted or not a valid CBZ.")
            messagebox.showerror("Error", "File is corrupted or not a valid CBZ.")
        except Exception as e:
            self._status.set(f"Error: {e}")
            messagebox.showerror("Error", str(e))
        finally:
            self._btn.config(state="normal")


# ══════════════════════════════════════════════════════════════
# Main window
# ══════════════════════════════════════════════════════════════
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("CBZ Photo Tool")
        self.resizable(False, False)
        self.configure(bg="#f5f5f5")

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True)

        notebook.add(CompressTab(notebook), text="  Compress & Package  ")
        notebook.add(ExtractTab(notebook),  text="  Extract  ")


if __name__ == "__main__":
    App().mainloop()
