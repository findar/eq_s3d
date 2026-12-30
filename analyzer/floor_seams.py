"""
analyzer/floor_seams.py
-----------------------
Floor seams between built and natural ground, each by its cause (step 278's design,
follow-up 5; written as a test in step 284, moved here in step 291 so a sweep or the walk
gate can report it, S-291-Req-1).

A seam is where a laid (``built``) floor material meets a ``natural`` one underfoot. Each
must have a cause: ``cover`` (the built side wears a covered material a cause put there),
``door`` (on a doorway's line) or ``slope`` (natural ground tilting up off the laid floor).
Anything else is ``off``: a seam a player would see in the middle of a floor for no reason.

An outdoor dungeon (step 297, S-297-Req-1) is judged on the mesh its build ships
(:func:`seam_mesh`): the host terrain with the Mouth, the rooms, the corridors and the Tunnel.
The Tunnel's door into its room and the Mouth's opening at the portal are its doorways
(:func:`doorways`); the host ground's blend faces read as natural ground, so a fade between
two grounds is never a seam (:func:`ground_kinds`).
"""

from __future__ import annotations

import math
from typing import Dict, List, NamedTuple, Optional, Tuple

from generators.covered import floor_covers
from generators.textures.library import DOORWAY_PREFIX, covered_parts, kind
from generators.transitions import _doorways
from generators.zone_spec import ZoneSpec

#: Raster cell (u) of the floor seam check, how far up two ground faces may sit and still meet
#: (a slope's rise over one cell stays under it), and the floor's steepest face (step 278's
#: survey: ground faces within 75 degrees of level).
SEAM_CELL = 1.0
SEAM_DZ = 1.5
SEAM_UP = 0.2588          # cos 75 degrees
SEAM_STOREY = 4.0
#: On a door line: no farther from a doorway's line (its span across) than a corridor's end
#: floor stands into the room (2 u) and half a cell.
ON_DOOR = 2.5
#: A slope break: the natural ground's face tilts this far from the laid floor's.
SLOPE_BREAK = 5.0
DOOR, SLOPE, COVER, OFF = "door", "slope", "cover", "off"
#: The classes in report order (a sweep's columns, S-294-Req-1).
CLASSES = (DOOR, COVER, SLOPE, OFF)
#: The material of a timber rail (``generators.stonework.TIMBER``, which a check may not import).
RAIL_TIMBER = f"{DOORWAY_PREFIX}wall_wood_trimsheet_wall"


class FloorSeam(NamedTuple):
    """One floor seam: its class, its cell count, the (x, y, z) of its middle, the materials
    on it (sorted names) and how many of its cells sit on a slope break. A ramp starts at its
    door's wall plane (step 256), so a real build's slope breaks lie on door lines and their
    seams class as ``door`` (step 291's hunt); ``sloped`` keeps the break visible there."""
    kind: str
    cells: int
    middle: Tuple[float, float, float]
    materials: List[str]
    sloped: int = 0


#: Side (in seam cells) of the blocks :func:`_ground_cells` keeps natural faces by: only a
#: natural face whose box shares a block with a built face's (one cell round) can meet it.
NEAR_BLOCK = 8


def ground_kinds(name: str) -> Optional[str]:
    """What material *name* is underfoot for the seam check: ``kind``'s answer, or for a
    host ground's blend (``<low>2<high>``, step 268, both natural) ``natural``: a fade from
    one ground to another is the host's own blend, never a floor seam, while such a face
    meeting a laid floor still is one. ``None`` for a liquid or a name nothing reads."""
    if name.startswith("liquid_"):
        return None
    k = kind(name)
    if k:
        return k
    for i, ch in enumerate(name):
        if ch == "2" and 0 < i < len(name) - 1:
            if kind(name[:i]) == "natural" and kind(name[i + 1:]) == "natural":
                return "natural"
    return None


