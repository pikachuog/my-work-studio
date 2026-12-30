"""VO-First Lock + Full Sound Design & Seamless 36s Loop Mastering for 'One Brick'.

Generates calm, low, friendly male narration (Brian), measures exact clip durations,
locks every 3-5 word caption chunk to exact spoken timestamps, fetches ElevenLabs
SFX & warm solo piano stems, mixes all 6 scenes to the exact script sound cues,
and masters with two-pass linear loudnorm (-14.0 LUFS, <= -1.5 dBTP).
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import urllib.request
from typing import Dict, List, Tuple

import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly, butter, sosfiltfilt

from config import DURATION, OUT_DIR, SFX_CACHE, VO_CACHE, VOICE_ID

SR = 48000
N_SAMPLES = int(round(DURATION * SR))

# Split VO into exact phrase segments so every scripted pause & vocal shift hits cleanly!
# (id, spoken_text, voice_settings, caption_chunks_3_to_5_words)
VO_SEGMENTS = [
    # Scene 1 (0:00-0:05)
    (
        "s1_a",
        "You don't actually want a new year.",
        {"stability": 0.72, "similarity_boost": 0.85, "style": 0.12, "speed": 1.06},
        [("You don't actually want", 0.0, 0.56, ""), ("a new year.", 0.56, 1.0, "")],
    ),
    (
        "s1_b",
        "You want permission to forgive yourself for the last one.",
        {"stability": 0.78, "similarity_boost": 0.86, "style": 0.08, "speed": 1.06},
        [
            ("You want permission to", 0.0, 0.36, ""),
            ("forgive yourself", 0.36, 0.68, "forgive yourself"),
            ("for the last one.", 0.68, 1.0, ""),
        ],
    ),
    # Scene 2 (0:05-0:11)
    (
        "s2_a",
        "So you wait. For midnight. For Monday.",
        {"stability": 0.74, "similarity_boost": 0.85, "style": 0.12, "speed": 0.96},
        [
            ("So you wait.", 0.0, 0.34, ""),
            ("For midnight. For Monday.", 0.34, 1.0, ""),
        ],
    ),
    (
        "s2_b",
        "For a version of you that finally feels ready.",
        {"stability": 0.76, "similarity_boost": 0.85, "style": 0.10, "speed": 0.96},
        [
            ("For a version of you", 0.0, 0.52, ""),
            ("that finally feels ready.", 0.52, 1.0, ""),
        ],
    ),
    # Scene 3 (0:11-0:17)
    (
        "s3_a",
        "January first arrives.",
        {"stability": 0.78, "similarity_boost": 0.86, "style": 0.08, "speed": 0.92},
        [("January first arrives.", 0.0, 1.0, "")],
    ),
    (
        "s3_b",
        "Same room. Same habits. Same you.",
        {"stability": 0.80, "similarity_boost": 0.86, "style": 0.10, "speed": 0.90},
        [
            ("Same room. Same habits.", 0.0, 0.66, ""),
            ("Same you.", 0.66, 1.0, "you."),
        ],
    ),
    # Scene 4 (0:17-0:24)
    (
        "s4_a",
        "Because a date can't change you.",
        {"stability": 0.76, "similarity_boost": 0.86, "style": 0.10, "speed": 0.94},
        [
            ("Because a date", 0.0, 0.48, ""),
            ("can't change you.", 0.48, 1.0, ""),
        ],
    ),
    (
        "s4_b",
        "It can only count you.",
        {"stability": 0.78, "similarity_boost": 0.86, "style": 0.08, "speed": 0.92},
        [("It can only count you.", 0.0, 1.0, "")],
    ),
    # Scene 5 (0:24-0:31)
    (
        "s5_a",
        "So forgive the year.",
        {"stability": 0.76, "similarity_boost": 0.86, "style": 0.12, "speed": 0.92},
        [("So forgive the year.", 0.0, 1.0, "")],
    ),
    (
        "s5_b",
        "Keep one lesson. And build.",
        {"stability": 0.62, "similarity_boost": 0.86, "style": 0.24, "speed": 0.92},
        [
            ("Keep one lesson.", 0.0, 0.58, ""),
            ("And build.", 0.58, 1.0, "And build."),
        ],
    ),
    # Scene 6 (0:31-0:36) — Seamless loop into Scene 1!
    (
        "s6_a",
        "Don't wait for midnight. Start tonight, because...",
        {"stability": 0.70, "similarity_boost": 0.86, "style": 0.15, "speed": 0.95},
        [
            ("Don't wait for midnight.", 0.0, 0.52, ""),
            ("Start tonight, because...", 0.52, 1.0, ""),
        ],
    ),
]

# ElevenLabs Sound Effects & Stripped-Back Warm Solo Piano
SFX_SPECS = {
    "page_flip": (
        "One crisp heavy paper calendar page flipping loudly over in a quiet room, tactile thick paper whoosh and settle, clean studio foley",
        1.5,
        0.55,
    ),
    "spotlight_spark": (
        "Heavy overhead theatre spotlight switch click followed by a brief electrical buzz, crisp sparking crackle, and dying power fizzle down to silence, studio foley",
        2.5,
        0.55,
    ),
    "low_drone": (
        "Subtle deep melancholic dark ambient room drone in C minor, very minimal quiet atmospheric tension bed, no drums, no melody",
        18.0,
        0.45,
    ),
    "paper_slaps": (
        "Multiple soft sticky note papers slapping gently onto wood floor and desk one after another at uneven intervals, clean intimate room foley",
        6.5,
        0.50,
    ),
    "muffled_fireworks": (
        "Distant muffled New Year fireworks booming and softly crackling outside behind a closed glass window in a quiet dark room, atmospheric cinema foley",
        5.5,
        0.55,
    ),
    "low_wind_stone": (
        "Quiet cold room silence with very soft low wind draft outside and one heavy gritty red clay brick shifting solidly against stone rubble, intimate studio foley",
        6.5,
        0.50,
    ),
    "dust_puff": (
        "One gentle short human breath blowing light dust off a stone brick in a quiet room, soft airy puff, clean foley",
        1.5,
        0.55,
    ),
    "brick_thud": (
        "One single deep solid satisfying heavy clay brick placed firmly down onto a wooden floor, resonant clean thud with zero echo, studio foley",
        1.5,
        0.60,
    ),
    "warm_piano": (
        "Warm stripped-back intimate solo acoustic felt piano playing slow hopeful restrained chords in C major, sparse emotional minimalist film score, thinning gracefully to a single quiet lingering note at the end, no drums, no strings, no vocals",
        12.5,
        0.50,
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


def _urlopen_retry(req: urllib.request.Request, retries: int = 3) -> bytes:
    import time as _t
    last_err = None
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as e:
            last_err = e
            _t.sleep(2.0 * (attempt + 1))
    raise last_err


def _fetch_vo(cid: str, text: str, vs: dict, api_key: str) -> str:
    os.makedirs(VO_CACHE, exist_ok=True)
    mp3 = os.path.join(VO_CACHE, f"{cid}.mp3")
    wav = os.path.join(VO_CACHE, f"{cid}.wav")
    if os.path.exists(wav) and os.path.getsize(wav) > 4000:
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
        headers={"xi-api-key": api_key, "Content-Type": "application/json", "Accept": "audio/mpeg"},
        method="POST",
    )
    with open(mp3, "wb") as f:
        f.write(_urlopen_retry(req))
    _decode(mp3, wav)
    print(f"Fetched VO [{cid}]: {text!r}", flush=True)
    return wav


def _fetch_sfx(name: str, prompt: str, dur_s: float, infl: float, api_key: str) -> str:
    os.makedirs(SFX_CACHE, exist_ok=True)
    mp3 = os.path.join(SFX_CACHE, f"{name}.mp3")
    wav = os.path.join(SFX_CACHE, f"{name}.wav")
    if os.path.exists(wav) and os.path.getsize(wav) > 4000:
        return wav
    req = urllib.request.Request(
        "https://api.elevenlabs.io/v1/sound-generation",
        data=json.dumps({
            "text": prompt,
            "duration_seconds": dur_s,
            "prompt_influence": infl,
            "model_id": "eleven_text_to_sound_v2",
        }).encode("utf-8"),
        headers={"xi-api-key": api_key, "Content-Type": "application/json", "Accept": "audio/mpeg"},
        method="POST",
    )
    with open(mp3, "wb") as f:
        f.write(_urlopen_retry(req))
    _decode(mp3, wav)
    print(f"Fetched SFX [{name}] ({dur_s:.1f}s)", flush=True)
    return wav


def _trim(arr: np.ndarray, thresh: float = 0.025, pre: int = 800, post: int = 1600) -> np.ndarray:
    mag = np.max(np.abs(arr), axis=1)
    pk = float(np.max(mag) + 1e-9)
    idx = np.where(mag > pk * thresh)[0]
    if len(idx) == 0:
        return arr
    return arr[max(0, int(idx[0]) - pre):min(len(arr), int(idx[-1]) + post)]


def _load_wav(path: str, trim: bool = False) -> np.ndarray:
    sr, data = wavfile.read(path)
    arr = data.astype(np.float64) / 32768.0
    if arr.ndim == 1:
        arr = np.stack([arr, arr], axis=1)
    if sr != SR:
        arr = resample_poly(arr, SR, sr, axis=0)
    if trim:
        arr = _trim(arr)
    return arr


def _atempo_wav(src_wav: str, factor: float) -> np.ndarray:
    """Pitch-safe FFmpeg atempo adjustment if a clip needs minor timing trim to fit scene cleanly."""
    tmp = src_wav.replace(".wav", f"_t{int(factor * 100)}.wav")
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", src_wav, "-af", f"atempo={factor:.4f}", "-ar", str(SR), "-ac", "2", tmp],
        check=True,
    )
    return _load_wav(tmp, trim=True)


def _rms_norm(arr: np.ndarray, target_db: float) -> np.ndarray:
    rms = float(np.sqrt(np.mean(arr ** 2)) + 1e-9)
    out = arr * ((10.0 ** (target_db / 20.0)) / rms)
    pk = float(np.max(np.abs(out)))
    if pk > 0.88:
        out = np.tanh(out / 0.88) * 0.88
    return out


def _fade(arr: np.ndarray, in_s: float = 0.02, out_s: float = 0.06) -> np.ndarray:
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
    off = 0
    if idx < 0:
        off = -idx
        idx = 0
    n = min(len(clip) - off, N_SAMPLES - idx)
    if n <= 0:
        return
    p = float(np.clip(pan, -1.0, 1.0))
    gl = np.cos((p + 1.0) * 0.25 * np.pi) * 1.414
    gr = np.sin((p + 1.0) * 0.25 * np.pi) * 1.414
    seg = clip[off:off + n]
    mix[idx:idx + n, 0] += seg[:, 0] * gain * gl
    mix[idx:idx + n, 1] += seg[:, 1] * gain * gr


def _cosine_curve(t_arr: np.ndarray, pts: list[tuple[float, float]]) -> np.ndarray:
    out = np.zeros_like(t_arr)
    for i in range(len(pts) - 1):
        t0, v0 = pts[i]
        t1, v1 = pts[i + 1]
        m = (t_arr >= t0) & (t_arr < t1)
        u = (t_arr[m] - t0) / max(1e-6, t1 - t0)
        out[m] = v0 + (v1 - v0) * (0.5 - 0.5 * np.cos(u * np.pi))
    out[t_arr >= pts[-1][0]] = pts[-1][1]
    out[t_arr < pts[0][0]] = pts[0][1]
    return out


def _synth_clock_tick(is_tock: bool = False) -> np.ndarray:
    """Crisp mechanical wall-clock wooden/metal escapement tick-tock for exact rhythmic acceleration & dead stop."""
    n = int(0.065 * SR)
    t = np.arange(n) / SR
    f1 = 1850.0 if not is_tock else 1480.0
    f2 = 3420.0 if not is_tock else 2790.0
    rng = np.random.default_rng(101 if not is_tock else 202)
    click = rng.normal(0.0, 1.0, n) * np.exp(-t / 0.0022)
    body = (
        0.65 * np.sin(2 * np.pi * f1 * t) * np.exp(-t / 0.0065)
        + 0.35 * np.sin(2 * np.pi * f2 * t) * np.exp(-t / 0.0038)
        + 0.45 * click
    )
    # High-pass gently at 260 Hz so it stays crisp and never muddy
    sos = butter(2, 260.0 / (SR * 0.5), btype="highpass", output="sos")
    sig = sosfiltfilt(sos, body)
    return np.stack([sig, sig * 0.96], axis=1)


def _place_clock_ticks(mix: np.ndarray, duck: np.ndarray) -> List[float]:
    """Precision clock ticking:
    - Scene 1 (0.0-5.0s): steady loud 1.0 Hz tick
    - Scene 2 (5.0-11.0s): accelerates smoothly from 1.0 Hz -> 2.8 Hz (building urgency!)
    - Scene 3 (11.0-13.2s): tense fast ticking -> STOPS DEAD at 13.25s right before 'Same room...'!
    - Scene 4 & 5 (13.25-33.0s): ZERO ticking!
    - Scene 6 (33.0-36.0s): steady 1.0 Hz ticking returns (at 33.0, 34.0, 35.0 -> loops seamlessly into 0.0s!)
    """
    tick_hi = _rms_norm(_synth_clock_tick(False), -18.0)
    tick_lo = _rms_norm(_synth_clock_tick(True), -18.5)
    tick_times: List[float] = []

    # 0.0 -> 13.25s
    t = 0.0
    idx = 0
    while t < 13.25:
        tick_times.append(round(t, 3))
        sample_i = min(N_SAMPLES - 1, int(t * SR))
        dk = float(duck[sample_i])
        if t < 5.0:
            gain = 0.52 * max(0.70, dk)
            dt = 1.00
        elif t < 11.0:
            u = (t - 5.0) / 6.0
            gain = (0.48 + 0.20 * u) * max(0.68, dk)
            dt = 1.00 - 0.64 * (u ** 1.15)  # 1.0s -> 0.36s!
        else:
            gain = 0.56 * max(0.65, dk)
            dt = 0.36
        _add(mix, tick_hi if idx % 2 == 0 else tick_lo, t, gain=gain, pan=0.06 if idx % 2 == 0 else -0.06)
        t += dt
        idx += 1

    # Seamless return of ticking in Scene 6 (33.0, 34.0, 35.0 -> lands cleanly on 36.0 == 0.0!)
    for k, tt in enumerate([33.0, 34.0, 35.0]):
        tick_times.append(tt)
        u = (k + 1) / 3.0
        _add(mix, tick_hi if k % 2 == 0 else tick_lo, tt, gain=0.26 + 0.24 * u, pan=0.04)

    return tick_times


def master_loudnorm(in_wav: str, out_wav: str, target_i: float = -14.0, target_tp: float = -2.0, target_lra: float = 10.0) -> dict:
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
        raise RuntimeError("ELEVENLABS_API_KEY not found in env or .env")

    # 1. Fetch & measure all 11 VO phrase clips
    vo_clips: Dict[str, np.ndarray] = {}
    vo_durs: Dict[str, float] = {}
    for cid, text, vs, _ in VO_SEGMENTS:
        wp = _fetch_vo(cid, text, vs, api_key)
        arr = _load_wav(wp, trim=True)
        dur = len(arr) / SR

        # Gentle pitch-safe pace check only if Scene 1 overflows 5.0s
        if cid == "s1_a" and dur > 1.95:
            arr = _atempo_wav(wp, min(1.16, dur / 1.85))
        elif cid == "s1_b" and dur > 2.65:
            arr = _atempo_wav(wp, min(1.16, dur / 2.55))

        # Apply exact script vocal dynamics:
        # - soften on last six words of Scene 1 ("forgive yourself for the last one.")
        if cid == "s1_b":
            n = len(arr)
            soft_env = _cosine_curve(np.linspace(0.0, 1.0, n), [(0.0, 1.0), (0.38, 1.0), (0.58, 0.78), (1.0, 0.76)])
            arr = arr * soft_env[:, None]
            arr = _rms_norm(arr, -16.0)
        elif cid == "s5_b":
            # Raise slightly on "And build."
            n = len(arr)
            rise_env = _cosine_curve(np.linspace(0.0, 1.0, n), [(0.0, 0.94), (0.55, 0.98), (0.72, 1.15), (1.0, 1.15)])
            arr = arr * rise_env[:, None]
            arr = _rms_norm(arr, -14.8)
        elif cid in ("s3_b", "s4_a", "s4_b"):
            arr = _rms_norm(arr, -15.8)
        else:
            arr = _rms_norm(arr, -15.2)

        arr = _fade(arr, 0.015, 0.055)
        vo_clips[cid] = arr
        vo_durs[cid] = len(arr) / SR

    # 2. Compute exact scene-locked VO placement (zero bleed across scenes, seamless loop at 36.0s!)
    # Scene 1 (0.00 - 5.00s): 0.12s hook start -> pause -> s1_b ends <= 4.92s
    s1a_s = 0.12
    s1a_e = s1a_s + vo_durs["s1_a"]
    s1_gap = max(0.32, min(0.55, 4.90 - s1a_e - vo_durs["s1_b"]))
    s1b_s = s1a_e + s1_gap
    s1b_e = s1b_s + vo_durs["s1_b"]

    # Scene 2 (5.00 - 11.00s): s2_a -> pause -> s2_b
    s2a_s = 5.35
    s2a_e = s2a_s + vo_durs["s2_a"]
    s2_gap = max(0.45, min(0.85, 10.75 - s2a_e - vo_durs["s2_b"]))
    s2b_s = s2a_e + s2_gap
    s2b_e = s2b_s + vo_durs["s2_b"]

    # Scene 3 (11.00 - 17.00s): "January first arrives." -> LONG PAUSE (1.55s!) -> "Same room. Same habits. Same you."
    s3a_s = 11.35
    s3a_e = s3a_s + vo_durs["s3_a"]
    s3b_s = min(16.70 - vo_durs["s3_b"], s3a_e + 1.65)
    s3b_e = s3b_s + vo_durs["s3_b"]
    tick_stop_t = max(s3a_e + 0.45, s3b_s - 0.35)  # Ticking stops dead right before "Same room..."!

    # Scene 4 (17.00 - 24.00s): "Because a date can't change you." -> pause -> "It can only count you."
    s4a_s = 17.55
    s4a_e = s4a_s + vo_durs["s4_a"]
    s4b_s = min(23.50 - vo_durs["s4_b"], s4a_e + 1.05)
    s4b_e = s4b_s + vo_durs["s4_b"]

    # Scene 5 (24.00 - 31.00s): "So forgive the year." -> pause -> "Keep one lesson. And build."
    s5a_s = 24.85
    s5a_e = s5a_s + vo_durs["s5_a"]
    s5b_s = min(30.50 - vo_durs["s5_b"], s5a_e + 1.05)
    s5b_e = s5b_s + vo_durs["s5_b"]

    # Scene 6 (31.00 - 36.00s): "Don't wait for midnight. Start tonight, because..." ending right at 35.88s for seamless loop!
    s6a_s = max(31.45, 35.88 - vo_durs["s6_a"])
    s6a_e = s6a_s + vo_durs["s6_a"]

    vo_times = {
        "s1_a": (s1a_s, s1a_e),
        "s1_b": (s1b_s, s1b_e),
        "s2_a": (s2a_s, s2a_e),
        "s2_b": (s2b_s, s2b_e),
        "s3_a": (s3a_s, s3a_e),
        "s3_b": (s3b_s, s3b_e),
        "s4_a": (s4a_s, s4a_e),
        "s4_b": (s4b_s, s4b_e),
        "s5_a": (s5a_s, s5a_e),
        "s5_b": (s5b_s, s5b_e),
        "s6_a": (s6a_s, s6a_e),
    }

    # Build exact 3-5 word caption timeline locked to VO phrase timing
    captions = []
    for cid, _, _, chunks in VO_SEGMENTS:
        t0, t1 = vo_times[cid]
        d = t1 - t0
        for txt, u0, u1, emph in chunks:
            captions.append({
                "id": cid,
                "text": txt,
                "emphasis": emph,
                "start": round(t0 + d * u0, 3),
                "end": round(t0 + d * u1 + 0.08, 3),
            })
    # Ensure zero caption overlap
    for i in range(len(captions) - 1):
        if captions[i]["end"] > captions[i + 1]["start"] - 0.04:
            captions[i]["end"] = round(captions[i + 1]["start"] - 0.04, 3)

    cues = {
        "cal_flip_fwd": 0.45,
        "spotlight_on": 1.70,
        "spotlight_spark_die": 2.35,
        "notes_start": 5.30,
        "fireworks_start": 11.15,
        "tick_stop": round(tick_stop_t, 3),
        "stone_shift": 19.60,
        "dust_puff": 26.10,
        "brick_thud": 28.58,
        "piano_enter": 24.40,
        "cal_flip_back": 32.35,
    }

    timing = {
        "vo": {k: {"start": round(a, 3), "end": round(b, 3), "dur": round(b - a, 3)} for k, (a, b) in vo_times.items()},
        "cues": cues,
        "captions": captions,
    }
    with open(os.path.join(OUT_DIR, "timing_lock.json"), "w", encoding="utf-8") as f:
        json.dump(timing, f, indent=2)

    print("\n=== ONE BRICK VO TIMING LOCK ===")
    for k, (a, b) in vo_times.items():
        print(f"  {k:5s}: {a:6.3f}s -> {b:6.3f}s (dur {b - a:.3f}s)")
    print("Cues:", cues)

    # 3. Fetch ElevenLabs SFX & warm solo piano stems
    sfx: Dict[str, np.ndarray] = {}
    for name, (prompt, dur, infl) in SFX_SPECS.items():
        wp = _fetch_sfx(name, prompt, dur, infl, api_key)
        sfx[name] = _load_wav(wp, trim=(name in ("page_flip", "spotlight_spark", "dust_puff", "brick_thud")))

    page_flip = _fade(_rms_norm(sfx["page_flip"], -16.5), 0.01, 0.12)
    spark = _fade(_rms_norm(sfx["spotlight_spark"], -15.5), 0.008, 0.18)
    drone = _fade(_rms_norm(sfx["low_drone"], -24.5), 0.45, 0.60)
    slaps = _fade(_rms_norm(sfx["paper_slaps"], -21.0), 0.08, 0.25)
    fireworks = _fade(_rms_norm(sfx["muffled_fireworks"], -19.5), 0.18, 0.55)
    wind_stone = _fade(_rms_norm(sfx["low_wind_stone"], -22.5), 0.30, 0.50)
    dust_puff = _fade(_rms_norm(sfx["dust_puff"], -19.5), 0.02, 0.15)
    brick_thud = _fade(_rms_norm(sfx["brick_thud"], -13.5), 0.005, 0.14)
    piano = _fade(_rms_norm(sfx["warm_piano"], -17.5), 0.55, 1.35)

    # 4. Assemble full 36.0s cinematic stereo mix
    mix = np.zeros((N_SAMPLES, 2), dtype=np.float64)

    # Smooth VO sidechain ducking
    duck = np.ones(N_SAMPLES, dtype=np.float64)
    for _, (a, b) in vo_times.items():
        i0 = max(0, int((a - 0.16) * SR))
        i1 = min(N_SAMPLES, int((b + 0.22) * SR))
        fd = int(0.16 * SR)
        if i1 - i0 > 2 * fd:
            d = np.ones(i1 - i0)
            d[:fd] = np.cos(np.linspace(0.0, np.pi * 0.5, fd)) * 0.36 + 0.64
            d[fd:-fd] = 0.64
            d[-fd:] = np.sin(np.linspace(0.0, np.pi * 0.5, fd)) * 0.36 + 0.64
            duck[i0:i1] = np.minimum(duck[i0:i1], d)

    # Precision rhythmic clock ticking (0-13.25s accelerating -> dead stop; returns 33-36s for loop!)
    _place_clock_ticks(mix, duck)

    # 0-17s low drone tension bed (stops cleanly at 17.0s into Scene 4 near-silence!)
    dr_n = min(len(drone), int(17.2 * SR))
    dr_env = _cosine_curve(np.arange(dr_n) / SR, [
        (0.0, 0.45), (1.2, 0.60), (11.0, 0.72), (tick_stop_t, 0.65), (tick_stop_t + 0.25, 0.28), (16.5, 0.22), (17.15, 0.0),
    ])
    _add(mix, drone[:dr_n] * (dr_env * duck[:dr_n])[:, None], 0.0, gain=0.68)

    # Scene 1 SFX: giant calendar flip + spotlight spark/fizzle
    _add(mix, page_flip, cues["cal_flip_fwd"], gain=0.92, pan=-0.08)
    _add(mix, spark, cues["spotlight_spark_die"], gain=0.95, pan=0.05)

    # Scene 2 SFX: sticky notes slapping gently around him (5.3-10.9s)
    sl_n = min(len(slaps), int(5.6 * SR))
    sl_env = _cosine_curve(np.arange(sl_n) / SR, [(0.0, 0.0), (0.3, 0.75), (5.0, 0.78), (5.55, 0.0)])
    i0 = int(5.3 * SR)
    _add(mix, slaps[:sl_n] * (sl_env * np.clip(duck[i0:i0 + sl_n], 0.72, 1.0))[:, None], 5.3, gain=0.72, pan=0.14)

    # Scene 3 SFX: muffled fireworks outside window (11.15-16.4s)
    fw_n = min(len(fireworks), int(5.2 * SR))
    fw_env = _cosine_curve(np.arange(fw_n) / SR, [(0.0, 0.0), (0.35, 0.85), (2.2, 0.78), (4.4, 0.28), (5.15, 0.0)])
    i0 = int(11.15 * SR)
    _add(mix, fireworks[:fw_n] * (fw_env * duck[i0:i0 + fw_n])[:, None], 11.15, gain=0.78, pan=-0.22)

    # Scene 4 SFX: near silence + low wind + one stone shifting (17.2-23.8s)
    ws_n = min(len(wind_stone), int(6.5 * SR))
    ws_env = _cosine_curve(np.arange(ws_n) / SR, [(0.0, 0.0), (0.6, 0.55), (2.6, 0.85), (5.5, 0.45), (6.45, 0.0)])
    i0 = int(17.2 * SR)
    _add(mix, wind_stone[:ws_n] * (ws_env * np.clip(duck[i0:i0 + ws_n], 0.75, 1.0))[:, None], 17.2, gain=0.65, pan=0.10)

    # Scene 5 SFX: dust puff (26.25s) + solid brick thud (27.35s) + warm stripped-back solo piano (24.4-35.8s)!
    _add(mix, dust_puff, cues["dust_puff"], gain=0.75, pan=0.0)
    _add(mix, brick_thud, cues["brick_thud"], gain=1.18, pan=0.0)

    # Warm solo piano enters 24.4s -> blooms softly on brick thud 27.35s -> thins out gracefully by 35.6s into ticking!
    p_len = min(len(piano), int(11.5 * SR))
    pt = np.arange(p_len) / SR
    p_env = _cosine_curve(pt, [
        (0.0, 0.0), (1.1, 0.55), (3.0, 0.92), (5.5, 0.98), (7.8, 0.72), (9.8, 0.34), (11.35, 0.0),
    ])
    i0 = int(cues["piano_enter"] * SR)
    i1 = min(N_SAMPLES, i0 + p_len)
    _add(mix, piano[:i1 - i0] * (p_env[:i1 - i0] * duck[i0:i1])[:, None], cues["piano_enter"], gain=0.86)

    # Scene 6 SFX: giant calendar flips back Dec 31 (32.35s)
    _add(mix, page_flip, cues["cal_flip_back"], gain=0.78, pan=-0.06)

    # Voiceover (calm, low, unhurried male friend throughout!)
    for cid, _, _, _ in VO_SEGMENTS:
        t0, _ = vo_times[cid]
        _add(mix, vo_clips[cid], t0, gain=1.08, pan=0.0)

    raw_wav = os.path.join(OUT_DIR, "one_brick_raw.wav")
    master_wav = os.path.join(OUT_DIR, "one_brick_master.wav")
    mix_norm = mix / (np.max(np.abs(mix)) + 1e-9) * 0.88
    wavfile.write(raw_wav, SR, (mix_norm * 32767.0).astype(np.int16))
    stats = master_loudnorm(raw_wav, master_wav, target_i=-14.0, target_tp=-2.0, target_lra=9.5)
    _, data = wavfile.read(master_wav)
    f = data.astype(np.float64) / 32768.0
    corr = float(np.corrcoef(f[:, 0], f[:, 1])[0, 1])
    clips = int(np.sum(np.abs(data) >= 32767))
    print(f"\nMaster saved: {master_wav} (input_i={stats['input_i']}, corr={corr:+.3f}, clips={clips})")

    m = f.mean(axis=1)
    print("\n=== WINDOW LOUDNESS AUDIT ===")
    for lbl, a, b in [
        ("S1 Hook + Spark", 0.0, 5.0),
        ("S2 Waiting + Notes", 5.0, 11.0),
        ("S3 Fireworks -> Stop", 11.0, 17.0),
        ("S4 Silence + Bricks", 17.0, 24.0),
        ("S5 Brick Glow + Piano", 24.0, 31.0),
        ("S6 Wall + Loop Return", 31.0, 36.0),
    ]:
        seg = m[int(a * SR):int(b * SR)]
        rms = 20.0 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-12)
        pk = 20.0 * np.log10(np.max(np.abs(seg)) + 1e-12)
        print(f"  {lbl:22s} ({a:4.1f}-{b:4.1f}s): RMS {rms:6.1f} dBFS | Peak {pk:6.1f} dBFS")


if __name__ == "__main__":
    main()
