# Visual Identity, Character & Environment System

Detailed visual grammar extracted from all 6 `Spare Earths` references for `visual-style-replication` and `character-and-environment-design`.

---

## 1. Animation Category Verdict

- **Primary Identity (5/6 references, including #1 and #2 viral performers):** **Stylized Cel-Shaded 3D Animation with Dark Ink Outlines** (hybridized with crisp 2D flat motion-graphic callouts, diagrams, impact VFX, and comic props).
- **Secondary Variant (1/6 reference: `3wD5vT5vPhI`):** **Soft-PBR Miniature Craft 3D** (outline-less corrugated cardboard/tabletop aesthetic). Use only when explicitly building a photorealistic craft miniature film.
- **Why this is NOT raw AI diffusion video:** Verified across 609 seconds of 60 fps footage — zero edge boiling, zero morphing wheels/gears/teeth, geometrically accurate rotating text (`ONE TIRE`, `MOUNTAIN COUNTY SCHOOLS`, `BOX BANK 1234 0000`), exact planar Boolean cutaways, and deterministic repeat physics loops.

---

## 2. Character Design System

Three proven character archetypes appear across the references:

| Archetype | Observed Example | Proportions | Design Rules |
| --- | --- | --- | --- |
| **A. Hero Object / Machine as Character** | School bus, cardboard car, 1-wheel bike, cardboard ATM | Slightly chunky/toy-like readable ratios (~1.1–1.25× thicker joints/wheels/bolts for mobile legibility) | Bold primary color body, clearly segmented moving sub-parts, crisp lettering on decals, modular add-ons that snap in progressively |
| **B. Simplified Stylized Human / Proxy** | Plaid neighbor (`5q2OTg2VQ_8`), helmeted rider (`XPpIORlJC7E`), gloved 2D hands (`5KGFRFrYUHU`), red/blue sleeve hand (`zs3km4CbM-A`, `iVI0OVmQGSQ`) | **1:5.5 to 1:6.5** head-to-body ratio; clean cylinder limbs, rounded hands/mitts, zero micro-wrinkles | Either keep faces tiny/distant, obscure with **iconic helmet/visor**, or crop to **expressive sleeved hand/arm** interacting with machines. Eliminates uncanny valley & speeds animation dramatically! |
| **C. Charming Toon Animal Mascot** | Gray raccoon (`zs3km4CbM-A`), hillside goat (`iVI0OVmQGSQ`) | Slightly enlarged head (~1:3.5 to 1:4 total height), **large white outlined eyes with crisp dark circular pupils**, simplified rounded torso/paws | High-readability silhouette, 2–3 muted body tones + 1 bright accent (e.g., teal collar on goat), silent physical comedy/reaction poses |

### Character Continuity Protocol (`CHK-01` Compatible)
1. Assign every recurring character/hero-object a locked `character_id` (`CHR-01`, `OBJ-01`, ...).
2. Lock **5 immutable descriptors**: silhouette ratio, primary HEX colors, ink outline thickness (`px` at 1080p), signature garment/marking (max 2 accessories), and texture pattern (e.g., woodgrain, plaid, glossy orange paint).
3. Never change proportions, face/eye geometry, sleeve color, or outline style between cuts. For state changes (e.g., tired, upgraded, dusty), author a versioned `variant_id` (`OBJ-01-V2`).
4. **Likely Production Method:** **3D modeling + simple FK/IK rigging + vertex/object shaders** (NOT image-to-video generation). If AI generation is used for concept plates or fallback shots, use strict **multi-angle turnaround sheets + reference-image-driven generation (IP-Adapter / Ingredients)**.

---

## 3. Environment Design System

| Stage Type | Observed References | Complexity Level | Readability Trick |
| --- | --- | --- | --- |
| **Clean Studio Test Bay** | `XPpIORlJC7E` | Low (floor grid + curved horizon wall + target ring) | Maximum pop for orange/red hero vehicles and small PCB details |
| **Tabletop / Workbench Craft** | `3wD5vT5vPhI`, `zs3km4CbM-A` | Low-Medium (teal cutting mat, wooden desk, window backplate, 2–3 blurred props) | Cutting-mat grid instantly communicates **real miniature scale**! |
| **Stylized Outdoor Diorama** | `5q2OTg2VQ_8`, `5KGFRFrYUHU`, `iVI0OVmQGSQ` | Medium (simple faceted pine/round trees, grass meadow noise, puffy flat clouds, sliced soil/rock cross-sections) | Background keeps **low detail & soft values**; foreground hero props carry sharp outlines & saturated colors |

### Subsurface / Interior Cutaway Rule
Whenever an environment hides something critical:
- **Ground:** Clean jagged-grass lip over flat brown cross-section soil (`#8B482E`) dotted with **ink-outlined pebbles**.
- **Machines / Boxes:** Toggle front panel to **30–40% translucent tinted acrylic** with clean thin frame edges (never vanish completely so the viewer keeps spatial context!).
- **Pipes / Tunnels:** Slice straight along camera-facing vertical plane, fill interior with **flat high-contrast liquid/air color** that shifts hue under pressure/state change!

---

## 4. Typography & 2D Graphic Overlay System

- **Rolling Spoken Captions:** Lower-center (`y = 74%–82%`), **1–3 words at a time**, extra-bold rounded/geometric sans-serif (`Montserrat ExtraBold` / `Fredoka Bold` / `Poppins ExtraBold`-style), `#F8FAFC` fill, thick `#111317` stroke (`6–9 px` at 1080p) + subtle soft drop shadow. Zero box background.
- **Pop-Up Engineering Callouts:** Upper-center or beside component (`y = 14%–32%`), ALL-CAPS bold rounded sans, `#F8C832` (yellow) for components, `#D64F39` (red) for failures/alerts, `#6AB647` (green) for success; heavy dark outline + slight pop-scale overshoot (`0 → 1.15 → 1.0` over 6–8 frames at 60 fps).
- **Leader Arrows:** Thin crisp white or black curved/straight line ending in a dot or arrowhead touching the exact moving component.
- **Comic VFX Grammar:** 5-pointed outlined yellow stars on impacts (`#F8C832`), crisp white wind-arc lines, dashed horizontal reference lines (`UPSTREAM CREEK LEVEL`), simple progress/meter bars (`MOTOR PUSH`), floating crash-test-dummy center-of-mass circle icon (`#15171C` / `#F8C832`).
