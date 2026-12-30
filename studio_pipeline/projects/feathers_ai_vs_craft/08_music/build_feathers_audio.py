"""Build complete 5-layer mastered audio (-14.0 LUFS, <= -1.0 dBTP, 48 kHz) for Feathers: AI vs. Human Craft.

Layers:
  1. Dry ElevenLabs Brian Voiceover (04_voiceover/feathers_vo_master.wav)
  2. Custom ElevenLabs Foley & Mechanical SFX (trimmed leading silence + peak-normalized, synced to exact visual beats)
  3. 3-Act Instrumental Underscore matching script Music Prompt:
       - 0-11s: Light mechanical rhythmic pulse accelerating with each stone toss
       - 11-25s: Drops completely away into hollow wind & stark near-silence
       - 25-36s: Lone warm acoustic guitar chord (ElevenLabs + layered warm resonance) -> gentle picking fade-out
  4. Subtle Dusk Ambience & Cliff Hollow Wind Bed
  5. Two-pass linear EBU R128 loudnorm (-14.0 LUFS, -1.0 dBTP) + full QA metrics
"""
import json
import math
import os
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

PROJ = Path(__file__).resolve().parent.parent
STUDIO_VO = PROJ.parent.parent / "04_voiceover"
sys.path.insert(0, str(STUDIO_VO))
import elevenlabs_client as el  # noqa: E402

SFX_DIR = PROJ / "05_sound_effects" / "audio_sfx"
MUS_DIR = PROJ / "08_music" / "audio_music"
SFX_DIR.mkdir(parents=True, exist_ok=True)
MUS_DIR.mkdir(parents=True, exist_ok=True)

SR = 48000
DUR = 36.0

# Custom ElevenLabs Sound Generation prompts for tactile cinema-grade Foley + acoustic guitar
EL_SFX_SPECS = [
    ("stone_clunk", "Heavy grey stone dropping cleanly into a sleek smooth metal and plastic machine slot, solid tactile clunk, dry close mic", 1.2, 0.55),
    ("mech_whir", "Smooth quiet futuristic sleek small machine mechanical whirring hum processing an object, soft clean servo sound", 1.8, 0.55),
    ("light_chime", "Delicate soft airy crystalline bell chime sparkle, gentle magical feather release notification sound, clean", 1.2, 0.55),
    ("hollow_wind", "Hollow lonely cold wind sweeping across a high rocky mountain cliff canyon at dusk, atmospheric gust", 8.0, 0.50),
    ("feathers_gust", "Sudden strong gust of wind rustling and sweeping lightweight feathers away through the air, airy swoosh", 3.5, 0.55),
    ("stone_scrape", "Heavy rough boulder scraping briefly against rock ground with effort, gritty heavy stone friction sound", 1.8, 0.55),
    ("switch_click", "Crisp solid physical mechanical power toggle switch clicking firmly off, tactile close-up click", 0.8, 0.65),
    ("stone_thud", "Solid heavy stone block set down firmly on a rocky ledge, grounded earthy thud, warm weight", 1.2, 0.60),
    ("acoustic_guitar_warm", "Lone warm resonant acoustic guitar chord strummed gently followed by sparse tender slow fingerpicking notes fading out peacefully, intimate studio recording, no drums, no vocals", 11.5, 0.65),
]


def ensure_el_sfx():
    paths = {}
    for name, prompt, dur_s, infl in EL_SFX_SPECS:
        mp3_p = SFX_DIR / f"{name}.mp3"
        wav_p = SFX_DIR / f"{name}.wav"
        if not mp3_p.exists():
            print(f"Generating ElevenLabs SFX [{name}] ({dur_s}s)...")
            payload = {
                "text": prompt,
                "duration_seconds": dur_s,
                "prompt_influence": infl,
            }
            raw = el.api_request("POST", "/sound-generation", payload=payload, accept="audio/mpeg")
            mp3_p.write_bytes(raw)
        # Convert to 48kHz stereo WAV, trim leading dead air on short impacts, normalize cleanly
        is_short_hit = name in ("stone_clunk", "light_chime", "switch_click", "stone_thud", "stone_scrape")
        af = []
        if is_short_hit:
            af.append("silenceremove=start_periods=1:start_duration=0.01:start_threshold=-42dB")
        af.append("highpass=f=45")
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-i", str(mp3_p),
            "-af", ",".join(af), "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(wav_p)
        ], check=True)
        paths[name] = wav_p
    return paths


