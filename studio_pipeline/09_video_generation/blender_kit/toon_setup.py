"""
Reusable Blender Python (bpy) starter kit for My Work Studio
Style Lock: Crisp Toon-3D Explainer (Spare Earths reverse-engineered DNA)
Target Compatibility: Blender 3.6 LTS (EEVEE Legacy, safe on Intel HD 4600) AND 4.x.

Usage inside a shot script (<shot_id>.py):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "blender_kit"))
    import toon_setup as ts

    ts.reset_scene()
    ts.configure_render(profile="draft_lowspec", duration_sec=3.0, out_path="out.mp4")
    ts.setup_daylight_rig(preset="studio_bay")
    cam = ts.create_camera(mode="hero_34", location=(4.2, -5.5, 2.8), target=(0, 0, 0.9))
    mat_hero = ts.make_toon_material("HeroOrange", "#F26C21", grain_strength=0.15)
    cube = ts.add_box("Body", size=(1.6, 0.9, 0.8), location=(0, 0, 0.9), mat=mat_hero)
    ts.add_ink_outline(cube, thickness=0.014, color_hex="#15171C")
    ts.animate_snap_in(cube, start_frame=1, end_frame=14, from_offset=(0, 0, 1.5))
"""

import math
import bpy
from mathutils import Vector

# Verified HEX tokens from animation-production-system/references/colour-and-lighting-guide.md
PALETTE = {
    "ink": "#15171C",
    "caption_white": "#F8FAFC",
    "callout_yellow": "#F7D33E",
    "alert_red": "#D64F39",
    "success_green": "#6AB647",
    "energy_blue": "#52BBF3",
    "pressure_orange": "#D1620A",
    "studio_wall": "#C9E5E8",
    "studio_floor": "#EEDDBF",
    "workbench_wood": "#BC8F58",
    "workbench_mat": "#50A487",
    "meadow_grass": "#6AB647",
    "day_sky": "#ABDBF1",
    "nocturnal_wall": "#2A3E5E",
    "nocturnal_floor": "#3F5573",
    "lamp_amber": "#F8C832",
}

PROFILES = {
    "draft_lowspec": {"w": 540, "h": 960, "fps": 30, "samples": 8},
    "final_lowspec": {"w": 1080, "h": 1920, "fps": 30, "samples": 16},
    "final_gpu":     {"w": 1080, "h": 1920, "fps": 60, "samples": 24},
}


def hex_to_rgba(hex_str, alpha=1.0):
    """Convert #RRGGBB hex to linear RGBA tuple for Blender."""
    h = hex_str.lstrip("#")
    srgb = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return (lin[0], lin[1], lin[2], alpha)


def _darken_hex(hex_str, factor=0.72):
    h = hex_str.lstrip("#")
    rgb = [max(0, min(255, int(int(h[i:i + 2], 16) * factor))) for i in (0, 2, 4)]
    # Slight cool shadow shift avoids muddy grays
    rgb[2] = min(255, int(rgb[2] * 1.06))
    return "#{:02X}{:02X}{:02X}".format(*rgb)


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene


def configure_render(profile="draft_lowspec", duration_sec=3.0, out_path="render.mp4", transparent=False):
    scene = bpy.context.scene
    p = PROFILES.get(profile, PROFILES["draft_lowspec"])

    # Blender 3.6 uses BLENDER_EEVEE; Blender 4.2+ uses BLENDER_EEVEE_NEXT
    engine_enum = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys()
    if "BLENDER_EEVEE" in engine_enum:
        scene.render.engine = "BLENDER_EEVEE"
    elif "BLENDER_EEVEE_NEXT" in engine_enum:
        scene.render.engine = "BLENDER_EEVEE_NEXT"

    scene.render.resolution_x = p["w"]
    scene.render.resolution_y = p["h"]
    scene.render.resolution_percentage = 100
    scene.render.fps = p["fps"]
    scene.frame_start = 1
    scene.frame_end = max(2, int(round(duration_sec * p["fps"])))
    scene.render.film_transparent = transparent
    scene.render.use_motion_blur = False

    if hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = p["samples"]
    if hasattr(scene.eevee, "use_gtao"):
        scene.eevee.use_gtao = True
        scene.eevee.gtao_distance = 0.25

    # Standard preserves exact cel HEX saturation (avoid Filmic/AgX desaturation)
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0

    scene.render.filepath = str(out_path)
    if transparent:
        scene.render.image_settings.file_format = "PNG"
        scene.render.image_settings.color_mode = "RGBA"
    else:
        scene.render.image_settings.file_format = "FFMPEG"
        scene.render.ffmpeg.format = "MPEG4"
        scene.render.ffmpeg.codec = "H264"
        scene.render.ffmpeg.constant_rate_factor = "HIGH"
        scene.render.ffmpeg.ffmpeg_preset = "GOOD"
    return p


def make_ink_material(name="InkOutline", color_hex="#15171C"):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    mat.use_backface_culling = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    em = nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = hex_to_rgba(color_hex)
    em.inputs["Strength"].default_value = 1.0
    out = nodes.new("ShaderNodeOutputMaterial")
    links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


