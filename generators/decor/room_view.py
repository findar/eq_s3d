r"""The room view (decor-rules Req 4, design "The room view"): one room of a build re-decorated
on its own and drawn alone.

``decorate_room`` takes a build's saved RoomContexts (``<name>.rooms.json``,
``room_context.load``) and decorates one exactly as the build does (Req 4.2): the same
placement entry (``placement.place`` on the room's own stream, salted by the decor seed), the
zone's cap on bare rooms (``builder.BareCap``, replayed over the rooms before it when the room
draws bare) and the same import, check and settling (``builder.settle_room``, onto the built
wall mesh when one is given). With the build's seed, Decor level and layers it gives the
build's Props, as the sidecar's ``rooms[].props`` holds them.

It answers a GLB of the room alone (its floor, the Spine and the doors' Throats tinted, its wall
faces as they were sampled, its Features, a marker on each POI, and each Prop as its own node
``prop_<n>``, ``n`` its index in the report) and a report (``props``, ``pois``, ``drops``,
``seed``, ``control``, ``layers``, ``took_ms``, ...).

Props are the client's own models read from the install, each coloured by its textures' mean
colour. Without the install each Prop is a box of the catalogue's measured size, coloured by
its Category, placed as placement put it (nothing to settle it with), and the report says so.

``load_build`` reads a build folder once (its RoomContexts, its sidecar's decor block and the
built TER's wall mesh, from the ``.eqg``); the Server keeps it per build so a reroll is quick.
The rule files are never cached here: ``decorate_room`` reads them on every call.
"""

from __future__ import annotations

import math
import struct
import threading
import time
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence, Tuple

import numpy as np

from generators.decor.catalogue import Catalogue
from generators.decor.placement import Prop, check, place
from generators.room_context import WALL_STEP, RoomContext

DEFAULT_EQ = Path(r"F:\everquest_rof2")
#: Box colours by Category, for Props drawn without the install.
CATEGORY_RGB: Dict[str, Tuple[int, int, int]] = {
    "light": (255, 170, 40), "container": (170, 120, 70), "furniture": (130, 80, 40), "hanging": (190, 40, 40),
    "structure": (120, 120, 140), "debris": (150, 150, 140), "plant": (60, 150, 60), "other": (200, 0, 200)}
FLOOR_RGB = (150, 150, 150)
SPINE_RGB = (175, 160, 120)
THROAT_RGB = (160, 150, 135)
WALL_RGB = (110, 105, 100)
FEATURE_RGB = (95, 95, 110)
POI_RGB = (220, 30, 30)
#: Why the Props are boxes, in the report's ``notes``.
NO_INSTALL_NOTE = "no EverQuest install (EQ_PATH): Props drawn as boxes of their measured size, as placed"

Part = Tuple[np.ndarray, np.ndarray, np.ndarray]        # vertices (V, 3), faces (F, 3), colours (V, 4)


# ---------------------------------------------------------------------------
# The room
# ---------------------------------------------------------------------------

def _quads(corners: List[np.ndarray], rgb: List[Tuple[int, int, int]]) -> Part:
    """Quads (each 4 corners, counter-clockwise from the side that sees it), both sides drawn."""
    if not corners:
        return np.zeros((0, 3)), np.zeros((0, 3), np.int64), np.zeros((0, 4), np.uint8)
    v = np.concatenate(corners)
    n = len(corners)
    base = np.arange(n)[:, None] * 4
    f = np.concatenate([base + [0, 1, 2], base + [0, 2, 3], base + [0, 2, 1], base + [0, 3, 2]])
    col = np.repeat(np.array([(*c, 255) for c in rgb], np.uint8), 4, axis=0)
    return v, f, col


def room_parts(ctx: RoomContext) -> Part:
    """The room alone: floor cells, sampled wall faces, Features and a marker on each POI."""
    from generators.decor.placement import Room
    r = Room(ctx)
    h = ctx.cell / 2
    corners, rgb = [], []
    throat = r.keep & ~ctx.spine
    for i, j in np.argwhere(~np.isnan(ctx.floor)):
        x, y, z = r.xs[i], r.ys[j], ctx.floor[i, j]
        corners.append(np.array([[x - h, y - h, z], [x + h, y - h, z], [x + h, y + h, z], [x - h, y + h, z]]))
        rgb.append(SPINE_RGB if ctx.spine[i, j] else THROAT_RGB if throat[i, j] else FLOOR_RGB)
    half = WALL_STEP / 2 + 0.1
    for w in ctx.walls:
        tx, ty = -w.ny * half, w.nx * half
        corners.append(np.array([[w.x - tx, w.y - ty, w.bottom], [w.x + tx, w.y + ty, w.bottom],
                                 [w.x + tx, w.y + ty, w.top], [w.x - tx, w.y - ty, w.top]]))
        rgb.append(WALL_RGB)
    parts = [_quads(corners, rgb)]
    zs = ctx.floor[~np.isnan(ctx.floor)]
    z0 = float(zs.min()) if len(zs) else 0.0
    for f in ctx.features:
        plan = np.asarray(f.get("plan") or [], float)
        if len(plan) < 3:
            continue
        top = z0 + float(f.get("height") or 1.0)
        parts.append(_prism(plan, z0, top, FEATURE_RGB))
    for p in ctx.pois:
        parts.append(_box(p["x"], p["y"], p["z"], 0.0, 1.2, 1.2, 6.0, POI_RGB))
    return _merge(parts)


def _prism(plan: np.ndarray, z0: float, z1: float, rgb) -> Part:
    n = len(plan)
    bottom = np.c_[plan, np.full(n, z0)]
    top = np.c_[plan, np.full(n, z1)]
    v = np.vstack([bottom, top])
    faces = [[n, n + k, n + k + 1] for k in range(1, n - 1)]
    for k in range(n):
        a, b = k, (k + 1) % n
        faces += [[a, b, n + b], [a, n + b, n + a]]
    f = np.array(faces, np.int64)
    f = np.vstack([f, f[:, ::-1]])
    return v, f, np.tile(np.array([*rgb, 255], np.uint8), (len(v), 1))


