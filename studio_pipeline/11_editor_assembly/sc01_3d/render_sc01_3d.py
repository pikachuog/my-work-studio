import functools
import http.server
import socketserver
import subprocess
import threading
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(r"c:\Users\hp\Desktop\My stuff\Work\My Work Studio\studio_pipeline")
SERVE_DIR = Path(__file__).resolve().parent
OUT_MP4 = ROOT / "assets_final" / "scenes" / "SC-01_3d_preview.mp4"
MASTER_AUDIO = ROOT / "11_editor_assembly" / "exports" / "PRJ-001_master_audio.wav"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

FPS = 30
DUR = 10.592
FRAMES = int(round(DUR * FPS))  # 318 frames

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

handler = functools.partial(QuietHandler, directory=str(SERVE_DIR))
httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
port = httpd.server_address[1]
srv_thread = threading.Thread(target=httpd.serve_forever, daemon=True)
srv_thread.start()

t0 = time.time()
ff = subprocess.Popen([
    "ffmpeg", "-y", "-v", "error",
    "-f", "image2pipe", "-vcodec", "png", "-r", str(FPS), "-i", "pipe:0",
    "-ss", "0.0", "-t", f"{DUR:.3f}", "-i", str(MASTER_AUDIO),
    "-map", "0:v:0", "-map", "1:a:0",
    "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
    "-movflags", "+faststart", "-shortest",
    str(OUT_MP4)
], stdin=subprocess.PIPE)

try:
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=CHROME,
            headless=True,
            args=["--use-gl=angle", "--use-angle=swiftshader-webgl", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]
        )
        page = browser.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.goto(f"http://127.0.0.1:{port}/index.html", wait_until="networkidle")
        page.wait_for_function("window.__SCENE_READY === true", timeout=20000)
        if errors:
            print("PAGE ERRORS:", errors)
        for i in range(FRAMES):
            t = i / FPS
            page.evaluate(f"window.renderFrame({t:.5f})")
            png = page.screenshot(type="png")
            ff.stdin.write(png)
            if i in (0, 60, 120, 180, 240, 300):
                print(f"FRAME {i}/{FRAMES} (t={t:.2f}s) elapsed={time.time()-t0:.1f}s", flush=True)
        browser.close()
finally:
    httpd.shutdown()
    ff.stdin.close()
    ff.wait()

if ff.returncode != 0:
    raise RuntimeError(f"ffmpeg failed with code {ff.returncode}")

for label, ts in [("beat1_bed_orbit", 1.2), ("beat2_phone_rise", 4.1), ("beat3_dream_tunnel", 8.6)]:
    snap = SERVE_DIR / f"qa_{label}.png"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(ts), "-i", str(OUT_MP4), "-frames:v", "1", str(snap)], check=True)

print(f"DONE: {OUT_MP4.name} ({FRAMES} frames, {DUR:.2f}s) in {time.time()-t0:.1f}s")
