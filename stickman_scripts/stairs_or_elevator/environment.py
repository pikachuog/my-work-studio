"""Pre-baked off-white paper vignette, tower world renderer, star halo, sparks, and overlays."""

from __future__ import annotations

import math
from typing import Callable, List, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from config import (
    WIDTH,
    HEIGHT,
    BG_COLOR,
    WALL_FILL,
    TOWER_BG_FILL,
    GLASS_FILL,
    INK,
    LINE_GREY,
    LINE_LIGHT,
    GOLD,
    GOLD_BRIGHT,
    ENV_STROKE,
    TOWER_EDGE_STROKE,
    GROUND_Y,
    TOWER_LEFT,
    TOWER_RIGHT,
    TOWER_CENTER_X,
    SHAFT_LEFT,
    SHAFT_RIGHT,
    SHAFT_CENTER_X,
    DIVIDER_X,
    CAR_W,
    CAR_H,
    STAIR_LEFT,
    STAIR_RIGHT,
    STAIR_STEPS_PER_FLOOR,
    STEP_DX,
    STEP_DY,
    FLOOR_H,
    NUM_FLOORS,
    LEDGE_Y,
    WALL_LEFT,
    WALL_RIGHT,
    WALL_CENTER_X,
    WALL_HOLDS,
    TOP_Y,
    STAR_X,
    STAR_Y,
    STAR_OUTER_R,
    STAR_INNER_R,
    get_font,
)
from easing import clamp, lerp, ease_out_cubic

# Decorative clouds in world space (parallax 0.3x)
CLOUDS = [
    (160.0, -520.0, 1.1),
    (920.0, -1100.0, 0.9),
    (120.0, -1950.0, 1.2),
    (940.0, -2600.0, 1.0),
    (150.0, -3500.0, 0.85),
    (960.0, -4300.0, 1.15),
    (110.0, -5400.0, 1.05),
    (950.0, -6400.0, 0.95),
    (140.0, -7600.0, 1.2),
    (930.0, -8450.0, 1.1),
    (190.0, -8850.0, 0.9),
]


