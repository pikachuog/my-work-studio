import json
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, r"c:\Users\hp\Desktop\My stuff\Work\My Work Studio\studio_pipeline\04_voiceover")
from elevenlabs_client import api_request, load_env_file

SD_DIR = Path(__file__).resolve().parent
SFX_OUT = SD_DIR / "audio_sfx"
SFX_OUT.mkdir(parents=True, exist_ok=True)
CUE_PATH = SD_DIR / "sfx_cue_sheet.json"

load_env_file()
cues = json.loads(CUE_PATH.read_text(encoding="utf-8"))["cues"]

def to_wav_48k(src_mp3: Path, dst_wav: Path, stereo: bool = True):
    ch = "2" if stereo else "1"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", str(src_mp3),
        "-ar", "48000", "-ac", ch, "-c:a", "pcm_s24le", str(dst_wav)
    ], check=True)

# Reuse already-generated knock smoke test to save credits!
pre_knock = SD_DIR / "_el_sfx_test.mp3"
knock_dst = SFX_OUT / "SFX-KNOCK-001.mp3"
if pre_knock.exists() and not knock_dst.exists():
    shutil.copy2(pre_knock, knock_dst)
    to_wav_48k(knock_dst, SFX_OUT / "SFX-KNOCK-001.wav", stereo=False)
    print("REUSED: SFX-KNOCK-001.wav")

for cue in cues:
    if cue.get("provider") != "elevenlabs_sfx":
        continue
    aid = cue["asset_id"]
    mp3_p = SFX_OUT / f"{aid}.mp3"
    wav_p = SFX_OUT / f"{aid}.wav"
    stereo = cue["stereo_placement"] != "mono_center"
    if wav_p.exists() and wav_p.stat().st_size > 10000:
        print(f"SKIP (exists): {wav_p.name}")
        continue
    dur_s = max(0.5, min(22.0, cue["duration_ms"] / 1000.0))
    print(f"GENERATING [{aid}] ({dur_s:.1f}s): {cue['generation_prompt'][:70]}...", flush=True)
    payload = {
        "text": cue["generation_prompt"],
        "duration_seconds": dur_s,
        "prompt_influence": 0.45,
    }
    raw = api_request("POST", "/sound-generation", payload=payload, accept="audio/mpeg")
    mp3_p.write_bytes(raw)
    to_wav_48k(mp3_p, wav_p, stereo=stereo)
    print(f"  SAVED: {wav_p.name} ({wav_p.stat().st_size // 1024} KB)", flush=True)

print("ALL ELEVENLABS SFX ASSETS READY!")
