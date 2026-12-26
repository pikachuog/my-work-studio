"""Natural studio-grade Foley & SFX builder for The Mirror Race V3.

Uses ElevenLabs Sound Effects (`eleven_text_to_sound_v2`) when ELEVENLABS_API_KEY is available in
studio_pipeline/.env (cached under out/sfx_cache/ so future renders need 0 API calls).
Every single hero AND giant footstep is locked directly to the actual biomechanical footstrike times.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import urllib.request
import urllib.error
from typing import Dict, List

import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly

from config import DURATION, OUT_DIR, STRIDE_HERO_PX, STRIDE_GIANT_PX, LANE_SCALE
from scene_plan import CUES, get_hero_x, get_giant_xs
from rig import get_biomech_footstrike_times

SR = 48000
N_SAMPLES = int(round(DURATION * SR))
SFX_CACHE = os.path.join(OUT_DIR, "sfx_cache")


def _load_elevenlabs_key() -> str:
    env_key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if env_key:
        return env_key
    env_path = os.path.abspath(os.path.join(OUT_DIR, "..", "..", "..", "studio_pipeline", ".env"))
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                s = line.strip()
                if s.startswith("ELEVENLABS_API_KEY="):
                    return s.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


def _fetch_sfx(name: str, prompt: str, duration_s: float, api_key: str, prompt_influence: float = 0.45) -> str:
    os.makedirs(SFX_CACHE, exist_ok=True)
    mp3_path = os.path.join(SFX_CACHE, f"{name}.mp3")
    wav_path = os.path.join(SFX_CACHE, f"{name}.wav")
    if os.path.exists(wav_path) and os.path.getsize(wav_path) > 4000:
        return wav_path

    if not api_key:
        raise RuntimeError("No ELEVENLABS_API_KEY found.")

    url = "https://api.elevenlabs.io/v1/sound-generation"
    payload = json.dumps({
        "text": prompt,
        "duration_seconds": duration_s,
        "prompt_influence": prompt_influence,
        "model_id": "eleven_text_to_sound_v2",
    }).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={
            "xi-api-key": api_key,
            "Content-Type": "application/json",
            "Accept": "audio/mpeg",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = resp.read()
        with open(mp3_path, "wb") as f:
            f.write(data)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="ignore")[:300]
        raise RuntimeError(f"ElevenLabs SFX '{name}' HTTP {e.code}: {body}")

    # Convert to 48 kHz stereo WAV for exact sample placement
    p = subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", mp3_path, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", wav_path],
        capture_output=True, text=True,
    )
    if p.returncode != 0:
        raise RuntimeError(f"FFmpeg decode failed for {name}: {p.stderr}")
    print(f"Fetched ElevenLabs SFX: {name} ({duration_s:.1f}s)")
    return wav_path


def _load_wav(path: str) -> np.ndarray:
    sr, data = wavfile.read(path)
    arr = data.astype(np.float64) / 32768.0
    if arr.ndim == 1:
        arr = np.stack([arr, arr], axis=1)
    if sr != SR:
        arr = resample_poly(arr, SR, sr, axis=0)
    # Trim leading near-silence so transient aligns tightly to exact footstrike / cue frame!
    return arr


def _trim_leading(arr: np.ndarray, thresh: float = 0.03) -> np.ndarray:
    mag = np.max(np.abs(arr), axis=1)
    peak = np.max(mag) + 1e-9
    idx = np.argmax(mag > peak * thresh)
    return arr[max(0, int(idx) - 240):]  # keep 5ms natural pre-attack


def _pitch_shift_simple(arr: np.ndarray, ratio: float) -> np.ndarray:
    n_out = max(16, int(round(len(arr) / ratio)))
    x_old = np.linspace(0.0, 1.0, len(arr))
    x_new = np.linspace(0.0, 1.0, n_out)
    out = np.empty((n_out, arr.shape[1]), dtype=np.float64)
    out[:, 0] = np.interp(x_new, x_old, arr[:, 0])
    out[:, 1] = np.interp(x_new, x_old, arr[:, 1])
    return out


def _add(mix: np.ndarray, clip: np.ndarray, start_s: float, gain: float = 1.0, pan: float = 0.0) -> None:
    idx = int(round(start_s * SR))
    if idx >= N_SAMPLES or idx < 0:
        return
    n = min(len(clip), N_SAMPLES - idx)
    if n <= 0:
        return
    p = np.clip(pan, -1.0, 1.0)
    # Subtle natural stereo panning
    l_g = gain * np.cos((p + 1.0) * 0.25 * np.pi) * 1.414
    r_g = gain * np.sin((p + 1.0) * 0.25 * np.pi) * 1.414
    mix[idx:idx + n, 0] += clip[:n, 0] * l_g
    mix[idx:idx + n, 1] += clip[:n, 1] * r_g


def _add_loop(mix: np.ndarray, clip: np.ndarray, start_s: float, end_s: float, gain_curve: np.ndarray) -> None:
    i0 = int(round(start_s * SR))
    i1 = min(N_SAMPLES, int(round(end_s * SR)))
    pos = i0
    clen = len(clip)
    xf = min(int(0.5 * SR), clen // 4)
    while pos < i1:
        n = min(clen, i1 - pos)
        seg = clip[:n].copy()
        if n > xf * 2:
            seg[:xf] *= np.linspace(0.0, 1.0, xf)[:, None]
            seg[-xf:] *= np.linspace(1.0, 0.0, xf)[:, None]
        mix[pos:pos + n] += seg * gain_curve[pos:pos + n, None]
        pos += max(1, clen - xf)


def build_natural_mix(api_key: str) -> np.ndarray:
    specs = {
        "pistol": ("Single crisp track and field starting pistol shot outdoors in an empty stadium at night with natural concrete slapback echo, clean foley", 1.8),
        "step_rubber": ("Single natural athletic running shoe footstep on a rubber Olympic track surface, close clean foley recording, no reverb", 0.55),
        "step_heavy": ("Single heavy powerful sprinter footstep landing on rubber track with subtle rubber grip crunch, clean natural foley", 0.65),
        "trip_skid": ("Athlete tripping and skidding briefly knees and hands on a rubber running track surface, realistic natural foley", 1.2),
        "breath_tired": ("Single heavy tired runner exhale pant outdoors at night, realistic close quiet mic, natural", 1.6),
        "heartbeat": ("Single realistic muffled deep human heartbeat lub-dub, intimate quiet cinematic", 1.2),
        "whoosh_pass": ("Fast realistic wind rush air whoosh as a runner sprints past camera outdoors at night, natural", 0.9),
        "ribbon_snap": ("Taut fabric finish line tape snapping cleanly and fluttering in wind, crisp natural foley", 1.0),
        "stadium_night": ("Quiet empty outdoor athletic stadium at night, gentle cool night breeze ambience, peaceful minimal", 8.0),
        "score_rise": ("Emotional minimalist cinematic solo cello and soft felt piano chord swell rising gradually from quiet stillness to triumphant hopeful peak, warm acoustic studio recording, no drums", 22.0),
    }

    clips: Dict[str, np.ndarray] = {}
    for name, (prompt, dur) in specs.items():
        path = _fetch_sfx(name, prompt, dur, api_key)
        clips[name] = _trim_leading(_load_wav(path)) if name not in ("stadium_night", "score_rise") else _load_wav(path)

    # Normalize each SFX clip to healthy uniform peak before mixing
    for k in clips:
        pk = np.max(np.abs(clips[k])) + 1e-9
        clips[k] /= pk

    rng = np.random.default_rng(2026)
    mix = np.zeros((N_SAMPLES, 2), dtype=np.float64)
    t_all = np.arange(N_SAMPLES) / SR

    # 1. Night stadium breeze bed — dips cleanly into true stillness during 20.5 - 26.5s!
    amb_gain = np.interp(
        t_all,
        [0.0, 0.8, 19.8, 20.6, 26.4, 27.6, 44.5, 48.5, 53.5, 55.0],
        [0.09, 0.09, 0.075, 0.012, 0.012, 0.065, 0.11, 0.11, 0.08, 0.0],
    )
    _add_loop(mix, clips["stadium_night"], 0.0, DURATION, amb_gain)

    # 2. Starting pistol shot (frame-exact at 1.80s!)
    _add(mix, clips["pistol"], CUES["pistol_crack"], gain=0.92, pan=-0.12)

    # 3. EXACT biomechanically locked Hero footsteps!
    hero_steps: List[float] = []
    hero_steps += get_biomech_footstrike_times(get_hero_x, 1.85, 9.0, STRIDE_HERO_PX)
    hero_steps += get_biomech_footstrike_times(get_hero_x, 9.05, 12.6, STRIDE_HERO_PX)
    hero_steps += get_biomech_footstrike_times(get_hero_x, 14.15, 18.8, STRIDE_HERO_PX)
    hero_steps += get_biomech_footstrike_times(get_hero_x, 30.25, 49.0, STRIDE_HERO_PX)
    for idx, st in enumerate(hero_steps):
        var = _pitch_shift_simple(clips["step_rubber"], rng.uniform(0.93, 1.08))
        # Subtle L/R alternating foot pan + stronger punch during S8-S9 sprint!
        pan = -0.06 if idx % 2 == 0 else 0.06
        if st < 19.0:
            g = 0.34
        elif st < 38.0:
            g = 0.38
        else:
            g = 0.46
        _add(mix, var, st, gain=g * rng.uniform(0.88, 1.12), pan=pan)

    # 4. EXACT Giant footsteps during S1-S3 (deep, heavier, subtly panned left/back)
    for gi in (0, 1, 2):
        g_func = lambda t, _i=gi: get_giant_xs(t)[_i]
        g_steps = get_biomech_footstrike_times(g_func, 1.9, 8.8, STRIDE_GIANT_PX * LANE_SCALE[gi])
        g_steps += get_biomech_footstrike_times(g_func, 9.05, 14.8, STRIDE_GIANT_PX * LANE_SCALE[gi])
        for st in g_steps:
            # Slightly distant gain so giants feel massive but behind the foreground hero
            var = _pitch_shift_simple(clips["step_heavy"], rng.uniform(0.82, 0.96))
            _add(mix, var, st, gain=0.16, pan=-0.22 + gi * 0.08)

    # 5. Trip & skid at 12.6s + push-up breathing
    _add(mix, clips["trip_skid"], CUES["trip_impact"], gain=0.68, pan=0.05)
    _add(mix, clips["breath_tired"], 13.5, gain=0.28, pan=0.0)
    _add(mix, clips["breath_tired"], 19.2, gain=0.34, pan=0.0)

    # 6. Silence window (20.5 - 26.5s): ONLY single soft natural heartbeat at 24.8s!
    _add(mix, clips["heartbeat"], CUES["heartbeat"], gain=0.44, pan=0.0)

    # 7. Emotional acoustic cello + piano swell rising from 30.2s -> 52.2s, gently faded to 55.0s!
    score = clips["score_rise"].copy()
    score_len = len(score)
    s_t = np.arange(score_len) / SR
    # Smooth rise from quiet start, peaking strongly during S9 breakthrough (45.0-48.5s -> offset 14.8-18.3s!)
    dyn = np.interp(
        s_t,
        [0.0, 2.5, 8.0, 12.5, 15.2, 17.6, 19.8, 22.0],
        [0.0, 0.28, 0.50, 0.72, 1.05, 1.12, 0.65, 0.0],
    )
    score *= dyn[:, None]
    _add(mix, score, 30.2, gain=0.72)

    # 8. Soft natural air whooshes on overtaking the ghost & blowing past all 3 giants!
    _add(mix, _pitch_shift_simple(clips["whoosh_pass"], 1.12), CUES["pass_day1"] - 0.12, gain=0.32, pan=0.0)
    _add(mix, _pitch_shift_simple(clips["whoosh_pass"], 1.04), CUES["pass_day30"] - 0.12, gain=0.38, pan=0.0)
    _add(mix, _pitch_shift_simple(clips["whoosh_pass"], 0.96), CUES["pass_day100"] - 0.12, gain=0.42, pan=0.0)

    _add(mix, _pitch_shift_simple(clips["whoosh_pass"], 0.90), CUES["pass_giant_1"] - 0.10, gain=0.58, pan=-0.28)
    _add(mix, _pitch_shift_simple(clips["whoosh_pass"], 0.85), CUES["pass_giant_2"] - 0.10, gain=0.76, pan=0.0)
    _add(mix, _pitch_shift_simple(clips["whoosh_pass"], 0.94), CUES["pass_giant_3"] - 0.10, gain=0.62, pan=0.28)

    # 9. Natural fabric finish ribbon snap right on contact (49.0s!)
    _add(mix, clips["ribbon_snap"], CUES["ribbon_break"], gain=0.62, pan=0.0)

    return mix


def master_two_pass_loudnorm(in_wav: str, out_wav: str, target_i: float = -14.0, target_tp: float = -1.8, target_lra: float = 9.0) -> dict:
    p1 = subprocess.run(
        ["ffmpeg", "-y", "-i", in_wav, "-af", f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    m = re.search(r"\{\s*\"input_i\".*?\}", p1.stderr, flags=re.S)
    if not m:
        raise RuntimeError(f"Loudnorm pass 1 failed:\n{p1.stderr[-1200:]}")
    stats = json.loads(m.group(0))
    af = (
        f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:"
        f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
        f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']}:linear=true:print_format=summary"
    )
    p2 = subprocess.run(["ffmpeg", "-y", "-i", in_wav, "-af", af, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", out_wav], capture_output=True, text=True)
    if p2.returncode != 0:
        raise RuntimeError(f"Loudnorm pass 2 failed:\n{p2.stderr[-1200:]}")
    return stats


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    api_key = _load_elevenlabs_key()
    raw_wav = os.path.join(OUT_DIR, "sound_raw_v3.wav")
    master_wav = os.path.join(OUT_DIR, "sound_master_v3.wav")

    print("Building natural frame-synced Foley & soundtrack (ElevenLabs SFX)...")
    mix = build_natural_mix(api_key)
    mix_norm = mix / (np.max(np.abs(mix)) + 1e-9) * 0.88
    wavfile.write(raw_wav, SR, (mix_norm * 32767.0).astype(np.int16))

    print("Mastering two-pass linear loudnorm (-14 LUFS, -1.8 dBTP)...")
    stats = master_two_pass_loudnorm(raw_wav, master_wav)
    _, data = wavfile.read(master_wav)
    f = data.astype(np.float64) / 32768.0
    corr = float(np.corrcoef(f[:, 0], f[:, 1])[0, 1])
    clips = int(np.sum(np.abs(data) >= 32767))
    print(f"V3 master saved: {master_wav} (input_i={stats['input_i']}, corr={corr:+.3f}, clips={clips})")


if __name__ == "__main__":
    main()
