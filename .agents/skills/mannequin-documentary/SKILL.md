---
name: mannequin-documentary
description: Direct a cinematic investigation with faceless white figures, textured clothing and slow camera moves.
---

# Mannequin Documentary

Direct a cinematic investigation with faceless white figures, textured clothing and slow camera moves.

**Default frame** — 2.35:1. Adapt timing to the requested length.

**Try this idea** — Reconstruct a fictional night shift where an entire train arrives empty.

## Visual references

Inspect the 61 study images in the adjacent refs folder before storyboarding. Compare silhouette, lens, palette, typography and shot changes. Use the notes for timing and create fresh artwork.

## Production brief

First identify the opening image, turning point and final image. Plan each shot with time, subject action, camera, words on screen and audio. Keep a model sheet for recurring characters and a palette for recurring sets. Animate a short motion test before the full sequence.

Use the following notes as visual guidance. Frame numbers and timestamps describe examples from style studies. No reference files or prebuilt engine are required to read this guide. Create original scenes and use your own or appropriately licensed assets. Check factual claims and label fictional reconstructions. Follow the requested topic and runtime over example details.

## 3. Visual registers (what each layer looks like)

| Register | Share *(approx.)* | Use for | Refs |
|---|---|---|---|
| **A. Photoreal mannequin scene** | ~50% | Everything that *happens*: people in places | 02–11, 14–18, 21–28, 31–34, 36–39, 43–49, 52–61 |
| **B. Wireframe build-in** | ~2% | Entering a new location; it resolves into A | 01, 13, 35 |
| **C. Red-grid stylised void** | ~4% | Inner states, obsession, "inside the network" (a mannequin at a desk on a black floor with red grid lines and floating red light particles) | 19, 50, 51 |
| **D. Black-void spotlight stage** | ~3% | Abstract or explanatory beats (pools of light on black, a desk and a figure) | 30 |
| **E. Red-grid motion graphics** | ~10% | Relationships, networks, money flows, chapter cards | 20, 29 |
| **F. Documents and headlines** | ~15% | Evidence: affidavits, articles and leaked memos, as paper or screen with yellow highlights | (see §8.3) |
| **G. Archive or stand-in footage** | ~12% | News, protests, servers. **In your version use licensed stock or your own 3D.** | — |
| **H. Audio-quote cards** | ~5% | Interview audio | (see §8.4) |
| **I. Maps** | ~2% | Locating a place: a dark map with grey land, the region highlighted and a dateline | 12, 42 |

**Variants of the mannequin:**
- **Default:** glossy white-grey (refs 31, 56).
- **Red-tinted:** in register C, the whole mannequin and its clothes are lit and graded red (ref 50).
- **Low-poly faceted, dark:** for the betrayer or untrustworthy figure. It is a decimated mesh with flat shading, dark clothes and a hard cyan rim light (ref 53).
- **Hooded silhouette:** for anonymous or unknown actors. It is a hood with a dark void in the face (seen at 6:24).

**Who is NOT a mannequin:** faceless authorities (police at a distance and tactical teams in helmets and balaclavas, refs 11, 46, 54, 55) are **realistic human models whose faces are hidden or far away**. Animals are realistic and textured (the dog, refs 24, 31).

---

## 4. Mannequins: build spec

### 4.1 Body
- **Proportions:** a realistic adult or teen, 7–7.5 heads tall, natural shoulders and **fully articulated realistic hands** (the hands are on screen constantly in macro inserts, refs 27, 28, 56).
- **Head:** a smooth elongated egg. Keep a **faint nose ridge, brow and chin plane**, with no eyes, no lips and no ears (or very soft ear bumps). The neck is a clean cylinder that blends into the collar.
- **No joint seams**: it reads as one continuous moulded body.
- **Source pipeline:** MakeHuman / MPFB2 (CC0) base mesh → in Blender headless, delete the eyes and eyebrows, apply a smooth or remesh modifier to the head and sculpt it into the egg → rig with Mixamo (or keep the MPFB rig) → export GLB with Draco. Alternatively, use a free mannequin from Sketchfab (CC0/CC-BY) and log it in `CREDITS.md`.

