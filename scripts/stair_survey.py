r"""Measure how stock dungeons climb: stairs, their landings and turns, and
flooded shafts (vertical travel step 38, task 1).

**Stairs.** A *tread* is a flat floor patch: floor faces (WLD floors wind
down; ``--eqg`` floors are the side with the larger area, as
``stock_room_shapes.floor_tris`` takes them) within ``TREAD_DEG`` of level,
not passable, joined where they share a vertex at one height, and where their
edges meet in plan (within ``TOUCH`` u) at one height (stock floors are often
separate meshes). Two treads whose edges meet in plan over at least
``MIN_RISER_W`` u (a player's width) with the upper ``RISER_MIN``-``RISER_MAX``
u higher are one *step*. A tread wider than ``ROOM_W`` u both ways is a room
floor: it can start or end a stair, never sit inside one. A *stair* is the
longest rising chain of steps through a group of stepped treads, of at least
``MIN_RISERS`` risers (the floor at each end counted). Per stair:

- **rise**: top floor minus bottom floor.
- **riser**: each step's height; **tread**: each inner tread's depth, its
  narrowest width in plan (calipers over ``ANGLES`` directions).
- **landing**: an inner tread at least ``LANDING`` u deep (two player widths,
  ``analyzer.footprints.PLAYER_HALF_WIDTH``) and at least twice the stair's
  median tread, so a stair of deep treads is not all landings. **Flight**: the
  risers between two landings (or an end); its rise is what one push climbs.
- **turn per landing**: the heading in (the normal of the riser line onto the
  landing, from the contact points, pointing up the stair) against the heading
  out. Under 45 deg straight, under 135 a quarter turn, else a switchback.
  **Winding**: the signed heading change summed over consecutive risers inside
  the flights (no landing between).
  A step turning ``TURN_DEG`` or more at a tread too shallow to be a landing
  (a narrow switchback or quarter landing) is a **sharp** turn, not winding.
- **shape**: spiral when the winding reaches ``SPIRAL_DEG`` (a half turn); else
  switchback when a landing or sharp turn is at least 135 deg; else turning (a
  quarter turn, or ``TURN_DEG`` of winding); else straight.

**Ramps with stepped art.** Floor faces sloped ``RAMP_DEG``-40 deg whose WLD
material is named like a stair (``STAIR_NAME``), joined through shared
vertices, rising at least ``MIN_RAMP_RISE`` u: a slope you walk up drawn as
steps. They are listed apart and **not counted as stairs**: the stair numbers
are geometric treads and risers only. Tread faces carrying a stair material are
counted too, to say how far the names can be trusted.

**Water shafts.** Water is the WLD's water regions (BSP leaves of a ``WT``
region-type fragment, as ``site_survey.regions_of`` reads them: from the
fragment's name or, where most of these dungeons name it ``Z0001_ZONE``, from
its user-data string; the 0x10 passable faces are only the visible surface).
Every ``SHAFT_CELL`` u column with floor in it is sampled every ``SHAFT_DZ`` u; each unbroken water run of at least
``SHAFT_DEPTH`` u in a column is kept, and runs in neighbouring columns that
overlap in height are one water body. A body is a **shaft** when its depth (the
deepest run) is at least its width (the larger plan extent of the columns at
three quarters of that depth or more). It **joins floors** when the floor in
and within ``RIM`` u of it, from its bottom to ``RIM_DZ`` u over its top,
clusters at heights at least half a shaft apart; **dry top** when dry floor
meets its top. ``--eqg`` zones read the ZON's ``AWT`` boxes instead (a box taller than
wide is a shaft; 53 of 88 stock ZONs are the text format, which isn't read).

**Text zones.** An ``EQTZ`` zone (no ``.ter``; its ``.dat`` terrain and the models it
places) is mostly open sky, so its stairs are judged one by one: a stair is kept only
with at least ``stair_well_survey.ROOFED`` of its tread area under a solid roof
(``stair_well_survey.roof_share``, step 194; step 200 here), and only where a player
reaches it, its walk joining a floor under open sky (``stair_well_survey.Reach``, step
201; step 202 here): a slab buried under the terrain is not a stair.

What it misses: placed objects (bridges, stair models) aren't in the zone
mesh; a stair whose treads are tilted more than ``TREAD_DEG`` reads as a slope;
a tread split by an unwelded seam over ``TOUCH`` u is two treads; a stair
climbing a sloped floor with no flat tread at either end has no end floors, so
its first and last risers are missed; a branching stair keeps only its longest
chain.

Usage::

    python scripts/stair_survey.py --eq-path F:\everquest_rof2
    python scripts/stair_survey.py --eq-path F:\everquest_rof2 --zones chardok --list 20
    python scripts/stair_survey.py --eq-path F:\everquest_rof2 --json out.json \
        --style styles/dungeon.json
    python scripts/stair_survey.py --eq-path F:\everquest_rof2 --from-json out.json

``--style`` merges the measured ``vertical`` block (the .s3d zones only) into the
profile; a full ``analyzer/style_builder.py`` rebuild of that file drops it, as it
drops ``textures``, so rerun this after one.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import struct
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from analyzer.footprints import PLAYER_HALF_WIDTH  # noqa: E402
from core.pfs import PfsArchive  # noqa: E402
from core.ter import FLAG_PASSABLE  # noqa: E402
from core.wld import load_wld  # noqa: E402
from dungeon_topology_survey import _samples  # noqa: E402
from site_survey import _frags, _name, region_of, regions_of  # noqa: E402
from stock_room_shapes import KINDS  # noqa: E402

#: The dungeons: stock_room_shapes' built and cave kinds, the mixed zones the
#: wall and room-scale surveys set apart, and classic dungeons with stairs or
#: water (Kedge Keep is the flooded one; Tower of Frozen Shadow the tower).
EXTRA = ("cazicthule", "hole", "mistmoore", "velketor", "unrest", "dulak", "kedge",
         "frozenshadow", "highkeep", "ssratemple", "akheva", "griegsend", "veeshan",
         "necropolis", "vexthal", "mmca", "warrens")
ZONES = tuple(dict.fromkeys(KINDS["built"] + KINDS["cave"] + EXTRA))
#: GoD-on dungeons shipped as .eqg (``--eqg``), then every ``EQTZ`` zone with an indoor
#: stair: each of its stairs is kept only under a solid roof and where a player reaches it
#: (:func:`roofed_stairs`, steps 200 and 202), so a house in an outdoor zone counts and the
#: open sky around it doesn't, nor a slab buried under the terrain. The 20 of the 53 stock
#: ``EQTZ`` zones that keep one (26 have a roofed stair; lopingplains, monkeyrock, moors,
#: oldbloodfield, oldfieldofbone and oldfieldofboneb reach none of theirs; cryptofshade's 7
#: are terrain bumps under open sky).
EQG_ZONES = ("anguish", "dranikcatacombsa", "draniksewersa", "frostcrypt", "dragoncrypt",
             "arcstone", "arthicrex", "buriedsea", "dragonscale", "elddar", "feerrott2",
             "icefall", "jardelshook", "oceangreenhills", "oceangreenvillage", "olddranik",
             "pellucid", "redfeather", "shardslanding", "steamfontmts", "steppes", "sunderock",
             "thalassius", "toxxulia", "valdeholm")

PLAYER_W = 2 * PLAYER_HALF_WIDTH      # 3 u
TREAD_DEG = 5.0       # a tread face is within this of level
Z_TOL = 0.3           # faces this close in height are one tread (u)
TOUCH = 1.5           # edges this close in plan meet (u)
EDGE_STEP = 1.0       # edge sample spacing (u)
RISER_MIN = 0.5       # a step rises at least this (u): kept low to see stock's
RISER_MAX = 8.0       # small risers; the card's 2-8 u window is printed apart
CARD_RISER = (2.0, 8.0)
MIN_RISER_W = PLAYER_W   # a step's edges meet over at least this (u)
ROOM_W = 40.0         # a tread this wide both ways is a room floor (the chamber width)
MIN_RISERS = 3
LANDING = 2 * PLAYER_W   # 6 u: two player widths
ANGLES = 36
SPIRAL_DEG = 180.0
TURN_DEG = 45.0
RAMP_DEG = 8.0
MIN_RAMP_RISE = 6.0
STAIR_NAME = re.compile(r"STAIR|STEP", re.I)
SHAFT_CELL = 8.0
SHAFT_DZ = 4.0
SHAFT_DEPTH = 48.0    # a shaft is at least this deep (u): eight player heights
RIM = 16.0
RIM_DZ = 12.0


# ---------------------------------------------------------------------------
# Zone mesh
# ---------------------------------------------------------------------------

@dataclass
class Zone:
    name: str
    verts: np.ndarray            # (N, 3) welded
    faces: np.ndarray            # (M, 3)
    passable: np.ndarray         # (M,) bool
    material: np.ndarray         # (M,) str ('' when unknown)
    floors_up: bool              # EQG: floors wind up
    water: object = None         # callable (P, 3) -> bool, or None
    water_boxes: list = field(default_factory=list)   # EQG AWT boxes
    eqtz: bool = False           # an EQTZ text zone: its stairs judged one by one, by roof


def _wld_materials(data: bytes) -> list:
    """Per 0x36 mesh (in file order), its material names (0x31 -> 0x30)."""
    frags = list(_frags(data))
    out = []
    for fid, b, _size, s in frags:
        if fid != 0x36:
            continue
        (ref,) = struct.unpack_from("<i", data, b + 8)    # fragment1: material list
        names = []
        if 0 < ref <= len(frags) and frags[ref - 1][0] == 0x31:
            _f, lb, _ls, _s = frags[ref - 1]
            (n,) = struct.unpack_from("<I", data, lb + 8)
            for mref in struct.unpack_from(f"<{n}I", data, lb + 12):
                if 0 < mref <= len(frags) and frags[mref - 1][0] == 0x30:
                    _m, mb, _ms, _ss = frags[mref - 1]
                    (nref,) = struct.unpack_from("<i", data, mb)
                    names.append(_name(s, nref))
                else:
                    names.append("")
        out.append(names)
    return out


def water_regions(kinds: dict) -> np.ndarray:
    """BSP region indices (1-based) of the WLD's water regions, from the region kinds
    ``site_survey.regions_of`` reads. A 0x29 region-type fragment names its type in its
    own name (``WT_ZONE``) or, in most dungeons, in the user-data string after its region
    list, under a ``Z0001_ZONE`` name (``WTN__00596``); ``regions_of`` reads both."""
    return np.array(sorted(r for r, k in kinds.items() if k == "water"), np.int64)


def _weld(verts: np.ndarray, faces: np.ndarray):
    """Merge coincident points (to 0.01 u, as ``outdoor_dungeon_survey.load_mesh``)."""
    key = np.round(verts, 2)
    uniq, inv = np.unique(key, axis=0, return_inverse=True)
    return uniq.astype(np.float64), inv.reshape(-1)[faces]


def load_s3d(eq_path: Path, zone: str) -> Zone:
    data = PfsArchive.from_file(eq_path / f"{zone}.s3d").get(f"{zone}.wld")
    wld = load_wld(data)
    mats = _wld_materials(data)
    if len(mats) != len(wld.meshes):
        mats = [[] for _ in wld.meshes]
    vs, fs, fl, mn = [], [], [], []
    base = 0
    for m, names in zip(wld.meshes, mats):
        if not m.vertices or not m.polygons:
            continue
        v = np.asarray(m.vertices, np.float64)
        p = np.asarray(m.polygons, np.int64)
        ok = (p[:, :3] < len(v)).all(1)
        tex = np.asarray(m.polygon_textures, np.int64) if m.polygon_textures else None
        vs.append(v)
        fs.append(p[ok, :3] + base)
        fl.append((p[ok, 3] & 0x10) != 0)                # 0x36 polygon flag: passable
        if tex is not None and names:
            t = tex[ok]
            mn.append(np.array([names[i] if 0 <= i < len(names) else "" for i in t], object))
        else:
            mn.append(np.full(int(ok.sum()), "", object))
        base += len(v)
    verts, faces = _weld(np.concatenate(vs), np.concatenate(fs))
    nodes, kinds = regions_of(data)
    wet = water_regions(kinds)

    def water(p: np.ndarray) -> np.ndarray:
        if len(wet) == 0 or nodes is None:
            return np.zeros(len(p), bool)
        return np.isin(region_of(nodes, p), wet)

    return Zone(zone, verts, faces, np.concatenate(fl), np.concatenate(mn), False,
                water if len(wet) else None)


def eqtz_zon(arc: PfsArchive):
    """The archive's ``EQTZ`` text ZON (its bytes), or None."""
    for f in arc.files:
        if f.name.lower().endswith(".zon"):
            data = arc.get(f.name)
            if data[:4] == b"EQTZ":
                return data
    return None


