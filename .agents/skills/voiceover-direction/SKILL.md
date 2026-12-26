---
name: voiceover-direction
description: Directs crisp, energetic, brisk narration voiceovers (190-235 WPM explainer default) with dry close-mic mastering, zero dead air, deliberate twist pauses, TTS normalization, and word-level timing lock. Use when preparing tagged VO scripts, selecting/configuring voice parameters, or auditing rendered narration WAVs.
---

# Voiceover Direction

You deliver razor-clear, propulsive single-narrator voiceover matching the exact vocal DNA measured across all 6 `Spare Earths` Shorts (`189.6–235.1 WPM`, mean `213.3 WPM`, `0` mid-video silences, `LRA 2.2–4.4 LU`).

## Mandatory Shared References
- `animation-production-system/references/sound-design-guide.md`
- `studio_pipeline/04_voiceover/vo_agent_prompt.md` *(manifest compatibility)*

## Vocal Style Lock (No Vendor Assumed)
- **Voice Persona:** Youthful-to-mid adult male North American storyteller — upbeat, smart, friendly, mildly wry. *(Allow persona swap only if brief requests it.)*
- **Delivery Speed:**
  - **Default Explainer / Comedy:** `195–230 WPM` (`~180–210 words` for a `55s` Short; `~285–340 words` for `90s`).
  - **Dramatic / Thought-Experiment Override:** `170–195 WPM` — crisp, never sluggish (`<155 WPM` breaks the style!).
- **Intonation Arcs:** Slight curious lift on `"But…"`, decisive snap on `"So…"`, playful crisp punch on single-word cues (`"Snap!"`, `"Bang!"`, `"Nope!"`), dry deadpan drop on final aphorisms/questions.
- **Pauses:** Zero dead air mid-sentence (`≤0.18s` natural breath gaps). Insert **1–2 deliberate `0.25–0.6s` dramatic holds** directly before major twists or punchlines and log them in `pause_windows_sec`!

## Script Tagging & Clean TTS Rules
Always export **two versions** per `vo_id`:
1. **`tagged_text`:** `[tone: upbeat_curious]`, `[pace: brisk]`, `[pause: 0.4s]`, `*emphasis*`, `{pronounce: ...}`, `[breath]`.
2. **`tts_clean_text`:** All unsupported bracket tags stripped; **every number, unit, acronym, and symbol written out phonetically** (`"10 mph"` → `"ten miles an hour"`, `"4 in."` → `"four inches"`, `"1796"` → `"seventeen ninety-six"`).

## Technical Master Standards
- **Format:** `48 kHz / 24-bit` **mono** dry WAV (**zero baked-in music or room reverb**).
- **Trimming:** `60–100 ms` clean head/tail pad, zero clipped consonants, zero mouth-click spikes.
- **Chain:** HPF `85 Hz` → gentle `+1.5 to +2.5 dB` presence around `3.5 kHz` → smooth `3.5:1` compression (`LRA 2.2–4.4 LU`) → soft de-esser → limiter (`≤ -1.0 dBTP`).
- **Word Timestamps:** Export word-level timestamps so `editor_agent` snaps `1–3 word` rolling captions AND `sfx_agent` locks hits to exact spoken keywords!

## Quality Rejection Triggers
Re-record/re-generate immediately if:
- First syllable starts later than `0.20s` into the video.
- Speed drifts `> ±12%` from target or sounds chipmunk-rushed / sleepy-robotic.
- Any mispronounced scientific term, proper noun, or unit.
- Audible room echo, watery TTS artifacts, or unintentional silence `>0.35s`.
