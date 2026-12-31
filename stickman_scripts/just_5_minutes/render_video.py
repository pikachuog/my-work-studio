"""Blazing-fast 60 FPS Illustrated Renderer, Contact-Sheet Auditor & Muxer for 'JUST 5 MINUTES'."""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import time
import zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw
import numpy as np

from config import WIDTH, HEIGHT, FPS, DURATION, TOTAL_FRAMES, OUT_DIR, KEYFRAME_DIR, AUDIT_DIR, THUMB_DIR, BASE_DIR, get_font
from art_room import RoomArt
from scenes import render_frame

PREVIEW_SAMPLES = [
    ("01 Cozy Desk", 0.4), ("02 Ping 5m", 1.75), ("03 Pick Up", 3.4), ("04 Scroll 1", 5.5),
    ("05 Drain", 8.8), ("06 Slouch", 11.1), ("07 Cage", 13.5), ("08 Critical", 16.8),
    ("09 Blackout", 17.8), ("10 Silence", 18.9), ("11 Ember", 20.5), ("12 FaceDown", 22.3),
    ("13 Walk", 23.9), ("14 Sunrise", 25.4), ("15 100% Gold", 26.8), ("16 Buzz End", 29.3),
]

_WORKER_ART: RoomArt | None = None


def _init_worker():
    global _WORKER_ART
    _WORKER_ART = RoomArt()


def _render_chunk(args: tuple[int, int, int, str]) -> str:
    idx, f0, f1, out_mp4 = args
    global _WORKER_ART
    if _WORKER_ART is None:
        _WORKER_ART = RoomArt()
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{WIDTH}x{HEIGHT}", "-r", str(FPS), "-i", "pipe:0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
        out_mp4,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0 = time.time()
    for i, fidx in enumerate(range(f0, f1)):
        im = render_frame(fidx / float(FPS), _WORKER_ART)
        proc.stdin.write(im.tobytes())
        if (i + 1) % 150 == 0 or fidx == f1 - 1:
            el = time.time() - t0
            print(f"  [W{idx}] {i+1:3d}/{f1-f0} ({(i+1)/el:.1f} fps, {el:.0f}s)", flush=True)
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError(f"Worker {idx} ffmpeg failed")
    return out_mp4


