"""Fully offline procedural sound design + two-pass linear loudnorm mastering for Stairs or Elevator.

Synthesizes all SFX & music in NumPy/SciPy at 48 kHz stereo using cue timestamps imported directly
from scene_plan.py so audio and picture can never drift.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
from typing import Tuple

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

from config import DURATION, OUT_DIR
from scene_plan import B_STEP_TIMES, CUES, WALL_GRIP_TIMES

SR = 48000
N_SAMPLES = int(round(DURATION * SR))


def _bandpass(sig: np.ndarray, lo: float, hi: float, order: int = 2) -> np.ndarray:
    nyq = SR * 0.5
    sos = butter(order, [max(10.0, lo) / nyq, min(nyq - 10.0, hi) / nyq], btype="band", output="sos")
    return sosfilt(sos, sig)


def _lowpass(sig: np.ndarray, cutoff: float, order: int = 2) -> np.ndarray:
    nyq = SR * 0.5
    sos = butter(order, min(nyq - 10.0, max(10.0, cutoff)) / nyq, btype="low", output="sos")
    return sosfilt(sos, sig)


def _highpass(sig: np.ndarray, cutoff: float, order: int = 2) -> np.ndarray:
    nyq = SR * 0.5
    sos = butter(order, max(10.0, min(nyq - 10.0, cutoff)) / nyq, btype="high", output="sos")
    return sosfilt(sos, sig)


def _pink_noise(n: int, rng: np.random.Generator) -> np.ndarray:
    # Fast spectral pink noise (1/sqrt(f))
    white = rng.standard_normal(n)
    spec = np.fft.rfft(white)
    freqs = np.fft.rfftfreq(n, 1.0 / SR)
    scale = 1.0 / np.maximum(1.0, np.sqrt(freqs))
    pink = np.fft.irfft(spec * scale, n=n)
    peak = np.max(np.abs(pink)) + 1e-9
    return pink / peak


def _add_stereo(mix: np.ndarray, sig: np.ndarray, start_s: float, gain: float = 1.0, pan: float = 0.0) -> None:
    """Add mono or stereo signal into mix with constant-power pan (-1 left .. +1 right)."""
    idx = int(round(start_s * SR))
    if idx >= N_SAMPLES:
        return
    if sig.ndim == 1:
        n = min(len(sig), N_SAMPLES - idx)
        if n <= 0:
            return
        p = np.clip(pan, -1.0, 1.0)
        angle = (p + 1.0) * 0.25 * np.pi
        gl = np.cos(angle) * gain
        gr = np.sin(angle) * gain
        mix[idx:idx + n, 0] += sig[:n] * gl
        mix[idx:idx + n, 1] += sig[:n] * gr
    else:
        n = min(sig.shape[0], N_SAMPLES - idx)
        if n <= 0:
            return
        mix[idx:idx + n] += sig[:n] * gain


def _simple_reverb(sig: np.ndarray, decay: float = 0.42) -> np.ndarray:
    out = sig.copy()
    for d_ms, g in ((37, 0.36), (61, 0.26), (97, 0.18), (149, 0.11)):
        d = int(SR * d_ms / 1000.0)
        if d < len(out):
            out[d:] += sig[:-d] * g * decay
    return out


def _synth_ding(f1: float = 1318.5, f2: float = 1975.5, dur: float = 1.4) -> np.ndarray:
    t = np.arange(int(dur * SR)) / SR
    env = (1.0 - np.exp(-t * 280.0)) * np.exp(-t * 3.2)
    sig = (0.72 * np.sin(2 * np.pi * f1 * t) + 0.34 * np.sin(2 * np.pi * f2 * t)) * env
    return _simple_reverb(sig, 0.55)


def _synth_footstep(rng: np.random.Generator, heavy: bool = False) -> np.ndarray:
    dur = 0.11 if heavy else 0.065
    n = int(dur * SR)
    t = np.arange(n) / SR
    pitch_jit = rng.uniform(0.92, 1.08)
    gain_jit = rng.uniform(0.92, 1.08)
    f0 = (68.0 if heavy else 95.0) * pitch_jit
    thump = np.sin(2 * np.pi * f0 * t * np.exp(-t * 8.0)) * np.exp(-t * (28.0 if heavy else 42.0))
    noise = _lowpass(rng.standard_normal(n), 750.0 if heavy else 1100.0) * np.exp(-t * 55.0) * 0.45
    return (thump * (0.95 if heavy else 0.6) + noise) * gain_jit


def _synth_drum_kick() -> np.ndarray:
    dur = 0.21
    t = np.arange(int(dur * SR)) / SR
    freq = 44.0 + (112.0 - 44.0) * np.exp(-t * 28.0)
    phase = 2 * np.pi * np.cumsum(freq) / SR
    env = (1.0 - np.exp(-t * 450.0)) * np.exp(-t * 14.5)
    return np.sin(phase) * env


def _synth_doors_whoosh(rng: np.random.Generator, dur: float = 0.42, opening: bool = True) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    raw = rng.standard_normal(n)
    lo = _bandpass(raw, 280.0, 720.0)
    hi = _bandpass(raw, 1200.0, 2600.0)
    u = np.linspace(0.0, 1.0, n) if opening else np.linspace(1.0, 0.0, n)
    env = np.sin(np.linspace(0.0, np.pi, n)) ** 1.3
    return (lo * (1.0 - u) + hi * u) * env * 0.55


def _synth_muzak_loop(dur_s: float, stop_s: float) -> np.ndarray:
    """Cheesy electric-piano I-vi-IV-V progression at 112 BPM with tape-stop at stop_s."""
    n = int(round(dur_s * SR))
    out = np.zeros(n, dtype=np.float64)
    beat = 60.0 / 112.0
    # C major: C, Am, F, G
    chords = [
        (261.63, 329.63, 392.00),
        (220.00, 261.63, 329.63),
        (174.61, 220.00, 261.63),
        (196.00, 246.94, 293.66),
    ]
    t_cur = 0.0
    step = 0
    while t_cur < dur_s:
        ch = chords[(step // 2) % len(chords)]
        note_dur = beat * 1.9
        ln = min(int(note_dur * SR), n - int(t_cur * SR))
        if ln <= 0:
            break
        lt = np.arange(ln) / SR
        env = (1.0 - np.exp(-lt * 120.0)) * np.exp(-lt * 3.1)
        chord_sig = np.zeros(ln)
        for fi, f in enumerate(ch):
            # Subtle rhythmic bounce
            if step % 2 == 1 and fi == 0:
                f = f * 2.0
            chord_sig += 0.35 * np.sin(2 * np.pi * f * lt) + 0.14 * np.sin(2 * np.pi * (f * 2.0) * lt)
        s0 = int(t_cur * SR)
        out[s0:s0 + ln] += chord_sig * env
        t_cur += beat * 2.0
        step += 1

    # Tape-stop pitch-down right at stop_s over 0.32s
    ts_idx = int(round(stop_s * SR))
    tape_len = int(0.32 * SR)
    if 0 < ts_idx < n:
        end_idx = min(n, ts_idx + tape_len)
        src_seg = out[ts_idx:end_idx]
        if len(src_seg) > 10:
            # Map time via quadratic slowdown curve
            u = np.linspace(0.0, 1.0, len(src_seg))
            read_pos = (u - 0.5 * u * u) * len(src_seg) * 1.2
            read_pos = np.clip(read_pos, 0, len(src_seg) - 1)
            warped = np.interp(read_pos, np.arange(len(src_seg)), src_seg)
            fade = (1.0 - u) ** 1.4
            out[ts_idx:end_idx] = warped * fade
        out[end_idx:] = 0.0
    return out


def _synth_screech(dur: float = 0.42) -> np.ndarray:
    t = np.arange(int(dur * SR)) / SR
    f1 = 890.0 + 180.0 * np.sin(2 * np.pi * 17.0 * t)
    f2 = 1230.0 - 150.0 * np.sin(2 * np.pi * 23.0 * t)
    # Band-limited saw approximation
    s1 = np.sign(np.sin(2 * np.pi * np.cumsum(f1) / SR)) * 0.5 + np.sin(2 * np.pi * np.cumsum(f1) / SR) * 0.5
    s2 = np.sign(np.sin(2 * np.pi * np.cumsum(f2) / SR)) * 0.5
    raw = _bandpass(s1 + 0.7 * s2, 700.0, 2600.0)
    env = np.sin(np.linspace(0.0, np.pi, len(t))) ** 0.7
    return raw * env


def _synth_buzzer() -> np.ndarray:
    dur = 0.24
    t = np.arange(int(dur * SR)) / SR
    sq = np.sign(np.sin(2 * np.pi * 180.0 * t))
    env = (1.0 - np.exp(-t * 250.0)) * np.exp(-t * 2.5)
    return _lowpass(sq, 1400.0) * env


def _synth_heartbeat() -> np.ndarray:
    dur = 0.58
    t = np.arange(int(dur * SR)) / SR
    lub = np.sin(2 * np.pi * 54.0 * t) * np.exp(-((t - 0.07) / 0.038) ** 2)
    dub = np.sin(2 * np.pi * 49.0 * t) * np.exp(-((t - 0.25) / 0.034) ** 2) * 0.78
    return (lub + dub) * 1.45


def _synth_gold_shimmer(rng: np.random.Generator, dur: float = 1.1) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    freqs = [587.33, 739.99, 880.0, 1174.66, 1479.98, 1760.0, 2349.32]
    for i, f in enumerate(freqs):
        onset = i * 0.085 + rng.uniform(0.0, 0.025)
        lt = t - onset
        m = lt >= 0
        env = np.zeros(n)
        env[m] = (1.0 - np.exp(-lt[m] * 35.0)) * np.exp(-lt[m] * 3.1)
        out += np.sin(2 * np.pi * (f * (1.0 + 0.06 * np.clip(lt, 0, 1))) * t) * env * 0.24
    return _simple_reverb(out, 0.6)


def _synth_grip_clap(rng: np.random.Generator) -> np.ndarray:
    dur = 0.14
    n = int(dur * SR)
    t = np.arange(n) / SR
    snap = _bandpass(rng.standard_normal(n), 850.0, 3800.0) * np.exp(-t * 62.0)
    body = np.sin(2 * np.pi * 115.0 * t) * np.exp(-t * 36.0) * 0.75
    return snap + body


def _synth_strings_swell(dur_s: float) -> np.ndarray:
    """Warm D-major string pad swell (D - Bm - G - A -> D) peaking cleanly at pull-up."""
    n = int(round(dur_s * SR))
    t = np.arange(n) / SR
    # Chords mapped relative to 38.0s start: 0..4 D, 4..8 Bm, 8..10.5 G->A peak, 10.5..17 D
    segments = [
        (0.0, 3.8, (146.83, 220.00, 293.66, 369.99)),   # D
        (3.6, 7.0, (123.47, 185.00, 246.94, 293.66)),   # Bm
        (6.8, 9.0, (196.00, 246.94, 293.66, 392.00)),   # G
        (8.4, 11.2, (220.00, 277.18, 329.63, 440.00)),  # A (climax lift at 46.5-48.3!)
        (10.8, dur_s, (146.83, 220.00, 293.66, 440.00, 587.33)),  # D resolve
    ]
    out_l = np.zeros(n)
    out_r = np.zeros(n)
    for s0, s1, notes in segments:
        i0 = int(s0 * SR)
        i1 = min(n, int(s1 * SR))
        if i1 <= i0:
            continue
        ln = i1 - i0
        lt = np.arange(ln) / SR
        fade_in = np.minimum(1.0, lt / 1.1) ** 1.4
        fade_out = np.minimum(1.0, (lt[-1] - lt) / 1.4) ** 1.3
        env = fade_in * fade_out
        seg_l = np.zeros(ln)
        seg_r = np.zeros(ln)
        for fi, f in enumerate(notes):
            for det in (-0.0045, 0.0, 0.0045):
                ph = 2 * np.pi * f * (1.0 + det) * lt + fi * 0.4
                wave = np.sin(ph) * 0.65 + np.sin(ph * 2.0) * 0.22 + np.sin(ph * 3.0) * 0.08
                if det <= 0:
                    seg_l += wave
                if det >= 0:
                    seg_r += wave
        out_l[i0:i1] += seg_l * env * 0.14
        out_r[i0:i1] += seg_r * env * 0.14

    out_l = _lowpass(out_l, 2200.0)
    out_r = _lowpass(out_r, 2200.0)

    # Dynamic swell curve peaking strictly at 46.5 - 48.3 s (offset 8.5 - 10.3 s)
    dyn = np.interp(
        t,
        [0.0, 2.5, 5.5, 8.3, 8.7, 10.2, 11.2, 14.5, dur_s],
        [0.12, 0.55, 0.85, 1.05, 1.95, 1.88, 1.18, 0.55, 0.0],
    )
    stereo = np.stack([out_l * dyn, out_r * dyn], axis=1)
    # Keep stereo correlation solidly mono-safe (~+0.65)
    mid = 0.5 * (stereo[:, 0] + stereo[:, 1])
    side = 0.5 * (stereo[:, 0] - stereo[:, 1]) * 0.45
    return np.stack([mid + side, mid - side], axis=1)


def _synth_breathing(rng: np.random.Generator, tired: bool = True) -> np.ndarray:
    dur = 1.15 if tired else 0.95
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = np.exp(-((t - 0.28) / 0.16) ** 2) * 0.7 + np.exp(-((t - 0.78) / 0.24) ** 2)
    raw = _bandpass(rng.standard_normal(n), 380.0, 1850.0)
    return raw * env * (0.28 if tired else 0.18)


def build_raw_mix() -> np.ndarray:
    rng = np.random.default_rng(42)
    mix = np.zeros((N_SAMPLES, 2), dtype=np.float64)

    # 1. Subtle wind bed (fades cleanly to near-silence during 32.0 - 38.0 s!)
    wind_raw = _bandpass(_pink_noise(N_SAMPLES, rng), 210.0, 1150.0)
    t_all = np.arange(N_SAMPLES) / SR
    lfo = 0.72 + 0.28 * np.sin(2 * np.pi * 0.18 * t_all)
    wind_env = np.interp(
        t_all,
        [0.0, 1.0, 31.6, 32.1, 37.9, 38.8, 53.0, 55.0],
        [0.08, 0.08, 0.07, 0.008, 0.008, 0.06, 0.08, 0.0],
    )
    mix[:, 0] += wind_raw * lfo * wind_env
    mix[:, 1] += np.roll(wind_raw, 480) * lfo * wind_env * 0.96

    # 2. Act 1 cues
    _add_stereo(mix, _synth_ding(1318.5, 1975.5, 1.45), CUES["star_pulse_1"], gain=0.42, pan=0.0)
    _add_stereo(mix, _synth_grip_clap(rng) * 0.45, CUES["button_press"], gain=0.35, pan=-0.2)
    _add_stereo(mix, _synth_doors_whoosh(rng, 0.42, opening=True), CUES["doors_open_1"], gain=0.40, pan=-0.25)
    for k in range(3):
        _add_stereo(mix, _synth_footstep(rng, heavy=False), 3.85 + k * 0.28, gain=0.35, pan=-0.15)
    _add_stereo(mix, _synth_doors_whoosh(rng, 0.42, opening=False), CUES["doors_close_1"], gain=0.38, pan=-0.25)
    _add_stereo(mix, _synth_footstep(rng, heavy=True), CUES["doors_close_1"] + 0.45, gain=0.42, pan=-0.25)

    # S3 cloth rustle + headband snap + first heavy step
    _add_stereo(mix, _highpass(rng.standard_normal(int(0.28 * SR)), 1600.0) * np.sin(np.linspace(0, np.pi, int(0.28 * SR))), CUES["shoulder_roll"], gain=0.14, pan=0.1)
    _add_stereo(mix, _highpass(rng.standard_normal(int(0.08 * SR)), 2200.0) * np.exp(-np.linspace(0, 6, int(0.08 * SR))), CUES["tie_headband"] + 0.2, gain=0.22, pan=0.1)

    # 3. Elevator hum + cheesy muzak (panned left during split screen, stops dead at 25.6 s!)
    hum_len = int(round((CUES["jam_impact"] - 6.8) * SR))
    ht = np.arange(hum_len) / SR
    hum = (np.sin(2 * np.pi * 60.0 * ht) * 0.65 + np.sin(2 * np.pi * 120.0 * ht) * 0.25) * (0.85 + 0.15 * np.sin(2 * np.pi * 1.6 * ht))
    hum_env = np.minimum(1.0, ht / 0.8) * np.minimum(1.0, (ht[-1] - ht) / 0.25)
    _add_stereo(mix, hum * hum_env, 6.8, gain=0.085, pan=-0.45)

    muzak = _synth_muzak_loop(CUES["jam_impact"] + 0.4 - 10.0, stop_s=CUES["jam_impact"] - 10.0)
    # Pan left in split screen (10-18), then center
    _add_stereo(mix, muzak, 10.0, gain=0.17, pan=-0.52)

    # 4. B footsteps + climb drum synced directly to B_STEP_TIMES
    kick = _synth_drum_kick()
    for st in B_STEP_TIMES:
        pan_b = 0.55 if 10.0 <= st <= 18.0 else 0.15
        heavy = st < 15.0
        _add_stereo(mix, _synth_footstep(rng, heavy=heavy), st, gain=0.45, pan=pan_b)
        _add_stereo(mix, kick, st, gain=0.34 if st < 15.0 else 0.42, pan=pan_b * 0.5)

    # Breathing during S4 & S5
    for bt in (10.5, 11.7, 12.9, 15.5, 16.8, 18.5, 19.8, 21.0):
        _add_stereo(mix, _synth_breathing(rng, tired=(bt < 15.0)), bt, gain=0.32 if bt < 18.0 else 0.24, pan=0.45 if bt < 18.0 else 0.0)

    # Slip SFX at 13.5 s
    scrape = _bandpass(rng.standard_normal(int(0.24 * SR)), 1100.0, 3200.0) * np.exp(-np.linspace(0, 5, int(0.24 * SR)))
    _add_stereo(mix, scrape, CUES["slip_start"], gain=0.45, pan=0.55)
    _add_stereo(mix, _synth_footstep(rng, heavy=True), CUES["slip_start"] + 0.22, gain=0.68, pan=0.55)

    # 5. S6 muffled laugh bursts (22.4 - 24.4)
    for k in range(5):
        ln = int(0.14 * SR)
        lb = _lowpass(rng.standard_normal(ln), 680.0) * np.sin(np.linspace(0, np.pi, ln))
        _add_stereo(mix, lb, 22.4 + k * 0.27, gain=0.28, pan=-0.1)

    # 6. S7 jam screech, clunk, buzzer, doors open
    _add_stereo(mix, _synth_screech(0.42), CUES["screech_start"], gain=0.38, pan=-0.1)
    clunk_t = np.arange(int(0.45 * SR)) / SR
    clunk = (np.sin(2 * np.pi * 62.0 * clunk_t) * np.exp(-clunk_t * 14.0) * 1.1
             + np.sin(2 * np.pi * 432.0 * clunk_t) * np.exp(-clunk_t * 12.0) * 0.35
             + np.sin(2 * np.pi * 689.0 * clunk_t) * np.exp(-clunk_t * 16.0) * 0.25)
    _add_stereo(mix, clunk, CUES["jam_impact"], gain=0.72, pan=-0.1)
    _add_stereo(mix, _synth_buzzer(), CUES["buzzer_1"], gain=0.26, pan=-0.1)
    _add_stereo(mix, _synth_buzzer(), CUES["buzzer_2"], gain=0.26, pan=-0.1)
    _add_stereo(mix, _synth_doors_whoosh(rng, 0.45, opening=True), CUES["doors_open_2"], gain=0.36, pan=-0.2)

    # 7. S8 slide & slump thud before silence at 32.0 s
    _add_stereo(mix, scrape, CUES["a_slide_start"], gain=0.32, pan=-0.1)
    _add_stereo(mix, _synth_footstep(rng, heavy=True), CUES["a_slump_land"], gain=0.48, pan=-0.1)

    # 8. S9 silence (32.0 - 38.0 s): ONLY one footstep, soft exhale, and one heartbeat at 36.0 s
    _add_stereo(mix, _synth_footstep(rng, heavy=True), CUES["b_last_step"], gain=0.28, pan=0.2)
    _add_stereo(mix, _synth_heartbeat(), CUES["heartbeat"], gain=0.62, pan=0.0)

    # 9. Act 4: gold shimmer, wall climb grips, strings swell peaking strictly at 46.5 - 48.3 s!
    _add_stereo(mix, _synth_gold_shimmer(rng, 1.2), CUES["gold_start"], gain=0.42, pan=0.0)
    for gt in WALL_GRIP_TIMES:
        _add_stereo(mix, _synth_grip_clap(rng), gt, gain=0.36, pan=0.0)

    strings = _synth_strings_swell(DURATION - 38.0)
    _add_stereo(mix, strings, 38.0, gain=0.58)

    # Emotional climax grip clap + subtle extra low impact at 46.5 s so peak RMS is dead-on 46.5 - 48.3 s
    _add_stereo(mix, _synth_grip_clap(rng), CUES["hand_lock"], gain=0.92, pan=0.0)
    _add_stereo(mix, _synth_drum_kick(), CUES["hand_lock"], gain=0.78, pan=0.0)

    # S12 warm chime
    _add_stereo(mix, _synth_ding(880.0, 1318.5, 2.2), CUES["shoulder_pat"], gain=0.36, pan=0.0)

    return mix


def master_two_pass_loudnorm(in_wav: str, out_wav: str, target_i: float = -14.0, target_tp: float = -1.8, target_lra: float = 8.0) -> dict:
    # Pass 1: measure
    cmd1 = [
        "ffmpeg", "-y", "-i", in_wav,
        "-af", f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:print_format=json",
        "-f", "null", "-",
    ]
    p1 = subprocess.run(cmd1, capture_output=True, text=True)
    m = re.search(r"\{\s*\"input_i\".*?\}", p1.stderr, flags=re.S)
    if not m:
        raise RuntimeError(f"Could not parse loudnorm JSON:\n{p1.stderr[-1200:]}")
    stats = json.loads(m.group(0))

    # Pass 2: linear loudnorm
    af = (
        f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:"
        f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
        f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']}:linear=true:print_format=summary"
    )
    cmd2 = ["ffmpeg", "-y", "-i", in_wav, "-af", af, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", out_wav]
    p2 = subprocess.run(cmd2, capture_output=True, text=True)
    if p2.returncode != 0:
        raise RuntimeError(f"Loudnorm pass 2 failed:\n{p2.stderr[-1200:]}")
    return stats


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    raw_wav = os.path.join(OUT_DIR, "sound_raw.wav")
    master_wav = os.path.join(OUT_DIR, "sound_master.wav")

    print("Synthesizing 48 kHz stereo sound design...")
    mix = build_raw_mix()
    # Gentle pre-normalization to avoid int16 clip before loudnorm
    peak = np.max(np.abs(mix)) + 1e-9
    mix_norm = mix / peak * 0.88
    wavfile.write(raw_wav, SR, (mix_norm * 32767.0).astype(np.int16))

    print("Mastering with two-pass linear loudnorm (-14 LUFS, TP <= -1.5 dBTP)...")
    stats = master_two_pass_loudnorm(raw_wav, master_wav)
    print(f"Master saved: {master_wav} (input_i={stats['input_i']} LUFS, input_tp={stats['input_tp']} dBTP)")

    # Quick stereo correlation & peak window check
    _, data = wavfile.read(master_wav)
    f = data.astype(np.float64) / 32768.0
    corr = float(np.corrcoef(f[:, 0], f[:, 1])[0, 1])
    clips = int(np.sum(np.abs(data) >= 32767))
    print(f"Stereo correlation: {corr:+.3f} | Clipped samples: {clips}")


if __name__ == "__main__":
    main()
