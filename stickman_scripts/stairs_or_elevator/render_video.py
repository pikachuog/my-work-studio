"""Frame compositor, keyframe/contact-sheet exporter, and FFmpeg-piped full renderer."""

from __future__ import annotations

import argparse
import math
import os
import subprocess
import time
from typing import Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw

from config import (
    WIDTH,
    HEIGHT,
    FPS,
    TOTAL_FRAMES,
    OUT_DIR,
    KEYFRAME_DIR,
    CONTACT_DIR,
    INK,
    RED,
    SCALE_A,
    SCALE_B,
    GROUND_Y,
    LEDGE_Y,
    TOP_Y,
    SHAFT_CENTER_X,
    SHAFT_RIGHT,
    STAIR_LEFT,
    WALL_LEFT,
    WALL_CENTER_X,
    WALL_HOLDS,
    get_font,
)
from easing import (
    clamp,
    lerp,
    lerp2,
    norm_t,
    ease_in_out_sine,
    ease_out_cubic,
    ease_in_cubic,
    ease_out_back,
)
from scene_plan import (
    get_shot,
    get_camera,
    get_split_cameras,
    get_camera_shake,
    get_elevator_y,
    get_elevator_door_open,
    get_floor_counters,
    get_star_pulse,
    get_b_continuous_step,
    get_stair_tread_pos,
    B_STEP_TIMES,
)
from rig import (
    Pose,
    blend_poses,
    pose_idle,
    pose_look_up,
    pose_press_button,
    pose_smug_salute,
    pose_lean_crossed_arms,
    pose_shoulder_roll,
    pose_tie_headband,
    pose_climb_stairs,
    pose_slip_kneel,
    pose_hands_on_knees,
    pose_mock_wave,
    pose_stumble,
    pose_wall_grab_tremble,
    pose_slump_sit,
    pose_wall_climb,
    pose_kneel_reach_down,
    pose_hang_reach_up,
    pose_stand_shoulder_pat,
    render_stickman,
)
from environment import (
    EnvAssets,
    draw_tower_environment,
    draw_elevator_car_back,
    draw_elevator_car_front,
    draw_star,
    draw_gold_grip_flash,
    draw_floor_counter,
    draw_end_card,
)


def _compute_b_stair_pose(t: float, tired: float, strain_alpha: float = 0.0) -> Pose:
    """Compute B's exact IK-locked stair climbing pose at time t."""
    step_f = get_b_continuous_step(t)
    s_idx = int(math.floor(step_f))
    frac = step_f - s_idx

    # Handle slip during S4 (13.5..15.0)
    if 13.5 <= t <= 15.0:
        pre_steps = [i for i, st in enumerate(B_STEP_TIMES) if st < 13.5]
        anchor_idx = max(1, pre_steps[-1]) if pre_steps else 3
        ax, ay, af = get_stair_tread_pos(anchor_idx)
        climb_p = pose_climb_stairs((ax, ay), (ax, ay), 0.1, facing=af, scale=SCALE_B, tired=1.0, step_num=anchor_idx, t=t)
        kneel_p = pose_slip_kneel((ax, ay), facing=af, scale=SCALE_B, slump=1.0, t=t)
        if t < 13.78:
            return blend_poses(climb_p, kneel_p, ease_in_cubic(norm_t(t, 13.5, 13.78)))
        if t < 14.2:
            return kneel_p
        # Push back up smoothly
        stand_p = pose_idle(ax, ay, facing=af, scale=SCALE_B, t=t, head_tilt=0.14)
        return blend_poses(kneel_p, stand_p, ease_out_cubic(norm_t(t, 14.2, 15.0)))

    prev_x, prev_y, prev_f = get_stair_tread_pos(max(0, s_idx))
    next_x, next_y, next_f = get_stair_tread_pos(max(1, s_idx + 1))
    facing = next_f
    p = pose_climb_stairs(
        (prev_x, prev_y),
        (next_x, next_y),
        frac,
        facing=facing,
        scale=SCALE_B,
        tired=tired,
        step_num=s_idx,
        t=t,
    )
    p.strain_alpha = strain_alpha
    p.strain_phase = t * 14.0
    return p


