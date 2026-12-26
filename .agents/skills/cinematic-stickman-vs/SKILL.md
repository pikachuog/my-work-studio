---
name: cinematic-stickman-vs
description: Produces cinematic dark-minimalist 9:16 stick-figure VS comparison shorts (60 FPS) with 2-bone IK locomotion, zero foot sliding, dynamic lane-to-fullscreen transitions, optimized Python/Pillow/NumPy rendering, offline procedural + ElevenLabs sound design, two-pass linear loudnorm mastering, and quantitative QA. Use when making VS comparison stickman videos, dark-minimalist race challenges, or procedural 2D Python animations.
---

# Cinematic Stickman VS Comparison Animation System

Battle-tested workflow distilled from **Master Prompt V5** and the shipped **WHO REACHES THE GOAL? — The Midnight Rain Run (V2)** production (`1080×1920`, `60 FPS`, `42.0s`, `2,520` frames, `-13.9 LUFS`, `LRA 7.9 LU`, `+0.837` mono-compatible stereo).

## Mandatory Shared References
- `animation-production-system/references/stickman-vs-production-playbook.md`
- `animation-production-system/references/studio-team-mapping.md`
- Working reference implementation: `../Automation Studio/midnight_rain_run_vs/` (`core_math.py`, `scene_plan.py`, `character_renderer.py`, `render_video.py`, `build_sound_design.py`)

## Core Rules & Visual Language
- **Format:** `1080×1920` (`9:16`), `60 FPS`, H.264 `yuv420p`, `CRF 18`, `bt709` color space, `+faststart`. Target `35–50s`.
- **Palette Lock:**
  - `#050508` / `#0C0E15` — pure black & deep charcoal environment
  - `#F5F6FA` — sleek white faceless stick figures (circular head, defined neck, subtle athletic V-torso, tapered limbs with rounded joints)
  - `#F2C14E` / `#FFE28A` — gold reward, finish arch, milestone light, title highlight word
  - `#E63946` / `#FF5C66` — crimson determination aura, key contestant label, key bubble words
  - `#5C616C` — muted grey quitting, stopped lanes, defeat fade
  - `#EBA848` — warm amber streetlights & radial ground pools
- **Story Structure:** Never reveal the first quit or major twist in the first `5s`. Escalate difficulty physically (weather, incline, weight, fatigue). Winner must be earned by established behavior—not simply right-side placement.
- **Interactive Selection Gate (unless user already gave both):**
  1. Present **5 distinct VS comparison topics** (Title + Characters + Arena + HUD + Twist + Hook + Visuals).
  2. After topic selection, present **10 distinct visual actions** tailored to that topic.
  3. Only begin storyboarding/rendering after both topic and action are confirmed.
- **Speech Bubbles:** Max `4` words, `ALL CAPS`, at most `1` red emphasis word, used sparingly.

## Animation & Physics Engineering Standards
- **2-Bone IK (`solve_ik_2bone`)** using law of cosines for legs and bent poses.
- **Zero Foot Sliding:** Integrate continuous stride phase directly from world distance (`cycle_rad = (km * PX_PER_KM) * (pi / STRIDE_WORLD_PX)`), never arbitrary `t * constant`. During stance phase `[0, pi)`, translate ankle backward linearly across `ground_y`; swing arc lifts across `[pi, 2*pi)`.
- **Natural Arm Swing:** Drive upper arm angle directly from counter-phase `cos(phase)` and keep forearm bent forward (`~80–95°` sprint) to prevent awkward elbow inversions.
- **Easing:** Always use `ease_in_out_sine`, `ease_out_cubic`, `ease_in_cubic`, `smoothstep`, `smootherstep`, `ease_out_back`—never raw linear motion.
- **Dynamic Camera:** Mix establishing wide, parallel side-tracking, intrigue zoom, storm shake, **lane-to-fullscreen solo expansion** (`28.3–29.9s`), close-up push-in, pull-out arch reveal, and slow-motion impact hold.
- **Overscan Camera Shake:** NEVER use `np.roll` (causes edge wrap) and NEVER pad with solid black (causes dark border slivers against flashes). Resize slightly by `1 + 2*pad/WIDTH` on shake frames and crop safely inside!

