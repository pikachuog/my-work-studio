"""Cinematic Procedural 2-Bone IK Renderer for `twelve_firsts` (VOIA-013) — V2 OVERHAUL.
No bar charts. Real visual storytelling:
  S01 (0-4s)   : Giant spinning grey hamster-wheel tunnel + alarm shockwave + endless treadmill commute
  S02 (4-14s)  : Hurricane of flying ripped calendar pages (JAN->DEC) compressing the year into a tiny grey marble
  S03 (14-18s) : Dramatic dark-vignetted close-up of the tiny dull grey marble in his palm (Silence Beat)
  S04 (18-22s) : Stickman SMASHES through the glass wall of the hamster wheel into a golden sunlit sky!
  S05 (22-38s) : Dynamic illustrated action vignettes (Cliff Dive, Mountain Sunrise, Campfire Stars, Sky Lantern)
  S06 (38-45s) : Payoff — Giant luminous constellation of 12 glowing memory orbs dwarfing the tiny grey marble
"""

from __future__ import annotations

import argparse
import math
import os
import subprocess
import wave
from pathlib import Path
from typing import List, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# ---------------------------------------------------------------------------
# Palette & Helpers
# ---------------------------------------------------------------------------
INK = (16, 18, 24)
PAPER_LIGHT = (245, 242, 235)
PAPER_GREY = (206, 204, 198)
SLATE_DARK = (32, 36, 44)
ALARM_RED = (235, 68, 68)
GOLD = (248, 186, 52)
GOLD_BRIGHT = (255, 226, 130)
OCEAN_TEAL = (28, 152, 168)
SUNRISE_ORANGE = (242, 118, 56)
NIGHT_INDIGO = (18, 24, 52)

ORB_COLORS = [
    (235, 88, 72), (245, 148, 56), (248, 196, 58), (82, 188, 112),
    (36, 168, 158), (54, 142, 218), (94, 108, 224), (156, 98, 214),
    (224, 88, 148), (238, 116, 68), (58, 178, 198), (250, 192, 58),
]
MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, v))


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def ease_out_cubic(t: float) -> float:
    t = clamp(t)
    return 1.0 - (1.0 - t) ** 3


def ease_in_out_sine(t: float) -> float:
    t = clamp(t)
    return 0.5 - 0.5 * math.cos(math.pi * t)


def load_font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    paths = (
        ["C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"]
        if bold
        else ["C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"]
    )
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def draw_centered_text(draw: ImageDraw.ImageDraw, cx: float, cy: float, text: str, font: ImageFont.FreeTypeFont, fill: Tuple[int, ...]) -> None:
    bb = draw.textbbox((0, 0), text, font=font)
    draw.text((cx - (bb[2] - bb[0]) / 2.0, cy - (bb[3] - bb[1]) / 2.0), text, font=font, fill=fill)


def make_gradient_bg(w: int, h: int, top: Tuple[int, int, int], bot: Tuple[int, int, int]) -> Image.Image:
    yy = np.linspace(0.0, 1.0, h)[:, None]
    arr = np.zeros((h, w, 3), dtype=np.uint8)
    for c in range(3):
        arr[:, :, c] = (top[c] * (1.0 - yy) + bot[c] * yy).astype(np.uint8)
    return Image.fromarray(arr, mode="RGB")


def add_vignette(img: Image.Image, strength: float = 0.45) -> Image.Image:
    w, h = img.size
    arr = np.asarray(img, dtype=np.float32)
    yy, xx = np.ogrid[:h, :w]
    nx = (xx - w * 0.5) / (w * 0.55)
    ny = (yy - h * 0.5) / (h * 0.55)
    r2 = np.clip(nx * nx + ny * ny, 0.0, 2.2)
    mask = 1.0 - strength * np.clip((r2 - 0.35) / 1.4, 0.0, 1.0)
    arr *= mask[:, :, None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")


def composite_glow(base: Image.Image, glow_layer: Image.Image, radius: float) -> Image.Image:
    blurred = glow_layer.filter(ImageFilter.GaussianBlur(radius=radius))
    out = base.convert("RGBA")
    out.alpha_composite(blurred)
    out.alpha_composite(glow_layer)
    return out.convert("RGB")


# ---------------------------------------------------------------------------
# Expressive 2-Bone IK Action Stickman
# ---------------------------------------------------------------------------
def solve_ik(root: Tuple[float, float], target: Tuple[float, float], l1: float, l2: float, bend: float) -> Tuple[float, float]:
    dx, dy = target[0] - root[0], target[1] - root[1]
    d = max(abs(l1 - l2) + 1e-3, min(l1 + l2 - 1e-3, math.hypot(dx, dy)))
    ang = math.atan2(dy, dx) + bend * math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2.0 * l1 * d), -1.0, 1.0))
    return (root[0] + math.cos(ang) * l1, root[1] + math.sin(ang) * l1)


