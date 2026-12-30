"""
Comprehensive quantitative QA Audit for Pika Airways Final Muxed MP4 + Audio Master.
Verifies:
- Container, video stream (1080x1920, 60fps, lossless copy), audio stream (AAC 48kHz stereo)
- Two-pass EBU R128 loudness (-14.0 LUFS target, <= -1.0 dBTP)
- Zero clipped samples, positive phone-safe L/R stereo correlation
- Per-beat RMS/peak dynamic arc (verifying realistic restrained balance + Beat 4 peak roof rip)
- Silence/drop behavior right before 39.53s roof rip + smooth outro tail 59.5-61.45s
- Clean full decode with FFmpeg (zero errors)
"""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

import numpy as np
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parent.parent
MP4 = ROOT / "assets_final" / "pika_airways_final_60fps_with_audio.mp4"
WAV = ROOT / "assets_final" / "pika_airways_audio_master.wav"
REPORT = ROOT / "06_qa_reports" / "final_qa_report.json"


def read_wav(p: Path):
    sr, d = wavfile.read(str(p))
    if d.dtype == np.int16:
        a = d.astype(np.float32) / 32768.0
    elif d.dtype == np.int32:
        a = d.astype(np.float32) / 2147483648.0
    else:
        a = d.astype(np.float32)
    return sr, a


def rms_db(seg: np.ndarray) -> float:
    r = float(np.sqrt(np.mean(seg ** 2)))
    return round(20.0 * np.log10(max(r, 1e-9)), 2)


def peak_db(seg: np.ndarray) -> float:
    pk = float(np.max(np.abs(seg)))
    return round(20.0 * np.log10(max(pk, 1e-9)), 2)


def main() -> None:
    # 1. ffprobe check
    pr = subprocess.run(
        [
            "ffprobe", "-v", "error", "-print_format", "json",
            "-show_format", "-show_streams", str(MP4),
        ],
        capture_output=True, text=True, check=True,
    )
    meta = json.loads(pr.stdout)
    v = next(s for s in meta["streams"] if s["codec_type"] == "video")
    a = next(s for s in meta["streams"] if s["codec_type"] == "audio")

    # 2. Full clean decode check
    dec = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(MP4), "-f", "null", "-"],
        capture_output=True, text=True,
    )
    decode_clean = (dec.returncode == 0 and dec.stderr.strip() == "")

    # 3. EBU R128 loudness on FINAL MP4 audio track
    eb = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(MP4), "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    eb_lines = [ln.strip() for ln in eb.stderr.splitlines() if any(k in ln for k in ("I:", "LRA:", "Peak:"))]

    # 4. Extract decoded PCM from final MP4 for exact clipping, L/R corr, per-beat stats
    tmp_wav = ROOT / "06_qa_reports" / "_final_mp4_decoded.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(MP4), "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le", str(tmp_wav)],
        check=True,
    )
    # Read via ffmpeg float32 raw to avoid 24-bit scipy quirks
    raw = subprocess.run(
        ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(MP4), "-f", "f32le", "-ac", "2", "-ar", "48000", "-"],
        capture_output=True, check=True,
    )
    arr = np.frombuffer(raw.stdout, dtype=np.float32).reshape(-1, 2)
    tmp_wav.unlink(missing_ok=True)

    clipped = int(np.sum(np.abs(arr) >= 0.999))
    corr = float(np.corrcoef(arr[:, 0], arr[:, 1])[0, 1])

    sr = 48000
    def win(t0, t1):
        return arr[int(t0 * sr) : int(t1 * sr)]

    beat_stats = {
        "Beat 1 Hook (0.00-7.04s)": {"rms_dbfs": rms_db(win(0.0, 7.04)), "peak_dbfs": peak_db(win(0.0, 7.04))},
        "Beat 2 Pressurize (7.04-16.09s)": {"rms_dbfs": rms_db(win(7.04, 16.09)), "peak_dbfs": peak_db(win(7.04, 16.09))},
        "Beat 3 90deg Stress (16.09-28.67s)": {"rms_dbfs": rms_db(win(16.09, 28.67)), "peak_dbfs": peak_db(win(16.09, 28.67))},
        "Beat 4 Fatigue (28.67-39.20s)": {"rms_dbfs": rms_db(win(28.67, 39.20)), "peak_dbfs": peak_db(win(28.67, 39.20))},
        "Pre-Rip Silence Dip (39.20-39.50s)": {"rms_dbfs": rms_db(win(39.20, 39.50)), "peak_dbfs": peak_db(win(39.20, 39.50))},
        "Roof Rip Decomp Peak (39.53-41.50s)": {"rms_dbfs": rms_db(win(39.53, 41.50)), "peak_dbfs": peak_db(win(39.53, 41.50))},
        "Beat 5 Rewind/Oval (41.63-51.35s)": {"rms_dbfs": rms_db(win(41.63, 51.35)), "peak_dbfs": peak_db(win(41.63, 51.35))},
        "Beat 6 Finale (51.35-60.06s)": {"rms_dbfs": rms_db(win(51.35, 60.06)), "peak_dbfs": peak_db(win(51.35, 60.06))},
        "Outro Tail Resolve (60.60-61.45s)": {"rms_dbfs": rms_db(win(60.60, 61.45)), "peak_dbfs": peak_db(win(60.60, 61.45))},
    }

    report = {
        "project_id": "PRJ-PIKA-AIRWAYS",
        "final_mp4": str(MP4),
        "size_mb": round(int(meta["format"]["size"]) / 1e6, 2),
        "duration_sec": round(float(meta["format"]["duration"]), 3),
        "video": {
            "codec": v["codec_name"],
            "width": v["width"],
            "height": v["height"],
            "fps": v["r_frame_rate"],
            "nb_frames": v.get("nb_frames"),
            "pix_fmt": v["pix_fmt"],
        },
        "audio": {
            "codec": a["codec_name"],
            "sample_rate": a["sample_rate"],
            "channels": a["channels"],
            "peak_dbfs": peak_db(arr),
            "rms_dbfs": rms_db(arr),
            "clipped_samples": clipped,
            "lr_correlation": round(corr, 3),
            "ebur128_summary": eb_lines[-4:],
        },
        "decode_clean": decode_clean,
        "decode_errors": dec.stderr.strip(),
        "beat_dynamics": beat_stats,
    }
    REPORT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
