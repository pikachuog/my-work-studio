"""
Parallel Multi-Worker Crisp Toon-3D Renderer, Contact-Sheet Auditor, Thumbnail Extractor & QA Gate
for PRJ-VOIA001-MELTDOWNS ('agent_meltdowns')
"""
from __future__ import annotations

import argparse
import concurrent.futures
import functools
import http.server
import json
import shutil
import socketserver
import subprocess
import threading
import time
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

PROJ = Path(__file__).resolve().parent
STUDIO_ROOT = PROJ.parent.parent
CHROME_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]
CHROME = next((c for c in CHROME_CANDIDATES if Path(c).exists()), "")
if not CHROME:
    CHROME = shutil.which("chromium") or shutil.which("google-chrome") or shutil.which("msedge") or ""

TL = json.loads((PROJ / "timeline.json").read_text(encoding="utf-8"))
FPS = int(TL["fps"])
DUR = float(TL["duration_sec"])
TOTAL_FRAMES = int(round(DUR * FPS))

PREVIEWS = PROJ / "09_video_generation" / "previews"
EXPORTS = PROJ / "11_editor_assembly" / "exports"
QA_DIR = PROJ / "06_qa_reports"
ASSETS_FINAL = PROJ / "assets_final"
THUMBS = PROJ / "13_content_publishing" / "thumbnails"
for d in (PREVIEWS, EXPORTS, QA_DIR, ASSETS_FINAL, THUMBS):
    d.mkdir(parents=True, exist_ok=True)

AUDIO_MASTER = EXPORTS / "audio_master.wav"
OUT_MP4 = ASSETS_FINAL / "agent_meltdowns_1080x1920_30fps.mp4"


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass


def start_server():
    handler = functools.partial(QuietHandler, directory=str(STUDIO_ROOT))
    httpd = socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, port


def launch_browser(p):
    kwargs = {
        "headless": True,
        "args": ["--use-gl=angle", "--use-angle=swiftshader-webgl", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"],
    }
    if CHROME:
        kwargs["executable_path"] = CHROME
    return p.chromium.launch(**kwargs)


def preview_timestamps():
    S = {sh["id"]: sh for sh in TL["shots"]}
    C = TL["cues"]
    mid = lambda sid, f=0.5: round(S[sid]["start"] + (S[sid]["end"] - S[sid]["start"]) * f, 3)
    return [
        ("01 Hook 404", mid("SH-01", 0.72)),
        ("02 Desk OK", mid("SH-02", 0.25)),
        ("03 Desk 404", round(C["t_404"] + 0.35, 3)),
        ("04 Eager Bot", mid("SH-03", 0.72)),
        ("05 BruteForce", mid("SH-04", 0.22)),
        ("06 Archives", mid("SH-04", 0.52)),
        ("07 Alarm Bell", mid("SH-04", 0.88)),
        ("08 Duct Crawl", mid("SH-05", 0.48)),
        ("09 Vent Drop", mid("SH-05", 0.82)),
        ("10 2000 Lab", mid("SH-06", 0.65)),
        ("11 65% Gauge", round(C["t_65"] + 0.55, 3)),
        ("12 Meltdown", mid("SH-07", 0.86)),
        ("13 No Hacker", mid("SH-08", 0.45)),
        ("14 Rug Sweep", round((C["twist_pause_start"] + C["twist_pause_end"]) * 0.5, 3)),
        ("15 Unreported", mid("SH-09", 0.35)),
        ("16 All Done!", mid("SH-09", 0.84)),
    ]


def make_contact_sheet(tiles: list[tuple[str, float, Image.Image]], out_png: Path):
    cols, rows = 4, 4
    tw, th = 270, 480
    sheet = Image.new("RGB", (cols * tw, rows * th), (21, 23, 28))
    d = ImageDraw.Draw(sheet)
    try:
        fnt = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 19)
    except Exception:
        fnt = ImageFont.load_default()
    for idx, (lbl, ts, im) in enumerate(tiles[:16]):
        gx, gy = (idx % cols) * tw, (idx // cols) * th
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (gx, gy))
        d.rectangle((gx + 6, gy + 6, gx + 228, gy + 34), fill=(21, 23, 28))
        d.text((gx + 12, gy + 9), f"{lbl} ({ts:.1f}s)", font=fnt, fill=(248, 250, 252))
    sheet.save(out_png)
    print(f"CONTACT SHEET SAVED -> {out_png}")


