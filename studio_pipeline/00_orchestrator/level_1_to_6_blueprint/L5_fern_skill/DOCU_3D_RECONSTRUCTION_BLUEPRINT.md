# Cinematic 3D Documentary Reconstruction Blueprint (3D-Only Spec)

A complete frame-by-frame reverse-engineering, 3D PBR code-reproduction specification, and keyframe verification guide extracted **exclusively from the 3D animated portions** of four reference documentaries:
1. **`aVA7aXOH1pk`** — *Trump Rally 3D Crime-Scene Reconstruction* (`1920×960`, `25 fps`, 3D portions: `0:00–0:20`, `0:50–1:25`, `1:50–2:35`, `3:00–3:15`, `5:00–5:30`)
2. **`PmtFtWVrxFE`** — *Fern — Anonymous / D3f4ult 3D Mannequin Hacker* (`1920×818`, `25 fps`)
3. **`VKXQnBlzqzs`** — *Operation Anthropoid 3D Historical Diorama* (`1920×960`, `25 fps`)
4. **`LZkl0_9xFOU`** — *Xbox Underground 3D Crime Documentary* (`1920×818`, `25 fps`)

---

## 1. Core 3D Visual Identity & Technical Specs

| Parameter | Specification |
|---|---|
| **Resolution & Aspect** | Widescreen `1920 × 818` (`2.35:1`) / `1920 × 960` (`2.0:1`), or Portrait `1080 × 1920` (`9:16` Shorts/Reels) |
| **Frame Rate** | `25 fps` cinematic cadence |
| **Rendering Pipeline** | Physically Based Rendering (PBR) with `ACESFilmicToneMapping` (`exposure: 1.05`), `PCFSoftShadowMap` (`2048×2048`), `PMREMGenerator` + `RoomEnvironment` reflections, exponential atmospheric fog, and shallow Depth-of-Field (`EffectComposer` + `BokehPass` + `OutputPass`) |
| **Three Sub-Modes** | (1) **White-Clay Architectural** (`#E9E4E6` world + selective `#D93829` red focal actor), (2) **Faceless Mannequin Noir** (smooth ceramic/matte-skin bald faceless figures in dual-gel lighting), (3) **Volumetric Spotlight Diorama** (dark void + gobo/crimson key lights) |

---

## 2. 3D-Only Breakdown of the 4 Reference Videos

1. **`aVA7aXOH1pk` (White-Clay Architectural + Selective Color)**:
   - Entire environment (crowd, bleachers, stage, water tower, trees) is shaded in matte off-white/light-gray clay (`#E9E4E6`) with cool misty sky fog (`#A1B5CC`).
   - Only narrative-critical elements carry color: **bright crimson-red (`#D93829`)** figures, focal doors, and (only when illustrating ballistics/routes) thin **glowing red/blue 3D trajectory sightlines**.
2. **`PmtFtWVrxFE` (Faceless Mannequin Noir/Cyber)**:
   - Smooth **ceramic-white bald faceless mannequins** (`#EAECEF`, zero eyes/mouth) wearing dark suits/uniforms (`#1F242D` / `#131D2E`), cobalt ties (`#2563EB`), or red t-shirts.
   - Moody rooms lit by **dual-gel contrast**: cool cyan/blue monitor glow (`#38BDF8`) on the front/desk vs. warm amber/red (`#F59E0B` / `#B91C1C`) rim light, plus 3D wireframe-to-solid room reveals and macro hand close-ups.
3. **`VKXQnBlzqzs` (Volumetric Spotlight & Gobo Diorama)**:
   - Pitch-dark `#0B0605` void isolating key props (vintage radio with dappled tree-leaf gobo shadows, crimson-backlit desk, lone glowing red bed in darkness) under tight volumetric spotlights.
4. **`LZkl0_9xFOU` (Colored-Gel Mannequin & Hardware Diorama)**:
   - Faceless matte-skin mannequins (`#D9B39C`) in strong **amber/magenta/emerald-green gel lighting**, macro 3D close-ups, and nocturnal suburban dioramas.

---

## 3. Scripting Flow & Shot Grammar

1. **Spatial Establish (`2.5s – 4.5s`)**: Slow aerial crane or architectural reveal establishing the 3D geography or room layout.
2. **Actor Introduction (`2.5s – 4.0s`)**: Low-angle or over-the-shoulder shot of the bald faceless mannequin (or selective-red clay figure) lit by strong rim/monitor contrast.
3. **Tactile Detail / Macro (`1.5s – 3.0s`)**: Shallow-DOF close-up on an articulated 5-fingered hand holding a tool/pen, typing, or interacting with an object.
4. **Trajectory / Reconstruction (`3.0s – 5.0s`)**: Pull back to reveal the aftermath, gallery, or nocturnal exterior diorama.

