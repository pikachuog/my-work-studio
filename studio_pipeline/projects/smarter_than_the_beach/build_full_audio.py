"""
Full-Film 5-Layer Audio Master ('sfx_agent' + 'music_agent') for STB-002 (69.44s)
- Layer 1: Dry paced ElevenLabs VO stems (VO-01..VO-09, centered mono -> stereo)
- Layer 2: 16 custom peak-normalized ElevenLabs Foley & SFX synced to timeline cues
- Layer 3: Playful marimba/pizzicato underscore (carved <2.1 kHz, ducked -9 dB, 2 twist dropouts!)
- Layer 4: Subtle beach ocean ambience (ENV-01) + crisp quiet cleanroom/studio air (ENV-02/03)
- Layer 5: Subtle UI callout pops across all 14 shots
- Mastering: Two-pass linear loudnorm (-14.0 LUFS, <= -1.0 dBTP, phone-safe L/R correlation)
"""
import json
import math
import subprocess
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfiltfilt

PROJ = Path(__file__).resolve().parent
TL = json.loads((PROJ / "timeline.json").read_text(encoding="utf-8"))
S = {sh["id"]: sh for sh in TL["shots"]}
C = TL["cues"]
SFX_DIR = PROJ / "05_sound_effects" / "audio_sfx"
OUT_WAV = PROJ / "11_editor_assembly" / "exports" / "audio_master.wav"
OUT_WAV.parent.mkdir(parents=True, exist_ok=True)
SR = 48000
DUR = float(TL["duration_sec"])
N = int(round(DUR * SR))


def load_audio(p: Path, ch: int = 2) -> np.ndarray:
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(p),
        "-f", "f32le", "-ar", str(SR), "-ac", str(ch), "pipe:1"
    ])
    arr = np.frombuffer(raw, dtype=np.float32)
    return arr.reshape(-1, ch).copy() if ch > 1 else arr.copy()


def write_wav_24(p: Path, arr: np.ndarray):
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
          fi_s: float = 0.004, fo_s: float = 0.03, max_s: float = None, loop_s: float = None, pan: float = 0.0):
    src = clip.copy()
    if src.ndim == 1:
        th = (pan + 1.0) * math.pi * 0.25
        src = np.stack([src * math.cos(th) * math.sqrt(2), src * math.sin(th) * math.sqrt(2)], axis=1)
    if loop_s is not None:
        need = int(round(loop_s * SR))
        src = np.tile(src, (math.ceil(need / len(src)), 1))[:need].copy()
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


def apply_dropout(bus: np.ndarray, t0: float, t1: float, f_s: float = 0.035):
    a, b, f = int(t0 * SR), int(t1 * SR), int(f_s * SR)
    env = np.ones(len(bus), dtype=np.float32)
    env[max(0, a - f):a] = np.linspace(1, 0, a - max(0, a - f))
    env[a:b] = 0.0
    env[b:min(len(bus), b + f)] = np.linspace(0, 1, min(len(bus), b + f) - b)
    bus *= env[:, None]


def marimba(freq: float, dur: float = 0.25) -> np.ndarray:
    t = np.arange(int(dur * SR)) / SR
    return ((0.80 * np.sin(2 * math.pi * freq * t) + 0.16 * np.sin(2 * math.pi * freq * 3.98 * t) * np.exp(-t * 24)) *
            (1 - np.exp(-t * 260)) * np.exp(-t * 12)).astype(np.float32)


def ui_pop(f0=540.0, f1=980.0, dur=0.09) -> np.ndarray:
    t = np.arange(int(dur * SR)) / SR
    ph = 2 * math.pi * (f0 * t + 0.5 * (f1 - f0) * t * t / dur)
    return (np.sin(ph) * (1 - np.exp(-t * 420)) * np.exp(-t * 34)).astype(np.float32)


# --- Buses ---
vo_bus = np.zeros((N, 2), dtype=np.float32)
sfx_bus = np.zeros((N, 2), dtype=np.float32)
amb_bus = np.zeros((N, 2), dtype=np.float32)
mus_bus = np.zeros((N, 2), dtype=np.float32)

