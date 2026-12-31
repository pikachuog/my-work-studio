"""
Generate all ElevenLabs VO stems + word-level timestamps for champagne_rocket_2027,
trim dead head/tail silence, pace gently into 195-225 WPM Crisp Toon-3D sweet spot if needed,
and emit 04_voiceover/vo_manifest.json.
"""
import json
import subprocess
import sys
from pathlib import Path
import numpy as np

PROJ = Path(__file__).resolve().parent.parent
STUDIO = PROJ.parent.parent
CLIENT = STUDIO / "04_voiceover" / "elevenlabs_client.py"
SCRIPT = json.loads((PROJ / "01_script" / "script.json").read_text(encoding="utf-8"))
OUT_DIR = PROJ / "04_voiceover" / "stems"
OUT_DIR.mkdir(parents=True, exist_ok=True)
VOICE_ID = "TX3LPaxmHKxFdv7VOQHJ"  # Liam (proven Crisp Toon-3D explainer voice)
SR = 48000


def probe_dur(p: Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(p)
    ]).decode().strip()
    return float(out)


def load_mono(p: Path) -> np.ndarray:
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(p),
        "-f", "f32le", "-ar", str(SR), "-ac", "1", "pipe:1"
    ])
    return np.frombuffer(raw, dtype=np.float32).copy()


def trim_and_pace(mp3_path: Path, words: list, out_wav: Path, target_tempo: float = 1.0):
    arr = load_mono(mp3_path)
    pk = float(np.max(np.abs(arr)) + 1e-6)
    nz = np.where(np.abs(arr) > pk * 0.015)[0]
    head_pad = int(0.025 * SR)
    tail_pad = int(0.050 * SR)
    s0 = max(0, int(nz[0]) - head_pad) if len(nz) else 0
    s1 = min(len(arr), int(nz[-1]) + tail_pad) if len(nz) else len(arr)
    trim_sec = s0 / SR
    trimmed = arr[s0:s1]

    tmp_wav = out_wav.with_suffix(".tmp.wav")
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "pipe:0",
        "-c:a", "pcm_s24le", str(tmp_wav)
    ], input=trimmed.astype(np.float32).tobytes(), check=True)

    if abs(target_tempo - 1.0) > 0.005:
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-i", str(tmp_wav),
            "-af", f"atempo={target_tempo:.4f}",
            "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s24le", str(out_wav)
        ], check=True)
        tmp_wav.unlink(missing_ok=True)
    else:
        tmp_wav.replace(out_wav)

    dur = probe_dur(out_wav)
    adj_words = []
    for w in words:
        ws = max(0.0, (float(w["start"]) - trim_sec) / target_tempo)
        we = min(dur, max(ws + 0.03, (float(w["end"]) - trim_sec) / target_tempo))
        adj_words.append({"word": w["word"], "start": round(ws, 3), "end": round(we, 3)})
    return dur, adj_words


def main():
    manifest_parts = []
    for vp in SCRIPT["vo_parts"]:
        vid = vp["vo_id"]
        raw_mp3 = OUT_DIR / f"{vid}_raw.mp3"
        raw_timings = OUT_DIR / f"{vid}_raw_words.json"
        clean_wav = OUT_DIR / f"{vid}.wav"

        stability = "0.35" if vid == "VO-05b" else "0.42"
        style = "0.45" if vid == "VO-05b" else "0.28"

        if not raw_mp3.exists() or not raw_timings.exists():
            cmd = [
                sys.executable, str(CLIENT), "tts",
                "--voice-id", VOICE_ID,
                "--text", vp["tts_clean_text"],
                "--out", str(raw_mp3),
                "--timings-out", str(raw_timings),
                "--stability", stability,
                "--similarity", "0.80",
                "--style", style,
            ]
            subprocess.run(cmd, check=True)

        raw_words = json.loads(raw_timings.read_text(encoding="utf-8"))
        # Measure natural trimmed WPM first
        tmp_dur, _ = trim_and_pace(raw_mp3, raw_words, clean_wav, target_tempo=1.0)
        n_words = len(vp["tts_clean_text"].split())
        raw_wpm = (n_words / max(tmp_dur, 0.1)) * 60.0
        # Keep VO-05b warm & natural; gently nudge explainer parts into ~205-220 WPM if slower than 190
        if vid == "VO-05b":
            tempo = 1.0
        elif raw_wpm < 192.0:
            tempo = min(1.16, 206.0 / max(raw_wpm, 120.0))
        else:
            tempo = 1.0

        dur, adj_words = trim_and_pace(raw_mp3, raw_words, clean_wav, target_tempo=tempo)
        final_wpm = (n_words / max(dur, 0.1)) * 60.0
        print(f"{vid}: raw={tmp_dur:.2f}s ({raw_wpm:.0f} WPM) -> final={dur:.2f}s ({final_wpm:.0f} WPM, tempo={tempo:.3f}) | {len(adj_words)} words")
        manifest_parts.append({
            "vo_id": vid,
            "beat": vp["beat"],
            "file": f"04_voiceover/stems/{vid}.wav",
            "duration_sec": round(dur, 3),
            "word_count": n_words,
            "wpm": round(final_wpm, 1),
            "tempo_applied": round(tempo, 4),
            "text": vp["tts_clean_text"],
            "words": adj_words,
        })

    # Compute sequential placement with intentional pauses
    cursor = 0.04  # zero-second launch (first syllable <= 0.10s!)
    gaps = {
        "VO-01": 0.38,   # PAUSE-01 twist silence before "Somehow, you get all three."
        "VO-02": 0.14,
        "VO-03": 0.16,
        "VO-04": 0.18,
        "VO-05a": 0.52,  # PAUSE-02 big celebratory midnight cork POP + confetti explosion!
        "VO-05b": 0.0,
    }
    all_words = []
    for p in manifest_parts:
        p["place_at"] = round(cursor, 3)
        p["end_at"] = round(cursor + p["duration_sec"], 3)
        for w in p["words"]:
            all_words.append({
                "vo_id": p["vo_id"],
                "word": w["word"],
                "start": round(cursor + w["start"], 3),
                "end": round(cursor + w["end"], 3),
            })
        cursor = p["end_at"] + gaps.get(p["vo_id"], 0.12)

    total_dur = round(cursor + 1.85, 3)  # festive confetti hold + smooth audio taper!
    manifest = {
        "project_id": SCRIPT["project_id"],
        "voice_name": "Liam",
        "voice_id": VOICE_ID,
        "total_duration_sec": total_dur,
        "vo_parts": manifest_parts,
        "all_words": all_words,
    }
    out_path = PROJ / "04_voiceover" / "vo_manifest.json"
    out_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"\nLOCKED VO MANIFEST: {out_path} | Total Duration = {total_dur:.2f}s | Words = {len(all_words)}")


if __name__ == "__main__":
    main()
