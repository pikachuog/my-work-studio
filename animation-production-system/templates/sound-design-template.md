# Sound Design & Mix Template (`Crisp Toon-3D Explainer`)

**Project:** `PRJ-___` | **Duration:** `___s` | **Audio Spec:** `48 kHz / 24-bit` | **Master Target:** `-14.0 LUFS (±1.0)`, `≤ -1.0 dBTP`, `LRA 2.5–5.0 LU`  
**Target Transient Density:** `2.2–2.6` crisp tactile events/sec across VO + SFX.

## 1. Voiceover & Music Lock
- **Voice Profile:** Dry close-mic crisp male narrator | Target WPM: `___` (default `195–225`) | Total words: `___`
- **VO Processing:** HPF `85 Hz` → +2 dB gentle presence `3.5 kHz` → `3.5:1` compressor → soft de-esser → limiter
- **Music Cue (`MUS-001`):** *(genre, BPM, instruments, `2–5 kHz` carved `-3 dB`, ducking `-10 dB` under VO, `140ms` attack / `400ms` release)*
- **Deliberate Silence / Dropout Beat(s):** `t = ___s` (`0.3–0.6s`) right before twist/punchline
- **Outro Taper:** Smooth exponential `1.2–2.5s` or crisp rhythmic button chime on final line

## 2. Timestamped Multi-Layer Cue Sheet
| Time (s) | Shot ID | Visual Trigger | Ambient Bed (Layer 1) | Foley / SFX Hit (Layer 2) | UI / Label Pop (Layer 3) | Music State & Ducking | Stereo / Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0.00 | `SH-01-01` | Frame-1 motion | | | | Enter upbeat, ducked `-10 dB` | |

## 3. Rights & Asset Verification
- [ ] All music stems original or verified royalty-free (zero copyrighted tracks)
- [ ] All SFX/Foley original, synthesized, or verified royalty-free
- [ ] Zero harsh 2–5 kHz clashes, muddy low-end masking, or un-faded click tails
- [ ] Every SFX hit maps to a valid `shot_id` within `±1 frame`
