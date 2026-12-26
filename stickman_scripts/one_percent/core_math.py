"""Math, easing functions, color helpers, and 2-bone inverse kinematics solver."""

import math
from typing import Tuple

Vec2 = Tuple[float, float]
RGB = Tuple[int, int, int]
RGBA = Tuple[int, int, int, int]


def clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if x < lo else (hi if x > hi else x)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def inv_lerp(a: float, b: float, x: float) -> float:
    if abs(b - a) < 1e-9:
        return 0.0
    return clamp((x - a) / (b - a), 0.0, 1.0)


def remap(x: float, a: float, b: float, c: float, d: float, ease_fn=None) -> float:
    t = inv_lerp(a, b, x)
    if ease_fn is not None:
        t = ease_fn(t)
    return lerp(c, d, t)


def smoothstep(t: float) -> float:
    t = clamp(t)
    return t * t * (3.0 - 2.0 * t)


def smootherstep(t: float) -> float:
    t = clamp(t)
    return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)


def ease_in_out_sine(t: float) -> float:
    t = clamp(t)
    return 0.5 * (1.0 - math.cos(math.pi * t))


def ease_out_cubic(t: float) -> float:
    t = clamp(t)
    u = 1.0 - t
    return 1.0 - u * u * u


def ease_in_cubic(t: float) -> float:
    t = clamp(t)
    return t * t * t


def ease_in_out_cubic(t: float) -> float:
    t = clamp(t)
    if t < 0.5:
        return 4.0 * t * t * t
    return 1.0 - ((-2.0 * t + 2.0) ** 3) / 2.0


def ease_out_expo(t: float) -> float:
    t = clamp(t)
    return 1.0 if t >= 1.0 else 1.0 - (2.0 ** (-10.0 * t))


def ease_out_back(t: float, s: float = 1.45) -> float:
    t = clamp(t)
    u = t - 1.0
    return 1.0 + (s + 1.0) * (u ** 3) + s * (u ** 2)


def lerp_rgb(c1: RGB, c2: RGB, t: float) -> RGB:
    t = clamp(t)
    return (
        int(round(lerp(c1[0], c2[0], t))),
        int(round(lerp(c1[1], c2[1], t))),
        int(round(lerp(c1[2], c2[2], t))),
    )


def solve_ik_2bone(
    root: Vec2,
    target: Vec2,
    len1: float,
    len2: float,
    bend_dir: float = 1.0,
) -> Tuple[Vec2, Vec2]:
    """Solve planar 2-bone inverse kinematics using the law of cosines.

    Screen coordinates (+y down):
        When facing right:
            bend_dir = -1.0 -> knee bends forward (+x)
            bend_dir = +1.0 -> elbow bends backward (-x)
    """
    dx = target[0] - root[0]
    dy = target[1] - root[1]
    dist = math.hypot(dx, dy)

    min_d = abs(len1 - len2) + 1e-4
    max_d = (len1 + len2) - 1e-4
    clamped_d = clamp(dist, min_d, max_d)

    if dist < 1e-6:
        ux, uy = 1.0, 0.0
    else:
        ux, uy = dx / dist, dy / dist

    cos_a = clamp(
        (len1 * len1 + clamped_d * clamped_d - len2 * len2)
        / (2.0 * len1 * clamped_d),
        -1.0,
        1.0,
    )
    sin_a = math.sqrt(max(0.0, 1.0 - cos_a * cos_a))

    px = -uy * bend_dir
    py = ux * bend_dir

    mid = (
        root[0] + ux * (len1 * cos_a) + px * (len1 * sin_a),
        root[1] + uy * (len1 * cos_a) + py * (len1 * sin_a),
    )
    end = (
        root[0] + ux * clamped_d,
        root[1] + uy * clamped_d,
    )
    return mid, end
