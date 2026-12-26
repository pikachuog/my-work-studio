"""Original 120 BPM Drift Phonk soundtrack + synced SFX + VO mixer & two-pass loudnorm master.

Driven directly by scene_plan.py so music, SFX, VO, and picture stay frame-locked.
Exports separate stems (music_stem.wav, sfx_stem.wav, vo_stem.wav) + sound_master.wav
and muxes final MP4 losslessly (-c:v copy).
"""

import json
import math
import os
import re
import subprocess
import wave

import numpy as np
from scipy import signal

from scene_plan import (
    BAR_SEC,
    BEAT_SEC,
    DURATION,
    HABIT_SFX,
    T_BREAKTHROUGH,
    T_CARD_HANDOVER,
    T_CLIMB_WALL,
    T_COUNTER_RESET,
    T_DECISION_START,
    T_DROP,
    T_DROP_SPLIT,
    T_END_START,
    T_FINAL_HIT,
    T_HABIT_END,
    T_HABIT_START,
    T_HAND_START,
    T_HEARTBEAT,
    T_LAUGH_START,
    T_PLATEAU_START,
    T_PRE_DROP_GAP,
    T_SHATTER,
    T_SILENCE_START,
    VO_CUES,
)

SR = 48000
N_SAMPLES = int(round(DURATION * SR))
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VO_DIR = os.path.join(BASE_DIR, "vo")
OUT_DIR = os.path.join(BASE_DIR, "out")
os.makedirs(OUT_DIR, exist_ok=True)


# ---------------------------------------------------------------------------
# DSP HELPERS
# ---------------------------------------------------------------------------
def _place(buf: np.ndarray, clip: np.ndarray, t_sec: float, gain: float = 1.0, pan: float = 0.0) -> None:
    """Place mono or stereo clip into stereo buffer (shape: N, 2)."""
    i0 = int(round(t_sec * SR))
    if i0 >= buf.shape[0] or i0 + clip.shape[0] <= 0:
        return
    src0 = max(0, -i0)
    dst0 = max(0, i0)
    n = min(clip.shape[0] - src0, buf.shape[0] - dst0)
    if n <= 0:
        return
    if clip.ndim == 1:
        # Equal-power pan (-1 left .. +1 right)
        ang = (pan * 0.5 + 0.5) * (math.pi * 0.5)
        gl = math.cos(ang) * gain * 1.414
        gr = math.sin(ang) * gain * 1.414
        buf[dst0:dst0 + n, 0] += clip[src0:src0 + n] * gl
        buf[dst0:dst0 + n, 1] += clip[src0:src0 + n] * gr
    else:
        buf[dst0:dst0 + n, 0] += clip[src0:src0 + n, 0] * gain
        buf[dst0:dst0 + n, 1] += clip[src0:src0 + n, 1] * gain


def _butter(data: np.ndarray, cutoff, btype: str = "low", order: int = 3) -> np.ndarray:
    nyq = SR * 0.5
    if isinstance(cutoff, (tuple, list)):
        wn = [max(20.0, min(nyq * 0.96, c)) / nyq for c in cutoff]
    else:
        wn = max(20.0, min(nyq * 0.96, float(cutoff))) / nyq
    sos = signal.butter(order, wn, btype=btype, output="sos")
    return signal.sosfilt(sos, data, axis=0)


def _soft_clip(x: np.ndarray, drive: float = 2.0) -> np.ndarray:
    return np.tanh(x * drive) / math.tanh(drive)


def _read_wav_mono(path: str) -> np.ndarray:
    with wave.open(path, "rb") as wf:
        raw = wf.readframes(wf.getnframes())
        ch = wf.getnchannels()
        sr = wf.getframerate()
    data = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if ch > 1:
        data = data.reshape(-1, ch).mean(axis=1)
    if sr != SR:
        new_n = int(round(len(data) * SR / sr))
        data = signal.resample(data, new_n).astype(np.float32)
    return data


def _write_wav_stereo(path: str, buf: np.ndarray) -> None:
    arr = np.clip(buf, -0.999, 0.999)
    pcm = (arr * 32767.0).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def _pink_noise(n: int, seed: int = 42) -> np.ndarray:
    rng = np.random.default_rng(seed)
    white = rng.standard_normal(n).astype(np.float32)
    b = np.array([0.049922035, -0.095993537, 0.050612699, -0.004408786], dtype=np.float32)
    a = np.array([1.0, -2.494956002, 2.017265875, -0.522189400], dtype=np.float32)
    out = signal.lfilter(b, a, white).astype(np.float32)
    out /= (np.max(np.abs(out)) + 1e-6)
    return out


