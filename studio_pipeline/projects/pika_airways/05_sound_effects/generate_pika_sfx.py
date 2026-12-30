"""
Pika Airways — Realistic Aviation & Engineering SFX + Ambience Generator (ElevenLabs)
Strictly grounded, physical, documentary-grade sounds — ZERO cartoonish boings, pops, or arcade beeps!
Tucked cleanly underneath the narrator.
"""

from __future__ import annotations

import json
import subprocess
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import List, Tuple

ROOT = Path(__file__).resolve().parent.parent
WORKSPACE = ROOT.parent.parent.parent
SFX_DIR = ROOT / "05_sound_effects" / "audio_sfx"
SFX_DIR.mkdir(parents=True, exist_ok=True)
SR = 48000

# Strictly realistic, tactile, grounded aviation/engineering Foley prompts!
CUES = [
    # Ambient Beds (seamless high-altitude cruising + Beat 4 storm/stress)
    {
        "asset_id": "AMB-CRUISE",
        "category": "ambient_bed",
        "ts": 0.00,
        "dur": 29.5,
        "loop": True,
        "prompt": "Realistic high-altitude commercial jetliner cruising ambience inside a quiet pressurized aircraft cabin, smooth soft distant turbofan turbine hum, gentle steady laminar airflow rushing outside aluminum hull, clean natural stereo, no voices, no PA chimes",
    },
    {
        "asset_id": "AMB-STORM",
        "category": "ambient_bed",
        "ts": 28.67,
        "dur": 13.5,
        "loop": True,
        "prompt": "Ominous realistic high-altitude turbulent wind rushing past pressurized aluminum aircraft skin, subtle deep low-frequency fuselage tension vibration and faint occasional metallic structural creak, documentary sound design, clean stereo, no thunder explosions, no voices",
    },
    # Beat 1 — Hook
    {
        "asset_id": "SFX-01",
        "category": "sfx_hit",
        "ts": 0.00,
        "dur": 3.2,
        "loop": False,
        "prompt": "Realistic commercial passenger jet aircraft flying smoothly past at high altitude through crisp clouds, gentle rushing airflow and soft muffled turbofan engine whine, subtle documentary mix, not overly loud",
    },
    {
        "asset_id": "SFX-02",
        "category": "transition",
        "ts": 3.05,
        "dur": 1.1,
        "loop": False,
        "prompt": "Subtle clean natural low-mid air transition sweep settling into a quiet brushed-aluminum aircraft mechanical click, understated realistic documentary foley, no sci-fi laser",
    },
    {
        "asset_id": "SFX-03",
        "category": "sfx_hit",
        "ts": 3.65,
        "dur": 2.0,
        "loop": False,
        "prompt": "Realistic sharp tension fracture crack in thin aircraft sheet aluminum under load, dry metallic stress snap and short splintering rattle, close studio foley recording, no cartoon smash",
    },
    # Beat 2 — Pressurization & Swelling
    {
        "asset_id": "SFX-04",
        "category": "foley",
        "ts": 7.90,
        "dur": 2.6,
        "loop": False,
        "prompt": "Subtle realistic mechanical analog flight-instrument dial counter ticking rapidly upward, soft damped precision clockwork clicks, refined documentary sound design, quiet non-arcade",
    },
    {
        "asset_id": "SFX-05",
        "category": "foley",
        "ts": 10.75,
        "dur": 4.2,
        "loop": False,
        "prompt": "Realistic pressurized air gently filling a sealed aluminum aircraft cabin, smooth filtered pneumatic air hiss layered with a subtle deep structural aluminum groan expanding outward, natural engineering documentary audio",
    },
    {
        "asset_id": "SFX-06",
        "category": "foley",
        "ts": 11.24,
        "dur": 1.5,
        "loop": False,
        "prompt": "Realistic crisp close-mic aluminum soda can pressurizing lightly with subtle metallic ring tighten and delicate fine carbonation fizz, clean dry foley, no cartoon pop",
    },
    # Beat 3 — Stress Concentration
    {
        "asset_id": "SFX-07",
        "category": "foley",
        "ts": 16.20,
        "dur": 5.2,
        "loop": False,
        "prompt": "Subtle realistic steady laminar airflow vibration humming gently across taut aircraft aluminum skin, low understated engineering ambience, clean non-sci-fi tone",
    },
    {
        "asset_id": "SFX-08",
        "category": "foley",
        "ts": 19.85,
        "dur": 4.2,
        "loop": False,
        "prompt": "Realistic strained sheet aluminum groaning under rising mechanical stress, tight high-tension metallic resonance slowly increasing in pitch as pressure concentrates, authentic lab tensile test foley",
    },
    {
        "asset_id": "SFX-09",
        "category": "foley",
        "ts": 21.69,
        "dur": 1.6,
        "loop": False,
        "prompt": "Realistic crisp close-mic recording of stiff heavy paper ripping cleanly and sharply from a pre-cut small notch, natural dry foley, no exaggerated tearing scream",
    },
    {
        "asset_id": "SFX-10",
        "category": "sfx_hit",
        "ts": 24.29,
        "dur": 1.1,
        "loop": False,
        "prompt": "Subtle authoritative documentary low-end thud layered with one restrained brushed-steel resonance tap, refined serious engineering emphasis, not loud boom",
    },
    # Beat 4 — Metal Fatigue & Roof Unzip
    {
        "asset_id": "SFX-11",
        "category": "foley",
        "ts": 30.20,
        "dur": 7.5,
        "loop": False,
        "prompt": "Realistic thin aluminum aircraft fuselage flexing rhythmically back and forth every second like cyclic metal bending, soft low mechanical groan on expansion alternating with tight metallic creak on release, authentic structural fatigue test foley",
    },
    {
        "asset_id": "SFX-12",
        "category": "sfx_hit",
        "ts": 37.60,
        "dur": 2.0,
        "loop": False,
        "prompt": "Rapid escalating realistic aluminum metal fatigue cracking snaps and rising rivet shear tension leading straight into structural rupture, crisp close engineering foley",
    },
    {
        "asset_id": "SFX-13",
        "category": "sfx_hit",
        "ts": 39.53,
        "dur": 2.6,
        "loop": False,
        "prompt": "Realistic sudden aircraft explosive decompression and sheet aluminum fuselage roof tearing open, crisp sharp metallic rip immediately followed by a powerful rushing high-altitude wind depressurization blast decaying smoothly, natural documentary intensity",
    },
    # Beat 5 — Rewind & Sealed Oval Fix
    {
        "asset_id": "SFX-14",
        "category": "transition",
        "ts": 41.63,
        "dur": 0.9,
        "loop": False,
        "prompt": "Clean subtle realistic analog magnetic tape reverse rewind zip, short crisp mechanical flutter, understated documentary edit cue, not cartoonish",
    },
    {
        "asset_id": "SFX-15",
        "category": "foley",
        "ts": 42.25,
        "dur": 0.85,
        "loop": False,
        "prompt": "Quiet realistic aircraft window latch mechanical release click followed by brief soft downward air puff as panel unseats, dry close foley",
    },
    {
        "asset_id": "SFX-16",
        "category": "sfx_hit",
        "ts": 42.55,
        "dur": 1.6,
        "loop": False,
        "prompt": "Realistic precision machined aluminum aircraft window sealing firmly shut into rubber pressure gasket, satisfying damped solid latch click followed by soft airtight compression seal and ultra-subtle warm glass harmonic ring",
    },
    {
        "asset_id": "SFX-17",
        "category": "foley",
        "ts": 43.80,
        "dur": 6.2,
        "loop": False,
        "prompt": "Silky smooth realistic high-altitude breeze gliding calmly and effortlessly around a curved aerodynamic aircraft fuselage window, soft warm natural airflow, peaceful engineering resolution",
    },
    # Beat 6 — Payoff Finale
    {
        "asset_id": "SFX-18",
        "category": "hud_ui",
        "ts": 52.35,
        "dur": 0.75,
        "loop": False,
        "prompt": "Very subtle refined natural brushed-glass acoustic tick ping for a minimalist documentary highlight, warm delicate soft chime decay, zero arcade beep",
    },
    {
        "asset_id": "SFX-19",
        "category": "hud_ui",
        "ts": 53.55,
        "dur": 0.75,
        "loop": False,
        "prompt": "Very subtle refined slightly higher-pitched brushed-glass acoustic tick ping for a minimalist documentary highlight, warm delicate short decay, zero cartoon sound",
    },
    {
        "asset_id": "SFX-20",
        "category": "sfx_hit",
        "ts": 58.50,
        "dur": 3.0,
        "loop": False,
        "prompt": "Clean understated cinematic documentary low sub-bass resolve gently swelling and fading peacefully into soft high-altitude aircraft cabin sky wind, smooth natural tail",
    },
]


