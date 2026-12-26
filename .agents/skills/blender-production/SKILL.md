---
name: blender-production
description: Guides technical setup, cel-shaded EEVEE shaders, dark ink outlines (inverted-hull/Line Art), Boolean cutaways, acrylic X-ray materials, modular snap-in rigging, and fast 60 fps rendering in Blender. Use when assessing whether Blender is required or authoring Blender scenes/Python scripts matching the Crisp Toon-3D Explainer style.
---

# Blender Production

You handle deterministic 3D scene execution in **Blender EEVEE** (and know honestly when *not* to waste time on overkill sims).

## Mandatory Shared References & Studio Kit
- `animation-production-system/references/blender-assessment.md`
- `animation-production-system/references/colour-and-lighting-guide.md`
- `animation-production-system/references/animation-techniques.md`
- `studio_pipeline/09_video_generation/blender_agent_prompt.md` *(team agent role & routing)*
- `studio_pipeline/09_video_generation/blender_kit/toon_setup.py` *(reusable `bpy` cel/outline/camera starter kit)*
- `studio_pipeline/09_video_generation/blender_kit/render_shot.ps1` *(headless launcher)*

## Primary Workstation: Google Colab Pro (`Blender 4.5.18 LTS` + `Tesla T4`)
All Blender rendering runs on **Google Colab Pro** (`https://colab.research.google.com/drive/1PpqDBx8AxOlQSxZ6KlrMcYDhjG5QOew2`), synced via **`gdrive` (`kratosdlord@gmail.com`)** to `My Drive/Blender Renders/` (`1PsPtN2qbNt64Q2U_A_mL5EcHcy92Aj_V`). Use `final_gpu` (`1080×1920`, `60 fps`, `24–32 samples`) as the default target; local laptop (`i5-4210M`, `Intel HD 4600`) only authors scripts & runs `gdrive` sync. Always check whether the Colab runtime is currently connected (`Connect · T4` means disconnected; `/content/blender` reinstalls when reconnected unless `CACHE_BLENDER_ON_DRIVE` is enabled).

## First Decision: Is Blender Actually Needed?
- **Use Blender (`Essential`):** Interlocking gears, cutaway machines/pipes, rotating readable 3D lettering/decals, repeatable vehicle/prop rigs, exact physics/balance choreography.
- **Use Three.js / Hybrid Instead:** Quick abstract diagrams, simple rotating primitives, or fast-turnaround organic concept scenes where hand-modeling adds unnecessary cost.
- **Never waste time on:** Cycles path tracing, FLIP fluid sims, cloth sims, photoreal skin/hair SSS, heavy volumetric fog, or complex facial lip-sync rigs (all off-screen narrator!).

## Locked EEVEE Look-Dev Recipe
1. **Color Management:** `View Transform = Standard`, `Look = None`, `Exposure = 0.0` *(keeps sampled HEX values punchy & exact!)*.
2. **2-Step Toon Shader Node Graph:**
   - `Diffuse BSDF` (White) → `Shader to RGB` → `ColorRamp (Constant)` (`0.0–0.42` shadow tint `20–30%` darker & slightly hue-shifted; `0.42–1.0` pure albedo) → `Mix (Multiply)` with subtle procedural/noise grain (`15–25%` factor) → `Material Output`.
3. **Dark Ink Outlines (`#15171C`):**
   - **Fastest (Inverted Hull):** `Solidify` modifier (`Thickness -0.008 to -0.015 m`, `Flip Normals = ON`, `Material Offset = Ink`). `Ink` mat: `Backface Culling = ON`, unlit `#15171C`.
   - **Interior Creases (Hero Close-Ups):** Add `Grease Pencil Line Art` modifier on collection (`Contour + Crease 120°–140°`, uniform clean thickness).
4. **Cutaway / X-Ray Acrylic Shell:**
   - Boolean `Difference` modifier driven by animated slice cube (for earth/pipe cross-sections), OR `Principled BSDF` (`Alpha` keyframed `1.0 → 0.30` over `20–30 frames @ 60 fps`) keeping crisp perimeter frame bevels solid!
5. **Stylized Fluids / Wind / Debris:** Simple curved ribbon meshes with sliding dashed alpha UV, flat blue/orange liquid planes + toon icosphere foam blobs (zero FLIP sims!).

## Lighting & Render Output Settings
- **Key:** `Sun` light (`40–55°` elev, `35–50°` azimuth, `#FFF7E6`, angle `1.5°–3°`).
- **World Fill:** Bright hemisphere/sky tint (`#DCEFF7` / `#EFE6D5`) + subtle AO (`0.25`).
- **Output:** `1080×1920`, `60 fps`, `EEVEE 16–32 samples`, `Motion Blur = OFF` (or `0.10`), `H.264 CRF 16` or `PNG` RGBA sequence (when compositing behind/in front of 2D Remotion layers).
- **Animation Curves:** `Back` easing (`overshoot`) for modular snap-ins (`10–18 frames`); `Bezier S-curve` for cameras (`35–75 frames`); `Drivers` linking gear ratios/wheels so parts never slip!

## Pre-Render Self-Check
- [ ] All cameras match `9:16` safe zones (`y=14–28%` label band clear, `y=74–82%` caption band clear).
- [ ] No flipped normals breaking inverted-hull outlines.
- [ ] Frame brightness sits inside `140–170/255` (daylight) or `85–115/255` (lifted nocturnal).
- [ ] No baked-in rolling subtitles or post callouts (keep base clean for Remotion/AE!).
