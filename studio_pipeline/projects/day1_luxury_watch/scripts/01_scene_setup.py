import bpy
import json
import os


PROJECT_DIR = os.environ.get("WATCH_PROJECT_DIR", "/content/watch")
CONFIG_PATH = os.path.join(PROJECT_DIR, "config.json")


def load_config():
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return {
        "specs": {
            "fps": 24,
            "frame_start": 0,
            "frame_end": 959,
            "final_resolution": [1080, 1920],
            "view_transform": "Standard",
            "look": "None",
            "exposure": 0.0,
        },
        "palette": {
            "midnight_blue_bezel": "#44576D",
            "midnight_blue_shadow": "#2A3543",
            "champagne_gold": "#C9AC82",
            "champagne_gold_shadow": "#887458",
            "champagne_gold_highlight": "#E7C595",
            "ruby_jewel": "#955B98",
            "steel_silver": "#BCC4CE",
            "steel_shadow": "#7E8794",
            "sapphire_tint": "#D4E4EE",
            "gift_box_navy": "#2E394B",
            "gift_box_navy_shadow": "#1E2634",
            "velvet_cushion_navy": "#2F456E",
            "velvet_cushion_shadow": "#1C2B47",
            "honey_wood_table": "#CB9965",
            "honey_wood_shadow": "#966A3E",
            "evergreen_tree": "#405135",
            "evergreen_shadow": "#26331F",
            "warm_wall": "#BFA98E",
            "window_winter_blue": "#C8DBE8",
            "fairy_light_glow": "#FFE4A0",
            "ink_outline": "#1A1C22",
        },
        "timeline_markers": [],
    }


def ensure_collection(name, parent=None):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    if parent is None:
        bpy.context.scene.collection.children.link(col)
    else:
        parent.children.link(col)
    return col


def link_to_collection(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def setup_scene(cfg=None):
    if cfg is None:
        cfg = load_config()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    specs = cfg["specs"]

    scene.render.fps = specs["fps"]
    scene.frame_start = specs["frame_start"]
    scene.frame_end = specs["frame_end"]
    scene.frame_set(specs["frame_start"])
    scene.render.resolution_x = specs["final_resolution"][0]
    scene.render.resolution_y = specs["final_resolution"][1]
    scene.render.resolution_percentage = 100

    # Strict silent output
    scene.render.image_settings.file_format = "PNG"
    scene.render.ffmpeg.audio_codec = "NONE"

    # Crisp toon color management
    scene.view_settings.view_transform = specs.get("view_transform", "Standard")
    try:
        scene.view_settings.look = specs.get("look", "None")
    except Exception:
        scene.view_settings.look = "None"
    scene.view_settings.exposure = specs.get("exposure", 0.0)
    scene.view_settings.gamma = 1.0

    # Standard studio collections
    for cname in ("Watch_Case", "Watch_Movement", "Watch_Bracelet", "Gift_Box", "Christmas_Environment", "Cameras_And_Lights"):
        ensure_collection(cname)

    # Clear any VSE audio strips (safety check)
    if scene.sequence_editor:
        for strip in list(scene.sequence_editor.sequences):
            if strip.type == "SOUND":
                scene.sequence_editor.sequences.remove(strip)

    # Store reference paths as scene metadata
    scene["watch_project_dir"] = PROJECT_DIR
    scene["day1_config_loaded"] = True
    return scene


if __name__ == "__main__":
    cfg = load_config()
    s = setup_scene(cfg)
    ckpt = os.path.join(PROJECT_DIR, "checkpoints", "day1_watch_v01_blockout.blend")
    os.makedirs(os.path.dirname(ckpt), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=ckpt)
    print(f"STAGE_01_SETUP_OK fps={s.render.fps} frames={s.frame_start}-{s.frame_end} saved={ckpt}")
