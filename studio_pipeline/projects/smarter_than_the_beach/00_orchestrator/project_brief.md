# Production Brief — `STB-002`: *"How Beach Sand Becomes Your Phone's Brain"*

- **Project ID:** `STB-002` (continuation & full production of `STB-001` 5s style-test hook)
- **Style Codename:** `Crisp Toon-3D Explainer` (`Spare Earths` reference grammar: `zs3km4CbM-A`, `iVI0OVmQGSQ`, `UveC8CrYQfc`)
- **Format:** Vertical `9:16` (`1080×1920`), `H.264 (avc1)`, `yuv420p`, `bt709 / tv`, `AAC 48 kHz stereo`, **`-14.0 LUFS (±1.0)`**, **`≤ -1.0 dBTP`**
- **Target Duration:** `~52–58 seconds` (locked dynamically to actual ElevenLabs VO word timings — zero stretching/clipping!)
- **Production Route:** **Route A (Deterministic Three.js 2-step cel-shaded 3D + smooth-normal `#15171C` ink outlines + 2D vector hybrid callouts/captions/comic VFX)** via Playwright Chromium SwiftShader → FFmpeg.
- **Explicit User Style Override (`v2 Scale Lock`):**
  > *"the things in the video appear a little too large. just reduce the size a little more."*
  - Pull ALL cameras back **~25–30%** compared to `STB-001` v1 hook.
  - Keep hero props/characters inside **38%–56% frame width** (ample sky, ground, diorama props, and negative space — matching real `Spare Earths` wide-diorama framing).
  - Reduce **CALLOUT** font size from `76px` → **`58px`** (`14px` stroke), **CAPTION** font size from `74px` → **`58px`** (`14px` stroke), and **leader shafts** from `14px/6px` → **`10px/4.5px`**.
  - Reduce **3D ink outline thickness** by ~20% (`0.018–0.024` world units) for sleeker, crisper silhouettes at smaller diorama scale.
- **Team Assignment (`studio_pipeline/` enhanced with `.agents/skills/*`):**
  - `00_orchestrator` (`orchestrator_agent` + `production-orchestration`, `animation-director`)
  - `01_script` (`script_agent` + `retention-storytelling`)
  - `02_character_design` (`char_design_agent` + `character-and-environment-design`, `visual-style-replication`)
  - `07_environment` (`env_agent` + `character-and-environment-design`, `visual-style-replication`)
  - `03_storyboard` (`storyboard_agent` + `cinematic-camera-direction`, `animation-scene-generation`)
  - `04_voiceover` (`vo_agent` + `voiceover-direction` — VO-First lock!)
  - `08_music` (`music_agent` + `cinematic-sound-design`)
  - `05_sound_effects` (`sfx_agent` + `cinematic-sound-design`)
  - `09_video_generation` (`video_gen_agent` + `threejs-*`, `blender-production` recipe adapted to WebGL)
  - `10_lipsync_vfx_cleanup` (`lipsync_vfx_agent` + `visual-style-replication` — 2D comic VFX layer)
  - `11_editor_assembly` (`editor_agent` + `editing-and-pacing`)
  - `12_consistency_librarian` (`consistency_agent` — `CHK-01`, `CHK-02`, `CHK-03`)
  - `06_qa_reports` (`qa_director_agent` + `animation-quality-assurance`)
