"""
10_render_config.py — Final 1080x1920, 24 FPS, 960-frame, SILENT Render Configuration + Asset Packing.
"""

import pathlib
import sys
import bpy

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import importlib
import scene_utils as su
s04 = importlib.import_module("04_materials_and_outlines")


def configure_final_render(output_mode="PNG_SEQUENCE", samples=32, color_mode="RGB"):
    """Configure final 1080x1920 @ 24 FPS silent output and pack all assets."""
    scene = bpy.context.scene
    cfg = su.load_config()

    scene.render.fps = 24
    scene.render.fps_base = 1.0
    scene.frame_start = 0
    scene.frame_end = 959
    scene.frame_step = 1
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.resolution_percentage = 100
    scene.render.pixel_aspect_x = 1.0
    scene.render.pixel_aspect_y = 1.0
    scene.render.use_compositing = True
    scene.render.use_sequencer = False
    scene.render.use_file_extension = True
    scene.render.use_overwrite = False

    # Ensure EEVEE Next + crisp samples + Standard color management
    engine_enum = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys()
    if "BLENDER_EEVEE_NEXT" in engine_enum:
        scene.render.engine = "BLENDER_EEVEE_NEXT"
    if hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = int(samples)
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0

    # Lock Freestyle crisp #15171C outlines for final 1080x1920
    s04.setup_freestyle_outlines(thickness_at_1080=1.8)

    # Strictly SILENT (zero audio)
    scene.render.ffmpeg.audio_codec = "NONE"
    if scene.sequence_editor:
        for seq in list(scene.sequence_editor.sequences_all):
            if seq.type == "SOUND":
                scene.sequence_editor.sequences.remove(seq)

    if output_mode == "MP4":
        scene.render.image_settings.file_format = "FFMPEG"
        scene.render.ffmpeg.format = "MPEG4"
        scene.render.ffmpeg.codec = "H264"
        scene.render.ffmpeg.constant_rate_factor = "HIGH"
        scene.render.ffmpeg.ffmpeg_preset = "GOOD"
        out_path = PROJECT_ROOT / "final" / "day1_luxury_watch_1080x1920_silent.mp4"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        scene.render.filepath = str(out_path)
    else:
        scene.render.image_settings.file_format = "PNG"
        scene.render.image_settings.color_mode = color_mode
        scene.render.image_settings.color_depth = "8"
        scene.render.image_settings.compression = 15
        renders_dir = PROJECT_ROOT / "renders"
        renders_dir.mkdir(parents=True, exist_ok=True)
        scene.render.filepath = str(renders_dir / "frame_")

    # Pack all external assets so day1_watch_final.blend is 100% portable for Colab
    try:
        bpy.ops.file.pack_all()
    except Exception:
        pass

    print(
        f"[10_render_config] Final 1080x1920 @ 24 FPS SILENT render configured "
        f"({output_mode}, {color_mode}, {samples} samples, overwrite=False)."
    )


if __name__ == "__main__":
    configure_final_render()