---

## 4. Production Laws: Character Rigs, Animation, Lighting & Props (Mandatory)

Follow these non-negotiable engineering rules to avoid common 3D defects:

### A. Character Rigging & Bald-Head Mannequin Law
1. **Use Real Articulated Bald Mannequin Rigs**: Always prefer sleek, articulated, bald-head humanoid `.glb` rigs (e.g., Mixamo `Xbot.glb`) over primitive capsules or stylized/armored characters.
2. **Skeleton Normalization Order**: Always call `mixer.setTime(0)` and `model.updateMatrixWorld(true)` **before** measuring `Box3().setFromObject(model)` and scaling (`model.scale.multiplyScalar(height / size.y)`). Rigs with `0.01` `Armature` root scale will otherwise vanish or blow up. Use `normalizeCharacterRig()` from `docu_3d_engine.mjs`.
3. **GLTF Bone Name Sanitization**: Three.js `GLTFLoader` strips colons (`:`) via `PropertyBinding.sanitizeNodeName` — e.g., `mixamorig:Head` becomes `mixamorigHead`, `mixamorig:Spine2` becomes `mixamorigSpine2`, `mixamorig:RightHandIndex1` becomes `mixamorigRightHandIndex1`. Never query bone names with colons.
4. **Natural Walk-to-Stride Sync (No Walking in Place)**: Whenever a `walk` animation plays, translate the character's world position along their exact facing vector (`yaw = Math.atan2(dx, dz)`) at a speed matching the clip's stride (`~1.0–1.25 m/s` for `Xbot.glb`) using `lerpVectors(start, end, u)`.

### B. Zero-Intersection Uniforms & Head-Locked Accessories
1. **Skin-Tight Uniforms via Vertex Colors**: Never place rigid cylinders/boxes around an animated torso or arms—they clip and do not match the body's sculpted shape. Use `applyUniformVertexColors()` in `docu_3d_engine.mjs` to color `SkinnedMesh` vertices by `skinIndex` (keeping head, neck, and hands ceramic `#EAECEF` while coloring torso, arms, and legs `#131D2E`).
2. **Bone-Locked Hats & Badges**: Attach hats/caps directly to `mixamorigHead` and badges to `mixamorigSpine2` (scaling attachment groups by `100` when inside a `0.01`-scale Mixamo armature). Elevate and size caps cleanly above the skull (`y = 0.16–0.21m`, `radius = 0.12–0.14m`) so **zero white skull pokes through**.

### C. Hand-Held Props, Bone Posing & Fixed Surface Lines
1. **Stop Mixer Before Manual Bone Posing**: If you manually pose an arm/hand (`rightArm.rotation.set(...)`), call `cutterChar.mixer.stopAllAction()` first so an idle/walk clip never overwrites your bone rotations.
2. **Zero-Gap Hand Grips**: Never place a held pen/tool in `model` space or at the wrist. Attach it directly to the finger knuckle bone (`mixamorigRightHandIndex1` or `mixamorigRightHandMiddle1`) inside the curled finger loop, and curl `Index1–3`, `Middle1–3`, `Ring1–2`, `Pinky1–2`, and `Thumb1–2`.
3. **Fixed Surface Lines (Drawing/Cutting)**: When a hand draws or cuts a line on a painting/wall, keep the line's X/Z coordinates **strictly fixed** on the surface (`FIXED_LINE_X`). Adjust the character's root `x/z` offset each frame so the pen tip stays locked to `(FIXED_X, tipY, z > frameDepth)` in front of the frame without clipping, and grow **only** the line's length downward to `tipWorldPos.y`.

### D. SpotLight Targeting, Clean Surfaces & Portrait Framing
1. **Always Add SpotLight Targets to Scene**: In Three.js, `SpotLight.target` defaults to `(0, 0, 0)` and is not in the scene graph. Always set `light.target.position.set(...)` AND call `scene.add(light.target)` (handled automatically by `createDualGelRig()`). Use `decay = 1.0` with calibrated intensities (`10–26`).
2. **No Unwanted Debug/Trajectory/Mesh Lines**: Only render `createTrajectoryLaser` or wireframe overlays when a shot explicitly depicts a trajectory/wireframe reveal. Keep architectural walks and clean gallery interiors free of stray lines or wireframe grids.
3. **Portrait (`9:16`) Framing Margin**: Because `1080×1920` (`0.5625` aspect) has a narrow horizontal FOV, pull `camera.z` back slightly or adjust `lookX` for edge-entering actions (like a hand reaching from the left edge) so limbs and props stay cleanly inside the frame.

