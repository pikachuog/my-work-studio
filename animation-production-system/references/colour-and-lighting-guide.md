# Colour Science & Lighting Guide

All HEX values below were **directly sampled from decoded frames** of the six reference YouTube Shorts (`PIL` median-cut quantization across 211 frames + targeted region sampling on ink outlines, skies, callout labels, and captions).

---

## 1. Per-Reference Measured Palette Audit

| Video | Dominant Sampled Palette (Top % Area) | Ink Outline | Shadow Median | Highlight Median | Mean Lum (0–255) | Contrast SD | Mean Sat | P90 Sat | R−B Temp |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| `5q2OTg2VQ_8` (Fence) | `#8B482E` 14.6%, `#EEF8ED` 14.5%, `#76A777` 14.4%, `#B8713B` 13.4%, `#E0A852` 11.3%, `#40332C` 11.3% | `#0C0900` | `#37261E` | `#D2E7EE` | 142.4 | 58.6 | 0.509 | 0.775 | +56.7 (Warm) |
| `5KGFRFrYUHU` (Bus) | `#8BD165` 19.0%, `#695B52` 15.8%, `#AC926C` 10.9%, `#628D67` 10.4%, `#3C4343` 9.8%, `#CBE1CF` 8.5% | `#000102` | `#292928` | `#C5E2ED` | 144.6 | 45.3 | 0.423 | 0.653 | +18.4 (Warm-Neutral) |
| `3wD5vT5vPhI` (Car) | `#777C80` 16.9%, `#3F998E` 15.9%, `#F3DFBD` 15.5%, `#E0C092` 11.1%, `#3D8C86` 10.0%, `#365254` 8.8% | `#20201A` *(no ink)* | `#232923` | `#F3DBB6` | 144.6 | 46.8 | 0.378 | 0.658 | −5.3 (Neutral-Cool) |
| `XPpIORlJC7E` (1-Wheel) | `#C9E5E8` 19.0%, `#EEDDBF` 16.9%, `#ADD2D7` 14.9%, `#6B8E82` 12.6%, `#2E3843` 12.5%, `#6E5956` 7.5% | `#15171C` | `#262F37` | `#E7DFC1` | 171.4 | 59.6 | 0.256 | 0.559 | +7.0 (Neutral) |
| `zs3km4CbM-A` (ATM) | `#BC8F58` 22.1%, `#50A487` 19.8%, `#D09B5E` 15.6%, `#9BCFBF` 11.1%, `#675144` 10.2%, `#DFC897` 5.3% | `#070505` | `#292C29` | `#BEE5DB` | 149.2 | 36.4 | 0.482 | 0.579 | +40.0 (Warm) |
| `iVI0OVmQGSQ` (Ram Pump) | `#6AB647` 33.6%, `#52BBF3` 14.9%, `#89A862` 13.4%, `#565E4C` 9.3%, `#DBE9DF` 7.6%, `#A1D9CB` 7.1% | `#030D09` | `#222D2B` | `#C8E4F2` | 157.2 | 35.7 | 0.502 | 0.661 | −0.7 (Balanced) |

---

## 2. Reusable Colour Bible (60-30-10 Allocation)

### Universal UI & Line Tokens
- **`ink_primary`:** `#15171C` — global outlines, text borders, crease strokes (avoid pure `#000000` flat fills; reserve deep charcoal `#0C0F14`–`#15171C` for softer modern polish!).
- **`caption_white`:** `#F8FAFC` — word-by-word captions, crisp leader lines.
- **`callout_yellow`:** `#F7D33E` (measured cluster `#F4C323`–`#FEDD40`) — primary component/noun labels & comic impact stars.
- **`alert_coral_red`:** `#D64F39` (measured cluster `#CE4038`–`#E65538`) — failure callouts (`NOPE`, `OFF`, `TOO HEAVY`), locks, error arrows.
- **`success_emerald`:** `#6AB647` — positive direction arrows, verified states.
- **`energy_blue`:** `#52BBF3` — normal water, airflow, data, calm signal state.
- **`pressure_orange`:** `#D1620A` — elevated danger/pressure/stress state (contrasts unmistakably against `#52BBF3`!).

### Ready-Made Environment Palette Presets

| Preset | 60% Dominant Base | 30% Secondary Ground/Wall | 10% Hero Accent | Best Used For |
| --- | --- | --- | --- | --- |
| **Studio Test Bay** *(Cleanest)* | `#C9E5E8` / `#ADD2D7` (aqua wall) | `#EEDDBF` (warm floor tile) | `#F26C21` / `#FEDD40` (orange/yellow) | Vehicles, physics, gadgets, medical/brain demos |
| **Cozy Workbench** *(#1 Viral!)* | `#BC8F58` / `#D09B5E` (warm wood/cardboard) | `#50A487` / `#9BCFBF` (teal mat + mint wall) | `#D64F39` / `#3888E8` (red/blue levers) | DIY, mechanisms, locks, everyday objects |
| **Sunny Meadow Diorama** | `#6AB647` / `#8ABE6A` (meadow grass) | `#ABDBF1` (sky) + `#565E4C` (stone/pipe) | `#52BBF3` / `#D1620A` (water/pressure) | Nature, fluids, survival, history, animals |
| **Autumn Suburb Cutaway** | `#76A777` (lawn) + `#8B482E` (soil) | `#E0A852` / `#B8713B` (warm foliage) | `#3D7FC2` / `#CE4038` (rival machines) | Neighborhood stories, comparisons, satire |
| **Dream / Nocturnal Adaptation** *(Estimated extension — not from daytime refs!)* | `#1F2D45` / `#2A3E5E` (lifted indigo-slate) | `#3F5573` (muted bedroom walls) | `#F8C832` (warm lamp) + `#52BBF3` (neural glow) + `#D64F39` (alert) | Nighttime/sleep/dream/space stories *(preserve crisp ink outlines `#0B0E12` & readable lum 85–115!)* |

---

## 3. Lighting & Shading Reproduction Recipe

1. **Lighting Rig (Daylight Cel Standard):**
   - **Key Light:** Directional `Sun` light, elevation `40°–55°`, azimuth `35°–50°` off camera-left/right (never flat front-on!). Warm-white tint (`#FFF7E6`), crisp slightly soft shadow angle (`1.5°–3°`).
   - **Fill / World:** Bright hemisphere/sky dome (`#DCEFF7` sky, `#EFE6D5` ground bounce) so shadows remain luminous and readable (`#262F37`–`#37261E`).
   - **Rim Light (Selective):** Back-top edge highlight on dark tires, metallic pipes, or silhouettes so contours never merge into shadows.
2. **Grading & Post:**
   - **Color Management:** **Standard** or **AgX Base Contrast** (in Blender, **Standard** keeps cel colors punchy and accurate to HEX codes; avoid heavy filmic desaturation!).
   - **Bloom / Glow:** **Minimal or OFF** (only soft localized glow on active electronics/LEDs/brainwaves).
   - **Ambient Occlusion:** Subtle crevice darkening (`factor 0.20–0.35`, tight radius) — just enough to seat parts on floors/tables without dirtying bright colors.
   - **Motion Blur:** **OFF or very subtle (`0.10–0.18` shutter)** at 60 fps so crisp outlines and rotating mechanisms remain sharp!
   - **Depth of Field:** **OFF** for cutaways/diagrams; **very subtle** (`f/5.6–f/8` equivalent) only on foreground/background workbench framing shots.
