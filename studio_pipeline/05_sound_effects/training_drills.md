# `sfx_agent` Training Drills — Reference Solutions

Completed reference cue sheets, structured asset prompts, original music direction, and mixing/taper notes for the three validation scenarios.

> **Anti-Reuse Verification:** Each scenario uses completely original music instrumentation, a unique ambient acoustic space, and distinct reaction/transition textures—zero reused music or identical reaction sounds across Tests A, B, and C.

---

## Test A — Science / Technical Explainer: Deep-Sea Submersible Past Crush Depth

- **Scenario:** A deep-sea submersible descends rapidly past crush depth; HUD telemetry numbers tick downward before the hull experiences sudden structural failure.
- **Target Duration:** `15.0s` (5 shots, 2–4s pacing)
- **Sound Identity:** Oppressive physical realism, claustrophobic low-end restraint, crisp scientific telemetry, abrupt physical failure followed by vast underwater hush. Zero cartoon explosions.
- **Music Direction (`MUS-SUB-001`):** Low bowed contrabass and dark sub-harmonic brass swell (`68 BPM`, sparse pulse). No percussion, no melodic lead. **Outro:** After the failure impulse, music cuts its mid/high harmonics into a deep muffled tail that tapers smoothly over `3.2s` into low ocean stillness.

### Cue Sheet (Human Review Table)

| Timestamp | Shot ID | Visual Action | Beat / Emotion | Ambient Bed | SFX Cue | Music & Ducking | Mix / Taper Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `00:00.000–00:03.000` | `SH-A-01` | Exterior wide: submersible plunging into pitch-black abyss | Clinical dread / isolation | `AMB-SUB-EXT-001` (`-28 dB`, muffled deep-water current & hydrostatic hum) | None — let scale and bed carry the drop | `MUS-SUB-001` enters @ `-22 dB`, ducks `-6 dB` under VO | `600ms` fade-in on bed; `1200ms` swell on music; HPF bed @ 35 Hz, LPF @ 2.5 kHz |
| `00:03.000–00:06.000` | `SH-A-02` | Interior cockpit: HUD depth readout drops rapidly past rated limit | Rising urgency / focus | Crossfade to `AMB-SUB-INT-001` (`-27 dB`, tight pressurized cabin hum + soft fan) | `HUD-SUB-TICK-001` (`-16 dB`, 6 restrained glass telemetry ticks, spaced unevenly as rate climbs) | `MUS-SUB-001` holds `-22 dB` ducked; subtle tension harmonic rise | `400ms` crossfade exterior→interior; keep ticks crisp below `4.2 kHz` so VO stays clear |
| `00:06.000–00:09.000` | `SH-A-03` | Macro shot: rivets & titanium viewport bowing inward under load | Claustrophobic physical strain | `AMB-SUB-INT-001` (`-25 dB`, tightened low-mid pressure feel) | `FOLEY-SUB-GROAN-001` @ `00:06.400` (`-11 dB`, authentic low titanium torsion creak) | `MUS-SUB-001` ducks `-7 dB` during VO, creeps `+2 dB` during `0.6s` breath pause | Center-focused groan (`mono_center`); avoid muddy `80–160 Hz` buildup under VO |
| `00:09.000–00:11.500` | `SH-A-04` | Crush-depth alarm flashes red; rapid HUD warning lock | Peak anticipation | `AMB-SUB-INT-001` dips slightly (`-30 dB`) to leave air for tension | `HUD-SUB-WARN-001` @ `00:09.100` (`-14 dB`, two muted low-tone sonar warning pulses) + `FOLEY-SUB-PING-001` @ `00:10.700` (`-10 dB`, single metallic micro-snap) | `MUS-SUB-001` **drops out** on `00:10.600` (`150ms` duck) — deliberate vacuum before impact | **Silence-before-impact rule:** cut music cleanly on snap so the failure feels physical |
| `00:11.500–00:15.000` | `SH-A-05` | Sudden inward structural implosion; debris fades into dark silt | Shock / solemn stillness | Return `AMB-SUB-EXT-001` (`-26 dB`, deeper dark rumble tail) | `SFX-SUB-FAIL-001` @ `00:11.500` (`-6 dB`, tight underwater pressure thump + short muted metallic crunch, NO fiery boom) | `MUS-SUB-001` returns as low muted tail (`-24 dB`) tapering smoothly to `-inf` | `3200ms` exponential outro taper starting `00:11.800`; peak-limit transient cleanly at `-1.0 dBTP` |

