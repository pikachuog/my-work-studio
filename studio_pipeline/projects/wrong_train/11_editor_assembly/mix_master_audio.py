"""
WRONG TRAIN (PRJ-WRONG-TRAIN) — Master Audio Mixer & Two-Pass Loudnorm Mastering
Balances:
- Layer 1: Ambient beds (AMB-01..AMB-05) with smooth crossfades & strict silence muting
- Layer 2: Hyper-synced Foley & UI hits (SFX-01..SFX-39), leading-silence trimmed + peak normalized
- Layer 3: Bespoke F-Major felt piano + cello + high harmonic score (wrong_train_score_master.wav)
- Enforces TRUE DEAD SILENCE during:
    SIL-01: 00:39.1 – 00:40.6 (1.5s HER unsent draft hold)
    SIL-02: 00:42.8 – 00:43.4 (0.6s pre-tear stillness before RRRIIIP)
- Masters via two-pass FFmpeg loudnorm (-14.0 LUFS, <= -1.0 dBTP, 48 kHz stereo WAV).
"""

from __future__ import annotations

import json
import math
import subprocess
from pathlib import Path
from typing import Tuple

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SFX_DIR = PROJECT_ROOT / "05_sound_effects" / "audio_sfx"
MUS_PATH = PROJECT_ROOT / "08_music" / "audio_music" / "wrong_train_score_master.wav"
OUT_DIR = PROJECT_ROOT / "11_editor_assembly"
SR = 48000
TOTAL_SEC = 52.0
TOTAL_N = int(TOTAL_SEC * SR)


def read_wav_stereo(path: Path) -> np.ndarray:
    sr, data = wavfile.read(str(path))
    if data.dtype == np.int16:
        arr = data.astype(np.float32) / 32768.0
    elif data.dtype == np.int32:
        arr = data.astype(np.float32) / 2147483648.0
    elif data.dtype == np.uint8:
        arr = (data.astype(np.float32) - 128.0) / 128.0
    else:
        arr = data.astype(np.float32)
    if arr.ndim == 1:
        arr = np.stack([arr, arr], axis=1)
    elif arr.shape[1] > 2:
        arr = arr[:, :2]
    if sr != SR:
        # Simple linear resample fallback (all generated WAVs are already 48 kHz)
        new_n = int(len(arr) * SR / sr)
        xs = np.linspace(0, len(arr) - 1, new_n)
        arr = np.stack([np.interp(xs, np.arange(len(arr)), arr[:, ch]) for ch in range(2)], axis=1)
    return arr


def trim_leading_silence(arr: np.ndarray, thresh_db: float = -42.0) -> np.ndarray:
    peak = float(np.max(np.abs(arr)))
    if peak < 1e-6:
        return arr
    thr = peak * (10.0 ** (thresh_db / 20.0))
    mag = np.max(np.abs(arr), axis=1)
    idx = np.where(mag > thr)[0]
    if len(idx) == 0:
        return arr
    start = max(0, int(idx[0]) - int(0.004 * SR))
    return arr[start:]


def normalize_peak(arr: np.ndarray, target_peak: float = 0.85) -> np.ndarray:
    peak = float(np.max(np.abs(arr)))
    if peak < 1e-6:
        return arr
    return arr * (target_peak / peak)


def fade_edges(arr: np.ndarray, fade_in_ms: float = 12.0, fade_out_ms: float = 65.0) -> np.ndarray:
    out = arr.copy()
    fi = min(len(out), int(fade_in_ms / 1000.0 * SR))
    fo = min(len(out), int(fade_out_ms / 1000.0 * SR))
    if fi > 0:
        out[:fi] *= np.linspace(0.0, 1.0, fi)[:, None]
    if fo > 0:
        out[-fo:] *= np.linspace(1.0, 0.0, fo)[:, None]
    return out


def parse_ts(ts: str) -> float:
    mm, ss = ts.split(":")
    return int(mm) * 60.0 + float(ss)


def place_looped(buf: np.ndarray, seg: np.ndarray, t0: float, t1: float, gain: float, fi_ms: float = 280.0, fo_ms: float = 320.0) -> None:
    s0, s1 = int(t0 * SR), min(len(buf), int(t1 * SR))
    need = s1 - s0
    if need <= 0 or len(seg) < 100:
        return
    reps = int(math.ceil(need / len(seg)))
    tiled = np.tile(seg, (reps, 1))[:need].copy()
    tiled = fade_edges(tiled, fi_ms, fo_ms)
    buf[s0:s1] += tiled * gain


def place_oneshot(buf: np.ndarray, seg: np.ndarray, start_s: float, max_dur_s: float, gain: float, pan: str = "mono_center") -> None:
    seg = trim_leading_silence(seg)
    seg = normalize_peak(seg, 0.88)
    max_n = int(max_dur_s * SR)
    if len(seg) > max_n:
        seg = seg[:max_n]
    seg = fade_edges(seg, 6.0, min(90.0, len(seg) / SR * 1000.0 * 0.25))
    if pan == "mono_center":
        mono = np.mean(seg, axis=1)
        seg = np.stack([mono, mono], axis=1)
    s0 = int(start_s * SR)
    if s0 >= len(buf):
        return
    end = min(len(buf), s0 + len(seg))
    buf[s0:end] += seg[: end - s0] * gain


def mute_hard(buf: np.ndarray, t0: float, t1: float, fade_ms: float = 40.0) -> None:
    s0, s1 = int(t0 * SR), int(t1 * SR)
    f = int(fade_ms / 1000.0 * SR)
    if s0 - f >= 0:
        buf[s0 - f : s0] *= np.linspace(1.0, 0.0, f)[:, None]
    buf[s0:s1] = 0.0
    if s1 + f <= len(buf):
        buf[s1 : s1 + f] *= np.linspace(0.0, 1.0, f)[:, None]


