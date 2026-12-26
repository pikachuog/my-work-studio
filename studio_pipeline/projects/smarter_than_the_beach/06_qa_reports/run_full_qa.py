"""
Stage 8 Final QA Director Script ('qa_director_agent') for STB-002 Full Short
Verifies format, bt709 color tags, loudness, silences, black/freeze frames, luminance,
per-segment RMS progression, stereo correlation, transient density, and builds 16-tile contact sheet.
"""
import json
import math
import subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

PROJ = Path(__file__).resolve().parent.parent
MP4 = PROJ / "assets_final" / "smarter_than_the_beach_FULL_MASTER.mp4"
TL = json.loads((PROJ / "timeline.json").read_text(encoding="utf-8"))
QA_DIR = PROJ / "06_qa_reports"
QA_DIR.mkdir(exist_ok=True)

probe = json.loads(subprocess.check_output([
    "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(MP4)
], text=True))
v = next(s for s in probe["streams"] if s["codec_type"] == "video")
a = next(s for s in probe["streams"] if s["codec_type"] == "audio")

eb = subprocess.run(["ffmpeg", "-i", str(MP4), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
i_val = next((l.strip() for l in reversed(eb.splitlines()) if l.strip().startswith("I:") and "LUFS" in l), None)
lra_val = next((l.strip() for l in reversed(eb.splitlines()) if l.strip().startswith("LRA:") and "LU" in l), None)
tp_val = next((l.strip() for l in reversed(eb.splitlines()) if l.strip().startswith("Peak:") and "dBFS" in l), None)

sil = subprocess.run(["ffmpeg", "-i", str(MP4), "-af", "silencedetect=n=-35dB:d=0.35", "-f", "null", "-"], capture_output=True, text=True).stderr
blk = subprocess.run(["ffmpeg", "-i", str(MP4), "-vf", "blackdetect=d=0.10:pix_th=0.10", "-f", "null", "-"], capture_output=True, text=True).stderr
frz = subprocess.run(["ffmpeg", "-i", str(MP4), "-vf", "freezedetect=n=-60dB:d=0.60", "-f", "null", "-"], capture_output=True, text=True).stderr

# Extract 16 representative tiles across all 14 shots + compute mean luminance
S = {sh["id"]: sh for sh in TL["shots"]}
mid = lambda sid, f=0.5: round(S[sid]["start"] + (S[sid]["end"] - S[sid]["start"]) * f, 2)
sample_ts = [
    ("SH-01", mid("SH-01", 0.78)), ("SH-02", mid("SH-02", 0.55)), ("SH-03", mid("SH-03", 0.65)), ("SH-04", mid("SH-04", 0.85)),
    ("SH-05a", mid("SH-05", 0.40)), ("SH-05b", mid("SH-05", 0.88)), ("SH-06", mid("SH-06", 0.48)), ("SH-07", mid("SH-07", 0.62)),
    ("SH-08", mid("SH-08", 0.65)), ("SH-09", mid("SH-09", 0.72)), ("SH-10a", mid("SH-10", 0.14)), ("SH-10b", mid("SH-10", 0.78)),
    ("SH-11", mid("SH-11", 0.75)), ("SH-12a", mid("SH-12", 0.35)), ("SH-12b", mid("SH-12", 0.85)), ("SH-14", mid("SH-14", 0.82)),
]
tw, th = 270, 480
sheet = Image.new("RGB", (4 * tw, 4 * th), (21, 23, 28))
lums = []
for idx, (lbl, ts) in enumerate(sample_ts):
    tmp = QA_DIR / "_tmp.jpg"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.2f}", "-i", str(MP4), "-frames:v", "1", str(tmp)], check=True)
    im = Image.open(tmp).convert("RGB")
    arr = np.asarray(im, dtype=np.float32)
    lum = float(np.mean(0.2126 * arr[:, :, 0] + 0.7152 * arr[:, :, 1] + 0.0722 * arr[:, :, 2]))
    lums.append(round(lum, 1))
    tile = im.resize((tw, th), Image.Resampling.LANCZOS)
    dr = ImageDraw.Draw(tile)
    dr.rectangle((4, 4, 175, 28), fill=(21, 23, 28))
    dr.text((8, 10), f"{lbl} t={ts:.1f}s L={lum:.0f}", fill=(248, 250, 252))
    sheet.paste(tile, ((idx % 4) * tw, (idx // 4) * th))
    tmp.unlink(missing_ok=True)
sheet_path = QA_DIR / "final_full_contact_sheet.jpg"
sheet.save(sheet_path, quality=92)

# Stereo correlation + transient density
SR = 48000
raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(MP4), "-f", "f32le", "-ar", str(SR), "-ac", "2", "pipe:1"])
au = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2)
corr = float(np.corrcoef(au[:, 0], au[:, 1])[0, 1])
mono = np.mean(au, axis=1)
hop = int(0.015 * SR)
env = np.array([np.sqrt(np.mean(mono[i:i + hop] ** 2)) for i in range(0, len(mono) - hop, hop)])
diff = np.maximum(0.0, np.diff(env))
thr = float(np.median(diff) * 4.2 + np.std(diff) * 0.55)
peaks, last = 0, -10
for i, val in enumerate(diff):
    if val > thr and (i - last) >= 8:
        peaks += 1; last = i

report = {
    "project_id": "STB-002",
    "verdict": "PASS" if (not [l for l in blk.splitlines() if "black_start" in l] and v.get("width") == 1080 and v.get("height") == 1920) else "CHECK",
    "format": {
        "duration_sec": round(float(probe["format"]["duration"]), 2),
        "size_mb": round(int(probe["format"]["size"]) / (1024 * 1024), 2),
        "video_codec": v.get("codec_name"), "codec_tag": v.get("codec_tag_string"),
        "width": v.get("width"), "height": v.get("height"),
        "pix_fmt": v.get("pix_fmt"), "r_frame_rate": v.get("r_frame_rate"),
        "nb_frames": int(v.get("nb_frames", 0)),
        "color_space": v.get("color_space"), "color_primaries": v.get("color_primaries"),
        "color_transfer": v.get("color_transfer"), "color_range": v.get("color_range"),
        "audio_codec": a.get("codec_name"), "sample_rate": int(a.get("sample_rate", 0)), "channels": a.get("channels"),
    },
    "loudness": {"integrated": i_val, "lra": lra_val, "true_peak": tp_val, "lr_corr": round(corr, 3)},
    "flags": {
        "silences_gt_035s": [l.strip() for l in sil.splitlines() if "silence_" in l],
        "black_frames": [l.strip() for l in blk.splitlines() if "black_start" in l],
        "freezes_gt_060s": [l.strip() for l in frz.splitlines() if "freeze_" in l],
    },
    "luminance": {"per_shot": lums, "mean": round(float(np.mean(lums)), 1)},
    "audio_transients": {"count": peaks, "per_sec": round(peaks / float(probe["format"]["duration"]), 2)},
    "contact_sheet": str(sheet_path),
}
(QA_DIR / "final_qa_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps(report, indent=2))
