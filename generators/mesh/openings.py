"""Breaches and doors: doorway mouths, flares and reveals, trims at a door, breaches,
broken walls and hidden walls.

The functions of ``geometry.MeshBuilder``'s breaches and doors family (re-architecture phase 5,
step 1), each taking the builder first as ``mb``; ``MeshBuilder`` keeps each name as an alias.
They read ``generators.geometry``'s names inside their bodies, when they run, so a test that
patches one still reaches them, and call the builder's other methods through ``mb``. The
door and breach planners (``door_at``, ``breach_outline``, ``_door_planes`` and the rest) stay
in ``geometry``: layout, the builder and the walk gate share them.
"""

from __future__ import annotations

from dataclasses import replace
import math
import random
from typing import TYPE_CHECKING, Dict, List, Optional, Tuple

from .context import NO_PASSAGE

if TYPE_CHECKING:
    from ..geometry import Polygon
    from ..zone_spec import CorridorSpec, RoomSpec, ZoneSpec


def _ring_triangles(pts: List[Tuple[float, float]], m: int, box) -> List[Tuple[Tuple[float, float], ...]]:
    """The triangles (``(along, z)``) covering ``box`` (``(a0, a1, z0, z1)``) but for the hole
    inside the outline *pts* (:func:`breach_outline`, ``m`` points a side). Each point pairs
    with the box's edge straight out from the cut's edge it stands by (a side's point level
    with it, a head's point over it, a corner's the box's corner), so each pair of points and
    their partners bound a trapezoid; below the outline's ends the box runs to its foot."""
    a0, a1, z0, z1 = box
    n = len(pts)
    partners = []
    for k, (v, z) in enumerate(pts):
        if k < m:
            partners.append((a1, z))
        elif k == m:
            partners.append((a1, z1))
        elif k < n - m - 1:
            partners.append((v, z1))
        elif k == n - m - 1:
            partners.append((a0, z1))
        else:
            partners.append((a0, z))

    def area(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])

    tris = []
    for k in range(n - 1):
        q0, q1, p1, p0 = partners[k], partners[k + 1], pts[k + 1], pts[k]
        quad = [q0, q1, p1, p0]
        whole = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(quad, quad[1:] + quad[:1]))
        sign = 1.0 if whole >= 0 else -1.0
        for split in (((q0, q1, p1), (q0, p1, p0)), ((q0, q1, p0), (q1, p1, p0))):
            if all(sign * area(*t) >= -1e-9 for t in split):
                tris.extend(t for t in split if abs(area(*t)) > 1e-6)
                break
    for p, q in ((pts[0], partners[0]), (pts[-1], partners[-1])):
        if p[1] > z0 + 1e-6:
            for t in (((p[0], z0), (q[0], z0), q), ((p[0], z0), q, p)):
                if abs(area(*t)) > 1e-6:
                    tris.append(t)
    return tris


def _det3(m) -> float:
    (a, b, c), (d, e, f), (g, h, i) = m
    return a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)


def _clip_half(poly, k: int, at: float, sign: int):
    """*poly* (``(along, z)`` points) clipped to the side of ``coordinate k == at`` that
    ``sign`` points (1: at or above it, -1: at or below)."""
    out = []
    for i, p in enumerate(poly):
        q = poly[(i + 1) % len(poly)]
        dp, dq = sign * (p[k] - at), sign * (q[k] - at)
        if dp >= 0:
            out.append(p)
        if (dp >= 0) != (dq >= 0):
            s = dp / (dp - dq)
            out.append((p[0] + (q[0] - p[0]) * s, p[1] + (q[1] - p[1]) * s))
    return out


def _tri_normal(a, b, c):
    e1 = [b[k] - a[k] for k in range(3)]
    e2 = [c[k] - a[k] for k in range(3)]
    return (e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0])


class _RimStrip:
    """UVs (in world units) for a broken piece's face round its hole (``_add_broken_piece``):
    the strip of quads, corners front ``f0``, ``f1`` then rear ``r1``, ``r0``, laid flat as
    one unfolded sheet. The first triangle takes ``u`` along its front edge and ``v`` in from
    it; every later triangle is unfolded about the edge it shares with the one before, so
    each keeps the rock's true scale in its own plane and every shared edge lines up. Before
    step 435 ``u`` was the run along the front outline and ``v`` the wall's whole depth at
    both rear corners, stretched or squeezed as the face slanted between the front and rear
    outlines (up to 22% in seeds 1-40)."""

    def __init__(self):
        self.uv = {}
        self.last = ()

    def _unfold(self, p, q, x):
        """``x``'s UV, unfolded about edge p-q of triangle (p, q, x) in its winding order, so
        ``x`` lands on the far side of that edge from the triangle before."""
        n = _unit(_tri_normal(p, q, x))
        e = _unit([q[k] - p[k] for k in range(3)])
        w = _cross(n, e)
        (up, vp), (uq, vq) = self.uv[p], self.uv[q]
        d = math.hypot(uq - up, vq - vp)
        dx, dy = ((uq - up) / d, (vq - vp) / d) if d > 1e-9 else (1.0, 0.0)
        rel = [x[k] - p[k] for k in range(3)]
        a, b = _dot(rel, e), _dot(rel, w)
        return (up + a * dx - b * dy, vp + a * dy + b * dx)

    def _tri(self, tri):
        known = [p for p in tri if p in self.last]
        if len(known) < 2:   # the strip's first triangle (or one after a gap): front edge on v = 0
            self.uv = {tri[0]: (0.0, 0.0),
                       tri[1]: (math.sqrt(sum((tri[1][k] - tri[0][k]) ** 2 for k in range(3))), 0.0)}
            known = tri[:2]
        for i in range(3):
            if tri[i] not in known:
                self.uv[tri[i]] = self._unfold(tri[(i + 1) % 3], tri[(i + 2) % 3], tri[i])
        self.last = tuple(tri)
        return [self.uv[p] for p in tri]

    def add(self, quad):
        """UVs of ``quad``'s triangles (f0, f1, r1) and (f0, r1, r0), in that order. The
        second shares its f0-r0 edge with the quad before, so it is unfolded first."""
        f0, f1, r1, r0 = (tuple(p) for p in quad)
        if f0 in self.last and r0 in self.last:
            tri_b = self._tri([f0, r1, r0])
            tri_a = self._tri([f0, f1, r1])
        else:
            tri_a = self._tri([f0, f1, r1])
            tri_b = self._tri([f0, r1, r0])
            self.last = (f0, f1, r1)   # the next quad unfolds from this one's f1-r1 edge
        return tri_a, tri_b


