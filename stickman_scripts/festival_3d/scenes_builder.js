/**
 * V2 Dynamic Cinematic Roblox-Style 3D Scenes (35+ @onca_yt-style cuts & continuous R15 acting!)
 * Every 12-13s clip contains 4 distinct camera cuts (wide, tracking, OTS prop CU, tight face CU)
 * and EVERY character moves continuously (walking, running, dancing, blinking, waving, opening, cheering).
 */

import * as THREE from './node_modules/three/build/three.module.js';
import { createRobloxCharacter } from './character_builder.js';

const lerp = (a, b, t) => a + (b - a) * Math.max(0, Math.min(1, t));
const clamp = (x, lo = 0, hi = 1) => Math.max(lo, Math.min(hi, x));

function mat(color, rough = 0.72, metal = 0.05, emissive = 0x000000, eInt = 0.0) {
  return new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: metal, emissive, emissiveIntensity: eInt });
}

function addBox(parent, w, h, d, color, x, y, z, rough = 0.72, emissive = 0x000000, eInt = 0) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat(color, rough, 0.05, emissive, eInt));
  m.position.set(x, y, z); m.castShadow = true; m.receiveShadow = true; parent.add(m); return m;
}

function addVillageHouses(parent, litWindows = true) {
  const specs = [
    [-16, -15, 7.5, 6.2, 6.5, 0x3A455E, 0x262335],
    [-7.5, -17, 7.0, 7.2, 6.0, 0x4A3D4D, 0x2A1F28],
    [1.5, -18, 7.8, 6.4, 6.4, 0x344652, 0x1F2730],
    [10.5, -16.5, 7.2, 6.8, 6.2, 0x494458, 0x242030],
    [19.0, -14.5, 7.0, 6.0, 6.0, 0x3A4558, 0x222634],
  ];
  for (const [x, z, w, h, d, wCol, rCol] of specs) {
    addBox(parent, w, h, d, wCol, x, h / 2, z, 0.85);
    const roof = new THREE.Mesh(new THREE.ConeGeometry(w * 0.78, 3.2, 4), mat(rCol, 0.82));
    roof.position.set(x, h + 1.6, z); roof.rotation.y = Math.PI / 4; roof.castShadow = true; parent.add(roof);
    for (const ox of [-w * 0.24, w * 0.24]) {
      const win = new THREE.Mesh(
        new THREE.BoxGeometry(1.3, 1.5, 0.14),
        litWindows ? mat(0xFFE082, 0.3, 0, 0xFFA726, 1.35) : mat(0x2B3648, 0.4)
      );
      win.position.set(x + ox, h * 0.56, z + d / 2 + 0.05); parent.add(win);
    }
    addBox(parent, 1.6, 2.8, 0.2, 0x2A1D18, x, 1.4, z + d / 2 + 0.06, 0.8);
  }
}

function addFestivalLights(parent, yHeight = 7.4, zPos = -5.5, span = 24) {
  const colors = [0xFFD166, 0xEF476F, 0x06D6A0, 0x38BDF8, 0xF59E0B];
  const pts = [];
  for (let i = 0; i <= 20; i++) {
    const u = i / 20;
    pts.push(new THREE.Vector3((u - 0.5) * span, yHeight - 1.5 * Math.sin(u * Math.PI), zPos));
  }
  const curve = new THREE.CatmullRomCurve3(pts);
  parent.add(new THREE.Mesh(new THREE.TubeGeometry(curve, 28, 0.04, 6, false), mat(0x1C1C22, 0.9)));
  const bulbs = [];
  for (let k = 1; k <= 9; k++) {
    const p = curve.getPoint(k / 10);
    const col = colors[k % colors.length];
    const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.28, 12, 10), mat(col, 0.2, 0, col, 2.2));
    bulb.position.set(p.x, p.y - 0.28, p.z); parent.add(bulb); bulbs.push(bulb);
    if (k % 2 === 0) {
      const pl = new THREE.PointLight(col, 24, 22, 1.45);
      pl.position.set(p.x, p.y - 0.5, p.z + 1.8); parent.add(pl);
    }
  }
  return bulbs;
}

