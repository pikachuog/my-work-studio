/**
 * Cinematic 3D Documentary & Crime-Scene Reconstruction Three.js Engine
 * Target formats: 1920x818 (2.35:1), 1920x960 (2.0:1), or 1080x1920 (9:16 portrait), 25 fps
 *
 * Implements the 3D-only visual grammar observed across the 4 reference documentaries
 * plus production-hardened rigging, lighting, and animation laws:
 *  - ACES Filmic tone-mapped PBR stage with atmospheric distance fog
 *  - White-Clay Architectural mode (matte #E9E4E6 world + selective #D93829 focal actor + #A1B5CC fog)
 *  - Faceless Mannequin mode (ceramic #EAECEF / matte-skin sculpted head, zero facial features, PBR cloth)
 *  - Dual-Gel Noir Lighting Rig with explicit SpotLight targets added to scene (prevents (0,0,0) miss)
 *  - Rigged GLTF Character Normalizer (mixer.setTime(0) + updateMatrixWorld before Box3 scaling)
 *  - Skin-Tight Vertex-Colored Uniforms (zero-intersection clothing on Xbot/Mixamo rigs via skinIndex)
 *  - Glowing 3D trajectory sightlines (laser/bullet paths)
 *  - Slow deliberate cinematic dolly/orbit CameraRig with optional micro-handheld drift
 */

import * as THREE from 'three';

export const DOCU3D_PALETTE = {
  clayWhite: 0xe9e4e6,
  clayFog: 0xa1b5cc,
  mannequinCeramic: 0xeaecef,
  mannequinSkin: 0xd9b39c,
  focalRed: 0xd93829,
  voidBlack: 0x0b0605,
  cyberDark: 0x0e090b,
  monitorCyan: 0x38bdf8,
  amberGel: 0xf59e0b,
  crimsonRim: 0xb91c1c,
  suitCharcoal: 0x1f242d,
  policeNavy: 0x131d2e,
  tieCobalt: 0x2563eb,
};

export function easeInOutSine(x) {
  const t = Math.max(0, Math.min(1, x));
  return -(Math.cos(Math.PI * t) - 1) / 2;
}

/**
 * Creates a 25fps PBR stage with ACES Filmic tone mapping and soft shadows.
 * Supports widescreen (1920x818 / 1920x960) and portrait (1080x1920).
 */
export function createDocu3DStage({
  width = 1920,
  height = 818,
  fov = 38,
  bgColor = DOCU3D_PALETTE.voidBlack,
  fogNear = 12,
  fogFar = 55,
  renderer = null,
} = {}) {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(bgColor);
  scene.fog = new THREE.Fog(bgColor, fogNear, fogFar);

  const camera = new THREE.PerspectiveCamera(fov, width / height, 0.1, 200);
  camera.position.set(0, 1.6, 5.0);

  if (renderer) {
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.05;
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  }

  return { scene, camera };
}

/**
 * Returns a matte white-clay PBR material (for architectural crime-scene reconstructions).
 */
export function createClayWorldMaterial(color = DOCU3D_PALETTE.clayWhite) {
  return new THREE.MeshStandardMaterial({
    color,
    roughness: 0.92,
    metalness: 0.0,
  });
}

/**
 * Clones and normalizes a rigged GLTF/GLB character (e.g., Mixamo Xbot.glb) to exact world height.
 * CRITICAL: Calls mixer.setTime(0) and updateMatrixWorld(true) BEFORE measuring Box3 so rigs
 * with 0.01 Armature root scale normalize accurately without vanishing or blowing up.
 * Note: Three.js GLTFLoader strips colons from bone names (e.g., 'mixamorig:Head' -> 'mixamorigHead').
 */
export function normalizeCharacterRig(
  modelClone,
  animations = [],
  { height = 1.76, clipIndex = 0, clipName = null, materialOverride = null } = {}
) {
  const mixer = new THREE.AnimationMixer(modelClone);
  if (animations && animations.length > 0) {
    let clip = animations[clipIndex] || animations[0];
    if (clipName) {
      const found = animations.find((a) => a.name.toLowerCase().includes(clipName.toLowerCase()));
      if (found) clip = found;
    }
    mixer.clipAction(clip).play();
    mixer.setTime(0);
  }

  modelClone.updateMatrixWorld(true);
  const box = new THREE.Box3().setFromObject(modelClone);
  const size = new THREE.Vector3();
  box.getSize(size);
  const scale = size.y > 0.01 ? height / size.y : 1.0;
  modelClone.scale.multiplyScalar(scale);

  modelClone.updateMatrixWorld(true);
  const box2 = new THREE.Box3().setFromObject(modelClone);
  modelClone.position.y -= box2.min.y;

  modelClone.traverse((obj) => {
    if (obj.isMesh) {
      obj.castShadow = true;
      obj.receiveShadow = true;
      if (materialOverride) obj.material = materialOverride;
    }
  });

  return { model: modelClone, mixer };
}

