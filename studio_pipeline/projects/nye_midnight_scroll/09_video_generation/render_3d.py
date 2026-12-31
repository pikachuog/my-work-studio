"""Headless Three.js 3D Stickman Renderer for nye_midnight_scroll (9:16 Vertical).

CLI:
    python render_3d.py --storyboard    # 6 keyframe PNGs + 3x2 labeled contact sheet
    python render_3d.py --motion-audit  # 12-frame 4x3 motion/camera/confetti audit sheet
    python render_3d.py --thumbs        # 3 high-res 1280x720 thumbnails (Options 1, 2, 3)
    python render_3d.py --preview10     # 10.0s LQ draft MP4 (540x960 @ 20fps)
    python render_3d.py --full          # Full 42.0s 1080x1920 @ 30fps (4 parallel workers, CRF 16)
"""

import argparse
import concurrent.futures
import functools
import http.server
import io
import math
import os
import socketserver
import struct
import subprocess
import threading
import time
import wave

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(BASE_DIR)
OUT_DIR = os.path.join(BASE_DIR, "out")
STORYBOARD_DIR = os.path.join(PROJECT_DIR, "03_storyboard")
QA_DIR = os.path.join(PROJECT_DIR, "06_qa_reports")
PUBLISH_DIR = os.path.join(PROJECT_DIR, "13_content_publishing")
for d in (OUT_DIR, STORYBOARD_DIR, QA_DIR, PUBLISH_DIR):
    os.makedirs(d, exist_ok=True)

STORYBOARD_SHOTS = [
    ("S01", 4.0, "S01 (0-6s) · 23:55 ROOFTOP SCROLL"),
    ("S02", 8.8, "S02 (6-13s) · 23:57 DISMISSIVE WAVE"),
    ("S03", 16.0, "S03 (13-20s) · 23:59 WALKING AWAY"),
    ("S04", 21.8, "S04 (20-25.5s) · 1% DEAD PHONE & EMPTY CHAIR"),
    ("S05", 33.1, "S05 (25.5-34s) · 03-02-01 SPRINT BACK"),
    ("S06", 39.6, "S06 (34-42s) · 2027 CONFETTI & FIREWORKS"),
]

MOTION_AUDIT_POINTS = [
    (1.4, "S01a · t=1.4s WALK OUT"),
    (4.6, "S01b · t=4.6s SEATED SCROLL"),
    (8.6, "S02a · t=8.6s OFFER & WAVE"),
    (11.6, "S02b · t=11.6s SAD HEAD DROP"),
    (15.6, "S03a · t=15.6s 23:59 STAND UP"),
    (18.0, "S03b · t=18.0s WALKING AWAY"),
    (21.4, "S04a · t=21.4s 1% RED FLASH"),
    (24.4, "S04b · t=24.4s EMPTY CHAIR"),
    (27.2, "S05a · t=27.2s SPRINT TO DOOR"),
    (32.8, "S05b · t=32.8s 01 CONVERGE"),
    (35.8, "S06a · t=35.8s 2027 BURST+CONFETTI"),
    (40.2, "S06b · t=40.2s FINALE END CARD"),
]


def _start_server():
    class QuietHandler(http.server.SimpleHTTPRequestHandler):
        def log_message(self, format, *args):
            pass

    handler = functools.partial(QuietHandler, directory=BASE_DIR)
    httpd = socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, httpd.server_address[1]


def _launch_browser(p):
    return p.chromium.launch(
        channel="msedge",
        args=[
            "--use-gl=angle",
            "--use-angle=swiftshader",
            "--enable-unsafe-swiftshader",
            "--disable-gpu-sandbox",
        ],
    )


def _load_font(size=20):
    try:
        return ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", size)
    except Exception:
        return ImageFont.load_default()


