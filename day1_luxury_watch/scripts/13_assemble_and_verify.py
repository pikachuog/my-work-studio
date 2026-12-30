"""
13_assemble_and_verify.py — Pure-Python H.264 Master Assembly & QA Verification.

Verifies all 960 rendered PNG frames (frame_0000.png .. frame_0959.png), assembles
a strictly silent 1080x1920 @ 24 FPS H.264 (yuv420p, bt709/tv, faststart) MP4 master
using ffmpeg, and runs automated ffprobe + blackdetect + freezedetect + luminance QA.
Saves logs/final_video_qa.json.

Usage:
  python3 scripts/13_assemble_and_verify.py
  python3 scripts/13_assemble_and_verify.py --renders-dir renders --output final/day1_luxury_watch_1080x1920_silent.mp4
"""

import argparse
import json
import pathlib
import re
import shutil
import subprocess
import sys

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MIN_PNG_BYTES = 1024


def _parse_args():
    p = argparse.ArgumentParser(description="Assemble PNG sequence into bt709 H.264 MP4 and run QA.")
    p.add_argument("--renders-dir", type=str, default=str(PROJECT_ROOT / "renders"))
    p.add_argument(
        "--output",
        type=str,
        default=str(PROJECT_ROOT / "final" / "day1_luxury_watch_1080x1920_silent.mp4"),
    )
    p.add_argument("--start-frame", type=int, default=0)
    p.add_argument("--total-frames", type=int, default=960)
    p.add_argument("--fps", type=int, default=24)
    p.add_argument("--crf", type=int, default=17)
    p.add_argument("--preset", type=str, default="slow")
    p.add_argument("--width", type=int, default=1080)
    p.add_argument("--height", type=int, default=1920)
    p.add_argument("--report", type=str, default=str(PROJECT_ROOT / "logs" / "final_video_qa.json"))
    p.add_argument("--skip-encode", action="store_true", help="Only run QA checks on existing MP4.")
    return p.parse_args()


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


def group_ranges(nums):
    if not nums:
        return []
    nums = sorted(nums)
    out = []
    s = p = nums[0]
    for n in nums[1:]:
        if n == p + 1:
            p = n
        else:
            out.append([s, p])
            s = p = n
    out.append([s, p])
    return out


def ensure_tool(name):
    path = shutil.which(name)
    if not path:
        raise RuntimeError(f"Required tool '{name}' not found on PATH. Install ffmpeg first (apt-get install -y ffmpeg).")
    return path


def verify_sequence(renders_dir: pathlib.Path, start_frame: int, total_frames: int):
    missing = []
    for f in range(start_frame, start_frame + total_frames):
        fp = renders_dir / f"frame_{f:04d}.png"
        if not is_valid_png(fp):
            missing.append(f)
    return missing


def assemble_mp4(ffmpeg_bin, renders_dir, output_mp4, start_frame, total_frames, fps, crf, preset):
    output_mp4.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        ffmpeg_bin,
        "-y",
        "-framerate", str(fps),
        "-start_number", str(start_frame),
        "-i", str(renders_dir / "frame_%04d.png"),
        "-frames:v", str(total_frames),
        # Convert RGB PNG accurately using BT.709 matrix and TV range before yuv420p encoding
        "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
        "-c:v", "libx264",
        "-preset", preset,
        "-crf", str(crf),
        "-profile:v", "high",
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709",
        "-color_primaries", "bt709",
        "-color_trc", "bt709",
        "-color_range", "tv",
        "-movflags", "+faststart",
        "-an",
        str(output_mp4),
    ]
    print("[13_assemble] Running:", " ".join(cmd))
    res = subprocess.run(cmd, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"ffmpeg encode failed with exit code {res.returncode}")


