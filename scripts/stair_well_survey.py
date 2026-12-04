r"""Measure whether stock stair wells are walled, open or railed (open wells, step 177
task 1).

Step 140 measured six side-by-side turning stairs in the Classic-PoP ``.s3d``
dungeons, every one walled. This survey takes the same question to every stock
``.eqg`` dungeon, and re-asks it of the ``.s3d`` ones with one method.

**Dungeons.** Every stock ``.eqg`` whose archive holds a ``.ter`` (the zone mesh)
or an ``EQTZ`` text ZON (its ``.dat`` terrain and every model it places,
``stair_survey.load_eqtz``; text zones step 185), indoor by its mesh: the
ceiling area at least ``INDOOR`` of the floor area (faces within 50 deg of
level, each way). Player housing and guild halls (``NOT_DUNGEONS``) are left
out. The objects the zone's ZON places (the archive's own ``.zon`` or the loose
``<zone>.zon`` beside it) are added to the mesh, turned and moved as
``analyzer.footprints.world_triangles`` places them (their collidable faces):
in the later zones much of the stonework, stairs included, is placed models.
An ``EQTZ`` zone's terrain is open sky and its trees read as ceiling (elddar
0.97), and its models sink into the terrain (northro's buttes read 0.78 of their
floor underground), so no zone-wide share judges it: every ``EQTZ`` zone is
surveyed and each stair is kept only under a solid roof (step 194): at least
``ROOFED`` of its tread area under a face, not passable, not upright and not a
tread of its own, ``ROOF_CLEAR`` u or more over it (``roof_share``). The zone
counts as a dungeon when at least one of its stairs, of any shape, is roofed.

**Stairs.** ``stair_survey``'s treads, steps and stairs; the ``switchback`` and
``spiral`` ones are kept (their lanes or turns pass each other across a well)
whose every riser is within the walker's step-up (``STEP_UP``, the gate's
``AgentModel.max_step_up``): stacked beams and shelves read as treads too.

**The well.** The stair's lanes are its inner treads less its landings (a tread
``LANDING`` u deep or more). Every side of a lane tread (its free edges within
45 deg of square to the walk, sampled every ``EDGE_STEP`` u) looks straight out,
level, up to ``REACH`` u. The first tread of the stair under that look (the
nearest in height where treads stack; the end floors don't count, a well may
open onto the room below) makes the edge a **well edge** when it is not a
neighbour on the walk, is at least ``RISER_MIN`` u higher or lower, is a lane or
a landing with another landing between them on the walk (not the landing the
tread's own flight leads to), and doesn't reach back ``STACK_IN`` u over the
edge (a stacked flight). The gap from the edge to that tread is the well (0.5 u
when the lanes abut). A stair with at least ``MIN_WELL`` u of well edge has a
well (step 140's "side by side over at least 6 u").

**Walled, open or railed.** Across each well edge's gap, the faces that cross
it (anything not passable: walls, rails, columns) are stacked from the higher of
the two treads up; the barrier is the height they close without a break,
probed every ``PROBE_DZ`` u to ``PROBE_TOP`` u. A barrier of ``WALL_H`` u (three
quarters of ``HEAD_HEIGHT``) or more is a **wall**; of ``RAIL_H`` u or more a
**rail**; less is **open**. A stair's well is the class most of its well edge
takes.

What it misses: a placed model another archive holds; a stair
``stair_survey`` can't see (its own notes); a barrier of separate posts
narrower than ``PROBE_DZ`` reads by where the probe lands.

Usage::

    python scripts/stair_well_survey.py --eq-path F:\everquest_rof2
    python scripts/stair_well_survey.py --eq-path F:\everquest_rof2 --eqg crystallos --s3d ""
    python scripts/stair_well_survey.py --eq-path F:\everquest_rof2 --json out.json \
        --style styles/dungeon.json
    python scripts/stair_well_survey.py --from-json out.json --style styles/dungeon.json

``--style`` merges the ``stair_wells`` block into the profile; a full
``analyzer/style_builder.py`` rebuild of that file drops it (as it drops
``vertical``), so rerun this after one.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import stair_survey as ss  # noqa: E402
from analyzer.footprints import HEAD_HEIGHT, Placed, world_triangles  # noqa: E402
from analyzer.traverse import AgentModel  # noqa: E402
from core.pfs import PfsArchive  # noqa: E402
from core.ter import TerFile  # noqa: E402
from core.zon import ZonFile  # noqa: E402

SHAPES = ("switchback", "spiral")
STEP_UP = AgentModel.max_step_up   # 3 u: every riser of a stair the walker climbs
INDOOR = 0.5          # ceiling area / floor area at least this: indoor
LEVEL_NZ = 0.64       # a face within 50 deg of level (as stair_survey.load_eqg)
#: Not dungeons: player housing, guild halls and their lobbies.
NOT_DUNGEONS = ("phinterior", "plhdkeinteriors", "plhogrinteriors", "pokport", "guildhall",
                "guildlobby")
EDGE_STEP = 1.0       # well-edge sample spacing (u)
REACH = 40.0          # a well edge looks this far for the stair's other lane (u)
LOOK_STEP = 0.5       # along the look (u)
MIN_WELL = 6.0        # a stair has a well with this much well edge (u), step 140's 6 u
INSET = 0.3           # the look starts this far inside the edge (u)
STACK_IN = 1.0        # a lane over this far inside the edge is stacked, not across (u)
SIDE_COS = 0.7071     # a side edge looks within 45 deg of square to the walk
PROBE_DZ = 0.5        # barrier probes every (u), from PROBE_DZ over the higher tread
PROBE_TOP = 12.0      # up to (u)
WALL_H = 0.75 * HEAD_HEIGHT   # 6 u: a barrier this tall is a wall
RAIL_H = 1.0          # this tall, a rail; under it, open
CLASSES = ("walled", "railed", "open")
ROOF_CLEAR = WALL_H   # 6 u: a roof stands at least this far over the tread
ROOF_NZ = 0.17        # a roof face is more than 80 deg off upright (a wall is no roof)
ROOFED = 0.9          # an EQTZ stair is indoor with this share of its treads roofed
ROOF_PTS = 400        # tread faces sampled per stair, at most
ROOF_CHUNK = 20000    # candidate roof faces per pass


# ---------------------------------------------------------------------------
# Zones
# ---------------------------------------------------------------------------

def _names(arc: PfsArchive) -> list:
    return [f.name for f in arc.files]


def indoor_share(verts: np.ndarray, faces: np.ndarray) -> float:
    """Ceiling area over floor area: the smaller of the up- and down-facing level
    areas over the larger (``stair_survey.load_eqg`` takes the larger as floor)."""
    n = ss._normals(verts, faces)
    area = np.linalg.norm(n, axis=1)
    nz = n[:, 2] / np.maximum(area, 1e-12)
    up, down = area[nz > LEVEL_NZ].sum(), area[nz < -LEVEL_NZ].sum()
    return float(min(up, down) / max(up, down, 1e-9))


def eqg_zones(eq_path: Path) -> list:
    """Every stock ``.eqg`` with a ``.ter`` zone mesh or an ``EQTZ`` ZON (its
    ``.dat`` terrain), by name, housing left out."""
    out = []
    for p in sorted(eq_path.glob("*.eqg")):
        if p.stem.startswith(NOT_DUNGEONS):
            continue
        try:
            arc = PfsArchive.from_file(p)
        except Exception:      # not an archive this reader opens
            continue
        if any(n.lower().endswith(".ter") for n in _names(arc)) or ss.eqtz_zon(arc) is not None:
            out.append(p.stem)
    return out


def _zon(eq_path: Path, zone: str, arc: PfsArchive):
    for n in _names(arc):
        if n.lower().endswith(".zon"):
            try:
                return ZonFile.from_bytes(arc.get(n))
            except ValueError:
                pass
    loose = eq_path / f"{zone}.zon"
    if loose.exists():
        try:
            return ZonFile.from_bytes(loose.read_bytes())
        except ValueError:     # the EQTZ text format
            return None
    return None


def load_eqg_placed(eq_path: Path, zone: str):
    """``stair_survey.load_eqg``'s zone with the ZON's placed objects added (their
    collidable faces, so never passable). Returns (zone, indoor share, objects
    placed, objects whose model the archive lacks, is it ``EQTZ``). An ``EQTZ``
    zone is ``stair_survey.load_eqtz``'s, its indoor share the underground share
    of its models' floor (reported only: its stairs are judged one by one, by
    :func:`roof_share`)."""
    arc = PfsArchive.from_file(eq_path / f"{zone}.eqg")
    if not any(n.lower().endswith(".ter") for n in _names(arc)) and ss.eqtz_zon(arc) is not None:
        st = {}
        z = ss.load_eqtz(eq_path, zone, st)       # the terrain and its placed models
        return z, st["underground"], st["placed"], st["missing"], True
    z = ss.load_eqg(eq_path, zone)
    share = indoor_share(z.verts, z.faces)
    zon = _zon(eq_path, zone, arc)
    if zon is None:
        return z, share, 0, 0, False
    models, missing, placed = {}, 0, []
    names = {n.lower(): n for n in _names(arc)}
    for obj in zon.objects:
        fname = zon.models[obj.model_id] if 0 <= obj.model_id < len(zon.models) else ""
        key = fname.lower()
        if key.endswith(".ter"):
            continue
        if key not in models:
            try:
                models[key] = TerFile.from_bytes(arc.get(names[key]), key) if key in names \
                    else None
            except ValueError:
                models[key] = None
        if models[key] is None:
            missing += 1
            continue
        placed.append(Placed(obj.name, fname, models[key], obj.x, obj.y, obj.z,
                             obj.yaw, obj.pitch, obj.roll, obj.scale))
    tris = [world_triangles(p) for p in placed]
    tris = [t for t in tris if len(t)]
    if not tris:
        return z, share, len(placed), missing, False
    t = np.concatenate(tris)
    base = len(z.verts)
    verts, faces = ss._weld(np.concatenate([z.verts, t.reshape(-1, 3)]),
                            np.concatenate([z.faces, base + np.arange(3 * len(t)).reshape(-1, 3)]))
    z = ss.Zone(z.name, verts, faces, np.concatenate([z.passable, np.zeros(len(t), bool)]),
                np.concatenate([z.material, np.full(len(t), "", object)]), z.floors_up,
                z.water, z.water_boxes)
    return z, share, len(placed), missing, False


# ---------------------------------------------------------------------------
# Stairs with their chains
# ---------------------------------------------------------------------------

def stair_chains(tr: list, steps: dict) -> list:
    """``stair_survey.stairs``, each with its ``chain`` (tread indices, bottom up).

    A step whose upper tread's mean height isn't above its lower one's (a tread
    whose contact edge stands higher than its area-weighted middle) is dropped:
    ``stairs`` walks its chain back through such a pair forever (thenest)."""
    steps = {k: m for k, m in steps.items() if tr[k[1]].z > tr[k[0]].z}
    measure = ss._measure

    def keep(tr_, steps_, chain, room):
        return measure(tr_, steps_, chain, room) | {"chain": list(chain)}

    ss._measure = keep
    try:
        return ss.stairs(tr, steps)
    finally:
        ss._measure = measure


# ---------------------------------------------------------------------------
# The roof
# ---------------------------------------------------------------------------

def roof_share(z, tr: list, chain: list) -> float:
    """The share of the stair's tread area under a solid roof: its inner treads'
    faces (the end floors when it has none), each by its area, roofed when a face
    neither passable nor within ``ROOF_NZ`` of upright, nor a tread of the stair
    itself (a switchback's upper flight is no roof over its lower one), lies over
    its middle ``ROOF_CLEAR`` u or more above it (the terrain over a crypt, a
    vault, a house's roof), at any height."""
    ts = chain[1:-1] or chain
    fi = np.concatenate([tr[t].faces for t in ts])
    own = np.zeros(len(z.faces), bool)
    own[np.concatenate([tr[t].faces for t in chain])] = True
    tri = z.verts[z.faces[fi]]
    pts = tri.mean(1)
    w = 0.5 * np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
    if len(pts) > ROOF_PTS:                                # a big tread: an even subsample
        k = np.linspace(0, len(pts) - 1, ROOF_PTS).astype(np.int64)
        pts, w = pts[k], w[k]
    T = z.verts[z.faces]
    n = ss._normals(z.verts, z.faces)
    flat = np.abs(n[:, 2]) > ROOF_NZ * np.maximum(np.linalg.norm(n, axis=1), 1e-12)
    lo, hi = pts[:, :2].min(0), pts[:, :2].max(0)
    keep = np.nonzero(~z.passable & ~own & flat & (T[:, :, :2].max(1) >= lo).all(1) &
                      (T[:, :, :2].min(1) <= hi).all(1) &
                      (T[:, :, 2].max(1) >= pts[:, 2].min() + ROOF_CLEAR))[0]
    roofed = np.zeros(len(pts), bool)
    for s in range(0, len(keep), ROOF_CHUNK):
        t = T[keep[s:s + ROOF_CHUNK]]
        ins = _inside(pts, t)                              # (P, T)
        p, j = np.nonzero(ins & ~roofed[:, None])
        if not len(p):
            continue
        # The face's height over each point it covers (its plane).
        a, b, c = t[j, 0], t[j, 1], t[j, 2]
        nn = np.cross(b - a, c - a)
        zf = a[:, 2] - (nn[:, 0] * (pts[p, 0] - a[:, 0]) + nn[:, 1] * (pts[p, 1] - a[:, 1])) / nn[:, 2]
        roofed[p[zf >= pts[p, 2] + ROOF_CLEAR]] = True
    return float(w[roofed].sum() / max(w.sum(), 1e-12))


# ---------------------------------------------------------------------------
# The well
# ---------------------------------------------------------------------------

def _edges(verts: np.ndarray, faces: np.ndarray):
    """A face set's free edges sampled every ``EDGE_STEP`` u: points (K, 2) and their
    outward normals in plan (K, 2)."""
    e = np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]])
    own = np.tile(np.arange(len(faces)), 3)
    key = np.sort(e, 1)
    _u, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True)
    b = cnt[inv.reshape(-1)] == 1
    e, own = e[b], own[b]
    p0, p1 = verts[e[:, 0], :2], verts[e[:, 1], :2]
    d = p1 - p0
    ln = np.linalg.norm(d, axis=1)
    ok = ln > 1e-6
    p0, p1, d, ln, own = p0[ok], p1[ok], d[ok], ln[ok], own[ok]
    n = np.stack([d[:, 1], -d[:, 0]], 1) / ln[:, None]
    cen = verts[faces[own]].mean(1)[:, :2]
    n[((cen - p0) * n).sum(1) > 0] *= -1                  # away from the face
    k = np.maximum(1, np.round(ln / EDGE_STEP).astype(np.int64))
    rep = np.repeat(np.arange(len(p0)), k)
    t = np.concatenate([(np.arange(m) + 0.5) / m for m in k])
    return p0[rep] + d[rep] * t[:, None], n[rep]


