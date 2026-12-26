# Phase 1: Reference Video Acquisition Report

**Audit Date:** 2026-12-23  
**Channel Identified:** `Spare Earths` (all 6 references belong to the same creator/channel)  
**Acquisition Method:** Local download via `yt-dlp 2026.12.12` (video + audio + `video.info.json` + native/auto `en-orig.json3` captions), probed with `ffprobe 9.0.2`, frame extraction & spectral/loudness analysis via `ffmpeg 9.0.2` + Python (`PIL`, `numpy`, `scipy`), direct visual inspection of contact sheets, hook strips & close-ups, and direct listening to all 6 audio tracks.

---

## Master Acquisition Table

| # | Video ID | URL | Title | Upload Date | Views | Likes | Comments | Status | Duration | Inspected Res / FPS | Codec (V/A) | Audio Rate / Ch | Frames Inspected | Caption Words (WPM) | Integrated LUFS / LRA / Peak | Confidence |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | ---: | --- | --- | --- | ---: | ---: | --- | --- |
| 1 | `5q2OTg2VQ_8` | https://youtube.com/shorts/5q2OTg2VQ_8 | *This Fence Returns Your Neighbor's Leaves* | 2026-12-22 | 67,818 | 784 | 17 | **Accessible** | 89.88s | 720×1280 (9:16), 60 fps | AV1 / AAC | 44.1 kHz / 2ch | 31 seq + 10 hook + 1 close-up (42) | 284w (189.6 WPM) | -18.0 LUFS / 4.4 LU / -1.3 dBFS | **High** |
| 2 | `5KGFRFrYUHU` | https://youtube.com/shorts/5KGFRFrYUHU | *This School Bus Builds Its Own Bridge* | 2026-12-22 | 12,715 | 511 | 9 | **Accessible** | 90.05s | 720×1280 (9:16), 60 fps | AV1 / AAC | 44.1 kHz / 2ch | 31 seq + 3 hero + 1 close-up (35) | 298w (198.6 WPM) | -17.1 LUFS / 2.2 LU / -1.5 dBFS | **High** |
| 3 | `3wD5vT5vPhI` | https://youtube.com/shorts/3wD5vT5vPhI | *This Cardboard Box Can Parallel Park* | 2026-12-21 | 13,873 | 456 | 10 | **Accessible** | 123.37s | 720×1280 (9:16), 60 fps | AV1 / AAC | 44.1 kHz / 2ch | 43 seq (32 sheet) + 1 close-up (33) | 422w (205.2 WPM) | -17.8 LUFS / 2.9 LU / -1.2 dBFS | **High** |
| 4 | `XPpIORlJC7E` | https://youtube.com/shorts/XPpIORlJC7E | *Why Doesn't This One-Wheel Motorcycle Fall Over?* | 2026-12-20 | 474,976 | 9,248 | 79 | **Accessible** | 112.34s | 720×1280 (9:16), 60 fps | AV1 / AAC | 44.1 kHz / 2ch | 39 seq (32 sheet) + 10 hook + 1 close-up (43) | 414w (221.1 WPM) | -17.8 LUFS / 3.3 LU / -1.1 dBFS | **High** |
| 5 | `zs3km4CbM-A` | https://youtube.com/shorts/zs3km4CbM-A | *This ATM was just a Cardboard Box* | 2026-12-19 | 3,006,986 | 73,385 | 495 | **Accessible** | 98.55s | 720×1280 (9:16), 60 fps | AV1 / AAC | 44.1 kHz / 2ch | 34 seq (32 sheet) + 1 hero + 1 close-up (34) | 378w (230.1 WPM) | -17.6 LUFS / 2.6 LU / -0.8 dBFS | **High** |
| 6 | `iVI0OVmQGSQ` | https://youtube.com/shorts/iVI0OVmQGSQ | *Your Creek can pump Itself Uphill* | 2026-12-18 | 32,905 | 1,034 | 10 | **Accessible** | 94.95s | 720×1280 (9:16), 60 fps | AV1 / AAC | 44.1 kHz / 2ch | 33 seq (32 sheet) + 1 hero + 1 close-up (34) | 372w (235.1 WPM) | -17.8 LUFS / 2.7 LU / -1.2 dBFS | **High** |

