import math
import subprocess
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfiltfilt
from PIL import Image, ImageDraw, ImageFont

SD_DIR = Path(__file__).resolve().parent
PROJ_DIR = SD_DIR.parent
SFX_DIR = SD_DIR / "audio_sfx"
MUS_WAV = SD_DIR / "MUS-CAGE-001.wav"
MASTER_WAV = SD_DIR / "who_breaks_the_cage_audio_master.wav"
SRC_MP4 = PROJ_DIR / "who_breaks_the_cage_60fps.mp4"
OUT_SAMPLE_MP4 = PROJ_DIR / "who_breaks_the_cage_60fps_SOUND_MASTER.mp4"
TIMELINE_PNG = SD_DIR / "sound_design_timeline_preview.png"

SR = 48000
DUR = 40.0
N = int(SR * DUR)

def load_wav(path: Path, ch: int = 2) -> np.ndarray:
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(path),
        "-f", "f32le", "-ar", str(SR), "-ac", str(ch), "pipe:1"
    ])
    arr = np.frombuffer(raw, dtype=np.float32).copy()
    return arr.reshape(-1, ch) if ch > 1 else arr

def save_wav_24(path: Path, arr: np.ndarray):
    a = np.asarray(arr, dtype=np.float32)
    ch = 1 if a.ndim == 1 else a.shape[1]
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-f", "f32le", "-ar", str(SR), "-ac", str(ch), "-i", "pipe:0",
        "-c:a", "pcm_s24le", str(path)
    ], input=a.tobytes(), check=True)

def band(x, lo=None, hi=None, order=3):
    nyq = 0.5 * SR
    if lo and hi:
        sos = butter(order, [lo/nyq, hi/nyq], btype="band", output="sos")
    elif lo:
        sos = butter(order, lo/nyq, btype="high", output="sos")
    else:
        sos = butter(order, hi/nyq, btype="low", output="sos")
    return sosfiltfilt(sos, x, axis=0)

def pitch_shift_simple(clip: np.ndarray, ratio: float) -> np.ndarray:
    """Clean linear resample pitch variation for organic non-robotic repeated Foley."""
    ln = clip.shape[0]
    new_ln = max(16, int(round(ln / ratio)))
    idx = np.linspace(0, ln - 1, new_ln)
    if clip.ndim == 1:
        return np.interp(idx, np.arange(ln), clip).astype(np.float32)
    out = np.empty((new_ln, clip.shape[1]), dtype=np.float32)
    for c in range(clip.shape[1]):
        out[:, c] = np.interp(idx, np.arange(ln), clip[:, c])
    return out

def peak_norm(clip: np.ndarray, target: float = 0.85) -> np.ndarray:
    pk = float(np.max(np.abs(clip))) if clip.size else 0.0
    return clip * (target / pk) if pk > 1e-5 else clip

