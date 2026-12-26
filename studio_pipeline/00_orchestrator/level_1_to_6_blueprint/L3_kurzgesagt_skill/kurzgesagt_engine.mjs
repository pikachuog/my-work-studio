/**
 * Kurzgesagt-Style Flat-Vector & Geometric-Gradient 2.5D Three.js Engine
 * Target format: 1080x1920 (9:16 vertical), 60 fps
 *
 * Implements the core visual grammar observed across the 5 reference Shorts
 * plus production-hardened helpers for HUD safe-zones, 3D-to-2D projection,
 * cel-shaded animated planets, and crisp 2D vector overlays:
 *  - Multi-stop vibrant gradient sky / deep-space backdrop shader
 *  - Twinkling procedural starfield & radial additive energy glows
 *  - Rounded, outline-free 2-tone cel-shaded Kurzgesagt bird rig (with crest & feet)
 *  - Shader-driven cel-shaded animated Earth (climate bands, polar caps, clouds)
 *  - Expanding additive shockwave rings
 *  - 3D-to-2D screen projection & 9:16 safe-zone constants (prevents HUD overlap)
 *  - Standardized 2D HUD helpers (pills, outlined titles, word-wrapped subtitles, vector arrows)
 *  - Smooth 60fps elastic/quintic camera rig (zooms, whip-pans, split-screen framing)
 */

import * as THREE from 'three';

export const KG_PALETTE = {
  deepSpace: 0x0f0253,
  voidPurple: 0x110320,
  skyMidBlue: 0x6fc2e6,
  cyanFloor: 0x0afcd7,
  electricBlue: 0x029cff,
  iceCyan: 0x72f1f4,
  birdMagenta: 0xf41c78,
  birdPurple: 0x610885,
  birdWingDark: 0x2d1896,
  birdBeakOrange: 0xff9800,
  neonGreen: 0x7cff4f,
  earthGreen: 0x4caf50,
  earthDarkGreen: 0x1b7a3d,
  amberGold: 0xf59e0b,
};

/**
 * 1080x1920 (9:16) vertical layout safe zones (in pixels from top-left).
 * Keep 3D hero subjects inside [heroTop, heroBottom] so they never collide
 * with top HUD pills/titles or bottom lower-third subtitles.
 */
export const KG_SAFE_ZONES = {
  width: 1080,
  height: 1920,
  hudTopMaxY: 420,
  heroTopY: 440,
  heroBottomY: 1520,
  subtitleMinY: 1540,
  subtitleBaseY: 1690,
};

export const KG_FONT_STACK = '"Montserrat", "Bahnschrift", "Segoe UI", "Arial Black", sans-serif';

export function easeOutQuint(x) {
  return 1 - Math.pow(1 - Math.max(0, Math.min(1, x)), 5);
}

export function easeOutBack(x, s = 1.70158) {
  const t = Math.max(0, Math.min(1, x)) - 1;
  return 1 + (s + 1) * t * t * t + s * t * t;
}

/**
 * Creates a 60fps 1080x1920 stage with clean unlit/cel-friendly lighting.
 */
export function createKurzgesagtStage(width = 1080, height = 1920) {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(32, width / height, 0.1, 200);
  camera.position.set(0, 0, 14);

  const ambient = new THREE.AmbientLight(0xffffff, 1.0);
  scene.add(ambient);

  return { scene, camera, ambient };
}

/**
 * Projects a 3D Object3D's world position into 2D canvas pixel coordinates.
 * Always use this for 2D overlays attached to 3D meshes (e.g. helmets, callouts)
 * instead of hardcoding 2D pixel coordinates.
 */
export function projectToScreen(object3D, camera, width = 1080, height = 1920) {
  object3D.updateMatrixWorld(true);
  const v = new THREE.Vector3();
  object3D.getWorldPosition(v);
  v.project(camera);
  return {
    x: (v.x * 0.5 + 0.5) * width,
    y: (-v.y * 0.5 + 0.5) * height,
    ndcZ: v.z,
  };
}

/**
 * Creates a smooth 3-stop vertical gradient backdrop (e.g. #110320 -> #6FC2E6 -> #0AFCD7).
 */