### 4.2 Skin material (`MeshPhysicalMaterial`)
```js
const mannequinSkin = new THREE.MeshPhysicalMaterial({
  color: 0xE2E4E8,          // cool white-grey (approx.); in shade it reads #8E939B
  roughness: 0.22,
  metalness: 0.0,
  clearcoat: 1.0,
  clearcoatRoughness: 0.06,  // sharp, glossy speculars: see the highlight streaks on the head in ref 56
  sheen: 0.0,
  envMapIntensity: 1.2,      // it must reflect the room (monitor glow and window shapes) on its curves
});
```
- The head and forearms **must show crisp specular highlights and environment reflections** (window rectangles, monitor glow and RGB strips mirrored on the plastic). That one cue sells the realism.
- Under coloured light the plastic takes the light's colour fully (red-lit = pink-red plastic, ref 26).

### 4.3 Clothes (this is where identity lives)
- **Each main character has one signature outfit for the whole film**: hacker A wears a **red cotton tee + blue jeans** (refs 23, 31), hacker B a **dark green fleece hoodie** (16, 43), the official a **black suit, white shirt and blue tie** (06, 10), and the analyst a **light-blue dress shirt** (37–39).
- **Fabric must be textured:** cotton jersey weave normal map, heather noise in the albedo, a roughness of 0.85–0.95 and a slight `sheen` (0.3–0.5, sheenColor tinted to the fabric). Denim gets a twill normal map and faded albedo. Suits get a fine wool normal map.
- Real folds belong in the geometry: wrinkles at the elbows, waist and collar. Prefer MakeHuman clothes, Sketchfab CC clothes, or Blender cloth-simulated garments baked to mesh. A skin-tight coloured shader on the body is **not** acceptable.
- PBR fabric sources: ambientCG (CC0) Fabric0xx sets, Poly Haven fabric textures.

### 4.4 Posing and acting: "frozen-moment acting"
- Every shot gets **one readable storytelling pose**, chosen as the frame's thumbnail. Pose library:
  - seated typing, hunched forward
  - hand on the back of the head while reading a phone (ref 17)
  - phone at the ear, standing (09)
  - both hands on the head after the raid (56)
  - slumped on a couch (47)
  - arms crossed, chin down, for the betrayer (53)
  - standing in a corridor between two agents (58)
  - hands on the bars in a cell (60)
  - leaning back with a glass of wine on a sofa (36)
- **Micro-motion only** inside a shot: typing finger loops, a slow head turn of ≤15° over 2 s, a breathing scale of 0.5–1% on the chest, a mouse nudge, a slow hand lift of a phone. **Never** walk-cycle across the frame in close shots. Walking appears only in wides and top-downs, as small figures (refs 02, 51).
- **The emotion is in the pose and the camera, never in a face.** To show shock, push in fast on the frozen pose. To show isolation, pull up into a top-down. To show menace, drop to a low angle.

---

## 5. Sets, textures and props

