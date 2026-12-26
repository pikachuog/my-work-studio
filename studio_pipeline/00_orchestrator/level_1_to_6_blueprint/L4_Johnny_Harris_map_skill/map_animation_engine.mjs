/**
 * Geopolitical 3D/2.5D Map Storytelling Three.js Engine
 * Target format: 1080x1920 (9:16 vertical), 24 fps or 30 fps
 *
 * Implements the map-only visual grammar observed across the 5 reference Shorts:
 *  - Tilted 3D map plane supporting satellite, parchment topo, or dark tactical night base
 *  - Vector country fill & glowing border stroke overlays (GeoJSON polygon extrusion/lines)
 *  - Elevated 3D parabolic flight/network Bezier arcs with progressive draw-on shader
 *  - Pulsing circular radar/target breach rings & dashed perimeter halos
 *  - Animated scale ruler bars (e.g. "4km") with tick end-caps
 *  - Exponential zoom-out & 3D pitch-tilt camera rig
 */

import * as THREE from 'three';

export const MAP_PALETTE = {
  nightOcean: 0x070b11,
  tacticalBlue: 0x0e2849,
  parchmentBase: 0xd3b787,
  parchmentOlive: 0xa7a886,
  natoBlue: 0x0d254d,
  russiaCrimson: 0x321412,
  ukraineYellow: 0xfacc15,
  chadGreen: 0x15803d,
  sudanRed: 0xb91c1c,
  breachRed: 0x98181a,
  borderCyan: 0x8ec5e8,
  neonCrane: 0x7cff4f,
  amberHighlight: 0xf59e0b,
};

export function easeInOutExpo(x) {
  const t = Math.max(0, Math.min(1, x));
  if (t === 0) return 0;
  if (t === 1) return 1;
  return t < 0.5 ? Math.pow(2, 20 * t - 10) / 2 : (2 - Math.pow(2, -20 * t + 10)) / 2;
}

/**
 * Computes the minimum camera Z distance required to fit a 2D map span
 * inside a vertical 9:16 PerspectiveCamera without horizontal or vertical clipping.
 * (At 35° vertical FOV and 9:16 aspect, horizontal FOV is only ~20.1°.)
 */
export function computeFitCameraZ(
  spanWidth,
  spanHeight,
  fovDeg = 35,
  aspect = 1080 / 1920,
  padding = 1.15
) {
  const halfV = THREE.MathUtils.degToRad(fovDeg * 0.5);
  const tanV = Math.tan(halfV);
  const tanH = tanV * aspect;
  const zForW = (spanWidth * padding * 0.5) / tanH;
  const zForH = (spanHeight * padding * 0.5) / tanV;
  return Math.max(zForW, zForH);
}

/**
 * Checks whether any vertex of a GeoJSON [lon, lat] ring falls inside a regional bounding box.
 */
export function inLonLatBounds(ring, { minLon = -180, maxLon = 180, minLat = -90, maxLat = 90 } = {}) {
  for (let i = 0; i < ring.length; i++) {
    const [lon, lat] = ring[i];
    if (lon >= minLon && lon <= maxLon && lat >= minLat && lat <= maxLat) return true;
  }
  return false;
}

/**
 * Safely traces a GeoJSON [lon, lat] ring onto a 2D canvas, breaking paths at
 * antimeridian jumps (|Δlon| > 90°) to prevent horizontal streak artifacts.
 */
export function traceGeoRing(ctx, ring, projectLonLatFn, toPxFn) {
  for (let i = 0; i < ring.length; i++) {
    const [lon, lat] = ring[i];
    const [mx, my] = projectLonLatFn(lon, lat);
    const [px, py] = toPxFn(mx, my);
    if (i === 0 || Math.abs(lon - ring[i - 1][0]) > 90) {
      ctx.moveTo(px, py);
    } else {
      ctx.lineTo(px, py);
    }
  }
  ctx.closePath();
}

/**
 * Projects a 3D world coordinate to 2D pixel coordinates on the HUD canvas.
 */
export function worldToScreen(camera, wx, wy, wz = 0.5, width = 1080, height = 1920) {
  const v = new THREE.Vector3(wx, wy, wz);
  v.project(camera);
  return [(v.x * 0.5 + 0.5) * width, (-v.y * 0.5 + 0.5) * height];
}

/**
 * Draws a black-boxed condensed uppercase label, clamped inside safe screen margins
 * so labels near the 9:16 edges never clip.
 */
