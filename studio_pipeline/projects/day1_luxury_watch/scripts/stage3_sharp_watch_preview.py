"""
Stage 3 Sharp Watch Override Approval Preview (1080x1920 Full HD!)
Keeps approved color theme, box, tree, and lighting completely intact.
Renders ONLY the 2 requested sharp approval stills:
1. s3_01_master_3quarter.png (1080x1920, 32 spp Cycles CUDA)
2. s3_watch_closeup.png (1080x1920, 32 spp — watch fills ~80% of frame width!)
"""
import bpy
import importlib.util
import math
import os
from mathutils import Vector

PROJECT_DIR = os.environ.get("WATCH_PROJECT_DIR", "/content/watch")
SCRIPTS_DIR = os.path.join(PROJECT_DIR, "scripts")
PREVIEWS_DIR = os.path.join(PROJECT_DIR, "previews")
os.makedirs(PREVIEWS_DIR, exist_ok=True)


def _load(name, fname):
    spec = importlib.util.spec_from_file_location(name, os.path.join(SCRIPTS_DIR, fname))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _set_cam(loc, target, lens=36):
    cd = bpy.data.cameras.new("SHARP_Cam")
    cd.lens = lens
    c = bpy.data.objects.new("SHARP_Cam", cd)
    bpy.context.scene.collection.objects.link(c)
    c.location = loc
    c.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = c
    return c, cd


def main():
    s01 = _load("s01", "01_scene_setup.py")
    s02 = _load("s02", "02_assets_watch.py")
    s03 = _load("s03", "03_assets_environment.py")
    s04 = _load("s04", "04_materials_and_outlines.py")
    s05 = _load("s05", "05_lighting.py")

    cfg = s01.load_config()
    scene = s01.setup_scene(cfg)
    watch_root, reg = s02.build_watch()
    s02.save_registry(reg, PROJECT_DIR)
    box_root, lid_pivot = s03.build_gift_box()
    s03.build_environment()
    s03.place_watch_on_cushion(watch_root, box_root)
    s04.apply_materials_and_outlines(cfg["palette"])
    s05.setup_lighting()

    # Save updated v03 checkpoint
    ckpt = os.path.join(PROJECT_DIR, "checkpoints", "day1_watch_v03_materials_outlines.blend")
    bpy.ops.wm.save_as_mainfile(filepath=ckpt)
    print("SAVED:", ckpt, flush=True)

    # Full crisp 1080x1920 approval stills (32 samples Cycles CUDA)
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'GPU'
    scene.cycles.samples = 32
    scene.cycles.use_denoising = False
    scene.render.resolution_x, scene.render.resolution_y = 1080, 1920
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'

    def snap(fname, loc, tgt, lens=36):
        cam, cd = _set_cam(loc, tgt, lens=lens)
        fp = os.path.join(PREVIEWS_DIR, fname)
        scene.render.filepath = fp
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(cam, do_unlink=True)
        bpy.data.cameras.remove(cd, do_unlink=True)
        print("SHARP_OK:", fp, os.path.getsize(fp), flush=True)

    # 1. Master 3/4 shot (same approved color theme & framing!)
    lid_pivot.rotation_euler = (math.radians(-95), 0.0, 0.0)
    snap("s3_01_master_3quarter.png", (0.88, -2.52, 1.56), (-0.28, 0.65, 0.56), lens=36)

    # 2. Tight front close-up filling ~80% of frame width with the watch!
    bpy.context.view_layer.update()
    w_pos = watch_root.matrix_world.translation.copy()
    w_nrm = (watch_root.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
    w_up = (watch_root.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
    # Slight right-high hint? Pure crisp front shot matching turnaround clarity
    snap("s3_watch_closeup.png", tuple(w_pos + w_nrm * 0.92 + w_up * 0.01), tuple(w_pos), lens=56)

    print("STAGE3_SHARP_OVERRIDE_DONE", flush=True)


if __name__ == "__main__":
    main()
