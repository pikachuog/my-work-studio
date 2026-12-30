"""All 6 scenes, camera framing, sticky note physics, brick glow, and loop choreography for 'One Brick'."""

from __future__ import annotations

import json
import math
import os
from typing import List, Tuple

from PIL import Image, ImageDraw

from config import (
    WIDTH,
    HEIGHT,
    OUT_DIR,
    STICK_RIM_BLUE,
    STICK_RIM_GOLD,
)
from easing import (
    clamp,
    lerp,
    lerp2,
    lerp_col,
    norm_t,
    smoothstep,
    smootherstep,
    ease_in_out_sine,
    ease_out_cubic,
    ease_in_cubic,
)
from character import StickPose, build_pose, blend_poses, draw_stickman
from room_props import (
    RoomAssets,
    paste_alpha,
    draw_giant_calendar,
    draw_ceiling_spotlight,
    draw_wooden_chair,
    draw_window_with_fireworks,
    draw_brick_3d,
    draw_rubble_heap,
    draw_neat_short_wall,
    draw_caption_chunk,
)


def load_timing() -> dict:
    with open(os.path.join(OUT_DIR, "timing_lock.json"), "r", encoding="utf-8") as f:
        return json.load(f)


def apply_camera(img: Image.Image, zoom: float = 1.0, pan_x: float = 0.0, pan_y: float = 0.0) -> Image.Image:
    """Fast overscan-safe 2D camera zoom & pan (always clamps cleanly inside canvas!)."""
    if abs(zoom - 1.0) < 0.002 and abs(pan_x) < 0.5 and abs(pan_y) < 0.5:
        return img
    z = max(1.0, zoom)
    cw = WIDTH / z
    ch = HEIGHT / z
    cx = clamp(WIDTH * 0.5 + pan_x, cw * 0.5, WIDTH - cw * 0.5)
    cy = clamp(HEIGHT * 0.5 + pan_y, ch * 0.5, HEIGHT - ch * 0.5)
    box = (cx - cw * 0.5, cy - ch * 0.5, cx + cw * 0.5, cy + ch * 0.5)
    return img.crop(box).resize((WIDTH, HEIGHT), Image.Resampling.BILINEAR)


# Deterministic pile of 22 sticky notes reading "Monday", "next month", "2027" (cleanly above caption safe zone!)
_STICKY_NOTES_PLAN: List[Tuple[float, float, float, str, int]] = [
    (5.30, 300, 1368, "Monday", -9),
    (5.62, 680, 1378, "next month", 10),
    (5.95, 230, 1404, "2027", 4),
    (6.25, 760, 1365, "Monday", -16),
    (6.55, 365, 1412, "next month", -4),
    (6.82, 615, 1408, "2027", 17),
    (7.10, 195, 1356, "Monday", 10),
    (7.36, 820, 1406, "2027", -9),
    (7.60, 470, 1426, "next month", 4),
    (7.85, 320, 1342, "2027", -16),
    (8.08, 708, 1422, "Monday", -4),
    (8.30, 265, 1432, "next month", 17),
    (8.52, 645, 1352, "2027", -9),
    (8.75, 540, 1432, "Monday", 10),
    (8.98, 855, 1378, "next month", -16),
    (9.20, 410, 1385, "2027", 4),
    (9.42, 745, 1394, "Monday", 17),
    (9.65, 285, 1390, "next month", -4),
    (9.88, 592, 1420, "2027", -9),
    (10.10, 800, 1428, "Monday", 10),
    (10.35, 345, 1430, "2027", -16),
    (10.58, 675, 1374, "next month", 4),
]


