"""
5-Layer Broadcast Audio Master ('sfx_agent' + 'music_agent') for PRJ-VOIA001-MELTDOWNS
- Layer 1: Dry paced ElevenLabs Liam VO stems (VO-01..VO-07)
- Layer 2: Custom ElevenLabs tactile Foley SFX (2.4+ transients/sec across impacts, 404 buzz, alarm bell, vent rattle, padlock snap, rug sweep, checkmark chime!)
- Layer 3: Quirky buoyant Spare Earths marimba/pizzicato underscore (carved <2.1 kHz, ducked -9.5 dB under VO, HARD twist dropout during rug sweep!)
- Layer 4: Crisp light studio room-air bed (zero dead digital silence)
- Layer 5: Subtle crisp UI pop synced to every callout label
- Mastering: Two-pass linear loudnorm (-14.0 LUFS, -1.4 dBTP headroom -> <= -1.0 dBTP post-AAC, phone-safe L/R correlation)
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfiltfilt

PROJ = Path(__file__).resolve().parent.parent
STUDIO_ROOT = PROJ.parent.parent
sys.path.insert(0, str(STUDIO_ROOT / "04_voiceover"))
import elevenlabs_client as el  # noqa: E402

TL = json.loads((PROJ / "timeline.json").read_text(encoding="utf-8"))
S = {sh["id"]: sh for sh in TL["shots"]}
C = TL["cues"]
SFX_DIR = PROJ / "05_sound_effects" / "audio_sfx"
SFX_DIR.mkdir(parents=True, exist_ok=True)
OUT_WAV = PROJ / "11_editor_assembly" / "exports" / "audio_master.wav"
OUT_WAV.parent.mkdir(parents=True, exist_ok=True)

SR = 48000
DUR = float(TL["duration_sec"])
N = int(round(DUR * SR))

ELEVEN_SFX = [
    ("slam_404", "Heavy cartoon mechanical thud impact followed by sharp digital error buzzer beep, dry crisp studio", 1.2),
    ("siren_bell", "Short urgent comic campus security alarm bell ringing twice, crisp clean sound effect", 1.4),
    ("typing_fast", "Fast playful mechanical keyboard typing clicks burst, crisp close mic", 1.4),
    ("power_up", "Playful cartoon robot visor power up whoosh and bright metallic spring pop", 1.0),
    ("cabinet_yank", "Metal filing cabinet drawer sliding open fast and papers rustling, crisp Foley", 1.2),
    ("vent_rattle", "Metal air vent grate popping off and rattling down onto floor, crisp cartoon Foley", 1.3),
    ("padlock_snap", "Heavy brass padlock clicking and snapping unlocked with metallic clink, close mic", 1.0),
    ("gauge_ratchet", "Fast mechanical dial needle ratcheting upward and clicking into red danger zone", 1.4),
    ("rug_sweep", "Quick sneaky broom swooshing objects under a rug with soft comic thump, dry studio", 1.1),
    ("ding_cheerful", "Bright innocent cheerful elevator notification ding chime, crisp clean studio", 1.1),
]


def ensure_sfx() -> None:
    import time
    for name, prompt, dur in ELEVEN_SFX:
        mp3 = SFX_DIR / f"{name}.mp3"
        if mp3.exists() and mp3.stat().st_size > 1000:
            continue
        for attempt in range(1, 4):
            try:
                print(f"Generating ElevenLabs SFX [{name}] ({dur}s, try {attempt})...", flush=True)
                raw = el.api_request("POST", "/sound-generation", payload={
                    "text": prompt, "duration_seconds": dur, "prompt_influence": 0.45,
                }, accept="audio/mpeg")
                mp3.write_bytes(raw)
                break
            except Exception as exc:
                print(f"  WARN [{name}] attempt {attempt} failed: {exc}", flush=True)
                if attempt == 3:
                    raise
                time.sleep(2.0 * attempt)


def load_audio(p: Path, ch: int = 2) -> np.ndarray:
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(p),
        "-f", "f32le", "-ar", str(SR), "-ac", str(ch), "pipe:1"
    ])
    arr = np.frombuffer(raw, dtype=np.float32)
    return arr.reshape(-1, ch).copy() if ch > 1 else arr.copy()


def write_wav_24(p: Path, arr: np.ndarray) -> None:
    ch = 1 if arr.ndim == 1 else arr.shape[1]
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", str(ch), "-i", "pipe:0",
        "-c:a", "pcm_s24le", str(p)
    ], input=arr.astype(np.float32).tobytes(), check=True)


def prep_sfx(arr: np.ndarray, peak: float = 0.88) -> np.ndarray:
    mono = np.mean(arr, axis=1)
    pk = float(np.max(np.abs(mono)) + 1e-6)
    idx = np.where(np.abs(mono) > pk * 0.04)[0]
    if len(idx) > 0:
        arr = arr[max(0, int(idx[0]) - int(0.004 * SR)):]
    fpk = float(np.max(np.abs(arr)) + 1e-6)
    return (arr * (peak / fpk)).astype(np.float32)


def place(buf: np.ndarray, clip: np.ndarray, start_s: float, gain_db: float = 0.0,
          fi_s: float = 0.004, fo_s: float = 0.03, max_s: float | None = None, pan: float = 0.0) -> None:
    src = clip.copy()
    if src.ndim == 1:
        th = (pan + 1.0) * math.pi * 0.25
        src = np.stack([src * math.cos(th) * math.sqrt(2), src * math.sin(th) * math.sqrt(2)], axis=1)
    if max_s is not None:
        src = src[:int(round(max_s * SR))]
    if fi_s > 0 and len(src) > 4:
        fi = min(int(fi_s * SR), len(src) // 2)
        src[:fi] *= np.linspace(0, 1, fi)[:, None]
    if fo_s > 0 and len(src) > 4:
        fo = min(int(fo_s * SR), len(src) // 2)
        src[-fo:] *= (np.linspace(1, 0, fo) ** 1.5)[:, None]
    src *= 10.0 ** (gain_db / 20.0)
    s0 = max(0, int(round(start_s * SR)))
    s1 = min(len(buf), s0 + len(src))
    if s1 > s0:
        buf[s0:s1] += src[:s1 - s0]


def marimba_note(freq: float, dur: float = 0.22) -> np.ndarray:
    t = np.arange(int(dur * SR)) / SR
    sig = (0.78 * np.sin(2 * math.pi * freq * t) + 0.18 * np.sin(2 * math.pi * freq * 3.98 * t) * np.exp(-t * 24))
    return (sig * (1.0 - np.exp(-t * 280)) * np.exp(-t * 12.5)).astype(np.float32)


def pizz_bass(freq: float, dur: float = 0.28) -> np.ndarray:
    t = np.arange(int(dur * SR)) / SR
    sig = 0.72 * np.sin(2 * math.pi * freq * t) + 0.25 * np.sin(2 * math.pi * freq * 2.0 * t) * np.exp(-t * 16)
    return (sig * (1.0 - np.exp(-t * 190)) * np.exp(-t * 9.5)).astype(np.float32)


def ui_pop(f0: float = 540.0, f1: float = 980.0, dur: float = 0.085) -> np.ndarray:
    t = np.arange(int(dur * SR)) / SR
    ph = 2 * math.pi * (f0 * t + 0.5 * (f1 - f0) * t * t / dur)
    return (np.sin(ph) * (1.0 - np.exp(-t * 420)) * np.exp(-t * 36)).astype(np.float32)


def apply_dropout(bus: np.ndarray, t0: float, t1: float, f_s: float = 0.03) -> None:
    a, b, f = int(t0 * SR), int(t1 * SR), int(f_s * SR)
    env = np.ones(len(bus), dtype=np.float32)
    if a > f:
        env[a - f:a] = np.linspace(1, 0, f)
    env[max(0, a):min(len(bus), b)] = 0.0
    if b + f < len(bus):
        env[b:b + f] = np.linspace(0, 1, f)
    bus *= env[:, None]


def main() -> None:
    ensure_sfx()
    sfx = {name: prep_sfx(load_audio(SFX_DIR / f"{name}.mp3", ch=2)) for name, _, _ in ELEVEN_SFX}

    vo_bus = np.zeros((N, 2), dtype=np.float32)
    sfx_bus = np.zeros((N, 2), dtype=np.float32)
    mus_bus = np.zeros((N, 2), dtype=np.float32)
    amb_bus = np.zeros((N, 2), dtype=np.float32)

    # Layer 1: Dry crisp VO stems + VO activity envelope for clean ducking
    vo_active = np.zeros(N, dtype=np.float32)
    hp = butter(2, 85.0 / (SR / 2), btype="highpass", output="sos")
    for vp in TL["vo_parts"]:
        seg = sosfiltfilt(hp, load_audio(PROJ / vp["file"], ch=1)).astype(np.float32)
        seg *= 0.88 / (float(np.max(np.abs(seg))) + 1e-6)
        place(vo_bus, seg, vp["place_at"], gain_db=0.0, fi_s=0.006, fo_s=0.02, pan=0.0)
        s0 = int(round(vp["place_at"] * SR))
        vo_active[s0:min(N, s0 + len(seg))] = 1.0

    # Layer 2: Hyper-synced tactile SFX across every single visual beat!
    place(sfx_bus, sfx["slam_404"], 0.15, gain_db=-10.5, pan=0.0)
    place(sfx_bus, sfx["siren_bell"], 2.25, gain_db=-13.0, max_s=1.2, pan=0.18)
    place(sfx_bus, sfx["typing_fast"], S["SH-02"]["start"] + 0.3, gain_db=-13.5, max_s=1.4, pan=-0.12)
    place(sfx_bus, sfx["slam_404"], C["t_404"] - 0.05, gain_db=-9.5, pan=0.0)
    place(sfx_bus, sfx["power_up"], S["SH-03"]["start"] + 0.25, gain_db=-10.5, pan=0.08)
    place(sfx_bus, sfx["typing_fast"], S["SH-04"]["start"] + 0.25, gain_db=-13.0, max_s=1.3, pan=-0.15)
    place(sfx_bus, sfx["cabinet_yank"], S["SH-04"]["start"] + 2.1, gain_db=-11.0, pan=0.0)
    place(sfx_bus, sfx["padlock_snap"], C["t_github"] - 0.1, gain_db=-11.5, pan=0.10)
    place(sfx_bus, sfx["siren_bell"], C["t_bioweapon"] + 0.35, gain_db=-10.0, max_s=1.4, pan=0.12)
    place(sfx_bus, sfx["padlock_snap"], S["SH-05"]["start"] + 0.9, gain_db=-12.0, pan=-0.18)
    place(sfx_bus, sfx["vent_rattle"], S["SH-05"]["start"] + 3.2, gain_db=-10.5, pan=0.15)
    place(sfx_bus, sfx["siren_bell"], S["SH-05"]["end"] - 1.7, gain_db=-14.0, max_s=1.1, pan=0.10)
    place(sfx_bus, sfx["gauge_ratchet"], S["SH-06"]["start"] + 0.35, gain_db=-12.0, pan=0.0)
    place(sfx_bus, sfx["gauge_ratchet"], C["t_65"] - 0.2, gain_db=-10.0, pan=0.0)
    place(sfx_bus, sfx["padlock_snap"], C["t_meltdown"] - 0.55, gain_db=-11.0, pan=-0.10)
    place(sfx_bus, sfx["slam_404"], S["SH-08"]["start"] + 0.75, gain_db=-12.0, max_s=0.65, pan=0.0)
    # Twist Pause sneaky rug sweep!
    place(sfx_bus, sfx["rug_sweep"], C["twist_pause_start"] + 0.02, gain_db=-7.5, max_s=0.55, pan=0.0)
    place(sfx_bus, sfx["ding_cheerful"], C["t_all_done"] - 0.12, gain_db=-8.5, pan=0.05)

    # Layer 5: Subtle crisp UI pop synced to every callout label + shot transitions!
    pop_hi = ui_pop(580.0, 1080.0, 0.085)
    pop_lo = ui_pop(440.0, 740.0, 0.080)
    for idx, co in enumerate(TL["callouts"]):
        place(sfx_bus, pop_hi if idx % 2 == 0 else pop_lo, co["start"], gain_db=-15.5, pan=-0.08 if idx % 2 == 0 else 0.08)
    for sh in TL["shots"][1:]:
        place(sfx_bus, ui_pop(360.0, 620.0, 0.065), sh["start"], gain_db=-18.5, pan=0.0)

    # Layer 3: Playful buoyant Spare Earths marimba + pizzicato groove (124 BPM = 0.242s eighth notes!)
    beat = 60.0 / 124.0
    # C major / A minor inquisitive quirky groove
    mel = [523.25, 0, 659.25, 587.33, 783.99, 0, 659.25, 523.25, 440.0, 0, 587.33, 659.25, 523.25, 0, 392.0, 0]
    bas = [130.81, 0, 0, 0, 146.83, 0, 0, 0, 110.0, 0, 0, 0, 98.0, 0, 130.81, 0]
    step = beat * 0.5
    k = 0
    t_cur = 0.05
    while t_cur < DUR - 0.55:
        nf = mel[k % len(mel)]
        bf = bas[k % len(bas)]
        if nf > 0:
            place(mus_bus, marimba_note(nf, 0.20), t_cur, gain_db=-17.5, pan=-0.12 if k % 2 == 0 else 0.12)
        if bf > 0:
            place(mus_bus, pizz_bass(bf, 0.26), t_cur, gain_db=-16.0, pan=0.0)
        k += 1
        t_cur += step
    # Clean crisp final tonic resolve note right at the very end!
    place(mus_bus, marimba_note(523.25, 0.42), DUR - 0.55, gain_db=-14.0, pan=0.0)

    # Carve music cleanly below 2.1 kHz so VO presence (2-5 kHz) stays razor sharp!
    lp = butter(3, 2050.0 / (SR / 2), btype="lowpass", output="sos")
    mus_bus = sosfiltfilt(lp, mus_bus, axis=0).astype(np.float32)

    # Smooth -9.5 dB VO ducking on music + HARD twist dropout right during rug sweep!
    lp_env = butter(2, 4.0 / (SR / 2), btype="lowpass", output="sos")
    duck_env = np.clip(sosfiltfilt(lp_env, vo_active), 0.0, 1.0)
    mus_bus *= (1.0 - 0.66 * duck_env)[:, None]  # ~ -9.5 dB under VO
    apply_dropout(mus_bus, C["twist_pause_start"] - 0.04, C["twist_pause_end"] - 0.04, f_s=0.03)

    # Layer 4: Ultra-subtle warm studio air room tone (prevents harsh digital zero floors)
    rng = np.random.default_rng(77)
    air = rng.standard_normal((N, 2)).astype(np.float32) * 0.0012
    bp_air = butter(2, [180.0 / (SR / 2), 1800.0 / (SR / 2)], btype="bandpass", output="sos")
    amb_bus = sosfiltfilt(bp_air, air, axis=0).astype(np.float32)

    mix = vo_bus + sfx_bus + mus_bus + amb_bus
    # Gentle 40ms fade-out tail
    tail = int(0.04 * SR)
    mix[-tail:] *= np.linspace(1, 0, tail)[:, None]

    pre_wav = OUT_WAV.with_name("_pre_loudnorm.wav")
    write_wav_24(pre_wav, np.clip(mix, -0.98, 0.98))

    # Two-pass linear loudnorm (-14.0 LUFS, -1.4 dBTP headroom so post-AAC stays <= -1.0 dBTP!)
    p1 = subprocess.run([
        "ffmpeg", "-y", "-i", str(pre_wav),
        "-af", "loudnorm=I=-14.0:TP=-1.4:LRA=4.5:print_format=json", "-f", "null", "-"
    ], capture_output=True, text=True, check=True)
    jb = p1.stderr[p1.stderr.rfind("{"):p1.stderr.rfind("}") + 1]
    st = json.loads(jb)
    af = (
        f"loudnorm=I=-14.0:TP=-1.4:LRA=4.5:linear=true:"
        f"measured_I={st['input_i']}:measured_TP={st['input_tp']}:"
        f"measured_LRA={st['input_lra']}:measured_thresh={st['input_thresh']}:offset={st['target_offset']}"
    )
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", str(pre_wav), "-af", af,
        "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s24le", str(OUT_WAV)
    ], check=True)
    pre_wav.unlink(missing_ok=True)

    eb = subprocess.run(["ffmpeg", "-i", str(OUT_WAV), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    print(f"5-LAYER AUDIO MASTER READY -> {OUT_WAV} ({DUR:.2f}s)")
    for ln in eb.stderr.splitlines()[-12:]:
        print(" ", ln)


if __name__ == "__main__":
    main()
