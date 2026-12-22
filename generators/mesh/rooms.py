"""Rooms and walls: a room's shell and walls, outline rooms, wall bands, caps, courses
and door surrounds.

The functions of ``geometry.MeshBuilder``'s rooms and walls family (re-architecture phase 5,
step 1), each taking the builder first as ``mb``; ``MeshBuilder`` keeps each name as an alias.
They read ``generators.geometry``'s names inside their bodies, when they run, so a test that
patches one still reaches them, and call the builder's other methods through ``mb``.
"""

from __future__ import annotations

import functools
import math
import struct
from dataclasses import replace
from typing import TYPE_CHECKING, Dict, List, Sequence, Tuple

if TYPE_CHECKING:
    from ..geometry import Polygon
    from ..zone_spec import RoomSpec, ZoneSpec


def _f32(x: float) -> float:
    """``x`` as the zone file keeps it, a 32-bit float."""
    return struct.unpack("<f", struct.pack("<f", x))[0]


@functools.lru_cache(maxsize=1 << 18)
def _f32_hundredths(x: float) -> Tuple[int, int]:
    """``x`` in hundredths as the walk gate rounds the zone file's float32 corners, read as
    float64 (times 100, then to even) and as float32 (times 100 in float32): both, since a
    reader may hold either."""
    return round(_f32(x) * 100.0), round(_f32(_f32(x) * 100.0))


def _add_room_wall(mb, room: RoomSpec, side: str, a: float, b: float,
                   lo: float, hi: float, wall_mat: int) -> None:
    """One inward-facing rectangle of a room wall, spanning a..b along the
    wall (a < b) and lo..hi in Z. Corner order matches the whole-wall quads
    so an uncut wall is byte-identical to the historic build."""
    (x0, y0, _), (x1, y1, _) = room.bounds
    if side == "S":     # y = y0, normal +Y
        mb.add_quad((a, y0, lo), (a, y0, hi), (b, y0, hi), (b, y0, lo),
                    normal=(0, 1, 0), material=wall_mat)
    elif side == "N":   # y = y1, normal -Y
        mb.add_quad((b, y1, lo), (b, y1, hi), (a, y1, hi), (a, y1, lo),
                    normal=(0, -1, 0), material=wall_mat)
    elif side == "W":   # x = x0, normal +X
        mb.add_quad((x0, b, lo), (x0, b, hi), (x0, a, hi), (x0, a, lo),
                    normal=(1, 0, 0), material=wall_mat)
    else:               # "E": x = x1, normal -X
        mb.add_quad((x1, a, lo), (x1, a, hi), (x1, b, hi), (x1, b, lo),
                    normal=(-1, 0, 0), material=wall_mat)


def _band_walls(mb, room: RoomSpec, spec: ZoneSpec, start: int) -> None:
    """Paint the room's walls in bands on the one flat wall (S-453), as a wall rises from
    a plinth to a cornice: ``room.wall_base`` on the lower part, a ``room.wall_trim``
    course capping it (a brick shelf), the room's wall above, and a ``room.wall_cap``
    trim along the wall's top under the ceiling (``_cap_walls``). Every wall face of the
    room's own wall material from polygon ``start`` on is cut at the band's lines into
    pieces on the same plane; only their textures change.

    The base's top is ``WALL_BASE_SHARE`` of the wall's height over the room's floor
    (``WALL_BASE_MIN`` to ``WALL_BASE_MAX`` u). A base of block texture (the dungeon's
    own brick) keeps the world mapping of the walls round it and the band's lines snap to
    its joints, so the courses run on unbroken and the shelf stands on a joint. The wall
    above starts a whole tile at the shelf's top, so its rows stand whole on the shelf."""
    from ..geometry import (
        Polygon, WALL_BASE_MAX, WALL_BASE_MIN, WALL_BASE_SHARE, WALL_TRIM, _clip_z, _courses_per_tile)
    base = getattr(room, "wall_base", "") or ""
    if base not in spec.materials:
        mb._cap_walls(room, spec, start)
        return
    trim = getattr(room, "wall_trim", "") or ""
    wall_mat = mb.material_id(spec.materials[room.wall_material])
    base_mat = mb.material_id(spec.materials[base])
    trim_mat = mb.material_id(spec.materials[trim]) if trim in spec.materials else None
    (_, _, z0), (_, _, z1) = room.bounds
    top = z0 + min(max(WALL_BASE_SHARE * (z1 - z0), WALL_BASE_MIN), WALL_BASE_MAX, 0.5 * (z1 - z0))
    depth = WALL_TRIM if trim_mat is not None else 0.0
    cut = top - depth
    courses = _courses_per_tile(base)
    if courses:
        # The base ends on a joint of the dungeon's brick; the shelf stands on it.
        course = 1.0 / (courses * mb._uv_scale[base_mat])
        cut = max(round(cut / course), math.ceil((z0 + 1.0) / course)) * course
        top = cut + depth
    s_wall = mb._uv_scale[wall_mat]
    bands = [(-math.inf, cut, base_mat)]
    if trim_mat is not None:
        bands.append((cut, top, trim_mat))
    bands.append((top, math.inf, wall_mat))
    kept: List[Polygon] = []
    corners = set()
    for poly in mb.polygons[start:]:
        vs = [mb.vertices[i] for i in (poly.v1, poly.v2, poly.v3)]
        zs = [v.z for v in vs]
        own = poly.material == wall_mat
        steep = all(abs(v.nz) <= 0.7 for v in vs)
        if own and steep and min(zs) >= top - 1e-6:
            # Wholly above the shelf: the wall's own texture, a whole tile at the shelf.
            ids = []
            for v in vs:
                ids.append(len(mb.vertices))
                mb.vertices.append(replace(v, v=(top - v.z) * s_wall))
            kept.append(Polygon(ids[0], ids[1], ids[2], poly.material, poly.flags))
            continue
        # Any other wall face of the room crossing the lines (a mouth's, a jamb's) is cut on
        # them too, its own texture kept, so every edge it shares with the bands is split
        # alike: no T-junction, no edge with one face.
        crosses = any(min(zs) < line - 1e-6 and max(zs) > line + 1e-6 for line in (cut, top))
        if not steep or min(zs) >= top - 1e-6 or not (own or crosses):
            kept.append(poly)
            continue
        for lo, hi, mat in bands:
            if not own:
                mat = poly.material
            piece = _clip_z(vs, lo, hi)
            if len(piece) < 3:
                continue
            k = mb._uv_scale[mat] / s_wall if own else 1.0
            ids = []
            for v in piece:
                if own and mat == trim_mat:
                    u, w = v.u * k, (top - v.z) / depth
                elif own and mat == wall_mat:
                    u, w = v.u, (top - v.z) * s_wall
                else:
                    u, w = v.u * k, v.v * k
                if min(abs(v.z - cut), abs(v.z - top)) < 1e-6:
                    corners.add((round(v.x, 6), round(v.y, 6), round(v.z, 6)))
                ids.append(len(mb.vertices))
                mb.vertices.append(replace(v, u=u, v=w))
            for j in range(1, len(ids) - 1):
                kept.append(Polygon(ids[0], ids[j], ids[j + 1], mat, poly.flags))
    mb.polygons[start:] = kept
    if corners:
        # A line's new corner on a wall's foot that runs up a ramp lies inside the edge the
        # wall shares with that floor: the floor takes it too, so no edge is left with one
        # face (an open seam the walk gate turns away).
        mb._close_cuts(start, -1, sorted(corners), skip=set())
    mb._cap_walls(room, spec, start)


