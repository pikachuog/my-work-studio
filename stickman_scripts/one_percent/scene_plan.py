"""Master timeline, palette, honest exponential curves, camera, and audio-cue sync.

Shared single source of truth for BOTH render_video.py and build_sound_design.py
so picture and 120 BPM phonk soundtrack stay frame-locked to the millisecond.
"""

from dataclasses import dataclass
import math
from typing import Dict, List, Tuple

from core_math import (
    clamp,
    ease_in_cubic,
    ease_in_out_cubic,
    ease_in_out_sine,
    ease_out_back,
    ease_out_cubic,
    ease_out_expo,
    inv_lerp,
    lerp,
    remap,
    smootherstep,
    smoothstep,
)

# ---------------------------------------------------------------------------
# VIDEO & MUSIC LOCK
# ---------------------------------------------------------------------------
WIDTH = 1080
HEIGHT = 1920
FPS = 60
DURATION = 40.0
TOTAL_FRAMES = int(round(DURATION * FPS))  # 2,400

BPM = 120.0
BEAT_SEC = 60.0 / BPM          # 0.5 s
BAR_SEC = BEAT_SEC * 4.0       # 2.0 s
TOTAL_BARS = int(DURATION / BAR_SEC)  # 20 bars

MAX_DAYS = 365
Y_AXIS_MAX = 40.0              # Honest fixed y-axis: 0 -> 40

# Split screen divider
SPLIT_X = WIDTH // 2           # 540
DIVIDER_W = 4

# Honest graph vertical range (safe inside 9:16 mobile frame)
GRAPH_TOP_Y = 470.0            # value = 40.0
GRAPH_FLOOR_Y = 1480.0         # value = 0.0
GRAPH_HEIGHT = GRAPH_FLOOR_Y - GRAPH_TOP_Y  # 1010 px (25.25 px/unit)

# ---------------------------------------------------------------------------
# PALETTE LOCK (dark minimalist cinematic stickman VS)
# ---------------------------------------------------------------------------
BG_BLACK = (5, 5, 8)           # #050508
BG_CHARCOAL = (12, 14, 21)     # #0C0E15
BG_PANEL = (16, 19, 28)
GRID_LINE = (36, 40, 52)
GRID_TEXT = (86, 92, 108)

WHITE = (245, 246, 250)        # #F5F6FA
WHITE_DIM = (200, 206, 218)
GOLD = (242, 193, 78)          # #F2C14E
GOLD_BRIGHT = (255, 226, 138)  # #FFE28A
GOLD_DEEP = (196, 138, 28)
RED_CORE = (230, 57, 70)       # #E63946
RED_GLOW = (255, 92, 102)      # #FF5C66
GREY = (92, 97, 108)           # #5C616C
GREY_LIGHT = (146, 152, 166)
GREY_DARK = (46, 49, 58)
PHONE_BLUE = (74, 168, 255)
AMBER = (235, 168, 72)

# Blue-green / Cyan-Teal typography accent palette (for writeups & HUD!)
CYAN = (56, 189, 248)          # #38BDF8 sky-cyan
TEAL = (45, 212, 191)          # #2DD4BF teal-mint
AQUA = (94, 234, 212)          # #5EEAD4 bright aqua-green
ICE = (186, 230, 253)          # #BAE6FD ice-blue

# Character distinct tint palette
HERO_BODY = (245, 248, 252)    # crisp warm-white ivory
RIVAL_BODY = (148, 174, 200)   # cool steel-slate blue
FRIEND1_BODY = (122, 198, 178) # sage-teal
FRIEND2_BODY = (166, 152, 208) # soft slate-lavender
FRIEND3_BODY = (204, 164, 128) # warm dusty sand

