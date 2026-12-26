import json
import math
import subprocess
from pathlib import Path
import numpy as np

ROOT = Path(r"c:\Users\hp\Desktop\My stuff\Work\My Work Studio\studio_pipeline")
VO_DIR = ROOT / "04_voiceover" / "audio_vo"
MUS_DIR = ROOT / "08_music" / "audio_music"
SFX_DIR = ROOT / "05_sound_effects" / "audio_sfx"
EXPORTS_DIR = ROOT / "11_editor_assembly" / "exports"
EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
SR = 48000

sched = json.loads((ROOT / "08_music/_scene_schedule.json").read_text(encoding="utf-8"))
TOTAL_SEC = sched["total_sec"]
SCENES = sched["scenes"]
VO_LIST = sched["vo"]
sc_map = {s["scene_id"]: s for s in SCENES}

def load_wav_f32(path: Path, target_ch: int = 2) -> np.ndarray:
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(path),
        "-f", "f32le", "-ar", str(SR), "-ac", str(target_ch), "pipe:1"
    ])
    arr = np.frombuffer(raw, dtype=np.float32)
    return arr.reshape(-1, target_ch).copy() if target_ch > 1 else arr.copy()

def write_wav_24(path: Path, arr: np.ndarray):
    data = np.asarray(arr, dtype=np.float32)
    ch = 1 if data.ndim == 1 else data.shape[1]
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-f", "f32le", "-ar", str(SR), "-ac", str(ch), "-i", "pipe:0",
        "-c:a", "pcm_s24le", str(path)
    ], input=data.tobytes(), check=True)

