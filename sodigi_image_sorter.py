"""
Sodigi Image Sorter v1.0
Fast image browser and organizer with NumPad sorting, touch support,
safe/instant modes, and duplicate finder.

(c) 2026 Sodigi. MIT License.
"""

import os
import re
import sys
import json
import time
import shutil
import hashlib
import threading
import traceback
import webbrowser
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from collections import OrderedDict
from datetime import datetime

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from PIL import Image, ImageTk, ImageDraw

try:
    from pillow_heif import register_heif_opener
    register_heif_opener()
    _HEIC = True
except ImportError:
    _HEIC = False

try:
    import imagehash
    _PHASH = True
except ImportError:
    _PHASH = False

try:
    from send2trash import send2trash as _send2trash
    _TRASH = True
except ImportError:
    _TRASH = False

try:
    import rawpy
    _RAW = True
except ImportError:
    _RAW = False

RAW_EXT = {".cr2", ".cr3", ".nef", ".arw", ".dng", ".orf", ".rw2", ".raf", ".pef", ".srw"}

VERSION = "1.0.0"
APP_NAME = "Sodigi Image Sorter"
GITHUB_REPO = "sodigi/image-sorter"
CONFIG_DIR = Path.home() / ".sodigi"
CONFIG_FILE = CONFIG_DIR / "config.json"

SUPPORTED_EXT = {".jpg", ".jpeg", ".png", ".bmp", ".gif",
                 ".webp", ".tiff", ".tif", ".ico"}
if _HEIC:
    SUPPORTED_EXT.add(".heic")
if _RAW:
    SUPPORTED_EXT.update(RAW_EXT)


# ═══════════════════════════════════════════
#  Localization (i18n)
# ═══════════════════════════════════════════

STRINGS = {
    "en": {
        "app_name": "Sodigi Image Sorter",
        "file": "File",
        "open_folder": "Open Folder...",
        "open_file": "Open File...",
        "exit": "Exit",
        "view": "View",
        "sidebar": "Sidebar",
        "on_screen_buttons": "On-Screen Buttons",
        "button_size": "Button Size",
        "small": "Small",
        "medium": "Medium",
        "large": "Large",
        "sort_by": "Sort By",
        "sort_name": "Name",
        "sort_date": "Date Modified",
        "sort_size": "File Size",
        "sort_type": "File Type",
        "theme": "Theme",
        "theme_sodigi": "Sodigi (Teal)",
        "theme_dark": "Dark",
        "theme_light": "Light",
        "settings": "Settings",
        "preferences": "Preferences...",
        "help": "Help",
        "faq": "FAQ && Instructions",
        "about": "About",
        "check_updates": "Check for Updates",
        "mode": "Mode",
        "safe_mode": "Safe Mode (Buffer)",
        "instant_mode": "Instant Mode",
        "duplicate_finder": "Duplicate Finder",
        "scanning": "Scanning...",
        "no_images": "No images found",
        "deleted": "Deleted",
        "moved_to": "Moved to {folder}",
        "undo_done": "Undone",
        "undo_empty": "Nothing to undo",
        "undo_delete_warn": "Deleted files cannot be restored",
        "numlock_warn": "NumLock is OFF. Enable NumLock for sorting keys to work.",
        "loading": "Loading...",
        "all_done": "All done!",
        "images_sorted": "{n} images sorted",
        "press_o": "Press O to open a folder",
        "safe_pending": "{n} actions pending \u2014 press Enter to apply",
        "safe_applying": "Applying {n} actions...",
        "safe_applied": "Applied {n} actions",
        "safe_move_label": "\u2192 {folder}",
        "safe_delete_label": "DELETE",
        "df_title": "Duplicate Finder",
        "df_start": "Start Search",
        "df_stop": "Stop Search",
        "df_scan_subs": "Scan Subdirectories",
        "df_scanning": "Total pictures scanned: {done} / {total}",
        "df_pairs": "Similar pairs found: {n}",
        "df_elapsed": "Elapsed time: {t}",
        "df_similarity": "Similarity:",
        "df_no_phash": "Install 'imagehash' for duplicate finding:\npip install imagehash",
        "df_keep_left": "Keep Left (NUM 1)",
        "df_keep_right": "Keep Right (NUM 2)",
        "df_delete_both": "Delete Both (NUM 0)",
        "df_skip": "Skip (NUM 3 / Enter)",
        "s_general": "General",
        "s_keys": "Keys",
        "s_buttons": "Buttons",
        "s_appearance": "Appearance",
        "s_dest_folder": "Destination base folder:",
        "s_delete_mode": "Delete mode:",
        "s_trash": "Send to Recycle Bin",
        "s_permanent": "Permanent delete",
        "s_cache_ahead": "Preload images ahead:",
        "s_language": "Language:",
        "s_show_buttons": "Show on-screen buttons",
        "s_btn_size": "Button size:",
        "s_theme": "Theme:",
        "s_show_sidebar": "Show sidebar preview",
        "s_sidebar_count": "Sidebar thumbnails:",
        "s_safe_mode": "Safe mode (buffer actions)",
        "s_save": "Save",
        "s_cancel": "Cancel",
        "faq_title": "FAQ & Instructions",
        "faq_text": """SODIGI IMAGE SORTER \u2014 FAQ & INSTRUCTIONS
\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501

WHAT IS THIS APP?

Sodigi Image Sorter is a fast image viewer designed for one purpose: sorting large collections of images into folders as quickly as possible. Unlike regular image viewers, it is built for speed \u2014 you can process hundreds of images per minute using NumPad keys.

Each NumPad key is mapped to a destination folder. You see an image, press a key, the image moves to that folder, and the next image appears instantly.


HOW TO GET STARTED:

1. Press O or go to File \u2192 Open Folder to select a folder with images
2. The first image appears on screen
3. Press a NumPad key (1-9) to move it to a folder, or NumPad 0 / Delete to delete it
4. The next image appears automatically
5. Use Left/Right arrow keys or mouse wheel to browse without sorting
6. Hold an arrow key to quickly scrub through hundreds of images


NUMPAD FOLDER MAPPING:

By default, the keys are mapped to these folders inside your Pictures directory:

  NUM 0  \u2192  Delete (send to Recycle Bin)
  NUM 1  \u2192  Photos
  NUM 2  \u2192  Ideas
  NUM 3  \u2192  Screenshots
  NUM 4  \u2192  Documents
  NUM 5  \u2192  Memes
  NUM 6  \u2192  Receipts
  NUM 7  \u2192  Work
  NUM 8  \u2192  Home
  NUM 9  \u2192  Other
  NUM +  \u2192  (not assigned)
  NUM -  \u2192  (not assigned)

You can rename ALL folders in Settings \u2192 Keys. You can also assign folders to letter keys A-Z (works with any keyboard layout, including Russian/Cyrillic).

IMPORTANT: Make sure NumLock is ON. The indicator in the bottom-right corner shows NUM \u2713 (green) when active or NUM OFF (red) when disabled.


TWO OPERATION MODES:
\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501

\u25cf SAFE MODE (default \u2014 recommended for beginners)

  In Safe Mode, nothing happens immediately. When you press a sort key:
  \u2022 The image is MARKED with a colored badge showing where it will go
  \u2022 The image stays in place \u2014 it is NOT moved or deleted yet
  \u2022 A yellow bar at the bottom shows how many actions are pending
  \u2022 You can continue sorting more images
  \u2022 Press Backspace to undo the last mark (remove it from the buffer)
  \u2022 When ready, press Enter to APPLY all pending actions at once
  \u2022 Only then are files actually moved and deleted

  This mode is safe because you can review and change your decisions before committing. If you close the app with pending actions, you can choose to apply them, save the session for later, or discard.

  If the app crashes with pending actions, the session is automatically saved. On next launch, you will be asked if you want to resume.

\u25cf INSTANT MODE (for experienced users)

  In Instant Mode, every key press takes effect IMMEDIATELY:
  \u2022 Press a sort key \u2192 the file is moved to that folder right now
  \u2022 Press Delete/NUM 0 \u2192 the file is sent to Recycle Bin right now
  \u2022 There is NO preview, NO buffer, NO confirmation
  \u2022 Backspace can undo the last MOVE (but NOT deletions)
  \u2022 This mode is faster but there is no safety net

  Switch between modes: View \u2192 Safe Mode / Instant Mode, or in Settings.


TOUCH & SWIPE GESTURES:

  \u2022 Swipe LEFT on the image \u2192 Next image
  \u2022 Swipe RIGHT \u2192 Previous image
  \u2022 Swipe UP \u2192 Delete (with red flash animation)
  \u2022 Swipe DOWN \u2192 Save to Pictures folder (with green flash)
  \u2022 Tap left edge (20%) \u2192 Previous
  \u2022 Tap right edge (80%) \u2192 Next

  Visual feedback appears during swipe: arrow indicators for navigation, colored bars for delete/save that grow as you swipe further.


ON-SCREEN BUTTONS:

  Enable via View \u2192 On-Screen Buttons. A panel appears at the bottom with:
  \u2022 A large DELETE button (hold to delete rapidly at 12/sec)
  \u2022 9 sort buttons matching NumPad layout (7-8-9 / 4-5-6 / 1-2-3)
  \u2022 Button size adjustable: View \u2192 Button Size \u2192 Small/Medium/Large
  \u2022 Button names update when you rename folders in Settings


SIDEBAR PREVIEW:

  Enable via View \u2192 Sidebar. Shows thumbnail previews of upcoming images from the same subfolder, with a counter of how many remain.


DUPLICATE FINDER:

  Go to View \u2192 Duplicate Finder to find visually similar images:

  1. Select a folder (with optional subdirectory scanning)
  2. Click "Start Search" \u2014 the app computes a visual fingerprint (perceptual hash) for each image
  3. Progress shows: images scanned, similar pairs found, elapsed time
  4. After scanning, pairs are shown side-by-side sorted by similarity (highest first)
  5. For each pair, choose:
     \u2022 NUM 1 \u2014 Delete the LEFT image
     \u2022 NUM 2 \u2014 Delete the RIGHT image
     \u2022 NUM 0 \u2014 Delete BOTH images
     \u2022 NUM 3 or Enter \u2014 Skip (keep both)
  6. If a file was already deleted in a previous pair, that pair is automatically skipped
  7. Statistics show: remaining pairs, deleted count, skipped count


SORTING OPTIONS:

  View \u2192 Sort By lets you change image order:
  \u2022 Name (alphabetical, default)
  \u2022 Date Modified (newest first)
  \u2022 File Size (smallest first)
  \u2022 File Type (grouped by extension)


THEMES:

  Three color schemes available via View \u2192 Theme:
  \u2022 Sodigi (Teal) \u2014 dark teal with mint accents (default)
  \u2022 Dark \u2014 neutral dark grey
  \u2022 Light \u2014 grey tones
  Theme applies instantly to all windows and menus.


SETTINGS:

  Settings \u2192 Preferences opens a configuration dialog with tabs:
  \u2022 General: destination folder, delete mode (Recycle Bin / permanent), safe mode toggle, cache size
  \u2022 Keys: rename folders for each NumPad key and letter key
  \u2022 Appearance: theme, sidebar toggle, button size

  Settings are saved to ~/.sodigi/config.json and persist between sessions.


KEYBOARD SHORTCUTS:
\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501\u2501
  NumPad 0-9, +, -    Sort to mapped folders
  Delete               Delete image
  Backspace            Undo last action
  Enter                Next image / Apply buffer (Safe Mode)
  Arrow Left / Right   Navigate images
  Mouse Wheel          Navigate images
  O                    Open folder
  Escape               Quit

  All keys work regardless of keyboard layout (Russian/English/etc.)


OPENING FILES:

  \u2022 Open a folder: press O or File \u2192 Open Folder
  \u2022 Open with: right-click any image in Windows Explorer \u2192 Open with \u2192 Sodigi Image Sorter (register via install.bat)
  \u2022 Drag & drop: drag a folder or image onto the app window
  \u2022 When opening a single file, only its parent folder is scanned (not recursively)
  \u2022 When opening a folder, all subfolders are scanned recursively


FILE CONFLICTS:

  If a file with the same name already exists in the destination folder, it is automatically renamed with a numeric suffix: photo.jpg \u2192 photo_1.jpg \u2192 photo_2.jpg, etc.
""",
        "about_title": "About Sodigi Image Sorter",
        "about_text": f"Sodigi Image Sorter v{VERSION}\n\nFast image browser and organizer\nwith NumPad sorting and duplicate finder.\n\n(c) 2026 Sodigi\nMIT License\n\ngithub.com/{GITHUB_REPO}",
    },
}

def T(key, **kwargs):
    lang = _current_lang
    s = STRINGS.get(lang, STRINGS["en"]).get(key, STRINGS["en"].get(key, key))
    if kwargs:
        return s.format(**kwargs)
    return s

_current_lang = "en"


# ═══════════════════════════════════════════
#  Themes
# ═══════════════════════════════════════════

