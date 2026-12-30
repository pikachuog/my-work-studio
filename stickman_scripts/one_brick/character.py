"""Flat black stickman with round head and animated orange scarf for 'One Brick'.

Design lock from PDF:
- Flat black stickman (`#0A0C11`) with round solid head (no face)
- Subtle directional rim light (cool blue / warm gold / firework tint) so the
  flat black silhouette always pops crisply against the dark navy 3D room walls
- Vibrant orange scarf (`#F27622`) wrapped cleanly around the neck with two
  expressive animated scarf tails reacting to posture, wind, and dust-blow!
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Tuple

from PIL import Image, ImageDraw

from config import (
    STICK_BLACK,
    STICK_RIM_BLUE,
    STICK_RIM_GOLD,
    SCARF_ORANGE,
    SCARF_HI,
    SCARF_SH,
)
from easing import Vec2, RGB, clamp, lerp, lerp2, lerp_col, quad_bezier, solve_ik_prefer_dir


@dataclass
class StickPose:
    pelvis: Vec2
    chest: Vec2
    neck: Vec2
    head: Vec2
    l_sh: Vec2
    r_sh: Vec2
    l_el: Vec2
    r_el: Vec2
    l_hand: Vec2
    r_hand: Vec2
    l_knee: Vec2
    r_knee: Vec2
    l_foot: Vec2
    r_foot: Vec2
    facing: int = 1
    scale: float = 1.0
    scarf_sway: float = 0.0
    scarf_lift: float = 0.0
    rim_col: RGB = STICK_RIM_BLUE
    rim_strength: float = 0.55
    rim_dir: Tuple[float, float] = (0.0, -1.0)  # where light comes from (top vs bottom brick!)


def build_pose(
    pelvis: Vec2,
    torso_angle: float,
    head_tilt: float,
    l_foot_t: Vec2,
    r_foot_t: Vec2,
    l_hand_t: Vec2,
    r_hand_t: Vec2,
    facing: int = 1,
    scale: float = 1.0,
    slouch: float = 0.0,
    elbow_dir: Tuple[float, float] = (-0.6, 0.8),
    knee_dir: Tuple[float, float] = (1.0, -0.1),
    scarf_sway: float = 0.0,
    scarf_lift: float = 0.0,
    front_view: bool = False,
) -> StickPose:
    f = float(facing)
    ta = torso_angle * f
    t_len = 108.0 * scale
    n_len = 14.0 * scale
    hr = 34.0 * scale

    mid = (pelvis[0] + math.sin(ta) * t_len * 0.52, pelvis[1] - math.cos(ta) * t_len * 0.52)
    chest = (mid[0] - math.cos(ta) * slouch * 15.0 * scale * f, mid[1] - math.sin(ta) * slouch * 7.0 * scale)
    neck = (pelvis[0] + math.sin(ta) * t_len, pelvis[1] - math.cos(ta) * t_len)
    ha = (torso_angle + head_tilt) * f
    head = (neck[0] + math.sin(ha) * (n_len + hr * 0.88), neck[1] - math.cos(ha) * (n_len + hr * 0.88))

    if front_view:
        l_sh = (neck[0] - 24.0 * scale, neck[1] + 8.0 * scale)
        r_sh = (neck[0] + 24.0 * scale, neck[1] + 8.0 * scale)
        l_hip = (pelvis[0] - 13.0 * scale, pelvis[1])
        r_hip = (pelvis[0] + 13.0 * scale, pelvis[1])
        lk, lf = solve_ik_prefer_dir(l_hip, l_foot_t, 74.0 * scale, 74.0 * scale, prefer_dx=-0.25, prefer_dy=0.2)
        rk, rf = solve_ik_prefer_dir(r_hip, r_foot_t, 74.0 * scale, 74.0 * scale, prefer_dx=0.25, prefer_dy=0.2)
        le, lh = solve_ik_prefer_dir(l_sh, l_hand_t, 56.0 * scale, 52.0 * scale, prefer_dx=-0.75, prefer_dy=0.65)
        re, rh = solve_ik_prefer_dir(r_sh, r_hand_t, 56.0 * scale, 52.0 * scale, prefer_dx=0.75, prefer_dy=0.65)
    else:
        l_sh = (neck[0] - 10.0 * scale * f, neck[1] + 9.0 * scale)
        r_sh = (neck[0] + 10.0 * scale * f, neck[1] + 9.0 * scale)
        l_hip = (pelvis[0] - 5.0 * scale * f, pelvis[1])
        r_hip = (pelvis[0] + 5.0 * scale * f, pelvis[1])
        lk, lf = solve_ik_prefer_dir(l_hip, l_foot_t, 74.0 * scale, 74.0 * scale, prefer_dx=knee_dir[0] * f, prefer_dy=knee_dir[1])
        rk, rf = solve_ik_prefer_dir(r_hip, r_foot_t, 74.0 * scale, 74.0 * scale, prefer_dx=knee_dir[0] * f, prefer_dy=knee_dir[1])
        le, lh = solve_ik_prefer_dir(l_sh, l_hand_t, 56.0 * scale, 52.0 * scale, prefer_dx=elbow_dir[0] * f, prefer_dy=elbow_dir[1])
        re, rh = solve_ik_prefer_dir(r_sh, r_hand_t, 56.0 * scale, 52.0 * scale, prefer_dx=elbow_dir[0] * f, prefer_dy=elbow_dir[1])

    return StickPose(
        pelvis=pelvis, chest=chest, neck=neck, head=head,
        l_sh=l_sh, r_sh=r_sh, l_el=le, r_el=re, l_hand=lh, r_hand=rh,
        l_knee=lk, r_knee=rk, l_foot=lf, r_foot=rf,
        facing=facing, scale=scale, scarf_sway=scarf_sway, scarf_lift=scarf_lift,
    )


def blend_poses(a: StickPose, b: StickPose, w: float) -> StickPose:
    w = clamp(w)
    return StickPose(
        pelvis=lerp2(a.pelvis, b.pelvis, w),
        chest=lerp2(a.chest, b.chest, w),
        neck=lerp2(a.neck, b.neck, w),
        head=lerp2(a.head, b.head, w),
        l_sh=lerp2(a.l_sh, b.l_sh, w),
        r_sh=lerp2(a.r_sh, b.r_sh, w),
        l_el=lerp2(a.l_el, b.l_el, w),
        r_el=lerp2(a.r_el, b.r_el, w),
        l_hand=lerp2(a.l_hand, b.l_hand, w),
        r_hand=lerp2(a.r_hand, b.r_hand, w),
        l_knee=lerp2(a.l_knee, b.l_knee, w),
        r_knee=lerp2(a.r_knee, b.r_knee, w),
        l_foot=lerp2(a.l_foot, b.l_foot, w),
        r_foot=lerp2(a.r_foot, b.r_foot, w),
        facing=b.facing if w > 0.5 else a.facing,
        scale=lerp(a.scale, b.scale, w),
        scarf_sway=lerp(a.scarf_sway, b.scarf_sway, w),
        scarf_lift=lerp(a.scarf_lift, b.scarf_lift, w),
        rim_col=lerp_col(a.rim_col, b.rim_col, w),
        rim_strength=lerp(a.rim_strength, b.rim_strength, w),
        rim_dir=(lerp(a.rim_dir[0], b.rim_dir[0], w), lerp(a.rim_dir[1], b.rim_dir[1], w)),
    )


def _draw_capsule(draw: ImageDraw.ImageDraw, p0: Vec2, p1: Vec2, width: float, col: Tuple[int, ...]) -> None:
    w = max(2, int(round(width)))
    draw.line([p0, p1], fill=col, width=w)
    r = width * 0.48
    draw.ellipse([p0[0] - r, p0[1] - r, p0[0] + r, p0[1] + r], fill=col)
    draw.ellipse([p1[0] - r, p1[1] - r, p1[0] + r, p1[1] + r], fill=col)


def draw_stickman(canvas: Image.Image, p: StickPose, t: float = 0.0) -> None:
    """Draw the flat black stickman with subtle directional rim highlight and vibrant orange scarf."""
    d = ImageDraw.Draw(canvas, "RGBA")
    s = p.scale
    w_torso = 14.5 * s
    w_limb = 10.5 * s
    hr = 34.0 * s

    # Soft ground contact shadow directly beneath feet
    fx = (p.l_foot[0] + p.r_foot[0]) * 0.5
    fy = max(p.l_foot[1], p.r_foot[1])
    d.ellipse([fx - 56 * s, fy - 11 * s, fx + 56 * s, fy + 13 * s], fill=(4, 6, 12, 130))

    # Rim highlight pass (offset subtly toward light source so matte black pops cleanly on dark navy!)
    rx = p.rim_dir[0] * 3.0 * s
    ry = p.rim_dir[1] * 3.0 * s
    rim_a = int(clamp(p.rim_strength) * 185)
    rim_rgba = (*p.rim_col, rim_a)
    spine = quad_bezier(p.pelvis, p.chest, p.neck, steps=10)

    def _draw_body_pass(ox: float, oy: float, col: Tuple[int, ...], extra_w: float = 0.0) -> None:
        def _sh(pt: Vec2) -> Vec2:
            return (pt[0] + ox, pt[1] + oy)

        # Legs
        _draw_capsule(d, _sh(p.pelvis), _sh(p.l_knee), w_limb + extra_w, col)
        _draw_capsule(d, _sh(p.l_knee), _sh(p.l_foot), w_limb * 0.92 + extra_w, col)
        _draw_capsule(d, _sh(p.pelvis), _sh(p.r_knee), w_limb + extra_w, col)
        _draw_capsule(d, _sh(p.r_knee), _sh(p.r_foot), w_limb * 0.92 + extra_w, col)

        # Arms
        _draw_capsule(d, _sh(p.l_sh), _sh(p.l_el), w_limb * 0.90 + extra_w, col)
        _draw_capsule(d, _sh(p.l_el), _sh(p.l_hand), w_limb * 0.84 + extra_w, col)
        _draw_capsule(d, _sh(p.r_sh), _sh(p.r_el), w_limb * 0.90 + extra_w, col)
        _draw_capsule(d, _sh(p.r_el), _sh(p.r_hand), w_limb * 0.84 + extra_w, col)

        # Curved torso & shoulders
        sp_sh = [_sh(pt) for pt in spine]
        d.line(sp_sh, fill=col, width=max(3, int(round(w_torso + extra_w))), joint="curve")
        _draw_capsule(d, _sh(p.l_sh), _sh(p.r_sh), w_torso * 0.72 + extra_w, col)

        # Round solid flat head (no face!)
        hx, hy = _sh(p.head)
        r_h = hr + extra_w * 0.5
        d.ellipse([hx - r_h, hy - r_h, hx + r_h, hy + r_h], fill=col)

    if rim_a > 12:
        _draw_body_pass(rx, ry, rim_rgba, extra_w=2.0 * s)
    # Crisp flat matte-black body pass on top
    _draw_body_pass(0.0, 0.0, (*STICK_BLACK, 255), extra_w=0.0)

    # Signature vibrant ORANGE SCARF around neck + two trailing animated tails!
    f = float(p.facing)
    nx, ny = p.neck[0], p.neck[1] + 5.0 * s
    wave1 = math.sin(t * 2.8) * 6.0 * s + p.scarf_sway * 18.0 * s
    wave2 = math.cos(t * 2.3 + 0.9) * 5.0 * s + p.scarf_sway * 14.0 * s
    lift = p.scarf_lift * 18.0 * s

    # Warm lighting tint on scarf when near golden brick
    gold_boost = 0.35 if p.rim_col == STICK_RIM_GOLD else 0.0
    sc_main = lerp_col(SCARF_ORANGE, SCARF_HI, gold_boost)
    sc_hi = lerp_col(SCARF_HI, (255, 224, 156), gold_boost)
    sc_sh = SCARF_SH

    # Back tail draping behind shoulder
    t1_p0 = (nx - 8.0 * s * f, ny + 4.0 * s)
    t1_p1 = (nx - (34.0 + p.scarf_sway * 10.0) * s * f + wave1 * 0.4, ny + 26.0 * s - lift * 0.5)
    t1_p2 = (nx - (56.0 + p.scarf_sway * 16.0) * s * f + wave1, ny + 56.0 * s - lift)
    tail1 = quad_bezier(t1_p0, t1_p1, t1_p2, steps=10)
    d.line(tail1, fill=(*sc_sh, 255), width=max(4, int(round(13.5 * s))), joint="curve")
    d.line(tail1, fill=(*sc_main, 255), width=max(3, int(round(10.5 * s))), joint="curve")

    # Shorter front tail hanging softly over chest
    t2_p0 = (nx - 2.0 * s * f, ny + 6.0 * s)
    t2_p1 = (nx - 14.0 * s * f + wave2 * 0.4, ny + 32.0 * s - lift * 0.3)
    t2_p2 = (nx - 20.0 * s * f + wave2, ny + 62.0 * s - lift * 0.5)
    tail2 = quad_bezier(t2_p0, t2_p1, t2_p2, steps=10)
    d.line(tail2, fill=(*sc_sh, 255), width=max(4, int(round(12.0 * s))), joint="curve")
    d.line(tail2, fill=(*sc_main, 255), width=max(3, int(round(9.5 * s))), joint="curve")

    # Snug wrapped neck collar band with warm highlight ridge
    cw = 21.0 * s
    ch = 11.5 * s
    d.rounded_rectangle([nx - cw, ny - ch + 2 * s, nx + cw, ny + ch + 2 * s], radius=9 * s, fill=(*sc_sh, 255))
    d.rounded_rectangle([nx - cw, ny - ch, nx + cw, ny + ch], radius=9 * s, fill=(*sc_main, 255))
    d.line([(nx - cw * 0.65, ny - ch * 0.45), (nx + cw * 0.65, ny - ch * 0.45)], fill=(*sc_hi, 210), width=max(2, int(round(3.2 * s))))
