"""Rich pre-cached illustrated bedroom assets, window sky/moon/sunrise, wall clock, desk goals & screen-space dual battery HUD."""
from __future__ import annotations

import math
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

from config import (
    WIDTH, HEIGHT, WALL_DARK, WALL_MID, WALL_TRIM, FLOOR_DARK, FLOOR_WOOD, FLOOR_HI,
    CYAN_NEON, CYAN_DEEP, GOLD_WARM, GOLD_GLOW, RED_ALERT, get_font,
)
from easing import clamp, lerp, lerp_col, smoothstep

FLOOR_Y = 1545


def make_radial_glow(radius: int, color: tuple[int, int, int], max_alpha: int = 180) -> Image.Image:
    sz = radius * 2
    yy, xx = np.mgrid[-radius:radius, -radius:radius].astype(np.float32)
    dist = np.sqrt(xx * xx + yy * yy) / max(1.0, float(radius))
    falloff = np.clip(1.0 - dist, 0.0, 1.0) ** 2.0
    arr = np.zeros((sz, sz, 4), dtype=np.uint8)
    arr[:, :, 0] = color[0]
    arr[:, :, 1] = color[1]
    arr[:, :, 2] = color[2]
    arr[:, :, 3] = (falloff * max_alpha).astype(np.uint8)
    return Image.fromarray(arr, mode="RGBA")


def build_base_room() -> Image.Image:
    """Renders the static illustrated bedroom architecture once (fast per-frame compositing!)."""
    arr = np.zeros((HEIGHT, WIDTH, 4), dtype=np.uint8)

    # Rich vertical midnight-indigo wall gradient with soft center lift
    yy = np.linspace(0.0, 1.0, HEIGHT, dtype=np.float32)[:, None]
    xx = np.linspace(-1.0, 1.0, WIDTH, dtype=np.float32)[None, :]
    vig = np.clip(1.0 - 0.30 * (xx * xx) - 0.16 * ((yy - 0.45) ** 2), 0.48, 1.0)
    for c in range(3):
        val = (WALL_DARK[c] * (1.0 - yy * 0.65) + WALL_MID[c] * (yy * 0.65)) * vig
        arr[:, :, c] = np.clip(val, 0, 255).astype(np.uint8)
    arr[:, :, 3] = 255
    img = Image.fromarray(arr, mode="RGBA")
    d = ImageDraw.Draw(img)

    # Architectural wainscoting & recessed wall panels (adds instant illustrated depth!)
    d.rectangle((0, 1085, WIDTH, FLOOR_Y), fill=(26, 36, 64, 255))
    d.line((0, 1085, WIDTH, 1085), fill=(62, 82, 130, 255), width=6)
    d.line((0, 1093, WIDTH, 1093), fill=(14, 20, 36, 255), width=3)
    for px in (44, 386, 728):
        d.rounded_rectangle((px, 1124, px + 308, 1490), radius=8, outline=(48, 66, 108, 255), width=4)
        d.rounded_rectangle((px + 10, 1134, px + 298, 1480), radius=6, outline=(16, 24, 44, 220), width=2)

    # Perspective wooden plank floor (y = FLOOR_Y..1920)
    d.rectangle((0, FLOOR_Y, WIDTH, HEIGHT), fill=(*FLOOR_WOOD, 255))
    d.rectangle((0, FLOOR_Y - 18, WIDTH, FLOOR_Y + 4), fill=(36, 48, 82, 255))
    py = float(FLOOR_Y)
    step = 28.0
    while py < HEIGHT:
        d.line((0, int(py), WIDTH, int(py)), fill=(28, 20, 18, 215), width=3)
        d.line((0, int(py) + 3, WIDTH, int(py) + 3), fill=(*FLOOR_HI, 85), width=2)
        py += step
        step *= 1.15
    for bx in range(-600, WIDTH + 601, 145):
        top_x = WIDTH * 0.5 + (bx - WIDTH * 0.5) * 0.42
        d.line((int(top_x), FLOOR_Y, bx, HEIGHT), fill=(24, 17, 16, 170), width=2)

    # Subtle bottom gradient so floor feels grounded & cinematic without going black
    f_arr = np.array(img, dtype=np.float32)
    f_y = np.linspace(0.0, 1.0, HEIGHT - FLOOR_Y, dtype=np.float32)[:, None, None]
    f_arr[FLOOR_Y:, :, :3] *= (1.0 - 0.44 * f_y)
    img = Image.fromarray(np.clip(f_arr, 0, 255).astype(np.uint8), mode="RGBA")
    return img