def _box(x, y, z, yaw, w, d, h, rgb, below=0.0) -> Part:
    lx = np.array([-1, 1, 1, -1, -1, 1, 1, -1]) * w / 2
    ly = np.array([-1, -1, 1, 1, -1, -1, 1, 1]) * d / 2
    lz = np.array([0, 0, 0, 0, 1, 1, 1, 1]) * (h + below) - below
    c, s = math.cos(yaw), math.sin(yaw)
    v = np.c_[x + c * lx - s * ly, y + s * lx + c * ly, z + lz]
    f = np.array([[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7], [0, 1, 5], [0, 5, 4], [1, 2, 6], [1, 6, 5],
                  [2, 3, 7], [2, 7, 6], [3, 0, 4], [3, 4, 7]], np.int64)
    return v, f, np.tile(np.array([*rgb, 255], np.uint8), (8, 1))


def _merge(parts: List[Part]) -> Part:
    parts = [p for p in parts if len(p[0])]
    if not parts:
        return np.zeros((0, 3)), np.zeros((0, 3), np.int64), np.zeros((0, 4), np.uint8)
    vs, fs, cs, base = [], [], [], 0
    for v, f, c in parts:
        vs.append(v)
        fs.append(f + base)
        cs.append(c)
        base += len(v)
    return np.vstack(vs), np.vstack(fs), np.vstack(cs)


# ---------------------------------------------------------------------------
# The Props
# ---------------------------------------------------------------------------

def _mean_rgb(dds: bytes) -> Tuple[int, int, int]:
    """A texture's mean colour over its texels that aren't clear. The import writes
    uncompressed A8R8G8B8 (``generators/textures/dds.rgba_to_dds``: a 128-byte header, then B,
    G, R, A), read here directly: PIL decodes it a pixel at a time."""
    h, w = struct.unpack_from("<II", dds, 12)
    body = np.frombuffer(dds, np.uint8, count=w * h * 4, offset=128) if len(dds) >= 128 + w * h * 4 else None
    if body is None:
        return (160, 160, 160)
    bgra = body.reshape(-1, 4)
    keep = bgra[:, 3] > 16
    px = bgra[keep] if keep.any() else bgra
    b, g, r = px[:, :3].mean(axis=0)
    return int(r), int(g), int(b)


class Meshes:
    """Each catalogue entry's mesh in model space with per-vertex colours, from the install, or
    None when it can't be read (the Prop is drawn as a box). ``eq_path`` None: no install,
    every Prop a box. The importer is the build's shared one (``builder._importer``)."""

    def __init__(self, eq_path: Optional[Path]):
        self.importer = None
        self.failed: Dict[str, str] = {}
        self._cache: Dict[str, Optional[Part]] = {}
        self._rgb: Dict[str, Tuple[int, int, int]] = {}
        # One reader at a time: a draw asking for a model the Server's start is reading waits
        # for it rather than reading it alongside (S-92-Req-1).
        self._lock = threading.RLock()
        if eq_path is not None:
            from generators.builder import _importer
            self.importer = _importer(eq_path)

    def get(self, key: str) -> Optional[Part]:
        if self.importer is None:
            return None
        with self._lock:
            return self._get(key)

    def _get(self, key: str) -> Optional[Part]:
        if key not in self._cache:
            try:
                m = self.importer.get(key)
            except Exception as e:  # noqa: BLE001 - named in the report, drawn as a box
                self.failed[key] = str(e)
                self._cache[key] = None
                return None
            v = np.array([(p.x, p.y, p.z) for p in m.ter.vertices], float)
            f = np.array([(p.v1, p.v2, p.v3) for p in m.ter.polygons], np.int64)
            mats = np.array([p.material for p in m.ter.polygons], np.int64)
            col = np.full((len(v), 4), 200, np.uint8)
            for mat in m.ter.materials:
                name = _diffuse(mat)
                if name in m.textures:
                    if name not in self._rgb:
                        self._rgb[name] = _mean_rgb(m.textures[name])
                    col[f[mats == mat.index].ravel()] = (*self._rgb[name], 255)
            self._cache[key] = (v, f, col)
        return self._cache[key]


_MESHES: Dict[str, Meshes] = {}
_LOADS_LOCK = threading.Lock()


def meshes_for(eq_path: Optional[Path]) -> Meshes:
    """One ``Meshes`` per install per process, so a room's models are read once, whichever
    build asks for them."""
    key = str(eq_path)
    with _LOADS_LOCK:
        if key not in _MESHES:
            _MESHES[key] = Meshes(eq_path)
        return _MESHES[key]


def built_keys(side: Mapping[str, Any]) -> List[str]:
    """Every model a build's sidecar says it kept (its rooms', corridors' and Sites' Props), each
    once, in sidecar order."""
    block = side.get("sites")
    recs = (list(side.get("rooms") or ()) + list(side.get("corridors") or ())
            + list((block.get("sites") or []) if isinstance(block, dict) else []))
    return list(dict.fromkeys(str(p["key"]) for r in recs if isinstance(r, dict)
                              for p in r.get("props") or () if isinstance(p, dict) and p.get("key")))


def preload(eq_path: Optional[Path], build: Optional["Build"] = None) -> None:
    """Make the room view's one-time loads now (S-92-Req-1), so a first draw doesn't pay
    them: the GLB writer's import, the shipped catalogue, the install's model importer and its
    stock catalogue and, with ``build``, every model the build kept. Each is kept per process,
    shared by every build."""
    glb_bytes({"room": _box(0.0, 0.0, 0.0, 0.0, 1.0, 1.0, 1.0, FLOOR_RGB)})
    shipped_catalogue()
    meshes = meshes_for(eq_path)
    if build is not None and meshes.importer is not None:
        for key in built_keys(build.side()):
            meshes.get(key)