# ---------------------------------------------------------------------------
# DRIFT PHONK INSTRUMENT SYNTHS (F minor, 120 BPM)
# ---------------------------------------------------------------------------
NOTE_HZ = {
    "C1": 32.70, "Db1": 34.65, "Eb1": 38.89, "F1": 43.65, "Ab1": 51.91, "Bb1": 58.27,
    "C2": 65.41, "Db2": 69.30, "Eb2": 77.78, "F2": 87.31, "Ab2": 103.83,
    "C4": 261.63, "Eb4": 311.13, "F4": 349.23, "G4": 392.00, "Ab4": 415.30, "Bb4": 466.16,
    "C5": 523.25, "Db5": 554.37, "Eb5": 622.25, "F5": 698.46, "G5": 783.99, "Ab5": 830.61, "Bb5": 932.33,
    "C6": 1046.50, "Eb6": 1244.51, "F6": 1396.91, "G6": 1567.98, "Ab6": 1661.22,
}


def _synth_cowbell(freq: float, dur: float = 0.24, drive: float = 3.2) -> np.ndarray:
    """Classic TR-808 dual-square metallic Drift Phonk cowbell."""
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float32) / SR
    sq1 = np.sign(np.sin(2.0 * math.pi * freq * t))
    sq2 = np.sign(np.sin(2.0 * math.pi * (freq * 1.481) * t))
    raw = 0.55 * sq1 + 0.45 * sq2
    env = np.exp(-t * 14.5) * (1.0 - np.exp(-t * 450.0))
    tone = _butter(raw * env, (750.0, 4200.0), btype="band", order=3)
    return _soft_clip(tone * 2.1, drive=drive).astype(np.float32)


def _synth_808(freq: float, dur: float = 0.65, drive: float = 2.6, slide_to: float = None) -> np.ndarray:
    """Brutal saturated 808 bass with punchy pitch transient & optional glide."""
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float32) / SR
    # Pitch drop transient 140Hz -> base
    f_env = freq + 95.0 * np.exp(-t * 36.0)
    if slide_to is not None:
        sl = np.clip((t - 0.12) / max(0.12, dur - 0.12), 0.0, 1.0)
        f_env = f_env * (1.0 - sl) + slide_to * sl
    phase = 2.0 * math.pi * np.cumsum(f_env) / SR
    sub = np.sin(phase) + 0.22 * np.sin(phase * 2.0)  # harmonic warmth for phone speakers!
    amp = np.exp(-t * (2.6 if dur > 0.5 else 4.2)) * (1.0 - np.exp(-t * 600.0))
    fade_out = np.clip((dur - t) / 0.03, 0.0, 1.0)
    return _soft_clip(sub * amp * fade_out * 1.4, drive=drive).astype(np.float32)


def _synth_kick() -> np.ndarray:
    n = int(SR * 0.24)
    t = np.arange(n, dtype=np.float32) / SR
    f = 48.0 + 130.0 * np.exp(-t * 42.0)
    ph = 2.0 * math.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t * 15.0)
    click = np.random.default_rng(7).standard_normal(n).astype(np.float32) * np.exp(-t * 260.0) * 0.35
    return _soft_clip(body * 1.35 + click, drive=2.2).astype(np.float32)


def _synth_clap() -> np.ndarray:
    n = int(SR * 0.20)
    rng = np.random.default_rng(19)
    t = np.arange(n, dtype=np.float32) / SR
    nz = rng.standard_normal(n).astype(np.float32)
    env = (
        np.exp(-np.maximum(0.0, t - 0.000) * 180.0) * 0.65
        + np.exp(-np.maximum(0.0, t - 0.011) * 140.0) * 0.72
        + np.exp(-np.maximum(0.0, t - 0.022) * 32.0) * 1.0
    )
    cl = _butter(nz * env, (900.0, 6800.0), btype="band", order=3)
    return _soft_clip(cl * 1.6, drive=1.9).astype(np.float32)


def _synth_hat(dur: float = 0.055, open_hat: bool = False) -> np.ndarray:
    n = int(SR * dur)
    rng = np.random.default_rng(31 if not open_hat else 37)
    t = np.arange(n, dtype=np.float32) / SR
    nz = rng.standard_normal(n).astype(np.float32)
    dec = 12.0 if open_hat else 65.0
    env = np.exp(-t * dec) * (1.0 - np.exp(-t * 900.0))
    return _butter(nz * env, 7200.0, btype="high", order=3).astype(np.float32) * (0.45 if open_hat else 0.36)


def _synth_crash() -> np.ndarray:
    n = int(SR * 1.6)
    rng = np.random.default_rng(43)
    t = np.arange(n, dtype=np.float32) / SR
    nz = rng.standard_normal(n).astype(np.float32)
    env = np.exp(-t * 2.8) * (1.0 - np.exp(-t * 220.0))
    return _butter(nz * env, 3800.0, btype="high", order=2).astype(np.float32) * 0.42


def _synth_chop(word: str = "hey") -> np.ndarray:
    """Aggressive short rhythmic Memphis vocal-style formant chop."""
    n = int(SR * 0.16)
    t = np.arange(n, dtype=np.float32) / SR
    pitch = 165.0 * np.exp(-t * 2.2) if word == "hey" else 128.0 * np.exp(-t * 3.0)
    ph = 2.0 * math.pi * np.cumsum(pitch) / SR
    saw = signal.sawtooth(ph)
    f1, f2 = (680.0, 1950.0) if word == "hey" else (520.0, 1180.0)
    v = _butter(saw, (f1 * 0.8, f1 * 1.25), "band", 2) + 0.7 * _butter(saw, (f2 * 0.82, f2 * 1.22), "band", 2)
    env = np.exp(-t * 16.0) * (1.0 - np.exp(-t * 220.0))
    return _soft_clip(v * env * 1.8, drive=2.6).astype(np.float32)


