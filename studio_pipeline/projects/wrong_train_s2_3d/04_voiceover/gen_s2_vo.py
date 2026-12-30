"""Generate single-take ElevenLabs narration + word-level timestamps for Style 2 (02-flat-stickmen-in-3d).

- Reads ELEVENLABS_API_KEY strictly from workspace root .env (never printed).
- Single cohesive take using Liam (TX3LPaxmHKxFdv7VOQHJ) via /with-timestamps.
- Pronounces 'tear here' as /tɛər hɪər/ ('tare here' in TTS, mapped back to 'tear' in captions).
- Builds 1-2 word Montserrat ExtraBold caption blocks + tight compressed audio master (-14 LUFS, LRA ~2-3, TP <= -1.4 dBTP).
"""

import base64
import json
import math
import os
import re
import subprocess
import wave

import numpy as np
import requests
from scipy import signal

BASE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(BASE, ".."))
ROOT_ENV = os.path.abspath(os.path.join(PROJ, "..", "..", "..", ".env"))
VOICE_ID = "TX3LPaxmHKxFdv7VOQHJ"  # Liam — warm, confident, slightly amused male narrator
MODEL_ID = "eleven_multilingual_v2"
SR = 48000

FUNC_WORDS = {
    "a", "an", "the", "of", "to", "in", "on", "at", "by", "for", "with",
    "and", "or", "but", "yet", "as", "is", "it", "he", "she", "his", "her",
    "one", "two", "just", "so", "an", "no", "all",
}


def load_api_key() -> str:
    if os.environ.get("ELEVENLABS_API_KEY"):
        return os.environ["ELEVENLABS_API_KEY"].strip()
    if os.path.exists(ROOT_ENV):
        for ln in open(ROOT_ENV, "r", encoding="utf-8", errors="ignore"):
            ln = ln.strip()
            if ln.startswith("ELEVENLABS_API_KEY="):
                return ln.split("=", 1)[1].strip().strip('"').strip("'")
    raise RuntimeError("ELEVENLABS_API_KEY not found in env or root .env")


def align_to_words(alignment: dict) -> list:
    chars = alignment.get("characters", [])
    starts = alignment.get("character_start_times_seconds", [])
    ends = alignment.get("character_end_times_seconds", [])
    words = []
    cur = []
    w_s = None
    w_e = None
    for ch, s, e in zip(chars, starts, ends):
        if ch.isspace():
            if cur:
                words.append({"word": "".join(cur), "start": round(w_s, 3), "end": round(w_e, 3)})
                cur, w_s, w_e = [], None, None
        else:
            if w_s is None:
                w_s = s
            w_e = e
            cur.append(ch)
    if cur:
        words.append({"word": "".join(cur), "start": round(w_s, 3), "end": round(w_e, 3)})
    # Map phonetic 'tare' -> 'tear' cleanly for captions!
    for w in words:
        if re.sub(r"[^a-zA-Z]", "", w["word"]).lower() == "tare":
            w["word"] = w["word"].replace("tare", "tear").replace("Tare", "Tear")
    return words


def build_captions(words: list) -> list:
    """02_SKILL.md rule: 1 word in 70-83% of captions, else 2 (function word paired w/ neighbor)."""
    caps = []
    i = 0
    while i < len(words):
        w = words[i]["word"]
        clean = re.sub(r"[^a-zA-Z]", "", w).lower()
        # Keep short quoted skeptic lines compactly grouped (1-2w mostly)
        if clean in FUNC_WORDS and i + 1 < len(words) and not w.endswith((".", "?", "!", ",")):
            nxt = words[i + 1]["word"]
            caps.append({
                "text": f"{w} {nxt}",
                "start": words[i]["start"],
                "end": words[i + 1]["end"],
                "word_count": 2,
            })
            i += 2
        else:
            caps.append({
                "text": w,
                "start": words[i]["start"],
                "end": words[i]["end"],
                "word_count": 1,
            })
            i += 1
    # Hard swap: extend each caption until next caption starts (-0.05s lead / 0-3f before onset)
    for k in range(len(caps)):
        caps[k]["show_from"] = round(max(0.0, caps[k]["start"] - 0.05), 3)
    for k in range(len(caps) - 1):
        caps[k]["show_to"] = caps[k + 1]["show_from"]
    if caps:
        caps[-1]["show_to"] = round(words[-1]["end"] + 0.15, 3)
    return caps


