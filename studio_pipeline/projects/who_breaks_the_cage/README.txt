WHO BREAKS THE CAGE? — LOCKED IRON VAULT DOOR
Cinematic Stickman VS Comparison Animation Project Bundle
=========================================================

1. PROJECT OVERVIEW
-------------------
This project is a procedurally animated 2D cinematic stick-figure VS comparison
video (1080x1920 vertical 9:16, 60 FPS, 40.0 seconds, silent H.264 MP4).
It compares three contrasting mindsets trapped behind identical locked iron
vault doors:
  - COMPLAINT   (Top Lane): Knocks twice, says "NOT FAIR.", sits in grey.
  - ANGER       (Middle Lane): Rams the deadbolt in red fury until it jams.
  - OBSERVATION (Bottom Lane): Steps back, spots golden light behind a dusty
                counterweight lever on the rear wall, pulls it, and escapes.

2. HOW IT WAS GENERATED
-----------------------
Every frame (2,400 frames total) was rendered procedurally in Python using
Pycairo vector graphics, an analytical 2-bone Inverse Kinematics (IK) solver
for limbs, cubic/sine easing curves, dynamic camera framing with impact shake,
and 1/4-resolution OpenCV Gaussian bloom, then encoded directly via FFmpeg.

3. REQUIRED DEPENDENCIES
------------------------
- Python 3.10+
- Pycairo (cairo)
- NumPy
- OpenCV (opencv-python)
- FFmpeg (with libx264)
- Font: Bebas Neue (recommended; falls back cleanly to system sans if absent)

4. HOW TO RENDER AGAIN
----------------------
Generate QA keyframes:
  python3 animate_vault.py --keyframes ./qa_keyframes

Generate motion contact sheet:
  python3 animate_vault.py --motion-strip ./qa_keyframes

Render full 1080x1920 60 FPS silent MP4:
  python3 animate_vault.py --render ./who_breaks_the_cage_60fps.mp4 --workers 2

5. SCENE-BY-SCENE TIMING (40.0 SECONDS TOTAL)
---------------------------------------------
- Scene 1 (00:00.0 - 00:04.0): The Trap — Establishing the 3 Vaults (Slow Push-In)
- Scene 2 (00:04.0 - 00:11.0): First Attempts — Complaint quits; Anger punches; Observation steps back
- Scene 3 (00:11.0 - 00:18.5): Escalation — Close-up on Anger's red-fury shoulder rams & jammed lock
- Scene 4 (00:18.5 - 00:22.8): The Contrast — Wide 3-lane check-in; golden light seam glints
- Scene 5 (00:22.8 - 00:29.8): The Discovery — Close-up on Observation pulling the counterweight lever
- Scene 6 (00:29.8 - 00:34.5): Climax — Wide 3-lane payoff as Observation's vault opens into gold
- Scene 7 (00:34.5 - 00:40.0): Hero Ending & CTA — Backlit silhouette, "OBSERVATION WINS.", CTA

6. SUGGESTED MUSIC SYNCHRONIZATION POINTS
-----------------------------------------
See beat_drop_timestamps.txt for exact synchronization cues.
Note: The exported MP4 is intentionally silent; no copyrighted music is bundled.

7. EXPORT SETTINGS
------------------
- Resolution:   1080 x 1920 (9:16 vertical)
- Frame Rate:   60 FPS (2,400 frames)
- Codec:        H.264 (libx264), Pixel Format: yuv420p
- Quality:      CRF 18, Preset: medium, +faststart
- Audio:        Clean mute (no audio stream)

8. PROJECT FILE STRUCTURE
-------------------------
who_breaks_the_cage_bundle.zip
├── who_breaks_the_cage_60fps.mp4   (Final verified 1080x1920 60fps MP4)
├── animate_vault.py                (Complete procedural Python animation code)
├── README.txt                      (This documentation file)
├── beat_drop_timestamps.txt        (Suggested music sync cues)
├── scene_timing.json               (Machine-readable scene timestamps)
└── render_settings.json            (Exact FFmpeg & canvas export specs)

9. KNOWN LIMITATIONS
--------------------
- Video is delivered silent so you can pair it with licensed or platform-native
  trending audio on YouTube Shorts, Instagram Reels, or TikTok.
- Re-rendering requires Bebas Neue installed locally for identical typography.
