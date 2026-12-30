---
name: evidence-board
description: Build an investigation around connected exhibits, timed reveals and a moving evidence board.
---

# Evidence Board

Build an investigation around connected exhibits, timed reveals and a moving evidence board.

**Default frame** — 16:9. Adapt timing to the requested length.

**Try this idea** — Reconstruct a fictional museum mix-up using two tickets, a clock and a floor plan.

## Visual references

Inspect the 25 study images in the adjacent refs folder before storyboarding. Compare silhouette, lens, palette, typography and shot changes. Use the notes for timing and create fresh artwork.

## Production brief

First identify the opening image, turning point and final image. Plan each shot with time, subject action, camera, words on screen and audio. Keep a model sheet for recurring characters and a palette for recurring sets. Animate a short motion test before the full sequence.

Use the following notes as visual guidance. Frame numbers and timestamps describe examples from style studies. No reference files or prebuilt engine are required to read this guide. Create original scenes and use your own or appropriately licensed assets. Check factual claims and label fictional reconstructions. Follow the requested topic and runtime over example details.

## 2. THE LOOK: STYLE BIBLE

### 2.1 The board (the "world")
- **Surface:** deep desaturated **teal-green felt/paper**, mottled with soft cloudy noise. Base `#1f3634`, lighter mottles up to `#2c4a47`, dark blotches `#142422`. No pure black, no saturated colour.
- **Map layer:** a faded topographic / road map printed on the board: thin lines in `#5f8a86` at 35–55 % opacity, place names in a **condensed grotesque, all caps**, `#8fb3ae`, 45 % opacity. Mainly shown **one key region**; extra regions only where the story goes.
- **Lighting:** the board is lit by a **soft warm-white "desk lamp" pool** (radial gradient, +25 % brightness in the centre) that **slowly drifts** across the board, plus occasionally a **slow sweeping shadow band** (like a ceiling fan or window blind passing, 6–10 s cycle, 15 % darkening). Everything outside the pool falls off into a **heavy vignette** (edges −55 %).
- **Film treatment (always on):** fine **film grain** (animated, 4–6 % strength), a gentle **exposure flicker** (±2 %, 8–12 Hz noise), a very slight **chromatic aberration** at the frame edges (1 px), and a **soft-focus falloff** on items far from the camera's focus point (depth illusion).

### 2.2 Colour tokens (use these exact values)
| Token | Hex | Use |
|---|---|---|
| board | `#1f3634` | evidence-board base |
| board-light | `#2c4a47` | mottles, lit area |
| map-line | `#5f8a86` | map roads/contours |
| paper | `#ebe4d0` | memos, cards, photo borders |
| paper-shadow | `#c9bfa5` | paper edge darkening |
| ink | `#1d1b18` | typed text on paper |
| red | `#c8202a` | strings, pins, circles, underlines, stamps, title |
| tag-bg | `#0e1413` at 88 % | name-tag boxes |
| tag-text | `#e9e6dc` | name-tag text |
| title-white | `#f2eee3` | year cards, thesis |
| sepia-bg | `#cfc2a0` → `#8c7d5c` | vintage 2D inserts |
| intertitle-bg | `#0d0c0b` | intertitle cards |

**Red is the only accent colour.** It means *connection, emphasis, verdict*. Never use any other bright colour.

### 2.3 Typography
- **Serif display** (year cards, intertitles, thesis, film title): a sturdy bold book serif, e.g. **Source Serif 4 Bold** or **Libre Caslon Text Bold** (fallback **DejaVu Serif Bold**). Sentence case for intertitles ("Two hours later."), all-caps for the film title.
- **Mono / typewriter** (name tags, memo text, labels, small subtitles): **IBM Plex Mono SemiBold** or **Courier Prime Bold** (fallback DejaVu Sans Mono Bold), ALL CAPS, letter-spacing +6 %.
- **Separator character in tags:** a middle dot with spaces, `PLACE · TIME` (for example `HENDERSON, NV · 7:55 PM`, `GOV. FIFE SYMINGTON · JUNE 1997`).
- There are **no captions/subtitles of the narration**. The only text on screen is diegetic (tags, memos, cards) or title cards.

---

## 3. ASSET KIT (build each as a reusable component)

