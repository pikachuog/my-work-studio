"""
Generate 8 crisp, tactile custom ElevenLabs SFX clips for champagne_rocket_2027.
"""
import subprocess
import sys
from pathlib import Path

PROJ = Path(__file__).resolve().parent.parent
STUDIO = PROJ.parent.parent
CLIENT = STUDIO / "04_voiceover" / "elevenlabs_client.py"
SFX_DIR = PROJ / "05_sound_effects" / "audio_sfx"
SFX_DIR.mkdir(parents=True, exist_ok=True)

CUES = [
    ("sfx_soda_spray.mp3", 1.8, 0.45, "Crisp aluminum soda can pull tab snap followed by brief pressurized fizzy foam spray, clean close mic studio foley"),
    ("sfx_rocket_roar.mp3", 2.0, 0.45, "Compact stylized rocket engine ignition whoosh with tight supersonic jet roar, clean crisp foley no music"),
    ("sfx_gas_hiss_freeze.mp3", 2.0, 0.45, "Pressurized carbon dioxide gas valve sharp hiss followed by sparkling icy crystal freezing crackle, crisp foley"),
    ("sfx_cork_pop_big.mp3", 1.6, 0.50, "Loud crisp celebratory champagne bottle cork pop with joyful fizzy effervescence burst, clean close mic"),
    ("sfx_tire_pump_ping.mp3", 1.4, 0.45, "Quick pneumatic pressure gauge needle clack hitting max redline with a playful comic warning ding, crisp foley"),
    ("sfx_mach_boom.mp3", 1.6, 0.45, "Tight clean supersonic shockwave crack and airy acoustic snap, stylized science explainer foley no reverb mud"),
    ("sfx_stopwatch_tick.mp3", 1.4, 0.45, "Fast mechanical stopwatch click followed by a gentle tiny comedic puff of mist vanishing, clean studio foley"),
    ("sfx_confetti_party.mp3", 2.6, 0.45, "Festive New Year confetti cannon pop with fluttering paper confetti shower and bright celebratory sparkle chimes, clean foley"),
]


def main():
    for fn, dur, inf, prompt in CUES:
        out = SFX_DIR / fn
        if out.exists() and out.stat().st_size > 1000:
            print(f"SKIP (exists): {fn}")
            continue
        cmd = [
            sys.executable, str(CLIENT), "sfx",
            "--prompt", prompt,
            "--out", str(out),
            "--duration", str(dur),
            "--influence", str(inf),
        ]
        subprocess.run(cmd, check=True)
    print("ALL 8 CUSTOM SFX CLIPS READY.")


if __name__ == "__main__":
    main()
