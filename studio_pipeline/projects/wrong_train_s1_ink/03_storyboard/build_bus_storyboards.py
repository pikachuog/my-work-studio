"""High-craft visual storyboard panel generator for WRONG BUS (Style 1 & Style 2).

Generates:
  1) wrong_train_s1_ink/03_storyboard/s1_visual_storyboard.png   (18 shots, 6x3, 2160x1920)
  2) wrong_train_s2_3d/03_storyboard/s2_visual_storyboard.png    (17 shots + legend, 6x3, 2160x1920)
  3) bus_transit_details_closeup.png                             (4 large hero closeups, 2160x960)
Also copies all 3 PNGs into the active conversation artifact directory so they can be embedded cleanly.
"""

import math
import os
import shutil
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
S1_OUT = os.path.join(ROOT, "studio_pipeline", "projects", "wrong_train_s1_ink", "03_storyboard", "s1_visual_storyboard.png")
S2_OUT = os.path.join(ROOT, "studio_pipeline", "projects", "wrong_train_s2_3d", "03_storyboard", "s2_visual_storyboard.png")
HERO_OUT = os.path.join(ROOT, "studio_pipeline", "projects", "wrong_train_s1_ink", "03_storyboard", "bus_transit_details_closeup.png")
ART_DIR = r"C:\Users\hp\.gemini\antigravity\brain\5c47d599-21fb-4ce2-83b3-6f1671e274a2"

WIN_FONTS = r"C:\Windows\Fonts"
F_DIN = os.path.join(WIN_FONTS, "bahnschrift.ttf")
F_SANS = os.path.join(WIN_FONTS, "segoeuib.ttf")
F_CAP = os.path.join(WIN_FONTS, "arialbd.ttf")
F_ITAL = os.path.join(WIN_FONTS, "georgiai.ttf")
F_SUB = os.path.join(WIN_FONTS, "segoeprb.ttf")

INK = (27, 21, 23)


@lru_cache(maxsize=128)
def _f(path, size):
    return ImageFont.truetype(path, max(8, int(size)))


def _txt(d, cx, cy, s, font, fill, sw=0, sf=INK):
    bb = d.textbbox((0, 0), s, font=font, stroke_width=sw)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    d.text((cx - tw * 0.5 - bb[0], cy - th * 0.5 - bb[1]), s, font=font, fill=fill, stroke_width=sw, stroke_fill=sf)


def _fit_txt(d, cx, cy, s, path, max_size, max_w, fill, sw=0, sf=INK):
    sz = max_size
    while sz > 10:
        ft = _f(path, sz)
        bb = d.textbbox((0, 0), s, font=ft, stroke_width=sw)
        if (bb[2] - bb[0]) <= max_w:
            _txt(d, cx, cy, s, ft, fill, sw=sw, sf=sf)
            return
        sz -= 1
    _txt(d, cx, cy, s, _f(path, 10), fill, sw=sw, sf=sf)


def _grad(w, h, c_top, c_bot):
    img = Image.new("RGB", (w, h), c_top)
    d = ImageDraw.Draw(img)
    for y in range(h):
        u = y / max(1, h - 1)
        c = tuple(int(c_top[i] + (c_bot[i] - c_top[i]) * u) for i in range(3))
        d.line([(0, y), (w, y)], fill=c)
    return img.convert("RGBA")


def _arrow(d, x0, y, x1, col, w=3):
    d.line([(x0, y), (x1, y)], fill=col, width=w)
    dx = 1 if x1 > x0 else -1
    d.line([(x1 - dx * 8, y - 5), (x1, y)], fill=col, width=w)
    d.line([(x1 - dx * 8, y + 5), (x1, y)], fill=col, width=w)