### 3.1 PHOTO CARD
- A black-and-white archival photo (desaturated, contrast +15 %, slight warm cast, grain, light scratches) mounted in a **cream border** (`paper`, 3.5 % of the card width; the bottom border is the same width, it is not a Polaroid).
- **Rotation:** random −4° to +4° (seeded). **Drop shadow:** offset (8, 14) px, blur 22 px, 55 % black. Paper edges slightly darkened.
- **Entry:** the card **drops onto the board**: from scale 1.12 and 0 % opacity, plus 30 px up, to scale 1.0 over **10 frames** (easeOutCubic), with a 2-frame shadow "contact" tighten. A pin dot appears at the string anchor.
- Photos: use **user-uploaded real photos** when given. Otherwise generate *archival-style* images that **do not depict identifiable real people** (see section 10): use objects, places, aircraft, documents, crowds from behind, or silhouettes.

### 3.2 DOCUMENT CARD: memo / dossier / cable
- Off-white **lined index-card / memo paper** (`paper`, faint ruled lines `#d6ccb2`, slight fibre noise, darker edges), drop shadow as above, rotation ±2°.
- **Header** line in mono bold: `ORG / UNIT — DOC TYPE` (e.g. `USAF / LUKE AFB — CASE MEMO`, `INTERNAL MEMO // NOV 6, 2026`, `CASE DOSSIER // SUBJECT`, `TOP SECRET // ETO 1944`), then a subline (`OPERATION SNOWBIRD (MAR 1997)`).
- **Body:** 2–5 short lines starting with `> `, typewriter mono, `ink` colour. Real, sourced facts only, paraphrased in telegraphic form (`> 8:30 PM SILENT V-CRAFT:` / `UNEXPLAINED BY FLARE DROP`).
- **Type-on:** text can type in at **25 characters/s** when the card is first focused, with a typewriter click per character.

### 3.3 NAME TAG / LABEL
- A black box (`tag-bg`), padding 10×18 px, mono caps text (`tag-text`, 30–36 px at 1080p).
- **Type-on** at 18–24 chars/s with a **blinking underscore cursor** `_` while typing. The cursor stays 0.5 s after typing, then disappears.
- Attached to its subject by a **thin red leader line** (2 px) ending in a **red pin dot** (8 px).
- Placement: above or below a photo, beside a map point. **Never cover a face.**

### 3.4 RED STRING + PINS
- **Pins:** red dots 10–12 px with a 2 px darker rim and a tiny highlight.
- **String:** 2–3 px `red` line with a very slight sag (quadratic curve, sag 1–2 % of length), 85 % opacity, soft shadow.
- **Draw-on:** strings **grow** from the start pin to the end pin over 12–24 frames (easeInOutSine). Routes on maps are **dashed** (dash 18, gap 12) and draw on progressively *as the narrator names each waypoint*.

### 3.5 RED CIRCLE (WOBBLE) / UNDERLINE / STRIKE-THROUGH
- Hand-drawn **marker** look: 4–5 px stroke, `red`, slightly rough edge, 92 % opacity.
- **Circle:** an imperfect ellipse that **overshoots its start point** (draws 370°), with wobble ±3 % radius, drawn over **10–14 frames**.
- **Underline:** a slightly uneven line under the key words, **snaps** on over 6–8 frames, **exactly on the spoken key word**.
- **Strike-through:** across the debunked phrase, 6 frames.

### 3.6 STAMP
- A rubber-stamp word in **distressed bold serif caps** inside a double rectangle border, `red` at 85 % with ink-texture holes (noise mask), rotated **−8° to −14°**.
- **Slam:** from scale 1.6 and 0 % opacity to scale 0.96 over **4 frames**, then settle to 1.0 over 3 frames. A **2-frame camera shake** (6 px) and a dull thud SFX.
- Words: `CONTESTED`, `PROBED`, `CLASSIFIED`, `DENIED`, `UNSOLVED`, `CONFIRMED`, `REDACTED`, `CLOSED`. Use **max 2 stamps per minute**.

### 3.7 YEAR_CARD
- The board dimmed to 35 %, map faint, a **warm flash** (exposure +40 % then decaying over 12 frames) on the cut-in.
- A small mono line on top (`13 MARCH`, `NOVEMBER`, `WESTERN FRONT`), then a **big serif year** (`1997`, 150–170 px) with **thin horizontal rules** extending left and right through its middle (1 px, `title-white` at 60 %).
- **Rolling digits:** the year arrives as an **odometer roll**: digits spin vertically from an earlier year (e.g. `1993 → 1997`, `2020 → 2026`), with the last digit settling last, over ~18 frames.

