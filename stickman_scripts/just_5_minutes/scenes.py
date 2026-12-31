"""All 6 illustrated silent cinema scenes for 'JUST 5 MINUTES' (30.0s, 1080x1920, 60 FPS, ZERO VOICEOVER)."""
from __future__ import annotations

import math
from PIL import Image, ImageDraw, ImageFilter

from config import (
    WIDTH, HEIGHT, CUES, CYAN_NEON, CYAN_DEEP, GOLD_WARM, GOLD_GLOW,
    RED_ALERT, PINK_HEART, RIM_GOLD, RIM_CYAN, RIM_MOON, get_font,
)
from easing import clamp, lerp, lerp2, lerp_col, norm_t, smoothstep, ease_in_out_sine, ease_out_cubic, ease_out_back, hash1
from character import build_pose, draw_stickman
from art_room import FLOOR_Y, RoomArt, draw_window, draw_wall_clock, draw_desk_and_goals, draw_chair, draw_dual_batteries

CHAR_SCALE = 1.38


def _draw_phone_in_hand(
    img: Image.Image,
    art: RoomArt,
    hx: float,
    hy: float,
    glow_strength: float = 1.0,
    tilt: float = -0.35,
    dead: bool = False,
) -> None:
    """Draws the smartphone held cleanly in hand + volumetric cold cyan glow cone toward his face!"""
    if glow_strength > 0.05 and not dead:
        cone = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        cd = ImageDraw.Draw(cone)
        a = int(88 * clamp(glow_strength))
        cd.polygon([
            (hx - 14, hy - 26), (hx + 22, hy + 14),
            (hx - 270, hy - 310), (hx + 65, hy - 355),
        ], fill=(*CYAN_NEON, a))
        cone = cone.filter(ImageFilter.GaussianBlur(radius=26))
        img.alpha_composite(cone)
        art.paste_glow(img, art.glow_cyan_sm, hx, hy - 16, scale=1.0 + 0.25 * glow_strength, alpha=0.72 * glow_strength)

    d = ImageDraw.Draw(img)
    dx, dy = math.cos(tilt) * 32, math.sin(tilt) * 32
    nx, ny = -math.sin(tilt) * 8, math.cos(tilt) * 8
    p1 = (hx - dx - nx, hy - dy - ny)
    p2 = (hx + dx - nx, hy + dy - ny)
    p3 = (hx + dx + nx, hy + dy + ny)
    p4 = (hx - dx + nx, hy - dy + ny)
    d.polygon([p1, p2, p3, p4], fill=(18, 22, 32, 255), outline=(88, 108, 144, 255))
    if not dead and glow_strength > 0.05:
        d.line([p1, p2], fill=(*CYAN_NEON, int(255 * clamp(glow_strength))), width=6)


def _draw_heart(d: ImageDraw.ImageDraw, cx: float, cy: float, r: float, col: tuple[int, int, int, int]) -> None:
    d.ellipse((cx - r, cy - r * 0.7, cx, cy + r * 0.3), fill=col)
    d.ellipse((cx, cy - r * 0.7, cx + r, cy + r * 0.3), fill=col)
    d.polygon([(cx - r * 0.96, cy - r * 0.05), (cx + r * 0.96, cy - r * 0.05), (cx, cy + r * 1.15)], fill=col)


def _draw_notif_pill(img: Image.Image, cx: float, cy: float, text: str, scale: float, t: float) -> None:
    if scale <= 0.05:
        return
    ov = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    # Expanding cyan ping ring around phone area
    ring_p = (t * 2.2) % 1.0
    rr = int(38 + ring_p * 115)
    d.ellipse((cx - rr, cy + 125 - rr, cx + rr, cy + 125 + rr), outline=(*CYAN_NEON, int(190 * (1.0 - ring_p) * scale)), width=4)

    bw, bh = int(325 * scale), int(92 * scale)
    x0, y0 = int(cx - bw / 2), int(cy - bh / 2)
    d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), radius=int(28 * scale), fill=(16, 28, 52, 245), outline=(*CYAN_NEON, 255), width=5)
    # Pulsing red notification dot
    dr = int(14 * scale)
    d.ellipse((x0 + int(24 * scale), cy - dr, x0 + int(24 * scale) + dr * 2, cy + dr), fill=(*RED_ALERT, 255))
    f = get_font("bold", max(14, int(38 * scale)))
    d.text((cx + int(22 * scale), cy), text, font=f, fill=(248, 252, 255, 255), anchor="mm")
    img.alpha_composite(ov)


