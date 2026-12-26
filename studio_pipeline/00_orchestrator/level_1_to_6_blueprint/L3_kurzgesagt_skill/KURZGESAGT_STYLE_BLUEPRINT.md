# Kurzgesagt-Style Flat-Vector & Geometric-Gradient 3D Blueprint

A complete frame-by-frame reverse-engineering, 2.5D/3D code-reproduction specification, and keyframe verification guide synthesized from five reference YouTube Shorts:
1. **`n2sn4kkkGQM`** — *A Coin-Sized Black Hole Appears!* (`55.57s`, `1080×1920`, `60 fps`)
2. **`BNAgDOZCydY`** — *Cryonics: Live Forever?* (`59.84s`, `1080×1920`, `60 fps`)
3. **`UKOxj8oP59w`** — *Smallest Possible Black Hole* (`54.57s`, `720×1280`, `30 fps`)
4. **`XFM4tCakAXY`** — *Size Matters: Earth Twice as Large* (`59.95s`, `720×1280`, `30 fps`)
5. **`BLW4hCFwSXE`** — *How Old Can You Get?* (`57.42s`, `1080×1920`, `60 fps`)

---

## 1. Core Visual Identity & Technical Specs

| Parameter | Specification |
|---|---|
| **Resolution & Aspect** | `1080 × 1920` (9:16 vertical) |
| **Frame Rate** | `60 fps` (or `30 fps`), ultra-fluid vector/shader interpolation (zero stop-motion jitter) |
| **Duration Window** | `54s – 60s` (dense scientific storytelling, `1.5s – 3.0s` per visual beat) |
| **Core Aesthetic** | Outline-free rounded flat-vector geometry + vibrant multi-stop gradients + 2-tone cel shading + glowing additive cosmic/energy effects + pill-shaped HUD callouts |

---

## 2. Frame-by-Frame Breakdown of the 5 Reference Shorts

1. **`n2sn4kkkGQM` (*Coin-Sized Black Hole*, 60 fps, 55.57s)**:
   - Opens on a 3-stop vertical sky gradient (`#110320` -> `#6FC2E6` -> `#0AFCD7`) with the iconic magenta/purple Kurzgesagt bird and bold outlined title `A BLACK HOLE appears!`.
   - Uses pill-shaped option headers (`Option 1: Mass of a Coin` in magenta vs. `Option 2: Size of a Coin` in orange), neon-green Hawking Radiation starbursts (`#7CFF4F`), animated Hiroshima/Nagasaki explosion comparisons, radial gravity arrow arrays, spaghettification, and an orange-rimmed black-hole monster devouring Earth.

2. **`BNAgDOZCydY` (*Cryonics: Live Forever?*, 60 fps, 59.84s)**:
   - Deep-space radial vortex opener (`LIVE FOREVER?`), glowing cyan cryo-pods on `#000000` void, hexagonal honeycomb background grids, isometric numbered red hexagons (`1`, `2`, `3`), animated pill-shaped dollar counters (`$80,000 -> $200,000`), `TODAY -> FUTURE` timeline bar, and crisp geometric skull/brain icons.

3. **`UKOxj8oP59w` (*Smallest Black Hole*, 30 fps, 54.57s)**:
   - Circular magnifying-glass reveal over cosmic particles, vibrant amber-gold (`#F59E0B`) compression stage with `Mass` progress bar, stylized layered green/blue Earth sphere with wireframe rings, vertical split-screen `Gravity` meter, and purple-magenta singularity zoom.

4. **`XFM4tCakAXY` (*Earth Twice as Large*, 30 fps, 59.95s)**:
   - Deep-space Earth (`#0F0253`) with flat rounded continents and clouds, diagonal orange diameter callout pill (`25,500 km`), vertical split-screen comparison (`12.0 m/s²` vs `19.4 m/s²`), flat geometric human with glowing-heart/circulatory X-ray, layered forest/animal parallax, and winding S-curve evolutionary path (`Today`).

