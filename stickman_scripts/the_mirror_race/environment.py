"""Rich nocturnal blue-green stadium environment: sky gradient, floodlight cones, skyline, parallax rails, wet track, bokeh & HUD."""

from __future__ import annotations

import math
from typing import Callable, List, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from config import (
    WIDTH,
    HEIGHT,
    SKY_TOP,
    SKY_MID,
    SKY_HORIZON,
    STADIUM_DARK,
    STADIUM_MID,
    TRACK_DARK,
    TRACK_LANE_ALT,
    LANE_GLOW,
    LANE_DIM,
    TEXT_LIGHT,
    EMERALD,
    CYAN,
    CORAL_RED,
    GOLD,
    GOLD_BRIGHT,
    LANE_Y,
    get_font,
)
from easing import clamp, lerp, ease_out_cubic


class EnvAssets:
    """Pre-baked sky gradient, volumetric floodlight cones, stadium glow, and gold burst sprites."""

    def __init__(self) -> None:
        self.bg_full = self._bake_sky_gradient(WIDTH, HEIGHT)
        self.light_cone = self._bake_floodlight_cone(520, 960)
        self.lamp_halo = self._bake_radial_halo(220, CYAN, (215, 255, 252))
        self.gold_burst = self._bake_radial_halo(320, GOLD, GOLD_BRIGHT)

    def _bake_sky_gradient(self, w: int, h: int) -> Image.Image:
        yy = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
        xx = np.linspace(-1.0, 1.0, w, dtype=np.float32)[None, :]
        # Smooth 3-stop nocturnal blue-green sky gradient
        t1 = np.clip(yy / 0.55, 0.0, 1.0)
        t2 = np.clip((yy - 0.55) / 0.45, 0.0, 1.0)
        r = np.where(yy < 0.55, SKY_TOP[0] + (SKY_MID[0] - SKY_TOP[0]) * t1, SKY_MID[0] + (SKY_HORIZON[0] - SKY_MID[0]) * t2)
        g = np.where(yy < 0.55, SKY_TOP[1] + (SKY_MID[1] - SKY_TOP[1]) * t1, SKY_MID[1] + (SKY_HORIZON[1] - SKY_MID[1]) * t2)
        b = np.where(yy < 0.55, SKY_TOP[2] + (SKY_MID[2] - SKY_TOP[2]) * t1, SKY_MID[2] + (SKY_HORIZON[2] - SKY_MID[2]) * t2)
        # Subtle radial edge vignette
        vig = np.clip(xx * xx * 0.22 + (yy - 0.55) ** 2 * 0.25, 0.0, 1.0)
        rgb = np.stack([
            np.clip(r * (1.0 - vig * 0.35), 0, 255),
            np.clip(g * (1.0 - vig * 0.35), 0, 255),
            np.clip(b * (1.0 - vig * 0.30), 0, 255),
        ], axis=-1).astype(np.uint8)
        img = Image.fromarray(np.broadcast_to(rgb, (h, w, 3)).copy(), mode="RGB")
        # Subtle starry/mist pinpoints in upper sky
        rng = np.random.default_rng(108)
        d = ImageDraw.Draw(img, "RGBA")
        for _ in range(55):
            sx = int(rng.integers(0, w))
            sy = int(rng.integers(0, int(h * 0.42)))
            sr = int(rng.integers(1, 3))
            sa = int(rng.integers(35, 115))
            d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(175, 245, 240, sa))
        return img

    def _bake_floodlight_cone(self, w: int, h: int) -> Image.Image:
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        # Soft diagonal stadium light beam
        poly = [(w * 0.46, 0), (w * 0.54, 0), (w * 0.96, h), (w * 0.04, h)]
        d.polygon(poly, fill=(56, 232, 212, 34))
        poly2 = [(w * 0.48, 0), (w * 0.52, 0), (w * 0.78, h), (w * 0.22, h)]
        d.polygon(poly2, fill=(140, 255, 242, 24))
        return img.filter(ImageFilter.GaussianBlur(radius=28))

    def _bake_radial_halo(self, size: int, outer: Tuple[int, int, int], inner: Tuple[int, int, int]) -> Image.Image:
        img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        c = size // 2
        d.ellipse([c - size * 0.30, c - size * 0.30, c + size * 0.30, c + size * 0.30], fill=(*outer, 145))
        d.ellipse([c - size * 0.14, c - size * 0.14, c + size * 0.14, c + size * 0.14], fill=(*inner, 225))
        return img.filter(ImageFilter.GaussianBlur(radius=size * 0.11))


