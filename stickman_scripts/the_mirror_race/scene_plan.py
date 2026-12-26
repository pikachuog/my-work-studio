"""Single source of truth for shots, cues, positions, day counter, and camera in The Mirror Race."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import List, Tuple

from config import STRIDE_HERO_PX
from easing import (
    clamp,
    lerp,
    norm_t,
    ease_in_out_sine,
    ease_out_cubic,
    ease_in_cubic,
    smootherstep,
)

# 11 shots across 55.0 s
SHOTS = [
    ("S1", 0.0, 3.0, "Hook: starting blocks & pistol crack"),
    ("S2", 3.0, 9.0, "Lap 1: falling behind the giants"),
    ("S3", 9.0, 15.0, "Lap 2: pushing harder & tripping"),
    ("S4", 15.0, 20.5, "Lap 3: finishing dead last & slump"),
    ("S5", 20.5, 26.5, "Silence: the faded ghost appears"),
    ("S6", 26.5, 31.0, "The choice: rival lanes dissolve"),
    ("S7", 31.0, 37.5, "Racing yesterday-him: Day 1 -> Day 30"),
    ("S8", 37.5, 43.5, "Acceleration montage: Day 30 -> Day 250"),
    ("S9", 43.5, 48.5, "Breakthrough: flying past the giants"),
    ("S10", 48.5, 51.5, "Finish ribbon & ghost merge"),
    ("S11", 51.5, 55.0, "Ending & end card"),
]

# Exact cue timestamps shared with build_sound_design.py
CUES = {
    "pistol_crack": 1.8,
    "lap1_finish_giants": 7.8,
    "lap2_start": 9.0,
    "trip_impact": 12.6,
    "trip_recover": 13.7,
    "lap3_start": 15.0,
    "hero_collapse": 18.8,
    "silence_start": 20.5,
    "ghost_appear": 21.8,
    "hero_look_up": 23.8,
    "heartbeat": 24.8,
    "stand_up": 26.5,
    "lanes_dissolve": 28.0,
    "new_start": 30.2,
    "pass_day1": 34.2,       # first gold shockwave!
    "pass_day30": 39.2,      # second gold shockwave!
    "pass_day100": 41.6,     # third gold shockwave!
    "giants_return": 43.8,
    "pass_giant_1": 45.2,
    "pass_giant_2": 46.2,    # peak climax window 45.8 - 47.8s
    "pass_giant_3": 47.2,
    "ribbon_break": 49.0,
    "ghost_merge": 50.6,
    "end_card_in": 52.3,
    "end_card_full": 53.1,
    "end_time": 55.0,
}


def get_shot(t: float) -> Tuple[str, float, float]:
    for sid, t0, t1, _ in SHOTS:
        if t < t1 or sid == "S11":
            return sid, t0, t1
    return "S11", 51.5, 55.0


def get_hero_x(t: float) -> float:
    """Continuous world X distance (px) for the hero — drives exact zero-slip stride phase."""
    if t < 1.8:
        return 0.0
    if t < 9.0:
        # S1-S2: explodes out at 1.8s, runs ~340 px/s
        dt = t - 1.8
        accel = ease_out_cubic(clamp(dt / 0.8))
        return 340.0 * dt - 80.0 * (1.0 - accel)
    if t < 15.0:
        # S3 (Lap 2): fresh lap segment starting at x=2600, trips at 12.6..13.7
        base = 2600.0
        if t < 12.6:
            return base + 390.0 * (t - 9.0)
        if t < 13.7:
            # Skid deceleration
            u = ease_out_cubic(norm_t(t, 12.6, 13.4))
            return base + 390.0 * 3.6 + 115.0 * u
        return base + 390.0 * 3.6 + 115.0 + 300.0 * (t - 13.7)
    if t < 20.5:
        # S4 (Lap 3): exhausted jog into finish line at x=5600, collapses at 18.8
        base = 4700.0
        if t < 18.8:
            u = ease_in_out_sine(norm_t(t, 15.0, 18.8))
            return lerp(base, 5650.0, u)
        return 5650.0
    if t < 30.2:
        # S5-S6: slumped then stands up at x=5650, resets at 30.2
        return 5650.0
    if t < 37.5:
        # S7: racing Day 1 ghost -> steady accelerating run (~420 -> 520 px/s)
        dt = t - 30.2
        return 5650.0 + 410.0 * dt + 14.0 * dt * dt
    if t < 43.5:
        # S8: acceleration montage (Day 30 -> Day 250), ~620 -> 780 px/s
        x37 = 5650.0 + 410.0 * 7.3 + 14.0 * 7.3 * 7.3
        dt = t - 37.5
        return x37 + 620.0 * dt + 26.0 * dt * dt
    if t < 49.0:
        # S9-S10: blazing golden sprint past the giants (~940 px/s) into ribbon at 49.0s
        x37 = 5650.0 + 410.0 * 7.3 + 14.0 * 7.3 * 7.3
        x43 = x37 + 620.0 * 6.0 + 26.0 * 36.0
        dt = t - 43.5
        return x43 + 940.0 * dt
    if t < 50.4:
        # S10: smooth deceleration after breaking ribbon
        x49 = get_hero_x(48.9999)
        u = ease_out_cubic(norm_t(t, 49.0, 50.4))
        return x49 + 360.0 * u
    return get_hero_x(50.3999)


def get_hero_speed(t: float) -> float:
    dt = 1.0 / 60.0
    return max(0.0, (get_hero_x(t + dt) - get_hero_x(max(0.0, t - dt))) / (2.0 * dt))


def get_giant_xs(t: float) -> Tuple[float, float, float]:
    """World X positions for the 3 towering grey giants."""
    if t < 1.8:
        return (-28.0, -14.0, 0.0)
    if t < 9.0:
        dt = t - 1.8
        # Effortlessly faster than hero (~540..590 px/s)
        return (590.0 * dt, 560.0 * dt, 535.0 * dt)
    if t < 15.0:
        dt = t - 9.0
        base = 2600.0
        return (base + 610.0 * dt, base + 575.0 * dt, base + 545.0 * dt)
    if t < 20.5:
        # Already standing casually past finish line (x=5920..6080)
        return (6080.0, 6000.0, 5920.0)
    if t < 43.5:
        return (6080.0, 6000.0, 5920.0)
    # S9: giants running at ~570 px/s, positioned so hero rockets past them at 45.2, 46.2, 47.2s!
    hx_452 = get_hero_x(45.2)
    hx_462 = get_hero_x(46.2)
    hx_472 = get_hero_x(47.2)
    g1 = hx_452 + 560.0 * (t - 45.2)
    g2 = hx_462 + 575.0 * (t - 46.2)
    g3 = hx_472 + 590.0 * (t - 47.2)
    return (g1, g2, g3)


def get_ghost_state(t: float) -> Tuple[bool, float, float, float]:
    """Return (visible, ghost_x, alpha, gold_mix 0..1)."""
    if t < 21.5:
        return (False, 0.0, 0.0, 0.0)
    if t < 26.5:
        # S5: faded Day-1 ghost jogs past hero in slow motion
        alpha = ease_out_cubic(norm_t(t, 21.5, 22.8)) * 0.58
        gx = lerp(5220.0, 5920.0, norm_t(t, 21.5, 26.5))
        return (True, gx, alpha, 0.0)
    if t < 30.2:
        # S6: ghost waits calmly slightly ahead of hero on his lane
        return (True, 5780.0, 0.52, 0.12)
    if t < 34.2:
        # S7: Day 1 ghost runs ahead, hero catches and passes it right at 34.2s!
        hx_342 = get_hero_x(34.2)
        gx = lerp(5780.0, hx_342, norm_t(t, 30.2, 34.2))
        return (True, gx, 0.56, lerp(0.12, 0.85, norm_t(t, 33.2, 34.2)))
    if t < 39.2:
        # New golden Day-30 ghost snaps ahead at 34.2s, hero catches it at 39.2s!
        hx_392 = get_hero_x(39.2)
        gx = lerp(get_hero_x(34.2) + 280.0, hx_392, norm_t(t, 34.2, 39.2))
        return (True, gx, 0.68, 1.0)
    if t < 41.6:
        # Faster Day-100 golden ghost snaps ahead at 39.2s, caught at 41.6s!
        hx_416 = get_hero_x(41.6)
        gx = lerp(get_hero_x(39.2) + 270.0, hx_416, norm_t(t, 39.2, 41.6))
        return (True, gx, 0.72, 1.0)
    if t < 49.0:
        # Day-250 ghost runs right alongside / trailing as golden echo during breakthrough!
        return (True, get_hero_x(t) - 105.0, 0.42, 1.0)
    if t < 51.0:
        # Ghost slows beside hero and merges cleanly into him at 50.6s
        u = ease_in_out_sine(norm_t(t, 49.0, 50.6))
        hx = get_hero_x(t)
        gx = lerp(hx - 115.0, hx, u)
        alpha = lerp(0.55, 0.0, ease_in_cubic(norm_t(t, 50.0, 50.8)))
        return (alpha > 0.01, gx, alpha, 1.0)
    return (False, get_hero_x(t), 0.0, 1.0)


def get_giant_lanes_alpha(t: float) -> float:
    """Alpha for the 3 giant lanes (dissolve in S6, fade back in for S9 breakthrough!)."""
    if t < 28.0:
        return 1.0
    if t < 30.0:
        return 1.0 - ease_in_out_sine(norm_t(t, 28.0, 30.0))
    if t < 43.5:
        return 0.0
    if t < 44.3:
        return ease_out_cubic(norm_t(t, 43.5, 44.3))
    if t < 48.5:
        return 1.0
    if t < 49.5:
        return 1.0 - ease_in_out_sine(norm_t(t, 48.5, 49.5))
    return 0.0


def get_day_counter(t: float) -> Tuple[bool, str, bool]:
    """Return (visible, text, is_gold) for the clean top HUD badge."""
    if 3.0 <= t < 9.0:
        return (True, "LAP 1", False)
    if 9.0 <= t < 15.0:
        return (True, "LAP 2", False)
    if 15.0 <= t < 19.6:
        return (True, "LAP 3", False)
    if 31.0 <= t < 49.0:
        if t < 34.2:
            d = int(round(lerp(1, 12, norm_t(t, 31.0, 34.2))))
            return (True, f"DAY {d}", False)
        if t < 39.2:
            d = int(round(lerp(15, 60, norm_t(t, 34.2, 39.2))))
            return (True, f"DAY {d}", True)
        if t < 41.6:
            d = int(round(lerp(65, 140, norm_t(t, 39.2, 41.6))))
            return (True, f"DAY {d}", True)
        d = int(round(lerp(145, 365, ease_out_cubic(norm_t(t, 41.6, 48.2)))))
        return (True, f"DAY {d}", True)
    return (False, "", False)


def get_shockwaves(t: float) -> List[Tuple[float, float]]:
    """Active gold shockwave rings: list of (world_x, progress 0..1)."""
    out: List[Tuple[float, float]] = []
    for key in ("pass_day1", "pass_day30", "pass_day100", "ribbon_break"):
        ct = CUES[key]
        if ct <= t <= ct + 0.75:
            out.append((get_hero_x(ct), norm_t(t, ct, ct + 0.75)))
    return out


def get_camera_shake(t: float) -> Tuple[float, float]:
    # Trip jolt at 12.6s, pistol kick at 1.8s, subtle speed buzz during peak breakthrough
    if 1.8 <= t <= 2.02:
        dt = t - 1.8
        amp = 10.0 * math.exp(-dt * 18.0)
        return (math.sin(dt * 110.0) * amp, math.cos(dt * 130.0) * amp * 0.6)
    if 12.6 <= t <= 12.92:
        dt = t - 12.6
        amp = 22.0 * math.exp(-dt * 10.0)
        return (math.sin(dt * 92.0) * amp, math.cos(dt * 115.0) * amp * 0.8)
    if 45.2 <= t <= 47.6:
        amp = 3.2
        return (math.sin(t * 78.0) * amp, math.cos(t * 95.0) * amp * 0.5)
    return (0.0, 0.0)


def get_hero_footstep_times() -> List[float]:
    """Compute exact timestamps where hero stride phase crosses multiples of pi (foot strikes)."""
    times: List[float] = []
    prev_step = -1
    for fi in range(0, int(50.5 * 60)):
        t = fi / 60.0
        if 12.6 <= t <= 13.7 or (18.8 <= t < 30.2):
            continue
        x = get_hero_x(t)
        step_n = int(math.floor(x / STRIDE_HERO_PX))
        if step_n > prev_step and x > 10.0:
            times.append(round(t, 3))
            prev_step = step_n
    return times


@dataclass
class Camera:
    x: float
    y: float
    zoom: float


def get_camera(t: float) -> Camera:
    sid, _, _ = get_shot(t)
    hx = get_hero_x(t)

    if sid == "S1":
        # Low-angle starting blocks -> slight track follow after pistol crack
        u = ease_out_cubic(norm_t(t, 1.8, 3.0))
        return Camera(x=lerp(130.0, hx + 160.0, u), y=-190.0, zoom=lerp(1.08, 0.94, u))

    if sid == "S2":
        # Wide side-tracking showing giants pulling effortlessly ahead
        return Camera(x=hx + 235.0, y=-200.0, zoom=0.86)

    if sid == "S3":
        # Tighter tracking during Lap 2; smoothly tilt slightly lower at trip (12.6-13.7s)
        u = ease_in_out_sine(norm_t(t, 9.0, 12.6))
        y_off = lerp(-150.0, -112.0, math.sin(norm_t(t, 12.4, 14.2) * math.pi)) if 12.4 <= t <= 14.2 else -150.0
        return Camera(x=hx + lerp(160.0, 90.0, u), y=y_off, zoom=lerp(1.05, 1.22, u))

    if sid == "S4":
        # Wide Lap 3 finish & slump
        u = ease_in_out_sine(norm_t(t, 15.0, 20.5))
        return Camera(x=lerp(hx + 180.0, 5780.0, u), y=-175.0, zoom=lerp(0.90, 0.96, u))

    if sid == "S5":
        # Silence: slow intimate push-in on slumped hero + faded ghost gliding past
        u = ease_in_out_sine(norm_t(t, 20.5, 26.5))
        return Camera(x=lerp(5720.0, 5690.0, u), y=lerp(-145.0, -125.0, u), zoom=lerp(1.05, 1.32, u))

    if sid == "S6":
        # Rival lanes dissolve -> hero stands up and focuses on his own lane
        u = ease_in_out_sine(norm_t(t, 26.5, 31.0))
        return Camera(x=lerp(5690.0, hx + 115.0, u), y=lerp(-125.0, -135.0, u), zoom=lerp(1.28, 1.16, u))

    if sid == "S7":
        # Clean side-tracking of hero chasing his Day 1 / Day 30 ghost
        return Camera(x=hx + 135.0, y=-135.0, zoom=1.16)

    if sid == "S8":
        # Faster tighter montage
        u = ease_in_out_sine(norm_t(t, 37.5, 43.5))
        return Camera(x=hx + 125.0, y=-130.0, zoom=lerp(1.18, 1.26, u))

    if sid == "S9":
        # Widen slightly so we see all 3 towering grey giants getting blown past!
        u = ease_out_cubic(norm_t(t, 43.5, 44.6))
        return Camera(x=hx + lerp(125.0, 140.0, u), y=lerp(-130.0, -210.0, u), zoom=lerp(1.24, 0.88, u))

    if sid == "S10":
        # Finish ribbon break & peaceful ghost merge
        u = ease_in_out_sine(norm_t(t, 48.5, 51.5))
        return Camera(x=hx + lerp(130.0, 45.0, u), y=lerp(-180.0, -155.0, u), zoom=lerp(0.95, 1.12, u))

    # S11: Calm wide horizon pullback with open sky above for end card
    u = smootherstep(norm_t(t, 51.5, 52.8))
    return Camera(x=hx + lerp(45.0, 110.0, u), y=lerp(-155.0, -295.0, u), zoom=lerp(1.12, 0.82, u))