### Structured Asset Prompt Specifications (Test A)

```json
[
  {
    "asset_id": "AMB-SUB-EXT-001",
    "shot_id": "SH-A-01",
    "category": "ambient_bed",
    "duration_ms": 15000,
    "timestamp_start": "00:00.000",
    "intensity": "subtle",
    "attack_decay": "slow pressure swell (600ms attack, steady abyssal bed, 2000ms tail)",
    "stereo_placement": "light_stereo",
    "loopable": true,
    "generation_prompt": "Deep underwater hydrostatic rumble with muffled ocean current flow far below surface, dark warm low-end texture rolled off above 2.5 kHz, claustrophobic stillness, no bubbles near mic, no whale calls, no voices, no clipping, seamlessly loopable"
  },
  {
    "asset_id": "AMB-SUB-INT-001",
    "shot_id": "SH-A-02",
    "category": "ambient_bed",
    "duration_ms": 9000,
    "timestamp_start": "00:03.000",
    "intensity": "subtle",
    "attack_decay": "smooth crossfade entry (400ms attack, steady cabin air, 300ms exit)",
    "stereo_placement": "mono_center",
    "loopable": true,
    "generation_prompt": "Small cramped steel submersible cabin room tone, subtle low ventilation airflow, soft distant electric transformer hum, dry enclosed acoustics, no harsh whine, no radio chatter, no clicks, seamlessly loopable"
  },
  {
    "asset_id": "HUD-SUB-TICK-001",
    "shot_id": "SH-A-02",
    "category": "hud_ui",
    "duration_ms": 95,
    "timestamp_start": "00:03.200",
    "intensity": "subtle",
    "attack_decay": "crisp muted transient (3ms attack, 80ms clean decay)",
    "stereo_placement": "mono_center",
    "loopable": false,
    "generation_prompt": "Single restrained scientific instrument telemetry tick for descending depth counter, matte soft glass-click timbre, controlled mid-range around 1.2 kHz, zero arcade beep tone, zero piercing ring, clean dry tail"
  },
  {
    "asset_id": "FOLEY-SUB-GROAN-001",
    "shot_id": "SH-A-03",
    "category": "foley",
    "duration_ms": 2400,
    "timestamp_start": "00:06.400",
    "intensity": "medium",
    "attack_decay": "slow tense creak (350ms swell, resonant friction hold, 700ms release)",
    "stereo_placement": "mono_center",
    "loopable": false,
    "generation_prompt": "Authentic thick titanium pressure hull slowly groaning under extreme deep-sea compression, resonant low-mid metal torsion creak, heavy physical strain, recorded from inside enclosed vessel, no screeching highs, no synthetic metallic phasing"
  },
  {
    "asset_id": "HUD-SUB-WARN-001",
    "shot_id": "SH-A-04",
    "category": "hud_ui",
    "duration_ms": 520,
    "timestamp_start": "00:09.100",
    "intensity": "medium",
    "attack_decay": "soft rounded pulse (25ms attack, 420ms warm decay)",
    "stereo_placement": "mono_center",
    "loopable": false,
    "generation_prompt": "Restrained low-pitched underwater vessel depth caution tone, warm filtered sine-triangle pulse around 680 Hz, calm serious technical warning, not shrill siren, no harsh digital aliasing"
  },
  {
    "asset_id": "FOLEY-SUB-PING-001",
    "shot_id": "SH-A-04",
    "category": "foley",
    "duration_ms": 340,
    "timestamp_start": "00:10.700",
    "intensity": "medium",
    "attack_decay": "sharp dry transient (2ms attack, 280ms short metallic ring)",
    "stereo_placement": "mono_center",
    "loopable": false,
    "generation_prompt": "Single tight metal bolt stress snap inside pressurized steel hull, realistic brief mechanical pop under tension, clean dark interior decay, no cartoon twang, no clipping"
  },
  {
    "asset_id": "SFX-SUB-FAIL-001",
    "shot_id": "SH-A-05",
    "category": "sfx_hit",
    "duration_ms": 2600,
    "timestamp_start": "00:11.500",
    "intensity": "high",
    "attack_decay": "compressed inward thump (12ms attack, dense underwater crush, 2100ms muffled tail)",
    "stereo_placement": "mono_center",
    "loopable": false,
    "generation_prompt": "Realistic submerged structural pressure implosion heard underwater, tight sudden bass inward vacuum thump combined with brief muffled crushing metal fold, rapid low-pass collapse into dark underwater rumble tail, zero fiery explosion, zero debris crackle in high frequencies"
  },
  {
    "asset_id": "MUS-SUB-001",
    "shot_id": "SH-A-01",
    "category": "music",
    "duration_ms": 15000,
    "timestamp_start": "00:00.000",
    "intensity": "subtle",
    "attack_decay": "slow bowed entry (1200ms swell), abrupt cut before impact, 3200ms low tapered outro",
    "stereo_placement": "wide_stereo",
    "loopable": false,
    "generation_prompt": "Minimalist cinematic science score, sustained low bowed contrabass and dark muted low brass drone at 68 BPM, claustrophobic deep-sea tension, leaves 2 to 5 kHz open for narration, no percussion, no vocals, smooth decaying dark tail"
  }
]
```

