# Final Animation Quality Assurance Checklist

**Project:** `PRJ-___` | **Reviewer:** `qa_director_agent` | **Date:** `____-__-__`  
**Style Reference:** `references/consolidated-style-bible.md` (`v1.0.0`)

## Verdict Scale (Harmonized with Section 12A)
- **`PASS`**: Zero `CRITICAL`, `HIGH` (`MAJOR`), or `MEDIUM` defects remaining. Approved for `assets_final/`.
- **`PASS_WITH_NOTES`**: Zero `CRITICAL`/`HIGH`/`MEDIUM` defects; only `LOW` (`MINOR`) polish notes remaining. Approved.
- **`FAIL`**: ≥1 `CRITICAL` or `HIGH` (`MAJOR`) blocker (or unresolved `MEDIUM` at final export). **Release blocked — auto-resolve and retest, or route back to owner.**

## A. Visual & Style Fidelity
- [ ] `CRIT` Dark ink outlines (`#0B0E12`–`#1C2026`) present & consistent weight across shots *(unless brief explicitly overrides)*
- [ ] `CRIT` Clean 2–3 step cel shading + subtle grain; zero photoreal drift or conflicting render styles
- [ ] `MAJ` Bright readable exposure (daylight `140–170 lum`; lifted nocturnal `85–115 lum`) — zero crushed blacks
- [ ] `MAJ` Cutaways / X-ray panels reveal hidden mechanisms unmistakably
- [ ] `CRIT` Zero AI morphing, flickering edges, broken hands/wheels/gears, or boiling textures
- [ ] `CRIT` Character/object proportions, colors, markings & decals consistent across every cut (`CHK-01/02/03` passed)

## B. Typography, Overlays & Safe Margins (`9:16`)
- [ ] `CRIT` All pop-up `CALLOUT` labels spelled accurately, ALL-CAPS, yellow/red/green outlined, leader arrow pinned accurately
- [ ] `CRIT` Rolling captions 1–3 words, white + thick dark stroke, synced to spoken audio word-for-word
- [ ] `MAJ` Top `12%` (`230px`), Bottom `18–20%` (`345–384px`), Right `15%` (`162px`) clear of faces, labels & critical text
- [ ] `MIN` Callouts animate with crisp pop overshoot (`6–8 frames @ 60 fps`) and clean exit

## C. Storytelling, Retention & Pacing
- [ ] `CRIT` Hook spoken at `≤ 0.2s` with motion already happening on frame 1
- [ ] `MAJ` Causal `But → So` pivot cadence hits every `4.5–8.0s` (no sagging middle!)
- [ ] `MAJ` Visual beat shifts every `2.0–4.0s` with varied camera modes (no repetitive static slideshow)
- [ ] `MAJ` Midpoint everyday analogy + honest trade-off (`"What's the catch?"`) present where appropriate
- [ ] `MAJ` Zero AI clichés (*"In a world where…"*, *"Let's dive in"*, *"Like and subscribe"*)
- [ ] `MAJ` Ending delivers clean punchline / open question / aphorism / bookend

## D. Audio, Voiceover & Mix
- [ ] `CRIT` Dry, crisp narrator voiceover (`190–235 WPM` explainer / `165–195 WPM` dramatic), zero mispronunciations
- [ ] `MAJ` Zero unintentional dead air `> 0.35s` mid-video; deliberate `0.25–0.6s` twist pause present
- [ ] `MAJ` Hyper-synced tactile SFX/Foley (`~2.2–2.6 transients/s` feel) locked `±1 frame` to visible actions
- [ ] `MAJ` Music carved clear of `2–5 kHz`, ducked `-8 to -12 dB` under VO, smooth outro taper or clean cadence
- [ ] `CRIT` Lip-sync offset `≤ ±1 frame` *(N/A if off-screen narrator only)*
- [ ] `CRIT` Loudness `-14.0 LUFS (±1.0 LU)`, True Peak `≤ -1.0 dBTP`, `LRA 2.5–5.0 LU`, `48 kHz`
- [ ] `CRIT` Rights clean on all music, SFX, visuals, fonts & IP

## E. Technical Export Verification
- [ ] `CRIT` `1080×1920` (`9:16`), `60 fps` (or explicitly approved `30 fps`), `H.264 / rec709`, `AAC 48 kHz`
- [ ] `CRIT` Zero black frames, dropped frames, silent end-padding, or missing media
- [ ] `CRIT` Actual exported MP4 watched/spot-checked end-to-end before claiming completion!

## F. Continuous Audit, Regression & Independent Final Review (Section 12A)
*(Canonical guide: `references/continuous-autonomous-auditing.md`)*
- [ ] `CRIT` Asset-level 10-point check + preview completed before multi-scene integration
- [ ] `HIGH` Scene-level 10-question audit completed with frames at **beginning, middle, end, key mechanical actions, and transitions**
- [ ] `HIGH` Animation & camera trajectories validated across multiple frames (numerical + visual checks; no clipping, jitter, broken pivots, or drift)
- [ ] `HIGH` Timeline & narration checked against actual audio duration/waveform (locked target duration preserved)
- [ ] `HIGH` Cross-scene consistency verified side-by-side across all 12 identity dimensions
- [ ] `HIGH` Approved scene/asset baselines preserved (no unverified overwrites) & visual regression diffs run after fixes
- [ ] `MED` All detected `CRITICAL`, `HIGH`, and `MEDIUM` defects automatically resolved and retested (`LOW` resolved where practical)
- [ ] `CRIT` Independent end-to-end review performed with creative edits paused; corrected final export re-watched/re-verified
- [ ] `CRIT` Live 8-column production audit log maintained and complete

---
**Final Verdict:** `PASS` / `PASS_WITH_NOTES` / `FAIL`  
**Blocking Issues & Owner Agent(s):**

## Concise Production Quality Report (Section 12A-L)
1. **What was inspected:** _[Stages, assets, scenes, frame ranges, audio/waveforms, export checks actually run]_
2. **What problems were discovered:** _[Defects by `CRITICAL` / `HIGH` / `MEDIUM` / `LOW` + root causes, or None]_
3. **What was automatically corrected:** _[Targeted fixes applied + regression check outcomes]_
4. **What tests passed:** _[Automated checks + visual inspections passed]_
5. **Whether any limitations remain:** _[Remaining `LOW` notes, environment limits, or unperformed checks]_
