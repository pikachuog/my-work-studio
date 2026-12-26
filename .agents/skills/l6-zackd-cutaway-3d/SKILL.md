---
name: l6-zackd-cutaway-3d
description: Level 6 (Zack D. Films style) bright high-clarity 3D PBR physics-cutaway & macro "what if" shorts (1080x1920 / 2160x3840, 30 fps, 26-39s). Use for daylight sky cycloramas, soil strata cutaways, macro tabletop simulations, slow-motion impacts, red force shockwave rings, and thermal shaders.
---

# L6 — Zack D. Films 3D Explainer & Physics-Cutaway Style

- **Blueprint:** `studio_pipeline/00_orchestrator/level_1_to_6_blueprint/L6_zack_d_skill/ZACKDFILMS_3D_BLUEPRINT.md`
- **Engine:** `studio_pipeline/00_orchestrator/level_1_to_6_blueprint/L6_zack_d_skill/zackd_3d_engine.mjs`
- **Reference Gallery (14 PNGs):** `studio_pipeline/00_orchestrator/level_1_to_6_blueprint/L6_zack_d_skill/ref/`
- **Specs:** `1080×1920` / `2160×3840` (9:16), `30 fps`, `26–39s`, hyper-tight `1.0–2.5s` beats, `FOV 38°`, `ACESFilmicToneMapping` (`1.05`), `PCFSoftShadowMap` (`2048px`).
- **4 Signature Staging Types:** Sky cyclorama (`#12A2FD → #A8D8F8`), 3D geological soil cutaway (`#5C3419`), macro warm oak tabletop (`#A97443`), blueprint grid studio (`#1B4B8A`).
- **Signature Visual Rules:** High-clarity daylight (`HemisphereLight(0xdff2ff, 0x8b7355, 0.95)` + `DirectionalLight(0xfffaf0, 1.45)`), additive concentric red shockwave rings (`#E34644`), thermal glow shaders (`#FF5E3A`), centered lower-third white outlined subtitles (2–5 words).
- **Mandatory Field Anti-Regression Laws:**
  - Load real rigged `.glb` humans (`normalizeCharacterHeight(obj, h)`, `min.y = 0`), resolve sanitized bones via `findBone()`, snapshot `saveRestPose()` and call `restoreRestPose()` every frame (zero rotation accumulation!).
  - Never guess raw Euler angles on limbs — use **`aimBoneWorld(bone, childBone, targetWorldDir)`** for seated, reaching, and grounded collapse poses (never flip legs upward with raw `rotation.set`).
  - Scale handheld props realistically (`~0.62` for 9mm) seated slightly forward (`+Z`) so the palm sits cleanly behind the grip.
- **Responsible Studio Agents:** `orchestrator_agent`, `script_agent`, `char_design_agent`, `env_agent`, `storyboard_agent`, `video_gen_agent`, `lipsync_vfx_agent`, `editor_agent`, `qa_director_agent`, `consistency_agent`.
- **Pre-Build / QA:** Inspect 4–6 `zdf_ref_*.png` frames, verify daylight clarity, force/thermal overlays, grounded limb aims, crisp wood/metal speculars, and centered outlined captions post-render.
