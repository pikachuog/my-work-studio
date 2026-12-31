// stickman_3d.js — Articulated True 3D Stickman Builder for nye_midnight_scroll
import * as THREE from './three.module.js';

function makePhoneTexture(mode, t) {
  const c = document.createElement('canvas');
  c.width = 128;
  c.height = 224;
  const ctx = c.getContext('2d');
  if (mode === 'dead') {
    ctx.fillStyle = '#07090e';
    ctx.fillRect(0, 0, 128, 224);
    // faint glass sheen
    ctx.strokeStyle = 'rgba(255,255,255,0.08)';
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.moveTo(16, 40);
    ctx.lineTo(112, 16);
    ctx.stroke();
    return c;
  }
  if (mode === 'low_battery') {
    ctx.fillStyle = '#09060a';
    ctx.fillRect(0, 0, 128, 224);
    const pulse = 0.55 + 0.45 * Math.sin(t * 14.0);
    ctx.strokeStyle = `rgba(255, 42, 60, ${pulse})`;
    ctx.fillStyle = `rgba(255, 42, 60, ${pulse})`;
    // battery outline
    ctx.lineWidth = 6;
    ctx.strokeRect(24, 72, 74, 42);
    ctx.fillRect(98, 84, 8, 18);
    // tiny red bar
    ctx.fillRect(30, 78, 10, 30);
    // 1% text
    ctx.font = 'bold 34px Arial, sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('1%', 64, 160);
    return c;
  }
  // 'feed' — glowing blue social media scroll feed
  const grad = ctx.createLinearGradient(0, 0, 0, 224);
  grad.addColorStop(0, '#2a7bff');
  grad.addColorStop(0.5, '#1954cc');
  grad.addColorStop(1, '#123688');
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, 128, 224);
  const scroll = (t * 95) % 90;
  for (let i = -1; i < 4; i++) {
    const y = i * 90 - scroll + 16;
    ctx.fillStyle = 'rgba(210, 235, 255, 0.25)';
    ctx.fillRect(12, y, 104, 54);
    ctx.fillStyle = 'rgba(255, 255, 255, 0.65)';
    ctx.fillRect(18, y + 60, 72, 7);
    ctx.fillStyle = 'rgba(180, 220, 255, 0.45)';
    ctx.fillRect(18, y + 71, 48, 6);
  }
  // notification dot
  ctx.fillStyle = '#ff3b5c';
  ctx.beginPath();
  ctx.arc(106, 20, 8, 0, Math.PI * 2);
  ctx.fill();
  return c;
}

export function createPhoneProp() {
  const group = new THREE.Group();
  const bodyMat = new THREE.MeshStandardMaterial({
    color: 0x161a24,
    roughness: 0.3,
    metalness: 0.65,
  });
  const body = new THREE.Mesh(new THREE.BoxGeometry(0.11, 0.19, 0.016), bodyMat);
  body.castShadow = true;
  group.add(body);

  const canvas = makePhoneTexture('feed', 0);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  const screenMat = new THREE.MeshBasicMaterial({ map: tex });
  const screen = new THREE.Mesh(new THREE.PlaneGeometry(0.096, 0.172), screenMat);
  screen.position.z = 0.009;
  group.add(screen);

  const glowLight = new THREE.PointLight(0x4da3ff, 1.35, 2.2, 1.6);
  glowLight.position.set(0, 0, 0.12);
  group.add(glowLight);

  group.userData.updateScreen = (mode, t) => {
    const nextCanvas = makePhoneTexture(mode, t);
    screenMat.map.image = nextCanvas;
    screenMat.map.needsUpdate = true;
    if (mode === 'feed') {
      glowLight.color.setHex(0x4da3ff);
      glowLight.intensity = 1.45 + 0.25 * Math.sin(t * 7.0);
    } else if (mode === 'low_battery') {
      glowLight.color.setHex(0xff2a3c);
      glowLight.intensity = 0.9 + 0.7 * Math.sin(t * 14.0);
    } else {
      glowLight.intensity = 0.0;
    }
  };
  return group;
}