### 5.1 Location kit (build each as a full textured room, not a backdrop)
| Location | Must-have dressing | Refs |
|---|---|---|
| **Teen bedroom A** (US suburb) | A full graffiti mural wall (high-res mural texture), dual monitors with readable UI, an RGB tower with LED strips, a mechanical RGB keyboard, a gaming mouse, wooden bookshelves with books, a framed game poster, a messy bed with a patterned duvet, a dog, a soccer ball and sneakers on the floor, a digital clock (1:36) | 22–28, 31–34 |
| **Teen bedroom B** (UK estate) | A grey wall, a dark wood door, an ultrawide monitor with a purple wallpaper, a white desk, RGB fans, an ashtray and props macro, a gaming chair, a window with flat daylight | 16–18, 43, 45, 48–49 |
| **Agency lobby** | A grey hex-tile and marble floor, black steel and glass curtain walls, a giant floor seal (**make your own fictional seal**), symmetrical columns and overhead pot lights | 02–10 |
| **UK terraced street** | Red-brick terraces with satellite dishes, chimney pots, slate roofs, a wet asphalt road, a red post box, streetlamps, an overcast HDRI | 14, 15, 11 |
| **Whistleblower apartment** | Warm wood slat blinds with daylight streaks, a beige sofa, a wood coffee table, plants, warm 3500 K | 36 |
| **Open-plan office** | Dark wood desks, iMacs, black pendant lamps, foreground foliage, cool blue 6500 K | 37–39 |
| **Interview studio** | A cyclorama, lights on stands, a camera on a tripod, silhouetted crew | 40 |
| **Hallway** (raid) | Wood floor, LED cove lights, posters, doorways | 54, 58 |
| **Prison block** | Steel bars, concrete, sodium and teal light, orange jumpsuit | 60, 61 |
| **Red tunnel / alley** (dream) | Graffiti brick tunnel, everything in red monochrome, orange wall lamp | 50–52 |

### 5.2 Texture rules
- Hero surfaces (wall, floor, desk and the hero prop) get **2K–4K PBR** with normal + roughness + AO. Use KTX2 compression.
- **Wear and clutter are mandatory**: cables, cups, papers, crumbs, scuffed floor, dust on screens. Empty clean rooms read as CG.
- **Screens are real content**: monitors and phones carry `CanvasTexture` or video-texture UIs (terminal windows, file browsers, browser pages, a decrypt progress bar, an "Unknown number" call screen). They are emissive (intensity 1.5–3) and light the scene (pair each with a `RectAreaLight`).
- **Readable inserts:** a phone screen, a login form, a progress bar. Design these UIs yourself, with no real logos.

### 5.3 Free asset sources (log every file in `CREDITS.md` with its licence)
Poly Haven (HDRIs, textures, models, CC0) · ambientCG (CC0 PBR) · Kenney / Quaternius (CC0 props, for background filler only) · Sketchfab (filter "Downloadable" + CC0/CC-BY) · Poly Pizza · MakeHuman/MPFB2 (CC0 humans and clothes) · Mixamo (animations) · BlenderKit free tier (check the licence) · Freesound / Pixabay (SFX, music).
Conversion: Blender headless → glTF → `gltf-transform optimize --compress draco --texture-compress ktx2`.

---

## 6. Camera: the core of this style

### 6.1 Format and lenses
- **2.35:1, 1920×818 render, 25 fps.** Use `PerspectiveCamera` with `filmGauge = 36` and set the focal length in mm via `setFocalLength()`.
- Lens kit: **18–24 mm** (top-downs, rooms and corridors), **35 mm** (default wide), **50 mm** (mediums), **85 mm** (singles and over-the-shoulders), **100–135 mm macro** (inserts).
- **Depth of field:** use the pmndrs `DepthOfFieldEffect` / BokehPass. Inserts are at f/1.4–2 equivalent, where only the subject plane is sharp (refs 18, 24, 27, 28, 33, 59). Mediums are at f/2.8–4. Wides are at f/5.6, with a little softness in the extreme foreground.
- **Foreground occlusion** is used constantly: shoot through glass, plants, chair backs, door frames, bars or a dog's head, out of focus in the foreground (refs 03, 07, 32, 38, 60).

