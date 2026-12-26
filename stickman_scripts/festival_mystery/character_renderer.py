"""Distinct 11-character dark-mystery stickman cast with proper anatomy & 2-bone IK.

Every character is immediately identifiable by color + hairstyle/hat + height + accessory:
  enoch    : Ivory white + spiky swept hair + cyan-teal hooded scarf (hero)
  carter   : Rich gold-ivory + tall top hat + glowing monocle + bow tie (rich villain)
  liam     : Cool emerald-grey + slicked-back hair + dark collar smirk tie (marker villain)
  ben      : Sky-blue (kid 0.76x) + round cap (missing boy)
  mother   : Warm rose-mauve + long hair bob + shawl
  elder    : Dusty warm grey + white beard + wooden cane
  sofia    : Soft violet + high ponytail + DSLR camera
  thompson : Weathered silver-blue + flat cap + grey beard + bowed old-man posture + cane
  brother  : Bright amber-gold (kid 0.76x) + curly kid hair + Best Dancer ribbon
  kid_g    : Mint-green (kid 0.74x) + pigtails
  kid_p    : Soft peach (kid 0.74x) + messy tuft
  police   : Crisp navy-blue + peaked officer cap + silver badge
"""

import math
from typing import Optional, Tuple

from PIL import Image, ImageDraw, ImageFilter

from core_math import Vec2, clamp, lerp, lerp_rgb, solve_ik_2bone

# Character body colors
STYLES = {
    "enoch":    ((245, 248, 252), 1.00),
    "carter":   ((218, 186, 112), 1.06),
    "liam":     ((142, 168, 156), 1.01),
    "ben":      ((124, 200, 248), 0.76),
    "mother":   ((218, 156, 168), 0.96),
    "elder":    ((162, 152, 140), 0.98),
    "sofia":    ((202, 162, 232), 0.94),
    "thompson": ((168, 180, 198), 0.95),
    "brother":  ((255, 210, 102), 0.76),
    "kid_g":    ((136, 224, 188), 0.73),
    "kid_p":    ((244, 178, 148), 0.74),
    "police":   ((108, 148, 226), 1.03),
    "villager": ((120, 128, 146), 0.96),
}

TEAL = (45, 212, 191)
AQUA = (94, 234, 212)
GOLD = (245, 186, 66)
GOLD_BRIGHT = (255, 226, 138)
RED = (230, 57, 70)
WHITE = (245, 248, 252)


def _tapered(draw: ImageDraw.ImageDraw, p0: Vec2, p1: Vec2, r0: float, r1: float, col: Tuple[int, int, int, int]) -> None:
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    d = math.hypot(dx, dy)
    if d < 1e-4:
        draw.ellipse((p0[0] - r0, p0[1] - r0, p0[0] + r0, p0[1] + r0), fill=col)
        return
    nx, ny = -dy / d, dx / d
    draw.polygon([
        (p0[0] + nx * r0, p0[1] + ny * r0),
        (p1[0] + nx * r1, p1[1] + ny * r1),
        (p1[0] - nx * r1, p1[1] - ny * r1),
        (p0[0] - nx * r0, p0[1] - ny * r0),
    ], fill=col)
    draw.ellipse((p0[0] - r0, p0[1] - r0, p0[0] + r0, p0[1] + r0), fill=col)
    draw.ellipse((p1[0] - r1, p1[1] - r1, p1[0] + r1, p1[1] + r1), fill=col)


def _shoe(draw: ImageDraw.ImageDraw, ankle: Vec2, angle: float, s: float, col: Tuple[int, int, int, int], f: float) -> None:
    ca, sa = math.cos(angle) * f, math.sin(angle)
    _tapered(draw, (ankle[0] - ca * 4.5 * s, ankle[1] - sa * 4.5 * s + 2.5 * s),
             (ankle[0] + ca * 15 * s, ankle[1] + sa * 15 * s + 2.5 * s), 4.4 * s, 3.1 * s, col)


