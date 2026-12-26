"""Automated QA audit for Stairs or Elevator final MP4."""

from __future__ import annotations

import os
import re
import subprocess
import numpy as np
from scipy.io import wavfile

from config import OUT_DIR


def run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True)


def main() -> None:
    final_mp4 = os.path.join(OUT_DIR, "stairs_or_elevator_final.mp4")
    master_wav = os.path.join(OUT_DIR, "sound_master.wav")
    qa_frames_dir = os.path.join(OUT_DIR, "qa_frames")
    os.makedirs(qa_frames_dir, exist_ok=True)

    print("=== 1. FFPROBE ===")
    p = run(["ffprobe", "-v", "error", "-show_entries", "format=duration,size:stream=codec_name,width,height,r_frame_rate,pix_fmt", "-of", "default=noprint_wrappers=1", final_mp4])
    print(p.stdout.strip())

    print("\n=== 2. FULL DECODE CHECK ===")
    p = run(["ffmpeg", "-v", "error", "-i", final_mp4, "-f", "null", "-"])
    print("PASS (0 decode errors)" if p.returncode == 0 and not p.stderr.strip() else f"ISSUES:\n{p.stderr}")

    print("\n=== 3. BLACKDETECT / FREEZEDETECT ===")
    p = run(["ffmpeg", "-i", final_mp4, "-vf", "blackdetect=d=0.2:pix_th=0.10,freezedetect=n=-60dB:d=3.0", "-an", "-f", "null", "-"])
    hits = [ln for ln in p.stderr.splitlines() if "black_" in ln or "freeze_" in ln]
    print("\n".join(hits) if hits else "PASS (no unexpected black frames or long freezes)")

    print("\n=== 4. EBUR128 LOUDNESS ===")
    p = run(["ffmpeg", "-i", final_mp4, "-af", "ebur128=peak=true", "-f", "null", "-"])
    tail = p.stderr.splitlines()[-12:]
    print("\n".join(tail))

    print("\n=== 5. PER-SEGMENT RMS CURVE (dBFS) ===")
    sr, data = wavfile.read(master_wav)
    mono = data.astype(np.float64).mean(axis=1) / 32768.0
    corr = float(np.corrcoef(data[:, 0], data[:, 1])[0, 1])
    clips = int(np.sum(np.abs(data) >= 32767))
    print(f"Stereo correlation: {corr:+.3f} | Clipped samples: {clips}")

    seg_rms = []
    for s in range(0, 55, 5):
        chunk = mono[s * sr:(s + 5) * sr]
        rms = 20.0 * np.log10(np.sqrt(np.mean(chunk * chunk)) + 1e-12)
        pk = 20.0 * np.log10(np.max(np.abs(chunk)) + 1e-12)
        print(f"  {s:2d}-{s+5:2d}s: RMS {rms:6.1f} dBFS | Peak {pk:6.1f} dBFS")
        seg_rms.append((s, rms))

    # Specific check: silence 32-38s vs climax 46.5-48.3s
    sil = mono[int(32.2 * sr):int(35.8 * sr)]
    cli = mono[int(46.5 * sr):int(48.3 * sr)]
    sil_rms = 20.0 * np.log10(np.sqrt(np.mean(sil * sil)) + 1e-12)
    cli_rms = 20.0 * np.log10(np.sqrt(np.mean(cli * cli)) + 1e-12)
    print(f"\nSilence window (32.2-35.8s) RMS: {sil_rms:6.1f} dBFS")
    print(f"Climax  window (46.5-48.3s) RMS: {cli_rms:6.1f} dBFS (lift: +{cli_rms - sil_rms:.1f} dB)")

    print("\n=== 6. EXTRACT FINAL MP4 VERIFICATION FRAMES ===")
    for ts in (1.5, 11.5, 25.7, 36.0, 46.5, 53.8):
        out_png = os.path.join(qa_frames_dir, f"mp4_{ts:.1f}s.png")
        run(["ffmpeg", "-y", "-ss", str(ts), "-i", final_mp4, "-frames:v", "1", out_png])
        print(f"  Extracted {out_png}")


if __name__ == "__main__":
    main()
