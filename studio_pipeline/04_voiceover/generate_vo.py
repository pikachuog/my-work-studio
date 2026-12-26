import argparse
import asyncio
import base64
import json
import os
import subprocess
from pathlib import Path
import numpy as np

from elevenlabs_client import (
    api_request,
    chars_to_words,
    load_env_file,
)

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = Path(__file__).resolve().parent / "audio_vo"
OUT_DIR.mkdir(parents=True, exist_ok=True)

SR = 48000
DEFAULT_EL_VOICE_ID = "nPczCjzI2devNBz1zQrb"  # Brian - Deep, Resonant and Comforting (American male)
DEFAULT_EL_MODEL = "eleven_multilingual_v2"
EDGE_FALLBACK_VOICE = "en-US-ChristopherNeural"

# Clause-level expressive narration plan:
# Each entry = (vo_id, scene_id, [(text, edge_rate, edge_pitch, pause_after_sec, el_style), ...])
SCRIPT_CLAUSES = [
    ("VO-01-01", "SC-01", [
        ("Seven A.M.", "-8%", "-5Hz", 0.42, 0.25),
        ("You haven't touched your phone,", "-2%", "-1Hz", 0.24, 0.22),
        ("yet it just finished saving a fourteen-minute video.", "-6%", "-6Hz", 0.14, 0.30),
    ]),
    ("VO-01-02", "SC-01", [
        ("File name:", "-5%", "-3Hz", 0.26, 0.20),
        ("Last Night.", "-10%", "-8Hz", 0.56, 0.32),
        ("It's a replay of your dream.", "-9%", "-9Hz", 0.16, 0.28),
    ]),
    ("VO-02-01", "SC-02", [
        ("Sounds impossible.", "-8%", "-4Hz", 0.44, 0.28),
        ("Except neuroscientists have already pulled rough visual categories straight out of sleeping brains using fMRI.", "-2%", "-2Hz", 0.14, 0.18),
    ]),
    ("VO-02-02", "SC-02", [
        ("And later AI models decoded awake brain scans into blurry, recognizable scenes,", "-3%", "-2Hz", 0.28, 0.18),
        ("proof that images live inside those signals.", "-7%", "-6Hz", 0.16, 0.25),
    ]),
    ("VO-03-01", "SC-03", [
        ("So tap play,", "-4%", "+0Hz", 0.24, 0.24),
        ("and you wouldn't watch a movie.", "-6%", "-5Hz", 0.36, 0.26),
        ("You'd watch your own mind stitched together from static.", "-8%", "-7Hz", 0.16, 0.30),
    ]),
    ("VO-03-02", "SC-03", [
        ("Hallways that bend mid-step.", "-6%", "-3Hz", 0.36, 0.28),
        ("Strangers wearing your friend's face.", "-6%", "-4Hz", 0.38, 0.30),
        ("Missing frames quietly invented by an AI decoder.", "-9%", "-8Hz", 0.16, 0.32),
    ]),
    ("VO-04-01", "SC-04", [
        ("Here's the unsettling part.", "-10%", "-6Hz", 0.54, 0.32),
        ("Real dreams evaporate within minutes after you wake up.", "-5%", "-5Hz", 0.16, 0.22),
    ]),
    ("VO-04-02", "SC-04", [
        ("And every time you remember something, your brain rewrites the file.", "-4%", "-3Hz", 0.42, 0.22),
        ("Watch a smooth AI replay once,", "-3%", "-1Hz", 0.26, 0.26),
        ("and the guess starts replacing the real memory.", "-9%", "-8Hz", 0.16, 0.32),
    ]),
    ("VO-05-01", "SC-05", [
        ("Now imagine scrolling back a month,", "-8%", "-6Hz", 0.46, 0.28),
        ("and hitting play on a moment you swear never happened.", "-10%", "-9Hz", 0.18, 0.34),
    ]),
    ("VO-05-02", "SC-05", [
        ("How long before you stop trusting", "-9%", "-7Hz", 0.26, 0.30),
        ("which memories were actually yours?", "-12%", "-10Hz", 0.22, 0.35),
    ]),
]