def _apply_stereo_delay(sig: np.ndarray, delay_s: float = 0.25, feedback: float = 0.28, wet: float = 0.22) -> np.ndarray:
    d_n = int(round(delay_s * SR))
    out = sig.copy()
    if d_n <= 0 or d_n >= sig.shape[0]:
        return out
    # Subtle ping-pong reflection
    out[d_n:, 0] += sig[:-d_n, 1] * wet
    out[d_n:, 1] += sig[:-d_n, 0] * wet * (1.0 - 0.15)
    if 2 * d_n < sig.shape[0]:
        out[2 * d_n:, 0] += sig[:-2 * d_n, 0] * wet * feedback
        out[2 * d_n:, 1] += sig[:-2 * d_n, 1] * wet * feedback
    return out


# ---------------------------------------------------------------------------
# BUILD FULL 40s DRIFT PHONK TRACK
# ---------------------------------------------------------------------------
def build_music_stem() -> np.ndarray:
    drums = np.zeros((N_SAMPLES, 2), dtype=np.float32)
    bass = np.zeros((N_SAMPLES, 2), dtype=np.float32)
    lead = np.zeros((N_SAMPLES, 2), dtype=np.float32)
    sc_times = []  # kick timestamps for sidechain ducking

    kick = _synth_kick()
    clap = _synth_clap()
    hat_c = _synth_hat(0.055, False)
    hat_o = _synth_hat(0.22, True)
    crash = _synth_crash()
    chop_hey = _synth_chop("hey")
    chop_uh = _synth_chop("uh")

    # Iconic hypnotic 2-bar (8-eighth? -> 16 eighth-notes = 4s phrase!) Drift Phonk cowbell riff in F minor
    # Index = step in eighth notes (0.25s each)
    riff_8ths = [
        ("F5", 1.0), (None, 0), ("Ab5", 0.9), ("G5", 0.85),
        ("F5", 1.0), ("Eb5", 0.82), ("F5", 0.95), (None, 0),
        ("Ab5", 1.0), ("G5", 0.88), ("F5", 0.95), ("Eb5", 0.82),
        ("C5", 1.0), ("Eb5", 0.88), ("F5", 1.0), ("Ab5", 0.92),
    ]
    # Root 808 pattern per bar (1 bar = 2.0s)
    roots = ["F1", "F1", "Db1", "Eb1"]

    def _add_bar(bar_idx: int, mode: str):
        t0 = bar_idx * BAR_SEC
        root_note = roots[bar_idx % 4]
        root_hz = NOTE_HZ[root_note]
        next_hz = NOTE_HZ[roots[(bar_idx + 1) % 4]]

        if mode == "cold_hit":
            _place(bass, _synth_808(NOTE_HZ["F1"], 1.35, drive=3.0), t0, 1.08)
            _place(drums, kick, t0, 1.05)
            _place(drums, clap, t0, 0.95)
            _place(drums, crash, t0, 0.55)
            _place(lead, chop_hey, t0 + 0.02, 0.72, pan=-0.12)
            sc_times.append(t0)
            # Soft eerie cowbell pickup leading into bar 2
            _place(lead, _synth_cowbell(NOTE_HZ["C5"], 0.25, 2.2), t0 + 1.50, 0.28, pan=-0.2)
            _place(lead, _synth_cowbell(NOTE_HZ["Eb5"], 0.25, 2.2), t0 + 1.75, 0.34, pan=0.2)
            return

        if mode in ("groove_a", "groove_b", "sink", "drop"):
            is_drop = (mode == "drop")
            is_sink = (mode == "sink")
            gain_b = 1.15 if is_drop else (0.72 if is_sink else 0.90)
            gain_l = 0.86 if is_drop else (0.48 if is_sink else 0.62)

            # Kick pattern: hard phonk bounce (beats 0, 1.5, 2, 3.5 -> in 0.5s beats)
            k_beats = [0.0, 0.75, 1.0, 1.75] if is_drop else [0.0, 1.0, 1.75]
            if is_sink:
                k_beats = [0.0, 1.0]
            for kb in k_beats:
                _place(drums, kick, t0 + kb, 1.05 if is_drop else 0.88)
                sc_times.append(t0 + kb)

            # 808 pattern matching kicks + aggressive slide on bar end
            _place(bass, _synth_808(root_hz, 0.72, 3.2 if is_drop else 2.5), t0, gain_b)
            _place(bass, _synth_808(root_hz, 0.52, 3.0 if is_drop else 2.4), t0 + 1.0, gain_b * 0.92)
            if not is_sink:
                _place(bass, _synth_808(root_hz * 1.189, 0.38, 3.1, slide_to=next_hz), t0 + 1.5, gain_b * 0.85)

            # Memphis clap on beats 2 & 4 (0.5s and 1.5s)
            _place(drums, clap, t0 + 0.5, 0.95 if is_drop else 0.75, pan=0.05)
            _place(drums, clap, t0 + 1.5, 1.02 if is_drop else 0.78, pan=-0.05)

            # Rolling hi-hats (thinner on sink)
            if not is_sink:
                for i in range(8):
                    g_h = 0.38 if i % 2 == 0 else 0.24
                    _place(drums, hat_c, t0 + i * 0.25, g_h * (1.2 if is_drop else 0.9), pan=0.18 if i % 2 else -0.18)
                # Signature trap triplet roll before beat 4 on drop / groove_b
                if is_drop or mode == "groove_b":
                    for tr in range(3):
                        _place(drums, hat_c, t0 + 1.25 + tr * (0.25 / 3.0), 0.32, pan=0.25 - tr * 0.2)
                    _place(drums, hat_o, t0 + 0.75, 0.36, pan=-0.22)
            else:
                for i in (0, 2, 4):
                    _place(drums, hat_c, t0 + i * 0.25, 0.20, pan=0.12)

            if is_drop:
                _place(drums, crash, t0, 0.65, pan=0.0)
                _place(lead, chop_hey if bar_idx % 2 == 0 else chop_uh, t0 + 0.01, 0.56, pan=-0.16 if bar_idx % 2 == 0 else 0.16)
                _place(lead, chop_uh, t0 + 1.01, 0.42, pan=0.18)
            elif mode == "groove_b" and bar_idx % 2 == 1:
                _place(lead, chop_uh, t0 + 1.5, 0.34, pan=0.14)

            # Cowbell lead riff (octave-doubled during THE DROP!)
            step_base = (bar_idx % 2) * 8
            for s in range(8):
                note, vel = riff_8ths[step_base + s]
                if note is None:
                    continue
                hz = NOTE_HZ[note]
                pan_s = -0.22 if (s % 2 == 0) else 0.22
                _place(lead, _synth_cowbell(hz, 0.22, 3.6 if is_drop else 2.8), t0 + s * 0.25, vel * gain_l, pan=pan_s)
                if is_drop:
                    # Octave up screamer layer!
                    _place(lead, _synth_cowbell(hz * 2.0, 0.17, 3.2), t0 + s * 0.25, vel * gain_l * 0.44, pan=-pan_s)
            return

        if mode == "riser":
            # Bar 12: 22.0 -> 24.0s — escalating snare roll + noise riser + reverse cowbell + 0.5s SILENT GAP at 23.5s!
            # Snare roll 8ths (22.0-22.5) -> 16ths (22.5-23.0) -> 32nds (23.0-23.48)
            t_cur = t0
            while t_cur < T_PRE_DROP_GAP - 0.02:
                prog = (t_cur - t0) / (T_PRE_DROP_GAP - t0)
                step = 0.25 if prog < 0.33 else (0.125 if prog < 0.66 else 0.0625)
                _place(drums, clap, t_cur, 0.32 + 0.65 * prog, pan=math.sin(t_cur * 20.0) * 0.25)
                t_cur += step
            # White noise riser sweeping up to 23.48s
            rn = int((T_PRE_DROP_GAP - t0) * SR)
            rt = np.linspace(0.0, 1.0, rn, dtype=np.float32)
            rz = _butter(np.random.default_rng(77).standard_normal(rn).astype(np.float32), (600.0, 7500.0), "band", 2)
            rz *= (rt ** 2.4) * 0.68
            _place(lead, rz, t0, 1.0)
            # Reversed cowbell swell right before gap
            rc = _synth_cowbell(NOTE_HZ["F5"], 0.65, 2.8)[::-1].copy()
            _place(lead, rc, T_PRE_DROP_GAP - 0.65, 0.52)
            return

        if mode == "half_time":
            # Bars 17-18: heavy half-time! Kick on 0, massive sustained 808, clap on 1.0
            _place(drums, kick, t0, 0.98)
            sc_times.append(t0)
            _place(bass, _synth_808(root_hz, 1.65, 2.5), t0, 0.95)
            _place(drums, clap, t0 + 1.0, 0.85)
            step_base = (bar_idx % 2) * 8
            for s in (0, 2, 4, 6):
                note, vel = riff_8ths[step_base + s]
                if note:
                    _place(lead, _synth_cowbell(NOTE_HZ[note], 0.32, 2.5), t0 + s * 0.25, vel * 0.52, pan=-0.18 if s % 4 == 0 else 0.18)
            return

        if mode == "outro":
            # Bars 19-20: eerie solo cowbell fading out -> FINAL 808 + CLAP HIT at 39.5s (loop point!)
            if bar_idx == 18:
                for i, note in enumerate(("F5", "Ab5", "G5", "F5")):
                    _place(lead, _synth_cowbell(NOTE_HZ[note], 0.38, 2.1), t0 + i * 0.5, 0.30 * (1.0 - i * 0.12), pan=-0.15 if i % 2 == 0 else 0.15)
            else:
                # Bar 19: 38.0 -> 40.0
                _place(lead, _synth_cowbell(NOTE_HZ["C5"], 0.40, 2.1), t0 + 0.0, 0.22)
                # Final loop-matched brutal hit at 39.5s!
                _place(bass, _synth_808(NOTE_HZ["F1"], 0.50, drive=3.0), T_FINAL_HIT, 1.12)
                _place(drums, kick, T_FINAL_HIT, 1.08)
                _place(drums, clap, T_FINAL_HIT, 1.00)
                _place(drums, crash, T_FINAL_HIT, 0.52)
                _place(lead, chop_hey, T_FINAL_HIT + 0.01, 0.65)
                sc_times.append(T_FINAL_HIT)

    # Assemble all 20 bars
    _add_bar(0, "cold_hit")         # 0-2
    for b in range(1, 5):           # 2-10
        _add_bar(b, "groove_a")
    for b in range(5, 8):           # 10-16
        _add_bar(b, "groove_b")
    for b in range(8, 10):          # 16-20
        _add_bar(b, "sink")
    # Bar 10 (20-22): SILENCE DROPOUT (no music!)
    _add_bar(11, "riser")           # 22-24
    for b in range(12, 16):         # 24-32 MASSIVE DROP!
        _add_bar(b, "drop")
    for b in range(16, 18):         # 32-36 HALF-TIME
        _add_bar(b, "half_time")
    for b in range(18, 20):         # 36-40 OUTRO / LOOP
        _add_bar(b, "outro")

    # Wide lush stereo spread on cowbell lead + hats/rain while keeping kick/808 rock-solid mono!
    lead = _apply_stereo_delay(lead, delay_s=0.25, feedback=0.34, wet=0.34)
    # Subtle stereo Haas shimmer (~11ms offset) on lead for HUGE Drift Phonk width
    haas_n = int(0.011 * SR)
    lead_wide = lead.copy()
    lead_wide[haas_n:, 1] = 0.65 * lead[haas_n:, 1] + 0.35 * lead[:-haas_n, 0]
    lead = lead_wide

    # Dynamic sidechain ducking on bass + lead under every kick hit
    sc_env = np.ones(N_SAMPLES, dtype=np.float32)
    d_n = int(SR * 0.22)
    curve = 1.0 - 0.62 * np.exp(-np.arange(d_n, dtype=np.float32) / (SR * 0.055))
    for kt in sc_times:
        i0 = int(round(kt * SR))
        if 0 <= i0 < N_SAMPLES:
            n = min(d_n, N_SAMPLES - i0)
            sc_env[i0:i0 + n] = np.minimum(sc_env[i0:i0 + n], curve[:n])

    bass *= sc_env[:, None]
    lead *= (0.45 + 0.55 * sc_env[:, None])

    mix = drums * 0.92 + bass * 0.95 + lead * 0.88

    # Apply section filter automation matching the script EXACTLY:
    # 2-10s Groove A: low-pass ~2.1 kHz
    a0, a1 = int(2.0 * SR), int(10.0 * SR)
    mix[a0:a1] = _butter(mix[a0:a1], 2200.0, "low", 3)

    # 10-16s Groove B: filter opens to ~6.5 kHz
    b0, b1 = int(10.0 * SR), int(16.0 * SR)
    mix[b0:b1] = _butter(mix[b0:b1], 6500.0, "low", 2)

    # 16-20s Sink: dull muffled filter + slight tape slow-down feel!
    s0, s1 = int(16.0 * SR), int(20.0 * SR)
    mix[s0:s1] = _butter(mix[s0:s1], 1150.0, "low", 3) * np.linspace(1.0, 0.35, s1 - s0, dtype=np.float32)[:, None]

    # Enforce razor-clean dead silence on Bar 11 (20.0-22.0) and pre-drop gap (23.5-24.0)
    mix[int(20.0 * SR):int(22.0 * SR)] = 0.0
    mix[int(23.5 * SR):int(24.0 * SR)] = 0.0

    # Gentle bus glue on the whole phonk track (keep transient knock alive!)
    mix = _soft_clip(mix * 0.92, drive=1.22)
    return mix


