"""Offline procedural sound design + two-pass linear loudnorm mastering for The Mirror Race."""

from __future__ import annotations

import json
import os
import re
import subprocess

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

from config import DURATION, OUT_DIR
from scene_plan import CUES, get_hero_footstep_times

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


def _pink_noise(n: int, rng: np.random.Generator) -> np.ndarray:
    w = rng.standard_normal(n)
    spec = np.fft.rfft(w)
    freqs = np.fft.rfftfreq(n, 1.0 / SR)
    pink = np.fft.irfft(spec / np.maximum(1.0, np.sqrt(freqs)), n=n)
    return pink / (np.max(np.abs(pink)) + 1e-9)


def _add(mix: np.ndarray, sig: np.ndarray, start_s: float, gain: float = 1.0, pan: float = 0.0) -> None:
    idx = int(round(start_s * SR))
    if idx >= N_SAMPLES:
        return
    if sig.ndim == 1:
        n = min(len(sig), N_SAMPLES - idx)
        if n <= 0:
            return
        ang = (np.clip(pan, -1.0, 1.0) + 1.0) * 0.25 * np.pi
        mix[idx:idx + n, 0] += sig[:n] * np.cos(ang) * gain
        mix[idx:idx + n, 1] += sig[:n] * np.sin(ang) * gain
    else:
        n = min(sig.shape[0], N_SAMPLES - idx)
        if n <= 0:
            return
        mix[idx:idx + n] += sig[:n] * gain


def _reverb(sig: np.ndarray, decay: float = 0.45) -> np.ndarray:
    out = sig.copy()
    for ms, g in ((41, 0.34), (73, 0.25), (113, 0.16), (173, 0.10)):
        d = int(SR * ms / 1000.0)
        if d < len(out):
            out[d:] += sig[:-d] * g * decay
    return out


def _synth_pistol(rng: np.random.Generator) -> np.ndarray:
    dur = 0.85
    n = int(dur * SR)
    t = np.arange(n) / SR
    crack = rng.standard_normal(n) * np.exp(-t * 48.0)
    boom = np.sin(2 * np.pi * (145.0 * np.exp(-t * 14.0) + 42.0) * t) * np.exp(-t * 18.0)
    return _reverb(crack * 0.9 + boom * 0.75, 0.6)


def _synth_footstep(rng: np.random.Generator, heavy: bool = False) -> np.ndarray:
    dur = 0.095 if heavy else 0.06
    n = int(dur * SR)
    t = np.arange(n) / SR
    f0 = (62.0 if heavy else 92.0) * rng.uniform(0.92, 1.08)
    thump = np.sin(2 * np.pi * f0 * t * np.exp(-t * 9.0)) * np.exp(-t * (28.0 if heavy else 44.0))
    grit = _bandpass(rng.standard_normal(n), 500.0, 2600.0) * np.exp(-t * 58.0) * 0.45
    return (thump * (0.95 if heavy else 0.55) + grit) * rng.uniform(0.92, 1.08)


def _synth_whoosh(rng: np.random.Generator, dur: float = 0.48, bright: bool = True) -> np.ndarray:
    n = int(dur * SR)
    raw = rng.standard_normal(n)
    lo = _bandpass(raw, 220.0, 750.0)
    hi = _bandpass(raw, 900.0, 3400.0 if bright else 1800.0)
    env = np.sin(np.linspace(0.0, np.pi, n)) ** 1.4
    u = np.linspace(0.0, 1.0, n)
    return (lo * (1.0 - u) + hi * u) * env


def _synth_chime(f0: float = 880.0, dur: float = 1.4) -> np.ndarray:
    t = np.arange(int(dur * SR)) / SR
    env = (1.0 - np.exp(-t * 240.0)) * np.exp(-t * 2.9)
    sig = (0.68 * np.sin(2 * np.pi * f0 * t)
           + 0.35 * np.sin(2 * np.pi * f0 * 1.5 * t)
           + 0.18 * np.sin(2 * np.pi * f0 * 2.0 * t)) * env
    return _reverb(sig, 0.55)


