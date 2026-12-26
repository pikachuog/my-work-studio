"""
Build 48 kHz / 24-bit Master Audio Mix for 'Smarter Than the Beach' (5.00s)
- Layer 1: Dry ElevenLabs VO (centered mono, exact word timings)
- Layer 2: Hyper-synced ElevenLabs Foley & mechanical/cartoon SFX
- Layer 3: Subtle quirky plucked/marimba underscore (carved 2-5 kHz, ducked under VO, twist dropout!)
- Layer 4: Subtle gentle beach ocean bed (drops out during Shot 3 twist pause!)
- Layer 5: Subtle UI pops on CALLOUT labels (BRAIN, SAND, SMARTER?)
- Mastering: TWO-PASS linear loudnorm (-14.0 LUFS, <= -1.0 dBTP)
"""
import json
import math
import subprocess
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfiltfilt

ROOT = Path(__file__).resolve().parent
TL = json.loads((ROOT / "timeline.json").read_text(encoding="utf-8"))
SR = 48000
DUR = float(TL["duration_sec"])
N = int(round(DUR * SR))


def load_audio(path: Path, ch: int = 2) -> np.ndarray:
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(path),
        "-f", "f32le", "-ar", str(SR), "-ac", str(ch), "pipe:1"
    ])
    arr = np.frombuffer(raw, dtype=np.float32)
    return arr.reshape(-1, ch).copy() if ch > 1 else arr.copy()


def write_wav_24(path: Path, arr: np.ndarray):
    data = np.asarray(arr, dtype=np.float32)
    ch = 1 if data.ndim == 1 else data.shape[1]
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-f", "f32le", "-ar", str(SR), "-ac", str(ch), "-i", "pipe:0",
        "-c:a", "pcm_s24le", str(path)
    ], input=data.tobytes(), check=True)


