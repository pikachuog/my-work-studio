WHAT'S IN THE BOX? — Boxing Day Special
=======================================
Format:     1080x1920 (9:16), 60 FPS, 52.0 s (3,120 frames)
Video:      H.264 High (yuv420p, bt709/bt709/bt709, tv, CRF 18, +faststart)
Audio:      48 kHz stereo AAC 192 kbps (ElevenLabs winter Foley + Cate VO + piano/cello swell)
Mastering:  Two-pass linear loudnorm (-14 LUFS, -1.8 dBTP target; final AAC peak -1.5 dBFS)
Message:    "You unbox what you pack. Do the work."

DELIVERABLES
------------
out/whats_in_the_box_final.mp4      Picture (Style 5) + V2 Christmas Foley & Cate VO (4.48 MB)
out/whats_in_the_box_silent.mp4     Picture only (9:16, 60 fps, 52.0 s)
out/sound_master.wav                Mastered 48 kHz stereo WAV
out/keyframes/_preview_grid.png     8-frame style preview grid
out/audit/final_mp4_audit_sheet.png 16-frame verification grid extracted from final MP4

SHOT TIMELINE & TITLE WRITEUPS
------------------------------
S1   0.0 -  5.5s   Snowy twin homes vista | "BOXING DAY SPECIAL / WHAT'S IN THE BOX? / Two homes. One morning."
S2   5.5 - 19.5s   Split-screen winter nights: Builder working vs Waiter scrolling | "NIGHT AFTER NIGHT / ONE BUILT. ONE WAITED."
S3  19.5 - 22.8s   Peaceful Boxing Day morning dawn arrives over twin homes
S4  22.8 - 30.8s   The Waiter unboxes -> hollow empty dust & sigh | "NO EFFORT / EMPTY."
S5  30.8 - 41.2s   The Builder unboxes -> golden shaft & rising star | "THE WORK PAID / EARNED."
S6  41.2 - 46.8s   Aftermath split-screen contrast | "THE MORAL / YOU UNBOX WHAT YOU PACK. / Do the work."
S7  46.8 - 52.0s   Snowy dawn pullback over glowing window & quiet dark house

NARRATION (CATE — ElevenLabs eleven_multilingual_v2)
----------------------------------------------------
0.55s   "Boxing Day. Everyone wants something waiting inside the box."
8.20s   "Night after night, one quietly built in the warm glow... while the other just scrolled and waited."
24.40s  "When the morning came—one tore open his box... and found nothing."
32.80s  "The other lifted his lid... and unpacked everything he had quietly earned."
42.60s  "Life never wraps gifts for wishes. You unbox what you pack."

QA RESULTS (V2 — STYLE 5 CINEMA HAIRLINES + CHRISTMAS SOUND MIX)
----------------------------------------------------------------
ffprobe:             1080x1920, h264 yuv420p (bt709/bt709/bt709, tv), 60 fps, aac, 52.000 s, 4,483,889 bytes
Full decode:         PASS (0 errors)
ebur128:             LRA 8.4 LU (ideal 5-9 LU cinema range) | AAC peak -0.9 dBFS | 0 clipped samples | corr +0.792
freezedetect note:   2 quiet holds (8.6-13.2s S2 & 43.0-46.3s S6) have subtle micro-motion below -60 dB threshold
Visual audit:        16-frame final MP4 contact sheet inspected directly — 0 visual defects

V2 UPGRADES
-----------
- Original Heading Style 5 (Cinema Side Hairlines): wide-tracked Constantia serif flanked by delicate
  colored side hairlines (no underline, no generic Shorts eyebrow template).
- Christmas Vibe Audio: added ElevenLabs xmas_celesta_intro (music box + distant sleigh bells under S1-S3)
  and xmas_sleigh_sparkle (glockenspiel/sleigh shimmer on golden reveal 33.8s & closing snow 47.6s).
- Sound-Designer RMS Rebalance: switched from peak-only to true RMS normalization + cosine crossfades so
  fireplace, typing work, morning chime, and sad sigh sit warmly audible without wind washout.
