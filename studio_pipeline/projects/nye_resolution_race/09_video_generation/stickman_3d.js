import * as THREE from './three.module.js';

/**
 * True 3D Articulated Stickman Builder for `nye_resolution_race`.
 * Standing height ≈ 2.08 units with feet soles touching y = 0.00.
 */
export function createStickman3D({
  bandColor = 0xe63946,
  bandEmissive = 0x440810,
  bodyColor = 0xf5f7fb,
  jointColor = 0xdbe3ee,
} = {}) {
  const root = new THREE.Group();

  const bodyMat = new THREE.MeshStandardMaterial({
    color: bodyColor,
    roughness: 0.30,
    metalness: 0.06,
  });
  const jointMat = new THREE.MeshStandardMaterial({
    color: jointColor,
    roughness: 0.35,
    metalness: 0.08,
  });
  const headMat = new THREE.MeshStandardMaterial({
    color: 0xffffff,
    roughness: 0.20,
    metalness: 0.04,
  });
  const darkMat = new THREE.MeshStandardMaterial({
    color: 0x151922,
    roughness: 0.25,
    metalness: 0.1,
  });
  const whiteMat = new THREE.MeshBasicMaterial({ color: 0xffffff });
  const bandMat = new THREE.MeshStandardMaterial({
    color: bandColor,
    emissive: bandEmissive,
    emissiveIntensity: 0.35,
    roughness: 0.45,
    metalness: 0.05,
  });

  function makeMesh(geo, mat, cast = true, receive = true) {
    const m = new THREE.Mesh(geo, mat);
    m.castShadow = cast;
    m.receiveShadow = receive;
    return m;
  }

  // Pelvis (root of body articulation; default standing height = 0.92)
  const pelvis = new THREE.Group();
  pelvis.position.set(0, 0.92, 0);
  root.add(pelvis);

  const pelvisMesh = makeMesh(new THREE.SphereGeometry(0.115, 16, 14), jointMat);
  pelvisMesh.scale.set(1.15, 0.85, 0.92);
  pelvis.add(pelvisMesh);

  // Torso
  const torso = new THREE.Group();
  torso.position.set(0, 0.04, 0);
  pelvis.add(torso);

  const torsoMesh = makeMesh(new THREE.CapsuleGeometry(0.108, 0.34, 8, 16), bodyMat);
  torsoMesh.position.set(0, 0.27, 0);
  torso.add(torsoMesh);

  // Subtle chest/shoulder bar
  const chestBar = makeMesh(new THREE.CapsuleGeometry(0.068, 0.24, 6, 12), bodyMat);
  chestBar.rotation.z = Math.PI / 2;
  chestBar.position.set(0, 0.50, 0);
  torso.add(chestBar);

  // Neck & Head
  const neck = new THREE.Group();
  neck.position.set(0, 0.55, 0);
  torso.add(neck);

  const neckMesh = makeMesh(new THREE.CylinderGeometry(0.048, 0.054, 0.12, 12), bodyMat);
  neckMesh.position.set(0, 0.05, 0);
  neck.add(neckMesh);

  const head = new THREE.Group();
  head.position.set(0, 0.31, 0);
  neck.add(head);

  const headRadius = 0.235;
  const headMesh = makeMesh(new THREE.SphereGeometry(headRadius, 24, 20), headMat);
  head.add(headMesh);

  // 3D Sweatband + trailing ribbon tails
  const bandGroup = new THREE.Group();
  bandGroup.position.set(0, 0.075, 0);
  bandGroup.rotation.x = -0.14;
  head.add(bandGroup);

  const bandTorus = makeMesh(new THREE.TorusGeometry(headRadius * 0.985, 0.036, 12, 32), bandMat);
  bandTorus.rotation.x = Math.PI / 2;
  bandGroup.add(bandTorus);

  const knot = makeMesh(new THREE.SphereGeometry(0.048, 10, 10), bandMat);
  knot.position.set(0, 0, -headRadius * 1.02);
  bandGroup.add(knot);

  const tailL = makeMesh(new THREE.CapsuleGeometry(0.022, 0.16, 4, 8), bandMat);
  tailL.position.set(-0.055, -0.06, -headRadius - 0.09);
  tailL.rotation.set(0.65, 0, -0.35);
  bandGroup.add(tailL);

  const tailR = makeMesh(new THREE.CapsuleGeometry(0.020, 0.13, 4, 8), bandMat);
  tailR.position.set(0.055, -0.08, -headRadius - 0.08);
  tailR.rotation.set(0.55, 0, 0.38);
  bandGroup.add(tailR);

  // Expressive 3D Face
  const face = new THREE.Group();
  head.add(face);

  const eyeGeo = new THREE.SphereGeometry(0.033, 12, 10);
  const catchGeo = new THREE.SphereGeometry(0.011, 8, 8);

  const eyeL = makeMesh(eyeGeo, darkMat, false, false);
  eyeL.position.set(-0.082, 0.005, headRadius - 0.015);
  eyeL.scale.set(0.9, 1.25, 0.55);
  const catchL = makeMesh(catchGeo, whiteMat, false, false);
  catchL.position.set(0.010, 0.012, 0.025);
  eyeL.add(catchL);
  face.add(eyeL);

  const eyeR = makeMesh(eyeGeo, darkMat, false, false);
  eyeR.position.set(0.082, 0.005, headRadius - 0.015);
  eyeR.scale.set(0.9, 1.25, 0.55);
  const catchR = makeMesh(catchGeo, whiteMat, false, false);
  catchR.position.set(0.010, 0.012, 0.025);
  eyeR.add(catchR);
  face.add(eyeR);

  const browGeo = new THREE.CapsuleGeometry(0.014, 0.065, 4, 8);
  const browL = makeMesh(browGeo, darkMat, false, false);
  browL.rotation.z = Math.PI / 2;
  browL.position.set(-0.085, 0.062, headRadius - 0.01);
  face.add(browL);

  const browR = makeMesh(browGeo, darkMat, false, false);
  browR.rotation.z = Math.PI / 2;
  browR.position.set(0.085, 0.062, headRadius - 0.01);
  face.add(browR);

  const mouth = makeMesh(new THREE.CapsuleGeometry(0.013, 0.07, 4, 8), darkMat, false, false);
  mouth.rotation.z = Math.PI / 2;
  mouth.position.set(0, -0.078, headRadius - 0.018);
  face.add(mouth);

  // Arms builder
  function buildArm(side) {
    const s = side === 'L' ? -1 : 1;
    const shoulder = new THREE.Group();
    shoulder.position.set(s * 0.21, 0.50, 0);
    torso.add(shoulder);

    const shJoint = makeMesh(new THREE.SphereGeometry(0.064, 12, 10), jointMat);
    shoulder.add(shJoint);

    const upperLen = 0.34;
    const upperMesh = makeMesh(new THREE.CapsuleGeometry(0.050, upperLen - 0.10, 6, 12), bodyMat);
    upperMesh.position.set(0, -upperLen / 2, 0);
    shoulder.add(upperMesh);

    const elbow = new THREE.Group();
    elbow.position.set(0, -upperLen, 0);
    shoulder.add(elbow);

    const elJoint = makeMesh(new THREE.SphereGeometry(0.056, 12, 10), jointMat);
    elbow.add(elJoint);

    const foreLen = 0.32;
    const foreMesh = makeMesh(new THREE.CapsuleGeometry(0.046, foreLen - 0.09, 6, 12), bodyMat);
    foreMesh.position.set(0, -foreLen / 2, 0);
    elbow.add(foreMesh);

    const wrist = new THREE.Group();
    wrist.position.set(0, -foreLen, 0);
    elbow.add(wrist);

    const hand = makeMesh(new THREE.SphereGeometry(0.066, 12, 10), bodyMat);
    hand.scale.set(0.95, 1.05, 0.85);
    wrist.add(hand);

    return { shoulder, elbow, wrist, hand };
  }

  // Legs builder (hip at y=0.92 -> thigh 0.42 -> knee 0.50 -> shin 0.42 -> ankle 0.08 -> foot sole at 0.00)
  function buildLeg(side) {
    const s = side === 'L' ? -1 : 1;
    const hip = new THREE.Group();
    hip.position.set(s * 0.12, -0.02, 0);
    pelvis.add(hip);

    const hipJoint = makeMesh(new THREE.SphereGeometry(0.066, 12, 10), jointMat);
    hip.add(hipJoint);

    const thighLen = 0.42;
    const thighMesh = makeMesh(new THREE.CapsuleGeometry(0.056, thighLen - 0.11, 6, 12), bodyMat);
    thighMesh.position.set(0, -thighLen / 2, 0);
    hip.add(thighMesh);

    const knee = new THREE.Group();
    knee.position.set(0, -thighLen, 0);
    hip.add(knee);

    const kneeJoint = makeMesh(new THREE.SphereGeometry(0.058, 12, 10), jointMat);
    knee.add(kneeJoint);

    const shinLen = 0.40;
    const shinMesh = makeMesh(new THREE.CapsuleGeometry(0.050, shinLen - 0.10, 6, 12), bodyMat);
    shinMesh.position.set(0, -shinLen / 2, 0);
    knee.add(shinMesh);

    const ankle = new THREE.Group();
    ankle.position.set(0, -shinLen, 0);
    knee.add(ankle);

    const foot = makeMesh(new THREE.CapsuleGeometry(0.052, 0.11, 6, 10), jointMat);
    foot.rotation.x = Math.PI / 2;
    foot.position.set(0, -0.028, 0.055);
    ankle.add(foot);

    return { hip, knee, ankle, foot };
  }

  const armL = buildArm('L');
  const armR = buildArm('R');
  const legL = buildLeg('L');
  const legR = buildLeg('R');

  const rig = {
    root,
    pelvis,
    torso,
    neck,
    head,
    bandGroup,
    tailL,
    tailR,
    eyeL,
    eyeR,
    browL,
    browR,
    mouth,
    armL,
    armR,
    legL,
    legR,
    setExpression,
    setPose,
  };

  function setExpression(expr) {
    // Reset defaults
    eyeL.scale.set(0.9, 1.25, 0.55);
    eyeR.scale.set(0.9, 1.25, 0.55);
    browL.position.set(-0.085, 0.062, headRadius - 0.01);
    browR.position.set(0.085, 0.062, headRadius - 0.01);
    browL.rotation.set(0, 0, Math.PI / 2);
    browR.rotation.set(0, 0, Math.PI / 2);
    mouth.scale.set(1, 1, 1);
    mouth.position.set(0, -0.078, headRadius - 0.018);

    if (expr === 'excited') {
      eyeL.scale.set(1.05, 1.4, 0.55);
      eyeR.scale.set(1.05, 1.4, 0.55);
      browL.position.y = 0.078;
      browR.position.y = 0.078;
      browL.rotation.z = Math.PI / 2 - 0.22;
      browR.rotation.z = Math.PI / 2 + 0.22;
      mouth.scale.set(1.4, 1.6, 1.0);
    } else if (expr === 'strained') {
      eyeL.scale.set(1.1, 0.35, 0.55);
      eyeR.scale.set(1.1, 0.35, 0.55);
      browL.position.y = 0.048;
      browR.position.y = 0.048;
      browL.rotation.z = Math.PI / 2 - 0.38;
      browR.rotation.z = Math.PI / 2 + 0.38;
      mouth.scale.set(1.3, 1.8, 1.0);
    } else if (expr === 'happy' || expr === 'proud') {
      eyeL.scale.set(0.95, 1.2, 0.55);
      eyeR.scale.set(0.95, 1.2, 0.55);
      browL.position.y = 0.074;
      browR.position.y = 0.074;
      browL.rotation.z = Math.PI / 2 + 0.14;
      browR.rotation.z = Math.PI / 2 - 0.14;
      mouth.scale.set(1.15, 1.35, 1.0);
    } else if (expr === 'sleeping') {
      eyeL.scale.set(1.05, 0.22, 0.55);
      eyeR.scale.set(1.05, 0.22, 0.55);
      browL.position.y = 0.052;
      browR.position.y = 0.052;
      mouth.scale.set(0.7, 0.8, 1.0);
    } else if (expr === 'exhausted') {
      eyeL.scale.set(1.0, 0.55, 0.55);
      eyeR.scale.set(1.0, 0.55, 0.55);
      browL.rotation.z = Math.PI / 2 + 0.28;
      browR.rotation.z = Math.PI / 2 - 0.28;
      mouth.scale.set(0.85, 0.8, 1.0);
    }
  }

  function resetJoints() {
    pelvis.position.set(0, 0.92, 0);
    pelvis.rotation.set(0, 0, 0);
    torso.rotation.set(0, 0, 0);
    neck.rotation.set(0, 0, 0);
    head.rotation.set(0, 0, 0);
    for (const a of [armL, armR]) {
      a.shoulder.rotation.set(0, 0, 0);
      a.elbow.rotation.set(0, 0, 0);
      a.wrist.rotation.set(0, 0, 0);
    }
    for (const l of [legL, legR]) {
      l.hip.rotation.set(0, 0, 0);
      l.knee.rotation.set(0, 0, 0);
      l.ankle.rotation.set(0, 0, 0);
    }
  }

  /**
   * Compute pelvis Y offset so lowest foot touches groundY = 0 for standing poses.
   */
  function groundStanding(hipFlex = 0, kneeFlex = 0, stanceSplay = 0) {
    const thighY = 0.42 * Math.cos(hipFlex) * Math.cos(stanceSplay);
    const shinY = 0.40 * Math.cos(hipFlex - kneeFlex) * Math.cos(stanceSplay);
    pelvis.position.y = thighY + shinY + 0.10;
  }

  function setPose(poseName, t = 0, opts = {}) {
    resetJoints();
    // Subtle headband ribbon flutter
    const flutter = Math.sin(t * 7.0) * 0.12;
    tailL.rotation.x = 0.65 + flutter;
    tailR.rotation.x = 0.55 - flutter;

    if (poseName === 'idle') {
      const b = Math.sin(t * 3.0) * 0.025;
      groundStanding(0.05, 0.10, 0.08);
      pelvis.position.y += b;
      legL.hip.rotation.set(-0.05, 0, -0.08);
      legR.hip.rotation.set(-0.05, 0, 0.08);
      legL.knee.rotation.x = 0.10;
      legR.knee.rotation.x = 0.10;
      armL.shoulder.rotation.set(0.08, 0, -0.18);
      armR.shoulder.rotation.set(0.08, 0, 0.18);
      armL.elbow.rotation.x = -0.22;
      armR.elbow.rotation.x = -0.22;
      setExpression('calm');
    } else if (poseName === 'flex') {
      const pulse = Math.sin(t * 8.0);
      const sq = 0.22 + pulse * 0.06;
      groundStanding(sq, sq * 2, 0.22);
      torso.rotation.x = -0.08 + pulse * 0.04;
      legL.hip.rotation.set(-sq, 0, -0.22);
      legR.hip.rotation.set(-sq, 0, 0.22);
      legL.knee.rotation.x = sq * 2;
      legR.knee.rotation.x = sq * 2;
      legL.ankle.rotation.x = -sq;
      legR.ankle.rotation.x = -sq;
      // Double biceps flex!
      armL.shoulder.rotation.set(-0.15, 0, -1.45 - pulse * 0.08);
      armR.shoulder.rotation.set(-0.15, 0, 1.45 + pulse * 0.08);
      armL.elbow.rotation.set(0, 0, -1.95 - pulse * 0.12);
      armR.elbow.rotation.set(0, 0, 1.95 + pulse * 0.12);
      head.rotation.y = Math.sin(t * 3.5) * 0.14;
      head.rotation.x = -0.08;
      setExpression('excited');
    } else if (poseName === 'holdCard') {
      const b = Math.sin(t * 2.8) * 0.02;
      groundStanding(0.05, 0.10, 0.10);
      pelvis.position.y += b;
      legL.hip.rotation.set(-0.05, 0, -0.10);
      legR.hip.rotation.set(-0.05, 0, 0.10);
      legL.knee.rotation.x = 0.10;
      legR.knee.rotation.x = 0.10;
      // Right hand holds card forward, left hand relaxed on hip/side
      armR.shoulder.rotation.set(-0.85, 0.15, 0.25);
      armR.elbow.rotation.set(-0.65, 0, 0);
      armL.shoulder.rotation.set(0.10, 0, -0.22);
      armL.elbow.rotation.set(-0.25, 0, 0);
      head.rotation.y = -0.08 + Math.sin(t * 1.8) * 0.06;
      setExpression('happy');
    } else if (poseName === 'liftStrain') {
      const shake = Math.sin(t * 42.0) * 0.035;
      const heave = Math.sin(t * 3.2) * 0.08;
      const sq = 0.34 + heave;
      groundStanding(sq, sq * 2, 0.28);
      pelvis.position.x = shake * 0.5;
      torso.rotation.x = 0.06;
      torso.rotation.z = shake;
      legL.hip.rotation.set(-sq, 0, -0.28);
      legR.hip.rotation.set(-sq, 0, 0.28);
      legL.knee.rotation.x = sq * 2;
      legR.knee.rotation.x = sq * 2;
      legL.ankle.rotation.x = -sq;
      legR.ankle.rotation.x = -sq;
      // Arms raised overhead holding giant barbell
      armL.shoulder.rotation.set(-2.95, 0, -0.28 + shake);
      armR.shoulder.rotation.set(-2.95, 0, 0.28 + shake);
      armL.elbow.rotation.set(-0.18 + heave * 0.8, 0, 0);
      armR.elbow.rotation.set(-0.18 + heave * 0.8, 0, 0);
      head.rotation.x = -0.22;
      setExpression('strained');
    } else if (poseName === 'pushup') {
      // Crisp horizontal plank pushup anchored flush on top of blue exercise mat (y = 0.04)
      // Cycle: 0 = bottom hover, 1 = top full extension
      const cyc = 0.5 + 0.5 * Math.sin(t * 4.4);
      const bodyPitch = 1.30 + (1 - cyc) * 0.16;
      pelvis.position.set(0, 0.29 + cyc * 0.13, -0.22);
      pelvis.rotation.x = bodyPitch;
      torso.rotation.x = 0.02;
      // Straight plank legs with toes resting flush on mat
      legL.hip.rotation.set(0.05, 0, -0.08);
      legR.hip.rotation.set(0.05, 0, 0.08);
      legL.knee.rotation.x = 0.03;
      legR.knee.rotation.x = 0.03;
      legL.ankle.rotation.x = 1.05;
      legR.ankle.rotation.x = 1.05;
      // Arms pushing cleanly off mat with natural elbow bend (zero mat penetration)
      const elbowBend = (1 - cyc) * 1.05 + 0.14;
      armL.shoulder.rotation.set(-1.32 - (1 - cyc) * 0.30, 0, -0.28 - (1 - cyc) * 0.32);
      armR.shoulder.rotation.set(-1.32 - (1 - cyc) * 0.30, 0, 0.28 + (1 - cyc) * 0.32);
      armL.elbow.rotation.set(-elbowBend, 0, 0);
      armR.elbow.rotation.set(-elbowBend, 0, 0);
      // Head looking forward calmly
      head.rotation.x = -0.98;
      setExpression('happy');
    } else if (poseName === 'couchSleep') {
      // Sprawled sleeping cleanly across couch seat cushions & left armrest (zero backrest clipping)
      const snore = Math.sin(t * 2.4) * 0.022;
      pelvis.position.set(0, 0.56 + snore, 0.10);
      pelvis.rotation.set(0, 0, Math.PI / 2 - 0.06);
      torso.rotation.x = 0.12 + snore * 0.7;
      head.rotation.set(0.20, 0.40, -0.18);
      armL.shoulder.rotation.set(-0.35, 0, -0.55);
      armL.elbow.rotation.set(-0.5, 0, 0);
      armR.shoulder.rotation.set(0.75, 0, 0.35);
      armR.elbow.rotation.set(-0.28, 0, 0);
      legL.hip.rotation.set(-0.22, 0, -0.1);
      legL.knee.rotation.x = 0.42;
      legR.hip.rotation.set(0.10, 0, 0.10);
      legR.knee.rotation.x = 0.22;
      setExpression('sleeping');
    } else if (poseName === 'couchLounge') {
      // Sitting slumped cleanly on front cushion (z forward so zero backrest clipping)
      const breath = Math.sin(t * 2.0) * 0.018;
      pelvis.position.set(0, 0.50, 0.18);
      pelvis.rotation.x = -0.22;
      torso.rotation.x = -0.10 + breath;
      head.rotation.x = 0.20;
      head.rotation.y = Math.sin(t * 1.1) * 0.08;
      legL.hip.rotation.set(-1.22, 0, -0.16);
      legL.knee.rotation.x = 1.22;
      legR.hip.rotation.set(-1.26, 0, 0.18);
      legR.knee.rotation.x = 1.24;
      armL.shoulder.rotation.set(-0.25, 0, -0.85);
      armL.elbow.rotation.set(-0.75, 0, 0);
      armR.shoulder.rotation.set(-0.62, -0.18, 0.42);
      armR.elbow.rotation.set(-0.90, 0, 0);
      setExpression('exhausted');
    } else if (poseName === 'stackCube') {
      const reach = 0.5 + 0.5 * Math.sin(t * 2.8);
      groundStanding(0.12, 0.24, 0.14);
      torso.rotation.x = 0.18 - reach * 0.12;
      legL.hip.rotation.set(-0.12, 0, -0.14);
      legR.hip.rotation.set(-0.12, 0, 0.14);
      legL.knee.rotation.x = 0.24;
      legR.knee.rotation.x = 0.24;
      armL.shoulder.rotation.set(-1.15 - reach * 0.55, 0.15, -0.18);
      armR.shoulder.rotation.set(-1.15 - reach * 0.55, -0.15, 0.18);
      armL.elbow.rotation.set(-0.45, 0, 0);
      armR.elbow.rotation.set(-0.45, 0, 0);
      head.rotation.x = -0.15 * reach;
      setExpression('happy');
    } else if (poseName === 'liftEasy') {
      const curl = 0.5 + 0.5 * Math.sin(t * 3.8);
      groundStanding(0.08, 0.16, 0.16);
      legL.hip.rotation.set(-0.08, 0, -0.16);
      legR.hip.rotation.set(-0.08, 0, 0.16);
      legL.knee.rotation.x = 0.16;
      legR.knee.rotation.x = 0.16;
      torso.rotation.x = -0.05;
      armL.shoulder.rotation.set(-0.25 - curl * 2.2, 0, -0.32);
      armR.shoulder.rotation.set(-0.25 - curl * 2.2, 0, 0.32);
      armL.elbow.rotation.set(-1.2 + curl * 0.7, 0, 0);
      armR.elbow.rotation.set(-1.2 + curl * 0.7, 0, 0);
      head.rotation.y = Math.sin(t * 1.5) * 0.1;
      setExpression('proud');
    } else if (poseName === 'victoryPodium') {
      const bounce = Math.abs(Math.sin(t * 5.2)) * 0.09;
      const cheer = Math.sin(t * 6.0) * 0.14;
      groundStanding(0.06, 0.12, 0.16);
      pelvis.position.y += bounce;
      torso.rotation.x = -0.08;
      legL.hip.rotation.set(-0.06, 0, -0.16);
      legR.hip.rotation.set(-0.06, 0, 0.16);
      legL.knee.rotation.x = 0.12;
      legR.knee.rotation.x = 0.12;
      // Arms raised in triumphant V!
      armL.shoulder.rotation.set(-2.78 + cheer, 0, -0.48);
      armR.shoulder.rotation.set(-2.78 - cheer, 0, 0.48);
      armL.elbow.rotation.set(-0.18, 0, 0);
      armR.elbow.rotation.set(-0.18, 0, 0);
      head.rotation.x = -0.14;
      setExpression('proud');
    } else if (poseName === 'holdSign') {
      const hop = Math.abs(Math.sin(t * 6.5)) * 0.16;
      groundStanding(0.10, 0.20, 0.18);
      pelvis.position.y += hop;
      legL.hip.rotation.set(-0.10, 0, -0.18);
      legR.hip.rotation.set(-0.10, 0, 0.18);
      legL.knee.rotation.x = 0.20;
      legR.knee.rotation.x = 0.20;
      armL.shoulder.rotation.set(-2.75, 0, -0.25);
      armR.shoulder.rotation.set(-2.75, 0, 0.25);
      armL.elbow.rotation.set(-0.15, 0, 0);
      armR.elbow.rotation.set(-0.15, 0, 0);
      head.rotation.y = Math.sin(t * 4.0) * 0.1;
      setExpression('excited');
    }
  }

  return rig;
}
