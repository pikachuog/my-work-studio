# `@forkedlives` 3D Procedural Animation Style Blueprint

A complete frame-by-frame reverse-engineering and 3D-code reproduction specification derived from three reference reels:
1. **Reel 1 (`DgGZ_31o1el`)** — *Clears Every Rock vs. Lets Him Fall* (`14.51s`, `1080×1920`, `60 fps`, `870` frames)
2. **Reel 2 (`DgTYdrZIW_9`)** — *Kids in Your Bed? Yes or No?* (`15.93s`, `1080×1920`, `60 fps`, `955` frames)
3. **Reel 3 (`Dgit5cRz12p`)** — *Who Carried Your Bag? Dad, You, or Both?* (`14.61s`, `1080×1920`, `60 fps`, `876` frames)

---

## 1. Core Visual Identity & Technical Specs

| Parameter | Specification |
|---|---|
| **Resolution & Aspect** | `1080 × 1920` (9:16 vertical), 60 fps (`r_frame_rate=60/1`) |
| **Duration Window** | `14.5s – 16.0s` (~870–960 frames) |
| **Rendering Style** | 2.5D minimalist procedural geometry in 3D space (orthographic or very low-FOV perspective camera, `FOV 15°–25°`) on an OLED pitch-black void |
| **Visual Metaphor** | Parallel-timeline ("forked lives") split-screen or multi-track comparison showing how one repeated parenting/life choice compounds across ages |
| **Color Coding** | Cool/neutral white (`#FFFFFF`) = baseline/parent; Dimmed slate (`#6B7280`) = background limbs / faded losing lanes; Signature Amber-Orange (`#F5881E` / `#FF8C18`) = emotional truth, resilience, or the winning/highlighted path |

---

## 2. Frame-by-Frame Breakdown of Reference Reels

### Reel 1: `DgGZ_31o1el` (14.51s — 2-Lane Side-Scroller)
- **0.0s – 2.5s (Age 5)**: Two stacked horizontal lanes (`CLEARS EVERY ROCK` top, `LETS HIM FALL` bottom). Shared centered `AGE 5` header above top lane. Top parent sweeps gray faceted rocks out of the child's path with an amber-brown broom (`FALLS: 0`). Bottom parent walks beside child; child trips over a rock, falls, and gets up (`FALLS: 0 -> 1`).
- **2.5s – 5.5s (Age 8 -> 12)**: Child's height and limb length scale up smoothly. Top lane continues sweeping rocks (`FALLS: 0`). Bottom lane child trips repeatedly (`FALLS: 1 -> 2 -> 3 -> 6`).
- **5.5s – 9.0s (Age 15 -> 18)**: Child nears adult height. Bottom lane hits `FALLS: 12`. At `~7.5s`, a white lollipop milestone signpost labeled `18` scrolls in on both lanes. Both parents stop at the `18` marker; the young adults step past it alone.
- **9.0s – 12.0s (Climax at Age 18)**:
  - **Top lane**: Young adult encounters an unswept rock, trips, falls flat on his face, and **does not get up**. `FALLS` ticks `0 -> 1` in coral-red (`#E05A5A`).
  - **Bottom lane**: Young adult trips, **turns glowing amber-orange (`#EB811E`) with orange spark particles**, springs back up immediately, and keeps walking.
- **12.0s – 14.51s (Moral & Inversion)**: Top header fades in word-by-word: `HE NEVER FELL.` (white) / `SO HE NEVER LEARNED TO GET UP.` (amber-orange). Bottom lane ambient background shifts to a warm dark-amber glow (`#2A1605` gradient). Top parent rushes past the `18` sign with the broom to sweep around the fallen adult.

