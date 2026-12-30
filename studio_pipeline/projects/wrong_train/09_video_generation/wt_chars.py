"""Differentiated 2D minimalist stickman cinema rigs for WRONG TRAIN (PRJ-WRONG-TRAIN).

Immutable identities:
  HIM : 1.06x taller, rounded shoulders, clean dot eyes + angled brows, ZERO mouth,
        2-tail flowing BLUE SCARF (bright -> dusty -> frayed slate -> sunrise restored).
  HER : 0.94x shorter, composed posture, distinct A-line dress triangle (#D96B78),
        ZERO mouth, curved/tired/soft eyes, twin-loop RED BOW (#E14957 -> #B8535E).
"""

import math
from typing import Optional, Tuple
from PIL import Image, ImageDraw

INK = (20, 22, 29)          # #14161D rounded charcoal-black outline
HEAD_HIM = (251, 249, 246)  # #FBF9F6
HEAD_HER = (255, 249, 247)  # #FFF9F7
DRESS_HER = (217, 107, 120) # #D96B78


def _lerp(a, b, t):
    return a + (b - a) * t


def _lerp_rgb(c1, c2, t):
    t = max(0.0, min(1.0, t))
    return (int(_lerp(c1[0], c2[0], t)), int(_lerp(c1[1], c2[1], t)), int(_lerp(c1[2], c2[2], t)))


def _seg(d: ImageDraw.ImageDraw, p0, p1, w: float, col=(*INK, 255)):
    d.line([p0, p1], fill=col, width=max(2, int(round(w))))
    r = w * 0.5
    for px, py in (p0, p1):
        d.ellipse((px - r, py - r, px + r, py + r), fill=col)


def _draw_face(d: ImageDraw.ImageDraw, hx: float, hy: float, r: float, expr: str, f: float, ink_a: int = 255):
    """Dot eyes + subtle brows ONLY. ZERO MOUTH — strict no-talking lock!"""
    col = (*INK, ink_a)
    ex1 = hx + f * r * 0.14 - r * 0.22
    ex2 = hx + f * r * 0.14 + r * 0.22
    ey = hy + r * 0.04
    er = max(2.5, r * 0.105)

    if expr == "smile":
        for ex in (ex1, ex2):
            d.arc((ex - er * 1.4, ey - er * 1.2, ex + er * 1.4, ey + er * 1.6), 195, 345, fill=col, width=max(3, int(r * 0.11)))
    elif expr == "closed":
        for ex in (ex1, ex2):
            d.arc((ex - er * 1.4, ey - er * 0.4, ex + er * 1.4, ey + er * 1.4), 15, 165, fill=col, width=max(3, int(r * 0.10)))
    else:
        for ex in (ex1, ex2):
            d.ellipse((ex - er, ey - er * 1.1, ex + er, ey + er * 1.1), fill=col)
        bw = max(2, int(r * 0.095))
        if expr in ("worried", "regret", "tired"):
            d.line([(ex1 - er * 1.4, ey - er * 1.7), (ex1 + er * 1.3, ey - er * 2.5)], fill=col, width=bw)
            d.line([(ex2 - er * 1.3, ey - er * 2.5), (ex2 + er * 1.4, ey - er * 1.7)], fill=col, width=bw)
        elif expr == "hopeful":
            d.line([(ex1 - er * 1.2, ey - er * 2.2), (ex1 + er * 1.2, ey - er * 2.2)], fill=col, width=bw)
            d.line([(ex2 - er * 1.2, ey - er * 2.2), (ex2 + er * 1.2, ey - er * 2.2)], fill=col, width=bw)
        elif expr == "down":
            d.line([(ex1 - er * 1.3, ey - er * 1.5), (ex1 + er * 1.2, ey - er * 1.9)], fill=col, width=bw)
            d.line([(ex2 - er * 1.2, ey - er * 1.9), (ex2 + er * 1.3, ey - er * 1.5)], fill=col, width=bw)


