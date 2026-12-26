"""Automated QA + 24-frame final MP4 audit sheet generator for The Mirror Race."""

from __future__ import annotations

import os
import subprocess
import numpy as np
from PIL import Image, ImageDraw
from scipy.io import wavfile

from config import OUT_DIR, AUDIT_DIR, get_font


def run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True)


def main() -> None:
    mp4 = os.path.join(OUT_DIR, "the_mirror_race_final.mp4")
    master_wav = os.path.join(OUT_DIR, "sound_master_v4.wav")
    os.makedirs(AUDIT_DIR, exist_ok=True)

    print("=== 1. FFPROBE ===")
    p = run(["ffprobe", "-v", "error", "-show_entries", "format=duration,size:stream=codec_name,width,height,r_frame_rate,pix_fmt,color_space,color_primaries,color_transfer,color_range", "-of", "default=noprint_wrappers=1", mp4])
    print(p.stdout.strip())

    print("\n=== 2. FULL DECODE ===")
    p = run(["ffmpeg", "-v", "error", "-i", mp4, "-f", "null", "-"])
    print("PASS (0 decode errors)" if p.returncode == 0 and not p.stderr.strip() else p.stderr)

    print("\n=== 3. BLACKDETECT / FREEZEDETECT ===")
    p = run(["ffmpeg", "-i", mp4, "-vf", "blackdetect=d=0.2:pix_th=0.10,freezedetect=n=-60dB:d=3.0", "-an", "-f", "null", "-"])
    hits = [ln for ln in p.stderr.splitlines() if "black_" in ln or "freeze_" in ln]
    print("\n".join(hits) if hits else "PASS (no black frames or long freezes)")

    print("\n=== 4. EBUR128 ===")
    p = run(["ffmpeg", "-i", mp4, "-af", "ebur128=peak=true", "-f", "null", "-"])
    for ln in p.stderr.splitlines()[-12:]:
        if any(k in ln for k in ("I:", "LRA:", "Peak:", "Threshold:")):
            print(" ", ln.strip())

    print("\n=== 5. RMS & DYNAMICS ===")
    sr, data = wavfile.read(master_wav)
    mono = data.astype(np.float64).mean(axis=1) / 32768.0
    corr = float(np.corrcoef(data[:, 0], data[:, 1])[0, 1])
    clips = int(np.sum(np.abs(data) >= 32767))
    print(f"Stereo correlation: {corr:+.3f} | Clipped samples: {clips}")
    sil = mono[int(20.8 * sr):int(24.5 * sr)]
    cli = mono[int(45.5 * sr):int(47.8 * sr)]
    sil_rms = 20.0 * np.log10(np.sqrt(np.mean(sil * sil)) + 1e-12)
    cli_rms = 20.0 * np.log10(np.sqrt(np.mean(cli * cli)) + 1e-12)
    print(f"Silence window (20.8-24.5s) RMS: {sil_rms:6.1f} dBFS")
    print(f"Climax  window (45.5-47.8s) RMS: {cli_rms:6.1f} dBFS (lift: +{cli_rms - sil_rms:.1f} dB)")

    # Loudest 0.5s window check
    win = sr // 2
    best_t, best_rms = 0.0, -999.0
    for s0 in range(0, len(mono) - win, sr // 10):
        rms = 20.0 * np.log10(np.sqrt(np.mean(mono[s0:s0 + win] ** 2)) + 1e-12)
        if rms > best_rms:
            best_rms, best_t = rms, s0 / sr
    print(f"Loudest 0.5s window: {best_t:.1f}-{best_t + 0.5:.1f}s ({best_rms:.1f} dBFS)")

    print("\n=== 6. EXTRACT 24-FRAME FINAL MP4 AUDIT SHEET ===")
    times = [
        0.5, 1.85, 5.5, 8.2, 11.0, 12.8, 16.5, 19.4,
        22.5, 24.8, 27.2, 29.0, 30.5, 34.3, 37.0, 39.3,
        41.7, 44.2, 45.4, 46.3, 47.3, 49.1, 50.5, 54.0,
    ]
    tw, th = 216, 384
    sheet = Image.new("RGB", (tw * 6, th * 4), (24, 24, 24))
    draw = ImageDraw.Draw(sheet)
    font = get_font(18)
    for i, ts in enumerate(times):
        fp = os.path.join(AUDIT_DIR, f"f_{i:02d}.png")
        run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(ts), "-i", mp4, "-frames:v", "1", fp])
        im = Image.open(fp).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        cx, cy = (i % 6) * tw, (i // 6) * th
        sheet.paste(im, (cx, cy))
        draw.rectangle([cx, cy, cx + 68, cy + 24], fill=(17, 17, 17))
        draw.text((cx + 5, cy + 2), f"{ts:.1f}s", font=font, fill=(255, 255, 255))
    sheet_path = os.path.join(AUDIT_DIR, "final_mp4_audit_sheet.png")
    sheet.save(sheet_path)
    print(f"Saved {sheet_path}")


if __name__ == "__main__":
    main()
