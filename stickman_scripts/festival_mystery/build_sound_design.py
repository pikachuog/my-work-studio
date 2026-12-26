"""Haunting dark-mystery score + frame-synced SFX + PURE undistorted VO master
for 'THE FESTIVAL THAT STEALS CHILDREN'.

Reads `vo/manifest.json` directly so every hit, padlock CLACK, shutter click,
siren, and swell lands millisecond-accurately! Two-pass linear loudnorm -> -14.0 LUFS.
"""

import json
import math
import os
import re
import subprocess
import wave

import numpy as np
from scipy import signal

SR = 48000
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VO_DIR = os.path.join(BASE_DIR, "vo")
OUT_DIR = os.path.join(BASE_DIR, "out")
os.makedirs(OUT_DIR, exist_ok=True)

with open(os.path.join(VO_DIR, "manifest.json"), encoding="utf-8") as _f:
    MANIFEST = json.load(_f)

DURATION = float(MANIFEST["total_duration"])
N_SAMPLES = int(round(DURATION * SR))
SEGS = {s["id"]: s for s in MANIFEST["segments"]}


def _place(buf: np.ndarray, clip: np.ndarray, t_sec: float, gain: float = 1.0, pan: float = 0.0) -> None:
    i0 = int(round(t_sec * SR))
    if i0 >= buf.shape[0] or i0 + clip.shape[0] <= 0:
        return
    src0 = max(0, -i0)
    dst0 = max(0, i0)
    n = min(clip.shape[0] - src0, buf.shape[0] - dst0)
    if n <= 0:
        return
    if clip.ndim == 1:
        ang = (pan * 0.5 + 0.5) * (math.pi * 0.5)
        buf[dst0:dst0 + n, 0] += clip[src0:src0 + n] * math.cos(ang) * gain * 1.414
        buf[dst0:dst0 + n, 1] += clip[src0:src0 + n] * math.sin(ang) * gain * 1.414
    else:
        buf[dst0:dst0 + n] += clip[src0:src0 + n] * gain


def _butter(data: np.ndarray, cutoff, btype: str = "low", order: int = 3) -> np.ndarray:
    nyq = SR * 0.5
    wn = [max(20.0, min(nyq * 0.96, c)) / nyq for c in cutoff] if isinstance(cutoff, (tuple, list)) else max(20.0, min(nyq * 0.96, float(cutoff))) / nyq
    return signal.sosfilt(signal.butter(order, wn, btype=btype, output="sos"), data, axis=0)


def _read_wav_mono(path: str) -> np.ndarray:
    with wave.open(path, "rb") as wf:
        raw = wf.readframes(wf.getnframes())
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def _write_wav_stereo(path: str, buf: np.ndarray) -> None:
    pcm = (np.clip(buf, -0.999, 0.999) * 32767.0).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def _music_box_note(freq: float, dur: float = 1.6) -> np.ndarray:
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float32) / SR
    tone = np.sin(2 * math.pi * freq * t) + 0.32 * np.sin(2 * math.pi * freq * 2.0 * t) * np.exp(-t * 4.5) + 0.14 * np.sin(2 * math.pi * freq * 3.01 * t) * np.exp(-t * 7.5)
    return (tone * np.exp(-t * 2.4) * (1.0 - np.exp(-t * 600))).astype(np.float32) * 0.25


def _pad_chord(freqs, dur: float, warm: bool = False) -> np.ndarray:
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float32) / SR
    out = np.zeros(n, dtype=np.float32)
    for f in freqs:
        out += np.sin(2 * math.pi * f * t) + 0.18 * np.sin(2 * math.pi * (f * 1.003) * t)
        if warm:
            out += 0.12 * np.sin(2 * math.pi * (f * 2.0) * t)
    env = np.clip(t / 0.85, 0.0, 1.0) * np.clip((dur - t) / 0.9, 0.0, 1.0)
    return _butter(out / max(1, len(freqs)) * env, 950.0 if not warm else 1800.0, "low", 2).astype(np.float32)


def _padlock_clack() -> np.ndarray:
    """Heavy metallic padlock snap + lock thump (LOCK! LOCK! LOCK!)."""
    n = int(SR * 0.32)
    rng = np.random.default_rng(17)
    t = np.arange(n, dtype=np.float32) / SR
    metal = (
        np.sin(2 * math.pi * 1680 * t) * np.exp(-t * 36)
        + np.sin(2 * math.pi * 2460 * t) * np.exp(-t * 42) * 0.7
        + _butter(rng.standard_normal(n).astype(np.float32), (1800, 7500), "band", 2) * np.exp(-t * 55) * 0.9
    )
    thump = np.sin(2 * math.pi * (95 * np.exp(-t * 18) + 42) * t) * np.exp(-t * 22) * 0.85
    return np.tanh((metal * 0.65 + thump) * 1.6).astype(np.float32) * 0.72


