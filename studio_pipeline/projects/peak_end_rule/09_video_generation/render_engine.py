"""Cinematic Procedural 3D-Perspective Stickman Renderer for `peak_end_rule` (VOIA-018) — V2 OVERHAUL.
No bar charts. Real 3D perspective environments & high-stakes visual drama:
  S01 (0-5s)    : Infinite 3D perspective dark museum corridor of 365 floating glowing glass memory frames + volumetric light
  S02 (5-12.5s) : A sweeping wave of darkness SHATTERS 95% of the memory frames into falling ash — only 2 giant monoliths survive (PEAK & END)
  S03 (12.5-22s): Dramatic split-screen golden staircase climb — at Step 12, Person A's step violently CRACKS into a crimson abyss while Person B reaches a golden sunrise
  S04 (22-25.5s): Silence Beat — A towering crimson storm engulfs Person A's entire staircase behind him vs a radiant golden halo over Person B
  S05 (25.5-34s): Show-Then-Name (`THE PEAK-END RULE`) — Hero stands at the edge of a dark chasm staring at one floating unlit glass step: #365
  S06 (34-42s)  : Hero LEAPS onto #365 — igniting a massive molten-gold shockwave that blasts backward down the entire 3D corridor!
"""

from __future__ import annotations

import argparse
import math
import os
import subprocess
import wave
from pathlib import Path
from typing import Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# ---------------------------------------------------------------------------
# Palette & Helpers
# ---------------------------------------------------------------------------
HERO_WHITE = (246, 248, 255)
GOLD = (248, 184, 54)
GOLD_BRIGHT = (255, 226, 134)
CRIMSON = (232, 54, 78)
CRIMSON_DARK = (92, 16, 28)
CYAN_GLASS = (118, 178, 232)
MUTED = (156, 166, 188)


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


_VIG_CACHE = {}


def add_vignette(img: Image.Image, strength: float = 0.50) -> Image.Image:
    w, h = img.size
    key = (w, h, round(strength, 2))
    mask = _VIG_CACHE.get(key)
    if mask is None:
        yy, xx = np.ogrid[:h, :w]
        nx = (xx - w * 0.5) / (w * 0.55)
        ny = (yy - h * 0.5) / (h * 0.55)
        r2 = np.clip(nx * nx + ny * ny, 0.0, 2.2)
        mask = (1.0 - strength * np.clip((r2 - 0.30) / 1.4, 0.0, 1.0)).astype(np.float32)[:, :, None]
        _VIG_CACHE[key] = mask
    arr = np.asarray(img, dtype=np.float32) * mask
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")


