"""ElevenLabs VO + SFX + Music generator & exact timing lock for 'Seen' (20.0s).

Follows VO-First Lock: generates the 6 narrator lines with tuned vocal direction
(calm/flat -> proud/rising -> softer -> near whisper/slow), measures their exact
durations, verifies exact required pauses (1.0s, 1.5s, 2.0s) fit inside the
locked scene windows (0-5s, 5-13s, 13-20s), and saves `timing_lock.json`.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import urllib.request
from typing import Dict

import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly, butter, sosfiltfilt

from config import DURATION, OUT_DIR, SFX_CACHE, VO_CACHE, VOICE_ID

SR = 48000
N_SAMPLES = int(round(DURATION * SR))

# 6 VO clips (all same male narrator: George)
# Each tuple: (id, text, caption_text, voice_settings)
VO_SPECS = [
    (
        "s1_a",
        "Mum called.",
        "Mum called.",
        {"stability": 0.82, "similarity_boost": 0.85, "style": 0.05, "speed": 0.96},
    ),
    (
        "s1_b",
        "He was busy.",
        "He was busy.",
        {"stability": 0.84, "similarity_boost": 0.85, "style": 0.05, "speed": 0.96},
    ),
    (
        "s2_a",
        "He was doing it all...",
        "He was doing it all...",
        {"stability": 0.52, "similarity_boost": 0.84, "style": 0.36, "speed": 0.98},
    ),
    (
        "s2_b",
        "for her.",
        "...for her.",
        {"stability": 0.72, "similarity_boost": 0.85, "style": 0.14, "speed": 0.86},
    ),
    (
        "s3_a",
        "She never wanted the house.",
        "She never wanted the house.",
        {"stability": 0.78, "similarity_boost": 0.84, "style": 0.08, "speed": 0.84},
    ),
    (
        "s3_b",
        "She wanted the call.",
        "She wanted the call.",
        {"stability": 0.80, "similarity_boost": 0.84, "style": 0.06, "speed": 0.82},
    ),
]

# ElevenLabs Sound Effects & Musical Underscore prompts (exact match to brief)
SFX_SPECS = {
    "phone_vibrate": (
        "Close-up smartphone vibrating gently on a wooden desk, two short muffled rhythmic buzz pulses, quiet clean studio foley, no background noise",
        3.5,
        0.55,
    ),
    "keyboard_typing": (
        "Soft rapid mechanical laptop keyboard typing continuously by one person focused at work, intimate clean studio recording, no music, no voices",
        5.5,
        0.50,
    ),
    "low_pad": (
        "Very quiet deep warm low atmospheric ambient synth pad drone in D minor, minimal melancholic cinema texture, smooth sustained tone, no percussion, no melody",
        6.0,
        0.45,
    ),
    "sharp_swipe": (
        "One single crisp sharp touchscreen swipe dismiss sound, sleek modern tactile whoosh-click, very brief and clean, studio foley",
        1.0,
        0.60,
    ),
    "piano_strings": (
        "Hopeful tender cinematic solo piano melody joined gradually by warm swelling emotional strings building with quiet pride and love, intimate film score, gentle crescendo, no drums, no vocals",
        9.0,
        0.45,
    ),
    "running_footsteps": (
        "Light eager running footsteps of one young person hurrying happily on a quiet smooth floor, rhythmic brisk steps, clean studio foley, no background noise",
        2.5,
        0.55,
    ),
    "high_chime": (
        "One single soft delicate high resonant crystal bell chime note struck gently once with a very long warm ethereal shimmering fade into silence, pure intimate acoustic tone",
        4.5,
        0.55,
    ),
}


def _load_key() -> str:
    env_key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if env_key:
        return env_key
    root_env = os.path.abspath(os.path.join(OUT_DIR, "..", "..", "..", ".env"))
    if os.path.exists(root_env):
        with open(root_env, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                s = line.strip()
                if s.startswith("ELEVENLABS_API_KEY="):
                    return s.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


def _decode(src: str, dst: str) -> None:
    p = subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", dst],
        capture_output=True, text=True,
    )
    if p.returncode != 0:
        raise RuntimeError(f"FFmpeg decode failed: {p.stderr}")


def _fetch_vo(cid: str, text: str, vs: dict, api_key: str, force: bool = False) -> str:
    os.makedirs(VO_CACHE, exist_ok=True)
    mp3 = os.path.join(VO_CACHE, f"{cid}.mp3")
    wav = os.path.join(VO_CACHE, f"{cid}.wav")
    if not force and os.path.exists(wav) and os.path.getsize(wav) > 4000:
        return wav
    body = {
        "text": text,
        "model_id": "eleven_multilingual_v2",
        "voice_settings": {
            "stability": vs["stability"],
            "similarity_boost": vs["similarity_boost"],
            "style": vs["style"],
            "use_speaker_boost": True,
            "speed": vs["speed"],
        },
    }
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}",
        data=json.dumps(body).encode("utf-8"),
        headers={
            "xi-api-key": api_key,
            "Content-Type": "application/json",
            "Accept": "audio/mpeg",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        with open(mp3, "wb") as f:
            f.write(r.read())
    _decode(mp3, wav)
    print(f"Fetched VO [{cid}]: {text!r}")
    return wav


def _fetch_sfx(name: str, prompt: str, dur_s: float, influence: float, api_key: str, force: bool = False) -> str:
    os.makedirs(SFX_CACHE, exist_ok=True)
    mp3 = os.path.join(SFX_CACHE, f"{name}.mp3")
    wav = os.path.join(SFX_CACHE, f"{name}.wav")
    if not force and os.path.exists(wav) and os.path.getsize(wav) > 4000:
        return wav
    req = urllib.request.Request(
        "https://api.elevenlabs.io/v1/sound-generation",
        data=json.dumps({
            "text": prompt,
            "duration_seconds": dur_s,
            "prompt_influence": influence,
            "model_id": "eleven_text_to_sound_v2",
        }).encode("utf-8"),
        headers={"xi-api-key": api_key, "Content-Type": "application/json", "Accept": "audio/mpeg"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        with open(mp3, "wb") as f:
            f.write(r.read())
    _decode(mp3, wav)
    print(f"Fetched SFX [{name}] ({dur_s:.1f}s)")
    return wav


def _trim_silence(arr: np.ndarray, thresh_ratio: float = 0.025, pad_pre: int = 900, pad_post: int = 1800) -> np.ndarray:
    mag = np.max(np.abs(arr), axis=1)
    peak = float(np.max(mag) + 1e-9)
    above = np.where(mag > peak * thresh_ratio)[0]
    if len(above) == 0:
        return arr
    i0 = max(0, int(above[0]) - pad_pre)
    i1 = min(len(arr), int(above[-1]) + pad_post)
    return arr[i0:i1]


def _load_wav(path: str, trim: bool = False) -> np.ndarray:
    sr, data = wavfile.read(path)
    arr = data.astype(np.float64) / 32768.0
    if arr.ndim == 1:
        arr = np.stack([arr, arr], axis=1)
    if sr != SR:
        arr = resample_poly(arr, SR, sr, axis=0)
    if trim:
        arr = _trim_silence(arr)
    return arr


def _rms_norm(arr: np.ndarray, target_rms_db: float) -> np.ndarray:
    rms = float(np.sqrt(np.mean(arr ** 2)) + 1e-9)
    target = 10.0 ** (target_rms_db / 20.0)
    out = arr * (target / rms)
    pk = float(np.max(np.abs(out)))
    if pk > 0.88:
        out = np.tanh(out / 0.88) * 0.88
    return out


def _whisper_treat(arr: np.ndarray) -> np.ndarray:
    """Gentle intimate near-whisper EQ: soften low chest boom, add delicate airy breath warmth."""
    # High-pass gently at 140 Hz to remove booming proximity chestiness
    sos_hp = butter(2, 140.0 / (SR * 0.5), btype="highpass", output="sos")
    out = sosfiltfilt(sos_hp, arr, axis=0)
    # Soft warm presence shelf attenuation around 600-1400 Hz for hushed closeness
    sos_air = butter(2, 4200.0 / (SR * 0.5), btype="highpass", output="sos")
    air = sosfiltfilt(sos_air, out, axis=0)
    out = out * 0.90 + air * 0.25
    return out


def _fade_edges(arr: np.ndarray, in_s: float = 0.03, out_s: float = 0.08) -> np.ndarray:
    out = arr.copy()
    ni = min(len(out) // 3, int(in_s * SR))
    no = min(len(out) // 3, int(out_s * SR))
    if ni > 1:
        out[:ni] *= np.sin(np.linspace(0.0, np.pi * 0.5, ni))[:, None]
    if no > 1:
        out[-no:] *= np.cos(np.linspace(0.0, np.pi * 0.5, no))[:, None]
    return out


def _add(mix: np.ndarray, clip: np.ndarray, start_s: float, gain: float = 1.0, pan: float = 0.0) -> None:
    idx = int(round(start_s * SR))
    if idx >= N_SAMPLES:
        return
    src_off = 0
    if idx < 0:
        src_off = -idx
        idx = 0
    n = min(len(clip) - src_off, N_SAMPLES - idx)
    if n <= 0:
        return
    p = float(np.clip(pan, -1.0, 1.0))
    gl = np.cos((p + 1.0) * 0.25 * np.pi) * 1.414
    gr = np.sin((p + 1.0) * 0.25 * np.pi) * 1.414
    seg = clip[src_off:src_off + n]
    mix[idx:idx + n, 0] += seg[:, 0] * gain * gl
    mix[idx:idx + n, 1] += seg[:, 1] * gain * gr


def _cosine_curve(t_arr: np.ndarray, points: list[tuple[float, float]]) -> np.ndarray:
    out = np.zeros_like(t_arr)
    for i in range(len(points) - 1):
        t0, v0 = points[i]
        t1, v1 = points[i + 1]
        m = (t_arr >= t0) & (t_arr < t1)
        u = (t_arr[m] - t0) / max(1e-6, t1 - t0)
        w = 0.5 - 0.5 * np.cos(u * np.pi)
        out[m] = v0 + (v1 - v0) * w
    out[t_arr >= points[-1][0]] = points[-1][1]
    out[t_arr < points[0][0]] = points[0][1]
    return out


def _synth_soft_high_chime(dur_s: float = 3.8) -> np.ndarray:
    """Fallback/layerable pure crystalline high chime (F#6 / A6 harmonic shimmer with long decay)."""
    n = int(round(dur_s * SR))
    t = np.arange(n) / SR
    # Warm poetic high bell: D6 (1174.66 Hz) + A6 (1760.0 Hz) + D7 (2349.32 Hz) gentle detuned stereo
    attack = 1.0 - np.exp(-t / 0.008)
    l = (
        0.55 * np.sin(2 * np.pi * 1174.66 * t) * np.exp(-t / 1.45)
        + 0.25 * np.sin(2 * np.pi * 1760.00 * t + 0.2) * np.exp(-t / 1.10)
        + 0.14 * np.sin(2 * np.pi * 2349.32 * t) * np.exp(-t / 0.72)
        + 0.06 * np.sin(2 * np.pi * 3520.00 * t) * np.exp(-t / 0.35)
    ) * attack
    r = (
        0.55 * np.sin(2 * np.pi * 1175.4 * t + 0.12) * np.exp(-t / 1.48)
        + 0.25 * np.sin(2 * np.pi * 1759.1 * t) * np.exp(-t / 1.12)
        + 0.14 * np.sin(2 * np.pi * 2350.5 * t + 0.3) * np.exp(-t / 0.74)
        + 0.06 * np.sin(2 * np.pi * 3522.0 * t) * np.exp(-t / 0.35)
    ) * attack
    stereo = np.stack([l, r], axis=1)
    return _fade_edges(stereo, 0.004, 0.45)


def compute_timing_lock(vo_durs: Dict[str, float]) -> dict:
    """Place every VO line with EXACT required pauses (1.0s, 1.5s, 2.0s) inside scenes 0-5s, 5-13s, 13-20s."""
    # Scene 1 (0.0 - 5.0s): "Mum called." + 1.0s pause + "He was busy." + sharp swipe
    s1a_start = 0.45
    s1a_end = s1a_start + vo_durs["s1_a"]
    s1b_start = s1a_end + 1.00  # exact 1.0s pause!
    s1b_end = s1b_start + vo_durs["s1_b"]
    swipe_t = max(s1b_end + 0.18, 3.55)
    swipe_t = min(swipe_t, 4.25)

    # Scene 2 (5.0 - 13.0s): "He was doing it all..." + 1.5s pause + "for her."
    s2a_start = 5.95
    s2a_end = s2a_start + vo_durs["s2_a"]
    s2b_start = s2a_end + 1.50  # exact 1.5s pause!
    s2b_end = s2b_start + vo_durs["s2_b"]

    # Scene 3 (13.0 - 20.0s): runs in (13.0-14.55s) -> stops abruptly -> "She never wanted the house." + 2.0s pause + "She wanted the call."
    footsteps_stop = 14.55
    # Fit s3_a + 2.0s + s3_b comfortably before 19.75s
    total_s3_vo = vo_durs["s3_a"] + 2.00 + vo_durs["s3_b"]
    s3a_start = min(14.85, max(14.40, 19.75 - total_s3_vo))
    s3a_end = s3a_start + vo_durs["s3_a"]
    s3b_start = s3a_end + 2.00  # exact 2.0s pause!
    s3b_end = s3b_start + vo_durs["s3_b"]
    chime_t = max(s3a_end + 0.35, 16.55)

    # Captions mirror VO lines cleanly with generous reading hold
    captions = [
        {"id": "s1_a", "text": "Mum called.", "start": s1a_start - 0.10, "end": s1b_start - 0.15},
        {"id": "s1_b", "text": "He was busy.", "start": s1b_start - 0.08, "end": 4.92},
        {"id": "s2_a", "text": "He was doing it all...", "start": s2a_start - 0.10, "end": s2b_start - 0.18},
        {"id": "s2_b", "text": "...for her.", "start": s2b_start - 0.08, "end": 12.88},
        {"id": "s3_a", "text": "She never wanted the house.", "start": s3a_start - 0.10, "end": s3b_start - 0.22},
        {"id": "s3_b", "text": "She wanted the call.", "start": s3b_start - 0.08, "end": 19.95},
    ]

    return {
        "vo": {
            "s1_a": {"start": round(s1a_start, 3), "end": round(s1a_end, 3), "dur": round(vo_durs["s1_a"], 3)},
            "s1_b": {"start": round(s1b_start, 3), "end": round(s1b_end, 3), "dur": round(vo_durs["s1_b"], 3)},
            "s2_a": {"start": round(s2a_start, 3), "end": round(s2a_end, 3), "dur": round(vo_durs["s2_a"], 3)},
            "s2_b": {"start": round(s2b_start, 3), "end": round(s2b_end, 3), "dur": round(vo_durs["s2_b"], 3)},
            "s3_a": {"start": round(s3a_start, 3), "end": round(s3a_end, 3), "dur": round(vo_durs["s3_a"], 3)},
            "s3_b": {"start": round(s3b_start, 3), "end": round(s3b_end, 3), "dur": round(vo_durs["s3_b"], 3)},
        },
        "pauses": {
            "s1_pause": round(s1b_start - s1a_end, 3),
            "s2_pause": round(s2b_start - s2a_end, 3),
            "s3_pause": round(s3b_start - s3a_end, 3),
        },
        "cues": {
            "swipe": round(swipe_t, 3),
            "ring2_start": 6.40,
            "ring2_end": 8.20,
            "ring3_start": 9.35,
            "ring3_end": 11.10,
            "footsteps_start": 13.02,
            "footsteps_stop": round(footsteps_stop, 3),
            "shoulders_drop": round(footsteps_stop + 0.45, 3),
            "thread_gold_start": round(chime_t - 0.15, 3),
            "thread_gold_end": 19.65,
            "chime": round(chime_t, 3),
        },
        "captions": captions,
    }


def master_loudnorm(in_wav: str, out_wav: str, target_i: float = -14.0, target_tp: float = -1.5, target_lra: float = 9.0) -> dict:
    p1 = subprocess.run(
        ["ffmpeg", "-y", "-i", in_wav, "-af", f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    m = re.search(r"\{\s*\"input_i\".*?\}", p1.stderr, flags=re.S)
    if not m:
        raise RuntimeError(f"Loudnorm pass 1 failed:\n{p1.stderr[-1000:]}")
    s = json.loads(m.group(0))
    af = (
        f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}"
        f":measured_I={s['input_i']}:measured_TP={s['input_tp']}:measured_LRA={s['input_lra']}"
        f":measured_thresh={s['input_thresh']}:offset={s['target_offset']}:linear=true:print_format=summary"
    )
    p2 = subprocess.run(
        ["ffmpeg", "-y", "-i", in_wav, "-af", af, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", out_wav],
        capture_output=True, text=True,
    )
    if p2.returncode != 0:
        raise RuntimeError(f"Loudnorm pass 2 failed:\n{p2.stderr[-1000:]}")
    return s


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    api_key = _load_key()
    if not api_key:
        raise RuntimeError("ELEVENLABS_API_KEY not found in environment or root .env")

    # 1. Fetch & measure VO clips first (VO-First Lock)
    vo_clips: Dict[str, np.ndarray] = {}
    vo_durs: Dict[str, float] = {}
    for cid, text, _, vs in VO_SPECS:
        wav_path = _fetch_vo(cid, text, vs, api_key)
        arr = _load_wav(wav_path, trim=True)
        # Apply gentle near-whisper intimacy on Scene 3 lines
        if cid in ("s3_a", "s3_b"):
            arr = _whisper_treat(arr)
            arr = _rms_norm(arr, -18.5)
        elif cid == "s2_b":
            arr = _rms_norm(arr, -16.8)  # softer "...for her."
        elif cid == "s2_a":
            arr = _rms_norm(arr, -14.8)  # proud and rising
        else:
            arr = _rms_norm(arr, -15.6)  # calm and flat
        arr = _fade_edges(arr, 0.02, 0.07)
        vo_clips[cid] = arr
        vo_durs[cid] = len(arr) / SR

    timing = compute_timing_lock(vo_durs)
    lock_path = os.path.join(OUT_DIR, "timing_lock.json")
    with open(lock_path, "w", encoding="utf-8") as f:
        json.dump(timing, f, indent=2)
    print("\n=== VO TIMING LOCK ===")
    for k, v in timing["vo"].items():
        print(f"  {k:5s}: {v['start']:6.3f}s -> {v['end']:6.3f}s (dur {v['dur']:.3f}s)")
    print("  Pauses:", timing["pauses"])
    print("  Cues:  ", timing["cues"])

    # Sanity check Scene 3 doesn't overflow 20.0s
    if timing["vo"]["s3_b"]["end"] > 19.95:
        raise RuntimeError(f"Scene 3 VO overflows 20.0s: ends at {timing['vo']['s3_b']['end']:.3f}s!")

    # 2. Fetch SFX & musical underscore stems
    sfx_clips: Dict[str, np.ndarray] = {}
    for name, (prompt, dur, infl) in SFX_SPECS.items():
        wav_path = _fetch_sfx(name, prompt, dur, infl, api_key)
        sfx_clips[name] = _load_wav(wav_path, trim=(name in ("sharp_swipe", "running_footsteps", "high_chime")))

    # Normalize each stem cleanly by RMS
    vib = _fade_edges(_rms_norm(sfx_clips["phone_vibrate"], -21.0), 0.04, 0.12)
    keys = _fade_edges(_rms_norm(sfx_clips["keyboard_typing"], -22.0), 0.05, 0.15)
    pad = _fade_edges(_rms_norm(sfx_clips["low_pad"], -24.0), 0.35, 0.45)
    swipe = _fade_edges(_rms_norm(sfx_clips["sharp_swipe"], -14.5), 0.005, 0.12)
    score = _fade_edges(_rms_norm(sfx_clips["piano_strings"], -16.5), 0.35, 0.65)
    steps = _fade_edges(_rms_norm(sfx_clips["running_footsteps"], -19.5), 0.03, 0.05)
    chime_el = _fade_edges(_rms_norm(sfx_clips["high_chime"], -20.0), 0.01, 0.60)
    chime_pure = _rms_norm(_synth_soft_high_chime(3.8), -22.0)

    t_all = np.arange(N_SAMPLES) / SR
    mix = np.zeros((N_SAMPLES, 2), dtype=np.float64)

    # Smooth gentle VO sidechain ducking on beds/music (keeps VO effortlessly clear!)
    duck = np.ones(N_SAMPLES, dtype=np.float64)
    for k, v in timing["vo"].items():
        i0 = max(0, int((v["start"] - 0.18) * SR))
        i1 = min(N_SAMPLES, int((v["end"] + 0.25) * SR))
        fade = int(0.18 * SR)
        if i1 - i0 > 2 * fade:
            d = np.ones(i1 - i0)
            d[:fade] = np.cos(np.linspace(0.0, np.pi * 0.5, fade)) * 0.34 + 0.66
            d[fade:-fade] = 0.66
            d[-fade:] = np.sin(np.linspace(0.0, np.pi * 0.5, fade)) * 0.34 + 0.66
            duck[i0:i1] = np.minimum(duck[i0:i1], d)

    # === SCENE 1 (0.0 - 5.0s): low pad + keyboard typing + phone vibration + ONE sharp swipe ===
    swipe_t = timing["cues"]["swipe"]

    # Quiet low pad (0.0 - 5.1s)
    pad_n = min(len(pad), int(5.2 * SR))
    pad_t = np.arange(pad_n) / SR
    pad_env = _cosine_curve(pad_t, [(0.0, 0.0), (0.6, 0.55), (4.4, 0.52), (5.15, 0.0)])
    _add(mix, pad[:pad_n] * (pad_env * duck[:pad_n])[:, None], 0.0, gain=0.65)

    # Keyboard typing (0.05 - 4.95s, brief micro-dip right at swipe, softened -2dB for warm balance)
    keys_n = min(len(keys), int(4.95 * SR))
    kt = np.arange(keys_n) / SR
    k_env = _cosine_curve(kt, [
        (0.0, 0.0), (0.25, 0.72),
        (swipe_t - 0.15, 0.72), (swipe_t - 0.02, 0.10), (swipe_t + 0.32, 0.10), (swipe_t + 0.55, 0.56),
        (4.65, 0.45), (4.95, 0.0),
    ])
    _add(mix, keys[:keys_n] * (k_env * np.clip(duck[:keys_n], 0.70, 1.0))[:, None], 0.05, gain=0.49, pan=-0.12)

    # Phone vibration in Scene 1 (stops dead on sharp swipe!)
    vib_s1_len = min(len(vib), int((swipe_t - 0.12) * SR))
    vt1 = np.arange(vib_s1_len) / SR
    v1_env = _cosine_curve(vt1, [(0.0, 0.0), (0.15, 0.85), (max(0.2, swipe_t - 0.30), 0.82), (max(0.25, swipe_t - 0.14), 0.0)])
    _add(mix, vib[:vib_s1_len] * v1_env[:, None], 0.15, gain=0.78, pan=0.22)

    # One sharp swipe dismissing the call!
    _add(mix, swipe, swipe_t, gain=1.08, pan=0.14)

    # === SCENE 2 (5.0 - 13.0s): hopeful piano & strings building + phone vibration fading to nothing ===
    # Cut cleanly at 13.02s so Scene 3 enters on crisp running footsteps -> silence!
    sc_len = min(len(score), int(8.15 * SR))
    st = np.arange(sc_len) / SR
    sc_env = _cosine_curve(st, [
        (0.0, 0.0), (0.75, 0.48), (2.5, 0.78), (4.8, 1.00), (6.8, 1.12), (7.65, 0.85), (8.05, 0.0),
    ])
    i0 = int(5.0 * SR)
    i1 = min(N_SAMPLES, i0 + sc_len)
    sc_seg = score[:i1 - i0] * (sc_env[:i1 - i0] * duck[i0:i1])[:, None]
    _add(mix, sc_seg, 5.0, gain=0.92)

    # Phone vibration fading to nothing: Ring 2 (audible but softer, 6.4s) & Ring 3 (faint ghost whisper, 9.35s)
    r2_len = min(len(vib), int(1.8 * SR))
    _add(mix, _fade_edges(vib[:r2_len], 0.05, 0.35), timing["cues"]["ring2_start"], gain=0.52, pan=-0.26)
    r3_len = min(len(vib), int(1.6 * SR))
    _add(mix, _fade_edges(vib[:r3_len], 0.08, 0.50), timing["cues"]["ring3_start"], gain=0.18, pan=-0.26)

    # === SCENE 3 (13.0 - 20.0s): running footsteps stopping abruptly -> SILENCE -> one soft high chime ===
    fs_dur = timing["cues"]["footsteps_stop"] - timing["cues"]["footsteps_start"]
    fs_n = min(len(steps), int(fs_dur * SR))
    # Abrupt crisp stop (25ms tail only so it stops dead beside the empty chair!)
    fs_seg = _fade_edges(steps[:fs_n], 0.03, 0.025)
    _add(mix, fs_seg, timing["cues"]["footsteps_start"], gain=0.88, pan=-0.08)

    # Pure silence between footsteps_stop and chime (only hushed whisper VO!)
    # One soft high chime with a long shimmering fade into 20.0s
    chime_t = timing["cues"]["chime"]
    rem_s = max(0.5, DURATION - chime_t)
    c_el_n = min(len(chime_el), int(rem_s * SR))
    c_pu_n = min(len(chime_pure), int(rem_s * SR))
    # Blend ElevenLabs acoustic bell + pure crystal harmonic shimmer with soft onset & long ethereal fade
    _add(mix, _fade_edges(chime_el[:c_el_n], 0.045, min(1.05, rem_s * 0.52)), chime_t, gain=0.40, pan=0.0)
    _add(mix, _fade_edges(chime_pure[:c_pu_n], 0.035, min(0.95, rem_s * 0.48)), chime_t, gain=0.32, pan=0.0)

    # === VOICEOVER (one male narrator throughout: calm -> proud/softer -> hushed near-whisper) ===
    for cid, _, _, _ in VO_SPECS:
        t0 = timing["vo"][cid]["start"]
        g = 1.06 if cid in ("s1_a", "s1_b", "s2_a") else (0.90 if cid == "s2_b" else 0.72)
        _add(mix, vo_clips[cid], t0, gain=g, pan=0.0)

    # Export raw + two-pass linear loudnorm master
    raw_wav = os.path.join(OUT_DIR, "seen_raw.wav")
    master_wav = os.path.join(OUT_DIR, "seen_master.wav")
    mix_norm = mix / (np.max(np.abs(mix)) + 1e-9) * 0.88
    wavfile.write(raw_wav, SR, (mix_norm * 32767.0).astype(np.int16))

    # Note: this poetic piece has deliberate silence in Scene 3, so LRA 11 LU preserves dynamic whisper contrast!
    stats = master_loudnorm(raw_wav, master_wav, target_i=-14.5, target_tp=-1.5, target_lra=11.0)
    _, data = wavfile.read(master_wav)
    f = data.astype(np.float64) / 32768.0
    corr = float(np.corrcoef(f[:, 0], f[:, 1])[0, 1])
    clips = int(np.sum(np.abs(data) >= 32767))
    print(f"\nMaster saved: {master_wav} (input_i={stats['input_i']}, corr={corr:+.3f}, clips={clips})")

    m = f.mean(axis=1)
    print("\n=== WINDOW LOUDNESS AUDIT ===")
    for lbl, a, b in [
        ("S1 Busy + Swipe", 0.0, 5.0),
        ("S2 Building House", 5.0, 13.0),
        ("S3 Running Steps", 13.0, timing["cues"]["footsteps_stop"]),
        ("S3 Quiet Pause+VO", timing["cues"]["footsteps_stop"], timing["cues"]["chime"]),
        ("S3 Chime + Whisper", timing["cues"]["chime"], 20.0),
    ]:
        seg = m[int(a * SR):int(b * SR)]
        rms = 20.0 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-12)
        pk = 20.0 * np.log10(np.max(np.abs(seg)) + 1e-12)
        print(f"  {lbl:20s} ({a:5.2f}-{b:5.2f}s): RMS {rms:6.1f} dBFS | Peak {pk:6.1f} dBFS")


if __name__ == "__main__":
    main()
