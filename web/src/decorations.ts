// decorations.ts — the decorations page (web/decorations.html, S-511): every piece a build can
// place, grouped by style and then kind, from pieces/list.json (scripts/list_pieces.py). Each
// piece is drawn from its own pack model as a dungeon's view draws it: one shared renderer
// draws the cards' pictures as they come into view, a second one turns the opened piece.

import * as THREE from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
import { GLTFLoader, type GLTF } from "three/examples/jsm/loaders/GLTFLoader.js";
import { applyAddedLight, applyFrameFlips } from "./scene";

interface Piece {
  name: string; pack: string; kind: string; style: string; mount: string; file: string;
  scale: number; front: string; upside_down: boolean; stand_in: boolean;
}
interface Listing { metres_per_unit: number; pieces: Piece[] }

const BASE = "pieces/";
/** A pack's flame (packs/gltf.py ADDING): the material that adds its light. */
const ADDING = "AddAlpha_MPLBasicA.fx";
const BACKGROUND = 0x2b303b;
const FOV = 30;
const THUMB = 360;                  // a card's picture, pixels a side
const LOADS = 4;                    // pieces fetched at once for the cards
const PERSON = 6;                   // units tall
const STILL = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const GOES: Record<string, [string, string]> = {    // on the page, and for the filter
  floor: ["On the floor", "floor"], wall: ["On a wall", "wall"],
  ceiling: ["From the ceiling", "ceiling"], raised: ["On a table", "table"],
};
/** Which way to turn a model so that its front looks at the camera (+z). */
const YAW: Record<string, number> = { "+z": 0, "-z": Math.PI, "+x": -Math.PI / 2, "-x": Math.PI / 2 };

let metres = 0.3048;                // a unit, from the list

function el<K extends keyof HTMLElementTagNameMap>(tag: K, cls = "", text = ""):
  HTMLElementTagNameMap[K] {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text) e.textContent = text;
  return e;
}

const byId = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
const words = (s: string) => s.replace(/_/g, " ");
const styleName = (s: string) =>
  s === "neutral" ? "Common" : words(s).replace(/^./, (c) => c.toUpperCase());
const what = (p: Piece) => `${styleName(p.style)} ${words(p.kind)} · ${GOES[p.mount][0]}`
  + (p.stand_in ? " · plain stand-in" : "");

// -- a piece as a dungeon draws it ------------------------------------------------------------

const loader = new GLTFLoader();

interface Loaded { root: THREE.Group; box: THREE.Box3 }

function materialsOf(root: THREE.Object3D): Set<THREE.MeshStandardMaterial> {
  const out = new Set<THREE.MeshStandardMaterial>();
  root.traverse((o: THREE.Object3D) => {
    const mesh = o as THREE.Mesh;
    if (mesh.isMesh) out.add(mesh.material as THREE.MeshStandardMaterial);
  });
  return out;
}

/** The pack file's materials made what exporters/gltf/preview.py writes for a dungeon: matt,
 *  repeating smoothed pictures, one-sided unless see-through, glowing by their own picture, and
 *  the flame's `extras` in the words the viewer reads (`adds`, `frames`). */
function asInADungeon(gltf: GLTF, anisotropy: number): void {
  const named: { name?: string }[] = gltf.parser.json.textures ?? [];
  for (const mat of materialsOf(gltf.scene)) {
    mat.metalness = 0;
    mat.roughness = 1;
    mat.vertexColors = false;
    if (!mat.transparent && !mat.alphaTest) mat.side = THREE.FrontSide;
    if (mat.transparent) mat.depthWrite = false;
    if (mat.map) {
      mat.map.wrapS = mat.map.wrapT = THREE.RepeatWrapping;
      mat.map.magFilter = THREE.LinearFilter;
      mat.map.minFilter = THREE.LinearMipmapLinearFilter;
      mat.map.anisotropy = anisotropy;
      mat.map.needsUpdate = true;
    }
    if (mat.emissive.r + mat.emissive.g + mat.emissive.b > 0) {
      mat.emissive.set(0xffffff);
      mat.emissiveMap = mat.map;
    }
    const extras = mat.userData;
    extras.adds = extras.eq?.shader === ADDING;
    if (Array.isArray(extras.frames)) {
      extras.frames = { ms: extras.frame_ms,
        textures: extras.frames.map((n: string) => named.findIndex((t) => t.name === n)) };
    }
  }
}

