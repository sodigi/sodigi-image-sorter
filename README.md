# Sodigi Image Sorter

Fast image browser and organizer with NumPad sorting, touch support, safe/instant modes, and duplicate finder.

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS-lightgrey)

## What makes it different

Unlike regular image viewers, Sodigi Image Sorter is designed for **high-speed sorting**. You can process hundreds of images per minute using NumPad keys, each mapped to a destination folder. Perfect for photographers, designers, and anyone who needs to organize large image collections fast.

## Features

- **NumPad Sorting** - Each key (0-9, +, -) maps to a folder. Fully customizable names.
- **Letter Key Sorting** - Map A-Z keys to additional folders (works with any keyboard layout including Russian).
- **Two Operation Modes**:
  - *Safe Mode* (default) - Actions are buffered and previewed. Press Enter to apply all at once.
  - *Instant Mode* - Actions execute immediately for maximum speed.
- **Duplicate Finder** - Side-by-side comparison using perceptual hashing (like Awesome Duplicate Photo Finder).
- **Touch Support** - Swipe gestures with visual feedback (up=delete, down=save, left/right=navigate).
- **Fast Loading** - JPEG draft mode for instant preview of huge images (14K+ photos load in milliseconds).
- **Multi-threaded Preloading** - 4 parallel threads preload next 50 images.
- **Three Themes** - Sodigi (teal), Dark, Light.
- **Sidebar Preview** - Thumbnails of upcoming images from the same folder.
- **On-Screen Buttons** - Optional touch-friendly buttons in 3 sizes (S/M/L).
- **Sorting Options** - Sort by name, date, size, or file type.
- **Undo** - Backspace to undo moves (Safe Mode: undo before confirming).
- **Open With** - Register as Windows "Open with" handler for all image formats.
- **Settings** - Full preferences dialog with persistent JSON config.

## Installation

### From Release (recommended)
1. Download `Sodigi Image Sorter.exe` from [Releases](../../releases)
2. Run it. No installation needed.
3. (Optional) Run `install.bat` to add "Open with" support.

### From Source
```bash
pip install -r requirements.txt
python sodigi_image_sorter.py
```

### Build EXE
```bash
pip install pyinstaller
python -m PyInstaller "sodigi_image_sorter.spec" -y
```

## Default NumPad Layout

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

## Keyboard Shortcuts

| Key | Action |
|-----|--------|
| NumPad 0-9, +, - | Sort to mapped folder |
| Delete | Delete image |
| Backspace | Undo last action |
| Enter | Next image / Apply buffer (Safe Mode) |
| Left / Right Arrow | Navigate |
| O | Open folder |
| Escape | Quit |
| Mouse wheel | Navigate |
| Swipe up | Delete (touch) |
| Swipe down | Save to Pictures (touch) |
| Swipe left/right | Navigate (touch) |

## Duplicate Finder

1. Go to **View > Duplicate Finder**
2. Select a folder and click **Start Search**
3. Images are compared using perceptual hashing
4. For each pair: NUM 1 = keep left, NUM 2 = keep right, NUM 0 = delete both, NUM 3 = skip

## Requirements

- Python 3.10+
- Pillow
- send2trash
- imagehash (for Duplicate Finder)
- tkinterdnd2 (optional, for drag & drop)

## License

MIT License. See [LICENSE](LICENSE).
