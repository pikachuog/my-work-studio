"""
Quantitative & Visual QA Audit for 'Smarter Than the Beach' Master MP4
Checks format, color tags, loudness, silence, black/freeze frames, luminance, and builds 12-frame contact sheet.
"""
import json
import subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

PROJ = Path(__file__).resolve().parent
MP4 = PROJ / "smarter_than_the_beach_60fps_MASTER.mp4"
QA_DIR = PROJ / "qa"
QA_DIR.mkdir(exist_ok=True)
REPORT = {}

# 1. ffprobe stream & container metadata
probe = json.loads(subprocess.check_output([
    "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(MP4)
], text=True))
v = next(s for s in probe["streams"] if s["codec_type"] == "video")
a = next(s for s in probe["streams"] if s["codec_type"] == "audio")
REPORT["format"] = {
    "duration_sec": float(probe["format"]["duration"]),
    "size_bytes": int(probe["format"]["size"]),
    "video_codec": v.get("codec_name"),
    "codec_tag": v.get("codec_tag_string"),
    "width": v.get("width"),
    "height": v.get("height"),
    "pix_fmt": v.get("pix_fmt"),
    "r_frame_rate": v.get("r_frame_rate"),
    "nb_frames": int(v.get("nb_frames", 0)),
    "color_space": v.get("color_space"),
    "color_primaries": v.get("color_primaries"),
    "color_transfer": v.get("color_transfer"),
    "color_range": v.get("color_range"),
    "audio_codec": a.get("codec_name"),
    "sample_rate": int(a.get("sample_rate", 0)),
    "channels": a.get("channels"),
}

# 2. Loudness (ebur128)
eb = subprocess.run([
    "ffmpeg", "-i", str(MP4), "-af", "ebur128=peak=true", "-f", "null", "-"
], capture_output=True, text=True).stderr
i_val, lra_val, tp_val = None, None, None
lines = eb.splitlines()
for idx, ln in enumerate(lines):
    s = ln.strip()
    if s.startswith("I:") and "LUFS" in s:
        i_val = s
    elif s.startswith("LRA:") and "LU" in s:
        lra_val = s
    elif s.startswith("Peak:") and "dBFS" in s:
        tp_val = s
REPORT["loudness"] = {"integrated": i_val, "lra": lra_val, "true_peak": tp_val}

# 3. silence / black / freeze checks
sil = subprocess.run([
    "ffmpeg", "-i", str(MP4), "-af", "silencedetect=n=-35dB:d=0.35", "-f", "null", "-"
], capture_output=True, text=True).stderr
blk = subprocess.run([
    "ffmpeg", "-i", str(MP4), "-vf", "blackdetect=d=0.08:pix_th=0.10", "-f", "null", "-"
], capture_output=True, text=True).stderr
frz = subprocess.run([
    "ffmpeg", "-i", str(MP4), "-vf", "freezedetect=n=-60dB:d=0.45", "-f", "null", "-"
], capture_output=True, text=True).stderr
REPORT["flags"] = {
    "silences_gt_035s": [l.strip() for l in sil.splitlines() if "silence_" in l],
    "black_frames": [l.strip() for l in blk.splitlines() if "black_start" in l],
    "freezes_gt_045s": [l.strip() for l in frz.splitlines() if "freeze_" in l],
}

# 4. Extract 12 evenly spaced decoded frames + compute mean luminance (target 140-170 daylight!)
times = [0.05, 0.45, 0.85, 1.25, 1.62, 1.98, 2.45, 2.70, 3.15, 3.65, 4.24, 4.72]
lums = []
tiles = []
for i, ts in enumerate(times):
    png = QA_DIR / f"f_{i:02d}.png"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.3f}", "-i", str(MP4),
        "-frames:v", "1", str(png)
    ], check=True)
    im = Image.open(png).convert("RGB")
    arr = np.asarray(im, dtype=np.float32)
    lum = float(np.mean(0.2126 * arr[:, :, 0] + 0.7152 * arr[:, :, 1] + 0.0722 * arr[:, :, 2]))
    lums.append(round(lum, 1))
    tw, th = 270, 480
    tile = im.resize((tw, th), Image.Resampling.LANCZOS)
    dr = ImageDraw.Draw(tile)
    dr.rectangle((6, 6, 118, 34), fill=(21, 23, 28, 210))
    dr.text((12, 12), f"t={ts:.2f}s L={lum:.0f}", fill=(248, 250, 252))
    tiles.append(tile)

# Build 4x3 contact sheet
sheet = Image.new("RGB", (4 * 270, 3 * 480), (21, 23, 28))
for idx, tile in enumerate(tiles):
    r, c = divmod(idx, 4)
    sheet.paste(tile, (c * 270, r * 480))
sheet_path = QA_DIR / "final_contact_sheet.jpg"
sheet.save(sheet_path, quality=92)
REPORT["luminance"] = {"per_frame": lums, "mean": round(float(np.mean(lums)), 1)}
REPORT["contact_sheet"] = str(sheet_path)

# Clean individual f_XX.png? Keep only sheet + key close-ups for easy inspection
for i in range(len(times)):
    (QA_DIR / f"f_{i:02d}.png").unlink(missing_ok=True)

# 5. Quick onset/transient density estimate on audio
SR = 48000
raw = subprocess.check_output([
    "ffmpeg", "-v", "error", "-i", str(MP4), "-f", "f32le", "-ar", str(SR), "-ac", "1", "pipe:1"
])
au = np.frombuffer(raw, dtype=np.float32)
hop = int(0.010 * SR)
env = np.array([np.sqrt(np.mean(au[i:i + hop] ** 2)) for i in range(0, len(au) - hop, hop)])
diff = np.maximum(0.0, np.diff(env))
thr = float(np.median(diff) * 4.5 + np.std(diff) * 0.65)
peaks = []
last = -12
for idx, val in enumerate(diff):
    if val > thr and (idx - last) >= 10:  # >= 100ms apart
        peaks.append(round(idx * 0.010, 2))
        last = idx
REPORT["audio_transients"] = {
    "count": len(peaks),
    "transients_per_sec": round(len(peaks) / REPORT["format"]["duration_sec"], 2),
    "timestamps_sec": peaks,
}

out_json = QA_DIR / "final_qa_report.json"
out_json.write_text(json.dumps(REPORT, indent=2), encoding="utf-8")
print(json.dumps(REPORT, indent=2))
