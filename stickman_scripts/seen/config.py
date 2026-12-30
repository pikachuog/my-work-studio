"""Configuration and visual style lock for 'Seen' (20s, 1080x1920, 60 FPS)."""

from __future__ import annotations

import os
from PIL import ImageFont

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(BASE_DIR, "out")
KEYFRAME_DIR = os.path.join(OUT_DIR, "keyframes")
AUDIT_DIR = os.path.join(OUT_DIR, "audit")
VO_CACHE = os.path.join(OUT_DIR, "vo_cache")
SFX_CACHE = os.path.join(OUT_DIR, "sfx_cache")

WIDTH = 1080
HEIGHT = 1920
FPS = 60
DURATION = 20.0
TOTAL_FRAMES = int(round(DURATION * FPS))  # 1200 frames

# Exact locked palette: deep ink-blue background + white / red / gold glowing threads
BG_CENTER = (9, 17, 38)        # Deep ink-blue heart (#091126)
BG_EDGE = (3, 7, 19)           # Deeper midnight ink-blue vignette (#030713)
BG_HORIZON = (14, 26, 54)      # Subtle luminous floor horizon glow (#0E1A36)

WHITE_CORE = (248, 250, 255)   # Crisp white thread core
WHITE_GLOW = (175, 208, 255)   # Soft icy-white luminous aura
WHITE_DIM = (155, 174, 208)    # Subtle background prop thread (desk/laptop)

RED_CORE = (255, 92, 104)      # Glowing crimson-red core for Mum's calls
RED_GLOW = (255, 28, 56)       # Rich red bloom
RED_DEEP = (210, 22, 46)

GOLD_CORE = (255, 232, 158)    # Radiant warm gold core
GOLD_GLOW = (248, 174, 42)     # Rich golden bloom
GOLD_DIM = (168, 126, 56)      # Distant dim house in Scene 3

CAPTION_COLOR = (255, 246, 230)  # Warm white serif (#FFF6E6)
CAPTION_GLOW = (255, 228, 185)

# Male narrator voice (George — Warm, Captivating Storyteller, British, fits "Mum")
VOICE_ID = "JBFqnCBsd6RMkjVDRZzb"

# Serif font lookup (Palatino Linotype preferred for poetic warmth, Georgia fallback)
_SERIF_CANDIDATES = [
    r"C:\Windows\Fonts\pala.ttf",
    r"C:\Windows\Fonts\georgia.ttf",
    r"C:\Windows\Fonts\constan.ttf",
    r"C:\Windows\Fonts\times.ttf",
]
_SERIF_ITALIC_CANDIDATES = [
    r"C:\Windows\Fonts\palai.ttf",
    r"C:\Windows\Fonts\georgiai.ttf",
]
_SANS_CANDIDATES = [
    r"C:\Windows\Fonts\segoeuil.ttf",
    r"C:\Windows\Fonts\segoeui.ttf",
    r"C:\Windows\Fonts\arial.ttf",
]

_FONT_CACHE: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}


def _pick_path(candidates: list[str]) -> str:
    for p in candidates:
        if os.path.exists(p):
            return p
    return ""


def get_serif_font(size: int) -> ImageFont.FreeTypeFont:
    key = ("serif", size)
    if key not in _FONT_CACHE:
        p = _pick_path(_SERIF_CANDIDATES)
        _FONT_CACHE[key] = ImageFont.truetype(p, size) if p else ImageFont.load_default()
    return _FONT_CACHE[key]


def get_sans_font(size: int) -> ImageFont.FreeTypeFont:
    key = ("sans", size)
    if key not in _FONT_CACHE:
        p = _pick_path(_SANS_CANDIDATES)
        _FONT_CACHE[key] = ImageFont.truetype(p, size) if p else ImageFont.load_default()
    return _FONT_CACHE[key]
