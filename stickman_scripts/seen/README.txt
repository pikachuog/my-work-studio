SEEN — 20-Second Glowing-Thread Stickman Short (9:16, 60 FPS)
============================================================

Deliverables:
- out/seen_60fps.mp4         (Final 1080x1920, 60 FPS, H.264 bt709 + mastered AAC 192k)
- out/seen_60fps_silent.mp4  (Silent 60 FPS video master)
- out/seen_master.wav        (Two-pass linear loudnorm stereo master, 48 kHz)
- out/timing_lock.json       (Exact VO & cue timestamps)

Scene & VO Timing Lock:
- Scene 1 (0.0 - 5.0s, Slow push-in):
    "Mum called."               0.450s - 1.165s
    Pause:                      1.000s
    "He was busy."              2.165s - 2.902s
    Sharp swipe dismiss:        3.550s
- Scene 2 (5.0 - 13.0s, Slow pull-back):
    "He was doing it all..."    5.950s - 7.033s
    Pause:                      1.500s
    "...for her."               8.533s - 9.167s
    Fading phone rings:         Ring 2 (6.40-8.20s), Ring 3 (9.35-11.10s)
- Scene 3 (13.0 - 20.0s, Still camera):
    Running footsteps stop:     14.550s
    Shoulders drop onset:       15.000s
    "She never wanted the house." 14.850s - 16.421s
    Pause:                      2.000s
    Soft high chime / gold wave:16.771s
    "She wanted the call."      18.421s - 19.642s

Reproduce:
  python build_sound.py
  python render_video.py --full
  python qa.py
