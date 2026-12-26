"""Audio-locked vertical thriller renderer for 'THE FESTIVAL THAT STEALS CHILDREN'.

Reads `vo/manifest.json` directly so every scene, prop, title, caption, and twist
lands frame-accurately on the real ElevenLabs + edge-tts narration!

CLI:
    python render_video.py --keyframes
    python render_video.py --render
"""

import argparse
import json
import math
import multiprocessing as mp
import os
import subprocess
import time
from typing import Dict, List, Tuple

from PIL import Image, ImageDraw

from character_renderer import draw_char
from core_math import clamp, ease_in_out_sine, ease_out_back, ease_out_cubic, inv_lerp, lerp
from sets import (
    AMBER,
    AMBER_BRIGHT,
    AQUA,
    CYAN,
    GROUND_Y,
    HEIGHT,
    ICE,
    RED,
    TEAL,
    WHITE,
    WIDTH,
    _CACHE,
    draw_camera_hud,
    draw_centered_text,
    draw_festival_lanterns,
    draw_festival_stage,
    draw_flashlight_beam,
    draw_hidden_list_book,
    draw_lock_triple,
    draw_narration_caption,
    draw_polaroid_clue,
    draw_stars,
    draw_town_houses,
    draw_tunnel_bg,
    draw_tunnel_blueprint,
    get_font,
    init_assets,
    paste_glow,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VO_DIR = os.path.join(BASE_DIR, "vo")
OUT_DIR = os.path.join(BASE_DIR, "out")
KF_DIR = os.path.join(OUT_DIR, "keyframes")
CS_DIR = os.path.join(OUT_DIR, "contact_sheets")
os.makedirs(KF_DIR, exist_ok=True)
os.makedirs(CS_DIR, exist_ok=True)

FPS = 24

with open(os.path.join(VO_DIR, "manifest.json"), encoding="utf-8") as _f:
    MANIFEST = json.load(_f)

DURATION = float(MANIFEST["total_duration"])
TOTAL_FRAMES = int(round(DURATION * FPS))
SEGS: Dict[str, dict] = {s["id"]: s for s in MANIFEST["segments"]}


def _active_caption(t: float) -> Tuple[str, Tuple[int, int, int]]:
    for s in MANIFEST["segments"]:
        if s["start"] - 0.08 <= t <= s["end"] + 0.16:
            txt = s["text"]
            col = AMBER_BRIGHT if s["voice"] == "thompson" else (RED if s["voice"] == "elder" else AQUA)
            if "Lock. Lock. Lock." in txt and t >= s["end"] - 2.3:
                return "LOCK. LOCK. LOCK.", RED
            # Keep short single sentences complete; split long paragraphs into balanced phrases
            sents = [p.strip() for p in txt.replace("\n", " ").split(".") if p.strip()]
            if len(sents) > 1:
                prog = clamp((t - s["start"]) / max(0.2, s["dur"]))
                total_ch = sum(len(x) for x in sents)
                acc = 0.0
                for sn in sents:
                    acc += len(sn) / max(1, total_ch)
                    if prog <= acc + 0.02:
                        return sn + ".", col
                return sents[-1] + ".", col
            return txt, col
    return "", AQUA


def _draw_top_title(canvas: Image.Image, line1: str, line2: str, col2=AQUA, alpha: float = 1.0) -> None:
    if alpha <= 0.02:
        return
    paste_glow(canvas, "glow_teal", WIDTH * 0.5, 130, 270, 0.20 * alpha)
    d = ImageDraw.Draw(canvas, "RGBA")
    if line1:
        draw_centered_text(d, WIDTH * 0.5, 108, line1, get_font("display", 44), (*ICE, int(245 * alpha)))
    if line2:
        draw_centered_text(d, WIDTH * 0.5, 162, line2, get_font("display", 58), (*col2, int(255 * alpha)))


def _draw_gift_box(draw: ImageDraw.ImageDraw, cx: float, cy: float, s: float = 1.0, col=RED) -> None:
    w, h = 24 * s, 20 * s
    draw.rectangle((cx - w, cy - h, cx + w, cy + h), fill=(*col, 245), outline=(*AMBER_BRIGHT, 255), width=2)
    draw.line([(cx, cy - h), (cx, cy + h)], fill=(*AMBER_BRIGHT, 255), width=4)
    draw.line([(cx - w, cy), (cx + w, cy)], fill=(*AMBER_BRIGHT, 255), width=4)


def _draw_name_tag(draw: ImageDraw.ImageDraw, cx: float, cy: float, name: str, col=ICE) -> None:
    f = get_font("display", 26)
    bb = draw.textbbox((0, 0), name, font=f)
    w = bb[2] - bb[0]
    draw.rounded_rectangle((cx - w * 0.5 - 14, cy - 20, cx + w * 0.5 + 14, cy + 20), radius=10, fill=(6, 12, 22, 215), outline=(*col, 190), width=2)
    draw_centered_text(draw, cx, cy, name, f, (*col, 255))


def render_frame(t: float) -> Image.Image:
    init_assets()
    t = clamp(t, 0.0, DURATION)

    s1 = SEGS["s01_open"]
    s2 = SEGS["s02_rule"]
    s3 = SEGS["s03_fest"]
    s4 = SEGS["s04_morn"]
    s5 = SEGS["s05_elder"]
    s6 = SEGS["s06_enoch_no"]
    s7 = SEGS["s07_clue1"]
    s8 = SEGS["s08_clue2"]
    s9 = SEGS["s09_clue3_in"]
    s10 = SEGS["s10_thompson"]
    s11 = SEGS["s11_clue4"]
    s12 = SEGS["s12_trap"]
    s13 = SEGS["s13_found"]
    s14 = SEGS["s14_live"]
    s15 = SEGS["s15_outro"]
    s16 = SEGS["s16_moral"]

    # ==================== SCENE 1: OPENING HOOK (s01) ====================
    if t < s2["start"]:
        canvas = _CACHE["sky_night"].copy()
        d = ImageDraw.Draw(canvas, "RGBA")
        draw_stars(d, t)
        draw_town_houses(canvas, festival_glow=True)
        draw_festival_lanterns(canvas, t, y_base=490, sag=110, n_bulbs=9)

        # Warm smiling crowd celebrating in background amber light
        for i, (cx, st) in enumerate([(140, "villager"), (270, "mother"), (400, "kid_g"), (680, "kid_p"), (810, "villager"), (935, "liam")]):
            draw_char(canvas, st, "dance", cx, GROUND_Y - 12, 1.08, t, phase=t * 5.2 + i, facing=-1 if cx > 540 else 1, glow_rgb=AMBER, glow_alpha=0.14)

        # Enoch standing front-center apart in cold cyan shadow!
        draw_char(canvas, "enoch", "stand", WIDTH * 0.5, GROUND_Y + 45, 1.85, t, facing=1.0, glow_rgb=TEAL, glow_alpha=0.35)
        _draw_top_title(canvas, "THE FESTIVAL THAT", "STEALS CHILDREN", RED)

        # Triple LOCK stamp during last ~2.1s of s01
        if t > s1["end"] - 2.3:
            lp = inv_lerp(s1["end"] - 2.3, s1["end"] - 0.5, t)
            draw_lock_triple(canvas, t, lp)

    # ==================== SCENE 2: THE RULE / MANDATORY TOWN (s02) ====================
    elif t < s3["start"]:
        canvas = _CACHE["sky_night"].copy()
        d = ImageDraw.Draw(canvas, "RGBA")
        draw_stars(d, t)
        draw_town_houses(canvas, festival_glow=True)
        draw_festival_lanterns(canvas, t, y_base=500, sag=95, n_bulbs=8)

        # Mandatory procession: families walking toward festival stage!
        walk_x = ((t - s2["start"]) * 52.0) % 280.0
        for i, (bx, st) in enumerate([(120, "villager"), (220, "mother"), (310, "ben"), (560, "villager"), (660, "kid_g")]):
            draw_char(canvas, st, "walk", (bx + walk_x) % 980 + 40, GROUND_Y, 1.18, t, phase=t * 5.0 + i, facing=1.0)

        # Enoch watching silently in foreground left shadow
        draw_char(canvas, "enoch", "stand", 175, GROUND_Y + 55, 1.72, t, facing=1.0, glow_rgb=TEAL, glow_alpha=0.34)
        # Subtle eye-line silhouette shadow disappearance indicator
        if t > s2["start"] + 7.2:
            fade = clamp(1.0 - (t - (s2["start"] + 7.2)) / 3.8)
            draw_char(canvas, "kid_p", "stand", 890, GROUND_Y, 1.32, t, facing=-1.0, alpha=fade, glow_rgb=RED, glow_alpha=0.25)
            d = ImageDraw.Draw(canvas, "RGBA")
            draw_centered_text(d, 890, 1080, "?", get_font("display", 78), (*RED, int(235 * (1.0 - fade * 0.4))))

        _draw_top_title(canvas, "EVERY HOUSE MUST COME", "ONE CHILD VANISHES", AMBER_BRIGHT)

    # ==================== SCENE 3: THE BIGGER FESTIVAL + CARTER (s03) ====================
    elif t < s4["start"]:
        canvas = _CACHE["sky_night"].copy()
        d = ImageDraw.Draw(canvas, "RGBA")
        draw_stars(d, t)
        draw_town_houses(canvas, festival_glow=True)
        draw_festival_stage(canvas, trapdoor_open=0.0, banner="ANNUAL FESTIVAL")
        draw_festival_lanterns(canvas, t, y_base=430, sag=105, n_bulbs=10, bright=1.25)

        # Dancing kids + celebrating villagers
        draw_char(canvas, "mother", "dance", 150, GROUND_Y, 1.25, t, phase=t * 6.0, facing=1.0, glow_rgb=AMBER, glow_alpha=0.14)
        draw_char(canvas, "ben", "dance", 355, GROUND_Y, 1.48, t, phase=t * 7.2, facing=1.0, glow_rgb=AMBER_BRIGHT, glow_alpha=0.28)
        draw_char(canvas, "kid_g", "dance", 885, GROUND_Y, 1.32, t, phase=t * 6.8 + 1.0, facing=-1.0)
        draw_char(canvas, "liam", "stand", 745, GROUND_Y, 1.38, t, facing=-1.0, glow_rgb=RED, glow_alpha=0.16)

        # Rich James Carter handing a glowing gift box to Ben!
        draw_char(canvas, "carter", "give_gift", 545, GROUND_Y, 1.56, t, facing=-1.0, glow_rgb=AMBER_BRIGHT, glow_alpha=0.35)
        d = ImageDraw.Draw(canvas, "RGBA")
        _draw_gift_box(d, 455, 1260, s=1.15)
        _draw_name_tag(d, 545, 1005, "JAMES CARTER", AMBER_BRIGHT)
        _draw_name_tag(d, 745, 1085, "LIAM", RED)
        _draw_name_tag(d, 355, 1135, "BEN", ICE)
        _draw_top_title(canvas, "BIGGER THAN EVER", "JAMES CARTER'S GIFTS", AMBER_BRIGHT)

    # ==================== SCENE 4–6: THE NEXT MORNING (s04, s05, s06) ====================
    elif t < s7["start"]:
        canvas = _CACHE["sky_morning"].copy()
        draw_town_houses(canvas, morning=True, festival_glow=False)

        # Dropped festival gift box on ground (eerily abandoned!)
        d = ImageDraw.Draw(canvas, "RGBA")
        _draw_gift_box(d, 195, GROUND_Y - 12, s=0.95, col=(142, 48, 56))
        draw_centered_text(d, 195, GROUND_Y - 68, "BEN GONE", get_font("display", 26), (*RED, 235))
        draw_char(canvas, "mother", "kneel_cry", 365, GROUND_Y, 1.52, t, facing=1.0)

        # Two stern elders gesturing "be quiet"
        draw_char(canvas, "elder", "point_stern" if t >= s5["start"] else "cane_stand", 660, GROUND_Y, 1.48, t, facing=-1.0, cane=True)
        draw_char(canvas, "elder", "cane_stand", 825, GROUND_Y, 1.42, t, facing=-1.0, cane=True)

        # Enoch steps in determined!
        if t >= s6["start"] - 0.5:
            ex = lerp(-60, 165, ease_out_cubic(inv_lerp(s6["start"] - 0.5, s6["start"] + 0.4, t)))
            draw_char(canvas, "enoch", "point_stern", ex, GROUND_Y + 35, 1.72, t, facing=1.0, glow_rgb=TEAL, glow_alpha=0.42)
            _draw_top_title(canvas, "ENOCH REFUSES", "NOT THIS TIME.", AQUA)
        elif t >= s5["start"]:
            _draw_top_title(canvas, "THE ELDERS SAY", "STAY QUIET.", RED)
        else:
            _draw_top_title(canvas, "THE NEXT MORNING", "BEN IS GONE", RED)

    # ==================== SCENE 7: CLUE 1 — SOFIA'S PHOTOS (s07) ====================
    elif t < s8["start"]:
        canvas = _CACHE["sky_night"].copy()
        d = ImageDraw.Draw(canvas, "RGBA")
        draw_stars(d, t, alpha=0.4)
        # Subtle dark corkboard background
        d.rounded_rectangle((42, 470, WIDTH - 42, 1020), radius=24, fill=(14, 22, 34, 235), outline=(*TEAL, 145), width=3)
        prog = inv_lerp(s7["start"], s7["start"] + 4.5, t)
        draw_polaroid_clue(canvas, t, prog)

        # Sofia (with camera!) & Enoch examining photos below
        draw_char(canvas, "enoch", "hold_phone", 320, GROUND_Y, 1.56, t, facing=1.0, glow_rgb=TEAL, glow_alpha=0.30)
        draw_char(canvas, "sofia", "hold_camera", 740, GROUND_Y, 1.52, t, facing=-1.0)
        d = ImageDraw.Draw(canvas, "RGBA")
        _draw_name_tag(d, 320, 1070, "ENOCH", AQUA)
        _draw_name_tag(d, 740, 1070, "SOFIA", (214, 174, 245))
        _draw_top_title(canvas, "CLUE 1 · SOFIA'S PHOTOS", "LIAM IS IN EVERY ONE", RED)

    # ==================== SCENE 8: CLUE 2 — OLD SCHOOL LIST (s08) ====================
    elif t < s9["start"]:
        canvas = _CACHE["sky_night"].copy()
        d = ImageDraw.Draw(canvas, "RGBA")
        # Dusty dark schoolroom shelf silhouette
        d.rectangle((0, 0, WIDTH, HEIGHT), fill=(9, 13, 22, 255))
        d.rectangle((0, 420, 110, GROUND_Y), fill=(22, 28, 38, 255))
        d.rectangle((WIDTH - 110, 420, WIDTH, GROUND_Y), fill=(22, 28, 38, 255))
        draw_hidden_list_book(canvas, t)
        # Enoch flashlight beam illuminating list!
        draw_flashlight_beam(canvas, (238, 1320), -0.62, length=740, spread=0.30, color=(186, 234, 255), alpha=42)
        draw_char(canvas, "enoch", "hold_flashlight", 170, GROUND_Y + 95, 1.38, t, facing=1.0, glow_rgb=TEAL, glow_alpha=0.25)
        _draw_top_title(canvas, "CLUE 2 · THE OLD SCHOOL", "EVERY BEST DANCER", AMBER_BRIGHT)

    # ==================== SCENE 9–10: CLUE 3 — MR. THOMPSON (s09, s10) ====================
    elif t < s11["start"]:
        canvas = _CACHE["sky_night"].copy()
        d = ImageDraw.Draw(canvas, "RGBA")
        draw_stars(d, t)
        # Weathered wooden porch house on right
        d.rectangle((560, 880, WIDTH + 20, GROUND_Y), fill=(28, 34, 48, 255), outline=(66, 78, 96, 220), width=3)
        d.polygon([(520, 880), (820, 690), (WIDTH + 40, 880)], fill=(18, 22, 34, 255))
        paste_glow(canvas, "glow_amber", 665, 1020, 185, 0.42)
        d = ImageDraw.Draw(canvas, "RGBA")
        d.ellipse((650, 1005, 680, 1038), fill=(*AMBER_BRIGHT, 245))
        d.rectangle((0, GROUND_Y, WIDTH, HEIGHT), fill=(16, 22, 32, 255))

        # Ghostly flashback silhouette above: Carter handing bag of cash -> kid disappearing!
        if t >= s10["start"] + 1.0:
            fl_a = clamp(inv_lerp(s10["start"] + 1.0, s10["start"] + 2.2, t)) * 0.45
            draw_char(canvas, "carter", "give_gift", 280, 820, 1.05, t, facing=1.0, alpha=fl_a, glow_rgb=RED, glow_alpha=0.22)
            draw_char(canvas, "ben", "stand", 495, 820, 1.05, t, facing=-1.0, alpha=fl_a * 0.7)
            d = ImageDraw.Draw(canvas, "RGBA")
            draw_centered_text(d, 390, 560, "30 YEARS AGO...", get_font("display", 34), (*AMBER_BRIGHT, int(255 * fl_a * 2.0)))

        draw_char(canvas, "enoch", "stand", 295, GROUND_Y, 1.58, t, facing=1.0, glow_rgb=TEAL, glow_alpha=0.30)
        draw_char(canvas, "thompson", "cane_stand", 735, GROUND_Y, 1.56, t, facing=-1.0, cane=True, glow_rgb=AMBER, glow_alpha=0.20)
        d = ImageDraw.Draw(canvas, "RGBA")
        _draw_name_tag(d, 735, 1105, "MR. THOMPSON", AMBER_BRIGHT)
        _draw_top_title(canvas, "CLUE 3 · THE TRUTH", "HE BUYS THE CHILDREN", RED)

    # ==================== SCENE 11: CLUE 4 — SECRET TUNNEL (s11) ====================
    elif t < s12["start"]:
        p = inv_lerp(s11["start"], s11["end"], t)
        if p < 0.52:
            # Stage exterior: Liam lifts hidden trapdoor under stage!
            canvas = _CACHE["sky_night"].copy()
            d = ImageDraw.Draw(canvas, "RGBA")
            draw_stars(d, t)
            draw_town_houses(canvas, festival_glow=False)
            td_open = ease_out_cubic(inv_lerp(0.10, 0.34, p))
            draw_festival_stage(canvas, trapdoor_open=td_open, banner="CLOSED STAGE")
            draw_char(canvas, "liam", "stand", 545, GROUND_Y, 1.44, t, facing=-1.0, glow_rgb=RED, glow_alpha=0.22)
            draw_char(canvas, "enoch", "stand", 130, GROUND_Y, 1.46, t, facing=1.0, glow_rgb=TEAL, glow_alpha=0.32)
            _draw_top_title(canvas, "CLUE 4 · BEHIND THE STAGE", "A SECRET TRAPDOOR", TEAL)
        else:
            canvas = _CACHE["sky_tunnel"].copy()
            draw_tunnel_bg(canvas, t, bars_room=False)
            bp_p = inv_lerp(0.54, 0.88, p)
            draw_tunnel_blueprint(canvas, bp_p)
            draw_flashlight_beam(canvas, (220, 1240), -0.05, length=620, spread=0.26, color=(196, 238, 255), alpha=48)
            draw_char(canvas, "enoch", "hold_flashlight", 185, GROUND_Y, 1.56, t, facing=1.0, glow_rgb=TEAL, glow_alpha=0.35)
            draw_char(canvas, "liam", "walk", 825, GROUND_Y, 1.48, t, phase=t * 4.5, facing=1.0, glow_rgb=RED, glow_alpha=0.20)
            _draw_top_title(canvas, "THE SECRET TUNNEL", "STRAIGHT TO CARTER'S HOUSE", AQUA)

    # ==================== SCENE 12: NEXT FESTIVAL — HIDDEN CAM AMBUSH (s12) ====================
    elif t < s13["start"]:
        canvas = _CACHE["sky_tunnel"].copy()
        draw_tunnel_bg(canvas, t, bars_room=False)
        # Liam grabbing Enoch's little brother (Best Dancer ribbon!)
        draw_char(canvas, "liam", "grab_kid", 565, GROUND_Y, 1.54, t, facing=1.0, glow_rgb=RED, glow_alpha=0.25)
        draw_char(canvas, "brother", "walk", 725, GROUND_Y, 1.54, t, phase=t * 7.0, facing=1.0, glow_rgb=AMBER_BRIGHT, glow_alpha=0.32)
        run_x = lerp(80, 290, inv_lerp(s12["start"], s12["end"], t))
        draw_char(canvas, "enoch", "run", run_x, GROUND_Y, 1.56, t, phase=t * 11.0, facing=1.0, glow_rgb=TEAL, glow_alpha=0.42)
        d = ImageDraw.Draw(canvas, "RGBA")
        _draw_name_tag(d, 725, 1140, "ENOCH'S BROTHER", AMBER_BRIGHT)
        draw_camera_hud(canvas, t, live=False)
        _draw_top_title(canvas, "HIDDEN CAMERA · REC", "HE GRABS THE BROTHER", RED)

    # ==================== SCENE 13: BEN & MISSING KIDS FOUND ALIVE (s13) ====================
    elif t < s14["start"]:
        canvas = _CACHE["sky_tunnel"].copy()
        draw_tunnel_bg(canvas, t, bars_room=True)
        draw_flashlight_beam(canvas, (195, 1215), -0.02, length=740, spread=0.35, color=(196, 238, 255), alpha=52)
        # Ben + 2 missing children standing ALIVE behind the bars!
        draw_char(canvas, "ben", "hug", 390, GROUND_Y, 1.48, t, facing=-1.0, glow_rgb=ICE, glow_alpha=0.32)
        draw_char(canvas, "kid_g", "stand", 545, GROUND_Y, 1.42, t, facing=-1.0, glow_rgb=AQUA, glow_alpha=0.22)
        draw_char(canvas, "kid_p", "stand", 695, GROUND_Y, 1.42, t, facing=-1.0, glow_rgb=AMBER_BRIGHT, glow_alpha=0.22)
        draw_char(canvas, "enoch", "hold_flashlight", 160, GROUND_Y, 1.58, t, facing=1.0, glow_rgb=TEAL, glow_alpha=0.40)
        d = ImageDraw.Draw(canvas, "RGBA")
        _draw_name_tag(d, 390, 1150, "BEN — ALIVE!", AQUA)
        _draw_top_title(canvas, "LOCKED UNDERGROUND", "NOT DEAD. HIDDEN.", AQUA)

    # ==================== SCENE 14: LIVE BROADCAST, ARREST & REUNION (s14) ====================
    elif t < s15["start"]:
        p = inv_lerp(s14["start"], s14["end"], t)
        if p < 0.56:
            # LIVE stream + flashing red/blue police siren arrest!
            canvas = _CACHE["sky_night"].copy()
            d = ImageDraw.Draw(canvas, "RGBA")
            draw_stars(d, t)
            draw_town_houses(canvas, festival_glow=False)
            sir = int(t * 6.0) % 2
            paste_glow(canvas, "glow_red" if sir == 0 else "glow_blue", 260, 880, 420, 0.45)
            paste_glow(canvas, "glow_blue" if sir == 0 else "glow_red", 820, 880, 420, 0.45)
            draw_char(canvas, "police", "stand", 340, GROUND_Y, 1.52, t, facing=1.0)
            draw_char(canvas, "carter", "cuffed", 485, GROUND_Y, 1.50, t, facing=-1.0)
            draw_char(canvas, "liam", "cuffed", 650, GROUND_Y, 1.46, t, facing=-1.0)
            draw_char(canvas, "police", "stand", 800, GROUND_Y, 1.52, t, facing=-1.0)
            draw_camera_hud(canvas, t, live=True, viewers=int(lerp(612, 2847, p / 0.56)))
            _draw_top_title(canvas, "LIVE TO THE VILLAGE", "ARRESTED", RED)
        else:
            canvas = _CACHE["sky_dawn"].copy()
            draw_town_houses(canvas, dawn=True, festival_glow=True)
            rp = inv_lerp(0.56, 0.95, p)
            draw_char(canvas, "mother", "hug", 360, GROUND_Y, 1.54, t, facing=1.0, glow_rgb=AMBER_BRIGHT, glow_alpha=0.25)
            draw_char(canvas, "ben", "run" if rp < 0.85 else "hug", lerp(740, 435, ease_out_cubic(rp)), GROUND_Y, 1.46, t, phase=t * 9.0, facing=-1.0)
            draw_char(canvas, "brother", "dance", 720, GROUND_Y, 1.42, t, phase=t * 6.0, facing=-1.0)
            draw_char(canvas, "enoch", "stand", 855, GROUND_Y, 1.52, t, facing=-1.0, glow_rgb=TEAL, glow_alpha=0.35)
            _draw_top_title(canvas, "FINALLY FREE", "HOME SAFE", AMBER_BRIGHT)

    # ==================== SCENE 15: CLOSING CALLBACK (s15) ====================
    elif t < s16["start"]:
        canvas = _CACHE["sky_night"].copy()
        d = ImageDraw.Draw(canvas, "RGBA")
        draw_stars(d, t)
        draw_town_houses(canvas, festival_glow=False)
        draw_char(canvas, "enoch", "stand", WIDTH * 0.5, GROUND_Y + 40, 2.02, t, facing=1.0, glow_rgb=TEAL, glow_alpha=0.45)
        if t > s15["end"] - 2.3:
            draw_lock_triple(canvas, t, inv_lerp(s15["end"] - 2.3, s15["end"] - 0.5, t))
        _draw_top_title(canvas, "EVERYONE LOCKED IT", "EXCEPT ME.", AQUA)

    # ==================== SCENE 16: MORAL END CARD (s16) ====================
    else:
        fade = ease_out_cubic(inv_lerp(s16["start"], s16["start"] + 0.65, t))
        canvas = _CACHE["sky_dawn"].copy()
        paste_glow(canvas, "glow_amber", WIDTH * 0.5, 920, 440, 0.25 * fade)
        paste_glow(canvas, "glow_teal", WIDTH * 0.5, 760, 340, 0.22 * fade)
        d = ImageDraw.Draw(canvas, "RGBA")
        draw_centered_text(d, WIDTH * 0.5, 670, "MORAL", get_font("mono", 30), (*AQUA, int(245 * fade)))
        draw_centered_text(d, WIDTH * 0.5, 795, "A festival should bring", get_font("display", 58), (*WHITE, int(255 * fade)))
        draw_centered_text(d, WIDTH * 0.5, 875, "children joy,", get_font("display", 68), (*AMBER_BRIGHT, int(255 * fade)))
        draw_centered_text(d, WIDTH * 0.5, 965, "not take children away.", get_font("display", 58), (*ICE, int(255 * fade)))
        draw_char(canvas, "enoch", "stand", WIDTH * 0.5 - 95, GROUND_Y, 1.56, t, facing=1.0, glow_rgb=TEAL, glow_alpha=0.35 * fade, alpha=fade)
        draw_char(canvas, "brother", "dance", WIDTH * 0.5 + 95, GROUND_Y, 1.52, t, phase=t * 5.0, facing=-1.0, alpha=fade)

    # Always draw crisp narration caption strip (except on moral card where text is full screen)
    if t < s16["start"]:
        cap, ccol = _active_caption(t)
        if cap:
            draw_narration_caption(canvas, cap, accent=ccol)
    return canvas


def _worker(idx: int) -> bytes:
    return render_frame(idx / FPS).tobytes()


def render_keyframes() -> None:
    keys = [
        ("01_open_lock.png", SEGS["s01_open"]["end"] - 0.6),
        ("02_rule_town.png", SEGS["s02_rule"]["start"] + 8.5),
        ("03_festival_carter.png", SEGS["s03_fest"]["start"] + 6.5),
        ("04_morning_elder.png", SEGS["s05_elder"]["start"] + 1.0),
        ("05_clue1_photos.png", SEGS["s07_clue1"]["start"] + 6.0),
        ("06_clue2_book.png", SEGS["s08_clue2"]["start"] + 4.0),
        ("07_clue3_thompson.png", SEGS["s10_thompson"]["start"] + 4.5),
        ("08_clue4_stage.png", SEGS["s11_clue4"]["start"] + 3.5),
        ("09_clue4_blueprint.png", SEGS["s11_clue4"]["start"] + 10.5),
        ("10_tunnel_ambush.png", SEGS["s12_trap"]["start"] + 4.5),
        ("11_found_alive.png", SEGS["s13_found"]["start"] + 3.5),
        ("12_live_arrest.png", SEGS["s14_live"]["start"] + 2.5),
        ("13_dawn_reunion.png", SEGS["s14_live"]["start"] + 6.5),
        ("14_outro_lock.png", SEGS["s15_outro"]["end"] - 0.6),
        ("15_moral_card.png", SEGS["s16_moral"]["start"] + 1.8),
    ]
    thumbs = []
    for name, ts in keys:
        im = render_frame(ts)
        im.save(os.path.join(KF_DIR, name))
        thumbs.append(im.resize((270, 480), Image.Resampling.BILINEAR))
        print(f"Saved {name} ({ts:.2f}s)")
    cols, rows = 5, 3
    sheet = Image.new("RGB", (cols * 276, rows * 486), (5, 8, 14))
    for i, th in enumerate(thumbs):
        r, c = divmod(i, cols)
        sheet.paste(th, (c * 276 + 3, r * 486 + 3))
    out = os.path.join(CS_DIR, "festival_keyframes_sheet.png")
    sheet.save(out)
    print(f"Saved contact sheet: {out}")


def render_full_video() -> None:
    out_mp4 = os.path.join(OUT_DIR, "festival_silent.mp4")
    cmd = [
        "ffmpeg", "-y", "-v", "warning",
        "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{WIDTH}x{HEIGHT}", "-r", str(FPS),
        "-i", "-",
        "-c:v", "libx264", "-preset", "medium", "-crf", "19",
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709",
        "-color_trc", "bt709", "-color_range", "tv",
        "-x264-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709",
        "-tag:v", "avc1", "-movflags", "+faststart",
        out_mp4,
    ]
    print(f"Rendering {TOTAL_FRAMES} frames ({DURATION:.2f}s @ {FPS}fps) -> {out_mp4}")
    t0 = time.time()
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    workers = max(2, min(5, (os.cpu_count() or 4) - 1))
    print(f"Using {workers} worker processes...")
    with mp.Pool(processes=workers, initializer=init_assets) as pool:
        for i, raw in enumerate(pool.imap(_worker, range(TOTAL_FRAMES), chunksize=8)):
            proc.stdin.write(raw)
            if (i + 1) % 360 == 0 or (i + 1) == TOTAL_FRAMES:
                el = time.time() - t0
                fps_r = (i + 1) / max(el, 1e-6)
                eta = (TOTAL_FRAMES - (i + 1)) / max(fps_r, 1e-6)
                print(f"  {i+1}/{TOTAL_FRAMES} ({100*(i+1)/TOTAL_FRAMES:5.1f}%) | {fps_r:5.1f} fps | el {el:5.1f}s | ETA {eta:5.1f}s", flush=True)
    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"FFmpeg exit {rc}")
    print(f"DONE in {time.time()-t0:.1f}s -> {out_mp4} ({os.path.getsize(out_mp4)/1048576:.2f} MB)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--keyframes", action="store_true")
    ap.add_argument("--render", action="store_true")
    args = ap.parse_args()
    if args.keyframes:
        render_keyframes()
    if args.render:
        render_full_video()