def _draw_accessories(draw: ImageDraw.ImageDraw, j: dict, s: float, style: str, f: float, t: float, col: Tuple[int, int, int, int], a: int) -> None:
    hx, hy = j["head"]
    nx, ny = j["neck"]
    shx, shy = j["shoulder"]
    r = 19.5 * s

    if style == "enoch":
        # Spiky swept hair + signature cyan-teal hooded scarf tails!
        draw.polygon([
            (hx - f * r * 0.80, hy - r * 0.35), (hx - f * r * 1.15, hy - r * 0.95),
            (hx - f * r * 0.45, hy - r * 0.95), (hx - f * r * 0.62, hy - r * 1.48),
            (hx + f * r * 0.12, hy - r * 1.05), (hx + f * r * 0.45, hy - r * 1.40),
            (hx + f * r * 0.68, hy - r * 0.55),
        ], fill=col)
        sc = (*TEAL, a)
        draw.rounded_rectangle((nx - 14 * s, ny - 2 * s, nx + 14 * s, ny + 12 * s), radius=5 * s, fill=sc)
        w = math.sin(t * 7.5) * 5.0 * s
        draw.line([(nx - f * 9 * s, ny + 5 * s), (nx - f * 24 * s, ny + 22 * s + w), (nx - f * 36 * s, ny + 34 * s - w * 0.6)], fill=sc, width=max(3, int(6 * s)), joint="curve")

    elif style == "carter":
        # Tall gold-banded top hat + glowing golden monocle + dark bow tie!
        draw.line([(hx - r * 1.35, hy - r * 0.55), (hx + r * 1.35, hy - r * 0.55)], fill=(26, 20, 32, a), width=max(4, int(6 * s)))
        draw.rectangle((hx - r * 0.88, hy - r * 2.05, hx + r * 0.88, hy - r * 0.55), fill=(26, 20, 32, a), outline=(*GOLD, a), width=max(2, int(2.5 * s)))
        draw.rectangle((hx - r * 0.88, hy - r * 0.92, hx + r * 0.88, hy - r * 0.62), fill=(*GOLD, a))
        # Monocle glint on front eye side (facing-safe!)
        mx0, mx1 = sorted((hx + f * r * 0.12, hx + f * r * 0.72))
        draw.ellipse((mx0, hy - r * 0.25, mx1, hy + r * 0.35), outline=(*GOLD_BRIGHT, a), width=max(2, int(3 * s)))
        # Bow tie
        draw.polygon([(shx - 10 * s, ny + 4 * s), (shx + 10 * s, ny + 12 * s), (shx + 10 * s, ny + 4 * s), (shx - 10 * s, ny + 12 * s)], fill=(*RED, a))

    elif style == "liam":
        # Slicked-back sharp villain hair + sinister narrow collar tie
        draw.polygon([
            (hx - f * r * 1.12, hy - r * 0.45), (hx - f * r * 0.85, hy - r * 1.15),
            (hx + f * r * 0.15, hy - r * 1.25), (hx + f * r * 0.95, hy - r * 0.85),
            (hx + f * r * 0.95, hy - r * 0.35), (hx + f * r * 0.35, hy - r * 0.65),
        ], fill=(32, 46, 42, a))
        draw.polygon([(shx - 4 * s, ny + 2 * s), (shx + 4 * s, ny + 2 * s), (shx + f * 6 * s, shy + 28 * s), (shx, shy + 36 * s), (shx - f * 3 * s, shy + 26 * s)], fill=(*RED, int(a * 0.9)))

    elif style == "ben":
        # Little rounded sky-blue cap
        draw.pieslice((hx - r * 1.05, hy - r * 1.15, hx + r * 1.05, hy + r * 0.65), 180, 360, fill=(38, 128, 212, a))
        draw.line([(hx - f * r * 0.3, hy - r * 0.25), (hx + f * r * 1.38, hy - r * 0.18)], fill=(*WHITE, a), width=max(3, int(5 * s)))

    elif style == "mother":
        # Long soft curved bob hair + shawl triangle
        draw.pieslice((hx - r * 1.18, hy - r * 1.18, hx + r * 1.18, hy + r * 0.72), 180, 360, fill=(138, 72, 86, a))
        draw.rounded_rectangle((hx - f * r * 1.15 - 6 * s, hy - r * 0.25, hx - f * r * 0.55 + 6 * s, hy + r * 1.15), radius=6 * s, fill=(138, 72, 86, a))
        draw.polygon([(shx - 16 * s, shy - 2 * s), (shx + 16 * s, shy - 2 * s), (shx, shy + 22 * s)], fill=(186, 98, 112, int(a * 0.9)))

    elif style == "elder":
        # Long white elder beard + eyebrows
        draw.polygon([(hx - 11 * s, hy + 6 * s), (hx + 11 * s, hy + 6 * s), (hx + f * 4 * s, hy + 34 * s), (hx - f * 4 * s, hy + 28 * s)], fill=(230, 228, 222, a))
        draw.pieslice((hx - r * 1.02, hy - r * 1.12, hx + r * 1.02, hy + r * 0.45), 180, 360, fill=(215, 210, 202, a))

    elif style == "sofia":
        # High bouncy ponytail
        draw.pieslice((hx - r * 1.08, hy - r * 1.12, hx + r * 1.08, hy + r * 0.55), 180, 360, fill=(108, 66, 148, a))
        px = hx - f * r * 0.95
        draw.polygon([(px, hy - r * 0.75), (px - f * 18 * s, hy - r * 0.35), (px - f * 24 * s, hy + r * 0.85), (px - f * 8 * s, hy + r * 0.45)], fill=(108, 66, 148, a))

    elif style == "thompson":
        # Flat weathered cap + short silver beard
        draw.polygon([(hx - r * 1.12, hy - r * 0.35), (hx - r * 0.95, hy - r * 1.05), (hx + f * r * 1.15, hy - r * 0.92), (hx + f * r * 1.38, hy - r * 0.30)], fill=(66, 82, 102, a))
        draw.polygon([(hx - 9 * s, hy + 8 * s), (hx + 9 * s, hy + 8 * s), (hx + f * 3 * s, hy + 24 * s)], fill=(210, 218, 228, a))

    elif style == "brother":
        # Curly joyful golden-brown tuft + Best Dancer chest ribbon star!
        for ox, oy, cr in [(-0.52, -0.78, 0.52), (0.0, -1.04, 0.58), (0.52, -0.78, 0.50)]:
            draw.ellipse((hx + f * ox * r - cr * r, hy + oy * r - cr * r, hx + f * ox * r + cr * r, hy + oy * r + cr * r), fill=(116, 72, 34, a))
        draw.ellipse((shx - 6 * s, shy + 10 * s, shx + 6 * s, shy + 22 * s), fill=(*GOLD_BRIGHT, a), outline=(*RED, a), width=2)

    elif style == "kid_g":
        cx_l, cx_r = hx - r * 1.00, hx + r * 1.00
        pr = r * 0.36
        draw.ellipse((cx_l - pr, hy - r * 0.45, cx_l + pr, hy - r * 0.45 + pr * 2), fill=(72, 138, 112, a))
        draw.ellipse((cx_r - pr, hy - r * 0.45, cx_r + pr, hy - r * 0.45 + pr * 2), fill=(72, 138, 112, a))

    elif style == "police":
        # Crisp navy peaked police cap with gold badge!
        draw.polygon([(hx - r * 1.12, hy - r * 0.42), (hx - r * 1.0, hy - r * 1.25), (hx + r * 1.0, hy - r * 1.25), (hx + r * 1.12, hy - r * 0.42)], fill=(28, 48, 96, a))
        draw.line([(hx - r * 0.85, hy - r * 0.42), (hx + f * r * 1.48, hy - r * 0.32)], fill=(18, 28, 56, a), width=max(4, int(6 * s)))
        draw.ellipse((hx + f * 3 * s - 4 * s, hy - r * 0.98 - 4 * s, hx + f * 3 * s + 4 * s, hy - r * 0.98 + 4 * s), fill=(*GOLD_BRIGHT, a))
        draw.ellipse((shx + f * 6 * s - 4 * s, shy + 10 * s - 4 * s, shx + f * 6 * s + 4 * s, shy + 10 * s + 4 * s), fill=(*GOLD_BRIGHT, a))