UNDERGROUND = 8.0     # a floor this far under the terrain above it is underground (u)


def _underground(ez, verts: np.ndarray, faces: np.ndarray, passable: np.ndarray) -> float:
    """The share of the placed models' floor (level-up faces within 50 deg, not
    passable; their area) that lies at least ``UNDERGROUND`` u under the terrain
    over it. An ``EQTZ`` zone's terrain is open sky, so its dungeon is the part
    below ground (cryptofshade's crypt, under the hills)."""
    if not len(faces):
        return 0.0
    n = _normals(verts, faces)
    area = np.linalg.norm(n, axis=1)
    nz = n[:, 2] / np.maximum(area, 1e-12)
    floor = (nz > 0.64) & ~passable
    if not floor.any():
        return 0.0
    c = verts[faces[floor]].mean(axis=1)
    g = ez.ground_at(c[:, 0], c[:, 1])
    under = c[:, 2] < g - UNDERGROUND            # NaN ground (no tile, a hole): not under
    return float(area[floor][under].sum() / area[floor].sum())


def load_eqtz(eq_path: Path, zone: str, stats: dict = None) -> Zone:
    """An ``EQTZ`` zone (no ``.ter``): its ``.dat`` terrain and every model it
    places (``core.terrain_dat``), each face passable by its own flag, in the
    server's frame; ``AWT`` areas are the water boxes. ``stats`` (when given)
    gets ``placed`` (objects placed), ``missing`` (objects whose model the
    archive lacks) and ``underground`` (:func:`_underground`)."""
    from core.ter import TerFile
    from core.terrain_dat import EqtzZone
    arc = PfsArchive.from_file(eq_path / f"{zone}.eqg")
    names = {f.name.lower(): f.name for f in arc.files}

    def get(n):
        return arc.get(names[n.lower()]) if n.lower() in names else None

    zon = eqtz_zon(arc)
    if zon is None:
        raise FileNotFoundError(f"{zone}.eqg has no .ter and no EQTZ .zon")
    ez = EqtzZone.from_archive(zon, get)
    tv, tf = ez.terrain_mesh()
    vs, fs, ps, ms = [tv], [tf], [np.zeros(len(tf), bool)], [np.full(len(tf), "", object)]
    base, models, placed, missing = len(tv), {}, 0, 0
    for p in ez.placements():
        if p.model not in models:
            raw = get(p.model + ".mod") or get(p.model)
            m = None
            if raw is not None:
                try:
                    t = TerFile.from_bytes(raw, p.model)
                    mname = {q.index: q.name for q in t.materials}
                    m = (np.array([(q.x, q.y, q.z) for q in t.vertices], np.float64).reshape(-1, 3),
                         np.array([(q.v1, q.v2, q.v3) for q in t.polygons],
                                  np.int64).reshape(-1, 3),
                         np.array([bool(q.flags & FLAG_PASSABLE) for q in t.polygons], bool),
                         np.array([mname.get(q.material, "") for q in t.polygons], object))
                except ValueError:
                    m = None
            models[p.model] = m
        m = models[p.model]
        if m is None:
            missing += 1
            continue
        placed += 1
        if not len(m[1]):
            continue
        vs.append(p.transform(m[0]))
        fs.append(m[1] + base)
        ps.append(m[2])
        ms.append(m[3])
        base += len(m[0])
    allv = np.concatenate(vs)
    objf = np.concatenate(fs[1:] or [tf[:0]])
    objp = np.concatenate(ps[1:] or [ps[0][:0]])
    if stats is not None:
        stats.update(placed=placed, missing=missing,
                     underground=_underground(ez, allv, objf, objp))
    verts, faces = _weld(allv, np.concatenate(fs))
    boxes = [r for r in ez.regions() if r.name.upper().startswith("AWT")]
    return Zone(zone, verts, faces, np.concatenate(ps), np.concatenate(ms), True, None, boxes,
                eqtz=True)


