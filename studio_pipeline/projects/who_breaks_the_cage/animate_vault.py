#!/usr/bin/env python3
"""
WHO BREAKS THE CAGE? — Locked Iron Vault Door
Cinematic Stickman VS Comparison Animation (1080x1920, 60 FPS, 40.0s)

Characters:
  - COMPLAINT   (Top Lane)    : Knocks twice, declares "NOT FAIR.", sits in grey.
  - ANGER       (Middle Lane) : Rams the deadbolt in red fury until it jams.
  - OBSERVATION (Bottom Lane) : Steps back, spots golden light behind a dusty
                                counterweight lever, pulls it, opens the vault.

Rendering Stack: Python 3 + Pycairo + NumPy + OpenCV + FFmpeg (H.264, CRF 18, silent).
"""

import argparse
import math
import multiprocessing as mp
import os
import subprocess
import sys
import time
from typing import Dict, List, Tuple

import cairo
import cv2
import numpy as np

# ---------------------------------------------------------------------------
# VIDEO & CANVAS CONFIGURATION
# ---------------------------------------------------------------------------
WIDTH = 1080
HEIGHT = 1920
FPS = 60
DURATION = 40.0
TOTAL_FRAMES = int(round(DURATION * FPS))  # 2400 frames

# Colour Palette (RGB 0..1 for Pycairo)
BG_DARK = (0.020, 0.020, 0.031)          # #050508
BG_CHAMBER = (0.043, 0.047, 0.063)       # #0B0C10
WALL_STEEL = (0.082, 0.090, 0.114)       # #15171D
WALL_TRIM = (0.145, 0.157, 0.192)        # #252831
FLOOR_DARK = (0.055, 0.059, 0.075)
WHITE_FIG = (0.961, 0.965, 0.980)        # #F5F6FA
GREY_QUIT = (0.431, 0.451, 0.490)        # #6E737D
GOLD = (0.961, 0.773, 0.259)             # #F5C542
GOLD_BRIGHT = (1.000, 0.910, 0.560)
AMBER_LIGHT = (0.980, 0.710, 0.280)
RED_GLOW = (1.000, 0.180, 0.231)         # #FF2E3B
RED_SOFT = (0.920, 0.220, 0.260)

# Layout Geometry (3 Parallel Horizontal Vault Lanes)
HEADER_H = 245
LANE_H = 510
LANE_GAP = 22
LANE_Y = [
    HEADER_H + 10,                         # Lane 0: COMPLAINT   (255..765)
    HEADER_H + 10 + LANE_H + LANE_GAP,     # Lane 1: ANGER       (787..1297)
    HEADER_H + 10 + 2 * (LANE_H + LANE_GAP) # Lane 2: OBSERVATION (1319..1829)
]
FLOOR_OFFSET = 438   # Floor y relative to lane top
DOOR_X = 860         # Left edge of the massive iron vault door
LEVER_X = 112        # X position of the counterweight lever on the left wall
LEVER_Y_OFF = 295    # Pivot Y of the lever relative to lane top

FONT_PRIMARY = "Bebas Neue"
FONT_FALLBACK = "Liberation Sans Narrow"


# ---------------------------------------------------------------------------
# EASING & MATH UTILITIES
# ---------------------------------------------------------------------------
def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else (hi if v > hi else v)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def lerp_rgb(c1: Tuple[float, float, float], c2: Tuple[float, float, float], t: float) -> Tuple[float, float, float]:
    t = clamp(t)
    return (lerp(c1[0], c2[0], t), lerp(c1[1], c2[1], t), lerp(c1[2], c2[2], t))


def smoothstep(t: float) -> float:
    t = clamp(t)
    return t * t * (3.0 - 2.0 * t)


def ease_in_out_sine(t: float) -> float:
    t = clamp(t)
    return -(math.cos(math.pi * t) - 1.0) * 0.5


def ease_out_cubic(t: float) -> float:
    t = clamp(t)
    return 1.0 - (1.0 - t) ** 3


def ease_in_cubic(t: float) -> float:
    t = clamp(t)
    return t * t * t


def ease_out_back(t: float) -> float:
    t = clamp(t)
    c1 = 1.70158
    c3 = c1 + 1.0
    return 1.0 + c3 * ((t - 1.0) ** 3) + c1 * ((t - 1.0) ** 2)


def seg_t(t: float, t0: float, t1: float) -> float:
    if t1 <= t0:
        return 1.0 if t >= t1 else 0.0
    return clamp((t - t0) / (t1 - t0))


# ---------------------------------------------------------------------------
# 2-BONE INVERSE KINEMATICS SOLVER
# ---------------------------------------------------------------------------
def solve_2bone_ik(
    root: Tuple[float, float],
    target: Tuple[float, float],
    l1: float,
    l2: float,
    bend_dir: float = 1.0,
) -> Tuple[Tuple[float, float], Tuple[float, float]]:
    """
    Analytical 2-bone IK solver.
    Returns (mid_joint, end_effector) in 2D canvas coordinates (+x right, +y down).
    bend_dir: +1 or -1 controls knee/elbow bend direction.
    """
    rx, ry = root
    tx, ty = target
    dx = tx - rx
    dy = ty - ry
    dist = math.hypot(dx, dy)
    if dist < 1e-4:
        dist = 1e-4

    max_reach = (l1 + l2) * 0.996
    min_reach = abs(l1 - l2) + 1e-2
    clamped_d = clamp(dist, min_reach, max_reach)

    base_angle = math.atan2(dy, dx)
    cos_a = clamp((l1 * l1 + clamped_d * clamped_d - l2 * l2) / (2.0 * l1 * clamped_d), -1.0, 1.0)
    angle_a = math.acos(cos_a)

    joint_angle = base_angle + bend_dir * angle_a
    mx = rx + math.cos(joint_angle) * l1
    my = ry + math.sin(joint_angle) * l1

    # End effector at exact clamped distance toward target
    ex = rx + (dx / dist) * clamped_d
    ey = ry + (dy / dist) * clamped_d
    return (mx, my), (ex, ey)


# ---------------------------------------------------------------------------
# DETERMINISTIC DUST & SPARKS
# ---------------------------------------------------------------------------
def build_dust_particles(seed: int = 42, count: int = 32) -> List[Dict]:
    rng = np.random.default_rng(seed)
    parts = []
    for _ in range(count):
        parts.append({
            "x": float(rng.uniform(40, DOOR_X - 20)),
            "y": float(rng.uniform(70, FLOOR_OFFSET - 20)),
            "r": float(rng.uniform(1.4, 3.6)),
            "vx": float(rng.uniform(-7.0, 7.0)),
            "vy": float(rng.uniform(-4.0, 3.0)),
            "phase": float(rng.uniform(0, 2 * math.pi)),
            "alpha": float(rng.uniform(0.14, 0.42)),
        })
    return parts


LANE_DUST = [build_dust_particles(101 + i, 28) for i in range(3)]


# ---------------------------------------------------------------------------
# STICK FIGURE RENDERER (SLEEK ATHLETIC V-TORSO + 2-BONE IK)
# ---------------------------------------------------------------------------
def draw_tapered_limb(
    ctx: cairo.Context,
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    w0: float,
    w1: float,
    color: Tuple[float, float, float],
    alpha: float = 1.0,
) -> None:
    dx = p1[0] - p0[0]
    dy = p1[1] - p0[1]
    length = math.hypot(dx, dy)
    if length < 1e-3:
        return
    nx = -dy / length
    ny = dx / length

    ctx.new_path()
    ctx.move_to(p0[0] + nx * w0 * 0.5, p0[1] + ny * w0 * 0.5)
    ctx.line_to(p1[0] + nx * w1 * 0.5, p1[1] + ny * w1 * 0.5)
    ctx.line_to(p1[0] - nx * w1 * 0.5, p1[1] - ny * w1 * 0.5)
    ctx.line_to(p0[0] - nx * w0 * 0.5, p0[1] - ny * w0 * 0.5)
    ctx.close_path()
    ctx.set_source_rgba(color[0], color[1], color[2], alpha)
    ctx.fill()

    # Rounded joint caps
    ctx.arc(p0[0], p0[1], w0 * 0.5, 0, 2 * math.pi)
    ctx.fill()
    ctx.arc(p1[0], p1[1], w1 * 0.5, 0, 2 * math.pi)
    ctx.fill()