def _diffuse(mat) -> Optional[str]:
    """A material's diffuse texture's file name."""
    for prop in mat.properties:
        if prop.value_s.lower().endswith(".dds"):
            return prop.value_s
    return None


def prop_part(p: Prop, meshes: Meshes) -> Tuple[Part, bool]:
    """One Prop's model scaled, turned and moved (or its box: then True)."""
    mesh = meshes.get(p.key)
    if mesh is None:                        # turned over (step 348): its top is its bottom
        return _box(p.x, p.y, p.z, p.yaw, p.w, p.d, p.top, CATEGORY_RGB.get(p.category, (200, 0, 200)),
                    p.h if p.roll else p.below), True
    v, f, col = mesh
    from analyzer.footprints import _rotation
    rot = _rotation(p.yaw, 0.0, p.roll)
    return ((v * p.scale) @ rot.T + (p.x, p.y, p.z), np.vstack([f, f[:, ::-1]]), col), False


def prop_parts(props: List[Prop], meshes: Meshes) -> Tuple[Part, int]:
    """Every Prop merged into one part, and how many were drawn as boxes."""
    parts, boxes = [], 0
    for p in props:
        part, boxed = prop_part(p, meshes)
        parts.append(part)
        boxes += boxed
    return _merge(parts), boxes


def glb_bytes(meshes: Dict[str, Part]) -> bytes:
    """A GLB with one node per named part (empty parts left out)."""
    import trimesh
    scene = trimesh.Scene()
    for name, (v, f, col) in meshes.items():
        if not len(v):
            continue
        m = trimesh.Trimesh(vertices=v.astype(np.float32), faces=f.astype(np.int64), process=False)
        m.visual.vertex_colors = col
        scene.add_geometry(m, node_name=name, geom_name=name)
    return scene.export(file_type="glb")