def _unit(v):
    length = math.sqrt(sum(c * c for c in v))
    return [c / length for c in v] if length > 1e-12 else [0.0, 0.0, 0.0]


def _cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def _dot(a, b) -> float:
    return sum(a[k] * b[k] for k in range(3))


def add_hidden_wall(mb, cor: CorridorSpec, spec: ZoneSpec) -> None:
    """A hidden wall (step 329, ``CorridorSpec.hidden``): a panel filling the doorway of
    ``cor`` on its ``hidden.end`` room (``hidden_door``), in that room's wall texture
    (``register_hidden``), every face passable (``FLAG_PASSABLE``), so the client, the
    server's map and the walk gate all walk through it. Two planes ``HIDDEN_DEPTH`` apart, as
    Lower Guk's slabs are: one in the room's wall plane facing the room, its UVs the wall's,
    so the wall reads unbroken; one in the corridor facing down it, reaching
    ``HIDDEN_DEPTH * HIDDEN_GRADE`` past the doorway each way, under a ramp's floor and over
    its ceiling as they start to slope. A back door (``hidden_ends``, step 340) has one in
    each of its doorways.

    A one-way panel on a flat corridor (step 340, the user on step 329: "a one way wall
    usually looks like a solid wall once you pass through") is the same slab, the wall
    from both sides, walked one way only (``layout.panel_arc``: from the corridor's other
    room into its ``end`` room's): the plane facing the side the player comes from is
    passable, the plane facing the side they come out on is solid (``flags`` 0), so once
    through, the wall behind them is a wall. Both are the wall's texture, so neither side
    sees through. A panel over a drop is walked one way by the drop and stays passable."""
    from ..geometry import (FLAG_PASSABLE, HIDDEN_DEPTH, HIDDEN_GRADE, hidden_door, hidden_ends,
                            register_hidden)
    h = cor.hidden
    one_way = h.way == "one_way" and not getattr(cor, "drop", 0)
    for end in hidden_ends(cor):
        door = hidden_door(cor, spec, end)
        if door is None:
            continue
        room, side, c0, c1, floor, top = door
        mat = mb.material_id(register_hidden(room, spec))
        (x0, y0, _), (x1, y1, _) = room.bounds
        plane = {"E": x1, "W": x0, "N": y1, "S": y0}[side]
        out = 1.0 if side in ("E", "N") else -1.0
        along_x = side in ("E", "W")

        def pt(a: float, c: float, z: float, along_x=along_x) -> Tuple[float, float, float]:
            return (a, c, z) if along_x else (c, a, z)

        def plane_quad(a: float, n: float, lo: float, hi: float, flags: int,
                       along_x=along_x, c0=c0, c1=c1, pt=pt) -> None:
            normal = (n, 0.0, 0.0) if along_x else (0.0, n, 0.0)
            # CCW seen from the side the normal points to.
            right = (-normal[1], normal[0])            # the viewer's right, (-normal) x up
            r = right[1] if along_x else right[0]
            first, second = (c0, c1) if r > 0 else (c1, c0)
            mb.add_quad(pt(a, first, lo), pt(a, second, lo), pt(a, second, hi),
                        pt(a, first, hi), normal=normal, material=mat, flags=flags)

        # One way: into the end room through its doorway (the room's plane is the far
        # one), out of the other room through its doorway (the corridor's plane is).
        room_flags = corridor_flags = FLAG_PASSABLE
        if one_way:
            if end == h.end:
                room_flags = 0
            else:
                corridor_flags = 0
        reach = HIDDEN_DEPTH * HIDDEN_GRADE
        plane_quad(plane, -out, floor, top, room_flags)
        plane_quad(plane + out * HIDDEN_DEPTH, out, floor - reach, top + reach, corridor_flags)