def draw_stick_figure(
    ctx: cairo.Context,
    hip: Tuple[float, float],
    torso_angle: float,      # radians from straight up (0 = vertical, + = lean right, - = lean left)
    head_tilt: float,        # extra head pitch
    facing: float,           # +1 right, -1 left
    l_foot: Tuple[float, float],
    r_foot: Tuple[float, float],
    l_hand: Tuple[float, float],
    r_hand: Tuple[float, float],
    color: Tuple[float, float, float] = WHITE_FIG,
    glow_color: Tuple[float, float, float] = None,
    glow_strength: float = 0.0,
    breath: float = 0.0,
    scale: float = 1.0,
) -> None:
    """Draws a sleek, minimalist athletic stick figure with 2-bone IK limbs."""
    torso_len = 56.0 * scale
    neck_len = 11.0 * scale
    head_r = 16.5 * scale
    thigh_l = 44.0 * scale
    shin_l = 44.0 * scale
    upper_arm_l = 35.0 * scale
    forearm_l = 33.0 * scale

    hx, hy = hip
    hy += breath * 1.6 * scale

    # Spine to shoulder center
    sx = hx + math.sin(torso_angle) * torso_len
    sy = hy - math.cos(torso_angle) * torso_len

    # Neck and head
    h_angle = torso_angle + head_tilt * facing
    nx = sx + math.sin(h_angle) * (neck_len + head_r * 0.85)
    ny = sy - math.cos(h_angle) * (neck_len + head_r * 0.85)

    # Slight shoulder & hip offsets for natural 2.5D depth
    sh_front = (sx + facing * 4.0 * scale, sy + 2.0 * scale)
    sh_back = (sx - facing * 4.0 * scale, sy + 2.0 * scale)
    hip_front = (hx + facing * 2.5 * scale, hy)
    hip_back = (hx - facing * 2.5 * scale, hy)

    # Knee bends forward in facing direction; elbow bends backward in facing direction
    knee_dir = -facing   # in +y down coords, -facing bends knee forward
    elbow_dir = facing   # bends elbow naturally backward/downward

    l_knee, l_ankle = solve_2bone_ik(hip_back, l_foot, thigh_l, shin_l, bend_dir=knee_dir)
    r_knee, r_ankle = solve_2bone_ik(hip_front, r_foot, thigh_l, shin_l, bend_dir=knee_dir)
    l_elbow, l_wrist = solve_2bone_ik(sh_back, l_hand, upper_arm_l, forearm_l, bend_dir=elbow_dir)
    r_elbow, r_wrist = solve_2bone_ik(sh_front, r_hand, upper_arm_l, forearm_l, bend_dir=elbow_dir)

    # Subtle aura glow if active (e.g. Anger's red glow or Observation's golden rim)
    if glow_color is not None and glow_strength > 0.01:
        pat = cairo.RadialGradient(sx, (sy + hy) * 0.5, 8 * scale, sx, (sy + hy) * 0.5, 95 * scale)
        pat.add_color_stop_rgba(0.0, glow_color[0], glow_color[1], glow_color[2], 0.42 * glow_strength)
        pat.add_color_stop_rgba(0.5, glow_color[0], glow_color[1], glow_color[2], 0.14 * glow_strength)
        pat.add_color_stop_rgba(1.0, glow_color[0], glow_color[1], glow_color[2], 0.0)
        ctx.set_source(pat)
        ctx.arc(sx, (sy + hy) * 0.5, 95 * scale, 0, 2 * math.pi)
        ctx.fill()

    back_col = (color[0] * 0.80, color[1] * 0.80, color[2] * 0.84)

    # 1. Back leg & back arm
    draw_tapered_limb(ctx, hip_back, l_knee, 11.5 * scale, 8.8 * scale, back_col)
    draw_tapered_limb(ctx, l_knee, l_ankle, 8.8 * scale, 6.2 * scale, back_col)
    draw_tapered_limb(ctx, sh_back, l_elbow, 9.5 * scale, 7.5 * scale, back_col)
    draw_tapered_limb(ctx, l_elbow, l_wrist, 7.5 * scale, 5.8 * scale, back_col)

    # 2. Athletic V-shaped torso
    dx = sx - hx
    dy = sy - hy
    tlen = max(1e-3, math.hypot(dx, dy))
    px = -dy / tlen
    py = dx / tlen
    w_shoulder = 14.5 * scale
    w_waist = 8.2 * scale

    ctx.new_path()
    ctx.move_to(sx + px * w_shoulder, sy + py * w_shoulder)
    ctx.line_to(hx + px * w_waist, hy + py * w_waist)
    ctx.line_to(hx - px * w_waist, hy - py * w_waist)
    ctx.line_to(sx - px * w_shoulder, sy - py * w_shoulder)
    ctx.close_path()
    ctx.set_source_rgb(*color)
    ctx.fill()

    # Rounded shoulder & pelvis caps
    ctx.arc(sx, sy, w_shoulder * 0.65, 0, 2 * math.pi)
    ctx.fill()
    ctx.arc(hx, hy, w_waist * 0.92, 0, 2 * math.pi)
    ctx.fill()

    # Neck
    draw_tapered_limb(ctx, (sx, sy), (nx, ny), 7.5 * scale, 6.5 * scale, color)

    # Head with subtle directional shading
    head_grad = cairo.RadialGradient(
        nx - facing * head_r * 0.25, ny - head_r * 0.3, head_r * 0.15,
        nx, ny, head_r * 1.15
    )
    head_grad.add_color_stop_rgb(0.0, min(1.0, color[0] * 1.04), min(1.0, color[1] * 1.04), min(1.0, color[2] * 1.04))
    head_grad.add_color_stop_rgb(0.75, color[0], color[1], color[2])
    head_grad.add_color_stop_rgb(1.0, color[0] * 0.78, color[1] * 0.78, color[2] * 0.82)
    ctx.set_source(head_grad)
    ctx.arc(nx, ny, head_r, 0, 2 * math.pi)
    ctx.fill()

    # 3. Front leg & front arm
    draw_tapered_limb(ctx, hip_front, r_knee, 11.8 * scale, 9.0 * scale, color)
    draw_tapered_limb(ctx, r_knee, r_ankle, 9.0 * scale, 6.4 * scale, color)
    draw_tapered_limb(ctx, sh_front, r_elbow, 9.8 * scale, 7.8 * scale, color)
    draw_tapered_limb(ctx, r_elbow, r_wrist, 7.8 * scale, 6.0 * scale, color)


# ---------------------------------------------------------------------------
# PROCEDURAL WALK / RUN / POSE GENERATORS
# ---------------------------------------------------------------------------
def walk_pose(
    x: float,
    floor_y: float,
    phase: float,
    facing: float = 1.0,
    stride: float = 34.0,
    lift: float = 14.0,
    lean: float = 0.08,
    arm_swing: float = 28.0,
) -> Dict:
    """Generates a grounded walking cycle with planted stance feet."""
    s = math.sin(phase)
    c = math.cos(phase)
    bob = abs(s) * 4.5
    hip = (x, floor_y - 89.5 - bob)

    # Foot 1
    f1x = x + facing * (-c * stride)
    f1y = floor_y - max(0.0, math.sin(phase) * lift)
    # Foot 2 (opposite phase)
    f2x = x + facing * (c * stride)
    f2y = floor_y - max(0.0, math.sin(phase + math.pi) * lift)

    # Hands swing opposite to legs
    h1x = x + facing * (c * arm_swing + 8.0)
    h1y = hip[1] + 10.0 - abs(c) * 6.0
    h2x = x + facing * (-c * arm_swing + 8.0)
    h2y = hip[1] + 10.0 - abs(c) * 6.0

    return {
        "hip": hip,
        "torso_angle": facing * lean,
        "head_tilt": 0.04,
        "facing": facing,
        "l_foot": (f1x, f1y),
        "r_foot": (f2x, f2y),
        "l_hand": (h1x, h1y),
        "r_hand": (h2x, h2y),
    }


def blend_pose(p1: Dict, p2: Dict, t: float) -> Dict:
    t = clamp(t)
    def bl_pt(a, b):
        return (lerp(a[0], b[0], t), lerp(a[1], b[1], t))
    return {
        "hip": bl_pt(p1["hip"], p2["hip"]),
        "torso_angle": lerp(p1["torso_angle"], p2["torso_angle"], t),
        "head_tilt": lerp(p1["head_tilt"], p2["head_tilt"], t),
        "facing": p2["facing"] if t >= 0.5 else p1["facing"],
        "l_foot": bl_pt(p1["l_foot"], p2["l_foot"]),
        "r_foot": bl_pt(p1["r_foot"], p2["r_foot"]),
        "l_hand": bl_pt(p1["l_hand"], p2["l_hand"]),
        "r_hand": bl_pt(p1["r_hand"], p2["r_hand"]),
    }


def idle_pose(x: float, floor_y: float, facing: float = 1.0, head_tilt: float = 0.0) -> Dict:
    hip = (x, floor_y - 91.5)
    return {
        "hip": hip,
        "torso_angle": facing * 0.03,
        "head_tilt": head_tilt,
        "facing": facing,
        "l_foot": (x - facing * 13.0, floor_y),
        "r_foot": (x + facing * 15.0, floor_y),
        "l_hand": (x - facing * 14.0, floor_y - 80.0),
        "r_hand": (x + facing * 18.0, floor_y - 80.0),
    }