def capsule(draw: ImageDraw.ImageDraw, p0: Tuple[float, float], p1: Tuple[float, float], r: float, col: Tuple[int, ...]) -> None:
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    d = math.hypot(dx, dy)
    if d < 1e-3:
        draw.ellipse((p0[0] - r, p0[1] - r, p0[0] + r, p0[1] + r), fill=col)
        return
    nx, ny = -dy / d * r, dx / d * r
    draw.polygon([(p0[0] + nx, p0[1] + ny), (p1[0] + nx, p1[1] + ny), (p1[0] - nx, p1[1] - ny), (p0[0] - nx, p0[1] - ny)], fill=col)
    draw.ellipse((p0[0] - r, p0[1] - r, p0[0] + r, p0[1] + r), fill=col)
    draw.ellipse((p1[0] - r, p1[1] - r, p1[0] + r, p1[1] + r), fill=col)


def draw_action_stickman(
    draw: ImageDraw.ImageDraw,
    x: float,
    ground_y: float,
    scale: float = 1.0,
    pose: str = "run",
    phase: float = 0.0,
    facing: int = 1,
    color: Tuple[int, int, int] = INK,
    scarf_color: Tuple[int, int, int] | None = None,
) -> None:
    f = float(facing)
    thigh, shin = 56.0 * scale, 56.0 * scale
    torso = 82.0 * scale
    u_arm, f_arm = 44.0 * scale, 42.0 * scale
    hr = 25.0 * scale
    st = max(4.0, 8.0 * scale)

    if pose == "run":
        stride = 52.0 * scale
        lf = (x + math.cos(phase) * stride * f, ground_y - max(0.0, math.sin(phase)) * 30.0 * scale)
        rf = (x + math.cos(phase + math.pi) * stride * f, ground_y - max(0.0, math.sin(phase + math.pi)) * 30.0 * scale)
        pelvis = (x, ground_y - 94.0 * scale - abs(math.sin(phase)) * 12.0 * scale)
        lean = 0.32 * f
        sw = math.cos(phase) * 44.0 * scale
        l_hand_off = (-sw * f, 48.0 * scale)
        r_hand_off = (sw * f, 48.0 * scale)
    elif pose == "punch":
        lf = (x - 42.0 * scale * f, ground_y)
        rf = (x + 48.0 * scale * f, ground_y)
        pelvis = (x, ground_y - 88.0 * scale)
        lean = 0.42 * f
        l_hand_off = (-36.0 * scale * f, 26.0 * scale)
        r_hand_off = (86.0 * scale * f, -12.0 * scale)
    elif pose == "dive":
        pelvis = (x, ground_y)
        lean = 1.15 * f
        lf = (x - 78.0 * scale * f, ground_y - 46.0 * scale)
        rf = (x - 86.0 * scale * f, ground_y - 26.0 * scale)
        l_hand_off = (76.0 * scale * f, 36.0 * scale)
        r_hand_off = (84.0 * scale * f, 24.0 * scale)
    elif pose == "hero_stand":
        lf = (x - 22.0 * scale * f, ground_y)
        rf = (x + 26.0 * scale * f, ground_y)
        pelvis = (x, ground_y - 102.0 * scale)
        lean = -0.06 * f
        l_hand_off = (-28.0 * scale * f, 54.0 * scale)
        r_hand_off = (42.0 * scale * f, -42.0 * scale)
    elif pose == "slump":
        lf = (x - 16.0 * scale * f, ground_y)
        rf = (x + 20.0 * scale * f, ground_y)
        pelvis = (x, ground_y - 86.0 * scale)
        lean = 0.45 * f
        l_hand_off = (26.0 * scale * f, 44.0 * scale)
        r_hand_off = (34.0 * scale * f, 38.0 * scale)
    else:  # sit_stars
        lf = (x + 48.0 * scale * f, ground_y)
        rf = (x + 62.0 * scale * f, ground_y)
        pelvis = (x, ground_y - 26.0 * scale)
        lean = -0.22 * f
        l_hand_off = (-26.0 * scale * f, 42.0 * scale)
        r_hand_off = (34.0 * scale * f, 12.0 * scale)

    neck = (pelvis[0] + math.sin(lean) * torso, pelvis[1] - math.cos(lean) * torso)
    head = (neck[0] + math.sin(lean) * (hr + 8.0 * scale), neck[1] - math.cos(lean) * (hr + 8.0 * scale))
    sh = (neck[0], neck[1] + 10.0 * scale)
    lh = (sh[0] + l_hand_off[0], sh[1] + l_hand_off[1])
    rh = (sh[0] + r_hand_off[0], sh[1] + r_hand_off[1])

    kb = -1.0 if facing > 0 else 1.0
    eb = 1.0 if facing > 0 else -1.0
    lk = solve_ik(pelvis, lf, thigh, shin, kb)
    rk = solve_ik(pelvis, rf, thigh, shin, kb)
    le = solve_ik(sh, lh, u_arm, f_arm, eb)
    re = solve_ik(sh, rh, u_arm, f_arm, eb)

    back = tuple(max(0, min(255, c + (38 if c < 120 else -45))) for c in color)
    capsule(draw, pelvis, lk, st * 0.9, back)
    capsule(draw, lk, lf, st * 0.85, back)
    capsule(draw, sh, le, st * 0.82, back)
    capsule(draw, le, lh, st * 0.76, back)

    capsule(draw, pelvis, neck, st * 1.15, color)
    draw.ellipse((head[0] - hr, head[1] - hr, head[0] + hr, head[1] + hr), fill=color)

    if scarf_color is not None:
        # Flowing dynamic scarf ribbon
        p1 = (neck[0] - f * 42 * scale, neck[1] + (8 + 10 * math.sin(phase * 1.7)) * scale)
        p2 = (neck[0] - f * 96 * scale, neck[1] + (16 - 14 * math.cos(phase * 1.7)) * scale)
        capsule(draw, (neck[0], neck[1] + 6 * scale), p1, st * 0.85, scarf_color)
        capsule(draw, p1, p2, st * 0.62, scarf_color)

    capsule(draw, pelvis, rk, st * 0.95, color)
    capsule(draw, rk, rf, st * 0.88, color)
    capsule(draw, sh, re, st * 0.85, color)
    capsule(draw, re, rh, st * 0.78, color)


