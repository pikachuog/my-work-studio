"""Configuration, palette, and scene timing for 'JUST 5 MINUTES' (Silent 60 FPS Stickman Short)."""
from __future__ import annotations

import os
from pathlib import Path
from PIL import ImageFont

WIDTH = 1080
HEIGHT = 1920
FPS = 60
DURATION = 30.0
TOTAL_FRAMES = int(round(DURATION * FPS))  # 1,800 frames

BASE_DIR = Path(__file__).resolve().parent
OUT_DIR = BASE_DIR / "out"
KEYFRAME_DIR = OUT_DIR / "keyframes"
AUDIT_DIR = OUT_DIR / "audit"
SFX_DIR = OUT_DIR / "sfx"
THUMB_DIR = OUT_DIR / "thumbnails"

# Rich cinematic illustration palette (deep midnight navy -> cold neon cyan -> warm sunrise gold)
WALL_DARK = (22, 32, 58)
WALL_MID = (34, 48, 86)
WALL_TRIM = (50, 68, 114)
FLOOR_DARK = (26, 20, 26)
FLOOR_WOOD = (56, 40, 32)
FLOOR_HI = (94, 68, 48)

STICK_BLACK = (10, 12, 18)
RIM_GOLD = (255, 208, 128)
RIM_CYAN = (110, 220, 255)
RIM_MOON = (165, 190, 230)

SCARF_ORANGE = (242, 118, 34)
SCARF_HI = (255, 164, 82)
SCARF_SH = (168, 66, 14)

CYAN_NEON = (66, 214, 255)
CYAN_DEEP = (24, 118, 196)
GOLD_WARM = (255, 206, 92)
GOLD_GLOW = (255, 232, 162)
RED_ALERT = (255, 68, 84)
PINK_HEART = (255, 92, 146)

# Exact story cue timestamps (seconds) — synchronized between visuals & wordless soundscape!
CUES = {
    "s1_end": 4.0,
    "ping_t": 1.35,
    "pickup_t": 2.35,
    "s2_end": 11.5,
    "s3_end": 17.5,
    "blackout_t": 17.55,
    "ember_notice_t": 19.8,
    "s4_end": 21.5,
    "phone_thud_t": 22.25,
    "curtain_open_t": 24.45,
    "s5_end": 27.2,
    "final_buzz_t": 27.75,
    "title_in_t": 27.85,
}

_FONT_CACHE: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}


def get_font(weight: str = "bold", size: int = 44) -> ImageFont.FreeTypeFont:
    key = (weight, size)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    candidates = {
        "bold": [
            r"C:\Windows\Fonts\segoeuib.ttf",
            r"C:\Windows\Fonts\bahnschrift.ttf",
            r"C:\Windows\Fonts\arialbd.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ],
        "serif": [
            r"C:\Windows\Fonts\georgiab.ttf",
            r"C:\Windows\Fonts\timesbd.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
        ],
        "regular": [
            r"C:\Windows\Fonts\segoeui.ttf",
            r"C:\Windows\Fonts\arial.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ],
    }
    for path in candidates.get(weight, candidates["bold"]):
        if os.path.exists(path):
            f = ImageFont.truetype(path, size)
            _FONT_CACHE[key] = f
            return f
    f = ImageFont.load_default()
    _FONT_CACHE[key] = f
    return f