def _ground_cells(mb, meeting: bool = False):
    """Every up-facing face of a built or natural material (no liquid) rastered into
    ``SEAM_CELL`` columns: (i, j) -> [(material, z, normal, x, y)], x, y a point of the face
    in the column. *mb* is a ``MeshBuilder`` or a ``TerFile`` (an outdoor dungeon's,
    :func:`seam_mesh`): both name their materials, vertices and triangles alike. A natural
    face far from every built one can't make a seam, so it is left out before it is rastered
    (an outdoor dungeon's host terrain, step 297): the seams come out the same.

    All faces are worked at once as numpy arrays (step 300, S-300-Req-1; LESSONS, "never
    reintroduce a per-cell Python loop"): each face's cells, in face order then i then j, and
    each cell's point at the first of an offset list inside the face, as the per-face loop found
    them. With *meeting*, only the points :func:`floor_seams` can pair are kept (:func:`_meets`),
    in the same order: the seams come out the same."""
    import numpy as np

    kinds = {}
    for m in mb.materials:
        # A timber rail's flat tops are no floor (step 497): a clear ridge keeps everyone off.
        k = None if m.name == RAIL_TIMBER else ground_kinds(m.name)
        if k:
            kinds[m.index] = k
    cells: Dict[Tuple[int, int], list] = {}
    V = np.array([(v.x, v.y, v.z) for v in mb.vertices], dtype=float).reshape(-1, 3)
    P = np.array([(p.material, p.v1, p.v2, p.v3) for p in mb.polygons if p.material in kinds],
                 dtype=np.int64).reshape(-1, 4)
    if not len(P):
        return cells, kinds
    built = np.array([kinds[m] == "built" for m in P[:, 0].tolist()], bool)
    xy = V[P[:, 1:], :2] / SEAM_CELL                         # (faces, 3 corners, 2)
    xy_lo, xy_hi = xy.min(axis=1), xy.max(axis=1)
    _f, bi, bj = _rects(np.floor((xy_lo[built] - 1) / NEAR_BLOCK).astype(np.int64),
                        np.floor((xy_hi[built] + 1) / NEAR_BLOCK).astype(np.int64))
    nat = np.flatnonzero(~built)
    f, ni, nj = _rects(np.floor(xy_lo[nat] / NEAR_BLOCK).astype(np.int64),
                       np.floor(xy_hi[nat] / NEAR_BLOCK).astype(np.int64))
    hits = np.isin(_key(ni, nj), _key(bi, bj))
    keep = built.copy()
    keep[nat[np.unique(f[hits])]] = True
    P, built = P[keep], built[keep]

    a, b, c = V[P[:, 1]], V[P[:, 2]], V[P[:, 3]]
    n = np.cross(b - a, c - a)
    size = np.linalg.norm(n, axis=1)       # bit for bit the per-face norm (einsum is not)
    d = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1])
    with np.errstate(divide="ignore", invalid="ignore"):
        up = (size >= 1e-9) & (n[:, 2] / size >= SEAM_UP) & (np.abs(d) >= 1e-12)
    P, built, a, b, c, n, size, d = P[up], built[up], a[up], b[up], c[up], n[up], size[up], d[up]
    n = n / size[:, None]
    if meeting:
        # Faces first, by NEAR_BLOCK blocks: a face whose box (one cell round) shares no block
        # with a face of the other kind within SEAM_DZ of its heights has no point to pair.
        zlo = np.minimum(np.minimum(a[:, 2], b[:, 2]), c[:, 2]) - 1e-3
        zhi = np.maximum(np.maximum(a[:, 2], b[:, 2]), c[:, 2]) + 1e-3
        flo, fhi = np.minimum(np.minimum(a, b), c)[:, :2], np.maximum(np.maximum(a, b), c)[:, :2]
        f, bi, bj = _rects(np.floor((flo / SEAM_CELL - 1) / NEAR_BLOCK).astype(np.int64),
                           np.floor((fhi / SEAM_CELL + 1) / NEAR_BLOCK).astype(np.int64))
        near = np.zeros(len(P), bool)
        near[f[_meets(bi, bj, built[f], zlo[f], zhi[f])]] = True
        P, built, a, b, c, n, d = P[near], built[near], a[near], b[near], c[near], n[near], d[near]
    lo = np.floor(np.minimum(np.minimum(a, b), c)[:, :2] / SEAM_CELL).astype(np.int64)
    hi = np.floor(np.maximum(np.maximum(a, b), c)[:, :2] / SEAM_CELL).astype(np.int64)
    f, gx, gy = _rects(lo, hi)
    if meeting:
        # Only a cell a face of the other kind reaches (in it or beside it, its height span
        # within SEAM_DZ) can hold a pair: the rest are not rastered.
        zlo = np.minimum(np.minimum(a[:, 2], b[:, 2]), c[:, 2]) - 1e-3
        zhi = np.maximum(np.maximum(a[:, 2], b[:, 2]), c[:, 2]) + 1e-3
        sel = _meets(gx, gy, built[f], zlo[f], zhi[f])
        f, gx, gy = f[sel], gx[sel], gy[sel]
    # Per-face terms of the barycentric weights, the same subtractions the per-face loop made.
    e1, e2, e3, e4 = b[:, 1] - c[:, 1], c[:, 0] - b[:, 0], c[:, 1] - a[:, 1], a[:, 0] - c[:, 0]
    rows = np.arange(len(f))
    x, y, z = np.zeros(len(f)), np.zeros(len(f)), np.zeros(len(f))
    hit = np.zeros(len(f), bool)
    for ox, oy in ((0.5, 0.5), (0.05, 0.05), (0.95, 0.05), (0.05, 0.95), (0.95, 0.95)):
        k = f[rows]
        px, py = (gx[rows] + ox) * SEAM_CELL, (gy[rows] + oy) * SEAM_CELL
        cx, cy = px - c[k, 0], py - c[k, 1]
        l1 = (e1[k] * cx + e2[k] * cy) / d[k]
        l2 = (e3[k] * cx + e4[k] * cy) / d[k]
        inside = (l1 >= -1e-9) & (l2 >= -1e-9) & (1 - l1 - l2 >= -1e-9)
        l1, l2, k = l1[inside], l2[inside], k[inside]
        r = rows[inside]
        x[r], y[r] = px[inside], py[inside]
        z[r] = l1 * a[k, 2] + l2 * b[k, 2] + (1 - l1 - l2) * c[k, 2]
        hit[r] = True
        rows = rows[~inside]
    f, gx, gy, x, y, z = f[hit], gx[hit], gy[hit], x[hit], y[hit], z[hit]
    if meeting:
        sel = _meets(gx, gy, built[f], z, z)
        f, gx, gy, x, y, z = f[sel], gx[sel], gy[sel], x[sel], y[sel], z[sel]
    normals = list(n)
    mats = P[:, 0].tolist()
    for k, i, j, xk, yk, zk in zip(f.tolist(), gx.tolist(), gy.tolist(), x.tolist(), y.tolist(), z.tolist()):
        cells.setdefault((i, j), []).append((mats[k], zk, normals[k], xk, yk))
    return cells, kinds


