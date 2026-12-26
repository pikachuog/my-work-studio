"""Sound-Designer Audited V2 Mix for What's in the Box? (True Christmas Vibe + Balanced Stems).

Audit fixes applied:
- Added Christmas music-box celesta & distant sleigh bells intro bed (0-23s) + sparkling sleigh bell
  glockenspiel shimmer on golden reveal (33.8s) and ending (48.0s).
- Switched from peak-only normalization to RMS-balanced stem leveling with gentle tanh soft-limiting
  so cozy fireplace crackle, typing work, morning chime, and sad sigh are warmly audible without
  getting buried beneath wind!
- Fixed climax hierarchy: Waiter's empty rip & hollow echo sit small & cold, while Builder's golden
  reveal (33.8-41.2s) swells warmly as the richest, brightest peak of the film.
- Smooth equal-power cosine crossfades across every transition (zero abrupt drops in S3 or S7).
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
from scipy.signal import resample_poly

from config import DURATION, OUT_DIR
from scene_plan import CUES, VO_LINES

SR = 48000
N_SAMPLES = int(round(DURATION * SR))
SFX_CACHE = os.path.join(OUT_DIR, "sfx_cache")
VO_CACHE = os.path.join(OUT_DIR, "vo_cache")
VOICE_ID = "J64VNrjLE6uKFBKlxfSJ"  # Cate — Resonant, Deep and Elegant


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
    p = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", dst], capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"FFmpeg decode failed: {p.stderr}")


def _fetch_sfx(name: str, prompt: str, dur_s: float, api_key: str) -> str:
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
            "prompt_influence": 0.45,
            "model_id": "eleven_text_to_sound_v2",
        }).encode("utf-8"),
        headers={"xi-api-key": api_key, "Content-Type": "application/json", "Accept": "audio/mpeg"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        with open(mp3, "wb") as f:
            f.write(r.read())
    _decode(mp3, wav)
    print(f"Fetched NEW Christmas SFX: {name} ({dur_s:.1f}s)")
    return wav


def _load_rms_norm(path: str, target_rms_db: float, trim: bool = False) -> np.ndarray:
    """Load WAV and normalize by true perceptual RMS (with gentle tanh peak safety) so spiky crackles stay audible."""
    sr, data = wavfile.read(path)
    arr = data.astype(np.float64) / 32768.0
    if arr.ndim == 1:
        arr = np.stack([arr, arr], axis=1)
    if sr != SR:
        arr = resample_poly(arr, SR, sr, axis=0)
    if trim:
        mag = np.max(np.abs(arr), axis=1)
        idx = int(np.argmax(mag > (np.max(mag) + 1e-9) * 0.03))
        arr = arr[max(0, idx - 240):]
    rms = float(np.sqrt(np.mean(arr ** 2)) + 1e-9)
    target = 10.0 ** (target_rms_db / 20.0)
    arr *= target / rms
    # Soft saturation keeps transients warm & natural (never hard-clips)
    pk = float(np.max(np.abs(arr)))
    if pk > 0.85:
        arr = np.tanh(arr / 0.85) * 0.85
    return arr


def _fade_edges(arr: np.ndarray, in_s: float = 0.08, out_s: float = 0.25) -> np.ndarray:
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
    if idx >= N_SAMPLES or idx < 0:
        return
    n = min(len(clip), N_SAMPLES - idx)
    p = np.clip(pan, -1.0, 1.0)
    mix[idx:idx + n, 0] += clip[:n, 0] * gain * np.cos((p + 1.0) * 0.25 * np.pi) * 1.414
    mix[idx:idx + n, 1] += clip[:n, 1] * gain * np.sin((p + 1.0) * 0.25 * np.pi) * 1.414


def _add_loop(mix: np.ndarray, clip: np.ndarray, start_s: float, end_s: float, gain_curve: np.ndarray, pan: float = 0.0) -> None:
    i0, i1 = int(round(start_s * SR)), min(N_SAMPLES, int(round(end_s * SR)))
    pos, clen = i0, len(clip)
    xf = min(int(0.8 * SR), clen // 4)
    p = np.clip(pan, -1.0, 1.0)
    gl = np.cos((p + 1.0) * 0.25 * np.pi) * 1.414
    gr = np.sin((p + 1.0) * 0.25 * np.pi) * 1.414
    while pos < i1:
        n = min(clen, i1 - pos)
        seg = clip[:n].copy()
        if n > xf * 2:
            seg[:xf] *= np.sin(np.linspace(0.0, np.pi * 0.5, xf))[:, None]
            seg[-xf:] *= np.cos(np.linspace(0.0, np.pi * 0.5, xf))[:, None]
        g = gain_curve[pos:pos + n, None]
        mix[pos:pos + n, 0] += seg[:, 0] * g[:, 0] * gl
        mix[pos:pos + n, 1] += seg[:, 1] * g[:, 0] * gr
        pos += max(1, clen - xf)


def _cosine_curve(t_arr: np.ndarray, points: list[tuple[float, float]]) -> np.ndarray:
    """Smooth C1 cosine-interpolated automation curve (zero abrupt corners!)."""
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


def build_mix(api_key: str) -> np.ndarray:
    # Fetch 2 NEW Christmas-vibe stems (all prior 10 SFX + 5 VO clips already cached!)
    xmas_specs = {
        "xmas_celesta_intro": (
            "Gentle warm nostalgic Christmas music box celesta melody with very soft distant sleigh bells twinkling peacefully under falling snow at night, intimate cozy acoustic studio recording, no drums, no vocals",
            22.0,
        ),
        "xmas_sleigh_sparkle": (
            "Delicate soft magical Christmas sleigh bell shimmer and warm glockenspiel sparkle, subtle clean acoustic studio foley",
            3.0,
        ),
    }
    for name, (prompt, dur) in xmas_specs.items():
        _fetch_sfx(name, prompt, dur, api_key)

    # Load every SFX stem with explicit Sound-Designer RMS targets (no more buried crackles or overpowering wind!)
    clips: Dict[str, np.ndarray] = {
        "winter_wind":          _load_rms_norm(os.path.join(SFX_CACHE, "winter_wind.wav"),         -24.0),
        "fireplace":            _load_rms_norm(os.path.join(SFX_CACHE, "fireplace.wav"),           -22.0),
        "typing_work":          _load_rms_norm(os.path.join(SFX_CACHE, "typing_work.wav"),         -23.0),
        "cardboard_rip":        _fade_edges(_load_rms_norm(os.path.join(SFX_CACHE, "cardboard_rip.wav"), -21.0, trim=True), 0.02, 0.25),
        "hollow_echo":          _fade_edges(_load_rms_norm(os.path.join(SFX_CACHE, "hollow_echo.wav"),   -20.0, trim=True), 0.03, 0.45),
        "ribbon_untie":         _fade_edges(_load_rms_norm(os.path.join(SFX_CACHE, "ribbon_untie.wav"),  -22.0, trim=True), 0.04, 0.35),
        "warm_unbox":           _fade_edges(_load_rms_norm(os.path.join(SFX_CACHE, "warm_unbox.wav"),    -15.5, trim=True), 0.08, 0.85),
        "sigh_sad":             _fade_edges(_load_rms_norm(os.path.join(SFX_CACHE, "sigh_sad.wav"),      -21.0, trim=True), 0.06, 0.45),
        "morning_chime":        _fade_edges(_load_rms_norm(os.path.join(SFX_CACHE, "morning_chime.wav"), -18.5, trim=True), 0.03, 0.90),
        "holiday_score":        _fade_edges(_load_rms_norm(os.path.join(SFX_CACHE, "holiday_score.wav"), -16.0), 0.90, 1.80),
        "xmas_celesta_intro":   _fade_edges(_load_rms_norm(os.path.join(SFX_CACHE, "xmas_celesta_intro.wav"), -20.0), 0.80, 1.80),
        "xmas_sleigh_sparkle":  _fade_edges(_load_rms_norm(os.path.join(SFX_CACHE, "xmas_sleigh_sparkle.wav"), -19.0, trim=True), 0.06, 0.95),
    }

    vo_clips: Dict[str, np.ndarray] = {}
    vo_times = []
    for name, start_s, _ in VO_LINES:
        vp = os.path.join(VO_CACHE, f"{name}.wav")
        arr = _fade_edges(_load_rms_norm(vp, -15.5, trim=True), 0.03, 0.14)
        vo_clips[name] = arr
        dur_s = len(arr) / SR
        vo_times.append({"name": name, "start": round(start_s, 3), "end": round(start_s + dur_s, 3)})

    t_all = np.arange(N_SAMPLES) / SR
    mix = np.zeros((N_SAMPLES, 2), dtype=np.float64)

    # Smooth cosine sidechain ducking under narrator (never pumps harshly!)
    duck = np.ones(N_SAMPLES, dtype=np.float64)
    for vt in vo_times:
        i0 = max(0, int((vt["start"] - 0.30) * SR))
        i1 = min(N_SAMPLES, int((vt["end"] + 0.45) * SR))
        fade = int(0.32 * SR)
        if i1 - i0 > 2 * fade:
            d_seg = np.ones(i1 - i0)
            d_seg[:fade] = np.cos(np.linspace(0.0, np.pi * 0.5, fade)) * 0.42 + 0.58
            d_seg[fade:-fade] = 0.58
            d_seg[-fade:] = np.sin(np.linspace(0.0, np.pi * 0.5, fade)) * 0.42 + 0.58
            duck[i0:i1] = np.minimum(duck[i0:i1], d_seg)

    # 1. Gentle snowy winter breeze (smooth bed, never washes out fireplace or typing!)
    wind_env = _cosine_curve(t_all, [
        (0.0, 0.0), (1.4, 0.24), (5.5, 0.18), (19.5, 0.26), (22.8, 0.14),
        (25.2, 0.10), (30.5, 0.12), (34.0, 0.14), (46.8, 0.28), (50.2, 0.22), (52.0, 0.0),
    ]) * duck
    _add_loop(mix, clips["winter_wind"], 0.0, DURATION, wind_env)

    # 2. Christmas Music Box Celesta & Distant Sleigh Bells (Act 1 -> smooth fade into S3 dawn!)
    cel_arr = clips["xmas_celesta_intro"]
    cel_t = np.arange(len(cel_arr)) / SR
    cel_env = _cosine_curve(cel_t, [(0.0, 0.0), (1.2, 0.58), (17.5, 0.52), (20.8, 0.22), (22.0, 0.0)])
    i0, i1 = int(0.2 * SR), min(N_SAMPLES, int(0.2 * SR) + len(cel_arr))
    cel_seg = cel_arr[:i1 - i0] * (cel_env[:i1 - i0] * np.clip(duck[i0:i1], 0.58, 1.0))[:, None]
    _add(mix, cel_seg, 0.2, gain=0.88)

    # 3. Cozy Builder room stems (clearly audible warm fireplace + gentle typing panned subtly left!)
    fp_env = _cosine_curve(t_all, [
        (5.0, 0.0), (6.5, 0.34), (18.4, 0.34), (19.8, 0.0),
        (30.8, 0.0), (32.4, 0.30), (40.8, 0.34), (46.6, 0.24), (51.5, 0.0),
    ]) * np.clip(duck, 0.65, 1.0)
    _add_loop(mix, clips["fireplace"], 5.0, 51.8, fp_env, pan=-0.28)

    type_env = _cosine_curve(t_all, [(5.5, 0.0), (6.8, 0.28), (18.2, 0.28), (19.5, 0.0)]) * np.clip(duck, 0.65, 1.0)
    _add_loop(mix, clips["typing_work"], 5.5, 19.5, type_env, pan=-0.35)

    # 4. Boxing Day morning distant bell chime (warmly fills S3 Dawn gap!)
    _add(mix, clips["morning_chime"], CUES["morning_chime"] - 0.15, gain=0.68, pan=0.0)

    # 5. Waiter unboxes -> SMALL, COLD & EMPTY (strictly softer than Builder's reveal!)
    _add(mix, clips["cardboard_rip"], CUES["waiter_rip"], gain=0.24, pan=0.10)
    _add(mix, clips["hollow_echo"], CUES["waiter_lid_open"], gain=0.26, pan=0.08)
    _add(mix, clips["sigh_sad"], CUES["waiter_sigh"], gain=0.58, pan=0.0)

    # 6. Builder unboxes -> WARMEST, RICHEST CHRISTMAS PEAK OF THE ENTIRE FILM!
    _add(mix, clips["ribbon_untie"], CUES["builder_untie"], gain=0.58, pan=-0.06)
    _add(mix, clips["warm_unbox"], CUES["builder_lid_open"], gain=1.52, pan=0.0)
    _add(mix, clips["xmas_sleigh_sparkle"], CUES["builder_lid_open"] + 0.18, gain=0.98, pan=0.0)

    # 7. Warm acoustic felt piano & cello swell bridging S5 -> S7 ending cleanly!
    score = clips["holiday_score"]
    st = np.arange(len(score)) / SR
    sc_env = _cosine_curve(st, [(0.0, 0.0), (2.2, 0.58), (4.5, 1.18), (10.5, 1.05), (16.5, 0.96), (20.2, 0.65), (22.0, 0.0)])
    i0 = int(30.0 * SR)
    i1 = min(N_SAMPLES, i0 + len(score))
    sc_seg = score[:i1 - i0] * (sc_env[:i1 - i0] * np.clip(duck[i0:i1], 0.72, 1.0))[:, None]
    _add(mix, sc_seg, 30.0, gain=1.35)

    # Delicate sleigh-bell sparkle shimmer on the closing snowy dawn window
    _add(mix, clips["xmas_sleigh_sparkle"], 47.6, gain=0.82, pan=0.0)

    # 8. Warm British female narrator ('Cate') — smooth, intimate, balanced right above music!
    for name, start_s, _ in VO_LINES:
        _add(mix, vo_clips[name], start_s, gain=0.92, pan=0.0)

    return mix


def master_loudnorm(in_wav: str, out_wav: str, target_i: float = -14.0, target_tp: float = -1.8, target_lra: float = 9.0) -> dict:
    p1 = subprocess.run(["ffmpeg", "-y", "-i", in_wav, "-af", f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    m = re.search(r"\{\s*\"input_i\".*?\}", p1.stderr, flags=re.S)
    if not m:
        raise RuntimeError(f"Loudnorm pass 1 failed:\n{p1.stderr[-1000:]}")
    s = json.loads(m.group(0))
    af = f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:measured_I={s['input_i']}:measured_TP={s['input_tp']}:measured_LRA={s['input_lra']}:measured_thresh={s['input_thresh']}:offset={s['target_offset']}:linear=true:print_format=summary"
    p2 = subprocess.run(["ffmpeg", "-y", "-i", in_wav, "-af", af, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", out_wav], capture_output=True, text=True)
    if p2.returncode != 0:
        raise RuntimeError(f"Loudnorm pass 2 failed:\n{p2.stderr[-1000:]}")
    return s


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    api_key = _load_key()
    if not api_key:
        raise RuntimeError("ELEVENLABS_API_KEY not found in root .env")
    raw_wav = os.path.join(OUT_DIR, "sound_raw_v2.wav")
    master_wav = os.path.join(OUT_DIR, "sound_master_v2.wav")

    print("Building Sound-Designer Audited V2 Christmas Mix...")
    mix = build_mix(api_key)
    mix_norm = mix / (np.max(np.abs(mix)) + 1e-9) * 0.88
    wavfile.write(raw_wav, SR, (mix_norm * 32767.0).astype(np.int16))

    print("Mastering two-pass linear loudnorm (-14 LUFS, -1.8 dBTP)...")
    stats = master_loudnorm(raw_wav, master_wav)
    _, data = wavfile.read(master_wav)
    f = data.astype(np.float64) / 32768.0
    corr = float(np.corrcoef(f[:, 0], f[:, 1])[0, 1])
    clips = int(np.sum(np.abs(data) >= 32767))
    print(f"V2 Master saved: {master_wav} (input_i={stats['input_i']}, corr={corr:+.3f}, clips={clips})")

    # Print exact post-master window loudness table to prove every audit fix worked!
    m = f.mean(axis=1)
    print("\n=== V2 POST-MASTER WINDOW LOUDNESS ===")
    for label, t0, t1 in [
        ("S1 Vista + Celesta/VO1", 0.0, 5.5),
        ("S2 Split Nights + Fire", 5.5, 19.5),
        ("S3 Dawn Chime",         19.5, 22.8),
        ("S4 Rip + Hollow Dust",  25.0, 27.6),
        ("S4 Sad Sigh",           27.6, 30.8),
        ("S5 Golden Reveal PEAK", 33.8, 41.2),
        ("S6 Aftermath / VO5",    41.2, 46.8),
        ("S7 Christmas Tail",     46.8, 52.0),
    ]:
        seg = m[int(t0 * SR):int(t1 * SR)]
        rms = 20.0 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-12)
        pk = 20.0 * np.log10(np.max(np.abs(seg)) + 1e-12)
        print(f"  {label:24s} ({t0:4.1f}-{t1:4.1f}s): RMS {rms:6.1f} dBFS | Peak {pk:6.1f} dBFS")


if __name__ == "__main__":
    main()
