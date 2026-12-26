"""Shared constants, rich nocturnal blue-green palette, character styles, and track geometry for The Mirror Race V2."""

from __future__ import annotations

import os
from functools import lru_cache
from PIL import ImageFont

# Video specs
WIDTH = 1080
HEIGHT = 1920
FPS = 60
DURATION = 55.0
TOTAL_FRAMES = int(round(DURATION * FPS))  # 3300

# Paths
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(PROJECT_DIR, "out")
KEYFRAME_DIR = os.path.join(OUT_DIR, "keyframes")
AUDIT_DIR = os.path.join(OUT_DIR, "audit")

# Nocturnal Blue-Green Atmospheric Palette
SKY_TOP = (5, 16, 24)             # #051018 deep midnight blue-teal
SKY_MID = (10, 34, 44)            # #0A222C nocturnal ocean teal
SKY_HORIZON = (16, 54, 62)        # #10363E misty emerald-cyan horizon
STADIUM_DARK = (7, 22, 30)        # far stadium silhouette
STADIUM_MID = (12, 36, 46)        # mid bleacher & rail layer
TRACK_DARK = (9, 24, 31)          # wet dark slate-teal asphalt
TRACK_LANE_ALT = (13, 33, 42)     # subtle alternating lane sheen
LANE_GLOW = (38, 214, 178)        # #26D6B2 glowing mint-cyan lane stripes
LANE_DIM = (28, 92, 102)          # subtle lane tick marks

# Accent & UI colors
TEXT_LIGHT = (238, 250, 248)      # crisp off-white UI text
EMERALD = (16, 217, 152)          # #10D998 hero neon emerald accent
CYAN = (56, 242, 230)             # #38F2E6 electric cyan ghost & floodlights
CORAL_RED = (255, 77, 109)        # #FF4D6D hero headband + strain + pressure HUD
GOLD = (255, 209, 102)            # #FFD166 breakthrough aura, gold ghost, finish ribbon
GOLD_BRIGHT = (255, 241, 184)     # #FFF1B8 bright highlight core

# Distinct Character Styles (body, jersey, shorts, shoe, accent, headband/visor)
HERO_STYLE = {
    "name": "hero",
    "body": (240, 250, 248),       # crisp luminous white-mint silhouette
    "jersey": (16, 217, 152),      # neon emerald singlet
    "jersey_stripe": (225, 255, 245),
    "shorts": (14, 42, 54),        # deep teal athletic shorts
    "shoe": (56, 242, 230),        # glowing cyan-mint trainers
    "headband": (255, 77, 109),    # coral-red flowing headband
    "visor": None,
    "wristband": (16, 217, 152),
    "bib": None,
}

GIANT_STYLES = [
    {   # Giant 1 (Lane 0 - The Titan): broad steel-blue, deep navy jersey + white stripe
        "name": "titan",
        "body": (148, 190, 218),
        "jersey": (24, 58, 94),
        "jersey_stripe": (122, 198, 245),
        "shorts": (15, 34, 56),
        "shoe": (88, 166, 255),
        "headband": None,
        "visor": None,
        "wristband": (122, 198, 245),
        "bib": "01",
    },
    {   # Giant 2 (Lane 1 - The Phantom): sleek cyan-silver, deep petrol vest + glowing cyan visor
        "name": "phantom",
        "body": (166, 214, 222),
        "jersey": (16, 78, 92),
        "jersey_stripe": (56, 242, 230),
        "shorts": (11, 42, 52),
        "shoe": (56, 242, 230),
        "headband": None,
        "visor": (56, 242, 230),
        "wristband": None,
        "bib": "02",
    },
    {   # Giant 3 (Lane 2 - The Juggernaut): pale seafoam-silver, forest-emerald singlet + lime trim
        "name": "juggernaut",
        "body": (184, 222, 212),
        "jersey": (20, 74, 62),
        "jersey_stripe": (92, 235, 168),
        "shorts": (14, 46, 40),
        "shoe": (92, 235, 168),
        "headband": (92, 235, 168),
        "visor": None,
        "wristband": (92, 235, 168),
        "bib": "03",
    },
]

# Skeleton proportions (world px at scale=1.0; ~285 px tall)
STICK_STROKE = 14
HEAD_R_BASE = 27.0
NECK_LEN = 13.0
TORSO_LEN = 88.0
THIGH_LEN = 67.0
SHIN_LEN = 67.0
UPPER_ARM_LEN = 52.0
FOREARM_LEN = 48.0

SCALE_HERO = 1.00
SCALE_GIANT = 1.42

# Stride distance per half-cycle (tuned precisely to FK sweep so stance foot kisses ground!)
STRIDE_HERO_PX = 188.0
STRIDE_GIANT_PX = 278.0

# Track lanes (screen-like y: lower y = further back/up on screen, higher y = foreground)
LANE_Y = {
    0: -255.0,
    1: -170.0,
    2: -85.0,
    3: 0.0,
}
LANE_SCALE = {
    0: 0.86,
    1: 0.91,
    2: 0.95,
    3: 1.00,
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
