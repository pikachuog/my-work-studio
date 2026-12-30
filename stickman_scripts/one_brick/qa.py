"""Final automated QA audit, 16-frame MP4 verification sheet, and ZIP bundler for 'One Brick'."""

from __future__ import annotations

import json
import os
import subprocess
import zipfile

import numpy as np
from PIL import Image, ImageDraw
from scipy.io import wavfile

from config import BASE_DIR, OUT_DIR, AUDIT_DIR, get_font


def run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True)


def main() -> None:
    mp4 = os.path.join(OUT_DIR, "one_brick_60fps.mp4")
    master_wav = os.path.join(OUT_DIR, "one_brick_master.wav")
    timing_path = os.path.join(OUT_DIR, "timing_lock.json")
    os.makedirs(AUDIT_DIR, exist_ok=True)

    print("=== 1. FFPROBE ===")
    p = run([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration,size:stream=codec_name,width,height,r_frame_rate,avg_frame_rate,pix_fmt,color_space,color_primaries,color_transfer,color_range,sample_rate,channels",
        "-of", "default=noprint_wrappers=1", mp4,
    ])
    print(p.stdout.strip())

    print("\n=== 2. FULL DECODE ===")
    p = run(["ffmpeg", "-v", "error", "-i", mp4, "-f", "null", "-"])
    print("PASS (0 decode errors)" if p.returncode == 0 and not p.stderr.strip() else p.stderr)

    print("\n=== 3. BLACKDETECT / FREEZEDETECT ===")
    p = run(["ffmpeg", "-i", mp4, "-vf", "blackdetect=d=0.2:pix_th=0.05,freezedetect=n=-60dB:d=3.0", "-an", "-f", "null", "-"])
    hits = [ln for ln in p.stderr.splitlines() if "black_" in ln or "freeze_" in ln]
    print("\n".join(hits) if hits else "PASS (0 black frames, 0 freezes)")

    print("\n=== 4. EBUR128 ===")
    p = run(["ffmpeg", "-i", mp4, "-af", "ebur128=peak=true", "-f", "null", "-"])
    for ln in p.stderr.splitlines()[-12:]:
        if any(k in ln for k in ("I:", "LRA:", "Peak:", "Threshold:")):
            print(" ", ln.strip())

    print("\n=== 5. AUDIO INTEGRITY ===")
    sr, data = wavfile.read(master_wav)
    corr = float(np.corrcoef(data[:, 0], data[:, 1])[0, 1])
    clips = int(np.sum(np.abs(data) >= 32767))
    print(f"Sample rate: {sr} Hz | Stereo correlation: {corr:+.3f} | Clipped samples: {clips}")

    print("\n=== 6. 16-FRAME FINAL MP4 AUDIT SHEET ===")
    times = [0.2, 1.8, 2.6, 4.2, 6.2, 8.8, 10.6, 12.1, 14.5, 16.2, 19.2, 22.0, 26.5, 29.6, 32.8, 35.8]
    tw, th = 270, 480
    sheet = Image.new("RGB", (tw * 4, th * 4), (8, 12, 24))
    draw = ImageDraw.Draw(sheet)
    font = get_font("bold", 20)
    for i, ts in enumerate(times):
        fp = os.path.join(AUDIT_DIR, f"f_{i:02d}.png")
        run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(ts), "-i", mp4, "-frames:v", "1", fp])
        im = Image.open(fp).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        cx, cy = (i % 4) * tw, (i // 4) * th
        sheet.paste(im, (cx, cy))
        draw.rectangle([cx, cy, cx + 82, cy + 28], fill=(8, 12, 24))
        draw.text((cx + 8, cy + 3), f"{ts:.1f}s", font=font, fill=(248, 244, 234))
    sp = os.path.join(AUDIT_DIR, "final_mp4_audit_sheet.png")
    sheet.save(sp)
    print(f"Saved audit sheet: {sp}")

    with open(timing_path, "r", encoding="utf-8") as f:
        timing = json.load(f)

    readme = os.path.join(BASE_DIR, "README.txt")
    with open(readme, "w", encoding="utf-8") as f:
        f.write(
            "ONE BRICK: Twixmas Stickman Short (36.0s, 1080x1920, 60 FPS, Seamless Loop)\n"
            "===========================================================================\n\n"
            "Deliverables:\n"
            "- out/one_brick_60fps.mp4         (Final 1080x1920, 60 FPS, H.264 bt709 + AAC 192k)\n"
            "- out/one_brick_60fps_silent.mp4  (Silent 60 FPS video master)\n"
            "- out/one_brick_master.wav        (Two-pass linear loudnorm 48 kHz stereo master)\n"
            "- out/timing_lock.json            (Exact VO, SFX, and 3-5 word caption timestamps)\n\n"
            "Title: Why Waiting for January 1 Keeps You Stuck\n"
            "Description: You don't need January 1 to begin again. You need one brick.\n"
            "Hashtags: #NewYear2027 #Stickman #SelfImprovement #Stoicism #Shorts\n"
            "Pinned Comment: What's the one brick you're keeping from 2026?\n\n"
            f"Scene Cues: {json.dumps(timing['cues'], indent=2)}\n"
        )

    zip_path = os.path.join(OUT_DIR, "one_brick_bundle.zip")
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for fn in ("config.py", "easing.py", "character.py", "room_props.py", "scenes.py", "render_video.py", "build_sound.py", "qa.py", "README.txt"):
            p_src = os.path.join(BASE_DIR, fn)
            if os.path.exists(p_src):
                zf.write(p_src, arcname=fn)
        for rel in ("out/timing_lock.json", "out/one_brick_60fps.mp4", "out/one_brick_60fps_silent.mp4", "out/one_brick_master.wav"):
            p_src = os.path.join(BASE_DIR, rel)
            if os.path.exists(p_src):
                zf.write(p_src, arcname=rel)
    print(f"Saved reproducible ZIP bundle: {zip_path} ({os.path.getsize(zip_path):,} bytes)")


if __name__ == "__main__":
    main()
