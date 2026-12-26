"""Upgraded dark-minimalist stick-figure renderer with TRUE anatomy, 2-bone IK, and distinct characters.

Character styles (`style=`):
- "hero"    : Ivory white + spiky swept hair + fluttering teal/gold headband tails
- "rival"   : Steel slate-blue + messy drooping hair + muted crimson necktie
- "friend1" : Sage-teal + tall swoosh pompadour hair
- "friend2" : Soft lavender-slate + round curly tuft hair
- "friend3" : Dusty amber-sand + baseball cap with visor
"""

import math
from typing import Dict, List, Optional, Tuple

from PIL import Image, ImageDraw, ImageFilter

from core_math import Vec2, clamp, lerp, lerp_rgb, solve_ik_2bone
from scene_plan import (
    AQUA,
    FRIEND1_BODY,
    FRIEND2_BODY,
    FRIEND3_BODY,
    GOLD,
    GOLD_BRIGHT,
    GREY,
    GREY_DARK,
    HERO_BODY,
    PHONE_BLUE,
    RED_CORE,
    RED_GLOW,
    RIVAL_BODY,
    TEAL,
)


def _tapered_limb(
    draw: ImageDraw.ImageDraw,
    p0: Vec2,
    p1: Vec2,
    r0: float,
    r1: float,
    color: Tuple[int, int, int, int],
) -> None:
    dx = p1[0] - p0[0]
    dy = p1[1] - p0[1]
    d = math.hypot(dx, dy)
    if d < 1e-4:
        draw.ellipse((p0[0] - r0, p0[1] - r0, p0[0] + r0, p0[1] + r0), fill=color)
        return
    nx = -dy / d
    ny = dx / d
    poly = [
        (p0[0] + nx * r0, p0[1] + ny * r0),
        (p1[0] + nx * r1, p1[1] + ny * r1),
        (p1[0] - nx * r1, p1[1] - ny * r1),
        (p0[0] - nx * r0, p0[1] - ny * r0),
    ]
    draw.polygon(poly, fill=color)
    draw.ellipse((p0[0] - r0, p0[1] - r0, p0[0] + r0, p0[1] + r0), fill=color)
    draw.ellipse((p1[0] - r1, p1[1] - r1, p1[0] + r1, p1[1] + r1), fill=color)


def _draw_shoe(
    draw: ImageDraw.ImageDraw,
    ankle: Vec2,
    angle: float,
    scale: float,
    color: Tuple[int, int, int, int],
    facing: float = 1.0,
) -> None:
    ca = math.cos(angle) * facing
    sa = math.sin(angle)
    heel = (ankle[0] - ca * 4.5 * scale, ankle[1] - sa * 4.5 * scale + 2.5 * scale)
    toe = (ankle[0] + ca * 15.5 * scale, ankle[1] + sa * 15.5 * scale + 2.5 * scale)
    _tapered_limb(draw, heel, toe, 4.5 * scale, 3.2 * scale, color)


def _get_style_colors(style: str, grey_fade: float) -> Tuple[Tuple[int, int, int], Tuple[int, int, int]]:
    base_map = {
        "hero": HERO_BODY,
        "rival": RIVAL_BODY,
        "friend1": FRIEND1_BODY,
        "friend2": FRIEND2_BODY,
        "friend3": FRIEND3_BODY,
    }
    base = base_map.get(style, HERO_BODY)
    body = lerp_rgb(base, GREY, grey_fade * 0.65)
    back = tuple(max(18, int(c * 0.72)) for c in body)
    return body, back  # type: ignore


def _draw_hair_and_accessory(
    draw: ImageDraw.ImageDraw,
    joints: dict,
    scale: float,
    style: str,
    facing: float,
    t: float,
    body_col: Tuple[int, int, int, int],
    a_int: int,
    gold_glow: float,
) -> None:
    hx, hy = joints["head"]
    nx, ny = joints["neck"]
    sx, sy = joints["shoulder"]
    r = 19.5 * scale
    f = 1.0 if facing >= 0 else -1.0

    hair_col = body_col
    if style == "hero":
        # Sleek spiky swept-back hair silhouette
        spikes = [
            (hx - f * r * 0.75, hy - r * 0.35),
            (hx - f * r * 1.15, hy - r * 0.95),
            (hx - f * r * 0.45, hy - r * 0.95),
            (hx - f * r * 0.65, hy - r * 1.48),
            (hx + f * r * 0.10, hy - r * 1.05),
            (hx + f * r * 0.42, hy - r * 1.38),
            (hx + f * r * 0.65, hy - r * 0.62),
        ]
        draw.polygon(spikes, fill=hair_col)
        # Signature teal/gold headband + 2 fluttering dynamic tails!
        hb_rgb = lerp_rgb(TEAL, GOLD_BRIGHT, clamp(gold_glow * 0.9))
        hb_col = (*hb_rgb, a_int)
        draw.line(
            [(hx - f * r * 0.98, hy - r * 0.25), (hx + f * r * 0.96, hy - r * 0.25)],
            fill=hb_col,
            width=max(3, int(5.5 * scale)),
        )
        # Dynamic fluttering tails trailing behind head
        w1 = math.sin(t * 14.0) * 6.0 * scale
        w2 = math.cos(t * 11.5) * 8.0 * scale
        t_start = (hx - f * r * 0.95, hy - r * 0.25)
        draw.line(
            [t_start, (t_start[0] - f * 18 * scale, t_start[1] + 5 * scale + w1), (t_start[0] - f * 34 * scale, t_start[1] + 10 * scale + w2)],
            fill=hb_col,
            width=max(2, int(4.0 * scale)),
            joint="curve",
        )
        draw.line(
            [t_start, (t_start[0] - f * 14 * scale, t_start[1] + 12 * scale - w1 * 0.6), (t_start[0] - f * 26 * scale, t_start[1] + 20 * scale - w2 * 0.7)],
            fill=(*hb_rgb, int(a_int * 0.8)),
            width=max(2, int(3.0 * scale)),
            joint="curve",
        )

    elif style == "rival":
        # Flat messy slouch hair drooping over forehead
        tuft = [
            (hx - f * r * 0.88, hy - r * 0.25),
            (hx - f * r * 0.72, hy - r * 1.15),
            (hx + f * r * 0.05, hy - r * 1.12),
            (hx + f * r * 0.85, hy - r * 0.92),
            (hx + f * r * 1.08, hy - r * 0.25),
            (hx + f * r * 0.55, hy - r * 0.55),
        ]
        draw.polygon(tuft, fill=hair_col)
        # Signature muted crimson necktie fluttering slightly at chest
        sw = math.sin(t * 4.2) * 3.0 * scale
        tie_col = (*RED_CORE, int(a_int * 0.92))
        tie_top = (nx + f * 3.0 * scale, ny + 4.0 * scale)
        tie_mid = (sx + f * 8.0 * scale + sw * 0.5, sy + 20.0 * scale)
        tie_tip = (sx + f * 10.0 * scale + sw, sy + 34.0 * scale)
        draw.polygon([
            (tie_top[0] - 4 * scale, tie_top[1]),
            (tie_top[0] + 4 * scale, tie_top[1]),
            (tie_mid[0] + 5.5 * scale, tie_mid[1]),
            tie_tip,
            (tie_mid[0] - 5.5 * scale, tie_mid[1]),
        ], fill=tie_col)

    elif style == "friend1":
        # Tall retro swoosh / pompadour hair
        pomp = [
            (hx - f * r * 0.85, hy - r * 0.25),
            (hx - f * r * 0.55, hy - r * 1.38),
            (hx + f * r * 0.75, hy - r * 1.55),
            (hx + f * r * 1.18, hy - r * 0.88),
            (hx + f * r * 0.65, hy - r * 0.45),
        ]
        draw.polygon(pomp, fill=hair_col)

    elif style == "friend2":
        # Distinct round curly afro / cloud silhouette
        for ox, oy, cr in [(-0.55, -0.75, 0.58), (0.0, -1.02, 0.65), (0.55, -0.75, 0.55), (-0.75, -0.25, 0.42), (0.75, -0.25, 0.40)]:
            cx = hx + f * ox * r
            cy = hy + oy * r
            draw.ellipse((cx - cr * r, cy - cr * r, cx + cr * r, cy + cr * r), fill=hair_col)

    elif style == "friend3":
        # Backward baseball cap + visor
        cap_col = (58, 72, 92, a_int)
        visor_col = (218, 128, 74, a_int)
        draw.pieslice((hx - r * 1.08, hy - r * 1.16, hx + r * 1.08, hy + r * 0.68), 180, 360, fill=cap_col)
        # Backward brim pointing behind head
        bx0 = hx - f * r * 1.55
        bx1 = hx - f * r * 0.65
        draw.line([(bx0, hy - r * 0.22), (bx1, hy - r * 0.30)], fill=visor_col, width=max(4, int(7.5 * scale)))