### 3.8 INTERTITLE
- Near-black card (`intertitle-bg`) with a **double thin border** (cream, 1 px outer + 1 px inner, 14 px apart) and **red dots in the four corners**.
- A serif headline (`Two hours later.` / `$7.5 Billion.`), a **short red rule** under it, a mono subline (`10:00 PM — Sierra Estrella Mountains`), and a serif line of body text (`A second wave lights up the sky.`).
- Film damage: one or two **vertical scratch lines** drifting, flicker ±4 %. It appears with a soft fade or as the end of a vintage insert.

### 3.9 VINTAGE_2D_INSERT: sepia silent-film sequence
- Reached by an **iris wipe** (a circular mask closing to black on the board and opening on sepia, 14 frames each way), and left by an iris back to the board.
- **World:** flat 2D on **aged sepia paper** (`sepia-bg` gradient, blotches, a vignette with rounded-corner "projector gate" frame). There are visible **vertical film scratches**, dust specks, gate weave (±2 px jitter) and strong flicker (±6 %).
- **Drawing style:** simple flat shapes with thin dark-brown outlines. **People are minimal silhouettes**: a circle head and a rectangle body/legs in near-black, with no faces. Buildings are boxes with square windows. Mountains are triangles. Craft and vehicles are flat dark shapes, with lights as glowing dots.
- Used for **schematic maps** (place dots, mountain glyphs, a red dashed route, red circles, red mono labels such as `SILENT V-CRAFT`) and **re-enactment** moments (onlookers pointing at the sky; a crate labelled `AI GPUS` moving between warehouses).
- Animation is **limited**: shapes slide, arms raise in 2 poses, craft glide at constant speed, lights pulse.

### 3.10 MAP CLOSE-UP
The board's map at higher zoom. Place names faint. Red circle on the key city. Pins appear at named places with name tags, and the dashed red route grows between them.

### 3.11 DATA OVERLAY
When a number matters (a stock drop, a count, a distance), a **thin white hand-drawn line chart** or a counter is drawn **over a photo or on the board**, as a white 3 px line that draws on left to right, with a mono label. Keep it simple and monochrome.

### 3.12 THESIS + TITLE_GLITCH
- **Thesis:** the board is dimmed to 30 %. A small mono line (the "official answer", e.g. `MILITARY FLARES.`) gets a **red strike-through**. Then a big serif line **types or wipes in word by word** (`STILL UNSOLVED`), followed by a **red full stop** (`.` in `red`) as the last beat.
- **Title glitch:** a **4–6 frame digital glitch** (RGB split ±12 px, 6–10 horizontal slice displacements, a white noise burst) resolves to the **film title in red serif caps** (`THE PHOENIX LIGHTS`) with a mono subline (`MARCH 13, 1997 · ARIZONA`). Hold it 1.5 s, then fade to black over 18 frames.

---

## 4. BEAT TAG VOCABULARY (the only beats you may plan with)

| Tag | What it is | Typical length | Must contain |
|---|---|---|---|
| `YEAR_CARD` | Cold open: date + place over a dimmed board | 3–4 s | warm flash, rolling year |
| `CONNECT` | Camera travels the map; pins + red string trace a route or link | 4–10 s | pins appear on each spoken place |
| `NAME_TAG` | Black mono label types on next to a subject | (inside other beats) | `SUBJECT · DATE/ROLE` |
| `REVEAL_PHOTO` | A photo card drops onto the board, the camera settles on it | 3–8 s | a slow push-in + a tag |
| `DOC_FOCUS` | The camera pushes in on a memo/dossier; text readable | 4–10 s | typed text, the key line visible |
| `HIGHLIGHT_LINE` | Red underline / wobble circle on the spoken key phrase | (inside DOC_FOCUS) | timed to the word |
| `STAMP` | Verdict stamp slams | (inside DOC_FOCUS) | thud + shake |
| `STAT_CARD` | Intertitle with a big number (`$7.5 Billion.`) | 2–4 s | serif number + mono context |
| `INTERTITLE` | Time-jump / chapter card | 2–4 s | double border, red corners |
| `VINTAGE_2D_INSERT` | Iris into the sepia silent-film sequence | 6–12 s | iris in/out, silhouettes |
| `NETWORK_REVEAL` | Wide pull-out showing the **whole board**: every item pinned so far, all strings | 3–5 s | everything in its original position |
| `THESIS` | Debunk strike-through, then a serif conclusion | 2–4 s | red full stop |
| `TITLE_GLITCH` | Glitch cut to the red title | 2–3 s | title + date/place subline |

