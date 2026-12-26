"""Upgraded detailed dark-teal cinematic renderer for '1% BETTER vs 1% WORSE' (V2).

Key V2 upgrades:
- Sleek blue-green (cyan / teal / aqua / ice-blue) editorial typography & HUD with soft glows
- Layered atmospheric depth: dark obsidian-teal vignette, perspective floor grid,
  overhead volumetric spotlight cones, drifting bokeh motes, rain splash ripples
- Full grounded furniture/props drawn cleanly behind seated/lying/active stickmen
- Distinct characters everywhere >1 appears (hero / rival / friend1 / friend2 / friend3)
- Milestone ticks (D30, D100, D181, D250, D365) on honest exponential curve
"""

import argparse
import math
import multiprocessing as mp
import os
import subprocess
import time
from typing import Dict, List, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from character_renderer import draw_stickman
from core_math import (
    clamp,
    ease_in_out_sine,
    ease_out_back,
    ease_out_cubic,
    ease_out_expo,
    inv_lerp,
    lerp,
    lerp_rgb,
    smoothstep,
)
from scene_plan import (
    AQUA,
    BG_BLACK,
    CYAN,
    DIVIDER_W,
    DURATION,
    FPS,
    GOLD,
    GOLD_BRIGHT,
    GRAPH_FLOOR_Y,
    GRAPH_TOP_Y,
    GREY,
    GREY_DARK,
    GREY_LIGHT,
    HABIT_BEATS,
    HEIGHT,
    ICE,
    MAX_DAYS,
    PHONE_BLUE,
    RED_CORE,
    RED_GLOW,
    SLAM_TEXTS,
    SPEECH_BUBBLES,
    SPLIT_X,
    T_BREAKTHROUGH,
    T_CARD_HANDOVER,
    T_CLIMB_WALL,
    T_COUNTER_RESET,
    T_DECISION_START,
    T_DROP,
    T_DROP_SPLIT,
    T_END_START,
    T_FINAL_HIT,
    T_HABIT_START,
    T_HAND_START,
    T_HEARTBEAT,
    T_LAUGH_START,
    T_NO_DIFF_TEXT,
    T_PLATEAU_START,
    T_SHATTER,
    T_SILENCE_START,
    T_SLIDE_START,
    TEAL,
    TOTAL_FRAMES,
    WHITE,
    WHITE_DIM,
    WIDTH,
    get_beat_phase,
    get_beat_pulse,
    get_camera_shake,
    get_card_handover_progress,
    get_day,
    get_expansion,
    get_flash_alpha,
    get_header_title,
    get_lane_rects,
    get_rain_intensity,
    is_right_flipped_to_better,
    val_better,
    val_to_y,
    val_worse,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(BASE_DIR, "out")
KF_DIR = os.path.join(OUT_DIR, "keyframes")
CS_DIR = os.path.join(OUT_DIR, "contact_sheets")
os.makedirs(KF_DIR, exist_ok=True)
os.makedirs(CS_DIR, exist_ok=True)


# ---------------------------------------------------------------------------
# FONT LOADER
# ---------------------------------------------------------------------------
_FONT_CACHE: Dict[Tuple[str, int], ImageFont.FreeTypeFont] = {}

FONT_CANDIDATES = {
    "display": [
        r"C:\Windows\Fonts\bahnschrift.ttf",
        r"C:\Windows\Fonts\impact.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
    ],
    "bold": [
        r"C:\Windows\Fonts\segoeuib.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\verdanab.ttf",
    ],
    "mono": [
        r"C:\Windows\Fonts\consolab.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
    ],
}


def get_font(kind: str, size: int) -> ImageFont.FreeTypeFont:
    size = max(8, int(size))
    key = (kind, size)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    for path in FONT_CANDIDATES.get(kind, FONT_CANDIDATES["bold"]):
        if os.path.exists(path):
            f = ImageFont.truetype(path, size)
            if "bahnschrift" in path.lower():
                try:
                    f.set_variation_by_name("Bold")
                except Exception:
                    try:
                        f.set_variation_by_axes([700, 88])
                    except Exception:
                        pass
            _FONT_CACHE[key] = f
            return f
    f = ImageFont.load_default()
    _FONT_CACHE[key] = f
    return f


# ---------------------------------------------------------------------------
# PRE-BAKED ATMOSPHERIC ASSETS
# ---------------------------------------------------------------------------
_ASSETS: dict = {}


def _make_radial_glow(size: int, rgb: Tuple[int, int, int], power: float = 2.1, max_alpha: int = 255) -> Image.Image:
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    c = (size - 1) * 0.5
    r = np.sqrt(((xx - c) / c) ** 2 + ((yy - c) / c) ** 2)
    a = np.power(np.clip(1.0 - r, 0.0, 1.0), power) * max_alpha
    arr = np.zeros((size, size, 4), dtype=np.uint8)
    arr[:, :, 0] = rgb[0]
    arr[:, :, 1] = rgb[1]
    arr[:, :, 2] = rgb[2]
    arr[:, :, 3] = a.astype(np.uint8)
    return Image.fromarray(arr, mode="RGBA")


def _make_spotlight_cone(w: int, h: int, rgb: Tuple[int, int, int], peak_alpha: int = 44) -> Image.Image:
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    yn = yy / max(1.0, h - 1)
    cx = (w - 1) * 0.5
    half_w = lerp(w * 0.10, w * 0.48, 0.0)
    hw_arr = w * (0.10 + 0.38 * yn)
    dx = np.abs(xx - cx) / np.maximum(hw_arr, 1.0)
    horiz = np.clip(1.0 - dx * dx, 0.0, 1.0) ** 1.6
    vert = np.clip(1.0 - yn * 0.92, 0.0, 1.0) ** 0.9
    a = (horiz * vert * peak_alpha).astype(np.uint8)
    arr = np.zeros((h, w, 4), dtype=np.uint8)
    arr[:, :, 0], arr[:, :, 1], arr[:, :, 2], arr[:, :, 3] = rgb[0], rgb[1], rgb[2], a
    return Image.fromarray(arr, mode="RGBA")


def _init_assets() -> None:
    if _ASSETS:
        return
    # Deep obsidian-teal atmospheric background with subtle center lift
    yy, xx = np.mgrid[0:HEIGHT, 0:WIDTH].astype(np.float32)
    nx = (xx - WIDTH * 0.5) / (WIDTH * 0.55)
    ny = (yy - HEIGHT * 0.45) / (HEIGHT * 0.55)
    dist = np.sqrt(nx * nx + ny * ny)
    vign = np.clip(1.0 - 0.68 * (dist ** 1.55), 0.0, 1.0)
    bg = np.zeros((HEIGHT, WIDTH, 3), dtype=np.uint8)
    bg[:, :, 0] = np.clip(4.0 + 9.0 * vign, 0, 255).astype(np.uint8)
    bg[:, :, 1] = np.clip(7.0 + 21.0 * vign, 0, 255).astype(np.uint8)
    bg[:, :, 2] = np.clip(11.0 + 30.0 * vign, 0, 255).astype(np.uint8)

    # Subtle lower reflection sheen gradient below floor
    floor_mask = yy > GRAPH_FLOOR_Y
    fy = np.clip((yy - GRAPH_FLOOR_Y) / (HEIGHT - GRAPH_FLOOR_Y), 0.0, 1.0)
    bg[floor_mask, 0] = np.clip(bg[floor_mask, 0] + (1.0 - fy[floor_mask]) * 5, 0, 255).astype(np.uint8)
    bg[floor_mask, 1] = np.clip(bg[floor_mask, 1] + (1.0 - fy[floor_mask]) * 12, 0, 255).astype(np.uint8)
    bg[floor_mask, 2] = np.clip(bg[floor_mask, 2] + (1.0 - fy[floor_mask]) * 18, 0, 255).astype(np.uint8)

    bg_im = Image.fromarray(bg, mode="RGB")
    bd = ImageDraw.Draw(bg_im, "RGBA")
    # Crisp perspective floor grid lines for rich spatial depth
    for i in range(-7, 8):
        x_top = WIDTH * 0.5 + i * 76
        x_bot = WIDTH * 0.5 + i * 195
        bd.line([(x_top, GRAPH_FLOOR_Y), (x_bot, HEIGHT)], fill=(45, 110, 130, 32), width=2)
    for r_i, dy in enumerate((28, 72, 135, 225, 340)):
        gy_l = GRAPH_FLOOR_Y + dy
        if gy_l < HEIGHT:
            bd.line([(0, gy_l), (WIDTH, gy_l)], fill=(45, 120, 140, max(12, 34 - r_i * 5)), width=2)
    _ASSETS["bg"] = bg_im

    # Glow sprites (cyan/teal + gold + red + blue + white)
    _ASSETS["glow_gold"] = _make_radial_glow(320, GOLD, power=2.2, max_alpha=185)
    _ASSETS["glow_gold_bright"] = _make_radial_glow(380, GOLD_BRIGHT, power=1.9, max_alpha=215)
    _ASSETS["glow_teal"] = _make_radial_glow(340, TEAL, power=2.0, max_alpha=155)
    _ASSETS["glow_cyan"] = _make_radial_glow(360, CYAN, power=2.1, max_alpha=145)
    _ASSETS["glow_red"] = _make_radial_glow(280, RED_CORE, power=2.0, max_alpha=210)
    _ASSETS["glow_blue"] = _make_radial_glow(240, PHONE_BLUE, power=2.0, max_alpha=185)
    _ASSETS["glow_white"] = _make_radial_glow(240, ICE, power=2.2, max_alpha=105)

    # Volumetric stage spotlight cones
    _ASSETS["spot_teal"] = _make_spotlight_cone(520, 1180, TEAL, peak_alpha=38)
    _ASSETS["spot_slate"] = _make_spotlight_cone(520, 1180, (90, 125, 160), peak_alpha=24)
    _ASSETS["spot_gold"] = _make_spotlight_cone(760, 1280, GOLD_BRIGHT, peak_alpha=46)

    # Pre-seeded rain streaks
    rng = np.random.default_rng(1337)
    n_rain = 175
    _ASSETS["rain"] = np.column_stack([
        rng.uniform(0, WIDTH, n_rain),
        rng.uniform(0, HEIGHT, n_rain),
        rng.uniform(1150, 1850, n_rain),
        rng.uniform(22, 50, n_rain),
        rng.uniform(60, 145, n_rain),
    ])

    # Ambient floating bokeh dust motes (adds depth & atmosphere in every frame!)
    rng_m = np.random.default_rng(404)
    _ASSETS["motes"] = np.column_stack([
        rng_m.uniform(0, WIDTH, 48),
        rng_m.uniform(220, GRAPH_FLOOR_Y, 48),
        rng_m.uniform(12, 34, 48),      # upward drift speed
        rng_m.uniform(1.8, 4.4, 48),    # radius
        rng_m.uniform(0, 6.28, 48),     # phase
        rng_m.uniform(0, 1, 48),        # color selector (teal vs ice)
    ])

    # Shatter shards for QUIT button (22.5s)
    rng_s = np.random.default_rng(2026)
    _ASSETS["shards"] = [
        (rng_s.uniform(-85, 85), rng_s.uniform(-34, 34),
         math.cos(ang) * spd, math.sin(ang) * spd - 260,
         rng_s.uniform(10, 28), rng_s.uniform(-11, 11), rng_s.uniform(0, 6.28))
        for ang, spd in [(rng_s.uniform(0, 6.283), rng_s.uniform(220, 820)) for _ in range(34)]
    ]

    # Golden/aqua embers for the drop
    rng_e = np.random.default_rng(999)
    _ASSETS["embers"] = np.column_stack([
        rng_e.uniform(0, WIDTH, 95),
        rng_e.uniform(0, HEIGHT, 95),
        rng_e.uniform(200, 620, 95),
        rng_e.uniform(2.4, 6.5, 95),
        rng_e.uniform(0.0, 6.28, 95),
        rng_e.uniform(0.0, 1.0, 95),
    ])


def _paste_glow(canvas: Image.Image, sprite_name: str, cx: float, cy: float, radius: float, alpha_mul: float = 1.0) -> None:
    if alpha_mul <= 0.01 or radius < 8:
        return
    sp = _ASSETS[sprite_name]
    dq = max(16, (int(round(radius * 2)) // 16) * 16)
    aq = int(round(clamp(alpha_mul) * 20))
    ck = (sprite_name, dq, aq)
    if ck not in _ASSETS:
        r_sp = sp.resize((dq, dq), Image.Resampling.BILINEAR)
        if aq < 20:
            arr = np.array(r_sp)
            arr[:, :, 3] = (arr[:, :, 3].astype(np.float32) * (aq / 20.0)).astype(np.uint8)
            r_sp = Image.fromarray(arr, mode="RGBA")
        if len(_ASSETS) > 240:
            for k in list(_ASSETS.keys()):
                if isinstance(k, tuple):
                    del _ASSETS[k]
                    break
        _ASSETS[ck] = r_sp
    g = _ASSETS[ck]
    canvas.paste(g, (int(cx - dq * 0.5), int(cy - dq * 0.5)), g)


# ---------------------------------------------------------------------------
# TEXT HELPERS (blue-green glowing feel!)
# ---------------------------------------------------------------------------
def _draw_centered_text(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: Tuple[int, int, int, int],
    stroke_fill: Tuple[int, int, int, int] = (4, 8, 12, 225),
    stroke_width: int = 0,
) -> None:
    bb = draw.textbbox((0, 0), text, font=font, stroke_width=stroke_width)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    draw.text((cx - tw * 0.5 - bb[0], cy - th * 0.5 - bb[1]), text, font=font, fill=fill, stroke_fill=stroke_fill, stroke_width=stroke_width)


def _draw_exponent_text(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    base: str,
    exp_str: str,
    suffix: str,
    base_size: int,
    fill: Tuple[int, int, int, int],
    stroke_fill: Tuple[int, int, int, int] = (4, 8, 12, 235),
    stroke_width: int = 6,
) -> None:
    f_b = get_font("display", max(28, base_size))
    f_e = get_font("display", max(18, int(base_size * 0.50)))
    bb_b = draw.textbbox((0, 0), base, font=f_b, stroke_width=stroke_width)
    w_b, h_b = bb_b[2] - bb_b[0], bb_b[3] - bb_b[1]
    bb_e = draw.textbbox((0, 0), exp_str, font=f_e, stroke_width=max(2, stroke_width // 2))
    w_e = bb_e[2] - bb_e[0]
    w_s = draw.textbbox((0, 0), suffix, font=f_b, stroke_width=stroke_width)[2] if suffix else 0
    total_w = w_b + w_e + w_s + (8 if suffix else 0)
    x0 = cx - total_w * 0.5
    top_y = cy - h_b * 0.5
    draw.text((x0 - bb_b[0], top_y - bb_b[1]), base, font=f_b, fill=fill, stroke_fill=stroke_fill, stroke_width=stroke_width)
    draw.text((x0 + w_b + 2, top_y - int(base_size * 0.14)), exp_str, font=f_e, fill=fill, stroke_fill=stroke_fill, stroke_width=max(2, stroke_width // 2))
    if suffix:
        draw.text((x0 + w_b + w_e + 8, top_y - bb_b[1]), suffix, font=f_b, fill=fill, stroke_fill=stroke_fill, stroke_width=stroke_width)


def _draw_speech_bubble(
    canvas: Image.Image,
    cx: float,
    cy: float,
    words: List[Tuple[str, Tuple[int, int, int]]],
    alpha: float,
    scale: float = 1.0,
) -> None:
    if alpha <= 0.02:
        return
    d = ImageDraw.Draw(canvas, "RGBA")
    f = get_font("display", max(24, int(44 * scale)))
    space = int(12 * scale)
    widths = [d.textbbox((0, 0), w, font=f)[2] for w, _ in words]
    total_w = sum(widths) + space * (len(words) - 1)
    pad_x, pad_y = int(28 * scale), int(16 * scale)
    bw, bh = total_w + pad_x * 2, int(58 * scale) + pad_y * 2
    x0, y0 = cx - bw * 0.5, cy - bh * 0.5
    x1, y1 = x0 + bw, y0 + bh
    a = int(clamp(alpha) * 245)
    d.rounded_rectangle((x0, y0, x1, y1), radius=int(20 * scale), fill=(10, 22, 30, a), outline=(*AQUA, int(a * 0.85)), width=3)
    d.polygon([(cx - 12 * scale, y1 - 1), (cx + 12 * scale, y1 - 1), (cx, y1 + 18 * scale)], fill=(10, 22, 30, a))
    tx = x0 + pad_x
    for (w, col), ww in zip(words, widths):
        bb = d.textbbox((0, 0), w, font=f)
        d.text((tx, cy - (bb[3] - bb[1]) * 0.5 - bb[1]), w, font=f, fill=(*col, a))
        tx += ww + space


# ---------------------------------------------------------------------------
# ENVIRONMENT, ATMOSPHERE & CURVE
# ---------------------------------------------------------------------------
def _draw_motes(draw: ImageDraw.ImageDraw, t: float, alpha: float = 1.0) -> None:
    for row in _ASSETS["motes"]:
        mx = (row[0] + math.sin(t * 0.9 + row[4]) * 24.0) % WIDTH
        my = 220.0 + ((row[1] - 220.0 - t * row[2]) % (GRAPH_FLOOR_Y - 220.0))
        r = row[3]
        col = AQUA if row[5] > 0.45 else ICE
        al = int((45 + 55 * (0.5 + 0.5 * math.sin(t * 2.1 + row[4]))) * alpha)
        draw.ellipse((mx - r, my - r, mx + r, my + r), fill=(*col, al))


def _draw_grid(draw: ImageDraw.ImageDraw, x0: int, x1: int, show_labels: bool = True, show_days: bool = False, alpha: float = 1.0) -> None:
    if alpha <= 0.01 or x1 - x0 < 80:
        return
    a_line = int(145 * alpha)
    a_txt = int(195 * alpha)
    f_lbl = get_font("mono", 20)
    for y_val in (10, 20, 30, 40):
        yy = val_to_y(y_val)
        for sx in range(x0 + 18, x1 - 18, 22):
            draw.line([(sx, yy), (min(sx + 11, x1 - 18), yy)], fill=(42, 92, 108, a_line), width=2)
        if show_labels:
            draw.text((x0 + 16, yy - 24), f"{y_val}×", font=f_lbl, fill=(96, 178, 192, a_txt))
    # Subtle glowing floor line
    draw.line([(x0, GRAPH_FLOOR_Y), (x1, GRAPH_FLOOR_Y)], fill=(65, 165, 180, int(215 * alpha)), width=4)
    if show_days and x1 - x0 > 380:
        f_d = get_font("mono", 18)
        for dm in (30, 100, 181, 250, 365):
            px = lerp(x0 + 34, x1 - 34, dm / MAX_DAYS)
            draw.line([(px, GRAPH_FLOOR_Y - 6), (px, GRAPH_FLOOR_Y + 8)], fill=(*TEAL, int(150 * alpha)), width=2)
            _draw_centered_text(draw, px, GRAPH_FLOOR_Y + 24, f"D{dm}", f_d, (96, 178, 192, int(170 * alpha)))


def _draw_curve(
    canvas: Image.Image,
    x0: float,
    x1: float,
    day_end: float,
    is_better: bool,
    color: Tuple[int, int, int],
    width: int = 6,
    glow: float = 0.0,
) -> Tuple[float, float]:
    d = ImageDraw.Draw(canvas, "RGBA")
    day_end = clamp(day_end, 1.0, float(MAX_DAYS))
    steps = max(2, int(day_end * 0.45) + 4)
    pts: List[Tuple[float, float]] = []
    for i in range(steps + 1):
        dd = lerp(0.0, day_end, i / steps)
        px = lerp(x0, x1, dd / MAX_DAYS)
        val = val_better(dd) if is_better else val_worse(dd)
        pts.append((px, val_to_y(val)))

    if is_better and glow > 0.15:
        d.line(pts, fill=(*GOLD_BRIGHT, int(clamp(glow) * 95)), width=width + 12, joint="curve")
    d.line(pts, fill=(*color, 255), width=width, joint="curve")

    if len(pts) >= 2:
        area_pts = pts + [(pts[-1][0], GRAPH_FLOOR_Y), (pts[0][0], GRAPH_FLOOR_Y)]
        d.polygon(area_pts, fill=(*color, 40 if is_better else 18))

    tip = pts[-1]
    if is_better:
        _paste_glow(canvas, "glow_gold", tip[0], tip[1], 36 + glow * 52, 0.45 + glow * 0.45)
    d = ImageDraw.Draw(canvas, "RGBA")
    r_dot = 7 if is_better else 5
    d.ellipse((tip[0] - r_dot, tip[1] - r_dot, tip[0] + r_dot, tip[1] + r_dot), fill=(*(GOLD_BRIGHT if is_better else color), 255))
    return tip


def _draw_rain(draw: ImageDraw.ImageDraw, x0: int, x1: int, t: float, intensity: float, floor_y: float = 1290.0) -> None:
    if intensity <= 0.02:
        return
    w = max(1, x1 - x0)
    a_mul = clamp(intensity)
    for row in _ASSETS["rain"]:
        rx = x0 + ((row[0] - t * 145.0) % w)
        ry = (row[1] + t * row[2]) % (floor_y + 20.0)
        if ry < 250 or ry > floor_y:
            continue
        length = row[3] * (0.75 + 0.5 * a_mul)
        al = int(row[4] * a_mul)
        draw.line([(rx, ry), (rx - length * 0.14, ry + length)], fill=(155, 222, 240, al), width=2)
    # Crisp animated splash ripples on the wet floor!
    for k in range(6):
        phase_r = (t * 2.4 + k * 0.37) % 1.0
        px = x0 + 48 + ((k * 83) % max(40, w - 96))
        rr = 6 + phase_r * 28
        ra = int((1.0 - phase_r) * 140 * a_mul)
        draw.ellipse((px - rr, floor_y - rr * 0.22, px + rr, floor_y + rr * 0.22), outline=(145, 225, 240, ra), width=2)


# ---------------------------------------------------------------------------
# GROUNDED FURNITURE & PROPS (split behind-character & in-front-of-character)
# ---------------------------------------------------------------------------
def _draw_habit_bg_props(canvas: Image.Image, pose: str, x: float, gy: float, scale: float, t: float, is_left: bool) -> None:
    """Furniture drawn cleanly BEHIND the character (chairs, beds, couches, desk, gym mat!)."""
    d = ImageDraw.Draw(canvas, "RGBA")
    wood = (44, 58, 72, 245)
    trim = (*TEAL, 125) if is_left else (92, 112, 134, 155)

    if pose in ("pushup", "pushup_rain"):
        # Sleek dark exercise mat with teal border stripe
        d.rounded_rectangle((x - 102 * scale, gy - 6 * scale, x + 78 * scale, gy + 5 * scale), radius=4, fill=(18, 42, 48, 240), outline=(*TEAL, 185), width=2)

    elif pose == "alarm_getup":
        # Minimalist bed behind him + nightstand + window moon glow
        d.rounded_rectangle((x - 108 * scale, gy - 26 * scale, x + 36 * scale, gy - 4 * scale), radius=6, fill=(24, 34, 46, 235), outline=trim, width=2)
        d.rounded_rectangle((x - 104 * scale, gy - 40 * scale, x - 62 * scale, gy - 26 * scale), radius=8, fill=(185, 215, 225, 165))
        # Nightstand
        d.rectangle((x + 62 * scale, gy - 32 * scale, x + 122 * scale, gy - 4 * scale), fill=wood, outline=trim, width=2)

    elif pose in ("snooze_roll", "sleep_early", "phone_3am"):
        # Detailed minimalist bed frame + headboard + pillow + blanket
        bx0, bx1 = x - 94 * scale, x + 92 * scale
        by = gy - 24 * scale
        d.rounded_rectangle((bx0 - 6 * scale, by - 46 * scale, bx0 + 8 * scale, gy - 2 * scale), radius=4, fill=wood, outline=trim, width=2)
        d.rounded_rectangle((bx0, by, bx1, gy - 4 * scale), radius=6, fill=(22, 32, 44, 245), outline=trim, width=2)
        d.rounded_rectangle((bx0 + 10 * scale, by - 14 * scale, bx0 + 50 * scale, by), radius=8, fill=(205, 225, 235, 180))
        if pose == "sleep_early":
            mx, my = x + 68 * scale, gy - 160 * scale
            _paste_glow(canvas, "glow_gold", mx, my, 58 * scale, 0.36)
            d = ImageDraw.Draw(canvas, "RGBA")
            d.ellipse((mx - 20 * scale, my - 20 * scale, mx + 20 * scale, my + 20 * scale), fill=(*GOLD_BRIGHT, 235))
            d.ellipse((mx - 10 * scale, my - 24 * scale, mx + 26 * scale, my + 12 * scale), fill=(8, 18, 28, 255))
            for sx_o, sy_o in ((-36, -12), (38, 14), (-14, 28)):
                d.ellipse((mx + sx_o * scale - 2, my + sy_o * scale - 2, mx + sx_o * scale + 2, my + sy_o * scale + 2), fill=(*ICE, 195))

    elif pose == "read_book":
        # Sleek modern armchair + tall glowing reading floor lamp!
        cx0 = x - 52 * scale
        d.rounded_rectangle((cx0 - 12 * scale, gy - 118 * scale, cx0 + 10 * scale, gy - 42 * scale), radius=10, fill=(24, 48, 56, 245), outline=(*TEAL, 170), width=3)
        d.rounded_rectangle((cx0 - 8 * scale, gy - 48 * scale, x + 28 * scale, gy - 32 * scale), radius=8, fill=(28, 56, 66, 245), outline=(*TEAL, 160), width=2)
        d.line([(cx0 + 4 * scale, gy - 32 * scale), (cx0 + 4 * scale, gy)], fill=trim, width=5)
        d.line([(x + 18 * scale, gy - 32 * scale), (x + 18 * scale, gy)], fill=trim, width=5)
        # Tall minimalist reading lamp behind chair
        lx = x - 86 * scale
        d.line([(lx, gy), (lx, gy - 155 * scale), (lx + 38 * scale, gy - 155 * scale)], fill=(120, 175, 190, 210), width=4)
        _paste_glow(canvas, "glow_gold", lx + 38 * scale, gy - 135 * scale, 95 * scale, 0.35)
        d = ImageDraw.Draw(canvas, "RGBA")
        d.polygon([(lx + 20 * scale, gy - 155 * scale), (lx + 56 * scale, gy - 155 * scale), (lx + 68 * scale, gy - 135 * scale), (lx + 8 * scale, gy - 135 * scale)], fill=(*GOLD_BRIGHT, 225))

    elif pose == "write_notebook":
        # Ergonomic desk chair + sleek desk + glowing banker lamp!
        cx0 = x - 52 * scale
        d.rounded_rectangle((cx0 - 6 * scale, gy - 102 * scale, cx0 + 8 * scale, gy - 48 * scale), radius=6, fill=(26, 44, 54, 245), outline=trim, width=2)
        d.rounded_rectangle((cx0 - 4 * scale, gy - 46 * scale, x + 16 * scale, gy - 36 * scale), radius=5, fill=(30, 52, 62, 245), outline=trim, width=2)
        d.line([(cx0 + 24 * scale, gy - 36 * scale), (cx0 + 24 * scale, gy)], fill=trim, width=5)
        d.line([(cx0 + 2 * scale, gy - 2 * scale), (cx0 + 46 * scale, gy - 2 * scale)], fill=trim, width=4)
        # Desk + lamp
        dx0, dx1, dy = x + 14 * scale, x + 114 * scale, gy - 72 * scale
        d.rectangle((dx0, dy, dx1, dy + 8 * scale), fill=(36, 62, 72, 245), outline=(*AQUA, 175), width=2)
        d.line([(dx1 - 10 * scale, dy + 8 * scale), (dx1 - 10 * scale, gy)], fill=trim, width=5)
        # Desk lamp casting warm cyan/gold light pool
        _paste_glow(canvas, "glow_teal", dx1 - 24 * scale, dy - 18 * scale, 88 * scale, 0.35)
        d = ImageDraw.Draw(canvas, "RGBA")
        d.line([(dx1 - 18 * scale, dy), (dx1 - 18 * scale, dy - 38 * scale), (dx1 - 38 * scale, dy - 38 * scale)], fill=(*AQUA, 220), width=3)
        d.ellipse((dx1 - 46 * scale, dy - 42 * scale, dx1 - 28 * scale, dy - 30 * scale), fill=(*GOLD_BRIGHT, 235))
        # Open notebook on desk
        d.rectangle((dx0 + 8 * scale, dy - 6 * scale, dx0 + 54 * scale, dy), fill=(*ICE, 235))

    elif pose == "chips":
        # Grounded dining chair + small side table
        cx0 = x - 52 * scale
        d.rounded_rectangle((cx0 - 8 * scale, gy - 110 * scale, cx0 + 8 * scale, gy - 42 * scale), radius=8, fill=(32, 38, 48, 245), outline=trim, width=2)
        d.rounded_rectangle((cx0 - 4 * scale, gy - 46 * scale, x + 24 * scale, gy - 34 * scale), radius=6, fill=(38, 44, 56, 245), outline=trim, width=2)
        d.line([(cx0 + 4 * scale, gy - 34 * scale), (cx0 + 4 * scale, gy)], fill=trim, width=5)
        d.line([(x + 16 * scale, gy - 34 * scale), (x + 16 * scale, gy)], fill=trim, width=5)

    elif pose == "gamepad":
        # Grounded gaming chair + faint glowing TV edge on right
        cx0 = x - 52 * scale
        d.rounded_rectangle((cx0 - 12 * scale, gy - 122 * scale, cx0 + 10 * scale, gy - 40 * scale), radius=10, fill=(30, 34, 48, 245), outline=(*RED_CORE, 130), width=2)
        d.rounded_rectangle((cx0 - 6 * scale, gy - 46 * scale, x + 24 * scale, gy - 34 * scale), radius=6, fill=(34, 38, 52, 245), outline=trim, width=2)
        d.line([(cx0 + 20 * scale, gy - 34 * scale), (cx0 + 20 * scale, gy)], fill=trim, width=5)
        # Ambient TV light from right side
        _paste_glow(canvas, "glow_blue", x + 120 * scale, gy - 82 * scale, 110 * scale, 0.36)

    elif pose == "couch_sink":
        # Plush minimalist dark sofa
        d.rounded_rectangle((x - 78 * scale, gy - 78 * scale, x - 44 * scale, gy - 4 * scale), radius=12, fill=(30, 38, 50, 245), outline=trim, width=2)
        d.rounded_rectangle((x - 78 * scale, gy - 36 * scale, x + 58 * scale, gy - 4 * scale), radius=10, fill=(38, 46, 60, 245), outline=trim, width=2)
        _paste_glow(canvas, "glow_blue", x + 122 * scale, gy - 75 * scale, 100 * scale, 0.30)

    elif pose == "stretch":
        # Uplifting radial teal-gold aura behind shoulders
        _paste_glow(canvas, "glow_teal", x, gy - 125 * scale, 120 * scale, 0.34)


def _draw_habit_fg_props(canvas: Image.Image, pose: str, x: float, gy: float, scale: float, t: float, joints: dict) -> None:
    """Handheld & glowing props drawn cleanly ON TOP of character hands."""
    d = ImageDraw.Draw(canvas, "RGBA")
    if pose == "alarm_getup":
        cx, cy = x + 92 * scale, gy - 54 * scale
        shk = math.sin(t * 60.0) * 3.0 * scale
        _paste_glow(canvas, "glow_teal", cx, cy, 52 * scale, 0.35)
        d = ImageDraw.Draw(canvas, "RGBA")
        d.ellipse((cx - 22 * scale + shk, cy - 22 * scale, cx + 22 * scale + shk, cy + 22 * scale), outline=(*AQUA, 245), width=4, fill=(10, 26, 34, 245))
        d.line([(cx + shk, cy), (cx + shk, cy - 12 * scale)], fill=(*ICE, 255), width=3)
        d.line([(cx + shk, cy), (cx + 9 * scale + shk, cy + 5 * scale)], fill=(*ICE, 255), width=3)
        d.arc((cx - 34 * scale + shk, cy - 34 * scale, cx + 34 * scale + shk, cy + 34 * scale), -145, -100, fill=(*AQUA, 235), width=3)
        d.arc((cx - 34 * scale + shk, cy - 34 * scale, cx + 34 * scale + shk, cy + 34 * scale), -80, -35, fill=(*AQUA, 235), width=3)

    elif pose == "snooze_roll":
        fz = get_font("display", int(30 * scale))
        off = (t * 28.0) % 24.0
        d.text((x - 10 * scale, gy - 98 * scale - off), "Z", font=fz, fill=(*ICE, 200))
        d.text((x + 16 * scale, gy - 118 * scale - off * 0.7), "z", font=get_font("display", int(22 * scale)), fill=(*GREY_LIGHT, 165))

    elif pose == "phone_3am":
        hx, hy = joints["hand_f"]
        _paste_glow(canvas, "glow_blue", hx, hy - 14 * scale, 110 * scale, 0.80)
        d = ImageDraw.Draw(canvas, "RGBA")
        d.rounded_rectangle((hx - 5 * scale, hy - 20 * scale, hx + 8 * scale, hy + 2 * scale), radius=3, fill=(*PHONE_BLUE, 255))
        _draw_centered_text(d, x + 15 * scale, gy - 170 * scale, "3:00 AM", get_font("mono", int(28 * scale)), (*RED_CORE, 240))

    elif pose == "read_book":
        hx, hy = joints["hand_f"]
        _paste_glow(canvas, "glow_gold", hx + 8 * scale, hy - 6 * scale, 68 * scale, 0.42)
        d = ImageDraw.Draw(canvas, "RGBA")
        d.polygon([(hx - 16 * scale, hy - 14 * scale), (hx + 4 * scale, hy - 6 * scale), (hx + 4 * scale, hy + 16 * scale), (hx - 16 * scale, hy + 8 * scale)], fill=(*WHITE, 245))
        d.polygon([(hx + 24 * scale, hy - 14 * scale), (hx + 4 * scale, hy - 6 * scale), (hx + 4 * scale, hy + 16 * scale), (hx + 24 * scale, hy + 8 * scale)], fill=(*GOLD_BRIGHT, 245))

    elif pose == "scroll_phone":
        hx, hy = joints["hand_f"]
        _paste_glow(canvas, "glow_blue", hx - 10 * scale, hy - 20 * scale, 120 * scale, 0.78)
        d = ImageDraw.Draw(canvas, "RGBA")
        d.rounded_rectangle((hx - 4 * scale, hy - 22 * scale, hx + 10 * scale, hy + 4 * scale), radius=3, fill=(*PHONE_BLUE, 255))

    elif pose == "chips":
        hx, hy = joints["hand_b"]
        d.polygon([(hx - 18 * scale, hy - 14 * scale), (hx + 16 * scale, hy - 18 * scale), (hx + 12 * scale, hy + 26 * scale), (hx - 12 * scale, hy + 26 * scale)], fill=(208, 88, 52, 245), outline=(*WHITE_DIM, 210), width=2)

    elif pose == "drink_water":
        hx, hy = joints["hand_f"]
        d.rounded_rectangle((hx - 7 * scale, hy - 26 * scale, hx + 9 * scale, hy + 6 * scale), radius=4, fill=(*CYAN, 230), outline=(*ICE, 240), width=2)

    elif pose == "drink_soda":
        hx, hy = joints["hand_f"]
        d.rounded_rectangle((hx - 8 * scale, hy - 20 * scale, hx + 9 * scale, hy + 8 * scale), radius=3, fill=(*RED_CORE, 245), outline=(*WHITE_DIM, 210), width=2)

    elif pose == "write_notebook":
        hx, hy = joints["hand_f"]
        d.line([(hx, hy - 14 * scale), (hx - 4 * scale, hy + 6 * scale)], fill=(*AQUA, 255), width=3)

    elif pose == "gamepad":
        hx, hy = joints["hand_f"]
        d.rounded_rectangle((hx - 20 * scale, hy - 9 * scale, hx + 20 * scale, hy + 11 * scale), radius=9, fill=(44, 52, 66, 250), outline=(*ICE, 220), width=2)
        d.ellipse((hx + 6 * scale, hy - 4 * scale, hx + 12 * scale, hy + 2 * scale), fill=(*RED_CORE, 255))
        d.ellipse((hx - 12 * scale, hy - 4 * scale, hx - 6 * scale, hy + 2 * scale), fill=(*PHONE_BLUE, 255))

    elif pose == "jog":
        # Dynamic speed lines trailing behind runner
        for k in range(3):
            ly = gy - (48 + k * 34) * scale
            lx = x - (72 + ((t * 220 + k * 29) % 45)) * scale
            d.line([(lx, ly), (lx - 42 * scale, ly)], fill=(*AQUA, 125 - k * 25), width=3)


# ---------------------------------------------------------------------------
# MAIN FRAME RENDERER
# ---------------------------------------------------------------------------
def render_frame(t: float) -> Image.Image:
    _init_assets()
    t = clamp(t, 0.0, DURATION)

    canvas = _ASSETS["bg"].copy()
    d = ImageDraw.Draw(canvas, "RGBA")
    _draw_motes(d, t, alpha=0.85)

    day = get_day(t)
    v_b = val_better(day)
    v_w = val_worse(day)
    pulse = get_beat_pulse(t)
    left_rect, right_rect = get_lane_rects(t)
    exp = get_expansion(t)
    in_split = (exp < 0.995)

    # Loop-back match frame on final 0.5s
    if t >= T_FINAL_HIT:
        loop_p = ease_out_expo(inv_lerp(T_FINAL_HIT, DURATION, t))
        if loop_p > 0.35:
            return _render_s1_opening(canvas, 0.0, pulse=1.0 - loop_p * 0.5)

    # -------------------- S1: HOOK (0.0 -> 2.0) --------------------
    if t < T_HABIT_START:
        return _render_s1_opening(canvas, t, pulse)

    # -------------------- S2: HABITS (2.0 -> 10.0) --------------------
    if t < T_LAUGH_START:
        beat_idx = int(clamp(int((t - T_HABIT_START) / 0.5), 0, len(HABIT_BEATS) - 1))
        lp, rp, llbl, rlbl = HABIT_BEATS[beat_idx]
        bp = get_beat_phase(t)
        slam_s = 1.0 + 0.05 * math.exp(-bp * 10.0)

        # Stage volumetric spotlights!
        canvas.paste(_ASSETS["spot_teal"], (10, 120), _ASSETS["spot_teal"])
        canvas.paste(_ASSETS["spot_slate"], (550, 120), _ASSETS["spot_slate"])

        d = ImageDraw.Draw(canvas, "RGBA")
        _draw_grid(d, 0, left_rect[2], show_labels=True, alpha=0.85)
        _draw_grid(d, right_rect[0], WIDTH, show_labels=False, alpha=0.72)

        _draw_curve(canvas, 34, left_rect[2] - 28, day, True, GOLD, width=5, glow=0.35 + pulse * 0.35)
        _draw_curve(canvas, right_rect[0] + 28, WIDTH - 34, day, False, GREY_LIGHT, width=5)

        lcx = (left_rect[0] + left_rect[2]) * 0.5
        rcx = (right_rect[0] + right_rect[2]) * 0.5
        gy_habit = 1235.0
        sc_h = 1.50 * slam_s

        # Behind-character furniture/props
        _draw_habit_bg_props(canvas, lp, lcx, gy_habit, sc_h, t, True)
        _draw_habit_bg_props(canvas, rp, rcx, gy_habit, 1.50, t, False)

        # Distinct characters: HERO vs RIVAL!
        lj = draw_stickman(canvas, lp, lcx, gy_habit, sc_h, t, phase=t * 9.0, facing=1.0, style="hero", gold_glow=0.28 + 0.20 * pulse)
        rj = draw_stickman(canvas, rp, rcx, gy_habit, 1.50, t, phase=t * 7.0,
                           facing=-1.0 if rp in ("scroll_phone", "drink_soda") else 1.0,
                           style="rival", grey_fade=0.18, blue_face=0.75 if rp in ("scroll_phone", "phone_3am") else 0.0)

        # Foreground handheld props
        _draw_habit_fg_props(canvas, lp, lcx, gy_habit, sc_h, t, lj)
        _draw_habit_fg_props(canvas, rp, rcx, gy_habit, 1.50, t, rj)

        # Blue-green glowing beat micro-labels!
        _paste_glow(canvas, "glow_teal", lcx, 1345, 110, 0.24)
        d = ImageDraw.Draw(canvas, "RGBA")
        _draw_centered_text(d, lcx, 1345, llbl, get_font("display", 42), (*AQUA, 255))
        _draw_centered_text(d, rcx, 1345, rlbl, get_font("display", 40), (*ICE, 195))

        _draw_divider(d)
        _draw_top_hud(canvas, t, day, v_b, v_w, exp)

        if t >= T_NO_DIFF_TEXT:
            a_nd = ease_out_cubic(inv_lerp(T_NO_DIFF_TEXT, T_NO_DIFF_TEXT + 0.3, t))
            d = ImageDraw.Draw(canvas, "RGBA")
            d.rounded_rectangle((WIDTH * 0.5 - 245, 1525, WIDTH * 0.5 + 245, 1595), radius=16, fill=(8, 22, 30, int(235 * a_nd)), outline=(*CYAN, int(190 * a_nd)), width=2)
            _draw_centered_text(d, WIDTH * 0.5, 1560, "no visible difference.", get_font("bold", 34), (*ICE, int(250 * a_nd)))

        return _apply_post(canvas, t)

    # -------------------- S3: THE LAUGH (10.0 -> 16.0) --------------------
    if t < T_PLATEAU_START:
        canvas.paste(_ASSETS["spot_slate"], (10, 120), _ASSETS["spot_slate"])
        d = ImageDraw.Draw(canvas, "RGBA")
        _draw_grid(d, 0, left_rect[2], show_labels=True, alpha=0.9)
        _draw_grid(d, right_rect[0], WIDTH, show_labels=False, alpha=0.78)
        _draw_curve(canvas, 34, left_rect[2] - 28, day, True, GOLD, width=6, glow=0.25)
        _draw_curve(canvas, right_rect[0] + 28, WIDTH - 34, day, False, GREY, width=6)

        lcx = (left_rect[0] + left_rect[2]) * 0.5
        rcx = (right_rect[0] + right_rect[2]) * 0.5

        # Rain + exercise mat + hero doing TRUE STRAIGHT-PLANK pushups!
        _draw_habit_bg_props(canvas, "pushup_rain", lcx, 1295, 1.50, t, True)
        d = ImageDraw.Draw(canvas, "RGBA")
        _draw_rain(d, 0, left_rect[2], t, get_rain_intensity(t), floor_y=1295.0)
        draw_stickman(canvas, "pushup_rain", lcx, 1295, 1.50, t, phase=t * 4.6, facing=1.0, style="hero", gold_glow=0.22, fatigue=0.32)

        # DISTINCT right-lane laughing crew (rival + friend1 pompadour + friend2 afro + friend3 cap!)
        draw_stickman(canvas, "party_laugh", rcx - 115, 1295, 1.32, t, phase=t * 6.28, facing=-1.0, style="rival", grey_fade=0.10)
        draw_stickman(canvas, "party_laugh", rcx - 12,  1295, 1.38, t, phase=t * 6.28 + 0.7, facing=-1.0, style="friend1", grey_fade=0.05)
        draw_stickman(canvas, "party_laugh", rcx + 88,  1295, 1.26, t, phase=t * 6.28 + 1.4, facing=-1.0, style="friend2", grey_fade=0.05)
        draw_stickman(canvas, "party_laugh", rcx + 168, 1295, 1.30, t, phase=t * 6.28 + 2.1, facing=-1.0, style="friend3", grey_fade=0.05)

        d = ImageDraw.Draw(canvas, "RGBA")
        if 11.8 <= t < 13.8:
            pop = ease_out_back(inv_lerp(11.8, 12.1, t))
            _draw_centered_text(d, WIDTH * 0.5, 1565, "DAY 60", get_font("display", int(58 * pop)), (*CYAN, 240))
        elif t >= 15.0:
            pop = ease_out_back(inv_lerp(15.0, 15.3, t))
            _draw_centered_text(d, WIDTH * 0.5, 1565, "DAY 100", get_font("display", int(62 * pop)), (*AQUA, 250))

        sb = SPEECH_BUBBLES[0]
        if sb[0] <= t <= sb[1]:
            ba = min(inv_lerp(sb[0], sb[0] + 0.16, t), 1.0 - inv_lerp(sb[1] - 0.2, sb[1], t))
            bs = ease_out_back(inv_lerp(sb[0], sb[0] + 0.2, t))
            _draw_speech_bubble(canvas, rcx + 10, 915, sb[3], ba, scale=lerp(0.75, 1.0, bs))

        _draw_divider(d)
        _draw_top_hud(canvas, t, day, v_b, v_w, exp)
        return _apply_post(canvas, t)

    # -------------------- S4: THE PLATEAU (16.0 -> 20.0) --------------------
    if t < T_SILENCE_START:
        fat = ease_in_out_sine(inv_lerp(16.0, 19.5, t))
        _draw_grid(d, 0, left_rect[2], show_labels=True, alpha=0.9)
        if in_split:
            _draw_grid(d, right_rect[0], WIDTH, show_labels=False, alpha=0.45)
        _draw_curve(canvas, 34, left_rect[2] - 28, day, True, GOLD, width=6, glow=0.18 * (1.0 - fat * 0.6))
        if in_split:
            _draw_curve(canvas, right_rect[0] + 28, WIDTH - 34, day, False, GREY_DARK, width=5)

        d = ImageDraw.Draw(canvas, "RGBA")
        _draw_rain(d, 0, left_rect[2], t, get_rain_intensity(t), floor_y=1335.0)

        lcx = (left_rect[0] + left_rect[2]) * 0.5
        mir_x = lcx + 95
        # Sleek beveled mirror frame + overhead light strip
        d.line([(mir_x - 36, 946), (mir_x + 36, 946)], fill=(*ICE, 200), width=5)
        _paste_glow(canvas, "glow_cyan", mir_x, 965, 85, 0.28)
        d = ImageDraw.Draw(canvas, "RGBA")
        d.rounded_rectangle((mir_x - 24, 960, mir_x + 24, 1340), radius=10, fill=(18, 32, 42, 185), outline=(*TEAL, 200), width=4)
        draw_stickman(canvas, "mirror_check", mir_x + 68, 1335, 1.38, t, facing=-1.0, style="hero", grey_fade=0.45, alpha=0.40, reflection=False)
        pose_l = "slump_stare" if t > 18.4 else "mirror_check"
        draw_stickman(canvas, pose_l, lcx - 35, 1335, 1.48, t, facing=1.0, style="hero", gold_glow=0.14 * (1.0 - fat * 0.5), fatigue=fat)

        if in_split:
            rcx = (right_rect[0] + right_rect[2]) * 0.5
            draw_stickman(canvas, "scroll_phone", rcx, 1335, 1.38, t, facing=-1.0, style="rival", grey_fade=0.55, blue_face=0.45, alpha=0.55)
            d = ImageDraw.Draw(canvas, "RGBA")
            d.rectangle(right_rect, fill=(4, 8, 12, int(115 * (1.0 - exp))))

        d = ImageDraw.Draw(canvas, "RGBA")
        _draw_centered_text(d, lcx, 1555, "STILL FLAT.", get_font("display", 48), (*CYAN, int(235 * smoothstep(inv_lerp(17.2, 17.8, t)))))
        if in_split:
            _draw_divider(d)
        _draw_top_hud(canvas, t, day, v_b, v_w, exp)
        return _apply_post(canvas, t)

    # -------------------- S5: SILENCE (20.0 -> 22.0) --------------------
    if t < T_DECISION_START:
        _draw_grid(d, 0, WIDTH, show_labels=True, show_days=True, alpha=0.72)
        _draw_curve(canvas, 64, WIDTH - 64, day, True, GOLD, width=7, glow=0.12)

        bx, by = WIDTH * 0.5 + 145, 1085
        hb = math.exp(-abs(t - T_HEARTBEAT) * 14.0) if abs(t - T_HEARTBEAT) < 0.35 else 0.0
        _paste_glow(canvas, "glow_red", bx, by, 200 + hb * 60, 0.72 + hb * 0.25)
        d = ImageDraw.Draw(canvas, "RGBA")
        d.rounded_rectangle((bx - 108, by - 46, bx + 108, by + 46), radius=16, fill=(*RED_CORE, 248), outline=(*WHITE, 235), width=4)
        _draw_centered_text(d, bx, by, "QUIT", get_font("display", 56), (*WHITE, 255))

        reach_p = ease_out_cubic(inv_lerp(20.1, 21.15, t))
        draw_stickman(canvas, "quit_reach", WIDTH * 0.5 - 105, 1345, 1.92, t, phase=reach_p, facing=1.0, style="hero", grey_fade=0.16, red_glow=0.22 + hb * 0.2)

        a_vo = min(inv_lerp(20.2, 20.5, t), 1.0 - inv_lerp(21.75, 22.0, t))
        if a_vo > 0.02:
            d = ImageDraw.Draw(canvas, "RGBA")
            _draw_centered_text(d, WIDTH * 0.5, 1600, "This is where most people quit.", get_font("bold", 38), (*ICE, int(242 * a_vo)))

        _draw_top_hud(canvas, t, day, v_b, v_w, 1.0)
        return _apply_post(canvas, t)

    # -------------------- S6: DECISION & SHATTER (22.0 -> 24.0) --------------------
    if t < T_DROP:
        _draw_grid(d, 0, WIDTH, show_labels=True, show_days=True, alpha=0.80)
        _draw_curve(canvas, 64, WIDTH - 64, day, True, GOLD, width=7, glow=0.35 + 0.55 * inv_lerp(22.5, 24.0, t))

        bx, by = WIDTH * 0.5 + 145, 1085
        if t < T_SHATTER:
            _paste_glow(canvas, "glow_red", bx, by, 185, 0.72)
            d = ImageDraw.Draw(canvas, "RGBA")
            d.rounded_rectangle((bx - 108, by - 46, bx + 108, by + 46), radius=16, fill=(*RED_CORE, 248), outline=(*WHITE, 235), width=4)
            _draw_centered_text(d, bx, by, "QUIT", get_font("display", 56), (*WHITE, 255))
        else:
            dt = t - T_SHATTER
            fade = clamp(1.0 - dt / 1.25)
            d = ImageDraw.Draw(canvas, "RGBA")
            for ox, oy, vx, vy, sz, rot_v, r0 in _ASSETS["shards"]:
                px = bx + ox + vx * dt
                py = by + oy + vy * dt + 0.5 * 980.0 * dt * dt
                ang = r0 + rot_v * dt
                pts = [
                    (px + math.cos(ang) * sz, py + math.sin(ang) * sz),
                    (px + math.cos(ang + 2.1) * sz * 0.7, py + math.sin(ang + 2.1) * sz * 0.7),
                    (px + math.cos(ang + 4.1) * sz * 0.85, py + math.sin(ang + 4.1) * sz * 0.85),
                ]
                d.polygon(pts, fill=(*RED_GLOW, int(255 * fade)))

        charge = inv_lerp(22.5, 24.0, t)
        if t < 22.7:
            draw_stickman(canvas, "idle_ready", WIDTH * 0.5 - 120, 1345, 1.88, t, facing=-1.0, style="hero", gold_glow=0.25)
        else:
            _paste_glow(canvas, "glow_teal", WIDTH * 0.5 - 80, 1275, 140 + charge * 170, 0.25 + 0.40 * charge)
            _paste_glow(canvas, "glow_gold_bright", WIDTH * 0.5 - 80, 1275, 120 + charge * 140, 0.22 + 0.42 * charge)
            draw_stickman(canvas, "crouch_sprint", WIDTH * 0.5 - 80, 1345, lerp(1.90, 2.08, charge), t, facing=1.0, style="hero", gold_glow=0.45 + 0.55 * charge)

        _draw_top_hud(canvas, t, day, v_b, v_w, 1.0)
        return _apply_post(canvas, t)

    # -------------------- S7: THE DROP (24.0 -> 32.0) --------------------
    if t < T_HAND_START:
        d = ImageDraw.Draw(canvas, "RGBA")
        _draw_embers(d, t, intensity=1.0)

        if t < T_DROP_SPLIT or t >= T_BREAKTHROUGH:
            canvas.paste(_ASSETS["spot_gold"], (160, 140), _ASSETS["spot_gold"])
            d = ImageDraw.Draw(canvas, "RGBA")
            _draw_grid(d, 0, WIDTH, show_labels=True, show_days=True, alpha=0.85)
            tip = _draw_curve(canvas, 68, WIDTH - 68, day, True, GOLD_BRIGHT, width=10, glow=0.95)
            if t < T_CLIMB_WALL:
                draw_stickman(canvas, "sprint_slope", tip[0] - 18, tip[1], 1.72, t, phase=t * 15.0, facing=1.0, style="hero", gold_glow=0.95, reflection=False)
            elif t < T_DROP_SPLIT:
                draw_stickman(canvas, "climb_wall", tip[0] - 8, tip[1] + 22, 1.82, t, phase=t * 11.5, facing=1.0, style="hero", gold_glow=1.0, reflection=False)
            else:
                _paste_glow(canvas, "glow_gold_bright", tip[0], tip[1] - 40, 295, 0.80)
                draw_stickman(canvas, "stretch", tip[0] - 20, tip[1], 1.90, t, facing=1.0, style="hero", gold_glow=1.0, reflection=False)
        else:
            _draw_grid(d, 0, left_rect[2], show_labels=True, alpha=0.9)
            _draw_grid(d, right_rect[0], WIDTH, show_labels=False, alpha=0.55)
            ltip = _draw_curve(canvas, 34, left_rect[2] - 28, day, True, GOLD_BRIGHT, width=9, glow=0.95)
            rtip = _draw_curve(canvas, right_rect[0] + 28, WIDTH - 34, day, False, GREY, width=6)

            draw_stickman(canvas, "climb_wall", ltip[0] - 6, ltip[1] + 15, 1.52, t, phase=t * 12.0, facing=1.0, style="hero", gold_glow=1.0, reflection=False)

            rcx = (right_rect[0] + right_rect[2]) * 0.5
            walk_p = inv_lerp(28.0, 29.8, t)
            draw_stickman(canvas, "right_slump_alone", rcx - 42, rtip[1], lerp(1.22, 0.94, walk_p), t, facing=1.0, style="rival", grey_fade=0.65, blue_face=0.65)
            # Distinct departing friends walking away right!
            for idx_f, (st_f, off_x) in enumerate((("friend1", 75), ("friend3", 148))):
                fx = rcx + off_x + walk_p * 260
                if fx < WIDTH + 60:
                    draw_stickman(canvas, "jog", fx, GRAPH_FLOOR_Y, 1.12, t, phase=t * 6.0 + idx_f, facing=1.0, style=st_f, grey_fade=0.45, alpha=1.0 - walk_p * 0.72)

            d = ImageDraw.Draw(canvas, "RGBA")
            _draw_divider(d)

        # Glowing blue-green slam texts with custom raised exponents!
        for t0, t1, txt, col, sz in SLAM_TEXTS:
            if t0 <= t < t1:
                p_in = ease_out_back(inv_lerp(t0, t0 + 0.18, t), s=1.8)
                a_out = 1.0 - inv_lerp(t1 - 0.18, t1, t)
                cur_sz = max(40, int(min(sz, 146 if txt == "37.8×" else sz) * lerp(0.55, 1.0, p_in)))
                sy_txt = 432 if (T_DROP_SPLIT <= t < T_BREAKTHROUGH) else 470
                _paste_glow(canvas, "glow_cyan", WIDTH * 0.5, sy_txt, 240, 0.36 * a_out)
                d = ImageDraw.Draw(canvas, "RGBA")
                if "1.01" in txt:
                    _draw_exponent_text(d, WIDTH * 0.5, sy_txt, "1.01", "365", "", cur_sz, (*col, int(255 * a_out)), stroke_fill=(4, 10, 16, int(235 * a_out)), stroke_width=6)
                elif "0.99" in txt:
                    _draw_exponent_text(d, WIDTH * 0.5, sy_txt, "0.99", "365", "= 0.03", cur_sz, (*col, int(255 * a_out)), stroke_fill=(4, 10, 16, int(235 * a_out)), stroke_width=5)
                else:
                    _draw_centered_text(d, WIDTH * 0.5, sy_txt, txt, get_font("display", cur_sz), (*col, int(255 * a_out)), stroke_fill=(4, 10, 16, int(235 * a_out)), stroke_width=6)

        _draw_top_hud(canvas, t, day, v_b, v_w, exp)
        return _apply_post(canvas, t)

    # -------------------- S8: DAY 365 — THE HAND (32.0 -> 36.0) --------------------
    if t < T_END_START:
        _draw_grid(d, 0, WIDTH, show_labels=True, show_days=True, alpha=0.82)
        tip = _draw_curve(canvas, 78, WIDTH - 108, 365.0, True, GOLD, width=9, glow=0.72)

        grey_x = 225.0
        flipped = is_right_flipped_to_better(t)
        grey_glow = 0.78 * ease_out_cubic(inv_lerp(T_COUNTER_RESET, T_COUNTER_RESET + 0.45, t)) if flipped else 0.0
        draw_stickman(canvas, "take_card", grey_x, GRAPH_FLOOR_Y, 1.25, t, facing=1.0, style="rival", grey_fade=0.0 if flipped else 0.45, gold_glow=grey_glow)

        if t < T_SLIDE_START:
            draw_stickman(canvas, "stand_top_gold", tip[0], tip[1], 1.52, t, facing=-1.0, style="hero", gold_glow=0.88, reflection=False)
        elif t < T_SLIDE_START + 0.95:
            sp = ease_in_out_sine(inv_lerp(T_SLIDE_START, T_SLIDE_START + 0.95, t))
            sd = lerp(365.0, 62.0, sp)
            sx = lerp(78, WIDTH - 108, sd / MAX_DAYS)
            sy = lerp(val_to_y(val_better(sd)), GRAPH_FLOOR_Y, sp * sp)
            draw_stickman(canvas, "slide_down", sx, sy, 1.50, t, facing=-1.0, style="hero", gold_glow=0.85, reflection=False)
        else:
            gx_h = 545.0
            draw_stickman(canvas, "offer_card", gx_h, GRAPH_FLOOR_Y, 1.52, t, facing=-1.0, style="hero", gold_glow=0.85)
            hp = get_card_handover_progress(t)
            cx_c = lerp(gx_h - 115, grey_x + 92, hp)
            cy_c = lerp(GRAPH_FLOOR_Y - 122, GRAPH_FLOOR_Y - 102, hp)
            _paste_glow(canvas, "glow_teal", cx_c, cy_c, 86, 0.85)
            d = ImageDraw.Draw(canvas, "RGBA")
            d.rounded_rectangle((cx_c - 44, cy_c - 26, cx_c + 44, cy_c + 26), radius=8, fill=(*AQUA, 255), outline=(*WHITE, 240), width=3)
            _draw_centered_text(d, cx_c, cy_c, "DAY 1", get_font("display", 26), (6, 16, 22, 255))

        sb = SPEECH_BUBBLES[1]
        if sb[0] <= t <= sb[1]:
            ba = min(inv_lerp(sb[0], sb[0] + 0.16, t), 1.0 - inv_lerp(sb[1] - 0.2, sb[1], t))
            bs = ease_out_back(inv_lerp(sb[0], sb[0] + 0.2, t))
            _draw_speech_bubble(canvas, 545, 1175, sb[3], ba, scale=lerp(0.75, 1.0, bs))

        d = ImageDraw.Draw(canvas, "RGBA")
        if flipped:
            pop = ease_out_back(inv_lerp(T_COUNTER_RESET, T_COUNTER_RESET + 0.22, t))
            _draw_centered_text(d, grey_x + 40, GRAPH_FLOOR_Y + 62, "1% BETTER · DAY 1 · 1.00", get_font("display", int(30 * pop)), (*AQUA, 255))
        else:
            _draw_centered_text(d, grey_x, GRAPH_FLOOR_Y + 62, "1% WORSE · 0.03", get_font("display", 28), (*GREY_LIGHT, 215))

        _draw_top_hud(canvas, t, day, v_b, 1.00 if flipped else v_w, 1.0)
        return _apply_post(canvas, t)

    # -------------------- S9: ENDING (36.0 -> 40.0) --------------------
    fade_in = ease_out_cubic(inv_lerp(T_END_START, T_END_START + 0.55, t))
    _paste_glow(canvas, "glow_teal", WIDTH * 0.5, 760, 390, 0.24 * fade_in)
    _paste_glow(canvas, "glow_gold", WIDTH * 0.5, 1300, 320, 0.34 * fade_in)
    d = ImageDraw.Draw(canvas, "RGBA")
    d.line([(160, 1480), (WIDTH - 160, 1480)], fill=(*AQUA, int(205 * fade_in)), width=4)

    # Both distinct characters stand tall side-by-side!
    draw_stickman(canvas, "idle_ready", WIDTH * 0.5 - 108, 1480, 1.82, t, facing=1.0, style="hero", gold_glow=0.80)
    draw_stickman(canvas, "idle_ready", WIDTH * 0.5 + 108, 1480, 1.82, t, facing=-1.0, style="rival", grey_fade=0.0, gold_glow=0.65 * fade_in)

    d = ImageDraw.Draw(canvas, "RGBA")
    p1 = ease_out_back(inv_lerp(T_END_START + 0.15, T_END_START + 0.55, t))
    p2 = ease_out_back(inv_lerp(T_END_START + 0.95, T_END_START + 1.35, t))
    _draw_centered_text(d, WIDTH * 0.5, 650, "DAY ONE", get_font("display", int(136 * max(0.2, p1))), (*AQUA, int(255 * fade_in)))
    _draw_centered_text(d, WIDTH * 0.5, 765, "or", get_font("bold", 54), (*ICE, int(215 * fade_in)))
    _draw_centered_text(d, WIDTH * 0.5, 880, "ONE DAY?", get_font("display", int(136 * max(0.2, p2))), (*CYAN, int(235 * clamp(inv_lerp(T_END_START + 0.95, T_END_START + 1.35, t)))))

    return _apply_post(canvas, t)


def _render_s1_opening(canvas: Image.Image, t: float, pulse: float) -> Image.Image:
    slam = ease_out_back(inv_lerp(0.0, 0.25, t), s=1.6) if t > 0 else 1.0
    sc = lerp(1.06, 1.0, slam) + 0.022 * pulse
    canvas.paste(_ASSETS["spot_teal"], (10, 140), _ASSETS["spot_teal"])
    canvas.paste(_ASSETS["spot_slate"], (550, 140), _ASSETS["spot_slate"])
    d = ImageDraw.Draw(canvas, "RGBA")
    _draw_grid(d, 0, SPLIT_X - 2, show_labels=True, alpha=0.85)
    _draw_grid(d, SPLIT_X + 2, WIDTH, show_labels=False, alpha=0.85)

    _paste_glow(canvas, "glow_teal", 270, GRAPH_FLOOR_Y - 26, 95, 0.44)
    _paste_glow(canvas, "glow_blue", 810, GRAPH_FLOOR_Y - 26, 80, 0.28)

    # Distinct Hero vs Rival standing TALL & confident!
    draw_stickman(canvas, "idle_ready", SPLIT_X * 0.5, GRAPH_FLOOR_Y, 1.82 * sc, t, facing=1.0, style="hero", gold_glow=0.22 + 0.18 * pulse)
    draw_stickman(canvas, "idle_ready", SPLIT_X + SPLIT_X * 0.5, GRAPH_FLOOR_Y, 1.82 * sc, t, facing=-1.0, style="rival", grey_fade=0.05)

    d = ImageDraw.Draw(canvas, "RGBA")
    _draw_divider(d)
    _draw_top_hud(canvas, t, 1.0, 1.00, 1.00, 0.0)
    return _apply_post(canvas, t)


def _draw_divider(draw: ImageDraw.ImageDraw) -> None:
    draw.rectangle((SPLIT_X - DIVIDER_W // 2, 265, SPLIT_X + DIVIDER_W // 2, GRAPH_FLOOR_Y + 80), fill=(*AQUA, 165))


def _draw_top_hud(canvas: Image.Image, t: float, day: float, v_b: float, v_w: float, exp: float) -> None:
    prefix, highlight, hcol = get_header_title(t)
    if prefix or highlight:
        _paste_glow(canvas, "glow_cyan", WIDTH * 0.5, 145, 290, 0.18)
        d = ImageDraw.Draw(canvas, "RGBA")
        f_hd = get_font("display", 66)
        txt_full = f"{prefix} {highlight}".strip()
        w_pre = d.textbbox((0, 0), prefix + " ", font=f_hd)[2] if prefix else 0
        w_all = d.textbbox((0, 0), txt_full, font=f_hd)[2]
        tx, ty = WIDTH * 0.5 - w_all * 0.5, 112
        if prefix:
            d.text((tx, ty), prefix, font=f_hd, fill=(*ICE, 252))
        if highlight:
            d.text((tx + w_pre, ty), highlight, font=f_hd, fill=(*hcol, 255))
    else:
        d = ImageDraw.Draw(canvas, "RGBA")

    if prefix != "DAY":
        f_day = get_font("mono", 30)
        day_int = max(1, min(365, int(round(day))))
        _draw_centered_text(d, WIDTH * 0.5, 224, f"DAY {day_int}", f_day, (*(AQUA if t >= T_DROP else CYAN), 240))

    if exp < 0.7:
        a = int(255 * (1.0 - inv_lerp(0.35, 0.7, exp)))
        f_lbl = get_font("display", 38)
        f_num = get_font("mono", 48)
        _draw_centered_text(d, SPLIT_X * 0.5, 295, "1% BETTER", f_lbl, (*TEAL, a))
        _draw_centered_text(d, SPLIT_X * 0.5, 348, f"{v_b:.2f}×", f_num, (*AQUA, a))
        _draw_centered_text(d, SPLIT_X + SPLIT_X * 0.5, 295, "1% WORSE", f_lbl, (*ICE, int(a * 0.85)))
        d.line([(SPLIT_X + SPLIT_X * 0.5 - 88, 318), (SPLIT_X + SPLIT_X * 0.5 + 88, 318)], fill=(*RED_CORE, a), width=4)
        _draw_centered_text(d, SPLIT_X + SPLIT_X * 0.5, 348, f"{v_w:.2f}×", f_num, (*GREY_LIGHT, a))
    else:
        a = int(255 * inv_lerp(0.55, 0.9, exp))
        _draw_centered_text(d, WIDTH * 0.5, 295, f"1% BETTER  ·  {v_b:.2f}×", get_font("display", 42), (*AQUA, a))


def _draw_embers(draw: ImageDraw.ImageDraw, t: float, intensity: float = 1.0) -> None:
    for row in _ASSETS["embers"]:
        ex = (row[0] + math.sin(t * 2.5 + row[4]) * 26.0) % WIDTH
        ey = (row[1] - (t - T_DROP) * row[2]) % HEIGHT
        r = row[3]
        col = GOLD_BRIGHT if row[5] > 0.42 else AQUA
        draw.ellipse((ex - r, ey - r, ex + r, ey + r), fill=(*col, int(195 * intensity)))


def _apply_post(canvas: Image.Image, t: float) -> Image.Image:
    sx, sy = get_camera_shake(t)
    if abs(sx) > 0.3 or abs(sy) > 0.3:
        pad = int(math.ceil(max(abs(sx), abs(sy)))) + 4
        nw, nh = WIDTH + 2 * pad, HEIGHT + 2 * pad
        big = canvas.resize((nw, nh), Image.Resampling.BILINEAR)
        x0 = max(0, min(nw - WIDTH, int(round(pad - sx))))
        y0 = max(0, min(nh - HEIGHT, int(round(pad - sy))))
        canvas = big.crop((x0, y0, x0 + WIDTH, y0 + HEIGHT))

    col, fa = get_flash_alpha(t)
    if fa > 0.015:
        ov = Image.new("RGB", (WIDTH, HEIGHT), col)
        canvas = Image.blend(canvas, ov, clamp(fa))
    return canvas


# ---------------------------------------------------------------------------
# MULTIPROCESSING RENDER & QA HELPERS
# ---------------------------------------------------------------------------
def _worker_render_bytes(idx: int) -> bytes:
    return render_frame(idx / FPS).tobytes()


def render_keyframes() -> None:
    spots = [
        (0.05, "v2_01_hook_0s.png"),
        (2.75, "v2_02_pushup_chips_2s.png"),
        (3.25, "v2_03_read_scroll_3s.png"),
        (4.25, "v2_04_move_couch_4s.png"),
        (4.75, "v2_05_write_game_4s.png"),
        (5.70, "v2_06_sleep_3am_5s.png"),
        (13.30, "v2_07_laugh_rain_distinct_13s.png"),
        (18.20, "v2_08_plateau_mirror_18s.png"),
        (21.00, "v2_09_silence_quit_21s.png"),
        (24.60, "v2_10_drop_sprint_24s.png"),
        (28.60, "v2_11_drop_split_37x_28s.png"),
        (34.20, "v2_12_the_hand_card_34s.png"),
        (38.00, "v2_13_endcard_38s.png"),
    ]
    thumbs = []
    for ts, name in spots:
        im = render_frame(ts)
        im.save(os.path.join(KF_DIR, name))
        thumbs.append(im.resize((270, 480), Image.Resampling.BILINEAR))
        print(f"Saved {name} (t={ts:.2f}s)")

    cols, rows = 5, 3
    sheet = Image.new("RGB", (cols * 276, rows * 486), BG_BLACK)
    for i, th in enumerate(thumbs):
        r, c = divmod(i, cols)
        sheet.paste(th, (c * 276 + 3, r * 486 + 3))
    cs_path = os.path.join(CS_DIR, "v2_keyframes_sheet.png")
    sheet.save(cs_path)
    print(f"Saved contact sheet: {cs_path}")


def render_motion_check() -> None:
    strips = [
        ("v2_strip_pushup_2_5_to_3_0.png", np.linspace(2.52, 2.98, 8)),
        ("v2_strip_jog_4_0_to_4_5.png", np.linspace(4.02, 4.48, 8)),
    ]
    for name, times in strips:
        sheet = Image.new("RGB", (8 * 270, 480), BG_BLACK)
        for i, ts in enumerate(times):
            th = render_frame(float(ts)).resize((270, 480), Image.Resampling.BILINEAR)
            sheet.paste(th, (i * 270, 0))
        path = os.path.join(CS_DIR, name)
        sheet.save(path)
        print(f"Saved motion strip: {path}")


def render_full_video() -> None:
    out_mp4 = os.path.join(OUT_DIR, "one_percent_silent.mp4")
    cmd = [
        "ffmpeg", "-y", "-v", "warning",
        "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{WIDTH}x{HEIGHT}", "-r", str(FPS),
        "-i", "-",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709",
        "-color_trc", "bt709", "-color_range", "tv",
        "-x264-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709",
        "-tag:v", "avc1", "-movflags", "+faststart",
        out_mp4,
    ]
    print(f"Rendering V2 {TOTAL_FRAMES} frames ({DURATION:.1f}s @ {FPS}fps) -> {out_mp4}")
    t_start = time.time()
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    workers = max(2, min(6, (os.cpu_count() or 4) - 1))
    print(f"Using {workers} worker processes...")

    with mp.Pool(processes=workers, initializer=_init_assets) as pool:
        for i, raw in enumerate(pool.imap(_worker_render_bytes, range(TOTAL_FRAMES), chunksize=8)):
            proc.stdin.write(raw)
            if (i + 1) % 300 == 0 or (i + 1) == TOTAL_FRAMES:
                el = time.time() - t_start
                fps_r = (i + 1) / max(el, 1e-6)
                eta = (TOTAL_FRAMES - (i + 1)) / max(fps_r, 1e-6)
                print(f"  {i + 1}/{TOTAL_FRAMES} ({100*(i+1)/TOTAL_FRAMES:5.1f}%) | {fps_r:5.1f} fps | elapsed {el:5.1f}s | ETA {eta:5.1f}s", flush=True)

    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"FFmpeg exited with code {rc}")
    sz = os.path.getsize(out_mp4) / (1024 * 1024)
    print(f"DONE in {time.time() - t_start:.1f}s! File: {out_mp4} ({sz:.2f} MB)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--keyframes", action="store_true")
    ap.add_argument("--motion-check", action="store_true")
    ap.add_argument("--render", action="store_true")
    args = ap.parse_args()
    if args.keyframes:
        render_keyframes()
    if args.motion_check:
        render_motion_check()
    if args.render:
        render_full_video()
    if not (args.keyframes or args.motion_check or args.render):
        ap.print_help()
