"""100% NO-VOICEOVER sound-driven cinema score & foley synthesizer for WRONG TRAIN (52.0s).

Follows sfx_cue_sheet.json millisecond-for-millisecond:
- ZERO voiceover, ZERO speech, ZERO vocals.
- Recurring Japanese-style 2-note station chime motif (bright -> detuned -> warm echo).
- Tender felt upright piano -> cello drift -> 70% drop at Stop 12 -> TRUE 1.5s DEAD SILENCE
  (39.1-40.6s) -> crisp thick paper RRRIIIP (43.4s) -> sunrise piano + gravel footsteps + birds + horn.
- Two-pass linear loudnorm -> -14.0 LUFS, TP <= -1.5 dBTP, 48 kHz stereo.
"""

import json, math, os, re, subprocess, wave
import numpy as np
from scipy import signal

SR = 48000
DURATION = 52.0
N = int(round(DURATION * SR))

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "out")
os.makedirs(OUT, exist_ok=True)


def _butter(x, cut, btype="low", order=3):
    nyq = SR * 0.5
    wn = [max(20.0, min(nyq * 0.96, c)) / nyq for c in cut] if isinstance(cut, (tuple, list)) else max(20.0, min(nyq * 0.96, float(cut))) / nyq
    return signal.sosfilt(signal.butter(order, wn, btype=btype, output="sos"), x, axis=0)


def _place(buf, clip, ts, gain=1.0, pan=0.0):
    i0 = int(round(ts * SR))
    if i0 >= buf.shape[0] or i0 + clip.shape[0] <= 0: return
    s0 = max(0, -i0); d0 = max(0, i0)
    n = min(clip.shape[0] - s0, buf.shape[0] - d0)
    if n <= 0: return
    ang = (pan * 0.5 + 0.5) * (math.pi * 0.5)
    if clip.ndim == 1:
        buf[d0:d0+n, 0] += clip[s0:s0+n] * math.cos(ang) * gain * 1.414
        buf[d0:d0+n, 1] += clip[s0:s0+n] * math.sin(ang) * gain * 1.414
    else:
        buf[d0:d0+n] += clip[s0:s0+n] * gain


def _felt_piano(freq, dur=2.2, vel=0.35):
    n = int(SR * dur); t = np.arange(n, dtype=np.float32) / SR
    tone = (np.sin(2*math.pi*freq*t) + 0.34*np.sin(4*math.pi*freq*t)*np.exp(-t*3.0) + 0.12*np.sin(6*math.pi*freq*t)*np.exp(-t*5.5))
    env = (1.0 - np.exp(-t * 160.0)) * np.exp(-t * 1.65)
    return _butter(tone * env, 2400.0, "low", 2).astype(np.float32) * vel


def _chime(f1=880.0, f2=659.25, dur=1.4):
    n = int(SR * dur); t = np.arange(n, dtype=np.float32) / SR
    c1 = (np.sin(2*math.pi*f1*t) + 0.25*np.sin(4*math.pi*f1*t))*np.exp(-t*3.4)*(1-np.exp(-t*400))
    u = np.maximum(0.0, t - 0.34); m = (t >= 0.34).astype(np.float32)
    c2 = (np.sin(2*math.pi*f2*u) + 0.25*np.sin(4*math.pi*f2*u))*np.exp(-u*2.6)*(1-np.exp(-u*400))*m
    return (c1 + c2).astype(np.float32) * 0.28


def _clack(sharp=1.0):
    n = int(SR * 0.12); t = np.arange(n, dtype=np.float32) / SR
    nz = np.random.default_rng(11).standard_normal(n).astype(np.float32)
    return (_butter(nz*np.exp(-t*95), (900, 4800), "band", 2)*0.8 + np.sin(2*math.pi*165*t)*np.exp(-t*55)*0.5).astype(np.float32) * 0.55 * sharp


def _bubble_pop(hi=True):
    n = int(SR * 0.085); t = np.arange(n, dtype=np.float32) / SR
    f = (520.0 + 420.0*t/0.085) if hi else (420.0 + 320.0*t/0.085)
    return (np.sin(2*math.pi*np.cumsum(f)/SR)*np.exp(-t*52)).astype(np.float32) * 0.34


def _printer(dur=0.45):
    n = int(SR * dur); t = np.arange(n, dtype=np.float32) / SR
    nz = np.random.default_rng(27).standard_normal(n).astype(np.float32)
    mod = 0.6 + 0.4*np.sin(2*math.pi*42.0*t)
    return _butter(nz*mod, (1600, 5600), "band", 2).astype(np.float32) * 0.18