/** The piece in metres, Y up (glTF), its front to +z, standing on y = 0 about the middle. */
async function load(p: Piece, renderer: THREE.WebGLRenderer, alight: boolean): Promise<Loaded> {
  const gltf = await loader.loadAsync(BASE + p.file);
  const anisotropy = renderer.capabilities.getMaxAnisotropy();
  asInADungeon(gltf, anisotropy);
  applyAddedLight(gltf.scene);
  if (alight) {
    await applyFrameFlips(gltf.scene, (i) => gltf.parser.getDependency("texture", i), anisotropy);
  }
  const turned = new THREE.Group();
  turned.add(gltf.scene);
  turned.scale.setScalar(p.scale);
  turned.rotation.y = YAW[p.front] ?? 0;
  const flipped = new THREE.Group();
  flipped.add(turned);
  if (p.upside_down) flipped.rotation.x = Math.PI;
  const root = new THREE.Group();
  root.add(flipped);
  const box = new THREE.Box3().setFromObject(root);
  const mid = box.getCenter(new THREE.Vector3());
  flipped.position.set(-mid.x, -box.min.y, -mid.z);
  box.translate(flipped.position);
  return { root, box };
}

function dispose(root: THREE.Object3D): void {
  const textures = new Set<THREE.Texture>();
  root.traverse((o: THREE.Object3D) => (o as THREE.Mesh).geometry?.dispose());
  for (const mat of materialsOf(root)) {
    for (const v of [mat.map, mat.emissiveMap, ...((mat as unknown as
      { frameMaps?: THREE.Texture[] }).frameMaps ?? [])]) if (v) textures.add(v);
    mat.dispose();
  }
  for (const t of textures) {
    t.dispose();
    (t.source.data as Partial<ImageBitmap> | null)?.close?.();
  }
}

function sizeText(box: THREE.Box3): string {
  const s = box.getSize(new THREE.Vector3());
  const u = (v: number) => (v / metres).toFixed(1);
  return `${u(s.x)} wide · ${u(s.z)} deep · ${u(s.y)} tall (units)`;
}

function lit(): THREE.Scene {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(BACKGROUND);
  scene.add(new THREE.HemisphereLight(0xffffff, 0x8a8078, 2.8));
  const key = new THREE.DirectionalLight(0xfff4e8, 1.4);
  key.position.set(-1, 2, 2);
  const fill = new THREE.DirectionalLight(0xc8d4ff, 0.5);
  fill.position.set(2, 0.5, -1);
  scene.add(key, fill);
  return scene;
}

/** Put `camera` where all of `box` is in view, looking at `target` from the side its mount is
 *  seen from; returns the distance. */
function frame(camera: THREE.PerspectiveCamera, box: THREE.Box3, target: THREE.Vector3,
               p: Piece): number {
  const size = box.getSize(new THREE.Vector3());
  const flat = p.mount !== "wall" && size.y < 0.3 * Math.max(size.x, size.z);
  const up = p.mount === "ceiling" ? -10 : flat ? 40 : p.mount === "wall" ? 8 : 20;
  const lift = THREE.MathUtils.degToRad(up), round = THREE.MathUtils.degToRad(28);
  const back = new THREE.Vector3(Math.sin(round) * Math.cos(lift), Math.sin(lift),
    Math.cos(round) * Math.cos(lift));
  const right = new THREE.Vector3(0, 1, 0).cross(back).normalize();
  const above = back.clone().cross(right);
  const v = Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)), h = v * camera.aspect;
  let far = 0.05;
  for (let i = 0; i < 8; i++) {
    const c = new THREE.Vector3(i & 1 ? box.max.x : box.min.x, i & 2 ? box.max.y : box.min.y,
      i & 4 ? box.max.z : box.min.z).sub(target);
    far = Math.max(far, c.dot(back) + Math.abs(c.dot(right)) / h,
      c.dot(back) + Math.abs(c.dot(above)) / v);
  }
  far *= 1.08;
  camera.position.copy(target).addScaledVector(back, far);
  camera.near = Math.min(0.02, far / 100);
  camera.far = far * 40;
  camera.lookAt(target);
  camera.updateProjectionMatrix();
  return far;
}

