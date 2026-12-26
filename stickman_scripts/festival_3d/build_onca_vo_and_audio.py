"""Fast @onca_yt-style storyteller VO + tight staccato 'LOCK! LOCK! LOCK!' + Thriller Score.

Matches the 7-clip 90.0s structure (each clip 12-13s!):
  Clip 1 (00-13s): Festival Night + Opening + staccato LOCK! LOCK! LOCK!
  Clip 2 (13-26s): Disappearance morning (Ben gone, crying mom, elders, Enoch angry)
  Clip 3 (26-39s): Photo clue (Enoch + Sofia checking phone; Liam smiling next to kids)
  Clip 4 (39-52s): List clue (Old school book, Best Dancers, Ben circled + Thompson truth)
  Clip 5 (52-65s): Tunnel clue (Following Liam, trapdoor under stage -> Carter's house)
  Clip 6 (65-78s): Final rescue (Kids alive, police arrest Carter & Liam, light breaks through)
  Clip 7 (78-90s): Hero closing + staccato LOCK! LOCK! LOCK! + Moral

Voices:
  Narrator / Enoch: en-US-AndrewNeural (+14%, crisp energetic @onca_yt storyteller!)
  Elder / Thompson: en-US-ChristopherNeural (-8Hz, deep dramatic contrast voice!)
  LOCK! LOCK! LOCK!: Generated as single crisp clip x3 tightly spaced (0.30s!) + metallic snaps!
"""

import asyncio
import json
import math
import os
import re
import subprocess
import wave

import edge_tts
import numpy as np
from scipy import signal

