"""Math, easing curves, 2-bone IK, and spline/catenary helpers for 'Seen'."""

from __future__ import annotations

import math
from typing import List, Tuple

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


def scale_col(c: RGB, factor: float) -> RGB:
    f = max(0.0, factor)
    return (
        min(255, int(round(c[0] * f))),
        min(255, int(round(c[1] * f))),
        min(255, int(round(c[2] * f))),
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


def ease_in_cubic(x: float) -> float:
    x = clamp(x)
    return x * x * x


def ease_out_quad(x: float) -> float:
    x = clamp(x)
    u = 1.0 - x
    return 1.0 - u * u


def ease_out_back(x: float, s: float = 1.45) -> float:
    x = clamp(x)
    u = x - 1.0
    return 1.0 + u * u * ((s + 1.0) * u + s)


def solve_ik_prefer_dir(
    root: Vec2,
    target: Vec2,
    l1: float,
    l2: float,
    prefer_dx: float = 1.0,
    prefer_dy: float = 0.0,
) -> Tuple[Vec2, Vec2]:
    """2-bone analytical IK choosing the bend solution matching (prefer_dx, prefer_dy)."""
    dx = target[0] - root[0]
    dy = target[1] - root[1]
    dist = math.hypot(dx, dy)
    min_d = abs(l1 - l2) + 1e-3
    max_d = (l1 + l2) - 1e-3
    d = clamp(dist, min_d, max_d)

    if dist < 1e-6:
        ux, uy = 1.0, 0.0
    else:
        ux, uy = dx / dist, dy / dist

    cos_a = clamp((l1 * l1 + d * d - l2 * l2) / (2.0 * l1 * d), -1.0, 1.0)
    ang = math.acos(cos_a)
    base = math.atan2(uy, ux)

    # Candidate A and B for middle joint
    a1 = base + ang
    a2 = base - ang
    j1 = (root[0] + math.cos(a1) * l1, root[1] + math.sin(a1) * l1)
    j2 = (root[0] + math.cos(a2) * l1, root[1] + math.sin(a2) * l1)

    mid = (root[0] + ux * d * 0.5, root[1] + uy * d * 0.5)
    d1 = (j1[0] - mid[0]) * prefer_dx + (j1[1] - mid[1]) * prefer_dy
    d2 = (j2[0] - mid[0]) * prefer_dx + (j2[1] - mid[1]) * prefer_dy
    joint = j1 if d1 >= d2 else j2

    end = (root[0] + ux * d, root[1] + uy * d) if dist > max_d else target
    return joint, end


def quad_bezier(p0: Vec2, p1: Vec2, p2: Vec2, steps: int = 16) -> List[Vec2]:
    pts: List[Vec2] = []
    for i in range(steps + 1):
        u = i / float(steps)
        iu = 1.0 - u
        x = iu * iu * p0[0] + 2.0 * iu * u * p1[0] + u * u * p2[0]
        y = iu * iu * p0[1] + 2.0 * iu * u * p1[1] + u * u * p2[1]
        pts.append((x, y))
    return pts


def cubic_bezier(p0: Vec2, p1: Vec2, p2: Vec2, p3: Vec2, steps: int = 24) -> List[Vec2]:
    pts: List[Vec2] = []
    for i in range(steps + 1):
        u = i / float(steps)
        iu = 1.0 - u
        x = (iu ** 3) * p0[0] + 3 * (iu ** 2) * u * p1[0] + 3 * iu * (u ** 2) * p2[0] + (u ** 3) * p3[0]
        y = (iu ** 3) * p0[1] + 3 * (iu ** 2) * u * p1[1] + 3 * iu * (u ** 2) * p2[1] + (u ** 3) * p3[1]
        pts.append((x, y))
    return pts


def sample_polyline_partial(pts: List[Vec2], frac: float) -> Tuple[List[Vec2], Vec2]:
    """Return prefix polyline up to normalized arc-length `frac` (0..1) plus exact tip point."""
    if not pts:
        return [], (0.0, 0.0)
    if len(pts) == 1 or frac <= 0.0:
        return [pts[0]], pts[0]
    if frac >= 1.0:
        return list(pts), pts[-1]

    segs = [math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1)]
    total = sum(segs)
    if total < 1e-6:
        return [pts[0]], pts[0]

    target = total * clamp(frac)
    acc = 0.0
    out = [pts[0]]
    for i, sl in enumerate(segs):
        if acc + sl >= target:
            u = (target - acc) / max(1e-6, sl)
            tip = lerp2(pts[i], pts[i + 1], u)
            out.append(tip)
            return out, tip
        acc += sl
        out.append(pts[i + 1])
    return out, pts[-1]


def catenary_points(
    p0: Vec2,
    p1: Vec2,
    sag: float,
    steps: int = 36,
    tremble_amp: float = 0.0,
    t: float = 0.0,
    freq: float = 16.0,
) -> List[Vec2]:
    """Generate a natural sagging thread between p0 and p1 with optional delicate tremble."""
    pts: List[Vec2] = []
    dx = p1[0] - p0[0]
    dy = p1[1] - p0[1]
    L = max(1e-4, math.hypot(dx, dy))
    nx, ny = -dy / L, dx / L  # normal perpendicular to chord

    for i in range(steps + 1):
        u = i / float(steps)
        # Parabolic-catenary envelope: 0 at endpoints, peak at middle
        env = 4.0 * u * (1.0 - u)
        bx = lerp(p0[0], p1[0], u)
        by = lerp(p0[1], p1[1], u) + sag * (env ** 1.15)
        if tremble_amp > 0.0:
            # Multi-harmonic nervous thread shimmer, pinned cleanly at endpoints
            w = (
                math.sin(u * math.pi * 3.0 + t * freq) * 0.60
                + math.sin(u * math.pi * 7.0 - t * freq * 1.65) * 0.28
                + math.sin(u * math.pi * 11.0 + t * freq * 2.3) * 0.12
            ) * env * tremble_amp
            bx += nx * w
            by += ny * w
        pts.append((bx, by))
    return pts