def _wrap_reveals(mb, cor: CorridorSpec, start: int, wall_mat: int, ceiling_mat: int) -> None:
    """A doorway's frame wraps round into the opening, as a door's dressed jambs and head run
    through the wall's thickness: from each framed door (``_surround_doors`` records them)
    the passage's sides and roof take the frame's stone one frame stone deep (its jamb's
    width), the sides in the jamb's courses, the roof in the head's upright stones, both
    running on from the face's own. Past that the passage keeps its own walls, whatever its
    rooms call for (a rock passage stays rock). The floor keeps its own; every face across
    the line the frame stops at is cut on it, so the faces either side share their edges."""
    from ..geometry import REVEAL_SHARE, SURROUND_SNAP, Polygon, _clip_keep
    for end in ("from", "to"):
        r = mb.ctx.reveals.get((cor.id, end))
        if r is None:
            continue
        axis, at, out, w = r["axis"], r["at"], r["out"], r["w"]
        k_ax = 0 if axis == 0 else 1
        depth = lambda v, k_ax=k_ax: out * ((v.x, v.y)[k_ax] - at)       # noqa: E731
        along = (lambda v: v.y) if axis == 0 else (lambda v: v.x)       # noqa: E731
        lo, hi = r["c0"] - w, r["c1"] + w
        strips, sur_mat, cols, courses = r["strips"], r["mat"], r["cols"], r["courses"]
        # No deeper than a quarter of the passage, so a short one between two framed doors
        # still shows its own walls between its two mouths.
        run_len = math.hypot(cor.to_x - cor.from_x, cor.to_y - cor.from_y)
        if run_len > 0:
            w = min(w, REVEAL_SHARE * run_len)
        # The frame stops on a line the passage already has where one lies near its stone's
        # depth (a step's edge, the passage's own grid): a cut a hair beside it would leave a
        # strip of faces too thin to hold their texture's scale. Its stones stretch to suit.
        ds = sorted({depth(mb.vertices[j]) for p in mb.polygons[start:]
                     for j in (p.v1, p.v2, p.v3)
                     if lo <= along(mb.vertices[j]) <= hi})
        ds = [d for d in ds if abs(d - w) < SURROUND_SNAP * w]
        if ds:
            w = min(ds, key=lambda d: abs(d - w))

        def strip(name, x, strips=strips):
            y0, y1 = strips[name]
            return (y0 + (y1 - y0) * min(max(x, 0.0), 1.0)) / 256.0
        new: List[Polygon] = []
        corners = set()
        did = False
        for p in mb.polygons[start:]:
            vs = [mb.vertices[j] for j in (p.v1, p.v2, p.v3)]
            d0, d1 = min(depth(v) for v in vs), max(depth(v) for v in vs)
            if d1 <= 1e-3 or d0 >= w - 1e-3 or max(along(v) for v in vs) < lo \
                    or min(along(v) for v in vs) > hi or p.material == sur_mat:
                new.append(p)
                continue
            near = _clip_keep(vs, lambda v: w - depth(v))
            far = _clip_keep(vs, lambda v: depth(v) - w)
            pieces = [(far, p.material)] if far else []
            if near:
                ax = [vs[1].x - vs[0].x, vs[1].y - vs[0].y, vs[1].z - vs[0].z]
                bx = [vs[2].x - vs[0].x, vs[2].y - vs[0].y, vs[2].z - vs[0].z]
                n = (ax[1] * bx[2] - ax[2] * bx[1], ax[2] * bx[0] - ax[0] * bx[2],
                     ax[0] * bx[1] - ax[1] * bx[0])
                ln = math.sqrt(sum(c * c for c in n)) or 1.0
                nz, n_ax = n[2] / ln, abs((n[0], n[1])[k_ax]) / ln
                if p.material == wall_mat and abs(nz) < 0.3 and n_ax < 0.9:
                    # A side, square to the door or splayed: the jamb's courses up it, its
                    # stone's length into the wall (a splay's a little drawn out along it).
                    if r.get("u_course"):
                        u_of = lambda v, f=r["u_course"]: f(v.z)              # noqa: E731
                    elif courses:
                        q_at, _dq = courses
                        u_of = lambda v, q_at=q_at: q_at(v.z) / cols          # noqa: E731
                    else:
                        u_of = lambda v: (r["top"] - v.z) / w                # noqa: E731
                    pieces.append(([replace(v, u=u_of(v), v=strip("jamb", depth(v) / w))
                                    for v in near], sur_mat))
                    did = True
                elif p.material == ceiling_mat and nz < -0.7:
                    # The soffit: the head's upright stones, on from the face's.
                    near = [replace(v, u=(along(v) - r["elo"]) / r["run"],
                                    v=strip("head", depth(v) / w)) for v in near]
                    pieces.append((near, sur_mat))
                    did = True
                else:
                    pieces.append((near, p.material))
            for vs_, mat in pieces:
                ids = []
                for v in vs_:
                    if abs(depth(v) - w) < 1e-4:
                        # Only the cut's own corners: the faces either side of it share
                        # them. (Every corner would re-fan the door plane's faces round
                        # corners they already met as before, leaving the room's faces
                        # a diagonal its own outline doesn't close.)
                        corners.add((round(v.x, 6), round(v.y, 6), round(v.z, 6)))
                    ids.append(len(mb.vertices))
                    mb.vertices.append(v)
                for j in range(1, len(ids) - 1):
                    new.append(Polygon(ids[0], ids[j], ids[j + 1], mat, p.flags))
        mb.polygons[start:] = new
        if did and corners:
            mb._close_cuts(start, -1, sorted(corners), skip=set())
            mb._drop_slivers(start)


def _trim_breach_head(mb, cor: CorridorSpec, spec: ZoneSpec, start: int) -> None:
    """End a breach's passage ceiling at its rim's face (S-392-Req-2). The rim's rock stands
    ``BREACH_SET_BACK`` behind the wall plane (``_add_breach_rim``), its head hanging down to
    the passage's top or under it, while the ceiling ran on to the plane: its front strip
    stood in front of the rock, under the broken wall's head, a thin dark line across the
    top of the hole (the user at 387: seed 2002 room_11's passage to room_10). The ceiling's
    faces this corridor added (from polygon ``start``) across the door are cut on the rim's
    face and keep the part in the passage; its edge then lies on the rock."""
    from ..geometry import BREACH_SET_BACK, _corridor_openings, breach_rim_end
    t = cor.transition
    if t is None or t.form != "breach":
        return
    end = breach_rim_end(cor, spec)
    room = next((r for r in spec.rooms if r.id == (cor.from_room if end == "from" else cor.to_room)), None)
    if room is None:
        return
    (x0, y0, _), (x1, y1, _) = room.bounds
    cut_at: Dict[Tuple[int, int, int, float], int] = {}
    for _c, e, side, c0, c1, _top, floor in _corridor_openings(room, spec, [cor]):
        if e != end or (side in "EW") != t.along_x:
            continue
        axis = 0 if side in "EW" else 1
        inward = -1.0 if side in "EN" else 1.0
        face = {"E": x1, "W": x0, "N": y1, "S": y0}[side] - inward * BREACH_SET_BACK
        kept: List[Polygon] = []
        for poly in mb.polygons[start:]:
            vs = [mb.vertices[i] for i in (poly.v1, poly.v2, poly.v3)]
            ux, uy, uz = vs[1].x - vs[0].x, vs[1].y - vs[0].y, vs[1].z - vs[0].z
            wx, wy, wz = vs[2].x - vs[0].x, vs[2].y - vs[0].y, vs[2].z - vs[0].z
            nz = ux * wy - uy * wx
            area = math.sqrt((uy * wz - uz * wy) ** 2 + (uz * wx - ux * wz) ** 2 + nz ** 2)
            if area < 1e-12 or nz / area > -0.5:
                kept.append(poly)
                continue
            kept.extend(mb._trim_at_door(poly, axis, face, inward, c0, c1, floor,
                                         lambda i, j, a, p: mb._edge_cut(cut_at, i, j, a, p)))
        mb.polygons[start:] = kept


