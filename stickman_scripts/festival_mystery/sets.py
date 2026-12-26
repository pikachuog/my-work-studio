"""Rich atmospheric environments, lighting sprites, and mystery overlays for
'THE FESTIVAL THAT STEALS CHILDREN' (1080x1920).
"""

import math
from typing import Dict, List, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from core_math import clamp, lerp

WIDTH, HEIGHT = 1080, 1920
GROUND_Y = 1420.0

# Palette
BG_NIGHT = (7, 10, 18)
BG_INDIGO = (16, 22, 38)
AMBER = (245, 166, 35)
AMBER_BRIGHT = (255, 214, 112)
TEAL = (45, 212, 191)
AQUA = (94, 234, 212)
CYAN = (56, 189, 248)
ICE = (196, 234, 255)
RED = (230, 57, 70)
WHITE = (245, 248, 252)

_FONTS: Dict[Tuple[str, int], ImageFont.FreeTypeFont] = {}
_CACHE: dict = {}


def get_font(kind: str, size: int) -> ImageFont.FreeTypeFont:
    size = max(8, int(size))
    k = (kind, size)
    if k in _FONTS:
        return _FONTS[k]
    paths = {
        "display": [r"C:\Windows\Fonts\bahnschrift.ttf", r"C:\Windows\Fonts\arialbd.ttf"],
        "bold": [r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"],
        "serif": [r"C:\Windows\Fonts\georgia.ttf", r"C:\Windows\Fonts\times.ttf"],
        "mono": [r"C:\Windows\Fonts\consolab.ttf", r"C:\Windows\Fonts\arialbd.ttf"],
    }.get(kind, [r"C:\Windows\Fonts\segoeuib.ttf"])
    for p in paths:
        try:
            f = ImageFont.truetype(p, size)
            if "bahnschrift" in p.lower():
                try:
                    f.set_variation_by_name("Bold")
                except Exception:
                    pass
            _FONTS[k] = f
            return f
        except Exception:
            pass
    f = ImageFont.load_default()
    _FONTS[k] = f
    return f


def make_radial(size: int, rgb: Tuple[int, int, int], power: float = 2.1, max_a: int = 255) -> Image.Image:
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    c = (size - 1) * 0.5
    r = np.sqrt(((xx - c) / c) ** 2 + ((yy - c) / c) ** 2)
    a = (np.clip(1.0 - r, 0.0, 1.0) ** power) * max_a
    arr = np.zeros((size, size, 4), dtype=np.uint8)
    arr[:, :, 0], arr[:, :, 1], arr[:, :, 2], arr[:, :, 3] = rgb[0], rgb[1], rgb[2], a.astype(np.uint8)
    return Image.fromarray(arr, mode="RGBA")


def init_assets() -> None:
    if _CACHE:
        return
    yy, xx = np.mgrid[0:HEIGHT, 0:WIDTH].astype(np.float32)
    ny = yy / HEIGHT
    # Night gradient sky
    bg = np.zeros((HEIGHT, WIDTH, 3), dtype=np.uint8)
    bg[:, :, 0] = np.clip(7 + 14 * (ny ** 1.3), 0, 255).astype(np.uint8)
    bg[:, :, 1] = np.clip(10 + 18 * (ny ** 1.3), 0, 255).astype(np.uint8)
    bg[:, :, 2] = np.clip(18 + 30 * (ny ** 1.15), 0, 255).astype(np.uint8)
    _CACHE["sky_night"] = Image.fromarray(bg, mode="RGB")

    # Pale misty morning sky
    bm = np.zeros((HEIGHT, WIDTH, 3), dtype=np.uint8)
    bm[:, :, 0] = np.clip(44 + 48 * ny, 0, 255).astype(np.uint8)
    bm[:, :, 1] = np.clip(54 + 54 * ny, 0, 255).astype(np.uint8)
    bm[:, :, 2] = np.clip(70 + 58 * ny, 0, 255).astype(np.uint8)
    _CACHE["sky_morning"] = Image.fromarray(bm, mode="RGB")

    # Warm hopeful dawn sky (ending rescue!)
    bd = np.zeros((HEIGHT, WIDTH, 3), dtype=np.uint8)
    bd[:, :, 0] = np.clip(28 + 140 * (ny ** 1.3), 0, 255).astype(np.uint8)
    bd[:, :, 1] = np.clip(38 + 92 * (ny ** 1.2), 0, 255).astype(np.uint8)
    bd[:, :, 2] = np.clip(62 + 30 * (1.0 - ny), 0, 255).astype(np.uint8)
    _CACHE["sky_dawn"] = Image.fromarray(bd, mode="RGB")

    # Deep tunnel dark stone sky
    bt = np.zeros((HEIGHT, WIDTH, 3), dtype=np.uint8)
    bt[:, :, 0], bt[:, :, 1], bt[:, :, 2] = 6, 8, 13
    _CACHE["sky_tunnel"] = Image.fromarray(bt, mode="RGB")

    # Reusable glow sprites
    _CACHE["glow_amber"] = make_radial(300, AMBER, 2.0, 175)
    _CACHE["glow_teal"] = make_radial(300, TEAL, 2.0, 150)
    _CACHE["glow_red"] = make_radial(260, RED, 2.0, 185)
    _CACHE["glow_blue"] = make_radial(300, (56, 132, 255), 2.0, 185)
    _CACHE["glow_white"] = make_radial(280, WHITE, 2.1, 135)

    # Pre-seeded stars
    rng = np.random.default_rng(707)
    _CACHE["stars"] = np.column_stack([rng.uniform(0, WIDTH, 65), rng.uniform(60, 880, 65), rng.uniform(1.2, 3.0, 65), rng.uniform(0, 6.28, 65)])


def paste_glow(canvas: Image.Image, key: str, cx: float, cy: float, radius: float, alpha_mul: float = 1.0) -> None:
    if alpha_mul <= 0.02 or radius < 8:
        return
    sp = _CACHE[key]
    dq = max(16, (int(round(radius * 2)) // 16) * 16)
    aq = int(round(clamp(alpha_mul) * 16))
    ck = (key, dq, aq)
    if ck not in _CACHE:
        r = sp.resize((dq, dq), Image.Resampling.BILINEAR)
        if aq < 16:
            arr = np.array(r)
            arr[:, :, 3] = (arr[:, :, 3].astype(np.float32) * (aq / 16.0)).astype(np.uint8)
            r = Image.fromarray(arr, mode="RGBA")
        if len(_CACHE) > 220:
            for kk in list(_CACHE.keys()):
                if isinstance(kk, tuple):
                    del _CACHE[kk]
                    break
        _CACHE[ck] = r
    g = _CACHE[ck]
    canvas.paste(g, (int(cx - dq * 0.5), int(cy - dq * 0.5)), g)


def draw_centered_text(draw: ImageDraw.ImageDraw, cx: float, cy: float, txt: str, font, fill, stroke_fill=(5, 8, 14, 230), sw: int = 0) -> None:
    bb = draw.textbbox((0, 0), txt, font=font, stroke_width=sw)
    draw.text((cx - (bb[2] - bb[0]) * 0.5 - bb[0], cy - (bb[3] - bb[1]) * 0.5 - bb[1]), txt, font=font, fill=fill, stroke_fill=stroke_fill, stroke_width=sw)


def draw_stars(draw: ImageDraw.ImageDraw, t: float, alpha: float = 1.0) -> None:
    for sx, sy, sr, ph in _CACHE["stars"]:
        al = int((110 + 110 * math.sin(t * 2.0 + ph)) * alpha)
        draw.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(215, 230, 255, max(0, min(255, al))))


def draw_town_houses(canvas: Image.Image, morning: bool = False, dawn: bool = False, festival_glow: bool = True) -> None:
    d = ImageDraw.Draw(canvas, "RGBA")
    wall = (62, 70, 86, 255) if morning else ((56, 48, 64, 255) if dawn else (22, 28, 44, 255))
    roof = (42, 48, 62, 255) if morning else ((38, 32, 48, 255) if dawn else (12, 16, 28, 255))
    win_col = (255, 204, 108, 210) if festival_glow else ((104, 122, 146, 150) if morning else (60, 72, 92, 120))
    houses = [(40, 210, 280), (260, 190, 320), (470, 220, 260), (700, 185, 310), (885, 210, 290)]
    for hx, hw, hh in houses:
        y_top = GROUND_Y - hh
        d.rectangle((hx, y_top, hx + hw, GROUND_Y), fill=wall, outline=(10, 14, 22, 180), width=2)
        d.polygon([(hx - 14, y_top), (hx + hw * 0.5, y_top - 95), (hx + hw + 14, y_top)], fill=roof)
        # Windows
        for wx in (hx + 32, hx + hw - 68):
            if wx + 36 < hx + hw:
                d.rectangle((wx, y_top + 48, wx + 36, y_top + 102), fill=win_col)
                if festival_glow:
                    paste_glow(canvas, "glow_amber", wx + 18, y_top + 75, 52, 0.25)
                    d = ImageDraw.Draw(canvas, "RGBA")
    # Cobblestone ground strip
    g_col = (48, 56, 68, 255) if morning else ((62, 52, 56, 255) if dawn else (14, 18, 28, 255))
    d.rectangle((0, GROUND_Y, WIDTH, HEIGHT), fill=g_col)
    d.line([(0, GROUND_Y), (WIDTH, GROUND_Y)], fill=(75, 92, 112, 180) if morning else (56, 78, 98, 170), width=4)


def draw_festival_lanterns(canvas: Image.Image, t: float, y_base: float = 520.0, sag: float = 95.0, n_bulbs: int = 9, bright: float = 1.0) -> None:
    d = ImageDraw.Draw(canvas, "RGBA")
    pts = []
    for i in range(41):
        u = i / 40.0
        px = lerp(-20, WIDTH + 20, u)
        sw = math.sin(t * 1.4 + u * 3.14) * 6.0
        py = y_base + sag * 4.0 * u * (1.0 - u) + sw
        pts.append((px, py))
    d.line(pts, fill=(40, 32, 26, 235), width=4)
    for k in range(1, n_bulbs + 1):
        u = k / (n_bulbs + 1)
        px = lerp(-20, WIDTH + 20, u)
        sw = math.sin(t * 1.4 + u * 3.14) * 6.0
        py = y_base + sag * 4.0 * u * (1.0 - u) + sw
        col = AMBER_BRIGHT if k % 2 == 0 else (255, 116, 86)
        paste_glow(canvas, "glow_amber" if k % 2 == 0 else "glow_red", px, py + 18, 62 * bright, 0.55 * bright)
        d = ImageDraw.Draw(canvas, "RGBA")
        d.line([(px, py), (px, py + 10)], fill=(45, 38, 30, 220), width=2)
        d.ellipse((px - 11, py + 8, px + 11, py + 32), fill=(*col, 245))


def draw_festival_stage(canvas: Image.Image, trapdoor_open: float = 0.0, banner: str = "FESTIVAL") -> None:
    d = ImageDraw.Draw(canvas, "RGBA")
    sx0, sx1, sy = 150, 930, 1270
    # Wooden support deck + dark under-stage shadow
    d.rectangle((sx0, sy, sx1, GROUND_Y), fill=(26, 20, 18, 255), outline=(92, 68, 46, 230), width=3)
    d.rectangle((sx0 - 16, sy - 18, sx1 + 16, sy + 12), fill=(112, 74, 42, 255), outline=(168, 118, 64, 240), width=3)
    # Posts + overhead bunting beam
    d.rectangle((sx0 + 14, sy - 380, sx0 + 36, sy - 16), fill=(92, 62, 36, 255))
    d.rectangle((sx1 - 36, sy - 380, sx1 - 14, sy - 16), fill=(92, 62, 36, 255))
    d.rectangle((sx0, sy - 395, sx1, sy - 360), fill=(76, 48, 28, 255), outline=(*AMBER, 200), width=2)
    draw_centered_text(d, WIDTH * 0.5, sy - 378, banner, get_font("display", 30), (*AMBER_BRIGHT, 250))

    # Hidden trapdoor under stage center!
    tx0, tx1, ty0, ty1 = 445, 635, sy + 24, GROUND_Y - 6
    if trapdoor_open > 0.02:
        d.rectangle((tx0, ty0, tx1, ty1), fill=(4, 5, 9, 255), outline=(*TEAL, 200), width=3)
        # Steps descending into darkness
        for si in range(4):
            yy = ty0 + 22 + si * 28
            d.line([(tx0 + 18, yy), (tx1 - 18, yy)], fill=(65, 82, 96, 190 - si * 35), width=4)
        # Hinged wooden door swinging upward
        ang = trapdoor_open * 1.15
        dh = (ty1 - ty0) * math.cos(ang)
        d.rectangle((tx0, ty0 - dh, tx1, ty0), fill=(88, 56, 32, 250), outline=(*AMBER, 190), width=2)
    else:
        d.rectangle((tx0, ty0, tx1, ty1), fill=(44, 32, 24, 255), outline=(72, 52, 36, 190), width=2)
        d.ellipse((tx1 - 24, (ty0 + ty1) * 0.5 - 5, tx1 - 14, (ty0 + ty1) * 0.5 + 5), fill=(120, 96, 62, 220))


def draw_flashlight_beam(canvas: Image.Image, origin: Tuple[float, float], angle_rad: float, length: float = 520.0, spread: float = 0.28, color=(196, 238, 255), alpha: int = 62) -> None:
    d = ImageDraw.Draw(canvas, "RGBA")
    ox, oy = origin
    p1 = (ox + math.cos(angle_rad - spread) * length, oy + math.sin(angle_rad - spread) * length)
    p2 = (ox + math.cos(angle_rad + spread) * length, oy + math.sin(angle_rad + spread) * length)
    d.polygon([origin, p1, p2], fill=(*color, alpha))
    d.ellipse((ox - 9, oy - 9, ox + 9, oy + 9), fill=(255, 252, 220, 230))


def draw_tunnel_bg(canvas: Image.Image, t: float, bars_room: bool = False) -> None:
    d = ImageDraw.Draw(canvas, "RGBA")
    # Arched stone tunnel walls
    d.rectangle((0, 0, WIDTH, HEIGHT), fill=(9, 12, 18, 255))
    d.ellipse((-120, 260, WIDTH + 120, 1780), fill=(18, 24, 34, 255), outline=(44, 56, 72, 220), width=10)
    # Stone brick rings
    for ry in (560, 740, 940, 1140, 1340):
        d.line([(50, ry), (WIDTH - 50, ry)], fill=(32, 42, 56, 120), width=2)
    # Tunnel floor
    d.rectangle((0, GROUND_Y, WIDTH, HEIGHT), fill=(14, 18, 24, 255))
    d.line([(0, GROUND_Y), (WIDTH, GROUND_Y)], fill=(62, 78, 96, 200), width=4)
    # Flickering wall torches
    for tx in (185, 895):
        flk = 0.85 + 0.15 * math.sin(t * 14.0 + tx)
        paste_glow(canvas, "glow_amber", tx, 940, 155 * flk, 0.52 * flk)
        d = ImageDraw.Draw(canvas, "RGBA")
        d.rectangle((tx - 6, 948, tx + 6, 995), fill=(72, 48, 28, 255))
        d.ellipse((tx - 10, 922, tx + 10, 952), fill=(255, 196, 78, 240))
    if bars_room:
        # Locked barred underground room on right holding the missing children!
        d.rectangle((220, 860, 860, GROUND_Y), fill=(24, 30, 42, 215), outline=(105, 120, 140, 235), width=8)
        for bx in range(280, 840, 62):
            d.line([(bx, 864), (bx, GROUND_Y)], fill=(120, 136, 158, 235), width=10)


def draw_polaroid_clue(canvas: Image.Image, t: float, reveal_prog: float) -> None:
    """Clue 1: 3 Polaroid festival photos showing Liam standing close to each missing child!"""
    d = ImageDraw.Draw(canvas, "RGBA")
    coords = [(210, 740, -0.07, "FESTIVAL '23"), (540, 725, 0.03, "FESTIVAL '24"), (870, 745, 0.06, "FESTIVAL '25")]
    kid_cols = [(136, 224, 188), (244, 178, 148), (124, 200, 248)]
    for i, (cx, cy, _rot, lbl) in enumerate(coords):
        if reveal_prog < i * 0.25:
            continue
        pw, ph = 290, 360
        x0, y0 = cx - pw * 0.5, cy - ph * 0.5
        d.rounded_rectangle((x0, y0, x0 + pw, y0 + ph), radius=10, fill=(236, 234, 228, 250), outline=(40, 50, 62, 200), width=3)
        # Inner dark photo frame
        d.rectangle((x0 + 18, y0 + 22, x0 + pw - 18, y0 + ph - 74), fill=(20, 26, 40, 255))
        # Mini golden bulbs
        for bx in range(int(x0 + 38), int(x0 + pw - 30), 42):
            d.ellipse((bx - 6, y0 + 36, bx + 6, y0 + 48), fill=(*AMBER_BRIGHT, 230))
        # Mini dancing kid silhouette
        kx, ky = cx - 42, y0 + 225
        kc = kid_cols[i]
        d.ellipse((kx - 16, ky - 62, kx + 16, ky - 30), fill=(*kc, 255))
        d.line([(kx, ky - 30), (kx, ky + 18)], fill=(*kc, 255), width=10)
        d.line([(kx, ky + 18), (kx - 14, ky + 50)], fill=(*kc, 255), width=8)
        d.line([(kx, ky + 18), (kx + 16, ky + 50)], fill=(*kc, 255), width=8)
        # Creepy Liam looming right beside them smiling!
        lx, ly = cx + 44, y0 + 205
        lc = (142, 168, 156)
        d.ellipse((lx - 20, ly - 80, lx + 20, ly - 40), fill=(*lc, 255))
        d.line([(lx, ly - 40), (lx, ly + 22)], fill=(*lc, 255), width=12)
        d.line([(lx, ly - 24), (lx - 30, ly - 4)], fill=(*lc, 255), width=9)
        d.line([(lx, ly + 22), (lx - 15, ly + 68)], fill=(*lc, 255), width=10)
        d.line([(lx, ly + 22), (lx + 15, ly + 68)], fill=(*lc, 255), width=10)
        # Pulsing crimson circle highlighting Liam!
        pulse = 1.0 + 0.08 * math.sin(t * 7.0 + i)
        cr = 58 * pulse
        d.ellipse((lx - cr, ly - 84 - cr * 0.25 + 48, lx + cr, ly - 84 + cr * 1.45 + 48), outline=(*RED, 245), width=6)
        draw_centered_text(d, cx, y0 + ph - 38, lbl, get_font("mono", 24), (28, 34, 46, 245))


def draw_hidden_list_book(canvas: Image.Image, t: float) -> None:
    """Clue 2: Old ledger book showing BEST DANCER missing kids ending with BEN!"""
    d = ImageDraw.Draw(canvas, "RGBA")
    x0, y0, x1, y1 = 150, 560, 930, 1290
    paste_glow(canvas, "glow_teal", WIDTH * 0.5, 920, 420, 0.24)
    d = ImageDraw.Draw(canvas, "RGBA")
    d.rounded_rectangle((x0 - 16, y0 - 14, x1 + 16, y1 + 14), radius=18, fill=(52, 34, 24, 255), outline=(*AMBER, 180), width=4)
    d.rounded_rectangle((x0, y0, x1, y1), radius=10, fill=(234, 222, 194, 255))
    d.line([(WIDTH * 0.5, y0), (WIDTH * 0.5, y1)], fill=(176, 158, 126, 200), width=4)
    draw_centered_text(d, WIDTH * 0.5, y0 + 68, "BEST DANCERS — MISSING", get_font("display", 38), (44, 30, 22, 255))
    d.line([(x0 + 42, y0 + 106), (x1 - 42, y0 + 106)], fill=(120, 92, 62, 220), width=3)

    rows = [
        ("1996", "TOMAS T.", (60, 48, 38)),
        ("2022", "DANIEL M.", (60, 48, 38)),
        ("2023", "MAYA R.", (60, 48, 38)),
        ("2024", "LUCAS K.", (60, 48, 38)),
        ("2025", "BEN  —  MISSING", RED),
    ]
    for i, (yr, nm, col) in enumerate(rows):
        ry = y0 + 185 + i * 102
        d.text((x0 + 68, ry), yr, font=get_font("mono", 36), fill=(*col, 245))
        d.text((x0 + 205, ry), nm, font=get_font("display", 40), fill=(*col, 255))
        d.line([(x0 + 58, ry + 56), (x1 - 58, ry + 56)], fill=(182, 166, 138, 190), width=2)
        if i == 4:
            p = 0.7 + 0.3 * math.sin(t * 8.0)
            d.rounded_rectangle((x0 + 50, ry - 14, x1 - 50, ry + 54), radius=10, outline=(*RED, int(245 * p)), width=5)


def draw_tunnel_blueprint(canvas: Image.Image, prog: float) -> None:
    """Clue 4 realization diagram: STAGE -> SECRET TUNNEL -> CARTER'S HOUSE."""
    d = ImageDraw.Draw(canvas, "RGBA")
    y_box = 780
    nodes = [
        (195, "1. CARTER", "PICKS", AMBER_BRIGHT),
        (540, "2. LIAM", "MARKS", RED),
        (885, "3. TUNNEL", "TAKES", TEAL),
    ]
    # Connecting glowing arrow line
    if prog > 0.15:
        d.line([(195, y_box), (lerp(195, 885, clamp((prog - 0.15) / 0.7)), y_box)], fill=(*AQUA, 220), width=8)
    for i, (nx, l1, l2, col) in enumerate(nodes):
        if prog >= i * 0.25:
            d.rounded_rectangle((nx - 125, y_box - 75, nx + 125, y_box + 75), radius=16, fill=(10, 18, 28, 242), outline=(*col, 245), width=4)
            draw_centered_text(d, nx, y_box - 22, l1, get_font("display", 34), (*col, 255))
            draw_centered_text(d, nx, y_box + 26, l2, get_font("display", 38), (*WHITE, 250))


def draw_camera_hud(canvas: Image.Image, t: float, live: bool = False, viewers: int = 1428) -> None:
    """Crisp thriller REC / LIVE phone camera overlay."""
    d = ImageDraw.Draw(canvas, "RGBA")
    m = 58
    bl = 52
    c = (*RED, 235) if live else (*AQUA, 215)
    for cx, cy, sx, sy in [(m, 220, 1, 1), (WIDTH - m, 220, -1, 1), (m, 1590, 1, -1), (WIDTH - m, 1590, -1, -1)]:
        d.line([(cx, cy), (cx + sx * bl, cy)], fill=c, width=5)
        d.line([(cx, cy), (cx, cy + sy * bl)], fill=c, width=5)
    blink = 1.0 if int(t * 2.5) % 2 == 0 else 0.35
    d.ellipse((m + 22, 248, m + 46, 272), fill=(*RED, int(255 * blink)))
    lbl = f"LIVE  ·  {viewers:,} WATCHING" if live else "HIDDEN CAM · REC"
    d.text((m + 60, 242), lbl, font=get_font("mono", 30), fill=(*WHITE, 245))


def draw_narration_caption(canvas: Image.Image, text: str, accent: Tuple[int, int, int] = AQUA, y: float = 1665.0) -> None:
    """Crisp readable mobile-safe subtitle strip — auto-wraps cleanly with ZERO truncation!"""
    if not text:
        return
    d = ImageDraw.Draw(canvas, "RGBA")
    f = get_font("bold", 35)
    words = text.replace("\n", " ").split()
    lines, cur = [], ""
    for w in words:
        cand = (cur + " " + w).strip()
        if len(cand) <= 38:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    lh = 44
    pad_x, pad_y = 28, 16
    max_w = max(d.textbbox((0, 0), ln, font=f)[2] for ln in lines)
    bh = len(lines) * lh + pad_y * 2
    x0 = WIDTH * 0.5 - max_w * 0.5 - pad_x
    x1 = WIDTH * 0.5 + max_w * 0.5 + pad_x
    y0 = y - bh * 0.5
    d.rounded_rectangle((x0, y0, x1, y0 + bh), radius=16, fill=(5, 10, 18, 226), outline=(*accent, 165), width=2)
    for i, ln in enumerate(lines):
        draw_centered_text(d, WIDTH * 0.5, y0 + pad_y + lh * (i + 0.5), ln, f, (*WHITE, 252))


def draw_lock_triple(canvas: Image.Image, t: float, progress: float) -> None:
    """Chilling pulsing 'LOCK   LOCK   LOCK' padlock stamp."""
    d = ImageDraw.Draw(canvas, "RGBA")
    for i in range(3):
        if progress >= i * 0.30:
            cx = WIDTH * 0.5 + (i - 1) * 245
            cy = 720
            d.rounded_rectangle((cx - 88, cy - 42, cx + 88, cy + 42), radius=14, fill=(18, 8, 12, 235), outline=(*RED, 250), width=4)
            draw_centered_text(d, cx, cy, "LOCK", get_font("display", 46), (*RED, 255))