def _cap_walls(mb, room: RoomSpec, spec: ZoneSpec, start: int) -> None:
    """A ``room.wall_cap`` trim ``WALL_CAP`` u deep along the top of the room's walls, where
    they meet the ceiling (S-453), as a cornice: it follows the wall's top edge where the
    ceiling slopes or curves, and covers whatever part of the wall's pattern the ceiling
    cuts off. Each flat wall's top edge is found from its faces (the highest of them along
    the wall); its faces are cut at the line ``WALL_CAP`` under that edge, and at the
    edge's bends where the cut needs them. The trim's ``v`` runs down from the edge."""
    from ..geometry import Polygon, WALL_CAP, _clip_keep
    cap = getattr(room, "wall_cap", "") or ""
    if cap not in spec.materials:
        return
    import numpy as np
    wall_mat = mb.material_id(spec.materials[room.wall_material])
    cap_mat = mb.material_id(spec.materials[cap])
    # One cap tile is as wide as the cap is deep, so a patterned cornice (a course of
    # bone ends) keeps its shapes square whatever the room's texel density; a plain
    # profile reads the same at any width.
    k = 1.0 / (mb._uv_scale[wall_mat] * WALL_CAP)
    # The room's own wall faces, grouped by the flat wall (plane) they lie on.
    # Only faces wholly in the room's Box: a wall face that runs on past it (up a shaft,
    # into the room beside) is left whole, as the walk gate reads the room by its Box.
    (bx0, by0, bz0), (bx1, by1, bz1) = room.bounds
    tol = 0.05
    groups: Dict[Tuple, List[int]] = {}
    for i in range(start, len(mb.polygons)):
        p = mb.polygons[i]
        if p.material != wall_mat:
            continue
        a, b, c = (mb.vertices[j] for j in (p.v1, p.v2, p.v3))
        if not all(bx0 - tol <= v.x <= bx1 + tol and by0 - tol <= v.y <= by1 + tol
                   and bz0 - tol <= v.z <= bz1 + tol for v in (a, b, c)):
            continue
        n = np.cross(np.array([b.x - a.x, b.y - a.y, b.z - a.z]), np.array([c.x - a.x, c.y - a.y, c.z - a.z]))
        h = math.hypot(n[0], n[1])
        if h < 1e-9 or abs(n[2]) > 0.7 * float(np.linalg.norm(n)):
            continue
        nx, ny = n[0] / h, n[1] / h
        key = (round(nx, 2), round(ny, 2), round(nx * a.x + ny * a.y, 1))
        groups.setdefault(key, []).append(i)
    out: Dict[int, List[Polygon]] = {}
    corners = set()
    for (nx, ny, _d), idx in groups.items():
        along = lambda v: -ny * v.x + nx * v.y          # noqa: E731
        faces = [[mb.vertices[j] for j in (mb.polygons[i].v1, mb.polygons[i].v2, mb.polygons[i].v3)]
                 for i in idx]
        spans = [(min(along(v) for v in f), max(along(v) for v in f)) for f in faces]

        def top_at(f, s):
            """The highest point of face *f* over ``along == s``."""
            best = -math.inf
            for m in range(3):
                p, q = f[m], f[(m + 1) % 3]
                sp, sq = along(p), along(q)
                if abs(sq - sp) < 1e-9:
                    if abs(s - sp) < 1e-6:
                        best = max(best, p.z, q.z)
                    continue
                t = (s - sp) / (sq - sp)
                if -1e-6 <= t <= 1 + 1e-6:
                    best = max(best, p.z + (q.z - p.z) * t)
            return best

        cuts = sorted({round(along(v), 4) for f in faces for v in f})
        lines = []                                       # (s0, s1, z at s0, slope)
        for s0, s1 in zip(cuts, cuts[1:]):
            if s1 - s0 < 1e-4:
                continue
            over = [f for f, (lo, hi) in zip(faces, spans) if lo <= s0 + 1e-6 and hi >= s1 - 1e-6]
            if not over:
                continue
            za = max(top_at(f, s0) for f in over)
            zb = max(top_at(f, s1) for f in over)
            slope = (zb - za) / (s1 - s0)
            if lines and abs(lines[-1][1] - s0) < 1e-6 and abs(lines[-1][3] - slope) < 1e-6 \
                    and abs(lines[-1][2] + lines[-1][3] * (s0 - lines[-1][0]) - za) < 1e-4:
                lines[-1] = (lines[-1][0], s1, lines[-1][2], slope)
            else:
                lines.append((s0, s1, za, slope))
        for i, f in zip(idx, faces):
            lo, hi = min(along(v) for v in f), max(along(v) for v in f)
            pieces: List[Tuple[List, int]] = []
            rest = []
            for s0, s1, za, slope in lines:
                if s1 <= lo + 1e-6 or s0 >= hi - 1e-6:
                    continue
                edge = lambda v, s0=s0, za=za, slope=slope: za + slope * (along(v) - s0)  # noqa: E731
                if all(v.z < edge(v) - WALL_CAP + 1e-6 for v in f):
                    continue
                part = f
                if s0 > lo + 1e-6:
                    part = _clip_keep(part, lambda v, s0=s0: along(v) - s0)
                if s1 < hi - 1e-6:
                    part = _clip_keep(part, lambda v, s1=s1: s1 - along(v))
                if not part:
                    continue
                upper = _clip_keep(part, lambda v, e=edge: v.z - (e(v) - WALL_CAP))
                lower = _clip_keep(part, lambda v, e=edge: (e(v) - WALL_CAP) - v.z)
                if upper:
                    pieces.append(([replace(v, u=v.u * k, v=max(0.0, edge(v) - v.z) / WALL_CAP)
                                    for v in upper], cap_mat))
                if lower:
                    rest.append(lower)
            if not pieces:
                continue
            # The part of the face outside every bend's span that the cap reaches keeps its
            # place too: cut the face at the spans' ends it crosses and keep what lies out.
            covered = [(max(s0, lo), min(s1, hi)) for s0, s1, za, slope in lines
                       if not (s1 <= lo + 1e-6 or s0 >= hi - 1e-6)]
            ends = sorted({e for c_ in covered for e in c_} | {lo, hi})
            for e0, e1 in zip(ends, ends[1:]):
                if any(c0 <= e0 + 1e-6 and c1 >= e1 - 1e-6 for c0, c1 in covered):
                    continue
                part = _clip_keep(_clip_keep(f, lambda v, e0=e0: along(v) - e0), lambda v, e1=e1: e1 - along(v))
                if part:
                    rest.append(part)
            pieces += [(r, wall_mat) for r in rest]
            polys = []
            for vs_, mat in pieces:
                ids = []
                for v in vs_:
                    corners.add((round(v.x, 6), round(v.y, 6), round(v.z, 6)))
                    ids.append(len(mb.vertices))
                    mb.vertices.append(v)
                for j in range(1, len(ids) - 1):
                    polys.append(Polygon(ids[0], ids[j], ids[j + 1], mat, mb.polygons[i].flags))
            out[i] = polys
    if not out:
        return
    new: List[Polygon] = []
    for i in range(start, len(mb.polygons)):
        new.extend(out.get(i, [mb.polygons[i]]))
    mb.polygons[start:] = new
    # The cut's new corners on edges the cap shares with the ceiling and the walls beside it.
    mb._close_cuts(start, -1, sorted(corners), skip=set())
    mb._drop_slivers(start)