def load_eqg(eq_path: Path, zone: str) -> Zone:
    """A ``.eqg`` zone's ``.ter`` mesh; a zone with none and an ``EQTZ`` ZON is
    :func:`load_eqtz`'s."""
    from core.ter import TerFile
    from core.zon import ZonFile
    arc = PfsArchive.from_file(eq_path / f"{zone}.eqg")
    names = [f.name for f in arc.files]
    ter = [n for n in names if n.endswith(".ter")]
    if not ter:
        if eqtz_zon(arc) is not None:
            return load_eqtz(eq_path, zone)
        raise FileNotFoundError(f"{zone}.eqg has no .ter")
    t = TerFile.from_bytes(arc.get(ter[0]))
    v = np.array([(q.x, q.y, q.z) for q in t.vertices], np.float64)
    f = np.array([(p.v1, p.v2, p.v3) for p in t.polygons], np.int64)
    passable = np.array([bool(p.flags & FLAG_PASSABLE) for p in t.polygons])
    mname = {m.index: m.name for m in t.materials}
    mat = np.array([mname.get(p.material, "") for p in t.polygons], object)
    verts, faces = _weld(v, f)
    # Floors are the side with the larger flat area (stock_room_shapes.floor_tris).
    n = _normals(verts, faces)
    area = np.linalg.norm(n, axis=1)
    nz = n[:, 2] / np.maximum(area, 1e-12)
    up = area[nz > 0.64].sum() >= area[nz < -0.64].sum()
    boxes = []
    zon = [n for n in names if n.endswith(".zon")]
    if zon:
        try:
            z = ZonFile.from_bytes(arc.get(zon[0]))
            boxes = [r for r in z.regions if r.name.upper().startswith("AWT")]
        except Exception:      # the EQTZ text format
            boxes = []
    return Zone(zone, verts, faces, passable, mat, up, None, boxes)


def load_zone(eq_path: Path, zone: str, eqg: bool = False) -> Zone:
    return load_eqg(eq_path, zone) if eqg else load_s3d(eq_path, zone)


def _normals(verts, faces):
    t = verts[faces]
    return np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])


def floor_info(z: Zone):
    """Per face: is it floor (standable side up, not passable), its slope (deg)."""
    n = _normals(z.verts, z.faces)
    norm = np.maximum(np.linalg.norm(n, axis=1), 1e-12)
    nz = (n[:, 2] if z.floors_up else -n[:, 2]) / norm
    slope = np.degrees(np.arccos(np.clip(nz, -1, 1)))
    floor = (slope <= 40.0) & ~z.passable & (norm > 1e-6)
    return floor, slope, 0.5 * norm


