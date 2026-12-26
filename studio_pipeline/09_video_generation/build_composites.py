import math
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

ROOT = Path(r"c:\Users\hp\Desktop\My stuff\Work\My Work Studio\studio_pipeline")
FRAMES = ROOT / "09_video_generation" / "frames"
FRAMES.mkdir(parents=True, exist_ok=True)
W, H = 1080, 1920

# Copy SH-03-01 from artifact directory
art_sh03 = Path(r"C:\Users\hp\.gemini\antigravity\brain\90305d36-12f9-43ad-b2de-25de93e11646\sh_03_01_dream_corridor_phone_1797971561042.jpg")
if art_sh03.exists():
    Image.open(art_sh03).convert("RGB").save(FRAMES / "SH-03-01.png")
    print("SAVED SH-03-01.png")

def cover_resize(im: Image.Image, tw: int, th: int) -> Image.Image:
    sw, sh = im.size
    scale = max(tw / sw, th / sh)
    nw, nh = int(round(sw * scale)), int(round(sh * scale))
    resized = im.resize((nw, nh), Image.Resampling.LANCZOS)
    x0 = (nw - tw) // 2
    y0 = (nh - th) // 2
    return resized.crop((x0, y0, x0 + tw, y0 + th))

# --- SH-03-02: ENV-03 dream corridor + glowing cyan editorial wireframe face + pixel blocks ---
env3 = cover_resize(Image.open(ROOT / "07_environment/refs/ENV-03_dream.png").convert("RGB"), W, H)
env3 = ImageEnhance.Brightness(env3).enhance(0.86).convert("RGBA")
overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
dg = ImageDraw.Draw(glow)
do = ImageDraw.Draw(overlay)

cx, cy = W // 2, int(H * 0.48)
# Soft ambient cyan halo inside corridor
dg.ellipse((cx - 260, cy - 310, cx + 260, cy + 320), fill=(56, 189, 248, 52))
glow = glow.filter(ImageFilter.GaussianBlur(70))

# Editorial translucent wireframe head mesh (sleek biometric arc contours — clean editorial feel)
cyan = (56, 189, 248, 210)
cyan_dim = (56, 189, 248, 95)
amber_soft = (245, 158, 11, 145)
do.ellipse((cx - 165, cy - 235, cx + 165, cy + 195), outline=cyan, width=3)
# Subtle curved vertical meridians
for rx in [48, 96, 138]:
    do.ellipse((cx - rx, cy - 235, cx + rx, cy + 195), outline=cyan_dim, width=2)
# Soft horizontal latitude lines clipped cleanly inside oval
for dy in [-155, -90, -25, 40, 105]:
    frac = 1.0 - (abs(dy + 20) / 215.0) ** 2
    half_w = int(165 * math.sqrt(max(0.08, frac)))
    do.line((cx - half_w, cy + dy, cx + half_w, cy + dy), fill=cyan_dim, width=2)
# Minimal geometric focal dots instead of cartoon oval eyes
for ex in [-58, 58]:
    do.ellipse((cx + ex - 9, cy - 34, cx + ex + 9, cy - 16), fill=(56, 189, 248, 180))
    do.ellipse((cx + ex - 22, cy - 47, cx + ex + 22, cy - 3), outline=cyan_dim, width=2)
do.line((cx, cy - 25, cx, cy + 48), fill=cyan, width=2)
do.line((cx - 38, cy + 100, cx + 38, cy + 100), fill=(56, 189, 248, 150), width=2)
# AI reconstruction floating mosaic squares around right cheek/edge
rng = np.random.default_rng(7)
for _ in range(34):
    ang = rng.uniform(0, 2 * math.pi)
    rad = rng.uniform(115, 290)
    bx = int(cx + math.cos(ang) * rad)
    by = int(cy + math.sin(ang) * rad * 1.15)
    sz = int(rng.integers(14, 38))
    col = amber_soft if rng.random() < 0.22 else (56, 189, 248, int(rng.integers(55, 165)))
    fill_c = (col[0], col[1], col[2], int(col[3] * 0.35))
    do.rectangle((bx, by, bx + sz, by + sz), fill=fill_c, outline=col, width=2)
