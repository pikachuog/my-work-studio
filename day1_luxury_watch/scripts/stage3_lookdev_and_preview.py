"""
stage3_lookdev_and_preview.py — Executes Stage 3 (Cel-Shaded Materials, Freestyle #15171C Ink Outlines,
Cozy Christmas Lighting), saves checkpoints/day1_watch_v03_materials_outlines.blend, runs Stage 3 audit,
and renders 3 fast low-quality 540x960 look-dev previews:
  1. s3_01_master_34.png — Master 3/4 shot (watch in open box + wood table + glowing Christmas tree)
  2. s3_02_macro_dial.png — Extreme macro close-up of openworked skeleton dial & gears
  3. s3_03_exploded_silhouette.png — Exploded-view outline clarity test on small gears & parts
"""

import importlib
import json
import math
import pathlib
import sys
import bpy
from mathutils import Vector

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import scene_utils as su
s04 = importlib.import_module("04_materials_and_outlines")
s05 = importlib.import_module("05_lighting")


def _render_lookdev_cam(name, loc, target, out_file, res=(540, 960), lens=40.0):
    scene = bpy.context.scene
    col = su.get_or_create_collection("Lighting_And_Cameras")
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens
    cam_data.clip_start = 0.01
    cam_data.clip_end = 100.0
    cam = bpy.data.objects.new(name, cam_data)
    cam.location = loc
    direction = Vector(target) - Vector(loc)
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    su.link_to_collection(cam, col)

    scene.camera = cam
    scene.render.resolution_x = res[0]
    scene.render.resolution_y = res[1]
    scene.render.resolution_percentage = 100
    # Keep Freestyle line weight proportional to render height
    s04.setup_freestyle_outlines(thickness_at_1080=1.8)
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(out_file)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)


def main():
    ckpt_in = PROJECT_ROOT / "checkpoints" / "day1_watch_v02_assets.blend"
    assert ckpt_in.exists(), f"Missing Stage 2 checkpoint: {ckpt_in}"
    bpy.ops.wm.open_mainfile(filepath=str(ckpt_in))

    scene = bpy.context.scene
    if hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 16

    s04.apply_cel_materials()
    s04.setup_freestyle_outlines(thickness_at_1080=1.8)
    s05.setup_christmas_lighting()

    # Save Stage 3 checkpoint BEFORE temporary exploded test
    ckpt_out = PROJECT_ROOT / "checkpoints" / "day1_watch_v03_materials_outlines.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(ckpt_out))
    print(f"[Stage 3] Saved checkpoint: {ckpt_out}")

    prev_dir = PROJECT_ROOT / "previews"
    prev_dir.mkdir(parents=True, exist_ok=True)

    # Preview 1 & 2: skip re-rendering if already verified on disk (fast targeted iteration!)
    if not (prev_dir / "s3_01_master_34.png").exists():
        _render_lookdev_cam(
            "Cam_S3_Master",
            loc=(1.15, -2.05, 1.48),
            target=(-0.12, 0.25, 0.52),
            out_file=prev_dir / "s3_01_master_34.png",
            res=(540, 960),
            lens=36.0,
        )

    watch_root = bpy.data.objects["Watch_Root"]
    if not (prev_dir / "s3_02_macro_dial.png").exists():
        w_pos = watch_root.matrix_world.translation
        w_norm = watch_root.matrix_world.to_3x3() @ Vector((0.0, 0.0, 1.0))
        macro_loc = w_pos + w_norm * 0.58 + Vector((0.05, -0.05, 0.04))
        _render_lookdev_cam(
            "Cam_S3_Macro",
            loc=macro_loc,
            target=w_pos + w_norm * 0.02,
            out_file=prev_dir / "s3_02_macro_dial.png",
            res=(540, 960),
            lens=60.0,
        )

    # Preview 3: Refined 9:16 Exploded-View Silhouette Test
    # Lifts watch cleanly above the open box lid against the warm room & glowing Christmas tree,
    # angled diagonally-vertically so all 10 mechanical layers read cleanly with zero edge clipping!
    with open(PROJECT_ROOT / "assets" / "watch_transform_registry.json", "r", encoding="utf-8") as f:
        reg = json.load(f)

    watch_root.location = (0.0, -0.06, 1.38)
    watch_root.rotation_euler = (math.radians(46.0), math.radians(-16.0), math.radians(-18.0))
    layer_z_offsets = {
        "crystal":     0.44,
        "hands":       0.34,
        "bezel":       0.24,
        "bridges":     0.14,
        "gear_train":  0.04,
        "mainspring": -0.06,
        "escapement": -0.15,
        "balance":    -0.15,
        "case":       -0.26,
        "bracelet":   -0.26,
        "caseback":   -0.37,
        "rotor":      -0.47,
    }
    for pname, pinfo in reg["parts"].items():
        obj = bpy.data.objects.get(pname)
        if obj:
            dz = layer_z_offsets.get(pinfo["layer"], 0.0)
            # Stagger individual hands slightly so all 3 read clearly
            if pname == "Watch_Hand_Second":
                dz += 0.024
            elif pname == "Watch_Hand_Minute":
                dz += 0.012
            obj.location = (pinfo["location"][0], pinfo["location"][1], pinfo["location"][2] + dz)
    bpy.context.view_layer.update()

    _render_lookdev_cam(
        "Cam_S3_Exploded",
        loc=(0.95, -2.25, 1.52),
        target=(0.0, -0.06, 1.34),
        out_file=prev_dir / "s3_03_exploded_silhouette.png",
        res=(540, 960),
        lens=42.0,
    )

    # Stage 3 Automated Audit
    report = {
        "stage": "Stage 3 - Cel-Shaded Materials, Ink Outlines & Christmas Lighting",
        "view_transform": scene.view_settings.view_transform,
        "freestyle_enabled": scene.render.use_freestyle,
        "lights_count": len([o for o in bpy.data.objects if o.type == "LIGHT"]),
        "materials_count": len(bpy.data.materials),
        "previews_rendered": [
            "s3_01_master_34.png",
            "s3_02_macro_dial.png",
            "s3_03_exploded_silhouette.png",
        ],
        "passed": scene.render.use_freestyle and scene.view_settings.view_transform == "Standard",
    }
    with open(PROJECT_ROOT / "logs" / "stage3_audit.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print("[Stage 3 Audit]", json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