def _butter(x, cut, btype="low", order=3):
    nyq = SR * 0.5
    wn = [max(20.0, min(nyq * 0.96, c)) / nyq for c in cut] if isinstance(cut, (tuple, list)) else max(20.0, min(nyq * 0.96, float(cut))) / nyq
    return signal.sosfilt(signal.butter(order, wn, btype=btype, output="sos"), x, axis=0)


def _pluck(freq, dur=0.45):
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float32) / SR
    raw = np.sin(2 * math.pi * freq * t) + 0.35 * np.sin(4 * math.pi * freq * t) * np.exp(-t * 9.0) + 0.12 * np.sin(6 * math.pi * freq * t) * np.exp(-t * 14.0)
    env = (1.0 - np.exp(-t * 280.0)) * np.exp(-t * 6.5)
    return _butter(raw * env, 2100.0, "low", 2).astype(np.float32)


def _place(buf, clip, ts, gain=1.0, pan=0.0):
    i0 = int(round(ts * SR))
    if i0 >= buf.shape[0] or i0 + clip.shape[0] <= 0:
        return
    s0 = max(0, -i0)
    d0 = max(0, i0)
    n = min(clip.shape[0] - s0, buf.shape[0] - d0)
    if n <= 0:
        return
    ang = (pan * 0.5 + 0.5) * (math.pi * 0.5)
    buf[d0:d0 + n, 0] += clip[s0:s0 + n] * math.cos(ang) * gain * 1.414
    buf[d0:d0 + n, 1] += clip[s0:s0 + n] * math.sin(ang) * gain * 1.414


def _sfx_clack(dur=0.11):
    n = int(SR * dur); t = np.arange(n, dtype=np.float32) / SR
    nz = np.random.default_rng(19).standard_normal(n).astype(np.float32)
    return (_butter(nz * np.exp(-t * 90), (850, 4400), "band", 2) * 0.75 + np.sin(2 * math.pi * 170 * t) * np.exp(-t * 50) * 0.45).astype(np.float32)


def _sfx_whoosh(dur=0.45):
    n = int(SR * dur); t = np.arange(n, dtype=np.float32) / SR
    nz = np.random.default_rng(31).standard_normal(n).astype(np.float32)
    env = np.maximum(0.0, np.sin(math.pi * t / dur)) ** 1.4
    return _butter(nz * env, (350, 2600), "band", 2).astype(np.float32) * 0.45


def _sfx_rip():
    n = int(SR * 0.44); t = np.arange(n, dtype=np.float32) / SR
    rng = np.random.default_rng(88)
    nz = rng.standard_normal(n).astype(np.float32)
    grain = np.clip(np.sin(2 * math.pi * 62 * t + rng.uniform(0, 6.28, n) * 0.2) + 0.45, 0.15, 1.0)
    env = np.clip(t / 0.02, 0, 1) * np.exp(-np.maximum(0, t - 0.07) * 7.5)
    return np.tanh(_butter(nz * grain * env, (1500, 9000), "band", 3) * 1.4).astype(np.float32) * 0.75


def _find_word_ts(words: list, target: str, fallback: float) -> float:
    tl = target.lower()
    for w in words:
        if re.sub(r"[^a-zA-Z0-9]", "", w["word"]).lower() == tl:
            return w["start"]
    return fallback


