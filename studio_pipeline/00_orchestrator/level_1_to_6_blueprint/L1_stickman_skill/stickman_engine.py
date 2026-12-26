"""
@forkedlives 2.5D Procedural Animation & Audio Engine
---------------------------------------------------
Reusable, deadlock-free 1080x1920 @ 60fps rendering engine implementing all
visual, rigging, reflection, OLED bloom, typography, and FFmpeg laws.
"""

import math
import os
import subprocess
import wave
from dataclasses import dataclass
from typing import Callable, List, Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# ==============================================================================
# STANDARD CONSTANTS & PALETTE
# ==============================================================================
WIDTH = 1080
HEIGHT = 1920
FPS = 60

# Vertical Safe Zones & 2-Lane Layout (1080x1920)
TOP_LANE_Y0 = 420
TOP_LANE_Y1 = 940
TOP_FLOOR_Y = 826  # ~78% of 520px lane

BOT_LANE_Y0 = 960
BOT_LANE_Y1 = 1480
BOT_FLOOR_Y = 1366

# Brand Colors (RGB)
COL_VOID = (3, 3, 3)            # #030303
COL_SKY_TOP = (6, 8, 13)        # #06080D
COL_SKY_BOT = (16, 21, 32)      # #101520
COL_WARM_TOP = (42, 22, 5)      # #2A1605
COL_HILL_1 = (12, 16, 24)       # #0C1018
COL_HILL_2 = (20, 25, 34)       # #141922
COL_WHITE = (255, 255, 255)     # #FFFFFF
COL_FAR_WHITE = (107, 114, 128) # #6B7280
COL_ORANGE = (245, 136, 30)     # #F5881E
COL_FAR_ORANGE = (154, 77, 14)  # #9A4D0E
COL_RED = (224, 90, 90)         # #E05A5A
COL_LABEL = (229, 231, 235)     # #E5E7EB
COL_SUBLABEL = (156, 163, 175)  # #9CA3AF
COL_TICK = (75, 85, 99)         # #4B5563
COL_PROP_WOOD = (201, 148, 73)  # #C99449
COL_PROP_SLATE = (122, 130, 142)# #7A828E
COL_SWEAT = (147, 197, 253)     # #93C5FD

FONT_BOLD_CANDIDATES = [
    r"C:\Windows\Fonts\DejaVuSansMono-Bold.ttf",
    r"C:\Windows\Fonts\LiberationMono-Bold.ttf",
    r"C:\Windows\Fonts\consolab.ttf",
]
FONT_REG_CANDIDATES = [
    r"C:\Windows\Fonts\DejaVuSansMono.ttf",
    r"C:\Windows\Fonts\LiberationMono-Regular.ttf",
    r"C:\Windows\Fonts\consola.ttf",
]


def load_font(candidates: List[str], size: int) -> ImageFont.FreeTypeFont:
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    return ImageFont.load_default()


# ==============================================================================
# MATH & EASING
# ==============================================================================
def clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, x))


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * clamp(t)


def lerp_col(
    c1: Tuple[int, int, int], c2: Tuple[int, int, int], t: float
) -> Tuple[int, int, int]:
    t = clamp(t)
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )


def smoothstep(t: float) -> float:
    t = clamp(t)
    return t * t * (3.0 - 2.0 * t)


# ==============================================================================
# STAGE, GRADIENT, HILLS, REFLECTION & BLOOM
# ==============================================================================
def make_sky_gradient(
    height: int,
    top_col: Tuple[int, int, int] = COL_SKY_TOP,
    bot_col: Tuple[int, int, int] = COL_SKY_BOT,
) -> np.ndarray:
    grad = np.zeros((height, WIDTH, 3), dtype=np.uint8)
    for c in range(3):
        col_vals = np.linspace(top_col[c], bot_col[c], height, dtype=np.float32)
        grad[:, :, c] = col_vals[:, None]
    return grad


def draw_hills(
    draw: ImageDraw.ImageDraw,
    floor_local_y: int,
    scroll_x: float = 0.0,
) -> None:
    """Draw 2-layer dark rolling hill silhouettes with optional parallax scroll."""
    pts1 = [(0, floor_local_y)]
    for x in range(0, WIDTH + 20, 20):
        wx = x + scroll_x * 0.35
        h = 58.0 + 26.0 * math.sin(wx * 0.0055 + 0.8) + 14.0 * math.cos(wx * 0.011)
        pts1.append((x, floor_local_y - h))
    pts1.append((WIDTH, floor_local_y))
    draw.polygon(pts1, fill=COL_HILL_1)

    pts2 = [(0, floor_local_y)]
    for x in range(0, WIDTH + 20, 20):
        wx = x + scroll_x * 0.35
        h = 34.0 + 18.0 * math.sin(wx * 0.007 + 2.4)
        pts2.append((x, floor_local_y - h))
    pts2.append((WIDTH, floor_local_y))
    draw.polygon(pts2, fill=COL_HILL_2)


