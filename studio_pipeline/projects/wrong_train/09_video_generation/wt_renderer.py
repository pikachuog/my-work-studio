"""
WRONG TRAIN (PRJ-WRONG-TRAIN) — Modular 2D Minimalist Stickman Cinema Renderer
Generates high-craft 2x-supersampled (2160x3840 -> 1080x1920) vertical 9:16 frames
strictly locked to 00_orchestrator/global_style_guide.md, 02_character_design/character_sheet.json,
07_environment/environment_sheet.json, and 03_storyboard/storyboard.json.

ZERO mouths. ZERO lips. ZERO villain smirks.
"""

from __future__ import annotations

import math
import random
from pathlib import Path
from typing import Tuple, List, Optional

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# ---------------------------------------------------------------------------
# Constants & Palette Locks
# ---------------------------------------------------------------------------
W, H = 1080, 1920
SS = 2  # 2x supersampling for silky vector-grade ink outlines
RW, RH = W * SS, H * SS

OUTLINE = "#14161D"
WHITE_PAPER = "#FAF8F5"
TICKET_WHITE = "#F8FAFC"
TICKET_EDGE = "#CBD5E1"

# Character scarf progression (CHR-01)
SCARF_V1 = ("#3B82F6", "#60A5FA")
SCARF_V2 = ("#7B96B4", "#96AEC7")
SCARF_V3 = ("#607B9C", "#7892B0")
SCARF_V4 = ("#2563EB", "#38BDF8")

# Character bow progression (CHR-02)
BOW_V1 = ("#E14957", "#F0707C")
BOW_V2 = ("#B8535E", "#CD727C")
BAG_COL = "#4A4E59"

# Communication UI
HIM_BUBBLE_FILL = "#EEF6FF"
HIM_BUBBLE_BORDER = "#3B82F6"
HER_BUBBLE_FILL = "#FFF1F2"
HER_BUBBLE_BORDER = "#D94857"

# Fonts (Windows verified)
FONTS_DIR = Path(r"C:\Windows\Fonts")
FONT_DIN = str(FONTS_DIR / "bahnschrift.ttf")
FONT_HIM = str(FONTS_DIR / "Candarab.ttf")
FONT_HIM_REG = str(FONTS_DIR / "Candara.ttf")
FONT_HER = str(FONTS_DIR / "segoeuisl.ttf")
FONT_HER_MED = str(FONTS_DIR / "segoeui.ttf")
FONT_THOUGHT = str(FONTS_DIR / "georgiai.ttf")
FONT_SUB = str(FONTS_DIR / "georgiai.ttf")
FONT_SUB_BOLD = str(FONTS_DIR / "georgiaz.ttf")
FONT_LABEL = str(FONTS_DIR / "segoeuib.ttf")

# ---------------------------------------------------------------------------
# Color & Texture Helpers
# ---------------------------------------------------------------------------
def hex_rgb(h: str) -> Tuple[int, int, int]:
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def hex_rgba(h: str, a: int = 255) -> Tuple[int, int, int, int]:
    r, g, b = hex_rgb(h)
    return r, g, b, a


def lerp_rgb(c1: str, c2: str, t: float) -> Tuple[int, int, int]:
    r1, g1, b1 = hex_rgb(c1)
    r2, g2, b2 = hex_rgb(c2)
    t = max(0.0, min(1.0, t))
    return (
        int(r1 + (r2 - r1) * t),
        int(g1 + (g2 - g1) * t),
        int(b1 + (b2 - b1) * t),
    )


def load_font(path: str, size_1080: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, int(size_1080 * SS))


_GRAIN_CACHE: Optional[np.ndarray] = None


