"""
Parallel Multi-Worker Renderer for STB-002 ('video_gen_agent' + 'editor_agent')
- --preview : renders 18 keyframes covering all 14 shots + sub-beats into 09_video_generation/previews/
- --full    : renders full video via parallel Chromium SwiftShader workers (fast!) -> muxes audio_master.wav
"""
import argparse
import concurrent.futures
import functools
import http.server
import json
import socketserver
import subprocess
import threading
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

PROJ = Path(__file__).resolve().parent
STUDIO_ROOT = PROJ.parent.parent
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
TL = json.loads((PROJ / "timeline.json").read_text(encoding="utf-8"))
FPS = int(TL["fps"])
DUR = float(TL["duration_sec"])
TOTAL_FRAMES = int(round(DUR * FPS))
PREVIEWS = PROJ / "09_video_generation" / "previews"
PREVIEWS.mkdir(parents=True, exist_ok=True)
EXPORTS = PROJ / "11_editor_assembly" / "exports"
EXPORTS.mkdir(parents=True, exist_ok=True)
AUDIO_MASTER = PROJ / "11_editor_assembly" / "exports" / "audio_master.wav"
OUT_MP4 = PROJ / "assets_final" / "smarter_than_the_beach_FULL_MASTER.mp4"


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass


def start_server():
    handler = functools.partial(QuietHandler, directory=str(STUDIO_ROOT))
    httpd = socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, port


def run_preview():
    S = {sh["id"]: sh for sh in TL["shots"]}
    mid = lambda sid, frac=0.5: round(S[sid]["start"] + (S[sid]["end"] - S[sid]["start"]) * frac, 3)
    samples = [
        ("01_sh01_xray", mid("SH-01", 0.78)),
        ("02_sh02_spiral", mid("SH-02", 0.55)),
        ("03_sh03_click", mid("SH-03", 0.65)),
        ("04_sh04_squint", mid("SH-04", 0.42)),
        ("05_sh04_slump", mid("SH-04", 0.88)),
        ("06_sh05a_bucket", mid("SH-05", 0.18)),
        ("07_sh05b_junk", mid("SH-05", 0.48)),
        ("08_sh05c_atom_hit", mid("SH-05", 0.88)),
        ("09_sh06a_furnace", mid("SH-06", 0.45)),
        ("10_sh06b_bar98", mid("SH-06", 0.88)),
        ("11_sh07_mud", mid("SH-07", 0.62)),
        ("12_sh08_bathtub", mid("SH-08", 0.65)),
        ("13_sh09_distill", mid("SH-09", 0.72)),
        ("14_sh10a_atoms", mid("SH-10", 0.12)),
        ("15_sh10b_czochralski", mid("SH-10", 0.78)),
        ("16_sh11_wafers", mid("SH-11", 0.76)),
        ("17_sh12a_euv", mid("SH-12", 0.35)),
        ("18_sh12b_transistors", mid("SH-12", 0.85)),
        ("19_sh13a_power", mid("SH-13", 0.18)),
        ("20_sh13b_water", mid("SH-13", 0.56)),
        ("21_sh13c_dust", mid("SH-13", 0.90)),
        ("22_sh14_retired", mid("SH-14", 0.82)),
    ]
    httpd, port = start_server()
    errors = []
    t0 = time.time()
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(
                executable_path=CHROME, headless=True,
                args=["--use-gl=angle", "--use-angle=swiftshader-webgl", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]
            )
            page = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
            page.on("pageerror", lambda e: errors.append(f"PAGEERROR: {e}"))
            page.on("console", lambda m: errors.append(f"CONSOLE_ERR: {m.text}") if m.type == "error" else None)
            page.goto(f"http://127.0.0.1:{port}/projects/smarter_than_the_beach/09_video_generation/scene/index.html", wait_until="networkidle")
            page.wait_for_function("window.__SCENE_READY === true", timeout=25000)
            for name, ts in samples:
                page.evaluate(f"window.renderFrame({ts:.5f})")
                page.screenshot(path=str(PREVIEWS / f"{name}.jpg"), type="jpeg", quality=92)
                print(f"PREVIEW {name}.jpg (t={ts:.2f}s)", flush=True)
            b.close()
    finally:
        httpd.shutdown()
    print(f"PREVIEW DONE ({len(samples)} shots) in {time.time() - t0:.1f}s | errors={len(errors)}")
    for e in errors:
        print(" ", e)


