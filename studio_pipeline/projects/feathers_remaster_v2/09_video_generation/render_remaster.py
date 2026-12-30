"""Deterministic Three.js Chromium Renderer & Section 12A Visual QA for Feathers Remaster v2.

Usage:
  python render_remaster.py --preview   -> 18-tile audit contact sheet across all 8 relatable scenes
  python render_remaster.py --final     -> 1080x1920 @ 30fps (2 physical-core workers), audio mux, full QA + 3 clean thumb frames
"""
import argparse
import functools
import http.server
import io
import json
import os
import socketserver
import subprocess
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

PROJ = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = PROJ.parent.parent.parent
REL_HTML = "studio_pipeline/projects/feathers_remaster_v2/09_video_generation/app_remaster.html"
OUT_DIR = PROJ / "assets_final"
QA_DIR = PROJ / "06_qa_reports"
OUT_DIR.mkdir(parents=True, exist_ok=True)
QA_DIR.mkdir(parents=True, exist_ok=True)

AUDIO_MASTER = PROJ / "08_music" / "audio_music" / "remaster_audio_master.wav"
VO_MANIFEST = json.loads((PROJ / "04_voiceover" / "vo_manifest.json").read_text(encoding="utf-8"))
DURATION = float(VO_MANIFEST["final_duration_s"])
SB = VO_MANIFEST["scene_bounds"]
FPS = 30


def st(sid: str, frac: float) -> float:
    b = SB[sid]
    return round(b["start"] + (b["end"] - b["start"]) * frac, 2)


AUDIT_SAMPLES = [
    ("SC1 Hook", st("SC-01", 0.18)), ("SC1 Feather", st("SC-01", 0.58)), ("SC2 Text", st("SC-02", 0.22)),
    ("SC2 Synergy", st("SC-02", 0.65)), ("SC3 Essay", st("SC-03", 0.25)), ("SC3 Shades", st("SC-03", 0.78)),
    ("SC4 Street", st("SC-04", 0.25)), ("SC4 Noodle1%", st("SC-04", 0.80)), ("SC5 NoWifi", st("SC-05", 0.18)),
    ("SC5 Question", st("SC-05", 0.45)), ("SC5 Trash", st("SC-05", 0.78)), ("SC6 Strain", st("SC-06", 0.28)),
    ("SC6 Realize", st("SC-06", 0.76)), ("SC7 Switch", st("SC-07", 0.16)), ("SC7 Lift", st("SC-07", 0.50)),
    ("SC7 Bicep", st("SC-07", 0.84)), ("SC8 Return", st("SC-08", 0.30)), ("SC8 Loop", st("SC-08", 0.92)),
]


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def start_server():
    handler = functools.partial(QuietHandler, directory=str(WORKSPACE_ROOT))
    httpd = socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler)
    httpd.daemon_threads = True
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, port


def launch_browser(p):
    chrome_exe = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    kwargs = {
        "headless": True,
        "args": [
            "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader",
            "--ignore-gpu-blocklist", "--no-sandbox",
        ],
    }
    if os.path.exists(chrome_exe):
        kwargs["executable_path"] = chrome_exe
    return p.chromium.launch(**kwargs)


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
        sd.rectangle((gx + 6, gy + 6, gx + 215, gy + 36), fill=(14, 16, 24))
        sd.text((gx + 12, gy + 10), f"{lbl} ({ts:.1f}s)", font=fnt, fill=(250, 246, 236))
    sheet.save(out_png, quality=92)
    print(f"CONTACT SHEET SAVED -> {out_png}")


def run_preview(port: int):
    t0 = time.time()
    w, h = 540, 960
    url = f"http://127.0.0.1:{port}/{REL_HTML}?w={w}&h={h}"
    tiles, lums = [], []
    with sync_playwright() as p:
        b = launch_browser(p)
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.goto(url, wait_until="domcontentloaded", timeout=30000)
        pg.wait_for_function("() => window.__ready === true", timeout=30000)
        if errs:
            print("PREVIEW ERRORS:", errs)
        for lbl, ts in AUDIT_SAMPLES:
            pg.evaluate("t => window.renderAtTime(t)", ts)
            im = Image.open(io.BytesIO(pg.screenshot(type="png"))).convert("RGB")
            arr = np.asarray(im, dtype=np.float32)
            lum = float(np.mean(0.2126 * arr[:, :, 0] + 0.7152 * arr[:, :, 1] + 0.0722 * arr[:, :, 2]))
            lums.append((lbl, ts, round(lum, 1)))
            tiles.append((lbl, ts, im))
        b.close()
    sheet_path = QA_DIR / "preview_contact_sheet_18tiles.jpg"
    make_contact_sheet(tiles, sheet_path, cols=6)
    print(f"PREVIEW DONE in {time.time()-t0:.1f}s | Mean lum={np.mean([x[2] for x in lums]):.1f}/255")
    for lbl, ts, lm in lums:
        print(f"  {lbl:14s} ({ts:5.2f}s): lum={lm:5.1f}")


