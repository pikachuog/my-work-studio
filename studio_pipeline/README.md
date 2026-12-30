# Studio Pipeline

Structured 11-stage animation & video production pipeline for **CapCut**, **Remotion**, or **Three.js**, governed by **per-stage `qa_director_agent` approvals** and three mandatory **`consistency_agent` checkpoints**.

## Pipeline Execution Order

```text
Script
  → Character Design          [Consistency CHK-01] → QA Approval
  → Environment                                      → QA Approval
  → Storyboard                [Consistency CHK-02] → QA Approval
  → Voiceover                                        → QA Approval
  → Music                                            → QA Approval
  → Sound Effects                                    → QA Approval
  → Video Generation          [Consistency CHK-03] → QA Approval
  → Lip-Sync / VFX Cleanup                           → QA Approval
  → Editor / Assembly                                → QA Approval
  → QA Director (Final Release) → assets_final/
```

## Studio Agent Team

| Order | Agent | Folder | Spec |
| --- | --- | --- | --- |
| 0 | `orchestrator_agent` | `00_orchestrator/` | `00_orchestrator/orchestrator_agent_prompt.md` |
| 1 | `script_agent` | `01_script/` | `01_script/script_agent_prompt.md` |
| 2 | `char_design_agent` | `02_character_design/` | `02_character_design/char_design_agent_prompt.md` (`CHK-01`) |
| 3 | `env_agent` | `07_environment/` | `07_environment/env_agent_prompt.md` |
| 4 | `storyboard_agent` | `03_storyboard/` | `03_storyboard/storyboard_agent_prompt.md` (`CHK-02`) |
| 5 | `vo_agent` | `04_voiceover/` | `04_voiceover/vo_agent_prompt.md` |
| 6 | `music_agent` | `08_music/` | `08_music/music_agent_prompt.md` |
| 7 | `sfx_agent` | `05_sound_effects/` | `05_sound_effects/sfx_agent_prompt.md` (+ `sfx_agent_sop.md`) |
| 8 | `video_gen_agent` | `09_video_generation/` | `09_video_generation/video_gen_agent_prompt.md` (`CHK-03`) |
| 8b / 3D Lead | `blender_agent` | `09_video_generation/` | `09_video_generation/blender_agent_prompt.md` (Core 3D Dept Lead — End-to-End 3D + Stage 8b, `CHK-03`) |
| 9 | `lipsync_vfx_agent` | `10_lipsync_vfx_cleanup/` | `10_lipsync_vfx_cleanup/lipsync_vfx_agent_prompt.md` |
| 10 | `editor_agent` | `11_editor_assembly/` | `11_editor_assembly/editor_agent_prompt.md` |
| 11 | `qa_director_agent` | `06_qa_reports/` | `06_qa_reports/qa_director_agent_prompt.md` (+ `validate_pipeline.ps1`) |
| Cross-cut | `consistency_agent` | `12_consistency_librarian/` | `12_consistency_librarian/consistency_agent_prompt.md` |
| Cross-cut | `content_publishing_agent` | `13_content_publishing/` | `13_content_publishing/content_publishing_agent_prompt.md` (+ `publishing_registry.json`) |

## Shared ID Conventions

- **Project:** `PRJ-001`
- **Scene:** `SC-01`, `SC-02`, ...
- **Shot:** `SH-01-01`, `SH-01-02`, ...
- **Character:** `CHR-01`, `CHR-02`, ...
- **Environment:** `ENV-01`, `ENV-02`, ...
- **Fact Check:** `FC-001`, `FC-002`, ...
- **Voiceover:** `VO-01-01`, `VO-01-02`, ...
- **Music Cue:** `MUS-001`, `MUS-002`, ...
- **SFX Cue:** `SFX-001`, `SFX-002`, ...
- **Consistency Checkpoint:** `CHK-01` (post-Character), `CHK-02` (post-Storyboard), `CHK-03` (post-Video Gen)
- **Publishing Package & Thumbnails:** `PUB-001`, `THM-001` (`content_publishing_agent`)

## Validation

Run the automated continuity checker at any stage:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\06_qa_reports\validate_pipeline.ps1
```