---

## Test B — Speculative / Modern Tech: Futuristic Smartphone Alert in a Quiet Room

- **Scenario:** A person tests a futuristic smartphone feature in a quiet room, gets an unexpected alert, and pauses in stunned realization.
- **Target Duration:** `14.0s` (5 shots, 2–4s pacing)
- **Sound Identity:** Intimate, hyper-clean modern tactility inside a quiet apartment. Every electronic sound feels engineered like luxury hardware—no sci-fi laser chirps, no loud dramatic boom on the realization.
- **Music Direction (`MUS-TECH-001`):** Minimalist sparse felt-piano harmonics with delicate muted modular arpeggio pulse (`92 BPM`, clean crystalline warmth). **Different from Test A:** airy mid-high harmonic palette rather than dark bowed bass. **Outro:** Soft sustained felt-piano single note fades naturally into quiet room tone over `2.8s`.

### Cue Sheet (Human Review Table)

| Timestamp | Shot ID | Visual Action | Beat / Emotion | Ambient Bed | SFX Cue | Music & Ducking | Mix / Taper Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `00:00.000–00:02.500` | `SH-B-01` | Static medium shot: person sits at minimalist desk in quiet sunlit room | Calm curiosity / ordinary | `AMB-ROOM-APT-001` (`-31 dB`, soft apartment room tone + faint distant window air) | `FOLEY-TECH-HANDLE-001` @ `00:00.800` (`-21 dB`, gentle finger tap/slide on matte glass) | `MUS-TECH-001` enters softly @ `-23 dB`, ducks `-6 dB` under VO | `500ms` fade-in on room tone; keep handling foley delicate and natural |
| `00:02.500–00:05.500` | `SH-B-02` | Over-the-shoulder close-up: translucent futuristic UI ripples open | Subtle wonder / tactile precision | `AMB-ROOM-APT-001` (`-31 dB`, steady) | `HUD-TECH-OPEN-001` @ `00:02.900` (`-18 dB`, soft resonant haptic chime bloom) | `MUS-TECH-001` holds `-22 dB` ducked; `-3 dB` EQ dip @ `3.2 kHz` | Avoid bright shimmer above `7 kHz` that could sound cheap or harsh |
| `00:05.500–00:08.000` | `SH-B-03` | Screen dims unexpectedly; a private, unexpected alert card slides in | Discomfort / sudden surprise | `AMB-ROOM-APT-001` (`-29 dB`, suddenly feels closer as music thins) | `HUD-TECH-ALERT-001` @ `00:05.700` (`-13 dB`, unique double soft-ceramic harmonic ping + subtle haptic buzz) | `MUS-TECH-001` drops out smoothly (`250ms` fade to `-inf`) right on alert | **No shock boom** — clean intimate hardware alert feels far eerier in silence |
| `00:08.000–00:11.000` | `SH-B-04` | Close-up on face: eyes freeze, slight inhale, total stillness | Stunned realization / unease | `AMB-ROOM-APT-001` (`-28 dB`, carries natural stillness) | `FOLEY-TECH-BREATH-001` @ `00:08.600` (`-22 dB`, quiet controlled cloth shift + micro-settle) | **Deliberate silence** (music off for `3.0s`) | Intentional quiet builds psychological weight; zero artificial riser |
| `00:11.000–00:14.000` | `SH-B-05` | Slow push-out showing person frozen beside glowing phone | Lingering question / resolve | `AMB-ROOM-APT-001` (`-30 dB`, tapers cleanly last `1.2s`) | None | `MUS-TECH-001` returns with single suspended felt-piano chord (`-21 dB`), tapering over `2.8s` | `2800ms` exponential outro taper from `00:11.200` to `00:14.000`; leave natural tail |

