"""Corridor legs and junctions: straight, ramped, stepped, rough and winding legs,
corners, junctions and a corridor's end wall.

The functions of ``geometry.MeshBuilder``'s corridor legs and junctions family (re-architecture
phase 5, step 1), each taking the builder first as ``mb``; ``MeshBuilder`` keeps each name as an
alias. They read ``generators.geometry``'s names inside their bodies, when they run, so a test
that patches one still reaches them, and call the builder's other methods through ``mb``. The
corridor funnel (``add_corridor``, ``_emit_route``, ``_add_leg`` and their per-corridor helpers)
stays on the builder for steps 3 and 4, and the planners other parts call (``_bend_square``,
``_wall_point`` and the rest) for step 2.
"""

from __future__ import annotations

import math
import random
from typing import TYPE_CHECKING, Dict, List, Tuple

from .context import NO_PASSAGE

if TYPE_CHECKING:
    from ..zone_spec import CorridorSpec, ZoneSpec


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


def add_end_wall(mb, cor: CorridorSpec, spec: ZoneSpec) -> None:
    """The entryway's dead end (step 346, ``CorridorSpec.entryway``): a wall across its last
    leg where it ends, corridor wide and floor to ceiling, in its wall material, facing back
    down it, so the passage behind the player is closed. A corridor's legs end open, into
    the room their door is cut in; this one ends in no room."""
    from ..geometry import corridor_route
    route = corridor_route(cor, {r.id: r for r in spec.rooms})
    (px, py), (qx, qy) = route.waypoints[-2], route.waypoints[-1]
    along_x = route.axes[-1]
    out = (1.0 if qx >= px else -1.0) if along_x else (1.0 if qy >= py else -1.0)
    hw, lo, hi = cor.width / 2, cor.to_z, cor.to_z + cor.height
    mat = mb.material_id(spec.materials[cor.wall_material])
    if along_x:
        normal = (-out, 0.0, 0.0)
        a, b = (qx, qy - hw), (qx, qy + hw)
    else:
        normal = (0.0, -out, 0.0)
        a, b = (qx - hw, qy), (qx + hw, qy)
    # CCW seen from the corridor: the viewer's right is (-normal) x up.
    rx, ry = -normal[1], normal[0]
    if (b[0] - a[0]) * rx + (b[1] - a[1]) * ry < 0:
        a, b = b, a
    mb.add_quad((a[0], a[1], lo), (b[0], b[1], lo), (b[0], b[1], hi), (a[0], a[1], hi),
                normal=normal, material=mat)


def _junctions(mb, spec: ZoneSpec):
    """``routing.junctions`` of ``spec``, once per build."""
    from ..routing import junctions
    key = (id(spec), "junctions")
    if key not in mb.ctx.mouth_cache:
        mb.ctx.mouth_cache[key] = junctions(spec)
    return mb.ctx.mouth_cache[key]


def _junction_cuts(mb, cor: CorridorSpec, spec: ZoneSpec):
    """Where ``cor``'s legs stop for a junction's square (S-430-Req-2): ``(axis, cross, lo,
    hi, z)`` per junction it takes part in, ``axis`` its leg's, ``cross`` the leg's centre
    line, ``lo..hi`` the square along it and ``z`` its floor, which the leg's parts either
    side meet."""
    out = []
    for j in mb._junctions(spec):
        for side in (0, 1):
            if j.ids[side] != cor.id:
                continue
            x0, y0, x1, y1 = j.square
            along_x = j.axes[side]
            cross = (y0 + y1) / 2 if along_x else (x0 + x1) / 2
            lo, hi = (x0, x1) if along_x else (y0, y1)
            out.append((0 if along_x else 1, cross, lo, hi, j.z))
    return tuple(out)