def place_audio(buf: np.ndarray, clip: np.ndarray, start_s: float, gain_db: float = 0.0, loop_len_s: float = None, fade_in_s: float = 0.0, fade_out_s: float = 0.0):
    gain = 10.0 ** (gain_db / 20.0)
    src = clip * gain
    if src.ndim == 1:
        src = np.stack([src, src], axis=1)
    if loop_len_s is not None:
        need = int(round(loop_len_s * SR))
        reps = math.ceil(need / len(src))
        src = np.tile(src, (reps, 1))[:need].copy()
    if fade_in_s > 0:
        fi = min(int(fade_in_s * SR), len(src) // 2)
        src[:fi] *= (np.linspace(0, 1, fi) ** 1.4)[:, None]
    if fade_out_s > 0:
        fo = min(int(fade_out_s * SR), len(src) // 2)
        src[-fo:] *= (np.linspace(1, 0, fo) ** 1.8)[:, None]
    s0 = max(0, int(round(start_s * SR)))
    s1 = min(len(buf), s0 + len(src))
    if s1 > s0:
        buf[s0:s1] += src[:s1 - s0]

N = int(round(TOTAL_SEC * SR))
vo_bus  = np.zeros((N, 2), dtype=np.float32)
amb_bus = np.zeros((N, 2), dtype=np.float32)
sfx_bus = np.zeros((N, 2), dtype=np.float32)
mus_bus = np.zeros((N, 2), dtype=np.float32)

# Primary Voiceover Track
vo_active = np.zeros(N, dtype=np.float32)
for v in VO_LIST:
    w = load_wav_f32(VO_DIR / f"{v['vo_id']}.wav", target_ch=1)
    place_audio(vo_bus, w, v["start_sec"], gain_db=0.5)
    s0 = max(0, int(round(v["start_sec"] * SR)))
    s1 = min(N, s0 + len(w))
    vo_active[s0:s1] = 1.0

# Smooth musical ducking under speech (-7.5 dB during VO, breathes naturally in sculpted pauses!)
duck_env = np.ones(N, dtype=np.float32)
alpha_atk = math.exp(-1.0 / (0.11 * SR))
alpha_rel = math.exp(-1.0 / (0.38 * SR))
cur_val = 0.0
step = 64
for i in range(0, N, step):
    tgt = float(np.max(vo_active[i:i+step]))
    a = alpha_atk ** step if tgt > cur_val else alpha_rel ** step
    cur_val = a * cur_val + (1.0 - a) * tgt
    duck_env[i:i+step] = 1.0 - 0.58 * cur_val

# Layer 1: Continuous natural ambient beds (zero dry VO!)
amb_room  = load_wav_f32(SFX_DIR / "AMB-BEDROOM-001.wav", 2)
amb_lab   = load_wav_f32(SFX_DIR / "AMB-LAB-001.wav", 2)
amb_dream = load_wav_f32(SFX_DIR / "AMB-DREAM-001.wav", 2)
place_audio(amb_bus, amb_room,  sc_map["SC-01"]["start_sec"], gain_db=-11.5, loop_len_s=sc_map["SC-01"]["duration_sec"] + 0.6, fade_in_s=0.6, fade_out_s=0.8)
place_audio(amb_bus, amb_lab,   sc_map["SC-02"]["start_sec"] - 0.25, gain_db=-13.5, loop_len_s=sc_map["SC-02"]["duration_sec"] + 0.6, fade_in_s=0.7, fade_out_s=0.7)
place_audio(amb_bus, amb_dream, sc_map["SC-03"]["start_sec"] - 0.25, gain_db=-12.5, loop_len_s=sc_map["SC-03"]["duration_sec"] + 0.6, fade_in_s=0.7, fade_out_s=0.8)
place_audio(amb_bus, amb_room,  sc_map["SC-04"]["start_sec"] - 0.25, gain_db=-12.0, loop_len_s=sc_map["SC-04"]["duration_sec"] + sc_map["SC-05"]["duration_sec"] + 0.25, fade_in_s=0.8, fade_out_s=2.6)

# Layer 2: Precision timestamped SFX & foley (strictly aligned to scene beats!)
sfx_wake    = load_wav_f32(SFX_DIR / "HUD-WAKE-TICK-001.wav", 2)
sfx_tick    = load_wav_f32(SFX_DIR / "HUD-SCAN-TICK-001.wav", 2)
sfx_sweep   = load_wav_f32(SFX_DIR / "TRANS-SWEEP-001.wav", 2)
sfx_lock    = load_wav_f32(SFX_DIR / "FOLEY-LOCK-001.wav", 2)
sfx_shimmer = load_wav_f32(SFX_DIR / "SFX-DREAM-SHIMMER-001.wav", 2)

events = [
    (sfx_wake,    1.75, -13.5),                                # Phone illuminates
    (sfx_wake,    6.95, -15.5),                                # "File name: Last Night"
    (sfx_shimmer, sc_map["SC-01"]["start_sec"] + 8.95, -14.5), # Holographic dream reveal
    (sfx_sweep,   sc_map["SC-02"]["start_sec"] - 0.35, -15.5), # Bedroom -> Lab
    (sfx_tick,    sc_map["SC-02"]["start_sec"] + 3.40, -16.5), # fMRI node 1
    (sfx_tick,    sc_map["SC-02"]["start_sec"] + 4.35, -17.0), # fMRI node 2
    (sfx_tick,    sc_map["SC-02"]["start_sec"] + 5.30, -17.5), # fMRI node 3
    (sfx_tick,    sc_map["SC-02"]["start_sec"] + 10.6, -16.5), # Recon panel lock
    (sfx_sweep,   sc_map["SC-03"]["start_sec"] - 0.30, -15.5), # Lab -> Dream corridor
    (sfx_shimmer, sc_map["SC-03"]["start_sec"] + 7.20, -13.5), # Wireframe face morph
    (sfx_sweep,   sc_map["SC-04"]["start_sec"] - 0.30, -17.0), # Dream -> Twilight bedroom
    (sfx_lock,    sc_map["SC-04"]["start_sec"] + 12.2, -12.5), # AI REPLAY overwrites RAW MEMORY
    (sfx_wake,    sc_map["SC-05"]["start_sec"] + 1.25, -18.5), # Quiet midnight tap
]
for clip, ts, gdb in events:
    place_audio(sfx_bus, clip, ts, gain_db=gdb)

# Layer 3: Original dynamic music (already has -4.5 dB vocal dip @ 3kHz & 3.4s exponential outro taper)
mus_raw = load_wav_f32(MUS_DIR / "MUS-DREAM-001.wav", 2)
mlen = min(len(mus_raw), N)
mus_bus[:mlen] = mus_raw[:mlen] * duck_env[:mlen, None] * 0.92

raw_mix = vo_bus + amb_bus + sfx_bus + mus_bus
raw_path = EXPORTS_DIR / "_master_mix_raw.wav"
out_path = EXPORTS_DIR / "PRJ-001_master_audio.wav"
write_wav_24(raw_path, raw_mix)
subprocess.run([
    "ffmpeg", "-y", "-v", "error", "-i", str(raw_path),
    "-af", "loudnorm=I=-14:TP=-1.0:LRA=8",
    "-ar", str(SR), "-c:a", "pcm_s24le", str(out_path)
], check=True)
raw_path.unlink(missing_ok=True)
print(f"MASTER AUDIO READY: {out_path.name} ({TOTAL_SEC:.3f}s, -14 LUFS, 48kHz/24-bit)")