def _close_mouth(mb, axis: int, plane: float, lo: float, hi: float, _depth: float, head: float,
                 inward: float, c0: float, c1: float, floor: float, top: float, wall_mat: int) -> None:
    """The room's wall back across a mouth that didn't splay (``_corridor_mouths``): beside
    the door and over its head, on the wall plane, facing into the room."""
    normal = (inward, 0.0, 0.0) if axis == 0 else (0.0, inward, 0.0)
    scale = mb._uv_scale[wall_mat]

    def pt(a, z):
        return (plane, a, z) if axis == 0 else (a, plane, z)

    # The texture carries on the room's wall run on this plane (``add_outline_room``): the
    # wall's edge holding the door's middle. Without one, world-aligned as ``add_quad``
    # lays a wall, ``u`` growing to the right of a viewer facing into the room (step 439:
    # it counted along the plane's axis whichever way the wall faced, so half the mouths
    # were mirrored against the wall round them, and a shaped room's run was ignored).
    mid = (c0 + c1) / 2
    edge = next((e for e in mb.ctx.plane_runs.get((axis, round(plane, 3), inward), ())
                 if min(e[0], e[1]) - 1e-6 <= mid <= max(e[0], e[1]) + 1e-6
                 and e[3] < top + head and e[4] > floor), None)
    right = inward if axis == 0 else -inward

    def u_at(a):
        if edge is None:
            return right * a * scale
        ea, eb, along = edge[:3]
        return -(along + (a - ea) * (1.0 if eb >= ea else -1.0)) * scale

    for a0, a1, z0, z1 in ((c0 - lo, c0, floor, top + head), (c1, c1 + hi, floor, top + head),
                           (c0, c1, top, top + head)):
        if a1 - a0 < 1e-6 or z1 - z0 < 1e-6:
            continue
        corners = [pt(a0, z0), pt(a0, z1), pt(a1, z1), pt(a1, z0)]
        # Wound to face into the room.
        e1 = [corners[1][k] - corners[0][k] for k in range(3)]
        e2 = [corners[2][k] - corners[0][k] for k in range(3)]
        n = (e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0])
        if n[0] * normal[0] + n[1] * normal[1] + n[2] * normal[2] < 0:
            corners = corners[::-1]
        mb._add_face(corners, [(u_at(c[1 - axis]), -c[2] * scale) for c in corners], normal, wall_mat)


def _room_mouths(mb, room: RoomSpec, spec: ZoneSpec):
    """``room_mouths`` of ``room``, once per build."""
    from ..geometry import room_mouths
    key = (id(spec), room.id)
    if key not in mb.ctx.mouth_cache:
        mb.ctx.mouth_cache[key] = room_mouths(room, spec)
    return mb.ctx.mouth_cache[key]


def _flared_door(mb, cor: CorridorSpec, spec: ZoneSpec, key) -> bool:
    """Whether ``cor``'s door on the plane ``key`` (``(axis, plane)``) is a raced one cut
    wider than the corridor (``door_flares``)."""
    for end, rid in (("from", cor.from_room), ("to", cor.to_room)):
        room = next((r for r in spec.rooms if r.id == rid), None)
        if room is None or (cor.id, end) not in mb._room_flares(room, spec):
            continue
        (x0, y0, _), (x1, y1, _) = room.bounds
        if key in ((0, x0), (0, x1), (1, y0), (1, y1)):
            return True
    return False


def _room_flares(mb, room: RoomSpec, spec: ZoneSpec):
    """``door_flares`` of ``room``, once per build."""
    from ..geometry import door_flares
    key = (id(spec), room.id, "flares")
    if key not in mb.ctx.mouth_cache:
        mb.ctx.mouth_cache[key] = door_flares(room, spec)
    return mb.ctx.mouth_cache[key]


def _corridor_mouths(mb, cor: CorridorSpec, spec: ZoneSpec):
    """``cor``'s splayed mouths (``room_mouths``, S-392-Req-1): ``(axis, plane)`` of each
    door -> ``(lo, hi, depth, head, inward, c0, c1, floor, top, the room's wall material)``."""
    from ..geometry import _corridor_openings
    out = {}
    rooms = {r.id: r for r in spec.rooms}
    for end, rid in (("from", cor.from_room), ("to", cor.to_room)):
        room = rooms.get(rid)
        if room is None:
            continue
        m = mb._room_mouths(room, spec).get((cor.id, end))
        if m is None:
            continue
        (x0, y0, _), (x1, y1, _) = room.bounds
        for _c, e, side, c0, c1, top, floor in _corridor_openings(room, spec, [cor]):
            if e != end:
                continue
            axis = 0 if side in "EW" else 1
            plane = {"E": x1, "W": x0, "N": y1, "S": y0}[side]
            out[(axis, plane)] = (*m, -1.0 if side in "EN" else 1.0, c0, c1, floor, top,
                                  mb.material_id(spec.materials[room.wall_material]))
    return out


def _door_runout(mb, axis: int, cross: float, end: float, other: float,
                 passage=None) -> Optional[float]:
    """``door_runout`` over the doors of the corridor being built."""
    from ..geometry import door_runout
    if passage is None:
        passage = NO_PASSAGE
    return door_runout(passage.doors, axis, cross, end, other)


def _door_at(mb, p, q, passage=None):
    """``door_at`` over the doors of the corridor being built."""
    from ..geometry import door_at
    if passage is None:
        passage = NO_PASSAGE
    return door_at(passage.doors, p, q)


def _trim_door_ends(mb, doors, start: int, flared=None) -> None:
    """End the corridor's floor, walls and ceiling at each room's wall plane (step 252,
    S-252-Req-1; step 256, S-256-Req-1).

    A corridor's end stands ``_wall_point``'s inset (2 u) inside its room, so at a flush
    door its end floor lay on the room's floor, coplanar, over a strip that deep (where
    the two materials differ the seam z-fought there), and its walls and ceiling stood
    that far into the room past the door's jambs and lintel. Every face this corridor
    added (from polygon ``start``) whose corners past a door's plane lie within
    ``DOOR_TRIM_REACH`` of it is cut at the plane and keeps the part outside the room:
    a wall or ceiling face always, there meeting the room wall's jamb or lintel; an
    up-facing face only when those corners lie on the room's floor, which reaches the
    plane and holds the rest. A drop's ledge (not on the room's floor) keeps its floor.
    No route decision or draw moves. ``doors`` is ``_door_planes``'s list; ``flared``
    ``(axis, plane)`` -> ``(lo, hi)``, a raced door's splay (``door_flares``), whose jambs
    are trimmed across its whole cut."""
    if not doors:
        return
    cut_at: Dict[Tuple[int, int, int, float], int] = {}

    def cut(i, j, axis, plane):
        return mb._edge_cut(cut_at, i, j, axis, plane)

    kept: List[Polygon] = []
    for poly in mb.polygons[start:]:
        pieces = [poly]
        for axis, plane, inward, c0, c1, floor, fits in doors:
            lo, hi = (flared or {}).get((axis, plane), (0.0, 0.0))
            pieces = [q for p in pieces for q in mb._trim_at_door(p, axis, plane, inward,
                                                                 c0 - lo, c1 + hi, floor, cut, fits)]
        kept.extend(pieces)
    mb.polygons[start:] = kept


