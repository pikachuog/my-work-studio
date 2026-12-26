import json
import math
import subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"c:\Users\hp\Desktop\My stuff\Work\My Work Studio\studio_pipeline")
FRAMES_DIR = ROOT / "09_video_generation" / "frames"
RAW_CLIPS_DIR = ROOT / "09_video_generation" / "video_clips"
CLEAN_CLIPS_DIR = ROOT / "10_lipsync_vfx_cleanup" / "cleaned_clips"
EXPORTS_DIR = ROOT / "11_editor_assembly" / "exports"
VO_DIR = ROOT / "04_voiceover" / "audio_vo"
MUS_DIR = ROOT / "08_music" / "audio_music"
SFX_DIR = ROOT / "05_sound_effects" / "audio_sfx"

for d in (RAW_CLIPS_DIR, CLEAN_CLIPS_DIR, EXPORTS_DIR):
    d.mkdir(parents=True, exist_ok=True)

W, H, FPS, SR = 1080, 1920, 30, 48000

sched = json.loads((ROOT / "08_music/_scene_schedule.json").read_text(encoding="utf-8"))
TOTAL_SEC = sched["total_sec"]
SCENES = sched["scenes"]
VO_LIST = sched["vo"]

# Helper to load Windows crisp sans-serif fonts
def load_font(size: int, bold: bool = False):
    candidates = (
        ["C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"]
        if bold else
        ["C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"]
    )
    for c in candidates:
        if Path(c).exists():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()

def load_wav_f32(path: Path, target_ch: int = 2) -> np.ndarray:
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(path),
        "-f", "f32le", "-ar", str(SR), "-ac", str(target_ch), "pipe:1"
    ])
    arr = np.frombuffer(raw, dtype=np.float32)
    return arr.reshape(-1, target_ch).copy() if target_ch > 1 else arr.copy()

def write_wav_24(path: Path, arr: np.ndarray, sr: int = SR):
    data = np.asarray(arr, dtype=np.float32)
    ch = 1 if data.ndim == 1 else data.shape[1]
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-f", "f32le", "-ar", str(sr), "-ac", str(ch), "-i", "pipe:0",
        "-c:a", "pcm_s24le", str(path)
    ], input=data.tobytes(), check=True)

