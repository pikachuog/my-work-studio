#!/usr/bin/env python3
"""
WHO BREAKS THE CAGE? — Christmas Edition (Locked Iron Vault Door)
Remake of the original 1080x1920 60 FPS 40.0s stickman VS comparison short.

Changes strictly per brief:
  1. Characters wear the iconic Christmas head warmer (red Santa hat with fluffy
     snow-white fur brim & pom-pom) and knitted red/white/gold striped scarf
     with velocity-reactive trailing tails.
  2. Whole colour theme shifted to a cohesive dark-minimalist Christmas palette
     (midnight evergreen pine, hunter-spruce vault iron, antique brass/gold
     rivets/wheel/borders, holly-berry crimson, snow-ivory figures & dust motes).
  3. Exact original choreography, 2-bone IK locomotion, layout, camera moves,
     timing, text wording, speech bubbles, HUD counters, VFX, and audio stream.
"""

import argparse
import math
import multiprocessing as mp
import os
import subprocess
import time
from typing import Dict, List, Optional, Tuple

import cairo
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------------------
# VIDEO & CANVAS CONFIGURATION (IDENTICAL TO ORIGINAL)
# ---------------------------------------------------------------------------
WIDTH = 1080
HEIGHT = 1920
FPS = 60
DURATION = 40.0
TOTAL_FRAMES = int(round(DURATION * FPS))  # 2400 frames

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
FONT_PATH = os.path.join(SCRIPT_DIR, "fonts", "BebasNeue-Regular.ttf")

# ---------------------------------------------------------------------------
# CHRISTMAS COLOUR PALETTE (RGB 0..1 for Pycairo)
# Rich midnight evergreen-pine, festive crimson, antique gold & snow-ivory
# ---------------------------------------------------------------------------
BG_DARK = (0.016, 0.068, 0.048)          # #04110C deep midnight pine
BG_CHAMBER_TOP = (0.028, 0.125, 0.088)   # #072016 evergreen top
BG_CHAMBER_MID = (0.049, 0.192, 0.135)   # #0D3122 rich pine mid-wall
BG_CHAMBER_BOT = (0.022, 0.086, 0.062)   # #061610 deep spruce base

WALL_STEEL = (0.068, 0.165, 0.125)       # #112A20 forest-iron left wall & header
WALL_TRIM = (0.205, 0.365, 0.275)        # #345D46 frosted pine-brass trim
SEAM_COL = (0.240, 0.455, 0.345)         # subtle evergreen wall seams
FLOOR_DARK = (0.028, 0.082, 0.058)       # #07150F deep spruce floor slab
FLOOR_EDGE = (0.310, 0.470, 0.355)       # muted pine-gold floor lip
LANE_BORDER = (0.830, 0.665, 0.290)      # #D4AA4A antique Christmas gold border

# Vault door metals (hunter-pine iron + antique Christmas brass)
DOOR_SLAB_L = (0.112, 0.240, 0.184)      # #1C3D2F
DOOR_SLAB_M = (0.068, 0.158, 0.118)      # #11281E
DOOR_SLAB_R = (0.036, 0.095, 0.071)      # #091812
BRASS_RIM = (0.690, 0.545, 0.240)        # #B08B3D antique gold rim
BRASS_RIVET = (0.790, 0.640, 0.300)      # #C9A34C warm brass rivets
BRASS_WHEEL = (0.720, 0.575, 0.265)      # #B89343 locking wheel
BRASS_LOCK = (0.620, 0.490, 0.220)       # idle deadbolt brass
CONDUIT_COL = (0.210, 0.335, 0.260)      # dark pine-bronze pipe

# Characters & festive accents
WHITE_FIG = (0.988, 0.976, 0.949)        # #FCF9F2 warm snow-ivory
GREY_QUIT = (0.420, 0.490, 0.468)        # #6B7D77 frosted sage-pine grey
GOLD = (0.969, 0.776, 0.243)             # #F7C63E ornament gold
GOLD_BRIGHT = (1.000, 0.941, 0.651)      # #FFF0A6 starlight gold
AMBER_LIGHT = (1.000, 0.785, 0.360)      # #FFC85C warm candlelight hearth glow
RED_GLOW = (0.960, 0.155, 0.225)         # #F52739 holly-berry crimson
RED_SOFT = (0.870, 0.195, 0.245)         # #DE323F festive berry red

# Santa hat & knitted scarf palette
HAT_RED = (0.865, 0.118, 0.175)          # #DD1E2D classic plush Santa red
HAT_RED_HI = (0.965, 0.235, 0.275)       # bright velvety highlight
HAT_RED_SH = (0.560, 0.065, 0.115)       # deep cranberry fold shadow
FUR_WHITE = (0.985, 0.972, 0.948)        # #FBF8F2 fluffy snow-cream brim
FUR_SHADOW = (0.720, 0.735, 0.710)       # crisp underside brim shadow so cuff pops off white head
SCARF_RED = (0.835, 0.125, 0.180)        # knitted berry red
SCARF_RED_DARK = (0.590, 0.075, 0.120)   # back-side scarf fold shadow
SCARF_WHITE = (0.980, 0.965, 0.935)      # crisp knit cream stripe
SCARF_GOLD = (0.955, 0.770, 0.255)       # subtle metallic gold trim stripe

# Dimmed & Silhouette colors for hat/scarf state sync
QUIT_HAT_RED = (0.375, 0.265, 0.275)     # muted dusty burgundy-grey when quit
QUIT_FUR = (0.495, 0.530, 0.520)         # muted sage-grey fur trim when quit
SIL_DARK = (0.055, 0.088, 0.072)         # deep evergreen-black backlit silhouette

# Text / Subtitle colours
SUB_COLOR = (0.745, 0.835, 0.785)        # frosted mint-cream subtitle
HUD_WHITE = (0.945, 0.955, 0.930)        # warm snow-ivory HUD text

# Layout Geometry (3 Parallel Horizontal Vault Lanes — IDENTICAL TO ORIGINAL)
HEADER_H = 245
LANE_H = 510
LANE_GAP = 22
LANE_Y = [
    HEADER_H + 10,                          # Lane 0: COMPLAINT   (255..765)
    HEADER_H + 10 + LANE_H + LANE_GAP,      # Lane 1: ANGER       (787..1297)
    HEADER_H + 10 + 2 * (LANE_H + LANE_GAP) # Lane 2: OBSERVATION (1319..1829)
]
FLOOR_OFFSET = 438   # Floor y relative to lane top
DOOR_X = 860         # Left edge of the massive iron vault door
LEVER_X = 112        # X position of the counterweight lever on the left wall
LEVER_Y_OFF = 295    # Pivot Y of the lever relative to lane top

# Scale compensation so Bebas Neue matches original condensed title height/weight cleanly
BEBAs_SCALE = 1.04


# ---------------------------------------------------------------------------
# EASING & MATH UTILITIES (IDENTICAL TO ORIGINAL)
# ---------------------------------------------------------------------------
def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else (hi if v > hi else v)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def lerp_rgb(c1: Tuple[float, float, float], c2: Tuple[float, float, float], t: float) -> Tuple[float, float, float]:
    t = clamp(t)
    return (lerp(c1[0], c2[0], t), lerp(c1[1], c2[1], t), lerp(c1[2], c2[2], t))


def smoothstep(t: float) -> float:
    t = clamp(t)
    return t * t * (3.0 - 2.0 * t)


def ease_in_out_sine(t: float) -> float:
    t = clamp(t)
    return -(math.cos(math.pi * t) - 1.0) * 0.5


def ease_out_cubic(t: float) -> float:
    t = clamp(t)
    return 1.0 - (1.0 - t) ** 3


def ease_in_cubic(t: float) -> float:
    t = clamp(t)
    return t * t * t


def seg_t(t: float, t0: float, t1: float) -> float:
    if t1 <= t0:
        return 1.0 if t >= t1 else 0.0
    return clamp((t - t0) / (t1 - t0))


# ---------------------------------------------------------------------------
# REAL BEBAS NEUE TEXT RENDERER (PILLOW -> CAIRO SURFACE CACHE)
# Guarantees crisp Bebas Neue on Windows without GDI font fallback to Arial!
# ---------------------------------------------------------------------------
_FONT_CACHE: Dict[int, ImageFont.FreeTypeFont] = {}
_TEXT_CACHE: Dict[Tuple, Tuple[cairo.ImageSurface, int, int, float]] = {}


def _get_pil_font(size_px: int) -> ImageFont.FreeTypeFont:
    sz = max(8, int(round(size_px)))
    f = _FONT_CACHE.get(sz)
    if f is None:
        if os.path.exists(FONT_PATH):
            f = ImageFont.truetype(FONT_PATH, sz)
        else:
            f = ImageFont.load_default()
        _FONT_CACHE[sz] = f
    return f


def measure_text(text: str, size: float) -> float:
    font = _get_pil_font(size * BEBAs_SCALE)
    return float(font.getlength(text))


def draw_text(
    ctx: cairo.Context,
    text: str,
    x: float,
    baseline_y: float,
    size: float,
    color: Tuple[float, float, float],
    alpha: float = 1.0,
) -> float:
    """Draws crisp anti-aliased Bebas Neue text anchored at left baseline (x, baseline_y)."""
    if not text or alpha <= 0.004:
        return 0.0
    sz = max(8, int(round(size * BEBAs_SCALE)))
    col_q = (int(round(clamp(color[0]) * 255)),
             int(round(clamp(color[1]) * 255)),
             int(round(clamp(color[2]) * 255)))
    key = (text, sz, col_q)
    cached = _TEXT_CACHE.get(key)
    if cached is None:
        font = _get_pil_font(sz)
        adv = float(font.getlength(text))
        ascent, descent = font.getmetrics()
        pad_x = 6
        pad_y = 6
        w = max(4, int(math.ceil(adv)) + pad_x * 2)
        h = max(4, int(math.ceil(ascent + descent)) + pad_y * 2)
        # Render white alpha mask in L mode for razor-sharp premultiplied BGRA
        img_l = Image.new("L", (w, h), 0)
        d = ImageDraw.Draw(img_l)
        d.text((pad_x, pad_y), text, font=font, fill=255)
        mask = np.array(img_l, dtype=np.float32) / 255.0
        # Cairo ARGB32 on little-endian is premultiplied BGRA
        bgra = np.zeros((h, w, 4), dtype=np.uint8)
        bgra[:, :, 0] = np.clip(col_q[2] * mask, 0, 255).astype(np.uint8)
        bgra[:, :, 1] = np.clip(col_q[1] * mask, 0, 255).astype(np.uint8)
        bgra[:, :, 2] = np.clip(col_q[0] * mask, 0, 255).astype(np.uint8)
        bgra[:, :, 3] = np.clip(255.0 * mask, 0, 255).astype(np.uint8)
        arr = np.ascontiguousarray(bgra)
        surf = cairo.ImageSurface.create_for_data(
            arr, cairo.FORMAT_ARGB32, w, h, w * 4
        )
        # Keep backing array alive alongside cached surface
        cached = (surf, pad_x, pad_y + ascent, adv, arr)  # type: ignore
        if len(_TEXT_CACHE) > 256:
            _TEXT_CACHE.clear()
        _TEXT_CACHE[key] = cached  # type: ignore

    surf, off_x, off_y, adv, _arr = cached  # type: ignore
    ctx.set_source_surface(surf, x - off_x, baseline_y - off_y)
    if alpha >= 0.996:
        ctx.paint()
    else:
        ctx.paint_with_alpha(alpha)
    return adv


# ---------------------------------------------------------------------------
# 2-BONE INVERSE KINEMATICS SOLVER (IDENTICAL TO ORIGINAL)
# ---------------------------------------------------------------------------
def solve_2bone_ik(
    root: Tuple[float, float],
    target: Tuple[float, float],
    l1: float,
    l2: float,
    bend_dir: float = 1.0,
) -> Tuple[Tuple[float, float], Tuple[float, float]]:
    rx, ry = root
    tx, ty = target
    dx = tx - rx
    dy = ty - ry
    dist = math.hypot(dx, dy)
    if dist < 1e-4:
        dist = 1e-4

    max_reach = (l1 + l2) * 0.996
    min_reach = abs(l1 - l2) + 1e-2
    clamped_d = clamp(dist, min_reach, max_reach)

    base_angle = math.atan2(dy, dx)
    cos_a = clamp((l1 * l1 + clamped_d * clamped_d - l2 * l2) / (2.0 * l1 * clamped_d), -1.0, 1.0)
    angle_a = math.acos(cos_a)

    joint_angle = base_angle + bend_dir * angle_a
    mx = rx + math.cos(joint_angle) * l1
    my = ry + math.sin(joint_angle) * l1

    ex = rx + (dx / dist) * clamped_d
    ey = ry + (dy / dist) * clamped_d
    return (mx, my), (ex, ey)


