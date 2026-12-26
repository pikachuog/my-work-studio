# LOCKED TECHNICAL STYLE BIBLE — Zack D. Films 3D Explainer Shorts

> **Status:** LOCKED (Phase 1 Output)  
> **Reference Corpus Analyzed (Local Keyframes + Transcripts + Audio/Video Probes):**
> 1. **Short 1:** *How Spies Hid Secrets In Chess Pieces* (`-z_6TmXdPaE`) — 21.7s | 30.00 fps | `-9.7 LUFS` (LRA `1.7 LU`)
> 2. **Short 2:** *Why Dirty Soap Still Cleans Your Hands* (`zi__hgwsAhU`) — 30.4s | 29.97 fps | `-10.2 LUFS` (LRA `1.9 LU`)
> 3. **Short 3:** *Why Moms Are So Good At Finding Things* (`xgrfQMgRBw0`) — 43.5s | 30.00 fps | `-9.5 LUFS` (LRA `1.6 LU`)
>
> **Underlying Production Method (`rea-video` classification):** 100% **3D CGI Rendered Animation** (Blender Cycles/Eevee PBR workflow) with in-world 3D/HUD infographic overlays and minimal burned-in captions. Zero 2D hand-drawn frames, zero cel-shaded ink outlines, zero stock live-action inserts.

---

## 1. Storytelling & Pacing Formula

### Hook Structure (0.0s – 3.0s)
- **Zero-preamble, in-medias-res cold open:** Frame 0 opens directly on an active visual composition (never black, never a title card).
- **Two Proven Hook Archetypes:**
  1. **Immediate Action / Process Hook** (Short 1, Short 2): Starts mid-action (*"The chess piece was hollowed out..."*, *"He washes his dirty hands with a bar of soap..."*) while the camera shows the exact physical object/action.
  2. **Relatable Second-Person POV Question** (Short 3): Puts the camera in a playful, unexpected POV (inside the fridge looking out) paired with a universal *"Have you ever..."* question.
- **Thumbnail / Frame 0 Rule:** High-contrast subject centered in upper/middle third against the signature cyan backdrop or strong foreground framing (chessboard, stainless sink, fridge contents).

### Act Structure & Duration Targets (20s – 45s total)
- **Act I — Setup / Hook (0% – 20% of runtime, ~3–6s):** Establish the everyday object, oddity, or relatable premise in 1–2 continuous shots.
- **Act II — Escalation / Mechanism Reveal (20% – 75% of runtime, ~12–28s):**
  - Introduce the complication or *"Why?"* pivot (~25% mark: *"Then you step up..."* / *"Why is your mom so good at..."* / *"He secretly passed it..."*).
  - Cut or dive into the **hidden mechanism** using scale shifts (macro cutaway of skin & bacteria in Short 2, internal hollow cavity in Short 1, evolutionary flashback + aerial terrain grid in Short 3).
- **Act III — Payoff / Punchline Synthesis (75% – 100% of runtime, ~4–8s):** Resolve the tension visually (secret compartment pops open, bacteria wash away, mom hands over ketchup / dad gives directions) and land on a crisp, understated concluding statement—no loud CTA, no "subscribe" outro.

### Beat Duration & Visual Rhythm
- **Visual Beat Cadence:** New camera framing, scale shift, or action beat every **1.5s – 3.2s**.
- **Continuous 3D Flow over Hard Jump-Cuts:** Scene-cut detection (`gt(scene,0.28)`) confirms minimal hard cuts; instead, beats connect via **continuous 3D camera moves** (dolly-ins, crane pedestals, whip-pans/motion-blurred sweeps, or match-cut scale dives into macro/diorama space).
- **Narration Rate:** ~145–165 WPM, steady, conversational, zero dead air (gaps < 0.25s).

### Audio, Narration & Mix Specs
- **Voiceover Tone:** Calm, matter-of-fact, deadpan-curious male narrator. Even when describing gross or wild concepts (dirty soap, espionage), delivery stays measured and clear—never shouting or hyper-caffeinated.
- **Loudness & Dynamics (measured via `ebur128`):**
  - Integrated Loudness: **`-9.5` to `-10.2 LUFS`** (target **`-9.8 LUFS`**).
  - Loudness Range (LRA): **`1.6` to `1.9 LU`** (tightly compressed for mobile phone speakers).