def build_audio_master(vo_mp3: str, words: list):
    # Decode VO MP3 -> 48kHz stereo float32
    vo_pcm = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", vo_mp3, "-ar", str(SR), "-ac", "2", "-f", "s16le", "pipe:1"],
        capture_output=True, check=True,
    )
    vo = np.frombuffer(vo_pcm.stdout, dtype=np.int16).reshape(-1, 2).astype(np.float32) / 32768.0
    # Trim leading silence tightly so VO starts right near frame 0!
    env = np.max(np.abs(vo), axis=1)
    nz_idx = np.where(env > 0.008)[0]
    lead_cut_s = 0.0
    if len(nz_idx) and nz_idx[0] > int(0.03 * SR):
        cut = max(0, nz_idx[0] - int(0.015 * SR))
        lead_cut_s = cut / float(SR)
        vo = vo[cut:]
        for w in words:
            w["start"] = round(max(0.0, w["start"] - lead_cut_s), 3)
            w["end"] = round(max(0.0, w["end"] - lead_cut_s), 3)

    # Slight uniform tempo adjust if outside 58.5-61.5s to stay crisp inside 59-61s!
    raw_dur = vo.shape[0] / float(SR)
    tempo = 1.0
    if raw_dur < 56.5 or raw_dur > 62.5:
        tempo = max(0.86, min(1.18, raw_dur / 59.8))
        vo_adj = os.path.join(BASE, "s2_vo_tempo.wav")
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", vo_mp3, "-af", f"atempo={tempo:.4f}", "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", vo_adj],
            check=True,
        )
        pcm2 = subprocess.run(["ffmpeg", "-v", "error", "-i", vo_adj, "-ar", str(SR), "-ac", "2", "-f", "s16le", "pipe:1"], capture_output=True, check=True)
        vo = np.frombuffer(pcm2.stdout, dtype=np.int16).reshape(-1, 2).astype(np.float32) / 32768.0
        for w in words:
            w["start"] = round(w["start"] / tempo, 3)
            w["end"] = round(w["end"] / tempo, 3)
        lead_cut_s = 0.0
        env = np.max(np.abs(vo), axis=1)
        nz_idx = np.where(env > 0.008)[0]
        if len(nz_idx) and nz_idx[0] > int(0.02 * SR):
            cut = max(0, nz_idx[0] - int(0.01 * SR))
            lead_cut_s = cut / float(SR)
            vo = vo[cut:]
            for w in words:
                w["start"] = round(max(0.0, w["start"] - lead_cut_s), 3)
                w["end"] = round(max(0.0, w["end"] - lead_cut_s), 3)

    dur = round(vo.shape[0] / float(SR) + 0.12, 3)
    N = int(round(dur * SR))
    vo_pad = np.zeros((N, 2), dtype=np.float32)
    vo_pad[:vo.shape[0]] = vo

    # Curious light pizzicato/pluck music bed ~20 dB under VO!
    bed = np.zeros((N, 2), dtype=np.float32)
    notes = [293.66, 349.23, 440.0, 349.23, 261.63, 329.63, 392.0, 329.63,
             220.0, 261.63, 329.63, 261.63, 233.08, 293.66, 349.23, 293.66]
    step = 0.28
    k = 0
    while k * step < dur - 0.15:
        ts = k * step
        f = notes[k % len(notes)]
        if ts > dur * 0.88:
            f = [261.63, 329.63, 392.0, 523.25][k % 4]
        _place(bed, _pluck(f, 0.34), ts, 0.085, -0.22 if k % 2 else 0.22)
        k += 1

    # Synced crisp SFX cues anchored to actual spoken words!
    sfx = np.zeros((N, 2), dtype=np.float32)
    _place(sfx, _sfx_whoosh(0.55), 0.10, 0.35, 0.0)
    _place(sfx, _sfx_clack(0.11), _find_word_ts(words, "Stop", 4.5), 0.38, 0.15)
    _place(sfx, _sfx_clack(0.09), _find_word_ts(words, "pings", 10.2), 0.35, 0.28)
    _place(sfx, _sfx_whoosh(0.45), _find_word_ts(words, "flips", 22.0), 0.42, 0.0)
    _place(sfx, _sfx_clack(0.12), _find_word_ts(words, "Express", 23.8), 0.50, -0.15)
    _place(sfx, _sfx_clack(0.10), _find_word_ts(words, "rails", 41.2), 0.45, 0.12)
    _place(sfx, _sfx_rip(), _find_word_ts(words, "rips", 57.0), 0.65, 0.0)

    # Gentle tail fade last 0.18s
    mix = vo_pad * 1.0 + bed * 0.72 + sfx * 0.58
    fn = int(0.15 * SR)
    mix[-fn:] *= np.linspace(1.0, 0.0, fn, dtype=np.float32)[:, None]

    raw_wav = os.path.join(BASE, "s2_audio_raw.wav")
    master_wav = os.path.join(BASE, "s2_audio_master.wav")
    pcm = (np.clip(mix, -0.999, 0.999) * 32767.0).astype(np.int16)
    with wave.open(raw_wav, "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())

    # Tight broadcast compression + two-pass linear loudnorm (-14.0 LUFS, TP <= -1.4 dBTP)
    af_comp = "acompressor=threshold=-20dB:ratio=3.5:attack=6:release=90:makeup=2dB"
    r1 = subprocess.run(
        ["ffmpeg", "-y", "-hide_banner", "-i", raw_wav, "-af", f"{af_comp},loudnorm=I=-14.0:TP=-1.4:LRA=4.0:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    )
    st = json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r1.stderr, re.S).group(0))
    af2 = f"{af_comp},loudnorm=I=-14.0:TP=-1.4:LRA=4.0:linear=true:measured_I={st['input_i']}:measured_TP={st['input_tp']}:measured_LRA={st['input_lra']}:measured_thresh={st['input_thresh']}:offset={st['target_offset']}"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw_wav, "-af", af2, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", master_wav], check=True)
    return dur, tempo, raw_dur, master_wav


def main():
    nl_path = os.path.join(PROJ, "01_script", "narration_lines.json")
    data = json.load(open(nl_path, "r", encoding="utf-8"))
    lines = [seg["text"] for seg in data["segments"]]
    full_text = " ".join(lines)
    # Apply pronunciation fix ONLY for TTS call: tear here -> tare here
    tts_text = full_text.replace("tear here", "tare here")

    key = load_api_key()
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}/with-timestamps"
    payload = {
        "text": tts_text,
        "model_id": MODEL_ID,
        "voice_settings": {
            "stability": 0.44,
            "similarity_boost": 0.84,
            "style": 0.36,
            "use_speaker_boost": True,
            "speed": 1.12,
        },
    }
    print(f"Calling ElevenLabs with-timestamps (Liam, {len(full_text.split())} words)...")
    resp = requests.post(url, headers={"xi-api-key": key, "Content-Type": "application/json"}, json=payload, timeout=120)
    if resp.status_code != 200:
        raise RuntimeError(f"ElevenLabs HTTP {resp.status_code}: {resp.text[:400]}")
    res = resp.json()

    vo_mp3 = os.path.join(BASE, "s2_vo_raw.mp3")
    with open(vo_mp3, "wb") as fh:
        fh.write(base64.b64decode(res["audio_base64"]))

    words = align_to_words(res.get("alignment", {}))
    dur, tempo, raw_dur, master_wav = build_audio_master(vo_mp3, words)
    caps = build_captions(words)

    manifest = {
        "project_id": "PRJ-WRONG-TRAIN-S2-3D",
        "voice": {"name": "Liam", "id": VOICE_ID, "model": MODEL_ID},
        "raw_duration_s": round(raw_dur, 3),
        "tempo_adjust": round(tempo, 4),
        "final_duration_s": dur,
        "word_count": len(words),
        "words_per_sec": round(len(words) / dur, 2),
        "caption_count": len(caps),
        "pct_one_word": round(100.0 * sum(1 for c in caps if c["word_count"] == 1) / max(1, len(caps)), 1),
        "master_wav": master_wav,
        "words": words,
        "captions": caps,
    }
    out_json = os.path.join(BASE, "vo_manifest.json")
    with open(out_json, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2)
    print(f"DONE! dur={dur:.2f}s (raw={raw_dur:.2f}s, tempo={tempo:.3f}), {len(words)} words ({manifest['words_per_sec']} w/s), {len(caps)} caps ({manifest['pct_one_word']}% 1-word)")
    print(f"Saved -> {out_json} & {master_wav}")


if __name__ == "__main__":
    main()