# ---------------------------------------------------------------------------
# DETERMINISTIC DUST / SOFT SNOW MOTES (EXACT SAME POSITIONS & MOTION)
# ---------------------------------------------------------------------------
def build_dust_particles(seed: int = 42, count: int = 32) -> List[Dict]:
    rng = np.random.default_rng(seed)
    parts = []
    for _ in range(count):
        parts.append({
            "x": float(rng.uniform(40, DOOR_X - 20)),
            "y": float(rng.uniform(70, FLOOR_OFFSET - 20)),
            "r": float(rng.uniform(1.4, 3.6)),
            "vx": float(rng.uniform(-7.0, 7.0)),
            "vy": float(rng.uniform(-4.0, 3.0)),
            "phase": float(rng.uniform(0, 2 * math.pi)),
            "alpha": float(rng.uniform(0.16, 0.46)),
        })
    return parts


LANE_DUST = [build_dust_particles(101 + i, 28) for i in range(3)]


# ---------------------------------------------------------------------------
# CHRISTMAS ACCESSORIES: SANTA HAT (HEAD WARMER) & KNITTED STRIPED SCARF
# ---------------------------------------------------------------------------
def draw_christmas_scarf_tails(
    ctx: cairo.Context,
    neck_x: float,
    neck_y: float,
    torso_angle: float,
    facing: float,
    scale: float,
    t: float,
    vx: float,
    sit_factor: float,
    col_red: Tuple[float, float, float],
    col_red_dark: Tuple[float, float, float],
    col_white: Tuple[float, float, float],
    col_gold: Tuple[float, float, float],
    sil_u: float,
) -> None:
    """Draws the two trailing knitted scarf tails behind the character's neck."""
    ctx.save()
    ctx.translate(neck_x, neck_y)
    ctx.rotate(torso_angle)
    ctx.scale(facing, 1.0)

    # Local space: +x forward (facing direction), -x backward, +y down
    # Convert world horizontal speed into signed backward drag (clamped gently for soft cloth feel)
    forward_speed = vx * facing  # >0 moving forward, <0 backing up
    drag = clamp(forward_speed / 235.0, -0.22, 1.02)

    # When sitting slumped, drape down naturally rather than jutting backward
    drape = 1.0 - clamp(sit_factor)
    wave1 = math.sin(t * 4.2 + 0.4) * (2.6 + abs(drag) * 4.2) * scale
    wave2 = math.sin(t * 3.8 + 1.5) * (2.2 + abs(drag) * 3.6) * scale

    # Helper to draw one curved striped tail with fringe tassels
    def _draw_tail(
        p0: Tuple[float, float],
        ctrl: Tuple[float, float],
        p1: Tuple[float, float],
        w_start: float,
        w_end: float,
        base_col: Tuple[float, float, float],
        stripe_col: Tuple[float, float, float],
        gold_col: Tuple[float, float, float],
    ) -> None:
        steps = 18
        pts: List[Tuple[float, float]] = []
        nrms: List[Tuple[float, float]] = []
        for i in range(steps + 1):
            u = i / steps
            mu = 1.0 - u
            px = mu * mu * p0[0] + 2.0 * mu * u * ctrl[0] + u * u * p1[0]
            py = mu * mu * p0[1] + 2.0 * mu * u * ctrl[1] + u * u * p1[1]
            pts.append((px, py))
            tx = 2.0 * mu * (ctrl[0] - p0[0]) + 2.0 * u * (p1[0] - ctrl[0])
            ty = 2.0 * mu * (ctrl[1] - p0[1]) + 2.0 * u * (p1[1] - ctrl[1])
            tl = max(1e-3, math.hypot(tx, ty))
            nrms.append((-ty / tl, tx / tl))

        def _band(i0: int, i1: int, fill_col: Tuple[float, float, float]) -> None:
            ctx.new_path()
            for idx in range(i0, i1 + 1):
                u = idx / steps
                w = lerp(w_start, w_end, u) * 0.5
                ctx.line_to(pts[idx][0] + nrms[idx][0] * w, pts[idx][1] + nrms[idx][1] * w)
            for idx in range(i1, i0 - 1, -1):
                u = idx / steps
                w = lerp(w_start, w_end, u) * 0.5
                ctx.line_to(pts[idx][0] - nrms[idx][0] * w, pts[idx][1] - nrms[idx][1] * w)
            ctx.close_path()
            ctx.set_source_rgb(*fill_col)
            ctx.fill()

        # Main red tail body
        _band(0, steps, base_col)

        # Crisp knitted white + gold stripes (fade smoothly into silhouette)
        if sil_u < 0.85:
            _band(4, 6, stripe_col)
            _band(10, 12, stripe_col)
            _band(14, 15, gold_col)

        # Fringe tassels at the end of the tail
        tip_x, tip_y = pts[-1]
        nx_e, ny_e = nrms[-1]
        # Tangent direction out the tail tip
        tx_e = pts[-1][0] - pts[-2][0]
        ty_e = pts[-1][1] - pts[-2][1]
        tlen = max(1e-3, math.hypot(tx_e, ty_e))
        tx_e /= tlen
        ty_e /= tlen
        tassel_col = stripe_col if sil_u < 0.5 else base_col
        ctx.set_source_rgb(*tassel_col)
        ctx.set_line_width(1.9 * scale)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for off in (-0.34, 0.0, 0.34):
            sx0 = tip_x + nx_e * (w_end * off)
            sy0 = tip_y + ny_e * (w_end * off)
            ctx.move_to(sx0, sy0)
            ctx.line_to(sx0 + tx_e * 6.5 * scale, sy0 + ty_e * 6.5 * scale)
            ctx.stroke()

    # Back tail (slightly lower, darker red for 2.5D depth)
    b_p0 = (-3.0 * scale, 1.5 * scale)
    b_len = lerp(23.0, 35.0, clamp(abs(drag) * 0.65)) * scale
    b_ctrl = (
        (-13.0 - 12.0 * drag * drape) * scale,
        (17.0 - 9.0 * drag * drape) * scale + wave2 * 0.55,
    )
    b_p1 = (
        (-19.0 - b_len * 0.68 * max(0.25, drag) * drape) * scale,
        (33.0 - 14.0 * clamp(drag) * drape) * scale + wave2,
    )
    _draw_tail(b_p0, b_ctrl, b_p1, 9.2 * scale, 10.6 * scale, col_red_dark, col_white, col_gold)

    # Front trailing tail (slightly higher/brighter)
    f_p0 = (-1.5 * scale, 0.5 * scale)
    f_len = lerp(28.0, 42.0, clamp(abs(drag) * 0.7)) * scale
    f_ctrl = (
        (-16.0 - 15.0 * drag * drape) * scale,
        (12.0 - 8.0 * drag * drape) * scale + wave1 * 0.5,
    )
    f_p1 = (
        (-24.0 - f_len * 0.74 * max(0.22, drag) * drape) * scale,
        (24.0 - 12.0 * clamp(drag) * drape) * scale + wave1,
    )
    _draw_tail(f_p0, f_ctrl, f_p1, 10.2 * scale, 11.6 * scale, col_red, col_white, col_gold)

    ctx.restore()


def draw_christmas_scarf_collar(
    ctx: cairo.Context,
    neck_x: float,
    neck_y: float,
    torso_angle: float,
    facing: float,
    scale: float,
    col_red: Tuple[float, float, float],
    col_red_dark: Tuple[float, float, float],
    col_white: Tuple[float, float, float],
    col_gold: Tuple[float, float, float],
    sil_u: float,
) -> None:
    """Draws the snug ribbed knitted collar wrap right around the neck base."""
    ctx.save()
    ctx.translate(neck_x, neck_y)
    ctx.rotate(torso_angle)
    ctx.scale(facing, 1.0)

    cw = 13.8 * scale
    ch = 6.2 * scale

    # Soft shadow beneath collar on shoulders
    ctx.set_source_rgba(0.0, 0.0, 0.0, 0.28 * (1.0 - sil_u * 0.5))
    ctx.save()
    ctx.translate(0, 3.8 * scale)
    ctx.scale(1.0, 0.48)
    ctx.arc(0, 0, cw * 0.96, 0, 2 * math.pi)
    ctx.fill()
    ctx.restore()

    # Rounded collar pill
    def _collar_path() -> None:
        r = ch * 0.88
        x0, y0 = -cw, -ch
        w, h = cw * 2.0, ch * 2.0
        ctx.new_path()
        ctx.arc(x0 + w - r, y0 + r, r, -math.pi * 0.5, 0)
        ctx.arc(x0 + w - r, y0 + h - r, r, 0, math.pi * 0.5)
        ctx.arc(x0 + r, y0 + h - r, r, math.pi * 0.5, math.pi)
        ctx.arc(x0 + r, y0 + r, r, math.pi, math.pi * 1.5)
        ctx.close_path()

    # Clip stripes to collar shape
    ctx.save()
    _collar_path()
    ctx.clip()

    # Subtle curved gradient across knit collar
    cg = cairo.LinearGradient(-cw, -ch, cw, ch)
    cg.add_color_stop_rgb(0.0, *col_red_dark)
    cg.add_color_stop_rgb(0.55, *col_red)
    cg.add_color_stop_rgb(1.0, *col_red)
    ctx.set_source(cg)
    ctx.rectangle(-cw - 2, -ch - 2, cw * 2 + 4, ch * 2 + 4)
    ctx.fill()

    if sil_u < 0.85:
        # Diagonal candy-cane knit stripes for instant Christmas scarf readability
        for sx_off in (-8.5, 1.5, 10.5):
            ctx.new_path()
            ctx.move_to((sx_off - 2.2) * scale, -ch - 1)
            ctx.line_to((sx_off + 2.0) * scale, -ch - 1)
            ctx.line_to((sx_off - 1.5) * scale, ch + 1)
            ctx.line_to((sx_off - 5.7) * scale, ch + 1)
            ctx.close_path()
            ctx.set_source_rgb(*col_white)
            ctx.fill()

        # Subtle horizontal gold thread stitch near bottom edge
        ctx.set_source_rgba(col_gold[0], col_gold[1], col_gold[2], 0.90)
        ctx.set_line_width(1.5 * scale)
        ctx.move_to(-cw, ch - 2.0 * scale)
        ctx.line_to(cw, ch - 2.0 * scale)
        ctx.stroke()

    ctx.restore()

    # Faint warm gold rim highlight when backlit as silhouette in the golden doorway
    if sil_u > 0.25:
        ctx.save()
        _collar_path()
        ctx.set_source_rgba(GOLD_BRIGHT[0], GOLD_BRIGHT[1], GOLD_BRIGHT[2], 0.35 * sil_u)
        ctx.set_line_width(1.4 * scale)
        ctx.stroke()
        ctx.restore()

    ctx.restore()


