"""The frame or breach: a modifier per end.

Its functions: ``_add_opening``, ``_trim_breach_head``, ``_add_breach_rim``, ``add_breach_break``
and the wall breaking and its helpers, and ``opening_jambs``.

Each function takes the builder first, as ``mb``, and the corridor's ``passage`` where it reads
one. The module imports at load only the standard library, ``typing`` and ``..context``; it reads
``generators.geometry``'s names inside its bodies, when they run, so a test that patches one still
reaches it, and calls the builder's other methods through ``mb.``, so a patch on the class still
reaches them. ``MeshBuilder`` keeps each moved name as an alias of its function here.
"""

from __future__ import annotations

import math
import random
from typing import TYPE_CHECKING, Dict, List, Optional, Tuple

if TYPE_CHECKING:
    from ...geometry import Polygon
    from ...zone_spec import CorridorSpec, RoomSpec, ZoneSpec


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


def _trim_breach_head(mb, cor: CorridorSpec, spec: ZoneSpec, start: int) -> None:
    """End a breach's passage ceiling at its rim's face (S-392-Req-2). The rim's rock stands
    ``BREACH_SET_BACK`` behind the wall plane (``_add_breach_rim``), its head hanging down to
    the passage's top or under it, while the ceiling ran on to the plane: its front strip
    stood in front of the rock, under the broken wall's head, a thin dark line across the
    top of the hole (the user at 387: seed 2002 room_11's passage to room_10). The ceiling's
    faces this corridor added (from polygon ``start``) across the door are cut on the rim's
    face and keep the part in the passage; its edge then lies on the rock."""
    from ...geometry import BREACH_SET_BACK, _corridor_openings, breach_rim_end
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


def _add_opening(mb, cor: CorridorSpec, spec: ZoneSpec) -> None:
    """A frame or breach: closed solids across the corridor at the Transition's line. Their
    feet and heads stand past the floor and ceiling, as a Feature's do, and the floor runs
    on under them, so it stays flush. A frame's jambs match and carry a lintel; timber jambs
    stand their planks upright and stop under it. A breach's are broken and uneven, with
    nothing over them."""
    from ...geometry import OPENING_INTO_WALL, breach_drop, breach_outline, breach_slant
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
        from ...shapes.passage_frames import TIMBER
        from .frames import _strip_of
        under = t.z + cor.height - t.lintel
        timber = t.material == TIMBER
        casing = _strip_of(t.material)
        casing = casing if casing.widths else None          # a moulded band, as iron's
        # A post of timber or of casing stops under the beam: run on behind it, their faces
        # would lie on the same planes with their pictures turned two ways, and flicker.
        post_head = under if timber or casing else head
        dress = _upright_planks(mat) if timber else None
        for sign in (-1, 1):
            inner = sign * (hw - t.jamb)
            first = len(mb.vertices)
            mb._add_solid(plan([(lo, inner), (hi, inner), (hi, sign * back), (lo, sign * back)]),
                          foot, post_head, mat, mat, dress=dress)
            if casing:
                _lay_casing(mb, first, cor, casing, beam=False)
        first = len(mb.vertices)
        mb._add_solid(plan([(lo, -back), (hi, -back), (hi, back), (lo, back)]),
                      under, head, mat, mat)
        if casing:
            _lay_casing(mb, first, cor, casing, beam=True)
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

    # The broken rock across a dark passage is dark with it (S-502); the rim round the hole, in
    # the room's wall, keeps the light rock.
    from ...textures.recipes import plain_rock
    across = mat if plain_rock(cor.wall_material) == cor.wall_material \
        else mb.material_id(spec.materials[cor.wall_material])
    mb._add_broken_piece(world, along, t.depth, -t.depth, (-back, back, foot, head), front, rear, m,
                         across)
    mb._add_breach_rim(cor, spec, dict(reaches), breach_drop(cor, spec, sloped=False), mat, rng)


