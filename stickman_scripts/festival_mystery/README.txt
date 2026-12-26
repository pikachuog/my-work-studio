THE FESTIVAL THAT STEALS CHILDREN — Animated Thriller Production Bundle
=========================================================================

SPECS
- Format: 1080 x 1920 (9:16 vertical), 24 FPS, H.264 (avc1, yuv420p, bt709, CRF 19)
- Duration: 128.93s (all 4 clues, every character, locked opening/ending, moral card)
- Cast (11+ distinct color/hairstyle/hat/prop designs):
  Enoch (ivory + spiky hair + teal scarf), James Carter (gold + top hat + monocle),
  Liam (emerald-grey + slicked hair + red tie), Ben (sky-blue kid + cap),
  Mother (rose + bob + shawl), Elders (grey + white beard + cane), Sofia (violet +
  ponytail + camera), Mr. Thompson (silver-blue + flat cap + cane), Enoch's Brother
  (amber-gold kid + curly hair + Best Dancer ribbon), Missing Kids, Police Officers.

VOICEOVER NOTE
- s01_open through s10_thompson (first 80s, including Enoch, Elder Daniel, and
  Mr. Thompson Bill) are generated with ElevenLabs `eleven_multilingual_v2`.
- ElevenLabs monthly quota hit 0 / 40,000 credits at s11_clue4, so s11_clue4 through
  s16_moral were completed with natural `edge-tts` (`en-US-BrianNeural`).
- To upgrade those 6 lines to ElevenLabs once credits renew: delete
  `vo/s11_*.wav` .. `vo/s16_*.wav`, re-run `python generate_vo.py` and
  `python build_sound_design.py`, then remux with `-c:v copy` (no video re-render needed!).

AUDIO
- Pure undistorted VO (60 Hz sub-rumble filter only, zero clipping, zero bandpass)
- Original F-minor thriller music-box score, festival drum rhythm, ticking clue pulse,
  climax strings/drums, warm dawn resolution chord, heavy padlock CLACKs (x3 on both
  "LOCK LOCK LOCK" beats), camera shutters, page flip, trapdoor thud, police siren
- Two-pass linear loudnorm targeting -14.0 LUFS, TP <= -1.5 dBTP

DELIVERABLES (out/)
- festival_final.mp4         Complete video + mastered soundtrack/SFX/VO
- festival_silent.mp4        Picture-only master
- festival_captions.srt      Millisecond-locked YouTube/TikTok subtitle file
- sound_master.wav           Mastered stereo audio (-14 LUFS)
- music_stem.wav / sfx_stem.wav / vo_stem.wav
- keyframes/                 15 scene inspection PNGs
- contact_sheets/festival_keyframes_sheet.png
- qa_frames/                 12 verification frames extracted from final MP4
