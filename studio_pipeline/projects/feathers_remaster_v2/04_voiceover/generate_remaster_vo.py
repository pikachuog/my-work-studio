"""Generate DEEP-VOICED male narrator VO (Adam - Deep, Confident Broadcaster + warm bass EQ) for Feathers Remaster v2."""
import base64
import json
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

# Deep, resonant, confident male broadcaster voice!
VOICE_ID = "vh1xOwPrBYsoo22SZueX"  # Adam - Deep, Confident Broadcaster (professional)
MODEL_ID = "eleven_multilingual_v2"

# Sequential VO-First Lock: each clip plays at rich natural deep-broadcaster speed (ZERO overlap, ZERO rushed speedup!)
CLIPS = [
    {
        "id": "VO-01", "scene": "SC-01", "gap_before": 0.15,
        "text": "Every time you let AI do the hard part, your brain quietly skips leg day.",
        "stability": 0.50, "similarity": 0.80, "style": 0.28,
        "captions": ["Every time you let AI", "do the hard part,", "your brain quietly", "skips leg day."]
    },
    {
        "id": "VO-02", "scene": "SC-02", "gap_before": 0.22,
        "text": "Need to send an awkward text? Click. AI writes it. Feels effortless.",
        "stability": 0.48, "similarity": 0.80, "style": 0.32,
        "captions": ["Awkward text?", "Click. AI writes it.", "Feels effortless."]
    },
    {
        "id": "VO-03", "scene": "SC-03", "gap_before": 0.22,
        "text": "Five-minute essay? Birthday gift? Tough decision? Click, click, click—zero sweat.",
        "stability": 0.45, "similarity": 0.80, "style": 0.36,
        "captions": ["Five-minute essay?", "Birthday gift? Tough call?", "Click, click, click—", "zero sweat."]
    },
    {
        "id": "VO-04", "scene": "SC-04", "gap_before": 0.20,
        "text": "Every heavy rep turned into a weightless feather... until you barely lift at all.",
        "stability": 0.52, "similarity": 0.80, "style": 0.28,
        "captions": ["Every heavy rep", "turned into a feather...", "until you barely", "lift at all."]
    },
    {
        "id": "VO-05", "scene": "SC-05", "gap_before": 0.55,  # crisp record-scratch beat!
        "text": "Then real life puts you in a room with no Wi-Fi, no prompt box, and all eyes on you.",
        "stability": 0.52, "similarity": 0.80, "style": 0.30,
        "captions": ["Then real life puts you", "in a room with NO WI-FI,", "no prompt box,", "and all eyes on you."]
    },
    {
        "id": "VO-06A", "scene": "SC-06", "gap_before": 0.30,
        "text": "You reach for your own mind...",
        "stability": 0.58, "similarity": 0.80, "style": 0.24,
        "captions": ["You reach for", "your own mind..."]
    },
    {
        "id": "VO-06B", "scene": "SC-06", "gap_before": 0.65,  # comedic/dramatic silence beat!
        "text": "and realize it forgot how to lift.",
        "stability": 0.62, "similarity": 0.82, "style": 0.22,
        "captions": ["and realize it", "forgot how to lift."]
    },
    {
        "id": "VO-07", "scene": "SC-07", "gap_before": 0.40,  # switch flip + golden sunlight!
        "text": "Don't throw AI away. Flip it from autopilot to assist—and keep lifting the reps that make you sharp.",
        "stability": 0.52, "similarity": 0.80, "style": 0.32,
        "captions": ["Don't throw AI away.", "Flip it to ASSIST—", "and keep lifting the reps", "that make you sharp."]
    },
    {
        "id": "VO-08", "scene": "SC-08", "gap_before": 0.32,
        "text": "So the next time that easy button blinks at you, remember...",
        "stability": 0.54, "similarity": 0.80, "style": 0.28,
        "captions": ["So next time that", "easy button blinks...", "remember..."]
    },
]


def probe_duration(path: Path) -> float:
    return float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path)
    ], text=True).strip())