def draw_santa_hat(
    ctx: cairo.Context,
    head_cx: float,
    head_cy: float,
    head_r: float,
    h_angle: float,
    facing: float,
    t: float,
    vx: float,
    col_red: Tuple[float, float, float],
    col_red_hi: Tuple[float, float, float],
    col_red_sh: Tuple[float, float, float],
    col_fur: Tuple[float, float, float],
    col_fur_sh: Tuple[float, float, float],
    sil_u: float,
) -> None:
    """Draws the iconic plush red Santa hat / Christmas head warmer on the figure's head."""
    ctx.save()
    ctx.translate(head_cx, head_cy)
    ctx.rotate(h_angle)
    ctx.scale(facing, 1.0)

    # Local space: head circle centered at (0,0) with radius head_r; +x forward, -y up.
    forward_speed = vx * facing
    drag = clamp(forward_speed / 235.0, -0.20, 1.00)
    sway = math.sin(t * 4.6) * (1.5 + abs(drag) * 2.2) * (head_r / 17.0)

    # Subtle jaunty tilt backward over the cranium
    ctx.rotate(-0.11)

    r = head_r
    brim_y = -r * 0.58
    brim_left = -r * 1.12
    brim_right = r * 1.10

    # Hanging pom-pom tip coordinate behind the head (never crosses crown)
    tip_x = -r * (1.56 + 0.34 * drag)
    tip_y = -r * (0.98 - 0.14 * drag) + sway

    # Contact shadow onto the white forehead right underneath the fur cuff
    if sil_u < 0.72:
        ctx.set_source_rgba(0.12, 0.14, 0.13, 0.32 * (1.0 - sil_u))
        ctx.save()
        ctx.translate(0.0, brim_y + r * 0.27)
        ctx.scale(1.0, 0.30)
        ctx.arc(0.0, 0.0, r * 0.96, 0, 2 * math.pi)
        ctx.fill()
        ctx.restore()

    # 1a. Floppy drooping tail of the Santa hat (drawn behind main crown dome)
    ctx.new_path()
    ctx.move_to(-r * 0.22, -r * 2.02)
    ctx.curve_to(
        -r * 0.98, -r * 1.98,
        -r * 1.42, -r * 1.56,
        tip_x, tip_y,
    )
    ctx.curve_to(
        -r * 1.24, -r * 1.08,
        -r * 0.88, -r * 1.12,
        -r * 0.55, -r * 1.18,
    )
    ctx.close_path()
    tail_grad = cairo.LinearGradient(-r * 0.3, -r * 2.0, tip_x, tip_y)
    tail_grad.add_color_stop_rgb(0.0, *col_red)
    tail_grad.add_color_stop_rgb(1.0, *col_red_sh)
    ctx.set_source(tail_grad)
    ctx.fill()

    # 1b. Main plush red conical dome (strictly convex / non-self-intersecting!)
    ctx.new_path()
    ctx.move_to(brim_right - r * 0.10, brim_y + r * 0.04)
    ctx.curve_to(
        r * 0.88, -r * 1.38,
        r * 0.28, -r * 2.12,
        -r * 0.28, -r * 2.05,
    )
    ctx.curve_to(
        -r * 0.86, -r * 1.96,
        -r * 1.06, -r * 1.28,
        brim_left + r * 0.12, brim_y + r * 0.04,
    )
    ctx.close_path()

    hat_grad = cairo.LinearGradient(r * 0.65, -r * 1.75, -r * 1.0, -r * 0.65)
    hat_grad.add_color_stop_rgb(0.0, *col_red_hi)
    hat_grad.add_color_stop_rgb(0.55, *col_red)
    hat_grad.add_color_stop_rgb(1.0, *col_red_sh)
    ctx.set_source(hat_grad)
    ctx.fill()

    # Subtle velvet highlight crease along upper dome
    if sil_u < 0.7:
        ctx.new_path()
        ctx.move_to(r * 0.55, brim_y - r * 0.38)
        ctx.curve_to(r * 0.38, -r * 1.42, -r * 0.02, -r * 1.84, -r * 0.42, -r * 1.82)
        ctx.set_source_rgba(1.0, 0.72, 0.72, 0.26 * (1.0 - sil_u))
        ctx.set_line_width(r * 0.12)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()

    # Golden rim edge when backlit as silhouette inside the blazing golden doorway
    if sil_u > 0.25:
        ctx.new_path()
        ctx.move_to(brim_right - r * 0.10, brim_y + r * 0.04)
        ctx.curve_to(
            r * 0.88, -r * 1.38,
            r * 0.28, -r * 2.12,
            -r * 0.28, -r * 2.05,
        )
        ctx.curve_to(
            -r * 0.98, -r * 1.98,
            -r * 1.42, -r * 1.56,
            tip_x, tip_y,
        )
        ctx.set_source_rgba(GOLD_BRIGHT[0], GOLD_BRIGHT[1], GOLD_BRIGHT[2], 0.48 * sil_u)
        ctx.set_line_width(1.6)
        ctx.stroke()

    # 2. Fluffy Snow-White Scalloped Fur Brim Cuff (clear darker shadow lip to separate from head!)
    puffs = 7
    ctx.set_source_rgb(*col_fur_sh)
    for i in range(puffs):
        u = i / (puffs - 1)
        px = lerp(brim_left + r * 0.16, brim_right - r * 0.16, u)
        arch = math.sin(u * math.pi) * (-r * 0.12)
        pr = r * (0.28 + 0.04 * math.sin(u * math.pi))
        ctx.arc(px, brim_y + arch + r * 0.11, pr, 0, 2 * math.pi)
        ctx.fill()
    ctx.set_source_rgb(*col_fur)
    for i in range(puffs):
        u = i / (puffs - 1)
        px = lerp(brim_left + r * 0.16, brim_right - r * 0.16, u)
        arch = math.sin(u * math.pi) * (-r * 0.14)
        pr = r * (0.25 + 0.04 * math.sin(u * math.pi))
        ctx.arc(px, brim_y + arch, pr, 0, 2 * math.pi)
        ctx.fill()

    # 3. Fluffy White Pom-Pom at drooping tip
    pom_r = r * 0.36
    ctx.set_source_rgb(*col_fur_sh)
    ctx.arc(tip_x - 0.8, tip_y + 1.3, pom_r, 0, 2 * math.pi)
    ctx.fill()
    ctx.set_source_rgb(*col_fur)
    ctx.arc(tip_x, tip_y, pom_r * 0.93, 0, 2 * math.pi)
    ctx.fill()
    if sil_u > 0.25:
        ctx.set_source_rgba(GOLD_BRIGHT[0], GOLD_BRIGHT[1], GOLD_BRIGHT[2], 0.50 * sil_u)
        ctx.set_line_width(1.4)
        ctx.arc(tip_x, tip_y, pom_r, 0, 2 * math.pi)
        ctx.stroke()

    ctx.restore()


# ---------------------------------------------------------------------------
# STICK FIGURE RENDERER (IDENTICAL IK & V-TORSO + SANTA HAT & SCARF)
# ---------------------------------------------------------------------------
def draw_tapered_limb(
    ctx: cairo.Context,
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    w0: float,
    w1: float,
    color: Tuple[float, float, float],
    alpha: float = 1.0,
) -> None:
    dx = p1[0] - p0[0]
    dy = p1[1] - p0[1]
    length = math.hypot(dx, dy)
    if length < 1e-3:
        return
    nx = -dy / length
    ny = dx / length

    ctx.new_path()
    ctx.move_to(p0[0] + nx * w0 * 0.5, p0[1] + ny * w0 * 0.5)
    ctx.line_to(p1[0] + nx * w1 * 0.5, p1[1] + ny * w1 * 0.5)
    ctx.line_to(p1[0] - nx * w1 * 0.5, p1[1] - ny * w1 * 0.5)
    ctx.line_to(p0[0] - nx * w0 * 0.5, p0[1] - ny * w0 * 0.5)
    ctx.close_path()
    ctx.set_source_rgba(color[0], color[1], color[2], alpha)
    ctx.fill()

    ctx.arc(p0[0], p0[1], w0 * 0.5, 0, 2 * math.pi)
    ctx.fill()
    ctx.arc(p1[0], p1[1], w1 * 0.5, 0, 2 * math.pi)
    ctx.fill()


def draw_stick_figure(
    ctx: cairo.Context,
    hip: Tuple[float, float],
    torso_angle: float,
    head_tilt: float,
    facing: float,
    l_foot: Tuple[float, float],
    r_foot: Tuple[float, float],
    l_hand: Tuple[float, float],
    r_hand: Tuple[float, float],
    color: Tuple[float, float, float] = WHITE_FIG,
    glow_color: Optional[Tuple[float, float, float]] = None,
    glow_strength: float = 0.0,
    breath: float = 0.0,
    scale: float = 1.0,
    t: float = 0.0,
    vx: float = 0.0,
    quit_u: float = 0.0,
    sil_u: float = 0.0,
    sit_factor: float = 0.0,
) -> None:
    torso_len = 56.0 * scale
    neck_len = 11.0 * scale
    head_r = 16.5 * scale
    thigh_l = 44.0 * scale
    shin_l = 44.0 * scale
    upper_arm_l = 35.0 * scale
    forearm_l = 33.0 * scale

    hx, hy = hip
    hy += breath * 1.6 * scale

    sx = hx + math.sin(torso_angle) * torso_len
    sy = hy - math.cos(torso_angle) * torso_len

    h_angle = torso_angle + head_tilt * facing
    nx = sx + math.sin(h_angle) * (neck_len + head_r * 0.85)
    ny = sy - math.cos(h_angle) * (neck_len + head_r * 0.85)

    # Neck collar anchor right above shoulders
    neck_cx = sx + math.sin(torso_angle) * (neck_len * 0.55)
    neck_cy = sy - math.cos(torso_angle) * (neck_len * 0.55)

    # State-synced Christmas accessory colors
    h_red = lerp_rgb(lerp_rgb(HAT_RED, QUIT_HAT_RED, quit_u), SIL_DARK, sil_u)
    h_red_hi = lerp_rgb(lerp_rgb(HAT_RED_HI, QUIT_HAT_RED, quit_u), (0.10, 0.14, 0.11), sil_u)
    h_red_sh = lerp_rgb(lerp_rgb(HAT_RED_SH, (0.26, 0.20, 0.21), quit_u), (0.03, 0.05, 0.04), sil_u)
    f_white = lerp_rgb(lerp_rgb(FUR_WHITE, QUIT_FUR, quit_u), (0.12, 0.14, 0.12), sil_u)
    f_shadow = lerp_rgb(lerp_rgb(FUR_SHADOW, (0.37, 0.41, 0.40), quit_u), (0.06, 0.08, 0.07), sil_u)
    s_red = lerp_rgb(lerp_rgb(SCARF_RED, QUIT_HAT_RED, quit_u), SIL_DARK, sil_u)
    s_red_d = lerp_rgb(lerp_rgb(SCARF_RED_DARK, (0.25, 0.19, 0.20), quit_u), (0.03, 0.05, 0.04), sil_u)
    s_white = lerp_rgb(lerp_rgb(SCARF_WHITE, QUIT_FUR, quit_u), (0.12, 0.14, 0.12), sil_u)
    s_gold = lerp_rgb(lerp_rgb(SCARF_GOLD, (0.47, 0.46, 0.39), quit_u), (0.28, 0.23, 0.12), sil_u)

    sh_front = (sx + facing * 4.0 * scale, sy + 2.0 * scale)
    sh_back = (sx - facing * 4.0 * scale, sy + 2.0 * scale)
    hip_front = (hx + facing * 2.5 * scale, hy)
    hip_back = (hx - facing * 2.5 * scale, hy)

    knee_dir = -facing
    elbow_dir = facing

    l_knee, l_ankle = solve_2bone_ik(hip_back, l_foot, thigh_l, shin_l, bend_dir=knee_dir)
    r_knee, r_ankle = solve_2bone_ik(hip_front, r_foot, thigh_l, shin_l, bend_dir=knee_dir)
    l_elbow, l_wrist = solve_2bone_ik(sh_back, l_hand, upper_arm_l, forearm_l, bend_dir=elbow_dir)
    r_elbow, r_wrist = solve_2bone_ik(sh_front, r_hand, upper_arm_l, forearm_l, bend_dir=elbow_dir)

    if glow_color is not None and glow_strength > 0.01:
        pat = cairo.RadialGradient(sx, (sy + hy) * 0.5, 8 * scale, sx, (sy + hy) * 0.5, 95 * scale)
        pat.add_color_stop_rgba(0.0, glow_color[0], glow_color[1], glow_color[2], 0.42 * glow_strength)
        pat.add_color_stop_rgba(0.5, glow_color[0], glow_color[1], glow_color[2], 0.14 * glow_strength)
        pat.add_color_stop_rgba(1.0, glow_color[0], glow_color[1], glow_color[2], 0.0)
        ctx.set_source(pat)
        ctx.arc(sx, (sy + hy) * 0.5, 95 * scale, 0, 2 * math.pi)
        ctx.fill()

    back_col = (color[0] * 0.80, color[1] * 0.80, color[2] * 0.84)

    # 1. Back leg & back arm
    draw_tapered_limb(ctx, hip_back, l_knee, 11.5 * scale, 8.8 * scale, back_col)
    draw_tapered_limb(ctx, l_knee, l_ankle, 8.8 * scale, 6.2 * scale, back_col)
    draw_tapered_limb(ctx, sh_back, l_elbow, 9.5 * scale, 7.5 * scale, back_col)
    draw_tapered_limb(ctx, l_elbow, l_wrist, 7.5 * scale, 5.8 * scale, back_col)

    # 1b. Trailing knitted scarf tails behind torso & shoulders
    draw_christmas_scarf_tails(
        ctx, neck_cx, neck_cy, torso_angle, facing, scale, t, vx, sit_factor,
        s_red, s_red_d, s_white, s_gold, sil_u,
    )

    # 2. Athletic V-shaped torso
    dx = sx - hx
    dy = sy - hy
    tlen = max(1e-3, math.hypot(dx, dy))
    px = -dy / tlen
    py = dx / tlen
    w_shoulder = 14.5 * scale
    w_waist = 8.2 * scale

    ctx.new_path()
    ctx.move_to(sx + px * w_shoulder, sy + py * w_shoulder)
    ctx.line_to(hx + px * w_waist, hy + py * w_waist)
    ctx.line_to(hx - px * w_waist, hy - py * w_waist)
    ctx.line_to(sx - px * w_shoulder, sy - py * w_shoulder)
    ctx.close_path()
    ctx.set_source_rgb(*color)
    ctx.fill()

    ctx.arc(sx, sy, w_shoulder * 0.65, 0, 2 * math.pi)
    ctx.fill()
    ctx.arc(hx, hy, w_waist * 0.92, 0, 2 * math.pi)
    ctx.fill()

    # Neck
    draw_tapered_limb(ctx, (sx, sy), (nx, ny), 7.5 * scale, 6.5 * scale, color)

    # 2b. Snug knitted scarf collar wrapping the neck
    draw_christmas_scarf_collar(
        ctx, neck_cx, neck_cy, torso_angle, facing, scale,
        s_red, s_red_d, s_white, s_gold, sil_u,
    )

    # Head with subtle directional shading
    head_grad = cairo.RadialGradient(
        nx - facing * head_r * 0.25, ny - head_r * 0.3, head_r * 0.15,
        nx, ny, head_r * 1.15
    )
    head_grad.add_color_stop_rgb(0.0, min(1.0, color[0] * 1.04), min(1.0, color[1] * 1.04), min(1.0, color[2] * 1.04))
    head_grad.add_color_stop_rgb(0.75, color[0], color[1], color[2])
    head_grad.add_color_stop_rgb(1.0, color[0] * 0.78, color[1] * 0.78, color[2] * 0.82)
    ctx.set_source(head_grad)
    ctx.arc(nx, ny, head_r, 0, 2 * math.pi)
    ctx.fill()

    # 2c. Plush Santa hat (Christmas head warmer) seated snugly on the head
    draw_santa_hat(
        ctx, nx, ny, head_r, h_angle, facing, t, vx,
        h_red, h_red_hi, h_red_sh, f_white, f_shadow, sil_u,
    )

    # 3. Front leg & front arm
    draw_tapered_limb(ctx, hip_front, r_knee, 11.8 * scale, 9.0 * scale, color)
    draw_tapered_limb(ctx, r_knee, r_ankle, 9.0 * scale, 6.4 * scale, color)
    draw_tapered_limb(ctx, sh_front, r_elbow, 9.8 * scale, 7.8 * scale, color)
    draw_tapered_limb(ctx, r_elbow, r_wrist, 7.8 * scale, 6.0 * scale, color)