def _draw_blue_scarf(d: ImageDraw.ImageDraw, nx: float, ny: float, s: float, f: float, t: float, col_main, col_hi, frayed: float = 0.0, wind: float = 0.3, a: int = 255):
    w = math.sin(t * 4.2) * (6.0 + wind * 14.0) * s
    w2 = math.cos(t * 3.4) * (4.0 + wind * 11.0) * s
    # Trailing two knit tails
    t1 = [(nx - f * 12 * s, ny + 8 * s), (nx - f * (34 + wind * 26) * s, ny + 26 * s + w), (nx - f * (56 + wind * 44) * s, ny + 52 * s + w2)]
    t2 = [(nx - f * 4 * s, ny + 12 * s), (nx - f * (24 + wind * 18) * s, ny + 38 * s - w * 0.6), (nx - f * (38 + wind * 28) * s, ny + 68 * s + w * 0.5)]
    for pts, lw in ((t2, 16 * s), (t1, 18 * s)):
        d.line(pts, fill=(*INK, a), width=int(lw + 8 * s), joint="curve")
        d.line(pts, fill=(*col_main, a), width=int(lw), joint="curve")
        # Highlight stripe
        d.line(pts, fill=(*col_hi, int(a * 0.55)), width=max(2, int(lw * 0.28)), joint="curve")
    # Frayed loose threads when muted/worn (Shots 01, 09-16)
    if frayed > 0.15:
        ex, ey = t1[-1]
        for k, (ox, oy) in enumerate(((-14, 10), (-18, 2), (-10, 18))):
            d.line([(ex, ey), (ex + f * ox * s * frayed, ey + oy * s * frayed + math.sin(t * 6 + k) * 3 * s)],
                   fill=(*col_main, int(a * 0.9)), width=max(2, int(2.6 * s)))
    # Cozy wrapped neck loop
    d.rounded_rectangle((nx - 26 * s, ny - 9 * s, nx + 26 * s, ny + 16 * s), radius=int(10 * s), fill=(*col_main, a), outline=(*INK, a), width=max(3, int(5.5 * s)))
    d.line([(nx - 16 * s, ny - 1 * s), (nx + 16 * s, ny - 1 * s)], fill=(*col_hi, int(a * 0.6)), width=max(2, int(3.5 * s)))


def _draw_red_bow(d: ImageDraw.ImageDraw, hx: float, hy: float, r: float, f: float, bow_col, a: int = 255):
    bx = hx - f * r * 0.38
    by = hy - r * 0.92
    sw = max(3, int(r * 0.13))
    # Two small trailing ribbons
    d.polygon([(bx, by + r * 0.12), (bx - r * 0.28, by + r * 0.72), (bx - r * 0.08, by + r * 0.58)], fill=(*bow_col, a), outline=(*INK, a), width=sw - 1)
    d.polygon([(bx, by + r * 0.12), (bx + r * 0.28, by + r * 0.72), (bx + r * 0.08, by + r * 0.58)], fill=(*bow_col, a), outline=(*INK, a), width=sw - 1)
    # Sculpted twin ribbon loops
    d.polygon([(bx, by), (bx - r * 0.62, by - r * 0.42), (bx - r * 0.68, by + r * 0.22)], fill=(*bow_col, a), outline=(*INK, a), width=sw)
    d.polygon([(bx, by), (bx + r * 0.62, by - r * 0.42), (bx + r * 0.68, by + r * 0.22)], fill=(*bow_col, a), outline=(*INK, a), width=sw)
    # Center knot
    d.ellipse((bx - r * 0.18, by - r * 0.18, bx + r * 0.18, by + r * 0.18), fill=(*bow_col, a), outline=(*INK, a), width=sw - 1)


def draw_suitcase(d: ImageDraw.ImageDraw, cx: float, cy: float, s: float, show_tag: bool = True, a: int = 255):
    w, h = 44 * s, 32 * s
    # Handle
    d.rounded_rectangle((cx - 12 * s, cy - h - 14 * s, cx + 12 * s, cy - h + 2 * s), radius=4, outline=(*INK, a), width=max(3, int(4.5 * s)))
    # Case body
    d.rounded_rectangle((cx - w, cy - h, cx + w, cy + h * 0.55), radius=int(8 * s), fill=(158, 122, 92, a), outline=(*INK, a), width=max(3, int(5 * s)))
    d.line([(cx - w * 0.52, cy - h), (cx - w * 0.52, cy + h * 0.55)], fill=(116, 86, 62, a), width=max(2, int(4 * s)))
    d.line([(cx + w * 0.52, cy - h), (cx + w * 0.52, cy + h * 0.55)], fill=(116, 86, 62, a), width=max(2, int(4 * s)))
    if show_tag:
        tx, ty = cx + w * 0.55, cy - h * 0.65
        d.line([(cx + 10 * s, cy - h), (tx, ty)], fill=(*INK, a), width=2)
        d.rounded_rectangle((tx - 6 * s, ty, tx + 34 * s, ty + 20 * s), radius=3, fill=(238, 206, 124, a), outline=(*INK, a), width=2)