def _draw_skeleton(
    draw: ImageDraw.ImageDraw,
    joints: dict,
    scale: float,
    body_color: Tuple[int, int, int, int],
    back_color: Tuple[int, int, int, int],
    rim_color: Optional[Tuple[int, int, int, int]] = None,
    facing: float = 1.0,
    style: str = "hero",
    t: float = 0.0,
    gold_glow: float = 0.0,
    draw_acc: bool = True,
) -> None:
    hip = joints["hip"]
    shoulder = joints["shoulder"]
    neck = joints["neck"]
    head = joints["head"]

    r_thigh = 8.4 * scale
    r_knee = 6.2 * scale
    r_ankle = 4.2 * scale
    r_uarm = 6.1 * scale
    r_elbow = 4.7 * scale
    r_wrist = 3.6 * scale
    r_head = 19.5 * scale

    # Back leg
    _tapered_limb(draw, hip, joints["knee_b"], r_thigh, r_knee, back_color)
    _tapered_limb(draw, joints["knee_b"], joints["ankle_b"], r_knee, r_ankle, back_color)
    _draw_shoe(draw, joints["ankle_b"], joints.get("pitch_b", 0.0), scale, back_color, facing)

    # Back arm
    _tapered_limb(draw, shoulder, joints["elbow_b"], r_uarm, r_elbow, back_color)
    _tapered_limb(draw, joints["elbow_b"], joints["hand_b"], r_elbow, r_wrist, back_color)

    # Athletic V-shaped tapered torso
    dx = shoulder[0] - hip[0]
    dy = shoulder[1] - hip[1]
    d = max(1e-4, math.hypot(dx, dy))
    nx, ny = -dy / d, dx / d
    sh_w = 13.5 * scale
    wa_w = 7.8 * scale
    hp_w = 9.0 * scale
    waist = (lerp(hip[0], shoulder[0], 0.36), lerp(hip[1], shoulder[1], 0.36))
    torso_poly = [
        (shoulder[0] + nx * sh_w, shoulder[1] + ny * sh_w),
        (waist[0] + nx * wa_w, waist[1] + ny * wa_w),
        (hip[0] + nx * hp_w, hip[1] + ny * hp_w),
        (hip[0] - nx * hp_w, hip[1] - ny * hp_w),
        (waist[0] - nx * wa_w, waist[1] - ny * wa_w),
        (shoulder[0] - nx * sh_w, shoulder[1] - ny * sh_w),
    ]
    draw.polygon(torso_poly, fill=body_color)
    draw.ellipse((shoulder[0] - sh_w, shoulder[1] - sh_w * 0.72, shoulder[0] + sh_w, shoulder[1] + sh_w * 0.72), fill=body_color)
    draw.ellipse((hip[0] - hp_w, hip[1] - hp_w * 0.75, hip[0] + hp_w, hip[1] + hp_w * 0.75), fill=body_color)

    if rim_color is not None:
        side = facing
        draw.line(
            [
                (shoulder[0] + nx * sh_w * 0.86 * side, shoulder[1] + ny * sh_w * 0.86 * side),
                (hip[0] + nx * hp_w * 0.86 * side, hip[1] + ny * hp_w * 0.86 * side),
            ],
            fill=rim_color,
            width=max(2, int(2.6 * scale)),
        )

    # Neck & head
    _tapered_limb(draw, shoulder, neck, 5.8 * scale, 4.8 * scale, body_color)
    draw.ellipse((head[0] - r_head, head[1] - r_head, head[0] + r_head, head[1] + r_head), fill=body_color)
    if rim_color is not None:
        if facing >= 0:
            draw.arc((head[0] - r_head + 1, head[1] - r_head + 1, head[0] + r_head - 1, head[1] + r_head - 1), -120, 28, fill=rim_color, width=max(2, int(2.8 * scale)))
        else:
            draw.arc((head[0] - r_head + 1, head[1] - r_head + 1, head[0] + r_head - 1, head[1] + r_head - 1), 152, 300, fill=rim_color, width=max(2, int(2.8 * scale)))

    # Front leg
    _tapered_limb(draw, hip, joints["knee_f"], r_thigh, r_knee, body_color)
    _tapered_limb(draw, joints["knee_f"], joints["ankle_f"], r_knee, r_ankle, body_color)
    _draw_shoe(draw, joints["ankle_f"], joints.get("pitch_f", 0.0), scale, body_color, facing)

    # Front arm
    _tapered_limb(draw, shoulder, joints["elbow_f"], r_uarm, r_elbow, body_color)
    _tapered_limb(draw, joints["elbow_f"], joints["hand_f"], r_elbow, r_wrist, body_color)

    # Hair & distinct character accessories drawn on top!
    if draw_acc:
        _draw_hair_and_accessory(draw, joints, scale, style, facing, t, body_color, body_color[3], gold_glow)