def do_storyboard():
    httpd, port = _start_server()
    tile_w, tile_h = 540, 960
    header_h = 64
    sheet = Image.new("RGB", (3 * tile_w, 2 * (tile_h + header_h)), (10, 14, 24))
    draw = ImageDraw.Draw(sheet)
    font = _load_font(22)

    with sync_playwright() as p:
        b = _launch_browser(p)
        page = b.new_page(viewport={"width": tile_w, "height": tile_h})
        page.goto(f"http://127.0.0.1:{port}/app.html?w={tile_w}&h={tile_h}", wait_until="domcontentloaded")
        page.wait_for_function("window.__READY__ === true", timeout=30000)
        for idx, (sid, t_sec, label) in enumerate(STORYBOARD_SHOTS):
            page.evaluate("(t) => window.renderFrame(t)", t_sec)
            page.wait_for_timeout(30)
            png_bytes = page.screenshot(type="png")
            shot_path = os.path.join(STORYBOARD_DIR, f"{sid}_keyframe.png")
            with open(shot_path, "wb") as f:
                f.write(png_bytes)
            img = Image.open(io.BytesIO(png_bytes)).convert("RGB")
            col, row = idx % 3, idx // 3
            ox, oy = col * tile_w, row * (tile_h + header_h)
            draw.rectangle([ox, oy, ox + tile_w - 1, oy + header_h - 1], fill=(18, 25, 44))
            draw.text((ox + 16, oy + 18), label, fill=(255, 232, 168), font=font)
            sheet.paste(img, (ox, oy + header_h))
        b.close()
    httpd.shutdown()

    sheet_path = os.path.join(STORYBOARD_DIR, "storyboard_3d_sheet.png")
    sheet.save(sheet_path)
    print(f"Saved storyboard contact sheet -> {sheet_path} ({sheet.size[0]}x{sheet.size[1]})")


def do_motion_audit():
    httpd, port = _start_server()
    vw, vh = 540, 960
    tw, th = 360, 640
    header_h = 48
    sheet = Image.new("RGB", (4 * tw, 3 * (th + header_h)), (10, 14, 24))
    draw = ImageDraw.Draw(sheet)
    font = _load_font(18)

    with sync_playwright() as p:
        b = _launch_browser(p)
        page = b.new_page(viewport={"width": vw, "height": vh})
        page.goto(f"http://127.0.0.1:{port}/app.html?w={vw}&h={vh}", wait_until="domcontentloaded")
        page.wait_for_function("window.__READY__ === true", timeout=30000)
        for idx, (t_sec, label) in enumerate(MOTION_AUDIT_POINTS):
            page.evaluate("(t) => window.renderFrame(t)", t_sec)
            page.wait_for_timeout(30)
            png_bytes = page.screenshot(type="png")
            img = Image.open(io.BytesIO(png_bytes)).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
            col, row = idx % 4, idx // 4
            ox, oy = col * tw, row * (th + header_h)
            draw.rectangle([ox, oy, ox + tw - 1, oy + header_h - 1], fill=(18, 25, 44))
            draw.text((ox + 12, oy + 12), label, fill=(255, 232, 168), font=font)
            sheet.paste(img, (ox, oy + header_h))
        b.close()
    httpd.shutdown()

    out_path = os.path.join(QA_DIR, "motion_camera_audit.png")
    sheet.save(out_path)
    print(f"Saved 12-frame motion & camera audit sheet -> {out_path} ({sheet.size[0]}x{sheet.size[1]})")


def do_thumbs():
    """Render 3 crisp 1280x720 thumbnails directly in Three.js."""
    httpd, port = _start_server()
    tw, th = 1280, 720
    with sync_playwright() as p:
        b = _launch_browser(p)
        page = b.new_page(viewport={"width": tw, "height": th})
        page.goto(f"http://127.0.0.1:{port}/app.html?w={tw}&h={th}", wait_until="domcontentloaded")
        page.wait_for_function("window.__READY__ === true", timeout=30000)

        # Option 1: Video-Derived A (S04 emotional 1% + empty chair)
        page.evaluate("window.renderFrame(21.6)")
        page.wait_for_timeout(60)
        p1 = os.path.join(PUBLISH_DIR, "thumb_opt1_video_derived_a.png")
        page.screenshot(path=p1)
        print(f"Saved Option 1 thumbnail -> {p1}")

        # Option 2: Video-Derived B (S06 2027 fireworks + massive confetti + sparklers, clean no end-card text)
        page.evaluate("window.renderFrame(36.8)")
        page.wait_for_timeout(60)
        p2 = os.path.join(PUBLISH_DIR, "thumb_opt2_video_derived_b.png")
        page.screenshot(path=p2)
        print(f"Saved Option 2 thumbnail -> {p2}")

        # Option 3: Bespoke Creative Director's Editorial Minimalist Concept (dead phone on snowy chair + 2027 fireworks & confetti)
        page.evaluate("window.renderThumb3()")
        page.wait_for_timeout(60)
        p3 = os.path.join(PUBLISH_DIR, "thumb_opt3_editorial_concept.png")
        page.screenshot(path=p3)
        print(f"Saved Option 3 thumbnail -> {p3}")

        b.close()
    httpd.shutdown()