# ---------------------------------------------------------------------------
# BUILD FRAME-SYNCED SFX STEM
# ---------------------------------------------------------------------------
def _sfx_whoosh(dur: float = 0.28, up: bool = True) -> np.ndarray:
    n = int(SR * dur)
    nz = _pink_noise(n, seed=101 if up else 102)
    t = np.linspace(0.0, 1.0, n, dtype=np.float32)
    env = np.maximum(0.0, np.sin(math.pi * t)) ** 1.4
    band = _butter(nz, (300.0, 2600.0) if up else (240.0, 1600.0), "band", 2)
    return band * env * 0.45


def _sfx_heartbeat() -> np.ndarray:
    n = int(SR * 0.65)
    t = np.arange(n, dtype=np.float32) / SR
    def _thump(delay):
        u = np.maximum(0.0, t - delay)
        m = (t >= delay).astype(np.float32)
        return np.sin(2.0 * math.pi * (56.0 + 22.0 * np.exp(-u * 25.0)) * u) * np.exp(-u * 13.0) * m
    return (_thump(0.0) * 1.0 + _thump(0.19) * 0.72).astype(np.float32) * 0.85


def _sfx_shatter() -> np.ndarray:
    n = int(SR * 0.95)
    rng = np.random.default_rng(505)
    t = np.arange(n, dtype=np.float32) / SR
    # Initial sharp glass burst + metallic tinkles
    burst = _butter(rng.standard_normal(n).astype(np.float32), (1800.0, 12000.0), "band", 3) * np.exp(-t * 9.0)
    tink = np.zeros(n, dtype=np.float32)
    for k in range(18):
        tk = rng.uniform(0.02, 0.55)
        f = rng.uniform(2200.0, 6800.0)
        i0 = int(tk * SR)
        m = min(int(0.14 * SR), n - i0)
        if m > 0:
            tu = np.arange(m, dtype=np.float32) / SR
            tink[i0:i0 + m] += np.sin(2.0 * math.pi * f * tu) * np.exp(-tu * 28.0) * rng.uniform(0.08, 0.25)
    thump = np.sin(2.0 * math.pi * 68.0 * t) * np.exp(-t * 14.0) * 0.55
    return _soft_clip((burst * 0.65 + tink * 0.9 + thump) * 1.2, drive=1.8).astype(np.float32)


