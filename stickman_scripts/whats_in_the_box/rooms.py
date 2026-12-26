"""Rich nocturnal holiday winter environments, split rooms, gift boxes, rising earned gifts & cached titles."""

from __future__ import annotations

import math
import os
from typing import Dict, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from config import (
    WIDTH,
    HEIGHT,
    NIGHT_TOP,
    NIGHT_MID,
    NIGHT_HORIZON,
    ROOM_WARM_BG,
    ROOM_WARM_FLOOR,
    ROOM_COLD_BG,
    ROOM_COLD_FLOOR,
    SNOW_LIGHT,
    TEXT_LIGHT,
    CYAN,
    PHONE_BLUE,
    EMERALD,
    PINE_DARK,
    PINE_MID,
    CORAL_RED,
    AMBER,
    GOLD,
    GOLD_BRIGHT,
    DUST_GREY,
    get_font,
)
from easing import clamp, lerp, ease_out_cubic, ease_out_back


class WinterAssets:
    def __init__(self) -> None:
        self.sky_full = self._bake_sky(WIDTH, HEIGHT)
        self.amber_cone = self._bake_cone(340, 220, AMBER)
        self.blue_cone = self._bake_cone(280, 260, PHONE_BLUE)
        self.gold_shaft = self._bake_gold_shaft(620, 620)
        self.gold_burst = self._bake_radial(520, GOLD, GOLD_BRIGHT)
        self.soft_gold = self._bake_radial(360, AMBER, GOLD_BRIGHT)
        rng = np.random.default_rng(1226)
        self.snowflakes = [
            (float(rng.uniform(0, WIDTH)), float(rng.uniform(0, HEIGHT)), float(rng.uniform(2.0, 5.5)), float(rng.uniform(35.0, 95.0)), float(rng.uniform(0, 6.28)))
            for _ in range(70)
        ]

    def _bake_sky(self, w: int, h: int) -> Image.Image:
        yy = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
        t1 = np.clip(yy / 0.55, 0.0, 1.0)
        t2 = np.clip((yy - 0.55) / 0.45, 0.0, 1.0)
        r = np.where(yy < 0.55, NIGHT_TOP[0] + (NIGHT_MID[0] - NIGHT_TOP[0]) * t1, NIGHT_MID[0] + (NIGHT_HORIZON[0] - NIGHT_MID[0]) * t2)
        g = np.where(yy < 0.55, NIGHT_TOP[1] + (NIGHT_MID[1] - NIGHT_TOP[1]) * t1, NIGHT_MID[1] + (NIGHT_HORIZON[1] - NIGHT_MID[1]) * t2)
        b = np.where(yy < 0.55, NIGHT_TOP[2] + (NIGHT_MID[2] - NIGHT_TOP[2]) * t1, NIGHT_MID[2] + (NIGHT_HORIZON[2] - NIGHT_MID[2]) * t2)
        rgb = np.stack([r, g, b], axis=-1)
        img = Image.fromarray(np.broadcast_to(rgb, (h, w, 3)).astype(np.uint8).copy(), mode="RGB")
        rng = np.random.default_rng(707)
        d = ImageDraw.Draw(img, "RGBA")
        for _ in range(55):
            sx, sy = int(rng.integers(0, w)), int(rng.integers(0, int(h * 0.45)))
            sr = int(rng.integers(1, 3))
            d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(220, 245, 248, int(rng.integers(45, 130))))
        return img

    def _bake_cone(self, w: int, h: int, col: Tuple[int, int, int]) -> Image.Image:
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.polygon([(w * 0.44, 0), (w * 0.56, 0), (w * 0.94, h), (w * 0.06, h)], fill=(*col, 58))
        return img.filter(ImageFilter.GaussianBlur(radius=18))

    def _bake_gold_shaft(self, w: int, h: int) -> Image.Image:
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.polygon([(w * 0.36, h * 0.95), (w * 0.64, h * 0.95), (w * 0.92, h * 0.08), (w * 0.08, h * 0.08)], fill=(*GOLD_BRIGHT, 118))
        d.polygon([(w * 0.42, h * 0.95), (w * 0.58, h * 0.95), (w * 0.78, h * 0.14), (w * 0.22, h * 0.14)], fill=(*GOLD, 95))
        return img.filter(ImageFilter.GaussianBlur(radius=34))

    def _bake_radial(self, size: int, outer: Tuple[int, int, int], inner: Tuple[int, int, int]) -> Image.Image:
        img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        c = size // 2
        d.ellipse([c - size * 0.34, c - size * 0.34, c + size * 0.34, c + size * 0.34], fill=(*outer, 130))
        d.ellipse([c - size * 0.16, c - size * 0.16, c + size * 0.16, c + size * 0.16], fill=(*inner, 225))
        return img.filter(ImageFilter.GaussianBlur(radius=size * 0.11))


