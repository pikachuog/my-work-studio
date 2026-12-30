"""Frame compositor, keyframe audit sheet exporter, and 60 FPS FFmpeg renderer for 'Seen'."""

from __future__ import annotations

import argparse
import os
import subprocess
import time

import numpy as np
from PIL import Image, ImageDraw

from config import WIDTH, HEIGHT, FPS, TOTAL_FRAMES, OUT_DIR, KEYFRAME_DIR, get_sans_font
from easing import clamp, norm_t, ease_in_out_sine
from thread_renderer import ThreadCanvas, bake_ink_blue_background
from scenes import load_timing_lock, render_scene_1, render_scene_2, render_scene_3, draw_active_caption


def _render_single_scene(t: float, bg_arr: np.ndarray, timing: dict, scene_idx: int) -> Image.Image:
    tc = ThreadCanvas(bg_arr)
    if scene_idx == 1:
        render_scene_1(tc, t, timing)
    elif scene_idx == 2:
        render_scene_2(tc, t, timing)
    else:
        render_scene_3(tc, t, timing)
    draw_active_caption(tc, t, timing)
    return tc.compose()


def render_frame(t: float, bg_arr: np.ndarray, timing: dict) -> Image.Image:
    """Render exact frame at time t (0..20s) with silky 0.22s poetic ink-dissolves at 5.0s and 13.0s."""
    # Gentle opening fade-in (0.0 -> 0.35s) and gentle ending hold (19.65 -> 20.0s slight breath)
    xf = 0.14  # half-duration of soft scene dissolve (total 0.28s)

    if t < 5.0 - xf:
        img = _render_single_scene(t, bg_arr, timing, 1)
    elif t < 5.0 + xf:
        w = ease_in_out_sine(norm_t(t, 5.0 - xf, 5.0 + xf))
        a = _render_single_scene(t, bg_arr, timing, 1)
        b = _render_single_scene(max(5.0, t), bg_arr, timing, 2)
        img = Image.blend(a, b, w)
    elif t < 13.0 - xf:
        img = _render_single_scene(t, bg_arr, timing, 2)
    elif t < 13.0 + xf:
        w = ease_in_out_sine(norm_t(t, 13.0 - xf, 13.0 + xf))
        a = _render_single_scene(min(12.999, t), bg_arr, timing, 2)
        b = _render_single_scene(max(13.0, t), bg_arr, timing, 3)
        img = Image.blend(a, b, w)
    else:
        img = _render_single_scene(t, bg_arr, timing, 3)

    # Silky 0.30s fade-in from deep ink-blue at start
    if t < 0.30:
        u = ease_in_out_sine(norm_t(t, 0.0, 0.30))
        bg_img = Image.fromarray(bg_arr, mode="RGB")
        img = Image.blend(bg_img, img, u)

    return img


def render_keyframes(bg_arr: np.ndarray, timing: dict) -> None:
    os.makedirs(KEYFRAME_DIR, exist_ok=True)
    targets = [
        ("01_s1_mum_called_1p0s.png", 1.0),
        ("02_s1_he_was_busy_2p7s.png", 2.7),
        ("03_s1_swipe_3p62s.png", timing["cues"]["swipe"] + 0.07),
        ("04_s2_gold_start_6p6s.png", 6.6),
        ("05_s2_ring2_for_her_8p9s.png", 8.9),
        ("06_s2_house_built_12p2s.png", 12.2),
        ("07_s3_running_in_13p9s.png", 13.9),
        ("08_s3_stopped_chair_14p9s.png", 14.9),
        ("09_s3_shoulders_drop_16p1s.png", 16.1),
        ("10_s3_turning_gold_17p9s.png", 17.9),
        ("11_s3_wanted_call_19p2s.png", 19.2),
    ]
    imgs = []
    for name, ts in targets:
        p = os.path.join(KEYFRAME_DIR, name)
        im = render_frame(ts, bg_arr, timing)
        im.save(p)
        imgs.append((ts, im))
        print(f"Saved keyframe: {p}")

    # Build a crisp 4x3 contact sheet for fast holistic visual audit
    tw, th = 270, 480
    sheet = Image.new("RGB", (tw * 4, th * 3), (4, 8, 20))
    draw = ImageDraw.Draw(sheet)
    font = get_sans_font(20)
    for i, (ts, im) in enumerate(imgs):
        cx, cy = (i % 4) * tw, (i // 4) * th
        sheet.paste(im.resize((tw, th), Image.Resampling.LANCZOS), (cx, cy))
        draw.rectangle([cx, cy, cx + 82, cy + 28], fill=(3, 7, 19))
        draw.text((cx + 8, cy + 3), f"{ts:.2f}s", font=font, fill=(245, 240, 230))
    sp = os.path.join(KEYFRAME_DIR, "contact_sheet_keyframes.png")
    sheet.save(sp)
    print(f"Saved contact sheet: {sp}")


def render_full_video(bg_arr: np.ndarray, timing: dict, out_path: str) -> None:
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{WIDTH}x{HEIGHT}", "-pix_fmt", "rgb24", "-r", str(FPS),
        "-i", "-", "-an",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
        "-x264-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709",
        "-tag:v", "avc1", "-movflags", "+faststart",
        out_path,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None
    t0 = time.time()
    for fi in range(TOTAL_FRAMES):
        frame = render_frame(fi / float(FPS), bg_arr, timing)
        proc.stdin.write(frame.tobytes())
        if (fi + 1) % 150 == 0 or fi == TOTAL_FRAMES - 1:
            elapsed = time.time() - t0
            print(f"Frame {fi + 1}/{TOTAL_FRAMES} ({100.0 * (fi + 1) / TOTAL_FRAMES:.1f}%) - {(fi + 1) / max(1e-4, elapsed):.1f} fps", flush=True)
    proc.stdin.close()
    err = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"FFmpeg failed ({ret}):\n{err[-1500:]}")
    print(f"Silent 60fps master saved: {out_path}")


def mux_final(silent_mp4: str, master_wav: str, final_mp4: str) -> None:
    cmd = [
        "ffmpeg", "-y",
        "-i", silent_mp4,
        "-i", master_wav,
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-shortest", "-movflags", "+faststart",
        final_mp4,
    ]
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"Mux failed:\n{p.stderr[-1000:]}")
    print(f"Final 60fps muxed video saved: {final_mp4}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--keyframes", action="store_true")
    parser.add_argument("--full", action="store_true")
    args = parser.parse_args()

    bg_arr = bake_ink_blue_background()
    timing = load_timing_lock()

    if args.keyframes or not args.full:
        render_keyframes(bg_arr, timing)
    if args.full:
        silent_mp4 = os.path.join(OUT_DIR, "seen_60fps_silent.mp4")
        master_wav = os.path.join(OUT_DIR, "seen_master.wav")
        final_mp4 = os.path.join(OUT_DIR, "seen_60fps.mp4")
        render_full_video(bg_arr, timing, silent_mp4)
        mux_final(silent_mp4, master_wav, final_mp4)


if __name__ == "__main__":
    main()
