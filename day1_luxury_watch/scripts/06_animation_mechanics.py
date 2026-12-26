"""
06_animation_mechanics.py — Stage 4: Complete Mechanical Animation System (Frames 0–959 @ 24 FPS).
Animates every moving watch component around its exact local pivot:
  - GiftBox_Lid_Pivot: Smooth Bezier opening 0° -> -95° (Frames 18–110)
  - Watch_Automatic_Rotor: Weighted pendulum swings & full winding spins (featured F360–F455)
  - Watch_Mainspring_Barrel & Watch_Mainspring_Coil: Controlled winding/unwinding energy release (featured F456–F539)
  - Interlocking Gear Train (6 gears): Mathematically coordinated tooth-ratio rotations
  - Watch_Escapement_Wheel & Watch_Escapement_Pallet: Crisp 4-ticks/sec stepped advance + rocking pallet fork
  - Watch_Balance_Wheel & Watch_Balance_Hairspring: Exact 4-beats/sec sinusoidal oscillation (±135°, 2 Hz full cycle)
  - Watch_Hand_Second / Minute / Hour: Mechanical 4 Hz sweeping-tick second hand & proportional minute/hour hands
"""

import math
import bpy


def _set_interp(obj, data_path, interp="BEZIER"):
    if not obj.animation_data or not obj.animation_data.action:
        return
    for fc in obj.animation_data.action.fcurves:
        if fc.data_path == data_path:
            for kp in fc.keyframe_points:
                kp.interpolation = interp


def animate_gift_box_lid():
    """Shot 1 (Frames 0–143): Lid starts closed (0°), opens smoothly to -95° by Frame 110.
    Velvet cushion cradles lower/flatter while lid is closed (F0–F20), then smoothly lifts
    with Watch_Root into the proud ref_master_scene.png presentation pose by F95.
    """
    from mathutils import Euler, Vector

    lid = bpy.data.objects.get("GiftBox_Lid_Pivot")
    if lid:
        lid.rotation_euler = (0.0, 0.0, 0.0)
        lid.keyframe_insert("rotation_euler", frame=0)
        lid.keyframe_insert("rotation_euler", frame=18)

        lid.rotation_euler = (math.radians(-95.0), 0.0, 0.0)
        lid.keyframe_insert("rotation_euler", frame=110)
        lid.keyframe_insert("rotation_euler", frame=959)
        _set_interp(lid, "rotation_euler", "BEZIER")

    cush = bpy.data.objects.get("GiftBox_Velvet_Cushion")
    if cush:
        open_watch_loc = Vector((0.0, -0.03, 0.45))
        open_rot = Euler((math.radians(34.0), 0.0, 0.0), "XYZ")
        closed_watch_loc = Vector((0.0, -0.03, 0.42))
        closed_rot = Euler((math.radians(12.0), 0.0, 0.0), "XYZ")
        local_offset = Vector((0.0, 0.0, -0.175))

        closed_cush_loc = closed_watch_loc + closed_rot.to_matrix() @ local_offset
        open_cush_loc = open_watch_loc + open_rot.to_matrix() @ local_offset

        for f in (0, 20):
            cush.location = closed_cush_loc
            cush.rotation_euler = closed_rot
            cush.keyframe_insert("location", frame=f)
            cush.keyframe_insert("rotation_euler", frame=f)
        for f in (95, 959):
            cush.location = open_cush_loc
            cush.rotation_euler = open_rot
            cush.keyframe_insert("location", frame=f)
            cush.keyframe_insert("rotation_euler", frame=f)
        _set_interp(cush, "location", "BEZIER")
        _set_interp(cush, "rotation_euler", "BEZIER")


