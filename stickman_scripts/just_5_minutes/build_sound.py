"""Wordless Cinema Sound Design & Mastering (-14.0 LUFS, <= -1.2 dBTP, 48 kHz) for 'JUST 5 MINUTES'.

ZERO VOICEOVER — 100% immersive cinema Foley, hypnotic ticking/scrolling, blackout silence,
swelling warm solo piano + sunrise strings, and final buzzing phone cliffhanger!
"""
from __future__ import annotations

import json
import math
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

from config import BASE_DIR, OUT_DIR, SFX_DIR, DURATION

STUDIO_VO = BASE_DIR.parent.parent / "studio_pipeline" / "04_voiceover"
sys.path.insert(0, str(STUDIO_VO))
import elevenlabs_client as el  # noqa: E402

SR = 48000
SFX_DIR.mkdir(parents=True, exist_ok=True)
OUT_DIR.mkdir(parents=True, exist_ok=True)

EL_SOUNDS = [
    ("notif_ping", "Crisp modern smartphone notification chime ping with subtle gentle phone vibration on wood desk, clean close mic", 1.2, 0.65),
    ("swipe_pop", "Soft hypnotic smartphone thumb swipe swoosh followed by tiny bright glassy dopamine pop chime", 0.8, 0.60),
    ("clock_tick", "Crisp analog wooden wall clock ticking sound in a quiet midnight bedroom, clean rhythmic", 3.5, 0.65),
    ("power_down", "Sudden smartphone battery dead electronic power down drop zap shutting off abruptly into silence, cinematic", 1.4, 0.65),
    ("phone_thud", "Solid smartphone placed firmly face down on a wooden desk, grounded warm tactile wooden thud", 0.9, 0.65),
    ("curtain_open", "Soft linen bedroom curtains drawn open swiftly letting morning sunlight in, airy fabric whoosh", 1.8, 0.60),
    ("phone_buzz_end", "Short double smartphone vibration buzz on a wooden table in a quiet morning room, crisp close mic", 1.4, 0.65),
    ("sunrise_piano", "Emotional warm solo acoustic piano chord progression with gentle swelling cinematic strings sunrise awakening, hopeful and moving, no drums, no vocals", 9.5, 0.68),
]


def ensure_sfx() -> dict[str, Path]:
    out = {}
    for name, prompt, dur_s, infl in EL_SOUNDS:
        mp3_p = SFX_DIR / f"{name}.mp3"
        wav_p = SFX_DIR / f"{name}.wav"
        if not mp3_p.exists():
            print(f"Generating ElevenLabs Sound [{name}] ({dur_s}s)...")
            raw = el.api_request(
                "POST", "/sound-generation",
                payload={"text": prompt, "duration_seconds": dur_s, "prompt_influence": infl},
                accept="audio/mpeg",
            )
            mp3_p.write_bytes(raw)
        af = ["highpass=f=38"]
        if name not in ("sunrise_piano", "clock_tick"):
            af.insert(0, "silenceremove=start_periods=1:start_duration=0.01:start_threshold=-42dB")
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-i", str(mp3_p),
            "-af", ",".join(af), "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(wav_p)
        ], check=True)
        out[name] = wav_p
    return out


