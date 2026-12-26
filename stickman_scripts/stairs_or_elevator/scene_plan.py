"""Single source of truth for timeline, shots, cue timestamps, camera, and world motion."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, List, Tuple

from config import (
    GROUND_Y,
    LEDGE_Y,
    TOP_Y,
    TOWER_CENTER_X,
    SHAFT_CENTER_X,
    STAIR_LEFT,
    STAIR_RIGHT,
    STAIR_STEPS_PER_FLOOR,
    STEP_DX,
    STEP_DY,
    FLOOR_H,
    ELEV_JAM_FLOOR_Y,
    STAR_X,
    STAR_Y,
)
from easing import (
    clamp,
    lerp,
    norm_t,
    ease_in_out_sine,
    ease_out_cubic,
    ease_in_cubic,
    smootherstep,
    ease_out_back,
)

# Shot boundaries (seconds)
SHOTS = [
    ("S1", 0.0, 3.0, "Hook: the tower"),
    ("S2", 3.0, 7.0, "The easy choice"),
    ("S3", 7.0, 10.0, "The first step"),
    ("S4", 10.0, 18.0, "Split screen"),
    ("S5", 18.0, 22.0, "Burning legs"),
    ("S6", 22.0, 25.0, "The mock"),
    ("S7", 25.0, 29.0, "The jam"),
    ("S8", 29.0, 33.0, "He can't climb"),
    ("S9", 33.0, 38.0, "Arrival (silence)"),
    ("S10", 38.0, 44.0, "Golden strength"),
    ("S11", 44.0, 50.0, "The hand (emotional peak)"),
    ("S12", 50.0, 55.0, "The star (ending)"),
]

# Key cue timestamps (shared with build_sound_design.py so audio never drifts)
CUES = {
    "star_pulse_1": 2.6,
    "button_press": 3.3,
    "doors_open_1": 3.6,
    "a_salute": 5.0,
    "doors_close_1": 6.3,
    "shoulder_roll": 7.3,
    "tie_headband": 8.2,
    "first_step": 9.4,
    "split_start": 10.0,
    "slip_start": 13.5,
    "slip_pause_end": 14.1,
    "slip_rise_end": 15.0,
    "split_end": 18.0,
    "mock_start": 22.0,
    "screech_start": 25.3,
    "jam_impact": 25.6,
    "buzzer_1": 25.9,
    "buzzer_2": 26.35,
    "doors_open_2": 27.0,
    "a_jump_grab": 29.4,
    "a_slide_start": 30.5,
    "a_slump_land": 31.8,
    "silence_start": 32.0,
    "b_last_step": 33.4,
    "b_look_up_wall": 36.0,
    "heartbeat": 36.0,
    "gold_start": 38.0,
    "gold_full": 38.8,
    "wall_climb_start": 38.8,
    "wall_climb_top": 42.5,
    "hand_hesitate_start": 44.6,
    "hand_hesitate_end": 45.8,
    "hand_lock": 46.5,
    "pull_up_end": 48.3,
    "shoulder_pat": 50.8,
    "end_card_in": 52.0,
    "end_card_full": 53.0,
    "end_time": 55.0,
}

# B's stair-climb step timestamps (exact downbeats for both IK feet and drum/footstep SFX)
def _build_b_steps() -> List[float]:
    steps: List[float] = [9.4]
    # S4 tired cadence (10.0 -> 13.45): slow ~0.88 s per step
    t = 10.35
    while t < 13.3:
        steps.append(round(t, 3))
        t += 0.88
    # Pause for slip (13.5..15.0)
    # S4 stronger cadence (15.2 -> 18.0): faster ~0.68 s per step
    t = 15.25
    while t < 18.0:
        steps.append(round(t, 3))
        t += 0.68
    # S5 burning legs (18.0 -> 22.0): steady strong ~0.58 s per step
    t = 18.25
    while t < 22.0:
        steps.append(round(t, 3))
        t += 0.58
    # S6-S8 unseen climbing continues steadily for sound bed consistency
    return steps

B_STEP_TIMES: List[float] = _build_b_steps()

# Wall climb hand-grip timestamps during S10 (38.8 -> 42.5)
WALL_GRIP_TIMES: List[float] = [38.9, 39.5, 40.1, 40.7, 41.3, 41.9]


def get_shot(t: float) -> Tuple[str, float, float]:
    for sid, t0, t1, _ in SHOTS:
        if t < t1 or sid == "S12":
            return sid, t0, t1
    return "S12", 50.0, 55.0


def get_stair_tread_pos(step_index: int) -> Tuple[float, float, int]:
    """Return (center_x, top_y, facing) for a tread index along the zig-zag tower stairs.

    step_index 0 is on the ground just before the first stair.
    """
    if step_index <= 0:
        return (STAIR_LEFT - 10.0, GROUND_Y, 1)
    idx = step_index - 1
    floor = idx // STAIR_STEPS_PER_FLOOR
    s = idx % STAIR_STEPS_PER_FLOOR  # 0..7
    y = GROUND_Y - (s + 1) * STEP_DY - floor * FLOOR_H
    if floor % 2 == 0:
        x = STAIR_LEFT + (s + 0.5) * STEP_DX
        return (x, y, 1)
    else:
        x = STAIR_RIGHT - (s + 0.5) * STEP_DX
        return (x, y, -1)


def get_b_continuous_step(t: float) -> float:
    """Continuous step index (float) driven by exact step schedule (zero foot sliding)."""
    if t < B_STEP_TIMES[0]:
        return 0.0
    if t < 13.5:
        # Step through B_STEP_TIMES
        for i in range(len(B_STEP_TIMES) - 1):
            if B_STEP_TIMES[i + 1] > 13.5:
                break
            if B_STEP_TIMES[i] <= t < B_STEP_TIMES[i + 1]:
                u = (t - B_STEP_TIMES[i]) / (B_STEP_TIMES[i + 1] - B_STEP_TIMES[i])
                return float(i) + ease_in_out_sine(u)
        # Hold at last pre-slip step
        pre = [i for i, st in enumerate(B_STEP_TIMES) if st < 13.5]
        return float(pre[-1]) if pre else 0.0
    if t < 15.0:
        pre = [i for i, st in enumerate(B_STEP_TIMES) if st < 13.5]
        return float(pre[-1]) if pre else 0.0
    # After slip recovery
    post_start = 15.0
    post_indices = [i for i, st in enumerate(B_STEP_TIMES) if st >= 15.0]
    if not post_indices:
        return 4.0
    first_post_idx = post_indices[0]
    if t < B_STEP_TIMES[first_post_idx]:
        u = norm_t(t, post_start, B_STEP_TIMES[first_post_idx])
        return (first_post_idx - 1) + ease_in_out_sine(u)
    for k in range(len(post_indices) - 1):
        i0 = post_indices[k]
        i1 = post_indices[k + 1]
        if B_STEP_TIMES[i0] <= t < B_STEP_TIMES[i1]:
            u = (t - B_STEP_TIMES[i0]) / (B_STEP_TIMES[i1] - B_STEP_TIMES[i0])
            return float(i0) + ease_in_out_sine(u)
    last_i = post_indices[-1]
    if t >= B_STEP_TIMES[last_i] and t < 22.0:
        return float(last_i) + ease_in_out_sine(norm_t(t, B_STEP_TIMES[last_i], B_STEP_TIMES[last_i] + 0.58))
    return float(last_i + 1)


def get_elevator_y(t: float) -> float:
    """Elevator car floor Y coordinate in world space."""
    if t < 6.8:
        return GROUND_Y
    if t < 18.0:
        u = norm_t(t, 6.8, 22.0)
        return lerp(GROUND_Y, ELEV_JAM_FLOOR_Y + 600.0, ease_in_out_sine(u))
    if t < 22.0:
        # Already near the top for the mock
        u = norm_t(t, 18.0, 22.0)
        y_18 = lerp(GROUND_Y, ELEV_JAM_FLOOR_Y + 600.0, ease_in_out_sine(norm_t(18.0, 6.8, 22.0)))
        return lerp(y_18, ELEV_JAM_FLOOR_Y + 420.0, ease_in_out_sine(u))
    if t < 25.6:
        u = norm_t(t, 22.0, 25.6)
        return lerp(ELEV_JAM_FLOOR_Y + 420.0, ELEV_JAM_FLOOR_Y, ease_in_out_sine(u))
    # Slight vertical recoil on jam impact
    if t < 25.95:
        dt = t - 25.6
        return ELEV_JAM_FLOOR_Y + math.sin(dt * 42.0) * 14.0 * math.exp(-dt * 10.0)
    return ELEV_JAM_FLOOR_Y


def get_elevator_door_open(t: float) -> float:
    """0.0 closed, 1.0 fully open."""
    if t < 3.6:
        return 0.0
    if t < 4.1:
        return ease_out_cubic(norm_t(t, 3.6, 4.1))
    if t < 6.3:
        return 1.0
    if t < 6.8:
        return 1.0 - ease_in_cubic(norm_t(t, 6.3, 6.8))
    if t < 27.0:
        return 0.0
    if t < 27.55:
        return ease_out_cubic(norm_t(t, 27.0, 27.55))
    return 1.0


def get_floor_counters(t: float) -> Tuple[int, int]:
    """Return (floor_a, floor_b) for the split-screen HUD in Act 2."""
    # A counts 1 -> 38 across 10.0 -> 18.0 with ease_in_out_sine
    u_a = ease_in_out_sine(norm_t(t, 10.0, 18.0))
    floor_a = max(1, min(38, int(round(lerp(1.0, 38.0, u_a)))))
    # B counts 1 -> 9 ticking per step
    step_count = sum(1 for st in B_STEP_TIMES if st <= t and st >= 9.4 and st <= 18.0)
    floor_b = max(1, min(9, step_count))
    return floor_a, floor_b


def get_star_pulse(t: float) -> float:
    """Returns glow intensity multiplier (>= 1.0)."""
    base = 1.0 + 0.14 * math.sin(t * 2.4)
    if 2.3 <= t <= 3.1:
        u = 1.0 - abs(t - 2.6) / 0.5
        base += 0.95 * ease_out_cubic(clamp(u))
    if t >= 50.8:
        u = ease_out_cubic(norm_t(t, 50.8, 52.0))
        base += 1.1 * u
    return base


def get_camera_shake(t: float) -> Tuple[float, float]:
    """Return (dx, dy) shake offset in pixels for overscan shake."""
    if 25.6 <= t <= 25.92:
        dt = t - 25.6
        decay = math.exp(-dt * 11.0)
        amp = 22.0 * decay
        return (math.sin(dt * 95.0) * amp, math.cos(dt * 120.0) * amp * 0.7)
    return (0.0, 0.0)


@dataclass
class Camera:
    x: float
    y: float
    zoom: float
    rotation: float = 0.0


def get_camera(t: float) -> Camera:
    """Main full-screen camera for shots outside split-screen."""
    sid, t0, t1 = get_shot(t)
    if sid == "S1":
        # Hook: start wide at base showing both stickmen, tilt smoothly up the tower to star
        u = ease_in_out_sine(norm_t(t, 0.0, 2.55))
        y = lerp(-280.0, STAR_Y + 340.0, u)
        zoom = lerp(1.05, 0.92, math.sin(u * math.pi))
        if t > 2.2:
            zoom = lerp(zoom, 1.06, ease_out_cubic(norm_t(t, 2.2, 3.0)))
        return Camera(x=TOWER_CENTER_X, y=y, zoom=zoom)

    if sid == "S2":
        # Medium shot at base: elevator doors + B watching
        u = ease_in_out_sine(norm_t(t, 3.0, 7.0))
        return Camera(x=lerp(490.0, 500.0, u), y=-215.0, zoom=lerp(1.42, 1.50, u))

    if sid == "S3":
        # Low angle at foot of stairs behind B; slow 6% push-in
        u = ease_in_out_sine(norm_t(t, 7.0, 10.0))
        return Camera(x=lerp(565.0, 555.0, u), y=lerp(-245.0, -260.0, u), zoom=lerp(1.48, 1.57, u))

    if sid == "S5":
        # Close side view of B's legs climbing (tracking his continuous height)
        step_f = get_b_continuous_step(t)
        s0 = int(math.floor(step_f))
        x0, y0, _ = get_stair_tread_pos(max(1, s0))
        x1, y1, _ = get_stair_tread_pos(max(1, s0 + 1))
        frac = step_f - s0
        bx = lerp(x0, x1, frac)
        by = lerp(y0, y1, frac)
        return Camera(x=bx + 25.0, y=by - 120.0, zoom=2.15)

    if sid == "S6":
        # High angle near top: A inside elevator pressing glass, mocking down
        elev_y = get_elevator_y(t)
        u = ease_in_out_sine(norm_t(t, 22.0, 25.0))
        return Camera(x=lerp(SHAFT_CENTER_X + 60.0, SHAFT_CENTER_X + 20.0, u), y=elev_y - 165.0, zoom=lerp(1.38, 1.56, u))

    if sid == "S7":
        # Medium shot of elevator stopping at ledge + sheer wall + star clearly visible above
        u = ease_in_out_sine(norm_t(t, 25.0, 29.0))
        return Camera(x=lerp(505.0, 540.0, u), y=lerp(LEDGE_Y - 340.0, LEDGE_Y - 375.0, u), zoom=lerp(1.04, 1.00, u))

    if sid == "S8":
        # Locked camera on ledge + sheer wall + star as A tries to climb and slumps
        return Camera(x=545.0, y=LEDGE_Y - 375.0, zoom=1.00)

    if sid == "S9":
        # Arrival in silence: slow push-in on B on the ledge
        u = ease_in_out_sine(norm_t(t, 33.0, 38.0))
        return Camera(x=lerp(560.0, 590.0, u), y=lerp(LEDGE_Y - 340.0, LEDGE_Y - 290.0, u), zoom=lerp(1.04, 1.24, u))

    if sid == "S10":
        # Golden strength: track B up the sheer wall toward the high star
        if t < 38.8:
            u = ease_in_out_sine(norm_t(t, 38.0, 38.8))
            return Camera(x=585.0, y=lerp(LEDGE_Y - 290.0, LEDGE_Y - 320.0, u), zoom=lerp(1.24, 1.16, u))
        u = ease_in_out_sine(norm_t(t, 38.8, 42.8))
        return Camera(x=lerp(585.0, 615.0, u), y=lerp(LEDGE_Y - 320.0, TOP_Y - 230.0, u), zoom=1.14)

    if sid == "S11":
        # High angle over the wall edge: B kneeling reaching down, A below; star high above
        u = ease_in_out_sine(norm_t(t, 44.0, 50.0))
        return Camera(x=lerp(560.0, 595.0, u), y=lerp(TOP_Y - 10.0, TOP_Y - 150.0, u), zoom=lerp(1.14, 1.18, u))

    # S12: Star + pull-back revealing the ENTIRE tower with clean open sky above for end card
    u = smootherstep(norm_t(t, 50.6, 53.0))
    zoom = lerp(1.12, 0.138, u)
    # Keep star, top platform, and both stickmen cleanly below end card (y=14%)
    y = lerp(TOP_Y - 220.0, -6100.0, u)
    return Camera(x=TOWER_CENTER_X, y=y, zoom=zoom)


def get_split_cameras(t: float) -> Tuple[Camera, Camera]:
    """Return (cam_a, cam_b) for the split-screen shot S4 (10.0–18.0)."""
    elev_y = get_elevator_y(t)
    cam_a = Camera(x=SHAFT_CENTER_X, y=elev_y - 190.0, zoom=1.42)

    step_f = get_b_continuous_step(t)
    s0 = int(math.floor(step_f))
    x0, y0, _ = get_stair_tread_pos(max(1, s0))
    x1, y1, _ = get_stair_tread_pos(max(1, s0 + 1))
    frac = step_f - s0
    bx = lerp(x0, x1, frac)
    by = lerp(y0, y1, frac)
    cam_b = Camera(x=bx + 42.0, y=by - 155.0, zoom=1.55)
    return cam_a, cam_b