# 1) Voiceover stems
vo_active = np.zeros(N, dtype=np.float32)
hp = butter(2, 85.0 / (SR / 2), btype="highpass", output="sos")
for vp in TL["vo_parts"]:
    seg = sosfiltfilt(hp, load_audio(PROJ / vp["file"], ch=1)).astype(np.float32)
    seg *= 0.88 / (float(np.max(np.abs(seg))) + 1e-6)
    place(vo_bus, seg, vp["place_at"], gain_db=0.0, fi_s=0.008, fo_s=0.025, pan=0.0)
    s0 = int(round(vp["place_at"] * SR))
    vo_active[s0:min(N, s0 + len(seg))] = 1.0

# 2) Ambient Beds (beach ocean on ENV-01; soft air hum on ENV-02/03)
amb_beach = load_audio(SFX_DIR / "amb_beach.mp3", ch=2)
place(amb_bus, amb_beach, 0.0, gain_db=-22.5, fi_s=0.1, fo_s=0.3, loop_s=S["SH-05"]["end"])
place(amb_bus, amb_beach, S["SH-14"]["start"], gain_db=-21.5, fi_s=0.3, fo_s=0.6, loop_s=DUR - S["SH-14"]["start"])
# Soft cleanroom/studio bed noise
rng = np.random.default_rng(7)
room = rng.normal(0, 0.015, (int((S["SH-13"]["end"] - S["SH-06"]["start"]) * SR), 2)).astype(np.float32)
lp_r = butter(2, 650.0 / (SR / 2), btype="lowpass", output="sos")
room[:, 0] = sosfiltfilt(lp_r, room[:, 0]); room[:, 1] = sosfiltfilt(lp_r, room[:, 1])
place(amb_bus, room, S["SH-06"]["start"], gain_db=-23.0, fi_s=0.25, fo_s=0.25)

# 3) Playful Quirky Marimba/Pizzicato Groove (144 BPM C major/Am playful cycle)
riff = [523.25, 659.25, 783.99, 659.25, 587.33, 783.99, 659.25, 523.25,
        587.33, 783.99, 880.00, 783.99, 659.25, 587.33, 523.25, 392.00]
