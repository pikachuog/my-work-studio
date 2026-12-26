"""
12_render_final_sequence.py — Resumable Final 1080x1920 @ 24 FPS Silent PNG Sequence Renderer.

Designed for Google Colab Pro (Tesla T4) with automatic reconnect/resume safety:
  - Opens checkpoints/day1_watch_final.blend (or --blend <path>)
  - Overrides any stale Windows paths so output lands in <PROJECT_ROOT>/renders/frame_XXXX.png
  - Locks EEVEE Next, 1080x1920, 24 FPS, Standard color management, Freestyle #15171C (1.8px),
    compositor bloom, RGB 8-bit PNG, strictly SILENT (audio_codec='NONE')
  - Scans existing frames (verifying PNG header & non-empty size) and renders ONLY missing ranges
  - Supports --frames 110,360,710 for rapid final-resolution smoke tests
  - Writes logs/final_render_status.json

Usage (via Blender):
  blender --background --factory-startup --python scripts/12_render_final_sequence.py -- --start 0 --end 959 --samples 32
  blender --background --factory-startup --python scripts/12_render_final_sequence.py -- --frames 110,360,710 --samples 32
"""

import argparse
import importlib
import json
import pathlib
import sys
import time
import bpy

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

s10 = importlib.import_module("10_render_config")

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MIN_PNG_BYTES = 1024


def _parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = []

    p = argparse.ArgumentParser(description="Resumable final 1080x1920 PNG sequence renderer.")
    p.add_argument(
        "--blend",
        type=str,
        default=str(PROJECT_ROOT / "checkpoints" / "day1_watch_final.blend"),
        help="Path to packed final .blend file.",
    )
    p.add_argument(
        "--output-dir",
        type=str,
        default=str(PROJECT_ROOT / "renders"),
        help="Directory to write frame_XXXX.png files.",
    )
    p.add_argument("--start", type=int, default=0, help="Start frame (inclusive).")
    p.add_argument("--end", type=int, default=959, help="End frame (inclusive).")
    p.add_argument(
        "--frames",
        type=str,
        default="",
        help="Optional comma-separated frame list for smoke tests (e.g. 110,360,710).",
    )
    p.add_argument("--samples", type=int, default=32, help="EEVEE Next TAA render samples.")
    p.add_argument(
        "--color-mode",
        type=str,
        default="RGB",
        choices=["RGB", "RGBA"],
        help="PNG color mode (RGB recommended for opaque H.264 master).",
    )
    p.add_argument(
        "--overwrite",
        action="store_true",
        help="Re-render frames even if valid PNGs already exist.",
    )
    p.add_argument(
        "--dry-run",
        action="store_true",
        help="Inspect existing frames and print missing ranges without rendering.",
    )
    return p.parse_args(argv)


def is_valid_png(path: pathlib.Path) -> bool:
    if not path.is_file():
        return False
    try:
        if path.stat().st_size < MIN_PNG_BYTES:
            return False
        with path.open("rb") as f:
            return f.read(8) == PNG_MAGIC
    except OSError:
        return False


def group_contiguous_ranges(frames):
    if not frames:
        return []
    frames = sorted(set(frames))
    ranges = []
    start = prev = frames[0]
    for f in frames[1:]:
        if f == prev + 1:
            prev = f
        else:
            ranges.append((start, prev))
            start = prev = f
    ranges.append((start, prev))
    return ranges


def scan_frames(out_dir: pathlib.Path, target_frames):
    existing = []
    missing = []
    corrupt = []
    for f in target_frames:
        fp = out_dir / f"frame_{f:04d}.png"
        if is_valid_png(fp):
            existing.append(f)
        elif fp.exists():
            corrupt.append(f)
            missing.append(f)
        else:
            missing.append(f)
    return existing, missing, corrupt