def read_wav(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as wf:
        ch, sw, n = wf.getnchannels(), wf.getsampwidth(), wf.getnframes()
        raw = wf.readframes(n)
    arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    return np.stack([arr, arr], axis=1) if ch == 1 else arr.reshape(-1, ch)[:, :2]


def write_wav(path: Path, data: np.ndarray) -> None:
    i16 = (np.clip(data, -0.99, 0.99) * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes(i16.tobytes())


def norm_peak(a: np.ndarray, pk: float = 0.85) -> np.ndarray:
    m = float(np.max(np.abs(a))) if a.size else 0.0
    return a if m < 1e-6 else a * (pk / m)


def add_at(buf: np.ndarray, clip: np.ndarray, t_sec: float, gain: float = 1.0,
           fi: float = 0.005, fo: float = 0.025, max_dur: float | None = None) -> None:
    c = clip[:int(round(max_dur * SR))].copy() if max_dur else clip.copy()
    n = len(c)
    if n == 0:
        return
    n_fi, n_fo = min(n, int(round(fi * SR))), min(n, int(round(fo * SR)))
    if n_fi > 1:
        c[:n_fi] *= np.linspace(0.0, 1.0, n_fi, dtype=np.float32)[:, None]
    if n_fo > 1:
        c[-n_fo:] *= np.linspace(1.0, 0.0, n_fo, dtype=np.float32)[:, None]
    i0 = int(round(t_sec * SR))
    if 0 <= i0 < len(buf):
        i1 = min(len(buf), i0 + n)
        buf[i0:i1] += c[:i1 - i0] * gain


def synth_midnight_tension_bed(dur_s: float) -> np.ndarray:
    """Builds warm cozy night hum (0-4s) -> hypnotic dark pulsing sub-drone (4-17.5s) -> DEAD SILENCE (17.5-21.5s)!"""
    n = int(round(dur_s * SR))
    tt = np.arange(n, dtype=np.float32) / SR
    out = np.zeros((n, 2), dtype=np.float32)

    # Cozy warm low bedroom piano/pad undertone (0 - 4.0s)
    env1 = np.where(tt < 4.2, np.minimum(1.0, tt / 0.5) * np.minimum(1.0, np.maximum(0.0, (4.2 - tt) / 0.8)), 0.0)
    cozy = (0.55 * np.sin(2 * np.pi * 130.81 * tt) + 0.30 * np.sin(2 * np.pi * 196.00 * tt) + 0.15 * np.sin(2 * np.pi * 261.63 * tt)) * env1 * 0.11

    # Hypnotic dark tense drone + slow heartbeat pulse rising from 3.8s -> 17.52s, HARD CUT at blackout!
    u2 = np.clip((tt - 3.8) / 13.7, 0.0, 1.0)
    env2 = np.where((tt >= 3.8) & (tt < 17.55), np.minimum(1.0, (tt - 3.8) / 1.2) * (0.45 + 0.55 * u2), 0.0)
    # Slow hypnotic pulse synced with scroll drain
    pulse = 0.72 + 0.28 * np.sin(2 * np.pi * (1.2 + u2 * 1.4) * tt)
    drone = (
        0.62 * np.sin(2 * np.pi * 55.0 * tt) +
        0.28 * np.sin(2 * np.pi * 82.41 * tt) +
        0.16 * np.sin(2 * np.pi * 110.5 * tt)
    ) * env2 * pulse * 0.22

    # Heartbeat low thud as YOU battery nears critical red (12.5s - 17.3s)
    hb = np.zeros(n, dtype=np.float32)
    for bt in (13.0, 13.85, 14.70, 15.55, 16.35, 17.05):
        bn = int(0.32 * SR)
        t_loc = np.arange(bn, dtype=np.float32) / SR
        th = np.sin(2 * np.pi * (62.0 - 20.0 * t_loc) * t_loc) * np.exp(-t_loc * 16.0) * 0.34
        i0 = int(bt * SR)
        hb[i0:min(n, i0 + bn)] += th[:min(bn, n - i0)]

    # Soft lone warm ember harmonic chime at t=19.45s (breaking the stark blackout silence!)
    en = int(2.2 * SR)
    t_e = np.arange(en, dtype=np.float32) / SR
    ember = (0.7 * np.sin(2 * np.pi * 523.25 * t_e) + 0.3 * np.sin(2 * np.pi * 783.99 * t_e)) * np.exp(-t_e * 2.1) * (1.0 - np.exp(-t_e * 45.0)) * 0.16
    i_e = int(19.45 * SR)
    hb[i_e:min(n, i_e + en)] += ember[:min(en, n - i_e)]

    mono = cozy + drone + hb
    out[:, 0] = mono
    out[:, 1] = mono
    return out


def main() -> None:
    paths = ensure_sfx()
    s = {k: norm_peak(read_wav(p), 0.86) for k, p in paths.items()}

    n_total = int(round(DURATION * SR))
    mix = synth_midnight_tension_bed(DURATION)

    # Scene 1 (0-4s): Cozy clock tick + phone notification PING at 1.35s!
    add_at(mix, s["clock_tick"], 0.15, gain=0.16, fi=0.2, fo=0.3, max_dur=3.5)
    add_at(mix, s["notif_ping"], 1.35, gain=0.62, max_dur=1.15)

    # Scene 2 & 3 (4.0-17.4s): Hypnotic swipes + accelerating clock ticks!
    swipe_times = [4.35, 5.15, 5.95, 6.75, 7.50, 8.20, 8.90, 9.55, 10.20, 10.85,
                   11.50, 12.10, 12.65, 13.20, 13.75, 14.30, 14.85, 15.40, 15.95, 16.50]
    for idx, st in enumerate(swipe_times):
        add_at(mix, s["swipe_pop"], st, gain=0.26 + 0.008 * idx, max_dur=0.52)
    add_at(mix, s["clock_tick"], 4.6, gain=0.22, fi=0.15, fo=0.2, max_dur=3.4)
    add_at(mix, s["clock_tick"], 8.4, gain=0.26, fi=0.15, fo=0.2, max_dur=3.4)
    add_at(mix, s["clock_tick"], 12.2, gain=0.28, fi=0.15, fo=0.15, max_dur=3.4)

    # Scene 4 (17.55s): DEAD BATTERY POWER-DOWN ZAP -> STARK SILENCE!
    add_at(mix, s["power_down"], 17.52, gain=0.72, fi=0.003, fo=0.08, max_dur=1.25)

    # Scene 5 (21.5-27.2s): Emotional solo piano + swelling strings + wooden phone THUD + curtain WHOOSH!
    add_at(mix, s["sunrise_piano"], 21.45, gain=0.56, fi=0.35, fo=1.10, max_dur=8.50)
    add_at(mix, s["phone_thud"], 22.22, gain=0.68, max_dur=0.75)
    add_at(mix, s["curtain_open"], 24.42, gain=0.58, fi=0.04, fo=0.25, max_dur=1.65)

    # Scene 6 (27.75s): Goosebumps final face-down phone VIBRATION BUZZ!
    add_at(mix, s["phone_buzz_end"], 27.75, gain=0.64, fi=0.01, fo=0.12, max_dur=1.35)

    raw_wav = OUT_DIR / "just_5_minutes_raw.wav"
    master_wav = OUT_DIR / "just_5_minutes_master.wav"
    write_wav(raw_wav, mix)

    # Two-pass linear EBU R128 loudnorm (-14.0 LUFS, -1.4 dBTP headroom -> AAC stays <= -1.0 dBTP!)
    p1 = subprocess.run([
        "ffmpeg", "-y", "-i", str(raw_wav),
        "-af", "loudnorm=I=-14.0:TP=-1.4:LRA=7.0:print_format=json",
        "-f", "null", "-"
    ], capture_output=True, text=True, check=True)
    stats = json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p1.stderr, re.S).group(0))
    ln = (
        f"loudnorm=I=-14.0:TP=-1.4:LRA=7.0:linear=true"
        f":measured_I={stats['input_i']}:measured_TP={stats['input_tp']}"
        f":measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}"
        f":offset={stats['target_offset']}"
    )
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", str(raw_wav),
        "-af", ln, "-t", f"{DURATION:.3f}", "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s24le", str(master_wav)
    ], check=True)

    eb = subprocess.run(["ffmpeg", "-i", str(master_wav), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    print(f"SILENT CINEMA AUDIO MASTER READY -> {master_wav}")
    print("\n".join(eb.stderr.splitlines()[-12:]))


if __name__ == "__main__":
    main()
