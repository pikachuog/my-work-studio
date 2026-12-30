import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"c:\Users\hp\Desktop\My stuff\Work\My Work Studio\studio_pipeline\projects\pika_airways")
VID = ROOT / "input" / "pika_airways_final_60fps_silent.mp4"
OUT = ROOT / "06_qa_reports" / "sync_frames"
OUT.mkdir(parents=True, exist_ok=True)

FONT = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 22)

def make_sheet(items, out_name, cols=4):
    tw, th = 270, 480
    pad = 14
    rows = (len(items) + cols - 1) // cols
    sheet = Image.new("RGB", (pad + cols * (tw + pad), 54 + pad + rows * (th + 36 + pad)), "#111319")
    d = ImageDraw.Draw(sheet)
    d.text((pad, 14), out_name.replace(".png", "").upper(), fill="#F8FAFC", font=FONT)
    for i, (ts, lbl) in enumerate(items):
        fp = OUT / f"f_{ts:05.2f}.png"
        subprocess.run(
            ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-ss", f"{ts:.3f}", "-i", str(VID), "-frames:v", "1", "-vf", f"scale={tw}:{th}", str(fp)],
            check=True,
        )
        im = Image.open(fp).convert("RGB")
        r, c = divmod(i, cols)
        x = pad + c * (tw + pad)
        y = 54 + pad + r * (th + 36 + pad)
        sheet.paste(im, (x, y))
        d.text((x + tw // 2, y + th + 18), f"{ts:05.2f}s | {lbl}", fill="#E2E8F0", font=FONT, anchor="mm")
    sp = ROOT / "06_qa_reports" / out_name
    sheet.save(sp)
    print("Saved:", sp)

beats_1_3 = [
    (0.15, "B1 Hook start"),
    (2.50, "B1 Flight"),
    (3.15, "B1 Cutaway"),
    (3.75, "B1 Crack"),
    (5.50, "B1 Corners"),
    (7.20, "B2 Start"),
    (8.10, "B2 Odometer"),
    (10.85, "B2 Inflate"),
    (11.40, "B2 Soda can"),
    (15.20, "B2 End"),
    (16.35, "B3 Flow start"),
    (20.00, "B3 Corner"),
    (21.85, "B3 Paper notch"),
    (24.45, "B3 2X+ stress"),
    (27.80, "B3 End"),
    (28.80, "B4 Start"),
]

beats_4_6 = [
    (30.40, "B4 Cycle 1"),
    (33.50, "B4 Flexing"),
    (37.75, "B4 Crack build"),
    (39.30, "B4 Pre-rip"),
    (39.65, "B4 ROOF RIP!"),
    (40.60, "B4 Decomp"),
    (41.75, "B5 Rewind"),
    (42.30, "B5 Drop sq"),
    (42.65, "B5 Oval snap"),
    (45.50, "B5 Curve flow"),
    (51.50, "B6 Start"),
    (52.50, "B6 Cabin door"),
    (53.70, "B6 Cargo hatch"),
    (57.50, "B6 Hero"),
    (59.50, "B6 Resolve"),
    (61.20, "B6 End"),
]

make_sheet(beats_1_3, "sync_sheet_beats_1_3.png")
make_sheet(beats_4_6, "sync_sheet_beats_4_6.png")