# ---------------------------------------------------------------------------
# PROCEDURAL WALK / RUN / POSE GENERATORS (IDENTICAL TO ORIGINAL)
# ---------------------------------------------------------------------------
def walk_pose(
    x: float,
    floor_y: float,
    phase: float,
    facing: float = 1.0,
    stride: float = 34.0,
    lift: float = 14.0,
    lean: float = 0.08,
    arm_swing: float = 28.0,
) -> Dict:
    s = math.sin(phase)
    c = math.cos(phase)
    bob = abs(s) * 4.5
    hip = (x, floor_y - 89.5 - bob)

    f1x = x + facing * (-c * stride)
    f1y = floor_y - max(0.0, math.sin(phase) * lift)
    f2x = x + facing * (c * stride)
    f2y = floor_y - max(0.0, math.sin(phase + math.pi) * lift)

    h1x = x + facing * (c * arm_swing + 8.0)
    h1y = hip[1] + 10.0 - abs(c) * 6.0
    h2x = x + facing * (-c * arm_swing + 8.0)
    h2y = hip[1] + 10.0 - abs(c) * 6.0

    return {
        "hip": hip,
        "torso_angle": facing * lean,
        "head_tilt": 0.04,
        "facing": facing,
        "l_foot": (f1x, f1y),
        "r_foot": (f2x, f2y),
        "l_hand": (h1x, h1y),
        "r_hand": (h2x, h2y),
    }


def blend_pose(p1: Dict, p2: Dict, t: float) -> Dict:
    t = clamp(t)

    def bl_pt(a, b):
        return (lerp(a[0], b[0], t), lerp(a[1], b[1], t))

    return {
        "hip": bl_pt(p1["hip"], p2["hip"]),
        "torso_angle": lerp(p1["torso_angle"], p2["torso_angle"], t),
        "head_tilt": lerp(p1["head_tilt"], p2["head_tilt"], t),
        "facing": p2["facing"] if t >= 0.5 else p1["facing"],
        "l_foot": bl_pt(p1["l_foot"], p2["l_foot"]),
        "r_foot": bl_pt(p1["r_foot"], p2["r_foot"]),
        "l_hand": bl_pt(p1["l_hand"], p2["l_hand"]),
        "r_hand": bl_pt(p1["r_hand"], p2["r_hand"]),
    }


def idle_pose(x: float, floor_y: float, facing: float = 1.0, head_tilt: float = 0.0) -> Dict:
    hip = (x, floor_y - 91.5)
    return {
        "hip": hip,
        "torso_angle": facing * 0.03,
        "head_tilt": head_tilt,
        "facing": facing,
        "l_foot": (x - facing * 13.0, floor_y),
        "r_foot": (x + facing * 15.0, floor_y),
        "l_hand": (x - facing * 14.0, floor_y - 80.0),
        "r_hand": (x + facing * 18.0, floor_y - 80.0),
    }


# ---------------------------------------------------------------------------
# CHARACTER CHOREOGRAPHY PER LANE (100% IDENTICAL TO ORIGINAL)
# ---------------------------------------------------------------------------
def get_complaint_state(t: float, lane_y: float) -> Dict:
    floor_y = lane_y + FLOOR_OFFSET
    color = WHITE_FIG
    attempts = 0
    door_pct = 0
    status = ""
    bubble = None
    spotlight = 1.0
    quit_u = 0.0
    sit_factor = 0.0

    if t < 4.0:
        pose = idle_pose(480.0, floor_y, facing=1.0, head_tilt=0.05 * math.sin(t * 1.4))
    elif t < 6.0:
        u = ease_in_out_sine(seg_t(t, 4.0, 6.0))
        x = lerp(480.0, 792.0, u)
        pose = walk_pose(x, floor_y, phase=(t - 4.0) * 5.2, facing=1.0, stride=26.0, lift=11.0, lean=0.06)
    elif t < 8.4:
        x = 792.0
        pose = idle_pose(x, floor_y, facing=1.0, head_tilt=0.05)
        pose["l_foot"] = (x - 16.0, floor_y)
        pose["r_foot"] = (x + 14.0, floor_y)
        knock1 = math.sin(clamp((t - 6.2) / 0.55) * math.pi) if 6.2 <= t <= 6.75 else 0.0
        knock2 = math.sin(clamp((t - 7.0) / 0.55) * math.pi) if 7.0 <= t <= 7.55 else 0.0
        k = max(knock1, knock2)
        attempts = 0 if t < 6.45 else (1 if t < 7.25 else 2)
        pose["r_hand"] = (lerp(x + 28.0, DOOR_X - 4.0, k), lerp(floor_y - 115.0, floor_y - 128.0, k))
        pose["l_hand"] = (x - 10.0, floor_y - 76.0)
        pose["torso_angle"] = 0.06 + 0.08 * k
        if 7.6 <= t <= 9.8:
            bubble = ("NOT ", "FAIR.", RED_GLOW)
    elif t < 10.2:
        u = ease_in_out_sine(seg_t(t, 8.4, 10.2))
        x = lerp(792.0, 500.0, u)
        pose = walk_pose(x, floor_y, phase=(t - 8.4) * 4.5, facing=-1.0, stride=22.0, lift=8.0, lean=0.14)
        attempts = 2
        if t <= 9.8:
            bubble = ("NOT ", "FAIR.", RED_GLOW)
    elif t < 11.4:
        u = smoothstep(seg_t(t, 10.2, 11.4))
        p_stand = idle_pose(500.0, floor_y, facing=1.0, head_tilt=0.22)
        p_sit = {
            "hip": (495.0, floor_y - 10.0),
            "torso_angle": 0.14,
            "head_tilt": 0.45,
            "facing": 1.0,
            "l_foot": (542.0, floor_y),
            "r_foot": (556.0, floor_y),
            "l_hand": (532.0, floor_y - 34.0),
            "r_hand": (544.0, floor_y - 34.0),
        }
        pose = blend_pose(p_stand, p_sit, u)
        color = lerp_rgb(WHITE_FIG, GREY_QUIT, u)
        spotlight = lerp(1.0, 0.35, u)
        attempts = 2
        quit_u = u
        sit_factor = u
    else:
        look_up = smoothstep(seg_t(t, 31.5, 33.0)) * 0.25
        pose = {
            "hip": (495.0, floor_y - 10.0),
            "torso_angle": 0.14 - look_up * 0.15,
            "head_tilt": 0.45 - look_up * 1.0,
            "facing": 1.0,
            "l_foot": (542.0, floor_y),
            "r_foot": (556.0, floor_y),
            "l_hand": (532.0, floor_y - 34.0),
            "r_hand": (544.0, floor_y - 34.0),
        }
        color = GREY_QUIT
        spotlight = 0.35
        attempts = 2
        status = "QUIT"
        quit_u = 1.0
        sit_factor = 1.0

    return {
        "pose": pose,
        "color": color,
        "glow_color": None,
        "glow_strength": 0.0,
        "attempts": attempts,
        "door_pct": door_pct,
        "status": status,
        "bubble": bubble,
        "spotlight": spotlight,
        "impacts": [],
        "door_open": 0.0,
        "lever_angle": 0.62,
        "lever_glow": 0.0,
        "breath": math.sin(t * 2.2),
        "quit_u": quit_u,
        "sil_u": 0.0,
        "sit_factor": sit_factor,
    }


