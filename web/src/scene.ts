// scene.ts — Three.js scene, GLB loading, and overlay rendering

import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import type { EditTint, ZoneLight, ZoneSidecar } from "./api";

/** The camera's vertical field of view in degrees, for a view wider than it is tall. */
const BASE_FOV = 75;
import { applyPreviewWater } from "./water";

const REGION_COLORS: Record<string, number> = {
  water: 0x3a7ad0,
  lava: 0xd04020,
  zoneline: 0xe0c040,
  pvp: 0xc040c0,
  ice: 0x80d0e0,
  generic: 0x808080,
};

/** The sidecar's regions the Regions overlay draws as boxes: all but water (step 344,
 *  S-344-Req-1). A water region is a box (EQ's are), but its water is drawn in the mesh, a
 *  round fall or a pool's surface; a box over it reads as a square block of water. */
export function overlayRegions<T extends { kind: string }>(regions: readonly T[]): T[] {
  return regions.filter((r) => r.kind !== "water");
}

// The tint of the rooms an accepted edit touched.
const HIGHLIGHT = 0x4dd0e1;
// The edit flash (step 373, S-373-Req-1): the tint shows at full for FLASH_HOLD seconds, fades
// out over FLASH_FADE, then is dropped. The user, 2026-12-08: "at most flash and then fade".
export const FLASH_HOLD = 0.3;
export const FLASH_FADE = 1.7;
/** The flash's strength `t` seconds after it started: 1 held, then down to 0, then 0. */
export function flashLevel(t: number): number {
  if (t <= FLASH_HOLD) return 1;
  return Math.max(0, 1 - (t - FLASH_HOLD) / FLASH_FADE);
}

// Lava light (step 253, S-253-Req-1): a warm point light over each lava pool, so the
// pool lights its pit and the room round it. Preview only; the .eqg never sees it.
/** The most pools lit in one zone (each light costs every lit fragment a term). */
export const LAVA_LIGHTS_MAX = 4;
const LAVA_LIGHT_COLOR = 0xff7a2a;
/** How far over the lava's surface the light hangs: about the floor round a sunk pool. */
const LAVA_LIGHT_LIFT = 14;
/** Reach = the pool's half-diagonal times this, clamped to [MIN, MAX] units. */
const LAVA_REACH_PER_SIZE = 6;
const LAVA_REACH_MIN = 120;
const LAVA_REACH_MAX = 600;

/** One pool's light, in the sidecar's (uncentred) frame. */
export interface LavaPoolLight {
  pool: string;                         // the pool's stem, `lava_<n>`
  pos: [number, number, number];
  distance: number;                     // three's PointLight range, 0 past it
  intensity: number;
  size: number;                         // the pool's plan area, the cap's sort key
}

/** A lava region's pool: `lava_<n>` of `ALV_lava_<n>` or `ALV_lava_<n>_<k>` (a pool is
 *  laid as strips, generators/semantics.py `lava_stem`). */
export function lavaStem(name: string): string {
  const id = name.startsWith("ALV_") ? name.slice(4) : name;
  return id.split("_").slice(0, 2).join("_");
}

/** The sidecar's lava regions as one light per pool, largest pools first, at most
 *  `max`: over the plan centroid of its strips, LAVA_LIGHT_LIFT over its surface (the
 *  regions' top), reaching by the pool's size. None without lava. */
export function lavaPoolLights(
  regions: readonly { name: string; kind: string; center: number[]; extent: number[] }[],
  max = LAVA_LIGHTS_MAX,
): LavaPoolLight[] {
  const pools = new Map<string, { a: number; sx: number; sy: number; top: number;
    x0: number; y0: number; x1: number; y1: number }>();
  for (const r of regions) {
    if (r.kind !== "lava") continue;
    const [cx, cy, cz] = r.center;
    const [ex, ey, ez] = r.extent;
    const a = Math.max(4 * ex * ey, 1e-6);
    const stem = lavaStem(r.name);
    const p = pools.get(stem) ?? { a: 0, sx: 0, sy: 0, top: -Infinity,
      x0: Infinity, y0: Infinity, x1: -Infinity, y1: -Infinity };
    p.a += a; p.sx += a * cx; p.sy += a * cy;
    p.top = Math.max(p.top, cz + ez);
    p.x0 = Math.min(p.x0, cx - ex); p.y0 = Math.min(p.y0, cy - ey);
    p.x1 = Math.max(p.x1, cx + ex); p.y1 = Math.max(p.y1, cy + ey);
    pools.set(stem, p);
  }
  const out: LavaPoolLight[] = [];
  for (const [pool, p] of pools) {
    const half = Math.hypot(p.x1 - p.x0, p.y1 - p.y0) / 2;
    const distance = Math.min(LAVA_REACH_MAX, Math.max(LAVA_REACH_MIN, half * LAVA_REACH_PER_SIZE));
    // Physically based falloff (decay 2): about 1.5 at a third of the reach.
    out.push({ pool, pos: [p.sx / p.a, p.sy / p.a, p.top + LAVA_LIGHT_LIFT], distance,
      intensity: (distance * distance) / 6, size: p.a });
  }
  out.sort((a, b) => b.size - a.size || (a.pool < b.pool ? -1 : 1));
  return out.slice(0, Math.max(0, max));
}

// View lights (step 370, S-370-Req-1, S-370-Req-2): the zone's own ZON lights nearest the
// camera light the view as live point lights, so what reads lit or dark matches the game.
// A fixed pool of ZONE_LIGHTS_MAX lights is made once (three compiles a shader per light
// count; a changing count would recompile every material as the camera moves); a slot with
// no light to carry sits at intensity 0. Preview only; the .eqg never sees it.
/** The most ZON lights lit at once (each costs every lit fragment a term). */
export const ZONE_LIGHTS_MAX = 8;
/** A ZON light's strength at its middle, before its colour (the sun is 1.6). Decay 0: three's
 *  window falls smoothly from the middle to nothing at the light's reach, as the game's do. */
export const ZONE_LIGHT_INTENSITY = 2.0;
/** How far the camera moves (units) before the nearest lights are picked again. */
const ZONE_LIGHT_REPICK = 12;
/** The zone types roofed over: the sun and fill dim there so the zone's lights carry the
 *  room (a city, a wilderness and an outdoor dungeon keep the sky). */
export const INDOOR_ZONE_TYPES: readonly string[] = ["dungeon"];
/** The sky's lights outdoors and indoors: [ambient, sun, fill]. */
export const SKY_OUTDOOR: readonly [number, number, number] = [1.4, 1.6, 0.6];
export const SKY_INDOOR: readonly [number, number, number] = [1.1, 0.45, 0.25];

/** The sky's [ambient, sun, fill] intensities for a zone type. */
export function skyLevels(zoneType: string | undefined): readonly [number, number, number] {
  return INDOOR_ZONE_TYPES.includes(zoneType ?? "") ? SKY_INDOOR : SKY_OUTDOOR;
}

/** The ZON lights nearest `eye` (the sidecar's uncentred frame), at most `max`: by how far
 *  the eye stands outside each light's reach (0 inside it), then by distance, then by name,
 *  so the lights whose reach holds or nears the camera come first. */
export function nearestZoneLights<T extends { name: string; pos: number[]; radius: number }>(
  lights: readonly T[], eye: readonly number[], max = ZONE_LIGHTS_MAX,
): T[] {
  const keyed = lights.map((l) => {
    const d = Math.hypot(l.pos[0] - eye[0], l.pos[1] - eye[1], l.pos[2] - eye[2]);
    return { l, out: Math.max(0, d - l.radius), d };
  });
  keyed.sort((a, b) => a.out - b.out || a.d - b.d || (a.l.name < b.l.name ? -1 : a.l.name > b.l.name ? 1 : 0));
  return keyed.slice(0, Math.max(0, max)).map((k) => k.l);
}