def composite_glow(base: Image.Image, glow_layer: Image.Image, radius: float) -> Image.Image:
    w, h = base.size
    small = glow_layer.resize((max(1, w // 4), max(1, h // 4)), Image.Resampling.BILINEAR)
    blurred = small.filter(ImageFilter.GaussianBlur(radius=max(1.0, radius / 4.0))).resize((w, h), Image.Resampling.BILINEAR)
    out = base.convert("RGBA")
    out.alpha_composite(blurred)
    out.alpha_composite(glow_layer)
    return out.convert("RGB")


# ---------------------------------------------------------------------------
# 2-Bone IK Glowing Stickman with Action Poses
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


def draw_hero(
    draw: ImageDraw.ImageDraw,
    glow_draw: ImageDraw.ImageDraw,
    x: float,
    ground_y: float,
    scale: float = 1.0,
    pose: str = "walk",
    phase: float = 0.0,
    facing: int = 1,
    aura: Tuple[int, int, int] = GOLD,
) -> None:
    f = float(facing)
    thigh, shin = 54.0 * scale, 54.0 * scale
    torso = 78.0 * scale
    u_arm, f_arm = 42.0 * scale, 40.0 * scale
    hr = 23.0 * scale
    st = max(3.5, 7.2 * scale)

    if pose == "walk":
        strd = 38.0 * scale
        lf = (x + math.cos(phase) * strd * f, ground_y - max(0.0, math.sin(phase)) * 20.0 * scale)
        rf = (x + math.cos(phase + math.pi) * strd * f, ground_y - max(0.0, math.sin(phase + math.pi)) * 20.0 * scale)
        pelvis = (x, ground_y - 96.0 * scale - abs(math.sin(phase)) * 8.0 * scale)
        lean = 0.14 * f
        sw = math.cos(phase) * 32.0 * scale
        lh_o, rh_o = (-sw * f, 54.0 * scale), (sw * f, 54.0 * scale)
    elif pose == "fall":
        pelvis = (x, ground_y - 60.0 * scale)
        lean = -0.52 * f
        lf = (x - 40.0 * scale * f, ground_y + 18.0 * scale)
        rf = (x + 36.0 * scale * f, ground_y + 28.0 * scale)
        lh_o, rh_o = (-46.0 * scale * f, -38.0 * scale), (52.0 * scale * f, -46.0 * scale)
    elif pose == "leap":
        pelvis = (x, ground_y - 115.0 * scale)
        lean = 0.36 * f
        lf = (x - 58.0 * scale * f, ground_y - 28.0 * scale)
        rf = (x + 54.0 * scale * f, ground_y - 18.0 * scale)
        lh_o, rh_o = (-42.0 * scale * f, -22.0 * scale), (64.0 * scale * f, -28.0 * scale)
    elif pose == "kneel":
        pelvis = (x, ground_y - 54.0 * scale)
        lean = 0.55 * f
        lf = (x - 36.0 * scale * f, ground_y)
        rf = (x + 24.0 * scale * f, ground_y)
        lh_o, rh_o = (26.0 * scale * f, 44.0 * scale), (38.0 * scale * f, 42.0 * scale)
    else:  # stand_edge
        pelvis = (x, ground_y - 98.0 * scale)
        lean = 0.08 * f
        lf = (x - 18.0 * scale * f, ground_y)
        rf = (x + 22.0 * scale * f, ground_y)
        lh_o, rh_o = (-16.0 * scale * f, 58.0 * scale), (22.0 * scale * f, 52.0 * scale)

    neck = (pelvis[0] + math.sin(lean) * torso, pelvis[1] - math.cos(lean) * torso)
    head = (neck[0] + math.sin(lean) * (hr + 8.0 * scale), neck[1] - math.cos(lean) * (hr + 8.0 * scale))
    sh = (neck[0], neck[1] + 9.0 * scale)
    lh, rh = (sh[0] + lh_o[0], sh[1] + lh_o[1]), (sh[0] + rh_o[0], sh[1] + rh_o[1])

    kb = -1.0 if facing > 0 else 1.0
    eb = 1.0 if facing > 0 else -1.0
    lk, rk = solve_ik(pelvis, lf, thigh, shin, kb), solve_ik(pelvis, rf, thigh, shin, kb)
    le, re = solve_ik(sh, lh, u_arm, f_arm, eb), solve_ik(sh, rh, u_arm, f_arm, eb)

    # Real Gaussian-blurred rim glow behind hero
    glow_draw.ellipse((pelvis[0] - 58 * scale, pelvis[1] - 120 * scale, pelvis[0] + 58 * scale, pelvis[1] + 45 * scale), fill=(*aura, 115))

    bc = (176, 184, 204, 255)
    fc = (*HERO_WHITE, 255)
    capsule(draw, pelvis, lk, st * 0.9, bc); capsule(draw, lk, lf, st * 0.85, bc)
    capsule(draw, sh, le, st * 0.82, bc); capsule(draw, le, lh, st * 0.76, bc)
    capsule(draw, pelvis, neck, st * 1.15, fc)
    draw.ellipse((head[0] - hr, head[1] - hr, head[0] + hr, head[1] + hr), fill=fc)
    capsule(draw, pelvis, rk, st * 0.95, fc); capsule(draw, rk, rf, st * 0.88, fc)
    capsule(draw, sh, re, st * 0.85, fc); capsule(draw, re, rh, st * 0.78, fc)


def draw_caption(draw: ImageDraw.ImageDraw, w: int, h: int, s: float, text: str, font: ImageFont.FreeTypeFont, col: Tuple[int, int, int] = HERO_WHITE) -> None:
    cy = h * 0.85
    draw_centered_text(draw, w * 0.5 + 2 * s, cy + 3 * s, text, font, (0, 0, 0, 210))
    draw_centered_text(draw, w * 0.5, cy, text, font, (*col, 255))


# ---------------------------------------------------------------------------
# 3D Perspective Corridor Helper
# ---------------------------------------------------------------------------
def draw_3d_corridor(draw: ImageDraw.ImageDraw, glow_draw: ImageDraw.ImageDraw, w: int, h: int, s: float, z_shift: float, lit_mode: str = "all", wave_z: float = 0.0) -> None:
    vp_x, vp_y = w * 0.5, h * 0.44
    # Perspective floor lines radiating from vanishing point
    for k in range(-6, 7):
        bx = vp_x + k * 210 * s
        col = (*GOLD, 90) if lit_mode == "molten" else (78, 92, 122, 90)
        draw.line((vp_x, vp_y, bx, h), fill=col, width=max(1, int(2 * s)))

    # Floating 3D glass memory frames lining left & right walls in perspective depth
    for i in range(14, 0, -1):
        z = (i * 0.22 - (z_shift % 0.22))
        if z < 0.12:
            continue
        persp = 1.0 / z
        fw = 125.0 * s * persp * 0.45
        fh = 210.0 * s * persp * 0.45
        wall_x = 240.0 * s * persp * 0.55

        for side in (-1, 1):
            fx = vp_x + side * wall_x
            fy = vp_y + 18.0 * s * persp * 0.35
            is_peak = (i == 6 and side == 1)
            is_end = (i == 2 and side == -1)

            if lit_mode == "shatter":
                shattered = z > wave_z
                if is_peak:
                    glow_draw.rounded_rectangle((fx - fw * 0.7, fy - fh * 0.7, fx + fw * 0.7, fy + fh * 0.7), radius=8 * s, fill=(*GOLD, 165))
                    draw.rounded_rectangle((fx - fw * 0.55, fy - fh * 0.55, fx + fw * 0.55, fy + fh * 0.55), radius=6 * s, fill=(*GOLD_BRIGHT, 240))
                elif is_end:
                    glow_draw.rounded_rectangle((fx - fw * 0.7, fy - fh * 0.7, fx + fw * 0.7, fy + fh * 0.7), radius=8 * s, fill=(*GOLD_BRIGHT, 185))
                    draw.rounded_rectangle((fx - fw * 0.55, fy - fh * 0.55, fx + fw * 0.55, fy + fh * 0.55), radius=6 * s, fill=(*HERO_WHITE, 245))
                elif shattered:
                    # Falling ash shards instead of intact frame
                    for sh in range(4):
                        sx = fx + (sh - 1.5) * fw * 0.35
                        sy = fy + fh * 0.45 + sh * 18 * s
                        draw.polygon([(sx, sy), (sx + 10 * s, sy + 6 * s), (sx - 6 * s, sy + 14 * s)], fill=(96, 104, 124, 140))
                else:
                    draw.rounded_rectangle((fx - fw * 0.5, fy - fh * 0.5, fx + fw * 0.5, fy + fh * 0.5), radius=6 * s, outline=(*CYAN_GLASS, 140), fill=(42, 56, 82, 95), width=max(1, int(2 * s)))
            elif lit_mode == "molten":
                lit = z <= wave_z
                col = GOLD_BRIGHT if lit else (52, 60, 78)
                if lit:
                    glow_draw.rounded_rectangle((fx - fw * 0.6, fy - fh * 0.6, fx + fw * 0.6, fy + fh * 0.6), radius=6 * s, fill=(*GOLD, 130))
                draw.rounded_rectangle((fx - fw * 0.5, fy - fh * 0.5, fx + fw * 0.5, fy + fh * 0.5), radius=6 * s, outline=(*col, 220), fill=(col[0], col[1], col[2], 140 if lit else 50), width=max(1, int(2 * s)))
            else:
                # Luminous glass memory hall
                al = int(clamp(230 - z * 55, 35, 220))
                glow_draw.rounded_rectangle((fx - fw * 0.55, fy - fh * 0.55, fx + fw * 0.55, fy + fh * 0.55), radius=6 * s, outline=(*CYAN_GLASS, al // 2), width=max(2, int(3 * s)))
                draw.rounded_rectangle((fx - fw * 0.5, fy - fh * 0.5, fx + fw * 0.5, fy + fh * 0.5), radius=6 * s, fill=(44, 62, 92, al // 2), outline=(*CYAN_GLASS, al), width=max(1, int(2 * s)))


# ---------------------------------------------------------------------------
# Main Frame Renderer (t in [0, 42])
# ---------------------------------------------------------------------------
def render_frame(t: float, w: int = 1080, h: int = 1920) -> Image.Image:
    s = w / 1080.0
    f_huge = load_font(int(64 * s), bold=True)
    f_cap = load_font(int(48 * s), bold=True)
    f_med = load_font(int(36 * s), bold=True)
    f_tiny = load_font(int(24 * s), bold=True)

    # ------------------------------------------------------------------
    # S01 (0-5s): 3D Perspective Corridor of 365 Floating Glass Memories
    # ------------------------------------------------------------------
    if t < 5.0:
        img = make_gradient_bg(w, h, (8, 12, 24), (20, 28, 48))
        glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        draw = ImageDraw.Draw(img, "RGBA")

        # Volumetric portal light at vanishing point
        gd.ellipse((w * 0.34, h * 0.28, w * 0.66, h * 0.60), fill=(118, 178, 232, 110))
        draw_3d_corridor(draw, gd, w, h, s, z_shift=t * 0.12, lit_mode="all")

        # Floating dust motes
        rng = np.random.default_rng(11)
        for k in range(36):
            px = (rng.uniform(0, w) + math.sin(t + k) * 20 * s) % w
            py = (rng.uniform(0, h) - t * 28 * s) % h
            draw.ellipse((px - 3 * s, py - 3 * s, px + 3 * s, py + 3 * s), fill=(210, 230, 255, 160))

        draw_hero(draw, gd, w * 0.5, h * 0.75, scale=1.22 * s, pose="walk", phase=t * 4.5, facing=1, aura=CYAN_GLASS)
        draw_centered_text(draw, w * 0.5, h * 0.11, "365 MEMORIES", f_med, (*CYAN_GLASS, 230))
        draw_caption(draw, w, h, s, "You don't remember your year.", f_cap)
        img = composite_glow(img, glow, radius=16 * s)
        return add_vignette(img, 0.45)

    # ------------------------------------------------------------------
    # S02 (5-12.5s): Darkness Shatters 95% of Frames -> Only PEAK & END
    # ------------------------------------------------------------------
    elif t < 12.5:
        u = clamp((t - 5.0) / 7.5)
        img = make_gradient_bg(w, h, (6, 8, 14), (16, 18, 28))
        glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        draw = ImageDraw.Draw(img, "RGBA")

        wave_z = lerp(3.2, 0.15, ease_in_out_sine(u))
        draw_3d_corridor(draw, gd, w, h, s, z_shift=0.60, lit_mode="shatter", wave_z=wave_z)

        # Callout labels on the two surviving monoliths
        if u > 0.45:
            draw_centered_text(draw, w * 0.74, h * 0.30, "THE PEAK", f_tiny, (*GOLD_BRIGHT, 255))
        if u > 0.75:
            draw_centered_text(draw, w * 0.24, h * 0.40, "THE END", f_tiny, (*HERO_WHITE, 255))

        draw_hero(draw, gd, w * 0.5, h * 0.75, scale=1.22 * s, pose="stand_edge", facing=1, aura=GOLD)
        draw_caption(draw, w, h, s, "Your brain shatters the middle.", f_cap)
        img = composite_glow(img, glow, radius=18 * s)
        return add_vignette(img, 0.55)

    # ------------------------------------------------------------------
    # S03 (12.5-22s): Split-Screen Golden Staircase vs Collapsing Step 12
    # ------------------------------------------------------------------
    elif t < 22.0:
        u = clamp((t - 12.5) / 9.5)
        crash_u = clamp((u - 0.62) / 0.38)
        shake = math.sin(t * 60.0) * 12.0 * s * (1.0 - crash_u) if crash_u > 0 else 0.0

        img = make_gradient_bg(w, h, (14, 16, 26), (26, 24, 38))
        glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        draw = ImageDraw.Draw(img, "RGBA")

        # Vertical split divider
        draw.line((w * 0.5, h * 0.12, w * 0.5, h * 0.78), fill=(110, 118, 138, 190), width=max(2, int(3 * s)))
        draw_centered_text(draw, w * 0.25, h * 0.14, "PERSON A", f_med, (*CRIMSON, 255))
        draw_centered_text(draw, w * 0.75, h * 0.14, "PERSON B", f_med, (*GOLD_BRIGHT, 255))

        # Left side: 11 golden stairs -> Step 12 violently SHATTERS into crimson pit!
        for k in range(8):
            sx = w * 0.06 + k * 48 * s + shake
            sy = h * 0.74 - k * 44 * s
            if k == 7 and crash_u > 0:
                # Broken crimson falling step!
                drop = crash_u * 180 * s
                gd.rectangle((sx - 10 * s, sy + drop - 10 * s, sx + 56 * s, sy + drop + 26 * s), fill=(*CRIMSON, 180))
                draw.polygon([(sx, sy + drop), (sx + 48 * s, sy + drop + 12 * s), (sx + 38 * s, sy + drop + 26 * s), (sx - 4 * s, sy + drop + 14 * s)], fill=(*CRIMSON, 255))
            else:
                draw.rounded_rectangle((sx, sy, sx + 48 * s, sy + 16 * s), radius=4 * s, fill=(*GOLD, 225))

        # Right side: 11 golden stairs -> Step 12 radiant golden summit!
        for k in range(8):
            sx = w * 0.55 + k * 48 * s
            sy = h * 0.74 - k * 44 * s
            if k == 7:
                gd.ellipse((sx - 20 * s, sy - 60 * s, sx + 74 * s, sy + 34 * s), fill=(*GOLD_BRIGHT, 165))
            draw.rounded_rectangle((sx, sy, sx + 48 * s, sy + 16 * s), radius=4 * s, fill=(*(GOLD_BRIGHT if k == 7 else GOLD), 240))

        # Characters climbing & dramatic crash on left
        if crash_u > 0:
            draw_hero(draw, gd, w * 0.40 + shake, h * 0.44 + crash_u * 195 * s, scale=0.88 * s, pose="fall", facing=1, aura=CRIMSON)
        else:
            cu = u / 0.62
            draw_hero(draw, gd, lerp(w * 0.12, w * 0.39, cu), lerp(h * 0.72, h * 0.43, cu), scale=0.88 * s, pose="walk", phase=t * 8.0, facing=1, aura=GOLD)

        cu_r = min(1.0, u / 0.72)
        draw_hero(draw, gd, lerp(w * 0.60, w * 0.89, cu_r), lerp(h * 0.72, h * 0.43, cu_r), scale=0.88 * s, pose="stand_edge" if cu_r >= 1.0 else "walk", phase=t * 8.0, facing=1, aura=GOLD_BRIGHT)

        draw_caption(draw, w, h, s, "11 golden months. 1 final step.", f_cap)
        img = composite_glow(img, glow, radius=16 * s)
        return add_vignette(img, 0.42)

    # ------------------------------------------------------------------
    # S04 (22-25.5s): Silence Beat — Crimson Storm vs Golden Halo
    # ------------------------------------------------------------------
    elif t < 25.5:
        img = make_gradient_bg(w, h, (10, 12, 18), (18, 20, 30))
        glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        draw = ImageDraw.Draw(img, "RGBA")

        # Left crimson storm engulfing Person A
        gd.ellipse((-w * 0.1, h * 0.18, w * 0.56, h * 0.74), fill=(*CRIMSON, 130))
        # Right radiant golden sunrise engulfing Person B
        gd.ellipse((w * 0.44, h * 0.18, w * 1.1, h * 0.74), fill=(*GOLD, 145))

        draw.line((w * 0.5, h * 0.10, w * 0.5, h * 0.82), fill=(120, 126, 144, 170), width=max(2, int(3 * s)))
        ground_y = h * 0.72
        draw.line((w * 0.06, ground_y, w * 0.46, ground_y), fill=(*CRIMSON, 200), width=max(2, int(4 * s)))
        draw.line((w * 0.54, ground_y, w * 0.94, ground_y), fill=(*GOLD_BRIGHT, 220), width=max(2, int(4 * s)))

        draw_hero(draw, gd, w * 0.25, ground_y, scale=1.08 * s, pose="kneel", facing=1, aura=CRIMSON)
        draw_hero(draw, gd, w * 0.75, ground_y, scale=1.08 * s, pose="stand_edge", facing=1, aura=GOLD_BRIGHT)

        draw_centered_text(draw, w * 0.25, h * 0.30, "REMEMBERED AS", f_tiny, (255, 185, 195))
        draw_centered_text(draw, w * 0.25, h * 0.35, "A FAILURE", f_med, (*HERO_WHITE, 255))
        draw_centered_text(draw, w * 0.75, h * 0.30, "REMEMBERED AS", f_tiny, (255, 240, 190))
        draw_centered_text(draw, w * 0.75, h * 0.35, "A TRIUMPH", f_med, (*GOLD_BRIGHT, 255))

        img = composite_glow(img, glow, radius=24 * s)
        return add_vignette(img, 0.45)

    # ------------------------------------------------------------------
    # S05 (25.5-34s): Show-Then-Name — Edge of the Chasm before #365
    # ------------------------------------------------------------------
    elif t < 34.0:
        u = clamp((t - 25.5) / 8.5)
        img = make_gradient_bg(w, h, (10, 14, 24), (20, 26, 42))
        glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        draw = ImageDraw.Draw(img, "RGBA")

        # Title badge with golden rim glow
        gd.rounded_rectangle((w * 0.12, h * 0.11, w * 0.88, h * 0.23), radius=20 * s, outline=(*GOLD, 160), width=max(3, int(6 * s)))
        draw.rounded_rectangle((w * 0.12, h * 0.11, w * 0.88, h * 0.23), radius=20 * s, fill=(18, 22, 34, 235), outline=(*GOLD_BRIGHT, 245), width=max(2, int(3 * s)))
        draw_centered_text(draw, w * 0.5, h * 0.155, "THE PEAK-END RULE", f_med, (*GOLD_BRIGHT, 255))
        draw_centered_text(draw, w * 0.5, h * 0.20, "DANIEL KAHNEMAN · 1993", f_tiny, (*MUTED, 230))

        # Left cliff ledge (Day 364) + dark chasm + floating unlit glass bridge tile (#365)
        ground_y = h * 0.68
        draw.polygon([(0, ground_y), (w * 0.44, ground_y), (w * 0.36, h), (0, h)], fill=(28, 34, 48, 255))
        draw.line((0, ground_y, w * 0.44, ground_y), fill=(115, 128, 156, 220), width=max(2, int(4 * s)))

        # Floating glowing glass tile #365 across the chasm
        pulse = 0.65 + 0.35 * math.sin(t * 5.0)
        tx, ty = w * 0.76, ground_y - 12 * s
        gd.rounded_rectangle((tx - 95 * s, ty - 28 * s, tx + 95 * s, ty + 28 * s), radius=10 * s, fill=(*GOLD, int(140 * pulse)))
        draw.rounded_rectangle((tx - 82 * s, ty - 16 * s, tx + 82 * s, ty + 16 * s), radius=8 * s, fill=(255, 235, 165, 210), outline=(*HERO_WHITE, 255), width=max(2, int(3 * s)))
        draw_centered_text(draw, tx, ty - 54 * s, "DAY 365", f_tiny, (*GOLD_BRIGHT, 255))

        draw_hero(draw, gd, lerp(w * 0.18, w * 0.38, ease_out_cubic(u)), ground_y, scale=1.22 * s, pose="stand_edge", facing=1, aura=GOLD)
        draw_caption(draw, w, h, s, "Choose your final tile.", f_cap)
        img = composite_glow(img, glow, radius=18 * s)
        return add_vignette(img, 0.48)

    # ------------------------------------------------------------------
    # S06 (34-42s): Payoff — Leaping onto #365 Blasts Molten Gold Backward!
    # ------------------------------------------------------------------
    else:
        u = clamp((t - 34.0) / 8.0)
        img = make_gradient_bg(w, h, (18, 16, 26), (48, 36, 22))
        glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        draw = ImageDraw.Draw(img, "RGBA")

        wave_z = lerp(0.15, 3.6, ease_out_cubic(u))
        draw_3d_corridor(draw, gd, w, h, s, z_shift=0.60, lit_mode="molten", wave_z=wave_z)

        # Massive expanding golden shockwave rings from his landing
        cx, cy = w * 0.5, h * 0.68
        for ring in range(2):
            ru = clamp(u * 1.4 - ring * 0.2)
            if 0 < ru < 1.0:
                rr = lerp(40 * s, 760 * s, ease_out_cubic(ru))
                gd.ellipse((cx - rr, cy - rr * 0.48, cx + rr, cy + rr * 0.48), outline=(*GOLD_BRIGHT, int(220 * (1.0 - ru))), width=max(4, int(12 * s)))

        pose = "leap" if u < 0.28 else "stand_edge"
        draw_hero(draw, gd, cx, h * 0.74 - (60 * s * math.sin((u / 0.28) * math.pi) if u < 0.28 else 0.0), scale=1.25 * s, pose=pose, facing=1, aura=GOLD_BRIGHT)
        draw_caption(draw, w, h, s, "End it well.", f_huge, col=GOLD_BRIGHT)

        img = composite_glow(img, glow, radius=20 * s)
        return add_vignette(img, 0.35)


# ---------------------------------------------------------------------------
# Storyboard Contact Sheet + 10s Draft Preview
# ---------------------------------------------------------------------------
def build_storyboard(out_path: Path) -> None:
    shots = [
        ("S01 · 0-5s · 3D Glass Memory Hall", 2.2),
        ("S02 · 5-12.5s · Shattering to Peak & End", 11.2),
        ("S03 · 12.5-22s · Collapsing Step 12", 20.2),
        ("S04 · 22-25.5s · Storm vs Golden Halo", 23.8),
        ("S05 · 25.5-34s · Edge of Chasm (#365)", 31.5),
        ("S06 · 34-42s · Molten Gold Shockwave", 37.8),
    ]
    tw, th, pad, hdr = 540, 960, 24, 56
    sheet = Image.new("RGB", (3 * tw + 4 * pad, 2 * (th + hdr) + 3 * pad + 80), (10, 12, 18))
    draw = ImageDraw.Draw(sheet)
    f_t, f_l = load_font(36, True), load_font(24, True)
    draw.text((pad, 20), "STORYBOARD V2 — VOIA-018: THE PEAK-END RULE (3D Corridor & Staircase Drama)", font=f_t, fill=HERO_WHITE)
    for i, (lbl, ts) in enumerate(shots):
        x0 = pad + (i % 3) * (tw + pad)
        y0 = 80 + pad + (i // 3) * (th + hdr + pad)
        sheet.paste(render_frame(ts, tw, th), (x0, y0 + hdr))
        draw.rectangle((x0, y0, x0 + tw, y0 + hdr), fill=(22, 26, 38))
        draw.text((x0 + 14, y0 + 14), lbl, font=f_l, fill=GOLD_BRIGHT)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, quality=92)
    print(f"Saved V2 storyboard: {out_path}")


def build_preview_audio(wav_path: Path, dur: float = 10.0, sr: int = 44100) -> None:
    n = int(dur * sr)
    t = np.linspace(0.0, dur, n, endpoint=False)
    sig = 0.08 * np.sin(2.0 * math.pi * 92.5 * t) + 0.05 * np.sin(2.0 * math.pi * 138.6 * t)
    sig *= np.minimum(1.0, t / 0.5)
    # Glass shatter noise burst at 5.2s
    i0, i1 = int(5.2 * sr), min(n, int(6.2 * sr))
    rng = np.random.default_rng(3)
    lt = np.linspace(0.0, (i1 - i0) / sr, i1 - i0, endpoint=False)
    sig[i0:i1] += 0.24 * rng.normal(0.0, 1.0, i1 - i0) * np.exp(-lt * 5.0)
    # Chimes at Peak & End reveals
    for st, fr in [(0.2, 523.25), (7.6, 659.25), (8.9, 880.0)]:
        j0, j1 = int(st * sr), min(n, int((st + 1.2) * sr))
        lt2 = np.linspace(0.0, (j1 - j0) / sr, j1 - j0, endpoint=False)
        sig[j0:j1] += 0.22 * np.sin(2.0 * math.pi * fr * lt2) * np.exp(-lt2 * 3.5)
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
        render_video(proj / "09_video_generation" / "out" / "peak_end_rule_preview_10s_lq.mp4", 10.0, 540, 960, 24, 28, True)
    if a.full:
        render_video(proj / "09_video_generation" / "out" / "peak_end_rule_60fps_silent.mp4", 42.0, 1080, 1920, 60, 16, False)


if __name__ == "__main__":
    main()
