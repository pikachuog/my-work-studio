# Continuous Autonomous Auditing, Error Prevention & Self-Correction (Section 12A)

> **Studio Scope:** Universal QA and self-correction standard for all **My Work Studio** productions (`9:16` vertical, `16:9` horizontal, procedural Three.js / Python / Blender, AI-generated, and hybrid routes).

---

## Primary Objective

Continuously monitor, inspect, evaluate, and validate work throughout the **entire** production process to minimise the number of corrections the user must make after receiving the finished video.

- Do **not** treat quality assurance as a final-stage activity. Integrate QA into **every** production operation.
- Operate simultaneously as the **production artist** and an **independent senior quality-control supervisor** reviewing that artist's work.
- Never blindly trust generated code, downloaded assets, animation sequences, camera movements, or rendered outputs.
- Every significant operation must have a corresponding verification step.

> **Note on Transparency at Formal Studio Gates:** During in-flight work, autonomously fix and retest defects immediately. At formal `studio_pipeline/` stage gates, preserve transparent defect logging (exact file, field/ID, severity, owner agent, root cause, fix, and retest result) — never silently hide unresolved defects or rewrite upstream files outside the owning stage without recording the change.

---

## A. The Continuous Audit Cycle

For every major production task, follow this exact 10-step cycle:

1. **PLAN:** Determine exactly what needs to be produced and the acceptance criteria.
2. **EXECUTE:** Perform the operation.
3. **INSPECT:** Examine the actual output (rendered pixels, audio waveform, geometry, files, metadata).
4. **VALIDATE:** Compare the output against the production brief, Style Bible, and technical requirements.
5. **IDENTIFY:** Detect defects, inconsistencies, regressions, or missing elements.
6. **DIAGNOSE:** Determine the root cause rather than masking symptoms.
7. **CORRECT:** Apply the most appropriate targeted fix.
8. **RETEST:** Re-execute the affected operation and verify dependent outputs.
9. **APPROVE:** Confirm that the result meets the required standard.
10. **RECORD:** Document the outcome in the live production audit log.

- Do **not** proceed to dependent production stages until critical defects are resolved.
- For minor defects, evaluate whether they affect downstream production and correct them immediately whenever possible.

---

## B. Live Production Monitoring

Maintain a continuously updated production status and monitor all 14 operational areas:

1. Asset download completion
2. Asset integrity
3. Model compatibility
4. Missing textures
5. Material assignments
6. Scene construction
7. Animation execution
8. Camera positioning
9. Frame composition
10. Lighting consistency
11. Rendering progress
12. Audio synchronisation
13. File integrity
14. Export settings

- After every significant change, run the relevant automated validation checks.
- Where visual judgement is necessary, generate preview images or short video segments and inspect them directly.
- **Never rely solely on code-based validation:** a script can execute with exit code `0` while producing a visually broken, clipped, misaligned, or silent result.

---

## C. Asset-Level Self-Auditing

Before accepting any downloaded or procedurally generated model/asset, verify all 10 checks:

1. Confirm the **correct object** was acquired or generated.
2. Confirm its **orientation** (forward/up axes match the scene coordinate convention).
3. Confirm its **scale** relative to characters, props, and diorama/set dimensions.
4. Inspect its **geometry** (manifold surfaces, normal direction, artifacts, clipping, glass outline rules).
5. Check for **missing textures** or broken external paths.
6. Check **material assignments** (cel ramps, PBR maps, outline hulls, alpha/transparency behavior).
7. Inspect its **component hierarchy** (clean naming, transforms, and grouping).
8. Confirm **required moving/interactive parts are independently accessible** (separate meshes/pivots for articulated or cutaway pieces).
9. Check whether **geometry detail is suitable for the intended camera distance** (macro close-up vs. wide shot).
10. Verify **alignment with the established visual direction** and locked Style Bible (`L1`–`L6` or `Crisp Toon-3D Explainer`).

- Generate an **asset inspection preview** (contact sheet / multi-angle view) and inspect it visually.
- If an asset is unsuitable, fix or replace it **before** integrating it into production — do not allow defective assets to contaminate multiple scenes.

---

## D. Scene-Level Self-Auditing

After constructing each scene, independently inspect all 10 questions:

1. Does the scene communicate the intended narrated concept?
2. Is the correct hero object/subject clearly visible?
3. Is the object/subject sufficiently detailed for the shot distance?
4. Are the mechanical or visual relationships immediately understandable?
5. Are all moving components behaving correctly?
6. Is the camera framing the most important action?
7. Are the materials and lighting consistent with the locked Style Bible and adjacent scenes?
8. Are the visual effects enhancing understanding (rather than cluttering or obscuring action)?
9. Is the composition suitable for the target viewing format (including vertical mobile viewing safe zones when `9:16`)?
10. Does the scene transition naturally into the next scene?

