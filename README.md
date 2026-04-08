<p align="center">
  <img src="Sodigi_logo.png" alt="Sodigi Image Sorter" width="200">
</p>

<h1 align="center">Sodigi Image Sorter</h1>

<p align="center">
  <b>Sort hundreds of images per minute using your keyboard.</b><br>
  A fast image browser and organizer with NumPad sorting, touch support, dual operation modes, and a built-in duplicate finder.
</p>

<p align="center">
  <a href="../../releases/latest"><img src="https://img.shields.io/badge/download-latest%20release-brightgreen?style=for-the-badge" alt="Download"></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/version-1.0.0-blue" alt="Version">
  <img src="https://img.shields.io/badge/license-MIT-green" alt="License">
  <img src="https://img.shields.io/badge/platform-Windows%20%7C%20macOS-lightgrey" alt="Platform">
  <img src="https://img.shields.io/badge/python-3.10%2B-yellow" alt="Python">
</p>

---

<p align="center">
  <img src="screenshots/01_main.png" alt="Main view — browsing and sorting images" width="800">
</p>

## Why Sodigi?

Unlike regular image viewers, Sodigi Image Sorter is designed for **high-speed sorting**. Each NumPad key maps to a destination folder — press a key and the image moves instantly. Perfect for photographers, designers, and anyone who needs to organize large image collections fast.

<p align="center">
  <img src="screenshots/05_sorting.png" alt="Sorting in action — image moved to Photos folder" width="800">
</p>

## Features

| Feature | Description |
|---------|-------------|
| **NumPad Sorting** | Keys 0-9, +, - each map to a folder. Fully customizable names. |
| **Letter Key Sorting** | Map A-Z keys to additional folders (works with any keyboard layout including Russian). |
| **Safe Mode** | Actions are buffered and previewed. Press Enter to apply all at once. |
| **Instant Mode** | Actions execute immediately for maximum speed. |
| **Duplicate Finder** | Side-by-side comparison using perceptual hashing. |
| **Touch Support** | Swipe gestures — up to delete, down to save, left/right to navigate. |
| **Fast Loading** | JPEG draft mode — 14K+ photos load in milliseconds. |
| **Preloading** | 4 parallel threads preload the next 50 images. |
| **3 Themes** | Sodigi (teal), Dark, Light. |
| **Sidebar Preview** | Thumbnails of upcoming images from the same folder. |
| **On-Screen Buttons** | Touch-friendly buttons in 3 sizes (S/M/L). |
| **Sorting Options** | Sort by name, date, size, or file type. |
| **Undo** | Backspace to undo moves. |
| **Open With** | Register as Windows "Open with" handler for all image formats. |

## Installation

### Download (recommended)
1. Download **Sodigi Image Sorter.exe** from [Releases](../../releases/latest)
2. Run it. No installation needed.
3. *(Optional)* Run `install.bat` to add "Open with" support in Windows.

### From source
```bash
git clone https://github.com/sodigi/sodigi-image-sorter.git
cd sodigi-image-sorter
pip install -r requirements.txt
python sodigi_image_sorter.py
```

### Build EXE yourself
```bash
pip install pyinstaller
python -m PyInstaller sodigi_image_sorter.spec -y
```

## How to use

1. **Open a folder** — drag & drop a folder onto the window, or use File > Open.
2. **Sort images** — press a NumPad key to move the current image to the mapped folder.
3. **Navigate** — arrow keys, mouse wheel, or swipe gestures.
4. **Undo** — press Backspace if you made a mistake.

### Default NumPad Layout

| Key | Folder | Key | Folder |
|-----|--------|-----|--------|
| NUM 0 | Delete | NUM 5 | Memes |
| NUM 1 | Photos | NUM 6 | Receipts |
| NUM 2 | Ideas | NUM 7 | Work |
| NUM 3 | Screenshots | NUM 8 | Home |
| NUM 4 | Documents | NUM 9 | Other |
| NUM + | (custom) | NUM - | (custom) |
| Enter | Next / Apply | Backspace | Undo |

All folder names are customizable in Settings.

### Keyboard Shortcuts

| Key | Action |
|-----|--------|
| NumPad 0-9, +, - | Sort to mapped folder |
| A-Z | Sort to letter-mapped folder |
| Delete | Delete image |
| Backspace | Undo last action |
| Enter | Next image / Apply buffer (Safe Mode) |
| Left / Right | Navigate |
| O | Open folder |
| Escape | Quit |
| Mouse wheel | Navigate |
| Swipe up/down/left/right | Touch gestures |

## Duplicate Finder

<p align="center">
  <img src="screenshots/03_duplicates.png" alt="Duplicate Finder — side-by-side comparison with similarity percentage" width="800">
</p>

1. Go to **View > Duplicate Finder**
2. Select a folder and click **Start Search**
3. Images are compared using perceptual hashing — similarity percentage shown between pairs
4. For each pair: **1** = keep left, **2** = keep right, **0** = delete both, **3** = skip

## Requirements

- Python 3.10+
- Pillow
- send2trash
- imagehash (for Duplicate Finder)
- tkinterdnd2 (optional, for drag & drop)

## License

MIT License. See [LICENSE](LICENSE).