def add_junction(mb, j, spec: ZoneSpec) -> None:
    """A junction's square (S-430-Req-2, ``routing.Junction``): one floor at its height,
    which each passage's legs either side meet flush (``_add_leg``), and one roof at the
    higher passage's. A lower passage's arms open under a lintel down to their own roof.
    No wall stands in the square; the arms' walls end at its corners."""
    from ..routing import JUNCTION_FLUSH
    by_id = {c.id: c for c in spec.corridors}
    a, b = by_id[j.ids[0]], by_id[j.ids[1]]
    floor_mat = mb.material_id(spec.materials[a.floor_material])
    ceiling_mat = mb.material_id(spec.materials[a.ceiling_material])
    x0, y0, x1, y1 = j.square
    z = j.z
    top = z + max(a.height, b.height)
    mb.add_quad((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z),
                normal=(0, 0, 1), material=floor_mat)
    mb.add_quad((x0, y1, top), (x1, y1, top), (x1, y0, top), (x0, y0, top),
                normal=(0, 0, -1), material=ceiling_mat)
    for cor, along_x in ((a, j.axes[0]), (b, j.axes[1])):
        if z + cor.height >= top - JUNCTION_FLUSH:
            continue
        wall_mat = mb.material_id(spec.materials[cor.wall_material])
        if along_x:
            sides = ((((x0, y0), (x0, y1)), (1.0, 0.0)), (((x1, y0), (x1, y1)), (-1.0, 0.0)))
        else:
            sides = ((((x0, y0), (x1, y0)), (0.0, 1.0)), (((x0, y1), (x1, y1)), (0.0, -1.0)))
        for (p, q), inward in sides:
            mb._vwall(p, q, z + cor.height, top, inward, wall_mat)


def _add_corner_walls(mb, waypoints, axes, i, cz, hw, height, wall_mat):
    """Wall the bend square at waypoint i on its closed sides.

    The two sides facing the previous and next waypoints are where the
    legs join, so they stay open. The other two are walled, except where
    another part of the corridor's floor lies right past them (a second
    bend square sharing an edge when the jog is shorter than a corridor
    width, and the leg leaving it).
    """
    cx, cy = waypoints[i]
    sq = mb._bend_square(waypoints, i, hw)
    # Floor rectangles of the rest of the route: every leg at full length,
    # every other bend square.
    others = []
    for k in range(len(waypoints) - 1):
        (ax, ay), (bx, by) = waypoints[k], waypoints[k + 1]
        if axes[k]:
            others.append((min(ax, bx), ay - hw, max(ax, bx), ay + hw))
        else:
            others.append((ax - hw, min(ay, by), ax + hw, max(ay, by)))
    for j in range(1, len(waypoints) - 1):
        if j != i:
            others.append(mb._bend_square(waypoints, j, hw))

    def toward(p):
        """The side of the square facing waypoint p."""
        dx, dy = p[0] - cx, p[1] - cy
        if abs(dx) >= abs(dy):
            return "E" if dx > 0 else "W"
        return "N" if dy > 0 else "S"

    open_sides = {toward(waypoints[i - 1]), toward(waypoints[i + 1])}
    eps = 1e-6
    for side in ("S", "N", "W", "E"):
        if side in open_sides:
            continue
        along_x = side in "SN"
        plane = {"S": sq[1], "N": sq[3], "W": sq[0], "E": sq[2]}[side]
        out = -1.0 if side in "SW" else 1.0
        lo, hi = (sq[0], sq[2]) if along_x else (sq[1], sq[3])
        covered = []
        for (rx0, ry0, rx1, ry1) in others:
            # Does this rectangle hold the floor just outside the side?
            n0, n1 = (ry0, ry1) if along_x else (rx0, rx1)
            inside = (n0 <= plane + eps and n1 > plane + eps) if out > 0 \
                else (n0 < plane - eps and n1 >= plane - eps)
            if inside:
                c0, c1 = (rx0, rx1) if along_x else (ry0, ry1)
                c0, c1 = max(lo, c0), min(hi, c1)
                if c1 > c0:
                    covered.append((c0, c1))
        pos = lo
        for c0, c1 in sorted(covered) + [(hi, hi)]:
            if c0 > pos + eps:
                mb._add_bend_wall(side, plane, pos, c0, cz, cz + height,
                                  wall_mat)
            pos = max(pos, c1)


def _add_bend_wall(mb, side, plane, a, b, lo, hi, wall_mat):
    """One wall rectangle on side `side` of a bend square, a..b along the
    side, lo..hi in Z, facing into the square."""
    if side == "S":     # y = plane, normal +Y
        mb.add_quad((a, plane, lo), (a, plane, hi), (b, plane, hi),
                    (b, plane, lo), normal=(0, 1, 0), material=wall_mat)
    elif side == "N":   # y = plane, normal -Y
        mb.add_quad((b, plane, lo), (b, plane, hi), (a, plane, hi),
                    (a, plane, lo), normal=(0, -1, 0), material=wall_mat)
    elif side == "W":   # x = plane, normal +X
        mb.add_quad((plane, b, lo), (plane, b, hi), (plane, a, hi),
                    (plane, a, lo), normal=(1, 0, 0), material=wall_mat)
    else:               # "E": x = plane, normal -X
        mb.add_quad((plane, a, lo), (plane, a, hi), (plane, b, hi),
                    (plane, b, lo), normal=(-1, 0, 0), material=wall_mat)