# ---------------------------------------------------------------------------
# CHARACTER CHOREOGRAPHY PER LANE (t in 0..40s)
# ---------------------------------------------------------------------------
def get_complaint_state(t: float, lane_y: float) -> Dict:
    floor_y = lane_y + FLOOR_OFFSET
    color = WHITE_FIG
    attempts = 0
    door_pct = 0
    status = ""
    bubble = None
    spotlight = 1.0

    if t < 4.0:
        pose = idle_pose(480.0, floor_y, facing=1.0, head_tilt=0.05 * math.sin(t * 1.4))
    elif t < 6.0:
        # Walk slowly toward vault door (480 -> 792)
        u = ease_in_out_sine(seg_t(t, 4.0, 6.0))
        x = lerp(480.0, 792.0, u)
        pose = walk_pose(x, floor_y, phase=(t - 4.0) * 5.2, facing=1.0, stride=26.0, lift=11.0, lean=0.06)
    elif t < 8.4:
        # Knock politely twice on the iron door at x=DOOR_X (860)
        x = 792.0
        pose = idle_pose(x, floor_y, facing=1.0, head_tilt=0.05)
        pose["l_foot"] = (x - 16.0, floor_y)
        pose["r_foot"] = (x + 14.0, floor_y)
        knock1 = math.sin(clamp((t - 6.2) / 0.55) * math.pi) if 6.2 <= t <= 6.75 else 0.0
        knock2 = math.sin(clamp((t - 7.0) / 0.55) * math.pi) if 7.0 <= t <= 7.55 else 0.0
        k = max(knock1, knock2)
        attempts = 0 if t < 6.45 else (1 if t < 7.25 else 2)
        pose["r_hand"] = (lerp(x + 28.0, DOOR_X - 4.0, k), lerp(floor_y - 115.0, floor_y - 128.0, k))
        pose["l_hand"] = (x - 10.0, floor_y - 76.0)
        pose["torso_angle"] = 0.06 + 0.08 * k
        if 7.6 <= t <= 9.8:
            bubble = ("NOT ", "FAIR.", RED_GLOW)
    elif t < 10.2:
        # Turn around and shuffle back (792 -> 500)
        u = ease_in_out_sine(seg_t(t, 8.4, 10.2))
        x = lerp(792.0, 500.0, u)
        pose = walk_pose(x, floor_y, phase=(t - 8.4) * 4.5, facing=-1.0, stride=22.0, lift=8.0, lean=0.14)
        attempts = 2
        if t <= 9.8:
            bubble = ("NOT ", "FAIR.", RED_GLOW)
    elif t < 11.4:
        # Sit down slumped on the floor
        u = smoothstep(seg_t(t, 10.2, 11.4))
        p_stand = idle_pose(500.0, floor_y, facing=1.0, head_tilt=0.22)
        p_sit = {
            "hip": (495.0, floor_y - 10.0),
            "torso_angle": 0.14,
            "head_tilt": 0.45,
            "facing": 1.0,
            "l_foot": (542.0, floor_y),
            "r_foot": (556.0, floor_y),
            "l_hand": (532.0, floor_y - 34.0),
            "r_hand": (544.0, floor_y - 34.0),
        }
        pose = blend_pose(p_stand, p_sit, u)
        color = lerp_rgb(WHITE_FIG, GREY_QUIT, u)
        spotlight = lerp(1.0, 0.35, u)
        attempts = 2
    else:
        # Sitting defeated in grey; looks up slightly when Observation's door opens at 31s
        look_up = smoothstep(seg_t(t, 31.5, 33.0)) * 0.25
        pose = {
            "hip": (495.0, floor_y - 10.0),
            "torso_angle": 0.14 - look_up * 0.15,
            "head_tilt": 0.45 - look_up * 1.0,
            "facing": 1.0,
            "l_foot": (542.0, floor_y),
            "r_foot": (556.0, floor_y),
            "l_hand": (532.0, floor_y - 34.0),
            "r_hand": (544.0, floor_y - 34.0),
        }
        color = GREY_QUIT
        spotlight = 0.35
        attempts = 2
        status = "QUIT"

    return {
        "pose": pose,
        "color": color,
        "glow_color": None,
        "glow_strength": 0.0,
        "attempts": attempts,
        "door_pct": door_pct,
        "status": status,
        "bubble": bubble,
        "spotlight": spotlight,
        "impacts": [],
        "door_open": 0.0,
        "lever_angle": 0.62,  # untouched (+35 deg)
        "lever_glow": 0.0,
        "breath": math.sin(t * 2.2),
    }


def get_anger_state(t: float, lane_y: float) -> Dict:
    floor_y = lane_y + FLOOR_OFFSET
    color = WHITE_FIG
    glow_color = RED_GLOW
    glow_strength = 0.0
    attempts = 0
    door_pct = 0
    status = ""
    bubble = None
    impacts = []  # list of (x, y, intensity, age)
    breath = math.sin(t * 2.5)

    # Impact hit timestamps for Anger
    punch_times = [5.8, 6.7, 7.6, 8.6, 9.6]
    ram_times = [12.4, 14.3, 16.5]
    late_punch = 20.6

    for pt in punch_times:
        if pt <= t <= pt + 0.45:
            impacts.append((DOOR_X, floor_y - 122.0, 0.55, (t - pt) / 0.45))
    for rt in ram_times:
        if rt <= t <= rt + 0.65:
            impacts.append((DOOR_X, floor_y - 115.0, 1.0, (t - rt) / 0.65))
    if late_punch <= t <= late_punch + 0.45:
        impacts.append((DOOR_X, floor_y - 115.0, 0.35, (t - late_punch) / 0.45))

    # Count attempts & door %
    for i, pt in enumerate(punch_times):
        if t >= pt:
            attempts = i + 1
            door_pct = min(6, (i + 1) + 1)
    if t >= 12.4:
        attempts = 8
        door_pct = 10
    if t >= 14.3:
        attempts = 11
        door_pct = 13
    if t >= 16.5:
        attempts = 14
        door_pct = 14
        status = "JAMMED"
    if t >= late_punch:
        attempts = 15

    if t < 4.0:
        pose = idle_pose(480.0, floor_y, facing=1.0, head_tilt=-0.04)
    elif t < 5.4:
        # Aggressive march to vault door (480 -> 785)
        u = ease_in_out_sine(seg_t(t, 4.0, 5.4))
        x = lerp(480.0, 785.0, u)
        pose = walk_pose(x, floor_y, phase=(t - 4.0) * 7.8, facing=1.0, stride=34.0, lift=15.0, lean=0.18)
        glow_strength = 0.20 * u
    elif t < 10.6:
        # Repeated heavy punches on the iron door
        x = 785.0
        glow_strength = lerp(0.20, 0.55, seg_t(t, 5.4, 10.6))
        # Compute punch extension
        ext = 0.0
        for pt in punch_times:
            if pt - 0.32 <= t < pt:
                ext = -0.5 * ease_in_cubic((t - (pt - 0.32)) / 0.32)
            elif pt <= t <= pt + 0.25:
                ext = 1.0 - ease_out_cubic((t - pt) / 0.25)
        pose = {
            "hip": (x + ext * 16.0, floor_y - 80.0),
            "torso_angle": 0.16 + ext * 0.22,
            "head_tilt": -0.05,
            "facing": 1.0,
            "l_foot": (x - 24.0, floor_y),
            "r_foot": (x + 22.0, floor_y),
            "l_hand": (x + 12.0 - ext * 14.0, floor_y - 110.0),
            "r_hand": (clamp(x + 36.0 + ext * 44.0, x + 5.0, DOOR_X - 2.0), floor_y - 122.0),
        }
    elif t < 17.5:
        # Scene 3: Escalation — Back up and shoulder-ram 3 times in RED FURY
        glow_strength = 0.95
        if 14.0 <= t <= 16.2:
            bubble = ("BREAK ", "NOW!", RED_GLOW)

        # Cycle through the 3 rams
        if t < 11.4:
            # Step back to build momentum (785 -> 610)
            u = ease_in_out_sine(seg_t(t, 10.6, 11.4))
            x = lerp(785.0, 610.0, u)
            pose = walk_pose(x, floor_y, phase=(t - 10.6) * 8.5, facing=1.0, stride=30.0, lift=13.0, lean=0.22)
        elif t < 12.4:
            # Sprint charge 1 (610 -> 810)
            u = ease_in_cubic(seg_t(t, 11.4, 12.4))
            x = lerp(610.0, 830.0, u)
            pose = walk_pose(x, floor_y, phase=(t - 11.4) * 14.0, facing=1.0, stride=42.0, lift=18.0, lean=0.42)
            pose["r_hand"] = (min(DOOR_X - 2.0, x + 32.0), floor_y - 120.0)
        elif t < 13.3:
            # Recoil back (810 -> 630)
            u = ease_out_cubic(seg_t(t, 12.4, 13.3))
            x = lerp(830.0, 630.0, u)
            pose = walk_pose(x, floor_y, phase=(t - 12.4) * 7.0, facing=1.0, stride=26.0, lift=10.0, lean=-0.12 + 0.32 * u)
        elif t < 14.3:
            # Sprint charge 2 (630 -> 812)
            u = ease_in_cubic(seg_t(t, 13.3, 14.3))
            x = lerp(630.0, 832.0, u)
            pose = walk_pose(x, floor_y, phase=(t - 13.3) * 15.0, facing=1.0, stride=44.0, lift=19.0, lean=0.45)
            pose["r_hand"] = (min(DOOR_X - 2.0, x + 32.0), floor_y - 120.0)
        elif t < 15.4:
            # Recoil back (812 -> 600)
            u = ease_out_cubic(seg_t(t, 14.3, 15.4))
            x = lerp(832.0, 600.0, u)
            pose = walk_pose(x, floor_y, phase=(t - 14.3) * 7.5, facing=1.0, stride=28.0, lift=10.0, lean=-0.10 + 0.38 * u)
        elif t < 16.5:
            # Final massive charge 3 (600 -> 816)
            u = ease_in_cubic(seg_t(t, 15.4, 16.5))
            x = lerp(600.0, 834.0, u)
            pose = walk_pose(x, floor_y, phase=(t - 15.4) * 16.5, facing=1.0, stride=46.0, lift=20.0, lean=0.48)
            pose["r_hand"] = (min(DOOR_X - 2.0, x + 32.0), floor_y - 120.0)
        else:
            # Heavy recoil onto one knee (16.5 -> 17.5)
            u = ease_out_cubic(seg_t(t, 16.5, 17.5))
            x = lerp(834.0, 715.0, u)
            pose = {
                "hip": (x, lerp(floor_y - 82.0, floor_y - 46.0, u)),
                "torso_angle": lerp(-0.18, 0.36, u),
                "head_tilt": lerp(-0.15, 0.35, u),
                "facing": 1.0,
                "l_foot": (x - 24.0, floor_y),
                "r_foot": (x + 26.0, floor_y),
                "l_hand": (x - 8.0, lerp(floor_y - 90.0, floor_y - 36.0, u)),
                "r_hand": (x + 28.0, lerp(floor_y - 105.0, floor_y - 48.0, u)),
            }
            breath = math.sin(t * 7.0) * 1.8
    elif t < 22.0:
        # Exhausted recovery + one last weak frustrated punch at 20.6s
        glow_strength = lerp(0.80, 0.25, seg_t(t, 17.5, 22.0))
        breath = math.sin(t * 6.0) * 1.6
        if t < 19.8:
            # Slowly stand back up near door
            u = smoothstep(seg_t(t, 17.5, 19.8))
            x = lerp(715.0, 775.0, u)
            pose = {
                "hip": (x, lerp(floor_y - 46.0, floor_y - 78.0, u)),
                "torso_angle": lerp(0.36, 0.24, u),
                "head_tilt": 0.28,
                "facing": 1.0,
                "l_foot": (x - 22.0, floor_y),
                "r_foot": (x + 20.0, floor_y),
                "l_hand": (x - 6.0, lerp(floor_y - 36.0, floor_y - 70.0, u)),
                "r_hand": (x + 26.0, lerp(floor_y - 48.0, floor_y - 82.0, u)),
            }
        else:
            x = 775.0
            ext = 0.0
            if 20.3 <= t < 20.6:
                ext = -0.3 * ((t - 20.3) / 0.3)
            elif 20.6 <= t <= 21.0:
                ext = 0.85 * (1.0 - (t - 20.6) / 0.4)
            pose = {
                "hip": (x + ext * 10.0, floor_y - 78.0),
                "torso_angle": 0.24 + ext * 0.14,
                "head_tilt": 0.25,
                "facing": 1.0,
                "l_foot": (x - 22.0, floor_y),
                "r_foot": (x + 20.0, floor_y),
                "l_hand": (x - 4.0, floor_y - 72.0),
                "r_hand": (clamp(x + 30.0 + ext * 55.0, x + 10.0, DOOR_X - 4.0), floor_y - 115.0),
            }
    else:
        # Exhausted, leaning one hand against the jammed door as red glow dies out
        fade = smoothstep(seg_t(t, 29.0, 33.0))
        glow_strength = lerp(0.25, 0.0, seg_t(t, 22.0, 31.5))
        color = lerp_rgb(WHITE_FIG, (0.62, 0.64, 0.68), fade)
        breath = math.sin(t * 4.5) * (1.2 - 0.6 * fade)
        x = 775.0
        pose = {
            "hip": (x, floor_y - 78.0),
            "torso_angle": 0.28,
            "head_tilt": 0.35 - 0.25 * fade,
            "facing": 1.0,
            "l_foot": (x - 24.0, floor_y),
            "r_foot": (x + 18.0, floor_y),
            "l_hand": (x - 2.0, floor_y - 68.0),
            "r_hand": (DOOR_X - 4.0, floor_y - 118.0),
        }

    return {
        "pose": pose,
        "color": color,
        "glow_color": glow_color,
        "glow_strength": glow_strength,
        "attempts": attempts,
        "door_pct": door_pct,
        "status": status,
        "bubble": bubble,
        "spotlight": 1.0 - 0.35 * smoothstep(seg_t(t, 31.0, 34.0)),
        "impacts": impacts,
        "door_open": 0.0,
        "lever_angle": 0.62,
        "lever_glow": 0.0,
        "breath": breath,
    }