// Look focus (step 342, S-342-Req-1): a look link's `focus=` names a room, a corridor,
// a region or a point. The whole zone is still built (joins between rooms are what a look
// so often checks); the view frames that one thing and clips the rest away (the GLB is one
// terrain mesh, so a clip box is how "the other rooms" hide). Boxes are [x0, y0, z0, x1,
// y1, z1] in the sidecar's (uncentred) frame.
export type Box6 = [number, number, number, number, number, number];

/** How far under a room's floor its box reaches (a sunk pool, a pit, a fissure). */
export const FOCUS_BELOW = 80;
/** How far over a room's floor its box reaches when no room stands over it. */
export const FOCUS_ABOVE = 260;
/** A room whose floor is this near another's (or nearer) is beside it, not over or under it:
 *  their plans only seem to overlap, and capping there cut the room's own roof or pit. */
export const FOCUS_STOREY = 20;
/** What the clip takes past a room's plan on each side: a wall stands on the plan's edge, and
 *  the sidecar rounds an outline to 0.1, which left whole walls just outside it. */
export const FOCUS_MARGIN = 1;
/** The least half-width the clip takes round a room with no outline (a rectangle, a classic
 *  room): the sidecar holds no size for it. The widest room any race may draw is a giant's, 286
 *  from its centre (semantics.room_bands); tests/test_look_focus.py holds the two together. */
export const FOCUS_BARE_HALF = 290;
/** What a corridor's box and a point's box take round their own extent. */
export const FOCUS_PAD = 60;
export const FOCUS_POINT_HALF = 150;
/** The camera's height over the focused floor, and the most of a room's height it may take:
 *  over a low room's roof the view looks in from outside, with no roof to see. */
export const FOCUS_EYE = 40;
export const FOCUS_EYE_SHARE = 0.6;
/** A room name's width, and how far over its floor it floats: read from above a dungeon. */
const NAME_WIDTH = 90;
const NAME_LIFT = 30;
/** A name's width under a focus: the camera stands in the room, where a big one hides the look. */
const NAME_NEAR_WIDTH = 8;

export interface FocusView {
  kind: "room" | "corridor" | "region" | "point";
  id: string;                          // as asked
  room: string | null;                 // the room it is in (a region's, a point's), or its own
  target: [number, number, number];    // what the camera looks at
  box: Box6;                           // what is framed
  neighbours: string[];                // the rooms joined to it, sorted
  wideBox: Box6;                       // `box` grown over the neighbours' rooms
  clip: Box6;                          // what stays drawn: `box` out to its room's walls
  wideClip: Box6;                      // the same for `wideBox`
  eye: [number, number, number];
  yaw: number;                         // radians about Z, 0 facing +X
  pitch: number;                       // radians, below the horizon negative
}

type FocusSidecar = Pick<ZoneSidecar, "rooms" | "regions" | "layout"> & {
  corridors?: { id: string; from_room: string; to_room: string }[];
  lights?: ZoneSidecar["lights"];
};

const union = (a: Box6, b: Box6): Box6 => [Math.min(a[0], b[0]), Math.min(a[1], b[1]),
  Math.min(a[2], b[2]), Math.max(a[3], b[3]), Math.max(a[4], b[4]), Math.max(a[5], b[5])];
const overlapsXY = (a: Box6, b: Box6) => a[0] < b[3] && b[0] < a[3] && a[1] < b[4] && b[1] < a[4];

/** The points of a room's outline rings, or none when it has no usable outline. */
function outlinePoints(sc: FocusSidecar, id: string): number[][] {
  const pts = (sc.layout?.rooms?.[id]?.outline ?? []).flat().filter((p) => p.length >= 2);
  return pts.length >= 3 ? pts : [];
}

/** A room's plan rectangle: its outline rings' bounds, else (a classic layout, a city) a
 *  disc about its centre half the way to the nearest other room (drawOldTint's rule). */
function roomPlan(sc: FocusSidecar, id: string): [number, number, number, number] | null {
  const room = (sc.rooms ?? []).find((r) => r.id === id);
  if (!room) return null;
  const pts = outlinePoints(sc, id);
  if (pts.length) {
    const xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]);
    return [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)];
  }
  let nearest = Infinity;
  for (const r of sc.rooms ?? []) {
    if (r.id !== id) nearest = Math.min(nearest, Math.hypot(r.center[0] - room.center[0], r.center[1] - room.center[1]));
  }
  const rad = Math.max(30, Math.min(120, Number.isFinite(nearest) ? nearest * 0.45 : 80));
  return [room.center[0] - rad, room.center[1] - rad, room.center[0] + rad, room.center[1] + rad];
}

/** How far over its floor a room's name floats: `far` to be read from above the dungeon,
 *  `near` at four fifths of the room's height for a focus. The sidecar's room holds no
 *  height, but its own lamp hangs at three quarters of it; a room with no lamp keeps `far`. */
export function nameLifts(center: [number, number, number],
  lights: ZoneSidecar["lights"]): { far: number; near: number } {
  const [x, y, floor] = center;
  // The lowest one over this floor: a room stacked above has its lamp at the same spot.
  const lamps = lights.filter((l) => Math.abs(l.pos[0] - x) < 1 && Math.abs(l.pos[1] - y) < 1
    && l.pos[2] > floor).map((l) => l.pos[2] - floor);
  return { far: NAME_LIFT, near: lamps.length ? Math.min(...lamps) * (0.8 / 0.75) : NAME_LIFT };
}

/** A room's height as its own lamp tells it (see nameLifts), or Infinity with no lamp. */
function roomHeight(center: [number, number, number], lights: ZoneSidecar["lights"]): number {
  const over = lights.filter((l) => Math.abs(l.pos[0] - center[0]) < 1
    && Math.abs(l.pos[1] - center[1]) < 1 && l.pos[2] > center[2]).map((l) => l.pos[2] - center[2]);
  return Math.min(...over) / 0.75;
}

/** A room's box: its plan, from FOCUS_BELOW under its floor (or half way to a room under
 *  it) to FOCUS_ABOVE over it (or just under the floor of a room over it). */
export function roomBox(sc: FocusSidecar, id: string): Box6 | null {
  const plan = roomPlan(sc, id);
  const room = (sc.rooms ?? []).find((r) => r.id === id);
  if (!plan || !room) return null;
  const floor = room.center[2];
  let lo = floor - FOCUS_BELOW, hi = floor + FOCUS_ABOVE;
  const flat: Box6 = [plan[0], plan[1], 0, plan[2], plan[3], 0];
  for (const r of sc.rooms ?? []) {
    if (r.id === id) continue;
    const p = roomPlan(sc, r.id);
    if (!p || !overlapsXY(flat, [p[0], p[1], 0, p[2], p[3], 0])) continue;
    const z = r.center[2];
    if (z > floor + FOCUS_STOREY) hi = Math.min(hi, z - 2);
    else if (z < floor - FOCUS_STOREY) lo = Math.max(lo, (z + floor) / 2);
  }
  return [plan[0], plan[1], lo, plan[2], plan[3], hi];
}

/** What must stay drawn for all of a room's own walls to show: its box, FOCUS_MARGIN wider on
 *  each side, and at least FOCUS_BARE_HALF about the centre when it has no outline. */
export function roomClip(sc: FocusSidecar, id: string): Box6 | null {
  const b = roomBox(sc, id);
  const room = (sc.rooms ?? []).find((r) => r.id === id);
  if (!b || !room) return null;
  const [x, y] = room.center;
  const h = outlinePoints(sc, id).length ? 0 : FOCUS_BARE_HALF;
  const m = FOCUS_MARGIN;
  return [Math.min(b[0], x - h) - m, Math.min(b[1], y - h) - m, b[2],
    Math.max(b[3], x + h) + m, Math.max(b[4], y + h) + m, b[5]];
}