**The standard 60-second shape:** `YEAR_CARD → CONNECT(+NAME_TAG) → VINTAGE_2D_INSERT/INTERTITLE → REVEAL_PHOTO(+NAME_TAG) → DOC_FOCUS(+HIGHLIGHT_LINE+STAMP) → REVEAL_PHOTO(+DOC_FOCUS) → NETWORK_REVEAL → THESIS → TITLE_GLITCH`.
For longer films, repeat the middle (`CONNECT / REVEAL_PHOTO / DOC_FOCUS / INSERT`) per chapter, add an `INTERTITLE` per chapter, and do a mid-film mini `NETWORK_REVEAL` every ~2 minutes.

---

## 5. CAMERA AND DIRECTING

### 5.1 One continuous board (the key to the "Netflix" feel)
Build **one large board canvas** (for example 7680×4320, i.e. 4× the frame) and **place every photo, memo and tag at a fixed position on it before rendering**. Lay it out like a real investigation: the map in the centre, photos and documents around it, strings running back to the map points. The camera is a **virtual 2D camera** (x, y, zoom, rotation) flying over this canvas. Because positions never change, the final `NETWORK_REVEAL` pull-out shows **exactly** the items the viewer saw, where they saw them, all connected. That pay-off is mandatory.

Depth illusion: give the board layers parallax (map 1.0, cards 1.04, tags 1.06, foreground dust 1.15) and blur the layers away from the camera's focus point slightly (0–3 px).

### 5.2 Motion rules
- **The camera never stops.** During every hold it makes a **slow push-in** (zoom +4–8 % over the beat) with a gentle drift (10–30 px) and a tiny rotation (±0.5°). Easing is `easeInOutSine`.
- **Whip-pan** between items that are far apart on the board: 8–12 frames, `easeInOutCubic`, with **directional motion blur** (accumulate 6–8 sub-frames along the motion). A soft whoosh SFX.
- **Glide** between nearby items: 18–30 frames, following the red string so the eye travels along it ("Pull across a red string to…").
- **Push-in to read:** for `DOC_FOCUS` zoom until the memo fills **60–70 % of the frame width**. The text must be readable at 1080p for at least 2 s.
- **Pull-out** for `NETWORK_REVEAL`: 2.5–4 s, from the last item out to the full board, decelerating.
- **Framing:** the subject sits in the centre third. Leave space for its tag. Photos are never cropped by the frame edge while being "read" (except deliberately at the edge during whip-pans; partial cards at frame edges are good for depth).

### 5.3 Rhythm and sync
- **One visual event every 1.5–3 s** (a pin, tag, string, card drop, underline, stamp, camera move). Never more than **2.5 s** with nothing new happening.
- **Beat changes land on sentence starts.** **Micro-events land on the exact word** (place names → pins; names → tags; key phrase → underline; verdict → stamp). Use the word timestamps: an event starts **2 frames before** the word's onset.
- **Breathing room:** after a big reveal (a stamp, a shocking number), hold 0.6–1.0 s with only the slow push.
- **Transitions:** mostly *camera moves on the same board* (no cuts). Hard cuts are only for `YEAR_CARD` in, `INTERTITLE`/`STAT_CARD` in and out, and a 2–4 frame **dip to black** between major chapters. Iris wipes are only for vintage inserts. A glitch cut is only for the title.

---

## 6. SCRIPT FORMULA (reverse-engineered from the tutorial's sample films)

Both sample scripts follow the same shape. Write every script like this:

1. **Cold open with date, place and the impossible fact** (1–2 sentences).
   *"On the night of March 13, 1997, thousands of people across Arizona looked up and saw something that shouldn't have been there."* / *"November 2026. Inside four days, the most powerful chief executive in Silicon Valley resigned."*
2. **Chronological escalation with concrete specifics**: exact times, distances, numbers, names, places. Every sentence names something the board can show.
   *"Starting near Henderson, Nevada, a silent, mile-wide V-shaped formation glided three hundred miles south…"*
