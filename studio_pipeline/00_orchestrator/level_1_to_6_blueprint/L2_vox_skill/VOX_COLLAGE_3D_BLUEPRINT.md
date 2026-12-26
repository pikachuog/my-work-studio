# Vox-Style Paper Collage & 2.5D Documentary Blueprint

A complete frame-by-frame reverse-engineering, 3D/2.5D code-reproduction specification, and keyframe verification guide synthesized from five reference YouTube Shorts:
1. **`k8YbqqsjMzk`** — *Voter List Investigation* (`26.73s`, `720×1280`, `24 fps`)
2. **`Zccs-gpjYj8`** — *Shackleton's Endurance (1915)* (`36.69s`, `1080×1920`, `30 fps`)
3. **`tSMvp-WXq3U`** — *26/11 Case Book Corkboard* (`50.50s`, `1080×1920`, `30 fps`)
4. **`86yk2hEQA88`** — *1997 Microsoft Saves Apple* (`52.94s`, `1080×1920`, `30 fps`)
5. **`-uwkun7gieo`** — *Vox-Collage-in-Code (QWERTY)* (`54.47s`, `720×1280`, `30 fps`)

---

## 1. Core Visual Identity & Technical Specs

| Parameter | Specification |
|---|---|
| **Resolution & Aspect** | `1080 × 1920` (9:16 vertical) |
| **Frame Rate & Cadence** | `24 fps` or `30 fps` base render with optional `12 fps` / `24 fps` stepped time quantization on cutout transforms for tactile stop-motion feel |
| **Duration Window** | `26s – 55s` (fast editorial explainer pacing, `1.8s – 3.0s` per visual beat) |
| **Core Aesthetic** | Tactile paper-collage & documentary corkboard in 2.5D space: warm paper grain, halftone B&W cutouts with white die-cut borders, crimson/coral editorial ink, masking tape, 3D red pushpins & yarn, and mixed editorial typography |

---

## 2. Frame-by-Frame Breakdown of the 5 Reference Shorts

1. **`k8YbqqsjMzk` (Newsprint Investigative Collage — 24 fps, 26.73s)**:
   - Warm newsprint base (`#DDCFBC`), torn-paper photo cutouts in desaturated B&W, bold condensed crimson (`#AE2923`) + black ink headlines (`WHY ARE YOUNG INDIANS PROTESTING?`, `13 CRORE+ NAMES REMOVED`, `WHO IS ON THE LIST?`).
   - Red pushpins and red string network over an India state map; hand-drawn red circles, arrows, and `X` marks over voter rolls.
   - Fast whip-pans and torn-paper slam transitions every `1.5s–2.5s`.

2. **`Zccs-gpjYj8` (Archival Parchment & Tape — 30 fps, 36.69s)**:
   - Aged sepia parchment (`#BDAE99`) with soft vignette, archival B&W photos held by translucent masking tape corners, flip-calendar (`1915`), torn-paper stamp badges (`28 MEN`, `800 MILES`, `ALL 28 SAVED`).
   - Centered lower-third karaoke captions with bright lime-green (`#A0FB00`) active-word highlight.

3. **`tSMvp-WXq3U` (2.5D Documentary Corkboard — 30 fps, 50.50s)**:
   - Cream-manila map & blueprint desk (`#E4E1D4`), `ARCHIVE` / `CONFIDENTIAL` rubber stamps, red map-pin markers connected by taut 3D red yarn threads (`#B83031`), 2.5D architectural cutouts (hotel, railway station, corridor), and grid-arrayed victim silhouettes (`166 KILLED`, `238 INJURED`).
   - Smooth 2.5D camera sweeps across the corkboard with depth-of-field / parallax separation.

4. **`86yk2hEQA88` (Editorial Desk & Newspaper Fold-Out — 30 fps, 52.94s)**:
   - Overhead wooden desk & cutting-mat texture, Polaroid photo stacks, animated `The Daily News` fold-out, cutout hand holding handwritten index cards, and mixed-color kinetic typography (`IT NEEDED APPLE ALIVE!`).