def probe_mp4(ffprobe_bin, output_mp4):
    cmd = [
        ffprobe_bin,
        "-v", "error",
        "-print_format", "json",
        "-show_format",
        "-show_streams",
        str(output_mp4),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return json.loads(res.stdout)


def analyze_video_signals(ffmpeg_bin, output_mp4):
    """Run blackdetect, freezedetect, and YAVG luminance stats in one decode pass."""
    vf = (
        "blackdetect=d=0.1:pix_th=0.05,"
        "freezedetect=n=0.003:d=1.5,"
        "signalstats,metadata=print:key=lavfi.signalstats.YAVG"
    )
    cmd = [ffmpeg_bin, "-v", "info", "-i", str(output_mp4), "-vf", vf, "-f", "null", "-"]
    res = subprocess.run(cmd, capture_output=True, text=True)
    log = (res.stdout or "") + "\n" + (res.stderr or "")

    blacks = re.findall(r"black_start:([\d.]+)\s+black_end:([\d.]+)\s+black_duration:([\d.]+)", log)
    freezes = re.findall(r"lavfi\.freezedetect\.freeze_duration:\s*([\d.]+)", log)
    yavgs = [float(x) for x in re.findall(r"lavfi\.signalstats\.YAVG=([\d.]+)", log)]

    lum_stats = {}
    if yavgs:
        lum_stats = {
            "mean": round(sum(yavgs) / len(yavgs), 2),
            "min": round(min(yavgs), 2),
            "max": round(max(yavgs), 2),
            "frames_measured": len(yavgs),
        }
    return {
        "black_segments": [
            {"start": float(a), "end": float(b), "duration": float(c)} for a, b, c in blacks
        ],
        "freeze_events_gt_1_5s": [float(d) for d in freezes],
        "luminance_yavg": lum_stats,
    }


def main():
    args = _parse_args()
    renders_dir = pathlib.Path(args.renders_dir).resolve()
    output_mp4 = pathlib.Path(args.output).resolve()
    report_path = pathlib.Path(args.report).resolve()
    report_path.parent.mkdir(parents=True, exist_ok=True)

    ffmpeg_bin = ensure_tool("ffmpeg")
    ffprobe_bin = ensure_tool("ffprobe")

    errors = []
    warnings = []
    missing_frames = []

    if not args.skip_encode:
        if not renders_dir.exists():
            print(f"[13_assemble] ERROR: Renders directory not found: {renders_dir}")
            sys.exit(1)
        missing_frames = verify_sequence(renders_dir, args.start_frame, args.total_frames)
        if missing_frames:
            ranges = group_ranges(missing_frames)
            print(
                f"[13_assemble] ERROR: Cannot assemble — {len(missing_frames)} of {args.total_frames} "
                f"frames missing/corrupt. Ranges: {ranges}"
            )
            print("[13_assemble] Re-run Cell 5 (12_render_final_sequence.py) to finish missing frames.")
            sys.exit(1)
        assemble_mp4(
            ffmpeg_bin,
            renders_dir,
            output_mp4,
            args.start_frame,
            args.total_frames,
            args.fps,
            args.crf,
            args.preset,
        )

    if not output_mp4.exists():
        print(f"[13_assemble] ERROR: Output MP4 not found: {output_mp4}")
        sys.exit(1)

    probe = probe_mp4(ffprobe_bin, output_mp4)
    streams = probe.get("streams", [])
    v_streams = [s for s in streams if s.get("codec_type") == "video"]
    a_streams = [s for s in streams if s.get("codec_type") == "audio"]
    fmt = probe.get("format", {})

    if len(v_streams) != 1:
        errors.append(f"Expected 1 video stream, got {len(v_streams)}")
    if len(a_streams) != 0:
        errors.append(f"Expected 0 audio streams (strictly silent), got {len(a_streams)}")

    vs = v_streams[0] if v_streams else {}
    width = int(vs.get("width", 0))
    height = int(vs.get("height", 0))
    nb_frames = int(vs.get("nb_frames", 0))
    codec = vs.get("codec_name", "")
    pix_fmt = vs.get("pix_fmt", "")
    r_fps = vs.get("r_frame_rate", "")
    color_space = vs.get("color_space", "")
    color_primaries = vs.get("color_primaries", "")
    color_transfer = vs.get("color_transfer", "")
    color_range = vs.get("color_range", "")
    duration_sec = round(float(fmt.get("duration", 0.0)), 3)
    expected_duration = round(args.total_frames / float(args.fps), 3)
    size_mb = round(output_mp4.stat().st_size / (1024 * 1024), 2)

    if codec != "h264":
        errors.append(f"Expected h264 codec, got '{codec}'")
    if pix_fmt != "yuv420p":
        errors.append(f"Expected yuv420p pix_fmt, got '{pix_fmt}'")
    if (width, height) != (args.width, args.height):
        errors.append(f"Expected {args.width}x{args.height}, got {width}x{height}")
    if nb_frames != args.total_frames:
        errors.append(f"Expected {args.total_frames} frames, got {nb_frames}")
    if r_fps != f"{args.fps}/1":
        errors.append(f"Expected {args.fps}/1 fps, got '{r_fps}'")
    if abs(duration_sec - expected_duration) > 0.05:
        errors.append(f"Expected duration ~{expected_duration}s, got {duration_sec}s")
    for tag_name, actual in [
        ("color_space", color_space),
        ("color_primaries", color_primaries),
        ("color_transfer", color_transfer),
    ]:
        if actual != "bt709":
            errors.append(f"Expected {tag_name}='bt709', got '{actual}'")
    if color_range != "tv":
        errors.append(f"Expected color_range='tv', got '{color_range}'")

    signals = analyze_video_signals(ffmpeg_bin, output_mp4)
    if signals["black_segments"]:
        warnings.append(f"Detected black segment(s): {signals['black_segments']}")
    if signals["freeze_events_gt_1_5s"]:
        warnings.append(f"Detected freeze(s) > 1.5s: {signals['freeze_events_gt_1_5s']}")

    report = {
        "output_mp4": str(output_mp4),
        "file_size_mb": size_mb,
        "codec": codec,
        "profile": vs.get("profile", ""),
        "pix_fmt": pix_fmt,
        "resolution": [width, height],
        "fps": r_fps,
        "nb_frames": nb_frames,
        "duration_sec": duration_sec,
        "audio_streams": len(a_streams),
        "color_tags": {
            "color_space": color_space,
            "color_primaries": color_primaries,
            "color_transfer": color_transfer,
            "color_range": color_range,
        },
        "encode_settings": {
            "crf": args.crf,
            "preset": args.preset,
        },
        "signals": signals,
        "warnings": warnings,
        "errors": errors,
        "passed": len(errors) == 0,
    }
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("[13_assemble] QA REPORT:", json.dumps(report, indent=2))
    if not report["passed"]:
        print(f"[13_assemble] QA FAILED: {errors}")
        sys.exit(1)
    print(f"[13_assemble] QA PASS — Master ready: {output_mp4} ({size_mb} MB)")


if __name__ == "__main__":
    main()
