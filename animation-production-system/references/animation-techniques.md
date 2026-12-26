# Animation Techniques & Motion Grammar

Reverse-engineered motion signatures from all six `Spare Earths` references (`60 fps`).

---

## 1. Motion Style Profile

- **Overall Feel:** **Snappy, crisp, playful mechanical precision** — realistic physical cause-and-effect exaggerated just enough (`~10–15%`) for instant mobile readability.
- **Temporal Cadence:** Full **60 fps smooth interpolation** on cameras, rolling wheels, rotating gears, falling water, and sliding belts — paired with **snappy pop-in overshoots** on new modular parts and 2D callout labels.
- **Part Appearance ("Build-On" Animation):** Whenever the narrator says *"So, you add X"*, parts **fly/drop into place rapidly (`0.18–0.30s`)** with `ease-out-back` overshoot (`scale 0 → 1.12 → 1.0` or brief drop bounce), emitting 2–4 tiny comic star puffs or dust pips on contact.

---

## 2. Core Animation Techniques Observed

| Technique | Where Observed | How to Reproduce |
| --- | --- | --- |
| **Modular Snap-Assembly** | Every video (trusses, axles, batteries, filters, nozzles, notched sticks) | Animate parts from off-screen or `z + offset` into locked socket using snappy cubic/back easing (`12–18 frames @ 60 fps`), trigger click/thud SFX on exact lock frame! |
| **Exaggerated Failure Physics** | Ramp buckling (`5KGFRFrYUHU`), wheel falling off (`XPpIORlJC7E`), leaf wind shift (`5q2OTg2VQ_8`), cardboard crash ghost (`3wD5vT5vPhI`) | Hold tension briefly (`0.15s`), snap into dramatic collapse/tilt, trigger comic yellow impact stars + brief `2–3 frame` impact pause / micro-shake |
| **Translucent X-Ray Cutaway** | Cardboard ATM (`zs3km4CbM-A`), cardboard car gearbox (`3wD5vT5vPhI`), leaf pipes (`5q2OTg2VQ_8`) | Animate shader alpha (`1.0 → 0.25–0.35`) or Boolean slice plane keyframed smoothly over `0.35–0.5s` while keeping edge outlines faintly visible |
| **Color-Coded State Visualization** | Ram-pump pipe turning blue→purple→orange (`iVI0OVmQGSQ`), red failure ghosts (`3wD5vT5vPhI`), glowing pulse dots along wires (`XPpIORlJC7E`) | Drive shader emission/base color ramp directly from state keyframe (calm = `#52BBF3`, active/high stress = `#D1620A` / `#D64F39`, success = `#6AB647`) |
| **Stylized Fluids / Airflow** | Wind streak ribbons (`5q2OTg2VQ_8`), ultrasonic echo rings (`3wD5vT5vPhI`), ram-pump water/foam (`iVI0OVmQGSQ`) | Flat toon ribbons, concentric animated torus/ring cards, stepped metaball/blob splash spheres with dark outlines — cleaner & faster than heavy fluid sims! |
| **2D Comic VFX Inserts** | Impact stars (`★`), gloved cartoon hands (`5KGFRFrYUHU`), toy train hitting wall (`iVI0OVmQGSQ`), crossed-out plug/battery/gas icons (`iVI0OVmQGSQ`) | Flat billboarding planes or post-composite vector layers timed tightly to SFX transients (`6–24 frames`) |
| **Minimalist Character Animation** | Plaid neighbor, raccoon heist, goat drinking, helmeted rider | Simple crisp idle bob, leaning torso pivot, fast readable walk/peek cycles, head turns synced to narrative beats. **Skip complex lip-sync** unless a character directly speaks dialogue! |

---

## 3. Timing & Easing Cheat Sheet (at `60 fps`)

- **Component Snap-In:** `10–18 frames` (`0.17–0.30s`), `ease-out-back` (overshoot `1.08–1.14`).
- **Callout Label Pop:** `6–8 frames` (`0.10–0.13s`) scale `0 → 1.15 → 1.0`; hold `1.2–2.2s`; exit fast fade/shrink `6 frames`.
- **Impact Star Burst:** `12–20 frames` (`0.20–0.33s`), radial outward burst + rotate + fade.
- **Cutaway Shell Fade:** `20–30 frames` (`0.33–0.50s`), smooth `ease-in-out`.
- **Camera Reposition / Orbit:** `35–75 frames` (`0.58–1.25s`), smooth `S-curve` (zero linear robotic stops!).
- **Camera Failure Micro-Shake:** `12–16 frames` (`0.20–0.27s`), decaying damped sine (`2–4 px` at 1080w).
- **Dramatic Beat Hold (Pre-Twist):** `15–36 frames` (`0.25–0.60s`) calm stillness right before the twist drops!