def _draw_sticky_notes(canvas: Image.Image, assets: RoomAssets, t: float, all_landed: bool = False) -> None:
    for t0, lx, ly, lbl, ang in _STICKY_NOTES_PLAN:
        if not all_landed and t < t0:
            continue
        sp = assets.get_note(lbl, ang)
        if all_landed or t >= t0 + 0.88:
            canvas.paste(sp, (int(lx - sp.width * 0.5), int(ly - sp.height * 0.5)), sp)
        else:
            u = norm_t(t, t0, t0 + 0.88)
            eu = ease_in_cubic(u * 0.85) / ease_in_cubic(0.85) if u < 0.85 else 1.0
            eu = clamp(u ** 1.35)
            # Gentle papery flutter side-to-side as it falls from ceiling!
            fx = lx + math.sin(u * math.pi * 2.5 + lx * 0.03) * 58.0 * (1.0 - u)
            fy = lerp(220.0, ly, eu)
            canvas.paste(sp, (int(fx - sp.width * 0.5), int(fy - sp.height * 0.5)), sp)


def _pose_standing_loop_anchor(x: float, floor_y: float, scale: float, t: float) -> StickPose:
    """EXACT opening (0.00s) and closing (36.00s) neutral centered standing pose for seamless loop."""
    pel = (x, floor_y - 146.0 * scale)
    return build_pose(
        pelvis=pel, torso_angle=0.0, head_tilt=0.0,
        l_foot_t=(x - 28.0 * scale, floor_y),
        r_foot_t=(x + 28.0 * scale, floor_y),
        l_hand_t=(x - 42.0 * scale, pel[1] + 24.0 * scale),
        r_hand_t=(x + 42.0 * scale, pel[1] + 24.0 * scale),
        facing=1, scale=scale, front_view=True,
        scarf_sway=0.08 * math.sin(t * 2.0), scarf_lift=0.0,
    )


def _pose_slumped_chair(chair_x: float, floor_y: float, scale: float, t: float) -> StickPose:
    """Slumped motionless pose on the wooden chair (Scenes 2 & 3)."""
    seat_y = floor_y - 126.0 * scale
    pel = (chair_x - 12.0 * scale, seat_y)
    breath = math.sin(t * 1.4) * 2.0 * scale
    p = build_pose(
        pelvis=pel, torso_angle=0.22, head_tilt=0.38,
        l_foot_t=(chair_x + 56.0 * scale, floor_y),
        r_foot_t=(chair_x + 84.0 * scale, floor_y),
        l_hand_t=(chair_x + 46.0 * scale, seat_y + 18.0 * scale + breath),
        r_hand_t=(chair_x + 62.0 * scale, seat_y + 22.0 * scale + breath),
        facing=1, scale=scale, slouch=0.72,
        elbow_dir=(-0.35, 0.95), knee_dir=(1.0, -0.35),
        scarf_sway=0.0, scarf_lift=-0.2,
    )
    # Clean 90-degree bent seated knees resting over wooden chair edge
    p.l_knee = (chair_x + 56.0 * scale, seat_y + 6.0 * scale)
    p.r_knee = (chair_x + 76.0 * scale, seat_y + 8.0 * scale)
    p.l_foot = (chair_x + 46.0 * scale, floor_y)
    p.r_foot = (chair_x + 78.0 * scale, floor_y)
    return p


# =============================================================================
# SCENE 1 (0:00 - 0:05): CALENDAR FLIPS DEC 31 -> JAN 1 + SPOTLIGHT SPARKS & DIES
# =============================================================================

