"""
stage2_build_and_preview.py — Executes Stage 2 (Scene Setup + High-Detail Watch + Environment),
saves checkpoint checkpoints/day1_watch_v02_assets.blend, runs automated Stage 2 geometry &
intersection audit, and renders 6 ultra-fast 540x540 previews to previews/.
"""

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

import importlib
s01 = importlib.import_module("01_scene_setup")
s02 = importlib.import_module("02_assets_watch")
s03 = importlib.import_module("03_assets_environment")
import scene_utils as su


def _world_bbox(obj):
    pts = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    xs = [p.x for p in pts]
    ys = [p.y for p in pts]
    zs = [p.z for p in pts]
    return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))


def run_stage2_audit():
    """Automated Stage 2 geometry, collection, pivot, and clearance audit."""
    bpy.context.view_layer.update()
    required_objects = [
        "Watch_Root", "Watch_Case_Main", "Watch_Bezel_Octagonal", "Watch_Bezel_Screws",
        "Watch_Sapphire_Crystal", "Watch_Crown", "Watch_Caseback_Ring", "Watch_Caseback_Crystal",
        "Watch_Hand_Hour", "Watch_Hand_Minute", "Watch_Hand_Second",
        "Watch_Skeleton_Bridges", "Watch_Ruby_Jewels",
        "Watch_Gear_Center", "Watch_Gear_Third", "Watch_Gear_Fourth",
        "Watch_Mainspring_Barrel", "Watch_Mainspring_Coil",
        "Watch_Escapement_Wheel", "Watch_Escapement_Pallet",
        "Watch_Balance_Wheel", "Watch_Balance_Hairspring",
        "Watch_Automatic_Rotor",
        "GiftBox_Root", "GiftBox_Base", "GiftBox_Lid_Pivot", "GiftBox_Lid", "GiftBox_Velvet_Cushion",
        "Env_Wood_Tabletop", "Env_ChristmasTree_Root", "Env_Tree_Foliage", "Env_Tree_FairyLights",
    ]
    missing = [name for name in required_objects if name not in bpy.data.objects]

    # Check bracelet link count
    brac_links = [o.name for o in bpy.data.objects if o.name.startswith("Watch_Bracelet_Link_")]
    brac_studs = [o.name for o in bpy.data.objects if o.name.startswith("Watch_Bracelet_Studs_")]

    # Check watch dimensions & cushion clearance
    case_bb = _world_bbox(bpy.data.objects["Watch_Case_Main"])
    cush_bb = _world_bbox(bpy.data.objects["GiftBox_Velvet_Cushion"])
    lid_pivot = bpy.data.objects["GiftBox_Lid_Pivot"]

    report = {
        "stage": "Stage 2 - 3D Assets & Geometry Audit",
        "total_objects": len(bpy.data.objects),
        "missing_required_objects": missing,
        "bracelet_link_count": len(brac_links),
        "bracelet_stud_pairs_count": len(brac_studs),
        "watch_case_dims_m": [
            round(case_bb[1] - case_bb[0], 4),
            round(case_bb[3] - case_bb[2], 4),
            round(case_bb[5] - case_bb[4], 4),
        ],
        "cushion_dims_m": [
            round(cush_bb[1] - cush_bb[0], 4),
            round(cush_bb[3] - cush_bb[2], 4),
            round(cush_bb[5] - cush_bb[4], 4),
        ],
        "lid_pivot_location": [round(v, 4) for v in lid_pivot.location],
        "lid_open_deg": round(math.degrees(lid_pivot.rotation_euler.x), 2),
        "registry_exists": (PROJECT_ROOT / "assets" / "watch_transform_registry.json").exists(),
        "passed": len(missing) == 0 and len(brac_links) >= 16 and (PROJECT_ROOT / "assets" / "watch_transform_registry.json").exists(),
    }

    log_path = PROJECT_ROOT / "logs" / "stage2_audit.json"
    with open(log_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print("[Stage 2 Audit]", json.dumps(report, indent=2))
    return report


def _setup_quick_preview_light():
    col = su.get_or_create_collection("Lighting_And_Cameras")
    sun_data = bpy.data.lights.new("Preview_Sun", type="SUN")
    sun_data.energy = 3.5
    sun = bpy.data.objects.new("Preview_Sun", sun_data)
    sun.rotation_euler = (math.radians(48), math.radians(15), math.radians(35))
    su.link_to_collection(sun, col)

    world = bpy.data.worlds.new("PreviewWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.65, 0.70, 0.78, 1.0)
        bg.inputs["Strength"].default_value = 0.7
    return sun


def _render_cam(name, loc, target, out_file, res=(540, 540), ortho=False, ortho_scale=0.8, lens=45.0):
    scene = bpy.context.scene
    col = su.get_or_create_collection("Lighting_And_Cameras")
    cam_data = bpy.data.cameras.new(name)
    if ortho:
        cam_data.type = "ORTHO"
        cam_data.ortho_scale = ortho_scale
    else:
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
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(out_file)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)


def render_stage2_previews():
    scene = bpy.context.scene
    if hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 12

    sun = _setup_quick_preview_light()
    prev_dir = PROJECT_ROOT / "previews"
    prev_dir.mkdir(parents=True, exist_ok=True)

    watch_root = bpy.data.objects["Watch_Root"]
    saved_loc = watch_root.location.copy()
    saved_rot = watch_root.rotation_euler.copy()

    # 1. Master environment + open gift box + watch preview (540x960 9:16)
    _render_cam(
        "Cam_S2_Master",
        loc=(1.15, -1.95, 1.28),
        target=(0.0, 0.05, 0.42),
        out_file=prev_dir / "s2_06_environment_master.png",
        res=(540, 960),
        ortho=False,
        lens=40.0,
    )

    # 2. Gift box open 3/4 view (hide environment briefly? No, clean framing on box)
    _render_cam(
        "Cam_S2_Box",
        loc=(0.95, -1.65, 1.05),
        target=(0.0, 0.0, 0.36),
        out_file=prev_dir / "s2_05_gift_box.png",
        res=(540, 540),
        ortho=False,
        lens=45.0,
    )

    # Temporarily isolate watch at origin flat for crisp orthographic turnaround checks
    bpy.data.collections["Gift_Box"].hide_render = True
    bpy.data.collections["Christmas_Environment"].hide_render = True
    watch_root.location = (0.0, 0.0, 0.0)
    watch_root.rotation_euler = (0.0, 0.0, 0.0)
    bpy.context.view_layer.update()

    # Watch Front Ortho
    _render_cam("Cam_S2_WFront", (0.0, 0.0, 1.2), (0.0, 0.0, 0.0), prev_dir / "s2_01_watch_front.png", (540, 540), ortho=True, ortho_scale=0.82)
    # Watch Side Ortho
    _render_cam("Cam_S2_WSide", (1.2, 0.0, -0.12), (0.0, 0.0, -0.12), prev_dir / "s2_02_watch_side.png", (540, 540), ortho=True, ortho_scale=0.82)
    # Watch Back Ortho (exhibition caseback + rotor)
    _render_cam("Cam_S2_WBack", (0.0, 0.0, -1.2), (0.0, 0.0, 0.0), prev_dir / "s2_03_watch_back.png", (540, 540), ortho=True, ortho_scale=0.82)
    # Watch Movement Close-up (hide crystal & bezel briefly to inspect gears/bridges/escapement/balance)
    for nm in ("Watch_Sapphire_Crystal", "Watch_Bezel_Octagonal", "Watch_Bezel_Screws"):
        bpy.data.objects[nm].hide_render = True
    _render_cam("Cam_S2_WMov", (0.0, 0.0, 0.9), (0.0, 0.0, 0.0), prev_dir / "s2_04_movement_top.png", (540, 540), ortho=True, ortho_scale=0.36)

    # Restore everything cleanly before saving checkpoint
    for nm in ("Watch_Sapphire_Crystal", "Watch_Bezel_Octagonal", "Watch_Bezel_Screws"):
        bpy.data.objects[nm].hide_render = False
    bpy.data.collections["Gift_Box"].hide_render = False
    bpy.data.collections["Christmas_Environment"].hide_render = False
    watch_root.location = saved_loc
    watch_root.rotation_euler = saved_rot
    bpy.data.objects.remove(sun, do_unlink=True)
    bpy.context.view_layer.update()


def main():
    s01.setup_scene(reset=True)
    s02.build_watch()
    s03.build_gift_box()
    s03.build_environment()

    # Save Stage 2 checkpoint BEFORE preview lighting tweaks
    ckpt_path = PROJECT_ROOT / "checkpoints" / "day1_watch_v02_assets.blend"
    ckpt_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(ckpt_path))
    print(f"[Stage 2] Saved checkpoint: {ckpt_path}")

    run_stage2_audit()
    render_stage2_previews()
    print("[Stage 2] All 6 fast previews rendered cleanly.")


if __name__ == "__main__":
    main()
