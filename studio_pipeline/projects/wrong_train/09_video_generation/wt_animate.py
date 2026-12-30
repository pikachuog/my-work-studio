"""
WRONG TRAIN (PRJ-WRONG-TRAIN) — Full 18-Shot 52.0s Animated Film Renderer
Renders exact 1560 frames (1080x1920 @ 30 FPS) straight through an FFmpeg pipe (H.264, yuv420p, bt709)
with zero temp frame bloat, cached watercolor paper-grain backgrounds, smooth easing,
and complete animation across all 18 contiguous shots locked to 03_storyboard/storyboard.json.

Fixes queued preview note on SH-16-01: HIM's RIGHT hand grips the falling torn ribbon end directly!
"""

from __future__ import annotations

import math
import random
import subprocess
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

# Ensure local import of wt_renderer works cleanly
GEN_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(GEN_DIR))
import wt_renderer as wr  # noqa: E402

PROJECT_ROOT = GEN_DIR.parent
OUT_DIR = PROJECT_ROOT / "11_editor_assembly"
FPS = 30
TOTAL_SEC = 52.0
TOTAL_FRAMES = int(round(TOTAL_SEC * FPS))  # 1560 frames

# Use crisp 1xSS cached bg + 2x vector? Let's keep SS=1? No! Use SS=1.5?
# Actually wt_renderer runs SS=2 at 2160x3840; let's keep SS=2 for razor-sharp ink
# with cached backgrounds (which eliminates 70% of runtime) and fast resize!
W, H = wr.W, wr.H
SS = wr.SS


def clamp01(x: float) -> float:
    return 0.0 if x < 0.0 else (1.0 if x > 1.0 else x)


def smoothstep(t: float) -> float:
    t = clamp01(t)
    return t * t * (3.0 - 2.0 * t)


def ease_out_cubic(t: float) -> float:
    t = clamp01(t)
    return 1.0 - (1.0 - t) ** 3


def ease_in_out_cubic(t: float) -> float:
    t = clamp01(t)
    return 4 * t * t * t if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * clamp01(t)


def lerp_hex(c1: str, c2: str, t: float) -> str:
    r, g, b = wr.lerp_rgb(c1, c2, t)
    return f"#{r:02X}{g:02X}{b:02X}"


# ---------------------------------------------------------------------------
# Cached Watercolor Background Plates (computed ONCE instead of 1560 times!)
# ---------------------------------------------------------------------------
_BG_CACHE: Dict[str, Image.Image] = {}


def get_bg(key: str, top_hex: str, mid_hex: str, bot_hex: str, mid_stop: float = 0.55, vignette: float = 0.14) -> Image.Image:
    if key not in _BG_CACHE:
        _BG_CACHE[key] = wr.make_watercolor_bg(top_hex, mid_hex, bot_hex, mid_stop=mid_stop, vignette=vignette)
    return _BG_CACHE[key].copy()


def apply_camera_zoom(img: Image.Image, zoom: float, cx_frac: float = 0.5, cy_frac: float = 0.5) -> Image.Image:
    if abs(zoom - 1.0) < 1e-4:
        return img
    cw, ch = img.size
    nw = cw / zoom
    nh = ch / zoom
    x0 = max(0.0, min(cw - nw, cx_frac * cw - nw / 2.0))
    y0 = max(0.0, min(ch - nh, cy_frac * ch - nh / 2.0))
    return img.crop((x0, y0, x0 + nw, y0 + nh)).resize((cw, ch), Image.Resampling.BILINEAR)


def blend_images(a: Image.Image, b: Image.Image, alpha: float) -> Image.Image:
    alpha = clamp01(alpha)
    if alpha <= 0.001:
        return a
    if alpha >= 0.999:
        return b
    return Image.blend(a, b, alpha)


def draw_typing_dots(canvas: Image.Image, cx: float, cy: float, t: float, col: str = "#D94857", fill_c: str = "#FFF1F2") -> None:
    d = ImageDraw.Draw(canvas, "RGBA")
    wr.round_rect_outlined(d, (cx - 58, cy - 30, cx + 58, cy + 30), 26, fill=fill_c, outline=col, width=3.2)
    for i in range(3):
        phase = t * 5.6 - i * 0.7
        bob = math.sin(phase) * 5.5
        a = int(150 + 105 * (0.5 + 0.5 * math.sin(phase)))
        dx = cx + (i - 1) * 26
        dy = cy + bob
        r = 6.5
        d.ellipse([(dx - r) * SS, (dy - r) * SS, (dx + r) * SS, (dy + r) * SS], fill=wr.hex_rgba(col, a))


# ---------------------------------------------------------------------------
# Shot-by-Shot Live Render Functions (00:00.0 – 00:52.0)
# ---------------------------------------------------------------------------
def shot_01(t: float) -> Image.Image:
    """00:00.0–00:02.8: Hook flash-forward paradox (slow push-in + subtle wind + board flip)."""
    p = clamp01(t / 2.8)
    canvas = get_bg("env04_hook", "#161A24", "#232836", "#1A1E2A", mid_stop=0.52, vignette=0.22)
    flick = 0.25 + 0.04 * math.sin(t * 9.0)
    wr.draw_soft_radial_glow(canvas, 540, 260, 420, 320, "#D8E2F0", alpha_max=flick)
    d = ImageDraw.Draw(canvas, "RGBA")

    wr.round_rect_outlined(d, (110, 455, 970, 1295), 42, fill="#2A303E", outline=wr.OUTLINE, width=7)
    wr.round_rect_outlined(d, (335, 515, 745, 1290), 22, fill="#EDF2F7", outline=wr.OUTLINE, width=7)
    wr.thick_line(d, (365, 650), (365, 1180), 8, "#CBD5E1")
    wr.thick_line(d, (715, 650), (715, 1180), 8, "#CBD5E1")
    wr.round_rect_outlined(d, (348, 860, 384, 960), 6, fill="#334155", outline=wr.OUTLINE, width=4)
    d.rectangle([0, 1290 * SS, wr.RW, wr.RH], fill="#1D2230")
    d.line([(0, 1290 * SS), (wr.RW, 1290 * SS)], fill=wr.OUTLINE, width=int(6 * SS))
    wr.draw_soft_radial_glow(canvas, 540, 1340, 360, 110, "#D8E2F0", alpha_max=0.22)

    d = ImageDraw.Draw(canvas, "RGBA")
    wr.thick_line(d, (540, 0), (540, 115), 6, "#0F1219")
    d.polygon([(475 * SS, 115 * SS), (605 * SS, 115 * SS), (630 * SS, 162 * SS), (450 * SS, 162 * SS)], fill="#2D3342", outline=wr.OUTLINE, width=int(5 * SS))
    d.ellipse([485 * SS, 150 * SS, 595 * SS, 174 * SS], fill="#EDF2F7")

    board_txt = "RETURN: —— ——" if 0.22 < t < 0.36 else "RETURN: NO TRAINS"
    wr.draw_split_flap_board(canvas, 540, 330, board_txt, width_px=760, height_px=108, accent_bar="#E14957", font_size=44)

    d = ImageDraw.Draw(canvas, "RGBA")
    sway = math.sin(t * 2.2) * 8.0
    ribbon_pts = wr.bezier_points((370, 910), (210 + sway * 0.4, 1140), (160, 1485), (490, 1495), n=28)
    ribbon_pts += wr.bezier_points((490, 1495), (810, 1505), (900, 1345), (675, 1295), n=24)[1:]
    ribbon_pts += wr.bezier_points((675, 1295), (480, 1255), (430, 1130), (540, 1080), n=22)[1:]
    wr.draw_ticket_ribbon(d, ribbon_pts, width=32, stamp_text="END OF LINE", stamp_idx=27, stamp_size=19)

    wr.draw_contact_shadow(canvas, 550, 1404, 62, 14, alpha=70)
    d = ImageDraw.Draw(canvas, "RGBA")
    rig = wr.draw_chr01_him(
        d, cx=550, y_foot=1400, scale=1.22, pose="standing",
        scarf_colors=wr.SCARF_V3, frayed=True, eye_mode="tired",
        scarf_wind=-0.25 + math.sin(t * 2.4) * 0.08, head_tint="#EDF2F7",
    )
    for hx, hy in (rig["hand_l"], rig["hand_r"]):
        d.ellipse([(hx - 10) * SS, (hy - 10) * SS, (hx + 10) * SS, (hy + 10) * SS], fill=wr.OUTLINE)

    # Subtle heartbeat pulse around 00:02.0
    hb = math.exp(-((t - 2.0) / 0.14) ** 2) * 0.015
    return apply_camera_zoom(canvas, 1.00 + 0.045 * smoothstep(p) + hb)