def _compute_b_wall_climb_pose(t: float) -> Pose:
    """Compute B's fast, smooth hand-over-hand wall climb locked to WALL_HOLDS."""
    u = clamp(norm_t(t, 38.8, 42.5))
    n = len(WALL_HOLDS)  # 6 holds
    # Pelvis rises smoothly from LEDGE_Y - 125 to TOP_Y - 60
    py = lerp(LEDGE_Y - 125.0, TOP_Y - 58.0, ease_in_out_sine(u))
    px = WALL_CENTER_X + math.sin(u * math.pi * 6.0) * 14.0

    # Alternating hold index for hands & feet
    prog = u * (n - 1)
    idx = min(n - 2, int(math.floor(prog)))
    f_sub = prog - idx

    h_low = WALL_HOLDS[idx]
    h_high = WALL_HOLDS[min(n - 1, idx + 1)]
    h_next = WALL_HOLDS[min(n - 1, idx + 2)]

    if idx % 2 == 0:
        l_hand = h_high
        r_hand = lerp2(h_low, h_next, ease_in_out_sine(f_sub))
        l_foot = (WALL_CENTER_X - 34.0, py + 115.0 - 18.0 * math.sin(f_sub * math.pi))
        r_foot = (WALL_CENTER_X + 34.0, py + 100.0 + 14.0 * math.sin(f_sub * math.pi))
    else:
        r_hand = h_high
        l_hand = lerp2(h_low, h_next, ease_in_out_sine(f_sub))
        r_foot = (WALL_CENTER_X + 34.0, py + 115.0 - 18.0 * math.sin(f_sub * math.pi))
        l_foot = (WALL_CENTER_X - 34.0, py + 100.0 + 14.0 * math.sin(f_sub * math.pi))

    p = pose_wall_climb((px, py), l_hand, r_hand, l_foot, r_foot, scale=SCALE_B, t=t)
    p.gold_progress = 1.0
    p.gold_intensity = 0.85
    return p


def _apply_overscan_shake(img: Image.Image, dx: float, dy: float) -> Image.Image:
    """Apply camera shake via slight overscan resize + crop (never np.roll, never black border)."""
    if abs(dx) < 0.2 and abs(dy) < 0.2:
        return img
    w, h = img.size
    pad = 28
    scaled = img.resize((w + 2 * pad, h + 2 * pad), Image.Resampling.BILINEAR)
    ox = int(round(clamp(pad - dx, 0, 2 * pad)))
    oy = int(round(clamp(pad - dy, 0, 2 * pad)))
    return scaled.crop((ox, oy, ox + w, oy + h))