def get_anger_state(t: float, lane_y: float) -> Dict:
    floor_y = lane_y + FLOOR_OFFSET
    color = WHITE_FIG
    glow_color = RED_GLOW
    glow_strength = 0.0
    attempts = 0
    door_pct = 0
    status = ""
    bubble = None
    impacts = []
    breath = math.sin(t * 2.5)
    quit_u = 0.0

    punch_times = [5.8, 6.7, 7.6, 8.6, 9.6]
    ram_times = [12.4, 14.3, 16.5]
    late_punch = 20.6

    for pt in punch_times:
        if pt <= t <= pt + 0.45:
            impacts.append((DOOR_X, floor_y - 122.0, 0.55, (t - pt) / 0.45))
    for rt in ram_times:
        if rt <= t <= rt + 0.65:
            impacts.append((DOOR_X, floor_y - 115.0, 1.0, (t - rt) / 0.65))
    if late_punch <= t <= late_punch + 0.45:
        impacts.append((DOOR_X, floor_y - 115.0, 0.35, (t - late_punch) / 0.45))

    for i, pt in enumerate(punch_times):
        if t >= pt:
            attempts = i + 1
            door_pct = min(6, (i + 1) + 1)
    if t >= 12.4:
        attempts = 8
        door_pct = 10
    if t >= 14.3:
        attempts = 11
        door_pct = 13
    if t >= 16.5:
        attempts = 14
        door_pct = 14
        status = "JAMMED"
    if t >= late_punch:
        attempts = 15

    if t < 4.0:
        pose = idle_pose(480.0, floor_y, facing=1.0, head_tilt=-0.04)
    elif t < 5.4:
        u = ease_in_out_sine(seg_t(t, 4.0, 5.4))
        x = lerp(480.0, 785.0, u)
        pose = walk_pose(x, floor_y, phase=(t - 4.0) * 7.8, facing=1.0, stride=34.0, lift=15.0, lean=0.18)
        glow_strength = 0.20 * u
    elif t < 10.6:
        x = 785.0
        glow_strength = lerp(0.20, 0.55, seg_t(t, 5.4, 10.6))
        ext = 0.0
        for pt in punch_times:
            if pt - 0.32 <= t < pt:
                ext = -0.5 * ease_in_cubic((t - (pt - 0.32)) / 0.32)
            elif pt <= t <= pt + 0.25:
                ext = 1.0 - ease_out_cubic((t - pt) / 0.25)
        pose = {
            "hip": (x + ext * 16.0, floor_y - 80.0),
            "torso_angle": 0.16 + ext * 0.22,
            "head_tilt": -0.05,
            "facing": 1.0,
            "l_foot": (x - 24.0, floor_y),
            "r_foot": (x + 22.0, floor_y),
            "l_hand": (x + 12.0 - ext * 14.0, floor_y - 110.0),
            "r_hand": (clamp(x + 36.0 + ext * 44.0, x + 5.0, DOOR_X - 2.0), floor_y - 122.0),
        }
    elif t < 17.5:
        glow_strength = 0.95
        if 14.0 <= t <= 16.2:
            bubble = ("BREAK ", "NOW!", RED_GLOW)

        if t < 11.4:
            u = ease_in_out_sine(seg_t(t, 10.6, 11.4))
            x = lerp(785.0, 610.0, u)
            pose = walk_pose(x, floor_y, phase=(t - 10.6) * 8.5, facing=1.0, stride=30.0, lift=13.0, lean=0.22)
        elif t < 12.4:
            u = ease_in_cubic(seg_t(t, 11.4, 12.4))
            x = lerp(610.0, 830.0, u)
            pose = walk_pose(x, floor_y, phase=(t - 11.4) * 14.0, facing=1.0, stride=42.0, lift=18.0, lean=0.42)
            pose["r_hand"] = (min(DOOR_X - 2.0, x + 32.0), floor_y - 120.0)
        elif t < 13.3:
            u = ease_out_cubic(seg_t(t, 12.4, 13.3))
            x = lerp(830.0, 630.0, u)
            pose = walk_pose(x, floor_y, phase=(t - 12.4) * 7.0, facing=1.0, stride=26.0, lift=10.0, lean=-0.12 + 0.32 * u)
        elif t < 14.3:
            u = ease_in_cubic(seg_t(t, 13.3, 14.3))
            x = lerp(630.0, 832.0, u)
            pose = walk_pose(x, floor_y, phase=(t - 13.3) * 15.0, facing=1.0, stride=44.0, lift=19.0, lean=0.45)
            pose["r_hand"] = (min(DOOR_X - 2.0, x + 32.0), floor_y - 120.0)
        elif t < 15.4:
            u = ease_out_cubic(seg_t(t, 14.3, 15.4))
            x = lerp(832.0, 600.0, u)
            pose = walk_pose(x, floor_y, phase=(t - 14.3) * 7.5, facing=1.0, stride=28.0, lift=10.0, lean=-0.10 + 0.38 * u)
        elif t < 16.5:
            u = ease_in_cubic(seg_t(t, 15.4, 16.5))
            x = lerp(600.0, 834.0, u)
            pose = walk_pose(x, floor_y, phase=(t - 15.4) * 16.5, facing=1.0, stride=46.0, lift=20.0, lean=0.48)
            pose["r_hand"] = (min(DOOR_X - 2.0, x + 32.0), floor_y - 120.0)
        else:
            u = ease_out_cubic(seg_t(t, 16.5, 17.5))
            x = lerp(834.0, 715.0, u)
            pose = {
                "hip": (x, lerp(floor_y - 82.0, floor_y - 46.0, u)),
                "torso_angle": lerp(-0.18, 0.36, u),
                "head_tilt": lerp(-0.15, 0.35, u),
                "facing": 1.0,
                "l_foot": (x - 24.0, floor_y),
                "r_foot": (x + 26.0, floor_y),
                "l_hand": (x - 8.0, lerp(floor_y - 90.0, floor_y - 36.0, u)),
                "r_hand": (x + 28.0, lerp(floor_y - 105.0, floor_y - 48.0, u)),
            }
            breath = math.sin(t * 7.0) * 1.8
    elif t < 22.0:
        glow_strength = lerp(0.80, 0.25, seg_t(t, 17.5, 22.0))
        breath = math.sin(t * 6.0) * 1.6
        if t < 19.8:
            u = smoothstep(seg_t(t, 17.5, 19.8))
            x = lerp(715.0, 775.0, u)
            pose = {
                "hip": (x, lerp(floor_y - 46.0, floor_y - 78.0, u)),
                "torso_angle": lerp(0.36, 0.24, u),
                "head_tilt": 0.28,
                "facing": 1.0,
                "l_foot": (x - 22.0, floor_y),
                "r_foot": (x + 20.0, floor_y),
                "l_hand": (x - 6.0, lerp(floor_y - 36.0, floor_y - 70.0, u)),
                "r_hand": (x + 26.0, lerp(floor_y - 48.0, floor_y - 82.0, u)),
            }
        else:
            x = 775.0
            ext = 0.0
            if 20.3 <= t < 20.6:
                ext = -0.3 * ((t - 20.3) / 0.3)
            elif 20.6 <= t <= 21.0:
                ext = 0.85 * (1.0 - (t - 20.6) / 0.4)
            pose = {
                "hip": (x + ext * 10.0, floor_y - 78.0),
                "torso_angle": 0.24 + ext * 0.14,
                "head_tilt": 0.25,
                "facing": 1.0,
                "l_foot": (x - 22.0, floor_y),
                "r_foot": (x + 20.0, floor_y),
                "l_hand": (x - 4.0, floor_y - 72.0),
                "r_hand": (clamp(x + 30.0 + ext * 55.0, x + 10.0, DOOR_X - 4.0), floor_y - 115.0),
            }
    else:
        fade = smoothstep(seg_t(t, 29.0, 33.0))
        glow_strength = lerp(0.25, 0.0, seg_t(t, 22.0, 31.5))
        color = lerp_rgb(WHITE_FIG, (0.58, 0.64, 0.62), fade)
        quit_u = fade * 0.55
        breath = math.sin(t * 4.5) * (1.2 - 0.6 * fade)
        x = 775.0
        pose = {
            "hip": (x, floor_y - 78.0),
            "torso_angle": 0.28,
            "head_tilt": 0.35 - 0.25 * fade,
            "facing": 1.0,
            "l_foot": (x - 24.0, floor_y),
            "r_foot": (x + 18.0, floor_y),
            "l_hand": (x - 2.0, floor_y - 68.0),
            "r_hand": (DOOR_X - 4.0, floor_y - 118.0),
        }

    return {
        "pose": pose,
        "color": color,
        "glow_color": glow_color,
        "glow_strength": glow_strength,
        "attempts": attempts,
        "door_pct": door_pct,
        "status": status,
        "bubble": bubble,
        "spotlight": 1.0 - 0.35 * smoothstep(seg_t(t, 31.0, 34.0)),
        "impacts": impacts,
        "door_open": 0.0,
        "lever_angle": 0.62,
        "lever_glow": 0.0,
        "breath": breath,
        "quit_u": quit_u,
        "sil_u": 0.0,
        "sit_factor": 0.0,
    }


def get_observation_state(t: float, lane_y: float) -> Dict:
    floor_y = lane_y + FLOOR_OFFSET
    color = WHITE_FIG
    glow_color = GOLD
    glow_strength = 0.0
    attempts = 0
    door_pct = 0
    status = ""
    bubble = None
    lever_angle = 0.62
    lever_glow = 0.25 + 0.12 * math.sin(t * 2.4)
    door_open = 0.0
    breath = math.sin(t * 2.0)
    sil_u = 0.0

    def lever_tip(ang: float) -> Tuple[float, float]:
        pivot = (LEVER_X, lane_y + LEVER_Y_OFF)
        arm_len = 56.0
        return (pivot[0] + math.cos(ang) * arm_len, pivot[1] - math.sin(ang) * arm_len)

    if t < 4.0:
        pose = idle_pose(480.0, floor_y, facing=1.0, head_tilt=0.0)
    elif t < 5.8:
        u = ease_in_out_sine(seg_t(t, 4.0, 5.8))
        x = lerp(480.0, 785.0, u)
        pose = walk_pose(x, floor_y, phase=(t - 4.0) * 5.8, facing=1.0, stride=30.0, lift=12.0, lean=0.06)
    elif t < 8.0:
        x = 785.0
        touch = math.sin(clamp((t - 6.0) / 1.4) * math.pi) if 6.0 <= t <= 7.4 else 0.0
        attempts = 1 if t >= 6.4 else 0
        pose = idle_pose(x, floor_y, facing=1.0, head_tilt=-0.10 * touch)
        pose["r_hand"] = (lerp(x + 22.0, DOOR_X - 4.0, touch), lerp(floor_y - 82.0, floor_y - 122.0, touch))
        pose["torso_angle"] = 0.04 + 0.06 * touch
    elif t < 11.2:
        attempts = 1
        u = ease_in_out_sine(seg_t(t, 8.0, 11.2))
        x = lerp(785.0, 510.0, u)
        pose = walk_pose(x, floor_y, phase=(t - 8.0) * 5.0, facing=-1.0, stride=26.0, lift=10.0, lean=0.03)
        pose["head_tilt"] = -0.18 * math.sin(u * math.pi)
    elif t < 21.5:
        attempts = 1
        x = 510.0
        scan = -0.22 * math.sin(seg_t(t, 11.2, 20.0) * math.pi * 1.5)
        pose = idle_pose(x, floor_y, facing=-1.0, head_tilt=scan)
        pose["r_hand"] = (x - 16.0, floor_y - 134.0)
        pose["l_hand"] = (x + 10.0, floor_y - 98.0)
        lever_glow = lerp(0.30, 0.72, smoothstep(seg_t(t, 18.0, 21.5)))
    elif t < 24.8:
        attempts = 1
        u = ease_in_out_sine(seg_t(t, 21.5, 24.8))
        x = lerp(510.0, 212.0, u)
        pose = walk_pose(x, floor_y, phase=(t - 21.5) * 5.6, facing=-1.0, stride=28.0, lift=11.0, lean=0.05)
        lever_glow = lerp(0.72, 0.95, u)
    elif t < 26.5:
        attempts = 1
        x = 212.0
        lever_glow = 1.0
        if 25.0 <= t <= 27.2:
            bubble = ("FOUND ", "IT.", GOLD)
        reach = smoothstep(seg_t(t, 24.8, 26.2))
        tip = lever_tip(lever_angle)
        pose = idle_pose(x, floor_y, facing=-1.0, head_tilt=0.06)
        pose["l_foot"] = (x + 18.0, floor_y)
        pose["r_foot"] = (x - 20.0, floor_y)
        pose["r_hand"] = (lerp(x - 18.0, tip[0], reach), lerp(floor_y - 86.0, tip[1], reach))
        pose["l_hand"] = (lerp(x + 14.0, tip[0] + 6.0, reach), lerp(floor_y - 84.0, tip[1] + 5.0, reach))
        pose["torso_angle"] = -0.10 * reach
    elif t < 29.0:
        attempts = 2
        u = ease_in_out_sine(seg_t(t, 26.5, 28.8))
        lever_angle = lerp(0.62, -0.74, u)
        lever_glow = 1.0
        glow_strength = 0.55 * u
        tip = lever_tip(lever_angle)
        x = 214.0 + 18.0 * u
        pose = {
            "hip": (x, floor_y - 89.0 + 11.0 * u),
            "torso_angle": lerp(-0.10, 0.24, u),
            "head_tilt": 0.08,
            "facing": -1.0,
            "l_foot": (236.0, floor_y),
            "r_foot": (190.0, floor_y),
            "l_hand": (tip[0] + 5.0, tip[1] + 3.0),
            "r_hand": (tip[0], tip[1]),
        }
        if t <= 27.2:
            bubble = ("FOUND ", "IT.", GOLD)
    elif t < 30.2:
        attempts = 2
        lever_angle = -0.74
        lever_glow = 1.0
        glow_strength = 0.55
        u = smoothstep(seg_t(t, 29.0, 30.2))
        tip = lever_tip(lever_angle)
        p_pull = {
            "hip": (232.0, floor_y - 78.0),
            "torso_angle": 0.24,
            "head_tilt": 0.08,
            "facing": -1.0,
            "l_foot": (236.0, floor_y),
            "r_foot": (190.0, floor_y),
            "l_hand": (tip[0] + 5.0, tip[1] + 3.0),
            "r_hand": (tip[0], tip[1]),
        }
        p_turn = idle_pose(232.0, floor_y, facing=1.0, head_tilt=-0.04)
        pose = blend_pose(p_pull, p_turn, u)
        door_open = ease_out_cubic(seg_t(t, 29.5, 33.5))
        door_pct = int(round(door_open * 100))
    else:
        attempts = 2
        lever_angle = -0.74
        lever_glow = 1.0
        door_open = ease_out_cubic(seg_t(t, 29.5, 33.5))
        door_pct = int(round(door_open * 100))
        if door_pct >= 100:
            status = "ESCAPED"
        glow_strength = 0.70

        if t < 37.6:
            u = ease_in_out_sine(seg_t(t, 30.2, 37.6))
            x = lerp(232.0, 940.0, u)
            pose = walk_pose(x, floor_y, phase=(t - 30.2) * 5.8, facing=1.0, stride=32.0, lift=12.0, lean=0.04)
        else:
            x = 940.0
            pose = idle_pose(x, floor_y, facing=1.0, head_tilt=-0.05)
        sil_u = smoothstep(clamp((pose["hip"][0] - (DOOR_X - 35.0)) / 75.0))
        color = lerp_rgb(WHITE_FIG, SIL_DARK, sil_u)

    return {
        "pose": pose,
        "color": color,
        "glow_color": glow_color,
        "glow_strength": glow_strength,
        "attempts": attempts,
        "door_pct": door_pct,
        "status": status,
        "bubble": bubble,
        "spotlight": 1.0,
        "impacts": [],
        "door_open": door_open,
        "lever_angle": lever_angle,
        "lever_glow": lever_glow,
        "breath": breath,
        "quit_u": 0.0,
        "sil_u": sil_u,
        "sit_factor": 0.0,
    }


