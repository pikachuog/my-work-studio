---
name: l4-johnny-harris-map
description: Level 4 (Johnny Harris style) investigative geopolitical 3D/2.5D map storytelling (1080x1920, 24/30 fps). Use for borders, conflicts, airspace/ADIZ breaches, satellite-to-vector zoom-outs, 3D parabolic flight/network arcs, radar rings, and scale-ruler comparisons.
---

# L4 — Investigative Geopolitical 3D/2.5D Map Style

- **Blueprint:** `studio_pipeline/00_orchestrator/level_1_to_6_blueprint/L4_Johnny_Harris_map_skill/MAP_3D_STYLE_BLUEPRINT.md`
- **Engine:** `studio_pipeline/00_orchestrator/level_1_to_6_blueprint/L4_Johnny_Harris_map_skill/map_animation_engine.mjs`
- **Reference Gallery (14 PNGs):** `studio_pipeline/00_orchestrator/level_1_to_6_blueprint/L4_Johnny_Harris_map_skill/ref/`
- **Specs:** `1080×1920` (9:16), `24` (`23.976`) or `30 fps`, `1.5–2.5s` map beats, `15°–35°` 3D camera pitch.
- **4 Core Map Modes:**
  1. **Night Tactical:** Ocean `#070B11`/`#0E2849`, breach red `#98181A`, airspace cyan `#8EC5E8`.
  2. **Vintage Parchment:** Land `#D3B787`, sea `#A7A886`, white glow arcs `#FFF8E7`.
  3. **Geopolitical Vector:** NATO `#0D254D`, Russia `#321412`, Ukraine `#FACC15`, Chad `#15803D`, Sudan `#B91C1C`.
  4. **3D Satellite Scale:** Scale ruler bars (`4km`), footprint overlays (e.g., Pentagon), neon-green `#7CFF4F` night-vision markers.
- **Signature Visual Rules:** Strict Z-layering (base plane → polygon fills → elevated 3D Bezier `TubeGeometry` arcs with progressive `uProgress` draw-on → pulsing radar rings & splatter → black-boxed uppercase country labels & octagonal actor badges). Camera uses `easeInOutExpo` zoom-outs and smooth target tracking.
- **Responsible Studio Agents:** `orchestrator_agent`, `script_agent`, `env_agent`, `storyboard_agent`, `video_gen_agent`, `lipsync_vfx_agent`, `editor_agent`, `qa_director_agent`, `consistency_agent`.
- **Pre-Build / QA:** Inspect 4–6 `map_ref_*.png` frames matching the chosen mode; verify crisp country polygons, elevated 3D arcs, pulsing radar rings, black-boxed labels, scale bars, and `easeInOutExpo` zoom pitch post-render.