def _shutter() -> np.ndarray:
    n = int(SR * 0.14)
    nz = np.random.default_rng(91).standard_normal(n).astype(np.float32)
    t = np.arange(n, dtype=np.float32) / SR
    return _butter(nz * (np.exp(-t * 95) + np.exp(-np.maximum(0, t - 0.045) * 110) * 0.7), (1500, 8200), "band", 2).astype(np.float32) * 0.55


def _police_siren(dur: float = 3.6) -> np.ndarray:
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float32) / SR
    f = 680.0 + 260.0 * np.sin(2 * math.pi * 1.1 * t)
    ph = 2 * math.pi * np.cumsum(f) / SR
    s = _butter(signal.sawtooth(ph) * 0.14, (400, 2200), "band", 2)
    env = np.clip(t / 0.4, 0, 1) * np.clip((dur - t) / 0.5, 0, 1)
    return (s * env).astype(np.float32)


def _drum_hit(pitch=58.0, dur=0.35) -> np.ndarray:
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float32) / SR
    f = pitch + 85.0 * np.exp(-t * 28.0)
    ph = 2 * math.pi * np.cumsum(f) / SR
    return (np.sin(ph) * np.exp(-t * 8.5)).astype(np.float32) * 0.62


def _build_music_and_sfx():
    music = np.zeros((N_SAMPLES, 2), dtype=np.float32)
    sfx = np.zeros((N_SAMPLES, 2), dtype=np.float32)

    s1, s2, s3, s4, s5, s6 = (SEGS[k] for k in ("s01_open", "s02_rule", "s03_fest", "s04_morn", "s05_elder", "s06_enoch_no"))
    s7, s8, s9, s10, s11 = (SEGS[k] for k in ("s07_clue1", "s08_clue2", "s09_clue3_in", "s10_thompson", "s11_clue4"))
    s12, s13, s14, s15, s16 = (SEGS[k] for k in ("s12_trap", "s13_found", "s14_live", "s15_outro", "s16_moral"))

    # Eerie F-minor music-box theme (opening + clues + ending callback!)
    box_notes = [523.25, 622.25, 698.46, 830.61, 698.46, 622.25, 523.25, 415.30]
    for i, t_n in enumerate(np.arange(0.1, s3["start"], 0.95)):
        _place(music, _music_box_note(box_notes[i % len(box_notes)], 1.4), float(t_n), 0.36, pan=-0.22 if i % 2 else 0.22)
    # Dark thriller drone bed through Act 1-3
    _place(music, _pad_chord((87.31, 130.81, 103.83), s3["start"], False), 0.0, 0.26)

    # Festival Act (s03): warm, slightly uncanny folk rhythm
    for t_b in np.arange(s3["start"], s4["start"] - 0.3, 0.52):
        _place(music, _drum_hit(74.0, 0.24), float(t_b), 0.28)
    _place(music, _pad_chord((174.61, 207.65, 261.63), s4["start"] - s3["start"], True), s3["start"], 0.22)

    # Morning grief (s04-s06): mournful sparse minor pad
    _place(music, _pad_chord((77.78, 116.54, 155.56), s7["start"] - s4["start"], False), s4["start"], 0.28)

    # Investigation ticking pulse + dark bass (s07-s11)
    for idx_t, tt in enumerate(np.arange(s7["start"], s12["start"], 0.50)):
        _place(music, _drum_hit(52.0 if idx_t % 4 == 0 else 110.0, 0.14), float(tt), 0.18 if idx_t % 2 else 0.30, pan=0.14 if idx_t % 2 else -0.14)
    _place(music, _pad_chord((65.41, 98.0, 123.47), s12["start"] - s7["start"], False), s7["start"], 0.26)

    # Climax chase & reveal (s12-s13): pounding thriller drums!
    for tt in np.arange(s12["start"], s14["start"], 0.36):
        _place(music, _drum_hit(48.0, 0.26), float(tt), 0.48)
    _place(music, _pad_chord((87.31, 103.83, 130.81, 164.81), s14["start"] - s12["start"], False), s12["start"], 0.32)

    # Resolution & dawn reunion (s14): uplifting major resolution chord!
    reunion_t = s14["start"] + 0.56 * s14["dur"]
    _place(music, _pad_chord((130.81, 164.81, 196.0, 261.63), s15["start"] - reunion_t + 0.4, True), reunion_t, 0.34)

    # Final eerie music-box callback (s15-s16)
    for i, t_n in enumerate(np.arange(s15["start"], DURATION - 0.5, 1.05)):
        _place(music, _music_box_note(box_notes[i % 4], 1.5), float(t_n), 0.30, pan=0.2 if i % 2 else -0.2)
    _place(music, _pad_chord((130.81, 196.0, 261.63), DURATION - s16["start"], True), s16["start"], 0.24)

    # --- FRAME-SYNCED SFX ---
    # Triple padlock CLACKs on Opening & Closing LOCK LOCK LOCK!
    clack = _padlock_clack()
    for base_t in (s1["end"] - 1.55, s15["end"] - 1.55):
        for k in range(3):
            _place(sfx, clack, base_t + k * 0.58, 0.92, pan=(k - 1) * 0.22)

    # Clue 1 camera shutters (x3)
    sh = _shutter()
    for k in range(3):
        _place(sfx, sh, s7["start"] + 0.4 + k * 1.45, 0.72, pan=(k - 1) * 0.3)

    # Clue 2 page flip rustle
    rng = np.random.default_rng(33)
    pf = _butter(rng.standard_normal(int(0.22 * SR)).astype(np.float32), (900, 5200), "band", 2) * np.linspace(0, 1, int(0.22 * SR), dtype=np.float32)[::-1]
    _place(sfx, pf, s8["start"] + 0.4, 0.42)

    # Clue 4 trapdoor creak/thud
    _place(sfx, _drum_hit(42.0, 0.55), s11["start"] + 2.2, 0.85)

    # Police siren during arrest!
    _place(sfx, _police_siren(3.8), s14["start"] + 0.2, 0.42, pan=0.18)

    # Reunion hopeful chime
    for i, f in enumerate((523.25, 659.25, 783.99, 1046.5)):
        _place(sfx, _music_box_note(f, 1.9), reunion_t + i * 0.14, 0.45)

    return music, sfx