# ---------------------------------------------------------------------------
# SCENE BOUNDARIES & KEY SYNC POINTS
# ---------------------------------------------------------------------------
SCENES = [
    ("S1_HOOK", 0.0, 2.0),
    ("S2_HABITS", 2.0, 10.0),
    ("S3_LAUGH", 10.0, 16.0),
    ("S4_PLATEAU", 16.0, 20.0),
    ("S5_SILENCE", 20.0, 22.0),
    ("S6_DECISION", 22.0, 24.0),
    ("S7_DROP", 24.0, 32.0),
    ("S8_THE_HAND", 32.0, 36.0),
    ("S9_ENDING", 36.0, 40.0),
]

T_HOOK_HIT = 0.0
T_HABIT_START = 2.0
T_HABIT_END = 10.0
T_NO_DIFF_TEXT = 8.0
T_LAUGH_START = 10.0
T_BUBBLE_LAUGH = 13.0
T_PLATEAU_START = 16.0
T_SILENCE_START = 20.0
T_HEARTBEAT = 20.9
T_DECISION_START = 22.0
T_SHATTER = 22.5
T_PRE_DROP_GAP = 23.5
T_DROP = 24.0
T_CLIMB_WALL = 26.0
T_DROP_SPLIT = 28.0
T_BREAKTHROUGH = 30.0
T_HAND_START = 32.0
T_SLIDE_START = 32.7
T_BUBBLE_START = 33.8
T_CARD_HANDOVER = 34.5
T_COUNTER_RESET = 34.7
T_END_START = 36.0
T_FINAL_HIT = 39.5

# Voiceover cues — generous natural pacing with breathing room around music hits!
VO_CUES = [
    ("vo1", 0.35, 2.75, "Same guy. Two choices."),
    ("vo2", 20.12, 22.05, "This is where most people quit."),
    ("vo3", 36.25, 39.25, "Day one... or one day?"),
]

# Slam texts during THE DROP (blue-green glowing feel!)
SLAM_TEXTS = [
    (24.0, 25.95, "1.01³⁶⁵", AQUA, 168),
    (26.0, 27.95, "=", ICE, 220),
    (28.0, 29.95, "37.8×", TEAL, 162),
    (30.0, 31.95, "0.99³⁶⁵ = 0.03", CYAN, 94),
]

# Speech bubbles (max 4 words, <= 1 red word)
SPEECH_BUBBLES = [
    # (start, end, side, words_list[(word, color)], anchor_hint)
    (12.85, 14.85, "right", [("BRO,", WHITE), ("WHY", WHITE), ("BOTHER?", RED_CORE)]),
    (33.70, 35.30, "center", [("START", WHITE), ("TODAY.", GOLD)]),
]

# 16 beat-synced habit cuts (2.0s -> 10.0s, one every 0.5s beat)
HABIT_BEATS: List[Tuple[str, str, str, str]] = [
    # (left_pose, right_pose, left_micro_label, right_micro_label)
    ("alarm_getup",    "snooze_roll",  "WAKE UP",    "SNOOZE"),
    ("pushup",         "chips",        "1 PUSH-UP",  "SNACK"),
    ("read_book",      "scroll_phone", "1 PAGE",     "SCROLL"),
    ("drink_water",    "drink_soda",   "WATER",      "SODA"),
    ("jog",            "couch_sink",   "MOVE",       "COUCH"),
    ("write_notebook", "gamepad",      "PLAN",       "ESCAPE"),
    ("stretch",        "yawn",         "STRETCH",    "LATER"),
    ("sleep_early",    "phone_3am",    "EARLY SLEEP","3 AM"),
    ("alarm_getup",    "snooze_roll",  "REPEAT",     "SNOOZE"),
    ("pushup",         "chips",        "2 PUSH-UPS", "SNACK"),
    ("read_book",      "scroll_phone", "2 PAGES",    "SCROLL"),
    ("drink_water",    "drink_soda",   "WATER",      "SODA"),
    ("jog",            "couch_sink",   "CONSISTENT", "COUCH"),
    ("write_notebook", "gamepad",      "FOCUS",      "ESCAPE"),
    ("stretch",        "yawn",         "DISCIPLINE", "LATER"),
    ("sleep_early",    "phone_3am",    "REST",       "3 AM"),
]

