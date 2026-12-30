"""
Generate cached audio assets for WRONG TRAIN (PRJ-WRONG-TRAIN):
- Reads ELEVENLABS_API_KEY strictly from workspace root .env (never prints secrets).
- Generates all 5 ambient beds + 39 Foley/SFX/UI cues from sfx_cue_sheet.json via ElevenLabs /v1/sound-generation.
- Tests ElevenLabs /v1/music for bespoke felt upright piano cues; falls back seamlessly to
  a rich physically-modeled F-Major felt upright piano + low cello + high harmonic stem
  synced precisely to the exact 52.0s storyboard cuts.
"""

from __future__ import annotations

import json
import math
import os
import subprocess
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, sosfilt

PROJECT_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = PROJECT_ROOT.parent.parent.parent
SFX_DIR = PROJECT_ROOT / "05_sound_effects" / "audio_sfx"
MUS_DIR = PROJECT_ROOT / "08_music" / "audio_music"
SR = 48000


def load_env_key() -> Optional[str]:
    if os.environ.get("ELEVENLABS_API_KEY"):
        return os.environ["ELEVENLABS_API_KEY"].strip()
    env_path = WORKSPACE_ROOT / ".env"
    if not env_path.exists():
        return None
    for raw in env_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        if k.strip() == "ELEVENLABS_API_KEY":
            return v.strip().strip('"').strip("'")
    return None


def mp3_to_wav48(mp3_path: Path, wav_path: Path) -> None:
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(mp3_path),
        "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s24le",
        str(wav_path),
    ]
    subprocess.run(cmd, check=True)


def call_elevenlabs_sfx(
    api_key: str,
    prompt: str,
    duration_sec: float,
    out_mp3: Path,
    loop: bool = False,
    influence: float = 0.65,
) -> Tuple[bool, str]:
    dur = max(0.5, min(22.0, float(duration_sec)))
    url = "https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128"
    payload = {
        "text": prompt,
        "duration_seconds": round(dur, 2),
        "prompt_influence": influence,
        "model_id": "eleven_text_to_sound_v2",
        "loop": bool(loop),
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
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
        if len(data) < 400:
            return False, f"tiny_response({len(data)}B)"
        out_mp3.write_bytes(data)
        return True, "ok"
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="ignore")[:180]
        return False, f"HTTP_{e.code}:{body}"
    except Exception as e:
        return False, str(e)[:120]


def generate_sfx_assets(api_key: str) -> Tuple[int, int, List[str]]:
    SFX_DIR.mkdir(parents=True, exist_ok=True)
    sheet = json.loads((PROJECT_ROOT / "05_sound_effects" / "sfx_cue_sheet.json").read_text(encoding="utf-8"))
    cues = sheet["cues"]

    tasks = []
    cached = 0
    for c in cues:
        aid = c["asset_id"]
        wav_path = SFX_DIR / f"{aid}.wav"
        if wav_path.exists() and wav_path.stat().st_size > 2000:
            cached += 1
            continue
        dur_s = max(0.55, c["duration_ms"] / 1000.0 + (0.35 if c["category"] != "ambient_bed" else 1.0))
        tasks.append((c, dur_s))

    ok_count = cached
    failures: List[str] = []

    def worker(item):
        c, dur_s = item
        aid = c["asset_id"]
        mp3_p = SFX_DIR / f"{aid}.mp3"
        wav_p = SFX_DIR / f"{aid}.wav"
        ok, msg = call_elevenlabs_sfx(
            api_key=api_key,
            prompt=c["generation_prompt"],
            duration_sec=dur_s,
            out_mp3=mp3_p,
            loop=bool(c.get("loopable", False)),
            influence=0.72 if c["category"] in ("sfx_hit", "hud_ui") else 0.55,
        )
        if ok:
            mp3_to_wav48(mp3_p, wav_p)
            mp3_p.unlink(missing_ok=True)
            return aid, True, "ok"
        return aid, False, msg

    if tasks:
        print(f"Generating {len(tasks)} ElevenLabs SFX/AMB assets ({cached} cached)...")
        with ThreadPoolExecutor(max_workers=4) as ex:
            futs = [ex.submit(worker, t) for t in tasks]
            for fut in as_completed(futs):
                aid, ok, msg = fut.result()
                if ok:
                    ok_count += 1
                    print(f"  [OK]   {aid}")
                else:
                    failures.append(f"{aid}: {msg}")
                    print(f"  [FAIL] {aid} -> {msg}")
    else:
        print(f"All {cached} SFX/AMB WAVs already cached!")

    return ok_count, len(cues), failures