def _add_straight_leg(mb, fx, fy, fz, tx, ty, tz, along_x, hw, height,
                      steps, floor_mat, wall_mat, ceiling_mat, runout=True, passage=None):
    """
    Build one straight axis-aligned leg between two points that share the
    cross coordinate (collinear along the run axis). Ramps or steps between
    fz and tz. This is the single-segment primitive both straight and
    L-shaped corridors are built from.
    """
    if along_x:
        if fx <= tx:
            a_pos, a_z, b_pos, b_z = fx, fz, tx, tz
        else:
            a_pos, a_z, b_pos, b_z = tx, tz, fx, fz
        cross = fy
    else:
        if fy <= ty:
            a_pos, a_z, b_pos, b_z = fy, fz, ty, tz
        else:
            a_pos, a_z, b_pos, b_z = ty, tz, fy, fz
        cross = fx
    c0, c1 = cross - hw, cross + hw

    # Degenerate leg (zero length) — nothing to build.
    if abs(b_pos - a_pos) < 1e-6:
        return

    # A rising leg's end inside a room's door (``_wall_point``'s inset) stays flat to the
    # wall plane, so the slope starts there, level with the room's floor (step 256). A
    # planned stair's leg built as a ramp (steps < 0) or a Bridge's (``runout`` False)
    # keeps its rise, as ``_corridor_openings`` reads its door.
    if abs(b_z - a_z) > 0.01 and steps >= 0 and runout:
        axis = 0 if along_x else 1
        pa = mb._door_runout(axis, cross, a_pos, b_pos, passage=passage)
        pb = mb._door_runout(axis, cross, b_pos, a_pos, passage=passage)
        if pa is not None and pa < (b_pos if pb is None else pb):
            mb._add_ramp_corridor(a_pos, a_z, pa, a_z, c0, c1, height, along_x,
                                  floor_mat, wall_mat, ceiling_mat)
            a_pos = pa
        if pb is not None and pb > a_pos:
            mb._add_ramp_corridor(pb, b_z, b_pos, b_z, c0, c1, height, along_x,
                                  floor_mat, wall_mat, ceiling_mat)
            b_pos = pb

    if steps > 0 and abs(b_z - a_z) > 0.01:
        mb._add_stepped_corridor(a_pos, a_z, b_pos, b_z, c0, c1,
                                 height, steps, along_x,
                                 floor_mat, wall_mat, ceiling_mat)
    else:
        mb._add_ramp_corridor(a_pos, a_z, b_pos, b_z, c0, c1,
                              height, along_x,
                              floor_mat, wall_mat, ceiling_mat)


def _add_rough_leg(mb, fx, fy, fz, tx, ty, tz, along_x, hw, height, rough,
                   floor_mat, wall_mat, ceiling_mat, flat_runout=True, passage=None):
    """A leg with broken walls and a moving ceiling, square where it meets a room or
    a bend. The floor is the same floor at the same heights, its full width, so every
    route and continuity check holds; only what stands on it moves in, by up to
    ``rough`` of the width each side and of the height above. ``flat_runout`` False (a
    planned stair's leg built as a ramp) keeps the rise over the whole leg, as
    ``_corridor_openings`` reads its door."""
    from ..geometry import MAX_SEG_RISE, MOUTH_CLEAR, MOUTH_LEAST, Polygon, ROUGH_SPACING, Vertex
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
            int(math.ceil((pb - pa) / ROUGH_SPACING)), 1)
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
    for plane, toward in ((pa, 1), (pb, -1)):
        mouth = passage.mouths.get((axis, plane))
        if mouth is None or plane in (a_pos, b_pos):
            continue
        lo, hi, depth, head = mouth[:4]
        i = knots.index(plane)
        nxt = knots[i + toward]
        if abs(nxt - plane) < MOUTH_LEAST:
            continue
        cut = i
        if abs(nxt - plane) < depth + MOUTH_CLEAR:
            # Too short a run for its own knot: the next one, square, ends the splay.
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
            mb.add_quad((a0, p1, h1), (b1, p1, h1), (b0, p0, h0), (a0, p0, h0),
                        normal=(0, 0, -1), material=ceiling_mat)
            wall(p1, a1 + s0[i + 1], p0, a0 + s0[i], z1, z0, h1, h0, back, back=True)
            wall(p0, b0 - s1[i], p1, b1 - s1[i + 1], z0, z1, h0, h1, fore)


