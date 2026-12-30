"""Scene choreography, props, glowing house, empty chair, and captions for 'Seen' (20s, 60 FPS)."""

from __future__ import annotations

import json
import math
import os
from typing import Dict, List, Tuple

from config import (
    WIDTH,
    HEIGHT,
    OUT_DIR,
    WHITE_CORE,
    WHITE_GLOW,
    WHITE_DIM,
    RED_CORE,
    RED_GLOW,
    GOLD_CORE,
    GOLD_GLOW,
    GOLD_DIM,
)
from easing import (
    Vec2,
    clamp,
    lerp,
    lerp2,
    lerp_col,
    norm_t,
    smoothstep,
    smootherstep,
    ease_in_out_sine,
    ease_out_cubic,
    ease_in_cubic,
    ease_out_quad,
    quad_bezier,
    sample_polyline_partial,
    catenary_points,
)
from thread_renderer import Camera, ThreadCanvas
from character import SonPose, build_son_pose, blend_son_poses, draw_son, draw_phone


def load_timing_lock() -> dict:
    p = os.path.join(OUT_DIR, "timing_lock.json")
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def _draw_dust_motes(tc: ThreadCanvas, t: float, seed_offset: int = 0, tint: str = "white") -> None:
    """Ultra-subtle drifting luminous thread motes for atmospheric depth."""
    col_c = WHITE_CORE if tint == "white" else (GOLD_CORE if tint == "gold" else RED_CORE)
    col_g = WHITE_GLOW if tint == "white" else (GOLD_GLOW if tint == "gold" else RED_GLOW)
    for i in range(16):
        k = i + seed_offset * 17
        bx = ((k * 197.3) % 980.0) + 50.0
        by = ((k * 311.7) % 1320.0) + 420.0
        dx = math.sin(t * (0.35 + (i % 5) * 0.08) + k) * 26.0
        dy = -((t * (7.0 + (i % 4) * 3.0) + k * 23.0) % 240.0) + 120.0
        pulse = 0.45 + 0.55 * math.sin(t * (1.2 + (i % 3) * 0.5) + k * 1.7)
        tc.draw_spark((bx + dx, by + dy), radius=1.5 + (i % 3) * 0.45, core_col=col_c, glow_col=col_g, alpha=0.14 * pulse)


def _draw_floor_line(tc: ThreadCanvas, y: float, x0: float, x1: float, alpha: float = 0.30) -> None:
    """Thin luminous horizon/floor thread that fades gently at both ends."""
    segs = 28
    for i in range(segs):
        u0 = i / float(segs)
        u1 = (i + 1) / float(segs)
        um = (u0 + u1) * 0.5
        edge_fade = math.sin(um * math.pi) ** 0.75
        p0 = (lerp(x0, x1, u0), y)
        p1 = (lerp(x0, x1, u1), y)
        tc.draw_thread([p0, p1], WHITE_DIM, WHITE_GLOW, width=2.0, alpha=alpha * edge_fade, glow_mult=0.55, wide_mult=0.35)


# =============================================================================
# SHARED ARCHITECTURE: THE GLOWING GOLDEN HOUSE (Scene 2 hero + Scene 3 distant)
# =============================================================================