class EnvAssets:
    """Pre-baked reusable overlays so per-frame rendering avoids full-frame blurs."""

    def __init__(self) -> None:
        self.bg_full = self._bake_vignette(WIDTH, HEIGHT)
        self.bg_half = self._bake_vignette(WIDTH // 2, HEIGHT)
        self.star_halo_base = self._bake_star_halo(340)

    def _bake_vignette(self, w: int, h: int) -> Image.Image:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        nx = (xx / w - 0.5) * 2.0
        ny = (yy / h - 0.5) * 2.0
        dist = np.sqrt(nx * nx * 0.85 + ny * ny * 0.65)
        vig = np.clip((dist - 0.45) / 0.95, 0.0, 1.0) ** 1.8
        # Subtle warm paper edge darkening (max ~14 levels)
        r = np.clip(BG_COLOR[0] - vig * 13.0, 0, 255).astype(np.uint8)
        g = np.clip(BG_COLOR[1] - vig * 14.0, 0, 255).astype(np.uint8)
        b = np.clip(BG_COLOR[2] - vig * 18.0, 0, 255).astype(np.uint8)
        return Image.fromarray(np.dstack([r, g, b]), mode="RGB")

    def _bake_star_halo(self, size: int) -> Image.Image:
        img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        c = size // 2
        d.ellipse([c - size * 0.24, c - size * 0.24, c + size * 0.24, c + size * 0.24], fill=(*GOLD, 165))
        d.ellipse([c - size * 0.14, c - size * 0.14, c + size * 0.14, c + size * 0.14], fill=(*GOLD_BRIGHT, 220))
        return img.filter(ImageFilter.GaussianBlur(radius=size * 0.11))


def make_transform(cam_x: float, cam_y: float, zoom: float, view_w: int, view_h: int) -> Callable[[Tuple[float, float]], Tuple[float, float]]:
    cx = view_w * 0.5
    cy = view_h * 0.5

    def w2s(p: Tuple[float, float]) -> Tuple[float, float]:
        return ((p[0] - cam_x) * zoom + cx, (p[1] - cam_y) * zoom + cy)

    return w2s


def _draw_cloud(draw: ImageDraw.ImageDraw, cx: float, cy: float, r: float, lw: int) -> None:
    if r < 4.0:
        return
    # Simple clean line-art cloud (flat base + 3 arcs)
    pts = [
        (cx - r * 1.4, cy + r * 0.35),
        (cx + r * 1.4, cy + r * 0.35),
    ]
    draw.line(pts, fill=LINE_LIGHT, width=max(1, lw))
    draw.arc([cx - r * 1.5, cy - r * 0.35, cx - r * 0.3, cy + r * 0.7], 110, 290, fill=LINE_LIGHT, width=max(1, lw))
    draw.arc([cx - r * 0.75, cy - r * 0.95, cx + r * 0.75, cy + r * 0.45], 175, 365, fill=LINE_LIGHT, width=max(1, lw))
    draw.arc([cx + r * 0.35, cy - r * 0.35, cx + r * 1.5, cy + r * 0.7], 250, 70, fill=LINE_LIGHT, width=max(1, lw))


def draw_star(
    canvas: Image.Image,
    assets: EnvAssets,
    w2s: Callable[[Tuple[float, float]], Tuple[float, float]],
    zoom: float,
    pulse: float = 1.0,
    rays_alpha: float = 0.0,
) -> None:
    sx, sy = w2s((STAR_X, STAR_Y))
    cw, ch = canvas.size
    if sx < -260 or sx > cw + 260 or sy < -260 or sy > ch + 260:
        return

    # Optional soft gold rays (Act 4 ending)
    if rays_alpha > 0.01:
        overlay = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        od = ImageDraw.Draw(overlay)
        ray_len = max(cw, ch) * 1.15
        for i in range(12):
            ang = math.radians(i * 30.0 + 7.0)
            a0 = ang - 0.055
            a1 = ang + 0.055
            p1 = (sx + math.cos(a0) * ray_len, sy + math.sin(a0) * ray_len)
            p2 = (sx + math.cos(a1) * ray_len, sy + math.sin(a1) * ray_len)
            od.polygon([(sx, sy), p1, p2], fill=(*GOLD_BRIGHT, int(clamp(rays_alpha) * 72)))
        canvas.paste(overlay, (0, 0), overlay)

    # Pre-baked halo
    halo_size = max(16, int(round(320.0 * zoom * (0.85 + 0.25 * pulse))))
    if halo_size > 12 and halo_size < 1600:
        halo = assets.star_halo_base.resize((halo_size, halo_size), Image.Resampling.BILINEAR)
        canvas.paste(halo, (int(sx - halo_size // 2), int(sy - halo_size // 2)), halo)

    # Crisp 5-point gold star
    draw = ImageDraw.Draw(canvas)
    ro = max(6.0, STAR_OUTER_R * zoom * (0.96 + 0.06 * (pulse - 1.0)))
    ri = max(3.0, STAR_INNER_R * zoom * (0.96 + 0.06 * (pulse - 1.0)))
    pts: List[Tuple[float, float]] = []
    for k in range(10):
        ang = -math.pi * 0.5 + k * math.pi / 5.0
        r = ro if k % 2 == 0 else ri
        pts.append((sx + math.cos(ang) * r, sy + math.sin(ang) * r))
    draw.polygon(pts, fill=GOLD)
    draw.line(pts + [pts[0]], fill=(185, 132, 0), width=max(1, int(round(3.0 * zoom))))


def draw_tower_environment(
    canvas: Image.Image,
    cam_x: float,
    cam_y: float,
    zoom: float,
    view_w: int,
    view_h: int,
    elev_y: float,
    door_open: float,
    sparks_u: float = -1.0,
    is_mock_glass: bool = False,
) -> Callable[[Tuple[float, float]], Tuple[float, float]]:
    """Draw the ground, clouds, elevator shaft, zig-zag stairs, ledge, sheer wall, and holds."""
    w2s = make_transform(cam_x, cam_y, zoom, view_w, view_h)
    draw = ImageDraw.Draw(canvas, "RGBA")

    lw = max(1, int(round(ENV_STROKE * zoom)))
    lw_edge = max(2, int(round(TOWER_EDGE_STROKE * zoom)))
    lw_thin = max(1, int(round(2.5 * zoom)))

    # Visible world Y range
    vis_y_top = cam_y - (view_h * 0.6) / zoom
    vis_y_bot = cam_y + (view_h * 0.6) / zoom

    # 1. Clouds (parallax 0.3x vertically)
    for cx_w, cy_w, sc in CLOUDS:
        py = cy_w + (cam_y - cy_w) * 0.3 * 0.25
        sx, sy = w2s((cx_w, py))
        if -200 < sy < view_h + 200:
            _draw_cloud(draw, sx, sy, 52.0 * sc * zoom, lw_thin)

    # 2. Tower whisper-soft backdrop fill
    tl = w2s((TOWER_LEFT, LEDGE_Y))
    br = w2s((TOWER_RIGHT, GROUND_Y))
    draw.rectangle([tl[0], max(-20, tl[1]), br[0], min(view_h + 20, br[1])], fill=TOWER_BG_FILL)

    # 3. Ground horizon line
    if vis_y_bot >= GROUND_Y - 10:
        gy = w2s((0.0, GROUND_Y))[1]
        draw.line([(0, gy), (view_w, gy)], fill=LINE_GREY, width=lw_edge)

    # 4. Elevator shaft rails + floor ticks
    sl_x = w2s((SHAFT_LEFT, 0.0))[0]
    sr_x = w2s((SHAFT_RIGHT, 0.0))[0]
    dv_x = w2s((DIVIDER_X, 0.0))[0]
    y_top_s = max(-20.0, w2s((0.0, LEDGE_Y))[1])
    y_bot_s = min(view_h + 20.0, w2s((0.0, GROUND_Y))[1])

    draw.line([(sl_x, y_top_s), (sl_x, y_bot_s)], fill=LINE_GREY, width=lw)
    draw.line([(sr_x, y_top_s), (sr_x, y_bot_s)], fill=LINE_GREY, width=lw)
    draw.line([(dv_x, y_top_s), (dv_x, y_bot_s)], fill=LINE_GREY, width=lw_thin)

    # Cable from top of shaft down to elevator car roof
    cable_x = w2s((SHAFT_CENTER_X, 0.0))[0]
    car_top_y = w2s((0.0, elev_y - CAR_H))[1]
    if car_top_y > y_top_s:
        draw.line([(cable_x, y_top_s), (cable_x, car_top_y)], fill=LINE_GREY, width=max(1, int(round(3.0 * zoom))))

    # Floor tick marks every FLOOR_H (300 px) + faint milestone floor numbers for scale
    f_lo = max(0, int(math.floor(-vis_y_bot / FLOOR_H)) - 1)
    f_hi = min(NUM_FLOORS, int(math.ceil(-vis_y_top / FLOOR_H)) + 1)
    num_font = get_font(max(12, int(round(28 * zoom)))) if zoom >= 0.45 else None
    for fl in range(f_lo, f_hi + 1):
        fy = -fl * FLOOR_H
        sy = w2s((0.0, fy))[1]
        draw.line([(sl_x - 14 * zoom, sy), (sl_x, sy)], fill=LINE_GREY, width=lw_thin)
        draw.line([(sr_x, sy), (dv_x, sy)], fill=LINE_LIGHT, width=lw_thin)
        # Subtle floor guide line across shaft
        draw.line([(sl_x, sy), (sr_x, sy)], fill=(215, 215, 212), width=max(1, int(round(1.5 * zoom))))
        if num_font is not None and fl > 0 and fl % 5 == 0 and zoom >= 0.45:
            lbl = str(fl)
            nb = draw.textbbox((0, 0), lbl, font=num_font)
            nw = nb[2] - nb[0]
            nh = nb[3] - nb[1]
            draw.text((sl_x - 24 * zoom - nw, sy - nh * 0.55), lbl, font=num_font, fill=LINE_LIGHT)

    # 5. Zig-zag staircase (only visible floors)
    stair_hi = min(NUM_FLOORS - 1, f_hi)
    stair_lo = max(0, f_lo)
    for fl in range(stair_lo, stair_hi + 1):
        pts: List[Tuple[float, float]] = []
        base_y = -fl * FLOOR_H
        if fl % 2 == 0:
            pts.append(w2s((STAIR_LEFT, base_y)))
            for s in range(STAIR_STEPS_PER_FLOOR):
                y_up = base_y - (s + 1) * STEP_DY
                x_l = STAIR_LEFT + s * STEP_DX
                x_r = x_l + STEP_DX
                pts.append(w2s((x_l, y_up)))
                pts.append(w2s((x_r, y_up)))
            # Landing to next flight
            pts.append(w2s((STAIR_RIGHT + 14.0, base_y - FLOOR_H)))
            # Railing line
            r0 = w2s((STAIR_LEFT, base_y - 68.0))
            r1 = w2s((STAIR_RIGHT, base_y - FLOOR_H - 68.0))
        else:
            pts.append(w2s((STAIR_RIGHT, base_y)))
            for s in range(STAIR_STEPS_PER_FLOOR):
                y_up = base_y - (s + 1) * STEP_DY
                x_r = STAIR_RIGHT - s * STEP_DX
                x_l = x_r - STEP_DX
                pts.append(w2s((x_r, y_up)))
                pts.append(w2s((x_l, y_up)))
            pts.append(w2s((STAIR_LEFT - 14.0, base_y - FLOOR_H)))
            r0 = w2s((STAIR_RIGHT, base_y - 68.0))
            r1 = w2s((STAIR_LEFT, base_y - FLOOR_H - 68.0))

        draw.line(pts, fill=LINE_GREY, width=lw)
        draw.line([r0, r1], fill=LINE_LIGHT, width=lw_thin)
        # Subtle rail posts
        if zoom > 0.35:
            p0 = w2s((STAIR_LEFT if fl % 2 == 0 else STAIR_RIGHT, base_y))
            p1 = w2s((STAIR_RIGHT if fl % 2 == 0 else STAIR_LEFT, base_y - FLOOR_H))
            draw.line([p0, r0], fill=LINE_LIGHT, width=max(1, int(round(2 * zoom))))
            draw.line([p1, r1], fill=LINE_LIGHT, width=max(1, int(round(2 * zoom))))

    # 6. Outer tower edges
    tl_x = w2s((TOWER_LEFT, 0.0))[0]
    tr_x = w2s((TOWER_RIGHT, 0.0))[0]
    draw.line([(tl_x, y_top_s), (tl_x, y_bot_s)], fill=LINE_GREY, width=lw_edge)
    draw.line([(tr_x, y_top_s), (tr_x, y_bot_s)], fill=LINE_GREY, width=lw_edge)

    # 7. Elevator button box at ground level
    if vis_y_bot >= -250:
        bx0, by0 = w2s((SHAFT_RIGHT + 6.0, -142.0))
        bx1, by1 = w2s((SHAFT_RIGHT + 20.0, -108.0))
        draw.rounded_rectangle([bx0, by0, bx1, by1], radius=max(1, int(3 * zoom)), fill=BG_COLOR, outline=LINE_GREY, width=lw_thin)
        bc = w2s((SHAFT_RIGHT + 13.0, -125.0))
        br_p = max(1.5, 4.0 * zoom)
        draw.ellipse([bc[0] - br_p, bc[1] - br_p, bc[0] + br_p, bc[1] + br_p], fill=LINE_GREY)

    # 8. Ledge & Sheer wall & Top platform
    if vis_y_top <= LEDGE_Y + 260:
        l0 = w2s((TOWER_LEFT - 18.0, LEDGE_Y))
        l1 = w2s((TOWER_RIGHT + 18.0, LEDGE_Y))
        # Solid wall block rising from LEDGE_Y to TOP_Y
        wl0 = w2s((WALL_LEFT, TOP_Y))
        wl1 = w2s((WALL_RIGHT, LEDGE_Y))
        draw.rectangle([wl0[0], wl0[1], wl1[0], wl1[1]], fill=WALL_FILL, outline=LINE_GREY, width=lw_edge)
        # Subtle vertical texture lines on sheer wall
        for fx in (0.25, 0.5, 0.75):
            vx = lerp(WALL_LEFT, WALL_RIGHT, fx)
            sx_v = w2s((vx, 0.0))[0]
            draw.line([(sx_v, wl0[1] + 10 * zoom), (sx_v, wl1[1] - 10 * zoom)], fill=(224, 221, 214), width=max(1, int(round(2 * zoom))))
        # Hold nubs on sheer wall (exact IK coordinates)
        for hx, hy in WALL_HOLDS:
            hp = w2s((hx, hy))
            hr_x = max(2.5, 11.0 * zoom)
            hr_y = max(2.0, 6.0 * zoom)
            draw.rounded_rectangle([hp[0] - hr_x, hp[1] - hr_y, hp[0] + hr_x, hp[1] + hr_y], radius=max(1, hr_y * 0.6), fill=LINE_GREY)
        # Ledge line drawn crisp on top
        draw.line([l0, l1], fill=LINE_GREY, width=lw_edge)
        # Top platform line
        t0 = w2s((WALL_LEFT - 24.0, TOP_Y))
        t1 = w2s((WALL_RIGHT + 24.0, TOP_Y))
        draw.line([t0, t1], fill=LINE_GREY, width=lw_edge)

    # 9. Sparks at cable when elevator jams (25.6 - 26.2 s)
    if 0.0 <= sparks_u <= 1.0:
        cx_w = SHAFT_CENTER_X
        cy_w = elev_y - CAR_H - 12.0
        sp_c = w2s((cx_w, cy_w))
        fade = int((1.0 - sparks_u) * 255)
        dist_out = ease_out_cubic(sparks_u) * 92.0 * zoom
        for ang_deg in (-155, -125, -80, -45, -18, 12, 195):
            ang = math.radians(ang_deg)
            p0 = (sp_c[0] + math.cos(ang) * dist_out * 0.35, sp_c[1] + math.sin(ang) * dist_out * 0.35)
            pm = (sp_c[0] + math.cos(ang + 0.14) * dist_out * 0.72, sp_c[1] + math.sin(ang + 0.14) * dist_out * 0.72)
            p1 = (sp_c[0] + math.cos(ang) * dist_out * 1.15, sp_c[1] + math.sin(ang) * dist_out * 1.15)
            draw.line([p0, pm, p1], fill=(*INK, fade), width=max(2, int(round(4.5 * zoom))))

    return w2s


def draw_elevator_car_back(
    canvas: Image.Image,
    w2s: Callable[[Tuple[float, float]], Tuple[float, float]],
    zoom: float,
    elev_y: float,
) -> None:
    """Draw elevator car back fill before A so A sits clearly inside."""
    draw = ImageDraw.Draw(canvas, "RGBA")
    x0, y0 = w2s((SHAFT_CENTER_X - CAR_W * 0.5, elev_y - CAR_H))
    x1, y1 = w2s((SHAFT_CENTER_X + CAR_W * 0.5, elev_y))
    rad = max(2, int(round(12.0 * zoom)))
    draw.rounded_rectangle([x0, y0, x1, y1], radius=rad, fill=(*GLASS_FILL, 140))


def draw_elevator_car_front(
    canvas: Image.Image,
    w2s: Callable[[Tuple[float, float]], Tuple[float, float]],
    zoom: float,
    elev_y: float,
    door_open: float,
) -> None:
    """Draw translucent elevator glass frame, sliding doors, and crisp reflection streaks."""
    draw = ImageDraw.Draw(canvas, "RGBA")
    x0, y0 = w2s((SHAFT_CENTER_X - CAR_W * 0.5, elev_y - CAR_H))
    x1, y1 = w2s((SHAFT_CENTER_X + CAR_W * 0.5, elev_y))
    rad = max(2, int(round(12.0 * zoom)))
    lw = max(2, int(round(5.0 * zoom)))

    # Sliding glass doors (open outward symmetrically when door_open -> 1)
    mid_x = 0.5 * (x0 + x1)
    half_w = 0.5 * (x1 - x0)
    door_w = half_w * (1.0 - door_open * 0.88)
    if door_w > 3.0:
        draw.rectangle([x0 + 2, y0 + 2, x0 + door_w, y1 - 2], fill=(*GLASS_FILL, 92))
        draw.rectangle([x1 - door_w, y0 + 2, x1 - 2, y1 - 2], fill=(*GLASS_FILL, 92))
        if door_open < 0.95:
            draw.line([(x0 + door_w, y0 + 4), (x0 + door_w, y1 - 4)], fill=(*LINE_GREY, 210), width=max(1, lw // 2))
            draw.line([(x1 - door_w, y0 + 4), (x1 - door_w, y1 - 4)], fill=(*LINE_GREY, 210), width=max(1, lw // 2))

    # Diagonal subtle glass sheen
    g0 = (x0 + (x1 - x0) * 0.16, y0 + (y1 - y0) * 0.12)
    g1 = (x0 + (x1 - x0) * 0.36, y0 + (y1 - y0) * 0.34)
    draw.line([g0, g1], fill=(255, 255, 255, 130), width=max(2, int(round(6 * zoom))))

    # Outer car frame
    draw.rounded_rectangle([x0, y0, x1, y1], radius=rad, outline=LINE_GREY, width=lw)
    # Cable mount nub
    mx = mid_x
    draw.rectangle([mx - 12 * zoom, y0 - 10 * zoom, mx + 12 * zoom, y0], fill=LINE_GREY)


def draw_gold_grip_flash(
    canvas: Image.Image,
    assets: EnvAssets,
    w2s: Callable[[Tuple[float, float]], Tuple[float, float]],
    world_pos: Tuple[float, float],
    zoom: float,
    intensity: float,
) -> None:
    if intensity <= 0.01:
        return
    sx, sy = w2s(world_pos)
    sz = max(24, int(round(190.0 * zoom * (0.7 + 0.6 * intensity))))
    halo = assets.star_halo_base.resize((sz, sz), Image.Resampling.BILINEAR)
    canvas.paste(halo, (int(sx - sz // 2), int(sy - sz // 2)), halo)
    draw = ImageDraw.Draw(canvas, "RGBA")
    r = 16.0 * zoom * (0.6 + 0.7 * intensity)
    alpha = int(clamp(intensity) * 255)
    for k in range(8):
        ang = k * math.pi / 4.0
        p0 = (sx + math.cos(ang) * r * 0.7, sy + math.sin(ang) * r * 0.7)
        p1 = (sx + math.cos(ang) * r * 2.1, sy + math.sin(ang) * r * 2.1)
        draw.line([p0, p1], fill=(*GOLD_BRIGHT, alpha), width=max(2, int(round(4 * zoom))))


def draw_floor_counter(canvas: Image.Image, x_center: int, y_top: int, number: int, color: Tuple[int, int, int] = INK) -> None:
    draw = ImageDraw.Draw(canvas, "RGBA")
    # Clean off-white pill badge behind counter so cable/stairs never slice through digits
    draw.rounded_rectangle([x_center - 74, y_top - 10, x_center + 74, y_top + 118], radius=24, fill=(*BG_COLOR, 232), outline=LINE_LIGHT, width=2)
    font = get_font(68)
    label = f"{number}"
    bbox = draw.textbbox((0, 0), label, font=font)
    tw = bbox[2] - bbox[0]
    draw.text((x_center - tw * 0.5, y_top - 4), label, font=font, fill=color)
    sub_font = get_font(24)
    sub = "FLOOR"
    sb = draw.textbbox((0, 0), sub, font=sub_font)
    sw = sb[2] - sb[0]
    draw.text((x_center - sw * 0.5, y_top + 76), sub, font=sub_font, fill=LINE_GREY)


def draw_end_card(canvas: Image.Image, alpha: float) -> None:
    if alpha <= 0.01:
        return
    txt = "The climb was the gift."
    font = get_font(70)
    overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    bbox = od.textbbox((0, 0), txt, font=font)
    tw = bbox[2] - bbox[0]
    x = (canvas.size[0] - tw) * 0.5
    y = int(canvas.size[1] * 0.14)
    od.text((x, y), txt, font=font, fill=(*INK, int(clamp(alpha) * 255)))
    canvas.paste(overlay, (0, 0), overlay)
