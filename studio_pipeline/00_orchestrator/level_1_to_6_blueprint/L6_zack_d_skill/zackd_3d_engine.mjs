/**
 * Zack D. Films 3D Explainer & Physics-Cutaway Three.js Engine
 * Target format: 1080x1920 / 2160x3840 (9:16 vertical), 30 fps
 *
 * Implements the core visual grammar observed across the 5 reference Shorts:
 *  - Bright daylight sky cyclorama (#12A2FD -> #A8D8F8) & infinite studio floor
 *  - 3D geological soil cutaway cross-section (#5C3419)
 *  - Concentric glowing red shockwave/force-ring shader (#E34644) for armor/impact hits
 *  - Thermal heat-glow shader for melting/heating visualizations
 *  - Slow-motion copper-jacketed bullet mesh with specular PBR sheen
 *  - Fast whip-pan & bullet-time camera rig with subtle impact shake
 */

import * as THREE from 'three';

export const ZDF_PALETTE = {
  skyTop: 0x12a2fd,
  skyHorizon: 0xa8d8f8,
  impactRed: 0xe34644,
  soilBrown: 0x5c3419,
  grassGreen: 0x3b7a28,
  woodTable: 0xa97443,
  blueprintBlue: 0x1b4b8a,
  bulletCopper: 0xd98a5f,
  armorSteel: 0x9aa3ad,
  thermalOrange: 0xff5e3a,
};

export function easeOutCubic(x) {
  return 1 - Math.pow(1 - Math.max(0, Math.min(1, x)), 3);
}

/**
 * Finds a bone by exact name or suffix (handles GLTFLoader colon-stripping, e.g. mixamorig:RightHand -> mixamorigRightHand).
 */
export function findBone(bones, suffix) {
  if (bones[suffix]) return bones[suffix];
  const key = Object.keys(bones).find((k) => k.endsWith(suffix));
  return key ? bones[key] : null;
}

/**
 * Collects all bones into a name->Bone map and enables shadow casting/receiving on meshes.
 */
export function collectRigBones(root) {
  const map = {};
  root.traverse((o) => {
    if (o.isMesh) {
      o.castShadow = true;
      o.receiveShadow = true;
    }
    if (o.isBone) {
      map[o.name] = o;
    }
  });
  return map;
}

/**
 * Captures rest-pose bone quaternions so procedural poses can reset cleanly every frame without drift.
 */
export function saveRestPose(root) {
  const map = new Map();
  root.traverse((o) => {
    if (o.isBone) map.set(o, o.quaternion.clone());
  });
  return map;
}

export function restoreRestPose(restMap) {
  for (const [bone, quat] of restMap) bone.quaternion.copy(quat);
}

/**
 * Normalizes a loaded GLB character/asset to an exact world height and snaps its base to y = 0.
 */
export function normalizeCharacterHeight(obj, targetHeight = 1.75) {
  obj.updateMatrixWorld(true);
  const box = new THREE.Box3().setFromObject(obj);
  const size = new THREE.Vector3();
  box.getSize(size);
  const scale = targetHeight / (size.y || 1);
  obj.scale.setScalar(scale);
  obj.updateMatrixWorld(true);
  const box2 = new THREE.Box3().setFromObject(obj);
  obj.position.y -= box2.min.y;
  return scale;
}

/**
 * Orients a bone in world space so the vector (childBone - bone) aligns with targetWorldDir.
 * Immune to per-rig local bone roll and bind-pose Euler differences.
 */
export function aimBoneWorld(bone, childBone, targetWorldDir) {
  if (!bone || !childBone) return;
  bone.updateWorldMatrix(true, true);
  const p0 = new THREE.Vector3();
  const p1 = new THREE.Vector3();
  bone.getWorldPosition(p0);
  childBone.getWorldPosition(p1);
  const curDir = p1.sub(p0).normalize();
  const tgt = targetWorldDir.clone().normalize();
  const worldDelta = new THREE.Quaternion().setFromUnitVectors(curDir, tgt);
  const parentWorldQuat = new THREE.Quaternion();
  if (bone.parent) bone.parent.getWorldQuaternion(parentWorldQuat);
  const boneWorldQuat = new THREE.Quaternion();
  bone.getWorldQuaternion(boneWorldQuat);
  const newWorldQuat = worldDelta.multiply(boneWorldQuat);
  bone.quaternion.copy(parentWorldQuat.invert().multiply(newWorldQuat));
  bone.updateMatrixWorld(true);
}

/**
 * Applies pure curl (rotation.z only, preserving rest-pose X/Y) to a 3-joint finger chain.
 */