def _house_strokes(cx: float, floor_y: float, scale: float = 1.0) -> List[Tuple[str, List[Vec2], float, float]]:
    """Normalized stroke list for the iconic golden house: (name, pts, start_u, end_u)."""
    w = 430.0 * scale
    wall_h = 330.0 * scale
    roof_h = 215.0 * scale
    eave = 42.0 * scale

    xL = cx - w * 0.5
    xR = cx + w * 0.5
    y_eave = floor_y - wall_h
    y_peak = y_eave - roof_h

    # Arched doorway centered-left
    dw = 86.0 * scale
    dh = 165.0 * scale
    dx0 = cx - dw * 0.5
    dx1 = cx + dw * 0.5
    dy_arch = floor_y - dh + dw * 0.5
    door_pts: List[Vec2] = [(dx0, floor_y), (dx0, dy_arch)]
    for k in range(1, 13):
        ang = lerp(math.pi, 0.0, k / 12.0)
        door_pts.append((cx + math.cos(ang) * (dw * 0.5), dy_arch - math.sin(ang) * (dw * 0.5)))
    door_pts.append((dx1, floor_y))

    # Left & right paned windows
    def _rect(x0: float, y0: float, rw: float, rh: float) -> List[Vec2]:
        return [(x0, y0), (x0 + rw, y0), (x0 + rw, y0 + rh), (x0, y0 + rh), (x0, y0)]

    win_w = 78.0 * scale
    win_h = 86.0 * scale
    wy = floor_y - 225.0 * scale
    lx0 = xL + 46.0 * scale
    rx0 = xR - 46.0 * scale - win_w

    # Chimney on right roof slope
    ch_x0 = cx + 82.0 * scale
    ch_x1 = cx + 132.0 * scale
    ch_y_base_l = lerp(y_peak, y_eave, (ch_x0 - cx) / (w * 0.5 + eave))
    ch_y_base_r = lerp(y_peak, y_eave, (ch_x1 - cx) / (w * 0.5 + eave))
    ch_top = y_peak + 18.0 * scale

    # Gentle curling smoke thread above chimney
    smoke = quad_bezier(
        ((ch_x0 + ch_x1) * 0.5, ch_top - 8.0 * scale),
        ((ch_x0 + ch_x1) * 0.5 + 34.0 * scale, ch_top - 52.0 * scale),
        ((ch_x0 + ch_x1) * 0.5 - 6.0 * scale, ch_top - 102.0 * scale),
        steps=16,
    )

    # Circular attic gable window
    attic_cy = y_eave - roof_h * 0.42
    attic_r = 28.0 * scale
    attic = [
        (cx + math.cos(2 * math.pi * i / 24) * attic_r, attic_cy + math.sin(2 * math.pi * i / 24) * attic_r)
        for i in range(25)
    ]

    return [
        ("base_left", [(xL - 28.0 * scale, floor_y), (xL, floor_y), (xL, y_eave)], 0.00, 0.14),
        ("base_right", [(xL, floor_y), (xR, floor_y), (xR + 28.0 * scale, floor_y)], 0.12, 0.24),
        ("right_wall", [(xR, floor_y), (xR, y_eave)], 0.22, 0.34),
        ("roof_main", [(xL - eave, y_eave + 18.0 * scale), (cx, y_peak), (xR + eave, y_eave + 18.0 * scale)], 0.32, 0.50),
        ("eave_beam", [(xL, y_eave), (xR, y_eave)], 0.48, 0.56),
        ("chimney", [(ch_x0, ch_y_base_l), (ch_x0, ch_top), (ch_x1, ch_top), (ch_x1, ch_y_base_r)], 0.55, 0.64),
        ("smoke", smoke, 0.62, 0.68),
        ("door", door_pts, 0.66, 0.78),
        ("win_l", _rect(lx0, wy, win_w, win_h), 0.76, 0.84),
        ("win_l_h", [(lx0, wy + win_h * 0.5), (lx0 + win_w, wy + win_h * 0.5)], 0.82, 0.85),
        ("win_l_v", [(lx0 + win_w * 0.5, wy), (lx0 + win_w * 0.5, wy + win_h)], 0.83, 0.86),
        ("win_r", _rect(rx0, wy, win_w, win_h), 0.84, 0.92),
        ("win_r_h", [(rx0, wy + win_h * 0.5), (rx0 + win_w, wy + win_h * 0.5)], 0.90, 0.93),
        ("win_r_v", [(rx0 + win_w * 0.5, wy), (rx0 + win_w * 0.5, wy + win_h)], 0.91, 0.94),
        ("attic", attic, 0.93, 1.00),
    ]


def draw_golden_house(
    tc: ThreadCanvas,
    cx: float,
    floor_y: float,
    scale: float,
    progress: float = 1.0,
    alpha: float = 1.0,
    dim_distant: bool = False,
    t: float = 0.0,
) -> Vec2:
    """Draw the golden thread house progressively (0..1) and return active drawing tip position."""
    strokes = _house_strokes(cx, floor_y, scale=scale)
    core_c = GOLD_DIM if dim_distant else GOLD_CORE
    glow_c = GOLD_DIM if dim_distant else GOLD_GLOW
    base_w = (2.2 if dim_distant else 3.4) * max(0.55, scale ** 0.55)
    glow_m = 0.35 if dim_distant else (1.05 + 0.12 * math.sin(t * 2.4))

    # Warm golden interior radiance blooming as the house nears completion (not when dim/distant!)
    if not dim_distant and progress > 0.35:
        bloom_a = smoothstep(norm_t(progress, 0.35, 1.0)) * 0.24 * alpha
        tc.draw_ambient_glow((cx, floor_y - 210.0 * scale), radius_world=290.0 * scale, col=GOLD_GLOW, alpha=bloom_a)

    active_tip: Vec2 = (cx - 215.0 * scale, floor_y)
    for name, pts, s0, s1 in strokes:
        if progress <= s0:
            continue
        frac = clamp((progress - s0) / max(1e-4, s1 - s0))
        sub, tip = sample_polyline_partial(pts, ease_in_out_sine(frac))
        if len(sub) >= 2:
            w = base_w * (0.72 if name in ("smoke", "win_l_h", "win_l_v", "win_r_h", "win_r_v") else 1.0)
            a = alpha * (0.65 if name == "smoke" else 1.0)
            tc.draw_thread(sub, core_c, glow_c, width=w, alpha=a, glow_mult=glow_m, wide_mult=0.45 if dim_distant else 1.0)
        if frac < 1.0:
            active_tip = tip
            if not dim_distant:
                tc.draw_spark(tip, radius=4.8, core_col=(255, 250, 228), glow_col=GOLD_GLOW, alpha=alpha)
        else:
            active_tip = tip
    return active_tip


# =============================================================================
# SCENE 1 (0.0 - 5.0s): BUSY TYPING + "MUM" RED THREAD + SHARP SWIPE
# =============================================================================

