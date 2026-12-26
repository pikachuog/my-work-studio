"""
Stage 2 Builder & Rapid Low-Quality Orthographic Preview Generator
Runs 01_scene_setup, 02_assets_watch, 03_assets_environment, saves day1_watch_v02_assets.blend,
applies flat Workbench/viewport colors matching config palette for clear readability,
and renders 6 fast 540x540 inspection PNGs to /content/watch/previews/.
"""
import bpy
import importlib.util
import json
import math
import os
import sys
from mathutils import Vector

PROJECT_DIR = os.environ.get("WATCH_PROJECT_DIR", "/content/watch")
SCRIPTS_DIR = os.path.join(PROJECT_DIR, "scripts")
PREVIEWS_DIR = os.path.join(PROJECT_DIR, "previews")
os.makedirs(PREVIEWS_DIR, exist_ok=True)


def _load_mod(name, filename):
    spec = importlib.util.spec_from_file_location(name, os.path.join(SCRIPTS_DIR, filename))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _hex_rgba(hx):
    hx = hx.lstrip("#")
    return (int(hx[0:2], 16) / 255.0, int(hx[2:4], 16) / 255.0, int(hx[4:6], 16) / 255.0, 1.0)


def _srgb_to_lin(rgba):
    def c(v):
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (c(rgba[0]), c(rgba[1]), c(rgba[2]), rgba[3])


def assign_stage2_preview_colors(palette):
    mats = {}
    for k, hx in palette.items():
        if k.endswith("_shadow") or k == "ink_outline":
            continue
        m = bpy.data.materials.new(f"S2_{k}")
        rgba = _srgb_to_lin(_hex_rgba(hx))
        m.diffuse_color = rgba
        m.use_nodes = True
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Base Color"].default_value = rgba
            bsdf.inputs["Roughness"].default_value = 0.45
            if k == "sapphire_crystal":
                bsdf.inputs["Alpha"].default_value = 0.25
        mats[k] = m

    # Special crystal & bright gold keys
    m_crys = bpy.data.materials.new("S2_sapphire_crystal")
    m_crys.diffuse_color = (0.78, 0.88, 0.96, 0.25)
    m_crys.use_nodes = True
    b = m_crys.node_tree.nodes.get("Principled BSDF")
    if b:
        b.inputs["Base Color"].default_value = (0.78, 0.88, 0.96, 1.0)
        b.inputs["Alpha"].default_value = 0.22
    mats["sapphire_crystal"] = m_crys

    m_gb = bpy.data.materials.new("S2_champagne_gold_bright")
    m_gb.diffuse_color = _srgb_to_lin(_hex_rgba("#F0D3A0"))
    mats["champagne_gold_bright"] = m_gb

    assigned = 0
    for obj in bpy.data.objects:
        if obj.type != "MESH":
            continue
        mk = obj.get("mat_key")
        if mk and mk in mats:
            obj.data.materials.clear()
            obj.data.materials.append(mats[mk])
            obj.color = mats[mk].diffuse_color
            assigned += 1
    return assigned


def make_ortho_cam(loc, target, ortho_scale=0.65, lens=None):
    cd = bpy.data.cameras.new("S2_Cam")
    if lens is None:
        cd.type = 'ORTHO'
        cd.ortho_scale = ortho_scale
    else:
        cd.type = 'PERSP'
        cd.lens = lens
    cam = bpy.data.objects.new("S2_Cam", cd)
    bpy.context.scene.collection.objects.link(cam)
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = cam
    return cam, cd


def set_vis(col_names, show=True):
    for cn in col_names:
        c = bpy.data.collections.get(cn)
        if c:
            c.hide_render = not show
            c.hide_viewport = not show


