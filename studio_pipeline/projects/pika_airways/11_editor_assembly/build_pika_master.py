"""
Pika Airways — Master Audio Mixer, Two-Pass Loudnorm (-14 LUFS / -1.0 dBTP),
& Lossless 60 FPS MP4 Muxer.

Honors user preference:
- Realistic, natural, subtle SFX tucked cleanly beneath authoritative male narrator (Brian).
- Sidechain-ducked ambience (-6 dB under VO) with 0.5s crossfades between cruise & Beat 4 storm.
- Word-accurate VO placement locked to baked captions inside pika_airways_final_60fps_silent.mp4.
"""

from __future__ import annotations

import json
import math
import subprocess
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, sosfilt

ROOT = Path(__file__).resolve().parent.parent
IN_VID = ROOT / "input" / "pika_airways_final_60fps_silent.mp4"
VO_DIR = ROOT / "04_voiceover" / "audio_vo"
SFX_DIR = ROOT / "05_sound_effects" / "audio_sfx"
MUS_PATH = ROOT / "08_music" / "audio_music" / "pika_music_115bpm.wav"
ASM_DIR = ROOT / "11_editor_assembly"
FINAL_DIR = ROOT / "assets_final"
ASM_DIR.mkdir(parents=True, exist_ok=True)
FINAL_DIR.mkdir(parents=True, exist_ok=True)

SR = 48000
DUR = 61.45
N = int(round(DUR * SR))


def read_wav_float(path: Path) -> np.ndarray:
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
        new_n = int(len(arr) * SR / sr)
        xs = np.linspace(0, len(arr) - 1, new_n)
        arr = np.stack([np.interp(xs, np.arange(len(arr)), arr[:, ch]) for ch in range(2)], axis=1)
    return arr


def time_stretch_ffmpeg(src: Path, dst: Path, ratio: float) -> Path:
    if abs(ratio - 1.0) < 0.008:
        return src
    subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(src),
            "-af", f"atempo={ratio:.4f}",
            "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s24le",
            str(dst),
        ],
        check=True,
    )
    return dst


def trim_lead_sil(arr: np.ndarray, db: float = -40.0) -> np.ndarray:
    pk = float(np.max(np.abs(arr)))
    if pk < 1e-6:
        return arr
    thr = pk * (10.0 ** (db / 20.0))
    idx = np.where(np.max(np.abs(arr), axis=1) > thr)[0]
    if len(idx) == 0:
        return arr
    return arr[max(0, int(idx[0]) - int(0.006 * SR)) :]


def norm_peak(arr: np.ndarray, target: float = 0.85) -> np.ndarray:
    pk = float(np.max(np.abs(arr)))
    return arr * (target / pk) if pk > 1e-6 else arr


def fade_io(arr: np.ndarray, fi_ms: float = 12.0, fo_ms: float = 55.0) -> np.ndarray:
    out = arr.copy()
    fi = min(len(out), int(fi_ms / 1000.0 * SR))
    fo = min(len(out), int(fo_ms / 1000.0 * SR))
    if fi > 0:
        out[:fi] *= np.linspace(0.0, 1.0, fi)[:, None]
    if fo > 0:
        out[-fo:] *= np.linspace(1.0, 0.0, fo)[:, None]
    return out


def place(buf: np.ndarray, seg: np.ndarray, ts: float, gain: float = 1.0) -> None:
    s0 = int(round(ts * SR))
    if s0 >= len(buf):
        return
    if s0 < 0:
        seg = seg[-s0:]
        s0 = 0
    end = min(len(buf), s0 + len(seg))
    if end > s0:
        buf[s0:end] += seg[: end - s0] * gain


