// water.ts — the preview's water (step 51, P-5-12).
//
// The GLB carries each water surface as its own primitive whose material is
// named after the TER material (`liquid_water`: flooded rooms and the
// wilderness's rivers), already see-through and glossy (exporters/gltf/preview.py
// WATER). Here the viewer swaps that material for a moving one: a
// procedural ripple texture (no API, drawn on a canvas), a matching normal map
// so the sun's highlight breaks up into a sheen, and both drifting slowly.
// Preview only: the .eqg never sees any of this.

import * as THREE from "three";

/** TER material names drawn as water (matches exporters/gltf/preview.py WATER). */
export const WATER_MATERIALS: ReadonlySet<string> = new Set(["liquid_water", "liquid_waterfall"]);

const SIZE = 256;            // texture side, px; one tile spans one UV (~100-128 u)
const OPACITY = 180 / 255;   // when the GLB gives none
const DEEP = [20, 58, 82];
const SHALLOW = [58, 120, 146];
const GLINT = [176, 214, 226];

/** Small deterministic PRNG, so every zone's water looks the same. */
function rng(seed: number): () => number {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = s;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** A tileable height field in [0, 1]: a sum of waves whose frequencies are whole
 *  numbers of cycles per tile, so the edges meet. */
function heightField(seed: number): Float32Array {
  const rand = rng(seed);
  const waves: { kx: number; ky: number; phase: number; amp: number }[] = [];
  for (let i = 0; i < 28; i++) {
    const kx = Math.round((rand() * 2 - 1) * 9);
    const ky = Math.round((rand() * 2 - 1) * 9);
    const k = Math.hypot(kx, ky);
    if (k < 1) continue;
    waves.push({ kx, ky, phase: rand() * Math.PI * 2, amp: 1 / Math.pow(k, 0.8) });
  }
  const h = new Float32Array(SIZE * SIZE);
  let lo = Infinity;
  let hi = -Infinity;
  for (let y = 0; y < SIZE; y++) {
    for (let x = 0; x < SIZE; x++) {
      const u = (x / SIZE) * Math.PI * 2;
      const v = (y / SIZE) * Math.PI * 2;
      let s = 0;
      for (const w of waves) s += w.amp * Math.sin(w.kx * u + w.ky * v + w.phase);
      h[y * SIZE + x] = s;
      if (s < lo) lo = s;
      if (s > hi) hi = s;
    }
  }
  for (let i = 0; i < h.length; i++) h[i] = (h[i] - lo) / (hi - lo || 1);
  return h;
}

function canvasTexture(draw: (img: ImageData) => void): THREE.CanvasTexture {
  const canvas = document.createElement("canvas");
  canvas.width = SIZE;
  canvas.height = SIZE;
  const ctx = canvas.getContext("2d")!;
  const img = ctx.createImageData(SIZE, SIZE);
  draw(img);
  ctx.putImageData(img, 0, 0);
  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  return tex;
}

/** The water's colour: dark in the troughs, lighter on the crests, a few glints. */
function colourTexture(h: Float32Array): THREE.CanvasTexture {
  const tex = canvasTexture((img) => {
    for (let i = 0; i < h.length; i++) {
      const t = h[i];
      const g = Math.max(0, (t - 0.82) / 0.18) ** 2;
      for (let c = 0; c < 3; c++) {
        const base = DEEP[c] + (SHALLOW[c] - DEEP[c]) * t;
        img.data[i * 4 + c] = base + (GLINT[c] - base) * g;
      }
      img.data[i * 4 + 3] = 255;
    }
  });
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

/** A tangent-space normal map from the height field's slope (wrapping at the edges). */
function normalTexture(h: Float32Array, strength: number): THREE.CanvasTexture {
  return canvasTexture((img) => {
    for (let y = 0; y < SIZE; y++) {
      for (let x = 0; x < SIZE; x++) {
        const at = (xx: number, yy: number) =>
          h[((yy + SIZE) % SIZE) * SIZE + ((xx + SIZE) % SIZE)];
        const dx = (at(x + 1, y) - at(x - 1, y)) * strength;
        const dy = (at(x, y + 1) - at(x, y - 1)) * strength;
        const len = Math.hypot(dx, dy, 1);
        const i = (y * SIZE + x) * 4;
        img.data[i] = (-dx / len * 0.5 + 0.5) * 255;
        img.data[i + 1] = (dy / len * 0.5 + 0.5) * 255;
        img.data[i + 2] = (1 / len * 0.5 + 0.5) * 255;
        img.data[i + 3] = 255;
      }
    }
  });
}

/** The material one water surface draws with. `opacity` is the GLB's. */
function waterMaterial(name: string, opacity: number): THREE.MeshStandardMaterial {
  const map = colourTexture(heightField(51));
  const normalMap = normalTexture(heightField(97), 6);
  normalMap.repeat.set(2, 2);
  return new THREE.MeshStandardMaterial({
    name,
    map,
    normalMap,
    normalScale: new THREE.Vector2(0.9, 0.9),
    transparent: true,
    opacity,
    roughness: 0.18,
    metalness: 0.1,
    side: THREE.DoubleSide,
    depthWrite: false,
  });
}

/** Swap every water surface's material in `model` for the moving water one.
 *  Returns how many surfaces it changed. */
export function applyPreviewWater(model: THREE.Object3D): number {
  let count = 0;
  model.traverse((o) => {
    const mesh = o as THREE.Mesh;
    if (!mesh.isMesh || Array.isArray(mesh.material)) return;
    const old = mesh.material as THREE.MeshStandardMaterial;
    if (!old || !WATER_MATERIALS.has(old.name)) return;
    // A painted liquid (step 421) keeps its own frame-flip loop (`applyFrameFlips`): only
    // drawn after the floor under it, as the GLB already makes it see-through.
    if (old.userData?.frameAt) {
      mesh.renderOrder = 1;
      count++;
      return;
    }
    const mat = waterMaterial(old.name, old.transparent ? old.opacity : OPACITY);
    old.map?.dispose();
    old.dispose();
    mesh.material = mat;
    mesh.renderOrder = 1;   // after the floor under it
    const start = performance.now();
    mesh.onBeforeRender = () => {
      const t = (performance.now() - start) / 1000;
      mat.map!.offset.set(t * 0.006, t * 0.004);
      mat.normalMap!.offset.set(-t * 0.011, t * 0.008);
    };
    count++;
  });
  return count;
}