/** The rooms joined to `id` by a corridor (the sidecar's corridors, else the layout's edges). */
export function roomNeighbours(sc: FocusSidecar, id: string): string[] {
  const out = new Set<string>();
  const pairs: [string, string][] = sc.corridors?.length
    ? sc.corridors.map((c) => [c.from_room, c.to_room])
    : (sc.layout?.edges ?? []).map((e) => [e[0], e[1]]);
  for (const [a, b] of pairs) {
    if (a === id) out.add(b);
    else if (b === id) out.add(a);
  }
  out.delete(id);
  return [...out].sort();
}

/** The room whose box holds the point (the one whose floor is nearest under it), or null. */
function roomAt(sc: FocusSidecar, p: number[]): string | null {
  let best: string | null = null, bestDz = Infinity;
  for (const r of sc.rooms ?? []) {
    const b = roomBox(sc, r.id);
    if (!b || p[0] < b[0] || p[0] > b[3] || p[1] < b[1] || p[1] > b[4] || p[2] < b[2] || p[2] > b[5]) continue;
    const dz = Math.abs(p[2] - r.center[2]);
    if (dz < bestDz) { best = r.id; bestDz = dz; }
  }
  return best;
}

/** The regions a focus id names: a region's own name, its name past the kind prefix
 *  (`ALV_lava_6` is `lava_6`), or its stem (`lava_6` holds `ALV_lava_6_1`). */
export function focusRegions(sc: FocusSidecar, id: string) {
  return (sc.regions ?? []).filter((r) => r.name === id || r.name.replace(/^[A-Z]{2,4}_/, "") === id
    || lavaStem(r.name) === id);
}

/** Where the camera stands to frame `target` in `box`: south of it (-Y, as a build's start
 *  faces north) inside the box, FOCUS_EYE over `floor` (lower in a room of low `height`),
 *  facing it and tilted down to it. */
function frame(box: Box6, target: [number, number, number], floor: number, back?: number, height = Infinity) {
  const depth = box[4] - box[1];
  const y = Math.max(box[1] + Math.min(20, depth * 0.1), target[1] - (back ?? Math.max(60, depth * 0.42)));
  const eye: [number, number, number] = [target[0], Math.min(y, target[1] - 1),
    Math.min(floor + FOCUS_EYE, floor + height * FOCUS_EYE_SHARE, box[5] - 4)];
  const dx = target[0] - eye[0], dy = target[1] - eye[1];
  const yaw = Math.atan2(dy, dx);
  const pitch = Math.max(-0.7, Math.min(0.2, Math.atan2(target[2] - eye[2], Math.hypot(dx, dy))));
  return { eye, yaw, pitch };
}

/** What a `focus=` value frames in this build, or null when the build has no such room,
 *  corridor or region (a point always frames). */
export function focusView(sc: FocusSidecar, focus: string): FocusView | null {
  const grow = (box: Box6, rooms: string[]) =>
    rooms.reduce((b, r) => { const rb = roomBox(sc, r); return rb ? union(b, rb) : b; }, box);
  const out = (box: Box6, rooms: (string | null)[]) =>
    rooms.reduce((b, r) => { const rc = r ? roomClip(sc, r) : null; return rc ? union(b, rc) : b; }, box);
  // `own`: the room framed whole; with the neighbours, theirs too.
  const boxes = (box: Box6, own: string | null, neighbours: string[]) => {
    const wideBox = grow(box, neighbours);
    return { box, wideBox, clip: out(box, [own]), wideClip: out(wideBox, [own, ...neighbours]) };
  };
  const point = focus.split(",").map(Number);
  if (point.length === 3 && point.every(Number.isFinite)) {
    const [x, y, z] = point;
    const h = FOCUS_POINT_HALF;
    const room = roomAt(sc, point);
    const own: Box6 = [x - h, y - h, z - FOCUS_BELOW, x + h, y + h, z + FOCUS_ABOVE];
    const box = room ? union(own, roomBox(sc, room)!) : own;
    const neighbours = room ? roomNeighbours(sc, room) : [];
    return { kind: "point", id: focus, room, target: [x, y, z], neighbours,
      ...boxes(box, room, neighbours), ...frame(box, [x, y, z], z) };
  }
  const own = (sc.rooms ?? []).find((r) => r.id === focus);
  if (own) {
    const box = roomBox(sc, focus)!;
    const target: [number, number, number] = [(box[0] + box[3]) / 2, (box[1] + box[4]) / 2, own.center[2]];
    const neighbours = roomNeighbours(sc, focus);
    return { kind: "room", id: focus, room: focus, target, neighbours,
      ...boxes(box, focus, neighbours),
      ...frame(box, target, own.center[2], undefined, roomHeight(own.center, sc.lights ?? [])) };
  }
  const corr = (sc.corridors ?? []).find((c) => c.id === focus);
  if (corr) {
    const a = (sc.rooms ?? []).find((r) => r.id === corr.from_room);
    const b = (sc.rooms ?? []).find((r) => r.id === corr.to_room);
    if (!a || !b) return null;
    const P = FOCUS_PAD;
    const box: Box6 = [Math.min(a.center[0], b.center[0]) - P, Math.min(a.center[1], b.center[1]) - P,
      Math.min(a.center[2], b.center[2]) - FOCUS_BELOW, Math.max(a.center[0], b.center[0]) + P,
      Math.max(a.center[1], b.center[1]) + P, Math.max(a.center[2], b.center[2]) + FOCUS_ABOVE];
    const target: [number, number, number] = [(a.center[0] + b.center[0]) / 2,
      (a.center[1] + b.center[1]) / 2, (a.center[2] + b.center[2]) / 2];
    const neighbours = [a.id, b.id].sort();
    return { kind: "corridor", id: focus, room: null, target, neighbours,
      ...boxes(box, null, neighbours), ...frame(box, target, Math.min(a.center[2], b.center[2])) };
  }
  const regions = focusRegions(sc, focus);
  if (regions.length) {
    let reg: Box6 | null = null;
    for (const r of regions) {
      const rb: Box6 = [r.center[0] - r.extent[0], r.center[1] - r.extent[1], r.center[2] - r.extent[2],
        r.center[0] + r.extent[0], r.center[1] + r.extent[1], r.center[2] + r.extent[2]];
      reg = reg ? union(reg, rb) : rb;
    }
    const r = reg!;
    const target: [number, number, number] = [(r[0] + r[3]) / 2, (r[1] + r[4]) / 2, r[5]];
    const room = roomAt(sc, target);
    const roomB = room ? roomBox(sc, room) : null;
    const h = FOCUS_POINT_HALF;
    const box = roomB ? union(roomB, r)
      : union(r, [target[0] - h, target[1] - h, r[2] - 20, target[0] + h, target[1] + h, r[5] + FOCUS_ABOVE]);
    const floor = room ? (sc.rooms ?? []).find((x) => x.id === room)!.center[2] : r[5];
    const neighbours = room ? roomNeighbours(sc, room) : [];
    return { kind: "region", id: focus, room, target, neighbours,
      ...boxes(box, room, neighbours),
      // Back far enough to take the whole pool in: past its own south end, then its span again.
      ...frame(box, target, Math.max(floor, r[5]),
        (r[4] - r[1]) / 2 + Math.max(100, Math.max(r[3] - r[0], r[4] - r[1]))) };
  }
  return null;
}

/** A mesh's material(s) as a list (three allows one or an array). */
function materialsOf(mesh: THREE.Mesh): THREE.Material[] {
  const m = mesh.material;
  if (!m) return [];
  return Array.isArray(m) ? m : [m];
}

