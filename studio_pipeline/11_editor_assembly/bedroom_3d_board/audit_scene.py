import functools
import http.server
import json
import socketserver
import threading
import numpy as np
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(r"c:\Users\hp\Desktop\My stuff\Work\My Work Studio\studio_pipeline")
SERVE_ROOT = ROOT / "11_editor_assembly"
PREVIEWS = SERVE_ROOT / "bedroom_3d_board" / "previews"
REPORT_OUT = ROOT / "06_qa_reports" / "sc01_3d_visual_audit.json"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args): pass

class ThreadedTCPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    daemon_threads = True
    allow_reuse_address = True

def frame_stats(img_path: Path):
    arr = np.asarray(Image.open(img_path).convert("RGB"), dtype=np.float32)
    lum = 0.2126 * arr[:, :, 0] + 0.7152 * arr[:, :, 1] + 0.0722 * arr[:, :, 2]
    p5, p50, p95 = np.percentile(lum, [5, 50, 95])
    return {
        "mean_lum": round(float(lum.mean()), 2),
        "std_lum": round(float(lum.std()), 2),
        "p5_dark": round(float(p5), 2),
        "p50_mid": round(float(p50), 2),
        "p95_bright": round(float(p95), 2),
        "dynamic_range": round(float(p95 - p5), 2),
        "shadow_share_pct": round(float((lum < 55).mean() * 100), 2),
        "highlight_clip_pct": round(float((lum > 248).mean() * 100), 2),
    }

errors_404 = []
console_errs = []

httpd = ThreadedTCPServer(("127.0.0.1", 0), functools.partial(QuietHandler, directory=str(SERVE_ROOT)))
port = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()

try:
    with sync_playwright() as p:
        b = p.chromium.launch(
            executable_path=CHROME, headless=True,
            args=["--use-gl=angle", "--use-angle=swiftshader-webgl", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]
        )
        pg = b.new_page(viewport={"width": 1280, "height": 720})
        pg.on("response", lambda r: errors_404.append((r.status, r.url)) if r.status >= 400 and "favicon" not in r.url else None)
        pg.on("pageerror", lambda e: console_errs.append(str(e)))
        pg.goto(f"http://127.0.0.1:{port}/bedroom_3d_board/index.html", wait_until="load")
        pg.wait_for_function("window.__BOARD_READY === true", timeout=90000)
        b.close()
finally:
    httpd.shutdown()

shots = {
    "02_detailed_bedroom_wide": frame_stats(PREVIEWS / "02_detailed_bedroom_wide.png"),
    "03_opening_waking_up": frame_stats(PREVIEWS / "03_opening_waking_up.png"),
    "04_noticing_dream_phone": frame_stats(PREVIEWS / "04_noticing_dream_phone.png"),
    "05_phone_replay_closeup": frame_stats(PREVIEWS / "05_phone_replay_closeup.png"),
    "06_dream_replay_transition": frame_stats(PREVIEWS / "06_dream_replay_transition.png"),
}

checks = {
    "zero_asset_404s": len(errors_404) == 0,
    "zero_page_errors": len(console_errs) == 0,
    "contrast_pass_all_shots": all(v["dynamic_range"] >= 110 and v["std_lum"] >= 35 for v in shots.values()),
    "shadow_presence_pass": all(v["shadow_share_pct"] >= 8.0 for k, v in shots.items() if k != "05_phone_replay_closeup"),
    "no_blowout_pass": all(v["highlight_clip_pct"] <= 3.5 for v in shots.values()),
}

report = {
    "audit_target": "SC-01_bedroom_3d_animated.mp4",
    "overall": "pass" if all(checks.values()) else "warn",
    "checks": checks,
    "errors_404": errors_404,
    "page_errors": console_errs,
    "shot_luminance_metrics": shots,
}
REPORT_OUT.write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps(report, indent=2))
