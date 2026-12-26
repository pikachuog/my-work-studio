"""
Generate 3 High-Contrast 9:16 (1080x1920) YouTube Shorts / Reels / TikTok Thumbnail Options
Directly from the v3 Three.js Crisp Toon-3D scene (100% style match, zero AI drift!)
"""
import functools
import http.server
import socketserver
import threading
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
from playwright.sync_api import sync_playwright

PROJ = Path(__file__).resolve().parent
STUDIO_ROOT = PROJ.parent.parent
OUT_DIR = PROJ / "assets_final" / "thumbnails"
OUT_DIR.mkdir(parents=True, exist_ok=True)
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
W, H = 1080, 1920
INK = (21, 23, 28, 255)
WHITE = (248, 250, 252, 255)
YELLOW = (247, 211, 62, 255)
RED = (214, 79, 57, 255)
GREEN = (106, 182, 71, 255)


def load_font(size: int):
    for p in [
        r"C:\Windows\Fonts\ARLRDBD.TTF",   # Arial Rounded MT Bold!
        r"C:\Windows\Fonts\seguibl.ttf",   # Segoe UI Black
        r"C:\Windows\Fonts\ariblk.ttf",    # Arial Black
        r"C:\Windows\Fonts\impact.ttf",
    ]:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def draw_stroked_text(draw, cx, cy, text, font, fill, stroke_w=16):
    # Subtle drop shadow
    draw.text((cx, cy + 9), text, font=font, fill=(21, 23, 28, 120), anchor="mm",
              stroke_width=stroke_w, stroke_fill=(21, 23, 28, 90))
    draw.text((cx, cy), text, font=font, fill=fill, anchor="mm",
              stroke_width=stroke_w, stroke_fill=INK)


def draw_star5(draw, cx, cy, r_out, r_in, fill=YELLOW, rot_deg=0):
    import math
    pts = []
    for i in range(10):
        r = r_out if i % 2 == 0 else r_in
        a = math.radians(rot_deg - 90 + i * 36)
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    draw.polygon(pts, fill=fill, outline=INK)
    # Thick outline pass
    draw.line(pts + [pts[0]], fill=INK, width=8, joint="curve")


def draw_arrow(draw, x0, y0, x1, y1, fill=YELLOW):
    import math
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    px, py = -uy, ux
    # Chunky outlined arrow
    head_len = 52
    sx, sy = x1 - ux * head_len, y1 - uy * head_len
    draw.line([(x0, y0), (sx, sy)], fill=INK, width=28)
    tri = [(x1, y1), (sx + px * 36, sy + py * 36), (sx - px * 36, sy - py * 36)]
    draw.polygon(tri, fill=INK)
    draw.line([(x0, y0), (sx, sy)], fill=fill, width=16)
    tri_in = [(x1 - ux * 10, y1 - uy * 10),
              (sx + ux * 6 + px * 24, sy + uy * 6 + py * 24),
              (sx + ux * 6 - px * 24, sy + uy * 6 - py * 24)]
    draw.polygon(tri_in, fill=fill)


def boost_pop(im: Image.Image) -> Image.Image:
    im = ImageEnhance.Contrast(im).enhance(1.07)
    im = ImageEnhance.Color(im).enhance(1.10)
    return im


def capture_clean_gl(page, ts: float, out_path: Path):
    """Render ONLY the crisp WebGL 3D layer (no rolling captions / callouts from video!)."""
    page.evaluate(f"window.renderFrame({ts:.4f})")
    data_url = page.evaluate("""() => document.getElementById('gl').toDataURL('image/png')""")
    import base64
    raw = base64.b64decode(data_url.split(",", 1)[1])
    out_path.write_bytes(raw)