function addGround(parent, color = 0x262B38, rough = 0.88) {
  const g = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), mat(color, rough));
  g.rotation.x = -Math.PI / 2; g.receiveShadow = true; parent.add(g); return g;
}

function makeGiftBox(col = 0xDC2626) {
  const g = new THREE.Group();
  addBox(g, 0.95, 0.85, 0.95, col, 0, 0, 0, 0.45);
  addBox(g, 1.0, 0.16, 0.2, 0xFACC15, 0, 0, 0, 0.35);
  addBox(g, 0.2, 0.16, 1.0, 0xFACC15, 0, 0, 0, 0.35);
  return g;
}

// ---------- CLIP 1: FESTIVAL NIGHT (4 dynamic cuts + dancing + gift handover + LOCK CU!) ----------
export function buildScene1(scene) {
  scene.background = new THREE.Color(0x0B1020);
  scene.fog = new THREE.FogExp2(0x0B1020, 0.020);
  const g = new THREE.Group();
  addGround(g, 0x252A38);
  addVillageHouses(g, true);
  const bulbs = addFestivalLights(g, 8.2, -3.5, 26);
  addFestivalLights(g, 7.6, -9.0, 28);
  addBox(g, 11.0, 1.2, 5.2, 0x5A3A24, 0, 0.6, -10.5, 0.82);
  addBox(g, 11.2, 0.3, 5.4, 0x7A4F30, 0, 1.25, -10.5, 0.78);
  addBox(g, 10.8, 0.9, 0.4, 0xB45309, 0, 6.2, -12.6, 0.6, 0xF59E0B, 0.35);

  g.add(new THREE.HemisphereLight(0x475569, 0x1E1B24, 0.95));
  const rim = new THREE.DirectionalLight(0x38BDF8, 1.5); rim.position.set(-4, 6, 8); rim.castShadow = true; g.add(rim);

  const dancers = [
    createRobloxCharacter('mother', 'happy'),
    createRobloxCharacter('ben', 'happy'),
    createRobloxCharacter('kid_g', 'happy'),
    createRobloxCharacter('brother', 'happy'),
  ];
  const dPos = [[-4.8, -4.4], [-2.8, -4.8], [3.2, -4.6], [5.0, -5.2]];
  dancers.forEach((c, i) => { c.position.set(dPos[i][0], 0, dPos[i][1]); g.add(c); });

  const carter = createRobloxCharacter('carter', 'smile_creepy');
  carter.position.set(-1.0, 0, -8.2); g.add(carter);
  const gift = makeGiftBox(); gift.position.set(0, -0.3, 0.4); carter.userData.rightHandSocket.add(gift);

  const liam = createRobloxCharacter('liam', 'smile_creepy');
  liam.position.set(2.4, 0, -7.8); g.add(liam);

  const enoch = createRobloxCharacter('enoch', 'serious');
  enoch.position.set(0, 0, 2.2); g.add(enoch);

  scene.add(g);
  return {
    update(t) {
      dancers.forEach((c, i) => c.userData.animateDance(t * 6.0 + i * 1.1));
      bulbs.forEach((b, i) => b.material.emissiveIntensity = 1.9 + 0.6 * Math.sin(t * 4.0 + i));
      // Carter walks forward offering gift box!
      carter.position.z = lerp(-9.0, -6.2, clamp(t / 6.0));
      carter.userData.animateWalk(t * 4.2, false);
      carter.userData.rightArmPivot.rotation.x = -1.1;
      // Liam prowls & turns head menacingly toward camera
      liam.userData.animateIdle(t, 2.2);
      liam.userData.headGroup.rotation.y = Math.sin(t * 1.5) * 0.45;
      // Enoch stares serious, breathing & blinking, then determined on LOCK!
      enoch.userData.animateIdle(t, 0.4);
      enoch.userData.setExpression(t > 3.6 ? 'determined' : 'serious', false);
      enoch.userData.headGroup.rotation.y = (t > 3.6 && t < 5.3) ? Math.sin(t * 6.0) * 0.06 : Math.sin(t * 0.9) * 0.14;
    },
    cam(t) {
      if (t < 3.6) return { pos: [Math.sin(t * 0.8) * 1.8, 4.1, 12.6 - t * 0.5], look: [0, 3.2, -1.2] };
      if (t < 5.25) return { pos: [0.0, 4.35, 6.2 - (t - 3.6) * 0.55], look: [0, 4.25, 2.2] }; // LOCK! LOCK! LOCK! tight face CU!
      if (t < 9.2) return { pos: [-5.5 + (t - 5.25) * 2.2, 3.6, 8.8], look: [0.4, 3.2, -4.5] }; // Tracking crowd & Carter!
      return { pos: [2.8, 2.7, 7.6 - (t - 9.2) * 0.4], look: [0, 3.6, 0.8] }; // Low-angle ominous hero reveal
    },
  };
}