def _synth_heartbeat() -> np.ndarray:
    t = np.arange(int(0.62 * SR)) / SR
    lub = np.sin(2 * np.pi * 54.0 * t) * np.exp(-((t - 0.08) / 0.038) ** 2)
    dub = np.sin(2 * np.pi * 48.0 * t) * np.exp(-((t - 0.27) / 0.035) ** 2) * 0.78
    return (lub + dub) * 1.45


def _synth_tense_pulse(dur_s: float) -> np.ndarray:
    """Subtle dark rhythmic tension pulse during Act 1 (3.0 - 18.8s)."""
    n = int(round(dur_s * SR))
    out = np.zeros(n)
    step = 0.50  # 120 BPM
    t_cur = 0.0
    while t_cur < dur_s - 0.1:
        ln = min(int(0.22 * SR), n - int(t_cur * SR))
        lt = np.arange(ln) / SR
        f = 73.42  # low D2
        s = np.sin(2 * np.pi * f * lt) * (1.0 - np.exp(-lt * 180.0)) * np.exp(-lt * 14.0)
        i0 = int(t_cur * SR)
        out[i0:i0 + ln] += s * 0.42
        t_cur += step
    return _lowpass(out, 320.0)


def _synth_hero_score(dur_s: float) -> np.ndarray:
    """Driving motivational synth arpeggio + warm rising D-major strings peaking at 45.8-47.8s!"""
    n = int(round(dur_s * SR))
    t = np.arange(n) / SR
    # Starts at 30.2s -> climax at 45.8-47.8s is offset 15.6-17.6s!
    chords = [
        (0.0, 4.0, (146.83, 220.00, 293.66, 369.99)),    # D (30.2 - 34.2)
        (4.0, 9.0, (123.47, 185.00, 246.94, 369.99)),    # Bm (34.2 - 39.2)
        (9.0, 13.3, (196.00, 246.94, 293.66, 392.00)),   # G (39.2 - 43.5)
        (13.3, 18.8, (220.00, 277.18, 329.63, 440.00, 587.33)),  # A -> climax lift! (43.5 - 49.0)
        (18.5, dur_s, (146.83, 220.00, 293.66, 440.00, 587.33)),  # D triumphant resolve (48.7 - 55.0)
    ]
    out_l = np.zeros(n)
    out_r = np.zeros(n)
    for s0, s1, notes in chords:
        i0, i1 = int(s0 * SR), min(n, int(s1 * SR))
        if i1 <= i0:
            continue
        ln = i1 - i0
        lt = np.arange(ln) / SR
        env = (np.minimum(1.0, lt / 0.8) ** 1.3) * (np.minimum(1.0, (lt[-1] - lt) / 1.2) ** 1.2)
        sl = np.zeros(ln)
        sr = np.zeros(ln)
        for fi, f in enumerate(notes):
            for det in (-0.004, 0.0, 0.004):
                ph = 2 * np.pi * f * (1.0 + det) * lt + fi * 0.5
                w = np.sin(ph) * 0.65 + np.sin(ph * 2.0) * 0.22 + np.sin(ph * 3.0) * 0.08
                if det <= 0:
                    sl += w
                if det >= 0:
                    sr += w
        out_l[i0:i1] += sl * env * 0.14
        out_r[i0:i1] += sr * env * 0.14

    # Driving 8th-note kick/bass pulse from 30.2s to 49.0s (offset 0..18.8s)
    beat = 0.42  # ~142 BPM energetic sprint
    tc = 0.0
    while tc < 18.8:
        ln = min(int(0.18 * SR), n - int(tc * SR))
        lt = np.arange(ln) / SR
        freq = 46.0 + 70.0 * np.exp(-lt * 30.0)
        kick = np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-lt * 15.0) * 0.42
        i0 = int(tc * SR)
        out_l[i0:i0 + ln] += kick
        out_r[i0:i0 + ln] += kick
        tc += beat

    out_l = _lowpass(out_l, 2600.0)
    out_r = _lowpass(out_r, 2600.0)

    # Dynamic curve peaking strictly at 45.8 - 47.8s (offset 15.6 - 17.6s)!
    dyn = np.interp(
        t,
        [0.0, 3.8, 8.8, 13.0, 15.4, 16.6, 17.8, 19.2, 22.8, dur_s],
        [0.25, 0.62, 0.92, 1.18, 1.75, 2.05, 1.85, 1.15, 0.52, 0.0],
    )
    stereo = np.stack([out_l * dyn, out_r * dyn], axis=1)
    mid = 0.5 * (stereo[:, 0] + stereo[:, 1])
    side = 0.5 * (stereo[:, 0] - stereo[:, 1]) * 0.52
    return np.stack([mid + side, mid - side], axis=1)