### Reel 2: `DgTYdrZIW_9` (15.93s — 2-Lane Stationary Architectural Cross-Section)
- **0.0s – 3.0s (Setup, Age 4)**: Fixed 2-lane architectural cross-section: left room (child's single bed) separated by a vertical doorway frame from right room (parents' wide bed with two pillows and slate-gray blankets). Header: `KIDS IN YOUR BED?` (white) / `YES OR NO?` (amber-orange). Orange child walks into parents' bed (`YES`, `NIGHTS TOGETHER: 0 -> 449`) vs. stays in own bed (`NO`, `NIGHTS ALONE: 0 -> 449`). Bottom caption: `SOME PARENTS` -> `SAID YES.` -> `SOME SAID NO.`
- **3.0s – 10.5s (Time-Lapse Accumulation, Age 8 -> 14)**: Counters accelerate rapidly (`643 -> 1,105 -> 2,285 -> 4,169`) while `AGE` ticks `4 -> 8 -> 14`. In `YES`, the orange child sleeps sprawled between smiling parents (`^ ^` eyes). In `NO`, the orange child sleeps alone in the left room; parents have neutral/closed eyes (`- -`). Bottom captions: `EVERY NIGHT,` -> `FOR YEARS.`
- **10.5s – 13.0s (Inflection, Age 18)**: Counters lock at `5,110`. Orange child grows to adult height, packs a suitcase, and walks out of frame in both lanes. Bottom captions: `THEN HE` -> `GREW UP.`
- **13.0s – 15.93s (Climax & Quiet Hold)**: Header morphs to `ONE BED WAS FULL OF NIGHTS.` (white) / `ONE WAS QUIET FOR YEARS.` (amber-orange). Bottom caption: `NOW ONE BED` -> `FEELS TOO BIG.` In `YES`, parents hold hands over the empty orange pillow, smiling. In `NO`, parents sit apart staring forward; the child's bed holds an empty orange pillow.

### Reel 3: `Dgit5cRz12p` (14.61s — 3-Lane Diverging & Converging Path)
- **0.0s – 1.5s (Single Path -> Fork)**: Starts as a single glowing white horizontal line at center-Y. Parent and Age-6 child walk together. Smooth cubic-Bezier curves split the single line into 3 parallel horizontal tracks (`DAD`, `YOU`, `BOTH`). Header: `WHO CARRIED YOUR BAG?` (white) / `DAD, YOU, OR BOTH?` (amber-orange).
- **1.5s – 6.0s (Parallel Comparison, Age 6 -> 12)**: Dotted ticks scroll right-to-left along all 3 white tracks. Top (`DAD`): dad wears backpack. Middle (`YOU`): child wears backpack. Bottom (`BOTH`): both hold the bag between them.
- **6.0s – 10.5s (Terrain & Effort, Age 12 -> 18)**: Smooth undulating sine/Bezier hills scroll across all 3 tracks simultaneously, forcing characters to climb and descend—visually encoding struggle and shared weight.
- **10.5s – 14.61s (Age 40 Convergence & Highlight)**: At `AGE 40`, all 3 tracks **converge back** via cubic-Bezier curves into a single line at the right edge. Top two lanes (`DAD`, `YOU`) dim to cool gray (`#6B7280`). Bottom lane (`BOTH`) illuminates in **amber-orange (`#FB8922`)** with a thin **elliptical floor halo ring** around the pair. Header morphs to `SHE CARRIES IT` (white) / `THE WAY SHE LEARNED.` (amber-orange).

---

## 3. Scripting Flow & Narrative Architecture

Every video follows a tight **4-Act Emotional Arc** (~15 seconds total):

1. **Act I — The Hook & Fork (`0.0s – 2.5s`)**:
   - Present a universal binary/ternary choice in 4–7 words (`KIDS IN YOUR BED? YES OR NO?`).
   - Establish the spatial rule immediately (2 stacked lanes or 1-to-3 Bezier fork).
2. **Act II — Compounding Repetition (`2.5s – 9.0s`)**:
   - Advance `AGE` in discrete milestones (`4 -> 8 -> 14 -> 18` or `5 -> 8 -> 12 -> 15 -> 18` or `6 -> 12 -> 18 -> 40`).
   - Drive a live `tabular-nums` counter (`FALLS`, `NIGHTS TOGETHER`) or environmental obstacle (rocks, hills) to show cumulative impact.
3. **Act III — The Inflection Point (`9.0s – 11.5s`)**:
   - Introduce a visual boundary: `18` signpost, packing a suitcase, or `AGE 40` track convergence.
   - Remove the parent's direct intervention or separate the characters.