def apply_planar_reflection(
    lane_arr: np.ndarray,
    floor_local_y: int,
    fg_arr: np.ndarray,
    max_opacity: float = 0.24,
) -> np.ndarray:
    """Mirror foreground pixels vertically below floor_local_y with linear fade."""
    h = lane_arr.shape[0]
    refl_h = h - floor_local_y
    if refl_h <= 0:
        return lane_arr

    src_top = max(0, floor_local_y - refl_h)
    src_slice = fg_arr[src_top:floor_local_y, :, :]
    flipped = src_slice[::-1, :, :]
    actual_h = flipped.shape[0]

    fade = np.linspace(max_opacity, 0.0, actual_h, dtype=np.float32)[:, None, None]
    out = lane_arr.astype(np.float32)
    out[floor_local_y : floor_local_y + actual_h, :, :] = np.clip(
        out[floor_local_y : floor_local_y + actual_h, :, :]
        + flipped.astype(np.float32) * fade,
        0,
        255,
    )
    return out.astype(np.uint8)


def apply_oled_bloom(
    img_arr: np.ndarray,
    threshold: float = 165.0,
    gain: float = 1.4,
    sigma: float = 6.0,
    strength: float = 0.55,
) -> np.ndarray:
    """
    Fast 2x-downsampled OLED bloom pass.
    Always run BEFORE drawing crisp HUD text so typography never blows out.
    """
    bright = np.clip(img_arr.astype(np.float32) - threshold, 0.0, 255.0) * gain
    small = cv2.resize(bright, (WIDTH // 2, HEIGHT // 2), interpolation=cv2.INTER_AREA)
    bloom_small = cv2.GaussianBlur(small, (0, 0), sigmaX=sigma, sigmaY=sigma)
    bloom = cv2.resize(bloom_small, (WIDTH, HEIGHT), interpolation=cv2.INTER_LINEAR)
    return np.clip(img_arr.astype(np.float32) + bloom * strength, 0, 255).astype(np.uint8)


# ==============================================================================
# 2.5D CAPSULE & STICKMAN RIGGING
# ==============================================================================
def draw_capsule(
    draw: ImageDraw.ImageDraw,
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    radius: float,
    color: Tuple[int, int, int],
) -> None:
    """Smooth 2.5D capsule (line + spherical end-caps) so joints never crack."""
    x1, y1 = p1
    x2, y2 = p2
    w = max(1, int(round(radius * 2)))
    draw.line([(x1, y1), (x2, y2)], fill=color, width=w)
    r = radius
    draw.ellipse([x1 - r, y1 - r, x1 + r, y1 + r], fill=color)
    draw.ellipse([x2 - r, y2 - r, x2 + r, y2 + r], fill=color)


def draw_head(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    radius: float,
    color: Tuple[int, int, int],
    facing: int = 1,
) -> None:
    """Solid head sphere with two #000000 eye dots offset toward facing (+1 or -1)."""
    draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], fill=color)
    eye_y = cy - radius * 0.11
    er = max(1.8, radius * 0.13)
    ox1 = cx + facing * radius * 0.38
    ox2 = cx + facing * radius * 0.78
    draw.ellipse([ox1 - er, eye_y - er, ox1 + er, eye_y + er], fill=(0, 0, 0))
    draw.ellipse([ox2 - er, eye_y - er, ox2 + er, eye_y + er], fill=(0, 0, 0))


def draw_sweat_drops(
    draw: ImageDraw.ImageDraw,
    head_x: float,
    head_y: float,
    head_r: float,
    phase: float,
    facing: int = 1,
) -> None:
    """Sweat drops placed cleanly clear of the neck/head silhouette."""
    for idx in range(2):
        p = (phase + idx * 0.48) % 1.0
        sx = head_x - facing * (head_r + 6.0 + idx * 7.0 + p * 8.0)
        sy = head_y - head_r * 0.5 + p * 34.0
        alpha_fade = 1.0 - p
        if alpha_fade > 0.15:
            sc = lerp_col(COL_SKY_BOT, COL_SWEAT, alpha_fade)
            draw.ellipse([sx - 3, sy - 4.5, sx + 3, sy + 4.5], fill=sc)


# ==============================================================================
# HUD TYPOGRAPHY
# ==============================================================================
def draw_spaced_text(
    draw: ImageDraw.ImageDraw,
    pos: Tuple[float, float],
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: Tuple[int, int, int],
    tracking: float = 3.2,
    anchor: str = "la",
) -> None:
    """Render ALL-CAPS text with explicit letter-spacing and alignment."""
    widths = [draw.textlength(ch, font=font) for ch in text]
    total_w = sum(widths) + max(0, len(text) - 1) * tracking
    x, y = pos
    if anchor.startswith("m"):
        x -= total_w / 2.0
    elif anchor.startswith("r"):
        x -= total_w
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=font, fill=fill)
        x += w + tracking


