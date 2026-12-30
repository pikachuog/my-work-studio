"""
Pika Airways — Subtle Minimalist 115 BPM Tech-Curiosity Underscore (Zero Copyrighted Loops)
- Gentle warm wooden marimba + muted pizzicato bass pulse at 115 BPM (never cartoon/bouncy!).
- Carved cleanly clear of 2-5 kHz speech band so narrator stays dominant.
- Drops to tense low muted pulse in Beat 4 (28.67–39.25s).
- Hard 0.4s dead silence drop centered on the roof rip (39.25–39.65s).
- Returns brighter and warmer right at 42.55s oval window lock!
- Smooth exponential outro taper 59.50–61.45s.
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, sosfilt

ROOT = Path(__file__).resolve().parent.parent
MUS_DIR = ROOT / "08_music" / "audio_music"
MUS_DIR.mkdir(parents=True, exist_ok=True)
SR = 48000
DUR = 61.45
N = int(round(DUR * SR))
BPM = 115.0
BEAT = 60.0 / BPM        # 0.52174s
EIGHTH = BEAT / 2.0      # 0.26087s


def midi_hz(m: float) -> float:
    return 440.0 * (2.0 ** ((m - 69.0) / 12.0))


def marimba_hit(freq: float, dur: float = 0.42, vel: float = 0.22, dark: float = 0.0) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    # Warm woody marimba: fundamental + soft 4th harmonic transient (1:4 ratio)
    sig = (
        np.sin(2 * np.pi * freq * t) * np.exp(-t * 9.0)
        + (0.18 * (1.0 - dark * 0.7)) * np.sin(2 * np.pi * freq * 3.98 * t) * np.exp(-t * 28.0)
    )
    att = min(n, int(0.004 * SR))
    sig[:att] *= np.linspace(0.0, 1.0, att)
    cut = 2200 if dark < 0.5 else 680
    sos = butter(2, cut, btype="low", fs=SR, output="sos")
    return sosfilt(sos, sig) * vel


def pizz_bass(freq: float, dur: float = 0.48, vel: float = 0.28) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    sig = (
        0.80 * np.sin(2 * np.pi * freq * t) * np.exp(-t * 6.5)
        + 0.26 * np.sin(2 * np.pi * 2 * freq * t) * np.exp(-t * 14.0)
    )
    att = min(n, int(0.005 * SR))
    sig[:att] *= np.linspace(0.0, 1.0, att)
    sos = butter(2, 420, btype="low", fs=SR, output="sos")
    return sosfilt(sos, sig) * vel


def add_stereo(buf: np.ndarray, clip: np.ndarray, ts: float, pan: float = 0.0) -> None:
    s0 = int(round(ts * SR))
    if s0 < 0 or s0 >= len(buf):
        return
    s1 = min(len(buf), s0 + len(clip))
    seg = clip[: s1 - s0]
    gl = math.cos((pan + 1.0) * math.pi / 4.0)
    gr = math.sin((pan + 1.0) * math.pi / 4.0)
    buf[s0:s1, 0] += seg * gl
    buf[s0:s1, 1] += seg * gr


def build_music() -> Path:
    buf = np.zeros((N, 2), dtype=np.float32)

    # D minor / F major modern engineering curiosity progression (refined, subtle!)
    # Bars of 4 beats = 2.087s
    chords_light = [
        [50, 57, 62, 65],  # Dm
        [46, 53, 58, 62],  # Bb
        [53, 60, 65, 69],  # F
        [48, 55, 60, 64],  # C
    ]
    chords_bright = [
        [53, 60, 65, 69],  # F
        [50, 57, 62, 65],  # Dm
        [46, 53, 58, 62],  # Bb
        [48, 55, 60, 64],  # C
    ]

    # Beats 1–3 (0.00 -> 28.67s): Minimalist marimba/pizzicato tech-curiosity pulse
    t = 0.25
    step = 0
    while t < 28.50:
        bar = (step // 8) % 4
        sub = step % 8
        ch = chords_light[bar]
        if sub in (0, 4):
            add_stereo(buf, pizz_bass(midi_hz(ch[0] - 12), 0.48, 0.24), t, pan=0.0)
        if sub in (0, 2, 3, 5, 6):
            note = ch[(sub + bar) % 4] + 12
            pan = -0.22 if sub % 2 == 0 else 0.22
            vel = 0.14 if sub in (0, 3) else 0.095
            add_stereo(buf, marimba_hit(midi_hz(note), 0.34, vel, dark=0.15), t, pan=pan)
        t += EIGHTH
        step += 1

    # Beat 4 (28.67 -> 39.25s): Tense low muted pulse!
    t = 28.75
    step = 0
    while t < 39.20:
        if step % 2 == 0:
            freq = midi_hz(38 if (step // 4) % 2 == 0 else 36)  # D2 / C2 pulse
            add_stereo(buf, pizz_bass(freq, 0.56, 0.26), t, pan=0.0)
        if step % 4 == 2:
            add_stereo(buf, marimba_hit(midi_hz(57), 0.30, 0.075, dark=1.0), t, pan=0.18)
        t += BEAT
        step += 1

    # 39.25 -> 42.55s: SILENT on 0.4s roof rip drop + aftermath breathing room before oval fix!

    # Beats 5–6 (42.55 -> 61.0s): Brighter, relieved, crisp return!
    t = 42.55
    step = 0
    while t < 59.80:
        bar = (step // 8) % 4
        sub = step % 8
        ch = chords_bright[bar]
        if sub in (0, 4):
            add_stereo(buf, pizz_bass(midi_hz(ch[0] - 12), 0.50, 0.24), t, pan=0.0)
        if sub in (0, 2, 3, 5, 6):
            note = ch[(sub + 1) % 4] + 12
            pan = -0.25 if sub % 2 == 0 else 0.25
            vel = 0.16 if sub in (0, 3) else 0.11
            add_stereo(buf, marimba_hit(midi_hz(note), 0.36, vel, dark=0.0), t, pan=pan)
        t += EIGHTH
        step += 1

    # Warm closing F Major chord shimmer at 59.6s
    for m, pan in ((41, 0.0), (53, -0.2), (60, 0.0), (65, 0.2), (69, 0.15)):
        add_stereo(buf, marimba_hit(midi_hz(m), 1.85, 0.11, dark=0.1), 59.60, pan=pan)

    # Gentle airy room reverb tail
    rng = np.random.default_rng(19)
    ir_n = int(0.85 * SR)
    it = np.arange(ir_n, dtype=np.float32) / SR
    ir_l = rng.normal(0.0, 1.0, ir_n).astype(np.float32) * np.exp(-it * 6.0)
    ir_r = rng.normal(0.0, 1.0, ir_n).astype(np.float32) * np.exp(-it * 6.0)
    ir_l /= max(1e-6, np.sqrt(np.sum(ir_l ** 2)))
    ir_r /= max(1e-6, np.sqrt(np.sum(ir_r ** 2)))
    wet = np.stack([fftconvolve(buf[:, 0], ir_l)[:N], fftconvolve(buf[:, 1], ir_r)[:N]], axis=1)
    out = buf * 0.82 + wet * 0.22

    # Carve subtle space in 2-5 kHz speech presence band (gentle LPF around 2.8 kHz)
    sos_sp = butter(2, 2800, btype="low", fs=SR, output="sos")
    out = sosfilt(sos_sp, out, axis=0).astype(np.float32)

    # Hard 0.4s dead silence cut centered on 39.53s roof rip! (39.25–42.55 muted cleanly for impact)
    s0, s1 = int(39.20 * SR), int(42.50 * SR)
    f = int(0.04 * SR)
    out[s0 - f : s0] *= np.linspace(1.0, 0.0, f)[:, None]
    out[s0:s1] = 0.0

    # Smooth exponential outro taper 59.50 -> 61.45s
    ts = int(59.50 * SR)
    tn = N - ts
    out[ts:] *= (np.exp(-np.linspace(0.0, 4.8, tn)) * np.linspace(1.0, 0.0, tn) ** 0.3)[:, None]

    # Peak normalize to -8 dBFS (clean bed headroom)
    pk = float(np.max(np.abs(out)))
    if pk > 1e-6:
        out *= 0.40 / pk

    out_wav = MUS_DIR / "pika_music_115bpm.wav"
    wavfile.write(str(out_wav), SR, (out * 2147483647.0).astype(np.int32))
    print(f"Saved subtle 115 BPM music stem: {out_wav} (peak={float(np.max(np.abs(out))):.3f})")
    return out_wav


if __name__ == "__main__":
    build_music()
