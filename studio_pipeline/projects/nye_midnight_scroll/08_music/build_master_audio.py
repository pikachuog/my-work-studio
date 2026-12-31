"""Build realistic deep ElevenLabs SFX + cinematic acoustic score master for nye_midnight_scroll (42.0s).

- Generates all Foley, ambience, fireworks, and warm acoustic piano/strings stems via ElevenLabs /v1/sound-generation
- Mixes in 48 kHz / 24-bit stereo with natural depth, genuine S04 silence beat (20.8-24.2s), and explosive 2027 finale
- Applies two-pass linear FFmpeg loudnorm to -14.0 LUFS, <= -1.0 dBTP
"""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent
STUDIO_DIR = PROJECT_DIR.parent.parent
EL_CLIENT = STUDIO_DIR / "04_voiceover" / "elevenlabs_client.py"
SFX_DIR = PROJECT_DIR / "05_sound_effects"
MUSIC_DIR = BASE_DIR
SFX_DIR.mkdir(parents=True, exist_ok=True)
MUSIC_DIR.mkdir(parents=True, exist_ok=True)

DURATION = 42.0

STEMS = [
    (
        SFX_DIR / "sfx_winter_wind_ambience.mp3",
        22.0,
        0.45,
        "Soft cold winter night rooftop breeze with very subtle distant city hum at midnight, peaceful atmospheric stereo field recording, no speech",
    ),
    (
        SFX_DIR / "sfx_mug_clink.mp3",
        1.8,
        0.55,
        "Two warm ceramic hot cocoa mugs gently placed onto a wooden bistro table outdoors, crisp realistic tactile foley",
    ),
    (
        SFX_DIR / "sfx_phone_clicks.mp3",
        3.5,
        0.55,
        "Subtle soft modern smartphone screen tap and scroll haptics with quiet muted notification vibration buzz, close realistic foley",
    ),
    (
        SFX_DIR / "sfx_footsteps_snow_wood.mp3",
        4.5,
        0.55,
        "Soft footsteps walking across a snow-dusted wooden rooftop balcony deck, realistic quiet winter foley",
    ),
    (
        SFX_DIR / "sfx_sliding_door.mp3",
        2.5,
        0.60,
        "Apartment glass patio sliding door rolling open smoothly on metal track with soft latch click, realistic foley",
    ),
    (
        SFX_DIR / "sfx_distant_fireworks.mp3",
        5.5,
        0.55,
        "Distant muffled New Year's Eve fireworks popping across a river in a winter city night, soft low booms and faint crackles",
    ),
    (
        SFX_DIR / "sfx_phone_powerdown.mp3",
        2.2,
        0.60,
        "Soft realistic smartphone low battery chime followed by a quiet descending power-off tone and clean silence, modern device sound",
    ),
    (
        SFX_DIR / "sfx_deep_heartbeat.mp3",
        2.6,
        0.65,
        "Single deep realistic cinematic slow heartbeat thump lub-dub with warm low-end sub resonance in quiet space",
    ),
    (
        SFX_DIR / "sfx_sparkler_sizzle.mp3",
        8.5,
        0.55,
        "Handheld New Year's Eve sparkler lighting with a crisp flare and bright continuous sizzling crackle, realistic close outdoor foley",
    ),
    (
        SFX_DIR / "sfx_nye_fireworks_finale.mp3",
        9.0,
        0.60,
        "Massive celebratory New Year's Eve midnight fireworks display over a city skyline, deep booming sub-bass explosions, whistling rockets, golden crackling shells, festive confetti pop, and warm distant joyful crowd cheering",
    ),
    (
        MUSIC_DIR / "music_piano_opening.mp3",
        20.0,
        0.50,
        "Intimate emotional solo acoustic grand piano with warm soft cello accompaniment, nostalgic bittersweet winter night atmosphere, slow gentle arpeggios, cinematic short film score, no drums, no vocals",
    ),
    (
        MUSIC_DIR / "music_orchestral_finale.mp3",
        17.0,
        0.55,
        "Uplifting emotional cinematic acoustic piano building with sweeping warm strings and cello into a joyful triumphant New Year's Eve celebration swell, heartwarming orchestral film score peak, no vocals",
    ),
]