def _render_scene_view(
    canvas: Image.Image,
    assets: EnvAssets,
    t: float,
    cam_x: float,
    cam_y: float,
    zoom: float,
    sid: str,
) -> None:
    vw, vh = canvas.size
    elev_y = get_elevator_y(t)
    door_open = get_elevator_door_open(t)
    sparks_u = norm_t(t, 25.6, 26.25) if 25.6 <= t <= 26.25 else -1.0

    # Background + tower environment
    w2s = draw_tower_environment(
        canvas, cam_x, cam_y, zoom, vw, vh,
        elev_y=elev_y,
        door_open=door_open,
        sparks_u=sparks_u,
    )

    # Star (rays fade in during S12)
    rays_alpha = ease_out_cubic(norm_t(t, 50.8, 52.4)) if t >= 50.8 else 0.0
    draw_star(canvas, assets, w2s, zoom, pulse=get_star_pulse(t), rays_alpha=rays_alpha)

    # Elevator back glass behind A
    draw_elevator_car_back(canvas, w2s, zoom, elev_y)

    # Determine A and B poses per shot
    pose_a: Optional[Pose] = None
    pose_b: Optional[Pose] = None
    grip_flash_pos: Optional[Tuple[float, float]] = None
    grip_flash_i = 0.0

    if sid == "S1":
        pose_a = pose_look_up(425.0, GROUND_Y, facing=1, scale=SCALE_A, t=t)
        pose_b = pose_look_up(655.0, GROUND_Y, facing=-1, scale=SCALE_B, t=t)

    elif sid == "S2":
        # A walks up, presses button, enters elevator, turns and gives smug salute
        if t < 3.3:
            p0 = pose_idle(522.0, GROUND_Y, facing=-1, scale=SCALE_A, t=t)
            p1 = pose_press_button(522.0, GROUND_Y, facing=-1, scale=SCALE_A, reach=1.0)
            pose_a = blend_poses(p0, p1, ease_out_cubic(norm_t(t, 3.05, 3.3)))
        elif t < 3.65:
            p1 = pose_press_button(522.0, GROUND_Y, facing=-1, scale=SCALE_A, reach=1.0)
            p0 = pose_idle(522.0, GROUND_Y, facing=-1, scale=SCALE_A, t=t)
            pose_a = blend_poses(p1, p0, ease_in_out_sine(norm_t(t, 3.3, 3.65)))
        elif t < 4.65:
            u = ease_in_out_sine(norm_t(t, 3.65, 4.65))
            ax = lerp(522.0, SHAFT_CENTER_X, u)
            pose_a = pose_idle(ax, GROUND_Y, facing=-1 if u < 0.72 else 1, scale=SCALE_A, t=t)
        elif t < 6.4:
            sal = ease_out_back(norm_t(t, 4.65, 5.1))
            pose_a = pose_smug_salute(SHAFT_CENTER_X, GROUND_Y, facing=1, scale=SCALE_A, salute=sal, t=t)
        else:
            pose_a = pose_lean_crossed_arms(SHAFT_CENTER_X, GROUND_Y, facing=1, scale=SCALE_A, t=t, tap_foot=False)

        pose_b = pose_idle(628.0, GROUND_Y, facing=-1, scale=SCALE_B, t=t, head_tilt=0.14 if t > 4.6 else 0.0)

    elif sid == "S3":
        # Keep A riding UP inside the elevator car (fix ground-floor ghost bug)
        pose_a = pose_lean_crossed_arms(SHAFT_CENTER_X, elev_y, facing=1, scale=SCALE_A, t=t, tap_foot=False)
        if t < 8.0:
            pose_b = pose_shoulder_roll(STAIR_LEFT - 10.0, GROUND_Y, facing=1, scale=SCALE_B, u=norm_t(t, 7.0, 8.0))
        elif t < 9.25:
            pose_b = pose_tie_headband(STAIR_LEFT - 10.0, GROUND_Y, facing=1, scale=SCALE_B, u=norm_t(t, 8.0, 9.25))
        else:
            pose_b = _compute_b_stair_pose(t, tired=0.0, strain_alpha=0.0)

    elif sid == "S4":
        pose_a = pose_lean_crossed_arms(SHAFT_CENTER_X, elev_y, facing=1, scale=SCALE_A, t=t, tap_foot=True)
        tired = 0.85 if t < 15.0 else 0.25
        pose_b = _compute_b_stair_pose(t, tired=tired, strain_alpha=0.35 if t < 15.0 else 0.15)

    elif sid == "S5":
        # Close side view of B's legs climbing; red strain marks pulse & fade
        fade = lerp(0.95, 0.22, ease_in_out_sine(norm_t(t, 18.0, 22.0)))
        pose_b = _compute_b_stair_pose(t, tired=0.35, strain_alpha=fade)

    elif sid == "S6":
        # A mocking down from the glass elevator
        pose_a = pose_mock_wave(SHAFT_CENTER_X, elev_y, facing=1, scale=SCALE_A, t=t)
        # B tiny far below (symbolic visual cue)
        bx, by, bf = get_stair_tread_pos(22 * 8 - 10)
        pose_b = pose_climb_stairs((bx, by), (bx + 40, by - 37.5), (t * 1.4) % 1.0, facing=bf, scale=SCALE_B, tired=0.2, step_num=int(t * 2), t=t)

    elif sid == "S7":
        if t < 25.6:
            pose_a = pose_lean_crossed_arms(SHAFT_CENTER_X, elev_y, facing=1, scale=SCALE_A, t=t, tap_foot=True)
        elif t < 27.0:
            amt = 1.0 - ease_out_cubic(norm_t(t, 25.6, 26.8))
            pose_a = pose_stumble(SHAFT_CENTER_X + 10.0, elev_y, facing=1, scale=SCALE_A, amt=max(0.25, amt))
        else:
            u = ease_in_out_sine(norm_t(t, 27.0, 28.6))
            ax = lerp(SHAFT_CENTER_X + 10.0, 495.0, u)
            p_walk = pose_idle(ax, LEDGE_Y, facing=1, scale=SCALE_A, t=t)
            p_look = pose_look_up(ax, LEDGE_Y, facing=1, scale=SCALE_A, t=t)
            pose_a = blend_poses(p_walk, p_look, ease_out_cubic(norm_t(t, 27.8, 28.9)))

    elif sid == "S8":
        wall_face_x = WALL_LEFT
        if t < 29.4:
            u = ease_out_cubic(norm_t(t, 29.0, 29.4))
            p0 = pose_look_up(445.0, LEDGE_Y, facing=1, scale=SCALE_A, t=t)
            p1 = pose_wall_grab_tremble(wall_face_x, LEDGE_Y - 58.0, LEDGE_Y - 260.0, facing=1, scale=SCALE_A, tremble=0.4, t=t)
            pose_a = blend_poses(p0, p1, u)
        elif t < 30.5:
            trem = ease_out_cubic(norm_t(t, 29.4, 30.0))
            pose_a = pose_wall_grab_tremble(wall_face_x, LEDGE_Y - 58.0, LEDGE_Y - 260.0, facing=1, scale=SCALE_A, tremble=0.6 + 0.9 * trem, t=t)
        elif t < 31.8:
            u = ease_in_cubic(norm_t(t, 30.5, 31.8))
            fy = lerp(LEDGE_Y - 58.0, LEDGE_Y, u)
            hy = lerp(LEDGE_Y - 260.0, LEDGE_Y - 125.0, u)
            p_grab = pose_wall_grab_tremble(wall_face_x, fy, hy, facing=1, scale=SCALE_A, tremble=1.0 - 0.6 * u, t=t)
            p_slump = pose_slump_sit(410.0, LEDGE_Y, facing=1, scale=SCALE_A, t=t)
            pose_a = blend_poses(p_grab, p_slump, u * 0.55)
        else:
            pose_a = pose_slump_sit(410.0, LEDGE_Y, facing=1, scale=SCALE_A, t=t)

    elif sid == "S9":
        pose_a = pose_slump_sit(430.0, LEDGE_Y, facing=1, scale=SCALE_A, t=t)
        if t < 33.8:
            u = ease_out_cubic(norm_t(t, 33.0, 33.8))
            bx = lerp(745.0, 625.0, u)
            p_step = pose_idle(bx, LEDGE_Y, facing=-1, scale=SCALE_B, t=t)
            p_hok = pose_hands_on_knees(625.0, LEDGE_Y, facing=-1, scale=SCALE_B, t=t)
            pose_b = blend_poses(p_step, p_hok, u * 0.7)
        elif t < 35.7:
            pose_b = pose_hands_on_knees(625.0, LEDGE_Y, facing=-1, scale=SCALE_B, t=t)
        else:
            u = ease_in_out_sine(norm_t(t, 35.7, 36.7))
            p_hok = pose_hands_on_knees(625.0, LEDGE_Y, facing=-1, scale=SCALE_B, t=t)
            p_up = pose_look_up(600.0, LEDGE_Y, facing=-1, scale=SCALE_B, t=t)
            pose_b = blend_poses(p_hok, p_up, u)

    elif sid == "S10":
        pose_a = pose_slump_sit(425.0, LEDGE_Y, facing=1, scale=SCALE_A, t=t)
        if t < 38.8:
            gp = ease_out_cubic(norm_t(t, 38.0, 38.8))
            pose_b = pose_look_up(WALL_CENTER_X, LEDGE_Y, facing=1, scale=SCALE_B, t=t)
            pose_b.gold_progress = gp
            pose_b.gold_intensity = 0.92 * min(1.0, gp * 1.4)
        elif t <= 42.5:
            pose_b = _compute_b_wall_climb_pose(t)
        else:
            u = ease_out_cubic(norm_t(t, 42.5, 43.4))
            p_c = _compute_b_wall_climb_pose(42.5)
            p_top = pose_idle(WALL_CENTER_X + 20.0, TOP_Y, facing=-1, scale=SCALE_B, t=t)
            pose_b = blend_poses(p_c, p_top, u)
            pose_b.gold_progress = 1.0
            pose_b.gold_intensity = lerp(0.85, 0.42, u)

    elif sid == "S11":
        # B kneeling on top edge reaching down; A stands up from slump, hesitates, reaches up; lock at 46.5s
        edge_x = WALL_LEFT + 32.0
        # Lock point strictly in open air between B's kneeling reach and A's raised hand (well above A's head!)
        hand_lock_pt = (edge_x - 36.0, TOP_Y + 72.0)
        if t < 46.5:
            b_reach = lerp2((edge_x - 20.0, TOP_Y + 38.0), hand_lock_pt, ease_out_cubic(norm_t(t, 44.0, 44.9)))
            pose_b = pose_kneel_reach_down(edge_x, TOP_Y, facing=-1, scale=SCALE_B, reach_hand=b_reach, t=t)
            pose_b.gold_progress = 1.0
            pose_b.gold_intensity = 0.42

            # Smooth stand-up transition (44.0 -> 44.7s) from S10 slump sit into reaching stand
            a_pelvis = (edge_x - 86.0, TOP_Y + 298.0)
            hes = ease_in_out_sine(norm_t(t, 44.7, 45.8))
            reach_u = ease_out_cubic(norm_t(t, 45.8, 46.5))
            a_head_tilt = lerp(-0.35, 0.25, math.sin(hes * math.pi))
            a_hand = lerp2((a_pelvis[0] + 22.0, a_pelvis[1] - 32.0), hand_lock_pt, reach_u)
            p_reach = pose_hang_reach_up(
                a_pelvis, a_hand, head_tilt=a_head_tilt, facing=1, scale=SCALE_A, feet_y=LEDGE_Y, t=t
            )
            if t < 44.7:
                p_sit = pose_slump_sit(425.0, LEDGE_Y, facing=1, scale=SCALE_A, t=t)
                pose_a = blend_poses(p_sit, p_reach, ease_out_cubic(norm_t(t, 44.0, 44.7)))
            else:
                pose_a = p_reach
            if t >= 46.35:
                grip_flash_pos = hand_lock_pt
                grip_flash_i = ease_out_cubic(norm_t(t, 46.35, 46.5))
        elif t < 48.3:
            u = ease_in_out_sine(norm_t(t, 46.5, 48.3))
            # Pull A up in a smooth arc onto TOP_Y
            a_pelvis = (
                lerp(edge_x - 86.0, WALL_CENTER_X - 60.0, u),
                lerp(TOP_Y + 298.0, TOP_Y - 128.0, u) - math.sin(u * math.pi) * 28.0,
            )
            lock_pt = (
                lerp(hand_lock_pt[0], WALL_CENTER_X - 18.0, u),
                lerp(hand_lock_pt[1], TOP_Y - 82.0, u) - math.sin(u * math.pi) * 18.0,
            )
            pose_b = pose_kneel_reach_down(edge_x, TOP_Y, facing=-1, scale=SCALE_B, reach_hand=lock_pt, t=t)
            pose_b.gold_progress = 1.0
            pose_b.gold_intensity = lerp(0.58, 0.28, u)

            feet_y = lerp(LEDGE_Y, TOP_Y, ease_out_cubic(u))
            pose_a = pose_hang_reach_up(a_pelvis, lock_pt, head_tilt=-0.18, facing=1, scale=SCALE_A, feet_y=feet_y, t=t)
            if t < 47.0:
                grip_flash_pos = hand_lock_pt
                grip_flash_i = 1.0 - ease_out_cubic(norm_t(t, 46.5, 47.0))
        else:
            u = ease_out_back(norm_t(t, 48.3, 49.4))
            p_a0 = pose_idle(WALL_CENTER_X - 58.0, TOP_Y, facing=1, scale=SCALE_A, t=t)
            p_b0 = pose_idle(WALL_CENTER_X + 58.0, TOP_Y, facing=-1, scale=SCALE_B, t=t)
            pose_a = p_a0
            pose_b = p_b0
            pose_b.gold_progress = 1.0
            pose_b.gold_intensity = lerp(0.28, 0.14, clamp(u))

    else:  # S12
        ax = WALL_CENTER_X - 58.0
        bx = WALL_CENTER_X + 58.0
        pat = ease_out_back(norm_t(t, 50.4, 51.0)) if t >= 50.4 else 0.0
        pose_b = pose_idle(bx, TOP_Y, facing=-1, scale=SCALE_B, t=t, head_tilt=-0.12)
        pose_b.gold_progress = 1.0
        pose_b.gold_intensity = 0.16
        partner_sh = pose_b.l_shoulder
        pose_a = pose_stand_shoulder_pat(ax, TOP_Y, partner_sh, facing=1, scale=SCALE_A, pat=clamp(pat, 0.0, 1.0), t=t)

    # Render characters (A inside car behind front glass when in elevator)
    a_in_car = sid in ("S3", "S4", "S6") or (sid == "S2" and t >= 4.2) or (sid == "S7" and t < 27.15)
    if pose_b is not None:
        render_stickman(canvas, pose_b, w2s, zoom, role="B", t=t)
    if pose_a is not None and a_in_car:
        render_stickman(canvas, pose_a, w2s, zoom, role="A", t=t)

    # Front glass of elevator
    draw_elevator_car_front(canvas, w2s, zoom, elev_y, door_open)

    if pose_a is not None and not a_in_car:
        render_stickman(canvas, pose_a, w2s, zoom, role="A", t=t)

    if grip_flash_pos is not None and grip_flash_i > 0.01:
        draw_gold_grip_flash(canvas, assets, w2s, grip_flash_pos, zoom, grip_flash_i)