def clean_display(text: str) -> str:
    return text.replace("f M R I", "fMRI").replace("A I", "AI").replace("Seven A.M.", "7:00 AM")

def edge_tts_text(text: str) -> str:
    return text.replace("fMRI", "f M R I").replace("AI", "A I")

def probe_duration(path: Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path)
    ], text=True).strip()
    return float(out)

def load_pcm_f32(path: Path) -> np.ndarray:
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(path),
        "-f", "f32le", "-ar", str(SR), "-ac", "1", "pipe:1"
    ])
    return np.frombuffer(raw, dtype=np.float32).copy()

def synth_clause_elevenlabs(text: str, voice_id: str, model_id: str, style: float, out_mp3: Path):
    payload = {
        "text": text,
        "model_id": model_id,
        "voice_settings": {
            "stability": 0.46,
            "similarity_boost": 0.82,
            "style": style,
            "use_speaker_boost": True,
        },
    }
    raw = api_request("POST", f"/text-to-speech/{voice_id}/with-timestamps", payload=payload)
    data = json.loads(raw.decode("utf-8"))
    out_mp3.write_bytes(base64.b64decode(data["audio_base64"]))
    words = chars_to_words(data.get("alignment") or {})
    return [
        {"text": w["word"], "offset_sec": w["start"], "duration_sec": max(0.08, w["end"] - w["start"])}
        for w in words
    ]

async def synth_clause_edge(text: str, rate: str, pitch: str, out_mp3: Path):
    import edge_tts
    words = []
    spoken = edge_tts_text(text)
    for attempt in range(1, 5):
        try:
            words = []
            comm = edge_tts.Communicate(spoken, voice=EDGE_FALLBACK_VOICE, rate=rate, pitch=pitch, boundary="WordBoundary")
            with open(out_mp3, "wb") as f:
                async for chunk in comm.stream():
                    if chunk["type"] == "audio":
                        f.write(chunk["data"])
                    elif chunk["type"] == "WordBoundary":
                        words.append({
                            "text": chunk["text"],
                            "offset_sec": chunk["offset"] / 10_000_000.0,
                            "duration_sec": chunk["duration"] / 10_000_000.0,
                        })
            return words
        except Exception as exc:
            print(f"  Edge retry {attempt}/4: {exc}")
            if attempt == 4:
                raise
            await asyncio.sleep(1.8 * attempt)
    return words