def animate_automatic_rotor():
    """Weighted automatic rotor swings briskly during F360–F455 and glides gently elsewhere."""
    rotor = bpy.data.objects.get("Watch_Automatic_Rotor")
    if not rotor:
        return
    # Keyframe weighted pendulum swings & 360-deg winding momentum
    rotor_keys = [
        (0,   0.0),
        (312, 18.0),
        (355, -25.0),
        (378, 155.0),
        (402, -145.0),
        (430, 290.0),
        (456, 540.0),
        (540, 620.0),
        (816, 720.0),
        (959, 720.0),
    ]
    for f, deg in rotor_keys:
        rotor.rotation_euler.z = math.radians(deg)
        rotor.keyframe_insert("rotation_euler", index=2, frame=f)
    _set_interp(rotor, "rotation_euler", "BEZIER")


def animate_mainspring():
    """Mainspring barrel turns steadily while inner spiral coils tightly during F456–F539."""
    barrel = bpy.data.objects.get("Watch_Mainspring_Barrel")
    coil = bpy.data.objects.get("Watch_Mainspring_Coil")
    if barrel:
        barrel.rotation_euler.z = 0.0
        barrel.keyframe_insert("rotation_euler", index=2, frame=0)
        barrel.rotation_euler.z = math.radians(-180.0)
        barrel.keyframe_insert("rotation_euler", index=2, frame=455)
        barrel.rotation_euler.z = math.radians(-420.0)
        barrel.keyframe_insert("rotation_euler", index=2, frame=540)
        barrel.rotation_euler.z = math.radians(-780.0)
        barrel.keyframe_insert("rotation_euler", index=2, frame=959)
        _set_interp(barrel, "rotation_euler", "BEZIER")

    if coil:
        # Subtle radial tightening (scale X/Y) + arbor wind rotation so stored energy is visibly readable!
        coil_keys = [
            (0,   0.0,   1.00),
            (456, -120.0, 1.00),
            (488, -360.0, 0.86),  # tightly wound!
            (516, -240.0, 0.96),  # releasing energy!
            (540, -320.0, 0.90),
            (816, -540.0, 1.00),
            (959, -600.0, 1.00),
        ]
        for f, deg, sc in coil_keys:
            coil.rotation_euler.z = math.radians(deg)
            coil.scale = (sc, sc, 1.0)
            coil.keyframe_insert("rotation_euler", index=2, frame=f)
            coil.keyframe_insert("scale", frame=f)
        _set_interp(coil, "rotation_euler", "BEZIER")
        _set_interp(coil, "scale", "BEZIER")


def animate_gear_train():
    """Mathematically coordinated gear train rotations using alternating signs & tooth ratios."""
    # Base angular travel for center wheel (44 teeth) over 960 frames: 4 full revolutions (-1440 deg)
    # Every meshing gear scales by (44 / teeth) with alternating direction
    gear_ratios = [
        ("Watch_Gear_Center",       44,  1.0),
        ("Watch_Gear_Third",        34, -1.0),
        ("Watch_Gear_Fourth",       30, -1.0),
        ("Watch_Gear_Intermediate", 36,  1.0),
        ("Watch_Gear_Winding_A",    28, -1.0),
        ("Watch_Gear_Winding_B",    26,  1.0),
    ]
    base_deg_total = -1440.0
    for name, teeth, sign in gear_ratios:
        obj = bpy.data.objects.get(name)
        if not obj:
            continue
        ratio = (44.0 / float(teeth)) * sign
        obj.rotation_euler.z = 0.0
        obj.keyframe_insert("rotation_euler", index=2, frame=0)
        obj.rotation_euler.z = math.radians(base_deg_total * ratio)
        obj.keyframe_insert("rotation_euler", index=2, frame=959)
        _set_interp(obj, "rotation_euler", "LINEAR")


