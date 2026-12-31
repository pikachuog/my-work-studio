"""Mux final 1080x1920 3D video + mastered audio and run full Final QA suite."""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

QA_DIR = Path(__file__).resolve().parent
PROJECT_DIR = QA_DIR.parent
STUDIO_DIR = PROJECT_DIR.parent.parent

VIDEO_SILENT = PROJECT_DIR / "09_video_generation" / "out" / "nye_resolution_race_full_silent.mp4"
AUDIO_MASTER = PROJECT_DIR / "08_music" / "nye_resolution_race_master_audio.wav"
FINAL_PROJ = PROJECT_DIR / "assets_final" / "nye_resolution_race_master_9x16.mp4"
FINAL_STUDIO = STUDIO_DIR / "assets_final" / "nye_resolution_race_master_9x16.mp4"
AUDIT_SHEET = QA_DIR / "final_mp4_audit_sheet.png"
QA_JSON = QA_DIR / "final_qa_metrics.json"


def run_cmd(cmd, capture=True):
    res = subprocess.run(cmd, capture_output=capture, text=True)
    if res.returncode != 0:
        print("FAILED:", " ".join(cmd), file=sys.stderr)
        if capture:
            print(res.stdout, res.stderr, file=sys.stderr)
        raise RuntimeError(f"Exit {res.returncode}")
    return res.stdout, res.stderr


def load_font(size=20):
    for name in ("segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"):
        for root in (r"C:\Windows\Fonts", "/usr/share/fonts/truetype/dejavu"):
            fp = os.path.join(root, name)
            if os.path.exists(fp):
                return ImageFont.truetype(fp, size)
    return ImageFont.load_default()