5. **`-uwkun7gieo` (Vox-Collage-in-Code — 30 fps, 54.47s)**:
   - Off-white crumpled paper (`#E7E2DF`), flat geometric coral-red (`#D1322B` / `#E88B80`) and sage-green (`#A9D48D`) circles/triangles placed behind halftone-dithered B&W cutout props (typewriter, stopwatch, bell, portrait) with crisp white die-cut borders.
   - Modular scene architecture explicitly structured as `hero + props + backdrop, all separate`, animated layer-by-layer with spring easing synced to voiceover.

---

## 3. Scripting Flow & Narrative Architecture

1. **Hook (`0s – 4s`)**: Bold provocative question or shocking number (`WHY ARE...?`, `1873 • SHOLES & GLIDDEN`, `1997`) paired with the hero cutout + geometric accent.
2. **Context & Evidence Layering (`4s – 20s`)**: Introduce archival photos, maps, or documents pinned with masking tape; highlight key regions with red circles, underlines, or pushpin networks.
3. **Escalation & Complication (`20s – 38s`)**: Rapidly stack props, flip calendars, or pan across connected corkboard nodes (`hero + props + backdrop` entering on beat).
4. **Inversion / Reveal (`38s – 48s`)**: Crisp full-canvas wipe or newspaper/card flip revealing the core insight or statistic (`166 KILLED`, `ALL 28 SAVED`).
5. **Closing Stamp / CTA (`48s – 55s`)**: Clean summary card or closing question with crimson ink stamp and `1.5s` settle.

---

## 4. Scene Structure & 2.5D Z-Layering

Build the scene in a 3D perspective stage (`FOV 28°–32°`) with strict `Z`-layer separation so cast shadows and parallax read naturally:

- `Z = 0.00`: Procedural paper/parchment/desk backdrop plane (receives shadows).
- `Z = 0.05`: Flat geometric accent shapes (coral/sage/black circles, triangles, highlight bars).
- `Z = 0.10 – 0.18`: Maps, voter rolls, newspaper clippings, and blueprint sheets.
- `Z = 0.25 – 0.45`: **Hero & Prop Cutouts** — B&W halftone/archival cutouts with white die-cut paper borders (`0.06–0.08` units) and soft offset drop shadows (`opacity: 0.18`).
- `Z = 0.32`: Translucent masking-tape corners (`#E6DCC5`, `opacity: 0.72`) rotated `±30°–45°`.
- `Z = 0.50`: **3D Pushpins & Taut Red Yarn Splines** (`TubeGeometry` connecting pin heads).
- `Z = 0.80`: Kinetic typography, crimson ink stamps, and lower-third captions.

---

## 5. Camera Movement & Tactile Motion Physics

- **Camera**: `PerspectiveCamera(30, 1080/1920, 0.1, 100)` with smooth cubic/damped pan (`X/Y`), push-in (`Z`), and subtle Dutch-angle micro-tilts (`±2°–4°`).
- **Element Entrances**: `easeOutBack` spring overshoot (`150ms – 280ms`) for paper-card slams, pin drops, and stamp impacts.
- **Stop-Motion Feel**: Quantize secondary prop/wiggle transforms to `12 fps` or `24 fps` (`Math.floor(t * fps) / fps`) while keeping camera pans smooth at `30 fps`.

---

## 6. Color Palette, Lighting & Shaders

| Element | Sampled Hex | Role / Shader |
|---|---|---|
| **Newsprint Base** | `#DDCFBC` | Warm investigative paper + procedural grain |
| **Archival Parchment** | `#BDAE99` | Aged historical base + edge vignette |
| **Vox Off-White Paper** | `#E7E2DF` | Clean editorial collage base |
| **Crimson / Red Ink** | `#AE2923` / `#D1322B` | Headlines, pushpins, yarn, stamps, X-marks |
| **Soft Coral Accent** | `#E88B80` | Large geometric circle behind hero cutout |
| **Sage Green Accent** | `#A9D48D` | Secondary geometric circle / balance |
| **Lime Subtitle Highlight** | `#A0FB00` | Optional karaoke active-word highlight |
| **Charcoal Ink** | `#141414` | Primary display & body typography |