# ---------------------------------------------------------------------------
# Treads
# ---------------------------------------------------------------------------

class _DSU:
    def __init__(self, n):
        self.p = np.arange(n)

    def find(self, a):
        p = self.p
        r = a
        while p[r] != r:
            r = p[r]
        while p[a] != r:
            p[a], a = r, p[a]
        return r

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.p[max(ra, rb)] = min(ra, rb)


@dataclass
class Tread:
    z: float
    area: float
    xy: np.ndarray          # footprint vertices
    centroid: np.ndarray
    width: float            # narrowest plan width
    length: float           # widest
    faces: np.ndarray


def _calipers(xy: np.ndarray):
    a = np.linspace(0, math.pi, ANGLES, endpoint=False)
    d = np.stack([np.cos(a), np.sin(a)], 1)
    proj = xy @ d.T
    ext = proj.max(0) - proj.min(0)
    return float(ext.min()), float(ext.max())


def _edge_samples(verts, faces):
    """Boundary edges of a face set, sampled every EDGE_STEP u: (points, edge owner face)."""
    e = np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]])
    owner = np.tile(np.arange(len(faces)), 3)
    key = np.sort(e, 1)
    _u, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True)
    b = cnt[inv.reshape(-1)] == 1
    e, owner = e[b], owner[b]
    p0, p1 = verts[e[:, 0]], verts[e[:, 1]]
    ln = np.linalg.norm(p1[:, :2] - p0[:, :2], axis=1)
    n = np.maximum(1, np.ceil(ln / EDGE_STEP).astype(np.int64))
    rep = np.repeat(np.arange(len(e)), n + 1)
    k = np.concatenate([np.arange(m + 1) / m for m in n])
    pts = p0[rep] + (p1[rep] - p0[rep]) * k[:, None]
    return pts, owner[rep]


def treads(z: Zone, floor, slope, area):
    """Flat floor patches, and the stepped pairs between them.

    Returns (treads, steps): steps maps (lower, upper) -> contact midpoints (K, 2)."""
    flat = np.nonzero(floor & (slope <= TREAD_DEG))[0]
    if len(flat) == 0:
        return [], {}
    F = z.faces[flat]
    fz = z.verts[F][:, :, 2].mean(1)
    # Faces sharing a vertex at one height.
    inc_v = F.reshape(-1)
    inc_f = np.repeat(np.arange(len(flat)), 3)
    o = np.lexsort((fz[inc_f], inc_v))
    inc_v, inc_f = inc_v[o], inc_f[o]
    same = (inc_v[1:] == inc_v[:-1]) & (np.abs(fz[inc_f[1:]] - fz[inc_f[:-1]]) < Z_TOL)
    a, b = inc_f[:-1][same], inc_f[1:][same]
    g = coo_matrix((np.ones(len(a)), (a, b)), shape=(len(flat), len(flat)))
    _n, piece = connected_components(g, directed=False)
    # Pieces whose edges meet in plan at one height merge; at a step's height, step.
    pts, own = _edge_samples(z.verts, F)
    pid = piece[own]
    pz = fz[own]
    tree = cKDTree(pts[:, :2])
    pairs = tree.query_pairs(TOUCH, output_type="ndarray")
    pairs = pairs[pid[pairs[:, 0]] != pid[pairs[:, 1]]]
    dz = pz[pairs[:, 1]] - pz[pairs[:, 0]]
    dsu = _DSU(int(piece.max()) + 1)
    for i, j in pairs[np.abs(dz) < Z_TOL]:
        dsu.union(pid[i], pid[j])
    root = np.array([dsu.find(i) for i in range(int(piece.max()) + 1)])
    tid_of_piece = np.unique(root, return_inverse=True)[1]
    tid = tid_of_piece[piece]                    # per flat face
    out = []
    order = np.argsort(tid, kind="stable")
    cuts = np.nonzero(np.diff(tid[order]))[0] + 1
    for grp in np.split(order, cuts):
        fa = area[flat[grp]]
        xy = z.verts[F[grp]].reshape(-1, 3)[:, :2]
        cen = (z.verts[F[grp]].mean(1)[:, :2] * fa[:, None]).sum(0) / max(fa.sum(), 1e-9)
        w, ln = _calipers(xy)
        out.append(Tread(float(np.average(fz[grp], weights=np.maximum(fa, 1e-9))),
                         float(fa.sum()), xy, cen, w, ln, flat[grp]))
    # Steps.
    sp = tid[own]
    keep = (np.abs(dz) >= RISER_MIN) & (np.abs(dz) <= RISER_MAX) & \
        (sp[pairs[:, 0]] != sp[pairs[:, 1]])
    pairs, dz = pairs[keep], dz[keep]
    lo = np.where(dz > 0, pairs[:, 0], pairs[:, 1])
    hi = np.where(dz > 0, pairs[:, 1], pairs[:, 0])
    steps = defaultdict(list)
    for a_, b_ in zip(lo, hi):
        steps[(int(sp[a_]), int(sp[b_]))].append((pts[a_, :2] + pts[b_, :2]) / 2)
    out_steps = {}
    for k, m in steps.items():
        m = np.asarray(m)
        # The riser's width: the contact points' extent along their line.
        if len(m) >= 2:
            c = m - m.mean(0)
            _s, _v, vt = np.linalg.svd(c, full_matrices=False)
            wid = float(np.ptp(c @ vt[0]))
        else:
            wid = 0.0
        if wid >= MIN_RISER_W:
            out_steps[k] = m
    return out, out_steps


# ---------------------------------------------------------------------------
# Stairs
# ---------------------------------------------------------------------------

def _heading(m: np.ndarray, up_side: np.ndarray) -> np.ndarray:
    """Unit heading across a riser line (contact points ``m``) toward ``up_side``."""
    c = m.mean(0)
    if len(m) >= 2:
        _s, _v, vt = np.linalg.svd(m - c, full_matrices=False)
        n = np.array([-vt[0, 1], vt[0, 0]])
    else:
        n = up_side - c
    if np.dot(n, up_side - c) < 0:
        n = -n
    return n / max(np.linalg.norm(n), 1e-9)


def _ang(a, b) -> float:
    """Signed angle a -> b (deg)."""
    return math.degrees(math.atan2(a[0] * b[1] - a[1] * b[0], a[0] * b[0] + a[1] * b[1]))