def render_scene_1(tc: ThreadCanvas, t: float, timing: dict) -> None:
    swipe_t = timing["cues"]["swipe"]

    # Slow push-in camera (zoom 1.04 -> 1.20 smoothly focused on son + laptop + glowing Mum phone)
    push_u = ease_in_out_sine(norm_t(t, 0.0, 5.0))
    tc.cam = Camera(
        cx=lerp(548.0, 582.0, push_u),
        cy=lerp(1005.0, 1085.0, push_u),
        zoom=lerp(1.04, 1.20, push_u),
    )

    _draw_dust_motes(tc, t, seed_offset=1, tint="white")

    floor_y = 1435.0
    desk_y = 1170.0
    _draw_floor_line(tc, floor_y, 80.0, 1000.0, alpha=0.28)

    # Minimalist glowing-thread desk & stool (dimmed white thread so hero & red phone pop!)
    prop_a = 0.48
    # Desk tabletop + legs
    tc.draw_thread([(455.0, desk_y), (885.0, desk_y)], WHITE_DIM, WHITE_GLOW, width=2.8, alpha=prop_a, glow_mult=0.6)
    tc.draw_thread([(485.0, desk_y), (485.0, floor_y)], WHITE_DIM, WHITE_GLOW, width=2.4, alpha=prop_a * 0.85, glow_mult=0.5)
    tc.draw_thread([(855.0, desk_y), (855.0, floor_y)], WHITE_DIM, WHITE_GLOW, width=2.4, alpha=prop_a * 0.85, glow_mult=0.5)

    # Minimalist chair under the son
    seat_y = 1280.0
    tc.draw_thread([(276.0, seat_y), (414.0, seat_y)], WHITE_DIM, WHITE_GLOW, width=2.5, alpha=prop_a, glow_mult=0.55)
    tc.draw_thread([(288.0, seat_y), (278.0, floor_y)], WHITE_DIM, WHITE_GLOW, width=2.3, alpha=prop_a * 0.8, glow_mult=0.45)
    tc.draw_thread([(400.0, seat_y), (410.0, floor_y)], WHITE_DIM, WHITE_GLOW, width=2.3, alpha=prop_a * 0.8, glow_mult=0.45)
    # Slim curved backrest
    tc.draw_thread(quad_bezier((284.0, seat_y), (272.0, seat_y - 68.0), (278.0, seat_y - 132.0), 12), WHITE_DIM, WHITE_GLOW, width=2.3, alpha=prop_a * 0.78, glow_mult=0.45)

    # Open laptop on desk (clean angled thread silhouette + subtle cool screen light)
    tc.draw_thread([(506.0, desk_y - 3.0), (628.0, desk_y - 3.0)], WHITE_CORE, WHITE_GLOW, width=2.6, alpha=0.68, glow_mult=0.75)
    tc.draw_thread([(618.0, desk_y - 3.0), (660.0, desk_y - 100.0)], WHITE_CORE, WHITE_GLOW, width=2.8, alpha=0.78, glow_mult=0.95)
    tc.draw_ambient_glow((604.0, desk_y - 60.0), radius_world=130.0, col=WHITE_GLOW, alpha=0.14)

    # Phone position on desk right beside laptop (upright on minimal stand so "Mum" is super legible!)
    phone_cx, phone_cy = 776.0, desk_y - 66.0
    tc.draw_thread([(756.0, desk_y), (794.0, desk_y), (782.0, desk_y - 14.0)], WHITE_DIM, WHITE_GLOW, width=1.9, alpha=0.35, glow_mult=0.4)

    # Determine phone state: buzzing red with "Mum" until swipe_t, then dismissed!
    dismissed = t >= swipe_t
    if not dismissed:
        cyc = (t % 1.45)
        buzz_on = (0.12 <= cyc <= 0.52) or (0.68 <= cyc <= 1.08)
        vib_amp = 2.6 if buzz_on else 0.55
        phone_anchor = draw_phone(
            tc, phone_cx, phone_cy, scale=1.08, angle_rad=0.04,
            state="red", intensity=1.0, show_mum=True,
            ring_phase=(t * 0.72) % 1.0, vib_amp=vib_amp, t=t,
        )
    else:
        fade_off = 1.0 - ease_out_cubic(norm_t(t, swipe_t, swipe_t + 0.14))
        phone_anchor = draw_phone(
            tc, phone_cx, phone_cy, scale=1.08, angle_rad=0.04,
            state="red" if fade_off > 0.05 else "off",
            intensity=max(0.0, fade_off), show_mum=(fade_off > 0.12),
            ring_phase=0.0, vib_amp=0.0, t=t,
        )

    # Son seated typing busily (head NEVER turns toward the phone — locked down on laptop!)
    scale = 1.18
    pelvis = (348.0, seat_y - 4.0)
    # Rapid focused finger/wrist typing motion
    is_typing = (t < swipe_t - 0.30) or (t > swipe_t + 0.52)
    ty_l = math.sin(t * 17.5) * 6.5 if is_typing else 0.0
    ty_r = math.cos(t * 19.2) * 6.5 if is_typing else 0.0
    head_bob = math.sin(t * 3.8) * 0.025

    l_hand_base = (518.0, desk_y - 12.0 + ty_l)
    r_hand_base = (552.0, desk_y - 12.0 + ty_r)

    # Right hand swipe trajectory across the phone without looking!
    if swipe_t - 0.28 <= t <= swipe_t + 0.54:
        if t < swipe_t:
            u = ease_out_cubic(norm_t(t, swipe_t - 0.28, swipe_t))
            r_hand = lerp2(r_hand_base, (phone_cx - 28.0, phone_cy + 14.0), u)
        elif t < swipe_t + 0.16:
            u = ease_out_quad(norm_t(t, swipe_t, swipe_t + 0.16))
            r_hand = lerp2((phone_cx - 28.0, phone_cy + 14.0), (phone_cx + 42.0, phone_cy - 18.0), u)
        else:
            u = ease_in_out_sine(norm_t(t, swipe_t + 0.16, swipe_t + 0.54))
            r_hand = lerp2((phone_cx + 42.0, phone_cy - 18.0), r_hand_base, u)
    else:
        r_hand = r_hand_base

    pose = build_son_pose(
        pelvis=pelvis,
        torso_angle=0.32,
        head_tilt=0.32 + head_bob,
        l_foot_t=(424.0, floor_y),
        r_foot_t=(454.0, floor_y),
        l_hand_t=l_hand_base,
        r_hand_t=r_hand,
        facing=1,
        scale=scale,
        shoulder_drop=0.04,
        spine_slouch=0.40,
        elbow_back=True,
        knee_fwd=True,
    )
    # Natural seated 90-degree bent knees over chair edge (thigh horizontal, shin vertical to floor!)
    pose.l_knee = (420.0, seat_y + 2.0)
    pose.r_knee = (444.0, seat_y + 4.0)
    pose.l_foot = (416.0, floor_y)
    pose.r_foot = (450.0, floor_y)

    # Trembling red thread joining phone ("Mum") directly to the son's chest!
    chest_anchor = (pose.chest[0] + 10.0, pose.chest[1] + 6.0)
    if t < swipe_t:
        # Organic trembling red filament with a travelling pulse from phone -> chest
        pts = catenary_points(phone_anchor, chest_anchor, sag=46.0, steps=44, tremble_amp=6.5, t=t, freq=22.0)
        tc.draw_thread(pts, RED_CORE, RED_GLOW, width=3.2, alpha=0.95, glow_mult=1.22)
        # Travelling heartbeat spark along the red thread toward his chest
        pulse_u = (t * 0.85) % 1.0
        _, spark_pt = sample_polyline_partial(pts, pulse_u)
        tc.draw_spark(spark_pt, radius=4.2, core_col=(255, 210, 215), glow_col=RED_GLOW, alpha=0.88)
        # Soft red heartbeat glow on his chest where the thread meets him
        tc.draw_ambient_glow(chest_anchor, radius_world=46.0, col=RED_GLOW, alpha=0.18 + 0.08 * math.sin(t * 9.0))
    elif t < swipe_t + 0.44:
        # Sharp swipe cuts the thread -> recoils back into the phone!
        rec_u = ease_out_cubic(norm_t(t, swipe_t, swipe_t + 0.44))
        rem_frac = clamp(1.0 - rec_u)
        pts_full = catenary_points(phone_anchor, chest_anchor, sag=46.0 + rec_u * 40.0, steps=36, tremble_amp=12.0 * (1.0 - rec_u), t=t, freq=34.0)
        sub, tip = sample_polyline_partial(pts_full, rem_frac)
        if len(sub) >= 2:
            tc.draw_thread(sub, RED_CORE, RED_GLOW, width=3.0 * (1.0 - 0.4 * rec_u), alpha=(1.0 - rec_u) * 0.95, glow_mult=1.1)
        tc.draw_spark(tip, radius=4.6 * (1.0 - rec_u), core_col=(255, 220, 220), glow_col=RED_GLOW, alpha=1.0 - rec_u)

    # Sharp visual swipe streak across phone right at swipe_t
    if swipe_t - 0.02 <= t <= swipe_t + 0.28:
        su = norm_t(t, swipe_t - 0.02, swipe_t + 0.28)
        sa = math.sin(su * math.pi)
        swipe_arc = quad_bezier(
            (phone_cx - 46.0, phone_cy + 24.0),
            (phone_cx + 4.0, phone_cy - 10.0),
            (phone_cx + 62.0, phone_cy - 28.0),
            steps=16,
        )
        tc.draw_thread(swipe_arc, (255, 240, 242), RED_GLOW, width=4.2 * sa, alpha=sa * 0.92, glow_mult=1.35)

    draw_son(tc, pose, alpha=1.0)


