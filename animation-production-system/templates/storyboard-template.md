# Storyboard Template (Contiguous Shot Architecture)

**Project:** `PRJ-___` | **Aspect:** `9:16 (1080×1920)` | **FPS:** `60 fps` | **Target Runtime:** `___ sec`  
**Style Lock:** `Crisp Toon-3D Explainer` (`references/consolidated-style-bible.md`)

> **Rules:** Zero time gaps/overlaps (`start_sec == prev.end_sec`). Visual beat shift every `2.0–4.0s`. Inject verbatim `CHR-xx` / `OBJ-xx` / `ENV-xx` anchors. Separate `CALLOUT` labels (`y=14–28%`) from `CAPTION` words (`y=74–82%`).

## Shot Entry Schema (Repeat per `SH-XX-YY`)

### `SH-01-01` — `[0.00s – 2.80s]` (2.80s) | `SC-01`
- **Narrative Beat:** `HOOK` / `NAIVE_FIX` / `BUT_FAILURE` / `SO_FIX` / `NAMING_REVEAL` / `ANALOGY` / `CATCH` / `CLIMAX` / `PAYOFF`
- **Visual Action (One clear main motion):**
- **Linked IDs:** `CHR/OBJ`: `[...]` | `ENV`: `[ENV-01]` | `VO`: `[VO-01-01]` | `SFX`: `[SFX-001, SFX-002]`
- **Camera Mode & Lens:** `3/4 Hero Orbit (35–50mm)` / `Locked Side Cutaway (Ortho)` / `Macro ECU (50–85mm)` / `Top-Down Diagram`
- **Camera Motion & Screen Direction:** `(e.g., slow ease-in push-in 4%, flow left_to_right)`
- **Cutaway / X-Ray State:** `None` / `Acrylic 30% alpha` / `Cross-section slice`
- **Lighting & State Color:** `(e.g., Daylight #FFF7E6 key; liquid #52BBF3 -> #D1620A)`
- **2D Callout Overlay (`y=14–28%`):** `TEXT` | Color (`#F7D33E`/`#D64F39`/`#6AB647`) | Leader target | Pop frame
- **Comic VFX / FX:** `(e.g., 5 yellow impact stars, white wind arcs, dashed level line)`
- **Rolling Caption Segment (`y=74–82%`):**
- **Transition In / Out:** `Hard match-cut` / `X-ray fade 0.4s` / `Vertical pan`
- **Production Layer / Route:** `blender_3d` / `threejs_3d` / `ai_i2v` / `remotion_2d`
- **Exact Anchor Injection / Prompt Ref:** *(see `scene-generation-template.md`)*
- **Pacing Reason (required if >4.0s):**