export function createGradientSky(
  topColor = KG_PALETTE.voidPurple,
  midColor = KG_PALETTE.skyMidBlue,
  botColor = KG_PALETTE.cyanFloor,
  z = -10
) {
  const geo = new THREE.PlaneGeometry(40, 60);
  const mat = new THREE.ShaderMaterial({
    uniforms: {
      uTop: { value: new THREE.Color(topColor) },
      uMid: { value: new THREE.Color(midColor) },
      uBot: { value: new THREE.Color(botColor) },
    },
    vertexShader: `
      varying vec2 vUv;
      void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }
    `,
    fragmentShader: `
      uniform vec3 uTop;
      uniform vec3 uMid;
      uniform vec3 uBot;
      varying vec2 vUv;
      void main() {
        vec3 col = vUv.y > 0.5
          ? mix(uMid, uTop, (vUv.y - 0.5) * 2.0)
          : mix(uBot, uMid, vUv.y * 2.0);
        gl_FragColor = vec4(col, 1.0);
      }
    `,
    depthWrite: false,
  });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.position.z = z;
  return mesh;
}

/**
 * Builds an iconic outline-free, 2-tone flat-vector Kurzgesagt bird rig
 * complete with teardrop head crest, oversized eyes, and rounded feet.
 */
export function createKurzgesagtBird({
  headColor = KG_PALETTE.birdMagenta,
  bodyColor = KG_PALETTE.birdPurple,
  wingColor = KG_PALETTE.birdWingDark,
  beakColor = KG_PALETTE.birdBeakOrange,
} = {}) {
  const root = new THREE.Group();

  const body = new THREE.Mesh(
    new THREE.CapsuleGeometry(0.55, 0.55, 8, 24),
    new THREE.MeshBasicMaterial({ color: bodyColor })
  );
  body.position.y = 0.85;
  root.add(body);

  const head = new THREE.Mesh(
    new THREE.SphereGeometry(0.68, 32, 32),
    new THREE.MeshBasicMaterial({ color: headColor })
  );
  head.scale.set(1.08, 0.96, 0.8);
  head.position.set(0, 1.65, 0.05);
  root.add(head);

  // Expressive oversized white eyes
  const eyeGeo = new THREE.CircleGeometry(0.22, 24);
  const eyeMat = new THREE.MeshBasicMaterial({ color: 0xffffff });
  const leftEye = new THREE.Mesh(eyeGeo, eyeMat);
  leftEye.position.set(-0.24, 1.72, 0.6);
  const rightEye = new THREE.Mesh(eyeGeo, eyeMat);
  rightEye.position.set(0.24, 1.66, 0.6);
  root.add(leftEye, rightEye);

  // Teardrop head crest
  const crest = new THREE.Mesh(
    new THREE.CapsuleGeometry(0.14, 0.36, 6, 16),
    new THREE.MeshBasicMaterial({ color: headColor })
  );
  crest.position.set(0.62, 1.98, -0.05);
  crest.rotation.z = -1.15;
  root.add(crest);

  // Rounded orange beak
  const beak = new THREE.Mesh(
    new THREE.CapsuleGeometry(0.13, 0.14, 6, 16),
    new THREE.MeshBasicMaterial({ color: beakColor })
  );
  beak.rotation.z = 0.25;
  beak.position.set(-0.08, 1.54, 0.66);
  root.add(beak);

  // Left & right wings for gesture animation
  const wingGeo = new THREE.CapsuleGeometry(0.16, 0.48, 6, 16);
  const leftWing = new THREE.Mesh(wingGeo, new THREE.MeshBasicMaterial({ color: wingColor }));
  leftWing.position.set(-0.62, 0.95, 0.1);
  leftWing.rotation.z = 0.6;

  const rightWing = new THREE.Mesh(wingGeo, new THREE.MeshBasicMaterial({ color: 0x4b2be0 }));
  rightWing.position.set(0.62, 0.85, -0.05);
  rightWing.rotation.z = -0.5;
  root.add(leftWing, rightWing);

  // Orange legs + rounded feet
  const legGeo = new THREE.CapsuleGeometry(0.08, 0.36, 6, 12);
  const legMat = new THREE.MeshBasicMaterial({ color: beakColor });
  const leftLeg = new THREE.Mesh(legGeo, legMat);
  leftLeg.position.set(-0.22, 0.28, 0);
  const rightLeg = new THREE.Mesh(legGeo, legMat);
  rightLeg.position.set(0.22, 0.28, 0);

  const footGeo = new THREE.CapsuleGeometry(0.085, 0.22, 6, 12);
  const leftFoot = new THREE.Mesh(footGeo, legMat);
  leftFoot.rotation.z = Math.PI / 2;
  leftFoot.position.set(-0.28, 0.08, 0.04);
  const rightFoot = new THREE.Mesh(footGeo, legMat);
  rightFoot.rotation.z = Math.PI / 2;
  rightFoot.position.set(0.28, 0.08, 0.04);
  root.add(leftLeg, rightLeg, leftFoot, rightFoot);

  root.userData = { head, body, crest, leftEye, rightEye, beak, leftWing, rightWing, leftLeg, rightLeg };
  return root;
}

