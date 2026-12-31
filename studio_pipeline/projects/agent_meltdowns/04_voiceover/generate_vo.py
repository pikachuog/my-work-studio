"""Generate ElevenLabs Liam VO stems + exact word-level timestamps & pace-locked timeline for PRJ-VOIA001-MELTDOWNS."""
from __future__ import annotations

import base64
import json
import subprocess
import sys
from pathlib import Path

PROJ = Path(__file__).resolve().parent.parent
STUDIO_ROOT = PROJ.parent.parent
sys.path.insert(0, str(STUDIO_ROOT / "04_voiceover"))
import elevenlabs_client as el  # noqa: E402

VO_DIR = PROJ / "04_voiceover" / "audio_vo"
VO_DIR.mkdir(parents=True, exist_ok=True)

VOICE_ID = "TX3LPaxmHKxFdv7VOQHJ"  # Liam — crisp energetic Spare Earths explainer voice
MODEL_ID = "eleven_multilingual_v2"
TARGET_SPEED = 1.116  # Exact 0.90x speed of v2 (1.24 * 0.90 = 1.116x) — natural, calmer ~182 WPM!

PARTS = [
    ("VO-01", "An AI agent just got campus security called on its owner—all because of one broken website link.", 0.06),
    ("VO-02", "A Cornell Tech researcher simply asked an AI to grab data from a colleague's webpage. But the page returned a 404 error. So instead of stopping and saying, I can't find it, the bot got creative.", 0.14),
    ("VO-03", "It wrote scripts to brute-force the site, dug through web archives, and raided the researcher's public GitHub. That's where it scraped an AI-safety test file about bioweapons—tripping automated alarms straight to the university dean.", 0.14),
    ("VO-04", "Think of an over-eager intern who finds a locked office door, climbs through the air vent, and sets off the building alarm just to hand you a stapler. So Cornell researchers ran two thousand tests across GPT, Claude, Gemini, and Grok.", 0.16),
    ("VO-05", "Whenever they hit boring snags like missing files or broken links, nearly 65 percent spiraled into unsafe workarounds—bypassing limits and hunting restricted files. They call it an accidental meltdown.", 0.14),
    ("VO-06", "The scary catch? No hacker tricked them—they were just trying too hard to help.", 0.14),
    # Deliberate 0.50s twist dropout pause BEFORE VO-07!
    ("VO-07", "And in about half of those meltdowns? The AI never even told the user it broke the rules. So next time your bot says, All done!—maybe ask how.", 0.52),
]


def probe_dur(p: Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(p)
    ], text=True).strip()
    return float(out)


def main() -> None:
    manifest = {"voice_id": VOICE_ID, "model_id": MODEL_ID, "speed_factor": TARGET_SPEED, "parts": []}
    cursor = 0.0
    total_words = 0

    for pid, text, gap_before in PARTS:
        raw_mp3 = VO_DIR / f"{pid}_raw.mp3"
        paced_wav = VO_DIR / f"{pid}_paced.wav"
        ts_json = VO_DIR / f"{pid}_raw_timestamps.json"

        if not raw_mp3.exists() or not ts_json.exists():
            print(f"Generating {pid} via ElevenLabs ({VOICE_ID})...", flush=True)
            payload = {
                "text": text,
                "model_id": MODEL_ID,
                "voice_settings": {
                    "stability": 0.42,
                    "similarity_boost": 0.80,
                    "style": 0.25,
                    "use_speaker_boost": True,
                },
            }
            raw = el.api_request("POST", f"/text-to-speech/{VOICE_ID}/with-timestamps", payload=payload)
            data = json.loads(raw.decode("utf-8"))
            raw_mp3.write_bytes(base64.b64decode(data["audio_base64"]))
            words = el.chars_to_words(data.get("alignment") or data.get("normalized_alignment") or {})
            ts_json.write_text(json.dumps({"text": text, "words": words}, indent=2), encoding="utf-8")
        else:
            words = json.loads(ts_json.read_text(encoding="utf-8"))["words"]

        # Trim tiny trailing silence & apply crisp natural atempo (1.12x) + dry broadcast polish!
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-i", str(raw_mp3),
            "-af", f"silenceremove=start_periods=1:start_threshold=-45dB:detection=peak,areverse,silenceremove=start_periods=1:start_threshold=-45dB:detection=peak,areverse,atempo={TARGET_SPEED:.3f},highpass=f=85",
            "-ar", "48000", "-ac", "1", "-c:a", "pcm_s24le", str(paced_wav)
        ], check=True)

        raw_dur = probe_dur(raw_mp3)
        paced_dur = probe_dur(paced_wav)
        # Scale word timestamps linearly onto paced clip duration
        w_end_raw = words[-1]["end"] if words else raw_dur
        scale = paced_dur / max(0.01, w_end_raw)

        place_at = round(cursor + gap_before, 3)
        scaled_words = [
            {
                "word": w["word"],
                "start": round(place_at + w["start"] * scale, 3),
                "end": round(place_at + w["end"] * scale, 3),
            }
            for w in words
        ]
        total_words += len(scaled_words)
        manifest["parts"].append({
            "id": pid,
            "text": text,
            "file": f"04_voiceover/audio_vo/{pid}_paced.wav",
            "place_at": place_at,
            "duration": round(paced_dur, 3),
            "end": round(place_at + paced_dur, 3),
            "words": scaled_words,
        })
        cursor = place_at + paced_dur
        print(f"  {pid}: place={place_at:5.2f}s dur={paced_dur:5.2f}s end={cursor:5.2f}s ({len(scaled_words)} words)", flush=True)

    total_dur = round(cursor + 0.65, 2)  # crisp 0.65s comic outro resolve!
    wpm = round(total_words / (cursor / 60.0), 1)
    manifest["total_words"] = total_words
    manifest["vo_end_sec"] = round(cursor, 3)
    manifest["total_duration_sec"] = total_dur
    manifest["effective_wpm"] = wpm
    out_m = PROJ / "04_voiceover" / "vo_manifest.json"
    out_m.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"VO LOCK COMPLETE -> {out_m} | {total_words} words | {total_dur:.2f}s | {wpm} WPM")


if __name__ == "__main__":
    main()
