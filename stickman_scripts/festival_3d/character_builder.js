/**
 * V2 Articulated R15 Roblox-Style 3D Character Builder (Three.js)
 * Upgrades over V1:
 *  - REAL bent ELBOW & KNEE joints (upper arm -> elbowPivot -> forearm, thigh -> kneePivot -> shin)
 *  - Handheld prop socket (`rightHandProp`, `leftHandProp`) for phones, gifts, flashlights, canes, cameras
 *  - Automatic natural blinking + expression swap + breathing chest bounce + smooth pose helper
 *  - Smooth rounded classic Roblox head + crisp high-detail anime/Roblox face decals
 *  - Richer painted clothing textures (folds, collars, zippers, lapels, sashes, badges, seams)
 */

import * as THREE from './node_modules/three/build/three.module.js';

function makeBlock(w, h, d, r = 0.05) {
  const shape = new THREE.Shape();
  const hw = w / 2 - r, hh = h / 2 - r;
  shape.moveTo(-hw, -h / 2);
  shape.lineTo(hw, -h / 2);
  shape.quadraticCurveTo(w / 2, -h / 2, w / 2, -hh);
  shape.lineTo(w / 2, hh);
  shape.quadraticCurveTo(w / 2, h / 2, hw, h / 2);
  shape.lineTo(-hw, h / 2);
  shape.quadraticCurveTo(-w / 2, h / 2, -w / 2, hh);
  shape.lineTo(-w / 2, -hh);
  shape.quadraticCurveTo(-w / 2, -h / 2, -hw, -h / 2);
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: Math.max(0.02, d - r * 2),
    bevelEnabled: true, bevelThickness: r, bevelSize: r, bevelSegments: 2,
  });
  geo.center();
  return geo;
}

function makeMat(color, rough = 0.42, metal = 0.06) {
  return new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: metal });
}