def _hole_edges(mb, start, axis, at, along, c0, c1, top, floor, cap_mat, tol=0.05):
    """The edges ``(c0, c1, top)`` of the hole a doorway leaves in a flat wall: the
    corridor's own (*c0*, *c1*, *top*) widened to the nearest wall faces beside and over
    it, so a splayed mouth's wider hole is framed from its own edges. A side with no wall
    face near (within ``SURROUND_MAX * 2``) keeps the corridor's edge."""
    from ..geometry import SURROUND_MAX
    mid, reachd = (c0 + c1) / 2, SURROUND_MAX * 2
    left, right, over = [], [], []
    for p in mb.polygons[start:]:
        if p.material == cap_mat:
            continue
        vs = [mb.vertices[j] for j in (p.v1, p.v2, p.v3)]
        if not all(abs((v.x if axis == 0 else v.y) - at) <= tol for v in vs):
            continue
        a0, a1 = min(along(v) for v in vs), max(along(v) for v in vs)
        z0, z1 = min(v.z for v in vs), max(v.z for v in vs)
        if z0 < top - tol and z1 > floor + tol:
            if a1 <= mid + tol and a1 > c0 - reachd:
                left.append(a1)
            elif a0 >= mid - tol and a0 < c1 + reachd:
                right.append(a0)
        if a0 < mid < a1 and z0 > floor + tol and z0 < top + reachd:
            over.append(z0)
    return (min(c0, max(left)) if left else c0, max(c1, min(right)) if right else c1,
            max(top, min(over)) if over else top)


def _wall_courses(mb, start, axis, at, along, mid, skip, cols, sur_mat, tol=0.05):
    """The wall's courses at a doorway, for a frame laid in the wall's own masonry: a
    function ``q(z)`` giving the frame-texture course index (whole numbers on the wall's
    bed joints) at height *z*, and ``dq/dz``; ``None`` where no wall face on the plane
    near *mid* shows how its texture runs."""
    best = None
    for p in mb.polygons[start:]:
        if p.material in skip:
            continue
        vs = [mb.vertices[j] for j in (p.v1, p.v2, p.v3)]
        if not all(abs((v.x if axis == 0 else v.y) - at) <= tol for v in vs):
            continue
        m = [[along(v), v.z, 1.0] for v in vs]
        det = (m[0][0] * (m[1][1] - m[2][1]) - m[0][1] * (m[1][0] - m[2][0])
               + (m[1][0] * m[2][1] - m[2][0] * m[1][1]))
        if abs(det) < 1e-6:
            continue
        gap = min(abs(along(v) - mid) for v in vs)
        if best is None or gap < best[0]:
            best = (gap, vs, p.material)
    if best is None:
        return None
    _, vs, mat = best
    import numpy as np
    a, b_, c = np.linalg.solve(np.array([[along(v), v.z, 1.0] for v in vs]),
                               np.array([v.v for v in vs]))
    k = cols * mb._uv_scale[sur_mat] / mb._uv_scale[mat]
    return None if abs(b_) < 1e-9 else (lambda z: k * (a * mid + b_ * z + c), k * b_)