def ensure_stems():
    for path, dur, inf, prompt in STEMS:
        if path.exists() and path.stat().st_size > 4000:
            print(f"  [cached] {path.name} ({path.stat().st_size} bytes)")
            continue
        print(f"  [ElevenLabs SFX] Generating {path.name} ({dur}s)...", flush=True)
        cmd = [
            sys.executable,
            str(EL_CLIENT),
            "sfx",
            "--prompt", prompt,
            "--duration", str(dur),
            "--influence", str(inf),
            "--out", str(path),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"ElevenLabs SFX failed for {path.name}: {res.stderr}\n{res.stdout}")
        print(f"    {res.stdout.strip()}", flush=True)


def build_mix():
    raw_mix = MUSIC_DIR / "_raw_mix_48k.wav"
    master_wav = MUSIC_DIR / "nye_midnight_scroll_master_audio.wav"

    inputs = [
        SFX_DIR / "sfx_winter_wind_ambience.mp3",  # 0
        SFX_DIR / "sfx_mug_clink.mp3",             # 1
        SFX_DIR / "sfx_phone_clicks.mp3",          # 2
        SFX_DIR / "sfx_footsteps_snow_wood.mp3",   # 3
        SFX_DIR / "sfx_sliding_door.mp3",          # 4
        SFX_DIR / "sfx_distant_fireworks.mp3",     # 5
        SFX_DIR / "sfx_phone_powerdown.mp3",       # 6
        SFX_DIR / "sfx_deep_heartbeat.mp3",        # 7
        SFX_DIR / "sfx_sparkler_sizzle.mp3",       # 8
        SFX_DIR / "sfx_nye_fireworks_finale.mp3",  # 9
        MUSIC_DIR / "music_piano_opening.mp3",     # 10
        MUSIC_DIR / "music_orchestral_finale.mp3", # 11
    ]

    cmd = ["ffmpeg", "-y", "-v", "warning"]
    for p in inputs:
        cmd += ["-i", str(p)]

    # Build rich 42.0s stereo mix with S04 silence beat (20.8-24.2s) and explosive S06 celebration!
    fc = ";".join([
        # 0: Continuous winter wind ambience looped to 42s, gently ducked during S04 silence beat
        "[0:a]aformat=sample_rates=48000:channel_layouts=stereo,aloop=loop=2:size=1056000,atrim=0:42,"
        "afade=t=in:st=0:d=1.2,afade=t=out:st=40.5:d=1.5,"
        "volume='if(between(t,20.8,24.4),0.04,0.22)':eval=frame[amb]",

        # 1: Ceramic mug clink at 0.7s
        "[1:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=0.55,adelay=700|700[mug]",

        # 2: Phone scroll clicks/haptics split across S01, S02, S03
        "[2:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit=4[ph1][ph2][ph3][ph4]",
        "[ph1]volume=0.38,adelay=2800|2800[p1]",
        "[ph2]volume=0.42,adelay=7400|7400[p2]",
        "[ph3]volume=0.40,adelay=11600|11600[p3]",
        "[ph4]volume=0.42,adelay=15400|15400[p4]",

        # 3: Snow-wood footsteps: Hero walk-out (0.4s), Friend leaving (15.0s), Hero & Friend sprinting (25.8s, 29.2s)
        "[3:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit=4[fs1][fs2][fs3][fs4]",
        "[fs1]atrim=0:3.0,volume=0.45,adelay=400|400[f1]",
        "[fs2]atrim=0:4.2,volume=0.52,adelay=15000|15000[f2]",
        "[fs3]atempo=1.45,atrim=0:3.0,volume=0.68,adelay=25800|25800[f3]",
        "[fs4]atempo=1.35,atrim=0:4.0,volume=0.68,adelay=29200|29200[f4]",

        # 4: Sliding glass door open/close (Friend leaves 17.8s, Hero opens 27.6s)
        "[4:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit=2[dr1][dr2]",
        "[dr1]volume=0.55,adelay=17800|17800[d1]",
        "[dr2]volume=0.72,adelay=27600|27600[d2]",

        # 5: Distant muffled test fireworks in S03 (14.1s)
        "[5:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=0.48,adelay=14100|14100[dfw]",

        # 6: Smartphone low-battery power-down tone at 20.1s (ends cleanly before silence beat)
        "[6:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:1.9,afade=t=out:st=1.5:d=0.4,volume=0.75,adelay=20100|20100[pdown]",

        # 7: Deep realistic heartbeat at 23.6s inside the silence beat!
        "[7:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=0.95,adelay=23600|23600[hb]",

        # 8: Handheld sparkler lighting & bright crackle (32.6s..41.5s)
        "[8:a]aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:st=0:d=0.2,afade=t=out:st=7.8:d=0.7,volume=0.52,adelay=32600|32600[spkl]",

        # 9: Massive 2027 NYE fireworks display + booms + distant crowd cheers (33.9s..42.0s)
        "[9:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:8.2,afade=t=in:st=0:d=0.15,afade=t=out:st=6.8:d=1.4,volume=1.18,adelay=33900|33900[fwfin]",

        # 10: Opening warm acoustic piano + cello (0.0..19.9s, hard fade out before S04 silence!)
        "[10:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:19.9,afade=t=in:st=0:d=0.8,afade=t=out:st=18.2:d=1.7,volume=0.62[m1]",

        # 11: Sweeping emotional orchestral piano/strings finale (25.6..42.0s, peaking at 34.0s!)
        "[11:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:16.4,afade=t=in:st=0:d=1.4,afade=t=out:st=14.6:d=1.8,volume=0.86,adelay=25600|25600[m2]",

        # Mix all 16 streams cleanly
        "[amb][mug][p1][p2][p3][p4][f1][f2][f3][f4][d1][d2][dfw][pdown][hb][spkl][fwfin][m1][m2]"
        "amix=inputs=19:duration=first:dropout_transition=0:normalize=0,"
        "atrim=0:42.0,alimiter=limit=0.95[mixout]",
    ])

    cmd += [
        "-filter_complex", fc,
        "-map", "[mixout]",
        "-c:a", "pcm_s24le", "-ar", "48000", "-ac", "2",
        str(raw_mix),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg mix failed:\n{res.stderr}")
    print(f"Built raw stereo mix -> {raw_mix}")

    # Two-pass linear loudnorm to -14.0 LUFS, <= -1.0 dBTP
    p1 = subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(raw_mix),
            "-af", "loudnorm=I=-14.0:TP=-1.0:LRA=11:print_format=json",
            "-f", "null", "-",
        ],
        capture_output=True, text=True,
    )
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p1.stderr, re.S)
    if not m:
        raise RuntimeError(f"Could not parse loudnorm pass 1 JSON:\n{p1.stderr[-800:]}")
    stats = json.loads(m.group(0))
    print(f"Loudnorm pass 1: input_i={stats['input_i']} LUFS, input_tp={stats['input_tp']} dBTP")

    ln_filter = (
        f"loudnorm=I=-14.0:TP=-1.0:LRA=11:linear=true:"
        f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
        f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']}"
    )
    p2 = subprocess.run(
        [
            "ffmpeg", "-y", "-v", "warning", "-i", str(raw_mix),
            "-af", ln_filter,
            "-c:a", "pcm_s24le", "-ar", "48000", "-ac", "2",
            str(master_wav),
        ],
        capture_output=True, text=True,
    )
    if p2.returncode != 0:
        raise RuntimeError(f"Loudnorm pass 2 failed:\n{p2.stderr}")
    try:
        raw_mix.unlink()
    except OSError:
        pass
    print(f"MASTER AUDIO READY -> {master_wav} ({master_wav.stat().st_size / 1048576:.2f} MB)")


if __name__ == "__main__":
    print("=== Step 1: Generating Realistic ElevenLabs SFX & Music Stems ===")
    ensure_stems()
    print("=== Step 2: Mixing & Two-Pass Linear Loudnorm (-14.0 LUFS) ===")
    build_mix()