def render_scene_1(assets: RoomAssets, t: float, timing: dict) -> Image.Image:
    canvas = assets.room_bg.copy()
    cues = timing["cues"]
    floor_y = float(assets.floor_y)

    # Subtle ambient navy glow behind character so black silhouette reads crisply
    paste_alpha(canvas, assets.blue_ambient, 540, 1080, alpha=0.52, scale=1.15)

    # Giant calendar centered behind him: DEC 31 -> JAN 1
    flip_u = smootherstep(norm_t(t, cues["cal_flip_fwd"], cues["cal_flip_fwd"] + 1.15))
    draw_giant_calendar(canvas, 540.0, 745.0, scale=1.0, page_front=("DECEMBER", "31"), page_back=("JANUARY", "1"), flip_u=flip_u)

    # Overhead ceiling spotlight: off -> clicks on (1.70s) -> flickers -> sparks & dies (2.35s)!
    sp_on = cues["spotlight_on"]
    sp_die = cues["spotlight_spark_die"]
    beam_a = 0.0
    spark_u = -1.0
    if sp_on <= t < sp_die:
        u = norm_t(t, sp_on, sp_die)
        # Quick bright click on, then nervous flicker right before blowout
        flicker = 1.0 if u < 0.55 else (0.35 + 0.65 * abs(math.sin(t * 48.0)))
        beam_a = 0.88 * flicker
    elif sp_die <= t <= sp_die + 0.65:
        spark_u = norm_t(t, sp_die, sp_die + 0.65)
        beam_a = (1.0 - spark_u) * 0.45 * abs(math.sin(t * 65.0)) if spark_u < 0.25 else 0.0

    # Stickman: starts in exact loop anchor -> spreads arms hopefully toward spotlight -> drops when light dies
    p_neutral = _pose_standing_loop_anchor(540.0, floor_y, scale=1.12, t=t)
    pel = (540.0, floor_y - 146.0 * 1.12)
    p_spread = build_pose(
        pelvis=pel, torso_angle=0.0, head_tilt=-0.12,
        l_foot_t=(540.0 - 34.0 * 1.12, floor_y),
        r_foot_t=(540.0 + 34.0 * 1.12, floor_y),
        l_hand_t=(540.0 - 118.0 * 1.12, pel[1] - 142.0 * 1.12),
        r_hand_t=(540.0 + 118.0 * 1.12, pel[1] - 142.0 * 1.12),
        facing=1, scale=1.12, front_view=True,
        scarf_sway=0.35, scarf_lift=0.65,
    )
    p_deflated = build_pose(
        pelvis=(540.0, floor_y - 142.0 * 1.12), torso_angle=0.0, head_tilt=0.14,
        l_foot_t=(540.0 - 26.0 * 1.12, floor_y),
        r_foot_t=(540.0 + 26.0 * 1.12, floor_y),
        l_hand_t=(540.0 - 36.0 * 1.12, pel[1] + 34.0 * 1.12),
        r_hand_t=(540.0 + 36.0 * 1.12, pel[1] + 34.0 * 1.12),
        facing=1, scale=1.12, front_view=True,
        scarf_sway=-0.05, scarf_lift=-0.15,
    )

    if t < sp_die:
        w = ease_in_out_sine(norm_t(t, 0.35, 1.85))
        pose = blend_poses(p_neutral, p_spread, w)
    else:
        w = ease_out_cubic(norm_t(t, sp_die + 0.12, sp_die + 1.35))
        pose = blend_poses(p_spread, p_deflated, w)

    pose.rim_col = lerp_col(STICK_RIM_BLUE, (230, 244, 255), clamp(beam_a))
    pose.rim_strength = 0.50 + 0.45 * beam_a
    pose.rim_dir = (0.0, -1.0)

    draw_stickman(canvas, pose, t=t)
    draw_ceiling_spotlight(canvas, assets, 540.0, 140.0, beam_alpha=beam_a, spark_u=spark_u, t=t)
    return canvas


# =============================================================================
# SCENE 2 (0:05 - 0:11): SLUMPED ON CHAIR + STICKY NOTES PILING UP (STATIC CAM)
# =============================================================================

def render_scene_2(assets: RoomAssets, t: float, timing: dict) -> Image.Image:
    canvas = assets.room_bg.copy()
    floor_y = float(assets.floor_y)
    paste_alpha(canvas, assets.blue_ambient, 540, 1080, alpha=0.45, scale=1.10)

    draw_giant_calendar(canvas, 540.0, 720.0, scale=0.96, page_front=("JANUARY", "1"), page_back=("JANUARY", "1"), flip_u=0.0)
    draw_ceiling_spotlight(canvas, assets, 540.0, 140.0, beam_alpha=0.0, spark_u=-1.0, t=t)

    # Wooden chair & slumped stickman centered under the calendar
    chair_x = 505.0
    draw_wooden_chair(canvas, chair_x, floor_y, scale=1.08, facing=1)
    pose = _pose_slumped_chair(chair_x, floor_y, scale=1.08, t=t)
    pose.rim_col = STICK_RIM_BLUE
    pose.rim_strength = 0.55
    pose.rim_dir = (-0.4, -0.9)
    draw_stickman(canvas, pose, t=t)

    # Fluttering yellow sticky notes ("Monday", "next month", "2027") piling up around him!
    _draw_sticky_notes(canvas, assets, t, all_landed=False)
    return canvas


