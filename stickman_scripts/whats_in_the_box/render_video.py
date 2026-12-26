"""Frame compositor, keyframe exporter, and FFmpeg-piped full renderer for What's in the Box."""

from __future__ import annotations

import argparse
import os
import subprocess
import time

from PIL import Image, ImageDraw

from config import (
    WIDTH,
    HEIGHT,
    FPS,
    TOTAL_FRAMES,
    OUT_DIR,
    KEYFRAME_DIR,
    BUILDER_STYLE,
    WAITER_STYLE,
    CORAL_RED,
    CYAN,
    GOLD,
    EMERALD,
)
from easing import clamp, lerp, norm_t, ease_in_out_sine, ease_out_cubic
from scene_plan import TITLE_WRITEUPS, CUES, get_shot
from character import (
    blend_poses,
    pose_desk_work,
    pose_couch_scroll,
    pose_stand_calm,
    pose_reach_box,
    pose_slump_sad,
    pose_joy_wonder,
    render_character,
)
from rooms import (
    WinterAssets,
    draw_snow,
    draw_twin_houses_vista,
    draw_builder_room,
    draw_waiter_room,
    draw_gift_box,
    draw_title_writeup,
)


def render_frame(t: float, assets: WinterAssets) -> Image.Image:
    sid, _, _ = get_shot(t)
    canvas = assets.sky_full.copy()

    if sid == "S1":
        # Snowy twin houses establishing shot (warm glowing left vs chilly dim right)
        draw_twin_houses_vista(canvas, assets, t, dawn=0.0, left_bright=1.0, right_bright=0.35)
        draw_snow(canvas, assets, t, alpha=0.92)

    elif sid == "S2":
        # Split screen: LEFT = Builder working at desk | RIGHT = Waiter scrolling on sofa
        floor_y = 1480
        left_w = WIDTH // 2
        right_w = WIDTH - left_w

        draw_builder_room(canvas, assets, 0, left_w, floor_y, t, warm_boost=0.06 + 0.14 * norm_t(t, 5.5, 19.5), with_desk=True)
        draw_waiter_room(canvas, assets, left_w, right_w, floor_y, t, with_couch=True, with_phone_glow=True)

        # Builder working attentively at desk
        bp = pose_desk_work(155.0, float(floor_y), scale=1.18, t=t)
        render_character(canvas, bp, BUILDER_STYLE, t=t)

        # Waiter slouched on couch scrolling phone
        wp = pose_couch_scroll(left_w + 135.0, float(floor_y), scale=1.18, t=t)
        render_character(canvas, wp, WAITER_STYLE, t=t)

        # Sleek frosty divider seam
        d = ImageDraw.Draw(canvas, "RGBA")
        d.line([(left_w, 0), (left_w, HEIGHT)], fill=(185, 232, 232, 165), width=4)

    elif sid == "S3":
        # Peaceful Boxing Day morning dawn arrives over the twin homes
        dawn = ease_in_out_sine(norm_t(t, 19.5, 22.6))
        draw_twin_houses_vista(canvas, assets, t, dawn=dawn, left_bright=1.0, right_bright=0.20)
        draw_snow(canvas, assets, t, alpha=lerp(0.85, 0.35, dawn))

    elif sid == "S4":
        # Full screen — THE WAITER unboxes: EMPTY! (no phantom couch/phone cone!)
        floor_y = 1440
        draw_waiter_room(canvas, assets, 0, WIDTH, floor_y, t, with_couch=False, with_phone_glow=False)
        box_cx = 640.0
        lid_open = ease_out_cubic(norm_t(t, CUES["waiter_lid_open"], CUES["waiter_lid_open"] + 0.55))
        dust_u = norm_t(t, CUES["waiter_lid_open"], CUES["waiter_lid_open"] + 1.45) if t >= CUES["waiter_lid_open"] else -1.0
        draw_gift_box(canvas, assets, box_cx, float(floor_y), size=235.0, ribbon_col=(92, 114, 134), lid_open=lid_open, is_earned=False, dust_u=dust_u, t=t)

        if t < 24.4:
            u = ease_out_cubic(norm_t(t, 22.8, 24.4))
            wx = lerp(240.0, 415.0, u)
            wp = pose_stand_calm(wx, float(floor_y), facing=1, scale=1.32, t=t)
        elif t < 26.8:
            lift = ease_out_cubic(norm_t(t, CUES["waiter_lid_open"], CUES["waiter_lid_open"] + 0.55))
            wp = pose_reach_box(415.0, float(floor_y), box_cx - 40.0, floor_y - 180.0, facing=1, scale=1.32, lift=lift, t=t)
        elif t < 27.6:
            p0 = pose_reach_box(415.0, float(floor_y), box_cx - 40.0, floor_y - 180.0, facing=1, scale=1.32, lift=1.0, t=t)
            p1 = pose_slump_sad(395.0, float(floor_y), facing=1, scale=1.32, t=t)
            wp = blend_poses(p0, p1, ease_in_out_sine(norm_t(t, 26.8, 27.6)))
        else:
            wp = pose_slump_sad(395.0, float(floor_y), facing=1, scale=1.32, t=t)
        render_character(canvas, wp, WAITER_STYLE, t=t)

    elif sid == "S5":
        # Full screen — THE BUILDER unboxes: GOLDEN EXPLOSION of earned gifts!
        floor_y = 1440
        boost = ease_out_cubic(norm_t(t, CUES["builder_lid_open"], CUES["builder_lid_open"] + 1.8))
        draw_builder_room(canvas, assets, 0, WIDTH, floor_y, t, warm_boost=0.14 + 0.45 * boost, with_desk=False)
        box_cx = 635.0
        lid_open = ease_out_cubic(norm_t(t, CUES["builder_lid_open"], CUES["builder_lid_open"] + 0.85))
        draw_gift_box(canvas, assets, box_cx, float(floor_y), size=240.0, ribbon_col=GOLD, lid_open=lid_open, is_earned=True, t=t)

        if t < 32.4:
            u = ease_out_cubic(norm_t(t, 30.8, 32.4))
            bx = lerp(230.0, 410.0, u)
            bp = pose_stand_calm(bx, float(floor_y), facing=1, scale=1.32, t=t)
        elif t < 35.1:
            lift = ease_out_cubic(norm_t(t, CUES["builder_lid_open"], CUES["builder_lid_open"] + 0.85))
            bp = pose_reach_box(410.0, float(floor_y), box_cx - 40.0, floor_y - 185.0, facing=1, scale=1.32, lift=lift, t=t)
        elif t < 36.2:
            p0 = pose_reach_box(410.0, float(floor_y), box_cx - 40.0, floor_y - 185.0, facing=1, scale=1.32, lift=1.0, t=t)
            p1 = pose_joy_wonder(405.0, float(floor_y), facing=1, scale=1.32, t=t)
            bp = blend_poses(p0, p1, ease_out_cubic(norm_t(t, 35.1, 36.2)))
        else:
            bp = pose_joy_wonder(405.0, float(floor_y), facing=1, scale=1.32, t=t)
        bp.warm_glow = max(bp.warm_glow, 0.25 + 0.65 * boost)
        render_character(canvas, bp, BUILDER_STYLE, t=t)

    elif sid == "S6":
        # Aftermath split screen: LEFT radiant home & golden star vs RIGHT cold empty box & slumped waiter
        floor_y = 1480
        left_w = WIDTH // 2
        right_w = WIDTH - left_w

        draw_builder_room(canvas, assets, 0, left_w, floor_y, t, warm_boost=0.45, with_desk=False)
        draw_waiter_room(canvas, assets, left_w, right_w, floor_y, t, with_couch=False, with_phone_glow=False)

        draw_gift_box(canvas, assets, 315.0, float(floor_y), size=160.0, ribbon_col=GOLD, lid_open=1.0, is_earned=True, t=t)
        bp = pose_joy_wonder(140.0, float(floor_y), facing=1, scale=1.08, t=t)
        render_character(canvas, bp, BUILDER_STYLE, t=t)

        draw_gift_box(canvas, assets, left_w + 320.0, float(floor_y), size=160.0, ribbon_col=(92, 114, 134), lid_open=1.0, is_earned=False, dust_u=-1.0, t=t)
        wp = pose_slump_sad(left_w + 115.0, float(floor_y), facing=1, scale=1.08, t=t)
        render_character(canvas, wp, WAITER_STYLE, t=t)

        d = ImageDraw.Draw(canvas, "RGBA")
        d.line([(left_w, 0), (left_w, HEIGHT)], fill=(255, 224, 145, 190), width=4)

    else:
        # S7: Peaceful snowy morning pullback over glowing Builder house vs dark Waiter house
        dawn = 0.28 + 0.25 * ease_out_cubic(norm_t(t, 46.8, 50.5))
        draw_twin_houses_vista(canvas, assets, t, dawn=dawn, left_bright=1.0, right_bright=0.10)
        draw_snow(canvas, assets, t, alpha=0.72)

    # Bold editorial upper-sky film-title writeups (NOT rolling subtitles!)
    for s0, s1, eyebrow, title, sub, accent in TITLE_WRITEUPS:
        if s0 <= t <= s1:
            if t < s0 + 0.50:
                u = ease_out_cubic(norm_t(t, s0, s0 + 0.50))
                ta, slide = u, (1.0 - u) * 16.0
            elif s1 < 51.9 and t > s1 - 0.55:
                u = ease_in_out_sine(norm_t(t, s1 - 0.55, s1))
                ta, slide = 1.0 - u, -u * 10.0
            else:
                ta, slide = 1.0, 0.0
            draw_title_writeup(canvas, eyebrow, title, ta, accent=accent, subtitle=sub, slide_px=slide)
            break

    return canvas