def _trim_at_door(mb, poly: Polygon, axis: int, plane: float, inward: float, c0: float,
                  c1: float, floor: float, cut, fits: bool = True) -> List[Polygon]:
    """``poly`` less its part past one door's plane (``_trim_door_ends``): its pieces
    outside when it is a wall or ceiling face there, or an up-facing face lying on the
    room's `floor` there; else itself."""
    from ..geometry import DOOR_TRIM_EPS, DOOR_TRIM_REACH, DOOR_TRIM_TOL, _fan_cut
    ids = (poly.v1, poly.v2, poly.v3)
    vs = [mb.vertices[i] for i in ids]
    d = [inward * ((v.x if axis == 0 else v.y) - plane) for v in vs]
    if max(d) <= DOOR_TRIM_EPS:
        return [poly]
    ax_, ay_ = vs[1].x - vs[0].x, vs[1].y - vs[0].y
    bx_, by_ = vs[2].x - vs[0].x, vs[2].y - vs[0].y
    up = ax_ * by_ - ay_ * bx_ > 0
    if not up and not fits:
        return [poly]
    # A wall stands on the strip's edge, c0 or c1 at the plane; an angled run-out's walls
    # lean off it by up to the inset times the angle's tangent, inside the reach.
    slack = DOOR_TRIM_EPS if up else DOOR_TRIM_REACH
    across = sum((v.y if axis == 0 else v.x) for v in vs) / 3
    if across < c0 - slack or across > c1 + slack:
        return [poly]
    if any(dk > DOOR_TRIM_EPS and (dk > DOOR_TRIM_REACH or (up and abs(v.z - floor) > DOOR_TRIM_TOL))
           for dk, v in zip(d, vs)):
        return [poly]
    out = []
    for k in range(3):
        i, j = ids[k], ids[(k + 1) % 3]
        di, dj = d[k], d[(k + 1) % 3]
        if di <= DOOR_TRIM_EPS:
            out.append(i)
        if (di < -DOOR_TRIM_EPS and dj > DOOR_TRIM_EPS) or (di > DOOR_TRIM_EPS and dj < -DOOR_TRIM_EPS):
            out.append(cut(i, j, axis, plane))
    return _fan_cut(out, poly)


def _add_opening(mb, cor: CorridorSpec, spec: ZoneSpec) -> None:
    """A frame or breach: closed solids across the corridor at the Transition's line. Their
    feet and heads stand past the floor and ceiling, as a Feature's do, and the floor runs
    on under them, so it stays flush. A frame's jambs match and carry a lintel. A breach's
    are broken and uneven, with nothing over them."""
    from ..geometry import OPENING_INTO_WALL, breach_drop, breach_outline, breach_slant
    t = cor.transition
    mat = mb.material_id(spec.materials[t.material])
    line, middle = (t.x, t.y) if t.along_x else (t.y, t.x)
    lo, hi = line - t.depth, line + t.depth
    hw = cor.width / 2
    back = hw + OPENING_INTO_WALL       # into the wall, so no face lies on it

    def plan(points):
        """(along, across) to (x, y), the way round ``_add_solid`` expects."""
        pts = [(u, middle + v) if t.along_x else (middle + v, u) for u, v in points]
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
        return pts if area > 0 else pts[::-1]

    foot, head = t.z - t.depth - 1.0, t.z + cor.height + t.depth + 1.0
    if t.form == "frame":
        for sign in (-1, 1):
            inner = sign * (hw - t.jamb)
            mb._add_solid(plan([(lo, inner), (hi, inner), (hi, sign * back), (lo, sign * back)]),
                          foot, head, mat, mat)
        mb._add_solid(plan([(lo, -back), (hi, -back), (hi, back), (lo, back)]),
                      t.z + cor.height - t.lintel, head, mat, mat)
        return
    rng = random.Random(f"{t.x:.2f},{t.y:.2f}")
    reaches = ((-1, t.jamb), (1, t.jamb * rng.uniform(0.3, 0.8)))
    drop = breach_drop(cor, spec)
    # Broken, not cut (S-314-Req-2, S-336-Req-1): rock across the passage on a ragged
    # outline, each side's in from the passage's wall no farther than its reach and the
    # head's down no lower than the gate's headroom leaves, so the way through is as wide
    # and tall as before; its faces through the line slant (its back outline its own).
    top = t.z + cor.height
    ins = (reaches[0][1], drop, reaches[1][1])
    front, m = breach_outline(-hw, hw, foot, top, ins, (0.0, 0.0, 0.0), rng)
    rear = breach_slant(front, m, -hw, hw, top, ins, (0.0, 0.0, 0.0), rng)
    along = (1.0, 0.0, 0.0) if t.along_x else (0.0, 1.0, 0.0)

    def world(u, a, z):
        return (line + u, middle + a, z) if t.along_x else (middle + a, line + u, z)

    mb._add_broken_piece(world, along, t.depth, -t.depth, (-back, back, foot, head), front, rear, m,
                         mat, (0.0, (foot + top) / 2))
    mb._add_breach_rim(cor, spec, dict(reaches), breach_drop(cor, spec, sloped=False), mat, rng)