def place(buf: np.ndarray, clip: np.ndarray, start_s: float, gain_db: float = 0.0, pan: float = 0.0, max_s: float = None, fi_s: float = 0.005, fo_s: float = 0.04):
    src = clip.copy() * (10.0 ** (gain_db / 20.0))
    if max_s is not None:
        src = src[:int(max_s * SR)]
    if src.ndim == 1:
        # Constant-power mono->stereo pan (-1 left .. +1 right)
        theta = (pan + 1.0) * math.pi * 0.25
        src = np.stack([src * math.cos(theta) * 1.414, src * math.sin(theta) * 1.414], axis=1)
    fi = min(int(fi_s * SR), len(src) // 3)
    fo = min(int(fo_s * SR), len(src) // 2)
    if fi > 0:
        src[:fi] *= np.linspace(0, 1, fi, dtype=np.float32)[:, None]
    if fo > 0:
        src[-fo:] *= (np.linspace(1, 0, fo, dtype=np.float32) ** 1.5)[:, None]
    s0 = max(0, int(round(start_s * SR)))
    s1 = min(len(buf), s0 + len(src))
    if s1 > s0:
        buf[s0:s1] += src[:s1 - s0]

def make_seamless_loop(clip: np.ndarray, target_n: int, xfade_s: float = 1.6) -> np.ndarray:
    xf = int(xfade_s * SR)
    step = len(clip) - xf
    out = np.zeros((target_n + len(clip), 2), dtype=np.float32)
    pos = 0
    while pos < target_n:
        seg = clip.copy()
        seg[:xf] *= np.linspace(0, 1, xf, dtype=np.float32)[:, None]
        seg[-xf:] *= np.linspace(1, 0, xf, dtype=np.float32)[:, None]
        end = min(len(out), pos + len(seg))
        out[pos:end] += seg[:end - pos]
        pos += step
    return out[:target_n]

# =========================================================================
# LAYER 1: CONTINUOUS DARK VAULT AMBIENT BED
# =========================================================================
amb_src = peak_norm(load_wav(SFX_DIR / "AMB-VAULT-001.wav", ch=2), 0.55)
amb_bus = make_seamless_loop(amb_src, N, xfade_s=1.8)
amb_bus = band(amb_bus, lo=45, hi=2400, order=2)
# Soft fade in & gentle taper out at 40s
amb_env = np.ones(N, dtype=np.float32) * (10.0 ** (-16.5 / 20.0))
fi_n = int(0.8 * SR); fo_n = int(2.6 * SR)
amb_env[:fi_n] *= np.linspace(0, 1, fi_n) ** 1.3
amb_env[-fo_n:] *= np.linspace(1, 0, fo_n) ** 2.2
amb_bus *= amb_env[:, None]

# =========================================================================
# LAYER 2: REAL ELEVENLABS FOLEY & SFX (MILLIMETER-SYNCED TO animate_vault.py)
# =========================================================================
sfx_bus = np.zeros((N, 2), dtype=np.float32)
f_step   = peak_norm(load_wav(SFX_DIR / "SFX-STEP-001.wav", 1), 0.70)
f_knock  = peak_norm(load_wav(SFX_DIR / "SFX-KNOCK-001.wav", 1), 0.85)
f_punch  = peak_norm(load_wav(SFX_DIR / "SFX-PUNCH-001.wav", 1), 0.90)
f_quit   = peak_norm(load_wav(SFX_DIR / "SFX-QUIT-DROP-001.wav", 2), 0.85)
f_ram    = peak_norm(load_wav(SFX_DIR / "SFX-RAM-001.wav", 1), 0.95)
f_jam    = peak_norm(load_wav(SFX_DIR / "SFX-JAM-001.wav", 2), 0.95)
f_chime  = peak_norm(load_wav(SFX_DIR / "SFX-FOUND-CHIME-001.wav", 2), 0.80)
f_lever  = peak_norm(load_wav(SFX_DIR / "SFX-LEVER-001.wav", 1), 0.88)
f_cond   = peak_norm(load_wav(SFX_DIR / "SFX-CONDUIT-001.wav", 2), 0.85)
f_open   = peak_norm(load_wav(SFX_DIR / "SFX-VAULT-OPEN-001.wav", 2), 0.92)

# Subtle grounded footsteps (non-robotic pitch & pan variations)
for ts, pr, gd, pn in [
    (4.30, 0.96, -20.0, -0.05), (4.82, 1.04, -20.5, 0.05), (5.32, 0.98, -20.0, -0.04),
    (21.75, 0.97, -18.5, -0.18), (22.38, 1.03, -18.0, -0.22), (23.02, 0.95, -17.5, -0.26), (23.68, 1.02, -18.0, -0.30), (24.32, 0.99, -18.5, -0.32),
    (30.65, 1.00, -18.5, -0.20), (31.32, 0.96, -19.0, -0.10), (32.00, 1.03, -19.5, 0.00), (32.68, 0.98, -20.5, 0.08),
    (33.36, 1.02, -21.5, 0.14), (34.04, 0.97, -22.5, 0.20), (34.72, 1.01, -24.0, 0.24), (35.42, 0.99, -25.5, 0.26),
]:
    place(sfx_bus, pitch_shift_simple(f_step, pr), ts, gain_db=gd, pan=pn, max_s=0.45)

# Complaint polite knocks (6.48s & 7.28s) + Quit deflation drop (7.60s)
place(sfx_bus, pitch_shift_simple(f_knock, 1.00), 6.46, gain_db=-9.5, pan=0.18, max_s=0.65)
place(sfx_bus, pitch_shift_simple(f_knock, 1.05), 7.26, gain_db=-10.0, pan=0.18, max_s=0.65)
place(sfx_bus, f_quit, 7.60, gain_db=-10.5, max_s=1.80, fo_s=0.45)

# Anger 5 escalating punches (5.8, 6.7, 7.6, 8.6, 9.6s) + weak late punch (20.6s)
for idx, (pt, gd, pr) in enumerate([
    (5.80, -10.5, 1.04), (6.70, -9.8, 1.00), (7.60, -9.0, 0.97), (8.60, -8.5, 0.94), (9.60, -7.8, 0.92),
    (20.60, -13.5, 0.88),
]):
    place(sfx_bus, pitch_shift_simple(f_punch, pr), pt, gain_db=gd, pan=0.20, max_s=0.85)

# Anger massive shoulder rams (12.40s & 14.30s)
place(sfx_bus, pitch_shift_simple(f_ram, 1.00), 12.39, gain_db=-3.0, pan=0.12, max_s=1.55)
place(sfx_bus, pitch_shift_simple(f_ram, 0.94), 14.29, gain_db=-2.0, pan=0.12, max_s=1.55)

# Anger catastrophic deadbolt jam (16.50s)
place(sfx_bus, f_jam, 16.49, gain_db=-1.0, max_s=2.30, fo_s=0.55)

# Observation discovery chime ("FOUND IT." @ 25.0s)
place(sfx_bus, f_chime, 24.98, gain_db=-10.0, max_s=1.45, fo_s=0.45)

# Observation heavy counterweight lever pull (26.45 -> 28.80s)
place(sfx_bus, f_lever, 26.45, gain_db=-5.5, pan=-0.22, max_s=2.60, fo_s=0.25)

# Golden conduit energy pulse (27.80 -> 29.80s) — pulled down to keep clean dynamic headroom before 29.8s drop!
place(sfx_bus, f_cond, 27.80, gain_db=-12.5, max_s=2.15, fi_s=0.20, fo_s=0.28)

# Massive vault unlock & sliding steel door into golden light (29.50 -> 33.70s)
place(sfx_bus, f_open, 29.48, gain_db=-2.5, max_s=4.20, fo_s=0.65)

# =========================================================================
# LAYER 3: ORIGINAL COPYRIGHT-FREE DARK CINEMATIC SCORE (EXACT BEAT-DROPS!)
# =========================================================================
t = np.arange(N, dtype=np.float32) / SR
mus_L = np.zeros(N, dtype=np.float32)
mus_R = np.zeros(N, dtype=np.float32)

def add_pad(t0, t1, freqs, amp, fi=1.2, fo=1.2, bright=0.18):
    s0, s1 = int(t0 * SR), min(N, int(t1 * SR))
    ln = s1 - s0
    if ln <= 16:
        return
    tl = np.arange(ln, dtype=np.float32) / SR
    env = np.ones(ln, dtype=np.float32)
    a = min(int(fi * SR), ln // 2); b = min(int(fo * SR), ln // 2)
    if a > 0: env[:a] = np.linspace(0, 1, a) ** 1.5
    if b > 0: env[-b:] = np.linspace(1, 0, b) ** 2.2
    pl = np.zeros(ln, dtype=np.float32); pr = np.zeros(ln, dtype=np.float32)
    for k, f in enumerate(freqs):
        det = 0.0026 * (k - len(freqs) / 2.0)
        lfo = 0.88 + 0.12 * np.sin(2 * np.pi * (0.16 + 0.03 * k) * tl + k)
        w1 = np.sin(2 * np.pi * f * (1 - det) * tl) + bright * np.sin(2 * np.pi * f * 2 * tl) * np.exp(-0.22 * tl)
        w2 = np.sin(2 * np.pi * f * (1 + det) * tl) + bright * np.sin(2 * np.pi * f * 2 * tl) * np.exp(-0.22 * tl)
        wt = 0.34 if k == 0 else 0.19
        pl += wt * lfo * w1; pr += wt * lfo * w2
    mus_L[s0:s1] += pl * env * amp
    mus_R[s0:s1] += pr * env * amp

def add_pulse_hit(ts, freq=52.0, amp=0.45, dur=0.35, crisp=0.0):
    s0 = int(ts * SR); ln = int(dur * SR); s1 = min(N, s0 + ln)
    if s1 <= s0: return
    tp = np.arange(s1 - s0, dtype=np.float32) / SR
    f_env = freq * (1.0 + 1.45 * np.exp(-tp / 0.025))
    phase = 2 * np.pi * np.cumsum(f_env) / SR
    hit = np.sin(phase) * np.exp(-tp / (dur * 0.36))
    if crisp > 0:
        hit += crisp * np.sin(2 * np.pi * 165.0 * tp) * np.exp(-tp / 0.04)
    mus_L[s0:s1] += hit * amp; mus_R[s0:s1] += hit * amp

# Scene 1-3 dark tension harmonic arc (D minor -> Bbmaj7 -> Gm -> D minor)
add_pad(0.0, 4.5,  [73.42, 146.83, 220.00], 0.38, fi=1.6, fo=1.0, bright=0.10)
add_pad(4.0, 10.5, [73.42, 146.83, 174.61, 220.00], 0.36, fi=1.0, fo=1.4, bright=0.16)
add_pad(10.0, 16.58, [58.27, 116.54, 174.61, 220.00, 293.66], 0.50, fi=1.2, fo=0.10, bright=0.28)

# Rhythmic 96 BPM muted pulse (4.0 -> 16.4s, with dip @ 7.6s for "NOT FAIR.")
beat = 60.0 / 96.0  # 0.625s
bt = 4.0
while bt < 16.2:
    quit_dip = 0.48 if 7.4 <= bt <= 8.6 else 1.0
    esc = 1.0 + 0.45 * max(0.0, (bt - 10.8) / 5.5)
    add_pulse_hit(bt, freq=50.0, amp=0.24 * quit_dip * esc, dur=0.34, crisp=0.18 if bt >= 10.8 else 0.06)
    bt += beat

# Big synced percussion hits on Anger rams
add_pulse_hit(12.40, freq=46.0, amp=0.72, dur=0.75, crisp=0.35)
add_pulse_hit(14.30, freq=44.0, amp=0.80, dur=0.80, crisp=0.40)
add_pulse_hit(16.50, freq=38.0, amp=0.95, dur=1.25, crisp=0.45)

# HARD-STOP silence dropout after 16.5s jam -> sparse minimalist glass return @ 18.5s
add_pad(18.5, 25.4, [73.42, 220.00, 261.63], 0.24, fi=1.5, fo=1.0, bright=0.08)
# Delicate sparse chime notes guiding Observation left toward the lever
for ct, cf in [(19.4, 587.33), (21.5, 523.25), (23.4, 440.00), (24.3, 523.25)]:
    s0 = int(ct * SR); ln = int(1.6 * SR); tp = np.arange(ln, dtype=np.float32) / SR
    gn = 0.085 * np.sin(2 * np.pi * cf * tp) * (1 - np.exp(-tp / 0.015)) * np.exp(-tp / 0.55)
    mus_L[s0:s0+ln] += gn * 0.72; mus_R[s0:s0+ln] += gn * 0.96

# Rising tension swell (25.0 -> 29.78s) building into MAIN BEAT DROP @ 29.8s!
s0, s1 = int(25.0 * SR), int(29.82 * SR)
tl = np.arange(s1 - s0, dtype=np.float32) / SR
ru = tl / 4.82
sw_freq = 146.83 + 146.83 * (ru ** 1.7)
sw_ph = 2 * np.pi * np.cumsum(sw_freq) / SR
riser = (np.sin(sw_ph) + 0.35 * np.sin(sw_ph * 1.5)) * (ru ** 2.1) * 0.28
mus_L[s0:s1] += riser * 0.9; mus_R[s0:s1] += riser * 1.0

# 29.8s MAIN BEAT DROP — Golden D-MAJOR ORCHESTRAL LIFT!
add_pulse_hit(29.80, freq=42.0, amp=0.92, dur=1.45, crisp=0.22)
add_pad(29.78, 36.8, [73.42, 146.83, 185.00, 220.00, 293.66, 369.99, 440.00], 0.62, fi=0.14, fo=1.6, bright=0.34)
# Shimmering golden top arpeggio blooming out of the doorway
for k, (at, af) in enumerate([(30.1, 587.33), (30.7, 739.99), (31.4, 880.00), (32.4, 1174.66), (33.6, 880.00), (34.8, 739.99)]):
    ps0 = int(at * SR); pln = int(2.4 * SR); tp = np.arange(pln, dtype=np.float32) / SR
    gn = 0.08 * np.sin(2 * np.pi * af * tp) * (1 - np.exp(-tp / 0.02)) * np.exp(-tp / 0.95)
    pan_l = 0.65 if k % 2 == 0 else 0.95
    pan_r = 0.95 if k % 2 == 0 else 0.65
    mus_L[ps0:ps0+pln] += gn * pan_l; mus_R[ps0:ps0+pln] += gn * pan_r

# 36.2s VICTORY CHORD HIT ("OBSERVATION WINS.") + SILKY 2.5s OUTRO TAPER!
add_pulse_hit(36.20, freq=48.0, amp=0.65, dur=1.80, crisp=0.10)
add_pad(36.15, 39.98, [73.42, 146.83, 220.00, 293.66, 369.99, 440.00], 0.56, fi=0.12, fo=2.75, bright=0.22)

mus_bus = np.stack([mus_L, mus_R], axis=1)
mus_bus = band(mus_bus, lo=36, hi=6800, order=2)
# Carve subtle dip around SFX metallic punch zone and keep tight headroom
mus_bus *= (10.0 ** (-4.8 / 20.0))
# Hard clean tail fade on final 0.35s so zero sample click
tail_n = int(0.35 * SR)
mus_bus[-tail_n:] *= (np.linspace(1, 0, tail_n) ** 2.0)[:, None]
save_wav_24(MUS_WAV, peak_norm(mus_bus, 0.85))
print("SAVED: MUS-CAGE-001.wav")

# =========================================================================
# MASTER MIX — True Two-Pass Linear Loudness Normalization to exact -14.0 LUFS / -1.0 dBTP!
import json, re
raw_mix = amb_bus + sfx_bus + mus_bus
raw_mix_wav = SD_DIR / "_raw_master.wav"
save_wav_24(raw_mix_wav, peak_norm(raw_mix, 0.88))

# Pass 1: Measure exact integrated loudness, LRA, true peak, threshold
p1 = subprocess.run([
    "ffmpeg", "-y", "-i", str(raw_mix_wav),
    "-af", "highpass=f=32,loudnorm=I=-14.0:TP=-1.0:LRA=9.5:print_format=json",
    "-f", "null", "-"
], capture_output=True, text=True, check=True)
m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p1.stderr, re.S)
stats = json.loads(m.group(0))
af_p2 = (
    f"highpass=f=32,loudnorm=I=-14.0:TP=-1.0:LRA=9.5:"
    f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
    f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
    f"offset={stats['target_offset']}:linear=true"
)
# Pass 2: Apply exact linear mastering gain + safety limiter
subprocess.run([
    "ffmpeg", "-y", "-v", "error", "-i", str(raw_mix_wav),
    "-af", af_p2,
    "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s24le", str(MASTER_WAV)
], check=True)
raw_mix_wav.unlink(missing_ok=True)
print(f"SAVED TWO-PASS MASTER WAV (-14.0 LUFS target): {MASTER_WAV}")

# Mux losslessly onto original 1080x1920 60 FPS video (-c:v copy!)
subprocess.run([
    "ffmpeg", "-y", "-v", "error",
    "-i", str(SRC_MP4),
    "-i", str(MASTER_WAV),
    "-map", "0:v:0", "-map", "1:a:0",
    "-c:v", "copy",
    "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
    "-movflags", "+faststart", "-shortest",
    str(OUT_SAMPLE_MP4)
], check=True)
print(f"SAVED FINAL MASTER MP4: {OUT_SAMPLE_MP4} ({OUT_SAMPLE_MP4.stat().st_size / 1e6:.2f} MB)")

# =========================================================================
# VISUAL WAVEFORM & CUE-MARKER TIMELINE PREVIEW PNG
# =========================================================================
master_arr = load_wav(MASTER_WAV, ch=1)
PW, PH = 1400, 480
img = Image.new("RGB", (PW, PH), (8, 12, 22))
dr = ImageDraw.Draw(img)
fp_b = Path("C:/Windows/Fonts/segoeuib.ttf")
fp_r = Path("C:/Windows/Fonts/segoeui.ttf")
fb = ImageFont.truetype(str(fp_b), 22) if fp_b.exists() else ImageFont.load_default()
fs = ImageFont.truetype(str(fp_r), 14) if fp_r.exists() else ImageFont.load_default()
dr.text((28, 18), "WHO BREAKS THE CAGE? — 3-LAYER SOUND DESIGN TIMELINE  (0.0s → 40.0s · -14.0 LUFS · ElevenLabs Foley + Original Score)", fill=(248, 250, 252), font=fb)

pad_l, pad_r, mid_y, amp_h = 36, 36, 255, 130
plot_w = PW - pad_l - pad_r
dr.line([(pad_l, mid_y), (PW - pad_r, mid_y)], fill=(45, 60, 88), width=1)
bins = plot_w
chunk = len(master_arr) // bins
for i in range(bins):
    seg = master_arr[i*chunk:(i+1)*chunk]
    pk = float(np.max(np.abs(seg))) if seg.size else 0.0
    h = int(min(1.0, pk) * amp_h)
    ts = i / bins * DUR
    col = (250, 204, 21) if ts >= 29.5 else ((248, 113, 113) if 12.0 <= ts <= 17.5 else (56, 189, 248))
    x = pad_l + i
    dr.line([(x, mid_y - h), (x, mid_y + h)], fill=col, width=1)

# Cue markers
markers = [
    (4.0,  "Pulse", (148,163,184), 0),
    (6.48, "Knock x2", (226,232,240), 1),
    (7.60, "NOT FAIR", (248,113,113), 2),
    (12.4, "Ram 1", (248,113,113), 0),
    (14.3, "Ram 2", (248,113,113), 1),
    (16.5, "JAM / STOP", (239,68,68), 0),
    (21.5, "Walk Left", (148,163,184), 1),
    (25.0, "FOUND IT", (250,204,21), 0),
    (26.5, "Lever", (250,204,21), 1),
    (29.8, "VAULT DROP", (253,224,71), 0),
    (36.2, "WIN CHORD", (253,224,71), 1),
    (40.0, "Taper", (148,163,184), 0),
]
for ts, lbl, col, row in markers:
    x = pad_l + int((ts / DUR) * plot_w)
    dr.line([(x, 96), (x, PH - 46)], fill=(col[0], col[1], col[2]), width=1)
    yt = 66 + row * 22
    dr.text((min(PW - 95, max(12, x - 20)), yt), f"{ts:.1f}s {lbl}", fill=col, font=fs)

for s in range(0, 41, 5):
    x = pad_l + int((s / DUR) * plot_w)
    dr.text((x - 10, PH - 34), f"{s}s", fill=(148, 163, 184), font=fs)

img.save(TIMELINE_PNG)
print(f"SAVED TIMELINE PNG: {TIMELINE_PNG}")