def stairs(tr: list, steps: dict) -> list:
    """The stairs through ``treads``' steps.

    A step whose upper tread's height isn't above its lower one's (its contact
    edge stands higher than the tread's area-weighted middle) is dropped, as
    ``stair_well_survey.stair_chains`` does: kept, two treads can each step onto
    the other, and the chain walk looped until memory ran out (thenest)."""
    steps = {k: m for k, m in steps.items() if tr[k[1]].z > tr[k[0]].z}
    room = np.array([t.width > ROOM_W for t in tr])
    inner = [k for k in steps if not (room[k[0]] and room[k[1]])]
    if not inner:
        return []
    # Groups: stepped non-room treads joined through steps between them.
    a = np.array([k[0] for k in inner])
    b = np.array([k[1] for k in inner])
    both = ~room[a] & ~room[b]
    g = coo_matrix((np.ones(both.sum()), (a[both], b[both])), shape=(len(tr), len(tr)))
    _n, lab = connected_components(g, directed=False)
    up = defaultdict(list)
    for k in inner:
        up[k[0]].append(k[1])
    groups = defaultdict(set)
    for k in inner:
        for t in k:
            if not room[t]:
                groups[lab[t]].add(t)
    out = []
    for members in groups.values():
        # Nodes: the group's treads plus room floors stepping onto or off them.
        nodes = set(members)
        for k in inner:
            if k[0] in members or k[1] in members:
                nodes.update(k)
        order = sorted(nodes, key=lambda t: tr[t].z)
        best = {t: (0, None) for t in order}
        for t in order:
            for u in up.get(t, ()):
                # Room to room is never a step inside a stair.
                if u in best and not (room[t] and room[u]) and \
                        not (room[t] and best[t][1] is not None):
                    if best[t][0] + 1 > best[u][0]:
                        best[u] = (best[t][0] + 1, t)
        top = max(order, key=lambda t: (best[t][0], tr[t].z))
        chain = [top]
        while best[chain[-1]][1] is not None and best[chain[-1]][1] not in chain:
            chain.append(best[chain[-1]][1])
        chain = chain[::-1]
        if len(chain) - 1 < MIN_RISERS:
            continue
        out.append(_measure(tr, steps, chain, room))
    return out


def _measure(tr, steps, chain, room) -> dict:
    risers = [tr[b].z - tr[a].z for a, b in zip(chain, chain[1:])]
    contacts = [steps[(a, b)] for a, b in zip(chain, chain[1:])]
    heads = [_heading(m, tr[b].centroid) for m, b in zip(contacts, chain[1:])]
    inner = chain[1:-1]
    depth = [tr[t].width for t in inner]
    plain = [d for d, t in zip(depth, inner) if d < LANDING]
    med = float(np.median(plain)) if plain else float(np.median(depth))
    land = [i for i, (d, t) in enumerate(zip(depth, inner), start=1)
            if d >= LANDING and d >= 2 * med]
    # Flights: risers between landings. Riser k climbs from chain[k] to chain[k+1].
    bounds = [0] + land + [len(chain) - 1]
    flights = [float(sum(risers[s:e])) for s, e in zip(bounds, bounds[1:]) if e > s]
    turns = [_ang(heads[k - 1], heads[k]) for k in land]
    # Turns off a landing: a step turning WINDER_DEG or more on a tread too shallow
    # to be a landing (a narrow switchback or quarter landing) turns too.
    wind, biggest, sharp = 0.0, 0.0, []
    for k in range(1, len(heads)):
        if k in land:
            continue
        d = _ang(heads[k - 1], heads[k])
        if abs(d) >= TURN_DEG:
            sharp.append(d)
        else:
            wind += d
        biggest = max(biggest, abs(d))
    if abs(wind) >= SPIRAL_DEG:
        shape = "spiral"
    elif any(abs(t) >= 135 for t in turns + sharp):
        shape = "switchback"
    elif any(abs(t) >= TURN_DEG for t in turns + sharp) or abs(wind) >= TURN_DEG:
        shape = "turning"
    else:
        shape = "straight"
    lo = tr[chain[0]]
    # Footprint: the plan extent of the inner treads (the end floors left out).
    fp = _calipers(np.concatenate([tr[t].xy for t in inner])) if inner else (0.0, 0.0)
    return {"rise": tr[chain[-1]].z - lo.z, "footprint": fp, "risers": risers, "treads": plain,
            "tread_p50": med, "landings": [depth[i - 1] for i in land],
            "flights": flights, "turns": turns, "sharp": sharp, "winding": wind, "shape": shape,
            "at": (float(lo.centroid[0]), float(lo.centroid[1]), float(lo.z)),
            "ends": (bool(room[chain[0]]), bool(room[chain[-1]]))}


# ---------------------------------------------------------------------------
# Ramps with stepped art
# ---------------------------------------------------------------------------

def stepped_ramps(z: Zone, floor, slope, tr: list) -> dict:
    named = np.array([bool(STAIR_NAME.search(m or "")) for m in z.material])
    ramp = np.nonzero(floor & named & (slope >= RAMP_DEG))[0]
    flat_named = int(sum(named[t.faces].any() for t in tr))
    out = []
    if len(ramp):
        F = z.faces[ramp]
        inc_v = F.reshape(-1)
        inc_f = np.repeat(np.arange(len(ramp)), 3)
        o = np.argsort(inc_v, kind="stable")
        inc_v, inc_f = inc_v[o], inc_f[o]
        same = inc_v[1:] == inc_v[:-1]
        g = coo_matrix((np.ones(same.sum()), (inc_f[:-1][same], inc_f[1:][same])),
                       shape=(len(ramp), len(ramp)))
        _n, lab = connected_components(g, directed=False)
        for k in range(lab.max() + 1):
            p = z.verts[F[lab == k]].reshape(-1, 3)
            rise = float(np.ptp(p[:, 2]))
            if rise < MIN_RAMP_RISE:
                continue
            _w, run = _calipers(p[:, :2])
            out.append({"rise": rise, "run": run, "grade": rise / max(run, 1e-9),
                        "at": tuple(float(v) for v in p[np.argmin(p[:, 2])])})
    return {"ramps": out, "named_treads": flat_named,
            "named_materials": sorted({m for m in z.material if m and STAIR_NAME.search(m)})}


# ---------------------------------------------------------------------------
# Water shafts
# ---------------------------------------------------------------------------