def place_audio(buf: np.ndarray, clip: np.ndarray, start_s: float, gain_db: float = 0.0, loop_len_s: float = None, fade_in_s: float = 0.0, fade_out_s: float = 0.0):
    gain = 10.0 ** (gain_db / 20.0)
    src = clip * gain
    if src.ndim == 1:
        src = np.stack([src, src], axis=1)
    if loop_len_s is not None:
        need = int(round(loop_len_s * SR))
        reps = math.ceil(need / len(src))
        src = np.tile(src, (reps, 1))[:need].copy()
    if fade_in_s > 0:
        fi = min(int(fade_in_s * SR), len(src) // 2)
        src[:fi] *= (np.linspace(0, 1, fi) ** 1.4)[:, None]
    if fade_out_s > 0:
        fo = min(int(fade_out_s * SR), len(src) // 2)
        src[-fo:] *= (np.linspace(1, 0, fo) ** 1.8)[:, None]
    s0 = max(0, int(round(start_s * SR)))
    s1 = min(len(buf), s0 + len(src))
    if s1 > s0:
        buf[s0:s1] += src[:s1 - s0]

# --- 1. Build Precision Master 3-Layer Audio Mix ---
N = int(round(TOTAL_SEC * SR))
vo_bus  = np.zeros((N, 2), dtype=np.float32)
amb_bus = np.zeros((N, 2), dtype=np.float32)
sfx_bus = np.zeros((N, 2), dtype=np.float32)
mus_bus = np.zeros((N, 2), dtype=np.float32)

# Voiceover track (centered mono -> dual)
vo_active = np.zeros(N, dtype=np.float32)
for v in VO_LIST:
    w = load_wav_f32(VO_DIR / f"{v['vo_id']}.wav", target_ch=1)
    place_audio(vo_bus, w, v["start_sec"], gain_db=0.0)
    s0 = max(0, int(round(v["start_sec"] * SR)))
    s1 = min(N, s0 + len(w))
    vo_active[s0:s1] = 1.0

# Smooth ducking envelope (~150ms down, ~450ms release)
duck_env = np.ones(N, dtype=np.float32)
alpha_atk = math.exp(-1.0 / (0.12 * SR))
alpha_rel = math.exp(-1.0 / (0.42 * SR))
cur_val = 0.0
step = 64  # fast block envelope
for i in range(0, N, step):
    tgt = float(np.max(vo_active[i:i+step]))
    a = alpha_atk ** step if tgt > cur_val else alpha_rel ** step
    cur_val = a * cur_val + (1.0 - a) * tgt
    duck_env[i:i+step] = 1.0 - 0.56 * cur_val  # ~ -7 dB smooth duck under speech

# Layer 1 Ambient Beds (continuous under every scene, zero dry VO!)
amb_bed_room  = load_wav_f32(SFX_DIR / "AMB-BEDROOM-001.wav", target_ch=2)
amb_bed_lab   = load_wav_f32(SFX_DIR / "AMB-LAB-001.wav", target_ch=2)
amb_bed_dream = load_wav_f32(SFX_DIR / "AMB-DREAM-001.wav", target_ch=2)

sc_map = {s["scene_id"]: s for s in SCENES}
place_audio(amb_bus, amb_bed_room,  sc_map["SC-01"]["start_sec"], gain_db=-12.0, loop_len_s=sc_map["SC-01"]["duration_sec"] + 0.6, fade_in_s=0.6, fade_out_s=0.8)
place_audio(amb_bus, amb_bed_lab,   sc_map["SC-02"]["start_sec"] - 0.2, gain_db=-14.0, loop_len_s=sc_map["SC-02"]["duration_sec"] + 0.6, fade_in_s=0.7, fade_out_s=0.7)
place_audio(amb_bus, amb_bed_dream, sc_map["SC-03"]["start_sec"] - 0.2, gain_db=-13.0, loop_len_s=sc_map["SC-03"]["duration_sec"] + 0.6, fade_in_s=0.7, fade_out_s=0.8)
place_audio(amb_bus, amb_bed_room,  sc_map["SC-04"]["start_sec"] - 0.2, gain_db=-12.5, loop_len_s=sc_map["SC-04"]["duration_sec"] + sc_map["SC-05"]["duration_sec"] + 0.2, fade_in_s=0.8, fade_out_s=2.4)

# Layer 2 Restrained SFX & Foley (exact scene-transition & visual cues — zero clutter!)
sfx_wake    = load_wav_f32(SFX_DIR / "HUD-WAKE-TICK-001.wav", target_ch=2)
sfx_tick    = load_wav_f32(SFX_DIR / "HUD-SCAN-TICK-001.wav", target_ch=2)
sfx_sweep   = load_wav_f32(SFX_DIR / "TRANS-SWEEP-001.wav", target_ch=2)
sfx_lock    = load_wav_f32(SFX_DIR / "FOLEY-LOCK-001.wav", target_ch=2)
sfx_shimmer = load_wav_f32(SFX_DIR / "SFX-DREAM-SHIMMER-001.wav", target_ch=2)

sfx_events = [
    ("HUD-WAKE-TICK-001",     sfx_wake,    0.35, -14.0, "SC-01 phone wake tick"),
    ("HUD-WAKE-TICK-001",     sfx_wake,    sc_map["SC-01"]["start_sec"] + 5.75, -16.0, "SC-01 play hover tick"),
    ("TRANS-SWEEP-001",       sfx_sweep,   sc_map["SC-02"]["start_sec"] - 0.35, -16.0, "SC-01->SC-02 scale shift"),
    ("HUD-SCAN-TICK-001",     sfx_tick,    sc_map["SC-02"]["start_sec"] + 3.20, -17.0, "SC-02 fMRI icon 1"),
    ("HUD-SCAN-TICK-001",     sfx_tick,    sc_map["SC-02"]["start_sec"] + 4.10, -18.0, "SC-02 fMRI icon 2"),
    ("HUD-SCAN-TICK-001",     sfx_tick,    sc_map["SC-02"]["start_sec"] + 5.05, -18.0, "SC-02 fMRI icon 3"),
    ("TRANS-SWEEP-001",       sfx_sweep,   sc_map["SC-03"]["start_sec"] - 0.30, -16.5, "SC-02->SC-03 dream shift"),
    ("SFX-DREAM-SHIMMER-001", sfx_shimmer, sc_map["SC-03"]["start_sec"] + 6.90, -14.0, "SC-03 AI face resolve"),
    ("TRANS-SWEEP-001",       sfx_sweep,   sc_map["SC-04"]["start_sec"] - 0.30, -18.0, "SC-03->SC-04 bedroom return"),
    ("FOLEY-LOCK-001",        sfx_lock,    sc_map["SC-04"]["start_sec"] + 12.1, -13.0, "SC-04 AI card overwrite lock"),
    ("HUD-WAKE-TICK-001",     sfx_wake,    sc_map["SC-05"]["start_sec"] + 1.05, -19.0, "SC-05 quiet tap cue"),
]
for name, clip, t_s, gdb, note in sfx_events:
    place_audio(sfx_bus, clip, t_s, gain_db=gdb)

# Layer 3 Subtle Original Music (ducked under VO, smooth 3.2s outro taper already baked in)
mus_raw = load_wav_f32(MUS_DIR / "MUS-DREAM-001.wav", target_ch=2)
mlen = min(len(mus_raw), N)
mus_bus[:mlen] = mus_raw[:mlen] * (duck_env[:mlen, None]) * 0.90

# Combine & normalize master mix cleanly to -14 LUFS / -1.0 dBTP
raw_mix = vo_bus + amb_bus + sfx_bus + mus_bus
raw_mix_path = EXPORTS_DIR / "_master_mix_raw.wav"
master_mix_path = EXPORTS_DIR / "PRJ-001_master_audio.wav"
write_wav_24(raw_mix_path, raw_mix)
subprocess.run([
    "ffmpeg", "-y", "-v", "error", "-i", str(raw_mix_path),
    "-af", "loudnorm=I=-14:TP=-1.0:LRA=8",
    "-ar", str(SR), "-c:a", "pcm_s24le", str(master_mix_path)
], check=True)
raw_mix_path.unlink(missing_ok=True)
print(f"MIXED MASTER AUDIO: {master_mix_path.name} ({TOTAL_SEC:.3f}s)")

# --- 2. Shot Definitions (10 shots spanning 5 scenes, matched to VO schedule!) ---
shots_spec = [
    ("SH-01-01", "SC-01", 0.0, 5.65, "push_in",   "07:00  ·  LAST NIGHT", None),
    ("SH-01-02", "SC-01", 5.65, sc_map["SC-01"]["end_sec"], "push_in_soft", None, "14:02 DREAM REPLAY"),
    ("SH-02-01", "SC-02", sc_map["SC-02"]["start_sec"], sc_map["SC-02"]["start_sec"] + 8.30, "push_in", "fMRI SLEEP DECODING", None),
    ("SH-02-02", "SC-02", sc_map["SC-02"]["start_sec"] + 8.30, sc_map["SC-02"]["end_sec"], "pan_down", "SIGNAL  →  RECONSTRUCTION", None),
    ("SH-03-01", "SC-03", sc_map["SC-03"]["start_sec"], sc_map["SC-03"]["start_sec"] + 7.25, "push_in", "NOISY ESTIMATES", None),
    ("SH-03-02", "SC-03", sc_map["SC-03"]["start_sec"] + 7.25, sc_map["SC-03"]["end_sec"], "push_in_soft", "AI-FILLED GEOMETRY", None),
    ("SH-04-01", "SC-04", sc_map["SC-04"]["start_sec"], sc_map["SC-04"]["start_sec"] + 7.75, "pan_up", "FRAGILE RECALL", None),
    ("SH-04-02", "SC-04", sc_map["SC-04"]["start_sec"] + 7.75, sc_map["SC-04"]["end_sec"], "push_in_soft", "MEMORY RECONSOLIDATION", None),
    ("SH-05-01", "SC-05", sc_map["SC-05"]["start_sec"], sc_map["SC-05"]["start_sec"] + 4.35, "push_in", None, None),
    ("SH-05-02", "SC-05", sc_map["SC-05"]["start_sec"] + 4.35, sc_map["SC-05"]["end_sec"], "pull_out", None, "Which version came from you?"),
]

# Helper: build subtle transparent editorial badge overlay PNG (strictly inside 9:16 safe margins!)
def build_overlay_png(out_png: Path, top_tag: str = None, center_title: str = None):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    if top_tag:
        f_tag = load_font(30, bold=True)
        bbox = draw.textbbox((0, 0), top_tag, font=f_tag)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        px, py = 26, 13
        x0 = (W - (tw + 2 * px)) // 2
        y0 = 250  # safely below 12% top UI zone (230px)
        draw.rounded_rectangle((x0, y0, x0 + tw + 2 * px, y0 + th + 2 * py + 4),
                               radius=24, fill=(15, 23, 42, 185), outline=(56, 189, 248, 120), width=2)
        draw.text((x0 + px, y0 + py - 2), top_tag, font=f_tag, fill=(248, 250, 252, 235))
    if center_title:
        f_ttl = load_font(56, bold=True)
        # Wrap gracefully
        words = center_title.split()
        lines, cur = [], ""
        for w in words:
            test = (cur + " " + w).strip()
            if draw.textbbox((0, 0), test, font=f_ttl)[2] <= 780:
                cur = test
            else:
                lines.append(cur); cur = w
        if cur: lines.append(cur)
        y = 390 if "Which version" in center_title else 1400
        for ln in lines:
            bb = draw.textbbox((0, 0), ln, font=f_ttl)
            tw, th = bb[2] - bb[0], bb[3] - bb[1]
            tx = (W - tw) // 2
            # Subtle soft drop shadow for clean legibility
            draw.text((tx + 2, y + 3), ln, font=f_ttl, fill=(7, 12, 23, 180))
            draw.text((tx, y), ln, font=f_ttl, fill=(248, 250, 252, 240))
            y += th + 18
    img.save(out_png)

# --- 3. Render Raw Shot Clips (+0.5s handles) & Cleaned Polished Shot Clips ---
def render_motion_clip(src_png: Path, dst_mp4: Path, dur: float, move: str, overlay_png: Path = None, fade_in: float = 0.0, fade_out: float = 0.0):
    frames = max(1, int(round(dur * FPS)))
    if move == "push_in":
        zp = f"zoompan=z='min(1.0+0.075*(on/{frames}),1.08)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps={FPS}"
    elif move == "push_in_soft":
        zp = f"zoompan=z='min(1.0+0.045*(on/{frames}),1.05)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps={FPS}"
    elif move == "pull_out":
        zp = f"zoompan=z='max(1.08-0.075*(on/{frames}),1.0)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps={FPS}"
    elif move == "pan_down":
        zp = f"zoompan=z='1.06':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*(on/{frames})':d={frames}:s={W}x{H}:fps={FPS}"
    elif move == "pan_up":
        zp = f"zoompan=z='1.06':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*(1-on/{frames})':d={frames}:s={W}x{H}:fps={FPS}"
    else:
        zp = f"zoompan=z='1.03':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps={FPS}"

    fade_parts = []
    if fade_in > 0:
        fade_parts.append(f"fade=t=in:st=0:d={fade_in:.2f}")
    if fade_out > 0:
        fade_parts.append(f"fade=t=out:st={max(0.0, dur - fade_out):.2f}:d={fade_out:.2f}")
    fade_str = ("," + ",".join(fade_parts)) if fade_parts else ""

    if overlay_png:
        fc = f"[0:v]scale=1240:2204:force_original_aspect_ratio=increase,crop=1240:2204,{zp},format=rgba[bg];[1:v]format=rgba,fade=t=in:st=0.25:d=0.45:alpha=1[ov];[bg][ov]overlay=0:0:format=auto,format=yuv420p{fade_str}[v]"
        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(src_png),
            "-loop", "1", "-t", f"{dur:.3f}", "-r", str(FPS), "-i", str(overlay_png),
            "-filter_complex", fc, "-map", "[v]",
            "-t", f"{dur:.3f}", "-r", str(FPS),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
            str(dst_mp4)
        ]
    else:
        fc = f"scale=1240:2204:force_original_aspect_ratio=increase,crop=1240:2204,{zp},format=yuv420p{fade_str}"
        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(src_png),
            "-vf", fc,
            "-t", f"{dur:.3f}", "-r", str(FPS),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
            str(dst_mp4)
        ]
    subprocess.run(cmd, check=True)