def _inside(pts: np.ndarray, tri: np.ndarray) -> np.ndarray:
    """(P, T) bool: point in each plan triangle (edges included)."""
    a, b, c = tri[:, 0, :2], tri[:, 1, :2], tri[:, 2, :2]

    def side(u, v):
        return ((v[None, :, 0] - u[None, :, 0]) * (pts[:, None, 1] - u[None, :, 1]) -
                (v[None, :, 1] - u[None, :, 1]) * (pts[:, None, 0] - u[None, :, 0]))
    s1, s2, s3 = side(a, b), side(b, c), side(c, a)
    eps = 1e-9
    neg = (s1 < -eps) | (s2 < -eps) | (s3 < -eps)
    pos = (s1 > eps) | (s2 > eps) | (s3 > eps)
    return ~(neg & pos)


def _barrier(p: np.ndarray, q: np.ndarray, z0: np.ndarray, tri: np.ndarray) -> np.ndarray:
    """Per gap p -> q (plan, (K, 2)) over a floor at ``z0`` (K,): how high the faces
    ``tri`` (T, 3, 3) that cross it close it from ``z0`` up, without a break (u)."""
    hs = np.arange(PROBE_DZ, PROBE_TOP + 1e-9, PROBE_DZ)
    out = np.zeros(len(p))
    if not len(tri) or not len(p):
        return out
    tmin, tmax = tri[:, :, :2].min(1), tri[:, :, :2].max(1)
    zlo, zhi = tri[:, :, 2].min(1), tri[:, :, 2].max(1)
    for k in range(len(p)):
        lo, hi = np.minimum(p[k], q[k]), np.maximum(p[k], q[k])
        near = np.nonzero((tmax[:, 0] >= lo[0]) & (tmin[:, 0] <= hi[0]) &
                          (tmax[:, 1] >= lo[1]) & (tmin[:, 1] <= hi[1]) &
                          (zhi > z0[k]) & (zlo < z0[k] + PROBE_TOP))[0]
        if not len(near):
            continue
        t = tri[near]
        d = q[k] - p[k]
        L = float(np.hypot(*d))
        if L < 1e-9:
            continue
        u = d / L
        nrm = np.array([-u[1], u[0]])
        s = (t[:, :, :2] - p[k]) @ nrm                    # (T, 3) signed off the line
        a = (t[:, :, :2] - p[k]) @ u / L                  # (T, 3) along the gap, 0..1
        # Each crossing face meets the gap's vertical plane in a segment: its two ends
        # are where the face's edges cross the line.
        pa = np.full((len(t), 3), np.nan)
        pz = np.full((len(t), 3), np.nan)
        for e, (i, j) in enumerate(((0, 1), (1, 2), (2, 0))):
            si, sj = s[:, i], s[:, j]
            cross = (si * sj <= 0) & ~((si == 0) & (sj == 0))
            w = np.where(cross, si / np.where(si - sj == 0, 1, si - sj), 0.0)
            pa[cross, e] = (a[:, i] + w * (a[:, j] - a[:, i]))[cross]
            pz[cross, e] = (t[:, i, 2] + w * (t[:, j, 2] - t[:, i, 2]))[cross]
        ok = np.isfinite(pa).sum(1) >= 2
        if not ok.any():
            continue
        pa, pz = pa[ok], pz[ok]
        amin, amax = np.nanmin(pa, 1), np.nanmax(pa, 1)
        hit = (amax >= 0) & (amin <= 1)                   # the face crosses the gap itself
        if not hit.any():
            continue
        za, zb = np.nanmin(pz[hit], 1), np.nanmax(pz[hit], 1)
        h = z0[k] + hs
        cov = ((za[None, :] <= h[:, None] + 1e-6) & (zb[None, :] >= h[:, None] - 1e-6)).any(1)
        brk = np.nonzero(~cov)[0]
        out[k] = hs[brk[0] - 1] if len(brk) and brk[0] > 0 else (0.0 if len(brk) else PROBE_TOP)
    return out