def get_observation_state(t: float, lane_y: float) -> Dict:
    floor_y = lane_y + FLOOR_OFFSET
    color = WHITE_FIG
    glow_color = GOLD
    glow_strength = 0.0
    attempts = 0
    door_pct = 0
    status = ""
    bubble = None
    lever_angle = 0.62  # +35 deg up (locked)
    lever_glow = 0.25 + 0.12 * math.sin(t * 2.4)  # subtle hairline golden glint
    door_open = 0.0
    breath = math.sin(t * 2.0)

    # Lever handle endpoint helper
    def lever_tip(ang: float) -> Tuple[float, float]:
        pivot = (LEVER_X, lane_y + LEVER_Y_OFF)
        arm_len = 56.0
        # Lever extends to the right (+x) from the left wall mount
        return (pivot[0] + math.cos(ang) * arm_len, pivot[1] - math.sin(ang) * arm_len)

    if t < 4.0:
        pose = idle_pose(480.0, floor_y, facing=1.0, head_tilt=0.0)
    elif t < 5.8:
        # Calmly walk to the vault door (480 -> 785)
        u = ease_in_out_sine(seg_t(t, 4.0, 5.8))
        x = lerp(480.0, 785.0, u)
        pose = walk_pose(x, floor_y, phase=(t - 4.0) * 5.8, facing=1.0, stride=30.0, lift=12.0, lean=0.06)
    elif t < 8.0:
        # Test the heavy door gently once, observe it's deadbolted
        x = 785.0
        touch = math.sin(clamp((t - 6.0) / 1.4) * math.pi) if 6.0 <= t <= 7.4 else 0.0
        attempts = 1 if t >= 6.4 else 0
        pose = idle_pose(x, floor_y, facing=1.0, head_tilt=-0.10 * touch)
        pose["r_hand"] = (lerp(x + 22.0, DOOR_X - 4.0, touch), lerp(floor_y - 82.0, floor_y - 122.0, touch))
        pose["torso_angle"] = 0.04 + 0.06 * touch
    elif t < 11.2:
        # Step back thoughtfully toward center-left (785 -> 510) while scanning up
        attempts = 1
        u = ease_in_out_sine(seg_t(t, 8.0, 11.2))
        x = lerp(785.0, 510.0, u)
        pose = walk_pose(x, floor_y, phase=(t - 8.0) * 5.0, facing=-1.0, stride=26.0, lift=10.0, lean=0.03)
        pose["head_tilt"] = -0.18 * math.sin(u * math.pi)
    elif t < 21.5:
        # Stand calmly observing the chamber; notice dust drifting toward the golden glint on left wall
        attempts = 1
        x = 510.0
        scan = -0.22 * math.sin(seg_t(t, 11.2, 20.0) * math.pi * 1.5)
        pose = idle_pose(x, floor_y, facing=-1.0, head_tilt=scan)
        # Hand on chin / thoughtful stance
        pose["r_hand"] = (x - 16.0, floor_y - 134.0)
        pose["l_hand"] = (x + 10.0, floor_y - 98.0)
        lever_glow = lerp(0.30, 0.72, smoothstep(seg_t(t, 18.0, 21.5)))
    elif t < 24.8:
        # Walk deliberately to the left wall lever (510 -> 212)
        attempts = 1
        u = ease_in_out_sine(seg_t(t, 21.5, 24.8))
        x = lerp(510.0, 212.0, u)
        pose = walk_pose(x, floor_y, phase=(t - 21.5) * 5.6, facing=-1.0, stride=28.0, lift=11.0, lean=0.05)
        lever_glow = lerp(0.72, 0.95, u)
    elif t < 26.5:
        # Inspect & brush dust off the lever housing; speech bubble "FOUND IT."
        attempts = 1
        x = 212.0
        lever_glow = 1.0
        if 25.0 <= t <= 27.2:
            bubble = ("FOUND ", "IT.", GOLD)
        reach = smoothstep(seg_t(t, 24.8, 26.2))
        tip = lever_tip(lever_angle)
        pose = idle_pose(x, floor_y, facing=-1.0, head_tilt=0.06)
        pose["l_foot"] = (x + 18.0, floor_y)
        pose["r_foot"] = (x - 20.0, floor_y)
        pose["r_hand"] = (lerp(x - 18.0, tip[0], reach), lerp(floor_y - 86.0, tip[1], reach))
        pose["l_hand"] = (lerp(x + 14.0, tip[0] + 6.0, reach), lerp(floor_y - 84.0, tip[1] + 5.0, reach))
        pose["torso_angle"] = -0.10 * reach
    elif t < 29.0:
        # Pull the heavy counterweight lever down (+35 deg -> -42 deg) with full body leverage!
        attempts = 2
        u = ease_in_out_sine(seg_t(t, 26.5, 28.8))
        lever_angle = lerp(0.62, -0.74, u)
        lever_glow = 1.0
        glow_strength = 0.55 * u
        tip = lever_tip(lever_angle)
        x = 214.0 + 18.0 * u
        pose = {
            "hip": (x, floor_y - 89.0 + 11.0 * u),  # knees bend downward as they pull!
            "torso_angle": lerp(-0.10, 0.24, u),    # lean back into the pull
            "head_tilt": 0.08,
            "facing": -1.0,
            "l_foot": (236.0, floor_y),             # planted back foot
            "r_foot": (190.0, floor_y),             # planted brace foot
            "l_hand": (tip[0] + 5.0, tip[1] + 3.0), # locked onto lever handle!
            "r_hand": (tip[0], tip[1]),
        }
        if t <= 27.2:
            bubble = ("FOUND ", "IT.", GOLD)
    elif t < 30.2:
        # Release lever, turn toward the vault door as golden conduit pulse unlocks it
        attempts = 2
        lever_angle = -0.74
        lever_glow = 1.0
        glow_strength = 0.55
        u = smoothstep(seg_t(t, 29.0, 30.2))
        tip = lever_tip(lever_angle)
        p_pull = {
            "hip": (232.0, floor_y - 78.0),
            "torso_angle": 0.24,
            "head_tilt": 0.08,
            "facing": -1.0,
            "l_foot": (236.0, floor_y),
            "r_foot": (190.0, floor_y),
            "l_hand": (tip[0] + 5.0, tip[1] + 3.0),
            "r_hand": (tip[0], tip[1]),
        }
        p_turn = idle_pose(232.0, floor_y, facing=1.0, head_tilt=-0.04)
        pose = blend_pose(p_pull, p_turn, u)
        door_open = ease_out_cubic(seg_t(t, 29.5, 33.5))
        door_pct = int(round(door_open * 100))
    else:
        # Massive vault door glides open -> Observation walks calmly through into the golden corridor!
        attempts = 2
        lever_angle = -0.74
        lever_glow = 1.0
        door_open = ease_out_cubic(seg_t(t, 29.5, 33.5))
        door_pct = int(round(door_open * 100))
        if door_pct >= 100:
            status = "ESCAPED"
        glow_strength = 0.70

        if t < 37.6:
            # Calm, steady walk from x=232 right through the golden doorway to x=940
            u = ease_in_out_sine(seg_t(t, 30.2, 37.6))
            x = lerp(232.0, 940.0, u)
            pose = walk_pose(x, floor_y, phase=(t - 30.2) * 5.8, facing=1.0, stride=32.0, lift=12.0, lean=0.04)
        else:
            # Hero silhouette standing in the blazing golden doorway
            x = 940.0
            pose = idle_pose(x, floor_y, facing=1.0, head_tilt=-0.05)
        # Transition Observation into a crisp dark backlit silhouette inside the golden doorway
        sil_u = smoothstep(clamp((pose["hip"][0] - (DOOR_X - 35.0)) / 75.0))
        color = lerp_rgb(WHITE_FIG, (0.075, 0.080, 0.105), sil_u)

    return {
        "pose": pose,
        "color": color,
        "glow_color": glow_color,
        "glow_strength": glow_strength,
        "attempts": attempts,
        "door_pct": door_pct,
        "status": status,
        "bubble": bubble,
        "spotlight": 1.0,
        "impacts": [],
        "door_open": door_open,
        "lever_angle": lever_angle,
        "lever_glow": lever_glow,
        "breath": breath,
    }


