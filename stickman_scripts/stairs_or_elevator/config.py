"""Shared constants, palette, world geometry, and font helpers for Stairs or Elevator."""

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

# Output paths
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(PROJECT_DIR, "out")
KEYFRAME_DIR = os.path.join(OUT_DIR, "keyframes")
CONTACT_DIR = os.path.join(OUT_DIR, "contact_sheets")

# Palette lock (RGB tuples + hex)
BG_COLOR = (245, 243, 238)         # #F5F3EE off-white paper
WALL_FILL = (237, 234, 227)        # subtle warm off-white for sheer wall interior
TOWER_BG_FILL = (241, 239, 233)    # whisper-soft tower backdrop
GLASS_FILL = (221, 227, 232)       # #DDE3E8 glass elevator car
INK = (17, 17, 17)                 # #111111 pure black stickmen & bold text
LINE_GREY = (140, 140, 140)        # #8C8C8C thin grey line art + necktie
LINE_LIGHT = (195, 195, 192)       # faint background floor guides / clouds
RED = (215, 38, 61)                # #D7263D headband + strain marks
GOLD = (242, 183, 5)               # #F2B705 star + strength glow
GOLD_BRIGHT = (255, 226, 138)      # #FFE28A highlight core

# Stroke widths (at 1x scale)
STICK_STROKE = 14
HEAD_RADIUS = 34
ENV_STROKE = 4
TOWER_EDGE_STROKE = 6

# Character proportions (world px at 1x)
# Scale factor keeps A ~6% taller than B
SCALE_A = 1.06
SCALE_B = 1.00

# Base skeleton dimensions (for scale=1.0, total standing height ~ 245px ~ 1:5.5 head-to-body ratio)
SEG = {
    "head_r": 22.0,          # visual circle radius is 34 at close scale or 22*1.45 -> use 26/34 nicely
    "neck": 14.0,
    "torso": 72.0,
    "thigh": 56.0,
    "shin": 56.0,
    "upper_arm": 44.0,
    "forearm": 42.0,
    "shoulder_w": 16.0,      # slight width offset for depth clarity
    "hip_w": 8.0,
}
# Note: in close-ups / standard scale we draw character at base char_scale ~1.0
# Let's tune total height: head top to foot bottom:
# foot=0, shin=56, thigh=56, pelvis=112, torso=72, neck=14 (shoulder->neck=198), head center=226, head_r=30 -> top=256
# With head diameter 60 vs total 256 -> ~1:4.3, or head_r=26 (d=52) vs total 286 -> 1:5.5!
# Let's use the exact 1:5.5 ratio from the master prompt while keeping thick 14px ink limbs:
HEAD_R_BASE = 28.0           # diameter 56; total height ~ 300px -> ~1:5.4
NECK_LEN = 14.0
TORSO_LEN = 92.0
THIGH_LEN = 68.0
SHIN_LEN = 68.0
UPPER_ARM_LEN = 54.0
FOREARM_LEN = 50.0
FOOT_NUB_LEN = 14.0

# World coordinate system (y=0 is ground, negative y goes UP)
GROUND_Y = 0.0
TOWER_LEFT = 270.0
TOWER_RIGHT = 850.0
TOWER_CENTER_X = 560.0

# Elevator shaft (left side of tower)
SHAFT_LEFT = 285.0
SHAFT_RIGHT = 465.0
SHAFT_CENTER_X = (SHAFT_LEFT + SHAFT_RIGHT) * 0.5  # 375.0
CAR_W = 154.0
CAR_H = 365.0

# Divider / spine between shaft and stairs
DIVIDER_X = 485.0

# Stairs (right side of tower)
STAIR_LEFT = 500.0
STAIR_RIGHT = 820.0
STAIR_STEPS_PER_FLOOR = 8
FLOOR_H = 300.0
STEP_DX = 40.0                                     # 8 * 40 = 320
STEP_DY = FLOOR_H / STAIR_STEPS_PER_FLOOR          # 37.5

# Tower height: 28 floors * 300 = 8400 px + 380 px sheer wall = 8780 px (~9000 px)
NUM_FLOORS = 28
LEDGE_Y = -NUM_FLOORS * FLOOR_H                   # -8400.0
WALL_H = 380.0
TOP_Y = LEDGE_Y - WALL_H                           # -8780.0

# Sheer wall column (rises cleanly above ledge to the right of the elevator shaft)
WALL_LEFT = 478.0
WALL_RIGHT = 826.0
WALL_CENTER_X = (WALL_LEFT + WALL_RIGHT) * 0.5     # 652.0

# Gold star above top platform (centered over sheer wall, cleanly above stickmen heads)
STAR_X = WALL_CENTER_X
STAR_Y = TOP_Y - 425.0
STAR_OUTER_R = 54.0
STAR_INNER_R = 23.0

# 6 climbing hold nubs on the sheer wall (for B's IK-locked wall climb)
WALL_HOLDS = [
    (600.0, LEDGE_Y - 70.0),
    (704.0, LEDGE_Y - 122.0),
    (594.0, LEDGE_Y - 182.0),
    (708.0, LEDGE_Y - 236.0),
    (598.0, LEDGE_Y - 294.0),
    (698.0, LEDGE_Y - 344.0),
]

# Elevator car stops just below the ledge (its floor aligns with LEDGE_Y)
ELEV_BASE_FLOOR_Y = GROUND_Y
ELEV_JAM_FLOOR_Y = LEDGE_Y + 8.0   # slight jolt just below ledge

# Fonts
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
