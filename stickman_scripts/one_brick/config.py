"""Configuration, palette, and font utilities for 'One Brick: Twixmas Stickman Short' (36s, 9:16, 60 FPS)."""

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
DURATION = 36.0
TOTAL_FRAMES = int(round(DURATION * FPS))  # 2160 frames

# Calm, low, friendly male narrator (Brian — Deep, Resonant and Comforting)
VOICE_ID = "nPczCjzI2devNBz1zQrb"

# Locked Palette — Stylized 3D room with dark navy walls + flat black stickman + orange scarf
NAVY_WALL_LIT = (30, 46, 78)       # Lit center of dark navy room wall
NAVY_WALL_MID = (19, 30, 54)       # Mid dark navy wall
NAVY_WALL_DARK = (10, 16, 32)      # Corner shadow dark navy
FLOOR_WOOD_LIT = (38, 34, 42)      # Dim stylized wood floor under blue light
FLOOR_WOOD_DARK = (16, 17, 26)     # Shadowed floorboards

STICK_BLACK = (10, 12, 17)         # Flat matte black stickman
STICK_RIM_BLUE = (102, 146, 212)   # Subtle cool rim edge so black silhouette pops on dark navy
STICK_RIM_GOLD = (255, 206, 118)   # Warm golden rim edge in Scene 5/6

SCARF_ORANGE = (242, 118, 34)      # Signature vibrant orange scarf
SCARF_HI = (255, 164, 78)          # Scarf highlight
SCARF_SH = (176, 70, 18)           # Scarf fold shadow

CAL_PAPER = (238, 232, 218)        # Giant off-white calendar paper
CAL_PAPER_SH = (196, 188, 172)     # Calendar page underside / curl shadow
CAL_HEADER_RED = (186, 52, 56)     # Classic calendar header band
CAL_INK = (26, 30, 42)             # Crisp calendar date typography

NOTE_YELLOW = (246, 224, 112)      # Sticky note pale warm yellow
NOTE_YELLOW_SH = (204, 178, 72)    # Sticky note curled shadow edge
NOTE_INK = (44, 42, 36)            # Crisp sticky note handwriting ink

BRICK_RED = (166, 62, 50)          # Cracked terracotta red brick top/front
BRICK_RED_HI = (204, 92, 74)       # Lit brick bevel
BRICK_RED_SH = (98, 34, 28)        # Shadowed brick side
BRICK_CRACK = (38, 16, 16)         # Brick crack lines
BRICK_STAMP = (232, 214, 192)      # Chalky "2026" mark on bricks

SPOT_COOL = (196, 224, 255)        # Overhead ceiling spotlight beam
SPARK_HOT = (255, 232, 150)        # Electrical spotlight sparks
GOLD_WARM = (255, 194, 86)         # Warm golden light radiating from the brick
GOLD_CORE = (255, 236, 172)        # Bright golden brick glow heart

CHAIR_WOOD = (108, 74, 52)         # Stylized wooden chair
CHAIR_WOOD_SH = (62, 42, 30)
CHAIR_WOOD_HI = (146, 104, 74)

# Font lookup (Windows system fonts with clean cross-platform fallback)
_FONT_CACHE: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}

_FONTS = {
    "bold": [r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\calibrib.ttf"],
    "semibold": [r"C:\Windows\Fonts\seguisb.ttf", r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"],
    "regular": [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"],
    "serif_bold": [r"C:\Windows\Fonts\georgiab.ttf", r"C:\Windows\Fonts\palab.ttf", r"C:\Windows\Fonts\timesbd.ttf"],
    "hand": [r"C:\Windows\Fonts\segoesc.ttf", r"C:\Windows\Fonts\comic.ttf", r"C:\Windows\Fonts\segoeui.ttf"],
    "impact": [r"C:\Windows\Fonts\bahnschrift.ttf", r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\impact.ttf"],
}


def get_font(style: str, size: int) -> ImageFont.FreeTypeFont:
    key = (style, size)
    if key not in _FONT_CACHE:
        path = ""
        for p in _FONTS.get(style, _FONTS["bold"]):
            if os.path.exists(p):
                path = p
                break
        _FONT_CACHE[key] = ImageFont.truetype(path, size) if path else ImageFont.load_default()
    return _FONT_CACHE[key]
