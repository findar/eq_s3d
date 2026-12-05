r"""Measure how stock zones build ladders (ladders step 240, task 1).

**Which models are ladders.** The client marks them two ways, both read here:

- ``.s3d`` (Classic-PoP): a WLD actor (fragment 0x14) whose callback is
  ``LADDERCALLBACK`` instead of the usual ``SPRITECALLBACK``. The RoF2 client's
  ``EQGraphicsDX9.dll`` names that callback beside ``TREECALLBACK`` and
  ``SPRITECALLBACK2``, and the server's animation list has ``Ladder Climb``
  (``ladderclimb``). An actor named like a ladder with a sprite callback (Guk's
  ``GUKLADDER700``, the Bazaar's ``BZLADDER400``) is a model of a ladder, not one
  to climb: it is listed apart (``marker: name``).
- ``.eqg`` (GoD on): a model has no callback, so the name is the mark: the same
  dll names ``OBJ_LADDER`` and ``LADDER``. Every placed model whose file name
  holds ``LADDER`` is kept (``marker: obj_ladder`` when it starts ``OBJ_LADDER``,
  ``name`` otherwise; which of the two the client tests is not known from the files).

**Where they are.** ``.s3d``: every 0x15 instance in ``objects.wld`` of such an actor,
its mesh from ``<zone>_obj.s3d`` or the global ``gequip*.s3d``, at its x, y, z, yaw
(512ths of a turn, counter-clockwise, ``prop_catalogue``'s reading), pitch, roll and
scale. ``.eqg``: the binary ZON's objects (the archive's ``.zon`` or the loose
``<zone>.zon``, ``analyzer.footprints.world_triangles``) and the ``EQTZ`` zones'
placeables and ``.tog`` groups (``core.terrain_dat``).

**Per ladder:**

- **model**: its height (z extent), width (the longer plan side) and depth, all
  after scale; the share of its faces the client collides with (WLD flag 0x10 /
  TER flag 0x01 not set), and its **slab**: faces drawn with an invisible material
  (``INVISIBLE``: alpha, transp, invsbl, no_texture), their count and steepest slope.
- **column**: the zone's collision around it (``.s3d``: the zone mesh; ``.eqg``:
  the ``.ter`` or ``EQTZ`` terrain and every other placed model's collidable
  faces, the ladder's own faces taken out): every collidable face whose plan box
  meets the ladder's plan box grown by ``PAD`` (a player's width), from
  ``REACH`` under its foot to ``REACH`` over its top. Their area by slope band
  (flat under ``FLAT_DEG``, walkable to the walk gate's ``walkable_slope_deg``,
  steep to ``WALL_DEG``, wall), and **sloped cover**: the share of the rise that
  the z spans of the sloped faces (flat to wall, exclusive) cover.
- **floors**: walkable up-facing faces sampled every ``STEP`` u over the column;
  the **foot** is the highest at or under the ladder's foot plus a step-up, the
  **head** the highest at or under its top plus ``OVER`` and at least
  ``MIN_RISE`` over the foot. **rise** = head - foot; **overshoot** = ladder top -
  head (how far the rails stand over the floor they reach); **head reach**: the
  plan distance from the ladder's middle to the nearest head-floor sample.
- **walk gap**: the largest climb between walkable heights in the column from the
  foot to the head (the heights sorted). Within the gate's ``max_step_up`` the
  column is walkable without climbing (a hidden ramp or steps); more, and only the
  ladder carries the player.
- **server**: the EQEmu server's ``maps/base/<zone>.map`` (read only) seen the same
  way (its main mesh, turned into the zone's frame by the plan box that matches),
  whether its placeables hold the ladder (and the model's per-poly ``vis`` bytes),
  and ``maps/nav/<zone>.nav``'s off-mesh links whose ends lie within ``NAV_R`` u
  of the ladder and climb at least half its rise.

What it misses: an ``.s3d`` zone's other placed objects are not in its column
(only the zone mesh); a ladder whose model the archives lack is counted, not
measured; a ladder tilted by pitch or roll is boxed in plan as placed.

Usage::

    python scripts/ladder_survey.py --eq-path F:\everquest_rof2
    python scripts/ladder_survey.py --eq-path F:\everquest_rof2 --zones qeynos,guktop --list 20
    python scripts/ladder_survey.py --eq-path F:\everquest_rof2 --json %TEMP%\ladders.json
"""

from __future__ import annotations

import argparse
import json
import math
import re
import struct
import sys
import zlib
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from analyzer.traverse import AgentModel  # noqa: E402
from core.pfs import PfsArchive  # noqa: E402
from core.ter import FLAG_PASSABLE, TerFile  # noqa: E402
from core.wld import _decode_string_hash, _parse_mesh  # noqa: E402