def animate_escapement_and_balance():
    """
    Exact 4 beats per second at 24 FPS:
      - 24 FPS / 4 beats/sec = 6 frames per beat (12 frames per full sinusoidal oscillation cycle).
      - Balance wheel oscillates sinusoidally ±135° (never continuous rotation!).
      - Escape wheel steps crisply by 1/2 tooth (12° per beat = 24° per 2 beats for 15 teeth) every 6 frames.
      - Pallet fork rocks cleanly ±14° in sync with each beat.
    """
    bal = bpy.data.objects.get("Watch_Balance_Wheel")
    hs = bpy.data.objects.get("Watch_Balance_Hairspring")
    esc = bpy.data.objects.get("Watch_Escapement_Wheel")
    pal = bpy.data.objects.get("Watch_Escapement_Pallet")

    # Keyframe every 3 frames (quarter-cycle) across all 960 frames for exact sinusoidal & stepped motion
    step_deg = 0.0
    for f in range(0, 961, 3):
        phase = (f / 12.0) * 2.0 * math.pi  # 12 frames = 1 full cycle = 2 beats/half-sec = 4 beats/sec!
        if bal:
            bal.rotation_euler.z = math.radians(135.0 * math.sin(phase))
            bal.keyframe_insert("rotation_euler", index=2, frame=f)
        if hs:
            s_pulse = 1.0 + 0.055 * math.sin(phase)
            hs.scale = (s_pulse, s_pulse, 1.0)
            hs.keyframe_insert("scale", frame=f)
        if esc:
            # Advance one stepped tick every 6 frames (4 ticks/sec)
            beat_idx = f // 6
            esc.rotation_euler.z = math.radians(-beat_idx * 12.0)
            esc.keyframe_insert("rotation_euler", index=2, frame=f)
        if pal:
            # Rock back and forth ±14° on every beat
            beat_idx = f // 6
            rock = 14.0 if (beat_idx % 2 == 0) else -14.0
            pal.rotation_euler.z = math.radians(rock)
            pal.keyframe_insert("rotation_euler", index=2, frame=f)

    if bal:
        _set_interp(bal, "rotation_euler", "BEZIER")
    if hs:
        _set_interp(hs, "scale", "BEZIER")
    if esc:
        _set_interp(esc, "rotation_euler", "CONSTANT")
    if pal:
        _set_interp(pal, "rotation_euler", "BEZIER")


def animate_hands():
    """Mechanical 4-beat/sec ticking second hand + proportional minute & hour hands over 40 seconds."""
    h_sec = bpy.data.objects.get("Watch_Hand_Second")
    h_min = bpy.data.objects.get("Watch_Hand_Minute")
    h_hr = bpy.data.objects.get("Watch_Hand_Hour")

    # Classic luxury starting pose: 10:10:35 -> over 40 seconds, second hand sweeps 240° clockwise (-Z)
    if h_sec:
        start_deg = 150.0
        for f in range(0, 961, 6):  # 4 ticks/sec = 1.5° per tick
            ticks = f // 6
            h_sec.rotation_euler.z = math.radians(start_deg - ticks * 1.5)
            h_sec.keyframe_insert("rotation_euler", index=2, frame=f)
        _set_interp(h_sec, "rotation_euler", "BEZIER")

    if h_min:
        h_min.rotation_euler.z = math.radians(-58.0)
        h_min.keyframe_insert("rotation_euler", index=2, frame=0)
        h_min.rotation_euler.z = math.radians(-62.0)
        h_min.keyframe_insert("rotation_euler", index=2, frame=959)
        _set_interp(h_min, "rotation_euler", "LINEAR")

    if h_hr:
        h_hr.rotation_euler.z = math.radians(58.0)
        h_hr.keyframe_insert("rotation_euler", index=2, frame=0)
        h_hr.rotation_euler.z = math.radians(57.6)
        h_hr.keyframe_insert("rotation_euler", index=2, frame=959)
        _set_interp(h_hr, "rotation_euler", "LINEAR")


def apply_all_mechanical_animations():
    animate_gift_box_lid()
    animate_automatic_rotor()
    animate_mainspring()
    animate_gear_train()
    animate_escapement_and_balance()
    animate_hands()
    print("[06_animation_mechanics] Animated lid, rotor, mainspring, gear train, escapement, 4-Hz balance wheel, and hands.")


if __name__ == "__main__":
    apply_all_mechanical_animations()
