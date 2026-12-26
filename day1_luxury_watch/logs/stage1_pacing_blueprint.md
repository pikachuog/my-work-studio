# Stage 1 — Frame-Accurate Silent Pacing Blueprint

**Timeline Spec:** 40.0 seconds | **24 FPS** | **Frames 0–959 (960 frames total)** | **Silent (NO audio in Blender)**  
**Aspect Ratio:** 9:16 Vertical (`1080 × 1920` final, `540 × 960` / `360 × 640` previews)

---

## Coordinate System & World Scale Convention
- **1 Blender Unit = 1 meter** (scaled cleanly so watch case diameter ≈ `0.42 m` in hero macro scale, i.e., `10×` real-world scale to keep EEVEE shadows, Grease Pencil Line Art / Solidify outlines, and camera clip planes rock-solid with zero floating-point precision artifacts).
- **Tabletop surface:** `Z = 0.0`
- **Gift Box center on table:** `(0.0, 0.0, 0.0)` (base sits flush on `Z = 0.0`, front faces `-Y`, hinged back is at `+Y`, lid opens smoothly around `+Y` back hinge axis to `95°`).
- **Watch assembled center (resting on velvet cushion inside box):** `(0.0, -0.02, 0.36)`, tilted gently toward camera (`+28°` pitch around X) so the openworked dial faces the elevated 3/4 master camera cleanly, matching `ref_master_scene.png`.
- **Exploded View vertical axis:** Watch lifts smoothly from the cushion to hovering presentation center `(0.0, -0.02, 0.95)` and tilts upright toward camera while separating cleanly along its local `+Z` / `-Z` dial axis (or world Z/Y hybrid so every layer reads cleanly in 9:16 vertical framing with the Christmas tree glowing behind it).

---

## Master Shot Breakdown & Blender Timeline Markers

### SHOT 1 — THE CHRISTMAS GIFT (`0:00–0:06` | Frames `0–143`)
- **Markers:**
  - `F000_BOX_REVEAL` (Frame 0)
  - `F110_LID_OPEN_COMPLETE` (Frame 110)
- **Future Audio Cue (Post Only):** *The Twelve Days of Christmas* instrumental (no VO).
- **Main Subject:** Luxury midnight-blue & champagne-gold hinged gift box on honey wood plank tabletop, festive pine sprigs/berries/baubles/curled gold ribbon, richly decorated midnight-blue & gold Christmas tree + winter window in background.
- **Object Movement:**
  - Frames `0–18`: Box sits closed, establishing the cozy Christmas tabletop.
  - Frames `18–110`: Hinged lid rotates smoothly from `0°` to `95°` (Bezier ease-in-out) revealing the Royal Oak–style watch on its navy velvet cushion.
  - Frames `110–143`: 1.3s breathing room admiring the revealed watch (hands ticking subtly).
- **Camera Choreography:**
  - Lens: `42 mm` (classic hero 3/4).
  - Start (`F000`): Elevated 3/4 wide-medium `(1.45, -2.55, 1.55)` tracking `(0.0, 0.0, 0.38)`.
  - End (`F143`): Smooth dolly-in, slight lowering & gentle orbit to `(0.55, -1.35, 0.92)` tracking `(0.0, -0.02, 0.36)`.
- **Transition:** Continuous forward camera motion carries seamlessly into Shot 2.

---

### SHOT 2 — THE HOOK (`0:06–0:13` | Frames `144–311`)
- **Markers:**
  - `F144_HOOK_START` (Frame 144) — *"On the first day of Christmas, my true love gave to me... a luxury watch."*
  - `F228_LONG_PAUSE` (Frame 228) — *1-second dramatic pause (Frames 228–251).*
  - `F252_NO_BATTERY` (Frame 252) — *"But this one has no battery. Its heartbeat comes from hundreds of tiny moving parts."*
- **Object Movement:**
  - Watch sits in open box; gold second hand ticks smoothly (4 Hz / sweeping mechanical tick), balance wheel visibly oscillates through the openworked dial.
  - Frames `265–311`: Sapphire crystal smoothly fades/slides subtly as camera approaches macro distance (preventing clipping artifacts while keeping diagonal specular glint).
- **Camera Choreography:**
  - Frames `144–227`: Smooth push-in from `(0.55, -1.35, 0.92)` to macro dial close-up `(0.08, -0.58, 0.62)`, lens transitioning `42 mm → 55 mm`, tracking watch dial center.
  - Frames `228–251`: Dramatic hold / micro-creep (1.0s) as octagonal bezel & sapphire crystal fill the 9:16 frame.
  - Frames `252–311`: Clean push through the crystal plane to `(0.0, -0.34, 0.50)` revealing the internal midnight-blue skeleton bridges and moving gears.
- **Transition:** Seamless expansion into Shot 3 exploded view.

---