/** Remove every child of `group`, disposing its geometries, materials and textures. */
function clearDisposed(group: THREE.Object3D): void {
  for (const child of [...group.children]) {
    group.remove(child);
    child.traverse((o) => {
      const mesh = o as THREE.Mesh;
      mesh.geometry?.dispose();
      for (const mat of materialsOf(mesh)) {
        for (const v of Object.values(mat)) {
          if (v instanceof THREE.Texture) v.dispose();
          // A frame-flip loop's frames (S-419, `applyFrameFlips`).
          else if (Array.isArray(v)) v.forEach((t) => { if (t instanceof THREE.Texture) t.dispose(); });
        }
        mat.dispose();
      }
    });
  }
}

// Ground blend (step 268, S-268-Req-1): a wilderness's ground fades from one texture
// to the next over one quad. The GLB carries a blend material's first texture as its
// base colour, its second as `extras.blend.texture` (a texture index) and the weight per
// vertex as the `_blend` attribute (exporters/gltf/preview.py BLEND_ATTRIBUTE: 1 shows the first, 0
// the second, as the client's MPLBlend shader reads the TER's second UV). The viewer
// mixes the two by it.

/** The weight attribute as three's GLTF loader names it (exporters/gltf/preview.py BLEND_ATTRIBUTE). */
export const BLEND_ATTRIBUTE = "_blend";

/** `map_fragment` for a blend: the two textures mixed by the vertex's weight. */
const BLEND_MAP_FRAGMENT = `#ifdef USE_MAP
  vec4 sampledDiffuseColor = mix( texture2D( blendMap, vMapUv ), texture2D( map, vMapUv ), vBlendWeight );
  diffuseColor *= sampledDiffuseColor;
#endif`;

/** A material that draws `material.map` where the weight is 1 and `second` where it is
 *  0, fading between (its mesh's geometry carries the weight as `blendWeight`). The
 *  texture rides on the material as `blendMap`, so disposing the zone disposes it. */
export function blendGroundMaterial(material: THREE.MeshStandardMaterial,
                                    second: THREE.Texture): void {
  (material as unknown as { blendMap: THREE.Texture }).blendMap = second;
  material.onBeforeCompile = (shader: { uniforms: Record<string, { value: unknown }>;
                                vertexShader: string; fragmentShader: string }) => {
    shader.uniforms.blendMap = { value: second };
    shader.vertexShader = shader.vertexShader
      .replace("#include <common>",
        "#include <common>\nattribute float blendWeight;\nvarying float vBlendWeight;")
      .replace("#include <begin_vertex>", "#include <begin_vertex>\n  vBlendWeight = blendWeight;");
    shader.fragmentShader = shader.fragmentShader
      .replace("#include <common>",
        "#include <common>\nuniform sampler2D blendMap;\nvarying float vBlendWeight;")
      .replace("#include <map_fragment>", BLEND_MAP_FRAGMENT);
  };
  material.customProgramCacheKey = () => "groundBlend";
  material.needsUpdate = true;
}

/** Every blend primitive of a loaded GLB `model` made to fade (`blendGroundMaterial`),
 *  its second texture from `textureAt` (the GLTF parser's texture by index). Returns how
 *  many meshes it changed; a mesh missing its weight or its second texture is left as
 *  loaded (its first texture only). */
export async function applyGroundBlend(model: THREE.Object3D,
                                       textureAt: (index: number) => Promise<THREE.Texture>,
                                       anisotropy = 1): Promise<number> {
  const meshes: THREE.Mesh[] = [];
  model.traverse((o: THREE.Object3D) => {
    const mesh = o as THREE.Mesh;
    if (mesh.isMesh && mesh.geometry.getAttribute(BLEND_ATTRIBUTE)) meshes.push(mesh);
  });
  let changed = 0;
  for (const mesh of meshes) {
    const mat = materialsOf(mesh)[0] as THREE.MeshStandardMaterial | undefined;
    const index = mat?.userData?.blend?.texture;
    if (!mat || !mat.map || typeof index !== "number") continue;
    const second = await textureAt(index);
    second.colorSpace = THREE.SRGBColorSpace;
    second.wrapS = mat.map.wrapS;
    second.wrapT = mat.map.wrapT;
    second.anisotropy = anisotropy;
    second.needsUpdate = true;
    mesh.geometry.setAttribute("blendWeight", mesh.geometry.getAttribute(BLEND_ATTRIBUTE));
    blendGroundMaterial(mat, second);
    changed += 1;
  }
  return changed;
}

/** A flame (S-509): a material whose `extras.adds` is true adds its light to what is behind
 *  it, as the client's AddAlpha shader does. It is drawn unlit, its colour times its alpha added
 *  to the picture, writing no depth and in no fog, after the water. The GLB's own material
 *  (blended and glowing) is what a viewer that reads no extras shows. Before `applyFrameFlips`,
 *  which flips this material's picture. Returns how many materials it changed. */
export function applyAddedLight(model: THREE.Object3D): number {
  const made = new Map<THREE.Material, THREE.MeshBasicMaterial>();
  model.traverse((o: THREE.Object3D) => {
    const mesh = o as THREE.Mesh;
    if (!mesh.isMesh) return;
    const old = materialsOf(mesh)[0] as THREE.MeshStandardMaterial | undefined;
    if (!old || !old.userData?.adds) return;
    let flame = made.get(old);
    if (!flame) {
      flame = new THREE.MeshBasicMaterial({
        name: old.name, map: old.map, side: old.side, transparent: true, depthWrite: false,
        blending: THREE.AdditiveBlending, fog: false,
      });
      flame.userData = old.userData;
      made.set(old, flame);
      old.dispose();
    }
    mesh.material = flame;
    mesh.renderOrder = 2;
  });
  return made.size;
}

/** Frame-flip liquids (S-419): a material whose `extras.frames` lists its loop (texture
 *  indices, the first its own map, and each frame's ms; exporters/gltf/preview.py `_loop`)
 *  shows each frame in turn, as stock EverQuest flips its lava. Each frame takes the
 *  first's wrapping and filtering; a glowing material's emissive map flips with it.
 *  Returns how many materials it animated. */
export async function applyFrameFlips(model: THREE.Object3D,
                                      textureAt: (index: number) => Promise<THREE.Texture>,
                                      anisotropy = 1): Promise<number> {
  const seen = new Set<THREE.Material>();
  let changed = 0;
  const meshes: THREE.Mesh[] = [];
  model.traverse((o: THREE.Object3D) => {
    const mesh = o as THREE.Mesh;
    if (mesh.isMesh) meshes.push(mesh);
  });
  for (const mesh of meshes) {
    const mat = materialsOf(mesh)[0] as THREE.MeshStandardMaterial | undefined;
    const loop = mat?.userData?.frames as { textures?: unknown; ms?: unknown } | undefined;
    if (!mat || !mat.map || !loop || !Array.isArray(loop.textures) || typeof loop.ms !== "number"
        || loop.textures.length < 2 || loop.ms <= 0) continue;
    if (!seen.has(mat)) {
      seen.add(mat);
      const first = mat.map;
      const glows = mat.emissiveMap === first;
      const frames: THREE.Texture[] = [first];
      for (const index of loop.textures.slice(1)) {
        const tex = await textureAt(index as number);
        tex.colorSpace = first.colorSpace;
        tex.wrapS = first.wrapS;
        tex.wrapT = first.wrapT;
        tex.magFilter = first.magFilter;
        tex.minFilter = first.minFilter;
        tex.anisotropy = anisotropy;
        tex.needsUpdate = true;
        frames.push(tex);
      }
      // The frames ride on the material, so disposing the zone disposes them.
      (mat as unknown as { frameMaps: THREE.Texture[] }).frameMaps = frames;
      const ms = loop.ms;
      const start = performance.now();
      mat.userData.frameAt = () => frames[Math.floor((performance.now() - start) / ms) % frames.length];
      mat.userData.frameGlows = glows;
      changed += 1;
    }
    mesh.onBeforeRender = () => {
      const tex = (mat.userData.frameAt as () => THREE.Texture)();
      if (mat.map !== tex) {
        mat.map = tex;
        if (mat.userData.frameGlows) mat.emissiveMap = tex;
      }
    };
  }
  return changed;
}

