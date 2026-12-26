# Project Brief — `PRJ-001`

- **Project ID:** `PRJ-001`
- **Working Title:** What If Your Phone Could Replay Your Dreams?
- **Owner:** Antigravity Mini Automation Studio
- **Status:** Locked (Gate 0)
- **Target Platform:** YouTube Shorts / TikTok / Reels (`9:16`, `1080x1920`, `30 fps`)
- **Assembly Target:** Scene-by-scene MP4 renders + stitched master (`ffmpeg` + ready for CapCut / Remotion)

## 1. Objective & Core Message
Explain the real neuroscience behind dream reconstruction (fMRI visual decoding, REM memory instability, and confabulation) through a grounded speculative premise: waking up to a phone that plays back a stitched, uncanny replay of last night's dream — and discovering why watching it changes what you remember.

## 2. Target Audience
- Curious short-form science/tech viewers who enjoy sharp explainers with a subtle uncanny edge.
- Prior knowledge: none required — technical terms explained visually in plain language.
- Takeaway: Your brain already rewrites dreams the moment you wake up; letting a device replay them wouldn't just archive your sleep — it would edit your memory.

## 3. Format & Constraints
- **Target Duration:** ~60 seconds (5 scenes, crisp 2–4s shots)
- **Aspect Ratio / Resolution:** `9:16` (`1080x1920` @ `30 fps`)
- **Visual Style:** Clean 2D animated science explainer (editorial graphic style)
- **Voiceover:** Deep male voice, calm clinical tension
- **Audio:** Natural Layer 1 ambient bed + restrained Foley/SFX + subtle original music with smooth outro taper
- **Hard Constraints:** Zero trademarked phone logos, zero exaggerated horror gore, zero loud whooshes/cartoon SFX, honest distinction between real research (fMRI/REM) and speculative phone replay.

## 4. 5-Scene Narrative Arc
- **`SC-01` — Opening Hook (0–10s):** Alarm stops; a silent phone screen displays a 14-minute video file labeled *Last Night*.
- **`SC-02` — The Real Science (10–22s):** Researchers have already reconstructed blurry images from waking and sleeping brain scans using fMRI + generative models.
- **`SC-03` — What a Replay Actually Looks Like (22–36s):** Your phone wouldn't capture clean 4K cinema — it would stitch jagged faces, shifting rooms, and warped hallways from noisy signals.
- **`SC-04` — The Hidden Catch: Memory Rewrite (36–49s):** Every time you recall a dream, your brain reconsolidates it. Watching an AI-smoothed replay overwrites the real memory with the phone's guess.
- **`SC-05` — Quiet Twist & Outro (49–60s):** One morning you replay a dream you don't recognize — and start wondering which version actually happened inside your head.

## 5. Deliverables Checklist
- [x] `00_orchestrator/`: brief, master config, global style guide
- [ ] `01_script/`: `script.md` + verified `fact_check_log.json`
- [ ] `02_character_design/`: `character_sheet.json`, `ref_prompts.md`, generated turnaround/expression boards (`CHK-01`)
- [ ] `07_environment/`: `environment_sheet.json`, `env_ref_prompts.md`, generated location plates
- [ ] `03_storyboard/`: `storyboard.json`, `shot_list.md` (`CHK-02`)
- [ ] `04_voiceover/`: `vo_script_tagged.md`, `vo_manifest.json`, deep male WAV stems
- [ ] `08_music/`: `music_cue_sheet.json`, original subtle underscore WAV with outro taper
- [ ] `05_sound_effects/`: `sfx_cue_sheet.json`, `sfx_cue_sheet.md`, ambient beds + SFX WAV stems
- [ ] `09_video_generation/`: scene shot images & animated clips (`CHK-03`)
- [ ] `10_lipsync_vfx_cleanup/`: polished & normalized clips
- [ ] `11_editor_assembly/`: scene-by-scene MP4 renders (`SC-01.mp4`–`SC-05.mp4`) + final stitched master (`PRJ-001_master.mp4`)
- [ ] `06_qa_reports/`: Gate 0–11 QA logs + automated `validate_pipeline.ps1` pass
- [ ] `assets_final/`: approved deliverables + `manifest.json`