def _sfx_chime(freqs=(1046.5, 1318.5, 1568.0), dur: float = 1.45) -> np.ndarray:
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float32) / SR
    out = np.zeros(n, dtype=np.float32)
    for i, f in enumerate(freqs):
        delay = i * 0.045
        u = np.maximum(0.0, t - delay)
        m = (t >= delay).astype(np.float32)
        out += np.sin(2.0 * math.pi * f * u) * np.exp(-u * 2.7) * m * 0.34
    return out


def _sfx_impact_boom(dur: float = 0.55) -> np.ndarray:
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float32) / SR
    f = 38.0 + 110.0 * np.exp(-t * 28.0)
    ph = 2.0 * math.pi * np.cumsum(f) / SR
    return _soft_clip(np.sin(ph) * np.exp(-t * 6.5) * 1.35, drive=2.1).astype(np.float32)


def build_sfx_stem() -> np.ndarray:
    sfx = np.zeros((N_SAMPLES, 2), dtype=np.float32)

    # S1 lane slam whoosh
    _place(sfx, _sfx_whoosh(0.28, True), 0.0, 0.65)

    # S2 habit beat micro-foley (short & crisp so it never steps on phonk!)
    rng = np.random.default_rng(222)
    for i, kind in enumerate(HABIT_SFX):
        ts = T_HABIT_START + i * 0.5
        if kind == "alarm":
            n = int(0.11 * SR)
            tu = np.arange(n, dtype=np.float32) / SR
            c = np.sin(2.0 * math.pi * 2400 * tu) * (np.sin(2.0 * math.pi * 28 * tu) > 0) * np.exp(-tu * 14) * 0.18
            _place(sfx, c, ts, 1.0, pan=-0.35)
        elif kind == "crunch":
            n = int(0.09 * SR)
            c = _butter(rng.standard_normal(n).astype(np.float32), (1600, 6200), "band", 2) * np.exp(-np.arange(n) / (0.025 * SR)) * 0.22
            _place(sfx, c, ts, 1.0, pan=0.35)
        elif kind == "page":
            _place(sfx, _sfx_whoosh(0.14, True), ts, 0.28, pan=-0.35)
        elif kind == "phone":
            n = int(0.12 * SR)
            tu = np.arange(n, dtype=np.float32) / SR
            c = np.sin(2.0 * math.pi * 175 * tu) * (0.5 + 0.5 * np.sin(2.0 * math.pi * 35 * tu)) * np.exp(-tu * 10) * 0.18
            _place(sfx, c, ts, 1.0, pan=0.38)
        elif kind == "water":
            n = int(0.12 * SR)
            tu = np.arange(n, dtype=np.float32) / SR
            c = np.sin(2.0 * math.pi * (420 + 680 * tu / 0.12) * tu) * np.exp(-tu * 18) * 0.15
            _place(sfx, c, ts, 1.0, pan=-0.32)
        else:
            n = int(0.07 * SR)
            c = _butter(rng.standard_normal(n).astype(np.float32), 1400, "low", 2) * np.exp(-np.arange(n) / (0.018 * SR)) * 0.22
            _place(sfx, c, ts, 1.0, pan=-0.2 if i % 2 == 0 else 0.2)

    # S3-S4 rain bed in LEFT channel (mono-safe blend)
    rain_len = int((20.4 - 9.9) * SR)
    rain_t = np.linspace(0.0, 1.0, rain_len, dtype=np.float32)
    rain_env = np.clip(rain_t / 0.12, 0.0, 1.0) * np.clip((1.0 - rain_t) / 0.16, 0.0, 1.0)
    rain_bed = _butter(_pink_noise(rain_len, seed=808), (1100.0, 6200.0), "band", 2) * rain_env * 0.18
    _place(sfx, rain_bed, 9.9, 1.0, pan=-0.45)

    # S3 muffled crowd laugh rhythm on beats 2 & 4 (11.5 - 15.5s)
    for lb in (11.5, 12.5, 13.5, 14.5, 15.5):
        for k in range(3):
            n = int(0.075 * SR)
            nz = _butter(rng.standard_normal(n).astype(np.float32), 680.0, "low", 2) * np.exp(-np.arange(n) / (0.025 * SR)) * 0.26
            _place(sfx, nz, lb + k * 0.11, 1.0, pan=0.38)

    # S5 Heartbeat inside SILENCE dropout!
    _place(sfx, _sfx_heartbeat(), T_HEARTBEAT - 0.08, 1.05, pan=0.0)

    # S6 QUIT button shatter!
    _place(sfx, _sfx_shatter(), T_SHATTER, 0.92, pan=0.12)

    # S7 MASSIVE DROP boom + slam impacts + wall climb grab claps + golden shimmer!
    _place(sfx, _sfx_impact_boom(0.75), T_DROP, 0.95)
    _place(sfx, _sfx_chime((523.25, 783.99, 1046.5, 1568.0), 1.6), T_DROP, 0.38)
    _place(sfx, _sfx_impact_boom(0.45), T_CLIMB_WALL, 0.62)
    _place(sfx, _sfx_impact_boom(0.50), T_DROP_SPLIT, 0.72)
    _place(sfx, _sfx_impact_boom(0.60), T_BREAKTHROUGH, 0.85)
    # Climb grab claps on beats (26.0 - 29.5s)
    for gt in np.arange(T_CLIMB_WALL, 29.7, 0.5):
        _place(sfx, _sfx_whoosh(0.16, True), float(gt), 0.34, pan=-0.12)

    # S8 slide whoosh, DAY 1 card chime, counter reset tick!
    _place(sfx, _sfx_whoosh(0.65, False), 32.7, 0.42)
    _place(sfx, _sfx_chime((1046.5, 1318.5, 1568.0, 2093.0), 1.75), T_CARD_HANDOVER, 0.55)
    _place(sfx, _sfx_chime((1568.0, 2093.0), 0.65), T_COUNTER_RESET, 0.42)

    return sfx