def main():
    s01 = _load_mod("s01", "01_scene_setup.py")
    s02 = _load_mod("s02", "02_assets_watch.py")
    s03 = _load_mod("s03", "03_assets_environment.py")

    cfg = s01.load_config()
    scene = s01.setup_scene(cfg)
    watch_root, reg = s02.build_watch()
    reg_path = s02.save_registry(reg, PROJECT_DIR)
    box_root, lid_pivot = s03.build_gift_box()
    env_root = s03.build_environment()
    s03.place_watch_on_cushion(watch_root, box_root)

    n_mat = assign_stage2_preview_colors(cfg["palette"])

    # Audit counts
    counts = {c.name: len(c.objects) for c in bpy.data.collections}
    print("STAGE2_COUNTS:", json.dumps(counts), flush=True)
    print(f"STAGE2_WATCH_PARTS: {len(reg)} | REGISTRY: {reg_path} | MAT_ASSIGNED: {n_mat}", flush=True)

    # Save v02 checkpoint
    ckpt = os.path.join(PROJECT_DIR, "checkpoints", "day1_watch_v02_assets.blend")
    bpy.ops.wm.save_as_mainfile(filepath=ckpt)
    print("SAVED:", ckpt, flush=True)

    # Fast Workbench preview setup (crisp studio cavity + outlines!)
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.display.shading.light = 'STUDIO'
    scene.display.shading.color_type = 'OBJECT'
    scene.display.shading.show_object_outline = True
    scene.display.shading.object_outline_color = (0.10, 0.11, 0.13)
    scene.display.shading.show_cavity = True
    scene.display.shading.cavity_type = 'BOTH'
    scene.display.shading.cavity_ridge_factor = 0.8
    scene.display.shading.cavity_valley_factor = 0.8
    scene.render.resolution_x, scene.render.resolution_y = 540, 540
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    if scene.world:
        scene.world.color = (0.93, 0.93, 0.92)
    else:
        w = bpy.data.worlds.new("S2_World")
        w.color = (0.93, 0.93, 0.92)
        scene.world = w

    # Temporarily place watch upright at origin for clean orthographic turnarounds
    saved_p, saved_l, saved_r = watch_root.parent, watch_root.location.copy(), watch_root.rotation_euler.copy()
    watch_root.parent = None
    watch_root.location = (0, 0, 0)
    watch_root.rotation_euler = (0, 0, 0)
    set_vis(["Gift_Box", "Christmas_Environment"], False)
    set_vis(["Watch_Case", "Watch_Movement", "Watch_Bracelet"], True)

    def snap(fname, loc, tgt, scale=0.62, lens=None, rx=540, ry=540):
        scene.render.resolution_x, scene.render.resolution_y = rx, ry
        cam, cd = make_ortho_cam(loc, tgt, ortho_scale=scale, lens=lens)
        fp = os.path.join(PREVIEWS_DIR, fname)
        scene.render.filepath = fp
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(cam, do_unlink=True)
        bpy.data.cameras.remove(cd, do_unlink=True)
        print("PREVIEW_OK:", fp, os.path.getsize(fp), flush=True)

    # 1. Watch Front (dial + bezel + bracelet)
    snap("s2_01_watch_front.png", (0, -0.02, 1.4), (0, -0.02, 0), scale=0.72)
    # 2. Watch Side (tonneau profile + crown + curved bracelet)
    snap("s2_02_watch_side.png", (1.4, -0.04, -0.18), (0, -0.04, -0.18), scale=0.78)
    # 3. Watch Back (exhibition sapphire + gold rotor!)
    snap("s2_03_watch_back.png", (0, 0.0, -1.4), (0, 0.0, 0.0), scale=0.66)
    # 4. Movement Top (hide crystal & bezel to inspect gears, barrel, escapement, balance wheel!)
    bpy.data.objects["Watch_Sapphire_Crystal_Front"].hide_render = True
    bpy.data.objects["Watch_Bezel_Octagon"].hide_render = True
    for o in bpy.data.collections["Watch_Case"].objects:
        if o.name.startswith("Bezel_Screw"):
            o.hide_render = True
    snap("s2_04_movement_top.png", (0, 0, 1.2), (0, 0, 0), scale=0.38)
    bpy.data.objects["Watch_Sapphire_Crystal_Front"].hide_render = False
    bpy.data.objects["Watch_Bezel_Octagon"].hide_render = False
    for o in bpy.data.collections["Watch_Case"].objects:
        if o.name.startswith("Bezel_Screw"):
            o.hide_render = False

    # Restore watch inside gift box for Box & Environment layout previews
    watch_root.parent = saved_p
    watch_root.location = saved_l
    watch_root.rotation_euler = saved_r
    set_vis(["Gift_Box"], True)

    # 5. Gift Box Open 3/4 (watch resting on cushion!)
    lid_pivot.rotation_euler = (math.radians(-95), 0.0, 0.0)
    snap("s2_05_gift_box_open.png", (-0.95, -1.85, 1.25), (0.0, 0.08, 0.42), lens=45)

    # 6. Full Environment Master Layout (9:16 vertical!)
    set_vis(["Christmas_Environment"], True)
    scene.world.color = (0.72, 0.65, 0.56)
    snap("s2_06_env_master_layout.png", (0.78, -2.85, 1.72), (-0.28, 0.72, 0.52), lens=34, rx=540, ry=960)
    print("STAGE_02_PREVIEWS_COMPLETE", flush=True)


if __name__ == "__main__":
    main()
