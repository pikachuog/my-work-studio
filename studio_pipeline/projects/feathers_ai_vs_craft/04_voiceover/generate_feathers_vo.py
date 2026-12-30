"""Generate ElevenLabs voiceover (Brian - low, calm, deliberate) for Feathers: AI vs. Human Craft.

Generates each scene segment with real character/word timestamps, places deliberate
scripted pauses, builds a locked 36.00s master VO WAV (48 kHz stereo), and writes
vo_manifest.json with exact word timings and 3-5 word caption chunks.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

PROJ = Path(__file__).resolve().parent.parent
STUDIO_VO = PROJ.parent.parent / "04_voiceover"
sys.path.insert(0, str(STUDIO_VO))
import elevenlabs_client as el  # noqa: E402

OUT_DIR = PROJ / "04_voiceover"
AUDIO_DIR = OUT_DIR / "audio_vo"
AUDIO_DIR.mkdir(parents=True, exist_ok=True)

VOICE_ID = "nPczCjzI2devNBz1zQrb"  # Brian - Deep, Resonant and Comforting
MODEL_ID = "eleven_multilingual_v2"

# Exact scripted lines split at the deliberate dramatic pauses so timing lands cleanly inside each scene!
CLIPS = [
    {
        "id": "VO-01A", "scene": "SC-01", "target_start": 0.25, "max_end": 2.05,
        "text": "Every shortcut you take",
        "stability": 0.62, "similarity": 0.78, "style": 0.12,
        "captions": ["Every shortcut you take"]
    },
    {
        "id": "VO-01B", "scene": "SC-01", "target_start": 2.35, "max_end": 4.85,
        "text": "quietly steals strength you'll need later.",
        "stability": 0.65, "similarity": 0.78, "style": 0.15,
        "captions": ["quietly steals strength", "you'll need later."]
    },
    {
        "id": "VO-02", "scene": "SC-02", "target_start": 5.30, "max_end": 10.65,
        "text": "The hard message. The thoughtful gift. The thing you had to figure out.",
        "stability": 0.58, "similarity": 0.78, "style": 0.14,
        "captions": ["The hard message.", "The thoughtful gift.", "The thing you had", "to figure out."]
    },
    {
        "id": "VO-03A", "scene": "SC-03", "target_start": 11.45, "max_end": 14.05,
        "text": "Then life hands you a gap",
        "stability": 0.65, "similarity": 0.78, "style": 0.12,
        "captions": ["Then life hands", "you a gap"]
    },
    {
        "id": "VO-03B", "scene": "SC-03", "target_start": 14.55, "max_end": 17.55,
        "text": "that nothing light can cross.",
        "stability": 0.68, "similarity": 0.78, "style": 0.12,
        "captions": ["that nothing light", "can cross."]
    },
    {
        "id": "VO-04A", "scene": "SC-04", "target_start": 18.60, "max_end": 21.35,
        "text": "And the hands that could've built it",
        "stability": 0.65, "similarity": 0.78, "style": 0.15,
        "captions": ["And the hands that", "could've built it"]
    },
    {
        "id": "VO-04B", "scene": "SC-04", "target_start": 22.35, "max_end": 24.45,
        "text": "forgot how.",
        "stability": 0.72, "similarity": 0.80, "style": 0.18,
        "gain_db": -3.5,  # softer, almost a whisper
        "captions": ["forgot how."]
    },
    {
        "id": "VO-05A", "scene": "SC-05", "target_start": 25.55, "max_end": 27.15,
        "text": "Use the machine.",
        "stability": 0.62, "similarity": 0.78, "style": 0.22,
        "captions": ["Use the machine."]
    },
    {
        "id": "VO-05B", "scene": "SC-05", "target_start": 27.60, "max_end": 30.65,
        "text": "Just don't let it carry everything.",
        "stability": 0.60, "similarity": 0.78, "style": 0.25,
        "captions": ["Just don't let it", "carry everything."]
    },
    {
        "id": "VO-06", "scene": "SC-06", "target_start": 31.55, "max_end": 35.45,
        "text": "So before you skip the next one, remember...",
        "stability": 0.66, "similarity": 0.78, "style": 0.16,
        "captions": ["So before you skip", "the next one, remember..."]
    },
]


def probe_duration(path: Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path)
    ], text=True).strip()
    return float(out)


def main():
    TOTAL_DUR = 36.0
    all_words = []
    all_captions = []
    manifest_clips = []
    filter_parts = []
    inputs = ["-f", "lavfi", "-t", f"{TOTAL_DUR:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]

    for idx, c in enumerate(CLIPS):
        mp3_path = AUDIO_DIR / f"{c['id']}.mp3"
        wav_path = AUDIO_DIR / f"{c['id']}.wav"
        align_path = AUDIO_DIR / f"{c['id']}_align.json"

        if not (mp3_path.exists() and align_path.exists()):
            print(f"Generating {c['id']} ({c['scene']}): {c['text']}")
            payload = {
                "text": c["text"],
                "model_id": MODEL_ID,
                "voice_settings": {
                    "stability": c["stability"],
                    "similarity_boost": c["similarity"],
                    "style": c["style"],
                    "use_speaker_boost": True,
                },
            }
            raw = el.api_request(
                "POST",
                f"/text-to-speech/{VOICE_ID}/with-timestamps?output_format=mp3_44100_128",
                payload=payload,
                accept="application/json",
            )
            data = json.loads(raw.decode("utf-8"))
            import base64
            mp3_bytes = base64.b64decode(data["audio_base64"])
            mp3_path.write_bytes(mp3_bytes)
            align = data.get("alignment") or data.get("normalized_alignment") or {}
            words = el.chars_to_words(align)
            align_path.write_text(json.dumps({"words": words}, indent=2), encoding="utf-8")
        else:
            words = json.loads(align_path.read_text(encoding="utf-8"))["words"]

        # Trim leading/trailing digital silence softly and convert to 48kHz stereo WAV
        raw_dur = probe_duration(mp3_path)
        # Check if clip exceeds its allotted window; if slightly over, apply gentle atempo (<=1.12x)
        slot_dur = c["max_end"] - c["target_start"]
        tempo = 1.0
        if raw_dur > slot_dur:
            tempo = min(1.16, raw_dur / slot_dur)
        gain_db = c.get("gain_db", 0.0)
        af = []
        if tempo > 1.005:
            af.append(f"atempo={tempo:.4f}")
        af.append("highpass=f=75")
        if abs(gain_db) > 0.01:
            af.append(f"volume={gain_db}dB")
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-i", str(mp3_path),
            "-af", ",".join(af), "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le", str(wav_path)
        ], check=True)
        final_dur = probe_duration(wav_path)
        t0 = c["target_start"]
        t1 = t0 + final_dur

        # Map word timings onto master 36s timeline
        scaled_words = []
        for w in words:
            ws = t0 + w["start"] / tempo
            we = t0 + w["end"] / tempo
            scaled_words.append({"word": w["word"], "start": round(ws, 3), "end": round(we, 3)})
            all_words.append({"clip_id": c["id"], "scene": c["scene"], **scaled_words[-1]})

        # Build exact 3-5 word caption chunks aligned to word start/end times
        w_cursor = 0
        for cap_text in c["captions"]:
            n_w = len(cap_text.split())
            chunk_words = scaled_words[w_cursor:w_cursor + n_w]
            w_cursor += n_w
            if chunk_words:
                cs = max(t0, chunk_words[0]["start"] - 0.06)
                ce = chunk_words[-1]["end"] + 0.14
            else:
                cs, ce = t0, t1
            all_captions.append({
                "scene": c["scene"],
                "clip_id": c["id"],
                "text": cap_text,
                "start": round(cs, 3),
                "end": round(min(c["max_end"] + 0.25, ce), 3),
            })

        manifest_clips.append({
            "clip_id": c["id"],
            "scene": c["scene"],
            "text": c["text"],
            "start": round(t0, 3),
            "end": round(t1, 3),
            "raw_dur": round(raw_dur, 3),
            "final_dur": round(final_dur, 3),
            "tempo": round(tempo, 4),
            "wav": f"audio_vo/{c['id']}.wav",
        })
        inputs.extend(["-i", str(wav_path)])
        delay_ms = int(round(t0 * 1000))
        filter_parts.append(f"[{idx + 1}:a]adelay={delay_ms}|{delay_ms}[a{idx}]")

    # Prevent caption overlaps
    for i in range(len(all_captions) - 1):
        if all_captions[i]["end"] > all_captions[i + 1]["start"]:
            all_captions[i]["end"] = round(max(all_captions[i]["start"] + 0.2, all_captions[i + 1]["start"] - 0.03), 3)

    mix_labels = "[0:a]" + "".join(f"[a{i}]" for i in range(len(CLIPS)))
    fc = ";".join(filter_parts) + f";{mix_labels}amix=inputs={len(CLIPS)+1}:duration=first:normalize=0,alimiter=limit=0.92[vo]"
    master_vo = OUT_DIR / "feathers_vo_master.wav"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", *inputs,
        "-filter_complex", fc, "-map", "[vo]",
        "-t", f"{TOTAL_DUR:.3f}", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le",
        str(master_vo)
    ], check=True)

    total_words = len(all_words)
    wpm = round(total_words / (TOTAL_DUR / 60.0), 1)
    manifest = {
        "project_id": "PRJ-FEATHERS-001",
        "voice_id": VOICE_ID,
        "voice_name": "Brian - Deep, Resonant and Comforting",
        "model_id": MODEL_ID,
        "final_duration_s": TOTAL_DUR,
        "total_words": total_words,
        "overall_wpm": wpm,
        "master_vo_wav": "04_voiceover/feathers_vo_master.wav",
        "clips": manifest_clips,
        "words": all_words,
        "captions": all_captions,
    }
    (OUT_DIR / "vo_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"VO MASTER READY -> {master_vo} (36.0s, {total_words} words, {wpm} WPM)")
    for mc in manifest_clips:
        print(f"  {mc['clip_id']} [{mc['scene']}] {mc['start']:5.2f}s -> {mc['end']:5.2f}s (tempo={mc['tempo']:.2f}x): {mc['text']}")


if __name__ == "__main__":
    main()