def _paper_rip():
    """Hyper-crisp signature thick paper RRRIIIP shattering dead silence (43.4s)!"""
    n = int(SR * 0.46); t = np.arange(n, dtype=np.float32) / SR
    rng = np.random.default_rng(88)
    nz = rng.standard_normal(n).astype(np.float32)
    grain = np.clip(np.sin(2*math.pi*58*t + rng.uniform(0, 6.28, n)*0.2) + 0.45, 0.15, 1.0)
    env = np.clip(t/0.025, 0, 1) * np.exp(-np.maximum(0, t-0.08)*7.5)
    rip = _butter(nz*grain*env, (1400, 9200), "band", 3) * 1.45
    snap = np.sin(2*math.pi*135*t)*np.exp(-t*38)*0.28
    return np.tanh((rip + snap) * 1.35).astype(np.float32) * 0.85


def _heartbeat():
    n = int(SR * 0.68); t = np.arange(n, dtype=np.float32) / SR
    def th(dl):
        u = np.maximum(0.0, t - dl); m = (t >= dl).astype(np.float32)
        return np.sin(2*math.pi*(52+22*np.exp(-u*24))*u)*np.exp(-u*12)*m
    return (th(0.0) + 0.72*th(0.20)).astype(np.float32) * 0.56


def _glass_wipe(dur=0.45, squeak=False):
    n = int(SR * dur); t = np.arange(n, dtype=np.float32) / SR
    nz = np.random.default_rng(42).standard_normal(n).astype(np.float32)
    env = np.maximum(0.0, np.sin(math.pi * t / dur)) ** 1.3
    out = _butter(nz*env, (1200, 4200), "band", 2) * 0.24
    if squeak:
        out += np.sin(2*math.pi*(1480 + 260*np.sin(2*math.pi*5*t))*t)*env*0.06
    return out.astype(np.float32)


def _distant_horn():
    n = int(SR * 2.2); t = np.arange(n, dtype=np.float32) / SR
    raw = np.sin(2*math.pi*233.08*t) + 0.7*np.sin(2*math.pi*293.66*t) + 0.35*np.sin(2*math.pi*466.16*t)
    env = np.clip(t/0.45, 0, 1) * np.clip((2.2-t)/0.95, 0, 1)
    return _butter(raw*env, 820, "low", 3).astype(np.float32) * 0.14


def _birdsong(ts_list):
    rng = np.random.default_rng(909)
    out = np.zeros(N, dtype=np.float32)
    for ts in ts_list:
        n = int(SR * 0.18); t = np.arange(n, dtype=np.float32) / SR
        f0 = rng.uniform(2600, 3800)
        f = f0 + 750*np.sin(2*math.pi*16*t)
        chirp = np.sin(2*math.pi*np.cumsum(f)/SR)*np.maximum(0, np.sin(math.pi*t/0.18))**1.6*0.055
        i0 = int(ts * SR)
        if i0 + n < N: out[i0:i0+n] += chirp
    return out


def _pad(freqs, dur, cutoff=680.0):
    n = int(SR * dur); t = np.arange(n, dtype=np.float32) / SR
    o = np.zeros(n, dtype=np.float32)
    for f in freqs: o += np.sin(2*math.pi*f*t) + 0.2*np.sin(2*math.pi*(f*1.003)*t)
    env = np.clip(t/0.9, 0, 1)*np.clip((dur-t)/0.9, 0, 1)
    return _butter(o/len(freqs)*env, cutoff, "low", 2).astype(np.float32)