def render_chunk(args):
    wid, f0, f1, port = args
    chunk_mp4 = EXPORTS / f"_chunk_{wid}.mp4"
    t0 = time.time()
    ff = subprocess.Popen([
        "ffmpeg", "-y", "-v", "error",
        "-f", "image2pipe", "-vcodec", "mjpeg", "-r", str(FPS), "-i", "pipe:0",
        "-c:v", "libx264", "-preset", "fast", "-crf", "16",
        "-pix_fmt", "yuv420p", "-tag:v", "avc1",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
        "-x264-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709",
        str(chunk_mp4),
    ], stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b = p.chromium.launch(
            executable_path=CHROME, headless=True,
            args=["--use-gl=angle", "--use-angle=swiftshader-webgl", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]
        )
        page = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        page.goto(f"http://127.0.0.1:{port}/projects/smarter_than_the_beach/09_video_generation/scene/index.html", wait_until="networkidle")
        page.wait_for_function("window.__SCENE_READY === true", timeout=30000)
        count = f1 - f0
        for i in range(f0, f1):
            ts = i / FPS
            page.evaluate(f"window.renderFrame({ts:.5f})")
            jpg = page.screenshot(type="jpeg", quality=94)
            ff.stdin.write(jpg)
            done = i - f0 + 1
            if done % 100 == 0 or done == count:
                print(f"[W{wid}] {done}/{count} (t={ts:.1f}s) elapsed={time.time()-t0:.1f}s", flush=True)
        b.close()
    ff.stdin.close()
    ff.wait()
    if ff.returncode != 0:
        raise RuntimeError(f"Chunk {wid} ffmpeg failed: {ff.returncode}")
    return str(chunk_mp4)


def run_full(workers=3):
    if not AUDIO_MASTER.exists():
        raise FileNotFoundError(f"Missing {AUDIO_MASTER}!")
    httpd, port = start_server()
    t0 = time.time()
    step = (TOTAL_FRAMES + workers - 1) // workers
    tasks = []
    for wid in range(workers):
        f0 = wid * step
        f1 = min(TOTAL_FRAMES, f0 + step)
        if f0 < f1:
            tasks.append((wid, f0, f1, port))
    print(f"RENDERING {TOTAL_FRAMES} frames @ {FPS}fps ({DUR:.2f}s) across {len(tasks)} parallel Chromium workers...", flush=True)
    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=len(tasks)) as ex:
            chunks = list(ex.map(render_chunk, tasks))
    finally:
        httpd.shutdown()

    concat_txt = EXPORTS / "_chunks.txt"
    concat_txt.write_text("\n".join(f"file '{Path(c).as_posix()}'" for c in chunks), encoding="utf-8")
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-i", str(AUDIO_MASTER),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
        "-movflags", "+faststart",
        "-t", f"{DUR:.3f}",
        str(OUT_MP4),
    ], check=True)
    for c in chunks:
        Path(c).unlink(missing_ok=True)
    concat_txt.unlink(missing_ok=True)
    print(f"MASTER COMPLETE: {OUT_MP4.name} ({TOTAL_FRAMES} frames @ {FPS}fps, {DUR:.2f}s) in {time.time()-t0:.1f}s")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--workers", type=int, default=3)
    args = ap.parse_args()
    if args.full:
        run_full(workers=args.workers)
    else:
        run_preview()