def _walk(tr: list, contacts: dict, chain: list, i: int) -> np.ndarray:
    """The walk's heading on ``chain[i]`` in plan: across its riser up (or, at the top,
    the one onto it), as ``stair_survey._heading`` reads a riser line."""
    a, b = (chain[i], chain[i + 1]) if (chain[i], chain[i + 1]) in contacts \
        else (chain[i - 1], chain[i])
    return ss._heading(contacts[(a, b)], tr[b].centroid)


def well(z, tr: list, contacts: dict, chain: list) -> dict:
    """The stair's well: its well edges, their gaps and barrier heights, and its class.
    ``contacts`` is ``stair_survey.treads``' steps (riser contact points)."""
    # The lanes: the inner treads, landings left out (a flight climbing past its own
    # landing's side is not two lanes across a well).
    mid = set(chain[1:-1])
    inner = [t for t in chain[1:-1] if tr[t].width < ss.LANDING]
    inner_set = set(inner)
    pos = {t: i for i, t in enumerate(chain)}
    landing_at = [pos[t] for t in mid - inner_set]
    tf = [(t, z.verts[z.faces[tr[t].faces]]) for t in chain]
    tri_all = np.concatenate([f for _t, f in tf])
    own = np.concatenate([np.full(len(f), t) for t, f in tf])
    pts, nrm, src = [], [], []
    for t in inner:
        p, n = _edges(z.verts, z.faces[tr[t].faces])
        # A side looks across the walk; a riser edge looks along it, at the next
        # tread of its own flight (overlapping placed treads would read as a well).
        side = np.abs(n @ _walk(tr, contacts, chain, pos[t])) <= SIDE_COS
        pts.append(p[side])
        nrm.append(n[side])
        src.append(np.full(int(side.sum()), t))
    if not pts:
        return {"edge": 0.0}
    pts, nrm, src = np.concatenate(pts), np.concatenate(nrm), np.concatenate(src)
    looks = np.arange(LOOK_STEP, REACH + 1e-9, LOOK_STEP)
    hit_t = np.full(len(pts), -1)
    hit_q = np.zeros((len(pts), 2))
    for s in looks:
        todo = np.nonzero(hit_t == -1)[0]
        if not len(todo):
            break
        look = pts[todo] + nrm[todo] * s
        ins = _inside(look, tri_all)                      # (P, T)
        for r in range(len(todo)):
            a = src[todo[r]]
            cand = [b for b in np.unique(own[ins[r]]) if b != a and b in mid]
            if not cand:
                continue
            # The first other tread of the stair the look passes over ends it: the
            # other side of a well, or (a neighbour on the walk, a tread at its own
            # height, the landing its own flight leads to or from) no well. The end
            # floors don't: a well may open onto the room below. Where treads stack
            # in plan, the nearest in height is the one it meets.
            b = min(cand, key=lambda c: abs(tr[c].z - tr[a].z))
            lo_, hi_ = sorted((pos[a], pos[b]))
            ok = abs(pos[b] - pos[a]) > 1 and abs(tr[b].z - tr[a].z) >= ss.RISER_MIN and \
                (b in inner_set or any(lo_ < i < hi_ for i in landing_at))
            hit_t[todo[r]] = b if ok else -2
            hit_q[todo[r]] = look[r]
    # A lane over or under the tread (it reaches back over the edge) is a stacked
    # flight, not one across a well: nothing opens between them.
    faces_of = {t: f for t, f in tf}
    for i in np.nonzero(hit_t >= 0)[0]:
        back = (pts[i] - nrm[i] * STACK_IN)[None]
        if _inside(back, faces_of[hit_t[i]]).any():
            hit_t[i] = -3
    k = np.nonzero(hit_t >= 0)[0]
    edge = len(k) * EDGE_STEP / 2                         # each gap seen from both sides
    if edge < MIN_WELL:
        return {"edge": float(edge)}
    z0 = np.array([max(tr[src[i]].z, tr[hit_t[i]].z) for i in k])
    p0 = pts[k] - nrm[k] * INSET
    q0 = hit_q[k]
    gap = np.linalg.norm(q0 - pts[k], axis=1)
    lo = np.minimum(p0, q0).min(0) - 1
    hi = np.maximum(p0, q0).max(0) + 1
    T = z.verts[z.faces]
    keep = ~z.passable & (T[:, :, :2].max(1) >= lo).all(1) & (T[:, :, :2].min(1) <= hi).all(1)
    bar = _barrier(p0, q0, z0, T[keep])
    cls = np.where(bar >= WALL_H, "walled", np.where(bar >= RAIL_H, "railed", "open"))
    c = Counter(cls.tolist())
    return {"edge": float(edge), "gap": [round(float(x), 2) for x in gap],
            "barrier": [round(float(x), 2) for x in bar],
            "shares": {k_: round(c[k_] / len(cls), 3) for k_ in CLASSES},
            "class": max(CLASSES, key=lambda k_: (c[k_], -CLASSES.index(k_)))}


