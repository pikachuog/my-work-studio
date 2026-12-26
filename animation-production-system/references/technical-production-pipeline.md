# Technical Production Pipeline Reconstruction

Evidence-based assessment of how the six `Spare Earths` Shorts were realistically produced and the **best practical pipelines** to recreate this exact quality bar in-house.

---

## 1. Evidence-Based Forensic Verdict: How Were They Made?

*(We do NOT claim knowledge of the creator's exact software files; this is probability grounded strictly in observable pixel/audio evidence.)*

| Evidence Observed Across 6 Videos | Pure AI Video (T2V/I2V) | **3D DCC (e.g., Blender / C4D / Maya) + 2D Post** | Hybrid (3D Base + AI Stills/Textures) |
| --- | --- | --- | --- |
| Creator description explicitly writes *"This is a 3D animation"* (3/6 videos) | ❌ Contradicts | ✅ Direct confirmation | ⚠️ Partial |
| Perfect 60 fps geometry stability across 90–123s continuous orbits | ❌ Very unlikely (temporal boiling/drift) | ✅ Exact match | ⚠️ Possible if 3D drives motion |
| Crisp rotating lettering (`ONE TIRE`, `BOX BANK 1234 0000`, `MOUNTAIN COUNTY SCHOOLS`) | ❌ Typically garbles on rotation | ✅ Exact UV/text mesh match | ✅ Match |
| Exact interlocking gears, notched sticks, Boolean cutaways & transparent acrylic walls | ❌ Fails mechanical continuity | ✅ Exact match | ✅ Match |
| Consistent ink outline thickness across silhouettes & interior creases | ❌ Flickers frame-to-frame | ✅ Shader/Line Art/Freestyle match | ✅ Match |
| Soft-PBR outlier (`3wD5vT5vPhI`, corrugated cardboard w/o outlines) | ❌ Unlikely | ✅ Simple shader switch (`Principled BSDF` vs `Toon/Shader-to-RGB`) | ✅ Match |

**Conclusion:** **Very high likelihood (>90%): Stylized 3D animation pipeline** (most practically **Blender EEVEE** with Toon/Shader-to-RGB + Grease Pencil Line Art or inverted-hull outlines, Boolean cutaways, simple mechanical rigs, and 2D motion-graphic compositing in After Effects / Remotion / CapCut / DaVinci Resolve), paired with **crisp neural TTS or consistent close-mic VO**, synced Foley SFX, and bouncy royalty-free/generated underscore.

---

## 2. Recommended In-House Production Pipelines (Choose by Project)

### Route A — **Primary (Matches Reference Quality 1:1): Blender EEVEE + 2D Motion Graphics**
Best for: *Mechanical explainers, "how it works", physical cutaways, inventions, recurring toon props, exact lettering.*

```text
User Idea → Brief → Causal But/So Script → Fact Check
  → VO Generation FIRST (locks exact word timing!)
  → Storyboard + Visual Beat Grid (matched to actual VO timestamps)
  → 3D Asset & Cutaway Prep (Blender cel shader + ink outlines)
  → 3D Scene Animation @ 60 fps (or 30 fps draft)
  → Render Clean Base MP4 / PNG Sequence (Standard color mgmt)
  → 2D Callout Labels + Rolling 1–3 Word Captions + Comic VFX (Remotion / After Effects / CapCut)
  → Layered Foley + Underscore Mix (ffmpeg / Audacity / DaVinci Resolve -> -14 LUFS)
  → QA Frame/Audio Audit → Final 1080×1920 MP4
```

### Route B — **Rapid Hybrid (When Blender Modeling Time Must Stay Low)**
Best for: *Abstract/conceptual explainers (`"what if humans lost the ability to dream"`), fast turnarounds, organic fantasy/neuroscience scenes.*
- **Hero mechanical/diagram beats:** Simple procedural **Three.js** or lightweight **Blender** primitives (fast cel-shaded geometry, exact cutaways, crisp labels!).
- **Expressive organic/story beats:** **AI Image Generation (turnaround-locked reference sheets)** → **Image-to-Video (I2V)** prompted with strict toon-outlined cel-3D style locks (expect retries on hands/text; add all text/labels in post!).
- **2D Overlays & Captions:** Always render in **Remotion / CapCut / After Effects** — never rely on AI video generators for readable text!

### Route C — **Pure AI Video Fallback (Speed-First Concept Validation Only)**
Use **only** for stylized narrative beats where exact interlocking gears/text are not required, with `reference-image-driven generation` (never unanchored pure text-to-video across scenes!). Expect lower geometric continuity than Route A.

---

## 3. Recommended Tool Stack (By Actual Technical Contribution)

| Tool | Role in This Pipeline | Why Needed |
| --- | --- | --- |
| **Blender** *(Primary 3D)* | Cel-shaded modeling, cutaway Booleans, mechanical rigging, ink outlines (`Line Art` / inverted hull), crisp 60 fps EEVEE renders | Free, scriptable via Python (`bpy`), zero geometric morphing, exact style match |
| **Three.js** *(Fast WebGL 3D)* | Lightweight procedural diagrams, rotating cutaways, browser-rendered scenes (`studio_pipeline` already supports it!) | Ultra-fast iteration for clean geometric explainers |
| **Remotion / After Effects** | Word-synced 1–3 word captions, pop-up `CALLOUT` labels w/ overshoot & leader arrows, comic star VFX, waveform HUDs | Pixel-sharp vector typography, zero gibberish, automated word timing |
| **CapCut / DaVinci Resolve** | Rapid timeline assembly, manual polish, subtle color balance, final mix review | Fast human-editable finishing option |
| **AI Image Gen (Nano Banana / Imagen / Flux)** | Reference turnarounds, quick prop concepts, background plates, hybrid story frames | Cuts concepting time from hours to minutes |
| **AI Video Gen (I2V)** | Expressive organic motion shots in Hybrid Route B | Handles clouds, organic crowd/dream scenes faster than hand-sculpting |
| **TTS / Voiceover** | Consistent dry crisp male narrator (`195–230 WPM`) + word-level timestamps | Locks exact pacing *before* animating! |
| **FFmpeg** | Batch frame QA, `ebur128` loudness normalization (`-14 LUFS`), muxing, codec export (`h264`/`rec709`), silence checks | Automated pipeline backbone |
| **Audacity / Python (`scipy`)** | Foley trimming, transient alignment, frequency carving (`2–5 kHz` dip on music) | Crystal-clear VO legibility |

---

## 4. Pipeline Sequencing Flexibility Rule
**VO-First vs. Storyboard-First:**
- For this `Spare Earths` style, **VO-First (right after Script Lock)** is strongly recommended because visual snap-ins, `NOPE`/`SNAP!` pops, and camera punches must hit the **exact millisecond** of spoken keywords (`"Bang!"`, `"Snap!"`, `"1, 2, 3"`, `"Your neighbor has a garage"`).
- Inside the existing `studio_pipeline/`, `storyboard_agent` can still run before `vo_agent` using estimated WPM (`200–220 WPM`), and `vo_agent` flags any `>0.3s` drift so `editor_agent` / `video_gen_agent` lock to actual WAV durations.