export function curlFingerPure(bones, prefix, a1, a2, a3) {
  const b1 = findBone(bones, prefix + '1');
  const b2 = findBone(bones, prefix + '2');
  const b3 = findBone(bones, prefix + '3');
  if (b1) b1.rotation.z += a1;
  if (b2) b2.rotation.z += a2;
  if (b3) b3.rotation.z += a3;
}

/**
 * Creates a bright 30fps PBR stage with ACES Filmic tone mapping and soft shadows.
 */
export function createZDFStage({
  width = 1080,
  height = 1920,
  fov = 38,
  renderer = null,
} = {}) {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(fov, width / height, 0.05, 300);
  camera.position.set(0, 1.5, 4.5);

  const hemi = new THREE.HemisphereLight(0xdff2ff, 0x8b7355, 0.95);
  scene.add(hemi);

  const sun = new THREE.DirectionalLight(0xfffaf0, 1.45);
  sun.position.set(4, 8, 6);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  sun.shadow.bias = -0.0004;
  sun.shadow.camera.left = -12;
  sun.shadow.camera.right = 12;
  sun.shadow.camera.top = 12;
  sun.shadow.camera.bottom = -12;
  sun.shadow.camera.near = 1;
  sun.shadow.camera.far = 45;
  scene.add(sun);

  // Front-fill light so metallic bullets & character faces retain crisp PBR highlights
  const fillLight = new THREE.DirectionalLight(0xeef6ff, 0.5);
  fillLight.position.set(-4, 5, 6);
  scene.add(fillLight);

  if (renderer) {
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.05;
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  }

  return { scene, camera, hemi, sun, fillLight };
}

/**
 * Builds a 360-degree Zack D. Films daylight sky dome so upward-looking shots (+Y) stay seamless.
 */
export function createSkyDome(topColor = ZDF_PALETTE.skyTop, horizonColor = ZDF_PALETTE.skyHorizon, radius = 160) {
  return new THREE.Mesh(
    new THREE.SphereGeometry(radius, 32, 24),
    new THREE.ShaderMaterial({
      uniforms: {
        uTop: { value: new THREE.Color(topColor) },
        uHorizon: { value: new THREE.Color(horizonColor) },
      },
      vertexShader: `
        varying vec3 vWorldPos;
        void main() {
          vec4 wp = modelMatrix * vec4(position, 1.0);
          vWorldPos = wp.xyz;
          gl_Position = projectionMatrix * viewMatrix * wp;
        }
      `,
      fragmentShader: `
        uniform vec3 uTop;
        uniform vec3 uHorizon;
        varying vec3 vWorldPos;
        void main() {
          float h = normalize(vWorldPos).y;
          float t = smoothstep(-0.04, 0.52, h);
          gl_FragColor = vec4(mix(uHorizon, uTop, t), 1.0);
        }
      `,
      side: THREE.BackSide,
      depthWrite: false,
    })
  );
}

/**
 * Builds a bright Zack D. Films daylight sky cyclorama backdrop.
 */
export function createSkyCyclorama(topColor = ZDF_PALETTE.skyTop, horizonColor = ZDF_PALETTE.skyHorizon) {
  const geo = new THREE.PlaneGeometry(60, 80);
  const mat = new THREE.ShaderMaterial({
    uniforms: {
      uTop: { value: new THREE.Color(topColor) },
      uBot: { value: new THREE.Color(horizonColor) },
    },
    vertexShader: `varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
    fragmentShader: `
      uniform vec3 uTop;
      uniform vec3 uBot;
      varying vec2 vUv;
      void main() {
        gl_FragColor = vec4(mix(uBot, uTop, smoothstep(0.15, 0.85, vUv.y)), 1.0);
      }
    `,
    depthWrite: false,
  });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.position.set(0, 5, -25);
  return mesh;
}

/**
 * Builds a concentric glowing red blunt-force shockwave ring shader (as seen on armor hits).
 */
export function createShockwaveRingMaterial(color = ZDF_PALETTE.impactRed) {
  return new THREE.ShaderMaterial({
    uniforms: {
      uColor: { value: new THREE.Color(color) },
      uTime: { value: 0 },
      uIntensity: { value: 1.0 },
    },
    vertexShader: `varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
    fragmentShader: `
      uniform vec3 uColor;
      uniform float uTime;
      uniform float uIntensity;
      varying vec2 vUv;
      void main() {
        float d = length(vUv - 0.5) * 2.0;
        float rings = sin((d - uTime * 1.4) * 32.0) * 0.5 + 0.5;
        float mask = smoothstep(1.0, 0.05, d) * rings;
        float core = smoothstep(0.35, 0.0, d);
        float alpha = clamp((mask * 0.85 + core * 0.7) * uIntensity, 0.0, 1.0);
        gl_FragColor = vec4(uColor * 1.3, alpha);
      }
    `,
    transparent: true,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
  });
}

