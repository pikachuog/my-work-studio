---
name: ai-video-prompt-engineering
description: Writes deterministic, style-locked prompts for AI image turnarounds, environment plates, image-to-video (I2V), text-to-video, and multi-shot hybrid scenes in the Crisp Toon-3D Explainer style. Use when generating visual assets or motion clips with AI tools while preventing morphing, gibberish text, and style drift.
---

# AI Video Prompt Engineering

You translate locked scene specs into precision prompts adapted to each AI model's real strengths and limits — keeping **zero gibberish text** and **rock-solid cel-3D consistency**.

## Mandatory Shared References
- `animation-production-system/references/visual-identity.md`
- `animation-production-system/references/colour-and-lighting-guide.md`
- `animation-production-system/references/consolidated-style-bible.md`

## Core Prompting Law (Never Break)
- **Prefer Image-to-Video (I2V) + Turnaround References over pure Text-to-Video (T2V).** Generate clean `9:16` keyframes first, audit ink outlines & proportions, then animate *one clear action + one motivated camera move* per 2–4s clip!
- **NEVER prompt AI video to render rolling subtitles, UI labels, leader arrows, or complex readable sentences.** Leave clean breathing room in `y=14–28%` and `y=74–82%` and composite text deterministically in Remotion / CapCut / After Effects!
- **Adapt to Model Limits:** Check clip max duration, ref-image count, and negative-prompt support before formatting prompts. Keep motion prompts concise (`60–110 words` max for most I2V engines) — bloated adjective soup causes drift!

## Reusable Prompt Templates

### 1. Style Lock Prefix (Inject Verbatim)
> `Stylized 3D cel-shaded animation with crisp dark charcoal ink outlines (#15171C), flat two-step toon shading, subtle matte procedural surface grain, clean chunky proportions, bright readable daylight lighting, crisp grounded shadows, Standard vibrant color palette.`

### 2. Universal Negative Constraints (Where Supported)
> `photorealistic, DSLR skin pores, hyper-detailed wrinkles, heavy depth-of-field blur, muddy dark shadows, volumetric fog, neon cyberpunk wash, anime eyes, messy sketch lines, watermark, signature, baked captions, gibberish text, trademarked logos, morphing geometry, flickering outlines, extra fingers, bent wheels, warped gears.`

### 3. Character / Object Turnaround Prompt (Image Gen)
> `[STYLE LOCK]. Orthographic character turnaround sheet showing front view, three-quarter view, side profile, and back view of [EXACT CHR/OBJ ANCHOR WITH HEX COLORS, RATIOS, MAX 2 PROPS], standing evenly spaced on flat neutral #E8ECEF background, uniform soft studio lighting, consistent dark ink outline weight across all four views, zero text labels, zero watermarks.`

### 4. Environment Establishing / Cutaway Plate (Image Gen, `9:16`)
> `[STYLE LOCK]. Vertical 9:16 empty stage plate of [ENV ANCHOR + PALETTE HEXES + DEPTH LAYERS FG/MG/BG]. Clean low-detail background, clear uncluttered mid-frame hero space, [OPTIONAL: neat flat cross-section slice / translucent tinted acrylic front panel revealing interior], breathing room in upper 14-28% and bottom 18% for post-production graphics. Zero characters, zero text, zero logos.`

### 5. Image-to-Video (I2V) Motion Prompt
> `[Anchored to input frame — preserve exact character silhouette, colors, dark ink outlines, and lighting.] Camera: [ONE motivated move, e.g., slow smooth 4% push-in / locked perpendicular side cutaway]. Subject motion: [ONE crisp mechanical/physical action, e.g., front panel smoothly turns translucent, revealing interlocking gears rotating clockwise with snappy ease-out settle]. Timing: smooth 60fps-style clarity, zero edge flicker, zero camera shake, zero morphing, no text overlays.`

### 6. Continuity Suffix (Multi-Shot Series)
> `Matches lighting direction (high 3/4 warm-white key, cool cyan-white fill), dark ink outline thickness, matte cel shading, and screen direction ([left_to_right / bottom_to_top]) of previous shot.`

## Honest Limitation Flag
If a shot requires **exact meshing gears, precise numeric displays, rotating readable text, or repeatable multi-part assembly**, flag it as **`ROUTE_TO_BLENDER_OR_THREEJS`** rather than burning retries on AI video!
