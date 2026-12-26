/**
 * STB-003 v3 — Shared Cel-Shading, Smooth-Normal Ink Outlines, Rich Procedural Canvas Textures,
 * & Sleek 2D Hybrid Overlay Helpers
 * Style: Crisp Toon-3D Explainer (Spare Earths) — diorama_hero_v3 (smaller heroes + high detail + 150-168 lum!)
 */
import * as THREE from "/11_editor_assembly/sc01_3d/node_modules/three/build/three.module.js";

export const W = 1080;
export const H = 1920;
export const INK_HEX = 0x15171C;
export const INK_CSS = "#15171C";

// Richer Spare Earths Daylight Palette (calibrated to hit ~150-168/255 mean lum!)
export const PAL = {
  sky: 0x8AC7E8,
  skyHorizon: 0xC6E5F4,
  studioWall: 0x9FC6CE,      // deepened calm teal-aqua so bright props POP!
  studioFloor: 0xD9C29F,     // richer warm studio tile
  cleanWall: 0xB3CEDC,       // crisp cool cleanroom slate-aqua
  cleanFloor: 0xB8CAD6,
  sand: 0xE6D1AC,
  sandDark: 0xAD7E49,
  sandWarm: 0xCFA870,
  sea: 0x3BA6E2,
  seaDeep: 0x227DB5,
  foam: 0xF4F9FC,
  phone: 0x353C3E,
  phoneTrim: 0x566166,
  screenOff: 0x1A222B,
  screenCyan: 0x45B3EE,
  pcbRed: 0xD64F39,
  pcbBlue: 0x3273BA,
  pcbGreen: 0x268C6D,
  chipBody: 0x1A365A,
  chipPin: 0xF4C323,
  glowYellow: 0xF7D33E,
  molten: 0xF57C20,
  flagRed: 0xD64F39,
  towelOrange: 0xF26C21,
  successGreen: 0x6AB647,
  euvViolet: 0xA855F7,
  euvCore: 0xEAD9FF,
  pebble: 0x1B1F26,
  metal: 0xBAC6D2,
  metalDark: 0x434C56,
  wood: 0x9C6B3C,
  copper: 0xD87B42,
};

export const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const lerp = (a, b, t) => a + (b - a) * clamp(t);
export const easeOutCubic = (t) => 1 - Math.pow(1 - clamp(t), 3);
export const easeInCubic = (t) => Math.pow(clamp(t), 3);
export const easeInOutCubic = (t) => {
  t = clamp(t);
  return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
};
export const easeOutBack = (t, s = 1.9) => {
  t = clamp(t);
  return 1 + (s + 1) * Math.pow(t - 1, 3) + s * Math.pow(t - 1, 2);
};

export function seededRand(seed) {
  let s = seed % 2147483647;
  if (s <= 0) s += 2147483646;
  return () => (s = (s * 16807) % 2147483647) / 2147483647;
}

export function addSmoothNormals(geo) {
  const pos = geo.attributes.position;
  const norm = geo.attributes.normal;
  const map = new Map();
  for (let i = 0; i < pos.count; i++) {
    const key = `${Math.round(pos.getX(i) * 1000)},${Math.round(pos.getY(i) * 1000)},${Math.round(pos.getZ(i) * 1000)}`;
    let acc = map.get(key);
    if (!acc) { acc = [0, 0, 0]; map.set(key, acc); }
    acc[0] += norm.getX(i); acc[1] += norm.getY(i); acc[2] += norm.getZ(i);
  }
  const smooth = new Float32Array(pos.count * 3);
  for (let i = 0; i < pos.count; i++) {
    const key = `${Math.round(pos.getX(i) * 1000)},${Math.round(pos.getY(i) * 1000)},${Math.round(pos.getZ(i) * 1000)}`;
    const acc = map.get(key);
    const len = Math.hypot(acc[0], acc[1], acc[2]) || 1;
    smooth[i * 3] = acc[0] / len;
    smooth[i * 3 + 1] = acc[1] / len;
    smooth[i * 3 + 2] = acc[2] / len;
  }
  geo.setAttribute("aSmoothNormal", new THREE.BufferAttribute(smooth, 3));
  return geo;
}