# =============================================================================
# SCENE 3 (0:11 - 0:17): FIREWORKS OUTSIDE WINDOW + SLOW PULL-BACK CAMERA
# =============================================================================

def render_scene_3(assets: RoomAssets, t: float, timing: dict) -> Image.Image:
    canvas = assets.room_bg.copy()
    cues = timing["cues"]
    floor_y = float(assets.floor_y)
    paste_alpha(canvas, assets.blue_ambient, 540, 1080, alpha=0.40, scale=1.08)

    # Small night window on left wall with colorful bursting fireworks!
    fw_tint, fw_flash = draw_window_with_fireworks(canvas, assets, 118.0, 505.0, 198.0, 268.0, t=t, fw_start=cues["fireworks_start"])

    # Giant wall calendar clearly showing JAN 1 (shifted subtly right to balance window)
    draw_giant_calendar(canvas, 620.0, 720.0, scale=0.92, page_front=("JANUARY", "1"), page_back=("JANUARY", "1"), flip_u=0.0)
    draw_ceiling_spotlight(canvas, assets, 540.0, 140.0, beam_alpha=0.0, spark_u=-1.0, t=t)

    # Same wooden chair, same slumped motionless pose, same mess of sticky notes
    chair_x = 515.0
    draw_wooden_chair(canvas, chair_x, floor_y, scale=1.06, facing=1)
    pose = _pose_slumped_chair(chair_x, floor_y, scale=1.06, t=t)
    # Colorful firework reflections lighting his motionless head & scarf from the left window, then fading!
    pose.rim_col = lerp_col(STICK_RIM_BLUE, fw_tint, clamp(fw_flash * 1.15))
    pose.rim_strength = 0.48 + 0.50 * fw_flash
    pose.rim_dir = (-0.85, -0.52)
    draw_stickman(canvas, pose, t=t)

    _draw_sticky_notes(canvas, assets, t, all_landed=True)

    # Subtle colored ambient reflection wash from window fireworks onto the room
    if fw_flash > 0.03:
        d = ImageDraw.Draw(canvas, "RGBA")
        d.polygon([(316, 515), (720, 1080), (540, 1420), (118, 773)], fill=(*fw_tint, int(28 * fw_flash)))

    # Slow pull-back camera (zoom 1.12 -> 1.00 revealing the full lonely room!)
    u = ease_in_out_sine(norm_t(t, 11.0, 17.0))
    return apply_camera(canvas, zoom=lerp(1.12, 1.00, u), pan_x=lerp(-25.0, 0.0, u), pan_y=lerp(35.0, 0.0, u))


# =============================================================================
# SCENE 4 (0:17 - 0:24): TURNS FROM CALENDAR -> SEES HEAP OF CRACKED "2026" BRICKS
# =============================================================================