def compute_vx(state_fn, t: float, lane_y: float) -> float:
    """Finite-difference horizontal hip velocity for realistic scarf & hat sway."""
    dt = 0.05
    t0 = max(0.0, t - dt)
    t1 = min(DURATION, t + dt)
    if t1 <= t0 + 1e-4:
        return 0.0
    x0 = state_fn(t0, lane_y)["pose"]["hip"][0]
    x1 = state_fn(t1, lane_y)["pose"]["hip"][0]
    return (x1 - x0) / (t1 - t0)


# ---------------------------------------------------------------------------
# CAMERA SYSTEM (100% IDENTICAL TO ORIGINAL)
# ---------------------------------------------------------------------------
def get_camera(t: float) -> Tuple[float, float, float, float, float]:
    cx, cy = WIDTH * 0.5, HEIGHT * 0.5
    zoom = 1.0
    fx, fy = cx, cy

    if t < 4.0:
        u = ease_out_cubic(seg_t(t, 0.0, 4.0))
        zoom = lerp(0.94, 1.0, u)
    elif 10.8 <= t < 18.8:
        in_u = ease_in_out_sine(seg_t(t, 10.8, 12.0))
        out_u = ease_in_out_sine(seg_t(t, 17.5, 18.8))
        w = in_u * (1.0 - out_u)
        zoom = lerp(1.0, 1.85, w)
        fx = lerp(cx, 720.0, w)
        fy = lerp(cy, LANE_Y[1] + 290.0, w)
    elif 22.8 <= t < 29.8:
        in_u = ease_in_out_sine(seg_t(t, 22.8, 24.4))
        out_u = ease_in_out_sine(seg_t(t, 28.6, 29.8))
        w = in_u * (1.0 - out_u)
        zoom = lerp(1.0, 1.90, w)
        fx = lerp(cx, 265.0, w)
        fy = lerp(cy, LANE_Y[2] + 305.0, w)
    elif t >= 34.5:
        w = ease_in_out_sine(seg_t(t, 34.5, 37.5))
        zoom = lerp(1.0, 1.72, w)
        fx = lerp(cx, 825.0, w)
        fy = lerp(cy, LANE_Y[2] + 285.0, w)

    shake_x, shake_y = 0.0, 0.0
    ram_times = [(5.8, 4.0), (6.7, 4.5), (7.6, 5.0), (8.6, 5.5), (9.6, 5.5),
                 (12.4, 15.0), (14.3, 18.0), (16.5, 24.0)]
    for rt, amp in ram_times:
        if rt <= t <= rt + 0.35:
            decay = (1.0 - (t - rt) / 0.35) ** 2
            shake_x += math.sin(t * 145.0) * amp * decay
            shake_y += math.cos(t * 173.0) * amp * 0.7 * decay

    if zoom > 1.0:
        min_fx = WIDTH / (2.0 * zoom)
        max_fx = WIDTH - min_fx
        min_fy = HEIGHT / (2.0 * zoom)
        max_fy = HEIGHT - min_fy
        fx = clamp(fx, min_fx, max_fx)
        fy = clamp(fy, min_fy, max_fy)

    return zoom, fx, fy, shake_x, shake_y


# ---------------------------------------------------------------------------
# SPEECH BUBBLE HELPER (Christmas midnight-pine pill + warm gold-snow rim)
# ---------------------------------------------------------------------------
def draw_speech_bubble(
    ctx: cairo.Context,
    anchor_x: float,
    anchor_y: float,
    part1: str,
    part2: str,
    highlight_col: Tuple[float, float, float],
) -> None:
    sz = 38.0
    w1 = measure_text(part1, sz)
    w2 = measure_text(part2, sz)
    total_w = w1 + w2
    pad_x = 24.0
    box_w = total_w + pad_x * 2
    box_h = 56.0
    bx = clamp(anchor_x - box_w * 0.5, 24.0, WIDTH - box_w - 24.0)
    by = anchor_y - box_h - 18.0

    r = 12.0
    ctx.new_path()
    ctx.arc(bx + box_w - r, by + r, r, -math.pi * 0.5, 0)
    ctx.arc(bx + box_w - r, by + box_h - r, r, 0, math.pi * 0.5)
    ctx.arc(bx + r, by + box_h - r, r, math.pi * 0.5, math.pi)
    ctx.arc(bx + r, by + r, r, math.pi, math.pi * 1.5)
    ctx.close_path()
    ctx.set_source_rgba(0.028, 0.102, 0.072, 0.94)
    ctx.fill_preserve()
    ctx.set_source_rgba(0.969, 0.878, 0.647, 0.88)
    ctx.set_line_width(2.2)
    ctx.stroke()

    tx = clamp(anchor_x, bx + 20.0, bx + box_w - 20.0)
    ctx.move_to(tx - 9.0, by + box_h)
    ctx.line_to(tx, by + box_h + 12.0)
    ctx.line_to(tx + 9.0, by + box_h)
    ctx.close_path()
    ctx.set_source_rgba(0.028, 0.102, 0.072, 0.94)
    ctx.fill()

    text_x = bx + pad_x
    text_y = by + box_h * 0.5 + 13.5
    draw_text(ctx, part1, text_x, text_y, sz, WHITE_FIG)
    draw_text(ctx, part2, text_x + w1, text_y, sz, highlight_col)