def _draw_skel(draw, j, s, bcol, kcol, f, style, t, draw_acc=True, rim=None):
    hip, sh, nk, hd = j["hip"], j["shoulder"], j["neck"], j["head"]
    _tapered(draw, hip, j["knee_b"], 8.2 * s, 6.0 * s, kcol)
    _tapered(draw, j["knee_b"], j["ankle_b"], 6.0 * s, 4.1 * s, kcol)
    _shoe(draw, j["ankle_b"], j.get("pitch_b", 0.0), s, kcol, f)
    _tapered(draw, sh, j["elbow_b"], 5.9 * s, 4.5 * s, kcol)
    _tapered(draw, j["elbow_b"], j["hand_b"], 4.5 * s, 3.5 * s, kcol)

    dx, dy = sh[0] - hip[0], sh[1] - hip[1]
    d = max(1e-4, math.hypot(dx, dy))
    nx, ny = -dy / d, dx / d
    shw, waw, hpw = 13.0 * s, 7.8 * s, 8.8 * s
    wa = (lerp(hip[0], sh[0], 0.36), lerp(hip[1], sh[1], 0.36))
    draw.polygon([
        (sh[0] + nx * shw, sh[1] + ny * shw), (wa[0] + nx * waw, wa[1] + ny * waw),
        (hip[0] + nx * hpw, hip[1] + ny * hpw), (hip[0] - nx * hpw, hip[1] - ny * hpw),
        (wa[0] - nx * waw, wa[1] - ny * waw), (sh[0] - nx * shw, sh[1] - ny * shw),
    ], fill=bcol)
    draw.ellipse((sh[0] - shw, sh[1] - shw * 0.72, sh[0] + shw, sh[1] + shw * 0.72), fill=bcol)
    draw.ellipse((hip[0] - hpw, hip[1] - hpw * 0.72, hip[0] + hpw, hip[1] + hpw * 0.72), fill=bcol)
    if rim:
        draw.line([(sh[0] + nx * shw * 0.85 * f, sh[1] + ny * shw * 0.85 * f),
                   (hip[0] + nx * hpw * 0.85 * f, hip[1] + ny * hpw * 0.85 * f)], fill=rim, width=max(2, int(2.5 * s)))

    _tapered(draw, sh, nk, 5.6 * s, 4.6 * s, bcol)
    draw.ellipse((hd[0] - 19.5 * s, hd[1] - 19.5 * s, hd[0] + 19.5 * s, hd[1] + 19.5 * s), fill=bcol)

    _tapered(draw, hip, j["knee_f"], 8.2 * s, 6.0 * s, bcol)
    _tapered(draw, j["knee_f"], j["ankle_f"], 6.0 * s, 4.1 * s, bcol)
    _shoe(draw, j["ankle_f"], j.get("pitch_f", 0.0), s, bcol, f)
    _tapered(draw, sh, j["elbow_f"], 5.9 * s, 4.5 * s, bcol)
    _tapered(draw, j["elbow_f"], j["hand_f"], 4.5 * s, 3.5 * s, bcol)

    if draw_acc:
        _draw_accessories(draw, j, s, style, f, t, bcol, bcol[3])