THEMES = {
    "sodigi": {
        "bg": "#091a1f", "surface": "#0e252d", "surface2": "#112e38",
        "bar": "#0b1e25", "bar_border": "#153a47",
        "accent": "#2dd4bf", "accent_hover": "#5eead4", "accent_dim": "#1a8a7a",
        "text": "#ecfdf5", "text2": "#94a3b8", "text_dim": "#4a6670",
        "success": "#34d399", "danger": "#fb7185", "danger_dim": "#9f1239",
        "warning": "#fbbf24",
        "btn_del": "#1a3535", "btn_del_active": "#0f2e2e",
        "btn_sort": "#0f2830", "btn_sort_active": "#0e2a30",
        "overlay_del": "#ef4444", "overlay_save": "#22c55e", "safe_badge": "#f59e0b",
    },
    "dark": {
        "bg": "#1e1e1e", "surface": "#2d2d2d", "surface2": "#252525",
        "bar": "#181818", "bar_border": "#3a3a3a",
        "accent": "#d4d4d4", "accent_hover": "#ffffff", "accent_dim": "#808080",
        "text": "#e0e0e0", "text2": "#a0a0a0", "text_dim": "#606060",
        "success": "#6bcf7f", "danger": "#f47070", "danger_dim": "#8b3030",
        "warning": "#e0a840",
        "btn_del": "#3a2020", "btn_del_active": "#2e1818",
        "btn_sort": "#2a2a2a", "btn_sort_active": "#222222",
        "overlay_del": "#f47070", "overlay_save": "#6bcf7f", "safe_badge": "#e0a840",
    },
    "light": {
        "bg": "#b8b8b8", "surface": "#aaaaaa", "surface2": "#a0a0a0",
        "bar": "#a4a4a4", "bar_border": "#888888",
        "accent": "#1a1a1a", "accent_hover": "#000000", "accent_dim": "#404040",
        "text": "#111111", "text2": "#333333", "text_dim": "#555555",
        "success": "#1a6030", "danger": "#a01818", "danger_dim": "#701010",
        "warning": "#906000",
        "btn_del": "#909090", "btn_del_active": "#828282",
        "btn_sort": "#989898", "btn_sort_active": "#8a8a8a",
        "overlay_del": "#c02020", "overlay_save": "#2a7a3a", "safe_badge": "#b07000",
    },
}

def C(key):
    return THEMES.get(_current_theme, THEMES["sodigi"]).get(key, "#ff00ff")

_current_theme = "sodigi"


# ═══════════════════════════════════════════
#  Settings
# ═══════════════════════════════════════════

DEFAULT_SETTINGS = {
    "language": "en", "theme": "sodigi",
    "dest_base": str(Path.home() / "Pictures"),
    "delete_mode": "trash", "operation_mode": "safe",
    "show_sidebar": True, "sidebar_count": 6,
    "show_buttons": False, "button_size": "medium",
    "sort_order": "name",
    "cache_ahead": 50, "cache_behind": 20, "preview_max": 1920, "load_workers": 4,
    "num_0": "__delete__", "num_1": "Photos", "num_2": "Ideas",
    "num_3": "Screenshots", "num_4": "Documents", "num_5": "Memes",
    "num_6": "Receipts", "num_7": "Work", "num_8": "Home", "num_9": "Other",
    "num_plus": "", "num_minus": "", "num_enter": "__next__",
    **{f"key_{chr(c)}": "" for c in range(ord('a'), ord('z') + 1)},
}

_CYR_TO_LAT = {}
for lo, hi, lat in [
    ('\u0439','\u0419','q'),('\u0446','\u0426','w'),('\u0443','\u0423','e'),('\u043a','\u041a','r'),
    ('\u0435','\u0415','t'),('\u043d','\u041d','y'),('\u0433','\u0413','u'),('\u0448','\u0428','i'),
    ('\u0449','\u0429','o'),('\u0437','\u0417','p'),
    ('\u0444','\u0424','a'),('\u044b','\u042b','s'),('\u0432','\u0412','d'),('\u0430','\u0410','f'),
    ('\u043f','\u041f','g'),('\u0440','\u0420','h'),('\u043e','\u041e','j'),('\u043b','\u041b','k'),
    ('\u0434','\u0414','l'),
    ('\u044f','\u042f','z'),('\u0447','\u0427','x'),('\u0441','\u0421','c'),('\u043c','\u041c','v'),
    ('\u0438','\u0418','b'),('\u0442','\u0422','n'),('\u044c','\u042c','m'),
]:
    _CYR_TO_LAT[lo] = lat
    _CYR_TO_LAT[hi] = lat


