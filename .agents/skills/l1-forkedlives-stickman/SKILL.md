---
name: l1-forkedlives-stickman
description: Level 1 (@forkedlives style) 2.5D/3D procedural stickman parallel-timeline comparison shorts (1080x1920, 60 fps, 14.5-16s). Use for multi-lane life-choice comparisons, parenting/habit compounding timelines, and emotional amber-orange payoff reveals.
---

# L1 — ForkedLives 2.5D/3D Stickman Style

- **Blueprint:** `studio_pipeline/00_orchestrator/level_1_to_6_blueprint/L1_stickman_skill/FORKEDLIVES_3D_STYLE_BLUEPRINT.md`
- **Engine:** `studio_pipeline/00_orchestrator/level_1_to_6_blueprint/L1_stickman_skill/stickman_engine.py`
- **Reference Gallery (13 PNGs):** `studio_pipeline/00_orchestrator/level_1_to_6_blueprint/L1_stickman_skill/ref/`
- **Specs:** `1080×1920` (9:16), `60 fps`, `14.5–16.0s`, orthographic or low-FOV (`15°–25°`).
- **Signature Visual Rules:**
  - OLED pitch-black void (`#030303`), 2-lane stacked or 1-to-3 cubic-Bezier diverging/converging tracks.
  - **2.5D depth separation:** near-side limbs `#FFFFFF` / `#F5881E`, far-side limbs dimmed `#6B7280` / `#9A4D0E` (45–55% luminance).
  - Age-keyframe scaling (`0.55× → 1.0×`), locked stance feet, planar floor reflections, lollipop milestone markers (`18`, `40`), coral failure counter `#E05A5A`.
  - **Act IV color inversion:** winning/resilient lane shifts to warm amber-orange (`#F5881E` / `#2A1605` wash) with 2-line poetic moral (white line 1 + amber line 2).
- **Responsible Studio Agents:** `orchestrator_agent`, `script_agent`, `char_design_agent`, `env_agent`, `storyboard_agent`, `video_gen_agent`, `lipsync_vfx_agent`, `editor_agent`, `qa_director_agent`, `consistency_agent`.
- **Pre-Build / QA:** Inspect 4–6 PNGs in `ref/` before coding, verify limb brightness separation, planar reflections, zero foot sliding, and Act IV amber inversion after render.
