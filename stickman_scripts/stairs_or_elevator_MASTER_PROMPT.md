# MASTER PROMPT: "STAIRS OR ELEVATOR" (Local Code-Animated Stickman Short)

> Paste everything below the line into the agent chat to start production.

---

## ROLE
You are the full production team for a **silent, sound-designed, motivational stickman Short**. Build it **entirely locally in code**: no paid generation tools, no AI video, no API keys. Use **Python 3.12 + Pillow + NumPy** to render frames, **NumPy/SciPy** to synthesize all sound procedurally, and **FFmpeg** to encode and master. Follow the engineering standards in the `cinematic-stickman-vs` skill (IK, easing, render speed, audio mastering, QA). **Ignore its dark palette and VS/HUD format**: this video uses the light palette below.

## THE STORY (one sentence)
Two stickmen want to reach a star at the top of a tower. One takes the elevator and mocks the other, who takes the stairs. The elevator jams just below the star in front of a sheer wall that only strong legs and arms can climb. The stair-climber, made strong by the climb, scales it and **pulls the elevator guy up**. **Message: "The climb was the gift."**

## OUTPUT SPECS
- `1080×1920` (9:16), **60 FPS**, **55.0 s** (3,300 frames), H.264 `yuv420p`, `CRF 18`, bt709 tags, `+faststart`.
- **No narration.** Only on-screen text: the floor counters (Act 2) and the end card.
- Audio: 48 kHz stereo, two-pass `loudnorm` (`linear=true`) to **-14 LUFS**, true peak ≤ -1.5 dBTP.
- Project folder: `stickman_scripts/stairs_or_elevator/` containing `config.py`, `easing.py`, `rig.py`, `environment.py`, `scene_plan.py`, `render_video.py`, `build_sound_design.py`, `qa.py`, `README.txt`, `out/`.

## VISUAL STYLE LOCK
| Element | Spec |
|---|---|
| Background | Flat off-white paper `#F5F3EE`, with a very faint warm vignette (pre-baked once) |
| Stickmen | Pure black `#111111`, faceless solid circle head (r = 34 px at 1×), limb stroke 14 px with **round caps and round joints**, no outline, no shading |
| Environment | Thin grey line art `#8C8C8C`, 4 px stroke; tower edges 6 px |
| Stickman A (Elevator) | ~6% taller, small flat grey necktie `#8C8C8C` (triangle under the neck that swings slightly with motion) |
| Stickman B (Stairs) | Short red headband `#D7263D` with **two tails that trail behind and flutter** (secondary motion driven by velocity) |
| Strain marks | Short red `#D7263D` comic tick-lines around B's knees (Act 2) |
| Gold | Star and B's strength glow `#F2B705` / highlight `#FFE28A`. The glow is a soft blur baked in a small local bounding box, never full-frame |
| Sweat | Small black teardrops that pop off B's head with `ease_out_back` |
| Text | Clean bold sans-serif (Montserrat/Inter/Arial Bold fallback), black on off-white |

**Rule:** faceless, so **all emotion comes from posture**: head tilt, shoulder drop, spine curve, hand placement, timing.

## CHARACTER RIG (`rig.py`)
- Skeleton: head, neck, chest, pelvis, 2× (upper arm, forearm, hand dot), 2× (thigh, shin, foot nub). Proportions: head-to-body ≈ 1:5.5.
- **2-bone IK** (law of cosines) for both legs and arms, with a knee/elbow bend-direction flag so joints never invert.
- **Pose library** (named dicts of joint angles + IK targets), blended with easing: `idle_breathe`, `look_up`, `press_button`, `smug_salute`, `lean_crossed_arms`, `foot_tap`, `shoulder_roll`, `tie_headband`, `climb_stairs_cycle`, `slip_kneel`, `push_up_rise`, `hands_on_knees`, `mock_wave_laugh`, `stumble`, `wall_grab_tremble`, `slump_sit`, `wall_climb_cycle`, `kneel_reach_down`, `hang_reach_up`, `stand_hand_on_shoulder`.
- **Stair climbing:** feet are IK-locked to exact stair tread positions, so there is **zero foot sliding**. The stride phase is driven by distance climbed, not time. Body rises in a step-arc with a slight forward lean. Tired version: lower cadence, deeper lean, head down. Strong version (after the slip): upright, higher cadence.
- **Wall climbing:** hands and feet alternate between fixed hold points on the wall (IK-locked); the pelvis follows with `ease_in_out_sine`.
- **Secondary motion:** headband tails and necktie as 2–3 segment spring chains; a subtle breathing scale on the chest during idles; anticipation before every big action and overshoot/settle after (`ease_out_back`).
- **Easing only:** `ease_in_out_sine`, `ease_out_cubic`, `ease_in_cubic`, `smootherstep`, `ease_out_back`. **No raw linear motion** except the elevator cruise.

