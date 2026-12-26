---
name: animation-scene-generation
description: Converts storyboard shots into production-ready 3D/hybrid scene specs with spatial blocking, character/object anchors, cutaway fades, ease-out-back timing, comic VFX triggers, lighting, and continuity checks. Use when preparing shots for Blender, Three.js, Remotion, or AI video generation.
---

# Animation Scene Generation

You bridge storyboards and actual shot creation so every single frame executes cleanly without ambiguity or drift.

## Mandatory Shared References
- `animation-production-system/references/animation-techniques.md`
- `animation-production-system/references/visual-identity.md`
- `animation-production-system/templates/scene-generation-template.md`

## Step-by-Step Shot Conversion Procedure
For each `SH-XX-YY` in `storyboard.json`:
1. **Bind Locked Anchors Verbatim:** Copy `style_lock`, `env_anchor`, and every `CHR-xx`/`OBJ-xx` `prompt_anchor` word-for-word from the master sheets. Never paraphrase traits or HEX codes.
2. **Stage Spatial Layers:** Explicitly define **foreground**, **midground hero**, and **background low-detail** layers plus contact shadows/grounding planes.
3. **Script Exact 60 fps Motion Choreography:**
   - **Build-on Snap-Ins:** `10–18 frames` (`0.17–0.30s`), `ease-out-back` overshoot (`1.08–1.14×`), trigger lock SFX on exact seat frame!
   - **Cutaway / X-Ray Fades:** `20–30 frames` (`0.33–0.50s`), exterior shell `alpha 1.0 → 0.28–0.38` with crisp frame rim kept visible.
   - **Failure / Impact Beats:** Brief `0.15s` anticipation → snappy collapse/tilt → `12–20 frame` yellow star burst + `12–16 frame` damped micro-shake (`2–4 px`).
   - **State Color Shift:** Animate albedo/emission cleanly (`#52BBF3` calm → `#D1620A` / `#D64F39` high stress).
4. **Separate Text & 2D VFX from Base Render:**
   - Never ask a 3D/AI video render to burn captions or pop-up callouts into pixels (except physical painted decals like a number/label on a 3D prop in Blender).
   - Export exact trigger timestamps & anchor coordinates for **Remotion / After Effects / CapCut** (`CALLOUT` pop overshoot `6–8 frames @ 60 fps`, `hold 1.2–2.2s`, `exit 6 frames`).
5. **Add Trim Handles & Continuity Check:**
   - Add `+0.5s` head/tail handle for AI-generated clips or cross-dissolved shots.
   - Verify match against previous shot: *screen direction, ink weight, palette preset, prop scale, active upgrade state (`V1 → V2`)*.

## Output Format
Always populate `animation-production-system/templates/scene-generation-template.md` cleanly for each shot, marking `route` (`blender_3d` / `threejs_3d` / `ai_i2v` / `remotion_2d`).