def compute_pose(pose: str, x: float, gy: float, s: float, t: float, phase: float = 0.0, f: float = 1.0) -> dict:
    thigh, shin = 43.0 * s, 41.0 * s
    uarm, farm = 32.0 * s, 28.0 * s
    tlen, nlen, hoff = 56.0 * s, 13.0 * s, 17.5 * s
    kb, eb = -1.0 * f, 1.0 * f

    def _stand(lean=0.03, hip_h=86.5, hdrop=0.0, spread=10.5):
        br = math.sin(t * 2.4) * 1.4 * s
        hip = (x, gy - hip_h * s + br * 0.35)
        sh = (hip[0] + f * math.sin(lean) * tlen, hip[1] - math.cos(lean) * tlen + br * 0.45)
        nk = (sh[0] + f * math.sin(lean * 0.65) * nlen, sh[1] - math.cos(lean * 0.65) * nlen)
        hd = (nk[0] + f * (2.0 + hdrop * 10.0) * s, nk[1] - hoff + hdrop * 8.0 * s)
        kf, af = solve_ik_2bone(hip, (x + f * spread * s, gy - 5 * s), thigh, shin, kb)
        kbj, ab = solve_ik_2bone(hip, (x - f * spread * s, gy - 5 * s), thigh, shin, kb)
        return hip, sh, nk, hd, kf, af, kbj, ab

    if pose == "dance":
        b = abs(math.sin(phase)) * 12.0 * s
        sw = math.sin(phase * 0.5) * 10.0 * s
        hip, sh, nk, hd, kf, af, kbj, ab = _stand(lean=0.05 * math.sin(phase), hip_h=85.5 - b * 0.35 / max(s, 0.01), spread=15.0)
        ef, hf = solve_ik_2bone(sh, (sh[0] + f * 30 * s, sh[1] - 32 * s + sw), uarm, farm, eb)
        ebj, hb = solve_ik_2bone(sh, (sh[0] - f * 28 * s, sh[1] - 28 * s - sw), uarm, farm, eb)
        return dict(hip=hip, shoulder=sh, neck=nk, head=hd, knee_f=kf, ankle_f=af, pitch_f=0.0,
                    knee_b=kbj, ankle_b=ab, pitch_b=0.0, elbow_f=ef, hand_f=hf, elbow_b=ebj, hand_b=hb)

    if pose == "kneel_cry":
        hip = (x - f * 12 * s, gy - 26 * s)
        sob = math.sin(t * 7.5) * 3.0 * s
        sh = (hip[0] + f * 20 * s, hip[1] - 48 * s + sob)
        nk = (sh[0] + f * 8 * s, sh[1] - 6 * s)
        hd = (nk[0] + f * 10 * s, nk[1] + 2 * s)
        kf = (x + f * 22 * s, gy - 5 * s)
        af = (x - f * 22 * s, gy - 5 * s)
        ef, hf = solve_ik_2bone(sh, (hd[0] + f * 4 * s, hd[1] + 2 * s), uarm, farm, eb)
        ebj, hb = solve_ik_2bone(sh, (hd[0] - f * 2 * s, hd[1] + 5 * s), uarm, farm, eb)
        return dict(hip=hip, shoulder=sh, neck=nk, head=hd, knee_f=kf, ankle_f=af, pitch_f=0.5,
                    knee_b=(kf[0] - f * 6 * s, kf[1]), ankle_b=(af[0] - f * 6 * s, af[1]), pitch_b=0.5, elbow_f=ef, hand_f=hf, elbow_b=ebj, hand_b=hb)

    if pose in ("hold_flashlight", "hold_phone", "hold_camera"):
        hip, sh, nk, hd, kf, af, kbj, ab = _stand(lean=0.06, hip_h=86.5, spread=12.0)
        ef, hf = solve_ik_2bone(sh, (sh[0] + f * 44 * s, sh[1] + 4 * s), uarm, farm, eb)
        ebj, hb = solve_ik_2bone(sh, (hip[0] - f * 14 * s, hip[1] + 2 * s), uarm, farm, eb)
        return dict(hip=hip, shoulder=sh, neck=nk, head=hd, knee_f=kf, ankle_f=af, pitch_f=0.0,
                    knee_b=kbj, ankle_b=ab, pitch_b=0.0, elbow_f=ef, hand_f=hf, elbow_b=ebj, hand_b=hb)

    if pose == "give_gift":
        hip, sh, nk, hd, kf, af, kbj, ab = _stand(lean=0.08, hip_h=86.5, spread=12.0)
        ef, hf = solve_ik_2bone(sh, (sh[0] + f * 42 * s, sh[1] + 18 * s), uarm, farm, eb)
        ebj, hb = solve_ik_2bone(sh, (sh[0] + f * 36 * s, sh[1] + 22 * s), uarm, farm, eb)
        return dict(hip=hip, shoulder=sh, neck=nk, head=hd, knee_f=kf, ankle_f=af, pitch_f=0.0,
                    knee_b=kbj, ankle_b=ab, pitch_b=0.0, elbow_f=ef, hand_f=hf, elbow_b=ebj, hand_b=hb)

    if pose == "point_stern":
        hip, sh, nk, hd, kf, af, kbj, ab = _stand(lean=0.07, hip_h=86.0, spread=12.0)
        ef, hf = solve_ik_2bone(sh, (sh[0] + f * 52 * s, sh[1] - 2 * s), uarm, farm, eb)
        ebj, hb = solve_ik_2bone(sh, (hip[0] - f * 14 * s, hip[1] - 2 * s), uarm, farm, eb)
        return dict(hip=hip, shoulder=sh, neck=nk, head=hd, knee_f=kf, ankle_f=af, pitch_f=0.0,
                    knee_b=kbj, ankle_b=ab, pitch_b=0.0, elbow_f=ef, hand_f=hf, elbow_b=ebj, hand_b=hb)

    if pose == "cane_stand":
        hip, sh, nk, hd, kf, af, kbj, ab = _stand(lean=0.22, hip_h=83.0, hdrop=0.22, spread=11.0)
        ef, hf = solve_ik_2bone(sh, (sh[0] + f * 34 * s, sh[1] + 32 * s), uarm, farm, eb)
        ebj, hb = solve_ik_2bone(sh, (hip[0] - f * 12 * s, hip[1] + 4 * s), uarm, farm, eb)
        return dict(hip=hip, shoulder=sh, neck=nk, head=hd, knee_f=kf, ankle_f=af, pitch_f=0.0,
                    knee_b=kbj, ankle_b=ab, pitch_b=0.0, elbow_f=ef, hand_f=hf, elbow_b=ebj, hand_b=hb)

    if pose == "grab_kid":
        hip, sh, nk, hd, kf, af, kbj, ab = _stand(lean=0.26, hip_h=84.0, spread=16.0)
        ef, hf = solve_ik_2bone(sh, (sh[0] + f * 50 * s, sh[1] + 22 * s), uarm, farm, eb)
        ebj, hb = solve_ik_2bone(sh, (sh[0] + f * 38 * s, sh[1] + 28 * s), uarm, farm, eb)
        return dict(hip=hip, shoulder=sh, neck=nk, head=hd, knee_f=kf, ankle_f=af, pitch_f=0.0,
                    knee_b=kbj, ankle_b=ab, pitch_b=0.0, elbow_f=ef, hand_f=hf, elbow_b=ebj, hand_b=hb)

    if pose == "cuffed":
        hip, sh, nk, hd, kf, af, kbj, ab = _stand(lean=0.14, hip_h=85.5, hdrop=0.38, spread=10.0)
        ef, hf = solve_ik_2bone(sh, (hip[0] - f * 16 * s, hip[1] - 4 * s), uarm, farm, eb)
        ebj, hb = solve_ik_2bone(sh, (hip[0] - f * 14 * s, hip[1] - 2 * s), uarm, farm, eb)
        return dict(hip=hip, shoulder=sh, neck=nk, head=hd, knee_f=kf, ankle_f=af, pitch_f=0.0,
                    knee_b=kbj, ankle_b=ab, pitch_b=0.0, elbow_f=ef, hand_f=hf, elbow_b=ebj, hand_b=hb)

    if pose in ("walk", "run"):
        is_run = (pose == "run")
        shalf = (48.0 if is_run else 30.0) * s
        lh = (36.0 if is_run else 16.0) * s
        bob = -abs(math.sin(phase)) * (8.5 if is_run else 4.0) * s + 2.5 * s
        hip = (x, gy - (76.0 if is_run else 82.0) * s + bob)
        lean = 0.34 if is_run else 0.08
        sh = (hip[0] + f * math.sin(lean) * tlen, hip[1] - math.cos(lean) * tlen)
        nk = (sh[0] + f * math.sin(lean * 0.7) * nlen, sh[1] - math.cos(lean * 0.7) * nlen)
        hd = (nk[0] + f * math.sin(lean * 0.6) * hoff, nk[1] - math.cos(lean * 0.6) * hoff)

        def _ft(ph):
            u = ph % (2.0 * math.pi)
            if u < math.pi:
                p = u / math.pi
                return (hip[0] + f * lerp(shalf, -shalf, p), gy - 5.5 * s), lerp(-0.2, 0.38, p)
            p = (u - math.pi) / math.pi
            return (hip[0] + f * lerp(-shalf, shalf, 0.5 - 0.5 * math.cos(math.pi * p)),
                    gy - 5.5 * s - lh * math.sin(math.pi * (p ** 0.85))), lerp(0.5, -0.2, p)

        tf, pf = _ft(phase)
        tb, pb = _ft(phase + math.pi)
        kf, af = solve_ik_2bone(hip, tf, thigh, shin, kb)
        kbj, ab = solve_ik_2bone(hip, tb, thigh, shin, kb)

        def _ar(po):
            sw = -math.cos(phase + po)
            ua = sw * (0.72 if is_run else 0.38) + 0.08
            el = (sh[0] + f * math.sin(ua) * uarm, sh[1] + math.cos(ua) * uarm)
            fa = ua + (1.42 if is_run else 0.45)
            return el, (el[0] + f * math.sin(fa) * farm, el[1] + math.cos(fa) * farm)

        ef, hf = _ar(0.0)
        ebj, hb = _ar(math.pi)
        return dict(hip=hip, shoulder=sh, neck=nk, head=hd, knee_f=kf, ankle_f=af, pitch_f=pf,
                    knee_b=kbj, ankle_b=ab, pitch_b=pb, elbow_f=ef, hand_f=hf, elbow_b=ebj, hand_b=hb)

    # Default tall natural stand / hug
    hip, sh, nk, hd, kf, af, kbj, ab = _stand(lean=0.03, hip_h=86.5, spread=10.5)
    if pose == "hug":
        ef, hf = solve_ik_2bone(sh, (sh[0] + f * 38 * s, sh[1] + 12 * s), uarm, farm, eb)
        ebj, hb = solve_ik_2bone(sh, (sh[0] + f * 32 * s, sh[1] + 18 * s), uarm, farm, eb)
    else:
        sw = math.sin(t * 2.2) * 2.0 * s
        ef, hf = solve_ik_2bone(sh, (hip[0] + f * 15 * s, hip[1] + 2 * s + sw), uarm, farm, eb)
        ebj, hb = solve_ik_2bone(sh, (hip[0] - f * 13 * s, hip[1] + 3 * s + sw), uarm, farm, eb)
    return dict(hip=hip, shoulder=sh, neck=nk, head=hd, knee_f=kf, ankle_f=af, pitch_f=0.0,
                knee_b=kbj, ankle_b=ab, pitch_b=0.0, elbow_f=ef, hand_f=hf, elbow_b=ebj, hand_b=hb)


