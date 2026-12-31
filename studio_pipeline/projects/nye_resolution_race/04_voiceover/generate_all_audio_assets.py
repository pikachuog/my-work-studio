"""Generate all ElevenLabs VO, realistic Foley/SFX, and organic underscore for nye_resolution_race."""
import json
import os
import subprocess
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
STUDIO_DIR = PROJECT_DIR.parent.parent
CLIENT = STUDIO_DIR / "04_voiceover" / "elevenlabs_client.py"

VO_DIR = PROJECT_DIR / "04_voiceover"
SFX_DIR = PROJECT_DIR / "05_sound_effects"
BGM_DIR = PROJECT_DIR / "08_music"

VOICE_ID = "TX3LPaxmHKxFdv7VOQHJ"  # Liam - calm crisp documentary narrator

VO_LINES = [
    ("vo_01", 0.3,  5.8,  "Every January first, two people start the exact same year."),
    ("vo_02", 6.1,  12.9, "One tries to fix his entire life overnight. The other picks one habit so small it feels embarrassing."),
    ("vo_03", 13.2, 20.9, "Then hits one exhausting rainy Tuesday. Giant plans shatter the second motivation dies. Tiny habits survive your worst day."),
    ("vo_05", 25.3, 34.4, "By autumn, that boring little habit isn't small anymore. Consistency quietly laps intensity every single time."),
    ("vo_06", 34.7, 41.8, "This New Year, skip the hype. Pick one habit you can keep on a bad day."),
]

SFX_SPECS = [
    (SFX_DIR / "sfx_confetti_pop.mp3", 2.5, 0.45,
     "Crisp realistic party confetti cannon pop followed by light fluttering paper confetti shower in a clean studio room, natural acoustics"),
    (SFX_DIR / "sfx_barbell_clank.mp3", 3.5, 0.45,
     "Realistic heavy iron gym barbell metal weight plates rattling and clanking under strain during an overhead lift"),
    (SFX_DIR / "sfx_barbell_crash.mp3", 2.5, 0.50,
     "Heavy iron gym barbell crashing down hard onto a rubber gym floor with a deep resonant low-end thud and metallic plate bounce"),
    (SFX_DIR / "sfx_rain_thunder.mp3", 9.0, 0.45,
     "Realistic heavy steady rainstorm falling outdoors with subtle distant low rolling thunder rumble, natural atmospheric ambience"),
    (SFX_DIR / "sfx_alarm_clock.mp3", 3.0, 0.50,
     "Classic vintage twin-bell mechanical alarm clock ringing sharply and urgently, then abruptly slapped shut with a dry click"),
    (SFX_DIR / "sfx_couch_flop.mp3", 2.0, 0.45,
     "Exhausted person flopping heavily onto soft cushioned fabric living room couch with a muffled fabric thump and cushion sigh"),
    (SFX_DIR / "sfx_block_stack.mp3", 3.5, 0.45,
     "Resonant solid wooden blocks being placed and stacked cleanly one by one on a table, crisp tactile studio Foley clacks"),
    (SFX_DIR / "sfx_fireworks_nye.mp3", 8.0, 0.50,
     "Massive realistic New Year's Eve midnight fireworks bursting in the night sky with deep sub-bass booms, crisp crackles, and joyful celebratory crowd cheering"),
    (BGM_DIR / "bgm_felt_piano_a.mp3", 21.0, 0.45,
     "Warm understated minimalist documentary underscore with soft intimate felt piano chords, gentle warm acoustic plucked upright bass, and subtle organic brushed percussion, calm reflective modern explainer mood, clean studio recording"),
    (BGM_DIR / "bgm_felt_piano_finale.mp3", 17.5, 0.45,
     "Uplifting warm minimalist documentary instrumental building gently with soft felt piano arpeggios, warm acoustic bass, and hopeful cinematic resolution, clean organic studio mix"),
]


def ffprobe_dur(path: Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path)
    ], text=True).strip()
    return float(out)


def run_cmd(cmd):
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print("CMD FAILED:", " ".join(cmd), file=sys.stderr)
        print(res.stdout, res.stderr, file=sys.stderr)
        raise RuntimeError(f"Exit {res.returncode}")
    print(res.stdout.strip(), flush=True)


def main():
    vo_manifest = []
    print("=== GENERATING ELEVENLABS BRIEF NARRATOR VO ===", flush=True)
    for vid, start_s, max_end_s, text in VO_LINES:
        out_mp3 = VO_DIR / f"{vid}.mp3"
        out_json = VO_DIR / f"{vid}.json"
        if not out_mp3.exists():
            run_cmd([
                sys.executable, str(CLIENT), "tts",
                "--voice-id", VOICE_ID,
                "--text", text,
                "--out", str(out_mp3),
                "--timings-out", str(out_json),
                "--stability", "0.52",
                "--similarity", "0.80",
                "--style", "0.18",
            ])
        dur = ffprobe_dur(out_mp3)
        end_s = round(start_s + dur, 3)
        fits = end_s <= max_end_s
        print(f"  {vid}: start={start_s:.2f}s dur={dur:.3f}s end={end_s:.3f}s (budget <= {max_end_s:.2f}s) -> {'OK' if fits else 'NEEDS_TRIM_OR_SPEED'}", flush=True)
        vo_manifest.append({
            "id": vid, "start": start_s, "duration": round(dur, 3),
            "end": end_s, "max_end": max_end_s, "fits": fits,
            "file": str(out_mp3), "text": text,
        })

    (VO_DIR / "vo_manifest.json").write_text(json.dumps(vo_manifest, indent=2), encoding="utf-8")

    print("\n=== GENERATING REALISTIC ELEVENLABS FOLEY/SFX & UNDERSCORE ===", flush=True)
    sfx_manifest = []
    for out_path, dur_req, infl, prompt in SFX_SPECS:
        if not out_path.exists():
            run_cmd([
                sys.executable, str(CLIENT), "sfx",
                "--prompt", prompt,
                "--out", str(out_path),
                "--duration", str(dur_req),
                "--influence", str(infl),
            ])
        dur = ffprobe_dur(out_path)
        print(f"  {out_path.name}: dur={dur:.3f}s ({out_path.stat().st_size} bytes)", flush=True)
        sfx_manifest.append({"file": str(out_path), "duration": round(dur, 3)})

    (SFX_DIR / "sfx_manifest.json").write_text(json.dumps(sfx_manifest, indent=2), encoding="utf-8")
    print("\nALL AUDIO ASSETS GENERATED & VERIFIED!", flush=True)


if __name__ == "__main__":
    main()