# =============================================================================
# SCENE 2 (5.0 - 13.0s): PULLS GOLD THREAD FROM BODY -> DRAWS GLOWING HOUSE
# =============================================================================

def render_scene_2(tc: ThreadCanvas, t: float, timing: dict) -> None:
    cues = timing["cues"]
    u_scene = norm_t(t, 5.0, 13.0)

    # Slow pull-back camera (zoom 1.12 -> 0.80) keeping generous margins around phone, son, and glowing house!
    pull_u = ease_in_out_sine(u_scene)
    tc.cam = Camera(
        cx=lerp(450.0, 540.0, pull_u),
        cy=lerp(1165.0, 1020.0, pull_u),
        zoom=lerp(1.12, 0.80, pull_u),
    )

    _draw_dust_motes(tc, t, seed_offset=2, tint="gold")

    floor_y = 1465.0
    _draw_floor_line(tc, floor_y, -120.0, 1260.0, alpha=0.30)

    # House drawing progress (5.05s -> 12.45s) — centered cleanly so roof eaves never touch screen edge!
    house_prog = smootherstep(norm_t(t, 5.05, 12.45))
    house_cx = 720.0
    house_scale = 1.06
    active_tip = draw_golden_house(tc, house_cx, floor_y, scale=house_scale, progress=house_prog, alpha=1.0, dim_distant=False, t=t)

    # Son standing left of the house, physically growing thinner as he weaves!
    thin_u = smoothstep(norm_t(t, 5.2, 12.6))
    son_x = lerp(378.0, 342.0, ease_in_out_sine(u_scene))
    scale = 1.14

    # Sweeping artistic weaving arm motion following the active golden drawing tip
    is_drawing = t < 12.45
    pelvis = (son_x, floor_y - 150.0 * scale)

    if is_drawing:
        # Expressive sweeping arm directed toward the current drawing stroke
        dx_tip = active_tip[0] - son_x
        dy_tip = active_tip[1] - (floor_y - 250.0 * scale)
        ang = math.atan2(dy_tip, max(40.0, dx_tip))
        weave_wave = math.sin(t * 4.4) * 16.0
        reach_r = 96.0 * scale
        r_hand = (
            son_x + 28.0 + math.cos(ang) * reach_r,
            (floor_y - 258.0 * scale) + math.sin(ang) * reach_r * 0.72 + weave_wave,
        )
        # Left hand pulls the glowing gold thread smoothly out from his own chest!
        pull_pulse = math.sin(t * 3.1) * 9.0
        l_hand = (son_x + 42.0 + pull_pulse, floor_y - 224.0 * scale - pull_pulse * 0.4)
        torso_ang = lerp(0.14, 0.04, u_scene) + math.sin(t * 2.2) * 0.03
        head_tilt = clamp(ang * 0.35, -0.32, 0.16)
    else:
        # Brief proud exhale gazing up at the finished glowing golden house
        admire_u = ease_out_cubic(norm_t(t, 12.45, 13.0))
        r_hand = lerp2((son_x + 110.0, floor_y - 300.0 * scale), (son_x + 34.0, floor_y - 160.0 * scale), admire_u)
        l_hand = lerp2((son_x + 42.0, floor_y - 224.0 * scale), (son_x - 24.0, floor_y - 155.0 * scale), admire_u)
        torso_ang = lerp(0.04, -0.05, admire_u)
        head_tilt = lerp(-0.18, -0.26, admire_u)

    pose = build_son_pose(
        pelvis=pelvis,
        torso_angle=torso_ang,
        head_tilt=head_tilt,
        l_foot_t=(son_x - 26.0 * scale, floor_y),
        r_foot_t=(son_x + 32.0 * scale, floor_y),
        l_hand_t=l_hand,
        r_hand_t=r_hand,
        facing=1,
        scale=scale,
        shoulder_drop=thin_u * 0.22,
        spine_slouch=thin_u * 0.18,
        elbow_back=True,
        knee_fwd=True,
        thinness=thin_u,
        gold_tint=0.35 + 0.55 * house_prog,
    )

    # Luminous gold thread pulled straight out of his chest -> left hand -> right hand -> active house tip!
    if t < 12.65:
        thread_a = 1.0 if t < 12.35 else (1.0 - ease_out_cubic(norm_t(t, 12.35, 12.65)))
        # Chest unravel glow (visibly drawing thread from his own body!)
        tc.draw_ambient_glow(pose.chest, radius_world=58.0, col=GOLD_GLOW, alpha=0.28 * thread_a)
        tc.draw_spark(pose.chest, radius=4.2, core_col=(255, 248, 220), glow_col=GOLD_GLOW, alpha=0.88 * thread_a)

        # Delicate spool loop emerging from chest to left hand
        spool = quad_bezier(
            pose.chest,
            ((pose.chest[0] + pose.l_hand[0]) * 0.5, pose.chest[1] + 18.0 + math.sin(t * 5.0) * 6.0),
            pose.l_hand,
            steps=14,
        )
        tc.draw_thread(spool, GOLD_CORE, GOLD_GLOW, width=2.9, alpha=0.95 * thread_a, glow_mult=1.25)

        # Gold thread from left hand to right drawing hand
        mid_hands = catenary_points(pose.l_hand, pose.r_hand, sag=14.0, steps=14, tremble_amp=2.0, t=t, freq=12.0)
        tc.draw_thread(mid_hands, GOLD_CORE, GOLD_GLOW, width=2.8, alpha=0.92 * thread_a, glow_mult=1.20)

        # Floating golden stream connecting his right hand smoothly to the active drawing tip of the house!
        draw_stream = catenary_points(pose.r_hand, active_tip, sag=24.0, steps=28, tremble_amp=3.5, t=t, freq=10.0)
        tc.draw_thread(draw_stream, GOLD_CORE, GOLD_GLOW, width=2.7, alpha=0.90 * thread_a, glow_mult=1.25)

    # Phone resting on a low side surface on the left (EXACT SAME SILHOUETTE as Scene 1!)
    # Rings again twice, each time fainter, and the red thread grows fainter each time!
    phone_cx, phone_cy = 148.0, floor_y - 68.0
    tc.draw_thread([(102.0, floor_y - 12.0), (194.0, floor_y - 12.0)], WHITE_DIM, WHITE_GLOW, width=2.0, alpha=0.32, glow_mult=0.4)
    tc.draw_thread([(114.0, floor_y - 12.0), (114.0, floor_y)], WHITE_DIM, WHITE_GLOW, width=1.8, alpha=0.25, glow_mult=0.3)
    tc.draw_thread([(182.0, floor_y - 12.0), (182.0, floor_y)], WHITE_DIM, WHITE_GLOW, width=1.8, alpha=0.25, glow_mult=0.3)

    r2_s, r2_e = cues["ring2_start"], cues["ring2_end"]
    r3_s, r3_e = cues["ring3_start"], cues["ring3_end"]

    ring_strength = 0.0
    ring_vib = 0.0
    if r2_s <= t <= r2_e:
        env = math.sin(norm_t(t, r2_s, r2_e) * math.pi) ** 0.55
        ring_strength = 0.58 * env
        ring_vib = 1.6 * env
    elif r3_s <= t <= r3_e:
        env = math.sin(norm_t(t, r3_s, r3_e) * math.pi) ** 0.65
        ring_strength = 0.24 * env
        ring_vib = 0.7 * env

    phone_anchor = draw_phone(
        tc, phone_cx, phone_cy, scale=0.98, angle_rad=-0.06,
        state="red" if ring_strength > 0.04 else "off",
        intensity=ring_strength if ring_strength > 0.04 else 0.45,
        show_mum=(ring_strength > 0.07),
        ring_phase=(t * 0.62) % 1.0 if ring_strength > 0.04 else 0.0,
        vib_amp=ring_vib,
        t=t,
    )

    # Fainter & thinner red thread reaching from phone toward his chest on each ring!
    if ring_strength > 0.03:
        pts_red = catenary_points(phone_anchor, pose.chest, sag=52.0, steps=36, tremble_amp=4.2 * ring_strength, t=t, freq=16.0)
        tc.draw_thread(
            pts_red, RED_CORE, RED_GLOW,
            width=lerp(1.4, 2.7, ring_strength),
            alpha=ring_strength * 0.85,
            glow_mult=0.7 + 0.5 * ring_strength,
        )

    draw_son(tc, pose, alpha=1.0)


