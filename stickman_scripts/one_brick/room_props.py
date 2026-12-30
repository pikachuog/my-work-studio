"""Pre-baked stylized 3D dark-navy room assets and all scene props for 'One Brick'."""

from __future__ import annotations

import math
from typing import Dict, List, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from config import (
    WIDTH,
    HEIGHT,
    NAVY_WALL_LIT,
    NAVY_WALL_MID,
    NAVY_WALL_DARK,
    FLOOR_WOOD_LIT,
    FLOOR_WOOD_DARK,
    CAL_PAPER,
    CAL_PAPER_SH,
    CAL_HEADER_RED,
    CAL_INK,
    NOTE_YELLOW,
    NOTE_YELLOW_SH,
    NOTE_INK,
    BRICK_RED,
    BRICK_RED_HI,
    BRICK_RED_SH,
    BRICK_CRACK,
    BRICK_STAMP,
    SPOT_COOL,
    SPARK_HOT,
    GOLD_WARM,
    GOLD_CORE,
    CHAIR_WOOD,
    CHAIR_WOOD_SH,
    CHAIR_WOOD_HI,
    get_font,
)
from easing import Vec2, RGB, clamp, lerp, lerp2, lerp_col, norm_t, smoothstep, ease_out_cubic, ease_in_out_sine


def _make_radial_glow(size: int, col: RGB, power: float = 2.0, peak_alpha: int = 220) -> Image.Image:
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    c = (size - 1) * 0.5
    r = np.hypot((xx - c) / c, (yy - c) / c)
    w = np.clip(1.0 - r, 0.0, 1.0) ** power
    rgba = np.zeros((size, size, 4), dtype=np.uint8)
    rgba[:, :, 0] = col[0]
    rgba[:, :, 1] = col[1]
    rgba[:, :, 2] = col[2]
    rgba[:, :, 3] = np.clip(w * peak_alpha, 0, 255).astype(np.uint8)
    return Image.fromarray(rgba, mode="RGBA")