def _add_breach_rim(mb, cor: CorridorSpec, spec: ZoneSpec, reaches, drop: float, mat: int,
                    rng: random.Random) -> None:
    """The breach's hole in the wall it broke through (:func:`breach_rim_end`), broken
    (S-314-Req-2, S-336-Req-1): the intruder's rock stands in the door just behind the
    wall plane (``BREACH_SET_BACK``) on a ragged outline, its back ``BREACH_RIM_OUT``
    into the passage and its own (:func:`breach_slant`), so no face through the hole is
    square to the wall. It comes in from the door's edge no farther than that side's
    breach jamb reaches (``reaches``: -1 the low end, 1 the high) nor down from its head
    lower than ``drop``, so the door is as wide and tall as the breach behind it lets the
    player through. Rubble of the passage's floor lies at its foot (:meth:`_add_breach_spill`); the room's
    wall is broken round it once every corridor is built (:meth:`add_breach_break`)."""
    from ..geometry import (BREACH_RIM_BEHIND, BREACH_RIM_OUT, BREACH_RIM_OVER, BREACH_SET_BACK,
                            _corridor_openings, breach_outline, breach_rim_end, breach_slant)
    t = cor.transition
    end = breach_rim_end(cor, spec)
    room = next((r for r in spec.rooms if r.id == (cor.from_room if end == "from" else cor.to_room)), None)
    if room is None:
        return
    for _c, e, side, c0, c1, top, floor in _corridor_openings(room, spec, [cor]):
        if e != end or (side in "EW") != t.along_x:
            continue
        (x0, y0, _), (x1, y1, _) = room.bounds
        plane = {"E": x1, "W": x0, "N": y1, "S": y0}[side]
        inward = -1.0 if side in "EN" else 1.0
        axis = 0 if side in "EW" else 1
        n_in = (inward, 0.0, 0.0) if axis == 0 else (0.0, inward, 0.0)

        def world(u, a, z, plane=plane, inward=inward, axis=axis):
            return (plane + inward * u, a, z) if axis == 0 else (a, plane + inward * u, z)

        foot, head = floor - 1.0, top + BREACH_RIM_OVER
        ins = (reaches[-1], drop, reaches[1])
        centre = ((c0 + c1) / 2, (floor + top) / 2)
        rock, m_r = breach_outline(c0, c1, foot, top, ins, (0.0, 0.0, 0.0), rng)
        rock_rear = breach_slant(rock, m_r, c0, c1, top, ins, (0.0, 0.0, 0.0), rng)
        mb._add_broken_piece(world, n_in, -BREACH_SET_BACK, -BREACH_RIM_OUT,
                             (c0 - BREACH_RIM_BEHIND, c1 + BREACH_RIM_BEHIND, foot, head), rock, rock_rear,
                             m_r, mat, centre)
        if abs(t.z - floor) <= 0.3:           # on a ramp the passage's floor leaves the door's
            # in the passage's own floor, so its ground runs on under the loose rock
            line = t.x if t.along_x else t.y
            mb._add_breach_spill(world, c0, c1, floor, ins,
                                 mb.material_id(spec.materials[cor.floor_material]), rng,
                                 line_u=(line - plane) * inward)
        mb.ctx.breach_rims[cor.id] = (room, side, c0, c1, top, floor, ins, (rock, rock_rear), m_r,
                                      random.Random(f"{t.x:.2f},{t.y:.2f},wall"))


def add_breach_break(mb, cor: CorridorSpec, spec: ZoneSpec) -> None:
    """The host's wall broken round a breach's hole (S-336-Req-1), after every corridor
    is built (``build_mesh``): the room's wall over the door is taken out
    (:meth:`_break_wall`) and stands again on a ragged line, broken back over the door's
    head up to ``BREACH_RIM_OVER``, standing into the door only where the rock behind it
    (:meth:`_add_breach_rim`) stands ``BREACH_BACKED`` farther in, so no brick stands in
    the hole on its own (the user at 314: "a thin brick post standing alone"); through a
    broken thickness of ``BREACH_BRICK``, its faces through it slanting. It stays within
    the door's ends along the wall: there the room's wall and floor meet as they did, so
    every seam stays closed."""
    from ..geometry import (BREACH_BRICK, BREACH_RIM_OVER, breach_backed, breach_outline,
                            breach_slant)
    rim = mb.ctx.breach_rims.get(cor.id)
    if rim is None:
        return
    room, side, c0, c1, top, floor, ins, rocks, m_r, rng = rim
    (x0, y0, _), (x1, y1, _) = room.bounds
    plane = {"E": x1, "W": x0, "N": y1, "S": y0}[side]
    inward = -1.0 if side in "EN" else 1.0
    axis = 0 if side in "EW" else 1
    n_in = (inward, 0.0, 0.0) if axis == 0 else (0.0, inward, 0.0)

    def world(u, a, z):
        return (plane + inward * u, a, z) if axis == 0 else (a, plane + inward * u, z)

    head = top + BREACH_RIM_OVER
    wall = mb._break_wall(room, spec, axis, plane, inward, (c0, c1, floor, head))
    if wall is None:
        return
    wall_mat, uv, slots = wall
    # A side with no wall of the room's beside it (the door fills the end of a strip of
    # floor as wide as it) breaks no brick in past the door's end: a lip of it there would
    # stand as a thin post on the strip's corner.
    beside = (mb._wall_beside(axis, plane, inward, wall_mat, c0, -1.0, floor, top),
              mb._wall_beside(axis, plane, inward, wall_mat, c1, 1.0, floor, top))
    ins = (ins[0] if beside[0] else 0.0, ins[1], ins[2] if beside[1] else 0.0)
    outs, backing = (0.0, BREACH_RIM_OVER, 0.0), tuple((r, m_r) for r in rocks)
    front, m = breach_outline(c0, c1, floor, top, ins, outs, rng)
    rear = breach_slant(front, m, c0, c1, top, ins, outs, rng)
    front, rear = breach_backed(front, m, c0, c1, top, backing), breach_backed(rear, m, c0, c1, top, backing)
    mb._add_broken_piece(world, n_in, 0.0, -rng.uniform(*BREACH_BRICK), (c0, c1, floor, head), front, rear,
                         m, wall_mat, ((c0 + c1) / 2, (floor + top) / 2), front_uv=uv, slots=slots)


def _wall_beside(mb, axis: int, plane: float, inward: float, mat: int, edge: float, sign: float,
                 z0: float, z1: float, reach: Optional[float] = None) -> bool:
    """Whether a face of material ``mat`` in the wall plane, facing into the room, stands
    beyond ``edge`` along it (``sign`` the way out) within ``reach`` (u), between ``z0``
    and ``z1``; ``reach`` defaults to ``BREACH_BESIDE``."""
    from ..geometry import BREACH_BESIDE
    if reach is None:
        reach = BREACH_BESIDE
    verts = mb.vertices
    for p in mb.polygons:
        if p.material != mat:
            continue
        vs = (verts[p.v1], verts[p.v2], verts[p.v3])
        if any(abs((v.x if axis == 0 else v.y) - plane) > 1e-3 for v in vs):
            continue
        al = [sign * ((v.y if axis == 0 else v.x) - edge) for v in vs]
        zs = [v.z for v in vs]
        if max(al) <= 0.05 or min(al) >= reach or max(zs) <= z0 + 1e-6 or min(zs) >= z1 - 1e-6:
            continue
        ux, uy, uz = vs[1].x - vs[0].x, vs[1].y - vs[0].y, vs[1].z - vs[0].z
        wx, wy, wz = vs[2].x - vs[0].x, vs[2].y - vs[0].y, vs[2].z - vs[0].z
        if (uy * wz - uz * wy, uz * wx - ux * wz)[axis] * inward > 1e-9:
            return True
    return False