4. **Act IV — Climax, Color Inversion & Moral (`11.5s – 15.5s`)**:
   - Trigger the **Amber-Orange (`#F5881E`) Shift** on the resilient/meaningful outcome, dim the contrasting lane(s), and reveal the 2-line poetic takeaway (white line 1 + amber-orange line 2).
   - Hold `1.5s – 2.5s` for emotional resonance and loop-ability.

---

## 4. Scene Structure & 3D Spatial Layout (`1080 × 1920`)

Using a normalized vertical layout (top `Y = +1.0`, bottom `Y = -1.0` in orthographic space, or `1920px` height):

- **Top Safe Zone (`0% – 22%` from top, `0px – 420px`)**:
  - Pure pitch-black void (`#030303`).
  - Centered 2-line title/moral block (`~240px–340px` Y) + centered `AGE` label and large `AGE` number (`~360px–420px` Y).
- **Primary Stage (`22% – 78%` from top, `420px – 1500px`)**:
  - **2-Lane Layout**: Top lane (`420px – 940px`), `16px–24px` black divider gap, Bottom lane (`960px – 1480px`).
  - **3-Lane Layout**: Three evenly spaced horizontal tracks between `550px` and `1350px` Y (`~260px` vertical pitch per lane).
  - **Inside each lane**:
    - Top-left: Lane label (`CLEARS EVERY ROCK`, `YES`, `DAD`)
    - Top-right: Live counter (`FALLS 0`, `NIGHTS TOGETHER 5,110`)
    - Floor plane at `~78%` of lane height, leaving `~22%` below for **planar mirror reflections** and track tick marks.
- **Bottom Safe Zone (`78% – 100%` from top, `1500px – 1920px`)**:
  - Pitch-black void (`#030303`).
  - Optional centered large caption track (`~1620px` Y) with word-by-word reveal and gold/amber emphasis words.

### 3D Z-Layering (Back to Front)
1. `Z = -5.0`: Lane background gradient plane + undulating dark silhouette hills (`#0C1018` / `#141922`).
2. `Z = -2.0`: Architectural rooms/walls/beds (`#1E2530` – `#2D3642`) or milestone signposts.
3. `Z = -0.3`: **Far-side limbs** (back arm & back leg) in dimmed cool gray (`#6B7280`).
4. `Z = 0.0`: Torso, head, props (broom, backpack, rocks, suitcase).
5. `Z = +0.3`: **Near-side limbs** (front arm & front leg) in pure white (`#FFFFFF`) or amber-orange (`#F5881E`).
6. `Z = +0.5`: Glowing floor rail line, planar reflection plane, spark particles, elliptical halo ring.
7. `Z = +2.0`: Crisp HUD typography & captions (unaffected by scene fog).

---

## 5. Character Rigging & Procedural 3D Anatomy

Build characters as **hierarchical 3D articulated rigs** (capsules/cylinders for limbs + spheres for joints so bends never crack):
- **Head**: Sphere (`r = 0.09 * height`), solid fill, with **two small dark spheres/dots (`#000000`)** offset toward the facing direction (`+X` or `-X`) for eyes. Optional hair bun sphere for Mom; curved torus/arc meshes for happy (`^ ^`) or closed (`- -`) eyes.
- **Torso & Limbs**: Rounded capsules (`CapsuleGeometry` or cylinder + end-cap spheres), uniform stroke thickness (`~10–14px` screen-space).
- **2.5D Depth Separation (Critical)**: Never render both arms and both legs the same brightness. Always darken the far-side arm and far-side leg to `~45–55%` luminance (`#6B7280` on white, `#9A4D0E` on orange) so the walking/carrying silhouette reads instantaneously.
- **Age Scaling**: Smoothly interpolate `scaleY` and limb lengths across age keyframes (e.g., Age 4–5 = `0.55x` parent height; Age 8 = `0.70x`; Age 12 = `0.85x`; Age 15 = `0.95x`; Age 18+ = `1.0x`).
- **Procedural Motion**:
  - **Walk cycle**: Sinusoidal hip/knee/ankle & shoulder/elbow phase offsets synced to ground scroll speed (`foot_x` locked to floor velocity during stance phase to prevent foot-sliding).
  - **Fall & Recovery**: Rigid-body or spring-damped pitch rotation to `90°` on rock impact, followed by either a flat rest (`FALLS` red) or an energetic knee-push recovery with upward orange spark burst.