3. **Second event / complication**: "Two hours later…", "Then, investigators traced…"
4. **The official response**, often absurd or suspicious ("staged a press conference with an aide in an alien mask").
5. **The official explanation** ("the Air Force blamed military flares…").
6. **The contradiction**, using the hinge *"That might explain X — but not Y."*
7. **The reversal**: a key figure changes their story, or a document surfaces ("Ten years later, Symington reversed course…").
8. **The final status line**, which mirrors the title: *"Nearly thirty years on, the Phoenix Lights remain officially unsolved."*

**Style rules:** a calm, authoritative narrator, past tense, third person. Sentences of 8–22 words, numbers spoken naturally ("three hundred miles"). Not one adjective that a fact could replace. No rhetorical questions in the cold open. No "in this video". No calls to action. **Every sentence must map to at least one board event.** Write the beat plan and script together so they match.

---

## 7. SOUND
- **VO:** the user's ElevenLabs MP3 is the master clock. Never time-stretch it.
- **Music bed:** a low, tense documentary drone/pulse (sub-bass swell, sparse piano or a ticking clock texture), −26 LUFS under the VO, ducking −4 dB while speech is present. It rises on `NETWORK_REVEAL`, cuts to silence for one beat before `TITLE_GLITCH`, then hits a low boom with the title.
- **SFX (subtle, −20 to −24 LUFS):** paper slide/drop for each card, a soft pin tap, a string "zip" on draw-on, typewriter clicks for type-ons, a marker squeak for circles and underlines, a heavy stamp thud, a whoosh on whip-pans, a projector rattle under vintage inserts, a digital glitch burst on the title.
- Master at **−14 LUFS integrated**, peaks ≤ −1 dBTP, AAC 192 kbps.

---

## 8. TIMELINE DATA (build this internally before rendering)

```json
{
  "fps": 30, "w": 1920, "h": 1080, "audio": "voiceover.mp3", "duration": 61.5,
  "board": {"w": 7680, "h": 4320, "map": "arizona_corridor", "lampPath": [[3600,2000],[4200,2300]]},
  "items": [
    {"id":"map_phx", "type":"mapPoint", "pos":[3900,2250], "label":"PHOENIX"},
    {"id":"p_orbs", "type":"photo", "pos":[2300,2900], "rot":-3, "src":"orbs.jpg", "tag":"SIERRA ESTRELLA · 10:00 PM", "tagSide":"top"},
    {"id":"m_usaf", "type":"memo", "pos":[4700,3600], "rot":1.5,
     "header":"USAF / LUKE AFB — CASE MEMO", "sub":"OPERATION SNOWBIRD (MAR 1997)",
     "lines":["> 10:00 PM ORBS:","  LUU-2B/B ILLUMINATION FLARES","  BARRY GOLDWATER RANGE","> 8:30 PM SILENT V-CRAFT:","  UNEXPLAINED BY FLARE DROP"]}
  ],
  "events": [
    {"t":0.00, "beat":"YEAR_CARD", "small":"13 MARCH", "from":"1993", "to":"1997"},
    {"t":4.10, "do":"pin", "item":"map_henderson", "word":"Henderson"},
    {"t":4.60, "do":"route", "from":"map_henderson", "to":"map_prescott", "dashed":true},
    {"t":33.2, "do":"cam", "move":"whip", "to":"m_usaf", "zoom":2.6},
    {"t":36.8, "do":"underline", "item":"m_usaf", "line":1, "word":"flares"},
    {"t":40.1, "do":"circle", "item":"m_usaf", "line":4, "word":"earlier"},
    {"t":41.0, "do":"stamp", "item":"m_usaf", "text":"CONTESTED"},
    {"t":52.0, "beat":"NETWORK_REVEAL"},
    {"t":56.3, "beat":"THESIS", "strike":"MILITARY FLARES.", "line":"STILL UNSOLVED"},
    {"t":58.9, "beat":"TITLE_GLITCH", "title":"THE PHOENIX LIGHTS", "sub":"MARCH 13, 1997 · ARIZONA"}
  ]
}
```

---

## 9. RENDERING (deterministic, code-only)

