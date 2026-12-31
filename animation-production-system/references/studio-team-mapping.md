# Existing Studio Team Mapping & Reusable Workflow (`studio_pipeline/`)

This document maps all **13 new `.agents/skills/` skills** onto your **existing 13 `studio_pipeline/` agents** — enhancing them with the reverse-engineered `Spare Earths` `Crisp Toon-3D Explainer` methodology **without deleting, replacing, or breaking `PRJ-001`!**

---

## 1. Skill-to-Agent Assignment Matrix

| Existing Studio Agent | Folder | Assigned New Skill(s) in `.agents/skills/` | Primary Upgrade Delivered |
| --- | --- | --- | --- |
| `orchestrator_agent` | `00_orchestrator/` | `production-orchestration`, `animation-director` | Auto-loads Style Bible, routes VO-first or storyboard-first, enforces revision gates & zero silent style drift |
| `script_agent` | `01_script/` | `retention-storytelling` | Adds causal `But → So` pivot cadence (every 5–8s), 0.1s hook rules, 195–230 WPM targets, midpoint analogy & witty endings |
| `char_design_agent` | `02_character_design/` | `character-and-environment-design`, `visual-style-replication` | Enforces 3 proven toon archetypes, dark ink outline locks, bright daylight/cel palette tokens, zero uncanny valley |
| `env_agent` | `07_environment/` | `character-and-environment-design`, `visual-style-replication` | Adds Studio Test Bay / Workbench / Diorama presets + cutaway/acrylic cross-section specs |
| `storyboard_agent` | `03_storyboard/` | `cinematic-camera-direction`, `animation-scene-generation`, `editing-and-pacing` | Adds 4 camera modes (incl. locked side cutaway), 2–4s beat grid, `CALLOUT` vs `CAPTION` 9:16 safe zones, X-ray transitions |
| `vo_agent` | `04_voiceover/` | `voiceover-direction` | Upgrades pace spec (`190–230 WPM` default for this style), zero dead air, `0.25–0.6s` twist pauses, dry presence chain |
| `music_agent` | `08_music/` | `cinematic-sound-design` | Specifies buoyant plucked/marimba/pizzicato groove, `2–5 kHz` carving, twist dropouts & crisp outro resolve |
| `sfx_agent` | `05_sound_effects/` | `cinematic-sound-design` | Adds **`2.2–2.6 transients/sec`** tactile Foley sync target (snaps, clacks, bangs, UI pops, air sweeps) |
| `video_gen_agent` | `09_video_generation/` | `animation-scene-generation`, `ai-video-prompt-engineering`, `blender-production` | Routes organic shots to I2V and lightweight diagrams to Three.js |
| `blender_agent` *(Core 3D Lead)* | `09_video_generation/` | `blender-production`, `3d-asset-generation`, `animation-scene-generation`, `cinematic-camera-direction`, `visual-style-replication` | Core 3D Department Lead (Blender Director & 3D Production Architect): owns all Blender/3D projects end-to-end (sculpting, hard-surface, PBR/Cycles & EEVEE, rigging, sims, Stage A–H QA) + Stage 8b in hybrid pipelines |
| `lipsync_vfx_agent` | `10_lipsync_vfx_cleanup/` | `visual-style-replication`, `animation-scene-generation` | Focuses on **2D comic VFX overlays** (stars, arrows, pulses), ink-outline consistency, deflicker, & rare lip-sync only if dialogue exists |
| `editor_agent` | `11_editor_assembly/` | `editing-and-pacing` | Enforces 60 fps flow, pop-in `CALLOUT` labels w/ leader arrows, 1–3 word white outlined captions, `-14 LUFS` tight mix (`LRA 2.5–5 LU`) |
| `consistency_agent` | `12_consistency_librarian/` | `visual-style-replication`, `animation-quality-assurance` | Audits ink outline weight, brightness (`140–170`), palette locks, and zero morphing at `CHK-01/02/03` |
| `qa_director_agent` | `06_qa_reports/` | `animation-quality-assurance` | Enforces quantitative Style Bible gates (WPM, `But/So` rate, safe zones, readable lettering, transient sync, LUFS/dBTP) |
| `content_publishing_agent` *(cross-cut)* | `13_content_publishing/` | `content-publishing`, `retention-storytelling`, `watch`, `video-understand` | Cross-cutting creative packaging, multi-platform publishing packages, mandatory inline post conclusion, mandatory 3-option thumbnail art direction, and analytics review |
| `voia_agent` *(pre-prod / cross-cut)* | `14_viral_opportunity_intelligence/` | `viral-opportunity-intelligence` | Dedicated upstream viral opportunity scouting, real-time trend verification, publishing-window forecasting (`24h–30d`), 100-point opportunity scoring, saturation analysis, and anti-repetition ledger (`Modes A–J`) |