def build_raw_mix() -> np.ndarray:
    rng = np.random.default_rng(77)
    mix = np.zeros((N_SAMPLES, 2), dtype=np.float64)

    # 1. Track wind bed (drops cleanly to near-silence during 20.5 - 26.5s!)
    wind = _bandpass(_pink_noise(N_SAMPLES, rng), 200.0, 1100.0)
    t_all = np.arange(N_SAMPLES) / SR
    lfo = 0.72 + 0.28 * np.sin(2 * np.pi * 0.20 * t_all)
    w_env = np.interp(
        t_all,
        [0.0, 1.2, 19.8, 20.6, 26.4, 27.5, 45.0, 48.0, 53.0, 55.0],
        [0.07, 0.07, 0.06, 0.006, 0.006, 0.06, 0.14, 0.14, 0.06, 0.0],
    )
    mix[:, 0] += wind * lfo * w_env
    mix[:, 1] += np.roll(wind, 520) * lfo * w_env * 0.95

    # 2. Starting pistol crack at 1.8s
    _add(mix, _synth_pistol(rng), CUES["pistol_crack"], gain=0.82, pan=-0.1)

    # 3. Act 1 tension pulse (3.0 - 18.8s)
    _add(mix, _synth_tense_pulse(15.8), 3.0, gain=0.35, pan=0.0)

    # 4. Synced hero footsteps driven directly by zero-slip world distance!
    for st in get_hero_footstep_times():
        gain = 0.34 if st < 30.0 else 0.42
        _add(mix, _synth_footstep(rng, heavy=(st < 20.0)), st, gain=gain, pan=0.08)

    # 5. Heavy giant strides in S1-S3
    gt = 2.1
    while gt < 14.5:
        _add(mix, _synth_footstep(rng, heavy=True), gt, gain=0.28, pan=-0.35)
        gt += 0.46

    # 6. Trip skid & thud at 12.6s
    scrape = _bandpass(rng.standard_normal(int(0.32 * SR)), 900.0, 3200.0) * np.exp(-np.linspace(0, 4.5, int(0.32 * SR)))
    _add(mix, scrape, CUES["trip_impact"], gain=0.58, pan=0.1)
    _add(mix, _synth_footstep(rng, heavy=True), CUES["trip_impact"] + 0.05, gain=0.82, pan=0.1)

    # 7. Collapse thud at 18.8s
    _add(mix, _synth_footstep(rng, heavy=True), CUES["hero_collapse"], gain=0.55, pan=0.0)

    # 8. Silence window (20.5 - 26.5s): ONLY soft ghost shimmer + subtle heartbeat at 24.8s!
    _add(mix, _synth_chime(659.25, 1.5), CUES["ghost_appear"], gain=0.07, pan=0.15)
    _add(mix, _synth_heartbeat(), CUES["heartbeat"], gain=0.34, pan=0.0)

    # 9. Rival lanes dissolve airy whoosh at 28.0s
    _add(mix, _synth_whoosh(rng, 1.2, bright=False), CUES["lanes_dissolve"], gain=0.36, pan=-0.2)

    # 10. Hero score from 30.2s to 55.0s (peaking strictly at 45.8-47.8s!)
    _add(mix, _synth_hero_score(DURATION - 30.2), 30.2, gain=0.72)

    # 11. Gold shockwave chimes on every ghost overtake!
    _add(mix, _synth_chime(587.33, 1.3), CUES["pass_day1"], gain=0.45, pan=0.0)
    _add(mix, _synth_chime(739.99, 1.3), CUES["pass_day30"], gain=0.52, pan=0.0)
    _add(mix, _synth_chime(880.00, 1.4), CUES["pass_day100"], gain=0.58, pan=0.0)

    # 12. High-speed whoosh fly-bys past all 3 giants (climax peak!)
    _add(mix, _synth_whoosh(rng, 0.45, bright=True), CUES["pass_giant_1"], gain=0.68, pan=-0.3)
    _add(mix, _synth_whoosh(rng, 0.50, bright=True), CUES["pass_giant_2"], gain=0.88, pan=0.0)
    _add(mix, _synth_whoosh(rng, 0.45, bright=True), CUES["pass_giant_3"], gain=0.72, pan=0.3)

    # 13. Finish ribbon snap + warm gold chord chime
    _add(mix, _synth_whoosh(rng, 0.25, bright=True), CUES["ribbon_break"], gain=0.55, pan=0.0)
    _add(mix, _synth_chime(1174.66, 2.4), CUES["ribbon_break"], gain=0.46, pan=0.0)
    _add(mix, _synth_chime(880.00, 2.2), CUES["ghost_merge"], gain=0.30, pan=0.0)

    return mix