export function createSparklerProp() {
  const group = new THREE.Group();
  const stick = new THREE.Mesh(
    new THREE.CylinderGeometry(0.006, 0.006, 0.34, 8),
    new THREE.MeshStandardMaterial({ color: 0x6b6f78, metalness: 0.7, roughness: 0.35 })
  );
  stick.position.y = 0.17;
  group.add(stick);

  const tipGroup = new THREE.Group();
  tipGroup.position.y = 0.34;
  group.add(tipGroup);

  const core = new THREE.Mesh(
    new THREE.SphereGeometry(0.026, 10, 10),
    new THREE.MeshBasicMaterial({ color: 0xfff5c0 })
  );
  tipGroup.add(core);

  const sparks = [];
  const sparkMat = new THREE.MeshBasicMaterial({ color: 0xffc845 });
  const sparkGeo = new THREE.BoxGeometry(0.008, 0.055, 0.008);
  for (let i = 0; i < 14; i++) {
    const m = new THREE.Mesh(sparkGeo, sparkMat);
    const phi = (i * 2.39996) % (Math.PI * 2);
    const theta = 0.35 + (i % 5) * 0.45;
    m.userData.dir = new THREE.Vector3(
      Math.sin(theta) * Math.cos(phi),
      Math.cos(theta),
      Math.sin(theta) * Math.sin(phi)
    );
    m.userData.phase = i * 0.37;
    tipGroup.add(m);
    sparks.push(m);
  }

  const light = new THREE.PointLight(0xffca55, 1.8, 3.2, 1.5);
  tipGroup.add(light);

  group.userData.setLit = (lit, t = 0) => {
    tipGroup.visible = lit;
    if (!lit) return;
    const pulse = 0.85 + 0.3 * Math.sin(t * 28.0);
    core.scale.setScalar(pulse);
    light.intensity = 1.9 + 0.55 * Math.sin(t * 32.0);
    for (let i = 0; i < sparks.length; i++) {
      const sp = sparks[i];
      const prog = ((t * 3.8 + sp.userData.phase) % 1.0);
      const dist = 0.025 + prog * 0.14;
      sp.position.copy(sp.userData.dir).multiplyScalar(dist);
      sp.lookAt(sp.position.clone().multiplyScalar(2));
      const sc = Math.sin(prog * Math.PI);
      sp.scale.set(sc, sc * 1.3, sc);
    }
  };
  group.userData.setLit(false, 0);
  return group;
}

export function createCocoaMug(colorHex = 0x3b4d6b) {
  const group = new THREE.Group();
  const cupMat = new THREE.MeshStandardMaterial({ color: colorHex, roughness: 0.32, metalness: 0.08 });
  const cup = new THREE.Mesh(new THREE.CylinderGeometry(0.052, 0.046, 0.11, 16), cupMat);
  cup.position.y = 0.055;
  cup.castShadow = true;
  cup.receiveShadow = true;
  group.add(cup);

  const handle = new THREE.Mesh(new THREE.TorusGeometry(0.032, 0.009, 8, 14, Math.PI), cupMat);
  handle.position.set(0.05, 0.058, 0);
  handle.rotation.z = -Math.PI / 2;
  group.add(handle);

  const cocoa = new THREE.Mesh(
    new THREE.CircleGeometry(0.047, 14),
    new THREE.MeshStandardMaterial({ color: 0x4b2814, roughness: 0.2 })
  );
  cocoa.rotation.x = -Math.PI / 2;
  cocoa.position.y = 0.104;
  group.add(cocoa);

  // Steam puffs
  const steamGroup = new THREE.Group();
  steamGroup.position.y = 0.12;
  group.add(steamGroup);
  const puffs = [];
  const puffGeo = new THREE.SphereGeometry(0.024, 8, 8);
  for (let i = 0; i < 6; i++) {
    const mat = new THREE.MeshBasicMaterial({
      color: 0xffffff,
      transparent: true,
      opacity: 0.32,
      depthWrite: false,
    });
    const p = new THREE.Mesh(puffGeo, mat);
    p.userData.offset = i / 6;
    steamGroup.add(p);
    puffs.push(p);
  }
  group.userData.updateSteam = (active, t) => {
    steamGroup.visible = active;
    if (!active) return;
    for (let i = 0; i < puffs.length; i++) {
      const p = puffs[i];
      const u = (t * 0.45 + p.userData.offset) % 1.0;
      p.position.y = u * 0.34;
      p.position.x = Math.sin(u * 5.0 + i) * 0.028;
      p.position.z = Math.cos(u * 4.0 + i) * 0.02;
      const sc = 0.65 + u * 1.45;
      p.scale.setScalar(sc);
      p.material.opacity = Math.sin(u * Math.PI) * 0.36;
    }
  };
  return group;
}

