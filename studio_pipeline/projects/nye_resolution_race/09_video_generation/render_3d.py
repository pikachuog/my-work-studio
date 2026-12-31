"""Headless Three.js 3D Stickman Renderer for `nye_resolution_race` (9:16 Vertical).

CLI:
    python render_3d.py --storyboard   # 6 keyframes (S01..S06 @ 540x960) + 3x2 labeled contact sheet
    python render_3d.py --preview10    # 10.0s low-quality draft MP4 (540x960 @ 20fps, CRF 28 + draft SFX)
    python render_3d.py --full         # Full 42.0s high-quality render (1080x1920 @ 30fps, CRF 18)
"""

import argparse
import functools
import http.server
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
STORYBOARD_DIR = os.path.join(PROJECT_DIR, "03_storyboard")
QA_DIR = os.path.join(PROJECT_DIR, "06_qa_reports")
OUT_DIR = os.path.join(BASE_DIR, "out")
os.makedirs(STORYBOARD_DIR, exist_ok=True)
os.makedirs(QA_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

AUDIT_FRAMES = [
    ("S01a", 0.6,  "S01 START · 0.6s"),
    ("S01b", 4.5,  "S01 END · 4.5s"),
    ("S02a", 7.2,  "S02 PUSHUP DOWN · 7.2s"),
    ("S02b", 11.6, "S02 STAND SMILE · 11.6s"),
    ("S03a", 14.3, "S03 BARBELL DROP · 14.3s"),
    ("S03b", 18.2, "S03 RAINY COUCH · 18.2s"),
    ("S04a", 21.4, "S04 FEB 1 SLAM · 21.4s"),
    ("S04b", 23.8, "S04 SILENCE HOLD · 23.8s"),
    ("S05a", 26.5, "S05 MAR 15 ORBIT · 26.5s"),
    ("S05b", 33.0, "S05 OCT 15 PEAK · 33.0s"),
    ("S06a", 35.8, "S06 FINALE START · 35.8s"),
    ("S06b", 40.5, "S06 CONFETTI + FW · 40.5s"),
]

SHOTS = [
    ("S01", 2.6,  "S01 · 0.0–6.0s · JAN 1 KICKOFF"),
    ("S02", 9.5,  "S02 · 6.0–13.0s · HYPE VS TINY HABIT"),
    ("S03", 17.5, "S03 · 13.0–21.0s · RAINY TUESDAY"),
    ("S04", 23.0, "S04 · 21.0–25.0s · FEB 1 (SILENCE BEAT)"),
    ("S05", 32.0, "S05 · 25.0–34.5s · OCT 15 COMPOUNDING"),
    ("S06", 39.0, "S06 · 34.5–42.0s · DEC 31 PAYOFF"),
]


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def _start_server():
    handler = functools.partial(_QuietHandler, directory=BASE_DIR)
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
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


def _load_font(size=24):
    for name in ("segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"):
        for root in (r"C:\Windows\Fonts", "/usr/share/fonts/truetype/dejavu"):
            fp = os.path.join(root, name)
            if os.path.exists(fp):
                return ImageFont.truetype(fp, size)
    return ImageFont.load_default()


def _synthesize_draft_preview_wav(wav_path, duration=10.0, sr=48000):
    """Generate a crisp, upbeat 10.0s draft chime/beat SFX WAV (pure stdlib)."""
    n_samples = int(duration * sr)
    # Upbeat marimba/chime notes (C5, E5, G5, A5, C6) on 0.5s grid + whoosh at 6.0s
    notes = [523.25, 659.25, 783.99, 659.25, 880.00, 783.99, 659.25, 587.33]
    buf = bytearray()
    for i in range(n_samples):
        t = i / sr
        val = 0.0
        # Rhythmic marimba plucks every 0.5s
        beat_idx = int(t / 0.5)
        bt = t - beat_idx * 0.5
        freq = notes[beat_idx % len(notes)]
        env = math.exp(-bt * 9.5) * (1.0 - math.exp(-bt * 180.0))
        val += 0.24 * env * (math.sin(2 * math.pi * freq * bt) + 0.25 * math.sin(4 * math.pi * freq * bt))

        # Subtle kick thump on 1.0s beats
        kt = t - int(t)
        if kt < 0.14:
            k_env = math.exp(-kt * 26.0)
            k_freq = 120.0 * math.exp(-kt * 14.0) + 46.0
            val += 0.22 * k_env * math.sin(2 * math.pi * k_freq * kt)

        # Crisp chime accent at t=0.05s (Jan 1) and t=6.0s (S02 cut)
        for accent_t, afreq in ((0.05, 1046.5), (6.0, 1174.66)):
            if t >= accent_t and t < accent_t + 0.45:
                dt = t - accent_t
                a_env = math.exp(-dt * 6.0)
                val += 0.18 * a_env * math.sin(2 * math.pi * afreq * dt)

        # Gentle fade-out last 0.4s
        if t > duration - 0.4:
            val *= max(0.0, (duration - t) / 0.4)

        sample = max(-32767, min(32767, int(val * 32767)))
        buf += struct.pack("<h", sample)

    with wave.open(wav_path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(buf)


def do_storyboard():
    httpd, port = _start_server()
    tile_w, tile_h = 540, 960
    pad = 24
    header_h = 46
    title_h = 74

    sheet_w = 3 * tile_w + 4 * pad
    sheet_h = title_h + 2 * (tile_h + header_h + pad) + pad
    sheet = Image.new("RGB", (sheet_w, sheet_h), (15, 23, 42))
    draw = ImageDraw.Draw(sheet)
    title_font = _load_font(34)
    label_font = _load_font(22)

    draw.text(
        (pad, 20),
        "NYE RESOLUTION RACE — TRUE 3D STICKMAN STORYBOARD (S01–S06 · 9:16)",
        fill=(248, 250, 252),
        font=title_font,
    )

    with sync_playwright() as p:
        b = _launch_browser(p)
        page = b.new_page(viewport={"width": tile_w, "height": tile_h})
        page.on("pageerror", lambda err: print(f"[PAGEERROR] {err}", flush=True))
        page.on("console", lambda msg: print(f"[CONSOLE {msg.type}] {msg.text}", flush=True) if msg.type == "error" else None)
        page.goto(f"http://127.0.0.1:{port}/app.html?w={tile_w}&h={tile_h}", wait_until="commit", timeout=60000)
        page.wait_for_function("window.__READY__ === true", timeout=60000)

        for idx, (sid, ts, label) in enumerate(SHOTS):
            page.evaluate(f"window.renderFrame({ts})")
            page.wait_for_timeout(60)
            shot_path = os.path.join(STORYBOARD_DIR, f"{sid}.png")
            page.screenshot(path=shot_path)
            img = Image.open(shot_path).convert("RGB")

            col = idx % 3
            row = idx // 3
            x0 = pad + col * (tile_w + pad)
            y0 = title_h + row * (tile_h + header_h + pad)

            # Header bar
            draw.rectangle([x0, y0, x0 + tile_w, y0 + header_h], fill=(30, 41, 59))
            draw.text((x0 + 14, y0 + 10), label, fill=(253, 224, 71), font=label_font)
            sheet.paste(img, (x0, y0 + header_h))
            print(f"Saved keyframe {shot_path} (t={ts:.1f}s)")

        b.close()
    httpd.shutdown()

    sheet_path = os.path.join(STORYBOARD_DIR, "storyboard_3d_sheet.png")
    sheet.save(sheet_path)
    print(f"Saved storyboard contact sheet -> {sheet_path} ({sheet_w}x{sheet_h})")
    return sheet_path


def do_preview10():
    w, h, fps, dur = 540, 960, 20, 10.0
    total_frames = int(round(dur * fps))
    wav_path = os.path.join(OUT_DIR, "draft_preview_10s_sfx.wav")
    out_mp4 = os.path.join(OUT_DIR, "nye_resolution_race_preview_10s_lq.mp4")

    _synthesize_draft_preview_wav(wav_path, duration=dur)
    httpd, port = _start_server()

    cmd = [
        "ffmpeg", "-y", "-v", "warning",
        "-f", "image2pipe", "-vcodec", "png", "-r", str(fps), "-i", "-",
        "-i", wav_path,
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "28",
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709",
        "-color_trc", "bt709", "-color_range", "tv",
        "-c:a", "aac", "-b:a", "128k", "-shortest",
        "-tag:v", "avc1", "-movflags", "+faststart",
        out_mp4,
    ]
    print(f"Rendering 10s LQ preview: {total_frames} frames ({w}x{h} @ {fps}fps)...")
    t0 = time.time()
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b = _launch_browser(p)
        page = b.new_page(viewport={"width": w, "height": h})
        page.on("pageerror", lambda err: print(f"[PAGEERROR] {err}", flush=True))
        page.goto(f"http://127.0.0.1:{port}/app.html?w={w}&h={h}", wait_until="commit", timeout=60000)
        page.wait_for_function("window.__READY__ === true", timeout=60000)

        for fi in range(total_frames):
            t = fi / fps
            page.evaluate(f"window.renderFrame({t:.4f})")
            proc.stdin.write(page.screenshot(type="png"))
            if (fi + 1) % 50 == 0 or (fi + 1) == total_frames:
                el = time.time() - t0
                print(f"  preview10: {fi+1}/{total_frames} ({100*(fi+1)/total_frames:5.1f}%) | {el:.1f}s", flush=True)
        b.close()

    proc.stdin.close()
    rc = proc.wait()
    httpd.shutdown()
    if rc != 0:
        raise RuntimeError(f"FFmpeg failed with exit code {rc}")
    mb = os.path.getsize(out_mp4) / 1048576.0
    print(f"DONE 10s preview in {time.time()-t0:.1f}s -> {out_mp4} ({mb:.2f} MB)")
    return out_mp4


def do_motion_audit():
    httpd, port = _start_server()
    tile_w, tile_h = 360, 640
    pad = 18
    header_h = 36
    title_h = 62
    cols, rows = 4, 3
    sheet_w = cols * tile_w + (cols + 1) * pad
    sheet_h = title_h + rows * (tile_h + header_h + pad) + pad
    sheet = Image.new("RGB", (sheet_w, sheet_h), (15, 23, 42))
    draw = ImageDraw.Draw(sheet)
    title_font = _load_font(28)
    label_font = _load_font(18)
    draw.text(
        (pad, 16),
        "NYE RESOLUTION RACE — 12-FRAME MOTION & CAMERA AUDIT (S01–S06)",
        fill=(248, 250, 252),
        font=title_font,
    )
    with sync_playwright() as p:
        b = _launch_browser(p)
        page = b.new_page(viewport={"width": tile_w, "height": tile_h})
        page.on("pageerror", lambda err: print(f"[PAGEERROR] {err}", flush=True))
        page.goto(f"http://127.0.0.1:{port}/app.html?w={tile_w}&h={tile_h}", wait_until="commit", timeout=60000)
        page.wait_for_function("window.__READY__ === true", timeout=60000)
        for idx, (sid, ts, label) in enumerate(AUDIT_FRAMES):
            page.evaluate(f"window.renderFrame({ts})")
            page.wait_for_timeout(40)
            png = page.screenshot(type="png")
            import io
            img = Image.open(io.BytesIO(png)).convert("RGB")
            col = idx % cols
            row = idx // cols
            x0 = pad + col * (tile_w + pad)
            y0 = title_h + row * (tile_h + header_h + pad)
            draw.rectangle([x0, y0, x0 + tile_w, y0 + header_h], fill=(30, 41, 59))
            draw.text((x0 + 10, y0 + 7), label, fill=(253, 224, 71), font=label_font)
            sheet.paste(img, (x0, y0 + header_h))
        b.close()
    httpd.shutdown()
    out_p = os.path.join(QA_DIR, "motion_camera_audit.png")
    sheet.save(out_p)
    print(f"Saved motion & camera audit sheet -> {out_p} ({sheet_w}x{sheet_h})", flush=True)
    return out_p


def do_full():
    w, h, fps, dur = 1080, 1920, 30, 42.0
    total_frames = int(round(dur * fps))
    out_mp4 = os.path.join(OUT_DIR, "nye_resolution_race_full_silent.mp4")

    httpd, port = _start_server()
    cmd = [
        "ffmpeg", "-y", "-v", "warning",
        "-f", "image2pipe", "-vcodec", "png", "-r", str(fps), "-i", "-",
        "-c:v", "libx264", "-preset", "medium", "-crf", "16",
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709",
        "-color_trc", "bt709", "-color_range", "tv",
        "-x264-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709",
        "-tag:v", "avc1", "-movflags", "+faststart",
        out_mp4,
    ]
    print(f"Rendering FULL 42s 3D video: {total_frames} frames ({w}x{h} @ {fps}fps)...")
    t0 = time.time()
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b = _launch_browser(p)
        page = b.new_page(viewport={"width": w, "height": h})
        page.on("pageerror", lambda err: print(f"[PAGEERROR] {err}", flush=True))
        page.goto(f"http://127.0.0.1:{port}/app.html?w={w}&h={h}", wait_until="commit", timeout=60000)
        page.wait_for_function("window.__READY__ === true", timeout=60000)

        for fi in range(total_frames):
            t = fi / fps
            page.evaluate(f"window.renderFrame({t:.4f})")
            proc.stdin.write(page.screenshot(type="png"))
            if (fi + 1) % 120 == 0 or (fi + 1) == total_frames:
                el = time.time() - t0
                fps_r = (fi + 1) / max(el, 1e-6)
                eta = (total_frames - (fi + 1)) / max(fps_r, 1e-6)
                print(f"  full: {fi+1}/{total_frames} ({100*(fi+1)/total_frames:5.1f}%) | {fps_r:.2f} fps | ETA {eta:.1f}s", flush=True)
        b.close()

    proc.stdin.close()
    rc = proc.wait()
    httpd.shutdown()
    if rc != 0:
        raise RuntimeError(f"FFmpeg failed with exit code {rc}")
    mb = os.path.getsize(out_mp4) / 1048576.0
    print(f"DONE FULL render in {time.time()-t0:.1f}s -> {out_mp4} ({mb:.2f} MB)")
    return out_mp4


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--storyboard", action="store_true")
    ap.add_argument("--motion-audit", action="store_true")
    ap.add_argument("--preview10", action="store_true")
    ap.add_argument("--full", action="store_true")
    args = ap.parse_args()
    if args.storyboard:
        do_storyboard()
    if args.motion_audit:
        do_motion_audit()
    if args.preview10:
        do_preview10()
    if args.full:
        do_full()