export function drawBlackBoxLabel(
  ctx,
  text,
  sx,
  sy,
  { alpha = 1, fontSize = 34, bg = '#000000', fg = '#FFFFFF', canvasWidth = 1080, canvasHeight = 1920, margin = 18 } = {}
) {
  if (alpha <= 0.02) return;
  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.font = `900 ${fontSize}px "Arial Narrow", "Impact", "Segoe UI", sans-serif`;
  const w = ctx.measureText(text).width + 32;
  const h = fontSize + 14;
  const cx = Math.max(w / 2 + margin, Math.min(canvasWidth - w / 2 - margin, sx));
  const cy = Math.max(h / 2 + margin, Math.min(canvasHeight - h / 2 - margin, sy));
  ctx.shadowColor = 'rgba(0,0,0,0.45)';
  ctx.shadowBlur = 10;
  ctx.fillStyle = bg;
  ctx.fillRect(cx - w / 2, cy - h / 2, w, h);
  ctx.shadowBlur = 0;
  ctx.fillStyle = fg;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, cx, cy + 2);
  ctx.restore();
}

/**
 * Draws a horizontal scale ruler bar (e.g. "6,400 km") with tick end-caps,
 * clamping endpoints within safe margins so end-caps never clip off-screen.
 */
export function drawScaleRuler(
  ctx,
  p1,
  p2,
  labelText,
  progress = 1,
  alpha = 1,
  { canvasWidth = 1080, margin = 54 } = {}
) {
  if (alpha <= 0.02 || progress <= 0.01) return;
  const x1 = Math.max(margin, Math.min(canvasWidth - margin, p1[0]));
  const y1 = p1[1];
  const x2Target = Math.max(margin, Math.min(canvasWidth - margin, p2[0]));
  const x2 = x1 + (x2Target - x1) * progress;
  const y2 = y1 + (p2[1] - y1) * progress;

  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.strokeStyle = '#FFFFFF';
  ctx.fillStyle = '#FFFFFF';
  ctx.lineWidth = 7;
  ctx.shadowColor = 'rgba(0,0,0,0.75)';
  ctx.shadowBlur = 10;

  ctx.beginPath();
  ctx.moveTo(x1, y1);
  ctx.lineTo(x2, y2);
  ctx.moveTo(x1, y1 - 18);
  ctx.lineTo(x1, y1 + 18);
  ctx.moveTo(x2, y2 - 18);
  ctx.lineTo(x2, y2 + 18);
  ctx.stroke();

  if (progress > 0.35) {
    ctx.font = '900 44px "Arial Narrow", "Segoe UI", sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'bottom';
    ctx.fillText(labelText, (x1 + x2) / 2, Math.min(y1, y2) - 18);
  }
  ctx.restore();
}

/**
 * Creates a 1080x1920 3D map stage with perspective camera (FOV 35°) and subtle
 * directional lighting for elevated 3D arcs and markers.
 */
export function createMapStage(width = 1080, height = 1920, bgColor = MAP_PALETTE.nightOcean) {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(bgColor);

  const camera = new THREE.PerspectiveCamera(35, width / height, 0.1, 500);
  camera.position.set(0, -4, 14);
  camera.lookAt(0, 0, 0);

  const ambient = new THREE.AmbientLight(0xffffff, 0.9);
  scene.add(ambient);

  const sun = new THREE.DirectionalLight(0xfff6e5, 0.65);
  sun.position.set(8, 10, 15);
  scene.add(sun);

  return { scene, camera, ambient, sun };
}

/**
 * Creates the base map plane (satellite imagery, parchment topo, or dark ocean) at Z = 0.
 */
export function createMapBasePlane({ texture = null, color = MAP_PALETTE.nightOcean, width = 32, height = 32 } = {}) {
  const geo = new THREE.PlaneGeometry(width, height);
  const mat = texture
    ? new THREE.MeshBasicMaterial({ map: texture })
    : new THREE.MeshBasicMaterial({ color });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.position.z = 0;
  return mesh;
}

/**
 * Builds a filled vector country/region polygon with a crisp glowing border stroke.
 */
export function createCountryOverlay({
  points2D = [],
  fillColor = MAP_PALETTE.sudanRed,
  fillOpacity = 0.85,
  borderColor = 0xffffff,
  z = 0.05,
} = {}) {
  const group = new THREE.Group();
  group.position.z = z;

  if (points2D.length < 3) return group;

  const shape = new THREE.Shape(points2D.map(([x, y]) => new THREE.Vector2(x, y)));
  const fillMesh = new THREE.Mesh(
    new THREE.ShapeGeometry(shape),
    new THREE.MeshBasicMaterial({ color: fillColor, transparent: true, opacity: fillOpacity })
  );
  group.add(fillMesh);

  const borderPts = points2D.map(([x, y]) => new THREE.Vector3(x, y, 0.02));
  borderPts.push(borderPts[0].clone());
  const borderLine = new THREE.Line(
    new THREE.BufferGeometry().setFromPoints(borderPts),
    new THREE.LineBasicMaterial({ color: borderColor })
  );
  group.add(borderLine);

  return group;
}

