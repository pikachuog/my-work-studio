import argparse
import functools
import http.server
import socketserver
import subprocess
import threading
import time
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

ROOT = Path(r"c:\Users\hp\Desktop\My stuff\Work\My Work Studio\studio_pipeline")
# Serve from studio_pipeline/11_editor_assembly so /bedroom_3d_board, /sc01_3d, and /full_movie all resolve cleanly!
SERVE_ROOT = ROOT / "11_editor_assembly"
PREV_DIR = SERVE_ROOT / "full_movie" / "previews"
PREV_DIR.mkdir(parents=True, exist_ok=True)
MASTER_AUDIO = SERVE_ROOT / "exports" / "PRJ-001_master_audio.wav"
OUT_MP4 = ROOT / "assets_final" / "PRJ-001_FINAL_3D_ANIMATED.mp4"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args): pass

class ThreadedTCPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    daemon_threads = True
    allow_reuse_address = True

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--board-only", action="store_true", help="Render 12-shot 5-scene storyboard sheet only")
    ap.add_argument("--fps", type=int, default=12, help="Capture FPS (output interpolated to 24fps)")
    args = ap.parse_args()

    httpd = ThreadedTCPServer(("127.0.0.1", 0), functools.partial(QuietHandler, directory=str(SERVE_ROOT)))
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    t0 = time.time()
    try:
        with sync_playwright() as p:
            br = p.chromium.launch(
                executable_path=CHROME, headless=True,
                args=["--use-gl=angle", "--use-angle=swiftshader-webgl", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]
            )
            pg = br.new_page(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.on("response", lambda r: errs.append(f"HTTP {r.status} {r.url}") if r.status >= 400 and "favicon" not in r.url else None)
            pg.goto(f"http://127.0.0.1:{port}/full_movie/index.html", wait_until="load")
            pg.wait_for_function("window.__MOVIE_READY === true", timeout=120000)

            if args.board_only:
                shots = pg.evaluate("window.BOARD_TIMES")
                paths = []
                for fname, ts in shots:
                    pg.evaluate(f"window.renderTime({ts:.3f})")
                    pg.wait_for_timeout(120)
                    out_p = PREV_DIR / fname
                    pg.screenshot(path=str(out_p))
                    paths.append((fname, ts, out_p))
                    print(f"SHOT: {fname} (t={ts:.1f}s) elapsed={time.time()-t0:.1f}s", flush=True)
                # Stitch crisp 3x4 contact sheet (1920x1540)
                tw, th, pad, hh = 640, 360, 16, 76
                sheet = Image.new("RGB", (tw*3+pad*4, hh+th*4+pad*5), (8, 12, 22))
                dr = ImageDraw.Draw(sheet)
                fp = Path("C:/Windows/Fonts/segoeuib.ttf")
                ft = ImageFont.truetype(str(fp), 32) if fp.exists() else ImageFont.load_default()
                dr.text((pad, 20), "PRJ-001  ·  FULL 5-SCENE 3D EXPLAINER STORYBOARD  (Realistic Ethan · Subtitles · 2048/1536 Shadows)", fill=(248,250,252), font=ft)
                for idx, (fname, ts, pth) in enumerate(paths):
                    im = Image.open(pth).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
                    col, row = idx % 3, idx // 3
                    sheet.paste(im, (pad + col*(tw+pad), hh + pad + row*(th+pad)))
                b_out = PREV_DIR / "FULL_MOVIE_STORYBOARD.png"
                sheet.save(b_out)
                print(f"BOARD SAVED: {b_out} | ERRORS: {errs} | {time.time()-t0:.1f}s")
            else:
                import json
                sched = json.loads((ROOT / "08_music/_scene_schedule.json").read_text(encoding="utf-8"))
                dur = sched["total_sec"]
                fps = args.fps
                total_frames = int(round(dur * fps))
                print(f"RENDERING FULL MOVIE: {dur:.3f}s | {total_frames} frames @ {fps}fps -> 24fps H.264...", flush=True)
                ff = subprocess.Popen([
                    "ffmpeg", "-y", "-v", "error",
                    "-f", "image2pipe", "-vcodec", "mjpeg", "-r", str(fps), "-i", "pipe:0",
                    "-i", str(MASTER_AUDIO),
                    "-map", "0:v:0", "-map", "1:a:0",
                    "-r", "24",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-movflags", "+faststart", "-shortest",
                    str(OUT_MP4)
                ], stdin=subprocess.PIPE)
                for i in range(total_frames):
                    ts = i / fps
                    pg.evaluate(f"window.renderTime({ts:.5f})")
                    jpg = pg.screenshot(type="jpeg", quality=92)
                    ff.stdin.write(jpg)
                    if i % 40 == 0 or i == total_frames - 1:
                        print(f"FRAME {i}/{total_frames} (t={ts:.2f}s / {dur:.2f}s) elapsed={time.time()-t0:.1f}s", flush=True)
                ff.stdin.close()
                ff.wait()
                if ff.returncode != 0:
                    raise RuntimeError(f"ffmpeg exited {ff.returncode}")
                print(f"FINAL MOVIE DONE: {OUT_MP4} | ERRORS: {errs} | {time.time()-t0:.1f}s")
            br.close()
    finally:
        httpd.shutdown()

if __name__ == "__main__":
    main()