tmp_ov_dir = CLEAN_CLIPS_DIR / "_overlays"
tmp_ov_dir.mkdir(exist_ok=True)

for idx, (sh_id, sc_id, st, en, move, top_tag, center_title) in enumerate(shots_spec):
    dur = round(en - st, 3)
    src_png = FRAMES_DIR / f"{sh_id}.png"
    raw_mp4 = RAW_CLIPS_DIR / f"{sh_id}.mp4"
    clean_mp4 = CLEAN_CLIPS_DIR / f"{sh_id}_clean.mp4"
    # Stage 8: raw clip with +0.5s trim handle (resume if valid clip already exists)
    if not (raw_mp4.exists() and raw_mp4.stat().st_size > 100000):
        render_motion_clip(src_png, raw_mp4, dur + 0.5, move, overlay_png=None)
    # Stage 9: cleaned/polished exact-length clip with subtle editorial safe-margin overlay + gentle fades
    ov_png = None
    if top_tag or center_title:
        ov_png = tmp_ov_dir / f"{sh_id}_ov.png"
        build_overlay_png(ov_png, top_tag=top_tag, center_title=center_title)
    fi = 0.45 if idx == 0 else 0.18
    fo = 2.60 if idx == len(shots_spec) - 1 else 0.18
    render_motion_clip(src_png, clean_mp4, dur, move, overlay_png=ov_png, fade_in=fi, fade_out=fo)
    print(f"RENDERED {sh_id}: raw={dur+0.5:.2f}s | clean={dur:.2f}s")

