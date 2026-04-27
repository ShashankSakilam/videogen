"""
config.py — Central configuration for the Text-to-Video AI Generator.

Loads environment variables from .env and exposes project-wide constants.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# ── Load .env ──────────────────────────────────────────────────────────────────
load_dotenv(override=True)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
PEXELS_API_KEY = os.getenv("PEXELS_API_KEY")

# ── Validate keys ─────────────────────────────────────────────────────────────
def validate_keys():
    """Raise an error if required API keys are missing."""
    missing = []
    if not GROQ_API_KEY or GROQ_API_KEY == "your_groq_api_key_here":
        missing.append("GROQ_API_KEY")
    if not PEXELS_API_KEY or PEXELS_API_KEY == "your_pexels_api_key_here":
        missing.append("PEXELS_API_KEY")
    if missing:
        print(f"[ERROR] Missing API keys: {', '.join(missing)}")
        print("   Please create a .env file — see .env.example for the template.")
        sys.exit(1)

# ── Directories ────────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent
TEMP_DIR = BASE_DIR / "temp"
OUTPUT_DIR = BASE_DIR / "output"

TEMP_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

# ── FFmpeg (required by Whisper and MoviePy) ──────────────────────────────────
# If ffmpeg is not on PATH, try to find it via imageio-ffmpeg and symlink it.
import shutil as _shutil

def _setup_ffmpeg():
    """Ensure `ffmpeg` is accessible on PATH by dropping it in the project root."""
    if _shutil.which("ffmpeg"):
        return  # Already available

    try:
        import imageio_ffmpeg
        _ffmpeg_src = imageio_ffmpeg.get_ffmpeg_exe()
        _ffmpeg_dest = str(BASE_DIR / "ffmpeg.exe") if sys.platform == "win32" else str(BASE_DIR / "ffmpeg")
        if not os.path.isfile(_ffmpeg_dest):
            _shutil.copy2(_ffmpeg_src, _ffmpeg_dest)
        # Add root dir to PATH just in case
        _root_str = str(BASE_DIR)
        if _root_str not in os.environ.get("PATH", ""):
            os.environ["PATH"] = _root_str + (";" if sys.platform == "win32" else ":") + os.environ.get("PATH", "")
    except ImportError:
        print("[WARN] ffmpeg not found and imageio-ffmpeg not installed.")
        print("       Install it with: pip install imageio-ffmpeg")

_setup_ffmpeg()

# ── ImageMagick (Windows) ─────────────────────────────────────────────────────
# MoviePy needs to know where ImageMagick lives on Windows.
# We set IMAGEMAGICK_BINARY *and* add the directory to PATH so the `magick`
# command is discoverable at runtime.
if sys.platform == "win32":
    _candidates = [
        r"C:\Program Files\ImageMagick-7.1.2-Q16-HDRI",
        r"C:\Program Files\ImageMagick-7.1.1-Q16-HDRI",
        r"C:\Program Files\ImageMagick-7.1.0-Q16-HDRI",
    ]
    for _dir in _candidates:
        _exe = os.path.join(_dir, "magick.exe")
        if os.path.isfile(_exe):
            os.environ["IMAGEMAGICK_BINARY"] = _exe
            # Also add to PATH so subprocess calls to `magick` succeed
            if _dir not in os.environ.get("PATH", ""):
                os.environ["PATH"] = _dir + ";" + os.environ.get("PATH", "")
            break

# ── Model / voice defaults ────────────────────────────────────────────────────
GROQ_MODEL = "llama-3.3-70b-versatile"
TTS_VOICE = "en-US-ChristopherNeural"
WHISPER_MODEL = "base"

# ── Video defaults ─────────────────────────────────────────────────────────────
VIDEO_WIDTH = 1080
VIDEO_HEIGHT = 1920
VIDEO_FPS = 30

# ── Font for subtitles ────────────────────────────────────────────────────────
# Pillow on Windows requires the full .ttf path, not just the font family name.
if sys.platform == "win32":
    _font_candidates = [
        r"C:\Windows\Fonts\arialbd.ttf",   # Arial Bold
        r"C:\Windows\Fonts\arial.ttf",      # Arial Regular
        r"C:\Windows\Fonts\impact.ttf",     # Impact
    ]
    SUBTITLE_FONT = next((f for f in _font_candidates if os.path.isfile(f)), "Arial")
else:
    SUBTITLE_FONT = "Arial"
