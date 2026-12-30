"""Fast 60 FPS renderer, keyframe contact-sheet auditor, and muxer for 'One Brick'."""

from __future__ import annotations

import argparse
import os
import subprocess
import time

from PIL import Image, ImageDraw

from config import WIDTH, HEIGHT, FPS, TOTAL_FRAMES, OUT_DIR, KEYFRAME_DIR, get_font
from easing import norm_t, ease_in_out_sine
from room_props import RoomAssets
from scenes import (
    load_timing,
    render_scene_1,
    render_scene_2,
    render_scene_3,
    render_scene_4,
    render_scene_5,
    render_scene_6,
    draw_active_caption,
)


def _render_scene(idx: int, assets: RoomAssets, t: float, timing: dict) -> Image.Image:
    if idx == 1:
        return render_scene_1(assets, t, timing)
    if idx == 2:
        return render_scene_2(assets, t, timing)
    if idx == 3:
        return render_scene_3(assets, t, timing)
    if idx == 4:
        return render_scene_4(assets, t, timing)
    if idx == 5:
        return render_scene_5(assets, t, timing)
    return render_scene_6(assets, t, timing)


def render_frame(t: float, assets: RoomAssets, timing: dict) -> Image.Image:
    # Crisp poetic 0.24s soft dissolves across scene boundaries (5s, 11s, 17s, 24s, 31s)
    cuts = [(5.0, 1, 2), (11.0, 2, 3), (17.0, 3, 4), (24.0, 4, 5), (31.0, 5, 6)]
    xf = 0.12

    img = None
    for ct, a_idx, b_idx in cuts:
        if ct - xf <= t <= ct + xf:
            w = ease_in_out_sine(norm_t(t, ct - xf, ct + xf))
            im_a = _render_scene(a_idx, assets, min(ct - 0.001, t), timing)
            im_b = _render_scene(b_idx, assets, max(ct, t), timing)
            img = Image.blend(im_a, im_b, w)
            break

    if img is None:
        if t < 5.0:
            img = _render_scene(1, assets, t, timing)
        elif t < 11.0:
            img = _render_scene(2, assets, t, timing)
        elif t < 17.0:
            img = _render_scene(3, assets, t, timing)
        elif t < 24.0:
            img = _render_scene(4, assets, t, timing)
        elif t < 31.0:
            img = _render_scene(5, assets, t, timing)
        else:
            img = _render_scene(6, assets, t, timing)

    draw_active_caption(img, t, timing)
    return img


def render_keyframes(assets: RoomAssets, timing: dict) -> None:
    os.makedirs(KEYFRAME_DIR, exist_ok=True)
    targets = [
        ("01_s1_open_0p1s.png", 0.1),
        ("02_s1_flip_spot_1p9s.png", 1.9),
        ("03_s1_spark_die_2p55s.png", 2.55),
        ("04_s2_notes_7p6s.png", 7.6),
        ("05_s2_pile_10p4s.png", 10.4),
        ("06_s3_fireworks_12p2s.png", 12.2),
        ("07_s3_same_you_15p8s.png", 15.8),
        ("08_s4_bricks_21p5s.png", 21.5),
        ("09_s5_dust_puff_26p6s.png", 26.6),
        ("10_s5_gold_brick_29p6s.png", 29.6),
        ("11_s6_wall_flip_32p8s.png", 32.8),
        ("12_s6_loop_end_35p9s.png", 35.9),
    ]
    imgs = []
    for name, ts in targets:
        p = os.path.join(KEYFRAME_DIR, name)
        im = render_frame(ts, assets, timing)
        im.save(p)
        imgs.append((ts, im))
        print(f"Saved keyframe: {p}")

    tw, th = 270, 480
    sheet = Image.new("RGB", (tw * 4, th * 3), (8, 12, 24))
    draw = ImageDraw.Draw(sheet)
    font = get_font("bold", 20)
    for i, (ts, im) in enumerate(imgs):
        cx, cy = (i % 4) * tw, (i // 4) * th
        sheet.paste(im.resize((tw, th), Image.Resampling.LANCZOS), (cx, cy))
        draw.rectangle([cx, cy, cx + 86, cy + 28], fill=(8, 12, 24))
        draw.text((cx + 8, cy + 3), f"{ts:.2f}s", font=font, fill=(248, 244, 234))
    sp = os.path.join(KEYFRAME_DIR, "contact_sheet_keyframes.png")
    sheet.save(sp)
    print(f"Saved keyframe contact sheet: {sp}")


def render_full_video(assets: RoomAssets, timing: dict) -> None:
    silent_mp4 = os.path.join(OUT_DIR, "one_brick_60fps_silent.mp4")
    master_wav = os.path.join(OUT_DIR, "one_brick_master.wav")
    final_mp4 = os.path.join(OUT_DIR, "one_brick_60fps.mp4")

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
        silent_mp4,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None
    t0 = time.time()
    for fi in range(TOTAL_FRAMES):
        frame = render_frame(fi / float(FPS), assets, timing)
        proc.stdin.write(frame.tobytes())
        if (fi + 1) % 240 == 0 or fi == TOTAL_FRAMES - 1:
            el = time.time() - t0
            print(f"Frame {fi + 1}/{TOTAL_FRAMES} ({100.0 * (fi + 1) / TOTAL_FRAMES:.1f}%) - {(fi + 1) / max(1e-4, el):.1f} fps", flush=True)
    proc.stdin.close()
    err = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
    if proc.wait() != 0:
        raise RuntimeError(f"FFmpeg encode failed:\n{err[-1500:]}")
    print(f"Silent 60fps master saved: {silent_mp4}")

    p_mux = subprocess.run([
        "ffmpeg", "-y",
        "-i", silent_mp4, "-i", master_wav,
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-shortest", "-movflags", "+faststart",
        final_mp4,
    ], capture_output=True, text=True)
    if p_mux.returncode != 0:
        raise RuntimeError(f"Mux failed:\n{p_mux.stderr[-1000:]}")
    print(f"Final 60fps muxed video saved: {final_mp4}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--keyframes", action="store_true")
    parser.add_argument("--full", action="store_true")
    args = parser.parse_args()

    assets = RoomAssets()
    timing = load_timing()
    if args.keyframes or not args.full:
        render_keyframes(assets, timing)
    if args.full:
        render_full_video(assets, timing)


if __name__ == "__main__":
    main()