// ---------- CLIP 2: MORNING DISAPPEARANCE (crying mom + shaking elders + marching angry Enoch!) ----------
export function buildScene2(scene) {
  scene.background = new THREE.Color(0x64748B);
  scene.fog = new THREE.FogExp2(0x64748B, 0.025);
  const g = new THREE.Group();
  addGround(g, 0x475569, 0.92);
  addVillageHouses(g, false);
  const sun = new THREE.DirectionalLight(0xDCE6F2, 1.6); sun.position.set(-8, 12, 8); sun.castShadow = true; g.add(sun);
  g.add(new THREE.HemisphereLight(0x94A3B8, 0x334155, 1.15));

  const box = makeGiftBox(); box.position.set(-2.9, 0.42, 1.0); box.rotation.z = 0.28; g.add(box);

  const mom = createRobloxCharacter('mother', 'crying');
  mom.position.set(-1.1, -0.65, 0.2); mom.rotation.y = 0.22; g.add(mom);

  const elder1 = createRobloxCharacter('elder', 'elder');
  elder1.position.set(2.4, 0, -1.4); elder1.rotation.y = -0.95; g.add(elder1);
  const elder2 = createRobloxCharacter('thompson', 'sad');
  elder2.position.set(4.4, 0, -2.0); elder2.rotation.y = -1.15; g.add(elder2);

  const enoch = createRobloxCharacter('enoch', 'serious');
  enoch.position.set(-4.2, 0, 3.2); enoch.rotation.y = 0.35; g.add(enoch);

  scene.add(g);
  return {
    update(t) {
      // Crying mom sobs & rocks shoulders waving hands near face!
      mom.userData.leftLegPivot.rotation.x = -1.2; mom.userData.rightLegPivot.rotation.x = -1.2;
      mom.userData.leftArmPivot.rotation.x = -1.35 + Math.sin(t * 7.5) * 0.12;
      mom.userData.rightArmPivot.rotation.x = -1.35 + Math.cos(t * 7.5) * 0.12;
      mom.userData.leftElbowPivot.rotation.x = -0.9; mom.userData.rightElbowPivot.rotation.x = -0.9;
      mom.userData.headGroup.rotation.x = 0.22 + Math.sin(t * 7.0) * 0.08;
      // Elders slowly shake heads NO & turn away!
      elder1.userData.animateIdle(t, 1.0);
      elder1.userData.headGroup.rotation.y = Math.sin(t * 3.0) * 0.32;
      elder2.userData.animateIdle(t, 2.5);
      elder2.rotation.y = -1.15 - clamp((t - 4.0) / 4.0) * 0.7;
      // Enoch marches forward aggressively -> switches to ANGRY expression!
      const wp = clamp((t - 6.0) / 3.5);
      enoch.position.x = lerp(-4.2, -1.6, wp);
      enoch.position.z = lerp(3.2, 2.2, wp);
      if (wp > 0 && wp < 1) enoch.userData.animateWalk(t * 6.5, false);
      else enoch.userData.animateIdle(t, 0.2);
      if (t > 8.6) {
        enoch.userData.setExpression('angry', false);
        enoch.userData.rightArmPivot.rotation.x = -0.85;
        enoch.userData.rightElbowPivot.rotation.x = -0.85;
      }
    },
    cam(t) {
      if (t < 3.8) return { pos: [-2.4 + t * 0.35, 3.0, 6.8], look: [-1.4, 2.2, 0.4] }; // Box -> crying mom CU
      if (t < 7.2) return { pos: [0.6, 3.9, 6.6], look: [3.2, 3.5, -1.6] }; // Elders shaking heads
      if (t < 9.6) return { pos: [-3.2, 3.6, 8.8], look: [-2.0, 3.4, 2.0] }; // Tracking angry Enoch march
      return { pos: [-0.8, 3.7, 5.2 - (t - 9.6) * 0.28], look: [-1.6, 4.1, 2.2] }; // Tight angry face CU!
    },
  };
}