def build_master_audio() -> Tuple[Path, Path]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    sheet = json.loads((PROJECT_ROOT / "05_sound_effects" / "sfx_cue_sheet.json").read_text(encoding="utf-8"))

    amb_bus = np.zeros((TOTAL_N, 2), dtype=np.float32)
    sfx_bus = np.zeros((TOTAL_N, 2), dtype=np.float32)

    # Layer 1 — Ambient Beds (mapped cleanly across exact environment ranges)
    amb_ranges = {
        "AMB-01": [(2.8, 8.2, 0.14)],
        "AMB-02": [(8.2, 21.6, 0.13)],
        "AMB-03": [(21.6, 35.0, 0.16)],
        "AMB-04": [(0.0, 2.8, 0.14), (35.0, 44.8, 0.11)],
        "AMB-05": [(44.8, 52.0, 0.16)],
    }
    for aid, spans in amb_ranges.items():
        wp = SFX_DIR / f"{aid}.wav"
        if wp.exists():
            seg = normalize_peak(read_wav_stereo(wp), 0.72)
            # Gentle low-pass on cabin/night beds so Foley stays super crisp
            sos = butter(2, 4200, btype="low", fs=SR, output="sos")
            seg = sosfilt(sos, seg, axis=0).astype(np.float32)
            for t0, t1, g in spans:
                place_looped(amb_bus, seg, t0, t1, g)
        else:
            print(f"  [WARN] Missing ambient {wp.name}")

    # Layer 2 — Timestamped Foley / UI / SFX hits
    intensity_gain = {
        "subtle": 0.24,
        "medium": 0.44,
        "high": 0.72,
    }
    # Bespoke surgical gain polish for signature beats
    custom_gain = {
        "SFX-01": 0.56,  # Opening split-flap CLACK-CLACK
        "SFX-02": 0.50,  # Deep heartbeat
        "SFX-03": 0.46,  # Paper rewind zzip
        "SFX-04": 0.42,  # Station chime DING-DONG
        "SFX-20": 0.68,  # EXPRESS split-flap CLACK-FLIP
        "SFX-28": 0.74,  # Heavy door slam THUD
        "SFX-36": 0.88,  # CLIMAX SIGNATURE RRRIIIP paper tear!!
        "SFX-39": 0.34,  # Distant warm train horn echo
    }
    placed_sfx = 0
    for c in sheet["cues"]:
        if c["category"] == "ambient_bed":
            continue
        aid = c["asset_id"]
        wp = SFX_DIR / f"{aid}.wav"
        if not wp.exists():
            print(f"  [WARN] Missing SFX {wp.name}")
            continue
        t_s = parse_ts(c["timestamp_start"])
        dur_s = c["duration_ms"] / 1000.0 + 0.18
        gain = custom_gain.get(aid, intensity_gain.get(c["intensity"], 0.32))
        place_oneshot(sfx_bus, read_wav_stereo(wp), t_s, dur_s, gain, c.get("stereo_placement", "mono_center"))
        placed_sfx += 1
    print(f"Placed {placed_sfx} timestamped Foley/SFX cues.")

    # Layer 3 — Bespoke Score
    mus_bus = read_wav_stereo(MUS_PATH)
    if len(mus_bus) < TOTAL_N:
        pad = np.zeros((TOTAL_N, 2), dtype=np.float32)
        pad[: len(mus_bus)] = mus_bus
        mus_bus = pad
    else:
        mus_bus = mus_bus[:TOTAL_N]

    # Combine 3 layers with cinematic balance
    mix = amb_bus * 0.72 + sfx_bus * 0.85 + mus_bus * 0.68

    # HARD DEAD SILENCE WINDOWS (mute ALL layers completely -> genuine silence!)
    mute_hard(mix, 39.1, 40.6, fade_ms=35.0)  # SIL-01 (1.5s unsent draft hold)
    mute_hard(mix, 42.8, 43.38, fade_ms=30.0) # SIL-02 (0.58s pre-tear stillness right before RRRIIIP @ 43.4!)

    # Final safety smooth fade-out at tail 51.4 -> 52.0
    fo = int(0.6 * SR)
    mix[-fo:] *= np.linspace(1.0, 0.0, fo)[:, None]

    # Prevent pre-loudnorm clipping
    peak = float(np.max(np.abs(mix)))
    if peak > 0.92:
        mix *= 0.92 / peak

    pre_wav = OUT_DIR / "wrong_train_mix_pre.wav"
    master_wav = OUT_DIR / "wrong_train_audio_master.wav"
    wavfile.write(str(pre_wav), SR, (mix * 2147483647.0).astype(np.int32))
    print(f"Pre-master mix written: {pre_wav} (peak={float(np.max(np.abs(mix))):.3f})")

    # Two-pass linear loudnorm to -14.0 LUFS / <= -1.0 dBTP (note: wide dynamic range short w/ silence!)
    p1 = subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-i", str(pre_wav),
            "-af", "loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json",
            "-f", "null", "-",
        ],
        capture_output=True, text=True, check=True,
    )
    txt = p1.stderr
    jstart = txt.rfind("{")
    jend = txt.rfind("}") + 1
    stats = json.loads(txt[jstart:jend])
    print("Pass-1 Loudnorm:", stats)

    # Apply measured linear gain / limiter safely without crushing true silence floor
    p2_filter = (
        f"loudnorm=I=-14:TP=-1.0:LRA=11:linear=true:"
        f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
        f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']}"
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(pre_wav),
            "-af", p2_filter,
            "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s24le",
            str(master_wav),
        ],
        check=True,
    )
    print(f"Master WAV written: {master_wav}")
    return pre_wav, master_wav


if __name__ == "__main__":
    build_master_audio()