export function createStickman3D({
  bodyColor = 0xf4f2ee,
  scarfColor = 0xd92638,
  jointColor = 0xe3e0da,
  heightScale = 1.0,
} = {}) {
  const root = new THREE.Group();
  root.scale.setScalar(heightScale);

  const bodyMat = new THREE.MeshStandardMaterial({
    color: bodyColor,
    roughness: 0.38,
    metalness: 0.06,
  });
  const jointMat = new THREE.MeshStandardMaterial({
    color: jointColor,
    roughness: 0.42,
    metalness: 0.08,
  });
  const eyeMat = new THREE.MeshStandardMaterial({
    color: 0x12151e,
    roughness: 0.2,
    metalness: 0.1,
  });
  const scarfMat = new THREE.MeshStandardMaterial({
    color: scarfColor,
    roughness: 0.72,
    metalness: 0.02,
  });

  // Dimensions (meters)
  const thighLen = 0.39;
  const shinLen = 0.38;
  const footH = 0.05;
  const torsoLen = 0.44;
  const upperArmLen = 0.27;
  const forearmLen = 0.26;
  const standPelvisY = thighLen + shinLen + footH; // 0.82

  const pelvis = new THREE.Group();
  pelvis.position.y = standPelvisY;
  root.add(pelvis);

  const pelvisMesh = new THREE.Mesh(new THREE.SphereGeometry(0.062, 14, 12), jointMat);
  pelvisMesh.castShadow = true;
  pelvis.add(pelvisMesh);

  // Spine / Torso
  const spine = new THREE.Group();
  pelvis.add(spine);

  const torsoMesh = new THREE.Mesh(new THREE.CapsuleGeometry(0.056, torsoLen - 0.11, 8, 16), bodyMat);
  torsoMesh.position.y = torsoLen * 0.5;
  torsoMesh.castShadow = true;
  torsoMesh.receiveShadow = true;
  spine.add(torsoMesh);

  // Chest / Shoulder Bar
  const chest = new THREE.Group();
  chest.position.y = torsoLen;
  spine.add(chest);

  const shoulderBar = new THREE.Mesh(new THREE.CapsuleGeometry(0.036, 0.20, 6, 12), bodyMat);
  shoulderBar.rotation.z = Math.PI / 2;
  shoulderBar.castShadow = true;
  chest.add(shoulderBar);

  // Scarf Collar + Dynamic Tail
  const scarfCollar = new THREE.Mesh(new THREE.TorusGeometry(0.088, 0.038, 10, 20), scarfMat);
  scarfCollar.rotation.x = Math.PI / 2;
  scarfCollar.position.y = 0.04;
  scarfCollar.castShadow = true;
  chest.add(scarfCollar);

  const scarfTailPivot = new THREE.Group();
  scarfTailPivot.position.set(0.065, 0.03, 0.06);
  chest.add(scarfTailPivot);

  const tailSeg1 = new THREE.Mesh(new THREE.BoxGeometry(0.068, 0.22, 0.026), scarfMat);
  tailSeg1.position.y = -0.11;
  tailSeg1.castShadow = true;
  scarfTailPivot.add(tailSeg1);

  const scarfTail2Pivot = new THREE.Group();
  scarfTail2Pivot.position.y = -0.21;
  scarfTailPivot.add(scarfTail2Pivot);

  const tailSeg2 = new THREE.Mesh(new THREE.BoxGeometry(0.072, 0.17, 0.024), scarfMat);
  tailSeg2.position.y = -0.085;
  tailSeg2.castShadow = true;
  scarfTail2Pivot.add(tailSeg2);

  // Neck & Head
  const neck = new THREE.Group();
  neck.position.y = 0.07;
  chest.add(neck);

  const head = new THREE.Mesh(new THREE.SphereGeometry(0.142, 24, 20), bodyMat);
  head.position.y = 0.145;
  head.castShadow = true;
  head.receiveShadow = true;
  neck.add(head);

  // Expressive Eyes + Brows (facing +Z in local rig space!)
  const eyeGeo = new THREE.SphereGeometry(0.022, 12, 10);
  const catchGeo = new THREE.SphereGeometry(0.007, 8, 8);
  const catchMat = new THREE.MeshBasicMaterial({ color: 0xffffff });

  const leftEye = new THREE.Mesh(eyeGeo, eyeMat);
  leftEye.position.set(-0.048, 0.155, 0.128);
  leftEye.scale.set(1.0, 1.25, 0.7);
  neck.add(leftEye);
  const leftCatch = new THREE.Mesh(catchGeo, catchMat);
  leftCatch.position.set(-0.042, 0.163, 0.142);
  neck.add(leftCatch);

  const rightEye = new THREE.Mesh(eyeGeo, eyeMat);
  rightEye.position.set(0.048, 0.155, 0.128);
  rightEye.scale.set(1.0, 1.25, 0.7);
  neck.add(rightEye);
  const rightCatch = new THREE.Mesh(catchGeo, catchMat);
  rightCatch.position.set(0.054, 0.163, 0.142);
  neck.add(rightCatch);

  const browGeo = new THREE.BoxGeometry(0.046, 0.011, 0.012);
  const leftBrow = new THREE.Mesh(browGeo, eyeMat);
  leftBrow.position.set(-0.048, 0.194, 0.132);
  neck.add(leftBrow);

  const rightBrow = new THREE.Mesh(browGeo, eyeMat);
  rightBrow.position.set(0.048, 0.194, 0.132);
  neck.add(rightBrow);

  // Arms builder
  function makeArm(side) {
    const sx = side === 'L' ? -0.145 : 0.145;
    const shoulder = new THREE.Group();
    shoulder.position.set(sx, 0, 0);
    chest.add(shoulder);

    const sJoint = new THREE.Mesh(new THREE.SphereGeometry(0.042, 12, 10), jointMat);
    sJoint.castShadow = true;
    shoulder.add(sJoint);

    const uArm = new THREE.Mesh(new THREE.CapsuleGeometry(0.034, upperArmLen - 0.068, 6, 12), bodyMat);
    uArm.position.y = -upperArmLen * 0.5;
    uArm.castShadow = true;
    shoulder.add(uArm);

    const elbow = new THREE.Group();
    elbow.position.y = -upperArmLen;
    shoulder.add(elbow);

    const eJoint = new THREE.Mesh(new THREE.SphereGeometry(0.037, 10, 10), jointMat);
    eJoint.castShadow = true;
    elbow.add(eJoint);

    const fArm = new THREE.Mesh(new THREE.CapsuleGeometry(0.031, forearmLen - 0.062, 6, 12), bodyMat);
    fArm.position.y = -forearmLen * 0.5;
    fArm.castShadow = true;
    elbow.add(fArm);

    const wrist = new THREE.Group();
    wrist.position.y = -forearmLen;
    elbow.add(wrist);

    const hand = new THREE.Mesh(new THREE.SphereGeometry(0.041, 12, 10), bodyMat);
    hand.castShadow = true;
    wrist.add(hand);

    return { shoulder, elbow, wrist };
  }

  // Legs builder
  function makeLeg(side) {
    const sx = side === 'L' ? -0.095 : 0.095;
    const hip = new THREE.Group();
    hip.position.set(sx, -0.02, 0);
    pelvis.add(hip);

    const hJoint = new THREE.Mesh(new THREE.SphereGeometry(0.046, 12, 10), jointMat);
    hJoint.castShadow = true;
    hip.add(hJoint);

    const thigh = new THREE.Mesh(new THREE.CapsuleGeometry(0.040, thighLen - 0.08, 6, 12), bodyMat);
    thigh.position.y = -thighLen * 0.5;
    thigh.castShadow = true;
    hip.add(thigh);

    const knee = new THREE.Group();
    knee.position.y = -thighLen;
    hip.add(knee);

    const kJoint = new THREE.Mesh(new THREE.SphereGeometry(0.041, 10, 10), jointMat);
    kJoint.castShadow = true;
    knee.add(kJoint);

    const shin = new THREE.Mesh(new THREE.CapsuleGeometry(0.035, shinLen - 0.07, 6, 12), bodyMat);
    shin.position.y = -shinLen * 0.5;
    shin.castShadow = true;
    knee.add(shin);

    const ankle = new THREE.Group();
    ankle.position.y = -shinLen;
    knee.add(ankle);

    // Rounded shoe/foot whose bottom sits at y = -footH
    const foot = new THREE.Mesh(new THREE.CapsuleGeometry(0.038, 0.075, 6, 10), jointMat);
    foot.rotation.x = Math.PI / 2;
    foot.position.set(0, -0.012, 0.038);
    foot.castShadow = true;
    ankle.add(foot);

    return { hip, knee, ankle };
  }

  const armL = makeArm('L');
  const armR = makeArm('R');
  const legL = makeLeg('L');
  const legR = makeLeg('R');

  function resetJoints() {
    pelvis.position.set(0, standPelvisY, 0);
    pelvis.rotation.set(0, 0, 0);
    spine.rotation.set(0, 0, 0);
    chest.rotation.set(0, 0, 0);
    neck.rotation.set(0, 0, 0);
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
    leftBrow.rotation.z = 0;
    rightBrow.rotation.z = 0;
    leftBrow.position.y = 0.194;
    rightBrow.position.y = 0.194;
    leftEye.scale.set(1.0, 1.25, 0.7);
    rightEye.scale.set(1.0, 1.25, 0.7);
  }

  function setExpression(expr) {
    if (expr === 'happy') {
      leftBrow.position.y = 0.204;
      rightBrow.position.y = 0.204;
      leftBrow.rotation.z = 0.18;
      rightBrow.rotation.z = -0.18;
    } else if (expr === 'sad') {
      leftBrow.position.y = 0.196;
      rightBrow.position.y = 0.196;
      leftBrow.rotation.z = 0.32;
      rightBrow.rotation.z = -0.32;
      leftEye.scale.set(1.0, 0.9, 0.7);
      rightEye.scale.set(1.0, 0.9, 0.7);
    } else if (expr === 'shock') {
      leftBrow.position.y = 0.212;
      rightBrow.position.y = 0.212;
      leftEye.scale.set(1.25, 1.55, 0.7);
      rightEye.scale.set(1.25, 1.55, 0.7);
    } else if (expr === 'focused') {
      leftBrow.position.y = 0.186;
      rightBrow.position.y = 0.186;
      leftBrow.rotation.z = -0.16;
      rightBrow.rotation.z = 0.16;
    }
  }

  function groundStandingFeet() {
    // Keep lowest foot sole resting cleanly at y = 0 in root space
    root.updateMatrixWorld(true);
    const invRoot = new THREE.Matrix4().copy(root.matrixWorld).invert();
    const pL = new THREE.Vector3(0, -footH, 0.03).applyMatrix4(legL.ankle.matrixWorld).applyMatrix4(invRoot);
    const pR = new THREE.Vector3(0, -footH, 0.03).applyMatrix4(legR.ankle.matrixWorld).applyMatrix4(invRoot);
    const minY = Math.min(pL.y, pR.y);
    pelvis.position.y -= minY;
  }

  function setPose(pose, t = 0, opts = {}) {
    resetJoints();
    const wind = Math.sin(t * 2.6 + (opts.windOffset || 0)) * 0.16;
    scarfTailPivot.rotation.set(0.12 + wind * 0.5, 0, -0.12 + wind);
    scarfTail2Pivot.rotation.set(0.15 + wind * 0.7, 0, wind * 1.1);

    if (pose === 'walk_phone') {
      const cyc = t * 5.2;
      const s = Math.sin(cyc);
      legL.hip.rotation.x = s * 0.48;
      legL.knee.rotation.x = Math.max(0, -s) * 0.65;
      legR.hip.rotation.x = -s * 0.48;
      legR.knee.rotation.x = Math.max(0, s) * 0.65;
      spine.rotation.x = 0.28;
      neck.rotation.x = 0.36;
      armL.shoulder.rotation.set(-0.85, 0, 0.22);
      armL.elbow.rotation.set(-0.95, 0, 0);
      armR.shoulder.rotation.set(-0.85, 0, -0.22);
      armR.elbow.rotation.set(-0.95, 0, 0);
      setExpression('focused');
      groundStandingFeet();
    } else if (pose === 'walk') {
      const cyc = t * 5.4;
      const s = Math.sin(cyc);
      legL.hip.rotation.x = s * 0.52;
      legL.knee.rotation.x = Math.max(0, -s) * 0.68;
      legR.hip.rotation.x = -s * 0.52;
      legR.knee.rotation.x = Math.max(0, s) * 0.68;
      armL.shoulder.rotation.x = -s * 0.42;
      armL.elbow.rotation.x = -0.28;
      armR.shoulder.rotation.x = s * 0.42;
      armR.elbow.rotation.x = -0.28;
      spine.rotation.x = 0.08;
      setExpression(opts.expr || 'neutral');
      groundStandingFeet();
    } else if (pose === 'sprint') {
      const cyc = t * 11.5;
      const s = Math.sin(cyc);
      legL.hip.rotation.x = s * 0.85;
      legL.knee.rotation.x = Math.max(0, -s) * 1.15 + 0.15;
      legR.hip.rotation.x = -s * 0.85;
      legR.knee.rotation.x = Math.max(0, s) * 1.15 + 0.15;
      armL.shoulder.rotation.x = -s * 0.85;
      armL.elbow.rotation.x = -1.1;
      armR.shoulder.rotation.x = s * 0.85;
      armR.elbow.rotation.x = -1.1;
      spine.rotation.x = 0.34;
      neck.rotation.x = -0.18;
      scarfTailPivot.rotation.set(-0.55, 0, Math.sin(t * 14) * 0.16);
      scarfTail2Pivot.rotation.set(-0.35, 0, Math.cos(t * 16) * 0.22);
      setExpression('shock');
      groundStandingFeet();
    } else if (pose === 'wave_sky') {
      const w = Math.sin(t * 6.5);
      spine.rotation.x = -0.06;
      neck.rotation.set(-0.22, Math.sin(t * 1.5) * 0.18, 0);
      armR.shoulder.rotation.set(-2.55, 0, -0.35 + w * 0.28);
      armR.elbow.rotation.set(-0.35 + w * 0.15, 0, 0);
      armL.shoulder.rotation.set(-0.25, 0, 0.18);
      armL.elbow.rotation.set(-0.45, 0, 0);
      setExpression('happy');
      groundStandingFeet();
    } else if (pose === 'sit_scroll') {
      pelvis.position.set(0, 0.505, 0);
      legL.hip.rotation.set(-1.43, 0.08, 0);
      legL.knee.rotation.set(1.43, 0, 0);
      legR.hip.rotation.set(-1.43, -0.08, 0);
      legR.knee.rotation.set(1.43, 0, 0);
      spine.rotation.x = 0.34;
      neck.rotation.x = 0.36;
      // Holding phone in both hands, right thumb scrolling
      armL.shoulder.rotation.set(-0.92, 0.22, 0.12);
      armL.elbow.rotation.set(-0.95, 0, 0);
      armR.shoulder.rotation.set(-0.92, -0.22, -0.12);
      armR.elbow.rotation.set(-0.95 + Math.sin(t * 8.0) * 0.06, 0, 0);
      if (opts.dismissWave) {
        const w = Math.sin(t * 10.0) * 0.22;
        armR.shoulder.rotation.set(-1.35, -0.55, -0.45 + w);
        armR.elbow.rotation.set(-0.55, 0, 0);
      }
      setExpression('focused');
    } else if (pose === 'sit_offer') {
      pelvis.position.set(0, 0.505, 0);
      legL.hip.rotation.set(-1.43, 0.08, 0);
      legL.knee.rotation.set(1.43, 0, 0);
      legR.hip.rotation.set(-1.43, -0.08, 0);
      legR.knee.rotation.set(1.43, 0, 0);
      spine.rotation.set(0.16, 0.22, 0);
      neck.rotation.set(-0.04, 0.18, 0.08);
      armL.shoulder.rotation.set(-1.18, 0.32, 0.18);
      armL.elbow.rotation.set(-0.45, 0, 0);
      armR.shoulder.rotation.set(-0.45, 0, -0.14);
      armR.elbow.rotation.set(-0.65, 0, 0);
      setExpression(opts.expr || 'happy');
    } else if (pose === 'sit_sad') {
      pelvis.position.set(0, 0.505, 0);
      legL.hip.rotation.set(-1.43, 0.06, 0);
      legL.knee.rotation.set(1.43, 0, 0);
      legR.hip.rotation.set(-1.43, -0.06, 0);
      legR.knee.rotation.set(1.43, 0, 0);
      spine.rotation.set(0.24, 0.06, 0);
      neck.rotation.set(0.35, 0.0, 0.06);
      armL.shoulder.rotation.set(-0.42, 0, 0.12);
      armL.elbow.rotation.set(-0.65, 0, 0);
      armR.shoulder.rotation.set(-0.42, 0, -0.12);
      armR.elbow.rotation.set(-0.65, 0, 0);
      setExpression('sad');
    } else if (pose === 'sit_shock') {
      pelvis.position.set(0, 0.505, 0);
      legL.hip.rotation.set(-1.43, 0.08, 0);
      legL.knee.rotation.set(1.43, 0, 0);
      legR.hip.rotation.set(-1.43, -0.08, 0);
      legR.knee.rotation.set(1.43, 0, 0);
      const lookRight = opts.lookRight || 0; // 0 -> looking at phone, 1 -> looking right at empty chair, 2 -> whipping back
      spine.rotation.set(0.30 * (1 - Math.min(1, lookRight)), -lookRight * 0.42, 0);
      neck.rotation.set(0.32 * (1 - Math.min(1, lookRight)), -lookRight * 0.65, 0);
      armL.shoulder.rotation.set(-0.88, 0.2, 0.12);
      armL.elbow.rotation.set(-0.92, 0, 0);
      armR.shoulder.rotation.set(-0.88, -0.2, -0.12);
      armR.elbow.rotation.set(-0.92, 0, 0);
      setExpression('shock');
    } else if (pose === 'railing_celebrate') {
      const ph = opts.phase || 0;
      const sway = Math.sin(t * 4.2 + ph);
      const bounce = Math.abs(Math.sin(t * 5.2 + ph)) * 0.05;
      legL.hip.rotation.x = -bounce * 2.2;
      legL.knee.rotation.x = bounce * 4.2;
      legR.hip.rotation.x = -bounce * 2.2;
      legR.knee.rotation.x = bounce * 4.2;
      spine.rotation.set(-0.08, sway * 0.08, sway * 0.07);
      neck.rotation.set(-0.30 + bounce * 0.6, sway * 0.16, 0);
      scarfTailPivot.rotation.set(-0.22 + Math.sin(t * 8.0 + ph) * 0.16, 0, sway * 0.22);
      scarfTail2Pivot.rotation.set(-0.18 + Math.cos(t * 9.0 + ph) * 0.2, 0, sway * 0.28);
      // Raise sparkler hand high and wave joyfully!
      const side = opts.sparklerSide || 'R';
      if (side === 'R') {
        armR.shoulder.rotation.set(-2.52, 0, -0.32 + Math.sin(t * 8.2) * 0.34);
        armR.elbow.rotation.set(-0.28 + Math.cos(t * 8.2) * 0.14, 0, 0);
        armL.shoulder.rotation.set(-0.82, 0.26, 0.24);
        armL.elbow.rotation.set(-0.72, 0, 0);
      } else {
        armL.shoulder.rotation.set(-2.52, 0, 0.32 + Math.sin(t * 8.2 + 1.1) * 0.34);
        armL.elbow.rotation.set(-0.28 + Math.cos(t * 8.2 + 1.1) * 0.14, 0, 0);
        armR.shoulder.rotation.set(-0.82, -0.26, -0.24);
        armR.elbow.rotation.set(-0.72, 0, 0);
      }
      setExpression('happy');
      groundStandingFeet();
    } else {
      // default stand
      spine.rotation.x = 0.02;
      armL.shoulder.rotation.z = 0.12;
      armR.shoulder.rotation.z = -0.12;
      setExpression(opts.expr || 'neutral');
      groundStandingFeet();
    }
  }

  return {
    root,
    pelvis,
    spine,
    chest,
    neck,
    armL,
    armR,
    legL,
    legR,
    rightHandSocket: armR.wrist,
    leftHandSocket: armL.wrist,
    setPose,
  };
}