/**
 * Creates a twinkling deep-space starfield with 4-point diamond stars & soft dots.
 */
export function createStarfield(count = 140, spreadX = 16, spreadY = 26, z = -6) {
  const group = new THREE.Group();
  group.position.z = z;
  const stars = [];
  for (let i = 0; i < count; i++) {
    const isDiamond = i % 5 === 0;
    const r = isDiamond ? 0.07 + (i % 4) * 0.025 : 0.03 + (i % 3) * 0.02;
    const geo = isDiamond ? new THREE.CircleGeometry(r, 4) : new THREE.CircleGeometry(r, 12);
    const color = i % 7 === 0 ? KG_PALETTE.iceCyan : i % 11 === 0 ? KG_PALETTE.birdMagenta : 0xffffff;
    const mat = new THREE.MeshBasicMaterial({
      color,
      transparent: true,
      opacity: 0.35 + ((i * 37) % 65) / 100,
    });
    const mesh = new THREE.Mesh(geo, mat);
    mesh.position.set(
      (((i * 73) % 1000) / 1000 - 0.5) * spreadX,
      (((i * 197) % 1000) / 1000 - 0.5) * spreadY,
      ((i % 5) - 2) * 0.1
    );
    mesh.userData = { baseOpacity: mat.opacity, phase: i * 0.7, speed: 1.5 + (i % 4) * 0.6 };
    stars.push(mesh);
    group.add(mesh);
  }
  group.userData.update = (t) => {
    for (const s of stars) {
      s.material.opacity = s.userData.baseOpacity * (0.55 + 0.45 * Math.sin(t * s.userData.speed + s.userData.phase));
    }
  };
  return group;
}

/**
 * Builds a stylized cel-shaded planet with soft atmospheric halo.
 */
export function createCelPlanet(radius = 1.6, z = 0) {
  const group = new THREE.Group();
  group.position.z = z;

  const halo = new THREE.Mesh(
    new THREE.CircleGeometry(radius * 1.18, 64),
    new THREE.MeshBasicMaterial({ color: KG_PALETTE.iceCyan, transparent: true, opacity: 0.22 })
  );
  halo.position.z = -0.1;
  group.add(halo);

  const ocean = new THREE.Mesh(
    new THREE.CircleGeometry(radius, 64),
    new THREE.MeshBasicMaterial({ color: KG_PALETTE.electricBlue })
  );
  group.add(ocean);

  return group;
}

/**
 * Creates a cel-shaded 2D/2.5D Earth with shader-driven rotating continents,
 * climate bands (normal vs reversed Green-Sahara / Desert-Amazon), polar caps, and clouds.
 */