### 6.2 Measured movement speeds (px/s at 1920 wide)
| Shot | Pan x | Pan y | Zoom | Roll |
|---|---|---|---|---|
| Top-down through glass | 0.4 | 10.7 | −0.01%/s | 0 |
| Low-angle wide, phone call | 1.7 | −0.8 | −0.13%/s | 0.07°/s |
| Behind-shoulder at the desk (6.8 s) | −4.7 | 3.4 | −0.59%/s | −0.15°/s |
| Front medium with dog | 2.3 | 3.7 | −1.08%/s | 0.08°/s |
| Exterior → window push | −11.7 | −5.5 | +1.13%/s | 0.12°/s |
| Office through foliage | −11.7 | −14.0 | +0.58%/s | 0.51°/s |
| Apartment couch (8.3 s) | −22.8 | −5.4 | +7.08%/s | 0.16°/s |
| Dog insert | −29.5 | −7.5 | +3.24%/s | 0 |
| Room wide with dog | 48.3 | −2.4 | +2.28%/s | 0.11°/s |
| Street fly-through | −49.3 | 16.5 | +6.82%/s | −4.18°/s |
| Bedroom B dolly-in | −110.8 | 38.0 | +9.92%/s | −3.62°/s |
| **Hands-on-head orbit A** | −163.8 | 63.4 | +7.91%/s | 0.14°/s |
| **Over-shoulder screen orbit** | −128.7 | 123.4 | +7.38%/s | −1.05°/s |
| **Hands-on-head orbit B** | 79.8 | 86.7 | −11.39%/s | −2.01°/s |

**This gives two speed tiers:**
- **CREEP (≈80% of 3D shots):** 0–30 px/s and 0–3%/s zoom, so the frame moves **0.1–1.5% of its width per second**. It is barely perceptible but never zero. Roll is ≈0.
- **SWEEP (≈20%, the dramatic beats):** 50–165 px/s and 7–11%/s zoom, with up to 4°/s banking roll on fly-throughs. Use it for arrivals (fly-through into a location), **orbits around a frozen moment** (the raid) and dives.

### 6.3 Move vocabulary (implement each as a named function)
| Code | Move | How | Example |
|---|---|---|---|
| `CREEP_PUSH` | Slow push-in | dolly 2–6% of the subject distance per second, ease in-out | most mediums |
| `CREEP_SLIDE` | Lateral truck | translate parallel to the subject, 0.05–0.15 m/s, keeping the subject centred via a lerped lookAt | refs 25, 32 |
| `CREEP_PULL` | Slow pull-out revealing the room | dolly back + a slight rise | 22 |
| `CRANE_TOPDOWN` | God's-eye looking straight down, slowly rotating (≤3°/s) or drifting | camera.up tweak, FOV 30–40° | 02, 07, 45, 48, 51 |
| `ORBIT_FROZEN` | **Arc around a still character**, 40–120° in 3–4 s, radius 0.8–1.5 m, with the target on the head or hands and DOF on the subject | `Spherical` interpolation of the camera around the target | 56, 57: the raid |
| `FLY_THROUGH` | Continuous flight from exterior → window → interior, with banking roll ≤4°/s | a Catmull-Rom spline through the window opening; disable near-plane clipping problems by hiding the glass for 2 frames | 14 → 15 → 16, 21 → 22 |
| `WIREFRAME_BUILD` | Points and line edges of the set draw on in black void, then the textured materials dissolve in | `EdgesGeometry` + `LineSegments` with a reveal uniform, `Points` at vertices, then a crossfade to PBR with a dissolve noise mask over ~1.0–1.5 s | 01, 13, 35 |
| `MAP_DIVE` | Dark map → zoom to the region → hand off to wireframe city → textured street | three consecutive moves cut as one continuous push | 12 → 13 → 14 |
| `MACRO_SLIDE` | Insert of a prop: 100 mm, slow slide or rack focus, 2–2.5 s | rack the focus distance over 0.6 s | 18, 27, 28 |
| `OTS_SCREEN` | Over-the-shoulder onto a monitor or phone, slight push | the mannequin's shoulder or head soft in the foreground | 04, 23, 57 |
| `LOW_HERO` | Low angle up at a standing figure, 24–35 mm | camera height 0.4–0.7 m | 06, 09 |
| `SYMMETRIC_WIDE` | Locked-centre frontal wide, slow push | for institutions | 10 |
| `FISHEYE_POV` | Webcam or CCTV view of the subject: barrel distortion and a heavy circular vignette | a post-pass barrel shader, k ≈ 0.35 | 41 |
| `SPLIT_CUTAWAY` | Two rooms side by side divided by a wall, both in one frame (a dollhouse section) | build the rooms adjacent, with the camera perpendicular to the cut plane | 44 |
| `HANDHELD_FLOAT` | Layer on **every** move: Perlin noise of 0.05–0.15° rotation and 2–5 mm position at 0.3–0.7 Hz | it keeps CREEP shots alive | all |

