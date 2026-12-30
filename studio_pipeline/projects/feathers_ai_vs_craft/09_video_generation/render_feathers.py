"""Deterministic Three.js Chromium Renderer & Section 12A Visual QA Auditor for Feathers: AI vs. Human Craft.

Usage:
  python render_feathers.py --preview   -> Renders 18-tile audit contact sheet (start/mid/end of all 6 scenes)
  python render_feathers.py --final     -> Renders full 1080x1920 @ 30 fps H.264 MP4 + muxes -14 LUFS master audio + runs full QA
"""
import argparse
import functools
import http.server
import json
import os
import socketserver
import subprocess
import threading
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

PROJ = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = PROJ.parent.parent.parent
REL_HTML = "studio_pipeline/projects/feathers_ai_vs_craft/09_video_generation/app_feathers.html"
OUT_DIR = PROJ / "assets_final"
QA_DIR = PROJ / "06_qa_reports"
OUT_DIR.mkdir(parents=True, exist_ok=True)
QA_DIR.mkdir(parents=True, exist_ok=True)

AUDIO_MASTER = PROJ / "08_music" / "audio_music" / "feathers_audio_master.wav"
DURATION = 36.0
FPS = 30

# 18 audit sample timestamps: start / key-action / end of every single scene (SC-01..SC-06)
AUDIT_SAMPLES = [
    ("SC1 Start", 0.40), ("SC1 Drop", 1.15), ("SC1 Feather", 3.10),
    ("SC2 Skip1", 5.65), ("SC2 Toss", 8.05), ("SC2 Trail", 10.30),
    ("SC3 Stack", 12.20), ("SC3 Gust", 14.65), ("SC3 Empty", 17.00),
    ("SC4 Strain", 19.20), ("SC4 Hands", 22.80), ("SC4 Realize", 24.40),
    ("SC5 Switch", 25.45), ("SC5 Lift", 27.95), ("SC5 Settle", 29.85),
    ("SC6 Return", 31.80), ("SC6 Glow", 34.20), ("SC6 Loop", 35.85),
]


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def start_server():
    handler = functools.partial(QuietHandler, directory=str(WORKSPACE_ROOT))
    httpd = socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler)
    httpd.daemon_threads = True
    port = httpd.server_address[1]
    th = threading.Thread(target=httpd.serve_forever, daemon=True)
    th.start()
    return httpd, port


def make_contact_sheet(tiles: list, out_png: Path, cols: int = 6):
    rows = (len(tiles) + cols - 1) // cols
    tw, th = 270, 480
    sheet = Image.new("RGB", (cols * tw, rows * th), (16, 18, 26))
    sd = ImageDraw.Draw(sheet)
    try:
        fnt = ImageFont.truetype(r"C:\Windows\Fonts\bahnschrift.ttf", 20)
    except Exception:
        fnt = ImageFont.load_default()
    for idx, (lbl, ts, img) in enumerate(tiles):
        r_img = img.convert("RGB").resize((tw, th), Image.LANCZOS)
        gx, gy = (idx % cols) * tw, (idx // cols) * th
        sheet.paste(r_img, (gx, gy))
        sd.rectangle((gx + 6, gy + 6, gx + 195, gy + 36), fill=(14, 16, 24))
        sd.text((gx + 12, gy + 10), f"{lbl} ({ts:.1f}s)", font=fnt, fill=(250, 246, 236))
    sheet.save(out_png, quality=92)
    print(f"CONTACT SHEET SAVED -> {out_png}")


def launch_browser(p):
    chrome_exe = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    kwargs = {
        "headless": True,
        "args": [
            "--use-gl=angle",
            "--use-angle=swiftshader",
            "--enable-unsafe-swiftshader",
            "--ignore-gpu-blocklist",
            "--no-sandbox",
        ],
    }
    if os.path.exists(chrome_exe):
        kwargs["executable_path"] = chrome_exe
    return p.chromium.launch(**kwargs)


def run_preview(port: int):
    t0 = time.time()
    w, h = 540, 960
    url = f"http://127.0.0.1:{port}/{REL_HTML}?w={w}&h={h}"
    tiles = []
    lums = []
    with sync_playwright() as p:
        browser = launch_browser(p)
        page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)))
        page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        page.goto(url, wait_until="domcontentloaded", timeout=30000)
        page.wait_for_function("() => window.__ready === true", timeout=30000)
        if errs:
            print("PREVIEW CONSOLE ERRORS:", errs)
        for lbl, ts in AUDIT_SAMPLES:
            page.evaluate("t => window.renderAtTime(t)", ts)
            raw = page.screenshot(type="png")
            import io
            im = Image.open(io.BytesIO(raw)).convert("RGB")
            arr = np.asarray(im, dtype=np.float32)
            lum = float(np.mean(0.2126 * arr[:, :, 0] + 0.7152 * arr[:, :, 1] + 0.0722 * arr[:, :, 2]))
            lums.append((lbl, ts, round(lum, 1)))
            tiles.append((lbl, ts, im))
        browser.close()
    sheet_path = QA_DIR / "preview_contact_sheet_18tiles.jpg"
    make_contact_sheet(tiles, sheet_path, cols=6)
    print(f"PREVIEW DONE in {time.time() - t0:.1f}s | Mean lum across 18 tiles: {np.mean([x[2] for x in lums]):.1f}/255")
    for lbl, ts, lm in lums:
        print(f"  {lbl:12s} ({ts:5.2f}s): lum={lm:5.1f}")