def compute_pose(
    pose: str,
    x: float,
    gy: float,
    scale: float,
    t: float,
    phase: float = 0.0,
    facing: float = 1.0,
    fatigue: float = 0.0,
) -> dict:
    """Compute anatomically clean, grounded 2-bone IK skeleton joints."""
    f = 1.0 if facing >= 0 else -1.0
    thigh = 43.0 * scale
    shin = 41.0 * scale
    uarm = 32.0 * scale
    farm = 28.0 * scale
    torso_len = 56.0 * scale
    neck_len = 13.0 * scale
    head_off = 17.5 * scale
    kb = -1.0 * f   # knee bends forward (+x when facing right)
    eb = 1.0 * f    # elbow bends backward (-x when facing right)

    def _stand_base(lean: float = 0.03, hip_h: float = 86.5, head_drop: float = 0.0, spread: float = 10.0, knee_soft: float = 0.0):
        """Natural TALL upright standing posture (zero accidental squat crouch!)."""
        breathe = math.sin(t * 2.6) * 1.4 * scale
        hh = (hip_h - knee_soft) * scale
        hip = (x, gy - hh + breathe * 0.35)
        sh = (hip[0] + f * math.sin(lean) * torso_len, hip[1] - math.cos(lean) * torso_len + breathe * 0.45)
        nk = (sh[0] + f * math.sin(lean * 0.65) * neck_len, sh[1] - math.cos(lean * 0.65) * neck_len)
        hd = (nk[0] + f * (2.0 + head_drop * 11.0) * scale, nk[1] - head_off + head_drop * 9.0 * scale)
        kf, af = solve_ik_2bone(hip, (x + f * spread * scale, gy - 5.0 * scale), thigh, shin, kb)
        kbj, ab = solve_ik_2bone(hip, (x - f * spread * scale, gy - 5.0 * scale), thigh, shin, kb)
        return hip, sh, nk, hd, kf, af, kbj, ab

    # ---- TRUE STRAIGHT-PLANK PUSH-UP (zero knee buckling!) ----
    if pose in ("pushup", "pushup_rain"):
        spd = 3.2 if pose == "pushup_rain" else 6.28
        raw_d = 0.5 - 0.5 * math.cos(phase if phase != 0.0 else t * spd)
        # Smooth athletic dwell at top and bottom
        depth = raw_d * raw_d * (3.0 - 2.0 * raw_d)
        if pose == "pushup_rain":
            depth = 0.25 + 0.72 * depth

        foot_f = (x - f * 72.0 * scale, gy - 6.0 * scale)
        foot_b = (x - f * 76.0 * scale, gy - 7.5 * scale)
        hand_f_pt = (x + f * 52.0 * scale, gy - 5.0 * scale)
        hand_b_pt = (x + f * 44.0 * scale, gy - 5.5 * scale)

        # Straight rigid plank line from ankles -> knees -> hips -> shoulders -> neck -> head!
        sh_y = gy - lerp(55.0, 21.0, depth) * scale
        sh = (x + f * 46.0 * scale, sh_y)
        # Hip & knee collinear along plank (subtle core sag only when fatigued in rain)
        sag = (5.0 * fatigue * depth) * scale
        hip = (lerp(foot_f[0], sh[0], 0.45), lerp(foot_f[1], sh[1], 0.45) + sag)
        knee_f = (lerp(foot_f[0], hip[0], 0.50), lerp(foot_f[1], hip[1], 0.50) + 1.0 * scale)
        knee_b = (lerp(foot_b[0], hip[0], 0.50), lerp(foot_b[1], hip[1], 0.50) + 0.5 * scale)

        # Spine angle drives neck & head straight ahead in neutral alignment
        dx_p = sh[0] - foot_f[0]
        dy_p = sh[1] - foot_f[1]
        dp = max(1e-4, math.hypot(dx_p, dy_p))
        ux, uy = dx_p / dp, dy_p / dp
        nk = (sh[0] + ux * neck_len, sh[1] + uy * neck_len)
        hd = (nk[0] + ux * (head_off * 0.95) + f * 3.0 * scale, nk[1] + uy * (head_off * 0.65) + (fatigue * 6.0 * scale))

        # Elbows bend cleanly BACKWARD toward feet (+1.0 * f)!
        ef, hf = solve_ik_2bone(sh, hand_f_pt, uarm, farm, bend_dir=1.0 * f)
        ebj, hb = solve_ik_2bone(sh, hand_b_pt, uarm, farm, bend_dir=1.0 * f)
        return dict(hip=hip, shoulder=sh, neck=nk, head=hd, knee_f=knee_f, ankle_f=foot_f, pitch_f=1.35,
                    knee_b=knee_b, ankle_b=foot_b, pitch_b=1.35, elbow_f=ef, hand_f=hf, elbow_b=ebj, hand_b=hb)

    # ---- LYING / SLEEP / SNOOZE / PHONE 3AM ----
    if pose in ("snooze_roll", "sleep_early", "phone_3am"):
        bed_y = gy - 24.0 * scale
        hip = (x - f * 6.0 * scale, bed_y - 6.0 * scale)
        sh = (x - f * 52.0 * scale, bed_y - 10.0 * scale)
        nk = (sh[0] - f * 10.0 * scale, sh[1] - 4.0 * scale)
        hd = (nk[0] - f * 13.0 * scale, nk[1] - 6.0 * scale)
        if pose == "phone_3am":
            # Propped up on elbow staring at glowing blue phone
            sh = (x - f * 44.0 * scale, bed_y - 32.0 * scale)
            nk = (sh[0] + f * 10.0 * scale, sh[1] - 10.0 * scale)
            hd = (nk[0] + f * 13.0 * scale, nk[1] - 5.0 * scale)
            kf, af = solve_ik_2bone(hip, (x + f * 54.0 * scale, bed_y - 2.0 * scale), thigh, shin, kb)
            kbj, ab = solve_ik_2bone(hip, (x + f * 46.0 * scale, bed_y - 4.0 * scale), thigh, shin, kb)
            ef, hf = solve_ik_2bone(sh, (x + f * 6.0 * scale, bed_y - 44.0 * scale), uarm, farm, eb)
            ebj, hb = solve_ik_2bone(sh, (x - f * 38.0 * scale, bed_y - 2.0 * scale), uarm, farm, eb)
        elif pose == "snooze_roll":
            swat = math.sin(phase) * 10.0 * scale
            kf, af = solve_ik_2bone(hip, (x + f * 32.0 * scale, bed_y + 1.0 * scale), thigh, shin, kb)
            kbj, ab = solve_ik_2bone(hip, (x + f * 24.0 * scale, bed_y + 2.0 * scale), thigh, shin, kb)
            ef, hf = solve_ik_2bone(sh, (x - f * 8.0 * scale, bed_y - 34.0 * scale + swat), uarm, farm, eb)
            ebj, hb = solve_ik_2bone(sh, (x - f * 40.0 * scale, bed_y - 2.0 * scale), uarm, farm, eb)
        else:
            breathe = math.sin(t * 2.2) * 2.0 * scale
            sh = (sh[0], sh[1] - breathe)
            kf, af = solve_ik_2bone(hip, (x + f * 58.0 * scale, bed_y - 2.0 * scale), thigh, shin, kb)
            kbj, ab = solve_ik_2bone(hip, (x + f * 50.0 * scale, bed_y - 2.0 * scale), thigh, shin, kb)
            ef, hf = solve_ik_2bone(sh, (x - f * 16.0 * scale, bed_y - 10.0 * scale), uarm, farm, eb)
            ebj, hb = solve_ik_2bone(sh, (x - f * 26.0 * scale, bed_y - 6.0 * scale), uarm, farm, eb)
        return dict(hip=hip, shoulder=sh, neck=nk, head=hd, knee_f=kf, ankle_f=af, pitch_f=0.45,
                    knee_b=kbj, ankle_b=ab, pitch_b=0.45, elbow_f=ef, hand_f=hf, elbow_b=ebj, hand_b=hb)

    # ---- ALARM GETUP (tall brisk stand reaching sharply to stop alarm!) ----
    if pose == "alarm_getup":
        hip, sh, nk, hd, kf, af, kbj, ab = _stand_base(lean=0.14, hip_h=85.5, spread=16.0)
        tap = math.sin(phase * 1.4) * 7.0 * scale
        ef, hf = solve_ik_2bone(sh, (sh[0] + f * 48.0 * scale, sh[1] + 22.0 * scale + tap), uarm, farm, eb)
        ebj, hb = solve_ik_2bone(sh, (sh[0] - f * 20.0 * scale, sh[1] + 28.0 * scale), uarm, farm, eb)
        return dict(hip=hip, shoulder=sh, neck=nk, head=hd, knee_f=kf, ankle_f=af, pitch_f=0.0,
                    knee_b=kbj, ankle_b=ab, pitch_b=0.0, elbow_f=ef, hand_f=hf, elbow_b=ebj, hand_b=hb)

    # ---- SEATED POSES (exact 90° chair geometry: thighs horizontal, shins vertical!) ----
    if pose in ("read_book", "write_notebook", "chips", "gamepad", "couch_sink"):
        seat_y = gy - 44.0 * scale if pose != "couch_sink" else gy - 34.0 * scale
        hip = (x - f * 18.0 * scale, seat_y)
        slouch_map = {
            "read_book": 0.12,
            "write_notebook": 0.22,
            "chips": -0.14,
            "gamepad": 0.24,
            "couch_sink": -0.44,
        }
        slouch = slouch_map[pose]
        sh = (hip[0] + f * math.sin(slouch) * torso_len, hip[1] - math.cos(slouch) * torso_len)
        nk = (sh[0] + f * (5.0 if slouch > 0 else -2.0) * scale, sh[1] - neck_len * 0.9)
        hd_drop = 0.28 if pose in ("read_book", "write_notebook", "gamepad") else -0.05
        hd = (nk[0] + f * (6.0 + hd_drop * 8.0) * scale, nk[1] - head_off * (0.90 - hd_drop * 0.22))

        if pose == "couch_sink":
            knee_f = (hip[0] + f * 38.0 * scale, seat_y - 2.0 * scale)
            ankle_f = (hip[0] + f * 64.0 * scale, gy - 5.0 * scale)
            knee_b = (hip[0] + f * 34.0 * scale, seat_y - 4.0 * scale)
            ankle_b = (hip[0] + f * 58.0 * scale, gy - 5.0 * scale)
        else:
            knee_f = (hip[0] + f * 39.0 * scale, seat_y + 1.0 * scale)
            ankle_f = (hip[0] + f * 41.0 * scale, gy - 5.0 * scale)
            knee_b = (hip[0] + f * 33.0 * scale, seat_y + 1.0 * scale)
            ankle_b = (hip[0] + f * 33.0 * scale, gy - 5.0 * scale)

        if pose == "read_book":
            ef, hf = solve_ik_2bone(sh, (sh[0] + f * 36.0 * scale, sh[1] + 10.0 * scale), uarm, farm, eb)
            ebj, hb = solve_ik_2bone(sh, (sh[0] + f * 31.0 * scale, sh[1] + 14.0 * scale), uarm, farm, eb)
        elif pose == "write_notebook":
            scrib = math.sin(t * 22.0) * 5.0 * scale
            ef, hf = solve_ik_2bone(sh, (sh[0] + f * 42.0 * scale + scrib, sh[1] + 22.0 * scale), uarm, farm, eb)
            ebj, hb = solve_ik_2bone(sh, (sh[0] + f * 32.0 * scale, sh[1] + 24.0 * scale), uarm, farm, eb)
        elif pose == "chips":
            chew = math.sin(t * 14.0) * 6.0 * scale
            ef, hf = solve_ik_2bone(sh, (hd[0] + f * 18.0 * scale, hd[1] + 8.0 * scale + chew), uarm, farm, eb)
            ebj, hb = solve_ik_2bone(sh, (hip[0] + f * 30.0 * scale, sh[1] + 26.0 * scale), uarm, farm, eb)
        elif pose == "gamepad":
            ef, hf = solve_ik_2bone(sh, (sh[0] + f * 36.0 * scale, sh[1] + 16.0 * scale), uarm, farm, eb)
            ebj, hb = solve_ik_2bone(sh, (sh[0] + f * 32.0 * scale, sh[1] + 18.0 * scale), uarm, farm, eb)
        else:  # couch_sink
            ef, hf = solve_ik_2bone(sh, (hip[0] - f * 24.0 * scale, sh[1] + 12.0 * scale), uarm, farm, eb)
            ebj, hb = solve_ik_2bone(sh, (hip[0] + f * 24.0 * scale, hip[1] - 4.0 * scale), uarm, farm, eb)

        return dict(hip=hip, shoulder=sh, neck=nk, head=hd, knee_f=knee_f, ankle_f=ankle_f, pitch_f=0.0,
                    knee_b=knee_b, ankle_b=ankle_b, pitch_b=0.0, elbow_f=ef, hand_f=hf, elbow_b=ebj, hand_b=hb)

    # ---- FLOOR-SLUMPED POSES (defeated right guy / mirror slump) ----
    if pose in ("right_slump_alone", "slump_stare"):
        hip = (x - f * 8.0 * scale, gy - 12.0 * scale)
        sh = (hip[0] + f * 16.0 * scale, hip[1] - 49.0 * scale)
        nk = (sh[0] + f * 7.0 * scale, sh[1] - 10.0 * scale)
        hd = (nk[0] + f * 11.0 * scale, nk[1] - 8.0 * scale)
        kf, af = solve_ik_2bone(hip, (x + f * 48.0 * scale, gy - 5.0 * scale), thigh, shin, kb)
        kbj, ab = solve_ik_2bone(hip, (x + f * 36.0 * scale, gy - 5.0 * scale), thigh, shin, kb)
        ef, hf = solve_ik_2bone(sh, (kf[0] + f * 4.0 * scale, kf[1] - 2.0 * scale), uarm, farm, eb)
        ebj, hb = solve_ik_2bone(sh, (hip[0] - f * 24.0 * scale, gy - 4.0 * scale), uarm, farm, eb)
        return dict(hip=hip, shoulder=sh, neck=nk, head=hd, knee_f=kf, ankle_f=af, pitch_f=0.0,
                    knee_b=kbj, ankle_b=ab, pitch_b=0.0, elbow_f=ef, hand_f=hf, elbow_b=ebj, hand_b=hb)

    # ---- STANDING ACTION POSES (all crisp, tall, relaxed legs!) ----
    if pose == "scroll_phone":
        hip, sh, nk, hd, kf, af, kbj, ab = _stand_base(lean=0.14, hip_h=86.0, head_drop=0.52, spread=9.0)
        ef, hf = solve_ik_2bone(sh, (sh[0] + f * 32.0 * scale, sh[1] + 15.0 * scale), uarm, farm, eb)
        ebj, hb = solve_ik_2bone(sh, (sh[0] + f * 26.0 * scale, sh[1] + 20.0 * scale), uarm, farm, eb)
        return dict(hip=hip, shoulder=sh, neck=nk, head=hd, knee_f=kf, ankle_f=af, pitch_f=0.0,
                    knee_b=kbj, ankle_b=ab, pitch_b=0.0, elbow_f=ef, hand_f=hf, elbow_b=ebj, hand_b=hb)

    if pose in ("drink_water", "drink_soda"):
        lean = -0.05 if pose == "drink_water" else 0.10
        hip, sh, nk, hd, kf, af, kbj, ab = _stand_base(lean=lean, hip_h=86.5, head_drop=-0.18 if pose == "drink_water" else 0.08, spread=10.0)
        ef, hf = solve_ik_2bone(sh, (hd[0] + f * 18.0 * scale, hd[1] + 6.0 * scale), uarm, farm, eb)
        ebj, hb = solve_ik_2bone(sh, (hip[0] - f * 14.0 * scale, hip[1] - 6.0 * scale), uarm, farm, eb)
        return dict(hip=hip, shoulder=sh, neck=nk, head=hd, knee_f=kf, ankle_f=af, pitch_f=0.0,
                    knee_b=kbj, ankle_b=ab, pitch_b=0.0, elbow_f=ef, hand_f=hf, elbow_b=ebj, hand_b=hb)

    if pose == "stretch":
        # Wide heroic Y-shaped overhead chest-opening stretch!
        hip, sh, nk, hd, kf, af, kbj, ab = _stand_base(lean=-0.08, hip_h=86.5, head_drop=-0.22, spread=18.0)
        ef, hf = solve_ik_2bone(sh, (sh[0] + f * 34.0 * scale, sh[1] - 46.0 * scale), uarm, farm, eb)
        ebj, hb = solve_ik_2bone(sh, (sh[0] - f * 34.0 * scale, sh[1] - 46.0 * scale), uarm, farm, eb)
        return dict(hip=hip, shoulder=sh, neck=nk, head=hd, knee_f=kf, ankle_f=af, pitch_f=0.0,
                    knee_b=kbj, ankle_b=ab, pitch_b=0.0, elbow_f=ef, hand_f=hf, elbow_b=ebj, hand_b=hb)

    if pose == "yawn":
        hip, sh, nk, hd, kf, af, kbj, ab = _stand_base(lean=-0.10, hip_h=85.5, head_drop=-0.30, spread=10.0)
        ef, hf = solve_ik_2bone(sh, (hd[0] + f * 16.0 * scale, hd[1] + 6.0 * scale), uarm, farm, eb)
        ebj, hb = solve_ik_2bone(sh, (sh[0] - f * 36.0 * scale, sh[1] - 18.0 * scale), uarm, farm, eb)
        return dict(hip=hip, shoulder=sh, neck=nk, head=hd, knee_f=kf, ankle_f=af, pitch_f=0.0,
                    knee_b=kbj, ankle_b=ab, pitch_b=0.0, elbow_f=ef, hand_f=hf, elbow_b=ebj, hand_b=hb)

    if pose == "party_laugh":
        bounce = abs(math.sin(phase)) * 10.0 * scale
        hip, sh, nk, hd, kf, af, kbj, ab = _stand_base(lean=-0.12, hip_h=85.5, head_drop=-0.26, spread=13.0, knee_soft=bounce * 0.45 / max(scale, 0.01))
        ef, hf = solve_ik_2bone(sh, (sh[0] + f * 52.0 * scale, sh[1] - 4.0 * scale), uarm, farm, eb)
        ebj, hb = solve_ik_2bone(sh, (hip[0] + f * 8.0 * scale, hip[1] - 12.0 * scale), uarm, farm, eb)
        return dict(hip=hip, shoulder=sh, neck=nk, head=hd, knee_f=kf, ankle_f=af, pitch_f=0.0,
                    knee_b=kbj, ankle_b=ab, pitch_b=0.0, elbow_f=ef, hand_f=hf, elbow_b=ebj, hand_b=hb)

    if pose == "mirror_check":
        hip, sh, nk, hd, kf, af, kbj, ab = _stand_base(lean=0.05, hip_h=86.0, head_drop=0.14 + fatigue * 0.30, spread=10.0)
        ef, hf = solve_ik_2bone(sh, (sh[0] + f * 18.0 * scale, sh[1] - 14.0 * scale), uarm, farm, eb)
        ebj, hb = solve_ik_2bone(sh, (hip[0] - f * 14.0 * scale, hip[1] - 6.0 * scale), uarm, farm, eb)
        return dict(hip=hip, shoulder=sh, neck=nk, head=hd, knee_f=kf, ankle_f=af, pitch_f=0.0,
                    knee_b=kbj, ankle_b=ab, pitch_b=0.0, elbow_f=ef, hand_f=hf, elbow_b=ebj, hand_b=hb)

    if pose == "quit_reach":
        rp = clamp(phase)
        hip, sh, nk, hd, kf, af, kbj, ab = _stand_base(lean=0.16 + rp * 0.14, hip_h=85.5, head_drop=0.30, spread=14.0)
        tx = sh[0] + f * lerp(26.0, 56.0, rp) * scale
        ty = sh[1] + lerp(16.0, 2.0, rp) * scale
        ef, hf = solve_ik_2bone(sh, (tx, ty), uarm, farm, eb)
        ebj, hb = solve_ik_2bone(sh, (hip[0] - f * 16.0 * scale, hip[1] + 2.0 * scale), uarm, farm, eb)
        return dict(hip=hip, shoulder=sh, neck=nk, head=hd, knee_f=kf, ankle_f=af, pitch_f=0.0,
                    knee_b=kbj, ankle_b=ab, pitch_b=0.0, elbow_f=ef, hand_f=hf, elbow_b=ebj, hand_b=hb)

    if pose == "crouch_sprint":
        hip = (x - f * 14.0 * scale, gy - 54.0 * scale)
        lean = 0.88
        sh = (hip[0] + f * math.sin(lean) * torso_len * 0.94, hip[1] - math.cos(lean) * torso_len * 0.94)
        nk = (sh[0] + f * 11.0 * scale, sh[1] - 5.0 * scale)
        hd = (nk[0] + f * 13.0 * scale, nk[1] - 7.0 * scale)
        kf, af = solve_ik_2bone(hip, (x + f * 16.0 * scale, gy - 5.0 * scale), thigh, shin, kb)
        kbj, ab = solve_ik_2bone(hip, (x - f * 32.0 * scale, gy - 5.0 * scale), thigh, shin, kb)
        ef, hf = solve_ik_2bone(sh, (sh[0] + f * 16.0 * scale, gy - 5.0 * scale), uarm, farm, eb)
        ebj, hb = solve_ik_2bone(sh, (sh[0] + f * 6.0 * scale, gy - 5.0 * scale), uarm, farm, eb)
        return dict(hip=hip, shoulder=sh, neck=nk, head=hd, knee_f=kf, ankle_f=af, pitch_f=0.25,
                    knee_b=kbj, ankle_b=ab, pitch_b=0.45, elbow_f=ef, hand_f=hf, elbow_b=ebj, hand_b=hb)

    if pose == "climb_wall":
        u = phase % (2.0 * math.pi)
        alt = math.sin(u)
        hip = (x - f * 24.0 * scale, gy - 70.0 * scale)
        sh = (x - f * 16.0 * scale, hip[1] - torso_len)
        nk = (sh[0] + f * 6.0 * scale, sh[1] - neck_len)
        hd = (nk[0] + f * 9.0 * scale, nk[1] - head_off * 0.85)
        kf, af = solve_ik_2bone(hip, (x + f * 8.0 * scale, gy - 16.0 * scale + alt * 22.0 * scale), thigh, shin, kb)
        kbj, ab = solve_ik_2bone(hip, (x + f * 6.0 * scale, gy - 16.0 * scale - alt * 22.0 * scale), thigh, shin, kb)
        ef, hf = solve_ik_2bone(sh, (x + f * 12.0 * scale, sh[1] - 32.0 * scale - alt * 26.0 * scale), uarm, farm, eb)
        ebj, hb = solve_ik_2bone(sh, (x + f * 10.0 * scale, sh[1] - 32.0 * scale + alt * 26.0 * scale), uarm, farm, eb)
        return dict(hip=hip, shoulder=sh, neck=nk, head=hd, knee_f=kf, ankle_f=af, pitch_f=0.35,
                    knee_b=kbj, ankle_b=ab, pitch_b=0.35, elbow_f=ef, hand_f=hf, elbow_b=ebj, hand_b=hb)

    if pose == "slide_down":
        hip = (x, gy - 54.0 * scale)
        sh = (hip[0] - f * 22.0 * scale, hip[1] - 46.0 * scale)
        nk = (sh[0] + f * 4.0 * scale, sh[1] - neck_len)
        hd = (nk[0] + f * 10.0 * scale, nk[1] - head_off * 0.85)
        kf, af = solve_ik_2bone(hip, (x + f * 44.0 * scale, gy - 12.0 * scale), thigh, shin, kb)
        kbj, ab = solve_ik_2bone(hip, (x + f * 30.0 * scale, gy - 6.0 * scale), thigh, shin, kb)
        ef, hf = solve_ik_2bone(sh, (sh[0] - f * 28.0 * scale, sh[1] - 24.0 * scale), uarm, farm, eb)
        ebj, hb = solve_ik_2bone(sh, (sh[0] + f * 30.0 * scale, sh[1] + 10.0 * scale), uarm, farm, eb)
        return dict(hip=hip, shoulder=sh, neck=nk, head=hd, knee_f=kf, ankle_f=af, pitch_f=-0.2,
                    knee_b=kbj, ankle_b=ab, pitch_b=-0.1, elbow_f=ef, hand_f=hf, elbow_b=ebj, hand_b=hb)

    if pose == "offer_card":
        hip, sh, nk, hd, kf, af, kbj, ab = _stand_base(lean=0.14, hip_h=86.0, head_drop=0.16, spread=13.0)
        ef, hf = solve_ik_2bone(sh, (sh[0] + f * 52.0 * scale, sh[1] + 14.0 * scale), uarm, farm, eb)
        ebj, hb = solve_ik_2bone(sh, (hip[0] - f * 14.0 * scale, hip[1] - 6.0 * scale), uarm, farm, eb)
        return dict(hip=hip, shoulder=sh, neck=nk, head=hd, knee_f=kf, ankle_f=af, pitch_f=0.0,
                    knee_b=kbj, ankle_b=ab, pitch_b=0.0, elbow_f=ef, hand_f=hf, elbow_b=ebj, hand_b=hb)

    if pose == "take_card":
        hip = (x, gy - 26.0 * scale)
        sh = (hip[0] + f * 14.0 * scale, hip[1] - 48.0 * scale)
        nk = (sh[0] + f * 8.0 * scale, sh[1] - neck_len * 0.85)
        hd = (nk[0] + f * 10.0 * scale, nk[1] - head_off * 0.8)
        kf, af = solve_ik_2bone(hip, (x + f * 44.0 * scale, gy - 5.0 * scale), thigh, shin, kb)
        kbj, ab = solve_ik_2bone(hip, (x + f * 30.0 * scale, gy - 5.0 * scale), thigh, shin, kb)
        ef, hf = solve_ik_2bone(sh, (sh[0] + f * 48.0 * scale, sh[1] - 6.0 * scale), uarm, farm, eb)
        ebj, hb = solve_ik_2bone(sh, (hip[0] - f * 16.0 * scale, gy - 4.0 * scale), uarm, farm, eb)
        return dict(hip=hip, shoulder=sh, neck=nk, head=hd, knee_f=kf, ankle_f=af, pitch_f=0.0,
                    knee_b=kbj, ankle_b=ab, pitch_b=0.0, elbow_f=ef, hand_f=hf, elbow_b=ebj, hand_b=hb)

    # ---- FLUID ATHLETIC RUN / JOG / SPRINT ----
    if pose in ("jog", "sprint_slope"):
        is_sprint = (pose == "sprint_slope")
        stride_half = (54.0 if is_sprint else 42.0) * scale
        lift_h = (42.0 if is_sprint else 28.0) * scale
        # Double-frequency hip bounce: lowest at mid-stance absorption
        bob = -abs(math.sin(phase)) * (9.5 if is_sprint else 6.5) * scale + 3.0 * scale
        hip = (x, gy - (75.5 if is_sprint else 79.0) * scale + bob)
        lean = 0.40 if is_sprint else 0.20
        sh = (hip[0] + f * math.sin(lean) * torso_len, hip[1] - math.cos(lean) * torso_len)
        nk = (sh[0] + f * math.sin(lean * 0.72) * neck_len, sh[1] - math.cos(lean * 0.72) * neck_len)
        hd = (nk[0] + f * math.sin(lean * 0.65) * head_off, nk[1] - math.cos(lean * 0.65) * head_off)

        def _rf(ph: float):
            u = ph % (2.0 * math.pi)
            if u < math.pi:
                p = u / math.pi
                return (hip[0] + f * lerp(stride_half, -stride_half, p), gy - 5.5 * scale), lerp(-0.22, 0.42, p)
            p = (u - math.pi) / math.pi
            s = 0.5 * (1.0 - math.cos(math.pi * p))
            arch = math.sin(math.pi * (p ** 0.85))
            return (hip[0] + f * lerp(-stride_half, stride_half, s), gy - 5.5 * scale - lift_h * arch), lerp(0.55, -0.22, p)

        tf, pf = _rf(phase)
        tb, pb = _rf(phase + math.pi)
        kf, af = solve_ik_2bone(hip, tf, thigh, shin, kb)
        kbj, ab = solve_ik_2bone(hip, tb, thigh, shin, kb)

        def _arm(ph_off: float):
            swing = -math.cos(phase + ph_off)
            u_ang = swing * (0.76 if is_sprint else 0.58) + 0.08
            el = (sh[0] + f * math.sin(u_ang) * uarm, sh[1] + math.cos(u_ang) * uarm)
            bend = 1.48 if is_sprint else 1.28
            f_ang = u_ang + bend
            ha = (el[0] + f * math.sin(f_ang) * farm, el[1] + math.cos(f_ang) * farm)
            return el, ha

        ef, hf = _arm(0.0)
        ebj, hb = _arm(math.pi)
        return dict(hip=hip, shoulder=sh, neck=nk, head=hd, knee_f=kf, ankle_f=af, pitch_f=pf,
                    knee_b=kbj, ankle_b=ab, pitch_b=pb, elbow_f=ef, hand_f=hf, elbow_b=ebj, hand_b=hb)

    # ---- DEFAULT STAND (tall, confident, natural athletic posture!) ----
    hip, sh, nk, hd, kf, af, kbj, ab = _stand_base(lean=0.03, hip_h=86.5, spread=10.5)
    sway = math.sin(t * 2.4) * 2.0 * scale
    # Relaxed hanging arms with natural slight elbow bend
    ef, hf = solve_ik_2bone(sh, (hip[0] + f * 15.0 * scale, hip[1] + 2.0 * scale + sway), uarm, farm, eb)
    ebj, hb = solve_ik_2bone(sh, (hip[0] - f * 13.0 * scale, hip[1] + 3.0 * scale + sway), uarm, farm, eb)
    return dict(hip=hip, shoulder=sh, neck=nk, head=hd, knee_f=kf, ankle_f=af, pitch_f=0.0,
                knee_b=kbj, ankle_b=ab, pitch_b=0.0, elbow_f=ef, hand_f=hf, elbow_b=ebj, hand_b=hb)