### 6.4 Shot lengths and coverage pattern
- **3D shots run 2–8 s.** Inserts are 2–2.5 s, mediums 3–5 s and establishing or orbit shots 4–8 s. The longest hold is the apartment at 8.3 s *(measured from the sample shots)*. Across the whole film, cut detection gives a median of 2.0 s and a mean of 3.2 s per shot (432 shots), but that includes the fast archive and graphics montages.
- **Coverage pattern for a new scene (copy this order):**
  1. Exterior or map establishing shot with a dateline (CREEP or FLY_THROUGH)
  2. Wide interior with a dateline still on screen
  3. Behind-the-shoulder on the screen, with the name label scrambling in
  4. 2–4 inserts: props that characterise the person (sneakers and ball, poster, dog, clock, ashtray)
  5. A front medium (CREEP_PUSH)
  6. ECU of the hands on the keyboard or mouse
  7. Back to a wide at a different angle for the next beat
- **One narration sentence ≈ one shot.** A shot changes when the *idea* changes, not on a beat clock.
- **The frozen-moment orbit is the signature.** At the peak of every chapter, freeze the character in a pose and cut 3–4 orbit or push angles around the same frozen instant, while the VO describes what is happening (raid refs 54–59).

### 6.5 Transitions
- **Hard cuts are the default** (≈90%).
- **Cut to black** for 1–2 s before chapter cards and before big reveals.
- **Wireframe build-in** when entering a new location for the first time.
- **Fly-through** from the outside into the room (it replaces a cut).
- **Glitch / RGB-split + text scramble** when cutting into or out of the red-grid graphics (6–10 frames).
- **Screen dive:** push into a monitor until its UI fills the frame, then cut to the full-frame UI.
- **Fade from white** is rare; use it for the flashback into memory.

---

## 7. Lighting and grade: realistic low-key

### 7.1 Measured frame statistics (52 stills from the 3D scenes)
| Metric | Median | Range |
|---|---|---|
| Mean luma | **0.21** | 0.05 (betrayer) – 0.45 (backlit ECU) |
| Black point (p1) | **0.004** | 0.000–0.053, crushed |
| White point (p99) | **0.78** | 0.34 (red tunnel) – 1.00 (windows and practicals only) |
| Saturation (mean HSV S) | **0.27** | 0.07 (lobby) – 0.78 (red dream) |
| Corner ÷ centre luma | **0.68** | a strong natural vignette from the lighting, plus a post vignette |
| Shadow colour | neutral to cool (`#0A0B0E`) | warm only in the apartment and raid hallway |

### 7.2 Lighting recipes
- **Night bedroom (default for hackers):**
  - Key: a monitor `RectAreaLight` (6500 K, 6–10 nits-equivalent) on the face and hands.
  - Accent: an RGB strip (magenta / cyan / green) as small `RectAreaLight`s, plus bloom on the emissive strips.
  - Fill: a very low cool HDRI (intensity 0.05–0.15).
  - Rim: a window `SpotLight` with a soft penumbra, at moon blue `#6F86A8`. Refs 16, 22, 25, 49.
