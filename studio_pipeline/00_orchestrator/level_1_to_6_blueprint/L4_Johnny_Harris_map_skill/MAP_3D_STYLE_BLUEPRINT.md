# Geopolitical 3D/2.5D Map Storytelling Blueprint (Map-Only Spec)

A complete frame-by-frame reverse-engineering, 3D map-code reproduction specification, and keyframe verification guide extracted **exclusively from the map portions** of five reference YouTube Shorts:
1. **`aS0fvk5CJAY`** — *China/Japan Airspace & Taiwan ADIZ* (Map portions: `1.5s–12.0s`, `14.5s–18.0s`, `21.0s–27.5s`, `28.0s–31.0s`; `23.976 fps`)
2. **`ADr0u4jp5_8`** — *Myanmar Digital Network & Parchment Map* (Map portions: `1.5s–23.0s`, `26.5s–32.0s`, `37.0s–47.0s`; `23.976 fps`)
3. **`rBPxy_f6m80`** — *Russia/Finland/NATO Satellite-to-Vector Map* (Map portions: `1.5s–18.5s`, `23.5s–35.0s`; `23.976 fps`)
4. **`ytlvbh0Rfcg`** — *Beijing Military Compound 3D Satellite & Scale* (Map portions: `1.5s–18.5s`, `21.0s–30.5s`, `35.0s–42.0s`; `23.976 fps`)
5. **`lkT8wbhTNAo`** — *Chad/Sudan Flight Arcs & Conflict Splatter* (Map portions: `1.5s–9.5s`, `12.5s–18.5s`, `20.0s–30.5s`, `35.0s–43.5s`; `30 fps`)

---

## 1. Core Map Visual Identity & Technical Specs

| Parameter | Specification |
|---|---|
| **Resolution & Aspect** | `1080 × 1920` (9:16 vertical) |
| **Frame Rate** | `24 fps` (`23.976`) or `30 fps` |
| **Core Aesthetic** | Investigative geopolitical cartography: high-contrast satellite or vintage parchment bases layered with crisp vector country fills, glowing border strokes, 3D parabolic flight/network arcs, pulsing radar rings, and black-boxed uppercase labels |

---

## 2. Map-Only Breakdown of the 5 Reference Shorts

1. **`aS0fvk5CJAY` (Tactical Night-Satellite & Airspace Border)**:
   - Dark tactical night-satellite sea (`#070B11` / `#0E2849`) + dark green terrain, crisp white-cyan ADIZ border polygon (`#8EC5E8`), crimson fighter-jet silhouette (`#98181A`) tracking along a thin red trajectory line with a pulsing circular radar target ring on airspace breach, and dense red polygonal flight-path vectors over Taiwan (`ADIZ`).
2. **`ADr0u4jp5_8` (Vintage Parchment Topo & Network Nodes)**:
   - Warm sepia topographical parchment (`#D3B787` / `#A7A886`), glowing white radial burst and parabolic fiber-optic arcs (`QuadraticBezierCurve3`), octagonal/hexagonal actor badges (`FACEBOOK`, `ROHINGYA PEOPLE`, `MYANMAR MILITARY`) with drop shadows, and glowing network heatmaps.
3. **`rBPxy_f6m80` (Satellite-to-Vector Geopolitical Zoom-Out)**:
   - Starts on high-res satellite runway imagery with orange helicopter pins, smoothly zooming out and crossfading into a clean flat geopolitical vector map (`#0D254D` NATO blue, `#321412` Russia dark crimson, `#FACC15` Ukraine yellow) with curved white arrow trajectories, glowing orange border highlights (`FINLAND` / `RUSSIA`), and NATO star/base icons.
4. **`ytlvbh0Rfcg` (3D Tilted Satellite Terrain & Scale Comparison)**:
   - 3D-tilted satellite terrain with animated glowing polyline perimeter traces, horizontal scale ruler bars (`3.3km`, `4km`) with tick end-caps, vector building footprint overlays (Washington Pentagon dropped onto Beijing), and neon-green (`#7CFF4F`) night-vision crane activity markers.
5. **`lkT8wbhTNAo` (Tactical Country Fills, Flight Arcs & Conflict Splatter)**:
   - Multi-date satellite airstrip inset (`22ND JUNE -> 30TH JUNE` with yellow target circles), zooming out to tan/sage OpenStreetMap base (`CHAD` `#15803D`, `SUDAN` `#B91C1C`) with black-boxed white uppercase labels, curved flight arcs with 2D airplane icons, pulsing green dashed radar rings, and red conflict particle splatter along borders.

---

## 3. Map-Driven Scripting Flow

