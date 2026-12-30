"""Luminous glowing-thread rendering engine on deep ink-blue canvas for 'Seen'.

Uses a fast, silky 3-tier additive bloom pipeline:
  1. Wide bloom layer  (270x480, GaussianBlur r=9)   -> soft atmospheric glow
  2. Tight bloom layer (540x960, GaussianBlur r=2.3) -> luminous thread halo
  3. Crisp core layer  (1080x1920, slight 0.55px AA) -> fine glowing silk thread
Composited additively onto the pre-baked deep ink-blue gradient background so
white, red, and gold threads emit authentic light without harsh aliased edges.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import List, Sequence, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from config import (
    WIDTH,
    HEIGHT,
    BG_CENTER,
    BG_EDGE,
    BG_HORIZON,
    CAPTION_COLOR,
    CAPTION_GLOW,
    get_serif_font,
    get_sans_font,
)
from easing import Vec2, RGB, clamp, lerp, lerp_col, scale_col

W2, H2 = WIDTH // 2, HEIGHT // 2    # 540x960 tight glow
W4, H4 = WIDTH // 4, HEIGHT // 4    # 270x480 wide glow


@dataclass
class Camera:
    cx: float = WIDTH * 0.5
    cy: float = HEIGHT * 0.5
    zoom: float = 1.0

    def proj(self, p: Vec2) -> Vec2:
        return (
            (p[0] - self.cx) * self.zoom + WIDTH * 0.5,
            (p[1] - self.cy) * self.zoom + HEIGHT * 0.5,
        )

    def proj_list(self, pts: Sequence[Vec2]) -> List[Vec2]:
        z = self.zoom
        cx, cy = self.cx, self.cy
        hw, hh = WIDTH * 0.5, HEIGHT * 0.5
        return [((p[0] - cx) * z + hw, (p[1] - cy) * z + hh) for p in pts]


class ThreadCanvas:
    """Reusable per-frame layered glow compositor."""

    def __init__(self, bg_arr: np.ndarray, cam: Camera | None = None) -> None:
        self.bg_arr = bg_arr
        self.cam = cam if cam is not None else Camera()

        self.core_img = Image.new("RGB", (WIDTH, HEIGHT), (0, 0, 0))
        self.tight_img = Image.new("RGB", (W2, H2), (0, 0, 0))
        self.wide_img = Image.new("RGB", (W4, H4), (0, 0, 0))

        self.d_core = ImageDraw.Draw(self.core_img)
        self.d_tight = ImageDraw.Draw(self.tight_img)
        self.d_wide = ImageDraw.Draw(self.wide_img)

    def _draw_poly_with_caps(
        self,
        draw: ImageDraw.ImageDraw,
        pts: List[Tuple[float, float]],
        col: RGB,
        width: float,
    ) -> None:
        if len(pts) < 2 or width <= 0.1:
            return
        w_int = max(1, int(round(width)))
        draw.line(pts, fill=col, width=w_int, joint="curve")
        # Round end caps for silk-smooth tips
        r = width * 0.48
        if r >= 0.8:
            for px, py in (pts[0], pts[-1]):
                draw.ellipse([px - r, py - r, px + r, py + r], fill=col)

    def draw_thread(
        self,
        world_pts: Sequence[Vec2],
        core_col: RGB,
        glow_col: RGB,
        width: float = 3.2,
        alpha: float = 1.0,
        glow_mult: float = 1.0,
        wide_mult: float = 1.0,
    ) -> None:
        if alpha <= 0.008 or len(world_pts) < 2:
            return
        spts = self.cam.proj_list(world_pts)
        z = self.cam.zoom

        c_col = scale_col(core_col, alpha)
        t_col = scale_col(glow_col, alpha * 0.88 * glow_mult)
        w_col = scale_col(glow_col, alpha * 0.62 * glow_mult * wide_mult)

        sw = max(1.0, width * z)
        self._draw_poly_with_caps(self.d_core, spts, c_col, sw)

        pts2 = [(p[0] * 0.5, p[1] * 0.5) for p in spts]
        self._draw_poly_with_caps(self.d_tight, pts2, t_col, max(1.5, sw * 0.95))

        if wide_mult > 0.02:
            pts4 = [(p[0] * 0.25, p[1] * 0.25) for p in spts]
            self._draw_poly_with_caps(self.d_wide, pts4, w_col, max(2.0, sw * 0.85))

    def draw_gradient_thread(
        self,
        world_pts: Sequence[Vec2],
        core_a: RGB,
        glow_a: RGB,
        core_b: RGB,
        glow_b: RGB,
        wave_pos: float,
        wave_soft: float = 0.16,
        width: float = 3.4,
        alpha: float = 1.0,
        glow_mult: float = 1.1,
    ) -> None:
        """Draw a polyline smoothly transitioning from color A to color B along a travelling wave."""
        n = len(world_pts)
        if n < 2 or alpha <= 0.008:
            return
        for i in range(n - 1):
            u = (i + 0.5) / float(n - 1)
            # u <= wave_pos turns into color B (gold); smooth glowing wave front!
            mix = clamp((wave_pos - u) / max(1e-4, wave_soft) + 0.5)
            # Subtle warm sparkle boost right on the wave front
            front = math.exp(-((u - wave_pos) / max(0.05, wave_soft * 0.65)) ** 2) * (1.0 if 0.02 < wave_pos < 1.18 else 0.0)
            cc = lerp_col(core_a, core_b, mix)
            gc = lerp_col(glow_a, glow_b, mix)
            if front > 0.05:
                cc = lerp_col(cc, (255, 248, 220), front * 0.65)
                gc = lerp_col(gc, (255, 210, 110), front * 0.70)
            self.draw_thread(
                [world_pts[i], world_pts[i + 1]],
                core_col=cc,
                glow_col=gc,
                width=width * (1.0 + 0.35 * front),
                alpha=alpha,
                glow_mult=glow_mult * (1.0 + 0.65 * front),
            )

    def draw_circle_thread(
        self,
        center: Vec2,
        radius: float,
        core_col: RGB,
        glow_col: RGB,
        width: float = 3.2,
        alpha: float = 1.0,
        glow_mult: float = 1.0,
        segments: int = 44,
    ) -> None:
        """Draw a hollow glowing thread circle (used for the son's round hollow head!)."""
        pts = [
            (
                center[0] + math.cos(2.0 * math.pi * i / segments) * radius,
                center[1] + math.sin(2.0 * math.pi * i / segments) * radius,
            )
            for i in range(segments + 1)
        ]
        self.draw_thread(pts, core_col, glow_col, width=width, alpha=alpha, glow_mult=glow_mult)

    def draw_rounded_rect_thread(
        self,
        cx: float,
        cy: float,
        w: float,
        h: float,
        r: float,
        angle_rad: float,
        core_col: RGB,
        glow_col: RGB,
        width: float = 2.6,
        alpha: float = 1.0,
        glow_mult: float = 1.0,
    ) -> None:
        """Draw a rotated rounded rectangle in pure glowing thread (used for the phone!)."""
        r = min(r, w * 0.45, h * 0.45)
        hw, hh = w * 0.5, h * 0.5
        corners = [
            (hw - r, -hh + r, -math.pi * 0.5, 0.0),
            (hw - r, hh - r, 0.0, math.pi * 0.5),
            (-hw + r, hh - r, math.pi * 0.5, math.pi),
            (-hw + r, -hh + r, math.pi, math.pi * 1.5),
        ]
        local: List[Vec2] = []
        for ccx, ccy, a0, a1 in corners:
            for k in range(6):
                a = lerp(a0, a1, k / 5.0)
                local.append((ccx + math.cos(a) * r, ccy + math.sin(a) * r))
        local.append(local[0])
        ca, sa = math.cos(angle_rad), math.sin(angle_rad)
        world = [(cx + x * ca - y * sa, cy + x * sa + y * ca) for (x, y) in local]
        self.draw_thread(world, core_col, glow_col, width=width, alpha=alpha, glow_mult=glow_mult)

    def draw_spark(
        self,
        world_pos: Vec2,
        radius: float,
        core_col: RGB,
        glow_col: RGB,
        alpha: float = 1.0,
    ) -> None:
        if alpha <= 0.01:
            return
        sx, sy = self.cam.proj(world_pos)
        r = max(1.0, radius * self.cam.zoom)
        cc = scale_col(core_col, alpha)
        gc = scale_col(glow_col, alpha * 0.9)
        wc = scale_col(glow_col, alpha * 0.65)
        self.d_core.ellipse([sx - r, sy - r, sx + r, sy + r], fill=cc)
        r2 = max(1.8, r * 1.05)
        self.d_tight.ellipse([sx * 0.5 - r2, sy * 0.5 - r2, sx * 0.5 + r2, sy * 0.5 + r2], fill=gc)
        r4 = max(2.5, r * 1.15)
        self.d_wide.ellipse([sx * 0.25 - r4, sy * 0.25 - r4, sx * 0.25 + r4, sy * 0.25 + r4], fill=wc)

    def draw_world_text(
        self,
        world_pos: Vec2,
        text: str,
        font_size_world: float,
        core_col: RGB,
        glow_col: RGB,
        alpha: float = 1.0,
        use_serif: bool = False,
    ) -> None:
        """Draw luminous glowing text anchored in world coordinates (e.g., 'Mum' on the phone)."""
        if alpha <= 0.015:
            return
        sx, sy = self.cam.proj(world_pos)
        fsize = max(10, int(round(font_size_world * self.cam.zoom)))
        font = get_serif_font(fsize) if use_serif else get_sans_font(fsize)
        bb = font.getbbox(text)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        tx = sx - tw * 0.5 - bb[0]
        ty = sy - th * 0.5 - bb[1]

        cc = scale_col(core_col, alpha)
        self.d_core.text((tx, ty), text, font=font, fill=cc)

        fsize2 = max(8, int(round(fsize * 0.5)))
        font2 = get_serif_font(fsize2) if use_serif else get_sans_font(fsize2)
        bb2 = font2.getbbox(text)
        tw2, th2 = bb2[2] - bb2[0], bb2[3] - bb2[1]
        gc = scale_col(glow_col, alpha * 0.92)
        self.d_tight.text((sx * 0.5 - tw2 * 0.5 - bb2[0], sy * 0.5 - th2 * 0.5 - bb2[1]), text, font=font2, fill=gc)

    def draw_ambient_glow(self, world_pos: Vec2, radius_world: float, col: RGB, alpha: float) -> None:
        """Soft atmospheric pool on the wide bloom layer only (never hard-edged!)."""
        if alpha <= 0.01:
            return
        sx, sy = self.cam.proj(world_pos)
        r4 = max(4.0, radius_world * self.cam.zoom * 0.25)
        c = scale_col(col, alpha)
        self.d_wide.ellipse([sx * 0.25 - r4, sy * 0.25 - r4, sx * 0.25 + r4, sy * 0.25 + r4], fill=c)

    def draw_caption(self, text: str, alpha: float, slide_px: float = 0.0) -> None:
        """Large warm white serif caption centred in the upper third, exact spelling."""
        if not text or alpha <= 0.008:
            return
        # Measure at 74px; if wider than 910px, gracefully wrap onto 2 balanced lines
        size = 74
        font = get_serif_font(size)
        bb = font.getbbox(text)
        tw = bb[2] - bb[0]
        if tw > 900:
            # Clean poetic 2-line split near center space
            words = text.split(" ")
            best_i = len(words) // 2
            best_diff = 1e9
            for i in range(1, len(words)):
                l1 = " ".join(words[:i])
                l2 = " ".join(words[i:])
                w1 = font.getbbox(l1)[2]
                w2 = font.getbbox(l2)[2]
                if abs(w1 - w2) < best_diff:
                    best_diff = abs(w1 - w2)
                    best_i = i
            lines = [" ".join(words[:best_i]), " ".join(words[best_i:])]
        else:
            lines = [text]

        line_h = int(size * 1.28)
        # Upper third center: y ≈ 315px (well clear of top mobile safe bar ~160px and well above hero action)
        total_h = line_h * len(lines)
        start_y = 325.0 - total_h * 0.5 + slide_px

        cc = scale_col(CAPTION_COLOR, alpha)
        gc = scale_col(CAPTION_GLOW, alpha * 0.42)
        font2 = get_serif_font(max(12, size // 2))

        for idx, line in enumerate(lines):
            b = font.getbbox(line)
            lw = b[2] - b[0]
            x = WIDTH * 0.5 - lw * 0.5 - b[0]
            y = start_y + idx * line_h - b[1]
            self.d_core.text((x, y), line, font=font, fill=cc)

            b2 = font2.getbbox(line)
            lw2 = b2[2] - b2[0]
            x2 = W2 * 0.5 - lw2 * 0.5 - b2[0]
            y2 = (start_y + idx * line_h) * 0.5 - b2[1]
            self.d_tight.text((x2, y2), line, font=font2, fill=gc)

    def compose(self) -> Image.Image:
        """Merge deep ink-blue background + wide bloom + tight halo + silky thread core."""
        wide = self.wide_img.filter(ImageFilter.GaussianBlur(radius=9.5)).resize((WIDTH, HEIGHT), Image.Resampling.BILINEAR)
        tight = self.tight_img.filter(ImageFilter.GaussianBlur(radius=2.4)).resize((WIDTH, HEIGHT), Image.Resampling.BILINEAR)
        core = self.core_img.filter(ImageFilter.GaussianBlur(radius=0.55))

        a_bg = self.bg_arr.astype(np.float32)
        a_wide = np.asarray(wide, dtype=np.float32) * 0.68
        a_tight = np.asarray(tight, dtype=np.float32) * 0.85
        a_core = np.asarray(core, dtype=np.float32) * 1.12

        # Soft highlight roll-off (gentle screen-like addition prevents harsh clipping on overlapping glows)
        out = a_bg + a_wide + a_tight + a_core
        out = np.clip(out, 0.0, 255.0).astype(np.uint8)
        return Image.fromarray(out, mode="RGB")


def bake_ink_blue_background() -> np.ndarray:
    """Pre-bake the deep ink-blue radial background with subtle horizon depth."""
    yy, xx = np.mgrid[0:HEIGHT, 0:WIDTH].astype(np.float32)
    nx = (xx - WIDTH * 0.5) / (WIDTH * 0.65)
    ny = (yy - HEIGHT * 0.52) / (HEIGHT * 0.62)
    r2 = np.clip(nx * nx + ny * ny, 0.0, 1.4)
    w = np.exp(-r2 * 1.15)

    # Subtle lower-mid ink horizon mist around y = 0.72..0.82
    hy = (yy - HEIGHT * 0.76) / (HEIGHT * 0.14)
    hw = np.exp(-hy * hy) * 0.55

    arr = np.zeros((HEIGHT, WIDTH, 3), dtype=np.float32)
    for c in range(3):
        arr[:, :, c] = BG_EDGE[c] + (BG_CENTER[c] - BG_EDGE[c]) * w + (BG_HORIZON[c] - BG_CENTER[c]) * hw
    return np.clip(arr, 0.0, 255.0).astype(np.uint8)