def render_chunk(port: int, chunk_idx: int, f_start: int, f_end: int, w: int, h: int, chunk_mp4: Path):
    url = f"http://127.0.0.1:{port}/{REL_HTML}?w={w}&h={h}"
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "image2pipe", "-vcodec", "mjpeg", "-r", str(FPS), "-i", "pipe:0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "16",
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
        str(chunk_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    errs = []
    t0 = time.time()
    n_local = f_end - f_start
    with sync_playwright() as p:
        browser = launch_browser(p)
        page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
        page.on("pageerror", lambda e: errs.append(str(e)))
        page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        page.goto(url, wait_until="domcontentloaded", timeout=40000)
        page.wait_for_function("() => window.__ready === true", timeout=40000)
        for i, fidx in enumerate(range(f_start, f_end)):
            ts = fidx / float(FPS)
            page.evaluate("t => window.renderAtTime(t)", ts)
            jpg = page.screenshot(type="jpeg", quality=93)
            proc.stdin.write(jpg)
            if (i + 1) % 60 == 0 or (i + 1) == n_local:
                el = time.time() - t0
                print(f"  [W{chunk_idx}] {i+1:3d}/{n_local} ({(i+1)/el:.2f} fps, {el:.0f}s)", flush=True)
        browser.close()
    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"Chunk {chunk_idx} ffmpeg failed rc={rc}")
    return errs