# ---------------------------------------------------------------------------
# LANE ENVIRONMENT & PROPS RENDERER (EXACT GEOMETRY, CHRISTMAS PALETTE)
# ---------------------------------------------------------------------------
def draw_lane(
    ctx: cairo.Context,
    lane_idx: int,
    label: str,
    label_color: Tuple[float, float, float],
    state: Dict,
    vx: float,
    t: float,
) -> None:
    ly = LANE_Y[lane_idx]
    floor_y = ly + FLOOR_OFFSET

    ctx.save()
    ctx.rectangle(0, ly, WIDTH, LANE_H)
    ctx.clip()

    # 1. Rich Midnight Evergreen-Pine Chamber Gradient
    bg_grad = cairo.LinearGradient(0, ly, 0, ly + LANE_H)
    bg_grad.add_color_stop_rgb(0.0, *BG_CHAMBER_TOP)
    bg_grad.add_color_stop_rgb(0.72, *BG_CHAMBER_MID)
    bg_grad.add_color_stop_rgb(1.0, *BG_CHAMBER_BOT)
    ctx.set_source(bg_grad)
    ctx.rectangle(0, ly, WIDTH, LANE_H)
    ctx.fill()

    # Subtle evergreen wall panel seams
    ctx.set_source_rgba(SEAM_COL[0], SEAM_COL[1], SEAM_COL[2], 0.34)
    ctx.set_line_width(1.5)
    for vx_seam in range(180, DOOR_X, 170):
        ctx.move_to(vx_seam, ly + 40)
        ctx.line_to(vx_seam, floor_y)
        ctx.stroke()

    # Very subtle festive crimson-gold ambient warmth on lower wall corners
    spot_a = state["spotlight"]
    if spot_a > 0.01:
        # Warm hearth candlelight overhead cone
        spot = cairo.RadialGradient(500.0, ly + 25.0, 20.0, 500.0, ly + 260.0, 445.0)
        spot.add_color_stop_rgba(0.0, AMBER_LIGHT[0], AMBER_LIGHT[1], AMBER_LIGHT[2], 0.25 * spot_a)
        spot.add_color_stop_rgba(0.55, AMBER_LIGHT[0], AMBER_LIGHT[1], AMBER_LIGHT[2], 0.08 * spot_a)
        spot.add_color_stop_rgba(1.0, AMBER_LIGHT[0], AMBER_LIGHT[1], AMBER_LIGHT[2], 0.0)
        ctx.set_source(spot)
        ctx.rectangle(0, ly, WIDTH, LANE_H)
        ctx.fill()

        # Subtle warm berry-red holiday bounce very softly at bottom-left/right edges
        bounce = cairo.RadialGradient(210.0, floor_y - 30.0, 15.0, 210.0, floor_y - 30.0, 320.0)
        bounce.add_color_stop_rgba(0.0, HAT_RED[0], HAT_RED[1], HAT_RED[2], 0.08 * spot_a)
        bounce.add_color_stop_rgba(1.0, HAT_RED[0], HAT_RED[1], HAT_RED[2], 0.0)
        ctx.set_source(bounce)
        ctx.rectangle(0, ly, WIDTH, LANE_H)
        ctx.fill()

        # Ceiling lamp fixture (antique brass-pine housing + candlelit glow bar)
        ctx.set_source_rgb(0.22, 0.30, 0.24)
        ctx.rectangle(465.0, ly, 70.0, 14.0)
        ctx.fill()
        ctx.set_source_rgba(AMBER_LIGHT[0], AMBER_LIGHT[1], AMBER_LIGHT[2], 0.94 * spot_a)
        ctx.rectangle(476.0, ly + 12.0, 48.0, 5.0)
        ctx.fill()

    # 3. Left hunter-iron wall + recessed counterweight lever
    ctx.set_source_rgb(*WALL_STEEL)
    ctx.rectangle(0, ly, 92.0, floor_y - ly)
    ctx.fill()
    ctx.set_source_rgb(*WALL_TRIM)
    ctx.rectangle(86.0, ly, 8.0, floor_y - ly)
    ctx.fill()

    lg = state["lever_glow"]
    pivot_x, pivot_y = LEVER_X, ly + LEVER_Y_OFF
    if lg > 0.01:
        lgrad = cairo.RadialGradient(pivot_x - 16.0, pivot_y, 3.0, pivot_x + 15.0, pivot_y, 95.0)
        lgrad.add_color_stop_rgba(0.0, GOLD_BRIGHT[0], GOLD_BRIGHT[1], GOLD_BRIGHT[2], 0.78 * lg)
        lgrad.add_color_stop_rgba(0.45, GOLD[0], GOLD[1], GOLD[2], 0.24 * lg)
        lgrad.add_color_stop_rgba(1.0, GOLD[0], GOLD[1], GOLD[2], 0.0)
        ctx.set_source(lgrad)
        ctx.arc(pivot_x, pivot_y, 95.0, 0, 2 * math.pi)
        ctx.fill()

        ctx.set_source_rgba(GOLD_BRIGHT[0], GOLD_BRIGHT[1], GOLD_BRIGHT[2], 0.96 * lg)
        ctx.rectangle(92.0, pivot_y - 34.0, 4.0, 68.0)
        ctx.fill()

    # Lever mounting box (forest-iron + antique brass border)
    ctx.set_source_rgb(0.11, 0.22, 0.17)
    ctx.rectangle(94.0, pivot_y - 30.0, 24.0, 60.0)
    ctx.fill()
    ctx.set_source_rgb(*BRASS_RIM)
    ctx.set_line_width(2.0)
    ctx.rectangle(94.0, pivot_y - 30.0, 24.0, 60.0)
    ctx.stroke()

    ang = state["lever_angle"]
    tip_x = pivot_x + math.cos(ang) * 56.0
    tip_y = pivot_y - math.sin(ang) * 56.0
    ctx.set_source_rgb(0.68, 0.60, 0.39)
    ctx.set_line_width(7.0)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(pivot_x, pivot_y)
    ctx.line_to(tip_x, tip_y)
    ctx.stroke()

    knob_col = lerp_rgb((0.58, 0.45, 0.20), GOLD, max(0.35, lg))
    ctx.set_source_rgb(*knob_col)
    ctx.arc(tip_x, tip_y, 9.5, 0, 2 * math.pi)
    ctx.fill()

    # Overhead mechanical conduit pipe
    ctx.set_source_rgba(CONDUIT_COL[0], CONDUIT_COL[1], CONDUIT_COL[2], 0.92)
    ctx.set_line_width(6.0)
    ctx.move_to(106.0, pivot_y - 30.0)
    ctx.line_to(106.0, ly + 18.0)
    ctx.line_to(DOOR_X + 35.0, ly + 18.0)
    ctx.line_to(DOOR_X + 35.0, ly + 115.0)
    ctx.stroke()

    if lane_idx == 2 and 27.8 <= t <= 30.2:
        pu = seg_t(t, 27.8, 29.8)
        px = lerp(106.0, DOOR_X + 35.0, pu)
        pulse_grad = cairo.RadialGradient(px, ly + 18.0, 4.0, px, ly + 18.0, 48.0)
        pulse_grad.add_color_stop_rgba(0.0, 1.0, 0.96, 0.68, 0.96)
        pulse_grad.add_color_stop_rgba(0.5, GOLD[0], GOLD[1], GOLD[2], 0.48)
        pulse_grad.add_color_stop_rgba(1.0, GOLD[0], GOLD[1], GOLD[2], 0.0)
        ctx.set_source(pulse_grad)
        ctx.arc(px, ly + 18.0, 48.0, 0, 2 * math.pi)
        ctx.fill()

    # 4. Blazing Golden Christmas Starlight Corridor behind Vault Door
    door_open = state["door_open"]
    door_top = ly + 115.0
    door_h = floor_y - door_top
    if door_open > 0.005:
        g_corridor = cairo.LinearGradient(DOOR_X, 0, WIDTH, 0)
        g_corridor.add_color_stop_rgb(0.0, GOLD[0], GOLD[1], GOLD[2])
        g_corridor.add_color_stop_rgb(0.5, GOLD_BRIGHT[0], GOLD_BRIGHT[1], GOLD_BRIGHT[2])
        g_corridor.add_color_stop_rgb(1.0, 1.0, 0.985, 0.88)
        ctx.set_source(g_corridor)
        ctx.rectangle(DOOR_X, door_top, WIDTH - DOOR_X, door_h)
        ctx.fill()

        spill = cairo.LinearGradient(DOOR_X, floor_y - 120, DOOR_X - 560 * door_open, floor_y)
        spill.add_color_stop_rgba(0.0, GOLD_BRIGHT[0], GOLD_BRIGHT[1], GOLD_BRIGHT[2], 0.60 * door_open)
        spill.add_color_stop_rgba(0.55, GOLD[0], GOLD[1], GOLD[2], 0.20 * door_open)
        spill.add_color_stop_rgba(1.0, GOLD[0], GOLD[1], GOLD[2], 0.0)
        ctx.set_source(spill)
        ctx.move_to(DOOR_X, door_top + door_h * (1.0 - door_open))
        ctx.line_to(DOOR_X, floor_y)
        ctx.line_to(DOOR_X - 580.0 * door_open, floor_y)
        ctx.line_to(DOOR_X - 380.0 * door_open, door_top + door_h * (1.0 - door_open) + 60.0)
        ctx.close_path()
        ctx.fill()

    # 5. Massive Forest-Iron & Antique-Brass Vault Door
    slide_y = door_open * (door_h - 14.0)
    dy_top = door_top - slide_y

    ctx.set_source_rgb(*WALL_STEEL)
    ctx.rectangle(DOOR_X - 10.0, ly, WIDTH - DOOR_X + 10.0, door_top - ly)
    ctx.fill()

    ctx.save()
    ctx.rectangle(DOOR_X - 6.0, door_top, WIDTH - DOOR_X + 6.0, door_h)
    ctx.clip()

    door_grad = cairo.LinearGradient(DOOR_X, 0, WIDTH, 0)
    door_grad.add_color_stop_rgb(0.0, *DOOR_SLAB_L)
    door_grad.add_color_stop_rgb(0.28, *DOOR_SLAB_M)
    door_grad.add_color_stop_rgb(1.0, *DOOR_SLAB_R)
    ctx.set_source(door_grad)
    ctx.rectangle(DOOR_X, dy_top, WIDTH - DOOR_X, door_h)
    ctx.fill()

    # Antique brass outer frame & rivets
    ctx.set_source_rgb(*BRASS_RIM)
    ctx.set_line_width(4.0)
    ctx.rectangle(DOOR_X + 2.0, dy_top + 2.0, WIDTH - DOOR_X - 4.0, door_h - 4.0)
    ctx.stroke()

    for ry in range(int(dy_top + 26), int(dy_top + door_h - 16), 44):
        ctx.set_source_rgb(*BRASS_RIVET)
        ctx.arc(DOOR_X + 18.0, ry, 4.5, 0, 2 * math.pi)
        ctx.fill()

    # Deadbolt bar
    bolt_y = dy_top + door_h * 0.50
    bolt_col = BRASS_LOCK
    if state["status"] == "JAMMED":
        bolt_col = RED_SOFT
    elif door_open > 0.01:
        bolt_col = GOLD
    ctx.set_source_rgb(*bolt_col)
    ctx.rectangle(DOOR_X - 8.0, bolt_y - 12.0, 42.0, 24.0)
    ctx.fill()

    # Antique gold vault wheel
    wheel_cx = DOOR_X + 108.0
    wheel_cy = bolt_y
    wheel_r = 46.0
    wheel_rot = door_open * math.pi * 2.5
    ctx.set_source_rgb(*BRASS_WHEEL)
    ctx.set_line_width(7.0)
    ctx.arc(wheel_cx, wheel_cy, wheel_r, 0, 2 * math.pi)
    ctx.stroke()
    for k in range(5):
        a = wheel_rot + k * (2 * math.pi / 5.0)
        ctx.move_to(wheel_cx, wheel_cy)
        ctx.line_to(wheel_cx + math.cos(a) * wheel_r, wheel_cy + math.sin(a) * wheel_r)
        ctx.stroke()
    ctx.arc(wheel_cx, wheel_cy, 10.0, 0, 2 * math.pi)
    ctx.fill()
    ctx.restore()

    # 6. Floor slab + ground shadow
    ctx.set_source_rgb(*FLOOR_DARK)
    ctx.rectangle(0, floor_y, WIDTH, ly + LANE_H - floor_y)
    ctx.fill()
    ctx.set_source_rgb(*FLOOR_EDGE)
    ctx.set_line_width(2.5)
    ctx.move_to(0, floor_y)
    ctx.line_to(WIDTH, floor_y)
    ctx.stroke()

    hip_x = state["pose"]["hip"][0]
    sh = cairo.RadialGradient(hip_x, floor_y + 2.0, 5.0, hip_x, floor_y + 2.0, 55.0)
    sh.add_color_stop_rgba(0.0, 0.0, 0.0, 0.0, 0.62)
    sh.add_color_stop_rgba(1.0, 0.0, 0.0, 0.0, 0.0)
    ctx.set_source(sh)
    ctx.save()
    ctx.translate(hip_x, floor_y + 2.0)
    ctx.scale(1.0, 0.22)
    ctx.arc(0, 0, 55.0, 0, 2 * math.pi)
    ctx.fill()
    ctx.restore()

    # 7. Drifting snow-ivory / warm-gold dust motes (exact same trajectories)
    for p in LANE_DUST[lane_idx]:
        px = (p["x"] + p["vx"] * t + math.sin(t * 0.9 + p["phase"]) * 8.0) % (DOOR_X - 40) + 20
        py = ly + ((p["y"] + p["vy"] * t) % (FLOOR_OFFSET - 80)) + 45
        d_col = GOLD_BRIGHT if (lane_idx == 2 and px < 260 and lg > 0.4) else (0.96, 0.97, 0.95)
        ctx.set_source_rgba(d_col[0], d_col[1], d_col[2], p["alpha"] * max(0.38, spot_a))
        ctx.arc(px, py, p["r"], 0, 2 * math.pi)
        ctx.fill()

    # 8. Stick Figure Character (with Santa hat + knitted striped scarf)
    pose = state["pose"]
    draw_stick_figure(
        ctx,
        hip=pose["hip"],
        torso_angle=pose["torso_angle"],
        head_tilt=pose["head_tilt"],
        facing=pose["facing"],
        l_foot=pose["l_foot"],
        r_foot=pose["r_foot"],
        l_hand=pose["l_hand"],
        r_hand=pose["r_hand"],
        color=state["color"],
        glow_color=state["glow_color"],
        glow_strength=state["glow_strength"],
        breath=state["breath"],
        scale=1.08,
        t=t,
        vx=vx,
        quit_u=state["quit_u"],
        sil_u=state["sil_u"],
        sit_factor=state["sit_factor"],
    )

    # 9. Impact VFX (Festive crimson shockwave rings + golden-red sparks)
    for ix, iy, inten, age in state["impacts"]:
        fade = max(0.0, 1.0 - age) ** 1.5
        rad = 14.0 + age * 95.0 * inten
        ctx.set_source_rgba(RED_GLOW[0], RED_GLOW[1], RED_GLOW[2], 0.88 * fade)
        ctx.set_line_width(5.0 * fade + 1.0)
        ctx.arc(ix, iy, rad, math.pi * 0.5, math.pi * 1.5)
        ctx.stroke()

        for sp in range(12):
            ang_sp = math.pi * 0.65 + (sp / 11.0) * (math.pi * 0.70)
            spd = (80.0 + (sp % 4) * 48.0) * inten
            sx1 = ix + math.cos(ang_sp) * spd * age
            sy1 = iy + math.sin(ang_sp) * spd * age + 65.0 * (age * age)
            sx2 = sx1 - math.cos(ang_sp) * 16.0 * fade
            sy2 = sy1 - math.sin(ang_sp) * 16.0 * fade
            # Alternating holly-red and warm gold sparks!
            if sp % 2 == 0:
                ctx.set_source_rgba(1.0, 0.80, 0.28, fade)
            else:
                ctx.set_source_rgba(1.0, 0.30, 0.28, fade)
            ctx.set_line_width(3.0 * fade + 0.8)
            ctx.move_to(sx1, sy1)
            ctx.line_to(sx2, sy2)
            ctx.stroke()

    # 10. Speech Bubble (positioned cleanly above Santa hat tip!)
    if state["bubble"] is not None:
        p1, p2, hcol = state["bubble"]
        # Original offset was -108.0; raised to -148.0 so tall plush Santa hat never touches bubble
        bubble_y = max(ly + 190.0, pose["hip"][1] - 148.0)
        draw_speech_bubble(ctx, pose["hip"][0], bubble_y, p1, p2, hcol)

    # 11. Clean Minimalist Lane HUD (exact positions & wording)
    draw_text(ctx, label, 122.0, ly + 68.0, 48.0, label_color)

    hud_y = ly + 104.0
    hud_text = f"ATTEMPTS: {state['attempts']}   |   DOOR: {state['door_pct']}%"
    adv = draw_text(ctx, hud_text, 122.0, hud_y, 30.0, HUD_WHITE, alpha=0.92)

    if state["status"]:
        st_col = GOLD if state["status"] == "ESCAPED" else (RED_GLOW if state["status"] == "JAMMED" else GREY_QUIT)
        draw_text(ctx, state["status"], 122.0 + adv + 18.0, hud_y, 30.0, st_col)

    ctx.restore()

    # Crisp antique Christmas gold lane divider border
    ctx.set_source_rgba(LANE_BORDER[0], LANE_BORDER[1], LANE_BORDER[2], 0.56)
    ctx.set_line_width(2.0)
    ctx.rectangle(0, ly, WIDTH, LANE_H)
    ctx.stroke()


# ---------------------------------------------------------------------------
# HEADER & ENDING OVERLAY (EXACT TEXT & LAYOUT, CHRISTMAS PALETTE)
# ---------------------------------------------------------------------------
def draw_header(ctx: cairo.Context, t: float) -> None:
    ctx.set_source_rgb(*BG_DARK)
    ctx.rectangle(0, 0, WIDTH, HEADER_H)
    ctx.fill()

    # Subtle radial evergreen glow behind header center
    hglow = cairo.RadialGradient(WIDTH * 0.5, 115.0, 20.0, WIDTH * 0.5, 115.0, 520.0)
    hglow.add_color_stop_rgba(0.0, 0.08, 0.25, 0.17, 0.48)
    hglow.add_color_stop_rgba(1.0, BG_DARK[0], BG_DARK[1], BG_DARK[2], 0.0)
    ctx.set_source(hglow)
    ctx.rectangle(0, 0, WIDTH, HEADER_H)
    ctx.fill()

    p1 = "WHO BREAKS THE "
    p2 = "CAGE?"
    tsz = 92.0
    w1 = measure_text(p1, tsz)
    w2 = measure_text(p2, tsz)
    tw = w1 + w2
    tx = (WIDTH - tw) * 0.5
    ty = 132.0

    gx = tx + w1 + w2 * 0.5
    gy = ty - 30.0
    gpat = cairo.RadialGradient(gx, gy, 10.0, gx, gy, 145.0)
    gpat.add_color_stop_rgba(0.0, GOLD[0], GOLD[1], GOLD[2], 0.28)
    gpat.add_color_stop_rgba(1.0, GOLD[0], GOLD[1], GOLD[2], 0.0)
    ctx.set_source(gpat)
    ctx.arc(gx, gy, 145.0, 0, 2 * math.pi)
    ctx.fill()

    draw_text(ctx, p1, tx, ty, tsz, WHITE_FIG)
    draw_text(ctx, p2, tx + w1, ty, tsz, GOLD)

    sub = "LOCKED IRON VAULT  •  3 MINDSETS"
    ws = measure_text(sub, 32.0)
    draw_text(ctx, sub, (WIDTH - ws) * 0.5, 186.0, 32.0, SUB_COLOR, alpha=0.90)

    # Progress bar: deep pine track + festive crimson-to-gold gradient fill
    prog = clamp(t / DURATION)
    ctx.set_source_rgba(0.11, 0.26, 0.19, 0.85)
    ctx.rectangle(120.0, 214.0, WIDTH - 240.0, 5.0)
    ctx.fill()
    if prog > 0.001:
        fill_w = (WIDTH - 240.0) * prog
        pgrad = cairo.LinearGradient(120.0, 0, 120.0 + (WIDTH - 240.0), 0)
        pgrad.add_color_stop_rgb(0.0, HAT_RED[0], HAT_RED[1], HAT_RED[2])
        pgrad.add_color_stop_rgb(0.55, GOLD[0], GOLD[1], GOLD[2])
        pgrad.add_color_stop_rgb(1.0, GOLD_BRIGHT[0], GOLD_BRIGHT[1], GOLD_BRIGHT[2])
        ctx.set_source(pgrad)
        ctx.rectangle(120.0, 214.0, fill_w, 5.0)
        ctx.fill()