# =============================================================================
# SCENE 3 (13.0 - 20.0s): RUNS IN HAPPILY -> EMPTY WHITE CHAIR -> THREAD TURNS GOLD
# =============================================================================

def _draw_empty_white_chair(tc: ThreadCanvas, cx: float, floor_y: float, scale: float = 1.0, gold_halo: float = 0.0) -> Vec2:
    """Delicate luminous empty white thread chair facing left toward the son. Returns thread drape anchor."""
    seat_w = 104.0 * scale
    seat_y = floor_y - 122.0 * scale
    back_top_y = floor_y - 266.0 * scale

    x_front = cx - seat_w * 0.50
    x_back = cx + seat_w * 0.50
    x_top_back = x_back + 14.0 * scale  # gentle elegant tilt

    a = 0.96
    w = 3.2 * scale

    # Subtle warm gold glow bathing the empty chair as the thread turns gold
    if gold_halo > 0.02:
        tc.draw_ambient_glow((cx, seat_y - 30.0 * scale), radius_world=135.0 * scale, col=GOLD_GLOW, alpha=0.22 * gold_halo)
    else:
        tc.draw_ambient_glow((cx, seat_y - 25.0 * scale), radius_world=100.0 * scale, col=WHITE_GLOW, alpha=0.10)

    # Back leg + tall backrest post (continuous graceful thread)
    back_post = quad_bezier((x_back + 8.0 * scale, floor_y), (x_back, seat_y), (x_top_back, back_top_y), steps=18)
    tc.draw_thread(back_post, WHITE_CORE, WHITE_GLOW, width=w, alpha=a, glow_mult=1.08)

    # Subtle 3/4 depth second back post & far legs (gives unmistakable classic empty chair silhouette!)
    dx3 = 26.0 * scale
    dy3 = -10.0 * scale
    back_post2 = quad_bezier((x_back + 8.0 * scale + dx3, floor_y + dy3 * 0.4), (x_back + dx3, seat_y + dy3), (x_top_back + dx3, back_top_y + dy3), steps=16)
    tc.draw_thread(back_post2, WHITE_CORE, WHITE_GLOW, width=w * 0.80, alpha=a * 0.72, glow_mult=0.88)

    # Top rail + 2 horizontal backrest slats
    for frac in (0.0, 0.34, 0.66):
        pL = lerp2((x_top_back, back_top_y), (x_back, seat_y), frac)
        pR = lerp2((x_top_back + dx3, back_top_y + dy3), (x_back + dx3, seat_y + dy3), frac)
        tc.draw_thread([pL, pR], WHITE_CORE, WHITE_GLOW, width=w * (0.95 if frac == 0.0 else 0.76), alpha=a * 0.90, glow_mult=0.95)

    # Seat frame (parallelogram in clean 2D 3/4 view — unmistakably EMPTY!)
    s_fl = (x_front, seat_y)
    s_fr = (x_front + dx3, seat_y + dy3)
    s_br = (x_back + dx3, seat_y + dy3)
    s_bl = (x_back, seat_y)
    tc.draw_thread([s_fl, s_fr, s_br, s_bl, s_fl], WHITE_CORE, WHITE_GLOW, width=w * 0.95, alpha=a, glow_mult=1.02)

    # Front legs + subtle lower stretcher
    tc.draw_thread([s_fl, (x_front - 4.0 * scale, floor_y)], WHITE_CORE, WHITE_GLOW, width=w * 0.95, alpha=a, glow_mult=1.0)
    tc.draw_thread([s_fr, (x_front - 4.0 * scale + dx3, floor_y + dy3 * 0.4)], WHITE_CORE, WHITE_GLOW, width=w * 0.78, alpha=a * 0.72, glow_mult=0.85)
    tc.draw_thread([(x_front - 2.0 * scale, floor_y - 46.0 * scale), (x_back + 4.0 * scale, floor_y - 46.0 * scale)], WHITE_CORE, WHITE_GLOW, width=w * 0.70, alpha=a * 0.65, glow_mult=0.75)

    # Anchor point where the loose red thread rests draped on the empty chair seat
    return (x_front + 22.0 * scale, seat_y - 2.0 * scale)