def run_final(port: int):
    from concurrent.futures import ThreadPoolExecutor
    t0 = time.time()
    w, h = 1080, 1920
    n_frames = int(round(DURATION * FPS))
    n_workers = 3
    silent_mp4 = OUT_DIR / "feathers_silent_tmp.mp4"
    final_mp4 = OUT_DIR / "feathers_ai_vs_craft_1080x1920_30fps.mp4"

    print(f"=== PARALLEL FINAL RENDER: {w}x{h} @ {FPS} fps ({n_frames} frames across {n_workers} Chromium workers) ===")
    chunk_size = (n_frames + n_workers - 1) // n_workers
    chunks = []
    for k in range(n_workers):
        fs = k * chunk_size
        fe = min(n_frames, fs + chunk_size)
        if fs < fe:
            chunks.append((k, fs, fe, OUT_DIR / f"_chunk_{k}.mp4"))

    errs = []
    with ThreadPoolExecutor(max_workers=n_workers) as ex:
        futs = [ex.submit(render_chunk, port, k, fs, fe, w, h, mp4) for k, fs, fe, mp4 in chunks]
        for fut in futs:
            errs.extend(fut.result())

    concat_txt = OUT_DIR / "_concat_list.txt"
    concat_txt.write_text("\n".join(f"file '{mp4.name}'" for _, _, _, mp4 in chunks), encoding="utf-8")
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
        "-i", str(concat_txt), "-c", "copy", "-movflags", "+faststart", str(silent_mp4)
    ], check=True)
    concat_txt.unlink(missing_ok=True)
    for _, _, _, mp4 in chunks:
        mp4.unlink(missing_ok=True)
    if errs:
        print("FINAL RENDER CONSOLE ERRORS:", errs[:10])

    # Mux -14 LUFS mastered 48kHz audio!
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(silent_mp4), "-i", str(AUDIO_MASTER),
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-shortest", "-movflags", "+faststart", str(final_mp4),
    ], check=True)
    if silent_mp4.exists():
        silent_mp4.unlink()

    # Also save 3 clean high-res stills (no captions!) for Content Publishing Agent 3-option thumbnails!
    thumb_dir = PROJ / "13_content_publishing" / "frames"
    thumb_dir.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = launch_browser(p)
        page = browser.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        page.goto(f"http://127.0.0.1:{port}/{REL_HTML}?w=1080&h=1920&nocaps=1", wait_until="domcontentloaded", timeout=30000)
        page.wait_for_function("() => window.__ready === true", timeout=30000)
        for name, ts in [("thumb_frame_A_feather_reveal.png", 3.25), ("thumb_frame_B_cliff_gust.png", 14.55), ("thumb_frame_C_sunlight_lift.png", 28.40)]:
            page.evaluate("t => window.renderAtTime(t)", ts)
            page.screenshot(path=str(thumb_dir / name), type="png")
        browser.close()

    # Independent Final QA on the ACTUAL encoded MP4!
    probe = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(final_mp4)
    ], text=True))
    eb = subprocess.run(["ffmpeg", "-i", str(final_mp4), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    bd = subprocess.run(["ffmpeg", "-i", str(final_mp4), "-vf", "blackdetect=d=0.15:pix_th=0.05", "-f", "null", "-"], capture_output=True, text=True)
    fd = subprocess.run(["ffmpeg", "-i", str(final_mp4), "-vf", "freezedetect=n=0.002:d=1.2", "-f", "null", "-"], capture_output=True, text=True)

    # Extract final 18-tile verification sheet directly from encoded MP4!
    tiles = []
    tmp_p = QA_DIR / "_tmp_frame.png"
    for lbl, ts in AUDIT_SAMPLES:
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.2f}", "-i", str(final_mp4), "-frames:v", "1", str(tmp_p)], check=True)
        tiles.append((lbl, ts, Image.open(tmp_p).convert("RGB")))
    if tmp_p.exists():
        tmp_p.unlink()
    final_sheet = QA_DIR / "final_mp4_contact_sheet_18tiles.jpg"
    make_contact_sheet(tiles, final_sheet, cols=6)

    black_hits = [ln for ln in bd.stderr.splitlines() if "black_start" in ln]
    freeze_hits = [ln for ln in fd.stderr.splitlines() if "freeze_start" in ln]
    eb_tail = "\n".join(eb.stderr.splitlines()[-12:])

    qa_report = {
        "final_mp4": str(final_mp4),
        "size_mb": round(final_mp4.stat().st_size / (1024 * 1024), 2),
        "render_elapsed_sec": round(time.time() - t0, 1),
        "console_errors": errs,
        "streams": [
            {
                "codec_type": s.get("codec_type"),
                "codec_name": s.get("codec_name"),
                "width": s.get("width"),
                "height": s.get("height"),
                "r_frame_rate": s.get("r_frame_rate"),
                "pix_fmt": s.get("pix_fmt"),
                "color_space": s.get("color_space"),
                "sample_rate": s.get("sample_rate"),
                "duration": s.get("duration"),
            }
            for s in probe.get("streams", [])
        ],
        "format_duration": probe.get("format", {}).get("duration"),
        "blackdetect_hits": black_hits,
        "freezedetect_hits": freeze_hits,
        "ebur128_summary": eb_tail,
        "final_contact_sheet": str(final_sheet),
    }
    (QA_DIR / "final_qa_report.json").write_text(json.dumps(qa_report, indent=2), encoding="utf-8")
    print(f"FINAL MP4 READY -> {final_mp4} ({qa_report['size_mb']} MB, {qa_report['format_duration']}s)")
    print(f"black_hits={len(black_hits)}, freeze_hits={len(freeze_hits)}, console_errors={len(errs)}")
    print(eb_tail)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--final", action="store_true")
    args = ap.parse_args()
    httpd, port = start_server()
    try:
        if args.preview:
            run_preview(port)
        if args.final:
            run_final(port)
    finally:
        httpd.shutdown()


if __name__ == "__main__":
    main()