// ---------- CLIP 3: SOFIA'S PHOTOS (dynamic photo cycling + shocked reaction cuts!) ----------
export function buildScene3(scene) {
  scene.background = new THREE.Color(0x0A0F1A);
  scene.fog = new THREE.FogExp2(0x0A0F1A, 0.028);
  const g = new THREE.Group();
  addGround(g, 0x1E2534, 0.85);
  addBox(g, 18, 10, 0.5, 0x1E2638, 0, 5, -5.5);
  addBox(g, 6.2, 2.0, 2.6, 0x3B281E, 0, 1.0, -2.5);

  // Dynamic photo screen canvas that switches across 3 years!
  const pc = document.createElement('canvas'); pc.width = 512; pc.height = 640;
  const pctx = pc.getContext('2d');
  const pTex = new THREE.CanvasTexture(pc); pTex.colorSpace = THREE.SRGBColorSpace;
  function paintPhoto(yr, kidCol, pulse) {
    pctx.fillStyle = '#0F172A'; pctx.fillRect(0, 0, 512, 640);
    pctx.fillStyle = '#F59E0B';
    for (let i = 0; i < 6; i++) { pctx.beginPath(); pctx.arc(52 + i * 82, 58, 16, 0, 7); pctx.fill(); }
    pctx.fillStyle = kidCol; pctx.fillRect(104, 300, 96, 170);
    pctx.fillStyle = '#E8BC96'; pctx.beginPath(); pctx.arc(152, 250, 48, 0, 7); pctx.fill();
    pctx.fillStyle = '#2E403B'; pctx.fillRect(286, 230, 128, 240);
    pctx.fillStyle = '#D9A787'; pctx.beginPath(); pctx.arc(350, 176, 56, 0, 7); pctx.fill();
    pctx.strokeStyle = '#EF4444'; pctx.lineWidth = 18;
    pctx.beginPath(); pctx.arc(350, 220, 112 + pulse * 10, 0, 7); pctx.stroke();
    pctx.fillStyle = '#5EEAD4'; pctx.font = 'bold 34px sans-serif'; pctx.textAlign = 'center';
    pctx.fillText(`FESTIVAL '${yr}`, 256, 520);
    pctx.fillStyle = '#FFFFFF'; pctx.font = 'bold 32px sans-serif';
    pctx.fillText('LIAM — EVERY YEAR', 256, 578);
    pTex.needsUpdate = true;
  }
  paintPhoto('23', '#10B981', 0);

  addBox(g, 3.2, 4.1, 0.22, 0x0B1220, 0, 4.1, -1.5, 0.25);
  const screen = new THREE.Mesh(new THREE.PlaneGeometry(2.9, 3.7), new THREE.MeshBasicMaterial({ map: pTex }));
  screen.position.set(0, 4.1, -1.36); g.add(screen);

  const phoneLight = new THREE.PointLight(0x38BDF8, 18, 16, 1.4); phoneLight.position.set(0, 4.2, 1.5); g.add(phoneLight);
  const warmFill = new THREE.DirectionalLight(0xFFF3D6, 1.15); warmFill.position.set(0, 6, 10); g.add(warmFill);
  g.add(new THREE.HemisphereLight(0x475569, 0x1E293B, 1.05));

  const enoch = createRobloxCharacter('enoch', 'serious');
  enoch.position.set(-2.5, 0, 1.4); enoch.rotation.y = 0.52; g.add(enoch);
  const sofia = createRobloxCharacter('sofia', 'serious');
  sofia.position.set(2.5, 0, 1.4); sofia.rotation.y = -0.52; g.add(sofia);

  scene.add(g);
  let lastYr = '';
  return {
    update(t) {
      const yr = t < 4.5 ? '23' : (t < 7.2 ? '24' : '25');
      const kc = yr === '23' ? '#10B981' : (yr === '24' ? '#F59E0B' : '#38BDF8');
      paintPhoto(yr, kc, Math.sin(t * 9.0));
      enoch.userData.animateIdle(t, 0.5);
      sofia.userData.animateIdle(t, 1.7);
      // Sofia lifts hand pointing at screen!
      sofia.userData.rightArmPivot.rotation.x = -1.2 + Math.sin(t * 3.0) * 0.1;
      sofia.userData.rightElbowPivot.rotation.x = -0.3;
      const shock = t > 4.2;
      enoch.userData.setExpression(shock ? 'shocked' : 'serious', false);
      sofia.userData.setExpression(shock ? 'shocked' : 'serious', false);
      if (t > 9.5) enoch.userData.headGroup.rotation.y = -0.35;
    },
    cam(t) {
      if (t < 3.4) return { pos: [0, 4.2, 9.6 - t * 0.4], look: [0, 3.7, -0.5] };
      if (t < 7.6) return { pos: [0, 4.15, 5.2 - Math.sin(t * 1.4) * 0.3], look: [0, 4.1, -1.4] }; // Photo swipe CU!
      if (t < 10.2) return { pos: [-1.4, 4.4, 5.0], look: [-2.5, 4.3, 1.4] }; // Shocked Enoch CU!
      return { pos: [1.4, 4.4, 5.0], look: [2.5, 4.3, 1.4] }; // Shocked Sofia CU!
    },
  };
}