# ---------------------------------------------------------------------------
# CAMERA SYSTEM (DYNAMIC FRAMING, PUSH-INS, TRACKING, IMPACT SHAKE)
# ---------------------------------------------------------------------------
def get_camera(t: float) -> Tuple[float, float, float, float, float]:
    """
    Returns (zoom, focus_x, focus_y, shake_x, shake_y).
    Default full-frame view: zoom=1.0, focus=(WIDTH/2, HEIGHT/2).
    """
    cx, cy = WIDTH * 0.5, HEIGHT * 0.5
    zoom = 1.0
    fx, fy = cx, cy

    # Scene 1 (0..4s): Slow dramatic push-in from 0.94 to 1.00
    if t < 4.0:
        u = ease_out_cubic(seg_t(t, 0.0, 4.0))
        zoom = lerp(0.94, 1.0, u)

    # Scene 3 (11.0..18.5s): Smooth zoom into Lane 1 (ANGER) near the vault door
    elif 10.8 <= t < 18.8:
        in_u = ease_in_out_sine(seg_t(t, 10.8, 12.0))
        out_u = ease_in_out_sine(seg_t(t, 17.5, 18.8))
        w = in_u * (1.0 - out_u)
        zoom = lerp(1.0, 1.85, w)
        fx = lerp(cx, 720.0, w)
        fy = lerp(cy, LANE_Y[1] + 290.0, w)

    # Scene 5 (22.8..29.6s): Smooth tracking close-up on Lane 2 (OBSERVATION) at the lever
    elif 22.8 <= t < 29.8:
        in_u = ease_in_out_sine(seg_t(t, 22.8, 24.4))
        out_u = ease_in_out_sine(seg_t(t, 28.6, 29.8))
        w = in_u * (1.0 - out_u)
        zoom = lerp(1.0, 1.90, w)
        fx = lerp(cx, 265.0, w)
        fy = lerp(cy, LANE_Y[2] + 305.0, w)

    # Scene 7 (34.5..40.0s): Hero push-in on Observation's golden open doorway
    elif t >= 34.5:
        w = ease_in_out_sine(seg_t(t, 34.5, 37.5))
        zoom = lerp(1.0, 1.72, w)
        fx = lerp(cx, 825.0, w)
        fy = lerp(cy, LANE_Y[2] + 285.0, w)

    # Impact screen shake during Anger's hits
    shake_x, shake_y = 0.0, 0.0
    ram_times = [(5.8, 4.0), (6.7, 4.5), (7.6, 5.0), (8.6, 5.5), (9.6, 5.5),
                 (12.4, 15.0), (14.3, 18.0), (16.5, 24.0)]
    for rt, amp in ram_times:
        if rt <= t <= rt + 0.35:
            decay = (1.0 - (t - rt) / 0.35) ** 2
            shake_x += math.sin(t * 145.0) * amp * decay
            shake_y += math.cos(t * 173.0) * amp * 0.7 * decay

    # Clamp camera focus within stage bounds when zoomed in to prevent black void borders
    if zoom > 1.0:
        min_fx = WIDTH / (2.0 * zoom)
        max_fx = WIDTH - min_fx
        min_fy = HEIGHT / (2.0 * zoom)
        max_fy = HEIGHT - min_fy
        fx = clamp(fx, min_fx, max_fx)
        fy = clamp(fy, min_fy, max_fy)

    return zoom, fx, fy, shake_x, shake_y


# ---------------------------------------------------------------------------
# TEXT & SPEECH BUBBLE HELPERS
# ---------------------------------------------------------------------------
def set_font(ctx: cairo.Context, size: float, bold: bool = True) -> None:
    weight = cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL
    ctx.select_font_face(FONT_PRIMARY, cairo.FONT_SLANT_NORMAL, weight)
    ctx.set_font_size(size)


def draw_speech_bubble(
    ctx: cairo.Context,
    anchor_x: float,
    anchor_y: float,
    part1: str,
    part2: str,
    highlight_col: Tuple[float, float, float],
) -> None:
    set_font(ctx, 38.0, bold=True)
    ext1 = ctx.text_extents(part1)
    ext2 = ctx.text_extents(part2)
    total_w = ext1.x_advance + ext2.x_advance
    pad_x = 24.0
    box_w = total_w + pad_x * 2
    box_h = 56.0
    bx = clamp(anchor_x - box_w * 0.5, 24.0, WIDTH - box_w - 24.0)
    by = anchor_y - box_h - 18.0

    # Rounded dark pill with subtle white border
    r = 12.0
    ctx.new_path()
    ctx.arc(bx + box_w - r, by + r, r, -math.pi * 0.5, 0)
    ctx.arc(bx + box_w - r, by + box_h - r, r, 0, math.pi * 0.5)
    ctx.arc(bx + r, by + box_h - r, r, math.pi * 0.5, math.pi)
    ctx.arc(bx + r, by + r, r, math.pi, math.pi * 1.5)
    ctx.close_path()
    ctx.set_source_rgba(0.06, 0.065, 0.09, 0.92)
    ctx.fill_preserve()
    ctx.set_source_rgba(0.95, 0.96, 0.98, 0.85)
    ctx.set_line_width(2.2)
    ctx.stroke()

    # Pointer triangle
    tx = clamp(anchor_x, bx + 20.0, bx + box_w - 20.0)
    ctx.move_to(tx - 9.0, by + box_h)
    ctx.line_to(tx, by + box_h + 12.0)
    ctx.line_to(tx + 9.0, by + box_h)
    ctx.close_path()
    ctx.set_source_rgba(0.06, 0.065, 0.09, 0.92)
    ctx.fill()

    # Text
    text_x = bx + pad_x
    text_y = by + box_h * 0.5 + 13.0
    ctx.set_source_rgb(*WHITE_FIG)
    ctx.move_to(text_x, text_y)
    ctx.show_text(part1)
    ctx.set_source_rgb(*highlight_col)
    ctx.move_to(text_x + ext1.x_advance, text_y)
    ctx.show_text(part2)