def draw_ending_overlay(ctx: cairo.Context, t: float) -> None:
    if t < 36.2:
        return
    u = smoothstep(seg_t(t, 36.2, 37.8))

    # Deep midnight pine top/bottom cinematic letterbox vignette
    top_g = cairo.LinearGradient(0, 0, 0, 560)
    top_g.add_color_stop_rgba(0.0, BG_DARK[0], BG_DARK[1], BG_DARK[2], 0.90 * u)
    top_g.add_color_stop_rgba(1.0, BG_DARK[0], BG_DARK[1], BG_DARK[2], 0.0)
    ctx.set_source(top_g)
    ctx.rectangle(0, 0, WIDTH, 560)
    ctx.fill()

    bot_g = cairo.LinearGradient(0, HEIGHT - 420, 0, HEIGHT)
    bot_g.add_color_stop_rgba(0.0, BG_DARK[0], BG_DARK[1], BG_DARK[2], 0.0)
    bot_g.add_color_stop_rgba(1.0, BG_DARK[0], BG_DARK[1], BG_DARK[2], 0.94 * u)
    ctx.set_source(bot_g)
    ctx.rectangle(0, HEIGHT - 420, WIDTH, 420)
    ctx.fill()

    wsz = 108.0
    w1 = "OBSERVATION "
    w2 = "WINS."
    tw1 = measure_text(w1, wsz)
    tw2 = measure_text(w2, wsz)
    tx = (WIDTH - (tw1 + tw2)) * 0.5
    ty = 390.0 - 20.0 * (1.0 - u)

    draw_text(ctx, w1, tx, ty, wsz, WHITE_FIG, alpha=u)
    draw_text(ctx, w2, tx + tw1, ty, wsz, GOLD, alpha=u)

    u2 = smoothstep(seg_t(t, 37.2, 38.6))
    if u2 > 0.01:
        cta = "FORCE HITS THE WALL.  VISION FINDS THE EXIT."
        wc = measure_text(cta, 44.0)
        draw_text(ctx, cta, (WIDTH - wc) * 0.5, HEIGHT - 205.0, 44.0, WHITE_FIG, alpha=0.94 * u2)

        q = "WHICH ONE ARE YOU?"
        wq = measure_text(q, 48.0)
        draw_text(ctx, q, (WIDTH - wq) * 0.5, HEIGHT - 130.0, 48.0, GOLD, alpha=u2)


# ---------------------------------------------------------------------------
# FULL FRAME RENDERER + FAST GAUSSIAN BLOOM
# ---------------------------------------------------------------------------
def render_frame_bgr(frame_idx: int) -> np.ndarray:
    t = frame_idx / FPS
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, WIDTH, HEIGHT)
    ctx = cairo.Context(surface)
    ctx.set_antialias(cairo.ANTIALIAS_BEST)

    ctx.set_source_rgb(*BG_DARK)
    ctx.rectangle(0, 0, WIDTH, HEIGHT)
    ctx.fill()

    st_comp = get_complaint_state(t, LANE_Y[0])
    st_ang = get_anger_state(t, LANE_Y[1])
    st_obs = get_observation_state(t, LANE_Y[2])

    vx_comp = compute_vx(get_complaint_state, t, LANE_Y[0])
    vx_ang = compute_vx(get_anger_state, t, LANE_Y[1])
    vx_obs = compute_vx(get_observation_state, t, LANE_Y[2])

    zoom, fx, fy, sx, sy = get_camera(t)
    ctx.save()
    ctx.translate(WIDTH * 0.5 + sx, HEIGHT * 0.5 + sy)
    ctx.scale(zoom, zoom)
    ctx.translate(-fx, -fy)

    draw_lane(ctx, 0, "COMPLAINT", GREY_QUIT if st_comp["status"] == "QUIT" else WHITE_FIG, st_comp, vx_comp, t)
    draw_lane(ctx, 1, "ANGER", RED_GLOW if st_ang["glow_strength"] > 0.25 else WHITE_FIG, st_ang, vx_ang, t)
    draw_lane(ctx, 2, "OBSERVATION", GOLD if t >= 24.5 else WHITE_FIG, st_obs, vx_obs, t)

    ctx.restore()

    header_alpha = clamp(1.0 - (zoom - 1.15) * 1.8)
    if header_alpha > 0.02:
        ctx.save()
        ctx.push_group()
        draw_header(ctx, t)
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(header_alpha)
        ctx.restore()

    draw_ending_overlay(ctx, t)

    buf = np.frombuffer(surface.get_data(), dtype=np.uint8).reshape((HEIGHT, WIDTH, 4))
    bgr = buf[:, :, :3].copy()

    # Soft Gaussian bloom on bright highlights (1/4-res blur, matching original)
    small = cv2.resize(bgr, (WIDTH // 4, HEIGHT // 4), interpolation=cv2.INTER_AREA)
    bright = cv2.threshold(small, 178, 255, cv2.THRESH_TOZERO)[1]
    bloom = cv2.GaussianBlur(bright, (0, 0), sigmaX=7.5, sigmaY=7.5)
    bloom_up = cv2.resize(bloom, (WIDTH, HEIGHT), interpolation=cv2.INTER_LINEAR)
    bgr = cv2.addWeighted(bgr, 1.0, bloom_up, 0.36, 0)

    return bgr


# ---------------------------------------------------------------------------
# WORKER & CLI ENTRYPOINTS
# ---------------------------------------------------------------------------
def _render_chunk(args: Tuple[int, int, str]) -> str:
    start_f, end_f, out_path = args
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-pix_fmt", "bgr24", "-s", f"{WIDTH}x{HEIGHT}", "-r", str(FPS),
        "-i", "-",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
        "-preset", "medium",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-color_range", "tv", "-tag:v", "avc1",
        "-an",
        out_path,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None
    try:
        for f in range(start_f, end_f):
            frame = render_frame_bgr(f)
            proc.stdin.write(frame.tobytes())
    finally:
        proc.stdin.close()
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"FFmpeg chunk encoder failed with exit code {ret}")
    return out_path


def render_keyframes(out_dir: str) -> None:
    os.makedirs(out_dir, exist_ok=True)
    keyframes = [
        ("kf1_opening_01s.png", int(1.0 * FPS)),
        ("kf2_complaint_bubble_08s.png", int(8.2 * FPS)),
        ("kf3_complaint_sit_11s.png", int(11.4 * FPS)),
        ("kf4_anger_ram_14s.png", int(14.35 * FPS)),
        ("kf5_anger_jam_16s.png", int(16.6 * FPS)),
        ("kf6_contrast_20s.png", int(20.5 * FPS)),
        ("kf7_obs_walk_left_23s.png", int(23.5 * FPS)),
        ("kf8_obs_found_it_26s.png", int(26.0 * FPS)),
        ("kf9_lever_pull_27s.png", int(27.8 * FPS)),
        ("kf10_vault_open_33s.png", int(33.5 * FPS)),
        ("kf11_ending_38s.png", int(38.8 * FPS)),
    ]
    for name, fidx in keyframes:
        img = render_frame_bgr(fidx)
        path = os.path.join(out_dir, name)
        cv2.imwrite(path, img)
        print(f"Saved keyframe: {path} (frame {fidx}, t={fidx/FPS:.2f}s)")


def render_motion_strip(out_dir: str) -> None:
    os.makedirs(out_dir, exist_ok=True)
    times = [6.4, 8.8, 12.2, 16.5, 25.5, 27.5, 31.5, 36.2]
    thumbs = []
    for tm in times:
        img = render_frame_bgr(int(tm * FPS))
        th = cv2.resize(img, (270, 480), interpolation=cv2.INTER_AREA)
        cv2.putText(th, f"t={tm:.1f}s", (12, 34), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (62, 198, 247), 2, cv2.LINE_AA)
        thumbs.append(th)
    row1 = np.hstack(thumbs[:4])
    row2 = np.hstack(thumbs[4:])
    sheet = np.vstack([row1, row2])
    path = os.path.join(out_dir, "qa_motion_strip.png")
    cv2.imwrite(path, sheet)
    print(f"Saved motion QA strip: {path}")


def render_video(out_mp4: str, workers: int = 4, audio_source: Optional[str] = None) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(out_mp4)), exist_ok=True)
    t0 = time.time()
    workers = max(1, min(workers, mp.cpu_count()))
    tmp_dir = os.path.dirname(os.path.abspath(out_mp4))
    chunk_size = math.ceil(TOTAL_FRAMES / workers)
    tasks = []
    for i in range(workers):
        sf = i * chunk_size
        ef = min(TOTAL_FRAMES, (i + 1) * chunk_size)
        if sf < ef:
            tasks.append((sf, ef, os.path.join(tmp_dir, f"_xmas_chunk_{i}.mp4")))

    print(f"Rendering {TOTAL_FRAMES} frames ({DURATION:.1f}s @ {FPS} FPS) across {len(tasks)} workers...")
    if len(tasks) == 1:
        chunk_paths = [_render_chunk(tasks[0])]
    else:
        with mp.Pool(len(tasks)) as pool:
            chunk_paths = pool.map(_render_chunk, tasks)

    concat_file = os.path.join(tmp_dir, "_xmas_concat_list.txt")
    with open(concat_file, "w", encoding="utf-8") as f:
        for cp in chunk_paths:
            escaped = os.path.abspath(cp).replace("\\", "/")
            f.write(f"file '{escaped}'\n")

    silent_mp4 = out_mp4 if not audio_source else os.path.join(tmp_dir, "_xmas_silent_tmp.mp4")
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "concat", "-safe", "0", "-i", concat_file,
            "-c", "copy", "-an", "-movflags", "+faststart",
            silent_mp4,
        ],
        check=True,
    )

    if audio_source:
        # Exact stream copy of the original video's AAC audio track (zero re-encoding!)
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-i", silent_mp4,
                "-i", audio_source,
                "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "copy", "-c:a", "copy",
                "-movflags", "+faststart",
                "-shortest",
                out_mp4,
            ],
            check=True,
        )
        if os.path.exists(silent_mp4) and silent_mp4 != out_mp4:
            os.remove(silent_mp4)

    os.remove(concat_file)
    for cp in chunk_paths:
        if os.path.exists(cp):
            os.remove(cp)

    elapsed = time.time() - t0
    print(f"Rendered final MP4: {out_mp4} in {elapsed:.1f}s ({TOTAL_FRAMES/elapsed:.1f} fps)")


def main() -> None:
    parser = argparse.ArgumentParser(description="WHO BREAKS THE CAGE? — Christmas Edition")
    parser.add_argument("--keyframes", type=str, help="Directory to save QA Stage 1 keyframe PNGs")
    parser.add_argument("--motion-strip", type=str, help="Directory to save QA Stage 2 motion contact sheet")
    parser.add_argument("--render", type=str, help="Output path for final 1080x1920 60fps MP4")
    parser.add_argument("--audio-source", type=str, default=None, help="Source MP4/audio to stream-copy audio from")
    parser.add_argument("--workers", type=int, default=4, help="Parallel render workers")
    args = parser.parse_args()

    if args.keyframes:
        render_keyframes(args.keyframes)
    if args.motion_strip:
        render_motion_strip(args.motion_strip)
    if args.render:
        render_video(args.render, workers=args.workers, audio_source=args.audio_source)
    if not (args.keyframes or args.motion_strip or args.render):
        parser.print_help()


if __name__ == "__main__":
    main()
