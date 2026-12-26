# Zack D. Films 3D Explainer & Physics-Cutaway Blueprint

A complete frame-by-frame reverse-engineering, 3D PBR code-reproduction specification, and keyframe verification guide synthesized from five reference YouTube Shorts:
1. **`ciIAcD4eXsI`** — *Shooting Ancient Armor* (`29.49s`, `1296×2304`, `30 fps`)
2. **`wUWuhmvibfs`** — *Firing Squad Blank Bullet* (`26.89s`, `2160×3840`, `30 fps`)
3. **`w7PGmnhNUMY`** — *Safety Coffins / Buried Alive* (`35.46s`, `1296×2304`, `30 fps`)
4. **`tXfQ6cFf9Ek`** — *Loaded Dice / Cheating* (`38.96s`, `2160×3840`, `30 fps`)
5. **`lptq1-6G5ZM`** — *Counterfeit $100 Bills* (`29.56s`, `2160×3840`, `30 fps`)

---

## 1. Core Visual Identity & Technical Specs

| Parameter | Specification |
|---|---|
| **Resolution & Aspect** | `1080 × 1920` / `2160 × 3840` (9:16 vertical) |
| **Frame Rate** | `30 fps` (`29.97` / `30000/1001`) |
| **Duration Window** | `26s – 39s` (hyper-tight `1.0s – 2.5s` visual beats) |
| **Core Aesthetic** | Bright, high-clarity 3D PBR explainer simulations: daylight sky cycloramas, geological soil cutaways, macro tabletop props, slow-motion bullet/physics simulations, and glowing `#E34644` shockwave/force overlays |

---

## 2. Frame-by-Frame Breakdown of the 5 Reference Shorts

1. **`ciIAcD4eXsI` (*Ancient Armor vs. Bullets*, 29.49s)**:
   - Bright blue sky cyclorama (`#12A2FD -> #A8D8F8`) over infinite pale studio floor.
   - Slow-motion bullet impact with molten orange spark splash, chainmail vs. sword clash, **glowing red concentric shockwave rings (`#E34644`)** visualizing blunt-force dispersion on plate armor, and arrow penetration tests.
2. **`wUWuhmvibfs` (*Firing Squad Blank*, 26.89s)**:
   - Desert sand cyclorama, slow-motion parallel bullet volley (blank round vanishing mid-flight), over-the-shoulder rifle loading, impact particle burst, and **ghostly transparent double-exposure crossfade** into a dimly lit bedroom.
3. **`w7PGmnhNUMY` (*Safety Coffins*, 35.46s)**:
   - **3D Geological Soil Cutaway**: Cross-sectioned brown earth strata (`#5C3419`) beneath green grass & blue sky (`#12A2FD`), revealing the buried coffin interior, upright skeleton with scratch marks, and the rope-and-brass-bell mechanism ringing above ground.
4. **`tXfQ6cFf9Ek` (*Loaded Dice*, 38.96s)**:
   - **Macro Tabletop Studio**: Warm oak wood table (`#A97443`) with realistic specular window reflections, macro hand dropping a nail into a drilled die, **glowing thermal heat shader (`#FF5E3A`)** melting one side inside an oven, knife shaving a die face, and slow-motion physics roll.
5. **`lptq1-6G5ZM` (*Counterfeit $100*, 29.56s)**:
   - **Blueprint Grid Studio (`#1B4B8A`)** transitioning into a **3D convenience store**: tweezers dipping a `$1` bill into red solvent, printer outputting `$100`, counterfeit pen test, UV scanner glowing purple, and police handcuffs.

---

## 3. Scripting Flow & Narrative Architecture

1. **Hypothetical / Visual Hook (`0s – 3s`)**: Immediate action ("If you shot at ancient armor...", "Imagine waking up...") with a close-up 3D prop or weapon in frame.
2. **Slow-Motion Mechanics (`3s – 12s`)**: Drop into bullet-time or macro close-up to show *why* something happens (shockwave rings, melting die, solvent dissolving ink).
3. **Historical / Technical Turn (`12s – 24s`)**: Cut to a cutaway, comparison, or counter-example (`But in the 19th century...`, `So as a solution...`).
4. **Consequence & Punchline (`24s – 39s`)**: Deliver the final test or twist (UV scanner catches fake, bell rings, arrow pierces mail) with zero wasted frames.

---

## 4. Scene Structure, Lighting & Materials