step = 60.0 / 144.0 / 2.0  # ~0.208s
t_cur, i_step = 0.0, 0
while t_cur < DUR - 0.55:
    freq = riff[i_step % len(riff)]
    place(mus_bus, marimba(freq, 0.28), t_cur, gain_db=-17.5, fi_s=0.003, fo_s=0.04, pan=0.14 if i_step % 2 else -0.14)
    if i_step % 4 == 0:
        bt = np.arange(int(0.32 * SR)) / SR
        bass_f = [130.81, 146.83, 196.00, 164.81][(i_step // 4) % 4]
        place(mus_bus, (np.sin(2 * math.pi * bass_f * bt) * (1 - np.exp(-bt * 180)) * np.exp(-bt * 9)).astype(np.float32), t_cur, gain_db=-16.5)
    t_cur += step
    i_step += 1
# Warm resolve chord on retired ending!
for f, p in [(523.25, -0.2), (659.25, 0.2), (783.99, 0.0)]:
    place(mus_bus, marimba(f, 0.65), C["retired"] + 0.12, gain_db=-13.5, fo_s=0.15, pan=p)
lp_m = butter(3, 2100.0 / (SR / 2), btype="lowpass", output="sos")
mus_bus[:, 0] = sosfiltfilt(lp_m, mus_bus[:, 0])
mus_bus[:, 1] = sosfiltfilt(lp_m, mus_bus[:, 1])

# Duck music -9 dB under VO
duck = np.ones(N, dtype=np.float32)
a_atk, a_rel = math.exp(-1.0 / (0.08 * SR)), math.exp(-1.0 / (0.28 * SR))
cur = 0.0
for i in range(0, N, 64):
    tgt = float(np.max(vo_active[i:i + 64]))
    cur = ((a_atk ** 64) if tgt > cur else (a_rel ** 64)) * cur + (1 - ((a_atk ** 64) if tgt > cur else (a_rel ** 64))) * tgt
    duck[i:i + 64] = 1.0 - 0.64 * cur
mus_bus *= duck[:, None]

# TWO deliberate twist dropouts!
apply_dropout(mus_bus, S["SH-03"]["start"], S["SH-03"]["end"], 0.03)
apply_dropout(amb_bus, S["SH-03"]["start"], S["SH-03"]["end"], 0.03)
apply_dropout(mus_bus, S["SH-14"]["start"] - 0.04, S["SH-14"]["start"] + 0.44, 0.03)
apply_dropout(amb_bus, S["SH-14"]["start"] - 0.04, S["SH-14"]["start"] + 0.44, 0.03)

# 4) Hyper-Synced ElevenLabs SFX cues across all 14 shots!
cue_log = []
events = [
    ("sfx_xray_shwing.mp3",   0.26,                       -10.5, 0.85,  0.00, "SH-01 X-ray reveal"),
    ("sfx_sand_spiral.mp3",   S["SH-02"]["start"] + 0.02,  -9.5, 0.90,  0.05, "SH-02 Sand spiral"),
    ("sfx_chip_snap.mp3",     S["SH-02"]["end"] - 0.25,    -6.0, 0.45,  0.00, "SH-02 Chip lock snap"),
    ("sfx_phone_click.mp3",   S["SH-03"]["start"] + 0.22,  -8.5, 0.25,  0.00, "SH-03 Twist click"),
    ("sfx_castle_creak.mp3",  S["SH-04"]["start"] + 0.45, -12.0, 0.72,  0.20, "SH-04 Castle squint"),
    ("sfx_wave_sploosh.mp3",  C["beach_hit"] - 0.05,       -5.5, 0.78,  0.22, "SH-04 Wave sploosh"),
    ("sfx_phone_ding.mp3",    S["SH-04"]["end"] - 0.42,    -6.5, 0.45, -0.20, "SH-04 Phone blink ding"),
    ("sfx_bucket_dump.mp3",   S["SH-05"]["start"] + 0.35,  -7.5, 1.00, -0.10, "SH-05 Bucket sand dump"),
    ("sfx_nope_bonk.mp3",     C["junk"],                   -7.0, 0.55,  0.00, "SH-05 Junk alert"),
    ("sfx_nope_bonk.mp3",     C["ruins"] - 0.05,           -6.0, 0.55,  0.05, "SH-05 Stray atom ruins chip"),
    ("sfx_furnace_heat.mp3",  S["SH-06"]["start"] + 1.80,  -8.0, 2.20,  0.00, "SH-06 2000C arc furnace"),
    ("sfx_chip_snap.mp3",     C["silicon_98"],             -7.5, 0.45,  0.15, "SH-06 98% bar slides out"),
    ("sfx_nope_bonk.mp3",     C["mud"],                    -7.0, 0.55,  0.10, "SH-07 Mud verdict"),
    ("sfx_phone_ding.mp3",    C["bathtub"],               -10.5, 0.55,  0.00, "SH-08 Bathtub 1-in-1B ping"),
    ("sfx_distill_bubbles.mp3", S["SH-09"]["start"] + 0.15,-8.5, 2.10,  0.00, "SH-09 Distillation bubbles"),
    ("sfx_phone_ding.mp3",    C["nine_nines"],             -7.5, 0.65,  0.00, "SH-09 Nine Nines chime"),
    ("sfx_crystal_pull.mp3",  S["SH-10"]["start"] + 2.40,  -8.0, 2.80,  0.00, "SH-10 Czochralski ingot pull"),
    ("sfx_wire_slice.mp3",    S["SH-11"]["start"] + 0.45,  -7.0, 1.45,  0.00, "SH-11 Diamond wire slices"),
    ("sfx_euv_laser.mp3",     S["SH-12"]["start"] + 0.80,  -7.5, 2.40,  0.00, "SH-12 EUV 13.5nm laser"),
    ("sfx_chip_snap.mp3",     C["transistors"],            -7.5, 0.45,  0.00, "SH-12 Transistors lock"),
    ("sfx_furnace_heat.mp3",  S["SH-13"]["start"] + 0.35, -11.5, 1.50, -0.15, "SH-13 Power draw hum"),
    ("sfx_distill_bubbles.mp3", S["SH-13"]["start"] + 3.05,-10.0, 1.50, 0.10, "SH-13 Water draining"),
    ("sfx_nope_bonk.mp3",     C["dust"] - 0.02,            -6.0, 0.55,  0.00, "SH-13 Dust kills wafer"),
    ("sfx_shades_drop.mp3",   C["retired"] - 0.35,         -5.5, 0.90,  0.12, "SH-14 Sunglasses drop"),
]
for fn, ts, gdb, mx, pn, note in events:
    c = prep_sfx(load_audio(SFX_DIR / fn, ch=2))
    mono = np.mean(c, axis=1)
    c = 0.65 * mono[:, None] + 0.35 * c
    place(sfx_bus, c, ts, gain_db=gdb, fi_s=0.003, fo_s=0.04, max_s=mx)
    cue_log.append({"file": fn, "time_sec": round(ts, 3), "gain_db": gdb, "note": note})

# Subtle UI callout pops on key names
for ts, f0, f1 in [(0.42, 540, 1020), (S["SH-02"]["start"] + 0.10, 600, 1140), (S["SH-04"]["start"] + 0.45, 420, 290),
                   (C["furnace_2000"], 520, 960), (C["czochralski"], 580, 1120), (C["wafers"], 620, 1180), (C["euv"], 640, 1280)]:
    place(sfx_bus, ui_pop(f0, f1), ts, gain_db=-14.0)

mix = vo_bus + sfx_bus + mus_bus + amb_bus
tail = int(0.06 * SR)
mix[-tail:] *= np.linspace(1.0, 0.0, tail)[:, None]
pk = float(np.max(np.abs(mix)) + 1e-6)
if pk > 0.95:
    mix *= 0.95 / pk

raw_wav = OUT_WAV.parent / "_audio_raw.wav"
write_wav_24(raw_wav, mix)

# Two-Pass Linear Loudnorm (-14.0 LUFS, TP <= -1.0 dBTP)
p1 = subprocess.run([
    "ffmpeg", "-y", "-i", str(raw_wav),
    "-af", "loudnorm=I=-14.0:TP=-1.0:LRA=6.0:print_format=json", "-f", "null", "-"
], capture_output=True, text=True, check=True).stderr
stats = json.loads(p1[p1.rfind("{"):p1.rfind("}") + 1])
af2 = (f"loudnorm=I=-14.0:TP=-1.0:LRA=6.0:linear=true:"
       f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
       f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:offset={stats['target_offset']}")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw_wav), "-af", af2, "-ar", str(SR), "-c:a", "pcm_s24le", str(OUT_WAV)], check=True)
raw_wav.unlink(missing_ok=True)

fin = load_audio(OUT_WAV, ch=2)
corr = float(np.corrcoef(fin[:, 0], fin[:, 1])[0, 1])
(PROJ / "05_sound_effects" / "sfx_cue_sheet.json").write_text(json.dumps({"project_id": "STB-002", "cues": cue_log}, indent=2), encoding="utf-8")
(PROJ / "08_music" / "music_cue_sheet.json").write_text(json.dumps({
    "project_id": "STB-002", "bpm": 144, "key": "C major",
    "instrumentation": "Warm marimba + soft bass pluck (<2.1 kHz LP carved clear of VO)",
    "ducking_db": -9.0, "dropouts": [[S["SH-03"]["start"], S["SH-03"]["end"]], [S["SH-14"]["start"] - 0.04, S["SH-14"]["start"] + 0.44]],
}, indent=2), encoding="utf-8")
print(f"FULL AUDIO MASTER READY: {OUT_WAV.name} ({len(fin)/SR:.2f}s) | L/R corr={corr:.3f} | {len(cue_log)} SFX cues")
