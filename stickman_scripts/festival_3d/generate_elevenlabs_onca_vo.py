"""Generate ElevenLabs voiceover for festival_3d matching @onca_yt's voice style & pacing.

Directly generates all segments via ElevenLabs REST API (`eleven_multilingual_v2`):
- Narrator (c1_a, c1_b, c2_a, c3, c4_a, c5, c6, c7_a, c7_b):
    Liam (TX3LPaxmHKxFdv7VOQHJ) — bright, energetic, crisp young American storyteller
- Deep dramatic contrast (c2_b, c4_b):
    Adam (pNInz6obpgDQGcFmaJgB) — dominant, firm, gritty dramatic emphasis
- Triple staccato "Lock! Lock! Lock!" (lock_triple_el):
    Single coherent ElevenLabs take for natural escalating micro-inflection (no robot clone!)

Then fits cleanly to the existing baked-in 90.0s video caption slots, mixes with
tense cinematic thriller score + metallic padlock snaps (PURE undistorted VO!),
two-pass linear loudnorm (-14.0 LUFS, TP <= -1.5 dBTP), and losslessly remuxes
`out/festival_3d_final.mp4`.
"""

import json
import math
import os
import re
import subprocess
import wave

import numpy as np
import requests
from scipy import signal

SR = 48000
DURATION = 90.0
N_SAMPLES = int(round(DURATION * SR))

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VO_DIR = os.path.join(BASE_DIR, "vo")
VO_EL_DIR = os.path.join(VO_DIR, "el_onca")
OUT_DIR = os.path.join(BASE_DIR, "out")
ENV_PATH = os.path.normpath(os.path.join(BASE_DIR, "..", "..", ".env"))
os.makedirs(VO_EL_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

VOICE_NARR = "TX3LPaxmHKxFdv7VOQHJ"  # Liam — energetic, crisp social-media storyteller
VOICE_DEEP = "pNInz6obpgDQGcFmaJgB"  # Adam — dominant, firm, dramatic contrast
MODEL_ID = "eleven_multilingual_v2"

# Exact locked slots matching the baked-in captions of festival_3d_silent.mp4 (90.0s)!
# (id, start_s, max_end_s, voice_id, stab, sim, style, speed, text)
SEGMENTS = [
    ("c1_a", 0.20, 3.68, VOICE_NARR, 0.42, 0.82, 0.38, 1.08,
     "In this town, everyone celebrates the festival smiling... except me."),
    ("c1_b", 5.15, 10.60, VOICE_NARR, 0.44, 0.82, 0.40, 1.08,
     "Every house must come. No choice. Because after every festival, one child disappears."),

    ("c2_a", 13.15, 20.60, VOICE_NARR, 0.42, 0.82, 0.38, 1.10,
     "This year James Carter gave gifts to every kid. Next morning, Ben is gone. His mom is crying, and the elders tell her to stay quiet."),
    ("c2_b", 22.75, 25.85, VOICE_DEEP, 0.44, 0.86, 0.48, 0.98,
     "Enoch refuses. Not this time."),

    ("c3", 26.20, 35.00, VOICE_NARR, 0.42, 0.82, 0.42, 1.10,
     "Enoch checks Sofia's festival photos on her phone. From the last three festivals, Liam stands beside every missing kid. Always close. Always smiling."),

    ("c4_a", 39.20, 46.10, VOICE_NARR, 0.42, 0.82, 0.40, 1.10,
     "In the abandoned school, inside a dusty book, Enoch finds a secret list of missing Best Dancers. Ben's name is circled in red."),
    ("c4_b", 46.75, 51.00, VOICE_DEEP, 0.45, 0.86, 0.46, 0.98,
     "Old man Thompson reveals the truth: Carter buys the children."),

    ("c5", 52.20, 63.20, VOICE_NARR, 0.40, 0.82, 0.44, 1.12,
     "That night Enoch follows Liam behind the stage. Liam opens a wooden trapdoor to a secret tunnel leading straight to Carter's house. Carter picks. Liam marks. They steal them while everyone sleeps."),

    ("c6", 65.20, 76.00, VOICE_NARR, 0.38, 0.82, 0.48, 1.14,
     "Enoch hides a camera in the tunnel, catches Liam grabbing his little brother, and breaks into the locked room. Ben and every missing child are alive. He goes live, police arrive, and Carter is arrested."),

    ("c7_a", 78.20, 81.20, VOICE_NARR, 0.42, 0.84, 0.42, 1.04,
     "In this town, everyone locked it. Except me."),
    ("c7_b", 86.15, 89.65, VOICE_NARR, 0.48, 0.84, 0.35, 0.96,
     "A festival should bring children joy, not take children away."),
]

LOCK_TIMES = [3.75, 81.80]


def _load_key() -> str:
    key = os.getenv("ELEVENLABS_API_KEY")
    if key and not key.lower().startswith("your_"):
        return key.strip()
    if os.path.exists(ENV_PATH):
        with open(ENV_PATH, encoding="utf-8") as f:
            for line in f:
                s = line.strip()
                if s.startswith("ELEVENLABS_API_KEY="):
                    val = s.split("=", 1)[1].strip().strip('"').strip("'")
                    if val and not val.lower().startswith("your_"):
                        return val
    raise RuntimeError("ELEVENLABS_API_KEY not found in env or studio_pipeline/.env")


def _tts(key: str, voice_id: str, text: str, out_mp3: str, stab: float, sim: float, style: float, speed: float) -> None:
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}?output_format=mp3_44100_128"
    headers = {"xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg"}
    payload = {
        "text": text,
        "model_id": MODEL_ID,
        "voice_settings": {
            "stability": stab,
            "similarity_boost": sim,
            "style": style,
            "use_speaker_boost": True,
            "speed": speed,
        },
    }
    r = requests.post(url, headers=headers, json=payload, timeout=45)
    if r.status_code != 200:
        raise RuntimeError(f"ElevenLabs error {r.status_code} on '{text[:30]}': {r.text[:350]}")
    with open(out_mp3, "wb") as f:
        f.write(r.content)


