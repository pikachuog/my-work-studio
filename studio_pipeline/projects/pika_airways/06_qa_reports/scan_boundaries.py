import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"c:\Users\hp\Desktop\My stuff\Work\My Work Studio\studio_pipeline\projects\pika_airways")
VID = ROOT / "input" / "pika_airways_final_60fps_silent.mp4"
OUT = ROOT / "06_qa_reports" / "sync_frames_exact"
OUT.mkdir(parents=True, exist_ok=True)
FONT = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 20)

times = [
    0.05, 0.20, 6.70, 7.05, 7.35, 15.80, 16.10, 16.40,
    28.40, 28.70, 29.00, 39.20, 39.45, 39.60, 41.50, 41.80,
    42.10, 42.45, 51.20, 51.55, 52.15, 52.45, 53.40, 53.75,
    58.90, 59.35, 59.95, 60.40,
]

cols = 7
tw, th = 220, 390
pad = 10
rows = (len(times) + cols - 1) // cols
sheet = Image.new("RGB", (pad + cols * (tw + pad), 44 + pad + rows * (th + 30 + pad)), "#111319")
d = ImageDraw.Draw(sheet)
d.text((pad, 10), "EXACT BEAT & CAPTION BOUNDARY SCAN", fill="#F8FAFC", font=FONT)

for i, ts in enumerate(times):
    fp = OUT / f"e_{ts:05.2f}.png"
    subprocess.run(
        ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-ss", f"{ts:.3f}", "-i", str(VID), "-frames:v", "1", "-vf", f"scale={tw}:{th}", str(fp)],
        check=True,
    )
    im = Image.open(fp).convert("RGB")
    r, c = divmod(i, cols)
    x = pad + c * (tw + pad)
    y = 44 + pad + r * (th + 30 + pad)
    sheet.paste(im, (x, y))
    d.text((x + tw // 2, y + th + 15), f"{ts:05.2f}s", fill="#E2E8F0", font=FONT, anchor="mm")

out_p = ROOT / "06_qa_reports" / "exact_boundaries_scan.png"
sheet.save(out_p)
print("Saved:", out_p)
