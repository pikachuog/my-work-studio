"""Fast low-quality dual preview renderer (360x640 @ 15-20 fps) for:
  - Style 1: wrong_train_s1_ink (01-ink-stickman, silent 52.0s)
  - Style 2: wrong_train_s2_3d  (02-flat-stickmen-in-3d, ElevenLabs Liam 63.46s)

Serves workspace root over localhost, captures gl + hud composited inside browser,
streams JPEG/PNG bytes directly to ffmpeg, muxes real mastered audio, and extracts
12-frame audit contact sheets from each encoded preview MP4!
"""

import argparse
import functools
import http.server
import io
import os
import socketserver
import subprocess
import threading
import time

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def start_server():
    handler = functools.partial(QuietHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler)
    httpd.daemon_threads = True
    port = httpd.server_address[1]
    th = threading.Thread(target=httpd.serve_forever, daemon=True)
    th.start()
    return httpd, port


def capture_project(browser, port: int, rel_html: str, out_mp4: str, audio_wav: str, sheet_png: str,
                    w: int, h: int, fps: int, duration: float, sample_ts: list):
    t0 = time.time()
    n_frames = int(round(duration * fps))
    silent_mp4 = out_mp4.replace(".mp4", "_silent.mp4")
    url = f"http://127.0.0.1:{port}/{rel_html}?w={w}&h={h}"
    print(f"=== Rendering {out_mp4} ({w}x{h} @ {fps}fps, {duration:.2f}s = {n_frames} frames) ===")

    page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    page.goto(url, wait_until="domcontentloaded", timeout=30000)
    try:
        page.wait_for_function("() => window.__ready === true", timeout=25000)
    except Exception:
        print("  CONSOLE/PAGE ERRORS ON LOAD:", errs)
        raise

    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "image2pipe", "-vcodec", "png", "-r", str(fps), "-i", "pipe:0",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "26",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        silent_mp4,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for idx in range(n_frames):
        ts = idx / float(fps)
        page.evaluate("t => window.renderAtTime(t)", ts)
        png = page.screenshot(type="png")
        proc.stdin.write(png)
        if (idx + 1) % 120 == 0 or idx + 1 == n_frames:
            print(f"  {idx+1}/{n_frames} ({(idx+1)/(time.time()-t0):.1f} fps, {time.time()-t0:.1f}s)")
    proc.stdin.close()
    rc = proc.wait()
    page.close()
    if rc != 0:
        raise RuntimeError(f"ffmpeg failed rc={rc}")
    if errs:
        print("  CONSOLE/PAGE ERRORS:", errs[:5])

    # Mux real mastered audio!
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-i", silent_mp4, "-i", audio_wav,
        "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-ar", "48000",
        "-shortest", "-movflags", "+faststart", out_mp4,
    ], check=True)
    if os.path.exists(silent_mp4):
        os.remove(silent_mp4)

    # Extract audit contact sheet directly from encoded preview MP4!
    cols = 6 if len(sample_ts) > 12 else 4
    rows = (len(sample_ts) + cols - 1) // cols
    tw, th = (200, 356) if cols == 6 else (225, 400)
    sheet = Image.new("RGB", (cols * tw, rows * th), (16, 18, 24))
    sd = ImageDraw.Draw(sheet)
    try:
        fnt = ImageFont.truetype(r"C:\Windows\Fonts\bahnschrift.ttf", 14 if cols == 6 else 16)
    except Exception:
        fnt = ImageFont.load_default()
    tmp = out_mp4 + "_tmp.png"
    for idx, (lbl, ts) in enumerate(sample_ts):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{min(duration - 0.1, ts):.2f}", "-i", out_mp4, "-frames:v", "1", tmp], check=True)
        fr = Image.open(tmp).convert("RGB").resize((tw, th), Image.LANCZOS)
        gx, gy = (idx % cols) * tw, (idx // cols) * th
        sheet.paste(fr, (gx, gy))
        sd.rectangle((gx + 4, gy + 4, gx + 145, gy + 26), fill=(16, 18, 24))
        sd.text((gx + 8, gy + 7), f"{lbl} ({ts:.1f}s)", font=fnt, fill=(248, 244, 232))
    if os.path.exists(tmp):
        os.remove(tmp)
    sheet.save(sheet_png)
    sz = os.path.getsize(out_mp4) / (1024 * 1024)
    print(f"DONE -> {out_mp4} ({sz:.2f} MB) + sheet {sheet_png} in {time.time()-t0:.1f}s")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--which", choices=["s1", "s2", "both"], default="both")
    ap.add_argument("--w", type=int, default=360)
    ap.add_argument("--h", type=int, default=640)
    ap.add_argument("--fps", type=int, default=15)
    args = ap.parse_args()

    httpd, port = start_server()
    print(f"Serving workspace root on http://127.0.0.1:{port}/")
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                channel="msedge",
                headless=True,
                args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"],
            )
            if args.which in ("s1", "both"):
                p1 = os.path.join(ROOT, "studio_pipeline", "projects", "wrong_train_s1_ink")
                capture_project(
                    browser, port,
                    "studio_pipeline/projects/wrong_train_s1_ink/09_video_generation/app_s1.html",
                    os.path.join(p1, "assets_final", "s1_ink_preview_360x640.mp4"),
                    os.path.join(ROOT, "studio_pipeline", "projects", "wrong_train", "09_video_generation", "out", "wt_sound_master.wav"),
                    os.path.join(p1, "09_video_generation", "out", "s1_preview_sheet.png"),
                    args.w, args.h, args.fps, 52.0,
                    [("S01", 1.2), ("S02", 4.1), ("S03", 7.3), ("S04", 9.6), ("S05", 12.9), ("S06", 15.6),
                     ("S07", 17.6), ("S08", 20.8), ("S09", 23.4), ("S10", 26.0), ("S11", 28.5), ("S12", 31.5),
                     ("S13", 34.0), ("S14", 36.2), ("S15", 39.8), ("S16", 43.0), ("S17", 47.2), ("S18", 50.2)],
                )
            if args.which in ("s2", "both"):
                p2 = os.path.join(ROOT, "studio_pipeline", "projects", "wrong_train_s2_3d")
                capture_project(
                    browser, port,
                    "studio_pipeline/projects/wrong_train_s2_3d/09_video_generation/app_s2.html",
                    os.path.join(p2, "assets_final", "s2_3d_preview_360x640.mp4"),
                    os.path.join(p2, "04_voiceover", "s2_audio_master.wav"),
                    os.path.join(p2, "09_video_generation", "out", "s2_preview_sheet.png"),
                    args.w, args.h, args.fps, 63.46,
                    [("Fly 1", 1.2), ("Fly 2", 5.8), ("Fly 3", 10.2), ("Coffee", 14.5),
                     ("Skeptic", 20.8), ("Night", 24.5), ("Stop12", 28.2), ("Mailbox", 34.8),
                     ("Rails", 43.2), ("Printer", 48.0), ("Tear", 57.5), ("Sunrise", 62.2)],
                )
            browser.close()
    finally:
        httpd.shutdown()


if __name__ == "__main__":
    main()