def master_two_pass_loudnorm(in_wav: str, out_wav: str, target_i: float = -14.0, target_tp: float = -1.8, target_lra: float = 8.0) -> dict:
    p1 = subprocess.run(
        ["ffmpeg", "-y", "-i", in_wav, "-af", f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    m = re.search(r"\{\s*\"input_i\".*?\}", p1.stderr, flags=re.S)
    if not m:
        raise RuntimeError(f"Loudnorm pass 1 failed:\n{p1.stderr[-1200:]}")
    stats = json.loads(m.group(0))
    af = (
        f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:"
        f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
        f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']}:linear=true:print_format=summary"
    )
    p2 = subprocess.run(["ffmpeg", "-y", "-i", in_wav, "-af", af, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", out_wav], capture_output=True, text=True)
    if p2.returncode != 0:
        raise RuntimeError(f"Loudnorm pass 2 failed:\n{p2.stderr[-1200:]}")
    return stats


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    raw_wav = os.path.join(OUT_DIR, "sound_raw.wav")
    master_wav = os.path.join(OUT_DIR, "sound_master.wav")

    print("Synthesizing 48 kHz stereo sound design for The Mirror Race...")
    mix = build_raw_mix()
    mix_norm = mix / (np.max(np.abs(mix)) + 1e-9) * 0.88
    wavfile.write(raw_wav, SR, (mix_norm * 32767.0).astype(np.int16))

    print("Mastering with two-pass linear loudnorm (-14 LUFS, TP <= -1.8 dBTP)...")
    stats = master_two_pass_loudnorm(raw_wav, master_wav)
    _, data = wavfile.read(master_wav)
    f = data.astype(np.float64) / 32768.0
    corr = float(np.corrcoef(f[:, 0], f[:, 1])[0, 1])
    clips = int(np.sum(np.abs(data) >= 32767))
    print(f"Master saved: {master_wav} (input_i={stats['input_i']}, corr={corr:+.3f}, clips={clips})")


if __name__ == "__main__":
    main()