def render_frame(t: float, assets: EnvAssets) -> Image.Image:
    sid, _, _ = get_shot(t)
    if sid == "S4":
        # Split screen: left = A (elevator), right = B (stairs)
        cam_a, cam_b = get_split_cameras(t)
        left = assets.bg_half.copy()
        right = assets.bg_half.copy()
        _render_scene_view(left, assets, t, cam_a.x, cam_a.y, cam_a.zoom, "S4")
        _render_scene_view(right, assets, t, cam_b.x, cam_b.y, cam_b.zoom, "S4")

        fa, fb = get_floor_counters(t)
        draw_floor_counter(left, WIDTH // 4, 150, fa, INK)
        draw_floor_counter(right, WIDTH // 4, 150, fb, RED if t < 15.0 else INK)

        out = Image.new("RGB", (WIDTH, HEIGHT))
        out.paste(left, (0, 0))
        out.paste(right, (WIDTH // 2, 0))
        d = ImageDraw.Draw(out)
        d.rectangle([WIDTH // 2 - 2, 0, WIDTH // 2 + 2, HEIGHT], fill=INK)
        return out

    cam = get_camera(t)
    canvas = assets.bg_full.copy()
    _render_scene_view(canvas, assets, t, cam.x, cam.y, cam.zoom, sid)

    # Overscan shake (S7 jam impact)
    sx, sy = get_camera_shake(t)
    if abs(sx) > 0.1 or abs(sy) > 0.1:
        canvas = _apply_overscan_shake(canvas, sx, sy)

    # End card (S12: fade in 53.0..53.8 AFTER pullback settles so text never touches tower/star)
    if t >= 53.0:
        ec_a = ease_out_cubic(norm_t(t, 53.0, 53.8))
        draw_end_card(canvas, ec_a)

    return canvas


def render_keyframes(assets: EnvAssets) -> None:
    os.makedirs(KEYFRAME_DIR, exist_ok=True)
    targets = [
        ("01_hook_1p5s.png", 1.5),
        ("02_salute_5p0s.png", 5.0),
        ("03_split_11p5s.png", 11.5),
        ("04_slip_13p8s.png", 13.8),
        ("05_jam_25p7s.png", 25.7),
        ("06_silence_36p0s.png", 36.0),
        ("07_gold_climb_40p5s.png", 40.5),
        ("08_hand_grip_46p5s.png", 46.5),
        ("09_end_card_53p5s.png", 53.5),
    ]
    for name, t in targets:
        img = render_frame(t, assets)
        path = os.path.join(KEYFRAME_DIR, name)
        img.save(path)
        print(f"Saved keyframe: {path} (t={t:.1f}s)")


def render_contact_sheets(assets: EnvAssets) -> None:
    os.makedirs(CONTACT_DIR, exist_ok=True)
    strips = [
        ("stair_climb.png", [10.4, 10.6, 10.8, 11.0, 11.2, 11.4, 11.6, 11.8]),
        ("slip.png", [13.3, 13.5, 13.65, 13.85, 14.1, 14.4, 14.7, 15.0]),
        ("wall_climb.png", [38.2, 38.7, 39.2, 39.8, 40.4, 41.0, 41.6, 42.3]),
        ("pull_up.png", [44.8, 45.9, 46.4, 46.5, 46.9, 47.4, 47.9, 48.6]),
    ]
    tw, th = 270, 480
    for name, times in strips:
        sheet = Image.new("RGB", (tw * 4, th * 2), (255, 255, 255))
        draw = ImageDraw.Draw(sheet)
        font = get_font(22)
        for i, t in enumerate(times):
            frame = render_frame(t, assets).resize((tw, th), Image.Resampling.LANCZOS)
            cx = (i % 4) * tw
            cy = (i // 4) * th
            sheet.paste(frame, (cx, cy))
            draw.rectangle([cx, cy, cx + 100, cy + 30], fill=(17, 17, 17))
            draw.text((cx + 8, cy + 3), f"{t:.2f}s", font=font, fill=(255, 255, 255))
        path = os.path.join(CONTACT_DIR, name)
        sheet.save(path)
        print(f"Saved contact sheet: {path}")


def render_full_video(assets: EnvAssets, out_path: str) -> None:
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{WIDTH}x{HEIGHT}",
        "-pix_fmt", "rgb24",
        "-r", str(FPS),
        "-i", "-",
        "-an",
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709",
        "-color_primaries", "bt709",
        "-color_trc", "bt709",
        "-color_range", "tv",
        "-x264-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709",
        "-tag:v", "avc1",
        "-movflags", "+faststart",
        out_path,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None
    t0 = time.time()
    for fi in range(TOTAL_FRAMES):
        t = fi / float(FPS)
        frame = render_frame(t, assets)
        proc.stdin.write(frame.tobytes())
        if (fi + 1) % 300 == 0 or fi == TOTAL_FRAMES - 1:
            elapsed = time.time() - t0
            fps_real = (fi + 1) / max(1e-4, elapsed)
            print(f"Frame {fi + 1}/{TOTAL_FRAMES} ({100.0 * (fi + 1) / TOTAL_FRAMES:.1f}%) - {fps_real:.1f} fps", flush=True)
    proc.stdin.close()
    err = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"FFmpeg failed ({ret}):\n{err[-1500:]}")
    print(f"Silent master saved: {out_path}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--keyframes", action="store_true")
    parser.add_argument("--contacts", action="store_true")
    parser.add_argument("--full", action="store_true")
    args = parser.parse_args()

    assets = EnvAssets()
    if args.keyframes:
        render_keyframes(assets)
    if args.contacts:
        render_contact_sheets(assets)
    if args.full:
        render_full_video(assets, os.path.join(OUT_DIR, "stairs_or_elevator_silent.mp4"))
    if not (args.keyframes or args.contacts or args.full):
        render_keyframes(assets)
        render_contact_sheets(assets)


if __name__ == "__main__":
    main()