def _levels(fz: np.ndarray) -> list:
    """Floor heights clustered where they break by more than ``SHAFT_DZ`` * 2 u."""
    if len(fz) == 0:
        return []
    fz = np.sort(fz)
    cut = np.nonzero(np.diff(fz) > 2 * SHAFT_DZ)[0] + 1
    return [round(float(np.median(g)), 1) for g in np.split(fz, cut)]


def water_shafts(z: Zone, floor) -> list:
    if z.water_boxes:
        out = []
        for r in z.water_boxes:
            h, w = 2 * r.extend_z, 2 * max(r.extend_x, r.extend_y)
            if h >= SHAFT_DEPTH and h >= w:
                out.append({"depth": h, "width": w, "top": r.center_z + r.extend_z,
                            "at": (r.center_x, r.center_y, r.center_z - r.extend_z),
                            "floors": [], "joins": None, "dry_top": None,
                            "source": "AWT box " + r.name})
        return out
    if z.water is None:
        return []
    fl = np.nonzero(floor)[0]
    cen = z.verts[z.faces[fl]].mean(1)
    tri = z.verts[z.faces[fl]]
    # Columns: every cell a floor face covers.
    allp = _samples(tri, SHAFT_CELL / 2)
    ij = np.floor(allp[:, :2] / SHAFT_CELL).astype(np.int64)
    cols, inv = np.unique(ij, axis=0, return_inverse=True)
    zmin = np.full(len(cols), np.inf)
    np.minimum.at(zmin, inv.reshape(-1), allp[:, 2])
    zmax_all = float(z.verts[:, 2].max())
    zs = np.arange(math.floor(zmin.min()), zmax_all + SHAFT_DZ, SHAFT_DZ)
    # Sample each column from its lowest floor up; chunked.
    runs = []        # (col, zb, zt)
    chunk = max(1, 400_000 // len(zs))
    for s in range(0, len(cols), chunk):
        cc = cols[s:s + chunk]
        x = (cc[:, 0] + 0.5) * SHAFT_CELL
        y = (cc[:, 1] + 0.5) * SHAFT_CELL
        P = np.stack(np.broadcast_arrays(x[:, None], y[:, None], zs[None, :]), -1)
        wet = z.water(P.reshape(-1, 3)).reshape(len(cc), len(zs))
        wet &= zs[None, :] >= zmin[s:s + chunk, None] - SHAFT_DZ
        if not wet.any():
            continue
        d = np.diff(np.pad(wet.astype(np.int8), ((0, 0), (1, 1))), axis=1)
        for r, c0 in zip(*np.nonzero(d == 1)):
            c1 = np.nonzero(d[r, c0:] == -1)[0][0] + c0
            zb, zt = zs[c0], zs[c1 - 1]
            if zt - zb >= SHAFT_DEPTH:
                runs.append((s + r, zb, zt))
    if not runs:
        return []
    runs = np.array(runs)
    ci = runs[:, 0].astype(np.int64)
    cij = cols[ci]
    # Runs in neighbouring columns overlapping in height: one body.
    tree = cKDTree(cij.astype(float))
    pr = tree.query_pairs(1.5, output_type="ndarray")
    ov = (np.minimum(runs[pr[:, 0], 2], runs[pr[:, 1], 2]) >
          np.maximum(runs[pr[:, 0], 1], runs[pr[:, 1], 1]))
    pr = pr[ov]
    g = coo_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), shape=(len(runs), len(runs)))
    _n, lab = connected_components(g, directed=False)
    dry = cen[~z.water(cen + [0, 0, 3.0])]
    dtree = cKDTree(dry[:, :2]) if len(dry) else None
    ftree = cKDTree(cen[:, :2])
    out = []
    for k in range(lab.max() + 1):
        m = lab == k
        r = runs[m]
        depth = r[:, 2] - r[:, 1]
        deep = depth >= 0.75 * depth.max()
        dij = cij[m][deep]
        width = float((np.ptp(dij, axis=0).max() + 1) * SHAFT_CELL)
        h = float(depth.max())
        if h < SHAFT_DEPTH or h < width:
            continue
        top = float(r[:, 2].max())
        bot = float(r[:, 1].min())
        rim_xy = (cij[m] + 0.5) * SHAFT_CELL
        # Floors it joins: floor faces (wet or dry) by or in it, from its bottom to
        # its top; and whether dry floor meets its top (a way out of the water).
        near = ftree.query_ball_point(rim_xy, RIM + SHAFT_CELL)
        idx = np.array(sorted({i for l in near for i in l}), np.int64)
        fz = cen[idx, 2] if len(idx) else np.zeros(0)
        fz = fz[(fz >= bot - SHAFT_DZ) & (fz <= top + RIM_DZ)]
        levels = _levels(fz)
        exit_dry = False
        if dtree is not None:
            near = dtree.query_ball_point(rim_xy, RIM + SHAFT_CELL)
            di = {i for l in near for i in l}
            exit_dry = any(abs(dry[i, 2] - top) <= RIM_DZ for i in di)
        x, y = rim_xy[deep].mean(0)
        out.append({"depth": h, "width": width, "top": top, "at": (float(x), float(y), bot),
                    "floors": levels, "joins": len(levels) >= 2 and
                    levels[-1] - levels[0] >= SHAFT_DEPTH / 2,
                    "dry_top": exit_dry, "columns": int(m.sum()),
                    "source": "WLD water regions"})
    out.sort(key=lambda s: -s["depth"])
    return out


# ---------------------------------------------------------------------------
# Survey
# ---------------------------------------------------------------------------

def roofed_stairs(z: Zone, tr: list, steps: dict, floor: np.ndarray) -> tuple:
    """An ``EQTZ`` zone's indoor stairs: those with at least
    ``stair_well_survey.ROOFED`` of their tread area under a solid roof
    (``stair_well_survey.roof_share``, step 194) that a player reaches
    (``stair_well_survey.Reach`` over ``floor``, :func:`floor_info`'s, step 201);
    how many stairs it has in all; and how many of those are roofed. Its terrain
    is open sky, so no zone-wide share can say which of its stairs are inside (a
    house, a cave, a crypt under the hills)."""
    import stair_well_survey as sws          # it imports this module: imported late
    every = sws.stair_chains(tr, steps)
    roofed = [s for s in every if sws.roof_share(z, tr, s["chain"]) >= sws.ROOFED]
    reach = sws.Reach(z, floor) if roofed else None
    kept = [s for s in roofed if reach.reached(tr, s["chain"])]
    for s in every:
        s.pop("chain")
    return kept, len(every), len(roofed)


