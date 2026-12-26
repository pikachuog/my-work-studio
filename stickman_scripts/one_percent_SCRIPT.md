# "1% BETTER vs 1% WORSE": Full Script
*Stickman Short #2 · Phonk-driven · Minimal voiceover*

---

## The 5 Topic Candidates

| # | Title | Message | Hook (first 2 s) | Viral angle |
|---|---|---|---|---|
| **1** | **1% BETTER vs 1% WORSE** ✅ | Small daily habits compound. The graph looks flat right up until it doesn't. | Two identical stickmen side by side: **"WHO WINS IN 365 DAYS?"** | A real, checkable stat (1.01³⁶⁵ = **37.8×** vs 0.99³⁶⁵ = **0.03×**) that people comment, debate and share. Works well as a VS race. |
| 2 | THE CRAB BUCKET | The people around you can keep you down. Climb out anyway, then throw a rope back. | A stickman's hand reaches over the rim of a pit and gets yanked back down. | Everyone has a "crab" in their life, so viewers tag friends. |
| 3 | THE SHORTCUT DOOR | There are no shortcuts. Get-rich-quick doors loop you back to the start. | Two runners. One dives through a glowing **"SHORTCUT"** door. | The loop twist (he keeps coming out at the start line) is satisfying to rewatch. |
| 4 | THE SCROLL CLOCK | 4 hours of screen time a day adds up to about 10 years of your life. | A stickman scrolling while a **life bar** above his head drains with every swipe. | The scary stat makes people stop and check their own screen time. |
| 5 | THE ICEBERG | People see the podium for 3 seconds. They never see the years under the water. | A stickman on a podium, flashes, crowd cheering, then the camera **plunges underwater**. | A visual reveal that's easy to understand without words. |

**Why #1:** it has a number on screen (people screenshot and argue about stats), the VS format we already have tooling for, a built-in twist (the "better" guy *looks* like he's losing for 60% of the video because exponential curves start flat), a big moment that lines up with a beat drop, and an ending that loops back to the start.

---

## Production Specs
- **Format:** 1080×1920, 60 FPS, **40.0 s** (2,400 frames), H.264, bt709, CRF 18.
- **Engine:** local Python/Pillow/NumPy, following the `cinematic-stickman-vs` skill (dark palette, IK, overscan shake, QA).
- **Palette:** `#050508` / `#0C0E15` background · `#F5F6FA` stickmen · **gold** `#F2C14E` = 1% Better · **grey** `#5C616C` = 1% Worse · **crimson** `#E63946` = labels and the "quit" moment.
- **Music tempo:** **120 BPM** (1 beat = 0.5 s, **1 bar = 2.0 s**), so every cut lands on a whole or half second. 40 s = 20 bars.
- **Voiceover:** **3 lines, 15 words total.**
- **Loop:** the last frame matches the first frame, and the final 808 hit becomes the opening hit.

## The Core Visual Idea
Each stickman **stands on his own graph line**. The y-axis is fixed at **0 → 40** the whole video, so it stays honest:
- **Left (gold):** y = 1.01^day. It stays almost flat for 200 days, then curves upward and goes nearly vertical.
- **Right (grey):** y = 0.99^day. It slowly sinks toward the floor.

Because the axis never rescales, the gold guy really does look like he isn't getting anywhere for most of the video. That flat stretch is the message.

**Real numbers for the HUD (2 decimals):**

| Day | 1% Better | 1% Worse |
|---|---|---|
| 1 | 1.01 | 0.99 |
| 30 | 1.35 | 0.74 |
| 100 | 2.70 | 0.37 |
| 181 | 6.05 | 0.16 |
| 250 | 12.03 | 0.08 |
| 365 | **37.78** | **0.03** |

---

## Voiceover (the entire script)
**Voice:** deep male, low and calm, a little gritty, recorded close to the mic and dry, with a light "phone speaker" band-pass on line 2 only. No hype-man energy; the music carries the energy.

