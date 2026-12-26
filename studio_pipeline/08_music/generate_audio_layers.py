import json
import numpy as np
from pathlib import Path
from scipy.signal import butter, sosfiltfilt, sosfilt
import subprocess

SR = 48000
ROOT = Path(__file__).resolve().parent.parent
MUS_DIR = ROOT / "08_music" / "audio_music"
SFX_DIR = ROOT / "05_sound_effects" / "audio_sfx"
MUS_DIR.mkdir(parents=True, exist_ok=True)
SFX_DIR.mkdir(parents=True, exist_ok=True)

rng = np.random.default_rng(20261222)

def write_wav_24bit(path: Path, data: np.ndarray, sr: int = SR):
    """Write float32 [-1, 1] stereo (N,2) or mono (N,) to 48kHz 24-bit WAV via ffmpeg."""
    arr = np.asarray(data, dtype=np.float32)
    peak = float(np.max(np.abs(arr))) if arr.size else 0.0
    if peak > 0.92:
        arr = arr * (0.92 / peak)
    if arr.ndim == 1:
        ch = 1
        raw = arr.tobytes()
    else:
        ch = arr.shape[1]
        raw = arr.tobytes()
    proc = subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-f", "f32le", "-ar", str(sr), "-ac", str(ch), "-i", "pipe:0",
        "-c:a", "pcm_s24le", str(path)
    ], input=raw, check=True)
    return path

def butter_band(x, low=None, high=None, order=3, axis=0):
    nyq = 0.5 * SR
    if low and high:
        sos = butter(order, [low/nyq, high/nyq], btype="band", output="sos")
    elif low:
        sos = butter(order, low/nyq, btype="high", output="sos")
    else:
        sos = butter(order, high/nyq, btype="low", output="sos")
    return sosfiltfilt(sos, x, axis=axis)

def peaking_cut(x, freq=3000.0, gain_db=-4.0, q=1.0):
    """Simple biquad peaking dip to keep 2–5 kHz crystal clear for VO."""
    A = 10 ** (gain_db / 40.0)
    w0 = 2 * np.pi * freq / SR
    alpha = np.sin(w0) / (2 * q)
    cosw = np.cos(w0)
    b0 = 1 + alpha * A
    b1 = -2 * cosw
    b2 = 1 - alpha * A
    a0 = 1 + alpha / A
    a1 = -2 * cosw
    a2 = 1 - alpha / A
    sos = np.array([[b0/a0, b1/a0, b2/a0, 1.0, a1/a0, a2/a0]])
    return sosfilt(sos, x, axis=0)