def _set_walls(mb, room: RoomSpec, spec: ZoneSpec, start: int) -> None:
    """Lay the room's wall's matched tiles (the user, Dec 19; ``textures/matched.py``):
    a frieze course round the room just over its door heads (``room.wall_frieze``) and a
    carved panel in each stretch of wall wide enough between its doors and corners
    (``room.wall_panel``). Each piece covers exactly the carved rows of its tile and its
    UVs are the wall's own shifted by whole courses (and, a panel, along the wall), so its
    edges fall on the wall's bed joints and the wall's texel density is kept; the wall's
    faces of the room's own material from polygon ``start`` on are cut round them."""
    from ..geometry import Polygon, SURROUND_HEAD, SURROUND_MAX, _clip_keep, _corridor_openings
    frieze_n = getattr(room, "wall_frieze", "") or ""
    panel_n = getattr(room, "wall_panel", "") or ""
    if frieze_n not in spec.materials and panel_n not in spec.materials:
        return
    from generators.textures.factory import matched_layout
    wall = spec.materials[room.wall_material]
    lay = matched_layout(room.wall_material, wall.color)
    if lay is None:
        return
    import numpy as np
    wall_mat = mb.material_id(wall)
    s = mb._uv_scale[wall_mat]
    pitch, off = lay["pitch"][0] / 256.0, lay["offset"][0] / 256.0       # in v units
    course = pitch / s                                                  # world units
    (bx0, by0, bz0), (bx1, by1, bz1) = room.bounds
    tol = 0.05
    planes = {"N": (1, by1), "S": (1, by0), "E": (0, bx1), "W": (0, bx0)}
    # Each side's own faces, and how its texture runs on it (``u``, ``v`` of along, z).
    maps = {}
    for side, (axis, at) in planes.items():
        along = (lambda v: v.y) if axis == 0 else (lambda v: v.x)       # noqa: E731
        for p in mb.polygons[start:]:
            if p.material != wall_mat:
                continue
            vs = [mb.vertices[j] for j in (p.v1, p.v2, p.v3)]
            if not all(abs((v.x if axis == 0 else v.y) - at) <= tol for v in vs):
                continue
            m = np.array([[along(v), v.z, 1.0] for v in vs])
            if abs(np.linalg.det(m)) < 1e-6:
                continue
            cu = np.linalg.solve(m, np.array([v.u for v in vs]))
            cv = np.linalg.solve(m, np.array([v.v for v in vs]))
            if abs(cv[1]) < 1e-9:
                continue
            maps[side] = (axis, at, along, cu, cv)
            break
    if not maps:
        return
    # Doors: the frieze runs over the highest head with its frame; panels keep clear of
    # every frame.
    openings = [(side, c0, c1, top) for _c, _e, side, c0, c1, top, _f in _corridor_openings(room, spec)]
    fw = SURROUND_MAX * SURROUND_HEAD
    sur = getattr(room, "door_surround", "") or ""
    if sur in spec.materials:
        from generators.textures.recipes import resolve
        rec = resolve(sur)
        laid = (rec.params.get("frame") or None) if rec is not None else None
        if laid:
            fw = laid["band"] / 256.0 / mb._uv_scale[mb.material_id(spec.materials[sur])]
    clear = max((top for *_x, top in openings), default=bz0) + 1.35 * fw + course
    wall_top = min(max(mb.vertices[j].z for p in mb.polygons[start:] if p.material == wall_mat
                       for j in (p.v1, p.v2, p.v3)
                       if abs((mb.vertices[j].x if axis == 0 else mb.vertices[j].y) - at) <= tol)
                   for axis, at, *_r in maps.values())
    # A joint's height on a side: v is a*along + b*z + c there; joints where v is on the
    # courses (``off`` + k ``pitch``, any tile).
    rects: Dict[str, List[Tuple]] = {}
    plane_faces: Dict[str, List] = {}
    f0, f1 = (y / 256.0 for y in lay["frieze"])
    p0, p1, x0, x1 = (y / 256.0 for y in lay["panel"])
    _ax, _at, along0, _cu, cv0 = next(iter(maps.values()))
    a_mid = ((bx0 + bx1) if _ax == 1 else (by0 + by1)) / 2
    up = -1.0 if cv0[1] < 0 else 1.0           # v's way as z rises

    def joint(z, way):
        """The wall's bed joint nearest *z* on its *way* (+1 at or over it, -1 at or
        under it), from v = ``off`` + k ``pitch``."""
        v = cv0[0] * a_mid + cv0[1] * z + cv0[2]
        k = (v - off) / pitch
        k = math.floor(k + 1e-6) if way * up < 0 else math.ceil(k - 1e-6)
        return (off + k * pitch - cv0[0] * a_mid - cv0[2]) / cv0[1]
    band = None
    if frieze_n in spec.materials:
        h = (f1 - f0) / s
        # Its lines keep clear of every height the wall's faces already have a corner at, so
        # no cut runs a hair beside one (a sliver the walk gate's 0.01 u rounding reads as a
        # seam): a course higher where one would.
        lines = {round(mb.vertices[j].z, 3) for p in mb.polygons[start:] if p.material == wall_mat
                 for j in (p.v1, p.v2, p.v3)}
        z_b = joint(clear, +1)
        for _ in range(4):
            if not any(0.0 < abs(z - l) < 0.03 for z in (z_b, z_b + h) for l in lines):
                break
            z_b = joint(z_b + course * 0.5, +1)
        if z_b + h <= wall_top - 0.5 * course:
            band = (z_b, z_b + h)
    panel_top = (band[0] if band else wall_top) - course
    ph, pw = (p1 - p0) / s, (x1 - x0) / s
    if panel_n in spec.materials and panel_top - (bz0 + course) >= ph:
        # Centred between the floor and the frieze, on a joint.
        mid = (bz0 + course + panel_top) / 2
        pz0 = joint(mid - ph / 2, -1)
        if pz0 < bz0 + course - 1e-6:
            pz0 = joint(bz0 + course, +1)
        if pz0 + ph > panel_top + 1e-6:
            pz0 = None
    else:
        pz0 = None
    if pz0 is not None:
        for side, (axis, at, along, cu, cv) in maps.items():
            lo_e, hi_e = (bx0, bx1) if axis == 1 else (by0, by1)
            cuts = sorted((c0 - 1.6 * fw, c1 + 1.6 * fw) for sd, c0, c1, _t in openings if sd == side)
            spans, cur = [], lo_e + course
            for a, b in cuts:
                if a > cur:
                    spans.append((cur, a))
                cur = max(cur, b)
            if hi_e - course > cur:
                spans.append((cur, hi_e - course))
            # Nothing standing near the wall in front of a panel (a pillar, a dais).
            near_f = []
            for f in getattr(room, "features", []) or []:
                pts = [(x, y) for x, y in f.plan]
                gap = min(abs((y if axis == 1 else x) - at) for x, y in pts)
                if gap < 1.5 * pw:
                    alo = [x if axis == 1 else y for x, y in pts]
                    near_f.append((min(alo) - course, max(alo) + course))
            for a, b in spans:
                n = int((b - a) // (pw * 2.5))
                if b - a < pw * 1.4 or n < 1:
                    continue
                step = (b - a) / n
                for k in range(n):
                    c = a + step * (k + 0.5)
                    r_ = (c - pw / 2, c + pw / 2, pz0, pz0 + ph)
                    if any(lo_f < r_[1] and hi_f > r_[0] for lo_f, hi_f in near_f):
                        continue
                    if not mb._wall_covers(plane_faces.setdefault(side, [
                            [mb.vertices[j] for j in (p.v1, p.v2, p.v3)] for p in mb.polygons[start:]
                            if p.material == wall_mat and all(abs(((mb.vertices[j].x if axis == 0 else mb.vertices[j].y)) - at) <= tol
                                                              for j in (p.v1, p.v2, p.v3))]), along, r_):
                        continue
                    rects.setdefault(side, []).append(r_)
    if band is None and not rects:
        return
    fr_mat = mb.material_id(spec.materials[frieze_n]) if band else None
    pa_mat = mb.material_id(spec.materials[panel_n]) if rects else None
    new: List[Polygon] = []          # faces left whole
    cut: List[Polygon] = []          # the pieces of the faces cut
    cut_p: List[Polygon] = []        # ... on a wall that takes a panel
    corners = set()
    cut_planes = set()
    for p in mb.polygons[start:]:
        vs = [mb.vertices[j] for j in (p.v1, p.v2, p.v3)]
        side = None
        fit = None
        if p.material == wall_mat and all(bx0 - tol <= v.x <= bx1 + tol and by0 - tol <= v.y <= by1 + tol
                                          for v in vs):
            for sd, (axis, at, *_r) in maps.items():
                if all(abs((v.x if axis == 0 else v.y) - at) <= tol for v in vs):
                    side = sd
                    break
            if side is None:
                # An angled wall (a cut corner): the frieze runs round it too.
                fit = mb._face_uv_fit(vs)
        if side is None and fit is None:
            new.append(p)
            continue
        if side is not None:
            axis, at, along, cu, cv = maps[side]
        else:
            axis, at = None, None
            along, cu, cv = fit
        pieces = []
        rest = [vs]
        zs_ = [v.z for v in vs]
        if band is not None and min(zs_) < band[1] - 1e-6 and max(zs_) > band[0] + 1e-6:
            z0_, z1_ = band
            nxt = []
            for part in rest:
                lo_ = _clip_keep(part, lambda v: z0_ - v.z)
                hi_ = _clip_keep(part, lambda v: v.z - z1_)
                over = _clip_keep(part, lambda v: v.z - z0_)
                mid_ = _clip_keep(over, lambda v: z1_ - v.z) if over else []
                nxt += [x for x in (lo_, hi_) if x]
                if mid_:
                    # The frieze's rows over the band: v shifted so its foot is row f1.
                    dv = f1 - (cv[0] * along(mid_[0]) + cv[1] * z0_ + cv[2])
                    pieces.append(([replace(v, v=v.v + dv) for v in mid_], fr_mat))
            rest = nxt
        for (a0, a1, z0_, z1_) in (rects.get(side, ()) if side is not None else ()):
            nxt = []
            for part in rest:
                if max(along(v) for v in part) <= a0 or min(along(v) for v in part) >= a1 \
                        or max(v.z for v in part) <= z0_ or min(v.z for v in part) >= z1_:
                    nxt.append(part)
                    continue
                inside = part
                for f in (lambda v: along(v) - a0, lambda v: a1 - along(v),
                          lambda v: v.z - z0_, lambda v: z1_ - v.z):
                    inside = _clip_keep(inside, f) if inside else inside
                if not inside:
                    nxt.append(part)
                    continue
                # Peel the rows over and under it first, then beside it within its rows,
                # so its sides are cut only as high as it is (never down to a sloping
                # foot, where the cut's corner would sit a rounding off the floor's).
                for f in (lambda v: z0_ - v.z, lambda v: v.z - z1_,
                          lambda v: a0 - along(v), lambda v: along(v) - a1):
                    out_ = _clip_keep(part, f)
                    if out_:
                        nxt.append(out_)
                    part = _clip_keep(part, lambda v, f=f: -f(v))
                    if not part:
                        break
                # The panel's rows and columns: v so its foot is row p1, u so its side
                # with the lower u is column x0.
                dv = p1 - (cv[0] * (a0 + a1) / 2 + cv[1] * z0_ + cv[2])
                u_lo = min(cu[0] * a0, cu[0] * a1) + cu[1] * (z0_ + z1_) / 2 + cu[2]
                du = x0 - u_lo
                pieces.append(([replace(v, u=v.u + du, v=v.v + dv) for v in inside], pa_mat))
            rest = nxt
        for part in rest:
            pieces.append((part, p.material))
        if len(pieces) == 1 and pieces[0][1] == p.material and len(pieces[0][0]) == 3:
            new.append(p)
            continue
        if axis is not None:
            # The cuts run beside the wall's own lines: the plane is welded.
            cut_planes.add((axis, at))
        # Only the corners the cuts made (on a band's or a panel's lines): the faces round
        # take those; the face's own corners they share already.
        zl = [z for z in (band or ())] + [z for r_ in (rects.get(side, ()) if side else ()) for z in r_[2:]]
        al = [a for r_ in (rects.get(side, ()) if side else ()) for a in r_[:2]]
        for vs_, mat in pieces:
            ids = []
            for v in vs_:
                if any(abs(v.z - z) < 1e-4 for z in zl) or any(abs(along(v) - a) < 1e-4 for a in al):
                    corners.add((round(v.x, 6), round(v.y, 6), round(v.z, 6)))
                ids.append(len(mb.vertices))
                mb.vertices.append(v)
            for j in range(1, len(ids) - 1):
                (cut_p if axis is not None and rects.get(side) else cut).append(
                    Polygon(ids[0], ids[j], ids[j + 1], mat, p.flags))
    # The faces left whole first, the cut pieces after them: the sliver pass reads only the
    # pieces, and the corner pass only the whole faces a cut line runs into.
    mb.polygons[start:] = new + cut + cut_p
    if corners:
        zl = list(band or ()) + [z for rs in rects.values() for r_ in rs for z in r_[2:]]
        boxes = [r_ for rs in rects.values() for r_ in rs]
        touch = set()
        for p in new:
            zs = [mb.vertices[j].z for j in (p.v1, p.v2, p.v3)]
            lo_z, hi_z = min(zs), max(zs)
            if any(lo_z + 1e-6 < z < hi_z - 1e-6 for z in zl) or \
                    any(lo_z < r_[3] + 1e-3 and hi_z > r_[2] - 1e-3 for r_ in boxes):
                touch.add(id(p))
        touch.update(id(p) for p in cut + cut_p)
        mb._close_cuts(start, -1, sorted(corners), skip=set(), only=touch)
    if cut_planes:
        mb._drop_slivers(start, sorted(cut_planes))


def _face_uv_fit(vs):
    """For a level-facing wall face *vs*: ``(along, cu, cv)``, how far a point lies along it
    and its ``u`` and ``v`` as ``c[0] * along + c[1] * z + c[2]``; ``None`` for a face
    that isn't upright or whose texture doesn't run up it."""
    import numpy as np
    a, b, c = vs
    n = np.cross([b.x - a.x, b.y - a.y, b.z - a.z], [c.x - a.x, c.y - a.y, c.z - a.z])
    ln = float(np.linalg.norm(n))
    if ln < 1e-9 or abs(n[2]) > 0.3 * ln:
        return None
    h = math.hypot(n[0], n[1])
    tx, ty = -n[1] / h, n[0] / h
    along = lambda v, tx=tx, ty=ty: tx * v.x + ty * v.y     # noqa: E731
    m = np.array([[along(v), v.z, 1.0] for v in vs])
    if abs(np.linalg.det(m)) < 1e-9:
        return None
    cu = np.linalg.solve(m, np.array([v.u for v in vs]))
    cv = np.linalg.solve(m, np.array([v.v for v in vs]))
    if abs(cv[1]) < 1e-9:
        return None
    return along, cu, cv


def _wall_covers(faces, along, rect) -> bool:
    """Whether *faces* (a wall plane's own faces, as corner lists) cover all of *rect*
    (``(a0, a1, z0, z1)``, along and up): no opening, corner or other face cuts into it."""
    from ..geometry import _clip_keep
    a0, a1, z0, z1 = rect
    got = 0.0
    for vs in faces:
        if max(along(v) for v in vs) <= a0 or min(along(v) for v in vs) >= a1 \
                or max(v.z for v in vs) <= z0 or min(v.z for v in vs) >= z1:
            continue
        part = vs
        for f in (lambda v: along(v) - a0, lambda v: a1 - along(v), lambda v: v.z - z0, lambda v: z1 - v.z):
            part = _clip_keep(part, f) if part else part
        if len(part) >= 3:
            pts = [(along(v), v.z) for v in part]
            got += abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))) / 2
    return got >= (a1 - a0) * (z1 - z0) * 0.995


