"""2D minimalist stickman cinema renderer for WRONG TRAIN (PRJ-WRONG-TRAIN).

Specs:
  1080x1920 (9:16 vertical), 30 FPS, 52.0s (1,560 frames), H.264 (avc1) yuv420p bt709.
  Strictly 100% NO-VO / NO-MOUTH visual storytelling.
  Modes:
    --previews : writes out/wt_characters_sheet.png, out/wt_all_18_shots.png, out/wt_motion_strips.png
    --render   : renders out/wrong_train_silent.mp4 (streaming raw RGB to ffmpeg libx264 CRF 18)
"""

import argparse
import math
import multiprocessing as mp
import os
import subprocess
import sys
import time
from functools import lru_cache
from typing import List, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
if BASE not in sys.path:
    sys.path.insert(0, BASE)

from wt_chars import INK, _lerp, _lerp_rgb, draw_her, draw_him, draw_suitcase

W, H = 1080, 1920
FPS = 30
DURATION = 52.0
TOTAL_FRAMES = int(round(DURATION * FPS))
OUT_DIR = os.path.join(BASE, "out")
os.makedirs(OUT_DIR, exist_ok=True)

# Fonts verified on Windows host
WIN_FONTS = r"C:\Windows\Fonts"
F_ENV = os.path.join(WIN_FONTS, "bahnschrift.ttf")
F_HIM = os.path.join(WIN_FONTS, "segoeuib.ttf")
F_HER = os.path.join(WIN_FONTS, "trebucbd.ttf")
F_HER_LIGHT = os.path.join(WIN_FONTS, "trebuc.ttf")
F_THOUGHT = os.path.join(WIN_FONTS, "georgiai.ttf")
F_SUB = os.path.join(WIN_FONTS, "segoeprb.ttf")


@lru_cache(maxsize=256)
def _font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, max(8, int(size)))


def _clamp01(x: float) -> float:
    return 0.0 if x < 0.0 else (1.0 if x > 1.0 else x)


def _ease_out_cubic(t: float) -> float:
    t = _clamp01(t)
    return 1.0 - (1.0 - t) ** 3


def _ease_in_out(t: float) -> float:
    t = _clamp01(t)
    return t * t * (3.0 - 2.0 * t)


def _ease_out_back(t: float) -> float:
    t = _clamp01(t)
    c1 = 1.70158
    c3 = c1 + 1.0
    return 1.0 + c3 * (t - 1.0) ** 3 + c1 * (t - 1.0) ** 2