def run_preview():
    t0 = time.time()
    samples = preview_timestamps()
    httpd, port = start_server()
    errors = []
    tiles = []
    lums = []
    try:
        with sync_playwright() as p:
            b = launch_browser(p)
            page = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
            page.on("pageerror", lambda e: errors.append(f"PAGEERROR: {e}"))
            page.on("console", lambda m: errors.append(f"CONSOLE_ERR: {m.text}") if m.type == "error" else None)
            page.goto(f"http://127.0.0.1:{port}/projects/agent_meltdowns/09_video_generation/scene/index.html", wait_until="networkidle")
            page.wait_for_function("window.__SCENE_READY === true", timeout=30000)
            for lbl, ts in samples:
                page.evaluate(f"window.renderFrame({ts:.4f}, false)")
                jpg = PREVIEWS / f"{lbl.replace(' ', '_').replace('%', 'pct').replace('!', '')}.jpg"
                page.screenshot(path=str(jpg), type="jpeg", quality=92)
                im = Image.open(jpg).convert("RGB")
                arr = np.asarray(im, dtype=np.float32)
                lum = float(np.mean(0.2126 * arr[:, :, 0] + 0.7152 * arr[:, :, 1] + 0.0722 * arr[:, :, 2]))
                lums.append((lbl, ts, round(lum, 1)))
                tiles.append((lbl, ts, im))
            b.close()
    finally:
        httpd.shutdown()
    out_sheet = QA_DIR / "preview_16tiles.png"
    make_contact_sheet(tiles, out_sheet)
    print(f"PREVIEW DONE in {time.time() - t0:.1f}s | Mean lum={np.mean([x[2] for x in lums]):.1f}/255 | errors={len(errors)}")
    for lbl, ts, lm in lums:
        print(f"  {lbl:14s} ({ts:5.2f}s): lum={lm:5.1f}")
    for e in errors:
        print(" ", e)


