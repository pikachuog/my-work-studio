"""Generate 5 original, non-template Boxing Day title style previews side-by-side."""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
from rooms import WinterAssets, draw_twin_houses_vista, draw_snow

WIDTH, HEIGHT = 1080, 1920


def fnt(name: str, size: int) -> ImageFont.FreeTypeFont:
    p = os.path.join(r"C:\Windows\Fonts", name)
    return ImageFont.truetype(p, size) if os.path.exists(p) else ImageFont.load_default()


def make_card(base: Image.Image, idx: int) -> Image.Image:
    im = base.copy()
    ov = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    GOLD = (255, 209, 102, 245)
    CREAM = (248, 241, 224, 255)
    AMBER = (245, 158, 42, 235)
    SHADOW = (4, 14, 22, 215)
    cx = WIDTH // 2

    if idx == 1:
        # 1. STORYBOOK CREST — engraved brass serif bookplate with curved filigree & 4-point star
        f_title = fnt("constanb.ttf", 84)
        f_sub = fnt("constani.ttf", 40)
        d.arc([cx - 295, 162, cx + 295, 295], 195, 345, fill=GOLD, width=3)
        d.arc([cx - 295, 355, cx + 295, 488], 15, 165, fill=GOLD, width=3)
        sy = 164
        d.polygon(
            [(cx, sy - 20), (cx + 7, sy - 6), (cx + 24, sy), (cx + 7, sy + 6),
             (cx, sy + 20), (cx - 7, sy + 6), (cx - 24, sy), (cx - 7, sy - 6)],
            fill=GOLD,
        )
        t1 = "What's in the Box?"
        b1 = d.textbbox((0, 0), t1, font=f_title)
        w1 = b1[2] - b1[0]
        d.text((cx - w1 / 2 + 3, 256), t1, font=f_title, fill=SHADOW)
        d.text((cx - w1 / 2, 252), t1, font=f_title, fill=CREAM)
        t2 = "A Boxing Day Story"
        b2 = d.textbbox((0, 0), t2, font=f_sub)
        d.text((cx - (b2[2] - b2[0]) / 2, 362), t2, font=f_sub, fill=(235, 212, 162, 235))
        d.ellipse([cx - 4, 492, cx + 4, 500], fill=GOLD)

    elif idx == 2:
        # 2. EDITORIAL SPLIT — asymmetric A24/magazine left-aligned + ghosted '12·26' watermark + vertical bar
        f_wm = fnt("constanb.ttf", 215)
        d.text((86, 122), "12·26", font=f_wm, fill=(140, 215, 218, 28))
        d.rounded_rectangle([94, 215, 104, 444], radius=4, fill=AMBER)
        f_big = fnt("corbelb.ttf", 86)
        f_it = fnt("constani.ttf", 50)
        d.text((134, 210), "WHAT'S", font=f_big, fill=CREAM)
        d.text((134, 294), "IN THE BOX?", font=f_big, fill=(255, 214, 118, 255))
        d.text((136, 392), "Two homes. One quiet morning.", font=f_it, fill=(204, 228, 226, 225))

    elif idx == 3:
        # 3. HANGING GIFT TAG — tilted die-cut kraft-paper tag dangling from twine string!
        tag = Image.new("RGBA", (780, 420), (0, 0, 0, 0))
        td = ImageDraw.Draw(tag)
        poly = [(95, 70), (685, 70), (740, 148), (740, 368), (40, 368), (40, 148)]
        td.polygon(poly, fill=(238, 222, 188, 248), outline=(176, 138, 86, 255), width=4)
        poly_in = [(106, 86), (674, 86), (722, 154), (722, 352), (58, 352), (58, 154)]
        td.polygon(poly_in, outline=(194, 72, 78, 195), width=3)
        # Brass eyelet punch-hole
        td.ellipse([372, 92, 408, 128], fill=(10, 26, 38, 255), outline=(198, 152, 72, 255), width=5)
        f_tag = fnt("constanb.ttf", 68)
        f_sm = fnt("constani.ttf", 34)
        tt = "What's in the Box?"
        bt = td.textbbox((0, 0), tt, font=f_tag)
        td.text((390 - (bt[2] - bt[0]) / 2, 170), tt, font=f_tag, fill=(28, 34, 38, 255))
        ts = "For: everyone who kept building"
        bs = td.textbbox((0, 0), ts, font=f_sm)
        td.text((390 - (bs[2] - bs[0]) / 2, 272), ts, font=f_sm, fill=(148, 52, 58, 240))
        d.line([(cx + 12, 0), (cx - 10, 245)], fill=(214, 188, 142, 225), width=4)
        rot = tag.rotate(-3.8, resample=Image.Resampling.BICUBIC, expand=True)
        ov.paste(rot, (cx - rot.size[0] // 2, 128), rot)

    elif idx == 4:
        # 4. FROSTED WINDOW & FAIRY WIRE — translucent rounded pane + warm glowing string lights
        d.rounded_rectangle([cx - 395, 178, cx + 395, 478], radius=160, fill=(16, 42, 54, 130), outline=(195, 232, 236, 135), width=3)
        pts = [(cx - 370 + i * 74, 198 + int(math.sin(i / 10.0 * math.pi) * 34)) for i in range(11)]
        d.line(pts, fill=(92, 122, 128, 200), width=3)
        for i, (px, py) in enumerate(pts[1:-1]):
            c = GOLD if i % 2 == 0 else (255, 242, 200, 245)
            d.ellipse([px - 12, py - 12, px + 12, py + 12], fill=(c[0], c[1], c[2], 70))
            d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=c)
        f_w = fnt("corbelb.ttf", 76)
        f_ws = fnt("corbel.ttf", 34)
        t1 = "WHAT'S IN THE BOX?"
        b1 = d.textbbox((0, 0), t1, font=f_w)
        d.text((cx - (b1[2] - b1[0]) / 2 + 2, 294), t1, font=f_w, fill=SHADOW)
        d.text((cx - (b1[2] - b1[0]) / 2, 290), t1, font=f_w, fill=CREAM)
        t2 = "December 26  ·  Two Homes"
        b2 = d.textbbox((0, 0), t2, font=f_ws)
        d.text((cx - (b2[2] - b2[0]) / 2, 396), t2, font=f_ws, fill=(176, 224, 226, 230))

    else:
        # 5. MINIMAL CINEMA HAIRLINES — theatrical wide-tracked serif + flanking side hairlines (no underline!)
        f_c = fnt("constan.ttf", 48)
        f_c2 = fnt("constan.ttf", 28)
        spaced = " ".join("WHAT'S IN THE BOX")
        b = d.textbbox((0, 0), spaced, font=f_c)
        tw = b[2] - b[0]
        ty = 278
        d.text((cx - tw / 2 + 2, ty + 3), spaced, font=f_c, fill=SHADOW)
        d.text((cx - tw / 2, ty), spaced, font=f_c, fill=CREAM)
        mid_y = ty + (b[3] + b[1]) * 0.5
        d.line([(56, mid_y), (cx - tw / 2 - 26, mid_y)], fill=(255, 209, 102, 215), width=2)
        d.line([(cx + tw / 2 + 26, mid_y), (WIDTH - 56, mid_y)], fill=(255, 209, 102, 215), width=2)
        sub = "·   B O X I N G   D A Y   ·"
        bs = d.textbbox((0, 0), sub, font=f_c2)
        d.text((cx - (bs[2] - bs[0]) / 2, ty + 88), sub, font=f_c2, fill=(195, 228, 226, 205))

    im.paste(ov, (0, 0), ov)
    return im


def main() -> None:
    assets = WinterAssets()
    base = assets.sky_full.copy()
    draw_twin_houses_vista(base, assets, 2.2, dawn=0.0, left_bright=1.0, right_bright=0.35)
    draw_snow(base, assets, 2.2, alpha=0.92)

    labels = [
        "1. Storybook Crest",
        "2. Editorial Split (12·26)",
        "3. Hanging Gift Tag",
        "4. Frosted Window & Lights",
        "5. Cinema Side Hairlines",
    ]
    tw, th = 324, 576
    sheet = Image.new("RGB", (tw * 5, th + 56), (6, 16, 24))
    sd = ImageDraw.Draw(sheet)
    lf = fnt("segoeuib.ttf", 22)
    for i in range(5):
        card = make_card(base, i + 1).resize((tw, th), Image.Resampling.LANCZOS)
        sheet.paste(card, (i * tw, 56))
        lb = sd.textbbox((0, 0), labels[i], font=lf)
        sd.text((i * tw + tw // 2 - (lb[2] - lb[0]) // 2, 14), labels[i], font=lf, fill=(242, 248, 246))

    out_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "title_styles_preview.png")
    sheet.save(out_p)
    print(f"Saved {out_p}")


if __name__ == "__main__":
    main()