# ---------------------------------------------------------------------------
# Pre-baked tactile pastel watercolor + cellulose paper-grain backgrounds
# ---------------------------------------------------------------------------
def _make_bg(top_rgb, mid_rgb, bot_rgb, blob_rgb=None, seed=1, grain=5.5) -> Image.Image:
    y = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]
    t1 = np.clip(y / 0.55, 0.0, 1.0)
    t2 = np.clip((y - 0.55) / 0.45, 0.0, 1.0)
    arr = np.zeros((H, W, 3), dtype=np.float32)
    for c in range(3):
        upper = top_rgb[c] * (1.0 - t1) + mid_rgb[c] * t1
        lower = mid_rgb[c] * (1.0 - t2) + bot_rgb[c] * t2
        arr[:, :, c] = np.where(y <= 0.55, upper, lower)

    rng = np.random.default_rng(seed)
    # Soft organic watercolor wash blobs
    if blob_rgb is not None:
        yy, xx = np.mgrid[0:H:4, 0:W:4]
        wash = np.zeros((H // 4, W // 4), dtype=np.float32)
        for _ in range(4):
            cx = rng.uniform(0.15, 0.85) * (W / 4.0)
            cy = rng.uniform(0.12, 0.78) * (H / 4.0)
            rx = rng.uniform(0.28, 0.52) * (W / 4.0)
            ry = rng.uniform(0.14, 0.30) * (H / 4.0)
            d2 = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
            wash += np.exp(-d2 * 1.45) * rng.uniform(0.14, 0.28)
        wash = np.clip(wash, 0.0, 0.48)
        wash_img = Image.fromarray((wash * 255).astype(np.uint8), "L").resize((W, H), Image.BILINEAR)
        wa = np.asarray(wash_img, dtype=np.float32)[:, :, None] / 255.0
        for c in range(3):
            arr[:, :, c] = arr[:, :, c] * (1.0 - wa[:, :, 0]) + blob_rgb[c] * wa[:, :, 0]

    # Subtle cellulose paper-grain texture
    n_low = rng.normal(0.0, grain, (H // 2, W // 2, 1)).astype(np.float32)
    n_img = np.asarray(
        Image.fromarray(np.clip(128 + n_low[:, :, 0] * 4.0, 0, 255).astype(np.uint8), "L").resize((W, H), Image.BILINEAR),
        dtype=np.float32,
    )
    n_val = (n_img - 128.0) / 4.0
    arr = np.clip(arr + n_val[:, :, None], 0, 255).astype(np.uint8)
    return Image.fromarray(arr, "RGB").convert("RGBA")


_BGS = {}


def _get_bg(name: str) -> Image.Image:
    if name not in _BGS:
        presets = {
            "indigo": ((35, 40, 54), (27, 32, 45), (22, 26, 36), (52, 62, 86), 11),
            "pink": ((251, 228, 236), (255, 246, 232), (244, 184, 204), (255, 214, 224), 22),
            "lavender": ((223, 213, 226), (212, 204, 218), (199, 189, 203), (168, 199, 214), 33),
            "grey": ((194, 198, 206), (178, 184, 194), (158, 165, 178), (216, 223, 230), 44),
            "tunnel": ((107, 117, 134), (74, 82, 96), (52, 59, 75), (91, 101, 118), 55),
            "sunrise": ((207, 232, 248), (255, 217, 184), (247, 178, 142), (255, 239, 210), 66),
            "split": ((27, 32, 45), (22, 26, 36), (19, 23, 34), (42, 48, 66), 77),
        }
        top, mid, bot, blob, seed = presets[name]
        _BGS[name] = _make_bg(top, mid, bot, blob, seed=seed)
    return _BGS[name].copy()


# ---------------------------------------------------------------------------
# Vector Icon & Typography Helpers (ZERO Unicode emoji / missing glyph risk!)
# ---------------------------------------------------------------------------
def _draw_heart(d: ImageDraw.ImageDraw, cx: float, cy: float, size: float, fill, outline=INK, alpha=255):
    pts = []
    for i in range(40):
        th = (i / 40.0) * math.tau
        px = 16 * (math.sin(th) ** 3)
        py = -(13 * math.cos(th) - 5 * math.cos(2 * th) - 2 * math.cos(3 * th) - math.cos(4 * th))
        pts.append((cx + px * size / 18.0, cy + py * size / 18.0))
    d.polygon(pts, fill=(*fill, alpha), outline=(*outline, alpha), width=max(2, int(size * 0.12)))


def _draw_right_arrow(d: ImageDraw.ImageDraw, x0: float, y: float, length: float, color, width=6, alpha=255):
    c = (*color, alpha)
    x1 = x0 + length
    d.line([(x0, y), (x1, y)], fill=c, width=width)
    ah = length * 0.36
    d.line([(x1 - ah, y - ah * 0.65), (x1, y)], fill=c, width=width)
    d.line([(x1 - ah, y + ah * 0.65), (x1, y)], fill=c, width=width)


def _draw_text_center(d: ImageDraw.ImageDraw, cx: float, cy: float, text: str, font, fill, stroke_w=0, stroke_fill=INK):
    bb = d.textbbox((0, 0), text, font=font, stroke_width=stroke_w)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    d.text((cx - tw * 0.5 - bb[0], cy - th * 0.5 - bb[1]), text, font=font, fill=fill, stroke_width=stroke_w, stroke_fill=stroke_fill)


def _draw_split_flap(
    canvas: Image.Image,
    cx: float,
    cy: float,
    w: float,
    h: float,
    text: str,
    dark: bool = True,
    accent=None,
    flip_progress: float = 1.0,
    font_size: int = 44,
    trail_arrow: bool = False,
):
    d = ImageDraw.Draw(canvas, "RGBA")
    # Mounting chains/rods
    d.rectangle((cx - w * 0.36, cy - h * 0.5 - 120, cx - w * 0.36 + 8, cy - h * 0.5), fill=(*INK, 255))
    d.rectangle((cx + w * 0.36 - 8, cy - h * 0.5 - 120, cx + w * 0.36, cy - h * 0.5), fill=(*INK, 255))
    # Outer housing
    d.rounded_rectangle((cx - w * 0.5, cy - h * 0.5, cx + w * 0.5, cy + h * 0.5), radius=14,
                        fill=(30, 34, 44, 255) if dark else (246, 244, 240, 255),
                        outline=(*INK, 255), width=6)
    # Inner flap tile
    flap_h = max(8.0, (h - 20) * (0.2 + 0.8 * abs(math.cos((1.0 - _clamp01(flip_progress)) * math.pi * 0.5))))
    tile_fill = (18, 21, 28, 255) if dark else (255, 252, 246, 255)
    d.rounded_rectangle((cx - w * 0.5 + 12, cy - flap_h * 0.5, cx + w * 0.5 - 12, cy + flap_h * 0.5),
                        radius=8, fill=tile_fill, outline=(62, 68, 82, 180) if dark else (200, 194, 184, 220), width=2)
    # Split hinge seam
    d.line([(cx - w * 0.5 + 10, cy), (cx + w * 0.5 - 10, cy)], fill=(8, 10, 14, 210) if dark else (180, 174, 165, 220), width=3)

    if accent is None:
        tcol = (242, 232, 206, 255) if dark else (*INK, 255)
    else:
        tcol = (*accent, 255)

    # Render dot separator '|' cleanly as vector dots
    parts = [p.strip() for p in text.split("•")]
    f = _font(F_ENV, font_size)
    if len(parts) == 1:
        off = -24 if trail_arrow else 0
        _draw_text_center(d, cx + off, cy, text, f, tcol)
        if trail_arrow:
            bb = d.textbbox((0, 0), text, font=f)
            _draw_right_arrow(d, cx + off + (bb[2] - bb[0]) * 0.5 + 16, cy, 44, tcol[:3], width=6)
    else:
        widths = [d.textbbox((0, 0), p, font=f)[2] - d.textbbox((0, 0), p, font=f)[0] for p in parts]
        dot_gap = 38
        total_w = sum(widths) + dot_gap * (len(parts) - 1)
        px = cx - total_w * 0.5
        for idx, (p, pw) in enumerate(zip(parts, widths)):
            _draw_text_center(d, px + pw * 0.5, cy, p, f, tcol)
            px += pw
            if idx < len(parts) - 1:
                dx = px + dot_gap * 0.5
                d.ellipse((dx - 4.5, cy - 4.5, dx + 4.5, cy + 4.5), fill=tcol)
                px += dot_gap


def _draw_bubble(
    canvas: Image.Image,
    cx: float,
    cy: float,
    text: str,
    who: str = "him",
    pop: float = 1.0,
    alpha: float = 1.0,
    tail_dir: str = "down_left",
    with_heart: bool = False,
):
    if pop <= 0.02 or alpha <= 0.02:
        return
    sc = _ease_out_back(min(1.0, pop))
    a = int(_clamp01(alpha) * 255)
    d = ImageDraw.Draw(canvas, "RGBA")
    f = _font(F_HIM if who == "him" else F_HER, int((40 if who == "him" else 38) * sc))
    bb = d.textbbox((0, 0), text, font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pad_x = (36 + (34 if with_heart else 0)) * sc
    pad_y = 24 * sc
    bw, bh = tw + pad_x * 2, th + pad_y * 2
    x0, y0 = cx - bw * 0.5, cy - bh * 0.5
    x1, y1 = cx + bw * 0.5, cy + bh * 0.5

    if who == "him":
        fill = (238, 246, 255, a)
        border = (59, 130, 246, a)
        tcol = (24, 38, 66, a)
        rad = int(28 * sc)
    else:
        fill = (255, 241, 242, a)
        border = (217, 72, 87, a)
        tcol = (64, 24, 32, a)
        rad = int(18 * sc)

    # Soft shadow via alpha composite
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh, "RGBA").rounded_rectangle((x0 + 3, y0 + 6, x1 + 3, y1 + 6), radius=rad, fill=(20, 22, 29, int(38 * alpha)))
    canvas.alpha_composite(sh)
    d = ImageDraw.Draw(canvas, "RGBA")
    # Tail
    if tail_dir == "down_left":
        tail = [(x0 + 34 * sc, y1 - 3), (x0 + 18 * sc, y1 + 26 * sc), (x0 + 66 * sc, y1 - 3)]
    elif tail_dir == "down_right":
        tail = [(x1 - 34 * sc, y1 - 3), (x1 - 14 * sc, y1 + 24 * sc), (x1 - 60 * sc, y1 - 3)]
    else:
        tail = None
    if tail:
        d.polygon(tail, fill=fill, outline=border, width=max(2, int(4 * sc)))
    d.rounded_rectangle((x0, y0, x1, y1), radius=rad, fill=fill, outline=border, width=max(2, int(4.5 * sc)))
    tx_off = -18 * sc if with_heart else 0
    _draw_text_center(d, cx + tx_off, cy - 2, text, f, tcol)
    if with_heart:
        _draw_heart(d, x1 - 44 * sc, cy, 16 * sc, (225, 73, 87), outline=(180, 42, 58), alpha=a)


def _draw_typing_pill(canvas: Image.Image, cx: float, cy: float, who: str, t: float, alpha: float = 1.0):
    a = int(_clamp01(alpha) * 255)
    d = ImageDraw.Draw(canvas, "RGBA")
    fill = (238, 246, 255, a) if who == "him" else (255, 241, 242, a)
    border = (59, 130, 246, a) if who == "him" else (217, 72, 87, a)
    dot_c = (59, 130, 246, a) if who == "him" else (217, 72, 87, a)
    d.rounded_rectangle((cx - 58, cy - 28, cx + 58, cy + 28), radius=24, fill=fill, outline=border, width=4)
    for i in range(3):
        dy = math.sin(t * 7.5 - i * 1.1) * 5.0
        dr = 7.5 + max(0.0, math.sin(t * 7.5 - i * 1.1)) * 2.5
        dx = cx - 28 + i * 28
        d.ellipse((dx - dr, cy + dy - dr, dx + dr, cy + dy + dr), fill=dot_c)


def _draw_thought(canvas: Image.Image, cx: float, cy: float, text: str, t: float, alpha: float = 1.0, dark_bg: bool = True):
    """Boxless italic handwritten-feeling inner voice drifting gently near HIM's head."""
    if alpha <= 0.02:
        return
    a = int(_clamp01(alpha) * 255)
    d = ImageDraw.Draw(canvas, "RGBA")
    f = _font(F_THOUGHT, 48)
    dy = math.sin(t * 2.1) * 5.0
    fill = (240, 246, 255, a) if dark_bg else (28, 36, 52, a)
    stroke = (16, 20, 28, int(a * 0.72)) if dark_bg else (255, 252, 248, int(a * 0.65))
    _draw_text_center(d, cx, cy + dy, text, f, fill, stroke_w=4, stroke_fill=stroke)


def _draw_subtitle(canvas: Image.Image, lines: List[str], alpha: float = 1.0, y_frac: float = 0.80, dark_bg: bool = True, pulse_dot: float = -1.0):
    """Clean outlined poetic subtitle inside mobile-safe y ≈ 78–83% band (NO clunky box!)."""
    if alpha <= 0.02:
        return
    a = int(_clamp01(alpha) * 255)
    d = ImageDraw.Draw(canvas, "RGBA")
    f = _font(F_SUB, 44 if len(lines) > 1 else 48)
    lh = 62
    y0 = H * y_frac - (len(lines) - 1) * lh * 0.5
    fill = (252, 250, 246, a) if dark_bg else (24, 28, 38, a)
    stroke = (16, 18, 26, a) if dark_bg else (255, 248, 240, int(a * 0.92))
    for i, ln in enumerate(lines):
        cy = y0 + i * lh
        if pulse_dot >= 0.0 and i == len(lines) - 1:
            bb = d.textbbox((0, 0), ln, font=f, stroke_width=5)
            tw = bb[2] - bb[0]
            _draw_text_center(d, W * 0.5 - 18, cy, ln, f, fill, stroke_w=5, stroke_fill=stroke)
            dot_a = int((0.35 + 0.65 * (0.5 + 0.5 * math.sin(pulse_dot * 4.2))) * a)
            dot_r = 9.0 + 3.0 * (0.5 + 0.5 * math.sin(pulse_dot * 4.2))
            dx = W * 0.5 + tw * 0.5 + 14
            d.ellipse((dx - dot_r, cy - dot_r + 4, dx + dot_r, cy + dot_r + 4), fill=(56, 189, 248, dot_a), outline=(*INK, dot_a), width=2)
        else:
            _draw_text_center(d, W * 0.5, cy, ln, f, fill, stroke_w=5, stroke_fill=stroke)


def _draw_coffee_sketch(canvas: Image.Image, cx: float, cy: float, scale: float, draw_p: float = 1.0, wipe_p: float = 0.0):
    """Crisp finger-drawn [ coffee cup ? ] on foggy window glass; wipe_p erases LEFT half."""
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov, "RGBA")
    col = (248, 251, 255, 232)
    w = max(4, int(7 * scale))
    s = scale
    # Cup body
    if draw_p > 0.05:
        d.line([(cx - 58 * s, cy - 30 * s), (cx - 46 * s, cy + 44 * s)], fill=col, width=w)
        d.line([(cx - 46 * s, cy + 44 * s), (cx + 18 * s, cy + 44 * s)], fill=col, width=w)
        d.line([(cx + 18 * s, cy + 44 * s), (cx + 30 * s, cy - 30 * s)], fill=col, width=w)
        d.line([(cx - 60 * s, cy - 30 * s), (cx + 32 * s, cy - 30 * s)], fill=col, width=w)
    if draw_p > 0.35:
        # Handle
        d.arc((cx + 10 * s, cy - 18 * s, cx + 52 * s, cy + 28 * s), 270, 90, fill=col, width=w)
    if draw_p > 0.6:
        # Steam curls
        for sx in (-28, -4):
            pts = [(cx + sx * s, cy - 42 * s), (cx + (sx + 10) * s, cy - 66 * s), (cx + (sx - 6) * s, cy - 90 * s)]
            d.line(pts, fill=col, width=max(3, int(5 * s)), joint="curve")
    if draw_p > 0.8:
        _draw_text_center(d, cx + 86 * s, cy + 4 * s, "?", _font(F_SUB, int(92 * s)), col)

    # Apply diagonal palm wipe mask erasing the LEFT half of the drawing (zero malice, just clearing glass!)
    if wipe_p > 0.01:
        mask = Image.new("L", (W, H), 255)
        md = ImageDraw.Draw(mask)
        wx0 = cx - 120 * s
        wx1 = cx + (-120 + 175 * _clamp01(wipe_p)) * s
        md.rounded_rectangle((wx0, cy - 140 * s, wx1, cy + 120 * s), radius=48, fill=0)
        mask = mask.filter(ImageFilter.GaussianBlur(14))
        ov_a = ov.split()[3]
        new_a = Image.fromarray(np.minimum(np.asarray(ov_a), np.asarray(mask)), "L")
        ov.putalpha(new_a)
    canvas.alpha_composite(ov)


def _draw_ticket_stub(canvas: Image.Image, cx: float, cy: float, w: float, h: float, title: str, sub: str, pink: bool = True, angle: float = 0.0):
    pad = 24
    img = Image.new("RGBA", (int(w + pad * 2), int(h + pad * 2)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    fill = (252, 224, 232, 255) if pink else (246, 244, 238, 255)
    bdr = (217, 72, 87, 255) if pink else INK
    x0, y0, x1, y1 = pad, pad, pad + w, pad + h
    # Soft drop shadow via alpha composite
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh, "RGBA").rounded_rectangle((x0 + 4, y0 + 6, x1 + 4, y1 + 6), radius=10, fill=(20, 22, 29, 60))
    img.alpha_composite(sh)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle((x0, y0, x1, y1), radius=10, fill=fill, outline=(*bdr, 255) if len(bdr) == 3 else bdr, width=5)
    # Side ticket notches
    d.ellipse((x0 - 11, (y0 + y1) * 0.5 - 11, x0 + 11, (y0 + y1) * 0.5 + 11), fill=(0, 0, 0, 0))
    d.ellipse((x1 - 11, (y0 + y1) * 0.5 - 11, x1 + 11, (y0 + y1) * 0.5 + 11), fill=(0, 0, 0, 0))
    _draw_text_center(d, pad + w * 0.5, pad + h * 0.36, title, _font(F_ENV, int(h * 0.28)), (*bdr, 255) if len(bdr) == 3 else bdr)
    _draw_text_center(d, pad + w * 0.5, pad + h * 0.70, sub, _font(F_ENV, int(h * 0.19)), (*INK, 210))
    if abs(angle) > 0.1:
        img = img.rotate(angle, resample=Image.BICUBIC, expand=True)
    canvas.alpha_composite(img, (int(cx - img.width * 0.5), int(cy - img.height * 0.5)))


def _draw_ribbon_curve(d: ImageDraw.ImageDraw, pts: List[Tuple[float, float]], width: float = 34, stamp: str = "", stamp_idx: int = -1, perforated: bool = False):
    d.line(pts, fill=(14, 16, 22, 255), width=int(width + 8), joint="curve")
    d.line(pts, fill=(246, 244, 238, 255), width=int(width), joint="curve")
    if perforated and len(pts) >= 2:
        p0, p1 = pts[len(pts) // 2 - 1], pts[len(pts) // 2]
        for k in range(7):
            u = k / 6.0
            px = _lerp(p0[0], p1[0], u)
            py = _lerp(p0[1], p1[1], u)
            d.ellipse((px - 3, py - 3, px + 3, py + 3), fill=(*INK, 230))
    if stamp and 0 <= stamp_idx < len(pts):
        sx, sy = pts[stamp_idx]
        _draw_text_center(d, sx, sy, stamp, _font(F_ENV, 22), (120, 42, 48, 235))


def _draw_ribbon_pile(d: ImageDraw.ImageDraw, cx: float, gy: float, scale: float = 1.0, stamp: str = ""):
    """Huge coiled mound of white return-ticket tape pooling around HIM's shoes."""
    loops = [
        (-95, -8, 95, 22, -6),
        (-78, -28, 86, 8, 5),
        (-62, -48, 70, -10, -4),
        (-112, 2, 118, 34, 2),
        (-42, -62, 54, -28, 8),
    ]
    for lx0, ly0, lx1, ly1, tilt in loops:
        x0, y0 = cx + lx0 * scale, gy + ly0 * scale
        x1, y1 = cx + lx1 * scale, gy + ly1 * scale
        d.arc((x0, y0, x1, y1), 0, 360, fill=(*INK, 255), width=max(5, int(24 * scale)))
        d.arc((x0, y0, x1, y1), 0, 360, fill=(246, 244, 238, 255), width=max(3, int(16 * scale)))
    if stamp:
        d.rounded_rectangle((cx - 108 * scale, gy - 26 * scale, cx + 108 * scale, gy + 12 * scale), radius=6,
                            fill=(246, 244, 238, 255), outline=(*INK, 255), width=4)
        _draw_text_center(d, cx, gy - 7 * scale, stamp, _font(F_ENV, int(24 * scale)), (148, 42, 50, 255))


# ---------------------------------------------------------------------------
# Reusable Architectural Set Pieces
# ---------------------------------------------------------------------------
def _draw_platform_terminus(canvas: Image.Image, dark: bool, door_open: float = 1.0, emerald: bool = False, lamp_on: bool = True, train_x: float = 0.0):
    d = ImageDraw.Draw(canvas, "RGBA")
    gy = 1320
    # Platform floor
    floor_top = (34, 40, 52, 255) if dark else (228, 214, 222, 255)
    floor_edge = (232, 198, 92, 210) if dark else (238, 178, 192, 255)
    d.rectangle((0, gy, W, H), fill=floor_top)
    d.rectangle((0, gy, W, gy + 16), fill=floor_edge)
    d.line([(0, gy), (W, gy)], fill=(*INK, 255), width=6)

    # Subtle wet floor reflection streaks when dark (alpha-composited!)
    if dark:
        rf = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        rd = ImageDraw.Draw(rf, "RGBA")
        for rx in (180, 420, 680, 910):
            rd.ellipse((rx - 90, gy + 38, rx + 90, gy + 66), fill=(195, 214, 238, 32))
        canvas.alpha_composite(rf)
        d = ImageDraw.Draw(canvas, "RGBA")

    # Train body on screen left/center
    tx0 = 40 + train_x
    tx1 = 760 + train_x
    ty0 = 600
    body_c = (68, 76, 92, 255) if dark else (248, 186, 206, 255)
    stripe_c = (118, 128, 146, 255) if dark else (255, 240, 245, 255)
    d.rounded_rectangle((tx0, ty0, tx1, gy), radius=34, fill=body_c, outline=(*INK, 255), width=7)
    d.rectangle((tx0 + 6, gy - 190, tx1 - 6, gy - 135), fill=stripe_c)
    d.line([(tx0, gy - 190), (tx1, gy - 190)], fill=(*INK, 255), width=4)
    d.line([(tx0, gy - 135), (tx1, gy - 135)], fill=(*INK, 255), width=4)

    # Side carriage window
    d.rounded_rectangle((tx0 + 48, ty0 + 130, tx0 + 250, ty0 + 380), radius=22,
                        fill=(142, 168, 198, 255) if not dark else (44, 52, 68, 255),
                        outline=(*INK, 255), width=6)

    # Doorway opening
    dx0, dx1 = tx0 + 320, tx0 + 640
    dy0, dy1 = ty0 + 110, gy - 8
    inner_col = (212, 246, 232, 255) if emerald else ((220, 232, 248, 255) if dark else (255, 245, 232, 255))
    d.rounded_rectangle((dx0, dy0, dx1, dy1), radius=18, fill=inner_col, outline=(*INK, 255), width=6)

    # Wall ticket slot recessed on interior left door jamb!
    slot_x, slot_y = dx0 + 32, dy0 + 340
    d.rounded_rectangle((slot_x - 16, slot_y - 44, slot_x + 16, slot_y + 44), radius=6, fill=(44, 48, 58, 255), outline=(*INK, 255), width=4)
    d.rectangle((slot_x - 4, slot_y - 26, slot_x + 4, slot_y + 26), fill=(12, 14, 18, 255))

    # Sliding door panels
    pw = (dx1 - dx0) * 0.5 * (1.0 - _clamp01(door_open))
    if pw > 4:
        d.rectangle((dx0 + 2, dy0 + 2, dx0 + pw, dy1 - 2), fill=body_c, outline=(*INK, 255), width=5)
        d.rectangle((dx1 - pw, dy0 + 2, dx1 - 2, dy1 - 2), fill=body_c, outline=(*INK, 255), width=5)

    # Overhead cold/warm platform lamp cone
    if lamp_on:
        lx, ly = 540, 210
        d.rectangle((lx - 110, ly - 18, lx + 110, ly + 8), fill=(*INK, 255))
        d.rounded_rectangle((lx - 96, ly, lx + 96, ly + 22), radius=8,
                            fill=(216, 226, 240, 255) if dark else (255, 248, 224, 255), outline=(*INK, 255), width=4)
        cone = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        cd = ImageDraw.Draw(cone, "RGBA")
        cone_c = (216, 226, 240, 42) if dark else (255, 246, 214, 46)
        cd.polygon([(lx - 90, ly + 22), (lx + 90, ly + 22), (lx + 380, gy + 120), (lx - 380, gy + 120)], fill=cone_c)
        canvas.alpha_composite(cone)

    return {"gy": gy, "slot": (slot_x, slot_y), "door": (dx0, dy0, dx1, dy1)}


def _draw_carriage_interior(
    canvas: Image.Image,
    wall_rgb,
    win_sky_rgb,
    bench_gap_tiles: float = 0.0,
    route_stop: int = 0,
    route_blur: float = 0.0,
    cyan_seam: float = 0.0,
    exit_left_open: float = 0.0,
    exit_right_open: float = 0.0,
    emerald_right: bool = False,
    fog_glass: float = 0.0,
    trees_out: bool = False,
):
    d = ImageDraw.Draw(canvas, "RGBA")
    gy = 1310
    # Back carriage wall
    d.rectangle((0, 0, W, gy), fill=(*wall_rgb, 255))
    # Subtle vertical wall seams
    for sx in (180, 900):
        d.line([(sx, 0), (sx, gy)], fill=(*INK, 55), width=3)

    # Overhead route dot strip (0 .. 12)
    ry = 390
    d.rounded_rectangle((110, ry - 44, W - 110, ry + 44), radius=14, fill=(32, 36, 46, 255), outline=(*INK, 255), width=5)
    d.line([(160, ry), (W - 160, ry)], fill=(120, 128, 144, 255), width=5)
    for i in range(13):
        dx = _lerp(160, W - 160, i / 12.0)
        active = i == route_stop or (route_blur > 0.05 and 2 <= i <= 11)
        if active:
            col = (56, 189, 248, 255) if route_blur > 0.05 else ((52, 211, 153, 255) if i == 12 else (244, 142, 162, 255))
            r = 12 if i == route_stop else 9
        else:
            col = (88, 94, 108, 255)
            r = 7
        d.ellipse((dx - r, ry - r, dx + r, ry + r), fill=col, outline=(*INK, 220), width=2)

    # Panoramic window
    wx0, wy0, wx1, wy1 = 120, 520, W - 120, 960
    d.rounded_rectangle((wx0, wy0, wx1, wy1), radius=34, fill=(*win_sky_rgb, 255), outline=(*INK, 255), width=8)
    if trees_out:
        for tx in (260, 460, 680, 840):
            d.rectangle((tx - 9, wy1 - 120, tx + 9, wy1), fill=(128, 104, 96, 255))
            d.ellipse((tx - 62, wy1 - 210, tx + 62, wy1 - 92), fill=(176, 214, 186, 255), outline=(*INK, 140), width=3)
    if fog_glass > 0.02:
        fog = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        fd = ImageDraw.Draw(fog, "RGBA")
        fd.rounded_rectangle((wx0 + 8, wy0 + 8, wx1 - 8, wy1 - 8), radius=28, fill=(228, 236, 244, int(135 * fog_glass)))
        canvas.alpha_composite(fog)
    # Soft diagonal window sheen (alpha-composited!)
    shn = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shn, "RGBA").polygon([(wx0 + 50, wy0 + 10), (wx0 + 180, wy0 + 10), (wx0 + 40, wy1 - 10), (wx0 + 10, wy1 - 10)], fill=(255, 255, 255, 38))
    canvas.alpha_composite(shn)
    d = ImageDraw.Draw(canvas, "RGBA")

    # Cyan reflection seam slicing between HIM and HER (Shot 05!)
    if cyan_seam > 0.01:
        sy1 = _lerp(wy0, wy1, _ease_out_cubic(cyan_seam))
        d.line([(W * 0.5, wy0 + 4), (W * 0.5, sy1)], fill=(168, 199, 214, 245), width=14)
        d.line([(W * 0.5, wy0 + 4), (W * 0.5, sy1)], fill=(230, 246, 255, 220), width=5)

    # Open side doorway overlays (left or right)
    if exit_left_open > 0.02:
        ow = 210 * exit_left_open
        d.rounded_rectangle((0, 540, ow, gy), radius=10, fill=(255, 250, 238, 255), outline=(*INK, 255), width=6)
        d.rounded_rectangle((22, 474, 152, 526), radius=8, fill=(46, 168, 118, 255), outline=(*INK, 255), width=4)
        _draw_text_center(d, 87, 500, "EXIT", _font(F_ENV, 30), (255, 255, 255, 255))
    if exit_right_open > 0.02:
        ow = 240 * exit_right_open
        fc = (52, 211, 153, 255) if emerald_right else (255, 250, 238, 255)
        d.rounded_rectangle((W - ow, 520, W, gy), radius=10, fill=fc, outline=(*INK, 255), width=6)
        d.rounded_rectangle((W - 180, 456, W - 36, 512), radius=8, fill=(16, 185, 129, 255), outline=(*INK, 255), width=4)
        _draw_text_center(d, W - 108, 484, "EXIT", _font(F_ENV, 32), (255, 255, 255, 255))
        if emerald_right:
            gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            gd = ImageDraw.Draw(gl, "RGBA")
            gd.polygon([(W - ow, 520), (W, 520), (W, gy + 260), (W - ow - 480, gy + 260)], fill=(52, 211, 153, 58))
            canvas.alpha_composite(gl)
            d = ImageDraw.Draw(canvas, "RGBA")

    # Carriage floor + BRASS FLOOR RAIL mechanism!
    floor_c = tuple(max(18, int(c * 0.78)) for c in wall_rgb)
    d.rectangle((0, gy, W, H), fill=(*floor_c, 255))
    d.line([(0, gy), (W, gy)], fill=(*INK, 255), width=7)
    # Recessed floor tile grid showing widening distance clearly (alpha-composited!)
    tl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(tl, "RGBA")
    tile_w = 135
    for tx in range(0, W + tile_w, tile_w):
        td.line([(tx, gy), (tx - 65, gy + 220)], fill=(*INK, 54), width=3)
    canvas.alpha_composite(tl)
    d = ImageDraw.Draw(canvas, "RGBA")
    # Brass sliding rail track beneath benches
    rail_y = gy + 28
    d.rounded_rectangle((110, rail_y - 9, W - 110, rail_y + 9), radius=6, fill=(178, 146, 78, 255), outline=(*INK, 255), width=4)
    d.line([(124, rail_y - 2), (W - 124, rail_y - 2)], fill=(238, 214, 142, 200), width=3)

    # Sliding Left & Right Benches driven by bench_gap_tiles (flush with seated hip height gy - 98!)
    seat_y = gy - 98
    base_sep = bench_gap_tiles * 92.0
    him_bx = W * 0.5 - 102 - base_sep * 0.62
    her_bx = W * 0.5 + 102 + base_sep * 0.62
    seat_c = (128, 86, 98, 255) if wall_rgb[0] > 210 else (92, 98, 114, 255)
    if bench_gap_tiles < 0.08:
        d.rounded_rectangle((W * 0.5 - 235, seat_y, W * 0.5 + 235, seat_y + 34), radius=12, fill=seat_c, outline=(*INK, 255), width=6)
        d.rectangle((W * 0.5 - 210, seat_y + 34, W * 0.5 - 190, gy), fill=(*INK, 255))
        d.rectangle((W * 0.5 + 190, seat_y + 34, W * 0.5 + 210, gy), fill=(*INK, 255))
    else:
        for bx in (him_bx, her_bx):
            d.rounded_rectangle((bx - 125, seat_y, bx + 125, seat_y + 34), radius=12, fill=seat_c, outline=(*INK, 255), width=6)
            d.rectangle((bx - 96, seat_y + 34, bx - 78, gy), fill=(*INK, 255))
            d.rectangle((bx + 78, seat_y + 34, bx + 96, gy), fill=(*INK, 255))

    # Recessed wall ticket printer slot on left edge of window
    sx, sy = 76, 1080
    d.rounded_rectangle((sx - 20, sy - 42, sx + 20, sy + 42), radius=8, fill=(44, 48, 58, 255), outline=(*INK, 255), width=5)
    d.rectangle((sx - 5, sy - 24, sx + 5, sy + 24), fill=(12, 14, 18, 255))

    return {"gy": gy, "him_x": him_bx, "her_x": her_bx, "slot": (sx, sy)}


# ---------------------------------------------------------------------------
# All 18 Contiguous Shots (S01 - S18, 0.0 -> 52.0s)
# ---------------------------------------------------------------------------
SCARF_BRIGHT = ((59, 130, 246), (96, 165, 250))
SCARF_DUSTY = ((123, 150, 180), (156, 180, 206))
SCARF_FRAY = ((96, 123, 156), (130, 152, 180))
SCARF_SUN = ((37, 99, 235), (56, 189, 248))
BOW_BRIGHT = (225, 73, 87)
BOW_MUTED = (184, 83, 94)


def _zoom(img: Image.Image, z: float, cx: float = W * 0.5, cy: float = H * 0.52) -> Image.Image:
    if abs(z - 1.0) < 0.002:
        return img
    nw, nh = W / z, H / z
    x0 = max(0.0, min(W - nw, cx - nw * 0.5))
    y0 = max(0.0, min(H - nh, cy - nh * 0.5))
    return img.crop((x0, y0, x0 + nw, y0 + nh)).resize((W, H), Image.BILINEAR)


def render_frame(t: float) -> Image.Image:
    t = max(0.0, min(DURATION, t))

    # SHOT 01: [0.0 - 2.8] HOOK: THE ENDLESS TICKET (Flash-Forward Paradox)
    if t < 2.8:
        u = t / 2.8
        cv = _get_bg("indigo")
        st = _draw_platform_terminus(cv, dark=True, door_open=1.0)
        d = ImageDraw.Draw(cv, "RGBA")
        # S-curve white return ticket cascading across floor back into slot!
        pts = [
            (st["slot"][0], st["slot"][1]),
            (310, 1080),
            (460, 1270),
            (720, 1360),
            (920, 1290),
            (870, 1130),
            (770, 1065),
        ]
        _draw_ribbon_curve(d, pts, width=32)
        # Crisp readable END OF LINE stamp floating cleanly on top edge of ribbon arc
        d.rounded_rectangle((465, 1335, 735, 1385), radius=6, fill=(246, 244, 238, 255), outline=(*INK, 255), width=4)
        _draw_text_center(d, 600, 1360, "END OF LINE", _font(F_ENV, 28), (148, 42, 50, 255))
        draw_him(cv, 790, st["gy"], 1.38, t, pose="hold_ticket", expr="down", facing=-1.0,
                 scarf_color=SCARF_FRAY[0], scarf_hi=SCARF_FRAY[1], frayed=1.0, wind=0.18)
        flip = 1.0 if t > 0.48 else _clamp01((t - 0.18) / 0.30)
        _draw_split_flap(cv, W * 0.5, 290, 760, 118, "RETURN: NO TRAINS", dark=True, accent=(248, 113, 113), flip_progress=flip, font_size=48)
        return _zoom(cv, _lerp(1.00, 1.045, _ease_in_out(u)), W * 0.52, 920)

    # SHOT 02: [2.8 - 5.2] SNAP-REWIND TO STOP 0
    if t < 5.2:
        lt = t - 2.8
        u = lt / 2.4
        wipe = _ease_out_cubic(min(1.0, lt / 0.55))
        cv_dark = _get_bg("indigo")
        _draw_platform_terminus(cv_dark, dark=True, door_open=1.0)
        cv_pink = _get_bg("pink")
        train_slide = (1.0 - _ease_out_cubic(min(1.0, lt / 0.75))) * -220
        st = _draw_platform_terminus(cv_pink, dark=False, door_open=min(1.0, max(0.0, (lt - 0.3) / 0.6)), lamp_on=False, train_x=train_slide)
        draw_him(cv_pink, 830, st["gy"], 1.32, t, pose="stand", expr="hopeful", facing=-1.0,
                 scarf_color=SCARF_BRIGHT[0], scarf_hi=SCARF_BRIGHT[1], frayed=0.0, wind=0.45)
        draw_her(cv_pink, 665, st["gy"], 1.32, t, pose="wave", expr="smile", facing=-1.0, bow_color=BOW_BRIGHT)
        # Tiny palm-sized pink FREE EXIT stub popping nicely after rewind!
        stub_s = _ease_out_back(min(1.0, max(0.0, (lt - 0.55) / 0.45)))
        if stub_s > 0.05:
            _draw_ticket_stub(cv_pink, 830, 810, 260 * stub_s, 118 * stub_s, "FREE EXIT", "STOP 0", pink=True, angle=-5)
        _draw_split_flap(cv_pink, W * 0.5, 290, 820, 118, "STOP 0 • NOW BOARDING", dark=False, flip_progress=min(1.0, lt / 0.45), font_size=42)
        # Upward watercolor wipe revealing pink morning!
        if wipe < 0.99:
            mask = Image.new("L", (W, H), 0)
            wy = int(H * (1.0 - wipe))
            ImageDraw.Draw(mask).rectangle((0, wy, W, H), fill=255)
            mask = mask.filter(ImageFilter.GaussianBlur(26))
            cv_dark.paste(cv_pink, (0, 0), mask)
            return _zoom(cv_dark, _lerp(1.08, 1.00, wipe))
        return cv_pink

    # SHOT 03: [5.2 - 8.2] FIRST RIDE: SHARED WARMTH
    if t < 8.2:
        lt = t - 5.2
        cv = _get_bg("pink")
        st = _draw_carriage_interior(cv, (250, 224, 232), (255, 244, 232), bench_gap_tiles=0.0, route_stop=0, trees_out=True)
        draw_him(cv, st["him_x"], st["gy"], 1.38, t, pose="sit_eager", expr="smile", facing=1.0,
                 scarf_color=SCARF_BRIGHT[0], scarf_hi=SCARF_BRIGHT[1], wind=0.35)
        draw_her(cv, st["her_x"], st["gy"], 1.38, t, pose="sit", expr="smile", facing=-1.0, bow_color=BOW_BRIGHT, bag_on_lap=False)
        _draw_bubble(cv, st["him_x"] - 30, 800, "Where to?", who="him", pop=(lt - 0.5) / 0.35, tail_dir="down_left")
        if lt > 1.45:
            _draw_bubble(cv, st["her_x"] + 25, 680, "Let's see", who="her", pop=(lt - 1.45) / 0.35, tail_dir="down_right", with_heart=True)
            # Floating extra ruby heart rising softly
            hp = _clamp01((lt - 1.8) / 1.1)
            if hp > 0.02:
                d = ImageDraw.Draw(cv, "RGBA")
                _draw_heart(d, st["her_x"] + 165, 600 - hp * 90, 20, (225, 73, 87), alpha=int((1.0 - hp) * 230))
        return cv

    # SHOT 04: [8.2 - 10.6] STOP 1: OPEN DOOR & PHONE PING
    if t < 10.6:
        lt = t - 8.2
        cv = _get_bg("lavender")
        st = _draw_carriage_interior(cv, (223, 213, 226), (214, 222, 232), bench_gap_tiles=0.0, route_stop=1, exit_left_open=_ease_out_cubic(min(1.0, lt / 0.55)), trees_out=True)
        draw_him(cv, st["him_x"], st["gy"], 1.36, t, pose="sit", expr="hopeful", facing=1.0,
                 scarf_color=SCARF_BRIGHT[0], scarf_hi=SCARF_BRIGHT[1], wind=0.22)
        draw_her(cv, st["her_x"] + 12, st["gy"], 1.36, t, pose="sit_phone", expr="down",
                 facing=1.0 if lt > 0.45 else -1.0, bow_color=BOW_BRIGHT, phone_glow=lt > 0.4)
        _draw_split_flap(cv, W * 0.5, 240, 360, 102, "STOP 1", dark=False, font_size=46)
        return cv

    # SHOT 05: [10.6 - 13.6] STOP 1: FIRST AVOIDANCE & CYAN SEAM
    if t < 13.6:
        lt = t - 10.6
        cv = _get_bg("lavender")
        seam_p = _clamp01((lt - 1.8) / 0.55)
        st = _draw_carriage_interior(cv, (218, 210, 222), (192, 212, 226), bench_gap_tiles=0.14, route_stop=1, cyan_seam=seam_p)
        draw_him(cv, st["him_x"], st["gy"], 1.44, t, pose="sit_eager", expr="worried", facing=1.0,
                 scarf_color=_lerp_rgb(SCARF_BRIGHT[0], SCARF_DUSTY[0], 0.35),
                 scarf_hi=_lerp_rgb(SCARF_BRIGHT[1], SCARF_DUSTY[1], 0.35), wind=0.12)
        draw_her(cv, st["her_x"] + 16, st["gy"], 1.44, t, pose="sit_phone", expr="down", facing=1.0,
                 bow_color=_lerp_rgb(BOW_BRIGHT, BOW_MUTED, 0.25), phone_glow=True)
        if 0.1 < lt < 0.5:
            _draw_typing_pill(cv, st["him_x"] - 35, 790, "him", t)
        if lt >= 0.5:
            _draw_bubble(cv, st["him_x"] - 35, 790, "Okay?", who="him", pop=(lt - 0.5) / 0.3, tail_dir="down_left")
        if 0.75 < lt < 1.78:
            _draw_typing_pill(cv, st["her_x"] + 15, 690, "her", t)
        if lt >= 1.78:
            _draw_bubble(cv, st["her_x"] + 15, 690, "just tired.", who="her", pop=(lt - 1.78) / 0.3, tail_dir="down_right")
        return cv

    # SHOT 06: [13.6 - 16.2] BENCH UNLOCKS & PRINTS
    if t < 16.2:
        lt = t - 13.6
        gap = _lerp(0.05, 0.65, _ease_in_out((lt - 0.6) / 0.9))
        door_op = 1.0 - _ease_in_out((lt - 0.2) / 0.6)
        cv = _get_bg("lavender")
        st = _draw_carriage_interior(cv, (214, 206, 220), (190, 200, 214), bench_gap_tiles=gap, route_stop=1, exit_left_open=door_op)
        d = ImageDraw.Draw(cv, "RGBA")
        # Ticket strip printing cleanly out of wall slot!
        tp = _ease_out_cubic((lt - 1.0) / 0.8)
        if tp > 0.04:
            rx1 = _lerp(st["slot"][0], st["him_x"] - 35, tp)
            _draw_ribbon_curve(d, [(st["slot"][0], st["slot"][1]), (rx1, 1140)], width=28)
        draw_him(cv, st["him_x"], st["gy"], 1.38, t, pose="sit", expr="worried", facing=-1.0 if lt < 0.7 else 1.0,
                 scarf_color=_lerp_rgb(SCARF_BRIGHT[0], SCARF_DUSTY[0], 0.55),
                 scarf_hi=_lerp_rgb(SCARF_BRIGHT[1], SCARF_DUSTY[1], 0.55), wind=0.14)
        draw_her(cv, st["her_x"], st["gy"], 1.38, t, pose="sit_phone", expr="down", facing=1.0,
                 bow_color=_lerp_rgb(BOW_BRIGHT, BOW_MUTED, 0.35), phone_glow=True)
        if tp > 0.55:
            d.rounded_rectangle((112, 1080, 342, 1126), radius=6, fill=(246, 244, 238, 255), outline=(*INK, 255), width=4)
            _draw_text_center(d, 227, 1103, "RETURN: 1 STOP", _font(F_ENV, 24), (148, 42, 50, 255))
        _draw_subtitle(cv, ["He could've stepped off here."], alpha=_ease_out_cubic((lt - 0.5) / 0.5), y_frac=0.80, dark_bg=False)
        return cv

    # SHOT 07: [16.2 - 18.8] STOP 2: COFFEE WINDOW SKETCH
    if t < 18.8:
        lt = t - 16.2
        cv = _get_bg("grey")
        st = _draw_carriage_interior(cv, (194, 198, 206), (176, 184, 196), bench_gap_tiles=0.72, route_stop=2, fog_glass=0.92)
        _draw_coffee_sketch(cv, 540, 740, 1.55, draw_p=_ease_out_cubic((lt - 0.35) / 0.9), wipe_p=0.0)
        draw_him(cv, st["him_x"] + 25, st["gy"], 1.40, t, pose="draw_glass", expr="hopeful", facing=1.0,
                 scarf_color=SCARF_DUSTY[0], scarf_hi=SCARF_DUSTY[1], wind=0.12)
        draw_her(cv, st["her_x"], st["gy"], 1.38, t, pose="sit_phone", expr="down", facing=1.0,
                 bow_color=BOW_MUTED, phone_glow=True)
        if lt > 0.95:
            _draw_bubble(cv, st["him_x"] + 5, 580, "Coffee next stop?", who="him", pop=(lt - 0.95) / 0.35, tail_dir="down_left")
        _draw_split_flap(cv, W * 0.5, 240, 360, 102, "STOP 2", dark=False, font_size=46)
        return cv

    # SHOT 08: [18.8 - 21.6] STOP 2: ACCIDENTAL WIPE & BAG ON LAP
    if t < 21.6:
        lt = t - 18.8
        cv = _get_bg("grey")
        st = _draw_carriage_interior(cv, (186, 190, 200), (166, 174, 186), bench_gap_tiles=0.80, route_stop=2, fog_glass=0.88)
        wp = _ease_in_out((lt - 0.4) / 0.7)
        _draw_coffee_sketch(cv, 540, 740, 1.55, draw_p=1.0, wipe_p=wp)
        draw_him(cv, st["him_x"], st["gy"], 1.38, t, pose="sit_slumped", expr="worried", facing=1.0,
                 scarf_color=SCARF_DUSTY[0], scarf_hi=SCARF_DUSTY[1], wind=0.08)
        her_pose = "sit_wipe" if 0.35 < lt < 1.25 else "sit_phone"
        draw_her(cv, st["her_x"] - 10, st["gy"], 1.42, t, pose=her_pose, expr="tired", facing=-1.0 if lt < 1.25 else 1.0,
                 bow_color=BOW_MUTED, bag_on_lap=True, phone_glow=lt >= 1.25)
        if 1.15 < lt < 1.72:
            _draw_typing_pill(cv, st["her_x"] - 20, 595, "her", t)
        if lt >= 1.72:
            _draw_bubble(cv, st["her_x"] - 30, 595, "maybe later.", who="her", pop=(lt - 1.72) / 0.3, tail_dir="down_right")
        return cv

    # SHOT 09: [21.6 - 24.6] MIDPOINT: EXPRESS JUMP TO STOP 12
    if t < 24.6:
        lt = t - 21.6
        gap = _lerp(0.85, 2.85, _ease_out_cubic(min(1.0, (lt - 0.35) / 1.45)))
        cv = _get_bg("grey")
        st = _draw_carriage_interior(cv, (170, 176, 188), (138, 146, 160), bench_gap_tiles=gap,
                                     route_stop=12 if lt > 0.95 else 2, route_blur=1.0 if 0.35 < lt < 1.15 else 0.0)
        d = ImageDraw.Draw(cv, "RGBA")
        # Rapidly pouring looping white ticket pile!
        pile_s = _lerp(0.35, 1.18, _ease_out_cubic(min(1.0, (lt - 0.5) / 1.8)))
        _draw_ribbon_curve(d, [(st["slot"][0], st["slot"][1]), (140, 1140), (st["him_x"] - 40, 1260)], width=30)
        draw_him(cv, st["him_x"], st["gy"], 1.32, t, pose="sit_slumped", expr="worried", facing=1.0,
                 scarf_color=SCARF_FRAY[0], scarf_hi=SCARF_FRAY[1], frayed=0.9, wind=0.55)
        draw_her(cv, st["her_x"], st["gy"], 1.32, t, pose="sit_phone", expr="down", facing=1.0,
                 bow_color=BOW_MUTED, bag_on_lap=True, phone_glow=True)
        # Draw pile stamp tag cleanly in foreground below feet so legs never clip text!
        _draw_ribbon_pile(d, st["him_x"] + 25, st["gy"] + 34, scale=pile_s, stamp="RETURN: 12 STOPS" if lt > 1.0 else "")
        # Mechanical split-flap violently snapping STOP 2 -> EXPRESS • NEXT: STOP 12
        if lt < 0.32:
            _draw_split_flap(cv, W * 0.5, 250, 420, 112, "STOP 2", dark=True, font_size=48)
        else:
            fp = _clamp01((lt - 0.32) / 0.35)
            _draw_split_flap(cv, W * 0.5, 250, 880, 116, "EXPRESS • NEXT: STOP 12", dark=True, accent=(251, 191, 36), flip_progress=fp, font_size=42)
        return _zoom(cv, _lerp(1.06, 1.00, _ease_out_cubic(lt / 2.2)))

    # SHOT 10: [24.6 - 27.2] STOP 12: EMERALD EXIT
    if t < 27.2:
        lt = t - 24.6
        cv = _get_bg("tunnel")
        door_op = _ease_out_cubic(min(1.0, (lt - 0.25) / 0.65))
        st = _draw_carriage_interior(cv, (92, 102, 118), (44, 52, 64), bench_gap_tiles=2.55, route_stop=12,
                                     exit_right_open=door_op, emerald_right=True)
        d = ImageDraw.Draw(cv, "RGBA")
        _draw_ribbon_pile(d, st["him_x"] + 20, st["gy"] + 8, scale=0.95)
        draw_him(cv, st["him_x"], st["gy"], 1.32, t, pose="sit", expr="hopeful", facing=1.0,
                 scarf_color=SCARF_FRAY[0], scarf_hi=SCARF_FRAY[1], frayed=1.0, wind=0.25)
        draw_her(cv, st["her_x"] - 30, st["gy"], 1.30, t, pose="sit_tired_closed", expr="closed", facing=-1.0,
                 bow_color=BOW_MUTED, bag_on_lap=True)
        _draw_split_flap(cv, W * 0.5, 250, 880, 112, "STOP 12 • LAST TRANSFER", dark=True, accent=(52, 211, 153), font_size=40)
        return cv

    # SHOT 11: [27.2 - 30.0] ONE INCH FROM LEAVING
    if t < 30.0:
        lt = t - 27.2
        cv = _get_bg("tunnel")
        st = _draw_carriage_interior(cv, (82, 92, 108), (38, 46, 58), bench_gap_tiles=2.4, route_stop=12,
                                     exit_right_open=1.0, emerald_right=True)
        d = ImageDraw.Draw(cv, "RGBA")
        # Taut white ticket tape trailing behind him!
        _draw_ribbon_curve(d, [(st["slot"][0], st["slot"][1]), (320, 1210), (660, 1250), (745, 1175)], width=26)
        # Silver doorway handrail glowing emerald
        d.line([(830, 680), (830, 1290)], fill=(214, 240, 232, 255), width=16)
        d.line([(830, 680), (830, 1290)], fill=(*INK, 220), width=4)
        him_x = _lerp(560, 690, _ease_out_cubic(min(1.0, lt / 0.85)))
        draw_him(cv, him_x, st["gy"], 1.48, t, pose="reach_rail", expr="worried", facing=1.0,
                 scarf_color=SCARF_FRAY[0], scarf_hi=SCARF_FRAY[1], frayed=1.0, wind=0.85)
        _draw_thought(cv, 520, 680, "What if I go now?", t, alpha=_ease_out_cubic((lt - 0.3) / 0.5), dark_bg=True)
        return cv

    # SHOT 12: [30.0 - 32.8] SUNK COST: 2 YEARS TAG & TIRED HER
    if t < 32.8:
        lt = t - 30.0
        cv = _get_bg("tunnel")
        st = _draw_carriage_interior(cv, (76, 84, 100), (38, 44, 58), bench_gap_tiles=2.8, route_stop=12)
        d = ImageDraw.Draw(cv, "RGBA")
        # Prominent suitcase wrapped in coiled tape + legible brass '2 YEARS' tag!
        draw_suitcase(d, 340, st["gy"] - 42, 1.55, show_tag=False)
        _draw_ribbon_curve(d, [(220, st["gy"] - 20), (340, st["gy"] - 108), (450, st["gy"] - 18)], width=24)
        # Sharp enlarged brass luggage tag reading 2 YEARS
        tx, ty = 435, st["gy"] - 155
        d.line([(365, st["gy"] - 95), (tx, ty + 20)], fill=(*INK, 255), width=4)
        d.rounded_rectangle((tx, ty, tx + 178, ty + 64), radius=10, fill=(238, 206, 124, 255), outline=(*INK, 255), width=5)
        _draw_text_center(d, tx + 89, ty + 32, "2 YEARS", _font(F_ENV, 34), (*INK, 255))
        draw_him(cv, 225, st["gy"], 1.28, t, pose="sit_slumped", expr="down", facing=1.0,
                 scarf_color=SCARF_FRAY[0], scarf_hi=SCARF_FRAY[1], frayed=1.0, wind=0.05)
        # Across wide empty expanse: HER tired, quietly resting eyes closed (NOT villain!)
        draw_her(cv, st["her_x"] + 20, st["gy"], 1.32, t, pose="sit_tired_closed", expr="closed", facing=-1.0,
                 bow_color=BOW_MUTED, bag_on_lap=True)
        _draw_thought(cv, 520, 690, "I've come too far...", t, alpha=_ease_out_cubic((lt - 0.35) / 0.5), dark_bg=True)
        return cv

    # SHOT 13: [32.8 - 35.0] DOORS SLAM: NO RETURN
    if t < 35.0:
        lt = t - 32.8
        door_op = max(0.0, 1.0 - _ease_out_cubic((lt - 0.35) / 0.4))
        cv = _get_bg("tunnel")
        st = _draw_carriage_interior(cv, (52, 59, 75), (26, 32, 44), bench_gap_tiles=2.7, route_stop=12,
                                     exit_right_open=door_op, emerald_right=door_op > 0.05)
        d = ImageDraw.Draw(cv, "RGBA")
        _draw_ribbon_pile(d, st["him_x"] + 20, st["gy"] + 8, scale=1.08)
        draw_him(cv, st["him_x"], st["gy"], 1.30, t, pose="sit_slumped", expr="down", facing=1.0,
                 scarf_color=SCARF_FRAY[0], scarf_hi=SCARF_FRAY[1], frayed=1.0, wind=0.04)
        draw_her(cv, st["her_x"], st["gy"], 1.30, t, pose="sit_tired_closed", expr="closed", facing=-1.0,
                 bow_color=BOW_MUTED, bag_on_lap=True)
        _draw_split_flap(cv, W * 0.5, 250, 560, 112, "NO RETURN", dark=True, accent=(248, 113, 113), font_size=48)
        _draw_subtitle(cv, ["So he paid to stay lost."], alpha=_ease_out_cubic((lt - 0.45) / 0.45), y_frac=0.80, dark_bg=True)
        return cv

    # SHOT 14: [35.0 - 37.6] END OF LINE: TINY PINK TICKET VS HUGE COIL (ISS-01!)
    if t < 37.6:
        lt = t - 35.0
        cv = _get_bg("indigo")
        st = _draw_platform_terminus(cv, dark=True, door_open=1.0)
        d = ImageDraw.Draw(cv, "RGBA")
        # Huge coiled mound around HIM's shoes — HIM stands cleanly (NO floating sit on thin air!)
        draw_him(cv, 350, st["gy"], 1.34, t, pose="stand", expr="down", facing=1.0,
                 scarf_color=SCARF_FRAY[0], scarf_hi=SCARF_FRAY[1], frayed=1.0, wind=0.08)
        _draw_ribbon_pile(d, 350, st["gy"] + 46, scale=1.22, stamp="RETURN: 12 STOPS")
        # HER pauses 0.6s with gentle regretful shoulder drop holding TINY PINK FREE EXIT STUB!
        her_expr = "regret" if lt > 0.7 else "down"
        draw_her(cv, 795, st["gy"], 1.36, t, pose="stand", expr=her_expr, facing=-1.0,
                 bow_color=BOW_MUTED, bag_on_lap=False)
        # Unmistakable ISS-01 contrast: enlarged floating callout of her palm-sized pink FREE EXIT stub!
        stub_p = _ease_out_back(min(1.0, max(0.0, (lt - 0.3) / 0.45)))
        if stub_p > 0.05:
            _draw_ticket_stub(cv, 845, 920, 210 * stub_p, 98 * stub_p, "FREE EXIT", "STOP 0", pink=True, angle=6)
            d.line([(810, 975), (755, 1085)], fill=(252, 224, 232, 200), width=4)
        _draw_split_flap(cv, W * 0.5, 290, 580, 112, "END OF LINE", dark=True, font_size=48)
        return cv

    # SHOT 15: [37.6 - 42.2] SPLIT SCREEN: UNSENT GOODBYE (1.5s DEAD SILENCE + PIXEL DISSOLVE!)
    if t < 42.2:
        lt = t - 37.6
        cv = _get_bg("split")
        d = ImageDraw.Draw(cv, "RGBA")
        # Top panel: HER framed in cool indigo doorway mist with soft backlight halo so outline pops!
        d.rectangle((0, 0, W, H // 2 - 4), fill=(42, 48, 66, 255))
        # Bottom panel: HIM seated under harsh pale light with clear slate spotlight halo + dark bench!
        d.rectangle((0, H // 2 + 4, W, H), fill=(32, 38, 54, 255))
        spot = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        spd = ImageDraw.Draw(spot, "RGBA")
        spd.ellipse((240, 340, 840, 900), fill=(196, 210, 236, 48))
        spd.polygon([(380, H // 2 + 4), (700, H // 2 + 4), (920, H), (160, H)], fill=(214, 228, 246, 52))
        cv.alpha_composite(spot)
        d = ImageDraw.Draw(cv, "RGBA")
        d.line([(0, H // 2), (W, H // 2)], fill=(216, 226, 240, 225), width=8)
        # Ground line + low bench under HIM in bottom panel
        d.line([(120, H - 240), (W - 120, H - 240)], fill=(120, 134, 158, 120), width=4)
        d.rounded_rectangle((400, H - 350, 680, H - 314), radius=10, fill=(76, 86, 108, 255), outline=(*INK, 255), width=5)
        d.rectangle((422, H - 314, 440, H - 240), fill=(*INK, 255))
        d.rectangle((640, H - 314, 658, H - 240), fill=(*INK, 255))

        # HER walks smoothly off right after 4.0s (lt > 4.0)
        if lt < 4.0:
            draw_her(cv, 540, H // 2 - 110, 1.55, t, pose="stand", expr="regret", facing=-1.0, bow_color=BOW_MUTED, phone_glow=lt > 0.5)
        else:
            wp = (lt - 4.0) / 0.6
            draw_her(cv, 540 + wp * 420, H // 2 - 110, 1.55, t, pose="walk", expr="down", facing=1.0, bow_color=BOW_MUTED, phase=wp * 6.5)

        draw_him(cv, 540, H - 240, 1.55, t, pose="sit_phone", expr="worried", facing=1.0,
                 scarf_color=SCARF_FRAY[0], scarf_hi=SCARF_FRAY[1], frayed=1.0, wind=0.05, phone_glow=True)

        # HIM bubble upward
        if lt > 0.2:
            _draw_bubble(cv, 540, H // 2 + 190, "I stayed for us.", who="him", pop=(lt - 0.2) / 0.3, tail_dir="down_left")

        # HER dashed translucent unsent draft bar -> holds 1.5s in DEAD SILENCE (39.1-40.6 -> lt 1.5-3.0) -> PIXEL DISSOLVE (3.0-4.0)!
        if 0.6 <= lt < 4.05:
            draft_text = "I got off a while ago."
            if lt < 1.5:
                shown_n = int(_clamp01((lt - 0.6) / 0.85) * len(draft_text))
                shown = draft_text[:shown_n]
                diss = 0.0
            elif lt < 3.0:
                shown = draft_text
                diss = 0.0
            else:
                diss = _clamp01((lt - 3.0) / 1.0)
                shown_n = max(0, int((1.0 - diss * 0.72) * len(draft_text)))
                shown = draft_text[:shown_n] if diss < 0.88 else ""

            bx0, by0, bx1, by1 = 150, 210, W - 150, 326
            bar_a = int((1.0 - diss * 0.85) * 225)
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            od = ImageDraw.Draw(ov, "RGBA")
            od.rounded_rectangle((bx0 + 4, by0 + 4, bx1 - 4, by1 - 4), radius=20, fill=(217, 72, 87, int(bar_a * 0.14)))
            # Crisp dashed outline
            for sx in range(bx0 + 14, bx1 - 14, 28):
                od.line([(sx, by0), (min(bx1 - 14, sx + 15), by0)], fill=(238, 126, 138, bar_a), width=4)
                od.line([(sx, by1), (min(bx1 - 14, sx + 15), by1)], fill=(238, 126, 138, bar_a), width=4)
            for sy in range(by0 + 14, by1 - 14, 24):
                od.line([(bx0, sy), (bx0, min(by1 - 14, sy + 12))], fill=(238, 126, 138, bar_a), width=4)
                od.line([(bx1, sy), (bx1, min(by1 - 14, sy + 12))], fill=(238, 126, 138, bar_a), width=4)
            if shown:
                _draw_text_center(od, W * 0.5, (by0 + by1) * 0.5, shown, _font(F_HER_LIGHT, 48), (255, 232, 236, int((1.0 - diss * 0.65) * 255)))
            # Drifting pixel mist particles rising upward during dissolve!
            if diss > 0.02:
                rng = np.random.default_rng(1515)
                for p in range(72):
                    px = rng.uniform(bx0 + 50, bx1 - 50)
                    py = rng.uniform(by0 + 10, by1 - 10) - diss * rng.uniform(45, 240)
                    pa = int((1.0 - diss) * rng.uniform(140, 250))
                    sz = rng.uniform(4, 11)
                    od.rectangle((px, py, px + sz, py + sz), fill=(255, 214, 222, pa))
            cv.alpha_composite(ov)
        return cv

    # SHOT 16: [42.2 - 44.8] BOOKEND ECHO & TWIST: TEAR HERE!
    if t < 44.8:
        lt = t - 42.2
        torn = lt >= 1.2
        shake_x = math.sin(lt * 90) * 14 * math.exp(-(lt - 1.2) * 12) if 1.2 <= lt < 1.55 else 0.0
        cv = _get_bg("indigo")
        st = _draw_platform_terminus(cv, dark=True, door_open=1.0, train_x=shake_x)
        d = ImageDraw.Draw(cv, "RGBA")
        # Horizon hint of faint warm sunrise peeking on far right edge!
        sun_glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sun_glow).rectangle((W - 220, 0, W, H), fill=(255, 200, 152, int(_clamp01(lt / 2.2) * 48)))
        cv.alpha_composite(sun_glow)

        if not torn:
            pts = [(st["slot"][0], st["slot"][1]), (420, 1080), (540, 1110), (740, 1065)]
            _draw_ribbon_curve(d, pts, width=34, stamp="TEAR HERE", stamp_idx=1, perforated=True)
            draw_him(cv, 780, st["gy"], 1.38, t, pose="tear_ticket", expr="hopeful", facing=-1.0,
                     scarf_color=SCARF_FRAY[0], scarf_hi=SCARF_FRAY[1], frayed=0.8, wind=0.2)
            # Magnified seam loupe showing ZERO padlock, just dotted perforated paper!
            if 0.35 <= lt < 1.22:
                lx, ly, lr = 540, 560, 195
                d.ellipse((lx - lr - 8, ly - lr - 8, lx + lr + 8, ly + lr + 8), fill=(246, 244, 238, 255), outline=(56, 189, 248, 255), width=10)
                d.rectangle((lx - 175, ly - 52, lx + 175, ly + 52), fill=(246, 244, 238, 255), outline=(*INK, 255), width=5)
                for ky in range(ly - 42, ly + 46, 18):
                    d.ellipse((lx - 5, ky - 5, lx + 5, ky + 5), fill=(*INK, 240))
                _draw_text_center(d, lx, ly - 88, "TEAR HERE", _font(F_ENV, 42), (186, 48, 56, 255))
        else:
            # Dead coil drops cleanly inside carriage! Paper shards snap outward!
            _draw_ribbon_pile(d, 490, st["gy"] - 6, scale=0.82)
            rp = _clamp01((lt - 1.2) / 0.8)
            for k in range(10):
                ang = (k / 10.0) * math.tau + 0.4
                sx = 560 + math.cos(ang) * (60 + rp * 240)
                sy = 1040 + math.sin(ang) * (40 + rp * 180) + rp * rp * 120
                d.rectangle((sx - 10, sy - 6, sx + 10, sy + 6), fill=(246, 244, 238, int((1.0 - rp) * 255)), outline=(*INK, int((1.0 - rp) * 220)), width=2)
            draw_him(cv, 810, st["gy"], 1.38, t, pose="stand", expr="hopeful", facing=1.0,
                     scarf_color=_lerp_rgb(SCARF_FRAY[0], SCARF_SUN[0], rp),
                     scarf_hi=_lerp_rgb(SCARF_FRAY[1], SCARF_SUN[1], rp),
                     frayed=1.0 - rp, wind=0.55, suitcase=True)
        return cv

    # SHOT 17: [44.8 - 49.0] WALKING HOME: COLOR RETURNS (Thesis Hold)
    if t < 49.0:
        lt = t - 44.8
        u = lt / 4.2
        cv = _get_bg("sunrise")
        d = ImageDraw.Draw(cv, "RGBA")
        # Rising warm peach-apricot sun on right horizon!
        sun_y = _lerp(1160, 1020, _ease_out_cubic(u))
        d.ellipse((740 - 150, sun_y - 150, 740 + 150, sun_y + 150), fill=(255, 242, 206, 235))
        # Soft rolling morning hills
        d.ellipse((-260, 1180, 760, 1480), fill=(238, 190, 166, 255))
        d.ellipse((320, 1200, 1400, 1520), fill=(224, 174, 152, 255))
        # Wooden footpath + railway ties beside it
        gy = 1340
        d.rectangle((0, gy, W, H), fill=(214, 166, 138, 255))
        d.line([(0, gy), (W, gy)], fill=(*INK, 140), width=4)
        # Retreating dark train on left shrinking into indigo mist with tiny red taillights!
        tr_s = _lerp(0.85, 0.28, _ease_in_out(u))
        tr_x = _lerp(240, 110, _ease_in_out(u))
        tr_w, tr_h = 260 * tr_s, 170 * tr_s
        d.rounded_rectangle((tr_x - tr_w * 0.5, gy - tr_h, tr_x + tr_w * 0.5, gy), radius=int(18 * tr_s), fill=(52, 58, 76, 245), outline=(*INK, 220), width=4)
        d.ellipse((tr_x - tr_w * 0.30 - 7, gy - tr_h * 0.35 - 7, tr_x - tr_w * 0.30 + 7, gy - tr_h * 0.35 + 7), fill=(239, 68, 68, 255))
        d.ellipse((tr_x + tr_w * 0.30 - 7, gy - tr_h * 0.35 - 7, tr_x + tr_w * 0.30 + 7, gy - tr_h * 0.35 + 7), fill=(239, 68, 68, 255))

        # HIM walks steadily right as scarf blooms vibrantly back to pure sky-blue!
        bl = _ease_out_cubic(min(1.0, lt / 1.4))
        draw_him(cv, _lerp(420, 650, u), gy + 32, 1.38, t, pose="walk", expr="smile", facing=1.0,
                 scarf_color=_lerp_rgb(SCARF_FRAY[0], SCARF_SUN[0], bl),
                 scarf_hi=_lerp_rgb(SCARF_FRAY[1], SCARF_SUN[1], bl),
                 frayed=0.0, wind=0.72, suitcase=True, phase=lt * 5.2)
        _draw_subtitle(cv, ["The longer you stay on the wrong train,", "the costlier the trip home."],
                       alpha=_ease_out_cubic(lt / 0.65), y_frac=0.79, dark_bg=False)
        return cv

    # SHOT 18: [49.0 - 52.0] OUTRO: WHICH STOP ARE YOU AT? + PULSING BLUE DOT
    lt = t - 49.0
    u = lt / 3.0
    cv = _get_bg("sunrise")
    d = ImageDraw.Draw(cv, "RGBA")
    d.ellipse((740 - 175, 1020 - 175, 740 + 175, 1020 + 175), fill=(255, 244, 212, 245))
    d.ellipse((-220, 1185, 800, 1500), fill=(238, 190, 166, 255))
    d.ellipse((320, 1205, 1380, 1540), fill=(224, 174, 152, 255))
    gy = 1350
    d.rectangle((0, gy, W, H), fill=(214, 166, 138, 255))
    d.line([(0, gy), (W, gy)], fill=(*INK, 140), width=4)
    # Warm drifting dust motes
    rng = np.random.default_rng(1818)
    for k in range(28):
        mx = (rng.uniform(0, W) + lt * rng.uniform(12, 34)) % W
        my = rng.uniform(220, 1280) + math.sin(t * 1.4 + k) * 18
        mr = rng.uniform(2.5, 6.0)
        d.ellipse((mx - mr, my - mr, mx + mr, my + mr), fill=(255, 248, 224, 150))
    # Sunlit wooden trail marker: HOME -> (crisp vector arrow!)
    d.rectangle((220, gy - 190, 240, gy + 10), fill=(122, 86, 62, 255), outline=(*INK, 255), width=4)
    d.rounded_rectangle((176, gy - 210, 428, gy - 140), radius=10, fill=(244, 214, 172, 255), outline=(*INK, 255), width=5)
    _draw_text_center(d, 270, gy - 175, "HOME", _font(F_ENV, 40), (*INK, 255))
    _draw_right_arrow(d, 346, gy - 175, 52, INK, width=6)

    draw_him(cv, _lerp(660, 775, u), gy + 24, 1.32, t, pose="walk", expr="smile", facing=1.0,
             scarf_color=SCARF_SUN[0], scarf_hi=SCARF_SUN[1], frayed=0.0, wind=0.80, suitcase=True, phase=(4.2 + lt) * 4.8)

    _draw_subtitle(cv, ["Which stop are you at?"], alpha=_ease_out_cubic(min(1.0, lt / 0.55)),
                   y_frac=0.79, dark_bg=False, pulse_dot=t)
    # Gentle fade to warm ivory stillness on final 0.55s
    if lt > 2.45:
        fo = _ease_in_out((lt - 2.45) / 0.55)
        veil = Image.new("RGBA", (W, H), (252, 236, 218, int(fo * 235)))
        cv.alpha_composite(veil)
    return cv


# ---------------------------------------------------------------------------
# Gate 3 Previews (Character Turnaround, All-18 Contact Sheet, Motion Strips)
# ---------------------------------------------------------------------------
def build_previews():
    # 1. Character Bible Sheet
    sw, sh = 1800, 1080
    sheet = Image.new("RGBA", (sw, sh), (248, 242, 236, 255))
    sd = ImageDraw.Draw(sheet, "RGBA")
    _draw_text_center(sd, sw * 0.5, 62, "WRONG TRAIN — GATE 2/3 CHARACTER & PROP BIBLE (ZERO MOUTHS)", _font(F_ENV, 42), (*INK, 255))
    sd.line([(60, 106), (sw - 60, 106)], fill=(*INK, 120), width=4)

    # HIM row
    him_cards = [
        ("HIM: STOP 0 BRIGHT", "sit_eager", "smile", SCARF_BRIGHT, 0.0, False, 0.35),
        ("HIM: STOP 2 DUSTY", "draw_glass", "hopeful", SCARF_DUSTY, 0.0, False, 0.15),
        ("HIM: FRAYED SLATE", "sit_slumped", "worried", SCARF_FRAY, 1.0, False, 0.25),
        ("HIM: SUNRISE RESTORED", "walk", "smile", SCARF_SUN, 0.0, True, 0.72),
    ]
    for i, (lbl, pose, expr, sc_cols, fray, bag, wnd) in enumerate(him_cards):
        cx = 240 + i * 440
        sd.rounded_rectangle((cx - 195, 140, cx + 195, 560), radius=18, fill=(255, 252, 248, 255), outline=(59, 130, 246, 200), width=4)
        draw_him(sheet, cx, 495, 0.92, 1.2, pose=pose, expr=expr, facing=1.0,
                 scarf_color=sc_cols[0], scarf_hi=sc_cols[1], frayed=fray, wind=wnd, suitcase=bag, phase=1.1)
        _draw_text_center(sd, cx, 535, lbl, _font(F_ENV, 24), (*INK, 255))

    # HER row
    her_cards = [
        ("HER: STOP 0 RUBY BOW", "wave", "smile", BOW_BRIGHT, False, False),
        ("HER: STOP 1 PHONE", "sit_phone", "down", BOW_BRIGHT, False, True),
        ("HER: STOP 2 BAG ON LAP", "sit_wipe", "tired", BOW_MUTED, True, False),
        ("HER: END REGRET", "stand", "regret", BOW_MUTED, False, False),
    ]
    for i, (lbl, pose, expr, bcol, lap, pg) in enumerate(her_cards):
        cx = 240 + i * 440
        sd.rounded_rectangle((cx - 195, 600, cx + 195, 1020), radius=18, fill=(255, 252, 248, 255), outline=(217, 72, 87, 200), width=4)
        draw_her(sheet, cx, 955, 0.92, 1.2, pose=pose, expr=expr, facing=-1.0 if i != 1 else 1.0,
                 bow_color=bcol, bag_on_lap=lap, phone_glow=pg)
        _draw_text_center(sd, cx, 995, lbl, _font(F_ENV, 24), (*INK, 255))

    char_p = os.path.join(OUT_DIR, "wt_characters_sheet.png")
    sheet.convert("RGB").save(char_p)
    print(f"Saved {char_p}")

    # 2. All-18-Shots Contact Sheet (6x3)
    sample_times = [
        ("S01 Hook", 1.2), ("S02 Rewind", 4.1), ("S03 Shared", 7.3), ("S04 Stop 1", 9.6), ("S05 Cyan Seam", 12.9), ("S06 Rail Print", 15.6),
        ("S07 Coffee", 17.8), ("S08 Wipe", 20.9), ("S09 Express", 23.4), ("S10 Stop 12", 26.2), ("S11 1 Inch", 28.8), ("S12 2 Years", 31.6),
        ("S13 Slam", 34.3), ("S14 Stub/Coil", 36.4), ("S15 Unsent", 39.8), ("S16 Tear Seam", 43.0), ("S17 Sunrise", 47.4), ("S18 Outro", 50.6),
    ]
    tw, th = 270, 480
    cols, rows = 6, 3
    grid = Image.new("RGB", (cols * tw, rows * th), (18, 20, 26))
    gd = ImageDraw.Draw(grid)
    for idx, (label, ts) in enumerate(sample_times):
        fr = render_frame(ts).convert("RGB").resize((tw, th), Image.LANCZOS)
        gx, gy = (idx % cols) * tw, (idx // cols) * th
        grid.paste(fr, (gx, gy))
        gd.rectangle((gx + 6, gy + 6, gx + 178, gy + 34), fill=(18, 20, 28))
        gd.text((gx + 12, gy + 10), f"{label} ({ts:.1f}s)", font=_font(F_ENV, 16), fill=(248, 244, 232))
    grid_p = os.path.join(OUT_DIR, "wt_all_18_shots.png")
    grid.save(grid_p)
    print(f"Saved {grid_p}")

    # 3. Critical Motion Strips (S09 Express, S15 Dissolve, S16 Tear)
    strip_defs = [
        ("S09 EXPRESS JUMP", [21.75, 22.15, 22.65, 23.35, 24.20]),
        ("S15 UNSENT DISSOLVE", [38.05, 38.70, 39.80, 40.95, 41.55]),
        ("S16 TEAR HERE TWIST", [42.45, 42.95, 43.45, 43.75, 44.45]),
    ]
    mw, mh = 225, 400
    mimg = Image.new("RGB", (5 * mw, 3 * (mh + 34)), (16, 18, 24))
    md = ImageDraw.Draw(mimg)
    for r, (title, times) in enumerate(strip_defs):
        y0 = r * (mh + 34)
        md.text((14, y0 + 6), title, font=_font(F_ENV, 22), fill=(244, 214, 152))
        for c, ts in enumerate(times):
            fr = render_frame(ts).convert("RGB").resize((mw, mh), Image.LANCZOS)
            mimg.paste(fr, (c * mw, y0 + 34))
            md.text((c * mw + 8, y0 + 40), f"{ts:.2f}s", font=_font(F_ENV, 16), fill=(255, 255, 255))
    strip_p = os.path.join(OUT_DIR, "wt_motion_strips.png")
    mimg.save(strip_p)
    print(f"Saved {strip_p}")


# ---------------------------------------------------------------------------
# Parallel Full Video Renderer -> H.264 yuv420p bt709 avc1
# ---------------------------------------------------------------------------
def _render_worker(frame_idx: int) -> bytes:
    return render_frame(frame_idx / float(FPS)).convert("RGB").tobytes()


def render_full_video():
    t0 = time.time()
    out_mp4 = os.path.join(OUT_DIR, "wrong_train_silent.mp4")
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
        "-i", "pipe:0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
        "-tag:v", "avc1", "-movflags", "+faststart",
        out_mp4,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    workers = max(2, min(8, (os.cpu_count() or 4)))
    print(f"Rendering {TOTAL_FRAMES} frames ({DURATION}s @ {FPS}fps) using {workers} workers...")
    with mp.Pool(workers) as pool:
        for idx, raw in enumerate(pool.imap(_render_worker, range(TOTAL_FRAMES), chunksize=6)):
            proc.stdin.write(raw)
            if (idx + 1) % 150 == 0 or idx + 1 == TOTAL_FRAMES:
                el = time.time() - t0
                print(f"  {idx+1}/{TOTAL_FRAMES} frames ({(idx+1)/el:.1f} fps, {el:.1f}s elapsed)")
    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg exited with {rc}")
    print(f"Rendered silent video -> {out_mp4} in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--previews", action="store_true")
    ap.add_argument("--render", action="store_true")
    args = ap.parse_args()
    if args.previews or not (args.previews or args.render):
        build_previews()
    if args.render:
        render_full_video()