- **Tone Mapping & Shadows**: `ACESFilmicToneMapping` (`exposure: 1.05`), `PCFSoftShadowMap` (`2048×2048`).
- **Lighting**: High-clarity daylight `HemisphereLight(0xdff2ff, 0x8b7355, 0.95)` + crisp `DirectionalLight(0xfffaf0, 1.45)` for clean, legible silhouettes even at mobile sizes.
- **Materials**:
  - **Stylized-Realistic PBR**: Clean skin/clothing with subtle plastic-toy sheen (`roughness: 0.45–0.75`), brushed steel armor (`metalness: 0.8, roughness: 0.35`), copper bullets (`metalness: 0.85, roughness: 0.28`).
  - **Visual Explainer Overlays**: Additive concentric red shockwave rings (`#E34644`) and thermal orange-red emission (`#FF5E3A`) to make invisible physics (force, heat) instantly visible.

---

## 5. Camera Movement, Typography & Pacing

- **Camera**: `PerspectiveCamera(38)` with fast `easeOutCubic` whip-pans/zooms between macro and wide shots, plus decaying impact camera shake on hits/explosions.
- **Subtitles**: Centered lower-third (`~75%` Y), clean white sans-serif (`Montserrat` / `Roboto` SemiBold) with crisp thin `#000000` outline, 2–5 words per beat.
- **Pacing**: `1.0s – 2.5s` per cut; alternate between macro close-ups, slow-motion physics, and medium character shots.

---

## 6. Keyframe Reference Library (`/ref`)

Fourteen full-resolution ground-truth PNGs are stored in [`ref/`](ref/) (`zdf_ref_01`–`zdf_ref_14`):

| File | Source Short | Timestamp | What It Verifies |
|---|---|---|---|
| `zdf_ref_01_v1_bullet_impact_spark.png` | `ciIAcD4eXsI` | `4.5s` | Slow-motion bullet impact on steel armor with molten orange spark splash |
| `zdf_ref_02_v1_red_force_rings_armor.png` | `ciIAcD4eXsI` | `15.0s` | Glowing concentric red (`#E34644`) blunt-force shockwave rings on plate armor |
| `zdf_ref_03_v1_arrow_chainmail_penetration.png` | `ciIAcD4eXsI` | `27.5s` | Chainmail physics + glowing red impact point on arrow penetration |
| `zdf_ref_04_v2_slowmo_bullet_volley.png` | `wUWuhmvibfs` | `2.5s` | Slow-motion parallel copper bullets against bright sky cyclorama |
| `zdf_ref_05_v2_desert_firing_squad_wide.png` | `wUWuhmvibfs` | `8.5s` | Wide desert firing squad staging, crisp daylight shadows & rifle kickback |
| `zdf_ref_06_v2_ghostly_crossfade_room.png` | `wUWuhmvibfs` | `19.5s` | Transparent double-exposure crossfade from exterior to bedroom |
| `zdf_ref_07_v3_underground_coffin_cutaway.png` | `w7PGmnhNUMY` | `3.5s` | 3D soil strata cutaway (`#5C3419`) showing buried coffin & suit character |
| `zdf_ref_08_v3_skeleton_coffin_scratches.png` | `w7PGmnhNUMY` | `14.5s` | Upright coffin with 3D skeleton & interior scratch marks on wood |
| `zdf_ref_09_v3_brass_bell_cutaway.png` | `w7PGmnhNUMY` | `33.5s` | Mechanical brass bell & pulley ringing above soil cutaway |
| `zdf_ref_10_v4_macro_die_nail_wood.png` | `tXfQ6cFf9Ek` | `0.5s` | Macro tabletop die & nail on warm oak wood (`#A97443`) with soft shadows |
| `zdf_ref_11_v4_thermal_glow_melting_die.png` | `tXfQ6cFf9Ek` | `16.5s` | Emissive thermal orange-red glow (`#FF5E3A`) heating & melting a die |
| `zdf_ref_12_v4_knife_shaving_macro.png` | `tXfQ6cFf9Ek` | `29.0s` | Extreme macro knife blade shaving a die corner with clean studio lighting |
| `zdf_ref_13_v5_solvent_bill_dissolve.png` | `lptq1-6G5ZM` | `1.5s` | Tweezers dipping `$1` bill into red solvent over `#1B4B8A` blueprint grid |
| `zdf_ref_14_v5_uv_scanner_counterfeit.png` | `lptq1-6G5ZM` | `26.5s` | Stylized-realistic 3D character in retail store interior with shallow DOF |