def _upright_planks(material: int):
    """How ``_add_solid`` lays a timber post's sides (step 497): the picture's level planks
    turned to run up the post, at the picture's own scale, a plank starting at the corner to a
    viewer's left."""

    def dress(mb, a, b, low, high, normal, row) -> bool:
        scale = mb._uv_scale[material]
        right = math.dist(a, b) * scale
        mb._add_face([(a[0], a[1], low), (a[0], a[1], high), (b[0], b[1], high), (b[0], b[1], low)],
                     [(low * scale, right), (high * scale, right), (high * scale, 0.0), (low * scale, 0.0)],
                     normal, material)
        return True

    return dress


def _lay_casing(mb, first: int, cor: CorridorSpec, strip, beam: bool) -> None:
    """Lay a casing's band along one bar of a frame (step 497), over the vertices from
    ``first`` on: across each face of the bar the picture's height fills the face's width, and
    along it the picture repeats every ``strip.widths`` such widths, so a rivet is round on
    every face. ``strip`` is the casing's (``frames._strip_of``); a ``beam`` runs across the
    passage, a post up it."""
    t = cor.transition
    line, middle = (t.x, t.y) if t.along_x else (t.y, t.x)
    half = cor.width / 2
    for vertex in mb.vertices[first:]:
        place = (vertex.x, vertex.y) if t.along_x else (vertex.y, vertex.x)
        normal = (vertex.nx, vertex.ny) if t.along_x else (vertex.ny, vertex.nx)
        ahead, aside = place[0] - line, place[1] - middle
        up = vertex.z - t.z
        faces_along = abs(normal[0]) > 0.7                  # a bar's face a walker meets
        if beam:
            run, total = aside + half, 2 * half
            across, wide = (cor.height - up, t.lintel) if faces_along else (ahead + t.depth, 2 * t.depth)
        else:
            run, total = up, cor.height - t.lintel
            across, wide = (half - abs(aside), t.jamb) if faces_along else (ahead + t.depth, 2 * t.depth)
        vertex.u, vertex.v = strip.uv(run, total, across, wide, 1.0)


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
    from ...geometry import (BREACH_RIM_BEHIND, BREACH_RIM_OUT, BREACH_RIM_OVER, BREACH_SET_BACK,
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
        aside = _stands_aside(cor, spec, end, axis, plane, inward, (c0 + c1) / 2)
        ins = (_beside_aslant(reaches[-1], -aside), drop, _beside_aslant(reaches[1], aside))
        rock, m_r = breach_outline(c0, c1, foot, top, ins, (0.0, 0.0, 0.0), rng)
        rock_rear = breach_slant(rock, m_r, c0, c1, top, ins, (0.0, 0.0, 0.0), rng)
        mb._add_broken_piece(world, n_in, -BREACH_SET_BACK, -BREACH_RIM_OUT,
                             (c0 - BREACH_RIM_BEHIND, c1 + BREACH_RIM_BEHIND, foot, head), rock, rock_rear,
                             m_r, mat)
        if abs(t.z - floor) <= 0.3:           # on a ramp the passage's floor leaves the door's
            # in the passage's own floor, so its ground runs on under the loose rock
            line = t.x if t.along_x else t.y
            mb._add_breach_spill(world, c0, c1, floor, ins,
                                 mb.material_id(spec.materials[cor.floor_material]), rng,
                                 line_u=(line - plane) * inward)
        mb.ctx.breach_rims[cor.id] = (room, side, c0, c1, top, floor, ins, (rock, rock_rear), m_r,
                                      random.Random(f"{t.x:.2f},{t.y:.2f},wall"))


#: How far behind a door a passage is asked where it stands (u), and the least it stands aside
#: of the door there to count: a passage that leaves its door square stays within it.
ASIDE_AT, ASIDE_LEAST = 8.0, 1.0


def _stands_aside(cor: CorridorSpec, spec: ZoneSpec, end: str, axis: int, plane: float,
                  inward: float, middle: float) -> float:
    """How far to one side of its door the passage's middle line stands ``ASIDE_AT`` behind the
    wall, along the wall: above 0 toward the door's high end, below 0 toward its low end, and
    0 for a passage that leaves the door square."""
    from ...geometry import corridor_route
    rooms = {r.id: r for r in spec.rooms}
    points = list(cor.path or corridor_route(cor, rooms).waypoints)
    if end == "to":
        points.reverse()
    deep = [(-inward * (p[axis] - plane), p[1 - axis]) for p in points]
    for (near, s0), (far, s1) in zip(deep, deep[1:]):
        if far >= ASIDE_AT > near:
            aside = s0 + (s1 - s0) * (ASIDE_AT - near) / (far - near) - middle
            return aside if abs(aside) >= ASIDE_LEAST else 0.0
    return 0.0


def _beside_aslant(reach: float, away: float) -> float:
    """How far a breach's jamb comes in from one side of its door, where the passage stands
    ``away`` u clear of that side. A passage that leaves its door aslant has already drawn that
    far back from the jamb's line, so the jamb comes in that much less: else it stands out
    into the passage as a thin slab (S-507-Req-3)."""
    return max(reach - max(away, 0.0), 0.0)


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
    from ...geometry import (BREACH_BRICK, BREACH_RIM_OVER, BREACH_SET_BACK, breach_backed,
                             breach_outline, breach_slant)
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
                         m, wall_mat, front_uv=uv, slots=slots)
    # Where the wall breaks back up to the top of the break, it starts again BREACH_SET_BACK
    # in front of the rock behind it, both ending at ``head``: the step is closed over (S-489).
    step = ((0.0, c0), (0.0, c1), (-BREACH_SET_BACK, c1), (-BREACH_SET_BACK, c0))
    for corners in (step[:3], (step[0], step[2], step[3])):
        mb._put_tri([world(u, a, head) for u, a in corners], [uv(a, head - u) for u, a in corners],
                    (0.0, 0.0, -1.0), wall_mat)