## ENVIRONMENT (`environment.py`)
- **The tower:** one tall vertical world (~9,000 px tall) drawn once as a pre-baked layer and sliced by the camera. Left: **glass elevator shaft** (two vertical rails, floor tick marks every 300 px, a rounded-rectangle glass car with a light grey `#DDE3E8` 40% fill and a cable line). Right: **zig-zag staircase** with railings, 40 px treads.
- **Top section:** the stairs and the shaft both end at a narrow **ledge**. Above it is a **sheer wall** (~380 px) with 6 subtle hold nubs. On top of the wall: the **gold five-point star** with a slow pulsing halo.
- **Ground:** a simple horizon line, a few line-art clouds that drift slowly (parallax at 0.3× camera speed).
- **Camera** (`scene_plan.py`): virtual camera with `x, y, zoom, rotation` keyframed with easing; supports **split screen** (two cameras, each rendering a 540×1920 half, divided by a 4 px black line) and **overscan shake** (scale up slightly + crop; never `np.roll`, never black padding).

## SHOT-BY-SHOT TIMELINE
*(times in seconds; frame = t × 60)*

### ACT 1: THE CHOICE
**S1 · 0.0–3.0 · Hook: the tower.** Starts on both stickmen tiny at the base, looking up (`look_up` pose). Camera **tilts up** the full tower (ease_in_out_sine) to the star, which gives one bright pulse at 2.6 s.
SFX: soft wind bed from frame 0; a bright **elevator DING** at 2.6 s, synced with the star pulse.

**S2 · 3.0–7.0 · The easy choice.** Medium shot at the base. A presses the button (3.3 s), the doors slide open (3.6 s), A steps in, turns and gives a **smug two-finger salute** to B (5.0 s), the doors close (6.3 s). B stays still with a slight head tilt.
SFX: button click, doors whoosh open, 3 light footsteps, doors close *thunk*.

**S3 · 7.0–10.0 · The first step.** Low angle behind B at the foot of the stairs, which rise out of frame. B does `shoulder_roll` (7.3 s), then `tie_headband`, where the tails flick (8.2 s). At 9.4 s he takes the **first heavy step**. Slow 6% push-in.
SFX: cloth rustle, headband snap, **one heavy footstep at 9.4 s**, the downbeat where the climb drum starts.

### ACT 2: THE CONTRAST
**S4 · 10.0–18.0 · Split screen.**
- **Left half (A):** inside the glass car, A in `lean_crossed_arms` + `foot_tap`, rising **fast**. Floor ticks stream downward.
- **Right half (B):** B climbing, sweaty, with tired cadence. **The slip at 13.5 s:** his foot misses a tread, he drops to one knee, grabs the railing, pauses (0.6 s), and pushes up (`push_up_rise`). From 15.0 s he climbs again in the stronger stride.
- **Floor counters** at the top of each half (bold sans, 64 px): A counts 1 → 38 with `ease_in_out_sine`; B counts 1 → 9, ticking per step.

SFX: left is the elevator hum + a **cheesy, bright elevator-muzak loop** (synthesized electric-piano chords, I-vi-IV-V, 112 BPM), panned 60% left. Right is heavy breathing, footsteps, a **low steady drum** (kick on each step), panned 60% right. At the slip: foot scrape, knee thud, grunt-exhale, and the drum drops out for 0.6 s before resuming.

