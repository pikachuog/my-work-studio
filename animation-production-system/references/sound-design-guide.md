# Audio, Voiceover & Sound Design Guide

Reverse-engineered from listening end-to-end to all six `Spare Earths` audio tracks plus quantitative `ebur128`, `silencedetect`, RMS-transient, and Welch PSD spectral audits.

---

## 1. Voiceover Direction Profile

*(Observed characteristics — no specific commercial TTS vendor is assumed or required.)*

| Trait | Measured / Observed Profile |
| --- | --- |
| **Presentation** | Young-to-mid adult **male** North American voice (friendly, sharp, slightly wry) |
| **Timbre & Texture** | Clean, dry, close-mic presence; crisp consonants; zero muddy boominess; zero cavernous room reverb |
| **Energy & Delivery** | Upbeat, confident, conversational storyteller — amused micro-emphasis on comic words (`"SNAP!"`, `"BANG!"`, `"NOPE"`, `"your goat"`, `"forever"`) |
| **Speaking Speed** | **189.6–235.1 WPM** (mean **213.3 WPM**). Top-performing Shorts ran **221–235 WPM**! *(For emotional/mysterious stories, allow 170–195 WPM with purposeful twist pauses.)* |
| **Pitch Variation** | Moderate-lively conversational arcs: slight lift on `"But…"`, grounded snap on `"So…"`, crisp drop on deadpan punchlines |
| **Pacing / Silence** | **Zero mid-video silences >0.35s** (5/6 videos had zero detected silences!). Only **1–2 crisp 0.25–0.6s dramatic holds** before major reveals/twists |
| **Processing Chain** | High-pass @ `80–100 Hz`, subtle presence boost @ `3–4 kHz`, tight gentle compression (`3:1–4:1`, keeping **LRA 2.2–4.4 LU**), soft de-esser, brickwall limiter |

**Narration Format:** Continuous single-narrator voiceover driving every visual action (zero lip-sync character dialogue needed!).

---

## 2. Music Direction Profile

- **Genre / Feel:** Light, bouncy, quirky **plucked/marimba/pizzicato/percussive tech-craft groove** (playful curiosity, forward momentum, never sleepy or melodramatic).
- **Estimated Energy:** Medium-light, rhythmic, bright major/mixolydian feel (shifts slightly tense/minimal during twist setups like the neighbor opening his garage in `5q2OTg2VQ_8`, or briefly halts completely before a punchline!).
- **Frequency Clearance:** Thin arrangement carved gently around **`2–5 kHz`** so speech always dominates effortlessly (`speech_2k_5k` measured `7.4–9.4%` energy across all 6 tracks).
- **Ducking:** Sidechain or volume-ride music **`−8 to −12 dB`** below VO during speech (`120–150 ms` attack, `350–450 ms` release so it lifts playfully inside micro-pauses).
- **Outro:** Crisp rhythmic cadence / final playful chime or smooth `1.0–2.5s` taper right beneath/after the final line.

---

## 3. Sound Effects & Tactile Foley System

**Measured Audio Transient Density:** **`2.16 – 2.57` sharp transient bursts/sec** (mean `2.40/s`, peaking at `2.56–2.57/s` in `zs3km4CbM-A` and `iVI0OVmQGSQ`). **Every visible mechanical action, snap-in, pop-up label, or impact gets a crisp, restrained, believable sound!**

### Reusable SFX Category Vocabulary

| Category | Examples from References | Layer Timing | Stereo Width |
| --- | --- | --- | --- |
| **1. Ambient Bed (Low)** | Gentle creek flow, light breeze, quiet workshop hum (`−28` to `−34 dB` under VO) | Continuous per environment | Light–Wide stereo |
| **2. Mechanical / Craft Foley** | Cardboard fold/creak, paper slide zip, rubber-band twang, wooden clack, gear whir, ratchet crank clicks, hydraulic hiss, metallic bolt snap | Exact contact/lock frame (`±1 frame`) | Mono center / light pan |
| **3. Impact & Failure Hits** | Pipe-slam `BANG!`, bike crash clatter, ramp buckle groan, heavy counterweight thud, comic lock `SNAP!` | Exact impact frame | Center punchy |
| **4. UI / Label / Telemetry Pops** | Soft glass/marimba pop for yellow callout labels, radar ultrasonic ping/echo blip, scanner bleep, `NOPE` / error low bonk, `1-2-3` counter ticks | On label overshoot frame (`f+1`) | Light stereo |
| **5. Transitions** | Soft filtered air whoosh (only on major camera dives or scene changes — NOT every cut!), garage-door rumble | Leading `3–5 frames` into cut | Light stereo |
| **6. Micro-Silence / Dropout** | Sudden wind/music drop before final punchline (`5q2OTg2VQ_8` `t=86s`) | `0.3–0.6s` hold | Full drop |

---

## 4. Mixing Hierarchy & Loudness Targets

1. **Voiceover** (primary, centered mono, crystal clear)
2. **Story-Critical Foley / Hits** (exact frame-sync, punchy, brief)
3. **Music Bed** (ducked under VO, carved at `2–5 kHz`)
4. **Ambient Environment Bed** (subtle glue beneath dry VO)
5. **Secondary Micro-UI Pops** (subtle texture, never loud arcade beeps!)

### Loudness Standards
- **Reference Measured Avg:** `-17.7 LUFS` (`-17.1` to `-18.0`), **LRA `2.2–4.4 LU`**, True Peak `-0.8` to `-1.5 dBTP`.
- **Studio Delivery Target (`studio_pipeline` master):** **`-14.0 LUFS` integrated (±1.0 LU)**, **True Peak `≤ -1.0 dBTP`**, **LRA `2.5–5.0 LU`**, `48 kHz / 24-bit` WAV masters (`48 kHz / 192–320 kbps` AAC in final MP4). *(Matches `master_config.json` and avoids YouTube Shorts normalization clipping.)*
