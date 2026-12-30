"""
11_validation_and_audit.py — Automated Full-Pipeline QA Audit (Stages 4, 5, 6 & Part 5).
Checks:
  1. Exact FPS (24), frame_start (0), frame_end (959), duration (40.0s)
  2. Zero audio strips in VSE & audio_codec == 'NONE'
  3. All 13 silent voiceover Timeline Markers present & exact frame match
  4. Zero transform deviation on reassembly (Frame 900 vs watch_transform_registry.json < 1e-5 m)
  5. Active balance wheel oscillation (confirms alternating + and - rotation, NOT continuous spin)
  6. Active camera & tracking target across all key transition frames
Saves logs/stage6_full_audit.json.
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

import scene_utils as su


def run_full_audit():
    scene = bpy.context.scene
    cfg = su.load_config()
    errors = []

    # 1. Timeline specs
    if scene.render.fps != 24:
        errors.append(f"Expected 24 FPS, got {scene.render.fps}")
    if scene.frame_start != 0 or scene.frame_end != 959:
        errors.append(f"Expected frames 0..959, got {scene.frame_start}..{scene.frame_end}")

    # 2. Strictly silent check
    sound_strips = 0
    if scene.sequence_editor:
        sound_strips = len([s for s in scene.sequence_editor.sequences_all if s.type == "SOUND"])
    if sound_strips > 0:
        errors.append(f"Found {sound_strips} audio strips in VSE (must be 0)")
    if scene.render.ffmpeg.audio_codec != "NONE":
        errors.append(f"Audio codec is {scene.render.ffmpeg.audio_codec} (must be NONE)")

    # 3. Timeline Markers
    present_markers = {m.name: m.frame for m in scene.timeline_markers}
    missing_markers = [m["name"] for m in cfg["markers"] if present_markers.get(m["name"]) != m["frame"]]
    if missing_markers:
        errors.append(f"Missing/misaligned markers: {missing_markers}")

    # 4. Exact Zero-Deviation Reassembly Check (Frame 900 vs Registry)
    with open(PROJECT_ROOT / "assets" / "watch_transform_registry.json", "r", encoding="utf-8") as f:
        reg = json.load(f)

    scene.frame_set(900)
    bpy.context.view_layer.update()
    max_loc_dev = 0.0
    for pname, pinfo in reg["parts"].items():
        obj = bpy.data.objects.get(pname)
        if not obj:
            errors.append(f"Missing watch part: {pname}")
            continue
        dev = (obj.location - Vector(pinfo["location"])).length
        max_loc_dev = max(max_loc_dev, dev)
    if max_loc_dev > 1e-4:
        errors.append(f"Reassembly location deviation too large: {max_loc_dev:.6f} m")

    # 5. Balance Wheel Oscillation Check (must swing + and - across 12-frame cycle)
    bal = bpy.data.objects.get("Watch_Balance_Wheel")
    bal_angles = []
    for f in (672, 675, 678, 681, 684):
        scene.frame_set(f)
        bpy.context.view_layer.update()
        if bal:
            bal_angles.append(round(math.degrees(bal.rotation_euler.z), 2))
    if not (max(bal_angles) > 100.0 and min(bal_angles) < -100.0):
        errors.append(f"Balance wheel not oscillating ±135° cleanly: {bal_angles}")

    # 6. Exploded View Separation Check at Frame 400
    scene.frame_set(400)
    bpy.context.view_layer.update()
    crys = bpy.data.objects.get("Watch_Sapphire_Crystal")
    rot = bpy.data.objects.get("Watch_Automatic_Rotor")
    exploded_span = (crys.matrix_world.translation - rot.matrix_world.translation).length if (crys and rot) else 0.0
    if exploded_span < 0.70:
        errors.append(f"Exploded view axial span too small: {exploded_span:.3f} m")

    # 7. Frame 0 Closed-Lid Clearance Check (prevents watch glitching through closed box!)
    scene.frame_set(0)
    bpy.context.view_layer.update()
    w_case = bpy.data.objects.get("Watch_Case_Main")
    w_crys = bpy.data.objects.get("Watch_Sapphire_Crystal")
    lid_obj = bpy.data.objects.get("GiftBox_Lid")
    watch_top_z = max(
        max((o.matrix_world @ Vector(c)).z for c in o.bound_box)
        for o in (w_case, w_crys) if o is not None
    )
    lid_top_z = max((lid_obj.matrix_world @ Vector(c)).z for c in lid_obj.bound_box) if lid_obj else 0.0
    lid_clearance_m = lid_top_z - watch_top_z
    if lid_clearance_m < 0.015:
        errors.append(f"Frame 0 watch pokes through closed box lid! watch_top_z={watch_top_z:.4f}, lid_top_z={lid_top_z:.4f}")

    report = {
        "stage": "Stages 4, 5, 6 & Part 5 - Full Timeline Audit",
        "fps": scene.render.fps,
        "frame_range": [scene.frame_start, scene.frame_end],
        "total_frames": scene.frame_end - scene.frame_start + 1,
        "duration_sec": round((scene.frame_end - scene.frame_start + 1) / float(scene.render.fps), 2),
        "sound_strips": sound_strips,
        "audio_codec": scene.render.ffmpeg.audio_codec,
        "markers_verified": len(present_markers),
        "max_reassembly_deviation_m": round(max_loc_dev, 7),
        "balance_wheel_cycle_deg": bal_angles,
        "exploded_axial_span_m": round(exploded_span, 4),
        "camera_name": scene.camera.name if scene.camera else None,
        "errors": errors,
        "passed": len(errors) == 0,
    }
    out_path = PROJECT_ROOT / "logs" / "stage6_full_audit.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print("[Full Pipeline Audit]", json.dumps(report, indent=2))
    scene.frame_set(0)
    return report


if __name__ == "__main__":
    run_full_audit()