class RoomArt:
    def __init__(self) -> None:
        self.base_room = build_base_room()
        self.glow_cyan_lg = make_radial_glow(360, CYAN_NEON, 150)
        self.glow_cyan_sm = make_radial_glow(160, CYAN_NEON, 205)
        self.glow_gold_lg = make_radial_glow(440, GOLD_WARM, 195)
        self.glow_gold_sm = make_radial_glow(170, GOLD_GLOW, 215)
        self.glow_red_sm = make_radial_glow(145, RED_ALERT, 175)

    def paste_glow(self, img: Image.Image, glow: Image.Image, cx: float, cy: float, scale: float = 1.0, alpha: float = 1.0) -> None:
        """Safe bounded alpha-composited radial glow (never throws if cx/cy near image border!)."""
        if alpha <= 0.02 or scale <= 0.05:
            return
        g = glow
        if abs(scale - 1.0) > 0.04:
            ns = max(8, int(round(glow.width * scale)))
            g = glow.resize((ns, ns), Image.BILINEAR)
        if alpha < 0.98:
            g = g.copy()
            a = g.getchannel("A").point(lambda p: int(p * clamp(alpha)))
            g.putalpha(a)
        dx = int(round(cx - g.width * 0.5))
        dy = int(round(cy - g.height * 0.5))
        sx0 = max(0, -dx)
        sy0 = max(0, -dy)
        sx1 = min(g.width, img.width - dx)
        sy1 = min(g.height, img.height - dy)
        if sx1 <= sx0 or sy1 <= sy0:
            return
        if sx0 > 0 or sy0 > 0 or sx1 < g.width or sy1 < g.height:
            g = g.crop((sx0, sy0, sx1, sy1))
        img.alpha_composite(g, dest=(max(0, dx), max(0, dy)))