def make_toon_material(name, base_hex, shadow_hex=None, grain_strength=0.16, grain_scale=35.0):
    """2-step cel shader with subtle matte procedural noise grain."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    shadow_hex = shadow_hex or _darken_hex(base_hex, 0.72)

    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    diff = nodes.new("ShaderNodeBsdfDiffuse")
    diff.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    s2r = nodes.new("ShaderNodeShaderToRGB")
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = hex_to_rgba(shadow_hex)
    ramp.color_ramp.elements[1].position = 0.42
    ramp.color_ramp.elements[1].color = hex_to_rgba(base_hex)

    links.new(diff.outputs["BSDF"], s2r.inputs["Shader"])
    links.new(s2r.outputs["Color"], ramp.inputs["Fac"])

    out = nodes.new("ShaderNodeOutputMaterial")
    if grain_strength > 0:
        tex_coord = nodes.new("ShaderNodeTexCoord")
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = grain_scale
        noise.inputs["Detail"].default_value = 3.0
        mix = nodes.new("ShaderNodeMixRGB")
        mix.blend_type = "MULTIPLY"
        mix.inputs["Fac"].default_value = grain_strength
        links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
        links.new(ramp.outputs["Color"], mix.inputs["Color1"])
        links.new(noise.outputs["Fac"], mix.inputs["Color2"])
        links.new(mix.outputs["Color"], out.inputs["Surface"])
    else:
        links.new(ramp.outputs["Color"], out.inputs["Surface"])
    return mat


def make_acrylic_cutaway_material(name="AcrylicCutaway", tint_hex="#C9E5E8", alpha=0.30):
    """Translucent tinted cutaway panel keeping interior mechanisms readable."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    mat.blend_method = "BLEND" if hasattr(mat, "blend_method") else "HASHED"
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = hex_to_rgba(tint_hex)
        bsdf.inputs["Roughness"].default_value = 0.18
        if "Alpha" in bsdf.inputs:
            bsdf.inputs["Alpha"].default_value = alpha
    return mat


def add_ink_outline(obj, thickness=0.012, color_hex="#15171C"):
    """Fast inverted-hull Solidify outline (EEVEE Legacy + HD 4600 friendly)."""
    ink_mat = make_ink_material("InkOutline_" + color_hex.lstrip("#"), color_hex)
    if len(obj.data.materials) == 0:
        obj.data.materials.append(make_toon_material("DefaultMat", "#EEDDBF"))
    if ink_mat.name not in [m.name for m in obj.data.materials if m]:
        obj.data.materials.append(ink_mat)
    ink_idx = [m.name for m in obj.data.materials].index(ink_mat.name)

    mod = obj.modifiers.new(name="InkHull", type="SOLIDIFY")
    mod.thickness = -abs(thickness)
    mod.offset = -1.0
    mod.use_flip_normals = True
    mod.material_offset = ink_idx
    return mod


def setup_daylight_rig(preset="studio_bay"):
    """Bright readable directional key + cool sky world fill."""
    scene = bpy.context.scene
    world = bpy.data.worlds.new("ToonWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")

    sky_hex = PALETTE["day_sky"]
    key_energy = 3.2
    key_hex = "#FFF7E6"
    if preset == "nocturnal":
        sky_hex = "#3F5573"   # lifted readable slate, never crushed black
        key_energy = 2.4
        key_hex = "#F8C832"
    elif preset == "workbench":
        sky_hex = "#DBE9DF"
        key_energy = 3.0

    if bg:
        bg.inputs["Color"].default_value = hex_to_rgba(sky_hex)
        bg.inputs["Strength"].default_value = 0.85

    sun_data = bpy.data.lights.new("KeySun", type="SUN")
    sun_data.energy = key_energy
    sun_data.color = hex_to_rgba(key_hex)[:3]
    sun_data.angle = math.radians(2.2)
    sun = bpy.data.objects.new("KeySun", sun_data)
    bpy.context.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(48), math.radians(10), math.radians(38))
    return sun


def create_camera(mode="hero_34", location=(4.0, -5.2, 2.6), target=(0.0, 0.0, 0.9)):
    """Modes: hero_34 (42mm), side_cutaway (ORTHO), macro_ecu (65mm), top_down (55mm)."""
    cam_data = bpy.data.cameras.new("MainCam")
    if mode == "side_cutaway":
        cam_data.type = "ORTHO"
        cam_data.ortho_scale = 4.2
    elif mode == "macro_ecu":
        cam_data.lens = 65
    elif mode == "top_down":
        cam_data.lens = 55
    else:
        cam_data.lens = 42

    cam = bpy.data.objects.new("MainCam", cam_data)
    bpy.context.collection.objects.link(cam)
    cam.location = location
    direction = Vector(target) - Vector(location)
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam
    return cam


def add_box(name, size=(1, 1, 1), location=(0, 0, 0), mat=None):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if mat:
        obj.data.materials.append(mat)
    return obj


def animate_snap_in(obj, start_frame=1, end_frame=15, from_offset=(0, 0, 1.4)):
    """Snappy build-on pop matching Spare Earths modular assembly feel."""
    final_loc = obj.location.copy()
    final_scale = obj.scale.copy()

    obj.location = final_loc + Vector(from_offset)
    obj.scale = final_scale * 0.01
    obj.keyframe_insert("location", frame=start_frame)
    obj.keyframe_insert("scale", frame=start_frame)

    obj.location = final_loc
    obj.scale = final_scale
    obj.keyframe_insert("location", frame=end_frame)
    obj.keyframe_insert("scale", frame=end_frame)

    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                if kp.co[0] == start_frame:
                    kp.interpolation = "BACK"
                    kp.easing = "EASE_OUT"
