# Quick Mosaic Tool (MosaicTool)

[中文](README.md) | English

![Quick Mosaic Tool screenshot](docs/screenshot.png)

A lightweight image mosaic (pixelation) editor built on Python **tkinter + Pillow**. No internet required, single file, instant startup.

**[Download for Windows](../../releases)** — double-click to run, no Python needed: single-file `MosaicTool-vX-win64.exe`; if your runtime environment blocks single-file extraction (e.g. low-integrity sessions), use `portable.zip` and run the exe inside the folder

## Run

```bat
run.bat
```

Or manually:

```bat
python mosaic_tool.py
```

Open with the bundled sample image:

```bat
python make_sample.py && python mosaic_tool.py sample.png
```

> The only dependency is `Pillow` (`pip install -r requirements.txt`); tkinter ships with Python.

## Features

- **Brush mosaic**: paint on the image with the left mouse button to apply mosaic in real time
- **Brush size**: slider (4–200 px) with live readout; brush ring follows the cursor
- **Mosaic strength**: slider for block size (2–64 px); larger = coarser mosaic
- **Eraser**: right-click to paint back the original; or switch to eraser mode for left-click
- **Drag & drop**: drop an image file onto the window to open it
- **Save copy**: one click saves `original_mosaic.ext` next to the source (re-click overwrites the copy, no dialog; falls back to a save dialog when there is no source path)
- **Mosaic everything**: one click pixelates the whole image (undoable)
- **Clear all**: one click restores the original (undoable)
- **Undo / redo**: stroke-based history, Ctrl+Z / Ctrl+Y
- **Zoom / pan**: mouse-wheel zoom centered on the cursor (3%–3200%), middle-drag to pan, fit-to-window
- **Original preview**: toggle to compare against the untouched original (painting pauses while previewing)
- **Bilingual UI**: automatically follows the system locale (Chinese or English); force with `--lang zh` / `--lang en`
- Opens and saves PNG / JPEG / BMP / WebP / GIF / TIFF (alpha channel is dropped automatically when writing JPEG)

## Shortcuts

| Shortcut        | Action                          |
| --------------- | ------------------------------- |
| Ctrl+O          | Open image                      |
| Ctrl+S          | Save (overwrite source file)    |
| Ctrl+Shift+S    | Save copy `original_mosaic.ext` |
| Ctrl+Z          | Undo                            |
| Ctrl+Y          | Redo                            |
| Ctrl+P          | Preview original                |
| Ctrl+0          | Fit to window                   |
| `+` / `-`       | Zoom in / out                   |
| Esc             | Cancel current stroke           |
| Drop image file | Open it                         |
| Left-drag       | Paint mosaic                    |
| Right-drag      | Erase                           |
| Middle-drag     | Pan                             |
| Wheel           | Zoom (cursor-centered)          |

## Build the exe

One-click build (generates the icon and bundles with PyInstaller; PyInstaller is installed automatically):

```bat
build.bat
```

Manual steps:

```bat
python make_icon.py                                   @ generate icon.ico
pip install pyinstaller tkinterdnd2
pyinstaller --onefile --windowed --name MosaicTool --icon icon.ico --collect-all tkinterdnd2 mosaic_tool.py
```

Output: `dist\MosaicTool.exe` (~32 MB single file, double-click to run, no Python required), with a mosaic-style app icon and drag-and-drop support (`--collect-all tkinterdnd2` bundles the tkdnd library needed for dropping).

> The "not on PATH" warning during PyInstaller installation can be ignored (we invoke it via `python -m PyInstaller`).

## Self-test

```bat
python mosaic_tool.py --selftest
```

`SELFTEST OK` means the core logic (paint / undo / redo / erase / mosaic-all / zoom / save) all passed.

## License

[MITNC-1.0](LICENSE) © 2026 GirandolA-YH