---

## 6. Color Palette, Lighting & Post-Processing

| Element | Hex / Value | Material / Shader Behavior |
|---|---|---|
| **Outer Void** | `#030303` | Pure unlit black |
| **Lane Sky Gradient** | `#06080D` -> `#101520` | Vertical linear gradient fading to black at top |
| **Climax Warm Wash** | `#2A1605` -> `#030303` | Smoothly lerped radial/vertical ambient glow in winning lane |
| **Background Hills** | `#0C1018` / `#141922` | Flat/matte silhouette meshes |
| **Foreground Character** | `#FFFFFF` | Unlit / high-emissive (`emissiveIntensity: 1.15`) |
| **Far-Side Limbs / Dimmed Lanes** | `#6B7280` | Unlit dimmed slate (`opacity: 0.55–0.7`) |
| **Signature Highlight** | `#F5881E` / `#FB8922` | Unlit + emissive (`emissiveIntensity: 1.35`) |
| **Failure Counter** | `#E05A5A` | Coral red with subtle red bloom |
| **Props (Rocks / Broom / Beds)** | `#7A828E` / `#C99449` / `#2D3642` | Subtle top-down directional rim light for bevel readability |

- **Lighting**: Minimalist — characters and track lines are **self-illuminated (emissive)**; only 3D props (faceted rocks, broom, beds) use a soft top-down key light (`#DCE4F0`) + subtle rim light.
- **Planar Floor Reflection**: Mirror the character/prop/rock meshes vertically (`scale.y = -1`) below the floor line with `opacity: 0.18–0.28` and a vertical alpha-fade mask into `#030303`.
- **Post-Processing**:
  - Subtle **UnrealBloomPass** (`threshold: 0.82`, `strength: 0.35–0.45`, `radius: 0.4`) so white tracks, orange figures, and glowing counters have a soft OLED halo without blowing out text.
  - Optional subtle vignette around the outer frame.

---

## 7. Camera Movement & World Scrolling

- **Camera**: **Locked-off** (`position: [0, 0, 10]`, orthographic or `FOV 20°`). Zero handheld shake, zero dramatic orbits.
- **Motion Illusion**: All forward travel is achieved by **translating the world in `-X`** beneath the characters:
  - Dotted tick marks along the horizontal floor line scroll at `v_world`.
  - Background hills scroll at `0.35 * v_world` (subtle parallax).
  - Milestone signposts (`18`) and faceted rocks spawn off-screen right (`+X`) and scroll left.
- **Track Divergence / Convergence**: Use smooth **cubic Bezier curves** (`C(t)`) to split a single `Y = 0` track into parallel `Y_i` lanes (and merge them back at the climax).

---

## 8. Typography & HUD System

- **Font**: Clean geometric monospace or condensed sans-serif (`JetBrains Mono`, `Space Mono`, `IBM Plex Mono`, or `DIN Condensed` / `Inter` with wide tracking), **ALL CAPS**.
- **Letter Spacing**: `+0.08em` to `+0.14em` for labels/titles.
- **Hierarchy**:
  - **Main Hook / Moral (2 lines)**: Line 1 in `#FFFFFF` (`~44–52px` at 1080p), Line 2 in `#F5881E` (`~44–52px`). Fade-in word-by-word (`120ms` stagger).
  - **Age Label**: `AGE` (`18px`, `#9CA3AF`, wide tracking) above value (`48px`, bold `#FFFFFF`).
  - **Lane Label**: Top-left of lane (`24px`, `#E5E7EB` or `#6B7280` when dimmed).
  - **Live Counter**: Small label (`18px`, `#9CA3AF`) + large `tabular-nums` digit (`48px`, bold `#FFFFFF` / `#F5881E` / `#E05A5A`).
  - **Bottom Captions** (optional): Centered bold `~56px`, `#E5E7EB` with key words in `#EAB308` / `#F5881E`.

---

## 9. Pacing, Timing & Audio Sync