# ---------------------------------------------------------------------------
# Main Frame Renderer (t in [0, 45])
# ---------------------------------------------------------------------------
def render_frame(t: float, w: int = 1080, h: int = 1920) -> Image.Image:
    s = w / 1080.0
    f_huge = load_font(int(88 * s), bold=True)
    f_big = load_font(int(58 * s), bold=True)
    f_med = load_font(int(36 * s), bold=True)
    f_tiny = load_font(int(26 * s), bold=True)

    # ------------------------------------------------------------------
    # S01 (0-4s): Giant Spinning Grey Hamster Wheel + Alarm Pulse
    # ------------------------------------------------------------------
    if t < 4.0:
        img = make_gradient_bg(w, h, (238, 236, 230), (208, 206, 200))
        glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        draw = ImageDraw.Draw(img, "RGBA")

        cx, cy = w * 0.5, h * 0.54
        wheel_r = w * 0.43
        spin = t * 1.4

        # Outer & inner hamster wheel rings
        draw.ellipse((cx - wheel_r, cy - wheel_r, cx + wheel_r, cy + wheel_r), fill=(246, 244, 239, 255), outline=(92, 95, 102, 255), width=max(4, int(14 * s)))
        draw.ellipse((cx - wheel_r * 0.90, cy - wheel_r * 0.90, cx + wheel_r * 0.90, cy + wheel_r * 0.90), outline=(170, 172, 178, 220), width=max(2, int(4 * s)))

        # Rotating rungs & routine icons around inner rim
        for i in range(16):
            a = spin + i * (2.0 * math.pi / 16.0)
            x0, y0 = cx + math.cos(a) * wheel_r * 0.88, cy + math.sin(a) * wheel_r * 0.88
            x1, y1 = cx + math.cos(a) * wheel_r * 1.00, cy + math.sin(a) * wheel_r * 1.00
            draw.line((x0, y0, x1, y1), fill=(115, 118, 125, 220), width=max(2, int(6 * s)))
            # Subtle radial spoke
            draw.line((cx, cy, x0, y0), fill=(215, 214, 208, 140), width=max(1, int(2 * s)))

        # Giant clock hands inside wheel
        draw.line((cx, cy, cx + math.cos(spin * 2.5 - 1.5) * wheel_r * 0.52, cy + math.sin(spin * 2.5 - 1.5) * wheel_r * 0.52), fill=(182, 180, 174, 180), width=max(3, int(8 * s)))
        draw.line((cx, cy, cx + math.cos(spin * 0.5 - 1.5) * wheel_r * 0.34, cy + math.sin(spin * 0.5 - 1.5) * wheel_r * 0.34), fill=(142, 144, 150, 200), width=max(4, int(10 * s)))
        draw.ellipse((cx - 14 * s, cy - 14 * s, cx + 14 * s, cy + 14 * s), fill=(110, 112, 118, 255))

        # Alarm shockwave rings on frame 1 (0 - 1.8s)
        if t < 1.8:
            pu = t / 1.8
            rr = lerp(40 * s, wheel_r * 1.2, ease_out_cubic(pu))
            al = int(210 * (1.0 - pu))
            gd.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(*ALARM_RED, al), width=max(4, int(10 * s)))

        # Stickman running endlessly inside bottom of wheel
        draw_action_stickman(draw, cx, cy + wheel_r * 0.87, scale=1.22 * s, pose="run", phase=t * 9.5, facing=1, color=INK)

        # Bold top header
        draw_centered_text(draw, w * 0.5, h * 0.11, "YEAR 1", f_med, (115, 118, 125))
        draw_centered_text(draw, w * 0.5, h * 0.16, "JAN 1", f_huge, INK)

        img = composite_glow(img, glow, radius=10 * s)
        return add_vignette(img, 0.25)

    # ------------------------------------------------------------------
    # S02 (4-14s): Violent Hurricane of Flying Calendar Pages (JAN->DEC)
    # ------------------------------------------------------------------
    elif t < 14.0:
        u = clamp((t - 4.0) / 10.0)
        shake_x = math.sin(t * 48.0) * 10.0 * s * u
        shake_y = math.cos(t * 53.0) * 8.0 * s * u
        img = make_gradient_bg(w, h, (226, 224, 218), (168, 168, 166))
        draw = ImageDraw.Draw(img, "RGBA")

        cx, cy = w * 0.5 + shake_x, h * 0.54 + shake_y
        wheel_r = w * 0.43
        spin = 5.6 + (t - 4.0) * (2.5 + 8.0 * u)

        # Motion-blurred spinning wheel
        draw.ellipse((cx - wheel_r, cy - wheel_r, cx + wheel_r, cy + wheel_r), fill=(238, 236, 230, 240), outline=(72, 75, 82, 255), width=max(5, int(16 * s)))
        for i in range(24):
            a = spin + i * (2.0 * math.pi / 24.0)
            x0, y0 = cx + math.cos(a) * wheel_r * 0.84, cy + math.sin(a) * wheel_r * 0.84
            x1, y1 = cx + math.cos(a) * wheel_r * 1.00, cy + math.sin(a) * wheel_r * 1.00
            draw.line((x0, y0, x1, y1), fill=(110, 112, 118, 170), width=max(2, int(5 * s)))

        # Flying ripped calendar pages whipping past
        rng = np.random.default_rng(7)
        for p in range(26):
            px = ((rng.uniform(0, w) - (t - 4.0) * (420 + 900 * u) * s * (0.6 + 0.6 * (p % 3))) % (w + 180 * s)) - 90 * s
            py = rng.uniform(h * 0.12, h * 0.88) + math.sin(t * 7.0 + p) * 28 * s
            pw, ph = (52 + (p % 4) * 16) * s, (38 + (p % 3) * 12) * s
            draw.rounded_rectangle((px, py, px + pw, py + ph), radius=4 * s, fill=(252, 250, 245, 215), outline=(145, 145, 140, 200), width=max(1, int(2 * s)))
            draw.rectangle((px, py, px + pw, py + ph * 0.28), fill=(195, 78, 72, 190))

        # Sprinting exhausted stickman
        draw_action_stickman(draw, cx, cy + wheel_r * 0.86, scale=1.22 * s, pose="run", phase=t * (11.0 + 14.0 * u), facing=1, color=INK)

        m_idx = min(11, int((u ** 1.45) * 11.99))
        draw_centered_text(draw, w * 0.5 + shake_x * 0.5, h * 0.11, "SAME LOOP", f_med, (105, 108, 116))
        draw_centered_text(draw, w * 0.5 + shake_x * 0.5, h * 0.17, MONTHS[m_idx], f_huge, ALARM_RED if m_idx >= 9 else INK)
        return add_vignette(img, 0.35 + 0.25 * u)

    # ------------------------------------------------------------------
    # S03 (14-18s): Silence Beat — Entire Year Shrank to One Tiny Marble
    # ------------------------------------------------------------------
    elif t < 18.0:
        u = clamp((t - 14.0) / 4.0)
        img = make_gradient_bg(w, h, (44, 48, 58), (22, 24, 30))
        glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        draw = ImageDraw.Draw(img, "RGBA")

        # Spotlight cone from above
        draw.polygon([(w * 0.32, 0), (w * 0.68, 0), (w * 0.88, h * 0.78), (w * 0.12, h * 0.78)], fill=(255, 252, 240, 22))
        ground_y = h * 0.74
        draw.line((w * 0.08, ground_y, w * 0.92, ground_y), fill=(90, 96, 110, 180), width=max(2, int(3 * s)))

        # Tiny dull grey marble on the ground — an entire year compressed
        mx, my = w * 0.36, ground_y - 16 * s
        gd.ellipse((mx - 42 * s, my - 42 * s, mx + 42 * s, my + 42 * s), fill=(150, 156, 168, 65))
        draw.ellipse((mx - 16 * s, my - 16 * s, mx + 16 * s, my + 16 * s), fill=(138, 142, 150, 255), outline=(210, 214, 220, 255), width=max(1, int(2 * s)))
        draw_centered_text(draw, mx, ground_y + 44 * s, "365 DAYS", f_tiny, (165, 170, 182))

        # Slumped white/light silhouette staring down at the tiny marble
        draw_action_stickman(draw, w * 0.56, ground_y, scale=1.35 * s, pose="slump", facing=-1, color=(235, 236, 242))
        draw_centered_text(draw, w * 0.5, h * 0.15, "DEC 31", f_huge, (235, 236, 242))

        img = composite_glow(img, glow, radius=14 * s)
        return add_vignette(img, 0.55)

    # ------------------------------------------------------------------
    # S04 (18-22s): SMASHING Through the Glass Wall into Golden Light!
    # ------------------------------------------------------------------
    elif t < 22.0:
        u = clamp((t - 18.0) / 4.0)
        eu = ease_out_cubic(u)
        img = make_gradient_bg(w, h, (252, 232, 182), (248, 244, 234))
        glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        draw = ImageDraw.Draw(img, "RGBA")

        ground_y = h * 0.72
        # Left side still muted grey tunnel; right side warm golden sky
        draw.rectangle((0, 0, w * 0.54, h), fill=(195, 194, 188, 255))
        draw.line((0, ground_y, w, ground_y), fill=INK, width=max(3, int(5 * s)))

        # Golden burst radiating from impact point
        ix, iy = w * 0.54, ground_y - 165 * s
        br = lerp(40 * s, 540 * s, eu)
        gd.ellipse((ix - br, iy - br, ix + br, iy + br), fill=(*GOLD_BRIGHT, int(190 * (1.0 - 0.3 * eu))))

        # Shattering glass shards flying rightward
        rng = np.random.default_rng(19)
        for k in range(28):
            ang = rng.uniform(-1.1, 1.1)
            dist = rng.uniform(50, 480) * s * eu
            sx = ix + math.cos(ang) * dist
            sy = iy + math.sin(ang) * dist + 140 * s * (eu ** 2)
            sz = rng.uniform(14, 38) * s
            poly = [(sx, sy - sz), (sx + sz * 0.7, sy + sz * 0.3), (sx - sz * 0.5, sy + sz * 0.7)]
            draw.polygon(poly, fill=(230, 244, 255, 225), outline=(90, 108, 128, 230))

        # Action punch pose bursting through the wall (drawn AFTER glow so silhouette stays crisp!)
        img = composite_glow(img, glow, radius=24 * s)
        draw = ImageDraw.Draw(img, "RGBA")
        # Vertical glass wall seam + jagged crack lines
        draw.line((w * 0.54, 0, w * 0.54, iy - 55 * s), fill=(110, 125, 142, 210), width=max(3, int(6 * s)))
        draw.line((w * 0.54, iy + 55 * s, w * 0.54, ground_y), fill=(110, 125, 142, 210), width=max(3, int(6 * s)))
        draw_action_stickman(draw, lerp(w * 0.34, w * 0.44, eu), ground_y, scale=1.35 * s, pose="punch", facing=1, color=INK, scarf_color=SUNRISE_ORANGE)
        draw_centered_text(draw, w * 0.5, h * 0.13, "YEAR 2", f_med, SUNRISE_ORANGE)
        draw_centered_text(draw, w * 0.5, h * 0.19, "BREAK THE LOOP", f_big, INK)
        return add_vignette(img, 0.20)

    # ------------------------------------------------------------------
    # S05 (22-38s): Illustrated Action Vignettes (Cliff Dive / Summit / Stars)
    # ------------------------------------------------------------------
    elif t < 38.0:
        u = clamp((t - 22.0) / 16.0)
        # 3 rich visual chapters across S05: Ocean Cliff Dive, Mountain Sunrise, Starry Campfire
        if u < 0.34:
            lu = u / 0.34
            img = make_gradient_bg(w, h, (118, 212, 232), (242, 246, 238))
            draw = ImageDraw.Draw(img, "RGBA")
            # Ocean waves + dramatic cliff
            draw.polygon([(0, h * 0.42), (w * 0.38, h * 0.46), (w * 0.32, h), (0, h)], fill=(48, 54, 62, 255))
            draw.rectangle((0, h * 0.78, w, h), fill=(*OCEAN_TEAL, 255))
            # Sunburst
            draw.ellipse((w * 0.64, h * 0.14, w * 0.88, h * 0.14 + w * 0.24), fill=(255, 224, 128, 255))
            # Diving stickman arc!
            dx = lerp(w * 0.34, w * 0.74, lu)
            dy = h * 0.40 - math.sin(lu * math.pi) * 190 * s + (lu ** 2) * 320 * s
            draw_action_stickman(draw, dx, dy, scale=1.18 * s, pose="dive", phase=t * 5.0, facing=1, color=INK, scarf_color=(235, 88, 72))
            draw_centered_text(draw, w * 0.5, h * 0.10, "FIRST #3 · OCEAN CLIFF", f_med, INK)
            return add_vignette(img, 0.18)

        elif u < 0.68:
            lu = (u - 0.34) / 0.34
            img = make_gradient_bg(w, h, (242, 114, 72), (252, 212, 124))
            glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            gd = ImageDraw.Draw(glow)
            draw = ImageDraw.Draw(img, "RGBA")
            # Rising golden sun behind jagged mountain peaks (composite sun glow BEFORE mountains + hero!)
            sy = lerp(h * 0.54, h * 0.38, ease_out_cubic(lu))
            gd.ellipse((w * 0.22, sy - w * 0.28, w * 0.78, sy + w * 0.28), fill=(255, 240, 172, 235))
            img = composite_glow(img, glow, radius=26 * s)
            draw = ImageDraw.Draw(img, "RGBA")
            # Layered mountain silhouettes
            draw.polygon([(0, h * 0.72), (w * 0.26, h * 0.50), (w * 0.56, h * 0.68), (w * 0.84, h * 0.44), (w, h * 0.64), (w, h), (0, h)], fill=(64, 42, 58, 225))
            draw.polygon([(0, h * 0.82), (w * 0.48, h * 0.58), (w * 0.92, h * 0.84), (w, h), (0, h)], fill=(26, 22, 32, 255))
            # Hero standing victorious on summit backlit by the sun!
            draw_action_stickman(draw, w * 0.48, h * 0.59, scale=1.22 * s, pose="hero_stand", phase=t * 7.0, facing=1, color=INK, scarf_color=GOLD_BRIGHT)
            draw_centered_text(draw, w * 0.5, h * 0.10, "FIRST #7 · SUMMIT SUNRISE", f_med, (255, 248, 232))
            return add_vignette(img, 0.24)

        else:
            lu = (u - 0.68) / 0.32
            img = make_gradient_bg(w, h, (12, 16, 38), (34, 42, 82))
            glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            gd = ImageDraw.Draw(glow)
            draw = ImageDraw.Draw(img, "RGBA")
            # Starry Milky Way sky + floating golden lanterns
            rng = np.random.default_rng(99)
            for _ in range(95):
                sx, sy = rng.uniform(0, w), rng.uniform(0, h * 0.68)
                sr = rng.uniform(1.5, 4.5) * s
                draw.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(245, 248, 255, int(rng.uniform(120, 255))))
            for k in range(6):
                lx = lerp(w * 0.18, w * 0.84, k / 5.0) + math.sin(t * 2.0 + k) * 18 * s
                ly = h * 0.55 - lu * 280 * s - (k % 3) * 85 * s
                gd.ellipse((lx - 38 * s, ly - 38 * s, lx + 38 * s, ly + 38 * s), fill=(255, 178, 62, 140))
                draw.rounded_rectangle((lx - 14 * s, ly - 20 * s, lx + 14 * s, ly + 20 * s), radius=6 * s, fill=(255, 224, 132, 255))
            # Hill & glowing campfire
            draw.ellipse((-w * 0.2, h * 0.68, w * 1.2, h * 1.18), fill=(16, 18, 28, 255))
            fx, fy = w * 0.62, h * 0.72
            gd.ellipse((fx - 90 * s, fy - 90 * s, fx + 90 * s, fy + 60 * s), fill=(255, 142, 48, 165))
            draw.polygon([(fx - 22 * s, fy), (fx, fy - 62 * s), (fx + 22 * s, fy)], fill=(255, 206, 84, 255))
            draw_action_stickman(draw, w * 0.40, h * 0.72, scale=1.22 * s, pose="sit_stars", phase=t * 2.0, facing=1, color=(238, 240, 248), scarf_color=GOLD)
            draw_centered_text(draw, w * 0.5, h * 0.10, "FIRST #12 · NIGHT LANTERNS", f_med, GOLD_BRIGHT)
            img = composite_glow(img, glow, radius=18 * s)
            return add_vignette(img, 0.30)

    # ------------------------------------------------------------------
    # S06 (38-45s): Payoff — 12 Luminous Memory Orbs vs Tiny Grey Marble
    # ------------------------------------------------------------------
    else:
        u = clamp((t - 38.0) / 7.0)
        eu = ease_out_cubic(min(1.0, u * 1.4))
        img = make_gradient_bg(w, h, (16, 20, 34), (34, 40, 62))
        glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        draw = ImageDraw.Draw(img, "RGBA")

        ground_y = h * 0.74
        draw.line((w * 0.06, ground_y, w * 0.94, ground_y), fill=(110, 120, 148, 200), width=max(2, int(3 * s)))

        # Orbiting constellation of 12 giant radiant memory orbs above him
        cx, cy = w * 0.5, h * 0.36
        for i in range(12):
            ang = -math.pi * 0.95 + (i / 11.0) * math.pi * 0.90 + math.sin(t * 0.8 + i) * 0.03
            rad = (230 + (i % 3) * 95) * s * eu
            ox = cx + math.cos(ang) * rad * 1.25
            oy = cy + math.sin(ang) * rad * 0.85
            col = ORB_COLORS[i]
            orr = (26 + (i % 3) * 8) * s * eu
            gd.ellipse((ox - orr * 2.2, oy - orr * 2.2, ox + orr * 2.2, oy + orr * 2.2), fill=(col[0], col[1], col[2], 125))
            draw.ellipse((ox - orr, oy - orr, ox + orr, oy + orr), fill=(*col, 255))
            draw.ellipse((ox - orr * 0.45, oy - orr * 0.45, ox + orr * 0.15, oy + orr * 0.15), fill=(255, 255, 255, 190))

        # Tiny grey Year-1 marble left behind on the floor for contrast
        draw.ellipse((w * 0.18 - 11 * s, ground_y - 22 * s, w * 0.18 + 11 * s, ground_y), fill=(120, 124, 134, 220))
        draw_centered_text(draw, w * 0.18, ground_y + 30 * s, "YEAR 1", f_tiny, (130, 136, 150))

        # Hero stickman gazing up at his vast galaxy of 12 firsts
        draw_action_stickman(draw, w * 0.52, ground_y, scale=1.24 * s, pose="hero_stand", phase=t * 3.0, facing=1, color=(246, 248, 252), scarf_color=GOLD)

        draw_centered_text(draw, w * 0.5, h * 0.82, "Same 365 days.", f_big, (246, 248, 252))
        draw_centered_text(draw, w * 0.5, h * 0.88, "Twelve firsts.", f_big, GOLD_BRIGHT)

        img = composite_glow(img, glow, radius=18 * s)
        return add_vignette(img, 0.35)


