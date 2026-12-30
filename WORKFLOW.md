# My Work Studio — Reusable Workflow Reference (`WORKFLOW.md`)

## Quick Start Prompts (Android Remote Agents)
- **New `Crisp Toon-3D Explainer` Short:**
  `"Create a 55-second animated Short about [topic] in the Spare Earths Crisp Toon-3D style using the studio pipeline."`
- **New `vs_comparison` Stickman Short:**
  `"Make a stickman VS comparison short."` *(Triggers interactive Step 2A: 5 topics → wait → Step 2B: 10 actions → wait.)*
- **Resume an existing project (`smarter_than_the_beach`, `PRJ-001`, `who_breaks_the_cage`, `day1_luxury_watch`):**
  Inspect that project's `00_orchestrator/master_config.json` (or `project_config.json` / `current_stage.txt`) and continue from the next `pending` stage.

## Agent-to-Skill Routing Matrix

| Agent | Folder | Primary `.agents/skills/*` |
| --- | --- | --- |
| `orchestrator_agent` | `00_orchestrator/` | `production-orchestration`, `animation-director` |
| `script_agent` | `01_script/` | `retention-storytelling` |
| `char_design_agent` | `02_character_design/` | `character-and-environment-design`, `visual-style-replication` |
| `env_agent` | `07_environment/` | `character-and-environment-design`, `visual-style-replication` |
| `storyboard_agent` | `03_storyboard/` | `cinematic-camera-direction`, `animation-scene-generation`, `editing-and-pacing`, `shot-director` |
| `vo_agent` | `04_voiceover/` | `voiceover-direction`, `elevenlabs`, `text-to-speech` |
| `music_agent` | `08_music/` | `cinematic-sound-design`, `music`, `lyria`, `acestep` |
| `sfx_agent` | `05_sound_effects/` | `cinematic-sound-design`, `sound-effects`, `elevenlabs` |
| `video_gen_agent` | `09_video_generation/` | `threejs-*`, `hyperframes*`, `remotion*`, `ai-video-prompt-engineering` |
| `blender_agent` *(Core 3D Lead)* | `09_video_generation/` | `blender-production`, `3d-asset-generation`, `animation-scene-generation`, `cinematic-camera-direction`, `shot-director` |
| `lipsync_vfx_agent` | `10_lipsync_vfx_cleanup/` | `visual-style-replication`, `animation-scene-generation` |
| `editor_agent` | `11_editor_assembly/` | `editing-and-pacing`, `ffmpeg`, `video-edit` |
| `consistency_agent` | `12_consistency_librarian/` | `visual-style-replication`, `animation-quality-assurance` |
| `qa_director_agent` | `06_qa_reports/` | `animation-quality-assurance`, `character-animation-qa` |
| `content_publishing_agent` *(cross-cut)* | `13_content_publishing/` | `content-publishing`, `retention-storytelling`, `watch`, `video-understand` |

*(Full 144+ skill mapping: [animation-production-system/references/transferred-skills-catalog.md](./animation-production-system/references/transferred-skills-catalog.md) · Video Style Library `VSL-01`–`VSL-13` index: [studio_pipeline/00_orchestrator/video_style_library_index.json](./studio_pipeline/00_orchestrator/video_style_library_index.json). **Style Precedence:** Whenever a `VSL-*` or `L1`–`L6` style is locked in Stage 0, its format, WPM, PBR/outline, caption, and sound rules override the default `Crisp Toon-3D` preset below.)*

## Recommended Production Route (Cloud / CPU Runners)
> **Audit-On-The-Go Policy (Always Active):** Run self-QA and fix defects immediately after *each* step below before advancing — do not wait for Step 5 to catch script, VO, layout, clipping, label, or audio bugs.

1. **VO-First Lock:** Script + fact-check → audit hook (`≤0.2s`), `But → So` cadence, and factual accuracy → generate ElevenLabs voiceover with word timings (`elevenlabs_client.py`) → pace pitch-safely to `195–225 WPM` with FFmpeg `atempo` → audit WPM, dead air, and twist pauses immediately.
2. **Design & Storyboard:** Lock palettes, `reduced_diorama_v2/v3` proportions (`30–50%` hero width), safe zones (`callout y=16–24%`, `caption y=79–81%`), and twist pauses (`0.3–0.6s`) → audit safe-zone collisions and style lock before coding scenes.
3. **Deterministic Three.js Render (`Route A`):** Preview every shot as JPEG contact sheets (`--preview`), visually audit every tile for framing, clipping, z-fighting, glass-outline bugs, luminance (`140–170/255`), and caption/callout overlaps, fix and re-verify previews, then render via parallel headless Chromium workers (`ThreadingTCPServer` + `mjpeg` pipe → FFmpeg `H.264 avc1`, `bt709 / tv`, `CRF 16`).
4. **5-Layer Sound Design:** Dry VO → peak-normalized trimmed SFX → low-pass-carved underscore (`<2.1 kHz`, ducked `-9 dB`, hard twist dropouts) → subtle ambience → UI micro-pops → **two-pass linear `loudnorm` (`-14.0 LUFS`, `≤ -1.0 dBTP`)** → audit loudness, clipping, and sync before muxing.
5. **Final QA:** `ffprobe`, `ebur128`, `silencedetect`, `blackdetect`, `freezedetect`, luminance (`140–170/255`), stereo correlation, and final visual contact-sheet check before marking `pass`.

## Notes on Large Media Files
Rendered `.mp4`, `.wav`, `.mp3`, `.zip`, `.glb`, `node_modules/`, and `.env` files are excluded from Git via `.gitignore` to keep the repository fast and secure. Back up approved final renders to Google Drive (`gdrive` plugin) if needed across devices.