- **Sound Design:** Crisp, diegetic foley anchored to physical 3D actions (wooden clack, water splash, soap scrub, mechanical click, fridge rustle) + subtle low-level ambient/tension bed tucked ~18–22 dB below VO.

---

## 2. Character / Subject Design

### Rendering Style & Dimensionality
- **True 3D Stylized-Realism (Uncanny-Clean CGI):** Smooth PBR meshes with sculpted anatomical volumes—**NO 2D/2.5D layering and NO black ink outlines/Freestyle strokes** on characters or props.
- **Proportions:** Slightly stylized human anatomy (~6.5–7 heads tall) with subtly enlarged cranium/forehead, simplified clean ears/nose, expressive arched eyebrows, and slightly oversized readable eyes/mouths for instant emotion on small mobile screens.
- **Signature Brand Cast Reuse:** Recurring male protagonist rig in a solid red crew-neck T-shirt (`#BC2723`) with black chest print (`"ZACK D. FILMS"`). Supporting cast (Mom, Spy, Caveman/Gatherer) reuse consistent base facial/body topology across eras (e.g., modern Mom rig redressed in prehistoric hide dress + leopard headband in Short 3 for instant continuity).

### Textures & Surface Detail
- **Skin Shader:** Smooth soft-matte PBR skin with subtle subsurface scattering (SSS) and soft blush gradients around cheeks/eyelids/knuckles; low micro-pore noise so faces read clean at 360p–1080p mobile compression.
- **Hair & Clothing:** Sculpted/groomed clumped hair cards or soft strand grooms; matte cotton/wool fabric shaders (`Roughness 0.75–0.90`) with baked fold shading and minimal high-frequency weave noise.
- **Dirt / FX Decals:** High-contrast dark grime/mud masks blended directly onto skin/shirts (Short 2) for instant visual legibility.

### Animation & Rigging
- **Articulated Hand & Finger Rigs:** Crucial for close-up object manipulation (unscrewing chess piece, holding watch, rubbing soap, handing ketchup). Smooth FK/IK finger curling with deliberate, readable timing.
- **Facial Acting:** Broad, clear blendshape poses (furrowed brow disgust, pursed-lip confusion, knowing smirk) held for 0.6s–1.2s per beat rather than hyper-fidgety micro-tics.
- **Hero Props & Macro Subjects:** Exaggerated tactile geometry (diamond-knurled wooden chess piece with brass threading, glossy wet skin terrain with hairy olive bacteria + blue/yellow amphiphilic surfactant molecules, crisp labeled grocery props).

---

## 3. Environment & Shaders

### Signature Studio vs. Contextual Environments
- **Primary Brand Backdrop (Default Studio):** Clean seamless radial gradient cyclorama—saturated **Signature Cyan-Teal** at outer edges fading to a soft luminous cyan-white halo behind the subject. Used both for studio explainers (Shorts 1 & 2) AND as the stylized sky behind outdoor scenes (Short 3), unifying the entire channel aesthetic.
- **Contextual Interior / Diorama Sets:** Minimalist, low-clutter 3D rooms (dark slate-blue spy office in Short 1, bright teal kitchen with wooden cabinet in Short 3, floating circular aerial diorama island in Short 3) where background props are intentionally softened via shallow depth of field.

### Materials & Shader Rules
- **Ink Outlines:** **NONE (0px)** on all 3D geometry. Separation is achieved purely through value contrast, rim lighting, and shallow DoF—never cel/toon outlines.
- **PBR Material Contrast:** Pair matte characters/cloth (`Roughness 0.75–0.90`) against high-specularity hero props:
  - Brushed stainless steel sink & watch bracelet (`Metallic 0.90–1.0`, `Roughness 0.18–0.32`, anisotropic highlights).
  - Wet skin / water streams / soap foam (`IOR 1.333`, clearcoat `0.8–1.0`, `Roughness 0.05–0.15`, refractive droplets).
  - Varnished wood chess piece (`Roughness 0.25–0.38`) with machined brass interior threads (`Metallic 0.85`, `#F2CC97`).
