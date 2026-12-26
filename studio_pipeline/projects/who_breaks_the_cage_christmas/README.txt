WHO BREAKS THE CAGE? — Christmas Edition
========================================

Output MP4:
  who_breaks_the_cage_CHRISTMAS_60fps_SOUND_MASTER.mp4
  - Resolution: 1080x1920 (9:16 vertical)
  - Frame rate: 60 FPS (2,400 frames, 40.0s)
  - Video codec: H.264 (libx264), yuv420p, CRF 18, bt709, +faststart
  - Audio: Exact lossless stream copy (-c:a copy) from the original sound master

What changed from the original (strictly per request):
  1. Characters wear a plush red Santa hat / Christmas head warmer (velvet crimson
     dome, drooping tail, fluffy snow-white scalloped fur brim with forehead shadow,
     pom-pom) and a knitted red/white/gold striped scarf with velocity-reactive tails
     and fringe tassels.
  2. Whole colour theme shifted to a cohesive dark-minimalist Christmas palette:
     deep midnight evergreen-pine backdrop/walls, hunter-spruce vault doors, antique
     Christmas brass/gold rivets/wheel/borders, warm hearth candlelight spotlights,
     holly-berry crimson accents, snow-ivory figures & drifting motes, crimson-to-gold
     progress bar, and state-synced hat/scarf dimming (QUIT) + golden rim silhouette
     (ESCAPED).
  3. Typography uses real bundled BebasNeue-Regular.ttf (fonts/BebasNeue-Regular.ttf)
     via a cached Pillow -> Cairo surface renderer so Windows GDI does not fall back
     to Arial.

What stayed unchanged:
  - Exact layout, timings, choreography, 2-bone IK locomotion, camera push-ins/zooms/
    impact shake, text wording, speech bubbles, HUD counters, vault/lever geometry,
    and original audio stream.

Re-render command:
  python animate_vault_christmas.py --render who_breaks_the_cage_CHRISTMAS_60fps_SOUND_MASTER.mp4 --audio-source <original.mp4> --workers 4