# ---------------------------------------------------------------------------
# Storyboard Contact Sheet + 10s Draft Preview
# ---------------------------------------------------------------------------
def build_storyboard(out_path: Path) -> None:
    shots = [
        ("S01 · 0-4s · Hamster-Wheel Routine", 1.1),
        ("S02 · 4-14s · Calendar Hurricane Blur", 10.2),
        ("S03 · 14-18s · Silence (Year = Marble)", 16.0),
        ("S04 · 18-22s · Smashing the Glass Wall", 20.4),
        ("S05 · 22-38s · Twelve Firsts (Summit)", 30.5),
        ("S06 · 38-45s · 12-Orb Memory Galaxy", 42.5),
    ]
    tw, th, pad, hdr = 540, 960, 24, 56
    sheet = Image.new("RGB", (3 * tw + 4 * pad, 2 * (th + hdr) + 3 * pad + 80), (14, 16, 22))
    draw = ImageDraw.Draw(sheet)
    f_t, f_l = load_font(36, True), load_font(24, True)
    draw.text((pad, 20), "STORYBOARD V2 — VOIA-013: TWELVE FIRSTS (Cinematic Visual Metaphor · Voiceless)", font=f_t, fill=(248, 244, 236))
    for i, (lbl, ts) in enumerate(shots):
        x0 = pad + (i % 3) * (tw + pad)
        y0 = 80 + pad + (i // 3) * (th + hdr + pad)
        sheet.paste(render_frame(ts, tw, th), (x0, y0 + hdr))
        draw.rectangle((x0, y0, x0 + tw, y0 + hdr), fill=(28, 32, 42))
        draw.text((x0 + 14, y0 + 14), lbl, font=f_l, fill=GOLD_BRIGHT)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, quality=92)
    print(f"Saved V2 storyboard: {out_path}")