def _on_course(q_at, dq, target, least):
    """The height of the wall's bed joint nearest *target* that is no lower than *least*."""
    qt = q_at(target)
    cands = [target + (n - qt) / dq for n in (math.floor(qt) - 1, math.floor(qt), math.ceil(qt), math.ceil(qt) + 1)]
    cands = [z for z in cands if z >= least - 1e-6]
    return min(cands, key=lambda z: abs(z - target)) if cands else target


def _surround_doors(mb, room: RoomSpec, spec: ZoneSpec, start: int) -> None:
    """A dressed stone surround round each doorway in a finished wall (S-453), as an
    opening in laid brick or stone is framed: jambs beside it and a head over it, painted
    on the room's own flat wall (``room.door_surround``), nothing added to its geometry.
    Every face of the room's wall planes from polygon ``start`` on, but the cap's, is cut
    on the surround's outline; the part inside takes the surround, laid from the head's
    top and, where its recipe turns it, round the door, a repeat to every ``length``
    frame widths along it so its stones and bricks come out the size of the wall's."""
    from ..geometry import (
        Polygon, SURROUND_EAR, SURROUND_HEAD, SURROUND_MAX, SURROUND_MIN, SURROUND_SHARE, SURROUND_SNAP,
        _clip_keep, _corridor_openings, breach_rim_end)
    sur = getattr(room, "door_surround", "") or ""
    if sur not in spec.materials:
        return
    sur_mat = mb.material_id(spec.materials[sur])
    from generators.textures.recipes import resolve
    rec = resolve(sur)
    # A frame whose bands run along it (an architrave, a casing) is turned on the jambs, so
    # its outer edge stays outermost and its bands run round the door; a block surround
    # stacks the same whichever way it runs.
    turn = bool(rec is not None and rec.params.get("turn"))
    # A turned frame's repeat runs ``length`` frame widths along it, so its stones and
    # bricks come out the size of the wall's own (the painter draws them that much finer
    # along the tile).
    reach = max(1, int(rec.params.get("length", 1))) if rec is not None and turn else 1
    # A frame laid in the wall's own masonry (``recipes.frame_params``) takes one course
    # of its texture across each jamb and the head, at the wall's own texel density: its
    # width is that course's, not a share of the opening's.
    laid = (rec.params.get("frame") or None) if rec is not None else None
    if laid:
        tex_unit = 1.0 / mb._uv_scale[sur_mat]          # world units per texture repeat
        course = laid["band"] / 256.0                       # one course, in texture units
    cap = getattr(room, "wall_cap", "") or ""
    cap_mat = mb.material_id(spec.materials[cap]) if cap in spec.materials else None
    (bx0, by0, bz0), (bx1, by1, bz1) = room.bounds
    planes = {"N": (1, by1), "S": (1, by0), "E": (0, bx1), "W": (0, bx0)}
    tol = 0.05
    corners = set()
    cut_planes = set()
    changed = False
    for _cor, _end, side, c0, c1, top, floor in _corridor_openings(room, spec):
        if side not in planes or c1 - c0 < 1.0:
            continue
        # A breach broke its hole through the wall (S-314): its rim is broken brick or rock,
        # with no frame laid round it.
        if (_cor.transition is not None and _cor.transition.form == "breach"
                and breach_rim_end(_cor, spec) == _end):
            continue
        axis, at = planes[side]
        along = (lambda v: v.y) if axis == 0 else (lambda v: v.x)       # noqa: E731
        # The frame stands round the hole the wall actually has, which a splayed corridor
        # mouth makes wider and taller than the corridor: its jambs and head start at the
        # hole's edges, not inside them where there is no wall to paint.
        c0, c1, top = mb._hole_edges(start, axis, at, along, c0, c1, top, floor, cap_mat)
        width = c1 - c0
        w0 = min(SURROUND_MAX, max(SURROUND_MIN, width * SURROUND_SHARE))
        w = width / max(1, round(width / w0))
        if w > SURROUND_MAX * 1.5:
            w = width / math.ceil(width / w0)
        # The head is a lintel resting on the jambs: deeper than a jamb is wide, and
        # bearing a little past each jamb's outer edge, as a head beam or stone sits on its
        # posts; the jambs' courses start at its underside.
        if laid:
            w = course * tex_unit
        # Laid masonry's head sits flush over its jambs, as a flat arch springs from them;
        # a profiled lintel bears a little past each jamb.
        hw, ear = (w, 0.0) if laid else (w * SURROUND_HEAD, w * SURROUND_EAR)
        lo, hi, zlo, zhi = c0 - w, c1 + w, floor - tol, top + hw
        courses = mb._wall_courses(start, axis, at, along, (c0 + c1) / 2,
                                   {cap_mat, sur_mat}, laid["cols"], sur_mat) if laid else None
        wall_courses = mb._wall_courses(start, axis, at, along, (c0 + c1) / 2,
                                        {cap_mat, sur_mat}, laid.get("wall_cols", laid["cols"]),
                                        sur_mat) if courses else None
        if wall_courses:
            # The head's top lands on one of the wall's own bed joints (its stones are larger
            # than the frame's), so no thin course of wall is left over it.
            zhi = mb._on_course(*wall_courses, top + w, top + 0.6 * w)
        elo, ehi = lo - ear, hi + ear
        along = (lambda v: v.y) if axis == 0 else (lambda v: v.x)       # noqa: E731
        # A cornice too low over the door to leave room for a whole lintel under it is
        # broken over the door, as a cornice is round a tall opening: the lintel rises
        # through it to the wall's head, and the jambs run up through it too.
        break_cap = False
        if laid and cap_mat is not None:
            capv = [v for p in mb.polygons[start:] if p.material == cap_mat
                    for v in (mb.vertices[p.v1], mb.vertices[p.v2], mb.vertices[p.v3])
                    if abs((v.x if axis == 0 else v.y) - at) <= tol and elo < along(v) < ehi]
            if capv and min(v.z for v in capv) < zhi - 1e-3:
                zhi = max(v.z for v in capv)
                break_cap = True
        # Where an edge would stop a hair short of a line the wall already has (its top, its
        # foot, the room's corner), it runs on to it: no thin strip of wall is left between
        # (its faces would be slivers).
        near = [[mb.vertices[j] for j in (p.v1, p.v2, p.v3)] for p in mb.polygons[start:]]
        near = [vs for vs in near if all(abs((v.x if axis == 0 else v.y) - at) <= tol for v in vs)
                and max(along(v) for v in vs) > elo and min(along(v) for v in vs) < ehi]
        if near:
            # A line just past the edge takes it out to that line; failing one, a line
            # just inside takes it in to that one, so the cut never runs a hair beside a line
            # already there (the faces past the head and jambs would be split into slivers).
            d = SURROUND_SNAP * w

            def snap(at_, lines, out, first=False):  # out: +1 past is higher, -1 lower
                past = [x for x in lines if 0 < (x - at_) * out < d]
                if past:
                    return max(past, key=lambda x: (x - at_) * out)
                short = [x for x in lines if 0 < (at_ - x) * out < d]
                if not short:
                    return at_
                # ``first``: the first line it meets coming in, not the farthest.
                return (min if first else max)(short, key=lambda x: (at_ - x) * out)
            zs = {v.z for vs in near for v in vs}
            # And the heights of the corners the walls beside it put on its line (a sloping
            # side wall's foot at the room's corner), which its own faces may not show.
            zs |= {v.z for p in mb.polygons[start:]
                   for v in (mb.vertices[p.v1], mb.vertices[p.v2], mb.vertices[p.v3])
                   if abs((v.x if axis == 0 else v.y) - at) <= tol
                   and elo - 1e-3 <= along(v) <= ehi + 1e-3}
            # And where a sloping edge crosses the frame's own sides (a stair's ceiling, a
            # sloping wall top): the cut there makes a corner at that height, which no
            # corner shows before it.
            for vs in near:
                for a_, b_ in ((vs[0], vs[1]), (vs[1], vs[2]), (vs[2], vs[0])):
                    la, lb = along(a_), along(b_)
                    if abs(lb - la) < 1e-6 or abs(b_.z - a_.z) < 1e-6:
                        continue
                    for x in (elo, ehi, lo, hi):
                        t = (x - la) / (lb - la)
                        if 0.0 < t < 1.0:
                            zs.add(a_.z + (b_.z - a_.z) * t)
            # The foot starts under the floor, so the frame reaches it everywhere. It comes
            # up only to the wall's lowest foot: an undulating floor puts its corners on the
            # line a hair apart (-192.0, -191.996), and a cut at the highest of them would
            # run along the foot a hair over the lower ones, a strip of slivers whose welds
            # left a room open up its corner (S-459, a temple room's chamfer at its doorway).
            zhi, zlo = snap(zhi, zs, +1), snap(zlo, zs, -1, first=True)
            ss = {along(v) for vs in near for v in vs}
            elo, ehi = snap(elo, ss, -1), snap(ehi, ss, +1)
            lo, hi = snap(lo, ss, -1), snap(hi, ss, +1)
            lo, hi = max(lo, elo), min(hi, ehi)
        wall_lines = sorted(ss) if near else []
        new: List[Polygon] = []
        for p in mb.polygons[start:]:
            vs = [mb.vertices[j] for j in (p.v1, p.v2, p.v3)]
            on = all(abs((v.x if axis == 0 else v.y) - at) <= tol for v in vs) \
                and all(bx0 - tol <= v.x <= bx1 + tol and by0 - tol <= v.y <= by1 + tol
                        and bz0 - tol <= v.z <= bz1 + tol for v in vs)
            if not on or (p.material == cap_mat and not break_cap) or p.material == sur_mat \
                    or max(along(v) for v in vs) <= elo + 1e-6 or min(along(v) for v in vs) >= ehi - 1e-6 \
                    or max(v.z for v in vs) <= zlo + 1e-6 or min(v.z for v in vs) >= zhi - 1e-6:
                new.append(p)
                continue
            # Peel off what lies outside the outline's box, side by side, and keep it as it
            # was; then, under the head, what lies past the jambs.
            pieces = []
            rest = vs
            for f_out, f_in in ((lambda v: elo - along(v), lambda v: along(v) - elo),
                                (lambda v: along(v) - ehi, lambda v: ehi - along(v)),
                                (lambda v: zlo - v.z, lambda v: v.z - zlo),
                                (lambda v: v.z - zhi, lambda v: zhi - v.z)):
                if not rest:
                    break
                out_part = _clip_keep(rest, f_out)
                if out_part:
                    pieces.append((out_part, p.material))
                rest = _clip_keep(rest, f_in)
            head = _clip_keep(rest, lambda v: v.z - top) if rest else []
            below = _clip_keep(rest, lambda v: top - v.z) if rest else []
            jamb = below
            for f_out, f_in in ((lambda v: lo - along(v), lambda v: along(v) - lo),
                                (lambda v: along(v) - hi, lambda v: hi - along(v))):
                if not jamb:
                    break
                out_part = _clip_keep(jamb, f_out)
                if out_part:
                    pieces.append((out_part, p.material))
                jamb = _clip_keep(jamb, f_in)
            if laid:
                # Over the opening a stone wall's flat arch of upright stones or a brick
                # wall's soldier course, whole stones or bricks across it; up each jamb
                # whole stones of one height from its foot to the head, long and short
                # by turns where the wall is stone (quoins, toothed into it).
                # Each kind of stone takes its own strip of the frame's texture.
                strips = laid["strips"]
                course_k = mb._uv_scale[sur_mat] / mb._uv_scale[p.material]

                def strip(name, x):
                    y0, y1 = strips[name]
                    return (y0 + (y1 - y0) * min(max(x, 0.0), 1.0)) / 256.0
                if head:
                    span_ = ehi - elo
                    if laid.get("lintel"):
                        run = span_ / max(1, round(span_ / tex_unit))
                    else:
                        cols = laid["cols"]
                        run = span_ / max(1, round(span_ * cols / tex_unit)) * cols
                    pieces.append(([replace(v, u=(along(v) - elo) / run,
                                            v=strip("head", (zhi - v.z) / (zhi - top))) for v in head],
                                   sur_mat))
                mid = (c0 + c1) / 2
                ws = ((strips["quoin"][1] - strips["quoin"][0]) / 256.0 * tex_unit
                      if "quoin" in strips and courses else 0.0)
                u_course = None
                joints: List[float] = []
                if courses:
                    q_at, dq = courses
                    # Whole stones of one height from the jamb's foot to the head, as near the
                    # frame's own course as fits: the frame's stones are larger than the
                    # wall's, so its joints don't follow the wall's anyway, and evened out
                    # no thin stone is left at the foot or under the head.
                    zb = zlo
                    n_st = max(1, round((top - zb) * abs(dq)))
                    qb = math.floor(q_at(zb))
                    sgn = 1.0 if dq > 0 else -1.0
                    # Bound now: the reveals call it after the loop has moved to the next door.
                    u_course = (lambda z, zb=zb, qb=qb, sgn=sgn, n_st=n_st, top=top:
                                (qb + sgn * n_st * (z - zb) / (top - zb)) / laid["cols"])
                    joints = [zb + k * (top - zb) / n_st for k in range(1, n_st)]
                for name, side_, part in (
                        ("jamb", -1, _clip_keep(jamb, lambda v: mid - along(v)) if jamb else []),
                        ("jamb2", 1, _clip_keep(jamb, lambda v: along(v) - mid) if jamb else [])):
                    if not part:
                        continue
                    x0 = lo if side_ < 0 else hi - w
                    inner = c0 if side_ < 0 else c1
                    slabs = [part]
                    if courses:
                        zmin, zmax = min(v.z for v in part), max(v.z for v in part)
                        lines = [z for z in joints if zmin + 0.1 < z < zmax - 0.1]
                        slabs = []
                        rest_ = part
                        for z_ in lines:
                            below_ = _clip_keep(rest_, lambda v, z_=z_: z_ - v.z)
                            if below_:
                                slabs.append(below_)
                            rest_ = _clip_keep(rest_, lambda v, z_=z_: v.z - z_)
                            if not rest_:
                                break
                        if rest_:
                            slabs.append(rest_)
                    for slab in slabs:
                        zc = (min(v.z for v in slab) + max(v.z for v in slab)) / 2
                        if courses:
                            # Every slab up the jamb on the one course line, whichever
                            # band of the wall (its base, the shelf over it, the wall
                            # above) it was cut from: each band's own texture runs from
                            # its own origin, so its v would shift the stones. A closer
                            # stretches one course over its slab.
                            u_of = lambda v: u_course(v.z)        # noqa: E731
                            n_course = math.floor(u_course(zc) * laid["cols"])
                        else:
                            u_of = lambda v: v.v * course_k          # noqa: E731
                            n_course = math.floor(q_at(zc)) if courses else 0
                        if ws > 0 and n_course % 2:
                            edge = inner + side_ * ws
                            # A corner of the slab a hair from the quoin's end takes the end
                            # to it, so the wall left beside the quoin is no sliver.
                            # So does a line the wall already has (the room's corner, the
                            # jamb's outer edge) that a triangle's own corners may not show.
                            near_ = [x for x in [*(along(v) for v in slab), lo, hi, *wall_lines]
                                     if 1e-6 < abs(x - edge) < 0.1]
                            if near_:
                                edge = min(near_, key=lambda x: abs(x - edge))
                            wall_ = _clip_keep(slab, lambda v: side_ * (along(v) - edge))
                            stone = _clip_keep(slab, lambda v: side_ * (edge - along(v)))
                            if wall_:
                                pieces.append((wall_, p.material))
                            if stone:
                                xs = edge if side_ < 0 else inner
                                pieces.append(([replace(v, u=u_of(v), v=strip("quoin", (along(v) - xs) / ws))
                                                for v in stone], sur_mat))
                        else:
                            pieces.append(([replace(v, u=u_of(v), v=strip(name, (along(v) - x0) / w))
                                            for v in slab], sur_mat))
                head = jamb = None
            span = hw if turn else w
            if head:
                pieces.append(([replace(v, u=(along(v) - elo) / (w * reach), v=(zhi - v.z) / span)
                                for v in head], sur_mat))
            if jamb and turn:
                mid = (c0 + c1) / 2
                left = _clip_keep(jamb, lambda v: mid - along(v))
                right = _clip_keep(jamb, lambda v: along(v) - mid)
                if left:
                    pieces.append(([replace(v, u=(top - v.z) / (w * reach), v=(along(v) - lo) / w)
                                    for v in left], sur_mat))
                if right:
                    pieces.append(([replace(v, u=(top - v.z) / (w * reach), v=(hi - along(v)) / w)
                                    for v in right], sur_mat))
            elif jamb:
                pieces.append(([replace(v, u=(along(v) - lo) / w, v=(top - v.z) / w) for v in jamb],
                               sur_mat))
            changed = True
            cut_planes.add((axis, at))
            if laid:
                span_ = ehi - elo
                mb._reveals[(_cor.id, _end)] = {
                    "axis": axis, "at": at, "out": 1.0 if side in "EN" else -1.0,
                    "c0": c0, "c1": c1, "top": top, "w": w, "elo": elo,
                    "run": span_ / max(1, round(span_ * laid["cols"] / tex_unit)) * laid["cols"],
                    "mat": sur_mat, "strips": laid["strips"], "cols": laid["cols"],
                    "courses": courses, "u_course": u_course}
            for vs_, mat in pieces:
                ids = []
                for v in vs_:
                    corners.add((round(v.x, 6), round(v.y, 6), round(v.z, 6)))
                    ids.append(len(mb.vertices))
                    mb.vertices.append(v)
                for j in range(1, len(ids) - 1):
                    new.append(Polygon(ids[0], ids[j], ids[j + 1], mat, p.flags))
        mb.polygons[start:] = new
    if changed:
        # The outline's new corners on edges its faces share with the walls round them.
        mb._close_cuts(start, -1, sorted(corners), skip=set())
        mb._drop_slivers(start, sorted(cut_planes))