---

## 5. Camera Movement & Pacing

- **Framing**: Widescreen `2.35:1` (`1920×818`), `2.0:1` (`1920×960`), or Portrait `9:16` (`1080×1920`).
- **Motion**: Slow, deliberate `easeInOutSine` dolly push-ins, gentle orbital arcs, and subtle organic handheld micro-drift (`~0.008` units). Never snappy or cartoony.
- **Lens**: Telephoto `38mm–85mm` feel (`FOV 25°–38°`) with shallow Depth-of-Field (`BokehPass`) blurring distant backgrounds.

---

## 6. Keyframe Reference Library (`/ref` — 3D-Only)

Fourteen full-resolution `1920×960` / `1920×818` ground-truth 3D keyframes are stored in [`ref/`](ref/) (`d3d_ref_01`–`d3d_ref_14`):

| File | Source Video | Timestamp | What It Verifies |
|---|---|---|---|
| `d3d_ref_01_v1_clay_aerial_site.png` | `aVA7aXOH1pk` | `3.0s` | Aerial white-clay 3D site reconstruction with soft AO shadows & atmospheric fog |
| `d3d_ref_02_v1_red_shooter_white_roof.png` | `aVA7aXOH1pk` | `34.0s` | Selective crimson-red low-poly shooter on matte white roof, shallow-DOF water tower |
| `d3d_ref_03_v1_clay_stage_flag.png` | `aVA7aXOH1pk` | `90.0s` | White-clay crowd & bleachers vs. black Secret Service suits & colored flag |
| `d3d_ref_04_v1_trajectory_sightlines.png` | `aVA7aXOH1pk` | `176.0s` | Thin glowing red & blue 3D bullet trajectory sightlines over white-clay aerial map |
| `d3d_ref_05_v2_mannequin_suit_rim.png` | `PmtFtWVrxFE` | `12.0s` | Ceramic-white faceless mannequin in textured charcoal suit + cobalt tie, frosted glass |
| `d3d_ref_06_v2_red_shirt_desk_monitors.png` | `PmtFtWVrxFE` | `104.0s` | Over-the-shoulder faceless mannequin in red t-shirt at dual cyan/blue monitors |
| `d3d_ref_07_v2_mannequin_keyboard_closeup.png` | `PmtFtWVrxFE` | `450.0s` | Shallow-DOF macro of ceramic mannequin hand typing on backlit keyboard |
| `d3d_ref_08_v2_wireframe_room_reveal.png` | `PmtFtWVrxFE` | `612.0s` | Architectural 3D wireframe room reveal lit by overhead practical pendant |
| `d3d_ref_09_v3_crimson_backlight_desk.png` | `VKXQnBlzqzs` | `198.0s` | Silhouetted 3D figure at desk backlit by dramatic crimson volumetric light |
| `d3d_ref_10_v3_red_bed_void_spotlight.png` | `VKXQnBlzqzs` | `857.0s` | Warm tungsten spotlight with dappled leaf-shadow gobos over vintage radio & books |
| `d3d_ref_11_v4_dual_gel_mannequins.png` | `LZkl0_9xFOU` | `41.0s` | Split-screen faceless mannequins (hair & glasses) in warm amber / cool magenta gels |
| `d3d_ref_12_v4_3d_xbox_hardware_closeup.png` | `LZkl0_9xFOU` | `124.0s` | Tactile 3D disassembled console hardware close-up with glowing green power ring |
| `d3d_ref_13_v4_green_monitor_hacker_room.png` | `LZkl0_9xFOU` | `870.0s` | Matrix-green monitor-lit hacker room with silhouette in dark foreground |
| `d3d_ref_14_v4_nocturnal_swat_diorama.png` | `LZkl0_9xFOU` | `1146.0s` | Nocturnal 3D suburban SWAT raid diorama (cool blue moonlight vs. warm porch light) |

---

## 7. AI Agent Visual Verification & Rework Protocol

Before delivering any generated 3D video, the AI agent **must** verify it against [`ref/`](ref/) and these checks:

