"""
Render 'Smarter Than the Beach' Three.js cel-shaded 3D scene via Playwright Chrome SwiftShader -> FFmpeg.
Usage:
  python render.py --preview   (saves 8 keyframe PNGs in previews/ + checks console errors)
  python render.py --full      (renders all 300 frames @ 60fps 1080x1920, muxes audio_master.wav w/ bt709)
"""
import argparse
import functools
import http.server
import json
import socketserver
import subprocess
import threading
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

PROJ_DIR = Path(__file__).resolve().parent
STUDIO_ROOT = PROJ_DIR.parent.parent  # serves /11_editor_assembly/sc01_3d/node_modules/three/...
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
TL = json.loads((PROJ_DIR / "timeline.json").read_text(encoding="utf-8"))
FPS = int(TL["fps"])
DUR = float(TL["duration_sec"])
FRAMES = int(round(DUR * FPS))
OUT_MP4 = PROJ_DIR / "smarter_than_the_beach_60fps_MASTER.mp4"
MASTER_AUDIO = PROJ_DIR / "audio_master.wav"
PREVIEWS_DIR = PROJ_DIR / "previews"
PREVIEWS_DIR.mkdir(exist_ok=True)


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def start_server():
    handler = functools.partial(QuietHandler, directory=str(STUDIO_ROOT))
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, port


def run_preview():
    httpd, port = start_server()
    times = [
        ("01_sh1_open", 0.05),
        ("02_sh1_xray_brain", 0.85),
        ("03_sh2_spiral_mid", 1.58),
        ("04_sh2_chip_snap", 1.98),
        ("05_sh3_twist_click", 2.66),
        ("06_sh4_squint", 3.55),
        ("07_sh4_wave_hit", 4.24),
        ("08_sh4_slump_blink", 4.68),
    ]
    errors = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                executable_path=CHROME,
                headless=True,
                args=[
                    "--use-gl=angle",
                    "--use-angle=swiftshader-webgl",
                    "--enable-unsafe-swiftshader",
                    "--ignore-gpu-blocklist",
                ],
            )
            page = browser.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
            page.on("pageerror", lambda e: errors.append(f"PAGEERROR: {e}"))
            page.on("console", lambda m: errors.append(f"CONSOLE_ERR: {m.text}") if m.type == "error" else None)
            url = f"http://127.0.0.1:{port}/projects/smarter_than_the_beach/index.html"
            page.goto(url, wait_until="networkidle")
            page.wait_for_function("window.__SCENE_READY === true", timeout=25000)
            for name, ts in times:
                page.evaluate(f"window.renderFrame({ts:.5f})")
                out = PREVIEWS_DIR / f"{name}.png"
                page.screenshot(path=str(out), type="png")
                print(f"PREVIEW SAVED: {out.name} (t={ts:.2f}s)")
            browser.close()
    finally:
        httpd.shutdown()
    if errors:
        print("ERRORS FOUND:")
        for e in errors:
            print(" ", e)
    else:
        print("ZERO PAGE/CONSOLE ERRORS.")


def run_full():
    if not MASTER_AUDIO.exists():
        raise FileNotFoundError(f"Missing {MASTER_AUDIO} — run build_audio_mix.py first!")
    httpd, port = start_server()
    t0 = time.time()
    ff = subprocess.Popen([
        "ffmpeg", "-y", "-v", "error",
        "-f", "image2pipe", "-vcodec", "png", "-r", str(FPS), "-i", "pipe:0",
        "-i", str(MASTER_AUDIO),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "16",
        "-pix_fmt", "yuv420p", "-tag:v", "avc1",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
        "-x264-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
        "-movflags", "+faststart",
        "-t", f"{DUR:.3f}",
        str(OUT_MP4),
    ], stdin=subprocess.PIPE)

    errors = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                executable_path=CHROME,
                headless=True,
                args=[
                    "--use-gl=angle",
                    "--use-angle=swiftshader-webgl",
                    "--enable-unsafe-swiftshader",
                    "--ignore-gpu-blocklist",
                ],
            )
            page = browser.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
            page.on("pageerror", lambda e: errors.append(f"PAGEERROR: {e}"))
            page.on("console", lambda m: errors.append(f"CONSOLE_ERR: {m.text}") if m.type == "error" else None)
            url = f"http://127.0.0.1:{port}/projects/smarter_than_the_beach/index.html"
            page.goto(url, wait_until="networkidle")
            page.wait_for_function("window.__SCENE_READY === true", timeout=25000)
            for i in range(FRAMES):
                ts = i / FPS
                page.evaluate(f"window.renderFrame({ts:.5f})")
                png = page.screenshot(type="png")
                ff.stdin.write(png)
                if i % 60 == 0 or i == FRAMES - 1:
                    print(f"FRAME {i + 1}/{FRAMES} (t={ts:.2f}s) elapsed={time.time() - t0:.1f}s", flush=True)
            browser.close()
    finally:
        httpd.shutdown()
        ff.stdin.close()
        ff.wait()

    if ff.returncode != 0:
        raise RuntimeError(f"ffmpeg failed with code {ff.returncode}")
    if errors:
        print("ERRORS FOUND:", errors)
    print(f"DONE: {OUT_MP4.name} ({FRAMES} frames @ {FPS}fps, {DUR:.2f}s) in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--full", action="store_true")
    args = ap.parse_args()
    if args.full:
        run_full()
    else:
        run_preview()