- **Overcast day exterior:** an overcast HDRI (Poly Haven "kloppenheim", "overcast_soil" type) at intensity 1.0, no hard sun, wet-look road (roughness 0.3), mean luma ≈0.4. Refs 14, 15.
- **Institution lobby:** cool, desaturated (S≈0.1), overhead pot-light pools on the floor (`SpotLight` grid), a reflective floor (SSR or a roughness 0.15 floor with an env map). Refs 02, 10.
- **Warm apartment:** sun through blinds (a slatted gobo via `SpotLight.map` or real geometry slats), 3500 K, bounce on wood. Ref 36.
- **Cool office:** 6500 K blue ambience, black pendants, foliage in the foreground, the window backlight blown to white for ECU silhouettes. Refs 37–39.
- **Black-void spotlight stage:** pure black world, one or two hard top-down `SpotLight` pools (angle 25°, penumbra 0.4) on a dark floor, nothing else. Ref 30.
- **Red register:** all lights red (`#C21A1A` to `#FF3030`), mannequin and set monochrome red, fog, and an orange practical lamp as the only other hue. Refs 50–51.
- **Betrayer:** near-black, with a single hard cyan rim from behind-below and a flat-shaded faceted mesh. Ref 53.
- **Raid:** a warm hallway with LED cove strips, then flashlight cones (`SpotLight` from the rifle) in the dark room. Refs 54–55.

### 7.3 Renderer settings
```js
renderer.toneMapping = THREE.AgXToneMapping;   // or ACESFilmic; must roll highlights off softly
renderer.toneMappingExposure = 0.9;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.VSMShadowMap;
// Post (pmndrs/postprocessing): N8AO (aoRadius 0.5, intensity 2) → DepthOfField → Bloom (threshold 0.85, intensity 0.6, mipmapBlur) → Vignette (offset 0.3, darkness 0.6) → Noise (opacity 0.03, film grain) → ChromaticAberration (0.0006 at edges only)
```
- **Recommended for final quality:** because characters are near-static and every frame is pre-rendered, use **`three-gpu-pathtracer`** for final frames (128–512 samples per frame, with denoise). Keep the raster pipeline above for previews. Path tracing gives the soft global-illumination bounce and the glossy mannequin reflections that make the references look like Unreal or Blender.
- **Real motion blur on SWEEP moves:** accumulate 8–16 sub-frames per output frame across the shutter (180° = 1/50 s at 25 fps). CREEP shots need no blur.
- **Grade:** lift nothing. Crush blacks to 0.0–0.01, a gentle S-curve, a slight cyan in the shadows and neutral highlights, saturation ×0.9, except in register C.

---

## 8. 2D graphic system (overlays and cutaways)

### 8.1 Dateline and name label
- **Font:** a geometric bold sans (Inter Bold / Manrope ExtraBold / Gilroy-like), white `#F4F4F4`.
- **Glow:** a soft white outer glow (blur 6 px, 60%), plus a **dark-red outer glow** (`#8E0F14`, blur 14 px, 70%) behind it.
- **Position:** bottom-left, with the left edge at **≈5–9% of the width** and the baseline at **≈84% of the height**. Cap height is **≈5% of the frame height** (≈40 px at 818). *(measured from refs 02, 22)*
- **Faint crosshair grid** behind the text: hairlines at 15% white, spanning ~260×120 px around the label.
- **Animate in by scramble:** 8–12 frames of random glyphs (`A–Z 0–9 > < Û Ñ`) resolving left to right into the real text (refs 17, 23 show mid-scramble). Hold it 2–3 s, then scramble out or cut.
- Datelines: "Virginia, 2008" / "England, 2015" / "2015". Name labels: an alias on its first appearance.

### 8.2 Source index
- `[n]` sits bottom-left at x≈4 px, y≈808 px, in a tiny white sans at ~10 px, 70% opacity, on every shot that is backed by a source. When showing a document, add the full citation: `[18] ; source.org - Document title (2015)`. The numbers map to a description source list.