- **Frame Rate**: Strict `60 fps` interpolation (`requestAnimationFrame` or deterministic frame-driven `t = frame / 60`).
- **Time Compression**: Age and counters accelerate non-linearly during Act II (e.g., `0 -> 449 -> 1,816 -> 5,110` over ~8 seconds) to create visceral momentum.
- **Audio Cues**:
  - Soft minimalist ambient/piano/synth underscore (`mean_volume ~ -15 dB to -17 dB`).
  - Crisp percussive ticks synced to counter increments, subtle thuds on falls, warm swell/chime on the amber-orange climax shift, and `1.5s–2.5s` quiet hold at the end.

---

## 9A. Keyframe Reference Library (`/ref`)

Thirteen `1080×1920` ground-truth keyframe PNGs are stored in [`ref/`](ref/) for direct visual comparison:

| File | Source Reel | Timestamp | What It Verifies |
|---|---|---|---|
| `ref_01_r1_setup_age5.png` | `DgGZ_31o1el` | `0.5s` | 2-lane split layout, Age-5 child scale, broom prop, faceted rocks, `FALLS 0` HUD |
| `ref_02_r1_mid_age15.png` | `DgGZ_31o1el` | `6.0s` | Age-15 scaling, `#FFFFFF` near-limb vs. `#6B7280` far-limb depth, planar floor reflection |
| `ref_03_r1_milestone18.png` | `DgGZ_31o1el` | `8.5s` | `18` lollipop milestone signpost, parent stopping behind marker, young adult advancing |
| `ref_04_r1_orange_recovery.png` | `DgGZ_31o1el` | `10.5s` | Amber-orange (`#EB811E`) resilience transform, motion trail/glow, orange spark particles |
| `ref_05_r1_climax_moral.png` | `DgGZ_31o1el` | `13.8s` | 2-line moral header (white + orange), coral-red `FALLS 1`, warm `#2A1605` bottom-lane wash |
| `ref_06_r2_arch_setup.png` | `DgTYdrZIW_9` | `1.0s` | 2-room architectural cross-section (doorway, beds, pillows), orange child, bottom caption |
| `ref_07_r2_sleeping_years.png` | `DgTYdrZIW_9` | `5.5s` | `AGE 8` time-lapse, `1,816` tabular counter, Mom bun + `^ ^` vs. `- -` eye expressions |
| `ref_08_r2_growing_up_exit.png` | `DgTYdrZIW_9` | `11.5s` | Age-18 adult child in orange with suitcase prop exiting frame, `5,110` locked counter |
| `ref_09_r2_climax_empty_beds.png` | `DgTYdrZIW_9` | `15.0s` | Quiet climax hold, empty orange pillows, hand-holding pose, gold-emphasized bottom caption |
| `ref_10_r3_bezier_fork.png` | `Dgit5cRz12p` | `0.8s` | Single glowing white track splitting via cubic-Bezier curves into `DAD`, `YOU`, `BOTH` |
| `ref_11_r3_three_lanes_age6.png` | `Dgit5cRz12p` | `4.0s` | 3-lane parallel walking rigs, backpack prop placement, dotted scrolling track ticks |
| `ref_12_r3_hills_terrain.png` | `Dgit5cRz12p` | `8.0s` | Undulating Bezier hill terrain across all 3 tracks (`AGE 12`), climbing posture & lean |
| `ref_13_r3_climax_converge_halo.png` | `Dgit5cRz12p` | `14.0s` | `AGE 40` Bezier convergence, dimmed `#6B7280` lanes, glowing `#FB8922` lane + elliptical floor halo |

---

## 9B. AI Agent Visual Verification & Rework Protocol

Before delivering any generated 3D video, the AI agent **must** run a visual QA loop against [`ref/`](ref/):