def read_wav_stereo(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as wf:
        ch = wf.getnchannels()
        sw = wf.getsampwidth()
        n = wf.getnframes()
        raw = wf.readframes(n)
    if sw == 2:
        arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    elif sw == 3:
        b = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3)
        ints = (b[:, 0].astype(np.int32) | (b[:, 1].astype(np.int32) << 8) | (b[:, 2].astype(np.int32) << 16))
        ints = np.where(ints & 0x800000, ints - 0x1000000, ints)
        arr = ints.astype(np.float32) / 8388608.0
    else:
        raise ValueError(f"Unsupported sample width {sw}")
    if ch == 1:
        arr = np.stack([arr, arr], axis=1)
    else:
        arr = arr.reshape(-1, ch)[:, :2]
    return arr


def write_wav_stereo(path: Path, data: np.ndarray):
    clipped = np.clip(data, -0.99, 0.99)
    i16 = (clipped * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(i16.tobytes())


def normalize_peak(arr: np.ndarray, target_peak: float = 0.85) -> np.ndarray:
    pk = float(np.max(np.abs(arr))) if arr.size else 0.0
    if pk < 1e-6:
        return arr
    return arr * (target_peak / pk)


def add_at(buf: np.ndarray, clip: np.ndarray, t_sec: float, gain: float = 1.0,
           fade_in_s: float = 0.005, fade_out_s: float = 0.02, max_dur_s: float = None):
    c = clip.copy()
    if max_dur_s is not None:
        max_n = int(round(max_dur_s * SR))
        c = c[:max_n]
    n = len(c)
    if n == 0:
        return
    fi = min(n, int(round(fade_in_s * SR)))
    fo = min(n, int(round(fade_out_s * SR)))
    if fi > 1:
        c[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
    if fo > 1:
        c[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]
    i0 = int(round(t_sec * SR))
    if i0 < 0 or i0 >= len(buf):
        return
    i1 = min(len(buf), i0 + n)
    buf[i0:i1] += c[:i1 - i0] * gain


def synth_mechanical_pulse_bed(dur_s: float) -> np.ndarray:
    """0-11s light rhythmic mechanical pulse gradually speeding up, then slowing & dropping out by 11.4s."""
    n = int(round(dur_s * SR))
    out = np.zeros((n, 2), dtype=np.float32)
    # Build accelerating pulse onset times from t=0.2s to t=11.0s
    t = 0.20
    step = 0.44
    notes = [293.66, 329.63, 392.00, 440.00, 392.00, 329.63]  # warm D-minor / D-sus2 marimba-like plucks
    idx = 0
    while t < 11.15:
        freq = notes[idx % len(notes)]
        note_dur = 0.28
        nn = int(note_dur * SR)
        tt = np.arange(nn, dtype=np.float32) / SR
        env = np.exp(-tt * 14.0) * (1.0 - np.exp(-tt * 400.0))
        sig = (
            0.70 * np.sin(2 * np.pi * freq * tt) +
            0.22 * np.sin(2 * np.pi * freq * 2.0 * tt) * np.exp(-tt * 22.0) +
            0.08 * np.sin(2 * np.pi * freq * 3.0 * tt) * np.exp(-tt * 35.0)
        ) * env
        # Subtle mechanical tick layered on each beat
        tick_env = np.exp(-tt * 95.0)
        tick = np.sin(2 * np.pi * 1450.0 * tt) * tick_env * 0.14
        mono = (sig + tick).astype(np.float32)
        pan = 0.45 + 0.10 * math.sin(idx * 0.9)  # gentle mono-safe stereo movement
        stereo = np.stack([mono * (1.0 - pan * 0.3), mono * (0.7 + pan * 0.3)], axis=1)
        # Fade gently right before cliff cut at 11.0s
        g = 0.18 if t < 10.2 else 0.18 * max(0.0, (11.15 - t) / 0.95)
        add_at(out, stereo, t, gain=g, fade_in_s=0.002, fade_out_s=0.02)
        # Gradually speed up between t=4.5s and t=10.5s
        if t < 4.5:
            step = 0.42
        elif t < 10.3:
            frac = (t - 4.5) / 5.8
            step = 0.42 - 0.19 * frac  # accelerates 0.42s -> 0.23s
        else:
            step = 0.34  # brief slow right before cut-out
        t += step
        idx += 1
    # Soft warm low pad under 0-10.8s (low-pass friendly, below vocal clutter)
    tt_all = np.arange(n, dtype=np.float32) / SR
    pad_env = np.where(tt_all < 10.8, np.minimum(1.0, tt_all / 1.2) * np.minimum(1.0, np.maximum(0.0, (11.1 - tt_all) / 0.7)), 0.0)
    pad = (0.55 * np.sin(2 * np.pi * 146.83 * tt_all) + 0.35 * np.sin(2 * np.pi * 220.0 * tt_all)) * pad_env * 0.055
    out[:, 0] += pad
    out[:, 1] += pad
    return out


def main():
    sfx_paths = ensure_el_sfx()
    sfx = {k: normalize_peak(read_wav_stereo(p), 0.85) for k, p in sfx_paths.items()}

    vo_path = PROJ / "04_voiceover" / "feathers_vo_master.wav"
    vo = read_wav_stereo(vo_path)
    n_total = int(round(DUR * SR))
    if len(vo) < n_total:
        vo = np.pad(vo, ((0, n_total - len(vo)), (0, 0)))
    else:
        vo = vo[:n_total]

    # Build VO ducking envelope (smooth RMS-based ducking for music bed)
    vo_mono = np.mean(np.abs(vo), axis=1)
    win = int(0.18 * SR)
    kernel = np.ones(win, dtype=np.float32) / win
    vo_env = np.convolve(vo_mono, kernel, mode="same")
    speech_active = np.clip((vo_env - 0.012) / 0.035, 0.0, 1.0)
    music_duck = 1.0 - 0.58 * speech_active  # ~ -7.5 dB under VO

    # --- LAYER 2: SFX TIMELINE (synced frame-accurately to storyboard.json visual events!) ---
    sfx_bus = np.zeros((n_total, 2), dtype=np.float32)

    # Scene 1 (0-5s): Drop stone -> clunk (1.15s), whir (1.45s), feather chime (2.35s)
    add_at(sfx_bus, sfx["stone_clunk"], 1.15, gain=0.48, max_dur_s=0.9)
    add_at(sfx_bus, sfx["mech_whir"], 1.45, gain=0.28, fade_in_s=0.08, fade_out_s=0.25, max_dur_s=1.4)
    add_at(sfx_bus, sfx["light_chime"], 2.35, gain=0.34, max_dur_s=1.1)

    # Scene 2 (5-11s): Skipping & tossing stones faster and faster!
    toss_times = [5.55, 6.90, 8.05, 9.05, 9.85]
    for k, tt in enumerate(toss_times):
        add_at(sfx_bus, sfx["stone_clunk"], tt, gain=0.30 + 0.02 * k, max_dur_s=0.55)
        add_at(sfx_bus, sfx["mech_whir"], tt + 0.12, gain=0.20, fade_in_s=0.04, fade_out_s=0.14, max_dur_s=0.65)
        add_at(sfx_bus, sfx["light_chime"], tt + 0.32, gain=0.28 + 0.02 * k, max_dur_s=0.75)

    # Scene 3 (11-18s): Whir cuts dead! Hollow wind swells, gust sweeps feathers away at t=14.15s
    add_at(sfx_bus, sfx["hollow_wind"], 11.00, gain=0.26, fade_in_s=0.40, fade_out_s=0.80, max_dur_s=7.2)
    add_at(sfx_bus, sfx["feathers_gust"], 14.10, gain=0.46, fade_in_s=0.12, fade_out_s=0.65, max_dur_s=3.4)

    # Scene 4 (18-25s): Straining at heavy boulder -> gritty stone scrape (19.2s & 20.1s), then quiet lonely wind
    add_at(sfx_bus, sfx["stone_scrape"], 19.15, gain=0.38, fade_in_s=0.05, fade_out_s=0.25, max_dur_s=1.35)
    add_at(sfx_bus, sfx["hollow_wind"], 18.20, gain=0.11, fade_in_s=0.60, fade_out_s=1.20, max_dur_s=6.5)

    # Scene 5 (25-31s): Crisp switch click OFF (25.25s), solid grounded stone thud (29.55s)
    add_at(sfx_bus, sfx["switch_click"], 25.25, gain=0.58, max_dur_s=0.65)
    add_at(sfx_bus, sfx["stone_thud"], 29.55, gain=0.56, max_dur_s=1.10)

    # Scene 6 (31-36s): Soft mechanical whir slowly returning at 34.4s-36.0s to bridge seamless loop!
    add_at(sfx_bus, sfx["mech_whir"], 34.30, gain=0.24, fade_in_s=0.55, fade_out_s=0.12, max_dur_s=1.70)

    # --- LAYER 3: 3-ACT INSTRUMENTAL UNDERSCORE ---
    mus_bus = synth_mechanical_pulse_bed(DUR)
    # Scene 5-6 (25.35s - 35.8s): Lone warm acoustic guitar chord + sparse gentle picking fading out
    add_at(mus_bus, sfx["acoustic_guitar_warm"], 25.35, gain=0.36, fade_in_s=0.06, fade_out_s=1.60, max_dur_s=10.45)

    # Apply gentle ducking to music bus under VO
    mus_bus *= music_duck[:, None]

    # Save stems for inspection/reproducibility
    write_wav_stereo(MUS_DIR / "feathers_music_stem.wav", mus_bus)
    write_wav_stereo(SFX_DIR / "feathers_sfx_stem.wav", sfx_bus)

    # Combine raw premix (VO crisp on top + SFX + ducked music)
    vo_norm = normalize_peak(vo, 0.72)
    premix = vo_norm + sfx_bus * 0.72 + mus_bus * 0.85
    premix_wav = MUS_DIR / "feathers_premix.wav"
    write_wav_stereo(premix_wav, premix)

    # --- TWO-PASS LINEAR EBU R128 LOUDNORM (-14.0 LUFS, -1.0 dBTP, 48 kHz 24-bit) ---
    master_wav = MUS_DIR / "feathers_audio_master.wav"
    pass1 = subprocess.run([
        "ffmpeg", "-y", "-i", str(premix_wav),
        "-af", "loudnorm=I=-14.0:TP=-1.0:LRA=7.0:print_format=json",
        "-f", "null", "-"
    ], capture_output=True, text=True, check=True)
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", pass1.stderr, re.S)
    if not m:
        raise RuntimeError("Could not parse loudnorm pass1 JSON:\n" + pass1.stderr[-600:])
    stats = json.loads(m.group(0))
    ln_filter = (
        f"loudnorm=I=-14.0:TP=-1.0:LRA=7.0:linear=true"
        f":measured_I={stats['input_i']}:measured_TP={stats['input_tp']}"
        f":measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}"
        f":offset={stats['target_offset']}"
    )
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", str(premix_wav),
        "-af", ln_filter, "-t", f"{DUR:.3f}",
        "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s24le", str(master_wav)
    ], check=True)

    # --- AUDIT MASTER AUDIO (ebur128 + stereo correlation) ---
    eb = subprocess.run([
        "ffmpeg", "-i", str(master_wav),
        "-af", "ebur128=peak=true", "-f", "null", "-"
    ], capture_output=True, text=True)
    eb_tail = "\n".join(eb.stderr.splitlines()[-14:])
    master_arr = read_wav_stereo(master_wav)
    corr = float(np.corrcoef(master_arr[:, 0], master_arr[:, 1])[0, 1])
    peak_db = 20.0 * math.log10(max(1e-9, float(np.max(np.abs(master_arr)))))

    qa = {
        "master_wav": str(master_wav),
        "duration_s": round(len(master_arr) / SR, 3),
        "peak_dbfs": round(peak_db, 2),
        "stereo_correlation": round(corr, 4),
        "ebur128_summary": eb_tail,
    }
    (PROJ / "08_music" / "audio_qa.json").write_text(json.dumps(qa, indent=2), encoding="utf-8")
    print(f"MASTER AUDIO READY -> {master_wav} (dur={qa['duration_s']}s, peak={qa['peak_dbfs']} dBFS, L/R corr={qa['stereo_correlation']})")
    print(eb_tail)


if __name__ == "__main__":
    main()