- **Lighting**: Soft warm ambient (`#FFF8EE`, `0.85`) + top-left directional key light (`#FFF5E4`, `0.75`, `position: [-4, 6, 8]`) casting soft contact shadows onto the paper plane.
- **Halftone Shader**: Convert archival photos to high-contrast grayscale luminance and modulate a screen-space dot grid (`dotScale ~ 90`) inside the cutout's alpha mask.

---

## 7. Typography & Pacing

- **Display Font**: Bold condensed grotesque (`Inter Tight`, `Anton`, or `Impact`-style condensed) in `#141414` with `#D1322B` / `#AE2923` accent words.
- **Metadata / Captions**: `IBM Plex Mono` or clean typewriter monospace (`1873 • SHOLES & GLIDDEN`) with thin horizontal divider rules.
- **Pacing**: `1.8s – 3.0s` per beat; sync layer entrances, stamp slams, and red-line draws directly to voiceover emphasis words and subtle paper-rustle / stamp-thud SFX.

---

## 8. Keyframe Reference Library (`/ref`)

Fourteen ground-truth keyframe PNGs are stored in [`ref/`](ref/) (`yt_ref_01`–`yt_ref_14`) for visual verification:

| File | Source Short | Timestamp | What It Verifies |
|---|---|---|---|
| `yt_ref_01_v1_map_pins_headline.png` | `k8YbqqsjMzk` | `3.2s` | Torn newsprint headline, India map, 3D red pushpins + string, B&W photo cutouts |
| `yt_ref_02_v1_voter_list_red_marks.png` | `k8YbqqsjMzk` | `8.5s` | Document stack, hand-drawn red circles/arrows, bold red/black display title |
| `yt_ref_03_v1_ballot_closing_card.png` | `k8YbqqsjMzk` | `25.5s` | Closing question card, red question marks, halftone hand + ballot box |
| `yt_ref_04_v2_archival_tape_calendar.png` | `Zccs-gpjYj8` | `10.0s` | Aged parchment (`#BDAE99`), masking tape corners, flip-calendar (`1915`) |
| `yt_ref_05_v2_stamp_badge_28men.png` | `Zccs-gpjYj8` | `17.0s` | Torn-edge photo border, taped `28 MEN` stamp badge, `#A0FB00` active caption |
| `yt_ref_06_v2_all28saved_climax.png` | `Zccs-gpjYj8` | `35.0s` | Multi-photo collage, crimson `ALL 28 SAVED` stamp, archival vignette |
| `yt_ref_07_v3_red_yarn_corkboard.png` | `tSMvp-WXq3U` | `7.0s` | `NOVEMBER 29` calendar + red yarn network + silhouette cutouts |
| `yt_ref_08_v3_arch_cutout_hotel.png` | `tSMvp-WXq3U` | `22.0s` | Taped blueprint map, red map pins, 3D-looking yarn lines, `ARCHIVE` stamp |
| `yt_ref_09_v3_grid_166killed.png` | `tSMvp-WXq3U` | `43.0s` | Architectural cutout + repeated silhouette grid + `166 KILLED` red banner |
| `yt_ref_10_v4_wood_desk_polaroids.png` | `86yk2hEQA88` | `9.0s` | Overhead wooden desk, Polaroid stack, eraser/pen props, directional lighting |
| `yt_ref_11_v4_newspaper_foldout.png` | `86yk2hEQA88` | `36.5s` | Animated `The Daily News` fold-out, dual B&W portraits, paper crease shadows |
| `yt_ref_12_v5_vox_typewriter_hero.png` | `-uwkun7gieo` | `1.5s` | `#E7E2DF` paper, coral/sage circles, halftone typewriter with white die-cut border |
| `yt_ref_13_v5_vox_halftone_circles.png` | `-uwkun7gieo` | `5.5s` | Geometric coral circle + exclamation badge, `Inter Tight` + `IBM Plex Mono` layout |
| `yt_ref_14_v5_vox_layer_stack.png` | `-uwkun7gieo` | `35.0s` | Modular `hero + props + backdrop` separated layer grid |