## High-Speed Python/Pillow Rendering Playbook (`~26×` Faster)
1. **Work in `RGB`, not `RGBA`, for main canvas & lane layers** — cuts memory bandwidth 25% and enables C-accelerated `paste(sprite, (x,y), mask)` and `ImageDraw.Draw(canvas, "RGBA")`.
2. **Never call `Image.alpha_composite(big_canvas, small_sprite)` inside loops** — Pillow copies the full destination canvas. Always use `canvas.paste(sprite, (x,y), sprite)`.
3. **Eliminate per-frame `GaussianBlur` on full `1080×1920` layers:**
   - Pre-bake title header overlays cached by `(clock_min, alpha_q)`.
   - Pre-bake volumetric light beams, amber streetlight cones, lamp halos, radial ground pools, and storm mist sprites once in `_init_assets()`, and cache resized copies by quantized dimensions.
   - Blur runner glow/aura & wet-asphalt reflection inside a tiny **1/3-resolution local bounding box** (prevents joint-circle double-alpha dots from stepped shells while staying fast).
4. **Always encode explicit color tags:** `-colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -tag:v avc1 -movflags +faststart`.

## Sound Design & Mastering (`ElevenLabs` Preferred, Offline Fallback Ready)
- **Preferred:** ElevenLabs Sound Effects (`eleven_text_to_sound_v2`) & Music API using `ELEVENLABS_API_KEY` from `.env` (never hardcode keys).
- **Offline Fallback (`build_sound_design.py`):** 48 kHz stereo NumPy/SciPy synthesis driven directly by `scene_plan.py` (`get_rain_intensity`, `get_stride_phase`, `get_lightning_flash`, `SPEECH_BUBBLES`).
- **Mastering Targets:**
  - **Two-pass `loudnorm` (`linear=true`)** — never single-pass (prevents downward peak drift that makes the climax quieter than the intro!).
  - Integrated **`-14.0 LUFS (±1.0 LU)`**, healthy **`LRA 5–9 LU`**, true peak **`≤ -1.5 dBTP`**, `0` clipped samples.
  - **Peak Progression Rule:** Climax breakthrough must be the **loudest RMS & peak moment** of the entire video.
  - **Mono-Safe Stereo Correlation:** Keep `+0.35 to +0.85` (Mid/Side blend ~50% side on rain/reverb) so phone speakers hit punchy without phase cancellation.
  - **Cue Lift Check:** Verify every key hit (`starter`, `surge`, `thunder`, `breakthrough`, `summary bar`) produces a clear positive RMS lift over pre-cue ambience.

## Mandatory QA & Dual-File Delivery
1. **Stage 1 Keyframes:** Render & visually inspect ≥5 keyframes (`opening`, `early`, `setback`, `climax`, `ending`). Fix overlaps, label-color sync, clipped badges (fade badges cleanly before reaching screen edges!), and prop clearances before full render.
2. **Stage 2 Motion Check:** Inspect contact-sheet strips covering stride phase, transitions, and breakthrough impact.
3. **Stage 3 Final Audit:** Run `ffprobe`, full FFmpeg decode (`-v error -f null -`), `blackdetect`/`freezedetect`, `ebur128`, per-segment RMS/peak curve, stereo correlation, cue lifts, and inspect extracted MP4 frames directly.
4. **Deliverables:** Always ship **both** final MP4 (silent master + sound-designed version when audio is requested) **and** complete reproducible ZIP bundle (`README.txt`, beat-drop timestamps, scene timing, Python source). Never claim a check passed without running and inspecting it.