def get_paper_grain() -> np.ndarray:
    """Subtle cold-press watercolor paper grain centered around 0 (cached)."""
    global _GRAIN_CACHE
    if _GRAIN_CACHE is not None:
        return _GRAIN_CACHE
    rng = np.random.default_rng(42)
    # Fine + soft coarse paper fiber variation
    fine = rng.normal(0.0, 1.0, (RH, RW)).astype(np.float32)
    coarse_small = rng.normal(0.0, 1.0, (RH // 12, RW // 12)).astype(np.float32)
    coarse_img = Image.fromarray(((coarse_small * 28 + 128).clip(0, 255)).astype(np.uint8), mode="L")
    coarse_img = coarse_img.resize((RW, RH), Image.Resampling.BICUBIC).filter(ImageFilter.GaussianBlur(radius=6))
    coarse = (np.asarray(coarse_img, dtype=np.float32) - 128.0) / 28.0
    # Horizontal subtle watercolor wash streak
    wash_small = rng.normal(0.0, 1.0, (RH // 40, RW // 6)).astype(np.float32)
    wash_img = Image.fromarray(((wash_small * 30 + 128).clip(0, 255)).astype(np.uint8), mode="L")
    wash_img = wash_img.resize((RW, RH), Image.Resampling.BICUBIC).filter(ImageFilter.GaussianBlur(radius=18))
    wash = (np.asarray(wash_img, dtype=np.float32) - 128.0) / 30.0
    _GRAIN_CACHE = (fine * 2.8 + coarse * 3.6 + wash * 4.5).astype(np.float32)
    return _GRAIN_CACHE


def make_watercolor_bg(
    top_hex: str,
    mid_hex: str,
    bot_hex: str,
    mid_stop: float = 0.55,
    grain_strength: float = 1.0,
    vignette: float = 0.14,
) -> Image.Image:
    """Create a rich soft watercolor vertical gradient with subtle cold-press grain."""
    y = np.linspace(0.0, 1.0, RH, dtype=np.float32)[:, None]
    r1, g1, b1 = hex_rgb(top_hex)
    r2, g2, b2 = hex_rgb(mid_hex)
    r3, g3, b3 = hex_rgb(bot_hex)

    t1 = np.clip(y / max(mid_stop, 1e-4), 0.0, 1.0)
    t2 = np.clip((y - mid_stop) / max(1.0 - mid_stop, 1e-4), 0.0, 1.0)

    r = np.where(y <= mid_stop, r1 + (r2 - r1) * t1, r2 + (r3 - r2) * t2)
    g = np.where(y <= mid_stop, g1 + (g2 - g1) * t1, g2 + (g3 - g2) * t2)
    b = np.where(y <= mid_stop, b1 + (b2 - b1) * t1, b2 + (b3 - b2) * t2)

    arr = np.empty((RH, RW, 3), dtype=np.float32)
    grain = get_paper_grain() * grain_strength
    arr[:, :, 0] = r + grain
    arr[:, :, 1] = g + grain
    arr[:, :, 2] = b + grain

    if vignette > 0:
        yy = (np.linspace(-1.0, 1.0, RH, dtype=np.float32))[:, None]
        xx = (np.linspace(-1.0, 1.0, RW, dtype=np.float32))[None, :]
        dist2 = xx * xx * 0.72 + yy * yy * 0.55
        vig = np.clip(1.0 - dist2 * vignette, 0.55, 1.0)
        arr *= vig[:, :, None]

    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")


def draw_soft_radial_glow(
    canvas: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    color_hex: str,
    alpha_max: float = 0.35,
) -> None:
    """Add soft feathered elliptical glow onto RGBA canvas (coordinates in 1080p)."""
    overlay = Image.new("RGBA", (RW, RH), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    r, g, b = hex_rgb(color_hex)
    steps = 18
    for i in range(steps, 0, -1):
        f = i / steps
        a = int(255 * alpha_max * (1.0 - f) ** 1.7 / steps * 2.8)
        a = max(0, min(255, a))
        x0 = (cx - rx * f) * SS
        y0 = (cy - ry * f) * SS
        x1 = (cx + rx * f) * SS
        y1 = (cy + ry * f) * SS
        od.ellipse([x0, y0, x1, y1], fill=(r, g, b, a))
    canvas.alpha_composite(overlay)


# ---------------------------------------------------------------------------
# Ink Drawing Primitives (coords in 1080p space -> scaled by SS)
# ---------------------------------------------------------------------------
def thick_line(
    draw: ImageDraw.ImageDraw,
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    width: float,
    color=OUTLINE,
) -> None:
    """Smooth rounded-cap line segment."""
    x1, y1 = p1[0] * SS, p1[1] * SS
    x2, y2 = p2[0] * SS, p2[1] * SS
    w = max(1, int(round(width * SS)))
    draw.line([(x1, y1), (x2, y2)], fill=color, width=w)
    r = w / 2.0
    draw.ellipse([x1 - r, y1 - r, x1 + r, y1 + r], fill=color)
    draw.ellipse([x2 - r, y2 - r, x2 + r, y2 + r], fill=color)


def poly_capsule(
    draw: ImageDraw.ImageDraw,
    pts: List[Tuple[float, float]],
    width: float,
    color=OUTLINE,
) -> None:
    for i in range(len(pts) - 1):
        thick_line(draw, pts[i], pts[i + 1], width, color)


def round_rect_outlined(
    draw: ImageDraw.ImageDraw,
    box: Tuple[float, float, float, float],
    radius: float,
    fill=None,
    outline=OUTLINE,
    width: float = 4.0,
) -> None:
    x0, y0, x1, y1 = [v * SS for v in box]
    draw.rounded_rectangle(
        [x0, y0, x1, y1],
        radius=radius * SS,
        fill=fill,
        outline=outline,
        width=max(1, int(round(width * SS))) if outline else 0,
    )


def bezier_points(
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    p3: Tuple[float, float],
    n: int = 40,
) -> List[Tuple[float, float]]:
    pts = []
    for i in range(n + 1):
        t = i / n
        mt = 1.0 - t
        x = mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0]
        y = mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1]
        pts.append((x, y))
    return pts


def round_rect_alpha(
    canvas: Image.Image,
    box: Tuple[float, float, float, float],
    radius: float,
    fill_rgba: Tuple[int, int, int, int],
) -> None:
    """Properly alpha-composited translucent rounded rectangle (avoids PIL overwrite bug)."""
    ov = Image.new("RGBA", (RW, RH), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    x0, y0, x1, y1 = [v * SS for v in box]
    od.rounded_rectangle([x0, y0, x1, y1], radius=radius * SS, fill=fill_rgba)
    canvas.alpha_composite(ov)


def rect_alpha(
    canvas: Image.Image,
    box: Tuple[float, float, float, float],
    fill_rgba: Tuple[int, int, int, int],
) -> None:
    """Properly alpha-composited translucent rectangle."""
    ov = Image.new("RGBA", (RW, RH), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    x0, y0, x1, y1 = [v * SS for v in box]
    od.rectangle([x0, y0, x1, y1], fill=fill_rgba)
    canvas.alpha_composite(ov)


def draw_ticket_ribbon(
    draw: ImageDraw.ImageDraw,
    pts: List[Tuple[float, float]],
    width: float = 28.0,
    stamp_text: Optional[str] = None,
    stamp_idx: Optional[int] = None,
    stamp_size: int = 18,
    shadow_alpha: int = 45,
    torn_start: bool = False,
    torn_end: bool = False,
) -> None:
    """Draw continuous crisp white thermal return-ticket paper ribbon with dark ink edge."""
    # Soft drop shadow
    if shadow_alpha > 0:
        sh_ov = Image.new("RGBA", (RW, RH), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh_ov)
        sh = [(x + 4, y + 6) for (x, y) in pts]
        poly_capsule(sd, sh, width + 3, (10, 12, 20, shadow_alpha))
        draw._image.alpha_composite(sh_ov)
    # Outer charcoal ink border
    poly_capsule(draw, pts, width + 7, OUTLINE)
    # Crisp white paper fill
    poly_capsule(draw, pts, width, TICKET_WHITE)
    # Subtle side edge sheen line
    inner_pts = [(x, y + width * 0.28) for (x, y) in pts]
    for i in range(len(inner_pts) - 1):
        x1, y1 = inner_pts[i][0] * SS, inner_pts[i][1] * SS
        x2, y2 = inner_pts[i + 1][0] * SS, inner_pts[i + 1][1] * SS
        draw.line([(x1, y1), (x2, y2)], fill=TICKET_EDGE, width=max(1, int(2 * SS)))

    # Optional crisp jagged paper-tear teeth at torn ends!
    for flag, idx_a, idx_b in ((torn_start, 0, 1), (torn_end, -1, -2)):
        if flag and len(pts) >= 2:
            ax, ay = pts[idx_a]
            bx, by = pts[idx_b]
            dx, dy = ax - bx, ay - by
            dlen = max(1e-4, math.hypot(dx, dy))
            ux, uy = dx / dlen, dy / dlen
            nx, ny = -uy, ux
            hw = width * 0.56
            teeth = []
            n_teeth = 5
            for i in range(n_teeth + 1):
                frac = -1.0 + 2.0 * (i / n_teeth)
                ext = 11.0 if i % 2 == 1 else -4.0
                teeth.append(((ax + nx * hw * frac + ux * ext) * SS, (ay + ny * hw * frac + uy * ext) * SS))
            base_l = ((ax - nx * hw - ux * 6) * SS, (ay - ny * hw - uy * 6) * SS)
            base_r = ((ax + nx * hw - ux * 6) * SS, (ay + ny * hw - uy * 6) * SS)
            draw.polygon([base_l, *teeth, base_r], fill=TICKET_WHITE, outline=OUTLINE, width=max(2, int(2.8 * SS)))

    if stamp_text and stamp_idx is not None and 0 <= stamp_idx < len(pts):
        f = load_font(FONT_DIN, stamp_size)
        sx, sy = pts[stamp_idx]
        # Crisp subtle white backing pill so stamp stays perfectly legible even near curve edge
        bb = draw.textbbox((0, 0), stamp_text, font=f)
        tw = (bb[2] - bb[0]) / SS
        th = (bb[3] - bb[1]) / SS
        round_rect_outlined(
            draw,
            (sx - tw / 2 - 12, sy - th / 2 - 6, sx + tw / 2 + 12, sy + th / 2 + 6),
            6,
            fill=TICKET_WHITE,
            outline=OUTLINE,
            width=2.8,
        )
        draw.text((sx * SS, sy * SS), stamp_text, fill=OUTLINE, font=f, anchor="mm")


def draw_contact_shadow(canvas: Image.Image, cx: float, cy: float, rx: float, ry: float, alpha: int = 42) -> None:
    ov = Image.new("RGBA", (RW, RH), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.ellipse([(cx - rx) * SS, (cy - ry) * SS, (cx + rx) * SS, (cy + ry) * SS], fill=(10, 12, 20, alpha))
    canvas.alpha_composite(ov)


# ---------------------------------------------------------------------------
# Architectural Environment Elements
# ---------------------------------------------------------------------------
def draw_split_flap_board(
    canvas: Image.Image,
    cx: float,
    cy: float,
    text: str,
    width_px: float = 720,
    height_px: float = 104,
    board_bg: str = "#1C2029",
    text_col: str = "#F8FAFC",
    accent_bar: Optional[str] = None,
    sub_label: Optional[str] = None,
    font_size: int = 40,
) -> None:
    """Authentic mechanical DIN split-flap station departure board."""
    d = ImageDraw.Draw(canvas, "RGBA")
    x0, y0 = cx - width_px / 2, cy - height_px / 2
    x1, y1 = cx + width_px / 2, cy + height_px / 2

    # Hanging steel rods
    rod_w = 8
    thick_line(d, (cx - width_px * 0.34, 0), (cx - width_px * 0.34, y0), rod_w, "#2C323F")
    thick_line(d, (cx + width_px * 0.34, 0), (cx + width_px * 0.34, y0), rod_w, "#2C323F")

    # Outer soft shadow
    round_rect_outlined(d, (x0 + 6, y0 + 10, x1 + 6, y1 + 10), 16, fill=(10, 12, 18, 95), outline=None)
    # Main steel housing
    round_rect_outlined(d, (x0, y0, x1, y1), 14, fill=board_bg, outline=OUTLINE, width=6)

    # Inner recessed panel
    pad = 10
    round_rect_outlined(d, (x0 + pad, y0 + pad, x1 - pad, y1 - pad), 8, fill="#12151C", outline="#323846", width=2)

    # Horizontal split-flap seam across middle
    mid_y = (y0 + y1) / 2
    d.line([((x0 + pad + 2) * SS, mid_y * SS), ((x1 - pad - 2) * SS, mid_y * SS)], fill="#07090D", width=int(2.2 * SS))

    # Optional subtle accent indicator strip on left
    if accent_bar:
        round_rect_outlined(d, (x0 + 20, y0 + 24, x0 + 30, y1 - 24), 4, fill=accent_bar, outline=None)

    f = load_font(FONT_DIN, font_size)
    tx = (cx + (10 if accent_bar else 0)) * SS
    ty = (mid_y + (2 if not sub_label else -12)) * SS
    d.text((tx, ty), text, fill=text_col, font=f, anchor="mm")

    if sub_label:
        fs = load_font(FONT_DIN, 20)
        d.text((tx, (mid_y + 24) * SS), sub_label, fill="#94A3B8", font=fs, anchor="mm")

    # Tiny hinge rivets at split-flap seam
    for rx in (x0 + 16, x1 - 16):
        d.ellipse([(rx - 3.5) * SS, (mid_y - 3.5) * SS, (rx + 3.5) * SS, (mid_y + 3.5) * SS], fill="#475569")


def draw_carriage_window(
    draw: ImageDraw.ImageDraw,
    box: Tuple[float, float, float, float],
    sky_top: str,
    sky_bot: str,
    frame_col: str = "#ECE3E7",
    radius: float = 34,
    reflection_alpha: int = 38,
    cyan_seam: bool = False,
    fog_alpha: int = 0,
    exterior_trees: bool = False,
) -> None:
    """Rounded commuter train panoramic window with sky gradient and subtle diagonal sheen."""
    x0, y0, x1, y1 = box
    # Outer trim
    round_rect_outlined(draw, (x0 - 12, y0 - 12, x1 + 12, y1 + 12), radius + 10, fill=frame_col, outline=OUTLINE, width=6)

    # Clipped sky interior
    iw, ih = int((x1 - x0) * SS), int((y1 - y0) * SS)
    win = Image.new("RGBA", (iw, ih), (0, 0, 0, 0))
    wd = ImageDraw.Draw(win)
    # Vertical gradient sky
    for py in range(0, ih, 2):
        t = py / max(ih - 1, 1)
        col = lerp_rgb(sky_top, sky_bot, t)
        wd.rectangle([0, py, iw, py + 2], fill=(*col, 255))

    if exterior_trees:
        # Soft pastel mint courtyard hills/trees outside window
        wd.ellipse([-iw * 0.1, ih * 0.58, iw * 0.45, ih * 1.15], fill=hex_rgba("#B8DEC9", 230))
        wd.ellipse([iw * 0.35, ih * 0.62, iw * 1.15, ih * 1.2], fill=hex_rgba("#CBE5D7", 240))
        wd.ellipse([iw * 0.12, ih * 0.52, iw * 0.38, ih * 0.78], fill=hex_rgba("#A8D5BE", 235))

    if fog_alpha > 0:
        fov = Image.new("RGBA", (iw, ih), (235, 240, 245, fog_alpha))
        win.alpha_composite(fov)

    # Diagonal glass reflection bands (properly alpha-composited!)
    if reflection_alpha > 0:
        rov = Image.new("RGBA", (iw, ih), (0, 0, 0, 0))
        rd = ImageDraw.Draw(rov)
        poly1 = [(iw * 0.12, 0), (iw * 0.24, 0), (iw * 0.04, ih), (-iw * 0.08, ih)]
        poly2 = [(iw * 0.62, 0), (iw * 0.69, 0), (iw * 0.49, ih), (iw * 0.42, ih)]
        rd.polygon(poly1, fill=(255, 255, 255, reflection_alpha))
        rd.polygon(poly2, fill=(255, 255, 255, int(reflection_alpha * 0.65)))
        win.alpha_composite(rov)

    if cyan_seam:
        sov = Image.new("RGBA", (iw, ih), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sov)
        seam_x = iw * 0.5
        sd.rectangle([seam_x - 3 * SS, 0, seam_x + 3 * SS, ih], fill=hex_rgba("#A8C7D6", 220))
        sd.rectangle([seam_x - 10 * SS, 0, seam_x + 10 * SS, ih], fill=hex_rgba("#A8C7D6", 55))
        win.alpha_composite(sov)

    # Apply rounded mask
    mask = Image.new("L", (iw, ih), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, iw, ih], radius=radius * SS, fill=255)

    # Composite via parent image reference if available (draw._image)
    parent: Image.Image = draw._image
    parent.paste(win, (int(x0 * SS), int(y0 * SS)), mask)
    round_rect_outlined(draw, box, radius, fill=None, outline=OUTLINE, width=6)


def draw_bench_segment(
    draw: ImageDraw.ImageDraw,
    x0: float,
    y_seat: float,
    width: float,
    seat_col: str = "#EBC4D2",
    side_col: str = "#D5A7B8",
    back_h: float = 110,
) -> None:
    """Clean rounded minimalist commuter train bench segment."""
    x1 = x0 + width
    # Backrest
    round_rect_outlined(draw, (x0 + 6, y_seat - back_h, x1 - 6, y_seat + 10), 22, fill=side_col, outline=OUTLINE, width=6)
    # Subtle cushion seam highlight
    round_rect_outlined(draw, (x0 + 18, y_seat - back_h + 14, x1 - 18, y_seat - 12), 14, fill=seat_col, outline=None)
    # Seat deck
    round_rect_outlined(draw, (x0, y_seat - 14, x1, y_seat + 34), 16, fill=seat_col, outline=OUTLINE, width=6)
    # Support legs
    leg_col = "#363B47"
    round_rect_outlined(draw, (x0 + 22, y_seat + 32, x0 + 40, y_seat + 106), 6, fill=leg_col, outline=OUTLINE, width=5)
    round_rect_outlined(draw, (x1 - 40, y_seat + 32, x1 - 22, y_seat + 106), 6, fill=leg_col, outline=OUTLINE, width=5)


def draw_suitcase(
    draw: ImageDraw.ImageDraw,
    cx: float,
    y_bottom: float,
    w: float = 104,
    h: float = 76,
    body_col: str = "#6D5B54",
    tag_text: Optional[str] = None,
) -> None:
    """Small rectangular carry-on suitcase with optional worn brass '2 YEARS' tag."""
    x0, y0 = cx - w / 2, y_bottom - h
    x1, y1 = cx + w / 2, y_bottom
    # Handle arc
    round_rect_outlined(draw, (cx - 20, y0 - 20, cx + 20, y0 + 4), 8, fill=None, outline=OUTLINE, width=6)
    # Body
    round_rect_outlined(draw, (x0, y0, x1, y1), 12, fill=body_col, outline=OUTLINE, width=6)
    # Corner straps
    for sx in (x0 + 18, x1 - 28):
        round_rect_outlined(draw, (sx, y0 + 3, sx + 10, y1 - 3), 2, fill="#493B36", outline=None)
    # Brass clasp dots
    d_col = "#C8A65E"
    draw.ellipse([(cx - 5) * SS, (y0 + 12) * SS, (cx + 5) * SS, (y0 + 22) * SS], fill=d_col, outline=OUTLINE, width=int(2 * SS))
    # Subtle brass tag
    if tag_text:
        tx0, ty0 = cx + w * 0.14, y0 - 4
        thick_line(draw, (cx + 12, y0 - 12), (tx0 + 6, ty0 + 8), 2.5, "#C8A65E")
        round_rect_outlined(draw, (tx0, ty0 + 6, tx0 + 92, ty0 + 40), 7, fill="#CFA959", outline=OUTLINE, width=3.5)
        f = load_font(FONT_DIN, 17)
        draw.text(((tx0 + 46) * SS, (ty0 + 23) * SS), tag_text, fill=OUTLINE, font=f, anchor="mm")


# ---------------------------------------------------------------------------
# Character Rigs (CHR-01 HIM & CHR-02 HER) — ZERO MOUTHS!
# ---------------------------------------------------------------------------
def draw_chr01_him(
    draw: ImageDraw.ImageDraw,
    cx: float,
    y_foot: float,
    scale: float = 1.0,
    pose: str = "standing",  # standing, seated, walking, reaching, slumped, tearing
    scarf_colors: Tuple[str, str] = SCARF_V1,
    frayed: bool = False,
    head_tilt_deg: float = 0.0,
    eye_mode: str = "neutral",  # neutral, bright, tired, look_right, look_left, down
    scarf_wind: float = 0.0,  # -1..1 horizontal drift
    holding_phone: bool = False,
    holding_suitcase_right: bool = False,
    head_tint: str = WHITE_PAPER,
    body_outline_col: str = OUTLINE,
) -> dict:
    """
    Draw CHR-01 HIM (taller 1.06x stickman, sky-blue scarf, ZERO mouth, ZERO hair).
    Returns anchor points dict (head_cx, head_cy, hand_l, hand_r, neck).
    """
    s = scale * 1.06
    ink_w = max(5.5, 8.6 * s)
    head_r = 46 * s
    bc = body_outline_col

    if pose == "seated":
        hip = (cx, y_foot - 102 * s)
        shoulder_lean = 10 * s
        sh = (cx + shoulder_lean, hip[1] - 118 * s)
        neck = (sh[0] + 2 * s, sh[1] - 14 * s)
        knee_l = (cx + 58 * s, hip[1] + 8 * s)
        knee_r = (cx + 76 * s, hip[1] + 8 * s)
        foot_l = (cx + 62 * s, y_foot)
        foot_r = (cx + 82 * s, y_foot)
        # Legs
        poly_capsule(draw, [hip, knee_l, foot_l], ink_w)
        poly_capsule(draw, [hip, knee_r, foot_r], ink_w)
        # Feet ovals
        for fx, fy in (foot_l, foot_r):
            draw.ellipse([(fx - 8 * s) * SS, (fy - 8 * s) * SS, (fx + 18 * s) * SS, (fy + 6 * s) * SS], fill=OUTLINE)
        # Torso slightly rounded forward
        poly_capsule(draw, [hip, ((hip[0] + sh[0]) / 2 - 4 * s, (hip[1] + sh[1]) / 2), sh], ink_w + 1.5 * s)
        if holding_phone:
            arm_l = [sh, (sh[0] + 24 * s, sh[1] + 46 * s), (sh[0] + 54 * s, sh[1] + 40 * s)]
            arm_r = [sh, (sh[0] + 36 * s, sh[1] + 52 * s), (sh[0] + 62 * s, sh[1] + 44 * s)]
        else:
            arm_l = [sh, (sh[0] + 18 * s, sh[1] + 58 * s), (sh[0] + 42 * s, hip[1] - 6 * s)]
            arm_r = [sh, (sh[0] - 8 * s, sh[1] + 56 * s), (sh[0] + 12 * s, hip[1] - 2 * s)]
        poly_capsule(draw, arm_l, ink_w * 0.88)
        poly_capsule(draw, arm_r, ink_w * 0.88)
        hand_l, hand_r = arm_l[-1], arm_r[-1]
        if holding_phone:
            px, py = hand_r
            round_rect_outlined(draw, (px - 7 * s, py - 24 * s, px + 14 * s, py + 8 * s), 4 * s, fill="#1E293B", outline=OUTLINE, width=3.5 * s)
            round_rect_outlined(draw, (px - 3 * s, py - 19 * s, px + 10 * s, py + 2 * s), 2 * s, fill="#CBE5FF", outline=None)
    elif pose == "slumped":
        hip = (cx - 10 * s, y_foot - 165 * s)
        sh = (cx + 12 * s, hip[1] - 122 * s)
        neck = (sh[0] + 8 * s, sh[1] - 10 * s)
        poly_capsule(draw, [hip, (cx - 18 * s, y_foot - 82 * s), (cx - 22 * s, y_foot)], ink_w)
        poly_capsule(draw, [hip, (cx + 12 * s, y_foot - 82 * s), (cx + 18 * s, y_foot)], ink_w)
        poly_capsule(draw, [hip, (cx - 6 * s, hip[1] - 64 * s), sh], ink_w + 1.5 * s)
        arm_l = [sh, (sh[0] + 16 * s, sh[1] + 62 * s), (sh[0] + 34 * s, sh[1] + 112 * s)]
        arm_r = [sh, (sh[0] - 14 * s, sh[1] + 62 * s), (sh[0] + 4 * s, sh[1] + 116 * s)]
        poly_capsule(draw, arm_l, ink_w * 0.88)
        poly_capsule(draw, arm_r, ink_w * 0.88)
        hand_l, hand_r = arm_l[-1], arm_r[-1]
    elif pose == "walking":
        hip = (cx, y_foot - 178 * s)
        sh = (cx + 14 * s, hip[1] - 130 * s)
        neck = (sh[0] + 4 * s, sh[1] - 14 * s)
        # Stride legs
        poly_capsule(draw, [hip, (cx - 22 * s, y_foot - 88 * s), (cx - 48 * s, y_foot)], ink_w)
        poly_capsule(draw, [hip, (cx + 30 * s, y_foot - 88 * s), (cx + 46 * s, y_foot)], ink_w)
        for fx in (cx - 48 * s, cx + 46 * s):
            draw.ellipse([(fx - 8 * s) * SS, (y_foot - 8 * s) * SS, (fx + 18 * s) * SS, (y_foot + 6 * s) * SS], fill=OUTLINE)
        poly_capsule(draw, [hip, sh], ink_w + 1.5 * s)
        arm_l = [sh, (sh[0] - 16 * s, sh[1] + 58 * s), (sh[0] - 28 * s, sh[1] + 106 * s)]
        arm_r = [sh, (sh[0] + 22 * s, sh[1] + 54 * s), (sh[0] + 34 * s, sh[1] + 104 * s)]
        poly_capsule(draw, arm_l, ink_w * 0.88)
        poly_capsule(draw, arm_r, ink_w * 0.88)
        hand_l, hand_r = arm_l[-1], arm_r[-1]
        if holding_suitcase_right:
            draw_suitcase(draw, hand_r[0] + 6 * s, hand_r[1] + 78 * s, w=96 * s, h=68 * s, body_col="#7C5E4D")
    elif pose == "reaching":
        hip = (cx, y_foot - 178 * s)
        sh = (cx + 12 * s, hip[1] - 130 * s)
        neck = (sh[0] + 4 * s, sh[1] - 14 * s)
        poly_capsule(draw, [hip, (cx - 18 * s, y_foot - 88 * s), (cx - 26 * s, y_foot)], ink_w)
        poly_capsule(draw, [hip, (cx + 20 * s, y_foot - 88 * s), (cx + 26 * s, y_foot)], ink_w)
        poly_capsule(draw, [hip, sh], ink_w + 1.5 * s)
        # Left arm resting calmly slightly back
        arm_l = [sh, (sh[0] - 18 * s, sh[1] + 58 * s), (sh[0] - 14 * s, sh[1] + 110 * s)]
        # Right arm reaching forward toward rail
        arm_r = [sh, (sh[0] + 58 * s, sh[1] + 16 * s), (sh[0] + 116 * s, sh[1] + 8 * s)]
        poly_capsule(draw, arm_l, ink_w * 0.88, bc)
        poly_capsule(draw, arm_r, ink_w * 0.88, bc)
        hand_l, hand_r = arm_l[-1], arm_r[-1]
    elif pose == "tearing":
        hip = (cx, y_foot - 178 * s)
        sh = (cx, hip[1] - 132 * s)
        neck = (cx, sh[1] - 14 * s)
        poly_capsule(draw, [hip, (cx - 24 * s, y_foot - 88 * s), (cx - 32 * s, y_foot)], ink_w, bc)
        poly_capsule(draw, [hip, (cx + 24 * s, y_foot - 88 * s), (cx + 32 * s, y_foot)], ink_w, bc)
        for fx in (cx - 32 * s, cx + 32 * s):
            draw.ellipse([(fx - 10 * s) * SS, (y_foot - 8 * s) * SS, (fx + 14 * s) * SS, (y_foot + 6 * s) * SS], fill=bc)
        poly_capsule(draw, [hip, sh], ink_w + 1.5 * s, bc)
        # Raised outward pulling arms cleanly tearing paper!
        arm_l = [sh, (cx - 56 * s, sh[1] + 18 * s), (cx - 108 * s, sh[1] - 8 * s)]
        arm_r = [sh, (cx + 42 * s, sh[1] + 28 * s), (cx + 76 * s, sh[1] + 6 * s)]
        poly_capsule(draw, arm_l, ink_w * 0.88, bc)
        poly_capsule(draw, arm_r, ink_w * 0.88, bc)
        hand_l, hand_r = arm_l[-1], arm_r[-1]
    else:  # standing
        hip = (cx, y_foot - 178 * s)
        sh = (cx, hip[1] - 132 * s)
        neck = (cx, sh[1] - 14 * s)
        poly_capsule(draw, [hip, (cx - 20 * s, y_foot - 88 * s), (cx - 22 * s, y_foot)], ink_w)
        poly_capsule(draw, [hip, (cx + 20 * s, y_foot - 88 * s), (cx + 22 * s, y_foot)], ink_w)
        for fx in (cx - 22 * s, cx + 22 * s):
            draw.ellipse([(fx - 10 * s) * SS, (y_foot - 8 * s) * SS, (fx + 14 * s) * SS, (y_foot + 6 * s) * SS], fill=OUTLINE)
        poly_capsule(draw, [hip, sh], ink_w + 1.5 * s)
        arm_l = [sh, (cx - 26 * s, sh[1] + 58 * s), (cx - 12 * s, sh[1] + 108 * s)]
        arm_r = [sh, (cx + 26 * s, sh[1] + 58 * s), (cx + 12 * s, sh[1] + 108 * s)]
        poly_capsule(draw, arm_l, ink_w * 0.88)
        poly_capsule(draw, arm_r, ink_w * 0.88)
        hand_l, hand_r = arm_l[-1], arm_r[-1]

    # Blue Scarf (immutable signature accessory!)
    sc_main, sc_hi = scarf_colors
    wx = scarf_wind * 88 * s
    # Trailing tail 1 (longer primary tail)
    t1 = bezier_points(
        (neck[0] - 10 * s, neck[1] + 8 * s),
        (neck[0] - 32 * s + wx * 0.5, neck[1] + 48 * s),
        (neck[0] - 18 * s + wx * 0.9, neck[1] + 92 * s),
        (neck[0] - 34 * s + wx * 1.15, neck[1] + 126 * s - abs(scarf_wind) * 28 * s),
        n=20,
    )
    # Trailing tail 2 (shorter secondary tail)
    t2 = bezier_points(
        (neck[0] + 6 * s, neck[1] + 8 * s),
        (neck[0] - 10 * s + wx * 0.4, neck[1] + 42 * s),
        (neck[0] + 2 * s + wx * 0.72, neck[1] + 72 * s),
        (neck[0] - 12 * s + wx * 0.95, neck[1] + 96 * s - abs(scarf_wind) * 20 * s),
        n=16,
    )
    for tpts, tw in ((t1, 18 * s), (t2, 13 * s)):
        poly_capsule(draw, tpts, tw + 7 * s, OUTLINE)
        poly_capsule(draw, tpts, tw, sc_main)
        # Subtle inner highlight ribbon line
        hi_pts = [(x, y - tw * 0.18) for (x, y) in tpts]
        poly_capsule(draw, hi_pts, tw * 0.25, sc_hi)

    # Frayed loose threads for CHR-01-V3!
    if frayed:
        ex, ey = t1[-1]
        for dx, dy in ((-14, 16), (-2, 22), (10, 15)):
            fx = ex + (dx + scarf_wind * 18) * s
            fy = ey + dy * s
            thick_line(draw, (ex, ey), (fx, fy), max(1.6, 2.2 * s), sc_main)

    # Wrapped neck collar loop
    round_rect_outlined(
        draw,
        (neck[0] - 30 * s, neck[1] - 10 * s, neck[0] + 30 * s, neck[1] + 22 * s),
        14 * s,
        fill=sc_main,
        outline=OUTLINE,
        width=max(4, 5.2 * s),
    )
    # Soft collar highlight
    round_rect_outlined(
        draw,
        (neck[0] - 20 * s, neck[1] - 5 * s, neck[0] + 18 * s, neck[1] + 4 * s),
        4 * s,
        fill=sc_hi,
        outline=None,
    )

    # Smooth circular head (NO hair, NO nose, NO MOUTH!)
    rad = math.radians(head_tilt_deg)
    hx = neck[0] + math.sin(rad) * head_r * 0.96
    hy = neck[1] - math.cos(rad) * head_r * 0.98
    draw.ellipse(
        [(hx - head_r) * SS, (hy - head_r) * SS, (hx + head_r) * SS, (hy + head_r) * SS],
        fill=head_tint,
        outline=OUTLINE,
        width=max(4, int(round(ink_w * 0.78 * SS))),
    )

    # Minimal dot eyes ONLY — STRICTLY ZERO MOUTH!
    eye_dx = 13 * s
    eye_off_x = 0.0
    eye_off_y = 2 * s
    if eye_mode == "look_right":
        eye_off_x = 12 * s
    elif eye_mode == "look_left":
        eye_off_x = -12 * s
    elif eye_mode == "down":
        eye_off_y = 10 * s
    elif eye_mode == "tired":
        eye_off_y = 8 * s

    er = 5.2 * s
    for side in (-1, 1):
        ex = hx + eye_off_x + side * eye_dx
        ey = hy + eye_off_y
        if eye_mode == "tired":
            # Soft calm tired slanted dashes (never angry)
            thick_line(draw, (ex - 5 * s, ey - 1 * s), (ex + 5 * s, ey + 1 * s), max(3.0, 4.0 * s), OUTLINE)
        else:
            draw.ellipse([(ex - er) * SS, (ey - er) * SS, (ex + er) * SS, (ey + er) * SS], fill=OUTLINE)
    if eye_mode == "bright":
        # Subtle delicate brow arcs (joyful, NOT cartoon)
        for side in (-1, 1):
            bx = hx + eye_off_x + side * eye_dx
            by = hy + eye_off_y - 12 * s
            draw.arc([(bx - 6 * s) * SS, (by - 4 * s) * SS, (bx + 6 * s) * SS, (by + 4 * s) * SS], 200, 340, fill=OUTLINE, width=max(2, int(2.6 * s * SS)))

    return {"head_cx": hx, "head_cy": hy, "head_r": head_r, "hand_l": hand_l, "hand_r": hand_r, "neck": neck, "sh": sh}


def draw_chr02_her(
    draw: ImageDraw.ImageDraw,
    cx: float,
    y_foot: float,
    scale: float = 1.0,
    pose: str = "seated",  # seated, standing, turned_phone, asleep_glass
    bow_colors: Tuple[str, str] = BOW_V1,
    bag_pos: str = "hip",  # hip, lap, shoulder
    eye_mode: str = "warm",  # warm, down, neutral, closed, soft_regret
    facing: float = -1.0,  # -1 left, +1 right
    head_tint: str = WHITE_PAPER,
    phone_glow: bool = False,
) -> dict:
    """
    Draw CHR-02 HER (shorter 0.94x stickman, crisp ruby RED BOW, crossbody bag,
    ZERO mouth, ZERO villain smirks).
    """
    s = scale * 0.94
    ink_w = max(5.2, 8.2 * s)
    head_r = 44 * s

    if pose in ("seated", "turned_phone", "asleep_glass"):
        hip = (cx, y_foot - 96 * s)
        lean = 12 * s * (0.6 if pose == "asleep_glass" else -0.25 if pose == "turned_phone" else -0.15)
        sh = (cx + lean, hip[1] - 118 * s)
        neck = (sh[0] + (5 * s if pose == "asleep_glass" else 0), sh[1] - 14 * s)
        knee_l = (cx + facing * 52 * s, hip[1] + 6 * s)
        knee_r = (cx + facing * 66 * s, hip[1] + 6 * s)
        foot_l = (cx + facing * 56 * s, y_foot)
        foot_r = (cx + facing * 72 * s, y_foot)
        poly_capsule(draw, [hip, knee_l, foot_l], ink_w)
        poly_capsule(draw, [hip, knee_r, foot_r], ink_w)
        for fx, fy in (foot_l, foot_r):
            draw.ellipse([(fx - 10 * s) * SS, (fy - 7 * s) * SS, (fx + 10 * s) * SS, (fy + 6 * s) * SS], fill=OUTLINE)
        # Subtle clean skirt-flare contour hint for instant silhouette differentiation
        skirt = [
            (sh[0] * 0.4 + hip[0] * 0.6 - 10 * s, hip[1] - 24 * s),
            (sh[0] * 0.4 + hip[0] * 0.6 + 10 * s, hip[1] - 24 * s),
            (hip[0] + 34 * s, hip[1] + 18 * s),
            (hip[0] - 28 * s, hip[1] + 18 * s),
        ]
        draw.polygon([(x * SS, y * SS) for x, y in skirt], fill="#383C47", outline=OUTLINE)
        poly_capsule(draw, [hip, sh], ink_w + 1.2 * s)
        if pose == "turned_phone":
            arm_l = [sh, (sh[0] + facing * 26 * s, sh[1] + 44 * s), (sh[0] + facing * 52 * s, sh[1] + 36 * s)]
            arm_r = [sh, (sh[0] + facing * 18 * s, sh[1] + 50 * s), (sh[0] + facing * 46 * s, sh[1] + 40 * s)]
        else:
            arm_l = [sh, (sh[0] + facing * 22 * s, sh[1] + 54 * s), (sh[0] + facing * 40 * s, hip[1] - 2 * s)]
            arm_r = [sh, (sh[0] - facing * 16 * s, sh[1] + 52 * s), (sh[0] + facing * 16 * s, hip[1] + 4 * s)]
        poly_capsule(draw, arm_l, ink_w * 0.85)
        poly_capsule(draw, arm_r, ink_w * 0.85)
        hand_l, hand_r = arm_l[-1], arm_r[-1]
        if pose == "turned_phone":
            px, py = hand_l
            round_rect_outlined(draw, (px - 10 * s, py - 24 * s, px + 10 * s, py + 8 * s), 4 * s, fill="#1E293B", outline=OUTLINE, width=3.5 * s)
            round_rect_outlined(draw, (px - 6 * s, py - 19 * s, px + 6 * s, py + 2 * s), 2 * s, fill="#FFE4E6", outline=None)
    else:  # standing
        hip = (cx, y_foot - 170 * s)
        sh = (cx, hip[1] - 126 * s)
        neck = (cx, sh[1] - 14 * s)
        poly_capsule(draw, [hip, (cx - 16 * s, y_foot - 86 * s), (cx - 18 * s, y_foot)], ink_w)
        poly_capsule(draw, [hip, (cx + 16 * s, y_foot - 86 * s), (cx + 18 * s, y_foot)], ink_w)
        for fx in (cx - 18 * s, cx + 18 * s):
            draw.ellipse([(fx - 10 * s) * SS, (y_foot - 7 * s) * SS, (fx + 10 * s) * SS, (y_foot + 6 * s) * SS], fill=OUTLINE)
        # Clean composed A-line silhouette hint
        skirt = [
            (cx - 10 * s, hip[1] - 28 * s),
            (cx + 10 * s, hip[1] - 28 * s),
            (cx + 28 * s, hip[1] + 28 * s),
            (cx - 28 * s, hip[1] + 28 * s),
        ]
        draw.polygon([(x * SS, y * SS) for x, y in skirt], fill="#383C47", outline=OUTLINE)
        poly_capsule(draw, [hip, sh], ink_w + 1.2 * s)
        arm_l = [sh, (cx - 24 * s, sh[1] + 54 * s), (cx - 14 * s, sh[1] + 102 * s)]
        arm_r = [sh, (cx + 24 * s, sh[1] + 54 * s), (cx + 18 * s, sh[1] + 100 * s)]
        poly_capsule(draw, arm_l, ink_w * 0.85)
        poly_capsule(draw, arm_r, ink_w * 0.85)
        hand_l, hand_r = arm_l[-1], arm_r[-1]

    # Small feather-light crossbody bag
    if bag_pos == "hip":
        bx, by = hip[0] - facing * 26 * s, hip[1] - 2 * s
        thick_line(draw, (sh[0] + facing * 6 * s, sh[1] + 6 * s), (bx, by - 14 * s), max(2.2, 3.0 * s), BAG_COL)
        round_rect_outlined(draw, (bx - 20 * s, by - 16 * s, bx + 20 * s, by + 14 * s), 8 * s, fill=BAG_COL, outline=OUTLINE, width=4 * s)
    elif bag_pos == "lap":
        bx, by = hip[0] + facing * 34 * s, hip[1] - 8 * s
        thick_line(draw, (sh[0] + facing * 8 * s, sh[1] + 8 * s), (bx - facing * 4 * s, by - 12 * s), max(2.2, 3.0 * s), BAG_COL)
        round_rect_outlined(draw, (bx - 26 * s, by - 18 * s, bx + 26 * s, by + 12 * s), 9 * s, fill=BAG_COL, outline=OUTLINE, width=4.5 * s)
    elif bag_pos == "shoulder":
        bx, by = hip[0] - facing * 24 * s, hip[1] + 4 * s
        thick_line(draw, (sh[0] - facing * 12 * s, sh[1] + 2 * s), (bx, by - 14 * s), max(2.6, 3.6 * s), BAG_COL)
        round_rect_outlined(draw, (bx - 20 * s, by - 16 * s, bx + 20 * s, by + 14 * s), 8 * s, fill=BAG_COL, outline=OUTLINE, width=4 * s)

    # Smooth circular head (NO mouth, NO smirk!)
    hx = neck[0] + (10 * s if pose == "asleep_glass" else 0)
    hy = neck[1] - head_r * 0.96
    head_fill = "#FFF4F5" if phone_glow else head_tint
    draw.ellipse(
        [(hx - head_r) * SS, (hy - head_r) * SS, (hx + head_r) * SS, (hy + head_r) * SS],
        fill=head_fill,
        outline=OUTLINE,
        width=max(4, int(round(ink_w * 0.78 * SS))),
    )

    # Crisp Ruby Red Bow perched neatly upper-right!
    bow_main, bow_hi = bow_colors
    bcx = hx + 26 * s
    bcy = hy - 34 * s
    # Two delicate ribbon tails
    thick_line(draw, (bcx, bcy + 4 * s), (bcx + 12 * s, bcy + 28 * s), 5.5 * s, bow_main)
    thick_line(draw, (bcx, bcy + 4 * s), (bcx + 24 * s, bcy + 20 * s), 5.0 * s, bow_main)
    # Left loop & right loop
    loop_l = [(bcx - 2 * s, bcy), (bcx - 26 * s, bcy - 18 * s), (bcx - 28 * s, bcy + 8 * s)]
    loop_r = [(bcx + 2 * s, bcy), (bcx + 28 * s, bcy - 14 * s), (bcx + 24 * s, bcy + 12 * s)]
    for lp in (loop_l, loop_r):
        poly_pts = [(x * SS, y * SS) for x, y in lp]
        draw.polygon(poly_pts, fill=bow_main, outline=OUTLINE, width=max(3, int(round(4.5 * s * SS))))
    # Subtle highlight slice inside left loop
    draw.ellipse([(bcx - 20 * s) * SS, (bcy - 10 * s) * SS, (bcx - 9 * s) * SS, (bcy - 2 * s) * SS], fill=bow_hi)
    # Center knot
    draw.ellipse([(bcx - 8 * s) * SS, (bcy - 8 * s) * SS, (bcx + 8 * s) * SS, (bcy + 8 * s) * SS], fill=bow_main, outline=OUTLINE, width=max(3, int(round(4.0 * s * SS))))

    # Eyes ONLY — ZERO MOUTH!
    eye_dx = 12 * s
    ey_base = hy + (8 * s if eye_mode == "down" else 3 * s)
    ex_shift = facing * 9 * s
    er = 4.6 * s
    for side in (-1, 1):
        ex = hx + ex_shift + side * eye_dx
        if eye_mode == "warm":
            # Gentle upward curved eye-smiles
            draw.arc([(ex - 7 * s) * SS, (ey_base - 6 * s) * SS, (ex + 7 * s) * SS, (ey_base + 7 * s) * SS], 200, 340, fill=OUTLINE, width=max(3, int(3.8 * s * SS)))
        elif eye_mode == "closed":
            # Peaceful exhausted closed eyelids
            draw.arc([(ex - 7 * s) * SS, (ey_base - 3 * s) * SS, (ex + 7 * s) * SS, (ey_base + 8 * s) * SS], 20, 160, fill=OUTLINE, width=max(3, int(3.5 * s * SS)))
        elif eye_mode == "soft_regret":
            # Tender gentle lowered eyes
            draw.ellipse([(ex - er * 0.9) * SS, (ey_base + 2 * s - er * 0.9) * SS, (ex + er * 0.9) * SS, (ey_base + 2 * s + er * 0.9) * SS], fill=OUTLINE)
        else:
            draw.ellipse([(ex - er) * SS, (ey_base - er) * SS, (ex + er) * SS, (ey_base + er) * SS], fill=OUTLINE)

    return {"head_cx": hx, "head_cy": hy, "head_r": head_r, "hand_l": hand_l, "hand_r": hand_r, "neck": neck, "sh": sh}


# ---------------------------------------------------------------------------
# Typography & Communication Bubbles
# ---------------------------------------------------------------------------
def draw_chat_bubble(
    canvas: Image.Image,
    text: str,
    anchor_x: float,
    anchor_y: float,
    speaker: str = "HIM",  # HIM or HER
    tail_side: str = "left",
    font_size: int = 38,
    heart_icon: bool = False,
) -> None:
    d = ImageDraw.Draw(canvas, "RGBA")
    if speaker == "HIM":
        fill_c, border_c = HIM_BUBBLE_FILL, HIM_BUBBLE_BORDER
        f = load_font(FONT_HIM, font_size)
        rad = 32
        border_w = 4.2
        pad_x, pad_y = 32, 20
    else:
        fill_c, border_c = HER_BUBBLE_FILL, HER_BUBBLE_BORDER
        f = load_font(FONT_HER_MED, font_size)
        rad = 18
        border_w = 3.2
        pad_x, pad_y = 30, 19

    bb = d.textbbox((0, 0), text, font=f)
    tw = (bb[2] - bb[0]) / SS
    th = (bb[3] - bb[1]) / SS
    bw = tw + pad_x * 2 + (36 if heart_icon else 0)
    bh = th + pad_y * 2

    x0 = anchor_x - (bw * 0.22 if tail_side == "left" else bw * 0.78)
    y0 = anchor_y - bh
    x1 = x0 + bw
    y1 = anchor_y

    # Soft grounded shadow
    round_rect_outlined(d, (x0 + 4, y0 + 7, x1 + 4, y1 + 7), rad, fill=(20, 22, 29, 36), outline=None)
    round_rect_outlined(d, (x0, y0, x1, y1), rad, fill=fill_c, outline=border_c, width=border_w)

    # Subtle tail
    if tail_side == "left":
        tx = x0 + 34
        tail = [(tx, y1 - 3), (tx - 10, y1 + 20), (tx + 18, y1 - 2)]
    else:
        tx = x1 - 34
        tail = [(tx - 14, y1 - 2), (tx + 8, y1 + 18), (tx + 2, y1 - 3)]
    d.polygon([(x * SS, y * SS) for x, y in tail], fill=fill_c)
    d.line([(tail[0][0] * SS, tail[0][1] * SS), (tail[1][0] * SS, tail[1][1] * SS)], fill=border_c, width=int(border_w * SS))
    d.line([(tail[1][0] * SS, tail[1][1] * SS), (tail[2][0] * SS, tail[2][1] * SS)], fill=border_c, width=int(border_w * SS))

    tx_text = (x0 + pad_x + tw / 2) * SS
    ty_text = ((y0 + y1) / 2 - 2) * SS
    d.text((tx_text, ty_text), text, fill=OUTLINE, font=f, anchor="mm")

    if heart_icon:
        hx = x1 - pad_x - 8
        hy = (y0 + y1) / 2
        draw_mini_heart(d, hx, hy, 12, "#E14957")


def draw_mini_heart(draw: ImageDraw.ImageDraw, cx: float, cy: float, size: float, col: str) -> None:
    s = size
    pts = []
    for i in range(40):
        t = i / 40.0 * math.tau
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append(((cx + x * s / 16) * SS, (cy + y * s / 16) * SS))
    draw.polygon(pts, fill=col)


def draw_dashed_rect(
    draw: ImageDraw.ImageDraw,
    box: Tuple[float, float, float, float],
    color: Tuple[int, int, int, int],
    width: float = 3.0,
    dash: float = 16.0,
    gap: float = 11.0,
) -> None:
    x0, y0, x1, y1 = box
    edges = [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]
    for (ax, ay), (bx, by) in edges:
        dist = math.hypot(bx - ax, by - ay)
        if dist < 1:
            continue
        ux, uy = (bx - ax) / dist, (by - ay) / dist
        pos = 0.0
        while pos < dist:
            end = min(pos + dash, dist)
            draw.line(
                [((ax + ux * pos) * SS, (ay + uy * pos) * SS), ((ax + ux * end) * SS, (ay + uy * end) * SS)],
                fill=color,
                width=max(1, int(width * SS)),
            )
            pos += dash + gap


def draw_floating_thought(
    canvas: Image.Image,
    text: str,
    cx: float,
    cy: float,
    color: str = "#F1F5F9",
    shadow_col: str = "#0F172A",
    font_size: int = 44,
) -> None:
    """Boxless italic poetic inner thought — NO border or bubble box."""
    d = ImageDraw.Draw(canvas, "RGBA")
    f = load_font(FONT_THOUGHT, font_size)
    # Soft feather shadow
    d.text(((cx + 2) * SS, (cy + 3) * SS), text, fill=hex_rgba(shadow_col, 150), font=f, anchor="mm")
    d.text((cx * SS, cy * SS), text, fill=color, font=f, anchor="mm")


def draw_poetic_subtitle(
    canvas: Image.Image,
    lines: List[str],
    y_center_pct: float = 80.0,
    text_col: str = "#FFFFFF",
    outline_col: str = "#14161D",
    font_size: int = 44,
    trailing_blue_dot: bool = False,
) -> None:
    """Crisp mobile-safe outlined poetic subtitle band (NO clunky opaque box)."""
    d = ImageDraw.Draw(canvas, "RGBA")
    f = load_font(FONT_SUB, font_size)
    cy = H * (y_center_pct / 100.0)
    line_gap = font_size * 1.38
    start_y = cy - (len(lines) - 1) * line_gap / 2
    for idx, line in enumerate(lines):
        ly = start_y + idx * line_gap
        d.text(
            (W / 2 * SS, ly * SS),
            line,
            fill=text_col,
            font=f,
            anchor="mm",
            stroke_width=max(2, int(4.5 * SS)),
            stroke_fill=outline_col,
        )
        if trailing_blue_dot and idx == len(lines) - 1:
            bb = d.textbbox((0, 0), line, font=f)
            tw = (bb[2] - bb[0]) / SS
            dx = W / 2 + tw / 2 + 24
            draw_soft_radial_glow(canvas, dx, ly, 26, 26, "#38BDF8", alpha_max=0.65)
            d = ImageDraw.Draw(canvas, "RGBA")
            d.ellipse([(dx - 9) * SS, (ly - 9) * SS, (dx + 9) * SS, (ly + 9) * SS], fill="#38BDF8", outline="#FFFFFF", width=int(2.2 * SS))


# ---------------------------------------------------------------------------
# Shot Renderers (8 Representative Keyframes)
# ---------------------------------------------------------------------------
def render_sh01_hook() -> Image.Image:
    """SH-01-01 (00:00.0–00:02.8): Flash-Forward Hook — ENDLESS TICKET & RETURN: NO TRAINS."""
    canvas = make_watercolor_bg("#161A24", "#232836", "#1A1E2A", mid_stop=0.52, vignette=0.22)
    draw_soft_radial_glow(canvas, 540, 260, 420, 320, "#D8E2F0", alpha_max=0.28)
    d = ImageDraw.Draw(canvas, "RGBA")

    # Background train silhouette on upper-mid platform right/center
    round_rect_outlined(d, (110, 455, 970, 1295), 42, fill="#2A303E", outline=OUTLINE, width=7)
    # Glowing sterile open doorway
    round_rect_outlined(d, (335, 515, 745, 1290), 22, fill="#EDF2F7", outline=OUTLINE, width=7)
    # Subtle door center seam & handrail
    thick_line(d, (365, 650), (365, 1180), 8, "#CBD5E1")
    thick_line(d, (715, 650), (715, 1180), 8, "#CBD5E1")
    # Wall ticket slot inside doorway left
    round_rect_outlined(d, (348, 860, 384, 960), 6, fill="#334155", outline=OUTLINE, width=4)

    # Dark wet platform floor + subtle cold lamp reflection
    d.rectangle([0, 1290 * SS, RW, RH], fill="#1D2230")
    d.line([(0, 1290 * SS), (RW, 1290 * SS)], fill=OUTLINE, width=int(6 * SS))
    draw_soft_radial_glow(canvas, 540, 1340, 360, 110, "#D8E2F0", alpha_max=0.22)

    # Cold overhead hanging lamp
    thick_line(d, (540, 0), (540, 115), 6, "#0F1219")
    d.polygon([(475 * SS, 115 * SS), (605 * SS, 115 * SS), (630 * SS, 162 * SS), (450 * SS, 162 * SS)], fill="#2D3342", outline=OUTLINE, width=int(5 * SS))
    d.ellipse([485 * SS, 150 * SS, 595 * SS, 174 * SS], fill="#EDF2F7")

    # Split-flap board
    draw_split_flap_board(canvas, 540, 330, "RETURN: NO TRAINS", width_px=760, height_px=108, accent_bar="#E14957", font_size=44)

    d = ImageDraw.Draw(canvas, "RGBA")
    # Looping white paper ribbon S-curve from wall slot -> floor coil -> HIM's hands
    ribbon_pts = bezier_points((370, 910), (210, 1140), (160, 1485), (490, 1495), n=34)
    ribbon_pts += bezier_points((490, 1495), (810, 1505), (900, 1345), (675, 1295), n=30)[1:]
    ribbon_pts += bezier_points((675, 1295), (480, 1255), (430, 1130), (540, 1080), n=28)[1:]
    draw_ticket_ribbon(d, ribbon_pts, width=32, stamp_text="END OF LINE", stamp_idx=33, stamp_size=19)

    # Subtle contact shadow under HIM
    draw_contact_shadow(canvas, 550, 1404, 62, 14, alpha=70)
    d = ImageDraw.Draw(canvas, "RGBA")

    # HIM (CHR-01-V3 faded slate frayed scarf)
    rig = draw_chr01_him(
        d,
        cx=550,
        y_foot=1400,
        scale=1.22,
        pose="standing",
        scarf_colors=SCARF_V3,
        frayed=True,
        eye_mode="tired",
        scarf_wind=-0.25,
        head_tint="#EDF2F7",
    )
    # Hands gripping the ribbon gently across front
    for hx, hy in (rig["hand_l"], rig["hand_r"]):
        d.ellipse([(hx - 10) * SS, (hy - 10) * SS, (hx + 10) * SS, (hy + 10) * SS], fill=OUTLINE)
    return canvas.resize((W, H), Image.Resampling.LANCZOS)


def render_sh03_warmth() -> Image.Image:
    """SH-03-01 (00:05.2–00:08.2): Pastel pink shared warmth, HIM 'Where to?' / HER 'Let's see' + heart."""
    canvas = make_watercolor_bg("#FBE4EC", "#F4B8CC", "#F9D6E2", mid_stop=0.58, vignette=0.09)
    draw_soft_radial_glow(canvas, 210, 420, 420, 520, "#FFF6E8", alpha_max=0.45)
    d = ImageDraw.Draw(canvas, "RGBA")

    # Overhead warm route strip
    draw_split_flap_board(canvas, 540, 290, "STOP 0  •  WARM MORNING", width_px=640, height_px=80, board_bg="#42333D", text_col="#FFF6E8", accent_bar="#F472B6", font_size=30)

    # Large rounded panoramic window showing soft morning sky
    draw_carriage_window(d, (110, 420, 970, 960), "#FFF6E8", "#FBE4EC", frame_col="#F9EBEF", reflection_alpha=52, exterior_trees=True)

    # Warm cream sunlight beam across floor
    beam = Image.new("RGBA", (RW, RH), (0, 0, 0, 0))
    ImageDraw.Draw(beam).polygon([(160 * SS, 420 * SS), (520 * SS, 420 * SS), (780 * SS, 1520 * SS), (120 * SS, 1520 * SS)], fill=hex_rgba("#FFF6E8", 68))
    canvas.alpha_composite(beam)
    d = ImageDraw.Draw(canvas, "RGBA")

    # Interior floor
    d.rectangle([0, 1295 * SS, RW, RH], fill="#F3E4E8")
    d.line([(0, 1295 * SS), (RW, 1295 * SS)], fill=OUTLINE, width=int(6 * SS))

    # One single compact shared bench — shoulders gently touching!
    draw_contact_shadow(canvas, 540, 1322, 310, 16, alpha=36)
    d = ImageDraw.Draw(canvas, "RGBA")
    draw_bench_segment(d, 250, 1210, 580, seat_col="#EBC4D2", side_col="#D8A7B8", back_h=120)

    # HIM seated left, bright sky-blue scarf V1
    him = draw_chr01_him(d, cx=438, y_foot=1322, scale=1.18, pose="seated", scarf_colors=SCARF_V1, head_tilt_deg=4, eye_mode="bright", scarf_wind=-0.15)
    # HER seated right close beside him, vivid ruby bow V1, bag loose at hip
    her = draw_chr02_her(d, cx=615, y_foot=1322, scale=1.18, pose="seated", bow_colors=BOW_V1, bag_pos="hip", eye_mode="warm", facing=-1.0)

    # Tiny palm-sized pink stubs tucked peacefully in their hands
    for px, py in ((him["hand_r"][0] + 8, him["hand_r"][1] - 4), (her["hand_l"][0] - 8, her["hand_l"][1] - 4)):
        round_rect_outlined(d, (px - 14, py - 9, px + 14, py + 9), 4, fill="#FDE2E8", outline=OUTLINE, width=3)

    # Dual differentiated chat bubbles in upper clear space
    draw_chat_bubble(canvas, "Where to?", anchor_x=370, anchor_y=790, speaker="HIM", tail_side="left", font_size=40)
    draw_chat_bubble(canvas, "Let's see", anchor_x=760, anchor_y=860, speaker="HER", tail_side="right", font_size=40, heart_icon=True)

    # One extra tiny floating ruby heart drifting lightly
    d = ImageDraw.Draw(canvas, "RGBA")
    draw_mini_heart(d, 800, 725, 16, "#E14957")
    return canvas.resize((W, H), Image.Resampling.LANCZOS)


def render_sh06_brass_rail() -> Image.Image:
    """SH-06-01 (00:13.6–00:16.2): Brass floor rail unlocks, bench splits half-tile, RETURN: 1 STOP."""
    canvas = make_watercolor_bg("#DFD5E2", "#C7BDCB", "#D3CBD8", mid_stop=0.56, vignette=0.14)
    d = ImageDraw.Draw(canvas, "RGBA")

    # Background lavender doorway closing + window
    round_rect_outlined(d, (72, 345, 315, 1280), 20, fill="#CBE5D7", outline=OUTLINE, width=6)
    round_rect_outlined(d, (72, 345, 165, 1280), 12, fill="#BCC2CE", outline=OUTLINE, width=5)
    round_rect_outlined(d, (375, 420, 995, 915), 32, fill=None, outline=OUTLINE, width=6)
    draw_carriage_window(d, (375, 420, 995, 915), "#D8E4EB", "#DFD5E2", frame_col="#DED6E2", cyan_seam=True, exterior_trees=False)

    # Floor with prominent embedded brass sliding rail strip!
    d.rectangle([0, 1280 * SS, RW, RH], fill="#CFC7D3")
    d.line([(0, 1280 * SS), (RW, 1280 * SS)], fill=OUTLINE, width=int(6 * SS))
    # Brass sliding rail track (visual hero!)
    round_rect_outlined(d, (160, 1322, 955, 1352), 8, fill="#B99A5B", outline=OUTLINE, width=5)
    d.line([(175 * SS, 1337 * SS), (940 * SS, 1337 * SS)], fill="#4A3D22", width=int(5 * SS))
    # Brass slide direction ticks
    for tx in range(525, 635, 22):
        thick_line(d, (tx, 1337), (tx + 10, 1337), 4, "#F5E4B8")

    # Split bench! Half-tile gap opened clearly between HIM (left) & HER (right)
    draw_contact_shadow(canvas, 340, 1316, 155, 13, alpha=38)
    draw_contact_shadow(canvas, 748, 1316, 155, 13, alpha=38)
    d = ImageDraw.Draw(canvas, "RGBA")
    draw_bench_segment(d, 195, 1200, 290, seat_col="#CBBBC8", side_col="#B7A4B5", back_h=112)
    draw_bench_segment(d, 600, 1200, 295, seat_col="#CBBBC8", side_col="#B7A4B5", back_h=112)

    # Recessed wall ticket printer slot beside HIM left wall
    round_rect_outlined(d, (62, 1020, 126, 1110), 10, fill="#3B3F4C", outline=OUTLINE, width=5)
    d.line([(94 * SS, 1036 * SS), (94 * SS, 1094 * SS)], fill="#111319", width=int(8 * SS))
    # Fresh white strip spilling straight into HIM's coat zone (readable horizontal stamp!)
    rpts = bezier_points((94, 1068), (145, 1140), (195, 1190), (295, 1195), n=28)
    draw_ticket_ribbon(d, rpts, width=32, stamp_text="RETURN: 1 STOP", stamp_idx=18, stamp_size=17)

    # Characters seated apart (HIM glancing back left briefly, HER turned gently away)
    draw_chr01_him(d, cx=355, y_foot=1316, scale=1.12, pose="seated", scarf_colors=SCARF_V1, eye_mode="look_left", head_tilt_deg=-6)
    draw_chr02_her(d, cx=735, y_foot=1316, scale=1.12, pose="turned_phone", bow_colors=BOW_V1, bag_pos="hip", eye_mode="down", facing=1.0)

    # Subtle status badge above rail showing exact mechanism clarity
    draw_split_flap_board(canvas, 540, 250, "STOP 1", width_px=340, height_px=82, board_bg="#2B2E39", accent_bar="#A8C7D6", font_size=36)

    # Poetic subtitle inside mobile-safe band y ≈ 80%
    draw_poetic_subtitle(canvas, ["He could've stepped off here."], y_center_pct=80.5, font_size=44)
    return canvas.resize((W, H), Image.Resampling.LANCZOS)


def render_sh09_express() -> Image.Image:
    """SH-09-01 (00:21.6–00:24.6): STOP 2 -> EXPRESS • NEXT: STOP 12, 3-tile wide gap, tape cascade."""
    canvas = make_watercolor_bg("#B5BAC5", "#C2C6CE", "#9EA5B2", mid_stop=0.55, vignette=0.16)
    d = ImageDraw.Draw(canvas, "RGBA")

    # Fast blurred dot route strip beneath split-flap (properly alpha-composited!)
    round_rect_outlined(d, (80, 415, 1000, 468), 24, fill="#242934", outline=OUTLINE, width=4.5)
    rect_alpha(canvas, (105, 434, 975, 450), (226, 232, 240, 28))
    d = ImageDraw.Draw(canvas, "RGBA")
    fdot = load_font(FONT_DIN, 25)
    dots = "3  •  4  •  5  •  6  •  7  •  8  •  9  •  10  •  11"
    d.text((540 * SS, 442 * SS), dots, fill="#E2E8F0", font=fdot, anchor="mm")

    # Wide panoramic overcast window showing gentle speed streaks
    draw_carriage_window(d, (72, 515, 1008, 930), "#A6AEB9", "#C5CBD4", frame_col="#BAC0CA", reflection_alpha=24)
    for sy, sx0, sx1 in ((620, 120, 440), (700, 560, 960), (795, 170, 680)):
        rect_alpha(canvas, (sx0, sy - 2, sx1, sy + 2), (255, 255, 255, 95))
    d = ImageDraw.Draw(canvas, "RGBA")

    # Stretched 3-tile empty floor aisle!
    d.rectangle([0, 1280 * SS, RW, RH], fill="#9EA5B2")
    d.line([(0, 1280 * SS), (RW, 1280 * SS)], fill=OUTLINE, width=int(6 * SS))
    # 3 crisp tile separators highlighting the horizontal expanse
    for tx in (340, 540, 740):
        d.line([(tx * SS, 1280 * SS), ((tx + (tx - 540) * 0.25) * SS, 1650 * SS)], fill="#646C7A", width=int(4 * SS))
    # Brass track stretched full width
    round_rect_outlined(d, (80, 1320, 1000, 1344), 6, fill="#9D8759", outline=OUTLINE, width=4)

    # Far-left & far-right benches (stark wide empty gap!)
    draw_bench_segment(d, 78, 1200, 235, seat_col="#9EA4B0", side_col="#878D9A", back_h=106)
    draw_bench_segment(d, 767, 1200, 235, seat_col="#9EA4B0", side_col="#878D9A", back_h=106)

    # Overhead mechanical split-flap board: EXPRESS • NEXT: STOP 12
    draw_split_flap_board(
        canvas,
        540,
        295,
        "EXPRESS • NEXT: STOP 12",
        width_px=840,
        height_px=112,
        board_bg="#181C24",
        text_col="#F8FAFC",
        accent_bar="#F59E0B",
        sub_label="PREVIOUSLY: STOP 2",
        font_size=44,
    )

    d = ImageDraw.Draw(canvas, "RGBA")
    # Wall ticket printer slot pouring curling white return-ticket ribbon cascade!
    round_rect_outlined(d, (16, 1000, 70, 1090), 8, fill="#2A2F3A", outline=OUTLINE, width=5)
    t_pts = bezier_points((44, 1045), (120, 1030), (150, 1145), (210, 1190), n=22)
    t_pts += bezier_points((210, 1190), (295, 1250), (350, 1370), (235, 1410), n=24)[1:]
    t_pts += bezier_points((235, 1410), (120, 1450), (330, 1480), (495, 1445), n=28)[1:]
    draw_ticket_ribbon(d, t_pts, width=30, stamp_text="RETURN: 12 STOPS", stamp_idx=60, stamp_size=18)

    # Floating crisp "+1 STOP" stamp tag on upper cascade loop
    round_rect_outlined(d, (255, 1245, 415, 1290), 7, fill=TICKET_WHITE, outline=OUTLINE, width=3.5)
    d.text((335 * SS, 1267.5 * SS), "+1 STOP", fill=OUTLINE, font=load_font(FONT_DIN, 22), anchor="mm")

    # HIM small left, frayed muted scarf V3; HER small far right, muted bow V2, bag ON LAP!
    draw_chr01_him(d, cx=195, y_foot=1316, scale=0.96, pose="seated", scarf_colors=SCARF_V3, frayed=True, eye_mode="tired", scarf_wind=0.35)
    draw_chr02_her(d, cx=878, y_foot=1316, scale=0.96, pose="seated", bow_colors=BOW_V2, bag_pos="lap", eye_mode="down", facing=-1.0)

    # Clean visual label for the 3-tile gap (below tile separator line intersection!)
    f_gap = load_font(FONT_DIN, 24)
    d.line([(358 * SS, 1555 * SS), (722 * SS, 1555 * SS)], fill="#1E293B", width=int(3.5 * SS))
    for ex in (358, 722):
        d.line([(ex * SS, 1538 * SS), (ex * SS, 1572 * SS)], fill="#1E293B", width=int(3.5 * SS))
    round_rect_outlined(d, (395, 1580, 685, 1624), 8, fill="#9EA5B2", outline=None)
    d.text((540 * SS, 1602 * SS), "3 EMPTY TILES APART", fill="#1E293B", font=f_gap, anchor="mm")
    return canvas.resize((W, H), Image.Resampling.LANCZOS)


def render_sh11_emerald_exit() -> Image.Image:
    """SH-11-01 (00:27.2–00:30.0): STOP 12 Emerald EXIT shaft, hand 1 inch from rail, floating thought."""
    canvas = make_watercolor_bg("#3A414F", "#535B6B", "#313744", mid_stop=0.5, vignette=0.22)
    # Bright luminous emerald EXIT shaft flooding from right doorway!
    draw_soft_radial_glow(canvas, 840, 960, 420, 720, "#34D399", alpha_max=0.45)
    d = ImageDraw.Draw(canvas, "RGBA")

    # Dark carriage wall left, open glowing emerald doorway right
    round_rect_outlined(d, (620, 390, 995, 1345), 24, fill="#6EE7B7", outline=OUTLINE, width=7)
    # Luminous bright core inside doorway
    round_rect_outlined(d, (655, 425, 965, 1325), 18, fill="#A7F3D0", outline=None)

    # Diagonal emerald light beam cast sharply onto slate floor
    beam = Image.new("RGBA", (RW, RH), (0, 0, 0, 0))
    ImageDraw.Draw(beam).polygon(
        [(620 * SS, 1345 * SS), (995 * SS, 1345 * SS), (900 * SS, 1680 * SS), (210 * SS, 1680 * SS)],
        fill=hex_rgba("#34D399", 90),
    )
    canvas.alpha_composite(beam)
    d = ImageDraw.Draw(canvas, "RGBA")

    # Floor
    d.rectangle([0, 1345 * SS, RW, RH], fill="#3F4654")
    d.line([(0, 1345 * SS), (RW, 1345 * SS)], fill=OUTLINE, width=int(6 * SS))

    # Overhead EXIT beacon
    round_rect_outlined(d, (695, 250, 920, 345), 16, fill="#10B981", outline=OUTLINE, width=6)
    d.text((807.5 * SS, 297.5 * SS), "EXIT", fill="#FFFFFF", font=load_font(FONT_DIN, 50), anchor="mm")

    # Silver vertical doorway handrail with crisp ink outline (1 inch away from hovering fingers!)
    round_rect_outlined(d, (626, 560, 646, 1290), 10, fill="#E2E8F0", outline=OUTLINE, width=4.5)
    thick_line(d, (633, 575), (633, 1275), 3, "#FFFFFF")

    # Taut white ticket ribbon trailing behind HIM toward left wall
    r_pts = bezier_points((0, 1265), (140, 1295), (270, 1235), (420, 1140), n=24)
    draw_ticket_ribbon(d, r_pts, width=26)

    draw_contact_shadow(canvas, 430, 1404, 64, 14, alpha=58)
    d = ImageDraw.Draw(canvas, "RGBA")

    # HIM standing side-profile reaching right — scarf billowing outward into emerald glow!
    him = draw_chr01_him(
        d,
        cx=430,
        y_foot=1400,
        scale=1.24,
        pose="reaching",
        scarf_colors=SCARF_V3,
        frayed=True,
        eye_mode="look_right",
        scarf_wind=1.05,
        head_tint="#ECFDF5",
    )

    # Subtle glowing gap indicator between fingers & outlined silver handrail
    fx, fy = him["hand_r"]
    draw_soft_radial_glow(canvas, (fx + 626) / 2, fy, 40, 40, "#FFFFFF", alpha_max=0.72)
    d = ImageDraw.Draw(canvas, "RGBA")
    d.ellipse([(fx - 12) * SS, (fy - 12) * SS, (fx + 12) * SS, (fy + 12) * SS], fill=OUTLINE)

    # Boxless italic floating thought drifting softly near HIM's head
    draw_floating_thought(canvas, "What if I go now?", cx=365, cy=735, color="#F8FAFC", shadow_col="#0B1120", font_size=46)
    return canvas.resize((W, H), Image.Resampling.LANCZOS)


def render_sh15_split_climax() -> Image.Image:
    """SH-15-01 (00:37.6–00:42.2): Vertical split close-up climax, pixel-dissolving unsent draft in dead silence."""
    canvas = make_watercolor_bg("#1B2130", "#262D40", "#161B28", mid_stop=0.5, vignette=0.18)
    # Soft pale rose screen bounce illuminating HER top half
    draw_soft_radial_glow(canvas, 540, 560, 390, 320, "#FDE4E7", alpha_max=0.26)
    # Subtle cold overhead pool illuminating HIM bottom half so silhouette pops crisply!
    draw_soft_radial_glow(canvas, 450, 1340, 440, 380, "#94A3B8", alpha_max=0.22)
    d = ImageDraw.Draw(canvas, "RGBA")

    # Top half: HER bowed softly in cool indigo doorway mist (subtle cool-slate rim lift for silhouette clarity!)
    draw_chr02_her(
        d,
        cx=540,
        y_foot=1030,
        scale=1.68,
        pose="standing",
        bow_colors=BOW_V2,
        bag_pos="shoulder",
        eye_mode="soft_regret",
        facing=-0.25,
        head_tint="#FFF4F5",
        phone_glow=True,
    )

    # Clean horizontal split divider masking HER lower legs cleanly
    d.rectangle([0, 912 * SS, RW, RH], fill="#1E2434")
    # Subtle light wash behind HIM inside lower panel
    draw_soft_radial_glow(canvas, 440, 1410, 380, 340, "#CBD5E1", alpha_max=0.18)
    d = ImageDraw.Draw(canvas, "RGBA")
    d.line([(0, 912 * SS), (RW, 912 * SS)], fill="#64748B", width=int(4 * SS))

    # Minimalist bench edge under HIM so he is firmly grounded, never floating!
    round_rect_outlined(d, (160, 1605, 620, 1658), 16, fill="#2F374A", outline="#0F131C", width=5)

    # Bottom half: HIM seated beneath pale cold light holding phone steadily
    draw_chr01_him(
        d,
        cx=380,
        y_foot=1790,
        scale=1.65,
        pose="seated",
        scarf_colors=SCARF_V3,
        frayed=True,
        eye_mode="down",
        head_tilt_deg=7,
        holding_phone=True,
        head_tint="#EDF2F7",
        body_outline_col="#0E1118",
    )

    # HIM's sent earnest blue bubble floating upward
    draw_chat_bubble(canvas, "I stayed for us.", anchor_x=520, anchor_y=1210, speaker="HIM", tail_side="left", font_size=40)

    # HER dashed translucent unsent draft bar — PROPERLY ALPHA-COMPOSITED over dark indigo!
    bar_box = (115, 760, 965, 868)
    round_rect_alpha(canvas, bar_box, 20, fill_rgba=(217, 72, 87, 36))
    d = ImageDraw.Draw(canvas, "RGBA")
    draw_dashed_rect(d, bar_box, hex_rgba("#F87171", 190), width=3.8, dash=18, gap=12)

    f_draft = load_font(FONT_HER_MED, 42)
    # Soft misty blush-white legible draft text dissolving on the right!
    d.text((540 * SS, 814 * SS), "I got off a while ago.", fill="#FFE4E6", font=f_draft, anchor="mm")

    # Pixel-dissolve mist particles drifting gently upward off right half of sentence!
    rng = random.Random(99)
    mist_ov = Image.new("RGBA", (RW, RH), (0, 0, 0, 0))
    md = ImageDraw.Draw(mist_ov)
    for _ in range(135):
        px = rng.uniform(520, 860)
        py = rng.uniform(625, 805)
        sz = rng.uniform(3.2, 8.0)
        alpha = int(max(0, 215 * (1.0 - (805 - py) / 195)))
        col = hex_rgba("#FFE4E6", alpha) if rng.random() > 0.3 else hex_rgba("#F87171", alpha)
        md.rectangle([px * SS, py * SS, (px + sz) * SS, (py + sz) * SS], fill=col)
    canvas.alpha_composite(mist_ov)

    # Tiny micro-label noting unsent state delicately
    d = ImageDraw.Draw(canvas, "RGBA")
    f_tag = load_font(FONT_DIN, 22)
    d.text((540 * SS, 952 * SS), "UNSENT DRAFT  •  1.5s DEAD SILENCE", fill="#CBD5E1", font=f_tag, anchor="mm")
    return canvas.resize((W, H), Image.Resampling.LANCZOS)


def render_sh16_tear_twist() -> Image.Image:
    """SH-16-01 (00:42.2–00:44.8): Bookend echo + unchained TEAR HERE perforation ripping cleanly free!"""
    canvas = make_watercolor_bg("#161A24", "#232836", "#272C3A", mid_stop=0.58, vignette=0.20)
    draw_soft_radial_glow(canvas, 540, 260, 420, 320, "#D8E2F0", alpha_max=0.24)
    # Very faint hint of pale dawn emerging far right
    draw_soft_radial_glow(canvas, 1020, 1180, 260, 460, "#FFD9B8", alpha_max=0.14)
    d = ImageDraw.Draw(canvas, "RGBA")

    # Exact Shot 01 architecture echo
    round_rect_outlined(d, (110, 455, 970, 1295), 42, fill="#2A303E", outline=OUTLINE, width=7)
    round_rect_outlined(d, (335, 515, 745, 1290), 22, fill="#EDF2F7", outline=OUTLINE, width=7)
    round_rect_outlined(d, (348, 860, 384, 960), 6, fill="#334155", outline=OUTLINE, width=4)
    d.rectangle([0, 1290 * SS, RW, RH], fill="#1D2230")
    d.line([(0, 1290 * SS), (RW, 1290 * SS)], fill=OUTLINE, width=int(6 * SS))

    draw_split_flap_board(canvas, 540, 330, "END OF LINE", width_px=600, height_px=100, accent_bar="#94A3B8", font_size=44)

    d = ImageDraw.Draw(canvas, "RGBA")
    # Small carry-on suitcase waiting calmly beside HIM
    draw_suitcase(d, 745, 1388, w=110, h=76, body_col="#755D52", tag_text="2 YEARS")

    # Left torn stub hanging loose from unchained slot + crisp TEAR HERE callout inset!
    # HIM arms raised pulling BOTH torn halves sharply apart!
    draw_contact_shadow(canvas, 585, 1404, 68, 14, alpha=68)
    d = ImageDraw.Draw(canvas, "RGBA")
    him = draw_chr01_him(
        d,
        cx=585,
        y_foot=1400,
        scale=1.22,
        pose="tearing",
        scarf_colors=SCARF_V3,
        frayed=True,
        eye_mode="neutral",
        scarf_wind=0.35,
        head_tint="#F1F5F9",
    )
    hl, hr = him["hand_l"], him["hand_r"]

    # Left torn ribbon anchored to slot, gripped by HIM's left hand, jagged rip edge!
    stub_pts = bezier_points((370, 910), (355, 995), (395, 1020), (hl[0] - 8, hl[1] + 6), n=22)
    draw_ticket_ribbon(d, stub_pts, width=30, torn_end=True)

    # Right torn falling coil dropping cleanly from right edge of tear toward floor!
    coil_pts = bezier_points((hl[0] + 55, hl[1] + 35), (520, 1215), (425, 1385), (510, 1465), n=26)
    draw_ticket_ribbon(d, coil_pts, width=30, torn_start=True)

    # Hands gripping cleanly in foreground
    for hx, hy in (hl, hr):
        d.ellipse([(hx - 11) * SS, (hy - 11) * SS, (hx + 11) * SS, (hy + 11) * SS], fill=OUTLINE)

    # Crisp macro inset circle revealing the unchained dotted perforation: TEAR HERE!
    icx, icy, ir = 265, 675, 145
    draw_soft_radial_glow(canvas, icx, icy, ir + 40, ir + 40, "#FFFFFF", alpha_max=0.22)
    d = ImageDraw.Draw(canvas, "RGBA")
    d.ellipse([(icx - ir) * SS, (icy - ir) * SS, (icx + ir) * SS, (icy + ir) * SS], fill="#1E2534", outline="#F8FAFC", width=int(6 * SS))
    # Connector line to slot
    d.line([((icx + ir * 0.72) * SS, (icy + ir * 0.7) * SS), (355 * SS, 875 * SS)], fill="#F8FAFC", width=int(3.5 * SS))
    # Paper band inside macro zoom
    round_rect_outlined(d, (icx - 102, icy - 44, icx + 102, icy + 44), 6, fill=TICKET_WHITE, outline=OUTLINE, width=5)
    # Dotted perforation tear line (NO chain, NO padlock!)
    for py in range(icy - 40, icy + 40, 14):
        d.line([(icx * SS, py * SS), (icx * SS, (py + 7) * SS)], fill="#E14957", width=int(5 * SS))
    d.text((icx * SS, (icy + 78) * SS), "TEAR HERE", fill="#F8FAFC", font=load_font(FONT_DIN, 30), anchor="mm")
    d.text((icx * SS, (icy - 80) * SS), "NO LOCK", fill="#93C5FD", font=load_font(FONT_DIN, 22), anchor="mm")

    # Crisp airborne paper-tear shards right between ripped edges!
    rng = random.Random(7)
    for _ in range(18):
        px = hl[0] + 24 + rng.uniform(-34, 34)
        py = hl[1] + 18 + rng.uniform(-38, 42)
        d.polygon(
            [(px * SS, py * SS), ((px + 10) * SS, (py - 3) * SS), ((px + 7) * SS, (py + 7) * SS)],
            fill=TICKET_WHITE,
            outline=OUTLINE,
            width=max(1, int(1.6 * SS)),
        )
    return canvas.resize((W, H), Image.Resampling.LANCZOS)


def render_sh17_sunrise() -> Image.Image:
    """SH-17-01 (00:44.8–00:49.0): Peach-apricot sunrise footpath, receding train, vibrant restored scarf, thesis."""
    canvas = make_watercolor_bg("#CFE8F8", "#FFD9B8", "#F7B28E", mid_stop=0.50, vignette=0.06)
    # Radiant soft sunrise sun on horizon
    draw_soft_radial_glow(canvas, 790, 910, 420, 420, "#FFF6E0", alpha_max=0.65)
    d = ImageDraw.Draw(canvas, "RGBA")
    d.ellipse([660 * SS, 780 * SS, 920 * SS, 1040 * SS], fill="#FFF3D1")

    # Soft far rolling morning horizon wash
    d.ellipse([-260 * SS, 960 * SS, 680 * SS, 1340 * SS], fill="#EBC2A8")
    d.ellipse([480 * SS, 985 * SS, 1420 * SS, 1360 * SS], fill="#E4B395")

    # Quiet steel rail tracks receding gently left-to-horizon
    d.rectangle([0, 1080 * SS, RW, 1180 * SS], fill="#9CA3AF")
    d.line([(0, 1080 * SS), (RW, 1080 * SS)], fill=OUTLINE, width=int(4 * SS))
    # Ties
    for tx in range(20, 1080, 46):
        d.line([(tx * SS, 1085 * SS), ((tx - 18) * SS, 1165 * SS)], fill="#64748B", width=int(6 * SS))

    # Receding dark-grey empty train on left shrinking toward mist (clearly reads as commuter train!)
    round_rect_outlined(d, (54, 932, 336, 1082), 20, fill="#3B4252", outline=OUTLINE, width=5)
    # Roof AC bump + subtle pastel accent stripe (remembering old carriage!)
    round_rect_outlined(d, (108, 916, 282, 938), 7, fill="#2A303C", outline=OUTLINE, width=4)
    round_rect_outlined(d, (58, 1018, 332, 1030), 2, fill="#64748B", outline=None)
    # Rear window pane
    round_rect_outlined(d, (88, 956, 302, 1006), 8, fill="#586375", outline=OUTLINE, width=3.5)
    # Bogie wheel silhouettes
    for wx in (110, 152, 240, 282):
        d.ellipse([(wx - 11) * SS, (1076 - 11) * SS, (wx + 11) * SS, (1076 + 11) * SS], fill="#1E232D", outline=OUTLINE, width=int(3 * SS))
    # Two tiny red tail lights
    for lx in (96, 294):
        draw_soft_radial_glow(canvas, lx, 1052, 26, 26, "#EF4444", alpha_max=0.82)
    d = ImageDraw.Draw(canvas, "RGBA")
    for lx in (96, 294):
        d.ellipse([(lx - 7.5) * SS, (1052 - 7.5) * SS, (lx + 7.5) * SS, (1052 + 7.5) * SS], fill="#EF4444")

    # Foreground narrow warm wooden footpath running calmly left -> right
    d.rectangle([0, 1180 * SS, RW, RH], fill="#E8BE9E")
    d.polygon([(0, 1255 * SS), (RW, 1225 * SS), (RW, 1440 * SS), (0, 1485 * SS)], fill="#C59F7E", outline=OUTLINE)
    for px in range(40, 1080, 74):
        d.line([(px * SS, 1250 * SS), ((px - 36) * SS, 1465 * SS)], fill="#A88160", width=int(3.5 * SS))

    draw_contact_shadow(canvas, 565, 1352, 74, 15, alpha=45)
    d = ImageDraw.Draw(canvas, "RGBA")

    # HIM walking calmly forward with restored VIVID sky-blue scarf V4 un-frayed!
    draw_chr01_him(
        d,
        cx=565,
        y_foot=1348,
        scale=1.18,
        pose="walking",
        scarf_colors=SCARF_V4,
        frayed=False,
        eye_mode="bright",
        scarf_wind=-0.65,
        holding_suitcase_right=True,
    )

    # Subtle golden drifting dust motes
    rng = random.Random(21)
    for _ in range(36):
        mx = rng.uniform(60, 1020)
        my = rng.uniform(220, 1120)
        mr = rng.uniform(2.5, 6.0)
        d.ellipse([(mx - mr) * SS, (my - mr) * SS, (mx + mr) * SS, (my + mr) * SS], fill=(255, 252, 235, int(rng.uniform(70, 165))))

    # Generous two-line poetic thesis subtitle (y ≈ 79%)
    draw_poetic_subtitle(
        canvas,
        ["The longer you stay on the wrong train,", "the costlier the trip home."],
        y_center_pct=80.0,
        font_size=44,
    )
    return canvas.resize((W, H), Image.Resampling.LANCZOS)


# ---------------------------------------------------------------------------
# Entry Point — Build All 8 Preview Frames + Clean 2x4 Contact Sheet
# ---------------------------------------------------------------------------
SHOT_PLAN = [
    ("SH-01-01", "00:01.4  •  Hook: Endless Ticket", render_sh01_hook),
    ("SH-03-01", "00:06.9  •  STOP 0: Shared Warmth", render_sh03_warmth),
    ("SH-06-01", "00:15.0  •  STOP 1: Brass Rail Unlock", render_sh06_brass_rail),
    ("SH-09-01", "00:23.4  •  EXPRESS: 3 Tiles Apart", render_sh09_express),
    ("SH-11-01", "00:28.8  •  STOP 12: Emerald EXIT", render_sh11_emerald_exit),
    ("SH-15-01", "00:40.0  •  Climax: Unsent Draft (Silence)", render_sh15_split_climax),
    ("SH-16-01", "00:43.6  •  Twist: TEAR HERE", render_sh16_tear_twist),
    ("SH-17-01", "00:47.0  •  Sunrise: Color Returns", render_sh17_sunrise),
]


def build_previews() -> None:
    out_dir = Path(__file__).resolve().parent / "previews"
    out_dir.mkdir(parents=True, exist_ok=True)

    tiles: List[Tuple[str, str, Image.Image]] = []
    for shot_id, label, fn in SHOT_PLAN:
        print(f"Rendering {shot_id} ({label}) ...")
        img = fn()
        save_path = out_dir / f"{shot_id}.png"
        img.save(save_path, format="PNG")
        tiles.append((shot_id, label, img))

    # Build clean 4-column x 2-row contact sheet with crisp captions below tiles
    cols, rows = 4, 2
    tw, th = 540, 960
    pad_x, pad_y, cap_h, header_h = 36, 40, 56, 120
    sw = pad_x + cols * (tw + pad_x)
    sh = header_h + rows * (th + cap_h + pad_y) + pad_y

    sheet = Image.new("RGB", (sw, sh), "#0F1117")
    sd = ImageDraw.Draw(sheet)
    fh = ImageFont.truetype(FONT_LABEL, 42)
    fs = ImageFont.truetype(FONT_HER_MED, 24)
    fc = ImageFont.truetype(FONT_LABEL, 22)

    sd.text((pad_x, 26), "WRONG TRAIN  —  Visual Style & Keyframe Preview Sheet (8 Key Shots)", fill="#F8FAFC", font=fh)
    sd.text((pad_x, 78), "PRJ-WRONG-TRAIN  •  9:16 (1080×1920, 2× Supersampled)  •  CHR-01 Blue Scarf / CHR-02 Red Bow  •  ZERO VO / ZERO MOUTHS", fill="#94A3B8", font=fs)

    for idx, (shot_id, label, img) in enumerate(tiles):
        col = idx % cols
        row = idx // cols
        x = pad_x + col * (tw + pad_x)
        y = header_h + row * (th + cap_h + pad_y)
        thumb = img.resize((tw, th), Image.Resampling.LANCZOS).convert("RGB")
        sheet.paste(thumb, (x, y))
        sd.rectangle([x - 2, y - 2, x + tw + 2, y + th + 2], outline="#334155", width=2)
        sd.text((x + tw / 2, y + th + 26), f"{shot_id}  |  {label}", fill="#E2E8F0", font=fc, anchor="mm")

    sheet_path = out_dir / "preview_contact_sheet_8shots.png"
    sheet.save(sheet_path, format="PNG")
    print(f"Saved contact sheet: {sheet_path} ({sheet.size[0]}x{sheet.size[1]})")


if __name__ == "__main__":
    build_previews()
