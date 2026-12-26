"""2-bone IK stickman rig, pose library, secondary motion, and crisp anti-aliased renderer."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import List, Optional, Tuple

from PIL import Image, ImageDraw, ImageFilter

from config import (
    INK,
    LINE_GREY,
    RED,
    GOLD,
    GOLD_BRIGHT,
    STICK_STROKE,
    HEAD_R_BASE,
    NECK_LEN,
    TORSO_LEN,
    THIGH_LEN,
    SHIN_LEN,
    UPPER_ARM_LEN,
    FOREARM_LEN,
)
from easing import (
    Vec2,
    clamp,
    lerp,
    lerp2,
    solve_ik_prefer_dir,
    ease_in_out_sine,
    ease_out_cubic,
    ease_out_back,
)


@dataclass
class Pose:
    """World-space stickman skeleton with exact joint positions."""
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
    head_r: float = HEAD_R_BASE
    tie_sway: float = 0.0
    band_flutter: float = 0.0
    band_vel: Vec2 = (0.0, 0.0)
    # Effects
    strain_alpha: float = 0.0       # red comic ticks around knees
    strain_phase: float = 0.0
    gold_progress: float = 0.0      # 0..1 glow climbing from feet up through arms
    gold_intensity: float = 0.0     # overall alpha multiplier for gold aura
    sweat_drops: List[Tuple[Vec2, float]] = field(default_factory=list)  # (world_pos, size)
    is_mocking: bool = False


def build_pose_from_targets(
    pelvis: Vec2,
    torso_angle: float,
    head_tilt: float,
    l_foot_target: Vec2,
    r_foot_target: Vec2,
    l_hand_target: Vec2,
    r_hand_target: Vec2,
    facing: int = 1,
    scale: float = 1.0,
    breath: float = 0.0,
    elbow_prefer_back: bool = True,
    knee_prefer_fwd: bool = True,
    shoulder_drop: float = 0.0,
    tie_sway: float = 0.0,
    band_flutter: float = 0.0,
    band_vel: Vec2 = (0.0, 0.0),
) -> Pose:
    """Build a complete anatomically clean Pose from pelvis, torso tilt, and IK targets.

    torso_angle: radians from straight up (0 = upright, positive leans forward in `facing` dir).
    head_tilt: extra radians relative to torso.
    """
    f = float(facing)
    ta = torso_angle * f
    up_x = math.sin(ta)
    up_y = -math.cos(ta)

    t_len = TORSO_LEN * scale * (1.0 + 0.025 * breath)
    n_len = NECK_LEN * scale
    hr = HEAD_R_BASE * scale

    chest = (pelvis[0] + up_x * t_len * 0.78, pelvis[1] + up_y * t_len * 0.78)
    neck = (pelvis[0] + up_x * t_len, pelvis[1] + up_y * t_len)
    ha = (torso_angle + head_tilt) * f
    head = (
        neck[0] + math.sin(ha) * (n_len + hr * 0.85),
        neck[1] - math.cos(ha) * (n_len + hr * 0.85),
    )

    sh_drop = shoulder_drop * scale
    sh_off = 8.0 * scale
    l_shoulder = (neck[0] - sh_off * f, neck[1] + 8.0 * scale + sh_drop)
    r_shoulder = (neck[0] + sh_off * f, neck[1] + 8.0 * scale + sh_drop)

    hip_off = 5.0 * scale
    l_hip = (pelvis[0] - hip_off * f, pelvis[1])
    r_hip = (pelvis[0] + hip_off * f, pelvis[1])

    # Knee bends forward (+facing), elbow bends backward (-facing) unless overridden
    k_dir = f if knee_prefer_fwd else -f
    e_dir = -f if elbow_prefer_back else f

    thigh = THIGH_LEN * scale
    shin = SHIN_LEN * scale
    ua = UPPER_ARM_LEN * scale
    fa = FOREARM_LEN * scale

    l_knee, l_foot = solve_ik_prefer_dir(l_hip, l_foot_target, thigh, shin, prefer_dx=k_dir, prefer_dy=-0.15)
    r_knee, r_foot = solve_ik_prefer_dir(r_hip, r_foot_target, thigh, shin, prefer_dx=k_dir, prefer_dy=-0.15)

    l_elbow, l_hand = solve_ik_prefer_dir(l_shoulder, l_hand_target, ua, fa, prefer_dx=e_dir, prefer_dy=0.45)
    r_elbow, r_hand = solve_ik_prefer_dir(r_shoulder, r_hand_target, ua, fa, prefer_dx=e_dir, prefer_dy=0.45)

    return Pose(
        pelvis=pelvis,
        chest=chest,
        neck=neck,
        head=head,
        l_shoulder=l_shoulder,
        r_shoulder=r_shoulder,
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
        head_r=hr,
        tie_sway=tie_sway,
        band_flutter=band_flutter,
        band_vel=band_vel,
    )


def blend_poses(a: Pose, b: Pose, w: float) -> Pose:
    """Smoothly blend two poses (joint positions linearly after easing w)."""
    w = clamp(w)
    return Pose(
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
        head_r=lerp(a.head_r, b.head_r, w),
        tie_sway=lerp(a.tie_sway, b.tie_sway, w),
        band_flutter=lerp(a.band_flutter, b.band_flutter, w),
        band_vel=lerp2(a.band_vel, b.band_vel, w),
        strain_alpha=lerp(a.strain_alpha, b.strain_alpha, w),
        strain_phase=lerp(a.strain_phase, b.strain_phase, w),
        gold_progress=lerp(a.gold_progress, b.gold_progress, w),
        gold_intensity=lerp(a.gold_intensity, b.gold_intensity, w),
        sweat_drops=b.sweat_drops if w > 0.5 else a.sweat_drops,
    )


# ---------------------------------------------------------------------------
# Reusable Pose Library
# ---------------------------------------------------------------------------

def pose_idle(ground_x: float, ground_y: float, facing: int = 1, scale: float = 1.0, t: float = 0.0, head_tilt: float = 0.0) -> Pose:
    f = float(facing)
    breath = math.sin(t * 2.2)
    pelvis = (ground_x, ground_y - (THIGH_LEN + SHIN_LEN - 6.0) * scale + breath * 1.5)
    return build_pose_from_targets(
        pelvis=pelvis,
        torso_angle=0.03,
        head_tilt=head_tilt,
        l_foot_target=(ground_x - 16.0 * scale * f, ground_y),
        r_foot_target=(ground_x + 16.0 * scale * f, ground_y),
        l_hand_target=(ground_x - 28.0 * scale * f, pelvis[1] + 6.0 * scale),
        r_hand_target=(ground_x + 26.0 * scale * f, pelvis[1] + 8.0 * scale),
        facing=facing,
        scale=scale,
        breath=breath,
        tie_sway=math.sin(t * 1.8) * 0.08,
        band_flutter=math.sin(t * 5.2) * 0.16,
    )


def pose_look_up(ground_x: float, ground_y: float, facing: int = 1, scale: float = 1.0, t: float = 0.0) -> Pose:
    f = float(facing)
    breath = math.sin(t * 1.9)
    pelvis = (ground_x, ground_y - (THIGH_LEN + SHIN_LEN - 6.0) * scale)
    return build_pose_from_targets(
        pelvis=pelvis,
        torso_angle=-0.08,
        head_tilt=-0.48,
        l_foot_target=(ground_x - 18.0 * scale * f, ground_y),
        r_foot_target=(ground_x + 18.0 * scale * f, ground_y),
        l_hand_target=(ground_x - 30.0 * scale * f, pelvis[1] + 4.0 * scale),
        r_hand_target=(ground_x + 22.0 * scale * f, pelvis[1] + 10.0 * scale),
        facing=facing,
        scale=scale,
        breath=breath,
        tie_sway=math.sin(t * 1.6) * 0.06,
        band_flutter=math.sin(t * 4.5) * 0.14,
    )


def pose_press_button(ground_x: float, ground_y: float, facing: int = -1, scale: float = 1.0, reach: float = 1.0) -> Pose:
    f = float(facing)
    pelvis = (ground_x, ground_y - (THIGH_LEN + SHIN_LEN - 6.0) * scale)
    r_target = (
        ground_x + lerp(28.0, 86.0, reach) * scale * f,
        pelvis[1] - lerp(0.0, 62.0, reach) * scale,
    )
    return build_pose_from_targets(
        pelvis=pelvis,
        torso_angle=0.06 * reach,
        head_tilt=0.05,
        l_foot_target=(ground_x - 18.0 * scale * f, ground_y),
        r_foot_target=(ground_x + 20.0 * scale * f, ground_y),
        l_hand_target=(ground_x - 24.0 * scale * f, pelvis[1] + 10.0 * scale),
        r_hand_target=r_target,
        facing=facing,
        scale=scale,
    )


def pose_smug_salute(ground_x: float, ground_y: float, facing: int = 1, scale: float = 1.0, salute: float = 1.0, t: float = 0.0) -> Pose:
    f = float(facing)
    pelvis = (ground_x, ground_y - (THIGH_LEN + SHIN_LEN - 6.0) * scale)
    head_pos_est = (ground_x + 4.0 * f * scale, pelvis[1] - 122.0 * scale)
    r_hand = lerp2(
        (ground_x + 26.0 * f * scale, pelvis[1] + 4.0 * scale),
        (head_pos_est[0] + 28.0 * f * scale, head_pos_est[1] - 4.0 * scale),
        salute,
    )
    return build_pose_from_targets(
        pelvis=pelvis,
        torso_angle=-0.05 * salute,
        head_tilt=-0.10 * salute,
        l_foot_target=(ground_x - 20.0 * scale * f, ground_y),
        r_foot_target=(ground_x + 22.0 * scale * f, ground_y),
        l_hand_target=(ground_x - 24.0 * scale * f, pelvis[1] - 6.0 * scale),  # hand on hip
        r_hand_target=r_hand,
        facing=facing,
        scale=scale,
        elbow_prefer_back=False,
        tie_sway=math.sin(t * 2.5) * 0.14,
    )


def pose_lean_crossed_arms(ground_x: float, ground_y: float, facing: int = 1, scale: float = 1.0, t: float = 0.0, tap_foot: bool = True) -> Pose:
    f = float(facing)
    pelvis = (ground_x - 8.0 * f * scale, ground_y - (THIGH_LEN + SHIN_LEN - 8.0) * scale)
    tap = max(0.0, math.sin(t * 7.0)) * 12.0 * scale if tap_foot else 0.0
    chest_y = pelvis[1] - 58.0 * scale
    return build_pose_from_targets(
        pelvis=pelvis,
        torso_angle=-0.14,
        head_tilt=0.05,
        l_foot_target=(ground_x - 18.0 * scale * f, ground_y),
        r_foot_target=(ground_x + 28.0 * scale * f, ground_y - tap),
        l_hand_target=(pelvis[0] + 22.0 * scale * f, chest_y + 10.0 * scale),
        r_hand_target=(pelvis[0] - 14.0 * scale * f, chest_y + 16.0 * scale),
        facing=facing,
        scale=scale,
        elbow_prefer_back=True,
        tie_sway=math.sin(t * 3.2) * 0.10,
    )


def pose_shoulder_roll(ground_x: float, ground_y: float, facing: int = 1, scale: float = 1.0, u: float = 0.0) -> Pose:
    f = float(facing)
    roll = math.sin(u * math.pi * 2.0)
    pelvis = (ground_x, ground_y - (THIGH_LEN + SHIN_LEN - 7.0) * scale)
    return build_pose_from_targets(
        pelvis=pelvis,
        torso_angle=0.08 + 0.04 * roll,
        head_tilt=0.14 - 0.1 * roll,
        l_foot_target=(ground_x - 20.0 * scale * f, ground_y),
        r_foot_target=(ground_x + 22.0 * scale * f, ground_y),
        l_hand_target=(ground_x - 32.0 * scale * f, pelvis[1] + 6.0 * scale - 10.0 * roll * scale),
        r_hand_target=(ground_x + 30.0 * scale * f, pelvis[1] + 6.0 * scale + 10.0 * roll * scale),
        facing=facing,
        scale=scale,
        shoulder_drop=-6.0 * roll,
        band_flutter=0.35 + 0.25 * abs(roll),
    )


def pose_tie_headband(ground_x: float, ground_y: float, facing: int = 1, scale: float = 1.0, u: float = 0.0) -> Pose:
    f = float(facing)
    pelvis = (ground_x, ground_y - (THIGH_LEN + SHIN_LEN - 7.0) * scale)
    back_head = (ground_x - 22.0 * f * scale, pelvis[1] - 118.0 * scale)
    pull = math.sin(u * math.pi)
    return build_pose_from_targets(
        pelvis=pelvis,
        torso_angle=0.08,
        head_tilt=0.12,
        l_foot_target=(ground_x - 20.0 * scale * f, ground_y),
        r_foot_target=(ground_x + 24.0 * scale * f, ground_y),
        l_hand_target=(back_head[0] - (8.0 + 18.0 * pull) * f * scale, back_head[1] + 4.0 * scale),
        r_hand_target=(back_head[0] + (10.0 - 12.0 * pull) * f * scale, back_head[1] - 6.0 * scale),
        facing=facing,
        scale=scale,
        elbow_prefer_back=True,
        band_flutter=0.75 * pull + 0.2,
        band_vel=(-35.0 * f * pull, -12.0 * pull),
    )


def pose_climb_stairs(
    prev_foot: Vec2,
    next_foot: Vec2,
    phase: float,
    facing: int = 1,
    scale: float = 1.0,
    tired: float = 0.0,
    step_num: int = 0,
    t: float = 0.0,
) -> Pose:
    """IK-locked stair climbing pose with zero foot sliding.

    The planted foot stays locked at `prev_foot` while the swing foot arcs onto `next_foot`.
    """
    f = float(facing)
    u = clamp(phase)
    # Planted vs swing alternates per step
    swing_is_r = (step_num % 2 == 0)

    # Swing foot lifts sharply over the riser edge
    swing_x = lerp(prev_foot[0] - 26.0 * f, next_foot[0], ease_in_out_sine(u))
    lift = math.sin(u * math.pi) * (36.0 * scale)
    swing_y = lerp(prev_foot[1] + 37.5, next_foot[1], ease_out_cubic(u)) - lift
    swing_pos = (swing_x, swing_y)

    if swing_is_r:
        l_foot_t = prev_foot
        r_foot_t = swing_pos
    else:
        r_foot_t = prev_foot
        l_foot_t = swing_pos

    # Pelvis rises smoothly above midpoint of the two feet
    mid_x = lerp(prev_foot[0], next_foot[0], u * 0.65)
    mid_y = lerp(prev_foot[1], next_foot[1], u * 0.55)
    bob = math.sin(u * math.pi) * (8.0 * scale)
    pelvis = (
        mid_x - (10.0 + 8.0 * tired) * f * scale,
        mid_y - (THIGH_LEN + SHIN_LEN - 18.0 - 6.0 * tired) * scale - bob,
    )

    # Counter-phase arms for athletic climbing
    arm_swing = math.cos(u * math.pi) * 28.0 * scale
    sgn = 1.0 if swing_is_r else -1.0
    l_hand_t = (pelvis[0] + (18.0 * f + arm_swing * sgn * f), pelvis[1] - 26.0 * scale - 14.0 * tired * scale)
    r_hand_t = (pelvis[0] + (18.0 * f - arm_swing * sgn * f), pelvis[1] - 26.0 * scale - 14.0 * tired * scale)

    torso_lean = lerp(0.24, 0.44, tired)
    head_tilt = lerp(0.08, 0.30, tired)

    # Sweat drops when tired
    sweat: List[Tuple[Vec2, float]] = []
    if tired > 0.2:
        for k in range(2):
            st = (t * 1.9 + k * 0.55) % 1.0
            sx = pelvis[0] + (10.0 + st * 28.0) * f * scale
            sy = pelvis[1] - 125.0 * scale + st * st * 48.0 * scale
            sz = (1.0 - st) * 6.5 * scale
            if sz > 1.5:
                sweat.append(((sx, sy), sz))

    p = build_pose_from_targets(
        pelvis=pelvis,
        torso_angle=torso_lean,
        head_tilt=head_tilt,
        l_foot_target=l_foot_t,
        r_foot_target=r_foot_t,
        l_hand_target=l_hand_t,
        r_hand_target=r_hand_t,
        facing=facing,
        scale=scale,
        shoulder_drop=5.0 * tired,
        band_flutter=0.45 + 0.3 * math.sin(t * 9.0),
        band_vel=(-28.0 * f, 6.0),
    )
    p.sweat_drops = sweat
    return p


def pose_slip_kneel(step_pos: Vec2, facing: int = 1, scale: float = 1.0, slump: float = 1.0, t: float = 0.0) -> Pose:
    """Slip recovery: one knee on the tread, hands grabbing forward/down."""
    f = float(facing)
    pelvis = (step_pos[0] - 18.0 * f * scale, step_pos[1] - 58.0 * scale + 10.0 * (1.0 - slump) * scale)
    return build_pose_from_targets(
        pelvis=pelvis,
        torso_angle=0.58 * slump,
        head_tilt=0.42 * slump,
        l_foot_target=(step_pos[0] - 40.0 * f * scale, step_pos[1] + 22.0 * scale),
        r_foot_target=(step_pos[0] + 26.0 * f * scale, step_pos[1]),
        l_hand_target=(step_pos[0] + 40.0 * f * scale, step_pos[1] - 55.0 * scale),
        r_hand_target=(step_pos[0] + 28.0 * f * scale, step_pos[1] - 4.0 * scale),
        facing=facing,
        scale=scale,
        band_flutter=0.25 + 0.2 * math.sin(t * 7.0),
    )


def pose_hands_on_knees(ground_x: float, ground_y: float, facing: int = 1, scale: float = 1.0, t: float = 0.0) -> Pose:
    f = float(facing)
    heave = math.sin(t * 4.8) * 6.0 * scale
    pelvis = (ground_x, ground_y - (THIGH_LEN + SHIN_LEN - 20.0) * scale + heave * 0.4)
    return build_pose_from_targets(
        pelvis=pelvis,
        torso_angle=0.68,
        head_tilt=0.35,
        l_foot_target=(ground_x - 24.0 * f * scale, ground_y),
        r_foot_target=(ground_x + 26.0 * f * scale, ground_y),
        l_hand_target=(ground_x + 22.0 * f * scale, ground_y - 68.0 * scale),
        r_hand_target=(ground_x + 32.0 * f * scale, ground_y - 64.0 * scale),
        facing=facing,
        scale=scale,
        breath=math.sin(t * 4.8) * 2.2,
        shoulder_drop=7.0,
        band_flutter=0.18 + 0.1 * math.sin(t * 3.0),
    )


def pose_mock_wave(ground_x: float, ground_y: float, facing: int = 1, scale: float = 1.0, t: float = 0.0) -> Pose:
    f = float(facing)
    bounce = abs(math.sin((t - 22.0) * 6.2)) * 12.0 * scale
    pelvis = (ground_x, ground_y - (THIGH_LEN + SHIN_LEN - 8.0) * scale - bounce)
    wave = math.sin(t * 14.0) * 20.0 * scale
    p = build_pose_from_targets(
        pelvis=pelvis,
        torso_angle=-0.16,
        head_tilt=-0.28 + 0.10 * math.sin(t * 12.0),
        l_foot_target=(ground_x - 20.0 * f * scale, ground_y),
        r_foot_target=(ground_x + 22.0 * f * scale, ground_y),
        l_hand_target=(ground_x - 16.0 * f * scale, pelvis[1] - 42.0 * scale),  # holding belly
        r_hand_target=(ground_x + 68.0 * f * scale, pelvis[1] - 40.0 * scale + wave),
        facing=facing,
        scale=scale,
        tie_sway=math.sin(t * 10.0) * 0.25,
    )
    p.is_mocking = True
    return p


def pose_stumble(ground_x: float, ground_y: float, facing: int = 1, scale: float = 1.0, amt: float = 1.0) -> Pose:
    f = float(facing)
    pelvis = (ground_x - 12.0 * f * amt * scale, ground_y - (THIGH_LEN + SHIN_LEN - 14.0) * scale)
    return build_pose_from_targets(
        pelvis=pelvis,
        torso_angle=0.35 * amt,
        head_tilt=0.18 * amt,
        l_foot_target=(ground_x - 36.0 * f * scale, ground_y),
        r_foot_target=(ground_x + 18.0 * f * scale, ground_y),
        l_hand_target=(ground_x - 42.0 * f * scale, pelvis[1] - 60.0 * scale),
        r_hand_target=(ground_x + 58.0 * f * scale, pelvis[1] - 54.0 * scale),
        facing=facing,
        scale=scale,
        tie_sway=-0.35 * amt,
    )


def pose_wall_grab_tremble(
    wall_x: float,
    feet_y: float,
    hand_y: float,
    facing: int = 1,
    scale: float = 1.0,
    tremble: float = 0.0,
    t: float = 0.0,
) -> Pose:
    f = float(facing)
    jx = math.sin(t * 62.0) * 4.5 * tremble * scale
    jy = math.cos(t * 71.0) * 3.0 * tremble * scale
    pelvis = (wall_x - 28.0 * f * scale + jx * 0.5, feet_y - (THIGH_LEN + SHIN_LEN - 10.0) * scale)
    return build_pose_from_targets(
        pelvis=pelvis,
        torso_angle=0.12,
        head_tilt=-0.35,
        l_foot_target=(wall_x - 24.0 * f * scale, feet_y),
        r_foot_target=(wall_x - 4.0 * f * scale, feet_y - 10.0 * scale),
        l_hand_target=(wall_x - 8.0 * f * scale + jx, hand_y + jy),
        r_hand_target=(wall_x + 6.0 * f * scale - jx, hand_y - 8.0 * scale + jy),
        facing=facing,
        scale=scale,
        tie_sway=math.sin(t * 30.0) * 0.14 * tremble,
    )


def pose_slump_sit(ground_x: float, ground_y: float, facing: int = 1, scale: float = 1.0, t: float = 0.0) -> Pose:
    f = float(facing)
    pelvis = (ground_x, ground_y - 18.0 * scale)
    return build_pose_from_targets(
        pelvis=pelvis,
        torso_angle=0.28,
        head_tilt=0.62,
        l_foot_target=(ground_x + 56.0 * f * scale, ground_y),
        r_foot_target=(ground_x + 70.0 * f * scale, ground_y),
        l_hand_target=(ground_x + 48.0 * f * scale, ground_y - 54.0 * scale),
        r_hand_target=(ground_x + 56.0 * f * scale, ground_y - 48.0 * scale),
        facing=facing,
        scale=scale,
        elbow_prefer_back=False,
        shoulder_drop=8.0,
        tie_sway=0.04,
    )


def pose_wall_climb(
    pelvis: Vec2,
    l_hand_target: Vec2,
    r_hand_target: Vec2,
    l_foot_target: Vec2,
    r_foot_target: Vec2,
    scale: float = 1.0,
    t: float = 0.0,
) -> Pose:
    """Front-facing / 3/4 wall climb on fixed hold nubs with elbows bent cleanly outward."""
    return build_pose_from_targets(
        pelvis=pelvis,
        torso_angle=0.02 * math.sin(t * 6.0),
        head_tilt=-0.18,
        l_foot_target=l_foot_target,
        r_foot_target=r_foot_target,
        l_hand_target=l_hand_target,
        r_hand_target=r_hand_target,
        facing=1,
        scale=scale,
        elbow_prefer_back=True,
        knee_prefer_fwd=True,
        band_flutter=0.65 + 0.25 * math.sin(t * 10.0),
        band_vel=(-8.0, 26.0),
    )


def pose_kneel_reach_down(edge_x: float, top_y: float, facing: int = -1, scale: float = 1.0, reach_hand: Optional[Vec2] = None, t: float = 0.0) -> Pose:
    pelvis = (edge_x + 36.0 * scale, top_y - 52.0 * scale)
    rh = reach_hand if reach_hand is not None else (edge_x - 32.0 * scale, top_y + 72.0 * scale)
    return build_pose_from_targets(
        pelvis=pelvis,
        torso_angle=0.72,
        head_tilt=0.32,
        l_foot_target=(edge_x + 88.0 * scale, top_y),
        r_foot_target=(edge_x + 28.0 * scale, top_y),
        l_hand_target=(edge_x + 26.0 * scale, top_y - 6.0 * scale),
        r_hand_target=rh,
        facing=facing,
        scale=scale,
        elbow_prefer_back=False,
        band_flutter=0.25 + 0.12 * math.sin(t * 4.5),
    )


def pose_hang_reach_up(
    pelvis: Vec2,
    reach_hand: Vec2,
    head_tilt: float = -0.45,
    facing: int = 1,
    scale: float = 1.0,
    feet_y: float = 0.0,
    t: float = 0.0,
) -> Pose:
    return build_pose_from_targets(
        pelvis=pelvis,
        torso_angle=0.05,
        head_tilt=head_tilt,
        l_foot_target=(pelvis[0] - 18.0 * scale, feet_y),
        r_foot_target=(pelvis[0] + 18.0 * scale, feet_y - 8.0 * scale),
        l_hand_target=(pelvis[0] - 32.0 * scale, pelvis[1] - 42.0 * scale),
        r_hand_target=reach_hand,
        facing=facing,
        scale=scale,
        tie_sway=math.sin(t * 3.0) * 0.08,
    )


def pose_stand_shoulder_pat(ground_x: float, ground_y: float, partner_shoulder: Vec2, facing: int = 1, scale: float = 1.0, pat: float = 1.0, t: float = 0.0) -> Pose:
    f = float(facing)
    pelvis = (ground_x, ground_y - (THIGH_LEN + SHIN_LEN - 6.0) * scale)
    r_hand = lerp2(
        (ground_x + 26.0 * f * scale, pelvis[1] + 6.0 * scale),
        partner_shoulder,
        pat,
    )
    return build_pose_from_targets(
        pelvis=pelvis,
        torso_angle=0.04 * pat,
        head_tilt=-0.08,
        l_foot_target=(ground_x - 18.0 * f * scale, ground_y),
        r_foot_target=(ground_x + 18.0 * f * scale, ground_y),
        l_hand_target=(ground_x - 24.0 * f * scale, pelvis[1] + 6.0 * scale),
        r_hand_target=r_hand,
        facing=facing,
        scale=scale,
        tie_sway=math.sin(t * 1.6) * 0.06,
    )


# ---------------------------------------------------------------------------
# Crisp Anti-Aliased Local-BBox Character Renderer (with Local Gold Glow)
# ---------------------------------------------------------------------------

def _draw_capsule(draw: ImageDraw.ImageDraw, p0: Vec2, p1: Vec2, width: float, color: Tuple[int, ...]) -> None:
    r = width * 0.5
    draw.line([p0, p1], fill=color, width=max(1, int(round(width))))
    draw.ellipse([p0[0] - r, p0[1] - r, p0[0] + r, p0[1] + r], fill=color)
    draw.ellipse([p1[0] - r, p1[1] - r, p1[0] + r, p1[1] + r], fill=color)


def _draw_stick_skeleton(draw: ImageDraw.ImageDraw, pts: dict, stroke: float, head_r: float, color: Tuple[int, ...]) -> None:
    _draw_capsule(draw, pts["l_hip"], pts["l_knee"], stroke, color)
    _draw_capsule(draw, pts["l_knee"], pts["l_foot"], stroke, color)
    _draw_capsule(draw, pts["r_hip"], pts["r_knee"], stroke, color)
    _draw_capsule(draw, pts["r_knee"], pts["r_foot"], stroke, color)
    _draw_capsule(draw, pts["pelvis"], pts["neck"], stroke * 1.08, color)
    _draw_capsule(draw, pts["l_shoulder"], pts["l_elbow"], stroke * 0.92, color)
    _draw_capsule(draw, pts["l_elbow"], pts["l_hand"], stroke * 0.92, color)
    _draw_capsule(draw, pts["r_shoulder"], pts["r_elbow"], stroke * 0.92, color)
    _draw_capsule(draw, pts["r_elbow"], pts["r_hand"], stroke * 0.92, color)
    hc = pts["head"]
    draw.ellipse([hc[0] - head_r, hc[1] - head_r, hc[0] + head_r, hc[1] + head_r], fill=color)


def render_stickman(
    canvas: Image.Image,
    pose: Pose,
    world_to_screen,
    zoom: float,
    role: str = "B",
    t: float = 0.0,
) -> None:
    """Render a stickman onto an RGB canvas with 2x local supersampling for smooth curves."""
    joints = {
        "pelvis": pose.pelvis,
        "chest": pose.chest,
        "neck": pose.neck,
        "head": pose.head,
        "l_shoulder": pose.l_shoulder,
        "r_shoulder": pose.r_shoulder,
        "l_elbow": pose.l_elbow,
        "r_elbow": pose.r_elbow,
        "l_hand": pose.l_hand,
        "r_hand": pose.r_hand,
        "l_hip": pose.l_hip,
        "r_hip": pose.r_hip,
        "l_knee": pose.l_knee,
        "r_knee": pose.r_knee,
        "l_foot": pose.l_foot,
        "r_foot": pose.r_foot,
    }
    spts = {k: world_to_screen(v) for k, v in joints.items()}
    stroke_px = max(2.0, STICK_STROKE * pose.scale * zoom)
    head_r_px = max(3.0, pose.head_r * zoom)

    # Bounding box with padding for glow, headband tails, strain ticks, and sweat
    xs = [p[0] for p in spts.values()]
    ys = [p[1] for p in spts.values()]
    pad = max(48.0, (head_r_px + stroke_px) * 2.2)
    x0 = int(math.floor(min(xs) - pad))
    y0 = int(math.floor(min(ys) - pad))
    x1 = int(math.ceil(max(xs) + pad))
    y1 = int(math.ceil(max(ys) + pad))

    cw, ch = canvas.size
    if x1 < 0 or y1 < 0 or x0 >= cw or y0 >= ch:
        return
    x0c = max(0, x0)
    y0c = max(0, y0)
    x1c = min(cw, x1)
    y1c = min(ch, y1)
    lw = x1c - x0c
    lh = y1c - y0c
    if lw < 2 or lh < 2:
        return

    # 1. Local-bbox soft gold strength glow (B in Act 4)
    if pose.gold_intensity > 0.01 and pose.gold_progress > 0.01:
        g_scale = 0.5
        gw = max(8, int(lw * g_scale))
        gh = max(8, int(lh * g_scale))
        gimg = Image.new("RGBA", (gw, gh), (0, 0, 0, 0))
        gd = ImageDraw.Draw(gimg)
        gpts = {k: ((p[0] - x0c) * g_scale, (p[1] - y0c) * g_scale) for k, p in spts.items()}
        ga = int(clamp(pose.gold_intensity) * 215)
        gp = pose.gold_progress
        gs = stroke_px * g_scale * 2.4

        def _glow_seg(a: Vec2, b: Vec2, lo: float, hi: float) -> None:
            if gp <= lo:
                return
            u = clamp((gp - lo) / max(1e-4, hi - lo))
            end = lerp2(a, b, u)
            _draw_capsule(gd, a, end, gs, (*GOLD, ga))
            _draw_capsule(gd, a, end, gs * 0.45, (*GOLD_BRIGHT, int(ga * 0.8)))

        _glow_seg(gpts["l_foot"], gpts["l_knee"], 0.0, 0.25)
        _glow_seg(gpts["r_foot"], gpts["r_knee"], 0.0, 0.25)
        _glow_seg(gpts["l_knee"], gpts["l_hip"], 0.20, 0.48)
        _glow_seg(gpts["r_knee"], gpts["r_hip"], 0.20, 0.48)
        _glow_seg(gpts["pelvis"], gpts["neck"], 0.42, 0.72)
        _glow_seg(gpts["l_shoulder"], gpts["l_elbow"], 0.64, 0.86)
        _glow_seg(gpts["r_shoulder"], gpts["r_elbow"], 0.64, 0.86)
        _glow_seg(gpts["l_elbow"], gpts["l_hand"], 0.80, 1.0)
        _glow_seg(gpts["r_elbow"], gpts["r_hand"], 0.80, 1.0)

        gimg = gimg.filter(ImageFilter.GaussianBlur(radius=max(2.0, stroke_px * 0.48)))
        gimg_full = gimg.resize((lw, lh), Image.Resampling.BILINEAR)
        canvas.paste(gimg_full, (x0c, y0c), gimg_full)

    # 2. Local supersampled stickman layer (2x if large enough, else 1x)
    ss = 2 if (lw * lh < 420_000) else 1
    layer = Image.new("RGBA", (lw * ss, lh * ss), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    lpts = {k: ((p[0] - x0c) * ss, (p[1] - y0c) * ss) for k, p in spts.items()}
    st_ss = stroke_px * ss
    hr_ss = head_r_px * ss

    _draw_stick_skeleton(draw, lpts, st_ss, hr_ss, (*INK, 255))

    # 3. Role-specific locked accessories
    f = float(pose.facing)
    if role == "A":
        # Small flat grey necktie (#8C8C8C) hanging from neck, swinging with tie_sway
        nx, ny = lpts["neck"]
        sway = pose.tie_sway * 18.0 * pose.scale * zoom * ss
        tie_len = 46.0 * pose.scale * zoom * ss
        tie_w = 11.0 * pose.scale * zoom * ss
        knot_r = 5.5 * pose.scale * zoom * ss
        base_x = nx + 7.0 * f * pose.scale * zoom * ss
        base_y = ny + 12.0 * pose.scale * zoom * ss
        draw.ellipse([base_x - knot_r, base_y - knot_r, base_x + knot_r, base_y + knot_r], fill=(*LINE_GREY, 255))
        poly = [
            (base_x - tie_w * 0.5, base_y + knot_r * 0.5),
            (base_x + tie_w * 0.5, base_y + knot_r * 0.5),
            (base_x + tie_w * 0.85 + sway, base_y + tie_len * 0.72),
            (base_x + sway * 1.15, base_y + tie_len),
            (base_x - tie_w * 0.85 + sway, base_y + tie_len * 0.72),
        ]
        draw.polygon(poly, fill=(*LINE_GREY, 255))
    else:
        # Red headband (#D7263D) wrapping upper head + two fluttering tails
        hx, hy = lpts["head"]
        band_y = hy - hr_ss * 0.32
        band_h = max(3.0, hr_ss * 0.24)
        draw.rounded_rectangle(
            [hx - hr_ss * 1.04, band_y - band_h * 0.5, hx + hr_ss * 1.04, band_y + band_h * 0.5],
            radius=band_h * 0.45,
            fill=(*RED, 255),
        )
        # Back anchor for the two trailing tails
        ax = hx - hr_ss * 0.96 * f
        ay = band_y
        flut = pose.band_flutter
        vx, vy = pose.band_vel
        tail_w = max(2.5, band_h * 0.72)
        for idx, y_off in enumerate((-3.5, 4.5)):
            phase = t * 9.0 + idx * 1.3
            len1 = 22.0 * pose.scale * zoom * ss * (0.9 + 0.2 * idx)
            len2 = 24.0 * pose.scale * zoom * ss * (1.0 - 0.1 * idx)
            mid = (
                ax - f * len1 + vx * 0.22 * zoom * ss,
                ay + (y_off + math.sin(phase) * (6.0 + 10.0 * flut)) * zoom * ss + vy * 0.12 * zoom * ss,
            )
            tip = (
                mid[0] - f * len2 + vx * 0.28 * zoom * ss,
                mid[1] + (math.cos(phase + 0.8) * (9.0 + 14.0 * flut) + idx * 3.0) * zoom * ss + vy * 0.20 * zoom * ss,
            )
            _draw_capsule(draw, (ax, ay), mid, tail_w, (*RED, 255))
            _draw_capsule(draw, mid, tip, tail_w * 0.78, (*RED, 255))

    # 4. Red strain marks around B's knees (Act 2)
    if pose.strain_alpha > 0.02:
        sa = int(clamp(pose.strain_alpha) * 245)
        lw_s = max(2, int(round(4.0 * pose.scale * zoom * ss)))
        pulse = 0.82 + 0.28 * math.sin(pose.strain_phase)
        for knee_key in ("l_knee", "r_knee"):
            kx, ky = lpts[knee_key]
            for ang_deg in (-55, -20, 20, 55, 160, 200):
                ang = math.radians(ang_deg)
                r0 = (16.0 * pulse) * pose.scale * zoom * ss
                r1 = (32.0 * pulse) * pose.scale * zoom * ss
                p0 = (kx + math.cos(ang) * r0, ky + math.sin(ang) * r0)
                p1 = (kx + math.cos(ang) * r1, ky + math.sin(ang) * r1)
                draw.line([p0, p1], fill=(*RED, sa), width=lw_s)

    # 5. Sweat drops (small black teardrops)
    for sw_pos, sw_sz in pose.sweat_drops:
        sp = world_to_screen(sw_pos)
        sx = (sp[0] - x0c) * ss
        sy = (sp[1] - y0c) * ss
        sr = max(2.0, sw_sz * zoom * ss)
        draw.ellipse([sx - sr * 0.65, sy - sr * 0.65, sx + sr * 0.65, sy + sr * 0.65], fill=(*INK, 235))
        draw.polygon([(sx - sr * 0.55, sy - sr * 0.1), (sx + sr * 0.55, sy - sr * 0.1), (sx, sy - sr * 1.65)], fill=(*INK, 235))

    if ss > 1:
        layer = layer.resize((lw, lh), Image.Resampling.LANCZOS)
    canvas.paste(layer, (x0c, y0c), layer)