/** The GLB's meshes written without a material (the decor's, a Site's and the trees'
 *  vertex-coloured meshes, exporters/gltf/preview.py `_merged`) load with GLTFLoader's default,
 *  a full metal (metalness 1). A metal takes no diffuse light, the ambient's included, so
 *  every Prop read near black wherever the sun's highlight missed it (step 370: the user's
 *  348.2 spindle). Make each such material a dielectric, as the terrain's are
 *  (metallicFactor 0). `fromGlb` says whether a material is one of the GLB's own (the
 *  parser's associations). Returns how many materials it changed. */
export function dielectricDefaults(model: THREE.Object3D,
                                   fromGlb: (m: THREE.Material) => boolean): number {
  let changed = 0;
  model.traverse((o: THREE.Object3D) => {
    const mesh = o as THREE.Mesh;
    if (!mesh.isMesh) return;
    for (const mat of materialsOf(mesh)) {
      const std = mat as THREE.MeshStandardMaterial;
      if (!std.isMeshStandardMaterial || std.metalness === 0 || fromGlb(mat)) continue;
      std.metalness = 0;
      std.needsUpdate = true;
      changed += 1;
    }
  });
  return changed;
}

export class ZoneScene {
  readonly scene = new THREE.Scene();
  readonly camera: THREE.PerspectiveCamera;
  readonly renderer: THREE.WebGLRenderer;

  private zoneGroup = new THREE.Group();
  private lightGroup = new THREE.Group();
  private regionGroup = new THREE.Group();
  private gateGroup = new THREE.Group();
  private labelGroup = new THREE.Group();
  // The lava pools' warm point lights (lavaPoolLights); always on, not a marker.
  private lavaLightGroup = new THREE.Group();
  // The zone's own lights nearest the camera (nearestZoneLights): a fixed pool, refilled
  // as the camera moves; always on, not a marker.
  private zoneLightGroup = new THREE.Group();
  private zoneLightPool: THREE.PointLight[] = [];
  private zoneLights: ZoneLight[] = [];
  private zoneLightEye: THREE.Vector3 | null = null;   // where the pool was last filled
  private ambient = new THREE.AmbientLight(0x4a5566, SKY_OUTDOOR[0]);
  private sun = new THREE.DirectionalLight(0xfff0e0, SKY_OUTDOOR[1]);
  private fill = new THREE.DirectionalLight(0x8090b0, SKY_OUTDOOR[2]);
  // The rooms an accepted edit touched (highlightRooms), while their flash lasts.
  private highlightGroup = new THREE.Group();
  // The flash on screen: when it started (null until its first frame draws, so a page busy
  // opening the version doesn't eat it), and each material with its full opacity.
  private flash: { start: number | null; mats: [THREE.Material, number][] } | null = null;
  // The last edit's touched rooms and corridors, so a name in its notes can flash one again.
  private edited: { rooms: string[]; corridors: string[]; sidecar: ZoneSidecar } | null = null;
  private wireframe: THREE.LineSegments | null = null;
  // The GLB's `vegetation` node (wilderness trees), or null when it has none.
  private vegetation: THREE.Object3D | null = null;
  private loader = new GLTFLoader();
  // The look focus (setFocus), kept across a rebuild's overlays.
  private focus: { view: FocusView; neighbours: boolean } | null = null;