5. **`BLW4hCFwSXE` (*How Old Can You Get?*, 60 fps, 57.42s)**:
   - Rounded-geometry human characters (grandma, nurse, young girl) with soft 2-tone cel shading and specular highlight bands, floating organ/cell/chromosome icons, lab vats with Kurzgesagt scientist bird, circular X-ray lens reveals over starry cosmic silhouettes, `Amount of Repairs Left: 2855 -> 107` digital counter, and winding `0 -> 100 -> 200 Years` timeline.

---

## 3. Scripting Flow & Narrative Architecture

1. **Hook (`0s – 4s`)**: Bold existential or scale question (`A BLACK HOLE appears!`, `HOW OLD CAN YOU GET?`) with immediate visual mascot or cosmic object.
2. **Comparison / Analogy (`4s – 18s`)**: Split the problem into `Option 1` vs `Option 2` or familiar everyday objects (coins, scales, calendars, dollar pills).
3. **Mechanics & Scale Shift (`18s – 36s`)**: Smoothly zoom from planetary/human scale down to cellular/atomic/proton scale, revealing internal cross-sections (Earth's core, circulatory system, DNA/chromosomes).
4. **Escalation & Consequence (`36s – 48s`)**: Show extreme outcomes using radial force arrows, starburst explosions, or rapid counter depletion (`2855 -> 107`).
5. **Philosophical Twist (`48s – 60s`)**: Pull back to a clean cosmic silhouette or character beat with a punchy closing question (`BIG IF`, `would we still be human?`).

---

## 4. Scene Structure & 2.5D Z-Layering

- `Z = -10.0`: Multi-stop vertical gradient sky or deep-space `#0F0253` / `#000000` void.
- `Z = -6.0`: Subtle geometric background patterns (hexagonal honeycombs, twinkling starfields, soft atmospheric clouds).
- `Z = -2.0`: Midground landforms, lab consoles, or timeline S-curves.
- `Z = 0.0`: **Hero Subjects** — outline-free rounded Kurzgesagt birds, cel-shaded planets, or rounded-capsule human rigs.
- `Z = +1.5`: Additive radial glows, force arrows, particle bursts, and circular X-ray/microscope lens masks.
- `Z = +4.0`: Crisp HUD pill badges, progress meters, outlined display titles, and lower-third subtitles.

---

## 5. Character & Asset Geometry Rules

- **Zero Black Outlines on Characters**: Never draw thin black strokes around birds, humans, or planets. Define form purely through **contrasting flat fills + 2-tone cel shading** (e.g., bright `#F41C78` head over `#610885` torso, darker `#2D1896` back wing).
- **Kurzgesagt Bird Anatomy**: Rounded capsule torso, slightly squashed sphere head (`scale: [1.08, 0.96, 0.8]`), large expressive white circular eyes, rounded orange pill beak, teardrop head crest, and thick orange legs.
- **Human & Organ Anatomy**: Pill-shaped limbs with rounded joints, subtle diagonal white specular highlight strips (`opacity: 0.25`) on glass/skin/hair, and simplified geometric facial features.

---

## 6. Camera Movement, Lighting & Color Palette

- **Camera**: `PerspectiveCamera(32, 1080/1920, 0.1, 200)` with **quintic (`easeOutQuint`)** and **spring (`easeOutBack`)** transitions—fast, snappy acceleration followed by a silky-smooth settle.
- **Lighting**: Unlit / emissive flat-vector materials (`AmbientLight(0xffffff, 1.0)`) paired with additive radial glow shaders for stars, cryo-pods, singularities, and explosions.

| Element | Sampled Hex | Role |
|---|---|---|
| **Deep Space** | `#0F0253` / `#110320` | Cosmic & microscopic backgrounds |
| **Sky Mid / Cyan Floor** | `#6FC2E6` / `#0AFCD7` | Vibrant outdoor & explainer gradients |
| **Electric / Ice Blue** | `#029CFF` / `#72F1F4` | Oceans, cryo-pods, atmospheres |
| **Bird Magenta / Purple** | `#F41C78` / `#610885` | Mascot character fills |
| **Neon Green** | `#7CFF4F` | Radiation, timelines, positive indicators |
| **Amber / Orange** | `#F59E0B` / `#FF9800` | Beaks, energy meters, Option 2 badges |

---

## 7. Typography & Pacing

- **Display Titles**: Heavy geometric sans-serif (`Montserrat ExtraBold` / `Nunito Black` / `Fredoka`), ALL CAPS or mixed case, with thick crisp white/cyan outer stroke (`-webkit-text-stroke`) or solid drop-shadow.
- **HUD Pills**: Rounded pill containers (`border-radius: 999px`) in magenta, cyan, or orange with bold white `tabular-nums` values (`$80,000`, `12.0 m/s²`, `25,500 km`).
- **Subtitles**: Centered lower-third, clean bold white sans-serif with a crisp dark outline (`#000000`) for 100% legibility over any gradient.

---

## 8. Keyframe Reference Library (`/ref`)

Fourteen `1080×1920` / `720×1280` ground-truth PNGs are stored in [`ref/`](ref/) (`kg_ref_01`–`kg_ref_14`):

| File | Source Short | Timestamp | What It Verifies |
|---|---|---|---|
| `kg_ref_01_v1_bird_title_hook.png` | `n2sn4kkkGQM` | `1.0s` | 3-stop gradient sky, magenta/purple Kurzgesagt bird rig, outlined display title |
| `kg_ref_02_v1_explosion_starburst.png` | `n2sn4kkkGQM` | `14.5s` | Additive radial starburst explosion, layered shockwave rings, dark space contrast |
| `kg_ref_03_v1_gravity_arrows_split.png` | `n2sn4kkkGQM` | `33.5s` | Diagonal split-screen comparison, radial cyan/blue force-arrow array |
| `kg_ref_04_v1_planetary_core_layers.png` | `n2sn4kkkGQM` | `43.5s` | Concentric planetary cross-section rings, `Not to Scale` pill badge |
| `kg_ref_05_v2_cryopod_neon_glow.png` | `BNAgDOZCydY` | `2.5s` | `#000000` void, glowing cyan cryo-pod with diagonal glass specular & silhouette |
| `kg_ref_06_v2_isometric_hex_bird.png` | `BNAgDOZCydY` | `8.5s` | Hexagonal background grid, isometric numbered red hexagons (`1`, `2`, `3`), dark bird |
| `kg_ref_07_v2_timeline_today_future.png` | `BNAgDOZCydY` | `27.5s` | `TODAY` / `FUTURE` pill badges, gradient progress bar, skull & egg icons |
| `kg_ref_08_v3_amber_mass_meter.png` | `UKOxj8oP59w` | `7.5s` | Solid `#F59E0B` amber backdrop, `Mass` progress bar, inward compression arrows |
| `kg_ref_09_v3_earth_wireframe_rings.png` | `UKOxj8oP59w` | `13.5s` | Stylized cel-shaded Earth, rounded trees, pink force arrow, bird on horizon |
| `kg_ref_10_v4_earth_split_comparison.png` | `XFM4tCakAXY` | `13.0s` | Vertical split-screen Earth comparison, `12.0 m/s²` vs `19.4 m/s²` pill badges |
| `kg_ref_11_v4_human_xray_circulatory.png` | `XFM4tCakAXY` | `22.5s` | Internal X-ray silhouette, glowing red heart, branching circulatory network |
| `kg_ref_12_v4_evolution_scurve_path.png` | `XFM4tCakAXY` | `43.0s` | Winding green-to-blue S-curve timeline with circular icon nodes |
| `kg_ref_13_v5_human_characters_cel.png` | `BLW4hCFwSXE` | `1.0s` | Outline-free 2-tone cel-shaded human characters, glass mirror specular lines |
| `kg_ref_14_v5_cosmic_silhouette_lens.png` | `BLW4hCFwSXE` | `37.0s` | Starry `#0F0253` human silhouette with circular microscope/DNA lens overlays |

---

## 9. AI Agent Visual Verification & Rework Protocol

Before delivering any generated video, the AI agent **must** verify it against [`ref/`](ref/):

1. **Pre-Build Inspection**: Read at least 4–6 `kg_ref_*.png` files in `ref/` matching the scene types being built (bird mascot, planet/space, X-ray/lens, timeline/HUD).
2. **Post-Render Frame Extraction**: Extract 6–8 frames across Hook, Comparison, Scale Shift, Climax, and Ending.
3. **Side-by-Side Pass/Fail Checklist**:
   - **Outline-Free Rounded Geometry**: Are characters/props built from smooth capsules/spheres/circles with **zero** harsh black outlines?
   - **2-Tone Cel Shading**: Do characters and planets show clear light/shadow color separation (e.g., `#F41C78` vs `#610885` vs `#2D1896`)?
   - **Vibrant Multi-Stop Gradients**: Do skies/voids use rich `#110320 -> #6FC2E6 -> #0AFCD7` or `#0F0253` gradients rather than flat dull gray?
   - **HUD Pills & Typography**: Are stats/options inside crisp rounded pill badges with bold geometric sans-serif text and outlined lower-third subtitles?
   - **60 fps Fluidity**: Are camera zooms and element pop-ins smooth (`easeOutQuint` / `easeOutBack`) with zero robotic linear motion?
4. **Mandatory Rework Rule**: If **any** element diverges from `ref/kg_ref_*.png`, the agent **must** update [`kurzgesagt_engine.mjs`](kurzgesagt_engine.mjs) / scene code, re-render, and re-verify until all checks pass.

---

## 10. Reusable Animation Engine

A modular Three.js ES module implementing this exact specification is provided at [`kurzgesagt_engine.mjs`](kurzgesagt_engine.mjs), exporting:
- **Constants & Easing**: `KG_PALETTE`, `KG_SAFE_ZONES`, `KG_FONT_STACK`, `easeOutQuint`, `easeOutBack`
- **3D Stage & Projection**: `createKurzgesagtStage`, `KurzgesagtCameraRig`, `projectToScreen`
- **3D Primitives & Shaders**: `createGradientSky`, `createKurzgesagtBird` (with teardrop head crest & rounded feet), `createStarfield`, `createCelPlanet`, `createAnimatedEarth` (2-tone cel shader with climate-morphing continents, polar caps & clouds), `createRadialGlow`, `createShockwaveRing`
- **2D HUD & Vector Overlays**: `roundRectPath`, `drawOutlinedTitle`, `drawPill`, `drawSubtitle`, `drawCurvedArrow`, `drawStraightArrow`, `drawGlassBubble`

---

## 11. Master 1:1 Reproduction Prompt (Copy-Paste Ready)

```text
Build a 1080×1920 (9:16 vertical), 60 fps procedural 2.5D/3D scientific explainer video in code using Three.js (building on ./kurzgesagt_engine.mjs) that reproduces the exact Kurzgesagt – In a Nutshell visual style.

1. STAGE, GRADIENTS & LIGHTING
- Use a PerspectiveCamera (FOV 32°) with unlit flat-vector materials (AmbientLight 1.0) over multi-stop vertical gradient skies (#110320 -> #6FC2E6 -> #0AFCD7) or deep-space #0F0253 / #000000 backdrops.
- Add twinkling starfields (createStarfield) at Z=-6 and additive radial glow shaders around energy cores, stars, and singularities.

2. OUTLINE-FREE ROUNDED GEOMETRY & CHARACTERS
- Never use harsh black outlines on characters or props. Define all silhouettes with rounded capsules, spheres, and circles using vibrant 2-tone cel shading.
- Construct the mascot bird with createKurzgesagtBird (includes #F41C78 head + teardrop crest, #610885 capsule body, #2D1896/#4B2BE0 wings, large white circular eyes, and rounded #FF9800 beak, legs, and feet).
- Construct cel-shaded planets with createAnimatedEarth or createCelPlanet (atmospheric cyan halos, #029CFF oceans, rounded continents, polar caps, and clouds).

3. MOTION, CAMERA & PACING
- Structure the 55s–60s video in 1.5s–3.0s beats: Hook -> Analogy/Option Pills -> Scale Shift (cosmic to microscopic) -> Escalation/Force Arrows -> Philosophical Twist.
- Drive all camera zooms and whip-pans with easeOutQuint, and pop-in UI/props with easeOutBack overshoot at a fluid 60 fps.

4. TYPOGRAPHY, SAFE ZONES & 3D-TO-2D ALIGNMENT
- Enforce KG_SAFE_ZONES strictly: keep top titles/pills in y=0..420px, all hero 3D subjects/orbs/arcs inside y=440..1520px, and lower-third subtitles in y=1540..1820px.
- Never hardcode 2D pixel coordinates for overlays attached to 3D meshes (e.g., space helmets, callout pins); always use projectToScreen(object3D, camera).
- Render bold geometric sans-serif titles with crisp white/cyan outlines (drawOutlinedTitle), rounded pill badges (drawPill), and centered lower-third white subtitles with a clean dark outline (drawSubtitle).

5. REFERENCE VERIFICATION & REWORK LOOP (MANDATORY)
- Before coding, inspect ./ref/kg_ref_01*.png through ./ref/kg_ref_14*.png.
- After rendering, extract 6–8 frames and verify side-by-side against ./ref/kg_ref_*.png for: (a) outline-free rounded geometry, (b) vibrant multi-stop gradients & 2-tone cel shading, (c) additive radial glows, (d) zero HUD/subject overlap & exact 3D-to-2D overlay alignment, and (e) fluid 60 fps quintic/spring motion.
- If any frame diverges from ./ref/kg_ref_*.png, rework the scene/shaders/rig in ./kurzgesagt_engine.mjs or scene.mjs, re-render, and re-verify until all checks pass.
```

---

## 12. Mandatory Layout, Projection & Rendering Laws (Anti-Bug Rules)

Every rule below was codified from real production iterations to prevent recurring visual, layout, and pipeline failures:

1. **Law of 9:16 Safe Zones (`KG_SAFE_ZONES`)**:
   - **Top HUD Zone (`y = 0 .. 420px`)**: Reserved exclusively for display titles and stacked pill badges (`y = 185–340px`). Never place hero birds, suns, or planetary arcs above `y = 440px` (remember camera zooms pull objects closer to top/bottom edges—verify at the tightest `cam.z`!).
   - **Hero Stage Zone (`y = 440 .. 1520px`)**: All primary 3D characters, planets, sun arcs, and split-screen comparisons must remain inside this band.
   - **Lower-Third Subtitle Zone (`y = 1540 .. 1820px`)**: Reserved for 1–2 line word-wrapped subtitles (`drawSubtitle`). Keep character faces and key visual evidence above `y = 1520px`.
2. **Law of 3D-to-2D Overlay Projection (`projectToScreen`)**:
   - Never hardcode 2D canvas `(x, y)` coordinates for any 2D overlay attached to a 3D mesh (such as a glass space helmet, magnifying lens, or pointer pin).
   - Always call `projectToScreen(mesh, camera, 1080, 1920)` after `mesh.updateMatrixWorld(true)` so bobbing, zooming, and scaling stay pixel-locked to the 3D object.
3. **Law of Standardized 2D HUD Primitives**:
   - Always use `drawOutlinedTitle`, `drawPill`, `drawSubtitle`, `drawCurvedArrow`, `drawStraightArrow`, and `drawGlassBubble` from `kurzgesagt_engine.mjs` so typography, drop shadows, rounded `lineJoin`, and pill specular bands remain consistent across all beats.
4. **Law of Deterministic 60 fps Rendering**:
   - Never capture frames via `requestAnimationFrame` in headless browsers (causes dropped frames and timing drift). Expose `window.renderFrame(frameIndex)` computing exact `t = frameIndex / 60`, render WebGL (`preserveDrawingBuffer: true`) + 2D HUD onto a single `1080×1920` output canvas, and pipe PNG buffers directly into `ffmpeg -f image2pipe -vcodec png -r 60 -i -` (`-pix_fmt yuv420p -crf 18 -movflags +faststart`).
   - Log progress every `120` frames (2 seconds of video) so stalled renders are immediately visible.
5. **Law of Windows Tooling Reliability**:
   - On Windows PowerShell where `npm.ps1` may be blocked by execution policy, always invoke `npm.cmd` with `--no-audit --no-fund --fetch-timeout=15000` so package installs never hang indefinitely.
   - Use `puppeteer-core` pointing to the local system Chrome/Edge binary rather than downloading a redundant Chromium binary.
