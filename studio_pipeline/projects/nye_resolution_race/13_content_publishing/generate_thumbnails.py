"""Generate 3 real 1280x720 thumbnail PNGs for `nye_resolution_race`.
  1. thumb_opt1_video_derived_a.png  (S02 barbell strain vs calm pushups high-contrast split)
  2. thumb_opt2_video_derived_b.png  (S06 DEC 31 2027 fireworks + confetti golden podium vs 2028: 5 AM!!)
  3. thumb_opt3_editorial_concept.png (Bespoke Creative Director's minimalist editorial 3D concept)
"""
import functools
import http.server
import os
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright

PUB_DIR = Path(__file__).resolve().parent
PROJECT_DIR = PUB_DIR.parent


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def _start_server():
    handler = functools.partial(_QuietHandler, directory=str(PROJECT_DIR))
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, httpd.server_address[1]


def main():
    httpd, port = _start_server()
    with sync_playwright() as p:
        b = p.chromium.launch(
            channel="msedge",
            args=[
                "--use-gl=angle",
                "--use-angle=swiftshader",
                "--enable-unsafe-swiftshader",
                "--disable-gpu-sandbox",
            ],
        )
        page = b.new_page(viewport={"width": 1280, "height": 720})
        page.on("pageerror", lambda e: print(f"[PAGEERROR] {e}", flush=True))

        # Option 1 & Option 2 from the real Three.js diorama in 16:9 framing (hide bottom captions for crisp thumbnails)
        page.goto(f"http://127.0.0.1:{port}/09_video_generation/app.html?w=1280&h=720", wait_until="commit", timeout=60000)
        page.wait_for_function("window.__READY__ === true", timeout=60000)
        page.evaluate("document.getElementById('caption-wrap').style.display = 'none';")

        # Option 1: S02 barbell strain vs calm pushups (t = 9.2s)
        page.evaluate("window.renderFrame(9.2)")
        page.wait_for_timeout(80)
        p1 = PUB_DIR / "thumb_opt1_video_derived_a.png"
        page.screenshot(path=str(p1))
        print(f"Saved {p1}", flush=True)

        # Option 2: S06 DEC 31 2027 fireworks + confetti golden podium vs 2028: 5 AM!! (t = 39.2s)
        page.evaluate("window.renderFrame(39.2)")
        page.wait_for_timeout(80)
        p2 = PUB_DIR / "thumb_opt2_video_derived_b.png"
        page.screenshot(path=str(p2))
        print(f"Saved {p2}", flush=True)

        # Option 3: Bespoke Creative Director's Editorial Concept
        page.goto(f"http://127.0.0.1:{port}/13_content_publishing/thumb_editorial.html", wait_until="commit", timeout=60000)
        page.wait_for_function("window.__READY__ === true", timeout=60000)
        page.wait_for_timeout(80)
        p3 = PUB_DIR / "thumb_opt3_editorial_concept.png"
        page.screenshot(path=str(p3))
        print(f"Saved {p3}", flush=True)

        b.close()
    httpd.shutdown()
    print("ALL 3 THUMBNAILS GENERATED!", flush=True)


if __name__ == "__main__":
    main()
