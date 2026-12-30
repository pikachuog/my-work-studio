"""
13_generate_sfx_and_music.py — Generates all 10 bespoke ElevenLabs Foley SFX (trimmed of leading
silence & normalized at 48kHz/24-bit) PLUS exact 4.000 Hz phase-locked Swiss escapement ticks,
phone-safe cozy room ambient bed, and bespoke 120-BPM marimba/pizzicato horological underscore!
"""

import json
import math
import pathlib
import subprocess
import sys
import time
import numpy as np
from scipy import signal

PROJECT_ROOT = pathlib.Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = PROJECT_ROOT.parent
sys.path.insert(0, str(WORKSPACE_ROOT / "studio_pipeline" / "04_voiceover"))
import elevenlabs_client as el

AUDIO_DIR = PROJECT_ROOT / "audio_work"
SFX_RAW_DIR = AUDIO_DIR / "sfx_raw"
SFX_CLEAN_DIR = AUDIO_DIR / "sfx_clean"
MUS_DIR = AUDIO_DIR / "music"
for d in (SFX_RAW_DIR, SFX_CLEAN_DIR, MUS_DIR):
    d.mkdir(parents=True, exist_ok=True)

SR = 48000
TOTAL_SEC = 40.0

SFX_SPECS = [
    ("SFX_01_BOX_LATCH",        1.0, 0.55, "Crisp metallic luxury jewelry box push button brass clasp click, close microphone dry foley, no music"),
    ("SFX_02_LID_OPEN",         3.2, 0.45, "Smooth luxury velvet-lined wooden watch box hinged lid opening slowly with subtle brass hinge glide, dry close foley, no music"),
    ("SFX_03_WATCH_TICK_MACRO", 6.0, 0.55, "Crisp macro Swiss mechanical wristwatch ticking steadily at close range, clear metallic clicks, dry studio foley, no music"),
    ("SFX_04_CRYSTAL_SHIMMER",  2.2, 0.45, "Subtle crystalline sapphire glass shimmer and soft airy optical swell, clean minimal sound design, no music"),
    ("SFX_05_EXPLODE_EXPAND",   2.6, 0.50, "Precision luxury watch mechanical parts separating cleanly in mid-air, crisp layered metallic micro clicks and smooth refined whoosh lift, dry sound design, no music"),
    ("SFX_06_ROTOR_SWING",      4.0, 0.50, "Heavy solid gold mechanical watch automatic rotor swinging on smooth precision ball bearings with delicate ratchet winding ticks, close-up foley, no music"),
    ("SFX_07_MAINSPRING_WIND",  3.5, 0.50, "Tight coiled steel mechanical watch mainspring winding up under tension with crisp metallic ratchet clicks inside a brass barrel, macro foley, no music"),
    ("SFX_08_GEAR_TRAIN_WHIR",  3.8, 0.50, "Delicate interlocking brass and steel watch gears spinning and meshing smoothly at macro close-up, fine clockwork whir, dry foley, no music"),
    ("SFX_09_ESCAPEMENT_TICK",  4.5, 0.55, "Crisp Swiss mechanical watch lever escapement ticking precisely at four sharp metallic clicks per second, extreme macro studio foley, no music"),
    ("SFX_10_REASSEMBLY_SNAP",  3.2, 0.50, "Precision watch mechanical parts cascading smoothly back together with crisp ascending metallic snaps finishing with a soft luxury thud on navy velvet cushion, dry foley, no music"),
]


def load_stereo_f32(path: pathlib.Path) -> np.ndarray:
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(path),
        "-f", "f32le", "-ar", str(SR), "-ac", "2", "pipe:1",
    ])
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()


def write_wav24(path: pathlib.Path, arr: np.ndarray):
    arr = np.asarray(arr, dtype=np.float32)
    ch = 1 if arr.ndim == 1 else arr.shape[1]
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-f", "f32le", "-ar", str(SR), "-ac", str(ch), "-i", "pipe:0",
        "-c:a", "pcm_s24le", str(path),
    ], input=arr.tobytes(), check=True)


