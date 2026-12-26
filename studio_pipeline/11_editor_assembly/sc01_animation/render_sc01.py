import subprocess
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(r"c:\Users\hp\Desktop\My stuff\Work\My Work Studio\studio_pipeline")
HTML = Path(__file__).resolve().parent / "index.html"
OUT_MP4 = ROOT / "assets_final" / "scenes" / "SC-01_animated_preview.mp4"
MASTER_AUDIO = ROOT / "11_editor_assembly" / "exports" / "PRJ-001_master_audio.wav"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

FPS = 30
DUR = 10.592
FRAMES = int(round(DUR * FPS))  # 318 frames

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

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=CHROME, headless=True)
    page = browser.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
    page.goto(HTML.as_uri(), wait_until="load")
    for i in range(FRAMES):
        t = i / FPS
        page.evaluate(f"window.renderFrame({t:.5f})")
        png = page.screenshot(type="png")
        ff.stdin.write(png)
        if i in (0, 60, 120, 180, 240, 300):
            print(f"FRAME {i}/{FRAMES} (t={t:.2f}s) elapsed={time.time()-t0:.1f}s")
    browser.close()

ff.stdin.close()
ff.wait()
if ff.returncode != 0:
    raise RuntimeError(f"ffmpeg failed with code {ff.returncode}")

# Save 3 spot-check snapshots for visual QA verification
for label, ts in [("beat1_wake", 1.2), ("beat2_phone_alert", 3.95), ("beat3_portal_ui", 8.85)]:
    snap = Path(__file__).resolve().parent / f"qa_{label}.png"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-ss", str(ts), "-i", str(OUT_MP4),
        "-frames:v", "1", str(snap)
    ], check=True)

print(f"DONE: {OUT_MP4.name} ({FRAMES} frames, {DUR:.2f}s) in {time.time()-t0:.1f}s")