1. **Pre-Build Inspection**: Read at least 4–6 relevant PNGs in `ref/` (matching the chosen layout: 2-lane side-scroller, 2-lane architectural, or 3-lane Bezier fork) before writing 3D scene code.
2. **Post-Render Frame Extraction**: Extract at least 6–8 `1080×1920` frames from the generated video covering Setup, Mid-Progression, Milestone/Inflection, Climax Color Shift, and Final Hold.
3. **Side-by-Side Pass/Fail Checklist** (compare extracted frames directly against `ref/*.png`):
   - **Character Rig & Anatomy**: Are limbs smooth capsules with spherical joints? Are near-side limbs `#FFFFFF` (or `#F5881E`) and far-side limbs clearly dimmed (`#6B7280`)? Are two `#000000` eye dots offset toward the facing direction?
   - **Age Scaling & Posture**: Does the child visibly grow across `AGE` milestones without foot-sliding?
   - **Stage & Reflections**: Is the outer void `#030303`? Do side-scroller lanes have subtle dark hill silhouettes (`#0C1018`) and faded planar floor reflections (`scaleY = -1`) below the ground line?
   - **Bloom & Color Inversion**: Is the bloom subtle (no blown-out text)? Does the climax trigger the `#F5881E` highlight, dimmed losing lanes (`#6B7280`), and warm background wash (`#2A1605`)?
   - **Typography & Safe Zones**: Is all text uppercase geometric monospace with wide tracking (`+0.1em`), `tabular-nums` counters, and clean 22% top / 22% bottom safe zones?
4. **Mandatory Rework Rule**: If **any** checklist item diverges from the `ref/*.png` ground truth (e.g., flat 2D limbs without far-side dimming, missing floor reflections, wrong font weight/tracking, harsh lighting, or off-brand colors), the agent **must** diagnose the discrepancy, edit the 3D code/shaders/typography, re-render, and re-verify the extracted frames until all checks pass.

---

## 9C. Engineering Laws & Failure-Prevention Checklist (`stickman_engine.py`)

All new videos **must** import and use [`stickman_engine.py`](stickman_engine.py) (located alongside this blueprint) and obey these hard-won engineering laws:

1. **No FFmpeg Pipe Deadlocks**:
   - **NEVER** pass `stderr=subprocess.PIPE` when streaming raw frames to `ffmpeg` via `stdin=subprocess.PIPE`. Once `ffmpeg`'s 64 KB stderr buffer fills, both processes deadlock at ~48 bytes output.
   - Always redirect `stdout` and `stderr` to a log file (as `render_to_mp4()` does) and invoke Python with `-u` (or `flush=True` on progress logs).
2. **Clean PowerShell Frame Extraction**:
   - Always pass `-loglevel error` to `ffmpeg` during verification frame extraction (as `extract_verification_frames()` does) so PowerShell does not treat `ffmpeg` stderr info lines as a non-zero/error condition.
3. **2× Downsampled OLED Bloom (Performance + Quality Law)**:
   - Never run full-resolution `1080×1920` float32 `GaussianBlur` per frame. Use `apply_oled_bloom()`, which downsamples the thresholded highlight buffer by 2× (`540×960`), blurs with halved sigma (`sigma=6.0`), and upscales before additive compositing (~4× faster, smoother halo).
   - Always apply bloom **before** drawing HUD typography (`draw_spaced_text()`) so text stays razor-sharp with zero bloom blowout.
4. **Strict 2.5D Layering & Reflection Isolation**:
   - Draw far-side limbs (`#6B7280` / `#9A4D0E`) **before** torso, head, and near-side limbs (`#FFFFFF` / `#F5881E`).
   - Always use `draw_capsule()` (line + spherical end-caps) and `draw_head()` (two `#000000` eye dots offset toward facing direction).
   - Render foreground characters/props onto a dedicated black-backed layer (`top_fg` / `bot_fg`), composite onto the sky + hills background (`np.maximum`), and pass that foreground buffer to `apply_planar_reflection()` so only characters/props reflect below the floor rail (`0.24 -> 0.0` vertical fade).
   - Offset sweat drops (`draw_sweat_drops()`) cleanly outside the head/neck silhouette so they never overlap the neck.
5. **HUD Safe-Zone & Moral Transition Law**:
   - Fade out the top-center timeline counter (`ATTEMPT` / `AGE`) completely (`0.0` opacity) as the 2-line ending moral (`#FFFFFF` + `#F5881E`) fades in, so they never collide in the `0–420px` top safe zone.

---

## 10. Master 1:1 Reproduction Prompt (Copy-Paste Ready)