def _add_winding_leg(mb, line, fz, tz, hw, height, rough, floor_mat, wall_mat, ceiling_mat,
                     flat_ends=False, zs=None, passage=None) -> bool:
    """A rough leg built along a winding centreline (``routing.winding_legs``), winding-tunnels
    task 3. The floor is a strip ``hw`` either side of ``line``, mitred at each turn, its
    height running from ``fz`` to ``tz`` along the path and level across it. Each run between
    turns is cut so no piece rises more than MAX_SEG_RISE (docs/LESSONS.md "A ramp must be
    SUBDIVIDED") or runs past ROUGH_SPACING. The walls stand on the strip's edges with the
    rough leg's wobble (in by up to ``rough`` × the width), the ceiling follows the strip and
    falls by up to ``rough`` × the height. ``line`` starts and ends on axis-aligned runs, so
    both ends are the straight leg's square ends: the same corners at the same heights,
    which weld to the bend square or the room's opening as ``_add_rough_leg``'s do.

    False, building nothing, when a mitre would fold the strip's inner edge back on itself
    (a turn too sharp for the width): the caller builds the straight leg instead.

    ``flat_ends`` (a whole route's ``path``, winding-routes task 2): the floor stays at ``fz``
    over the line's first run and at ``tz`` over its last (the run-outs), the rise spread over
    the runs between by their spans across the strip (``routing.path_zs``, step 265), as
    ``transitions.path_pieces`` lays it. False, building
    nothing, when there is a rise but no run between to carry it.

    ``zs`` (one height per vertex of ``line``: part of a path cut at a Seam,
    ``routing.split_path``) sets the floor there instead, rising evenly along each run;
    ``fz`` and ``tz`` are then unused."""
    from ..geometry import (DOOR_TRIM_EPS, MAX_SEG_RISE, MOUTH_CLEAR, MOUTH_LEAST, Polygon, ROUGH_SPACING,
                            Vertex, _start_run, path_zs, strip_corners)
    from ..routing import line_run
    if passage is None:
        passage = NO_PASSAGE
    pts = [(float(x), float(y)) for x, y in line]
    m = len(pts) - 1
    # The strip's corners at each vertex of the line: (left, right), mitred where it turns;
    # None when an edge would run backward along a run (the strip folds over).
    corners = strip_corners(pts, hw)
    if corners is None:
        return False
    seg = [math.hypot(pts[j + 1][0] - pts[j][0], pts[j + 1][1] - pts[j][1]) for j in range(m)]

    total = sum(seg)
    if flat_ends:
        if abs(tz - fz) > 0.01 and line_run(pts, hw) <= 1e-6:
            return False
        # Spread by each run's span across the strip (step 265): a bend's inner edge
        # climbs at the line's grade, no steeper.
        zs = path_zs(pts, fz, tz, hw)
    # Sections across the strip: (left, right, floor z), level across.
    sections = []
    where = []          # each section's (run, t along it)
    run_z = []          # each run's floor heights at its ends
    done = 0.0
    if zs is not None:
        fz, tz = zs[0], zs[-1]
    for j in range(m):
        if zs is not None:
            za, zb = zs[j], zs[j + 1]
        else:
            za = fz + (tz - fz) * done / total
            done += seg[j]
            zb = tz if j == m - 1 else fz + (tz - fz) * done / total
        n = max(int(math.ceil(abs(zb - za) / MAX_SEG_RISE)), int(math.ceil(seg[j] / ROUGH_SPACING)), 1)
        (la, ra), (lb, rb) = corners[j], corners[j + 1]
        run_z.append((za, zb))
        for k in range(n):
            t = k / n
            sections.append(((la[0] + (lb[0] - la[0]) * t, la[1] + (lb[1] - la[1]) * t),
                             (ra[0] + (rb[0] - ra[0]) * t, ra[1] + (rb[1] - ra[1]) * t),
                             za + (zb - za) * t))
            where.append((j, t))
    sections.append((corners[m][0], corners[m][1], tz))
    where.append((m - 1, 1.0))

    # An end inside a room's door (``_wall_point``'s inset) gets a section on the wall
    # plane, where each edge of the strip crosses it, square (no wobble, no fall): the
    # walls run straight along the strip's edges to it and meet the door's jambs and
    # lintel there (step 256), and the strip's sections between it and the end go.
    square = []
    planes_at = {}      # each square end's door, (axis, plane)
    for first in (True, False):
        j = 0 if first else m - 1
        end, nxt = (pts[0], pts[1]) if first else (pts[m], pts[m - 1])
        door = mb._door_at(end, nxt, passage=passage)
        if door is None:
            # A route line's end already on a door's plane: its end section is the plane's.
            on = [(axis, plane) for axis, plane, inward, c0, c1, _f, fits in passage.doors
                  if fits and abs(end[axis] - plane) <= DOOR_TRIM_EPS
                  and c0 - DOOR_TRIM_EPS <= end[1 - axis] <= c1 + DOOR_TRIM_EPS
                  and inward * (nxt[axis] - plane) < -DOOR_TRIM_EPS]
            if on and on[0] in passage.mouths:
                planes_at[first] = on[0]
            continue
        axis, plane = door
        (l0, r0), (l1, r1) = corners[j], corners[j + 1]
        ts = []
        for a, b in ((l0, l1), (r0, r1)):
            t = (plane - a[axis]) / (b[axis] - a[axis]) if abs(b[axis] - a[axis]) > 1e-9 else -1.0
            ts.append(t)
        if not all(1e-6 < t < 1 - 1e-6 for t in ts):
            continue
        za, zb = run_z[j]
        tm = (ts[0] + ts[1]) / 2
        cut = ((l0[0] + (l1[0] - l0[0]) * ts[0], l0[1] + (l1[1] - l0[1]) * ts[0]),
               (r0[0] + (r1[0] - r0[0]) * ts[1], r0[1] + (r1[1] - r0[1]) * ts[1]),
               za + (zb - za) * tm)
        keep = [i for i in range(len(sections))
                if where[i][0] != j or (where[i][1] > max(ts) if first else where[i][1] < min(ts))
                or i == (0 if first else len(sections) - 1)]
        sections = [sections[i] for i in keep]
        where = [where[i] for i in keep]
        at = 1 if first else len(sections) - 1
        sections.insert(at, cut)
        where.insert(at, (j, tm))
        square.append(first)
        planes_at[first] = door
    if square and zs is None and not flat_ends:
        # The rise starts and ends at the planes (step 256), flat past them, spread by
        # length between; a piece left rising more than MAX_SEG_RISE is split evenly.
        cum = [0.0]
        for j in range(m):
            cum.append(cum[-1] + seg[j])
        arc = [cum[j] + t * seg[j] for j, t in where]
        sa = arc[1] if True in square else 0.0
        sb = arc[-2] if False in square else total
        sections = [(lft, rgt, fz + (tz - fz) * min(max((a - sa) / (sb - sa), 0.0), 1.0))
                    for (lft, rgt, _z), a in zip(sections, arc)]
        sections[-1] = (sections[-1][0], sections[-1][1], tz)
        finer = [sections[0]]
        for (la, ra, za), (lb, rb, zb) in zip(sections, sections[1:]):
            k = int(math.ceil(abs(zb - za) / MAX_SEG_RISE))
            for q in range(1, k):
                t = q / k
                finer.append(((la[0] + (lb[0] - la[0]) * t, la[1] + (lb[1] - la[1]) * t),
                              (ra[0] + (rb[0] - ra[0]) * t, ra[1] + (rb[1] - ra[1]) * t),
                              za + (zb - za) * t))
            finer.append((lb, rb, zb))
        sections = finer

    count = len(sections)
    rng = random.Random(f"wind:{pts[0][0]:.2f},{pts[0][1]:.2f},{pts[-1][0]:.2f},{pts[-1][1]:.2f}")
    s_left, s_right, fall = [0.0], [0.0], [0.0]
    for _ in range(count - 2):
        s_left.append(rng.uniform(0.0, rough * 2 * hw))
        s_right.append(rng.uniform(0.0, rough * 2 * hw))
        fall.append(rng.uniform(0.0, rough * height))
    s_left.append(0.0)
    s_right.append(0.0)
    fall.append(0.0)
    for i in ([1] if True in square else []) + ([count - 2] if False in square else []):
        s_left[i] = s_right[i] = fall[i] = 0.0
    # A mouth (S-392-Req-1): the square section on the wall plane splays out along it and
    # up, and a square section ``depth`` in brings the passage back to its width.
    for first in (True, False):
        mouth = passage.mouths.get(planes_at.get(first))
        if mouth is None:
            continue
        axis, plane = planes_at[first]
        lo, hi, depth, head = mouth[:4]
        i = (1 if first else len(sections) - 2) if first in square else (0 if first else len(sections) - 1)
        j = i + 1 if first else i - 1
        (lc, rc, zc), (ln, rn, zn) = sections[i], sections[j]
        runs = [abs(q[axis] - c[axis]) for c, q in ((lc, ln), (rc, rn))]
        if min(runs) < MOUTH_LEAST:
            continue
        k = 1 - axis
        out_l, out_r = (-lo, hi) if lc[k] < rc[k] else (hi, -lo)
        lw, rw = list(lc), list(rc)
        lw[k] += out_l
        rw[k] += out_r
        sections[i] = (tuple(lw), tuple(rw), zc)
        if min(runs) < depth + MOUTH_CLEAR:
            # Too short a run for its own section: the next one, square, ends the splay.
            s_left[j] = s_right[j] = fall[j] = 0.0
            cut = i
        else:
            tl, tr = depth / runs[0], depth / runs[1]
            deep = ((lc[0] + (ln[0] - lc[0]) * tl, lc[1] + (ln[1] - lc[1]) * tl),
                    (rc[0] + (rn[0] - rc[0]) * tr, rc[1] + (rn[1] - rc[1]) * tr),
                    zc + (zn - zc) * (tl + tr) / 2)
            at = i + 1 if first else i
            sections.insert(at, deep)
            for arr in (s_left, s_right, fall):
                arr.insert(at, 0.0)
            cut = i if first else i + 1
        fall[cut] = -head
        passage.mouths_done.add((axis, plane))
    count = len(sections)

    def inward(p, q, s):
        """``p`` moved ``s`` toward ``q`` (across the section)."""
        if s == 0.0:
            return p
        d = math.hypot(q[0] - p[0], q[1] - p[1])
        return (p[0] + (q[0] - p[0]) * s / d, p[1] + (q[1] - p[1]) * s / d)

    wall_scale = mb._uv_scale[wall_mat]

    def wall(p, q, z0, z1, h0, h1, along0, back=False):
        """One wall piece from p to q (plan), floor on its left going that way. ``along0``
        is the texture's run at p (at q, ``back``: a wall laid against the sections'
        order); returns it at the other end (``_add_rough_leg``'s ``wall``, step 435)."""
        dx, dy = q[0] - p[0], q[1] - p[1]
        length = math.hypot(dx, dy)
        if length < 1e-9:
            return along0
        if back:
            along0 -= length
        pts4 = [(p[0], p[1], z0), (p[0], p[1], h0), (q[0], q[1], h1), (q[0], q[1], z1)]
        uvs = [(-along0 * wall_scale, -z0 * wall_scale), (-along0 * wall_scale, -h0 * wall_scale),
               (-(along0 + length) * wall_scale, -h1 * wall_scale),
               (-(along0 + length) * wall_scale, -z1 * wall_scale)]
        mb._add_face(pts4, uvs, (-dy / length, dx / length, 0.0), wall_mat)
        return along0 if back else along0 + length

    # One floor on shared vertices, as the rough leg's: the walk gate sees it joined.
    floor_scale = mb._uv_scale[floor_mat]
    floor_at: Dict[Tuple[float, float, float], int] = {}

    def floor_vertex(x, y, z):
        k = floor_at.get((x, y, z))
        if k is None:
            k = floor_at[(x, y, z)] = len(mb.vertices)
            mb.vertices.append(Vertex(x=x, y=y, z=z, nx=0, ny=0, nz=1,
                                      u=x * floor_scale, v=-y * floor_scale))
        return k

    walls_l = [inward(l, r, s) for (l, r, _), s in zip(sections, s_left)]
    walls_r = [inward(r, l, s) for (l, r, _), s in zip(sections, s_right)]
    # Each wall's run starts world-aligned at the leg's start, as the rough leg's: the
    # right wall, laid with the sections, at its first point's distance along its first
    # piece; the left, laid against them, at its first point's distance the other way.
    along_r, along_l = _start_run(walls_r[0], walls_r[1]), -_start_run(walls_l[0], walls_l[1])
    for i in range(count - 1):
        (la, ra, za), (lb, rb, zb) = sections[i], sections[i + 1]
        ha, hb = za + height - fall[i], zb + height - fall[i + 1]
        # Floor, counter-clockwise from above: the right edge forward, then the left back.
        a_, b_, c_, d_ = (floor_vertex(*p) for p in ((ra[0], ra[1], za), (rb[0], rb[1], zb),
                                                     (lb[0], lb[1], zb), (la[0], la[1], za)))
        mb.polygons.append(Polygon(a_, b_, c_, floor_mat, 0))
        mb.polygons.append(Polygon(a_, c_, d_, floor_mat, 0))
        mb.add_quad((la[0], la[1], ha), (lb[0], lb[1], hb), (rb[0], rb[1], hb), (ra[0], ra[1], ha),
                    normal=(0, 0, -1), material=ceiling_mat)
        along_r = wall(walls_r[i], walls_r[i + 1], za, zb, ha, hb, along_r)
        along_l = wall(walls_l[i + 1], walls_l[i], zb, za, hb, ha, along_l, back=True)
    return True


