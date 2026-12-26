"""Styled 2-bone IK stickman characters wearing cozy winter clothing for What's in the Box."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, Tuple

from PIL import Image, ImageDraw, ImageFilter

from config import AMBER, GOLD, GOLD_BRIGHT, PHONE_BLUE
from easing import Vec2, clamp, lerp, lerp2, solve_ik_prefer_dir


@dataclass
class Pose:
    pelvis: Vec2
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
    scarf_flutter: float = 0.0
    warm_glow: float = 0.0
    cold_glow: float = 0.0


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
    elbow_back: bool = True,
    knee_fwd: bool = True,
    scarf_flutter: float = 0.15,
) -> Pose:
    f = float(facing)
    ta = torso_angle * f
    t_len = 90.0 * scale
    n_len = 13.0 * scale
    hr = 28.0 * scale
    neck = (pelvis[0] + math.sin(ta) * t_len, pelvis[1] - math.cos(ta) * t_len)
    ha = (torso_angle + head_tilt) * f
    head = (neck[0] + math.sin(ha) * (n_len + hr * 0.86), neck[1] - math.cos(ha) * (n_len + hr * 0.86))
    l_sh = (neck[0] - 8.0 * scale * f, neck[1] + 9.0 * scale)
    r_sh = (neck[0] + 8.0 * scale * f, neck[1] + 9.0 * scale)
    l_hip = (pelvis[0] - 5.0 * scale * f, pelvis[1])
    r_hip = (pelvis[0] + 5.0 * scale * f, pelvis[1])

    k_dx = f if knee_fwd else -f
    e_dx = -f if elbow_back else f
    l_knee, l_foot = solve_ik_prefer_dir(l_hip, l_foot_t, 66.0 * scale, 66.0 * scale, prefer_dx=k_dx, prefer_dy=-0.12)
    r_knee, r_foot = solve_ik_prefer_dir(r_hip, r_foot_t, 66.0 * scale, 66.0 * scale, prefer_dx=k_dx, prefer_dy=-0.12)
    l_elbow, l_hand = solve_ik_prefer_dir(l_sh, l_hand_t, 52.0 * scale, 48.0 * scale, prefer_dx=e_dx, prefer_dy=0.55)
    r_elbow, r_hand = solve_ik_prefer_dir(r_sh, r_hand_t, 52.0 * scale, 48.0 * scale, prefer_dx=e_dx, prefer_dy=0.55)

    return Pose(
        pelvis=pelvis, neck=neck, head=head,
        l_shoulder=l_sh, r_shoulder=r_sh,
        l_elbow=l_elbow, r_elbow=r_elbow,
        l_hand=l_hand, r_hand=r_hand,
        l_hip=l_hip, r_hip=r_hip,
        l_knee=l_knee, r_knee=r_knee,
        l_foot=l_foot, r_foot=r_foot,
        facing=facing, scale=scale,
        scarf_flutter=scarf_flutter,
    )


def blend_poses(a: Pose, b: Pose, w: float) -> Pose:
    w = clamp(w)
    return Pose(
        pelvis=lerp2(a.pelvis, b.pelvis, w),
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
        scarf_flutter=lerp(a.scarf_flutter, b.scarf_flutter, w),
        warm_glow=lerp(a.warm_glow, b.warm_glow, w),
        cold_glow=lerp(a.cold_glow, b.cold_glow, w),
    )


def pose_desk_work(seat_x: float, floor_y: float, scale: float = 1.0, t: float = 0.0) -> Pose:
    """Builder leaning attentively forward working at desk under warm amber lamp."""
    pelvis = (seat_x, floor_y - 96.0 * scale)
    type_l = math.sin(t * 11.0) * 6.0 * scale
    type_r = math.cos(t * 12.5) * 6.0 * scale
    nod = math.sin(t * 1.9) * 0.05
    p = build_pose(
        pelvis=pelvis,
        torso_angle=0.28,
        head_tilt=0.18 + nod,
        l_foot_t=(seat_x + 48.0 * scale, floor_y - 4.0 * scale),
        r_foot_t=(seat_x + 64.0 * scale, floor_y - 4.0 * scale),
        l_hand_t=(seat_x + 92.0 * scale, floor_y - 128.0 * scale + type_l),
        r_hand_t=(seat_x + 114.0 * scale, floor_y - 128.0 * scale + type_r),
        facing=1,
        scale=scale,
        scarf_flutter=0.12,
    )
    p.warm_glow = 0.35 + 0.08 * math.sin(t * 2.5)
    return p


def pose_couch_scroll(seat_x: float, floor_y: float, scale: float = 1.0, t: float = 0.0) -> Pose:
    """Waiter slouched lazily back on sofa lit cold blue by his phone."""
    pelvis = (seat_x, floor_y - 78.0 * scale)
    scroll = math.sin(t * 6.5) * 4.5 * scale
    yawn = 0.08 * max(0.0, math.sin(t * 0.85))
    p = build_pose(
        pelvis=pelvis,
        torso_angle=-0.34,
        head_tilt=0.46 + yawn,
        l_foot_t=(seat_x + 88.0 * scale, floor_y - 4.0 * scale),
        r_foot_t=(seat_x + 104.0 * scale, floor_y - 4.0 * scale),
        l_hand_t=(seat_x + 56.0 * scale, floor_y - 118.0 * scale),
        r_hand_t=(seat_x + 62.0 * scale, floor_y - 124.0 * scale + scroll),
        facing=1,
        scale=scale,
        elbow_back=True,
    )
    p.cold_glow = 0.32 + 0.08 * math.sin(t * 4.0)
    return p


def pose_stand_calm(x: float, floor_y: float, facing: int = 1, scale: float = 1.0, head_tilt: float = 0.0, t: float = 0.0) -> Pose:
    f = float(facing)
    b = math.sin(t * 2.0) * 1.4
    pelvis = (x, floor_y - 124.0 * scale + b)
    return build_pose(
        pelvis=pelvis,
        torso_angle=0.02,
        head_tilt=head_tilt,
        l_foot_t=(x - 16.0 * scale * f, floor_y - 4.0 * scale),
        r_foot_t=(x + 16.0 * scale * f, floor_y - 4.0 * scale),
        l_hand_t=(x - 24.0 * scale * f, pelvis[1] + 8.0 * scale),
        r_hand_t=(x + 22.0 * scale * f, pelvis[1] + 8.0 * scale),
        facing=facing,
        scale=scale,
        scarf_flutter=0.22 + 0.1 * math.sin(t * 3.5),
    )


def pose_reach_box(x: float, floor_y: float, box_top_x: float, box_top_y: float, facing: int = 1, scale: float = 1.0, lift: float = 0.0, t: float = 0.0) -> Pose:
    f = float(facing)
    pelvis = (x, floor_y - 116.0 * scale + lift * 6.0 * scale)
    lh = (box_top_x - 12.0 * f * scale, box_top_y - lift * 68.0 * scale)
    rh = (box_top_x + 14.0 * f * scale, box_top_y - lift * 76.0 * scale)
    return build_pose(
        pelvis=pelvis,
        torso_angle=lerp(0.32, 0.12, lift),
        head_tilt=lerp(0.18, -0.18, lift),
        l_foot_t=(x - 20.0 * scale * f, floor_y - 4.0 * scale),
        r_foot_t=(x + 20.0 * scale * f, floor_y - 4.0 * scale),
        l_hand_t=lh,
        r_hand_t=rh,
        facing=facing,
        scale=scale,
        elbow_back=True,
        scarf_flutter=0.28 + 0.18 * lift,
    )


def pose_slump_sad(x: float, floor_y: float, facing: int = 1, scale: float = 1.0, t: float = 0.0) -> Pose:
    f = float(facing)
    pelvis = (x, floor_y - 18.0 * scale)
    return build_pose(
        pelvis=pelvis,
        torso_angle=0.30,
        head_tilt=0.58,
        l_foot_t=(x + 56.0 * scale * f, floor_y - 4.0 * scale),
        r_foot_t=(x + 70.0 * scale * f, floor_y - 4.0 * scale),
        l_hand_t=(x + 44.0 * scale * f, floor_y - 52.0 * scale),
        r_hand_t=(x + 56.0 * scale * f, floor_y - 44.0 * scale),
        facing=facing,
        scale=scale,
        elbow_back=False,
    )


def pose_joy_wonder(x: float, floor_y: float, facing: int = 1, scale: float = 1.0, t: float = 0.0) -> Pose:
    f = float(facing)
    b = math.sin(t * 2.6) * 2.0
    pelvis = (x, floor_y - 125.0 * scale + b)
    p = build_pose(
        pelvis=pelvis,
        torso_angle=-0.05,
        head_tilt=-0.30,
        l_foot_t=(x - 20.0 * scale * f, floor_y - 4.0 * scale),
        r_foot_t=(x + 22.0 * scale * f, floor_y - 4.0 * scale),
        l_hand_t=(x - 36.0 * scale * f, pelvis[1] - 96.0 * scale),
        r_hand_t=(x + 48.0 * scale * f, pelvis[1] - 108.0 * scale),
        facing=facing,
        scale=scale,
        elbow_back=False,
        scarf_flutter=0.42,
    )
    p.warm_glow = 0.68
    return p


# ---------------------------------------------------------------------------
# Crisp 2x Supersampled Cozy Winter Character Renderer
# ---------------------------------------------------------------------------

def _limb(draw: ImageDraw.ImageDraw, p0: Vec2, p1: Vec2, w0: float, w1: float, col: Tuple[int, ...]) -> None:
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    d = math.hypot(dx, dy)
    if d < 1e-3:
        r = max(w0, w1) * 0.5
        draw.ellipse([p0[0] - r, p0[1] - r, p0[0] + r, p0[1] + r], fill=col)
        return
    nx, ny = -dy / d, dx / d
    r0, r1 = w0 * 0.5, w1 * 0.5
    draw.polygon([
        (p0[0] + nx * r0, p0[1] + ny * r0),
        (p1[0] + nx * r1, p1[1] + ny * r1),
        (p1[0] - nx * r1, p1[1] - ny * r1),
        (p0[0] - nx * r0, p0[1] - ny * r0),
    ], fill=col)
    draw.ellipse([p0[0] - r0, p0[1] - r0, p0[0] + r0, p0[1] + r0], fill=col)
    draw.ellipse([p1[0] - r1, p1[1] - r1, p1[0] + r1, p1[1] + r1], fill=col)


def render_character(
    canvas: Image.Image,
    pose: Pose,
    style: Dict,
    offset_xy: Tuple[float, float] = (0.0, 0.0),
    t: float = 0.0,
) -> None:
    ox, oy = offset_xy
    sc = pose.scale
    pts = {
        "pelvis": (pose.pelvis[0] + ox, pose.pelvis[1] + oy),
        "neck": (pose.neck[0] + ox, pose.neck[1] + oy),
        "head": (pose.head[0] + ox, pose.head[1] + oy),
        "l_sh": (pose.l_shoulder[0] + ox, pose.l_shoulder[1] + oy),
        "r_sh": (pose.r_shoulder[0] + ox, pose.r_shoulder[1] + oy),
        "l_el": (pose.l_elbow[0] + ox, pose.l_elbow[1] + oy),
        "r_el": (pose.r_elbow[0] + ox, pose.r_elbow[1] + oy),
        "l_ha": (pose.l_hand[0] + ox, pose.l_hand[1] + oy),
        "r_ha": (pose.r_hand[0] + ox, pose.r_hand[1] + oy),
        "l_hi": (pose.l_hip[0] + ox, pose.l_hip[1] + oy),
        "r_hi": (pose.r_hip[0] + ox, pose.r_hip[1] + oy),
        "l_kn": (pose.l_knee[0] + ox, pose.l_knee[1] + oy),
        "r_kn": (pose.r_knee[0] + ox, pose.r_knee[1] + oy),
        "l_ft": (pose.l_foot[0] + ox, pose.l_foot[1] + oy),
        "r_ft": (pose.r_foot[0] + ox, pose.r_foot[1] + oy),
    }

    xs = [p[0] for p in pts.values()]
    ys = [p[1] for p in pts.values()]
    pad = int(76 * sc)
    x0 = max(0, int(min(xs) - pad))
    y0 = max(0, int(min(ys) - pad))
    x1 = min(canvas.size[0], int(max(xs) + pad))
    y1 = min(canvas.size[1], int(max(ys) + pad))
    lw, lh = x1 - x0, y1 - y0
    if lw < 4 or lh < 4:
        return

    # Local rim glow (warm amber-gold for Builder, chilly blue for Waiter)
    glow_v = max(pose.warm_glow, pose.cold_glow)
    if glow_v > 0.04:
        gcol = GOLD if pose.warm_glow >= pose.cold_glow else PHONE_BLUE
        gs = 0.36
        gimg = Image.new("RGBA", (max(8, int(lw * gs)), max(8, int(lh * gs))), (0, 0, 0, 0))
        gd = ImageDraw.Draw(gimg)
        hx, hy = (pts["head"][0] - x0) * gs, (pts["head"][1] - y0) * gs
        px, py = (pts["pelvis"][0] - x0) * gs, (pts["pelvis"][1] - y0) * gs
        ga = int(clamp(glow_v) * 140)
        _limb(gd, (px, py), (hx, hy), 46 * sc * gs, 40 * sc * gs, (*gcol, ga))
        gimg = gimg.filter(ImageFilter.GaussianBlur(radius=max(3.0, 14 * sc * gs)))
        gf = gimg.resize((lw, lh), Image.Resampling.BILINEAR)
        canvas.paste(gf, (x0, y0), gf)

    ss = 2 if (lw * lh < 400_000) else 1
    layer = Image.new("RGBA", (lw * ss, lh * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    lp = {k: ((p[0] - x0) * ss, (p[1] - y0) * ss) for k, p in pts.items()}
    st = 14.0 * sc * ss
    hr = 28.0 * sc * ss
    f = float(pose.facing)

    body = (*style["body"], 255)
    body_far = (int(body[0] * 0.78), int(body[1] * 0.80), int(body[2] * 0.84), 255)
    sw = (*style["sweater"], 255)
    sw_far = (int(sw[0] * 0.78), int(sw[1] * 0.78), int(sw[2] * 0.82), 255)
    stripe = (*style["stripe"], 255)
    pants = (*style["pants"], 255)
    shoes = (*style["shoes"], 255)

    # Far arm (sweater sleeve + hand) & far leg (trousers + boot)
    _limb(d, lp["l_sh"], lp["l_el"], st * 1.10, st * 0.96, sw_far)
    _limb(d, lp["l_el"], lp["l_ha"], st * 0.94, st * 0.78, sw_far)
    d.ellipse([lp["l_ha"][0] - st * 0.36, lp["l_ha"][1] - st * 0.36, lp["l_ha"][0] + st * 0.36, lp["l_ha"][1] + st * 0.36], fill=body_far)
    _limb(d, lp["l_hi"], lp["l_kn"], st * 1.24, st * 1.02, pants)
    _limb(d, lp["l_kn"], lp["l_ft"], st * 1.00, st * 0.82, pants)
    _limb(d, lp["l_ft"], (lp["l_ft"][0] + 14 * f * sc * ss, lp["l_ft"][1] + 2 * sc * ss), st * 0.78, st * 0.65, shoes)

    # Cozy Knit Sweater Torso
    pel, nk = lp["pelvis"], lp["neck"]
    dx, dy = nk[0] - pel[0], nk[1] - pel[1]
    ln = max(1e-3, math.hypot(dx, dy))
    nx, ny = -dy / ln, dx / ln
    _limb(d, nk, lp["head"], st * 0.72, st * 0.64, body)
    d.polygon([
        (nk[0] + nx * st * 1.38, nk[1] + ny * st * 1.38),
        (nk[0] - nx * st * 1.38, nk[1] - ny * st * 1.38),
        (pel[0] - nx * st * 1.06, pel[1] - ny * st * 1.06),
        (pel[0] + nx * st * 1.06, pel[1] + ny * st * 1.06),
    ], fill=sw)
    # Festive knit stripe across chest
    c_mid = lerp2(nk, pel, 0.44)
    d.line([(c_mid[0] - nx * st * 1.18, c_mid[1] - ny * st * 1.18), (c_mid[0] + nx * st * 1.18, c_mid[1] + ny * st * 1.18)], fill=stripe, width=max(2, int(st * 0.36)))

    # Head + Beanie (Builder) + Scarf (Builder)
    hc = lp["head"]
    d.ellipse([hc[0] - hr, hc[1] - hr, hc[0] + hr, hc[1] + hr], fill=body)

    if style.get("beanie"):
        bc = (*style["beanie"], 255)
        bt = (*style["beanie_trim"], 255)
        # Rounded dome beanie on top half of head
        d.chord([hc[0] - hr * 1.06, hc[1] - hr * 1.24, hc[0] + hr * 1.06, hc[1] + hr * 0.56], 180, 360, fill=bc)
        d.rounded_rectangle([hc[0] - hr * 1.10, hc[1] - hr * 0.46, hc[0] + hr * 1.10, hc[1] - hr * 0.14], radius=hr * 0.16, fill=bt)
        # Pom-pom!
        pr = hr * 0.32
        d.ellipse([hc[0] - pr - 2 * f * sc * ss, hc[1] - hr * 1.34 - pr, hc[0] + pr - 2 * f * sc * ss, hc[1] - hr * 1.34 + pr], fill=bt)

    if style.get("scarf"):
        sfc = (*style["scarf"], 255)
        d.rounded_rectangle([nk[0] - hr * 0.65, nk[1] - st * 0.22, nk[0] + hr * 0.65, nk[1] + st * 0.68], radius=st * 0.3, fill=sfc)
        # Flowing tail behind neck
        ax, ay = nk[0] - f * hr * 0.45, nk[1] + st * 0.24
        fl = math.sin(t * 5.0) * 5.0 * pose.scarf_flutter * sc * ss
        _limb(d, (ax, ay), (ax - f * 26 * sc * ss, ay + 18 * sc * ss + fl), st * 0.62, st * 0.48, sfc)
        _limb(d, (ax - f * 26 * sc * ss, ay + 18 * sc * ss + fl), (ax - f * 44 * sc * ss, ay + 30 * sc * ss + fl * 1.4), st * 0.48, st * 0.36, sfc)

    # Near leg & arm
    _limb(d, lp["r_hi"], lp["r_kn"], st * 1.26, st * 1.04, pants)
    _limb(d, lp["r_kn"], lp["r_ft"], st * 1.02, st * 0.84, pants)
    _limb(d, lp["r_ft"], (lp["r_ft"][0] + 15 * f * sc * ss, lp["r_ft"][1] + 2 * sc * ss), st * 0.80, st * 0.66, shoes)

    _limb(d, lp["r_sh"], lp["r_el"], st * 1.12, st * 0.98, sw)
    _limb(d, lp["r_el"], lp["r_ha"], st * 0.96, st * 0.80, sw)
    d.ellipse([lp["r_ha"][0] - st * 0.38, lp["r_ha"][1] - st * 0.38, lp["r_ha"][0] + st * 0.38, lp["r_ha"][1] + st * 0.38], fill=body)

    if ss > 1:
        layer = layer.resize((lw, lh), Image.Resampling.LANCZOS)
    canvas.paste(layer, (x0, y0), layer)