def render_scene_4(assets: RoomAssets, t: float, timing: dict) -> Image.Image:
    canvas = assets.room_bg.copy()
    floor_y = float(assets.floor_y)
    u_sc = norm_t(t, 17.0, 24.0)
    paste_alpha(canvas, assets.blue_ambient, 600, 1120, alpha=0.44, scale=1.12)

    # Giant calendar now behind him on the left as he turns away from it!
    draw_giant_calendar(canvas, 255.0, 725.0, scale=0.84, page_front=("JANUARY", "1"), page_back=("JANUARY", "1"), flip_u=0.0)
    # Empty wooden chair left behind on the left
    draw_wooden_chair(canvas, 230.0, floor_y, scale=0.98, facing=1)

    # Heap of cracked red bricks marked "2026" on the right side of the floor!
    draw_rubble_heap(canvas, 735.0, floor_y + 16.0, scale=1.02, skip_top=False, warm_glow=0.0)

    # Stickman stands up from chair (17.0-18.6s) and steps toward the rubble heap, looking down at "2026"!
    stand_u = smootherstep(norm_t(t, 17.0, 18.6))
    walk_u = ease_in_out_sine(norm_t(t, 18.4, 20.8))
    sx = lerp(295.0, 468.0, walk_u)
    scale = 1.10

    p_sit = _pose_slumped_chair(230.0, floor_y, scale=1.02, t=t)
    pel_stand = (sx, floor_y - 146.0 * scale)
    step_bob = math.sin(walk_u * math.pi * 2.0) * 6.0 if 0.02 < walk_u < 0.98 else 0.0
    l_stride = math.sin(walk_u * math.pi * 2.0) * 32.0 if 0.02 < walk_u < 0.98 else 0.0

    p_look = build_pose(
        pelvis=(sx, pel_stand[1] - abs(step_bob)),
        torso_angle=lerp(0.06, 0.16, smoothstep(norm_t(t, 20.2, 22.5))),
        head_tilt=lerp(0.10, 0.36, smoothstep(norm_t(t, 20.2, 22.8))),  # Looking down thoughtfully at "2026" bricks
        l_foot_t=(sx - 24.0 * scale - l_stride, floor_y),
        r_foot_t=(sx + 26.0 * scale + l_stride, floor_y),
        l_hand_t=(sx - 22.0 * scale, pel_stand[1] + 22.0 * scale),
        r_hand_t=(sx + 28.0 * scale, pel_stand[1] + 26.0 * scale),
        facing=1, scale=scale, slouch=0.12,
        elbow_dir=(-0.25, 0.98), knee_dir=(1.0, -0.1),
        scarf_sway=0.22 * (1.0 - walk_u) + 0.08 * math.sin(t * 2.0),
    )
    pose = blend_poses(p_sit, p_look, stand_u)
    pose.rim_col = STICK_RIM_BLUE
    pose.rim_strength = 0.56
    pose.rim_dir = (-0.5, -0.85)
    draw_stickman(canvas, pose, t=t)

    # Camera slowly moves over his shoulder toward the "2026" bricks!
    cam_u = ease_in_out_sine(norm_t(t, 17.5, 23.8))
    return apply_camera(canvas, zoom=lerp(1.00, 1.15, cam_u), pan_x=lerp(0.0, 95.0, cam_u), pan_y=lerp(0.0, 110.0, cam_u))


# =============================================================================
# SCENE 5 (0:24 - 0:31): PICKS UP BRICK -> BLOWS DUST -> SETS DOWN -> GOLD LIGHT GROWS!
# =============================================================================