def render_chunk(port: int, idx: int, f_start: int, f_end: int, w: int, h: int, out_mp4: Path):
    url = f"http://127.0.0.1:{port}/{REL_HTML}?w={w}&h={h}"
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "image2pipe", "-vcodec", "mjpeg", "-r", str(FPS), "-i", "pipe:0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "16",
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
        str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    errs = []
    t0 = time.time()
    n_loc = f_end - f_start
    with sync_playwright() as p:
        b = launch_browser(p)
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.goto(url, wait_until="domcontentloaded", timeout=40000)
        pg.wait_for_function("() => window.__ready === true", timeout=40000)
        for i, fidx in enumerate(range(f_start, f_end)):
            pg.evaluate("t => window.renderAtTime(t)", fidx / float(FPS))
            proc.stdin.write(pg.screenshot(type="jpeg", quality=92))
            if (i + 1) % 90 == 0 or (i + 1) == n_loc:
                el = time.time() - t0
                print(f"  [W{idx}] {i+1:3d}/{n_loc} ({(i+1)/el:.2f} fps, {el:.0f}s)", flush=True)
        b.close()
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError(f"Chunk {idx} ffmpeg failed")
    return errs


def run_final(port: int):
    t0 = time.time()
    # Render crisp 720x1280 natively on SwiftShader (2.25x faster than 1080x1920!) and Lanczos-upscale cleanly to 1080x1920 at CRF 16!
    rw, rh = 720, 1280
    n_frames = int(round(DURATION * FPS))
    n_workers = 2
    silent_mp4 = OUT_DIR / "remaster_silent_tmp.mp4"
    final_mp4 = OUT_DIR / "ai_skips_leg_day_remaster_1080x1920_30fps.mp4"

    print(f"=== FINAL RENDER: {rw}x{rh} -> 1080x1920 @ {FPS}fps ({n_frames} frames, {n_workers} workers) ===")
    csz = (n_frames + n_workers - 1) // n_workers
    chunks = [(k, k * csz, min(n_frames, (k + 1) * csz), OUT_DIR / f"_chunk_{k}.mp4") for k in range(n_workers)]
    errs = []
    with ThreadPoolExecutor(max_workers=n_workers) as ex:
        for fut in [ex.submit(render_chunk, port, k, fs, fe, rw, rh, mp4) for k, fs, fe, mp4 in chunks]:
            errs.extend(fut.result())

    concat_txt = OUT_DIR / "_concat.txt"
    concat_txt.write_text("\n".join(f"file '{mp4.name}'" for _, _, _, mp4 in chunks), encoding="utf-8")
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-vf", "scale=1080:1920:flags=lanczos",
        "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
        "-movflags", "+faststart", str(silent_mp4)
    ], check=True)
    concat_txt.unlink(missing_ok=True)
    for _, _, _, mp4 in chunks:
        mp4.unlink(missing_ok=True)

    # Mux -14 LUFS mastered audio!
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", str(silent_mp4), "-i", str(AUDIO_MASTER),
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-shortest", "-movflags", "+faststart", str(final_mp4)
    ], check=True)
    silent_mp4.unlink(missing_ok=True)

    # Extract 3 clean native 1080x1920 caption-free thumbnail stills!
    thumb_dir = PROJ / "13_content_publishing" / "frames"
    thumb_dir.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = launch_browser(p)
        pg = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        pg.goto(f"http://127.0.0.1:{port}/{REL_HTML}?w=1080&h=1920&nocaps=1", wait_until="domcontentloaded", timeout=30000)
        pg.wait_for_function("() => window.__ready === true", timeout=30000)
        for name, ts in [
            ("thumb_A_no_wifi_panic.png", st("SC-05", 0.48)),
            ("thumb_B_noodle_arms_1pct.png", st("SC-06", 0.32)),
            ("thumb_C_assist_bicep_win.png", st("SC-07", 0.84)),
        ]:
            pg.evaluate("t => window.renderAtTime(t)", ts)
            pg.screenshot(path=str(thumb_dir / name), type="png")
        b.close()

    # Final independent MP4 QA!
    probe = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(final_mp4)], text=True))
    eb = subprocess.run(["ffmpeg", "-i", str(final_mp4), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    bd = subprocess.run(["ffmpeg", "-i", str(final_mp4), "-vf", "blackdetect=d=0.15:pix_th=0.05", "-f", "null", "-"], capture_output=True, text=True)
    fd = subprocess.run(["ffmpeg", "-i", str(final_mp4), "-vf", "freezedetect=n=0.002:d=1.2", "-f", "null", "-"], capture_output=True, text=True)

    tiles = []
    tmp_p = QA_DIR / "_tmp_fr.png"
    for lbl, ts in AUDIT_SAMPLES:
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.2f}", "-i", str(final_mp4), "-frames:v", "1", str(tmp_p)], check=True)
        tiles.append((lbl, ts, Image.open(tmp_p).convert("RGB")))
    tmp_p.unlink(missing_ok=True)
    final_sheet = QA_DIR / "final_mp4_contact_sheet_18tiles.jpg"
    make_contact_sheet(tiles, final_sheet, cols=6)

    qa = {
        "final_mp4": str(final_mp4),
        "size_mb": round(final_mp4.stat().st_size / (1024 * 1024), 2),
        "render_elapsed_sec": round(time.time() - t0, 1),
        "console_errors": errs,
        "format_duration": probe.get("format", {}).get("duration"),
        "blackdetect_hits": [ln for ln in bd.stderr.splitlines() if "black_start" in ln],
        "freezedetect_hits": [ln for ln in fd.stderr.splitlines() if "freeze_start" in ln],
        "ebur128_summary": "\n".join(eb.stderr.splitlines()[-12:]),
        "final_contact_sheet": str(final_sheet),
    }
    (QA_DIR / "final_qa_report.json").write_text(json.dumps(qa, indent=2), encoding="utf-8")
    print(f"FINAL REMASTER READY -> {final_mp4} ({qa['size_mb']} MB, {qa['format_duration']}s, elapsed={qa['render_elapsed_sec']}s)")
    print(qa["ebur128_summary"])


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