### SHOT 3 — THE MECHANICAL REVEAL (`0:13–0:34` | Frames `312–815`)
- **Markers:**
  - `F312_EXPLODE_START` (Frame 312) — Watch lifts & separates into organized vertical exploded layers.
  - `F360_ROTOR` (Frame 360) — *"Inside, a weighted rotor swings as your wrist moves..."*
  - `F456_MAINSPRING` (Frame 456) — *"...winding a tightly coiled mainspring."*
  - `F540_GEARS` (Frame 540) — *"As it unwinds, gears transfer the energy..."*
  - `F624_ESCAPEMENT` (Frame 624) — *"...to the escapement..."*
  - `F672_BALANCE_WHEEL` (Frame 672) — *"...while a balance wheel vibrates four times a second, regulating every tick. That's how this tiny machine keeps time, powered by motion instead of a battery."*
- **Exploded Layer Stack (Ordered Front-to-Back along Watch Axis, lifted above open box with Christmas tree glowing behind):**
  1. Sapphire Crystal (frontmost)
  2. Hands (Second, Minute, Hour)
  3. Octagonal Midnight-Blue Bezel + 8 Gold Screws
  4. Midnight-Blue Skeleton Bridges + Ruby Jewels
  5. Interlocking Gold & Silver Gear Train
  6. Coiled Mainspring Barrel
  7. Escapement Wheel + Pallet Fork & Oscillating Balance Wheel + Hairspring
  8. Champagne-Gold Case + Integrated Metal Link Bracelet (anchor layer)
  9. Sculpted Champagne-Gold Automatic Rotor + Exhibition Caseback (rearmost)
- **Object Movement:**
  - Frames `312–359`: Smooth Bezier expansion from assembled watch into exploded stack hovering cleanly above the box.
  - Frames `360–455`: Automatic rotor swings briskly in realistic weighted arcs (`±160°` swings + full spin).
  - Frames `456–539`: Mainspring spiral coils tightly & unwinds with visible tension rotation; barrel teeth drive center wheel.
  - Frames `540–623`: Gear train rotates continuously with mathematically locked tooth ratios (`-Z1/Z2`).
  - Frames `624–671`: Escape wheel steps crisply at 4 ticks/sec synchronized with rocking pallet fork.
  - Frames `672–815`: Balance wheel oscillates sinusoidally at exact **4 beats/second** (`2 Hz` full cycle = 4 half-swings/sec = 12 frames per full oscillation at 24 FPS, amplitude `±135°`).
- **Camera Choreography (Continuous Glide — Zero Abrupt Cuts):**
  - `F312–F359`: Pulls back slightly to `(-0.35, -1.55, 1.05)` to frame the full vertical exploded stack in 9:16.
  - `F360–F455`: Orbits smoothly behind/side of the stack to `(0.55, -0.75, 1.05)` framing the swinging **Automatic Rotor**.
  - `F456–F539`: Glides forward-left to `(-0.42, -0.68, 0.98)` framing the **Mainspring Barrel** & coiled spring.
  - `F540–F623`: Weaves smoothly across to `(0.32, -0.62, 0.96)` tracking the interlocking **Gear Train**.
  - `F624–F671`: Tightens onto `(-0.22, -0.54, 0.92)` for the **Escapement** wheel & pallet fork.
  - `F672–F750`: Macro push-in `(0.06, -0.46, 0.90)` (`65 mm`) on the **Balance Wheel** vibrating at 4 beats/sec.
  - `F751–F815`: Smooth heroic pull-back to `(0.45, -1.65, 1.15)` (`45 mm`) showing the entire hovering exploded mechanism working in harmony against the glowing Christmas tree.
- **Transition:** Smooth Bezier collapse into Shot 4 reassembly.

---

### SHOT 4 — THE REASSEMBLY (`0:34–0:40` | Frames `816–959`)
- **Markers:**
  - `F816_REASSEMBLY` (Frame 816) — *"Engineering you can wear."*
  - `F888_OUTRO_ORBIT` (Frame 888) — *"Subscribe to see what Day 2 brings."*
- **Object Movement:**
  - Frames `816–887`: Every watch component glides smoothly back to its **exact Stage 2 transform registry `(location, rotation, scale)`** with crisp Bezier settling into the navy velvet cushion.
  - Frames `888–959`: Completed watch rests in the open gift box, hands ticking steadily.
- **Camera Choreography:**
  - Frames `816–887`: Pulls back smoothly as the watch settles into the box.
  - Frames `888–959`: Gentle premium 3/4 orbit settling into the exact `ref_master_scene.png` composition at `(0.95, -1.75, 1.18)` tracking `(0.0, -0.02, 0.38)` (`42 mm`).

---

## Stage 1 Audit Gate Verification
- [x] Every narration line and pause has a corresponding visual action and Timeline Marker (13 markers total).
- [x] Every major mechanical component (rotor, mainspring, gear train, escapement, balance wheel, hands, crystal, bezel, bridges) has a dedicated visual reveal.
- [x] Total duration locked to exact `960 frames` (`0–959`) at `24 FPS` (`40.0s`) with breathing room at `F110–143`, `F228–251`, and `F888–959`.
- [x] Zero audio strips scheduled.
- [x] Final shot returns cleanly to the `ref_master_scene.png` hero presentation.
