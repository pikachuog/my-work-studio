"""
12_generate_voiceover.py — Generates all 12 frame-locked ElevenLabs 'Liam' voiceover segments
with native speed=1.08, automatic retry on transient network drops, word-level timestamps,
broadcast 48kHz/24-bit mono mastering, and strict visual-window & zero-overlap auditing.
"""

import base64
import json
import pathlib
import subprocess
import sys
import time
import numpy as np

PROJECT_ROOT = pathlib.Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = PROJECT_ROOT.parent
sys.path.insert(0, str(WORKSPACE_ROOT / "studio_pipeline" / "04_voiceover"))
import elevenlabs_client as el

AUDIO_DIR = PROJECT_ROOT / "audio_work"
VO_RAW_DIR = AUDIO_DIR / "vo_raw"
VO_CLEAN_DIR = AUDIO_DIR / "vo_master"
VO_RAW_DIR.mkdir(parents=True, exist_ok=True)
VO_CLEAN_DIR.mkdir(parents=True, exist_ok=True)

VOICE_ID = "TX3LPaxmHKxFdv7VOQHJ"  # Liam — Energetic, crisp social-media explainer
MODEL_ID = "eleven_multilingual_v2"
SR = 48000

# 134 ultra-punchy words strictly locked to the 40-second 1-fps visual audit
SEGMENTS = [
    {
        "vo_id": "VO-01",
        "start_sec": 0.12,
        "max_end_sec": 4.55,
        "visual": "00s-04.6s: Closed luxury box -> hinged lid opens smoothly revealing watch",
        "tagged_text": "[tone: upbeat_curious] This watch costs *more than a car* — with no battery, no chip, no charger.",
        "tts_clean_text": "This watch costs more than a car, with no battery, no chip, no charger.",
    },
    {
        "vo_id": "VO-02",
        "start_sec": 4.70,
        "max_end_sec": 9.25,
        "visual": "04.6s-09.3s: Camera glides into octagonal bezel, ticking hands & openworked dial",
        "tagged_text": "[tone: brisk_curious] So how does it run for decades? Look past the crystal — and you'll find a tiny engine.",
        "tts_clean_text": "So how does it run for decades? Look past the crystal, and you'll find a tiny engine.",
    },
    # DELIBERATE TWIST PAUSE: 09.30s - 09.95s (0.65s dramatic crystal hold + music dropout!)
    {
        "vo_id": "VO-03",
        "start_sec": 9.95,
        "max_end_sec": 13.55,
        "visual": "10s-13s: Macro dive inside midnight-blue skeleton bridges, gears & pink rubies",
        "tagged_text": "[tone: crisp_reveal] Inside, *zero* electricity. Just two hundred metal parts.",
        "tts_clean_text": "Inside, zero electricity. Just two hundred metal parts.",
    },
    {
        "vo_id": "VO-04",
        "start_sec": 13.65,
        "max_end_sec": 15.10,
        "visual": "13s-15s: Watch lifts & explodes into diagonal-vertical arc above box",
        "tagged_text": "[tone: punchy] Watch them separate.",
        "tts_clean_text": "Watch them separate.",
    },
    {
        "vo_id": "VO-05",
        "start_sec": 15.35,
        "max_end_sec": 19.25,
        "visual": "15.5s-19.5s: Sculpted champagne-gold half-moon automatic rotor swinging",
        "tagged_text": "[tone: explanatory_bright] Your wrist moves, and gravity swings this gold weight — a *rotor*.",
        "tts_clean_text": "Your wrist moves, and gravity swings this gold weight, a rotor.",
    },
    {
        "vo_id": "VO-06",
        "start_sec": 19.45,
        "max_end_sec": 22.75,
        "visual": "19.5s-22.9s: Toothed gold mainspring barrel & silver spiral coil winding",
        "tagged_text": "[tone: playful_analogy] That winds a coiled steel spring inside — like a wind-up toy car.",
        "tts_clean_text": "That winds a coiled steel spring inside, like a wind-up toy car.",
    },
    {
        "vo_id": "VO-07",
        "start_sec": 22.90,
        "max_end_sec": 26.05,
        "visual": "23s-26.4s: 6 interlocking gold & silver toothed gears meshing",
        "tagged_text": "[tone: causal_but_so] Left alone, it'd spin like a blender — *so* these gears",
        "tts_clean_text": "Left alone, it'd spin like a blender, so these gears",
    },
    {
        "vo_id": "VO-08",
        "start_sec": 26.00,
        "max_end_sec": 28.35,
        "visual": "26.5s-28.6s: Silver club-tooth escape wheel & rocking anchor pallet fork",
        "tagged_text": "[tone: decisive] feed that force into a locking *escapement*.",
        "tts_clean_text": "feed that force into a locking escapement.",
    },
    {
        "vo_id": "VO-09",
        "start_sec": 28.45,
        "max_end_sec": 32.00,
        "visual": "28.8s-32.1s: Macro on gold 4-spoke balance wheel vibrating 4 times/sec",
        "tagged_text": "[tone: awe] This balance wheel rocks *four times a second*, slicing energy into time.",
        "tts_clean_text": "This balance wheel rocks four times a second, slicing energy into time.",
    },
    {
        "vo_id": "VO-10",
        "start_sec": 32.08,
        "max_end_sec": 35.18,
        "visual": "32.2s-34.8s: Full exploded hero pull-back above box (honest 3-day catch)",
        "tagged_text": "[tone: wry_honest] The catch? Three days on your desk — and its heart stops.",
        "tts_clean_text": "The catch? Three days on your desk, and its heart stops.",
    },
    {
        "vo_id": "VO-11",
        "start_sec": 35.30,
        "max_end_sec": 37.45,
        "visual": "35s-37.3s: Watch snaps cleanly back together onto navy velvet cushion",
        "tagged_text": "[tone: energetic_lift] One flick of your wrist brings it right back.",
        "tts_clean_text": "One flick of your wrist brings it right back.",
    },
    {
        "vo_id": "VO-12",
        "start_sec": 37.46,
        "max_end_sec": 39.75,
        "visual": "37.5s-40.0s: Final luxury 3/4 orbit around reassembled watch in open box",
        "tagged_text": "[tone: wry_question] A computer on your wrist — or a machine running on *you*?",
        "tts_clean_text": "A computer on your wrist, or a machine running on you?",
    },
]