def write_glb(path: Path, meshes: Dict[str, Part]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(glb_bytes(meshes))
    return path


# ---------------------------------------------------------------------------
# Helpers the command line shares
# ---------------------------------------------------------------------------

def any_use(cat: Catalogue) -> Catalogue:
    """Every static model with a kind counts as usable: a preview before the tag review."""
    models = {k: (replace(m, tags=replace(m.tags, use="yes")) if m.tags.use == "review" else m)
              for k, m in cat.models.items()}
    return Catalogue(models=models, kinds=cat.kinds, sets=cat.sets)


def eq_path_of(arg: Optional[str] = None) -> Optional[Path]:
    """The install: ``arg``, else ``EQ_PATH``, else ``F:\\everquest_rof2`` (None: none there)."""
    if arg:
        p = Path(arg)
        return p if p.is_dir() else None
    from generators.decor.stock import eq_path_from_env
    found = eq_path_from_env()
    if found is not None:
        return found
    return DEFAULT_EQ if DEFAULT_EQ.is_dir() else None


# ---------------------------------------------------------------------------
# Decorating one room
# ---------------------------------------------------------------------------

class NoRoom(KeyError):
    """The contexts hold no room of that id."""


_CATALOGUES: Dict[tuple, Catalogue] = {}


def shipped_catalogue() -> Catalogue:
    """The shipped catalogue (what a build loads), read again whenever its file or
    ``tags.toml`` changes on disk: fresh as the rules are, without its half-second load on a
    reroll."""
    from generators.decor.catalogue import CATALOGUE_FILE, DECOR_DIR, TAGS_FILE, load

    def stamp(p: Path):
        try:
            st = p.stat()
        except OSError:
            return None
        return st.st_mtime_ns, st.st_size
    key = (stamp(DECOR_DIR / CATALOGUE_FILE), stamp(DECOR_DIR / TAGS_FILE))
    with _LOADS_LOCK:                       # read once, however many draws ask at once
        if key not in _CATALOGUES:
            _CATALOGUES.clear()
            _CATALOGUES[key] = load()
        return _CATALOGUES[key]


def district_rules(rules, districts: Optional[Sequence[Mapping[str, Any]]], load):
    """Each context's rules as the build picks them (district-looks Req 2): ``rules`` (the
    zone's) for every context when ``districts`` is empty (a one-District build, or an old
    sidecar without the record); else a room's or corridor's own District's rules, by its
    context's theme (a room's ``room_theme``, a corridor's ``from_room``'s), each District's
    layers as the sidecar's ``decor.districts`` names them, read with ``load(layers)``. A Site,
    and a theme the record doesn't name, take the zone's."""
    if not districts:
        return lambda _c: rules
    by_theme: Dict[str, Any] = {}
    for rec in districts:
        theme = rec.get("theme") or ""
        if theme not in by_theme:
            by_theme[theme] = load(tuple(rec.get("layers") or ()))

    def rules_of(ctx):
        return rules if ctx.source == "site" else by_theme.get(ctx.theme or "", rules)
    return rules_of


def district_spill(districts: Optional[Sequence[Mapping[str, Any]]], load):
    """Each context's ``placement.Spill`` as the build gives it (district races Req 9, task 8):
    a room an intruder District's ``spill`` names (the host rooms its breaches enter) takes that
    District's rules (its ``layers``, read with ``load(layers)``), ``race`` and ``theme``; every
    other context, and a record with no ``spill`` (any zone without intrusion), None."""
    from generators.decor.placement import Spill
    by_room: Dict[str, Spill] = {}
    for rec in districts or ():
        if not rec.get("spill"):
            continue
        sp = Spill(load(tuple(rec.get("layers") or ())), rec.get("race") or "", rec.get("theme") or "")
        for rid in rec["spill"]:
            by_room.setdefault(str(rid), sp)

    def spill_of(ctx):
        return by_room.get(ctx.id) if ctx.source == "room" else None
    return spill_of


def _decorated(contexts: Sequence[RoomContext], k: int, rules, catalogue, control: str,
               seed: Optional[int], room_seed: Optional[int] = None, rules_of=None, spill_of=None):
    """Room ``k`` placed as ``builder.decor_for`` places it: on its own stream, under the
    zone's bare cap. The cap only matters when the room draws bare, so only then are the rooms
    before it replayed (each on its own stream with the same seed) to find what is left of it.

    ``room_seed`` is the room's own decor seed (partial-rebuild Req 3) and follows
    ``builder.BareCap.place``'s one rule: the bare decision is drawn with the zone's ``seed``
    (the replay above, which no room's own seed moves), a room left bare stays as the zone drew
    it, and one that isn't is placed in full with ``room_seed``. ``rules_of``
    (``district_rules``) gives each context its own District's rules; None: every context
    takes ``rules``. ``spill_of`` (``district_spill``) gives a breached host room its intruder's
    share (task 8); None: no room spills. Returns (the Decorated, the
    rooms replayed, the decor seed its Props came from: ``room_seed``, else ``seed``)."""
    from generators.builder import BareCap
    of = rules_of or (lambda _c: rules)
    sp = spill_of or (lambda _c: None)
    ctx = contexts[k]
    d = place(ctx, of(ctx), catalogue, control, seed, spill=sp(ctx))
    own = room_seed if ctx.source == "room" else None
    if not (d.bare and ctx.source == "room"):
        if own is not None:
            d = place(ctx, of(ctx), catalogue, control, own, may_be_bare=False, spill=sp(ctx))
        return d, 0, (own if own is not None else seed)
    cap = BareCap(contexts, rules, control, rules_of)
    replayed = 0
    for c in contexts[:k]:
        if c.source == "room":
            cap.place(c, of(c), catalogue, control, seed, spill=sp(c))
            replayed += 1
    d = cap.place(ctx, of(ctx), catalogue, control, seed, own, spill=sp(ctx))
    return d, replayed, (seed if d.bare or own is None else own)


def decorate_room(contexts: Sequence[RoomContext], room_id: str, *, seed: Optional[int],
                  control: str, layers: Sequence[str] = (), eq_path: Optional[Path] = None,
                  mesh=None, rules_dir: Optional[Path] = None, catalogue: Optional[Catalogue] = None,
                  preview_any_use: bool = False, room_seed: Optional[int] = None,
                  room_seeds: Optional[Mapping[str, int]] = None,
                  districts: Optional[Sequence[Mapping[str, Any]]] = None,
                  judge=None) -> Tuple[bytes, dict]:
    """Decorate room ``room_id`` of a build's ``contexts`` (all of them, in build order) and
    draw it alone: (GLB bytes, report).

    ``seed`` salts the decor stream (None: each context's own seed, as a build with no decor
    seed); ``control`` is the Decor level; ``layers`` the decor layers to merge on, in merge
    order (a build's are its sidecar's ``decor.layers``). The rules are read from
    ``rules_dir`` (default ``ai.schema.RULES_DECOR_DIR``) on every call; a failing rule file
    raises ``RuleSetError``. ``eq_path`` is the install (None: boxes, said in the report);
    ``mesh`` the built TER's ``room_context._Mesh`` that wall Props settle onto (None: they
    stay where placement put them). Raises ``NoRoom`` for an id the contexts don't hold.

    Room decor seeds (partial-rebuild Req 3): ``room_seeds`` are the build's own (its
    sidecar's ``seeds.room_decor_seeds``, ``Build.room_seeds``); ``room_seed`` places this room
    with a seed of its own (a reroll). "As built" (``room_seed`` None) takes the room's own
    seed from ``room_seeds`` when the build has one. Either way ``seed`` stays the zone's: the
    room's bare decision is drawn with it, as the build draws it. The report's ``seed`` is the
    decor seed the room's Props came from, ``zone_seed`` the one its bare decision came from
    and ``room_seed`` the room's own (None: it has none).

    District looks (district-looks Req 2): ``districts`` is a build's sidecar
    ``decor.districts`` record (``Build.districts``), ``[{id, theme, layers}]``. With it each
    room and corridor takes its own District's layers (``district_rules``) and the bare cap
    reads each room's own, as the build does; ``layers`` stays the zone's (a Site's). None or
    empty: every context takes ``layers``, as before. The report's ``layers`` are the ones
    this room was placed with. An intruder District's record names the host rooms its breaches
    enter (``spill``, task 8): those rooms take their share from it (``district_spill``) and the
    report lists the lines spilled (``spill``).

    ``judge`` (a build's :class:`CutCheck`; with the install only) runs the build's floor-cut
    check on the settled Props, before they are drawn: one that cuts floor off drops, recorded
    with the build's reason (``builder.CUT_FLOOR``), and the report's ``cut`` counts them."""
    from ai import schema
    from generators.builder import settle_room
    from generators.decor.rules import load_decor

    t0 = time.perf_counter()
    ids = [c.id for c in contexts]
    if room_id not in ids:
        raise NoRoom(room_id)
    k = ids.index(room_id)
    ctx = contexts[k]
    rdir = Path(rules_dir) if rules_dir is not None else schema.RULES_DECOR_DIR
    rules = load_decor(rdir, layers=tuple(layers))
    rules_of = district_rules(rules, districts, lambda ls: load_decor(rdir, layers=ls))
    spill_of = district_spill(districts, lambda ls: load_decor(rdir, layers=ls))
    cat = catalogue if catalogue is not None else shipped_catalogue()
    if preview_any_use:
        cat = any_use(cat)
    own = room_seed if room_seed is not None else (room_seeds or {}).get(room_id)
    d, replayed, used = _decorated(contexts, k, rules, cat, control, seed, own, rules_of, spill_of)
    notes: List[str] = []
    meshes = meshes_for(eq_path)
    cut = 0
    if eq_path is not None:
        imported: dict = {}
        d, problems, files = settle_room(ctx, d, cat, meshes.importer, mesh, imported)
        if mesh is None:
            notes.append("no wall mesh: wall Props stand where placement put them")
        if judge is not None:
            cut = judge(contexts, k, d, files, imported)
    else:
        problems = check(ctx, d)
        notes.append(NO_INSTALL_NOTE)

    parts: Dict[str, Part] = {"room": room_parts(ctx)}
    boxes = 0
    for n, p in enumerate(d.props):
        parts[f"prop_{n}"], boxed = prop_part(p, meshes)
        boxes += boxed
    if eq_path is not None and boxes:
        notes.append(f"{boxes} Props drawn as boxes: "
                     + "; ".join(sorted({meshes.failed[p.key] for p in d.props if p.key in meshes.failed})[:3]))
    glb = glb_bytes(parts)

    pois = []
    for n, poi in enumerate(ctx.pois):
        pois.append({"index": n, "purpose": poi.get("purpose", ""), "name": poi.get("name", ""),
                     "x": poi.get("x"), "y": poi.get("y"), "z": poi.get("z"),
                     "dressing": [p.key for p in d.props if p.poi == n],
                     "props": [i for i, p in enumerate(d.props) if p.poi == n],
                     "dropped": [x.reason for x in d.drops if x.poi == n]})
    report = {
        "room": {"id": ctx.id, "source": ctx.source, "room_type": ctx.room_type, "kind": ctx.kind,
                 "theme": ctx.theme, "race": ctx.race, "zone_type": ctx.zone_type,
                 "box": list(ctx.box)},
        "seed": int(used) if used is not None else int(ctx.seed),
        "zone_seed": int(seed) if seed is not None else int(ctx.seed),
        "room_seed": int(own) if own is not None else None,
        "control": control,
        "layers": list(rules_of(ctx).layers),
        "sets": list(d.sets),
        "bare": d.bare,
        **({"spill": list(d.spill)} if d.spill else {}),
        "props": [p.to_dict() for p in d.props],
        "pois": pois,
        "drops": [x.to_dict() for x in d.drops],
        "check": list(problems),
        "install": eq_path is not None,
        "bare_replayed": replayed,
        **({"cut": cut} if cut else {}),
        "notes": notes,
        "took_ms": 0,
    }
    report["took_ms"] = int(round((time.perf_counter() - t0) * 1000))
    return glb, report


# ---------------------------------------------------------------------------
# A build folder
# ---------------------------------------------------------------------------

@dataclass
class Build:
    """What the room view reads from a build folder: its RoomContexts in build order, the
    defaults its Decor ran with (sidecar ``decor`` block, else the rooms file's recipe) and the
    built TER's wall mesh (None when the ``.eqg`` can't be read)."""
    name: str
    contexts: List[RoomContext]
    control: str
    seed: Optional[int]
    layers: Tuple[str, ...]
    theme: str = ""
    race: str = ""
    mesh: Any = None
    recipe: Dict[str, Any] = field(default_factory=dict)
    room_seeds: Dict[str, int] = field(default_factory=dict)   # rooms with their own decor seed
    # The sidecar's ``decor.districts`` (district-looks Req 2): each District's layers; empty for
    # a one-District build or an old sidecar. Pass it to ``decorate_room(districts=...)``.
    districts: List[Dict[str, Any]] = field(default_factory=list)
    dir: Optional[Path] = None              # the build folder (its sidecar, spec and .eqg)
    _check: Any = field(default=None, repr=False, compare=False)
    _check_lock: Any = field(default_factory=threading.Lock, repr=False, compare=False)

    def side(self) -> Dict[str, Any]:
        """The build's sidecar (``<name>.zone.json``); ``{}`` when it has none."""
        import json
        if self.dir is None:
            return {}
        path = _file(self.dir, self.name, ".zone.json")
        return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}

    def cut_check(self) -> Optional["CutCheck"]:
        """The build's floor-cut check (:class:`CutCheck`), made on first use and kept with
        the build; None when the build had no rooms or lacks its spec or ``.eqg``. Made once:
        a second caller (the Server's floor warm and a reroll) waits for the first."""
        if self._check is None:
            with self._check_lock:
                if self._check is None:
                    self._check = CutCheck.of(self) or False
        return self._check or None


