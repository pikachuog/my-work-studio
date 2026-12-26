"""
01_scene_setup.py — Scene configuration, collections, color management, and reference image loaders.
Target: Blender 4.5 LTS (EEVEE Next / Workbench / Cycles).
"""

import json
import math
import os
import pathlib
import bpy
from mathutils import Vector

PROJECT_ROOT = pathlib.Path(__file__).resolve().parent.parent


def load_config():
    cfg_path = PROJECT_ROOT / "project_config.json"
    with open(cfg_path, "r", encoding="utf-8") as f:
        return json.load(f)


def hex_to_rgba(hex_str, alpha=1.0):
    h = hex_str.lstrip("#")
    srgb = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return (lin[0], lin[1], lin[2], alpha)


def get_or_create_collection(name, parent=None):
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


def setup_scene(reset=True):
    if reset:
        bpy.ops.wm.read_factory_settings(use_empty=True)

    cfg = load_config()
    scene = bpy.context.scene

    # Timeline — exact 40s @ 24 FPS = 960 frames (0..959), SILENT
    scene.render.fps = cfg["timeline"]["fps"]
    scene.render.fps_base = 1.0
    scene.frame_start = cfg["timeline"]["frame_start"]
    scene.frame_end = cfg["timeline"]["frame_end"]
    scene.frame_set(0)

    # Ensure zero audio in VSE and audio codec NONE
    if scene.sequence_editor:
        for seq in list(scene.sequence_editor.sequences_all):
            if seq.type == "SOUND":
                scene.sequence_editor.sequences.remove(seq)
    scene.render.ffmpeg.audio_codec = "NONE"

    # Resolution — 9:16 vertical default
    scene.render.resolution_x = cfg["render"]["final"]["resolution_x"]
    scene.render.resolution_y = cfg["render"]["final"]["resolution_y"]
    scene.render.resolution_percentage = 100

    # Render engine — Blender 4.5 EEVEE Next
    engine_enum = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys()
    if "BLENDER_EEVEE_NEXT" in engine_enum:
        scene.render.engine = "BLENDER_EEVEE_NEXT"
    elif "BLENDER_EEVEE" in engine_enum:
        scene.render.engine = "BLENDER_EEVEE"

    # Color management — Standard preserves punchy cel-shaded HEX colors
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0

    # Collections
    for col_name in [
        "Watch_Case",
        "Watch_Movement",
        "Watch_Bracelet",
        "Gift_Box",
        "Christmas_Environment",
        "Lighting_And_Cameras",
        "References",
    ]:
        get_or_create_collection(col_name)

    return scene, cfg


def load_reference_empties(cfg=None, visible=False):
    """Optionally load reference images as non-rendering orthographic empties."""
    if cfg is None:
        cfg = load_config()
    ref_col = get_or_create_collection("References")
    ref_col.hide_render = True
    ref_col.hide_viewport = not visible

    ref_specs = [
        ("Ref_Watch_Turnaround", cfg["references"]["watch_turnaround"], (0.0, 1.5, 0.5), (math.radians(90), 0, 0), 1.5),
        ("Ref_Movement_Parts", cfg["references"]["movement_parts"], (2.0, 1.5, 0.5), (math.radians(90), 0, 0), 1.5),
        ("Ref_Gift_Box", cfg["references"]["gift_box_turnaround"], (-2.0, 1.5, 0.5), (math.radians(90), 0, 0), 1.5),
    ]
    for name, rel_path, loc, rot, size in ref_specs:
        full_path = PROJECT_ROOT / rel_path
        if not full_path.exists():
            continue
        empty = bpy.data.objects.new(name, None)
        empty.empty_display_type = "IMAGE"
        empty.empty_display_size = size
        empty.location = loc
        empty.rotation_euler = rot
        empty.hide_render = True
        try:
            img = bpy.data.images.load(str(full_path), check_existing=True)
            empty.data = img
        except Exception:
            pass
        link_to_collection(empty, ref_col)


def create_clay_preview_material(name, hex_color):
    """Simple shaded viewport/EEVEE material for Stage 2 geometry previews."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = hex_to_rgba(hex_color)
        bsdf.inputs["Roughness"].default_value = 0.45
    return mat


if __name__ == "__main__":
    setup_scene(reset=True)
    print("[01_scene_setup] Scene initialized successfully.")
