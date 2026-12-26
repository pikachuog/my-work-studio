---
name: l2-vox-collage-3d
description: Level 2 (Vox style) tactile paper-collage & 2.5D documentary corkboard shorts (1080x1920, 24/30 fps, 26-55s). Use for investigative journalism, history, business, archival photos, masking tape, red pushpins/yarn, halftone cutouts, and newspaper fold-outs.
---

# L2 — Vox Paper Collage & 2.5D Corkboard Style

- **Blueprint:** `studio_pipeline/00_orchestrator/level_1_to_6_blueprint/L2_vox_skill/VOX_COLLAGE_3D_BLUEPRINT.md`
- **Engine:** `studio_pipeline/00_orchestrator/level_1_to_6_blueprint/L2_vox_skill/vox_collage_engine.mjs`
- **Reference Gallery (14 PNGs):** `studio_pipeline/00_orchestrator/level_1_to_6_blueprint/L2_vox_skill/ref/`
- **Specs:** `1080×1920` (9:16), `24` or `30 fps` (optional `12 fps` stepped stop-motion wiggle on cutouts while keeping camera pans smooth), `26–55s`, `1.8–3.0s` beats.
- **Signature Visual Rules:**
  - Strict Z-layering (`FOV 28°–32°`): paper/parchment/desk backdrop (`#DDCFBC` / `#BDAE99` / `#E7E2DF`) → geometric coral/sage circles (`#E88B80`/`#A9D48D`) → maps/voter rolls/newspapers → halftone B&W cutouts with white die-cut borders + soft drop shadows → translucent masking tape (`#E6DCC5`) → 3D red pushpins & taut yarn splines (`#AE2923`/`#D1322B`) → kinetic condensed display titles & rubber stamps.
  - Entrances use `easeOutBack` spring overshoot (`150–280ms`); optional `#A0FB00` active karaoke caption highlight.
  - Modular separation: keep `hero + props + backdrop` strictly independent layers.
- **Responsible Studio Agents:** `orchestrator_agent`, `script_agent`, `env_agent`, `storyboard_agent`, `video_gen_agent`, `lipsync_vfx_agent`, `editor_agent`, `qa_director_agent`, `consistency_agent`.
- **Pre-Build / QA:** Inspect 4–6 `yt_ref_*.png` frames before building; verify paper grain, white die-cut cutout borders, crisp halftone dots, soft contact shadows, and `easeOutBack` stamp timing post-render.