// ---------- CLIP 4: ABANDONED SCHOOL & OPENING BOOK + THOMPSON CUT ----------
export function buildScene4(scene) {
  scene.background = new THREE.Color(0x111520);
  scene.fog = new THREE.FogExp2(0x111520, 0.026);
  const g = new THREE.Group();
  addGround(g, 0x292524, 0.94);
  addBox(g, 20, 11, 0.6, 0x33302E, 0, 5.5, -7);
  addBox(g, 7.5, 3.4, 0.2, 0x1E3A2F, 0, 5.2, -6.6);
  addBox(g, 4.4, 2.1, 2.8, 0x5C3A21, 0, 1.05, 0.2);

  // Opening leather book cover animation!
  const bc = document.createElement('canvas'); bc.width = 640; bc.height = 420;
  const ctx = bc.getContext('2d');
  ctx.fillStyle = '#EFE3C6'; ctx.fillRect(0, 0, 640, 420);
  ctx.strokeStyle = '#B8A07A'; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(320, 0); ctx.lineTo(320, 420); ctx.stroke();
  ctx.fillStyle = '#2B1F16'; ctx.font = 'bold 34px sans-serif'; ctx.fillText('MISSING', 60, 72); ctx.fillText('BEST DANCER', 348, 72);
  ctx.font = 'bold 30px monospace';
  ['1996 TOMAS', '2022 DANIEL', '2023 MAYA', '2024 LUCAS', '2025 BEN'].forEach((s, i) => {
    ctx.fillStyle = i === 4 ? '#DC2626' : '#3E2E22';
    ctx.fillText(s, 52, 146 + i * 54);
  });
  ctx.strokeStyle = '#DC2626'; ctx.lineWidth = 10; ctx.beginPath(); ctx.ellipse(158, 354, 128, 34, 0, 0, 7); ctx.stroke();
  const bTex = new THREE.CanvasTexture(bc); bTex.colorSpace = THREE.SRGBColorSpace;
  const page = new THREE.Mesh(new THREE.PlaneGeometry(3.4, 2.2), new THREE.MeshBasicMaterial({ map: bTex }));
  page.position.set(0, 2.14, 0.2); page.rotation.x = -Math.PI * 0.44; g.add(page);
  // Animated swinging leather book cover!
  const coverPivot = new THREE.Group(); coverPivot.position.set(-1.7, 2.18, 0.2);
  const cover = addBox(coverPivot, 3.4, 0.14, 2.24, 0x451A03, 1.7, 0.0, 0.0, 0.65);
  g.add(coverPivot);

  const beam = new THREE.SpotLight(0xFFE8A3, 68, 26, 0.78, 0.45);
  beam.position.set(2, 10, 5); beam.target.position.set(0, 2.4, 0.2); beam.castShadow = true; g.add(beam); g.add(beam.target);
  const fill = new THREE.DirectionalLight(0xCBD5E1, 1.15); fill.position.set(-4, 7, 8); g.add(fill);
  g.add(new THREE.HemisphereLight(0x64748B, 0x334155, 1.2));

  const enoch = createRobloxCharacter('enoch', 'serious');
  enoch.position.set(-4.5, 0, 1.6); enoch.rotation.y = 0.72; g.add(enoch);
  const thompson = createRobloxCharacter('thompson', 'sad');
  thompson.position.set(4.0, 0, -0.5); thompson.rotation.y = -0.85; g.add(thompson);

  scene.add(g);
  return {
    update(t) {
      // Enoch walks in -> reaches forward -> book swings open!
      const wp = clamp(t / 2.8);
      enoch.position.x = lerp(-5.0, -3.0, wp);
      if (wp < 1) enoch.userData.animateWalk(t * 5.2, false);
      else enoch.userData.animateIdle(t, 0.6);
      coverPivot.rotation.z = lerp(0, 2.45, clamp((t - 2.6) / 1.4));
      enoch.userData.setExpression(t > 4.2 ? 'shocked' : 'determined', false);
      // Thompson gesturing sternly during reveal!
      thompson.userData.animateIdle(t, 1.4);
      thompson.userData.headGroup.rotation.y = Math.sin(t * 2.5) * 0.25;
      thompson.userData.rightArmPivot.rotation.x = t > 7.4 ? -0.9 + Math.sin(t * 5) * 0.2 : 0;
    },
    cam(t) {
      if (t < 3.2) return { pos: [-1.2, 4.2, 9.6 - t * 0.4], look: [-1.5, 3.0, 0.4] };
      if (t < 7.4) return { pos: [0.0, 4.9, 5.2 - (t - 3.2) * 0.25], look: [0.0, 2.2, 0.2] }; // Book opens CU!
      if (t < 10.6) return { pos: [2.2, 4.1, 4.8], look: [4.0, 4.0, -0.5] }; // Mr. Thompson speaks!
      return { pos: [-1.8, 4.3, 4.8], look: [-3.0, 4.2, 1.6] }; // Determined Enoch reaction
    },
  };
}

