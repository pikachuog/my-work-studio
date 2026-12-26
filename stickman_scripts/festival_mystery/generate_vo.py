"""Generate natural multi-cast ElevenLabs voiceover for 'THE FESTIVAL THAT STEALS CHILDREN'.

Cast (verified active voices in ElevenLabs account):
- Brian (nPczCjzI2devNBz1zQrb): Enoch / Narrator — deep, resonant, suspenseful, human
- Daniel (onwK4e9ZLuTAKqWW03F9): Village Elder — cold, steady authority
- Bill (pqHfZKP75CvOlQylNhV4): Mr. Thompson — wise, weathered old man

Outputs pure 48 kHz mono WAV segments + `vo/manifest.json` with exact timestamps
so `scene_plan.py` and `build_sound_design.py` lock every scene cut & caption to real speech!
"""

import json
import os
import subprocess
import requests

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VO_DIR = os.path.join(BASE_DIR, "vo")
ENV_PATH = os.path.normpath(os.path.join(BASE_DIR, "..", "..", "studio_pipeline", ".env"))
os.makedirs(VO_DIR, exist_ok=True)

VOICES = {
    "enoch": "nPczCjzI2devNBz1zQrb",     # Brian - Deep, Resonant and Comforting
    "elder": "onwK4e9ZLuTAKqWW03F9",     # Daniel - Steady Broadcaster
    "thompson": "pqHfZKP75CvOlQylNhV4",  # Bill - Wise, Mature, Balanced
}
MODEL_ID = "eleven_multilingual_v2"

# Full story segments — exact locked opening & closing lines, all 4 clues, every character!
# (seg_id, voice_key, text, pause_after_sec, stability, style, speed)
SEGMENTS = [
    # --- ACT 1: THE OPENING ---
    ("s01_open", "enoch",
     "In this town, everyone celebrates the festival, smiling.\n\nExcept me.\n\nLock. Lock. Lock.",
     0.35, 0.38, 0.48, 0.96),
    ("s02_rule", "enoch",
     "Here, the festival is not a choice. Every house must come. Father, mother, children. Everybody must be there. And that is why I am watching. Because after every festival, one child disappears.",
     0.38, 0.42, 0.42, 1.00),

    # --- ACT 2: THE DISAPPEARANCE ---
    ("s03_fest", "enoch",
     "This year, the festival is bigger than ever. Music, dance, lights, food. James Carter, the rich man who sponsors it, gives out gifts to every child. Everyone is happy. Everyone is dancing.",
     0.42, 0.44, 0.40, 1.02),
    ("s04_morn", "enoch",
     "The next morning, a boy named Ben is gone. His mother is crying. The elders tell her to be quiet.",
     0.18, 0.42, 0.40, 0.98),
    ("s05_elder", "elder",
     "That is how it has always been.",
     0.28, 0.52, 0.30, 0.92),
    ("s06_enoch_no", "enoch",
     "Enoch refuses to be quiet.\n\nNo. Not this time.",
     0.42, 0.38, 0.46, 0.96),

    # --- ACT 3: THE INVESTIGATION (4 CLUES) ---
    ("s07_clue1", "enoch",
     "Enoch checks Sofia's festival photos. She filmed the festival for school. In every photo from the last three festivals, Liam stands next to the child who disappeared the next day. Always close. Always smiling.",
     0.35, 0.40, 0.42, 1.02),
    ("s08_clue2", "enoch",
     "At the old school, inside an old book, Enoch finds a hidden list of missing children. All of them were the Best Dancer at the festival. Ben's name is on it.",
     0.38, 0.40, 0.42, 1.00),
    ("s09_clue3_in", "enoch",
     "Then he talks to Mr. Thompson, the old man who never attends.",
     0.20, 0.44, 0.36, 1.00),
    ("s10_thompson", "thompson",
     "Carter does not sponsor the festival. He buys the children. I stayed thirty years to find out why my own son disappeared.",
     0.40, 0.42, 0.46, 0.94),
    ("s11_clue4", "enoch",
     "That night, Enoch follows Liam behind the stage. Liam opens a hidden trapdoor into a secret tunnel leading straight to Carter's big house. Carter picks the Best Dancer. Liam marks the child. When everyone sleeps, they take them.",
     0.40, 0.38, 0.45, 1.02),

    # --- ACT 4: THE CLIMAX & ENDING ---
    ("s12_trap", "enoch",
     "On the next festival night, Enoch hides a camera in the tunnel. Liam grabs Enoch's little brother, the new Best Dancer. Enoch follows him down.",
     0.32, 0.36, 0.48, 1.03),
    ("s13_found", "enoch",
     "He finds Ben alive, locked inside with the missing children from past years. They were never dead. They were hidden.",
     0.32, 0.38, 0.46, 1.00),
    ("s14_live", "enoch",
     "Enoch goes live. The whole village sees the truth. Police arrest Carter and Liam. Ben is free, and the children run back to their families.",
     0.48, 0.40, 0.48, 1.02),
    ("s15_outro", "enoch",
     "In this town, everyone locked it.\n\nExcept me.\n\nLock. Lock. Lock.",
     0.60, 0.36, 0.50, 0.92),
    ("s16_moral", "enoch",
     "A festival should bring children joy, not take children away.",
     0.80, 0.48, 0.36, 0.92),
]


