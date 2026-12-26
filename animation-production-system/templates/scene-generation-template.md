# Scene Generation Specification Template

Converts one approved storyboard shot (`SH-XX-YY`) into a production-ready Blender, Three.js, or AI-video generation package with **zero continuity drift**.

## Shot Identity
- **Shot ID:** `SH-XX-YY` | **Duration:** `___s` (+`0.5s` trim handle if AI video) | **FPS:** `60`
- **Route:** `Route A (Blender/Three.js)` / `Route B (AI I2V)`
- **Scene Environment Anchor (`ENV-xx`, verbatim):**
- **Character / Object Anchor (`CHR-xx` / `OBJ-xx`, verbatim):**

## Spatial Staging & Action Blocking
- **Stage Layout (fg / mg / bg):**
- **Starting Pose (`t=0.0s`):**
- **Primary Action & Easing (`t=0.0s → end`):** *(e.g., `ease-out-back` snap-in @ `0.45s` over `14 frames`)*
- **Secondary Motion:** *(e.g., wobble, subtle idle bob, rotating gears, drifting particles)*
- **Prop / Cutaway Interaction:** *(exact object contact point, translucent wall fade timing)*
- **Facial / Emotional Read:** *(or silent mannequin/mascot posture)*

## Camera, Lighting & Look Lock
- **Camera Type / Focal Length:**
- **Camera Keyframes (Start → End):**
- **Key / Fill / Rim Lighting:**
- **Material & Color Tokens:** *(HEX values from `colour-and-lighting-guide.md`)*
- **Ink Outline Thickness:** *(e.g., `2.5 px` eq. @ 1080w, `#15171C`)*

## Prompt Block *(Populate for Route B / AI I2V or Concept Plate)*
- **Reference Images (Turnaround / Env Plate):**
- **Positive Prompt:**
  > `[STYLE LOCK] Stylized 3D cel-shaded animation with crisp dark charcoal ink outlines (#15171C), flat two-step toon shading, subtle matte procedural surface grain, bright clean daylight exposure, zero photorealism, zero filmic fog. [CAMERA] ... [ENV ANCHOR] ... [CHR/OBJ ANCHOR] ... [ONE CLEAR ACTION] ... [COMPOSITION] 9:16 vertical frame, clean breathing room in top 14–28% for post callouts and bottom 18% for captions. No rendered text, no labels, no logos, no watermarks.`
- **Negative Prompt:**
  > `photorealistic, skin pores, heavy DOF blur, muddy dark shadows, neon cyberpunk wash, gibberish text, baked subtitles, watermarks, morphing geometry, flickering outlines, extra fingers, distorted wheels/gears, anime eyes, messy sketch lines`

## Post-Overlay Sync Notes (NEVER bake text into AI clips!)
- **Callout Label(s) + Exact Trigger Time:**
- **2D Comic VFX + Exact Trigger Time:**
- **Continuity Check vs Previous Shot (`SH-prev`):** `[ ] Direction  [ ] Outline  [ ] Palette  [ ] Scale`