// ---------- CLIP 5: MOONLIT STAGE & SECRET TUNNEL (sneaking, trapdoor opens, climbing down!) ----------
export function buildScene5(scene) {
  scene.background = new THREE.Color(0x090F1E);
  scene.fog = new THREE.FogExp2(0x090F1E, 0.022);
  const g = new THREE.Group();
  addGround(g, 0x1F2736, 0.90);
  addVillageHouses(g, false);
  addBox(g, 11.5, 1.8, 5.4, 0x4A311E, 0, 0.9, -4.5);
  addBox(g, 3.0, 0.14, 2.6, 0x05070B, 0, 1.84, -4.2);
  const doorPivot = new THREE.Group(); doorPivot.position.set(0, 1.86, -5.5);
  addBox(doorPivot, 3.0, 0.18, 2.6, 0x6B4426, 0, 0, 1.3, 0.72);
  g.add(doorPivot);

  const moon = new THREE.DirectionalLight(0xBAE6FD, 2.8); moon.position.set(10, 15, 10); moon.castShadow = true; g.add(moon);
  const holeGlow = new THREE.PointLight(0x2DD4BF, 32, 18, 1.4); holeGlow.position.set(0, 2.4, -3.0); g.add(holeGlow);
  g.add(new THREE.HemisphereLight(0x64748B, 0x1E293B, 1.1));

  const liam = createRobloxCharacter('liam', 'smile_creepy');
  liam.position.set(-4.5, 1.8, -3.8); g.add(liam);
  const enoch = createRobloxCharacter('enoch', 'serious');
  enoch.position.set(-6.0, 0, 2.4); g.add(enoch);

  scene.add(g);
  return {
    update(t) {
      // Liam creeps across stage -> glances back -> opens trapdoor -> descends into darkness!
      if (t < 3.6) {
        liam.position.x = lerp(-4.0, 0.0, t / 3.6);
        liam.rotation.y = Math.PI * 0.5;
        liam.userData.animateWalk(t * 5.0, false);
      } else if (t < 5.6) {
        liam.position.x = 0; liam.rotation.y = Math.PI * 0.15;
        liam.userData.animateIdle(t, 1.1);
        liam.userData.rightArmPivot.rotation.x = -1.2;
        doorPivot.rotation.x = -lerp(0, 1.4, (t - 3.6) / 1.8);
      } else {
        doorPivot.rotation.x = -1.4;
        liam.position.y = lerp(1.8, -3.0, clamp((t - 5.6) / 3.2));
        liam.userData.animateWalk(t * 5.0, false);
      }
      // Enoch follows stealthily -> runs forward to peek in!
      if (t < 7.0) {
        enoch.position.x = lerp(-6.0, -3.5, t / 7.0);
        enoch.rotation.y = 0.65;
        enoch.userData.animateWalk(t * 3.8, false);
      } else {
        enoch.position.x = lerp(-3.5, -1.6, clamp((t - 7.0) / 3.0));
        enoch.position.z = lerp(2.4, -1.8, clamp((t - 7.0) / 3.0));
        enoch.userData.animateWalk(t * 8.5, true);
      }
    },
    cam(t) {
      if (t < 3.8) return { pos: [-2.5 + t * 0.5, 4.2, 8.8], look: [-1.5, 3.2, -3.5] }; // Stalking Liam!
      if (t < 7.8) return { pos: [3.6, 4.9, 6.2], look: [0, 3.4, -4.0] }; // Trapdoor swings open!
      return { pos: [-0.8, 6.0 - (t - 7.8) * 0.3, 4.2], look: [-0.2, 2.8, -3.5] }; // Dramatic peek down!
    },
  };
}

