THE MIRROR RACE — Local Code-Animated Stickman Short
=====================================================
Format:     1080x1920 (9:16), 60 FPS, 55.0 s (3,300 frames)
Video:      H.264 High (yuv420p, bt709/bt709/bt709, tv, CRF 18, +faststart)
Audio:      48 kHz stereo AAC 192 kbps (offline NumPy/SciPy synthesis, two-pass linear loudnorm)
Message:    "Beat who you were yesterday."

DELIVERABLES
------------
out/the_mirror_race_final.mp4     Picture + editorial film titles + Cate VO + moderated Foley (V5 Final, 16.15 MB)
out/the_mirror_race_silent.mp4    Picture only (9:16, 60 fps, 55.0 s)
out/sound_master.wav              Mastered 48 kHz stereo WAV
out/keyframes/                    9 keyframe PNGs + _preview_grid.png
out/audit/final_mp4_audit_sheet.png  24-frame verification grid extracted from final MP4

SHOT TIMELINE
-------------
S1   0.0 -  3.0s   Hook: starting blocks & starting pistol crack (1.8s)
S2   3.0 -  9.0s   Lap 1: towering grey giants pull effortlessly ahead
S3   9.0 - 15.0s   Lap 2: red strain, pushing harder, trip & skid (12.6s)
S4  15.0 - 20.5s   Lap 3: finishing dead last & collapsing slumped on track
S5  20.5 - 26.5s   Silence: faded Day-1 ghost glides past, hero lifts head, heartbeat (24.8s)
S6  26.5 - 31.0s   The choice: rival lanes dissolve away (28.0-30.0s), fresh crouch start (30.2s)
S7  31.0 - 37.5s   Racing yesterday-him: overtakes Day-1 ghost -> gold shockwave (34.2s)
S8  37.5 - 43.5s   Acceleration montage: Day 30 -> Day 100 -> Day 250 gold shockwaves & speed lines
S9  43.5 - 48.5s   Breakthrough: giant lanes return, blazing golden hero flies past all 3 giants
S10 48.5 - 51.5s   Finish: golden ribbon snaps (49.0s), ghost merges peacefully into hero (50.6s)
S11 51.5 - 55.0s   Ending: warm golden rays & end card "Beat who you were yesterday." (52.3-55.0s)

QA RESULTS (V5 FINAL — EDITORIAL TITLE CARDS + CATE VO + MODERATED FOLEY)
--------------------------------------------------------------------------
ffprobe:             1080x1920, h264 yuv420p (bt709/bt709/bt709, tv), 60 fps, aac, 55.000 s, 16,151,549 bytes
Full decode:         PASS (0 errors)
blackdetect/freeze:  PASS (no black frames or long freezes)
True peak:           -1.6 dBFS | Clipped samples: 0 | Stereo corr: +0.937 | LRA: 13.1 LU
Visual audit:        24-frame final MP4 contact sheet inspected directly — 0 visual defects

V5 TITLE WRITEUPS (REPLACED LOWER-THIRD SUBTITLES)
--------------------------------------------------
0.15 -  4.10s   A SHORT FILM  /  THE MIRROR RACE   /  Stop chasing giants.  (cyan)
12.35 - 17.80s  THE TRAP      /  WRONG RACE.                                (coral-red)
21.65 - 27.60s  THE SHIFT     /  ONLY ONE RIVAL.                            (cyan)
43.55 - 48.20s  DAY BY DAY    /  YESTERDAY LOST.                            (gold)
50.55 - 55.00s  REMEMBER      /  BEAT YESTERDAY.   /  You vs. you.          (emerald)

V4 FINAL UPGRADES
-----------------
- Running biomechanics fix: fixed arm back-swing/front-drive (-74 deg upper / 58 deg elbow behind torso,
  +44 deg upper / 74 deg elbow driving toward chin), tightened stride & knee curves (zero peg-leg/pedal feel).
- Moderated footsteps: hero lowered ~55% (0.14-0.19), giants lowered ~50% (0.075), subtle under score & VO.
- Added 5 missing Foley moments: starting-block lock-in, disappointed heavy sighs (19.75s, 21.05s),
  stand-up cloth rustle (13.45s, 26.65s), lane-dissolve airy shimmer (28.0s), post-finish relief exhale (49.95s).
- Warm British female narrator ('Cate', ElevenLabs eleven_multilingual_v2) + balanced, orphan-free
  lower-third captions with warm gold highlight words.
- Hidden-issue audit fixes: S3 trip camera dips smoothly to keep skid centered; S11 radial bloom clean;
  explicit bt709/bt709/bt709 color tags; AAC true peak tightened to -1.6 dBFS.