def load_key() -> str:
    for ln in (WORKSPACE / ".env").read_text(encoding="utf-8").splitlines():
        if ln.strip().startswith("ELEVENLABS_API_KEY="):
            return ln.split("=", 1)[1].strip().strip('"').strip("'")
    raise RuntimeError("ELEVENLABS_API_KEY missing in root .env")


def call_sfx(api_key: str, cue: dict) -> Tuple[str, bool, str]:
    aid = cue["asset_id"]
    wav_p = SFX_DIR / f"{aid}.wav"
    if wav_p.exists() and wav_p.stat().st_size > 2000:
        return aid, True, "cached"

    mp3_p = SFX_DIR / f"{aid}.mp3"
    dur = max(0.5, min(22.0, float(cue["dur"])))
    url = "https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128"
    payload = {
        "text": cue["prompt"],
        "duration_seconds": round(dur, 2),
        "prompt_influence": 0.65 if cue["category"] in ("sfx_hit", "foley") else 0.55,
        "model_id": "eleven_text_to_sound_v2",
        "loop": bool(cue["loop"]),
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"xi-api-key": api_key, "Content-Type": "application/json", "Accept": "audio/mpeg"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=75) as r:
            data = r.read()
        mp3_p.write_bytes(data)
        subprocess.run(
            ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(mp3_p), "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s24le", str(wav_p)],
            check=True,
        )
        mp3_p.unlink(missing_ok=True)
        return aid, True, "generated"
    except urllib.error.HTTPError as e:
        return aid, False, f"HTTP_{e.code}:{e.read().decode('utf-8', errors='ignore')[:160]}"
    except Exception as e:
        return aid, False, str(e)[:120]


def main() -> None:
    key = load_key()
    (ROOT / "05_sound_effects" / "sfx_cue_sheet.json").write_text(
        json.dumps({"project_id": "PRJ-PIKA-AIRWAYS", "style": "realistic_natural_documentary", "cues": CUES}, indent=2),
        encoding="utf-8",
    )
    print(f"Generating {len(CUES)} realistic ElevenLabs SFX & ambient assets...")
    ok = 0
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(call_sfx, key, c) for c in CUES]
        for fut in as_completed(futs):
            aid, success, msg = fut.result()
            if success:
                ok += 1
            print(f"  [{'OK' if success else 'FAIL'}] {aid} ({msg})")
    print(f"Done: {ok}/{len(CUES)} SFX assets ready.")


if __name__ == "__main__":
    main()