# ---------------------------------------------------------------------------
# Survey
# ---------------------------------------------------------------------------

def survey_zone(z, roof: bool = False, counts: dict = None) -> list:
    """Every switchback and spiral stair in zone ``z``, with its well; with ``roof``,
    each with its :func:`roof_share` too (``roof``), and ``counts`` (when given)
    gets ``stairs`` and ``roofed``: every stair the zone has, of any shape, and
    those with at least ``ROOFED`` of their treads roofed."""
    floor, slope, area = ss.floor_info(z)
    tr, steps = ss.treads(z, floor, slope, area)
    out = []
    every = stair_chains(tr, steps)
    if roof and counts is not None:
        counts["stairs"] = len(every)
        counts["roofed"] = sum(roof_share(z, tr, s["chain"]) >= ROOFED for s in every)
    for s in every:
        # Shelves and beams stacked a hand apart read as treads; a stair is a climb
        # the walker makes, every riser within its step-up.
        if s["shape"] not in SHAPES or max(s["risers"]) > STEP_UP:
            continue
        w = well(z, tr, steps, s["chain"])
        out.append({"shape": s["shape"], "rise": round(float(s["rise"]), 1),
                    "at": [round(float(v), 1) for v in s["at"]],
                    "footprint": [round(float(v), 1) for v in s["footprint"]],
                    "risers": len(s["risers"]), "well": w})
        if roof:
            out[-1]["roof"] = round(roof_share(z, tr, s["chain"]), 3)
    return out