1. **Pre-Build Inspection**: Read at least 4–6 `d3d_ref_*.png` files matching your target sub-mode.
2. **Fast Multi-Timestamp Pre-Check (Before Full Render)**: Render 3–4 single frames across start, mid, and end timestamps of animated shots first (takes ~4 seconds via Chrome CDP) to verify motion, intersections, and framing before committing to a full 600-frame render.
3. **Post-Render Frame Extraction**: Extract 6–8 frames across Establish, Actor Shot, Macro Detail, and Diorama Reveal.
4. **Side-by-Side Pass/Fail Checklist**:
   - **Bald Mannequin / Clay Aesthetic**: Are characters sleek bald faceless mannequins (`Xbot.glb`) or matte `#E9E4E6` clay with selective `#D93829` color?
   - **Zero Intersections & Bone-Locked Gear**: Do hats clear the skull and move with `mixamorigHead`? Do uniforms match the exact body shape via `applyUniformVertexColors`?
   - **Natural Walk & Hand-Held Props**: Do walking characters translate across the floor in sync with their stride? Do hands grip pens/tools directly inside curled fingers with zero gap, and do drawn lines stay fixed on the canvas?
   - **Dual-Gel / Rim Lighting**: Are all `SpotLight` targets added to the scene (`scene.add(light.target)`) with strong cool/warm rim separation?
   - **Framing, DOF & Clean Surfaces**: Is the aspect (`2.35:1`, `2.0:1`, or `9:16`) clean with shallow DOF and zero stray wireframe/trajectory lines where not wanted?
5. **Mandatory Rework Rule**: If **any** element diverges from `ref/d3d_ref_*.png` or fails any check above, the agent **must** update [`docu_3d_engine.mjs`](docu_3d_engine.mjs) / scene lighting / bone poses, re-render, and re-verify until all checks pass.

---

## 8. Reusable 3D Documentary Engine & Windows Rendering Notes

- **Engine**: [`docu_3d_engine.mjs`](docu_3d_engine.mjs) exports `DOCU3D_PALETTE`, `createDocu3DStage`, `createClayWorldMaterial`, `normalizeCharacterRig`, `applyUniformVertexColors`, `createFacelessMannequin`, `createDualGelRig`, `createTrajectoryLaser`, `DocuCameraRig`, and `easeInOutSine`.
- **Windows / Headless Rendering**: If `npm` encounters `UNABLE_TO_VERIFY_LEAF_SIGNATURE` or `npm.ps1` execution-policy blocks, download `three` via Windows `curl.exe` (Schannel) and drive headless Chrome directly over Node 22's built-in `WebSocket` CDP client (`Page.captureScreenshot`) + `ffmpeg`.

---

## 9. Master 1:1 Reproduction Prompt (Copy-Paste Ready)

```text
Build a 1920×818 (2.35:1 widescreen), 1920×960 (2.0:1), or 1080×1920 (9:16 portrait), 25 fps cinematic 3D documentary reconstruction purely in code using Three.js (building on ./docu_3d_engine.mjs) that reproduces the exact 3D visual style of the reference videos.

1. RENDERING, LIGHTING & COLOR
- Enable ACESFilmicToneMapping (exposure 1.05), PCFSoftShadowMap (2048×2048), PMREMGenerator RoomEnvironment reflections, and BokehPass shallow DOF.
- Always add SpotLight targets to the scene (scene.add(light.target)) and use decay 1.0.
- Choose the matching 3D sub-mode:
  (A) White-Clay Architectural: Matte #E9E4E6 clay environment + #A1B5CC atmospheric fog + selective #D93829 crimson focal actor.
  (B) Faceless Mannequin Noir: Sleek bald-head faceless mannequins (Xbot.glb normalized via normalizeCharacterRig) with skin-tight vertex-colored uniforms (applyUniformVertexColors), bone-locked hats on mixamorigHead (zero skull intersection), and stride-synced walking under a Dual-Gel SpotLight rig (#38BDF8 key vs. #F59E0B / #B91C1C rim).
  (C) Volumetric Diorama: #0B0605 void with tight warm tungsten spotlights, crimson rim, and finger-attached props (mixamorigRightHandIndex1) tracing fixed lines on surfaces.

2. CAMERA & PACING
- Use a telephoto-leaning PerspectiveCamera (FOV 26°–38°) with shallow Depth-of-Field.
- Drive slow, deliberate 2.5s–5.0s shots using easeInOutSine dolly push-ins, orbital reveals, and subtle 0.008-unit handheld micro-drift at 25 fps.

3. REFERENCE VERIFICATION & REWORK LOOP (MANDATORY)
- Before coding, inspect ./ref/d3d_ref_01*.png through ./ref/d3d_ref_14*.png matching your sub-mode.
- Run a quick 3–4 frame multi-timestamp pre-check (start, mid, end of animated shots) before full rendering.
- After rendering, verify frames against ./ref/d3d_ref_*.png for: (a) bald mannequin & uniform fidelity with zero intersections, (b) stride-synced walking & zero-gap hand-held props with fixed surface lines, (c) dual-gel rim lighting & deep shadows, and (d) framing & shallow DOF.
- If any frame diverges, rework and re-verify until all checks pass.
```