| # | Time | Line | Delivery |
|---|---|---|---|
| VO1 | 0.6–2.0 s | **"Same guy. Two choices."** | Flat and confident, landing between the 808 hits. |
| VO2 | 20.3–21.8 s | **"This is where most people quit."** | Almost a whisper, in the music dropout. Leave space after "quit." |
| VO3 | 36.2–38.0 s | **"Day one… or one day?"** | Slow, with a half-beat pause on the ellipsis. "One day?" lands on the final hit. |

---

## Soundtrack: Original Phonk Track
**Style:** drift phonk / Brazilian-phonk hybrid. Distorted cowbell melody, heavy saturated 808, hard clap, Memphis-style vocal chop ("HEY" / "uh"), a sidechain pump. It should sound loud and aggressive, and the melody should be the part that sticks in your head.

**Key:** F minor · **BPM:** 120 · **Length:** 40 s, 20 bars.

### Bar-by-bar music map
| Bars | Time | Section | What the music does |
|---|---|---|---|
| 1 | 0–2 | **COLD HIT** | A huge distorted 808 + clap on beat 1, "HEY" chop, then everything goes quiet under VO1 except a soft cowbell pickup. |
| 2–5 | 2–10 | **GROOVE A** | Full beat comes in, but **low-pass filtered (~2 kHz)** and slightly held back. Cowbell melody (4-bar phrase), kick on 1 & 3, clap on 2 & 4, rolling hi-hats. |
| 6–8 | 10–16 | **GROOVE B** | Filter opens to about 6 kHz. 808 slides get more aggressive. Muffled crowd laugh is placed on the beat. |
| 9–10 | 16–20 | **SINK** | Filter sweeps **down**, the tape slows a little (pitch drops about 1 semitone), and the hats thin out. Sounds tired. |
| 11 | 20–22 | **DROPOUT** | **Total silence** apart from a heartbeat (55 Hz, "lub-dub") and VO2. |
| 12 | 22–24 | **RISER** | Snare roll speeds up from 8ths to 32nds, a white-noise riser, a reversed cowbell, and a pitch riser into the drop. The last beat is **silent** (a 0.5 s gap before the drop). |
| 13–16 | 24–32 | **THE DROP** 🔊 | **Loudest part of the video.** Unfiltered, full 808, doubled cowbell melody an octave up, vocal chops on every bar, heavy sidechain. A crash on every bar downbeat. |
| 17–18 | 32–36 | **HALF-TIME** | The beat switches to half-time and gets heavier and slower. The melody keeps playing; the 808 holds long notes. |
| 19–20 | 36–40 | **OUTRO / LOOP** | Drums drop out under VO3, the cowbell plays its phrase alone, and the **final 808 + clap on 39.5 s** (the same sample as bar 1) makes the loop seamless. |

### How to generate it
**Option A: ElevenLabs Music (preferred).** Prompt:
> *Aggressive drift phonk instrumental, 120 BPM, F minor, 40 seconds. Distorted cowbell lead melody that is instantly catchy, heavy saturated 808 bass with slides, hard Memphis clap, fast trap hi-hats, chopped Memphis vocal shouts ("hey"). Structure: hard single hit intro, filtered groove for 16 seconds, energy fades, 2 seconds of complete silence at 20 seconds, snare roll riser, MASSIVE full drop at 24 seconds for 8 seconds, half-time heavy section, ends on one hard 808 hit. No vocals or lyrics apart from short chops. Loud, punchy, gym/edit style.*

**Option B: offline.** Use ACE-Step with the same prompt, or synthesize procedurally in `build_sound_design.py` (cowbell = two detuned square waves at about 540/800 Hz with a fast decay, then distortion; 808 = a sine with a pitch envelope, then tanh saturation).

> ⚠️ Don't use a copyrighted phonk track in the master. Export **separate stems** (music / SFX / VO) so you can also post a version with the music muted and add a trending sound in the TikTok/Shorts app.

