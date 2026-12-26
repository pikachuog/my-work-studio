"""Comprehensive quantitative & visual QA audit for '1% BETTER vs 1% WORSE'."""

import json
import math
import os
import re
import subprocess
import wave

import numpy as np

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(BASE_DIR, "out")
FINAL_MP4 = os.path.join(OUT_DIR, "one_percent_final.mp4")
QA_DIR = os.path.join(OUT_DIR, "qa_frames")
os.makedirs(QA_DIR, exist_ok=True)


def run_cmd(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def main():
    assert os.path.exists(FINAL_MP4), f"Missing {FINAL_MP4}"
    print("=" * 64)
    print("QA AUDIT:", FINAL_MP4)
    print("=" * 64)

    # 1. ffprobe stream & metadata check
    pr = run_cmd([
        "ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", FINAL_MP4
    ])
    meta = json.loads(pr.stdout)
    v = next(s for s in meta["streams"] if s["codec_type"] == "video")
    a = next(s for s in meta["streams"] if s["codec_type"] == "audio")
    print(f"[VIDEO] {v['width']}x{v['height']} | {v['r_frame_rate']} fps | {v['codec_name']} ({v.get('codec_tag_string')}) | {v['pix_fmt']} | cs={v.get('color_space')} prim={v.get('color_primaries')} trc={v.get('color_transfer')} range={v.get('color_range')} | dur={float(v['duration']):.3f}s")
    print(f"[AUDIO] {a['codec_name']} | {a['sample_rate']} Hz | {a['channels']} ch | dur={float(a['duration']):.3f}s")
    print(f"[FILE]  {os.path.getsize(FINAL_MP4)/1048576:.2f} MB")

    # 2. Full decode integrity
    dec = run_cmd(["ffmpeg", "-v", "error", "-i", FINAL_MP4, "-f", "null", "-"])
    print(f"[DECODE] exit={dec.returncode} errors={len(dec.stderr.strip())}")
    if dec.stderr.strip():
        print(dec.stderr[:500])

    # 3. blackdetect & freezedetect
    bf = run_cmd([
        "ffmpeg", "-hide_banner", "-i", FINAL_MP4,
        "-vf", "blackdetect=d=0.4:pix_th=0.05,freezedetect=n=0.002:d=1.2",
        "-an", "-f", "null", "-",
    ])
    blacks = re.findall(r"black_start:[0-9.]+ black_end:[0-9.]+", bf.stderr)
    freezes = re.findall(r"freeze_start: [0-9.]+", bf.stderr)
    print(f"[BLACKDETECT]  hits={len(blacks)} {blacks[:5]}")
    print(f"[FREEZEDETECT] hits={len(freezes)} {freezes[:5]}")

    # 4. ebur128 integrated loudness & LRA
    eb = run_cmd([
        "ffmpeg", "-hide_banner", "-i", FINAL_MP4, "-af", "ebur128=peak=true", "-f", "null", "-"
    ])
    summ = eb.stderr.split("Summary:")[-1] if "Summary:" in eb.stderr else eb.stderr[-600:]
    for ln in summ.splitlines():
        if any(k in ln for k in ("I:", "LRA:", "Peak:")):
            print("[EBUR128]", ln.strip())

    # 5. Per-2s RMS & peak curve + stereo correlation + clipping check
    wav_path = os.path.join(OUT_DIR, "sound_master.wav")
    with wave.open(wav_path, "rb") as wf:
        sr = wf.getframerate()
        raw = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    st = raw.reshape(-1, 2)
    clipped = int(np.sum(np.abs(st) >= 0.999))
    corr = float(np.corrcoef(st[:, 0], st[:, 1])[0, 1])
    print(f"[STEREO] L/R correlation = {corr:+.3f} (target +0.35..+0.85) | clipped samples = {clipped}")

    print("\n--- 2s RMS / Peak Progression (check DROP 24-32s is loudest, 20-22s is silence!) ---")
    peak_win = (-999.0, 0)
    for s in range(0, 40, 2):
        seg = st[s * sr:(s + 2) * sr]
        rms = float(np.sqrt(np.mean(seg ** 2) + 1e-12))
        pk = float(np.max(np.abs(seg)) + 1e-12)
        rms_db = 20.0 * math.log10(rms)
        pk_db = 20.0 * math.log10(pk)
        tag = ""
        if s == 20:
            tag = "  <-- SILENCE DROPOUT"
        elif 24 <= s < 32:
            tag = "  <-- THE DROP"
        elif s == 38:
            tag = "  <-- OUTRO/LOOP HIT"
        if rms_db > peak_win[0]:
            peak_win = (rms_db, s)
        print(f"  {s:2d}-{s+2:2d}s | RMS {rms_db:+6.2f} dBFS | Peak {pk_db:+6.2f} dBFS{tag}")
    print(f"LOUDEST 2s WINDOW: {peak_win[1]}-{peak_win[1]+2}s ({peak_win[0]:+.2f} dBFS RMS)")

    # 6. Extract spot-check frames from final MP4
    for ts in (0.1, 3.2, 13.3, 21.0, 22.65, 24.5, 28.6, 34.2, 38.0, 39.8):
        out_png = os.path.join(QA_DIR, f"mp4_{ts:05.2f}s.png")
        run_cmd(["ffmpeg", "-y", "-v", "error", "-ss", str(ts), "-i", FINAL_MP4, "-frames:v", "1", out_png])
    print(f"Extracted 10 verification PNGs -> {QA_DIR}")


if __name__ == "__main__":
    main()
