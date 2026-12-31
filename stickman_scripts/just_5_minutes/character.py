"""Cinematic illustrated 2-bone IK stickman with flowing orange scarf and directional rim lighting."""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Tuple

from PIL import Image, ImageDraw

from config import STICK_BLACK, RIM_GOLD, SCARF_ORANGE, SCARF_HI, SCARF_SH
from easing import Vec2, RGB, clamp, lerp2, lerp_col, quad_bezier, solve_ik_prefer_dir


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
    rim_col: RGB = RIM_GOLD
    rim_strength: float = 0.65
    rim_dir: Tuple[float, float] = (0.6, -0.8)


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
    elbow_dir: Tuple[float, float] = (-0.5, 0.8),
    knee_dir: Tuple[float, float] = (1.0, -0.15),
    scarf_sway: float = 0.0,
    scarf_lift: float = 0.0,
    rim_col: RGB = RIM_GOLD,
    rim_strength: float = 0.65,
    rim_dir: Tuple[float, float] = (0.6, -0.8),
) -> StickPose:
    f = float(facing)
    ta = torso_angle * f
    t_len = 112.0 * scale
    n_len = 14.0 * scale
    hr = 36.0 * scale

    mid = (pelvis[0] + math.sin(ta) * t_len * 0.52, pelvis[1] - math.cos(ta) * t_len * 0.52)
    chest = (mid[0] - math.cos(ta) * slouch * 18.0 * scale * f, mid[1] - math.sin(ta) * slouch * 8.0 * scale)
    neck = (pelvis[0] + math.sin(ta) * t_len, pelvis[1] - math.cos(ta) * t_len)
    ha = (torso_angle + head_tilt) * f
    head = (neck[0] + math.sin(ha) * (n_len + hr * 0.90), neck[1] - math.cos(ha) * (n_len + hr * 0.90))

    l_sh = (neck[0] - 10.0 * scale * f, neck[1] + 9.0 * scale)
    r_sh = (neck[0] + 10.0 * scale * f, neck[1] + 9.0 * scale)
    l_hip = (pelvis[0] - 6.0 * scale * f, pelvis[1])
    r_hip = (pelvis[0] + 6.0 * scale * f, pelvis[1])

    lk, lf = solve_ik_prefer_dir(l_hip, l_foot_t, 76.0 * scale, 76.0 * scale, prefer_dx=knee_dir[0] * f, prefer_dy=knee_dir[1])
    rk, rf = solve_ik_prefer_dir(r_hip, r_foot_t, 76.0 * scale, 76.0 * scale, prefer_dx=knee_dir[0] * f, prefer_dy=knee_dir[1])
    le, lh = solve_ik_prefer_dir(l_sh, l_hand_t, 58.0 * scale, 54.0 * scale, prefer_dx=elbow_dir[0] * f, prefer_dy=elbow_dir[1])
    re, rh = solve_ik_prefer_dir(r_sh, r_hand_t, 58.0 * scale, 54.0 * scale, prefer_dx=elbow_dir[0] * f, prefer_dy=elbow_dir[1])

    return StickPose(
        pelvis=pelvis, chest=chest, neck=neck, head=head,
        l_sh=l_sh, r_sh=r_sh, l_el=le, r_el=re, l_hand=lh, r_hand=rh,
        l_knee=lk, r_knee=rk, l_foot=lf, r_foot=rf,
        facing=facing, scale=scale, scarf_sway=scarf_sway, scarf_lift=scarf_lift,
        rim_col=rim_col, rim_strength=rim_strength, rim_dir=rim_dir,
    )


def _thick_poly(draw: ImageDraw.ImageDraw, pts: list[Vec2], width: float, color: Tuple[int, ...]) -> None:
    if len(pts) < 2:
        return
    r = width * 0.5
    draw.line(pts, fill=color, width=max(1, int(round(width))), joint="curve")
    for p in (pts[0], pts[-1]):
        draw.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=color)


