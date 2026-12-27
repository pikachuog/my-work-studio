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
| `video_gen_agent` | `09_video_generation/` | `threejs-*`, `hyperframes*`, `remotion*`, `ai-video-prompt-engineering`, `blender-production` |
| `lipsync_vfx_agent` | `10_lipsync_vfx_cleanup/` | `visual-style-replication`, `animation-scene-generation` |
| `editor_agent` | `11_editor_assembly/` | `editing-and-pacing`, `ffmpeg`, `video-edit` |
| `consistency_agent` | `12_consistency_librarian/` | `visual-style-replication`, `animation-quality-assurance` |
| `qa_director_agent` | `06_qa_reports/` | `animation-quality-assurance`, `character-animation-qa` |

*(Full 130+ skill mapping: [animation-production-system/references/transferred-skills-catalog.md](./animation-production-system/references/transferred-skills-catalog.md).)*

## Continuous Autonomous Auditing Protocol (Section 12A)
Full canonical standard: [animation-production-system/references/continuous-autonomous-auditing.md](./animation-production-system/references/continuous-autonomous-auditing.md)

> **FINAL RULE:** *Audit while working. Correct before proceeding. Verify before approving.*

- **10-Step Audit Cycle (every major operation):** `PLAN → EXECUTE → INSPECT → VALIDATE → IDENTIFY → DIAGNOSE → CORRECT → RETEST → APPROVE → RECORD`.
- **In-Flight Self-Audits:** Audit assets before multi-scene use (preview + 10 geometry/material/hierarchy checks), audit every scene at **beginning, middle, end, key mechanical actions, and transitions** (10 questions), validate animation/camera trajectories across multiple frames numerically and visually, verify actual audio durations/waveforms against the master timeline, and compare scenes side-by-side across all 12 consistency dimensions.
- **Visual Regression Lock:** Preserve approved versions/reference renders; never overwrite an approved scene or asset with an unverified revision; run image-difference checks after fixes to catch missing objects, drift, artifacts, or flickering.
- **4-Tier Error Priority:** Automatically resolve all **`CRITICAL`**, **`HIGH` (`MAJOR`)**, and **`MEDIUM`** defects (`LOW`/`MINOR` when practical without jeopardising approved work). Never allow a `CRITICAL` or `HIGH` defect into the final export.
- **Independent Final Review & Report:** Pause creative changes, inspect the entire exported video start-to-end as an external senior reviewer (fix and re-watch after any edits), maintain the 8-column live audit log, and deliver the 5-point concise final Quality Report (inspected, discovered, auto-corrected, tests passed, remaining limitations).

## Recommended Production Route (Cloud / CPU Runners)
1. **VO-First Lock:** Script + fact-check → generate ElevenLabs voiceover with word timings (`elevenlabs_client.py`) → pace pitch-safely to `195–225 WPM` with FFmpeg `atempo`. Inspect actual audio duration and waveform to lock the master timeline.
2. **Design & Storyboard:** Lock palettes, `reduced_diorama_v2/v3` proportions (`30–50%` hero width), safe zones (`callout y=16–24%`, `caption y=79–81%`), and twist pauses (`0.3–0.6s`).
3. **Deterministic Three.js Render (`Route A`):** Preview every shot as JPEG contact sheets (`--preview`) covering **start, mid, end, key actions, and transitions**, inspect visually, preserve approved baselines before editing revisions (diff against prior approved frames), fix any defect, then render via parallel headless Chromium workers (`ThreadingTCPServer` + `mjpeg` pipe → FFmpeg `H.264 avc1`, `bt709 / tv`, `CRF 16`).
4. **5-Layer Sound Design:** Dry VO → peak-normalized trimmed SFX → low-pass-carved underscore (`<2.1 kHz`, ducked `-9 dB`, hard twist dropouts) → subtle ambience → UI micro-pops → **two-pass linear `loudnorm` (`-14.0 LUFS`, `≤ -1.0 dBTP`)**.
5. **Final QA & Independent Review:** Run `ffprobe`, `ebur128`, `silencedetect`, `blackdetect`, `freezedetect`, luminance (`140–170/255`), stereo correlation, and visual contact-sheet/regression checks; perform an independent end-to-end review of the exported MP4 (re-inspect after any fix); and deliver the live audit log plus the 5-point concise Quality Report before marking `pass`.

## Notes on Large Media Files
Rendered `.mp4`, `.wav`, `.mp3`, `.zip`, `.glb`, `node_modules/`, and `.env` files are excluded from Git via `.gitignore` to keep the repository fast and secure. Back up approved final renders to Google Drive (`gdrive` plugin) if needed across devices.
