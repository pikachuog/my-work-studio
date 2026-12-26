1% BETTER vs 1% WORSE — Stickman Short #2 (V2 Production Bundle)
=================================================================

V2 UPGRADES
- Voiceover: Realistic ElevenLabs `eleven_multilingual_v2` (Brian - Deep & Resonant)
- Animations: True straight-plank push-up, tall relaxed standing, grounded 90-degree
  seated reading/planning/snack/gaming poses, crisp stride run with speed lines
- Distinct characters: Ivory hero (spiky hair + teal/gold headband tails), slate-blue
  rival (messy hair + crimson tie), sage pompadour, lavender afro, dusty sand cap
- Visuals: Glowing cyan/teal/aqua/ice-blue typography, dark obsidian-teal stage with
  perspective floor grid, overhead spotlights, bokeh motes, rain ripples, D30-D365 ticks

SPECS
- Resolution: 1080 x 1920 (9:16 vertical)
- Frame rate: 60 FPS (2,400 frames)
- Duration: 40.0 seconds
- Video codec: H.264 (libx264, CRF 18, yuv420p, bt709, avc1, +faststart)
- Audio: 48 kHz stereo, original 120 BPM F-minor Drift Phonk + synced SFX + 3-line VO
- Master loudness: Two-pass linear loudnorm targeting -14.0 LUFS, TP <= -1.5 dBTP

TIMELINE (120 BPM · 1 beat = 0.5s · 1 bar = 2.0s)
- 00.0–02.0s  S1 HOOK        Cold 808 hit + split-screen slam + VO1 ("Same guy. Two choices.")
- 02.0–10.0s  S2 HABITS      16 beat-synced habit cuts (Days 1 -> 30, 1.35x vs 0.74x)
- 10.0–16.0s  S3 LAUGH       Rain only on left; 3 friends bounce-laugh right ("BRO, WHY BOTHER?")
- 16.0–20.0s  S4 PLATEAU     Mirror reflection check; curve still flat; music slows/filters down
- 20.0–22.0s  S5 SILENCE     Total music dropout + heartbeat (20.9s) + QUIT hover + VO2 whisper
- 22.0–24.0s  S6 DECISION    QUIT shatters (22.5s) + snare roll riser + 0.5s silent gap (23.5–24.0s)
- 24.0–32.0s  S7 THE DROP    Loudest section! Curve rockets vertical + slam texts (1.01^365 = 37.8x)
- 32.0–36.0s  S8 THE HAND    Half-time; hero slides down, hands over glowing "DAY 1" card (34.5s)
- 36.0–40.0s  S9 ENDING      "DAY ONE or ONE DAY?" + VO3 + final loop 808 hit (39.5s)

DELIVERABLES (out/)
- one_percent_final.mp4      Complete picture + mastered phonk/SFX/VO audio
- one_percent_silent.mp4     Picture-only master
- sound_master.wav           Mastered stereo audio (-14 LUFS target)
- music_stem.wav             Original phonk instrumental only (120 BPM, F minor)
- sfx_stem.wav               Frame-synced Foley & impact SFX only
- vo_stem.wav                3-line deep-male narration only (edge-tts en-US-ChristopherNeural)
- keyframes/                 11 inspection PNGs across all scenes
- contact_sheets/            Keyframe grid + motion check strips
- qa_frames/                 Frames extracted directly from final MP4

RE-RENDER INSTRUCTIONS
  python generate_vo.py
  python render_video.py --keyframes --motion-check
  python render_video.py --render
  python build_sound_design.py
  python qa.py

UPLOAD PACKAGE
- Title: 1% Better vs 1% Worse (365 Days Later)
- Caption: The graph looks flat… until it doesn't. Which one are you?
- Pinned comment: 1.01^365 = 37.8. Check the math! What's your 1% today?
- Hashtags: #motivation #selfimprovement #stickman #discipline #1percentbetter #phonk