// ---------- CLIP 6: FINAL RESCUE (sprinting ambush, cell swings open, cheering kids, Carter marched away!) ----------
export function buildScene6(scene) {
  scene.background = new THREE.Color(0x0D121D);
  scene.fog = new THREE.FogExp2(0x0D121D, 0.022);
  const g = new THREE.Group();
  addGround(g, 0x262C38, 0.85);
  addBox(g, 18, 9, 0.6, 0x2D3342, 0, 4.5, -6.5);
  const cellDoor = new THREE.Group(); cellDoor.position.set(-2.1, 0, -2.5);
  for (let bx = 0; bx <= 4.2; bx += 1.05) {
    const bar = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 7.2, 10), mat(0x94A3B8, 0.35, 0.82));
    bar.position.set(bx, 3.6, 0); cellDoor.add(bar);
  }
  g.add(cellDoor);

  const rescue = new THREE.SpotLight(0xFFF3C4, 78, 32, 0.82, 0.45);
  rescue.position.set(0, 11, 8); rescue.castShadow = true; g.add(rescue);
  const redSiren = new THREE.PointLight(0xEF4444, 34, 24, 1.4); redSiren.position.set(-6, 5.5, 4); g.add(redSiren);
  const blueSiren = new THREE.PointLight(0x3B82F6, 34, 24, 1.4); blueSiren.position.set(6, 5.5, 4); g.add(blueSiren);
  g.add(new THREE.HemisphereLight(0x94A3B8, 0x334155, 1.25));

  const ben = createRobloxCharacter('ben', 'happy'); ben.position.set(-1.6, 0, -4.0); g.add(ben);
  const bro = createRobloxCharacter('brother', 'happy'); bro.position.set(0.0, 0, -4.2); g.add(bro);
  const kidG = createRobloxCharacter('kid_g', 'happy'); kidG.position.set(1.6, 0, -4.0); g.add(kidG);

  const enoch = createRobloxCharacter('enoch', 'determined'); enoch.position.set(-5.8, 0, 1.8); g.add(enoch);
  const carter = createRobloxCharacter('carter', 'shocked'); carter.position.set(3.2, 0, 1.5); carter.rotation.y = -0.35; g.add(carter);
  const police = createRobloxCharacter('police', 'determined'); police.position.set(5.4, 0, 1.2); police.rotation.y = -0.8; g.add(police);

  scene.add(g);
  return {
    update(t) {
      redSiren.intensity = Math.sin(t * 10) > 0 ? 38 : 4;
      blueSiren.intensity = Math.sin(t * 10) > 0 ? 4 : 38;
      // Enoch sprints in -> smiles happily as cell swings wide open!
      const ep = clamp(t / 3.2);
      enoch.position.x = lerp(-5.8, -3.0, ep);
      if (ep < 1) enoch.userData.animateWalk(t * 10.0, true);
      else { enoch.userData.animateIdle(t, 0.2); enoch.userData.setExpression('happy', false); }
      cellDoor.rotation.y = lerp(0, -1.65, clamp((t - 2.6) / 1.8));
      // Kids cheer, jump & run forward joyously!
      const runOut = clamp((t - 4.4) / 3.0);
      [ben, bro, kidG].forEach((k, i) => {
        k.position.z = lerp(-4.1, -1.2 + i * 0.2, runOut);
        k.userData.animateDance(t * 8.0 + i * 1.1);
      });
      // Police marches cuffed Carter!
      carter.userData.animateWalk(t * 4.0, false);
      carter.userData.leftArmPivot.rotation.x = 0.45; carter.userData.rightArmPivot.rotation.x = 0.45;
      police.userData.animateWalk(t * 4.0, false);
      if (t > 7.4) {
        carter.position.x = lerp(3.2, 6.2, clamp((t - 7.4) / 4.2));
        police.position.x = lerp(5.4, 8.2, clamp((t - 7.4) / 4.2));
      }
    },
    cam(t) {
      if (t < 3.6) return { pos: [-2.8, 3.8, 10.2 - t * 0.4], look: [-2.2, 3.2, 0.2] }; // Enoch sprinting in!
      if (t < 7.4) return { pos: [0.0, 4.0, 8.2], look: [0.0, 3.1, -2.5] }; // Kids jumping out free!
      return { pos: [2.8, 3.9, 8.6], look: [4.2, 3.4, 1.4] }; // Carter arrested under sirens!
    },
  };
}