# ---------------------------------------------------------------------------
# LANE ENVIRONMENT & PROPS RENDERER
# ---------------------------------------------------------------------------
def draw_lane(
    ctx: cairo.Context,
    lane_idx: int,
    label: str,
    label_color: Tuple[float, float, float],
    state: Dict,
    t: float,
) -> None:
    ly = LANE_Y[lane_idx]
    floor_y = ly + FLOOR_OFFSET

    ctx.save()
    # Clip strictly to this lane
    ctx.rectangle(0, ly, WIDTH, LANE_H)
    ctx.clip()

    # 1. Chamber dark vertical gradient background
    bg_grad = cairo.LinearGradient(0, ly, 0, ly + LANE_H)
    bg_grad.add_color_stop_rgb(0.0, 0.032, 0.035, 0.048)
    bg_grad.add_color_stop_rgb(0.75, 0.048, 0.052, 0.070)
    bg_grad.add_color_stop_rgb(1.0, 0.025, 0.027, 0.036)
    ctx.set_source(bg_grad)
    ctx.rectangle(0, ly, WIDTH, LANE_H)
    ctx.fill()

    # Subtle concrete panel seams on back wall
    ctx.set_source_rgba(0.14, 0.15, 0.19, 0.35)
    ctx.set_line_width(1.5)
    for vx in range(180, DOOR_X, 170):
        ctx.move_to(vx, ly + 40)
        ctx.line_to(vx, floor_y)
        ctx.stroke()

    # 2. Overhead warm amber spotlight cone
    spot_a = state["spotlight"]
    if spot_a > 0.01:
        spot = cairo.RadialGradient(500.0, ly + 25.0, 20.0, 500.0, ly + 260.0, 440.0)
        spot.add_color_stop_rgba(0.0, AMBER_LIGHT[0], AMBER_LIGHT[1], AMBER_LIGHT[2], 0.24 * spot_a)
        spot.add_color_stop_rgba(0.55, AMBER_LIGHT[0], AMBER_LIGHT[1], AMBER_LIGHT[2], 0.07 * spot_a)
        spot.add_color_stop_rgba(1.0, AMBER_LIGHT[0], AMBER_LIGHT[1], AMBER_LIGHT[2], 0.0)
        ctx.set_source(spot)
        ctx.rectangle(0, ly, WIDTH, LANE_H)
        ctx.fill()

        # Ceiling lamp fixture
        ctx.set_source_rgb(0.16, 0.17, 0.21)
        ctx.rectangle(465.0, ly, 70.0, 14.0)
        ctx.fill()
        ctx.set_source_rgba(AMBER_LIGHT[0], AMBER_LIGHT[1], AMBER_LIGHT[2], 0.9 * spot_a)
        ctx.rectangle(476.0, ly + 12.0, 48.0, 5.0)
        ctx.fill()

    # 3. Left steel wall + recessed dust-covered counterweight lever
    ctx.set_source_rgb(*WALL_STEEL)
    ctx.rectangle(0, ly, 92.0, floor_y - ly)
    ctx.fill()
    ctx.set_source_rgb(*WALL_TRIM)
    ctx.rectangle(86.0, ly, 8.0, floor_y - ly)
    ctx.fill()

    # Hairline golden light seam behind the counterweight lever box
    lg = state["lever_glow"]
    pivot_x, pivot_y = LEVER_X, ly + LEVER_Y_OFF
    if lg > 0.01:
        # Soft golden light leaking out from the recess behind the lever
        lgrad = cairo.RadialGradient(pivot_x - 16.0, pivot_y, 3.0, pivot_x + 15.0, pivot_y, 95.0)
        lgrad.add_color_stop_rgba(0.0, GOLD_BRIGHT[0], GOLD_BRIGHT[1], GOLD_BRIGHT[2], 0.75 * lg)
        lgrad.add_color_stop_rgba(0.45, GOLD[0], GOLD[1], GOLD[2], 0.22 * lg)
        lgrad.add_color_stop_rgba(1.0, GOLD[0], GOLD[1], GOLD[2], 0.0)
        ctx.set_source(lgrad)
        ctx.arc(pivot_x, pivot_y, 95.0, 0, 2 * math.pi)
        ctx.fill()

        # Crisp vertical golden slit
        ctx.set_source_rgba(GOLD_BRIGHT[0], GOLD_BRIGHT[1], GOLD_BRIGHT[2], 0.95 * lg)
        ctx.rectangle(92.0, pivot_y - 34.0, 4.0, 68.0)
        ctx.fill()

    # Lever mounting box
    ctx.set_source_rgb(0.14, 0.15, 0.19)
    ctx.rectangle(94.0, pivot_y - 30.0, 24.0, 60.0)
    ctx.fill()
    ctx.set_source_rgb(0.28, 0.30, 0.36)
    ctx.set_line_width(2.0)
    ctx.rectangle(94.0, pivot_y - 30.0, 24.0, 60.0)
    ctx.stroke()

    # Lever arm & handle
    ang = state["lever_angle"]
    tip_x = pivot_x + math.cos(ang) * 56.0
    tip_y = pivot_y - math.sin(ang) * 56.0
    ctx.set_source_rgb(0.55, 0.58, 0.64)
    ctx.set_line_width(7.0)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(pivot_x, pivot_y)
    ctx.line_to(tip_x, tip_y)
    ctx.stroke()

    # Golden handle grip knob
    knob_col = lerp_rgb((0.45, 0.47, 0.52), GOLD, max(0.35, lg))
    ctx.set_source_rgb(*knob_col)
    ctx.arc(tip_x, tip_y, 9.5, 0, 2 * math.pi)
    ctx.fill()

    # Overhead mechanical conduit pipe from lever to vault door
    ctx.set_source_rgba(0.18, 0.20, 0.25, 0.9)
    ctx.set_line_width(6.0)
    ctx.move_to(106.0, pivot_y - 30.0)
    ctx.line_to(106.0, ly + 18.0)
    ctx.line_to(DOOR_X + 35.0, ly + 18.0)
    ctx.line_to(DOOR_X + 35.0, ly + 115.0)
    ctx.stroke()

    # Golden energy pulse racing along the conduit when Observation pulls the lever (28.0..30.0s)
    if lane_idx == 2 and 27.8 <= t <= 30.2:
        pu = seg_t(t, 27.8, 29.8)
        px = lerp(106.0, DOOR_X + 35.0, pu)
        pulse_grad = cairo.RadialGradient(px, ly + 18.0, 4.0, px, ly + 18.0, 48.0)
        pulse_grad.add_color_stop_rgba(0.0, 1.0, 0.95, 0.65, 0.95)
        pulse_grad.add_color_stop_rgba(0.5, GOLD[0], GOLD[1], GOLD[2], 0.45)
        pulse_grad.add_color_stop_rgba(1.0, GOLD[0], GOLD[1], GOLD[2], 0.0)
        ctx.set_source(pulse_grad)
        ctx.arc(px, ly + 18.0, 48.0, 0, 2 * math.pi)
        ctx.fill()

    # 4. Blazing Golden Corridor behind the Vault Door (revealed when door_open > 0)
    door_open = state["door_open"]
    door_top = ly + 115.0
    door_h = floor_y - door_top
    if door_open > 0.005:
        # Interior golden doorway glow
        g_corridor = cairo.LinearGradient(DOOR_X, 0, WIDTH, 0)
        g_corridor.add_color_stop_rgb(0.0, GOLD[0], GOLD[1], GOLD[2])
        g_corridor.add_color_stop_rgb(0.5, GOLD_BRIGHT[0], GOLD_BRIGHT[1], GOLD_BRIGHT[2])
        g_corridor.add_color_stop_rgb(1.0, 1.0, 0.98, 0.85)
        ctx.set_source(g_corridor)
        ctx.rectangle(DOOR_X, door_top, WIDTH - DOOR_X, door_h)
        ctx.fill()

        # Volumetric golden light spilling diagonally across the chamber floor
        spill = cairo.LinearGradient(DOOR_X, floor_y - 120, DOOR_X - 560 * door_open, floor_y)
        spill.add_color_stop_rgba(0.0, GOLD_BRIGHT[0], GOLD_BRIGHT[1], GOLD_BRIGHT[2], 0.58 * door_open)
        spill.add_color_stop_rgba(0.55, GOLD[0], GOLD[1], GOLD[2], 0.18 * door_open)
        spill.add_color_stop_rgba(1.0, GOLD[0], GOLD[1], GOLD[2], 0.0)
        ctx.set_source(spill)
        ctx.move_to(DOOR_X, door_top + door_h * (1.0 - door_open))
        ctx.line_to(DOOR_X, floor_y)
        ctx.line_to(DOOR_X - 580.0 * door_open, floor_y)
        ctx.line_to(DOOR_X - 380.0 * door_open, door_top + door_h * (1.0 - door_open) + 60.0)
        ctx.close_path()
        ctx.fill()

    # 5. Massive Iron Vault Door (slides upward smoothly as door_open goes 0 -> 1)
    slide_y = door_open * (door_h - 14.0)
    dy_top = door_top - slide_y

    # Right wall frame above door
    ctx.set_source_rgb(*WALL_STEEL)
    ctx.rectangle(DOOR_X - 10.0, ly, WIDTH - DOOR_X + 10.0, door_top - ly)
    ctx.fill()

    # The iron door slab
    ctx.save()
    ctx.rectangle(DOOR_X - 6.0, door_top, WIDTH - DOOR_X + 6.0, door_h)
    ctx.clip()

    door_grad = cairo.LinearGradient(DOOR_X, 0, WIDTH, 0)
    door_grad.add_color_stop_rgb(0.0, 0.16, 0.175, 0.21)
    door_grad.add_color_stop_rgb(0.25, 0.11, 0.12, 0.15)
    door_grad.add_color_stop_rgb(1.0, 0.07, 0.075, 0.095)
    ctx.set_source(door_grad)
    ctx.rectangle(DOOR_X, dy_top, WIDTH - DOOR_X, door_h)
    ctx.fill()

    # Heavy steel rim & rivets
    ctx.set_source_rgb(0.25, 0.27, 0.33)
    ctx.set_line_width(4.0)
    ctx.rectangle(DOOR_X + 2.0, dy_top + 2.0, WIDTH - DOOR_X - 4.0, door_h - 4.0)
    ctx.stroke()

    for ry in range(int(dy_top + 26), int(dy_top + door_h - 16), 44):
        ctx.set_source_rgb(0.30, 0.32, 0.38)
        ctx.arc(DOOR_X + 18.0, ry, 4.5, 0, 2 * math.pi)
        ctx.fill()

    # Heavy deadbolt bar (glows red if Anger jammed it, gold if Observation unlocked it)
    bolt_y = dy_top + door_h * 0.50
    bolt_col = (0.34, 0.36, 0.42)
    if state["status"] == "JAMMED":
        bolt_col = RED_SOFT
    elif door_open > 0.01:
        bolt_col = GOLD
    ctx.set_source_rgb(*bolt_col)
    ctx.rectangle(DOOR_X - 8.0, bolt_y - 12.0, 42.0, 24.0)
    ctx.fill()

    # Vault locking wheel
    wheel_cx = DOOR_X + 108.0
    wheel_cy = bolt_y
    wheel_r = 46.0
    wheel_rot = door_open * math.pi * 2.5
    ctx.set_source_rgb(0.32, 0.35, 0.42)
    ctx.set_line_width(7.0)
    ctx.arc(wheel_cx, wheel_cy, wheel_r, 0, 2 * math.pi)
    ctx.stroke()
    for k in range(5):
        a = wheel_rot + k * (2 * math.pi / 5.0)
        ctx.move_to(wheel_cx, wheel_cy)
        ctx.line_to(wheel_cx + math.cos(a) * wheel_r, wheel_cy + math.sin(a) * wheel_r)
        ctx.stroke()
    ctx.arc(wheel_cx, wheel_cy, 10.0, 0, 2 * math.pi)
    ctx.fill()
    ctx.restore()

    # 6. Floor slab + cinematic ground shadow under character
    ctx.set_source_rgb(*FLOOR_DARK)
    ctx.rectangle(0, floor_y, WIDTH, ly + LANE_H - floor_y)
    ctx.fill()
    ctx.set_source_rgb(0.18, 0.20, 0.26)
    ctx.set_line_width(2.5)
    ctx.move_to(0, floor_y)
    ctx.line_to(WIDTH, floor_y)
    ctx.stroke()

    # Ground shadow ellipse under character
    hip_x = state["pose"]["hip"][0]
    sh = cairo.RadialGradient(hip_x, floor_y + 2.0, 5.0, hip_x, floor_y + 2.0, 55.0)
    sh.add_color_stop_rgba(0.0, 0.0, 0.0, 0.0, 0.65)
    sh.add_color_stop_rgba(1.0, 0.0, 0.0, 0.0, 0.0)
    ctx.set_source(sh)
    ctx.save()
    ctx.translate(hip_x, floor_y + 2.0)
    ctx.scale(1.0, 0.22)
    ctx.arc(0, 0, 55.0, 0, 2 * math.pi)
    ctx.fill()
    ctx.restore()

    # 7. Floating atmospheric dust particles
    for p in LANE_DUST[lane_idx]:
        px = (p["x"] + p["vx"] * t + math.sin(t * 0.9 + p["phase"]) * 8.0) % (DOOR_X - 40) + 20
        py = ly + ((p["y"] + p["vy"] * t) % (FLOOR_OFFSET - 80)) + 45
        d_col = GOLD_BRIGHT if (lane_idx == 2 and px < 260 and lg > 0.4) else (0.85, 0.87, 0.92)
        ctx.set_source_rgba(d_col[0], d_col[1], d_col[2], p["alpha"] * max(0.35, spot_a))
        ctx.arc(px, py, p["r"], 0, 2 * math.pi)
        ctx.fill()

    # 8. Stick Figure Character
    pose = state["pose"]
    draw_stick_figure(
        ctx,
        hip=pose["hip"],
        torso_angle=pose["torso_angle"],
        head_tilt=pose["head_tilt"],
        facing=pose["facing"],
        l_foot=pose["l_foot"],
        r_foot=pose["r_foot"],
        l_hand=pose["l_hand"],
        r_hand=pose["r_hand"],
        color=state["color"],
        glow_color=state["glow_color"],
        glow_strength=state["glow_strength"],
        breath=state["breath"],
        scale=1.08,
    )

    # 9. Impact VFX (Red shockwave rings + directional sparks for Anger)
    for ix, iy, inten, age in state["impacts"]:
        fade = max(0.0, 1.0 - age) ** 1.5
        # Expanding shockwave ring
        rad = 14.0 + age * 95.0 * inten
        ctx.set_source_rgba(RED_GLOW[0], RED_GLOW[1], RED_GLOW[2], 0.85 * fade)
        ctx.set_line_width(5.0 * fade + 1.0)
        ctx.arc(ix, iy, rad, math.pi * 0.5, math.pi * 1.5)
        ctx.stroke()

        # Sparks flying leftward off the steel door
        for sp in range(12):
            ang_sp = math.pi * 0.65 + (sp / 11.0) * (math.pi * 0.70)
            spd = (80.0 + (sp % 4) * 48.0) * inten
            sx1 = ix + math.cos(ang_sp) * spd * age
            sy1 = iy + math.sin(ang_sp) * spd * age + 65.0 * (age * age)
            sx2 = sx1 - math.cos(ang_sp) * 16.0 * fade
            sy2 = sy1 - math.sin(ang_sp) * 16.0 * fade
            ctx.set_source_rgba(1.0, 0.45 + 0.4 * (sp % 2), 0.25, fade)
            ctx.set_line_width(3.0 * fade + 0.8)
            ctx.move_to(sx1, sy1)
            ctx.line_to(sx2, sy2)
            ctx.stroke()

    # 10. Speech Bubble (if active)
    if state["bubble"] is not None:
        p1, p2, hcol = state["bubble"]
        draw_speech_bubble(ctx, pose["hip"][0], pose["hip"][1] - 108.0, p1, p2, hcol)

    # 11. Clean Minimalist Lane HUD (Top-Left of Lane)
    set_font(ctx, 48.0, bold=True)
    ctx.set_source_rgb(*label_color)
    ctx.move_to(122.0, ly + 68.0)
    ctx.show_text(label)

    # Live counters beneath label
    set_font(ctx, 30.0, bold=True)
    hud_y = ly + 104.0
    ctx.set_source_rgba(0.86, 0.88, 0.93, 0.90)
    hud_text = f"ATTEMPTS: {state['attempts']}   |   DOOR: {state['door_pct']}%"
    ctx.move_to(122.0, hud_y)
    ctx.show_text(hud_text)

    if state["status"]:
        ext = ctx.text_extents(hud_text)
        st_col = GOLD if state["status"] == "ESCAPED" else (RED_GLOW if state["status"] == "JAMMED" else GREY_QUIT)
        ctx.set_source_rgb(*st_col)
        ctx.move_to(122.0 + ext.x_advance + 18.0, hud_y)
        ctx.show_text(state["status"])

    ctx.restore()

    # Crisp thin lane divider border
    ctx.set_source_rgba(0.22, 0.24, 0.30, 0.75)
    ctx.set_line_width(2.0)
    ctx.rectangle(0, ly, WIDTH, LANE_H)
    ctx.stroke()


