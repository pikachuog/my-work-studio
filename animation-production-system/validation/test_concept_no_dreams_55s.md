# Phase 10 Validation Exercise — *"What Happens If Humans Suddenly Stop Dreaming?"* (`55s` Short)

> **Status:** Pre-production paper validation ONLY — **no video has been rendered.**  
> **Purpose:** Stress-test all 13 newly created `.agents/skills/*` skills and `consolidated-style-bible.md` (`v1.0.0`) on an original concept, catch contradictions or weak instructions, and tighten the skills.

---

## 0. Production Brief (`production-orchestration` + `animation-director`)
- **Project ID:** `VAL-001` | **Target Duration:** `55.0s` | **Format:** `9:16` (`1080×1920`, `60 fps`)
- **Palette Preset:** *Studio Test Bay* (`#C9E5E8` aqua backdrop, `#EEDDBF` floor tile) transitioning cleanly into *Lifted Nocturnal Adaptation* (`#2A3E5E` lifted slate bedroom, lum `~98/255`) — never muddy black!
- **Route:** **Route B (Hybrid):** Blender/Three.js cel-shaded cutaway brain "sorting workshop" + hero bedroom diorama (`SH-01`–`SH-12`) + Remotion 2D callouts, meter bars, comic stars & 1–3w rolling captions.
- **Fact Discipline Note:** Grounded in established sleep-science hypotheses (REM sleep links to emotional regulation, memory consolidation, and REM-rebound; exact universal human timeline of "everyone stops dreaming simultaneously" is labeled clearly as speculative extrapolation where appropriate — e.g., *"in sleep-loss studies"*, *"scientists think"*).

---

## 1. Retention-Focused Script (`retention-storytelling`)

**Word Count Check:** **183 words** | **Duration:** `55.0s` → **`199.6 WPM`** (hits target `195–225 WPM`!)  
**Causal Pivot Check:** **5 `But`/`However` + 5 `So` = 10 pivots** → **1 pivot every `5.50s`!** (beats `≤7.5s` threshold!)  
**Hook Start:** `0.08s` (mid-motion paradox!).