def _write_wav(path, buf):
    pcm = (np.clip(buf, -0.999, 0.999) * 32767.0).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def main():
    music = np.zeros((N, 2), dtype=np.float32)
    sfx = np.zeros((N, 2), dtype=np.float32)

    # --- WARM FELT PIANO PROGRESSION (NO VO!) ---
    # Act I-II warm major: Fmaj7 -> Dm7 -> Bbmaj7 -> C
    warm_seq = [
        (3.8, (349.23, 440.0, 523.25)),
        (5.4, (293.66, 349.23, 440.0)),
        (7.0, (233.08, 349.23, 440.0)),
        (8.8, (261.63, 329.63, 392.0)),
        (10.8, (220.0, 329.63, 415.3)),  # cooling minor!
        (12.6, (207.65, 311.13, 392.0)),
        (15.2, (196.0, 293.66, 349.23)),
        (17.2, (174.61, 261.63, 349.23)),
        (19.6, (164.81, 246.94, 329.63)),
    ]
    for ts, chord in warm_seq:
        for i, f in enumerate(chord):
            _place(music, _felt_piano(f, 2.5, 0.24 if i else 0.28), ts + i*0.09, 1.0, (i-1)*0.18)

    # Low mournful cello drift under Express / Stop 12 (14s -> 35s)
    _place(music, _pad((87.31, 130.81, 103.83), 13.2, 520.0), 14.0, 0.24)
    # 70% drop at Stop 12 emerald exit (27.2-30.0s)!
    _place(music, _pad((87.31, 103.83), 2.8, 420.0), 27.2, 0.09)
    _place(music, _pad((73.42, 110.0, 146.83), 4.6, 560.0), 30.2, 0.28)

    # Sunrise piano return (44.8s -> 52.0s)!
    sun_seq = [
        (45.0, (261.63, 329.63, 392.0, 523.25)),
        (47.2, (233.08, 293.66, 349.23, 466.16)),
        (49.2, (349.23, 440.0, 523.25, 659.25)),
    ]
    for ts, chord in sun_seq:
        for i, f in enumerate(chord):
            _place(music, _felt_piano(f, 3.0 if ts > 48 else 2.4, 0.26), ts + i*0.11, 1.0, (i-1.5)*0.18)

    # Soft wind ambience (hook + sunrise ONLY — zero during dead silence!)
    rng = np.random.default_rng(7)
    wind1 = _butter(rng.standard_normal(int(2.8*SR)).astype(np.float32), (240, 880), "band", 2) * 0.07
    _place(sfx, wind1, 0.0, 1.0)
    wind2 = _butter(rng.standard_normal(int(7.4*SR)).astype(np.float32), (320, 1200), "band", 2) * np.linspace(0, 0.07, int(7.4*SR), dtype=np.float32)
    _place(sfx, wind2, 44.5, 1.0)
    # Gentle morning birdsong
    _place(sfx, _birdsong([45.8, 46.5, 47.9, 48.6, 50.8]), 0.0, 1.0)

    # Exact hyper-synced Foley hits from sfx_cue_sheet.json!
    _place(sfx, _clack(1.0), 0.30, 0.85, -0.1); _place(sfx, _clack(0.9), 0.44, 0.78, 0.1)
    _place(sfx, _heartbeat(), 2.00, 0.88)
    _place(sfx, _printer(0.32)[::-1], 2.80, 0.85)  # rewind zzip
    _place(sfx, _chime(880.0, 659.25), 3.60, 0.85)  # warm recurring motif!
    _place(sfx, _bubble_pop(True), 5.70, 0.65, -0.25)
    _place(sfx, _bubble_pop(False), 6.70, 0.65, 0.25)
    _place(sfx, np.sin(2*math.pi*165*np.arange(int(0.28*SR))/SR).astype(np.float32)*0.18, 8.60, 0.8, 0.28)
    _place(sfx, _bubble_pop(True), 11.10, 0.62, -0.25)
    for k in range(4):
        _place(sfx, _clack(0.26), 11.45 + k * 0.14, 0.22, 0.22)
    _place(sfx, _bubble_pop(False), 12.40, 0.62, 0.25)
    # Airy frost-glass shimmer as cyan reflection seam forms
    sg_n = int(0.55 * SR); sg_t = np.arange(sg_n, dtype=np.float32) / SR
    shimmer = np.sin(2*math.pi*1760*sg_t) * np.exp(-sg_t*5.5) * 0.045 + _butter(rng.standard_normal(sg_n).astype(np.float32), (3200, 7200), "band", 2) * np.exp(-sg_t*6.0) * 0.09
    _place(sfx, shimmer.astype(np.float32), 12.45, 0.9, 0.0)
    # Door seal pssh-CLUNK
    _place(sfx, _butter(rng.standard_normal(int(0.45*SR)).astype(np.float32), (900, 3800), "band", 2)*np.linspace(0.20, 0, int(0.45*SR), dtype=np.float32), 13.95, 0.72, -0.25)
    _place(sfx, _clack(0.95), 14.12, 0.72, -0.25)
    _place(sfx, _clack(0.8), 14.40, 0.72)  # bench rail unlock
    _place(sfx, _printer(0.45), 14.80, 0.75, -0.3)
    _place(sfx, _glass_wipe(0.45, True), 16.80, 0.75, -0.15)
    _place(sfx, _bubble_pop(True), 17.20, 0.55, -0.25)
    _place(sfx, _glass_wipe(0.50, False), 19.40, 0.88, 0.15)  # accidental wipe!
    _place(sfx, _chime(840.0, 610.0), 19.90, 0.35, 0.3)  # slightly detuned motif
    _place(sfx, _bubble_pop(False), 20.50, 0.55, 0.25)
    # Midpoint split-flap + rapid printer + accelerating rail clack!
    _place(sfx, _clack(1.35), 21.90, 1.0); _place(sfx, _clack(1.15), 22.02, 0.9)
    _place(sfx, _printer(1.25), 22.40, 0.85, -0.25)
    for k, dt in enumerate((22.25, 22.58, 22.84, 23.06, 23.25, 23.42, 23.58, 23.74)):
        _place(sfx, _clack(0.55), dt, 0.42, -0.15 if k % 2 else 0.15)
    # Stop 12 tunnel pressure whoosh + emerald exit chime
    _place(sfx, _butter(rng.standard_normal(int(0.85*SR)).astype(np.float32), (180, 920), "band", 2)*np.maximum(0, np.sin(math.pi*np.arange(int(0.85*SR))/(0.85*SR)))*0.26, 24.60, 0.95)
    _place(sfx, _chime(987.77, 783.99), 24.90, 0.62, 0.3)
    _place(sfx, _heartbeat(), 30.40, 0.82)
    # Door slam NO RETURN
    _place(sfx, _clack(1.4), 33.50, 1.0); _place(sfx, np.sin(2*math.pi*62*np.arange(int(0.35*SR))/SR).astype(np.float32)*np.exp(-np.arange(int(0.35*SR))/(0.08*SR))*0.65, 33.50, 0.9)
    # Air brake hiss
    _place(sfx, _butter(rng.standard_normal(int(1.4*SR)).astype(np.float32), (800, 3200), "band", 2)*np.linspace(0.28, 0, int(1.4*SR), dtype=np.float32), 35.0, 0.8)
    _place(sfx, _bubble_pop(True), 37.80, 0.60, -0.15)
    # Faint muted key-ticks as HER types honest draft (38.2-39.05s)
    for k in range(9):
        _place(sfx, _clack(0.28), 38.22 + k * 0.095, 0.24, 0.18)
    # Whisper-soft rapid backspace ticks after silence (40.6-41.6s)
    for k in range(12):
        _place(sfx, _clack(0.35), 40.65 + k * 0.08, 0.25, 0.15)
    # Tiny phone lock click + 2 quiet fading concrete footsteps (well before 42.8s breath silence)
    _place(sfx, _clack(0.45), 41.68, 0.38, 0.22)
    for idx, ft_t in enumerate((41.88, 42.20)):
        fs_n = int(0.075 * SR)
        ft = _butter(rng.standard_normal(fs_n).astype(np.float32), (380, 1800), "band", 2)*np.exp(-np.arange(fs_n)/(0.018*SR))*(0.22 - idx*0.07)
        _place(sfx, ft, ft_t, 0.72, 0.28 + idx*0.18)
    # CLIMAX SIGNATURE HIT: thick paper RRRIIIP shattering dead silence (43.4s)!
    _place(sfx, _paper_rip(), 43.40, 1.05, 0.0)
    # Sunlit gravel footsteps (45.2-51.0s)
    for k in range(10):
        fs_n = int(0.08 * SR)
        ft = _butter(rng.standard_normal(fs_n).astype(np.float32), (500, 2600), "band", 2)*np.exp(-np.arange(fs_n)/(0.02*SR))*0.24
        _place(sfx, ft, 45.2 + k * 0.56, 0.85, 0.08 if k%2 else -0.08)
    # Distant peaceful train horn
    _place(sfx, _distant_horn(), 50.0, 0.85, -0.35)

    mix = music * 0.88 + sfx * 0.88
    # Smooth gentle tail fade to exact silence at 52.0s
    fade_n = int(0.75 * SR)
    mix[-fade_n:] *= np.linspace(1.0, 0.0, fade_n, dtype=np.float32)[:, None]
    # ENFORCE TRUE DEAD SILENCE inside S15 unsent draft hold (39.1 -> 40.6s) & pre-rip (42.8 -> 43.36s)!
    mix[int(39.10 * SR):int(40.60 * SR)] = 0.0
    mix[int(42.80 * SR):int(43.36 * SR)] = 0.0

    raw_p = os.path.join(OUT, "wt_sound_raw.wav")
    master_p = os.path.join(OUT, "wt_sound_master.wav")
    _write_wav(raw_p, mix)

    r1 = subprocess.run(["ffmpeg","-y","-hide_banner","-i",raw_p,"-af","loudnorm=I=-14.0:TP=-1.5:LRA=11.0:print_format=json","-f","null","-"], capture_output=True, text=True, check=True)
    st = json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r1.stderr, re.S).group(0))
    print("Pass 1 loudness:", {k: st[k] for k in ("input_i", "input_tp", "input_lra")})
    af2 = f"loudnorm=I=-14.0:TP=-1.5:LRA=11.0:linear=true:measured_I={st['input_i']}:measured_TP={st['input_tp']}:measured_LRA={st['input_lra']}:measured_thresh={st['input_thresh']}:offset={st['target_offset']}"
    subprocess.run(["ffmpeg","-y","-v","error","-i",raw_p,"-af",af2,"-ar",str(SR),"-ac","2","-c:a","pcm_s16le",master_p], check=True)
    print(f"Mastered NO-VO cinema soundtrack -> {master_p}")

if __name__ == "__main__":
    main()