def fade_env(n, fade_in_s=0.05, fade_out_s=0.1, exp_out=False):
    env = np.ones(n, dtype=np.float32)
    fi = min(int(fade_in_s * SR), n // 2)
    fo = min(int(fade_out_s * SR), n // 2)
    if fi > 0:
        env[:fi] = np.linspace(0, 1, fi) ** 1.5
    if fo > 0:
        t = np.linspace(1, 0, fo)
        env[-fo:] = (t ** 2.6) if exp_out else (t ** 1.4)
    return env

# Load real VO timing so music duration & dropouts lock precisely
vo_meta = json.loads((ROOT / "04_voiceover/audio_vo/_durations.json").read_text(encoding="utf-8"))
d = {m["vo_id"]: m["duration_sec"] for m in vo_meta}

# Scene durations locked to VO + natural breath pauses
sc_plan = [
    ("SC-01", [("VO-01-01", 0.25), ("VO-01-02", 0.45)], 0.35),
    ("SC-02", [("VO-02-01", 0.25), ("VO-02-02", 0.40)], 0.35),
    ("SC-03", [("VO-03-01", 0.25), ("VO-03-02", 0.38)], 0.35),
    ("SC-04", [("VO-04-01", 0.30), ("VO-04-02", 0.42)], 0.35),
    ("SC-05", [("VO-05-01", 0.35), ("VO-05-02", 0.65)], 3.20),
]

vo_schedule = []
scenes_timeline = []
cur = 0.0
for sc_id, items, tail_pad in sc_plan:
    sc_start = cur
    for vo_id, pre_gap in items:
        cur += pre_gap
        vo_schedule.append({"vo_id": vo_id, "scene_id": sc_id, "start_sec": round(cur, 3), "duration_sec": d[vo_id], "end_sec": round(cur + d[vo_id], 3)})
        cur += d[vo_id]
    cur += tail_pad
    scenes_timeline.append({"scene_id": sc_id, "start_sec": round(sc_start, 3), "end_sec": round(cur, 3), "duration_sec": round(cur - sc_start, 3)})

TOTAL_SEC = round(cur, 3)
print(f"LOCKED TOTAL MASTER DURATION: {TOTAL_SEC:.3f}s")
(ROOT / "08_music/_scene_schedule.json").write_text(json.dumps({"total_sec": TOTAL_SEC, "scenes": scenes_timeline, "vo": vo_schedule}, indent=2), encoding="utf-8")

# --- 1. Layer 3: Original Subtle Nocturnal Ambient Music (74 BPM, Dm9 -> Bbmaj7 -> Gm9 -> Asus4) ---
n_mus = int(TOTAL_SEC * SR)
t = np.arange(n_mus, dtype=np.float32) / SR
mus_L = np.zeros(n_mus, dtype=np.float32)
mus_R = np.zeros(n_mus, dtype=np.float32)

chords = [
    [146.83, 220.00, 261.63, 329.63],  # Dm7/9
    [116.54, 174.61, 220.00, 293.66],  # Bbmaj7
    [98.00,  146.83, 174.61, 261.63],  # Gm7/11
    [110.00, 164.81, 220.00, 293.66],  # Asus4
]
bar_sec = (60.0 / 74.0) * 4.0 * 2.0  # ~6.486s per lush warm pad chord

idx = 0
cs = 0.0
while cs < TOTAL_SEC:
    ce = min(cs + bar_sec + 1.4, TOTAL_SEC)
    s0, s1 = int(cs * SR), int(ce * SR)
    ln = s1 - s0
    if ln <= 10:
        break
    tl = np.arange(ln, dtype=np.float32) / SR
    env = fade_env(ln, fade_in_s=1.5, fade_out_s=1.8, exp_out=False)
    chord = chords[idx % len(chords)]
    pad_l = np.zeros(ln, dtype=np.float32)
    pad_r = np.zeros(ln, dtype=np.float32)
    for k, freq in enumerate(chord):
        # Gentle detune & slow breathing LFO
        det = 0.0028 * (k - 1.5)
        lfo = 0.88 + 0.12 * np.sin(2 * np.pi * (0.14 + 0.03 * k) * tl + k)
        w1 = np.sin(2 * np.pi * freq * (1 - det) * tl) + 0.22 * np.sin(2 * np.pi * freq * 2 * tl) * np.exp(-0.18 * tl)
        w2 = np.sin(2 * np.pi * freq * (1 + det) * tl) + 0.22 * np.sin(2 * np.pi * freq * 2 * tl) * np.exp(-0.18 * tl)
        weight = 0.30 if k == 0 else 0.17
        pad_l += weight * lfo * w1
        pad_r += weight * lfo * w2
    mus_L[s0:s1] += pad_l * env
    mus_R[s0:s1] += pad_r * env

    # Delicate sparse felt-glass pulse note once every half bar
    for beat_off in [0.6, bar_sec * 0.52]:
        pt = cs + beat_off
        if pt + 2.2 < TOTAL_SEC - 3.2:
            ps0 = int(pt * SR)
            pln = int(2.2 * SR)
            tp = np.arange(pln, dtype=np.float32) / SR
            p_freq = chord[2 + (idx % 2)] * (2.0 if beat_off > 1.0 else 1.0)
            p_env = (1 - np.exp(-tp / 0.018)) * np.exp(-tp / 0.72)
            tone = 0.13 * np.sin(2 * np.pi * p_freq * tp) * p_env
            pan = 0.35 if beat_off < 1.0 else 0.65
            mus_L[ps0:ps0+pln] += tone * (1 - pan * 0.45)
            mus_R[ps0:ps0+pln] += tone * (0.55 + pan * 0.45)

    cs += bar_sec
    idx += 1

mus = np.stack([mus_L, mus_R], axis=1)
mus = butter_band(mus, low=55, high=2100, order=3, axis=0)
mus = peaking_cut(mus, freq=3000.0, gain_db=-4.5, q=0.9)

# Dynamic arc: subtle swell on SC-02/SC-03, intentional thin dip before SC-04 & SC-05 twist, silky 3.2s outro taper!
sc4_start = scenes_timeline[3]["start_sec"]
sc5_start = scenes_timeline[4]["start_sec"]
arc = np.ones(n_mus, dtype=np.float32) * 0.85
# Smooth fade-in
arc *= fade_env(n_mus, fade_in_s=1.8, fade_out_s=3.4, exp_out=True)
# Delicate dip right before "Here is the catch."
dip1_c = sc4_start + 0.3
dip1 = 1.0 - 0.55 * np.exp(-((t - dip1_c) / 0.9) ** 2)
# Delicate dip before final reveal "Now imagine tapping play..."
dip2_c = sc5_start + 0.4
dip2 = 1.0 - 0.60 * np.exp(-((t - dip2_c) / 1.1) ** 2)
mus = mus * (arc * dip1 * dip2)[:, None] * 0.24
write_wav_24bit(MUS_DIR / "MUS-DREAM-001.wav", mus)
print("CREATED: MUS-DREAM-001.wav")

# --- 2. Layer 1: Three Unique Natural Ambient Beds ---
def make_pinkish_noise(n_samp):
    w = rng.standard_normal((n_samp, 2)).astype(np.float32)
    return butter_band(w, low=45, high=1800, order=2, axis=0)

# Bedroom dawn room tone (warm, intimate, faint airflow)
n_bed1 = int(18 * SR)
tb1 = np.arange(n_bed1, dtype=np.float32) / SR
bed1 = make_pinkish_noise(n_bed1) * 0.08
bed1 = butter_band(bed1, low=60, high=900, order=2, axis=0)
bed1[:, 0] += 0.008 * np.sin(2 * np.pi * 60 * tb1)
bed1[:, 1] += 0.008 * np.sin(2 * np.pi * 60 * tb1 + 0.3)
bed1 *= fade_env(n_bed1, 0.8, 0.8)[:, None]
write_wav_24bit(SFX_DIR / "AMB-BEDROOM-001.wav", bed1)

# Neuroimaging lab HVAC + restrained MRI idle hum
n_bed2 = int(18 * SR)
tb2 = np.arange(n_bed2, dtype=np.float32) / SR
bed2 = butter_band(rng.standard_normal((n_bed2, 2)).astype(np.float32), low=90, high=1600, order=3, axis=0) * 0.055
hum = 0.018 * np.sin(2 * np.pi * 118 * tb2) + 0.009 * np.sin(2 * np.pi * 236 * tb2)
pulse = 0.85 + 0.15 * np.sin(2 * np.pi * 0.55 * tb2)
bed2 += (hum * pulse)[:, None]
bed2 *= fade_env(n_bed2, 0.6, 0.6)[:, None]
write_wav_24bit(SFX_DIR / "AMB-LAB-001.wav", bed2)

# Surreal dream corridor muffled nocturnal air swell
n_bed3 = int(18 * SR)
tb3 = np.arange(n_bed3, dtype=np.float32) / SR
bed3 = butter_band(rng.standard_normal((n_bed3, 2)).astype(np.float32), low=50, high=1100, order=3, axis=0) * 0.07
swell = 0.78 + 0.22 * np.sin(2 * np.pi * 0.18 * tb3)
shimmer = 0.012 * np.sin(2 * np.pi * 146.83 * tb3) + 0.008 * np.sin(2 * np.pi * 220.0 * tb3)
bed3 = bed3 * swell[:, None] + (shimmer * swell)[:, None]
bed3 *= fade_env(n_bed3, 0.8, 0.8)[:, None]
write_wav_24bit(SFX_DIR / "AMB-DREAM-001.wav", bed3)
print("CREATED: AMB-BEDROOM-001.wav, AMB-LAB-001.wav, AMB-DREAM-001.wav")

# --- 3. Layer 2: Restrained Foley, HUD & Transition SFX ---
# Soft glass phone wake micro-tick
n = int(0.32 * SR)
tt = np.arange(n, dtype=np.float32) / SR
wake = (0.38 * np.sin(2 * np.pi * 880 * tt) * np.exp(-tt / 0.025) +
        0.16 * np.sin(2 * np.pi * 1320 * tt) * np.exp(-tt / 0.045))
wake *= (1 - np.exp(-tt / 0.003)) * fade_env(n, 0.002, 0.06)
write_wav_24bit(SFX_DIR / "HUD-WAKE-TICK-001.wav", wake)

# Scientific telemetry glass tick (fMRI categories)
n = int(0.18 * SR)
tt = np.arange(n, dtype=np.float32) / SR
tick = 0.30 * np.sin(2 * np.pi * 1140 * tt) * (1 - np.exp(-tt / 0.0025)) * np.exp(-tt / 0.022)
tick = butter_band(tick, low=350, high=2600, order=2)
write_wav_24bit(SFX_DIR / "HUD-SCAN-TICK-001.wav", tick)

# Soft filtered air sweep (ONLY for genuine scene/scale shifts)
n = int(0.85 * SR)
tt = np.arange(n, dtype=np.float32) / SR
sw = rng.standard_normal((n, 2)).astype(np.float32)
sw = butter_band(sw, low=120, high=1150, order=3, axis=0)
sw_env = np.sin(np.pi * tt / 0.85) ** 2.2
write_wav_24bit(SFX_DIR / "TRANS-SWEEP-001.wav", sw * sw_env[:, None] * 0.24)

# Tactile memory overwrite lock click
n = int(0.45 * SR)
tt = np.arange(n, dtype=np.float32) / SR
lk = (0.34 * np.sin(2 * np.pi * 392 * tt) * np.exp(-tt / 0.055) +
      0.22 * np.sin(2 * np.pi * 587 * tt) * np.exp(-tt / 0.04))
lk *= (1 - np.exp(-tt / 0.003)) * fade_env(n, 0.002, 0.08)
write_wav_24bit(SFX_DIR / "FOLEY-LOCK-001.wav", lk)

# Restrained low-mid dream shimmer resolve
n = int(2.4 * SR)
tt = np.arange(n, dtype=np.float32) / SR
shm = butter_band(rng.standard_normal((n, 2)).astype(np.float32), low=180, high=1400, order=3, axis=0) * 0.09
shm += (0.09 * np.sin(2 * np.pi * 220 * tt) + 0.06 * np.sin(2 * np.pi * 293.66 * tt))[:, None]
shm *= (np.sin(np.pi * np.clip(tt / 2.4, 0, 1)) ** 1.6)[:, None]
write_wav_24bit(SFX_DIR / "SFX-DREAM-SHIMMER-001.wav", shm)

print("CREATED: HUD-WAKE-TICK-001.wav, HUD-SCAN-TICK-001.wav, TRANS-SWEEP-001.wav, FOLEY-LOCK-001.wav, SFX-DREAM-SHIMMER-001.wav")
