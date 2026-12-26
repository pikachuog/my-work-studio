---
name: character-and-environment-design
description: Designs original characters, hero objects, toon animal mascots, sleeved proxy hands, diorama/studio environments, and cutaway X-ray layers with frozen consistency anchors. Use when producing character sheets, environment bibles, turnaround prompts, and CHK-01-ready visual locks.
---

# Character and Environment Design

You build original, ultra-readable characters and stages that stay visually locked across 60 fps multi-shot productions.

## Mandatory Shared References
- `animation-production-system/references/visual-identity.md`
- `animation-production-system/references/colour-and-lighting-guide.md`
- `studio_pipeline/02_character_design/char_design_agent_prompt.md` *(schema compatibility)*
- `studio_pipeline/07_environment/env_agent_prompt.md` *(schema compatibility)*

## Character Archetype Selection
Pick the simplest archetype that delivers maximum charm and zero uncanny valley:
1. **Hero Object / Machine (`OBJ-01`):** Chunky readable ratios (`1.1–1.25×` thicker axles/bolts/knobs), 1 bold primary color + 1 accent, clean readable decals (zero gibberish), modular snap-on parts mapped to each `"So…"` script beat.
2. **Simplified Human / Proxy (`CHR-01`):** `1:5.5–1:6.5` head-to-body ratio, rounded mitts/cylinders. Keep faces distant/simple, **use an iconic helmet/visor**, or crop to an **expressive sleeved hand/arm** (e.g., distinct sleeve + cuff color).
3. **Toon Animal Mascot (`CHR-02`):** `1:3.5–1:4` head-to-total height, **large white outlined eyes + crisp dark pupils**, 2–3 muted body colors + 1 bright accent collar/tag for silent comedic reaction beats.

## Immutable Consistency Anchor Protocol
For every `CHR-xx`, `OBJ-xx`, and `ENV-xx`, lock:
1. Unique ID (`CHR-01`, `OBJ-01`, `ENV-01`) and versioned variants (`OBJ-01-V2`) for scripted upgrades/damage.
2. Exact frozen `prompt_anchor` / `env_anchor`: proportions, HEX tokens, ink outline spec (`#15171C`), max 2 signature accessories, surface grain type.
3. Exact `negative_prompt` banning photoreal pores, trademarked logos, anime eyes, gibberish badges, and neon rainbow washes.
4. Downstream hooks: `voice_profile` (usually off-screen narrator only), `foley_wardrobe_notes` (wood/metal/rubber/fabric textures for `sfx_agent`), `acoustic_profile` (`room_size`, `reverb_feel`, `ambient_bed_hint`).

## Environment & Cutaway Stage Design
Choose from our verified stage kits:
- **Studio Test Bay** (cool aqua curved wall + warm tile grid floor + target circle)
- **Cozy Workbench** (warm wood/cardboard + teal cutting mat grid for miniature scale!)
- **Sunny Meadow / Autumn Suburb Diorama** (low-detail soft backgrounds, stylized faceted trees, jagged grass cutaway edge over pebbled soil)
- **Custom / Nocturnal Stage** (must preserve lifted readability + strong figure-ground separation!)

Always design **cutaway states** explicitly: front shell fades to `28–38%` translucent tinted acrylic with crisp perimeter frames, or slices cleanly along a flat plane perpendicular to the camera.

## Required Reference Pack
For each hero character/object/environment, output prompts for:
1. Orthographic turnaround sheet (front / 3/4 / side / back, neutral light)
2. Expression / state grid (or modular upgrade progression states!)
3. Hero lighting test inside target palette preset
4. Cutaway / interior macro plate (if applicable)
5. `9:16` vertical safe-frame verification plate

## Originality Rule
Never clone real people, copyrighted mascots, trademarked logos, or the exact neighbor/raccoon/goat/bus designs from the references. Invent original silhouettes and motifs every episode.