def _meets(i, j, own, zlo, zhi):
    """Which rows (cell (i, j), kind *own* True for built, heights *zlo*..*zhi*) have a row of
    the other kind in their cell or a cell beside it whose heights come within ``SEAM_DZ``:
    every row :func:`floor_seams` can pair, and a few more (each cell's heights are taken as
    one span). Rows sorted by cell and found with ``searchsorted``, no loop over rows."""
    import numpy as np

    keep = np.zeros(len(i), bool)
    if not len(i):
        return keep
    i0, j0 = i.min() - 1, j.min() - 1
    span = int(j.max() - j0) + 2              # a margin so j +- 1 stays in its row
    key = (i - i0) * span + (j - j0)
    for side in (True, False):
        mine, other = own == side, own != side
        if not mine.any() or not other.any():
            continue
        ko = key[other]
        order = np.argsort(ko, kind="stable")
        ks = ko[order]
        starts = np.flatnonzero(np.r_[True, ks[1:] != ks[:-1]])
        cells = ks[starts]
        zmin = np.minimum.reduceat(zlo[other][order], starts)
        zmax = np.maximum.reduceat(zhi[other][order], starts)
        km = key[mine]
        lo, hi = zlo[mine] - SEAM_DZ - 1e-6, zhi[mine] + SEAM_DZ + 1e-6
        got = np.zeros(len(km), bool)
        for s in (0, span, -span, 1, -1):
            q = km + s
            at = np.minimum(np.searchsorted(cells, q), len(cells) - 1)
            got |= (cells[at] == q) & (zmin[at] <= hi) & (zmax[at] >= lo)
        keep[mine] = got
    return keep