SR = 48000
DURATION = 90.0
N_SAMPLES = int(round(DURATION * SR))

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VO_DIR = os.path.join(BASE_DIR, "vo")
OUT_DIR = os.path.join(BASE_DIR, "out")
os.makedirs(VO_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

NARR = "en-US-AndrewNeural"
DEEP = "en-US-ChristopherNeural"

# (id, start_target_s, voice, rate, pitch, text, html_chunks[(frac, html)])
SEGMENTS = [
    ("c1_a", 0.20, NARR, "+14%", "+0Hz",
     "In this town, everyone celebrates the festival smiling... except me.",
     [(0.45, "In this town, everyone celebrates <span class='hi-y'>SMILING</span>"),
      (1.00, "except <span class='hi-c'>ME.</span>")]),
    ("c1_b", 5.20, NARR, "+12%", "+0Hz",
     "Every house must come. No choice. Because after every festival, one child disappears.",
     [(0.45, "Every house must come. <span class='hi-r'>NO CHOICE.</span>"),
      (1.00, "After every festival, <span class='hi-r'>ONE CHILD DISAPPEARS.</span>")]),

    ("c2_a", 13.15, NARR, "+14%", "+0Hz",
     "This year James Carter gave gifts to every kid. Next morning, Ben is gone. His mom is crying, and the elders tell her to stay quiet.",
     [(0.40, "James Carter gave <span class='hi-y'>GIFTS</span> to every kid."),
      (0.70, "Next morning, <span class='hi-r'>BEN IS GONE.</span>"),
      (1.00, "The elders tell her to <span class='hi-r'>STAY QUIET.</span>")]),
    ("c2_b", 22.80, DEEP, "+0%", "-10Hz",
     "Enoch refuses. Not this time.",
     [(1.00, "Enoch refuses: <span class='hi-c'>NOT THIS TIME.</span>")]),

    ("c3", 26.20, NARR, "+15%", "+0Hz",
     "Enoch checks Sofia's festival photos on her phone. From the last three festivals, Liam stands beside every missing kid. Always close. Always smiling.",
     [(0.38, "Enoch checks <span class='hi-c'>SOFIA'S PHOTOS</span> on her phone."),
      (0.74, "<span class='hi-r'>LIAM</span> stands beside every missing kid."),
      (1.00, "Always close. <span class='hi-r'>ALWAYS SMILING.</span>")]),

    ("c4_a", 39.20, NARR, "+15%", "+0Hz",
     "In the abandoned school, inside a dusty book, Enoch finds a secret list of missing Best Dancers. Ben's name is circled in red.",
     [(0.52, "A dusty book hides a <span class='hi-y'>SECRET LIST</span> of Best Dancers."),
      (1.00, "<span class='hi-r'>BEN'S NAME</span> is circled in red.")]),
    ("c4_b", 46.80, DEEP, "+2%", "-10Hz",
     "Old man Thompson reveals the truth: Carter buys the children.",
     [(1.00, "Thompson: <span class='hi-r'>CARTER BUYS THE CHILDREN.</span>")]),

    ("c5", 52.20, NARR, "+15%", "+0Hz",
     "That night Enoch follows Liam behind the stage. Liam opens a wooden trapdoor to a secret tunnel leading straight to Carter's house. Carter picks. Liam marks. They steal them while everyone sleeps.",
     [(0.38, "Liam opens a <span class='hi-c'>TRAPDOOR</span> under the stage."),
      (0.70, "A secret tunnel straight to <span class='hi-y'>CARTER'S HOUSE.</span>"),
      (1.00, "Carter picks. <span class='hi-r'>LIAM MARKS.</span>")]),

    ("c6", 65.20, NARR, "+16%", "+0Hz",
     "Enoch hides a camera in the tunnel, catches Liam grabbing his little brother, and breaks into the locked room. Ben and every missing child are alive. He goes live, police arrive, and Carter is arrested.",
     [(0.35, "He catches Liam grabbing his <span class='hi-y'>LITTLE BROTHER.</span>"),
      (0.68, "<span class='hi-c'>BEN IS ALIVE!</span> Every child is alive!"),
      (1.00, "He goes live. <span class='hi-r'>CARTER IS ARRESTED.</span>")]),

    ("c7_a", 78.20, NARR, "+8%", "+0Hz",
     "In this town, everyone locked it... except me.",
     [(1.00, "In this town, everyone locked it... <span class='hi-c'>EXCEPT ME.</span>")]),
    ("c7_b", 86.20, NARR, "+0%", "-4Hz",
     "A festival should bring children joy, not take children away.",
     []),
]

LOCK_TIMES = [3.75, 81.80]  # Exact triple staccato "LOCK! LOCK! LOCK!" moments!


async def _gen_edge(text, voice, rate, pitch, out_wav):
    mp3 = out_wav.replace(".wav", ".mp3")
    await edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch).save(mp3)
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", mp3,
        "-af", "silenceremove=start_periods=1:start_threshold=-46dB:start_silence=0.02,"
               "areverse,silenceremove=start_periods=1:start_threshold=-46dB:start_silence=0.04,areverse",
        "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", out_wav,
    ], check=True)


def _read_wav(p):
    with wave.open(p, "rb") as wf:
        return np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0