```text
Build a 1080×1920 (9:16 vertical), 60 fps procedural 3D animation in code (Three.js / React Three Fiber or Remotion + Three.js) that reproduces the exact visual style of @forkedlives.

1. STAGE & CAMERA
- Use an orthographic (or 20° low-FOV perspective) locked-off camera facing the XY plane against a pure OLED pitch-black void (#030303).
- Divide the 1080×1920 frame vertically:
  - Top 0%–22%: Pitch-black header zone for a centered 2-line ALL-CAPS title/moral (Line 1: #FFFFFF, Line 2: #F5881E) and centered AGE indicator.
  - Middle 22%–78%: Parallel horizontal timeline lanes (either 2 stacked lanes separated by a 20px black gap, or 1 track splitting via cubic Bezier curves into 3 parallel tracks and converging back at the end).
  - Bottom 78%–100%: Pitch-black footer zone for optional bold ALL-CAPS captions with amber-gold emphasis words.

2. 2.5D DEPTH & CHARACTER RIGGING
- Construct stick-figure characters from 3D capsules and sphere joints so bends are seamless, with a solid sphere head and two small #000000 eye dots offset toward the facing direction.
- Enforce strict 2.5D limb depth separation: render near-side arm & leg in bright #FFFFFF (or #F5881E when highlighted) at Z=+0.3, and far-side arm & leg in dimmed cool gray (#6B7280) at Z=-0.3.
- Scale character height and limb proportions smoothly across age milestones (e.g., Age 5 -> 8 -> 12 -> 15 -> 18 -> 40).
- Animate walk cycles synced to world-space -X floor scrolling (dotted track ticks moving at v_world; dark #0C1018 rolling hill silhouettes at 0.35 * v_world parallax) so feet never slide.

3. LIGHTING, REFLECTIONS & POST-PROCESSING
- Keep characters, floor rails, and Bezier tracks self-illuminated (emissive #FFFFFF / #F5881E). Light 3D props (faceted #7A828E rocks, #C99449 broom, #2D3642 beds) with a soft top-down key light.
- Render a planar mirror reflection below each lane's floor line (mirrored geometry at scaleY=-1, opacity ~0.22, fading vertically into #030303).
- Apply a subtle UnrealBloomPass (threshold ~0.82, strength ~0.38, radius ~0.4) for a clean OLED glow.

4. NARRATIVE PACING & CLIMAX INVERSION
- Structure the 14.5s–16.0s timeline into 4 beats:
  (1) Hook & Fork (0–2.5s): Introduce the question and split lanes.
  (2) Compounding Repetition (2.5–9s): Advance AGE and increment tabular-nums HUD counters in the top-right of each lane.
  (3) Inflection Point (9–11.5s): Cross a visual milestone (e.g., an "18" lollipop signpost or track convergence).
  (4) Climax & Color Shift (11.5–15.5s): Dim losing lanes to #6B7280; illuminate the resilient/meaningful lane in glowing #F5881E with spark particles or an elliptical floor halo, shift that lane's background to a warm #2A1605->#030303 gradient, reveal the 2-line moral word-by-word, and hold 2 seconds before loop.

5. TYPOGRAPHY
- Use a crisp geometric monospace font (e.g., JetBrains Mono / Space Mono), ALL CAPS, wide letter-spacing (+0.1em), and tabular-nums for all counters.

6. REFERENCE VERIFICATION & REWORK LOOP (MANDATORY)
- Before coding, inspect the ground-truth keyframes in ./ref/ (ref_01 through ref_13) matching your chosen layout.
- After rendering the 1080×1920 60fps video, extract frames at Setup, Mid-Progression, Milestone, Climax, and Final Hold.
- Visually compare every extracted frame against ./ref/*.png for: (a) near/far limb luminance contrast, (b) capsule/sphere joint smoothness & directional eye dots, (c) planar floor reflections & #030303 void, (d) subtle OLED bloom without text blowout, and (e) uppercase monospace tracking & climax #F5881E color inversion.
- If any element does not match ./ref/*.png 1:1, rework the 3D scene/shaders/rigging and re-render until all visual checks pass.
```