1. **Establish Anchor (`0s – 4s`)**: Open on high-res satellite target or country silhouette with a clear visual hook (jet icon, airstrip, or radial burst).
2. **Evidence & Scale (`4s – 14s`)**: Add perimeter trace, scale ruler (`4km`), or multi-date callouts (`22ND JUNE -> 30TH JUNE`).
3. **Geopolitical Context Zoom-Out (`14s – 26s`)**: Exponentially pull the camera back (`easeInOutExpo`) to reveal neighboring countries, color-coded vector fills, and black-boxed country labels.
4. **Trajectory & Network (`26s – 38s`)**: Draw 3D parabolic flight arcs, fiber-optic links, or pulsing radar/conflict markers between actors.
5. **Strategic Climax (`38s – 46s`)**: Highlight the contested border or scale comparison side-by-side (`ADIZ`, `Pentagon` overlay, `RSF` border splatter).

---

## 4. Scene Structure & 3D Map Z-Layering

- `Z = 0.00`: Base map plane (high-res satellite tile, vintage parchment topo `#D3B787`, or dark tactical ocean `#070B11`).
- `Z = 0.05`: Vector country/region polygon fills (`ShapeGeometry`, opacity `0.80–0.92`) + crisp border strokes (`#FFFFFF` / `#8EC5E8` / `#F59E0B`).
- `Z = 0.08 – 0.35`: Elevated 3D parabolic flight/network Bezier arcs (`TubeGeometry` with progressive `uProgress` draw-on shader).
- `Z = 0.15`: Pulsing circular radar rings, target pins, conflict particle splatter, and neon-green activity markers.
- `Z = 0.50`: Crisp HUD overlays — black-boxed uppercase country labels (`CHAD`, `SUDAN`, `CHINA`), scale ruler bars (`4km`), and octagonal actor badges.

---

## 5. Camera Movement, Lighting & Color Palette

- **Camera**: `PerspectiveCamera(35, 1080/1920, 0.1, 500)` with `15°–35°` pitch tilt over the `XY` map plane.
- **Moves**:
  - **Exponential Zoom-Out (`easeInOutExpo`)**: Pulls from `Z = 3` (runway/building) to `Z = 16` (regional theatre) in `1.2s–2.0s`.
  - **Target Tracking**: Smoothly pans `lookAt(x, y, 0)` along moving fighter jets or flight arcs.
- **Lighting**: Clean `AmbientLight(0xffffff, 0.9)` + warm `DirectionalLight(0xfff6e5, 0.65)` for 3D arc/pin depth, plus additive glow on trajectories and radar rings.

| Map Mode | Primary Hexes |
|---|---|
| **Night Tactical** | Ocean `#070B11` / `#0E2849`, Breach Red `#98181A`, Airspace Cyan `#8EC5E8` |
| **Vintage Parchment** | Land `#D3B787`, Sea `#A7A886`, Glow Arcs `#FFF8E7` |
| **Geopolitical Vector** | NATO `#0D254D`, Russia `#321412`, Ukraine `#FACC15`, Chad `#15803D`, Sudan `#B91C1C` |
| **3D Satellite Scale** | Neon Markers `#7CFF4F`, Scale Bars `#FFFFFF`, Amber Highlights `#F59E0B` |

---

## 6. Typography & Pacing

- **Country Labels**: Bold condensed uppercase sans-serif (`Inter Tight` / `DIN` / `Roboto Condensed`) inside solid `#000000` rectangular backing boxes (e.g., `CHINA`, `CHAD`, `SUDAN`) or clean white uppercase directly over vector fills (`FINLAND`, `RUSSIA`).
- **Scale & Telemetry**: Clean sans-serif (`4km`, `22ND JUNE`) with crisp drop shadows.
- **Pacing**: `1.5s–2.5s` per map beat; sync radar pulses, border flashes, and arc completions to narration beats.

---

## 7. Keyframe Reference Library (`/ref` — Map-Only)

Fourteen `1080×1920` ground-truth map keyframes are stored in [`ref/`](ref/) (`map_ref_01`–`map_ref_14`):