**Totals:** 6 / 6 Accessible (100%) | 6 full audio tracks listened to end-to-end | 221 inspected frame tiles/close-ups across 609.1 seconds (10m 09s) of footage | 2,168 captioned words analyzed.

---

## Audio Spectral Characteristics (Measured via Welch PSD on 16 kHz Mono Decode)

| Video ID | Overall RMS (dB) | Spectral Centroid (Hz) | Sub 20–80 Hz | Bass 80–250 Hz | Low-Mid 250–1k | Mid 1k–2k | Speech 2k–5k | Air 5k–16k | Dyn Range P95–P10 (dB) | Silences >0.35s @ -35 dB | Transients/sec |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `5q2OTg2VQ_8` | -18.6 | 734.8 | 1.35% | 20.36% | 58.92% | 11.26% | 7.42% | 0.54% | 11.6 | 0 | 2.16 |
| `5KGFRFrYUHU` | -17.6 | 773.8 | 0.79% | 16.17% | 62.17% | 12.98% | 7.42% | 0.36% | 9.6 | 0 | 2.43 |
| `3wD5vT5vPhI` | -18.3 | 786.6 | 1.06% | 16.08% | 61.14% | 13.30% | 7.88% | 0.43% | 9.1 | 0 | 2.31 |
| `XPpIORlJC7E` | -18.1 | 764.9 | 1.08% | 19.06% | 59.93% | 11.61% | 7.78% | 0.34% | 7.2 | 1 (outro 111.89–112.34s) | 2.39 |
| `zs3km4CbM-A` | -18.0 | 818.1 | 0.54% | 17.64% | 59.07% | 13.55% | 8.65% | 0.46% | 7.7 | 0 | 2.56 |
| `iVI0OVmQGSQ` | -18.0 | 859.8 | 0.46% | 15.84% | 58.80% | 15.05% | 9.35% | 0.43% | 6.3 | 0 | 2.57 |

*Note on source audio:* YouTube AAC streams were decoded to 16 kHz mono for spectral analysis (`air_5k_16k` represents 5–8 kHz Nyquist-limited energy in the 16 kHz decode, and 48 kbps mono MP3 copies were listened to directly for timbre/Foley/music judgment).

---

## Missing Information & Unresolved Observations

1. **Higher-resolution 1080×1920 download:** One initial probe confirmed `1080×1920` exists for `5q2OTg2VQ_8`, while all 6 inspected local copies were downloaded at `720×1280` (AV1, 60 fps) to keep parallel acquisition fast and reliable. This is more than sufficient for shading, palette, typography, cut, and character audits, though sub-pixel anti-aliasing width of ink outlines scales ×1.5 at 1080p.
2. **Exact sub-frame cut timestamps:** Automated full-video AV1 scene-cut detection (`gt(scene,0.22)`) was aborted after CPU contention; visual transitions were inspected via uniform ~2.86s contact sheets + 1.0s hook strips (`5q2OTg2VQ_8` and `XPpIORlJC7E`). Therefore, camera transitions and average shot durations are reported as visual estimates (`~2.0–4.0s` beats, many continuous 3D camera moves rather than hard cuts).
3. **Authoring software & exact TTS vendor:** Original `.blend`/`.c4d`/`.aep` project files, render engine logs, and voice-synthesis platform metadata are stripped/unavailable on YouTube. Tooling conclusions in `technical-production-pipeline.md` are explicitly probabilistic and evidence-based.
4. **Music BPM exact beat-grid:** Music sits subtly beneath dense VO + SFX; exact track names and licensing provenance cannot be confirmed from mixed audio.
5. **Upload-date recency note:** YouTube `description` explicitly notes on three videos (`3wD5vT5vPhI`, `XPpIORlJC7E`, `zs3km4CbM-A`): *"This is a 3D animation, not a real build."* That is direct creator confirmation of **3D animation**!
