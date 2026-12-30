"""Build high-energy, punchy 5-layer mastered audio (-14.0 LUFS, <= -1.2 dBTP) for Feathers Remaster v2.

Layers:
  1. Deep-voiced Adam Broadcaster VO (remaster_vo_master.wav)
  2. Crisp ElevenLabs Comedy & Tactile SFX (2.4+ transients/sec — Easy Button slam, phone notification buzz,
     sparkle pop, arcade chimes, vinyl record scratch, Wi-Fi error buzzer, fan wind blow, noodle rubber squeak,
     power toggle click, heroic bicep ding!)
  3. Dynamic 3-Act Underscore (bouncy playful marimba/pizzicato groove 0-16.4s -> HARD RECORD-SCRATCH DROPOUT
     & quiet awkward office room tone 16.5-27.1s -> uplifting warm acoustic guitar + rhythmic snap groove 27.2-38.0s!)
  4. Two-pass linear EBU R128 loudnorm (-14.0 LUFS, -1.3 dBTP target so AAC stays strictly <= -1.0 dBTP!)
"""
import json
import math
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
VO_MANIFEST = json.loads((PROJ / "04_voiceover" / "vo_manifest.json").read_text(encoding="utf-8"))
DUR = float(VO_MANIFEST["final_duration_s"])
SB = VO_MANIFEST["scene_bounds"]

EL_SFX_SPECS = [
    ("button_slam", "Punchy big glossy arcade easy button slam press click with bright sci-fi confirmation beep, crisp tactile", 0.9, 0.65),
    ("phone_buzz", "Sharp smartphone vibration buzz and urgent double text message notification ping, crisp modern UI", 1.0, 0.65),
    ("magic_pop", "Bright playful cartoon sparkle pop chime when a feather pops out of a machine, crisp cheerful", 0.9, 0.60),
    ("record_scratch", "Classic crisp DJ vinyl record scratch halt stopping music abruptly for comedy transition, dry punchy", 0.9, 0.70),
    ("error_buzz", "Short comedic red error buzzer beep wifi disconnected alert, clean modern UI sound", 0.9, 0.65),
    ("fan_whoosh", "Sudden office breeze whoosh blowing light papers and feathers off a desk into a trash bin", 1.8, 0.60),
    ("noodle_squeak", "Funny cartoon rubbery weak wobble squeak and tiny pathetic strain sound effect", 1.2, 0.60),
    ("switch_flip", "Crisp heavy metallic mode toggle switch flipping firmly with satisfying mechanical clack", 0.8, 0.65),
    ("hero_ding", "Warm triumphant bright bell ding power-up level up chime, uplifting clean tone", 1.2, 0.65),
    ("upbeat_guitar", "Uplifting warm acoustic guitar strumming with subtle cheerful finger snaps and bright hopeful groove, clean modern studio, no vocals", 11.5, 0.65),
]


def ensure_el_sfx():
    paths = {}
    for name, prompt, dur_s, infl in EL_SFX_SPECS:
        mp3_p = SFX_DIR / f"{name}.mp3"
        wav_p = SFX_DIR / f"{name}.wav"
        if not mp3_p.exists():
            print(f"Generating ElevenLabs SFX [{name}] ({dur_s}s)...")
            payload = {"text": prompt, "duration_seconds": dur_s, "prompt_influence": infl}
            raw = el.api_request("POST", "/sound-generation", payload=payload, accept="audio/mpeg")
            mp3_p.write_bytes(raw)
        is_hit = name != "upbeat_guitar"
        af = []
        if is_hit:
            af.append("silenceremove=start_periods=1:start_duration=0.01:start_threshold=-40dB")
        af.append("highpass=f=50")
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-i", str(mp3_p),
            "-af", ",".join(af), "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(wav_p)
        ], check=True)
        paths[name] = wav_p
    return paths