def _load_key() -> str:
    key = os.getenv("ELEVENLABS_API_KEY")
    if key and not key.lower().startswith("your_"):
        return key.strip()
    if os.path.exists(ENV_PATH):
        with open(ENV_PATH, encoding="utf-8") as f:
            for line in f:
                s = line.strip()
                if s.startswith("ELEVENLABS_API_KEY="):
                    val = s.split("=", 1)[1].strip().strip('"').strip("'")
                    if val and not val.lower().startswith("your_"):
                        return val
    raise RuntimeError("ELEVENLABS_API_KEY not found")


def _tts(key: str, voice_id: str, text: str, out_mp3: str, stability: float, style: float, speed: float) -> None:
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}?output_format=mp3_44100_128"
    headers = {"xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg"}
    payload = {
        "text": text,
        "model_id": MODEL_ID,
        "voice_settings": {
            "stability": stability,
            "similarity_boost": 0.84,
            "style": style,
            "use_speaker_boost": True,
            "speed": speed,
        },
    }
    r = requests.post(url, headers=headers, json=payload, timeout=45)
    if r.status_code != 200:
        raise RuntimeError(f"ElevenLabs error {r.status_code}: {r.text[:300]}")
    with open(out_mp3, "wb") as f:
        f.write(r.content)


def _to_wav(in_mp3: str, out_wav: str) -> float:
    cmd = [
        "ffmpeg", "-y", "-v", "error", "-i", in_mp3,
        "-af", "silenceremove=start_periods=1:start_threshold=-52dB:start_silence=0.04,"
               "areverse,silenceremove=start_periods=1:start_threshold=-52dB:start_silence=0.10,areverse",
        "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", out_wav,
    ]
    subprocess.run(cmd, check=True)
    dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", out_wav], text=True
    ).strip())
    return dur


def main() -> None:
    key = _load_key()
    t_cur = 0.55  # brief haunting opening bell/breath before first word
    manifest = []

    for seg_id, vkey, text, pause_after, stab, style, spd in SEGMENTS:
        mp3_p = os.path.join(VO_DIR, f"{seg_id}.mp3")
        wav_p = os.path.join(VO_DIR, f"{seg_id}.wav")
        if not os.path.exists(wav_p):
            _tts(key, VOICES[vkey], text, mp3_p, stab, style, spd)
            dur = _to_wav(mp3_p, wav_p)
        else:
            dur = float(subprocess.check_output(
                ["ffprobe", "-v", "error", "-show_entries", "format=duration",
                 "-of", "default=noprint_wrappers=1:nokey=1", wav_p], text=True
            ).strip())
        row = {
            "id": seg_id,
            "voice": vkey,
            "text": text,
            "start": round(t_cur, 3),
            "end": round(t_cur + dur, 3),
            "dur": round(dur, 3),
            "pause_after": pause_after,
            "wav": f"{seg_id}.wav",
        }
        manifest.append(row)
        print(f"[{seg_id:12s}] ({vkey:8s}) {t_cur:6.2f}s -> {t_cur+dur:6.2f}s ({dur:5.2f}s)")
        t_cur += dur + pause_after

    total_dur = round(t_cur + 0.8, 3)
    out = {"total_duration": total_dur, "segments": manifest}
    mpath = os.path.join(VO_DIR, "manifest.json")
    with open(mpath, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print(f"\nTOTAL LOCKED DURATION: {total_dur:.2f}s -> {mpath}")


if __name__ == "__main__":
    main()