def draw_snow(canvas: Image.Image, assets: WinterAssets, t: float, alpha: float = 1.0, region: Tuple[int, int, int, int] | None = None) -> None:
    if alpha <= 0.02:
        return
    d = ImageDraw.Draw(canvas, "RGBA")
    rx0, ry0, rx1, ry1 = region if region else (0, 0, WIDTH, HEIGHT)
    for bx, by, r, spd, ph in assets.snowflakes:
        y = (by + t * spd) % HEIGHT
        x = (bx + math.sin(t * 0.8 + ph) * 28.0) % WIDTH
        if rx0 <= x <= rx1 and ry0 <= y <= ry1:
            sa = int(clamp(alpha) * (105 + 115 * (r / 5.5)))
            d.ellipse([x - r, y - r, x + r, y + r], fill=(*SNOW_LIGHT, sa))


def draw_pine_tree(draw: ImageDraw.ImageDraw, cx: float, base_y: float, height: float, lit: bool = False) -> None:
    for tier in range(3):
        t_y = base_y - height * (0.28 + tier * 0.25)
        w = height * (0.34 - tier * 0.075)
        h_t = height * 0.42
        draw.polygon([(cx, t_y - h_t), (cx - w, t_y), (cx + w, t_y)], fill=PINE_DARK if tier < 2 else PINE_MID)
    # Warm festive fairy lights on Builder's tree!
    if lit:
        for lx_f, ly_f, col in ((-0.12, 0.35, GOLD), (0.08, 0.42, CORAL_RED), (-0.06, 0.58, GOLD_BRIGHT), (0.10, 0.65, EMERALD), (0.0, 0.80, GOLD)):
            px, py = cx + lx_f * height, base_y - ly_f * height
            draw.ellipse([px - 5, py - 5, px + 5, py + 5], fill=(*col, 240))
        # Little golden star on top
        sx, sy = cx, base_y - height * 0.96
        draw.ellipse([sx - 8, sy - 8, sx + 8, sy + 8], fill=(*GOLD_BRIGHT, 255))