- **In-World Infographic Shaders:** Pure emissive/unlit overlays integrated directly into 3D space (glowing neon-lime timer pie on watch face, emissive neon-lime contamination glow on soap bar, glowing wireframe topographic grid draped on 3D hills, crisp 2D targeting reticle tracked to 3D bush).

### Sampled Color Palette (Exact Hex Codes from Reference Keyframes)

| Role | Sampled Hex | Source Reference | Usage Rule |
|---|---|---|---|
| **Brand Cyan Backdrop (Outer)** | `#4ABFC6` / `#25C0DF` | S1 F1 / S3 F22 | Signature studio cyclorama & stylized sky |
| **Brand Cyan Backdrop (Mid/Soft)** | `#73BCCB` | S2 F10 | Mid-frame studio wash |
| **Brand Cyan Halo (Center Glow)** | `#B4CACD` | S1 F9 | Soft radial spotlight behind hero subject |
| **Moody Interior Slate** | `#1F3043` | S1 F12 | Spy/night/tension interior backgrounds |
| **Zack Signature Red** | `#BC2723` | S2 F10 | Protagonist T-shirt & primary focal accent |
| **Prop Focal Red (Ketchup)** | `#F66168` | S3 F7 | High-visibility everyday hero props |
| **Suit Charcoal** | `#313135` | S1 F1 | Formal/neutral wardrobe |
| **Skin Midtone (Light)** | `#D2ACA4` | S1 F1 | Neutral-cool studio character skin |
| **Skin Midtone (Warm)** | `#D39C7F` | S3 F1 | Warm-lit character skin |
| **Wood / Warm Prop Brown** | `#D68D74` | S1 F18 | Carved wood, baskets, warm organic props |
| **Machined Brass / Gold** | `#F2CC97` | S1 F3 | Mechanical internals, metallic accents |
| **Emissive Neon Lime (UI/FX)** | `#E6FF57` / `#BAF58A` | S1 F15 / S2 F7 | Watch timer wedge, glowing germ/soap highlight |
| **Infographic Reticle / Accent** | `#DEFF13` / `#FD78ED` | S3 F13 / S3 F19 | High-pop magenta/violet & chart highlights |
| **Surfactant Cobalt Blue** | `#3164EF` | S2 F13 | Scientific diagram particles / molecules |
| **Bacteria Olive / Grass Green** | `#293503` / `#839A42` | S2 F13 / S3 F22 | Microscopic organisms & outdoor terrain |
| **Macro Tissue Rose-Brown** | `#765151` | S2 F13 | Microscopic skin / biological surfaces |
| **Caption Fill / Outline** | `#FFFFFF` / `#000000` | All Shorts | Pure white text with crisp pure-black stroke |

---

## 4. Lighting & Post-Processing

### Lighting Architecture
- **Studio Three-Point Softbox Rig (Default):**
  - **Key Light:** Large soft overhead/front-3/4 area light (`45°` off-axis, `5200K–5600K` neutral daylight), producing soft-edged falloff across faces and crisp specular strips on metal/wet surfaces.
  - **Fill Light:** Broad cool-tinted bounce/HDRI fill from the cyan environment (~`1:2.5` to `1:3` key-to-fill ratio) so shadows remain clean and readable on dim mobile screens—never crushed pitch black.
  - **Rim / Edge Light:** Clean white-cyan backlight on hair, shoulders, and hands (`frame_0012`, `frame_0001`) to separate subjects cleanly from both cyan and dark-slate backgrounds.
- **Moody Interior Variant (Short 1 Act II):** Lower ambient fill (`1:4` ratio), cool slate ambient (`#1F3043`), warm-neutral directional key on the hero hands/object so the eye locks straight onto the chess piece / watch.