const _outlineCache = new Map();
export function getOutlineMaterial(thickness = 0.020, colorHex = INK_HEX) {
  const key = `${thickness.toFixed(4)}_${colorHex}`;
  if (!_outlineCache.has(key)) {
    _outlineCache.set(key, new THREE.ShaderMaterial({
      uniforms: {
        uThickness: { value: thickness },
        uColor: { value: new THREE.Color(colorHex) },
      },
      vertexShader: `
        attribute vec3 aSmoothNormal;
        uniform float uThickness;
        void main() {
          vec3 displaced = position + normalize(aSmoothNormal) * uThickness;
          gl_Position = projectionMatrix * modelViewMatrix * vec4(displaced, 1.0);
        }
      `,
      fragmentShader: `
        uniform vec3 uColor;
        void main() { gl_FragColor = vec4(uColor, 1.0); }
      `,
      side: THREE.BackSide,
      depthWrite: true,
    }));
  }
  return _outlineCache.get(key);
}

export function addOutline(mesh, thickness = 0.020, colorHex = INK_HEX) {
  if (!mesh.geometry.attributes.aSmoothNormal) addSmoothNormals(mesh.geometry);
  const out = new THREE.Mesh(mesh.geometry, getOutlineMaterial(thickness * 0.82, colorHex));
  out.renderOrder = -1;
  mesh.add(out);
  return out;
}

export function addCreaseLines(mesh, deg = 36, opacity = 0.65, colorHex = INK_HEX) {
  const line = new THREE.LineSegments(
    new THREE.EdgesGeometry(mesh.geometry, deg),
    new THREE.LineBasicMaterial({ color: colorHex, transparent: opacity < 1, opacity })
  );
  mesh.add(line);
  return line;
}

function makeToonRamp(stops) {
  const data = new Uint8Array(stops.length * 4);
  for (let i = 0; i < stops.length; i++) {
    const v = Math.round(stops[i] * 255);
    data[i * 4] = data[i * 4 + 1] = data[i * 4 + 2] = v;
    data[i * 4 + 3] = 255;
  }
  const tex = new THREE.DataTexture(data, stops.length, 1, THREE.RGBAFormat);
  tex.minFilter = tex.magFilter = THREE.NearestFilter;
  tex.generateMipmaps = false;
  tex.needsUpdate = true;
  return tex;
}
export const RAMP_2 = makeToonRamp([0.62, 1.0]);
export const RAMP_3 = makeToonRamp([0.56, 0.80, 1.0]);

export function toonMat(color, opts = {}) {
  return new THREE.MeshToonMaterial({
    color,
    gradientMap: opts.ramp || RAMP_2,
    map: opts.map || null,
    emissive: opts.emissive !== undefined ? new THREE.Color(opts.emissive) : new THREE.Color(0x000000),
    emissiveIntensity: opts.emissiveIntensity || 0,
    transparent: !!opts.transparent,
    opacity: opts.opacity !== undefined ? opts.opacity : 1.0,
    side: opts.side || THREE.FrontSide,
    depthWrite: opts.depthWrite !== undefined ? opts.depthWrite : !opts.transparent,
  });
}

export function makeRoundedBoxGeo(w, h, d, r = 0.16, bevel = 0.04) {
  const s = new THREE.Shape();
  const hw = w / 2 - r, hh = h / 2 - r;
  s.moveTo(-hw, -h / 2); s.lineTo(hw, -h / 2);
  s.quadraticCurveTo(w / 2, -h / 2, w / 2, -hh);
  s.lineTo(w / 2, hh); s.quadraticCurveTo(w / 2, h / 2, hw, h / 2);
  s.lineTo(-hw, h / 2); s.quadraticCurveTo(-w / 2, h / 2, -w / 2, hh);
  s.lineTo(-w / 2, -hh); s.quadraticCurveTo(-w / 2, -h / 2, -hw, -h / 2);
  const geo = new THREE.ExtrudeGeometry(s, {
    depth: d, bevelEnabled: bevel > 0, bevelThickness: bevel, bevelSize: bevel,
    bevelSegments: 2, curveSegments: 10,
  });
  geo.center();
  geo.computeVertexNormals();
  return geo;
}