#: A model or actor named like a ladder.
LADDER_NAME = re.compile(r"LADDER", re.I)
#: The WLD actor callback the client climbs.
CLIMB_CALLBACK = "LADDERCALLBACK"
#: An invisible material (its name or texture): the slab a ladder model carries.
INVISIBLE = re.compile(r"alpha|transp|invsbl|invis|no_texture", re.I)
WLD_PASSABLE = 0x10

_AGENT = AgentModel()
WALK_DEG = _AGENT.walkable_slope_deg      # 40 deg: the walk gate's slope cap
STEP_UP = _AGENT.max_step_up              # 3 u: the walk gate's step-up
FLAT_DEG = 5.0        # a face this near level is flat
WALL_DEG = 85.0       # a face this near upright is a wall
PAD = 3.0             # the column around the ladder in plan: a player's width (u)
REACH = 4.0           # the column under the foot and over the top (u)
OVER = 6.0            # the head floor may lie this far over the ladder's top (u)
MIN_RISE = 4.0        # the head floor is at least this over the foot (u)
STEP = 0.5            # floor sampling over the column (u)
NAV_R = 10.0          # an off-mesh link end this near the ladder in plan is its (u)
SLOPE_BANDS = ("flat", "walk", "steep", "wall")


# ---------------------------------------------------------------------------
# Ladders
# ---------------------------------------------------------------------------

@dataclass
class Ladder:
    zone: str
    fmt: str                     # "s3d" or "eqg"
    model: str
    marker: str                  # "callback", "obj_ladder" or "name"
    x: float
    y: float
    z: float
    yaw: float                   # degrees
    scale: float
    verts: Optional[np.ndarray] = field(default=None, repr=False)   # world (N, 3)
    local: Optional[np.ndarray] = field(default=None, repr=False)   # model space, scaled
    lean: float = 0.0            # the model's up axis from upright, as placed (deg)
    faces: Optional[np.ndarray] = field(default=None, repr=False)
    solid: Optional[np.ndarray] = field(default=None, repr=False)    # per face
    slab: Optional[np.ndarray] = field(default=None, repr=False)     # per face: invisible


def is_ladder_name(name: str) -> bool:
    return bool(LADDER_NAME.search(name or ""))


def eqg_marker(name: str) -> str:
    return "obj_ladder" if re.match(r"OBJ_LADDER", name, re.I) else "name"


def _frags(data: bytes):
    """(fragment id, payload offset (at its name ref), size, strings) per fragment."""
    _m, _v, count, _b, _u, hs, _u2 = struct.unpack_from("<7I", data, 0)
    strings = _decode_string_hash(data[28:28 + hs])
    pos = 28 + hs
    for _ in range(count):
        if pos + 8 > len(data):
            return
        size, fid = struct.unpack_from("<II", data, pos)
        yield fid, pos + 8, size, strings
        pos += 8 + size


def _name(strings: bytes, ref: int) -> str:
    if ref >= 0:
        return ""
    return strings[-ref:strings.find(b"\0", -ref)].decode("latin1")


def wld_actors(data: bytes) -> Dict[str, dict]:
    """Every 0x14 actor named like a ladder or calling ``LADDERCALLBACK``:
    NAME (``_ACTORDEF`` dropped) -> {callback, verts, faces, passable, material}. The
    actor's fragment refs lead (0x2D) to its 0x36 mesh."""
    (version,) = struct.unpack_from("<I", data, 4)
    frags = list(_frags(data))
    out = {}
    for fid, b, size, s in frags:
        if fid != 0x14:
            continue
        name = _name(s, struct.unpack_from("<i", data, b)[0])
        flags, cb, nact, nref, _bounds = struct.unpack_from("<IiIIi", data, b + 4)
        callback = _name(s, cb)
        if not (is_ladder_name(name) or callback == CLIMB_CALLBACK):
            continue
        p = b + 24
        if flags & 1:
            p += 4
        if flags & 2:
            p += 28
        for _ in range(nact):
            lods, _u = struct.unpack_from("<II", data, p)
            p += 8 + 4 * lods
        mesh = None
        for r in struct.unpack_from(f"<{nref}i", data, p):
            if not 0 < r <= len(frags) or frags[r - 1][0] != 0x2D:
                continue
            (mr,) = struct.unpack_from("<i", data, frags[r - 1][1] + 4)
            if 0 < mr <= len(frags) and frags[mr - 1][0] == 0x36:
                _f, mb, ms, _s = frags[mr - 1]
                mesh = _parse_mesh(data, mb, mb + ms, version == 0x00015500)
                break
        if mesh is None or not mesh.polygons:
            continue
        v = np.asarray(mesh.vertices, float)
        pol = np.asarray(mesh.polygons, np.int64)
        ok = (pol[:, :3] < len(v)).all(1)
        out[name.upper().replace("_ACTORDEF", "")] = dict(
            callback=callback, verts=v, faces=pol[ok, :3],
            passable=(pol[ok, 3] & WLD_PASSABLE) != 0, slab=np.zeros(int(ok.sum()), bool))
    return out