---

## 2. Flexible Master Production Workflow

```text
USER IDEA (e.g., "55s Short: What if humans lost the ability to dream?")
   ↓
[Stage 0] ORCHESTRATOR  (production-orchestration + animation-director)
   → Loads Style Bible + Production Brief Template (defaults locked, asks only genuine unknowns)
   → QA Gate 0
   ↓
[Stage 1] SCRIPTWRITER + RETENTION REVIEW  (retention-storytelling)
   → Outputs: script.md + fact_check_log.json
   → Gate check: 0.1s hook? But/So every 5–8s? 1 analogy? Clean ending? Zero filler?
   → QA Gate 1
   ↓
[Stage 2] VOICEOVER PRODUCTION (Recommended Early Lock!)*  (voiceover-direction)
   → Outputs: vo_script_tagged.md + vo_manifest.json + audio_vo/*.wav
   → *Can run AFTER Storyboard if preferring estimated timing, but VO-first locks exact snap/SFX timing!
   → QA Gate 2
   ↓
[Stage 3] CHARACTER & ENVIRONMENT DESIGN  (character-and-environment-design + visual-style-replication)
   → Outputs: character_sheet.json + ref_prompts.md + environment_sheet.json + env_ref_prompts.md
   → Consistency CHK-01 → QA Gate 3
   ↓
[Stage 4] STORYBOARD & CAMERA PLAN  (cinematic-camera-direction + animation-scene-generation)
   → Outputs: storyboard.json + shot_list.md (synced to real VO durations or WPM estimate)
   → Consistency CHK-02 → QA Gate 4
   ↓
[Stage 5] ANIMATION & SCENE GENERATION  (blender-production OR ai-video-prompt-engineering)
   → Outputs: Blender/Three.js renders OR ref-locked AI clips + video_gen_manifest.json
   → Consistency CHK-03 → QA Gate 5
   ↓
[Stage 6] SOUND DESIGN & MUSIC  (cinematic-sound-design)
   → Outputs: music_cue_sheet.json + audio_music/ + sfx_cue_sheet.json + audio_sfx/
   → QA Gate 6
   ↓
[Stage 7] 2D OVERLAYS, EDITING & COLOUR CONSISTENCY  (editing-and-pacing + visual-style-replication)
   → Outputs: assembly_timeline.json + callouts + 1-3w captions + -14 LUFS mix + exports/
   → QA Gate 7
   ↓
[Stage 8] FINAL QA & RELEASE  (animation-quality-assurance)
   → Full checklist audit → Promote approved master to assets_final/
```

---

## 3. Revision / Rejection Triggers (Send Back Immediately If…)