// -- the cards --------------------------------------------------------------------------------

interface Card { piece: Piece; button: HTMLButtonElement; pic: HTMLElement; size: HTMLElement }

const cards: Card[] = [];
const waiting = new Set<Card>();    // in or near the view and not drawn yet
let loading = 0;
let thumbs: { renderer: THREE.WebGLRenderer; scene: THREE.Scene; camera: THREE.PerspectiveCamera };

const seen = new IntersectionObserver((entries) => {
  for (const e of entries) {
    const card = cards[Number((e.target as HTMLElement).dataset.n)];
    if (e.isIntersecting) waiting.add(card);
    else waiting.delete(card);
  }
  pump();
}, { rootMargin: "300px 0px" });

function pump(): void {
  while (loading < LOADS && waiting.size) {
    const card = waiting.values().next().value as Card;
    waiting.delete(card);
    seen.unobserve(card.button);
    loading++;
    void draw(card).finally(() => { loading--; pump(); });
  }
}

/** A card's picture: the piece drawn once, its flames still, and let go. */
async function draw(card: Card): Promise<void> {
  const { renderer, scene, camera } = thumbs;
  try {
    const { root, box } = await load(card.piece, renderer, false);
    scene.add(root);
    frame(camera, box, box.getCenter(new THREE.Vector3()), card.piece);
    renderer.render(scene, camera);
    // toBlob takes the picture as it is now, before another card is drawn over it.
    renderer.domElement.toBlob((blob: Blob | null) => {
      if (!blob) return;
      const img = el("img");
      img.alt = "";
      img.src = URL.createObjectURL(blob);
      card.pic.replaceChildren(img);
    }, "image/webp", 0.92);
    card.size.textContent = sizeText(box);
    scene.remove(root);
    dispose(root);
  } catch (e) {
    console.error(`${card.piece.name} didn't load: ${e}`);
    card.pic.textContent = "Didn't load";
  }
}

function cardOf(piece: Piece): HTMLButtonElement {
  const button = el("button", "card");
  button.type = "button";
  button.dataset.n = String(cards.length);
  button.dataset.search = [piece.name, piece.kind, words(piece.kind), styleName(piece.style),
    GOES[piece.mount][1], piece.stand_in ? "stand-in" : ""].join(" ").toLowerCase();
  const pic = el("span", "pic", "…");
  const size = el("span", "line muted-text");
  button.append(pic, el("code", "", piece.name), el("span", "line",
    GOES[piece.mount][0] + (piece.stand_in ? " · plain stand-in" : "")), size);
  button.addEventListener("click", () => open(piece, "push"));
  cards.push({ piece, button, pic, size });
  seen.observe(button);
  return button;
}

function render(pieces: Piece[]): void {
  const main = byId("gallery"), nav = byId("groups");
  main.replaceChildren();
  const rank = (s: string) => (s === "neutral" ? "" : styleName(s));
  const styles = [...new Set(pieces.map((p) => p.style))].sort((a, b) => rank(a).localeCompare(rank(b)));
  for (const style of styles) {
    const own = pieces.filter((p) => p.style === style)
      .sort((a, b) => a.kind.localeCompare(b.kind) || a.name.localeCompare(b.name));
    const sec = el("section");
    sec.id = style;
    sec.append(el("h2", "", styleName(style)));
    for (const kind of [...new Set(own.map((p) => p.kind))]) {
      const block = el("div", "kind");
      const grid = el("div", "grid");
      grid.append(...own.filter((p) => p.kind === kind).map(cardOf));
      block.append(el("h3", "", words(kind)), grid);
      sec.append(block);
    }
    main.append(sec);
    const link = el("a", "", styleName(style));
    link.href = `#${style}`;
    const item = el("span");
    item.append(link, el("span", "count", ` ${own.length}`));
    nav.append(item);
  }
}