def _break_wall(mb, room: RoomSpec, spec: ZoneSpec, axis: int, plane: float, inward: float, box):
    """Take the room's wall out of ``box`` (``(a0, a1, z0, z1)`` along it, in the plane
    ``plane`` on ``axis``) for a breach to break it (S-336-Req-1): each face of the room's
    wall material there facing into the room keeps the part of it outside the box. Returns
    ``(wall material, its (along, z) -> uv map, the indexes of the faces it freed)``, the
    map read off the wall so the break's brick lines up with it; None if no wall stands
    there."""
    from ..geometry import BREACH_SNAP
    wall_mat = mb.material_id(spec.materials[room.wall_material])
    a0, a1, z0, z1 = box
    verts = mb.vertices
    hits = []
    for i, p in enumerate(mb.polygons):
        if p.material != wall_mat:
            continue
        vs = (verts[p.v1], verts[p.v2], verts[p.v3])
        if any(abs((v.x if axis == 0 else v.y) - plane) > 1e-3 for v in vs):
            continue
        al = [v.y if axis == 0 else v.x for v in vs]
        zs = [v.z for v in vs]
        # A face that only meets the box (its corner on the door's end, as the room's
        # wall is cut there to within a rounding) is not in it: clipped, it left slivers
        # the walk surface reads as an open seam (S-336).
        if (max(al) <= a0 + BREACH_SNAP or min(al) >= a1 - BREACH_SNAP or max(zs) <= z0 + BREACH_SNAP
                or min(zs) >= z1 - BREACH_SNAP):
            continue
        ux, uy, uz = vs[1].x - vs[0].x, vs[1].y - vs[0].y, vs[1].z - vs[0].z
        wx, wy, wz = vs[2].x - vs[0].x, vs[2].y - vs[0].y, vs[2].z - vs[0].z
        n = (uy * wz - uz * wy, uz * wx - ux * wz)[axis]
        if n * inward <= 1e-9:
            continue
        hits.append(i)
    if not hits:
        return None
    p = mb.polygons[hits[0]]
    vs = [verts[p.v1], verts[p.v2], verts[p.v3]]
    rows = [((v.y if axis == 0 else v.x), v.z, 1.0) for v in vs]

    def solve(col):
        det = _det3(rows)
        return [_det3([r[:k] + (c,) + r[k + 1:] for r, c in zip(rows, col)]) / det for k in range(3)]

    cu, cv = solve([v.u for v in vs]), solve([v.v for v in vs])

    def uv(a, z):
        return (cu[0] * a + cu[1] * z + cu[2], cv[0] * a + cv[1] * z + cv[2])

    normal = (vs[0].nx, vs[0].ny, vs[0].nz)
    # The wall outside the box: beyond each end of it, over it and under it.
    outside = (((0, a0, -1),), ((0, a1, 1),), ((0, a0, 1), (0, a1, -1), (1, z1, 1)),
               ((0, a0, 1), (0, a1, -1), (1, z0, -1)))
    pieces = []
    for i in hits:
        p = mb.polygons[i]
        poly = [((v.y if axis == 0 else v.x), v.z) for v in (verts[p.v1], verts[p.v2], verts[p.v3])]
        # A corner a rounding off a cut line is on it, so no clip leaves a sliver.
        poly = [(next((c for c in (a0, a1) if abs(a - c) <= BREACH_SNAP), a),
                 next((c for c in (z0, z1) if abs(z - c) <= BREACH_SNAP), z)) for a, z in poly]
        for planes in outside:
            part = poly
            for k, at, sign in planes:
                part = _clip_half(part, k, at, sign)
                if len(part) < 3:
                    break
            if len(part) >= 3:
                pieces.extend((part[0], part[j], part[j + 1], p.flags) for j in range(1, len(part) - 1))
    slots = list(hits)
    for a, b, c, flags in pieces:
        mb._put_tri([mb._wall_point(axis, plane, q) for q in (a, b, c)], [uv(*q) for q in (a, b, c)],
                    normal, wall_mat, slots, flags)
    return wall_mat, uv, slots


def _put_tri(mb, pts, uvs, normal, mat: int, slots=None, flags: int = 0) -> None:
    """One triangle facing ``normal`` (its corners turned to face it), in a freed slot
    (``slots``, :meth:`_break_wall`) while one is left, else appended. A triangle of no
    area (an outline's point on its box's edge pairs with itself) is left out: the walk
    surface reads one as an open seam at the wall's foot."""
    from ..geometry import Polygon, Vertex
    (ax, ay, az), (bx, by, bz), (cx, cy, cz) = pts
    n = ((by - ay) * (cz - az) - (bz - az) * (cy - ay), (bz - az) * (cx - ax) - (bx - ax) * (cz - az),
         (bx - ax) * (cy - ay) - (by - ay) * (cx - ax))
    if n[0] * n[0] + n[1] * n[1] + n[2] * n[2] < 1e-12:
        return
    if n[0] * normal[0] + n[1] * normal[1] + n[2] * normal[2] < 0:
        pts, uvs = [pts[0], pts[2], pts[1]], [uvs[0], uvs[2], uvs[1]]
    base = len(mb.vertices)
    for (x, y, z), (u, v) in zip(pts, uvs):
        mb.vertices.append(Vertex(x=x, y=y, z=z, nx=normal[0], ny=normal[1], nz=normal[2], u=u, v=v))
    poly = Polygon(base, base + 1, base + 2, mat, flags)
    if slots:
        mb.polygons[slots.pop()] = poly
    else:
        mb.polygons.append(poly)