def render_keyframes(assets: WinterAssets) -> None:
    os.makedirs(KEYFRAME_DIR, exist_ok=True)
    targets = [
        ("01_vista_2p2s.png", 2.2),
        ("02_split_nights_10p5s.png", 10.5),
        ("03_dawn_21p0s.png", 21.0),
        ("04_waiter_empty_26p2s.png", 26.2),
        ("05_waiter_sad_28p8s.png", 28.8),
        ("06_builder_earned_35p5s.png", 35.5),
        ("07_aftermath_split_44p0s.png", 44.0),
        ("08_ending_49p5s.png", 49.5),
    ]
    for name, ts in targets:
        p = os.path.join(KEYFRAME_DIR, name)
        render_frame(ts, assets).save(p)
        print(f"Saved keyframe: {p}")


def render_full_video(assets: WinterAssets, out_path: str) -> None:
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
        frame = render_frame(fi / float(FPS), assets)
        proc.stdin.write(frame.tobytes())
        if (fi + 1) % 300 == 0 or fi == TOTAL_FRAMES - 1:
            elapsed = time.time() - t0
            print(f"Frame {fi + 1}/{TOTAL_FRAMES} ({100.0 * (fi + 1) / TOTAL_FRAMES:.1f}%) - {(fi + 1) / max(1e-4, elapsed):.1f} fps", flush=True)
    proc.stdin.close()
    err = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"FFmpeg failed ({ret}):\n{err[-1500:]}")
    print(f"Silent master saved: {out_path}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--keyframes", action="store_true")
    parser.add_argument("--full", action="store_true")
    args = parser.parse_args()
    assets = WinterAssets()
    if args.keyframes or not args.full:
        render_keyframes(assets)
    if args.full:
        render_full_video(assets, os.path.join(OUT_DIR, "whats_in_the_box_silent.mp4"))


if __name__ == "__main__":
    main()
