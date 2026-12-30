# WRONG BUS — *Series 2: Flat Stickmen in 3D (`02-flat-stickmen-in-3d`)*

**Project ID:** `PRJ-WRONG-BUS-S2-3D` *(folder: `wrong_train_s2_3d`)*  
**Style Lock:** **`02-flat-stickmen-in-3d`** (flat 2D stickmen casting real shadows inside a textured UE5-style 3D city-bus & street world, moving camera, crisp male narration)  
**Stage:** `01_script` — **Production Lock (Pivot Rewrite: WRONG BUS)**  
**Format:** `9:16` vertical (`1080×1920`), `30 FPS`, **`~59.71s`** (`59–61s` target window). **VO starts on Frame 0; ends directly on the final concrete word (`home.`) with NO outro, NO logo, and NO CTA for seamless looping.**  
**Voiceover Spec:** Single male narrator — warm, confident, slightly amused, close-mic (**ElevenLabs `Liam` `TX3LPaxmHKxFdv7VOQHJ`**). Target pace **`3.40 words/s` (`204 WPM`)** — right inside **`195–210` words** so `Liam` lands naturally inside **`59.0–60.8s`** without rushing! Almost zero pauses (`< 0.25s`).  
**Audio Mastering Spec:** **`-14.0 LUFS`**, LRA `1.5–2.4`, true peak **`-1.3 to -2.1 dBTP`**, subtle pizzicato/pluck music bed `18–22 dB` under voice, crisp SFX on every literal 3D visual cue.  
**Core Framing:** Fictional allegory illustrating real sunk-cost escalation and ignored relationship warning cues through a literal city-bus route — **"The longer you spend on the wrong bus, the costlier the trip home."** Zero cartoon villainy. Zero fake `%` stats.

---

## 1. Quantitative Script & 9-Beat Verification Metrics

| Metric | Target (`02-flat-stickmen-in-3d` + User Brief) | Actual (`PRJ-WRONG-BUS-S2-3D`) | Status |
|---|---|---|---|
| **Exact Word Count** | **`195–210` words** | **`203` exact words** (`203` spoken == `203` whitespace tokens) | **PASS** |
| **Estimated Duration (`Liam` natural pace)** | **`59.0 – 61.0 s`** | **`59.71 s`** @ `3.40 w/s` (`60.60 s` @ `3.35 w/s` / `59.36 s` @ `3.42 w/s`) | **PASS** |
| **Frame-0 Start / Loop Ending** | VO on `f0`, end on concrete noun, no outro/logo/CTA | Starts `"He ignored..."`, ends **`"...home."`** → loops into `"He ignored three open bus doors..."` | **PASS** |
| **Pivot Position (`B7_PIVOT`)** | `54–66%` | Word `127 / 203` (**`62.1%`**, `37.06–40.88 s`) | **PASS** |
| **Night / Turning Moment (`B5_NIGHT_ACT`)** | `~18–25s` | Starts **`23.82 s`** (`"So one night at Stop Three..."`) | **PASS** |
| **Hook Length (`B1_HOOK`)** | `12–16 words`, paradox stated as fact | **`13 words`** (`0.00–3.82 s`) | **PASS** |
| **Role Labels (No Personal Names)** | One named role per character | **`the passenger`**, **`his girlfriend`**, **`a commuter`** | **PASS** |
| **Tense & Contractions** | 3rd person, present tense after hook, contractions | Present tense `B2–B9`; contractions: **`girlfriend's`**, **`You're`**, **`he's`**, **`That's`** | **PASS** |
| **Pronunciation Traps / Banned Clichés** | `0` | **`0`** (`"tear"` removed entirely!) | **PASS** |

---

## 2. Full Spoken Narration (Continuous Read — `203 Words` Exact)

> He ignored three open bus doors, then paid everything just to walk home. You see, the passenger boards at Stop Zero without checking the route sign. His girlfriend's inside in her red bow. So at Stop One, she laughs off his plans: "You're too sensitive." The sign says five minutes. He stays. By Stop Two, he's carrying her bags and canceling friends. She shrugs, "I never asked you to." One hour. A commuter whispers, "Bro, pull the cord! That's your stop!" So one night at Stop Three, his hand grabs the cord beside a worn tag reading two years. Yet he lets go. The bus passes five minutes, one hour, fifteen miles straight to her glowing street. She steps off without looking back. No return buses. But why does he stay on a bus going the wrong way? Well, that bus is headed straight for her stop, not his. Every ignored cue pushes home miles farther out. The return meter flips from two dollars to twenty five, then dies dark. Sunk cost makes past miles look worth losing his peace. Alone at sunrise, he starts the long walk back. Because the longer you spend on the wrong bus, the costlier the trip home.

**Seamless Loop Check:**  
`"...Because the longer you spend on the wrong bus, the costlier the trip home."` → *(loop straight to `f0`)* → `"He ignored three open bus doors, then paid everything just to walk home."`