def _to_clean_wav(in_mp3: str, out_wav: str, max_dur: float = None) -> float:
    # Gentle edge trim keeping natural breath onset/decay
    tmp = out_wav.replace(".wav", "_trim.wav")
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", in_mp3,
        "-af", "silenceremove=start_periods=1:start_threshold=-48dB:start_silence=0.03,"
               "areverse,silenceremove=start_periods=1:start_threshold=-48dB:start_silence=0.06,areverse",
        "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", tmp,
    ], check=True)
    dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", tmp], text=True
    ).strip())

    # Gentle pitch-preserved tempo fit ONLY if segment exceeds its visual caption slot
    if max_dur and dur > max_dur:
        ratio = min(1.38, dur / max_dur)
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-i", tmp,
            "-af", f"atempo={ratio:.3f}",
            "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", out_wav,
        ], check=True)
        dur = float(subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", out_wav], text=True
        ).strip())
    else:
        if os.path.exists(out_wav):
            os.remove(out_wav)
        os.replace(tmp, out_wav)
    return dur


def _read_wav(p: str) -> np.ndarray:
    with wave.open(p, "rb") as wf:
        return np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0


def _write_wav_stereo(p: str, buf: np.ndarray) -> None:
    pcm = (np.clip(buf, -0.999, 0.999) * 32767.0).astype(np.int16)
    with wave.open(p, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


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


def _padlock_snap() -> np.ndarray:
    n = int(SR * 0.22)
    t = np.arange(n, dtype=np.float32) / SR
    rng = np.random.default_rng(19)
    m = np.sin(2 * math.pi * 1900 * t) * np.exp(-t * 42) + _butter(rng.standard_normal(n).astype(np.float32), (2200, 8200), "band", 2) * np.exp(-t * 65) * 0.9
    th = np.sin(2 * math.pi * (120 * np.exp(-t * 24) + 46) * t) * np.exp(-t * 28) * 0.9
    return np.tanh((m * 0.6 + th) * 1.7).astype(np.float32) * 0.72


def _music_box(f: float, dur: float = 1.2) -> np.ndarray:
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float32) / SR
    return ((np.sin(2 * math.pi * f * t) + 0.3 * np.sin(4 * math.pi * f * t) * np.exp(-t * 5)) * np.exp(-t * 2.6) * (1 - np.exp(-t * 500))).astype(np.float32) * 0.24


