/**
 * Procedural PBR-style CanvasTextures for rich grounded Roblox-3D environments.
 * Eliminates flat plastic planes: cobblestone streets, wooden planks, stone bricks,
 * shingle roofs, dusty schoolroom tiles, plaster facades, sky gradient dome.
 */

import * as THREE from './node_modules/three/build/three.module.js';

function makeCanvas(w = 512, h = 512) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  return [c, c.getContext('2d')];
}

function finalize(c, rx = 1, ry = 1) {
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = THREE.RepeatWrapping;
  t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(rx, ry);
  return t;
}

export function createCobbleTexture(tint = '#384050', mortar = '#1A1F28', rx = 12, ry = 12) {
  const [c, ctx] = makeCanvas(512, 512);
  ctx.fillStyle = mortar; ctx.fillRect(0, 0, 512, 512);
  const rows = 8, cols = 6;
  const bh = 512 / rows, bw = 512 / cols;
  for (let r = 0; r < rows; r++) {
    const off = (r % 2) * (bw * 0.5);
    for (let k = -1; k <= cols; k++) {
      const shade = ((r * 13 + k * 7) % 19) - 9;
      ctx.fillStyle = tint;
      ctx.beginPath();
      ctx.roundRect(k * bw + off + 4, r * bh + 4, bw - 8, bh - 8, 10);
      ctx.fill();
      ctx.fillStyle = shade > 0 ? `rgba(255,255,255,${shade * 0.012})` : `rgba(0,0,0,${-shade * 0.014})`;
      ctx.fill();
    }
  }
  return finalize(c, rx, ry);
}

export function createWoodTexture(base = '#6B462B', dark = '#4A2E1A', rx = 3, ry = 3) {
  const [c, ctx] = makeCanvas(512, 512);
  ctx.fillStyle = base; ctx.fillRect(0, 0, 512, 512);
  const planks = 6;
  const ph = 512 / planks;
  for (let p = 0; p < planks; p++) {
    const y = p * ph;
    ctx.fillStyle = p % 2 === 0 ? 'rgba(255,255,255,0.04)' : 'rgba(0,0,0,0.05)';
    ctx.fillRect(0, y, 512, ph);
    // Grain streaks
    ctx.strokeStyle = 'rgba(0,0,0,0.12)';
    ctx.lineWidth = 2;
    for (let g = 0; g < 8; g++) {
      const gy = y + 8 + g * (ph / 9);
      ctx.beginPath();
      ctx.moveTo(0, gy);
      ctx.bezierCurveTo(170, gy + ((p + g) % 3 - 1) * 5, 340, gy - ((p * g) % 3 - 1) * 5, 512, gy);
      ctx.stroke();
    }
    ctx.fillStyle = dark; ctx.fillRect(0, y + ph - 4, 512, 4);
  }
  return finalize(c, rx, ry);
}

export function createStoneBrickTexture(base = '#353C4B', mortar = '#1A1E26', rx = 4, ry = 3) {
  const [c, ctx] = makeCanvas(512, 512);
  ctx.fillStyle = mortar; ctx.fillRect(0, 0, 512, 512);
  for (let r = 0; r < 10; r++) {
    const bh = 51.2, bw = 102.4;
    const off = (r % 2) * 51.2;
    for (let k = -1; k <= 5; k++) {
      const v = ((r * 17 + k * 11) % 15) - 7;
      ctx.fillStyle = base;
      ctx.fillRect(k * bw + off + 3, r * bh + 3, bw - 6, bh - 6);
      ctx.fillStyle = v > 0 ? `rgba(255,255,255,${v * 0.015})` : `rgba(0,0,0,${-v * 0.018})`;
      ctx.fillRect(k * bw + off + 3, r * bh + 3, bw - 6, bh - 6);
    }
  }
  return finalize(c, rx, ry);
}

export function createPlasterWallTexture(base = '#4A5268', rx = 1, ry = 1) {
  const [c, ctx] = makeCanvas(256, 256);
  ctx.fillStyle = base; ctx.fillRect(0, 0, 256, 256);
  // Subtle stucco speckles & timber trim beams
  for (let i = 0; i < 420; i++) {
    const x = (i * 73) % 256, y = (i * 137) % 256;
    ctx.fillStyle = i % 2 === 0 ? 'rgba(255,255,255,0.035)' : 'rgba(0,0,0,0.045)';
    ctx.fillRect(x, y, 4, 4);
  }
  ctx.fillStyle = 'rgba(24,18,16,0.35)';
  ctx.fillRect(0, 0, 14, 256); ctx.fillRect(242, 0, 14, 256);
  ctx.fillRect(0, 120, 256, 10);
  return finalize(c, rx, ry);
}

export function createDustyParticles(count = 70, spread = 24, color = 0xFFE4A0, size = 0.14) {
  const pos = new Float32Array(count * 3);
  for (let i = 0; i < count; i++) {
    pos[i * 3 + 0] = (((i * 73.1) % 100) / 100 - 0.5) * spread;
    pos[i * 3 + 1] = 0.8 + (((i * 41.7) % 100) / 100) * 7.5;
    pos[i * 3 + 2] = (((i * 97.3) % 100) / 100 - 0.5) * spread;
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const mat = new THREE.PointsMaterial({ color, size, transparent: true, opacity: 0.72, depthWrite: false });
  return new THREE.Points(geo, mat);
}