**Mix:** -14 LUFS integrated, two-pass linear loudnorm, TP ≤ -1.5 dBTP. To make it *feel* loud, use saturation and sidechain rather than more limiting. The drop (24–32 s) must be the **highest RMS** moment, and bar 11 must be close to silent so the drop feels huge in contrast.

---

## Shot-by-Shot Script

### ACT 1: SAME START (0–10 s)

**S1 · 0.0–2.0 · HOOK**
- **Visual:** Split screen. Two identical white stickmen stand at the zero point of their own graph. On the **808 hit at 0.0** both lanes slam in with a 4% scale punch and an overscan shake.
- **Text (top):** **WHO WINS IN 365 DAYS?** ("365" in gold)
- **Lane labels:** left **1% BETTER** (gold), right **1% WORSE** (grey with a crimson underline)
- **HUD:** DAY 1 · 1.00 | 1.00
- **VO1:** *"Same guy. Two choices."*
- **SFX:** 808 boom, whoosh on the lane slam.

**S2 · 2.0–10.0 · DAYS 1→30 (habit montage, one action per beat)**
Groove A comes in. Each half-second beat swaps both lanes to a new tiny action (hard cut on the beat):

| Beat | Left (gold) | Right (grey) |
|---|---|---|
| 1 | Alarm rings, he gets up | Hits snooze, rolls over |
| 2 | 1 push-up | Opens a bag of chips |
| 3 | Reads 1 page | Scrolls the phone (blue glow on his face) |
| 4 | Drinks water | Drinks soda |
| 5 | Jogs 3 steps | Sinks into the couch |
| 6 | Writes in a notebook | Plays a game controller |
| 7 | Stretches | Yawns |
| 8 | Goes to bed early | Phone at 3 AM (moon icon) |
*(The pattern repeats with slight variations through 10 s.)*

- **HUD:** the day counter ticks 1 → 30 in step with the beats; the values climb **1.00 → 1.35** and **1.00 → 0.74**.
- **Graph:** both lines barely move; the gap is about 15 px. **This is intentional.**
- **On-screen text at 8.0 s (small, center):** *"no visible difference."*
- **SFX on beats:** alarm clink, can crack, page flip, phone buzz, couch "poof". Keep them short so they don't step on the music.

### ACT 2: NOBODY NOTICES (10–20 s)

**S3 · 10.0–16.0 · DAYS 30→100: THE LAUGH**
- **Visual:** The camera pulls back to show more of each graph. On the right, **3 more grey stickmen** walk in, party with the right guy, and **point and laugh** at the left guy (body bounces on the beat). The left guy does push-ups alone in **rain** (rain only in his lane).
- **HUD:** 2.70 vs 0.37. The right guy's line has dipped, but he's smiling and doesn't notice.
- **Text pops (on bar downbeats):** "DAY 60" → "DAY 100"
- **SFX:** a muffled crowd laugh (filtered noise bursts) on beats 2 & 4, rain in the left channel.

**S4 · 16.0–20.0 · DAYS 100→180: THE PLATEAU**
- **Visual:** The left guy looks in a mirror, and his reflection looks exactly the same. He checks his graph: **still flat.** His posture slumps (head down, shoulders forward), and his push-ups get slower in time with the music slowing down.
- **HUD:** 6.05, but on a 0–40 axis the line is still at the bottom.
- **Camera:** a slow push-in on the left lane while the right lane dims to 60%.

### ACT 3: THE QUIT POINT (20–24 s)

**S5 · 20.0–22.0 · SILENCE**
- **Visual:** Full screen on the left guy only (lane-to-fullscreen expansion). A crimson **QUIT** button glows in front of him. His hand moves toward it… and stops 10 px above it.
- **Text (small, top):** DAY 181
- **VO2 (whisper):** *"This is where most people quit."*
- **Audio:** music cut to complete silence, then one heartbeat.

**S6 · 22.0–24.0 · THE DECISION**
- **Visual:** He pulls his hand back, stands up and turns away from the button, which **shatters into crimson shards** at 22.5 s. He gets into a sprinter's crouch at the bottom of his curve. The day counter starts **spinning fast** (181 → 250).
- **Audio:** snare roll, riser. **At 23.5–24.0: half a second of silence.**
- **Camera:** an aggressive push-in on his crouch.