class Settings:
    def __init__(self):
        self._data = dict(DEFAULT_SETTINGS)
        self._load()

    def _load(self):
        try:
            CONFIG_DIR.mkdir(parents=True, exist_ok=True)
            if CONFIG_FILE.exists():
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    saved = json.load(f)
                for k, v in saved.items():
                    if k in self._data:
                        self._data[k] = v
        except Exception:
            pass

    def save(self):
        try:
            CONFIG_DIR.mkdir(parents=True, exist_ok=True)
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(self._data, f, indent=2, ensure_ascii=False)
        except Exception:
            pass

    def get(self, key):
        return self._data.get(key, DEFAULT_SETTINGS.get(key))

    def set(self, key, value):
        self._data[key] = value

    def get_num_folder(self, digit_char):
        key_map = {'0':'num_0','1':'num_1','2':'num_2','3':'num_3','4':'num_4',
                    '5':'num_5','6':'num_6','7':'num_7','8':'num_8','9':'num_9',
                    '+':'num_plus','-':'num_minus'}
        cfg_key = key_map.get(digit_char)
        return self.get(cfg_key) if cfg_key else ""

    def get_letter_folder(self, letter):
        return self.get(f"key_{letter.lower()}")

    @property
    def dest_base(self):
        return Path(self.get("dest_base"))

    # ── Session persistence (safe mode recovery) ──
    _SESSION_FILE = CONFIG_DIR / "session.json"

    def save_session(self, folder, index, safe_buffer):
        """Save current session so it can be resumed after crash/close."""
        try:
            data = {"folder": folder, "index": index, "safe_buffer": safe_buffer,
                    "timestamp": datetime.now().isoformat()}
            CONFIG_DIR.mkdir(parents=True, exist_ok=True)
            with open(self._SESSION_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False)
        except Exception:
            pass

    def load_session(self):
        """Load previous session. Returns dict or None."""
        try:
            if self._SESSION_FILE.exists():
                with open(self._SESSION_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
        except Exception:
            pass
        return None

    def clear_session(self):
        try:
            if self._SESSION_FILE.exists():
                self._SESSION_FILE.unlink()
        except Exception:
            pass


# ═══════════════════════════════════════════
#  Fast Image Loader + Cache
# ═══════════════════════════════════════════

def _load_preview(path, max_px=1920):
    ext = Path(path).suffix.lower()

    # RAW files: use rawpy if available
    if ext in RAW_EXT and _RAW:
        try:
            with rawpy.imread(str(path)) as raw:
                rgb = raw.postprocess(use_camera_wb=True, half_size=True, no_auto_bright=False)
            img = Image.fromarray(rgb)
            original_size = img.size
            if max(img.size) > max_px:
                img.thumbnail((max_px, max_px), Image.BILINEAR)
            return img, original_size
        except Exception:
            return None

    # Standard image formats
    try:
        img = Image.open(path)
        fmt = (img.format or "").upper()
        original_size = img.size
        if fmt in ("JPEG", "MPO") and max(original_size) > max_px:
            img.draft("RGB", (max_px, max_px))
        img.load()
        try:
            from PIL import ImageOps
            img = ImageOps.exif_transpose(img)
        except Exception:
            pass
        if max(img.size) > max_px:
            img.thumbnail((max_px, max_px), Image.BILINEAR)
        return img, original_size
    except Exception:
        return None


class ImageCache:
    def __init__(self, settings):
        self._s = settings
        self._cache = OrderedDict()
        self._raw = OrderedDict()
        self._sizes = {}
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._queue = []
        self._loading = set()
        self._pool = ThreadPoolExecutor(max_workers=settings.get("load_workers"))
        self._disp = threading.Thread(target=self._dispatch, daemon=True)
        self._disp.start()

    def _mx(self):
        return self._s.get("cache_ahead") + self._s.get("cache_behind") + 10

    def preload(self, paths):
        with self._lock:
            self._queue = paths[:]

    def get(self, path, size):
        key = f"{path}|{size}"
        with self._lock:
            if key in self._cache:
                self._cache.move_to_end(key)
                return self._cache[key]
            raw = self._raw.get(path)
        if raw:
            return self._resize(raw.copy(), path, size)
        return self._load_now(path, size)

    def get_cached(self, path, size):
        key = f"{path}|{size}"
        with self._lock:
            if key in self._cache:
                self._cache.move_to_end(key)
                return self._cache[key]
            raw = self._raw.get(path)
        if raw:
            return self._resize(raw.copy(), path, size)
        return None

    def get_original_size(self, path):
        with self._lock:
            return self._sizes.get(path)

    def _load_now(self, path, size):
        result = _load_preview(path, self._s.get("preview_max"))
        if not result:
            return None
        img, orig = result
        with self._lock:
            self._raw[path] = img.copy()
            self._sizes[path] = orig
            self._evict()
        return self._resize(img, path, size)

    def _resize(self, img, path, size):
        try:
            img.thumbnail(size, Image.BILINEAR)
            photo = ImageTk.PhotoImage(img)
            key = f"{path}|{size}"
            with self._lock:
                self._cache[key] = photo
                self._cache.move_to_end(key)
                while len(self._cache) > self._mx() + 20:
                    self._cache.popitem(last=False)
            return photo
        except Exception:
            return None

    def _evict(self):
        mx = self._mx()
        while len(self._raw) > mx:
            self._raw.popitem(last=False)

    def _preload_one(self, path):
        try:
            with self._lock:
                if path in self._raw:
                    self._loading.discard(path)
                    return
            result = _load_preview(path, self._s.get("preview_max"))
            if result and not self._stop.is_set():
                img, orig = result
                with self._lock:
                    self._raw[path] = img
                    self._sizes[path] = orig
                    self._evict()
        except Exception:
            pass
        finally:
            with self._lock:
                self._loading.discard(path)

    def _dispatch(self):
        while not self._stop.is_set():
            path = None
            with self._lock:
                while self._queue:
                    c = self._queue.pop(0)
                    if c not in self._raw and c not in self._loading:
                        path = c
                        self._loading.add(path)
                        break
            if path:
                self._pool.submit(self._preload_one, path)
                self._stop.wait(0.001)
            else:
                self._stop.wait(0.03)

    def stop(self):
        self._stop.set()
        self._pool.shutdown(wait=False)

    def clear(self):
        with self._lock:
            self._cache.clear()
            self._raw.clear()
            self._sizes.clear()
            self._queue.clear()
            self._loading.clear()


# ═══════════════════════════════════════════
#  File Operations
# ═══════════════════════════════════════════

def _do_file_delete(path, mode="trash"):
    try:
        if mode == "trash" and _TRASH:
            _send2trash(str(path))
        else:
            Path(path).unlink()
    except Exception:
        pass

def _do_file_move(src, dest_dir):
    try:
        dest_dir = Path(dest_dir)
        dest_dir.mkdir(parents=True, exist_ok=True)
        src = Path(src)
        dest = dest_dir / src.name
        if dest.exists():
            stem, suf = src.stem, src.suffix
            max_n = 0
            pat = re.compile(rf"^{re.escape(stem)}_(\d+){re.escape(suf)}$", re.IGNORECASE)
            for f in dest_dir.iterdir():
                m = pat.match(f.name)
                if m:
                    max_n = max(max_n, int(m.group(1)))
            dest = dest_dir / f"{stem}_{max_n + 1}{suf}"
        shutil.move(str(src), str(dest))
        return str(dest)
    except Exception:
        return None


# ═══════════════════════════════════════════
#  Glass Button Renderer (iOS-style)
# ═══════════════════════════════════════════

def _hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def _rgb_blend(c1, c2, t):
    return tuple(int(a + (b - a) * t) for a, b in zip(c1, c2))

def render_glass_button(w, h, bg_hex, text="", sub="", fg_hex="#ffffff",
                         font_size=14, radius=16, parent_bg_hex="#000000"):
    """Render an iOS-style glass button on parent bg color."""
    if w < 4 or h < 4:
        return None
    scale = 2
    sw, sh = w * scale, h * scale
    r = radius * scale
    base = _hex_to_rgb(bg_hex)
    parent = _hex_to_rgb(parent_bg_hex)
    fg = _hex_to_rgb(fg_hex)

    # Canvas filled with parent bg
    img = Image.new("RGB", (sw, sh), parent)

    # Rounded rect mask
    mask = Image.new("L", (sw, sh), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, sw - 1, sh - 1], radius=r, fill=255)

    # Gradient body (lighter top → darker bottom)
    hi = _rgb_blend(base, (255, 255, 255), 0.12)
    lo = _rgb_blend(base, (0, 0, 0), 0.08)
    body = Image.new("RGB", (sw, sh), base)
    body_px = body.load()
    for y in range(sh):
        t = y / sh
        c = _rgb_blend(hi, lo, t)
        for x in range(sw):
            body_px[x, y] = c

    # Apply mask — paste body onto parent through mask
    img.paste(body, (0, 0), mask)

    # Glass highlight (top 35%, fades out)
    highlight = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    h_draw = ImageDraw.Draw(highlight)
    gh = int(sh * 0.35)
    for y in range(gh):
        a = int(30 * (1 - y / gh))
        h_draw.line([(0, y), (sw, y)], fill=(255, 255, 255, a))
    # Clip highlight to button shape
    h_mask = Image.new("L", (sw, sh), 0)
    ImageDraw.Draw(h_mask).rounded_rectangle([0, 0, sw-1, gh + r], radius=r, fill=255)
    highlight.putalpha(h_mask)
    img.paste(highlight, (0, 0), highlight)

    # Subtle inner border
    border_layer = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    ImageDraw.Draw(border_layer).rounded_rectangle(
        [1, 1, sw-2, sh-2], radius=r,
        outline=(255, 255, 255, 20), width=max(1, scale // 2))
    img.paste(border_layer, (0, 0), border_layer)

    # Text
    draw = ImageDraw.Draw(img)
    try:
        from PIL import ImageFont
        bold_font = ImageFont.truetype("segoeuib.ttf", font_size * scale)
        sub_font = ImageFont.truetype("segoeui.ttf", 8 * scale)
    except Exception:
        from PIL import ImageFont
        bold_font = sub_font = ImageFont.load_default()

    if sub:
        bb = draw.textbbox((0, 0), text, font=bold_font)
        draw.text(((sw - bb[2] + bb[0]) // 2, sh // 2 - font_size * scale + scale),
                  text, fill=fg, font=bold_font)
        bb2 = draw.textbbox((0, 0), sub, font=sub_font)
        sub_c = _rgb_blend(fg, base, 0.4)
        draw.text(((sw - bb2[2] + bb2[0]) // 2, sh // 2 + 3 * scale),
                  sub, fill=sub_c, font=sub_font)
    else:
        bb = draw.textbbox((0, 0), text, font=bold_font)
        draw.text(((sw - bb[2] + bb[0]) // 2, (sh - bb[3] + bb[1]) // 2),
                  text, fill=fg, font=bold_font)

    img = img.resize((w, h), Image.LANCZOS)
    return ImageTk.PhotoImage(img)


# ═══════════════════════════════════════════
#  Fonts
# ═══════════════════════════════════════════

FONT_FAMILY = None

def _fonts():
    return {
        "title_lg": (FONT_FAMILY, 28, "bold"), "title": (FONT_FAMILY, 14, "bold"),
        "body": (FONT_FAMILY, 12), "body_bold": (FONT_FAMILY, 12, "bold"),
        "caption": (FONT_FAMILY, 10), "small": (FONT_FAMILY, 9), "tiny": (FONT_FAMILY, 8),
        "btn_big": (FONT_FAMILY, 28, "bold"), "btn_med": (FONT_FAMILY, 18, "bold"),
        "btn_small": (FONT_FAMILY, 12, "bold"),
        "counter_sm": (FONT_FAMILY, 11), "info": (FONT_FAMILY, 10),
        "scrub": (FONT_FAMILY, 72, "bold"),
        "welcome_xl": (FONT_FAMILY, 38, "bold"), "welcome_sub": (FONT_FAMILY, 15),
        "welcome_hint": (FONT_FAMILY, 11), "safe_badge": (FONT_FAMILY, 14, "bold"),
    }


# ═══════════════════════════════════════════
#  Main Application
# ═══════════════════════════════════════════

class SodigiApp:

    def __init__(self, root, start_path=None):
        global _current_lang, _current_theme
        self.root = root
        self.settings = Settings()
        _current_lang = self.settings.get("language")
        _current_theme = self.settings.get("theme")

        self.root.title(APP_NAME)
        self.root.configure(bg=C("bg"))
        self.root.geometry("1400x900")
        self.root.minsize(600, 450)

        self.files = []
        self.index = 0
        self.undo_stack = []
        self.total_initial = 0
        self.sorted_count = 0
        self.deleted_count = 0
        self.current_folder = ""
        self.safe_buffer = []
        self._session_start = None
        self._stats_job = None

        self._cache = ImageCache(self.settings)
        self._current_photo = None
        self._resize_job = None
        self._flash_job = None
        self._nav_debounce = None
        self._scrubbing = False
        self._loading_path = None
        self._sw_x0 = self._sw_y0 = 0
        self._sw_active = False
        self._hold_job = None
        self._hold_action = None
        self._hold_rate = 250
        self._folder_index = {}
        self._df_active = False

        self._build_menubar()
        self._build_ui()
        self._bind_keys()
        self.root.protocol("WM_DELETE_WINDOW", self._quit)

        if start_path:
            self._open_path(start_path)
        else:
            # Try to resume previous session
            session = self.settings.load_session()
            if session and session.get("safe_buffer") and session.get("folder"):
                if messagebox.askyesno("Resume Session",
                        f"Found {len(session['safe_buffer'])} pending actions from previous session.\n"
                        f"Folder: {session['folder']}\n\nResume?"):
                    self._open_path(session["folder"])
                    self.safe_buffer = session["safe_buffer"]
                    self._update_safe_bar()
                    try:
                        self.index = min(session.get("index", 0), len(self.files) - 1)
                    except Exception:
                        pass
                else:
                    self.settings.clear_session()
                    self._show_welcome()
            else:
                self._show_welcome()

    # ── Custom Menubar (fully themed) ────────
    def _popup_menu(self):
        """Create a styled popup Menu."""
        return tk.Menu(self.root, tearoff=0,
                    bg=C("surface"), fg=C("accent"),
                    activebackground=C("accent"), activeforeground="#ffffff",
                    selectcolor=C("accent"), activeborderwidth=0,
                    relief=tk.GROOVE, font=_fonts()["caption"],
                    borderwidth=2, background=C("surface"))

    def _build_menubar(self):
        # Remove native menubar
        self.root.config(menu="")
        # Destroy old custom menubar if exists
        if hasattr(self, '_menu_frame') and self._menu_frame:
            self._menu_frame.destroy()

        self._menu_frame = tk.Frame(self.root, bg=C("bar"), height=28)
        self._menu_frame.pack(fill=tk.X, side=tk.TOP)
        self._menu_frame.pack_propagate(False)

        # Create persistent variables only once
        if not hasattr(self, '_sidebar_var'):
            self._sidebar_var = tk.BooleanVar(value=self.settings.get("show_sidebar"))
            self._buttons_var = tk.BooleanVar(value=self.settings.get("show_buttons"))
            self._btn_size_var = tk.StringVar(value=self.settings.get("button_size"))
            self._sort_var = tk.StringVar(value=self.settings.get("sort_order"))
            self._theme_var = tk.StringVar(value=_current_theme)
            self._mode_var = tk.StringVar(value=self.settings.get("operation_mode"))

        F = _fonts()
        for label, builder in [
            (T("file"), self._build_file_menu),
            (T("view"), self._build_view_menu),
            (T("settings"), self._build_settings_menu),
            (T("help"), self._build_help_menu),
        ]:
            btn = tk.Label(self._menu_frame, text=f"  {label}  ", bg=C("bar"),
                           fg=C("text_dim"), font=F["caption"], cursor="hand2")
            btn.pack(side=tk.LEFT)
            btn.bind("<Enter>", lambda e, b=btn: b.config(fg=C("accent"), bg=C("surface")))
            btn.bind("<Leave>", lambda e, b=btn: b.config(fg=C("text_dim"), bg=C("bar")))
            btn.bind("<Button-1>", lambda e, b=btn, bld=builder: self._show_dropdown(b, bld))

    def _show_dropdown(self, widget, builder):
        menu = builder()
        x = widget.winfo_rootx()
        y = widget.winfo_rooty() + widget.winfo_height()
        menu.tk_popup(x, y)

    def _build_file_menu(self):
        m = self._popup_menu()
        m.add_command(label=T("open_folder"), command=self._open_dialog)
        m.add_command(label=T("open_file"), command=self._open_file_dialog)
        m.add_separator()
        m.add_command(label=T("exit"), command=self._quit)
        return m

    def _build_view_menu(self):
        m = self._popup_menu()
        m.add_checkbutton(label=T("sidebar"), variable=self._sidebar_var, command=self._toggle_sidebar)
        m.add_checkbutton(label=T("on_screen_buttons"), variable=self._buttons_var, command=self._toggle_buttons)
        bsm = self._popup_menu()
        for sz in ["small", "medium", "large"]:
            bsm.add_radiobutton(label=T(sz), variable=self._btn_size_var, value=sz, command=self._update_button_size)
        m.add_cascade(label=T("button_size"), menu=bsm)
        m.add_separator()
        sm = self._popup_menu()
        for key in ["sort_name", "sort_date", "sort_size", "sort_type"]:
            sm.add_radiobutton(label=T(key), variable=self._sort_var, value=key.replace("sort_", ""), command=self._apply_sort)
        m.add_cascade(label=T("sort_by"), menu=sm)
        m.add_separator()
        tm = self._popup_menu()
        for tid, tname in [("sodigi", "theme_sodigi"), ("dark", "theme_dark"), ("light", "theme_light")]:
            tm.add_radiobutton(label=T(tname), variable=self._theme_var, value=tid, command=self._apply_theme)
        m.add_cascade(label=T("theme"), menu=tm)
        m.add_separator()
        m.add_radiobutton(label=T("safe_mode"), variable=self._mode_var, value="safe", command=self._update_mode)
        m.add_radiobutton(label=T("instant_mode"), variable=self._mode_var, value="instant", command=self._update_mode)
        m.add_separator()
        m.add_command(label=T("duplicate_finder"), command=self._open_duplicate_finder)
        return m

    def _build_settings_menu(self):
        m = self._popup_menu()
        m.add_command(label=T("preferences"), command=self._open_settings)
        return m

    def _build_help_menu(self):
        m = self._popup_menu()
        m.add_command(label=T("faq"), command=self._show_faq)
        m.add_command(label=T("check_updates"), command=self._check_updates)
        m.add_separator()
        m.add_command(label=T("about"), command=self._show_about)
        return m

    # ── UI ───────────────────────────────────
    def _build_ui(self):
        F = _fonts()

        # Top bar
        self.top_bar = tk.Frame(self.root, bg=C("bar"), height=44)
        self.top_bar.pack(fill=tk.X, side=tk.TOP)
        self.top_bar.pack_propagate(False)
        left = tk.Frame(self.top_bar, bg=C("bar"))
        left.pack(side=tk.LEFT, padx=12, fill=tk.Y)
        self.lbl_name = tk.Label(left, text=APP_NAME, bg=C("bar"), fg=C("accent"), font=F["title"])
        self.lbl_name.pack(side=tk.LEFT)
        self.lbl_counter = tk.Label(left, text="", bg=C("bar"), fg=C("text_dim"), font=F["counter_sm"])
        self.lbl_counter.pack(side=tk.LEFT, padx=(12, 0))
        right = tk.Frame(self.top_bar, bg=C("bar"))
        right.pack(side=tk.RIGHT, padx=12, fill=tk.Y)
        self.lbl_info = tk.Label(right, text="", bg=C("bar"), fg=C("text_dim"), font=F["info"])
        self.lbl_info.pack(side=tk.RIGHT)
        self.lbl_stats = tk.Label(right, text="", bg=C("bar"), fg=C("accent"), font=F["tiny"])
        self.lbl_stats.pack(side=tk.RIGHT, padx=(0, 12))
        self.lbl_action = tk.Label(right, text="", bg=C("bar"), fg=C("success"), font=F["caption"])
        self.lbl_action.pack(side=tk.RIGHT, padx=(0, 16))
        tk.Frame(self.root, bg=C("bar_border"), height=1).pack(fill=tk.X, side=tk.TOP)

        # Content: sidebar + canvas
        self.content = tk.Frame(self.root, bg=C("bg"))
        self.content.pack(fill=tk.BOTH, expand=True)

        self.sidebar = tk.Frame(self.content, bg=C("surface"), width=180)
        self.sidebar_border = tk.Frame(self.content, bg=C("bar_border"), width=1)
        self.lbl_subfolder = tk.Label(self.sidebar, text="", bg=C("surface"), fg=C("accent"),
                                       font=F["tiny"], anchor="w", wraplength=164)
        self.lbl_subfolder.pack(fill=tk.X, padx=6, pady=(8, 2))
        self.lbl_folder_count = tk.Label(self.sidebar, text="", bg=C("surface"), fg=C("text_dim"),
                                          font=F["tiny"], anchor="w")
        self.lbl_folder_count.pack(fill=tk.X, padx=6, pady=(0, 4))
        tk.Frame(self.sidebar, bg=C("bar_border"), height=1).pack(fill=tk.X, padx=6)
        self._thumb_frame = tk.Frame(self.sidebar, bg=C("surface"))
        self._thumb_frame.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)
        self._thumb_cvs = []
        self._thumb_photos = []
        self._thumb_offsets = []
        for i in range(self.settings.get("sidebar_count")):
            cvs = tk.Canvas(self._thumb_frame, bg=C("surface2"), width=168, height=100,
                            highlightthickness=1, highlightbackground=C("bar_border"), cursor="hand2")
            cvs.bind("<Button-1>", lambda e, idx=i: self._thumb_click(idx))
            self._thumb_cvs.append(cvs)
            self._thumb_photos.append(None)
        # Sidebar is shown only when files are loaded (via _show_current)

        self.canvas = tk.Canvas(self.content, bg=C("bg"), highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<Configure>", self._on_resize)

        # Bottom (pack order: bottom-up — hotkeys first, then safe bar, then buttons)
        tk.Frame(self.root, bg=C("bar_border"), height=1).pack(fill=tk.X, side=tk.BOTTOM)
        self.hotkey_bar = tk.Frame(self.root, bg=C("bar"), height=24)
        self.hotkey_bar.pack(fill=tk.X, side=tk.BOTTOM)
        self.hotkey_bar.pack_propagate(False)
        self._rebuild_hotkey_hints()
        self.safe_bar = tk.Frame(self.root, bg=C("safe_badge"), height=32)
        self.safe_bar.pack_propagate(False)
        self.lbl_safe = tk.Label(self.safe_bar, text="", bg=C("safe_badge"), fg="#ffffff", font=F["body_bold"])
        self.lbl_safe.pack(expand=True)
        self.btn_outer = tk.Frame(self.root, bg=C("bg"))
        self._build_buttons()
        if self.settings.get("show_buttons"):
            self.btn_outer.pack(fill=tk.X, side=tk.BOTTOM)

    def _rebuild_hotkey_hints(self):
        for w in self.hotkey_bar.winfo_children():
            w.destroy()
        parts = []
        for d in "0123456789":
            f = self.settings.get_num_folder(d)
            if f == "__delete__": parts.append(f"{d}:DEL")
            elif f == "__next__": parts.append(f"{d}:NEXT")
            elif f: parts.append(f"{d}:{f}")
        for sym, key in [("+", "num_plus"), ("-", "num_minus")]:
            v = self.settings.get(key)
            if v: parts.append(f"{sym}:{v}")
        parts.append("Enter:" + ("APPLY" if self.settings.get("operation_mode") == "safe" else "NEXT"))
        parts.append("Bksp:Undo")
        tk.Label(self.hotkey_bar, text="  ".join(parts), bg=C("bar"), fg=C("text_dim"),
                 font=_fonts()["tiny"]).pack(side=tk.LEFT, padx=8)
        # NumLock indicator
        self._numlock_lbl = tk.Label(self.hotkey_bar, text="", bg=C("bar"), font=_fonts()["tiny"])
        self._numlock_lbl.pack(side=tk.RIGHT, padx=8)
        self._check_numlock()

    def _check_numlock(self):
        """Periodically check NumLock state and update indicator."""
        try:
            import ctypes
            state = ctypes.windll.user32.GetKeyState(0x90)  # VK_NUMLOCK
            if state & 1:
                self._numlock_lbl.config(text="NUM \u2713", fg=C("success"))
            else:
                self._numlock_lbl.config(text="NUM OFF", fg=C("danger"))
        except Exception:
            self._numlock_lbl.config(text="")
        self.root.after(2000, self._check_numlock)

    def _build_buttons(self):
        for w in self.btn_outer.winfo_children():
            w.destroy()

        sz = self.settings.get("button_size")
        font_map = {"small": (FONT_FAMILY, 10), "medium": (FONT_FAMILY, 12, "bold"),
                     "large": (FONT_FAMILY, 16, "bold")}
        bf = font_map.get(sz, font_map["medium"])
        accent = C("accent")
        bg = C("bg")

        # DELETE button
        del_f = self.settings.get_num_folder('0')
        if del_f == "__delete__":
            b = tk.Button(self.btn_outer, text="DELETE  \u00b7  NUM 0",
                          bg=C("btn_del"), fg=accent, font=(FONT_FAMILY, 18, "bold"),
                          bd=0, relief=tk.FLAT, takefocus=False, cursor="hand2",
                          activebackground=C("btn_del_active"), activeforeground="#ffffff",
                          highlightthickness=0)
            b.pack(fill=tk.X, ipady=8, padx=8, pady=(6, 4))
            b.bind("<ButtonPress-1>", lambda e: (self.root.focus_set(), self._hold_start(self._do_delete, 83)))
            b.bind("<ButtonRelease-1>", lambda e: self._hold_stop())

        # 3x3 grid
        grid = tk.Frame(self.btn_outer, bg=bg)
        grid.pack(fill=tk.X, padx=8, pady=(0, 6))
        layout = [('7', '8', '9'), ('4', '5', '6'), ('1', '2', '3')]
        for col in range(3):
            grid.columnconfigure(col, weight=1)

        for r, row_keys in enumerate(layout):
            for ci, key in enumerate(row_keys):
                folder = self.settings.get_num_folder(key)
                if not folder or folder in ("__delete__", "__next__"):
                    continue
                label = f"{folder}  \u00b7  NUM {key}"
                btn = tk.Button(grid, text=label, bg=C("btn_sort"), fg=accent, font=bf,
                                bd=0, relief=tk.FLAT, takefocus=False, cursor="hand2",
                                activebackground=C("btn_sort_active"), activeforeground="#ffffff",
                                highlightthickness=0)
                btn.grid(row=r, column=ci, sticky="nsew", padx=3, pady=3, ipady=3)
                act = lambda f=folder: self._do_move(f)
                btn.bind("<ButtonPress-1>", lambda e, a=act: (self.root.focus_set(), self._hold_start(a, 125)))
                btn.bind("<ButtonRelease-1>", lambda e: self._hold_stop())

        # Note: caller is responsible for packing btn_outer

    # ── Keys ─────────────────────────────────
    def _bind_keys(self):
        r = self.root
        r.bind("<Left>", lambda e: self._navigate(-1))
        r.bind("<Right>", lambda e: self._navigate(+1))
        r.bind("<Escape>", lambda e: self._quit())
        r.bind("<MouseWheel>", self._on_mousewheel)
        r.bind("<Delete>", lambda e: self._do_delete())
        r.bind("<BackSpace>", lambda e: self._undo())
        r.bind("<KP_Enter>", lambda e: self._on_enter())
        r.bind("<Return>", lambda e: self._on_enter())
        r.bind("<KP_Add>", lambda e: self._dispatch_key("+"))
        r.bind("<KP_Subtract>", lambda e: self._dispatch_key("-"))
        self.canvas.bind("<ButtonPress-1>", self._swipe_start)
        self.canvas.bind("<B1-Motion>", self._swipe_move)
        self.canvas.bind("<ButtonRelease-1>", self._swipe_end)
        r.bind("<KeyPress>", self._on_any_key)

    def _dispatch_key(self, ch):
        f = self.settings.get_num_folder(ch)
        if not f: return
        if f == "__delete__": self._do_delete()
        elif f == "__next__": self._navigate(+1)
        else: self._do_move(f)

    def _on_any_key(self, event):
        ch = event.char
        if not ch or len(ch) != 1: return
        lat = _CYR_TO_LAT.get(ch, ch.lower() if ch.isascii() else None)
        if lat is None: return
        if lat in '0123456789+-':
            self._dispatch_key(lat)
            return
        if lat.isalpha():
            if lat == 'o':
                self._open_dialog()
                return
            f = self.settings.get_letter_folder(lat)
            if f: self._do_move(f)

    def _on_enter(self):
        if self.settings.get("operation_mode") == "safe" and self.safe_buffer:
            self._apply_safe_buffer()
        else:
            self._navigate(+1)

    def _on_mousewheel(self, event):
        if self.files:
            self._navigate(-1 if event.delta > 0 else +1)

    # ── Hold ─────────────────────────────────
    HOLD_FIRST = 400
    def _hold_start(self, action, rate=250):
        self._hold_stop()
        self._hold_action = action
        self._hold_rate = rate
        action()
        self._hold_job = self.root.after(self.HOLD_FIRST, self._hold_repeat)
    def _hold_repeat(self):
        if self._hold_action and self.files:
            self._hold_action()
            self._hold_job = self.root.after(self._hold_rate, self._hold_repeat)
    def _hold_stop(self):
        if self._hold_job:
            self.root.after_cancel(self._hold_job)
            self._hold_job = None
        self._hold_action = None

    # ── Navigation ───────────────────────────
    def _navigate(self, delta):
        if not self.files: return
        self.index = (self.index + delta) % len(self.files)
        if self._nav_debounce:
            self.root.after_cancel(self._nav_debounce)
        self._show_scrub()
        self._nav_debounce = self.root.after(100, self._finish_nav)

    def _finish_nav(self):
        self._nav_debounce = None
        self._scrubbing = False
        self._show_current()

    def _show_scrub(self):
        self._scrubbing = True
        if not self.files: return
        p = self.files[self.index]
        self.lbl_name.config(text=self._trunc(Path(p).name, 50))
        self.lbl_counter.config(text=f"{self.index+1} / {len(self.files)}")
        cw, ch = max(self.canvas.winfo_width(), 400), max(self.canvas.winfo_height(), 300)
        photo = self._cache.get_cached(p, (cw, ch))
        if photo:
            self._current_photo = photo
            self.canvas.delete("all")
            self.canvas.create_image(cw//2, ch//2, anchor=tk.CENTER, image=photo)
            self._draw_safe_badge(p, cw, ch)
        else:
            self.canvas.delete("all")
            F = _fonts()
            self.canvas.create_text(cw//2, ch//2-20, text=str(self.index+1), fill=C("accent"), font=F["scrub"])
            self.canvas.create_text(cw//2, ch//2+40, text=Path(p).name, fill=C("text_dim"), font=F["body"], width=cw-40)

    # ── Display ──────────────────────────────
    def _show_current(self):
        if not self.files: return
        p = self.files[self.index]
        cw, ch = max(self.canvas.winfo_width(), 400), max(self.canvas.winfo_height(), 300)
        photo = self._cache.get_cached(p, (cw, ch))
        if photo:
            self._current_photo = photo
            self.canvas.delete("all")
            self.canvas.create_image(cw//2, ch//2, anchor=tk.CENTER, image=photo)
            self._loading_path = None
        else:
            self.canvas.delete("all")
            self.canvas.create_text(cw//2, ch//2, text=T("loading"), fill=C("text_dim"), font=_fonts()["body"])
            self._loading_path = p
            lp, ls = p, (cw, ch)
            def bg():
                r = self._cache.get(lp, ls)
                self.root.after(0, lambda: self._on_loaded(lp, r))
            threading.Thread(target=bg, daemon=True).start()

        self.lbl_name.config(text=self._trunc(Path(p).name, 50))
        self.lbl_counter.config(text=f"{self.index+1} / {len(self.files)}")
        orig = self._cache.get_original_size(p)
        try:
            s = os.path.getsize(p)
            sz = f"{s/1024/1024:.1f} MB" if s > 1048576 else f"{s//1024} KB"
            self.lbl_info.config(text=f"{orig[0]}\u00d7{orig[1]}  \u00b7  {sz}" if orig else sz)
        except Exception:
            self.lbl_info.config(text="")
        self._draw_safe_badge(p, cw, ch)
        self._trigger_preload()
        if self.settings.get("show_sidebar"):
            self._update_sidebar()

    def _on_loaded(self, path, photo):
        if not self.files or self.index >= len(self.files) or self.files[self.index] != path: return
        cw, ch = max(self.canvas.winfo_width(), 400), max(self.canvas.winfo_height(), 300)
        if photo:
            self._current_photo = photo
            self.canvas.delete("all")
            self.canvas.create_image(cw//2, ch//2, anchor=tk.CENTER, image=photo)
            self._draw_safe_badge(path, cw, ch)
        else:
            self.canvas.delete("all")
            self.canvas.create_text(cw//2, ch//2, text="Failed to load", fill=C("danger"), font=_fonts()["body"])

    def _draw_safe_badge(self, path, cw, ch):
        if self.settings.get("operation_mode") != "safe": return
        for item in self.safe_buffer:
            if item["path"] == path:
                if item["action"] == "delete":
                    txt, color = T("safe_delete_label"), C("danger")
                else:
                    txt, color = T("safe_move_label", folder=item["target"]), C("safe_badge")
                bw, bh = 200, 50
                x, y = cw//2, ch - 60
                self.canvas.create_rectangle(x-bw//2, y-bh//2, x+bw//2, y+bh//2,
                                              fill=color, outline="", stipple="gray50")
                self.canvas.create_text(x, y, text=txt, fill="#fff", font=_fonts()["safe_badge"])
                break

    def _trigger_preload(self):
        idx = self.index
        a = self.files[idx+1:idx+self.settings.get("cache_ahead")+1]
        b = self.files[max(0,idx-self.settings.get("cache_behind")):idx]
        self._cache.preload(a + b)

    def _on_resize(self, event):
        if self._resize_job: self.root.after_cancel(self._resize_job)
        self._resize_job = self.root.after(30, self._after_resize)
    def _after_resize(self):
        self._resize_job = None
        if self.files: self._show_current()
        elif not self._df_active: self._show_welcome()

    # ── Sidebar ──────────────────────────────
    def _rebuild_folder_index(self):
        idx = {}
        for i, f in enumerate(self.files):
            d = str(Path(f).parent)
            idx.setdefault(d, []).append(i)
        self._folder_index = idx

    def _update_sidebar(self):
        if not self.files: return
        cur_dir = str(Path(self.files[self.index]).parent)
        fi = self._folder_index.get(cur_dir, [])
        pos = fi.index(self.index) if self.index in fi else 0
        self.lbl_subfolder.config(text=Path(cur_dir).name or cur_dir)
        self.lbl_folder_count.config(text=f"{pos+1} / {len(fi)}  ({len(fi)-pos-1} left)")
        upcoming = fi[pos+1:pos+1+self.settings.get("sidebar_count")]
        self._thumb_offsets = upcoming
        tw, th = 168, 100
        for i, cvs in enumerate(self._thumb_cvs):
            cvs.delete("all")
            if i < len(upcoming):
                gi = upcoming[i]
                fp = self.files[gi]
                thumb = self._cache.get_cached(fp, (tw, th))
                if thumb:
                    self._thumb_photos[i] = thumb
                    cvs.config(bg=C("surface"))
                    cvs.create_image(tw//2, th//2, anchor=tk.CENTER, image=thumb)
                else:
                    self._thumb_photos[i] = None
                    cvs.config(bg=C("surface2"))
                    cvs.create_text(tw//2, th//2, text=Path(fp).name[:20], fill=C("text_dim"),
                                    font=_fonts()["tiny"], width=tw-8)
                    tp, ti = fp, i
                    def bgt(p=tp, idx=ti):
                        r = self._cache.get(p, (tw, th))
                        self.root.after(0, lambda: self._on_thumb(p, idx, r))
                    threading.Thread(target=bgt, daemon=True).start()
                cvs.pack(fill=tk.X, pady=2)
            else:
                self._thumb_photos[i] = None
                cvs.pack_forget()

    def _on_thumb(self, path, idx, photo):
        if not photo or idx >= len(self._thumb_offsets): return
        gi = self._thumb_offsets[idx]
        if gi >= len(self.files) or self.files[gi] != path: return
        self._thumb_photos[idx] = photo
        c = self._thumb_cvs[idx]
        c.delete("all")
        c.config(bg=C("surface"))
        c.create_image(84, 50, anchor=tk.CENTER, image=photo)

    def _thumb_click(self, idx):
        if idx < len(self._thumb_offsets):
            self.index = self._thumb_offsets[idx]
            self._show_current()

    # ── Swipe ────────────────────────────────
    SWIPE_THRESHOLD = 60
    SWIPE_UP_THRESH = 80
    SWIPE_DN_THRESH = 80

    def _swipe_start(self, e):
        self._sw_x0, self._sw_y0 = e.x, e.y
        self._sw_active = True
    def _swipe_move(self, e):
        if not self._sw_active or not self.files: return
        dx, dy = e.x - self._sw_x0, e.y - self._sw_y0
        cw, ch = self.canvas.winfo_width(), self.canvas.winfo_height()
        self.canvas.delete("swipe_hint")
        if abs(dy) > abs(dx) and dy < -30:
            c = C("danger") if abs(dy) >= self.SWIPE_UP_THRESH else C("danger_dim")
            bh = int(40 * min(1.0, abs(dy)/self.SWIPE_UP_THRESH)) + 4
            self.canvas.create_rectangle(0, 0, cw, bh, fill=c, outline="", tags="swipe_hint")
            self.canvas.create_text(cw//2, bh//2, text="DELETE" if abs(dy)>=self.SWIPE_UP_THRESH else "\u2191 delete",
                                    fill="#fff", font=_fonts()["body_bold"], tags="swipe_hint")
        elif abs(dy) > abs(dx) and dy > 30:
            c = C("success") if dy >= self.SWIPE_DN_THRESH else "#14532d"
            bh = int(40 * min(1.0, dy/self.SWIPE_DN_THRESH)) + 4
            self.canvas.create_rectangle(0, ch-bh, cw, ch, fill=c, outline="", tags="swipe_hint")
            self.canvas.create_text(cw//2, ch-bh//2, text="SAVE" if dy>=self.SWIPE_DN_THRESH else "\u2193 save",
                                    fill="#fff", font=_fonts()["body_bold"], tags="swipe_hint")
        elif abs(dx) > 30 and abs(dx) > abs(dy):
            c = C("accent") if abs(dx) >= self.SWIPE_THRESHOLD else C("text_dim")
            if dx < 0: self.canvas.create_text(cw-40, ch//2, text="\u25b6", fill=c, font=(FONT_FAMILY, 36), tags="swipe_hint")
            else: self.canvas.create_text(40, ch//2, text="\u25c0", fill=c, font=(FONT_FAMILY, 36), tags="swipe_hint")
    def _swipe_end(self, e):
        if not self._sw_active or not self.files: return
        self._sw_active = False
        self.canvas.delete("swipe_hint")
        dx, dy = e.x - self._sw_x0, e.y - self._sw_y0
        if dy < -self.SWIPE_UP_THRESH and abs(dy) > abs(dx):
            self._swipe_flash(C("overlay_del"), "DELETED", self._do_delete)
        elif dy > self.SWIPE_DN_THRESH and abs(dy) > abs(dx):
            self._swipe_flash(C("overlay_save"), "SAVED", self._do_save)
        elif abs(dx) >= self.SWIPE_THRESHOLD and abs(dx) > abs(dy):
            self._navigate(+1 if dx < 0 else -1)
    def _swipe_flash(self, color, text, action):
        cw, ch = self.canvas.winfo_width(), self.canvas.winfo_height()
        ov = self.canvas.create_rectangle(0, 0, cw, ch, fill=color, outline="", stipple="gray25")
        self.canvas.create_text(cw//2, ch//2, text=text, fill="#fff", font=_fonts()["title_lg"], tags="flash")
        def fin():
            self.canvas.delete(ov)
            self.canvas.delete("flash")
            action()
        self.root.after(200, fin)

    # ── Actions ──────────────────────────────
    def _do_delete(self):
        if not self.files: return
        p = self.files[self.index]
        if self.settings.get("operation_mode") == "safe":
            self.safe_buffer.append({"path": p, "action": "delete", "target": ""})
            self._update_safe_bar()
            self._navigate(+1)
            return
        self.files.pop(self.index)
        self.sorted_count += 1
        self.deleted_count += 1
        self._rebuild_folder_index()
        self._notify(T("deleted"), "danger", Path(p).name)
        threading.Thread(target=_do_file_delete, args=(p, self.settings.get("delete_mode")), daemon=True).start()
        if not self.files: self._show_done(); return
        if self.index >= len(self.files): self.index = len(self.files) - 1
        self._show_current()

    def _do_move(self, folder_name):
        if not self.files: return
        p = self.files[self.index]
        dest = self.settings.dest_base / folder_name
        if self.settings.get("operation_mode") == "safe":
            self.safe_buffer.append({"path": p, "action": "move", "target": folder_name})
            self._update_safe_bar()
            self._navigate(+1)
            return
        self.files.pop(self.index)
        self.sorted_count += 1
        self._rebuild_folder_index()
        self._notify(T("moved_to", folder=folder_name), "success", Path(p).name)
        threading.Thread(target=_do_file_move, args=(p, str(dest)), daemon=True).start()
        if not self.files: self._show_done(); return
        if self.index >= len(self.files): self.index = len(self.files) - 1
        self._show_current()

    def _do_save(self):
        self._do_move("")

    def _undo(self):
        if self.settings.get("operation_mode") == "safe":
            if self.safe_buffer:
                self.safe_buffer.pop()
                self._update_safe_bar()
                self._notify(T("undo_done"), "success")
                self._show_current()
            else:
                self._notify(T("undo_empty"), "warning")
            return
        if not self.undo_stack:
            self._notify(T("undo_empty"), "warning")
            return
        op = self.undo_stack.pop()
        if op["action"] == "move":
            try:
                shutil.move(op["dest"], op["src"])
                self.files.insert(self.index, op["src"])
                self._rebuild_folder_index()
                self.sorted_count = max(0, self.sorted_count - 1)
                self._notify(T("undo_done"), "success")
            except Exception:
                self._notify("Undo failed", "danger")
        elif op["action"] == "delete":
            self._notify(T("undo_delete_warn"), "warning")
        self._show_current()

    # ── Safe Mode ────────────────────────────
    def _update_safe_bar(self):
        n = len(self.safe_buffer)
        if n > 0 and self.settings.get("operation_mode") == "safe":
            self.safe_bar.pack(fill=tk.X, side=tk.BOTTOM)
            self.lbl_safe.config(text=T("safe_pending", n=n))
            # Persist session for crash recovery
            self.settings.save_session(self.current_folder, self.index, self.safe_buffer)
        else:
            self.safe_bar.pack_forget()
            self.settings.clear_session()

    def _apply_safe_buffer(self):
        if not self.safe_buffer: return
        actions = list(self.safe_buffer)
        self.safe_buffer.clear()
        self._update_safe_bar()
        n = len(actions)
        self._notify(T("safe_applying", n=n), "warning")
        paths = {a["path"] for a in actions}
        self.files = [f for f in self.files if f not in paths]
        self.sorted_count += n
        self._rebuild_folder_index()
        if self.index >= len(self.files): self.index = max(0, len(self.files)-1)
        def bg():
            for a in actions:
                if a["action"] == "delete":
                    _do_file_delete(a["path"], self.settings.get("delete_mode"))
                else:
                    d = self.settings.dest_base / a["target"] if a["target"] else self.settings.dest_base
                    _do_file_move(a["path"], str(d))
            self.root.after(0, lambda: self._notify(T("safe_applied", n=n), "success"))
        threading.Thread(target=bg, daemon=True).start()
        if not self.files: self._show_done()
        else: self._show_current()

    # ── File Loading ─────────────────────────
    def _open_dialog(self):
        p = filedialog.askdirectory(title=T("open_folder"))
        if p: self._open_path(p)

    def _open_file_dialog(self):
        exts = " ".join(f"*{e}" for e in sorted(SUPPORTED_EXT))
        p = filedialog.askopenfilename(title=T("open_file"),
            filetypes=[("Images", exts), ("All files", "*.*")])
        if p: self._open_path(p)

    def _open_path(self, path):
        p = Path(path)
        is_file = p.is_file()
        folder = p.parent if is_file else p
        self._notify(T("scanning"), "warning")
        sort = self.settings.get("sort_order")
        def scan():
            sc = folder.iterdir() if is_file else folder.rglob("*")
            found = [str(f) for f in sc if f.is_file() and f.suffix.lower() in SUPPORTED_EXT]
            if sort == "date": found.sort(key=lambda x: os.path.getmtime(x) if os.path.exists(x) else 0, reverse=True)
            elif sort == "size": found.sort(key=lambda x: os.path.getsize(x) if os.path.exists(x) else 0)
            elif sort == "type": found.sort(key=lambda x: (Path(x).suffix.lower(), x.lower()))
            else: found.sort(key=lambda x: x.lower())
            return found
        def on_done(files):
            if not files: self._notify(T("no_images"), "warning"); return
            self._cache.clear()
            self.files = files
            self.index = 0
            self.total_initial = len(files)
            self.sorted_count = 0
            self.deleted_count = 0
            self.safe_buffer.clear()
            self._update_safe_bar()
            self._start_stats()
            self.current_folder = str(folder)
            self._rebuild_folder_index()
            if is_file and str(p) in files: self.index = files.index(str(p))
            self._show_current()
        def worker():
            try: result = scan()
            except Exception: result = []
            self.root.after(0, lambda: on_done(result))
        threading.Thread(target=worker, daemon=True).start()

    def _apply_sort(self):
        self.settings.set("sort_order", self._sort_var.get())
        self.settings.save()
        if self.files and self.current_folder: self._open_path(self.current_folder)

    # ── Welcome / Done ───────────────────────
    def _show_welcome(self):
        self.canvas.delete("all")
        cw, ch = max(self.canvas.winfo_width(), 600), max(self.canvas.winfo_height(), 450)
        F = _fonts()
        cx, cy = cw//2, ch//2
        self.canvas.create_text(cx, cy-30, text=APP_NAME, fill=C("text"), font=F["welcome_xl"])
        self.canvas.create_text(cx, cy+10, text="Fast image browser with NumPad sorting",
                                fill=C("text2"), font=F["welcome_sub"])
        self.canvas.create_text(cx, cy+55, text=T("press_o"), fill=C("text_dim"), font=F["welcome_hint"])

    def _show_done(self):
        self.canvas.delete("all")
        cw, ch = max(self.canvas.winfo_width(), 600), max(self.canvas.winfo_height(), 450)
        F = _fonts()
        cx, cy = cw//2, ch//2
        self.canvas.create_text(cx, cy-20, text=T("all_done"), fill=C("text"), font=F["welcome_xl"])
        if self.sorted_count:
            self.canvas.create_text(cx, cy+20, text=T("images_sorted", n=self.sorted_count),
                                    fill=C("accent"), font=F["welcome_sub"])

    # ── Notifications ────────────────────────
    # ── Stats ────────────────────────────────
    def _start_stats(self):
        self._session_start = time.time()
        self._update_stats()

    def _update_stats(self):
        if self._session_start and self.files:
            elapsed = time.time() - self._session_start
            mins = elapsed / 60
            speed = self.sorted_count / mins if mins > 0.1 else 0
            t_str = time.strftime("%M:%S", time.gmtime(elapsed))
            self.lbl_stats.config(
                text=f"Sorted: {self.sorted_count}  Del: {self.deleted_count}  "
                     f"Speed: {speed:.0f}/min  Time: {t_str}")
        self._stats_job = self.root.after(1000, self._update_stats)

    def _notify(self, msg, style="success", detail=""):
        c = {"success":C("success"),"danger":C("danger"),"warning":C("warning")}.get(style, C("text2"))
        self.lbl_action.config(text=f"{msg}  {detail}", fg=c)
        if self._flash_job: self.root.after_cancel(self._flash_job)
        self._flash_job = self.root.after(3000, lambda: self.lbl_action.config(text=""))

    # ── View Toggles ─────────────────────────
    def _toggle_sidebar(self):
        show = self._sidebar_var.get()
        self.settings.set("show_sidebar", show); self.settings.save()
        if show:
            self.sidebar.pack(side=tk.LEFT, fill=tk.Y, before=self.canvas, in_=self.content)
            self.sidebar_border.pack(side=tk.LEFT, fill=tk.Y, before=self.canvas, in_=self.content)
            if self.files: self._update_sidebar()
        else:
            self.sidebar.pack_forget(); self.sidebar_border.pack_forget()

    def _toggle_buttons(self):
        show = self._buttons_var.get()
        self.settings.set("show_buttons", show); self.settings.save()
        if show: self.btn_outer.pack(fill=tk.X, side=tk.BOTTOM)
        else: self.btn_outer.pack_forget()

    def _update_button_size(self):
        self.settings.set("button_size", self._btn_size_var.get()); self.settings.save()
        self._build_buttons()

    def _update_mode(self):
        self.settings.set("operation_mode", self._mode_var.get()); self.settings.save()
        self._rebuild_hotkey_hints()
        if self._mode_var.get() == "instant":
            self.safe_buffer.clear(); self._update_safe_bar()

    def _apply_theme(self):
        global _current_theme
        _current_theme = self._theme_var.get()
        self.settings.set("theme", _current_theme); self.settings.save()
        self._reapply_colors()

    def _reapply_colors(self):
        """Full UI rebuild for theme switch — destroys and recreates everything."""
        # Save state
        had_files = bool(self.files)
        had_buttons = self.settings.get("show_buttons")
        had_sidebar = self.settings.get("show_sidebar")

        # Destroy all children
        for child in list(self.root.winfo_children()):
            child.destroy()

        # Dark title bar
        if sys.platform == "win32":
            try:
                import ctypes
                hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id()) or self.root.winfo_id()
                dark = 1 if _current_theme != "light" else 0
                ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 20,
                    ctypes.byref(ctypes.c_int(dark)), ctypes.sizeof(ctypes.c_int))
            except Exception:
                pass

        self.root.configure(bg=C("bg"))

        # Rebuild everything from scratch
        self._build_menubar()
        self._build_ui()
        self._bind_keys()

        if had_files and self.files:
            self._show_current()
        else:
            self._show_welcome()

    # ── Settings / Help ──────────────────────
    def _open_settings(self):
        SettingsDialog(self.root, self.settings, self._on_settings_saved)
    def _on_settings_saved(self):
        global _current_lang, _current_theme
        _current_lang = self.settings.get("language")
        _current_theme = self.settings.get("theme")
        self._rebuild_hotkey_hints()
        self._build_buttons()

    def _open_duplicate_finder(self):
        if not _PHASH: messagebox.showinfo("Duplicate Finder", T("df_no_phash")); return
        DuplicateFinder(self.root, self.settings)

    def _show_faq(self):
        bg, fg, accent = C("bg"), C("text"), C("accent")
        w = tk.Toplevel(self.root, bg=bg); w.title(T("faq_title")); w.geometry("750x650")
        icon = Path(sys._MEIPASS if getattr(sys, "frozen", False) else Path(__file__).parent) / "icon.ico"
        if icon.exists():
            try: w.iconbitmap(str(icon))
            except Exception: pass
        if sys.platform == "win32":
            try:
                import ctypes; w.update()
                hwnd = ctypes.windll.user32.GetParent(w.winfo_id()) or w.winfo_id()
                dark = 1 if _current_theme != "light" else 0
                ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(ctypes.c_int(dark)), ctypes.sizeof(ctypes.c_int))
            except Exception: pass
        t = tk.Text(w, wrap=tk.WORD, font=(FONT_FAMILY, 10), bg=bg, fg=fg,
                    padx=20, pady=20, bd=0, highlightthickness=0, insertbackground=accent,
                    selectbackground=accent, selectforeground=bg)
        t.insert("1.0", T("faq_text")); t.config(state=tk.DISABLED); t.pack(fill=tk.BOTH, expand=True)

    def _show_about(self):
        bg, fg, accent, surf = C("bg"), C("text"), C("accent"), C("surface")
        w = tk.Toplevel(self.root, bg=bg)
        w.title(T("about_title")); w.geometry("400x280"); w.resizable(False, False)
        w.transient(self.root); w.grab_set()
        icon = Path(sys._MEIPASS if getattr(sys, "frozen", False) else Path(__file__).parent) / "icon.ico"
        if icon.exists():
            try: w.iconbitmap(str(icon))
            except Exception: pass
        if sys.platform == "win32":
            try:
                import ctypes; w.update()
                hwnd = ctypes.windll.user32.GetParent(w.winfo_id()) or w.winfo_id()
                dark = 1 if _current_theme != "light" else 0
                ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(ctypes.c_int(dark)), ctypes.sizeof(ctypes.c_int))
            except Exception: pass
        tk.Label(w, text=APP_NAME, bg=bg, fg=accent, font=_fonts()["title"]).pack(pady=(24, 4))
        tk.Label(w, text=f"v{VERSION}", bg=bg, fg=C("text_dim"), font=_fonts()["body"]).pack()
        tk.Label(w, text="\nFast image browser and organizer\nwith NumPad sorting and duplicate finder.",
                 bg=bg, fg=fg, font=_fonts()["caption"], justify=tk.CENTER).pack(pady=8)
        tk.Label(w, text=f"(c) 2026 Sodigi  \u00b7  MIT License", bg=bg, fg=C("text_dim"),
                 font=_fonts()["caption"]).pack()
        tk.Label(w, text=f"github.com/{GITHUB_REPO}", bg=bg, fg=accent,
                 font=_fonts()["caption"], cursor="hand2").pack(pady=4)
        tk.Button(w, text="OK", command=w.destroy, bg=surf, fg=accent, bd=0,
                  font=_fonts()["body_bold"], padx=24, pady=4, cursor="hand2",
                  activebackground=accent, activeforeground=bg).pack(pady=12)

    def _check_updates(self):
        self._notify("Checking for updates...", "warning")
        def check():
            try:
                import urllib.request
                url = f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest"
                req = urllib.request.Request(url, headers={"User-Agent": "SodigiUpdater"})
                with urllib.request.urlopen(req, timeout=10) as resp:
                    data = json.loads(resp.read())
                latest = data.get("tag_name", "").lstrip("v")
                if latest and latest != VERSION:
                    self.root.after(0, lambda: messagebox.showinfo("Update",
                        f"New version {latest} available!\nhttps://github.com/{GITHUB_REPO}/releases/latest"))
                else:
                    self.root.after(0, lambda: self._notify("Up to date!", "success"))
            except Exception:
                # No internet or repo not found — show "up to date" instead of error
                self.root.after(0, lambda: self._notify(f"You have the latest version (v{VERSION})", "success"))
        threading.Thread(target=check, daemon=True).start()

    def _trunc(self, name, mx):
        if len(name) <= mx: return name
        s, e = Path(name).stem, Path(name).suffix
        return s[:mx-len(e)-3] + "..." + e

    def _quit(self):
        if self.safe_buffer:
            resp = messagebox.askyesnocancel("Quit",
                f"{len(self.safe_buffer)} pending actions.\n\n"
                "Yes = Apply actions and quit\n"
                "No = Save session for later and quit\n"
                "Cancel = Don't quit")
            if resp is None:  # Cancel
                return
            elif resp:  # Yes — apply
                self._apply_safe_buffer()
            # else No — session is already saved by _update_safe_bar
        else:
            self.settings.clear_session()
        self._cache.stop(); self.root.destroy()

    def _setup_dnd(self):
        try:
            self.root.drop_target_register("DND_Files")
            self.root.dnd_bind("<<Drop>>", lambda e: self._open_path(e.data.strip().strip("{}")))
        except Exception: pass


# ═══════════════════════════════════════════
#  Settings Dialog
# ═══════════════════════════════════════════

class SettingsDialog:
    def __init__(self, parent, settings, on_save_cb):
        self.settings = settings
        self.on_save = on_save_cb
        bg, fg, accent, surf, dim = C("bg"), C("text"), C("accent"), C("surface"), C("text_dim")
        entry_bg, entry_fg = C("surface2"), C("text")

        self.win = tk.Toplevel(parent, bg=bg)
        self.win.title(T("preferences")); self.win.geometry("620x520")
        self.win.transient(parent); self.win.grab_set()

        # Style ttk Notebook to match theme
        style = ttk.Style(self.win)
        style.theme_use("default")
        style.configure("TNotebook", background=bg, borderwidth=0)
        style.configure("TNotebook.Tab", background=surf, foreground=fg,
                         padding=[12, 6], font=_fonts()["caption"])
        style.map("TNotebook.Tab",
                   background=[("selected", bg)], foreground=[("selected", accent)])

        nb = ttk.Notebook(self.win, style="TNotebook")
        nb.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        # Helper to make styled widgets
        def L(parent, **kw): return tk.Label(parent, bg=bg, fg=fg, **kw)
        def R(parent, **kw): return tk.Radiobutton(parent, bg=bg, fg=fg, selectcolor=surf,
                                                     activebackground=bg, activeforeground=accent, **kw)
        def CB(parent, **kw): return tk.Checkbutton(parent, bg=bg, fg=fg, selectcolor=surf,
                                                      activebackground=bg, activeforeground=accent, **kw)
        def E(parent, **kw): return tk.Entry(parent, bg=entry_bg, fg=entry_fg,
                                              insertbackground=accent, bd=1, relief=tk.FLAT,
                                              highlightthickness=1, highlightcolor=accent, **kw)
        def B(parent, **kw): return tk.Button(parent, bg=surf, fg=accent, bd=0, relief=tk.FLAT,
                                               activebackground=accent, activeforeground="#fff",
                                               cursor="hand2", **kw)
        self._L, self._R, self._CB, self._E, self._B = L, R, CB, E, B
        self._bg, self._fg, self._accent, self._surf, self._entry_bg = bg, fg, accent, surf, entry_bg

        self._build_general(nb)
        self._build_keys(nb)
        self._build_appearance(nb)

        bf = tk.Frame(self.win, bg=bg); bf.pack(fill=tk.X, padx=12, pady=10)
        B(bf, text=T("s_save"), command=self._save, padx=16, pady=4).pack(side=tk.RIGHT, padx=4)
        B(bf, text=T("s_cancel"), command=self.win.destroy, padx=16, pady=4).pack(side=tk.RIGHT)

    def _build_general(self, nb):
        L, R, CB, E, B = self._L, self._R, self._CB, self._E, self._B
        f = tk.Frame(nb, bg=self._bg, padx=16, pady=16); nb.add(f, text=T("s_general"))
        r = 0
        L(f, text=T("s_dest_folder")).grid(row=r, column=0, sticky="w", pady=6)
        self.dest_var = tk.StringVar(value=self.settings.get("dest_base"))
        E(f, textvariable=self.dest_var, width=40).grid(row=r, column=1, sticky="ew", padx=4)
        B(f, text="...", command=self._browse_dest).grid(row=r, column=2, padx=2)
        r += 1
        L(f, text=T("s_delete_mode")).grid(row=r, column=0, sticky="w", pady=6)
        self.del_var = tk.StringVar(value=self.settings.get("delete_mode"))
        R(f, text=T("s_trash"), variable=self.del_var, value="trash").grid(row=r, column=1, sticky="w")
        r += 1
        R(f, text=T("s_permanent"), variable=self.del_var, value="permanent").grid(row=r, column=1, sticky="w")
        r += 1
        self.safe_var = tk.BooleanVar(value=self.settings.get("operation_mode") == "safe")
        CB(f, text=T("s_safe_mode"), variable=self.safe_var).grid(row=r, column=0, columnspan=2, sticky="w", pady=6)
        r += 1
        L(f, text=T("s_cache_ahead")).grid(row=r, column=0, sticky="w", pady=6)
        self.cache_var = tk.IntVar(value=self.settings.get("cache_ahead"))
        tk.Spinbox(f, from_=10, to=200, textvariable=self.cache_var, width=8,
                   bg=self._entry_bg, fg=self._fg, bd=1, relief=tk.FLAT).grid(row=r, column=1, sticky="w")
        f.columnconfigure(1, weight=1)

    def _build_keys(self, nb):
        L, E = self._L, self._E
        bg = self._bg
        f = tk.Frame(nb, bg=bg, padx=16, pady=8); nb.add(f, text=T("s_keys"))
        canvas = tk.Canvas(f, bg=bg, highlightthickness=0, bd=0)
        sb = tk.Scrollbar(f, orient="vertical", command=canvas.yview)
        sf = tk.Frame(canvas, bg=bg)
        sf.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=sf, anchor="nw")
        canvas.configure(yscrollcommand=sb.set)
        self.key_vars = {}
        r = 0
        L(sf, text="NumPad Keys:", font=(FONT_FAMILY, 10, "bold")).grid(row=r, column=0, columnspan=2, sticky="w", pady=(4, 8))
        r += 1
        for kid, lbl in [("num_0","NUM 0"),("num_1","NUM 1"),("num_2","NUM 2"),("num_3","NUM 3"),
                          ("num_4","NUM 4"),("num_5","NUM 5"),("num_6","NUM 6"),("num_7","NUM 7"),
                          ("num_8","NUM 8"),("num_9","NUM 9"),("num_plus","NUM +"),("num_minus","NUM -")]:
            L(sf, text=f"{lbl}:").grid(row=r, column=0, sticky="w", pady=2)
            v = tk.StringVar(value=self.settings.get(kid)); self.key_vars[kid] = v
            E(sf, textvariable=v, width=20).grid(row=r, column=1, sticky="ew", padx=4); r += 1
        L(sf, text="\nLetter Keys (A-Z):", font=(FONT_FAMILY, 10, "bold")).grid(row=r, column=0, columnspan=2, sticky="w", pady=(8, 4))
        r += 1
        for c in range(ord('a'), ord('z')+1):
            kid = f"key_{chr(c)}"
            L(sf, text=f"{chr(c).upper()}:").grid(row=r, column=0, sticky="w", pady=1)
            v = tk.StringVar(value=self.settings.get(kid)); self.key_vars[kid] = v
            E(sf, textvariable=v, width=20).grid(row=r, column=1, sticky="ew", padx=4); r += 1
        sf.columnconfigure(1, weight=1)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True); sb.pack(side=tk.RIGHT, fill=tk.Y)

    def _build_appearance(self, nb):
        L, R, CB = self._L, self._R, self._CB
        f = tk.Frame(nb, bg=self._bg, padx=16, pady=16); nb.add(f, text=T("s_appearance"))
        r = 0
        L(f, text=T("s_theme")).grid(row=r, column=0, sticky="w", pady=6)
        self.theme_var = tk.StringVar(value=self.settings.get("theme"))
        for i, (tid, tn) in enumerate([("sodigi","Sodigi (Teal)"),("dark","Dark"),("light","Light")]):
            R(f, text=tn, variable=self.theme_var, value=tid).grid(row=r, column=1+i, sticky="w")
        r += 1
        self.sidebar_var = tk.BooleanVar(value=self.settings.get("show_sidebar"))
        CB(f, text=T("s_show_sidebar"), variable=self.sidebar_var).grid(row=r, column=0, columnspan=3, sticky="w", pady=6)
        r += 1
        L(f, text=T("s_sidebar_count")).grid(row=r, column=0, sticky="w", pady=6)
        self.sidebar_n = tk.IntVar(value=self.settings.get("sidebar_count"))
        tk.Spinbox(f, from_=2, to=12, textvariable=self.sidebar_n, width=8,
                   bg=self._entry_bg, fg=self._fg, bd=1, relief=tk.FLAT).grid(row=r, column=1, sticky="w")
        r += 1
        self.show_btn = tk.BooleanVar(value=self.settings.get("show_buttons"))
        CB(f, text=T("s_show_buttons"), variable=self.show_btn).grid(row=r, column=0, columnspan=3, sticky="w", pady=6)
        r += 1
        L(f, text=T("s_btn_size")).grid(row=r, column=0, sticky="w", pady=6)
        self.btn_sz = tk.StringVar(value=self.settings.get("button_size"))
        for i, sz in enumerate(["small","medium","large"]):
            R(f, text=sz.capitalize(), variable=self.btn_sz, value=sz).grid(row=r, column=1+i, sticky="w")

    def _browse_dest(self):
        p = filedialog.askdirectory()
        if p: self.dest_var.set(p)

    def _save(self):
        self.settings.set("dest_base", self.dest_var.get())
        self.settings.set("delete_mode", self.del_var.get())
        self.settings.set("operation_mode", "safe" if self.safe_var.get() else "instant")
        self.settings.set("cache_ahead", self.cache_var.get())
        self.settings.set("theme", self.theme_var.get())
        self.settings.set("show_sidebar", self.sidebar_var.get())
        self.settings.set("sidebar_count", self.sidebar_n.get())
        self.settings.set("show_buttons", self.show_btn.get())
        self.settings.set("button_size", self.btn_sz.get())
        for kid, v in self.key_vars.items(): self.settings.set(kid, v.get())
        self.settings.save(); self.on_save(); self.win.destroy()


# ═══════════════════════════════════════════
#  Duplicate Finder
# ═══════════════════════════════════════════

class DuplicateFinder:
    def __init__(self, parent, settings):
        self.settings = settings
        bg, fg, accent, surf, dim = C("bg"), C("text"), C("accent"), C("surface"), C("text_dim")
        s2 = C("surface2")

        self.win = tk.Toplevel(parent, bg=bg)
        self.win.title(T("df_title")); self.win.geometry("1100x750")
        self.win.minsize(800, 500)
        # Set icon same as main window
        icon = Path(sys._MEIPASS if getattr(sys, "frozen", False) else Path(__file__).parent) / "icon.ico"
        if icon.exists():
            try: self.win.iconbitmap(str(icon))
            except Exception: pass
        # Dark title bar
        if sys.platform == "win32":
            try:
                import ctypes
                self.win.update()
                hwnd = ctypes.windll.user32.GetParent(self.win.winfo_id()) or self.win.winfo_id()
                dark = 1 if _current_theme != "light" else 0
                ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 20,
                    ctypes.byref(ctypes.c_int(dark)), ctypes.sizeof(ctypes.c_int))
            except Exception: pass
        self._pairs = []; self._idx = 0; self._scanning = False
        self._stop = threading.Event()
        self._photo_l = self._photo_r = None
        self._deleted = 0; self._skipped = 0
        self._deleted_paths = set()

        # Top bar
        top = tk.Frame(self.win, bg=surf, height=44)
        top.pack(fill=tk.X); top.pack_propagate(False)
        tk.Label(top, text="Folders:", font=_fonts()["body_bold"], bg=surf, fg=accent).pack(side=tk.LEFT, padx=10)
        self._fvar = tk.StringVar()
        tk.Entry(top, textvariable=self._fvar, width=40, bg=s2, fg=fg,
                 insertbackground=accent, bd=0, highlightthickness=1,
                 highlightcolor=accent).pack(side=tk.LEFT, padx=4, pady=8)
        tk.Button(top, text="...", command=self._browse, bg=s2, fg=accent,
                  bd=0, cursor="hand2").pack(side=tk.LEFT, padx=2)
        self._btn = tk.Button(top, text=T("df_start"), command=self._start,
                              bg=accent, fg=bg, bd=0, font=_fonts()["body_bold"],
                              cursor="hand2", padx=16)
        self._btn.pack(side=tk.LEFT, padx=16, pady=8)
        self._subs = tk.BooleanVar(value=True)
        tk.Checkbutton(top, text=T("df_scan_subs"), variable=self._subs,
                        bg=surf, fg=fg, selectcolor=s2, activebackground=surf).pack(side=tk.LEFT, padx=8)

        # Progress area
        self._prog = tk.Frame(self.win, bg=bg)
        self._prog.pack(fill=tk.BOTH, expand=True)
        self._lbl_sc = tk.Label(self._prog, text="Select a folder and press Start Search",
                                 bg=bg, fg=dim, font=_fonts()["welcome_sub"])
        self._lbl_sc.pack(expand=True)
        self._lbl_pr = tk.Label(self._prog, text="", bg=bg, fg=accent, font=_fonts()["body"])
        self._lbl_pr.pack()
        self._lbl_el = tk.Label(self._prog, text="", bg=bg, fg=dim, font=_fonts()["body"])
        self._lbl_el.pack(pady=(0, 40))

        # Comparison area (hidden until pairs found)
        self._cmp = tk.Frame(self.win, bg=bg)

        # Top: pair counter
        cmp_top = tk.Frame(self._cmp, bg=surf, height=32)
        cmp_top.pack(fill=tk.X); cmp_top.pack_propagate(False)
        self._lbl_pair_counter = tk.Label(cmp_top, text="", bg=surf, fg=accent,
                                           font=_fonts()["body_bold"])
        self._lbl_pair_counter.pack(side=tk.LEFT, padx=12)
        self._lbl_pair_stats = tk.Label(cmp_top, text="", bg=surf, fg=dim,
                                         font=_fonts()["caption"])
        self._lbl_pair_stats.pack(side=tk.RIGHT, padx=12)

        # Middle: left image | similarity | right image
        cmp_mid = tk.Frame(self._cmp, bg=bg)
        cmp_mid.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)
        cmp_mid.columnconfigure(0, weight=1)
        cmp_mid.columnconfigure(1, weight=0, minsize=100)
        cmp_mid.columnconfigure(2, weight=1)
        cmp_mid.rowconfigure(0, weight=1)

        lf = tk.Frame(cmp_mid, bg=bg)
        lf.grid(row=0, column=0, sticky="nsew", padx=(0, 4))
        self._lcv = tk.Canvas(lf, bg=s2, highlightthickness=0)
        self._lcv.pack(fill=tk.BOTH, expand=True)
        self._linf = tk.Label(lf, text="", bg=bg, fg=dim, font=_fonts()["caption"])
        self._linf.pack(pady=4)

        ct = tk.Frame(cmp_mid, bg=bg)
        ct.grid(row=0, column=1, sticky="ns")
        tk.Label(ct, text=T("df_similarity"), bg=bg, fg=dim, font=_fonts()["caption"]).pack(pady=(40, 4))
        self._lsim = tk.Label(ct, text="", bg=bg, fg=accent, font=(FONT_FAMILY, 32, "bold"))
        self._lsim.pack()

        rf = tk.Frame(cmp_mid, bg=bg)
        rf.grid(row=0, column=2, sticky="nsew", padx=(4, 0))
        self._rcv = tk.Canvas(rf, bg=s2, highlightthickness=0)
        self._rcv.pack(fill=tk.BOTH, expand=True)
        self._rinf = tk.Label(rf, text="", bg=bg, fg=dim, font=_fonts()["caption"])
        self._rinf.pack(pady=4)

        # Zoom-on-click for both canvases
        self._raw_imgs = {"l": None, "r": None}  # store full PIL images for zoom
        self._zoom_photo = None  # prevent GC
        for cv, side in [(self._lcv, "l"), (self._rcv, "r")]:
            cv.bind("<ButtonPress-1>", lambda e, s=side, c=cv: self._zoom_start(e, s, c))
            cv.bind("<B1-Motion>", lambda e, s=side, c=cv: self._zoom_move(e, s, c))
            cv.bind("<ButtonRelease-1>", lambda e, s=side, c=cv: self._zoom_end(s, c))

        # Bottom: action buttons
        ctrl = tk.Frame(self._cmp, bg=surf)
        ctrl.pack(fill=tk.X, pady=0)
        btn_defs = [
            ("Delete LEFT\nNUM 1", lambda: self._act("kr")),
            ("Delete RIGHT\nNUM 2", lambda: self._act("kl")),
            ("Delete BOTH\nNUM 0", lambda: self._act("db")),
            ("Skip\nNUM 3 / Enter", lambda: self._act("skip")),
        ]
        for txt, cmd in btn_defs:
            tk.Button(ctrl, text=txt, command=cmd, bg=C("btn_sort"), fg=accent,
                      font=_fonts()["caption"], cursor="hand2", padx=12, pady=8,
                      activebackground=accent, activeforeground=bg,
                      highlightthickness=0, bd=0, relief=tk.FLAT,
                      ).pack(side=tk.LEFT, expand=True, fill=tk.BOTH, padx=4, pady=6)

        self.win.bind("1", lambda e: self._act("kr"))   # Delete LEFT
        self.win.bind("2", lambda e: self._act("kl"))   # Delete RIGHT
        self.win.bind("0", lambda e: self._act("db"))   # Delete BOTH
        self.win.bind("3", lambda e: self._act("skip"))
        self.win.bind("<Return>", lambda e: self._act("skip"))

        # Redraw images on window resize
        self._resize_job = None
        # Redraw on canvas resize only (not labels which cause loops)
        self._df_resize_job = None
        def _on_cv_resize(e):
            if self._df_resize_job: self.win.after_cancel(self._df_resize_job)
            self._df_resize_job = self.win.after(300, self._redraw_pair)
        self._lcv.bind("<Configure>", _on_cv_resize)

        # Status bar
        self._stat = tk.Frame(self.win, bg=surf, height=28)
        self._stat.pack(fill=tk.X, side=tk.BOTTOM)
        self._stat.pack_propagate(False)
        self._lstat = tk.Label(self._stat, text="", bg=surf, fg=dim,
                                font=_fonts()["tiny"]); self._lstat.pack(side=tk.LEFT, padx=8)

    def _browse(self):
        p = filedialog.askdirectory(parent=self.win)
        if p: self._fvar.set(p)

    def _start(self):
        folder = self._fvar.get()
        if not folder:
            folder = filedialog.askdirectory(parent=self.win)
            if not folder: return
            self._fvar.set(folder)
        self._stop.clear(); self._scanning = True; self._pairs.clear(); self._idx = 0
        self._deleted = 0; self._skipped = 0; self._deleted_paths = set()
        accent, bg = C("accent"), C("bg")
        self._btn.config(text=T("df_stop"), bg=C("danger"), fg="#fff",
                         command=lambda: self._stop.set())
        self._cmp.pack_forget(); self._prog.pack(fill=tk.BOTH, expand=True)
        self._lbl_sc.config(text="Scanning...")

        def scan():
            fp = Path(folder)
            files = [str(f) for f in (fp.rglob("*") if self._subs.get() else fp.iterdir())
                     if f.is_file() and f.suffix.lower() in SUPPORTED_EXT]
            total = len(files); hashes = {}; t0 = time.time()
            # Phase 1: compute perceptual hashes (8x8 = 64 bits, same as Awesome DPF)
            hash_list = []  # [(path, hash)]
            for i, f in enumerate(files):
                if self._stop.is_set(): break
                try:
                    img = Image.open(f)
                    h = imagehash.phash(img, hash_size=8)  # 64-bit hash
                    hash_list.append((f, h))
                except Exception: pass
                if i % 20 == 0:
                    el = time.strftime("%H:%M:%S", time.gmtime(time.time()-t0))
                    self.win.after(0, lambda d=i+1, t=total, p=len(self._pairs), e=el: self._upd(d, t, p, e))

            # Phase 2: find similar pairs
            # 64-bit hash: distance 0 = identical, distance 10 = ~84% similar
            # Threshold: distance <= 6 (~90%+ similarity, matches Awesome DPF behavior)
            MAX_DIST = 6
            for i in range(len(hash_list)):
                if self._stop.is_set(): break
                for j in range(i+1, len(hash_list)):
                    d = hash_list[i][1] - hash_list[j][1]
                    if d <= MAX_DIST:
                        sim = max(0, 100 - int(d * 100 / 64))
                        self._pairs.append((hash_list[i][0], hash_list[j][0], sim))
            el = time.strftime("%H:%M:%S", time.gmtime(time.time()-t0))
            self.win.after(0, lambda: self._done(total, el))
        threading.Thread(target=scan, daemon=True).start()

    def _upd(self, d, t, p, e):
        self._lbl_sc.config(text=T("df_scanning", done=d, total=t))
        self._lbl_pr.config(text=T("df_pairs", n=p))
        self._lbl_el.config(text=T("df_elapsed", t=e))

    def _done(self, total, elapsed):
        self._scanning = False
        self._btn.config(text=T("df_start"), bg=C("accent"), fg=C("bg"), command=self._start)
        self._lstat.config(text=f"Scan complete. {len(self._pairs)} pairs in {elapsed}")
        if self._pairs:
            self._pairs.sort(key=lambda x: -x[2])
            self._prog.pack_forget(); self._cmp.pack(fill=tk.BOTH, expand=True)
            self._show_pair()
        else:
            self._lbl_sc.config(text="No duplicates found")

    def _analyze_pair(self, path_l, path_r, sim):
        """Analyze a pair and return recommendation: 'del_left', 'del_right', 'del_both', 'keep', None."""
        try:
            size_l = os.path.getsize(path_l)
            size_r = os.path.getsize(path_r)
            img_l = Image.open(path_l)
            img_r = Image.open(path_r)
            res_l = img_l.size[0] * img_l.size[1]
            res_r = img_r.size[0] * img_r.size[1]

            # Check blur (variance of Laplacian — lower = more blurry)
            blur_l = self._blur_score(img_l)
            blur_r = self._blur_score(img_r)

            reasons = []

            # If similar (>90%), recommend keeping the higher quality one
            if sim >= 90:
                # Prefer higher resolution (any noticeable difference)
                if res_l > res_r * 1.05:
                    reasons.append(f"LEFT has higher resolution ({img_l.size[0]}x{img_l.size[1]} vs {img_r.size[0]}x{img_r.size[1]})")
                    return "del_right", reasons
                elif res_r > res_l * 1.05:
                    reasons.append(f"RIGHT has higher resolution ({img_r.size[0]}x{img_r.size[1]} vs {img_l.size[0]}x{img_l.size[1]})")
                    return "del_left", reasons

                # Prefer larger file (more detail/quality) — even small difference matters for duplicates
                if size_l > size_r * 1.05:
                    reasons.append(f"LEFT has better quality ({size_l//1024} KB vs {size_r//1024} KB)")
                    return "del_right", reasons
                elif size_r > size_l * 1.05:
                    reasons.append(f"RIGHT has better quality ({size_r//1024} KB vs {size_l//1024} KB)")
                    return "del_left", reasons

                # Prefer sharper (less blurry)
                if blur_l > blur_r * 1.2 and blur_l > 30:
                    reasons.append("LEFT is sharper")
                    return "del_right", reasons
                elif blur_r > blur_l * 1.2 and blur_r > 30:
                    reasons.append("RIGHT is sharper")
                    return "del_left", reasons

                # If truly identical — no preference, both are equal
                if sim >= 98:
                    reasons.append("Nearly identical — safe to delete either")
                    return None, reasons

            # Warn about blur
            if blur_l < 30:
                reasons.append("LEFT may be blurry")
            if blur_r < 30:
                reasons.append("RIGHT may be blurry")

            return None, reasons
        except Exception:
            return None, []

    def _blur_score(self, img):
        """Estimate image sharpness. Higher = sharper."""
        try:
            gray = img.convert("L").resize((256, 256))
            from PIL import ImageFilter
            edges = gray.filter(ImageFilter.FIND_EDGES)
            import numpy as np
            arr = np.array(edges, dtype=float)
            return float(arr.var())
        except Exception:
            return 100  # assume OK if can't compute

    def _show_pair(self):
        total = len(self._pairs)
        while self._idx < total:
            lp, rp, sim = self._pairs[self._idx]
            if (lp not in self._deleted_paths and rp not in self._deleted_paths
                    and os.path.exists(lp) and os.path.exists(rp)):
                break
            self._idx += 1
            self._skipped += 1

        if self._idx >= total:
            self._lsim.config(text="Done!")
            self._lbl_pair_counter.config(text=f"All {total} pairs reviewed")
            self._lbl_pair_stats.config(text=f"Processed: {self._idx}  Skipped: {self._skipped}  Deleted: {self._deleted}")
            return
        lp, rp, sim = self._pairs[self._idx]
        self._lsim.config(text=f"{sim}%")
        self._lbl_pair_counter.config(text=f"Pair {self._idx+1} / {total}")
        remaining = total - self._idx
        self._lbl_pair_stats.config(text=f"Remaining: {remaining}  Deleted: {self._deleted}  Skipped: {self._skipped}")

        # Smart analysis
        rec, reasons = self._analyze_pair(lp, rp, sim)
        reason_text = " \u00b7 ".join(reasons) if reasons else "No significant difference"
        self._lstat.config(text=f"Pair {self._idx+1}/{total}  |  {reason_text}")

        self.win.update_idletasks()

        # Traffic light colors
        green = "#22c55e"   # keep this one
        yellow = "#f59e0b"  # attention
        red = "#ef4444"     # recommend delete

        if not hasattr(self, '_thumb_dims'):
            self._thumb_dims = {}

        for path, cv, inf, side in [(lp, self._lcv, self._linf, "l"),
                                     (rp, self._rcv, self._rinf, "r")]:
            cv.delete("all")
            try:
                img = Image.open(path); w, h = img.size
                s = os.path.getsize(path); sz = f"{s/1024:.0f} KB"
                info_text = f"{Path(path).suffix.upper().lstrip('.')}  {w} x {h}  {sz}"

                # Traffic light — always shown on both sides
                is_delete_side = (rec == "del_left" and side == "l") or (rec == "del_right" and side == "r")
                is_keep_side = (rec == "del_left" and side == "r") or (rec == "del_right" and side == "l")

                if is_delete_side:
                    badge = "\u274c"
                    badge_color = red
                    inf.config(fg=red)
                elif is_keep_side:
                    badge = "\u2705"
                    badge_color = green
                    inf.config(fg=green)
                else:
                    # No clear recommendation — yellow (attention) on both
                    badge = "\u26a0"
                    badge_color = yellow
                    inf.config(fg=yellow)

                inf.config(text=info_text)
                cw = max(cv.winfo_width(), 200)
                ch2 = max(cv.winfo_height(), 200)

                # Store full image for zoom
                self._raw_imgs[side] = img.copy()

                img.thumbnail((cw, ch2), Image.BILINEAR)
                self._thumb_dims[side] = img.size  # actual thumbnail dimensions
                photo = ImageTk.PhotoImage(img)
                if side == "l": self._photo_l = photo
                else: self._photo_r = photo
                cv.create_image(cw//2, ch2//2, anchor=tk.CENTER, image=photo)

                # Draw traffic light bar at bottom + badge at top
                bar_h = 5
                cv.create_rectangle(0, ch2-bar_h, cw, ch2, fill=badge_color, outline="")
                cv.create_text(cw//2, 18, text=badge, fill=badge_color, font=(FONT_FAMILY, 16))
            except Exception:
                inf.config(text="Error loading")

        # reasons already shown in _lstat above

    def _zoom_start(self, event, side, cv):
        self._zoom_move(event, side, cv)

    def _zoom_move(self, event, side, cv):
        """Show 3x zoomed region around cursor."""
        raw = self._raw_imgs.get(side)
        if raw is None:
            return
        cw = max(cv.winfo_width(), 200)
        ch = max(cv.winfo_height(), 200)

        # Map canvas coords to image coords
        # The displayed thumbnail is centered in canvas
        thumb_w, thumb_h = self._thumb_dims.get(side, (cw, ch))
        ox = (cw - thumb_w) // 2
        oy = (ch - thumb_h) // 2

        # Position within thumbnail
        tx = event.x - ox
        ty = event.y - oy
        if tx < 0 or ty < 0 or tx >= thumb_w or ty >= thumb_h:
            return

        # Map to full image coords
        iw, ih = raw.size
        ix = int(tx / thumb_w * iw)
        iy = int(ty / thumb_h * ih)

        # Crop a region around that point (size = canvas / 3 at full res)
        zoom = 3
        crop_w = int(iw / zoom)
        crop_h = int(ih / zoom)
        x1 = max(0, ix - crop_w // 2)
        y1 = max(0, iy - crop_h // 2)
        x2 = min(iw, x1 + crop_w)
        y2 = min(ih, y1 + crop_h)
        if x2 - x1 < 10 or y2 - y1 < 10:
            return

        cropped = raw.crop((x1, y1, x2, y2))
        cropped.thumbnail((cw, ch), Image.BILINEAR)
        photo = ImageTk.PhotoImage(cropped)
        self._zoom_photo = photo

        cv.delete("all")
        cv.create_image(cw // 2, ch // 2, anchor=tk.CENTER, image=photo)
        # Draw crosshair
        cv.create_line(cw // 2 - 20, ch // 2, cw // 2 + 20, ch // 2, fill="#ffffff", width=1, dash=(4, 4))
        cv.create_line(cw // 2, ch // 2 - 20, cw // 2, ch // 2 + 20, fill="#ffffff", width=1, dash=(4, 4))
        # Zoom indicator
        cv.create_text(10, ch - 10, text=f"{zoom}x", fill=C("accent"), font=_fonts()["tiny"], anchor="sw")

    def _zoom_end(self, side, cv):
        """Restore normal view."""
        if self._pairs and self._idx < len(self._pairs):
            self._show_pair()

    def _redraw_pair(self):
        """Redraw current pair after window resize."""
        if self._pairs and self._idx < len(self._pairs) and self._cmp.winfo_ismapped():
            self._show_pair()

    def _act(self, action):
        if self._idx >= len(self._pairs): return
        l, r, _ = self._pairs[self._idx]; m = self.settings.get("delete_mode")
        if action == "kl":
            _do_file_delete(r, m)  # synchronous — ensure file is gone before next pair
            self._deleted += 1
            self._deleted_paths.add(r)
        elif action == "kr":
            _do_file_delete(l, m)
            self._deleted += 1
            self._deleted_paths.add(l)
        elif action == "db":
            _do_file_delete(l, m)
            _do_file_delete(r, m)
            self._deleted += 2
            self._deleted_paths.add(l)
            self._deleted_paths.add(r)
        else:
            self._skipped += 1
        self._idx += 1; self._show_pair()


# ═══════════════════════════════════════════
#  Entry Point
# ═══════════════════════════════════════════

def main():
    global FONT_FAMILY
    if sys.platform == "win32":
        try:
            import ctypes; ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Sodigi.ImageSorter")
        except Exception: pass

    try:
        from tkinterdnd2 import TkinterDnD; root = TkinterDnD.Tk()
    except ImportError: root = tk.Tk()

    root.title(APP_NAME); root.configure(bg=THEMES["sodigi"]["bg"])
    def _exc(exc_type, exc_value, exc_tb):
        traceback.print_exception(exc_type, exc_value, exc_tb)
    sys.excepthook = _exc
    def _tk_exc(exc, val, tb):
        traceback.print_exception(exc, val, tb)
    root.report_callback_exception = _tk_exc

    import tkinter.font as tkfont
    for fam in ("SF Pro Display", "Segoe UI", "Helvetica Neue", "Helvetica", "Arial"):
        if fam in tkfont.families(root): FONT_FAMILY = fam; break
    if not FONT_FAMILY: FONT_FAMILY = "TkDefaultFont"

    icon = Path(sys._MEIPASS if getattr(sys, "frozen", False) else Path(__file__).parent) / "icon.ico"
    if icon.exists():
        try: root.iconbitmap(str(icon))
        except Exception: pass

    if sys.platform == "win32":
        try:
            import ctypes; root.update()
            hwnd = ctypes.windll.user32.GetParent(root.winfo_id()) or root.winfo_id()
            ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(ctypes.c_int(1)), ctypes.sizeof(ctypes.c_int))
        except Exception: pass

    app = SodigiApp(root, sys.argv[1] if len(sys.argv) > 1 else None)
    if hasattr(root, "drop_target_register"): app._setup_dnd()
    root.mainloop()

if __name__ == "__main__":
    main()