---

## 3. Complete 9-Beat Production Script (`00:00.00 – 00:59.71` · 30 FPS)

> **Caption Spec:** `Montserrat ExtraBold` (800), pure white, ~6 px black outline (`#1B1517`), soft shadow, centered `y = 70.3%`, single line, hard swap (`0–3f` before word onset), 1 word in `70–83%` of captions.  
> **Character Identity Lock:** Flat 2D stickmen (`#1B1517` ink, `#F7F5F0` day / `#F7EDD4` night soft-gradient head, dot hands, curved rubber-hose limbs, real cast shadows): **The Passenger (`CHR-01`)** = blue scarf (`#3B82F6` → `#607B9C` → `#2563EB`) + navy knit cardigan; **His Girlfriend (`CHR-02`)** = red bow (`#E14957` → `#B8535E`) + rose A-line dress; **A Commuter** = mustard utility vest & cap (`#E8B820`).  
> **Camera Rule:** Moving `24–35 mm` wide lens (`85–88%` active frames), `4–8f` cross-dissolves default, `14f` day-to-night dissolve on `"So one night,"`, hard cuts on reactions/confrontations.

### `[00:00.00 – 00:03.82]` BEAT 1 — PARADOX HOOK (`13 words`)
- **VO:** `"He ignored three open bus doors, then paid everything just to walk home."`
- **Visual (Opening Long-Take):** Low `28 mm` 3D push gliding past sunlit city bus doors slamming shut one-two-three straight onto **the passenger** alone at a dark dusk highway shelter (`NO RETURN BUSES` / `← HOME: 40 MILES`).
- **Signage / FX / SFX:** Three crisp pneumatic door slams + bus horn whoosh right on `f0`.

### `[00:03.82 – 00:09.71]` BEAT 2 — `"YOU SEE,"` + SETUP (`20 words`)
- **VO:** `"You see, the passenger boards at Stop Zero without checking the route sign. His girlfriend's inside in her red bow."`
- **Visual:** Match-move back to bright daylight **`STOP 0 • HOME: 0 MIN`** curb (warm `#fff1dc` sun, blue-violet shadows, `#3f5fd0 → #c9d6ee` sky haze, 15+ street props). Amber bus LED clearly screams **`ROUTE 9 • HER DIRECTION`** — he jogs right past it without glancing up, hopping beside **his girlfriend** (smiling `^ ^` eyes, vivid red bow).
- **Signage / FX / SFX:** Stop sign **`STOP 0 • HOME: 0 MIN`**; front LED **`ROUTE 9 • HER DIRECTION`**; cheerful bus chime (`DING-DONG`).

### `[00:09.71 – 00:20.88]` BEAT 3 — `"SO…"` ESCALATING CUES (`Stop 1` & `Stop 2`, `38 words`)
- **VO:** `"So at Stop One, she laughs off his plans: \"You're too sensitive.\" The sign says five minutes. He stays. By Stop Two, he's carrying her bags and canceling friends. She shrugs, \"I never asked you to.\" One hour."`
- **Visual (One Clause = One Literal 3D Visual):**
  1. `STOP 1` doors slide open: he lifts a plan card; she laughs warmly on her phone dismissing him (`3f` mouth flap on `"You're too sensitive."`). Bright outside sign reads **`HOME: 5 MIN WALK • $2`**. He shrinks slightly, stays seated.
  2. Sky cools overcast grey (`STOP 2`): he balances **both heavy shopping bags** while tapping **`Decline`** on his friend's `"Dinner tonight?"` ping. She casually shrugs (`"I never asked you to."`). Grey shelter sign outside reads **`HOME: 1 HR WALK • $25`**.
- **Signage / FX / SFX:** Phone buzzes, bag crinkle, crisp sign reveals (`5 MIN` / `1 HR`).

### `[00:20.88 – 00:23.82]` BEAT 4 — SKEPTIC QUOTE (`10 words`)
- **VO:** `"A commuter whispers, \"Bro, pull the cord! That's your stop!\""`
- **Visual (Hard Cut Reaction):** Punchy low cut across the aisle to **`a commuter`** (mustard vest `#E8B820`, flat cap) leaning sideways pointing hard up at the glowing yellow overhead stop-cord (`V` brow, `3f` mouth flap).
- **Signage / FX / SFX:** Bus placard: **`PULL CORD TO EXIT`**; quick snappy woodblock *pop*.

### `[00:23.82 – 00:29.12]` BEAT 5 — `"SO ONE NIGHT"` / TURNING MOMENT (`Stop 3`, `18 words`)
- **Visual (`14f` Day-to-Night Dissolve):** Warm sky dissolves straight into dark navy outskirts (`#252B41`) with blooming fluorescent strip lamps. Doors open onto **`LAST RETURN BUS • HOME: 15 MILES`**. His trembling dot hand grips the **yellow stop-cord** right beside his bag's worn brass tag stamped **`2 YEARS`** (blue sweat drop pops with white glint).
- **VO:** `"So one night at Stop Three, his hand grabs the cord beside a worn tag reading two years."`
- **Signage / FX / SFX:** Night wind whoosh, taut cord *creak*, metal tag *clink*, suspended pluck.