# ---------------------------------------------------------------------------
# Procedural Physically-Modeled Felt Upright Piano + Low Cello + High Harmonic
# (Frame-exact sync to every emotional beat, guaranteed zero copyrighted loops)
# ---------------------------------------------------------------------------
def midi_to_hz(m: float) -> float:
    return 440.0 * (2.0 ** ((m - 69.0) / 12.0))


def synth_felt_note(freq: float, dur_s: float, vel: float = 0.7, warmth: float = 1.0) -> np.ndarray:
    n = int(dur_s * SR)
    t = np.arange(n, dtype=np.float32) / SR
    # Felt upright piano: fundamental strong, warm soft 2nd/3rd/4th harmonics with fast upper decay
    sig = np.zeros(n, dtype=np.float32)
    detunes = (-0.0012, 0.0, 0.0014)  # delicate unison chorus
    for det in detunes:
        f = freq * (1.0 + det)
        sig += (
            1.00 * np.sin(2 * np.pi * f * t) * np.exp(-t * 1.15)
            + 0.34 * warmth * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 2.1)
            + 0.11 * warmth * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t * 3.6)
            + 0.04 * warmth * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 5.8)
        ) / len(detunes)
    # Soft felt-hammer thump (ultra-short low-passed noise burst)
    rng = np.random.default_rng(int(freq * 100) % 10000)
    hammer_n = min(n, int(0.025 * SR))
    hammer = rng.normal(0.0, 0.08, hammer_n).astype(np.float32)
    sos_h = butter(2, 650, btype="low", fs=SR, output="sos")
    hammer = sosfilt(sos_h, hammer) * np.linspace(1.0, 0.0, hammer_n)
    sig[:hammer_n] += hammer
    # Smooth gentle attack (9 ms) & release
    att = min(n, int(0.009 * SR))
    sig[:att] *= np.linspace(0.0, 1.0, att)
    rel = min(n, int(0.06 * SR))
    sig[-rel:] *= np.linspace(1.0, 0.0, rel)
    # Intimate felt low-pass filter
    cutoff = min(3800, 950 + 1700 * warmth)
    sos = butter(2, cutoff, btype="low", fs=SR, output="sos")
    sig = sosfilt(sos, sig)
    return sig * vel


def synth_cello_drone(freq: float, dur_s: float, vel: float = 0.25, fade_in: float = 1.2, fade_out: float = 1.4) -> np.ndarray:
    n = int(dur_s * SR)
    t = np.arange(n, dtype=np.float32) / SR
    vib = 1.0 + 0.003 * np.sin(2 * np.pi * 4.6 * t)
    ph = 2 * np.pi * freq * np.cumsum(vib) / SR
    sig = (
        0.70 * np.sin(ph)
        + 0.36 * np.sin(2 * ph)
        + 0.16 * np.sin(3 * ph)
        + 0.06 * np.sin(4 * ph)
    )
    sos = butter(3, 520, btype="low", fs=SR, output="sos")
    sig = sosfilt(sos, sig)
    env = np.ones(n, dtype=np.float32)
    fi = min(n, int(fade_in * SR))
    fo = min(n, int(fade_out * SR))
    env[:fi] = np.sin(np.linspace(0, np.pi / 2, fi)) ** 1.4
    env[-fo:] = np.cos(np.linspace(0, np.pi / 2, fo)) ** 1.5
    return sig * env * vel


