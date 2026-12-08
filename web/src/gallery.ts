// gallery.ts — the feature gallery (step 342, S-342-Req-2): `/?gallery=<name>` shows one
// feature kind across many seeds, each room cut out of its own build by
// scripts/feature_gallery.py (GET /api/gallery/<name>), side by side. Each tile turns slowly,
// can be dragged round, and links to the whole build focused on it (focus=, address.ts).
// One renderer draws every tile into its own rectangle of a canvas behind the grid.

import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";

export interface GalleryTile {
  seed: number; focus: string; room: string | null; label: string; glb: string;
  triangles: number; zone: string; link: string;
}
export interface GalleryManifest {
  name: string; kind: string; theme: string; seeds: string; searched: number; made: string;
  build_commit: string; tiles: GalleryTile[];
}

/** The camera that takes a tile's model in: from the south and above, `turn` radians round
 *  it, far enough that its whole box shows at the tile's field of view. Z is up. */
export function tileCamera(box: { min: number[]; max: number[] }, turn: number, fov = 45):
  { pos: [number, number, number]; target: [number, number, number] } {
  const c = [0, 1, 2].map((k) => (box.min[k] + box.max[k]) / 2);
  const r = Math.max(1, Math.hypot(box.max[0] - box.min[0], box.max[1] - box.min[1],
    box.max[2] - box.min[2]) / 2);
  const dist = r / Math.sin((fov / 2) * Math.PI / 180);
  const up = 0.85;                                   // about 50 degrees over the horizon
  const a = -Math.PI / 2 + turn;                     // turn 0: from the south (-Y)
  return {
    pos: [c[0] + Math.cos(a) * dist * Math.cos(up), c[1] + Math.sin(a) * dist * Math.cos(up),
      c[2] + dist * Math.sin(up)],
    target: [c[0], c[1], c[2]],
  };
}

interface Tile { el: HTMLElement; scene: THREE.Scene; camera: THREE.PerspectiveCamera;
  box: THREE.Box3 | null; turn: number; dragging: boolean }

/** Cover the page with the gallery `name`. Answers false when there is none. */
export async function openGallery(name: string): Promise<boolean> {
  const overlay = document.createElement("div");
  overlay.id = "gallery";
  overlay.style.cssText = "position:fixed;inset:0;z-index:50;overflow:auto;background:#0a0a12;" +
    "color:#ddd;font:13px system-ui,sans-serif;padding:12px";
  document.body.append(overlay);
  const res = await fetch(`/api/gallery/${encodeURIComponent(name)}`);
  if (!res.ok) {
    overlay.textContent = `No gallery "${name}" (run scripts/feature_gallery.py first).`;
    return false;
  }
  const m = (await res.json()) as GalleryManifest;
  document.title = `${m.kind} gallery — eq_s3d`;
  const head = document.createElement("h2");
  head.style.cssText = "margin:0 0 4px;font-size:16px";
  head.textContent = `${m.kind}${m.theme ? ` · ${m.theme}` : ""}: ${m.tiles.length} found over ` +
    `${m.searched} seeds (${m.seeds})`;
  const note = document.createElement("p");
  note.style.cssText = "margin:0 0 10px;color:#999";
  note.textContent = `Each tile is one room cut out of its own whole build (ceiling off), built ${m.made} ` +
    `at ${m.build_commit}. Drag to turn; click a label to open the whole zone on it.`;
  const grid = document.createElement("div");
  grid.style.cssText = "display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:10px";
  overlay.append(head, note, grid);

  const canvas = document.createElement("canvas");
  canvas.style.cssText = "position:fixed;inset:0;width:100%;height:100%;pointer-events:none;z-index:51";
  document.body.append(canvas);
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
  renderer.setPixelRatio(window.devicePixelRatio);
  renderer.setScissorTest(true);
  const loader = new GLTFLoader();
  const tiles: Tile[] = [];

  for (const t of m.tiles) {
    const cell = document.createElement("div");
    cell.style.cssText = "border:1px solid #333;border-radius:4px;background:#11111c";
    const view = document.createElement("div");
    view.style.cssText = "height:260px;cursor:grab";
    const label = document.createElement("a");
    label.href = t.link;
    label.target = "_blank";
    label.textContent = t.label;
    label.title = "The whole build, focused on this";
    label.style.cssText = "display:block;padding:6px 8px;color:#8cf;text-decoration:none";
    cell.append(view, label);
    grid.append(cell);
    const scene = new THREE.Scene();
    scene.add(new THREE.AmbientLight(0x6a7080, 1.6));
    const sun = new THREE.DirectionalLight(0xfff0e0, 1.6);
    sun.position.set(300, -400, 600);
    scene.add(sun);
    const camera = new THREE.PerspectiveCamera(45, 1, 1, 20000);
    camera.up.set(0, 0, 1);
    const tile: Tile = { el: view, scene, camera, box: null, turn: 0, dragging: false };
    tiles.push(tile);
    let lastX = 0;
    view.addEventListener("pointerdown", (e) => { tile.dragging = true; lastX = e.clientX; view.setPointerCapture(e.pointerId); });
    view.addEventListener("pointerup", () => { tile.dragging = false; });
    view.addEventListener("pointermove", (e) => {
      if (!tile.dragging) return;
      tile.turn += (e.clientX - lastX) * 0.01;
      lastX = e.clientX;
    });
    loader.loadAsync(`/api/gallery/${encodeURIComponent(m.name)}/${encodeURIComponent(t.glb)}`)
      .then((gltf: { scene: THREE.Object3D }) => {
        scene.add(gltf.scene);
        tile.box = new THREE.Box3().setFromObject(gltf.scene);
      })
      .catch((err: unknown) => { label.textContent = `${t.label} (failed to load)`; console.warn("[gallery]", err); });
  }

  let last = performance.now();
  const draw = () => {
    requestAnimationFrame(draw);
    const now = performance.now();
    const dt = Math.min((now - last) / 1000, 0.05);
    last = now;
    const w = canvas.clientWidth, h = canvas.clientHeight;
    if (canvas.width !== Math.floor(w * renderer.getPixelRatio()) ||
        canvas.height !== Math.floor(h * renderer.getPixelRatio())) renderer.setSize(w, h, false);
    renderer.setScissor(0, 0, w, h);
    renderer.clear();
    for (const t of tiles) {
      const r = t.el.getBoundingClientRect();
      if (!t.box || r.bottom < 0 || r.top > h || r.right < 0 || r.left > w) continue;
      if (!t.dragging) t.turn += dt * 0.15;
      const v = tileCamera({ min: t.box.min.toArray(), max: t.box.max.toArray() }, t.turn);
      t.camera.aspect = r.width / r.height;
      t.camera.updateProjectionMatrix();
      t.camera.position.set(...v.pos);
      t.camera.lookAt(...v.target);
      const y = h - r.bottom;
      renderer.setViewport(r.left, y, r.width, r.height);
      renderer.setScissor(r.left, y, r.width, r.height);
      renderer.render(t.scene, t.camera);
    }
  };
  draw();
  return true;
}