// ---------- CLIP 7: HERO CLOSING (confident hero step-forward + cheering village + LOCK CU!) ----------
export function buildScene7(scene) {
  scene.background = new THREE.Color(0x9EC5E5);
  scene.fog = new THREE.FogExp2(0xBDD8EE, 0.017);
  const g = new THREE.Group();
  addGround(g, 0x64748B, 0.86);
  addVillageHouses(g, true);
  const sun = new THREE.DirectionalLight(0xFFF4D6, 2.4); sun.position.set(8, 14, 10); sun.castShadow = true; g.add(sun);
  g.add(new THREE.HemisphereLight(0xDBEAFE, 0x475569, 1.3));

  const enoch = createRobloxCharacter('enoch', 'determined');
  enoch.position.set(0, 0, 1.4); g.add(enoch);
  const b1 = createRobloxCharacter('ben', 'happy'); b1.position.set(-3.4, 0, -2.2); g.add(b1);
  const b2 = createRobloxCharacter('brother', 'happy'); b2.position.set(3.4, 0, -2.2); g.add(b2);
  const mom = createRobloxCharacter('mother', 'happy'); mom.position.set(-5.2, 0, -2.8); g.add(mom);

  scene.add(g);
  return {
    update(t) {
      b1.userData.animateDance(t * 6.5);
      b2.userData.animateDance(t * 6.5 + 1.4);
      mom.userData.animateDance(t * 5.0 + 0.7);
      // Enoch walks confidently forward toward camera, locks eyes!
      const wp = clamp(t / 2.2);
      enoch.position.z = lerp(0.5, 2.6, wp);
      if (wp < 1) enoch.userData.animateWalk(t * 5.0, false);
      else enoch.userData.animateIdle(t, 0.3);
      enoch.userData.headGroup.rotation.y = (t > 3.6 && t < 5.2) ? Math.sin(t * 6.5) * 0.05 : 0;
    },
    cam(t) {
      if (t < 3.6) return { pos: [0, 3.6, 10.6 - t * 0.6], look: [0, 3.5, 1.8] };
      if (t < 5.4) return { pos: [0, 4.3, 6.2 - (t - 3.6) * 0.3], look: [0, 4.35, 2.6] }; // LOCK! LOCK! LOCK! hero CU!
      return { pos: [Math.sin(t * 0.4) * 1.2, 3.8, 9.2], look: [0, 3.5, 0.2] };
    },
  };
}