# ---------------------------------------------------------------------------
# Reusable Overlooked Public-Transit Bus & Curb Architectural Drawing
# ---------------------------------------------------------------------------
def draw_bus_interior(img, mood="warm", led_text="ROUTE 9", open_door=False, outside_sign="", stop_lit=False,
                      seats_gap=0, emergency_hammer=True, yellow_line=True, straps=True, night_glow=False):
    w, h = img.size
    d = ImageDraw.Draw(img, "RGBA")
    palettes = {
        "warm": ((248, 226, 232), (255, 244, 224), (192, 186, 188), (74, 114, 152)),
        "lavender": ((222, 212, 226), (204, 222, 236), (168, 166, 176), (78, 102, 134)),
        "grey": ((192, 196, 204), (170, 178, 188), (144, 148, 158), (76, 88, 106)),
        "night": ((54, 62, 78), (24, 30, 44), (62, 68, 80), (46, 58, 82)),
    }
    wall, sky, floor, moq = palettes[mood]
    gy = int(h * 0.72)

    # Ceiling cove + curved strip ad cards + A/C vents + fluorescent diffuser!
    d.rectangle((0, 0, w, int(h * 0.24)), fill=tuple(max(20, c - 14) for c in wall))
    # Ceiling fluorescent strip
    d.rounded_rectangle((int(w * 0.22), int(h * 0.03), int(w * 0.78), int(h * 0.06)), radius=4, fill=(252, 250, 238), outline=INK, width=2)
    # Ceiling A/C louver vents
    for vx in (0.12, 0.84):
        d.rectangle((int(w * vx), int(h * 0.08), int(w * (vx + 0.09)), int(h * 0.105)), fill=(82, 88, 98), outline=INK, width=1)
    # Overhead curved transit strip ad cards
    for ax0, ax1, acol in ((0.06, 0.34, (236, 222, 192)), (0.66, 0.94, (214, 228, 236))):
        d.rounded_rectangle((int(w * ax0), int(h * 0.12), int(w * ax1), int(h * 0.185)), radius=4, fill=acol, outline=INK, width=2)
        d.line([(int(w * (ax0 + 0.03)), int(h * 0.145)), (int(w * (ax1 - 0.04)), int(h * 0.145))], fill=(92, 98, 108), width=2)
        d.line([(int(w * (ax0 + 0.03)), int(h * 0.165)), (int(w * (ax1 - 0.08)), int(h * 0.165))], fill=(120, 126, 136), width=2)

    # Glowing Amber Front Dot-Matrix LED Header + Red 'STOP REQUESTED' box!
    d.rounded_rectangle((int(w * 0.16), int(h * 0.075), int(w * 0.84), int(h * 0.145)), radius=6, fill=(22, 24, 30), outline=INK, width=3)
    _fit_txt(d, w * 0.5, h * 0.11, led_text, F_DIN, int(h * 0.032), int(w * 0.62), (251, 191, 36))
    # Tiny red STOP REQUESTED box
    sr_c = (239, 68, 68) if stop_lit else (78, 36, 38)
    d.rounded_rectangle((int(w * 0.36), int(h * 0.152), int(w * 0.64), int(h * 0.182)), radius=3, fill=sr_c, outline=INK, width=2)
    _fit_txt(d, w * 0.5, h * 0.167, "STOP REQUESTED", F_DIN, int(h * 0.017), int(w * 0.25), (255, 232, 232) if stop_lit else (150, 110, 110))

    # Main wall & wide panoramic bus window with sliding upper transom + yellow pull-cord!
    d.rectangle((0, int(h * 0.22), w, gy), fill=wall)
    wx0, wy0, wx1, wy1 = int(w * 0.08), int(h * 0.24), int(w * 0.92), int(h * 0.54)
    d.rounded_rectangle((wx0, wy0, wx1, wy1), radius=10, fill=sky, outline=INK, width=4)
    # Upper sliding transom vent bar
    d.line([(wx0, int(wy0 + (wy1 - wy0) * 0.24)), (wx1, int(wy0 + (wy1 - wy0) * 0.24))], fill=INK, width=3)
    # Overhead looped YELLOW PULL-CORD running along side window eyelets!
    cord_y = int(wy0 + (wy1 - wy0) * 0.29)
    d.line([(wx0 + 4, cord_y), (wx1 - 4, cord_y)], fill=(234, 179, 8), width=4)
    for ex in (0.25, 0.50, 0.75):
        d.ellipse((int(w * ex) - 4, cord_y - 4, int(w * ex) + 4, cord_y + 4), fill=(180, 186, 196), outline=INK, width=1)

    # Red emergency window-break hammer clipped inside right side pillar!
    if emergency_hammer:
        hx, hy = int(w * 0.955), int(h * 0.37)
        d.rectangle((hx - 5, hy - 14, hx + 5, hy + 18), fill=(220, 38, 38), outline=INK, width=1)
        d.rectangle((hx - 11, hy - 16, hx + 11, hy - 8), fill=(220, 38, 38), outline=INK, width=1)

    # Hanging vinyl hand-straps swaying from ceiling rail!
    if straps:
        d.line([(0, int(h * 0.215)), (w, int(h * 0.215))], fill=(148, 156, 168), width=4)
        for sx in (0.18, 0.36, 0.64, 0.82):
            px = int(w * sx)
            d.line([(px, int(h * 0.215)), (px + 3, int(h * 0.265))], fill=(64, 68, 76), width=2)
            d.polygon([(px + 3, int(h * 0.262)), (px - 7, int(h * 0.285)), (px + 13, int(h * 0.285))], outline=(234, 179, 8), fill=(234, 179, 8, 90), width=3)

    # Open rubber accordion bus doorway on left or right + outside stop placard!
    if open_door:
        dx0, dx1 = int(w * 0.02), int(w * 0.31)
        dc = (52, 211, 153) if night_glow else (248, 250, 240)
        d.rectangle((dx0, int(h * 0.25), dx1, gy), fill=dc, outline=INK, width=4)
        # Black rubber accordion door edge seals
        d.rectangle((dx0, int(h * 0.25), dx0 + 10, gy), fill=(36, 40, 48))
        d.rectangle((dx1 - 10, int(h * 0.25), dx1, gy), fill=(36, 40, 48))
        # Yellow step nosing
        d.rectangle((dx0 + 8, gy - 10, dx1 - 8, gy), fill=(234, 179, 8), outline=INK, width=2)
        if outside_sign:
            bg = (16, 148, 102) if ("5 MIN" in outside_sign or "LAST RETURN" in outside_sign) else (72, 82, 98)
            d.rounded_rectangle((dx0 + 12, int(h * 0.30), dx1 - 12, int(h * 0.43)), radius=5, fill=bg, outline=INK, width=2)
            parts = outside_sign.split(" / ")
            for idx, pt in enumerate(parts):
                _fit_txt(d, (dx0 + dx1) * 0.5, int(h * (0.34 + idx * 0.05)), pt, F_DIN, int(h * 0.022), int((dx1 - dx0) - 28), (255, 255, 255))

    # Ribbed non-slip grey rubber aisle floor + boot-grit + STAND BEHIND YELLOW LINE decal!
    d.rectangle((0, gy, w, h), fill=floor)
    d.line([(0, gy), (w, gy)], fill=INK, width=3)
    for rx in range(0, w + 40, 28):
        d.line([(rx, gy), (rx - 22, h)], fill=(0, 0, 0, 32), width=2)
    if yellow_line:
        yl = int(gy + (h - gy) * 0.14)
        d.rectangle((int(w * 0.06), yl, int(w * 0.94), yl + 16), fill=(234, 179, 8), outline=INK, width=2)
        _fit_txt(d, w * 0.5, yl + 8, "STAND BEHIND YELLOW LINE", F_DIN, int(h * 0.016), int(w * 0.80), INK)

    # Geometric patterned moquette bus seats + scuffed plastic backs!
    sy = gy - int(h * 0.085)
    sep = int(seats_gap * w * 0.10)
    seat_xs = [int(w * 0.33) - sep, int(w * 0.67) + sep]
    for bx in seat_xs:
        bw = int(w * 0.28)
        d.rounded_rectangle((bx - bw // 2, sy - int(h * 0.08), bx + bw // 2, sy), radius=5, fill=moq, outline=INK, width=3)
        # Geometric moquette fabric flecks
        for fx in (-bw // 3, 0, bw // 3):
            d.line([(bx + fx - 5, sy - int(h * 0.055)), (bx + fx + 5, sy - int(h * 0.03))], fill=(234, 179, 8), width=2)
        d.rounded_rectangle((bx - bw // 2, sy, bx + bw // 2, sy + int(h * 0.028)), radius=4, fill=(68, 72, 82), outline=INK, width=3)
        d.line([(bx - bw // 3, sy + int(h * 0.028)), (bx - bw // 3, gy)], fill=INK, width=4)
        d.line([(bx + bw // 3, sy + int(h * 0.028)), (bx + bw // 3, gy)], fill=INK, width=4)

    # Vertical yellow powder-coated stanchion pole + RED 'STOP' PUSH-BUTTON!
    px = int(w * (0.31 if open_door else 0.14))
    d.rectangle((px - 4, int(h * 0.18), px + 4, gy), fill=(234, 179, 8), outline=INK, width=2)
    d.rounded_rectangle((px - 7, int(h * 0.49), px + 7, int(h * 0.545)), radius=3, fill=(220, 38, 38), outline=INK, width=2)
    _txt(d, px, int(h * 0.517), "S", _f(F_DIN, max(8, int(h * 0.015))), (255, 255, 255))

    return {"gy": gy, "him_x": seat_xs[0], "her_x": seat_xs[1], "pole_x": px}


def draw_bus_stop_exterior(img, mood="night", stop_sign="NO RETURN BUSES", sub_sign="HOME: 40 MILES",
                           show_bus=False, bus_led="ROUTE 9 • HER DIRECTION", golden_right=False, sunrise=False):
    w, h = img.size
    d = ImageDraw.Draw(img, "RGBA")
    gy = int(h * 0.72)

    if sunrise:
        bg = _grad(w, h, (207, 232, 248), (247, 178, 142))
        img.paste(bg, (0, 0))
        d = ImageDraw.Draw(img, "RGBA")
        # Rising warm peach sun
        d.ellipse((int(w * 0.55), int(h * 0.44), int(w * 0.87), int(h * 0.62)), fill=(255, 244, 212))
        # Highway shoulder + guardrail + cat's-eye reflectors
        d.rectangle((0, gy, w, h), fill=(198, 158, 134))
        d.rectangle((0, gy - 26, w, gy - 14), fill=(186, 192, 200), outline=INK, width=2)
        for gx in range(20, w, 58):
            d.rectangle((gx, gy - 26, gx + 6, gy), fill=(116, 122, 132), outline=INK, width=1)
            d.ellipse((gx + 18, gy + 10, gx + 25, gy + 15), fill=(251, 191, 36))
    elif mood == "warm":
        bg = _grad(w, h, (251, 228, 236), (255, 246, 232))
        img.paste(bg, (0, 0))
        d = ImageDraw.Draw(img, "RGBA")
        d.rectangle((0, gy, w, h), fill=(214, 198, 204))
        d.rectangle((0, gy, w, gy + 9), fill=(234, 179, 8))
    else:
        bg = _grad(w, h, (35, 40, 54), (22, 26, 36))
        img.paste(bg, (0, 0))
        d = ImageDraw.Draw(img, "RGBA")
        # Golden right destination street (SH-14 / B6!)
        if golden_right:
            ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            ImageDraw.Draw(ov, "RGBA").rectangle((int(w * 0.54), 0, w, gy), fill=(245, 176, 65, 58))
            img.alpha_composite(ov)
            d = ImageDraw.Draw(img, "RGBA")
            d.rectangle((int(w * 0.78), int(h * 0.24), int(w * 0.80), gy), fill=(48, 52, 62))
            d.ellipse((int(w * 0.73), int(h * 0.21), int(w * 0.85), int(h * 0.28)), fill=(254, 240, 138))
        # Cold overhead sodium shelter lamp
        d.rectangle((int(w * 0.24), int(h * 0.14), int(w * 0.48), int(h * 0.165)), fill=(216, 226, 240), outline=INK, width=2)
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(ov, "RGBA").polygon([(int(w * 0.25), int(h * 0.165)), (int(w * 0.47), int(h * 0.165)), (int(w * 0.68), gy + 24), (int(w * 0.04), gy + 24)], fill=(216, 226, 240, 34))
        img.alpha_composite(ov)
        d = ImageDraw.Draw(img, "RGBA")
        d.rectangle((0, gy, w, h), fill=(48, 54, 68))
        d.rectangle((0, gy, w, gy + 8), fill=(196, 170, 82))
        # Damp asphalt puddles reflecting red bus taillights!
        for px in (0.28, 0.66):
            d.ellipse((int(w * px) - 34, gy + 22, int(w * px) + 34, gy + 36), fill=(120, 48, 58, 120), outline=(239, 68, 68, 140), width=1)
        # Iron storm-drain grate & crumpled receipt
        d.rectangle((int(w * 0.08), gy + 12, int(w * 0.22), gy + 24), fill=(30, 34, 42), outline=INK, width=1)

    # Scratched plexiglass bus shelter + laminated paper timetable + dented green street bin!
    if not sunrise:
        sh_x0, sh_x1 = int(w * 0.06), int(w * 0.42)
        d.rectangle((sh_x0, int(h * 0.34), sh_x1, gy), fill=(140, 156, 176, 62), outline=INK, width=3)
        d.rectangle((sh_x0 - 6, int(h * 0.32), sh_x1 + 6, int(h * 0.35)), fill=(64, 72, 86), outline=INK, width=2)
        # Laminated timetable inside shelter
        d.rectangle((sh_x0 + 14, int(h * 0.42), sh_x0 + 48, int(h * 0.54)), fill=(242, 238, 226), outline=INK, width=2)
        # Dented dark-green municipal trash bin
        d.rounded_rectangle((int(w * 0.82), gy - 44, int(w * 0.93), gy), radius=4, fill=(42, 92, 68), outline=INK, width=2)

    # City bus exterior if shown (with amber LED + accordion door + red taillights!)
    if show_bus == "front":
        bx0, bx1 = int(w * 0.36), int(w * 0.96)
        d.rounded_rectangle((bx0, int(h * 0.26), bx1, gy), radius=14, fill=(240, 178, 198), outline=INK, width=4)
        # High glowing amber LED ROUTE 9 • HER DIRECTION
        d.rounded_rectangle((bx0 + 14, int(h * 0.29), bx1 - 14, int(h * 0.36)), radius=5, fill=(20, 22, 28), outline=INK, width=2)
        _fit_txt(d, (bx0 + bx1) * 0.5, int(h * 0.325), bus_led, F_DIN, int(h * 0.024), (bx1 - bx0) - 36, (251, 191, 36))
        # Windshield + parked wipers + tap-card farebox silhouette
        d.rounded_rectangle((bx0 + 16, int(h * 0.38), bx1 - 68, int(h * 0.56)), radius=6, fill=(182, 212, 232), outline=INK, width=3)
        d.line([(bx0 + 36, int(h * 0.55)), (bx0 + 82, int(h * 0.52))], fill=INK, width=3)
        # Open front accordion door
        d.rectangle((bx1 - 60, int(h * 0.38), bx1 - 12, gy - 4), fill=(255, 246, 228), outline=INK, width=3)
        d.rectangle((bx1 - 58, gy - 12, bx1 - 14, gy - 4), fill=(234, 179, 8))
    elif show_bus == "retreat":
        # Shrinking bus rear with glowing twin red taillights!
        d.rounded_rectangle((int(w * 0.56), gy - 54, int(w * 0.72), gy), radius=6, fill=(44, 50, 66), outline=INK, width=2)
        d.ellipse((int(w * 0.58), gy - 20, int(w * 0.61), gy - 10), fill=(239, 68, 68))
        d.ellipse((int(w * 0.67), gy - 20, int(w * 0.70), gy - 10), fill=(239, 68, 68))

    # Bolted metal bus-stop signpost (on LEFT when front bus is on right so LED stays 100% clear!)
    if stop_sign:
        px = int(w * (0.24 if (sunrise or show_bus == "front") else 0.72))
        d.rectangle((px - 3, int(h * 0.24), px + 3, gy), fill=(96, 104, 118), outline=INK, width=1)
        box_w = int(w * 0.44)
        bg_c = (244, 214, 172) if sunrise else ((248, 246, 240) if mood == "warm" else (30, 34, 46))
        fg_c = INK if (sunrise or mood == "warm") else (248, 113, 113)
        d.rounded_rectangle((px - box_w // 2, int(h * 0.21), px + box_w // 2, int(h * 0.30)), radius=6, fill=bg_c, outline=INK, width=3)
        _fit_txt(d, px, int(h * 0.24), stop_sign, F_DIN, int(h * 0.025), box_w - 16, fg_c)
        if sub_sign:
            _fit_txt(d, px, int(h * 0.278), sub_sign, F_DIN, int(h * 0.020), box_w - 16, INK if (sunrise or mood == "warm") else (238, 242, 248))

    return {"gy": gy}


# ---------------------------------------------------------------------------
# Characters (Style 1 Ink Stickman ZERO mouth vs Style 2 Bullet-Torso w/ Mouth)
# ---------------------------------------------------------------------------
def draw_actor(img, cx, gy, role="him", style=1, pose="stand", expr="neutral", facing=1,
               scarf=(59, 130, 246), bow=(225, 73, 87), bags=False, phone=False, talk=False, sweat=False, scale=1.0):
    d = ImageDraw.Draw(img, "RGBA")
    s = scale * (img.height / 640.0)
    f = 1 if facing >= 0 else -1
    hr = int(20 * s) if role != "her" else int(18 * s)
    lw = max(2, int(3.8 * s))
    sit = pose.startswith("sit")
    hip_y = gy - int((38 if sit else 64) * s)
    tor_h = int((38 if role == "her" else 42) * s)
    sh_y = hip_y - tor_h
    hd_y = sh_y - hr + (int(4 * s) if style == 2 else -int(2 * s))

    # Legs
    if sit:
        d.line([(cx - 4 * f, hip_y), (cx + f * int(22 * s), hip_y + 2), (cx + f * int(24 * s), gy - 2)], fill=INK, width=lw)
        d.line([(cx + 4 * f, hip_y), (cx + f * int(16 * s), hip_y + 4), (cx + f * int(18 * s), gy - 2)], fill=INK, width=lw)
    elif pose == "walk":
        d.line([(cx, hip_y), (cx + f * int(16 * s), gy - 2)], fill=INK, width=lw)
        d.line([(cx, hip_y), (cx - f * int(16 * s), gy - 2)], fill=INK, width=lw)
    else:
        d.line([(cx - int(6 * s), hip_y), (cx - int(8 * s), gy - 2)], fill=INK, width=lw)
        d.line([(cx + int(6 * s), hip_y), (cx + int(8 * s), gy - 2)], fill=INK, width=lw)

    # Torso (textured cardigan / rose A-line dress / mustard commuter vest)
    if role == "her":
        d.polygon([(cx - int(11 * s), sh_y + 2), (cx + int(11 * s), sh_y + 2), (cx + int(20 * s), hip_y + int(10 * s)), (cx - int(20 * s), hip_y + int(10 * s))],
                  fill=(217, 107, 120) if style == 1 else (200, 66, 82), outline=INK, width=max(2, int(2.6 * s)))
    elif role == "commuter":
        d.rounded_rectangle((cx - int(15 * s), sh_y, cx + int(15 * s), hip_y + 4), radius=int(10 * s), fill=(232, 184, 32), outline=INK, width=max(2, int(2.6 * s)))
        d.line([(cx - int(12 * s), sh_y + int(16 * s)), (cx + int(12 * s), sh_y + int(16 * s))], fill=(248, 250, 252), width=3)
    else:
        tcol = (61, 75, 94) if style == 1 else (37, 88, 158)
        d.rounded_rectangle((cx - int(15 * s), sh_y, cx + int(15 * s), hip_y + 4), radius=int(10 * s), fill=tcol, outline=INK, width=max(2, int(2.6 * s)))

    # Arms + props (bags / phone / reach cord!)
    hx, hy = cx + f * int(26 * s), sh_y + int(24 * s)
    if pose in ("reach", "point"):
        hx, hy = cx + f * int(34 * s), sh_y - int(14 * s)
    elif pose == "wave":
        hx, hy = cx + f * int(28 * s), sh_y - int(12 * s)
    d.line([(cx - f * int(10 * s), sh_y + int(8 * s)), (cx - f * int(18 * s), sh_y + int(32 * s))], fill=INK, width=lw)
    d.line([(cx + f * int(10 * s), sh_y + int(8 * s)), (hx, hy)], fill=INK, width=lw)
    if style == 2:
        d.ellipse((hx - 4, hy - 4, hx + 4, hy + 4), fill=INK)

    if bags:
        d.rounded_rectangle((cx + f * int(10 * s), hip_y - int(12 * s), cx + f * int(32 * s), hip_y + int(14 * s)), radius=3, fill=(186, 150, 112), outline=INK, width=2)
    if phone:
        d.rounded_rectangle((hx - 3, hy - 8, hx + 5, hy + 5), radius=2, fill=(238, 246, 255), outline=INK, width=1)

    # Head (#F7F5F0 warm off-white)
    d.ellipse((cx - hr, hd_y - hr, cx + hr, hd_y + hr), fill=(247, 245, 240), outline=INK, width=max(2, int(2.8 * s)))
    ex = cx + f * int(3 * s)
    if expr == "smile":
        for ox in (-int(6 * s), int(6 * s)):
            d.arc((ex + ox - 4, hd_y - 4, ex + ox + 4, hd_y + 4), 195, 345, fill=INK, width=2)
    elif expr == "shock":
        for ox in (-int(6 * s), int(6 * s)):
            d.ellipse((ex + ox - 5, hd_y - 5, ex + ox + 5, hd_y + 5), fill=(255, 255, 255), outline=INK, width=2)
            d.ellipse((ex + ox - 1.5, hd_y - 1.5, ex + ox + 1.5, hd_y + 1.5), fill=INK)
    else:
        for ox in (-int(6 * s), int(6 * s)):
            d.ellipse((ex + ox - 2.5, hd_y - 3, ex + ox + 2.5, hd_y + 3), fill=INK)
    # Style 2 ONLY: mouths for narrated/quoted acting; Style 1 STRICT ZERO MOUTH!
    if style == 2 and (talk or expr == "shock"):
        d.ellipse((ex - 4, hd_y + int(7 * s), ex + 4, hd_y + int(13 * s)), fill=INK)
    if sweat and style == 2:
        d.ellipse((cx + hr - 2, hd_y - 6, cx + hr + 6, hd_y + 4), fill=(56, 189, 248), outline=INK, width=1)

    # Immutable accessories: BLUE SCARF / RED BOW / FLAT CAP
    if role == "him":
        d.line([(cx - f * int(6 * s), sh_y + 2), (cx - f * int(28 * s), sh_y + int(22 * s))], fill=INK, width=max(5, int(9 * s)))
        d.line([(cx - f * int(6 * s), sh_y + 2), (cx - f * int(28 * s), sh_y + int(22 * s))], fill=scarf, width=max(3, int(6 * s)))
        d.rounded_rectangle((cx - int(14 * s), sh_y - 3, cx + int(14 * s), sh_y + int(8 * s)), radius=4, fill=scarf, outline=INK, width=2)
    elif role == "her":
        bx, by = cx - f * int(8 * s), hd_y - hr + 2
        d.polygon([(bx, by), (bx - 11, by - 7), (bx - 12, by + 5)], fill=bow, outline=INK, width=2)
        d.polygon([(bx, by), (bx + 11, by - 7), (bx + 12, by + 5)], fill=bow, outline=INK, width=2)
        d.ellipse((bx - 4, by - 4, bx + 4, by + 4), fill=bow, outline=INK, width=1)
    else:
        d.chord((cx - hr, hd_y - hr - 4, cx + hr, hd_y - hr + 12), 180, 360, fill=(51, 65, 85), outline=INK, width=2)
        d.line([(cx - hr, hd_y - hr + 4), (cx + hr + 8, hd_y - hr + 4)], fill=INK, width=3)


def draw_bubble(img, cx, cy, text, who="him"):
    w, h = img.size
    d = ImageDraw.Draw(img, "RGBA")
    fill = (238, 246, 255) if who == "him" else ((255, 241, 242) if who == "her" else (241, 245, 249))
    bdr = (59, 130, 246) if who == "him" else ((217, 72, 87) if who == "her" else (100, 116, 139))
    ft = _f(F_SANS, max(11, int(h * 0.025)))
    bb = d.textbbox((0, 0), text, font=ft)
    bw = min(int(w * 0.84), (bb[2] - bb[0]) + 22)
    bh = int(h * 0.056)
    d.rounded_rectangle((cx - bw // 2, cy - bh // 2, cx + bw // 2, cy + bh // 2), radius=10, fill=fill, outline=bdr, width=2)
    _fit_txt(d, cx, cy, text, F_SANS, int(h * 0.024), bw - 14, INK)


def draw_s1_sub(img, text, dark=True):
    w, h = img.size
    d = ImageDraw.Draw(img, "RGBA")
    _fit_txt(d, w * 0.5, h * 0.82, text, F_CAP, int(h * 0.030), int(w * 0.90),
             (255, 255, 255) if dark else (24, 28, 38), sw=3, sf=INK if dark else (255, 248, 240))


def draw_s2_cap(img, word):
    w, h = img.size
    d = ImageDraw.Draw(img, "RGBA")
    _fit_txt(d, w * 0.5, h * 0.703, word, F_CAP, int(h * 0.044), int(w * 0.86), (255, 255, 255), sw=4, sf=(0, 0, 0))


# ---------------------------------------------------------------------------
# Render Style 1 (18 Shots) & Style 2 (17 Shots) Panels
# ---------------------------------------------------------------------------
def render_s1_panel(idx, pw=360, ph=640):
    img = Image.new("RGBA", (pw, ph), (28, 32, 44, 255))
    d = ImageDraw.Draw(img, "RGBA")
    SC_B, SC_M, SC_F, SC_S = (59, 130, 246), (123, 150, 180), (96, 123, 156), (37, 99, 235)
    BW_B, BW_M = (225, 73, 87), (184, 83, 94)

    if idx == 1:
        st = draw_bus_stop_exterior(img, "night", "NO RETURN BUSES", "HOME: 40 MILES", show_bus="retreat")
        draw_actor(img, int(pw * 0.36), st["gy"], "him", 1, "stand", "neutral", 1, scarf=SC_F)
    elif idx == 2:
        st = draw_bus_stop_exterior(img, "warm", "STOP 0 • 0 MIN", "CITY CENTER", show_bus="front", bus_led="ROUTE 9 • HER DIRECTION")
        draw_actor(img, int(pw * 0.28), st["gy"], "him", 1, "walk", "smile", 1, scarf=SC_B)
        draw_actor(img, int(pw * 0.84), st["gy"], "her", 1, "wave", "smile", -1, bow=BW_B)
    elif idx == 3:
        st = draw_bus_interior(img, "warm", "ROUTE 9 • HER DIRECTION")
        draw_actor(img, st["him_x"], st["gy"], "him", 1, "sit", "smile", 1, scarf=SC_B)
        draw_actor(img, st["her_x"], st["gy"], "her", 1, "sit", "smile", -1, bow=BW_B)
        draw_bubble(img, int(pw * 0.34), int(ph * 0.42), "Where are we headed?", "him")
        draw_bubble(img, int(pw * 0.72), int(ph * 0.33), "Just ride.", "her")
    elif idx == 4:
        st = draw_bus_interior(img, "lavender", "STOP 1", open_door=True)
        draw_actor(img, st["him_x"] + 22, st["gy"], "him", 1, "sit", "neutral", 1, scarf=SC_B)
        draw_actor(img, st["her_x"] + 16, st["gy"], "her", 1, "sit", "neutral", 1, bow=BW_B, phone=True)
        draw_bubble(img, int(pw * 0.46), int(ph * 0.38), "Look what happened-", "him")
    elif idx == 5:
        st = draw_bus_interior(img, "lavender", "STOP 1", open_door=True, outside_sign="HOME: 5 MIN / FARE: $2")
        draw_actor(img, st["him_x"] + 24, st["gy"], "him", 1, "sit", "neutral", 1, scarf=SC_B)
        draw_actor(img, st["her_x"] + 16, st["gy"], "her", 1, "sit", "neutral", 1, bow=BW_B, phone=True)
        draw_bubble(img, int(pw * 0.64), int(ph * 0.35), "You're too sensitive.", "her")
        draw_bubble(img, int(pw * 0.66), int(ph * 0.43), "Not a big deal.", "her")
    elif idx == 6:
        st = draw_bus_interior(img, "lavender", "STOP 1", open_door=True, outside_sign="5 MIN WALK / $2")
        draw_actor(img, st["pole_x"] + 46, st["gy"], "him", 1, "reach", "neutral", -1, scarf=SC_M)
        draw_actor(img, st["her_x"] + 18, st["gy"], "her", 1, "sit", "neutral", 1, bow=BW_B, phone=True)
        _fit_txt(d, pw * 0.64, ph * 0.30, "Maybe she's just tired.", F_ITAL, 17, int(pw * 0.60), (30, 36, 52))
        draw_s1_sub(img, "The first stop was five minutes home.", dark=False)
    elif idx == 7:
        st = draw_bus_interior(img, "grey", "STOP 2")
        draw_actor(img, st["him_x"], st["gy"], "him", 1, "sit", "neutral", 1, scarf=SC_M, bags=True, phone=True)
        draw_actor(img, st["her_x"], st["gy"], "her", 1, "sit", "neutral", 1, bow=BW_M, phone=True)
        draw_bubble(img, int(pw * 0.44), int(ph * 0.36), "Dinner tonight? (Declined)", "friend")
    elif idx == 8:
        st = draw_bus_interior(img, "grey", "STOP 2", open_door=True, outside_sign="HOME: 1 HR / FARE: $25")
        draw_actor(img, st["him_x"] + 24, st["gy"], "him", 1, "sit", "neutral", 1, scarf=SC_F, bags=True)
        draw_actor(img, st["her_x"] + 16, st["gy"], "her", 1, "sit", "neutral", 1, bow=BW_M, phone=True)
        draw_bubble(img, int(pw * 0.56), int(ph * 0.34), "Sorry I missed dinner.", "him")
        draw_bubble(img, int(pw * 0.64), int(ph * 0.42), "I never asked you to.", "her")
    elif idx == 9:
        st = draw_bus_interior(img, "grey", "STOP 2 -> HIGHWAY EXPRESS", seats_gap=1.1)
        draw_actor(img, st["him_x"], st["gy"], "him", 1, "reach", "neutral", 1, scarf=SC_F)
        draw_actor(img, st["her_x"], st["gy"], "her", 1, "sit", "neutral", 1, bow=BW_M, phone=True)
        _fit_txt(d, pw * 0.5, ph * 0.35, "She'll change. We're halfway.", F_ITAL, 17, int(pw * 0.82), (32, 36, 46))
    elif idx == 10:
        st = draw_bus_interior(img, "night", "STOP 3 • OUTSKIRTS", open_door=True, outside_sign="LAST RETURN / 15 MILES", night_glow=True)
        draw_actor(img, int(pw * 0.54), st["gy"], "him", 1, "stand", "neutral", -1, scarf=SC_F)
    elif idx == 11:
        st = draw_bus_interior(img, "night", "STOP 3 • OUTSKIRTS", open_door=True, outside_sign="LAST RETURN / 15 MILES", night_glow=True)
        draw_actor(img, st["pole_x"] + 40, st["gy"], "him", 1, "reach", "neutral", -1, scarf=SC_F, scale=1.12)
        _fit_txt(d, pw * 0.58, ph * 0.34, "I should get off now.", F_ITAL, 18, int(pw * 0.72), (240, 246, 255))
    elif idx == 12:
        st = draw_bus_interior(img, "night", "STOP 3 • OUTSKIRTS", seats_gap=1.1)
        draw_actor(img, st["him_x"], st["gy"], "him", 1, "sit", "neutral", 1, scarf=SC_F)
        draw_actor(img, st["her_x"], st["gy"], "her", 1, "sit", "neutral", 1, bow=BW_M, phone=True)
        d.rounded_rectangle((int(pw * 0.28), int(ph * 0.56), int(pw * 0.52), int(ph * 0.62)), radius=4, fill=(238, 206, 124), outline=INK, width=2)
        _txt(d, pw * 0.40, ph * 0.59, "2 YEARS", _f(F_DIN, 16), INK)
        _fit_txt(d, pw * 0.5, ph * 0.35, "I've given too much to quit...", F_ITAL, 17, int(pw * 0.84), (240, 246, 255))
    elif idx == 13:
        st = draw_bus_interior(img, "night", "TERMINUS NEXT", seats_gap=1.0)
        draw_actor(img, st["him_x"], st["gy"], "him", 1, "sit", "neutral", 1, scarf=SC_F)
        draw_s1_sub(img, "So he rode past every cue.", dark=True)
    elif idx == 14:
        st = draw_bus_stop_exterior(img, "night", "TERMINUS", "END OF LINE", golden_right=True)
        draw_actor(img, int(pw * 0.28), st["gy"], "him", 1, "stand", "neutral", 1, scarf=SC_F)
        draw_actor(img, int(pw * 0.78), st["gy"], "her", 1, "walk", "smile", 1, bow=BW_B)
    elif idx == 15:
        st = draw_bus_stop_exterior(img, "night", "NO RETURN BUSES", "", show_bus="retreat")
        draw_actor(img, int(pw * 0.48), st["gy"], "him", 1, "stand", "neutral", 1, scarf=SC_F, phone=True, scale=1.15)
        d.rounded_rectangle((int(pw * 0.10), int(ph * 0.34), int(pw * 0.90), int(ph * 0.43)), radius=8, fill=(22, 26, 36, 225), outline=(96, 165, 250), width=2)
        _fit_txt(d, pw * 0.5, ph * 0.385, "I just didn't want to start over.", F_SANS, 16, int(pw * 0.74), (232, 242, 255))
    elif idx == 16:
        st = draw_bus_stop_exterior(img, "night", "NO RETURN BUSES", "HOME: 40 MILES")
        draw_actor(img, int(pw * 0.44), st["gy"], "him", 1, "walk", "neutral", -1, scarf=SC_F)
    elif idx == 17:
        st = draw_bus_stop_exterior(img, "sunrise", "39 MI -> 38 MI", "", sunrise=True)
        draw_actor(img, int(pw * 0.50), st["gy"], "him", 1, "walk", "smile", 1, scarf=SC_S)
        draw_s1_sub(img, "The longer you spend on the wrong bus,", dark=False)
        _fit_txt(d, pw * 0.5, ph * 0.865, "the costlier the trip home.", F_CAP, int(ph * 0.028), int(pw * 0.88), (24, 28, 38), sw=3, sf=(255, 248, 240))
    else:
        st = draw_bus_stop_exterior(img, "sunrise", "HOME", "KEEP WALKING", sunrise=True)
        draw_actor(img, int(pw * 0.62), st["gy"], "him", 1, "walk", "smile", 1, scarf=SC_S)
        draw_s1_sub(img, "Which stop are you ignoring right now?", dark=False)

    return img.convert("RGB")


def render_s2_panel(idx, pw=360, ph=640):
    img = Image.new("RGBA", (pw, ph), (28, 32, 44, 255))
    d = ImageDraw.Draw(img, "RGBA")
    SC_B, SC_M, SC_F, SC_S = (59, 130, 246), (123, 150, 180), (96, 123, 156), (37, 99, 235)
    BW_B, BW_M = (225, 73, 87), (184, 83, 94)

    if idx == 1:
        st = draw_bus_stop_exterior(img, "warm", "STOP 0 • 0 MIN", "FLY-THROUGH", show_bus="front", bus_led="ROUTE 9 • HER DIRECTION")
        draw_actor(img, int(pw * 0.28), st["gy"], "him", 2, "walk", "shock", 1, scarf=SC_B)
        draw_actor(img, int(pw * 0.84), st["gy"], "her", 2, "wave", "smile", -1, bow=BW_B)
        draw_s2_cap(img, "wrong bus")
    elif idx == 2:
        st = draw_bus_interior(img, "warm", "STOP 1")
        draw_actor(img, st["him_x"], st["gy"], "him", 2, "sit", "neutral", 1, scarf=SC_B)
        draw_actor(img, st["her_x"], st["gy"], "her", 2, "sit", "smile", -1, bow=BW_B, phone=True, talk=True)
        draw_s2_cap(img, "sensitive.")
    elif idx == 3:
        st = draw_bus_interior(img, "lavender", "STOP 1", open_door=True, outside_sign="HOME: 5 MIN / FARE: $2")
        draw_actor(img, st["him_x"] + 22, st["gy"], "him", 2, "sit", "neutral", 1, scarf=SC_B)
        draw_actor(img, st["her_x"] + 16, st["gy"], "her", 2, "sit", "neutral", 1, bow=BW_B, phone=True)
        draw_s2_cap(img, "five minutes.")
    elif idx == 4:
        st = draw_bus_interior(img, "grey", "STOP 2")
        draw_actor(img, st["him_x"], st["gy"], "him", 2, "sit", "neutral", 1, scarf=SC_M, bags=True, phone=True)
        draw_actor(img, st["her_x"], st["gy"], "her", 2, "sit", "neutral", 1, bow=BW_M, phone=True)
        draw_s2_cap(img, "her bags")
    elif idx == 5:
        st = draw_bus_interior(img, "grey", "STOP 2", open_door=True, outside_sign="HOME: 1 HR / FARE: $25")
        draw_actor(img, st["him_x"] + 22, st["gy"], "him", 2, "sit", "neutral", 1, scarf=SC_F, bags=True)
        draw_actor(img, st["her_x"] + 16, st["gy"], "her", 2, "sit", "neutral", -1, bow=BW_M, talk=True)
        draw_s2_cap(img, "One hour.")
    elif idx == 6:
        st = draw_bus_interior(img, "grey", "PULL CORD TO EXIT")
        draw_actor(img, int(pw * 0.32), st["gy"], "commuter", 2, "point", "shock", 1, talk=True, scale=1.18)
        draw_actor(img, int(pw * 0.72), st["gy"], "him", 2, "sit", "shock", -1, scarf=SC_F)
        draw_s2_cap(img, "pull the cord!")
    elif idx == 7:
        st = draw_bus_interior(img, "night", "STOP 3 • OUTSKIRTS", open_door=True, outside_sign="LAST RETURN / 15 MILES", night_glow=True)
        draw_actor(img, st["pole_x"] + 46, st["gy"], "him", 2, "reach", "shock", -1, scarf=SC_F, sweat=True, scale=1.12)
        d.rounded_rectangle((int(pw * 0.56), int(ph * 0.56), int(pw * 0.80), int(ph * 0.62)), radius=4, fill=(238, 206, 124), outline=INK, width=2)
        _txt(d, pw * 0.68, ph * 0.59, "2 YEARS", _f(F_DIN, 15), INK)
        draw_s2_cap(img, "two years.")
    elif idx == 8:
        st = draw_bus_interior(img, "night", "TERMINUS NEXT")
        draw_actor(img, int(pw * 0.50), st["gy"], "him", 2, "stand", "neutral", 1, scarf=SC_F)
        draw_s2_cap(img, "lets go.")
    elif idx == 9:
        st = draw_bus_interior(img, "night", "5 MIN -> 1 HR -> 15 MI", seats_gap=0.8)
        draw_actor(img, st["him_x"], st["gy"], "him", 2, "sit", "shock", 1, scarf=SC_F)
        draw_s2_cap(img, "fifteen miles")
    elif idx == 10:
        st = draw_bus_stop_exterior(img, "night", "NO RETURN BUSES", "END OF LINE", golden_right=True)
        draw_actor(img, int(pw * 0.28), st["gy"], "him", 2, "stand", "shock", 1, scarf=SC_F)
        draw_actor(img, int(pw * 0.78), st["gy"], "her", 2, "walk", "smile", 1, bow=BW_B)
        draw_s2_cap(img, "No return")
    elif idx == 11:
        st = draw_bus_stop_exterior(img, "night", "HER DIRECTION", "NO RETURN BUSES", show_bus="retreat")
        draw_actor(img, int(pw * 0.44), st["gy"], "him", 2, "stand", "shock", 1, scarf=SC_F, scale=1.18)
        draw_s2_cap(img, "Well,")
    elif idx == 12:
        # Literal 3D Mechanism #1: Elevated Highway Fork!
        img.paste(_grad(pw, ph, (26, 32, 48), (46, 54, 72)), (0, 0))
        d = ImageDraw.Draw(img, "RGBA")
        # Diverging fork roads
        d.polygon([(int(pw * 0.40), ph), (int(pw * 0.60), ph), (int(pw * 0.30), int(ph * 0.38)), (int(pw * 0.14), int(ph * 0.38))], fill=(62, 68, 82), outline=INK, width=2)
        d.polygon([(int(pw * 0.42), ph), (int(pw * 0.62), ph), (int(pw * 0.90), int(ph * 0.38)), (int(pw * 0.72), int(ph * 0.38))], fill=(88, 94, 110), outline=INK, width=2)
        # Overhead gantry signs
        d.rounded_rectangle((int(pw * 0.06), int(ph * 0.20), int(pw * 0.46), int(ph * 0.29)), radius=5, fill=(44, 52, 68), outline=INK, width=2)
        _fit_txt(d, pw * 0.26, ph * 0.245, "<- HIS HOME", F_DIN, 18, int(pw * 0.36), (186, 198, 214))
        d.rounded_rectangle((int(pw * 0.54), int(ph * 0.20), int(pw * 0.94), int(ph * 0.29)), radius=5, fill=(245, 176, 65), outline=INK, width=2)
        _fit_txt(d, pw * 0.74, ph * 0.245, "HER ROUTE ->", F_DIN, 18, int(pw * 0.36), INK)
        # City bus steering firmly onto HER ROUTE right!
        d.rounded_rectangle((int(pw * 0.62), int(ph * 0.48), int(pw * 0.84), int(ph * 0.60)), radius=8, fill=(240, 178, 198), outline=INK, width=3)
        draw_s2_cap(img, "her stop,")
    elif idx == 13:
        # Literal 3D Mechanism #2: Physically Sliding Mileposts (5 MI -> 15 MI -> 40 MI)!
        st = draw_bus_stop_exterior(img, "night", "", "")
        for mx, ml, sc in ((0.20, "5 MI", 1.0), (0.50, "15 MI", 1.05), (0.80, "40 MI", 1.12)):
            px = int(pw * mx)
            d.rectangle((px - 3, int(ph * 0.44), px + 3, st["gy"]), fill=(150, 158, 170))
            d.rounded_rectangle((px - 34, int(ph * 0.38), px + 34, int(ph * 0.47)), radius=5, fill=(22, 128, 86), outline=INK, width=2)
            _txt(d, px, ph * 0.425, ml, _f(F_DIN, 18), (255, 255, 255))
        _arrow(d, int(pw * 0.28), int(ph * 0.34), int(pw * 0.74), (56, 189, 248), w=4)
        draw_s2_cap(img, "farther out.")
    elif idx == 14:
        # Literal 3D Mechanism #3: Dashboard Return-Fare Meter ($2 -> $25 -> -- SPARKS)!
        img.paste(_grad(pw, ph, (30, 36, 48), (18, 22, 30)), (0, 0))
        d = ImageDraw.Draw(img, "RGBA")
        d.rounded_rectangle((int(pw * 0.12), int(ph * 0.24), int(pw * 0.88), int(ph * 0.56)), radius=14, fill=(44, 52, 66), outline=INK, width=4)
        _fit_txt(d, pw * 0.5, ph * 0.29, "RETURN FARE METER", F_DIN, 18, int(pw * 0.68), (210, 218, 230))
        d.rounded_rectangle((int(pw * 0.18), int(ph * 0.34), int(pw * 0.82), int(ph * 0.50)), radius=8, fill=(14, 16, 22), outline=INK, width=3)
        _fit_txt(d, pw * 0.5, ph * 0.42, "$2 -> $25 -> --", F_DIN, 34, int(pw * 0.60), (251, 191, 36))
        # Crisp spark burst
        for k in range(12):
            ang = k * math.tau / 12
            d.line([(pw * 0.76, ph * 0.42), (pw * 0.76 + math.cos(ang) * 32, ph * 0.42 + math.sin(ang) * 32)], fill=(254, 240, 138), width=3)
        draw_s2_cap(img, "dies dark.")
    elif idx == 15:
        # Literal 3D Mechanism #4: Sunk Cost 2 YEARS Weight Scale!
        st = draw_bus_stop_exterior(img, "night", "", "")
        # Balance beam tipping left under 2 YEARS tag
        d.polygon([(pw * 0.5, ph * 0.58), (pw * 0.42, st["gy"]), (pw * 0.58, st["gy"])], fill=(96, 104, 118), outline=INK, width=2)
        d.line([(pw * 0.18, ph * 0.58), (pw * 0.82, ph * 0.46)], fill=(212, 166, 68), width=6)
        d.rounded_rectangle((int(pw * 0.10), int(ph * 0.47), int(pw * 0.36), int(ph * 0.57)), radius=5, fill=(238, 206, 124), outline=INK, width=3)
        _txt(d, pw * 0.23, ph * 0.52, "2 YEARS", _f(F_DIN, 18), INK)
        d.rounded_rectangle((int(pw * 0.68), int(ph * 0.37), int(pw * 0.90), int(ph * 0.45)), radius=5, fill=SC_F, outline=INK, width=2)
        _txt(d, pw * 0.79, ph * 0.41, "PEACE", _f(F_DIN, 16), (255, 255, 255))
        draw_s2_cap(img, "Sunk cost")
    elif idx == 16:
        st = draw_bus_stop_exterior(img, "sunrise", "39 MI -> 38 MI", "", sunrise=True)
        draw_actor(img, int(pw * 0.48), st["gy"], "him", 2, "walk", "smile", 1, scarf=SC_S)
        draw_s2_cap(img, "walk back.")
    elif idx == 17:
        st = draw_bus_stop_exterior(img, "sunrise", "HOME", "LOOP TO F0", show_bus="retreat", sunrise=True)
        draw_actor(img, int(pw * 0.62), st["gy"], "him", 2, "walk", "smile", 1, scarf=SC_S)
        draw_s2_cap(img, "home.")
    else:
        # Card 18: Style 2 Production Spec Summary Tile
        img.paste(_grad(pw, ph, (24, 30, 44), (16, 20, 30)), (0, 0))
        d = ImageDraw.Draw(img, "RGBA")
        _fit_txt(d, pw * 0.5, ph * 0.16, "STYLE 2 LOCK", F_DIN, 28, int(pw * 0.86), (251, 191, 36))
        lines = [
            "02-flat-stickmen-in-3d",
            "17 shots • 60.0s • 30 FPS",
            "9.73s opening fly-through",
            "87.3% moving 3D camera",
            "14f day->night dissolve",
            "ElevenLabs Liam (203 words)",
            "16-20 public-transit props/set",
            "Montserrat 70.3% captions",
            "Seamless loop on 'home.'",
        ]
        for k, ln in enumerate(lines):
            _fit_txt(d, pw * 0.5, ph * (0.28 + k * 0.068), ln, F_SANS, 18, int(pw * 0.86), (236, 242, 250))

    return img.convert("RGB")


def build_grid(title, labels, render_fn, out_path):
    cols, rows = 6, 3
    pw, ph = 360, 640
    head_h = 84
    sheet = Image.new("RGB", (cols * pw, head_h + rows * ph), (16, 18, 24))
    sd = ImageDraw.Draw(sheet)
    _txt(sd, (cols * pw) * 0.5, head_h * 0.5, title, _f(F_DIN, 42), (248, 244, 232))
    for i in range(18):
        p = render_fn(i + 1, pw, ph)
        gx, gy = (i % cols) * pw, head_h + (i // cols) * ph
        sheet.paste(p, (gx, gy))
        sd.rectangle((gx, gy, gx + pw, gy + 32), fill=(16, 18, 24))
        sd.rectangle((gx, gy, gx + pw - 1, gy + ph - 1), outline=(56, 62, 76), width=2)
        sd.text((gx + 10, gy + 7), labels[i], font=_f(F_DIN, 18), fill=(251, 191, 36))
    sheet.save(out_path)
    print(f"Saved {out_path} ({sheet.size})")


def build_hero_closeup(out_path):
    pw, ph = 540, 960
    head_h = 84
    sheet = Image.new("RGB", (4 * pw, head_h + ph), (16, 18, 24))
    sd = ImageDraw.Draw(sheet)
    _txt(sd, (2 * pw), head_h * 0.5, "OVERLOOKED PUBLIC-TRANSIT DETAILS — HERO STORYBOARD CLOSE-UPS", _f(F_DIN, 38), (248, 244, 232))
    picks = [
        ("S1 SH-03: Bus Interior (Moquette, Straps, Yellow Line)", lambda: render_s1_panel(3, pw, ph)),
        ("S1 SH-06: Red STOP Button, Pull-Cord & 5 MIN Curb", lambda: render_s1_panel(6, pw, ph)),
        ("S2 SH-03: Commuter 'Pull the cord!' + Pull-Cord", lambda: render_s2_panel(6, pw, ph)),
        ("S2 SH-07c: Dashboard Fare Meter ($2 -> $25 -> --)", lambda: render_s2_panel(14, pw, ph)),
    ]
    for i, (lbl, fn) in enumerate(picks):
        p = fn()
        gx = i * pw
        sheet.paste(p, (gx, head_h))
        sd.rectangle((gx, head_h, gx + pw, head_h + 42), fill=(16, 18, 24))
        _fit_txt(sd, gx + pw * 0.5, head_h + 21, lbl, F_DIN, 20, pw - 20, (251, 191, 36))
        sd.rectangle((gx, head_h, gx + pw - 1, head_h + ph - 1), outline=(72, 78, 92), width=3)
    sheet.save(out_path)
    print(f"Saved {out_path} ({sheet.size})")


def main():
    s1_labels = [
        "SH-01 (0.0-2.8s) Hook: 40 Mi", "SH-02 (2.8-5.2s) Stop 0 Rewind", "SH-03 (5.2-8.2s) Warm Ride",
        "SH-04 (8.2-10.6s) Stop 1 Brush", "SH-05 (10.6-13.6s) Too Sensitive", "SH-06 (13.6-16.2s) 5 Min Missed",
        "SH-07 (16.2-18.8s) Bags/Friends", "SH-08 (18.8-21.6s) 1 Hr Walk", "SH-09 (21.6-24.6s) Express Gap",
        "SH-10 (24.6-27.2s) Stop 3 Dusk", "SH-11 (27.2-30.0s) Stop Cord", "SH-12 (30.0-32.8s) 2 Years Tag",
        "SH-13 (32.8-35.0s) Doors Slam", "SH-14 (35.0-37.6s) Her Street", "SH-15 (37.6-42.2s) Unsent 1.5s",
        "SH-16 (42.2-44.8s) 40 Mi Pivot", "SH-17 (44.8-49.0s) Dawn Walk", "SH-18 (49.0-52.0s) Outro HOME",
    ]
    s2_labels = [
        "SH-01 (0.0-9.7s) Fly-Through", "SH-02a (9.7-13.3s) Sensitive", "SH-02b (13.3-15.3s) 5 Min Sign",
        "SH-02c (15.3-18.3s) Bags/Dinner", "SH-02d (18.3-20.9s) 1 Hr Sign", "SH-03 (20.9-23.8s) Pull Cord!",
        "SH-04 (23.8-29.1s) 14f Night", "SH-05a (29.1-30.3s) Lets Go", "SH-05b (30.3-34.4s) 15 Mi Rush",
        "SH-05c (34.4-37.1s) Her Stop", "SH-06 (37.1-40.9s) Pivot Well", "SH-07a (40.9-43.9s) Road Fork",
        "SH-07b (43.9-46.2s) Mileposts", "SH-07c (46.2-50.1s) Fare Meter", "SH-07d (50.1-53.0s) 2 Yrs Scale",
        "SH-08a (53.0-55.7s) Sunrise", "SH-08b (55.7-60.0s) Loop Home", "STYLE 2 PRODUCTION LOCK",
    ]
    build_grid("WRONG BUS — STYLE 1 VISUAL STORYBOARD (01-ink-stickman • 18 SHOTS • SILENT 52.0s)", s1_labels, render_s1_panel, S1_OUT)
    build_grid("WRONG BUS — STYLE 2 VISUAL STORYBOARD (02-flat-stickmen-in-3d • 17 SHOTS • NARRATED 60.0s)", s2_labels, render_s2_panel, S2_OUT)
    build_hero_closeup(HERO_OUT)

    # Copy all 3 PNGs into active artifact directory for clean inline embedding!
    os.makedirs(ART_DIR, exist_ok=True)
    for src in (S1_OUT, S2_OUT, HERO_OUT):
        dst = os.path.join(ART_DIR, os.path.basename(src))
        shutil.copy2(src, dst)
        print(f"Copied to artifacts -> {dst}")


if __name__ == "__main__":
    main()