def _draw_suitcase(d: ImageDraw.ImageDraw, cx: float, cy: float, s: float, show_tag: bool = True, a: int = 255):
    draw_suitcase(d, cx, cy, s, show_tag=show_tag, a=a)


def draw_him(
    canvas: Image.Image,
    x: float,
    gy: float,
    scale: float,
    t: float,
    pose: str = "stand",
    expr: str = "hopeful",
    facing: float = 1.0,
    scarf_color=(59, 130, 246),
    scarf_hi=(96, 165, 250),
    frayed: float = 0.0,
    wind: float = 0.25,
    suitcase: bool = False,
    phone_glow: bool = False,
    phase: float = 0.0,
    alpha: float = 1.0,
):
    d = ImageDraw.Draw(canvas, "RGBA")
    s = scale * 1.06
    f = 1.0 if facing >= 0 else -1.0
    a = int(max(0.0, min(1.0, alpha)) * 255)
    lw = 8.5 * s
    r_head = 36.0 * s

    if pose.startswith("sit"):
        hip = (x, gy - 68 * s)
        lean = 0.14 if pose == "sit_slumped" else (-0.04 if pose == "sit_eager" else 0.04)
        sh = (hip[0] + f * math.sin(lean) * 96 * s, hip[1] - math.cos(lean) * 96 * s)
        nk = (sh[0] + f * 4 * s, sh[1] - 18 * s)
        hd = (nk[0] + f * (10 if pose == "sit_slumped" else 2) * s, nk[1] - r_head + (10 if pose == "sit_slumped" else 0) * s)
        knee = (hip[0] + f * 58 * s, hip[1] + 4 * s)
        foot = (knee[0] + f * 4 * s, gy - 4 * s)
        knee2 = (hip[0] + f * 48 * s, hip[1] + 5 * s)
        foot2 = (knee2[0] + f * 2 * s, gy - 4 * s)
        hand_f = (sh[0] + f * 48 * s, sh[1] + (36 if pose == "sit_phone" else 52) * s)
        hand_b = (sh[0] + f * 30 * s, sh[1] + 62 * s)
    elif pose == "walk":
        bob = -abs(math.sin(phase)) * 6 * s
        hip = (x, gy - 114 * s + bob)
        sh = (hip[0] + f * 10 * s, hip[1] - 96 * s)
        nk = (sh[0] + f * 4 * s, sh[1] - 18 * s)
        hd = (nk[0] + f * 3 * s, nk[1] - r_head)
        st = math.sin(phase) * 34 * s
        foot = (x + f * st, gy - 4 * s - max(0.0, math.cos(phase)) * 12 * s)
        foot2 = (x - f * st, gy - 4 * s - max(0.0, -math.cos(phase)) * 12 * s)
        knee = ((hip[0] + foot[0]) * 0.5 + f * 8 * s, (hip[1] + foot[1]) * 0.5)
        knee2 = ((hip[0] + foot2[0]) * 0.5 + f * 8 * s, (hip[1] + foot2[1]) * 0.5)
        hand_f = (sh[0] + f * (26 * s if suitcase else -st * 0.8), sh[1] + 74 * s)
        hand_b = (sh[0] + f * st * 0.7, sh[1] + 72 * s)
    else:
        br = math.sin(t * 2.2) * 2.2 * s
        hip = (x, gy - 118 * s)
        lean = 0.08 if pose == "reach_rail" else (0.14 if pose == "draw_glass" else 0.0)
        sh = (hip[0] + f * math.sin(lean) * 98 * s, hip[1] - math.cos(lean) * 98 * s + br)
        nk = (sh[0] + f * 2 * s, sh[1] - 18 * s)
        hd = (nk[0] + f * (4 if pose in ("draw_glass", "reach_rail") else 0) * s, nk[1] - r_head)
        knee = (x + f * 14 * s, gy - 62 * s)
        foot = (x + f * 16 * s, gy - 4 * s)
        knee2 = (x - f * 14 * s, gy - 62 * s)
        foot2 = (x - f * 16 * s, gy - 4 * s)
        if pose in ("reach_rail", "draw_glass"):
            hand_f = (sh[0] + f * 72 * s, sh[1] - (10 if pose == "draw_glass" else -6) * s)
            hand_b = (sh[0] - f * 22 * s, sh[1] + 64 * s)
        elif pose == "hold_ticket":
            hand_f = (sh[0] + f * 48 * s, sh[1] + 38 * s)
            hand_b = (sh[0] + f * 24 * s, sh[1] + 44 * s)
        elif pose == "tear_ticket":
            hand_f = (sh[0] + f * 64 * s, sh[1] + 22 * s)
            hand_b = (sh[0] + f * 18 * s, sh[1] + 40 * s)
        else:
            hand_f = (sh[0] + f * 26 * s, sh[1] + 74 * s)
            hand_b = (sh[0] - f * 22 * s, sh[1] + 74 * s)

    # Soft ground contact shadow (properly alpha-composited!)
    if canvas.mode == "RGBA":
        ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        od = ImageDraw.Draw(ov, "RGBA")
        od.ellipse((x - 42 * s, gy - 7 * s, x + 42 * s, gy + 7 * s), fill=(20, 22, 29, int(56 * alpha)))
        canvas.alpha_composite(ov)
        d = ImageDraw.Draw(canvas, "RGBA")
    else:
        d.ellipse((x - 42 * s, gy - 7 * s, x + 42 * s, gy + 7 * s), fill=(20, 22, 29, int(56 * alpha)))
    # Back limbs + front limbs + torso
    _seg(d, hip, knee2, lw, (*INK, a))
    _seg(d, knee2, foot2, lw, (*INK, a))
    _seg(d, sh, hand_b, lw * 0.92, (*INK, a))
    _seg(d, hip, sh, lw * 1.18, (*INK, a))
    _seg(d, hip, knee, lw, (*INK, a))
    _seg(d, knee, foot, lw, (*INK, a))
    _seg(d, sh, hand_f, lw * 0.92, (*INK, a))
    # Subtle warm coat shoulder pill
    _seg(d, sh, nk, lw * 0.95, (*INK, a))
    # Head
    d.ellipse((hd[0] - r_head, hd[1] - r_head, hd[0] + r_head, hd[1] + r_head), fill=(*HEAD_HIM, a), outline=(*INK, a), width=max(4, int(6.5 * s)))
    _draw_face(d, hd[0], hd[1], r_head, expr, f, a)
    if phone_glow:
        px, py = hand_f[0] + f * 6 * s, hand_f[1] - 6 * s
        if canvas.mode == "RGBA":
            gv = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
            gd = ImageDraw.Draw(gv, "RGBA")
            gd.ellipse((px - 52 * s, py - 52 * s, px + 52 * s, py + 52 * s), fill=(160, 212, 255, int(42 * alpha)))
            gd.ellipse((px - 30 * s, py - 30 * s, px + 30 * s, py + 30 * s), fill=(210, 234, 255, int(72 * alpha)))
            canvas.alpha_composite(gv)
            d = ImageDraw.Draw(canvas, "RGBA")
        else:
            d.ellipse((px - 42 * s, py - 42 * s, px + 42 * s, py + 42 * s), fill=(195, 224, 255, int(62 * alpha)))
        d.rounded_rectangle((px - 7 * s, py - 12 * s, px + 7 * s, py + 12 * s), radius=3, fill=(238, 246, 255, a), outline=(*INK, a), width=2)
    # Immutable BLUE SCARF!
    _draw_blue_scarf(d, nk[0], nk[1] + 4 * s, s, f, t, scarf_color, scarf_hi, frayed=frayed, wind=wind, a=a)
    if suitcase:
        _draw_suitcase(d, hand_f[0] + f * 4 * s, hand_f[1] + 42 * s, s * 0.92, show_tag=True, a=a)
    return {"head": hd, "hand_f": hand_f, "hand_b": hand_b, "hip": hip, "shoulder": sh}