# --- 4. Render 5 Individual Scene-by-Scene MP4 Videos (with exact sliced mixed audio!) ---
scene_names = {
    "SC-01": "SC-01_hook.mp4",
    "SC-02": "SC-02_real_science.mp4",
    "SC-03": "SC-03_dream_replay.mp4",
    "SC-04": "SC-04_memory_rewrite.mp4",
    "SC-05": "SC-05_outro_twist.mp4",
}

scene_outputs = []
for sc in SCENES:
    sid = sc["scene_id"]
    out_mp4 = EXPORTS_DIR / scene_names[sid]
    sc_shots = [CLEAN_CLIPS_DIR / f"{sh[0]}_clean.mp4" for sh in shots_spec if sh[1] == sid]
    concat_txt = EXPORTS_DIR / f"_{sid}_concat.txt"
    concat_txt.write_text("\n".join([f"file '{p.as_posix()}'" for p in sc_shots]), encoding="utf-8")
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-ss", f"{sc['start_sec']:.3f}", "-t", f"{sc['duration_sec']:.3f}", "-i", str(master_mix_path),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
        "-movflags", "+faststart", "-shortest",
        str(out_mp4)
    ], check=True)
    concat_txt.unlink(missing_ok=True)
    scene_outputs.append({"scene_id": sid, "file": str(out_mp4), "duration_sec": sc["duration_sec"]})
    print(f"SCENE READY: {out_mp4.name} ({sc['duration_sec']:.2f}s)")