def _rects(lo, hi):
    """Every integer (i, j) of each box ``lo[k]..hi[k]`` (inclusive, (n, 2) arrays), as three
    flat arrays: the box's index k, i and j; box by box, then i, then j (``meshgrid``'s
    ``ij`` order)."""
    import numpy as np

    w = hi[:, 0] - lo[:, 0] + 1
    h = hi[:, 1] - lo[:, 1] + 1
    cnt = w * h
    f = np.repeat(np.arange(len(lo)), cnt)
    k = np.arange(int(cnt.sum())) - np.repeat(np.cumsum(cnt) - cnt, cnt)
    return f, lo[f, 0] + k // h[f], lo[f, 1] + k % h[f]


def _key(i, j):
    """One int64 per (i, j) pair, for ``np.isin``: cells and blocks sit well inside 2**31."""
    return (i << 32) + j


def doorways(spec: ZoneSpec):
    """Every doorway of *spec* a seam may lie on, as ``generators.transitions._doorways``
    gives them; an outdoor dungeon adds its Tunnel's door into its room (the wall plane,
    the Tunnel's width) and the Mouth's opening at the portal (step 297): where the
    dungeon's floor ends and the host's ground begins."""
    ways = list(_doorways(spec))
    from generators.outdoor_dungeon import (DUNGEON_KEY, Entrance, _Grid, area_world,
                                            is_outdoor_dungeon, mouth_geometry)
    if is_outdoor_dungeon(spec):
        e = Entrance.from_dict(spec.wilderness[DUNGEON_KEY]["entrance"])
        t = area_world(spec).terrain
        g = mouth_geometry(_Grid.of(t.heights, t.origin, t.res), e)
        ways.append(("tunnel_0", e.room_id, e.axis, e.wall, g.door[0], g.door[1], 0.0))
        ways.append(("tunnel_0", "", e.axis, g.portal, min(g.opening), max(g.opening), 0.0))
    return ways


def seam_mesh(spec: ZoneSpec):
    """The mesh a build of *spec* ships, for :func:`floor_seams`: ``build_mesh``'s for a
    dungeon (the builder keeps only the TER), the outdoor backend's merged TER for an outdoor
    dungeon (step 297): host terrain, Mouth, rooms, corridors and Tunnel. Building it opens
    the Tunnel's wall in its room's ``open_walls``, as the build itself does."""
    from generators.geometry import build_mesh
    from generators.outdoor_dungeon import build_outdoor_dungeon_ter, is_outdoor_dungeon

    if is_outdoor_dungeon(spec):
        return build_outdoor_dungeon_ter(spec, spec.name or "seams", 2)
    return build_mesh(spec)


