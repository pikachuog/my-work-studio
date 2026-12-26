/**
 * Vox-Collage & Documentary Corkboard 2.5D Three.js Engine
 * Target format: 1080x1920 (9:16 vertical), 24fps or 30fps
 *
 * Implements the shared visual grammar observed across the 5 reference Shorts:
 *  - Procedural warm newsprint / parchment backdrop with subtle vignette
 *  - Z-layered 2.5D cutouts with white die-cut borders & soft cast drop shadows
 *  - Halftone / desaturated archival photo shader
 *  - Geometric coral-red / sage-green accent shapes
 *  - 3D pushpins connected by taut crimson yarn splines
 *  - Masking tape corners & crimson ink stamp badges
 *  - Stepped stop-motion time quantization + spring-eased 2.5D camera rig
 */

import * as THREE from 'three';

export const PALETTE = {
  newsprint: 0xddcfbc,
  parchment: 0xbdae99,
  voxPaper: 0xe7e2df,
  crimsonInk: 0xae2923,
  voxCoral: 0xd1322b,
  softCoral: 0xe88b80,
  sageGreen: 0xa9d48d,
  limeSubtitle: 0xa0fb00,
  charcoalInk: 0x141414,
  tapeBeige: 0xe6dcc5,
};

export const SAFE_BOUNDS = {
  // At FOV=30°, aspect=9:16, z=12: visible X is [-1.80, +1.80], Y is [-3.21, +3.21].
  // Reserve Y < -2.10 for lower-third karaoke captions and keep 0.25u edge margins.
  minX: -1.45,
  maxX: 1.45,
  minY: -1.85,
  maxY: 2.65,
  captionTopY: -2.10,
  minCameraZ: 11.4,
};

/**
 * Computes visible world-space half-width and half-height at a given Z plane.
 */
export function getVisibleBounds(camera, zPlane = 0) {
  const dist = Math.max(0.1, camera.position.z - zPlane);
  const halfH = dist * Math.tan(THREE.MathUtils.degToRad(camera.fov * 0.5));
  const halfW = halfH * camera.aspect;
  return {
    minX: camera.position.x - halfW,
    maxX: camera.position.x + halfW,
    minY: camera.position.y - halfH,
    maxY: camera.position.y + halfH,
    halfW,
    halfH,
  };
}

/**
 * Quantizes continuous time `t` to a stepped stop-motion cadence (e.g. 12fps or 24fps)
 * for authentic tactile paper-cutout motion.
 */
export function quantizeTime(t, stepFps = 24) {
  return Math.floor(t * stepFps) / stepFps;
}

/**
 * Critically-damped / overshoot spring easing for paper-card slams and pop-ins.
 */
export function easeOutBack(x, overshoot = 1.70158) {
  const c3 = overshoot + 1;
  return 1 + c3 * Math.pow(x - 1, 3) + overshoot * Math.pow(x - 1, 2);
}

export function clamp01(v) {
  return Math.max(0, Math.min(1, v));
}

/**
 * Creates a Three.js scene, 2.5D perspective camera (FOV 30°), and top-left directional
 * key light configured for crisp paper-layer drop shadows.
 */
export function createCollageStage(width = 1080, height = 1920, { shadows = false } = {}) {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(PALETTE.voxPaper);

  const camera = new THREE.PerspectiveCamera(30, width / height, 0.1, 100);
  camera.position.set(0, 0, 12);

  const ambient = new THREE.AmbientLight(0xfff8ee, 0.85);
  scene.add(ambient);

  const keyLight = new THREE.DirectionalLight(0xfff5e4, 0.75);
  keyLight.position.set(-4, 6, 8);
  keyLight.castShadow = shadows;
  if (shadows) {
    keyLight.shadow.mapSize.set(1024, 1024);
    keyLight.shadow.bias = -0.0005;
  }
  scene.add(keyLight);

  return { scene, camera, ambient, keyLight };
}

/**
 * Builds the procedural paper-grain backdrop plane at Z = 0.
 */
export function createPaperBackdrop(baseColor = PALETTE.voxPaper, grainStrength = 0.045) {
  const geo = new THREE.PlaneGeometry(24, 36);
  const mat = new THREE.ShaderMaterial({
    uniforms: {
      uColor: { value: new THREE.Color(baseColor) },
      uGrain: { value: grainStrength },
    },
    vertexShader: `
      varying vec2 vUv;
      void main() {
        vUv = uv;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }
    `,
    fragmentShader: `
      uniform vec3 uColor;
      uniform float uGrain;
      varying vec2 vUv;
      float hash(vec2 p) {
        return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
      }
      void main() {
        float n = (hash(vUv * 600.0) - 0.5) * uGrain;
        float vig = smoothstep(0.95, 0.25, length(vUv - 0.5));
        vec3 col = uColor * (0.92 + 0.08 * vig) + n;
        gl_FragColor = vec4(col, 1.0);
      }
    `,
  });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.position.z = 0;
  mesh.receiveShadow = true;
  return mesh;
}

/**
 * Builds a flat geometric accent shape (circle or triangle) at Z = 0.05 behind hero cutouts.
 */
export function createGeoAccent({ shape = 'circle', radius = 1.4, color = PALETTE.softCoral, z = 0.05 }) {
  const geo =
    shape === 'triangle'
      ? new THREE.CircleGeometry(radius, 3)
      : new THREE.CircleGeometry(radius, 64);
  const mat = new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0.92 });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.position.z = z;
  return mesh;
}

/**
 * Builds a 2.5D cutout layer with an optional white die-cut border and soft drop shadow.
 */