# ---------------------------------------------------------------------------
# BUILD VO STEM (3 ultra-crisp lines)
# ---------------------------------------------------------------------------
def build_vo_stem() -> np.ndarray:
    """Place PURE, UNDISTORTED ElevenLabs studio speech (zero clipping, zero phone bandpass!)."""
    vo = np.zeros((N_SAMPLES, 2), dtype=np.float32)

    for vid, t0, t1, _txt in VO_CUES:
        path = os.path.join(VO_DIR, f"{vid}.wav")
        if not os.path.exists(path):
            print(f"[WARN] Missing VO file: {path}")
            continue
        clip = _read_wav_mono(path)
        slot = t1 - t0
        cur_dur = len(clip) / SR

        # Only apply ultra-gentle tempo trim if truly exceeding slot (keep pitch & humanity!)
        if cur_dur > slot + 0.08:
            ratio = min(1.18, cur_dur / max(0.3, slot))
            tmp_out = os.path.join(VO_DIR, f"{vid}_gentle_fit.wav")
            subprocess.run([
                "ffmpeg", "-y", "-v", "error", "-i", path,
                "-af", f"atempo={ratio:.3f}",
                "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", tmp_out,
            ], check=True)
            clip = _read_wav_mono(tmp_out)

        # Sub-rumble clean only (60 Hz) — preserves 100% of chest warmth & airy breath!
        clip = _butter(clip, 60.0, "high", 2).astype(np.float32)
        # Gentle 12ms fade-in/out so zero clicks
        fi = min(int(0.012 * SR), len(clip) // 4)
        fo = min(int(0.045 * SR), len(clip) // 4)
        clip[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)
        clip[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)

        # RMS-aware clean level normalization (zero waveshaper distortion!)
        rms = float(np.sqrt(np.mean(clip ** 2) + 1e-12))
        target_rms = 0.22 if vid == "vo2" else 0.26
        gain = min(0.88 / (float(np.max(np.abs(clip))) + 1e-6), target_rms / max(rms, 1e-6))
        clip = clip * gain

        # Tiny lush studio room reflection (~8% wet) on vo2 ONLY for cinematic intimacy in silence
        if vid == "vo2":
            _place(vo, clip, t0, 1.0, pan=0.0)
            # Soft subtle room tail
            tail_n = int(0.085 * SR)
            tail = _butter(clip, 3800.0, "low", 2) * 0.075
            _place(vo, tail, t0 + 0.085, 1.0, pan=-0.12)
            _place(vo, tail, t0 + 0.115, 0.85, pan=0.12)
        else:
            _place(vo, clip, t0, 1.0, pan=0.0)

        print(f"Placed PURE ElevenLabs {vid} at {t0:.2f}s (dur={len(clip)/SR:.3f}s, rms_g={gain:.2f}x)")

    return vo


# ---------------------------------------------------------------------------
# TWO-PASS LINEAR LOUDNORM MASTERING (-14.0 LUFS, TP <= -1.5 dBTP)
# ---------------------------------------------------------------------------
def loudnorm_two_pass(in_wav: str, out_wav: str, target_i: float = -14.0, target_tp: float = -1.5, target_lra: float = 9.0) -> None:
    cmd1 = [
        "ffmpeg", "-y", "-hide_banner", "-i", in_wav,
        "-af", f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:print_format=json",
        "-f", "null", "-",
    ]
    res = subprocess.run(cmd1, capture_output=True, text=True, check=True)
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", res.stderr, re.S)
    if not m:
        raise RuntimeError(f"Could not parse loudnorm pass-1 JSON:\n{res.stderr[-600:]}")
    stats = json.loads(m.group(0))
    print("Pass 1 loudness:", {k: stats[k] for k in ("input_i", "input_tp", "input_lra", "target_offset")})

    af2 = (
        f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:linear=true"
        f":measured_I={stats['input_i']}:measured_TP={stats['input_tp']}"
        f":measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}"
        f":offset={stats['target_offset']}"
    )
    cmd2 = [
        "ffmpeg", "-y", "-v", "error", "-i", in_wav,
        "-af", af2,
        "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le",
        out_wav,
    ]
    subprocess.run(cmd2, check=True)
    print(f"Mastered audio -> {out_wav}")


def main() -> None:
    print("Synthesizing 120 BPM Drift Phonk soundtrack...")
    music = build_music_stem()
    print("Synthesizing frame-synced SFX stem...")
    sfx = build_sfx_stem()
    print("Placing & EQing voiceover stem...")
    vo = build_vo_stem()

    # Keep mono-compatible WIDE stereo correlation (+0.55 .. +0.82)
    def _ms_tighten(buf: np.ndarray, side_gain: float = 1.0) -> np.ndarray:
        mid = 0.5 * (buf[:, 0] + buf[:, 1])
        side = 0.5 * (buf[:, 0] - buf[:, 1]) * side_gain
        return np.column_stack([mid + side, mid - side]).astype(np.float32)

    music = _ms_tighten(music, 1.45)
    sfx = _ms_tighten(sfx, 1.35)

    # Smooth generous music ducking under VO1 and VO3 so speech sits crystal-clear on top!
    duck = np.ones(N_SAMPLES, dtype=np.float32)
    for vid, t0, t1, _ in VO_CUES:
        if vid == "vo2":
            continue
        i0 = max(0, int((t0 - 0.12) * SR))
        i1 = min(N_SAMPLES, int((t1 + 0.16) * SR))
        fade = int(0.14 * SR)
        depth = 0.36
        env = np.full(i1 - i0, depth, dtype=np.float32)
        if len(env) > 2 * fade:
            env[:fade] = np.linspace(1.0, depth, fade)
            env[-fade:] = np.linspace(depth, 1.0, fade)
        duck[i0:i1] = np.minimum(duck[i0:i1], env)

    # IMPORTANT: Apply soft-clip ONLY to music + SFX bed — keep ElevenLabs VO 100% pure & natural!
    bed = music * duck[:, None] * 0.90 + sfx * 0.80
    bed[int(24.0 * SR):int(32.0 * SR)] *= 1.32
    bed = _soft_clip(bed, drive=1.18) * 0.56

    raw_mix = bed + vo * 0.62
    assert np.isfinite(raw_mix).all(), "Non-finite samples detected in raw_mix!"

    # Save stems for creator flexibility (e.g., posting with trending TikTok sound)
    _write_wav_stereo(os.path.join(OUT_DIR, "music_stem.wav"), music * 0.85)
    _write_wav_stereo(os.path.join(OUT_DIR, "sfx_stem.wav"), sfx * 0.85)
    _write_wav_stereo(os.path.join(OUT_DIR, "vo_stem.wav"), vo * 0.92)
    raw_path = os.path.join(OUT_DIR, "sound_raw.wav")
    master_path = os.path.join(OUT_DIR, "sound_master.wav")
    _write_wav_stereo(raw_path, raw_mix)

    loudnorm_two_pass(raw_path, master_path, target_i=-14.0, target_tp=-1.5, target_lra=9.5)

    # Lossless mux if silent MP4 exists
    silent_mp4 = os.path.join(OUT_DIR, "one_percent_silent.mp4")
    final_mp4 = os.path.join(OUT_DIR, "one_percent_final.mp4")
    # Skip auto-mux during parallel render (mux explicitly after render exits)
    if os.getenv("SKIP_MUX") != "1" and os.path.exists(silent_mp4):
        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-i", silent_mp4, "-i", master_path,
            "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", str(SR),
            "-shortest", "-movflags", "+faststart",
            final_mp4,
        ]
        subprocess.run(cmd, check=True)
        print(f"Muxed final video -> {final_mp4} ({os.path.getsize(final_mp4)/1048576:.2f} MB)")


if __name__ == "__main__":
    main()