def zone_theme_race(recipe: Dict[str, Any], contexts: Sequence[RoomContext],
                    ctx: Optional[RoomContext] = None) -> Tuple[str, str]:
    """The dungeon theme and race a RoomContext file's build had, which pick its decor layers
    (``layers_for``): a recording's plan's, else a corridor's context's (a corridor carries the
    zone's own; a room's may carry its room theme instead), else ``ctx``'s."""
    plan = recipe.get("plan") or {}
    if "dungeon_theme" in plan or "dungeon_race" in plan:
        return plan.get("dungeon_theme") or "", plan.get("dungeon_race") or ""
    ref = next((c for c in contexts if c.source == "corridor"), ctx)
    return (ref.theme or "", ref.race or "") if ref is not None else ("", "")


def _file(build_dir: Path, name: str, suffix: str) -> Path:
    for stem in dict.fromkeys((name, name.lower())):
        p = build_dir / f"{stem}{suffix}"
        if p.is_file():
            return p
    return build_dir / f"{name.lower()}{suffix}"


def wall_mesh(eqg: Path):
    """The ``room_context._Mesh`` of a built ``.eqg``'s terrain (its ``ter_`` model)."""
    from core.pfs import PfsArchive
    from core.ter import TerFile
    from generators.room_context import _Mesh
    arc = PfsArchive.from_bytes(eqg.read_bytes())
    name = next((f for f in arc.list_files() if f.lower().startswith("ter_") and f.lower().endswith(".ter")),
                None)
    if name is None:
        return None
    return _Mesh(TerFile.from_bytes(arc.get(name), name))


