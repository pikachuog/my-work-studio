"""
Stage 3 Look-Dev Builder & Rapid Low-Quality Preview Generator
Rebuilds upgraded v2 watch & lush Christmas environment, applies 3-band cel shaders +
uniform Freestyle black ink outlines + cozy Christmas lighting + fairy-light bloom,
saves day1_watch_v03_materials_outlines.blend, and renders 3 fast 540x960 EEVEE-Next previews:
1. Master three-quarter shot (watch in open box, Christmas tree + snowy winter window!)
2. Extreme macro close-up of skeleton dial, gears, rubies, sapphire glint
3. Exploded-view silhouette test proving crisp outline clarity on small gears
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


def _set_cam(loc, target, lens=38):
    cd = bpy.data.cameras.new("LD_Cam")
    cd.lens = lens
    c = bpy.data.objects.new("LD_Cam", cd)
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

    # Save v03 checkpoint
    ckpt = os.path.join(PROJECT_DIR, "checkpoints", "day1_watch_v03_materials_outlines.blend")
    bpy.ops.wm.save_as_mainfile(filepath=ckpt)
    print("SAVED:", ckpt, flush=True)

    # Fast 540x960 Cycles OptiX GPU cel-shaded look-dev previews (~1-2s each!)
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'GPU'
    scene.cycles.samples = 16
    scene.cycles.use_denoising = False
    scene.render.resolution_x, scene.render.resolution_y = 540, 960
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    fs = scene.view_layers[0].freestyle_settings

    def snap(fname, loc, tgt, lens=38, thickness=1.55):
        cam, cd = _set_cam(loc, tgt, lens=lens)
        fp = os.path.join(PREVIEWS_DIR, fname)
        scene.render.filepath = fp
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(cam, do_unlink=True)
        bpy.data.cameras.remove(cd, do_unlink=True)
        print("LOOKDEV_OK:", fp, os.path.getsize(fp), flush=True)

    # 1. Master 3/4 shot (matches ref_master_scene.png composition!)
    lid_pivot.rotation_euler = (math.radians(-95), 0.0, 0.0)
    snap("s3_01_master_3quarter.png", (0.88, -2.52, 1.56), (-0.28, 0.65, 0.56), lens=36, thickness=1.6)

    # 2. Extreme macro close-up of skeleton dial & gears (slightly thinner ink for crisp teeth!)
    # Compute world center of watch dial
    bpy.context.view_layer.update()
    w_pos = watch_root.matrix_world.translation.copy()
    w_nrm = (watch_root.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
    snap("s3_02_macro_dial.png", tuple(w_pos + w_nrm * 0.72 + Vector((0.06, -0.04, 0.04))), tuple(w_pos), lens=65, thickness=1.05)

    # 3. Quick exploded silhouette test (local Z separation along crystal normal)
    explode_z = {
        "Watch_Sapphire_Crystal_Front": 0.42,
        "Watch_Crystal_Glint": 0.42,
        "Hand_Second": 0.32, "Hand_Minute": 0.28, "Hand_Hour": 0.24,
        "Watch_Bezel_Octagon": 0.18,
        "Watch_Chapter_Ring": 0.12,
        "Movement_Skeleton_Bridges": 0.05,
        "Movement_Balance_Wheel": -0.04,
        "Movement_Mainspring_Barrel": -0.10,
        "Gear_01_Center": -0.15, "Gear_02_Third": -0.15, "Gear_03_Fourth": -0.16,
        "Gear_04_Minute": -0.16, "Gear_05_Winding": -0.17, "Gear_06_Aux": -0.17,
        "Movement_Escape_Wheel": -0.22, "Movement_Pallet_Fork": -0.22,
        "Watch_Case_Main": -0.32, "Watch_Crown_Hex": -0.32,
        "Watch_Caseback_Ring": -0.44, "Watch_Sapphire_Crystal_Back": -0.48,
        "Movement_Automatic_Rotor": -0.56,
    }
    saved_locs = {}
    for oname, dz in explode_z.items():
        o = bpy.data.objects.get(oname)
        if o:
            saved_locs[oname] = o.location.copy()
            o.location = (o.location.x, o.location.y, o.location.z + dz)
    watch_root.location = (0.0, 0.0, 0.92)
    bpy.context.view_layer.update()
    snap("s3_03_exploded_silhouette.png", (1.28, -1.55, 1.38), (0.0, 0.05, 0.88), lens=42, thickness=1.15)
    print("STAGE_03_LOOKDEV_COMPLETE", flush=True)


if __name__ == "__main__":
    main()
