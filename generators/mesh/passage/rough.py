"""The rough leg: a body, built in place of the straight leg.

Its functions: ``_add_rough_leg`` and ``_two_anchor_runs`` (task 6). A mouth's splay and a frame's
or breach's jamb line are worked inside it.

Each function takes the builder first, as ``mb``, and the corridor's ``passage`` where it reads
one. The module imports at load only the standard library, ``typing`` and ``..context``; it reads
``generators.geometry``'s names inside its bodies, when they run, so a test that patches one still
reaches it, and calls the builder's other methods through ``mb.``, so a patch on the class still
reaches them. ``MeshBuilder`` keeps each moved name as an alias of its function here.
"""

from __future__ import annotations

import math
import random
from typing import Dict, List, Tuple

from ..context import NO_PASSAGE


def _two_anchor_runs(pts, start: float, end: float) -> List[float]:
    """A wall's texture run at each piece's first point, ``pts`` its plan points in order:
    counted on from ``start`` at the first point and back from ``end`` at the last, the two
    meeting at the sharpest fold between pieces (where a break can't show on a flat), so
    the wall starts and ends where the world puts it whatever its pieces' wobble (step 435).
    A wall with no fold (all its pieces in line) runs from ``start`` throughout."""
    n = len(pts) - 1
    lens = [math.dist(pts[i], pts[i + 1]) for i in range(n)]
    fold, best = n, 1e-6
    for i in range(1, n):
        if lens[i - 1] < 1e-9 or lens[i] < 1e-9:
            continue
        (ax, ay), (bx, by), (cx, cy) = pts[i - 1], pts[i], pts[i + 1]
        turn = 1.0 - ((bx - ax) * (cx - bx) + (by - ay) * (cy - by)) / (lens[i - 1] * lens[i])
        if turn > best:
            fold, best = i, turn
    out, run = [], start
    for i in range(fold):
        out.append(run)
        run += lens[i]
    back = [0.0] * (n - fold)
    run = end
    for i in range(n - 1, fold - 1, -1):
        run -= lens[i]
        back[i - fold] = run
    return out + back