def draw_char(
    canvas: Image.Image,
    style: str,
    pose: str = "stand",
    x: float = 0.0,
    gy: float = 0.0,
    scale: float = 1.0,
    t: float = 0.0,
    phase: float = 0.0,
    facing: float = 1.0,
    glow_rgb: Optional[Tuple[int, int, int]] = None,
    glow_alpha: float = 0.0,
    alpha: float = 1.0,
    dim: float = 0.0,
    cane: bool = False,
) -> dict:
    base_rgb, h_mul = STYLES.get(style, STYLES["villager"])
    s = scale * h_mul
    f = 1.0 if facing >= 0 else -1.0
    j = compute_pose(pose, x, gy, s, t, phase=phase, f=f)
    if alpha <= 0.02:
        return j

    body_rgb = lerp_rgb(base_rgb, (28, 34, 48), clamp(dim))
    back_rgb = tuple(max(14, int(c * 0.72)) for c in body_rgb)
    a = int(clamp(alpha) * 255)
    bcol, kcol = (*body_rgb, a), (*back_rgb, a)
    rim = (*glow_rgb, int(a * 0.65)) if glow_rgb else None

    # Local 1/3-res soft glow aura (optional)
    if glow_rgb and glow_alpha > 0.04:
        pad = int(90 * s)
        bx0, by0 = max(0, int(x - pad)), max(0, int(gy - 220 * s))
        bx1, by1 = min(canvas.width, int(x + pad)), min(canvas.height, int(gy + 20 * s))
        lw, lh = bx1 - bx0, by1 - by0
        if lw > 12 and lh > 12:
            hw, hh = max(8, lw // 3), max(8, lh // 3)
            sx, sy = hw / lw, hh / lh
            sj = {k: (((v[0] - bx0) * sx, (v[1] - by0) * sy) if isinstance(v, tuple) else v) for k, v in j.items()}
            sm = Image.new("RGBA", (hw, hh), (0, 0, 0, 0))
            _draw_skel(ImageDraw.Draw(sm), sj, s * sx * 1.24, (*glow_rgb, int(glow_alpha * a)), (*glow_rgb, int(glow_alpha * a)), f, style, t, draw_acc=False)
            sm = sm.filter(ImageFilter.GaussianBlur(radius=max(1.8, 4.2 * s * sx)))
            big = sm.resize((lw, lh), Image.Resampling.BILINEAR)
            canvas.paste(big, (bx0, by0), big)

    d = ImageDraw.Draw(canvas, "RGBA")
    d.ellipse((x - 30 * s, gy - 5 * s, x + 30 * s, gy + 5 * s), fill=(0, 0, 0, int(135 * alpha)))
    _draw_skel(d, j, s, bcol, kcol, f, style, t, draw_acc=True, rim=rim)

    # Wooden cane prop for elder / Mr. Thompson
    if cane or style in ("thompson", "elder"):
        hx, hy = j["hand_f"]
        d.line([(hx, hy), (hx + f * 6 * s, gy - 2 * s)], fill=(142, 102, 64, a), width=max(3, int(4.5 * s)))
        d.arc((hx - 8 * s, hy - 8 * s, hx + 8 * s, hy + 8 * s), 180, 360, fill=(142, 102, 64, a), width=max(3, int(4 * s)))

    return j
