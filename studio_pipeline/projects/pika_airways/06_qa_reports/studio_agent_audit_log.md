# Studio Agent Audio & Sync QA Audit Log — Pika Airways (`PRJ-PIKA-AIRWAYS`)

- **Final MP4:** `assets_final/pika_airways_final_60fps_with_audio.mp4` (`68.17 MB`, `1080×1920`, `60 FPS`, `3,687` frames, `61.45s`, lossless `-c:v copy` video + `AAC 256k / 48 kHz` stereo)
- **Master WAV:** `assets_final/pika_airways_audio_master.wav` (`48 kHz / 24-bit` stereo)
- **Source Video Origin:** Matched local `Downloads/pika_airways_final_60fps_silent.mp4` (`66,128,104` B = exact Drive `63.1 MB` metadata match; `gdrive` CLI hit temporary per-minute API rate limit).

## Agent-by-Agent Verification
1. **`vo_agent` (Voiceover Direction):** **PASS**
   - Voice: ElevenLabs **`Brian` (`nPczCjzI2devNBz1zQrb`)**, `eleven_multilingual_v2`, `/with-timestamps` word-level alignment.
   - Chain: Dry `48 kHz / 24-bit` mono, `HPF 80 Hz`, `+1.8 dB @ 3.5 kHz` presence, `3:1` compression, gentle soft-knee plosive control.
   - Sync fixes applied: subtle `1.028–1.034×` `atempo` fit on Beats 2, 3, and 6 (well inside `±12%` natural limit); **surgical split of `VO-B4`** aligning `"a tiny crack forms..."` (`36.35–39.18s`) → **`0.35s` breath** → `"and rips the roof open."` (`39.92–41.31s`) dead-on the baked captions and `39.53s` roof rip.
2. **`sfx_agent` (Realistic Sound Effects & Ambience):** **PASS**
   - **22/22 ElevenLabs `/v1/sound-generation` stems** (`AMB-CRUISE`, `AMB-STORM`, `SFX-01`–`SFX-20`), grounded physical aviation/engineering Foley — zero cartoonish boings or arcade beeps.
   - Restrained natural mix (`-14.5` to `-21 dB` range under narrator, `SFX-13` roof rip peak at `-8.5 dB`), leading silence trimmed, gentle low-pass tailoring, ambient beds sidechain-ducked `-6 dB` under narrator with `0.5s` crossfades.
3. **`music_agent` (Underscore & Dynamics):** **PASS**
   - Bespoke `115 BPM` warm wooden marimba + muted pizzicato bass pulse (`08_music/audio_music/pika_music_115bpm.wav`), low-passed at `2.8 kHz` for zero `2–5 kHz` speech masking, tense low Beat 4 pulse, hard silence cut (`39.20–42.50s`), brighter return at `42.55s`, smooth exponential taper `59.50–61.45s`.
4. **`qa_director_agent` (Final Render & Sync QA):** **PASS**
   - **Caught & resolved in Pass 1 → Pass 2:**
     - `VO-B4` tail overlap reduced pre-rip dip to `-20.76 dBFS` → shifted Part B to `36.35s`, creating clean **`-27.76 dBFS` breath dip** (`-9.6 dB` drop!) straight into **`-15.02 dBFS` roof rip surge (`+12.74 dB`!)**.
     - AAC inter-sample bounce grazed `-0.99 dBFS` → re-mastered with `TP=-1.2 dBTP` target, confirming final decoded MP4 peak **`-1.19 dBFS` (`TPK: -1.2 / -1.2 dBFS`)**.
   - **Verified Final Metrics (`final_qa_report.json`):** `I: -14.0 LUFS` · `Peak: -1.2 dBFS` · `0` clipped samples · `+0.992` L/R correlation · `decode_clean: true` · Outro resolve `-41.24 dBFS`.
   - **Visual Frame Audit:** Verified 32 beat frames (`sync_sheet_beats_1_3.png`, `sync_sheet_beats_4_6.png`) + 28 boundary frames (`exact_boundaries_scan.png`) confirming on-screen captions, `1,291 FLIGHTS` roof rip (`39.53s`), oval snap (`42.55s`), cabin door (`52.35s`), and cargo hatch (`53.55s`) match the soundtrack.