---

## 9. AI Agent Visual Verification & Rework Protocol

Before delivering any generated video, the AI agent **must** verify it against [`ref/`](ref/):

1. **Pre-Build Inspection**: Read at least 4–6 `yt_ref_*.png` files in `ref/` matching the target sub-style (Investigative Newsprint, Archival Parchment, Corkboard Yarn, or Vox Geometric Collage).
2. **Post-Render Frame Extraction**: Extract at least 6–8 frames from the generated video covering Hook, Map/Evidence Layering, Pin/Yarn or Stamp Reveal, Climax, and Closing Card.
3. **Side-by-Side Pass/Fail Checklist**:
   - **Paper & Grain**: Is the background warm textured paper (`#E7E2DF` / `#DDCFBC` / `#BDAE99`) rather than flat digital white?
   - **2.5D Depth & Shadows**: Do cutout props have crisp white die-cut borders and soft offset drop shadows onto lower `Z` layers?
   - **Halftone & Color Discipline**: Are archival cutouts desaturated/halftoned B&W, contrasted sharply against `#D1322B` / `#AE2923` crimson accents and `#A9D48D` sage shapes?
   - **3D Pins & Yarn**: Are map connections rendered as elevated 3D pins with taut spline tubes rather than flat 2D lines?
   - **Typography & Cadence**: Does display type match bold condensed grotesque + monospace metadata, with spring-eased entrances and stepped stop-motion feel?
4. **Mandatory Rework Rule**: If **any** visual element diverges from `ref/yt_ref_*.png`, the agent **must** modify the 3D scene/shaders/motion curves in [`vox_collage_engine.mjs`](vox_collage_engine.mjs), re-render, and re-verify until all checks pass.

---

## 9B. Production Laws & Guardrails (Learned from Iteration)

To prevent framing, shadow, audio-sync, and render-performance defects on every future video, follow these mandatory laws:

1. **Strict Camera Safe-Zone & Caption Clearance (`FOV 30°`, `9:16`)**:
   - At `z = 12.0`, visible world bounds are `x ∈ [-1.80, +1.80]`, `y ∈ [-3.21, +3.21]`.
   - Keep all maps, calendars, stamps, and headlines inside `SAFE_BOUNDS` (`x ∈ [-1.45, +1.45]`, `y ∈ [-1.85, +2.65]`) and never dolly `CameraRig` closer than `z = 11.4` unless elements are scaled down proportionally.
   - Reserve `y < -2.10` (`bottom: 110px–140px`) **exclusively** for lower-third karaoke captions; never place headlines where they overlap captions.
   - Leave at least `0.15–0.20` world units of vertical breathing room between map/card die-cut borders and monospace headline divider rules (`—— 1945 • ... ——`).
2. **Non-Rectangular Props & Halftone Discipline**:
   - Reserve `halftone: true` strictly for B&W archival photos and portraits. For colored props (e.g., coral stopwatch, warning badges, icons), set `halftone: false, borderSize: 0` and `shadowShape: 'circle'` (or `'none'`) so a rectangular drop-shadow box never appears behind a round or irregular cutout.
   - Offset rubber stamps (`TEMPORARY`, `STILL DIVIDED`) above or below 3D pushpin/yarn lines so pins and yarn remain visible.
3. **Audio-First Beat Timing**:
   - Generate TTS narration WAVs **first**, measure each clip's exact duration, and then lock Act boundaries, `CameraRig` keyframes, `CAPTION_SEGMENTS`, and tactile SFX (`paper_rustle`, `stamp_thud`) to those measured timestamps.
4. **5-Act Preview Gate Before Full Render**:
   - Always render 5 preview frames (one per Act) first (`--preview`, ~15 seconds) and visually inspect all 5 frames for clipping, overlap, and shadow artifacts **before** launching the full 30 fps frame render.