def make_transform(cam_x: float, cam_y: float, zoom: float, view_w: int = WIDTH, view_h: int = HEIGHT) -> Callable[[Tuple[float, float]], Tuple[float, float]]:
    cx = view_w * 0.5
    cy = view_h * 0.56

    def w2s(p: Tuple[float, float]) -> Tuple[float, float]:
        return ((p[0] - cam_x) * zoom + cx, (p[1] - cam_y) * zoom + cy)

    return w2s


def draw_track_environment(
    canvas: Image.Image,
    assets: EnvAssets,
    cam_x: float,
    cam_y: float,
    zoom: float,
    giant_lanes_alpha: float,
    gold_glow_floor: float = 0.0,
    finish_line_x: float | None = None,
    ribbon_x: float | None = None,
    ribbon_broken_u: float = -1.0,
    pistol_flash: float = 0.0,
    speed_lines_alpha: float = 0.0,
    t: float = 0.0,
) -> Callable[[Tuple[float, float]], Tuple[float, float]]:
    w2s = make_transform(cam_x, cam_y, zoom)
    draw = ImageDraw.Draw(canvas, "RGBA")

    x_lo = cam_x - (WIDTH * 0.65) / zoom
    x_hi = cam_x + (WIDTH * 0.65) / zoom

    # 1. Far parallax stadium silhouette & skyline (0.18x camera speed)
    horizon_y = w2s((0.0, LANE_Y[0] - 90.0))[1]
    par_far = cam_x * 0.18
    # Distant layered stadium arches & towers
    arch_step = 260.0
    a0 = int(math.floor((par_far - 700) / arch_step))
    a1 = int(math.ceil((par_far + 1600) / arch_step))
    for idx in range(a0, a1 + 1):
        sx = (idx * arch_step - par_far) * 0.85 + WIDTH * 0.5
        if -350 <= sx <= WIDTH + 350:
            # Stadium stand block
            h_stand = 135 + (abs(idx * 37) % 55)
            draw.rectangle([sx - 120, horizon_y - h_stand, sx + 120, horizon_y + 120], fill=(*STADIUM_DARK, 235))
            # Tall floodlight pylon every 3rd arch
            if idx % 3 == 0:
                py_top = horizon_y - 375
                draw.line([(sx, horizon_y - h_stand), (sx, py_top)], fill=(22, 54, 66, 230), width=7)
                # Floodlight lamp bar
                draw.rounded_rectangle([sx - 34, py_top - 14, sx + 34, py_top + 10], radius=5, fill=(185, 255, 248, 230))
                # Pre-baked lamp halo & diagonal volumetric cone!
                canvas.paste(assets.lamp_halo, (int(sx - 110), int(py_top - 110)), assets.lamp_halo)
                canvas.paste(assets.light_cone, (int(sx - 260), int(py_top - 10)), assets.light_cone)

    # 2. Mid-ground stadium railing & subtle crowd bokeh (0.55x speed)
    rail_y = w2s((0.0, LANE_Y[0] - 66.0))[1]
    if giant_lanes_alpha > 0.05:
        ra = int(giant_lanes_alpha * 195)
        draw.rectangle([0, rail_y, WIDTH, rail_y + 52], fill=(*STADIUM_MID, ra))
        draw.line([(0, rail_y), (WIDTH, rail_y)], fill=(*LANE_GLOW, int(giant_lanes_alpha * 110)), width=3)
        par_mid = cam_x * 0.55
        post_step = 180.0
        p0 = int(math.floor((par_mid - 700) / post_step))
        p1 = int(math.ceil((par_mid + 1400) / post_step))
        for pi in range(p0, p1 + 1):
            px = (pi * post_step - par_mid) * zoom + WIDTH * 0.5
            if -40 <= px <= WIDTH + 40:
                draw.line([(px, rail_y), (px, rail_y + 46)], fill=(30, 86, 98, ra), width=4)

    # 3. Nocturnal Wet Running Track (full lower ground below horizon!)
    hero_bot_y = w2s((0.0, LANE_Y[3] + 28.0))[1]
    top_lane_y = LANE_Y[0] - 58.0 if giant_lanes_alpha > 0.02 else LANE_Y[3] - 62.0
    top_y_s = w2s((0.0, top_lane_y))[1]

    # Deep ground apron below track
    draw.rectangle([0, hero_bot_y, WIDTH, HEIGHT], fill=(6, 17, 23, 255))

    if giant_lanes_alpha > 0.02:
        ga = int(clamp(giant_lanes_alpha) * 245)
        draw.rectangle([0, top_y_s, WIDTH, hero_bot_y], fill=(*TRACK_DARK, ga))
        # Alternating subtle sheen per lane
        for li in (0, 2):
            la0 = w2s((0.0, LANE_Y[li] - 52.0))[1]
            la1 = w2s((0.0, LANE_Y[li] + 18.0))[1]
            draw.rectangle([0, la0, WIDTH, la1], fill=(*TRACK_LANE_ALT, int(giant_lanes_alpha * 195)))

    # Hero's permanent foreground lane (rich dark teal track)
    hl_top = w2s((0.0, LANE_Y[3] - 58.0))[1]
    draw.rectangle([0, hl_top, WIDTH, hero_bot_y], fill=(*TRACK_LANE_ALT, 250))

    # Golden/emerald energy wash on hero lane during breakthrough & ending
    if gold_glow_floor > 0.01:
        draw.rectangle([0, hl_top, WIDTH, hero_bot_y], fill=(*GOLD, int(clamp(gold_glow_floor) * 48)))

    # 4. Crisp glowing cyan-emerald lane dividers + painted lane numbers
    lw = max(2, int(round(3.5 * zoom)))
    if giant_lanes_alpha > 0.02:
        ga = int(clamp(giant_lanes_alpha) * 195)
        for lane_idx in (0, 1, 2):
            ly = w2s((0.0, LANE_Y[lane_idx] + 18.0))[1]
            draw.line([(0, ly), (WIDTH, ly)], fill=(*LANE_GLOW, ga), width=lw)
        ly0 = w2s((0.0, LANE_Y[0] - 58.0))[1]
        draw.line([(0, ly0), (WIDTH, ly0)], fill=(*LANE_GLOW, int(ga * 0.7)), width=lw)

    # Hero lane glowing top & bottom edges
    hy_line = w2s((0.0, LANE_Y[3] + 14.0))[1]
    edge_col = GOLD if gold_glow_floor > 0.35 else LANE_GLOW
    draw.line([(0, hy_line), (WIDTH, hy_line)], fill=(*edge_col, 235), width=max(3, int(round(5.0 * zoom))))
    draw.line([(0, hl_top), (WIDTH, hl_top)], fill=(*edge_col, 155), width=max(2, int(round(2.5 * zoom))))

    # 5. Pure visual distance bollards every 400 px (ZERO text labels!)
    tick_step = 400.0
    k_lo = int(math.floor(x_lo / tick_step)) - 1
    k_hi = int(math.ceil(x_hi / tick_step)) + 1
    for k in range(k_lo, k_hi + 1):
        wx = k * tick_step
        sx = w2s((wx, 0.0))[0]
        if -90 <= sx <= WIDTH + 90:
            draw.line([(sx, hl_top), (sx, hy_line)], fill=(*LANE_DIM, 130), width=max(1, int(round(2 * zoom))))
            if giant_lanes_alpha > 0.05:
                draw.line([(sx, top_y_s), (sx, hl_top)], fill=(*LANE_DIM, int(giant_lanes_alpha * 115)), width=max(1, int(round(2 * zoom))))
            if k >= 0:
                draw.rounded_rectangle([sx - 4 * zoom, hy_line + 8 * zoom, sx + 4 * zoom, hy_line + 26 * zoom], radius=2, fill=(*edge_col, 210))

    # 6. Starting line & starting blocks (x=0)
    if x_lo <= 60.0 <= x_hi:
        sx0 = w2s((0.0, 0.0))[0]
        draw.line([(sx0, top_y_s), (sx0, hero_bot_y)], fill=(*TEXT_LIGHT, 215), width=max(3, int(round(6 * zoom))))
        # Little metallic starting block wedges behind x=0 on each lane
        for li in (0, 1, 2, 3):
            if li < 3 and giant_lanes_alpha < 0.05:
                continue
            bx, by = w2s((-74.0, LANE_Y[li]))
            draw.polygon([(bx - 16 * zoom, by), (bx + 6 * zoom, by), (bx - 2 * zoom, by - 14 * zoom)], fill=(120, 185, 190, 210))

    # 7. Lap finish line (coral-red glowing laser line)
    if finish_line_x is not None and x_lo <= finish_line_x <= x_hi:
        fx = w2s((finish_line_x, 0.0))[0]
        draw.line([(fx, top_y_s), (fx, hero_bot_y)], fill=(*CORAL_RED, 220), width=max(3, int(round(7 * zoom))))
        draw.line([(fx + 10 * zoom, top_y_s), (fx + 10 * zoom, hero_bot_y)], fill=(*CORAL_RED, 110), width=max(2, int(round(3 * zoom))))

    # 8. Full-height glowing stadium finish tape across the hero's lane (S10 at 49.0s)
    if ribbon_x is not None and x_lo <= ribbon_x <= x_hi:
        rx = w2s((ribbon_x, 0.0))[0]
        r_top = w2s((ribbon_x, -265.0))[1]
        r_post_back = (rx + 18 * zoom, w2s((ribbon_x, -295.0))[1])
        r_post_front = (rx - 18 * zoom, w2s((ribbon_x, -220.0))[1])
        # Back & front sleek posts creating real 2.5D depth across the lane!
        draw.line([(r_post_back[0], r_post_back[1]), (r_post_back[0], hl_top)], fill=(190, 225, 222, 180), width=max(2, int(round(5 * zoom))))
        ry_hi = w2s((ribbon_x, -162.0))[1]
        ry_lo = w2s((ribbon_x, -124.0))[1]
        if ribbon_broken_u < 0.0:
            # Taut diagonal glowing golden ribbon stretched clearly between the two posts!
            draw.line([(r_post_back[0], ry_hi), (r_post_front[0], ry_lo)], fill=(*GOLD, 255), width=max(7, int(round(16 * zoom))))
            draw.line([(r_post_back[0], ry_hi), (r_post_front[0], ry_lo)], fill=(*GOLD_BRIGHT, 255), width=max(3, int(round(6 * zoom))))
        else:
            # Two crisp fluttering snapped halves flying forward!
            u = ease_out_cubic(clamp(ribbon_broken_u))
            fade = int((1.0 - u) * 255)
            dx = u * 210.0 * zoom
            wave = math.sin(u * 12.0) * 18.0 * zoom
            draw.line([(r_post_back[0], ry_hi), (r_post_back[0] + dx, ry_hi - 56 * u * zoom + wave)], fill=(*GOLD, fade), width=max(5, int(round(12 * zoom))))
            draw.line([(r_post_front[0], ry_lo), (r_post_front[0] + dx * 0.9, ry_lo + 48 * u * zoom - wave)], fill=(*GOLD_BRIGHT, fade), width=max(5, int(round(12 * zoom))))
        draw.line([(r_post_front[0], r_post_front[1]), (r_post_front[0], hy_line + 8 * zoom)], fill=(235, 250, 248, 225), width=max(2, int(round(5 * zoom))))

    # 9. Floating atmospheric teal/emerald dust motes (gives life & depth on every single frame!)
    for i in range(22):
        # Deterministic world-anchored drift
        mx = ((i * 293.0 + t * (18.0 + (i % 5) * 7.0)) - cam_x * 0.45) % (WIDTH + 120) - 60
        my = ((i * 179.0 + math.sin(t * 1.4 + i) * 22.0) % (HEIGHT * 0.85)) + 60
        mr = 2.0 + (i % 3) * 1.6
        mcol = GOLD_BRIGHT if (gold_glow_floor > 0.35 and i % 3 == 0) else (CYAN if i % 2 == 0 else EMERALD)
        ma = int(45 + 55 * (0.5 + 0.5 * math.sin(t * 2.5 + i * 1.1)))
        draw.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(*mcol, ma))

    # 10. Kinetic horizontal speed streaks (S8 & S9)
    if speed_lines_alpha > 0.02:
        sa = int(clamp(speed_lines_alpha) * 175)
        for i in range(18):
            seed_y = ((i * 113 + 80) % (HEIGHT - 260)) + 130
            line_len = 140 + (i * 59) % 280
            speed_px = 2000.0 + (i % 4) * 520.0
            sx = WIDTH - ((t * speed_px + i * 211) % (WIDTH + line_len + 200))
            col = GOLD if (i % 3 == 0) else (CYAN if i % 3 == 1 else EMERALD)
            draw.line([(sx, seed_y), (sx + line_len, seed_y)], fill=(*col, sa), width=3)

    # 11. Starting pistol flash (S1 at 1.8s)
    if pistol_flash > 0.02:
        fa = int(clamp(pistol_flash) * 235)
        cx, cy = int(WIDTH * 0.18), int(HEIGHT * 0.24)
        for k in range(12):
            ang = k * math.pi / 6.0
            r0 = 18.0
            r1 = (92.0 + 42.0 * (k % 2)) * (0.6 + 0.6 * pistol_flash)
            draw.line([(cx + math.cos(ang) * r0, cy + math.sin(ang) * r0),
                       (cx + math.cos(ang) * r1, cy + math.sin(ang) * r1)],
                      fill=(*(GOLD_BRIGHT if k % 2 == 0 else CORAL_RED), fa), width=6)

    return w2s