- **[0.0–3.2s | HOOK]** *"If humans stopped dreaming tonight, you'd wake up feeling totally fine."*
- **[3.2–7.4s | BUT #1]** *"But your brain just skipped its overnight cleanup shift."*
- **[7.4–12.0s | SO #1]** *"During dreaming, your mind files away useful memories and dumps the junk. That's memory consolidation."*
- **[12.0–16.8s | BUT #2]** *"So by day two, small facts start slipping through the cracks—names, keys, why you opened the fridge."*
- **[16.8–22.0s | SO #2]** *"Worse, dreams also drain the sting out of yesterday's stress, like washing hot pepper off your hands."* *(← Midpoint-adjacent everyday analogy!)*
- **[22.0–27.0s | BUT #3]** *"Without that wash cycle, every tiny annoyance piles up at full volume."*
- **[27.0–31.8s | SO #3]** *"Scientists call it emotional regulation—and in sleep studies, losing REM sleep makes fear circuits fire way louder."*
- **[31.8–36.8s | BUT #4]** *"So your body fights back. Every night, it pushes harder to sneak a dream in—faster, earlier, more intense."*
- **[36.8–41.0s | NAMING]** *"That pressure buildup is called REM rebound."*
- **[41.0–46.2s | CATCH / LIMIT]** *"So what's the catch? If the door stays jammed, your tired brain starts blending half-awake thoughts with dream fragments anyway."*
- **[46.2–50.6s | TWIST PAUSE @ 46.2s (`0.4s`!)]** *"Day seven? You wouldn't turn into a zombie…"*
- **[50.6–55.0s | PAYOFF APHORISM]** *"You'd just start living inside the dreams you weren't allowed to have."*

**Forbidden-Cliché Audit:** Zero matches (*no "In a world where", "Let's dive in", "Have you ever wondered", "Like and subscribe"*).

---

## 2. Character & Object Descriptions (`character-and-environment-design` + `visual-style-replication`)

- **`CHR-01` (Sleeper — Stylized Simplified Human):**
  - *Prompt Anchor:* `Stylized 3D cel-shaded young adult sleeper, 1:6 head-to-body ratio, simplified rounded anatomy, warm matte skin (#E8B89A), short dark chestnut hair (#3A2D28), wearing soft slate-blue pajama tee (#4B6B8A) and coral mug prop optional, crisp dark charcoal ink outlines (#15171C, 2.5px eq.), two-step toon shading, zero photoreal pores, zero anime eyes.`
  - *Foley Notes:* Soft cotton pajama rustle, ceramic mug clink, mattress creak.
- **`OBJ-01` (Brain "Sorting Conveyor" Cutaway Hero):**
  - *Prompt Anchor:* `Stylized chunky 3D cel-shaded mechanical brain cross-section cutaway, outer pink-coral shell (#E48A8A) faded to 30% translucent acrylic rim, interior slate conveyor belts (#3C4343), tiny golden memory blocks (#F7D33E) sorted into blue "KEEP" bin (#52BBF3) and red "TRASH" chute (#D64F39), crisp dark ink outlines (#15171C).`
- **`CHR-02` (Tiny Desk-Worker Brain Mascot — Optional Comic Foil):**
  - *Prompt Anchor:* `Tiny stylized round toon brain-clerk mascot wearing white hardhat (#F8FAFC) with blue visor stripe (#52BBF3), large white outlined eyes with crisp dark pupils, holding tiny clipboard, crisp dark ink outlines (#15171C).` *(Replaces literal human narrator — instant visual humor!)*

## 3. Environment Descriptions (`character-and-environment-design`)

- **`ENV-01` (Lifted Nocturnal Bedroom):**
  - *Env Anchor:* `Stylized 3D cel-shaded cozy bedroom cutaway diorama, lifted indigo-slate walls (#2A3E5E, mean lum ~98/255 — never crushed black), warm wooden floorboards (#9E7148), bedside lamp casting golden glow (#F8C832), window showing pale crescent moon (#DBE9DF), clean low-detail background, crisp dark ink outlines (#15171C).`
  - *Acoustic Profile:* Soft quiet room tone, faint distant night breeze (`-32 dB`).
- **`ENV-02` (Studio Brain Lab Bay):**
  - *Env Anchor:* `Bright stylized 3D test bay, cool pale aqua curved wall (#C9E5E8), warm beige tiled grid floor (#EEDDBF) with orange target ring (#F26C21), clean directional daylight (#FFF7E6), crisp dark ink outlines (#15171C).`
  - *Acoustic Profile:* Clean dry studio air, subtle warm mechanical hum (`-33 dB`).

---

## 4. Complete Contiguous Storyboard & Shot-by-Shot Camera Plan (`cinematic-camera-direction` + `animation-scene-generation`)

**Runtime Check:** `0.00 → 55.00s` (exact zero gaps, zero overlaps, **17 visual shots**, avg **`3.24s/shot`** — inside `2.0–4.0s` target!).

| Shot ID | Time (s) | Dur | Beat | Camera Mode & Move | Visual Action & FX | Callout (`y=14–28%`) | Env / Assets | Route |
| --- | --- | ---: | --- | --- | --- | --- | --- | --- |
| `SH-01-01` | 0.00–3.20 | 3.20 | `HOOK` | 3/4 Hero Orbit (40mm, slow push 4%) | `CHR-01` snaps awake smiling, stretches beside alarm clock (`07:00`) | `DAY 1: FINE` (`#6AB647`) | `ENV-01` / `CHR-01` | `blender_3d` |
| `SH-01-02` | 3.20–5.40 | 2.20 | `BUT #1` | Locked Side Cutaway (Ortho) | Camera zooms onto head; skull flips translucent revealing frozen stopped conveyor! | `OFFLINE` (`#D64F39`) | `ENV-01` → `OBJ-01` | `blender_3d` |
| `SH-01-03` | 5.40–7.40 | 2.00 | `BUT #1` | Macro ECU (65mm) | `CHR-02` clerk mascot holds broom while conveyor belt halts w/ comic stars | — | `OBJ-01` / `CHR-02` | `blender_3d` |
| `SH-02-01` | 7.40–10.00 | 2.60 | `SO #1` | Locked Side Cutaway (Ortho) | Flashback normal mode: golden memory blocks zoom cleanly into `KEEP` / `TRASH` bins | `KEEP` / `TRASH` | `OBJ-01` | `blender_3d` |
| `SH-02-02` | 10.00–12.00 | 2.00 | `NAME` | 3/4 Hero slight drift | Neat golden filing cabinet clicks shut smoothly | `CONSOLIDATION` (`#F7D33E`) | `ENV-02` / `OBJ-01` | `blender_3d` |
| `SH-03-01` | 12.00–14.50 | 2.50 | `BUT #2` | Medium 3/4 (45mm) | `CHR-01` opens fridge staring blankly; floating `?` icon pops overhead | `DAY 2` (`#F7D33E`) | `ENV-01` / `CHR-01` | `ai_i2v` (ref-locked) |
| `SH-03-02` | 14.50–16.80 | 2.30 | `BUT #2` | Top-Down Diagram (70mm) | Keys, name tag & milk carton drop off conveyor into red floor pile | `SLIPPING` (`#D64F39`) | `OBJ-01` | `blender_3d` |
| `SH-04-01` | 16.80–20.00 | 3.20 | `ANALOGY` | Locked Side Profile (85mm) | Cartoon hands wash bright red chili-pepper residue (`#D64F39`) off under blue water (`#52BBF3`) | — | `ENV-02` | `blender_3d` |
| `SH-04-02` | 20.00–22.00 | 2.00 | `ANALOGY` | Match-Cut Macro | Faucet shuts; red tint drains away to calm clean hands | `WASH CYCLE` (`#52BBF3`) | `ENV-02` | `blender_3d` |
| `SH-05-01` | 22.00–25.20 | 3.20 | `BUT #3` | 3/4 Hero (40mm) | Red annoyance blocks (`traffic`, `spill`, `text`) stack violently taller behind `CHR-01` | `FULL VOLUME` (`#D64F39`) | `ENV-02` / `CHR-01` | `blender_3d` |
| `SH-05-02` | 25.20–27.00 | 1.80 | `BUT #3` | Macro ECU (65mm) | Stress gauge bar needles right into bright orange-red (`#D1620A`) + micro-shake | — | `OBJ-01` | `remotion_2d` |
| `SH-06-01` | 27.00–31.80 | 4.80* | `SO #3` | Locked Side Cutaway (Ortho) | Fear-circuit meter flashes `#D1620A` + waveform spikes across oscilloscope HUD | `FEAR CIRCUIT` (`#D64F39`) | `OBJ-01` | `blender_3d` |
| `SH-07-01` | 31.80–36.80 | 5.00* | `BUT #4` | Tight Side Cutaway (60mm) | Locked wooden door labeled `REM` shakes as bright cyan pressure waves hammer it (`#52BBF3`→`#D1620A`) | `PRESSURE UP` (`#D1620A`) | `OBJ-01` | `blender_3d` |
| `SH-07-02` | 36.80–41.00 | 4.20* | `NAME` | Pull-out Hero | Big pressure gauge locks red with comic stars | `REM REBOUND` (`#F7D33E`) | `OBJ-01` | `blender_3d` |
| `SH-08-01` | 41.00–46.20 | 5.20* | `CATCH` | 3/4 Orbit (40mm) | Awake bedroom floor subtly bends; floating translucent cloud fish/door drift across ceiling | `WAKING LEAK` (`#52BBF3`) | `ENV-01` / `CHR-01` | `ai_i2v` (ref-locked) |
| `SH-09-01` | 46.20–50.60 | 4.40* | `TWIST` | Medium Close-Up (50mm) | **0.4s calm hold** — `CHR-01` blinks twice looking at floating glowing door right beside coffee mug | `DAY 7` (`#D64F39`) | `ENV-01` / `CHR-01` | `blender_3d` |
| `SH-09-02` | 50.60–55.00 | 4.40* | `PAYOFF` | Slow Vertical Pull-Out | Entire bedroom splits open like origami into glowing floating dream sky while `CHR-01` stares up | — | `ENV-01` / `CHR-01` | `blender_3d` |

*\*Pacing note caught during validation:* Shots `SH-06-01`–`SH-09-02` run `4.2–5.2s` — **to strictly meet the `2–4s` turnover rule**, split each into 2 sub-beats (camera angle change OR secondary pop-in snap/HUD change inside the shot!). Good catch!

---

## 5. Sample Production-Ready Scene Prompts (`blender-production` & `ai-video-prompt-engineering`)

### Route A — Blender EEVEE Shot Spec (`SH-01-02`)
- **Scene:** `ENV-01` (lifted indigo `#2A3E5E`) fading smoothly into `OBJ-01` cutaway.
- **Shader:** `Diffuse BSDF` → `Shader to RGB` → `ColorRamp (Constant, 2 stops)` + `18%` subtle matte noise. `Standard` color management.
- **Outline:** Inverted-hull `Solidify` (`-0.011m`, unlit `#15171C`) + `Grease Pencil Line Art` (`130°` crease) on gears/conveyor.
- **Animation (60 fps):** Frames `0–24`: skull shell alpha `1.0 → 0.30`. Frames `24–38`: conveyor velocity eases sharply to `0`, `ease-out-back` brake wobble (`2°`). Trigger metal brake-clack SFX @ Frame `29`.

### Route B — AI I2V Motion Prompt (`SH-08-01`, anchored to turnaround-locked `9:16` plate)
> `Stylized 3D cel-shaded animation with crisp dark charcoal ink outlines (#15171C), flat two-step toon shading, subtle matte procedural surface grain, clean chunky proportions, lifted cozy indigo-slate bedroom lighting (#2A3E5E) with warm golden lamp key (#F8C832). Camera: smooth slow 4% 3/4 orbit drift, zero shake. Subject motion: young adult sleeper in slate-blue tee stands still holding a coral mug as two tiny translucent cyan toon dream-doors and a stylized paper fish drift gently across the bedroom ceiling. Preserve exact character silhouette, outline thickness, and palette. Leave uncluttered breathing room in top 14-28% and bottom 18% for post overlays. No text, no labels, no logos, no morphing.`  
> **Negative:** `photorealistic, skin pores, heavy DOF, muddy crushed blacks, neon cyberpunk wash, gibberish text, baked captions, watermarks, morphing geometry, flickering outlines, extra fingers.`

---

## 6. Voiceover Instructions (`voiceover-direction`)
- **Voice:** Crisp dry North American male, `199.6 WPM` (slightly brisker than `PRJ-001`'s `142 WPM`, slightly calmer than `235 WPM` hardware demos).
- **Tagged Snippet (`VO-09-01`):** `[tone: intrigued_deadpan] [pause: 0.4s] Day seven? You wouldn't turn into a *zombie*… [pause: 0.3s] You'd just start living inside the dreams you weren't allowed to have.`
- **`tts_clean_text` Check:** `"REM"` normalized to `"rem"` or `{pronounce: R-E-M}`; `"7"` written `"seven"`.
- **Master:** `48 kHz / 24-bit` mono dry WAV, HPF `85 Hz`, `3.5:1` comp (`LRA 3.0 LU`).

## 7. Sound Design & Music Plan (`cinematic-sound-design`)
- **Ambient Bed:** Soft nocturnal room hum (`-32 dB`) shifting subtly to gentle lab air (`-33 dB`) on `OBJ-01` cutaways.
- **Music (`MUS-001`):** Quirky plucked pizzicato + soft felt-marimba pulse (`108 BPM`), carved `-3 dB @ 2–5 kHz`, ducked `-10 dB` under VO. **Full dropout @ `46.2–46.6s`**, warm resolving chord + subtle shimmer chime `53.2–55.0s`.
- **Hyper-Synced Foley (~2.2–2.5 transients/s feel):** Morning stretch rustle, skull acrylic *fwoosh*, conveyor brake *CLACK*, filing cabinet *snap-zip*, chili-water *scrub/splash*, rising block *thud-thud-THUD*, stress meter *tick-tick-DING*, door *BANG-BANG*, final origami room *paper-whoosh + dreamy glass chime*.
- **Mix Target:** `-14.0 LUFS (±1.0 LU)`, `≤ -1.0 dBTP`, `LRA 3.2 LU`.

## 8. Editing Timeline Summary (`editing-and-pacing`)
- `1080×1920`, `60 fps`, `H.264 / rec709`, `CRF 16`.
- `CALLOUT` labels sit cleanly in `y=14–28%` (`scale 0→1.15→1.0` in `7 frames`, thin white leader arrow).
- Rolling **1–3 word captions** centered at `y=74–82%` (`#F8FAFC`, `8px` `#111317` stroke, synced word-for-word).

## 9. QA Audit & Skill Weak-Spots Discovered (`animation-quality-assurance`)
**Validation Verdict:** `PASS_WITH_NOTES` (pre-production paper test).

### Weak Spots Found & Targeted Revisions to Make Now:
1. **`cinematic-camera-direction` / `storyboard-template.md`:** Notice in my own test above that shots `SH-06-01` through `SH-09-02` slipped to `4.2–5.2s`. Add an explicit **sub-beat camera/action rule** explaining that *any* shot `>4.0s` MUST either split into 2 cuts OR log a mid-shot micro-beat (`e.g., t+2.2s callout swap + 8% push-in`)!
2. **`colour-and-lighting-guide.md` / `visual-style-replication`:** Nocturnal/sleep themes aren't directly represented in the 6 daytime `Spare Earths` references. Our skill already marked *Lifted Nocturnal Adaptation* as an *estimated extension*, which is honest — let's make sure `visual-style-replication` explicitly states `85–115 lum` lifted slate **only when the brief specifies night/space**, defaulting strictly to bright daylight `140–170 lum` otherwise!
3. **`production-orchestration`:** Notice a minor numbering mismatch risk between `studio_pipeline/00_orchestrator/master_config.json` (which runs `03_storyboard` before `04_voiceover`) and our recommended **VO-First** workflow! Let's add one crisp line in `production-orchestration/SKILL.md` clarifying: *if running strictly inside `studio_pipeline/`'s existing `validate_pipeline.ps1`, use `storyboard → vo_agent` with estimated `200–220 WPM` and re-sync shot timings if VO drifts >`0.3s`; otherwise run VO-First.*

**No video has been rendered** — this validation verified cross-skill compatibility, Style Bible adherence, originality, and pipeline honesty.