def _pad(freqs, dur: float, warm: bool = False) -> np.ndarray:
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float32) / SR
    o = np.zeros(n, dtype=np.float32)
    for f in freqs:
        o += np.sin(2 * math.pi * f * t) + 0.16 * np.sin(2 * math.pi * (f * 1.004) * t)
    env = np.clip(t / 0.7, 0, 1) * np.clip((dur - t) / 0.7, 0, 1)
    return _butter(o / max(1, len(freqs)) * env, 1600 if warm else 880, "low", 2).astype(np.float32)


def _drum(pitch: float = 56, dur: float = 0.28) -> np.ndarray:
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float32) / SR
    f = pitch + 90 * np.exp(-t * 32)
    ph = 2 * math.pi * np.cumsum(f) / SR
    return (np.sin(ph) * np.exp(-t * 10)).astype(np.float32) * 0.56


def _shutter() -> np.ndarray:
    n = int(SR * 0.14)
    nz = np.random.default_rng(91).standard_normal(n).astype(np.float32)
    t = np.arange(n, dtype=np.float32) / SR
    return _butter(nz * (np.exp(-t * 95) + np.exp(-np.maximum(0, t - 0.045) * 110) * 0.7), (1500, 8200), "band", 2).astype(np.float32) * 0.45


def _police_siren(dur: float = 3.2) -> np.ndarray:
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float32) / SR
    f = 680.0 + 260.0 * np.sin(2 * math.pi * 1.15 * t)
    ph = 2 * math.pi * np.cumsum(f) / SR
    s = _butter(signal.sawtooth(ph) * 0.12, (420, 2100), "band", 2)
    env = np.clip(t / 0.35, 0, 1) * np.clip((dur - t) / 0.5, 0, 1)
    return (s * env).astype(np.float32)