def _add_rough_leg(mb, fx, fy, fz, tx, ty, tz, along_x, hw, height, rough,
                   floor_mat, wall_mat, ceiling_mat, flat_runout=True, passage=None):
    """A leg with broken walls and a moving ceiling, square where it meets a room or
    a bend. The floor is the same floor at the same heights, its full width, so every
    route and continuity check holds; only what stands on it moves in, by up to
    ``rough`` of the width each side and of the height above. ``flat_runout`` False (a
    planned stair's leg built as a ramp) keeps the rise over the whole leg, as
    ``_corridor_openings`` reads its door."""
    from ...geometry import MAX_SEG_RISE, MOUTH_CLEAR, MOUTH_LEAST, Polygon, ROUGH_SPACING, Vertex
    if passage is None:
        passage = NO_PASSAGE
    axis = 0 if along_x else 1
    a, b = ((fx, fy), (tx, ty)) if (fx, fy)[axis] <= (tx, ty)[axis] else ((tx, ty), (fx, fy))
    a_z, b_z = (fz, tz) if a == (fx, fy) else (tz, fz)
    a_pos, b_pos = a[axis], b[axis]
    run = b_pos - a_pos
    if run < 1e-6:
        return
    cross = fy if along_x else fx       # the from end's line, as a straight leg runs
    c0, c1 = cross - hw, cross + hw
    # An end inside a room's door (``_wall_point``'s inset) keeps its walls square, its
    # ceiling level and its floor flat to the wall plane, so they meet the door's jambs,
    # lintel and the room's floor there (step 256): the walls bend and the floor rises
    # only between the planes. ``knots`` are the sections.
    pa = mb._door_runout(axis, cross, a_pos, b_pos, passage=passage)
    pb = mb._door_runout(axis, cross, b_pos, a_pos, passage=passage)
    pa = a_pos if pa is None else pa
    pb = b_pos if pb is None else pb
    share = 1.0 if flat_runout else (pb - pa) / run
    n = max(int(math.ceil(abs(b_z - a_z) * share / MAX_SEG_RISE)),
            int(math.ceil((pb - pa) / (ROUGH_SPACING if rough > 0 else 2 * ROUGH_SPACING))), 1)
    knots = [pa + (pb - pa) * i / n for i in range(n)] + [pb]
    if pa > a_pos:
        knots.insert(0, a_pos)
    if pb < b_pos:
        knots.append(b_pos)
    rng = random.Random(f"{a_pos:.2f},{c0:.2f},{b_pos:.2f}")
    s0, s1, fall = [0.0] * len(knots), [0.0] * len(knots), [0.0] * len(knots)
    first = 2 if pa > a_pos else 1
    for i in range(first, first + n - 1):
        s0[i] = rng.uniform(0.0, rough * 2 * hw)
        s1[i] = rng.uniform(0.0, rough * 2 * hw)
        fall[i] = rng.uniform(0.0, rough * height)
    opening = passage.opening
    if opening is not None and opening[0] == along_x and abs(opening[2] - cross) < 0.01:
        # Across a frame or breach the walls come in no further than its jambs, at each
        # bend whose wall pieces reach the opening (the walls run straight between), or
        # the two narrow it past the width the jambs leave (step 120: 11.9 u for 12 u).
        line, _, reach, jamb = opening[1:]
        for i in range(len(knots)):
            p_lo, p_hi = knots[max(i - 1, 0)], knots[min(i + 1, len(knots) - 1)]
            if p_lo <= line + reach and p_hi >= line - reach:
                s0[i], s1[i] = min(s0[i], jamb), min(s1[i], jamb)
    for f in passage.frames:
        if f.along_x != along_x or abs(f.middle - cross) > 0.01:
            continue
        for i in range(len(knots)):
            p_lo, p_hi = knots[max(i - 1, 0)], knots[min(i + 1, len(knots) - 1)]
            if p_lo <= f.line + f.reach and p_hi >= f.line - f.reach:
                s0[i], s1[i] = min(s0[i], f.wall_in), min(s1[i], f.wall_in)
                fall[i] = min(fall[i], f.roof_in)

    def z_at(i):
        if len(knots) == n + 1:
            return a_z + (b_z - a_z) * i / n
        if not flat_runout:
            return a_z + (b_z - a_z) * (knots[i] - a_pos) / run
        return a_z + (b_z - a_z) * min(max((knots[i] - pa) / (pb - pa), 0.0), 1.0)

    # The floor's heights at the knots, as before any mouth's knot goes in.
    zk = [z_at(i) for i in range(len(knots))]
    # A mouth (S-392-Req-1): at a door's plane the walls stand out along it by its splay
    # (``e0`` on the c0 side, ``e1`` on the c1) and its head higher, back to the passage's
    # own at a knot ``depth`` in.
    e0, e1 = [0.0] * len(knots), [0.0] * len(knots)
    # A cave's mouth (S-505-Req-2): the leg stops behind the door and ``close_mouths`` lays
    # the rest. Where it is too short for that, the door keeps the mouth it had before.
    from .mouth import Entry, end_leg
    ends = [(plane, toward, passage.mouths.get((axis, plane)))
            for plane, toward in ((pa, 1), (pb, -1)) if plane not in (a_pos, b_pos)]
    both = sum(isinstance(m, Entry) for _p, _t, m in ends) == 2
    stopped = set()
    for plane, toward, mouth in ends:
        if not isinstance(mouth, Entry):
            continue
        reach = pb - pa if both else (b_pos - pa if toward > 0 else pb - a_pos)
        if end_leg(mouth.site, knots, (s0, s1, fall, e0, e1), zk, plane, toward, c0, c1,
                   along_x, both, reach):
            passage.mouths_done.add((axis, plane))
            stopped.add(plane)
    if stopped:
        if pa in stopped:
            a_pos = knots[0]
        if pb in stopped:
            b_pos, b_z = knots[-1], zk[-1]
        if len(knots) < 2 or b_pos - a_pos < 1e-6:
            return
    for plane, toward, mouth in ends:
        if mouth is None or plane in stopped or (isinstance(mouth, Entry) and mouth.site.today is None):
            continue
        lo, hi, depth, head = mouth[:4]
        if plane not in knots:
            continue
        i = knots.index(plane)
        nxt = knots[i + toward]
        if abs(nxt - plane) < MOUTH_LEAST:
            continue
        cut = i
        if abs(nxt - plane) < depth + MOUTH_CLEAR:
            # Too short a run for its own knot: the next one, square, ends the splay, unless
            # it is the other door's mouth, which keeps its own head (S-489).
            if (axis, nxt) not in passage.mouths_done:
                s0[i + toward] = s1[i + toward] = fall[i + toward] = 0.0
        else:
            at = i + 1 if toward > 0 else i
            z = zk[i] + (zk[i + toward] - zk[i]) * depth / abs(nxt - plane)
            knots.insert(at, plane + toward * depth)
            for arr, v in ((s0, 0.0), (s1, 0.0), (fall, 0.0), (e0, 0.0), (e1, 0.0), (zk, z)):
                arr.insert(at, v)
            cut = i if toward > 0 else i + 1
        e0[cut], e1[cut], fall[cut] = lo, hi, -head
        passage.mouths_done.add((axis, plane))
    scale = mb._uv_scale[wall_mat]

    def point(pos, cross, z):
        return (pos, cross, z) if along_x else (cross, pos, z)

    def wall(p0, q0, p1, q1, z0, z1, h0, h1, along0, back=False):
        """One wall piece from (p0, q0) to (p1, q1), floor on its left going that way.
        ``along0`` is the texture's run (world units) at (p0, q0); ``back`` gives it at
        (p1, q1) instead, for a wall whose pieces are laid against the knots' order.
        Returns the run at the piece's other end, so the next piece carries on from it
        (step 435: one wall's pieces counted the run the other way and every piece's
        bricks started off its neighbour's, a strip at each knot)."""
        pa, pb = point(p0, q0, 0.0), point(p1, q1, 0.0)
        dx, dy = pb[0] - pa[0], pb[1] - pa[1]
        length = math.hypot(dx, dy)
        if back:
            along0 -= length
        corners = [point(p0, q0, z0), point(p0, q0, h0), point(p1, q1, h1), point(p1, q1, z1)]
        uvs = [(-along0 * scale, -z0 * scale), (-along0 * scale, -h0 * scale),
               (-(along0 + length) * scale, -h1 * scale), (-(along0 + length) * scale, -z1 * scale)]
        mb._add_face(corners, uvs, (-dy / length, dx / length, 0.0), wall_mat)
        return along0 if back else along0 + length

    # One floor, on shared vertices: the walk gate then sees it joined without
    # working out a seam between every two pieces.
    floor_scale = mb._uv_scale[floor_mat]
    floor_at: Dict[Tuple[float, float, float], int] = {}

    def floor_vertex(x, y, z):
        k = floor_at.get((x, y, z))
        if k is None:
            k = floor_at[(x, y, z)] = len(mb.vertices)
            mb.vertices.append(Vertex(x=x, y=y, z=z, nx=0, ny=0, nz=1,
                                      u=x * floor_scale, v=-y * floor_scale))
        return k

    def floor_quad(*corners):
        a_, b_, c_, d_ = (floor_vertex(*c) for c in corners)
        mb.polygons.append(Polygon(a_, b_, c_, floor_mat, 0))
        mb.polygons.append(Polygon(a_, c_, d_, floor_mat, 0))

    # Each wall's run is where the world puts it (``add_quad``'s ``u``, the right of a
    # viewer facing the wall) at both ends of the leg, so its walls line up with the walls
    # they meet there (a room's jamb, a bend's, the next leg's): the wall laid with the
    # knots counts up from ``a_pos`` to ``b_pos``, the one laid against them down from
    # ``-a_pos`` to ``-b_pos``. A rough wall's pieces are longer than the leg, so the two
    # counts meet at the wall's sharpest fold (``_two_anchor_runs``), not on a flat.
    def side(off):
        return [(knots[i], off(i)) for i in range(len(knots))]

    a_side = side(lambda i: c0 - e0[i] + s0[i])
    b_side = side(lambda i: c1 + e1[i] - s1[i])
    fore_runs = _two_anchor_runs(a_side if along_x else b_side, a_pos, b_pos)
    back_runs = [-r for r in _two_anchor_runs(b_side if along_x else a_side, a_pos, b_pos)]
    for i in range(len(knots) - 1):
        fore, back = fore_runs[i], back_runs[i]
        # The far end exactly (the last knot is ``b_pos``, not a + (b - a), which can miss
        # b by an ulp): where the next piece starts at b (a leg split at a Seam) the two
        # sections then fell either side of a 0.01 u key, an open seam to the gate (step
        # 228: P-2-93, a frame at x 99.605 met at 99.60500000000002).
        p0, p1 = knots[i], knots[i + 1]
        z0, z1 = zk[i], (b_z if i == len(knots) - 2 else zk[i + 1])
        h0, h1 = z0 + height - fall[i], z1 + height - fall[i + 1]
        # The strip's sides at each knot: the passage's, or a mouth's splayed (``e0``, ``e1``).
        a0, a1, b0, b1 = c0 - e0[i], c0 - e0[i + 1], c1 + e1[i], c1 + e1[i + 1]
        # The floor and ceiling as _seg_quad lays them, full width, walls of no length.
        if along_x:
            floor_quad((p0, a0, z0), (p1, a1, z1), (p1, b1, z1), (p0, b0, z0))
            mb.add_quad((p0, b0, h0), (p1, b1, h1), (p1, a1, h1), (p0, a0, h0),
                        normal=(0, 0, -1), material=ceiling_mat)
            wall(p0, a0 + s0[i], p1, a1 + s0[i + 1], z0, z1, h0, h1, fore)
            wall(p1, b1 - s1[i + 1], p0, b0 - s1[i], z1, z0, h1, h0, back, back=True)
        else:
            floor_quad((a0, p0, z0), (b0, p0, z0), (b1, p1, z1), (a1, p1, z1))
            mb.add_quad((a1, p1, h1), (b1, p1, h1), (b0, p0, h0), (a0, p0, h0),
                        normal=(0, 0, -1), material=ceiling_mat)
            wall(p1, a1 + s0[i + 1], p0, a0 + s0[i], z1, z0, h1, h0, back, back=True)
            wall(p0, b0 - s1[i], p1, b1 - s1[i + 1], z0, z1, h0, h1, fore)