def _wld(eq_path: Path, archive: str, member: str) -> Optional[bytes]:
    p = eq_path / archive
    if not p.exists():
        return None
    try:
        return PfsArchive.from_file(p).get(member)
    except Exception:
        return None


def s3d_actor_index(eq_path: Path, zone: str) -> Dict[str, dict]:
    """The zone's ladder actors: its own ``<zone>_obj.s3d`` first, then ``gequip*.s3d``."""
    out: Dict[str, dict] = {}
    for g in sorted(eq_path.glob("gequip*.s3d"), reverse=True):
        data = _wld(eq_path, g.name, g.stem + ".wld")
        if data:
            out.update(wld_actors(data))
    data = _wld(eq_path, f"{zone}_obj.s3d", f"{zone}_obj.wld")
    if data:
        out.update(wld_actors(data))
    return out


def _rot(yaw: float, pitch: float = 0.0, roll: float = 0.0) -> np.ndarray:
    """Yaw about Z after pitch about Y after roll about X (radians)."""
    from analyzer.footprints import _rotation
    return _rotation(yaw, pitch, roll)


def s3d_ladders(eq_path: Path, zone: str) -> List[Ladder]:
    data = _wld(eq_path, f"{zone}.s3d", "objects.wld")
    if not data:
        return []
    actors = s3d_actor_index(eq_path, zone)
    out = []
    for fid, b, _size, s in _frags(data):
        if fid != 0x15:
            continue
        _n, obj, _flags, _ref = struct.unpack_from("<iiIi", data, b)
        name = _name(s, obj).upper().replace("_ACTORDEF", "")
        a = actors.get(name)
        if a is None and not is_ladder_name(name):
            continue
        x, y, z, r0, r1, r2, _s0, scale = struct.unpack_from("<8f", data, b + 16)
        marker = "callback" if a is not None and a["callback"] == CLIMB_CALLBACK else "name"
        yaw = r0 * 360.0 / 512.0
        lad = Ladder(zone, "s3d", name, marker, x, y, z, yaw, scale)
        if a is not None:
            # the second turn tilts about the model's y, negated: the server's azone
            # writes it so (guktop's LADDER14 at r1 = 474 is placed at ry = +26.7 deg)
            rot = _rot(math.radians(yaw), -math.radians(r1 * 360.0 / 512.0),
                       math.radians(r2 * 360.0 / 512.0))
            _place(lad, a["verts"], rot, scale)
            lad.faces, lad.solid, lad.slab = a["faces"], ~a["passable"], a["slab"]
        out.append(lad)
    return out


def _place(lad: Ladder, verts: np.ndarray, rot: np.ndarray, scale: float) -> None:
    lad.local = verts * scale
    lad.verts = lad.local @ rot.T + np.array([lad.x, lad.y, lad.z])
    lad.lean = float(np.degrees(np.arccos(np.clip(rot[2, 2], -1, 1))))


def _ter_mesh(t: TerFile):
    v = np.array([(q.x, q.y, q.z) for q in t.vertices], float).reshape(-1, 3)
    f = np.array([(q.v1, q.v2, q.v3) for q in t.polygons], np.int64).reshape(-1, 3)
    fl = np.array([q.flags for q in t.polygons], np.int64)
    mats = {m.index: m for m in t.materials}

    def invisible(k):
        m = mats.get(k)
        if m is None:
            return False
        return bool(INVISIBLE.search(m.name) or any(INVISIBLE.search(p.value_s or "")
                                                     for p in m.properties))
    slab = np.array([invisible(q.material) for q in t.polygons], bool)
    return v, f, (fl & FLAG_PASSABLE) == 0, slab