### ACT 4: THE COMPOUND (24–36 s)

**S7 · 24.0–32.0 · THE DROP** 🔊
- **24.0 (drop hit):** a gold flash fills the screen and a **big overscan shake**. The gold curve **bends upward** in front of him, and he **sprints up it**. The camera pulls back and tracks him as the curve goes steeper, then almost vertical.
- **26.0:** the curve becomes a **wall**; he climbs it hand over hand, one grab per beat (IK-locked holds). A gold aura flows up his body.
- **28.0:** back to split screen for contrast. **Right lane:** his line hits the floor, the party friends **walk away**, and he shrinks smaller and greyer with his phone light still on his face.
- **30.0:** full screen on the left guy breaking through the top of the frame.
- **HUD:** the counters spin on every beat: 12.03 → 20 → 30 → **37.78** | 0.08 → **0.03**.
- **Slam text (on bar downbeats, `ease_out_back`):** 24 s **"1.01³⁶⁵"** · 26 s **"="** · 28 s **"37.8×"** (huge, gold) · 30 s **"0.99³⁶⁵ = 0.03"** (grey, smaller).
- **SFX:** whoosh on every grab, a gold shimmer layer, an impact boom on each slam text, all sitting under the music.

**S8 · 32.0–36.0 · DAY 365: THE HAND**
- **Visual (half-time beat):** the gold guy stands at the **top of his curve**, golden and calm. He looks down. Far below, the **tiny grey guy** is sitting alone on the floor line. The gold guy **slides back down the curve** (a long smooth arc, `ease_in_out_sine`), lands next to him and holds out his hand. There's **one thing in it: a small glowing card that reads "DAY 1."**
- The grey guy looks at it… and takes it. His counter **resets to DAY 1 · 1.00** and his label flips from grey **1% WORSE** to gold **1% BETTER**.
- **Text:** DAY 365
- **SFX:** a soft chime when the card is handed over, a counter "reset" tick.

### ENDING (36–40 s)

**S9 · 36.0–40.0 · END CARD + LOOP**
- **Visual:** both stickmen stand side by side at the zero point of the graph, **gold this time**. The screen dims to black around them.
- **End card (centered, bold):**
  **DAY ONE**
  *or*
  **ONE DAY?**
  ("DAY ONE" in gold, "ONE DAY?" in grey)
- **VO3:** *"Day one… or one day?"*
- **39.5 s:** the final 808 + clap hits. Cut on the hit to frame 1 (the two white stickmen and "WHO WINS IN 365 DAYS?"), so the video **loops seamlessly**.

---

## Speech Bubbles (max 4 words, used sparingly)
- 13.0 s, a right-side friend: **"BRO, WHY BOTHER?"** (BOTHER in crimson)
- 33.8 s, the gold guy: **"START TODAY."**

## Key Sync Points (for the render + audio engineers)
| Time | Event |
|---|---|
| 0.0 | 808 + lane slam |
| 2.0–10.0 | Habit cut on every beat (0.5 s) |
| 20.0 | Music cut to complete silence |
| 22.5 | QUIT button shatters |
| 23.5 | Half-second silent gap |
| **24.0** | **DROP + gold flash + curve bends (the peak)** |
| 24 / 26 / 28 / 30 | Slam texts on bar downbeats |
| 34.5 | DAY 1 card handover chime |
| 39.5 | Final 808, which is the loop point |

## Upload Package
- **Title:** *1% Better vs 1% Worse (365 Days Later)*
- **Caption:** *The graph looks flat… until it doesn't. 📈 Which one are you?*
- **Pinned comment (drives comments):** *"1.01^365 = 37.8. Check the math 👇 What's your 1% today?"*
- **Hashtags:** #motivation #selfimprovement #stickman #discipline #1percentbetter #phonk