def draw_twin_houses_vista(canvas: Image.Image, assets: WinterAssets, t: float, dawn: float = 0.0, left_bright: float = 1.0, right_bright: float = 0.25) -> None:
    """Establishing snowy twin-homes vista under Boxing Day midnight sky."""
    d = ImageDraw.Draw(canvas, "RGBA")
    ground_y = 1360

    # Distant snow hills
    d.ellipse([-260, 1220, 740, 1620], fill=(16, 46, 56, 255))
    d.ellipse([360, 1240, 1340, 1620], fill=(12, 38, 48, 255))
    d.rectangle([0, ground_y, WIDTH, HEIGHT], fill=(22, 52, 62, 255))
    # Subtle snow drift sheen
    d.ellipse([-120, ground_y - 36, WIDTH + 120, ground_y + 120], fill=(175, 212, 222, 42))

    # Pines flanking the houses
    draw_pine_tree(d, 105, ground_y + 10, 290, lit=False)
    draw_pine_tree(d, 540, ground_y - 10, 215, lit=False)
    draw_pine_tree(d, 975, ground_y + 10, 275, lit=False)

    # LEFT HOUSE (The Builder — glowing warm amber window!)
    hx0, hx1, hy_bot, hy_top = 155, 485, ground_y + 15, 1045
    d.rectangle([hx0, hy_top, hx1, hy_bot], fill=(20, 36, 42, 255), outline=(44, 78, 86, 255), width=3)
    d.polygon([(hx0 - 30, hy_top + 6), ((hx0 + hx1) // 2, hy_top - 125), (hx1 + 30, hy_top + 6)], fill=(14, 28, 34, 255))
    # Snow cap on roof
    d.polygon([(hx0 - 32, hy_top + 8), ((hx0 + hx1) // 2, hy_top - 128), (hx1 + 32, hy_top + 8), (hx1 + 10, hy_top + 12), ((hx0 + hx1) // 2, hy_top - 104), (hx0 - 10, hy_top + 12)], fill=(*SNOW_LIGHT, 215))
    # Chimney + gentle smoke puff
    d.rectangle([hx1 - 85, hy_top - 120, hx1 - 45, hy_top - 45], fill=(28, 40, 46, 255))
    for k in range(3):
        st = (t * 0.45 + k * 0.33) % 1.0
        sx = hx1 - 65 + math.sin(st * 5.0 + k) * 18.0 + st * 28.0
        sy = hy_top - 126 - st * 125.0
        sr = 12 + st * 24
        d.ellipse([sx - sr, sy - sr * 0.8, sx + sr, sy + sr * 0.8], fill=(210, 232, 238, int((1.0 - st) * 75)))
    # Warm glowing window
    wx0, wy0, wx1, wy1 = hx0 + 62, hy_top + 92, hx0 + 188, hy_top + 205
    if left_bright > 0.1:
        g_sz = 360
        glow = assets.soft_gold.resize((g_sz, g_sz), Image.Resampling.BILINEAR)
        canvas.paste(glow, (int((wx0 + wx1) * 0.5 - g_sz // 2), int((wy0 + wy1) * 0.5 - g_sz // 2)), glow)
    d = ImageDraw.Draw(canvas, "RGBA")
    d.rectangle([wx0, wy0, wx1, wy1], fill=(*AMBER, int(215 * left_bright)), outline=(68, 52, 36, 255), width=5)
    d.line([(wx0, (wy0 + wy1) // 2), (wx1, (wy0 + wy1) // 2)], fill=(48, 36, 26, 255), width=4)
    d.line([((wx0 + wx1) // 2, wy0), ((wx0 + wx1) // 2, wy1)], fill=(48, 36, 26, 255), width=4)
    # Door
    d.rectangle([hx1 - 108, hy_bot - 128, hx1 - 38, hy_bot], fill=(64, 38, 26, 255))

    # RIGHT HOUSE (The Waiter — chilly dim blue window)
    rx0, rx1 = 595, 925
    d.rectangle([rx0, hy_top, rx1, hy_bot], fill=(14, 24, 34, 255), outline=(34, 52, 68, 255), width=3)
    d.polygon([(rx0 - 30, hy_top + 6), ((rx0 + rx1) // 2, hy_top - 125), (rx1 + 30, hy_top + 6)], fill=(10, 18, 26, 255))
    d.polygon([(rx0 - 32, hy_top + 8), ((rx0 + rx1) // 2, hy_top - 128), (rx1 + 32, hy_top + 8), (rx1 + 10, hy_top + 12), ((rx0 + rx1) // 2, hy_top - 104), (rx0 - 10, hy_top + 12)], fill=(*SNOW_LIGHT, 195))
    rwx0, rwx1 = rx0 + 135, rx0 + 260
    d.rectangle([rwx0, wy0, rwx1, wy1], fill=(*PHONE_BLUE, int(95 + 65 * math.sin(t * 7.0) * 0.25)), outline=(34, 48, 62, 255), width=5)
    d.line([(rwx0, (wy0 + wy1) // 2), (rwx1, (wy0 + wy1) // 2)], fill=(24, 34, 44, 255), width=4)
    d.line([((rwx0 + rwx1) // 2, wy0), ((rwx0 + rwx1) // 2, wy1)], fill=(24, 34, 44, 255), width=4)
    d.rectangle([rx0 + 40, hy_bot - 128, rx0 + 110, hy_bot], fill=(28, 36, 46, 255))

    # Soft dawn brightening veil
    if dawn > 0.01:
        d.rectangle([0, 0, WIDTH, HEIGHT], fill=(215, 232, 238, int(clamp(dawn) * 58)))


def draw_builder_room(canvas: Image.Image, assets: WinterAssets, x0: int, w: int, floor_y: int, t: float, warm_boost: float = 0.0, with_desk: bool = True) -> None:
    """Cozy dark pine workshop with warm brass desk lamp, laptop, steaming mug, decorated tree & snowy window."""
    d = ImageDraw.Draw(canvas, "RGBA")
    d.rectangle([x0, 0, x0 + w, floor_y], fill=(*ROOM_WARM_BG, 255))
    d.rectangle([x0, floor_y, x0 + w, HEIGHT], fill=(*ROOM_WARM_FLOOR, 255))
    d.line([(x0, floor_y), (x0 + w, floor_y)], fill=(86, 66, 44, 255), width=5)

    # Snowy window showing midnight sky outside
    wx0, wy0, wx1, wy1 = x0 + int(w * 0.14), 560, x0 + int(w * 0.56), 860
    d.rectangle([wx0, wy0, wx1, wy1], fill=(10, 32, 46, 255), outline=(76, 58, 40, 255), width=6)
    d.line([(wx0, (wy0 + wy1) // 2), (wx1, (wy0 + wy1) // 2)], fill=(76, 58, 40, 255), width=4)
    d.line([((wx0 + wx1) // 2, wy0), ((wx0 + wx1) // 2, wy1)], fill=(76, 58, 40, 255), width=4)
    draw_snow(canvas, assets, t, alpha=0.85, region=(wx0 + 4, wy0 + 4, wx1 - 4, wy1 - 4))
    d = ImageDraw.Draw(canvas, "RGBA")

    # Small decorated holiday pine tree in corner
    draw_pine_tree(d, x0 + w * 0.82, floor_y, 265, lit=True)

    if with_desk:
        # Little wooden desk chair under Builder!
        cx_ch = x0 + 150
        d.rectangle([cx_ch - 32, floor_y - 90, cx_ch + 28, floor_y - 78], fill=(78, 52, 34, 255))
        d.rectangle([cx_ch - 32, floor_y - 165, cx_ch - 20, floor_y - 78], fill=(64, 42, 28, 255))
        d.rectangle([cx_ch - 24, floor_y - 78, cx_ch - 14, floor_y], fill=(56, 38, 24, 255))
        d.rectangle([cx_ch + 12, floor_y - 78, cx_ch + 22, floor_y], fill=(56, 38, 24, 255))

        # Warm wood desk + brass desk lamp (cone cropped strictly above desktop!)
        dx0, dx1, dy = x0 + int(w * 0.34), x0 + int(w * 0.72), floor_y - 122
        d.rectangle([dx0, dy, dx1, dy + 14], fill=(92, 62, 38, 255))
        d.rectangle([dx0 + 12, dy + 14, dx0 + 24, floor_y], fill=(66, 44, 28, 255))
        d.rectangle([dx1 - 24, dy + 14, dx1 - 12, floor_y], fill=(66, 44, 28, 255))
        # Open laptop
        d.polygon([(dx0 + 40, dy), (dx0 + 96, dy), (dx0 + 108, dy - 34), (dx0 + 98, dy - 34), (dx0 + 88, dy - 4), (dx0 + 40, dy - 4)], fill=(215, 232, 235, 235))
        # Steaming mug
        mx = dx0 + 138
        d.rounded_rectangle([mx, dy - 26, mx + 22, dy], radius=4, fill=(232, 72, 85, 255))
        for k in range(2):
            st = (t * 0.8 + k * 0.5) % 1.0
            sy = dy - 32 - st * 34
            sx = mx + 11 + math.sin(st * 7.0 + k) * 5
            d.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=(235, 240, 240, int((1.0 - st) * 140)))
        lx, ly = dx1 - 36, dy - 102
        d.line([(dx1 - 22, dy), (dx1 - 18, ly + 12), (lx, ly)], fill=(212, 168, 76, 255), width=4)
        d.polygon([(lx - 18, ly + 14), (lx + 18, ly + 14), (lx + 8, ly - 4), (lx - 8, ly - 4)], fill=(*AMBER, 255))
        # Crop cone cleanly at desktop so light never passes through solid wood!
        cone_h = max(12, dy - (ly + 10))
        cone = assets.amber_cone.resize((220, cone_h), Image.Resampling.BILINEAR)
        canvas.paste(cone, (int(lx - 110), int(ly + 10)), cone)

    if warm_boost > 0.02:
        d = ImageDraw.Draw(canvas, "RGBA")
        d.rectangle([x0, 0, x0 + w, HEIGHT], fill=(*GOLD, int(clamp(warm_boost) * 44)))


def draw_waiter_room(canvas: Image.Image, assets: WinterAssets, x0: int, w: int, floor_y: int, t: float, with_couch: bool = True, with_phone_glow: bool = True) -> None:
    """Cold dark slate-blue room with optional slouch sofa, phone blue screen glare, and unlit window."""
    d = ImageDraw.Draw(canvas, "RGBA")
    d.rectangle([x0, 0, x0 + w, floor_y], fill=(*ROOM_COLD_BG, 255))
    d.rectangle([x0, floor_y, x0 + w, HEIGHT], fill=(*ROOM_COLD_FLOOR, 255))
    d.line([(x0, floor_y), (x0 + w, floor_y)], fill=(38, 54, 70, 255), width=4)

    wx0, wy0, wx1, wy1 = x0 + int(w * 0.44), 560, x0 + int(w * 0.86), 860
    d.rectangle([wx0, wy0, wx1, wy1], fill=(8, 22, 34, 255), outline=(38, 54, 70, 255), width=6)
    d.line([(wx0, (wy0 + wy1) // 2), (wx1, (wy0 + wy1) // 2)], fill=(38, 54, 70, 255), width=4)
    d.line([((wx0 + wx1) // 2, wy0), ((wx0 + wx1) // 2, wy1)], fill=(38, 54, 70, 255), width=4)
    draw_snow(canvas, assets, t, alpha=0.80, region=(wx0 + 4, wy0 + 4, wx1 - 4, wy1 - 4))
    d = ImageDraw.Draw(canvas, "RGBA")

    if with_couch:
        sx0, sx1 = x0 + int(w * 0.14), x0 + int(w * 0.62)
        d.rounded_rectangle([sx0, floor_y - 102, sx0 + 36, floor_y], radius=8, fill=(32, 44, 58, 255))
        d.rounded_rectangle([sx0 + 24, floor_y - 68, sx1, floor_y - 14], radius=10, fill=(38, 52, 68, 255))
        d.rectangle([sx0 + 28, floor_y - 14, sx0 + 42, floor_y], fill=(22, 30, 40, 255))
        d.rectangle([sx1 - 28, floor_y - 14, sx1 - 14, floor_y], fill=(22, 30, 40, 255))

    if with_phone_glow:
        flick = 0.72 + 0.28 * math.sin(t * 9.5)
        cone = assets.blue_cone
        if flick < 0.95:
            r, g, b, al = cone.split()
            cone = Image.merge("RGBA", (r, g, b, al.point(lambda v: int(v * flick))))
        canvas.paste(cone, (int(x0 + w * 0.36 - 140), floor_y - 260), cone)
        # Tiny glowing phone screen right in Waiter's hands!
        d = ImageDraw.Draw(canvas, "RGBA")
        px, py = x0 + 206, floor_y - 150
        d.rounded_rectangle([px - 5, py - 14, px + 5, py + 12], radius=2, fill=(175, 224, 255, 245))


def draw_gift_box(
    canvas: Image.Image,
    assets: WinterAssets,
    cx: float,
    floor_y: float,
    size: float = 190.0,
    ribbon_col: Tuple[int, int, int] = CORAL_RED,
    lid_open: float = 0.0,
    is_earned: bool = False,
    dust_u: float = -1.0,
    t: float = 0.0,
) -> None:
    """Crisp festive wrapped Boxing Day gift box with hinged lifting lid, golden beam or hollow dust!"""
    d = ImageDraw.Draw(canvas, "RGBA")
    hw = size * 0.56
    h = size * 0.76
    x0, y0, x1, y1 = cx - hw, floor_y - h, cx + hw, floor_y

    # Radiant soft blurred volumetric golden shaft behind rising gifts (Builder!)
    if is_earned and lid_open > 0.08:
        gi = ease_out_cubic(lid_open)
        sz = int(680 * (0.45 + 0.65 * gi))
        burst = assets.gold_burst.resize((sz, sz), Image.Resampling.BILINEAR)
        canvas.paste(burst, (int(cx - sz // 2), int(y0 - 40 - sz * 0.42)), burst)
        sh_sz = int(580 * (0.7 + 0.35 * gi))
        shaft = assets.gold_shaft.resize((sh_sz, sh_sz), Image.Resampling.BILINEAR)
        canvas.paste(shaft, (int(cx - sh_sz // 2), int(y0 - sh_sz + 32)), shaft)
        d = ImageDraw.Draw(canvas, "RGBA")

    # Empty hollow interior shadow when lid opens
    if lid_open > 0.05:
        int_col = (20, 26, 34, 255) if not is_earned else (255, 224, 130, 255)
        d.rectangle([x0 + 6, y0 - 6, x1 - 6, y0 + 26], fill=int_col)

    # Box body
    box_col = (22, 62, 54, 255) if is_earned else (36, 48, 62, 255)
    box_outline = (58, 128, 108, 255) if is_earned else (72, 88, 108, 255)
    d.rounded_rectangle([x0, y0, x1, y1], radius=8, fill=box_col, outline=box_outline, width=4)
    d.rectangle([cx - 14, y0, cx + 14, y1], fill=(*ribbon_col, 255))

    # Hinged/resting lid (pushed cleanly to the RIGHT away from the character, never hovering like a UFO!)
    lid_w = hw + 12
    lid_h = 34
    e = ease_out_cubic(lid_open)
    if e < 0.01:
        lcx, ly0 = cx, y0 - lid_h
        d.rounded_rectangle([lcx - lid_w, ly0, lcx + lid_w, ly0 + lid_h], radius=6, fill=box_col, outline=box_outline, width=4)
        d.rectangle([lcx - 14, ly0, lcx + 14, ly0 + lid_h], fill=(*ribbon_col, 255))
        d.ellipse([lcx - 36, ly0 - 22, lcx - 2, ly0 + 4], outline=(*ribbon_col, 255), width=7)
        d.ellipse([lcx + 2, ly0 - 22, lcx + 36, ly0 + 4], outline=(*ribbon_col, 255), width=7)
    else:
        # Lid smoothly flips/settles tilted neatly onto the floor beside the right side of the box!
        lid_img = Image.new("RGBA", (int(lid_w * 2.4), 120), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lid_img)
        lx_c, ly_c = lid_img.size[0] * 0.5, 68
        ld.rounded_rectangle([lx_c - lid_w, ly_c - lid_h * 0.5, lx_c + lid_w, ly_c + lid_h * 0.5], radius=6, fill=box_col, outline=box_outline, width=4)
        ld.rectangle([lx_c - 14, ly_c - lid_h * 0.5, lx_c + 14, ly_c + lid_h * 0.5], fill=(*ribbon_col, 255))
        ld.ellipse([lx_c - 34, ly_c - lid_h * 0.5 - 20, lx_c - 2, ly_c - lid_h * 0.5 + 4], outline=(*ribbon_col, 255), width=6)
        ld.ellipse([lx_c + 2, ly_c - lid_h * 0.5 - 20, lx_c + 34, ly_c - lid_h * 0.5 + 4], outline=(*ribbon_col, 255), width=6)
        angle = -e * 62.0  # flips cleanly open off the right hinge!
        rot = lid_img.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
        # Anchor cleanly near right edge of box as it swings down to rest
        dest_x = int(x1 + e * 38.0 - rot.size[0] * 0.36)
        dest_y = int(lerp(y0 - 48.0, floor_y - rot.size[1] * 0.88, e))
        canvas.paste(rot, (dest_x, dest_y), rot)
        d = ImageDraw.Draw(canvas, "RGBA")

    # Rising symbolic glowing gifts (Builder: Golden Star + Radiant Crown/Orb + Emerald Sparkles!)
    if is_earned and lid_open > 0.25:
        ru = ease_out_back(clamp((lid_open - 0.25) / 0.75))
        sy = y0 - 155.0 * ru + math.sin(t * 3.0) * 10.0
        # 5-point golden star rising cleanly above the open box!
        pts = []
        for k in range(10):
            ang = -math.pi * 0.5 + k * math.pi / 5.0
            rad = (54.0 if k % 2 == 0 else 23.0) * clamp(ru, 0.2, 1.08)
            pts.append((cx + math.cos(ang) * rad, sy + math.sin(ang) * rad))
        d.polygon(pts, fill=(*GOLD, 255))
        d.line(pts + [pts[0]], fill=(*GOLD_BRIGHT, 255), width=4)
        # Orbiting floating golden sparks
        for i in range(10):
            ang = t * 1.4 + i * 0.628
            rx = cx + math.cos(ang) * (95.0 + (i % 3) * 28.0)
            ry = sy + math.sin(ang * 1.2) * 58.0 - (i % 2) * 35.0
            d.ellipse([rx - 4, ry - 4, rx + 4, ry + 4], fill=(*GOLD_BRIGHT, 215))

    # Hollow cold dust puff (Waiter: EMPTY box!)
    if not is_earned and 0.0 <= dust_u <= 1.0:
        eu = ease_out_cubic(dust_u)
        fa = int((1.0 - eu) * 165)
        for k in range(5):
            px = cx + (k - 2) * 26.0 * (0.4 + eu * 1.4)
            py = y0 - 20.0 - eu * (85.0 + (k % 2) * 35.0)
            pr = 16.0 + eu * 38.0
            d.ellipse([px - pr, py - pr * 0.72, px + pr, py + pr * 0.72], fill=(*DUST_GREY, fa))


# Cached compact upper-sky Cinema Side Hairlines title writeups (Style 5 — fast!)
_TITLE_CACHE: Dict = {}


def draw_title_writeup(
    canvas: Image.Image,
    eyebrow: str,
    title: str,
    alpha: float,
    accent: Tuple[int, int, int] = GOLD,
    subtitle: str = "",
    slide_px: float = 0.0,
) -> None:
    """Style 5: theatrical wide-tracked Constantia serif flanked by delicate side hairlines."""
    if alpha <= 0.01:
        return
    a = clamp(alpha)
    key = (eyebrow, title, subtitle, accent)
    strip = _TITLE_CACHE.get(key)
    if strip is None:
        strip = Image.new("RGBA", (WIDTH, 250), (0, 0, 0, 0))
        od = ImageDraw.Draw(strip)
        cx = WIDTH * 0.5
        clean_title = title.rstrip(".").strip().upper()
        # Letter-space cleanly while auto-fitting so flanking hairlines always show (>= 90 px each side)
        sep = "  " if len(clean_title) <= 12 else " "
        spaced = sep.join(clean_title)
        t_size = 52
        font_path = r"C:\Windows\Fonts\constan.ttf"
        from PIL import ImageFont
        tfont = ImageFont.truetype(font_path, t_size) if os.path.exists(font_path) else get_font(t_size)
        tb = od.textbbox((0, 0), spaced, font=tfont)
        while tb[2] - tb[0] > WIDTH - 240 and t_size > 30:
            t_size -= 2
            tfont = ImageFont.truetype(font_path, t_size) if os.path.exists(font_path) else get_font(t_size)
            tb = od.textbbox((0, 0), spaced, font=tfont)
        tw = tb[2] - tb[0]
        ty = 64
        od.text((cx - tw * 0.5 + 2, ty + 3), spaced, font=tfont, fill=(4, 14, 22, 215))
        od.text((cx - tw * 0.5, ty), spaced, font=tfont, fill=(248, 241, 224, 255))

        # Flanking thin horizontal hairlines on LEFT & RIGHT (NO underline!)
        mid_y = ty + (tb[3] + tb[1]) * 0.5
        od.line([(56, mid_y), (cx - tw * 0.5 - 26, mid_y)], fill=(*accent, 215), width=2)
        od.line([(cx + tw * 0.5 + 26, mid_y), (WIDTH - 56, mid_y)], fill=(*accent, 215), width=2)

        # Tiny wide-tracked theatrical subtitle line below (using eyebrow/subtitle)
        sub_txt = (eyebrow if eyebrow else subtitle).strip().upper()
        if sub_txt:
            sub_size = 24
            sfont = ImageFont.truetype(font_path, sub_size) if os.path.exists(font_path) else get_font(sub_size)
            sub_spaced = "·   " + " ".join(sub_txt) + "   ·"
            sb = od.textbbox((0, 0), sub_spaced, font=sfont)
            while sb[2] - sb[0] > WIDTH - 140 and sub_size > 16:
                sub_size -= 2
                sfont = ImageFont.truetype(font_path, sub_size) if os.path.exists(font_path) else get_font(sub_size)
                sb = od.textbbox((0, 0), sub_spaced, font=sfont)
            sw = sb[2] - sb[0]
            sy = ty + (tb[3] - tb[1]) + 44
            od.text((cx - sw * 0.5 + 1, sy + 2), sub_spaced, font=sfont, fill=(4, 14, 22, 180))
            od.text((cx - sw * 0.5, sy), sub_spaced, font=sfont, fill=(198, 228, 226, 210))

        _TITLE_CACHE[key] = strip

    if a < 0.995:
        r, g, b, al = strip.split()
        blit = Image.merge("RGBA", (r, g, b, al.point(lambda v: int(v * a))))
    else:
        blit = strip
    canvas.paste(blit, (0, int(HEIGHT * 0.115 + slide_px)), blit)
