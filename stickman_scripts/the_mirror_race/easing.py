"""Easing functions, interpolation helpers, and 2-bone analytical IK solver."""

from __future__ import annotations

import math
from typing import Tuple

Vec2 = Tuple[float, float]


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else (hi if v > hi else v)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def lerp2(a: Vec2, b: Vec2, t: float) -> Vec2:
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def norm_t(t: float, t0: float, t1: float) -> float:
    if t1 <= t0:
        return 1.0 if t >= t1 else 0.0
    return clamp((t - t0) / (t1 - t0))


def ease_in_out_sine(t: float) -> float:
    t = clamp(t)
    return -(math.cos(math.pi * t) - 1.0) * 0.5


def ease_out_cubic(t: float) -> float:
    t = clamp(t)
    return 1.0 - (1.0 - t) ** 3


def ease_in_cubic(t: float) -> float:
    t = clamp(t)
    return t * t * t


def smoothstep(t: float) -> float:
    t = clamp(t)
    return t * t * (3.0 - 2.0 * t)


def smootherstep(t: float) -> float:
    t = clamp(t)
    return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)


def ease_out_back(t: float, c1: float = 1.70158) -> float:
    t = clamp(t)
    c3 = c1 + 1.0
    return 1.0 + c3 * ((t - 1.0) ** 3) + c1 * ((t - 1.0) ** 2)


def solve_ik_2bone(
    root: Vec2,
    target: Vec2,
    len1: float,
    len2: float,
    bend_dir: float = 1.0,
) -> Tuple[Vec2, Vec2]:
    dx = target[0] - root[0]
    dy = target[1] - root[1]
    dist = math.hypot(dx, dy)
    min_d = max(1e-4, abs(len1 - len2) + 0.01)
    max_d = max(min_d, (len1 + len2) - 0.01)
    if dist < 1e-5:
        dx, dy, dist = 1.0, 0.0, 1.0
    d = clamp(dist, min_d, max_d)
    ux = dx / dist
    uy = dy / dist
    cos_a = clamp((len1 * len1 + d * d - len2 * len2) / (2.0 * len1 * d), -1.0, 1.0)
    sin_a = math.sqrt(max(0.0, 1.0 - cos_a * cos_a))
    px = -uy * bend_dir
    py = ux * bend_dir
    jx = root[0] + (ux * cos_a + px * sin_a) * len1
    jy = root[1] + (uy * cos_a + py * sin_a) * len1
    return (jx, jy), (root[0] + ux * d, root[1] + uy * d)


def solve_ik_prefer_dir(
    root: Vec2,
    target: Vec2,
    len1: float,
    len2: float,
    prefer_dx: float,
    prefer_dy: float = 0.0,
) -> Tuple[Vec2, Vec2]:
    j_pos, e_pos = solve_ik_2bone(root, target, len1, len2, bend_dir=1.0)
    j_neg, _ = solve_ik_2bone(root, target, len1, len2, bend_dir=-1.0)
    mx = 0.5 * (root[0] + e_pos[0])
    my = 0.5 * (root[1] + e_pos[1])
    if (j_pos[0] - mx) * prefer_dx + (j_pos[1] - my) * prefer_dy >= (j_neg[0] - mx) * prefer_dx + (j_neg[1] - my) * prefer_dy:
        return j_pos, e_pos
    return j_neg, e_pos