def main():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass

    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(STUDIO_ROOT)))
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()

    tmp_a = OUT_DIR / "_raw_a.png"
    tmp_b = OUT_DIR / "_raw_b.png"
    tmp_c1 = OUT_DIR / "_raw_c1.png"
    tmp_c2 = OUT_DIR / "_raw_c2.png"

    try:
        with sync_playwright() as p:
            b = p.chromium.launch(
                executable_path=CHROME, headless=True,
                args=["--use-gl=angle", "--use-angle=swiftshader-webgl", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]
            )
            pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
            pg.goto(f"http://127.0.0.1:{port}/projects/smarter_than_the_beach/09_video_generation/scene/index.html", wait_until="networkidle")
            pg.wait_for_function("window.__SCENE_READY === true", timeout=25000)

            capture_clean_gl(pg, 0.80, tmp_a)   # X-ray phone w/ glowing yellow chip
            capture_clean_gl(pg, 68.40, tmp_b)  # Retired sunglasses sandcastle + cyan phone on towel
            capture_clean_gl(pg, 8.85, tmp_c1)  # Dirty beach sand tray w/ shells/iron/dust
            capture_clean_gl(pg, 1.56, tmp_c2)  # Gleaming processor die rising from sand
            b.close()
    finally:
        srv.shutdown()

    # ------------------------------------------------------------------
    # THUMBNAIL 1: "MADE FROM SAND?" (X-Ray Curiosity Hook!)
    # ------------------------------------------------------------------
    im1 = boost_pop(Image.open(tmp_a).convert("RGBA"))
    ov1 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d1 = ImageDraw.Draw(ov1)
    draw_stroked_text(d1, W // 2, 330, "MADE FROM", load_font(118), WHITE, stroke_w=18)
    draw_stroked_text(d1, W // 2, 475, "SAND?", load_font(168), YELLOW, stroke_w=22)
    draw_arrow(d1, W // 2 + 20, 595, W // 2 + 5, 920, fill=YELLOW)
    draw_star5(d1, 220, 880, 56, 24, fill=YELLOW, rot_deg=15)
    draw_star5(d1, 865, 940, 44, 19, fill=WHITE, rot_deg=-18)
    # Bottom clean kicker badge
    draw_stroked_text(d1, W // 2, 1510, "HOW IT ACTUALLY WORKS", load_font(58), WHITE, stroke_w=12)
    out1 = OUT_DIR / "thumb_01_brain_xray.jpg"
    Image.alpha_composite(im1, ov1).convert("RGB").save(out1, quality=94)

    # ------------------------------------------------------------------
    # THUMBNAIL 2: "SMARTER THAN THE BEACH?" (Comedy VS Mascot Hook!)
    # ------------------------------------------------------------------
    im2 = boost_pop(Image.open(tmp_b).convert("RGBA"))
    ov2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d2 = ImageDraw.Draw(ov2)
    draw_stroked_text(d2, W // 2, 315, "SMARTER", load_font(142), YELLOW, stroke_w=20)
    draw_stroked_text(d2, W // 2, 455, "THAN THE", load_font(104), WHITE, stroke_w=16)
    draw_stroked_text(d2, W // 2, 585, "BEACH?", load_font(152), RED, stroke_w=20)
    # Comic VS starburst badge right between phone & sandcastle
    draw_star5(d2, W // 2 - 20, 1085, 98, 58, fill=YELLOW, rot_deg=12)
    draw_stroked_text(d2, W // 2 - 20, 1085, "VS", load_font(74), WHITE, stroke_w=12)
    # Clean bottom micro-tag
    draw_stroked_text(d2, W // 2, 1525, "99.9999999% PURE", load_font(66), GREEN, stroke_w=13)
    out2 = OUT_DIR / "thumb_02_smarter_vs_beach.jpg"
    Image.alpha_composite(im2, ov2).convert("RGB").save(out2, quality=94)

    # ------------------------------------------------------------------
    # THUMBNAIL 3: SPLIT "DIRTY SAND → 9N CHIP" TRANSFORMATION!
    # ------------------------------------------------------------------
    top_src = boost_pop(Image.open(tmp_c1).convert("RGB"))
    bot_src = boost_pop(Image.open(tmp_c2).convert("RGB"))
    # Crop centered tightly onto hero subjects for split 1080x960 halves!
    top_crop = top_src.crop((0, 420, W, 1380))
    bot_crop = bot_src.crop((0, 560, W, 1520))  # chip sits cleanly above PHONE BRAIN text!
    im3 = Image.new("RGBA", (W, H))
    im3.paste(top_crop, (0, 0))
    im3.paste(bot_crop, (0, 960))
    ov3 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d3 = ImageDraw.Draw(ov3)
    # Thick crisp dark ink horizontal divider band between top & bottom!
    d3.rectangle((0, 946, W, 974), fill=INK)
    # Center downward transformation arrow right across the divider
    draw_arrow(d3, W // 2, 815, W // 2, 1080, fill=YELLOW)
    # Top label: DIRTY SAND + crisp red X stamp
    draw_stroked_text(d3, W // 2, 235, "DIRTY SAND", load_font(124), RED, stroke_w=18)
    d3.line([(825, 395), (935, 505)], fill=INK, width=32)
    d3.line([(935, 395), (825, 505)], fill=INK, width=32)
    d3.line([(825, 395), (935, 505)], fill=RED, width=18)
    d3.line([(935, 395), (825, 505)], fill=RED, width=18)
    # Bottom label: PHONE BRAIN — clearly BELOW the glowing silicon chip!
    draw_stroked_text(d3, W // 2, 1585, "PHONE BRAIN", load_font(118), YELLOW, stroke_w=18)
    draw_stroked_text(d3, W // 2, 1705, "2,000°C + 13.5 NM EUV", load_font(56), WHITE, stroke_w=12)
    out3 = OUT_DIR / "thumb_03_sand_to_chip_split.jpg"
    Image.alpha_composite(im3, ov3).convert("RGB").save(out3, quality=94)

    # Clean temp raw PNGs
    for fp in (tmp_a, tmp_b, tmp_c1, tmp_c2):
        fp.unlink(missing_ok=True)

    # Build side-by-side comparison sheet
    comp = Image.new("RGB", (3 * 360 + 40, 640 + 60), (21, 23, 28))
    cd = ImageDraw.Draw(comp)
    lf = load_font(28)
    for i, (lbl, path) in enumerate([
        ("Option 1: X-Ray Hook", out1),
        ("Option 2: VS Beach", out2),
        ("Option 3: Sand -> Chip", out3),
    ]):
        t = Image.open(path).resize((360, 640), Image.Resampling.LANCZOS)
        x = 10 + i * 370
        comp.paste(t, (x, 10))
        cd.text((x + 180, 672), lbl, font=lf, fill=(248, 250, 252), anchor="mm")
    comp_path = OUT_DIR / "_thumbnails_compare.jpg"
    comp.save(comp_path, quality=93)

    print("SAVED:", out1.name, out2.name, out3.name, comp_path.name)


if __name__ == "__main__":
    main()
