"""
05_lighting.py — Cozy Christmas Living-Room Daylight + Warm Golden Key + Fairy-Light Glow.
Matches ref_master_scene.png lighting balance and adds soft compositor bloom for fairy lights.
"""

import math
import pathlib
import sys
import bpy
from mathutils import Vector

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import scene_utils as su


def _point_at(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def setup_christmas_lighting():
    scene = bpy.context.scene
    col = su.get_or_create_collection("Lighting_And_Cameras")

    # Remove any temporary preview lights
    for obj in list(col.objects):
        if obj.type == "LIGHT":
            bpy.data.objects.remove(obj, do_unlink=True)

    # 1. Warm-neutral cozy living-room World Fill (lifts shadows so nothing turns muddy black)
    world = bpy.data.worlds.get("Christmas_World") or bpy.data.worlds.new("Christmas_World")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = su.hex_to_rgba("#E8D9C0")
        bg.inputs["Strength"].default_value = 0.55

    # 2. Primary Warm Golden Key Sun (upper-left-front, crisp cel shadows across wood & box)
    sun_data = bpy.data.lights.new("Light_Key_WarmSun", type="SUN")
    sun_data.energy = 2.8
    sun_data.color = su.hex_to_rgba("#FFF0D4")[:3]
    sun_data.angle = math.radians(2.8)
    sun = bpy.data.objects.new("Light_Key_WarmSun", sun_data)
    sun.location = (-2.0, -2.5, 3.2)
    _point_at(sun, (0.0, 0.0, 0.35))
    su.link_to_collection(sun, col)

    # 3. Cool-Soft Winter Window Fill Area Light (left side, matching the snowy window in ref_master_scene.png)
    win_data = bpy.data.lights.new("Light_Winter_Window", type="AREA")
    win_data.shape = "RECTANGLE"
    win_data.size = 2.2
    win_data.size_y = 2.4
    win_data.energy = 85.0
    win_data.color = su.hex_to_rgba("#D6E9FA")[:3]
    win = bpy.data.objects.new("Light_Winter_Window", win_data)
    win.location = (-3.4, 1.4, 2.0)
    _point_at(win, (0.0, 0.2, 0.35))
    su.link_to_collection(win, col)

    # 4. Warm Christmas Tree Fairy-Light Bounce (back-left warm golden rim)
    tree_data = bpy.data.lights.new("Light_Tree_FairyBounce", type="POINT")
    tree_data.energy = 110.0
    tree_data.color = su.hex_to_rgba("#FFD285")[:3]
    tree_data.shadow_soft_size = 0.65
    tree_l = bpy.data.objects.new("Light_Tree_FairyBounce", tree_data)
    tree_l.location = (-0.75, 2.55, 1.35)
    su.link_to_collection(tree_l, col)

    # 5. Subtle Front-Right Watch Hero Fill (keeps openworked gears & rubies sparkling cleanly in macro shots)
    hero_data = bpy.data.lights.new("Light_Watch_HeroFill", type="AREA")
    hero_data.shape = "DISK"
    hero_data.size = 1.2
    hero_data.energy = 26.0
    hero_data.color = su.hex_to_rgba("#FFF6E6")[:3]
    hero = bpy.data.objects.new("Light_Watch_HeroFill", hero_data)
    hero.location = (1.35, -1.65, 1.45)
    _point_at(hero, (0.0, -0.02, 0.45))
    su.link_to_collection(hero, col)

    # 6. Compositor subtle warm bloom (FOG_GLOW) so the 72 fairy lights glow like ref_master_scene.png
    scene.use_nodes = True
    tree = scene.node_tree
    tree.nodes.clear()
    rl = tree.nodes.new("CompositorNodeRLayers")
    glare = tree.nodes.new("CompositorNodeGlare")
    glare.glare_type = "FOG_GLOW"
    glare.quality = "MEDIUM"
    glare.threshold = 1.8
    glare.size = 7
    glare.mix = -0.35  # subtle dreamy fairy-light halo without washing out cel colors
    comp = tree.nodes.new("CompositorNodeComposite")
    tree.links.new(rl.outputs["Image"], glare.inputs["Image"])
    tree.links.new(glare.outputs["Image"], comp.inputs["Image"])

    # EEVEE Next clean settings
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0
    if hasattr(scene.eevee, "use_gtao"):
        scene.eevee.use_gtao = True

    print("[05_lighting] Cozy Christmas living-room lighting & fairy-light bloom configured.")


if __name__ == "__main__":
    setup_christmas_lighting()