def shot_02(t: float) -> Image.Image:
    """00:02.8–00:05.2: Snap rewind + wet watercolor upward wipe to blush-pink STOP 0 (FREE EXIT)."""
    p = clamp01(t / 2.4)
    canvas = get_bg("env01_plat", "#FBE4EC", "#F4B8CC", "#F9D6E2", mid_stop=0.58, vignette=0.09)
    wr.draw_soft_radial_glow(canvas, 260, 420, 480, 560, "#FFF6E8", alpha_max=0.45)
    d = ImageDraw.Draw(canvas, "RGBA")

    # Blush pink train exterior + doors sliding smoothly open!
    wr.round_rect_outlined(d, (85, 455, 995, 1300), 42, fill="#F4C7D7", outline=wr.OUTLINE, width=7)
    door_open = ease_out_cubic(clamp01((t - 0.55) / 0.85)) * 185
    # Interior warm doorway opening
    wr.round_rect_outlined(d, (335, 515, 745, 1295), 22, fill="#FFF6E8", outline=wr.OUTLINE, width=7)
    # Sliding door leaves
    wr.round_rect_outlined(d, (335, 518, 540 - door_open, 1292), 14, fill="#E9B2C5", outline=wr.OUTLINE, width=5)
    wr.round_rect_outlined(d, (540 + door_open, 518, 745, 1292), 14, fill="#E9B2C5", outline=wr.OUTLINE, width=5)
    # Soft pink platform floor
    d.rectangle([0, 1295 * SS, wr.RW, wr.RH], fill="#F3E4E8")
    d.line([(0, 1295 * SS), (wr.RW, 1295 * SS)], fill=wr.OUTLINE, width=int(6 * SS))

    wr.draw_split_flap_board(canvas, 540, 325, "STOP 0 • NOW BOARDING", width_px=740, height_px=100, board_bg="#42333D", text_col="#FFF6E8", accent_bar="#F472B6", font_size=36)

    # Ribbon zipping wildly back into tiny palm-sized FREE EXIT pink stub!
    rewind = ease_out_cubic(clamp01(t / 0.9))
    d = ImageDraw.Draw(canvas, "RGBA")
    wr.draw_contact_shadow(canvas, 545, 1404, 58, 13, alpha=38)
    wr.draw_chr01_him(
        d, cx=545, y_foot=1400, scale=1.18, pose="standing",
        scarf_colors=wr.SCARF_V1, eye_mode="bright",
        scarf_wind=0.35 * (1.0 - rewind) + math.sin(t * 3.0) * 0.1,
    )
    if rewind < 0.98:
        tail_x = lerp(220, 565, rewind)
        tail_y = lerp(1490, 1140, rewind)
        pts = wr.bezier_points((370, 920), (350, 1180), (tail_x, tail_y), (565, 1125), n=20)
        wr.draw_ticket_ribbon(d, pts, width=lerp(30, 10, rewind))
    # Tiny FREE EXIT ticket stub popup!
    stub_pop = ease_out_cubic(clamp01((t - 0.75) / 0.45))
    if stub_pop > 0.02:
        sc = lerp(0.5, 1.0, stub_pop)
        bw, bh = 220 * sc, 94 * sc
        cx, cy = 770, 1150
        wr.round_rect_outlined(d, (cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2), 14 * sc, fill="#FDE2E8", outline=wr.OUTLINE, width=4.5)
        f = wr.load_font(wr.FONT_DIN, int(28 * sc))
        d.text((cx * SS, cy * SS), "FREE EXIT", fill=wr.OUTLINE, font=f, anchor="mm")

    # Upward wet watercolor wipe transition from SH-01 indigo (0.0 -> 0.55s)
    if t < 0.58:
        dark = shot_01(2.79)
        wp = ease_in_out_cubic(t / 0.58)
        wy = int(wr.RH * (1.0 - wp))
        if wy > 0:
            canvas.paste(dark.crop((0, 0, wr.RW, wy)), (0, 0))
            ov = Image.new("RGBA", (wr.RW, wr.RH), (0, 0, 0, 0))
            od = ImageDraw.Draw(ov)
            od.rectangle([0, max(0, wy - 36 * SS), wr.RW, min(wr.RH, wy + 24 * SS)], fill=wr.hex_rgba("#FBE4EC", 160))
            canvas.alpha_composite(ov)
    return apply_camera_zoom(canvas, lerp(1.16, 1.0, ease_out_cubic(p)))


