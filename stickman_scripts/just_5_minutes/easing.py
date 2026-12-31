"""Easing curves, color math, Bezier curves, and 2-bone IK solver for 'JUST 5 MINUTES'."""
from __future__ import annotations

import math
from typing import Tuple

Vec2 = Tuple[float, float]
RGB = Tuple[int, int, int]


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else (hi if v > hi else v)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def lerp2(a: Vec2, b: Vec2, t: float) -> Vec2:
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def lerp_col(a: RGB, b: RGB, t: float) -> RGB:
    t = clamp(t)
    return (
        int(round(a[0] + (b[0] - a[0]) * t)),
        int(round(a[1] + (b[1] - a[1]) * t)),
        int(round(a[2] + (b[2] - a[2]) * t)),
    )


def norm_t(t: float, t0: float, t1: float) -> float:
    if t1 <= t0:
        return 1.0 if t >= t1 else 0.0
    return clamp((t - t0) / (t1 - t0))


def smoothstep(x: float) -> float:
    x = clamp(x)
    return x * x * (3.0 - 2.0 * x)


def smootherstep(x: float) -> float:
    x = clamp(x)
    return x * x * x * (x * (x * 6.0 - 15.0) + 10.0)


def ease_in_out_sine(x: float) -> float:
    x = clamp(x)
    return 0.5 - 0.5 * math.cos(math.pi * x)


def ease_out_cubic(x: float) -> float:
    x = clamp(x)
    u = 1.0 - x
    return 1.0 - u * u * u


def ease_out_back(x: float, s: float = 1.55) -> float:
    x = clamp(x)
    u = x - 1.0
    return 1.0 + u * u * ((s + 1.0) * u + s)


def hash1(n: float) -> float:
    s = math.sin(n * 127.1 + 311.7) * 43758.5453123
    return s - math.floor(s)


def solve_ik_prefer_dir(
    root: Vec2, target: Vec2, l1: float, l2: float, prefer_dx: float = 1.0, prefer_dy: float = 0.0
) -> Tuple[Vec2, Vec2]:
    dx = target[0] - root[0]
    dy = target[1] - root[1]
    dist = math.hypot(dx, dy)
    min_d = abs(l1 - l2) + 1e-3
    max_d = (l1 + l2) - 1e-3
    d = clamp(dist, min_d, max_d)
    ux, uy = (1.0, 0.0) if dist < 1e-6 else (dx / dist, dy / dist)
    cos_a = clamp((l1 * l1 + d * d - l2 * l2) / (2.0 * l1 * d), -1.0, 1.0)
    ang = math.acos(cos_a)
    base = math.atan2(uy, ux)
    j1 = (root[0] + math.cos(base + ang) * l1, root[1] + math.sin(base + ang) * l1)
    j2 = (root[0] + math.cos(base - ang) * l1, root[1] + math.sin(base - ang) * l1)
    mid = (root[0] + ux * d * 0.5, root[1] + uy * d * 0.5)
    d1 = (j1[0] - mid[0]) * prefer_dx + (j1[1] - mid[1]) * prefer_dy
    d2 = (j2[0] - mid[0]) * prefer_dx + (j2[1] - mid[1]) * prefer_dy
    joint = j1 if d1 >= d2 else j2
    end = (root[0] + ux * d, root[1] + uy * d) if dist > max_d else target
    return joint, end


def quad_bezier(p0: Vec2, p1: Vec2, p2: Vec2, steps: int = 12) -> list[Vec2]:
    pts = []
    for i in range(steps + 1):
        u = i / steps
        inv = 1.0 - u
        pts.append((
            inv * inv * p0[0] + 2 * inv * u * p1[0] + u * u * p2[0],
            inv * inv * p0[1] + 2 * inv * u * p1[1] + u * u * p2[1],
        ))
    return pts
