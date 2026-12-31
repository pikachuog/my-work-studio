"""Build mastered 48kHz/24-bit stereo audio for `nye_resolution_race` (42.0s).
- Calm crisp ElevenLabs Liam VO (vo_03 gently paced at atempo=1.12 to finish cleanly before 21.0s silence beat)
- Realistic ElevenLabs Foley & SFX (confetti cannon, barbell clank & crash, rainstorm & thunder,
  alarm clock, couch flop, wooden block stacking, massive NYE midnight fireworks + crowd cheer)
- Organic felt-piano & plucked-bass underscore carved < 2.2 kHz, ducked -9 dB under VO,
  with HARD TOTAL DROPOUT during S04 silence beat (21.0–24.8s)!
- Two-pass linear FFmpeg loudnorm mastered to -14.0 LUFS, <= -1.0 dBTP.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
VO_DIR = PROJECT_DIR / "04_voiceover"
SFX_DIR = PROJECT_DIR / "05_sound_effects"
BGM_DIR = PROJECT_DIR / "08_music"

RAW_MIX = BGM_DIR / "raw_mix_48k.wav"
MASTER_WAV = BGM_DIR / "nye_resolution_race_master_audio.wav"
DURATION = 42.0


def run_ffmpeg(cmd, capture=False):
    res = subprocess.run(cmd, capture_output=capture, text=True)
    if res.returncode != 0:
        print("FFMPEG FAILED:", " ".join(cmd), file=sys.stderr)
        if capture:
            print(res.stderr, file=sys.stderr)
        raise RuntimeError(f"FFmpeg exit {res.returncode}")
    return res.stderr if capture else ""


def main():
    # Inputs:
    # 0: vo_01 (0.30s)
    # 1: vo_02 (6.10s)
    # 2: vo_03 (13.15s, atempo=1.12 -> ends ~20.61s)
    # 3: vo_05 (25.30s)
    # 4: vo_06 (34.70s)
    # 5: sfx_confetti_pop (0.15s & 34.60s)
    # 6: sfx_barbell_clank (6.50s)
    # 7: sfx_barbell_crash (14.25s)
    # 8: sfx_rain_thunder (13.00s..20.90s)
    # 9: sfx_alarm_clock (13.10s)
    # 10: sfx_couch_flop (15.10s)
    # 11: sfx_block_stack (25.40s & 29.20s)
    # 12: sfx_fireworks_nye (34.65s)
    # 13: bgm_felt_piano_a (0.00s..20.95s, hard dropout at 21.0s!)
    # 14: bgm_felt_piano_finale (24.85s..42.00s)
    inputs = [
        VO_DIR / "vo_01.mp3",            # 0
        VO_DIR / "vo_02.mp3",            # 1
        VO_DIR / "vo_03.mp3",            # 2
        VO_DIR / "vo_05.mp3",            # 3
        VO_DIR / "vo_06.mp3",            # 4
        SFX_DIR / "sfx_confetti_pop.mp3",# 5
        SFX_DIR / "sfx_barbell_clank.mp3",# 6
        SFX_DIR / "sfx_barbell_crash.mp3",# 7
        SFX_DIR / "sfx_rain_thunder.mp3",# 8
        SFX_DIR / "sfx_alarm_clock.mp3", # 9
        SFX_DIR / "sfx_couch_flop.mp3",  # 10
        SFX_DIR / "sfx_block_stack.mp3", # 11
        SFX_DIR / "sfx_fireworks_nye.mp3",# 12
        BGM_DIR / "bgm_felt_piano_a.mp3",# 13
        BGM_DIR / "bgm_felt_piano_finale.mp3",# 14
    ]
    for p in inputs:
        if not p.exists():
            raise FileNotFoundError(f"Missing audio asset: {p}")

    # Ducking volume expression for BGM: -9 dB (0.355) under active VO windows, 1.0 otherwise, 0.0 during S04 (21.0..24.8s)
    duck_expr = (
        "if(between(t,20.95,24.80),0.0,"
        "if(between(t,0.20,3.80)+between(t,6.00,12.00)+between(t,13.05,20.75)+between(t,25.20,32.70)+between(t,34.60,39.50),0.36,1.0))"
    )

    fc = ";".join([
        # VO bus (crisp dry close-mic EQ: highpass 80Hz, gentle presence lift +2dB @ 3.2kHz)
        "[0:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=80,equalizer=f=3200:t=q:w=1.2:g=2,adelay=300|300[v1]",
        "[1:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=80,equalizer=f=3200:t=q:w=1.2:g=2,adelay=6100|6100[v2]",
        "[2:a]aformat=sample_rates=48000:channel_layouts=stereo,atempo=1.12,highpass=f=80,equalizer=f=3200:t=q:w=1.2:g=2,adelay=13150|13150[v3]",
        "[3:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=80,equalizer=f=3200:t=q:w=1.2:g=2,adelay=25300|25300[v5]",
        "[4:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=80,equalizer=f=3200:t=q:w=1.2:g=2,adelay=34700|34700[v6]",
        "[v1][v2][v3][v5][v6]amix=inputs=5:duration=longest:normalize=0,volume=1.18[vo_bus]",

        # SFX bus (grounded realistic levels, zero bleed into S04 21.0..24.8s!)
        "[5:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit=2[cf1_in][cf2_in]",
        "[cf1_in]volume=0.38,adelay=150|150[s_cf1]",
        "[cf2_in]volume=0.48,adelay=34550|34550[s_cf2]",
        "[6:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=0.32,adelay=6500|6500[s_clank]",
        "[7:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=0.58,adelay=14250|14250[s_crash]",
        "[8:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:7.85,afade=t=in:st=0:d=0.35,afade=t=out:st=7.35:d=0.50,volume=0.22,adelay=13000|13000[s_rain]",
        "[9:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=0.30,adelay=13100|13100[s_alarm]",
        "[10:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=0.46,adelay=15100|15100[s_couch]",
        "[11:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit=2[blk1_in][blk2_in]",
        "[blk1_in]volume=0.42,adelay=25400|25400[s_blk1]",
        "[blk2_in]volume=0.36,adelay=29200|29200[s_blk2]",
        "[12:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:7.35,afade=t=out:st=6.55:d=0.80,volume=0.52,adelay=34650|34650[s_fw]",
        "[s_cf1][s_cf2][s_clank][s_crash][s_rain][s_alarm][s_couch][s_blk1][s_blk2][s_fw]amix=inputs=10:duration=longest:normalize=0[sfx_bus]",

        # BGM bus (low-pass carved < 2.2kHz, ducked -9 dB under VO, HARD TOTAL DROPOUT in S04 20.95..24.80s!)
        "[13:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:20.95,afade=t=in:st=0:d=0.3,afade=t=out:st=20.75:d=0.20[bgm1]",
        "[14:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:17.15,afade=t=in:st=0:d=0.35,afade=t=out:st=16.25:d=0.90,adelay=24850|24850[bgm2]",
        f"[bgm1][bgm2]amix=inputs=2:duration=longest:normalize=0,lowpass=f=2200,volume=0.34,volume='{duck_expr}':eval=frame[bgm_bus]",

        # Combine all buses + exact 42.0s trim + hard silence gate in S04 (21.02..24.78s) for crisp comedic beat
        "[vo_bus][sfx_bus][bgm_bus]amix=inputs=3:duration=longest:normalize=0,atrim=0:42.0,apad=whole_dur=42.0,volume='if(between(t,21.02,24.78),0,1)':eval=frame[mix_out]",
    ])

    cmd = ["ffmpeg", "-y", "-v", "warning"]
    for p in inputs:
        cmd += ["-i", str(p)]
    cmd += ["-filter_complex", fc, "-map", "[mix_out]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le", str(RAW_MIX)]
    print("Building raw 48kHz/24-bit mix...", flush=True)
    run_ffmpeg(cmd)

    # Pass 1: Measure loudnorm stats
    print("Running two-pass linear loudnorm (Pass 1)...", flush=True)
    stderr1 = run_ffmpeg([
        "ffmpeg", "-y", "-i", str(RAW_MIX),
        "-af", "loudnorm=I=-14.0:TP=-1.0:LRA=11:print_format=json",
        "-f", "null", "-",
    ], capture=True)
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", stderr1, re.S)
    if not m:
        raise RuntimeError(f"Could not parse loudnorm Pass 1 JSON:\n{stderr1[-600:]}")
    stats = json.loads(m.group(0))
    print(f"  Pass 1 measured: I={stats['input_i']} LUFS, TP={stats['input_tp']} dBTP, LRA={stats['input_lra']}", flush=True)

    # Pass 2: Apply exact linear loudnorm -> 48kHz / 24-bit stereo WAV
    ln_filter = (
        f"loudnorm=I=-14.0:TP=-1.0:LRA=11:linear=true:"
        f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
        f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']}"
    )
    print("Applying linear loudnorm (Pass 2)...", flush=True)
    run_ffmpeg([
        "ffmpeg", "-y", "-v", "warning", "-i", str(RAW_MIX),
        "-af", ln_filter,
        "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le",
        str(MASTER_WAV),
    ])

    # Verify with ebur128
    ebur = run_ffmpeg([
        "ffmpeg", "-i", str(MASTER_WAV),
        "-af", "ebur128=peak=true", "-f", "null", "-",
    ], capture=True)
    summary_idx = ebur.rfind("Summary:")
    print("\n=== MASTER AUDIO EBUR128 VERIFICATION ===")
    print(ebur[summary_idx:].strip() if summary_idx != -1 else ebur[-500:], flush=True)
    print(f"Saved master audio -> {MASTER_WAV} ({MASTER_WAV.stat().st_size / 1048576:.2f} MB)", flush=True)


if __name__ == "__main__":
    main()
