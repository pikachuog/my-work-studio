"""Refined Olympic-sprint biomechanical runner rig (V4).

Fixes from V3 audit:
- Arm back-swing & front-drive completely fixed: forearm now drives clearly BEHIND the ribcage
  (-62 deg upper / 112 deg elbow) and smoothly UP toward chin (+34 deg upper / 76 deg elbow).
- Leg gait tightened & grounded: zero bicycle pedaling, zero straight peg-leg lock, exact FK stride
  matched to track speed so planted stance feet kiss the surface cleanly!
- Smoother pelvis vertical weight shift, subtle natural shoulder breathing, rotated shoes, 5-pt ribbon.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from config import (
    CORAL_RED,
    CYAN,
    GOLD,
    GOLD_BRIGHT,
    HERO_STYLE,
    STICK_STROKE,
    HEAD_R_BASE,
    NECK_LEN,
    TORSO_LEN,
    THIGH_LEN,
    SHIN_LEN,
    UPPER_ARM_LEN,
    FOREARM_LEN,
)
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
    l_shoe_angle: float = 0.0
    r_shoe_angle: float = 0.0
    ground_y: float = 0.0
    facing: int = 1
    scale: float = 1.0
    head_r: float = HEAD_R_BASE
    torso_angle: float = 0.0
    band_flutter: float = 0.0
    band_speed: float = 0.5
    strain_alpha: float = 0.0
    strain_phase: float = 0.0
    gold_aura: float = 0.0
    cyan_aura: float = 0.0
    sweat_drops: List[Tuple[Vec2, float]] = field(default_factory=list)
    dust_puffs: List[Tuple[Vec2, float, float]] = field(default_factory=list)


def _periodic_catmull_deg(phase: float, keys: List[Tuple[float, float]]) -> float:
    """C1-smooth periodic cosine/Hermite interpolation over [(u in [0,1), deg), ...]."""
    u = (phase / (2.0 * math.pi)) % 1.0
    n = len(keys)
    # Build extended arrays for clean wrap-around tangents
    for i in range(n):
        u0, v0 = keys[i]
        u1, v1 = keys[(i + 1) % n]
        u1_adj = u1 + 1.0 if i == n - 1 else u1
        uu = u + 1.0 if (i == n - 1 and u < u0) else u
        if u0 <= uu <= u1_adj:
            span = max(1e-6, u1_adj - u0)
            s = (uu - u0) / span
            # Smooth cubic Hermite interpolation with zero-overshoot cosine-blended slopes
            im = (i - 1) % n
            i2 = (i + 2) % n
            vm = keys[im][1]
            v2 = keys[i2][1]
            m0 = 0.5 * (v1 - vm)
            m1 = 0.5 * (v2 - v0)
            s2 = s * s
            s3 = s2 * s
            h00 = 2.0 * s3 - 3.0 * s2 + 1.0
            h10 = s3 - 2.0 * s2 + s
            h01 = -2.0 * s3 + 3.0 * s2
            h11 = s3 - s2
            return math.radians(h00 * v0 + h10 * m0 + h01 * v1 + h11 * m1)
    return math.radians(keys[0][1])


# Authentic Olympic 200m/400m sprint reference angles (u=0.0 is forefoot touchdown):
# thigh_deg: + swings forward (hip flexed), - extends backward behind pelvis
_THIGH_KEYS = [
    (0.00, +24.0),   # Forefoot landing just ahead of center of mass (zero overstriding!)
    (0.16,  +2.0),   # Mid-stance directly under hips
    (0.32, -30.0),   # Full triple-extension drive off ball of foot
    (0.44, -38.0),   # Toe-off peak extension (glute snap)
    (0.60,  +4.0),   # Thigh drives rapidly forward passing stance leg
    (0.76, +46.0),   # Strong athletic high-knee lift
    (0.90, +36.0),   # Smooth active paw-back into track
]

_KNEE_KEYS = [
    (0.00,  20.0),   # Soft landing flexion
    (0.16,  28.0),   # Mid-stance spring compression
    (0.32,  16.0),   # Strong drive extension (soft, never locked!)
    (0.44,  34.0),   # Instant hamstring fold after toe-off
    (0.60,  94.0),   # Compact heel recovery right beneath hip
    (0.76,  72.0),   # Clean athletic high-knee fold
    (0.90,  28.0),   # Smooth lower-leg extension into paw-back
]

_SHOE_KEYS = [
    (0.00,  +2.0),   # Crisp flat/forefoot readiness
    (0.16,   0.0),   # Firmly flat across track surface
    (0.32, +30.0),   # Heel rising on ball of foot
    (0.44, +52.0),   # Pointed back pushing off the track
    (0.60, +32.0),   # Relaxed tucked foot trailing behind
    (0.76,  +2.0),   # Dorsiflexed pulling forward
    (0.90,  -4.0),   # Ready for crisp forefoot strike
]

# arm_upper_deg: CLEAR separation between front & back silhouettes!
_ARM_KEYS = [
    (0.00, -56.0),   # Deep back-drive matching front foot strike (clearly behind body!)
    (0.22, -74.0),   # Peak back-drive behind ribcage!
    (0.46,  -2.0),   # Hand passes cleanly past ribs
    (0.72, +44.0),   # Forward drive peak lifting hand toward chin!
    (0.90,  +6.0),   # Smooth turnaround down
]

# elbow_bend_deg: tighter behind body (60°) so forearm & hand clear BACK behind torso!
_ELBOW_KEYS = [
    (0.00,  64.0),   # Forearm hangs slightly down/back (NOT across belly!)
    (0.22,  58.0),   # Crisp open silhouette behind torso!
    (0.46,  86.0),   # Relaxed pass beside ribs
    (0.72,  74.0),   # Driven tight toward chin on front swing!
    (0.90,  84.0),
]


def _fk_leg(hip: Vec2, thigh_rad: float, knee_bend_rad: float, tl: float, sl: float) -> Tuple[Vec2, Vec2]:
    kx = hip[0] + math.sin(thigh_rad) * tl
    ky = hip[1] + math.cos(thigh_rad) * tl
    sr = thigh_rad - knee_bend_rad
    return (kx, ky), (kx + math.sin(sr) * sl, ky + math.cos(sr) * sl)


def _fk_arm(sh: Vec2, upper_rad: float, elbow_bend_rad: float, ua: float, fa: float) -> Tuple[Vec2, Vec2]:
    ex = sh[0] + math.sin(upper_rad) * ua
    ey = sh[1] + math.cos(upper_rad) * ua
    fr = upper_rad + elbow_bend_rad
    return (ex, ey), (ex + math.sin(fr) * fa, ey + math.cos(fr) * fa)


def pose_run_biomech(
    world_x: float,
    ground_y: float,
    stride_world_px: float,
    scale: float = 1.0,
    effort: float = 0.78,
    tired: float = 0.0,
    look_back: float = 0.0,
    t: float = 0.0,
) -> Pose:
    """Authentic Olympic sprint cycle with clean arm drive, springy knees, and exact ground contact."""
    cycle = (world_x / (stride_world_px * 2.0)) * 2.0 * math.pi
    amp = lerp(0.78, 1.06, effort) * lerp(1.0, 0.80, tired)

    thigh_l = _periodic_catmull_deg(cycle, _THIGH_KEYS) * amp
    knee_l = max(math.radians(14.0), _periodic_catmull_deg(cycle, _KNEE_KEYS) * lerp(0.82, 1.04, effort))
    shoe_l = _periodic_catmull_deg(cycle, _SHOE_KEYS) * lerp(0.78, 1.05, effort)

    thigh_r = _periodic_catmull_deg(cycle + math.pi, _THIGH_KEYS) * amp
    knee_r = max(math.radians(14.0), _periodic_catmull_deg(cycle + math.pi, _KNEE_KEYS) * lerp(0.82, 1.04, effort))
    shoe_r = _periodic_catmull_deg(cycle + math.pi, _SHOE_KEYS) * lerp(0.78, 1.05, effort)

    arm_l = _periodic_catmull_deg(cycle, _ARM_KEYS) * amp
    elb_l = _periodic_catmull_deg(cycle, _ELBOW_KEYS)
    arm_r = _periodic_catmull_deg(cycle + math.pi, _ARM_KEYS) * amp
    elb_r = _periodic_catmull_deg(cycle + math.pi, _ELBOW_KEYS)

    tl, sl = THIGH_LEN * scale, SHIN_LEN * scale
    ua, fa = UPPER_ARM_LEN * scale, FOREARM_LEN * scale

    _, lf0 = _fk_leg((-4.5 * scale, 0.0), thigh_l, knee_l, tl, sl)
    _, rf0 = _fk_leg((4.5 * scale, 0.0), thigh_r, knee_r, tl, sl)

    # Exact pelvis grounding + crisp subtle double-frequency flight arc between toe-off & strike
    lowest_y = max(lf0[1], rf0[1])
    u_half = (cycle / (2.0 * math.pi)) % 0.5
    flight_arc = math.sin((u_half - 0.34) / 0.16 * math.pi) if 0.34 <= u_half <= 0.50 else 0.0
    flight_lift = max(0.0, flight_arc) * (5.5 + 8.5 * effort) * scale
    pelvis = (world_x, ground_y - lowest_y - flight_lift - 5.0 * scale)

    l_hip = (pelvis[0] - 4.5 * scale, pelvis[1])
    r_hip = (pelvis[0] + 4.5 * scale, pelvis[1])
    l_knee, l_foot = _fk_leg(l_hip, thigh_l, knee_l, tl, sl)
    r_knee, r_foot = _fk_leg(r_hip, thigh_r, knee_r, tl, sl)

    # Natural athletic forward lean (upright tired sag looks clearly distinct from crisp sprint drive!)
    torso_angle = lerp(0.20, 0.38, effort) + 0.14 * tired + 0.025 * math.sin(cycle * 2.0)
    t_len, n_len, hr = TORSO_LEN * scale, NECK_LEN * scale, HEAD_R_BASE * scale
    neck = (pelvis[0] + math.sin(torso_angle) * t_len, pelvis[1] - math.cos(torso_angle) * t_len)
    head_tilt = -torso_angle * 0.65 + 0.12 * tired - 0.18 * look_back
    ha = torso_angle + head_tilt
    head = (neck[0] + math.sin(ha) * (n_len + hr * 0.85), neck[1] - math.cos(ha) * (n_len + hr * 0.85))

    l_sh = (neck[0] - 7.5 * scale, neck[1] + 9.0 * scale)
    r_sh = (neck[0] + 7.5 * scale, neck[1] + 9.0 * scale)
    l_elbow, l_hand = _fk_arm(l_sh, arm_l, elb_l, ua, fa)
    r_elbow, r_hand = _fk_arm(r_sh, arm_r, elb_r, ua, fa)

    dust: List[Tuple[Vec2, float, float]] = []
    for foot_p, ph_off in ((l_foot, 0.0), (r_foot, 0.5)):
        fu = (cycle / (2.0 * math.pi) + ph_off) % 1.0
        if 0.32 <= fu <= 0.46 and effort > 0.35:
            du = (fu - 0.32) / 0.14
            dust.append(((foot_p[0] - 10.0 * du * scale, ground_y - 4.0 * du * scale), (3.5 + 8.0 * du) * scale, (1.0 - du) * 0.42))

    sweat: List[Tuple[Vec2, float]] = []
    if tired > 0.32:
        for k in range(2):
            st = (t * 2.2 + k * 0.5) % 1.0
            sx = head[0] - (8.0 + st * 44.0) * scale
            sy = head[1] - 10.0 * scale + st * st * 48.0 * scale
            sz = (1.0 - st) * 5.0 * scale
            if sz > 1.5:
                sweat.append(((sx, sy), sz))

    return Pose(
        pelvis=pelvis, neck=neck, head=head,
        l_shoulder=l_sh, r_shoulder=r_sh,
        l_elbow=l_elbow, r_elbow=r_elbow,
        l_hand=l_hand, r_hand=r_hand,
        l_hip=l_hip, r_hip=r_hip,
        l_knee=l_knee, r_knee=r_knee,
        l_foot=l_foot, r_foot=r_foot,
        l_shoe_angle=shoe_l,
        r_shoe_angle=shoe_r,
        ground_y=ground_y,
        facing=1, scale=scale, head_r=hr,
        torso_angle=torso_angle,
        band_flutter=0.45 + 0.55 * effort,
        band_speed=0.45 + 0.65 * effort,
        sweat_drops=sweat,
        dust_puffs=dust,
    )


def get_biomech_footstrike_times(x_func, t_start: float, t_end: float, stride_world_px: float) -> List[float]:
    times: List[float] = []
    prev_idx = -1
    steps = int((t_end - t_start) * 120)
    for k in range(steps):
        t = t_start + k / 120.0
        x = x_func(t)
        idx = int(math.floor(x / stride_world_px))
        if idx > prev_idx and x > 10.0:
            times.append(round(t, 3))
            prev_idx = idx
    return times


def build_pose_ik(
    pelvis: Vec2,
    torso_angle: float,
    head_tilt: float,
    l_foot_t: Vec2,
    r_foot_t: Vec2,
    l_hand_t: Vec2,
    r_hand_t: Vec2,
    l_shoe_angle: float = 0.0,
    r_shoe_angle: float = 0.0,
    ground_y: float = 0.0,
    facing: int = 1,
    scale: float = 1.0,
    breath: float = 0.0,
    elbow_back: bool = True,
    band_flutter: float = 0.0,
) -> Pose:
    f = float(facing)
    ta = torso_angle * f
    t_len = TORSO_LEN * scale * (1.0 + 0.025 * breath)
    n_len, hr = NECK_LEN * scale, HEAD_R_BASE * scale
    neck = (pelvis[0] + math.sin(ta) * t_len, pelvis[1] - math.cos(ta) * t_len)
    ha = (torso_angle + head_tilt) * f
    head = (neck[0] + math.sin(ha) * (n_len + hr * 0.85), neck[1] - math.cos(ha) * (n_len + hr * 0.85))
    l_sh = (neck[0] - 7.5 * scale * f, neck[1] + 9.0 * scale)
    r_sh = (neck[0] + 7.5 * scale * f, neck[1] + 9.0 * scale)
    l_hip = (pelvis[0] - 4.5 * scale * f, pelvis[1])
    r_hip = (pelvis[0] + 4.5 * scale * f, pelvis[1])
    l_knee, l_foot = solve_ik_prefer_dir(l_hip, l_foot_t, THIGH_LEN * scale, SHIN_LEN * scale, prefer_dx=f, prefer_dy=-0.16)
    r_knee, r_foot = solve_ik_prefer_dir(r_hip, r_foot_t, THIGH_LEN * scale, SHIN_LEN * scale, prefer_dx=f, prefer_dy=-0.16)
    e_dx = -f if elbow_back else f
    l_elbow, l_hand = solve_ik_prefer_dir(l_sh, l_hand_t, UPPER_ARM_LEN * scale, FOREARM_LEN * scale, prefer_dx=e_dx, prefer_dy=0.58)
    r_elbow, r_hand = solve_ik_prefer_dir(r_sh, r_hand_t, UPPER_ARM_LEN * scale, FOREARM_LEN * scale, prefer_dx=e_dx, prefer_dy=0.58)
    return Pose(
        pelvis=pelvis, neck=neck, head=head,
        l_shoulder=l_sh, r_shoulder=r_sh,
        l_elbow=l_elbow, r_elbow=r_elbow,
        l_hand=l_hand, r_hand=r_hand,
        l_hip=l_hip, r_hip=r_hip,
        l_knee=l_knee, r_knee=r_knee,
        l_foot=l_foot, r_foot=r_foot,
        l_shoe_angle=l_shoe_angle,
        r_shoe_angle=r_shoe_angle,
        ground_y=ground_y,
        facing=facing, scale=scale, head_r=hr,
        torso_angle=torso_angle,
        band_flutter=band_flutter,
        band_speed=0.25,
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
        l_shoe_angle=lerp(a.l_shoe_angle, b.l_shoe_angle, w),
        r_shoe_angle=lerp(a.r_shoe_angle, b.r_shoe_angle, w),
        ground_y=lerp(a.ground_y, b.ground_y, w),
        facing=b.facing if w > 0.5 else a.facing,
        scale=lerp(a.scale, b.scale, w),
        head_r=lerp(a.head_r, b.head_r, w),
        torso_angle=lerp(a.torso_angle, b.torso_angle, w),
        band_flutter=lerp(a.band_flutter, b.band_flutter, w),
        band_speed=lerp(a.band_speed, b.band_speed, w),
        strain_alpha=lerp(a.strain_alpha, b.strain_alpha, w),
        strain_phase=lerp(a.strain_phase, b.strain_phase, w),
        gold_aura=lerp(a.gold_aura, b.gold_aura, w),
        cyan_aura=lerp(a.cyan_aura, b.cyan_aura, w),
        sweat_drops=b.sweat_drops if w > 0.5 else a.sweat_drops,
        dust_puffs=b.dust_puffs if w > 0.5 else a.dust_puffs,
    )


def pose_crouch_start(x: float, ground_y: float, scale: float = 1.0, t: float = 0.0) -> Pose:
    pelvis = (x - 26.0 * scale, ground_y - 78.0 * scale + math.sin(t * 2.8) * 1.4)
    return build_pose_ik(
        pelvis=pelvis,
        torso_angle=0.86,
        head_tilt=-0.42,
        l_foot_t=(x - 74.0 * scale, ground_y - 5.0 * scale),
        r_foot_t=(x - 28.0 * scale, ground_y - 5.0 * scale),
        l_hand_t=(x + 38.0 * scale, ground_y - 2.0 * scale),
        r_hand_t=(x + 52.0 * scale, ground_y - 2.0 * scale),
        l_shoe_angle=math.radians(38.0),
        r_shoe_angle=math.radians(28.0),
        ground_y=ground_y,
        facing=1,
        scale=scale,
        band_flutter=0.18,
    )


def pose_trip_skid(world_x: float, ground_y: float, scale: float = 1.0, t: float = 0.0) -> Pose:
    pelvis = (world_x - 22.0 * scale, ground_y - 54.0 * scale)
    p = build_pose_ik(
        pelvis=pelvis,
        torso_angle=1.08,
        head_tilt=0.16,
        l_foot_t=(world_x - 86.0 * scale, ground_y - 16.0 * scale),
        r_foot_t=(world_x - 42.0 * scale, ground_y - 6.0 * scale),
        l_hand_t=(world_x + 56.0 * scale, ground_y - 4.0 * scale),
        r_hand_t=(world_x + 76.0 * scale, ground_y - 4.0 * scale),
        l_shoe_angle=math.radians(48.0),
        r_shoe_angle=math.radians(34.0),
        ground_y=ground_y,
        facing=1,
        scale=scale,
        band_flutter=0.75,
    )
    p.dust_puffs = [
        ((world_x + 42.0 * scale, ground_y - 6.0 * scale), 14.0 * scale, 0.50),
        ((world_x - 18.0 * scale, ground_y - 5.0 * scale), 11.0 * scale, 0.36),
    ]
    return p


def pose_push_up_recover(world_x: float, ground_y: float, scale: float = 1.0, t: float = 0.0) -> Pose:
    pelvis = (world_x - 8.0 * scale, ground_y - 84.0 * scale)
    return build_pose_ik(
        pelvis=pelvis,
        torso_angle=0.58,
        head_tilt=-0.18,
        l_foot_t=(world_x - 52.0 * scale, ground_y - 5.0 * scale),
        r_foot_t=(world_x + 18.0 * scale, ground_y - 5.0 * scale),
        l_hand_t=(world_x + 28.0 * scale, ground_y - 44.0 * scale),
        r_hand_t=(world_x + 44.0 * scale, ground_y - 26.0 * scale),
        l_shoe_angle=math.radians(28.0),
        r_shoe_angle=0.0,
        ground_y=ground_y,
        facing=1,
        scale=scale,
        band_flutter=0.35,
    )


def pose_slump_sit(world_x: float, ground_y: float, scale: float = 1.0, head_lift: float = 0.0, t: float = 0.0) -> Pose:
    pelvis = (world_x, ground_y - 18.0 * scale)
    return build_pose_ik(
        pelvis=pelvis,
        torso_angle=lerp(0.32, 0.14, head_lift),
        head_tilt=lerp(0.58, -0.18, head_lift),
        l_foot_t=(world_x + 58.0 * scale, ground_y - 5.0 * scale),
        r_foot_t=(world_x + 72.0 * scale, ground_y - 5.0 * scale),
        l_hand_t=(world_x + 48.0 * scale, ground_y - 52.0 * scale),
        r_hand_t=(world_x + 58.0 * scale, ground_y - 46.0 * scale),
        ground_y=ground_y,
        facing=1,
        scale=scale,
        elbow_back=False,
        band_flutter=0.14,
    )


def pose_stand_idle(world_x: float, ground_y: float, scale: float = 1.0, facing: int = 1, arms_crossed: bool = False, head_tilt: float = 0.0, t: float = 0.0) -> Pose:
    f = float(facing)
    breath = math.sin(t * 2.1)
    pelvis = (world_x, ground_y - (THIGH_LEN + SHIN_LEN - 5.0) * scale + breath * 1.3)
    if arms_crossed:
        lh = (world_x + 22.0 * scale * f, pelvis[1] - 50.0 * scale)
        rh = (world_x - 16.0 * scale * f, pelvis[1] - 44.0 * scale)
    else:
        lh = (world_x - 24.0 * scale * f, pelvis[1] + 10.0 * scale)
        rh = (world_x + 22.0 * scale * f, pelvis[1] + 10.0 * scale)
    return build_pose_ik(
        pelvis=pelvis,
        torso_angle=-0.03 if arms_crossed else 0.02,
        head_tilt=head_tilt,
        l_foot_t=(world_x - 16.0 * scale * f, ground_y - 5.0 * scale),
        r_foot_t=(world_x + 16.0 * scale * f, ground_y - 5.0 * scale),
        l_hand_t=lh,
        r_hand_t=rh,
        ground_y=ground_y,
        facing=facing,
        scale=scale,
        breath=breath,
        band_flutter=0.26,
    )


# ---------------------------------------------------------------------------
# Tapered Athletic Renderer + Rotated Shoes + Smooth Ribbon + Clean Reflection
# ---------------------------------------------------------------------------

def _tapered_limb(draw: ImageDraw.ImageDraw, p0: Vec2, p1: Vec2, w0: float, w1: float, color: Tuple[int, ...]) -> None:
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    d = math.hypot(dx, dy)
    if d < 1e-3:
        r = max(w0, w1) * 0.5
        draw.ellipse([p0[0] - r, p0[1] - r, p0[0] + r, p0[1] + r], fill=color)
        return
    nx, ny = -dy / d, dx / d
    r0, r1 = w0 * 0.5, w1 * 0.5
    draw.polygon([
        (p0[0] + nx * r0, p0[1] + ny * r0),
        (p1[0] + nx * r1, p1[1] + ny * r1),
        (p1[0] - nx * r1, p1[1] - ny * r1),
        (p0[0] - nx * r0, p0[1] - ny * r0),
    ], fill=color)
    draw.ellipse([p0[0] - r0, p0[1] - r0, p0[0] + r0, p0[1] + r0], fill=color)
    draw.ellipse([p1[0] - r1, p1[1] - r1, p1[0] + r1, p1[1] + r1], fill=color)


def _draw_shoe_rotated(
    draw: ImageDraw.ImageDraw,
    ankle: Vec2,
    shoe_angle: float,
    facing: int,
    size: float,
    shoe_col: Tuple[int, ...],
    sole_col: Tuple[int, ...],
) -> None:
    f = float(facing)
    ang = shoe_angle * f
    ca, sa = math.cos(ang), math.sin(ang)

    def _rot(lx: float, ly: float) -> Vec2:
        rx = lx * f
        return (ankle[0] + rx * ca - ly * sa, ankle[1] + rx * sa + ly * ca)

    poly = [
        _rot(-7.0 * size, -2.5 * size),
        _rot(4.0 * size, -8.5 * size),
        _rot(18.5 * size, 0.5 * size),
        _rot(16.0 * size, 5.2 * size),
        _rot(-7.5 * size, 5.2 * size),
    ]
    draw.polygon(poly, fill=shoe_col)
    draw.line([_rot(-7.5 * size, 5.2 * size), _rot(16.5 * size, 5.2 * size)], fill=sole_col, width=max(2, int(round(3.4 * size))))


def _draw_smooth_ribbon(
    draw: ImageDraw.ImageDraw,
    anchor: Vec2,
    facing: int,
    scale_px: float,
    bh: float,
    flutter: float,
    speed: float,
    color: Tuple[int, ...],
    t: float,
) -> None:
    f = float(facing)
    base_w = max(2.2, bh * 0.68)
    for idx, y_off in enumerate((-2.8, 3.2)):
        pts: List[Vec2] = [anchor]
        segs = 4
        seg_len = (10.5 + 4.0 * speed + idx * 1.4) * scale_px
        for s in range(1, segs + 1):
            frac = s / float(segs)
            wave = math.sin(t * 14.0 - s * 1.05 + idx * 1.3) * (3.5 + 7.5 * flutter) * frac * scale_px
            droop = (1.0 - speed * 0.65) * 6.5 * frac * frac * scale_px
            pts.append((
                anchor[0] - f * seg_len * s,
                anchor[1] + y_off * scale_px + wave + droop,
            ))
        for s in range(len(pts) - 1):
            w0 = base_w * (1.0 - s * 0.14)
            w1 = base_w * (1.0 - (s + 1) * 0.18)
            _tapered_limb(draw, pts[s], pts[s + 1], max(1.2, w0), max(1.0, w1), color)


def _draw_styled_character(
    draw: ImageDraw.ImageDraw,
    pts: dict,
    stroke: float,
    head_r: float,
    scale_px: float,
    facing: int,
    style: Dict,
    alpha: int,
    pose: Pose,
    t: float,
    is_ghost: bool = False,
    ghost_override: Optional[Tuple[int, int, int]] = None,
) -> None:
    body = (*((ghost_override if is_ghost and ghost_override else style["body"])), alpha)
    far_body = (int(body[0] * 0.78), int(body[1] * 0.82), int(body[2] * 0.86), alpha)
    jersey = (*((ghost_override if is_ghost and ghost_override else style["jersey"])), alpha)
    stripe = (*((GOLD_BRIGHT if is_ghost and ghost_override == GOLD else style["jersey_stripe"])), alpha)
    shorts = (*((ghost_override if is_ghost and ghost_override else style["shorts"])), alpha)
    shoe = (*((ghost_override if is_ghost and ghost_override else style["shoe"])), alpha)
    sole = (*((GOLD_BRIGHT if is_ghost and ghost_override == GOLD else CYAN)), alpha)

    # Far arm & leg
    _tapered_limb(draw, pts["l_shoulder"], pts["l_elbow"], stroke * 0.88, stroke * 0.72, far_body)
    _tapered_limb(draw, pts["l_elbow"], pts["l_hand"], stroke * 0.72, stroke * 0.56, far_body)
    _tapered_limb(draw, pts["l_hip"], pts["l_knee"], stroke * 1.12, stroke * 0.86, far_body)
    _tapered_limb(draw, pts["l_knee"], pts["l_foot"], stroke * 0.86, stroke * 0.62, far_body)
    _tapered_limb(draw, pts["l_hip"], lerp2(pts["l_hip"], pts["l_knee"], 0.42), stroke * 1.32, stroke * 1.15, shorts)
    _draw_shoe_rotated(draw, pts["l_foot"], pose.l_shoe_angle, facing, scale_px, shoe, sole)

    # V-torso + singlet + shorts
    pel, nk = pts["pelvis"], pts["neck"]
    dx, dy = nk[0] - pel[0], nk[1] - pel[1]
    d = max(1e-3, math.hypot(dx, dy))
    nx, ny = -dy / d, dx / d
    _tapered_limb(draw, nk, pts["head"], stroke * 0.70, stroke * 0.64, body)
    sh_h, wa_h = stroke * 1.18, stroke * 0.76
    draw.polygon([
        (nk[0] + nx * sh_h, nk[1] + ny * sh_h),
        (nk[0] - nx * sh_h, nk[1] - ny * sh_h),
        (pel[0] - nx * wa_h, pel[1] - ny * wa_h),
        (pel[0] + nx * wa_h, pel[1] + ny * wa_h),
    ], fill=jersey)
    s_top, s_bot = lerp2(nk, pel, 0.22), lerp2(nk, pel, 0.68)
    draw.line([
        (s_top[0] - nx * sh_h * 0.82, s_top[1] - ny * sh_h * 0.82),
        (s_bot[0] + nx * wa_h * 0.84, s_bot[1] + ny * wa_h * 0.84),
    ], fill=stripe, width=max(2, int(round(stroke * 0.34))))
    _tapered_limb(draw, pel, lerp2(pel, nk, 0.20), stroke * 1.48, stroke * 1.32, shorts)

    # Head + visor / smooth ribbon headband
    hc = pts["head"]
    draw.ellipse([hc[0] - head_r, hc[1] - head_r, hc[0] + head_r, hc[1] + head_r], fill=body)
    f = float(facing)
    if style.get("visor") and not is_ghost:
        vy = hc[1] - head_r * 0.14
        vh = max(3.0, head_r * 0.26)
        vx0 = hc[0] + (head_r * 0.05 if f > 0 else -head_r * 1.02)
        vx1 = hc[0] + (head_r * 1.02 if f > 0 else -head_r * 0.05)
        draw.rounded_rectangle([vx0, vy - vh * 0.5, vx1, vy + vh * 0.5], radius=vh * 0.4, fill=(*style["visor"], alpha))
    if style.get("headband"):
        hb_rgb = (GOLD_BRIGHT if is_ghost and ghost_override == GOLD else (CYAN if is_ghost else style["headband"]))
        hbc = (*hb_rgb, alpha)
        by = hc[1] - head_r * 0.30
        bh = max(3.0, head_r * 0.24)
        draw.rounded_rectangle([hc[0] - head_r * 1.04, by - bh * 0.5, hc[0] + head_r * 1.04, by + bh * 0.5], radius=bh * 0.45, fill=hbc)
        _draw_smooth_ribbon(draw, (hc[0] - head_r * 0.94 * f, by), facing, scale_px, bh, pose.band_flutter, pose.band_speed, hbc, t)

    # Near leg & arm
    _tapered_limb(draw, pts["r_hip"], pts["r_knee"], stroke * 1.15, stroke * 0.88, body)
    _tapered_limb(draw, pts["r_knee"], pts["r_foot"], stroke * 0.88, stroke * 0.64, body)
    _tapered_limb(draw, pts["r_hip"], lerp2(pts["r_hip"], pts["r_knee"], 0.42), stroke * 1.35, stroke * 1.18, shorts)
    _draw_shoe_rotated(draw, pts["r_foot"], pose.r_shoe_angle, facing, scale_px, shoe, sole)

    _tapered_limb(draw, pts["r_shoulder"], pts["r_elbow"], stroke * 0.90, stroke * 0.74, body)
    _tapered_limb(draw, pts["r_elbow"], pts["r_hand"], stroke * 0.74, stroke * 0.58, body)
    if style.get("wristband") and not is_ghost:
        _tapered_limb(draw, lerp2(pts["r_elbow"], pts["r_hand"], 0.82), pts["r_hand"], stroke * 0.80, stroke * 0.76, (*style["wristband"], alpha))


def render_runner(
    canvas: Image.Image,
    pose: Pose,
    w2s,
    zoom: float,
    style: Dict = HERO_STYLE,
    alpha: float = 1.0,
    is_ghost: bool = False,
    ghost_override: Optional[Tuple[int, int, int]] = None,
    with_reflection: bool = True,
    t: float = 0.0,
) -> None:
    if alpha <= 0.01:
        return
    joints = {
        "pelvis": pose.pelvis, "neck": pose.neck, "head": pose.head,
        "l_shoulder": pose.l_shoulder, "r_shoulder": pose.r_shoulder,
        "l_elbow": pose.l_elbow, "r_elbow": pose.r_elbow,
        "l_hand": pose.l_hand, "r_hand": pose.r_hand,
        "l_hip": pose.l_hip, "r_hip": pose.r_hip,
        "l_knee": pose.l_knee, "r_knee": pose.r_knee,
        "l_foot": pose.l_foot, "r_foot": pose.r_foot,
    }
    spts = {k: w2s(v) for k, v in joints.items()}
    stroke_px = max(2.0, STICK_STROKE * pose.scale * zoom)
    head_r_px = max(3.0, pose.head_r * zoom)
    scale_px = pose.scale * zoom

    xs = [p[0] for p in spts.values()]
    ys = [p[1] for p in spts.values()]
    pad = max(66.0, (head_r_px + stroke_px) * 2.8)
    x0 = max(0, int(math.floor(min(xs) - pad)))
    y0 = max(0, int(math.floor(min(ys) - pad)))
    x1 = min(canvas.size[0], int(math.ceil(max(xs) + pad)))
    y1 = min(canvas.size[1], int(math.ceil(max(ys) + pad)))
    lw, lh = x1 - x0, y1 - y0
    if lw < 2 or lh < 2:
        return

    if pose.dust_puffs and not is_ghost:
        dd = ImageDraw.Draw(canvas, "RGBA")
        for dpos, dr, da in pose.dust_puffs:
            sx, sy = w2s(dpos)
            r_px = max(2.0, dr * zoom)
            col = GOLD_BRIGHT if pose.gold_aura > 0.4 else (130, 220, 212)
            dd.ellipse([sx - r_px, sy - r_px * 0.65, sx + r_px, sy + r_px * 0.65], fill=(*col, int(da * alpha * 140)))

    aura_val = max(pose.gold_aura, pose.cyan_aura)
    if aura_val > 0.02:
        aura_col = GOLD if pose.gold_aura >= pose.cyan_aura else CYAN
        aura_hi = GOLD_BRIGHT if pose.gold_aura >= pose.cyan_aura else (200, 255, 252)
        gs = 0.42
        gw, gh = max(8, int(lw * gs)), max(8, int(lh * gs))
        gimg = Image.new("RGBA", (gw, gh), (0, 0, 0, 0))
        gd = ImageDraw.Draw(gimg)
        gpts = {k: ((p[0] - x0) * gs, (p[1] - y0) * gs) for k, p in spts.items()}
        ga = int(clamp(aura_val) * 200)
        for ak, bk in (("l_hip", "l_knee"), ("l_knee", "l_foot"), ("r_hip", "r_knee"), ("r_knee", "r_foot"),
                       ("pelvis", "neck"), ("l_shoulder", "l_elbow"), ("l_elbow", "l_hand"), ("r_shoulder", "r_elbow"), ("r_elbow", "r_hand")):
            _tapered_limb(gd, gpts[ak], gpts[bk], stroke_px * gs * 2.4, stroke_px * gs * 2.1, (*aura_col, ga))
        hc = gpts["head"]
        hr = head_r_px * gs * 1.45
        gd.ellipse([hc[0] - hr, hc[1] - hr, hc[0] + hr, hc[1] + hr], fill=(*aura_hi, int(ga * 0.85)))
        gimg = gimg.filter(ImageFilter.GaussianBlur(radius=max(2.0, stroke_px * 0.48)))
        gf = gimg.resize((lw, lh), Image.Resampling.BILINEAR)
        canvas.paste(gf, (x0, y0), gf)

    ss = 2 if (lw * lh < 420_000) else 1
    layer = Image.new("RGBA", (lw * ss, lh * ss), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    lpts = {k: ((p[0] - x0) * ss, (p[1] - y0) * ss) for k, p in spts.items()}
    a_byte = int(clamp(alpha) * 255)

    _draw_styled_character(
        draw, lpts, stroke_px * ss, head_r_px * ss, scale_px * ss,
        pose.facing, style, a_byte, pose, t,
        is_ghost=is_ghost, ghost_override=ghost_override,
    )

    if pose.strain_alpha > 0.02:
        sa = int(clamp(pose.strain_alpha) * 225)
        lw_s = max(2, int(round(3.5 * scale_px * ss)))
        pulse = 0.82 + 0.26 * math.sin(pose.strain_phase)
        for key in ("l_knee", "r_knee"):
            kx, ky = lpts[key]
            for deg in (-52, -16, 18, 52, 162, 198):
                ang = math.radians(deg)
                r0 = 15.0 * pulse * scale_px * ss
                r1 = 29.0 * pulse * scale_px * ss
                draw.line([(kx + math.cos(ang) * r0, ky + math.sin(ang) * r0),
                           (kx + math.cos(ang) * r1, ky + math.sin(ang) * r1)],
                          fill=(*CORAL_RED, sa), width=lw_s)

    for sw_pos, sw_sz in pose.sweat_drops:
        sp = w2s(sw_pos)
        sx = (sp[0] - x0) * ss
        sy = (sp[1] - y0) * ss
        sr = max(2.0, sw_sz * zoom * ss)
        draw.ellipse([sx - sr * 0.65, sy - sr * 0.65, sx + sr * 0.65, sy + sr * 0.65], fill=(*CYAN, int(a_byte * 0.78)))

    if ss > 1:
        layer = layer.resize((lw, lh), Image.Resampling.LANCZOS)

    if with_reflection:
        gy_s = w2s((0.0, pose.ground_y))[1]
        ref_h_out = max(12, int(min(lh * 0.34, 88 * zoom)))
        rw_s, rh_s = max(8, int(lw * 0.35)), max(8, int(ref_h_out * 0.5))
        ref_small = layer.resize((rw_s, max(rh_s, int(lh * 0.35))), Image.Resampling.BILINEAR).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        ref_small = ref_small.crop((0, 0, rw_s, rh_s))
        ra = ref_small.split()[3]
        arr_a = np.array(ra, dtype=np.float32)
        fade = np.linspace(0.24, 0.0, arr_a.shape[0], dtype=np.float32)[:, None]
        new_a = Image.fromarray(np.clip(arr_a * fade, 0, 255).astype(np.uint8), mode="L")
        ref_small = Image.merge("RGBA", (*ref_small.split()[:3], new_a)).filter(ImageFilter.GaussianBlur(radius=1.6))
        ref_full = ref_small.resize((lw, ref_h_out), Image.Resampling.BILINEAR)
        ry_dest = int(round(gy_s + 2 * zoom))
        if ry_dest < canvas.size[1]:
            canvas.paste(ref_full, (x0, ry_dest), ref_full)

    canvas.paste(layer, (x0, y0), layer)