def make_sheet(tiles: list[tuple[str, float, Image.Image]], out_png: Path) -> None:
    cols, rows = 4, 4
    tw, th = 270, 480
    sheet = Image.new("RGB", (cols * tw, rows * th), (10, 14, 24))
    d = ImageDraw.Draw(sheet)
    fnt = get_font("bold", 20)
    for idx, (lbl, ts, im) in enumerate(tiles[:16]):
        r = im.resize((tw, th), Image.LANCZOS)
        gx, gy = (idx % cols) * tw, (idx // cols) * th
        sheet.paste(r, (gx, gy))
        d.rectangle((gx + 6, gy + 6, gx + 210, gy + 36), fill=(10, 14, 24))
        d.text((gx + 12, gy + 10), f"{lbl} ({ts:.1f}s)", font=fnt, fill=(248, 244, 232))
    sheet.save(out_png)
    print(f"CONTACT SHEET SAVED -> {out_png}")


def run_preview() -> None:
    t0 = time.time()
    KEYFRAME_DIR.mkdir(parents=True, exist_ok=True)
    AUDIT_DIR.mkdir(parents=True, exist_ok=True)
    art = RoomArt()
    tiles = []
    lums = []
    for lbl, ts in PREVIEW_SAMPLES:
        im = render_frame(ts, art)
        arr = np.asarray(im, dtype=np.float32)
        lum = float(np.mean(0.2126 * arr[:, :, 0] + 0.7152 * arr[:, :, 1] + 0.0722 * arr[:, :, 2]))
        lums.append((lbl, ts, round(lum, 1)))
        tiles.append((lbl, ts, im))
    out_sheet = AUDIT_DIR / "preview_16tiles.png"
    make_sheet(tiles, out_sheet)
    print(f"PREVIEW DONE in {time.time()-t0:.1f}s | Mean lum={np.mean([x[2] for x in lums]):.1f}/255")
    for lbl, ts, lm in lums:
        print(f"  {lbl:14s} ({ts:4.1f}s): lum={lm:5.1f}")


def run_final() -> None:
    t0 = time.time()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    AUDIT_DIR.mkdir(parents=True, exist_ok=True)
    THUMB_DIR.mkdir(parents=True, exist_ok=True)

    n_workers = 4
    csz = (TOTAL_FRAMES + n_workers - 1) // n_workers
    jobs = [(k, k * csz, min(TOTAL_FRAMES, (k + 1) * csz), str(OUT_DIR / f"_chunk_{k}.mp4")) for k in range(n_workers)]
    print(f"=== RENDERING 'JUST 5 MINUTES': 1080x1920 @ {FPS}fps ({TOTAL_FRAMES} frames across {n_workers} workers) ===")
    with ProcessPoolExecutor(max_workers=n_workers, initializer=_init_worker) as ex:
        chunk_paths = list(ex.map(_render_chunk, jobs))

    silent_mp4 = OUT_DIR / "just_5_minutes_60fps_silent.mp4"
    final_mp4 = OUT_DIR / "just_5_minutes_60fps.mp4"
    master_wav = OUT_DIR / "just_5_minutes_master.wav"

    concat_txt = OUT_DIR / "_concat.txt"
    concat_txt.write_text("\n".join(f"file '{Path(p).name}'" for p in chunk_paths), encoding="utf-8")
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-c", "copy", "-movflags", "+faststart", str(silent_mp4)
    ], check=True)
    concat_txt.unlink(missing_ok=True)
    for p in chunk_paths:
        Path(p).unlink(missing_ok=True)

    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", str(silent_mp4), "-i", str(master_wav),
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-shortest", "-movflags", "+faststart", str(final_mp4)
    ], check=True)

    # Save 3 crisp caption-free 1080x1920 thumbnail frames for Content Publishing Agent!
    art = RoomArt()
    for name, ts in [
        ("thumb_A_blue_cage_drain.png", 14.2),
        ("thumb_B_golden_sunrise_100pct.png", 26.8),
        ("thumb_C_buzzing_phone_choice.png", 28.1),
    ]:
        render_frame(ts, art, hide_text=True).save(THUMB_DIR / name)

    # Independent Final QA on actual encoded MP4!
    probe = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(final_mp4)], text=True))
    eb = subprocess.run(["ffmpeg", "-i", str(final_mp4), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    bd = subprocess.run(["ffmpeg", "-i", str(final_mp4), "-vf", "blackdetect=d=0.15:pix_th=0.05", "-f", "null", "-"], capture_output=True, text=True)
    fd = subprocess.run(["ffmpeg", "-i", str(final_mp4), "-vf", "freezedetect=n=0.002:d=1.2", "-f", "null", "-"], capture_output=True, text=True)

    tiles = []
    tmp_f = AUDIT_DIR / "_tmp.png"
    for lbl, ts in PREVIEW_SAMPLES:
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.2f}", "-i", str(final_mp4), "-frames:v", "1", str(tmp_f)], check=True)
        tiles.append((lbl, ts, Image.open(tmp_f).convert("RGB")))
    tmp_f.unlink(missing_ok=True)
    final_sheet = AUDIT_DIR / "final_mp4_audit_sheet.png"
    make_sheet(tiles, final_sheet)

    # Also build clean reproducible ZIP bundle!
    bundle_zip = OUT_DIR / "just_5_minutes_bundle.zip"
    with zipfile.ZipFile(bundle_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.write(final_mp4, final_mp4.name)
        for py in sorted(BASE_DIR.glob("*.py")):
            zf.write(py, f"src/{py.name}")
        for th in sorted(THUMB_DIR.glob("*.png")):
            zf.write(th, f"thumbnails/{th.name}")

    qa = {
        "final_mp4": str(final_mp4),
        "bundle_zip": str(bundle_zip),
        "size_mb": round(final_mp4.stat().st_size / (1024 * 1024), 2),
        "render_elapsed_sec": round(time.time() - t0, 1),
        "format_duration": probe.get("format", {}).get("duration"),
        "streams": [
            {k: s.get(k) for k in ("codec_type", "codec_name", "width", "height", "r_frame_rate", "pix_fmt", "color_space", "sample_rate", "duration")}
            for s in probe.get("streams", [])
        ],
        "blackdetect_hits": [ln for ln in bd.stderr.splitlines() if "black_start" in ln],
        "freezedetect_hits": [ln for ln in fd.stderr.splitlines() if "freeze_start" in ln],
        "ebur128_summary": "\n".join(eb.stderr.splitlines()[-12:]),
        "final_audit_sheet": str(final_sheet),
    }
    (AUDIT_DIR / "final_qa_report.json").write_text(json.dumps(qa, indent=2), encoding="utf-8")
    print(f"FINAL 60FPS MASTER READY -> {final_mp4} ({qa['size_mb']} MB, {qa['format_duration']}s, elapsed={qa['render_elapsed_sec']}s)")
    print(f"black_hits={len(qa['blackdetect_hits'])}, freeze_hits={len(qa['freezedetect_hits'])}")
    print(qa["ebur128_summary"])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--final", action="store_true")
    args = ap.parse_args()
    if args.preview:
        run_preview()
    if args.final:
        run_final()


if __name__ == "__main__":
    main()
