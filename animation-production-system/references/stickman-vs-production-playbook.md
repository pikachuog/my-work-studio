# Stickman VS Comparison Production Playbook (Reference V2)

Captured from the completed **WHO REACHES THE GOAL? — The Midnight Rain Run (V2)** production (`1080×1920`, `60 FPS`, `42.0s`, `2,520` frames).

---

## 1. Proven Modular File Architecture

Reference working implementation located at:
`c:\Users\hp\Desktop\My stuff\Work\Automation Studio\midnight_rain_run_vs\`

| File | Responsibility |
| --- | --- |
| `core_math.py` | `clamp`, `lerp`, `inv_lerp`, `remap`, `smoothstep`, `smootherstep`, `ease_in_out_sine`, `ease_out_cubic`, `ease_in_cubic`, `ease_out_back`, `lerp_rgb`, `solve_ik_2bone` |
| `scene_plan.py` | Constants, palette, `SCENES`, `BEAT_DROPS`, `SPEECH_BUBBLES`, monotone piecewise KM curves, pre-integrated stride phase table (zero foot sliding!), `get_rain_intensity`, `get_lightning_flash`, `get_camera_shake`, `get_expansion_progress`, `get_climax_zoom`, `get_lane_rects` |
| `character_renderer.py` | Sleek white tapered stick-figure geometry (V-torso, neck, rounded joints, sleek shoes), stance/swing IK foot targeting, counter-phase angle-driven arm pump, 1/3-res Gaussian determination aura & wet-asphalt reflection |
| `render_video.py` | Pre-baked sprite cache (skyline, amber cones, halos, radial pools, storm mist, volumetric gold beam, scrims, title cache), props (lure billboards, shelter awning, glowing arch w/ fluttering torn satin ribbon), 4-worker multiprocessing pipe to FFmpeg (`bt709`, `CRF 18`, `yuv420p`, `avc1`), `--keyframes` / `--motion-check` / `--render` CLI |
| `build_sound_design.py` | Offline 48 kHz stereo synthesizer driven directly by `scene_plan.py` (3-band correlated rain/wind, D-minor → D-major score, dark-hall FFT convolution reverb, exact stride-phase footsteps, thunder/lightning, sidechain ducking, Mid/Side mono-safe width, two-pass linear `loudnorm` to `-14 LUFS`, lossless `-c:v copy` mux + ZIP bundler) |

---

## 2. Hard-Won Bugs & Permanent Fixes (Do Not Repeat!)

| Bug Hit in V1 | Root Cause | Permanent Fix Applied in V2 |
| --- | --- | --- |
| `6.02s/frame` render time (~63 min!) | Full-canvas `Image.alpha_composite`, uncached `resize` per lamp, full-frame `GaussianBlur` on beams/title | RGB canvas + `paste(..., mask)` + pre-baked gradient sprites + quantized resize caches + 1/3-res aura/refl blur → **`0.25s/frame` (24× faster!)** |
| Bright white dots at joints in reflections/glows | Overlapping joint ellipses drawn directly with translucent `RGBA` | Draw solid silhouette onto tiny 1/3-res `RGBA` sprite, blur once, paste onto `RGB` canvas |
| Edge wrap (`42.0 KM` badge appearing on right side!) | Using `np.roll` for camera shake | Never use `np.roll`; use overscan `resize` + safe `crop` |
| Thin dark border slivers during golden flash shake | Padding shifted frame with solid `#050508` | Overscan crop (`pad_x = ceil(abs(sx)) + 4`) keeps 100% edge fill |
| `"KM"` clipped left-edge badge at `38.4s` | Badge only faded by time (`39.0–39.6s`) after scrolling past left margin | Fade badge by `min(time_fade, edge_fade(fx))` |
| Hard vertical cutoff on volumetric gold beam | Gradient array hit `gx=1.0` without right-side falloff | Smooth `right_fade` taper for `gx > 0.88` |
| Hard brown ellipses under streetlights | Flat `draw.ellipse` pools | Pre-baked smooth radial-gradient `pool_glow` sprite |
| Stiff bent lines after finish ribbon snapped | Straight 2-segment line bend | 18-point tapered sine-wave fluttering satin ribbon curve |
| `42.7 KM` HUD mismatch vs `42.0 KM` summary card | Follow-through runner momentum pushed `state.km` past `GOAL_KM` | Clamp display `km_disp = min(GOAL_KM, state.km)` and sync gold label snap at `t >= 37.0s` |
| Climax (`37.0s`) peaked `-2.3 dB` softer than `2.6s` pistol (`LRA 2.5 LU`) | Single-pass FFmpeg `loudnorm` drifted downward | Dynamic envelope + **two-pass `loudnorm` with `linear=true`** → **`-13.9 LUFS`, `LRA 7.9 LU`, climax loudest (`-5.22 dBFS` / `-10.33 dBFS RMS`)** |
| Stereo correlation `-0.065` (phasey on phone speakers) | Uncorrelated L/R pink noise & opposite reverb IRs | Shared mono core (55–68%) + Mid/Side tightening (`side * 0.52`) → **`+0.837` correlation** |
| `RuntimeWarning` in `np.where` & power | Negative radial distances passed to `**` or `1/sqrt(0)` | Clamp base `np.clip(1.0 - r, 0.0, 1.0)` and `safe_f = np.maximum(freqs, 1.0)` |
| `color_space=unknown` in MP4 | Missing FFmpeg color flags | Pass `-colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -tag:v avc1` *(add `-x264-params colorprim=bt709:transfer=bt709:colormatrix=bt709` for strict VUI bitstream tags too!)* |

---

## 3. Quantitative Audit Checklist (Copy into `06_qa_reports/` Runs)

1. `ffprobe` verifies `1080×1920`, `60/1 fps`, `h264`, `yuv420p`, `avc1`, `bt709`, `tv`, `aac 48 kHz stereo`, exact matched audio/video duration.
2. Full decode (`ffmpeg -v error -i <mp4> -f null -`) exits `0`.
3. `blackdetect` & `freezedetect` report `0` unintended hits.
4. `ebur128` verifies `-14.0 LUFS (±1.0 LU)`, `LRA 5–9 LU` (cinematic music-driven) or `2.5–5.0 LU` (dense VO explainer), true peak `≤ -1.0 dBTP`, `0` clipped samples.
5. Per-segment 3s RMS/Peak table confirms **climax segment is the loudest moment**.
6. Global L/R stereo correlation is positive (`+0.35` to `+0.85`).
7. Cue transient check verifies key hits have positive RMS lift over pre-cue ambience.
8. Visual contact sheet + full-res spot checks confirm zero shake borders, zero clipped labels/badges, clean silhouettes, and aligned HUD values.
