"""Single source of truth for shots, title writeups, SFX cues, and narrator script in What's in the Box."""

from __future__ import annotations

from typing import Tuple
from config import AMBER, CORAL_RED, CYAN, EMERALD, GOLD

# 7 cohesive shots across 52.0 s
SHOTS = [
    ("S1",  0.0,  5.5, "Establishing snowy twin homes on Boxing Day Eve"),
    ("S2",  5.5, 19.5, "Split-screen winter nights: Builder working vs Waiter scrolling"),
    ("S3", 19.5, 22.8, "Dawn transition: snow stops, Boxing Day morning arrives"),
    ("S4", 22.8, 30.8, "Full screen — The Waiter unboxes: NOTHING inside (hollow dust & sigh)"),
    ("S5", 30.8, 41.2, "Full screen — The Builder unboxes: GOLDEN EXPLOSION of earned gifts!"),
    ("S6", 41.2, 46.8, "Split-screen aftermath contrast: cold empty room vs warm glowing home"),
    ("S7", 46.8, 52.0, "Snowy morning pullback over the glowing window & closing moral title"),
]

# Editorial upper-sky title writeups (NOT rolling subtitles!)
TITLE_WRITEUPS = [
    # (start_s, end_s, eyebrow, title, subtitle, accent)
    (0.20,  4.60, "BOXING DAY SPECIAL", "WHAT'S IN THE BOX?",     "Two homes. One morning.",     GOLD),
    (7.20, 16.80, "NIGHT AFTER NIGHT",  "ONE BUILT. ONE WAITED.", "",                            CYAN),
    (24.20, 30.20, "NO EFFORT",         "EMPTY.",                 "",                            CORAL_RED),
    (32.80, 40.20, "THE WORK PAID",     "EARNED.",                "",                            GOLD),
    (42.40, 52.00, "THE MORAL",         "YOU UNBOX WHAT YOU PACK.", "Do the work.",              EMERALD),
]

# Exact cue timestamps shared with build_sound.py
CUES = {
    "s1_start": 0.0,
    "split_start": 5.5,
    "morning_chime": 20.0,
    "waiter_approach": 23.0,
    "waiter_rip": 25.0,
    "waiter_lid_open": 25.6,
    "waiter_sigh": 27.0,
    "waiter_slump": 27.6,
    "builder_approach": 31.0,
    "builder_untie": 32.8,
    "builder_lid_open": 33.8,     # huge warm golden reveal!
    "gifts_rise_peak": 36.2,
    "aftermath_split": 41.2,
    "pullback_start": 46.8,
    "end_time": 52.0,
}

# Warm British female narrator ('Cate') script — short, poignant, well-spaced!
VO_LINES = [
    ("vo1",  0.55, "Boxing Day. Everyone wants something waiting inside the box."),
    ("vo2",  8.20, "Night after night, one quietly built in the warm glow… while the other just scrolled and waited."),
    ("vo3", 24.40, "When the morning came—one tore open his box… and found nothing."),
    ("vo4", 32.80, "The other lifted his lid… and unpacked everything he had quietly earned."),
    ("vo5", 42.60, "Life never wraps gifts for wishes. You unbox what you pack."),
]


def get_shot(t: float) -> Tuple[str, float, float]:
    for sid, t0, t1, _ in SHOTS:
        if t < t1 or sid == "S7":
            return sid, t0, t1
    return "S7", 46.8, 52.0