### 8.3 Documents and headlines
- **Paper documents:** an off-white paper texture, a serif typeface, filmed at a steep angle with a **macro lens and very shallow DOF**, a slow slide across, and a **yellow highlighter swipe** (`#F3E33A`, 80%, multiply) animating left to right over the key phrase in ~0.4 s. Grey vignette.
- **Online headlines:** a light-grey page (`#E9EAEC`), a bold italic sans or serif headline, key words highlighted yellow, a slow push or slide, chromatic aberration at the edges.
- **Write your own documents and headlines as fictionalised reconstructions, or cite real public documents accurately.** Never fabricate a real outlet's headline.

### 8.4 Audio-quote card
- Background: a dark, red-tinted, heavily blurred image (a hooded or hat silhouette).
- Speaker alias in bold white top-left of the text block ("Alias:").
- The quote types on word by word in a small white sans, synced to the audio.
- A **red waveform line** (`#E0245E`) across the lower third reacts to the audio amplitude.
- Duration: the length of the clip, 10–45 s.

### 8.5 Red-grid motion graphics
- **Background:** black with a perspective grid floor (red lines `#5A0E12` at 40%) and a red radial glow at the right or bottom edges.
- **Nodes:** white flat icons (a hooded hacker, a server, a building, a laptop) with a white bold label under each.
- **Links:** thin white lines that draw on, with a **red pulse** travelling along them.
- **The camera** slowly dollies and tilts in 3D over the grid; this is three.js too, not flat 2D.
- **Chapter card:** "Chapter N:" (small, ~3% of the height) above the title (bold, ~6.5% of the height), centred, with white glow and scramble-in, on the grid. Preceded by 1–2 s of black.

### 8.6 Maps
- Dark ocean, mid-grey land, white borders, the highlighted region brighter, a red grid overlay and a dateline bottom-left. Use Natural Earth GeoJSON (public domain), extruded slightly in three.js.

---

## 9. Audio

- **Narration:** a calm male or female documentary voice at ~165 wpm. Speech peaks sit at **≈ −16 dBFS** and the film's integrated loudness is **≈ −18 LUFS** (LRA 5.6) *(measured on 2:00–6:00)*.
- **Music bed:** dark ambient or synth pulses, sitting **≈12–20 dB under the voice** (gaps fall to −28 to −40 dBFS *(measured)*). Swell into chapter cards, then drop out for the raid's first second.
- **Foley sells the 3D:** keyboard clacks on every typing insert, a phone vibration, a mouse click, a door bang, boots, rifle rattle, a hard-drive whir, a distant street ambience under exteriors and room tone under interiors.
- **Graphics:** glitch blips on text scramble, a soft whoosh on node links and a low boom on chapter cards.
- **Dramatised dialogue:** processed as a phone call (band-pass 300–3,400 Hz), tagged "AI generated voice" on screen.

---

## 10. Build pipeline

```
project/
  film.json          # the whole film as data
  script.md          # VO with [shot] markers
  CREDITS.md         # every asset + licence + URL
  assets/{models,textures,hdri,audio,ui}/
  src/
    scenes/          # one module per location: buildBedroomA(), buildLobby()...
    characters/      # mannequin factory: makeMannequin({outfit, pose})
    camera/moves.js  # CREEP_PUSH, ORBIT_FROZEN, FLY_THROUGH... (deterministic, take t∈[0,1])
    fx/              # wireframeBuild, scramble text, fisheye, glitch
    graphics/        # redGrid, nodeDiagram, docInsert, quoteCard, chapterCard, dateline
    render.js        # renderFrame(i): deterministic, no Date.now(), no Math.random() without a seed
  tools/export.mjs   # Puppeteer: renderFrame(i) → PNG sequence → ffmpeg
```