### `[00:29.12 – 00:37.06]` BEAT 6 — CONSEQUENCE + COUNTER (`27 words`)
- **VO:** `"Yet he lets go. The bus passes five minutes, one hour, fifteen miles straight to her glowing street. She steps off without looking back. No return buses."`
- **Visual:** His hand slips loose; doors slam shut. Fast montage flashes route distance counter ticking **`5 MIN` → `1 HR` → `15 MILES`** straight into a **warm golden city street built for her destination**. She steps out neatly in her rose dress and walks calmly ahead without glancing back. Behind the bus, cold dark terminus sign lights up: **`NO RETURN BUSES`**.
- **Signage / FX / SFX:** Door *THUD*, escalating counter *CLACK-CLACK-CLACK*, quiet fading footsteps, hollow diesel pull-away.

### `[00:37.06 – 00:40.88]` BEAT 7 — PIVOT (`13 words` · `62.1%` Mark)
- **VO:** `"But why does he stay on a bus going the wrong way? Well,"`
- **Visual:** Low orbital push snapping up past the bus windshield straight to the bold glowing **`HER DIRECTION`** route LED, then racking right back down to **the passenger** blinking `O O` ring eyes alone on the dark curb.
- **Signage / FX / SFX:** Crisp rising pluck sting dropping cleanly before `"Well,"`.

### `[00:40.88 – 00:52.94]` BEAT 8 — LITERAL 3D MECHANISM (`41 words` · `0.8–1.6s` Montage Beats)
- **VO:** `"that bus is headed straight for her stop, not his. Every ignored cue pushes home miles farther out. The return meter flips from two dollars to twenty five, then dies dark. Sunk cost makes past miles look worth losing his peace."`
- **Visual (Show Every Clause Physically in 3D — Zero Flat Charts!):**
  1. Quick elevated 3D street-fork shot: bus turns clearly onto **`HER ROUTE`**, diverging miles away from **`HIS HOME`** sign.
  2. Each flashing warning-cue stop slides a highway mile marker visibly farther away (`5 MI → 15 MI → 40 MI`).
  3. Macro on dashboard **return-fare meter**: flips **`$2`** → **`$25`** → sparks & **dies completely dark (`--`)**.
  4. Quick visual scale: worn **`2 YEARS`** brass tag weighs down one side while his bright blue scarf dims muted slate-grey.
- **Signage / FX / SFX:** Relay *clack*, rising meter *ticks*, electrical *zap-off* on dark meter, muted heartbeat thud.

### `[00:52.94 – 00:59.71]` BEAT 9 — CONCRETE LOOPABLE PAYOFF (`23 words`)
- **VO:** `"Alone at sunrise, he starts the long walk back. Because the longer you spend on the wrong bus, the costlier the trip home."`
- **Visual (Hero Moving Wide → Seamless Loop):** Dark road blooms into **peach-apricot sunrise (`#FFD9B8 / #F7B28E`)**. **The passenger** walks steadily back carrying only his bag — blue scarf billowing vividly back to **`#2563EB`** — while the camera sweeps past a closing empty bus doorway straight back toward **`f0`** on the exact final word **`home.`**!
- **Signage / FX / SFX:** Roadside marker **`HOME ↑`**; crisp sunlit gravel footsteps; warm chord peak resolving cleanly right on **`home.`** (zero tail/silence).

---

## 4. `02-flat-stickmen-in-3d` Pre-Lock Audit Checklist
- [x] **`195–210` Word Target:** **`203` exact words** (`59.71s` @ `3.40 w/s` / `204 WPM`, naturally lands inside `59.0–60.8s` with ElevenLabs `Liam`).
- [x] **Literal `WRONG BUS` Proverb Payoff:** Ends word-for-word on **`"the longer you spend on the wrong bus, the costlier the trip home."`** (`home.` concrete noun loops directly to `f0`).
- [x] **All 9 Formula Beats Exact:** Paradox Hook → `"You see,"` setup → `"So…"` escalating cues (`Stop 1`, `Stop 2`) → quoted skeptic (`"Bro, pull the cord! That's your stop!"`) → `"So one night"` (`Stop 3`, `23.82s`) → consequence + counter (`five minutes, one hour, fifteen miles`) → pivot (`62.1%`) → literal 3D mechanism (`HER route`, diverging home, meter `$2 → $25 → dark`, sunk cost) → sunrise loop payoff.
- [x] **Character Integrity & Fact Check:** One role per character (`the passenger`, `his girlfriend`, `a commuter`), zero villainization, zero fake `%` stats (`Arkes & Blumer, 1985`), zero pronunciation traps, zero banned AI clichés.