### Structured Asset Prompt Specifications (Test B)

```json
[
  {
    "asset_id": "AMB-ROOM-APT-001",
    "shot_id": "SH-B-01",
    "category": "ambient_bed",
    "duration_ms": 14000,
    "timestamp_start": "00:00.000",
    "intensity": "subtle",
    "attack_decay": "gentle fade-in (500ms), flat natural quietness, 1200ms fade-out",
    "stereo_placement": "light_stereo",
    "loopable": true,
    "generation_prompt": "Very quiet modern apartment room tone in daytime, subtle soft wood-and-glass interior stillness, barely perceptible distant outside air through closed double-pane window, warm clean floor noise, no traffic spikes, no clock ticking, no voices, seamlessly loopable"
  },
  {
    "asset_id": "FOLEY-TECH-HANDLE-001",
    "shot_id": "SH-B-01",
    "category": "foley",
    "duration_ms": 480,
    "timestamp_start": "00:00.800",
    "intensity": "subtle",
    "attack_decay": "soft tactile tap (4ms attack, brief smooth brush decay)",
    "stereo_placement": "mono_center",
    "loopable": false,
    "generation_prompt": "Close-mic natural fingertip tapping and sliding lightly across smooth matte smartphone glass resting in palm, intimate quiet-room perspective, soft skin texture, no sharp nail click, no clipping"
  },
  {
    "asset_id": "HUD-TECH-OPEN-001",
    "shot_id": "SH-B-02",
    "category": "hud_ui",
    "duration_ms": 420,
    "timestamp_start": "00:02.900",
    "intensity": "subtle",
    "attack_decay": "rounded glassy bloom (20ms attack, silky 360ms tail)",
    "stereo_placement": "light_stereo",
    "loopable": false,
    "generation_prompt": "Refined luxury futuristic mobile UI interface reveal sound, warm wooden-glass marimba harmonic tone blended with tiny smooth haptic air puff, understated modern design, not sci-fi laser, no harsh treble, zero aliasing"
  },
  {
    "asset_id": "HUD-TECH-ALERT-001",
    "shot_id": "SH-B-03",
    "category": "hud_ui",
    "duration_ms": 680,
    "timestamp_start": "00:05.700",
    "intensity": "medium",
    "attack_decay": "crisp double ceramic ping (5ms attack, tight damped resonance, 450ms tail)",
    "stereo_placement": "mono_center",
    "loopable": false,
    "generation_prompt": "Unexpected restrained smartphone alert tone, two closely spaced slightly dissonant soft ceramic glass chimes paired with ultra-subtle low device haptic vibration, intriguing and quietly unsettling, no shrill alarm, no generic notification jingle"
  },
  {
    "asset_id": "FOLEY-TECH-BREATH-001",
    "shot_id": "SH-B-04",
    "category": "foley",
    "duration_ms": 850,
    "timestamp_start": "00:08.600",
    "intensity": "subtle",
    "attack_decay": "soft organic brush (180ms swell, gentle 500ms settle)",
    "stereo_placement": "mono_center",
    "loopable": false,
    "generation_prompt": "Very subtle cotton sleeve fabric rustle as a person pauses and lowers their hand slowly in a quiet room, close natural foley, no loud sigh, no background hiss"
  },
  {
    "asset_id": "MUS-TECH-001",
    "shot_id": "SH-B-01",
    "category": "music",
    "duration_ms": 14000,
    "timestamp_start": "00:00.000",
    "intensity": "subtle",
    "attack_decay": "delicate sparse entry (800ms), clean dropout on alert, 2800ms sustained felt-piano outro",
    "stereo_placement": "wide_stereo",
    "loopable": false,
    "generation_prompt": "Minimalist modern tech documentary cue, intimate close-mic felt piano single-note motifs over delicate muted warm modular pulse at 92 BPM, thoughtful and slightly enigmatic, clean mid-range space for dialogue, no drums, no vocals, smooth natural piano decay on ending chord"
  }
]
```

