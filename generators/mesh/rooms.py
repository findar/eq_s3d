"""Rooms and walls: a room's shell and walls, outline rooms, wall bands, caps, courses
and door surrounds.

The functions of ``geometry.MeshBuilder``'s rooms and walls family (re-architecture phase 5,
step 1), each taking the builder first as ``mb``; ``MeshBuilder`` keeps each name as an alias.
They read ``generators.geometry``'s names inside their bodies, when they run, so a test that
patches one still reaches them, and call the builder's other methods through ``mb``.
"""

from __future__ import annotations

import math
from dataclasses import replace
from typing import TYPE_CHECKING, Dict, List, Tuple

if TYPE_CHECKING:
    from ..geometry import Polygon
    from ..zone_spec import RoomSpec, ZoneSpec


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
