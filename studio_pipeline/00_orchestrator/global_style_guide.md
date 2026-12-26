# Global Style Guide — `PRJ-001`

- **Project ID:** `PRJ-001`
- **Title:** *What If Your Phone Could Replay Your Dreams?*
- **Status:** Locked (Gate 0)

## 1. Visual Identity & Tone
- **Aesthetic Direction:** Clean 2D animated science explainer — editorial graphic illustration style (crisp vector-like contours, flat matte shading with subtle paper grain, restrained geometric depth, Kurzgesagt/Vox-adjacent editorial polish without copying any brand).
- **Mood Keywords:** quiet, nocturnal, clinical, curious, slightly uncanny.
- **Format:** `9:16` vertical (`1080x1920`, `30 fps`).

## 2. Color Palette

| Token | Hex | Usage |
| --- | --- | --- |
| `bg_primary` | `#0F172A` | Deep midnight slate — nocturnal bedroom & dream void |
| `surface` | `#1E293B` | Slate cards, bedding shadows, lab panels |
| `surface_mid` | `#334155` | Secondary architectural planes & silhouettes |
| `text_primary` | `#F8FAFC` | Crisp editorial titles, captions, HUD values |
| `accent_primary` | `#38BDF8` | Cool cyan — neural wave telemetry & screen glow |
| `accent_secondary` | `#F59E0B` | Warm amber — bedside lamp, human warmth, dream warning |
| `accent_alert` | `#F43F5E` | Soft coral — memory-rewrite / privacy flag |
| `skin_warm` | `#E8B89A` | Lead character skin tone (clean matte mid-tone) |

## 3. Typography & Safe Margins
- **Headline / Title Font:** Clean geometric sans-serif (Bold, wide-tracked small labels, crisp sentence case).
- **Body / Caption Font:** High-legibility sans-serif (`#F8FAFC` over subtle translucent `#0F172A` pill when over detail).
- **9:16 Safe Margins:** Top **12%** (`230 px`), Bottom **20%** (`384 px`), Right **15%** (`162 px`) clear of faces and critical text.

## 4. Camera, Framing & Lighting Rules
- **Default Lens Feel:** Clean editorial 2D framing — flat graphic depth layers (`foreground`, `midground`, `background`), subtle slow zoom/pan motion (2.5D Ken Burns parallax).
- **Lighting Key:** Cool `#38BDF8` phone/screen bounce from lower-front balanced against warm `#F59E0B` bedside/lamp rim; soft editorial shadows, zero harsh neon clipping.
- **Negative Rules (Avoid):** Photorealistic pores, anime eyes, messy sketch lines, watermark text, gibberish letters, trademarked phone logos, harsh rainbow glow.

## 5. Audio Direction
- **Voiceover:** Deep, calm male documentary voice (`en-US-ChristopherNeural` / `-4Hz` pitch, measured pace ~142 WPM, dry mono master).
- **Ambient Bed:** Subtle nocturnal bedroom tone + soft neural lab hum under VO (`-28` to `-32 dB`).
- **Music:** Minimal warm nocturnal ambient underscore (soft sine-pad + muted glass felt-pulse, `74 BPM`, carved clear of `2–5 kHz`), ducked cleanly under VO with smooth `3.0s` exponential outro taper.
- **SFX:** Restrained micro-ticks for dream telemetry, gentle fabric/bedside foley, soft filtered scene transitions only on scale shifts, deliberate silence before the final question.
- **Loudness Targets:** `-14.0 LUFS` integrated, `≤ -1.0 dBTP` true peak, `48 kHz / 24-bit`.