def load_build(build_dir: Path, name: str, with_mesh: bool = True) -> Build:
    """A build folder's room view inputs. Raises ``FileNotFoundError`` when it has no
    ``<name>.rooms.json`` (a build with Decor none, or made without the install)."""
    import json
    from generators.room_context import load
    rooms = _file(build_dir, name, ".rooms.json")
    if not rooms.is_file():
        raise FileNotFoundError(rooms.name)
    recipe, contexts = load(rooms)
    side_path = _file(build_dir, name, ".zone.json")
    side = json.loads(side_path.read_text(encoding="utf-8")) if side_path.is_file() else {}
    decor = side.get("decor") or {}
    content = side.get("content") or {}
    seed = decor.get("seed", recipe.get("decor_seed"))
    control = decor.get("control") or recipe.get("decor") or "normal"
    mesh = None
    eqg = _file(build_dir, name, ".eqg")
    if with_mesh and eqg.is_file():
        mesh = wall_mesh(eqg)
    return Build(name=name, contexts=contexts, control=control,
                 seed=int(seed) if seed is not None else None,
                 layers=tuple(decor.get("layers") or ()),
                 theme=content.get("dungeon_theme") or "", race=content.get("dungeon_race") or "",
                 mesh=mesh, recipe=dict(recipe),
                 room_seeds={str(r): int(v) for r, v in
                             ((side.get("seeds") or {}).get("room_decor_seeds") or {}).items()},
                 districts=[dict(d) for d in decor.get("districts") or ()], dir=Path(build_dir))


# ---------------------------------------------------------------------------
# One room of a build, as built or drawn anew (S-59-Req-2)
# ---------------------------------------------------------------------------

#: How tall the room view draws a Site's Structures (``scripts/stage.py`` draws them so).
SITE_STRUCTURE_HEIGHT = 12.0
SITE_STRUCTURE_RGB = (150, 90, 50)


def room_record(side: Mapping[str, Any], room_id: str) -> dict:
    """A build sidecar's record of one room, corridor or Site (``site<n>``, the n-th of its
    ``sites`` block): its kept ``props`` and its ``decor_drops``. ``{}`` when it has none."""
    import re
    for rec in list(side.get("rooms") or ()) + list(side.get("corridors") or ()):
        if isinstance(rec, dict) and rec.get("id") == room_id:
            return rec
    block = side.get("sites")
    sites = (block.get("sites") or []) if isinstance(block, dict) else []
    m = re.fullmatch(r"site([0-9]+)", room_id)
    if m and int(m.group(1)) < len(sites) and isinstance(sites[int(m.group(1))], dict):
        return sites[int(m.group(1))]
    return {}


def _near(a: Mapping[str, Any], x: float, y: float, z: float) -> bool:
    return all(abs(float(a.get(k, 1e9)) - v) <= 0.01 for k, v in zip("xyz", (x, y, z)))


def built_moves(props: list, record: Mapping[str, Any]) -> List[Tuple[int, dict]]:
    """The report's ``props`` the build moved off a spot that cut floor (S-109-Req-2), as
    (index, the Prop where the build kept it): each of the record's kept Props that no report
    Prop stands at (same model, origin within 0.01 u) goes with the last report Prop of its
    line (step, line, model, POI) that stands where the build kept none."""
    kept = [q for q in record.get("props") or () if isinstance(q, dict)]

    def same(p, q) -> bool:
        return p["key"] == q.get("key") and _near(q, p["x"], p["y"], p["z"])

    def line(p) -> tuple:
        return p.get("step"), p.get("line"), p.get("key"), p.get("poi")
    loose = [i for i, p in enumerate(props) if not any(same(p, q) for q in kept)]
    out: List[Tuple[int, dict]] = []
    for q in kept:
        if any(same(p, q) for p in props):
            continue
        taken = {i for i, _q in out}
        hits = [i for i in loose if i not in taken and line(props[i]) == line(q)]
        if hits:
            out.append((hits[-1], q))
    return out


def built_cuts(props: list, record: Mapping[str, Any]) -> List[Tuple[int, dict]]:
    """The report's ``props`` the build left out for cutting floor, as (index, the build's
    drop): for each of the record's cut drops (``builder.CUT_FLOOR``), the last Prop from its
    line (step, line, model, POI) that isn't one the build kept (same model, origin within
    0.01 u). A drop no such Prop matches (the rules changed since the build) leaves none out."""
    from generators.builder import CUT_FLOOR
    kept = record.get("props") or []

    def is_kept(p) -> bool:
        return any(p["key"] == q.get("key") and _near(q, p["x"], p["y"], p["z"]) for q in kept)
    out: List[Tuple[int, dict]] = []
    for drop in record.get("decor_drops") or ():
        if not isinstance(drop, dict) or not str(drop.get("reason", "")).startswith(CUT_FLOOR):
            continue
        taken = {i for i, _d in out}
        hits = [i for i, p in enumerate(props) if i not in taken and not is_kept(p)
                and (p["step"], p["line"], p["key"], p.get("poi"))
                == (drop.get("step"), drop.get("line"), drop.get("what"), drop.get("poi"))]
        if hits:
            out.append((hits[-1], drop))
    return out


def redraw(ctx: RoomContext, report: dict, cut: List[Tuple[int, dict]],
           eq_path: Optional[Path]) -> Tuple[bytes, dict]:
    """The room's GLB and report again with the Props ``cut`` (:func:`built_cuts`) left out,
    each a drop with the build's reason, and a Site's Structures drawn as columns of their
    plan (``SITE_STRUCTURE_HEIGHT`` tall). The nodes are :func:`decorate_room`'s: ``room``,
    then each Prop as ``prop_<n>``, ``n`` its index in the report; a Site adds ``structures``."""
    gone = {i for i, _d in cut}
    props = [p for i, p in enumerate(report["props"]) if i not in gone]
    drops = list(report["drops"]) + [dict(d) for _i, d in cut]
    parts: Dict[str, Part] = {"room": room_parts(ctx)}
    if ctx.source == "site":
        cols = []
        for f in ctx.features:
            plan = np.asarray(f.get("plan") or [], float)
            if len(plan) >= 3:
                z = float(f.get("z") or 0.0)
                cols.append(_prism(plan, z, z + SITE_STRUCTURE_HEIGHT, SITE_STRUCTURE_RGB))
        parts["structures"] = _merge(cols)
    meshes = meshes_for(eq_path)
    for n, p in enumerate(props):
        parts[f"prop_{n}"] = prop_part(Prop(**p), meshes)[0]
    pois = [dict(poi, dressing=[p["key"] for p in props if p.get("poi") == poi["index"]],
                 props=[i for i, p in enumerate(props) if p.get("poi") == poi["index"]],
                 dropped=[d["reason"] for d in drops if d.get("poi") == poi["index"]])
            for poi in report["pois"]]
    n_cut = int(report.get("cut") or 0) + len(cut)
    return glb_bytes(parts), {**report, "props": props, "drops": drops, "pois": pois,
                              **({"cut": n_cut} if n_cut else {})}


