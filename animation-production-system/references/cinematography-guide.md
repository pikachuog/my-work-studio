# Cinematography & Camera Language Guide

Reverse-engineered from all six `Spare Earths` Shorts (`9:16` vertical, `60 fps`). Built so any storyboarding, Blender, or AI-video agent can select, position, and move the camera with engineering precision.

---

## 1. The Four Core Camera Modes

| Mode | Focal Length Equiv. (35mm) | Distance / Height | Observed Examples | Storytelling Function |
| --- | --- | --- | --- | --- |
| **1. Hero 3/4 Orbit** | `35–50 mm` (clean low distortion) | Mid-wide, eye-level or slightly elevated (`15°–25°`) | Leaf fence reveal (`5q2OTg2VQ_8`), school bus canyon (`5KGFRFrYUHU`), one-wheel showroom (`XPpIORlJC7E`), cardboard ATM intro (`zs3km4CbM-A`) | Establishes object silhouette, modular upgrades, and celebratory climaxes |
| **2. Locked Side Cutaway (Pseudo-Ortho)** | `70–120 mm` or true **Orthographic** | Perpendicular (`90°`) to sliced plane | Ram-pump pipes (`iVI0OVmQGSQ`), broom balance (`XPpIORlJC7E`), triangle truss diagram (`5KGFRFrYUHU`), underground filter (`5q2OTg2VQ_8`) | Maximizes instant physics/mechanism clarity on a tiny vertical phone screen |
| **3. Macro Mechanism ECU** | `50–85 mm` | Very close, tight hero crop filling `60–80%` width | Copper hub-motor coils (`XPpIORlJC7E`), notched lock sticks (`zs3km4CbM-A`), ultrasonic sensor (`3wD5vT5vPhI`), pinhole snifter (`iVI0OVmQGSQ`) | Makes the "clever secret" feel tactile and satisfying |
| **4. High-Angle / Top-Down Diagram** | `50–80 mm` | `55°–90°` downward look | Parallel parking trajectory (`3wD5vT5vPhI`), bus guide-rail alignment (`5KGFRFrYUHU`), knolling parts reveal (`3wD5vT5vPhI`) | Shows spacing, clearance, failure paths, and multi-part layouts |

**Rarely used / intentionally avoided:** Extreme wide fisheye (`<24 mm`), dizzying Dutch tilts, shaky handheld whip-cams, erratic drone spins, heavy rack-focus blur. Clarity always beats flashy camera ego.

---

## 2. Camera Movement Grammar

- **Smooth Tracking / Follow:** Follow one moving agent (leaf rolling through pipe, bus driving onto bridge, car scanning gaps, rider leaning forward) with damped ease-in-out.
- **Vertical Reveal Tilt / Pull-Out:** Pan straight down into underground soil/box interiors, then pull straight back vertically to showcase the full Rube Goldberg system height (`5q2OTg2VQ_8` at `t=52.9s`, `81.4s`; `iVI0OVmQGSQ` at `t=87.1s`).
- **Crash / Failure Zoom-Punch:** Fast 4–8 frame push-in or slight micro-shake (`2–4 px` amplitude decaying over `0.25s`) strictly on mechanical slams (`BANG!`, tip-over, `NOPE` hit, lock `SNAP!`).
- **Turntable / Slight Drift:** Even during "static" explanations, keep subtle `2%–5%` breathing dolly-in or `5°–10°` slow arc drift so frames never feel like frozen slides.

---

## 3. Vertical `9:16` Composition & Safe Zones (`1080×1920`)

```text
+-----------------------------------+ 0%   (top edge)
|       PLATFORM CHROME / DEAD      |
+-----------------------------------+ 12%  (230 px)
|   CALLOUT LABELS (ALL-CAPS)       |
|   e.g. "CHECK VALVE", "NOPE"      |
+-----------------------------------+ 28%  (537 px)
|                                   |
|     HERO SUBJECT / CUTAWAY        |
|     (centered or rule-of-thirds   |
|      biased slightly left to      |
|      clear right-side UI icons)   |
|                                   |
+-----------------------------------+ 72%  (1382 px)
|   1-3 WORD ROLLING CAPTIONS       |  ← Centered, white + thick dark stroke
+-----------------------------------+ 82%  (1574 px)
|   BOTTOM UI / CHANNEL / TITLE     |
+-----------------------------------+ 100% (1920 px)
  Left 5%          Clear        Right 15% (162 px UI rail)
```

---

## 4. Camera Transitions & Continuity Rules

1. **Hard Match-Cut on Action:** Cut directly from the *problem* pose to the *fixed* pose (`red motorcycle crashes → upright orange 1-wheel` in `XPpIORlJC7E` at `t=3.5→4.5s`).
2. **X-Ray Shell Fade Transition:** Keep camera locked while the exterior casing fades smoothly from `100% → 30%` opacity over `0.35–0.5s` (`zs3km4CbM-A`, `3wD5vT5vPhI`) — far cleaner than cutting away!
3. **Directional Continuity (180° Rule):** Lock flow direction per episode (e.g., water/objects flow left→right; uphill target always upper-right or upper-left; rival machines face each other across a vertical center divider).
4. **Scale-Shift Rule:** Never cut between two near-identical shot sizes unless intentionally showing a mechanical pop-upgrade on the exact same silhouette. Alternate `Wide → Medium Cutaway → Macro ECU → Side Diagram → Wide Payoff`.
5. **Beat-Aligned Shot Duration:** Average visual beat changes every **2.0–4.0 seconds** (either a hard cut, an animated assembly snap-in, a callout pop, or a camera reframe), even when a single continuous 3D camera move lasts 6–8 seconds.