# Beat-synced SFX event names for each habit pair
HABIT_SFX = [
    "alarm", "crunch", "page", "water",
    "foot", "pen", "whoosh", "phone",
    "alarm", "crunch", "page", "water",
    "foot", "pen", "whoosh", "phone",
]

# ---------------------------------------------------------------------------
# HONEST MATH & DAY PROGRESSION
# ---------------------------------------------------------------------------
def val_better(day: float) -> float:
    return 1.01 ** clamp(day, 0.0, float(MAX_DAYS))


def val_worse(day: float) -> float:
    return 0.99 ** clamp(day, 0.0, float(MAX_DAYS))


def val_to_y(val: float, floor_y: float = GRAPH_FLOOR_Y, top_y: float = GRAPH_TOP_Y) -> float:
    frac = clamp(val / Y_AXIS_MAX, 0.0, 1.08)
    return floor_y - frac * (floor_y - top_y)


def get_day(t: float) -> float:
    """Monotone piecewise day counter locked to script milestones."""
    if t < 2.0:
        return 1.0
    if t < 10.0:
        return remap(t, 2.0, 10.0, 1.0, 30.0)
    if t < 16.0:
        return remap(t, 10.0, 16.0, 30.0, 100.0, ease_in_out_sine)
    if t < 20.0:
        return remap(t, 16.0, 20.0, 100.0, 181.0, ease_in_out_sine)
    if t < 22.0:
        return 181.0
    if t < 24.0:
        return remap(t, 22.0, 24.0, 181.0, 250.0, ease_in_cubic)
    if t < 31.4:
        return remap(t, 24.0, 31.4, 250.0, 365.0, ease_in_out_cubic)
    return 365.0


def get_scene(t: float) -> str:
    for name, t0, t1 in SCENES:
        if t0 <= t < t1:
            return name
    return SCENES[-1][0]


def get_beat_index(t: float) -> int:
    return int(math.floor(t / BEAT_SEC))


def get_beat_phase(t: float) -> float:
    """0.0 right on beat downbeat -> 1.0 just before next beat."""
    return (t % BEAT_SEC) / BEAT_SEC


def get_beat_pulse(t: float, decay: float = 5.5) -> float:
    """Snappy exponential pulse on each 120 BPM beat (stronger after drop)."""
    if T_SILENCE_START <= t < T_DECISION_START or T_PRE_DROP_GAP <= t < T_DROP:
        return 0.0
    if t < T_HABIT_START:
        # Only cold hit at 0.0
        return math.exp(-t * 6.0)
    if t >= T_END_START:
        if t >= T_FINAL_HIT:
            return math.exp(-(t - T_FINAL_HIT) * 5.0)
        return 0.0
    bp = get_beat_phase(t)
    # Half-time feel in S8 (32-36s)
    if T_HAND_START <= t < T_END_START:
        bp2 = (t % 1.0) / 1.0
        return math.exp(-bp2 * 4.5) * 0.55
    strength = 1.0 if t >= T_DROP else 0.45
    return math.exp(-bp * decay) * strength


def get_expansion(t: float) -> float:
    """0.0 = split screen (50/50), 1.0 = fullscreen left (hero) lane."""
    if t < 19.6:
        return 0.0
    if t < 20.3:
        return ease_in_out_cubic(inv_lerp(19.6, 20.3, t))
    if t < 27.7:
        return 1.0
    if t < 28.2:
        return 1.0 - ease_in_out_cubic(inv_lerp(27.7, 28.2, t))
    if t < 29.7:
        return 0.0
    if t < 30.15:
        return ease_in_out_cubic(inv_lerp(29.7, 30.15, t))
    return 1.0