  constructor(canvas: HTMLCanvasElement) {
    // A stencil buffer: the edit flash tints each pixel once where its floors overlap.
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, stencil: true });
    this.renderer.setPixelRatio(window.devicePixelRatio);

    this.scene.background = new THREE.Color(0x0a0a12);
    this.scene.fog = new THREE.Fog(0x0a0a12, 400, 4000);

    this.camera = new THREE.PerspectiveCamera(BASE_FOV, 1, 0.5, 20000);

    // Lighting so geometry reads well: the sky (dimmed indoors, applyOverlays) and the
    // zone's own lights nearest the camera (updateZoneLights).
    this.scene.add(this.ambient);
    this.sun.position.set(300, 500, 400);
    this.scene.add(this.sun);
    this.fill.position.set(-300, -200, 200);
    this.scene.add(this.fill);
    for (let i = 0; i < ZONE_LIGHTS_MAX; i++) {
      const light = new THREE.PointLight(0xffffff, 0, 1, 0);
      light.name = `zone_light_${i}`;
      this.zoneLightPool.push(light);
      this.zoneLightGroup.add(light);
    }
    this.scene.add(this.zoneLightGroup);

    this.scene.add(this.zoneGroup);
    this.scene.add(this.lightGroup);
    this.scene.add(this.regionGroup);
    this.scene.add(this.gateGroup);
    this.scene.add(this.labelGroup);
    this.scene.add(this.highlightGroup);
    this.scene.add(this.lavaLightGroup);

    this.resize();
    window.addEventListener("resize", () => this.resize());
  }

  resize(): void {
    // The canvas's laid-out size: the bar above it can wrap to more than one
    // row on a narrow window (main.ts keeps --header-h), so 52 is only a
    // fallback.
    const canvas = this.renderer.domElement;
    // A hidden window lays out at 0 x 0, where the fallbacks go negative (glViewport
    // rejects that); 1 x 1 until a resize brings a real size.
    const w = Math.max(1, canvas.clientWidth || window.innerWidth);
    const h = Math.max(1, canvas.clientHeight || window.innerHeight - 52);
    this.camera.aspect = w / h;
    // A tall view (a phone held upright) keeps the side-to-side field of a
    // landscape one, so a room isn't seen through a slot: the vertical field
    // widens to match, up to 105 degrees.
    const halfH = Math.tan(THREE.MathUtils.degToRad(BASE_FOV / 2));
    this.camera.fov = w >= h ? BASE_FOV
      : Math.min(105, THREE.MathUtils.radToDeg(2 * Math.atan(halfH / (w / h))));
    this.camera.updateProjectionMatrix();
    this.renderer.setSize(w, h, false);
  }

  /** Load a GLB zone. Returns the bounding box for camera placement. The
   *  zone on screen stays until the new one has loaded (a rebuild or another
   *  version), then is disposed. `isCurrent`, asked once the GLB is in: false
   *  drops it (a later load overtook this one) and answers null. */
  async loadZone(glbUrl: string, isCurrent: () => boolean = () => true): Promise<THREE.Box3 | null> {
    const gltf = await this.loader.loadAsync(glbUrl);
    const model = gltf.scene;
    if (!isCurrent()) {
      const holder = new THREE.Group();
      holder.add(model);
      clearDisposed(holder);
      return null;
    }

    // Drop the previous zone only now, so a failed or slow load leaves it up.
    clearDisposed(this.zoneGroup);
    if (this.wireframe) { this.wireframe = null; }
    this.vegetation = model.getObjectByName("vegetation") ?? null;

    // Textured terrain (one primitive per material, embedded diffuse): the
    // loader already applies each texture with repeat wrapping. Sharpen it at
    // grazing angles so a wall's placeholder label stays readable along a
    // corridor. Untextured (base-colour) meshes are left as they load.
    // Filtering comes from the GLB's samplers and is not overridden here: a
    // `library` texture carries nearest magnification (pixel art stays crisp
    // up close) with mipmapped minification (far ground doesn't shimmer);
    // every other texture keeps the glTF default (linear) (step 224).
    const anisotropy = this.renderer.capabilities.getMaxAnisotropy();
    model.traverse((o: THREE.Object3D) => {
      const mesh = o as THREE.Mesh;
      if (!mesh.isMesh) return;
      for (const mat of materialsOf(mesh)) {
        const map = (mat as THREE.MeshStandardMaterial).map;
        if (map) {
          map.anisotropy = anisotropy;
          map.needsUpdate = true;
        }
      }
    });
    // The materialless meshes (decor, Sites, trees) take light as the terrain does.
    dielectricDefaults(model, (m) => gltf.parser.associations.get(m)?.materials !== undefined);
    // Ground blend (step 268): each blend primitive fades between its two textures.
    await applyGroundBlend(model, (i) => gltf.parser.getDependency("texture", i), anisotropy);
    // Flames (S-509): their light added to what is behind them.
    applyAddedLight(model);
    // Frame-flip lava (S-419): each loop shows its frames in turn.
    await applyFrameFlips(model, (i) => gltf.parser.getDependency("texture", i), anisotropy);
    // Water surfaces: see-through, rippled and moving (step 51).
    applyPreviewWater(model);

    // Frame on the terrain node when the GLB has one, so trees never shift the
    // centring or the camera start; a single-mesh GLB frames on the whole model.
    const box = new THREE.Box3().setFromObject(model.getObjectByName("terrain") ?? model);
    const center = box.getCenter(new THREE.Vector3());
    // Centre the zone on the origin so overlays line up
    model.position.sub(center);
    this.zoneGroup.add(model);

    // Store the centering offset so overlays can match
    this.zoneGroup.userData.offset = center.clone().negate();

    return box;
  }

  /** Render light + region overlays from the sidecar, applying the centering offset. */
  applyOverlays(sidecar: ZoneSidecar): void {
    for (const g of [this.lightGroup, this.regionGroup, this.gateGroup, this.labelGroup,
      this.lavaLightGroup]) {
      clearDisposed(g);
    }

    const offset: THREE.Vector3 =
      this.zoneGroup.userData.offset ?? new THREE.Vector3();

    // Lava pools — a warm point light over each (a few at most), no shadows.
    for (const l of lavaPoolLights(sidecar.regions ?? [])) {
      const light = new THREE.PointLight(LAVA_LIGHT_COLOR, l.intensity, l.distance, 2);
      light.name = `lava_light_${l.pool}`;
      light.position.set(l.pos[0] + offset.x, l.pos[1] + offset.y, l.pos[2] + offset.z);
      this.lavaLightGroup.add(light);
    }

    // The zone's own lights light the view from the next frame (updateZoneLights); the sky
    // dims under a roof so they carry the room.
    this.zoneLights = sidecar.lights ?? [];
    this.zoneLightEye = null;
    const [ambient, sun, fill] = skyLevels(sidecar.zone_type);
    this.ambient.intensity = ambient;
    this.sun.intensity = sun;
    this.fill.intensity = fill;

    // Lights — glowing spheres at each light position
    for (const lt of sidecar.lights) {
      const color = new THREE.Color(lt.color[0], lt.color[1], lt.color[2]);
      const sphere = new THREE.Mesh(
        new THREE.SphereGeometry(8, 12, 12),
        new THREE.MeshBasicMaterial({ color })
      );
      sphere.position.set(
        lt.pos[0] + offset.x,
        lt.pos[1] + offset.y,
        lt.pos[2] + offset.z
      );
      this.lightGroup.add(sphere);

      // Faint radius wire sphere
      const radius = new THREE.Mesh(
        new THREE.SphereGeometry(lt.radius, 10, 10),
        new THREE.MeshBasicMaterial({ color, wireframe: true, transparent: true, opacity: 0.08 })
      );
      radius.position.copy(sphere.position);
      this.lightGroup.add(radius);
    }

    // Regions — translucent coloured boxes (never water's: overlayRegions)
    for (const reg of overlayRegions(sidecar.regions)) {
      const color = REGION_COLORS[reg.kind] ?? REGION_COLORS.generic;
      const box = new THREE.Mesh(
        new THREE.BoxGeometry(reg.extent[0] * 2, reg.extent[1] * 2, reg.extent[2] * 2),
        new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0.25 })
      );
      box.position.set(
        reg.center[0] + offset.x,
        reg.center[1] + offset.y,
        reg.center[2] + offset.z
      );
      this.regionGroup.add(box);
    }

    // Gates — a red locked-door marker on the corridor, a gold key marker in
    // its room, and a dashed line connecting them.
    for (const g of sidecar.gates ?? []) {
      const lockPos = new THREE.Vector3(
        g.lock[0] + offset.x, g.lock[1] + offset.y, g.lock[2] + offset.z + 15);
      const keyPos = new THREE.Vector3(
        g.key[0] + offset.x, g.key[1] + offset.y, g.key[2] + offset.z + 15);

      const lock = new THREE.Mesh(
        new THREE.BoxGeometry(16, 16, 24),
        new THREE.MeshBasicMaterial({ color: 0xe53935 })
      );
      lock.position.copy(lockPos);
      this.gateGroup.add(lock);

      const key = new THREE.Mesh(
        new THREE.OctahedronGeometry(12),
        new THREE.MeshBasicMaterial({ color: 0xffd24a })
      );
      key.position.copy(keyPos);
      this.gateGroup.add(key);

      const line = new THREE.Line(
        new THREE.BufferGeometry().setFromPoints([keyPos, lockPos]),
        new THREE.LineDashedMaterial({ color: 0xffd24a, dashSize: 20, gapSize: 12,
          transparent: true, opacity: 0.6 })
      );
      line.computeLineDistances();
      this.gateGroup.add(line);
    }

    // Room id labels — a camera-facing sprite floating above each room centre,
    // showing the room's id (e.g. "room_7") so a human can cross-reference the
    // 3D view with the top-down map and the spec. Driven entirely from the
    // sidecar's rooms[]; no geometry or backend data is touched.
    for (const r of sidecar.rooms ?? []) {
      const sprite = this.makeLabelSprite(r.id);
      sprite.name = r.id;   // a focus shows only its own rooms' labels
      // Over the floor (Z is up); under a focus, near the ceiling (applyFocus).
      const lift = nameLifts(r.center, sidecar.lights);
      sprite.userData = { z: r.center[2] + offset.z + lift.far,
        nearZ: r.center[2] + offset.z + lift.near };
      sprite.position.set(r.center[0] + offset.x, r.center[1] + offset.y, sprite.userData.z);
      this.labelGroup.add(sprite);
    }
    // A focus outlives a rebuild: the new overlays take its clip and hide as well.
    this.applyFocus();
  }

  /** Frame one thing (focusView) and hide the rest: every drawn material is clipped to
   *  the view's clip (`wideClip` with `neighbours`), only its rooms' labels show and the
   *  light and region markers (the wireframe domes among them) hide. Null clears it. Returns the camera's start in the
   *  centred frame, or null. */
  setFocus(view: FocusView | null, neighbours = false):
    { pos: THREE.Vector3; yaw: number; pitch: number } | null {
    this.focus = view ? { view, neighbours } : null;
    this.applyFocus();
    if (!view) return null;
    const o: THREE.Vector3 = this.zoneGroup.userData.offset ?? new THREE.Vector3();
    return { pos: new THREE.Vector3(view.eye[0] + o.x, view.eye[1] + o.y, view.eye[2] + o.z),
      yaw: view.yaw, pitch: view.pitch };
  }

  private applyFocus(): void {
    const f = this.focus;
    const o: THREE.Vector3 = this.zoneGroup.userData.offset ?? new THREE.Vector3();
    let planes: THREE.Plane[] = [];
    if (f) {
      const b = f.neighbours ? f.view.wideClip : f.view.clip;
      // A plane keeps the side its normal faces: x >= x0, x <= x1, and so on.
      planes = [
        new THREE.Plane(new THREE.Vector3(1, 0, 0), -(b[0] + o.x)),
        new THREE.Plane(new THREE.Vector3(-1, 0, 0), b[3] + o.x),
        new THREE.Plane(new THREE.Vector3(0, 1, 0), -(b[1] + o.y)),
        new THREE.Plane(new THREE.Vector3(0, -1, 0), b[4] + o.y),
        new THREE.Plane(new THREE.Vector3(0, 0, 1), -(b[2] + o.z)),
        new THREE.Plane(new THREE.Vector3(0, 0, -1), b[5] + o.z),
      ];
    }
    this.renderer.localClippingEnabled = planes.length > 0;
    for (const g of [this.zoneGroup, this.lightGroup, this.regionGroup, this.gateGroup,
      this.highlightGroup]) {
      g.traverse((obj) => {
        for (const mat of materialsOf(obj as THREE.Mesh)) {
          if ((mat.clippingPlanes?.length ?? 0) === planes.length && !planes.length) continue;
          mat.clippingPlanes = planes.length ? planes : null;
          mat.needsUpdate = true;
        }
      });
    }
    // The markers stand in the way of the look: the lights' spheres and wireframe domes and
    // the regions' boxes hide while a focus is on (the Lights and Regions toggles still rule
    // without one); the lock and key markers stay, clipped like the rest.
    for (const g of [this.lightGroup, this.regionGroup]) {
      for (const obj of g.children) obj.visible = !f;
    }
    // Labels: the focused room's own (a region or a point has none of its own), and the
    // neighbours' when they show.
    const shown = f ? new Set([f.view.kind === "room" ? f.view.id : "",
      ...(f.neighbours ? f.view.neighbours : [])]) : null;
    for (const s of this.labelGroup.children) {
      s.visible = !shown || shown.has(s.name);
      // Small and out of the way under a focus, their full size and place without one.
      const width = f ? NAME_NEAR_WIDTH : NAME_WIDTH;
      s.scale.set(width, width * (s.scale.y / s.scale.x), 1);
      s.position.z = f ? s.userData.nearZ : s.userData.z;
    }
  }

  /**
   * Build a camera-facing text sprite for a room id. The text is rendered to a
   * small canvas (white glyphs with a dark outline + translucent backing so
   * it's legible against any floor colour) and used as a CanvasTexture on a
   * THREE.Sprite. Dependency-free — no extra npm packages.
   */
  private makeLabelSprite(text: string): THREE.Sprite {
    const pad = 12;
    const fontSize = 48;
    const canvas = document.createElement("canvas");
    const ctx = canvas.getContext("2d")!;
    const font = `bold ${fontSize}px monospace`;

    // Measure first, then size the canvas to fit.
    ctx.font = font;
    const textW = Math.ceil(ctx.measureText(text).width);
    canvas.width = textW + pad * 2;
    canvas.height = fontSize + pad * 2;

    // Re-apply after resizing the canvas (resize resets the 2D context state).
    ctx.font = font;
    ctx.textBaseline = "middle";
    ctx.textAlign = "center";

    // Translucent dark backing for contrast.
    ctx.fillStyle = "rgba(10, 10, 18, 0.6)";
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    const cx = canvas.width / 2;
    const cy = canvas.height / 2;
    // Dark outline + white fill so the id reads over any floor colour.
    ctx.lineWidth = 6;
    ctx.strokeStyle = "rgba(0, 0, 0, 0.9)";
    ctx.strokeText(text, cx, cy);
    ctx.fillStyle = "#ffffff";
    ctx.fillText(text, cx, cy);

    const texture = new THREE.CanvasTexture(canvas);
    texture.minFilter = THREE.LinearFilter;
    texture.needsUpdate = true;

    const material = new THREE.SpriteMaterial({ map: texture, transparent: true });
    const sprite = new THREE.Sprite(material);

    // Scale to a sensible world size, height kept to the canvas aspect so the
    // text isn't stretched.
    const worldW = NAME_WIDTH;
    const worldH = worldW * (canvas.height / canvas.width);
    sprite.scale.set(worldW, worldH, 1);
    return sprite;
  }

  /**
   * Flash the rooms and corridors of the loaded zone an accepted edit touched (its
   * Affected_Set, zone-generator-edits Req 4.4, S-50-Req-2), then fade the tint out
   * (`flashLevel`, S-373-Req-1): the tint is not left on. The GLB is one terrain mesh with no
   * per-room nodes, so the tint is an overlay drawn from the sidecar: an edit's `edit.tint`,
   * each one's own floor (`drawTint`). A sidecar written before step 50 has none: there a room
   * with an outline (a graph layout's wall rings) gets its floor filled, one without (a
   * classic layout or a city, whose sidecar keeps only the centre) a disc about its centre,
   * sized to half the way to the nearest other room, and no corridor is drawn. Every part is
   * depth-tested, so nothing shows through a wall (S-373-Req-2). The ids are kept, so
   * `flashEdited` can flash one again. Returns the ids drawn; one the sidecar doesn't know is
   * skipped.
   */
  highlightRooms(ids: string[], sidecar: ZoneSidecar, corridors: string[] = []): string[] {
    this.clearHighlight();
    this.edited = { rooms: [...ids], corridors: [...corridors], sidecar };
    return this.drawHighlight(ids, corridors, sidecar);
  }

  /** Flash one room or corridor of the last edit again (a name in its notes, S-373-Req-2).
   *  False when no edit is on screen or the id isn't one it touched. */
  flashEdited(id: string): boolean {
    const e = this.edited;
    if (!e) return false;
    const room = e.rooms.includes(id), corridor = e.corridors.includes(id);
    if (!room && !corridor) return false;
    clearDisposed(this.highlightGroup);
    this.flash = null;
    return this.drawHighlight(room ? [id] : [], corridor ? [id] : [], e.sidecar).length > 0;
  }

  private drawHighlight(ids: string[], corridors: string[], sidecar: ZoneSidecar): string[] {
    const offset: THREE.Vector3 =
      this.zoneGroup.userData.offset ?? new THREE.Vector3();
    // Each pixel is tinted once (the stencil), so where a hall's strips overlap each other or
    // a room's floor no darker patch shows; a small lift and offset keep it over the floor.
    const fill = new THREE.MeshBasicMaterial({
      color: HIGHLIGHT, transparent: true, opacity: 0.5, depthWrite: false,
      side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -4,
      stencilWrite: true, stencilRef: 1, stencilFunc: THREE.NotEqualStencilFunc,
      stencilZPass: THREE.ReplaceStencilOp,
    });
    const line = new THREE.LineBasicMaterial({ color: HIGHLIGHT, transparent: true, opacity: 0.9 });
    // An edit's sidecar since step 50 carries each touched room's and corridor's own floor
    // (`edit.tint`, generators/edit_tint.py): draw that. Older ones fall back to below.
    const tint = sidecar.edit?.tint;
    const drawn = tint ? this.drawTint(tint, ids, corridors, offset, fill)
      : this.drawOldTint(ids, sidecar, offset, fill, line);
    if (tint) line.dispose();      // only an old sidecar's discs trace a rim
    this.flash = { start: null, mats: [[fill, fill.opacity], [line, line.opacity]] };
    for (const obj of this.highlightGroup.children) obj.renderOrder = 10;
    return drawn;
  }

  /** The tint of a sidecar written before step 50 (no `edit.tint`): see highlightRooms. */
  private drawOldTint(ids: string[], sidecar: ZoneSidecar, offset: THREE.Vector3,
    fill: THREE.Material, line: THREE.LineBasicMaterial): string[] {
    const rooms = sidecar.rooms ?? [];
    const outlines = sidecar.layout?.rooms ?? {};
    const drawn: string[] = [];
    for (const id of ids) {
      const room = rooms.find((r) => r.id === id);
      if (!room) continue;
      const z = room.center[2] + offset.z;
      const rings = (outlines[id]?.outline ?? []).filter((ring) => ring.length >= 3)
        .map((ring) => ring.map(([x, y]) => new THREE.Vector2(x + offset.x, y + offset.y)));
      if (rings.length) {
        // The largest ring is the room's edge; the rest (pillars) are holes in its floor.
        const area = (r: THREE.Vector2[]) => Math.abs(THREE.ShapeUtils.area(r));
        const outer = rings.reduce((a, b) => (area(b) > area(a) ? b : a));
        const shape = new THREE.Shape(outer);
        for (const ring of rings) if (ring !== outer) shape.holes.push(new THREE.Path(ring));
        const mesh = new THREE.Mesh(new THREE.ShapeGeometry(shape), fill);
        mesh.position.z = z + 0.5;
        this.highlightGroup.add(mesh);
      } else {
        let nearest = Infinity;
        for (const r of rooms) {
          if (r.id === id) continue;
          nearest = Math.min(nearest, Math.hypot(r.center[0] - room.center[0], r.center[1] - room.center[1]));
        }
        const radius = Math.max(30, Math.min(120, Number.isFinite(nearest) ? nearest * 0.45 : 80));
        const disc = new THREE.Mesh(new THREE.CircleGeometry(radius, 48), fill);
        disc.position.set(room.center[0] + offset.x, room.center[1] + offset.y, z + 0.5);
        this.highlightGroup.add(disc);
        // A disc's edge isn't a wall: its rim is traced, so the spot reads as a marker.
        const pts = Array.from({ length: 48 }, (_, i) => {
          const a = (i / 48) * Math.PI * 2;
          return new THREE.Vector3(disc.position.x + Math.cos(a) * radius,
            disc.position.y + Math.sin(a) * radius, z + 2);
        });
        this.highlightGroup.add(new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints(pts), line));
      }
      drawn.push(id);
    }
    return drawn;
  }

  /**
   * The tint from an edit's `edit.tint`: each room's rings filled at its floor (the largest
   * its edge, the rest holes); each corridor's strips (sections of the floor's left and right
   * edge, with heights) filled as a ribbon that follows a ramp. Floors only: no trace, no
   * slab standing in a doorway (S-373-Req-2). Returns the ids drawn, rooms then corridors.
   */
  private drawTint(tint: EditTint, ids: string[], corridors: string[], offset: THREE.Vector3,
    fill: THREE.Material): string[] {
    const drawn: string[] = [];
    for (const id of ids) {
      const room = tint.rooms?.[id];
      const rings = (room?.rings ?? []).filter((ring) => ring.length >= 3)
        .map((ring) => ring.map(([x, y]) => new THREE.Vector2(x + offset.x, y + offset.y)));
      if (!room || !rings.length) continue;
      const z = room.z + offset.z;
      const area = (r: THREE.Vector2[]) => Math.abs(THREE.ShapeUtils.area(r));
      const outer = rings.reduce((a, b) => (area(b) > area(a) ? b : a));
      const shape = new THREE.Shape(outer);
      for (const ring of rings) if (ring !== outer) shape.holes.push(new THREE.Path(ring));
      const mesh = new THREE.Mesh(new THREE.ShapeGeometry(shape), fill);
      mesh.position.z = z + 0.5;
      this.highlightGroup.add(mesh);
      drawn.push(id);
    }
    for (const id of corridors) {
      const strips = (tint.corridors?.[id]?.strips ?? []).filter((s) => s.length >= 2);
      if (!strips.length) continue;
      const pos: number[] = [];
      const at = (p: number[]) =>
        new THREE.Vector3(p[0] + offset.x, p[1] + offset.y, p[2] + offset.z + 0.5);
      for (const strip of strips) {
        for (let i = 0; i + 1 < strip.length; i++) {
          const [l0, r0] = strip[i].map(at);
          const [l1, r1] = strip[i + 1].map(at);
          for (const v of [l0, r0, r1, l0, r1, l1]) pos.push(v.x, v.y, v.z);
        }
      }
      const geo = new THREE.BufferGeometry();
      geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
      this.highlightGroup.add(new THREE.Mesh(geo, fill));
      drawn.push(id);
    }
    return drawn;
  }

  /** Fade the flash (render): its materials' opacity down with `flashLevel`, then drop it. */
  private updateFlash(): void {
    const f = this.flash;
    if (!f) return;
    const now = performance.now();
    f.start ??= now;
    const k = flashLevel((now - f.start) / 1000);
    if (k <= 0) {
      clearDisposed(this.highlightGroup);
      this.flash = null;
      return;
    }
    for (const [mat, full] of f.mats) mat.opacity = full * k;
  }

  /** Drop the room tint and the last edit's ids (the next edit, undo, redo or any other
   *  version). */
  clearHighlight(): void {
    clearDisposed(this.highlightGroup);
    this.flash = null;
    this.edited = null;
  }

  /** Whether the loaded zone has a `vegetation` node to toggle. */
  hasVegetation(): boolean {
    return this.vegetation !== null;
  }

  /** Whether the last applyOverlays drew any light, region or gate marker. */
  hasLights(): boolean { return this.lightGroup.children.length > 0; }
  hasRegions(): boolean { return this.regionGroup.children.length > 0; }
  hasGates(): boolean { return this.gateGroup.children.length > 0; }

  setVegetationVisible(on: boolean): void {
    if (this.vegetation) this.vegetation.visible = on;
  }

  setWireframe(on: boolean): void {
    this.zoneGroup.traverse((o) => {
      const mesh = o as THREE.Mesh;
      if (mesh.isMesh) {
        for (const mat of materialsOf(mesh)) {
          (mat as THREE.MeshStandardMaterial).wireframe = on;
        }
      }
    });
  }

  setLightsVisible(on: boolean): void { this.lightGroup.visible = on; }
  setRegionsVisible(on: boolean): void { this.regionGroup.visible = on; }
  setGatesVisible(on: boolean): void { this.gateGroup.visible = on; }
  setLabelsVisible(on: boolean): void { this.labelGroup.visible = on; }

  /** Fill the point-light pool with the ZON lights nearest the camera, once it has moved
   *  ZONE_LIGHT_REPICK since the last fill (or the overlays changed). */
  private updateZoneLights(): void {
    const eye = this.camera.position;
    if (this.zoneLightEye && this.zoneLightEye.distanceTo(eye) < ZONE_LIGHT_REPICK) return;
    this.zoneLightEye = eye.clone();
    const o: THREE.Vector3 = this.zoneGroup.userData.offset ?? new THREE.Vector3();
    const near = nearestZoneLights(this.zoneLights, [eye.x - o.x, eye.y - o.y, eye.z - o.z]);
    this.zoneLightPool.forEach((light, i) => {
      const lt = near[i];
      if (!lt) { light.intensity = 0; return; }
      light.color.setRGB(lt.color[0], lt.color[1], lt.color[2]);
      light.intensity = ZONE_LIGHT_INTENSITY;
      light.distance = Math.max(1, lt.radius);
      light.position.set(lt.pos[0] + o.x, lt.pos[1] + o.y, lt.pos[2] + o.z);
    });
  }

  render(): void {
    this.updateZoneLights();
    this.updateFlash();
    this.renderer.render(this.scene, this.camera);
  }
}