def survey(eq_path: Path, zone: str, eqg: bool = False) -> dict:
    """One zone's stairs, ramps and shafts; an ``EQTZ`` zone keeps only its roofed,
    reached stairs (:func:`roofed_stairs`), with ``stairs_all`` its count before and
    ``stairs_roofed`` those roofed."""
    z = load_zone(eq_path, zone, eqg)
    floor, slope, area = floor_info(z)
    tr, steps = treads(z, floor, slope, area)
    out = {"zone": zone, "eqg": eqg}
    if z.eqtz:
        st, n, nr = roofed_stairs(z, tr, steps, floor)
        out |= {"eqtz": True, "stairs_all": n, "stairs_roofed": nr}
    else:
        st = stairs(tr, steps)
    ramps = stepped_ramps(z, floor, slope, tr)
    shafts = water_shafts(z, floor)
    return out | {"stairs": st, "ramps": ramps, "shafts": shafts,
                  "has_water": z.water is not None or bool(z.water_boxes)}


def _q(v, qs=(10, 50, 90), fmt="{:.1f}") -> str:
    v = list(v)
    if not v:
        return "-"
    return "/".join(fmt.format(np.percentile(v, q)) for q in qs)


def summary(rows: list) -> dict:
    """Pooled numbers over every stair of ``rows``."""
    st = [s for r in rows for s in r["stairs"]]
    risers = [x for s in st for x in s["risers"]]
    flights = [f for s in st for f in s["flights"]]
    shapes = defaultdict(int)
    for s in st:
        shapes[s["shape"]] += 1
    big = [s for s in st if s["rise"] >= 24.0]
    out = {
        "zones": len(rows), "zones_with_stairs": sum(bool(r["stairs"]) for r in rows),
        "stairs": len(st),
        "rise": _pcts([s["rise"] for s in st]),
        "riser": _pcts(risers),
        "riser_in_card_window": (float(np.mean([CARD_RISER[0] <= x <= CARD_RISER[1]
                                                for x in risers])) if risers else None),
        "tread": _pcts([s["tread_p50"] for s in st]),
        "flight_rise": _pcts(flights),
        "risers_per_flight": _pcts([len(s["risers"]) / len(s["flights"]) for s in st]),
        "landing_depth": _pcts([d for s in st for d in s["landings"]]),
        "stairs_with_landing": (float(np.mean([bool(s["landings"]) for s in st]))
                                if st else None),
        "shapes": {k: v / max(len(st), 1) for k, v in sorted(shapes.items())},
        "shape_counts": dict(sorted(shapes.items())),
        "landing_turns": _pcts([abs(t) for s in st for t in s["turns"]]),
        "big_stairs": len(big),
        "big_shapes": _shares([s["shape"] for s in big]),
        "big_flight_rise": _pcts([f for s in big for f in s["flights"]]),
        "stepped_ramps": sum(len(r["ramps"]["ramps"]) for r in rows),
        "shafts": {r["zone"]: r["shafts"] for r in rows if r["shafts"]},
    }
    return out


#: A climb this big is the case rests are for (step 32's long flights; the
#: generator's two-flight stair).
BIG_RISE = 24.0


def vertical_block(rows: list) -> dict:
    """The ``vertical`` block of ``styles/dungeon.json``: measured, over the .s3d rows."""
    rows = [r for r in rows if not r["eqg"]]
    st = [s for r in rows for s in r["stairs"]]
    big = [s for s in st if s["rise"] >= BIG_RISE]
    spi = [(r["zone"], s) for r in rows for s in r["stairs"] if s["shape"] == "spiral"]
    sh = [(r["zone"], w) for r in rows for w in r["shafts"] if w["joins"]]
    return {
        "source": f"scripts/stair_survey.py (step 38 task 1): {len(rows)} Classic-PoP .s3d "
                  f"dungeons, {len(st)} stairs; percentiles p10/p50/p90",
        "riser": _pcts([x for s in st for x in s["risers"]]),
        "tread": _pcts([s["tread_p50"] for s in st]),
        "flight_rise": _pcts([f for s in st for f in s["flights"]]),
        "landing_depth": _pcts([d for s in st for d in s["landings"]]),
        "big_climb": {
            "min_rise": BIG_RISE, "stairs": len(big),
            "rise": _pcts([s["rise"] for s in big]),
            "longest_flight": _pcts([max(s["flights"]) for s in big]),
            "share_with_landing": round(float(np.mean([bool(s["landings"]) for s in big])), 2)
            if big else None,
            "shapes": _shares([s["shape"] for s in big]),
        },
        "spiral": {
            "zones": sorted({z for z, _s in spi}), "stairs": len(spi),
            "rise": _pcts([s["rise"] for _z, s in spi]),
            "footprint": _pcts([s["footprint"][1] for _z, s in spi]),
            "winding_deg": _pcts([abs(s["winding"]) for _z, s in spi]),
            "landings": sum(len(s["landings"]) for _z, s in spi),
        },
        "water_shafts": {
            "zones": sorted({z for z, _w in sh}), "shafts": len(sh),
            "depth": _pcts([w["depth"] for _z, w in sh]),
            "width": _pcts([w["width"] for _z, w in sh]),
            "dry_top_share": round(float(np.mean([bool(w["dry_top"]) for _z, w in sh])), 2)
            if sh else None,
        },
    }


def write_style(path: Path, block: dict) -> None:
    """Merge ``block`` into the style profile at ``path`` as ``vertical``."""
    prof = json.loads(path.read_text()) if path.exists() else {}
    prof["vertical"] = block
    path.write_bytes((json.dumps(prof, indent=2) + "\n").encode("utf-8"))


def _pcts(v):
    v = list(v)
    if not v:
        return None
    return {f"p{q}": round(float(np.percentile(v, q)), 2) for q in (10, 50, 90)} | \
        {"max": round(float(np.max(v)), 2), "n": len(v)}