// --- Rich Procedural Textures (makes every prop unmistakably recognizable!) ---
export function makeSoftGlowTexture(r = 247, g = 211, b = 62) {
  const c = document.createElement("canvas"); c.width = c.height = 256;
  const ctx = c.getContext("2d");
  const gr = ctx.createRadialGradient(128, 128, 14, 128, 128, 128);
  gr.addColorStop(0.0, `rgba(255,250,210,0.92)`);
  gr.addColorStop(0.45, `rgba(${r},${g},${b},0.48)`);
  gr.addColorStop(0.75, `rgba(${r},${g},${b},0.14)`);
  gr.addColorStop(1.0, `rgba(${r},${g},${b},0.0)`);
  ctx.fillStyle = gr; ctx.fillRect(0, 0, 256, 256);
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

export function makeSandTexture() {
  const c = document.createElement("canvas"); c.width = c.height = 512;
  const ctx = c.getContext("2d"); const rng = seededRand(42);
  ctx.fillStyle = "#FFFFFF"; ctx.fillRect(0, 0, 512, 512);
  for (let y = 0; y < 512; y += 44) {
    ctx.strokeStyle = "rgba(173,126,73,0.11)"; ctx.lineWidth = 7; ctx.beginPath();
    for (let x = 0; x <= 512; x += 24) {
      const yy = y + Math.sin((x / 512) * Math.PI * 4 + y * 0.04) * 3.5;
      if (x === 0) ctx.moveTo(x, yy); else ctx.lineTo(x, yy);
    }
    ctx.stroke();
  }
  for (let i = 0; i < 6000; i++) {
    ctx.fillStyle = rng() < 0.5 ? "rgba(160,115,65,0.14)" : "rgba(255,248,230,0.20)";
    ctx.beginPath(); ctx.arc(rng() * 512, rng() * 512, 0.7 + rng() * 1.5, 0, Math.PI * 2); ctx.fill();
  }
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.repeat.set(4, 4);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

export function makeSeaTexture() {
  const c = document.createElement("canvas"); c.width = c.height = 512;
  const ctx = c.getContext("2d"); const rng = seededRand(101);
  ctx.fillStyle = "#3BA6E2"; ctx.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 42; i++) {
    ctx.fillStyle = i % 3 === 0 ? "rgba(248,250,252,0.44)" : "rgba(145,214,244,0.34)";
    ctx.beginPath(); ctx.roundRect(rng() * 440, rng() * 490, 44 + rng() * 88, 7 + rng() * 6, 6); ctx.fill();
  }
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.repeat.set(4, 3);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

export function makeTowelTexture() {
  const c = document.createElement("canvas"); c.width = c.height = 512;
  const ctx = c.getContext("2d");
  for (let i = 0; i < 8; i++) {
    ctx.fillStyle = i % 2 === 0 ? "#F26C21" : "#FAF5EA";
    ctx.fillRect(i * 64, 0, 64, 512);
  }
  const rng = seededRand(77);
  for (let i = 0; i < 2500; i++) {
    ctx.fillStyle = rng() > 0.5 ? "rgba(255,255,255,0.12)" : "rgba(21,23,28,0.06)";
    ctx.fillRect(rng() * 512, rng() * 512, 2, 2);
  }
  ctx.fillStyle = "#D64F39"; ctx.fillRect(0, 0, 512, 22); ctx.fillRect(0, 490, 512, 22);
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

export function makeStudioGridTexture(bgHex = "#D9C29F", lineHex = "rgba(21,23,28,0.12)") {
  const c = document.createElement("canvas"); c.width = c.height = 512;
  const ctx = c.getContext("2d");
  ctx.fillStyle = bgHex; ctx.fillRect(0, 0, 512, 512);
  ctx.strokeStyle = lineHex; ctx.lineWidth = 4;
  for (let i = 0; i <= 512; i += 64) {
    ctx.beginPath(); ctx.moveTo(i, 0); ctx.lineTo(i, 512); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(0, i); ctx.lineTo(512, i); ctx.stroke();
  }
  // Subtle micro-speckle texture so studio floor feels matte & tactile
  const rng = seededRand(99);
  for (let i = 0; i < 2200; i++) {
    ctx.fillStyle = rng() > 0.5 ? "rgba(21,23,28,0.04)" : "rgba(255,255,255,0.08)";
    ctx.fillRect(rng() * 512, rng() * 512, 2, 2);
  }
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.repeat.set(8, 8);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

export function makePcbTexture() {
  const c = document.createElement("canvas"); c.width = 512; c.height = 1024;
  const ctx = c.getContext("2d");
  ctx.fillStyle = "#268C6D"; ctx.fillRect(0, 0, 512, 1024);
  // Crisp silkscreen zones & labels (no gibberish — clean geometric schematic lines!)
  ctx.strokeStyle = "rgba(248,250,252,0.35)"; ctx.lineWidth = 4;
  ctx.strokeRect(42, 60, 428, 890);
  ctx.strokeStyle = "#F4C323"; ctx.lineWidth = 11; ctx.lineCap = "round"; ctx.lineJoin = "round";
  const cx = 256, cy = 445;
  const routes = [
    [[cx - 80, cy - 40], [95, cy - 40], [95, 165]],
    [[cx - 80, cy + 10], [82, cy + 10], [82, 760], [150, 845]],
    [[cx + 80, cy - 40], [415, cy - 40], [415, 175]],
    [[cx + 80, cy + 10], [428, cy + 10], [428, 750], [350, 840]],
    [[cx - 42, cy - 85], [cx - 42, 130]], [[cx + 42, cy - 85], [cx + 42, 130]],
    [[cx - 42, cy + 85], [cx - 42, 860]], [[cx + 42, cy + 85], [cx + 42, 860]],
    [[cx - 80, cy - 75], [150, cy - 75], [150, 260]],
    [[cx + 80, cy - 75], [362, cy - 75], [362, 260]],
  ];
  for (const pts of routes) {
    ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]);
    for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]);
    ctx.stroke();
    ctx.fillStyle = "#F7D33E"; const e = pts[pts.length - 1];
    ctx.beginPath(); ctx.arc(e[0], e[1], 14, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = "#15171C"; ctx.beginPath(); ctx.arc(e[0], e[1], 5, 0, Math.PI * 2); ctx.fill();
  }
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

export function makeChipDieTexture() {
  // Crisp recognizable microprocessor die layout (cores, cache grids, pin-1 dot!)
  const c = document.createElement("canvas"); c.width = c.height = 256;
  const ctx = c.getContext("2d");
  ctx.fillStyle = "#1A365A"; ctx.fillRect(0, 0, 256, 256);
  ctx.strokeStyle = "#3F6B99"; ctx.lineWidth = 5; ctx.strokeRect(14, 14, 228, 228);
  // Subtle micro-bus lines
  ctx.strokeStyle = "rgba(244,195,35,0.45)"; ctx.lineWidth = 4;
  for (let i = 40; i <= 216; i += 24) {
    ctx.beginPath(); ctx.moveTo(i, 20); ctx.lineTo(i, 236); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(20, i); ctx.lineTo(236, i); ctx.stroke();
  }
  // Pin-1 dot in upper-left corner
  ctx.fillStyle = "#F7D33E"; ctx.beginPath(); ctx.arc(38, 38, 12, 0, Math.PI * 2); ctx.fill();
  // Darkened metallic inner frame around core
  ctx.fillStyle = "#2A4B75"; ctx.fillRect(62, 62, 132, 132);
  ctx.strokeStyle = "#15171C"; ctx.lineWidth = 6; ctx.strokeRect(62, 62, 132, 132);
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

export function makeTempGaugeTexture() {
  // Crisp industrial temperature dial shooting past 2,000°C!
  const c = document.createElement("canvas"); c.width = c.height = 256;
  const ctx = c.getContext("2d");
  ctx.fillStyle = "#F8FAFC"; ctx.beginPath(); ctx.arc(128, 128, 118, 0, Math.PI * 2); ctx.fill();
  ctx.lineWidth = 10; ctx.strokeStyle = "#15171C"; ctx.stroke();
  // Safe / warm / red danger arc
  ctx.lineWidth = 22;
  ctx.strokeStyle = "#6AB647"; ctx.beginPath(); ctx.arc(128, 128, 86, Math.PI * 0.78, Math.PI * 1.25); ctx.stroke();
  ctx.strokeStyle = "#F57C20"; ctx.beginPath(); ctx.arc(128, 128, 86, Math.PI * 1.25, Math.PI * 1.72); ctx.stroke();
  ctx.strokeStyle = "#D64F39"; ctx.beginPath(); ctx.arc(128, 128, 86, Math.PI * 1.72, Math.PI * 2.22); ctx.stroke();
  // Ticks
  ctx.strokeStyle = "#15171C"; ctx.lineWidth = 5;
  for (let i = 0; i <= 8; i++) {
    const a = Math.PI * 0.78 + (i / 8) * Math.PI * 1.44;
    ctx.beginPath(); ctx.moveTo(128 + Math.cos(a) * 68, 128 + Math.sin(a) * 68);
    ctx.lineTo(128 + Math.cos(a) * 98, 128 + Math.sin(a) * 98); ctx.stroke();
  }
  // Red needle pegged right in the danger zone!
  const na = Math.PI * 2.08;
  ctx.strokeStyle = "#D64F39"; ctx.lineWidth = 10; ctx.lineCap = "round";
  ctx.beginPath(); ctx.moveTo(128, 128); ctx.lineTo(128 + Math.cos(na) * 82, 128 + Math.sin(na) * 82); ctx.stroke();
  ctx.fillStyle = "#15171C"; ctx.beginPath(); ctx.arc(128, 128, 16, 0, Math.PI * 2); ctx.fill();
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

export function makeIngotLabelTexture(text = "98% Si", sub = "RAW") {
  const c = document.createElement("canvas"); c.width = 256; c.height = 128;
  const ctx = c.getContext("2d");
  ctx.fillStyle = "#BAC6D2"; ctx.fillRect(0, 0, 256, 128);
  ctx.strokeStyle = "#15171C"; ctx.lineWidth = 8; ctx.strokeRect(8, 8, 240, 112);
  ctx.fillStyle = "#15171C"; ctx.textAlign = "center"; ctx.textBaseline = "middle";
  ctx.font = '900 54px "Arial Rounded MT Bold", "Segoe UI Black", sans-serif';
  ctx.fillText(text, 128, 56);
  ctx.fillStyle = "#D64F39";
  ctx.font = '900 24px "Arial Rounded MT Bold", "Segoe UI Black", sans-serif';
  ctx.fillText(sub, 128, 98);
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

export function makeBatteryLabelTexture() {
  const c = document.createElement("canvas"); c.width = 256; c.height = 160;
  const ctx = c.getContext("2d");
  ctx.fillStyle = "#3E4854"; ctx.fillRect(0, 0, 256, 160);
  ctx.strokeStyle = "#6AB647"; ctx.lineWidth = 8; ctx.strokeRect(14, 14, 228, 132);
  // Crisp lightning bolt icon
  ctx.fillStyle = "#F7D33E"; ctx.beginPath();
  ctx.moveTo(136, 32); ctx.lineTo(100, 86); ctx.lineTo(126, 86); ctx.lineTo(116, 128); ctx.lineTo(156, 72); ctx.lineTo(130, 72); ctx.closePath();
  ctx.fill();
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

export function makeSkyTexture() {
  const c = document.createElement("canvas"); c.width = 64; c.height = 512;
  const ctx = c.getContext("2d");
  const g = ctx.createLinearGradient(0, 0, 0, 512);
  g.addColorStop(0.0, "#68AEDB"); g.addColorStop(0.5, "#8AC7E8"); g.addColorStop(1.0, "#CBE7F5");
  ctx.fillStyle = g; ctx.fillRect(0, 0, 64, 512);
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

export function makeWaferTexture() {
  const c = document.createElement("canvas"); c.width = c.height = 512;
  const ctx = c.getContext("2d");
  const g = ctx.createLinearGradient(0, 0, 512, 512);
  g.addColorStop(0.0, "#E4F2FB"); g.addColorStop(0.35, "#8EC8EA"); g.addColorStop(0.7, "#D6ECF8"); g.addColorStop(1.0, "#A9D3EC");
  ctx.fillStyle = g; ctx.fillRect(0, 0, 512, 512);
  // Crisp microchip die grid squares + tiny gold pads
  for (let y = 0; y < 512; y += 64) {
    for (let x = 0; x < 512; x += 64) {
      ctx.fillStyle = ((x + y) / 64) % 2 === 0 ? "rgba(38,140,109,0.28)" : "rgba(50,115,186,0.22)";
      ctx.fillRect(x + 4, y + 4, 56, 56);
    }
  }
  ctx.strokeStyle = "rgba(21,23,28,0.40)"; ctx.lineWidth = 4;
  for (let i = 0; i <= 512; i += 64) {
    ctx.beginPath(); ctx.moveTo(i, 0); ctx.lineTo(i, 512); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(0, i); ctx.lineTo(512, i); ctx.stroke();
  }
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

export function makeReticleTexture() {
  const c = document.createElement("canvas"); c.width = c.height = 256;
  const ctx = c.getContext("2d");
  ctx.fillStyle = "#1E2630"; ctx.fillRect(0, 0, 256, 256);
  ctx.strokeStyle = "#A855F7"; ctx.lineWidth = 10;
  for (let i = 28; i < 230; i += 36) {
    ctx.beginPath(); ctx.moveTo(i, 24); ctx.lineTo(i, 232); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(24, i); ctx.lineTo(232, i); ctx.stroke();
  }
  ctx.strokeStyle = "#E8D5FF"; ctx.lineWidth = 8; ctx.strokeRect(10, 10, 236, 236);
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

// --- 2D Hybrid Overlay Graphics (sleeker 52px callouts & 54px captions!) ---
export function drawStar5(ctx, cx, cy, outerR, innerR, rot = 0, fill = "#F7D33E") {
  ctx.save(); ctx.translate(cx, cy); ctx.rotate(rot);
  ctx.beginPath();
  for (let i = 0; i < 10; i++) {
    const r = i % 2 === 0 ? outerR : innerR;
    const a = (i * Math.PI) / 5 - Math.PI / 2;
    if (i === 0) ctx.moveTo(Math.cos(a) * r, Math.sin(a) * r);
    else ctx.lineTo(Math.cos(a) * r, Math.sin(a) * r);
  }
  ctx.closePath(); ctx.fillStyle = fill; ctx.fill();
  ctx.lineWidth = 4; ctx.strokeStyle = INK_CSS; ctx.lineJoin = "round"; ctx.stroke();
  ctx.restore();
}

export function drawCrossX(ctx, cx, cy, r = 38, scale = 1.0) {
  ctx.save(); ctx.translate(cx, cy); ctx.scale(scale, scale);
  ctx.lineCap = "round";
  ctx.strokeStyle = INK_CSS; ctx.lineWidth = 20;
  ctx.beginPath(); ctx.moveTo(-r, -r); ctx.lineTo(r, r); ctx.moveTo(r, -r); ctx.lineTo(-r, r); ctx.stroke();
  ctx.strokeStyle = "#D64F39"; ctx.lineWidth = 11;
  ctx.beginPath(); ctx.moveTo(-r, -r); ctx.lineTo(r, r); ctx.moveTo(r, -r); ctx.lineTo(-r, r); ctx.stroke();
  ctx.restore();
}

export function drawCallout(ctx, text, bx, by, tx, ty, colorHex, localT, holdDur) {
  if (localT < 0 || localT > holdDur) return;
  let sc = 1.0, alpha = 1.0;
  if (localT < 0.14) { sc = easeOutBack(localT / 0.14, 2.0); alpha = clamp(localT / 0.06); }
  else if (localT > holdDur - 0.12) { const k = clamp((holdDur - localT) / 0.12); sc = lerp(0.76, 1.0, k); alpha = k; }

  ctx.save(); ctx.globalAlpha = alpha;
  if (tx !== null && ty !== null) {
    const dx = tx - bx, dy = ty - by, len = Math.hypot(dx, dy);
    if (len > 55) {
      const ux = dx / len, uy = dy / len;
      const sx = bx + ux * 42, sy = by + uy * 32;
      const ex = tx - ux * 10, ey = ty - uy * 10;
      const lineP = clamp(localT / 0.12);
      const cx = lerp(sx, ex, lineP), cy = lerp(sy, ey, lineP);
      ctx.beginPath(); ctx.moveTo(sx, sy); ctx.lineTo(cx, cy);
      ctx.strokeStyle = INK_CSS; ctx.lineWidth = 9; ctx.lineCap = "round"; ctx.stroke();
      ctx.beginPath(); ctx.moveTo(sx, sy); ctx.lineTo(cx, cy);
      ctx.strokeStyle = "#F8FAFC"; ctx.lineWidth = 4; ctx.lineCap = "round"; ctx.stroke();
      if (lineP > 0.7) {
        ctx.beginPath(); ctx.arc(tx, ty, 9, 0, Math.PI * 2);
        ctx.fillStyle = colorHex; ctx.fill();
        ctx.lineWidth = 3.5; ctx.strokeStyle = INK_CSS; ctx.stroke();
      }
    }
  }
  ctx.translate(bx, by); ctx.scale(sc, sc);
  ctx.font = '900 52px "Arial Rounded MT Bold", "Segoe UI Black", "Trebuchet MS", sans-serif';
  ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.lineJoin = "round"; ctx.miterLimit = 2;
  ctx.fillStyle = "rgba(21,23,28,0.26)"; ctx.fillText(text, 4, 5);
  ctx.strokeStyle = INK_CSS; ctx.lineWidth = 12; ctx.strokeText(text, 0, 0);
  ctx.fillStyle = colorHex; ctx.fillText(text, 0, 0);
  ctx.restore();
}

export function drawCaption(ctx, text, localT) {
  if (!text) return;
  const sc = localT < 0.08 ? lerp(0.92, 1.0, easeOutBack(localT / 0.08, 1.5)) : 1.0;
  ctx.save(); ctx.translate(W / 2, H * 0.808); ctx.scale(sc, sc);
  ctx.font = '900 54px "Arial Rounded MT Bold", "Segoe UI Black", "Trebuchet MS", sans-serif';
  ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.lineJoin = "round";
  ctx.fillStyle = "rgba(17,19,23,0.40)"; ctx.fillText(text, 0, 5);
  ctx.strokeStyle = "#111317"; ctx.lineWidth = 12; ctx.strokeText(text, 0, 0);
  ctx.fillStyle = "#F8FAFC"; ctx.fillText(text, 0, 0);
  ctx.restore();
}

export function drawSpiralMotionLines(ctx, progress) {
  if (progress <= 0 || progress >= 1) return;
  ctx.save(); ctx.strokeStyle = "#F8FAFC"; ctx.lineWidth = 4; ctx.lineCap = "round";
  ctx.setLineDash([14, 12]); ctx.globalAlpha = 0.62 * Math.sin(progress * Math.PI);
  for (const side of [-1, 1]) {
    ctx.beginPath();
    for (let i = 0; i <= 22; i++) {
      const k = i / 22;
      const y = lerp(H * 0.65, H * 0.44, k);
      const x = W * 0.5 + Math.sin(k * Math.PI * 3.0 + progress * 8.0) * (88 - k * 42) * side;
      if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    }
    ctx.stroke();
  }
  ctx.restore();
}

export function drawLightningBolt(ctx, x, y, scale = 1, fill = "#F7D33E") {
  ctx.save(); ctx.translate(x, y); ctx.scale(scale, scale);
  ctx.beginPath();
  ctx.moveTo(6, -38); ctx.lineTo(-16, 4); ctx.lineTo(2, 4); ctx.lineTo(-10, 40); ctx.lineTo(20, -6); ctx.lineTo(2, -6);
  ctx.closePath();
  ctx.fillStyle = fill; ctx.fill(); ctx.lineWidth = 4.5; ctx.strokeStyle = INK_CSS; ctx.lineJoin = "round"; ctx.stroke();
  ctx.restore();
}