/**
 * Builds an elevated 3D parabolic trajectory arc (flight path or network link)
 * with a `progress` uniform [0..1] for progressive draw-on animation.
 */
export function createTrajectoryArc({
  start = [0, 0],
  end = [4, 2],
  arcHeight = 1.4,
  color = 0xffffff,
  radius = 0.03,
} = {}) {
  const p0 = new THREE.Vector3(start[0], start[1], 0.08);
  const p2 = new THREE.Vector3(end[0], end[1], 0.08);
  const mid = p0.clone().lerp(p2, 0.5);
  mid.z += arcHeight;

  const curve = new THREE.QuadraticBezierCurve3(p0, mid, p2);
  const geo = new THREE.TubeGeometry(curve, 64, radius, 8, false);
  const mat = new THREE.ShaderMaterial({
    uniforms: {
      uColor: { value: new THREE.Color(color) },
      uProgress: { value: 1.0 },
    },
    vertexShader: `
      varying vec2 vUv;
      void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }
    `,
    fragmentShader: `
      uniform vec3 uColor;
      uniform float uProgress;
      varying vec2 vUv;
      void main() {
        if (vUv.x > uProgress) discard;
        float headGlow = smoothstep(uProgress - 0.12, uProgress, vUv.x);
        vec3 col = mix(uColor, vec3(1.0), headGlow * 0.5);
        gl_FragColor = vec4(col, 0.95);
      }
    `,
    transparent: true,
  });

  const mesh = new THREE.Mesh(geo, mat);
  mesh.userData = { curve, material: mat };
  return mesh;
}

/**
 * Creates a pulsing radar/target ring at a map coordinate (call `update(t)` each frame).
 */
export function createRadarPulseRing({ x = 0, y = 0, color = MAP_PALETTE.breachRed, maxRadius = 1.2, z = 0.15 } = {}) {
  const geo = new THREE.RingGeometry(0.45, 0.52, 48);
  const mat = new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0.85, side: THREE.DoubleSide });
  const ring = new THREE.Mesh(geo, mat);
  ring.position.set(x, y, z);

  ring.userData.update = (t) => {
    const phase = (t * 1.1) % 1.0;
    const s = 0.4 + phase * maxRadius;
    ring.scale.set(s, s, 1);
    mat.opacity = (1.0 - phase) * 0.85;
  };
  return ring;
}

/**
 * 3D Map Camera Rig supporting exponential zoom-outs, pitch tilts, and target tracking.
 */
export class MapCameraRig {
  constructor(camera) {
    this.camera = camera;
    this.keyframes = [];
  }

  setKeyframes(kfs) {
    this.keyframes = [...kfs].sort((a, b) => a.t - b.t);
  }

  update(t) {
    if (!this.keyframes.length) return;
    if (t <= this.keyframes[0].t) return this._apply(this.keyframes[0]);
    const last = this.keyframes[this.keyframes.length - 1];
    if (t >= last.t) return this._apply(last);

    for (let i = 0; i < this.keyframes.length - 1; i++) {
      const a = this.keyframes[i];
      const b = this.keyframes[i + 1];
      if (t >= a.t && t <= b.t) {
        const u = easeInOutExpo((t - a.t) / (b.t - a.t));
        const px = THREE.MathUtils.lerp(a.x ?? 0, b.x ?? 0, u);
        const py = THREE.MathUtils.lerp(a.y ?? -4, b.y ?? -4, u);
        const pz = THREE.MathUtils.lerp(a.z ?? 14, b.z ?? 14, u);
        const lx = THREE.MathUtils.lerp(a.lookX ?? 0, b.lookX ?? 0, u);
        const ly = THREE.MathUtils.lerp(a.lookY ?? 0, b.lookY ?? 0, u);
        this.camera.position.set(px, py, pz);
        this.camera.lookAt(lx, ly, 0);
        break;
      }
    }
  }

  _apply(kf) {
    this.camera.position.set(kf.x ?? 0, kf.y ?? -4, kf.z ?? 14);
    this.camera.lookAt(kf.lookX ?? 0, kf.lookY ?? 0, 0);
  }
}
