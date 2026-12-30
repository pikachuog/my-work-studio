"""Consistent glowing-thread stickman character ('The Son') & iconic phone for 'Seen'.

Design lock:
- Round hollow head (pure glowing white circle, NO face, NO eyes/mouth)
- Expressive curved spine + clavicle shoulder bar so posture & shoulder drop read cleanly
- 2-bone IK limbs with zero foot sliding during Scene 3 joyful run
- Physically thins as he pulls gold thread from his body in Scene 2
- Identical rounded-rectangle phone silhouette across all 3 scenes
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import List, Tuple

from config import WHITE_CORE, WHITE_GLOW, RED_CORE, RED_GLOW, GOLD_CORE, GOLD_GLOW
from easing import Vec2, RGB, clamp, lerp, lerp2, lerp_col, quad_bezier, solve_ik_prefer_dir
from thread_renderer import ThreadCanvas


@dataclass
class SonPose:
    pelvis: Vec2
    chest: Vec2
    neck: Vec2
    head: Vec2
    l_shoulder: Vec2
    r_shoulder: Vec2
    l_elbow: Vec2
    r_elbow: Vec2
    l_hand: Vec2
    r_hand: Vec2
    l_hip: Vec2
    r_hip: Vec2
    l_knee: Vec2
    r_knee: Vec2
    l_foot: Vec2
    r_foot: Vec2
    facing: int = 1
    scale: float = 1.0
    shoulder_drop: float = 0.0   # 0 = upright/alert, 1 = visibly dropped shoulders
    thinness: float = 0.0        # 0 = full thread, 1 = noticeably thinner after weaving house
    gold_tint: float = 0.0       # subtle warm gold reflection on chest/hands


def build_son_pose(
    pelvis: Vec2,
    torso_angle: float,
    head_tilt: float,
    l_foot_t: Vec2,
    r_foot_t: Vec2,
    l_hand_t: Vec2,
    r_hand_t: Vec2,
    facing: int = 1,
    scale: float = 1.0,
    shoulder_drop: float = 0.0,
    spine_slouch: float = 0.0,
    elbow_back: bool = True,
    elbow_hang: bool = False,
    knee_fwd: bool = True,
    thinness: float = 0.0,
    gold_tint: float = 0.0,
) -> SonPose:
    f = float(facing)
    ta = torso_angle * f
    t_len = 114.0 * scale
    n_len = 14.0 * scale
    hr = 31.0 * scale

    # Spine midpoint curves gently forward when hunched or slumping
    mid_raw = (
        pelvis[0] + math.sin(ta) * t_len * 0.54,
        pelvis[1] - math.cos(ta) * t_len * 0.54,
    )
    chest = (
        mid_raw[0] - math.cos(ta) * spine_slouch * 12.0 * scale * f,
        mid_raw[1] - math.sin(ta) * spine_slouch * 6.0 * scale + shoulder_drop * 6.0 * scale,
    )

    neck = (
        pelvis[0] + math.sin(ta) * t_len,
        pelvis[1] - math.cos(ta) * t_len + shoulder_drop * 8.0 * scale,
    )

    ha = (torso_angle + head_tilt) * f
    head = (
        neck[0] + math.sin(ha) * (n_len + hr * 0.96),
        neck[1] - math.cos(ha) * (n_len + hr * 0.96),
    )

    # Distinct shoulder clavicle offset so "His shoulders drop" is unmistakable!
    sh_y_drop = (7.0 + shoulder_drop * 22.0) * scale
    sh_span = (16.0 - shoulder_drop * 3.0) * scale
    l_sh = (neck[0] - sh_span * f, neck[1] + sh_y_drop)
    r_sh = (neck[0] + sh_span * f, neck[1] + sh_y_drop)

    l_hip = (pelvis[0] - 5.0 * scale * f, pelvis[1])
    r_hip = (pelvis[0] + 5.0 * scale * f, pelvis[1])

    k_dx = f if knee_fwd else -f
    if elbow_hang:
        # Relaxed arms hanging softly downward (no hands-on-hip triangles!)
        le_dx, le_dy = -0.15 * f, 1.0
        re_dx, re_dy = -0.25 * f, 1.0
    else:
        le_dx = -f if elbow_back else f
        re_dx = -f if elbow_back else f
        le_dy = 0.85
        re_dy = 0.85

    l_knee, l_foot = solve_ik_prefer_dir(l_hip, l_foot_t, 76.0 * scale, 76.0 * scale, prefer_dx=k_dx, prefer_dy=-0.12)
    r_knee, r_foot = solve_ik_prefer_dir(r_hip, r_foot_t, 76.0 * scale, 76.0 * scale, prefer_dx=k_dx, prefer_dy=-0.12)
    l_elbow, l_hand = solve_ik_prefer_dir(l_sh, l_hand_t, 56.0 * scale, 52.0 * scale, prefer_dx=le_dx, prefer_dy=le_dy)
    r_elbow, r_hand = solve_ik_prefer_dir(r_sh, r_hand_t, 56.0 * scale, 52.0 * scale, prefer_dx=re_dx, prefer_dy=re_dy)

    return SonPose(
        pelvis=pelvis,
        chest=chest,
        neck=neck,
        head=head,
        l_shoulder=l_sh,
        r_shoulder=r_sh,
        l_elbow=l_elbow,
        r_elbow=r_elbow,
        l_hand=l_hand,
        r_hand=r_hand,
        l_hip=l_hip,
        r_hip=r_hip,
        l_knee=l_knee,
        r_knee=r_knee,
        l_foot=l_foot,
        r_foot=r_foot,
        facing=facing,
        scale=scale,
        shoulder_drop=shoulder_drop,
        thinness=thinness,
        gold_tint=gold_tint,
    )


def blend_son_poses(a: SonPose, b: SonPose, w: float) -> SonPose:
    w = clamp(w)
    return SonPose(
        pelvis=lerp2(a.pelvis, b.pelvis, w),
        chest=lerp2(a.chest, b.chest, w),
        neck=lerp2(a.neck, b.neck, w),
        head=lerp2(a.head, b.head, w),
        l_shoulder=lerp2(a.l_shoulder, b.l_shoulder, w),
        r_shoulder=lerp2(a.r_shoulder, b.r_shoulder, w),
        l_elbow=lerp2(a.l_elbow, b.l_elbow, w),
        r_elbow=lerp2(a.r_elbow, b.r_elbow, w),
        l_hand=lerp2(a.l_hand, b.l_hand, w),
        r_hand=lerp2(a.r_hand, b.r_hand, w),
        l_hip=lerp2(a.l_hip, b.l_hip, w),
        r_hip=lerp2(a.r_hip, b.r_hip, w),
        l_knee=lerp2(a.l_knee, b.l_knee, w),
        r_knee=lerp2(a.r_knee, b.r_knee, w),
        l_foot=lerp2(a.l_foot, b.l_foot, w),
        r_foot=lerp2(a.r_foot, b.r_foot, w),
        facing=b.facing if w > 0.5 else a.facing,
        scale=lerp(a.scale, b.scale, w),
        shoulder_drop=lerp(a.shoulder_drop, b.shoulder_drop, w),
        thinness=lerp(a.thinness, b.thinness, w),
        gold_tint=lerp(a.gold_tint, b.gold_tint, w),
    )


def draw_son(tc: ThreadCanvas, p: SonPose, alpha: float = 1.0) -> None:
    """Render The Son as continuous, smooth thin glowing white threads with a round hollow head."""
    if alpha <= 0.01:
        return

    # Thinness visibly attenuates stroke width & glow as he pulls gold thread from himself in Scene 2
    thin_w = lerp(1.08, 0.46, clamp(p.thinness))
    thin_a = lerp(1.0, 0.64, clamp(p.thinness)) * alpha
    base_w = 3.6 * p.scale * thin_w

    core_col = lerp_col(WHITE_CORE, GOLD_CORE, p.gold_tint * 0.22)
    glow_col = lerp_col(WHITE_GLOW, GOLD_GLOW, p.gold_tint * 0.30)

    # Back leg & back arm slightly dimmer for clean 2D depth readability
    back_a = thin_a * 0.72
    front_a = thin_a

    # 1. Back leg (left)
    l_leg = quad_bezier(p.l_hip, p.l_knee, p.l_foot, steps=16)
    tc.draw_thread([p.l_hip, p.l_knee], core_col, glow_col, width=base_w * 0.92, alpha=back_a, glow_mult=0.85)
    tc.draw_thread([p.l_knee, p.l_foot], core_col, glow_col, width=base_w * 0.88, alpha=back_a, glow_mult=0.85)

    # 2. Back arm (left)
    tc.draw_thread([p.l_shoulder, p.l_elbow], core_col, glow_col, width=base_w * 0.86, alpha=back_a, glow_mult=0.85)
    tc.draw_thread([p.l_elbow, p.l_hand], core_col, glow_col, width=base_w * 0.82, alpha=back_a, glow_mult=0.85)

    # 3. Curved glowing thread spine (pelvis -> chest -> neck)
    spine = quad_bezier(p.pelvis, p.chest, p.neck, steps=18)
    tc.draw_thread(spine, core_col, glow_col, width=base_w * 1.06, alpha=front_a, glow_mult=1.05)

    # 4. Expressive clavicle/shoulder thread curve (makes shoulder drop super clear!)
    sh_mid = (
        (p.l_shoulder[0] + p.r_shoulder[0]) * 0.5,
        p.neck[1] + (3.0 + p.shoulder_drop * 11.0) * p.scale,
    )
    clavicle = quad_bezier(p.l_shoulder, sh_mid, p.r_shoulder, steps=12)
    tc.draw_thread(clavicle, core_col, glow_col, width=base_w * 0.92, alpha=front_a * 0.95, glow_mult=0.95)

    # 5. Front leg (right)
    tc.draw_thread([p.r_hip, p.r_knee], core_col, glow_col, width=base_w * 0.96, alpha=front_a, glow_mult=0.98)
    tc.draw_thread([p.r_knee, p.r_foot], core_col, glow_col, width=base_w * 0.92, alpha=front_a, glow_mult=0.98)

    # 6. Front arm (right)
    tc.draw_thread([p.r_shoulder, p.r_elbow], core_col, glow_col, width=base_w * 0.92, alpha=front_a, glow_mult=0.98)
    tc.draw_thread([p.r_elbow, p.r_hand], core_col, glow_col, width=base_w * 0.88, alpha=front_a, glow_mult=0.98)

    # 7. Round hollow head — pure thin luminous ring, NO face!
    hr = 31.0 * p.scale
    tc.draw_circle_thread(p.head, hr, core_col, glow_col, width=base_w * 1.02, alpha=front_a, glow_mult=1.08, segments=48)


def draw_phone(
    tc: ThreadCanvas,
    cx: float,
    cy: float,
    scale: float = 1.0,
    angle_rad: float = 0.0,
    state: str = "red",        # "red" | "off" | "gold" | "red_to_gold"
    intensity: float = 1.0,
    show_mum: bool = True,
    ring_phase: float = 0.0,
    gold_blend: float = 0.0,
    vib_amp: float = 0.0,
    t: float = 0.0,
) -> Vec2:
    """Draw the exact same rounded-rectangle phone in every scene. Returns the top-left/center thread anchor."""
    # Exact identical proportions across all 3 scenes: 64 x 114 (clean breathing room for "Mum")
    w = 64.0 * scale
    h = 114.0 * scale
    r = 12.0 * scale

    # Subtle realistic buzz vibration offset when ringing
    vx = math.sin(t * 78.0) * vib_amp * scale if vib_amp > 0.01 else 0.0
    vy = math.cos(t * 63.0) * vib_amp * 0.55 * scale if vib_amp > 0.01 else 0.0
    px, py = cx + vx, cy + vy

    if state == "off":
        c_core = (110, 128, 162)
        c_glow = (70, 92, 130)
        glow_m = 0.35
        a = 0.58 * max(0.35, intensity)
    elif state == "red":
        c_core = lerp_col((140, 145, 165), RED_CORE, clamp(intensity))
        c_glow = RED_GLOW
        glow_m = 0.5 + 0.95 * intensity
        a = 0.45 + 0.55 * intensity
    elif state == "gold":
        c_core = GOLD_CORE
        c_glow = GOLD_GLOW
        glow_m = 1.05 * intensity
        a = 0.85 * intensity
    else:  # "red_to_gold" (Scene 3 transformation!)
        c_core = lerp_col(RED_CORE, GOLD_CORE, clamp(gold_blend))
        c_glow = lerp_col(RED_GLOW, GOLD_GLOW, clamp(gold_blend))
        glow_m = lerp(0.85, 1.25, clamp(gold_blend)) * intensity
        a = 0.92 * intensity

    # Soft screen aura pool behind phone
    if state != "off" and intensity > 0.08:
        tc.draw_ambient_glow((px, py), radius_world=h * 0.85, col=c_glow, alpha=0.22 * intensity)

    # Outer phone body silhouette
    tc.draw_rounded_rect_thread(px, py, w, h, r, angle_rad, c_core, c_glow, width=2.7 * scale, alpha=a, glow_mult=glow_m)

    # Inner tiny earpiece dash (top) & home bar (bottom) — keeps silhouette unmistakably identical in every scene!
    ca, sa = math.cos(angle_rad), math.sin(angle_rad)

    def _rot(lx: float, ly: float) -> Vec2:
        return (px + lx * ca - ly * sa, py + lx * sa + ly * ca)

    tc.draw_thread(
        [_rot(-w * 0.16, -h * 0.39), _rot(w * 0.16, -h * 0.39)],
        c_core, c_glow, width=1.8 * scale, alpha=a * 0.72, glow_mult=0.6,
    )
    tc.draw_thread(
        [_rot(-w * 0.22, h * 0.40), _rot(w * 0.22, h * 0.40)],
        c_core, c_glow, width=1.8 * scale, alpha=a * 0.72, glow_mult=0.6,
    )

    # Glowing "Mum" label on the phone screen (crisp, clearly readable!)
    if show_mum and intensity > 0.08:
        tc.draw_world_text(
            _rot(0.0, -h * 0.05),
            "Mum",
            font_size_world=19.5 * scale,
            core_col=(255, 220, 222) if state == "red" else c_core,
            glow_col=c_glow,
            alpha=clamp(intensity * 1.05),
            use_serif=True,
        )
        # Tiny glowing call pulse dot beneath "Mum"
        pulse = 0.65 + 0.35 * math.sin(t * 7.5)
        tc.draw_circle_thread(
            _rot(0.0, h * 0.19), 5.2 * scale,
            RED_CORE, RED_GLOW, width=1.9 * scale, alpha=intensity * pulse * 0.90, glow_mult=1.1, segments=18,
        )

    # Subtle expanding red signal ring arcs around the phone while ringing
    if state == "red" and ring_phase > 0.0 and intensity > 0.08:
        for k in range(2):
            u = (ring_phase + k * 0.5) % 1.0
            rad_x = w * 0.68 + u * 52.0 * scale
            rad_y = h * 0.58 + u * 52.0 * scale
            ra = (1.0 - u) * (1.0 - u) * 0.55 * intensity
            if ra > 0.02:
                # Two symmetric curved signal arcs on left & right of phone
                for side in (-1.0, 1.0):
                    arc_pts = []
                    for j in range(13):
                        ang = lerp(-0.55, 0.55, j / 12.0) + (0.0 if side > 0 else math.pi)
                        lx = math.cos(ang) * rad_x
                        ly = math.sin(ang) * rad_y
                        arc_pts.append(_rot(lx, ly))
                    tc.draw_thread(arc_pts, RED_CORE, RED_GLOW, width=2.0 * scale, alpha=ra, glow_mult=1.0, wide_mult=0.6)

    # Anchor point where connecting thread attaches to the phone
    return _rot(0.0, -h * 0.12)
