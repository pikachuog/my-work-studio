import functools, http.server, socketserver, subprocess, threading, time
from pathlib import Path
from playwright.sync_api import sync_playwright

PROJ = Path(__file__).resolve().parent
ROOT = PROJ.parent.parent
EX = PROJ / "11_editor_assembly" / "exports"
AUDIO = EX / "audio_master.wav"
OUT = PROJ / "assets_final" / "smarter_than_the_beach_FULL_MASTER.mp4"
FPS = 30

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(ROOT)))
port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
c0 = EX / "_chunk_0.mp4"
t0 = time.time()
ff = subprocess.Popen([
    "ffmpeg", "-y", "-v", "error",
    "-f", "image2pipe", "-vcodec", "mjpeg", "-r", str(FPS), "-i", "pipe:0",
    "-c:v", "libx264", "-preset", "fast", "-crf", "16",
    "-pix_fmt", "yuv420p", "-tag:v", "avc1",
    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
    "-x264-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709",
    str(c0),
], stdin=subprocess.PIPE)

try:
    with sync_playwright() as p:
        b = p.chromium.launch(
            executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe", headless=True,
            args=["--use-gl=angle", "--use-angle=swiftshader-webgl", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]
        )
        pg = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        pg.goto(f"http://127.0.0.1:{port}/projects/smarter_than_the_beach/09_video_generation/scene/index.html", wait_until="networkidle")
        pg.wait_for_function("window.__SCENE_READY === true", timeout=30000)
        for i in range(0, 695):
            pg.evaluate(f"window.renderFrame({i / FPS:.5f})")
            ff.stdin.write(pg.screenshot(type="jpeg", quality=94))
            if (i + 1) % 100 == 0 or i == 694:
                print(f"[W0] {i + 1}/695 (t={i / FPS:.1f}s) elapsed={time.time() - t0:.1f}s", flush=True)
        b.close()
finally:
    srv.shutdown()
    ff.stdin.close()
    ff.wait()

assert ff.returncode == 0, f"ffmpeg failed: {ff.returncode}"
ct = EX / "_chunks.txt"
ct.write_text("\n".join(f"file '{(EX / f'_chunk_{k}.mp4').as_posix()}'" for k in (0, 1, 2)), encoding="utf-8")
subprocess.run([
    "ffmpeg", "-y", "-v", "error",
    "-f", "concat", "-safe", "0", "-i", str(ct),
    "-i", str(AUDIO),
    "-map", "0:v:0", "-map", "1:a:0",
    "-c:v", "copy",
    "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
    "-movflags", "+faststart", "-t", "69.440",
    str(OUT),
], check=True)
for k in (0, 1, 2):
    (EX / f"_chunk_{k}.mp4").unlink(missing_ok=True)
ct.unlink(missing_ok=True)
print(f"V3 MASTER MUXED CLEANLY in {time.time() - t0:.1f}s")