# ---------------------------------------------------------------------------
# HEADER & ENDING OVERLAY
# ---------------------------------------------------------------------------
def draw_header(ctx: cairo.Context, t: float) -> None:
    # Dark header bar with subtle bottom gradient
    ctx.set_source_rgb(*BG_DARK)
    ctx.rectangle(0, 0, WIDTH, HEADER_H)
    ctx.fill()

    # Main Title: WHO BREAKS THE [GOLD: CAGE?]
    set_font(ctx, 92.0, bold=True)
    p1 = "WHO BREAKS THE "
    p2 = "CAGE?"
    e1 = ctx.text_extents(p1)
    e2 = ctx.text_extents(p2)
    tw = e1.x_advance + e2.x_advance
    tx = (WIDTH - tw) * 0.5
    ty = 132.0

    # Subtle gold glow behind "CAGE?"
    gx = tx + e1.x_advance + e2.width * 0.5
    gy = ty - 30.0
    gpat = cairo.RadialGradient(gx, gy, 10.0, gx, gy, 140.0)
    gpat.add_color_stop_rgba(0.0, GOLD[0], GOLD[1], GOLD[2], 0.24)
    gpat.add_color_stop_rgba(1.0, GOLD[0], GOLD[1], GOLD[2], 0.0)
    ctx.set_source(gpat)
    ctx.arc(gx, gy, 140.0, 0, 2 * math.pi)
    ctx.fill()

    ctx.set_source_rgb(*WHITE_FIG)
    ctx.move_to(tx, ty)
    ctx.show_text(p1)
    ctx.set_source_rgb(*GOLD)
    ctx.move_to(tx + e1.x_advance, ty)
    ctx.show_text(p2)

    # Subtitle / Arena Tag
    set_font(ctx, 32.0, bold=False)
    sub = "LOCKED IRON VAULT  •  3 MINDSETS"
    es = ctx.text_extents(sub)
    ctx.set_source_rgba(0.66, 0.69, 0.76, 0.88)
    ctx.move_to((WIDTH - es.x_advance) * 0.5, 186.0)
    ctx.show_text(sub)

    # Progress bar along bottom of header
    prog = clamp(t / DURATION)
    ctx.set_source_rgba(0.18, 0.20, 0.26, 0.7)
    ctx.rectangle(120.0, 214.0, WIDTH - 240.0, 5.0)
    ctx.fill()
    ctx.set_source_rgb(*GOLD)
    ctx.rectangle(120.0, 214.0, (WIDTH - 240.0) * prog, 5.0)
    ctx.fill()


