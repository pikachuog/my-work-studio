STAIRS OR ELEVATOR — Local Code-Animated Stickman Short
=========================================================
Format:     1080x1920 (9:16), 60 FPS, 55.0 s (3,300 frames)
Video:      H.264 (yuv420p, bt709, CRF 18, +faststart)
Audio:      48 kHz stereo AAC 192 kbps (synthesized offline in NumPy/SciPy, two-pass linear loudnorm)
Message:    "The climb was the gift."

DELIVERABLES
------------
out/stairs_or_elevator_silent.mp4   Picture only (9:16, 60 fps, 55.0 s)
out/stairs_or_elevator_final.mp4    Picture + mastered offline sound design (V2, 8.98 MB)
out/sound_master.wav                Mastered 48 kHz stereo WAV
out/keyframes/                      9 keyframe PNGs (1.5s - 53.5s)
out/contact_sheets/                 4 motion strips (stair_climb, slip, wall_climb, pull_up)
out/qa_frames/                      6 frames extracted directly from the final MP4

SOURCE FILES
------------
config.py              Dimensions, palette lock, tower geometry, font loader
easing.py              Easing functions + 2-bone law-of-cosines IK solver
scene_plan.py          Single source of truth: shots, cue timestamps, camera & step schedule
rig.py                 Stickman skeleton, pose library, IK-locked stair/wall climb, 2x AA renderer
environment.py         Pre-baked paper vignette, tower world, star halo, glass car, overlays
render_video.py        Frame compositor, keyframe/contact-sheet exporter, FFmpeg-piped full render
build_sound_design.py  Offline procedural SFX & music + two-pass linear loudnorm mastering
qa.py                  ffprobe, decode, blackdetect/freezedetect, ebur128, RMS curve & frame extract

HOW TO RE-RENDER
----------------
python render_video.py --keyframes --contacts
python build_sound_design.py
python render_video.py --full
ffmpeg -y -i out/stairs_or_elevator_silent.mp4 -i out/sound_master.wav \
  -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart out/stairs_or_elevator_final.mp4
python qa.py

SHOT TIMING TABLE
-----------------
S1   0.0 -  3.0s   Hook: tower tilt-up to star (DING pulse at 2.6s)
S2   3.0 -  7.0s   The easy choice: A presses button, enters elevator, smug salute (5.0s)
S3   7.0 - 10.0s   The first step: B rolls shoulders, ties headband, first heavy step (9.4s)
S4  10.0 - 18.0s   Split screen: A rises fast (1->38) vs B climbs (1->9) & slips (13.5-15.0s)
S5  18.0 - 22.0s   Burning legs: close side view, red knee strain marks fade as stride strengthens
S6  22.0 - 25.0s   The mock: A laughs and waves down from elevator
S7  25.0 - 29.0s   The jam: screech (25.3s), jolt + sparks + shake (25.6s), muzak tape-stop
S8  29.0 - 33.0s   He can't climb: jump-grab, trembling arms, slide & slump sit (31.8s)
S9  33.0 - 38.0s   Arrival (silence): B arrives, breathes, looks up at wall (heartbeat 36.0s)
S10 38.0 - 44.0s   Golden strength: glow climbs body (38.0-38.8s), B climbs sheer wall to top
S11 44.0 - 50.0s   The hand: hesitation, hand lock + gold flash (46.5s), smooth pull-up
S12 50.0 - 55.0s   The star: shoulder pat (50.8s), full-tower pull-back, end card (52.0-55.0s)

QA RESULTS (V2)
---------------
ffprobe:             1080x1920, h264 yuv420p (bt709/bt709/bt709, tv), 60 fps, aac, 55.000 s, 8,977,452 bytes
Full decode:         PASS (0 errors)
blackdetect/freeze:  PASS (no unexpected black frames or long freezes)
True peak:           -1.5 dBFS | Clipped samples: 0 | Stereo corr: +0.876 | LRA: 13.9 LU
Silence window:      32.2-35.8s RMS = -27.9 dBFS
Climax window:       46.5-48.3s RMS = -12.1 dBFS (+15.8 dB lift; loudest moment of video)

V2 FIXES APPLIED
----------------
- S3: Stickman A now rides inside the rising elevator car (fixed ground-floor ghost bug).
- S11: Added stand-up blend (44.0-44.7s) and shifted hand_lock_pt so gold flash sits cleanly in open air above A's head.
- S11-S12: Raised STAR_Y to TOP_Y - 425 so the gold star hovers triumphantly above both heads.
- S12: Delayed end card fade-in to 53.0-53.8s so text never overlaps the tower or star during pullback.
- S1/S4: Added faint milestone floor numbers (5, 10, 15, 20, 25) along the left shaft ticks.
- Video/Audio: Locked all three bt709 color tags; tightened loudnorm target_tp to -1.8 dBTP (final AAC peak -1.5 dBFS).
