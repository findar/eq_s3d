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
from typing import TYPE_CHECKING, Dict, Tuple

from .context import NO_PASSAGE

if TYPE_CHECKING:
    from ..zone_spec import CorridorSpec, ZoneSpec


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