# ==============================================================================
# PROCEDURAL AUDIO TRACK
# ==============================================================================
class AudioTrack:
    """Deterministic 48 kHz stereo WAV synthesizer."""

    def __init__(self, duration: float, sr: int = 48000):
        self.duration = duration
        self.sr = sr
        self.n_samples = int(duration * sr)
        self.t_arr = np.linspace(0.0, duration, self.n_samples, endpoint=False, dtype=np.float64)
        self.left = np.zeros(self.n_samples, dtype=np.float64)
        self.right = np.zeros(self.n_samples, dtype=np.float64)

    def add_ambient_pad(self, swell_start_t: Optional[float] = None) -> None:
        pad = (
            0.045 * np.sin(2.0 * math.pi * 146.83 * self.t_arr)
            + 0.030 * np.sin(2.0 * math.pi * 220.00 * self.t_arr)
            + 0.020 * np.sin(2.0 * math.pi * 293.66 * self.t_arr)
        )
        if swell_start_t is not None:
            swell_env = np.clip((self.t_arr - swell_start_t) / 2.0, 0.0, 1.0)
            pad += swell_env * 0.045 * np.sin(2.0 * math.pi * 329.63 * self.t_arr)
        pad *= np.clip(self.t_arr / 0.8, 0.0, 1.0) * np.clip(
            (self.duration - self.t_arr) / 1.2, 0.0, 1.0
        )
        self.left += pad
        self.right += pad

    def add_tone(
        self,
        t0: float,
        dur: float,
        f0: float,
        f1: float,
        amp: float,
        pan: float = 0.0,
    ) -> None:
        i0 = int(t0 * self.sr)
        length = int(dur * self.sr)
        if i0 >= self.n_samples or i0 + length <= 0:
            return
        i_start = max(0, i0)
        i_end = min(self.n_samples, i0 + length)
        local_t = np.arange(i_start - i0, i_end - i0, dtype=np.float64) / self.sr
        env = np.exp(-local_t * (5.5 / dur))
        freq = np.linspace(f0, f1, len(local_t))
        sig = amp * env * np.sin(2.0 * math.pi * freq * local_t)
        self.left[i_start:i_end] += sig * (1.0 - max(0.0, pan))
        self.right[i_start:i_end] += sig * (1.0 + min(0.0, pan))

    def save_wav(self, wav_path: str) -> None:
        stereo = np.clip(np.stack([self.left, self.right], axis=1), -0.95, 0.95)
        pcm = (stereo * 32767.0).astype(np.int16)
        with wave.open(wav_path, "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(self.sr)
            wf.writeframes(pcm.tobytes())


# ==============================================================================
# DEADLOCK-FREE FFMPEG RENDER & VERIFICATION FRAME EXTRACTOR
# ==============================================================================
def render_to_mp4(
    frame_fn: Callable[[int], np.ndarray],
    total_frames: int,
    audio_wav: str,
    output_mp4: str,
    log_dir: Optional[str] = None,
) -> None:
    """
    Stream RGB24 frames to FFmpeg without pipe deadlock.
    NEVER use stderr=subprocess.PIPE when writing to stdin=subprocess.PIPE.
    """
    out_dir = log_dir or os.path.dirname(output_mp4) or "."
    os.makedirs(out_dir, exist_ok=True)
    ffmpeg_log = os.path.join(out_dir, "ffmpeg.log")

    cmd = [
        "ffmpeg",
        "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{WIDTH}x{HEIGHT}",
        "-pix_fmt", "rgb24",
        "-r", str(FPS),
        "-i", "-",
        "-i", audio_wav,
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "16",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        output_mp4,
    ]

    with open(ffmpeg_log, "w", encoding="utf-8") as log_f:
        proc = subprocess.Popen(
            cmd, stdin=subprocess.PIPE, stdout=log_f, stderr=subprocess.STDOUT
        )
        try:
            for i in range(total_frames):
                frame = frame_fn(i)
                proc.stdin.write(frame.tobytes())
                if (i + 1) % 150 == 0:
                    print(f"  Rendered {i + 1}/{total_frames} frames...", flush=True)
            proc.stdin.close()
        except Exception:
            proc.kill()
            raise

        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"FFmpeg failed ({ret}). See {ffmpeg_log}")


def extract_verification_frames(
    mp4_path: str,
    out_dir: str,
    timestamps: List[float],
) -> List[str]:
    """Extract verification PNGs cleanly with -loglevel error."""
    os.makedirs(out_dir, exist_ok=True)
    paths: List[str] = []
    for t in timestamps:
        out_png = os.path.join(out_dir, f"frame_{t}s.png")
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-loglevel",
                "error",
                "-ss",
                str(t),
                "-i",
                mp4_path,
                "-frames:v",
                "1",
                out_png,
            ],
            check=True,
        )
        paths.append(out_png)
    return paths