def _pcts(v):
    return ss._pcts(v)


def wells_block(rows: list) -> dict:
    """The ``stair_wells`` block of ``styles/dungeon.json``."""
    out = {"source": "scripts/stair_well_survey.py (step 177 task 1; EQTZ zones step 185, their stairs "
                     "kept under a solid roof step 194): "
                     "switchback and spiral stairs in stock dungeons; a stair's well is walled, "
                     "railed or open by the "
                     f"barrier across most of its well edge (wall >= {WALL_H:g} u, rail >= "
                     f"{RAIL_H:g} u over the higher lane); percentiles p10/p50/p90"}
    for fmt in ("eqg", "s3d", "all"):
        rs = [r for r in rows if fmt in ("all", r["format"]) and not r.get("error")]
        st = [(r["zone"], s) for r in rs for s in r["stairs"]]
        wl = [(zn, s) for zn, s in st if "class" in s["well"]]
        c = Counter(s["well"]["class"] for _z, s in wl)
        out[fmt] = {
            "zones": len(rs),
            "zones_with_stairs": sum(bool(r["stairs"]) for r in rs),
            "stairs": len(st),
            "shapes": dict(sorted(Counter(s["shape"] for _z, s in st).items())),
            "with_well": len(wl),
            "counts": {k: c[k] for k in CLASSES},
            "share": ({k: round(c[k] / len(wl), 2) for k in CLASSES} if wl else None),
            "gap": _pcts([g for _z, s in wl for g in s["well"]["gap"]]),
            "barrier": _pcts([b for _z, s in wl for b in s["well"]["barrier"]]),
        }
        if fmt == "all":
            continue
        out[fmt]["wells"] = [
            {"zone": zn, "shape": s["shape"], "rise": s["rise"], "at": s["at"],
             "class": s["well"]["class"], "edge": s["well"]["edge"],
             "gap_p50": round(float(np.median(s["well"]["gap"])), 1),
             "barrier_p50": round(float(np.median(s["well"]["barrier"])), 1)}
            for zn, s in wl]
    return out