def _write_wav_stereo(p, buf):
    pcm = (np.clip(buf, -0.999, 0.999) * 32767.0).astype(np.int16)
    with wave.open(p, "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def _place(buf, clip, t_sec, gain=1.0, pan=0.0):
    i0 = int(round(t_sec * SR))
    if i0 >= buf.shape[0] or i0 + clip.shape[0] <= 0: return
    src0 = max(0, -i0); dst0 = max(0, i0)
    n = min(clip.shape[0] - src0, buf.shape[0] - dst0)
    if n <= 0: return
    if clip.ndim == 1:
        ang = (pan * 0.5 + 0.5) * (math.pi * 0.5)
        buf[dst0:dst0+n, 0] += clip[src0:src0+n] * math.cos(ang) * gain * 1.414
        buf[dst0:dst0+n, 1] += clip[src0:src0+n] * math.sin(ang) * gain * 1.414
    else:
        buf[dst0:dst0+n] += clip[src0:src0+n] * gain


def _butter(data, cutoff, btype="low", order=3):
    nyq = SR * 0.5
    wn = [max(20.0, min(nyq * 0.96, c)) / nyq for c in cutoff] if isinstance(cutoff, (tuple, list)) else max(20.0, min(nyq * 0.96, float(cutoff))) / nyq
    return signal.sosfilt(signal.butter(order, wn, btype=btype, output="sos"), data, axis=0)


def _padlock_snap():
    n = int(SR * 0.22)
    t = np.arange(n, dtype=np.float32) / SR
    rng = np.random.default_rng(19)
    m = np.sin(2*math.pi*1900*t)*np.exp(-t*42) + _butter(rng.standard_normal(n).astype(np.float32), (2200, 8200), "band", 2)*np.exp(-t*65)*0.9
    th = np.sin(2*math.pi*(120*np.exp(-t*24)+46)*t)*np.exp(-t*28)*0.9
    return np.tanh((m*0.6 + th)*1.7).astype(np.float32) * 0.72


def _music_box(f, dur=1.2):
    n = int(SR * dur); t = np.arange(n, dtype=np.float32) / SR
    return ((np.sin(2*math.pi*f*t) + 0.3*np.sin(4*math.pi*f*t)*np.exp(-t*5)) * np.exp(-t*2.6) * (1 - np.exp(-t*500))).astype(np.float32) * 0.24


def _pad(freqs, dur, warm=False):
    n = int(SR * dur); t = np.arange(n, dtype=np.float32) / SR
    o = np.zeros(n, dtype=np.float32)
    for f in freqs: o += np.sin(2*math.pi*f*t) + 0.16*np.sin(2*math.pi*(f*1.004)*t)
    env = np.clip(t/0.7, 0, 1)*np.clip((dur-t)/0.7, 0, 1)
    return _butter(o/max(1,len(freqs))*env, 1600 if warm else 880, "low", 2).astype(np.float32)


def _drum(pitch=56, dur=0.28):
    n = int(SR * dur); t = np.arange(n, dtype=np.float32) / SR
    f = pitch + 90*np.exp(-t*32); ph = 2*math.pi*np.cumsum(f)/SR
    return (np.sin(ph)*np.exp(-t*10)).astype(np.float32) * 0.56


async def main():
    print("Generating @onca_yt-paced VO segments + staccato 'LOCK!' hit...")
    lock_wav = os.path.join(VO_DIR, "lock_single.wav")
    if not os.path.exists(lock_wav):
        await _gen_edge("Lock!", NARR, "+28%", "-6Hz", lock_wav)
    lock_clip = _read_wav(lock_wav)
    # Trim ultra-tight so triple hit punches like "hus! hus! hus!" (~0.26s each!)
    lock_clip = lock_clip[:min(len(lock_clip), int(0.32 * SR))]
    lock_clip = _butter(lock_clip, 80, "high", 2).astype(np.float32)
    lock_clip = lock_clip / (np.max(np.abs(lock_clip)) + 1e-6) * 0.85

    vo = np.zeros((N_SAMPLES, 2), dtype=np.float32)
    duck = np.ones(N_SAMPLES, dtype=np.float32)
    captions = []

    for sid, t0, voice, rate, pitch, text, chunks in SEGMENTS:
        wav = os.path.join(VO_DIR, f"{sid}.wav")
        if not os.path.exists(wav):
            await _gen_edge(text, voice, rate, pitch, wav)
        clip = _read_wav(wav)
        clip = _butter(clip, 65, "high", 2).astype(np.float32)
        rms = float(np.sqrt(np.mean(clip**2) + 1e-12))
        clip *= min(0.86/(float(np.max(np.abs(clip)))+1e-6), 0.22/max(rms,1e-6))
        dur = len(clip) / SR
        _place(vo, clip, t0, 1.0, 0.0)
        i0, i1 = max(0, int((t0-0.08)*SR)), min(N_SAMPLES, int((t0+dur+0.12)*SR))
        duck[i0:i1] = np.minimum(duck[i0:i1], 0.34)
        # Timed captions
        prev = 0.0
        for frac, html in chunks:
            captions.append({"start": round(t0 + prev*dur, 2), "end": round(t0 + frac*dur, 2), "html": html})
            prev = frac
        print(f"  [{sid:5s}] {t0:5.2f} -> {t0+dur:5.2f} ({dur:4.2f}s)")

    # Staccato triple "LOCK! LOCK! LOCK!" mimicking viral "hus! hus! hus!" rhythm!
    snap = _padlock_snap()
    sfx = np.zeros((N_SAMPLES, 2), dtype=np.float32)
    for lt in LOCK_TIMES:
        # Sudden drop to near-silence right before triple hit!
        i0, i1 = int((lt-0.12)*SR), int((lt+1.25)*SR)
        duck[max(0,i0):min(N_SAMPLES,i1)] = 0.05
        for k in range(3):
            ts = lt + k * 0.34
            g_hit = 0.88 + k * 0.08  # rising tension on 3rd hit!
            _place(vo, lock_clip, ts, g_hit, 0.0)
            _place(sfx, snap, ts + 0.02, 0.72 + k*0.08, (k-1)*0.22)
        captions.append({"start": round(lt, 2), "end": round(lt+1.25, 2), "html": "<span class='hi-r'>LOCK!  LOCK!  LOCK!</span>"})

    # Haunting dynamic thriller score across all 7 clips (90s)
    music = np.zeros((N_SAMPLES, 2), dtype=np.float32)
    notes = [523.25, 622.25, 698.46, 830.61, 698.46, 622.25]
    for i, tn in enumerate(np.arange(0.1, 13.0, 0.85)):
        _place(music, _music_box(notes[i%len(notes)], 1.2), float(tn), 0.32, -0.2 if i%2 else 0.2)
    _place(music, _pad((87.31, 130.81, 103.83), 26.0, False), 0.0, 0.28)
    _place(music, _pad((77.78, 116.54, 155.56), 13.0, False), 13.0, 0.28)
    for i, tt in enumerate(np.arange(26.0, 65.0, 0.45)):
        _place(music, _drum(54 if i%2==0 else 108, 0.16), float(tt), 0.26 if i%2==0 else 0.14)
    _place(music, _pad((65.41, 98.0, 123.47), 39.0, False), 26.0, 0.26)
    for tt in np.arange(65.0, 78.0, 0.34):
        _place(music, _drum(48, 0.26), float(tt), 0.46)
    _place(music, _pad((130.81, 164.81, 196.0, 261.63), 13.5, True), 70.0, 0.32)
    for i, tn in enumerate(np.arange(78.0, 89.0, 0.95)):
        _place(music, _music_box(notes[i%4], 1.4), float(tn), 0.28)

    bed = np.tanh((music * duck[:, None] * 0.85 + sfx * 0.72) * 1.1) * 0.54
    raw = bed + vo * 0.86
    raw_p = os.path.join(OUT_DIR, "sound_raw.wav")
    master_p = os.path.join(OUT_DIR, "sound_master.wav")
    _write_wav_stereo(raw_p, raw)

    # Two-pass linear loudnorm to -14.0 LUFS
    r1 = subprocess.run(["ffmpeg","-y","-hide_banner","-i",raw_p,"-af","loudnorm=I=-14.0:TP=-1.5:LRA=8.0:print_format=json","-f","null","-"], capture_output=True, text=True, check=True)
    st = json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r1.stderr, re.S).group(0))
    af2 = f"loudnorm=I=-14.0:TP=-1.5:LRA=8.0:linear=true:measured_I={st['input_i']}:measured_TP={st['input_tp']}:measured_LRA={st['input_lra']}:measured_thresh={st['input_thresh']}:offset={st['target_offset']}"
    subprocess.run(["ffmpeg","-y","-v","error","-i",raw_p,"-af",af2,"-ar",str(SR),"-ac","2","-c:a","pcm_s16le",master_p], check=True)
    json.dump({"duration": DURATION, "captions": captions}, open(os.path.join(VO_DIR, "manifest.json"), "w", encoding="utf-8"), indent=2)
    print(f"DONE! Audio master -> {master_p} | {len(captions)} timed captions")

asyncio.run(main())