def place(buf: np.ndarray, clip: np.ndarray, start_s: float, gain_db: float = 0.0,
          fade_in_s: float = 0.005, fade_out_s: float = 0.015, max_len_s: float = None,
          pan: float = 0.0):
    src = clip.copy()
    if src.ndim == 1:
        # Constant-power pan (-1 left, 0 center, +1 right)
        theta = (pan + 1.0) * math.pi * 0.25
        src = np.stack([src * math.cos(theta) * math.sqrt(2),
                        src * math.sin(theta) * math.sqrt(2)], axis=1)
    if max_len_s is not None:
        src = src[:int(round(max_len_s * SR))]
    if fade_in_s > 0 and len(src) > 4:
        fi = min(int(fade_in_s * SR), len(src) // 2)
        src[:fi] *= np.linspace(0, 1, fi)[:, None]
    if fade_out_s > 0 and len(src) > 4:
        fo = min(int(fade_out_s * SR), len(src) // 2)
        src[-fo:] *= (np.linspace(1, 0, fo) ** 1.5)[:, None]
    src *= 10.0 ** (gain_db / 20.0)
    s0 = max(0, int(round(start_s * SR)))
    s1 = min(len(buf), s0 + len(src))
    if s1 > s0:
        buf[s0:s1] += src[:s1 - s0]


def trim_clip(arr: np.ndarray, t0: float, t1: float) -> np.ndarray:
    a = max(0, int(round(t0 * SR)))
    b = min(len(arr), int(round(t1 * SR)))
    return arr[a:b].copy()


def synth_marimba_note(freq: float, dur: float = 0.22) -> np.ndarray:
    t = np.arange(int(dur * SR)) / SR
    env = (1 - np.exp(-t * 280)) * np.exp(-t * 14.0)
    # Warm wooden marimba fundamental + muted 4th harmonic
    y = 0.80 * np.sin(2 * math.pi * freq * t) + 0.18 * np.sin(2 * math.pi * freq * 3.98 * t) * np.exp(-t * 26)
    return (y * env).astype(np.float32)


def synth_ui_pop(freq0: float = 520.0, freq1: float = 980.0, dur: float = 0.10) -> np.ndarray:
    t = np.arange(int(dur * SR)) / SR
    phase = 2 * math.pi * (freq0 * t + 0.5 * (freq1 - freq0) * t * t / dur)
    env = (1 - np.exp(-t * 450)) * np.exp(-t * 36.0)
    return (np.sin(phase) * env).astype(np.float32)


def synth_quirky_groove() -> np.ndarray:
    """Light, upbeat Spare-Earths marimba/pizzicato groove (~144 BPM, carved clear of 2-5 kHz)."""
    buf = np.zeros((N, 2), dtype=np.float32)
    step_s = 60.0 / 144.0 / 2.0  # 8th notes (~0.208s)
    # C major playful riff: C5 E5 G5 A5 G5 E5 D5 G4
    notes = [
        (0.00, 523.25, -0.15), (0.21, 659.25, 0.18), (0.42, 783.99, -0.1), (0.63, 659.25, 0.15),
        (0.84, 587.33, -0.12), (1.05, 783.99, 0.12), (1.26, 659.25, -0.15), (1.47, 523.25, 0.10),
        (1.68, 587.33, -0.10), (1.89, 783.99, 0.18), (2.10, 880.00, 0.0),
        # Twist dropout 2.38 - 2.86s! (silence lands like a drumbeat!)
        (2.86, 523.25, -0.15), (3.07, 659.25, 0.15), (3.28, 783.99, -0.12), (3.49, 880.00, 0.14),
        (3.70, 783.99, -0.1),  (3.91, 659.25, 0.12), (4.12, 523.25, 0.0),
        # Bright final resolve dyad after sploosh!
        (4.56, 523.25, -0.18), (4.56, 659.25, 0.18), (4.56, 783.99, 0.0),
    ]
    for ts, f, p in notes:
        n = synth_marimba_note(f, dur=0.28 if ts < 4.5 else 0.44)
        place(buf, n, ts, gain_db=-16.5 if ts < 4.5 else -14.0, fade_in_s=0.003, fade_out_s=0.04, pan=p)
    # Soft warm bass pluck on downbeats
    for ts, f in [(0.00, 130.81), (0.84, 146.83), (1.68, 196.00), (2.86, 130.81), (3.70, 196.00), (4.56, 130.81)]:
        t = np.arange(int(0.28 * SR)) / SR
        b = np.sin(2 * math.pi * f * t) * (1 - np.exp(-t * 200)) * np.exp(-t * 10)
        place(buf, b.astype(np.float32), ts, gain_db=-15.5, fade_in_s=0.004, fade_out_s=0.03, pan=0.0)
    # Gentle low-pass carve above 2.1 kHz so speech 2-5 kHz sits crystal clear!
    sos = butter(3, 2100.0 / (SR / 2), btype="lowpass", output="sos")
    buf[:, 0] = sosfiltfilt(sos, buf[:, 0])
    buf[:, 1] = sosfiltfilt(sos, buf[:, 1])
    return buf


def apply_dropout(bus: np.ndarray, t0: float, t1: float, fade_s: float = 0.03):
    a = int(round(t0 * SR))
    b = int(round(t1 * SR))
    f = int(round(fade_s * SR))
    env = np.ones(len(bus), dtype=np.float32)
    env[max(0, a - f):a] = np.linspace(1.0, 0.0, a - max(0, a - f))
    env[a:b] = 0.0
    env[b:min(len(bus), b + f)] = np.linspace(0.0, 1.0, min(len(bus), b + f) - b)
    bus *= env[:, None]


# --- Assemble Buses ---
vo_bus = np.zeros((N, 2), dtype=np.float32)
sfx_bus = np.zeros((N, 2), dtype=np.float32)
amb_bus = np.zeros((N, 2), dtype=np.float32)

# 1) Voiceover (centered mono -> dual stereo, light high-pass @ 85 Hz)
vo_active = np.zeros(N, dtype=np.float32)
hp_sos = butter(2, 85.0 / (SR / 2), btype="highpass", output="sos")
for vp in TL["vo_parts"]:
    raw = load_audio(ROOT / vp["file"], ch=1)
    seg = trim_clip(raw, vp["trim_start"], vp["trim_end"])
    seg = sosfiltfilt(hp_sos, seg).astype(np.float32)
    # Soft peak normalize VO stem before mix
    pk = float(np.max(np.abs(seg)) + 1e-6)
    seg *= 0.85 / pk
    place(vo_bus, seg, vp["place_at"], gain_db=0.0, fade_in_s=0.008, fade_out_s=0.025, pan=0.0)
    s0 = int(round(vp["place_at"] * SR))
    s1 = min(N, s0 + len(seg))
    vo_active[s0:s1] = 1.0

# 2) Ambient beach ocean bed (soft, drops out cleanly during Shot 3 twist pause 2.38-2.86s!)
amb = load_audio(ROOT / "audio_sfx/amb_beach.mp3", ch=2)
place(amb_bus, amb, 0.0, gain_db=-20.5, fade_in_s=0.08, fade_out_s=0.25, max_len_s=DUR)
apply_dropout(amb_bus, 2.38, 2.86, fade_s=0.04)

# 3) Quirky playful marimba/pizzicato underscore (ducked -8.5 dB under VO, hard dropout Shot 3!)
mus_bus = synth_quirky_groove()
duck = np.ones(N, dtype=np.float32)
a_atk = math.exp(-1.0 / (0.08 * SR))
a_rel = math.exp(-1.0 / (0.28 * SR))
cur = 0.0
step = 64
for i in range(0, N, step):
    tgt = float(np.max(vo_active[i:i + step]))
    a = (a_atk ** step) if tgt > cur else (a_rel ** step)
    cur = a * cur + (1.0 - a) * tgt
    duck[i:i + step] = 1.0 - 0.62 * cur
mus_bus *= duck[:, None]
apply_dropout(mus_bus, 2.38, 2.86, fade_s=0.025)

# 4) Hyper-synced ElevenLabs SFX + crisp UI pops (peak-normalized + leading-silence trimmed!)
def prep_sfx(arr: np.ndarray, trim_lead: bool = True, peak_target: float = 0.88) -> np.ndarray:
    mono = np.mean(arr, axis=1)
    pk = float(np.max(np.abs(mono)) + 1e-6)
    if trim_lead:
        idx = np.where(np.abs(mono) > pk * 0.04)[0]
        if len(idx) > 0:
            lead = max(0, int(idx[0]) - int(0.004 * SR))
            arr = arr[lead:]
    full_pk = float(np.max(np.abs(arr)) + 1e-6)
    return (arr * (peak_target / full_pk)).astype(np.float32)

sfx_events = [
    ("audio_sfx/sfx_xray_shwing.mp3",  0.30, -10.5, 0.85,  0.00, "Shot 1: X-ray acrylic reveal"),
    ("audio_sfx/sfx_sand_spiral.mp3",  1.24,  -9.5, 0.90,  0.05, "Shot 2: Spiral sand grain lift"),
    ("audio_sfx/sfx_chip_snap.mp3",    1.92,  -5.5, 0.45,  0.00, "Shot 2: Chip compact lock snap"),
    ("audio_sfx/sfx_phone_click.mp3",  2.56,  -9.0, 0.25,  0.00, "Shot 3: Twist pause soft click"),
    ("audio_sfx/sfx_castle_creak.mp3", 3.18, -12.0, 0.72,  0.22, "Shot 4: Sandcastle thinking creak"),
    ("audio_sfx/sfx_wave_sploosh.mp3", 4.18,  -5.5, 0.78,  0.24, "Shot 4: Wave sploosh dead on 'beach'"),
    ("audio_sfx/sfx_phone_ding.mp3",   4.54,  -6.5, 0.45, -0.22, "Shot 4: Cheerful phone blink ding"),
]
for rel, ts, gdb, maxlen, pan, note in sfx_events:
    c = prep_sfx(load_audio(ROOT / rel, ch=2), trim_lead=True)
    mono = np.mean(c, axis=1)
    c = 0.65 * mono[:, None] + 0.35 * c
    gl = 1.0 - max(0.0, pan * 0.35)
    gr = 1.0 + min(0.0, pan * 0.35)
    c[:, 0] *= gl
    c[:, 1] *= gr
    place(sfx_bus, c, ts, gain_db=gdb, fade_in_s=0.002, fade_out_s=0.035, max_len_s=maxlen)

# Subtle UI callout pops matching callout animations
place(sfx_bus, synth_ui_pop(540, 1020, 0.085), 0.50, gain_db=-13.0, pan=0.0)   # BRAIN
place(sfx_bus, synth_ui_pop(600, 1140, 0.085), 1.36, gain_db=-13.5, pan=-0.18) # SAND
place(sfx_bus, synth_ui_pop(420, 290, 0.110),  3.38, gain_db=-12.0, pan=0.18)  # SMARTER? (playful questioning dip)

# Combine raw mix & slight end safety fade (last 35ms)
raw_mix = vo_bus + sfx_bus + mus_bus + amb_bus
tail = int(0.035 * SR)
raw_mix[-tail:] *= np.linspace(1.0, 0.0, tail)[:, None]

# Gentle peak guard before loudnorm
pk = float(np.max(np.abs(raw_mix)) + 1e-6)
if pk > 0.95:
    raw_mix *= 0.95 / pk

raw_path = ROOT / "audio_master_raw.wav"
out_path = ROOT / "audio_master.wav"
write_wav_24(raw_path, raw_mix)

# TWO-PASS LINEAR LOUDNORM (-14.0 LUFS, TP <= -1.0 dBTP)
p1 = subprocess.run([
    "ffmpeg", "-y", "-i", str(raw_path),
    "-af", "loudnorm=I=-14.0:TP=-1.0:LRA=7.0:print_format=json",
    "-f", "null", "-"
], capture_output=True, text=True, check=True)
txt = p1.stderr
j_start = txt.rfind("{")
j_end = txt.rfind("}") + 1
stats = json.loads(txt[j_start:j_end])
print("PASS 1 LOUDNORM:", json.dumps(stats, indent=2))

af2 = (
    f"loudnorm=I=-14.0:TP=-1.0:LRA=7.0:linear=true:"
    f"measured_I={stats['input_i']}:"
    f"measured_TP={stats['input_tp']}:"
    f"measured_LRA={stats['input_lra']}:"
    f"measured_thresh={stats['input_thresh']}:"
    f"offset={stats['target_offset']}"
)
subprocess.run([
    "ffmpeg", "-y", "-v", "error", "-i", str(raw_path),
    "-af", af2, "-ar", str(SR), "-c:a", "pcm_s24le", str(out_path)
], check=True)

# Quick stereo correlation check + RMS per shot
final_arr = load_audio(out_path, ch=2)
corr = float(np.corrcoef(final_arr[:, 0], final_arr[:, 1])[0, 1])
print(f"FINAL AUDIO READY: {out_path.name} ({len(final_arr)/SR:.3f}s) | L/R corr={corr:.3f}")
for sh in TL["shots"]:
    s0 = int(round(sh["start"] * SR))
    s1 = int(round(sh["end"] * SR))
    rms_db = 20 * math.log10(float(np.sqrt(np.mean(final_arr[s0:s1] ** 2))) + 1e-9)
    print(f"  {sh['id']} ({sh['start']:.2f}-{sh['end']:.2f}s) RMS: {rms_db:.1f} dBFS")

raw_path.unlink(missing_ok=True)