def main():
    all_words = []
    all_captions = []
    manifest_clips = []
    filter_parts = []
    clip_wavs = []
    cursor = 0.0

    for idx, c in enumerate(CLIPS):
        mp3_path = AUDIO_DIR / f"{c['id']}.mp3"
        wav_path = AUDIO_DIR / f"{c['id']}.wav"
        align_path = AUDIO_DIR / f"{c['id']}_align.json"

        if not (mp3_path.exists() and align_path.exists()):
            print(f"Generating DEEP VO {c['id']} ({c['scene']}): {c['text']}")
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
            mp3_path.write_bytes(base64.b64decode(data["audio_base64"]))
            align = data.get("alignment") or data.get("normalized_alignment") or {}
            words = el.chars_to_words(align)
            align_path.write_text(json.dumps({"words": words}, indent=2), encoding="utf-8")
        else:
            words = json.loads(align_path.read_text(encoding="utf-8"))["words"]

        raw_dur = probe_duration(mp3_path)
        # Snappy yet rich deep broadcaster speed (1.12x natural energy, subtle -0.7 semitone deep chest warmth!)
        tempo = 1.12
        pitch_factor = 0.958
        comp_tempo = tempo / pitch_factor
        af = [
            "silenceremove=start_periods=1:start_duration=0.01:start_threshold=-45dB",
            f"asetrate=44100*{pitch_factor:.4f}",
            "aresample=48000",
            f"atempo={comp_tempo:.4f}",
            "highpass=f=52",
            "equalizer=f=110:t=q:w=1.1:g=3.6",
            "equalizer=f=3200:t=q:w=1.4:g=1.8",
            "acompressor=threshold=-16dB:ratio=2.8:attack=8:release=110:makeup=2",
        ]
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-i", str(mp3_path),
            "-af", ",".join(af), "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le", str(wav_path)
        ], check=True)
        final_dur = probe_duration(wav_path)
        t0 = cursor + c["gap_before"]
        t1 = t0 + final_dur
        cursor = t1

        scaled_words = []
        for w in words:
            ws = t0 + w["start"] / tempo
            we = t0 + w["end"] / tempo
            scaled_words.append({"word": w["word"], "start": round(ws, 3), "end": round(we, 3)})
            all_words.append({"clip_id": c["id"], "scene": c["scene"], **scaled_words[-1]})

        total_w = max(1, len(scaled_words))
        cap_word_counts = [len(ct.split()) for ct in c["captions"]]
        total_cw = sum(cap_word_counts)
        cum = 0
        for ci, cap_text in enumerate(c["captions"]):
            i0 = min(total_w - 1, int(round((cum / total_cw) * total_w)))
            cum += cap_word_counts[ci]
            i1 = min(total_w - 1, max(i0, int(round((cum / total_cw) * total_w)) - 1))
            cs = max(t0, scaled_words[i0]["start"] - 0.04) if scaled_words else t0
            ce = (scaled_words[i1]["end"] + 0.08) if scaled_words else t1
            all_captions.append({
                "scene": c["scene"], "clip_id": c["id"], "text": cap_text,
                "start": round(cs, 3), "end": round(min(t1 + 0.14, ce), 3),
            })

        manifest_clips.append({
            "clip_id": c["id"], "scene": c["scene"], "text": c["text"],
            "start": round(t0, 3), "end": round(t1, 3),
            "raw_dur": round(raw_dur, 3), "final_dur": round(final_dur, 3),
            "tempo": round(tempo, 4), "wav": f"audio_vo/{c['id']}.wav",
        })
        clip_wavs.append((wav_path, t0))

    TOTAL_DUR = round(cursor + 0.55, 2)  # crisp loop tail right after "remember..."
    inputs = ["-f", "lavfi", "-t", f"{TOTAL_DUR:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
    for idx, (wav_path, t0) in enumerate(clip_wavs):
        inputs.extend(["-i", str(wav_path)])
        delay_ms = int(round(t0 * 1000))
        filter_parts.append(f"[{idx + 1}:a]adelay={delay_ms}|{delay_ms}[a{idx}]")

    # Compute exact zero-overlap scene boundaries from VO clips!
    scene_order = ["SC-01", "SC-02", "SC-03", "SC-04", "SC-05", "SC-06", "SC-07", "SC-08"]
    scene_bounds = {}
    for si, sid in enumerate(scene_order):
        sc_clips = [m for m in manifest_clips if m["scene"] == sid]
        s_start = 0.0 if si == 0 else round(sc_clips[0]["start"] - (0.35 if sid == "SC-05" else 0.12), 3)
        scene_bounds[sid] = {"start": s_start}
    for si, sid in enumerate(scene_order):
        scene_bounds[sid]["end"] = TOTAL_DUR if si == len(scene_order) - 1 else scene_bounds[scene_order[si + 1]]["start"]

    for i in range(len(all_captions) - 1):
        if all_captions[i]["end"] > all_captions[i + 1]["start"]:
            all_captions[i]["end"] = round(max(all_captions[i]["start"] + 0.18, all_captions[i + 1]["start"] - 0.02), 3)

    mix_labels = "[0:a]" + "".join(f"[a{i}]" for i in range(len(CLIPS)))
    fc = ";".join(filter_parts) + f";{mix_labels}amix=inputs={len(CLIPS)+1}:duration=first:normalize=0,alimiter=limit=0.92[vo]"
    master_vo = OUT_DIR / "remaster_vo_master.wav"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", *inputs,
        "-filter_complex", fc, "-map", "[vo]",
        "-t", f"{TOTAL_DUR:.3f}", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le",
        str(master_vo)
    ], check=True)

    total_words = len(all_words)
    wpm = round(total_words / (TOTAL_DUR / 60.0), 1)
    manifest = {
        "project_id": "PRJ-FEATHERS-V2",
        "voice_id": VOICE_ID,
        "voice_name": "Adam - Deep, Confident Broadcaster (+deep chest EQ)",
        "model_id": MODEL_ID,
        "final_duration_s": TOTAL_DUR,
        "total_words": total_words,
        "overall_wpm": wpm,
        "scene_bounds": scene_bounds,
        "master_vo_wav": "04_voiceover/remaster_vo_master.wav",
        "clips": manifest_clips,
        "words": all_words,
        "captions": all_captions,
    }
    (OUT_DIR / "vo_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"DEEP VO MASTER READY (ZERO OVERLAP!) -> {master_vo} ({TOTAL_DUR}s, {total_words} words, {wpm} WPM)")
    for sid in scene_order:
        b = scene_bounds[sid]
        print(f"  {sid}: {b['start']:5.2f}s -> {b['end']:5.2f}s (dur={b['end']-b['start']:4.2f}s)")
    for mc in manifest_clips:
        print(f"  {mc['clip_id']:6s} [{mc['scene']}] {mc['start']:5.2f}s -> {mc['end']:5.2f}s: {mc['text']}")


if __name__ == "__main__":
    main()
