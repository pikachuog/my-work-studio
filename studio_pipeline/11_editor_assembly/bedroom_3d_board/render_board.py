import functools
import http.server
import socketserver
import threading
import time
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

SERVE_ROOT = Path(r"c:\Users\hp\Desktop\My stuff\Work\My Work Studio\studio_pipeline\11_editor_assembly")
OUT_DIR = SERVE_ROOT / "bedroom_3d_board" / "previews"
OUT_DIR.mkdir(parents=True, exist_ok=True)
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

SHOTS = [
    ("char_board",       "01_character_board.png"),
    ("room_wide",        "02_detailed_bedroom_wide.png"),
    ("opening_wake",     "03_opening_waking_up.png"),
    ("notice_phone",     "04_noticing_dream_phone.png"),
    ("phone_closeup",    "05_phone_replay_closeup.png"),
    ("dream_transition", "06_dream_replay_transition.png"),
]

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

class ThreadedTCPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    daemon_threads = True
    allow_reuse_address = True

handler = functools.partial(QuietHandler, directory=str(SERVE_ROOT))
httpd = ThreadedTCPServer(("127.0.0.1", 0), handler)
port = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()

t0 = time.time()
saved = []
try:
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=CHROME,
            headless=True,
            args=["--use-gl=angle", "--use-angle=swiftshader-webgl", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]
        )
        page = browser.new_page(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
        page.on("pageerror", lambda e: print("PAGEERR:", e, flush=True))
        page.on("console", lambda m: print(f"CONSOLE[{m.type}]: {m.text}", flush=True) if m.type in ("error","warning") else None)
        page.goto(f"http://127.0.0.1:{port}/bedroom_3d_board/index.html", wait_until="load")
        page.wait_for_function("window.__BOARD_READY === true", timeout=90000)
        for shot_id, fname in SHOTS:
            page.evaluate(f"window.renderShot('{shot_id}')")
            page.wait_for_timeout(150)
            out_path = OUT_DIR / fname
            page.screenshot(path=str(out_path))
            saved.append(out_path)
            print(f"RENDERED: {fname} ({time.time()-t0:.1f}s)", flush=True)
        browser.close()
finally:
    httpd.shutdown()

# Stitch clean 2x3 contact sheet board (2560x2160) with crisp header
tw, th = 1280, 720
pad = 24
header_h = 92
board = Image.new("RGB", (tw * 2 + pad * 3, header_h + th * 3 + pad * 4), (10, 15, 28))
draw = ImageDraw.Draw(board)
font_path = Path("C:/Windows/Fonts/segoeuib.ttf")
f_title = ImageFont.truetype(str(font_path), 40) if font_path.exists() else ImageFont.load_default()
draw.text((pad, 24), "PRJ-001  ·  3D CHARACTER & STORYBOARD PREVIEW  (Real Poly Haven CC0 PBR Room + Rigged Character)", fill=(248, 250, 252), font=f_title)

for idx, sp in enumerate(saved):
    im = Image.open(sp).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
    col = idx % 2
    row = idx // 2
    x = pad + col * (tw + pad)
    y = header_h + pad + row * (th + pad)
    board.paste(im, (x, y))

board_path = OUT_DIR / "3D_STORY_CHARACTER_BOARD.png"
board.save(board_path)
print(f"BOARD SAVED: {board_path} ({time.time()-t0:.1f}s)")
