"""Frame compositor for The Mirror Race V3 (pure visual, zero text, true biomechanical sprint gait)."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import time
from typing import List, Tuple

from PIL import Image

from config import (
    WIDTH,
    HEIGHT,
    FPS,
    TOTAL_FRAMES,
    OUT_DIR,
    KEYFRAME_DIR,
    CYAN,
    CORAL_RED,
    EMERALD,
    GOLD,
    HERO_STYLE,
    GIANT_STYLES,
    SCALE_HERO,
    SCALE_GIANT,
    STRIDE_HERO_PX,
    STRIDE_GIANT_PX,
    LANE_Y,
    LANE_SCALE,
)
from easing import (
    clamp,
    lerp,
    norm_t,
    ease_in_out_sine,
    ease_out_cubic,
)
from scene_plan import (
    get_camera,
    get_camera_shake,
    get_hero_x,
    get_giant_xs,
    get_ghost_state,
    get_giant_lanes_alpha,
    get_shockwaves,
)
from rig import (
    Pose,
    blend_poses,
    pose_crouch_start,
    pose_run_biomech,
    pose_trip_skid,
    pose_push_up_recover,
    pose_slump_sit,
    pose_stand_idle,
    render_runner,
)
from environment import (
    EnvAssets,
    draw_track_environment,
    draw_shockwaves,
    draw_golden_rays,
    draw_title_writeup,
)

# Punchy film-title writeups floating in the upper sky (NOT subtitles!)
TITLE_WRITEUPS = [
    # (start_s, end_s, eyebrow, title, subtitle, accent)
    (0.15,  4.10, "A SHORT FILM",   "THE MIRROR RACE", "Stop chasing giants.", CYAN),
    (12.35, 17.80, "THE TRAP",      "WRONG RACE.",     "",                     CORAL_RED),
    (21.65, 27.60, "THE SHIFT",     "ONLY ONE RIVAL.", "",                     CYAN),
    (43.55, 48.20, "DAY BY DAY",    "YESTERDAY LOST.", "",                     GOLD),
    (50.55, 55.00, "REMEMBER",      "BEAT YESTERDAY.", "You vs. you.",         EMERALD),
]


def _lerp_rgb(c0: Tuple[int, int, int], c1: Tuple[int, int, int], u: float) -> Tuple[int, int, int]:
    u = clamp(u)
    return (
        int(round(lerp(c0[0], c1[0], u))),
        int(round(lerp(c0[1], c1[1], u))),
        int(round(lerp(c0[2], c1[2], u))),
    )


def _apply_overscan_shake(img: Image.Image, dx: float, dy: float) -> Image.Image:
    if abs(dx) < 0.2 and abs(dy) < 0.2:
        return img
    w, h = img.size
    pad = 26
    scaled = img.resize((w + 2 * pad, h + 2 * pad), Image.Resampling.BILINEAR)
    ox = int(round(clamp(pad - dx, 0, 2 * pad)))
    oy = int(round(clamp(pad - dy, 0, 2 * pad)))
    return scaled.crop((ox, oy, ox + w, oy + h))


def _compute_hero_pose(t: float, hx: float) -> Pose:
    hy = LANE_Y[3]
    if t < 1.8:
        return pose_crouch_start(hx, hy, scale=SCALE_HERO, t=t)
    if t < 2.38:
        # Smooth explosive drive phase out of starting blocks
        p0 = pose_crouch_start(hx, hy, scale=SCALE_HERO, t=t)
        p1 = pose_run_biomech(hx, hy, STRIDE_HERO_PX, scale=SCALE_HERO, effort=0.82, t=t)
        return blend_poses(p0, p1, ease_out_cubic(norm_t(t, 1.8, 2.38)))
    if t < 9.0:
        tired = ease_in_out_sine(norm_t(t, 4.2, 8.8))
        p = pose_run_biomech(hx, hy, STRIDE_HERO_PX, scale=SCALE_HERO, effort=0.78, tired=tired, t=t)
        p.strain_alpha = 0.50 * tired
        p.strain_phase = t * 14.0
        return p
    if t < 12.6:
        p = pose_run_biomech(hx, hy, STRIDE_HERO_PX, scale=SCALE_HERO, effort=0.92, tired=0.80, t=t)
        p.strain_alpha = 0.85
        p.strain_phase = t * 17.0
        return p
    if t < 14.15:
        # Realistic 3-stage stumble -> grounded skid -> one-knee push-up -> sprint resume!
        p_run = pose_run_biomech(hx, hy, STRIDE_HERO_PX, scale=SCALE_HERO, effort=0.68, tired=0.85, t=t)
        p_skid = pose_trip_skid(hx, hy, scale=SCALE_HERO, t=t)
        p_push = pose_push_up_recover(hx, hy, scale=SCALE_HERO, t=t)
        if t < 12.88:
            return blend_poses(p_run, p_skid, ease_out_cubic(norm_t(t, 12.6, 12.88)))
        if t < 13.22:
            return p_skid
        if t < 13.68:
            return blend_poses(p_skid, p_push, ease_in_out_sine(norm_t(t, 13.22, 13.68)))
        return blend_poses(p_push, p_run, ease_out_cubic(norm_t(t, 13.68, 14.15)))
    if t < 18.8:
        tired = lerp(0.70, 1.0, norm_t(t, 15.0, 18.8))
        p = pose_run_biomech(hx, hy, STRIDE_HERO_PX, scale=SCALE_HERO, effort=0.52, tired=tired, t=t)
        p.strain_alpha = 0.58 * (1.0 - norm_t(t, 17.5, 18.8))
        p.strain_phase = t * 12.0
        return p
    if t < 19.6:
        p_run = pose_run_biomech(hx, hy, STRIDE_HERO_PX, scale=SCALE_HERO, effort=0.25, tired=1.0, t=t)
        p_sit = pose_slump_sit(hx, hy, scale=SCALE_HERO, head_lift=0.0, t=t)
        return blend_poses(p_run, p_sit, ease_out_cubic(norm_t(t, 18.8, 19.6)))
    if t < 26.5:
        lift = ease_in_out_sine(norm_t(t, 23.8, 24.8))
        return pose_slump_sit(hx, hy, scale=SCALE_HERO, head_lift=lift, t=t)
    if t < 27.8:
        p0 = pose_slump_sit(hx, hy, scale=SCALE_HERO, head_lift=1.0, t=t)
        p1 = pose_stand_idle(hx, hy, scale=SCALE_HERO, t=t)
        return blend_poses(p0, p1, ease_out_cubic(norm_t(t, 26.5, 27.8)))
    if t < 29.4:
        return pose_stand_idle(hx, hy, scale=SCALE_HERO, head_tilt=-0.06, t=t)
    if t < 30.2:
        p0 = pose_stand_idle(hx, hy, scale=SCALE_HERO, t=t)
        p1 = pose_crouch_start(hx, hy, scale=SCALE_HERO, t=t)
        return blend_poses(p0, p1, ease_in_out_sine(norm_t(t, 29.4, 30.2)))
    if t < 30.78:
        p0 = pose_crouch_start(hx, hy, scale=SCALE_HERO, t=t)
        p1 = pose_run_biomech(hx, hy, STRIDE_HERO_PX, scale=SCALE_HERO, effort=0.84, t=t)
        return blend_poses(p0, p1, ease_out_cubic(norm_t(t, 30.2, 30.78)))
    if t < 49.0:
        eff = lerp(0.80, 1.0, norm_t(t, 31.0, 44.0))
        p = pose_run_biomech(hx, hy, STRIDE_HERO_PX, scale=SCALE_HERO, effort=eff, tired=0.0, t=t)
        if t >= 34.2:
            p.gold_aura = lerp(0.30, 0.94, ease_out_cubic(norm_t(t, 34.2, 45.5)))
        else:
            p.cyan_aura = 0.24
        return p
    if t < 50.5:
        u = ease_out_cubic(norm_t(t, 49.0, 50.5))
        p_run = pose_run_biomech(hx, hy, STRIDE_HERO_PX, scale=SCALE_HERO, effort=lerp(0.85, 0.18, u), t=t)
        p_idle = pose_stand_idle(hx, hy, scale=SCALE_HERO, head_tilt=-0.10, t=t)
        p = blend_poses(p_run, p_idle, u)
        p.gold_aura = lerp(0.85, 0.42, u)
        return p
    p = pose_stand_idle(hx, hy, scale=SCALE_HERO, head_tilt=-0.10, t=t)
    p.gold_aura = 0.42
    return p


def render_frame(t: float, assets: EnvAssets) -> Image.Image:
    cam = get_camera(t)
    hx = get_hero_x(t)
    gxs = get_giant_xs(t)
    g_lanes_a = get_giant_lanes_alpha(t)
    ghost_vis, ghost_x, ghost_a, ghost_gold = get_ghost_state(t)

    canvas = assets.bg_full.copy()

    finish_x = 5600.0 if 15.0 <= t <= 22.0 else (2400.0 if 5.0 <= t < 9.0 else None)
    ribbon_x = get_hero_x(49.0) if t >= 47.2 else None
    ribbon_broken_u = norm_t(t, 49.0, 49.85) if t >= 49.0 else -1.0
    pistol_flash = 1.0 - norm_t(t, 1.8, 2.08) if 1.8 <= t <= 2.08 else 0.0
    speed_lines = 0.0
    if 38.0 <= t < 49.0:
        speed_lines = ease_out_cubic(norm_t(t, 38.0, 40.5)) * (1.0 - norm_t(t, 48.2, 49.0))
    gold_floor = ease_out_cubic(norm_t(t, 44.0, 46.5)) * 0.85 if t >= 44.0 else 0.0

    # Render soft sunrise bloom subtly over track/sky AFTER track so there's zero hard horizontal cutoff line!
    w2s = draw_track_environment(
        canvas, assets, cam.x, cam.y, cam.zoom,
        giant_lanes_alpha=g_lanes_a,
        gold_glow_floor=gold_floor,
        finish_line_x=finish_x,
        ribbon_x=ribbon_x,
        ribbon_broken_u=ribbon_broken_u,
        pistol_flash=pistol_flash,
        speed_lines_alpha=speed_lines,
        t=t,
    )
    if t >= 50.2:
        ray_a = ease_out_cubic(norm_t(t, 50.2, 52.0)) * 0.72
        ox = (hx - cam.x) * cam.zoom + WIDTH * 0.5
        oy = (-150.0 - cam.y) * cam.zoom + HEIGHT * 0.56
        draw_golden_rays(canvas, ox, oy, ray_a)

    # 1. Giants with smooth crouch-launch blend (FIXES V2 1-frame snap at 1.8s!)
    if g_lanes_a > 0.02:
        for i in (0, 1, 2):
            gx = gxs[i]
            gy = LANE_Y[i]
            sc = SCALE_GIANT * LANE_SCALE[i]
            if t < 1.8:
                gp = pose_crouch_start(gx, gy, scale=sc, t=t + i * 0.2)
            elif t < 2.42:
                p0 = pose_crouch_start(gx, gy, scale=sc, t=t + i * 0.2)
                p1 = pose_run_biomech(gx, gy, STRIDE_GIANT_PX * LANE_SCALE[i], scale=sc, effort=0.68, t=t)
                gp = blend_poses(p0, p1, ease_out_cubic(norm_t(t, 1.8, 2.42)))
            elif 15.0 <= t < 30.2:
                gp = pose_stand_idle(gx, gy, scale=sc, facing=-1, arms_crossed=True, t=t + i * 0.3)
            else:
                passed_t = (45.2, 46.2, 47.2)[i]
                shock = ease_out_cubic(norm_t(t, passed_t - 0.1, passed_t + 0.35)) if t >= 44.0 else 0.0
                gp = pose_run_biomech(gx, gy, STRIDE_GIANT_PX * LANE_SCALE[i], scale=sc, effort=0.64, look_back=shock, t=t)
            render_runner(
                canvas, gp, w2s, cam.zoom,
                style=GIANT_STYLES[i],
                alpha=g_lanes_a * 0.96,
                with_reflection=(g_lanes_a > 0.35),
                t=t,
            )

    # 2. Holographic Ghost ("Yesterday-Him") — smoothly slows into Hero at 49.0-50.5s!
    if ghost_vis and ghost_a > 0.01:
        g_col = _lerp_rgb(CYAN, GOLD, ghost_gold)
        if 26.5 <= t < 30.2:
            gh_pose = pose_stand_idle(ghost_x, LANE_Y[3], scale=SCALE_HERO, t=t)
        elif t >= 49.0:
            u = ease_out_cubic(norm_t(t, 49.0, 50.5))
            pr = pose_run_biomech(ghost_x, LANE_Y[3], STRIDE_HERO_PX, scale=SCALE_HERO, effort=lerp(0.75, 0.18, u), t=t)
            pi = pose_stand_idle(ghost_x, LANE_Y[3], scale=SCALE_HERO, head_tilt=-0.10, t=t)
            gh_pose = blend_poses(pr, pi, u)
        else:
            gh_pose = pose_run_biomech(ghost_x, LANE_Y[3], STRIDE_HERO_PX, scale=SCALE_HERO, effort=0.76, t=t)
        gh_pose.gold_aura = ghost_gold * 0.62 * ghost_a
        gh_pose.cyan_aura = (1.0 - ghost_gold) * 0.62 * ghost_a
        render_runner(
            canvas, gh_pose, w2s, cam.zoom,
            style=HERO_STYLE,
            alpha=ghost_a,
            is_ghost=True,
            ghost_override=g_col,
            with_reflection=False,
            t=t,
        )

    # 3. Crisp blazing golden/cyan afterimages behind hero in S8-S9
    if 39.2 <= t < 48.8:
        for k, dt_back in enumerate((0.048, 0.096)):
            tx = get_hero_x(max(0.0, t - dt_back))
            ap = pose_run_biomech(tx, LANE_Y[3], STRIDE_HERO_PX, scale=SCALE_HERO, effort=0.98, t=t - dt_back)
            render_runner(
                canvas, ap, w2s, cam.zoom,
                style=HERO_STYLE,
                alpha=0.28 - k * 0.11,
                is_ghost=True,
                ghost_override=GOLD if k == 0 else CYAN,
                with_reflection=False,
                t=t,
            )

    # 4. Hero stickman
    hero_pose = _compute_hero_pose(t, hx)
    render_runner(
        canvas, hero_pose, w2s, cam.zoom,
        style=HERO_STYLE,
        alpha=1.0,
        with_reflection=True,
        t=t,
    )

    # 5. Gold + Cyan shockwave rings
    draw_shockwaves(canvas, assets, w2s, cam.zoom, get_shockwaves(t))

    # 6. Overscan shake
    sx, sy = get_camera_shake(t)
    if abs(sx) > 0.1 or abs(sy) > 0.1:
        canvas = _apply_overscan_shake(canvas, sx, sy)

    # 7. Bold upper-sky editorial title writeups (NOT rolling subtitles!)
    for s0, s1, eyebrow, title, sub, accent in TITLE_WRITEUPS:
        if s0 <= t <= s1:
            if t < s0 + 0.48:
                u = ease_out_cubic(norm_t(t, s0, s0 + 0.48))
                ta = u
                slide = (1.0 - u) * 18.0
            elif s1 < 54.9 and t > s1 - 0.55:
                u = ease_in_out_sine(norm_t(t, s1 - 0.55, s1))
                ta = 1.0 - u
                slide = -u * 10.0
            else:
                ta = 1.0
                slide = 0.0
            draw_title_writeup(canvas, eyebrow, title, ta, accent=accent, subtitle=sub, slide_px=slide)
            break

    return canvas


def render_keyframes(assets: EnvAssets) -> None:
    os.makedirs(KEYFRAME_DIR, exist_ok=True)
    targets = [
        ("v3_blocks_1p2s.png", 1.2),
        ("v3_lap1_4p2s.png", 4.2),
        ("v3_trip_12p9s.png", 12.9),
        ("v3_recover_13p6s.png", 13.6),
        ("v3_silence_24p5s.png", 24.5),
        ("v3_overtake_34p3s.png", 34.3),
        ("v3_breakthrough_46p2s.png", 46.2),
        ("v3_ribbon_49p0s.png", 49.0),
        ("v3_end_54p0s.png", 54.0),
    ]
    for name, ts in targets:
        p = os.path.join(KEYFRAME_DIR, name)
        render_frame(ts, assets).save(p)
        print(f"Saved keyframe: {p}")


def render_full_video(assets: EnvAssets, out_path: str) -> None:
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{WIDTH}x{HEIGHT}",
        "-pix_fmt", "rgb24",
        "-r", str(FPS),
        "-i", "-",
        "-an",
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709",
        "-color_primaries", "bt709",
        "-color_trc", "bt709",
        "-color_range", "tv",
        "-x264-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709",
        "-tag:v", "avc1",
        "-movflags", "+faststart",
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
    assets = EnvAssets()
    if args.keyframes or not args.full:
        render_keyframes(assets)
    if args.full:
        render_full_video(assets, os.path.join(OUT_DIR, "the_mirror_race_silent.mp4"))


if __name__ == "__main__":
    main()