def tts_with_retry(text: str, out_mp3: pathlib.Path, timings_out: pathlib.Path, prev_text: str = "", next_text: str = ""):
    payload = {
        "text": text,
        "model_id": MODEL_ID,
        "voice_settings": {
            "stability": 0.44,
            "similarity_boost": 0.80,
            "style": 0.32,
            "speed": 1.08,
            "use_speaker_boost": True,
        },
    }
    if prev_text:
        payload["previous_text"] = prev_text
    if next_text:
        payload["next_text"] = next_text

    last_err = None
    for attempt in range(1, 5):
        try:
            raw = el.api_request("POST", f"/text-to-speech/{VOICE_ID}/with-timestamps", payload=payload)
            data = json.loads(raw.decode("utf-8"))
            out_mp3.write_bytes(base64.b64decode(data["audio_base64"]))
            words = el.chars_to_words(data.get("alignment") or {})
            timings_out.write_text(json.dumps(words, indent=2), encoding="utf-8")
            print(f"  [TTS OK] {out_mp3.name} ({out_mp3.stat().st_size} B, {len(words)} words)")
            return
        except Exception as exc:
            last_err = exc
            wait_s = attempt * 2.5
            print(f"  [RETRY {attempt}/4] {out_mp3.name} failed ({exc}); waiting {wait_s:.1f}s...")
            time.sleep(wait_s)
    raise RuntimeError(f"Failed TTS for {out_mp3.name}: {last_err}")


def load_mono_f32(path: pathlib.Path) -> np.ndarray:
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(path),
        "-f", "f32le", "-ar", str(SR), "-ac", "1", "pipe:1",
    ])
    return np.frombuffer(raw, dtype=np.float32).copy()


def trim_silence_bounds(arr: np.ndarray, thresh_db: float = -42.0, pad_ms: float = 40.0):
    thresh = 10.0 ** (thresh_db / 20.0)
    idx = np.where(np.abs(arr) > thresh)[0]
    if len(idx) == 0:
        return 0, len(arr), 0.0
    pad = int(round((pad_ms / 1000.0) * SR))
    s0 = max(0, int(idx[0]) - pad)
    s1 = min(len(arr), int(idx[-1]) + pad)
    return s0, s1, s0 / SR


def process_vo_wav(src_mp3: pathlib.Path, dst_wav: pathlib.Path, atempo: float = 1.0):
    af_parts = []
    if abs(atempo - 1.0) > 0.005:
        af_parts.append(f"atempo={atempo:.4f}")
    af_parts.extend([
        "highpass=f=85",
        "equalizer=f=3500:t=q:w=1.1:g=2.0",
        "equalizer=f=240:t=q:w=1.2:g=-1.5",
        "acompressor=threshold=-18dB:ratio=3.5:attack=8:release=110:makeup=3.0",
        "alimiter=limit=-1.2dB:attack=2:release=40",
    ])
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(src_mp3),
        "-af", ",".join(af_parts),
        "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s24le",
        str(dst_wav),
    ], check=True)


def write_mono_wav24(path: pathlib.Path, arr: np.ndarray):
    arr = arr.astype(np.float32).copy()
    f_len = min(int(0.008 * SR), len(arr) // 4)
    if f_len > 1:
        arr[:f_len] *= np.linspace(0.0, 1.0, f_len, dtype=np.float32)
        arr[-f_len:] *= np.linspace(1.0, 0.0, f_len, dtype=np.float32)
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "pipe:0",
        "-c:a", "pcm_s24le", str(path),
    ], input=arr.tobytes(), check=True)