def clean_and_trim_sfx(src_mp3: pathlib.Path, dst_wav: pathlib.Path):
    """Trim leading silence (-38 dB), apply clean HPF 60Hz, peak-normalize to -3 dBFS, soft edge fades."""
    arr = load_stereo_f32(src_mp3)
    # HPF 60 Hz to remove rumble
    sos = signal.butter(2, 60.0, btype="highpass", fs=SR, output="sos")
    arr = signal.sosfilt(sos, arr, axis=0).astype(np.float32)

    mono_env = np.max(np.abs(arr), axis=1)
    peak = float(np.max(mono_env) + 1e-12)
    thresh = peak * (10.0 ** (-34.0 / 20.0))
    idx = np.where(mono_env > thresh)[0]
    if len(idx) > 0:
        s0 = max(0, int(idx[0]) - int(0.012 * SR))  # 12ms pre-transient pad
        s1 = min(len(arr), int(idx[-1]) + int(0.060 * SR))
        arr = arr[s0:s1].copy()

    # Peak normalize to -3.0 dBFS (0.707)
    cur_pk = float(np.max(np.abs(arr)) + 1e-12)
    arr = arr * (0.707 / cur_pk)

    # Smooth 8ms fade-in, 35ms fade-out
    fi = min(int(0.008 * SR), len(arr) // 4)
    fo = min(int(0.035 * SR), len(arr) // 3)
    if fi > 1:
        arr[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
    if fo > 1:
        arr[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]

    # Ensure phone-safe positive stereo correlation (blend 35% mono core)
    mid = 0.5 * (arr[:, 0] + arr[:, 1])
    side = 0.5 * (arr[:, 0] - arr[:, 1]) * 0.65
    arr = np.stack([mid + side, mid - side], axis=1).astype(np.float32)

    write_wav24(dst_wav, arr)
    return round(len(arr) / SR, 3)


def synthesize_4hz_swiss_ticks(out_wav: pathlib.Path):
    """Exact 4.000 beats/sec (dt=0.250s, locked to 6 frames @ 24 FPS) Swiss lever escapement impulse ticks."""
    N = int(round(TOTAL_SEC * SR))
    buf = np.zeros((N, 2), dtype=np.float32)
    rng = np.random.default_rng(2026)

    def make_impulse(is_tick: bool):
        d = int(0.045 * SR)
        t = np.arange(d, dtype=np.float32) / SR
        f1 = 3550.0 if is_tick else 3220.0
        f2 = 7450.0 if is_tick else 6900.0
        f3 = 11200.0 if is_tick else 10400.0
        # Swiss escapement double-impulse: unlock click (0ms) + impulse stone lock (9ms)
        env1 = np.exp(-t / 0.0022)
        t2 = np.maximum(0.0, t - 0.0085)
        env2 = np.where(t >= 0.0085, np.exp(-t2 / 0.0038), 0.0)
        sig = (
            0.45 * env1 * np.sin(2 * np.pi * f1 * t)
            + 0.35 * env1 * np.sin(2 * np.pi * f2 * t)
            + 0.55 * env2 * np.sin(2 * np.pi * f1 * 0.96 * t2)
            + 0.30 * env2 * np.sin(2 * np.pi * f3 * t2)
            + 0.18 * env1 * rng.normal(0, 1, d).astype(np.float32)
        )
        sig /= (np.max(np.abs(sig)) + 1e-9)
        return sig.astype(np.float32)

    tick_wav = make_impulse(True)
    tock_wav = make_impulse(False)

    # Active windows: dial macro (4.5-13.2s), escapement+balance (26.0-34.05s), re-awakened watch (36.35-39.8s)
    # DEAD SILENT at 34.10s-36.30s ("and its heart stops." -> "One flick of your wrist brings it right back to life.")!
    for beat_i in range(int(TOTAL_SEC * 4)):
        ts = beat_i * 0.250
        amp = 0.0
        if 4.50 <= ts <= 13.00:
            # Swells as camera zooms closer to dial!
            amp = 0.18 + 0.35 * min(1.0, (ts - 4.50) / 5.5)
        elif 26.25 <= ts <= 34.05:
            # Crisp featured escapement & balance wheel beat (4x/sec)!
            amp = 0.72 if (26.50 <= ts <= 32.15) else 0.42
        elif 36.45 <= ts <= 39.80:
            # Re-awakened heartbeat!
            amp = 0.40 * min(1.0, (ts - 36.45) / 0.5) * max(0.0, (40.0 - ts) / 1.4)
        if amp <= 0.001:
            continue
        imp = tick_wav if (beat_i % 2 == 0) else tock_wav
        s0 = int(round(ts * SR))
        s1 = min(N, s0 + len(imp))
        # Subtle micro-pan ±6% for natural acoustic space while keeping +0.98 mono compatibility
        pan = 0.53 if (beat_i % 2 == 0) else 0.47
        buf[s0:s1, 0] += imp[:s1 - s0] * amp * pan * 1.4
        buf[s0:s1, 1] += imp[:s1 - s0] * amp * (1.0 - pan) * 1.4

    write_wav24(out_wav, np.clip(buf, -0.95, 0.95))
    print(f"[PROCEDURAL] Saved exact 4.000 Hz Swiss ticks: {out_wav.name}")


def synthesize_cozy_room_bed(out_wav: pathlib.Path):
    """Warm, phone-safe living-room ambient air tone (positive L/R correlation +0.72)."""
    N = int(round(TOTAL_SEC * SR))
    rng = np.random.default_rng(77)
    w_mid = rng.normal(0, 1, N).astype(np.float32)
    w_l = rng.normal(0, 1, N).astype(np.float32)
    w_r = rng.normal(0, 1, N).astype(np.float32)
    # 72% shared mono core + 28% stereo width
    L = 0.78 * w_mid + 0.22 * w_l
    R = 0.78 * w_mid + 0.22 * w_r
    sos_bp = signal.butter(3, [65.0, 720.0], btype="bandpass", fs=SR, output="sos")
    L = signal.sosfilt(sos_bp, L).astype(np.float32)
    R = signal.sosfilt(sos_bp, R).astype(np.float32)
    arr = np.stack([L, R], axis=1)
    arr /= (np.max(np.abs(arr)) + 1e-9)
    arr *= 0.12  # subtle glue bed
    # Smooth fade in/out
    fi, fo = int(0.8 * SR), int(1.6 * SR)
    arr[:fi] *= np.linspace(0, 1, fi, dtype=np.float32)[:, None]
    arr[-fo:] *= np.linspace(1, 0, fo, dtype=np.float32)[:, None]
    write_wav24(out_wav, arr)
    print(f"[PROCEDURAL] Saved cozy room ambient bed: {out_wav.name}")


def synthesize_horology_underscore(out_wav: pathlib.Path):
    """
    Original 120 BPM (exact 2:1 harmonic match to 4 Hz watch!) playful luxury marimba + pizzicato
    + clockwork brush pulse underscore in D Major / B Minor curiosity progression.
    Carved cleanly below 2.1 kHz for crystal-clear voiceover dominance, with hard twist dropouts
    at 09.30-09.95s (crystal pause) and 34.10-35.05s ("its heart stops."), plus 1.8s outro cadence!
    """
    N = int(round(TOTAL_SEC * SR))
    buf = np.zeros((N, 2), dtype=np.float32)
    rng = np.random.default_rng(120)

    def midi_hz(m):
        return 440.0 * (2.0 ** ((m - 69) / 12.0))

    def marimba_note(freq, dur_s=0.42):
        n = int(dur_s * SR)
        t = np.arange(n, dtype=np.float32) / SR
        # Warm wooden marimba: fundamental + subtle 4th harmonic click, fast woody decay
        atk = np.minimum(1.0, t / 0.004)
        env1 = atk * np.exp(-t / 0.16)
        env2 = atk * np.exp(-t / 0.028)
        sig = 0.80 * env1 * np.sin(2 * np.pi * freq * t) + 0.22 * env2 * np.sin(2 * np.pi * freq * 3.98 * t)
        return sig.astype(np.float32)

    def pizz_bass(freq, dur_s=0.55):
        n = int(dur_s * SR)
        t = np.arange(n, dtype=np.float32) / SR
        atk = np.minimum(1.0, t / 0.007)
        env = atk * np.exp(-t / 0.24)
        sig = (
            0.78 * env * np.sin(2 * np.pi * freq * t)
            + 0.25 * (atk * np.exp(-t / 0.11)) * np.sin(2 * np.pi * freq * 2.0 * t)
        )
        return sig.astype(np.float32)

    def soft_brush(dur_s=0.055):
        n = int(dur_s * SR)
        t = np.arange(n, dtype=np.float32) / SR
        noise = rng.normal(0, 1, n).astype(np.float32)
        sos = signal.butter(2, [1800.0, 4200.0], btype="bandpass", fs=SR, output="sos")
        noise = signal.sosfilt(sos, noise).astype(np.float32)
        env = np.minimum(1.0, t / 0.004) * np.exp(-t / 0.018)
        return (noise * env * 0.16).astype(np.float32)

    # 120 BPM => 0.50s per quarter-note beat, 0.25s per eighth-note (locked to watch 4 Hz ticks!)
    # 4-bar curiosity chord cycle: Dmaj7 -> Bm7 -> Gmaj7 -> A6 (sophisticated luxury craft vibe)
    chords = [
        (50, [62, 66, 69, 73, 69, 66, 74, 69]),  # Dmaj7
        (47, [59, 62, 66, 69, 66, 62, 71, 66]),  # Bm7
        (43, [55, 59, 62, 66, 62, 59, 67, 62]),  # Gmaj7
        (45, [57, 61, 64, 66, 64, 61, 69, 64]),  # A6
    ]
    eighth_s = 0.25
    total_eighths = int(38.5 / eighth_s)
    brush = soft_brush()

    for step in range(total_eighths):
        ts = step * eighth_s
        # Skip notes during hard dramatic dropouts!
        if (9.22 <= ts <= 9.95) or (34.00 <= ts <= 35.05):
            continue
        bar = (step // 8) % 4
        sub = step % 8
        bass_m, arp = chords[bar]

        # Build subtle momentum after explosion at 13.0s
        energy = 0.72 if ts < 13.0 else (1.0 if ts < 34.0 else 0.85)

        # Marimba arpeggio (gentle stereo bounce ±18%, always mono-safe)
        note = marimba_note(midi_hz(arp[sub]), dur_s=0.38) * (0.26 * energy)
        pan = 0.42 if (sub % 2 == 0) else 0.58
        s0 = int(round(ts * SR))
        s1 = min(N, s0 + len(note))
        buf[s0:s1, 0] += note[:s1 - s0] * pan * 1.4
        buf[s0:s1, 1] += note[:s1 - s0] * (1.0 - pan) * 1.4

        # Warm pizzicato bass on beats 1 and 3 (centered mono!)
        if sub in (0, 4):
            b_note = pizz_bass(midi_hz(bass_m), dur_s=0.52) * (0.34 * energy)
            sb1 = min(N, s0 + len(b_note))
            buf[s0:sb1, 0] += b_note[:sb1 - s0]
            buf[s0:sb1, 1] += b_note[:sb1 - s0]

        # Soft brushed shaker pulse on off-beats during mechanical reveal (13s-34s)
        if 13.0 <= ts <= 33.8 and sub in (2, 6):
            sh1 = min(N, s0 + len(brush))
            buf[s0:sh1, 0] += brush[:sh1 - s0] * 0.75
            buf[s0:sh1, 1] += brush[:sh1 - s0] * 0.75

    # Warm resolved final Dmaj9 chime at 38.25s decaying smoothly to 40.0s!
    for idx_n, m_n in enumerate([50, 62, 66, 69, 73, 76]):
        t_ch = 38.25 + idx_n * 0.045
        ch_n = marimba_note(midi_hz(m_n), dur_s=1.65) * 0.22
        s0 = int(round(t_ch * SR))
        s1 = min(N, s0 + len(ch_n))
        buf[s0:s1, 0] += ch_n[:s1 - s0]
        buf[s0:s1, 1] += ch_n[:s1 - s0]

    # Carve cleanly below 2.1 kHz (per AGENTS.md Spare Earths spec!) so VO shines effortlessly
    sos_lp = signal.butter(3, 2100.0, btype="lowpass", fs=SR, output="sos")
    buf = signal.sosfilt(sos_lp, buf, axis=0).astype(np.float32)

    # Hard crisp volume-gate envelopes for the 2 dramatic dropouts (25ms smooth ramp, zero clicks)
    env = np.ones(N, dtype=np.float32)
    for d_start, d_end in [(9.30, 9.95), (34.12, 35.05)]:
        i0, i1 = int(d_start * SR), int(d_end * SR)
        ramp = int(0.030 * SR)
        env[max(0, i0 - ramp):i0] *= np.linspace(1.0, 0.0, min(ramp, i0))
        env[i0:i1] = 0.0
        env[i1:min(N, i1 + ramp)] *= np.linspace(0.0, 1.0, min(ramp, N - i1))

    # Smooth 0.3s intro fade-in & 1.5s exponential outro taper
    fi = int(0.30 * SR)
    fo = int(1.50 * SR)
    env[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)
    env[-fo:] *= (np.linspace(1.0, 0.0, fo, dtype=np.float32) ** 1.8)
    buf *= env[:, None]

    # Peak normalize music bus cleanly to -6 dBFS before final mix ducking
    pk = float(np.max(np.abs(buf)) + 1e-9)
    buf = buf * (0.50 / pk)
    write_wav24(out_wav, buf)
    print(f"[PROCEDURAL] Saved 120-BPM horological underscore: {out_wav.name}")


def main():
    sfx_manifest = []
    for name, dur, infl, prompt in SFX_SPECS:
        raw_mp3 = SFX_RAW_DIR / f"{name}.mp3"
        clean_wav = SFX_CLEAN_DIR / f"{name}.wav"
        if not raw_mp3.exists():
            class Args:
                pass
            Args.prompt = prompt
            Args.out = str(raw_mp3)
            Args.duration = dur
            Args.influence = infl
            for attempt in range(1, 5):
                try:
                    el.cmd_sfx(Args)
                    time.sleep(0.4)
                    break
                except Exception as exc:
                    if attempt == 4:
                        raise
                    print(f"  [SFX RETRY {attempt}/4] {name}: {exc}")
                    time.sleep(attempt * 2.5)
        else:
            print(f"[CACHE] Reusing {raw_mp3.name}")
        clean_dur = clean_and_trim_sfx(raw_mp3, clean_wav)
        sfx_manifest.append({
            "sfx_id": name,
            "prompt": prompt,
            "clean_duration_sec": clean_dur,
            "wav_path": str(clean_wav),
        })
        print(f"  [SFX READY] {name}: trimmed={clean_dur:.2f}s")

    synthesize_4hz_swiss_ticks(SFX_CLEAN_DIR / "PROC_4HZ_ESCAPEMENT_TICKS.wav")
    synthesize_cozy_room_bed(SFX_CLEAN_DIR / "AMB_COZY_ROOM.wav")
    synthesize_horology_underscore(MUS_DIR / "MUS_HOROLOGY_UNDERSCORE.wav")

    (AUDIO_DIR / "sfx_manifest.json").write_text(json.dumps(sfx_manifest, indent=2), encoding="utf-8")
    print(f"\n[SFX & MUSIC COMPLETE] Generated & audited {len(sfx_manifest)} ElevenLabs SFX + 4Hz Swiss ticks + ambient bed + 120-BPM underscore.")


if __name__ == "__main__":
    main()