def _add_corner_fill(mb, square, cz, height, floor_mat, ceiling_mat):
    """
    Fill the square where two perpendicular legs meet, so the floor and
    ceiling are continuous through the bend (no hole at the corner).
    `square` is the bend's (x0, y0, x1, y1) from `_bend_square`.
    """
    x0, y0, x1, y1 = square
    # Floor
    mb.add_quad((x0, y0, cz), (x1, y0, cz), (x1, y1, cz), (x0, y1, cz),
                normal=(0, 0, 1), material=floor_mat)
    # Ceiling
    zc = cz + height
    mb.add_quad((x0, y1, zc), (x1, y1, zc), (x1, y0, zc), (x0, y0, zc),
                normal=(0, 0, -1), material=ceiling_mat)


def _seg_quad(mb, along_x, pos0, pos1, c0, c1, z_lo0, z_lo1, zc0, zc1,
              floor_mat, wall_mat, ceiling_mat):
    """
    Build one segment of a corridor between pos0..pos1 (along the run axis),
    with floor heights z_lo0/z_lo1 and ceiling heights zc0/zc1 at each end.
    """
    if along_x:
        # Run axis = X, cross axis = Y
        # Floor (slopes from z_lo0 to z_lo1), normal roughly +Z
        mb.add_quad((pos0, c0, z_lo0), (pos1, c0, z_lo1),
                    (pos1, c1, z_lo1), (pos0, c1, z_lo0),
                    normal=(0, 0, 1), material=floor_mat)
        # Ceiling
        mb.add_quad((pos0, c1, zc0), (pos1, c1, zc1),
                    (pos1, c0, zc1), (pos0, c0, zc0),
                    normal=(0, 0, -1), material=ceiling_mat)
        # South wall (c0), normal +Y
        mb.add_quad((pos0, c0, z_lo0), (pos0, c0, zc0),
                    (pos1, c0, zc1), (pos1, c0, z_lo1),
                    normal=(0, 1, 0), material=wall_mat)
        # North wall (c1), normal -Y
        mb.add_quad((pos1, c1, z_lo1), (pos1, c1, zc1),
                    (pos0, c1, zc0), (pos0, c1, z_lo0),
                    normal=(0, -1, 0), material=wall_mat)
    else:
        # Run axis = Y, cross axis = X
        mb.add_quad((c0, pos0, z_lo0), (c1, pos0, z_lo0),
                    (c1, pos1, z_lo1), (c0, pos1, z_lo1),
                    normal=(0, 0, 1), material=floor_mat)
        mb.add_quad((c0, pos1, zc1), (c1, pos1, zc1),
                    (c1, pos0, zc0), (c0, pos0, zc0),
                    normal=(0, 0, -1), material=ceiling_mat)
        # West wall (c0), normal +X
        mb.add_quad((c0, pos1, z_lo1), (c0, pos1, zc1),
                    (c0, pos0, zc0), (c0, pos0, z_lo0),
                    normal=(1, 0, 0), material=wall_mat)
        # East wall (c1), normal -X
        mb.add_quad((c1, pos0, z_lo0), (c1, pos0, zc0),
                    (c1, pos1, zc1), (c1, pos1, z_lo1),
                    normal=(-1, 0, 0), material=wall_mat)