class CutCheck:
    """The build's floor-cut check (``builder.drop_cutting_props``) for one room drawn anew,
    every other Prop as the build placed it (S-59-Req-2). ``decorate_room(judge=...)`` calls it
    on the room's settled Props: the build's other Props (its ZON's ``decor_`` objects, less the
    room's own) with the room's new ones where the room's stood (build order), judged by the
    gate's own test (``footprints.check_room_props``) on the walk surface of the built TER as
    written. While a ``footprint_cut`` stands, the last placed of the Props it names drops (one
    of another room: left out of the judging, as the build would drop it), and the rest are
    judged again; one of the room's own is first tried at the next spots its line allows, as
    the build tries it (``builder.moved_props``, S-109-Req-2). So a reroll never shows a Prop
    a build with that seed would drop, nor drops one it would move.

    The walk surface is the gate's (``shell_report`` with the build's arguments, its floor
    alone, or the one ``rebuild.SHELLS`` kept for the same TER), worked out once per build. A
    Prop of another room that the build dropped stays out (the build's ZON doesn't hold it).

    The room's new Props are judged first on the floor round them alone
    (``footprints.cuts_nothing_new``, S-112-Req-1; ``LOCAL`` False skips it): when that shows
    they cut nothing, the whole floor isn't read, and the verdict is the one it would give.
    Else ``before_global`` (when set: the Server waits there for its floor warm) is called
    before the whole floor is judged."""

    #: Judge a room's new Props on the floor round them first (S-112-Req-1).
    LOCAL = True

    def __init__(self, build: Build, spec, shell, decor: list):
        self.build, self.spec, self.shell, self.decor = build, spec, shell, decor
        self._packed: Dict[str, Any] = {}
        self.before_global: Optional[Callable[[], None]] = None

    @classmethod
    def of(cls, build: Build) -> Optional["CutCheck"]:
        import json
        from analyzer.traverse import shell_report
        from core.pfs import PfsArchive
        from core.ter import TerFile
        from exporters.eq.read import placed_models
        from generators.rebuild import SHELLS
        from generators.zone_spec import ZoneSpec

        if build.dir is None:
            return None
        spec_path, eqg = _file(build.dir, build.name, ".spec.json"), _file(build.dir, build.name, ".eqg")
        if not (spec_path.is_file() and eqg.is_file()):
            return None
        doc = json.loads(spec_path.read_text(encoding="utf-8"))
        doc.pop("decor_layers", None)
        spec = ZoneSpec.from_dict(doc)
        if not spec.rooms:                  # the build runs its cut check on rooms alone
            return None
        arc = PfsArchive.from_bytes(eqg.read_bytes())
        name = next((f for f in arc.list_files() if f.lower().startswith("ter_") and f.lower().endswith(".ter")),
                    None)
        if name is None:
            return None
        data = arc.get(name)
        shell = SHELLS.shell(SHELLS.key(data, spec, None))
        if shell is None:
            shell = shell_report(TerFile.from_bytes(data, name=name), spec, None, True, floor_only=True)
        decor = [q for q in placed_models(eqg, arc=arc) if q.name.startswith("decor_")]
        return cls(build, spec, shell, decor)

    def _model(self, f: str, imported: dict):
        from core.ter import TerFile
        if f not in self._packed:           # the model as the archive packs it
            self._packed[f] = TerFile.from_bytes(imported[f].ter.to_bytes(), name=f)
        return self._packed[f]

    def __call__(self, contexts: Sequence[RoomContext], k: int, d, files: List[str], imported: dict) -> int:
        from analyzer.footprints import Placed, check_room_props, cuts_nothing_new
        from generators.builder import CUT_FLOOR, moved_props
        from generators.decor.placement import Drop

        if self.shell.seed_face is None:
            return 0
        side = self.build.side()
        old = room_record(side, contexts[k].id).get("props") or []
        mine = [i for i, q in enumerate(self.decor) if any(_near(p, q.x, q.y, q.z) for p in old)]
        # Where the room's Props stand among the zone's: where its own stood, else after every
        # Prop of the contexts before it (the build places them in context order).
        at = mine[0] if mine else sum(len(room_record(side, c.id).get("props") or []) for c in contexts[:k])
        others = [q for i, q in enumerate(self.decor) if i not in set(mine)]
        pairs = list(zip(files, d.props))

        def f32(v) -> float:                # as the ZON stores it
            return float(np.float32(v))

        def placed_new() -> list:
            return [Placed(f"view_{n:04d}", f, self._model(f, imported), f32(p.x), f32(p.y), f32(p.z),
                           f32(p.yaw), 0.0, f32(p.roll), f32(p.scale)) for n, (f, p) in enumerate(pairs)]

        def judge():
            placed = others[:at] + placed_new() + others[at:]
            sh = self.shell
            found = check_room_props(sh.surface, sh.reachable, self.spec, placed, sh.mesh, sh.seed_face, sh.agent)
            return placed, [x for x in found if x.kind == "footprint_cut" and x.subjects]

        # The floor round the room alone first: the build's Props, the room's own among them,
        # cut nothing (the build's verdict), so new ones shown to cut nothing there keep all.
        sh = self.shell
        if self.LOCAL and cuts_nothing_new(sh.surface, sh.reachable, self.spec, others,
                                           [self.decor[i] for i in mine], placed_new(), sh.mesh,
                                           sh.seed_face, sh.agent):
            return 0
        if self.before_global is not None:
            self.before_global()

        def put(n, old, new):
            pairs[n] = (pairs[n][0], new)
            d.props[next(j for j, q in enumerate(d.props) if q is old)] = new

        n_others = len(others)

        def move(n):
            """The build's move (``builder.drop_cutting_props``): Prop ``n`` (with its Group)
            at the next spots its line allows, kept at the first where no cut names it. A spot
            the floor round the room shows cuts nothing at all (``cuts_nothing_new``, while
            every other room's Prop is judged as built: the build's verdict holds for them) is
            kept without the whole floor, which would keep it too (S-121-Req-2)."""
            for mv in moved_props(contexts[k], pairs, n, shipped_catalogue(), imported, str(self.build.seed),
                                  self.build.mesh):
                was = [(j, pairs[j][1], new) for j, new in mv]
                for j, old, new in was:
                    put(j, old, new)
                if self.LOCAL and len(others) == n_others and \
                        cuts_nothing_new(sh.surface, sh.reachable, self.spec, others,
                                         [self.decor[i] for i in mine], placed_new(), sh.mesh,
                                         sh.seed_face, sh.agent):
                    moved.update(id(new) for _j, _old, new in was)
                    return others[:at] + placed_new() + others[at:], []
                got = judge()
                names = {f"view_{j:04d}" for j, _old, _new in was}
                if not any(names & set(c.subjects) for c in got[1]):
                    moved.update(id(new) for _j, _old, new in was)
                    return got
                for j, old, new in was:
                    put(j, new, old)
            return None

        dropped = 0
        moved: set = set()                  # the Props moved (by id): each is moved once
        verdict = None
        while pairs:
            placed, cuts = verdict if verdict is not None else judge()
            verdict = None
            if not cuts:
                break
            order = {q.name: i for i, q in enumerate(placed)}
            i = max(order[n] for n in cuts[0].subjects if n in order)
            if placed[i].name.startswith("view_"):
                n = int(placed[i].name[5:])
                if id(pairs[n][1]) not in moved:
                    verdict = move(n)
                    if verdict is not None:
                        continue
                _f, p = pairs.pop(n)
                del d.props[next(j for j, q in enumerate(d.props) if q is p)]
                d.drops.append(Drop(p.step, p.line, p.key, f"{CUT_FLOOR}: {cuts[0].detail}"[:200], p.poi))
                dropped += 1
            else:
                others.remove(placed[i])
                at -= i < at
        return dropped


