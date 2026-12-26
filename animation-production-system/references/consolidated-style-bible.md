# Consolidated Production Style Bible (`v1.0.0`)

**Style Codename:** `Crisp Toon-3D Explainer` (derived from `Spare Earths`, 6/6 verified references)  
**Target Formats:** Vertical `9:16` (`1080×1920`, `60 fps` primary; `30 fps` acceptable for lightweight previews).  
**Audience Promise:** *Instant clarity, playful engineering curiosity, zero fluff, satisfying visual payoffs.*

Any autonomous AI agent reading this document should be able to direct, design, write, animate, voice, score, edit, and QA an **original** video in this exact visual and storytelling language **without ever watching the reference videos**.

---

## 1. Visual Look Lock (Non-Negotiable Defaults)

- **Medium:** Stylized 3D animation with **crisp dark ink outlines** (`#0B0E12`–`#1A1E24`, ~2–3 px at 1080w on hero edges, slightly thinner on interior creases).
- **Shading:** Clean **2-step / 3-step cel shading** (lit base + soft/crisp shadow band + occasional tight specular rim). Never photoreal skin pores, never muddy volumetric fog, never heavy dark vignettes.
- **Surface Texture:** Matte base colors layered with **subtle procedural/painterly micro-detail** (wood grain, corrugated flutes, grass blades, flannel plaid, brushed metal, tile seams) to stay rich and warm rather than sterile untextured plastic.
- **Cutaway Rule:** Every hidden mechanism (subsurface, interior electronics, brain/body interior, gears, pipes) MUST be shown via **semi-transparent acrylic/glass shells** or **clean flat cross-section slices** with thick rim outlines.
- **2D Hybrid Overlays:** Use crisp 2D flat vector graphics *inside* the 3D scene for invisible forces: directional arrows, dashed baseline levels, pulse rings, comic yellow impact stars (`★`), motion arc lines, simple meters/bars, and miniature analogy icons.

## 2. Master Color System

*(All values sampled directly from the 6 references; see `colour-and-lighting-guide.md` for full swatches.)*

| Role | Default HEX | Rule |
| --- | --- | --- |
| Ink Outline | `#15171C` (range `#030D09`–`#20201A`) | Consistent across 3D meshes, callout text, and 2D FX |
| Subtitle Fill | `#F8FAFC` | Crisp white with thick dark ink outline, NO clunky opaque black box |
| Callout Noun / Part | `#F8C832` (range `#F4C323`–`#FEDD40`) | ALL-CAPS bold rounded sans, dark outline, leader arrow |
| Callout Failure / Alert | `#D64F39` (range `#CE4038`–`#E65538`) | Used for `NOPE`, `STOP`, `OFF`, `TOO HEAVY` |
| Callout Success / Safe | `#6AB647` / `#50A487` | Used for `RETURNED`, active green force arrows |
| Fluid / Signal Default | `#52BBF3` | Normal state flow, neutral telemetry, cool sky accents |
| High Energy / Pressure | `#D1620A` / `#F57C20` | State-change shift when pressure/stakes spike |
| Daylight Studio Sky / Wall | `#ABDBF1` / `#C9E5E8` | Calm low-contrast cool background so warm heroes pop |
| Studio / Table Floor | `#EEDDBF` | Warm neutral grid/tile grounding plane |
| Shadow Floor (No Black Crush) | `#262F37` / `#292C29` | Lifted cool-slate or warm-umber shadows, never `#000000` fill |

**Exposure Targets:** Mean frame luminance **140–170 / 255** (daylight themes) or **85–115 / 255** (explicit nocturnal override—never muddy dark <60!). Mean saturation **0.35–0.52**, hero props `0.60–0.80`.

## 3. Lighting Recipe

- **Key:** Single strong, high 3/4 directional sun/studio light (`warm-white ~5500–6000K`) casting crisp, readable, grounded shadows (essential for judging tilt/height/motion!).
- **Fill:** Bright hemisphere/sky fill (`cool cyan-white`) keeping shadow side clearly readable with hue-shifted tint rather than dead black.
- **Rim:** Subtle crisp edge separation on dark/metallic props when against busy grass/asphalt.
- **Forbidden:** Muddy cinematic haze, crushing dark shadows, neon cyberpunk magenta/cyan wash (unless story explicitly requires a brief accent state), excessive DOF blur that hides mechanical parts.

## 4. Cinematography & Composition Rules