def _add_ramp_corridor(mb, a_pos, a_z, b_pos, b_z, c0, c1, height,
                       along_x, floor_mat, wall_mat, ceiling_mat):
    """
    Sloped floor from (a_pos, a_z) to (b_pos, b_z), subdivided along the run
    into segments that each rise at most MAX_SEG_RISE. The subdivision is
    what makes a ramp walkable to the per-triangle traversability agent: a
    single quad would present a dz/3 step between its two triangles, read as
    an unclimbable gap. Visually it is still a smooth ramp.
    """
    from ..geometry import MAX_SEG_RISE
    dz = abs(b_z - a_z)
    n = max(1, int(math.ceil(dz / MAX_SEG_RISE)))
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        p0 = a_pos + (b_pos - a_pos) * t0
        z0 = a_z + (b_z - a_z) * t0
        # The far end exactly, as ``_add_rough_leg``'s: the next piece starts there.
        p1, z1 = (b_pos, b_z) if i == n - 1 else (a_pos + (b_pos - a_pos) * t1, a_z + (b_z - a_z) * t1)
        mb._seg_quad(along_x, p0, p1, c0, c1,
                     z0, z1, z0 + height, z1 + height,
                     floor_mat, wall_mat, ceiling_mat)


def _add_stepped_corridor(mb, a_pos, a_z, b_pos, b_z, c0, c1, height,
                          steps, along_x, floor_mat, wall_mat, ceiling_mat):
    """
    Staircase from (a_pos, a_z) up/down to (b_pos, b_z): `steps` flat treads
    connected by vertical risers.

    The FIRST tread is flush with the lower floor and each riser stands at
    a tread's far end walking up, the last climbing to the upper floor (no
    gap at either landing). The ceiling follows the pitch line through
    each tread's start walking up, the corridor's ``height`` over a tread's
    upper end and a riser more over its lower end. A stair that descends
    along its axis (``b_z`` < ``a_z``) is the same stair walked up from its
    foot (step 137, as step 131's ``_stair_flight``): its first riser
    stands at ``a_pos``, its last tread flush with ``b_z``. Before step
    137 its first tread was flush with ``a_z`` under the same ceiling, a
    riser less headroom over each tread's far end (P-2-57). A riser faces
    the lower tread, so it is seen walking up.
    """
    total_run = b_pos - a_pos
    total_rise = b_z - a_z
    run_per_step = total_run / steps
    rise_per_step = total_rise / steps
    down = total_rise < 0
    # Walked up from the foot: a descending stair's tread i is a riser
    # lower, and its riser stands at the tread's near end.
    lead = 1 if down else 0

    for i in range(steps):
        p0 = a_pos + i * run_per_step
        p1 = a_pos + (i + 1) * run_per_step
        z_tread = a_z + (i + lead) * rise_per_step    # this tread's height
        # The pitch line: the corridor's height over each tread's upper end.
        zc0 = a_z + i * rise_per_step + height
        zc1 = a_z + (i + 1) * rise_per_step + height

        # Flat tread (floor + ceiling + side walls) at constant z_tread.
        mb._seg_quad(along_x, p0, p1, c0, c1,
                     z_tread, z_tread, zc0, zc1,
                     floor_mat, wall_mat, ceiling_mat)

        # The riser up to this tread's upper neighbour: at its far end
        # walking up (the last lands flush with b_z), at its near end on a
        # descending stair (the first climbs to a_z).
        if abs(rise_per_step) > 1e-6:
            p = p0 if down else p1
            lo, hi = z_tread, z_tread + abs(rise_per_step)
            if along_x:
                if down:   # plane x = p0, facing +X (the lower tread)
                    mb.add_quad((p, c1, lo), (p, c1, hi),
                                (p, c0, hi), (p, c0, lo),
                                normal=(1, 0, 0), material=wall_mat)
                else:      # plane x = p1, facing -X (the lower tread)
                    mb.add_quad((p, c0, lo), (p, c0, hi),
                                (p, c1, hi), (p, c1, lo),
                                normal=(-1, 0, 0), material=wall_mat)
            else:
                if down:   # plane y = p0, facing +Y
                    mb.add_quad((c1, p, lo), (c0, p, lo),
                                (c0, p, hi), (c1, p, hi),
                                normal=(0, 1, 0), material=wall_mat)
                else:      # plane y = p1, facing -Y
                    mb.add_quad((c0, p, lo), (c1, p, lo),
                                (c1, p, hi), (c0, p, hi),
                                normal=(0, -1, 0), material=wall_mat)
