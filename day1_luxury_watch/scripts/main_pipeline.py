"""
main_pipeline.py — End-to-End Modular Production Orchestrator for Day 1: The Luxury Mechanical Watch.
Executes Stages 1 -> 6 cleanly from scratch with the upgraded lush Christmas tree, saves all versioned
.blend checkpoints (including packed day1_watch_final.blend for Colab rendering), runs full automated QA,
and generates the updated tree audit still, 12-frame transition contact sheet, and full 960-frame silent
low-res preview MP4!
"""

import importlib
import pathlib
import sys
import bpy

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

s01 = importlib.import_module("01_scene_setup")
s02 = importlib.import_module("02_assets_watch")
s03 = importlib.import_module("03_assets_environment")
s04 = importlib.import_module("04_materials_and_outlines")
s05 = importlib.import_module("05_lighting")
s06 = importlib.import_module("06_animation_mechanics")
s07 = importlib.import_module("07_animation_exploded_view")
s08 = importlib.import_module("08_camera_and_markers")
s09 = importlib.import_module("09_fast_preview")
s10 = importlib.import_module("10_render_config")
s11 = importlib.import_module("11_validation_and_audit")


def save_ckpt(filename):
    p = PROJECT_ROOT / "checkpoints" / filename
    p.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(p))
    print(f"[main_pipeline] Saved checkpoint: {p}")


def main():
    # Stage 1 & 2: Scene Setup + Sleek Watch + Lush Upgraded Christmas Tree & Environment
    s01.setup_scene(reset=True)
    s02.build_watch()
    s03.build_gift_box()
    s03.build_environment()
    save_ckpt("day1_watch_v02_assets.blend")

    # Stage 3: 2/3-Tone Cel Materials, Crisp Uniform #15171C Freestyle Outlines & Christmas Lighting
    s04.apply_cel_materials()
    s04.setup_freestyle_outlines(thickness_at_1080=1.8)
    s05.setup_christmas_lighting()
    save_ckpt("day1_watch_v03_materials_outlines.blend")

    # Stage 4 & 5: Mechanical Animation System + Registry-Driven Exploded View & Exact Reassembly
    s06.apply_all_mechanical_animations()
    s07.apply_exploded_view_animation()
    save_ckpt("day1_watch_v04_animation.blend")

    # Stage 6: 13 Silent Voiceover Timeline Markers + 960-Frame Cinematic Camera Choreography
    s08.setup_timeline_markers()
    s08.setup_cinematic_camera()
    save_ckpt("day1_watch_v05_camera_preview.blend")

    # Final Render Config + Asset Packing -> day1_watch_final.blend (ready for Colab 1080x1920 render!)
    s10.configure_final_render(output_mode="PNG_SEQUENCE")
    save_ckpt("day1_watch_final.blend")

    # Automated Full-Pipeline QA Audit
    audit = s11.run_full_audit()
    assert audit["passed"], f"Full pipeline audit FAILED: {audit['errors']}"

    # Rapid Low-Quality Previews (Tree Audit Still + 12-Frame Contact Sheet; full low-res MP4 opt-in)
    import os
    render_mp4 = os.environ.get("RENDER_FULL_PREVIEW_MP4", "0") == "1"
    s09.render_fast_previews(render_full_mp4=render_mp4)
    print(f"[main_pipeline] ALL STAGES (1-6 + PREVIEW, full_mp4={render_mp4}) COMPLETED SUCCESSFULLY.")


if __name__ == "__main__":
    main()