| Issue Found | Send Back To |
| --- | --- |
| Weak/slow hook (>0.3s dead intro), missing `But→So` escalation, >10s without causal pivot, AI clichés | `script_agent` (`retention-storytelling`) |
| Missing ink outlines, muddy dark palette (<85 lum unintentionally), generic uncanny face, IP likeness | `char_design_agent` / `env_agent` (`visual-style-replication`) |
| Wall-of-text captions, callouts colliding with Shorts UI chrome, consecutive near-identical angles | `storyboard_agent` (`cinematic-camera-direction`) |
| Sluggish VO (<165 WPM on explainer), dead air >0.4s mid-clip, wrong pronunciation, echoey reverb | `vo_agent` (`voiceover-direction`) |
| AI morphing, gibberish text on 3D props, drifting gears/hands, flicker | `video_gen_agent` (`blender-production` / `ai-video-prompt-engineering`) |
| Sparse lifeless audio (<1.5 transients/s), SFX off-beat >3 frames, music clashing 2–5 kHz, clipping >-1.0 dBTP | `sfx_agent` / `music_agent` (`cinematic-sound-design`) |
| Unaligned captions, missing overshoot/leader arrows, wrong aspect/fps, abrupt cutoff | `editor_agent` (`editing-and-pacing`) |

---

## 4. Extended Skills Mapping Addendum (2026-12-23)

In addition to the 13 core `Spare Earths` skills above, **113 additional specialist skills** (`126` total folders in `.agents/skills/`: `124` with `SKILL.md` plus `gsap` & `stick-figure` engine helpers) are now installed and mapped across all 13 `studio_pipeline/` agents:
- See [transferred-skills-catalog.md](./transferred-skills-catalog.md) for the full agent-by-agent routing matrix (covering `cinematic-stickman-vs`, `stick-figure`, `threejs-*`, `hyperframes*`, `remotion*`, `gsap-*`, `manim-*`, `ffmpeg`, `video-edit`, `elevenlabs`, `sound-effects`, `music`, `lyria`, `acestep`, `seedance-2-*`, `kling-official`, `minimax-h3`, `pika-h3-flex`, `character-rigging`, `character-animation-qa`, `pose-library-design`, `watch`, `rea-video`, `shot-director`, `zach-d-films`, etc.).
- See [stickman-vs-production-playbook.md](./stickman-vs-production-playbook.md) for the verified dark-minimalist 60 FPS Python/Pillow/NumPy pipeline, 2-bone IK zero-foot-slide formula, overscan camera shake, `bt709` color tagging, and two-pass linear `loudnorm` / mono-safe stereo mastering standards.

---

## 5. Video Style Library (`VSL-01`–`VSL-13`) Integration Addendum (2026-12-30)

All **13 standalone styles** (`ink-stickman`, `flat-stickmen-in-3d`, `blocky-avatar-stories`, `pixel-machine`, `photoreal-3d-explainer`, `born-in-lore`, `trial-arc`, `clockwork`, `evidence-board`, `atlas-documentary`, `collapse-documentary`, `mannequin-documentary`, `product-launch`) + **448 local visual reference JPEGs** are installed under `.agents/skills/<skill_id>/` and indexed in `studio_pipeline/00_orchestrator/video_style_library_index.json`.

- **Style-Override Precedence:** Locking a `VSL-*` style in Stage 0 overrides the default `Crisp Toon-3D` WPM, outline, tone-mapping, caption, and sound rules with that skill's measured spec.
- **Key Cross-Team Pairings:**
  - `VSL-12` (`mannequin-documentary`, 61 refs) pairs directly with `L5` (`l5-fern-docu-3d`) and **`blender_agent`** (Core 3D Lead) for `2.35:1 @ 25 fps` faceless clearcoat mannequin reconstructions.
  - `VSL-05` (`photoreal-3d-explainer`), `VSL-09` (`evidence-board`), and `VSL-10` (`atlas-documentary`) complement `L6`, `L2`, and `L4` with PBR commercial realism and `16:9` long-form documentary grammars.
  - **`content_publishing_agent`** (`13_content_publishing/`) uses the expanded catalog to pitch and package both `9:16` Shorts (`VSL-01`–`VSL-05`) and `16:9` / `2.35:1` long-form documentaries, anime arcs, and product launches (`VSL-06`–`VSL-13`).