def main():
    args = _parse_args()
    blend_path = pathlib.Path(args.blend).resolve()
    out_dir = pathlib.Path(args.output_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    status_path = PROJECT_ROOT / "logs" / "final_render_status.json"
    status_path.parent.mkdir(parents=True, exist_ok=True)

    if not blend_path.exists():
        print(f"[12_render_final] ERROR: Missing final .blend file: {blend_path}")
        print("[12_render_final] Run Cell 2 (main_pipeline.py) first to generate day1_watch_final.blend.")
        sys.exit(1)

    if args.frames.strip():
        target_frames = sorted({int(x.strip()) for x in args.frames.split(",") if x.strip()})
        mode = "smoke_test"
    else:
        if args.start < 0 or args.end < args.start:
            print(f"[12_render_final] ERROR: Invalid range {args.start}..{args.end}")
            sys.exit(1)
        target_frames = list(range(args.start, args.end + 1))
        mode = "sequence"

    # Pre-scan before launching render
    existing, missing, corrupt = scan_frames(out_dir, target_frames)
    if corrupt:
        print(f"[12_render_final] Removing {len(corrupt)} incomplete/corrupt PNG(s): {corrupt[:10]}")
        for f in corrupt:
            try:
                (out_dir / f"frame_{f:04d}.png").unlink()
            except OSError:
                pass

    to_render = list(target_frames) if args.overwrite else missing
    ranges = group_contiguous_ranges(to_render)

    print(
        f"[12_render_final] Mode={mode} | Blend={blend_path.name} | Out={out_dir}\n"
        f"[12_render_final] Target={len(target_frames)} | Valid existing={len(existing)} | "
        f"To render={len(to_render)} | Ranges={ranges}"
    )

    if args.dry_run or not to_render:
        status = {
            "mode": mode,
            "blend_file": str(blend_path),
            "output_dir": str(out_dir),
            "samples": args.samples,
            "color_mode": args.color_mode,
            "target_count": len(target_frames),
            "existing_valid_count": len(existing),
            "rendered_this_run": 0,
            "remaining_missing": len(missing),
            "missing_ranges": ranges,
            "elapsed_sec": 0.0,
            "avg_sec_per_frame": None,
            "complete": len(missing) == 0,
        }
        status_path.write_text(json.dumps(status, indent=2), encoding="utf-8")
        print(f"[12_render_final] Nothing to render. Status saved to {status_path}")
        return

    # Open packed final .blend and enforce Colab-safe final render config
    bpy.ops.wm.open_mainfile(filepath=str(blend_path))
    s10.configure_final_render(
        output_mode="PNG_SEQUENCE",
        samples=args.samples,
        color_mode=args.color_mode,
    )
    scene = bpy.context.scene
    scene.render.use_overwrite = bool(args.overwrite)
    scene.render.use_placeholder = False
    scene.render.use_file_extension = True
    scene.render.filepath = str(out_dir / "frame_")

    t0 = time.time()
    if mode == "smoke_test":
        for f in to_render:
            scene.frame_set(f)
            scene.render.filepath = str(out_dir / f"frame_{f:04d}")
            print(f"[12_render_final] Smoke render frame {f:04d} -> {out_dir / f'frame_{f:04d}.png'}")
            bpy.ops.render.render(write_still=True)
    else:
        for r_start, r_end in ranges:
            scene.frame_start = r_start
            scene.frame_end = r_end
            scene.frame_step = 1
            scene.render.filepath = str(out_dir / "frame_")
            print(f"[12_render_final] Rendering contiguous range {r_start:04d}..{r_end:04d} ({r_end - r_start + 1} frames)...")
            bpy.ops.render.render(animation=True)
        # Restore full timeline range metadata
        scene.frame_start = 0
        scene.frame_end = 959

    elapsed = time.time() - t0
    final_existing, final_missing, _ = scan_frames(out_dir, target_frames)
    final_ranges = group_contiguous_ranges(final_missing)
    avg_spf = round(elapsed / max(1, len(to_render)), 2)

    status = {
        "mode": mode,
        "blend_file": str(blend_path),
        "output_dir": str(out_dir),
        "resolution": [scene.render.resolution_x, scene.render.resolution_y],
        "fps": scene.render.fps,
        "samples": args.samples,
        "color_mode": args.color_mode,
        "freestyle_enabled": bool(scene.render.use_freestyle),
        "view_transform": scene.view_settings.view_transform,
        "audio_codec": scene.render.ffmpeg.audio_codec,
        "target_count": len(target_frames),
        "existing_valid_count": len(final_existing),
        "rendered_this_run": len(to_render),
        "remaining_missing": len(final_missing),
        "missing_ranges": final_ranges,
        "elapsed_sec": round(elapsed, 2),
        "avg_sec_per_frame": avg_spf,
        "complete": len(final_missing) == 0,
    }
    status_path.write_text(json.dumps(status, indent=2), encoding="utf-8")
    print("[12_render_final] DONE:", json.dumps(status, indent=2))
    if final_missing:
        print(f"[12_render_final] WARNING: {len(final_missing)} frames still missing: {final_ranges}")
        sys.exit(2)


if __name__ == "__main__":
    main()
