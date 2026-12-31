# My Work Studio — Agent Instructions (`AGENTS.md`)

> **Repo Purpose:** Cloud-hosted Antigravity workspace for **My Work Studio** (multi-agent animated video production studio), configured for seamless continuation on **Android via Antigravity Remote Agents** even when the primary Windows PC is offline.

---

## 1. Core Operating Principles (Non-Negotiable)
- **English-Only Communication:** All responses, topic options, storyboards, character descriptions, dialogue, QA reports, and delivery notes must be written in clear, natural, professional English.
- **No Unverified Claims:** Never claim a file, video render, audio master, QA pass, or ZIP bundle exists unless it has actually been generated and verified on disk.
- **Style Consistency & Precedence Lock:** Never silently bypass the locked Style Bible for a project or mix visual styles (`Crisp Toon-3D`, `L1`–`L6`, or `VSL-01`–`VSL-13`) unintentionally. **Precedence Rule:** When a project explicitly locks a `VSL-*` or `L1`–`L6` style in Stage 0, that style's aspect ratio, FPS, WPM/VO rules, outline/tone-mapping rules, caption rules, and audio mix override the default `Crisp Toon-3D Explainer` preset.
- **Zero Secret Leakage:** Never hardcode, print, or commit plaintext API keys, tokens, or `.env` files. Read secrets strictly from environment variables (or untracked local `.env`).
- **Originality Lock:** Capture reverse-engineered visual/narrative/audio grammar only — never copy scripts, props, characters, logos, or scenes from reference videos.
- **Continuous Autonomous Auditing (`Section 12A` & Audit-On-The-Go):** Operate simultaneously as production artist and independent senior QC supervisor (`AUDIT WHILE WORKING. CORRECT BEFORE PROCEEDING. VERIFY BEFORE APPROVING.`). Audit and fix defects proactively at every stage before advancing, minimise post-delivery user corrections, and never trust zero exit codes alone without visual/audio verification.
- **Mandatory VOIA-Only Topic Generation:** Every topic generation, brainstorming, or "what to make next" task across every channel and format (including voiceless stickman Shorts, VS comparisons, and explainers) MUST be executed by `voia_agent` (`14_viral_opportunity_intelligence` / `viral-opportunity-intelligence` skill), checking and updating `opportunity_registry.json`, applying honest `/100` scoring, and citing verified trend evidence. Never bypass VOIA with ad-hoc topic lists.
- **Mandatory Storyboard Visuals & 10-Second Low-Quality Video Preview Gate:** Before completing any full high-quality video render or final delivery, ALWAYS generate and show the user: (1) **visual storyboard frames/contact sheet** (actual images, never text-only shot lists), and (2) a **10-second low-quality draft video preview** (fast draft resolution/bitrate) for approval before proceeding to the full render and final assembly.
- **Bespoke Option 3 Thumbnail Preference:** Always generate and include a bespoke, art-directed **Option 3 (Creative Director's Original Concept)** thumbnail tailored to the user's editorial, minimalist, anti-slop taste (bold one-glance visual metaphor, clean negative space, zero generic glowing-text/arrow/explosion YouTube clichés) rather than generic templates.

---

## 2. Studio Architecture & Discovery Layout
- **`.agents/skills/`** — **147 skill folders** (`145` auto-discovered `SKILL.md` bundles — including `viral-opportunity-intelligence`, `content-publishing`, and the 13 `Video-Style-Library` skills with 448 local `refs/` JPEGs — plus `2` engine helpers: `gsap`, `stick-figure`). All 27 former global `~/.gemini/config/skills/` skills are consolidated here so Remote Agents loads them automatically.
- **`.agents/mcp_config.json`** — Cloud HTTP MCP servers (`elevenlabs`, `figma`, `gemini-api-docs`) with zero plaintext secrets.
- **`animation-production-system/`** — Shared forensic knowledge base, templates, and Style Bible (`references/consolidated-style-bible.md`, `references/continuous-autonomous-auditing.md`, `references/studio-team-mapping.md`, `references/transferred-skills-catalog.md`, `references/stickman-vs-production-playbook.md`, `references/studio-style-bibles-extended.md`, `references/zack-d-films-style-bible.md`).
- **`studio_pipeline/`** — Core 16-agent production studio (`14_viral_opportunity_intelligence/` upstream topic discovery + `00_orchestrator/` through `13_content_publishing/`, including Core 3D Department Lead `blender_agent`) and active projects under `studio_pipeline/projects/` (`smarter_than_the_beach`, `who_breaks_the_cage`, etc.).
- **`stickman_scripts/`** — Procedural dark-minimalist 60 fps stickman VS comparison scripts & pipelines (`festival_3d`, `festival_mystery`, `one_percent`, `stairs_or_elevator`, `the_mirror_race`, `whats_in_the_box`).
- **`day1_luxury_watch/`** — Luxury watch production project configs, Colab runner notebook, scenes, and logs.

---

## 3. Production Pipeline & Team Governance
See [WORKFLOW.md](./WORKFLOW.md) for the full stage-by-stage checklist and team skill mapping.

1. **Mandatory 4-Parameter Brief Intake:** Before starting a new episode, confirm `topic`, `target length`, `platform` (`9:16` / `16:9`), and `tone` (plus `render_route` / `style_level`).
2. **Strict Sequential Stages with Upstream Topic Intelligence, QA Gates & Mandatory Publishing Conclusion:**
   `14_viral_opportunity_intelligence` *(VOIA — upstream real-time trend discovery, forecasting & 100-point topic scoring when scouting topics)* → `00_orchestrator` → `01_script` (fact-check log!) → `04_voiceover` (recommended early VO-first lock) → `02_character_design` (**`CHK-01`**) → `07_environment` → `03_storyboard` (**`CHK-02`**) → `09_video_generation` / `blender_agent` (**`CHK-03`**) → `10_lipsync_vfx_cleanup` → `08_music` → `05_sound_effects` → `11_editor_assembly` → `06_qa_reports` (Final Release) → `assets_final/` → **`13_content_publishing` (Mandatory Final Conclusion: present the complete, copy-paste-ready YouTube & multi-platform post package inline in chat — title, alternatives, description, tags, keywords, hashtags, pinned comment, funnel, 3-option thumbnail previews, and publishing checklist — never just link a file).**
3. **Hard Revision Rule:** On any `CRITICAL` or `HIGH` (`MAJOR`) defect, stop downstream stages, diagnose root cause, route exact defect list to owner agent, reset impacted downstream statuses to `pending`, fix, and re-verify before advancing.
4. **Continuous Autonomous Auditing (`Section 12A`):** Follow [animation-production-system/references/continuous-autonomous-auditing.md](./animation-production-system/references/continuous-autonomous-auditing.md) across every operation: run the 10-step cycle (`PLAN → EXECUTE → INSPECT → VALIDATE → IDENTIFY → DIAGNOSE → CORRECT → RETEST → APPROVE → RECORD`); perform asset, scene (start/mid/end + key transitions), animation/camera trajectory, audio/waveform timeline, and cross-scene consistency audits; preserve approved baselines against regressions (never overwrite an approved scene/asset with an unverified revision); automatically resolve all `CRITICAL`, `HIGH` (`MAJOR`), and `MEDIUM` defects (`LOW`/`MINOR` when practical); execute an independent start-to-end final review before delivery; and deliver the 5-point Production Audit Report with a live audit log.

---

## 4. Learned User Preferences & Style Defaults
### A. Default `Crisp Toon-3D Explainer` (`Spare Earths` Style)
- **Format:** `9:16` vertical (`1080×1920`), `60 fps` primary (`30 fps` acceptable for CPU SwiftShader / cloud draft renders), `H.264 (avc1)`, `yuv420p`, explicit `bt709 / tv` color tags.
- **Look Lock:** 2-step / 3-step cel shading (`NearestFilter` ramps), **averaged smooth-normal inverted-hull dark charcoal ink outlines (`#15171C`)** (never apply BackSide solid outlines to transparent glass/acrylic chambers — use edge rails + rim rings!), subtle 15–22% procedural matte micro-grain, `Standard` / `NoToneMapping` vibrant color management.
- **User Scale Preference (`reduced_diorama_v2` / `v3`):** Pull cameras back so hero props/characters sit inside **~30–50% frame width** with rich miniature diorama context rather than oversized close crops. Keep props chunky, recognizable, and detailed (e.g., bus grids, temp dials, arched doorways, U-bend pipes, crane/gearbox housings). Use sleek outlined `CALLOUT` labels (`~52–58 px`, leader arrow pointing to top/clear edge via freshly updated world matrices!) and 1–3 word white outlined captions (`~54–58 px`, `y ≈ 79–81%`, NO clunky opaque box). Hide captions during twist pauses.
- **Exposure:** Daylight mean luminance **`140–170 / 255`** (avoid washed-out pale walls `>180`).
- **Storytelling:** Zero-second paradox hook (`VO ≤ 0.2s`), causal **`But → So`** pivots every `5.0–7.5s`, **Show-Then-Name**, verified midpoint everyday analogy, honest trade-off (`"What's the catch?"`), deliberate `0.3–0.6s` twist pause, circular/witty ending. Always fact-check numbers before locking VO.
- **Audio & Mastering:** Dry upbeat narration (`195–230 WPM` explainer default; ElevenLabs `Liam` `TX3LPaxmHKxFdv7VOQHJ` proven for `Spare Earths` style), peak-normalized + leading-silence-trimmed custom SFX (`2.2–2.6+` transients/sec), subtle marimba/pizzicato underscore low-pass carved below `2.1 kHz` and ducked `-9 dB` under VO with hard twist dropouts, **two-pass linear `loudnorm` (`-14.0 LUFS`, `≤ -1.0 dBTP`, `48 kHz / 24-bit`, phone-safe positive L/R correlation)**.
- **Always Visually Audit Previews:** Render keyframe contact sheets across all shots before full renders, inspect every tile for clipping/z-fighting/glass-outline bugs/label collisions, and verify final MP4 with `ffprobe`, `ebur128`, `silencedetect`, `blackdetect`, `freezedetect`, and luminance stats.

### B. `vs_comparison` Mode (Interactive Stop-and-Wait)
When asked for a stickman VS comparison short:
1. Present **5 original topics** → **STOP AND WAIT**.
2. Present **10 distinct visual actions** → **STOP AND WAIT**.
3. Export both `<project>_60fps.mp4` and `<project>_bundle.zip` (when running in a render-capable environment).

### C. `L1–L6` Style Blueprints & `VSL-01–VSL-13` Video Style Library
Lock **one** style (`Crisp Toon-3D`, `L1`–`L6`, or `VSL-01`–`VSL-13` from `studio_pipeline/00_orchestrator/video_style_library_index.json`) before starting downstream stages; do not mix styles unintentionally.
- **`L1`–`L6`:** `L1` ForkedLives, `L2` Vox Collage, `L3` Kurzgesagt, `L4` Johnny Harris Map, `L5` Fern Docu 3D (paired with `VSL-12` 61-ref bible), `L6` Zack D. Cutaway 3D.
- **`VSL-01`–`VSL-13`:** `ink-stickman`, `flat-stickmen-in-3d`, `blocky-avatar-stories`, `pixel-machine`, `photoreal-3d-explainer`, `born-in-lore`, `trial-arc`, `clockwork`, `evidence-board`, `atlas-documentary`, `collapse-documentary`, `mannequin-documentary`, `product-launch`. Always inspect adjacent `.agents/skills/<skill_id>/refs/` before storyboarding and respect style-specific WPM, outline/PBR, caption, and real-people/documentary ethics rules.

---

## 5. Remote Agents / Cloud Environment Secrets
Configure these secret **names** (never commit values!) in Antigravity Remote Agents / cloud settings as needed:
- `ELEVENLABS_API_KEY` *(required for ElevenLabs TTS, SFX, Music, and `studio_pipeline/04_voiceover/elevenlabs_client.py`)*
- `ELEVENLABS_VOICE_ID` *(optional; defaults to `nPczCjzI2devNBz1zQrb` or `TX3LPaxmHKxFdv7VOQHJ` for crisp explainer)*
- `ELEVENLABS_MODEL_ID` *(optional; defaults to `eleven_multilingual_v2`)*
- `GEMINI_API_KEY` / `GOOGLE_API_KEY` *(optional; for `gemini-omni`, `lyria`, `watch` Gemini video mode, Imagen)*
- `FAL_KEY`, `HEYGEN_API_KEY`, `ATLASCLOUD_API_KEY`, `AZURE_SPEECH_KEY`, `OPENAI_API_KEY` *(optional; only if using those specific provider skills)*
- **OAuth Plugins (reconnect in Remote Agents UI):** `gdrive`, `figma`

---

## 6. Remote / Offline-PC Portability Rules
When running on Linux cloud runners (Android Remote Agents with the Windows PC off):
- Do **not** assume `C:\Program Files\Google\Chrome\Application\chrome.exe` exists; auto-detect Chromium via Playwright (`playwright install chromium`) or `shutil.which("chromium")`.
- Do **not** rely on Windows PowerShell 5.1 (`.ps1`) scripts unless `pwsh` is installed — prefer cross-platform Python scripts.
- **Local-only / desktop-dependent skills (need cloud alternatives when PC is off):**
  - `blender-production` (requires desktop/headless Blender binary)
  - `comfyui` (expects local GPU server at `localhost:8188`)
  - `stick-figure/engine/tools/tts_kokoro.py` (local Kokoro TTS weights)
  - Local `faster-whisper` / `piper_tts` fallbacks inside `watch` / `azure-speech-to-text` / `azure-text-to-speech` (use ElevenLabs or Gemini API instead)
  - `playwright-recording`, `webapp-testing`, `character-animation-qa` (require headless browser installed in the Remote Agent container)
  - `ffmpeg` / `video-edit` / `video-understand` / `video-download` (require `ffmpeg`, `ffprobe`, `yt-dlp` on the cloud runner)