def loop_fill(buf: np.ndarray, seg: np.ndarray, t0: float, t1: float, gain: float, fi_s: float = 0.5, fo_s: float = 0.5) -> None:
    s0, s1 = int(t0 * SR), min(len(buf), int(t1 * SR))
    need = s1 - s0
    if need <= 0:
        return
    reps = int(math.ceil(need / len(seg)))
    tiled = np.tile(seg, (reps, 1))[:need].copy()
    fi = min(need, int(fi_s * SR))
    fo = min(need, int(fo_s * SR))
    if fi > 0:
        tiled[:fi] *= np.linspace(0.0, 1.0, fi)[:, None]
    if fo > 0:
        tiled[-fo:] *= np.linspace(1.0, 0.0, fo)[:, None]
    buf[s0:s1] += tiled * gain


def db_to_lin(db: float) -> float:
    return 10.0 ** (db / 20.0)


def main() -> None:
    # ------------------------------------------------------------------
    # 1. VOICEOVER BUS (lead track, word-locked to baked captions!)
    # ------------------------------------------------------------------
    vo_bus = np.zeros((N, 2), dtype=np.float32)

    # Slight clean atempo only where raw beat slightly exceeds its window (<= 1.04x, completely natural!)
    vo_b1 = read_wav_float(VO_DIR / "VO-B1.wav")
    vo_b2 = read_wav_float(time_stretch_ffmpeg(VO_DIR / "VO-B2.wav", VO_DIR / "VO-B2_fit.wav", 1.032))
    vo_b3 = read_wav_float(time_stretch_ffmpeg(VO_DIR / "VO-B3.wav", VO_DIR / "VO-B3_fit.wav", 1.028))
    vo_b4 = read_wav_float(VO_DIR / "VO-B4.wav")
    vo_b5 = read_wav_float(VO_DIR / "VO-B5.wav")
    vo_b6 = read_wav_float(time_stretch_ffmpeg(VO_DIR / "VO-B6.wav", VO_DIR / "VO-B6_fit.wav", 1.034))

    place(vo_bus, fade_io(vo_b1, 10, 40), 0.12, gain=1.0)
    place(vo_bus, fade_io(vo_b2, 10, 40), 7.34, gain=1.0)
    place(vo_bus, fade_io(vo_b3, 10, 40), 16.31, gain=1.0)

    # Surgical caption-locked split of VO-B4 using ElevenLabs /with-timestamps:
    # Part A (0.00-5.95s): "It doesn't snap on flight one. ... every landing deflates." -> 28.95s
    # Part B (5.95-8.78s): "After a thousand cycles, a tiny crack forms..." -> 36.35s (ends 39.18s -> crisp 0.35s breath before 39.53s roof rip!)
    # Part C (8.78-10.17s): "and rips the roof open." -> 39.92s (lands RIGHT on 40.60s "forms—and rips" & 41.3s "roof open"!)
    s_a, s_b = int(5.95 * SR), int(8.78 * SR)
    place(vo_bus, fade_io(vo_b4[:s_a], 10, 35), 28.95, gain=1.0)
    place(vo_bus, fade_io(vo_b4[s_a:s_b], 25, 45), 36.35, gain=1.0)
    place(vo_bus, fade_io(vo_b4[s_b:], 20, 45), 39.92, gain=1.0)

    place(vo_bus, fade_io(vo_b5, 10, 45), 41.89, gain=1.0)
    place(vo_bus, fade_io(vo_b6, 10, 50), 51.57, gain=1.0)

    # Gentle soft-knee tame on occasional VO plosives so loudnorm runs TRUE LINEAR with natural LRA!
    vo_bus = norm_peak(vo_bus, 0.80)
    vo_bus = np.tanh(vo_bus * 1.18) / math.tanh(1.18) * 0.72

    # Compute smooth sidechain envelope from VO RMS (for -6 dB ambience ducking!)
    vo_mono = np.abs(vo_bus[:, 0])
    vo_env = uniform_filter1d(vo_mono, size=int(0.18 * SR))
    vo_active = np.clip((vo_env - 0.015) / 0.045, 0.0, 1.0)
    vo_active = uniform_filter1d(vo_active, size=int(0.24 * SR))
    amb_duck = 1.0 - 0.50 * vo_active  # -6.0 dB duck whenever narrator speaks!
    mus_duck = 1.0 - 0.35 * vo_active  # gentle breathing under VO

    # ------------------------------------------------------------------
    # 2. AMBIENT BEDS (natural cabin sky hum + Beat 4 storm w/ 0.5s xfades)
    # ------------------------------------------------------------------
    amb_bus = np.zeros((N, 2), dtype=np.float32)
    amb_cruise = norm_peak(read_wav_float(SFX_DIR / "AMB-CRUISE.wav"), 0.70)
    amb_storm = norm_peak(read_wav_float(SFX_DIR / "AMB-STORM.wav"), 0.72)

    # Gentle LPF so ambient beds never crowd speech intelligibility
    sos_amb = butter(2, 3200, btype="low", fs=SR, output="sos")
    amb_cruise = sosfilt(sos_amb, amb_cruise, axis=0).astype(np.float32)
    amb_storm = sosfilt(sos_amb, amb_storm, axis=0).astype(np.float32)

    loop_fill(amb_bus, amb_cruise, 0.00, 29.00, db_to_lin(-23.0), fi_s=0.35, fo_s=0.55)
    loop_fill(amb_bus, amb_storm, 28.45, 41.95, db_to_lin(-19.5), fi_s=0.55, fo_s=0.45)
    loop_fill(amb_bus, amb_cruise, 41.45, 61.45, db_to_lin(-23.0), fi_s=0.45, fo_s=1.95)
    amb_bus *= amb_duck[:, None]

    # ------------------------------------------------------------------
    # 3. REALISTIC ELEVENLABS SFX (subtle, natural, never loud or cartoonish!)
    # ------------------------------------------------------------------
    sfx_bus = np.zeros((N, 2), dtype=np.float32)
    # Tuned natural documentary dB levels (respecting user request: realistic & not too loud!)
    sfx_plan = [
        # (asset_id, start_s, max_dur_s, gain_db, lpf_hz)
        ("SFX-01", 0.00, 3.0, -17.5, 4800),   # Smooth jetliner flyby
        ("SFX-02", 3.10, 1.0, -18.5, 4200),   # Subtle cutaway air/metal click
        ("SFX-03", 3.65, 2.0, -14.5, 6500),   # Realistic aluminum crack
        ("SFX-04", 7.90, 2.5, -20.5, 4500),   # Quiet analog odometer dial tick
        ("SFX-05", 10.75, 4.0, -16.5, 4200),  # Cabin pressurization & subtle hull expansion
        ("SFX-06", 11.24, 1.5, -17.0, 6200),  # Realistic aluminum soda can fizz/tighten
        ("SFX-07", 16.20, 5.0, -21.0, 3200),  # Gentle laminar airflow hum
        ("SFX-08", 19.85, 4.0, -16.5, 5800),  # Rising aluminum strain resonance
        ("SFX-09", 21.69, 1.5, -16.5, 6500),  # Close-mic stiff paper notch tear
        ("SFX-10", 24.29, 1.0, -14.5, 3800),  # Understated documentary sub-thud for 2X+
        ("SFX-11", 30.20, 7.3, -17.0, 4200),  # Cyclic fuselage flexing creak/groan
        ("SFX-12", 37.60, 2.0, -14.5, 6800),  # Rapid aluminum fatigue crack escalation
        ("SFX-13", 39.53, 2.5, -8.5, 7800),   # PEAK realistic roof rip & decompression blast!
        ("SFX-14", 41.63, 0.8, -15.5, 5200),  # Subtle analog tape rewind zip
        ("SFX-15", 42.25, 0.8, -18.5, 4800),  # Mechanical window latch release
        ("SFX-16", 42.55, 1.5, -14.5, 5600),  # Precision oval gasket seal click
        ("SFX-17", 43.80, 6.0, -19.5, 4200),  # Silky airflow gliding around oval curve
        ("SFX-18", 52.35, 0.7, -19.0, 5500),  # Very subtle glass highlight ping (cabin door)
        ("SFX-19", 53.55, 0.7, -19.0, 5800),  # Slightly higher glass highlight ping (cargo hatch)
        ("SFX-20", 58.50, 2.95, -16.0, 3200), # Restrained closing sub swell resolve
    ]
    for aid, ts, max_d, gdb, lpf in sfx_plan:
        wp = SFX_DIR / f"{aid}.wav"
        if not wp.exists():
            print(f"  [WARN] Missing {aid}")
            continue
        seg = norm_peak(trim_lead_sil(read_wav_float(wp)), 0.88)
        if len(seg) > int(max_d * SR):
            seg = seg[: int(max_d * SR)]
        sos = butter(2, lpf, btype="low", fs=SR, output="sos")
        seg = sosfilt(sos, seg, axis=0).astype(np.float32)
        seg = fade_io(seg, 12.0, min(140.0, len(seg) / SR * 1000.0 * 0.25))
        # Subtle soft ducking on non-peak SFX under VO so narrator always stays effortless to hear
        if aid != "SFX-13":
            s0 = int(round(ts * SR))
            s1 = min(N, s0 + len(seg))
            if s1 > s0:
                seg[: s1 - s0] *= (1.0 - 0.18 * vo_active[s0:s1])[:, None]
        place(sfx_bus, seg, ts, gain=db_to_lin(gdb))

    # ------------------------------------------------------------------
    # 4. SUBTLE 115 BPM TECH-CURIOSITY UNDERSCORE
    # ------------------------------------------------------------------
    mus_bus = read_wav_float(MUS_PATH)
    if len(mus_bus) < N:
        pad = np.zeros((N, 2), dtype=np.float32)
        pad[: len(mus_bus)] = mus_bus
        mus_bus = pad
    else:
        mus_bus = mus_bus[:N]
    mus_bus *= db_to_lin(-14.0) * mus_duck[:, None]

    # Sum all 4 balanced stems
    mix = vo_bus + sfx_bus + amb_bus + mus_bus
    # Ensure exact gentle clean fade at very tail 60.8 -> 61.45
    fo = int(0.65 * SR)
    mix[-fo:] *= np.linspace(1.0, 0.0, fo)[:, None]
    # Prevent pre-master clipping
    pk = float(np.max(np.abs(mix)))
    if pk > 0.94:
        mix *= 0.94 / pk

    pre_wav = ASM_DIR / "pika_airways_mix_pre.wav"
    master_wav = FINAL_DIR / "pika_airways_audio_master.wav"
    wavfile.write(str(pre_wav), SR, (mix * 2147483647.0).astype(np.int32))
    print(f"Pre-master mix saved: {pre_wav} (peak={float(np.max(np.abs(mix))):.3f})")

    # Two-pass linear loudnorm -> -14.0 LUFS / -1.2 dBTP (leaves 0.2 dB AAC safety margin!)
    p1 = subprocess.run(
        ["ffmpeg", "-y", "-hide_banner", "-i", str(pre_wav), "-af", "loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    )
    txt = p1.stderr
    stats = json.loads(txt[txt.rfind("{") : txt.rfind("}") + 1])
    print("Pass-1 Loudnorm:", json.dumps(stats))

    p2_af = (
        f"loudnorm=I=-14:TP=-1.2:LRA=11:linear=true:"
        f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
        f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']}"
    )
    subprocess.run(
        ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(pre_wav), "-af", p2_af, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s24le", str(master_wav)],
        check=True,
    )
    print(f"Master WAV saved: {master_wav}")

    # Lossless video-stream mux into final 60fps MP4!
    out_mp4 = FINAL_DIR / "pika_airways_final_60fps_with_audio.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(IN_VID),
            "-i", str(master_wav),
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy",
            "-c:a", "aac", "-b:a", "256k", "-ar", str(SR), "-ac", "2",
            "-shortest", "-movflags", "+faststart",
            str(out_mp4),
        ],
        check=True,
    )
    print(f"FINAL MUXED MP4: {out_mp4} ({out_mp4.stat().st_size / 1e6:.2f} MB)")


if __name__ == "__main__":
    main()
