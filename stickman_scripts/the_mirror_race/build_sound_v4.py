"""V4 Sound & Narration Builder for The Mirror Race.

- Warm resonant British female narrator ('Cate') via ElevenLabs TTS explaining the story cleanly
  across 6 short poetic beats (saves exact spoken durations to out/vo_timings.json for caption sync!).
- Moderated natural rubber-track footsteps (hero ~0.15, giants ~0.075 — subtle, never overpowering!).
- Added missing subtle Foley moments: starting-block settle, disappointed heavy sighs, knee/cloth
  stand-up rustle, lane-dissolve shimmer, second block lock-in, and post-finish relieved exhale.
- Warm acoustic cello/piano swell peaking cleanly during the breakthrough climax.
- Two-pass linear loudnorm (-14 LUFS, -1.8 dBTP).
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import urllib.error
import urllib.request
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
VO_CACHE = os.path.join(OUT_DIR, "vo_cache")
VO_TIMINGS_PATH = os.path.join(OUT_DIR, "vo_timings.json")

# Cate — Resonant, Deep and Elegant (British female narrative storyteller)
VOICE_ID = "J64VNrjLE6uKFBKlxfSJ"

# Short poetic narration script synced directly to the story beats
VO_LINES = [
    ("vo1", 0.35,  "He kept racing people built bigger than him.", ""),
    ("vo2", 12.60, "And every time he chased their pace… he broke.", "broke."),
    ("vo3", 21.80, "Until he stopped looking left and right—and saw who he actually had to beat.", "actually"),
    ("vo4", 30.80, "Yesterday's version of himself.", "Yesterday's"),
    ("vo5", 44.00, "That's when everything changed.", "everything"),
    ("vo6", 50.80, "Stop racing them. Beat who you were yesterday.", "yesterday."),
]


def _load_key() -> str:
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


def _decode_to_wav(src_mp3: str, dst_wav: str) -> None:
    p = subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", src_mp3, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", dst_wav],
        capture_output=True, text=True,
    )
    if p.returncode != 0:
        raise RuntimeError(f"FFmpeg decode failed: {p.stderr}")


def _fetch_sfx(name: str, prompt: str, duration_s: float, api_key: str) -> str:
    os.makedirs(SFX_CACHE, exist_ok=True)
    mp3_path = os.path.join(SFX_CACHE, f"{name}.mp3")
    wav_path = os.path.join(SFX_CACHE, f"{name}.wav")
    if os.path.exists(wav_path) and os.path.getsize(wav_path) > 4000:
        return wav_path
    req = urllib.request.Request(
        "https://api.elevenlabs.io/v1/sound-generation",
        data=json.dumps({
            "text": prompt,
            "duration_seconds": duration_s,
            "prompt_influence": 0.45,
            "model_id": "eleven_text_to_sound_v2",
        }).encode("utf-8"),
        headers={"xi-api-key": api_key, "Content-Type": "application/json", "Accept": "audio/mpeg"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        with open(mp3_path, "wb") as f:
            f.write(resp.read())
    _decode_to_wav(mp3_path, wav_path)
    print(f"Fetched SFX: {name} ({duration_s:.1f}s)")
    return wav_path


def _fetch_vo(name: str, text: str, api_key: str) -> str:
    os.makedirs(VO_CACHE, exist_ok=True)
    mp3_path = os.path.join(VO_CACHE, f"{name}.mp3")
    wav_path = os.path.join(VO_CACHE, f"{name}.wav")
    if os.path.exists(wav_path) and os.path.getsize(wav_path) > 4000:
        return wav_path
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}",
        data=json.dumps({
            "text": text,
            "model_id": "eleven_multilingual_v2",
            "voice_settings": {
                "stability": 0.50,
                "similarity_boost": 0.78,
                "style": 0.24,
                "use_speaker_boost": True,
            },
        }).encode("utf-8"),
        headers={"xi-api-key": api_key, "Content-Type": "application/json", "Accept": "audio/mpeg"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        with open(mp3_path, "wb") as f:
            f.write(resp.read())
    _decode_to_wav(mp3_path, wav_path)
    print(f"Fetched VO: {name} -> {text}")
    return wav_path


def _load_wav(path: str, trim_leading: bool = False) -> np.ndarray:
    sr, data = wavfile.read(path)
    arr = data.astype(np.float64) / 32768.0
    if arr.ndim == 1:
        arr = np.stack([arr, arr], axis=1)
    if sr != SR:
        arr = resample_poly(arr, SR, sr, axis=0)
    if trim_leading:
        mag = np.max(np.abs(arr), axis=1)
        pk = np.max(mag) + 1e-9
        idx = int(np.argmax(mag > pk * 0.03))
        arr = arr[max(0, idx - 240):]
    return arr


def _pitch(arr: np.ndarray, ratio: float) -> np.ndarray:
    n_out = max(16, int(round(len(arr) / ratio)))
    xo = np.linspace(0.0, 1.0, len(arr))
    xn = np.linspace(0.0, 1.0, n_out)
    out = np.empty((n_out, arr.shape[1]), dtype=np.float64)
    out[:, 0] = np.interp(xn, xo, arr[:, 0])
    out[:, 1] = np.interp(xn, xo, arr[:, 1])
    return out


def _add(mix: np.ndarray, clip: np.ndarray, start_s: float, gain: float = 1.0, pan: float = 0.0) -> None:
    idx = int(round(start_s * SR))
    if idx >= N_SAMPLES or idx < 0:
        return
    n = min(len(clip), N_SAMPLES - idx)
    if n <= 0:
        return
    p = np.clip(pan, -1.0, 1.0)
    mix[idx:idx + n, 0] += clip[:n, 0] * gain * np.cos((p + 1.0) * 0.25 * np.pi) * 1.414
    mix[idx:idx + n, 1] += clip[:n, 1] * gain * np.sin((p + 1.0) * 0.25 * np.pi) * 1.414


def _add_loop(mix: np.ndarray, clip: np.ndarray, start_s: float, end_s: float, gain_curve: np.ndarray) -> None:
    i0, i1 = int(round(start_s * SR)), min(N_SAMPLES, int(round(end_s * SR)))
    pos, clen = i0, len(clip)
    xf = min(int(0.5 * SR), clen // 4)
    while pos < i1:
        n = min(clen, i1 - pos)
        seg = clip[:n].copy()
        if n > xf * 2:
            seg[:xf] *= np.linspace(0.0, 1.0, xf)[:, None]
            seg[-xf:] *= np.linspace(1.0, 0.0, xf)[:, None]
        mix[pos:pos + n] += seg * gain_curve[pos:pos + n, None]
        pos += max(1, clen - xf)


def build_v4_mix(api_key: str) -> np.ndarray:
    # Existing cached clips + 5 NEW subtle Foley clips for missing little actions & emotions!
    sfx_specs = {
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
        # NEW missing emotional & micro-action Foley!
        "sigh_disappointed": ("Quiet defeated disappointed young man heavy sigh exhale with shoulders dropping, subtle natural close mic, emotional", 1.8),
        "cloth_rustle": ("Soft athletic sportswear fabric cloth rustle as a runner stands up from sitting on a track, close natural foley", 1.0),
        "blocks_settle": ("Rubber running shoe pressing firmly into metallic starting block on track, crisp subtle click thud foley", 0.7),
        "lane_dissolve": ("Soft airy ethereal shimmering breeze fade whoosh dissolving gently into quiet night air, subtle cinematic", 2.0),
        "relief_exhale": ("Peaceful relieved soft exhale breath after finishing a long race outdoors at night, natural close mic", 1.8),
    }

    clips: Dict[str, np.ndarray] = {}
    for name, (prompt, dur) in sfx_specs.items():
        path = _fetch_sfx(name, prompt, dur, api_key)
        trim = name not in ("stadium_night", "score_rise", "lane_dissolve")
        arr = _load_wav(path, trim_leading=trim)
        arr /= (np.max(np.abs(arr)) + 1e-9)
        clips[name] = arr

    # Fetch warm female narrator VO lines & save exact durations for captions!
    vo_timings: List[dict] = []
    vo_clips: Dict[str, np.ndarray] = {}
    for name, start_s, text, highlight in VO_LINES:
        vp = _fetch_vo(name, text, api_key)
        arr = _load_wav(vp, trim_leading=True)
        # RMS normalize each VO line consistently so every line sits intimately & evenly
        rms = float(np.sqrt(np.mean(arr ** 2)) + 1e-9)
        arr = arr / rms * 0.19
        pk = float(np.max(np.abs(arr)))
        if pk > 0.92:
            arr *= 0.92 / pk
        vo_clips[name] = arr
        dur_s = len(arr) / SR
        vo_timings.append({
            "name": name,
            "start": round(start_s, 3),
            "end": round(start_s + dur_s, 3),
            "text": text,
            "highlight": highlight,
        })
        print(f"  VO {name}: {start_s:.2f}s -> {start_s + dur_s:.2f}s ({dur_s:.2f}s)")

    with open(VO_TIMINGS_PATH, "w", encoding="utf-8") as f:
        json.dump(vo_timings, f, indent=2)

    rng = np.random.default_rng(2026)
    mix = np.zeros((N_SAMPLES, 2), dtype=np.float64)
    t_all = np.arange(N_SAMPLES) / SR

    # Ducking envelope so music/ambience gently tuck under narrator lines (~35% dip)
    duck = np.ones(N_SAMPLES, dtype=np.float64)
    for vt in vo_timings:
        i0 = max(0, int((vt["start"] - 0.18) * SR))
        i1 = min(N_SAMPLES, int((vt["end"] + 0.25) * SR))
        fade = int(0.22 * SR)
        if i1 - i0 > 2 * fade:
            duck[i0:i0 + fade] = np.minimum(duck[i0:i0 + fade], np.linspace(1.0, 0.52, fade))
            duck[i0 + fade:i1 - fade] = np.minimum(duck[i0 + fade:i1 - fade], 0.52)
            duck[i1 - fade:i1] = np.minimum(duck[i1 - fade:i1], np.linspace(0.52, 1.0, fade))

    # 1. Night stadium breeze bed
    amb_gain = np.interp(
        t_all,
        [0.0, 0.8, 19.8, 20.6, 26.4, 27.6, 44.5, 48.5, 53.5, 55.0],
        [0.075, 0.075, 0.06, 0.014, 0.014, 0.055, 0.09, 0.09, 0.07, 0.0],
    ) * duck
    _add_loop(mix, clips["stadium_night"], 0.0, DURATION, amb_gain)

    # 2. Starting-block lock-in settle + pistol shot
    _add(mix, clips["blocks_settle"], 0.25, gain=0.22, pan=0.05)
    _add(mix, clips["blocks_settle"], 1.15, gain=0.18, pan=-0.10)
    _add(mix, clips["pistol"], CUES["pistol_crack"], gain=0.82, pan=-0.10)

    # 3. MODERATED Hero footsteps (subtle grounded texture, never overpowering!)
    hero_steps: List[float] = []
    hero_steps += get_biomech_footstrike_times(get_hero_x, 1.92, 9.0, STRIDE_HERO_PX)
    hero_steps += get_biomech_footstrike_times(get_hero_x, 9.05, 12.6, STRIDE_HERO_PX)
    hero_steps += get_biomech_footstrike_times(get_hero_x, 14.15, 18.8, STRIDE_HERO_PX)
    hero_steps += get_biomech_footstrike_times(get_hero_x, 30.28, 49.0, STRIDE_HERO_PX)
    for idx, st in enumerate(hero_steps):
        var = _pitch(clips["step_rubber"], rng.uniform(0.94, 1.07))
        pan = -0.05 if idx % 2 == 0 else 0.05
        # Soft, natural, well-moderated levels (~1/2 of V3!)
        g = 0.14 if st < 19.0 else (0.16 if st < 38.0 else 0.19)
        _add(mix, var, st, gain=g * rng.uniform(0.88, 1.10) * duck[min(N_SAMPLES - 1, int(st * SR))], pan=pan)

    # 4. MODERATED distant Giant footsteps (soft weighty rumble behind foreground)
    for gi in (0, 1, 2):
        g_func = lambda t, _i=gi: get_giant_xs(t)[_i]
        g_steps = get_biomech_footstrike_times(g_func, 1.95, 8.8, STRIDE_GIANT_PX * LANE_SCALE[gi])
        g_steps += get_biomech_footstrike_times(g_func, 9.05, 14.8, STRIDE_GIANT_PX * LANE_SCALE[gi])
        for st in g_steps:
            var = _pitch(clips["step_heavy"], rng.uniform(0.82, 0.94))
            _add(mix, var, st, gain=0.075, pan=-0.22 + gi * 0.08)

    # 5. Trip & skid + tired breath + DISAPPOINTED heavy sighs!
    _add(mix, clips["trip_skid"], CUES["trip_impact"], gain=0.48, pan=0.05)
    _add(mix, clips["cloth_rustle"], 13.45, gain=0.22, pan=0.0)
    _add(mix, clips["breath_tired"], 13.65, gain=0.20, pan=0.0)
    _add(mix, clips["breath_tired"], 18.95, gain=0.22, pan=0.0)
    # Disappointed heavy sigh right as he collapses & drops his head!
    _add(mix, clips["sigh_disappointed"], 19.75, gain=0.38, pan=0.0)
    _add(mix, clips["sigh_disappointed"], 21.05, gain=0.26, pan=0.0)

    # 6. Quiet reflection window: soft heartbeat + ghost whisper
    _add(mix, clips["heartbeat"], CUES["heartbeat"], gain=0.36, pan=0.0)

    # 7. Stand up cloth rustle + rival lanes dissolve airy shimmer + second block lock-in!
    _add(mix, clips["cloth_rustle"], 26.65, gain=0.28, pan=0.0)
    _add(mix, clips["lane_dissolve"], CUES["lanes_dissolve"], gain=0.34, pan=-0.12)
    _add(mix, clips["blocks_settle"], 29.78, gain=0.24, pan=0.05)

    # 8. Acoustic cello + piano swell (ducks gently behind VO, soars cleanly through the climax!)
    score = clips["score_rise"].copy()
    s_t = np.arange(len(score)) / SR
    dyn = np.interp(
        s_t,
        [0.0, 2.5, 8.0, 12.5, 15.2, 17.6, 19.8, 22.0],
        [0.0, 0.30, 0.56, 0.85, 1.32, 1.40, 0.72, 0.0],
    )
    i0 = int(30.2 * SR)
    i1 = min(N_SAMPLES, i0 + len(score))
    d_slice = np.clip(duck[i0:i1], 0.72, 1.0)
    score[:i1 - i0] *= (dyn[:i1 - i0] * d_slice)[:, None]
    _add(mix, score, 30.2, gain=0.98)

    # 9. Natural air whooshes on overtakes & blowing past giants
    _add(mix, _pitch(clips["whoosh_pass"], 1.12), CUES["pass_day1"] - 0.12, gain=0.28, pan=0.0)
    _add(mix, _pitch(clips["whoosh_pass"], 1.04), CUES["pass_day30"] - 0.12, gain=0.34, pan=0.0)
    _add(mix, _pitch(clips["whoosh_pass"], 0.96), CUES["pass_day100"] - 0.12, gain=0.38, pan=0.0)
    _add(mix, _pitch(clips["whoosh_pass"], 0.90), CUES["pass_giant_1"] - 0.10, gain=0.52, pan=-0.26)
    _add(mix, _pitch(clips["whoosh_pass"], 0.85), CUES["pass_giant_2"] - 0.10, gain=0.66, pan=0.0)
    _add(mix, _pitch(clips["whoosh_pass"], 0.94), CUES["pass_giant_3"] - 0.10, gain=0.54, pan=0.26)

    # 10. Ribbon snap + relieved post-finish exhale
    _add(mix, clips["ribbon_snap"], CUES["ribbon_break"], gain=0.56, pan=0.0)
    _add(mix, clips["relief_exhale"], 49.95, gain=0.30, pan=0.0)

    # 11. Warm Female Narrator VO balanced cleanly with score & Foley (zero harsh spikes!)
    for name, start_s, _, _ in VO_LINES:
        _add(mix, vo_clips[name], start_s, gain=0.66, pan=0.0)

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
    api_key = _load_key()
    raw_wav = os.path.join(OUT_DIR, "sound_raw_v4.wav")
    master_wav = os.path.join(OUT_DIR, "sound_master_v4.wav")

    print("Building V4 mix (Cate VO + moderated Foley + new emotional cues)...")
    mix = build_v4_mix(api_key)
    mix_norm = mix / (np.max(np.abs(mix)) + 1e-9) * 0.88
    wavfile.write(raw_wav, SR, (mix_norm * 32767.0).astype(np.int16))

    print("Mastering two-pass linear loudnorm (-14 LUFS, -1.8 dBTP)...")
    stats = master_two_pass_loudnorm(raw_wav, master_wav)
    _, data = wavfile.read(master_wav)
    f = data.astype(np.float64) / 32768.0
    corr = float(np.corrcoef(f[:, 0], f[:, 1])[0, 1])
    clips = int(np.sum(np.abs(data) >= 32767))
    print(f"V4 master saved: {master_wav} (input_i={stats['input_i']}, corr={corr:+.3f}, clips={clips})")


if __name__ == "__main__":
    main()