function applyFilter(text: string): void {
  const want = text.toLowerCase().split(/\s+/).filter(Boolean);
  for (const { button } of cards) {
    button.hidden = !want.every((w) => (button.dataset.search ?? "").includes(w));
  }
  for (const group of document.querySelectorAll<HTMLElement>("#gallery .kind, #gallery section")) {
    group.hidden = !group.querySelector(".card:not([hidden])");
  }
}

// -- the opened piece -------------------------------------------------------------------------

const dialog = byId<HTMLDialogElement>("large");
const person = byId<HTMLInputElement>("person");
let view: {
  renderer: THREE.WebGLRenderer; scene: THREE.Scene; camera: THREE.PerspectiveCamera;
  controls: OrbitControls; figure: THREE.Group;
} | null = null;
let shown: { card: Card; loaded: Loaded | null } | null = null;
let pushed = false;                 // the open piece has its own step in the history

/** A plain figure as tall as a person, its feet at y = 0. */
function figure(): THREE.Group {
  const tall = PERSON * metres, k = tall / 1.83;
  const skin = new THREE.MeshStandardMaterial({ color: 0x8f98a8, roughness: 1, metalness: 0 });
  const out = new THREE.Group();
  const part = (g: THREE.BufferGeometry, x: number, y: number) => {
    const mesh = new THREE.Mesh(g, skin);
    mesh.position.set(x * k, y * k, 0);
    mesh.scale.setScalar(k);
    out.add(mesh);
  };
  for (const side of [-1, 1]) {
    part(new THREE.CylinderGeometry(0.075, 0.06, 0.86, 10), side * 0.1, 0.43);       // legs
    part(new THREE.CylinderGeometry(0.05, 0.04, 0.68, 8), side * 0.23, 1.13);        // arms
  }
  part(new THREE.CylinderGeometry(0.2, 0.15, 0.64, 12), 0, 1.18);                    // body
  part(new THREE.CylinderGeometry(0.06, 0.06, 0.1, 10), 0, 1.54);                    // neck
  part(new THREE.SphereGeometry(0.13, 16, 12), 0, 1.70);                             // head
  return out;
}

function makeView() {
  const renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setPixelRatio(window.devicePixelRatio);
  byId("stage").append(renderer.domElement);
  const scene = lit();
  const camera = new THREE.PerspectiveCamera(FOV, 1, 0.02, 100);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enablePan = false;
  const body = figure();
  scene.add(body);
  new ResizeObserver(() => { fit(); reframe(); }).observe(byId("stage"));
  return { renderer, scene, camera, controls, figure: body };
}

function fit(): void {
  const stage = byId("stage");
  if (!view || !stage.clientWidth || !stage.clientHeight) return;
  view.renderer.setSize(stage.clientWidth, stage.clientHeight, false);
  view.camera.aspect = stage.clientWidth / stage.clientHeight;
  view.camera.updateProjectionMatrix();
}

/** The camera back on the piece (and the person beside it), which stays the middle of the turn. */
function reframe(): void {
  if (!view || !shown?.loaded) return;
  const { box } = shown.loaded;
  view.figure.visible = person.checked;
  view.figure.position.set(box.max.x + 0.5, 0, 0);
  const all = box.clone();
  if (person.checked) all.union(new THREE.Box3().setFromObject(view.figure));
  const target = box.getCenter(new THREE.Vector3());
  const far = frame(view.camera, all, target, shown.card.piece);
  view.controls.target.copy(target);
  view.controls.minDistance = Math.min(0.15, far / 4);
  view.controls.maxDistance = far * 4;
  view.controls.update();
}

function letGo(): void {
  if (shown?.loaded) {
    view?.scene.remove(shown.loaded.root);
    dispose(shown.loaded.root);
  }
  shown = null;
}

