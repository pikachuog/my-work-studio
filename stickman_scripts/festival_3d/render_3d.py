"""V2 Headless Three.js R15 Roblox-style 3D Renderer (30 FPS matching @onca_yt!).

CLI:
    python render_3d.py --showcase       # Render V2 R15 cast sheets + 7-scene preview grid
    python render_3d.py --motion-audit   # Render 8-frame motion strips (Clips 1, 5, 6)
    python render_3d.py --render         # Render full 90.0s @ 30fps -> 1280x720 H.264 MP4
"""

import argparse, functools, http.server, io, json, os, socketserver, subprocess, threading, time
from PIL import Image
from playwright.sync_api import sync_playwright

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(BASE_DIR, "out")
VO_DIR = os.path.join(BASE_DIR, "vo")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(VO_DIR, exist_ok=True)

FPS = 30  # Exact match to @onca_yt Shorts frame rate (verified via ffprobe: 30/1!)
DURATION = 90.0
TOTAL_FRAMES = int(round(DURATION * FPS))  # 2,700 frames

CLIPS = [
    (0,  0.0, 13.0, "CLIP 1 · FESTIVAL NIGHT"),
    (1, 13.0, 26.0, "CLIP 2 · THE DISAPPEARANCE"),
    (2, 26.0, 39.0, "CLIP 3 · SOFIA'S PHOTOS"),
    (3, 39.0, 52.0, "CLIP 4 · THE HIDDEN LIST"),
    (4, 52.0, 65.0, "CLIP 5 · THE SECRET TUNNEL"),
    (5, 65.0, 78.0, "CLIP 6 · THE RESCUE"),
    (6, 78.0, 90.0, "CLIP 7 · LOCK. LOCK. LOCK."),
]


def _start_server():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=BASE_DIR)
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, httpd.server_address[1]


def _load_captions():
    p = os.path.join(VO_DIR, "manifest.json")
    return json.load(open(p, encoding="utf-8")).get("captions", []) if os.path.exists(p) else []


def _caption_at(caps, t):
    for c in caps:
        if c["start"] <= t <= c["end"]:
            return c["html"]
    return ""


def _clip_for_time(t):
    for idx, t0, t1, lbl in CLIPS:
        if t0 <= t < t1:
            return idx, t - t0, lbl
    return CLIPS[-1][0], t - CLIPS[-1][1], CLIPS[-1][3]


def _launch_browser(p):
    return p.chromium.launch(
        channel="msedge",
        args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--disable-gpu-sandbox"],
    )


def do_showcase():
    httpd, port = _start_server()
    with sync_playwright() as p:
        b = _launch_browser(p)
        page = b.new_page(viewport={"width": 1280, "height": 720})
        page.goto(f"http://127.0.0.1:{port}/app.html?w=1280&h=720", wait_until="domcontentloaded")
        page.wait_for_function("window.__READY__ === true", timeout=30000)
        for row in (0, 1):
            page.evaluate(f"window.renderShowcase({row})")
            page.wait_for_timeout(120)
            p_out = os.path.join(OUT_DIR, f"characters_3d_v2_cast_{row+1}.png")
            page.screenshot(path=p_out)
            print(f"Saved {p_out}")
        b.close()
    httpd.shutdown()


def do_motion_audit():
    httpd, port = _start_server()
    with sync_playwright() as p:
        b = _launch_browser(p)
        page = b.new_page(viewport={"width": 960, "height": 540})
        page.goto(f"http://127.0.0.1:{port}/app.html?w=960&h=540", wait_until="domcontentloaded")
        page.wait_for_function("window.__READY__ === true", timeout=30000)
        for clip_idx, nm in [(0, "clip1_festival"), (4, "clip5_tunnel"), (5, "clip6_rescue")]:
            sheet = Image.new("RGB", (4 * 480, 2 * 270), (7, 11, 20))
            for i, tl in enumerate([0.8, 2.2, 4.0, 5.8, 7.0, 8.2, 9.6, 11.2]):
                page.evaluate("(args) => window.renderMovieFrame(args[0], args[1], args[2], args[3], args[4])",
                              [clip_idx, tl, "", f"t={tl:.1f}s", False])
                png = page.screenshot()
                sheet.paste(Image.open(io.BytesIO(png)).resize((480, 270), Image.Resampling.BILINEAR),
                            ((i % 4) * 480, (i // 4) * 270))
            out_p = os.path.join(OUT_DIR, f"motion_v2_{nm}.png")
            sheet.save(out_p)
            print(f"Saved {out_p}")
        b.close()
    httpd.shutdown()


def do_render():
    caps = _load_captions()
    httpd, port = _start_server()
    out_mp4 = os.path.join(OUT_DIR, "festival_3d_silent.mp4")
    cmd = [
        "ffmpeg", "-y", "-v", "warning",
        "-f", "image2pipe", "-vcodec", "png", "-r", str(FPS), "-i", "-",
        "-vf", "scale=1280:720:flags=lanczos",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709",
        "-color_trc", "bt709", "-color_range", "tv",
        "-x264-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709",
        "-tag:v", "avc1", "-movflags", "+faststart",
        out_mp4,
    ]
    print(f"Rendering V2 30fps 3D movie: {TOTAL_FRAMES} frames ({DURATION:.1f}s @ {FPS}fps -> 1280x720)...")
    t_start = time.time()
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b = _launch_browser(p)
        page = b.new_page(viewport={"width": 960, "height": 540})
        page.goto(f"http://127.0.0.1:{port}/app.html?w=960&h=540", wait_until="domcontentloaded")
        page.wait_for_function("window.__READY__ === true", timeout=30000)
        for fi in range(TOTAL_FRAMES):
            t = fi / FPS
            idx, t_loc, _lbl = _clip_for_time(t)
            cap = _caption_at(caps, t)
            show_moral = (t >= 86.2)
            page.evaluate("(args) => window.renderMovieFrame(args[0], args[1], args[2], args[3], args[4])",
                          [idx, t_loc, cap if not show_moral else "", "", show_moral])
            proc.stdin.write(page.screenshot(type="png"))
            if (fi + 1) % 300 == 0 or (fi + 1) == TOTAL_FRAMES:
                el = time.time() - t_start
                fps_r = (fi + 1) / max(el, 1e-6)
                print(f"  {fi+1}/{TOTAL_FRAMES} ({100*(fi+1)/TOTAL_FRAMES:5.1f}%) | {fps_r:5.2f} fps | el {el:5.1f}s | ETA {(TOTAL_FRAMES-(fi+1))/max(fps_r,1e-6):5.1f}s", flush=True)
        b.close()
    proc.stdin.close()
    rc = proc.wait()
    httpd.shutdown()
    if rc != 0:
        raise RuntimeError(f"FFmpeg exit {rc}")
    print(f"DONE in {time.time()-t_start:.1f}s -> {out_mp4} ({os.path.getsize(out_mp4)/1048576:.2f} MB)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--showcase", action="store_true")
    ap.add_argument("--motion-audit", action="store_true")
    ap.add_argument("--render", action="store_true")
    args = ap.parse_args()
    if args.showcase:
        do_showcase()
    if args.motion_audit:
        do_motion_audit()
    if args.render:
        do_render()