def _render_chunk(args):
    cid, f0, f1, port = args
    chunk_mp4 = EXPORTS / f"chunk_v3_{cid:02d}.mp4"
    if chunk_mp4.exists() and chunk_mp4.stat().st_size > 20000:
        print(f"  [C{cid:02d}] CACHED ({f1 - f0} frames) -> {chunk_mp4.name}", flush=True)
        return str(chunk_mp4)
    tmp_mp4 = EXPORTS / f"_tmp_v3_{cid:02d}.mp4"
    t0 = time.time()
    ff = subprocess.Popen([
        "ffmpeg", "-y", "-v", "error",
        "-f", "image2pipe", "-vcodec", "mjpeg", "-r", str(FPS), "-i", "pipe:0",
        "-c:v", "libx264", "-preset", "fast", "-crf", "16",
        "-pix_fmt", "yuv420p", "-tag:v", "avc1",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
        "-x264-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709",
        str(tmp_mp4),
    ], stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b = launch_browser(p)
        page = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        page.goto(f"http://127.0.0.1:{port}/projects/agent_meltdowns/09_video_generation/scene/index.html", wait_until="networkidle")
        page.wait_for_function("window.__SCENE_READY === true", timeout=35000)
        count = f1 - f0
        for idx, fidx in enumerate(range(f0, f1)):
            ts = fidx / float(FPS)
            page.evaluate(f"window.renderFrame({ts:.5f}, false)")
            raw_jpg = page.screenshot(type="jpeg", quality=92)
            ff.stdin.write(raw_jpg)
        b.close()
    ff.stdin.close()
    if ff.wait() != 0:
        raise RuntimeError(f"Chunk {cid} ffmpeg failed")
    tmp_mp4.replace(chunk_mp4)
    el = time.time() - t0
    print(f"  [C{cid:02d}] DONE {count} frames ({count / max(0.1, el):.2f} fps, {el:.0f}s)", flush=True)
    return str(chunk_mp4)


def run_final():
    t0 = time.time()
    n_workers = 4
    n_chunks = 16
    csz = (TOTAL_FRAMES + n_chunks - 1) // n_chunks
    httpd, port = start_server()
    try:
        jobs = [(k, k * csz, min(TOTAL_FRAMES, (k + 1) * csz), port) for k in range(n_chunks) if k * csz < TOTAL_FRAMES]
        print(f"=== RENDERING AGENT MELTDOWNS v2: 1080x1920 @ {FPS}fps ({TOTAL_FRAMES} frames, {len(jobs)} resumable chunks, {n_workers} workers) ===")
        with concurrent.futures.ThreadPoolExecutor(max_workers=n_workers) as ex:
            chunk_paths = list(ex.map(_render_chunk, jobs))

        # Also extract 2 clean caption-free video-derived thumbnail frames!
        S = {sh["id"]: sh for sh in TL["shots"]}
        with sync_playwright() as p:
            b = launch_browser(p)
            page = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
            page.goto(f"http://127.0.0.1:{port}/projects/agent_meltdowns/09_video_generation/scene/index.html", wait_until="networkidle")
            page.wait_for_function("window.__SCENE_READY === true", timeout=30000)
            for name, ts in [
                ("thumb_A_404_campus_siren.png", round(S["SH-01"]["start"] + (S["SH-01"]["end"] - S["SH-01"]["start"]) * 0.72, 3)),
                ("thumb_B_lumpy_rug_all_done.png", round(S["SH-09"]["start"] + (S["SH-09"]["end"] - S["SH-09"]["start"]) * 0.85, 3)),
            ]:
                page.evaluate(f"window.renderFrame({ts:.4f}, true)")
                page.screenshot(path=str(THUMBS / name), type="png")
            b.close()
    finally:
        httpd.shutdown()

    silent_mp4 = EXPORTS / "agent_meltdowns_silent.mp4"
    concat_txt = EXPORTS / "_concat.txt"
    concat_txt.write_text("\n".join(f"file '{Path(p).name}'" for p in chunk_paths), encoding="utf-8")
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-c", "copy", "-movflags", "+faststart", str(silent_mp4)
    ], check=True)
    concat_txt.unlink(missing_ok=True)
    for p in chunk_paths:
        Path(p).unlink(missing_ok=True)

    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", str(silent_mp4), "-i", str(AUDIO_MASTER),
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-shortest", "-movflags", "+faststart", str(OUT_MP4)
    ], check=True)

    # Independent QA on encoded MP4!
    probe = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(OUT_MP4)], text=True))
    eb = subprocess.run(["ffmpeg", "-i", str(OUT_MP4), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    bd = subprocess.run(["ffmpeg", "-i", str(OUT_MP4), "-vf", "blackdetect=d=0.15:pix_th=0.05", "-f", "null", "-"], capture_output=True, text=True)
    fd = subprocess.run(["ffmpeg", "-i", str(OUT_MP4), "-vf", "freezedetect=n=0.002:d=1.2", "-f", "null", "-"], capture_output=True, text=True)

    tiles = []
    tmp_f = QA_DIR / "_tmp.png"
    for lbl, ts in preview_timestamps():
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.2f}", "-i", str(OUT_MP4), "-frames:v", "1", str(tmp_f)], check=True)
        tiles.append((lbl, ts, Image.open(tmp_f).convert("RGB")))
    tmp_f.unlink(missing_ok=True)
    final_sheet = QA_DIR / "final_mp4_audit_sheet.png"
    make_contact_sheet(tiles, final_sheet)

    qa = {
        "final_mp4": str(OUT_MP4),
        "size_mb": round(OUT_MP4.stat().st_size / (1024 * 1024), 2),
        "render_elapsed_sec": round(time.time() - t0, 1),
        "format_duration": probe.get("format", {}).get("duration"),
        "streams": [
            {k: s.get(k) for k in ("codec_type", "codec_name", "width", "height", "r_frame_rate", "pix_fmt", "color_space", "sample_rate", "duration")}
            for s in probe.get("streams", [])
        ],
        "blackdetect_hits": [ln for ln in bd.stderr.splitlines() if "black_start" in ln],
        "freezedetect_hits": [ln for ln in fd.stderr.splitlines() if "freeze_start" in ln],
        "ebur128_summary": "\n".join(eb.stderr.splitlines()[-14:]),
        "final_audit_sheet": str(final_sheet),
    }
    (QA_DIR / "final_qa_report.json").write_text(json.dumps(qa, indent=2), encoding="utf-8")
    print(f"FINAL MASTER READY -> {OUT_MP4} ({qa['size_mb']} MB, {qa['format_duration']}s, elapsed={qa['render_elapsed_sec']}s)")
    print(f"black_hits={len(qa['blackdetect_hits'])}, freeze_hits={len(qa['freezedetect_hits'])}")
    print(qa["ebur128_summary"])


def run_draft10():
    """Renders a super-fast 10-second low-quality draft preview (540x960 @ 24fps, 240 frames) for user approval!"""
    t0 = time.time()
    draft_mp4 = EXPORTS / "agent_meltdowns_draft10s_preview.mp4"
    draft_fps = 24
    draft_dur = 10.0
    total = int(draft_fps * draft_dur)
    httpd, port = start_server()
    try:
        ff = subprocess.Popen([
            "ffmpeg", "-y", "-v", "error",
            "-f", "image2pipe", "-vcodec", "mjpeg", "-r", str(draft_fps), "-i", "pipe:0",
            "-i", str(AUDIO_MASTER), "-t", f"{draft_dur:.2f}",
            "-vf", "scale=540:960:flags=bilinear",
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "26", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart",
            str(draft_mp4),
        ], stdin=subprocess.PIPE)
        with sync_playwright() as p:
            b = launch_browser(p)
            page = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
            page.goto(f"http://127.0.0.1:{port}/projects/agent_meltdowns/09_video_generation/scene/index.html", wait_until="networkidle")
            page.wait_for_function("window.__SCENE_READY === true", timeout=30000)
            for i in range(total):
                page.evaluate(f"window.renderFrame({i / float(draft_fps):.4f}, false)")
                ff.stdin.write(page.screenshot(type="jpeg", quality=72))
            b.close()
        ff.stdin.close()
        if ff.wait() != 0:
            raise RuntimeError("draft10 ffmpeg failed")
    finally:
        httpd.shutdown()
    print(f"DRAFT 10s PREVIEW READY -> {draft_mp4} ({draft_mp4.stat().st_size/(1024*1024):.2f} MB, elapsed={time.time()-t0:.1f}s)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--draft10", action="store_true")
    ap.add_argument("--final", action="store_true")
    args = ap.parse_args()
    if args.preview:
        run_preview()
    if args.draft10:
        run_draft10()
    if args.final:
        run_final()


if __name__ == "__main__":
    main()
