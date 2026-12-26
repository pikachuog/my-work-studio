---
name: cinematic-camera-direction
description: Plans shot selection, focal lengths, camera angles, cutaway framing, motivated camera moves, transitions, and 9:16 mobile safe zones in the Crisp Toon-3D Explainer grammar. Use when creating storyboards, shot lists, Blender cameras, or camera directions for scene prompts.
---

# Cinematic Camera Direction

You direct every lens so complex ideas read instantaneously on a vertical smartphone screen with zero dizzying camera ego.

## Mandatory Shared References
- `animation-production-system/references/cinematography-guide.md`
- `animation-production-system/references/consolidated-style-bible.md`
- `animation-production-system/templates/shot-list-template.md`

## Core Shot Modes (Alternate Purposefully)
1. **3/4 Hero Orbit (`35–50 mm`, elevated `15–25°`):** Establishing premise, modular snap-upgrades, dramatic finale reveals.
2. **Locked Side Cutaway (`70–120 mm` or true Orthographic, `90°` to slice plane):** Explaining mechanics, fluids, balances, brain/body flows, or step-by-step comparisons.
3. **Macro Mechanism ECU (`50–85 mm`, subject fills `60–80%` width):** Highlighting the tiny genius detail (gear tooth, pinhole, synapse, microchip, lock notch).
4. **High-Angle / Top-Down Diagram (`55–90°` tilt down):** Spatial layouts, trajectories, safe/danger zones, circular knolling summaries.

**Avoid:** Fisheye distortion (`<24mm`), chaotic handheld wobble, Dutch tilts, rapid drone spins, heavy DOF rack-focus hiding moving parts.

## Movement & Transition Rules
- **Subtle Alive Drift:** Never leave a frame dead-frozen; add gentle `2–5%` ease-in-out push or `5–10°` slow arc unless holding a crisp pre-twist freeze (`0.25–0.6s`).
- **Impact Micro-Shake:** Strictly on major slams/failures (`12–16 frames @ 60 fps`, `2–4 px` damped amplitude).
- **Vertical Reveal Pull-Out:** Pan/pull back vertically to expose the full system scale right after building underground/interior parts.
- **Preferred Transitions:** Hard match-cut on action (`problem pose → fixed pose`) and **locked-camera X-ray acrylic fade (`0.35–0.5s`)**.
- **180° Screen Direction:** Lock directional flow per scene (`left→right` or `bottom→top`) so cuts never flip orientation confusingly.

## Mandatory `9:16` Vertical Safe-Zone Layout (`1080×1920`)
- **Top `0–12%` (`0–230 px`):** Keep clear (Shorts chrome).
- **Upper Band `14–28%` (`268–537 px`):** Reserve clean space for ALL-CAPS pop-up `CALLOUT` labels + leader arrows!
- **Hero Action Band `28–72%`:** Keep focal subjects and cutaways centered (slightly left if near right-edge icons).
- **Caption Band `74–82%`:** Clear space for `1–3 word` rolling white outlined subtitles!
- **Bottom `82–100%` & Right `85–100%`:** Zero critical text, faces, or moving dials.

## Continuity Checklist
- [ ] Every shot states exact lens/mode, motion easing, and `screen_direction`.
- [ ] No two consecutive shots repeat the same framing size unless an intentional pop-upgrade on the exact same silhouette.
- [ ] Cutaway shots reserve clean backdrop space for pop-up labels & captions.
- [ ] Shot duration hits `2.0–4.0s` per visual beat. Any shot lasting `>4.0s` MUST either split into 2 distinct cuts OR log an explicit mid-shot micro-beat (`t+2.0s` callout swap, X-ray toggle, animated prop snap, or `6–10%` push-in) inside `pacing_reason`.