def _walled(spec: ZoneSpec, ways, pa, pb) -> bool:
    """Whether a wall stands between ground points *pa* and *pb*: one is in a room's box and
    the other out of it, and the line between them crosses the box's edge off its doors."""
    for r in spec.rooms:
        (x0, y0, z0), (x1, y1, z1) = r.bounds
        if not (z0 - SEAM_DZ <= min(pa[2], pb[2]) and max(pa[2], pb[2]) <= z1):
            continue
        ina = x0 <= pa[0] <= x1 and y0 <= pa[1] <= y1
        inb = x0 <= pb[0] <= x1 and y0 <= pb[1] <= y1
        if ina == inb:
            continue
        mx, my = (pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2
        through = any(rid == r.id and abs((mx if axis == 0 else my) - plane) <= SEAM_CELL + 1e-6
                      and c0 - SEAM_CELL <= (my if axis == 0 else mx) <= c1 + SEAM_CELL
                      for _cid, rid, axis, plane, c0, c1, _depth in ways)
        if not through:
            return True
    return False


def floor_seams(spec: ZoneSpec, mb) -> List[FloorSeam]:
    """Every floor seam between a built and a natural material in a build, by kind (step 278's
    design, follow-up 5): ``cover`` where the built side is a covered material in one of its
    room's covers (the cause put it there), ``door`` on a doorway's line, ``slope`` where the
    natural ground tilts up from the laid floor, ``off`` anywhere else. Ground faces are
    rastered into columns (as step 249 and step 280 rastered theirs); two faces of the two
    kinds in one column, or in neighbouring columns, within ``SEAM_DZ`` of each other and with
    no wall between, mark a seam cell; touching cells make one seam. A seam cell is on a slope
    break when the two faces of a pair that marked it tilt ``SLOPE_BREAK`` apart: judged per
    pair, as a cell on a seam's edge holds one side only (step 291: judged per cell, no seam
    whose edge cells held one material could ever be ``slope``). *mb* is a ``MeshBuilder``
    or the TER an outdoor dungeon ships (:func:`seam_mesh`, step 297)."""
    import numpy as np

    cells, kinds = _ground_cells(mb, meeting=True)
    names = {m.index: m.name for m in mb.materials}
    ways = doorways(spec)
    seam: Dict[Tuple[int, int, int], dict] = {}    # (i, j, storey) -> {material: (normal, point)}
    breaks = set()      # seam cells of a pair whose two faces tilt apart: a slope break
    # Sorted, here and below: the answer depends on the seams, not on the order cells are met in.
    for (i, j), items in sorted(cells.items()):
        for nb in ((i, j), (i + 1, j), (i, j + 1)):
            for a in items:
                for b in cells.get(nb, ()):
                    if kinds[a[0]] == kinds[b[0]] or abs(a[1] - b[1]) > SEAM_DZ:
                        continue
                    pa, pb = (a[3], a[4], a[1]), (b[3], b[4], b[1])
                    if _walled(spec, ways, pa, pb):
                        continue
                    tilt = math.degrees(math.acos(min(1.0, float(a[2] @ b[2]))))
                    for (ci, cj), q in (((i, j), a), (nb, b)):
                        key = (ci, cj, int(math.floor(q[1] / SEAM_STOREY)))
                        seam.setdefault(key, {}).setdefault(q[0], (q[2], (q[3], q[4], q[1])))
                        if tilt >= SLOPE_BREAK:
                            breaks.add(key)
    covers = [c for cs in floor_covers(spec).values() for c in cs]
    left, out = set(seam), []
    for start in sorted(seam):              # each run from its least cell
        if start not in left:
            continue
        left.remove(start)
        stack, run = [start], []
        while stack:
            c = stack.pop()
            run.append(c)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        k = (c[0] + dx, c[1] + dy, c[2] + dz)
                        if k in left:
                            left.remove(k)
                            stack.append(k)
        run.sort()                          # the middle's sum, in one order
        mats = {m for c in run for m in seam[c]}
        built = {m for m in mats if kinds[m] == "built"}
        pts = np.array([seam[c][m][1] for c in run for m in sorted(seam[c])])
        mid = tuple(round(float(v), 1) for v in pts.mean(axis=0))

        def in_cover(c):
            x, y = (c[0] + 0.5) * SEAM_CELL, (c[1] + 0.5) * SEAM_CELL
            return any(cv.material in {names[m] for m in seam[c]}
                       and (cv.rect is None or (cv.rect[0] - SEAM_CELL <= x <= cv.rect[2] + SEAM_CELL
                                                and cv.rect[1] - SEAM_CELL <= y <= cv.rect[3] + SEAM_CELL))
                       for cv in covers)

        def on_door(c):
            x, y = (c[0] + 0.5) * SEAM_CELL, (c[1] + 0.5) * SEAM_CELL
            for _cid, _rid, axis, plane, c0, c1, depth in ways:
                along = max(abs((x if axis == 0 else y) - plane) - depth, 0.0)
                across = y if axis == 0 else x
                if math.hypot(along, max(c0 - across, across - c1, 0.0)) <= ON_DOOR:
                    return True
            return False

        if all(covered_parts(names[m]) for m in built) and all(in_cover(c) for c in run
                                                               if any(kinds[m] == "built" for m in seam[c])):
            what = COVER
        elif all(on_door(c) for c in run):
            what = DOOR
        elif all(c in breaks for c in run):
            what = SLOPE
        else:
            what = OFF
        out.append(FloorSeam(what, len(run), mid, sorted(names[m] for m in mats), sum(c in breaks for c in run)))
    return out


def seam_counts(seams) -> Dict[str, int]:
    """How many seams of *seams* fall in each class, every class in ``CLASSES`` order (0 where
    none): what a sweep prints per build (S-294-Req-1)."""
    out = {k: 0 for k in CLASSES}
    for s in seams:
        out[s[0]] += 1
    return out


def format_counts(counts: Dict[str, int]) -> str:
    """``seam_counts`` as one line, ``door 3 cover 1 slope 0 off 0``, with ``OFF!`` after it
    when any seam is ``off``."""
    line = " ".join(f"{k} {counts.get(k, 0)}" for k in CLASSES)
    return line + ("  OFF!" if counts.get(OFF) else "")