/**
 * Applies a skin-tight, zero-intersection uniform directly onto a Mixamo/Xbot SkinnedMesh
 * using per-vertex bone indices (skinIndex): head, neck, and hands remain ceramic white,
 * while torso, arms, and legs take the uniform color.
 */
export function applyUniformVertexColors(
  model,
  {
    ceramicColor = DOCU3D_PALETTE.mannequinCeramic,
    uniformColor = DOCU3D_PALETTE.policeNavy,
    collarColor = 0xe5e7eb,
    collarMinY = 138,
  } = {}
) {
  // Standard Mixamo Xbot joint indices: 4-6 = Neck/Head, 12-32 = LeftHand, 36-56 = RightHand
  const ceramicJoints = new Set([4, 5, 6]);
  for (let j = 12; j <= 32; j++) ceramicJoints.add(j);
  for (let j = 36; j <= 56; j++) ceramicJoints.add(j);

  const cCeramic = new THREE.Color(ceramicColor);
  const cUniform = new THREE.Color(uniformColor);
  const cCollar = new THREE.Color(collarColor);

  model.traverse((obj) => {
    if (obj.isMesh && obj.geometry) {
      const geo = obj.geometry.clone();
      const pos = geo.attributes.position;
      const skinIdx = geo.attributes.skinIndex;
      const count = pos.count;
      const colors = new Float32Array(count * 3);

      for (let i = 0; i < count; i++) {
        const j0 = skinIdx ? skinIdx.getX(i) : -1;
        let col = cUniform;
        if (ceramicJoints.has(j0)) {
          col = cCeramic;
        } else if (j0 === 3 && pos.getY(i) > collarMinY) {
          col = cCollar;
        }
        colors[i * 3] = col.r;
        colors[i * 3 + 1] = col.g;
        colors[i * 3 + 2] = col.b;
      }

      geo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
      obj.geometry = geo;
      obj.material = new THREE.MeshStandardMaterial({
        color: 0xffffff,
        vertexColors: true,
        roughness: 0.55,
        metalness: 0.06,
      });
    }
  });
}

/**
 * Builds a stylized faceless 3D mannequin character (fallback primitive rig when GLTF is not used).
 */
export function createFacelessMannequin({
  headColor = DOCU3D_PALETTE.mannequinCeramic,
  headRoughness = 0.25,
  clothColor = DOCU3D_PALETTE.suitCharcoal,
  clothRoughness = 0.85,
} = {}) {
  const root = new THREE.Group();

  const headMat = new THREE.MeshStandardMaterial({
    color: headColor,
    roughness: headRoughness,
    metalness: 0.05,
  });
  const clothMat = new THREE.MeshStandardMaterial({
    color: clothColor,
    roughness: clothRoughness,
    metalness: 0.0,
  });

  const head = new THREE.Mesh(new THREE.SphereGeometry(0.115, 32, 32), headMat);
  head.scale.set(0.86, 1.18, 0.95);
  head.position.set(0, 1.65, 0);
  head.castShadow = true;

  const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.048, 0.055, 0.14, 20), headMat);
  neck.position.set(0, 1.5, 0);
  neck.castShadow = true;

  const torso = new THREE.Mesh(new THREE.CapsuleGeometry(0.17, 0.36, 8, 24), clothMat);
  torso.scale.set(1.15, 1.0, 0.68);
  torso.position.set(0, 1.24, 0);
  torso.castShadow = true;

  const armGeo = new THREE.CapsuleGeometry(0.052, 0.26, 6, 16);
  const leftArm = new THREE.Mesh(armGeo, clothMat);
  leftArm.position.set(-0.23, 1.27, 0.02);
  leftArm.rotation.z = 0.14;
  leftArm.castShadow = true;

  const rightArm = new THREE.Mesh(armGeo, clothMat);
  rightArm.position.set(0.23, 1.27, 0.02);
  rightArm.rotation.z = -0.14;
  rightArm.castShadow = true;

  root.add(head, neck, torso, leftArm, rightArm);
  root.userData = { head, neck, torso, leftArm, rightArm };
  return root;
}