def view_room(build: Build, room_id: str, *, eq_path: Optional[Path], control: Optional[str] = None,
              extra_layers: Optional[Sequence[str]] = None, room_seed: Optional[int] = None,
              rules_dir: Optional[Path] = None, catalogue: Optional[Catalogue] = None,
              preview_any_use: bool = False) -> Tuple[bytes, dict]:
    """One room of a build drawn alone (S-57-Req-1, S-59-Req-2): the room view's one redraw,
    for the Server's route and ``scripts/decor_room.py``.

    The room is dressed as the build dressed it: its Decor level (``control`` overrides), zone
    decor seed, layers (``extra_layers`` adds to the theme's and race's, on every District's
    theme, as a build asking for them would), each District's layers, the room's own decor
    seed (``room_seed`` overrides: a reroll) and the built walls. As built (no override that
    changes the draw) it reads the build's cut drops from its sidecar (:func:`built_cuts`), so
    it stays quick; every other draw runs the build's floor-cut check (:class:`CutCheck`). A
    Site's Structures are drawn standing (:func:`redraw`). Raises ``NoRoom`` and
    ``RuleSetError`` as :func:`decorate_room` does."""
    from ai import schema
    from generators.decor.rules import layers_for

    rdir = Path(rules_dir) if rules_dir is not None else schema.RULES_DECOR_DIR
    control = control or build.control
    if extra_layers is None:
        layers, districts = build.layers, build.districts
    else:
        extra = tuple(extra_layers)
        layers = layers_for(build.theme, build.race, extra, rdir)
        districts = [dict(d, layers=list(layers_for(d.get("theme") or "", build.race, extra, rdir)))
                     for d in build.districts]
    as_built = (room_seed is None and control == build.control and tuple(layers) == tuple(build.layers)
                and not preview_any_use)
    judge = build.cut_check() if (not as_built and eq_path is not None) else None
    glb, report = decorate_room(build.contexts, room_id, seed=build.seed, control=control, layers=layers,
                                eq_path=eq_path, mesh=build.mesh if eq_path is not None else None,
                                rules_dir=rdir, catalogue=catalogue, preview_any_use=preview_any_use,
                                room_seed=room_seed, room_seeds=build.room_seeds, districts=districts,
                                judge=judge)
    ctx = next(c for c in build.contexts if c.id == room_id)
    record = room_record(build.side(), room_id) if as_built and eq_path is not None else None
    # A Prop the build moved off a spot that cut floor stands where the build kept it (S-109-Req-2).
    moves = built_moves(report["props"], record) if record is not None else []
    if moves:
        props = list(report["props"])
        for i, q in moves:
            props[i] = dict(props[i], **{k: q[k] for k in ("x", "y", "z", "yaw", "blocks") if k in q})
        report = dict(report, props=props)
    cut = built_cuts(report["props"], record) if record is not None else []
    if cut or moves or ctx.source == "site":
        glb, report = redraw(ctx, report, cut, eq_path)
    return glb, report


__all__ = ["Build", "CATEGORY_RGB", "CutCheck", "SITE_STRUCTURE_HEIGHT", "built_cuts", "built_keys", "built_moves", "preload",
           "redraw", "room_record",
           "view_room", "Meshes", "NoRoom", "any_use", "decorate_room", "district_rules", "district_spill", "eq_path_of", "glb_bytes",
           "load_build", "meshes_for", "prop_part", "prop_parts", "room_parts", "shipped_catalogue", "wall_mesh", "write_glb", "zone_theme_race"]
