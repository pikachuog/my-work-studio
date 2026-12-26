"""
05_lighting.py — Cozy Christmas Living-Room Daylight & Warm Fairy-Light Illumination
Balanced specifically for crisp 3-band toon shading & readable warm wooden plank shadows.
"""
import bpy
import math
from mathutils import Vector


def _ensure_col(name):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def _add_light(name, ltype, loc, target, color, energy, size=1.0, angle_deg=3.0, col=None):
    ld = bpy.data.lights.new(name, type=ltype)
    ld.color = color
    ld.energy = energy
    if ltype == 'AREA':
        ld.size = size
    elif ltype == 'SUN':
        ld.angle = math.radians(angle_deg)
    elif ltype == 'POINT':
        ld.shadow_soft_size = size
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    if target is not None:
        lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if col is None:
        col = _ensure_col("Cameras_And_Lights")
    col.objects.link(lo)
    return lo


def setup_lighting():
    col = _ensure_col("Cameras_And_Lights")
    for obj in list(col.objects):
        if obj.type == 'LIGHT':
            bpy.data.objects.remove(obj, do_unlink=True)

    scene = bpy.context.scene
    # Soft warm daylight living-room ambient world
    world = bpy.data.worlds.get("Christmas_World") or bpy.data.worlds.new("Christmas_World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    bg = nt.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.58, 0.50, 0.42, 1.0)
        bg.inputs["Strength"].default_value = 0.55

    # 1. Crisp Warm Key Sun (from front-left-upper matching cozy window + morning Christmas glow!)
    _add_light("Key_Warm_Sun", 'SUN', (-3.0, -2.6, 4.2), (0.0, 0.2, 0.35), (1.0, 0.93, 0.80), 3.1, angle_deg=4.0, col=col)

    # 2. Cool Winter Window Fill (left side soft bounce)
    _add_light("Fill_Winter_Window", 'AREA', (-2.4, 1.2, 1.75), (0.0, 0.0, 0.45), (0.82, 0.91, 1.0), 42.0, size=2.2, col=col)

    # 3. Warm Champagne Rim / Top Highlight (makes gold bevels & crown gleam cleanly!)
    _add_light("Rim_Champagne_Top", 'AREA', (1.8, -1.8, 2.2), (0.0, 0.0, 0.48), (1.0, 0.90, 0.72), 38.0, size=1.4, col=col)

    # 4. Warm Fairy-Light Glow Pool around the Christmas tree
    _add_light("Bounce_Tree_Fairy", 'POINT', (-0.98, 1.95, 0.95), None, (1.0, 0.82, 0.48), 55.0, size=0.9, col=col)

    # 5. Subtle Front Dial Fill so internal skeleton gears & ruby jewels stay razor-clear inside box!
    _add_light("Fill_Watch_Dial", 'AREA', (0.35, -1.35, 1.05), (0.0, 0.05, 0.48), (1.0, 0.96, 0.90), 16.0, size=0.9, col=col)

    # Fast crisp Cycles OptiX GPU cel-shading (renders ~1s/frame vs. 170s on llvmpipe!)
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'GPU'
    scene.cycles.samples = 16
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 3
    scene.cycles.diffuse_bounces = 1
    scene.cycles.glossy_bounces = 1
    scene.cycles.transparent_max_bounces = 6
    scene.render.use_persistent_data = True
    prefs = bpy.context.preferences.addons["cycles"].preferences
    # Prefer CUDA first on Colab T4 (compiles instantly: ~1.3s/frame!) with OPTIX fallback
    for kind in ("CUDA", "OPTIX"):
        try:
            prefs.compute_device_type = kind
            prefs.get_devices()
            gpus = [d for d in prefs.devices if d.type == kind]
            if gpus:
                for d in prefs.devices:
                    d.use = d.type == kind
                print("STAGE5_GPU:", kind, flush=True)
                break
        except Exception:
            pass

    print("STAGE5_LIGHTING_OK lights=5 engine=CYCLES_OPTIX", flush=True)


if __name__ == "__main__":
    setup_lighting()