def render_scene_5(assets: RoomAssets, t: float, timing: dict) -> Image.Image:
    canvas = assets.room_bg.copy()
    cues = timing["cues"]
    floor_y = float(assets.floor_y)

    dust_t = cues["dust_puff"]    # ~26.25s
    thud_t = cues["brick_thud"]   # ~27.35s

    # Warm golden light grows steadily OUTWARD FROM THE BRICK (not from above!) right after brick thud!
    gold_u = smootherstep(norm_t(t, thud_t, 30.6))

    # Cool blue ambient gradually gives way to warm brick radiance on the floorboards & navy walls!
    paste_alpha(canvas, assets.blue_ambient, 540, 1040, alpha=0.38 * (1.0 - gold_u * 0.7), scale=1.10)

    # Rubble heap sits to the right; top brick lifted once t >= 25.05s!
    heap_x = 765.0
    brick_lifted = t >= 25.05
    draw_rubble_heap(canvas, heap_x, floor_y + 18.0, scale=0.96, skip_top=brick_lifted, warm_glow=gold_u)

    # Brick placement spot on clean wooden floor!
    place_pos = (555.0, floor_y + 6.0)

    # Warm golden light radiating from the placed brick across the room (drawn behind & around brick/stickman!)
    if gold_u > 0.01:
        pulse = 1.0 + 0.05 * math.sin((t - thud_t) * 3.2)
        paste_alpha(canvas, assets.gold_glow_big, place_pos[0], place_pos[1] - 90.0, alpha=0.96 * gold_u, scale=(0.65 + 1.25 * gold_u) * pulse)
        paste_alpha(canvas, assets.gold_glow_core, place_pos[0], place_pos[1] - 12.0, alpha=0.92 * gold_u, scale=(0.50 + 0.72 * gold_u) * pulse)

    # Kneeling stickman on left-center (x=378):
    # 24.0-25.05s: kneels & reaches for top "2026" brick
    # 25.05-26.05s: lifts brick up cleanly in front of face
    # 26.05-27.35s: leans in & blows soft wispy dust cloud off the brick (dust_t = 26.10s!)
    # 27.35-28.58s: lowers & sets brick firmly down onto clean floor right at thud_t = 28.58s!
    # 28.58-31.00s: golden light blooms outward FROM THE BRICK as he rises gently in wonder!
    sx = 378.0
    scale = 1.15
    kneel_pel = (sx - 18.0, floor_y - 98.0 * scale)

    top_brick_pos = (heap_x - 4.0 * 0.96, floor_y + 18.0 - 124.0 * 0.96)
    inspect_pos = (sx + 148.0, floor_y - 184.0 * scale)

    if t < 25.05:
        u = ease_in_out_sine(norm_t(t, 24.0, 25.05))
        brick_pos = top_brick_pos
        hand_t = lerp2((sx + 55.0, floor_y - 135.0 * scale), (top_brick_pos[0] - 25.0, top_brick_pos[1]), u)
        torso_a = lerp(0.18, 0.44, u)
        head_t = lerp(0.22, 0.25, u)
        brick_ang = 6.0
    elif t < 26.05:
        u = ease_in_out_sine(norm_t(t, 25.05, 26.05))
        brick_pos = lerp2(top_brick_pos, inspect_pos, u)
        hand_t = (brick_pos[0] - 26.0, brick_pos[1] + 14.0)
        torso_a = lerp(0.44, 0.20, u)
        head_t = lerp(0.25, 0.10, u)
        brick_ang = lerp(6.0, -3.0, u)
    elif t < 27.65:
        # Blowing wispy dust cloud off the brick!
        u = norm_t(t, 26.05, 27.65)
        lean = math.sin(u * math.pi)
        brick_pos = inspect_pos
        hand_t = (brick_pos[0] - 26.0, brick_pos[1] + 14.0)
        torso_a = 0.20 + 0.08 * lean
        head_t = 0.10 + 0.10 * lean
        brick_ang = -3.0
    elif t < thud_t:
        # Setting the brick firmly down on the clean floor right on thud_t (28.58s)!
        u = ease_in_cubic(norm_t(t, 27.65, thud_t))
        brick_pos = lerp2(inspect_pos, place_pos, u)
        hand_t = (brick_pos[0] - 22.0, brick_pos[1] + 4.0)
        torso_a = lerp(0.20, 0.48, u)
        head_t = lerp(0.14, 0.36, u)
        brick_ang = lerp(-3.0, 0.0, u)
    else:
        u = ease_out_cubic(norm_t(t, thud_t + 0.10, 30.6))
        brick_pos = place_pos
        hand_t = lerp2((place_pos[0] - 26.0, place_pos[1] - 4.0), (sx + 68.0, floor_y - 102.0 * scale), u)
        torso_a = lerp(0.48, 0.16, u)
        head_t = lerp(0.36, 0.26, u)
        brick_ang = 0.0

    pose = build_pose(
        pelvis=kneel_pel, torso_angle=torso_a, head_tilt=head_t,
        l_foot_t=(sx - 85.0, floor_y), r_foot_t=(sx + 48.0, floor_y),
        l_hand_t=(hand_t[0] - 16.0, hand_t[1] - 4.0),
        r_hand_t=hand_t,
        facing=1, scale=scale, slouch=0.18,
        elbow_dir=(-0.55, 0.85), knee_dir=(1.0, 0.2),
        scarf_sway=0.12 if t < dust_t else (0.35 if t < 27.0 else 0.10),
        scarf_lift=0.18 if dust_t <= t <= 27.0 else 0.0,
    )
    # Clean realistic kneeling silhouette (back knee touching floor, front foot planted firmly!)
    pose.l_knee = (sx - 18.0, floor_y - 6.0)
    pose.l_foot = (sx - 92.0, floor_y - 4.0)
    pose.r_knee = (sx + 58.0, floor_y - 78.0 * scale)
    pose.r_foot = (sx + 48.0, floor_y)

    # Warm golden rim light illuminating him strictly FROM BELOW (the brick!) once placed!
    pose.rim_col = lerp_col(STICK_RIM_BLUE, STICK_RIM_GOLD, gold_u)
    pose.rim_strength = 0.52 + 0.48 * gold_u
    pose.rim_dir = (lerp(-0.3, 0.65, gold_u), lerp(-0.9, 0.75, gold_u))

    draw_stickman(canvas, pose, t=t)

    # Draw the hero cracked "2026" brick!
    if brick_lifted:
        draw_brick_3d(
            canvas, brick_pos[0], brick_pos[1],
            w=118.0, h=52.0, depth=26.0,
            angle_deg=brick_ang, label="2026", cracked=True, warm_glow=gold_u,
        )

    # Soft misty dust puff cloud (pre-baked radial sprite, no hard circles!)
    if dust_t <= t <= dust_t + 1.15:
        du = norm_t(t, dust_t, dust_t + 1.15)
        for i in range(14):
            ang = lerp(-0.48, 0.38, (i * 0.29) % 1.0)
            spd = 145.0 + (i % 5) * 44.0
            px = inspect_pos[0] + 24.0 + math.cos(ang) * spd * ease_out_cubic(du)
            py = inspect_pos[1] - 22.0 + math.sin(ang) * spd * ease_out_cubic(du) - 26.0 * du
            sc = (0.42 + (i % 4) * 0.20) * (0.65 + 1.05 * du)
            pa = 0.65 * math.sin(du * math.pi) * (1.0 - du * 0.40)
            paste_alpha(canvas, assets.dust_puff_sprite, px, py, alpha=pa, scale=sc)

    # Subtle golden motes rising softly off the placed brick once warm light grows!
    if gold_u > 0.08:
        d = ImageDraw.Draw(canvas, "RGBA")
        for i in range(14):
            mu = ((t - thud_t) * 0.42 + i * 0.13) % 1.0
            mx = place_pos[0] + math.sin(i * 2.4 + t * 1.6) * (60.0 + 95.0 * mu)
            my = place_pos[1] - 12.0 - mu * 310.0
            ma = int(205 * gold_u * math.sin(mu * math.pi))
            mr = 2.5 + (i % 3) * 1.2
            d.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(255, 232, 152, ma))

    # Gentle close-up on brick, then slow rise as golden light fills the room!
    rise_u = ease_in_out_sine(norm_t(t, thud_t + 0.2, 30.9))
    return apply_camera(canvas, zoom=lerp(1.22, 1.02, rise_u), pan_x=lerp(20.0, 0.0, rise_u), pan_y=lerp(145.0, 20.0, rise_u))