5. **Fast Deterministic Rendering (SwiftShader / CPU WebGL)**:
   - Keep `createCollageStage(..., { shadows: false })` as the default when using `createCutoutLayer` (which already renders crisp 2.5D offset drop shadows), avoiding expensive `2048×2048` `PCFSoftShadowMap` passes in headless SwiftShader.
   - Drive frames deterministically via `window.renderAtTime(t)` (never `requestAnimationFrame`), capture `quality: 95` JPEGs, and encode with `ffmpeg` (`-c:v libx264 -pix_fmt yuv420p -crf 18 -c:a aac -b:a 192k`).

---

## 10. Reusable Animation Engine

A modular Three.js 2.5D engine implementing this exact specification is provided at [`vox_collage_engine.mjs`](vox_collage_engine.mjs). It exports:
- `SAFE_BOUNDS`, `getVisibleBounds` (frustum & caption-clearance helpers)
- `createCollageStage`, `createPaperBackdrop` (procedural grain + vignette)
- `createGeoAccent`, `createCutoutLayer` (white die-cut border, `rect`/`circle`/`none` drop shadow, optional halftone shader)
- `createOverlayPlane` (crisp `Z=0.80` kinetic typography & stamp planes)
- `createTapeStrip`, `createPinNetwork` (3D pushpins + `QuadraticBezierCurve3` yarn tubes)
- `CameraRig`, `quantizeTime`, `easeOutBack`, `clamp01`

---

## 11. Master 1:1 Reproduction Prompt (Copy-Paste Ready)

```text
Build a 1080×1920 (9:16 vertical), 24 fps or 30 fps 2.5D procedural paper-collage documentary video in code using Three.js (building on ./vox_collage_engine.mjs) that reproduces the exact Vox-collage / archival corkboard visual style.

1. STAGE, PAPER & LIGHTING
- Render in a 2.5D perspective camera (FOV 30°) over a procedural warm paper backdrop (#E7E2DF off-white, #DDCFBC newsprint, or #BDAE99 aged parchment) with subtle film/paper grain and soft edge vignette.
- Light the scene with warm ambient (#FFF8EE, 0.85) and a top-left directional key light (#FFF5E4, 0.75) so elevated Z-layers cast soft contact drop shadows onto lower paper layers.

2. STRICT 2.5D Z-LAYERING
- Z=0.00: Paper/parchment/desk backdrop.
- Z=0.05: Flat geometric accent shapes (soft coral #E88B80 / #D1322B and sage green #A9D48D circles or triangles).
- Z=0.10–0.18: Archival maps, documents, or newspaper sheets.
- Z=0.25–0.45: Hero & prop cutouts rendered in desaturated B&W or halftone dot-screen shader, framed by a crisp white die-cut paper border and soft offset drop shadow.
- Z=0.32: Translucent beige masking-tape corners (#E6DCC5, opacity 0.72).
- Z=0.50: 3D red pushpins connected by taut crimson yarn splines (#AE2923).
- Z=0.80: Kinetic typography and crimson ink stamps.

3. MOTION & PACING
- Structure into 1.8s–3.0s beats across 5 acts: Hook -> Evidence Layering -> Escalation/Network -> Inversion/Reveal -> Closing Stamp.
- Animate card/prop entrances with easeOutBack spring overshoot (150–280ms) and quantize secondary cutout jitter to 12fps/24fps for a tactile stop-motion feel, while keeping 2.5D camera pans/dollies smooth.

4. TYPOGRAPHY
- Pair bold condensed grotesque display headlines (#141414 with #D1322B crimson emphasis words) with IBM Plex Mono metadata labels and thin horizontal rules.

5. REFERENCE VERIFICATION & REWORK LOOP (MANDATORY)
- Before coding, inspect ./ref/yt_ref_01*.png through ./ref/yt_ref_14*.png matching your chosen sub-style.
- After rendering, extract 6–8 frames across all acts and verify side-by-side against ./ref/yt_ref_*.png for: (a) warm textured paper base, (b) crisp white die-cut borders + soft drop shadows, (c) B&W halftone cutouts vs. crimson/sage accents, (d) 3D pin/yarn elevation, and (e) condensed grotesque + monospace typography.
- If any frame diverges from ./ref/yt_ref_*.png, rework the scene/shaders/motion in ./vox_collage_engine.mjs, re-render, and re-verify until all checks pass.
```
