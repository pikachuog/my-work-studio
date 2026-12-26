# Blender Integration Kit (`studio_pipeline/09_video_generation/blender_kit/`)

Reusable, headless **Blender Python (`bpy`)** kit aligned with `animation-production-system/references/consolidated-style-bible.md`.

## Primary Workstation: Google Colab Pro (Configured `2026-12-24`)
Your local laptop (`i5-4210M`, `7.9 GB RAM`, `Intel HD 4600`) is used **only** for authoring `bpy` scripts and syncing files via `gdrive` — all rendering runs on **Google Colab Pro**:
- **Notebook:** https://colab.research.google.com/drive/1PpqDBx8AxOlQSxZ6KlrMcYDhjG5QOew2 (`blender_colab_renderer.ipynb`)
- **Blender Version (last run):** **`Blender 4.5.18 LTS`** (`EEVEE Next` + `CYCLES OPTIX`)
- **Accelerator:** **`Tesla T4` (15 GB VRAM)**
- **Drive Folder:** `My Drive/Blender Renders/` (`1PsPtN2qbNt64Q2U_A_mL5EcHcy92Aj_V`)
  - `inputs/` | `jobs/current_job.json` | `scripts/render_scene.py` | `outputs/<job_name>/`
- **Important:** `/content/blender` is ephemeral across Colab disconnects. Enable `CACHE_BLENDER_ON_DRIVE` in Cell 1 if you want faster reconnects without re-downloading Blender 4.5 LTS.
- **Note on `render_shot.ps1`:** Kept as a fallback if you ever run Blender locally on a stronger desktop GPU; not needed for Colab renders.

## Files in This Kit
- **`toon_setup.py`** — Verified HEX palette tokens, `Standard` color management, 2-step cel shader + matte grain, inverted-hull `#15171C` outlines, acrylic cutaway glass, daylight/nocturnal lighting rigs, 4 camera modes, `ease-out-back` snap-in animation.
- **`render_shot.ps1`** — Headless launcher that locates `blender.exe` automatically and passes `--profile` / `--output` / `--render-anim`.

## Quick Example
```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\09_video_generation\blender_kit\render_shot.ps1 `
  -ShotScript .\09_video_generation\blender_scenes\SH-01-01.py `
  -Profile draft_lowspec `
  -RenderAnimation
```