def _drop_slivers(mb, start: int, planes: Sequence[Tuple[int, float]] = ()) -> None:
    """Drop the faces from polygon ``start`` on with two corners the walk gate's 0.01 u
    rounding makes one: a cut a hair from a corner leaves them, and the gate reads their
    short edge as used by one face. Their long edges pair with each other, so the faces
    round them still close.

    On each wall plane in ``planes`` (``(axis, at)``: the planes a doorway frame was cut
    in) the faces' coordinates the gate reads as one value are first made that one value,
    along the wall and up it: cut lines a hair apart (a quoin's end beside a jamb's edge,
    a frame's top beside a sloping wall's corner) become one line, so faces meet edge to
    edge where the gate sees them meet; a strip between the two becomes faces of no area,
    dropped as well, as their edges pair among themselves and with the faces beside."""
    tol = 0.05
    import numpy as np
    faces = mb.polygons[start:]
    # Each face's plane (the first in ``planes`` its three corners lie on), read once.
    on_plane: Dict[int, Tuple[int, float]] = {}
    if planes and faces:
        V = mb.vertices
        xy = np.array([[(V[p.v1].x, V[p.v1].y), (V[p.v2].x, V[p.v2].y), (V[p.v3].x, V[p.v3].y)]
                       for p in faces], dtype=np.float64)
        free = np.ones(len(faces), dtype=bool)
        for axis, at in planes:
            hit = free & (np.abs(xy[:, :, axis] - at) <= tol).all(axis=1)
            for k in np.nonzero(hit)[0]:
                on_plane[id(faces[k])] = (axis, at)
            free &= ~hit

    def plane_of(p):
        return on_plane.get(id(p))
    canon: Dict[tuple, Dict[int, float]] = {}
    moved: Dict[Tuple[float, float, float], Tuple[float, float, float]] = {}
    late: Dict[int, tuple] = {}
    for p in faces:
        pl = plane_of(p)
        if pl is None:
            continue
        ids = (p.v1, p.v2, p.v3)
        along_k = 1 if pl[0] == 0 else 0
        vs = [mb.vertices[j] for j in ids]
        # The face's own texture map, (along, up) to (u, v): a moved corner keeps its place
        # in the texture, so the face's texel scale stays the wall's.
        a0, z0 = (vs[0].x, vs[0].y)[along_k], vs[0].z
        a1, z1 = (vs[1].x, vs[1].y)[along_k] - a0, vs[1].z - z0
        a2, z2 = (vs[2].x, vs[2].y)[along_k] - a0, vs[2].z - z0
        det = a1 * z2 - a2 * z1
        for j, v in zip(ids, vs):
            coords = [v.x, v.y, v.z]
            for k in (along_k, 2):
                d = canon.setdefault((pl, k), {})
                key = _f32_hundredths(coords[k])[0]
                if key not in d:
                    # Two corners a rounding apart can fall either side of a hundredth's
                    # midpoint, and the gate would read them as two: the nearer value
                    # already taken next door is theirs.
                    for nb in (key - 1, key + 1):
                        if nb in d and abs(d[nb] - coords[k]) < 1e-3:
                            d[key] = d[nb]
                            break
                coords[k] = d.setdefault(key, coords[k])
            if (coords[0], coords[1], coords[2]) == (v.x, v.y, v.z):
                continue
            if mb.vertices[j] is not v:
                continue  # moved already, by a face sharing it
            u, w = v.u, v.v
            if abs(det) <= 1e-6:
                # A face of no area can't carry the corner's place in the texture: a face
                # beside it that shares the corner moves it; failing one, it moves as it is.
                late.setdefault(j, (v, tuple(coords)))
                continue
            if True:
                da, dz = coords[along_k] - (v.x, v.y)[along_k], coords[2] - v.z
                # Solve (da, dz) in the face's edge basis, then carry it to (u, v).
                s1 = (da * z2 - a2 * dz) / det
                s2 = (a1 * dz - da * z1) / det
                u += s1 * (vs[1].u - vs[0].u) + s2 * (vs[2].u - vs[0].u)
                w += s1 * (vs[1].v - vs[0].v) + s2 * (vs[2].v - vs[0].v)
            moved.setdefault((v.x, v.y, v.z), (coords[0], coords[1], coords[2]))
            mb.vertices[j] = replace(v, x=coords[0], y=coords[1], z=coords[2], u=u, v=w)
    for j, (v, coords) in late.items():
        if mb.vertices[j] is v:
            moved.setdefault((v.x, v.y, v.z), coords)
            mb.vertices[j] = replace(v, x=coords[0], y=coords[1], z=coords[2])
    if moved:
        # A face off every plane (a slanted wall meeting the plane's at a corner) has its
        # own copy of the corner: it moves with the plane's, or the two fall either side
        # of a hundredth and the gate reads an open seam up that corner (S-459, a shaped
        # temple room's chamfer beside its doorway wall).
        for p in faces:
            if plane_of(p) is not None:
                continue
            ids = (p.v1, p.v2, p.v3)
            vs = [mb.vertices[j] for j in ids]
            for j, v in zip(ids, vs):
                to = moved.get((v.x, v.y, v.z))
                if to is not None and mb.vertices[j] is v:
                    mb.vertices[j] = replace(v, x=to[0], y=to[1], z=to[2])
    keep, flats = [], []
    for p in faces:
        vs = [mb.vertices[p.v1], mb.vertices[p.v2], mb.vertices[p.v3]]
        # The gate rounds the zone's float32 corners (read as float64) to 0.01 u, so that
        # reading alone decides: two corners a float64 rounding would merge but the gate
        # keeps apart make a real face, whose drop would leave its neighbours' edges open.
        g = [tuple(_f32_hundredths(q)[0] for q in (v.x, v.y, v.z)) for v in vs]
        if g[0] == g[1] or g[1] == g[2] or g[0] == g[2]:
            continue
        keep.append(p)
        if planes and plane_of(p) is not None:
            d1 = [g[1][k] - g[0][k] for k in range(3)]
            d2 = [g[2][k] - g[0][k] for k in range(3)]
            if (d1[1] * d2[2] - d1[2] * d2[1], d1[2] * d2[0] - d1[0] * d2[2],
                    d1[0] * d2[1] - d1[1] * d2[0]) == (0, 0, 0):
                flats.append((p, (g[0], g[1]), (g[1], g[2]), (g[2], g[0])))
    if flats:
        # A face of no area to the gate (its corners on one line) is dropped where that
        # leaves fewer edges one face uses: a strip a weld closed leaves such faces in a fan
        # whose edges don't pair; elsewhere one may be what joins a long edge to the short
        # ones beside it, and stays.
        from collections import Counter
        use = Counter()
        for p in keep:
            g = [tuple(_f32_hundredths(q)[0] for q in (v.x, v.y, v.z))
                 for v in (mb.vertices[p.v1], mb.vertices[p.v2], mb.vertices[p.v3])]
            for e in ((g[0], g[1]), (g[1], g[2]), (g[2], g[0])):
                use[tuple(sorted(e))] += 1
        before = sum(1 for c in use.values() if c == 1)
        trial = Counter(use)
        dropped = set()
        for _ in range(len(flats)):
            moved = False
            for f in flats:
                if id(f[0]) in dropped:
                    continue
                es = [tuple(sorted(e)) for e in f[1:]]
                delta = sum(-1 if trial[e] == 1 else (1 if trial[e] == 2 else 0) for e in es)
                if delta <= 0:
                    for e in es:
                        trial[e] -= 1
                    dropped.add(id(f[0]))
                    moved = True
            if not moved:
                break
        if dropped and sum(1 for c in trial.values() if c == 1) < before:
            keep = [p for p in keep if id(p) not in dropped]
    mb.polygons[start:] = keep