def shot_03(t: float) -> Image.Image:
    """00:05.2–00:08.2: Shared warmth, bubbles 'Where to?' / 'Let's see' + floating ruby heart."""
    canvas = get_bg("env01_int", "#FBE4EC", "#F4B8CC", "#F9D6E2", mid_stop=0.58, vignette=0.09)
    wr.draw_soft_radial_glow(canvas, 210, 420, 420, 520, "#FFF6E8", alpha_max=0.45)
    d = ImageDraw.Draw(canvas, "RGBA")

    wr.draw_split_flap_board(canvas, 540, 290, "STOP 0  •  WARM MORNING", width_px=640, height_px=80, board_bg="#42333D", text_col="#FFF6E8", accent_bar="#F472B6", font_size=30)
    wr.draw_carriage_window(d, (110, 420, 970, 960), "#FFF6E8", "#FBE4EC", frame_col="#F9EBEF", reflection_alpha=52, exterior_trees=True)

    beam = Image.new("RGBA", (wr.RW, wr.RH), (0, 0, 0, 0))
    ImageDraw.Draw(beam).polygon([(160 * SS, 420 * SS), (520 * SS, 420 * SS), (780 * SS, 1520 * SS), (120 * SS, 1520 * SS)], fill=wr.hex_rgba("#FFF6E8", 68))
    canvas.alpha_composite(beam)
    d = ImageDraw.Draw(canvas, "RGBA")
    d.rectangle([0, 1295 * SS, wr.RW, wr.RH], fill="#F3E4E8")
    d.line([(0, 1295 * SS), (wr.RW, 1295 * SS)], fill=wr.OUTLINE, width=int(6 * SS))

    wr.draw_contact_shadow(canvas, 540, 1322, 310, 16, alpha=36)
    d = ImageDraw.Draw(canvas, "RGBA")
    wr.draw_bench_segment(d, 250, 1210, 580, seat_col="#EBC4D2", side_col="#D8A7B8", back_h=120)

    hop = math.sin(clamp01(t / 0.45) * math.pi) * -14 if t < 0.45 else 0
    glide = lerp(-24, 0, ease_out_cubic(t / 0.8))
    him = wr.draw_chr01_him(d, cx=438 + glide, y_foot=1322 + hop, scale=1.18, pose="seated", scarf_colors=wr.SCARF_V1, head_tilt_deg=4 + math.sin(t * 2.1) * 2.2, eye_mode="bright", scarf_wind=-0.15 + math.sin(t * 3.0) * 0.12)
    her = wr.draw_chr02_her(d, cx=615, y_foot=1322, scale=1.18, pose="seated", bow_colors=wr.BOW_V1, bag_pos="hip", eye_mode="warm", facing=-1.0)
    for px, py in ((him["hand_r"][0] + 8, him["hand_r"][1] - 4), (her["hand_l"][0] - 8, her["hand_l"][1] - 4)):
        wr.round_rect_outlined(d, (px - 14, py - 9, px + 14, py + 9), 4, fill="#FDE2E8", outline=wr.OUTLINE, width=3)

    if t >= 0.85:
        b1_y = lerp(820, 790, ease_out_cubic((t - 0.85) / 0.25))
        wr.draw_chat_bubble(canvas, "Where to?", anchor_x=370, anchor_y=b1_y, speaker="HIM", tail_side="left", font_size=40)
    if t >= 1.45:
        b2_y = lerp(890, 860, ease_out_cubic((t - 1.45) / 0.25))
        wr.draw_chat_bubble(canvas, "Let's see", anchor_x=760, anchor_y=b2_y, speaker="HER", tail_side="right", font_size=40, heart_icon=True)
        # Floating tiny ruby heart drifting gently upward!
        hp = clamp01((t - 1.6) / 1.4)
        d = ImageDraw.Draw(canvas, "RGBA")
        wr.draw_mini_heart(d, 800 + math.sin(hp * 5) * 10, lerp(780, 680, hp), 15, "#E14957")

    # Gentle warm dust motes
    rng = random.Random(11)
    ov = Image.new("RGBA", (wr.RW, wr.RH), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for i in range(18):
        mx = rng.uniform(140, 920) + math.sin(t * 0.9 + i) * 14
        my = (rng.uniform(220, 1180) - t * 18) % 1000 + 200
        mr = rng.uniform(3, 6)
        od.ellipse([(mx - mr) * SS, (my - mr) * SS, (mx + mr) * SS, (my + mr) * SS], fill=(255, 250, 232, 130))
    canvas.alpha_composite(ov)
    return canvas


def shot_04(t: float) -> Image.Image:
    """00:08.2–00:10.6: STOP 1 open sunlit door, HER phone buzzes, turns ~20° away."""
    p = clamp01(t / 2.4)
    canvas = get_bg("env02_lav", "#DFD5E2", "#C7BDCB", "#D3CBD8", mid_stop=0.56, vignette=0.14)
    d = ImageDraw.Draw(canvas, "RGBA")

    wr.draw_split_flap_board(canvas, 540, 275, "STOP 1", width_px=340, height_px=82, board_bg="#2B2E39", accent_bar="#A8C7D6", font_size=36)
    # Open left EXIT door onto bright sunlit mint courtyard
    wr.round_rect_outlined(d, (72, 370, 328, 1280), 22, fill="#CBE5D7", outline=wr.OUTLINE, width=6)
    d.ellipse([85 * SS, 820 * SS, 290 * SS, 1120 * SS], fill="#A7D4BE")
    wr.round_rect_outlined(d, (130, 305, 270, 355), 10, fill="#10B981", outline=wr.OUTLINE, width=4.5)
    d.text((200 * SS, 330 * SS), "EXIT", fill="#FFFFFF", font=wr.load_font(wr.FONT_DIN, 28), anchor="mm")

    wr.draw_carriage_window(d, (385, 420, 995, 920), "#D8E4EB", "#DFD5E2", frame_col="#DED6E2", exterior_trees=True)
    d.rectangle([0, 1280 * SS, wr.RW, wr.RH], fill="#CFC7D3")
    d.line([(0, 1280 * SS), (wr.RW, 1280 * SS)], fill=wr.OUTLINE, width=int(6 * SS))

    wr.draw_contact_shadow(canvas, 580, 1316, 295, 15, alpha=38)
    d = ImageDraw.Draw(canvas, "RGBA")
    wr.draw_bench_segment(d, 310, 1200, 560, seat_col="#CBBBC8", side_col="#B7A4B5", back_h=112)

    wr.draw_chr01_him(d, cx=465, y_foot=1316, scale=1.14, pose="seated", scarf_colors=wr.SCARF_V1, eye_mode="look_right", head_tilt_deg=2)
    # HER gently shifts onto phone after buzz at t=0.4s
    buzz = t >= 0.4
    wr.draw_chr02_her(
        d, cx=660, y_foot=1316, scale=1.14,
        pose="turned_phone" if buzz else "seated",
        bow_colors=wr.BOW_V1, bag_pos="hip",
        eye_mode="down" if buzz else "neutral",
        facing=1.0 if buzz else -0.5,
    )
    if 0.4 <= t <= 0.85:
        ring = clamp01((t - 0.4) / 0.45)
        wr.draw_soft_radial_glow(canvas, 730, 1110, 30 + ring * 55, 30 + ring * 55, "#FFE4E6", alpha_max=0.55 * (1.0 - ring))
    return canvas


def shot_05(t: float) -> Image.Image:
    """00:10.6–00:13.6: Close 2-shot reflection, 'Okay?' / '• • •' hesitation / 'just tired.' + cyan seam."""
    canvas = get_bg("env02_lav", "#DFD5E2", "#C7BDCB", "#D3CBD8", mid_stop=0.56, vignette=0.14)
    d = ImageDraw.Draw(canvas, "RGBA")
    seam_prog = ease_out_cubic(clamp01((t - 2.35) / 0.55))
    wr.draw_carriage_window(d, (72, 300, 1008, 1280), "#D6E1EA", "#DFD5E2", frame_col="#DED6E2", cyan_seam=False, reflection_alpha=34)

    # Vertical cyan reflection seam slides cleanly down glass between them at 00:13.0!
    if seam_prog > 0.01:
        sy_end = lerp(300, 1280, seam_prog)
        wr.rect_alpha(canvas, (530, 300, 550, sy_end), wr.hex_rgba("#A8C7D6", 85))
        wr.rect_alpha(canvas, (537, 300, 543, sy_end), wr.hex_rgba("#A8C7D6", 225))
        d = ImageDraw.Draw(canvas, "RGBA")

    d.rectangle([0, 1280 * SS, wr.RW, wr.RH], fill="#CFC7D3")
    d.line([(0, 1280 * SS), (wr.RW, 1280 * SS)], fill=wr.OUTLINE, width=int(6 * SS))
    wr.draw_bench_segment(d, 160, 1245, 760, seat_col="#CBBBC8", side_col="#B7A4B5", back_h=126)

    him_lean = 6 * ease_out_cubic(clamp01(t / 0.6))
    wr.draw_chr01_him(d, cx=355 + him_lean, y_foot=1405, scale=1.42, pose="seated", scarf_colors=wr.SCARF_V1, eye_mode="look_right", head_tilt_deg=5)
    wr.draw_chr02_her(d, cx=720, y_foot=1405, scale=1.42, pose="turned_phone", bow_colors=wr.BOW_V1, bag_pos="hip", eye_mode="down", facing=1.0)

    if t >= 0.45:
        wr.draw_chat_bubble(canvas, "Okay?", anchor_x=370, anchor_y=715, speaker="HIM", tail_side="left", font_size=42)
    if 1.0 <= t < 2.35 and not (1.65 < t < 1.92):
        draw_typing_dots(canvas, 735, 745, t)
    if t >= 2.35:
        wr.draw_chat_bubble(canvas, "just tired.", anchor_x=765, anchor_y=790, speaker="HER", tail_side="right", font_size=40)
    return canvas


def shot_06(t: float) -> Image.Image:
    """00:13.6–00:16.2: Brass floor rail clicks unlocked, HER bench slides half-tile RIGHT, RETURN: 1 STOP."""
    canvas = get_bg("env02_lav", "#DFD5E2", "#C7BDCB", "#D3CBD8", mid_stop=0.56, vignette=0.14)
    d = ImageDraw.Draw(canvas, "RGBA")

    door_close = ease_in_out_cubic(clamp01(t / 0.5))
    wr.round_rect_outlined(d, (72, 345, 315, 1280), 20, fill="#CBE5D7", outline=wr.OUTLINE, width=6)
    d_w = lerp(92, 240, door_close)
    wr.round_rect_outlined(d, (72, 345, 72 + d_w, 1280), 12, fill="#BCC2CE", outline=wr.OUTLINE, width=5)

    wr.draw_carriage_window(d, (375, 420, 995, 915), "#D8E4EB", "#DFD5E2", frame_col="#DED6E2", cyan_seam=True)
    d.rectangle([0, 1280 * SS, wr.RW, wr.RH], fill="#CFC7D3")
    d.line([(0, 1280 * SS), (wr.RW, 1280 * SS)], fill=wr.OUTLINE, width=int(6 * SS))

    wr.round_rect_outlined(d, (160, 1322, 955, 1352), 8, fill="#B99A5B", outline=wr.OUTLINE, width=5)
    d.line([(175 * SS, 1337 * SS), (940 * SS, 1337 * SS)], fill="#4A3D22", width=int(5 * SS))

    slide = ease_out_cubic(clamp01((t - 0.72) / 0.75)) * 115
    for tx in range(525, 635, 22):
        wr.thick_line(d, (tx, 1337), (tx + 10, 1337), 4, "#F5E4B8")

    wr.draw_contact_shadow(canvas, 340, 1316, 155, 13, alpha=38)
    wr.draw_contact_shadow(canvas, 633 + slide, 1316, 155, 13, alpha=38)
    d = ImageDraw.Draw(canvas, "RGBA")
    wr.draw_bench_segment(d, 195, 1200, 290, seat_col="#CBBBC8", side_col="#B7A4B5", back_h=112)
    wr.draw_bench_segment(d, 485 + slide, 1200, 295, seat_col="#CBBBC8", side_col="#B7A4B5", back_h=112)

    wr.round_rect_outlined(d, (62, 1020, 126, 1110), 10, fill="#3B3F4C", outline=wr.OUTLINE, width=5)
    d.line([(94 * SS, 1036 * SS), (94 * SS, 1094 * SS)], fill="#111319", width=int(8 * SS))

    tape_prog = ease_out_cubic(clamp01((t - 1.1) / 0.65))
    if tape_prog > 0.02:
        ex = lerp(100, 295, tape_prog)
        ey = lerp(1070, 1195, tape_prog)
        rpts = wr.bezier_points((94, 1068), (145, 1140), (lerp(110, 195, tape_prog), ey - 5), (ex, ey), n=24)
        wr.draw_ticket_ribbon(d, rpts, width=32, stamp_text="RETURN: 1 STOP" if tape_prog > 0.72 else None, stamp_idx=16, stamp_size=17)

    wr.draw_chr01_him(d, cx=355, y_foot=1316, scale=1.12, pose="seated", scarf_colors=wr.SCARF_V1, eye_mode="look_left" if t < 1.1 else "down", head_tilt_deg=-6 if t < 1.1 else 3)
    wr.draw_chr02_her(d, cx=620 + slide, y_foot=1316, scale=1.12, pose="turned_phone", bow_colors=wr.BOW_V1, bag_pos="hip", eye_mode="down", facing=1.0)
    wr.draw_split_flap_board(canvas, 540, 250, "STOP 1", width_px=340, height_px=82, board_bg="#2B2E39", accent_bar="#A8C7D6", font_size=36)
    if t >= 0.85:
        wr.draw_poetic_subtitle(canvas, ["He could've stepped off here."], y_center_pct=80.5, font_size=44)
    return canvas


def shot_07(t: float) -> Image.Image:
    """00:16.2–00:18.8: Fogged glass finger-drawing '[ ☕ ? ]', scarf muted V2, 'Coffee next stop?'."""
    canvas = get_bg("env02_cool", "#C2C6CE", "#CFD4DC", "#B6BCC7", mid_stop=0.55, vignette=0.14)
    d = ImageDraw.Draw(canvas, "RGBA")
    wr.draw_carriage_window(d, (88, 300, 992, 1280), "#B4BCC7", "#CFD4DC", frame_col="#C6CBD4", fog_alpha=115, reflection_alpha=24)

    # Progressively drawn steaming coffee cup + question mark on condensation!
    draw_p = clamp01((t - 0.55) / 1.05)
    cup_col = wr.hex_rgba("#1E293B", 205)
    if draw_p > 0.05:
        # Cup body arcs
        wr.round_rect_outlined(d, (430, 740, 610, 895), 26, fill=None, outline=cup_col, width=7)
        # Handle
        d.arc([585 * SS, 765 * SS, 655 * SS, 855 * SS], -90, 90, fill=cup_col, width=int(7 * SS))
    if draw_p > 0.45:
        # Little curls of steam
        for sx in (485, 530, 575):
            pts = wr.bezier_points((sx, 718), (sx - 16, 682), (sx + 16, 650), (sx - 4, 622), n=12)
            wr.poly_capsule(d, pts, 5.0, cup_col)
    if draw_p > 0.72:
        d.text((710 * SS, 800 * SS), "?", fill=cup_col, font=wr.load_font(wr.FONT_THOUGHT, 110), anchor="mm")

    d.rectangle([0, 1280 * SS, wr.RW, wr.RH], fill="#B6BCC7")
    d.line([(0, 1280 * SS), (wr.RW, 1280 * SS)], fill=wr.OUTLINE, width=int(6 * SS))
    wr.draw_chr01_him(d, cx=310, y_foot=1480, scale=1.45, pose="reaching", scarf_colors=wr.SCARF_V2, eye_mode="look_right", head_tilt_deg=4)
    if t >= 1.5:
        wr.draw_chat_bubble(canvas, "Coffee next stop?", anchor_x=430, anchor_y=535, speaker="HIM", tail_side="left", font_size=40)
    return canvas


def shot_08(t: float) -> Image.Image:
    """00:18.8–00:21.6: HER wipes glass erasing left half unintentionally, bag -> lap, 'maybe later.'."""
    canvas = get_bg("env02_cool", "#C2C6CE", "#CFD4DC", "#B6BCC7", mid_stop=0.55, vignette=0.14)
    d = ImageDraw.Draw(canvas, "RGBA")
    wr.draw_carriage_window(d, (88, 300, 992, 1280), "#B4BCC7", "#CFD4DC", frame_col="#C6CBD4", fog_alpha=115, reflection_alpha=24)

    cup_col = wr.hex_rgba("#1E293B", 200)
    # Full coffee cup initially -> left half wiped clean away by flat palm!
    wipe_p = ease_in_out_cubic(clamp01((t - 0.55) / 0.68))
    wr.round_rect_outlined(d, (430, 740, 610, 895), 26, fill=None, outline=cup_col, width=7)
    d.arc([585 * SS, 765 * SS, 655 * SS, 855 * SS], -90, 90, fill=cup_col, width=int(7 * SS))
    for sx in (485, 530, 575):
        pts = wr.bezier_points((sx, 718), (sx - 16, 682), (sx + 16, 650), (sx - 4, 622), n=12)
        wr.poly_capsule(d, pts, 5.0, cup_col)
    d.text((710 * SS, 800 * SS), "?", fill=cup_col, font=wr.load_font(wr.FONT_THOUGHT, 110), anchor="mm")

    if wipe_p > 0.01:
        # Clear vertical swipe wiping LEFT half of drawing away cleanly!
        w_bot = lerp(615, 920, wipe_p)
        wr.round_rect_alpha(canvas, (355, 600, 520, w_bot), 36, (186, 194, 206, 225))
        d = ImageDraw.Draw(canvas, "RGBA")

    d.rectangle([0, 1280 * SS, wr.RW, wr.RH], fill="#B6BCC7")
    d.line([(0, 1280 * SS), (wr.RW, 1280 * SS)], fill=wr.OUTLINE, width=int(6 * SS))
    wr.draw_bench_segment(d, 520, 1260, 440, seat_col="#A7AEBA", side_col="#9198A6", back_h=120)

    bag_pos = "lap" if t >= 1.35 else "hip"
    wr.draw_chr02_her(d, cx=735, y_foot=1405, scale=1.36, pose="seated", bow_colors=wr.BOW_V2, bag_pos=bag_pos, eye_mode="down", facing=-1.0)
    if 1.15 <= t < 1.9:
        draw_typing_dots(canvas, 650, 520, t)
    if t >= 1.9:
        wr.draw_chat_bubble(canvas, "maybe later.", anchor_x=735, anchor_y=520, speaker="HER", tail_side="right", font_size=40)
    return canvas


def shot_09(t: float) -> Image.Image:
    """00:21.6–00:24.6: Split-flap STOP 2 -> EXPRESS • NEXT: STOP 12, floor stretches to 3 tiles, tape cascade."""
    p = clamp01(t / 3.0)
    canvas = get_bg("env03_slate", "#B5BAC5", "#C2C6CE", "#9EA5B2", mid_stop=0.55, vignette=0.16)
    d = ImageDraw.Draw(canvas, "RGBA")

    # Fast route dot strip scrolling quickly!
    wr.round_rect_outlined(d, (80, 415, 1000, 468), 24, fill="#242934", outline=wr.OUTLINE, width=4.5)
    wr.rect_alpha(canvas, (105, 434, 975, 450), (226, 232, 240, 28))
    d = ImageDraw.Draw(canvas, "RGBA")
    fdot = wr.load_font(wr.FONT_DIN, 25)
    offset = int(ease_out_cubic(clamp01((t - 0.3) / 0.8)) * 40)
    d.text(((540 - offset * 0.25) * SS, 442 * SS), "3  •  4  •  5  •  6  •  7  •  8  •  9  •  10  •  11", fill="#E2E8F0", font=fdot, anchor="mm")

    wr.draw_carriage_window(d, (72, 515, 1008, 930), "#A6AEB9", "#C5CBD4", frame_col="#BAC0CA", reflection_alpha=24)
    # Speed lines zipping left across glass!
    for i, (sy, ln) in enumerate(((620, 300), (700, 380), (795, 460))):
        sx = (1080 - ((t * 1450 + i * 420) % 1400))
        wr.rect_alpha(canvas, (max(80, sx), sy - 2, min(1000, sx + ln), sy + 2), (255, 255, 255, 95))
    d = ImageDraw.Draw(canvas, "RGBA")

    d.rectangle([0, 1280 * SS, wr.RW, wr.RH], fill="#9EA5B2")
    d.line([(0, 1280 * SS), (wr.RW, 1280 * SS)], fill=wr.OUTLINE, width=int(6 * SS))
    for tx in (340, 540, 740):
        d.line([(tx * SS, 1280 * SS), ((tx + (tx - 540) * 0.25) * SS, 1650 * SS)], fill="#646C7A", width=int(4 * SS))
    wr.round_rect_outlined(d, (80, 1320, 1000, 1344), 6, fill="#9D8759", outline=wr.OUTLINE, width=4)

    spread = ease_out_cubic(clamp01(t / 1.1))
    bl = lerp(220, 78, spread)
    br = lerp(625, 767, spread)
    wr.draw_bench_segment(d, bl, 1200, 235, seat_col="#9EA4B0", side_col="#878D9A", back_h=106)
    wr.draw_bench_segment(d, br, 1200, 235, seat_col="#9EA4B0", side_col="#878D9A", back_h=106)

    if t < 0.25:
        btxt, bsub = "STOP 2", None
    elif t < 0.40:
        btxt, bsub = "—— • —— ——", "FLIPPING"
    else:
        btxt, bsub = "EXPRESS • NEXT: STOP 12", "PREVIOUSLY: STOP 2"
    wr.draw_split_flap_board(canvas, 540, 295, btxt, width_px=840, height_px=112, board_bg="#181C24", text_col="#F8FAFC", accent_bar="#F59E0B", sub_label=bsub, font_size=44)

    d = ImageDraw.Draw(canvas, "RGBA")
    wr.round_rect_outlined(d, (16, 1000, 70, 1090), 8, fill="#2A2F3A", outline=wr.OUTLINE, width=5)
    t_pts = wr.bezier_points((44, 1045), (120, 1030), (150, 1145), (210, 1190), n=20)
    t_pts += wr.bezier_points((210, 1190), (295, 1250), (350, 1370), (235, 1410), n=22)[1:]
    t_pts += wr.bezier_points((235, 1410), (120, 1450), (330, 1480), (495, 1445), n=24)[1:]
    show_n = max(4, int(len(t_pts) * ease_out_cubic(clamp01((t - 0.5) / 1.4))))
    wr.draw_ticket_ribbon(d, t_pts[:show_n], width=30, stamp_text="RETURN: 12 STOPS" if show_n > 54 else None, stamp_idx=52, stamp_size=18)

    if t > 1.0:
        wr.round_rect_outlined(d, (255, 1245, 415, 1290), 7, fill=wr.TICKET_WHITE, outline=wr.OUTLINE, width=3.5)
        d.text((335 * SS, 1267.5 * SS), "+1 STOP", fill=wr.OUTLINE, font=wr.load_font(wr.FONT_DIN, 22), anchor="mm")

    wr.draw_chr01_him(d, cx=bl + 117, y_foot=1316, scale=0.96, pose="seated", scarf_colors=wr.SCARF_V3, frayed=True, eye_mode="tired", scarf_wind=0.35 + math.sin(t * 7) * 0.08)
    wr.draw_chr02_her(d, cx=br + 111, y_foot=1316, scale=0.96, pose="seated", bow_colors=wr.BOW_V2, bag_pos="lap", eye_mode="down", facing=-1.0)

    if t > 1.15:
        f_gap = wr.load_font(wr.FONT_DIN, 24)
        d.line([(358 * SS, 1555 * SS), (722 * SS, 1555 * SS)], fill="#1E293B", width=int(3.5 * SS))
        for ex in (358, 722):
            d.line([(ex * SS, 1538 * SS), (ex * SS, 1572 * SS)], fill="#1E293B", width=int(3.5 * SS))
        wr.round_rect_outlined(d, (395, 1580, 685, 1624), 8, fill="#9EA5B2", outline=None)
        d.text((540 * SS, 1602 * SS), "3 EMPTY TILES APART", fill="#1E293B", font=f_gap, anchor="mm")
    return apply_camera_zoom(canvas, lerp(1.06, 1.0, ease_out_cubic(p)))


def shot_10(t: float) -> Image.Image:
    """00:24.6–00:27.2: STOP 12 tunnel plunge, fluorescent flicker, emerald EXIT opens."""
    canvas = get_bg("env03_tun", "#3A414F", "#535B6B", "#313744", mid_stop=0.5, vignette=0.22)
    door_open = ease_out_cubic(clamp01((t - 0.9) / 0.85))
    if door_open > 0.05:
        wr.draw_soft_radial_glow(canvas, 820, 960, 420 * door_open, 700, "#34D399", alpha_max=0.45 * door_open)
    d = ImageDraw.Draw(canvas, "RGBA")

    flick = 1.0 if not (0.25 < t < 0.35 or 0.55 < t < 0.62) else 0.45
    wr.round_rect_outlined(d, (620, 390, 995, 1345), 24, fill="#6EE7B7", outline=wr.OUTLINE, width=7)
    wr.round_rect_outlined(d, (655, 425, 965, 1325), 18, fill="#A7F3D0", outline=None)
    # Sliding tunnel doors parting
    slide_px = door_open * 185
    wr.round_rect_outlined(d, (620, 392, 808 - slide_px, 1342), 10, fill="#616978", outline=wr.OUTLINE, width=5)
    wr.round_rect_outlined(d, (808 + slide_px, 392, 995, 1342), 10, fill="#616978", outline=wr.OUTLINE, width=5)

    if door_open > 0.05:
        beam = Image.new("RGBA", (wr.RW, wr.RH), (0, 0, 0, 0))
        ImageDraw.Draw(beam).polygon([(620 * SS, 1345 * SS), (995 * SS, 1345 * SS), (900 * SS, 1680 * SS), (210 * SS, 1680 * SS)], fill=wr.hex_rgba("#34D399", int(90 * door_open)))
        canvas.alpha_composite(beam)
    d = ImageDraw.Draw(canvas, "RGBA")
    d.rectangle([0, 1345 * SS, wr.RW, wr.RH], fill="#3F4654")
    d.line([(0, 1345 * SS), (wr.RW, 1345 * SS)], fill=wr.OUTLINE, width=int(6 * SS))

    wr.draw_split_flap_board(canvas, 500, 225, "STOP 12 • LAST TRANSFER", width_px=760, height_px=96, board_bg="#181C24", accent_bar="#10B981", font_size=38)
    if door_open > 0.05:
        d = ImageDraw.Draw(canvas, "RGBA")
        wr.round_rect_outlined(d, (715, 295, 905, 365), 14, fill="#10B981", outline=wr.OUTLINE, width=5)
        d.text((810 * SS, 330 * SS), "EXIT", fill="#FFFFFF", font=wr.load_font(wr.FONT_DIN, 38), anchor="mm")

    d = ImageDraw.Draw(canvas, "RGBA")
    wr.draw_bench_segment(d, 95, 1210, 250, seat_col="#6D7584", side_col="#596170", back_h=110)
    wr.draw_chr01_him(d, cx=220, y_foot=1340, scale=1.08, pose="seated", scarf_colors=wr.SCARF_V3, frayed=True, eye_mode="look_right", scarf_wind=0.25 * door_open)
    if flick < 0.6:
        wr.rect_alpha(canvas, (0, 0, W, H), (10, 12, 18, 90))
    return canvas


def shot_11(t: float) -> Image.Image:
    """00:27.2–00:30.0: Fingers hovering 1 inch from emerald handrail, 70% drop, 'What if I go now?'."""
    p = clamp01(t / 2.8)
    canvas = get_bg("env03_tun", "#3A414F", "#535B6B", "#313744", mid_stop=0.5, vignette=0.22)
    wr.draw_soft_radial_glow(canvas, 840, 960, 420, 720, "#34D399", alpha_max=0.45)
    d = ImageDraw.Draw(canvas, "RGBA")

    wr.round_rect_outlined(d, (620, 390, 995, 1345), 24, fill="#6EE7B7", outline=wr.OUTLINE, width=7)
    wr.round_rect_outlined(d, (655, 425, 965, 1325), 18, fill="#A7F3D0", outline=None)
    beam = Image.new("RGBA", (wr.RW, wr.RH), (0, 0, 0, 0))
    ImageDraw.Draw(beam).polygon([(620 * SS, 1345 * SS), (995 * SS, 1345 * SS), (900 * SS, 1680 * SS), (210 * SS, 1680 * SS)], fill=wr.hex_rgba("#34D399", 90))
    canvas.alpha_composite(beam)
    d = ImageDraw.Draw(canvas, "RGBA")
    d.rectangle([0, 1345 * SS, wr.RW, wr.RH], fill="#3F4654")
    d.line([(0, 1345 * SS), (wr.RW, 1345 * SS)], fill=wr.OUTLINE, width=int(6 * SS))

    wr.round_rect_outlined(d, (695, 250, 920, 345), 16, fill="#10B981", outline=wr.OUTLINE, width=6)
    d.text((807.5 * SS, 297.5 * SS), "EXIT", fill="#FFFFFF", font=wr.load_font(wr.FONT_DIN, 50), anchor="mm")
    wr.round_rect_outlined(d, (626, 560, 646, 1290), 10, fill="#E2E8F0", outline=wr.OUTLINE, width=4.5)
    wr.thick_line(d, (633, 575), (633, 1275), 3, "#FFFFFF")

    step_x = lerp(385, 430, ease_out_cubic(clamp01(t / 1.0)))
    r_pts = wr.bezier_points((0, 1265), (140, 1295), (270, 1235), (step_x - 10, 1140), n=24)
    wr.draw_ticket_ribbon(d, r_pts, width=26)

    wr.draw_contact_shadow(canvas, step_x, 1404, 64, 14, alpha=58)
    d = ImageDraw.Draw(canvas, "RGBA")
    him = wr.draw_chr01_him(
        d, cx=step_x, y_foot=1400, scale=1.24, pose="reaching",
        scarf_colors=wr.SCARF_V3, frayed=True, eye_mode="look_right",
        scarf_wind=1.02 + math.sin(t * 4.5) * 0.14, head_tint="#ECFDF5",
    )
    fx, fy = him["hand_r"]
    pulse = 0.55 + 0.25 * math.sin(t * 5.0)
    wr.draw_soft_radial_glow(canvas, (fx + 626) / 2, fy, 42, 42, "#FFFFFF", alpha_max=pulse)
    d = ImageDraw.Draw(canvas, "RGBA")
    d.ellipse([(fx - 12) * SS, (fy - 12) * SS, (fx + 12) * SS, (fy + 12) * SS], fill=wr.OUTLINE)

    if t > 0.45:
        wr.draw_floating_thought(canvas, "What if I go now?", cx=365, cy=735 - math.sin(t * 1.4) * 6, color="#F8FAFC", shadow_col="#0B1120", font_size=46)
    return apply_camera_zoom(canvas, lerp(1.0, 1.06, smoothstep(p)), cx_frac=0.58, cy_frac=0.52)


def shot_12(t: float) -> Image.Image:
    """00:30.0–00:32.8: Coiled tape on '2 YEARS' suitcase -> smooth pan to HER eyes closed against glass."""
    pan = ease_in_out_cubic(clamp01((t - 0.9) / 1.15))
    canvas = get_bg("env03_slate2", "#596272", "#6A7282", "#4C5361", mid_stop=0.55, vignette=0.18)
    d = ImageDraw.Draw(canvas, "RGBA")
    wr.draw_carriage_window(d, (88, 380, 992, 990), "#687283", "#7F899B", frame_col="#616978", reflection_alpha=20)
    d.rectangle([0, 1280 * SS, wr.RW, wr.RH], fill="#4C5361")
    d.line([(0, 1280 * SS), (wr.RW, 1280 * SS)], fill=wr.OUTLINE, width=int(6 * SS))

    shift = -pan * 420
    # Left zone: Suitcase wrapped in white ticket tape + brass tag '2 YEARS'
    sx = 415 + shift
    wr.draw_suitcase(d, sx, 1345, w=175, h=124, body_col="#6D5B54", tag_text="2 YEARS")
    c_pts = wr.bezier_points((sx - 180, 1210), (sx - 60, 1235), (sx + 20, 1215), (sx + 75, 1335), n=22)
    wr.draw_ticket_ribbon(d, c_pts, width=28)

    # Right zone: HER resting tiredly eyes closed against glass (NOT a villain!)
    hx = 1120 + shift
    wr.draw_bench_segment(d, hx - 165, 1200, 330, seat_col="#6E7685", side_col="#596170", back_h=112)
    wr.draw_chr02_her(d, cx=hx, y_foot=1316, scale=1.24, pose="asleep_glass", bow_colors=wr.BOW_V2, bag_pos="lap", eye_mode="closed", facing=-0.8)

    if t > 0.35:
        wr.draw_floating_thought(canvas, "I've come too far…", cx=540, cy=560, color="#F1F5F9", shadow_col="#0F172A", font_size=46)
    return canvas


def shot_13(t: float) -> Image.Image:
    """00:32.8–00:35.0: Doors slam shut extinguishing emerald EXIT -> NO RETURN -> 'So he paid to stay lost.'."""
    canvas = get_bg("env03_dark", "#2B3140", "#3B4252", "#232836", mid_stop=0.55, vignette=0.22)
    slam = ease_in_out_cubic(clamp01((t - 0.55) / 0.25))
    d = ImageDraw.Draw(canvas, "RGBA")

    # Doorway closing fast guillotining emerald light
    if slam < 0.99:
        wr.round_rect_outlined(d, (620, 390, 995, 1320), 24, fill="#6EE7B7", outline=wr.OUTLINE, width=7)
    d_w = lerp(24, 190, slam)
    wr.round_rect_outlined(d, (620, 392, 620 + d_w, 1318), 10, fill="#3D4454", outline=wr.OUTLINE, width=5)
    wr.round_rect_outlined(d, (995 - d_w, 392, 995, 1318), 10, fill="#3D4454", outline=wr.OUTLINE, width=5)

    d.rectangle([0, 1320 * SS, wr.RW, wr.RH], fill="#252B39")
    d.line([(0, 1320 * SS), (wr.RW, 1320 * SS)], fill=wr.OUTLINE, width=int(6 * SS))

    wr.draw_split_flap_board(canvas, 540, 260, "NO RETURN" if slam > 0.6 else "CLOSING", width_px=580, height_px=98, accent_bar="#EF4444", font_size=44)
    d = ImageDraw.Draw(canvas, "RGBA")
    wr.draw_bench_segment(d, 110, 1200, 270, seat_col="#475062", side_col="#394151", back_h=110)

    retreat = ease_out_cubic(clamp01(t / 0.85))
    hx = lerp(420, 240, retreat)
    wr.draw_chr01_him(d, cx=hx, y_foot=1316, scale=1.08, pose="seated" if retreat > 0.85 else "slumped", scarf_colors=wr.SCARF_V3, frayed=True, eye_mode="down", head_tilt_deg=8)

    if t > 0.85:
        wr.draw_poetic_subtitle(canvas, ["So he paid to stay lost."], y_center_pct=80.0, font_size=46)
    return canvas


def shot_14(t: float) -> Image.Image:
    """00:35.0–00:37.6: END OF LINE — HER tiny folded ticket vs HIM massive coil + 0.6s regretful shoulder drop."""
    canvas = get_bg("env04_hook", "#161A24", "#232836", "#1A1E2A", mid_stop=0.52, vignette=0.22)
    wr.draw_soft_radial_glow(canvas, 540, 260, 420, 320, "#D8E2F0", alpha_max=0.24)
    d = ImageDraw.Draw(canvas, "RGBA")

    wr.round_rect_outlined(d, (110, 455, 970, 1295), 42, fill="#2A303E", outline=wr.OUTLINE, width=7)
    wr.round_rect_outlined(d, (335, 515, 745, 1290), 22, fill="#EDF2F7", outline=wr.OUTLINE, width=7)
    d.rectangle([0, 1290 * SS, wr.RW, wr.RH], fill="#1D2230")
    d.line([(0, 1290 * SS), (wr.RW, 1290 * SS)], fill=wr.OUTLINE, width=int(6 * SS))
    wr.draw_split_flap_board(canvas, 540, 320, "END OF LINE", width_px=600, height_px=100, accent_bar="#94A3B8", font_size=44)

    d = ImageDraw.Draw(canvas, "RGBA")
    # Massive white ticket coil mound pooling around HIM's shoes (left)
    for dy, w_arc in ((14, 155), (0, 130), (-16, 105), (-32, 78)):
        wr.round_rect_outlined(d, (380 - w_arc, 1355 + dy, 380 + w_arc, 1392 + dy), 18, fill=wr.TICKET_WHITE, outline=wr.OUTLINE, width=4.5)

    wr.draw_contact_shadow(canvas, 380, 1410, 135, 16, alpha=65)
    wr.draw_contact_shadow(canvas, 735, 1404, 58, 13, alpha=58)
    d = ImageDraw.Draw(canvas, "RGBA")

    wr.draw_chr01_him(d, cx=380, y_foot=1398, scale=1.18, pose="slumped", scarf_colors=wr.SCARF_V3, frayed=True, eye_mode="down", head_tilt_deg=8, head_tint="#EDF2F7")

    # HER 0.6s quiet freeze & small shoulder drop at 00:36.2–00:36.8!
    drop = ease_out_cubic(clamp01((t - 1.2) / 0.5)) * 10
    her = wr.draw_chr02_her(d, cx=735, y_foot=1400 + drop * 0.4, scale=1.18, pose="standing", bow_colors=wr.BOW_V2, bag_pos="shoulder", eye_mode="soft_regret", facing=-1.0, head_tint="#FFF4F5")
    # Unmistakable tiny neatly-folded palm-sized ticket in HER hand!
    tx, ty = her["hand_l"]
    wr.round_rect_outlined(d, (tx - 16, ty - 11, tx + 16, ty + 11), 4, fill=wr.TICKET_WHITE, outline=wr.OUTLINE, width=3.5)
    return canvas


def shot_15(t: float) -> Image.Image:
    """
    00:37.6–00:42.2 (4.6s CLIMAX HOLD):
    - 0.0–0.6s: HIM taps 'I stayed for us.'
    - 0.6–1.5s: HER types 'I got off a while ago.'
    - 1.5–3.0s (00:39.1–00:40.6): TRUE DEAD SILENCE — complete hold!
    - 3.0–4.0s (00:40.6–00:41.6): Backspace + pixel-dissolve mist upward!
    - 4.0–4.6s (00:41.6–00:42.2): Gentle apologetic nod & exit right!
    """
    canvas = get_bg("env04_split", "#1B2130", "#262D40", "#161B28", mid_stop=0.5, vignette=0.18)
    wr.draw_soft_radial_glow(canvas, 540, 560, 390, 320, "#FDE4E7", alpha_max=0.26)
    wr.draw_soft_radial_glow(canvas, 450, 1340, 440, 380, "#94A3B8", alpha_max=0.22)
    d = ImageDraw.Draw(canvas, "RGBA")

    exit_p = ease_in_out_cubic(clamp01((t - 4.05) / 0.55))
    her_x = 540 + exit_p * 520
    nod = math.sin(clamp01((t - 3.9) / 0.3) * math.pi) * 8

    wr.draw_chr02_her(
        d, cx=her_x, y_foot=1030 + nod, scale=1.68, pose="standing",
        bow_colors=wr.BOW_V2, bag_pos="shoulder", eye_mode="soft_regret",
        facing=-0.25 if exit_p < 0.1 else 1.0, head_tint="#FFF4F5", phone_glow=(t < 4.0),
    )

    d.rectangle([0, 912 * SS, wr.RW, wr.RH], fill="#1E2434")
    wr.draw_soft_radial_glow(canvas, 440, 1410, 380, 340, "#CBD5E1", alpha_max=0.18)
    d = ImageDraw.Draw(canvas, "RGBA")
    d.line([(0, 912 * SS), (wr.RW, 912 * SS)], fill="#64748B", width=int(4 * SS))
    wr.round_rect_outlined(d, (160, 1605, 620, 1658), 16, fill="#2F374A", outline="#0F131C", width=5)

    wr.draw_chr01_him(
        d, cx=380, y_foot=1790, scale=1.65, pose="seated",
        scarf_colors=wr.SCARF_V3, frayed=True, eye_mode="down",
        head_tilt_deg=7, holding_phone=True, head_tint="#EDF2F7", body_outline_col="#0E1118",
    )

    if t >= 0.2:
        wr.draw_chat_bubble(canvas, "I stayed for us.", anchor_x=520, anchor_y=1210, speaker="HIM", tail_side="left", font_size=40)

    # HER translucent dashed unsent draft bar
    full_txt = "I got off a while ago."
    bar_box = (115, 760, 965, 868)
    if t < 4.05:
        fade_bar = 1.0 - clamp01((t - 3.65) / 0.4)
        wr.round_rect_alpha(canvas, bar_box, 20, fill_rgba=(217, 72, 87, int(36 * fade_bar)))
        d = ImageDraw.Draw(canvas, "RGBA")
        wr.draw_dashed_rect(d, bar_box, wr.hex_rgba("#F87171", int(190 * fade_bar)), width=3.8, dash=18, gap=12)

        if t < 0.6:
            disp = ""
        elif t < 1.5:
            n_ch = max(1, int(len(full_txt) * ((t - 0.6) / 0.9)))
            disp = full_txt[:n_ch]
        elif t < 3.0:
            disp = full_txt  # 1.5s TRUE DEAD SILENCE HOLD!
        elif t < 4.0:
            bp = (t - 3.0) / 1.0
            n_ch = max(0, int(round(len(full_txt) * (1.0 - bp))))
            disp = full_txt[:n_ch]
        else:
            disp = ""

        if disp:
            d.text((540 * SS, 814 * SS), disp, fill="#FFE4E6", font=wr.load_font(wr.FONT_HER_MED, 42), anchor="mm")

        # Pixel-dissolve mist particles floating upward cleanly during backspace!
        if 3.0 <= t < 4.1:
            mp = (t - 3.0) / 1.1
            rng = random.Random(99)
            mist_ov = Image.new("RGBA", (wr.RW, wr.RH), (0, 0, 0, 0))
            md = ImageDraw.Draw(mist_ov)
            for i in range(140):
                px = rng.uniform(260, 840) + math.sin(mp * 4 + i) * 14
                py = rng.uniform(650, 815) - mp * rng.uniform(60, 175)
                sz = rng.uniform(3.2, 8.2)
                alpha = int(max(0, 220 * (1.0 - mp * 0.72)))
                col = wr.hex_rgba("#FFE4E6", alpha) if rng.random() > 0.3 else wr.hex_rgba("#F87171", alpha)
                md.rectangle([px * SS, py * SS, (px + sz) * SS, (py + sz) * SS], fill=col)
            canvas.alpha_composite(mist_ov)

    d = ImageDraw.Draw(canvas, "RGBA")
    sub_lbl = "UNSENT DRAFT  •  1.5s DEAD SILENCE" if 1.5 <= t < 3.0 else "UNSENT DRAFT"
    if t < 4.05:
        d.text((540 * SS, 952 * SS), sub_lbl, fill="#CBD5E1", font=wr.load_font(wr.FONT_DIN, 22), anchor="mm")
    return canvas


def shot_16(t: float) -> Image.Image:
    """
    00:42.2–00:44.8: Exact Shot 01 bookend echo! Unchained TEAR HERE perforation +
    RIGHT HAND FIXED ONTO FALLING TORN RIBBON END! RRRIIIP at t=1.2s (00:43.4).
    """
    torn = t >= 1.2
    recoil = math.exp(-((t - 1.2) / 0.14) ** 2) * 0.03 if torn else 0.0
    canvas = get_bg("env04_tear", "#161A24", "#232836", "#272C3A", mid_stop=0.58, vignette=0.20)
    wr.draw_soft_radial_glow(canvas, 540, 260, 420, 320, "#D8E2F0", alpha_max=0.24)
    wr.draw_soft_radial_glow(canvas, 1020, 1180, 260, 460, "#FFD9B8", alpha_max=0.14 + (0.14 if torn else 0.0))
    d = ImageDraw.Draw(canvas, "RGBA")

    wr.round_rect_outlined(d, (110, 455, 970, 1295), 42, fill="#2A303E", outline=wr.OUTLINE, width=7)
    wr.round_rect_outlined(d, (335, 515, 745, 1290), 22, fill="#EDF2F7", outline=wr.OUTLINE, width=7)
    wr.round_rect_outlined(d, (348, 860, 384, 960), 6, fill="#334155", outline=wr.OUTLINE, width=4)
    d.rectangle([0, 1290 * SS, wr.RW, wr.RH], fill="#1D2230")
    d.line([(0, 1290 * SS), (wr.RW, 1290 * SS)], fill=wr.OUTLINE, width=int(6 * SS))
    wr.draw_split_flap_board(canvas, 540, 330, "END OF LINE", width_px=600, height_px=100, accent_bar="#94A3B8", font_size=44)

    d = ImageDraw.Draw(canvas, "RGBA")
    wr.draw_suitcase(d, 765, 1388, w=110, h=76, body_col="#755D52", tag_text="2 YEARS")

    wr.draw_contact_shadow(canvas, 565, 1404, 68, 14, alpha=68)
    d = ImageDraw.Draw(canvas, "RGBA")
    him = wr.draw_chr01_him(
        d, cx=565, y_foot=1400, scale=1.22,
        pose="tearing" if t >= 0.95 else "standing",
        scarf_colors=wr.SCARF_V3, frayed=True,
        eye_mode="bright" if torn else "neutral",
        scarf_wind=0.35 if torn else -0.1,
        head_tint="#F1F5F9",
    )
    hl, hr = him["hand_l"], him["hand_r"]

    if not torn:
        # Unbroken ribbon gripped in front before the rip
        pts = wr.bezier_points((370, 910), (315, 1080), (430, 1095), (hl[0] + 10, hl[1] + 20), n=22)
        pts += wr.bezier_points((hl[0] + 10, hl[1] + 20), (585, 1185), (425, 1420), (490, 1470), n=22)[1:]
        wr.draw_ticket_ribbon(d, pts, width=30)
    else:
        # FIX: LEFT HAND holds torn left slot stub; RIGHT HAND directly grips top of falling torn coil!
        drop_y = ease_out_cubic(clamp01((t - 1.2) / 0.85)) * 125
        stub_pts = wr.bezier_points((370, 910), (345, 985), (390, 1010), (hl[0] - 4, hl[1] + 4), n=20)
        wr.draw_ticket_ribbon(d, stub_pts, width=30, torn_end=True)

        # Falling torn half anchored directly to hr (right hand!) before releasing downward!
        grip_y = hr[1] + 8 + drop_y * 0.55
        coil_pts = wr.bezier_points((hr[0] - 2, grip_y), (hr[0] + 34, grip_y + 135), (hr[0] - 58, 1385), (hr[0] - 24, 1465), n=24)
        wr.draw_ticket_ribbon(d, coil_pts, width=30, torn_start=True)

        # Crisp tear shards flying out from between the two hands!
        sp = clamp01((t - 1.2) / 0.85)
        rng = random.Random(7)
        for _ in range(20):
            px = (hl[0] + hr[0]) / 2 + rng.uniform(-90, 90) * (0.4 + sp)
            py = (hl[1] + hr[1]) / 2 + rng.uniform(-55, 65) * sp + sp * sp * 110
            d.polygon([(px * SS, py * SS), ((px + 10) * SS, (py - 3) * SS), ((px + 7) * SS, (py + 7) * SS)], fill=wr.TICKET_WHITE, outline=wr.OUTLINE, width=max(1, int(1.6 * SS)))

    for hx, hy in (hl, hr):
        d.ellipse([(hx - 11) * SS, (hy - 11) * SS, (hx + 11) * SS, (hy + 11) * SS], fill=wr.OUTLINE)

    # Crisp macro inset circle revealing unchained dotted perforation: TEAR HERE!
    if 0.35 <= t <= 1.85:
        icx, icy, ir = 265, 675, 145
        wr.draw_soft_radial_glow(canvas, icx, icy, ir + 40, ir + 40, "#FFFFFF", alpha_max=0.22)
        d = ImageDraw.Draw(canvas, "RGBA")
        d.ellipse([(icx - ir) * SS, (icy - ir) * SS, (icx + ir) * SS, (icy + ir) * SS], fill="#1E2534", outline="#F8FAFC", width=int(6 * SS))
        d.line([((icx + ir * 0.72) * SS, (icy + ir * 0.7) * SS), (355 * SS, 875 * SS)], fill="#F8FAFC", width=int(3.5 * SS))
        wr.round_rect_outlined(d, (icx - 102, icy - 44, icx + 102, icy + 44), 6, fill=wr.TICKET_WHITE, outline=wr.OUTLINE, width=5)
        for py in range(icy - 40, icy + 40, 14):
            d.line([(icx * SS, py * SS), (icx * SS, (py + 7) * SS)], fill="#E14957", width=int(5 * SS))
        d.text((icx * SS, (icy + 78) * SS), "TEAR HERE", fill="#F8FAFC", font=wr.load_font(wr.FONT_DIN, 30), anchor="mm")
        d.text((icx * SS, (icy - 80) * SS), "NO LOCK", fill="#93C5FD", font=wr.load_font(wr.FONT_DIN, 22), anchor="mm")

    return apply_camera_zoom(canvas, 1.0 + recoil + (0.03 if 0.45 <= t < 1.1 else 0.0))


def _render_sunrise_scene(t_global: float, him_cx: float, train_x: float, subtitle_lines: List[str], trailing_dot: bool = False, trail_marker: bool = False, scarf_bloom: float = 1.0) -> Image.Image:
    canvas = get_bg("env05_sun", "#CFE8F8", "#FFD9B8", "#F7B28E", mid_stop=0.50, vignette=0.06)
    wr.draw_soft_radial_glow(canvas, 790, 910, 420, 420, "#FFF6E0", alpha_max=0.65)
    d = ImageDraw.Draw(canvas, "RGBA")
    d.ellipse([660 * SS, 780 * SS, 920 * SS, 1040 * SS], fill="#FFF3D1")
    d.ellipse([-260 * SS, 960 * SS, 680 * SS, 1340 * SS], fill="#EBC2A8")
    d.ellipse([480 * SS, 985 * SS, 1420 * SS, 1360 * SS], fill="#E4B395")

    d.rectangle([0, 1080 * SS, wr.RW, 1180 * SS], fill="#9CA3AF")
    d.line([(0, 1080 * SS), (wr.RW, 1080 * SS)], fill=wr.OUTLINE, width=int(4 * SS))
    for tx in range(20, 1080, 46):
        d.line([(tx * SS, 1085 * SS), ((tx - 18) * SS, 1165 * SS)], fill="#64748B", width=int(6 * SS))

    # Receding empty dark-grey commuter train shrinking gently left!
    if train_x > -340:
        wr.round_rect_outlined(d, (train_x, 932, train_x + 282, 1082), 20, fill="#3B4252", outline=wr.OUTLINE, width=5)
        wr.round_rect_outlined(d, (train_x + 54, 916, train_x + 228, 938), 7, fill="#2A303C", outline=wr.OUTLINE, width=4)
        wr.round_rect_outlined(d, (train_x + 4, 1018, train_x + 278, 1030), 2, fill="#64748B", outline=None)
        wr.round_rect_outlined(d, (train_x + 34, 956, train_x + 248, 1006), 8, fill="#586375", outline=wr.OUTLINE, width=3.5)
        for wx in (train_x + 56, train_x + 98, train_x + 186, train_x + 228):
            d.ellipse([(wx - 11) * SS, (1076 - 11) * SS, (wx + 11) * SS, (1076 + 11) * SS], fill="#1E232D", outline=wr.OUTLINE, width=int(3 * SS))
        for lx in (train_x + 42, train_x + 240):
            wr.draw_soft_radial_glow(canvas, lx, 1052, 26, 26, "#EF4444", alpha_max=0.82)
        d = ImageDraw.Draw(canvas, "RGBA")
        for lx in (train_x + 42, train_x + 240):
            d.ellipse([(lx - 7.5) * SS, (1052 - 7.5) * SS, (lx + 7.5) * SS, (1052 + 7.5) * SS], fill="#EF4444")

    # Warm wooden footpath
    d.rectangle([0, 1180 * SS, wr.RW, wr.RH], fill="#E8BE9E")
    d.polygon([(0, 1255 * SS), (wr.RW, 1225 * SS), (wr.RW, 1440 * SS), (0, 1485 * SS)], fill="#C59F7E", outline=wr.OUTLINE)
    for px in range(40, 1080, 74):
        d.line([(px * SS, 1250 * SS), ((px - 36) * SS, 1465 * SS)], fill="#A88160", width=int(3.5 * SS))

    if trail_marker:
        # Sunlit wooden trail marker reading HOME ->
        wr.round_rect_outlined(d, (830, 1140, 854, 1345), 6, fill="#7C5E4D", outline=wr.OUTLINE, width=5)
        wr.round_rect_outlined(d, (755, 1125, 955, 1192), 10, fill="#D9B38C", outline=wr.OUTLINE, width=5)
        d.text((855 * SS, 1158 * SS), "HOME →", fill=wr.OUTLINE, font=wr.load_font(wr.FONT_DIN, 32), anchor="mm")

    # Scarf blooms smoothly from faded #607B9C -> vivid #2563EB / #38BDF8!
    sc_main = lerp_hex(wr.SCARF_V3[0], wr.SCARF_V4[0], scarf_bloom)
    sc_hi = lerp_hex(wr.SCARF_V3[1], wr.SCARF_V4[1], scarf_bloom)

    bob = abs(math.sin(t_global * 4.5)) * -8.0
    wr.draw_contact_shadow(canvas, him_cx, 1352, 70, 15, alpha=42)
    d = ImageDraw.Draw(canvas, "RGBA")
    wr.draw_chr01_him(
        d, cx=him_cx, y_foot=1348 + bob, scale=1.18 if not trail_marker else 0.92,
        pose="walking", scarf_colors=(sc_main, sc_hi), frayed=(scarf_bloom < 0.35),
        eye_mode="bright", scarf_wind=-0.65 - 0.14 * math.sin(t_global * 3.8),
        holding_suitcase_right=True,
    )

    # Golden drifting morning dust motes
    rng = random.Random(21)
    ov = Image.new("RGBA", (wr.RW, wr.RH), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for i in range(36):
        mx = rng.uniform(60, 1020) + math.sin(t_global * 0.6 + i) * 18
        my = (rng.uniform(220, 1120) - t_global * 14) % 920 + 200
        mr = rng.uniform(2.5, 6.0)
        od.ellipse([(mx - mr) * SS, (my - mr) * SS, (mx + mr) * SS, (my + mr) * SS], fill=(255, 252, 235, 135))
    canvas.alpha_composite(ov)

    if subtitle_lines:
        wr.draw_poetic_subtitle(canvas, subtitle_lines, y_center_pct=80.0, font_size=44, trailing_blue_dot=trailing_dot)
    return canvas


def shot_17(t: float) -> Image.Image:
    """00:44.8–00:49.0 (4.2s thesis hold): Train glides left, scarf blooms vivid blue, 2-line proverb."""
    p = clamp01(t / 4.2)
    train_x = lerp(140, -190, ease_out_cubic(p))
    him_cx = lerp(420, 620, p)
    bloom = ease_out_cubic(clamp01(t / 1.8))
    lines = ["The longer you stay on the wrong train,", "the costlier the trip home."] if t >= 0.35 else []
    img = _render_sunrise_scene(44.8 + t, him_cx=him_cx, train_x=train_x, subtitle_lines=lines, scarf_bloom=bloom)
    if t < 0.55:
        prev = shot_16(2.59)
        img = blend_images(prev, img, smoothstep(t / 0.55))
    return img


def shot_18(t: float) -> Image.Image:
    """00:49.0–00:52.0: Serene hold, HOME → marker, 'Which stop are you at?' + pulsing dot, smooth fade."""
    p = clamp01(t / 3.0)
    him_cx = lerp(490, 660, p)
    pulse_dot = (math.sin(t * 4.5) > -0.35)
    img = _render_sunrise_scene(
        49.0 + t, him_cx=him_cx, train_x=-400,
        subtitle_lines=["Which stop are you at?"],
        trailing_dot=pulse_dot, trail_marker=True, scarf_bloom=1.0,
    )
    # Gentle smooth fade to dark stillness 00:50.9 -> 00:52.0
    if t > 1.9:
        fp = smoothstep((t - 1.9) / 1.1)
        fade_bg = Image.new("RGBA", (wr.RW, wr.RH), (18, 20, 26, 255))
        img = blend_images(img, fade_bg, fp)
    return img


# Exact contiguous timeline table mirroring 03_storyboard/storyboard.json (52.0s)
TIMELINE = [
    (0.0, 2.8, shot_01),
    (2.8, 5.2, shot_02),
    (5.2, 8.2, shot_03),
    (8.2, 10.6, shot_04),
    (10.6, 13.6, shot_05),
    (13.6, 16.2, shot_06),
    (16.2, 18.8, shot_07),
    (18.8, 21.6, shot_08),
    (21.6, 24.6, shot_09),
    (24.6, 27.2, shot_10),
    (27.2, 30.0, shot_11),
    (30.0, 32.8, shot_12),
    (32.8, 35.0, shot_13),
    (35.0, 37.6, shot_14),
    (37.6, 42.2, shot_15),
    (42.2, 44.8, shot_16),
    (44.8, 49.0, shot_17),
    (49.0, 52.0, shot_18),
]


def render_frame_at(t_sec: float) -> Image.Image:
    for s, e, fn in TIMELINE:
        if t_sec < e or e == 52.0:
            return fn(max(0.0, t_sec - s))
    return shot_18(3.0)


def render_video(out_mp4: Path, sample_every: int = 1) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS),
        "-i", "-",
        "-c:v", "libx264", "-preset", "medium", "-crf", "17",
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
        "-movflags", "+faststart",
        str(out_mp4),
    ]
    print(f"Streaming {TOTAL_FRAMES} frames ({W}x{H} @ {FPS}fps) -> {out_mp4}")
    t0 = time.time()
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None
    try:
        for i in range(0, TOTAL_FRAMES, sample_every):
            t_sec = i / FPS
            img = render_frame_at(t_sec)
            rgb = img.resize((W, H), Image.Resampling.LANCZOS).convert("RGB")
            proc.stdin.write(rgb.tobytes())
            if i % 150 == 0 or i == TOTAL_FRAMES - 1:
                el = time.time() - t0
                fps_eff = (i + 1) / max(el, 1e-4)
                print(f"  Frame {i+1:4d}/{TOTAL_FRAMES}  (t={t_sec:5.2f}s)  elapsed={el:5.1f}s  rate={fps_eff:.1f} fps", flush=True)
    finally:
        proc.stdin.close()
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"FFmpeg exited with code {rc}")
    print(f"Rendered video in {time.time()-t0:.1f}s -> {out_mp4} ({out_mp4.stat().st_size/1e6:.2f} MB)")


if __name__ == "__main__":
    out_video = OUT_DIR / "wrong_train_video_only.mp4"
    render_video(out_video)