def draw_window(
    img: Image.Image,
    art: RoomArt,
    t: float,
    sky_mode: str,
    curtain_open: float = 0.22,
    moon_prog: float = 0.0,
    sunrise_p: float = 0.0,
) -> None:
    """Draws the grand illustrated bedroom window (x=615..995, y=565..1110) with alpha-blended sun, moon & parting curtains!"""
    wx0, wy0, wx1, wy1 = 615, 565, 995, 1110
    ww, wh = wx1 - wx0, wy1 - wy0
    win = Image.new("RGBA", (ww, wh), (0, 0, 0, 255))
    wd = ImageDraw.Draw(win, "RGBA")

    # Sky gradient inside window
    top_c = lerp_col((16, 26, 58), (94, 146, 224), sunrise_p)
    bot_c = lerp_col((36, 54, 104), (255, 206, 116), sunrise_p)
    if sky_mode == "blackout":
        top_c, bot_c = (12, 18, 38), (24, 36, 68)
    for row in range(0, wh, 4):
        u = row / max(1, wh - 1)
        wd.rectangle((0, row, ww, row + 4), fill=(*lerp_col(top_c, bot_c, u), 255))

    # Twinkling stars at night (properly alpha-composited via RGBA draw mode!)
    star_alpha = int(230 * (1.0 - smoothstep(sunrise_p * 1.4)))
    if star_alpha > 15:
        for i in range(26):
            sx = int((math.sin(i * 41.3) * 0.5 + 0.5) * (ww - 28)) + 14
            sy = int((math.cos(i * 19.7) * 0.5 + 0.5) * (wh * 0.65)) + 18
            tw = 0.65 + 0.35 * math.sin(t * 2.5 + i)
            r = 2 if i % 3 else 3
            wd.ellipse((sx - r, sy - r, sx + r, sy + r), fill=(232, 242, 255, int(star_alpha * tw)))

    # Crescent moon arcing across window as hours slip away!
    if sunrise_p < 0.55:
        mx = int(lerp(72, ww - 72, clamp(moon_prog)))
        my = int(185 - math.sin(clamp(moon_prog) * math.pi) * 95)
        ma = int(248 * (1.0 - sunrise_p / 0.55))
        wd.ellipse((mx - 44, my - 44, mx + 44, my + 44), fill=(195, 218, 255, int(ma * 0.20)))
        wd.ellipse((mx - 28, my - 28, mx + 28, my + 28), fill=(242, 246, 255, ma))
        sky_at_m = lerp_col(top_c, bot_c, clamp(my / wh))
        wd.ellipse((mx - 14, my - 32, mx + 36, my + 18), fill=(*sky_at_m, ma))

    # Radiant rising sun disc in Scene 5/6 (properly alpha-blended — zero dark halo bug!)
    if sunrise_p > 0.05:
        sx = int(ww * 0.52)
        sy = int(lerp(wh + 35, wh * 0.54, smoothstep(sunrise_p)))
        sr = int(lerp(48, 76, sunrise_p))
        for mult, a_f in ((2.6, 0.22), (1.9, 0.36), (1.35, 0.55)):
            rr = int(sr * mult)
            wd.ellipse((sx - rr, sy - rr, sx + rr, sy + rr), fill=(255, 224, 134, int(255 * a_f * sunrise_p)))
        wd.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(255, 249, 218, int(250 * sunrise_p)))

    # Soft silhouette clouds drifting past window
    c_col = lerp_col((42, 60, 108), (255, 224, 174), sunrise_p)
    for ci in range(3):
        cx = int(((t * (24 + ci * 14) + ci * 135) % (ww + 200)) - 100)
        cy = 250 + ci * 86
        wd.rounded_rectangle((cx - 66, cy - 15, cx + 66, cy + 15), radius=15, fill=(*c_col, 145))

    # Mullions (crisp 4-pane window frame)
    wd.line((ww // 2, 0, ww // 2, wh), fill=(22, 28, 48, 255), width=11)
    wd.line((0, wh // 2, ww, wh // 2), fill=(22, 28, 48, 255), width=11)

    # Drawn curtains parting dramatically when curtain_open -> 1.0 (with pleated folds!)
    c_w = int(lerp(ww * 0.43, ww * 0.13, clamp(curtain_open)))
    c_fill = lerp_col((32, 44, 76), (92, 68, 84), sunrise_p)
    c_fold = lerp_col((22, 30, 56), (68, 48, 62), sunrise_p)
    c_hi = lerp_col((58, 76, 122), (210, 152, 114), sunrise_p)
    # Left curtain
    wd.rectangle((0, 0, c_w, wh), fill=(*c_fill, 250))
    if c_w > 34:
        wd.rectangle((c_w // 3, 0, c_w // 3 + 12, wh), fill=(*c_fold, 190))
    wd.line((c_w - 5, 0, c_w - 5, wh), fill=(*c_hi, 240), width=6)
    # Right curtain
    wd.rectangle((ww - c_w, 0, ww, wh), fill=(*c_fill, 250))
    if c_w > 34:
        wd.rectangle((ww - c_w + c_w // 2, 0, ww - c_w + c_w // 2 + 12, wh), fill=(*c_fold, 190))
    wd.line((ww - c_w + 5, 0, ww - c_w + 5, wh), fill=(*c_hi, 240), width=6)

    img.alpha_composite(win, dest=(wx0, wy0))
    d = ImageDraw.Draw(img)
    d.rectangle((wx0 - 11, wy0 - 11, wx1 + 11, wy1 + 11), outline=(58, 76, 118, 255), width=13)
    d.rectangle((wx0 - 26, wy1 + 4, wx1 + 26, wy1 + 28), fill=(70, 88, 134, 255))
    # Curtain rod above window
    d.line((wx0 - 34, wy0 - 26, wx1 + 34, wy0 - 26), fill=(96, 112, 152, 255), width=8)
    d.ellipse((wx0 - 44, wy0 - 36, wx0 - 24, wy0 - 16), fill=(138, 148, 182, 255))
    d.ellipse((wx1 + 24, wy0 - 36, wx1 + 44, wy0 - 16), fill=(138, 148, 182, 255))

    # Volumetric golden sunrise god-rays & floor bounce flooding the bedroom in SC-05 / SC-06!
    if sunrise_p > 0.05:
        rays = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        rd = ImageDraw.Draw(rays)
        a1 = int(96 * sunrise_p)
        a2 = int(60 * sunrise_p)
        rd.polygon([(wx0 + 18, wy0 + 30), (wx1 - 16, wy0 + 180), (260, HEIGHT), (0, 1580)], fill=(255, 226, 138, a1))
        rd.polygon([(wx0 + 80, wy0 + 120), (wx1 - 8, wy1), (860, HEIGHT), (320, HEIGHT)], fill=(255, 214, 122, a2))
        # Warm golden floor bounce pool!
        rd.ellipse((110, 1490, 960, 1880), fill=(255, 216, 126, int(52 * sunrise_p)))
        rays = rays.filter(ImageFilter.GaussianBlur(radius=24))
        img.alpha_composite(rays)
        art.paste_glow(img, art.glow_gold_lg, wx0 + ww * 0.5, wy0 + wh * 0.52, scale=1.6, alpha=0.78 * sunrise_p)


def draw_wall_clock(img: Image.Image, cx: int, cy: int, r: int, hour_val: float, dim: float = 0.0) -> None:
    """Illustrated analog wall clock whose hands spin visibly faster as night slips away!"""
    d = ImageDraw.Draw(img)
    rim = lerp_col((224, 192, 136), (92, 110, 150), dim)
    face = lerp_col((248, 242, 228), (94, 108, 142), dim)
    ink = lerp_col((22, 26, 38), (22, 28, 46), dim)
    d.ellipse((cx - r - 9, cy - r - 9, cx + r + 9, cy + r + 9), fill=(*rim, 255))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(*face, 255))
    for k in range(12):
        a = k * math.pi / 6.0 - math.pi / 2.0
        r0 = r - (18 if k % 3 == 0 else 11)
        d.line(
            (cx + math.cos(a) * r0, cy + math.sin(a) * r0, cx + math.cos(a) * (r - 4), cy + math.sin(a) * (r - 4)),
            fill=(*ink, 235), width=5 if k % 3 == 0 else 3,
        )
    h_ang = ((hour_val % 12.0) / 12.0) * 2.0 * math.pi - math.pi / 2.0
    m_ang = ((hour_val % 1.0)) * 2.0 * math.pi - math.pi / 2.0
    d.line((cx, cy, cx + math.cos(h_ang) * r * 0.54, cy + math.sin(h_ang) * r * 0.54), fill=(*ink, 255), width=8)
    d.line((cx, cy, cx + math.cos(m_ang) * r * 0.78, cy + math.sin(m_ang) * r * 0.78), fill=(224, 68, 64, 255), width=5)
    d.ellipse((cx - 8, cy - 8, cx + 8, cy + 8), fill=(*ink, 255))


def draw_desk_and_goals(
    img: Image.Image,
    art: RoomArt,
    warmth: float = 1.0,
    ember_pulse: float = 0.0,
    phone_on_desk: bool = True,
    phone_glow: float = 0.0,
    phone_vibrate: float = 0.0,
    phone_face_down: bool = False,
) -> None:
    """Draws the scaled-up wooden desk, warm lamp, sketchbook, leaning acoustic guitar, and smartphone!"""
    d = ImageDraw.Draw(img)
    # Desk on left side (x=42..474, tabletop y=1280..1318, legs down to 1575)
    wood_top = lerp_col((78, 68, 90), (162, 108, 64), warmth)
    wood_leg = lerp_col((48, 42, 62), (108, 68, 40), warmth)
    d.rectangle((72, 1308, 100, 1578), fill=(*wood_leg, 255))
    d.rectangle((412, 1308, 440, 1578), fill=(*wood_leg, 255))
    d.rounded_rectangle((42, 1278, 474, 1318), radius=10, fill=(*wood_top, 255))

    # Acoustic guitar leaning softly against left desk edge
    g_body = lerp_col((78, 84, 104), (212, 138, 60), warmth)
    g_rim = lerp_col((48, 54, 72), (140, 82, 32), warmth)
    d.line((118, 1185, 146, 1378), fill=(*g_rim, 255), width=16)
    d.ellipse((98, 1354, 200, 1462), fill=(*g_body, 255), outline=(*g_rim, 255), width=5)
    d.ellipse((86, 1430, 216, 1572), fill=(*g_body, 255), outline=(*g_rim, 255), width=5)
    d.ellipse((134, 1436, 172, 1474), fill=(26, 20, 24, 255))

    # Open Sketchbook / Goal Journal on desk (bright warm golden pages + surviving ember glow!)
    bk_col = lerp_col((104, 112, 132), (255, 246, 220), max(warmth, ember_pulse * 0.85))
    d.polygon([(130, 1278), (318, 1278), (338, 1256), (154, 1256)], fill=(*bk_col, 255))
    d.line((224, 1278, 238, 1256), fill=(132, 104, 78, 220), width=4)
    if ember_pulse > 0.05:
        art.paste_glow(img, art.glow_gold_sm, 238, 1262, scale=0.95 + ember_pulse * 0.65, alpha=0.95 * ember_pulse)

    # Classic brass desk lamp on far-left corner
    lamp_col = lerp_col((92, 100, 122), (232, 188, 92), warmth)
    d.rectangle((62, 1260, 122, 1278), fill=(*lamp_col, 255))
    d.line((92, 1260, 74, 1172, 138, 1146), fill=(*lamp_col, 255), width=9)
    d.polygon([(114, 1158), (182, 1158), (164, 1122), (130, 1122)], fill=(*lamp_col, 255))
    if warmth > 0.15:
        art.paste_glow(img, art.glow_gold_sm, 168, 1205, scale=1.65, alpha=0.72 * warmth)

    # Smartphone on right side of desk (when placed down in SC-01 or SC-05/SC-06!)
    if phone_on_desk:
        vx = int(math.sin(phone_vibrate * 90.0) * 6.0) if phone_vibrate > 0.01 else 0
        px, py = 360 + vx, 1266
        if phone_glow > 0.05:
            art.paste_glow(img, art.glow_cyan_sm, px + 40, py, scale=1.1, alpha=0.85 * phone_glow)
        d.rounded_rectangle((px, py, px + 82, py + 14), radius=5, fill=(22, 26, 38, 255), outline=(102, 120, 152, 255), width=2)
        if not phone_face_down and phone_glow > 0.05:
            d.rectangle((px + 10, py + 2, px + 72, py + 6), fill=(*CYAN_NEON, int(255 * phone_glow)))
        if phone_vibrate > 0.05:
            art.paste_glow(img, art.glow_red_sm, px + 70, py + 2, scale=0.72, alpha=0.92)
            d.ellipse((px + 62, py - 8, px + 78, py + 8), fill=(*RED_ALERT, 255))
            for sgn in (-1, 1):
                ox = px + (41 + sgn * 58)
                d.arc((ox - 16, py - 18, ox + 16, py + 18), start=220 if sgn < 0 else -40, end=140 if sgn < 0 else 40, fill=(255, 224, 180, 235), width=5)


def draw_chair(img: Image.Image, cx: int = 568, seat_y: int = 1398, warmth: float = 0.5) -> None:
    d = ImageDraw.Draw(img)
    col = lerp_col((58, 52, 72), (126, 82, 52), warmth)
    sh = lerp_col((32, 28, 44), (82, 52, 32), warmth)
    d.rectangle((cx - 86, seat_y - 195, cx - 64, seat_y + 166), fill=(*sh, 255))
    d.rectangle((cx + 60, seat_y, cx + 80, seat_y + 166), fill=(*sh, 255))
    d.rounded_rectangle((cx - 90, seat_y - 14, cx + 90, seat_y + 14), radius=7, fill=(*col, 255))


def draw_dual_batteries(
    img: Image.Image,
    art: RoomArt,
    phone_pct: float,
    you_pct: float,
    t: float,
    fade: float = 1.0,
) -> None:
    """Screen-space dual battery HUD (PHONE vs YOU) — locked inside YouTube Shorts top safe zone!"""
    if fade <= 0.02:
        return
    hud = Image.new("RGBA", (WIDTH, 320), (0, 0, 0, 0))
    d = ImageDraw.Draw(hud)
    f_lbl = get_font("bold", 32)
    f_pct = get_font("bold", 44)

    # Subtle sleek dark glass backdrop pills so labels pop cleanly even against bright sunrise!
    d.rounded_rectangle((110, 44, 490, 272), radius=24, fill=(10, 15, 28, int(145 * fade)))
    d.rounded_rectangle((590, 44, 970, 272), radius=24, fill=(10, 15, 28, int(145 * fade)))

    def draw_one(cx: int, label: str, pct: float, accent: tuple[int, int, int]):
        bw, bh = 264, 78
        x0, y0 = cx - bw // 2, 118
        d.text((cx, y0 - 34), label, font=f_lbl, fill=(230, 238, 252, int(245 * fade)), anchor="mm")
        low = pct <= 15.0
        col = RED_ALERT if low else accent
        pulse = 0.68 + 0.32 * math.sin(t * 10.0) if low else 1.0
        d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), radius=14, fill=(14, 20, 36, int(225 * fade)), outline=(*col, int(245 * fade * pulse)), width=5)
        d.rounded_rectangle((x0 + bw, y0 + 21, x0 + bw + 15, y0 + bh - 21), radius=4, fill=(*col, int(245 * fade * pulse)))
        fill_w = int((bw - 18) * clamp(pct / 100.0))
        if fill_w > 4:
            d.rounded_rectangle((x0 + 9, y0 + 9, x0 + 9 + fill_w, y0 + bh - 9), radius=8, fill=(*col, int(238 * fade * pulse)))
        d.text((cx, y0 + bh + 36), f"{int(round(clamp(pct, 0, 100)))}%", font=f_pct, fill=(*col, int(252 * fade * pulse)), anchor="mm")

    draw_one(300, "PHONE", phone_pct, CYAN_NEON)
    draw_one(780, "YOU", you_pct, GOLD_WARM)
    img.alpha_composite(hud, dest=(0, 110))
    if phone_pct > 2:
        art.paste_glow(img, art.glow_cyan_sm if phone_pct > 15 else art.glow_red_sm, 300, 266, scale=1.0, alpha=0.25 * fade)
    if you_pct > 2:
        art.paste_glow(img, art.glow_gold_sm if you_pct > 15 else art.glow_red_sm, 780, 266, scale=1.0, alpha=0.28 * fade)