def write_style(path: Path, block: dict) -> None:
    """Merge ``block`` into the style profile at ``path`` as ``stair_wells``."""
    prof = json.loads(path.read_text()) if path.exists() else {}
    prof["stair_wells"] = block
    path.write_bytes((json.dumps(prof, indent=2) + "\n").encode("utf-8"))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--eq-path", type=Path)
    ap.add_argument("--eqg", default=None,
                    help="these .eqg zones (comma-separated); default every indoor one")
    ap.add_argument("--s3d", default=",".join(ss.ZONES),
                    help="these .s3d dungeons; default stair_survey's, '' for none")
    ap.add_argument("--json", type=Path, help="write the per-zone results here")
    ap.add_argument("--style", type=Path, help="merge the stair_wells block into this profile")
    ap.add_argument("--from-json", type=Path, help="read an earlier --json instead of measuring")
    a = ap.parse_args(argv)
    if a.from_json:
        rows = json.loads(a.from_json.read_text())["rows"]
    else:
        if a.eq_path is None:
            ap.error("--eq-path is required unless --from-json")
        rows = []
        eqg = eqg_zones(a.eq_path) if a.eqg is None else [x for x in a.eqg.split(",") if x]
        for zone in eqg:
            try:
                z, share, nobj, miss, eqtz = load_eqg_placed(a.eq_path, zone)
            except Exception as e:  # noqa: BLE001  a zone this reader can't open
                print(f"{zone:18s} eqg error: {type(e).__name__}: {e}")
                rows.append({"zone": zone, "format": "eqg", "error": str(e), "stairs": []})
                continue
            if eqtz:
                # A text zone's terrain is open sky: its stairs are judged one by one,
                # indoor under a solid roof; it is a dungeon when one of any shape is.
                n = {}
                st = survey_zone(z, roof=True, counts=n)
                kept = [s for s in st if s["roof"] >= ROOFED]
                note = (f"EQTZ, underground {share:.2f}; {n['roofed']} of {n['stairs']} stairs "
                        f"roofed; {len(kept)} of {len(st)} switchback or spiral roofed")
                if not n["roofed"]:
                    print(f"{zone:18s} eqg no roofed stair ({note}), skipped")
                    continue
                rows.append({"zone": zone, "format": "eqg", "eqtz": True,
                             "underground": round(share, 2), "objects": nobj,
                             "objects_missing": miss, "stairs_all": n["stairs"],
                             "roofed_all": n["roofed"], "unroofed": len(st) - len(kept),
                             "stairs": kept})
                _print(zone, "eqg", kept, note)
                continue
            if share < INDOOR:
                print(f"{zone:18s} eqg outdoor (indoor share {share:.2f}), skipped")
                continue
            st = survey_zone(z)
            rows.append({"zone": zone, "format": "eqg", "indoor": round(share, 2),
                         "objects": nobj, "objects_missing": miss, "stairs": st})
            _print(zone, "eqg", st, f"indoor {share:.2f}, {nobj} objects ({miss} missing)")
        for zone in [x for x in a.s3d.split(",") if x]:
            try:
                z = ss.load_s3d(a.eq_path, zone)
            except Exception as e:  # noqa: BLE001  a zone missing from this install
                print(f"{zone:18s} s3d error: {type(e).__name__}: {e}")
                continue
            st = survey_zone(z)
            rows.append({"zone": zone, "format": "s3d", "stairs": st})
            _print(zone, "s3d", st, "")
    block = wells_block(rows)
    print()
    for fmt in ("eqg", "s3d", "all"):
        b = block[fmt]
        print(f"{fmt}: {b['zones']} dungeons ({b['zones_with_stairs']} with switchback or spiral "
              f"stairs), {b['stairs']} stairs {b['shapes']}, {b['with_well']} with a well: "
              f"{b['counts']} share {b['share']}")
        print(f"  gap {b['gap']}\n  barrier {b['barrier']}")
    if a.json:
        a.json.write_text(json.dumps({"rows": rows, "block": block}, indent=1))
    if a.style:
        write_style(a.style, block)
        print(f"stair_wells block written to {a.style}")
    return 0


def _print(zone, fmt, st, note):
    wl = [s for s in st if "class" in s["well"]]
    print(f"{zone:18s} {fmt} {len(st):3d} stairs, {len(wl)} wells "
          f"{dict(Counter(s['well']['class'] for s in wl))} {note}")
    for s in wl:
        w = s["well"]
        print(f"    {s['shape']:10s} rise {s['rise']:6.1f} at {tuple(s['at'])} edge {w['edge']:.0f} "
              f"gap p50 {np.median(w['gap']):.1f} barrier p50 {np.median(w['barrier']):.1f} "
              f"-> {w['class']} {w['shares']}")


if __name__ == "__main__":
    raise SystemExit(main())
