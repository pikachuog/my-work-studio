"""Gate 7 End-to-End Automated & Visual QA for WRONG TRAIN (assets_final/wrong_train_final.mp4)."""

import json
import os
import re
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

PROJ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MP4 = os.path.join(PROJ, "assets_final", "wrong_train_final.mp4")
OUT_DIR = os.path.join(PROJ, "09_video_generation", "out")
AUDIT_IMG = os.path.join(OUT_DIR, "wt_final_mp4_audit.png")
REPORT_JSON = os.path.join(PROJ, "06_qa_reports", "final_qa_report.json")


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def main():
    assert os.path.exists(MP4), f"Missing {MP4}"
    size_mb = os.path.getsize(MP4) / (1024 * 1024)

    # 1. ffprobe stream inspection
    pr = run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", MP4])
    assert pr.returncode == 0, pr.stderr
    info = json.loads(pr.stdout)
    vs = next(s for s in info["streams"] if s["codec_type"] == "video")
    aus = next(s for s in info["streams"] if s["codec_type"] == "audio")
    dur = float(info["format"]["duration"])

    # 2. Full decode integrity check
    dec = run(["ffmpeg", "-v", "error", "-i", MP4, "-f", "null", "-"])
    decode_ok = (dec.returncode == 0 and dec.stderr.strip() == "")

    # 3. blackdetect + ebur128 on FINAL muxed MP4
    bd = run(["ffmpeg", "-hide_banner", "-i", MP4, "-vf", "blackdetect=d=0.1:pix_th=0.05", "-an", "-f", "null", "-"])
    blacks = [l.strip() for l in bd.stderr.splitlines() if "black_start" in l]

    eb = run(["ffmpeg", "-hide_banner", "-i", MP4, "-af", "ebur128=peak=true", "-vn", "-f", "null", "-"])
    eb_lines = [l.strip() for l in eb.stderr.splitlines() if re.match(r"^\s*(I:|LRA:|Peak:)", l)]

    # 4. Extract decoded audio PCM from MP4 & verify dead silence windows + RRRIIIP
    sr = 48000
    pcm_proc = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", MP4, "-vn", "-ar", str(sr), "-ac", "2", "-f", "s16le", "pipe:1"],
        capture_output=True, check=True,
    )
    x = np.frombuffer(pcm_proc.stdout, dtype=np.int16).reshape(-1, 2).astype(np.float32) / 32768.0
    peak_db = float(20 * np.log10(max(1e-9, np.max(np.abs(x)))))
    clipped = int(np.sum(np.abs(x) >= 0.999))
    corr = float(np.corrcoef(x[:, 0], x[:, 1])[0, 1])

    def rms_db(a, b):
        seg = x[int(a * sr):int(b * sr)]
        return round(float(20 * np.log10(max(1e-9, np.sqrt(np.mean(seg ** 2))))), 2)

    silence_checks = {
        "hook_0_2.8s": rms_db(0.0, 2.8),
        "unsent_hold_39.15_40.55s": rms_db(39.15, 40.55),
        "pre_tear_breath_42.85_43.33s": rms_db(42.85, 43.33),
        "paper_rip_43.38_43.90s": rms_db(43.38, 43.90),
        "sunrise_45.2_51.0s": rms_db(45.2, 51.0),
    }

    # 5. Extract 12 real frames directly from final MP4 into 4x3 audit contact sheet
    stamps = [
        ("S01 Hook", 1.2), ("S02 Rewind", 4.1), ("S03 Shared", 7.3), ("S05 Cyan", 12.9),
        ("S06 Rail", 15.6), ("S07 Coffee", 17.8), ("S08 Wipe", 20.9), ("S09 Express", 23.4),
        ("S14 Stub/Coil", 36.4), ("S15 Unsent", 39.8), ("S16 Tear", 43.0), ("S18 Outro", 50.6),
    ]
    tw, th = 270, 480
    sheet = Image.new("RGB", (4 * tw, 3 * th), (16, 18, 24))
    sd = ImageDraw.Draw(sheet)
    try:
        fnt = ImageFont.truetype(r"C:\Windows\Fonts\bahnschrift.ttf", 18)
    except Exception:
        fnt = ImageFont.load_default()
    tmp_png = os.path.join(OUT_DIR, "_qa_tmp.png")
    lums = []
    for idx, (lbl, ts) in enumerate(stamps):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.2f}", "-i", MP4, "-frames:v", "1", tmp_png], check=True)
        fr = Image.open(tmp_png).convert("RGB")
        lums.append(round(float(np.mean(np.asarray(fr, dtype=np.float32))), 1))
        thumb = fr.resize((tw, th), Image.LANCZOS)
        gx, gy = (idx % 4) * tw, (idx // 4) * th
        sheet.paste(thumb, (gx, gy))
        sd.rectangle((gx + 6, gy + 6, gx + 175, gy + 36), fill=(16, 18, 24))
        sd.text((gx + 12, gy + 10), f"{lbl} ({ts:.1f}s)", font=fnt, fill=(248, 244, 232))
    if os.path.exists(tmp_png):
        os.remove(tmp_png)
    sheet.save(AUDIT_IMG)

    report = {
        "file": MP4,
        "size_mb": round(size_mb, 2),
        "duration_sec": round(dur, 3),
        "video": {
            "codec": vs.get("codec_name"),
            "tag": vs.get("codec_tag_string"),
            "width": vs.get("width"),
            "height": vs.get("height"),
            "pix_fmt": vs.get("pix_fmt"),
            "fps": vs.get("r_frame_rate"),
            "nb_frames": vs.get("nb_frames"),
            "color_space": vs.get("color_space"),
            "color_range": vs.get("color_range"),
        },
        "audio": {
            "codec": aus.get("codec_name"),
            "sample_rate": aus.get("sample_rate"),
            "channels": aus.get("channels"),
            "peak_dbfs": round(peak_db, 2),
            "clipped_samples": clipped,
            "lr_corr": round(corr, 3),
            "ebur128": eb_lines[-3:] if len(eb_lines) >= 3 else eb_lines,
        },
        "decode_clean": decode_ok,
        "black_segments": blacks,
        "silence_windows_rms_dbfs": silence_checks,
        "sample_frame_mean_luma": dict(zip([s[0] for s in stamps], lums)),
        "audit_sheet": AUDIT_IMG,
    }
    with open(REPORT_JSON, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