def _wall_beside(mb, axis: int, plane: float, inward: float, mat: int, edge: float, sign: float,
                 z0: float, z1: float, reach: Optional[float] = None) -> bool:
    """Whether a face of material ``mat`` in the wall plane, facing into the room, stands
    beyond ``edge`` along it (``sign`` the way out) within ``reach`` (u), between ``z0``
    and ``z1``; ``reach`` defaults to ``BREACH_BESIDE``."""
    from ...geometry import BREACH_BESIDE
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
    from ...geometry import BREACH_SNAP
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
    from ...geometry import Polygon, Vertex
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
                      front_uv=None, slots=None) -> None:
    """A broken piece across an opening (S-336-Req-1): ``box`` (``(a0, a1, z0, z1)``
    along it) but for a hole inside the outline ``front`` at ``u_front`` and ``rear`` at
    ``u_back`` (:func:`breach_outline`, ``m`` points a side), so its faces through the
    hole slant. ``world(u, a, z)`` places a point; ``n_in`` is the way ``u`` grows. Its
    front faces that way (UVs from ``front_uv(a, z)`` where given, as a broken wall's
    line up with the wall), its back the other, the faces round the hole into it."""
    from ...geometry import breach_no_ledge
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
        # The face's normal in the wall's plane. The outline runs up the high side, over the
        # head and down the low one, so the hole is on its left, however a tooth leans (S-489).
        na, nz = f0[1] - f1[1], f1[0] - f0[0]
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
    from ...geometry import (BREACH_SPILL_GAP, BREACH_SPILL_HIGH, BREACH_SPILL_LUMPS,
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


def opening_jambs(cor):
    """The frame's or breach's jamb line, ``passage.opening`` (``add_corridor``): the
    Transition's axis, its line and middle, its reach either side and its jamb, or None (no
    frame or breach, or no jamb)."""
    from ...geometry import OPENING_INTO_WALL
    t = cor.transition
    opening = (t.along_x, t.x if t.along_x else t.y, t.y if t.along_x else t.x,
               t.depth + OPENING_INTO_WALL, t.jamb)             if t is not None and t.form in ("frame", "breach") and t.jamb > 0 else None
    return opening