def draw_shockwaves(
    canvas: Image.Image,
    assets: EnvAssets,
    w2s: Callable[[Tuple[float, float]], Tuple[float, float]],
    zoom: float,
    waves: List[Tuple[float, float]],
) -> None:
    if not waves:
        return
    draw = ImageDraw.Draw(canvas, "RGBA")
    for wx, u in waves:
        sx, sy = w2s((wx, -135.0))
        eu = ease_out_cubic(u)
        alpha = int((1.0 - eu) * 245)
        r = (34.0 + eu * 290.0) * zoom
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], outline=(*GOLD, alpha), width=max(3, int(round((13.0 - 9.5 * eu) * zoom))))
        r2 = r * 0.72
        draw.ellipse([sx - r2, sy - r2, sx + r2, sy + r2], outline=(*CYAN, int(alpha * 0.75)), width=max(2, int(round((6.0 - 4.0 * eu) * zoom))))
        if u < 0.38:
            sz = max(32, int(round(250.0 * zoom * (1.0 - u * 1.4))))
            burst = assets.gold_burst.resize((sz, sz), Image.Resampling.BILINEAR)
            canvas.paste(burst, (int(sx - sz // 2), int(sy - sz // 2)), burst)


def draw_hud_badge(canvas: Image.Image, label: str, is_gold: bool) -> None:
    draw = ImageDraw.Draw(canvas, "RGBA")
    font = get_font(56)
    bb = draw.textbbox((0, 0), label, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    cx = WIDTH // 2
    y_top = 155
    pad_x, pad_y = 44, 22
    outline_col = GOLD if is_gold else CORAL_RED
    text_col = GOLD_BRIGHT if is_gold else TEXT_LIGHT
    draw.rounded_rectangle(
        [cx - tw * 0.5 - pad_x, y_top - pad_y, cx + tw * 0.5 + pad_x, y_top + th + pad_y + 8],
        radius=28,
        fill=(7, 24, 32, 215),
        outline=outline_col,
        width=4,
    )
    draw.text((cx - tw * 0.5, y_top - 4), label, font=font, fill=text_col)


def draw_golden_rays(canvas: Image.Image, origin_x: float, origin_y: float, alpha: float) -> None:
    """Soft radial golden-cyan sunrise bloom behind the hero (zero hard boxy rays)."""
    if alpha <= 0.01:
        return
    sz = 920
    img = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = sz // 2
    a = clamp(alpha)
    d.ellipse([c - 320, c - 320, c + 320, c + 320], fill=(*CYAN, int(a * 48)))
    d.ellipse([c - 220, c - 220, c + 220, c + 220], fill=(*GOLD, int(a * 68)))
    d.ellipse([c - 115, c - 115, c + 115, c + 115], fill=(*GOLD_BRIGHT, int(a * 115)))
    img = img.filter(ImageFilter.GaussianBlur(radius=68))
    canvas.paste(img, (int(origin_x - c), int(origin_y - c)), img)


_TITLE_CACHE: dict = {}


def draw_title_writeup(
    canvas: Image.Image,
    eyebrow: str,
    title: str,
    alpha: float,
    accent: Tuple[int, int, int] = GOLD,
    subtitle: str = "",
    slide_px: float = 0.0,
) -> None:
    """Bold editorial film-title writeup cached as a compact RGBA strip (fast per-frame paste)."""
    if alpha <= 0.01:
        return
    a = clamp(alpha)
    key = (eyebrow, title, subtitle, accent)
    strip = _TITLE_CACHE.get(key)
    if strip is None:
        sh = 340
        strip = Image.new("RGBA", (WIDTH, sh), (0, 0, 0, 0))
        od = ImageDraw.Draw(strip)
        cx = WIDTH * 0.5
        y_base = 16

        if eyebrow:
            efont = get_font(26)
            spaced = " ".join(list(eyebrow.upper()))
            eb = od.textbbox((0, 0), spaced, font=efont)
            ew = eb[2] - eb[0]
            od.text((cx - ew * 0.5 + 1, y_base + 2), spaced, font=efont, fill=(3, 12, 18, 175))
            od.text((cx - ew * 0.5, y_base), spaced, font=efont, fill=(*accent, 240))
            y_base += 46

        t_size = 92
        tfont = get_font(t_size)
        tb = od.textbbox((0, 0), title, font=tfont)
        while tb[2] - tb[0] > WIDTH - 120 and t_size > 54:
            t_size -= 4
            tfont = get_font(t_size)
            tb = od.textbbox((0, 0), title, font=tfont)
        tw = tb[2] - tb[0]
        od.text((cx - tw * 0.5 + 3, y_base + 5), title, font=tfont, fill=(3, 12, 18, 215))
        od.text((cx - tw * 0.5, y_base), title, font=tfont, fill=(*TEXT_LIGHT, 255))
        actual_bottom = od.textbbox((cx - tw * 0.5, y_base), title, font=tfont)[3]
        y_base = actual_bottom + 24

        rule_half = int(min(130, tw * 0.28))
        od.rounded_rectangle([cx - rule_half, y_base, cx + rule_half, y_base + 5], radius=3, fill=(*accent, 230))
        y_base += 22

        if subtitle:
            sfont = get_font(34)
            sb = od.textbbox((0, 0), subtitle, font=sfont)
            sw = sb[2] - sb[0]
            od.text((cx - sw * 0.5 + 2, y_base + 2), subtitle, font=sfont, fill=(3, 12, 18, 170))
            od.text((cx - sw * 0.5, y_base), subtitle, font=sfont, fill=(205, 232, 228, 225))
        _TITLE_CACHE[key] = strip

    if a < 0.995:
        r, g, b, al = strip.split()
        al = al.point(lambda v: int(v * a))
        blit = Image.merge("RGBA", (r, g, b, al))
    else:
        blit = strip
    y_dest = int(HEIGHT * 0.145 - 16 + slide_px)
    canvas.paste(blit, (0, y_dest), blit)


def draw_end_card(canvas: Image.Image, alpha: float) -> None:
    return