def _pose_son_running(x: float, floor_y: float, cycle_rad: float, scale: float, speed_u: float, thinness: float) -> SonPose:
    """Joyful energetic 2-bone IK run with ZERO foot sliding (phase driven by world x displacement)."""
    stride_half = 58.0 * scale * speed_u
    lift_h = 34.0 * scale * speed_u

    def _foot(ph: float) -> Vec2:
        ph = ph % (2.0 * math.pi)
        if ph < math.pi:
            # Stance: planted cleanly on floor moving backward relative to body (zero slip!)
            u = ph / math.pi
            return (x + lerp(stride_half, -stride_half, u), floor_y)
        else:
            # Swing: joyful arc lifting forward
            u = (ph - math.pi) / math.pi
            return (x + lerp(-stride_half, stride_half, u), floor_y - math.sin(u * math.pi) * lift_h)

    l_foot = _foot(cycle_rad)
    r_foot = _foot(cycle_rad + math.pi)

    bounce = abs(math.sin(cycle_rad)) * 12.0 * scale * speed_u
    pelvis = (x, floor_y - 144.0 * scale - bounce)

    # Counter-phase swinging arms; right hand holds the phone forward eagerly!
    arm_sw = math.cos(cycle_rad) * 44.0 * scale * speed_u
    l_hand = (x - arm_sw - 12.0 * scale, pelvis[1] - 42.0 * scale + abs(arm_sw) * 0.2)
    r_hand = (x + 56.0 * scale + arm_sw * 0.35, pelvis[1] - 58.0 * scale - bounce * 0.3)

    return build_son_pose(
        pelvis=pelvis,
        torso_angle=0.22 * speed_u,
        head_tilt=-0.06 * speed_u,  # Looking ahead happily!
        l_foot_t=l_foot,
        r_foot_t=r_foot,
        l_hand_t=l_hand,
        r_hand_t=r_hand,
        facing=1,
        scale=scale,
        shoulder_drop=0.0,
        spine_slouch=0.0,
        elbow_back=True,
        knee_fwd=True,
        thinness=thinness,
    )