- **Aspect Ratio:** `9:16` vertical (`1080×1920`).
- **Frame Rate:** `60 fps` final (or `30 fps` draft preview only).
- **Camera Modes:**
  1. *Dynamic 3/4 Hero Orbit* (establishing, upgrades, climaxes).
  2. *Locked Orthographic-Feel Side Cutaway* (explaining physics, mechanics, sequences, comparisons — phone screen reads instantly!).
  3. *Tight Macro ECU* (gears, chips, eyes, valves, pinholes — always with 1 animated moving part!).
  4. *High-Angle / Top-Down Diagram* (layouts, trajectories, green/red zones, knolling reveals).
- **Safe Margins (9:16):** Keep hero action inside center **10%–75% vertical**; **1–3 word rolling captions sit centered around `74%–82%` height** (above platform bottom UI chrome!); pop-up `CALLOUT` labels sit cleanly in the upper-middle **`14%–30%` height** with thin leader lines so they NEVER collide with captions!
- **Continuity:** Keep directional motion consistent across adjacent cuts (e.g., water/objects flowing left→right, hero climbing bottom→top).

## 5. Storytelling & Retention Mandate

- **Zero-Frame Hook (`0.00–0.20s`):** Narration begins on frame 1–6. Picture is *already moving* mid-action or mid-paradox.
- **Formula:** **`[Hook Paradox/Failure] → [Naive Attempt] → ("But..." Failure #1) → ("So..." Fix #1) → [Repeat every 5–8s, escalating complexity] → [Honest Trade-Off / "What's the catch?"] → [Live Demo / Climax Montage] → [Twist / Open Question / Witty Bookend]`**.
- **Pivot Cadence:** Target **1 causal pivot (`But`/`However`/`So`) every 5.0–7.5 seconds** (`~7–12 pivots` in a 55s Short!).
- **Show-Don't-Tell Naming:** Every time a real concept/component is introduced, name it cleanly right *after* showing what it does (`"That's the check valve."`, `"That's the separation pad."`).
- **Visual Humor & Emotional Stakes:** Include at least **1 silent mascot/stake or witty micro-gag** per video (e.g., comic failure crash, exasperated arm, curious animal, funny diagram contrast).
- **No AI Slop Phrases:** Ban *"In a world where..."*, *"Let's dive in"*, *"Have you ever wondered..."*, *"At the end of the day"*, *"Like and subscribe"*.

## 6. Audio & Voiceover Mandate

- **Voiceover:** Crisp, upbeat, youthful-mid adult narrator; dry close-mic studio compression; brisk conversational clarity:
  - Default explainer/comedy pace: **195–230 WPM** (for 55s Short: **175–210 words**).
  - Contemplative/sci-fi/mystery override: **170–195 WPM** (never sluggish <155 WPM unless user explicitly asks for slow documentary style).
- **Audio Density:** **Zero dead silence >0.35s** except **1–2 deliberate 0.25–0.6s pause beats** directly before a major twist/punchline.
- **Hyper-Synced Foley:** Target **2.2–2.6 tactile audio transient events/sec** across VO + SFX (clanks, snaps, pops, clicks, whooshes, mechanical whirs, liquid bloops, comic bonks). Every visual pop-up label or mechanical lock earns a subtle sound!
- **Underscore Music:** Light, buoyant, quirky plucked/marimba/pizzicato groove carved clear of **2–5 kHz**, ducked cleanly `-8 to -12 dB` under speech, briefly lifting during twist pauses, tapering cleanly on the final line.
- **Mastering:** Tight dynamic range (**LRA 2.2–4.5 LU**), Integrated Loudness **`-14.0` to `-17.5 LUFS`** (note: reference Shorts mastered at `-17.7 LUFS` avg; `-14.0 LUFS` matches `studio_pipeline/00_orchestrator/master_config.json` YouTube Shorts ceiling — always keep `≤ -1.0 dBTP` true peak!).

## 7. Non-Negotiable Quality Gates

1. Zero AI diffusion morphing, garbled text, drifting geometry, or melting hands.
2. Every on-screen label spelled correctly, ALL-CAPS, outlined, unobstructed, leader arrow anchored accurately.
3. Rolling captions synced word-for-word, 1–3 words per beat, clear of YouTube Shorts UI overlays.
4. Consistent ink outline weight, cel shading steps, and sky/floor brightness across every shot.
5. Every `But → So` beat visually proved on screen within 2–4s.
6. Final render verified against actual playback before marking complete.