---

## 7. AI Agent Visual Verification & Rework Protocol

Before delivering any generated 3D video, the AI agent **must** verify it against [`ref/`](ref/):

1. **Pre-Build Inspection**: Read at least 4–6 `zdf_ref_*.png` files matching your scene type (Sky Cyclorama, Soil Cutaway, Macro Tabletop, or Blueprint/Interior).
2. **Post-Render Frame Extraction**: Extract 6–8 frames across Hook, Slow-Mo Physics, Cutaway/Overlay, and Climax.
3. **Side-by-Side Pass/Fail Checklist**:
   - **High-Clarity Daylight / Studio Lighting**: Are subjects brightly and cleanly lit (`HemisphereLight` + `DirectionalLight`) rather than muddy or underexposed?
   - **Physics & Force Overlays**: Do impacts/heat use glowing concentric `#E34644` shockwave rings or `#FF5E3A` thermal shaders?
   - **Cutaway / Macro Realism**: Do cross-sections show layered soil/props and macro shots show crisp wood/metal speculars and shallow DOF?
   - **Subtitles & Pacing**: Are captions centered lower-third white with a crisp `#000000` outline, and cuts tight (`1.0s–2.5s`)?
4. **Mandatory Rework Rule**: If **any** element diverges from `ref/zdf_ref_*.png`, the agent **must** update [`zackd_3d_engine.mjs`](zackd_3d_engine.mjs) / shaders / camera, re-render, and re-verify until all checks pass.

---

## 7.5 Production Laws & Anti-Regression Rules (Learned from Field Iterations)

Follow these non-negotiable rules in every generated 3D explainer to prevent rigging, prop-holding, camera, and lighting defects:

1. **Real Rigged Characters & Assets (No Primitives or Robots)**
   - Always load real rigged `.glb` humanoid/animal characters (`GLTFLoader` + `THREE.AnimationMixer`), preferring human rigs (e.g. Ready Player Me / Mixamo) rather than primitive capsule figures or robotic avatars unless the script explicitly calls for a robot.
   - Normalize every loaded character with `normalizeCharacterHeight(obj, targetHeight)` and snap `min.y` to `0`.
   - Always resolve bones via `findBone(bones, suffix)` (handles `GLTFLoader` colon-stripping such as `mixamorig:RightHand` -> `mixamorigRightHand`).
   - Always call `saveRestPose(model)` at load time and `restoreRestPose(restMap)` before applying per-frame bone overrides so rotations never accumulate.

2. **World-Space Bone Aiming & Natural Grounded Collapse Poses**
   - Never guess raw Euler angles on Mixamo/RPM limbs (local bone roll varies per rig). Use `aimBoneWorld(bone, childBone, targetWorldDir)` to orient arms, forearms, legs, and feet in world space.
   - For **fell-down / collapsed poses**, never overwrite `LeftUpLeg` / `RightUpLeg` with raw `.rotation.set(...)` (which flips legs upward over the torso on rigs with 180° leg bind-roll). Instead, pitch the root onto the ground (`y ≈ 0.11`) and use `aimBoneWorld` on `UpLeg -> Leg -> Foot` and `Arm -> ForeArm -> Hand` along the ground plane (`y ≈ -0.03 to -0.06`) so limbs rest flush on the surface.

3. **Handheld Prop & Pistol-Grip Rules**
   - **Realistic Scale**: Scale handheld props to match the character's hand (`~0.62` for a 9mm handgun) so the grip fits the palm without clipping through the wrist.
   - **Hand Behind Prop**: Seat the prop slightly forward (`+Z` relative to `RightHand` world position) so the palm sits cleanly behind the grip rather than intersecting or sitting in front of it. Keep raised arms near `z ≈ 0` to `-0.05` so the hand doesn't loom into the camera.
   - **Hollow Trigger Guard & Finger Placement**: Build a real hollow trigger guard (`guardBottom` + `guardFront` + `trigger` inside). Reach `Index1–3` inside the trigger hole onto the trigger; apply **pure `rotation.z` curl** (`curlFingerPure`) on `Middle`, `Ring`, and `Pinky` (preserving rest-pose `x`/`y` without side splay); and spread `Thumb1–3` cleanly across the near-side grip panel.