def _shares(v):
    c = defaultdict(int)
    for x in v:
        c[x] += 1
    return {k: round(n / max(len(v), 1), 2) for k, n in sorted(c.items())}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--eq-path", type=Path, required=True)
    ap.add_argument("--zones", default=",".join(ZONES))
    ap.add_argument("--eqg", default=",".join(EQG_ZONES),
                    help="GoD-on .eqg dungeons, '' for none")
    ap.add_argument("--list", type=int, default=0, help="stairs listed per zone")
    ap.add_argument("--json", type=Path, help="write the per-zone results here")
    ap.add_argument("--style", type=Path,
                    help="merge the measured `vertical` block into this style profile "
                         "(styles/dungeon.json)")
    ap.add_argument("--from-json", type=Path,
                    help="read the per-zone results from an earlier --json instead of measuring")
    args = ap.parse_args(argv)
    if args.from_json:
        rows = json.loads(args.from_json.read_text())["rows"]
        block = vertical_block(rows)
        print(json.dumps(block, indent=1))
        if args.style:
            write_style(args.style, block)
            print(f"vertical block written to {args.style}")
        return 0

    jobs = [(z, False) for z in args.zones.split(",") if z] + \
        [(z, True) for z in args.eqg.split(",") if z]
    print(f"tread = flat floor (<= {TREAD_DEG:.0f} deg); step = {RISER_MIN}-{RISER_MAX} u up "
          f"over >= {MIN_RISER_W:.0f} u; stair >= {MIN_RISERS} risers; landing >= "
          f"{LANDING:.0f} u deep and 2x the stair's tread; room floor > {ROOM_W:.0f} u wide")
    print()
    print(f"{'zone':14s} {'st':>3s} {'rise p50/90/max':>17s} {'riser p10/50/90':>15s} "
          f"{'tread p50':>9s} {'flight p50/90':>13s} {'land':>4s} {'shapes s/t/sb/sp':>16s} "
          f"{'ramps':>5s} {'shafts':>6s}")
    rows = []
    for zone, eqg in jobs:
        try:
            r = survey(args.eq_path, zone, eqg)
        except Exception as e:  # a zone missing from this install
            print(f"{zone:14s} error: {type(e).__name__}: {e}")
            continue
        rows.append(r)
        st = r["stairs"]
        sh = defaultdict(int)
        for s in st:
            sh[s["shape"]] += 1
        rs = [s["rise"] for s in st]
        roof = (f"  (EQTZ: {len(st)} of {r['stairs_all']} stairs reached, "
                f"{r['stairs_roofed']} roofed)" if r.get("eqtz") else "")
        print(f"{zone + (' (eqg)' if eqg else ''):14s} {len(st):3d} "
              f"{_q(rs, (50, 90, 100), '{:.0f}'):>17s} "
              f"{_q([x for s in st for x in s['risers']]):>15s} "
              f"{_q([s['tread_p50'] for s in st], (50,)):>9s} "
              f"{_q([f for s in st for f in s['flights']], (50, 90), '{:.0f}'):>13s} "
              f"{sum(len(s['landings']) for s in st):4d} "
              f"{sh['straight']:>3d}/{sh['turning']}/{sh['switchback']}/{sh['spiral']:<6d} "
              f"{len(r['ramps']['ramps']):5d} {len(r['shafts']):6d}"
              f"{'' if r['has_water'] else '  (no water)'}"
              f"{roof}")
        for s in sorted(st, key=lambda s: -s["rise"])[:args.list]:
            x, y, zz = s["at"]
            print(f"    rise {s['rise']:6.1f} risers {len(s['risers']):3d} "
                  f"({np.median(s['risers']):.1f}) tread {s['tread_p50']:.1f} "
                  f"flights {'+'.join(f'{f:.0f}' for f in s['flights'])} "
                  f"turns {','.join(f'{t:.0f}' for t in s['turns']) or '-'} "
                  f"sharp {','.join(f'{t:.0f}' for t in s['sharp']) or '-'} "
                  f"wind {s['winding']:.0f} {s['shape']} footprint "
                  f"{s['footprint'][0]:.0f}x{s['footprint'][1]:.0f} at ({x:.0f}, {y:.0f}, {zz:.0f})")
    print()
    if not rows:
        return 1
    s = summary(rows)
    print(f"pooled over {s['zones']} zones ({s['zones_with_stairs']} with stairs), "
          f"{s['stairs']} stairs:")
    for k in ("rise", "riser", "tread", "flight_rise", "risers_per_flight", "landing_depth",
              "landing_turns", "big_flight_rise"):
        v = s[k]
        print(f"  {k:18s} " + ("-" if v is None else
                                " ".join(f"{a} {b}" for a, b in v.items())))
    print(f"  risers in the card's {CARD_RISER[0]:.0f}-{CARD_RISER[1]:.0f} u window: "
          f"{s['riser_in_card_window']:.0%}" if s["riser_in_card_window"] is not None else "")
    print(f"  stairs with a landing: {s['stairs_with_landing']:.0%}"
          if s["stairs_with_landing"] is not None else "")
    print(f"  shapes: " + ", ".join(f"{k} {v:.0%} ({s['shape_counts'][k]})"
                                    for k, v in s["shapes"].items()))
    print(f"  stairs rising >= 24 u: {s['big_stairs']}, shapes {s['big_shapes']}")
    print()
    print("ramps with stepped art (stair-named material on a slope; NOT counted as stairs):")
    for r in rows:
        rr = r["ramps"]
        if rr["ramps"] or rr["named_materials"]:
            print(f"  {r['zone']:14s} {len(rr['ramps'])} ramps "
                  f"{_q([x['rise'] for x in rr['ramps']], (50, 100), '{:.0f}')} u rise, "
                  f"grade {_q([x['grade'] for x in rr['ramps']], (50,), '{:.2f}')}; "
                  f"{rr['named_treads']} treads with a stair material; "
                  f"materials {', '.join(rr['named_materials'][:6])}")
    print()
    print(f"water shafts (depth >= {SHAFT_DEPTH:.0f} u and >= width; floors = heights of the "
          f"floor in and by it; dry top = dry floor at its top rim):")
    any_shaft = False
    for r in rows:
        for w in r["shafts"]:
            any_shaft = True
            x, y, zz = w["at"]
            fl = ",".join(f"{v:.0f}" for v in w["floors"][:8])
            print(f"  {r['zone']:14s} depth {w['depth']:5.0f} width {w['width']:5.0f} "
                  f"bottom {zz:6.0f} top {w['top']:6.0f} joins {w['joins']} "
                  f"dry top {w['dry_top']} floors [{fl}] at ({x:.0f}, {y:.0f})")
    if not any_shaft:
        print("  none")
    if args.json:
        args.json.write_text(json.dumps({"rows": rows, "summary": s}, indent=1, default=float))
    if args.style:
        write_style(args.style, vertical_block(rows))
        print(f"vertical block written to {args.style}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
