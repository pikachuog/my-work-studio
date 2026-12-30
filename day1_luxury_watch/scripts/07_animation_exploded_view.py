"""
07_animation_exploded_view.py — Stage 5: Registry-Driven Exploded View & Exact Zero-Deviation Reassembly.
Uses assets/watch_transform_registry.json as the single source of truth:
  - Frames 0–311:   Exact assembled transforms resting on the navy velvet cushion
  - Frames 312–359: Smooth Bezier lift & axial explosion into the approved 9:16 diagonal-vertical arc
                    hovering cleanly above the open gift box lid against the glowing Christmas tree
  - Frames 359–815: Exploded state held cleanly for Shot 3 mechanical close-ups (with subtle gentle hover)
  - Frames 816–887: Smooth Bezier reassembly returning every single component to its EXACT stored
                    registry (location, rotation_euler, scale) with zero deviation
  - Frames 888–959: Exact assembled pose settled on the cushion for the Shot 4 outro orbit
"""

import json
import math
import pathlib
import sys
import bpy

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

# Widened exploded layer Z offsets for clean unobstructed oblique macro gaps
LAYER_Z_OFFSETS = {
    "crystal":     0.50,
    "hands":       0.39,
    "bezel":       0.28,
    "bridges":     0.17,
    "gear_train":  0.06,
    "mainspring": -0.05,
    "escapement": -0.16,
    "balance":    -0.16,
    "case":       -0.28,
    "bracelet":   -0.28,
    "caseback":   -0.42,
    "rotor":      -0.68,
}

# Elevated exploded hover transform (clears open box lid at Z=1.30m cleanly for rear rotor shots!)
EXPLODED_ROOT_LOC = (0.0, -0.32, 1.65)
EXPLODED_ROOT_ROT = (math.radians(46.0), math.radians(-16.0), math.radians(-18.0))


def _set_bezier(obj, data_path):
    if not obj.animation_data or not obj.animation_data.action:
        return
    for fc in obj.animation_data.action.fcurves:
        if fc.data_path == data_path:
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"


def apply_exploded_view_animation():
    reg_path = PROJECT_ROOT / "assets" / "watch_transform_registry.json"
    assert reg_path.exists(), f"Missing transform registry: {reg_path}"
    with open(reg_path, "r", encoding="utf-8") as f:
        reg = json.load(f)

    # 1. Animate Watch_Root (assembled -> hovering exploded -> exact assembled)
    watch_root = bpy.data.objects["Watch_Root"]
    orig_loc = tuple(reg["watch_root"]["location"])
    orig_rot = tuple(reg["watch_root"]["rotation_euler"])
    orig_scl = tuple(reg["watch_root"]["scale"])

    # Closed-lid cradle (F0 -> F20): clears inner lid liner cleanly with zero clipping
    closed_loc = (orig_loc[0], orig_loc[1], 0.42)
    closed_rot = (math.radians(12.0), 0.0, 0.0)
    for f in (0, 20):
        watch_root.location = closed_loc
        watch_root.rotation_euler = closed_rot
        watch_root.scale = orig_scl
        watch_root.keyframe_insert("location", frame=f)
        watch_root.keyframe_insert("rotation_euler", frame=f)
        watch_root.keyframe_insert("scale", frame=f)

    # Proud open-box hold (F95 -> F312): exact registry pose matching ref_master_scene.png
    for f in (95, 312):
        watch_root.location = orig_loc
        watch_root.rotation_euler = orig_rot
        watch_root.scale = orig_scl
        watch_root.keyframe_insert("location", frame=f)
        watch_root.keyframe_insert("rotation_euler", frame=f)
        watch_root.keyframe_insert("scale", frame=f)

    # Exploded hover (F359 -> F815) with subtle graceful floating drift at midpoint F585
    watch_root.location = EXPLODED_ROOT_LOC
    watch_root.rotation_euler = EXPLODED_ROOT_ROT
    watch_root.keyframe_insert("location", frame=359)
    watch_root.keyframe_insert("rotation_euler", frame=359)

    watch_root.location = (EXPLODED_ROOT_LOC[0], EXPLODED_ROOT_LOC[1], EXPLODED_ROOT_LOC[2] + 0.025)
    watch_root.rotation_euler = EXPLODED_ROOT_ROT
    watch_root.keyframe_insert("location", frame=585)
    watch_root.keyframe_insert("rotation_euler", frame=585)

    watch_root.location = EXPLODED_ROOT_LOC
    watch_root.rotation_euler = EXPLODED_ROOT_ROT
    watch_root.keyframe_insert("location", frame=815)
    watch_root.keyframe_insert("rotation_euler", frame=815)

    # Exact Reassembly (F887 -> F959)
    for f in (887, 959):
        watch_root.location = orig_loc
        watch_root.rotation_euler = orig_rot
        watch_root.scale = orig_scl
        watch_root.keyframe_insert("location", frame=f)
        watch_root.keyframe_insert("rotation_euler", frame=f)
        watch_root.keyframe_insert("scale", frame=f)

    _set_bezier(watch_root, "location")
    _set_bezier(watch_root, "rotation_euler")

    # 2. Animate every individual watch component's local LOCATION using exact registry
    # (Leave rotation_euler & scale untouched so Stage 4 mechanical rotations keep spinning cleanly!)
    for pname, pinfo in reg["parts"].items():
        obj = bpy.data.objects.get(pname)
        if not obj:
            continue
        oloc = tuple(pinfo["location"])
        dz = LAYER_Z_OFFSETS.get(pinfo["layer"], 0.0)
        if pname == "Watch_Hand_Second":
            dz += 0.024
        elif pname == "Watch_Hand_Minute":
            dz += 0.012
        eloc = (oloc[0], oloc[1], oloc[2] + dz)

        # Stagger layer arrival slightly by 0-6 frames for sleek cinematic cascade
        stagger = 0
        if pinfo["layer"] == "crystal":
            stagger = 0
        elif pinfo["layer"] in ("hands", "bezel"):
            stagger = 3
        elif pinfo["layer"] in ("bridges", "gear_train"):
            stagger = 6
        elif pinfo["layer"] in ("mainspring", "escapement", "balance"):
            stagger = 9
        else:
            stagger = 4

        # Assembled (F0 .. F312+stagger)
        obj.location = oloc
        obj.keyframe_insert("location", frame=0)
        obj.keyframe_insert("location", frame=312 + stagger)

        # Exploded (F359 .. F815)
        obj.location = eloc
        obj.keyframe_insert("location", frame=359)
        obj.keyframe_insert("location", frame=815)

        # Exact Reassembly (F887-stagger .. F959)
        obj.location = oloc
        obj.keyframe_insert("location", frame=887 - stagger)
        obj.keyframe_insert("location", frame=959)

        _set_bezier(obj, "location")

    print(f"[07_animation_exploded_view] Keyframed {len(reg['parts'])} watch parts for exploded view & exact reassembly.")


if __name__ == "__main__":
    apply_exploded_view_animation()