def draw_stickman(base_img: Image.Image, pose: StickPose, t: float) -> None:
    """Draws the crisp supersampled 2x anti-aliased stickman with directional rim glow & orange scarf."""
    sc = pose.scale
    all_x = [pose.pelvis[0], pose.head[0], pose.l_foot[0], pose.r_foot[0], pose.l_hand[0], pose.r_hand[0]]
    all_y = [pose.pelvis[1], pose.head[1], pose.l_foot[1], pose.r_foot[1], pose.l_hand[1], pose.r_hand[1]]
    pad = int(round(135 * sc))
    x0 = max(0, int(min(all_x)) - pad)
    y0 = max(0, int(min(all_y)) - pad)
    x1 = min(base_img.width, int(max(all_x)) + pad)
    y1 = min(base_img.height, int(max(all_y)) + pad)
    bw, bh = x1 - x0, y1 - y0
    if bw <= 4 or bh <= 4:
        return

    ss = 2
    layer = Image.new("RGBA", (bw * ss, bh * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    def pt(p: Vec2) -> Vec2:
        return ((p[0] - x0) * ss, (p[1] - y0) * ss)

    rim_rgba = (*lerp_col(STICK_BLACK, pose.rim_col, clamp(pose.rim_strength)), 255)
    body_rgba = (*STICK_BLACK, 255)
    rdx, rdy = pose.rim_dir
    rmag = math.hypot(rdx, rdy) or 1.0
    rx, ry = (rdx / rmag) * 4.2 * sc * ss, (rdy / rmag) * 4.2 * sc * ss

    lw_leg = 15.0 * sc * ss
    lw_arm = 13.0 * sc * ss
    lw_torso = 19.0 * sc * ss
    hr = 36.0 * sc * ss

    def draw_limb(a: Vec2, b: Vec2, c: Vec2, w: float):
        pts = quad_bezier(pt(a), pt(b), pt(c), steps=10)
        if pose.rim_strength > 0.08:
            rpts = [(p[0] + rx * 0.7, p[1] + ry * 0.7) for p in pts]
            _thick_poly(d, rpts, w * 0.92, rim_rgba)
        _thick_poly(d, pts, w, body_rgba)

    # Back limbs
    draw_limb(pose.pelvis, pose.l_knee, pose.l_foot, lw_leg)
    draw_limb(pose.l_sh, pose.l_el, pose.l_hand, lw_arm)

    # Curved spine torso
    spine = quad_bezier(pt(pose.pelvis), pt(pose.chest), pt(pose.neck), steps=12)
    if pose.rim_strength > 0.08:
        _thick_poly(d, [(p[0] + rx * 0.85, p[1] + ry * 0.85) for p in spine], lw_torso * 0.95, rim_rgba)
    _thick_poly(d, spine, lw_torso, body_rgba)

    # Animated back orange scarf tail
    nk = pt(pose.neck)
    f = float(pose.facing)
    sw1 = math.sin(t * 3.1 + pose.scarf_sway) * 14.0 * sc * ss + pose.scarf_lift * 24.0 * sc * ss
    sw2 = math.cos(t * 3.8 + pose.scarf_sway * 1.3) * 18.0 * sc * ss
    t1_mid = (nk[0] - f * 38 * sc * ss, nk[1] + (36 - pose.scarf_lift * 24) * sc * ss + sw1 * 0.45)
    t1_end = (nk[0] - f * 76 * sc * ss, nk[1] + (74 - pose.scarf_lift * 42) * sc * ss + sw1)
    t2_mid = (nk[0] - f * 26 * sc * ss, nk[1] + (44 - pose.scarf_lift * 18) * sc * ss + sw2 * 0.4)
    t2_end = (nk[0] - f * 52 * sc * ss, nk[1] + (92 - pose.scarf_lift * 34) * sc * ss + sw2)

    scarf_tint = lerp_col(SCARF_ORANGE, pose.rim_col, clamp(pose.rim_strength * 0.25))
    scarf_sh = lerp_col(SCARF_SH, (16, 22, 40), clamp(0.35 - pose.rim_strength * 0.2))
    _thick_poly(d, quad_bezier(nk, t2_mid, t2_end, 10), 15.0 * sc * ss, (*scarf_sh, 255))
    _thick_poly(d, quad_bezier(nk, t1_mid, t1_end, 10), 18.0 * sc * ss, (*scarf_tint, 255))

    # Front leg
    draw_limb(pose.pelvis, pose.r_knee, pose.r_foot, lw_leg)

    # Round solid head with crisp directional rim highlight
    hd = pt(pose.head)
    if pose.rim_strength > 0.08:
        d.ellipse((hd[0] + rx - hr, hd[1] + ry - hr, hd[0] + rx + hr, hd[1] + ry + hr), fill=rim_rgba)
    d.ellipse((hd[0] - hr, hd[1] - hr, hd[0] + hr, hd[1] + hr), fill=body_rgba)

    # Scarf collar wrap at neck
    cw, ch = 26.0 * sc * ss, 13.0 * sc * ss
    d.ellipse((nk[0] - cw, nk[1] - ch + 2, nk[0] + cw, nk[1] + ch + 4), fill=(*scarf_sh, 255))
    d.ellipse((nk[0] - cw, nk[1] - ch, nk[0] + cw, nk[1] + ch), fill=(*scarf_tint, 255))
    d.ellipse((nk[0] - cw * 0.65, nk[1] - ch * 0.72, nk[0] + cw * 0.65, nk[1] - ch * 0.05), fill=(*SCARF_HI, 170))

    # Front arm
    draw_limb(pose.r_sh, pose.r_el, pose.r_hand, lw_arm)

    # Downsample cleanly with LANCZOS for silky vector-grade anti-aliasing!
    down = layer.resize((bw, bh), Image.LANCZOS)
    base_img.alpha_composite(down, dest=(x0, y0))