### Shadows, Depth of Field & Post-Processing
- **Shadows:** Soft ray-traced contact shadows under props (chess pieces on board, soap dish on sink, hands gripping objects); soft ambient occlusion (AO) in crevices (knurling, fingers, shirt folds).
- **Depth of Field (DoF):** Aggressively used in close-ups and macro shots (simulated `f/2.0–f/2.8` on 50mm–85mm equivalent): razor-sharp focus on the hero object/hand/bacterium, creamy bokeh on background rooms, posters, and foreground props.
- **Bloom & Glow:** Subtle restrained bloom *only* on emissive infographic elements (neon-lime watch slice, glowing contaminated soap, wireframe grid, wet specular highlights). Zero muddy full-frame haze.
- **Fog / Atmosphere:** None in studio shots; light bright aerial haze/vignette only on expansive outdoor terrain/diorama transitions (Short 3 `frame_0013`–`frame_0016`).
- **Color Grading & Contrast:** Clean, neutral-punchy sRGB/Rec.709 filmic tone mapping (AgX / Filmic Medium-High Contrast), slightly lifted blacks (`> #14181E` in shadows), high local saturation on focal accents (`#BC2723`, `#E6FF57`, `#25C0DF`, `#3164EF`).

---

## 5. Camera Choreography & Captions

### Shot Types & Framing Vocabulary (`shot-director` rules)
- **Vertical 9:16 Composition (1080×1920 target; 360×640 reference proxy):**
  - **Medium / Medium-Close Character Shots (MCU):** Subject head in upper third (10%–35% Y), hands & hero prop centered in middle third (35%–68% Y).
  - **Insert / Extreme Close-Up (ECU) & Macro:** Hero prop fills 40%–65% of vertical frame center (unscrewing chess piece, wristwatch dial, bacteria on skin).
  - **High-Angle / Overhead & POV Inserts:** Inside-fridge POV (`S3 F1`), high-angle kitchen walk-in (`S3 F4`), top-down aerial diorama (`S3 F13`) to break monotony every 2–3 beats.
- **Movement Language (One Main Move per Shot):**
  - **Smooth Dolly-In / Push-In:** Used during curiosity build and mechanism reveals (e.g., pushing into the soap bar or chess cavity).
  - **Pedestal / Crane + Tilt:** Vertical axis moves suited to 9:16 framing (rising over the fridge/kitchen, descending onto terrain).
  - **Whip-Pan / Fast Motion-Blurred Sweep:** Used as a seamless 0.2s–0.35s beat connector between characters or time periods (`S2 F4`, `S2 F19`, `S3 F10`) instead of static hard cuts.
  - **Handheld Micro-Drift:** Subtle, barely perceptible float on character MCUs so frames never feel dead-static, while keeping macro/UI inserts locked and stable.

### 9:16 Safe Zones & UI Clearance
- **Top Safe Margin (`0% – 14% Y`):** Clear of critical faces/text (reserved for Shorts top gradient/status bar).
- **Hero Action Zone (`15% – 70% Y`):** All facial expressions, hand actions, and 3D infographics live here.
- **Caption Band (`72% – 80% Y`, centered horizontally `10% – 90% X`):** Sits cleanly *above* the YouTube Shorts bottom title/channel/audio bar (`80% – 100% Y`) and *left* of the right-edge Like/Comment/Share icon column (`84% – 100% X`).

### Caption Specification (Exact Observed Styling Across All 3 Shorts)
- **Typography:** Clean, heavy geometric/grotesque sans-serif (e.g., **Montserrat Bold**, **Proxima Nova Bold**, or **Arial/Helvetica Neue Bold**).
- **Casing:** Natural sentence case (NOT all-caps)—e.g., `The chess piece`, `Then you step up`, `45 seconds`, `Have you ever`.
- **Color & Stroke:** Pure white fill (`#FFFFFF`), crisp thin solid black outline (`#000000`, ~`3–4px` at 1080×1920) + subtle tight black drop shadow (`0 2px 4px rgba(0,0,0,0.65)`).
- **Highlight Style:** **NONE.** No karaoke word-by-word color flashing, no yellow/green active-word swap, no rounded pill background box. Static clean phrase blocks that swap crisply on vocal phrasing.
- **Chunking & Line Count:** **1 single line**, **1 to 4 words** per caption beat (max ~22 characters), synced tightly to narration cadence (~0.6s–1.4s per chunk).
