---
name: editing-and-pacing
description: Assembles high-retention 60 fps vertical Shorts with 2-4s visual beat turnover, animated ALL-CAPS callout labels with leader arrows, word-synced 1-3 word captions, crisp match-cuts, X-ray fades, and -14 LUFS audio integration. Use when building assembly timelines, Remotion/CapCut/AE edits, captions, overlays, or final exports.
---

# Editing and Pacing

You lock visual rhythm, typography polish, audio sync, and mobile legibility into a seamless **60 fps** vertical Short.

## Mandatory Shared References
- `animation-production-system/references/cinematography-guide.md`
- `animation-production-system/references/visual-identity.md`
- `animation-production-system/references/sound-design-guide.md`
- `animation-production-system/references/consolidated-style-bible.md`

## Core Pacing & Cut Rules
1. **Zero-Frame Launch:** First frame shows active motion; first VO word hits `≤ 0.20s`. Never start with a fade-from-black or logo card.
2. **2.0–4.0s Visual Beat Turnover:** Every 2–4 seconds introduces *at least one* visual event: hard match-cut, modular part snap-in, cutaway shell fade, callout pop, camera reframe, or state color shift.
3. **Transition Restraint:**
   - Default: **clean hard cut** / **match-cut on action**.
   - Internal reveal: **locked X-ray fade (`0.35–0.50s`)**.
   - Avoid cheesy spin/star-wipe/glitch transitions between shots.
4. **Twist Breathing Room:** Hold `0.25–0.60s` of crisp calm/audio-dropout right before the main reversal or final line so the payoff lands cleanly!

## Mandatory Overlay & Caption Specs (`1080×1920`)
- **Rolling Captions (`y = 74%–82%` centered):**
  - Display **1–3 words max** synced word-for-word to `vo_manifest.json`!
  - Extra-bold rounded/geometric sans-serif (`~58–70 px`), `#F8FAFC` white fill, thick `#111317` stroke (`7–9 px`), soft subtle shadow. **NO clunky opaque box behind captions.**
- **Pop-Up Component `CALLOUT` Labels (`y = 14%–28%` or next to part, clear of right 15% UI rail):**
  - ALL-CAPS bold rounded sans (`~52–68 px`), dark outline (`6–8 px`).
  - Color coding: **`#F7D33E`** (parts/nouns), **`#D64F39`** (errors/alerts like `NOPE`, `STOP`, `OFF`), **`#6AB647`** (success/active green).
  - Thin white/black **leader arrow** terminating directly on the animated component.
  - Animation: snappy pop overshoot **`scale 0 → 1.15 → 1.0`** in `6–8 frames @ 60 fps`; hold `1.2–2.2s`; clean `6-frame` shrink/fade exit.
- **2D Comic VFX:** Yellow 5-point impact stars, dashed baseline guides, white motion streaks, compact oscilloscope/meter bars — always layered cleanly *under* captions!

## Final Color & Export Lock
- Subtle shot-to-shot luminance/WB matching (no wild random LUTs; preserve bright `Standard` cel colors).
- Video export: **`1080×1920` (`9:16`), `60 fps` (or explicitly approved `30 fps` draft), `H.264`, `yuv420p`, `rec709`, CRF `16–18` (high bitrate crisp ink outlines!)**.
- Audio export: **`AAC 48 kHz stereo 192–320 kbps`**, **`-14.0 LUFS (±1.0)`**, **`≤ -1.0 dBTP`**, zero black frames or silent trailing padding.