**S5 · 18.0–22.0 · Burning legs.** Back to full screen. Close side view of B's legs climbing; red strain ticks pulse at the knees each step, **fading in intensity** as his stride grows stronger. The camera tracks up with him. Sweat drops pop off.
SFX: drum continues, breathing settles into a rhythm, a low string drone fades in underneath.

**S6 · 22.0–25.0 · The mock.** High angle from inside the elevator near the top, looking down. A presses against the glass, **waves down and laughs** (body bounce ×3, head thrown back). B is tiny far below, still climbing. Slow zoom on A.
SFX: muffled "ha-ha" rhythm made with filtered noise bursts (no voice), muzak continues.

### ACT 3: THE TURN
**S7 · 25.0–29.0 · The jam.** Medium shot of the elevator just below the ledge. At 25.6 s the car **jolts to a stop**: spark lines burst from the cable (small black zig-zags, `ease_out_cubic` outward and fade), A stumbles. **Overscan shake 0.25 s.** At 27.0 s the doors open onto the ledge and the sheer wall. A steps out and looks up at the star, just out of reach.
SFX: grinding metal screech (25.3 s), hard **CLUNK** (25.6 s), error buzzer ×2. **The muzak stops dead at 25.6 s** with a "tape stop" pitch-down over 0.3 s.

**S8 · 29.0–33.0 · He can't climb.** A jumps, grabs the wall (29.4 s); his arms tremble (a small high-frequency jitter on the arm IK targets) and he slowly slides down (30.5–31.8 s), then `slump_sit` on the ledge with his head dropped. Locked camera.
SFX: scrape, shaky strained breaths, a soft sit thud at 31.8 s. **After 32.0 s: total silence, with only a faint room tone.**

**S9 · 33.0–38.0 · Arrival (silence).** B steps off the final stair onto the ledge (33.4 s), `hands_on_knees` breathing (chest heaving), then he straightens up and **looks up at the wall** (36.0 s). Slow push-in on B. A in the background glances up at him.
SFX: one footstep, a deep exhale, **one single heartbeat at 36.0 s**. Nothing else.

### ACT 4: THE PAYOFF
**S10 · 38.0–44.0 · Golden strength.** At 38.0 s a **gold glow flows up B's legs, then his arms** (it travels along the bones from the feet over 0.8 s). He grabs the wall and climbs **fast and smoothly**, hand over hand, on the fixed holds (`wall_climb_cycle`), reaching the top at 42.5 s. The camera tilts up with him.
SFX: rising shimmer (38.0–38.8 s), strong grip **claps** synced to each hand placement, **strings swell in**: a warm synthesized string pad, a rising chord progression in D major.

**S11 · 44.0–50.0 · The hand (emotional peak).** Top-down angle over the wall's edge. B kneels at the top (`kneel_reach_down`) and reaches one arm down. A looks up and hesitates (head turn away, then back: 44.6–45.8 s), then reaches up. **The hands lock at 46.5 s** (a small gold flash at the grip). B pulls A up in one smooth arc (46.5–48.3 s), `ease_in_out_sine` with overshoot settle. Slight slow push-in.
SFX: one firm **grip clap at 46.5 s**, an effort exhale, and the **music hits its peak (the loudest moment of the whole video)** on the pull-up.

**S12 · 50.0–55.0 · The star (ending).** Both stand beside the star. A puts a hand on B's shoulder (50.8 s). The star's halo brightens and soft gold rays fan out across the sky. The camera does a **slow pull-back** revealing the whole tower, tiny figures at the top.
**End card:** *"The climb was the gift."* Bold sans, 72 px, centered at y ≈ 30%. It fades in from 52.0 to 53.0 s and holds until the end.
SFX: a warm chime at 50.8 s, wind, music resolves on the tonic chord and decays to silence by 55.0 s.

## SOUND DESIGN (`build_sound_design.py`, fully offline)
Synthesize everything in NumPy/SciPy at 48 kHz stereo, with cue times read directly from `scene_plan.py` so audio and picture can never drift.