export function createCutoutLayer({
  texture,
  width = 3.0,
  height = 3.0,
  z = 0.25,
  borderSize = 0.08,
  shadowOffset = { x: 0.07, y: -0.09 },
  shadowShape = 'rect', // 'rect' | 'circle' | 'none'
  halftone = false,
}) {
  const group = new THREE.Group();
  group.position.z = z;

  if (borderSize > 0) {
    const borderGeo = new THREE.PlaneGeometry(width + borderSize * 2, height + borderSize * 2);
    const borderMat = new THREE.MeshBasicMaterial({ color: 0xfaf7f2 });
    const border = new THREE.Mesh(borderGeo, borderMat);
    border.position.z = -0.005;
    group.add(border);
  }

  if (shadowShape !== 'none') {
    const shadowGeo =
      shadowShape === 'circle'
        ? new THREE.CircleGeometry(Math.min(width, height) * 0.5 + borderSize, 48)
        : new THREE.PlaneGeometry(width + borderSize * 2, height + borderSize * 2);
    const shadowMat = new THREE.MeshBasicMaterial({
      color: 0x000000,
      transparent: true,
      opacity: 0.18,
    });
    const shadow = new THREE.Mesh(shadowGeo, shadowMat);
    shadow.position.set(shadowOffset.x, shadowOffset.y, -0.02);
    group.add(shadow);
  }

  const cardGeo = new THREE.PlaneGeometry(width, height);
  const cardMat = halftone
    ? new THREE.ShaderMaterial({
        uniforms: { uMap: { value: texture }, uDotScale: { value: 90.0 } },
        vertexShader: `
          varying vec2 vUv;
          void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }
        `,
        fragmentShader: `
          uniform sampler2D uMap;
          uniform float uDotScale;
          varying vec2 vUv;
          void main() {
            vec4 tex = texture2D(uMap, vUv);
            if (tex.a < 0.1) discard;
            float lum = dot(tex.rgb, vec3(0.299, 0.587, 0.114));
            vec2 grid = fract(vUv * uDotScale) - 0.5;
            float dotMask = step(length(grid), (1.0 - lum) * 0.55);
            vec3 ink = mix(vec3(0.92, 0.90, 0.87), vec3(0.08, 0.08, 0.08), dotMask * 0.65 + (1.0 - lum) * 0.35);
            gl_FragColor = vec4(ink, tex.a);
          }
        `,
        transparent: true,
      })
    : new THREE.MeshStandardMaterial({ map: texture, transparent: true, roughness: 0.85 });

  const card = new THREE.Mesh(cardGeo, cardMat);
  group.add(card);
  return group;
}

/**
 * Builds a crisp transparent overlay plane at Z = 0.80 for kinetic headlines and stamps.
 */
export function createOverlayPlane(texture, width = 3.5, height = 1.2, z = 0.8) {
  const mat = new THREE.MeshBasicMaterial({ map: texture, transparent: true, depthWrite: false });
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(width, height), mat);
  mesh.position.z = z;
  return mesh;
}

/**
 * Builds a translucent masking-tape strip for pinning archival photos/maps.
 */
export function createTapeStrip(width = 0.9, height = 0.28, rotationZ = 0.6, z = 0.32) {
  const geo = new THREE.PlaneGeometry(width, height);
  const mat = new THREE.MeshBasicMaterial({
    color: PALETTE.tapeBeige,
    transparent: true,
    opacity: 0.72,
  });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.rotation.z = rotationZ;
  mesh.position.z = z;
  return mesh;
}

/**
 * Builds 3D red pushpins and connects them with taut crimson yarn tubes.
 */
export function createPinNetwork(points = [], z = 0.5) {
  const group = new THREE.Group();
  const pinMat = new THREE.MeshStandardMaterial({ color: PALETTE.voxCoral, roughness: 0.35 });
  const yarnMat = new THREE.MeshStandardMaterial({ color: PALETTE.crimsonInk, roughness: 0.7 });

  const vecs = points.map((p) => new THREE.Vector3(p.x, p.y, z));

  for (const v of vecs) {
    const head = new THREE.Mesh(new THREE.SphereGeometry(0.09, 16, 16), pinMat);
    head.position.copy(v).setZ(z + 0.06);
    const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.01, 0.1, 12), pinMat);
    stem.rotation.x = Math.PI / 2;
    stem.position.copy(v).setZ(z + 0.01);
    group.add(head, stem);
  }

  for (let i = 0; i < vecs.length - 1; i++) {
    const mid = vecs[i].clone().lerp(vecs[i + 1], 0.5);
    mid.z += 0.02;
    const curve = new THREE.QuadraticBezierCurve3(vecs[i], mid, vecs[i + 1]);
    const tube = new THREE.Mesh(new THREE.TubeGeometry(curve, 16, 0.016, 8, false), yarnMat);
    group.add(tube);
  }

  return group;
}

/**
 * Smooth 2.5D camera rig supporting pan, dolly, and subtle Dutch-angle micro-tilts.
 */
export class CameraRig {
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
        const u = clamp01((t - a.t) / (b.t - a.t));
        const s = u * u * (3 - 2 * u);
        this.camera.position.set(
          THREE.MathUtils.lerp(a.x ?? 0, b.x ?? 0, s),
          THREE.MathUtils.lerp(a.y ?? 0, b.y ?? 0, s),
          THREE.MathUtils.lerp(a.z ?? 12, b.z ?? 12, s)
        );
        this.camera.rotation.z = THREE.MathUtils.lerp(a.roll ?? 0, b.roll ?? 0, s);
        break;
      }
    }
  }

  _apply(kf) {
    this.camera.position.set(kf.x ?? 0, kf.y ?? 0, kf.z ?? 12);
    this.camera.rotation.z = kf.roll ?? 0;
  }
}