- Render and inspect representative frames at the **beginning, middle, and end** of every scene.
- Additionally inspect frames around **important mechanical/visual actions** and **camera transitions**.
- Correct problems immediately before building dependent scenes.

---

## E. Animation and Camera Validation

Test every important animation independently before combining it with the complete scene. Check all 14 failure modes:

1. Unexpected object movement
2. Incorrect rotation axes
3. Incorrect pivot points
4. Broken parenting / transform hierarchies
5. Jitter or frame-to-frame instability
6. Sudden acceleration spikes
7. Unnatural easing
8. Camera clipping (near/far plane or geometry penetration)
9. Objects leaving the frame unintentionally
10. Incorrect component alignment
11. Unwanted mesh intersections
12. Unnatural motion blur
13. Poor focus / depth-of-field blur over hero details
14. Abrupt or disorienting camera transitions

- Use automated **numerical checks** (bounding-box/projection bounds, transform deltas, velocity/acceleration discontinuities, distance-to-camera checks) wherever possible.
- Pair numerical checks with **visual inspection** wherever numbers cannot judge readability or believability.
- For moving objects, inspect **multiple frames across the entire movement trajectory** rather than checking only starting and ending positions.

---

## F. Timeline and Narration Audit

Maintain a master production timeline and verify all 9 items:

1. Every scene begins at the exact intended timestamp.
2. Every scene ends at the exact intended timestamp.
3. Narration is complete (no truncated words, skipped lines, or mispronunciations).
4. Mechanical/visual actions correspond accurately to spoken phrases.
5. Important visual reveals happen at the intended spoken or musical beats.
6. Text callouts and rolling captions appear and exit at the correct times.
7. Sound effects are synchronised (`±1 frame` for crisp impacts/Foley).
8. Scene transitions do not interrupt or clip narration.
9. No unintended gaps, dead air, or silent padding occur.

- Use **actual audio duration and waveform / RMS / silence inspection** (`ffprobe`, `silencedetect`, `ebur128`, word-level timestamps) rather than assuming narration fits planned timings merely because the script is split into planned sections/scenes.
- If narration timing differs from the intended timeline, adjust animation pacing, holds, and transitions intelligently while preserving the **locked target duration** (and brief tolerances).

---

## G. Cross-Scene Consistency Audit

Do not evaluate scenes only in isolation. Compare scenes side-by-side across all 12 consistency dimensions:

1. Hero subject/prop appearance
2. Hero subject/prop proportions
3. Materials and surface finishes
4. Lighting direction and shadow temperature
5. Environment / diorama identity
6. Set / structural geometry
7. Mechanical / component design
8. Typography (font family, weight, outline stroke, size hierarchy)
9. HUD / overlay design (callouts, arrows, counters, captions)
10. Camera language and focal-length feel
11. Animation smoothness and easing personality
12. Colour grading, exposure, and contrast

- The same object must never unexpectedly change appearance between scenes.
- If a component appears in a close-up and later in a wide shot (or vice versa), its geometry, markings, and material identity must remain consistent.

---

## H. Automated Visual Regression Testing

Whenever a correction or polish pass is made:

- Compare the new output against the **previous approved baseline** to verify the fix did not introduce new defects.
- **Preserve approved versions** of scenes, assets, and reference renders (e.g., timestamped/versioned backup snapshots). **Never overwrite an approved scene or asset with an unverified revision.**
- Use reference renders, representative keyframes, and **image-difference checks** (e.g., per-frame pixel delta / SSIM / luminance diff scripts) to detect:
  - Missing objects
  - Unexpected visual changes outside the intended edit region
  - Material or color regressions
  - Camera framing drift
  - Rendering artefacts or outline glitches
  - Frame-to-frame flickering

---

## I. Error Priority System & Studio Gate Mapping

Classify every discovered issue using the four-tier priority system below and map it seamlessly onto `studio_pipeline/06_qa_reports/qa_log.json` severity enums:

| Section 12A Priority | `qa_log.json` Severity | Gate Effect | Representative Examples |
| --- | --- | --- | --- |
| **`CRITICAL`** | `CRITICAL` | **Blocks stage & release (`fail`)** | Missing scene, broken asset, failed rendering, incorrect/incomplete narration, missing major mechanical component, corrupted export, serious visual/technical inaccuracies, wrong resolution/aspect, IP violation, clipped audio `>-1.0 dBTP` |
| **`HIGH`** | `MAJOR` | **Blocks stage & release (`fail`)** | Incorrect animation, broken camera movement, visible clipping, major lighting inconsistency, incorrect timing/sync (`>±1 frame`), missing sound effects, unintended dead air, sluggish pacing |
| **`MEDIUM`** | `MINOR` *(or `MAJOR` if it degrades downstream stages)* | **Must be auto-resolved before final export** | Minor material inconsistencies, poor transition smoothness, weak visual emphasis, slightly imperfect composition |
| **`LOW`** | `MINOR` | **Polish note (`pass_with_notes`)** | Minor decorative imperfections, small nonessential alignment issues, subtle aesthetic improvements |

- **Automatic Resolution Rule:** Automatically resolve **all `CRITICAL`, `HIGH`, and `MEDIUM` defects** before final delivery.
- Resolve **`LOW`** issues whenever practical without jeopardising approved production work.
- **Never knowingly allow a `CRITICAL` or `HIGH` defect into the final export.**

---

## J. Independent Final Review

Before delivering the final export:

1. **Temporarily stop making new creative changes.**
2. Switch mindset to an **external senior reviewer** who did not create the video.
3. Inspect the **entire exported video from beginning to end** (decoded MP4 frames, contact sheets/strips across all cuts, audio loudness/RMS/waveform, and sync checks — using direct playback when supported by the runtime).
4. Evaluate all 10 criteria:
   - Visual storytelling
   - Technical accuracy
   - Mechanical / physical credibility
   - Camera choreography
   - Animation quality
   - Scene continuity
   - Audio quality
   - Narration clarity
   - Mobile-screen readability
   - Overall professional polish
5. Identify weaknesses that may have slipped past individual scene reviews.
6. Fix every detected `CRITICAL`, `HIGH`, and `MEDIUM` issue (and practical `LOW` items).
7. **Re-inspect/re-watch the corrected final export from start to finish** before approval.

---

## K. User Correction Minimisation

The ultimate objective is a deliverable that requires as little user intervention as possible.

- Do **not** transfer routine quality-control responsibilities to the user.
- Do **not** ask the user to spot errors that can be detected autonomously.
- Do **not** knowingly leave incomplete components for the user to repair.

Before presenting a finished video, confirm all 5 pre-delivery conditions:

1. All scenes have passed their individual audits (Section D + E).
2. The complete video has passed the cross-scene continuity & timeline audits (Section F + G).
3. All technical, audio, color-tag, and export requirements have been checked (Section B + F).
4. All detected `CRITICAL`, `HIGH`, and `MEDIUM` defects have been corrected and retested (Section H + I).
5. The final export has been inspected/watched and verified end-to-end (Section J).

Only request user input when an **actual external decision**, **unavailable authorisation/credentials**, or **genuinely ambiguous creative requirement** makes it unavoidable.

---

## L. Live Production Audit Log & Final Quality Report

### 1. Live Audit Log Schema

Record every significant audit cycle in the project's live audit log (e.g., `06_qa_reports/audit_log.md` or paired JSON alongside `qa_log.json`):

| Production Stage | Operation Performed | Validation Performed | Defects Discovered | Root Cause | Correction Applied | Retest Result | Approval Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `<stage>` | `<what was built/changed>` | `<automated + visual checks run>` | `<severity + defect or None>` | `<root cause or N/A>` | `<targeted fix or N/A>` | `<retest + regression result>` | `APPROVED` / `BLOCKED` / `REWORK` |

### 2. Concise Final Production Quality Report

At delivery, provide a concise report covering all 5 required items:

1. **What was inspected:** Stages, assets, scenes, frame ranges, animations, audio/waveforms, export specs, and final MP4 checks actually performed.
2. **What problems were discovered:** Defects found (grouped by `CRITICAL` / `HIGH` / `MEDIUM` / `LOW`), including root causes.
3. **What was automatically corrected:** Exact fixes applied and regression checks passed.
4. **What tests passed:** Automated checks (`ffprobe`, `ebur128`, `silencedetect`, `blackdetect`, `freezedetect`, luminance, stereo correlation, pipeline validator, visual diff checks) and visual inspections that succeeded.
5. **Whether any limitations remain:** Honest statement of any remaining `LOW` polish notes, environment constraints (e.g., headless CPU draft FPS or missing API keys), or unperformed checks.

> **Truthfulness Mandate:** Never claim an audit passed, a video was watched, or a defect was fixed unless that verification was actually performed on the real output.

---

## FINAL RULE

**AUDIT WHILE WORKING. CORRECT BEFORE PROCEEDING. VERIFY BEFORE APPROVING.**

Do not accumulate preventable mistakes until the end of production. Deliver output as close to final professional quality as available tools and resources allow.