def build_preview_audio(wav_path: Path, dur: float = 10.0, sr: int = 44100) -> None:
    n = int(dur * sr)
    t = np.linspace(0.0, dur, n, endpoint=False)
    sig = 0.05 * np.sin(2.0 * math.pi * 110.0 * t)
    def hit(st: float, ln: float, freq: float, amp: float):
        i0, i1 = int(st * sr), min(n, int((st + ln) * sr))
        if i1 <= i0: return
        lt = np.linspace(0.0, (i1 - i0) / sr, i1 - i0, endpoint=False)
        sig[i0:i1] += amp * np.sin(2.0 * math.pi * freq * lt) * np.exp(-lt * 8.0)
    hit(0.05, 0.6, 980.0, 0.32)
    hit(0.20, 0.6, 1320.0, 0.24)
    cur, step = 4.0, 0.32
    while cur < dur - 0.1:
        hit(cur, 0.06, 360.0 + (cur - 4.0) * 55.0, 0.20)
        cur += step
        step = max(0.07, step * 0.89)
    pcm = (np.clip(sig, -0.95, 0.95) * 32767.0).astype(np.int16)
    wav_path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes(pcm.tobytes())


def render_video(out_mp4: Path, dur: float, w: int, h: int, fps: int, crf: int, preview_audio: bool = False) -> None:
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    wav = out_mp4.with_suffix(".wav")
    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-vcodec", "rawvideo", "-s", f"{w}x{h}", "-pix_fmt", "rgb24", "-r", str(fps), "-i", "-"]
    if preview_audio:
        build_preview_audio(wav, dur)
        cmd += ["-i", str(wav), "-c:a", "aac", "-b:a", "96k", "-shortest"]
    cmd += ["-c:v", "libx264", "-preset", "veryfast" if crf >= 24 else "slow", "-crf", str(crf), "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out_mp4)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    assert proc.stdin is not None
    for f in range(int(round(dur * fps))):
        proc.stdin.write(render_frame(f / fps, w, h).tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError("FFmpeg failed")
    if preview_audio and wav.exists():
        wav.unlink()
    print(f"Rendered V2 video: {out_mp4}")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--storyboard", action="store_true")
    p.add_argument("--preview10", action="store_true")
    p.add_argument("--full", action="store_true")
    a = p.parse_args()
    proj = Path(__file__).resolve().parents[1]
    if a.storyboard:
        build_storyboard(proj / "03_storyboard" / "storyboard_sheet.png")
    if a.preview10:
        render_video(proj / "09_video_generation" / "out" / "twelve_firsts_preview_10s_lq.mp4", 10.0, 540, 960, 24, 28, True)
    if a.full:
        render_video(proj / "09_video_generation" / "out" / "twelve_firsts_60fps_silent.mp4", 45.0, 1080, 1920, 60, 16, False)


if __name__ == "__main__":
    main()
