"""
08_camera_and_markers.py — Stage 6: Cinematic Camera Choreography & 13 Silent Voiceover Timeline Markers.
Preserves exact 960-frame (40s @ 24 FPS) silent pacing blueprint:
  - Shot 1 (F0–143):   Elevated 3/4 approach as gift box lid opens (0->95 deg by F110)
  - Shot 2 (F144–311): Smooth push toward octagonal bezel & second hand, 1s dramatic pause (F228–251),
                       clean push through sapphire crystal into openworked movement
  - Shot 3 (F312–815): Continuous cinematic glide through exploded watch:
                       Explode (F312–359) -> Rotor (F360–455) -> Mainspring (F456–539) ->
                       Gear Train (F540–623) -> Escapement (F624–671) ->
                       Balance Wheel 4-beats/sec macro (F672–750) -> Full Exploded Hero Pull-back (F751–815)
  - Shot 4 (F816–959): Smooth pull-back as watch snaps back into box, settling into ref_master_scene.png 3/4 orbit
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


def _set_bezier(obj, data_path=None):
    if not obj.animation_data or not obj.animation_data.action:
        return
    for fc in obj.animation_data.action.fcurves:
        if data_path is None or fc.data_path == data_path:
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"
                kp.handle_left_type = "AUTO_CLAMPED"
                kp.handle_right_type = "AUTO_CLAMPED"


def setup_timeline_markers():
    """Insert all 13 silent voiceover pacing markers into the Blender timeline."""
    scene = bpy.context.scene
    cfg = su.load_config()
    scene.timeline_markers.clear()
    for m in cfg["markers"]:
        scene.timeline_markers.new(name=m["name"], frame=int(m["frame"]))
    print(f"[08_camera_and_markers] Inserted {len(cfg['markers'])} silent voiceover Timeline Markers.")


def _get_world_pos_at_frame(obj_name, frame):
    scene = bpy.context.scene
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    obj = bpy.data.objects.get(obj_name)
    if obj is None:
        return Vector((0.0, 0.0, 1.38))
    return obj.matrix_world.translation.copy()


def setup_cinematic_camera():
    """Build Main_Camera + Cam_Target empty with smooth continuous Bezier tracking across all 960 frames."""
    scene = bpy.context.scene
    col = su.get_or_create_collection("Lighting_And_Cameras")

    # Remove old Main_Camera / Cam_Target if re-running
    for nm in ("Main_Camera", "Cam_Target"):
        old = bpy.data.objects.get(nm)
        if old:
            bpy.data.objects.remove(old, do_unlink=True)

    target = bpy.data.objects.new("Cam_Target", None)
    target.empty_display_type = "SPHERE"
    target.empty_display_size = 0.08
    su.link_to_collection(target, col)

    cam_data = bpy.data.cameras.new("Main_Camera")
    cam_data.lens = 38.0
    cam_data.clip_start = 0.01
    cam_data.clip_end = 100.0
    # Subtle depth of field focused on Cam_Target (keeps Christmas tree softly crisp & readable)
    cam_data.dof.use_dof = True
    cam_data.dof.focus_object = target
    cam_data.dof.aperture_fstop = 8.0

    cam = bpy.data.objects.new("Main_Camera", cam_data)
    su.link_to_collection(cam, col)
    scene.camera = cam

    trk = cam.constraints.new(type="TRACK_TO")
    trk.target = target
    trk.track_axis = "TRACK_NEGATIVE_Z"
    trk.up_axis = "UP_Y"

    # Sample exact exploded world positions of each featured mechanism at its cue frame!
    p_watch_box   = _get_world_pos_at_frame("Watch_Root", 110)
    p_rotor       = _get_world_pos_at_frame("Watch_Automatic_Rotor", 400)
    p_mainspring  = _get_world_pos_at_frame("Watch_Mainspring_Barrel", 495)
    p_gears       = _get_world_pos_at_frame("Watch_Gear_Center", 580)
    p_escapement  = _get_world_pos_at_frame("Watch_Escapement_Wheel", 648)
    p_balance     = _get_world_pos_at_frame("Watch_Balance_Wheel", 710)
    p_exploded_ct = _get_world_pos_at_frame("Watch_Root", 790)

    # Keyframe table: (frame, cam_loc, target_loc, focal_length_mm)
    # Continuous smooth gliding path — zero abrupt jumps, zero framing clips!
    keyframes = [
        # --- SHOT 1: THE CHRISTMAS GIFT (F0–F143) ---
        (0,   (1.55, -2.55, 1.72), (-0.08,  0.10, 0.35), 36.0),
        (70,  (1.22, -2.15, 1.52), (-0.05,  0.05, 0.42), 38.0),
        (110, (0.95, -1.80, 1.32), ( 0.00, -0.02, 0.44), 40.0),
        (143, (0.62, -1.42, 1.08), tuple(p_watch_box),   42.0),

        # --- SHOT 2: THE HOOK (F144–F311) ---
        # Push toward octagonal bezel & ticking second hand
        (228, (0.08, -0.58, 0.80), tuple(p_watch_box + Vector((0.0, 0.0, 0.02))), 54.0),
        # 1-second dramatic pause (F228–F251): gentle micro-creep
        (251, (0.05, -0.54, 0.78), tuple(p_watch_box + Vector((0.0, 0.0, 0.02))), 56.0),
        # Push cleanly into the internal mechanical world
        (311, (0.02, -0.36, 0.68), tuple(p_watch_box + Vector((0.0, 0.0, 0.01))), 58.0),

        # --- SHOT 3: THE MECHANICAL REVEAL (F312–F815) ---
        # Pull back smoothly to showcase the full diagonal-vertical exploded arc
        (359, (0.95, -2.25, 1.52), tuple(p_exploded_ct + Vector((0.0, 0.0, -0.04))), 42.0),

        # F360–F455: Swing around the +X side (outside open lid) for an unobstructed hero view of the Automatic Rotor
        (380, (1.06,  0.02, 0.96), tuple(p_rotor), 40.0),
        (415, (1.06,  0.56, 0.82), tuple(p_rotor), 40.0),
        (435, (1.00,  0.64, 0.80), tuple(p_rotor), 42.0),
        (455, (1.02, -0.18, 1.04), tuple(p_rotor), 42.0),

        # F456–F539: Glide cleanly below the lifted bezel from the +X/-Y side for a macro reveal of the coiled Mainspring Barrel
        (480, (0.46, -0.50, 1.28), tuple(p_mainspring), 60.0),
        (525, (0.36, -0.54, 1.26), tuple(p_mainspring), 62.0),

        # F540–F623: Weave across the interlocking Gear Train
        (560, (0.28, -0.76, 1.50), tuple(p_gears), 60.0),
        (615, (-0.12, -0.72, 1.46), tuple(p_gears), 60.0),

        # F624–F671: Tight macro on Club-Tooth Escapement & Pallet Fork
        (648, (0.22, -0.66, 1.28), tuple(p_escapement), 64.0),
        (671, (0.10, -0.64, 1.26), tuple(p_escapement), 64.0),

        # F672–F750: Hero macro push-in on 4-beats/sec oscillating Balance Wheel
        (698, (-0.28, -0.62, 1.28), tuple(p_balance), 66.0),
        (745, (-0.18, -0.58, 1.32), tuple(p_balance), 66.0),

        # F751–F815: Heroic pull-back showing entire hovering exploded watch in harmony
        (815, (0.95, -2.25, 1.52), tuple(p_exploded_ct + Vector((0.0, 0.0, -0.04))), 42.0),

        # --- SHOT 4: THE REASSEMBLY & OUTRO ORBIT (F816–F959) ---
        (860, (1.10, -2.05, 1.45), tuple(p_watch_box + Vector((0.0, 0.0, 0.12))), 38.0),
        (888, (1.22, -2.08, 1.50), (-0.10, 0.22, 0.50), 36.0),
        (959, (1.05, -2.02, 1.46), (-0.12, 0.25, 0.52), 36.0),
    ]

    for frame, cloc, tloc, flen in keyframes:
        cam.location = cloc
        target.location = tloc
        cam_data.lens = flen
        cam.keyframe_insert("location", frame=frame)
        target.keyframe_insert("location", frame=frame)
        cam_data.keyframe_insert("lens", frame=frame)

    _set_bezier(cam, "location")
    _set_bezier(target, "location")
    if cam_data.animation_data and cam_data.animation_data.action:
        for fc in cam_data.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"

    scene.frame_set(0)
    print(f"[08_camera_and_markers] Choreographed Main_Camera & Cam_Target across {len(keyframes)} Bezier keyframes.")
    return cam, target


if __name__ == "__main__":
    setup_timeline_markers()
    setup_cinematic_camera()