export function createAnimatedEarth(radius = 2.1, z = 0) {
  const group = new THREE.Group();
  group.position.z = z;

  const halo = new THREE.Mesh(
    new THREE.CircleGeometry(radius * 1.22, 64),
    new THREE.MeshBasicMaterial({ color: KG_PALETTE.iceCyan, transparent: true, opacity: 0.2 })
  );
  halo.position.z = -0.1;
  group.add(halo);

  const earthMat = new THREE.ShaderMaterial({
    uniforms: {
      uSpin: { value: 0.0 },
      uReverseClimate: { value: 0.0 },
      uSunAngle: { value: -0.6 },
    },
    vertexShader: `
      varying vec2 vUv;
      void main() {
        vUv = uv;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }
    `,
    fragmentShader: `
      uniform float uSpin;
      uniform float uReverseClimate;
      uniform float uSunAngle;
      varying vec2 vUv;

      float hash(vec2 p) {
        return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
      }
      float noise(vec2 p) {
        vec2 i = floor(p);
        vec2 f = fract(p);
        f = f * f * (3.0 - 2.0 * f);
        float a = hash(i);
        float b = hash(i + vec2(1.0, 0.0));
        float c = hash(i + vec2(0.0, 1.0));
        float d = hash(i + vec2(1.0, 1.0));
        return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
      }
      float fbm(vec2 p) {
        float v = 0.0;
        v += 0.5 * noise(p); p *= 2.02;
        v += 0.25 * noise(p); p *= 2.03;
        v += 0.125 * noise(p);
        return v;
      }

      void main() {
        vec2 p = vUv * 2.0 - 1.0;
        float r2 = dot(p, p);
        if (r2 > 1.0) discard;

        float z = sqrt(1.0 - r2);
        float lon = atan(p.x, z) + uSpin;
        float lat = asin(clamp(p.y, -1.0, 1.0));

        vec2 coord = vec2(lon * 1.3, lat * 2.1);
        float n = fbm(coord + vec2(1.4, 2.3));
        float land = step(0.47, n);

        vec3 oceanLight = vec3(0.008, 0.612, 1.0);
        vec3 oceanDeep  = vec3(0.0, 0.42, 0.85);
        vec3 oceanCol = mix(oceanDeep, oceanLight, smoothstep(-0.3, 0.5, p.y));

        float isAmericas = smoothstep(0.1, 0.5, sin(lon - 0.8));
        vec3 lushGreen = vec3(0.298, 0.686, 0.314);
        vec3 darkGreen = vec3(0.106, 0.478, 0.239);
        vec3 desertAmber = vec3(0.961, 0.620, 0.043);
        vec3 neonGreen = vec3(0.486, 1.0, 0.310);

        vec3 normalLand = mix(darkGreen, lushGreen, step(0.1, sin(lat * 6.0)));
        float saharaMask = smoothstep(0.1, 0.45, lat) * (1.0 - isAmericas);
        normalLand = mix(normalLand, desertAmber, saharaMask * 0.85);

        vec3 revLand = mix(lushGreen, neonGreen, 0.35);
        revLand = mix(revLand, desertAmber, isAmericas * 0.9);
        float europeIce = smoothstep(0.72, 0.98, lat) * (1.0 - isAmericas);
        revLand = mix(revLand, vec3(0.447, 0.945, 0.957), europeIce);

        vec3 landCol = mix(normalLand, revLand, uReverseClimate);
        vec3 col = mix(oceanCol, landCol, land);

        float iceCap = step(0.84, abs(p.y) + 0.04 * sin(lon * 5.0));
        col = mix(col, vec3(0.82, 0.95, 1.0), iceCap);

        float cl = fbm(vec2(lon * 1.8 - uSpin * 0.35, lat * 3.2) + vec2(5.2, 1.7));
        float cloudMask = step(0.61, cl);
        col = mix(col, vec3(1.0), cloudMask * 0.88);

        vec3 norm = vec3(p.x, p.y, z);
        vec3 sunDir = normalize(vec3(cos(uSunAngle), 0.25, sin(uSunAngle)));
        float ndl = dot(norm, sunDir);
        float shade = step(-0.08, ndl);
        col *= mix(0.42, 1.0, shade);

        float rim = smoothstep(0.75, 0.98, 1.0 - z) * shade;
        col += vec3(0.15, 0.45, 0.55) * rim;

        gl_FragColor = vec4(col, 1.0);
      }
    `,
    transparent: true,
  });

  const sphere = new THREE.Mesh(new THREE.CircleGeometry(radius, 96), earthMat);
  group.add(sphere);
  group.userData = { earthMat, halo, sphere };
  return group;
}

/**
 * Builds a glowing radial energy/singularity orb with additive outer halo.
 */
