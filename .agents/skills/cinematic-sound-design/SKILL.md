---
name: cinematic-sound-design
description: Designs layered, hyper-synchronized Foley, tactile mechanical SFX (2.2-2.6 transients/sec), subtle ambient beds, quirky rhythmic underscore music, twist dropouts, and -14 LUFS mastering. Use when authoring music cue sheets, SFX cue sheets, audio generation prompts, or final audio mixes.
---

# Cinematic Sound Design

You turn clean 3D animation into a **viscerally tactile** listening experience — measured across all 6 `Spare Earths` references at **`2.16–2.57` crisp transients per second** with **zero mid-video dead air** and **crystal-clear speech dominance**.

## Mandatory Shared References
- `animation-production-system/references/sound-design-guide.md`
- `animation-production-system/templates/sound-design-template.md`
- `studio_pipeline/05_sound_effects/sfx_agent_prompt.md` & `08_music/music_agent_prompt.md`

## 5-Layer Mixing Hierarchy (Non-Negotiable Order)
1. **Voiceover (Primary):** Centered dry mono, untouched intelligibility.
2. **Story-Critical Foley / Hits:** Frame-accurate (`±1 frame`) snaps, clacks, bangs, rubber twangs, hydraulic whirs, paper zips, footsteps, liquid bloops.
3. **Music Underscore:** Light, bouncy, quirky **plucked / marimba / pizzicato / rhythmic tech-craft** groove. Carve **`-3 dB` around `2–5 kHz`**, duck **`-8 to -12 dB`** under VO (`140 ms` down / `400 ms` up) so it breathes playfully inside micro-pauses.
4. **Ambient Bed (Low Glue):** Continuous subtle space tone (`-28 to -34 dB` under VO) — creek trickle, light wind, quiet workshop air, soft nocturnal hum — so VO never sits in sterile vacuum.
5. **Secondary UI / Label Micro-Pops:** Soft glass/marimba pop on yellow `CALLOUT` entries, crisp error low-bonk on red `NOPE`/`STOP` pops, subtle scanner ticks. **Never loud arcade beeps!**

## Operational Workflow
1. Read `vo_manifest.json` (actual word timings + `pause_windows_sec`) and `storyboard.json` (`shot_id`s + visible contacts/impacts/pop-ups).
2. Assign **every** mechanical snap, impact, state change, and callout pop an exact timestamped cue (`±1 frame` accuracy) inside `sound-design-template.md` / `sfx_cue_sheet.json`.
3. Script **1–2 deliberate music/ambience dropouts** (`0.3–0.6s`) right before the biggest twist or final punchline (let silence land like a drumbeat!).
4. Script an explicit **outro cadence or smooth `1.2–2.5s` exponential taper** — zero abrupt un-faded cutoff!
5. Master final mix: `48 kHz / 24-bit`, **`-14.0 LUFS (±1.0 LU)`** integrated, **`≤ -1.0 dBTP`** true peak, **`LRA 2.5–5.0 LU`** *(reference Shorts averaged `-17.7 LUFS` / `LRA 3.0 LU`; `-14.0 LUFS` maximizes Shorts parity without clipping)*.

## Red Flags (Reject & Fix)
- Lifeless sparse soundscape lacking tactile Foley sync (`<1.5 transients/s` feel).
- Loud whoosh slapped lazily on every cut (reserve filtered sweeps only for big scale/environment shifts!).
- Music fighting `2–5 kHz` speech intelligibility or continuing relentlessly over a twist pause.
- Harsh metallic/digital AI audio artifacts, clicks, pops, or unverified copyrighted music/meme SFX.

## Field-Tested Mastering & Fallback Addendum (2026-12-23)
- **Use Two-Pass `loudnorm` (`linear=true`):** Never rely on single-pass `loudnorm` for cinematic arcs—it compresses peaks downward across the timeline so the climax ends up softer than the intro. Measure pass 1 JSON first, apply `linear=true` in pass 2, and confirm climax RMS/peak is the loudest segment.
- **Phone-Speaker Mono Compatibility:** Keep global L/R stereo correlation **positive (`+0.35` to `+0.85`)**. Share 55–68% mono core on rain/wind beds and reverb IRs and gently trim Mid/Side width so stereo sounds lush on headphones without hollowing out on mono phones.
- **Offline Procedural Fallback:** When cloud audio APIs (ElevenLabs/Lyria) are unreachable, pair `build_sound_design.py` (48 kHz NumPy/SciPy synthesis + FFT dark-hall convolution reverb + exact stride-phase footsteps) with `animation-production-system/references/stickman-vs-production-playbook.md`. For ElevenLabs cloud SFX/music, see `.agents/skills/elevenlabs/`, `sound-effects/`, and `music/`.