| Sound | Synthesis recipe |
|---|---|
| Wind bed | Pink noise → band-pass 200–1200 Hz, slow LFO on gain |
| Elevator DING / chime | Two sine partials (e.g. 1318 + 1975 Hz) with an exponential decay ~1.2 s, light reverb |
| Footsteps | Short filtered noise burst (low-pass ~900 Hz) + a 60–90 Hz sine thump, 60 ms; heavier = lower and longer, light = higher and shorter; random ±8% pitch/gain variation |
| Doors whoosh | Noise swept through a band-pass 300→2500 Hz over 0.4 s |
| Cloth rustle / headband snap | Very short high-passed noise crackles |
| Elevator hum | 60 Hz + 120 Hz sines with slight tremolo, low level |
| Elevator muzak | Electric-piano tone (sine + 2nd harmonic, fast attack, medium decay) playing I-vi-IV-V at 112 BPM, light and slightly cheesy |
| Climb drum | Sine kick (pitch drop 110→45 Hz, 180 ms) on each step of B |
| Breathing | Band-passed noise with breath-shaped envelopes (in 0.5 s, out 0.7 s), irregular when tired, regular when strong |
| Slip / thud / scrape | Low thud + gritty noise scrape (band-pass 1–3 kHz) |
| Muffled laugh | 4–5 rhythmic noise bursts through a low-pass at 700 Hz, no real voice |
| Metal screech | Detuned saw waves 800–1400 Hz with pitch wobble, band-passed, 0.4 s |
| CLUNK | Heavy low thump + metallic ring (inharmonic partials) |
| Error buzzer | Square wave at 180 Hz, two 0.25 s pulses |
| Tape stop | Pitch-shift the muzak downward over 0.3 s to zero |
| Heartbeat | Two sine thumps (55 Hz) "lub-dub" with 0.18 s spacing |
| Gold shimmer | Stack of high sines with randomized onsets, rising pitch, airy reverb |
| Grip claps | Short sharp noise transient + low body thump |
| Strings swell | Detuned saw/sine pad (5 voices, slow attack 1.5 s), low-passed, chord progression D–Bm–G–A → D, crescendo to the peak at 46.5–48.3 s |

**Mix rules:** silence between 32.0 and 38.0 s (room tone only); the **peak RMS and peak level of the video must be at 46.5–48.3 s**; split-screen panning as specified; mono-compatible (stereo correlation +0.35 to +0.85). **Mastering:** two-pass loudnorm, linear, -14 LUFS, TP ≤ -1.5 dBTP, 0 clipped samples.

## RENDER WORKFLOW
1. **Build the rig + environment, then render 6 keyframe PNGs** to `out/keyframes/`: 1.5 s, 5.0 s, 13.8 s (slip), 25.7 s (jam), 36.0 s (silence), 46.5 s (hand grip), 53.5 s (end card). **Look at them yourself** and fix overlaps, clipping, joint inversions, and text placement before going on.
2. **Motion check:** render contact sheets (8 frames each) for the stair-climb cycle, the slip, the wall climb, and the pull-up. Verify zero foot sliding and no elbow/knee flips.
3. **Full render:** stream raw RGB frames into FFmpeg via a pipe (no PNG sequence on disk). Use RGB canvases, `paste()` with masks, and pre-baked glows/vignette/star halo; never blur full frames per frame.
4. **Audio:** build the sound, master it, mux it.
5. **QA (`qa.py`)**: `ffprobe` (resolution, fps, duration, codec), a full decode with `-v error -f null -`, `blackdetect`/`freezedetect`, `ebur128` loudness report, a per-second RMS curve confirming the peak at 46.5–48.3 s and the near-silence at 32–38 s, and **extracting frames from the final MP4 and inspecting them**. Never claim a check passed without running it.

## DELIVERABLES
- `out/stairs_or_elevator_silent.mp4`: picture only
- `out/stairs_or_elevator_final.mp4`: picture + mastered sound
- `out/keyframes/` + `out/contact_sheets/`
- `README.txt`: how to re-render, the shot timing table, cue timestamps, and the QA results
- A short report back to me: what was built, any compromises, and the keyframe images for review **before** the full render.