def main() -> None:
    key = _load_key()
    print("Generating ElevenLabs @onca_yt-style voiceover (Liam + Adam)...")

    vo = np.zeros((N_SAMPLES, 2), dtype=np.float32)
    duck = np.ones(N_SAMPLES, dtype=np.float32)

    # 1. Single coherent triple "Lock. Lock. Lock." take for natural escalating chant (like "hus hus hus")
    lock_mp3 = os.path.join(VO_EL_DIR, "lock_triple.mp3")
    lock_wav = os.path.join(VO_EL_DIR, "lock_triple.wav")
    if not os.path.exists(lock_mp3):
        _tts(key, VOICE_NARR, "Lock. Lock. Lock.", lock_mp3, 0.34, 0.84, 0.52, 1.15)
    lock_dur = _to_clean_wav(lock_mp3, lock_wav, max_dur=1.28)
    lock_clip = _butter(_read_wav(lock_wav), 75, "high", 2).astype(np.float32)
    # Clean peak+RMS scaling (zero distortion!)
    l_rms = float(np.sqrt(np.mean(lock_clip ** 2) + 1e-12))
    lock_clip *= min(0.88 / (float(np.max(np.abs(lock_clip))) + 1e-6), 0.25 / max(l_rms, 1e-6))
    print(f"  [lock ] ElevenLabs Liam triple -> {lock_dur:.3f}s")

    # 2. All 11 story segments
    for sid, t0, max_end, vid, stab, sim, style, spd, text in SEGMENTS:
        mp3 = os.path.join(VO_EL_DIR, f"{sid}.mp3")
        wav = os.path.join(VO_EL_DIR, f"{sid}.wav")
        if not os.path.exists(mp3):
            _tts(key, vid, text, mp3, stab, sim, style, spd)
        dur = _to_clean_wav(mp3, wav, max_dur=(max_end - t0))
        clip = _butter(_read_wav(wav), 62, "high", 2).astype(np.float32)
        fi = min(int(0.010 * SR), len(clip) // 4)
        fo = min(int(0.035 * SR), len(clip) // 4)
        clip[:fi] *= np.linspace(0, 1, fi, dtype=np.float32)
        clip[-fo:] *= np.linspace(1, 0, fo, dtype=np.float32)
        rms = float(np.sqrt(np.mean(clip ** 2) + 1e-12))
        clip *= min(0.88 / (float(np.max(np.abs(clip))) + 1e-6), 0.24 / max(rms, 1e-6))
        _place(vo, clip, t0, 1.0, 0.0)
        i0, i1 = max(0, int((t0 - 0.08) * SR)), min(N_SAMPLES, int((t0 + dur + 0.10) * SR))
        fade = int(0.10 * SR)
        env = np.full(i1 - i0, 0.30, dtype=np.float32)
        if len(env) > 2 * fade:
            env[:fade] = np.linspace(1.0, 0.30, fade)
            env[-fade:] = np.linspace(0.30, 1.0, fade)
        duck[i0:i1] = np.minimum(duck[i0:i1], env)
        vname = "Liam" if vid == VOICE_NARR else "Adam"
        print(f"  [{sid:5s}] ({vname:4s}) {t0:5.2f} -> {t0+dur:5.2f} ({dur:5.2f}s / slot {max_end-t0:.2f}s)")

    # 3. Place triple LOCK! LOCK! LOCK! hits over sudden silence drop + padlock snaps!
    snap = _padlock_snap()
    sfx = np.zeros((N_SAMPLES, 2), dtype=np.float32)
    # Detect the 3 word onsets inside lock_clip so padlock snaps land dead-on!
    win = int(0.02 * SR)
    l_env = np.array([np.sqrt(np.mean(lock_clip[i:i + win] ** 2)) for i in range(0, len(lock_clip) - win, win)])
    thr = max(0.06, float(np.max(l_env)) * 0.22)
    onsets = []
    in_w = False
    for idx_e, val in enumerate(l_env):
        t_rel = idx_e * 0.02
        if not in_w and val > thr:
            if not onsets or t_rel - onsets[-1] > 0.18:
                onsets.append(t_rel)
            in_w = True
        elif val < thr * 0.5:
            in_w = False
    if len(onsets) < 3:
        onsets = [0.02, lock_dur * 0.35, lock_dur * 0.70]
    print(f"  Lock word onsets detected: {[round(x, 2) for x in onsets[:3]]}")

    for lt in LOCK_TIMES:
        i0, i1 = max(0, int((lt - 0.14) * SR)), min(N_SAMPLES, int((lt + lock_dur + 0.18) * SR))
        duck[i0:i1] = 0.04
        _place(vo, lock_clip, lt, 1.08, 0.0)
        for k, ot in enumerate(onsets[:3]):
            _place(sfx, snap, lt + ot + 0.02, 0.70 + k * 0.08, (k - 1) * 0.22)

    # Extra crisp scene-synced SFX
    sh = _shutter()
    for k in range(3):
        _place(sfx, sh, 27.5 + k * 1.45, 0.55, (k - 1) * 0.25)
    _place(sfx, _drum(42, 0.45), 54.0, 0.65)
    _place(sfx, _police_siren(3.2), 71.8, 0.32, 0.18)

    # 4. Haunting, rhythmic thriller score (inspired by @onca_yt tension bed)
    music = np.zeros((N_SAMPLES, 2), dtype=np.float32)
    notes = [523.25, 622.25, 698.46, 830.61, 698.46, 622.25]
    for i, tn in enumerate(np.arange(0.1, 13.0, 0.85)):
        _place(music, _music_box(notes[i % len(notes)], 1.2), float(tn), 0.32, -0.2 if i % 2 else 0.2)
    _place(music, _pad((87.31, 130.81, 103.83), 26.0, False), 0.0, 0.26)
    _place(music, _pad((77.78, 116.54, 155.56), 13.0, False), 13.0, 0.26)
    for i, tt in enumerate(np.arange(26.0, 65.0, 0.45)):
        _place(music, _drum(54 if i % 2 == 0 else 108, 0.16), float(tt), 0.26 if i % 2 == 0 else 0.14)
    _place(music, _pad((65.41, 98.0, 123.47), 39.0, False), 26.0, 0.25)
    for tt in np.arange(65.0, 78.0, 0.34):
        _place(music, _drum(48, 0.26), float(tt), 0.46)
    _place(music, _pad((130.81, 164.81, 196.0, 261.63), 13.5, True), 70.0, 0.30)
    for i, tn in enumerate(np.arange(78.0, 89.2, 0.95)):
        _place(music, _music_box(notes[i % 4], 1.4), float(tn), 0.26)

    # IMPORTANT: Apply soft saturation ONLY to music+sfx bed — keep ElevenLabs VO 100% pure!
    bed = np.tanh((music * duck[:, None] * 0.85 + sfx * 0.72) * 1.1) * 0.50
    raw = bed + vo * 0.90
    assert np.isfinite(raw).all(), "Non-finite samples!"

    _write_wav_stereo(os.path.join(OUT_DIR, "vo_stem_el.wav"), vo * 0.92)
    _write_wav_stereo(os.path.join(OUT_DIR, "music_stem_el.wav"), music * 0.75)
    _write_wav_stereo(os.path.join(OUT_DIR, "sfx_stem_el.wav"), sfx * 0.75)
    raw_p = os.path.join(OUT_DIR, "sound_raw_el.wav")
    master_p = os.path.join(OUT_DIR, "sound_master.wav")
    _write_wav_stereo(raw_p, raw)

    # Two-pass linear loudnorm -> -14.0 LUFS, TP <= -1.5 dBTP
    r1 = subprocess.run([
        "ffmpeg", "-y", "-hide_banner", "-i", raw_p,
        "-af", "loudnorm=I=-14.0:TP=-1.5:LRA=8.0:print_format=json", "-f", "null", "-",
    ], capture_output=True, text=True, check=True)
    st = json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r1.stderr, re.S).group(0))
    print("Pass 1 loudness:", {k: st[k] for k in ("input_i", "input_tp", "input_lra")})
    af2 = (
        f"loudnorm=I=-14.0:TP=-1.5:LRA=8.0:linear=true"
        f":measured_I={st['input_i']}:measured_TP={st['input_tp']}"
        f":measured_LRA={st['input_lra']}:measured_thresh={st['input_thresh']}"
        f":offset={st['target_offset']}"
    )
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", raw_p, "-af", af2,
        "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", master_p,
    ], check=True)
    print(f"Mastered ElevenLabs audio -> {master_p}")

    # Lossless remux directly onto existing 30fps V2 3D video!
    silent_mp4 = os.path.join(OUT_DIR, "festival_3d_silent.mp4")
    final_mp4 = os.path.join(OUT_DIR, "festival_3d_final.mp4")
    if os.path.exists(silent_mp4):
        subprocess.run([
            "ffmpeg", "-y", "-v", "error",
            "-i", silent_mp4, "-i", master_p,
            "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", str(SR),
            "-shortest", "-movflags", "+faststart", final_mp4,
        ], check=True)
        print(f"Remuxed final MP4 -> {final_mp4} ({os.path.getsize(final_mp4)/1048576:.2f} MB)")


if __name__ == "__main__":
    main()