def main():
    manifest_entries = []
    all_words = []
    total_words = 0

    for idx, seg in enumerate(SEGMENTS):
        vid = seg["vo_id"]
        raw_mp3 = VO_RAW_DIR / f"{vid}.mp3"
        raw_timings = VO_RAW_DIR / f"{vid}_words.json"

        prev_t = SEGMENTS[idx - 1]["tts_clean_text"] if idx > 0 else ""
        next_t = SEGMENTS[idx + 1]["tts_clean_text"] if idx < len(SEGMENTS) - 1 else ""

        if not raw_mp3.exists():
            tts_with_retry(seg["tts_clean_text"], raw_mp3, raw_timings, prev_text=prev_t, next_text=next_t)
            time.sleep(0.4)
        else:
            print(f"  [CACHE] {raw_mp3.name}")

        tmp_wav = VO_CLEAN_DIR / f"{vid}_tmp.wav"
        process_vo_wav(raw_mp3, tmp_wav, atempo=1.0)
        arr_raw = load_mono_f32(tmp_wav)
        s0, s1, trim_head_s = trim_silence_bounds(arr_raw)
        trimmed_dur = (s1 - s0) / SR

        target_window = seg["max_end_sec"] - seg["start_sec"]
        atempo = 1.0
        if trimmed_dur > target_window:
            atempo = min(1.12, (trimmed_dur / target_window) * 1.015)
            process_vo_wav(raw_mp3, tmp_wav, atempo=atempo)
            arr_raw = load_mono_f32(tmp_wav)
            s0, s1, trim_head_s = trim_silence_bounds(arr_raw)
            trimmed_dur = (s1 - s0) / SR

        final_wav = VO_CLEAN_DIR / f"{vid}.wav"
        write_mono_wav24(final_wav, arr_raw[s0:s1])
        tmp_wav.unlink(missing_ok=True)

        # Normalize RMS consistently to -16 dBFS across all 12 segments
        arr_check = load_mono_f32(final_wav)
        rms = float(np.sqrt(np.mean(arr_check ** 2) + 1e-12))
        gain = min(2.2, (10.0 ** (-16.0 / 20.0)) / rms)
        arr_norm = np.clip(arr_check * gain, -0.89, 0.89)
        write_mono_wav24(final_wav, arr_norm)

        if raw_timings.exists():
            for w in json.loads(raw_timings.read_text(encoding="utf-8")):
                ws = max(0.0, (w["start"] / atempo) - trim_head_s)
                we = max(ws + 0.04, (w["end"] / atempo) - trim_head_s)
                all_words.append({
                    "vo_id": vid,
                    "word": w["word"],
                    "start": round(seg["start_sec"] + ws, 3),
                    "end": round(seg["start_sec"] + we, 3),
                })
        total_words += len(seg["tts_clean_text"].split())

        actual_end = round(seg["start_sec"] + trimmed_dur, 3)
        overflow = round(actual_end - seg["max_end_sec"], 3)
        manifest_entries.append({
            "vo_id": vid,
            "start_sec": seg["start_sec"],
            "end_sec": actual_end,
            "max_end_sec": seg["max_end_sec"],
            "duration_sec": round(trimmed_dur, 3),
            "atempo": round(atempo, 4),
            "overflow_sec": overflow,
            "visual": seg["visual"],
            "tagged_text": seg["tagged_text"],
            "tts_clean_text": seg["tts_clean_text"],
            "wav_path": str(final_wav),
        })
        flag = "OK" if overflow <= 0.05 else f"OVER (+{overflow}s)"
        print(f"  [{vid}] {seg['start_sec']:5.2f}s -> {actual_end:5.2f}s (max {seg['max_end_sec']:5.2f}s) | dur={trimmed_dur:.2f}s | atempo={atempo:.3f} | {flag}")

    overlaps = []
    for i in range(len(manifest_entries) - 1):
        cur, nxt = manifest_entries[i], manifest_entries[i + 1]
        if cur["end_sec"] > nxt["start_sec"]:
            overlaps.append({"prev": cur["vo_id"], "next": nxt["vo_id"], "overlap_sec": round(cur["end_sec"] - nxt["start_sec"], 3)})

    manifest = {
        "voice_name": "Liam",
        "voice_id": VOICE_ID,
        "model_id": MODEL_ID,
        "total_words": total_words,
        "pause_windows_sec": [
            {"name": "DRAMATIC_CRYSTAL_HOLD", "start": 9.30, "end": 9.95},
            {"name": "HEART_STOPS_BEAT", "start": 34.50, "end": 35.15},
        ],
        "overlaps": overlaps,
        "segments": manifest_entries,
    }
    (AUDIO_DIR / "vo_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    (AUDIO_DIR / "word_timestamps.json").write_text(json.dumps(all_words, indent=2), encoding="utf-8")
    print(f"\n[VO AUDIT] Total words={total_words} | Overlaps={len(overlaps)}")
    if overlaps:
        print("OVERLAPS:", overlaps)


if __name__ == "__main__":
    main()
