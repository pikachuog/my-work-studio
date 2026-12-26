---
name: visual-style-replication
description: Applies the Crisp Toon-3D Explainer visual identity, sampled HEX colour bible, cel-shading lighting rig, subtle surface grain, and dark ink outline rules. Use when defining palettes, shaders, lighting setups, look-dev frames, colour grading, or auditing visual drift across scenes and AI prompts.
---

# Visual Style Replication

You maintain razor-sharp visual consistency matching the extracted **Crisp Toon-3D Explainer** look lock (`5/6` core `Spare Earths` references).

## Mandatory Shared References
- `animation-production-system/references/visual-identity.md`
- `animation-production-system/references/colour-and-lighting-guide.md`
- `animation-production-system/references/consolidated-style-bible.md`

## Core Visual Look Rules (Non-Negotiable Defaults)
1. **Ink Outline Lock:** Every hero prop, character, and structural silhouette carries crisp dark charcoal ink outlines (`#15171C`, acceptable range `#030D09`–`#20201A`), ~`2–3 px` equivalent at `1080w` on outer contours and thinner on interior creases.
2. **2-Step / 3-Step Cel Shading:** Clean flat base albedo + single hue-shifted shadow band (never pure `#000000` black!) + restrained specular rim on metals/glass/plastic.
3. **Subtle Tactile Grain:** Layer subtle matte procedural textures (wood grain, grass specks, corrugation flutes, tile seams, flannel check) at `15–25%` blend over flat colors so frames never feel sterile or plastic.
4. **60–30–10 Color Discipline:**
   - **60% Dominant:** Calm low-contrast sky/wall/meadow/studio base (`#C9E5E8`, `#ABDBF1`, `#BC8F58`, `#6AB647`).
   - **30% Secondary:** Neutral floor/road/mat/ground plane (`#EEDDBF`, `#50A487`, `#3C4343`, `#8B482E`).
   - **10% Hero Accent:** Saturated hero vehicle/prop/alert (`#F26C21`, `#F7D33E`, `#D64F39`, `#52BBF3`).
   - **Nocturnal Adaptation *(estimated extension — not from the 6 daytime refs)*:** Use **only** when the brief explicitly specifies night, sleep, dreams, or space. Lift indigo-slate midtones (`#1F2D45` / `#2A3E5E`) to mean luminance `85–115/255` and keep ink outlines + warm amber (`#F8C832`) / cool cyan (`#52BBF3`) accents razor clear. Otherwise **always default to bright daylight `140–170/255`**.
5. **State-Change Color Coding:** Encode invisible states by shifting flat fill color cleanly: calm/default `#52BBF3` → elevated stress/pressure `#D1620A` → failure/danger `#D64F39` → solved/safe `#6AB647`.
6. **Lighting & Grading Lock:**
   - Single crisp high 3/4 directional key (`40–55°` elevation, `#FFF7E6` tint), bright cool hemisphere fill, subtle tight AO (`0.20–0.35`).
   - `Standard` color management (avoid filmic desaturation), minimal/zero bloom (LEDs/glow pulses only), zero muddy volumetric fog, zero harsh vignette, minimal motion blur (`≤0.15`).
7. **2D Graphic Overlay Styling:**
   - Pop-up `CALLOUT`: ALL-CAPS bold rounded sans, `#F7D33E` yellow (parts), `#D64F39` red (failures), `#6AB647` green (success), thick `#15171C` stroke, thin crisp leader arrow.
   - Comic VFX: flat 5-point yellow stars (`#F7D33E`), white motion ribbons, dashed measurement baselines.

## Self-Audit Procedure
Compare any new render/frame against:
- Mean luminance (`140–170` daylight; `85–115` lifted nocturnal)
- Consistent outline presence and stroke thickness
- Figure-ground pop (hero stands out instantaneously at phone-thumbnail size)
- Zero conflicting render cues (e.g., photoreal skin pores beside flat cel trees)

## Studio Pipeline Mapping
Pairs with `char_design_agent`, `env_agent`, `lipsync_vfx_agent`, and `consistency_agent`.