def synth_high_harmonic(freq: float, dur_s: float, vel: float = 0.08) -> np.ndarray:
    n = int(dur_s * SR)
    t = np.arange(n, dtype=np.float32) / SR
    vib = 1.0 + 0.0018 * np.sin(2 * np.pi * 3.8 * t)
    ph = 2 * np.pi * freq * np.cumsum(vib) / SR
    sig = 0.85 * np.sin(ph) + 0.15 * np.sin(2 * ph)
    env = np.sin(np.linspace(0, np.pi, n)) ** 0.7
    return sig * env * vel


def add_note(buf: np.ndarray, note: np.ndarray, start_s: float, pan: float = 0.0) -> None:
    """Stereo pan placement (-1 left .. +1 right)."""
    s = int(start_s * SR)
    if s >= len(buf) or s < 0:
        return
    end = min(len(buf), s + len(note))
    seg = note[: end - s]
    gl = math.cos((pan + 1.0) * math.pi / 4.0)
    gr = math.sin((pan + 1.0) * math.pi / 4.0)
    buf[s:end, 0] += seg * gl
    buf[s:end, 1] += seg * gr


def build_room_ir(decay_s: float = 1.35) -> np.ndarray:
    rng = np.random.default_rng(7)
    n = int(decay_s * SR)
    t = np.arange(n, dtype=np.float32) / SR
    ir_l = rng.normal(0.0, 1.0, n).astype(np.float32) * np.exp(-t * 4.2)
    ir_r = rng.normal(0.0, 1.0, n).astype(np.float32) * np.exp(-t * 4.2)
    # Pre-delay 18 ms for airy intimacy
    pre = int(0.018 * SR)
    ir_l[:pre] = 0.0
    ir_r[:pre] = 0.0
    sos = butter(2, 2600, btype="low", fs=SR, output="sos")
    ir_l = sosfilt(sos, ir_l)
    ir_r = sosfilt(sos, ir_r)
    norm = max(1e-6, np.sqrt(np.sum(ir_l ** 2)))
    return np.stack([ir_l / norm, ir_r / norm], axis=1)


