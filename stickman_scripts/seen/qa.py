"""Final automated QA audit, 16-frame MP4 contact sheet, and ZIP deliverable packager for 'Seen'."""

from __future__ import annotations

import json
import os
import subprocess
import zipfile

import numpy as np
from PIL import Image, ImageDraw
from scipy.io import wavfile

from config import BASE_DIR, OUT_DIR, AUDIT_DIR, get_sans_font


def run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True)


def main() -> None:
    mp4 = os.path.join(OUT_DIR, "seen_60fps.mp4")
    silent_mp4 = os.path.join(OUT_DIR, "seen_60fps_silent.mp4")
    master_wav = os.path.join(OUT_DIR, "seen_master.wav")
    timing_path = os.path.join(OUT_DIR, "timing_lock.json")
    os.makedirs(AUDIT_DIR, exist_ok=True)

    print("=== 1. FFPROBE ===")
    p = run([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration,size:stream=codec_name,width,height,r_frame_rate,avg_frame_rate,pix_fmt,color_space,color_primaries,color_transfer,color_range,sample_rate,channels",
        "-of", "default=noprint_wrappers=1",
        mp4,
    ])
    print(p.stdout.strip())

    print("\n=== 2. FULL DECODE CHECK ===")
    p = run(["ffmpeg", "-v", "error", "-i", mp4, "-f", "null", "-"])
    print("PASS (0 decode errors)" if p.returncode == 0 and not p.stderr.strip() else p.stderr)

    print("\n=== 3. BLACKDETECT / FREEZEDETECT ===")
    p = run(["ffmpeg", "-i", mp4, "-vf", "blackdetect=d=0.2:pix_th=0.05,freezedetect=n=-60dB:d=3.0", "-an", "-f", "null", "-"])
    hits = [ln for ln in p.stderr.splitlines() if "black_" in ln or "freeze_" in ln]
    print("\n".join(hits) if hits else "PASS (no black frames or freezes)")

    print("\n=== 4. EBUR128 LOUDNESS ===")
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
    times = [0.6, 1.4, 2.5, 3.6, 4.5, 5.8, 6.9, 8.8, 10.2, 12.1, 13.4, 14.1, 14.8, 16.0, 17.8, 19.3]
    tw, th = 270, 480
    sheet = Image.new("RGB", (tw * 4, th * 4), (4, 8, 20))
    draw = ImageDraw.Draw(sheet)
    font = get_sans_font(20)
    for i, ts in enumerate(times):
        fp = os.path.join(AUDIT_DIR, f"f_{i:02d}.png")
        run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(ts), "-i", mp4, "-frames:v", "1", fp])
        im = Image.open(fp).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        cx, cy = (i % 4) * tw, (i // 4) * th
        sheet.paste(im, (cx, cy))
        draw.rectangle([cx, cy, cx + 80, cy + 28], fill=(3, 7, 19))
        draw.text((cx + 8, cy + 3), f"{ts:.1f}s", font=font, fill=(248, 244, 234))
    sp = os.path.join(AUDIT_DIR, "final_mp4_audit_sheet.png")
    sheet.save(sp)
    print(f"Saved audit sheet: {sp}")

    # Write clean README.txt + package reproducible ZIP bundle
    with open(timing_path, "r", encoding="utf-8") as f:
        timing = json.load(f)

    readme_path = os.path.join(BASE_DIR, "README.txt")
    readme_txt = f"""SEEN — 20-Second Glowing-Thread Stickman Short (9:16, 60 FPS)
============================================================

Deliverables:
- out/seen_60fps.mp4         (Final 1080x1920, 60 FPS, H.264 bt709 + mastered AAC 192k)
- out/seen_60fps_silent.mp4  (Silent 60 FPS video master)
- out/seen_master.wav        (Two-pass linear loudnorm stereo master, 48 kHz)
- out/timing_lock.json       (Exact VO & cue timestamps)

Scene & VO Timing Lock:
- Scene 1 (0.0 - 5.0s, Slow push-in):
    "Mum called."               {timing['vo']['s1_a']['start']:.3f}s - {timing['vo']['s1_a']['end']:.3f}s
    Pause:                      {timing['pauses']['s1_pause']:.3f}s
    "He was busy."              {timing['vo']['s1_b']['start']:.3f}s - {timing['vo']['s1_b']['end']:.3f}s
    Sharp swipe dismiss:        {timing['cues']['swipe']:.3f}s
- Scene 2 (5.0 - 13.0s, Slow pull-back):
    "He was doing it all..."    {timing['vo']['s2_a']['start']:.3f}s - {timing['vo']['s2_a']['end']:.3f}s
    Pause:                      {timing['pauses']['s2_pause']:.3f}s
    "...for her."               {timing['vo']['s2_b']['start']:.3f}s - {timing['vo']['s2_b']['end']:.3f}s
    Fading phone rings:         Ring 2 ({timing['cues']['ring2_start']:.2f}-{timing['cues']['ring2_end']:.2f}s), Ring 3 ({timing['cues']['ring3_start']:.2f}-{timing['cues']['ring3_end']:.2f}s)
- Scene 3 (13.0 - 20.0s, Still camera):
    Running footsteps stop:     {timing['cues']['footsteps_stop']:.3f}s
    Shoulders drop onset:       {timing['cues']['shoulders_drop']:.3f}s
    "She never wanted the house." {timing['vo']['s3_a']['start']:.3f}s - {timing['vo']['s3_a']['end']:.3f}s
    Pause:                      {timing['pauses']['s3_pause']:.3f}s
    Soft high chime / gold wave:{timing['cues']['chime']:.3f}s
    "She wanted the call."      {timing['vo']['s3_b']['start']:.3f}s - {timing['vo']['s3_b']['end']:.3f}s

Reproduce:
  python build_sound.py
  python render_video.py --full
  python qa.py
"""
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(readme_txt)

    zip_path = os.path.join(OUT_DIR, "seen_bundle.zip")
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for fn in ("config.py", "easing.py", "thread_renderer.py", "character.py", "scenes.py", "render_video.py", "build_sound.py", "qa.py", "README.txt"):
            full = os.path.join(BASE_DIR, fn)
            if os.path.exists(full):
                zf.write(full, arcname=fn)
        for rel in ("out/timing_lock.json", "out/seen_60fps.mp4", "out/seen_60fps_silent.mp4", "out/seen_master.wav"):
            full = os.path.join(BASE_DIR, rel)
            if os.path.exists(full):
                zf.write(full, arcname=rel)
    print(f"\nSaved reproducible ZIP bundle: {zip_path} ({os.path.getsize(zip_path):,} bytes)")


if __name__ == "__main__":
    main()