def main():
    # 1. Mux mastered audio onto CRF 16 1080x1920 video
    print("=== MUXING FINAL MASTER MP4 ===", flush=True)
    run_cmd([
        "ffmpeg", "-y", "-v", "warning",
        "-i", str(VIDEO_SILENT),
        "-i", str(AUDIO_MASTER),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", "-shortest",
        str(FINAL_PROJ),
    ])
    shutil.copy2(FINAL_PROJ, FINAL_STUDIO)
    print(f"Muxed -> {FINAL_PROJ} ({FINAL_PROJ.stat().st_size / 1048576:.2f} MB)", flush=True)
    print(f"Copied -> {FINAL_STUDIO} ({FINAL_STUDIO.stat().st_size / 1048576:.2f} MB)", flush=True)

    # 2. ffprobe
    out_probe, _ = run_cmd([
        "ffprobe", "-v", "error", "-print_format", "json",
        "-show_format", "-show_streams", str(FINAL_PROJ),
    ])
    probe = json.loads(out_probe)

    # 3. ebur128
    _, err_ebur = run_cmd(["ffmpeg", "-i", str(FINAL_PROJ), "-af", "ebur128=peak=true", "-f", "null", "-"])
    ebur_summary = err_ebur[err_ebur.rfind("Summary:"):].strip() if "Summary:" in err_ebur else err_ebur[-500:]

    # 4. silencedetect
    _, err_sil = run_cmd(["ffmpeg", "-i", str(FINAL_PROJ), "-af", "silencedetect=noise=-50dB:d=0.5", "-f", "null", "-"])
    sil_lines = [ln.strip() for ln in err_sil.splitlines() if "silence_" in ln]

    # 5-7. Combined fast single-pass video QA: blackdetect + freezedetect + 1fps signalstats
    _, err_vidqa = run_cmd([
        "ffmpeg", "-i", str(FINAL_PROJ),
        "-vf", "blackdetect=d=0.1:pix_th=0.05,freezedetect=n=0.001:d=2.0,fps=1,signalstats,metadata=print:key=lavfi.signalstats.YAVG",
        "-an", "-f", "null", "-",
    ])
    blk_lines = [ln.strip() for ln in err_vidqa.splitlines() if "blackdetect" in ln]
    frz_lines = [ln.strip() for ln in err_vidqa.splitlines() if "freezedetect" in ln]
    yavgs = [float(m.group(1)) for m in re.finditer(r"lavfi\.signalstats\.YAVG=([0-9.]+)", err_vidqa)]
    lum_stats = {
        "samples": len(yavgs),
        "min_yavg": round(min(yavgs), 1) if yavgs else None,
        "max_yavg": round(max(yavgs), 1) if yavgs else None,
        "mean_yavg": round(sum(yavgs) / len(yavgs), 1) if yavgs else None,
        "daylight_s01_s02_s04_s05_mean": round(
            sum(yavgs[i] for i in list(range(0, 13)) + list(range(21, 34)) if i < len(yavgs))
            / max(1, len([i for i in list(range(0, 13)) + list(range(21, 34)) if i < len(yavgs)])), 1
        ) if yavgs else None,
    }

    # 8. Extract 12-frame Final MP4 Audit Contact Sheet
    timestamps = [0.6, 4.5, 7.2, 11.6, 14.3, 18.2, 21.4, 23.8, 26.5, 33.0, 35.8, 40.5]
    tile_w, tile_h = 360, 640
    pad, header_h, title_h = 18, 36, 62
    cols, rows = 4, 3
    sheet_w = cols * tile_w + (cols + 1) * pad
    sheet_h = title_h + rows * (tile_h + header_h + pad) + pad
    sheet = Image.new("RGB", (sheet_w, sheet_h), (15, 23, 42))
    draw = ImageDraw.Draw(sheet)
    draw.text((pad, 16), "FINAL MASTER MP4 AUDIT SHEET (1080x1920 @ 30fps · 12 FRAMES)", fill=(248, 250, 252), font=load_font(26))
    lfont = load_font(18)

    tmp_frame = QA_DIR / "_tmp_frame.png"
    for idx, ts in enumerate(timestamps):
        run_cmd([
            "ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.2f}",
            "-i", str(FINAL_PROJ), "-frames:v", "1",
            "-vf", f"scale={tile_w}:{tile_h}:flags=lanczos", str(tmp_frame),
        ])
        im = Image.open(tmp_frame).convert("RGB")
        col, row = idx % cols, idx // cols
        x0 = pad + col * (tile_w + pad)
        y0 = title_h + row * (tile_h + header_h + pad)
        draw.rectangle([x0, y0, x0 + tile_w, y0 + header_h], fill=(30, 41, 59))
        draw.text((x0 + 10, y0 + 7), f"F{idx+1:02d} · t={ts:.1f}s (FINAL MP4)", fill=(253, 224, 71), font=lfont)
        sheet.paste(im, (x0, y0 + header_h))
    if tmp_frame.exists():
        tmp_frame.unlink()
    sheet.save(AUDIT_SHEET)

    metrics = {
        "final_project_mp4": str(FINAL_PROJ),
        "final_studio_mp4": str(FINAL_STUDIO),
        "size_bytes": FINAL_PROJ.stat().st_size,
        "format": probe.get("format", {}),
        "streams": probe.get("streams", []),
        "ebur128_summary": ebur_summary,
        "silencedetect": sil_lines,
        "blackdetect": blk_lines,
        "freezedetect": frz_lines,
        "luminance_stats": lum_stats,
        "audit_sheet": str(AUDIT_SHEET),
    }
    QA_JSON.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    print("\n=== FINAL QA SUMMARY ===")
    v = [s for s in probe["streams"] if s["codec_type"] == "video"][0]
    a = [s for s in probe["streams"] if s["codec_type"] == "audio"][0]
    print(f"VIDEO: {v['codec_name']} ({v.get('codec_tag_string')}) {v['width']}x{v['height']} @ {v['r_frame_rate']} fps | {v['pix_fmt']} | {v.get('color_space')}/{v.get('color_range')}")
    print(f"AUDIO: {a['codec_name']} {a['sample_rate']} Hz {a['channels']}ch | bit_rate={a.get('bit_rate')}")
    print(f"DURATION: {probe['format']['duration']}s | SIZE: {FINAL_PROJ.stat().st_size / 1048576:.2f} MB")
    print(f"EBUR128:\n{ebur_summary}")
    print(f"SILENCEDETECT: {sil_lines}")
    print(f"BLACKDETECT: {blk_lines}")
    print(f"FREEZEDETECT: {frz_lines}")
    print(f"LUMINANCE: {lum_stats}")
    print(f"AUDIT SHEET: {AUDIT_SHEET}", flush=True)


if __name__ == "__main__":
    main()
