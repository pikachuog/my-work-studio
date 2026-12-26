"""Easing functions, vector helpers, and 2-bone analytical IK solver."""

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


def ease_out_back(t: float, c1: float = 1.70158) -> float:
    t = clamp(t)
    c3 = c1 + 1.0
    return 1.0 + c3 * ((t - 1.0) ** 3) + c1 * ((t - 1.0) ** 2)


def solve_ik_2bone(root: Vec2, target: Vec2, len1: float, len2: float, bend_dir: float = 1.0) -> Tuple[Vec2, Vec2]:
    dx, dy = target[0] - root[0], target[1] - root[1]
    dist = math.hypot(dx, dy)
    min_d = max(1e-4, abs(len1 - len2) + 0.01)
    max_d = max(min_d, (len1 + len2) - 0.01)
    if dist < 1e-5:
        dx, dy, dist = 1.0, 0.0, 1.0
    d = clamp(dist, min_d, max_d)
    ux, uy = dx / dist, dy / dist
    cos_a = clamp((len1 * len1 + d * d - len2 * len2) / (2.0 * len1 * d), -1.0, 1.0)
    sin_a = math.sqrt(max(0.0, 1.0 - cos_a * cos_a))
    px, py = -uy * bend_dir, ux * bend_dir
    return (root[0] + (ux * cos_a + px * sin_a) * len1, root[1] + (uy * cos_a + py * sin_a) * len1), (root[0] + ux * d, root[1] + uy * d)


def solve_ik_prefer_dir(root: Vec2, target: Vec2, len1: float, len2: float, prefer_dx: float, prefer_dy: float = 0.0) -> Tuple[Vec2, Vec2]:
    jp, ep = solve_ik_2bone(root, target, len1, len2, 1.0)
    jn, _ = solve_ik_2bone(root, target, len1, len2, -1.0)
    mx, my = 0.5 * (root[0] + ep[0]), 0.5 * (root[1] + ep[1])
    if (jp[0] - mx) * prefer_dx + (jp[1] - my) * prefer_dy >= (jn[0] - mx) * prefer_dx + (jn[1] - my) * prefer_dy:
        return jp, ep
    return jn, ep
