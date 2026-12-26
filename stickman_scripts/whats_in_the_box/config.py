"""Shared constants, cozy nocturnal winter palette, character styles, and font helpers for What's in the Box."""

from __future__ import annotations

import os
from functools import lru_cache
from PIL import ImageFont

# Video specs
WIDTH = 1080
HEIGHT = 1920
FPS = 60
DURATION = 52.0
TOTAL_FRAMES = int(round(DURATION * FPS))  # 3120

# Paths
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(PROJECT_DIR, "out")
KEYFRAME_DIR = os.path.join(OUT_DIR, "keyframes")
AUDIT_DIR = os.path.join(OUT_DIR, "audit")

# Nocturnal Holiday Blue-Green + Warm Hearth Amber Palette
NIGHT_TOP = (5, 16, 26)            # deep winter midnight blue
NIGHT_MID = (10, 32, 44)           # deep pine teal
NIGHT_HORIZON = (18, 52, 62)       # misty winter cyan-pine

ROOM_WARM_BG = (22, 34, 38)        # cozy dark pine-charcoal wall (Builder)
ROOM_WARM_FLOOR = (32, 26, 22)     # warm dark wood floor
ROOM_COLD_BG = (11, 20, 30)        # chilly dark slate-blue wall (Waiter)
ROOM_COLD_FLOOR = (14, 22, 30)     # cold dark slate floor

SNOW_LIGHT = (218, 238, 242)       # soft cool moonlight snow
TEXT_LIGHT = (242, 248, 246)       # crisp warm off-white title text
CYAN = (68, 232, 224)              # cool winter accent / phone blue
PHONE_BLUE = (72, 148, 255)        # chilly blue screen glare
EMERALD = (24, 198, 138)           # holiday pine emerald
PINE_DARK = (12, 54, 44)           # evergreen tree dark
PINE_MID = (18, 78, 60)            # evergreen tree lit edge
CORAL_RED = (232, 72, 85)          # festive ribbon / contrast accent
AMBER = (245, 158, 42)             # cozy lamp / fireplace warmth
GOLD = (255, 209, 102)             # earned gift explosion gold
GOLD_BRIGHT = (255, 244, 198)      # bright highlight core
DUST_GREY = (112, 126, 138)        # empty cardboard puff

# Distinct Character Styles (cozy winter clothing!)
BUILDER_STYLE = {
    "body": (240, 246, 244),       # luminous warm white
    "sweater": (22, 158, 108),     # cozy emerald holiday knit sweater
    "stripe": (255, 214, 120),     # warm gold sweater stripe
    "pants": (22, 38, 48),         # deep navy trousers
    "beanie": (245, 166, 48),      # warm amber-gold knit beanie
    "beanie_trim": (255, 232, 172),
    "scarf": (232, 72, 85),        # festive coral-red knit scarf
    "shoes": (96, 62, 38),         # warm winter boots
}

WAITER_STYLE = {
    "body": (182, 196, 210),       # cooler pale slate
    "sweater": (68, 82, 98),       # muted grey-blue lazy hoodie
    "stripe": (96, 114, 132),      # faint hood seam
    "pants": (34, 44, 56),         # dark slate sweatpants
    "beanie": None,
    "beanie_trim": None,
    "scarf": None,
    "shoes": (58, 68, 80),         # dull house slippers
}

_FONT_CANDIDATES = [
    r"C:\Windows\Fonts\segoeuib.ttf",
    r"C:\Windows\Fonts\arialbd.ttf",
    r"C:\Windows\Fonts\bahnschrift.ttf",
    r"C:\Windows\Fonts\verdanab.ttf",
]


@lru_cache(maxsize=32)
def get_font(size: int) -> ImageFont.FreeTypeFont:
    for path in _FONT_CANDIDATES:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()