def _render_chunk(args):
    chunk_idx, start_f, end_f, fps, vw, vh, out_w, out_h, port, seg_path = args
    cmd = [
        "ffmpeg", "-y", "-v", "warning",
        "-f", "image2pipe", "-vcodec", "mjpeg", "-r", str(fps), "-i", "-",
        "-vf", f"scale={out_w}:{out_h}:flags=lanczos",
        "-c:v", "libx264", "-preset", "medium", "-crf", "16",
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709",
        "-color_trc", "bt709", "-color_range", "tv",
        "-x264-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709",
        "-tag:v", "avc1",
        seg_path,
    ]
    t0 = time.time()
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b = _launch_browser(p)
        page = b.new_page(viewport={"width": vw, "height": vh})
        page.goto(f"http://127.0.0.1:{port}/app.html?w={vw}&h={vh}", wait_until="domcontentloaded")
        page.wait_for_function("window.__READY__ === true", timeout=45000)
        total = end_f - start_f
        for i, fi in enumerate(range(start_f, end_f)):
            t = fi / fps
            page.evaluate("(t) => window.renderFrame(t)", t)
            proc.stdin.write(page.screenshot(type="jpeg", quality=97))
            if (i + 1) % 60 == 0 or (i + 1) == total:
                el = time.time() - t0
                print(f"  [worker {chunk_idx}] {i+1}/{total} ({(i+1)/max(el,1e-6):.2f} fps)", flush=True)
        b.close()
    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"FFmpeg chunk {chunk_idx} exit {rc}")
    return seg_path


def do_full(workers=1):
    """Render full 42.0s 1080x1920 @ 30fps silent video master (720x1280 WebGL -> Lanczos 1080x1920, CRF 16)."""
    httpd, port = _start_server()
    fps = 30
    dur = 42.0
    total_frames = int(round(dur * fps))  # 1,260 frames
    vw, vh = 720, 1280
    out_w, out_h = 1080, 1920
    out_mp4 = os.path.join(OUT_DIR, "nye_midnight_scroll_1080x1920_30fps_silent.mp4")

    cmd = [
        "ffmpeg", "-y", "-v", "warning",
        "-f", "image2pipe", "-vcodec", "mjpeg", "-r", str(fps), "-i", "-",
        "-vf", f"scale={out_w}:{out_h}:flags=lanczos",
        "-c:v", "libx264", "-preset", "medium", "-crf", "16",
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709",
        "-color_trc", "bt709", "-color_range", "tv",
        "-x264-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709",
        "-tag:v", "avc1", "-movflags", "+faststart",
        out_mp4,
    ]
    print(f"Rendering FULL 42.0s 3D master ({total_frames} frames: {vw}x{vh} -> {out_w}x{out_h} @ {fps}fps)...", flush=True)
    t0 = time.time()
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b = _launch_browser(p)
        page = b.new_page(viewport={"width": vw, "height": vh})
        page.goto(f"http://127.0.0.1:{port}/app.html?w={vw}&h={vh}", wait_until="domcontentloaded")
        page.wait_for_function("window.__READY__ === true", timeout=45000)
        for fi in range(total_frames):
            t = fi / fps
            page.evaluate("(t) => window.renderFrame(t)", t)
            proc.stdin.write(page.screenshot(type="jpeg", quality=97))
            if (fi + 1) % 90 == 0 or (fi + 1) == total_frames:
                el = time.time() - t0
                fps_r = (fi + 1) / max(el, 1e-6)
                print(
                    f"  full {fi+1}/{total_frames} ({100*(fi+1)/total_frames:5.1f}%) | "
                    f"{fps_r:5.2f} fps | el {el:5.1f}s | ETA {(total_frames-(fi+1))/max(fps_r,1e-6):5.1f}s",
                    flush=True,
                )
        b.close()
    proc.stdin.close()
    rc = proc.wait()
    httpd.shutdown()
    if rc != 0:
        raise RuntimeError(f"FFmpeg full render exit {rc}")
    print(f"DONE full 1080x1920 render in {time.time()-t0:.1f}s -> {out_mp4} ({os.path.getsize(out_mp4)/1048576:.2f} MB)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--storyboard", action="store_true")
    ap.add_argument("--motion-audit", action="store_true")
    ap.add_argument("--thumbs", action="store_true")
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()
    if args.storyboard:
        do_storyboard()
    if args.motion_audit:
        do_motion_audit()
    if args.thumbs:
        do_thumbs()
    if args.full:
        do_full(workers=args.workers)