def _build_pure_vo() -> tuple:
    """PURE undistorted voiceover — zero clipping, zero bandpass!"""
    vo = np.zeros((N_SAMPLES, 2), dtype=np.float32)
    duck = np.ones(N_SAMPLES, dtype=np.float32)

    for seg in MANIFEST["segments"]:
        path = os.path.join(VO_DIR, seg["wav"])
        clip = _read_wav_mono(path)
        clip = _butter(clip, 60.0, "high", 2).astype(np.float32)
        fi, fo = min(int(0.012 * SR), len(clip) // 4), min(int(0.04 * SR), len(clip) // 4)
        clip[:fi] *= np.linspace(0, 1, fi, dtype=np.float32)
        clip[-fo:] *= np.linspace(1, 0, fo, dtype=np.float32)
        rms = float(np.sqrt(np.mean(clip ** 2) + 1e-12))
        gain = min(0.86 / (float(np.max(np.abs(clip))) + 1e-6), 0.20 / max(rms, 1e-6))
        clip *= gain
        _place(vo, clip, seg["start"], 1.0, pan=0.0)

        # Gentle bed ducking so every single spoken word stays crystal clear!
        i0 = max(0, int((seg["start"] - 0.12) * SR))
        i1 = min(N_SAMPLES, int((seg["end"] + 0.16) * SR))
        fade = int(0.14 * SR)
        env = np.full(i1 - i0, 0.34, dtype=np.float32)
        if len(env) > 2 * fade:
            env[:fade] = np.linspace(1.0, 0.34, fade)
            env[-fade:] = np.linspace(0.34, 1.0, fade)
        duck[i0:i1] = np.minimum(duck[i0:i1], env)

    return vo, duck


def loudnorm_two_pass(in_wav: str, out_wav: str) -> None:
    r1 = subprocess.run([
        "ffmpeg", "-y", "-hide_banner", "-i", in_wav,
        "-af", "loudnorm=I=-14.0:TP=-1.5:LRA=9.0:print_format=json", "-f", "null", "-"
    ], capture_output=True, text=True, check=True)
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r1.stderr, re.S)
    st = json.loads(m.group(0))
    print("Pass 1 loudness:", {k: st[k] for k in ("input_i", "input_tp", "input_lra")})
    af2 = (
        f"loudnorm=I=-14.0:TP=-1.5:LRA=9.0:linear=true"
        f":measured_I={st['input_i']}:measured_TP={st['input_tp']}"
        f":measured_LRA={st['input_lra']}:measured_thresh={st['input_thresh']}"
        f":offset={st['target_offset']}"
    )
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", in_wav, "-af", af2,
        "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", out_wav
    ], check=True)


def main() -> None:
    print(f"Building thriller score + SFX + pure VO ({DURATION:.2f}s)...")
    music, sfx = _build_music_and_sfx()
    vo, duck = _build_pure_vo()
    bed = np.tanh((music * duck[:, None] * 0.85 + sfx * 0.72) * 1.1) * 0.58
    raw = bed + vo * 0.86
    assert np.isfinite(raw).all(), "Non-finite samples!"

    raw_p = os.path.join(OUT_DIR, "sound_raw.wav")
    master_p = os.path.join(OUT_DIR, "sound_master.wav")
    _write_wav_stereo(os.path.join(OUT_DIR, "music_stem.wav"), music * 0.75)
    _write_wav_stereo(os.path.join(OUT_DIR, "sfx_stem.wav"), sfx * 0.75)
    _write_wav_stereo(os.path.join(OUT_DIR, "vo_stem.wav"), vo * 0.90)
    _write_wav_stereo(raw_p, raw)
    loudnorm_two_pass(raw_p, master_p)
    print(f"Mastered audio -> {master_p}")


if __name__ == "__main__":
    main()