def eqg_ladders(eq_path: Path, zone: str) -> List[Ladder]:
    """The ladders a ``.eqg`` zone places: its binary ZON's objects, or its ``EQTZ``
    placeables and groups."""
    import stair_survey as ss
    from stair_well_survey import _zon
    from analyzer.footprints import _rotation
    try:
        arc = PfsArchive.from_file(eq_path / f"{zone}.eqg")
    except Exception:
        return []
    names = {f.name.lower(): f.name for f in arc.files}
    cache: Dict[str, Optional[tuple]] = {}

    def model(fname: str):
        key = fname.lower()
        for k in (key, key + ".mod"):
            if k in names:
                key = k
                break
        if key not in cache:
            try:
                cache[key] = _ter_mesh(TerFile.from_bytes(arc.get(names[key]), key)) \
                    if key in names else None
            except ValueError:
                cache[key] = None
        return cache[key]

    out = []
    text = ss.eqtz_zon(arc)
    if text is not None:
        from core.terrain_dat import EqtzZone

        def get(n):
            return arc.get(names[n.lower()]) if n.lower() in names else None
        ez = EqtzZone.from_archive(text, get)
        for p in ez.placements():
            if not is_ladder_name(p.model):
                continue
            pos = p.transform(np.zeros((1, 3)))[0]
            lad = Ladder(zone, "eqg", p.model.upper(), eqg_marker(p.model), float(pos[0]),
                         float(pos[1]), float(pos[2]), float(p.rot[2]), float(p.scale[0]))
            m = model(p.model)
            if m is not None:
                lad.verts = p.transform(m[0])
                lad.local = m[0] * np.asarray(p.scale)
                up = p.transform(np.array([[0.0, 0.0, 0.0], [0.0, 0.0, 1.0]]))
                d = (up[1] - up[0]) / max(np.linalg.norm(up[1] - up[0]), 1e-12)
                lad.lean = float(np.degrees(np.arccos(np.clip(d[2], -1, 1))))
                lad.faces, lad.solid, lad.slab = m[1], m[2], m[3]
            out.append(lad)
        return out
    zon = _zon(eq_path, zone, arc)
    if zon is None:
        return []
    for o in zon.objects:
        fname = zon.models[o.model_id] if 0 <= o.model_id < len(zon.models) else ""
        if not is_ladder_name(fname) or fname.lower().endswith(".ter"):
            continue
        stem = re.sub(r"\.mod$", "", fname, flags=re.I)
        lad = Ladder(zone, "eqg", stem.upper(), eqg_marker(stem), o.x, o.y, o.z,
                     math.degrees(o.yaw), o.scale)
        m = model(fname)
        if m is not None:
            _place(lad, m[0], _rotation(o.yaw, o.pitch, o.roll), o.scale)
            lad.faces, lad.solid, lad.slab = m[1], m[2], m[3]
        out.append(lad)
    return out


# ---------------------------------------------------------------------------
# The model and its column
# ---------------------------------------------------------------------------

def _slopes(tri: np.ndarray, up_sign: float = 1.0):
    """Per triangle: slope (deg, from the up side), area, does it face up."""
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    norm = np.maximum(np.linalg.norm(n, axis=1), 1e-12)
    nz = up_sign * n[:, 2] / norm
    return np.degrees(np.arccos(np.clip(np.abs(nz), 0, 1))), 0.5 * norm, nz > 0


def model_measure(lad: Ladder) -> dict:
    v = lad.verts
    lo, hi = v.min(0), v.max(0)
    ext = lad.local.max(0) - lad.local.min(0)      # the model's own sides, scaled
    tri = v[lad.faces]
    slope, area, _up = _slopes(tri)
    slab = lad.slab
    return {"height": float(hi[2] - lo[2]), "length": float(ext[2]),
            "width": float(ext[:2].max()), "depth": float(ext[:2].min()), "lean": lad.lean,
            "foot_z": float(lo[2]), "top_z": float(hi[2]),
            "solid_share": float(area[lad.solid].sum() / max(area.sum(), 1e-9)),
            "slab_faces": int(slab.sum()),
            "slab_solid": int((slab & lad.solid).sum()),
            "slab_min_slope": float(slope[slab].min()) if slab.any() else None,
            "slab_max_slope": float(slope[slab].max()) if slab.any() else None}


def _band(slope: np.ndarray) -> np.ndarray:
    return np.select([slope < FLAT_DEG, slope <= WALK_DEG, slope < WALL_DEG], [0, 1, 2], 3)


def _cover(spans: List[Tuple[float, float]], lo: float, hi: float) -> float:
    """The length of [lo, hi] the union of ``spans`` covers."""
    tot, cur = 0.0, lo
    for a, b in sorted(spans):
        a, b = max(a, cur), min(b, hi)
        if b > a:
            tot += b - a
            cur = b
    return tot


def _plan_samples(lo: np.ndarray, hi: np.ndarray, step: float = STEP) -> np.ndarray:
    xs = np.arange(lo[0], hi[0] + 1e-9, step)
    ys = np.arange(lo[1], hi[1] + 1e-9, step)
    gx, gy = np.meshgrid(xs, ys, indexing="ij")
    return np.stack([gx.ravel(), gy.ravel()], 1)


