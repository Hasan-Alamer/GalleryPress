# GalleryPress

**Compress photos. Pack them into one file. Extract whenever you need.**

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)
![License](https://img.shields.io/badge/License-MIT-green)

---

## About

GalleryPress is a lightweight desktop tool that shrinks your photo collections and stores them in a single **CBZ archive** — no quality loss you'd notice, dramatically less storage. When you need the photos back, extract them in one click.

It converts images to **WebP** (same dimensions, smaller size) and bundles everything into one tidy file you can browse in any CBZ viewer like [Honeyview](https://www.bandisoft.com/honeyview/).

---

## Before & After

| | Before | After |
|---|---|---|
| 500 photos | 4.2 GB across a folder | 1.8 GB in one `.cbz` file |
| Access | Browse folder | Open in Honeyview or extract |

---

## Features

- Compress JPG / PNG / HEIC / WebP → WebP at adjustable quality
- Bundle everything into a single `.cbz` archive
- Extract any `.cbz` back to individual image files
- Quality slider (60–95) with a sensible default
- Zero manual setup — dependencies install themselves on first run
- Works on Windows, macOS, and Linux

---

## Requirements

- **Python 3.8+** — that's it. Everything else installs automatically.

---

## Run

| Platform | How |
|---|---|
| Windows | Double-click `run_windows.bat` |
| macOS | Double-click `run_macos.command` |
| Linux | `./run_linux.sh` |

On the very first launch, GalleryPress installs `Pillow` and `pillow-heif` in the background. This takes about 10–20 seconds and never happens again.

---

## Usage

### Compress & Package tab

1. Click **Browse…** → select your photos folder
2. Set quality (82 is the default sweet spot)
3. Click **Compress & Package**
4. Pick where to save the `.cbz` file
5. The app reports size before/after and space saved

### Extract tab

1. Click **Browse…** → select a `.cbz` file
2. Choose an output folder (auto-suggested next to the archive)
3. Click **Extract**
4. Images are saved as `.webp` files — no re-encoding, no quality loss

---

## Supported input formats

`.jpg` · `.jpeg` · `.png` · `.webp` · `.heic` (iPhone)

---

## Project structure

```
GalleryPress/
├── compress.py          # Main application
├── run_windows.bat      # Windows launcher
├── run_macos.command    # macOS launcher
├── run_linux.sh         # Linux launcher
└── README.md
```

---

## License

MIT