---

## Test C — Campus / Social Drama: Busy University Corridor After a Fallout

- **Scenario:** Two students pass each other in a busy university corridor after a fallout; tension builds before one stops and says a single line.
- **Target Duration:** `16.0s` (5 shots, 2–4s pacing)
- **Sound Identity:** Grounded, human social realism. Emotional tension comes from the *contrast* between ordinary hallway bustle and the characters' private stillness—no cinematic sub-drops, no soapy violin stabs.
- **Music Direction (`MUS-CAMPUS-001`):** Warm, understated acoustic indie-drama texture: softly fingerpicked muted nylon guitar harmonic + distant airy Rhodes pad (`78 BPM`). **Different from Tests A & B:** organic acoustic strings/keys, no bowed bass drone, no modular pulse. **Outro:** Music holds gently under the spoken line, then resolves and tapers smoothly over `3.0s` alongside natural corridor tail.

### Cue Sheet (Human Review Table)

| Timestamp | Shot ID | Visual Action | Beat / Emotion | Ambient Bed | SFX Cue | Music & Ducking | Mix / Taper Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `00:00.000–00:03.500` | `SH-C-01` | Wide hallway: busy students moving past lockers & glass doors | Ordinary bustle / grounded reality | `AMB-CAMPUS-HALL-001` (`-24 dB`, natural tiled corridor walla, blurred distant voices, faint lockers) | `FOLEY-CAMPUS-STEPS-001` @ `00:00.400` (`-20 dB`, sneaker footsteps blending naturally with hall) | `MUS-CAMPUS-001` enters softly @ `-23 dB`, light presence | `700ms` fade-in on hallway bed; HPF crowd bed @ 120 Hz, dip `-3 dB` @ `2.5–4 kHz` for future dialogue clarity |
| `00:03.500–00:07.000` | `SH-C-02` | Tracking shot: Student A spots Student B walking toward them | Awkward recognition / tightening | `AMB-CAMPUS-HALL-001` gently filters down (`-27 dB`, subtle LPF glide `5.5 kHz → 3.0 kHz` for subjective focus) | None — subtle perspective shift does the storytelling | `MUS-CAMPUS-001` dips slightly (`-25 dB`), holds single hesitant note | Smooth `1.8s` LPF automation mimics tunnel-vision awareness without fake ringing |
| `00:07.000–00:10.000` | `SH-C-03` | Tight medium pass-by: shoulders almost brush, neither looks up | Cold friction / unspoken history | `AMB-CAMPUS-HALL-001` (`-28 dB`, soft muffled backdrop) | `FOLEY-CAMPUS-PASS-001` @ `00:08.100` (`-19 dB`, subtle backpack strap & denim jacket brush) | `MUS-CAMPUS-001` ducks quietly to `-29 dB` — almost breath-only | Zero whoosh on pass-by! Real cloth brush + quiet tension feels honest |
| `00:10.000–00:13.000` | `SH-C-04` | Student A halts abruptly, turns halfway; Student B pauses two steps ahead | Beat of vulnerability / tension | `AMB-CAMPUS-HALL-001` (`-29 dB`, room remains real so silence isn't dead) | `FOLEY-CAMPUS-STOP-001` @ `00:10.200` (`-18 dB`, single crisp sneaker heel halt on terrazzo floor) | `MUS-CAMPUS-001` **ducks cleanly** `-8 dB` right before single spoken line (`00:11.600`) | Allow `0.6s` breathing space before dialogue; zero reaction hit |
| `00:13.000–00:16.000` | `SH-C-05` | Hold on Student B's quiet reaction after the single line lands | Lingering ache / unresolved pause | `AMB-CAMPUS-HALL-001` returns gently from LPF (`-28 dB`), fades softly last `1.5s` | None | `MUS-CAMPUS-001` swells subtly to `-21 dB` after line finishes, then tapers smoothly over `3.0s` | `3000ms` exponential outro taper from `00:13.000` to `00:16.000`; keep reverb natural to hall |

### Structured Asset Prompt Specifications (Test C)

```json
[
  {
    "asset_id": "AMB-CAMPUS-HALL-001",
    "shot_id": "SH-C-01",
    "category": "ambient_bed",
    "duration_ms": 16000,
    "timestamp_start": "00:00.000",
    "intensity": "subtle",
    "attack_decay": "smooth fade-in (700ms), continuous corridor bustle, 1500ms gentle fade-out",
    "stereo_placement": "light_stereo",
    "loopable": true,
    "generation_prompt": "Natural university indoor hallway ambience between classes, softly diffused distant student murmur with zero intelligible words, occasional faint distant footsteps and muffled locker latch on tiled terrazzo acoustics, warm balanced tone, no loud shouts, no microphone handling noise, seamlessly loopable"
  },
  {
    "asset_id": "FOLEY-CAMPUS-STEPS-001",
    "shot_id": "SH-C-01",
    "category": "foley",
    "duration_ms": 2800,
    "timestamp_start": "00:00.400",
    "intensity": "subtle",
    "attack_decay": "natural rhythmic walking transients (soft heel-toe pattern, 120ms room decay)",
    "stereo_placement": "mono_center",
    "loopable": false,
    "generation_prompt": "Casual rubber-sole sneakers walking at moderate pace down a smooth stone university corridor, subtle authentic indoor reflection, natural quiet weight, no loud squeaks, no heavy stomping"
  },
  {
    "asset_id": "FOLEY-CAMPUS-PASS-001",
    "shot_id": "SH-C-03",
    "category": "foley",
    "duration_ms": 950,
    "timestamp_start": "00:08.100",
    "intensity": "subtle",
    "attack_decay": "soft brushing swell (200ms pass-by rise, 350ms fall)",
    "stereo_placement": "light_stereo",
    "loopable": false,
    "generation_prompt": "Subtle canvas backpack strap and light denim jacket brushing past closely in an indoor hallway, natural dry foley texture, restrained and intimate, no exaggerated cloth whip or whoosh"
  },
  {
    "asset_id": "FOLEY-CAMPUS-STOP-001",
    "shot_id": "SH-C-04",
    "category": "foley",
    "duration_ms": 420,
    "timestamp_start": "00:10.200",
    "intensity": "subtle",
    "attack_decay": "short grounded plant transient (6ms attack, 260ms soft hall decay)",
    "stereo_placement": "mono_center",
    "loopable": false,
    "generation_prompt": "Single sneaker footstep halting abruptly and pivoting gently on smooth terrazzo campus hallway floor, realistic subtle grip without loud basketball squeak, brief indoor tile decay"
  },
  {
    "asset_id": "MUS-CAMPUS-001",
    "shot_id": "SH-C-01",
    "category": "music",
    "duration_ms": 16000,
    "timestamp_start": "00:00.000",
    "intensity": "subtle",
    "attack_decay": "gentle acoustic fade-in (1000ms), duck under single line, 3000ms warm tapered outro",
    "stereo_placement": "wide_stereo",
    "loopable": false,
    "generation_prompt": "Understated indie campus drama underscore, softly fingerpicked muted nylon acoustic guitar harmonics with faint warm electric piano pad at 78 BPM, bittersweet nostalgic restraint, open mid-range leaving 2 to 5 kHz clear for speech, no drums, no vocals, smooth decaying final chord"
  }
]
```

---

## Cross-Drill Verification Summary

| Check | Test A (Deep-Sea) | Test B (Quiet Tech) | Test C (Campus Drama) |
| --- | --- | --- | --- |
| **Ambient Bed Present** | `AMB-SUB-EXT-001` / `AMB-SUB-INT-001` | `AMB-ROOM-APT-001` | `AMB-CAMPUS-HALL-001` |
| **Music Palette (Unique)** | Bowed contrabass + dark low brass (`68 BPM`) | Felt piano + warm modular pulse (`92 BPM`) | Muted nylon guitar + soft Rhodes pad (`78 BPM`) |
| **Reaction / Peak Technique** | Music dropout → bolt snap → underwater implosion | Clean alert ping → `3.0s` silence (no boom) | LPF hallway focus → denim brush → sneaker halt |
| **Outro Taper** | `3200ms` exponential low tail | `2800ms` sustained felt-piano decay | `3000ms` warm guitar/Rhodes fade + hall tail |
| **Anti-Pattern Compliance** | Zero cartoon explosions / zero arcade beeps | Zero laser chirps / zero shock booms | Zero pass-by whooshes / zero soap-opera stabs |