def draw_ending_overlay(ctx: cairo.Context, t: float) -> None:
    if t < 36.2:
        return
    u = smoothstep(seg_t(t, 36.2, 37.8))

    # Subtle dark top/bottom cinematic letterbox fade for crisp readability
    top_g = cairo.LinearGradient(0, 0, 0, 560)
    top_g.add_color_stop_rgba(0.0, 0.02, 0.02, 0.03, 0.88 * u)
    top_g.add_color_stop_rgba(1.0, 0.02, 0.02, 0.03, 0.0)
    ctx.set_source(top_g)
    ctx.rectangle(0, 0, WIDTH, 560)
    ctx.fill()

    bot_g = cairo.LinearGradient(0, HEIGHT - 420, 0, HEIGHT)
    bot_g.add_color_stop_rgba(0.0, 0.02, 0.02, 0.03, 0.0)
    bot_g.add_color_stop_rgba(1.0, 0.02, 0.02, 0.03, 0.92 * u)
    ctx.set_source(bot_g)
    ctx.rectangle(0, HEIGHT - 420, WIDTH, 420)
    ctx.fill()

    # Winner Headline
    set_font(ctx, 108.0, bold=True)
    w1 = "OBSERVATION "
    w2 = "WINS."
    e1 = ctx.text_extents(w1)
    e2 = ctx.text_extents(w2)
    tx = (WIDTH - (e1.x_advance + e2.x_advance)) * 0.5
    ty = 390.0 - 20.0 * (1.0 - u)

    ctx.set_source_rgba(WHITE_FIG[0], WHITE_FIG[1], WHITE_FIG[2], u)
    ctx.move_to(tx, ty)
    ctx.show_text(w1)
    ctx.set_source_rgba(GOLD[0], GOLD[1], GOLD[2], u)
    ctx.move_to(tx + e1.x_advance, ty)
    ctx.show_text(w2)

    # Moral / CTA
    u2 = smoothstep(seg_t(t, 37.2, 38.6))
    if u2 > 0.01:
        set_font(ctx, 44.0, bold=True)
        cta = "FORCE HITS THE WALL.  VISION FINDS THE EXIT."
        ec = ctx.text_extents(cta)
        ctx.set_source_rgba(0.92, 0.93, 0.96, 0.92 * u2)
        ctx.move_to((WIDTH - ec.x_advance) * 0.5, HEIGHT - 205.0)
        ctx.show_text(cta)

        set_font(ctx, 48.0, bold=True)
        q = "WHICH ONE ARE YOU?"
        eq = ctx.text_extents(q)
        ctx.set_source_rgba(GOLD[0], GOLD[1], GOLD[2], u2)
        ctx.move_to((WIDTH - eq.x_advance) * 0.5, HEIGHT - 130.0)
        ctx.show_text(q)


# ---------------------------------------------------------------------------
# FULL FRAME RENDERER + FAST GAUSSIAN BLOOM
# ---------------------------------------------------------------------------
def render_frame_bgr(frame_idx: int) -> np.ndarray:
    t = frame_idx / FPS
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, WIDTH, HEIGHT)
    ctx = cairo.Context(surface)
    ctx.set_antialias(cairo.ANTIALIAS_BEST)

    # Primary background
    ctx.set_source_rgb(*BG_DARK)
    ctx.rectangle(0, 0, WIDTH, HEIGHT)
    ctx.fill()

    # Compute character & lane states
    st_comp = get_complaint_state(t, LANE_Y[0])
    st_ang = get_anger_state(t, LANE_Y[1])
    st_obs = get_observation_state(t, LANE_Y[2])

    # Apply cinematic camera transform to the 3-lane stage
    zoom, fx, fy, sx, sy = get_camera(t)
    ctx.save()
    ctx.translate(WIDTH * 0.5 + sx, HEIGHT * 0.5 + sy)
    ctx.scale(zoom, zoom)
    ctx.translate(-fx, -fy)

    draw_lane(ctx, 0, "COMPLAINT", GREY_QUIT if st_comp["status"] == "QUIT" else WHITE_FIG, st_comp, t)
    draw_lane(ctx, 1, "ANGER", RED_GLOW if st_ang["glow_strength"] > 0.25 else WHITE_FIG, st_ang, t)
    draw_lane(ctx, 2, "OBSERVATION", GOLD if t >= 24.5 else WHITE_FIG, st_obs, t)

    ctx.restore()

    # Keep title header crisp on wide shots; smoothly fade header during deep close-ups
    header_alpha = clamp(1.0 - (zoom - 1.15) * 1.8)
    if header_alpha > 0.02:
        ctx.save()
        ctx.push_group()
        draw_header(ctx, t)
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(header_alpha)
        ctx.restore()

    # Ending title & CTA overlay
    draw_ending_overlay(ctx, t)

    # Convert Cairo BGRA buffer to BGR NumPy array
    buf = np.frombuffer(surface.get_data(), dtype=np.uint8).reshape((HEIGHT, WIDTH, 4))
    bgr = buf[:, :, :3].copy()

    # Fast soft Gaussian bloom on bright highlights (1/4-res blur for cinematic glow)
    small = cv2.resize(bgr, (WIDTH // 4, HEIGHT // 4), interpolation=cv2.INTER_AREA)
    bright = cv2.threshold(small, 175, 255, cv2.THRESH_TOZERO)[1]
    bloom = cv2.GaussianBlur(bright, (0, 0), sigmaX=7.5, sigmaY=7.5)
    bloom_up = cv2.resize(bloom, (WIDTH, HEIGHT), interpolation=cv2.INTER_LINEAR)
    bgr = cv2.addWeighted(bgr, 1.0, bloom_up, 0.38, 0)

    return bgr


# ---------------------------------------------------------------------------
# WORKER & CLI ENTRYPOINTS
# ---------------------------------------------------------------------------
def _render_chunk(args: Tuple[int, int, str]) -> str:
    start_f, end_f, out_path = args
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-pix_fmt", "bgr24", "-s", f"{WIDTH}x{HEIGHT}", "-r", str(FPS),
        "-i", "-",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
        "-preset", "medium", "-an",
        out_path,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None
    try:
        for f in range(start_f, end_f):
            frame = render_frame_bgr(f)
            proc.stdin.write(frame.tobytes())
    finally:
        proc.stdin.close()
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"FFmpeg chunk encoder failed with exit code {ret}")
    return out_path


def render_keyframes(out_dir: str) -> None:
    os.makedirs(out_dir, exist_ok=True)
    keyframes = [
        ("kf1_opening_2s.png", int(2.0 * FPS)),
        ("kf2_early_action_8s.png", int(8.2 * FPS)),
        ("kf3_anger_climax_14s.png", int(14.35 * FPS)),
        ("kf4_contrast_20s.png", int(20.5 * FPS)),
        ("kf5_lever_pull_27s.png", int(27.8 * FPS)),
        ("kf6_vault_open_33s.png", int(33.5 * FPS)),
        ("kf7_ending_38s.png", int(38.8 * FPS)),
    ]
    for name, fidx in keyframes:
        img = render_frame_bgr(fidx)
        path = os.path.join(out_dir, name)
        cv2.imwrite(path, img)
        print(f"Saved keyframe: {path} (frame {fidx}, t={fidx/FPS:.2f}s)")


def render_motion_strip(out_dir: str) -> None:
    """Renders a 2x4 contact sheet of key motion transitions for QA Stage 2."""
    os.makedirs(out_dir, exist_ok=True)
    times = [6.4, 12.4, 16.5, 25.5, 27.0, 28.5, 31.5, 36.0]
    thumbs = []
    for tm in times:
        img = render_frame_bgr(int(tm * FPS))
        th = cv2.resize(img, (270, 480), interpolation=cv2.INTER_AREA)
        cv2.putText(th, f"t={tm:.1f}s", (12, 34), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (66, 197, 245), 2, cv2.LINE_AA)
        thumbs.append(th)
    row1 = np.hstack(thumbs[:4])
    row2 = np.hstack(thumbs[4:])
    sheet = np.vstack([row1, row2])
    path = os.path.join(out_dir, "qa_motion_strip.png")
    cv2.imwrite(path, sheet)
    print(f"Saved motion QA strip: {path}")


def render_video(out_mp4: str, workers: int = 2) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(out_mp4)), exist_ok=True)
    t0 = time.time()
    workers = max(1, min(workers, mp.cpu_count()))
    tmp_dir = os.path.dirname(os.path.abspath(out_mp4))
    chunk_size = math.ceil(TOTAL_FRAMES / workers)
    tasks = []
    for i in range(workers):
        sf = i * chunk_size
        ef = min(TOTAL_FRAMES, (i + 1) * chunk_size)
        if sf < ef:
            tasks.append((sf, ef, os.path.join(tmp_dir, f"_chunk_{i}.mp4")))

    print(f"Rendering {TOTAL_FRAMES} frames ({DURATION:.1f}s @ {FPS} FPS) across {len(tasks)} workers...")
    if len(tasks) == 1:
        chunk_paths = [_render_chunk(tasks[0])]
    else:
        with mp.Pool(len(tasks)) as pool:
            chunk_paths = pool.map(_render_chunk, tasks)

    # Concatenate chunks losslessly into final faststart MP4
    concat_file = os.path.join(tmp_dir, "_concat_list.txt")
    with open(concat_file, "w", encoding="utf-8") as f:
        for cp in chunk_paths:
            f.write(f"file '{os.path.abspath(cp)}'\n")

    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "concat", "-safe", "0", "-i", concat_file,
            "-c", "copy", "-an", "-movflags", "+faststart",
            out_mp4,
        ],
        check=True,
    )

    # Cleanup temporary chunks
    os.remove(concat_file)
    for cp in chunk_paths:
        if os.path.exists(cp):
            os.remove(cp)

    elapsed = time.time() - t0
    print(f"Rendered final MP4: {out_mp4} in {elapsed:.1f}s ({TOTAL_FRAMES/elapsed:.1f} fps)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Render WHO BREAKS THE CAGE? (Locked Iron Vault Door)")
    parser.add_argument("--keyframes", type=str, help="Directory to save QA Stage 1 keyframe PNGs")
    parser.add_argument("--motion-strip", type=str, help="Directory to save QA Stage 2 motion contact sheet")
    parser.add_argument("--render", type=str, help="Output path for final 1080x1920 60fps MP4")
    parser.add_argument("--workers", type=int, default=2, help="Parallel render workers")
    args = parser.parse_args()

    if args.keyframes:
        render_keyframes(args.keyframes)
    if args.motion_strip:
        render_motion_strip(args.motion_strip)
    if args.render:
        render_video(args.render, workers=args.workers)
    if not (args.keyframes or args.motion_strip or args.render):
        parser.print_help()


if __name__ == "__main__":
    main()