# --- 5. Stitch Full Master Video ---
master_mp4 = EXPORTS_DIR / "PRJ-001_master.mp4"
all_concat = EXPORTS_DIR / "_master_concat.txt"
all_concat.write_text("\n".join([f"file '{(EXPORTS_DIR / scene_names[sc['scene_id']]).as_posix()}'" for sc in SCENES]), encoding="utf-8")
subprocess.run([
    "ffmpeg", "-y", "-v", "error",
    "-f", "concat", "-safe", "0", "-i", str(all_concat),
    "-i", str(master_mix_path),
    "-map", "0:v:0", "-map", "1:a:0",
    "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
    "-movflags", "+faststart", "-shortest",
    str(master_mp4)
], check=True)
all_concat.unlink(missing_ok=True)
print(f"MASTER READY: {master_mp4.name} ({TOTAL_SEC:.2f}s)")

# Save summary JSON for manifest syncing
summary = {
    "total_sec": TOTAL_SEC,
    "scenes": scene_outputs,
    "master": str(master_mp4),
    "shots": [
        {"shot_id": sh[0], "scene_id": sh[1], "start_sec": round(sh[2], 3), "end_sec": round(sh[3], 3), "duration_sec": round(sh[3]-sh[2], 3), "move": sh[4], "overlay_top": sh[5], "overlay_center": sh[6]}
        for sh in shots_spec
    ],
    "sfx_events": [{"asset_id": e[0], "start_sec": round(e[2], 3), "gain_db": e[3], "note": e[4]} for e in sfx_events]
}
(EXPORTS_DIR / "_render_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
print("ALL RENDERS COMPLETE!")
