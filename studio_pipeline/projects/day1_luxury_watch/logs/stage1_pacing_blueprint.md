# Stage 1 — Frame-Accurate Silent Pacing Blueprint (24 FPS / 960 Frames / 40.0s)

**Audio Policy:** SILENT render only (zero audio strips in VSE; zero audio generated or imported). Timeline Markers lock exact cues for external post-production VO & music sync.

## Watch Spatial Convention (Blender Right-Handed Z-Up, Units = cm-scaled meters where 1 BU = 1m, Hero Watch Diameter ≈ 0.42 BU)
- Table top surface: `z = 0.0`
- Gift box centered at `(0.0, 0.0, 0.0)` resting cleanly on `z = 0.0`, rotated slightly (`-22°` Z) for master three-quarter framing.
- Watch rests tilted cleanly on the navy-blue velvet cushion inside the gift box (face tilted toward front-left camera).
- Exploded view separates along the watch's **local Z axis** (crystal face normal), cleanly hovering above the open box so the decorated Christmas tree glows softly behind it.

## Shot-by-Shot Breakdown

| Shot | Time | Frames | Marker(s) | Subject & Visual Action | Camera Motion & Lens | Future Post-Audio Cue |
|---|---|---|---|---|---|---|
| **1 — The Christmas Gift** | `0:00–0:06` | `0–143` | `F000_BOX_REVEAL`, `F110_LID_OPENED` | Closed midnight-blue & gold box on honey wood table surrounded by pine sprigs, berries, baubles, curled gold ribbon, and glowing Christmas tree + winter window. Lid hinges smoothly open `0° → 95°` (`F16–F110`). | Elevated 3/4 dolly-in (`50mm`), gradual lowering & subtle left-to-right drift settling toward open box. | *Twelve Days of Christmas* instrumental (no VO) |
| **2 — The Hook** | `0:06–0:13` | `144–311` | `F144_HOOK_START`, `F228_LONG_PAUSE`, `F252_NO_BATTERY` | `F144–227`: Smooth push to octagonal bezel & ticking gold second hand. `F228–251`: 1.0s dramatic hold filling 9:16 with sapphire crystal. `F252–311`: Clean push through crystal into skeleton movement. | Dolly macro (`50mm → 65mm`), deliberate slow-in/hold at `F228–251`, continuous glide past crystal plane. | VO: *"On the first day of Christmas, my true love gave to me... a luxury watch. [pause] But this one has no battery. Its heartbeat comes from hundreds of tiny moving parts."* |
| **3A — Explode Reveal** | `0:13–0:15` | `312–359` | `F312_EXPLODE_START` | Watch rises slightly from cushion and separates cleanly into 9 organized coaxial layers against warm Christmas tree bokeh. | Pull back slightly to frame full 9:16 vertical stack (`45mm`). | Continuous VO bed |
| **3B — Automatic Rotor** | `0:15–0:19` | `360–455` | `F360_ROTOR` | Sculpted champagne-gold half-moon rotor swings smoothly on central pivot driving winding gear. | Orbit to side-rear/3-4 macro (`55mm`) framing rotor sweep. | VO: *"Inside, a weighted rotor swings as your wrist moves..."* |
| **3C — Mainspring Barrel** | `0:19–0:22.5` | `456–539` | `F456_MAINSPRING` | Tightly coiled spiral spring inside toothed gold barrel winds then releases stored energy. | Smooth lateral glide + push-in (`65mm`) onto barrel interior. | VO: *"...winding a tightly coiled mainspring."* |
| **3D — Gear Train** | `0:22.5–0:26` | `540–623` | `F540_GEARS` | Interlocking champagne-gold and brushed silver gears rotate in exact tooth-ratio opposing directions. | Weaving glide along gear train arc (`65mm`), gentle roll (`±4°`). | VO: *"As it unwinds, gears transfer the energy..."* |
| **3E — Escapement** | `0:26–0:28` | `624–671` | `F624_ESCAPEMENT` | Silver escape wheel advances in stepped crisp ticks synced to pallet fork rocking between teeth. | Tight macro lock (`70mm`) on fork/wheel engagement. | VO: *"...to the escapement..."* |
| **3F — Balance Wheel & Harmony** | `0:28–0:34` | `672–815` | `F672_BALANCE_WHEEL` | `F672–748`: Gold balance wheel oscillates sinusoidally at **4 beats/s** (2 Hz full cycle = 12 frames/cycle @ 24 fps) with breathing hairspring. `F749–815`: Smooth pull-back showing full exploded watch ticking in harmony. | Macro lock (`70mm`) → pull-back orbit (`42mm`). | VO: *"...while a balance wheel vibrates four times a second, regulating every tick. That's how this tiny machine keeps time, powered by motion instead of a battery."* |
| **4 — Reassembly & Outro** | `0:34–0:40` | `816–959` | `F816_REASSEMBLY`, `F888_OUTRO_ORBIT`, `F959_END` | `F816–887`: All parts snap smoothly back to exact Stage 2 stored transforms (`0.0000` deviation) as camera glides back out. `F888–959`: Slow luxury 3/4 orbit settling on `ref_master_scene.png` composition. | Continuous pull-out (`42mm → 48mm`), smooth Bezier settle into master hero angle. | *Christmas instrumental returns.* VO: *"Engineering you can wear. Subscribe to see what Day 2 brings."* |

## Audit Gate Check
- [x] Every narration beat & pause has an assigned frame window and Blender Timeline Marker.
- [x] Total range: `0–959` (`960` frames = `40.000s` @ `24 FPS`).
- [x] Zero audio strips scheduled.
- [x] Natural `0.5s–1.0s` breathing room built around lid reveal, pause beat, explode reveal, and outro settle.
- [x] Final frame (`959`) returns cleanly to `ref_master_scene.png` hero framing.
**STAGE 1 RESULT: PASS**