# =============================================================================
# SCENE 6 (0:31 - 0:36): SHORT NEAT WALL + CALENDAR FLIPS BACK DEC 31 + SEAMLESS LOOP!
# =============================================================================

def render_scene_6(assets: RoomAssets, t: float, timing: dict) -> Image.Image:
    canvas = assets.room_bg.copy()
    cues = timing["cues"]
    floor_y = float(assets.floor_y)
    u_sc = norm_t(t, 31.0, 36.0)

    # Warm golden light fades gently back to dim navy-blue by 35.6s so t=36.0 matches t=0.0!
    warm_fade = 1.0 - smootherstep(norm_t(t, 31.8, 35.5))
    paste_alpha(canvas, assets.blue_ambient, 540, 1080, alpha=lerp(0.25, 0.52, 1.0 - warm_fade), scale=1.15)
    if warm_fade > 0.01:
        paste_alpha(canvas, assets.gold_glow_big, 735.0, floor_y - 70.0, alpha=0.72 * warm_fade, scale=1.18)

    # Giant wall calendar behind him flips BACKWARD: JANUARY 1 -> DECEMBER 31!
    flip_back_u = smootherstep(norm_t(t, cues["cal_flip_back"], cues["cal_flip_back"] + 1.20))
    draw_giant_calendar(
        canvas, 540.0, 745.0, scale=1.0,
        page_front=("JANUARY", "1"),
        page_back=("DECEMBER", "31"),
        flip_u=flip_back_u,
        warm_tint=warm_fade * 0.6,
    )

    # Short neat wall of red bricks standing cleanly beside him (fades smoothly to edge as loop push-in centers!)
    wall_alpha_fade = 1.0 - smootherstep(norm_t(t, 34.4, 35.85))
    if wall_alpha_fade > 0.02:
        if wall_alpha_fade >= 0.98:
            draw_neat_short_wall(canvas, 785.0, floor_y + 6.0, scale=0.88, warm_glow=warm_fade)
        else:
            wall_layer = canvas.copy()
            draw_neat_short_wall(wall_layer, 785.0, floor_y + 6.0, scale=0.88, warm_glow=warm_fade)
            canvas = Image.blend(canvas, wall_layer, wall_alpha_fade)

    # Stickman stands proudly beside the short wall, then smoothly centers into EXACT opening frame pose!
    center_u = smootherstep(norm_t(t, 31.8, 35.5))
    sx = lerp(455.0, 540.0, center_u)
    p_beside = build_pose(
        pelvis=(sx, floor_y - 146.0 * 1.12), torso_angle=0.0, head_tilt=-0.04,
        l_foot_t=(sx - 30.0 * 1.12, floor_y),
        r_foot_t=(sx + 30.0 * 1.12, floor_y),
        l_hand_t=(sx - 44.0 * 1.12, floor_y - 146.0 * 1.12 + 22.0),
        r_hand_t=(sx + 48.0 * 1.12, floor_y - 146.0 * 1.12 + 18.0),
        facing=1, scale=1.12, front_view=True,
        scarf_sway=0.14 * math.sin(t * 2.2), scarf_lift=0.08 * warm_fade,
    )
    p_loop_end = _pose_standing_loop_anchor(540.0, floor_y, scale=1.12, t=t)
    pose = blend_poses(p_beside, p_loop_end, center_u)
    pose.rim_col = lerp_col(STICK_RIM_BLUE, STICK_RIM_GOLD, warm_fade)
    pose.rim_strength = 0.50 + 0.35 * warm_fade
    pose.rim_dir = (lerp(0.0, 0.7, warm_fade), lerp(-1.0, 0.4, warm_fade))

    draw_stickman(canvas, pose, t=t)
    draw_ceiling_spotlight(canvas, assets, 540.0, 140.0, beam_alpha=0.0, spark_u=-1.0, t=t)

    # Slow push-in ending straight on, centered at zoom=1.00 — EXACT match to opening frame (0.00s)!
    # (Slight wide framing at 31.0s zoom=1.00 -> subtle breathing push to 1.00 centered)
    push_u = ease_in_out_sine(u_sc)
    return apply_camera(canvas, zoom=lerp(1.04, 1.00, push_u), pan_x=lerp(35.0, 0.0, push_u), pan_y=lerp(20.0, 0.0, push_u))


def draw_active_caption(canvas: Image.Image, t: float, timing: dict) -> None:
    for cap in timing["captions"]:
        s0, s1 = float(cap["start"]), float(cap["end"])
        if s0 <= t <= s1:
            fi, fo = 0.14, 0.14
            if t < s0 + fi:
                u = ease_out_cubic(norm_t(t, s0, s0 + fi))
                a, sl = u, (1.0 - u) * 8.0
            elif t > s1 - fo:
                u = ease_in_out_sine(norm_t(t, s1 - fo, s1))
                a, sl = 1.0 - u, -u * 4.0
            else:
                a, sl = 1.0, 0.0
            draw_caption_chunk(canvas, cap["text"], cap.get("emphasis", ""), alpha=a, slide_px=sl)
            break
