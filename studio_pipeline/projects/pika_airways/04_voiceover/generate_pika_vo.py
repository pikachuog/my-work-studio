"""
Pika Airways ('Why Airplane Windows Are Oval Instead of Square') — ElevenLabs VO Generator
Uses studio-locked Brian (nPczCjzI2devNBz1zQrb), eleven_multilingual_v2, /with-timestamps
for millisecond word alignment against the baked on-screen captions!
Never prints or logs API keys.
"""

from __future__ import annotations

import base64
import json
import subprocess
import urllib.error
import urllib.request
from pathlib import Path
from typing import Dict, List

import numpy as np
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parent.parent
WORKSPACE = ROOT.parent.parent.parent
VO_DIR = ROOT / "04_voiceover" / "audio_vo"
VO_DIR.mkdir(parents=True, exist_ok=True)

VOICE_ID = "nPczCjzI2devNBz1zQrb"  # Brian - Deep, Resonant, Authoritative American male
MODEL_ID = "eleven_multilingual_v2"
SR = 48000

BEATS = [
    {
        "vo_id": "VO-B1",
        "window_start": 0.12,
        "window_end": 7.04,
        "tts_clean_text": "In nineteen fifty-four, two brand-new jetliners literally tore apart in mid-air... all because their windows had four sharp corners.",
        "tagged_text": "[tone: crisp_hook] In 1954, two brand-new jetliners literally tore apart in mid-air... [pause: 0.15s] all because their windows had *four sharp corners*.",
        "speed": 1.15,
    },
    {
        "vo_id": "VO-B2",
        "window_start": 7.34,
        "window_end": 16.09,
        "tts_clean_text": "When a plane climbs to thirty-six thousand feet, outside air gets way too thin to breathe. So the cabin pumps full of air... inflating like a giant soda can.",
        "tagged_text": "[tone: curious_build] When a plane climbs to 36,000 feet, outside air gets way too thin to breathe. So the cabin pumps full of air... inflating like a *giant soda can*.",
        "speed": 1.14,
    },
    {
        "vo_id": "VO-B3",
        "window_start": 16.31,
        "window_end": 28.67,
        "tts_clean_text": "Now all that outward pressure flows through the metal skin. On a smooth wall, it spreads out evenly. But hit a sharp ninety-degree corner... the force has nowhere to go. It piles up at the tip... more than double.",
        "tagged_text": "[tone: clear_explainer] Now all that outward pressure flows through the metal skin. On a smooth wall, it spreads out evenly. [tone: tension_shift] But hit a sharp 90-degree corner... the force has nowhere to go. It piles up at the tip... *more than double*.",
        "speed": 1.15,
    },
    {
        "vo_id": "VO-B4",
        "window_start": 28.89,
        "window_end": 41.63,
        "tts_clean_text": "It doesn't snap on flight one. Like bending a paperclip, every takeoff inflates, every landing deflates. After a thousand cycles, a tiny crack forms... and rips the roof open.",
        "tagged_text": "[tone: measured_ominous] It doesn't snap on flight one. Like bending a paperclip, every takeoff inflates, every landing deflates. After a thousand cycles, a tiny crack forms... [pause: 0.12s] and *rips the roof open*.",
        "speed": 1.14,
    },
    {
        "vo_id": "VO-B5",
        "window_start": 41.89,
        "window_end": 51.35,
        "tts_clean_text": "Rewind. Round off those corners into an oval, and the math changes. No sharp point to trap the force. Pressure glides smoothly around the curve.",
        "tagged_text": "[tone: snappy_reset] Rewind. [tone: relieved_crisp] Round off those corners into an oval, and the math changes. No sharp point to trap the force. Pressure glides smoothly around the curve.",
        "speed": 1.14,
    },
    {
        "vo_id": "VO-B6",
        "window_start": 51.57,
        "window_end": 60.06,
        "tts_clean_text": "Same reason airplane doors and cargo hatches have rounded corners. At thirty-six thousand feet, a ninety-degree angle isn't a design choice... it's a weak point.",
        "tagged_text": "[tone: confident_finale] Same reason airplane doors and cargo hatches have rounded corners. At 36,000 feet, a 90-degree angle isn't a design choice... it's a *weak point*.",
        "speed": 1.13,
    },
]


def load_key() -> str:
    for ln in (WORKSPACE / ".env").read_text(encoding="utf-8").splitlines():
        if ln.strip().startswith("ELEVENLABS_API_KEY="):
            return ln.split("=", 1)[1].strip().strip('"').strip("'")
    raise RuntimeError("ELEVENLABS_API_KEY missing in root .env")