def draw_her(
    canvas: Image.Image,
    x: float,
    gy: float,
    scale: float,
    t: float,
    pose: str = "stand",
    expr: str = "smile",
    facing: float = -1.0,
    bow_color=(225, 73, 87),
    bag_on_lap: bool = False,
    phone_glow: bool = False,
    phase: float = 0.0,
    alpha: float = 1.0,
):
    d = ImageDraw.Draw(canvas, "RGBA")
    s = scale * 0.94
    f = 1.0 if facing >= 0 else -1.0
    a = int(max(0.0, min(1.0, alpha)) * 255)
    lw = 7.6 * s
    r_head = 33.5 * s

    if pose.startswith("sit"):
        hip = (x, gy - 62 * s)
        lean = 0.08 if pose == "sit_phone" else (-0.06 if pose == "sit_tired_closed" else (0.10 if pose == "sit_wipe" else 0.0))
        sh = (hip[0] + f * math.sin(lean) * 90 * s, hip[1] - math.cos(lean) * 90 * s)
        nk = (sh[0] + f * 2 * s, sh[1] - 16 * s)
        hd = (nk[0] + f * (6 if pose == "sit_phone" else 0) * s, nk[1] - r_head + (4 if pose == "sit_phone" else 0) * s)
        knee = (hip[0] + f * 52 * s, hip[1] + 4 * s)
        foot = (knee[0] + f * 2 * s, gy - 4 * s)
        knee2 = (hip[0] + f * 44 * s, hip[1] + 5 * s)
        foot2 = (knee2[0] + f * 2 * s, gy - 4 * s)
        if pose == "sit_wipe":
            wipe_sw = math.sin(t * 7.5) * 14 * s
            hand_f = (sh[0] + f * 58 * s + wipe_sw * 0.4, sh[1] - 24 * s + wipe_sw * 0.5)
        else:
            hand_f = (sh[0] + f * 44 * s, sh[1] + (34 if pose == "sit_phone" else 48) * s)
        hand_b = (sh[0] + f * 30 * s, sh[1] + 52 * s)
    elif pose == "walk":
        bob = -abs(math.sin(phase)) * 5 * s
        hip = (x, gy - 108 * s + bob)
        sh = (hip[0] + f * 6 * s, hip[1] - 90 * s)
        nk = (sh[0] + f * 2 * s, sh[1] - 16 * s)
        hd = (nk[0] + f * 2 * s, nk[1] - r_head)
        st = math.sin(phase) * 28 * s
        foot = (x + f * st, gy - 4 * s - max(0.0, math.cos(phase)) * 9 * s)
        foot2 = (x - f * st, gy - 4 * s - max(0.0, -math.cos(phase)) * 9 * s)
        knee = ((hip[0] + foot[0]) * 0.5 + f * 6 * s, (hip[1] + foot[1]) * 0.5)
        knee2 = ((hip[0] + foot2[0]) * 0.5 + f * 6 * s, (hip[1] + foot2[1]) * 0.5)
        hand_f = (sh[0] + f * (-st * 0.65), sh[1] + 68 * s)
        hand_b = (sh[0] + f * (st * 0.65), sh[1] + 66 * s)
    else:
        br = math.sin(t * 2.0 + 1.0) * 1.8 * s
        hip = (x, gy - 110 * s)
        sh = (hip[0], hip[1] - 90 * s + br)
        nk = (sh[0], sh[1] - 16 * s)
        hd = (nk[0], nk[1] - r_head)
        knee = (x + f * 10 * s, gy - 58 * s)
        foot = (x + f * 12 * s, gy - 4 * s)
        knee2 = (x - f * 10 * s, gy - 58 * s)
        foot2 = (x - f * 12 * s, gy - 4 * s)
        if pose == "wave":
            hand_f = (sh[0] + f * 48 * s, sh[1] - 12 * s + math.sin(t * 6.0) * 10 * s)
            hand_b = (sh[0] - f * 20 * s, sh[1] + 62 * s)
        elif pose == "wipe_glass":
            hand_f = (sh[0] + f * 60 * s, sh[1] - 18 * s)
            hand_b = (sh[0] + f * 14 * s, sh[1] + 54 * s)
        else:
            hand_f = (sh[0] + f * 20 * s, sh[1] + 66 * s)
            hand_b = (sh[0] - f * 18 * s, sh[1] + 66 * s)

    if canvas.mode == "RGBA":
        ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        od = ImageDraw.Draw(ov, "RGBA")
        od.ellipse((x - 36 * s, gy - 6 * s, x + 36 * s, gy + 6 * s), fill=(20, 22, 29, int(52 * alpha)))
        canvas.alpha_composite(ov)
        d = ImageDraw.Draw(canvas, "RGBA")
    else:
        d.ellipse((x - 36 * s, gy - 6 * s, x + 36 * s, gy + 6 * s), fill=(20, 22, 29, int(52 * alpha)))
    _seg(d, hip, knee2, lw, (*INK, a))
    _seg(d, knee2, foot2, lw, (*INK, a))
    _seg(d, sh, hand_b, lw * 0.9, (*INK, a))
    _seg(d, hip, knee, lw, (*INK, a))
    _seg(d, knee, foot, lw, (*INK, a))

    # Distinct A-line dress silhouette triangle for instant 2-second differentiation!
    skirt = [
        (sh[0], sh[1] + 10 * s),
        (hip[0] - 32 * s, hip[1] + 22 * s),
        (hip[0] + 32 * s, hip[1] + 22 * s),
    ]
    d.polygon(skirt, fill=(*DRESS_HER, a), outline=(*INK, a), width=max(3, int(5.5 * s)))
    _seg(d, sh, nk, lw * 0.9, (*INK, a))
    _seg(d, sh, hand_f, lw * 0.9, (*INK, a))

    # Small feather-light crossbody bag (loose at hip vs moved onto lap!)
    bg_x = (hip[0] + f * 30 * s) if bag_on_lap else (hip[0] - f * 24 * s)
    bg_y = (hip[1] - 6 * s) if bag_on_lap else (hip[1] + 4 * s)
    d.line([sh, (bg_x, bg_y - 8 * s)], fill=(92, 62, 68, a), width=max(2, int(3.0 * s)))
    d.rounded_rectangle((bg_x - 16 * s, bg_y - 10 * s, bg_x + 16 * s, bg_y + 12 * s), radius=5, fill=(138, 72, 82, a), outline=(*INK, a), width=3)

    if phone_glow:
        px, py = hand_f[0] + f * 6 * s, hand_f[1] - 6 * s
        if canvas.mode == "RGBA":
            gv = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
            gd = ImageDraw.Draw(gv, "RGBA")
            gd.ellipse((px - 52 * s, py - 52 * s, px + 52 * s, py + 52 * s), fill=(255, 198, 214, int(44 * alpha)))
            gd.ellipse((px - 30 * s, py - 30 * s, px + 30 * s, py + 30 * s), fill=(255, 226, 236, int(76 * alpha)))
            canvas.alpha_composite(gv)
            d = ImageDraw.Draw(canvas, "RGBA")
        else:
            d.ellipse((px - 38 * s, py - 38 * s, px + 38 * s, py + 38 * s), fill=(255, 224, 232, int(75 * alpha)))
        d.rounded_rectangle((px - 7 * s, py - 12 * s, px + 7 * s, py + 12 * s), radius=3, fill=(240, 248, 255, a), outline=(*INK, a), width=2)

    # Head + gentle face (ZERO mouth!) + immutable RED BOW!
    d.ellipse((hd[0] - r_head, hd[1] - r_head, hd[0] + r_head, hd[1] + r_head), fill=(*HEAD_HER, a), outline=(*INK, a), width=max(4, int(6 * s)))
    _draw_face(d, hd[0], hd[1], r_head, expr, f, a)
    _draw_red_bow(d, hd[0], hd[1], r_head, f, bow_color, a=a)
    return {"head": hd, "hand_f": hand_f, "hand_b": hand_b, "hip": hip, "shoulder": sh}