4. **Sky Dome, IBL Reflections, Shadows & Ground Detail**
   - Pair `createSkyCyclorama` with `createSkyDome` (`BackSide`) so upward-looking shots (`+Y`) never lose the `#12A2FD -> #A8D8F8` gradient.
   - Enable `RoomEnvironment` + `PMREMGenerator` (`scene.environment`) plus a subtle front-fill `DirectionalLight` so metallic copper bullets (`LatheGeometry` via `createSlowMoBullet`) and gunmetal slides never turn dark in shadow.
   - Set directional shadow frustum bounds (`±12m`+) to cover all ground zones, and tile procedural ground/paving `CanvasTexture`s (`repeat: 140×140`, `anisotropy: 8`) to avoid blocky textures.

5. **Camera Tracking, Occlusion & Shockwave Sizing**
   - Lock the camera directly onto `bullet.position` during fast sky bullet-time rather than using independent `easeOutCubic` keyframes that can drift out of tight `9:16` FOV.
   - Keep background clouds at `z <= -15` and place ground-impact cameras cleanly outside tree canopies (`z >= 3.8`).
   - Keep additive `#E34644` shockwave planes compact (`1.3m–1.45m`, `uIntensity <= 0.95`) so concentric rings remain crisp crimson rather than washing out to white/pink.

6. **Mandatory Pre-Render Keyframe Smoke Test**
   - Before running a full 30 fps render (`840+` frames), always render 3–5 critical keyframes (Scene 1 grip, slow-mo bullet, impacts, final collapse) in `frames_test/` and visually inspect them with `read_file` to confirm zero clipping, occlusion, or framing defects.

---

## 8. Reusable 3D Explainer Engine

A modular Three.js ES module implementing this exact specification is provided at [`zackd_3d_engine.mjs`](zackd_3d_engine.mjs), exporting `createZDFStage`, `createSkyCyclorama`, `createSkyDome`, `createShockwaveRingMaterial`, `createSlowMoBullet`, `ZDFCameraRig`, `easeOutCubic`, `findBone`, `collectRigBones`, `saveRestPose`, `restoreRestPose`, `normalizeCharacterHeight`, `aimBoneWorld`, and `curlFingerPure`.

---

## 9. Master 1:1 Reproduction Prompt (Copy-Paste Ready)

```text
Build a 1080×1920 (9:16 vertical), 30 fps 3D physics-explainer video purely in code using Three.js (building on ./zackd_3d_engine.mjs) that reproduces the exact Zack D. Films visual style.

1. STAGE, LIGHTING & PBR MATERIALS
- Enable ACESFilmicToneMapping (exposure 1.05) and PCFSoftShadowMap (2048×2048).
- Light with bright HemisphereLight(0xdff2ff, 0x8b7355, 0.95) and DirectionalLight(0xfffaf0, 1.45) over a matching stage:
  (A) Sky Cyclorama (#12A2FD -> #A8D8F8) + infinite studio floor.
  (B) 3D Soil Cutaway (#5C3419 earth strata beneath green grass & sky).
  (C) Macro Oak Tabletop (#A97443) or Blueprint Grid (#1B4B8A).
- Render stylized-realistic PBR props (armor steel, copper bullets, wood, glass) and visualize invisible forces using additive concentric red shockwave rings (#E34644) or thermal heat-glow shaders (#FF5E3A).

2. CAMERA, PACING & SUBTITLES
- Use PerspectiveCamera(38) with fast easeOutCubic whip-pans/zooms, slow-motion bullet-time sequences, and decaying impact camera shake.
- Cut tightly every 1.0s–2.5s: Visual Hook -> Slow-Mo Mechanics -> Cutaway/Turn -> Final Consequence.
- Render centered lower-third white sans-serif subtitles with a crisp #000000 outline, 2–5 words per beat.

3. REFERENCE VERIFICATION & REWORK LOOP (MANDATORY)
- Before coding, inspect ./ref/zdf_ref_01*.png through ./ref/zdf_ref_14*.png.
- After rendering, extract 6–8 frames and verify side-by-side against ./ref/zdf_ref_*.png for: (a) bright studio/daylight clarity, (b) glowing red shockwave / thermal shaders, (c) cutaway/macro PBR detail, and (d) crisp outlined subtitles & tight 30 fps pacing.
- If any frame diverges from ./ref/zdf_ref_*.png, rework the scene/shaders/camera in ./zackd_3d_engine.mjs, re-render, and re-verify until all checks pass.
```
