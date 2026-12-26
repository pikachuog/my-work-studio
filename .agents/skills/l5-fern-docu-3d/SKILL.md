---
name: l5-fern-docu-3d
description: Level 5 (Fern style) cinematic 3D PBR documentary & crime-scene reconstruction (1920x818/1920x960 or 1080x1920, 25 fps). Use for white-clay architectural reconstructions, faceless bald mannequins in dual-gel lighting, volumetric gobo dioramas, and macro hand/hardware close-ups.
---

# L5 — Fern Cinematic 3D Documentary Reconstruction Style

- **Blueprint:** `studio_pipeline/00_orchestrator/level_1_to_6_blueprint/L5_fern_skill/DOCU_3D_RECONSTRUCTION_BLUEPRINT.md`
- **Engine:** `studio_pipeline/00_orchestrator/level_1_to_6_blueprint/L5_fern_skill/docu_3d_engine.mjs`
- **Reference Gallery (14 PNGs):** `studio_pipeline/00_orchestrator/level_1_to_6_blueprint/L5_fern_skill/ref/`
- **Specs:** `1920×818` (`2.35:1`), `1920×960` (`2.0:1`), or `1080×1920` (`9:16`), `25 fps`, PBR `ACESFilmicToneMapping` (`1.05`), `PCFSoftShadowMap` (`2048px`), `BokehPass` shallow DOF, telephoto `38–85mm` (`FOV 25°–38°`).
- **3 Sub-Modes:** (1) White-Clay Architectural (`#E9E4E6` + selective `#D93829` red actor), (2) Faceless Mannequin Noir (ceramic-white bald `Xbot.glb` + dual cyan/amber-red gel rim), (3) Volumetric Spotlight & Gobo Diorama (`#0B0605` void).
- **Mandatory Field Production Laws:**
  - Call `mixer.setTime(0)` + `updateMatrixWorld(true)` **before** measuring `Box3` and scaling (prevents `0.01` Mixamo scale vanish).
  - Query GLTF sanitized bone names without colons (`mixamorigHead`, `mixamorigSpine2`, `mixamorigRightHandIndex1`).
  - Translate walking characters along facing vector matching clip stride (`~1.0–1.25 m/s`).
  - Apply uniforms via `applyUniformVertexColors()` (zero clipping cylinders); bone-lock hats to `mixamorigHead` (`×100` scale if inside `0.01` armature).
  - Call `mixer.stopAllAction()` before manual bone posing; attach handheld props inside curled knuckle bones; keep surface-drawn lines fixed (`FIXED_LINE_X`).
  - Always call `scene.add(light.target)` for every `SpotLight`.
- **Responsible Studio Agents:** `orchestrator_agent`, `script_agent`, `char_design_agent`, `env_agent`, `storyboard_agent`, `video_gen_agent`, `lipsync_vfx_agent`, `editor_agent`, `qa_director_agent`, `consistency_agent`.
- **Pre-Build / QA:** Inspect 4–6 `d3d_ref_*.png` frames, render 3–4 timestamp pre-checks before full render, and verify zero intersections, bone-locked props, stride sync, and dual-gel rim lighting.
