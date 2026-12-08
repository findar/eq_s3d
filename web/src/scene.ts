// scene.ts — Three.js scene, GLB loading, and overlay rendering

import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import type { EditTint, ZoneSidecar } from "./api";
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
        }
        mat.dispose();
      }
    });
  }
}

// Ground blend (step 268, S-268-Req-1): a wilderness's ground fades from one texture
// to the next over one quad. The GLB carries a blend material's first texture as its
// base colour, its second as `extras.blend.texture` (a texture index) and the weight per
// vertex as the `_blend` attribute (core/eqg.py BLEND_ATTRIBUTE: 1 shows the first, 0
// the second, as the client's MPLBlend shader reads the TER's second UV). The viewer
// mixes the two by it.

/** The weight attribute as three's GLTF loader names it (core/eqg.py BLEND_ATTRIBUTE). */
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
  // The rooms an accepted edit touched (highlightRooms).
  private highlightGroup = new THREE.Group();
  private wireframe: THREE.LineSegments | null = null;
  // The GLB's `vegetation` node (wilderness trees), or null when it has none.
  private vegetation: THREE.Object3D | null = null;
  private loader = new GLTFLoader();

  constructor(canvas: HTMLCanvasElement) {
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
    this.renderer.setPixelRatio(window.devicePixelRatio);

    this.scene.background = new THREE.Color(0x0a0a12);
    this.scene.fog = new THREE.Fog(0x0a0a12, 400, 4000);

    this.camera = new THREE.PerspectiveCamera(75, 1, 0.5, 20000);

    // Lighting so geometry reads well
    this.scene.add(new THREE.AmbientLight(0x4a5566, 1.4));
    const sun = new THREE.DirectionalLight(0xfff0e0, 1.6);
    sun.position.set(300, 500, 400);
    this.scene.add(sun);
    const fill = new THREE.DirectionalLight(0x8090b0, 0.6);
    fill.position.set(-300, -200, 200);
    this.scene.add(fill);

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
    const w = Math.max(1, canvas.clientWidth || window.innerWidth - 240);
    const h = Math.max(1, canvas.clientHeight || window.innerHeight - 52);
    this.camera.aspect = w / h;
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
    // Ground blend (step 268): each blend primitive fades between its two textures.
    await applyGroundBlend(model, (i) => gltf.parser.getDependency("texture", i), anisotropy);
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
      sprite.position.set(
        r.center[0] + offset.x,
        r.center[1] + offset.y,
        r.center[2] + offset.z + 30   // float above the floor (Z is up)
      );
      this.labelGroup.add(sprite);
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

    // Scale to a sensible world size: ~90u wide, height kept to the canvas
    // aspect so the text isn't stretched.
    const worldW = 90;
    const worldH = worldW * (canvas.height / canvas.width);
    sprite.scale.set(worldW, worldH, 1);
    return sprite;
  }

  /**
   * Tint rooms and corridors of the loaded zone (an edit's Affected_Set,
   * zone-generator-edits Req 4.4, S-50-Req-2). The GLB is one terrain mesh with no
   * per-room nodes, so the tint is an overlay drawn from the sidecar: an edit's
   * `edit.tint`, each one's own floor (`drawTint`). A sidecar written before
   * step 50 has none: there a room with an outline (a graph layout's wall rings)
   * gets its floor filled and its rings traced, one without (a classic layout or
   * a city, whose sidecar keeps only the centre) a disc about its centre, sized to
   * half the way to the nearest other room, and no corridor is drawn. The traces
   * draw through walls so a tinted room can be found from anywhere. Returns the
   * ids drawn; an id the sidecar doesn't know is skipped.
   */
  highlightRooms(ids: string[], sidecar: ZoneSidecar, corridors: string[] = []): string[] {
    this.clearHighlight();
    const offset: THREE.Vector3 =
      this.zoneGroup.userData.offset ?? new THREE.Vector3();
    const fill = new THREE.MeshBasicMaterial({
      color: HIGHLIGHT, transparent: true, opacity: 0.38, depthWrite: false,
      side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4,
    });
    const line = new THREE.LineBasicMaterial({
      color: HIGHLIGHT, transparent: true, opacity: 0.9, depthTest: false,
    });
    // An edit's sidecar since step 50 carries each touched room's and corridor's own floor
    // (`edit.tint`, generators/edit_tint.py): draw that. Older ones fall back to below.
    const tint = sidecar.edit?.tint;
    if (tint) return this.drawTint(tint, ids, corridors, offset, fill, line);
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
        for (const ring of rings) {
          const pts = ring.map((p) => new THREE.Vector3(p.x, p.y, z + 2));
          const loop = new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints(pts), line);
          loop.renderOrder = 10;
          this.highlightGroup.add(loop);
        }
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
        const pts = Array.from({ length: 48 }, (_, i) => {
          const a = (i / 48) * Math.PI * 2;
          return new THREE.Vector3(disc.position.x + Math.cos(a) * radius,
            disc.position.y + Math.sin(a) * radius, z + 2);
        });
        const loop = new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints(pts), line);
        loop.renderOrder = 10;
        this.highlightGroup.add(loop);
      }
      drawn.push(id);
    }
    return drawn;
  }

  /**
   * The tint from an edit's `edit.tint`: each room's rings filled at its floor (the largest
   * its edge, the rest holes) and traced; each corridor's strips (sections of the floor's
   * left and right edge, with heights) filled as a ribbon that follows a ramp, and its edge
   * traced. Returns the ids drawn, rooms then corridors.
   */
  private drawTint(tint: EditTint, ids: string[], corridors: string[], offset: THREE.Vector3,
    fill: THREE.Material, line: THREE.LineBasicMaterial): string[] {
    const drawn: string[] = [];
    const trace = (pts: THREE.Vector3[]) => {
      const loop = new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints(pts), line);
      loop.renderOrder = 10;
      this.highlightGroup.add(loop);
    };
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
      for (const ring of rings) trace(ring.map((p) => new THREE.Vector3(p.x, p.y, z + 2)));
      drawn.push(id);
    }
    for (const id of corridors) {
      const strips = (tint.corridors?.[id]?.strips ?? []).filter((s) => s.length >= 2);
      if (!strips.length) continue;
      for (const strip of strips) {
        const at = (p: number[], lift: number) =>
          new THREE.Vector3(p[0] + offset.x, p[1] + offset.y, p[2] + offset.z + lift);
        const pos: number[] = [];
        for (let i = 0; i + 1 < strip.length; i++) {
          const [l0, r0] = strip[i].map((p) => at(p, 0.5));
          const [l1, r1] = strip[i + 1].map((p) => at(p, 0.5));
          for (const v of [l0, r0, r1, l0, r1, l1]) pos.push(v.x, v.y, v.z);
        }
        const geo = new THREE.BufferGeometry();
        geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
        this.highlightGroup.add(new THREE.Mesh(geo, fill));
        trace([...strip.map(([l]) => at(l, 2)), ...strip.map(([, r]) => at(r, 2)).reverse()]);
      }
      drawn.push(id);
    }
    return drawn;
  }

  /** Drop the room tint (the next edit, undo, redo or any other version). */
  clearHighlight(): void {
    clearDisposed(this.highlightGroup);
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

  render(): void {
    this.renderer.render(this.scene, this.camera);
  }
}