def _make_spotlight_cone(w: int, h: int, col: RGB) -> Image.Image:
    """Soft volumetric overhead spotlight beam pre-baked once (zero per-frame blur!)."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx = w * 0.5
    # Layered translucent trapezoids blurred once at init
    for frac, a in [(1.0, 32), (0.76, 48), (0.48, 56)]:
        top_w = 34 * frac
        bot_w = (w * 0.44) * frac
        d.polygon(
            [(cx - top_w, 0), (cx + top_w, 0), (cx + bot_w, h - 40), (cx - bot_w, h - 40)],
            fill=(*col, a),
        )
    img = img.filter(ImageFilter.GaussianBlur(radius=28))
    # Fade smoothly near bottom edge
    arr = np.asarray(img, dtype=np.float32).copy()
    yy = np.linspace(0.0, 1.0, h)[:, None]
    fade = np.clip((1.0 - yy) * 3.2, 0.0, 1.0)
    arr[:, :, 3] *= fade
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGBA")


def _bake_navy_3d_room(floor_y: int = 1365) -> Image.Image:
    """Pre-bake the stylized 3D room with dark navy walls, baseboard molding, and perspective wood floorboards."""
    yy, xx = np.mgrid[0:HEIGHT, 0:WIDTH].astype(np.float32)
    arr = np.zeros((HEIGHT, WIDTH, 3), dtype=np.float32)

    # Back wall dark navy vignette (lit softly in center so flat black stickman pops crisply!)
    nx = (xx - WIDTH * 0.5) / (WIDTH * 0.62)
    ny = (yy - 860.0) / 760.0
    r2 = np.clip(nx * nx + ny * ny, 0.0, 1.5)
    wall_w = np.exp(-r2 * 1.25)

    for c in range(3):
        arr[:, :, c] = NAVY_WALL_DARK[c] + (NAVY_WALL_LIT[c] - NAVY_WALL_DARK[c]) * wall_w

    # Stylized 3D side wall corner folds (x < 92 and x > 988) slightly darker for authentic room depth!
    side_l = np.clip((96.0 - xx) / 96.0, 0.0, 1.0)
    side_r = np.clip((xx - (WIDTH - 96.0)) / 96.0, 0.0, 1.0)
    side_shade = 1.0 - 0.30 * np.maximum(side_l, side_r)
    arr *= side_shade[:, :, None]

    # Floor region (y >= floor_y): stylized perspective wooden floor
    fm = yy >= floor_y
    fy_u = np.clip((yy - floor_y) / float(HEIGHT - floor_y), 0.0, 1.0)
    fx_u = np.abs(xx - WIDTH * 0.5) / (WIDTH * 0.55)
    floor_light = np.exp(-(fx_u ** 2) * 1.35) * (1.0 - 0.55 * fy_u)
    for c in range(3):
        fl_c = FLOOR_WOOD_DARK[c] + (FLOOR_WOOD_LIT[c] - FLOOR_WOOD_DARK[c]) * floor_light
        arr[:, :, c] = np.where(fm, fl_c, arr[:, :, c])

    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")
    d = ImageDraw.Draw(img, "RGBA")

    # Subtle ceiling corner molding & vertical side-wall corner seams
    d.line([(94, 0), (94, floor_y)], fill=(7, 11, 22, 175), width=4)
    d.line([(WIDTH - 94, 0), (WIDTH - 94, floor_y)], fill=(7, 11, 22, 175), width=4)

    # Architectural baseboard along back wall + side walls
    bh = 34
    d.rectangle([94, floor_y - bh, WIDTH - 94, floor_y], fill=(14, 22, 42, 230))
    d.line([(94, floor_y - bh), (WIDTH - 94, floor_y - bh)], fill=(48, 70, 112, 150), width=3)
    d.line([(0, floor_y), (WIDTH, floor_y)], fill=(6, 9, 18, 220), width=4)

    # Subtle recessed navy wall wainscoting / panel lines for rich stylized 3D feel
    for px0, px1 in [(138, 350), (WIDTH - 350, WIDTH - 138)]:
        d.rectangle([px0, 990, px1, floor_y - bh - 30], outline=(38, 58, 96, 70), width=2)

    # Perspective wooden floorboard lines radiating from vanishing point (540, floor_y - 360)
    vp_x, vp_y = WIDTH * 0.5, floor_y - 360.0
    for i in range(-7, 8):
        bx = WIDTH * 0.5 + i * 168.0
        # Intersect ray (vp -> (bx, HEIGHT)) with y = floor_y
        u = (floor_y - vp_y) / (HEIGHT - vp_y)
        tx = vp_x + (bx - vp_x) * u
        d.line([(tx, floor_y), (bx, HEIGHT)], fill=(8, 10, 18, 130), width=2)
    # Subtle horizontal wood plank end-seams
    for k in range(1, 7):
        y_row = floor_y + int((HEIGHT - floor_y) * ((k / 7.0) ** 1.45))
        d.line([(0, y_row), (WIDTH, y_row)], fill=(9, 11, 20, 75), width=2)

    return img


class RoomAssets:
    """Pre-baked fast reusable assets (zero per-frame full-image blur!)."""

    def __init__(self) -> None:
        self.floor_y = 1365
        self.room_bg = _bake_navy_3d_room(self.floor_y)
        self.spot_cone = _make_spotlight_cone(560, 1280, SPOT_COOL)
        self.gold_glow_big = _make_radial_glow(920, GOLD_WARM, power=1.75, peak_alpha=185)
        self.gold_glow_core = _make_radial_glow(420, GOLD_CORE, power=2.1, peak_alpha=210)
        self.blue_ambient = _make_radial_glow(640, (66, 114, 188), power=2.0, peak_alpha=95)
        self.dust_puff_sprite = _make_radial_glow(88, (232, 228, 220), power=1.5, peak_alpha=155)
        self.fw_glows = {
            "gold": _make_radial_glow(320, (255, 208, 92), power=1.8, peak_alpha=185),
            "cyan": _make_radial_glow(320, (82, 224, 255), power=1.8, peak_alpha=185),
            "pink": _make_radial_glow(320, (255, 92, 152), power=1.8, peak_alpha=185),
            "green": _make_radial_glow(320, (112, 245, 168), power=1.8, peak_alpha=175),
        }
        self._note_cache: Dict[Tuple[str, int], Image.Image] = {}
        self._init_sticky_notes()

    def _init_sticky_notes(self) -> None:
        """Pre-render crisp rotated sticky notes ('Monday', 'next month', '2027') for instant pasting."""
        labels = ["Monday", "next month", "2027"]
        angles = [-16, -9, -4, 4, 10, 17]
        for lbl in labels:
            for ang in angles:
                nw, nh = 110, 96
                im = Image.new("RGBA", (nw + 16, nh + 16), (0, 0, 0, 0))
                d = ImageDraw.Draw(im)
                d.rounded_rectangle([11, 12, nw + 9, nh + 10], radius=5, fill=(5, 8, 16, 115))
                d.rounded_rectangle([8, 8, nw + 6, nh + 6], radius=4, fill=(*NOTE_YELLOW, 255))
                d.rectangle([8, 8, nw + 6, 22], fill=(*NOTE_YELLOW_SH, 130))
                fsize = 21 if len(lbl) <= 6 else 17
                font = get_font("hand", fsize)
                bb = font.getbbox(lbl)
                tw, th = bb[2] - bb[0], bb[3] - bb[1]
                tx = 8 + (nw - 2 - tw) * 0.5 - bb[0]
                ty = 16 + (nh - 12 - th) * 0.5 - bb[1]
                d.text((tx, ty), lbl, font=font, fill=(*NOTE_INK, 240))
                rot = im.rotate(ang, resample=Image.Resampling.BICUBIC, expand=True)
                self._note_cache[(lbl, ang)] = rot

    def get_note(self, label: str, angle: int) -> Image.Image:
        return self._note_cache[(label, angle)]


def paste_alpha(canvas: Image.Image, sprite: Image.Image, cx: float, cy: float, alpha: float = 1.0, scale: float = 1.0) -> None:
    if alpha <= 0.01:
        return
    sp = sprite
    if abs(scale - 1.0) > 0.02:
        nw = max(4, int(round(sp.width * scale)))
        nh = max(4, int(round(sp.height * scale)))
        sp = sp.resize((nw, nh), Image.Resampling.BILINEAR)
    if alpha < 0.98:
        a = sp.getchannel("A").point(lambda v: int(v * clamp(alpha)))
        sp = sp.copy()
        sp.putalpha(a)
    x = int(round(cx - sp.width * 0.5))
    y = int(round(cy - sp.height * 0.5))
    canvas.paste(sp, (x, y), sp)


# =============================================================================
# PROPS: GIANT WALL CALENDAR, SPOTLIGHT, CHAIR, WINDOW+FIREWORKS, BRICKS, WALL
# =============================================================================

def draw_giant_calendar(
    canvas: Image.Image,
    cx: float,
    cy: float,
    scale: float = 1.0,
    page_front: Tuple[str, str] = ("DECEMBER", "31"),
    page_back: Tuple[str, str] = ("JANUARY", "1"),
    flip_u: float = 0.0,
    warm_tint: float = 0.0,
) -> None:
    """Giant stylized 3D wall calendar with realistic page-curl flip physics."""
    d = ImageDraw.Draw(canvas, "RGBA")
    w = 365.0 * scale
    h = 415.0 * scale
    x0, y0 = cx - w * 0.5, cy - h * 0.5
    x1, y1 = cx + w * 0.5, cy + h * 0.5
    hdr_h = 98.0 * scale

    paper = lerp_col(CAL_PAPER, (252, 236, 198), warm_tint * 0.45)
    paper_sh = lerp_col(CAL_PAPER_SH, (218, 194, 152), warm_tint * 0.45)
    hdr_col = lerp_col(CAL_HEADER_RED, (212, 78, 56), warm_tint * 0.35)

    # Soft wall drop shadow & stacked paper thickness edges
    d.rounded_rectangle([x0 + 14 * scale, y0 + 18 * scale, x1 + 14 * scale, y1 + 18 * scale], radius=16 * scale, fill=(4, 7, 15, 160))
    for k in (3, 2, 1):
        off = k * 4.0 * scale
        d.rounded_rectangle([x0 + off * 0.4, y0 + off, x1 + off * 0.4, y1 + off], radius=14 * scale, fill=(*paper_sh, 255))

    def _draw_page(month: str, day: str, y_bot: float, shade: float = 0.0) -> None:
        if y_bot <= y0 + hdr_h + 4:
            return
        pc = lerp_col(paper, (148, 142, 134), shade)
        d.rounded_rectangle([x0, y0, x1, y_bot], radius=14 * scale, fill=(*pc, 255))
        d.rounded_rectangle([x0, y0, x1, y0 + hdr_h], radius=14 * scale, fill=(*hdr_col, 255))
        d.rectangle([x0, y0 + hdr_h - 16 * scale, x1, y0 + hdr_h], fill=(*hdr_col, 255))

        # Month label in crimson header
        fm = get_font("bold", max(14, int(round(34 * scale))))
        bm = fm.getbbox(month)
        d.text((cx - (bm[2] - bm[0]) * 0.5 - bm[0], y0 + hdr_h * 0.54 - (bm[3] - bm[1]) * 0.5 - bm[1]), month, font=fm, fill=(248, 244, 236, 255))

        # Giant crisp day number (only if enough vertical space during curl)
        avail_h = y_bot - (y0 + hdr_h)
        if avail_h > 90 * scale:
            fd = get_font("impact", max(28, int(round(188 * scale))))
            bd = fd.getbbox(day)
            dy_c = y0 + hdr_h + avail_h * 0.48
            d.text((cx - (bd[2] - bd[0]) * 0.5 - bd[0], dy_c - (bd[3] - bd[1]) * 0.5 - bd[1]), day, font=fd, fill=(*CAL_INK, 255))

    # Draw underlying target page first
    _draw_page(page_back[0], page_back[1], y1, shade=0.12 * (1.0 - clamp(flip_u)))

    # Draw curling front page if flip_u < 1.0
    if flip_u <= 0.005:
        _draw_page(page_front[0], page_front[1], y1, shade=0.0)
    elif flip_u < 0.995:
        # Realistic page lifting upward around top spine!
        # 0.0 -> 0.55: bottom lifts up to top header; 0.55 -> 1.0: flips over top edge
        if flip_u < 0.58:
            u = ease_in_out_sine(flip_u / 0.58)
            y_curl = lerp(y1, y0 + hdr_h + 6 * scale, u)
            sh_h = min(y1 - y_curl, 36 * scale * math.sin(u * math.pi))
            if sh_h > 2:
                d.rectangle([x0 + 4, y_curl, x1 - 4, y_curl + sh_h], fill=(10, 14, 26, int(90 * math.sin(u * math.pi))))
            _draw_page(page_front[0], page_front[1], y_curl, shade=0.10 * u)
            lip_h = 14 * scale * math.sin(u * math.pi)
            d.rectangle([x0, y_curl - lip_h, x1, y_curl], fill=(*paper_sh, 240))
        else:
            u = ease_out_cubic((flip_u - 0.58) / 0.42)
            # Page flipped above top spiral rings, settling behind
            flap_h = lerp(48 * scale, 180 * scale, math.sin(u * math.pi * 0.65)) * (1.0 - u * 0.88)
            if flap_h > 4:
                d.rounded_rectangle([x0 + 8 * scale, y0 - flap_h, x1 - 8 * scale, y0 + 6 * scale], radius=8 * scale, fill=(*paper_sh, int(235 * (1.0 - u * 0.7))))

    # Metallic twin spiral binding rings at top edge
    ring_col = (152, 164, 184, 255)
    ring_sh = (42, 48, 62, 255)
    for rx in (cx - w * 0.30, cx - w * 0.10, cx + w * 0.10, cx + w * 0.30):
        d.ellipse([rx - 10 * scale, y0 + 8 * scale, rx + 10 * scale, y0 + 28 * scale], fill=(24, 26, 34, 255))
        d.rounded_rectangle([rx - 5 * scale, y0 - 16 * scale, rx + 5 * scale, y0 + 20 * scale], radius=4 * scale, fill=ring_sh)
        d.rounded_rectangle([rx - 4 * scale, y0 - 18 * scale, rx + 3 * scale, y0 + 18 * scale], radius=3 * scale, fill=ring_col)


def draw_ceiling_spotlight(
    canvas: Image.Image,
    assets: RoomAssets,
    cx: float,
    top_y: float,
    beam_alpha: float = 0.0,
    spark_u: float = -1.0,
    t: float = 0.0,
) -> None:
    """Hanging overhead ceiling spotlight fixture + optional cool beam + electrical sparks."""
    if beam_alpha > 0.01:
        paste_alpha(canvas, assets.spot_cone, cx, top_y + 620.0, alpha=beam_alpha)

    d = ImageDraw.Draw(canvas, "RGBA")
    # Power cord from top ceiling
    d.line([(cx, 0), (cx, top_y)], fill=(18, 22, 32, 255), width=6)
    # Conical metal lamp shade
    d.polygon([(cx - 18, top_y), (cx + 18, top_y), (cx + 54, top_y + 52), (cx - 54, top_y + 52)], fill=(28, 34, 48, 255))
    d.line([(cx - 18, top_y), (cx - 54, top_y + 52)], fill=(78, 96, 128, 170), width=3)
    # Bulb rim (lit cool white when on, dark dead when off)
    bulb_col = lerp_col((26, 32, 46), (242, 248, 255), clamp(beam_alpha * 1.4))
    d.ellipse([cx - 46, top_y + 42, cx + 46, top_y + 62], fill=(*bulb_col, 255))

    # Crisp electrical sparks spraying downward when spotlight blows out!
    if 0.0 <= spark_u <= 1.0:
        fade = 1.0 - spark_u
        # Bright flash right at bulb mouth on first 0.25s
        if spark_u < 0.28:
            fa = (1.0 - spark_u / 0.28)
            paste_alpha(canvas, assets.gold_glow_core, cx, top_y + 56, alpha=fa * 0.90, scale=0.45)
        for i in range(18):
            ang = lerp(0.32, math.pi - 0.32, (i * 0.37 + 0.11) % 1.0)
            spd = 190.0 + (i % 5) * 75.0
            sx = cx + math.cos(ang) * spd * spark_u
            sy = (top_y + 55) + math.sin(ang) * spd * spark_u + 340.0 * (spark_u ** 2)
            vx = math.cos(ang) * 18.0 * fade
            vy = (math.sin(ang) * 18.0 + 30.0 * spark_u) * fade
            col = SPARK_HOT if i % 2 == 0 else (255, 252, 232)
            d.line([(sx - vx, sy - vy), (sx, sy)], fill=(*col, int(255 * fade)), width=max(2, int(4 * fade)))


def draw_wooden_chair(canvas: Image.Image, cx: float, floor_y: float, scale: float = 1.0, facing: int = 1, warm_tint: float = 0.0) -> None:
    """Stylized 3D wooden chair in profile/3-quarter view."""
    d = ImageDraw.Draw(canvas, "RGBA")
    f = float(facing)
    c_main = lerp_col(CHAIR_WOOD, (162, 108, 62), warm_tint * 0.5)
    c_hi = lerp_col(CHAIR_WOOD_HI, (224, 158, 92), warm_tint * 0.5)
    c_sh = CHAIR_WOOD_SH

    seat_w = 132.0 * scale
    seat_y = floor_y - 122.0 * scale
    back_y = floor_y - 278.0 * scale
    x_back = cx - seat_w * 0.48 * f
    x_front = cx + seat_w * 0.52 * f

    # Contact shadow under chair legs
    d.ellipse([cx - 86 * scale, floor_y - 12 * scale, cx + 86 * scale, floor_y + 14 * scale], fill=(4, 6, 12, 120))

    # Far legs (3D depth offset)
    ox = -22.0 * scale * f
    d.line([(x_back + ox, floor_y - 4 * scale), (x_back + ox - 8 * scale * f, back_y)], fill=(*c_sh, 255), width=int(12 * scale))
    d.line([(x_front + ox, floor_y - 4 * scale), (x_front + ox, seat_y)], fill=(*c_sh, 255), width=int(11 * scale))
    # Horizontal backrest slats connecting far & near backrest posts
    for frac in (0.12, 0.45):
        sy = lerp(back_y, seat_y, frac)
        xb_n = lerp(x_back - 8 * scale * f, x_back, frac)
        d.line([(xb_n + ox, sy), (xb_n, sy)], fill=(*c_main, 255), width=int(14 * scale))

    # Seat slab (3D bevel)
    s_l, s_r = min(x_back, x_front), max(x_back, x_front)
    d.rounded_rectangle([s_l - 8 * scale, seat_y - 8 * scale, s_r + 8 * scale, seat_y + 12 * scale], radius=6 * scale, fill=(*c_sh, 255))
    d.rounded_rectangle([s_l - 6 * scale, seat_y - 10 * scale, s_r + 6 * scale, seat_y + 5 * scale], radius=5 * scale, fill=(*c_main, 255))
    d.line([(s_l, seat_y - 8 * scale), (s_r, seat_y - 8 * scale)], fill=(*c_hi, 190), width=max(2, int(3 * scale)))

    # Near legs + backrest post + stretcher rail
    d.line([(x_back, floor_y), (x_back - 8 * scale * f, back_y)], fill=(*c_main, 255), width=int(14 * scale))
    d.line([(x_front, floor_y), (x_front, seat_y + 2 * scale)], fill=(*c_main, 255), width=int(13 * scale))
    d.line([(x_back, floor_y - 46 * scale), (x_front, floor_y - 46 * scale)], fill=(*c_sh, 255), width=int(9 * scale))


def draw_window_with_fireworks(
    canvas: Image.Image,
    assets: RoomAssets,
    x0: float,
    y0: float,
    w: float,
    h: float,
    t: float,
    fw_start: float = 11.15,
) -> Tuple[RGB, float]:
    """Small recessed night window with colorful bursting fireworks; returns (tint_color, flash_intensity)."""
    d = ImageDraw.Draw(canvas, "RGBA")
    x1, y1 = x0 + w, y0 + h

    # Recessed dark window frame + night sky glass
    d.rectangle([x0 - 12, y0 - 12, x1 + 12, y1 + 16], fill=(12, 18, 34, 255))
    d.rectangle([x0, y0, x1, y1], fill=(5, 9, 22, 255))

    # 4 colorful firework bursts visible through the window glass (11.15s -> 15.6s, then fading!)
    bursts = [
        (fw_start + 0.15, 1.85, x0 + w * 0.34, y0 + h * 0.36, "gold", (255, 208, 92)),
        (fw_start + 0.85, 1.95, x0 + w * 0.70, y0 + h * 0.28, "cyan", (82, 224, 255)),
        (fw_start + 1.65, 2.00, x0 + w * 0.48, y0 + h * 0.56, "pink", (255, 92, 152)),
        (fw_start + 2.55, 1.90, x0 + w * 0.68, y0 + h * 0.44, "green", (112, 245, 168)),
    ]

    best_tint: RGB = (102, 146, 212)
    total_flash = 0.0

    # Clip bursts cleanly inside window pane via a small local RGBA layer!
    pane = Image.new("RGBA", (int(w), int(h)), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pane)
    for b_t0, b_dur, bx, by, cname, rgb in bursts:
        if b_t0 <= t <= b_t0 + b_dur:
            u = clamp((t - b_t0) / b_dur)
            flash = math.sin(min(1.0, u * 2.2) * math.pi * 0.5) * (max(0.0, 1.0 - u) ** 1.35)
            if flash > total_flash:
                total_flash = flash
                best_tint = rgb
            lx, ly = bx - x0, by - y0
            # Expanding starburst rays inside pane
            rad = (16.0 + 72.0 * ease_out_cubic(u))
            for k in range(14):
                ang = (2 * math.pi * k / 14.0) + (b_t0 * 1.3)
                r0 = rad * 0.35
                r1 = rad * (0.85 + 0.15 * ((k * 3) % 3))
                grav = 26.0 * (u ** 2)
                p0 = (lx + math.cos(ang) * r0, ly + math.sin(ang) * r0 + grav * 0.5)
                p1 = (lx + math.cos(ang) * r1, ly + math.sin(ang) * r1 + grav)
                pd.line([p0, p1], fill=(*rgb, int(245 * (1.0 - u))), width=3)
                pd.ellipse([p1[0] - 2.5, p1[1] - 2.5, p1[0] + 2.5, p1[1] + 2.5], fill=(255, 252, 240, int(230 * (1.0 - u))))

            # Soft glowing firework halo spilling gently out around the window!
            paste_alpha(canvas, assets.fw_glows[cname], bx, by, alpha=flash * 0.65, scale=0.85 + 0.45 * u)

    canvas.paste(pane, (int(x0), int(y0)), pane)

    # Crisp window crossbars + bottom sill
    d = ImageDraw.Draw(canvas, "RGBA")
    d.rectangle([x0, y0, x1, y1], outline=(38, 54, 86, 255), width=6)
    d.line([(x0 + w * 0.5, y0), (x0 + w * 0.5, y1)], fill=(30, 44, 72, 255), width=6)
    d.line([(x0, y0 + h * 0.52), (x1, y0 + h * 0.52)], fill=(30, 44, 72, 255), width=6)
    d.rounded_rectangle([x0 - 18, y1 + 4, x1 + 18, y1 + 22], radius=4, fill=(44, 60, 92, 255))

    return best_tint, clamp(total_flash)


def draw_brick_3d(
    canvas: Image.Image,
    cx: float,
    cy: float,
    w: float = 112.0,
    h: float = 52.0,
    depth: float = 24.0,
    angle_deg: float = 0.0,
    label: str = "",
    cracked: bool = True,
    warm_glow: float = 0.0,
) -> None:
    """Stylized 3D beveled cracked red brick (optionally marked '2026' and emitting warm gold light)."""
    # Render onto small local RGBA sprite so rotation is razor-sharp!
    pad = int(max(w, h) * 0.55)
    sw, sh = int(w + depth + pad * 2), int(h + depth + pad * 2)
    im = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    x0 = (sw - w) * 0.5 - depth * 0.25
    y0 = (sh - h) * 0.5 + depth * 0.25
    x1, y1 = x0 + w, y0 + h
    dx, dy = depth * 0.78, -depth * 0.56

    c_front = lerp_col(BRICK_RED, (238, 128, 72), warm_glow * 0.55)
    c_top = lerp_col(BRICK_RED_HI, (255, 186, 108), warm_glow * 0.65)
    c_side = lerp_col(BRICK_RED_SH, (168, 86, 46), warm_glow * 0.45)

    # Top face
    d.polygon([(x0, y0), (x1, y0), (x1 + dx, y0 + dy), (x0 + dx, y0 + dy)], fill=(*c_top, 255))
    # Right side face
    d.polygon([(x1, y0), (x1 + dx, y0 + dy), (x1 + dx, y1 + dy), (x1, y1)], fill=(*c_side, 255))
    # Front face
    d.rectangle([x0, y0, x1, y1], fill=(*c_front, 255))
    # Crisp bevel edge highlight
    d.line([(x0, y0), (x1, y0)], fill=(255, 210, 165, int(115 + 110 * warm_glow)), width=2)
    d.rectangle([x0, y0, x1, y1], outline=(42, 16, 14, 185), width=2)

    if cracked:
        # Clean characterful crack line across front & top
        mx = x0 + w * 0.24
        d.line([(mx, y0), (mx + 7, y0 + h * 0.38), (mx - 3, y0 + h * 0.68), (mx + 4, y1)], fill=(*BRICK_CRACK, 230), width=2)
        d.line([(mx, y0), (mx + dx * 0.55, y0 + dy * 0.55)], fill=(*BRICK_CRACK, 190), width=2)

    if label:
        fs = max(14, int(round(h * 0.54)))
        font = get_font("bold", fs)
        bb = font.getbbox(label)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        tx = x0 + (w - tw) * 0.54 - bb[0]
        ty = y0 + (h - th) * 0.48 - bb[1]
        sc = lerp_col(BRICK_STAMP, (255, 248, 224), warm_glow * 0.7)
        d.text((tx, ty), label, font=font, fill=(*sc, 235))

    if abs(angle_deg) > 0.5:
        im = im.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=True)
    canvas.paste(im, (int(round(cx - im.width * 0.5)), int(round(cy - im.height * 0.5))), im)


def draw_rubble_heap(canvas: Image.Image, base_x: float, floor_y: float, scale: float = 1.0, skip_top: bool = False, warm_glow: float = 0.0) -> None:
    """Heap of cracked red bricks marked '2026' on the floor."""
    d = ImageDraw.Draw(canvas, "RGBA")
    d.ellipse([base_x - 220 * scale, floor_y - 24 * scale, base_x + 220 * scale, floor_y + 28 * scale], fill=(4, 6, 12, 145))

    # Deterministic layered pile (back -> front so 3D overlap is natural!)
    bricks = [
        (-125, -16, -6, "", True),
        (120, -14, 8, "", True),
        (-40, -18, 3, "", True),
        (45, -18, -5, "2026", True),
        (-88, -54, 14, "", True),
        (78, -52, -13, "", True),
        (-6, -58, -3, "2026", True),
        (-48, -94, 9, "", True),
        (36, -92, -10, "", True),
        (-145, 8, -11, "", True),
        (148, 10, 10, "", True),
        (-68, 14, 4, "2026", True),
        (24, 16, -3, "", True),
        (96, 12, 7, "2026", True),
        (-4, -124, 6, "2026", True),  # top hero brick lifted in Scene 5!
    ]
    for i, (ox, oy, ang, lbl, cr) in enumerate(bricks):
        if skip_top and i == len(bricks) - 1:
            continue
        draw_brick_3d(
            canvas,
            base_x + ox * scale,
            floor_y + oy * scale,
            w=104.0 * scale,
            h=46.0 * scale,
            depth=22.0 * scale,
            angle_deg=ang,
            label=lbl,
            cracked=cr,
            warm_glow=warm_glow * 0.45,
        )


def draw_neat_short_wall(canvas: Image.Image, cx: float, floor_y: float, scale: float = 1.0, warm_glow: float = 0.0) -> None:
    """Short neat staggered wall of red bricks standing cleanly in Scene 6."""
    d = ImageDraw.Draw(canvas, "RGBA")
    bw = 96.0 * scale
    bh = 44.0 * scale
    bd = 20.0 * scale
    d.ellipse([cx - bw * 1.95, floor_y - 14 * scale, cx + bw * 1.95, floor_y + 18 * scale], fill=(4, 6, 12, 145))

    # 3 neat running-bond courses (3 bricks -> 2.5 -> 2 bricks)
    rows = [
        [(-1.02, "2026", True), (0.0, "", False), (1.02, "", False)],
        [(-0.51, "", False), (0.51, "", False)],
        [(0.0, "", False)],
    ]
    for r_idx, row in enumerate(rows):
        ry = floor_y - bh * 0.5 - r_idx * (bh + 2 * scale)
        for ox_m, lbl, cr in row:
            draw_brick_3d(
                canvas,
                cx + ox_m * (bw + 3 * scale),
                ry,
                w=bw,
                h=bh,
                depth=bd,
                angle_deg=0.0,
                label=lbl,
                cracked=cr,
                warm_glow=warm_glow * (1.0 if r_idx == 0 and lbl == "2026" else 0.55),
            )


def draw_caption_chunk(canvas: Image.Image, text: str, emphasis: str, alpha: float, slide_px: float = 0.0) -> None:
    """Crisp 3-5 word spoken caption in clean lower-third safe zone (y ≈ 1545px), bold readable typography."""
    if not text or alpha <= 0.01:
        return
    d = ImageDraw.Draw(canvas, "RGBA")
    font = get_font("bold", 62)
    bb = font.getbbox(text)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    # Wrap cleanly if wider than 920px
    if tw > 920:
        words = text.split(" ")
        mid = len(words) // 2
        lines = [" ".join(words[:mid]), " ".join(words[mid:])]
    else:
        lines = [text]

    line_h = 78
    base_y = 1625.0 - (line_h * len(lines)) * 0.5 + slide_px
    a_int = int(clamp(alpha) * 255)
    sh_a = int(clamp(alpha) * 205)

    for idx, line in enumerate(lines):
        lb = font.getbbox(line)
        lw = lb[2] - lb[0]
        x = WIDTH * 0.5 - lw * 0.5 - lb[0]
        y = base_y + idx * line_h - lb[1]

        # Subtle dark stroke/shadow outline (zero clunky opaque box — crisp mobile legibility!)
        for ox, oy in [(-3, 0), (3, 0), (0, -3), (0, 3), (-2, 2), (2, 2), (0, 5)]:
            d.text((x + ox, y + oy), line, font=font, fill=(6, 10, 20, sh_a))

        # Highlight emphasis phrase in warm golden amber if present
        if emphasis and emphasis in line:
            pre, _, post = line.partition(emphasis)
            cx_cur = x
            for seg, col in [(pre, (248, 246, 240)), (emphasis, (255, 206, 104)), (post, (248, 246, 240))]:
                if not seg:
                    continue
                d.text((cx_cur, y), seg, font=font, fill=(*col, a_int))
                cx_cur += font.getlength(seg)
        else:
            d.text((x, y), line, font=font, fill=(248, 246, 240, a_int))