def get_lane_rects(t: float) -> Tuple[Tuple[int, int, int, int], Tuple[int, int, int, int]]:
    """Return (left_rect, right_rect) as (x0, y0, x1, y1)."""
    exp = get_expansion(t)
    left_w = int(round(lerp(SPLIT_X - DIVIDER_W // 2, WIDTH, exp)))
    left_rect = (0, 0, left_w, HEIGHT)
    right_x0 = int(round(lerp(SPLIT_X + DIVIDER_W // 2, WIDTH, exp)))
    right_rect = (right_x0, 0, WIDTH, HEIGHT)
    return left_rect, right_rect


def get_camera_shake(t: float) -> Tuple[float, float]:
    """Overscan-safe shake vector (px) on big impact hits."""
    sx, sy = 0.0, 0.0
    impacts = [
        (0.0, 0.30, 18.0),      # cold 808 hit
        (22.5, 0.28, 12.0),     # QUIT shatter
        (24.0, 0.45, 28.0),     # MASSIVE DROP
        (26.0, 0.22, 14.0),     # '=' slam + wall start
        (28.0, 0.28, 20.0),     # '37.8x' slam
        (30.0, 0.32, 22.0),     # breakthrough
        (39.5, 0.30, 18.0),     # final loop hit
    ]
    for t0, dur, amp in impacts:
        dt = t - t0
        if 0.0 <= dt < dur:
            env = (1.0 - dt / dur) ** 2
            sx += math.sin(dt * 95.0) * amp * env
            sy += math.cos(dt * 112.0 + 0.7) * amp * 0.78 * env
    return sx, sy


def get_flash_alpha(t: float) -> Tuple[Tuple[int, int, int], float]:
    """Screen-space impact flash color & alpha."""
    flashes = [
        (0.0, 0.22, WHITE, 0.32),
        (22.5, 0.20, RED_GLOW, 0.38),
        (24.0, 0.38, GOLD_BRIGHT, 0.68),
        (26.0, 0.16, GOLD_BRIGHT, 0.22),
        (28.0, 0.20, GOLD, 0.28),
        (30.0, 0.28, GOLD_BRIGHT, 0.48),
        (34.5, 0.28, GOLD_BRIGHT, 0.25),
        (39.5, 0.25, WHITE, 0.35),
    ]
    best_c = WHITE
    best_a = 0.0
    for t0, dur, col, peak in flashes:
        dt = t - t0
        if 0.0 <= dt < dur:
            a = peak * ((1.0 - dt / dur) ** 2.2)
            if a > best_a:
                best_a = a
                best_c = col
    return best_c, best_a


def get_rain_intensity(t: float) -> float:
    """Rain only falls in the left (1% Better) lane during S3->S4 (the hard lonely stretch)."""
    if t < 9.8 or t > 20.6:
        return 0.0
    if t < 11.2:
        return ease_in_out_sine(inv_lerp(9.8, 11.2, t))
    if t < 18.8:
        return 0.92
    return 0.92 * (1.0 - ease_in_out_sine(inv_lerp(18.8, 20.6, t)))


def get_header_title(t: float) -> Tuple[str, str, Tuple[int, int, int]]:
    """Top headline text with blue-green cyan/teal editorial feel."""
    if t < 10.0:
        return "WHO WINS IN", "365 DAYS?", AQUA
    if t < 20.0:
        return "NOBODY", "NOTICES.", CYAN
    if t < 24.0:
        return "DAY", "181", RED_CORE
    if t < 32.0:
        return "THE", "COMPOUND", AQUA
    if t < 36.0:
        return "DAY", "365", TEAL
    return "", "", ICE


def get_card_handover_progress(t: float) -> float:
    if t < T_CARD_HANDOVER - 0.5:
        return 0.0
    return clamp(inv_lerp(T_CARD_HANDOVER - 0.5, T_CARD_HANDOVER + 0.15, t))


def is_right_flipped_to_better(t: float) -> bool:
    return t >= T_COUNTER_RESET
