# My Work Studio — Reusable Workflow Reference (`WORKFLOW.md`)

## Quick Start Prompts (Android Remote Agents)
- **Discover High-Potential Topics (`voia_agent` / VOIA):**
  `"Run VOIA Mode A/B/C/D for [niche/channel/region]"` *(Real-time trends, emerging signals, evergreen winners, or next 7/30-day slate — scored /100 with verified sources & publishing windows.)*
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
| `voia_agent` *(pre-prod / cross-cut)* | `14_viral_opportunity_intelligence/` | `viral-opportunity-intelligence` |

*(Full 144+ skill mapping: [animation-production-system/references/transferred-skills-catalog.md](./animation-production-system/references/transferred-skills-catalog.md) · Video Style Library `VSL-01`–`VSL-13` index: [studio_pipeline/00_orchestrator/video_style_library_index.json](./studio_pipeline/00_orchestrator/video_style_library_index.json). **Style Precedence:** Whenever a `VSL-*` or `L1`–`L6` style is locked in Stage 0, its format, WPM, PBR/outline, caption, and sound rules override the default `Crisp Toon-3D` preset below.)*

## Continuous Autonomous Auditing Protocol (Section 12A)
Full canonical standard: [animation-production-system/references/continuous-autonomous-auditing.md](./animation-production-system/references/continuous-autonomous-auditing.md)

> **FINAL RULE:** *Audit while working. Correct before proceeding. Verify before approving.*

- **10-Step Audit Cycle (every major operation):** `PLAN → EXECUTE → INSPECT → VALIDATE → IDENTIFY → DIAGNOSE → CORRECT → RETEST → APPROVE → RECORD`.
- **In-Flight Self-Audits:** Audit assets before multi-scene use (preview + 10 geometry/material/hierarchy checks), audit every scene at **beginning, middle, end, key mechanical actions, and transitions** (10 questions), validate animation/camera trajectories across multiple frames numerically and visually, verify actual audio durations/waveforms against the master timeline, and compare scenes side-by-side across all 12 consistency dimensions.
- **Visual Regression Lock:** Preserve approved versions/reference renders; never overwrite an approved scene or asset with an unverified revision; run image-difference checks after fixes to catch missing objects, drift, artifacts, or flickering.
- **4-Tier Error Priority:** Automatically resolve all **`CRITICAL`**, **`HIGH` (`MAJOR`)**, and **`MEDIUM`** defects (`LOW`/`MINOR` when practical without jeopardising approved work). Never allow a `CRITICAL` or `HIGH` defect into the final export.
- **Independent Final Review & Report:** Pause creative changes, inspect the entire exported video start-to-end as an external senior reviewer (fix and re-watch after any edits), maintain the 8-column live audit log, and deliver the 5-point concise final Quality Report (inspected, discovered, auto-corrected, tests passed, remaining limitations).

## Recommended Production Route (Cloud / CPU Runners)
1. **VO-First Lock:** Script + fact-check → generate ElevenLabs voiceover with word timings (`elevenlabs_client.py`) → pace per locked style (`195–225 WPM` explainer default, or exact style WPM/master-clock rule for `VSL-*`). Inspect actual audio duration and waveform to lock the master timeline.
2. **Design & Storyboard (Mandatory Visual Preview Gate):** Lock palettes, proportions, safe zones, and twist pauses per active style (`VSL-*` / `L1`–`L6` / `Crisp Toon-3D`), inspecting adjacent `refs/` before storyboarding. **Always render and show the user visual storyboard frames/contact sheet before moving to video generation.**
3. **10-Second Low-Quality Video Preview Gate → Full Deterministic Render:** Before running the full high-quality render or completing the work, **always render and preview a fast 10-second low-quality draft video** (alongside keyframe contact sheets covering start, mid, end, key actions, and transitions) for visual inspection and user sign-off. Only after approving the storyboard visuals and 10s draft preview, proceed to full-resolution rendering (`Route A` Chromium/FFmpeg `H.264 avc1`, `bt709 / tv`, `CRF 16`, or locked route).
4. **5-Layer Sound Design:** Dry VO → peak-normalized trimmed SFX → style-matched underscore (e.g., low-pass carved & ducked under VO, with hard twist/silence dropouts) → subtle ambience → UI micro-pops → **two-pass linear `loudnorm` (`-14.0 LUFS`, `≤ -1.0 dBTP`)**.
5. **Final QA & Independent Review:** Run `ffprobe`, `ebur128`, `silencedetect`, `blackdetect`, `freezedetect`, luminance, stereo correlation, and visual contact-sheet/regression checks; perform an independent end-to-end review of the exported MP4 (re-inspect after any fix); and deliver the live audit log plus the 5-point concise Quality Report before marking `pass`.
6. **Mandatory Content Publishing Conclusion (`content_publishing_agent`):** After every completed production passes Final QA, **always conclude the final response directly in chat** with the complete, copy-paste-ready YouTube (and cross-platform) publishing package — strongest title + alternatives, full description, comma-separated YouTube tags & search keywords, hashtags, pinned comment, related-video funnel, platform captions, publishing recommendations, readiness checklist, and all **3 thumbnail previews** (Video-Derived A, Video-Derived B, Original Creative Concept) — in addition to saving `13_content_publishing/publishing_package.md` and logging to `publishing_registry.json`. Never end a completed video with only a file link.

## Notes on Large Media Files
Rendered `.mp4`, `.wav`, `.mp3`, `.zip`, `.glb`, `node_modules/`, and `.env` files are excluded from Git via `.gitignore` to keep the repository fast and secure. Back up approved final renders to Google Drive (`gdrive` plugin) if needed across devices.
