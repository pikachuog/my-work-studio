"""
09_fast_preview.py — Rapid Low-Quality Preview Generator for Stages 4, 5, 6 & Part 5:
  1. Renders updated lush Christmas Tree audit still (s4_00_tree_audit.png, 540x960, cel + Freestyle)
  2. Renders 12 key transition stills across all 4 shots (360x640, cel + Freestyle) & stitches a
     labeled contact sheet (previews/s6_keyframe_contact_sheet.png)
  3. Renders the FULL 960-frame low-resolution SILENT preview MP4 (360x640, 24 FPS, EEVEE 4 samples,
     audio_codec='NONE') to previews/day1_watch_silent_preview_360x640.mp4 so the user can test-read
     their voiceover pacing immediately!
"""

import importlib
import pathlib
import subprocess
import sys
import bpy

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

s04 = importlib.import_module("04_materials_and_outlines")


def _build_contact_sheet(frame_paths, out_sheet):
    """Stitch 12 keyframe PNGs into a 4x3 labeled contact sheet using PIL (or skip gracefully)."""
    try:
        from PIL import Image, ImageDraw
        imgs = [(lbl, Image.open(p).convert("RGB")) for lbl, p in frame_paths if p.exists()]
        if not imgs:
            return
        w, h = imgs[0][1].size
        cols, rows = 4, 3
        sheet = Image.new("RGB", (w * cols, h * rows), (21, 23, 28))
        draw = ImageDraw.Draw(sheet)
        for idx, (lbl, im) in enumerate(imgs[: cols * rows]):
            r, c = divmod(idx, cols)
            x0, y0 = c * w, r * h
            sheet.paste(im, (x0, y0))
            draw.rectangle((x0 + 6, y0 + 6, x0 + 180, y0 + 30), fill=(21, 23, 28))
            draw.text((x0 + 12, y0 + 12), lbl, fill=(248, 250, 252))
        sheet.save(out_sheet)
        print(f"[09_fast_preview] Saved contact sheet: {out_sheet}")
    except Exception as e:
        print(f"[09_fast_preview] Contact sheet note: {e}")


def render_fast_previews(render_full_mp4=True):
    scene = bpy.context.scene
    prev_dir = PROJECT_ROOT / "previews"
    prev_dir.mkdir(parents=True, exist_ok=True)
    kf_dir = prev_dir / "keyframes"
    kf_dir.mkdir(parents=True, exist_ok=True)

    # 1. Lush Christmas Tree Self-Audit Still (Frame 920 — master 3/4 hero framing with cel + Freestyle!)
    scene.render.resolution_x = 540
    scene.render.resolution_y = 960
    scene.render.resolution_percentage = 100
    if hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 16
    s04.setup_freestyle_outlines(thickness_at_1080=1.8)
    scene.render.image_settings.file_format = "PNG"
    scene.frame_set(920)
    scene.render.filepath = str(prev_dir / "s4_00_tree_audit.png")
    bpy.ops.render.render(write_still=True)
    print("[09_fast_preview] Rendered updated Christmas tree self-audit: s4_00_tree_audit.png")

    # 2. 12 Keyframe Transition Stills (360x640, 8 samples, cel + Freestyle) -> Contact Sheet
    key_frames = [
        (0,   "F000 Box Closed"),
        (110, "F110 Lid Open"),
        (144, "F144 Hook Start"),
        (228, "F228 Long Pause"),
        (312, "F312 Explode Start"),
        (360, "F360 Exploded Arc"),
        (415, "F415 Auto Rotor"),
        (495, "F495 Mainspring"),
        (580, "F580 Gear Train"),
        (648, "F648 Escapement"),
        (710, "F710 Balance 4Hz"),
        (888, "F888 Reassembled"),
    ]
    scene.render.resolution_x = 360
    scene.render.resolution_y = 640
    if hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 8
    s04.setup_freestyle_outlines(thickness_at_1080=1.8)

    rendered_kfs = []
    for fnum, label in key_frames:
        scene.frame_set(fnum)
        out_p = kf_dir / f"kf_{fnum:03d}.png"
        scene.render.filepath = str(out_p)
        bpy.ops.render.render(write_still=True)
        rendered_kfs.append((label, out_p))

    _build_contact_sheet(rendered_kfs, prev_dir / "s6_keyframe_contact_sheet.png")

    # 3. FULL 960-frame Low-Res SILENT Preview MP4 (360x640, 24 FPS, EEVEE 4 samples, fast playblast!)
    if render_full_mp4:
        # Disable Freestyle ONLY for the ultra-fast 960-frame low-res pacing playblast (Freestyle stays ON
        # in the saved final .blend for high-quality Colab rendering!) so 960 frames finish in ~2-3 min!
        scene.render.use_freestyle = False
        bpy.context.view_layer.use_freestyle = False
        scene.render.resolution_x = 360
        scene.render.resolution_y = 640
        scene.render.resolution_percentage = 100
        if hasattr(scene.eevee, "taa_render_samples"):
            scene.eevee.taa_render_samples = 4
        scene.frame_start = 0
        scene.frame_end = 959
        scene.render.image_settings.file_format = "FFMPEG"
        scene.render.ffmpeg.format = "MPEG4"
        scene.render.ffmpeg.codec = "H264"
        scene.render.ffmpeg.constant_rate_factor = "MEDIUM"
        scene.render.ffmpeg.ffmpeg_preset = "REALTIME"
        scene.render.ffmpeg.audio_codec = "NONE"
        mp4_path = prev_dir / "day1_watch_silent_preview_360x640.mp4"
        scene.render.filepath = str(mp4_path)
        print(f"[09_fast_preview] Rendering full 960-frame silent playblast -> {mp4_path} ...")
        bpy.ops.render.render(animation=True)
        print(f"[09_fast_preview] Full 960-frame silent preview MP4 complete: {mp4_path}")

        # Re-enable Freestyle so scene stays clean
        scene.render.use_freestyle = True
        bpy.context.view_layer.use_freestyle = True


if __name__ == "__main__":
    render_fast_previews(render_full_mp4=True)
