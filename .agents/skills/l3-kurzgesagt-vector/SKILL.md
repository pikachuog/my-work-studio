---
name: l3-kurzgesagt-vector
description: Level 3 (Kurzgesagt style) outline-free flat-vector & vibrant multi-stop gradient 2.5D/3D science explainers (1080x1920, 60 fps, 54-60s). Use for cosmology, biology, hypothetical physics, scale comparisons, cellular X-rays, and pill-shaped HUD infographics.
---

# L3 — Kurzgesagt Flat-Vector & Geometric-Gradient Style

- **Blueprint:** `studio_pipeline/00_orchestrator/level_1_to_6_blueprint/L3_kurzgesagt_skill/KURZGESAGT_STYLE_BLUEPRINT.md`
- **Engine:** `studio_pipeline/00_orchestrator/level_1_to_6_blueprint/L3_kurzgesagt_skill/kurzgesagt_engine.mjs`
- **Reference Gallery (14 PNGs):** `studio_pipeline/00_orchestrator/level_1_to_6_blueprint/L3_kurzgesagt_skill/ref/`
- **Specs:** `1080×1920` (9:16), `60 fps` (or `30 fps`), ultra-fluid vector interpolation (zero stop-motion jitter), `54–60s`, `1.5–3.0s` beats.
- **Signature Visual Rules:**
  - **Zero black outlines on characters** — define form purely through contrasting flat fills + 2-tone cel shading + diagonal white glass/skin specular bands (`opacity: 0.25`).
  - Palette: Deep Space `#0F0253`/`#110320`, Sky/Cyan `#6FC2E6`/`#0AFCD7`, Electric Blue `#029CFF`, Bird Magenta/Purple `#F41C78`/`#610885`, Neon Green `#7CFF4F`, Amber `#F59E0B`/`#FF9800`.
  - Narrative arc: Existential hook → `Option 1` vs `Option 2` comparison → planetary/human-to-atomic scale zoom → starburst/radial-arrow consequence → philosophical closing twist.
  - Camera: `easeOutQuint` / `easeOutBack` transitions; pill-shaped `tabular-nums` HUD counters + crisp dark-outlined lower-third subtitles.
- **Responsible Studio Agents:** `orchestrator_agent`, `script_agent`, `char_design_agent`, `env_agent`, `storyboard_agent`, `video_gen_agent`, `lipsync_vfx_agent`, `editor_agent`, `qa_director_agent`, `consistency_agent`.
- **Pre-Build / QA:** Inspect 4–6 `kg_ref_*.png` frames before building; verify zero black outlines, vibrant multi-stop gradients, crisp additive glows, and readable pill HUD counters post-render.