def draw_stickman(
    canvas: Image.Image,
    pose: str,
    x: float,
    gy: float,
    scale: float,
    t: float,
    phase: float = 0.0,
    facing: float = 1.0,
    style: str = "hero",
    grey_fade: float = 0.0,
    gold_glow: float = 0.0,
    red_glow: float = 0.0,
    blue_face: float = 0.0,
    fatigue: float = 0.0,
    alpha: float = 1.0,
    reflection: bool = True,
) -> dict:
    """Render distinct, anatomically clean stickman with aura & glossy floor reflection."""
    joints = compute_pose(pose, x, gy, scale, t, phase=phase, facing=facing, fatigue=fatigue)
    if alpha <= 0.01:
        return joints

    body_rgb, back_rgb = _get_style_colors(style, grey_fade)
    a_int = int(clamp(alpha * (1.0 - 0.25 * grey_fade)) * 255)
    body_col = (*body_rgb, a_int)
    back_col = (*back_rgb, a_int)

    rim_col = None
    if gold_glow > 0.05:
        rim_col = (*lerp_rgb(body_rgb, GOLD_BRIGHT, clamp(gold_glow)), int(a_int * 0.9))
    elif red_glow > 0.05:
        rim_col = (*lerp_rgb(body_rgb, RED_CORE, clamp(red_glow) * 0.85), int(a_int * 0.8))
    elif blue_face > 0.05:
        rim_col = (*lerp_rgb(body_rgb, PHONE_BLUE, clamp(blue_face)), int(a_int * 0.88))
    elif grey_fade < 0.5:
        rim_col = (*AQUA, int(a_int * 0.42)) if style == "hero" else (210, 225, 240, int(a_int * 0.35))

    pad = int(130 * scale)
    bx0 = max(0, int(x - pad))
    by0 = max(0, int(gy - 255 * scale))
    bx1 = min(canvas.width, int(x + pad))
    by1 = min(canvas.height, int(gy + 125 * scale))
    lw, lh = bx1 - bx0, by1 - by0

    if lw > 12 and lh > 12 and (gold_glow > 0.03 or red_glow > 0.03 or reflection):
        hw, hh = max(8, lw // 3), max(8, lh // 3)
        sx_f = hw / lw
        sy_f = hh / lh
        sh_j = {k: (((v[0] - bx0) * sx_f, (v[1] - by0) * sy_f) if isinstance(v, tuple) else v) for k, v in joints.items()}
        sc_s = scale * sx_f

        if gold_glow > 0.03 or red_glow > 0.03:
            g_sm = Image.new("RGBA", (hw, hh), (0, 0, 0, 0))
            gd = ImageDraw.Draw(g_sm)
            if gold_glow > 0.03:
                ga = int(clamp(gold_glow * alpha) * 200)
                _draw_skeleton(gd, sh_j, sc_s * 1.26, (*GOLD, ga), (*GOLD_BRIGHT, ga), facing=facing, style=style, draw_acc=False)
            if red_glow > 0.03:
                ga = int(clamp(red_glow * alpha) * 195)
                _draw_skeleton(gd, sh_j, sc_s * 1.22, (*RED_GLOW, ga), (*RED_GLOW, ga), facing=facing, style=style, draw_acc=False)
            g_sm = g_sm.filter(ImageFilter.GaussianBlur(radius=max(2.0, 5.2 * sc_s)))
            g_big = g_sm.resize((lw, lh), Image.Resampling.BILINEAR)
            canvas.paste(g_big, (bx0, by0), g_big)

        if reflection:
            refl_rgb = body_rgb
            if gold_glow > 0.2:
                refl_rgb = lerp_rgb(body_rgb, GOLD, 0.50)
            elif red_glow > 0.2:
                refl_rgb = lerp_rgb(body_rgb, RED_GLOW, 0.45)
            ra = int(clamp(alpha * (0.16 if grey_fade < 0.5 else 0.07)) * 255)
            gy_loc = (gy - by0) * sy_f
            rj = {k: ((v[0], gy_loc + (gy_loc - v[1]) * 0.42) if isinstance(v, tuple) else -v) for k, v in sh_j.items()}
            r_sm = Image.new("RGBA", (hw, hh), (0, 0, 0, 0))
            rd = ImageDraw.Draw(r_sm)
            _draw_skeleton(rd, rj, sc_s, (*refl_rgb, ra), (*refl_rgb, ra), facing=facing, style=style, draw_acc=False)
            r_sm = r_sm.filter(ImageFilter.GaussianBlur(radius=max(1.2, 2.1 * sc_s)))
            r_big = r_sm.resize((lw, lh), Image.Resampling.BILINEAR)
            crop_y = int(clamp(gy - by0, 0, lh - 1))
            if crop_y < lh - 2:
                r_sl = r_big.crop((0, crop_y, lw, lh))
                canvas.paste(r_sl, (bx0, by0 + crop_y), r_sl)

    d = ImageDraw.Draw(canvas, "RGBA")
    sh_rx = (78.0 if pose in ("pushup", "pushup_rain") else (62.0 if pose in ("snooze_roll", "sleep_early", "phone_3am") else 32.0)) * scale
    sh_ry = 6.2 * scale
    d.ellipse((x - sh_rx, gy - sh_ry, x + sh_rx, gy + sh_ry), fill=(0, 0, 0, int(145 * alpha)))

    _draw_skeleton(d, joints, scale, body_col, back_col, rim_color=rim_col, facing=facing, style=style, t=t, gold_glow=gold_glow, draw_acc=True)
    return joints