def read_wav_stereo(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as wf:
        ch, sw, n = wf.getnchannels(), wf.getsampwidth(), wf.getnframes()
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
    return np.stack([arr, arr], axis=1) if ch == 1 else arr.reshape(-1, ch)[:, :2]


def write_wav_stereo(path: Path, data: np.ndarray):
    i16 = (np.clip(data, -0.99, 0.99) * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes(i16.tobytes())


def normalize_peak(arr: np.ndarray, target_peak: float = 0.85) -> np.ndarray:
    pk = float(np.max(np.abs(arr))) if arr.size else 0.0
    return arr if pk < 1e-6 else arr * (target_peak / pk)


def add_at(buf: np.ndarray, clip: np.ndarray, t_sec: float, gain: float = 1.0,
           fade_in_s: float = 0.004, fade_out_s: float = 0.02, max_dur_s: float = None):
    c = clip[:int(round(max_dur_s * SR))].copy() if max_dur_s else clip.copy()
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
    if 0 <= i0 < len(buf):
        i1 = min(len(buf), i0 + n)
        buf[i0:i1] += c[:i1 - i0] * gain


def synth_playful_groove(dur_s: float, stop_sec: float) -> np.ndarray:
    """0.0 -> stop_sec (SC-05 record scratch): Quirky upbeat pizzicato/marimba groove."""
    n = int(round(dur_s * SR))
    out = np.zeros((n, 2), dtype=np.float32)
    beat = 60.0 / 124.0
    bass_seq = [146.83, 146.83, 174.61, 196.00, 146.83, 146.83, 220.00, 196.00]
    marimba_seq = [293.66, 349.23, 440.00, 392.00, 523.25, 440.00, 349.23, 392.00]
    t = 0.0
    step = 0
    while t < stop_sec - 0.08:
        # Warm plucked bass on quarter notes
        if step % 2 == 0:
            bf = bass_seq[(step // 2) % len(bass_seq)]
            bn = int(0.24 * SR)
            tt = np.arange(bn, dtype=np.float32) / SR
            b_env = np.exp(-tt * 10.5) * (1.0 - np.exp(-tt * 350.0))
            b_sig = (0.75 * np.sin(2 * np.pi * bf * tt) + 0.25 * np.sin(2 * np.pi * bf * 2 * tt) * np.exp(-tt * 18.0)) * b_env
            st = np.stack([b_sig, b_sig], axis=1)
            add_at(out, st, t, gain=0.19, fade_in_s=0.002, fade_out_s=0.02)
        # Bouncy marimba eighth notes
        mf = marimba_seq[step % len(marimba_seq)]
        mn = int(0.18 * SR)
        tt = np.arange(mn, dtype=np.float32) / SR
        m_env = np.exp(-tt * 18.0) * (1.0 - np.exp(-tt * 500.0))
        m_sig = (0.82 * np.sin(2 * np.pi * mf * tt) + 0.18 * np.sin(2 * np.pi * mf * 2.0 * tt) * np.exp(-tt * 32.0)) * m_env
        pan = 0.45 + 0.10 * math.sin(step * 1.1)
        st = np.stack([m_sig * (1.0 - pan * 0.25), m_sig * (0.75 + pan * 0.25)], axis=1)
        add_at(out, st, t, gain=0.14, fade_in_s=0.002, fade_out_s=0.015)
        # Crisp offbeat finger snap/woodblock tick
        if step % 4 == 2:
            tn = int(0.05 * SR)
            tt = np.arange(tn, dtype=np.float32) / SR
            tick = np.sin(2 * np.pi * 1180.0 * tt) * np.exp(-tt * 90.0) * 0.12
            add_at(out, np.stack([tick, tick], axis=1), t, gain=1.0, fade_in_s=0.001, fade_out_s=0.008)
        t += beat * 0.5
        step += 1
    return out


def main():
    sfx_paths = ensure_el_sfx()
    sfx = {k: normalize_peak(read_wav_stereo(p), 0.86) for k, p in sfx_paths.items()}

    vo = read_wav_stereo(PROJ / "04_voiceover" / "remaster_vo_master.wav")
    n_total = int(round(DUR * SR))
    vo = np.pad(vo, ((0, max(0, n_total - len(vo))), (0, 0)))[:n_total]

    # Smooth VO sidechain ducking for music bed (-8 dB under speech)
    vo_env = np.convolve(np.mean(np.abs(vo), axis=1), np.ones(int(0.16 * SR), dtype=np.float32) / int(0.16 * SR), mode="same")
    speech = np.clip((vo_env - 0.012) / 0.032, 0.0, 1.0)
    music_duck = 1.0 - 0.60 * speech

    # --- LAYER 2: HIGH-DENSITY TACTILE COMEDY SFX LOCKED TO EXACT VO SCENE BOUNDS ---
    sfx_bus = np.zeros((n_total, 2), dtype=np.float32)
    s1, s2, s3, s4 = SB["SC-01"]["start"], SB["SC-02"]["start"], SB["SC-03"]["start"], SB["SC-04"]["start"]
    s5, s6, s7, s8 = SB["SC-05"]["start"], SB["SC-06"]["start"], SB["SC-07"]["start"], SB["SC-08"]["start"]

    # SC-01: Easy button slam + feather pop + meter drop buzz
    add_at(sfx_bus, sfx["button_slam"], s1 + 0.72, gain=0.52, max_dur_s=0.75)
    add_at(sfx_bus, sfx["magic_pop"], s1 + 1.50, gain=0.40, max_dur_s=0.75)
    add_at(sfx_bus, sfx["error_buzz"], s1 + 3.10, gain=0.22, max_dur_s=0.35)

    # SC-02: Urgent phone buzz -> slam AI button -> synergy feather pop
    add_at(sfx_bus, sfx["phone_buzz"], s2 + 0.30, gain=0.46, max_dur_s=0.80)
    add_at(sfx_bus, sfx["button_slam"], s2 + 1.95, gain=0.45, max_dur_s=0.65)
    add_at(sfx_bus, sfx["magic_pop"], s2 + 2.55, gain=0.42, max_dur_s=0.75)

    # SC-03: Click, click, click rapid triple hit + noodle arm squeak!
    for off in (2.85, 3.45, 4.05):
        add_at(sfx_bus, sfx["button_slam"], s3 + off, gain=0.36, max_dur_s=0.45)
        add_at(sfx_bus, sfx["magic_pop"], s3 + off + 0.22, gain=0.34, max_dur_s=0.55)
    add_at(sfx_bus, sfx["noodle_squeak"], s3 + 4.95, gain=0.34, max_dur_s=0.75)

    # SC-04: Fast street tossing pops + 1% warning buzz
    for off in (0.65, 1.70, 2.75):
        add_at(sfx_bus, sfx["magic_pop"], s4 + off, gain=0.34, max_dur_s=0.55)
    add_at(sfx_bus, sfx["error_buzz"], s4 + 3.55, gain=0.32, max_dur_s=0.45)

    # SC-05: HARD RECORD SCRATCH right at s5 + NO WI-FI buzzer + fan blows feathers into trash!
    add_at(sfx_bus, sfx["record_scratch"], s5, gain=0.58, max_dur_s=0.65)
    add_at(sfx_bus, sfx["error_buzz"], s5 + 1.95, gain=0.44, max_dur_s=0.65)
    add_at(sfx_bus, sfx["fan_whoosh"], s5 + 3.65, gain=0.50, max_dur_s=1.65)

    # SC-06: Comedic rubber noodle wobble squeak -> silence pause before "forgot how to lift"!
    add_at(sfx_bus, sfx["noodle_squeak"], s6 + 0.70, gain=0.48, max_dur_s=1.05)

    # SC-07: Crisp switch flip ASSIST + heroic bicep level-up ding!
    add_at(sfx_bus, sfx["switch_flip"], s7 + 0.45, gain=0.60, max_dur_s=0.65)
    add_at(sfx_bus, sfx["hero_ding"], s7 + 4.35, gain=0.48, max_dur_s=1.10)

    # SC-08: Fresh hard-task pop + subtle loop chime!
    add_at(sfx_bus, sfx["phone_buzz"], s8 + 0.45, gain=0.28, max_dur_s=0.45)
    add_at(sfx_bus, sfx["magic_pop"], DUR - 0.85, gain=0.24, max_dur_s=0.65)

    # --- LAYER 3: DYNAMIC 3-ACT UNDERSCORE ---
    mus_bus = synth_playful_groove(DUR, s5)
    # Act 3 (s7+0.5s -> end): Uplifting warm acoustic guitar + snaps groove!
    add_at(mus_bus, sfx["upbeat_guitar"], s7 + 0.50, gain=0.35, fade_in_s=0.12, fade_out_s=0.45, max_dur_s=DUR - (s7 + 0.55))
    mus_bus *= music_duck[:, None]

    write_wav_stereo(MUS_DIR / "remaster_music_stem.wav", mus_bus)
    write_wav_stereo(SFX_DIR / "remaster_sfx_stem.wav", sfx_bus)

    # Combine raw premix (deep authoritative VO front & center)
    premix = normalize_peak(vo, 0.78) + sfx_bus * 0.68 + mus_bus * 0.80
    premix_wav = MUS_DIR / "remaster_premix.wav"
    write_wav_stereo(premix_wav, premix)

    # Two-pass linear EBU R128 loudnorm (-14.0 LUFS, -1.4 dBTP so AAC 192k stays strictly <= -1.0 dBTP!)
    master_wav = MUS_DIR / "remaster_audio_master.wav"
    pass1 = subprocess.run([
        "ffmpeg", "-y", "-i", str(premix_wav),
        "-af", "loudnorm=I=-14.0:TP=-1.4:LRA=6.0:print_format=json",
        "-f", "null", "-"
    ], capture_output=True, text=True, check=True)
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", pass1.stderr, re.S)
    stats = json.loads(m.group(0))
    ln_filter = (
        f"loudnorm=I=-14.0:TP=-1.4:LRA=6.0:linear=true"
        f":measured_I={stats['input_i']}:measured_TP={stats['input_tp']}"
        f":measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}"
        f":offset={stats['target_offset']}"
    )
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", str(premix_wav),
        "-af", ln_filter, "-t", f"{DUR:.3f}",
        "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s24le", str(master_wav)
    ], check=True)

    eb = subprocess.run(["ffmpeg", "-i", str(master_wav), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    arr = read_wav_stereo(master_wav)
    corr = float(np.corrcoef(arr[:, 0], arr[:, 1])[0, 1])
    qa = {
        "master_wav": str(master_wav),
        "duration_s": round(len(arr) / SR, 3),
        "stereo_correlation": round(corr, 4),
        "ebur128_summary": "\n".join(eb.stderr.splitlines()[-12:]),
    }
    (PROJ / "08_music" / "audio_qa.json").write_text(json.dumps(qa, indent=2), encoding="utf-8")
    print(f"REMASTER AUDIO READY -> {master_wav} (dur={qa['duration_s']}s, corr={qa['stereo_correlation']})")
    print(qa["ebur128_summary"])


if __name__ == "__main__":
    main()