| File | Source Short | Timestamp | What It Verifies |
|---|---|---|---|
| `map_ref_01_v1_jet_airspace_breach.png` | `aS0fvk5CJAY` | `8.0s` | Night-satellite sea, glowing `#8EC5E8` airspace border, crimson jet + radar ring |
| `map_ref_02_v1_china_japan_wide_border.png` | `aS0fvk5CJAY` | `15.0s` | Wide regional zoom, `CHINA` / `JAPAN` labels, red trajectory line across border |
| `map_ref_03_v1_taiwan_adiz_vectors.png` | `aS0fvk5CJAY` | `22.5s` | Satellite Taiwan island over dark sea, dense red polygonal ADIZ flight vectors |
| `map_ref_04_v2_parchment_radial_burst.png` | `ADr0u4jp5_8` | `3.5s` | Vintage parchment topo (`#D3B787`), country outline, glowing white radial burst |
| `map_ref_05_v2_octagon_nodes_arcs.png` | `ADr0u4jp5_8` | `7.5s` | Octagonal `FACEBOOK` node badge, glowing curved Bezier network arcs over parchment |
| `map_ref_06_v2_network_heatmap_pins.png` | `ADr0u4jp5_8` | `38.5s` | Multi-node octagonal actor network (`ROHINGYA PEOPLE` / `MYANMAR MILITARY`) |
| `map_ref_07_v3_satellite_heli_markers.png` | `rBPxy_f6m80` | `2.5s` | High-res satellite runway with orange helicopter target pins |
| `map_ref_08_v3_vector_finland_border.png` | `rBPxy_f6m80` | `15.0s` | Clean geopolitical vector fills (`FINLAND`, `RUSSIA`, `UKRAINE`), orange border glow |
| `map_ref_09_v3_nato_ukraine_russia.png` | `rBPxy_f6m80` | `28.0s` | Wide European theatre vector map, NATO star emblem, blue/crimson/yellow fills |
| `map_ref_10_v4_pentagon_footprint_overlay.png` | `ytlvbh0Rfcg` | `11.5s` | Satellite-to-vector Pentagon footprint scale comparison (`Washington, DC`) |
| `map_ref_11_v4_3d_ruler_4km_scale.png` | `ytlvbh0Rfcg` | `22.0s` | 3D satellite terrain with crisp `4km` horizontal scale ruler bar & end-caps |
| `map_ref_12_v4_night_crane_markers.png` | `ytlvbh0Rfcg` | `25.0s` | Darkened night-vision satellite compound with neon-green (`#7CFF4F`) crane markers |
| `map_ref_13_v5_chad_sudan_flight_arcs.png` | `lkT8wbhTNAo` | `14.5s` | Country fills (`CHAD` green, `SUDAN` red), black-boxed labels, curved flight arcs |
| `map_ref_14_v5_radar_ring_conflict_splatter.png` | `lkT8wbhTNAo` | `38.0s` | Pulsing green dashed radar ring + red conflict particle splatter along border |

---

## 8. AI Agent Visual Verification & Rework Protocol

Before delivering any generated map video, the AI agent **must** verify it against [`ref/`](ref/):

1. **Pre-Build Inspection**: Read at least 4–6 `map_ref_*.png` files matching the chosen map mode (Night Tactical, Vintage Parchment, Geopolitical Vector, or 3D Satellite Scale).
2. **Post-Render Frame Extraction**: Extract 6–8 frames across Anchor, Scale/Telemetry, Zoom-Out, Trajectory Arcs, and Climax.
3. **Side-by-Side Pass/Fail Checklist**:
   - **Map Base & Contrast**: Does the base match the target mode (dark `#070B11` ocean, `#D3B787` parchment, or crisp satellite) with readable foreground overlays?
   - **Vector Fills & Borders**: Are country polygons cleanly bounded with crisp border strokes or glowing contested-border highlights?
   - **3D Arcs & Radar Rings**: Do flight/network paths rise in 3D (`Z` arc height) with progressive draw-on and pulsing radar rings?
   - **Labels & Scale Bars**: Are country labels uppercase in clean black boxes (or high-contrast white) and scale bars sharp with end-caps?
   - **Camera Pitch & Zoom**: Does the camera use smooth `easeInOutExpo` zoom-outs and subtle `15°–35°` 3D pitch rather than flat static 2D cuts?
4. **Mandatory Rework Rule**: If **any** visual element diverges from `ref/map_ref_*.png`, the agent **must** modify [`map_animation_engine.mjs`](map_animation_engine.mjs) / scene shaders, re-render, and re-verify until all checks pass.

---

## 9. Reusable Map Animation Engine

A modular Three.js ES module implementing this exact specification is provided at [`map_animation_engine.mjs`](map_animation_engine.mjs), exporting:
- **Stage & Camera**: `createMapStage`, `MapCameraRig`, `easeInOutExpo`, `computeFitCameraZ`
- **Map Geometry & Overlays**: `createMapBasePlane`, `createCountryOverlay`, `createTrajectoryArc`, `createRadarPulseRing`
- **GeoJSON & HUD Safeguards**: `inLonLatBounds`, `traceGeoRing`, `worldToScreen`, `drawBlackBoxLabel`, `drawScaleRuler`

---

## 10. Mandatory Engineering & Rendering Laws (Zero-Regression Rules)

To prevent visual artifacts, clipping, or render failures in future videos, **all** generated scenes and render pipelines must obey these rules:

1. **9:16 Horizontal FOV Framing Law**:
   - A `PerspectiveCamera(35, 1080/1920)` has a `35°` *vertical* FOV, which yields only a `~20.1°` *horizontal* FOV (`halfWidth = z * 0.1773`).
   - Always size map scale and wide-view camera `Z` using `computeFitCameraZ(spanWidth, spanHeight)` so east/west endpoints (e.g., Europe + Americas) never clip off the `1080px` horizontal edges.