async def main():
    load_env_file()
    ap = argparse.ArgumentParser(description="Studio VO Generator (ElevenLabs PRIMARY, edge-tts fallback)")
    ap.add_argument("--provider", choices=["auto", "elevenlabs", "edge"], default="auto")
    ap.add_argument("--voice-id", default=os.environ.get("ELEVENLABS_VOICE_ID") or DEFAULT_EL_VOICE_ID)
    ap.add_argument("--model-id", default=os.environ.get("ELEVENLABS_MODEL_ID") or DEFAULT_EL_MODEL)
    ap.add_argument("--force", action="store_true", help="Re-generate even if existing WAVs exist")
    args = ap.parse_args()

    has_el_key = bool(os.environ.get("ELEVENLABS_API_KEY") or os.environ.get("ELEVEN_API_KEY"))
    use_provider = args.provider
    if use_provider == "auto":
        use_provider = "elevenlabs" if has_el_key else "edge"
    if use_provider == "elevenlabs" and not has_el_key:
        raise RuntimeError("ElevenLabs selected, but ELEVENLABS_API_KEY is not set.")

    print(f"PRIMARY VO PROVIDER: {use_provider.upper()}" + (f" (voice={args.voice_id}, model={args.model_id})" if use_provider == "elevenlabs" else f" (voice={EDGE_FALLBACK_VOICE})"))

    meta = []
    all_word_timings = {}
    tmp_dir = OUT_DIR / "_clauses_tmp"
    tmp_dir.mkdir(exist_ok=True)

    for vo_id, scene_id, clauses in SCRIPT_CLAUSES:
        parts = []
        vo_words = []
        cursor_sec = 0.08
        parts.append(np.zeros(int(0.08 * SR), dtype=np.float32))
        provider_used = use_provider

        for c_idx, (text, rate, pitch, pause_s, el_style) in enumerate(clauses):
            mp3_p = tmp_dir / f"{vo_id}_{c_idx}.mp3"
            if use_provider == "elevenlabs":
                try:
                    words = synth_clause_elevenlabs(text, args.voice_id, args.model_id, el_style, mp3_p)
                except Exception as exc:
                    if args.provider == "auto":
                        print(f"  ElevenLabs fallback to edge-tts on {vo_id}_{c_idx}: {exc}")
                        provider_used = "edge_fallback"
                        words = await synth_clause_edge(text, rate, pitch, mp3_p)
                    else:
                        raise
            else:
                words = await synth_clause_edge(text, rate, pitch, mp3_p)

            raw_pcm = load_pcm_f32(mp3_p)
            nz = np.where(np.abs(raw_pcm) > 0.008)[0]
            lead_trim_sec = 0.0
            if nz.size > 0:
                s0 = max(0, int(nz[0]) - int(0.025 * SR))
                s1 = min(len(raw_pcm), int(nz[-1]) + int(0.045 * SR))
                lead_trim_sec = s0 / SR
                raw_pcm = raw_pcm[s0:s1]

            fi = min(int(0.012 * SR), len(raw_pcm) // 4)
            fo = min(int(0.024 * SR), len(raw_pcm) // 4)
            if fi > 0:
                raw_pcm[:fi] *= np.linspace(0, 1, fi, dtype=np.float32)
            if fo > 0:
                raw_pcm[-fo:] *= np.linspace(1, 0, fo, dtype=np.float32)

            for w in words:
                w_start = max(0.0, w["offset_sec"] - lead_trim_sec) + cursor_sec
                vo_words.append({
                    "word": clean_display(w["text"]),
                    "start": round(w_start, 3),
                    "end": round(w_start + max(0.08, w["duration_sec"]), 3),
                })

            parts.append(raw_pcm)
            cursor_sec += len(raw_pcm) / SR
            pause_n = int(pause_s * SR)
            parts.append(np.zeros(pause_n, dtype=np.float32))
            cursor_sec += pause_n / SR
            mp3_p.unlink(missing_ok=True)

        full_pcm = np.concatenate(parts)
        wav_path = OUT_DIR / f"{vo_id}.wav"

        af = (
            "highpass=f=75,"
            "equalizer=f=135:t=q:w=1.2:g=1.4,"
            "equalizer=f=380:t=q:w=1.8:g=-1.2,"
            "equalizer=f=3100:t=q:w=1.4:g=1.4,"
            "equalizer=f=6800:t=q:w=1.8:g=-1.4,"
            "acompressor=threshold=-20dB:ratio=2.2:attack=18:release=160:makeup=1.2,"
            "loudnorm=I=-15:TP=-1.5:LRA=8"
        )
        subprocess.run([
            "ffmpeg", "-y", "-v", "error",
            "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "pipe:0",
            "-af", af,
            "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s24le", str(wav_path)
        ], input=full_pcm.tobytes(), check=True)

        dur = round(probe_duration(wav_path), 3)
        disp_text = clean_display(" ".join(c[0] for c in clauses))
        meta.append({
            "vo_id": vo_id,
            "scene_id": scene_id,
            "provider": provider_used,
            "voice_id": args.voice_id if provider_used == "elevenlabs" else EDGE_FALLBACK_VOICE,
            "duration_sec": dur,
            "text": disp_text,
            "wav": str(wav_path),
        })
        all_word_timings[vo_id] = vo_words
        print(f"{vo_id} ({scene_id}) [{provider_used}]: {dur:.3f}s | {len(vo_words)} words")

    try:
        tmp_dir.rmdir()
    except OSError:
        pass

    (OUT_DIR / "_durations.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    (OUT_DIR / "_word_timings.json").write_text(json.dumps(all_word_timings, indent=2), encoding="utf-8")
    print(f"TOTAL RAW VO DURATION: {sum(m['duration_sec'] for m in meta):.3f}s")

if __name__ == "__main__":
    asyncio.run(main())