**Example `film.json` shot:**
```json
{
  "id": "c1_s07",
  "start": 128.4, "dur": 4.2,
  "register": "A",
  "location": "bedroomA",
  "characters": [{"id": "hackerA", "outfit": "red_tee_jeans", "pose": "seated_typing", "micro": ["typing_loop", "breath"]}],
  "camera": {"move": "CREEP_PUSH", "lens": 50, "fstop": 2.8,
             "from": [1.2, 1.15, 2.4], "to": [1.1, 1.12, 2.15], "target": "hackerA.head",
             "handheld": 0.1, "speedTier": "CREEP"},
  "lighting": "night_bedroom",
  "overlays": [{"type": "nameLabel", "text": "D3F4ULT", "in": 0.3, "hold": 2.5}, {"type": "sourceIndex", "n": 4}],
  "vo": "He starts learning all that he can about how computers work.",
  "sfx": ["keyboard_clack_loop", "room_tone_night"]
}
```

**Render:** 1920×818 at 25 fps, with PNG frames → `ffmpeg -framerate 25 -i f_%05d.png -i mix.wav -c:v libx264 -crf 16 -pix_fmt yuv420p -c:a aac -b:a 256k out.mp4`. For path tracing, render overnight; at that point every frame is a still.

---

## 11. Originality and ethics

- Don't use fern's name, intro, logo, red-grid exact layouts or sponsor segments. Use your own channel identity (choose your own accent colour if you like; red is common, not owned).
- **Real people:** do **not** build lookalike 3D faces of real individuals. The mannequin device covers depictions of real people (faceless, identified only by name label and outfit). Archival footage of real people needs a licence or fair-use justification. Don't generate fake footage, fake quotes or fake headlines of real people or outlets.
- Dramatised dialogue must be labelled (the "AI generated voice" or "reconstruction" tag) and must be grounded in sourced accounts.
- Logos and seals (agencies, brands) are replaced by fictional equivalents in the 3D sets.
- All downloaded assets go in `CREDITS.md`. CC-BY assets get attribution in the video description.

---

## 12. QA checklist (Gemini must verify every item with rendered stills)

- [ ] Every person is a glossy faceless mannequin **with crisp specular highlights and visible environment reflections** on the head.
- [ ] Every garment shows a fabric texture at 100% zoom (weave or twill, plus folds).
- [ ] No surface uses a flat colour without a texture (outside registers C, D and E).
- [ ] Median mean luma across the 3D frames is 0.15–0.30, blacks ≤0.01 and corners darker than the centre.
- [ ] Every 3D shot has camera motion; CREEP shots move ≤1.5% of the frame width per second, and SWEEP shots are only used on arrivals and frozen-moment beats.
- [ ] Each scene follows the coverage pattern (§6.4) with at least 2 macro inserts with shallow DOF.
- [ ] Each chapter's peak includes a frozen-moment ORBIT sequence (3+ angles on one still pose).
- [ ] Datelines and name labels scramble in, sit bottom-left with a red glow, and carry `[n]` source tags.
- [ ] The frame is 1920×818 at 25 fps, VO ≈165 wpm, music ≥12 dB under the voice.
- [ ] Chapters have black → card → place + year dateline, and each ends on a cliffhanger sentence.
- [ ] `CREDITS.md` lists every asset; no real logos and no real-person likeness.

## 13. Common mistakes to avoid

- **Matte clay mannequins.** They must be glossy plastic, or the look collapses into "untextured placeholder".
- **Characters walking around and gesturing.** This style freezes them, and the camera carries the motion.
- **Static locked-off cameras.** Even a 6 s hold drifts.
- **Over-bright, evenly lit rooms.** Use motivated low-key lighting, with large areas falling into near-black.
- **Clean empty sets.** Add clutter, wear, cables and readable screens.
- **Fast cuts in the 3D scenes.** The montage energy belongs to the archive and graphics layers; the 3D breathes at 3–6 s.
- **Glossy fabric or plastic-looking clothes.** Fabric is rough, with a sheen, and the mannequin skin is the only glossy thing.
- **Text that pops in plainly.** Every label scrambles in.
- **16:9 framing.** Compose for 2.35:1, with characters off-centre on thirds and lots of negative space.

---

## Final review

Watch once muted for visual clarity and once with audio for sync. Check first and last frames, contact poses, caption placement and continuity at every cut. Record asset credits. Report what was actually rendered and checked.