2. **Antimeridian Coastline & Wrap-Around Law**:
   - World GeoJSON/TopoJSON datasets (e.g., `world-atlas/countries-50m.json`) contain polygons crossing `±180°` longitude (Russia/Chukotka, Fiji, Antarctica).
   - Always render base-map coastlines with `traceGeoRing()` (breaks path with `moveTo` when `|Δlon| > 90°`) and filter polygons via `inLonLatBounds()`, never raw `lineTo()`, to prevent horizontal streak artifacts across the map.

3. **HUD Label Clamping & Overlap Prevention Law**:
   - Always render black-boxed country labels with `drawBlackBoxLabel()`, which clamps labels inside safe horizontal/vertical margins (`margin >= 18px`) so edge countries (`SPAIN`, `PORTUGAL`, `JAPAN`) never clip.
   - When multiple adjacent labels appear in wide zoom, stagger vertical/horizontal offsets as zoom increases so labels do not collide with each other or with trajectory origins.

4. **Scale Ruler Bar Framing Law**:
   - Always render scale bars with `drawScaleRuler()` and delay their draw-on beat until the camera has zoomed out far enough that **both** endpoints (and tick end-caps) sit cleanly inside the `1080px` frame.

5. **Distinct Multi-Trajectory Arc Separation Law**:
   - When multiple trajectories share origin/destination hubs (e.g., multi-voyage or multi-flight routes), assign distinct intermediate waypoints or staggered `arcHeight` values so 3D `TubeGeometry` arcs never z-fight or overlap.

6. **Browser Module & Headless WebGL Render Law**:
   - Because `map_animation_engine.mjs` imports `'three'` as a bare specifier, every HTML runner **must** include `<script type="importmap">{ "imports": { "three": "./vendor/three.module.js" } }</script>` before `<script type="module">`, plus `window.onerror` / `unhandledrejection` logging back to the render server.
   - Always launch headless Chrome with `--headless=new --disable-gpu-sandbox --enable-webgl --use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader --ignore-gpu-blocklist --window-size=1080,1920` and allow a generous render timeout (`>= 600s` for ~960 frames at `1080×1920`).
   - On Windows PowerShell, use `npm.cmd` (or Python `requests` to vendor `three.module.js`, `world-atlas`, and `topojson-client`) instead of `npm` (`npm.ps1` may be blocked by execution policy).

---

## 11. Master 1:1 Reproduction Prompt (Copy-Paste Ready)

```text
Build a 1080×1920 (9:16 vertical), 24 fps or 30 fps 3D/2.5D geopolitical map animation purely in code using Three.js (building on ./map_animation_engine.mjs) that reproduces the exact map visual style of the reference Shorts.

1. MAP BASE & 3D Z-LAYERING
- Render on a 35° FOV PerspectiveCamera tilted 15°–35° above the XY map plane:
  - Z=0.00: Map base plane (Night Tactical #070B11/#0E2849, Vintage Parchment #D3B787/#A7A886, or high-res Satellite terrain).
  - Z=0.05: Vector country/region ShapeGeometry fills (e.g., #0D254D, #321412, #FACC15, #15803D, #B91C1C) with crisp #FFFFFF / #8EC5E8 / #F59E0B border strokes.
  - Z=0.08–0.35: Elevated 3D parabolic TubeGeometry Bezier arcs with progressive uProgress draw-on shader.
  - Z=0.15: Pulsing circular radar rings, target pins, neon-green #7CFF4F markers, and border conflict splatter.
  - Z=0.50: Uppercase bold condensed labels (inside solid #000000 boxes or clean white) and horizontal scale ruler bars ("4km") with tick end-caps.

2. CAMERA & PACING
- Drive exponential zoom-outs (from local compound/airstrip to regional theatre) with easeInOutExpo over 1.2s–2.0s, and smoothly track moving jets or trajectory heads.
- Structure in 1.5s–2.5s beats: Anchor Target -> Scale/Telemetry -> Geopolitical Zoom-Out -> 3D Arcs/Network -> Border/Scale Climax.

3. REFERENCE VERIFICATION & REWORK LOOP (MANDATORY)
- Before coding, inspect ./ref/map_ref_01*.png through ./ref/map_ref_14*.png matching your map mode.
- After rendering, extract 6–8 frames and verify side-by-side against ./ref/map_ref_*.png for: (a) map base & contrast, (b) crisp vector borders & country fills, (c) elevated 3D parabolic arcs & radar rings, (d) black-boxed labels & scale bars, and (e) smooth 3D pitch & exponential zoom-out.
- If any frame diverges from ./ref/map_ref_*.png, rework the scene/shaders/camera in ./map_animation_engine.mjs, re-render, and re-verify until all checks pass.
```