// High-detail expressive anime/Roblox face decals (512x512)
function createFaceTexture(skinHex, expression = 'serious', blink = false) {
  const c = document.createElement('canvas'); c.width = 512; c.height = 512;
  const ctx = c.getContext('2d');
  ctx.fillStyle = skinHex; ctx.fillRect(0, 0, 512, 512);

  // Subtle subsurface-like cheek shading
  const gr = ctx.createRadialGradient(256, 285, 30, 256, 285, 250);
  gr.addColorStop(0, 'rgba(255,255,255,0.08)');
  gr.addColorStop(1, 'rgba(0,0,0,0.16)');
  ctx.fillStyle = gr; ctx.fillRect(0, 0, 512, 512);

  ctx.lineCap = 'round'; ctx.lineJoin = 'round';

  if (blink) {
    ctx.strokeStyle = '#141418'; ctx.lineWidth = 14;
    ctx.beginPath(); ctx.moveTo(136, 236); ctx.quadraticCurveTo(178, 254, 220, 236); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(292, 236); ctx.quadraticCurveTo(334, 254, 376, 236); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(212, 346); ctx.quadraticCurveTo(256, 338, 300, 346); ctx.stroke();
    const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; return tex;
  }

  const sclera = (cx, cy, rx, ry, py = 0, lid = 0, blush = false) => {
    ctx.save();
    ctx.fillStyle = '#FFFFFF'; ctx.strokeStyle = '#141418'; ctx.lineWidth = 11;
    ctx.beginPath(); ctx.ellipse(cx, cy, rx, ry, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    ctx.clip();
    ctx.fillStyle = '#12151E';
    ctx.beginPath(); ctx.arc(cx, cy + py, rx * 0.42, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#FFFFFF';
    ctx.beginPath(); ctx.arc(cx - rx * 0.16, cy + py - ry * 0.22, rx * 0.16, 0, Math.PI * 2); ctx.fill();
    if (lid > 0) {
      ctx.fillStyle = skinHex; ctx.fillRect(cx - rx - 10, cy - ry - 10, rx * 2 + 20, ry * 2 * lid);
      ctx.strokeStyle = '#141418'; ctx.lineWidth = 12;
      ctx.beginPath(); ctx.moveTo(cx - rx - 4, cy - ry + ry * 2 * lid - 10); ctx.lineTo(cx + rx + 4, cy - ry + ry * 2 * lid - 10); ctx.stroke();
    }
    ctx.restore();
    if (blush) {
      ctx.fillStyle = 'rgba(244,114,132,0.28)';
      ctx.beginPath(); ctx.ellipse(cx, cy + 54, 34, 15, 0, 0, Math.PI * 2); ctx.fill();
    }
  };

  if (expression === 'serious' || expression === 'determined') {
    sclera(178, 232, 44, 34, 2, expression === 'determined' ? 0.34 : 0.22);
    sclera(334, 232, 44, 34, 2, expression === 'determined' ? 0.34 : 0.22);
    ctx.strokeStyle = '#141418'; ctx.lineWidth = 19;
    const t = expression === 'determined' ? 30 : 16;
    ctx.beginPath(); ctx.moveTo(122, 174); ctx.lineTo(226, 174 + t); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(390, 174); ctx.lineTo(286, 174 + t); ctx.stroke();
    ctx.lineWidth = 14;
    ctx.beginPath(); ctx.moveTo(212, 352); ctx.quadraticCurveTo(256, 336, 300, 352); ctx.stroke();
  } else if (expression === 'angry') {
    sclera(176, 242, 46, 30, 0, 0.38);
    sclera(336, 242, 46, 30, 0, 0.38);
    ctx.strokeStyle = '#141418'; ctx.lineWidth = 22;
    ctx.beginPath(); ctx.moveTo(116, 166); ctx.lineTo(234, 216); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(396, 166); ctx.lineTo(278, 216); ctx.stroke();
    ctx.fillStyle = '#FFFFFF'; ctx.strokeStyle = '#141418'; ctx.lineWidth = 12;
    ctx.beginPath(); ctx.roundRect(190, 326, 132, 48, 12); ctx.fill(); ctx.stroke();
    ctx.lineWidth = 6;
    ctx.beginPath(); ctx.moveTo(234, 326); ctx.lineTo(234, 374); ctx.moveTo(278, 326); ctx.lineTo(278, 374); ctx.stroke();
  } else if (expression === 'happy') {
    ctx.fillStyle = '#16161B';
    ctx.beginPath(); ctx.ellipse(180, 224, 21, 31, 0, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.ellipse(332, 224, 21, 31, 0, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#FFFFFF';
    ctx.beginPath(); ctx.arc(174, 210, 8, 0, Math.PI * 2); ctx.arc(326, 210, 8, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = 'rgba(244,114,132,0.24)';
    ctx.beginPath(); ctx.ellipse(152, 276, 30, 14, 0, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.ellipse(360, 276, 30, 14, 0, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#2B1418'; ctx.strokeStyle = '#141418'; ctx.lineWidth = 12;
    ctx.beginPath(); ctx.arc(256, 300, 76, 0.14, Math.PI - 0.14); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#FFFFFF';
    ctx.beginPath(); ctx.arc(256, 300, 64, 0.18, Math.PI - 0.18); ctx.lineTo(256, 312); ctx.closePath(); ctx.fill();
  } else if (expression === 'smile_creepy') {
    sclera(178, 224, 38, 26, -2, 0.36);
    sclera(334, 224, 38, 26, -2, 0.36);
    ctx.strokeStyle = '#141418'; ctx.lineWidth = 16;
    ctx.beginPath(); ctx.moveTo(130, 186); ctx.quadraticCurveTo(176, 164, 222, 184); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(290, 176); ctx.quadraticCurveTo(336, 150, 384, 172); ctx.stroke();
    ctx.lineWidth = 16;
    ctx.beginPath(); ctx.moveTo(160, 326); ctx.quadraticCurveTo(256, 404, 358, 316); ctx.stroke();
  } else if (expression === 'crying' || expression === 'sad') {
    sclera(178, 232, 38, 36, 6, 0.16, expression === 'crying');
    sclera(334, 232, 38, 36, 6, 0.16, expression === 'crying');
    ctx.strokeStyle = '#141418'; ctx.lineWidth = 16;
    ctx.beginPath(); ctx.moveTo(130, 200); ctx.lineTo(222, 166); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(382, 200); ctx.lineTo(290, 166); ctx.stroke();
    if (expression === 'crying') {
      ctx.fillStyle = '#60C5FF';
      ctx.beginPath(); ctx.ellipse(170, 296, 16, 48, -0.08, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.ellipse(342, 300, 16, 54, 0.08, 0, Math.PI * 2); ctx.fill();
    }
    ctx.lineWidth = 14;
    ctx.beginPath(); ctx.arc(256, 390, 58, Math.PI + 0.45, -0.45); ctx.stroke();
  } else if (expression === 'shocked') {
    sclera(178, 224, 50, 48, 0, 0);
    sclera(334, 224, 50, 48, 0, 0);
    ctx.strokeStyle = '#141418'; ctx.lineWidth = 14;
    ctx.beginPath(); ctx.moveTo(126, 148); ctx.quadraticCurveTo(178, 126, 226, 148); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(286, 148); ctx.quadraticCurveTo(334, 126, 386, 148); ctx.stroke();
    ctx.fillStyle = '#2B1418';
    ctx.beginPath(); ctx.ellipse(256, 344, 34, 44, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  } else {
    ctx.fillStyle = '#16161B';
    ctx.beginPath(); ctx.ellipse(180, 228, 18, 22, 0, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.ellipse(332, 228, 18, 22, 0, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = '#141418'; ctx.lineWidth = 14;
    ctx.beginPath(); ctx.moveTo(132, 188); ctx.lineTo(224, 196); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(380, 188); ctx.lineTo(288, 196); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(212, 348); ctx.lineTo(300, 348); ctx.stroke();
  }

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

// Detailed painted clothing texture with seams, folds & shading!
function createShirtTexture(baseHex, accentHex, kind = 'plain') {
  const c = document.createElement('canvas'); c.width = 512; c.height = 512;
  const ctx = c.getContext('2d');
  ctx.fillStyle = baseHex; ctx.fillRect(0, 0, 512, 512);

  // Subtle fabric vertical gradient + cloth creases
  const gr = ctx.createLinearGradient(0, 0, 0, 512);
  gr.addColorStop(0, 'rgba(255,255,255,0.10)');
  gr.addColorStop(0.55, 'rgba(0,0,0,0.0)');
  gr.addColorStop(1, 'rgba(0,0,0,0.22)');
  ctx.fillStyle = gr; ctx.fillRect(0, 0, 512, 512);
  ctx.strokeStyle = 'rgba(0,0,0,0.14)'; ctx.lineWidth = 6;
  ctx.beginPath(); ctx.moveTo(90, 360); ctx.quadraticCurveTo(160, 410, 210, 490); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(422, 360); ctx.quadraticCurveTo(352, 410, 302, 490); ctx.stroke();

  if (kind === 'enoch_hoodie') {
    ctx.fillStyle = accentHex;
    ctx.fillRect(0, 0, 512, 62);
    ctx.fillRect(236, 62, 40, 450);
    ctx.fillStyle = '#0F1A26';
    ctx.beginPath(); ctx.roundRect(48, 320, 148, 120, 16); ctx.fill();
    ctx.beginPath(); ctx.roundRect(316, 320, 148, 120, 16); ctx.fill();
    ctx.strokeStyle = '#5EEAD4'; ctx.lineWidth = 6;
    ctx.beginPath(); ctx.moveTo(216, 62); ctx.lineTo(208, 195); ctx.moveTo(296, 62); ctx.lineTo(304, 195); ctx.stroke();
  } else if (kind === 'carter_suit') {
    ctx.fillStyle = '#FFFFFF';
    ctx.beginPath(); ctx.moveTo(168, 0); ctx.lineTo(344, 0); ctx.lineTo(256, 260); ctx.closePath(); ctx.fill();
    ctx.fillStyle = accentHex; ctx.fillRect(244, 260, 24, 252);
    for (const y of [295, 375, 450]) { ctx.beginPath(); ctx.arc(256, y, 16, 0, 7); ctx.fill(); }
    ctx.fillStyle = '#C92A35';
    ctx.beginPath(); ctx.moveTo(192, 48); ctx.lineTo(256, 86); ctx.lineTo(192, 114); ctx.closePath(); ctx.fill();
    ctx.beginPath(); ctx.moveTo(320, 48); ctx.lineTo(256, 86); ctx.lineTo(320, 114); ctx.closePath(); ctx.fill();
    // Pocket square
    ctx.fillStyle = '#FFD166'; ctx.fillRect(350, 155, 58, 22);
  } else if (kind === 'liam_jacket') {
    ctx.fillStyle = '#182420'; ctx.fillRect(210, 0, 92, 512);
    ctx.fillStyle = '#E2E8F0';
    ctx.beginPath(); ctx.moveTo(218, 0); ctx.lineTo(294, 0); ctx.lineTo(256, 130); ctx.closePath(); ctx.fill();
    ctx.fillStyle = accentHex;
    ctx.beginPath(); ctx.moveTo(238, 36); ctx.lineTo(274, 36); ctx.lineTo(290, 355); ctx.lineTo(256, 412); ctx.lineTo(222, 355); ctx.closePath(); ctx.fill();
  } else if (kind === 'police') {
    ctx.fillStyle = '#1D3366'; ctx.fillRect(0, 0, 512, 512);
    ctx.fillStyle = '#FFD24D'; ctx.beginPath(); ctx.arc(352, 162, 40, 0, 7); ctx.fill();
    ctx.fillStyle = '#0F172A'; ctx.fillRect(0, 396, 512, 58);
    ctx.fillStyle = '#EAB308'; ctx.fillRect(214, 388, 84, 72);
    ctx.fillStyle = '#172554'; ctx.fillRect(72, 128, 120, 92);
  } else if (kind === 'brother_winner') {
    ctx.fillStyle = '#F7C948'; ctx.fillRect(0, 360, 512, 72);
    ctx.fillStyle = '#E63946';
    ctx.beginPath(); ctx.moveTo(380, 0); ctx.lineTo(486, 0); ctx.lineTo(100, 512); ctx.lineTo(0, 512); ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#FFF3B0'; ctx.beginPath(); ctx.arc(256, 236, 44, 0, 7); ctx.fill();
  } else if (kind === 'vest') {
    ctx.fillStyle = accentHex; ctx.fillRect(0, 0, 512, 512);
    ctx.fillStyle = baseHex; ctx.fillRect(142, 0, 228, 512);
  } else if (kind === 'stripe') {
    ctx.fillStyle = accentHex; ctx.fillRect(0, 148, 512, 72); ctx.fillRect(0, 296, 512, 72);
  }

  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; return tex;
}

function addHair(headGroup, spec) {
  const hairMat = makeMat(spec.hairColor || '#1A1614', 0.56, 0.05);
  if (spec.hair === 'spiky') {
    const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.67, 0.67, 0.36, 24), hairMat);
    cap.position.set(0, 0.48, -0.02); headGroup.add(cap);
    for (const [x, y, z, rx, ry, rz] of [
      [-0.36, 0.72, 0.20, 0.22, 0.1, -0.42], [0.0, 0.78, 0.24, 0.30, 0.0, 0.04],
      [0.36, 0.71, 0.18, 0.20, -0.1, 0.40], [-0.42, 0.62, -0.22, -0.25, 0.2, -0.3],
      [0.42, 0.62, -0.22, -0.2, -0.2, 0.32],
    ]) {
      const sp = new THREE.Mesh(new THREE.ConeGeometry(0.24, 0.56, 4), hairMat);
      sp.position.set(x, y, z); sp.rotation.set(rx, ry, rz); sp.castShadow = true; headGroup.add(sp);
    }
    const band = new THREE.Mesh(new THREE.CylinderGeometry(0.69, 0.69, 0.15, 24), makeMat('#2DD4BF', 0.38));
    band.position.set(0, 0.34, 0.0); headGroup.add(band);
  } else if (spec.hair === 'slick') {
    const top = new THREE.Mesh(new THREE.CylinderGeometry(0.66, 0.66, 0.34, 24), hairMat);
    top.position.set(0, 0.46, -0.03); top.rotation.x = -0.10; headGroup.add(top);
    const sweep = new THREE.Mesh(makeBlock(1.24, 0.28, 0.90, 0.08), hairMat);
    sweep.position.set(0, 0.56, -0.16); sweep.rotation.x = -0.18; headGroup.add(sweep);
    const back = new THREE.Mesh(makeBlock(1.18, 0.54, 0.30, 0.06), hairMat);
    back.position.set(0, 0.12, -0.50); headGroup.add(back);
  } else if (spec.hair === 'tophat') {
    const brim = new THREE.Mesh(new THREE.CylinderGeometry(0.92, 0.92, 0.10, 24), makeMat('#1A1420', 0.30, 0.22));
    brim.position.set(0, 0.54, 0); brim.castShadow = true; headGroup.add(brim);
    const crown = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.58, 0.92, 24), makeMat('#1A1420', 0.26, 0.28));
    crown.position.set(0, 1.02, 0); crown.castShadow = true; headGroup.add(crown);
    const goldBand = new THREE.Mesh(new THREE.CylinderGeometry(0.60, 0.59, 0.18, 24), makeMat('#F5C14A', 0.22, 0.78));
    goldBand.position.set(0, 0.68, 0); headGroup.add(goldBand);
    const mon = new THREE.Mesh(new THREE.TorusGeometry(0.18, 0.032, 8, 20), makeMat('#FFD166', 0.20, 0.85));
    mon.position.set(0.24, 0.04, 0.61); headGroup.add(mon);
  } else if (spec.hair === 'bob') {
    const top = new THREE.Mesh(new THREE.CylinderGeometry(0.68, 0.67, 0.38, 24), hairMat);
    top.position.set(0, 0.46, -0.02); headGroup.add(top);
    const l = new THREE.Mesh(makeBlock(0.24, 0.92, 0.98, 0.06), hairMat); l.position.set(-0.62, 0.02, -0.08); headGroup.add(l);
    const r = new THREE.Mesh(makeBlock(0.24, 0.92, 0.98, 0.06), hairMat); r.position.set(0.62, 0.02, -0.08); headGroup.add(r);
    const b = new THREE.Mesh(makeBlock(1.34, 0.95, 0.34, 0.06), hairMat); b.position.set(0, 0.02, -0.50); headGroup.add(b);
  } else if (spec.hair === 'ponytail') {
    const top = new THREE.Mesh(new THREE.CylinderGeometry(0.67, 0.66, 0.36, 24), hairMat);
    top.position.set(0, 0.46, -0.02); headGroup.add(top);
    const tie = new THREE.Mesh(new THREE.TorusGeometry(0.16, 0.05, 8, 12), makeMat('#E879F9', 0.4));
    tie.position.set(0, 0.38, -0.60); headGroup.add(tie);
    const tail = new THREE.Mesh(makeBlock(0.36, 0.88, 0.34, 0.08), hairMat);
    tail.position.set(0, 0.02, -0.76); tail.rotation.x = 0.25; headGroup.add(tail);
  } else if (spec.hair === 'cap') {
    const dome = new THREE.Mesh(new THREE.CylinderGeometry(0.67, 0.66, 0.36, 24), makeMat(spec.hatColor || '#2563EB', 0.52));
    dome.position.set(0, 0.44, -0.01); headGroup.add(dome);
    const visor = new THREE.Mesh(makeBlock(1.06, 0.08, 0.58, 0.02), makeMat(spec.visorColor || '#FFFFFF', 0.48));
    visor.position.set(0, 0.28, 0.66); headGroup.add(visor);
  } else if (spec.hair === 'flatcap') {
    const fc = new THREE.Mesh(new THREE.CylinderGeometry(0.72, 0.68, 0.26, 24), makeMat('#475569', 0.72));
    fc.position.set(0, 0.48, 0.04); headGroup.add(fc);
    const beard = new THREE.Mesh(new THREE.ConeGeometry(0.46, 0.56, 8), makeMat('#CBD5E1', 0.8));
    beard.rotation.x = Math.PI; beard.position.set(0, -0.44, 0.46); headGroup.add(beard);
  } else if (spec.hair === 'elder_beard') {
    const h = new THREE.Mesh(new THREE.CylinderGeometry(0.67, 0.66, 0.30, 22), makeMat('#CBD5E1', 0.8));
    h.position.set(0, 0.46, -0.02); headGroup.add(h);
    const beard = new THREE.Mesh(new THREE.ConeGeometry(0.52, 0.86, 8), makeMat('#E2E8F0', 0.8));
    beard.rotation.x = Math.PI; beard.position.set(0, -0.56, 0.44); headGroup.add(beard);
  } else if (spec.hair === 'curly') {
    for (const [x, y, z, r] of [
      [-0.38, 0.52, 0.0, 0.32], [0.0, 0.62, 0.08, 0.38], [0.38, 0.52, 0.0, 0.32],
      [-0.25, 0.52, -0.35, 0.30], [0.25, 0.52, -0.35, 0.30], [0, 0.42, -0.48, 0.30],
    ]) {
      const puff = new THREE.Mesh(new THREE.SphereGeometry(r, 14, 12), hairMat);
      puff.position.set(x, y, z); headGroup.add(puff);
    }
  } else if (spec.hair === 'police_cap') {
    const crown = new THREE.Mesh(new THREE.CylinderGeometry(0.69, 0.66, 0.36, 24), makeMat('#1E3A8A', 0.42));
    crown.position.set(0, 0.48, 0.0); headGroup.add(crown);
    const brim = new THREE.Mesh(makeBlock(1.18, 0.08, 0.58, 0.02), makeMat('#0F172A', 0.25));
    brim.position.set(0, 0.31, 0.66); headGroup.add(brim);
    const badge = new THREE.Mesh(new THREE.CircleGeometry(0.14, 12), makeMat('#FACC15', 0.25, 0.85));
    badge.position.set(0, 0.50, 0.69); headGroup.add(badge);
  }
}

export const CHAR_SPECS = {
  enoch:    { name: 'ENOCH', skin: '#E2B48E', shirt: '#1E3A5F', accent: '#2DD4BF', shirtKind: 'enoch_hoodie', pants: '#17202E', hair: 'spiky', hairColor: '#16141A', face: 'serious', scale: 1.0 },
  carter:   { name: 'JAMES CARTER', skin: '#F0C7A8', shirt: '#1B1424', accent: '#F5C14A', shirtKind: 'carter_suit', pants: '#16121C', hair: 'tophat', hairColor: '#1A1420', face: 'smile_creepy', scale: 1.06 },
  liam:     { name: 'LIAM', skin: '#D9A787', shirt: '#2E403B', accent: '#E63946', shirtKind: 'liam_jacket', pants: '#1C2224', hair: 'slick', hairColor: '#1B1917', face: 'smile_creepy', scale: 1.01 },
  ben:      { name: 'BEN', skin: '#E8BC96', shirt: '#38BDF8', accent: '#FFFFFF', shirtKind: 'stripe', pants: '#1E3A8A', hair: 'cap', hatColor: '#0284C7', visorColor: '#F8FAFC', face: 'happy', scale: 0.74 },
  mother:   { name: "BEN'S MOM", skin: '#E5B89A', shirt: '#BE5D76', accent: '#8F3E54', shirtKind: 'vest', pants: '#3B2836', hair: 'bob', hairColor: '#3B241E', face: 'crying', scale: 0.96 },
  sofia:    { name: 'SOFIA', skin: '#E6B89C', shirt: '#9333EA', accent: '#E9D5FF', shirtKind: 'stripe', pants: '#2E1065', hair: 'ponytail', hairColor: '#2B1B18', face: 'shocked', scale: 0.94 },
  thompson: { name: 'MR. THOMPSON', skin: '#D5AE91', shirt: '#475569', accent: '#334155', shirtKind: 'vest', pants: '#1E293B', hair: 'flatcap', hairColor: '#CBD5E1', face: 'elder', scale: 0.95 },
  elder:    { name: 'VILLAGE ELDER', skin: '#CE9F80', shirt: '#57534E', accent: '#44403C', shirtKind: 'vest', pants: '#292524', hair: 'elder_beard', hairColor: '#E2E8F0', face: 'elder', scale: 0.98 },
  brother:  { name: "ENOCH'S BROTHER", skin: '#E0B28B', shirt: '#F59E0B', accent: '#EF4444', shirtKind: 'brother_winner', pants: '#3F2D1C', hair: 'curly', hairColor: '#3A2312', face: 'happy', scale: 0.74 },
  kid_g:    { name: 'KID', skin: '#ECC4A6', shirt: '#10B981', accent: '#A7F3D0', shirtKind: 'stripe', pants: '#064E3B', hair: 'bob', hairColor: '#4A2C1D', face: 'happy', scale: 0.72 },
  police:   { name: 'POLICE', skin: '#D5A784', shirt: '#1E3A8A', accent: '#FACC15', shirtKind: 'police', pants: '#0F172A', hair: 'police_cap', hairColor: '#1E3A8A', face: 'determined', scale: 1.04 },
};

export function createRobloxCharacter(key, expressionOverride = null) {
  const spec = CHAR_SPECS[key] || CHAR_SPECS.enoch;
  const root = new THREE.Group();
  root.scale.setScalar(spec.scale);

  const skinMat = makeMat(spec.skin, 0.44, 0.04);
  const pantsMat = makeMat(spec.pants, 0.56, 0.04);
  const shoeMat = makeMat('#141720', 0.36, 0.12);
  const shirtSideMat = makeMat(spec.shirt, 0.50, 0.05);
  const shirtFrontMat = new THREE.MeshStandardMaterial({
    map: createShirtTexture(spec.shirt, spec.accent, spec.shirtKind), roughness: 0.48, metalness: 0.05,
  });

  // Upper body group (allows natural breathing, bowing, torso twist!)
  const bodyPivot = new THREE.Group();
  bodyPivot.position.y = 1.92;
  root.add(bodyPivot);

  const torso = new THREE.Mesh(
    new THREE.BoxGeometry(1.75, 1.90, 0.92),
    [shirtSideMat, shirtSideMat, shirtSideMat, shirtSideMat, shirtFrontMat, shirtSideMat]
  );
  torso.position.y = 0.95; torso.castShadow = true; torso.receiveShadow = true;
  bodyPivot.add(torso);

  if (key === 'enoch') {
    const scarf = new THREE.Mesh(makeBlock(1.58, 0.34, 1.08, 0.08), makeMat('#2DD4BF', 0.46));
    scarf.position.set(0, 1.84, 0); bodyPivot.add(scarf);
    const tail = new THREE.Mesh(makeBlock(0.36, 1.08, 0.16, 0.04), makeMat('#2DD4BF', 0.46));
    tail.position.set(-0.46, 1.32, -0.52); tail.rotation.z = 0.18; bodyPivot.add(tail);
  }

  // ARTICULATED R15 ARMS (shoulder -> upper arm -> elbow pivot -> forearm -> hand socket!)
  function makeArm(sideX) {
    const shoulder = new THREE.Group(); shoulder.position.set(sideX, 1.65, 0);
    const upper = new THREE.Mesh(makeBlock(0.70, 0.92, 0.72, 0.07), shirtSideMat);
    upper.position.y = -0.38; upper.castShadow = true; shoulder.add(upper);
    const elbow = new THREE.Group(); elbow.position.set(0, -0.82, 0);
    const fore = new THREE.Mesh(makeBlock(0.68, 0.72, 0.70, 0.07), shirtSideMat);
    fore.position.y = -0.32; fore.castShadow = true; elbow.add(fore);
    const hand = new THREE.Mesh(makeBlock(0.64, 0.44, 0.64, 0.08), skinMat);
    hand.position.y = -0.78; elbow.add(hand);
    const handSocket = new THREE.Group(); handSocket.position.set(0, -0.88, 0.25); elbow.add(handSocket);
    shoulder.add(elbow);
    return { shoulder, elbow, handSocket };
  }
  const lArm = makeArm(-1.24); bodyPivot.add(lArm.shoulder);
  const rArm = makeArm(1.24); bodyPivot.add(rArm.shoulder);

  // ARTICULATED R15 LEGS (hip -> thigh -> knee pivot -> shin -> shoe!)
  function makeLeg(sideX) {
    const hip = new THREE.Group(); hip.position.set(sideX, 1.92, 0);
    const thigh = new THREE.Mesh(makeBlock(0.76, 0.98, 0.80, 0.06), pantsMat);
    thigh.position.y = -0.46; thigh.castShadow = true; hip.add(thigh);
    const knee = new THREE.Group(); knee.position.set(0, -0.94, 0);
    const shin = new THREE.Mesh(makeBlock(0.74, 0.86, 0.78, 0.06), pantsMat);
    shin.position.y = -0.42; shin.castShadow = true; knee.add(shin);
    const shoe = new THREE.Mesh(makeBlock(0.76, 0.30, 0.98, 0.05), shoeMat);
    shoe.position.set(0, -0.84, 0.10); knee.add(shoe);
    hip.add(knee);
    return { hip, knee };
  }
  const lLeg = makeLeg(-0.45); root.add(lLeg.hip);
  const rLeg = makeLeg(0.45); root.add(rLeg.hip);

  // Classic smooth rounded Roblox cylinder head!
  const headGroup = new THREE.Group(); headGroup.position.y = 2.52;
  const baseExpr = expressionOverride || spec.face;
  const headMesh = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.62, 1.12, 24), [skinMat, skinMat, skinMat]);
  headMesh.castShadow = true; headGroup.add(headMesh);
  // Subtle rounded top/bottom cap bevels
  const faceMat = new THREE.MeshStandardMaterial({
    map: createFaceTexture(spec.skin, baseExpr, false), roughness: 0.40, metalness: 0.02,
  });
  const facePlane = new THREE.Mesh(
    new THREE.CylinderGeometry(0.626, 0.626, 1.00, 24, 1, true, -Math.PI * 0.40, Math.PI * 0.80),
    faceMat
  );
  headGroup.add(facePlane);
  addHair(headGroup, spec);
  bodyPivot.add(headGroup);

  // Cached expression state for smooth blinking & mid-scene emotion swaps!
  const ud = {
    spec, bodyPivot, torso, headGroup, faceMat,
    leftArmPivot: lArm.shoulder, leftElbowPivot: lArm.elbow, leftHandSocket: lArm.handSocket,
    rightArmPivot: rArm.shoulder, rightElbowPivot: rArm.elbow, rightHandSocket: rArm.handSocket,
    leftLegPivot: lLeg.hip, leftKneePivot: lLeg.knee,
    rightLegPivot: rLeg.hip, rightKneePivot: rLeg.knee,
    _expr: baseExpr, _blink: false,
    setExpression(expr, blink = false) {
      if (this._expr === expr && this._blink === blink) return;
      this._expr = expr; this._blink = blink;
      faceMat.map?.dispose();
      faceMat.map = createFaceTexture(spec.skin, expr, blink);
      faceMat.needsUpdate = true;
    },
    // Helper: natural idle breathing + blinking
    animateIdle(t, seed = 0) {
      bodyPivot.position.y = 1.92 + Math.sin(t * 2.3 + seed) * 0.04;
      bodyPivot.rotation.x = Math.sin(t * 1.1 + seed) * 0.02;
      lArm.shoulder.rotation.z = -0.06 - Math.sin(t * 2.3 + seed) * 0.03;
      rArm.shoulder.rotation.z = 0.06 + Math.sin(t * 2.3 + seed) * 0.03;
      lArm.elbow.rotation.x = -0.14; rArm.elbow.rotation.x = -0.14;
      const bCycle = (t + seed * 1.7) % 3.6;
      const isBlink = (bCycle > 3.45 && this._expr !== 'crying');
      this.setExpression(this._expr, isBlink);
    },
    // Helper: smooth articulated walk/run cycle with real knee & elbow bend!
    animateWalk(phase, run = false) {
      const amp = run ? 0.95 : 0.56;
      const bob = Math.abs(Math.sin(phase)) * (run ? 0.24 : 0.11);
      bodyPivot.position.y = 1.92 + bob;
      bodyPivot.rotation.x = run ? 0.22 : 0.06;
      bodyPivot.rotation.y = Math.sin(phase) * (run ? 0.10 : 0.05);
      lLeg.hip.rotation.x = Math.sin(phase) * amp;
      rLeg.hip.rotation.x = -Math.sin(phase) * amp;
      lLeg.knee.rotation.x = Math.max(0, -Math.cos(phase)) * (run ? 0.95 : 0.45);
      rLeg.knee.rotation.x = Math.max(0, Math.cos(phase)) * (run ? 0.95 : 0.45);
      lArm.shoulder.rotation.x = -Math.sin(phase) * (amp * 0.85);
      rArm.shoulder.rotation.x = Math.sin(phase) * (amp * 0.85);
      lArm.elbow.rotation.x = run ? -1.15 : -0.45;
      rArm.elbow.rotation.x = run ? -1.15 : -0.45;
    },
    // Helper: energetic dancing jump with bending elbows & knees!
    animateDance(phase) {
      bodyPivot.position.y = 1.92 + Math.abs(Math.sin(phase)) * 0.18;
      bodyPivot.rotation.z = Math.sin(phase * 0.5) * 0.08;
      lLeg.hip.rotation.x = Math.sin(phase) * 0.28;
      rLeg.hip.rotation.x = -Math.sin(phase) * 0.28;
      lLeg.knee.rotation.x = Math.abs(Math.sin(phase)) * 0.35;
      rLeg.knee.rotation.x = Math.abs(Math.cos(phase)) * 0.35;
      lArm.shoulder.rotation.z = -1.65 + Math.sin(phase) * 0.55;
      rArm.shoulder.rotation.z = 1.65 - Math.sin(phase) * 0.55;
      lArm.elbow.rotation.x = -0.55; rArm.elbow.rotation.x = -0.55;
    },
  };
  root.userData = ud;
  return root;
}
