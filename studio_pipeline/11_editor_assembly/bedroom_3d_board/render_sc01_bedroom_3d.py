import functools
import http.server
import socketserver
import subprocess
import threading
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(r"c:\Users\hp\Desktop\My stuff\Work\My Work Studio\studio_pipeline")
SERVE_ROOT = ROOT / "11_editor_assembly"
OUT_MP4 = ROOT / "assets_final" / "scenes" / "SC-01_bedroom_3d_animated.mp4"
MASTER_AUDIO = ROOT / "11_editor_assembly" / "exports" / "PRJ-001_master_audio.wav"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

FPS = 16  # crisp smooth preview render, interpolated to 24fps in ffmpeg
DUR = 10.592
FRAMES = int(round(DUR * FPS))  # 169 frames

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args): pass

class ThreadedTCPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    daemon_threads = True
    allow_reuse_address = True

httpd = ThreadedTCPServer(("127.0.0.1", 0), functools.partial(QuietHandler, directory=str(SERVE_ROOT)))
port = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()

t0 = time.time()
ff = subprocess.Popen([
    "ffmpeg", "-y", "-v", "error",
    "-f", "image2pipe", "-vcodec", "mjpeg", "-r", str(FPS), "-i", "pipe:0",
    "-ss", "0.0", "-t", f"{DUR:.3f}", "-i", str(MASTER_AUDIO),
    "-map", "0:v:0", "-map", "1:a:0",
    "-r", "24",
    "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
    "-movflags", "+faststart", "-shortest",
    str(OUT_MP4)
], stdin=subprocess.PIPE)

try:
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=CHROME, headless=True,
            args=["--use-gl=angle", "--use-angle=swiftshader-webgl", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]
        )
        page = browser.new_page(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
        page.goto(f"http://127.0.0.1:{port}/bedroom_3d_board/index.html", wait_until="load")
        page.wait_for_function("window.__BOARD_READY === true", timeout=90000)
        for i in range(FRAMES):
            t = i / FPS
            page.evaluate(f"window.renderTime({t:.5f})")
            jpg = page.screenshot(type="jpeg", quality=92)
            ff.stdin.write(jpg)
            if i % 20 == 0:
                print(f"FRAME {i}/{FRAMES} (t={t:.2f}s) elapsed={time.time()-t0:.1f}s", flush=True)
        browser.close()
finally:
    httpd.shutdown()
    ff.stdin.close()
    ff.wait()

if ff.returncode != 0:
    raise RuntimeError(f"ffmpeg failed: {ff.returncode}")

# Extract 4 beat snapshots aligned to upgraded camera timings
for name, ts in [("s1_wake", 2.0), ("s2_notice", 4.7), ("s3_phone", 7.3), ("s4_shards", 9.8)]:
    snap = SERVE_ROOT / "bedroom_3d_board" / "previews" / f"anim_{name}.png"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(ts), "-i", str(OUT_MP4), "-frames:v", "1", str(snap)], check=True)

print(f"DONE: {OUT_MP4.name} ({FRAMES} frames @ {FPS}fps, {DUR:.2f}s) in {time.time()-t0:.1f}s")