function address(piece: string | null): string {
  const url = new URL(location.href);
  if (piece) url.searchParams.set("piece", piece);
  else url.searchParams.delete("piece");
  return url.pathname + url.search + url.hash;
}

/** Open `piece` large. `how`: a new step in the history, the same step, or the address's own. */
async function open(piece: Piece, how: "push" | "replace" | "asked"): Promise<void> {
  const card = cards.find((c) => c.piece === piece)!;
  if (how === "push") { history.pushState(null, "", address(piece.name)); pushed = true; }
  if (how === "replace") history.replaceState(null, "", address(piece.name));
  if (!dialog.open) dialog.showModal();
  view ??= makeView();
  letGo();
  const mine = { card, loaded: null as Loaded | null };
  shown = mine;
  byId("large-name").textContent = piece.name;
  byId("large-what").textContent = what(piece);
  byId("large-size").textContent = "Loading…";
  view.figure.visible = false;
  fit();
  try {
    const loaded = await load(piece, view.renderer, !STILL);
    if (shown !== mine) { dispose(loaded.root); return; }
    mine.loaded = loaded;
    view.scene.add(loaded.root);
    byId("large-size").textContent = sizeText(loaded.box);
    reframe();
  } catch (e) {
    console.error(`${piece.name} didn't load: ${e}`);
    if (shown === mine) byId("large-size").textContent = "This piece didn't load.";
  }
}

function step(by: number): void {
  if (!shown) return;
  // In the page's order, among the pieces the filter leaves.
  const list = cards.filter((c) => !c.button.hidden || c === shown!.card);
  const at = list.indexOf(shown.card);
  void open(list[(at + by + list.length) % list.length].piece, "replace");
}

/** Close the view, leaving the address as `keep` says. */
function shut(keep = false): void {
  if (!shown) return;
  const { button } = shown.card;
  letGo();
  if (dialog.open) dialog.close();
  if (!keep) {
    if (pushed) history.back();
    else history.replaceState(null, "", address(null));
  }
  pushed = false;
  button.focus();
}

function animate(): void {
  requestAnimationFrame(animate);
  // Drawn each frame while open: the flames flip as they are drawn.
  if (view && dialog.open) view.renderer.render(view.scene, view.camera);
}

function asked(): Piece | undefined {
  const name = new URLSearchParams(location.search).get("piece");
  return cards.find((c) => c.piece.name === name)?.piece;
}

async function main(): Promise<void> {
  const filter = byId<HTMLInputElement>("filter");
  try {
    const res = await fetch(BASE + "list.json");
    if (!res.ok) throw new Error(`${res.status} ${await res.text()}`);
    const list = await res.json() as Listing;
    metres = list.metres_per_unit;
    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setSize(THUMB, THUMB, false);
    thumbs = { renderer, scene: lit(), camera: new THREE.PerspectiveCamera(FOV, 1, 0.02, 100) };
    render(list.pieces);
  } catch (e) {
    byId("gallery").replaceChildren(el("p", "muted", `The decorations didn't load (${e}).`));
    return;
  }
  filter.addEventListener("input", () => applyFilter(filter.value));
  const q = new URLSearchParams(location.search).get("q");
  if (q) { filter.value = q; applyFilter(q); }

  byId("prev").addEventListener("click", () => step(-1));
  byId("next").addEventListener("click", () => step(1));
  byId("close").addEventListener("click", () => shut());
  person.addEventListener("change", reframe);
  dialog.addEventListener("cancel", (e) => { e.preventDefault(); shut(); });
  dialog.addEventListener("keydown", (e) => {
    if (e.key === "ArrowLeft") step(-1);
    else if (e.key === "ArrowRight") step(1);
    else return;
    e.preventDefault();
  });
  window.addEventListener("popstate", () => {
    const piece = asked();
    if (piece) void open(piece, "asked");
    else { pushed = false; shut(true); }
  });
  animate();
  const first = asked();
  if (first) void open(first, "asked");
}

void main();
