"""Automated QA + 16-frame final MP4 audit sheet for What's in the Box."""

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
    mp4 = os.path.join(OUT_DIR, "whats_in_the_box_final.mp4")
    master_wav = os.path.join(OUT_DIR, "sound_master_v2.wav")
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

    print("\n=== 5. AUDIO INTEGRITY ===")
    sr, data = wavfile.read(master_wav)
    corr = float(np.corrcoef(data[:, 0], data[:, 1])[0, 1])
    clips = int(np.sum(np.abs(data) >= 32767))
    print(f"Stereo correlation: {corr:+.3f} | Clipped samples: {clips}")

    print("\n=== 6. 16-FRAME FINAL MP4 AUDIT SHEET ===")
    times = [1.0, 3.2, 7.5, 11.5, 15.5, 20.5, 23.8, 25.8, 28.5, 31.8, 34.2, 37.5, 42.2, 44.5, 48.0, 50.8]
    tw, th = 270, 480
    sheet = Image.new("RGB", (tw * 4, th * 4), (10, 20, 28))
    draw = ImageDraw.Draw(sheet)
    font = get_font(20)
    for i, ts in enumerate(times):
        fp = os.path.join(AUDIT_DIR, f"f_{i:02d}.png")
        run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(ts), "-i", mp4, "-frames:v", "1", fp])
        im = Image.open(fp).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        cx, cy = (i % 4) * tw, (i // 4) * th
        sheet.paste(im, (cx, cy))
        draw.rectangle([cx, cy, cx + 76, cy + 28], fill=(5, 16, 24))
        draw.text((cx + 6, cy + 3), f"{ts:.1f}s", font=font, fill=(242, 248, 246))
    sp = os.path.join(AUDIT_DIR, "final_mp4_audit_sheet.png")
    sheet.save(sp)
    print(f"Saved {sp}")


if __name__ == "__main__":
    main()