def _draw_dopamine_and_drain(
    img: Image.Image,
    t: float,
    t0: float,
    phone_xy: tuple[float, float],
    chest_xy: tuple[float, float],
    intensity: float = 1.0,
) -> None:
    """Visual metaphor: fake neon dopamine bursts UP while golden life-energy streams out of his chest & YOU meter INTO the phone!"""
    ov = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    cycle = 0.74 if intensity < 1.2 else 0.54
    for i in range(9):
        age = (t - t0 + i * (cycle / 4.2)) % (cycle * 2.0)
        u = clamp(age / (cycle * 1.55))
        if u < 1.0:
            # 1) Fake neon dopamine icons floating UP from phone screen!
            px = phone_xy[0] - 42 + math.sin(u * 5.2 + i * 1.9) * 68
            py = phone_xy[1] - 42 - u * 275
            alpha = int(242 * math.sin(u * math.pi))
            if i % 3 == 0:
                _draw_heart(d, px, py, 16 + (i % 3) * 3, (*PINK_HEART, alpha))
            elif i % 3 == 1:
                # Play triangle icon
                s = 13 + (i % 2) * 4
                d.polygon([(px - s * 0.7, py - s), (px - s * 0.7, py + s), (px + s, py)], fill=(*CYAN_NEON, alpha))
            else:
                # Red alert notification dot
                r = 11 + (i % 2) * 3
                d.ellipse((px - r, py - r, px + r, py + r), fill=(*RED_ALERT, alpha))

        # 2) Golden life-energy sparks peeling from his chest & arching dramatically DOWN into the phone!
        gu = clamp((age * 1.12) / (cycle * 1.55))
        if gu < 1.0:
            if i % 3 == 0:
                # High drain arc cascading from upper-right (YOU meter direction) down into phone!
                p0 = (765 + (i - 4) * 14, 415)
                p1 = (715, 910)
                p2 = (phone_xy[0] + 6, phone_xy[1] - 6)
            else:
                # Direct life-energy stream peeling from his chest/heart BELOW his head into the phone screen!
                p0 = (chest_xy[0] - 8 + (i % 3 - 1) * 14, chest_xy[1] + 22 + (i % 2) * 18)
                p1 = (lerp(p0[0], phone_xy[0], 0.50), max(p0[1], phone_xy[1]) + 46)
                p2 = (phone_xy[0] + 4, phone_xy[1] + 2)
            inv = 1.0 - gu
            gx = inv * inv * p0[0] + 2 * inv * gu * p1[0] + gu * gu * p2[0]
            gy = inv * inv * p0[1] + 2 * inv * gu * p1[1] + gu * gu * p2[1]
            ga = int(248 * math.sin(gu * math.pi))
            col = lerp_col(GOLD_WARM, CYAN_NEON, gu * gu)
            r = 10.5 * (1.0 - gu * 0.32)
            d.ellipse((gx - r * 2.5, gy - r * 2.5, gx + r * 2.5, gy + r * 2.5), fill=(*col, ga // 3))
            d.ellipse((gx - r, gy - r, gx + r, gy + r), fill=(*col, ga))
    img.alpha_composite(ov)


def _draw_phone_monolith_cage(img: Image.Image, alpha: float, t: float, collapse_p: float = 0.0) -> None:
    """Scene 3 towering blue smartphone cage monolith (and sharp CRT horizontal collapse at blackout!)."""
    if alpha <= 0.02:
        return
    ov = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    mx0, my0, mx1, my1 = 128, 495, 952, 1585
    if collapse_p > 0.01:
        mid_y = (my0 + my1) * 0.5
        half_h = max(4.0, (my1 - my0) * 0.5 * (1.0 - collapse_p))
        my0, my1 = int(mid_y - half_h), int(mid_y + half_h)
        d.rounded_rectangle((mx0, my0, mx1, my1), radius=12, fill=(195, 245, 255, int(235 * alpha)), outline=(255, 255, 255, int(255 * alpha)), width=6)
        img.alpha_composite(ov)
        return

    a_fill = int(46 * alpha)
    a_edge = int(185 * alpha)
    d.rounded_rectangle((mx0, my0, mx1, my1), radius=54, fill=(16, 56, 106, a_fill), outline=(*CYAN_NEON, a_edge), width=8)
    d.rounded_rectangle((460, my0 + 24, 620, my0 + 44), radius=10, fill=(*CYAN_NEON, int(145 * alpha)))
    for k in range(6):
        bx = int(lerp(mx0 + 74, mx1 - 74, k / 5.0))
        d.line((bx, my0 + 70, bx, my1 - 32), fill=(*CYAN_NEON, int((66 + 26 * math.sin(t * 4 + k)) * alpha)), width=4)
    for j in range(5):
        fy = my1 - ((t * 210 + j * 225) % (my1 - my0 - 130)) - 75
        d.rounded_rectangle((mx0 + 96, int(fy - 58), mx1 - 96, int(fy + 58)), radius=15, outline=(*CYAN_NEON, int(85 * alpha)), width=3)
    img.alpha_composite(ov)


def _draw_dead_battery_glyph(img: Image.Image, cx: float, cy: float, alpha: float) -> None:
    if alpha <= 0.03:
        return
    ov = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    a = int(240 * clamp(alpha))
    d.rounded_rectangle((cx - 44, cy - 22, cx + 44, cy + 22), radius=8, fill=(24, 12, 18, int(a * 0.85)), outline=(*RED_ALERT, a), width=4)
    d.rectangle((cx + 44, cy - 9, cx + 52, cy + 9), fill=(*RED_ALERT, a))
    d.text((cx, cy), "0%", font=get_font("bold", 26), fill=(*RED_ALERT, a), anchor="mm")
    img.alpha_composite(ov)


def _apply_camera(img: Image.Image, zoom: float = 1.0, pan_x: float = 0.0, pan_y: float = 0.0) -> Image.Image:
    if abs(zoom - 1.0) < 0.002 and abs(pan_x) < 0.5 and abs(pan_y) < 0.5:
        return img
    cw = WIDTH / zoom
    ch = HEIGHT / zoom
    cx = clamp(WIDTH * 0.5 + pan_x, cw * 0.5, WIDTH - cw * 0.5)
    cy = clamp(HEIGHT * 0.5 + pan_y, ch * 0.5, HEIGHT - ch * 0.5)
    box = (cx - cw * 0.5, cy - ch * 0.5, cx + cw * 0.5, cy + ch * 0.5)
    return img.crop(box).resize((WIDTH, HEIGHT), Image.BICUBIC)


def render_frame(t: float, art: RoomArt, hide_text: bool = False) -> Image.Image:
    img = art.base_room.copy()
    phone_pct = 98.0
    you_pct = 100.0
    cam_zoom, cam_px, cam_py = 1.0, 0.0, 0.0
    closing_text = False

    # =========================================================================
    # SCENE 1 (0.0 - 4.0s): Warm cozy desk -> Phone PINGS "JUST 5 MIN" -> Picks it up!
    # =========================================================================
    if t < 4.0:
        ping_p = ease_out_back(norm_t(t, 1.35, 1.75))
        pick_p = smoothstep(norm_t(t, 2.35, 3.65))
        warmth = lerp(1.0, 0.72, pick_p)
        draw_window(img, art, t, "night", curtain_open=0.22, moon_prog=0.12, sunrise_p=0.0)
        draw_wall_clock(img, 238, 780, 102, 11.00 + t * 0.015, dim=0.06)
        draw_chair(img, 568, 1398, warmth=warmth)
        draw_desk_and_goals(
            img, art, warmth=warmth,
            phone_on_desk=(t < 3.05),
            phone_glow=clamp(norm_t(t, 1.35, 1.65)),
            phone_vibrate=1.0 if 1.35 <= t <= 2.15 else 0.0,
        )

        if t < 2.25:
            sketch = math.sin(t * 7.5) * 16
            l_hand = (315 + sketch * 0.3, 1264)
            r_hand = (348 + sketch, 1260)
            head_t = -0.26 if t < 1.45 else lerp(-0.26, -0.02, norm_t(t, 1.45, 2.0))
        elif t < 3.05:
            u = smoothstep(norm_t(t, 2.25, 3.05))
            l_hand = lerp2((315, 1264), (382, 1266), u)
            r_hand = lerp2((348, 1260), (412, 1264), u)
            head_t = lerp(-0.02, 0.24, u)
        else:
            u = smoothstep(norm_t(t, 3.05, 3.95))
            l_hand = lerp2((382, 1266), (434, 1188), u)
            r_hand = lerp2((412, 1264), (456, 1192), u)
            head_t = lerp(0.24, 0.34, u)

        pose = build_pose(
            pelvis=(552, 1384), torso_angle=lerp(-0.18, -0.08, pick_p), head_tilt=head_t,
            l_foot_t=(478, FLOOR_Y), r_foot_t=(550, FLOOR_Y + 3),
            l_hand_t=l_hand, r_hand_t=r_hand,
            facing=-1, scale=CHAR_SCALE, slouch=0.16,
            rim_col=lerp_col(RIM_GOLD, RIM_CYAN, pick_p * 0.8),
            rim_strength=0.78, rim_dir=(-0.7, -0.4),
        )
        draw_stickman(img, pose, t)
        if t >= 3.05:
            _draw_phone_in_hand(img, art, pose.r_hand[0] - 12, pose.r_hand[1] - 8, glow_strength=norm_t(t, 3.05, 3.6))
        if 1.38 <= t <= 3.05 and not hide_text:
            pill_s = ping_p * (1.0 - smoothstep(norm_t(t, 2.70, 3.05)))
            _draw_notif_pill(img, 405, 1138, "JUST 5 MIN", pill_s, t)

        phone_pct = 98.0 - pick_p * 1.0
        you_pct = 100.0
        cam_zoom, cam_px, cam_py = lerp(1.0, 1.04, smoothstep(t / 4.0)), -12 * pick_p, 18 * pick_p

    # =========================================================================
    # SCENE 2 (4.0 - 11.5s): Hypnotic scroll — neon dopamine UP, golden life orbs DRAIN DOWN, clock spins!
    # =========================================================================
    elif t < 11.5:
        u = norm_t(t, 4.0, 11.5)
        warmth = lerp(0.72, 0.14, smoothstep(u))
        draw_window(img, art, t, "night", curtain_open=0.22, moon_prog=lerp(0.12, 0.68, u), sunrise_p=0.0)
        draw_wall_clock(img, 238, 780, 102, 11.06 + u * 3.8 + u * u * 1.6, dim=lerp(0.08, 0.55, u))
        draw_chair(img, 568, 1398, warmth=warmth)
        draw_desk_and_goals(img, art, warmth=warmth, phone_on_desk=False)

        art.paste_glow(img, art.glow_cyan_lg, 445, 1165, scale=1.18 + 0.42 * u, alpha=0.45 + 0.28 * u)

        swipe = math.sin(t * 7.8) * 16.0
        slouch = lerp(0.22, 0.88, smoothstep(u))
        pelvis = (lerp(552, 572, u), lerp(1384, 1404, u))
        pose = build_pose(
            pelvis=pelvis, torso_angle=lerp(-0.10, -0.34, u), head_tilt=lerp(0.32, 0.58, u),
            l_foot_t=(478, FLOOR_Y), r_foot_t=(550, FLOOR_Y + 3),
            l_hand_t=(426, 1205 + u * 26), r_hand_t=(444, 1200 + u * 26 - max(0.0, swipe)),
            facing=-1, scale=CHAR_SCALE, slouch=slouch,
            rim_col=RIM_CYAN, rim_strength=0.86, rim_dir=(-0.85, 0.25),
        )
        draw_stickman(img, pose, t)
        phone_xy = (pose.l_hand[0] - 10, pose.l_hand[1] - 8)
        _draw_phone_in_hand(img, art, phone_xy[0], phone_xy[1], glow_strength=1.08)
        _draw_dopamine_and_drain(img, t, 4.0, phone_xy, pose.chest, intensity=1.0 + u * 0.5)

        phone_pct = lerp(97.0, 38.0, u)
        you_pct = lerp(100.0, 28.0, u)
        cam_zoom, cam_px, cam_py = lerp(1.04, 1.12, smoothstep(u)), lerp(-12, -32, u), lerp(18, 52, u)

    # =========================================================================
    # SCENE 3 (11.5 - 17.5s): Cold blue smartphone cage monolith rises -> YOU drops to 4%, PHONE hits 1%!
    # =========================================================================
    elif t < 17.5:
        u = norm_t(t, 11.5, 17.5)
        draw_window(img, art, t, "night", curtain_open=0.22, moon_prog=lerp(0.68, 0.96, u), sunrise_p=0.0)
        draw_wall_clock(img, 238, 780, 102, 16.46 + u * 5.2, dim=0.68)

        _draw_phone_monolith_cage(img, alpha=smoothstep(norm_t(t, 11.5, 13.0)), t=t)

        draw_chair(img, 568, 1398, warmth=0.05)
        draw_desk_and_goals(img, art, warmth=0.05, phone_on_desk=False)

        flicker = 1.0 if t < 16.5 else (0.38 + 0.62 * (1.0 if math.sin(t * 36) > 0 else 0.25))
        art.paste_glow(img, art.glow_cyan_lg, 435, 1195, scale=1.55, alpha=0.60 * flicker)

        swipe = math.sin(t * 10.5) * 12.0
        pose = build_pose(
            pelvis=(576, 1408), torso_angle=-0.42, head_tilt=0.68,
            l_foot_t=(478, FLOOR_Y), r_foot_t=(550, FLOOR_Y + 3),
            l_hand_t=(418, 1236), r_hand_t=(434, 1230 - max(0.0, swipe)),
            facing=-1, scale=CHAR_SCALE, slouch=1.0,
            rim_col=RED_ALERT if t > 16.2 else RIM_CYAN,
            rim_strength=0.90 * flicker, rim_dir=(-0.9, 0.2),
        )
        draw_stickman(img, pose, t)
        phone_xy = (pose.l_hand[0] - 10, pose.l_hand[1] - 8)
        _draw_phone_in_hand(img, art, phone_xy[0], phone_xy[1], glow_strength=1.18 * flicker)
        _draw_dopamine_and_drain(img, t, 4.0, phone_xy, pose.chest, intensity=1.45)

        phone_pct = lerp(38.0, 1.0, u)
        you_pct = lerp(28.0, 4.0, u)
        cam_zoom, cam_px, cam_py = lerp(1.12, 1.04, smoothstep(u)), lerp(-32, -8, u), lerp(52, 24, u)

    # =========================================================================
    # SCENE 4 (17.5 - 21.5s): 0% CRT BLACKOUT! Stark moonlit silence -> lone surviving warm ember!
    # =========================================================================
    elif t < 21.5:
        u = norm_t(t, 17.5, 21.5)
        draw_window(img, art, t, "blackout", curtain_open=0.22, moon_prog=0.95, sunrise_p=0.0)
        draw_wall_clock(img, 238, 780, 102, 21.66, dim=0.78)
        draw_chair(img, 568, 1398, warmth=0.03)

        # Sharp CRT horizontal collapse of blue cage in first 0.35s!
        if t < 17.90:
            cp = smoothstep(norm_t(t, 17.50, 17.88))
            _draw_phone_monolith_cage(img, alpha=1.0 - cp * 0.7, t=t, collapse_p=cp)

        ember = smoothstep(norm_t(t, 19.0, 20.5)) * (0.82 + 0.18 * math.sin(t * 4.2))
        draw_desk_and_goals(img, art, warmth=0.04 + ember * 0.24, ember_pulse=ember, phone_on_desk=False)

        lift_head = smoothstep(norm_t(t, 19.5, 21.2))
        pose = build_pose(
            pelvis=(572, 1404), torso_angle=lerp(-0.40, -0.22, lift_head),
            head_tilt=lerp(0.66, 0.10, lift_head),
            l_foot_t=(478, FLOOR_Y), r_foot_t=(550, FLOOR_Y + 3),
            l_hand_t=(424, 1248), r_hand_t=(444, 1250),
            facing=-1, scale=CHAR_SCALE, slouch=lerp(0.95, 0.42, lift_head),
            rim_col=lerp_col(RIM_MOON, RIM_GOLD, lift_head * 0.75),
            rim_strength=0.70, rim_dir=(0.75, -0.65),
        )
        draw_stickman(img, pose, t)
        _draw_phone_in_hand(img, art, pose.l_hand[0] - 10, pose.l_hand[1] - 8, glow_strength=0.0, dead=True)

        # Dim flickering red 0% icon hovering above dead phone right after blackout!
        if 17.65 <= t <= 19.25:
            da = math.sin(norm_t(t, 17.65, 19.25) * math.pi) * (0.7 + 0.3 * math.sin(t * 16.0))
            _draw_dead_battery_glyph(img, pose.l_hand[0] - 12, pose.l_hand[1] - 58, da)

        phone_pct = 0.0
        you_pct = 4.0
        cam_zoom, cam_px, cam_py = lerp(1.04, 1.01, smoothstep(u)), -8 * (1 - u), 18 * (1 - u)

    # =========================================================================
    # SCENE 5 (21.5 - 27.2s): Sets phone FACE-DOWN -> stands tall -> walks (0 foot slide!) -> opens curtains -> SUNRISE!
    # =========================================================================
    elif t < 27.2:
        curtain_p = smoothstep(norm_t(t, 24.45, 25.85))
        sunrise_p = smoothstep(norm_t(t, 24.45, 26.85))
        warmth = lerp(0.20, 1.0, sunrise_p)

        draw_window(img, art, t, "sunrise", curtain_open=lerp(0.22, 0.96, curtain_p), moon_prog=1.0, sunrise_p=sunrise_p)
        draw_wall_clock(img, 238, 780, 102, 6.0 + sunrise_p * 0.25, dim=lerp(0.55, 0.0, sunrise_p))
        draw_chair(img, 568, 1398, warmth=warmth)
        phone_down = t >= 22.22
        draw_desk_and_goals(
            img, art, warmth=warmth, ember_pulse=1.0 - sunrise_p * 0.45,
            phone_on_desk=phone_down, phone_glow=0.0, phone_face_down=True,
        )

        # Floating golden dust motes + rising golden recharge sparks into YOU battery!
        if sunrise_p > 0.12:
            ov = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
            od = ImageDraw.Draw(ov)
            for i in range(32):
                mx = int(180 + hash1(i * 3.1) * 820 + math.sin(t * 1.4 + i) * 20)
                my = int(560 + hash1(i * 5.7) * 940 - (t - 24.4) * (22 + hash1(i * 2.3) * 28))
                mr = 3 + (i % 4)
                od.ellipse((mx - mr, my - mr, mx + mr, my + mr), fill=(*GOLD_GLOW, int(195 * sunrise_p)))
            # Rising golden energy motes from stickman up toward YOU battery!
            for j in range(6):
                ru = ((t - 24.45) * 0.95 + j * 0.17) % 1.0
                rx = lerp(765, 780, ru) + math.sin(ru * 6.0 + j) * 32
                ry = lerp(1180, 390, ru)
                ra = int(235 * math.sin(ru * math.pi) * sunrise_p)
                od.ellipse((rx - 8, ry - 8, rx + 8, ry + 8), fill=(*GOLD_WARM, ra))
            img.alpha_composite(ov)

        if t < 22.45:
            p = smoothstep(norm_t(t, 21.5, 22.22))
            pose = build_pose(
                pelvis=(554, 1384), torso_angle=lerp(-0.22, -0.30, p), head_tilt=0.16,
                l_foot_t=(478, FLOOR_Y), r_foot_t=(550, FLOOR_Y + 3),
                l_hand_t=lerp2((424, 1248), (392, 1266), p),
                r_hand_t=lerp2((444, 1250), (414, 1268), p),
                facing=-1, scale=CHAR_SCALE, slouch=0.35 * (1 - p),
                rim_col=RIM_GOLD, rim_strength=0.72, rim_dir=(-0.6, -0.5),
            )
            draw_stickman(img, pose, t)
            if not phone_down:
                _draw_phone_in_hand(img, art, pose.l_hand[0] - 8, pose.l_hand[1] - 4, glow_strength=0.0, dead=True)
        elif t < 23.35:
            p = smoothstep(norm_t(t, 22.45, 23.35))
            pose = build_pose(
                pelvis=(lerp(554, 608, p), lerp(1384, 1352, p)),
                torso_angle=lerp(-0.14, 0.05, p), head_tilt=lerp(0.08, -0.04, p),
                l_foot_t=(lerp(478, 568, p), FLOOR_Y), r_foot_t=(lerp(550, 636, p), FLOOR_Y),
                l_hand_t=(lerp(470, 565, p), lerp(1255, 1310, p)),
                r_hand_t=(lerp(495, 655, p), lerp(1255, 1305, p)),
                facing=1, scale=CHAR_SCALE, slouch=0.0, scarf_lift=0.25 * p,
                rim_col=RIM_GOLD, rim_strength=0.76, rim_dir=(0.7, -0.7),
            )
            draw_stickman(img, pose, t)
        elif t < 24.45:
            wp = norm_t(t, 23.35, 24.45)
            px = lerp(608, 775, wp)
            bob = abs(math.sin(wp * math.pi * 2.0)) * 13.0
            if wp < 0.5:
                s = smoothstep(wp * 2.0)
                l_foot = (568, FLOOR_Y)
                r_foot = (lerp(636, 755, s), FLOOR_Y - math.sin(s * math.pi) * 44)
            else:
                s = smoothstep((wp - 0.5) * 2.0)
                r_foot = (755, FLOOR_Y)
                l_foot = (lerp(568, 718, s), FLOOR_Y - math.sin(s * math.pi) * 44)
            pose = build_pose(
                pelvis=(px, 1352 - bob), torso_angle=0.08, head_tilt=-0.04,
                l_foot_t=l_foot, r_foot_t=r_foot,
                l_hand_t=(px - 44 + math.sin(wp * 6.28) * 38, 1305),
                r_hand_t=(px + 65 - math.sin(wp * 6.28) * 32, lerp(1300, 1175, wp)),
                facing=1, scale=CHAR_SCALE, slouch=0.0, scarf_lift=0.45,
                rim_col=RIM_GOLD, rim_strength=0.82, rim_dir=(0.8, -0.6),
            )
            draw_stickman(img, pose, t)
        else:
            open_arm = smoothstep(norm_t(t, 24.45, 25.55))
            relax = smoothstep(norm_t(t, 25.65, 26.85))
            pose = build_pose(
                pelvis=(775, 1352), torso_angle=lerp(0.06, -0.04, relax), head_tilt=lerp(-0.08, -0.18, relax),
                l_foot_t=(718, FLOOR_Y), r_foot_t=(815, FLOOR_Y),
                l_hand_t=lerp2((715, 1145), (710, 1295), relax),
                r_hand_t=lerp2((lerp(835, 920, open_arm), 1120), (848, 1290), relax),
                facing=1, scale=CHAR_SCALE, slouch=0.0, scarf_lift=0.70,
                rim_col=RIM_GOLD, rim_strength=0.96, rim_dir=(0.9, -0.45),
            )
            draw_stickman(img, pose, t)

        phone_pct = 0.0
        you_pct = lerp(4.0, 100.0, ease_out_cubic(sunrise_p))
        cam_zoom = lerp(1.01, 1.0, smoothstep(norm_t(t, 21.5, 27.2)))

    # =========================================================================
    # SCENE 6 (27.2 - 30.0s): Golden sunrise -> Phone behind him VIBRATES -> Safe-zone Punchline Text!
    # =========================================================================
    else:
        u = norm_t(t, 27.2, 30.0)
        buzz = 1.0 if (27.75 <= t <= 28.45 or 28.95 <= t <= 29.45) else 0.0
        draw_window(img, art, t, "sunrise", curtain_open=0.96, moon_prog=1.0, sunrise_p=1.0)
        draw_wall_clock(img, 238, 780, 102, 6.25, dim=0.0)
        draw_chair(img, 568, 1398, warmth=1.0)
        draw_desk_and_goals(
            img, art, warmth=1.0, ember_pulse=0.45,
            phone_on_desk=True, phone_glow=0.0, phone_vibrate=buzz * (t * 6.0), phone_face_down=True,
        )

        ov = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        for i in range(32):
            mx = int(180 + hash1(i * 3.1) * 820 + math.sin(t * 1.4 + i) * 20)
            my = int(560 + hash1(i * 5.7) * 940 - (t - 24.4) * (22 + hash1(i * 2.3) * 28))
            mr = 3 + (i % 4)
            od.ellipse((mx - mr, my - mr, mx + mr, my + mr), fill=(*GOLD_GLOW, 195))
        img.alpha_composite(ov)

        turn_p = smoothstep(norm_t(t, 27.85, 28.65))
        pose = build_pose(
            pelvis=(775, 1352), torso_angle=-0.04, head_tilt=lerp(-0.18, 0.14, turn_p),
            l_foot_t=(718, FLOOR_Y), r_foot_t=(815, FLOOR_Y),
            l_hand_t=(712, 1300), r_hand_t=(846, 1296),
            facing=1, scale=CHAR_SCALE, slouch=0.0, scarf_lift=0.48,
            rim_col=RIM_GOLD, rim_strength=0.96, rim_dir=(0.9, -0.45),
        )
        draw_stickman(img, pose, t)

        phone_pct = 1.0 if buzz > 0 else 0.0
        you_pct = 100.0
        cam_zoom, cam_px, cam_py = lerp(1.0, 1.04, smoothstep(u)), lerp(0, -14, u), lerp(0, 12, u)
        closing_text = True

    # Apply camera movement FIRST, then composite screen-space HUD & closing typography so NOTHING ever clips!
    img = _apply_camera(img, zoom=cam_zoom, pan_x=cam_px, pan_y=cam_py)
    draw_dual_batteries(img, art, phone_pct=phone_pct, you_pct=you_pct, t=t)

    # Clean, haunting minimal cinema closing line in UPPER-CENTER SAFE ZONE (y=415..535, clear of Shorts UI!)
    if closing_text and t >= 27.65 and not hide_text:
        ta = smoothstep(norm_t(t, 27.65, 28.35))
        ov = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        f_main = get_font("serif", 48)
        f_sub = get_font("bold", 36)
        # Soft floating dark backdrop blur shadow (no heavy rectangular box!)
        od.rounded_rectangle((46, 405, WIDTH - 46, 548), radius=30, fill=(10, 14, 26, int(152 * ta)))
        od.text((WIDTH // 2, 452), "Your phone isn't the only battery.", font=f_main, fill=(255, 248, 230, int(255 * ta)), anchor="mm")
        sub_a = smoothstep(norm_t(t, 28.30, 28.95))
        if sub_a > 0.02:
            od.text((WIDTH // 2, 514), "What's yours at right now?", font=f_sub, fill=(*GOLD_WARM, int(250 * sub_a)), anchor="mm")
        img.alpha_composite(ov)

    return img.convert("RGB")