/**
 * Sets up a Fern-style Dual-Gel Lighting Rig with explicit SpotLight targets added to scene.
 * Always adds light.target to the scene so SpotLights never default to aiming at (0, 0, 0).
 */
export function createDualGelRig({
  scene,
  coolColor = DOCU3D_PALETTE.monitorCyan,
  warmColor = DOCU3D_PALETTE.amberGel,
  coolIntensity = 10.0,
  warmIntensity = 14.0,
  target = [0, 1.4, 0],
  decay = 1.0,
} = {}) {
  const ambient = new THREE.AmbientLight(0x1a1c24, 0.45);
  scene.add(ambient);

  const coolKey = new THREE.SpotLight(coolColor, coolIntensity, 18, Math.PI / 4, 0.65, decay);
  coolKey.position.set(-1.8, 1.8, 2.4);
  coolKey.target.position.set(...target);
  coolKey.castShadow = true;
  coolKey.shadow.mapSize.set(2048, 2048);
  scene.add(coolKey, coolKey.target);

  const warmRim = new THREE.SpotLight(warmColor, warmIntensity, 18, Math.PI / 3.5, 0.7, decay);
  warmRim.position.set(2.2, 2.3, -2.0);
  warmRim.target.position.set(...target);
  warmRim.castShadow = true;
  scene.add(warmRim, warmRim.target);

  return { ambient, coolKey, warmRim };
}

/**
 * Builds a thin glowing 3D bullet/sightline trajectory beam between two 3D points.
 */
export function createTrajectoryLaser(start = [0, 0, 0], end = [5, 1, -5], color = DOCU3D_PALETTE.focalRed) {
  const p0 = new THREE.Vector3(...start);
  const p1 = new THREE.Vector3(...end);
  const curve = new THREE.LineCurve3(p0, p1);
  const geo = new THREE.TubeGeometry(curve, 8, 0.015, 8, false);
  const mat = new THREE.MeshBasicMaterial({ color });
  return new THREE.Mesh(geo, mat);
}

/**
 * Slow, deliberate 25fps documentary camera rig (dolly, orbit, subtle handheld drift).
 */
export class DocuCameraRig {
  constructor(camera) {
    this.camera = camera;
    this.keyframes = [];
  }

  setKeyframes(kfs) {
    this.keyframes = [...kfs].sort((a, b) => a.t - b.t);
  }

  update(t, driftAmount = 0.008) {
    if (!this.keyframes.length) return;
    let pos = new THREE.Vector3(0, 1.6, 5);
    let look = new THREE.Vector3(0, 1.4, 0);

    if (t <= this.keyframes[0].t) {
      const k = this.keyframes[0];
      pos.set(k.x ?? 0, k.y ?? 1.6, k.z ?? 5);
      look.set(k.lookX ?? 0, k.lookY ?? 1.4, k.lookZ ?? 0);
    } else if (t >= this.keyframes[this.keyframes.length - 1].t) {
      const k = this.keyframes[this.keyframes.length - 1];
      pos.set(k.x ?? 0, k.y ?? 1.6, k.z ?? 5);
      look.set(k.lookX ?? 0, k.lookY ?? 1.4, k.lookZ ?? 0);
    } else {
      for (let i = 0; i < this.keyframes.length - 1; i++) {
        const a = this.keyframes[i];
        const b = this.keyframes[i + 1];
        if (t >= a.t && t <= b.t) {
          const u = easeInOutSine((t - a.t) / (b.t - a.t));
          pos.set(
            THREE.MathUtils.lerp(a.x ?? 0, b.x ?? 0, u),
            THREE.MathUtils.lerp(a.y ?? 1.6, b.y ?? 1.6, u),
            THREE.MathUtils.lerp(a.z ?? 5, b.z ?? 5, u)
          );
          look.set(
            THREE.MathUtils.lerp(a.lookX ?? 0, b.lookX ?? 0, u),
            THREE.MathUtils.lerp(a.lookY ?? 1.4, b.lookY ?? 1.4, u),
            THREE.MathUtils.lerp(a.lookZ ?? 0, b.lookZ ?? 0, u)
          );
          break;
        }
      }
    }

    pos.x += Math.sin(t * 0.7) * driftAmount;
    pos.y += Math.cos(t * 0.53) * driftAmount * 0.6;

    this.camera.position.copy(pos);
    this.camera.lookAt(look);
  }
}