def _add_broken_piece(mb, world, n_in, u_front: float, u_back: float, box, front, rear, m: int, mat: int,
                      centre, front_uv=None, slots=None) -> None:
    """A broken piece across an opening (S-336-Req-1): ``box`` (``(a0, a1, z0, z1)``
    along it) but for a hole inside the outline ``front`` at ``u_front`` and ``rear`` at
    ``u_back`` (:func:`breach_outline`, ``m`` points a side), so its faces through the
    hole slant. ``world(u, a, z)`` places a point; ``n_in`` is the way ``u`` grows. Its
    front faces that way (UVs from ``front_uv(a, z)`` where given, as a broken wall's
    line up with the wall), its back the other, the faces round the hole into it
    (toward ``centre``, ``(a, z)``)."""
    from ..geometry import breach_no_ledge
    scale = mb._uv_scale[mat]
    back_n = (-n_in[0], -n_in[1], -n_in[2])
    flat = front_uv or (lambda a, z: (a * scale, -z * scale))
    front, rear = breach_no_ledge(front, m), breach_no_ledge(rear, m)
    for tri in _ring_triangles(front, m, box):
        mb._put_tri([world(u_front, a, z) for a, z in tri], [flat(a, z) for a, z in tri], n_in, mat, slots)
    for tri in _ring_triangles(rear, m, box):
        mb._put_tri([world(u_back, a, z) for a, z in tri], [(-a * scale, -z * scale) for a, z in tri],
                    back_n, mat, slots)
    wa, wb = world(0.0, 1.0, 0.0), world(0.0, 0.0, 0.0)
    ax_a = (wa[0] - wb[0], wa[1] - wb[1], wa[2] - wb[2])
    strip = _RimStrip()
    for k in range(len(front) - 1):
        f0, f1, r0, r1 = front[k], front[k + 1], rear[k], rear[k + 1]
        mid_a, mid_z = (f0[0] + f1[0] + r0[0] + r1[0]) / 4, (f0[1] + f1[1] + r0[1] + r1[1]) / 4
        # Across the hole, toward its middle: the face's normal in the wall's plane.
        na, nz = f1[1] - f0[1], -(f1[0] - f0[0])
        if na * (centre[0] - mid_a) + nz * (centre[1] - mid_z) < 0:
            na, nz = -na, -nz
        length = math.hypot(na, nz) or 1.0
        normal = (ax_a[0] * na / length, ax_a[1] * na / length, nz / length)
        quad = [world(u_front, *f0), world(u_front, *f1), world(u_back, *r1), world(u_back, *r0)]
        uv_a, uv_b = strip.add(quad)
        mb._put_tri([quad[0], quad[1], quad[2]], [(u * scale, v * scale) for u, v in uv_a],
                    normal, mat, slots)
        mb._put_tri([quad[0], quad[2], quad[3]], [(u * scale, v * scale) for u, v in uv_b],
                    normal, mat, slots)


def _add_breach_spill(mb, world, c0: float, c1: float, floor: float, ins, mat: int,
                      rng: random.Random, line_u: Optional[float] = None) -> None:
    """Rubble at a breach's foot (S-336-Req-1): low lumps of its rock on the passage's
    floor from just behind the wall plane to ``BREACH_SPILL_OUT`` back, heaped at the
    door's ends with a smaller one or two across its middle, each a faceted cone no
    taller than ``BREACH_SPILL_HIGH`` and no steeper than ``BREACH_SPILL_SLOPE``, so the
    way over it stays walkable. None stands in the room (where a throat, a prop's place
    or a floor's seams are judged) or past the passage's walls. No lump's foot lies on the
    breach's own line (``line_u``, its ``u``), where the walk gate holds every edge to two
    faces (a lump's foot has one)."""
    from ..geometry import (BREACH_SPILL_GAP, BREACH_SPILL_HIGH, BREACH_SPILL_LUMPS,
                            BREACH_SPILL_OUT, BREACH_SPILL_SIZE, BREACH_SPILL_SLOPE)
    scale = mb._uv_scale[mat]
    n = rng.randint(*BREACH_SPILL_LUMPS)

    def off_line(u: float) -> float:
        if line_u is None or abs(u - line_u) >= BREACH_SPILL_GAP / 2:
            return u
        deeper = line_u - BREACH_SPILL_GAP / 2
        return deeper if deeper >= -BREACH_SPILL_OUT else line_u + BREACH_SPILL_GAP / 2

    for k in range(n):
        # Most heap against the foot of each side of the hole, the biggest at the wall,
        # smaller ones spread across the door's middle.
        u = -rng.triangular(BREACH_SPILL_GAP, BREACH_SPILL_OUT, BREACH_SPILL_GAP)
        near = 1.0 - 0.5 * abs(u) / BREACH_SPILL_OUT
        if k < n - 2:
            a = c0 + ins[0] * rng.uniform(0.0, 1.3) if k % 2 == 0 else c1 - ins[2] * rng.uniform(0.0, 1.3)
            r = rng.uniform(*BREACH_SPILL_SIZE) / 2 * near
        else:
            a, r = rng.uniform(c0 + ins[0], c1 - ins[2]), BREACH_SPILL_SIZE[0] / 2 * rng.uniform(0.6, 1.0)
        sides = rng.randint(5, 7)
        turn = rng.uniform(0.0, 2 * math.pi)
        rim = []
        for j in range(sides):
            ang = turn + 2 * math.pi * (j + rng.uniform(-0.25, 0.25)) / sides
            rr = r * rng.uniform(0.7, 1.15)
            rim.append((off_line(min(max(u + rr * math.cos(ang), -BREACH_SPILL_OUT), -BREACH_SPILL_GAP)),
                        min(max(a + rr * math.sin(ang), c0 + BREACH_SPILL_GAP), c1 - BREACH_SPILL_GAP)))
        top_u, top_a = u + rng.uniform(-0.3, 0.3) * r, a + rng.uniform(-0.3, 0.3) * r
        # No face steeper than a walkable slope: the peak no higher than BREACH_SPILL_SLOPE
        # times its least reach to the lump's edge (the foot is sunk 0.05 u in the floor).
        reach = min(((q[0] - p[0]) * (top_a - p[1]) - (q[1] - p[1]) * (top_u - p[0]))
                    / (math.hypot(q[0] - p[0], q[1] - p[1]) or 1.0) for p, q in zip(rim, rim[1:] + rim[:1]))
        turned = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(rim, rim[1:] + rim[:1])) < 0
        reach = -reach if turned else reach
        high = min(rng.uniform(*BREACH_SPILL_HIGH) * near, BREACH_SPILL_SLOPE * reach - 0.05)
        if high < 0.2:
            continue
        peak = world(top_u, top_a, floor + high)
        for j in range(sides):
            p, q = rim[j], rim[(j + 1) % sides]
            pts = [world(p[0], p[1], floor - 0.05), world(q[0], q[1], floor - 0.05), peak]
            ux, uy, uz = (pts[1][0] - pts[0][0], pts[1][1] - pts[0][1], pts[1][2] - pts[0][2])
            wx, wy, wz = (pts[2][0] - pts[0][0], pts[2][1] - pts[0][1], pts[2][2] - pts[0][2])
            nx, ny, nz = uy * wz - uz * wy, uz * wx - ux * wz, ux * wy - uy * wx
            if nz < 0:
                nx, ny, nz = -nx, -ny, -nz
            ln = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
            mb._put_tri(pts, [(x * scale, -y * scale) for x, y, _z in pts], (nx / ln, ny / ln, nz / ln), mat)