- Render with code in your sandbox. The preferred stack is **Python 3 + Pillow/NumPy (or skia-python / cairo) + ffmpeg**, or **HTML Canvas in headless Chromium + ffmpeg**. Use whatever is available, but **every frame must be a pure function of its frame number** (seeded randomness, no wall clock), so re-renders are identical.
- Pipeline per frame: board texture → map layer → strings → cards and tags (with shadows) → marker strokes and stamps → camera transform (zoom, pan, rotation, parallax) → depth blur → lamp pool + moving shadow band → vignette → grain + flicker + edge chromatic aberration → (motion blur on whip-pans) → write the frame.
- Pre-render the static board once at full resolution. Per frame, only composite the animated elements and the camera crop (this is what makes rendering fast enough).
- Fonts: bundle the font files. If a chosen font is missing, use the DejaVu fallbacks named in 2.3. **Never** fall back to a default sans for display text.
- Encode: `libx264 -preset slow -crf 17 -pix_fmt yuv420p -r 30`, audio AAC 192k, `+faststart`.

---

## 10. ACCURACY AND RESPONSIBILITY (non-negotiable)

- **Only verified facts.** Every name, date, time, number and quote on a card or in the VO must come from a source you cite in Stage 3. If sources conflict, say so in the script ("reportedly", "according to…").
- **Quotes** in quote cards must be **real, sourced quotes**. Never invent a quote.
- **Documents on screen are reconstructions.** Memo cards paraphrase sourced facts in telegraphic style. Don't fabricate classification markings, signatures, case numbers or letterheads that pretend to be a real leaked document. Use generic headers.
- **Real people:** use real photos only when the user uploads them or they are clearly public-domain/licensed. **Do not generate photorealistic images of identifiable real people**, and never depict a real person doing something they didn't do. Without a real photo, use a **name card** (a typed dossier card with name and role), a silhouette, or an image of the place or object instead.
- Allegations about living people must be framed as allegations, with attribution.

---

## 11. QA PASS (run on your own render before delivering; fix and re-render on any fail)

Make a contact sheet (1 frame every 2 s) and check:
- [ ] The opening frame is a `YEAR_CARD` with a rolling year; the last frames are the red title, then black.
- [ ] Every place the VO names gets a pin **on that word** (±3 frames). Every person named gets a tag or card.
- [ ] The key phrase of each document is underlined/circled **on the spoken word**.
- [ ] No moment longer than 2.5 s without a new visual event; the camera is moving in every frame.
- [ ] All memo text is readable at 1080p while in focus, and there are no typos in tags.
- [ ] `NETWORK_REVEAL` shows every earlier item **in its original position**, all strings connected.
- [ ] Colours stay inside the palette (teal / cream / black / red only). The grain, flicker, lamp pool and vignette are present.
- [ ] There are no captions of the narration, no emojis, no modern UI, and no stock-video look.
- [ ] Audio: the VO is clear, the music ducks under speech, SFX are subtle, and the master is around −14 LUFS.
- [ ] Section 10 rules are respected (sources, quotes, real-people images).

---

## 12. COMMON MISTAKES (do NOT do these)

- ❌ Slideshow cuts between full-screen images. (It's **one board** with a moving camera.)
- ❌ Items appearing at random times instead of on the spoken word.
- ❌ A clean digital look: missing grain, flicker, vignette and lamp light, or flat even lighting.
- ❌ Bright colours, gradients, neon, or a modern sans-serif for titles.
- ❌ Burned-in subtitles of the narration.
- ❌ Crowded unreadable memos (keep to 2–5 lines, big type).
- ❌ Moving items around between beats (breaks the network reveal).
- ❌ Too many stamps/circles. Emphasis loses meaning (max 2 stamps per minute, max 1 circle + 1 underline per document).
- ❌ AI images of real, identifiable people; invented quotes; unsourced claims.

---

## 13. 1-OF-1 HOUSE TOUCHES (makes the channel recognisable; always include)

1. **The lamp drifts toward the subject.** The warm light pool eases toward whatever the narrator is talking about, as if an investigator is moving a desk lamp.
2. **Evidence numbers.** Every card gets a small typed exhibit number in its corner (`EX. 01`, `EX. 02`, …) in faint mono, so the final network reveal reads like a real case file.
3. **The closing pin.** On the last word before the thesis, one final red pin pushes into the centre of the map with a soft tap, and the shadow band stops moving.

---

## Final review

Watch once muted for visual clarity and once with audio for sync. Check first and last frames, contact poses, caption placement and continuity at every cut. Record asset credits. Report what was actually rendered and checked.