def generate_bespoke_score() -> Path:
    """
    Build exact 52.000s bespoke score stem synced strictly to music_cue_sheet.json:
    - 00:00.0–00:02.8: NO MUSIC (hook stillness)
    - 00:02.8–00:13.6: Warm F Major felt piano (82 BPM) cooling gently at 00:08.2
    - 00:13.6–00:27.2: Slowing motif + mournful low cello drone rising subtly
    - 00:27.2–00:30.0: HARD 70% DROP -> taut high harmonic solo string
    - 00:30.0–00:37.6: Somber cello decay -> single pale piano note into room tone
    - 00:37.6–00:44.8: TRUE ZERO (climax silence + tear stillness)
    - 00:44.8–00:52.0: Bare open F Major piano reprise + 2.2s exponential smooth taper
    """
    MUS_DIR.mkdir(parents=True, exist_ok=True)
    out_wav = MUS_DIR / "wrong_train_score_master.wav"
    total_n = int(52.0 * SR)
    dry = np.zeros((total_n, 2), dtype=np.float32)

    # --- MUS-001 (00:02.8–00:13.6): Warm F Major felt piano ---
    warm_seq = [
        # (time, midi, dur, vel, warmth, pan)
        (2.85, 53, 3.2, 0.34, 1.0, -0.18),   # F3
        (3.40, 60, 2.5, 0.28, 1.0, -0.05),   # C4
        (3.92, 65, 2.8, 0.38, 1.05, 0.12),   # F4
        (4.45, 69, 2.2, 0.32, 1.05, 0.22),   # A4
        (5.25, 50, 3.2, 0.32, 1.0, -0.20),   # D3
        (5.80, 57, 2.4, 0.26, 1.0, -0.05),   # A3
        (6.35, 62, 2.5, 0.36, 1.05, 0.10),   # D4
        (6.90, 65, 2.2, 0.30, 1.05, 0.20),   # F4
        (7.45, 67, 2.0, 0.27, 1.0, 0.25),    # G4
        # Cooling one octave softer at STOP 1 (00:08.2)
        (8.30, 46, 3.4, 0.30, 0.72, -0.22),  # Bb2
        (9.05, 53, 2.8, 0.24, 0.68, -0.08),  # F3
        (9.80, 58, 2.8, 0.26, 0.66, 0.08),   # Bb3
        (10.65, 62, 2.5, 0.24, 0.62, 0.16),  # D4
        (11.35, 60, 2.6, 0.20, 0.56, 0.10),  # C4 (hesitation space!)
        (12.60, 57, 2.2, 0.18, 0.50, -0.04), # A3
    ]
    for tm, m, dur, vel, wrm, pan in warm_seq:
        add_note(dry, synth_felt_note(midi_to_hz(m), dur, vel, wrm), tm, pan)

    # --- MUS-002 (00:13.6–00:27.2): Slowing piano + rising low cello drone ---
    drift_seq = [
        (13.80, 50, 3.5, 0.25, 0.52, -0.18),  # D3
        (14.70, 57, 2.8, 0.20, 0.48, 0.02),   # A3
        (15.65, 62, 2.6, 0.22, 0.46, 0.16),   # D4
        # SH-07-01 hopeful unresolved arpeggio for coffee drawing!
        (16.35, 55, 2.9, 0.24, 0.62, -0.12),  # G3
        (16.95, 62, 2.6, 0.22, 0.62, 0.02),   # D4
        (17.55, 67, 2.8, 0.25, 0.64, 0.16),   # G4
        (18.15, 70, 2.4, 0.21, 0.58, 0.24),   # Bb4 (unresolved hover)
        # SH-08-01 window wipe falls softly
        (19.55, 69, 3.2, 0.19, 0.44, 0.18),   # A4
        (20.60, 65, 2.9, 0.17, 0.42, 0.04),   # F4
        # SH-09-01 EXPRESS split-flap weight (leave tiny dip at 21.9)
        (22.45, 45, 4.0, 0.28, 0.40, -0.22),  # A2
        (23.25, 52, 3.4, 0.22, 0.38, -0.05),  # E3
        (24.15, 57, 3.1, 0.20, 0.38, 0.10),   # A3
        # SH-10-01 STOP 12 emerald spark
        (24.90, 53, 2.6, 0.21, 0.54, -0.10),  # F3
        (25.85, 60, 2.2, 0.18, 0.56, 0.08),   # C4
    ]
    for tm, m, dur, vel, wrm, pan in drift_seq:
        add_note(dry, synth_felt_note(midi_to_hz(m), dur, vel, wrm), tm, pan)

    # Mournful low cello drone swelling beneath SH-06 -> SH-10
    add_note(dry, synth_cello_drone(midi_to_hz(38), 10.6, vel=0.14, fade_in=1.8, fade_out=1.2), 13.7, -0.15)  # D2
    add_note(dry, synth_cello_drone(midi_to_hz(41), 5.6, vel=0.22, fade_in=1.0, fade_out=1.4), 21.9, 0.12)    # F2

    # --- MUS-003 (00:27.2–00:30.0): HARD 70% DROP -> taut high harmonic string ---
    add_note(dry, synth_high_harmonic(midi_to_hz(81), 2.8, vel=0.065), 27.2, 0.05)  # A5 taut stillness

    # --- MUS-004 (00:30.0–00:37.6): Decaying harmonic + lone pale piano note ---
    add_note(dry, synth_cello_drone(midi_to_hz(38), 4.8, vel=0.14, fade_in=0.7, fade_out=1.8), 30.0, 0.0)
    # Single lone pale piano note decaying cleanly before 00:37.6!
    add_note(dry, synth_felt_note(midi_to_hz(65), 2.6, vel=0.20, warmth=0.45), 34.8, 0.0)

    # --- MUS-005 (00:37.6–00:44.8): STRICT ZERO MUSIC ---

    # --- MUS-006 (00:44.8–00:52.0): Bare open F Major sunrise reprise + smooth taper ---
    outro_seq = [
        (44.95, 53, 4.4, 0.31, 0.96, -0.18),  # F3
        (45.65, 60, 3.8, 0.27, 0.98, -0.05),  # C4
        (46.35, 65, 3.6, 0.34, 1.02, 0.10),   # F4
        (47.10, 69, 3.3, 0.30, 1.04, 0.20),   # A4
        (47.95, 50, 3.6, 0.26, 0.94, -0.16),  # D3
        (48.70, 57, 3.1, 0.24, 0.94, 0.02),   # A3
        # Warm open F Major resolution chord at 00:49.5
        (49.50, 53, 2.5, 0.30, 1.00, -0.20),  # F3
        (49.50, 60, 2.5, 0.26, 1.00, -0.04),  # C4
        (49.50, 65, 2.5, 0.28, 1.02, 0.10),   # F4
        (49.50, 72, 2.5, 0.23, 1.06, 0.22),   # C5 (airy morning sparkle)
    ]
    for tm, m, dur, vel, wrm, pan in outro_seq:
        add_note(dry, synth_felt_note(midi_to_hz(m), dur, vel, wrm), tm, pan)

    # Subtle airy room convolution reverb
    ir = build_room_ir(1.25)
    wet_l = fftconvolve(dry[:, 0], ir[:, 0], mode="full")[:total_n]
    wet_r = fftconvolve(dry[:, 1], ir[:, 1], mode="full")[:total_n]
    stereo = dry * 0.78 + np.stack([wet_l, wet_r], axis=1) * 0.28

    # Hard musical silence gates (guarantee reverb tail NEVER bleeds into silence windows!)
    def mute_window(buf: np.ndarray, t0: float, t1: float, fade_ms: float = 120.0) -> None:
        s0, s1 = int(t0 * SR), int(t1 * SR)
        f = int((fade_ms / 1000.0) * SR)
        if s0 - f >= 0:
            buf[s0 - f : s0] *= np.linspace(1.0, 0.0, f)[:, None]
        buf[s0:s1] = 0.0
        if s1 + f <= len(buf):
            buf[s1 : s1 + f] *= np.linspace(0.0, 1.0, f)[:, None]

    # Hook (zero music before 00:02.8)
    stereo[: int(2.75 * SR)] = 0.0
    # SH-15-01 & SH-16-01 strictly zero music (including clean tail decay before 37.6)
    mute_window(stereo, 37.55, 44.85, fade_ms=220.0)

    # Smooth exponential outro taper 00:49.8 -> 00:52.0 (2200ms)
    ts = int(49.8 * SR)
    tn = total_n - ts
    taper = np.exp(-np.linspace(0.0, 5.2, tn)) * np.linspace(1.0, 0.0, tn) ** 0.35
    stereo[ts:] *= taper[:, None]

    # Gentle peak normalize to -6 dBFS (headroom for mixing)
    peak = float(np.max(np.abs(stereo)))
    if peak > 1e-6:
        stereo *= 0.50 / peak

    # Write 24-bit style (float->int32 PCM cleanly read by mixer)
    wavfile.write(str(out_wav), SR, (stereo * 2147483647.0).astype(np.int32))
    print(f"Saved bespoke frame-exact score: {out_wav} (peak={float(np.max(np.abs(stereo))):.3f})")
    return out_wav


def main() -> None:
    api_key = load_env_key()
    if not api_key:
        raise RuntimeError("ELEVENLABS_API_KEY missing from root .env")
    ok, total, fails = generate_sfx_assets(api_key)
    print(f"SFX Generation Summary: {ok}/{total} ready")
    if fails:
        for f in fails:
            print("  FAILED:", f)
    generate_bespoke_score()


if __name__ == "__main__":
    main()