def _heights(tri: np.ndarray, pts: np.ndarray) -> List[Tuple[int, float]]:
    """(sample index, z) for every sample inside a triangle's plan."""
    out = []
    for t in tri:
        (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = t
        d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(d) < 1e-9:
            continue
        a = ((y1 - y2) * (pts[:, 0] - x2) + (x2 - x1) * (pts[:, 1] - y2)) / d
        b = ((y2 - y0) * (pts[:, 0] - x2) + (x0 - x2) * (pts[:, 1] - y2)) / d
        c = 1 - a - b
        inside = np.where((a >= -1e-6) & (b >= -1e-6) & (c >= -1e-6))[0]
        for i in inside:
            out.append((int(i), float(a[i] * z0 + b[i] * z1 + c[i] * z2)))
    return out


def column_measure(tri: np.ndarray, up_sign: float, foot: float, top: float,
                   plan_lo: np.ndarray, plan_hi: np.ndarray,
                   centre: Optional[np.ndarray] = None) -> dict:
    """The collision around a ladder: ``tri`` (T, 3, 3) collidable world triangles
    (floors face up when ``up_sign`` is 1, down when -1), the ladder's foot and top
    heights and its plan box. See the module doc."""
    lo = np.asarray(plan_lo, float) - PAD
    hi = np.asarray(plan_hi, float) + PAD
    if centre is None:
        centre = (np.asarray(plan_lo, float) + np.asarray(plan_hi, float)) / 2
    tmin, tmax = tri.min(1), tri.max(1)
    keep = ((tmax[:, 0] >= lo[0]) & (tmin[:, 0] <= hi[0]) & (tmax[:, 1] >= lo[1])
            & (tmin[:, 1] <= hi[1]) & (tmax[:, 2] >= foot - REACH) & (tmin[:, 2] <= top + REACH))
    t = tri[keep]
    out = {"faces": int(len(t))}
    slope, area, up = _slopes(t, up_sign) if len(t) else (np.zeros(0),) * 3
    band = _band(slope) if len(t) else np.zeros(0, int)
    tot = max(float(area.sum()) if len(t) else 0.0, 1e-9)
    out["area"] = {b: float(area[band == k].sum() / tot) if len(t) else 0.0
                   for k, b in enumerate(SLOPE_BANDS)}
    walk = (band <= 1) & up if len(t) else np.zeros(0, bool)
    pts = _plan_samples(lo, hi)
    hs = _heights(t[walk], pts) if walk.any() else []
    zs = np.array([z for _i, z in hs]) if hs else np.zeros(0)
    under = zs[zs <= foot + STEP_UP]
    out["foot"] = float(under.max()) if len(under) else None
    base = out["foot"] if out["foot"] is not None else foot
    head = zs[(zs <= top + OVER) & (zs >= base + MIN_RISE)]
    out["head"] = float(head.max()) if len(head) else None
    out["rise"] = (out["head"] - out["foot"]) if out["head"] is not None and \
        out["foot"] is not None else None
    out["overshoot"] = (top - out["head"]) if out["head"] is not None else None
    if out["head"] is not None:
        at = np.array([i for i, z in hs if abs(z - out["head"]) <= 0.5])
        out["head_reach"] = float(np.linalg.norm(pts[at] - centre, axis=1).min())
    else:
        out["head_reach"] = None
    # the walk gap: the largest climb between walkable heights, foot to head
    a = out["foot"] if out["foot"] is not None else foot
    b = out["head"] if out["head"] is not None else top
    lv = np.unique(np.round(np.concatenate([[a, b], zs[(zs >= a) & (zs <= b)]]), 2))
    out["walk_gap"] = float(np.diff(lv).max()) if len(lv) > 1 else 0.0
    sloped = (band == 1) | (band == 2)
    spans = [(float(x.min()), float(x.max())) for x in t[sloped][:, :, 2]] if len(t) else []
    out["sloped_cover"] = _cover(spans, a, b) / (b - a) if b > a else 0.0
    out["steep_slopes"] = [float(s) for s in np.sort(slope[(band == 2)])][:40] if len(t) else []
    return out


# ---------------------------------------------------------------------------
# The zone's collision
# ---------------------------------------------------------------------------

def zone_collision(eq_path: Path, zone: str, fmt: str):
    """(triangles (T, 3, 3) collidable, up sign) for the zone's column measures."""
    import stair_survey as ss
    if fmt == "s3d":
        z = ss.load_s3d(eq_path, zone)
    else:
        from stair_well_survey import load_eqg_placed
        z = load_eqg_placed(eq_path, zone)[0]
    tri = z.verts[z.faces[~z.passable]]
    return tri, (1.0 if z.floors_up else -1.0)


def _without(tri: np.ndarray, own: np.ndarray, tol: float = 0.05) -> np.ndarray:
    """``tri`` less every triangle whose centroid matches one of ``own``'s."""
    if not len(own) or not len(tri):
        return tri
    from scipy.spatial import cKDTree
    d, _ = cKDTree(own.mean(1)).query(tri.mean(1), distance_upper_bound=tol)
    return tri[~np.isfinite(d)]


# ---------------------------------------------------------------------------
# The EQEmu server's map and navmesh
# ---------------------------------------------------------------------------

@dataclass
class ServerMap:
    tri: np.ndarray                         # main mesh, server frame
    models: Dict[str, np.ndarray]           # name -> per-poly vis bytes
    placeables: List[Tuple[str, np.ndarray]]


def read_map(path: Path) -> Optional[ServerMap]:
    """An EQEmu ``.map`` (version 2, zlib): its collidable main mesh, its models'
    per-polygon ``vis`` bytes and its placeables (name, 9 floats). Version 1 maps
    are not read."""
    if not path.exists():
        return None
    d = path.read_bytes()
    ver, dsz, _bsz = struct.unpack_from("<III", d, 0)
    if ver != 0x02000000:
        return None
    buf = zlib.decompress(d[12:12 + dsz])
    vc, ic, nvc, nic, mc, pc, _pg, _tc, _q = struct.unpack_from("<9I", buf, 0)
    o = 40
    v = np.frombuffer(buf, "<f4", vc * 3, o).reshape(-1, 3).astype(float)
    o += vc * 12
    idx = np.frombuffer(buf, "<u4", ic, o).reshape(-1, 3)
    o += ic * 4 + nvc * 12 + nic * 4

    def cstr(o):
        e = buf.index(b"\0", o)
        return buf[o:e].decode("latin1"), e + 1
    models = {}
    for _ in range(mc):
        name, o = cstr(o)
        mv, mp = struct.unpack_from("<II", buf, o)
        o += 8 + mv * 12
        rec = np.frombuffer(buf, np.dtype([("v", "<u4", 3), ("vis", "u1")]), mp, o)
        o += mp * 13
        models[name.upper()] = rec["vis"].copy()
    plac = []
    for _ in range(pc):
        name, o = cstr(o)
        plac.append((name.upper(), np.array(struct.unpack_from("<9f", buf, o))))
        o += 36
    return ServerMap(v[idx], models, plac)


def map_swap(sm: ServerMap, zone_tri: np.ndarray) -> bool:
    """Is the server's main mesh the zone's with x and y swapped? The plan box that
    matches the zone's best says."""
    a_lo, a_hi = zone_tri.reshape(-1, 3).min(0), zone_tri.reshape(-1, 3).max(0)
    b = sm.tri.reshape(-1, 3)
    b_lo, b_hi = b.min(0), b.max(0)
    same = np.abs(a_lo[:2] - b_lo[:2]).sum() + np.abs(a_hi[:2] - b_hi[:2]).sum()
    swap = np.abs(a_lo[:2] - b_lo[1::-1]).sum() + np.abs(a_hi[:2] - b_hi[1::-1]).sum()
    return bool(swap < same)


def nav_links(path: Path) -> np.ndarray:
    """Every off-mesh link in an EQEmu ``.nav`` (version 2, zlib Detour tiles), as
    (L, 2, 3) ends in the server frame (Detour's y is up: x, z, y)."""
    if not path.exists():
        return np.zeros((0, 2, 3))
    d = path.read_bytes()
    buf = zlib.decompress(d[21:])
    out, pos = [], 0
    while True:
        i = buf.find(b"VAND", pos)
        if i < 0:
            break
        hdr = struct.unpack_from("<15i", buf, i)
        if hdr[1] == 7 and hdr[13] > 0:
            end = i + struct.unpack_from("<i", buf, i - 4)[0]
            for k in range(hdr[13]):
                p = struct.unpack_from("<6f", buf, end - (hdr[13] - k) * 36)
                out.append([[p[0], p[2], p[1]], [p[3], p[5], p[4]]])
        pos = i + 4
    return np.array(out, float).reshape(-1, 2, 3)


# ---------------------------------------------------------------------------
# Survey
# ---------------------------------------------------------------------------

def _era(zone: str, fmt: str) -> str:
    if fmt == "eqg":
        return "god+"
    from prop_catalogue import ZONE_ERA
    return ZONE_ERA.get(zone, "later")


def survey_zone(eq_path: Path, zone: str, fmt: str, maps: Optional[Path] = None) -> List[dict]:
    lads = s3d_ladders(eq_path, zone) if fmt == "s3d" else eqg_ladders(eq_path, zone)
    if not lads:
        return []
    tri, up = zone_collision(eq_path, zone, fmt)
    sm = read_map(maps / "base" / f"{zone}.map") if maps else None
    swap = map_swap(sm, tri) if sm is not None and len(sm.tri) else False
    stri = (sm.tri[:, :, [1, 0, 2]] if swap else sm.tri) if sm is not None else None
    links = nav_links(maps / "nav" / f"{zone}.nav") if maps else np.zeros((0, 2, 3))
    if swap and len(links):
        links = links[:, :, [1, 0, 2]]
    era = _era(zone, fmt)
    rows = []
    for lad in lads:
        row = {"zone": zone, "fmt": fmt, "era": era, "model": lad.model, "marker": lad.marker,
               "x": lad.x, "y": lad.y, "z": lad.z, "yaw": lad.yaw, "scale": lad.scale}
        if lad.verts is None:
            row["missing"] = True
            rows.append(row)
            continue
        m = model_measure(lad)
        row.update(m)
        own = lad.verts[lad.faces]
        plan_lo, plan_hi = lad.verts[:, :2].min(0), lad.verts[:, :2].max(0)
        centre = (plan_lo + plan_hi) / 2
        col = _without(tri, own[lad.solid])
        row["column"] = column_measure(col, up, m["foot_z"], m["top_z"], plan_lo, plan_hi, centre)
        if stri is not None:
            row["server"] = column_measure(stri, 1.0 if _map_up(stri) else -1.0, m["foot_z"],
                                           m["top_z"], plan_lo, plan_hi, centre)
            key = lad.model.upper()
            vis = next((v for k, v in sm.models.items() if k.replace("_DMSPRITEDEF", "")
                        .replace(".MOD", "") == key), None)
            row["server"]["model_in_map"] = vis is not None
            row["server"]["model_vis_share"] = float(vis.mean()) if vis is not None and len(vis) \
                else None
        if len(links):
            rise = (row["column"]["rise"] or m["height"])
            near = (np.linalg.norm(links[:, :, :2] - centre, axis=2).min(1) <= NAV_R)
            climb = np.abs(links[:, 1, 2] - links[:, 0, 2]) >= rise / 2
            row["nav_links"] = int((near & climb).sum())
            row["nav_links_near"] = int(near.sum())
        else:
            row["nav_links"] = row["nav_links_near"] = 0
        rows.append(row)
    return rows


def _map_up(tri: np.ndarray) -> bool:
    """Do the server map's floors face up (their larger flat area)?"""
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    a = np.linalg.norm(n, axis=1)
    nz = n[:, 2] / np.maximum(a, 1e-12)
    return a[nz > 0.64].sum() >= a[nz < -0.64].sum()


#: Archives that are not a zone's own (models, characters, lights, globals).
NOT_ZONES = re.compile(r"_(obj|chr|lit|amb|assets|2_obj)\d*$|^(gequip|global|sky|lgequip)", re.I)


def candidates(eq_path: Path) -> List[Tuple[str, str]]:
    """(zone, fmt) for every zone archive; :func:`_has_ladder` then keeps the ones whose
    placements name a ladder."""
    out = [(p.stem, "s3d") for p in sorted(eq_path.glob("*.s3d")) if not NOT_ZONES.search(p.stem)]
    out += [(p.stem, "eqg") for p in sorted(eq_path.glob("*.eqg")) if not NOT_ZONES.search(p.stem)]
    return out


def _has_ladder(eq_path: Path, zone: str, fmt: str) -> bool:
    try:
        arc = PfsArchive.from_file(eq_path / f"{zone}.{fmt}")
    except Exception:
        return False
    if fmt == "s3d":
        d = arc.get("objects.wld")
        if not d:
            return False
        hs = struct.unpack_from("<I", d, 20)[0]
        return b"LADDER" in _decode_string_hash(d[28:28 + hs]).upper()
    blobs = [arc.get(f.name) for f in arc.files
             if f.name.lower().endswith((".zon", ".dat", ".tog"))]
    loose = eq_path / f"{zone}.zon"
    if loose.exists():
        blobs.append(loose.read_bytes())
    return any(b and b"LADDER" in b.upper() for b in blobs)


def _job(args):
    eq_path, zone, fmt, maps = args
    if not _has_ladder(eq_path, zone, fmt):
        return zone, fmt, [], None
    try:
        return zone, fmt, survey_zone(eq_path, zone, fmt, maps), None
    except Exception as e:      # a zone a reader can't open: named, not fatal
        return zone, fmt, [], f"{type(e).__name__}: {e}"


def _q(v, qs=(10, 50, 90), fmt="{:.1f}") -> str:
    v = np.asarray([x for x in v if x is not None], float)
    if not len(v):
        return "-"
    return " / ".join(fmt.format(x) for x in np.percentile(v, qs)) + f"  (n={len(v)})"


def summary(rows: List[dict]) -> dict:
    """The counts and bands the commit and design.md quote."""
    climb = [r for r in rows if r["marker"] != "name" or r["fmt"] == "eqg"]
    measured = [r for r in climb if not r.get("missing")]
    col = [r["column"] for r in measured]
    out = {
        "placed": len(rows),
        "by_marker": dict(Counter(r["marker"] for r in rows)),
        "by_fmt": dict(Counter(r["fmt"] for r in rows)),
        "by_era": dict(Counter(r["era"] for r in climb)),
        "zones": len({r["zone"] for r in climb}),
        "models": dict(Counter(r["model"] for r in climb).most_common()),
        "missing": sum(1 for r in climb if r.get("missing")),
        "measured": len(measured),
        "height": _q([r["height"] for r in measured]),
        "length": _q([r["length"] for r in measured]),
        "lean": _q([r["lean"] for r in measured]),
        "leaning": sum(1 for r in measured if r["lean"] >= 5.0),
        "width": _q([r["width"] for r in measured]),
        "depth": _q([r["depth"] for r in measured]),
        "rise": _q([c["rise"] for c in col]),
        "overshoot": _q([c["overshoot"] for c in col]),
        "head_reach": _q([c["head_reach"] for c in col]),
        "walk_gap": _q([c["walk_gap"] for c in col]),
        "walkable_without": sum(1 for c in col if c["walk_gap"] <= STEP_UP),
        "sloped_cover": _q([c["sloped_cover"] for c in col], fmt="{:.2f}"),
        "steep_area": _q([c["area"]["steep"] for c in col], fmt="{:.2f}"),
        "solid_share": {f: _q([r["solid_share"] for r in measured if r["fmt"] == f], fmt="{:.2f}")
                        for f in ("s3d", "eqg")},
        "slab": {f: sum(1 for r in measured if r["fmt"] == f and r["slab_faces"])
                 for f in ("s3d", "eqg")},
        "server_walk_gap": _q([r["server"]["walk_gap"] for r in measured if "server" in r]),
        "server_model_in_map": sum(1 for r in measured if r.get("server", {}).get("model_in_map")),
        "server_measured": sum(1 for r in measured if "server" in r),
        "nav_links": sum(1 for r in measured if r.get("nav_links")),
    }
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--eq-path", type=Path, default=Path(r"F:\everquest_rof2"))
    ap.add_argument("--maps", type=Path, default=Path(r"F:\emu\server\maps"),
                    help="the EQEmu server's maps folder (read only); '' to skip")
    ap.add_argument("--zones", default="", help="comma list (default: every zone)")
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--list", type=int, default=0, help="print this many ladders")
    ap.add_argument("--json", type=Path)
    a = ap.parse_args(argv)
    maps = a.maps if str(a.maps) not in ("", ".") and a.maps.exists() else None
    todo = candidates(a.eq_path)
    if a.zones:
        want = set(a.zones.split(","))
        todo = [t for t in todo if t[0] in want]
    rows, errors = [], {}
    with ProcessPoolExecutor(a.jobs) as ex:
        for zone, fmt, rs, err in ex.map(_job, [(a.eq_path, z, f, maps) for z, f in todo],
                                         chunksize=4):
            rows.extend(rs)
            if err:
                errors[f"{zone}.{fmt}"] = err
    s = summary(rows)
    print(f"ladders placed: {s['placed']}  by marker {s['by_marker']}  by format {s['by_fmt']}")
    print(f"climbable (callback / eqg name): {s['measured'] + s['missing']} in {s['zones']} zones,"
          f" by era {s['by_era']}; measured {s['measured']}, model missing {s['missing']}")
    print("models:", s["models"])
    print(f"  leaning 5 deg or more: {s['leaning']} of {s['measured']}")
    for k in ("height", "length", "lean", "width", "depth", "rise", "overshoot", "head_reach", "walk_gap",
              "sloped_cover", "steep_area", "server_walk_gap"):
        print(f"  {k:14s} p10/50/90 {s[k]}")
    print(f"  walkable without climbing (walk gap <= {STEP_UP:g} u): {s['walkable_without']}"
          f" of {s['measured']}")
    print(f"  model solid share p10/50/90: {s['solid_share']}; invisible slab: {s['slab']}")
    print(f"  server: ladder model in the .map {s['server_model_in_map']} of"
          f" {s['server_measured']}; nav off-mesh links climbing at a ladder: {s['nav_links']}")
    if errors:
        print("unread:", errors)
    for r in rows[:a.list]:
        c = r.get("column", {})
        sv = r.get("server", {})
        print(f"{r['zone']:14s} {r['model']:26s} {r['marker']:10s} h={r.get('height', 0):5.1f} "
              f"w={r.get('width', 0):4.1f} lean={r.get('lean', 0):4.1f} solid={r.get('solid_share', 0):.2f} "
              f"slab={r.get('slab_faces', 0):2d} rise={c.get('rise')} gap={c.get('walk_gap')} "
              f"cover={c.get('sloped_cover')} over={c.get('overshoot')} "
              f"srv_gap={sv.get('walk_gap')} nav={r.get('nav_links')}")
    if a.json:
        def clean(o):
            if isinstance(o, dict):
                return {k: clean(v) for k, v in o.items()}
            if isinstance(o, (list, tuple)):
                return [clean(v) for v in o]
            if isinstance(o, (np.floating, np.integer)):
                return o.item()
            return o
        a.json.write_text(json.dumps({"summary": s, "rows": clean(rows), "errors": errors},
                                     indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