export function createRadialGlow(radius = 1.0, coreColor = 0xffffff, glowColor = KG_PALETTE.birdMagenta, z = 0) {
  const group = new THREE.Group();
  group.position.z = z;

  const glowMat = new THREE.ShaderMaterial({
    uniforms: { uColor: { value: new THREE.Color(glowColor) } },
    vertexShader: `varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
    fragmentShader: `
      uniform vec3 uColor;
      varying vec2 vUv;
      void main() {
        float d = length(vUv - 0.5) * 2.0;
        float a = pow(max(0.0, 1.0 - d), 2.6);
        gl_FragColor = vec4(uColor, a);
      }
    `,
    transparent: true,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
  });
  const glow = new THREE.Mesh(new THREE.PlaneGeometry(radius * 4, radius * 4), glowMat);
  const core = new THREE.Mesh(
    new THREE.CircleGeometry(radius * 0.45, 48),
    new THREE.MeshBasicMaterial({ color: coreColor })
  );
  core.position.z = 0.02;
  group.add(glow, core);
  return group;
}

/**
 * Creates an expanding additive shockwave ring for impacts & transitions.
 */
export function createShockwaveRing(color = KG_PALETTE.birdMagenta, z = 1.5) {
  const mat = new THREE.MeshBasicMaterial({
    color,
    transparent: true,
    opacity: 0.0,
    blending: THREE.AdditiveBlending,
    side: THREE.DoubleSide,
    depthWrite: false,
  });
  const mesh = new THREE.Mesh(new THREE.RingGeometry(0.85, 1.0, 64), mat);
  mesh.position.z = z;
  mesh.visible = false;
  mesh.userData.trigger = (progress) => {
    if (progress <= 0 || progress >= 1) {
      mesh.visible = false;
      return;
    }
    mesh.visible = true;
    const s = 0.5 + easeOutQuint(progress) * 5.5;
    mesh.scale.set(s, s, 1);
    mat.opacity = (1 - progress) * 0.85;
  };
  return mesh;
}

// ============================================================================
// 2D HUD & VECTOR OVERLAY HELPERS (for 1080x1920 CanvasRenderingContext2D)
// ============================================================================

export function roundRectPath(ctx, x, y, w, h, r) {
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.lineTo(x + w - r, y);
  ctx.quadraticCurveTo(x + w, y, x + w, y + r);
  ctx.lineTo(x + w, y + h - r);
  ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  ctx.lineTo(x + r, y + h);
  ctx.quadraticCurveTo(x, y + h, x, y + h - r);
  ctx.lineTo(x, y + r);
  ctx.quadraticCurveTo(x, y, x + r, y);
  ctx.closePath();
}

export function drawOutlinedTitle(ctx, lines, yStart, lineHeight, fontSize, glowColor = '#72F1F4', width = 1080) {
  ctx.save();
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.font = `900 ${fontSize}px ${KG_FONT_STACK}`;
  ctx.lineJoin = 'round';
  lines.forEach((line, idx) => {
    const y = yStart + idx * lineHeight;
    ctx.shadowColor = glowColor;
    ctx.shadowBlur = 24;
    ctx.strokeStyle = '#FFFFFF';
    ctx.lineWidth = 20;
    ctx.strokeText(line, width / 2, y);
    ctx.shadowBlur = 0;
    ctx.fillStyle = '#0F0253';
    ctx.fillText(line, width / 2, y);
  });
  ctx.restore();
}

export function drawPill(ctx, x, y, w, h, text, bg1, bg2, scale = 1, fontSize = 36) {
  if (scale <= 0.01) return;
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(scale, scale);

  const r = h / 2;
  ctx.fillStyle = 'rgba(0, 0, 0, 0.35)';
  roundRectPath(ctx, -w / 2 + 6, -h / 2 + 10, w, h, r);
  ctx.fill();

  const grad = ctx.createLinearGradient(-w / 2, 0, w / 2, 0);
  grad.addColorStop(0, bg1);
  grad.addColorStop(1, bg2);
  ctx.fillStyle = grad;
  roundRectPath(ctx, -w / 2, -h / 2, w, h, r);
  ctx.fill();

  ctx.fillStyle = 'rgba(255, 255, 255, 0.18)';
  roundRectPath(ctx, -w / 2 + 10, -h / 2 + 5, w - 20, h * 0.34, r * 0.6);
  ctx.fill();

  ctx.fillStyle = '#FFFFFF';
  ctx.font = `900 ${fontSize}px ${KG_FONT_STACK}`;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, 0, 2);
  ctx.restore();
}

export function drawSubtitle(ctx, text, width = 1080, height = 1920) {
  if (!text) return;
  ctx.save();
  ctx.font = `800 40px ${KG_FONT_STACK}`;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.lineJoin = 'round';

  const words = text.split(' ');
  const lines = [];
  let cur = '';
  for (const w of words) {
    const test = cur ? `${cur} ${w}` : w;
    if (ctx.measureText(test).width > width - 200) {
      lines.push(cur);
      cur = w;
    } else {
      cur = test;
    }
  }
  if (cur) lines.push(cur);

  const baseY = height - 230 - (lines.length - 1) * 28;
  lines.forEach((line, i) => {
    const y = baseY + i * 54;
    ctx.strokeStyle = '#000000';
    ctx.lineWidth = 12;
    ctx.strokeText(line, width / 2, y);
    ctx.fillStyle = '#FFFFFF';
    ctx.fillText(line, width / 2, y);
  });
  ctx.restore();
}

export function drawCurvedArrow(ctx, cx, cy, radius, startA, endA, color, lineWidth = 14, ccw = false) {
  ctx.save();
  ctx.strokeStyle = color;
  ctx.fillStyle = color;
  ctx.lineWidth = lineWidth;
  ctx.lineCap = 'round';
  ctx.beginPath();
  ctx.arc(cx, cy, radius, startA, endA, ccw);
  ctx.stroke();

  const ex = cx + Math.cos(endA) * radius;
  const ey = cy + Math.sin(endA) * radius;
  const tangent = ccw ? endA - Math.PI / 2 : endA + Math.PI / 2;
  const headLen = lineWidth * 2.1;
  ctx.beginPath();
  ctx.moveTo(ex + Math.cos(tangent) * headLen * 0.6, ey + Math.sin(tangent) * headLen * 0.6);
  ctx.lineTo(ex + Math.cos(tangent + 2.4) * headLen, ey + Math.sin(tangent + 2.4) * headLen);
  ctx.lineTo(ex + Math.cos(tangent - 2.4) * headLen, ey + Math.sin(tangent - 2.4) * headLen);
  ctx.closePath();
  ctx.fill();
  ctx.restore();
}

export function drawStraightArrow(ctx, x1, y1, x2, y2, color, width = 14) {
  const dx = x2 - x1;
  const dy = y2 - y1;
  const ang = Math.atan2(dy, dx);
  const len = Math.hypot(dx, dy);
  if (len < 10) return;

  ctx.save();
  ctx.translate(x1, y1);
  ctx.rotate(ang);
  ctx.fillStyle = color;
  const shaftLen = Math.max(0, len - width * 1.8);
  roundRectPath(ctx, 0, -width / 2, shaftLen + 4, width, width / 2);
  ctx.fill();
  ctx.beginPath();
  ctx.moveTo(len, 0);
  ctx.lineTo(shaftLen - 4, -width * 1.35);
  ctx.lineTo(shaftLen - 4, width * 1.35);
  ctx.closePath();
  ctx.fill();
  ctx.restore();
}

export function drawGlassBubble(ctx, x, y, radius = 128, strokeColor = '#72F1F4') {
  ctx.save();
  ctx.strokeStyle = strokeColor;
  ctx.lineWidth = 8;
  ctx.fillStyle = 'rgba(114, 241, 244, 0.14)';
  ctx.beginPath();
  ctx.arc(x, y, radius, 0, Math.PI * 2);
  ctx.fill();
  ctx.stroke();

  ctx.strokeStyle = 'rgba(255, 255, 255, 0.28)';
  ctx.lineWidth = Math.max(10, radius * 0.14);
  ctx.lineCap = 'round';
  ctx.beginPath();
  ctx.arc(x, y, radius * 0.76, -2.5, -1.7);
  ctx.stroke();
  ctx.restore();
}

/**
 * Smooth 60fps camera rig with quintic easing for zooms and whip-pans.
 */
export class KurzgesagtCameraRig {
  constructor(camera) {
    this.camera = camera;
    this.keyframes = [];
  }

  setKeyframes(kfs) {
    this.keyframes = [...kfs].sort((a, b) => a.t - b.t);
  }

  update(t) {
    if (!this.keyframes.length) return;
    if (t <= this.keyframes[0].t) {
      this._apply(this.keyframes[0]);
      return;
    }
    const last = this.keyframes[this.keyframes.length - 1];
    if (t >= last.t) {
      this._apply(last);
      return;
    }
    for (let i = 0; i < this.keyframes.length - 1; i++) {
      const a = this.keyframes[i];
      const b = this.keyframes[i + 1];
      if (t >= a.t && t <= b.t) {
        const u = easeOutQuint((t - a.t) / (b.t - a.t));
        this.camera.position.set(
          THREE.MathUtils.lerp(a.x ?? 0, b.x ?? 0, u),
          THREE.MathUtils.lerp(a.y ?? 0, b.y ?? 0, u),
          THREE.MathUtils.lerp(a.z ?? 14, b.z ?? 14, u)
        );
        break;
      }
    }
  }

  _apply(kf) {
    this.camera.position.set(kf.x ?? 0, kf.y ?? 0, kf.z ?? 14);
  }
}