def alignment_to_words(alignment: dict) -> List[dict]:
    chars = alignment.get("characters", [])
    starts = alignment.get("character_start_times_seconds", [])
    ends = alignment.get("character_end_times_seconds", [])
    words = []
    cur = ""
    ws = None
    we = None
    for ch, s, e in zip(chars, starts, ends):
        if ch.isspace():
            if cur:
                words.append({"word": cur, "start": round(ws, 3), "end": round(we, 3)})
                cur = ""
                ws = None
        else:
            if ws is None:
                ws = s
            cur += ch
            we = e
    if cur:
        words.append({"word": cur, "start": round(ws, 3), "end": round(we, 3)})
    return words


def synthesize_beat(api_key: str, beat: dict) -> dict:
    vid = beat["vo_id"]
    raw_mp3 = VO_DIR / f"{vid}_raw.mp3"
    dry_wav = VO_DIR / f"{vid}.wav"
    align_json = VO_DIR / f"{vid}_align.json"

    if not dry_wav.exists() or not align_json.exists():
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}/with-timestamps?output_format=mp3_44100_128"
        payload = {
            "text": beat["tts_clean_text"],
            "model_id": MODEL_ID,
            "voice_settings": {
                "stability": 0.50,
                "similarity_boost": 0.82,
                "style": 0.20,
                "use_speaker_boost": True,
                "speed": beat["speed"],
            },
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"xi-api-key": api_key, "Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                body = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            err = e.read().decode("utf-8", errors="ignore")[:300]
            raise RuntimeError(f"{vid} HTTP {e.code}: {err}")
        audio_bytes = base64.b64decode(body["audio_base64"])
        raw_mp3.write_bytes(audio_bytes)
        align = body.get("alignment", {})
        align_json.write_text(json.dumps(align, indent=2), encoding="utf-8")

        # Convert to dry 48 kHz 24-bit mono WAV w/ crisp documentary chain (HPF 80Hz + subtle 3.5kHz presence + trim)
        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(raw_mp3),
            "-af", "highpass=f=80,equalizer=f=3500:t=q:w=1.2:g=1.8,acompressor=threshold=-20dB:ratio=3:attack=8:release=110",
            "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s24le",
            str(dry_wav),
        ]
        subprocess.run(cmd, check=True)
        raw_mp3.unlink(missing_ok=True)
    else:
        align = json.loads(align_json.read_text(encoding="utf-8"))

    # Measure exact duration
    p = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(dry_wav)],
        capture_output=True, text=True, check=True,
    )
    dur = float(p.stdout.strip())
    win_dur = beat["window_end"] - beat["window_start"]
    words = alignment_to_words(align)
    wpm = len(words) / max(dur / 60.0, 1e-4)
    print(f"  [{vid}] dur={dur:.2f}s / window={win_dur:.2f}s ({beat['window_start']:.2f}-{beat['window_end']:.2f}s) | {len(words)} words | {wpm:.0f} WPM | delta={dur - win_dur:+.2f}s")
    return {
        "vo_id": vid,
        "window_start": beat["window_start"],
        "window_end": beat["window_end"],
        "target_duration_sec": round(win_dur, 3),
        "actual_duration_sec": round(dur, 3),
        "duration_delta_sec": round(dur - win_dur, 3),
        "estimated_wpm": round(wpm, 1),
        "tagged_text": beat["tagged_text"],
        "tts_clean_text": beat["tts_clean_text"],
        "file_path": f"04_voiceover/audio_vo/{vid}.wav",
        "words": words,
        "status": "ok" if dur <= win_dur + 0.30 else "slightly_long",
    }


def main() -> None:
    key = load_key()
    print(f"Generating 6 ElevenLabs VO beats with Brian ({VOICE_ID}, {MODEL_ID})...")
    entries = [synthesize_beat(key, b) for b in BEATS]
    manifest = {
        "schema_version": "2.0.0",
        "project_id": "PRJ-PIKA-AIRWAYS",
        "voice_id": VOICE_ID,
        "voice_name": "Brian - Deep, Resonant and Comforting",
        "model_id": MODEL_ID,
        "sample_rate_hz": SR,
        "bit_depth": 24,
        "channels": 1,
        "entries": entries,
    }
    mp = ROOT / "04_voiceover" / "vo_manifest.json"
    mp.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Saved manifest: {mp}")


if __name__ == "__main__":
    main()