# Concentric scan rings
do.ellipse((cx - 265, cy - 295, cx + 265, cy + 255), outline=(56, 189, 248, 70), width=2)
do.ellipse((cx - 340, cy - 370, cx + 340, cy + 330), outline=(245, 158, 11, 45), width=2)

# Subtle glow copy of overlay
ov_glow = overlay.filter(ImageFilter.GaussianBlur(10))
sh0302 = Image.alpha_composite(Image.alpha_composite(env3, glow), ov_glow)
sh0302 = Image.alpha_composite(sh0302, overlay).convert("RGB")
sh0302.save(FRAMES / "SH-03-02.png")
print("CREATED SH-03-02.png")

# --- SH-05-01: Canonical CHR-01 expression panel #5 (quiet_unease) + cyan phone light bounce ---
expr = Image.open(ROOT / "02_character_design/refs/CHR-01_expressions.png").convert("RGB")
ew, eh = expr.size
# 2x3 grid -> bottom row, middle column (col 1, row 1)
cw, ch = ew // 3, eh // 2
margin = 10
panel = expr.crop((cw + margin, ch + margin, 2 * cw - margin, eh - margin))
# Scale nicely centered into 1080x1920 midnight slate canvas
canvas = Image.new("RGBA", (W, H), (15, 23, 42, 255))
# Match exact background color of panel edge (#1C293B) seamlessly into radial midnight slate canvas
p_scale = 2.08
pw, ph = int(panel.width * p_scale), int(panel.height * p_scale)
panel_big = panel.resize((pw, ph), Image.Resampling.LANCZOS).convert("RGB")
panel_dark = ImageEnhance.Brightness(panel_big).enhance(0.84)
yy, xx = np.mgrid[0:ph, 0:pw]
# Smooth elliptical feather mask so zero rectangular corners remain
r = np.sqrt(((xx - pw / 2.0) / (pw * 0.44)) ** 2 + ((yy - ph * 0.50) / (ph * 0.48)) ** 2)
alpha = np.clip(1.0 - (r - 0.55) / 0.45, 0.0, 1.0) ** 1.8 * 255
mask = Image.fromarray(alpha.astype(np.uint8), mode="L")
px = (W - pw) // 2
py = int(H * 0.25)
canvas.paste(panel_dark.convert("RGBA"), (px, py), mask)

# Subtle cool cyan smartphone bounce glow from lower front + faint amber cheek rim
light = Image.new("RGBA", (W, H), (0, 0, 0, 0))
dl = ImageDraw.Draw(light)
dl.ellipse((W // 2 - 460, int(H * 0.62), W // 2 + 460, H + 300), fill=(56, 189, 248, 72))
dl.ellipse((-220, int(H * 0.26), 240, int(H * 0.66)), fill=(245, 158, 11, 28))
light = light.filter(ImageFilter.GaussianBlur(130))
sh0501 = Image.alpha_composite(canvas, light).convert("RGB")
sh0501.save(FRAMES / "SH-05-01.png")
print("CREATED SH-05-01.png")

# --- SH-05-02: Quiet dimmed pull-back of SH-01-01 into dark midnight slate negative space ---
base = cover_resize(Image.open(FRAMES / "SH-01-01.png").convert("RGB"), W, H)
base = ImageEnhance.Brightness(base).enhance(0.62)
base = ImageEnhance.Color(base).enhance(0.82)
# Soft vertical midnight fade into calm dark upper space for closing title/outro
arr = np.asarray(base, dtype=np.float32)
slate = np.array([15, 23, 42], dtype=np.float32)
grad = np.clip((np.linspace(0, 1, H) - 0.12) / 0.55, 0.25, 1.0)[:, None, None]
# Darker near top (0..45%) so text breathes quietly
out = arr * grad + slate * (1.0 - grad)
# Subtle vignette
yy, xx = np.mgrid[0:H, 0:W]
dist = np.sqrt(((xx - W/2) / (W*0.65)) ** 2 + ((yy - H*0.62) / (H*0.58)) ** 2)
vig = np.clip(1.0 - 0.42 * np.clip(dist - 0.5, 0, 1), 0.52, 1.0)[:, :, None]
out = np.clip(out * vig, 0, 255).astype(np.uint8)
Image.fromarray(out, mode="RGB").save(FRAMES / "SH-05-02.png")
print("CREATED SH-05-02.png")