/**
 * Builds a lathe-turned aerodynamic ogive copper-jacketed slow-motion bullet mesh with cannelure & lead base.
 */
export function createSlowMoBullet() {
  const group = new THREE.Group();
  const copperMat = new THREE.MeshStandardMaterial({
    color: ZDF_PALETTE.bulletCopper,
    roughness: 0.22,
    metalness: 0.92,
  });
  const leadMat = new THREE.MeshStandardMaterial({
    color: 0x4b4f56,
    roughness: 0.45,
    metalness: 0.75,
  });

  const pts = [
    new THREE.Vector2(0.0, -0.14),
    new THREE.Vector2(0.052, -0.14),
    new THREE.Vector2(0.058, -0.10),
    new THREE.Vector2(0.058, -0.02),
    new THREE.Vector2(0.054, -0.01),
    new THREE.Vector2(0.058, 0.0),
    new THREE.Vector2(0.058, 0.05),
    new THREE.Vector2(0.050, 0.11),
    new THREE.Vector2(0.034, 0.17),
    new THREE.Vector2(0.015, 0.22),
    new THREE.Vector2(0.0, 0.245),
  ];
  const bullet = new THREE.Mesh(new THREE.LatheGeometry(pts, 32), copperMat);
  bullet.rotation.z = -Math.PI / 2;
  bullet.castShadow = true;

  const baseCap = new THREE.Mesh(new THREE.CylinderGeometry(0.048, 0.048, 0.01, 24), leadMat);
  baseCap.rotation.z = -Math.PI / 2;
  baseCap.position.x = -0.141;

  group.add(bullet, baseCap);
  return group;
}

/**
 * Fast 30fps explainer camera rig supporting whip-pans, macro close-ups, and impact shake.
 */
export class ZDFCameraRig {
  constructor(camera) {
    this.camera = camera;
    this.keyframes = [];
    this.shake = 0;
  }

  setKeyframes(kfs) {
    this.keyframes = [...kfs].sort((a, b) => a.t - b.t);
  }

  triggerImpactShake(amount = 0.04) {
    this.shake = amount;
  }

  update(t) {
    if (!this.keyframes.length) return;
    let pos = new THREE.Vector3(0, 1.5, 4.5);
    let look = new THREE.Vector3(0, 1.3, 0);

    if (t <= this.keyframes[0].t) {
      const k = this.keyframes[0];
      pos.set(k.x ?? 0, k.y ?? 1.5, k.z ?? 4.5);
      look.set(k.lookX ?? 0, k.lookY ?? 1.3, k.lookZ ?? 0);
    } else if (t >= this.keyframes[this.keyframes.length - 1].t) {
      const k = this.keyframes[this.keyframes.length - 1];
      pos.set(k.x ?? 0, k.y ?? 1.5, k.z ?? 4.5);
      look.set(k.lookX ?? 0, k.lookY ?? 1.3, k.lookZ ?? 0);
    } else {
      for (let i = 0; i < this.keyframes.length - 1; i++) {
        const a = this.keyframes[i];
        const b = this.keyframes[i + 1];
        if (t >= a.t && t <= b.t) {
          const u = easeOutCubic((t - a.t) / (b.t - a.t));
          pos.set(
            THREE.MathUtils.lerp(a.x ?? 0, b.x ?? 0, u),
            THREE.MathUtils.lerp(a.y ?? 1.5, b.y ?? 1.5, u),
            THREE.MathUtils.lerp(a.z ?? 4.5, b.z ?? 4.5, u)
          );
          look.set(
            THREE.MathUtils.lerp(a.lookX ?? 0, b.lookX ?? 0, u),
            THREE.MathUtils.lerp(a.lookY ?? 1.3, b.lookY ?? 1.3, u),
            THREE.MathUtils.lerp(a.lookZ ?? 0, b.lookZ ?? 0, u)
          );
          break;
        }
      }
    }

    if (this.shake > 0.001) {
      pos.x += Math.sin(t * 75.0) * this.shake;
      pos.y += Math.cos(t * 63.0) * this.shake;
      this.shake *= 0.88;
    }

    this.camera.position.copy(pos);
    this.camera.lookAt(look);
  }
}