def render_scene_3(tc: ThreadCanvas, t: float, timing: dict) -> None:
    cues = timing["cues"]
    stop_t = cues["footsteps_stop"]          # ~14.55s
    drop_t = cues["shoulders_drop"]          # ~15.00s
    gold_s = cues["thread_gold_start"]       # ~16.62s
    gold_e = cues["thread_gold_end"]         # ~19.65s

    # STILL CAMERA — locked dead steady for maximum emotional weight!
    tc.cam = Camera(cx=WIDTH * 0.5, cy=HEIGHT * 0.5, zoom=1.0)

    gold_u = smootherstep(norm_t(t, gold_s, gold_e))
    _draw_dust_motes(tc, t, seed_offset=3, tint="gold" if gold_u > 0.4 else "white")

    # 1. Far background: the golden house stands far behind, SMALL and DIM!
    dist_y = 1125.0
    _draw_floor_line(tc, dist_y, 70.0, 540.0, alpha=0.14)
    draw_golden_house(tc, cx=245.0, floor_y=dist_y, scale=0.32, progress=1.0, alpha=0.40, dim_distant=True, t=t)

    # 2. Foreground ground plane (balanced cleanly in the 9:16 visual center)
    floor_y = 1485.0
    _draw_floor_line(tc, floor_y, 70.0, 1010.0, alpha=0.32)

    # 3. Empty white chair on right foreground
    chair_anchor = _draw_empty_white_chair(tc, cx=765.0, floor_y=floor_y, scale=1.22, gold_halo=gold_u)

    # 4. Son runs in happily (13.00 -> 14.55s), stops abruptly beside chair, then shoulders drop!
    scale = 1.22
    son_stop_x = 445.0
    son_thin = 0.56  # Carrying the subtle slenderness from pouring himself into the house

    if t < stop_t + 0.14:
        run_u = ease_out_cubic(norm_t(t, 13.0, stop_t))
        x_now = lerp(-85.0, son_stop_x, run_u)
        speed_u = clamp(1.0 - norm_t(t, stop_t - 0.34, stop_t + 0.04))
        dist_traveled = x_now - (-85.0)
        cycle_rad = dist_traveled * (math.pi / (126.0 * scale))
        p_run = _pose_son_running(x_now, floor_y, cycle_rad, scale, max(0.08, speed_u), son_thin)

        # Arrived upright, hopeful, tall straight standing legs, relaxed left arm hanging gently down
        p_arrived = build_son_pose(
            pelvis=(son_stop_x, floor_y - 150.5 * scale),
            torso_angle=0.03,
            head_tilt=-0.03,
            l_foot_t=(son_stop_x - 20.0 * scale, floor_y),
            r_foot_t=(son_stop_x + 24.0 * scale, floor_y),
            l_hand_t=(son_stop_x - 22.0 * scale, floor_y - 135.0 * scale),
            r_hand_t=(son_stop_x + 68.0 * scale, floor_y - 210.0 * scale),
            facing=1,
            scale=scale,
            shoulder_drop=0.0,
            spine_slouch=0.0,
            elbow_hang=True,
            thinness=son_thin,
        )
        blend_stop = smoothstep(norm_t(t, stop_t - 0.16, stop_t + 0.12))
        pose = blend_son_poses(p_run, p_arrived, blend_stop)
    else:
        # Standing beside the empty white chair -> HIS SHOULDERS DROP!
        drop_u = smootherstep(norm_t(t, drop_t, drop_t + 1.45))
        breath = math.sin((t - stop_t) * 1.25) * 2.2

        p_arrived = build_son_pose(
            pelvis=(son_stop_x, floor_y - 150.5 * scale),
            torso_angle=0.03,
            head_tilt=-0.03,
            l_foot_t=(son_stop_x - 20.0 * scale, floor_y),
            r_foot_t=(son_stop_x + 24.0 * scale, floor_y),
            l_hand_t=(son_stop_x - 22.0 * scale, floor_y - 135.0 * scale),
            r_hand_t=(son_stop_x + 68.0 * scale, floor_y - 210.0 * scale),
            facing=1,
            scale=scale,
            shoulder_drop=0.0,
            spine_slouch=0.0,
            elbow_hang=True,
            thinness=son_thin,
            gold_tint=0.0,
        )
        p_dropped = build_son_pose(
            pelvis=(son_stop_x, floor_y - 148.5 * scale + breath * 0.3),
            torso_angle=0.14,          # Quiet forward heaviness
            head_tilt=0.46,            # Hollow head bowed deeply toward empty chair & phone
            l_foot_t=(son_stop_x - 18.0 * scale, floor_y),
            r_foot_t=(son_stop_x + 22.0 * scale, floor_y),
            l_hand_t=(son_stop_x - 12.0 * scale, floor_y - 120.0 * scale + breath),  # Relaxed arm hanging softly down
            r_hand_t=(son_stop_x + 58.0 * scale, floor_y - 146.0 * scale + breath),  # Phone hand lowered gently
            facing=1,
            scale=scale,
            shoulder_drop=1.0,         # UNMISTAKABLE shoulder drop!
            spine_slouch=0.58,
            elbow_hang=True,
            thinness=son_thin,
            gold_tint=gold_u * 0.55,
        )
        pose = blend_son_poses(p_arrived, p_dropped, drop_u)

    # 5. The Phone in his hand (EXACT SAME silhouette as Scenes 1 & 2!)
    phone_gold = clamp((gold_u - 0.62) / 0.38)
    phone_cx = pose.r_hand[0] + 20.0
    phone_cy = pose.r_hand[1] - 6.0
    phone_angle = lerp(0.14, 0.30, smoothstep(norm_t(t, drop_t, drop_t + 1.45)))

    phone_anchor = draw_phone(
        tc, phone_cx, phone_cy, scale=0.72, angle_rad=phone_angle,
        state="red_to_gold", intensity=0.88 + 0.12 * phone_gold,
        show_mum=False, ring_phase=0.0, gold_blend=phone_gold, vib_amp=0.0, t=t,
    )

    # 6. Loose red thread running from the empty white chair -> phone in his hand -> SLOWLY TURNS GOLD!
    thread_vis = smoothstep(norm_t(t, 13.35, 14.30))
    if thread_vis > 0.01:
        sway = math.sin(t * 1.4) * 2.0
        sag = lerp(46.0, 108.0, smoothstep(norm_t(t, 13.5, drop_t + 1.45))) + sway
        thread_pts = catenary_points(chair_anchor, phone_anchor, sag=sag, steps=52, tremble_amp=0.0, t=t)

        # Wave travels slowly from the empty chair (u=0.0) -> phone in his hand (u=1.0)
        wave_pos = lerp(-0.18, 1.22, gold_u)
        tc.draw_gradient_thread(
            thread_pts,
            core_a=RED_CORE, glow_a=RED_GLOW,
            core_b=GOLD_CORE, glow_b=GOLD_GLOW,
            wave_pos=wave_pos, wave_soft=0.22,
            width=3.3, alpha=0.95 * thread_vis, glow_mult=1.18,
        )
        # Tiny gentle knot/drape resting on the empty chair seat
        knot_c = lerp_col(RED_CORE, GOLD_CORE, clamp(gold_u * 2.2))
        knot_g = lerp_col(RED_GLOW, GOLD_GLOW, clamp(gold_u * 2.2))
        tc.draw_spark(chair_anchor, radius=3.5, core_col=knot_c, glow_col=knot_g, alpha=0.82 * thread_vis)

    draw_son(tc, pose, alpha=1.0)


# =============================================================================
# MASTER FRAME DISPATCHER + UPPER-THIRD WARM WHITE SERIF CAPTIONS
# =============================================================================

def draw_active_caption(tc: ThreadCanvas, t: float, timing: dict) -> None:
    for cap in timing["captions"]:
        s0, s1 = float(cap["start"]), float(cap["end"])
        if s0 <= t <= s1:
            fade_in = 0.32
            fade_out = 0.28
            if t < s0 + fade_in:
                u = ease_out_cubic(norm_t(t, s0, s0 + fade_in))
                alpha, slide = u, (1.0 - u) * 12.0
            elif s1 < 19.90 and t > s1 - fade_out:
                u = ease_in_out_sine(norm_t(t, s1 - fade_out, s1))
                alpha, slide = 1.0 - u, -u * 6.0
            else:
                alpha, slide = 1.0, 0.0
            tc.draw_caption(cap["text"], alpha=alpha, slide_px=slide)
            break
