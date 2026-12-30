"""The winding leg or route: a body, built in place of the straight leg.

Its functions: ``_add_winding_leg`` (task 9) and ``_cut_corners``, the outer corners of its
bends (S-488 task 4). ``_add_winding_leg`` gives False when the line would fold, and the
funnel builds the straight leg instead.

Each function takes the builder first, as ``mb``, and the corridor's ``passage`` where it reads
one. The module imports at load only the standard library, ``typing`` and ``..context``; it reads
``generators.geometry``'s names inside its bodies, when they run, so a test that patches one still
reaches it, and calls the builder's other methods through ``mb.``, so a patch on the class still
reaches them. ``MeshBuilder`` keeps each moved name as an alias of its function here.
"""

from __future__ import annotations

import math
import random
from typing import Dict, Tuple

from ..context import NO_PASSAGE


def _cut_corners(sections, corners, moves, least) -> None:
    """The outer wall of each bend cuts across its corner (S-488-Req-7). ``corners`` are the
    strip's (left, right) at the line's turns, and ``moves`` how far each section's walls stand
    in, (left, right), changed in place: at a turn the outer wall comes in two thirds of the
    way to the line between its points either side, so the three share the turn, and no stretch
    is left flat across two sections. It comes in less, or not at all, where ``least`` u would
    not stay clear to the inner wall, which keeps its place. The strip, so the floor and the
    ceiling, runs on behind."""
    turns = set(corners)

    def at(i, k, more=0.0):
        """Section ``i``'s wall on side ``k`` (0 left, 1 right), ``more`` further in."""
        (px, py), (ox, oy) = sections[i][k], sections[i][1 - k]
        t = (moves[k][i] + more) / math.hypot(ox - px, oy - py)
        return px + (ox - px) * t, py + (oy - py) * t

    def clear(p, a, b):
        """How far ``p`` stands from the wall piece a-b."""
        dx, dy = b[0] - a[0], b[1] - a[1]
        t = min(max(((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / ((dx * dx + dy * dy) or 1.0), 0.0), 1.0)
        return math.hypot(p[0] - a[0] - dx * t, p[1] - a[1] - dy * t)

    for i in range(1, len(sections) - 1):
        if sections[i][:2] not in turns:
            continue
        for k in (0, 1):
            a, p, b, (qx, qy) = at(i - 1, k), at(i, k), at(i + 1, k), at(i, k, 1.0)
            dx, dy = b[0] - a[0], b[1] - a[1]
            across = dx * (qy - p[1]) - dy * (qx - p[0])
            # How far in from the corner the line from a to b lies: behind it on the inner
            # side of the turn, where nothing is cut.
            deep = (dx * (a[1] - p[1]) - dy * (a[0] - p[0])) / across if abs(across) > 1e-9 else 0.0
            if deep <= 0.0:
                continue
            inner = [at(n, 1 - k) for n in range(max(i - 2, 0), min(i + 3, len(sections)))]
            for more in (deep * 2 / 3, deep / 3):
                q = at(i, k, more)
                if min([clear(q, *w) for w in zip(inner, inner[1:])]
                       + [clear(n, *w) for n in inner for w in ((a, q), (q, b))]) >= least:
                    moves[k][i] += more
                    break


def _up_to_the_crease(p, q, hp, hq, la, rb, ha, hb):
    """The heights of a wall's top from ``p`` to ``q`` (plan), at ``hp`` and ``hq``, under a
    roof creased along the diagonal from ``la`` (at ``ha``) to ``rb`` (at ``hb``). Where the
    wall crosses the diagonal and the roof is higher there, the end that stands off the
    diagonal's own end is raised until the top goes through that point."""
    wx, wy = q[0] - p[0], q[1] - p[1]
    dx, dy = rb[0] - la[0], rb[1] - la[1]
    turn = wx * dy - wy * dx
    if abs(turn) < 1e-9:
        return hp, hq
    along = ((la[0] - p[0]) * dy - (la[1] - p[1]) * dx) / turn      # of the wall, from p
    across = ((la[0] - p[0]) * wy - (la[1] - p[1]) * wx) / turn     # of the diagonal, from la
    if not (1e-6 < along < 1 - 1e-6 and -1e-6 <= across <= 1 + 1e-6):
        return hp, hq
    roof = ha + across * (hb - ha)
    if roof <= hp + along * (hq - hp) + 1e-6:
        return hp, hq
    if along < 0.5:
        return (roof - along * hq) / (1 - along), hq
    return hp, (roof - (1 - along) * hp) / along


def _keep_clear(sections, moves, along_x, line, middle, reach, wall_in, hw,
                fall=None, roof_in=None) -> None:
    """Hold each wall of the strip to ``wall_in`` in from its edge, and the roof to ``roof_in``
    down where ``fall`` is given, on the sections within ``reach`` of ``line``: a frame or
    breach across a passage along ``along_x`` whose middle is ``middle``. ``moves`` are how far
    the left and right walls come in at each section. A section near a turn is slanted, so each
    wall is asked on its own edge of the strip."""
    axis = 0 if along_x else 1
    for i in range(len(sections) - 1):
        pair = sections[i:i + 2]
        if min(abs((left[1 - axis] + right[1 - axis]) / 2 - middle) for left, right, _z in pair) > hw:
            continue
        for side, wall in enumerate(moves):
            low, high = sorted(section[side][axis] for section in pair)
            if low > line + reach or high < line - reach:
                continue
            for k in (i, i + 1):
                wall[k] = min(wall[k], wall_in)
                if fall is not None:
                    fall[k] = min(fall[k], roof_in)


def _add_winding_leg(mb, line, fz, tz, hw, height, rough, floor_mat, wall_mat, ceiling_mat,
                     flat_ends=False, zs=None, passage=None) -> bool:
    """A rough leg built along a winding centreline (``routing.winding_legs``), winding-tunnels
    task 3. The floor is a strip ``hw`` either side of ``line``, mitred at each turn, its
    height running from ``fz`` to ``tz`` along the path and level across it. Each run between
    turns is cut so no piece rises more than MAX_SEG_RISE (docs/LESSONS.md "A ramp must be
    SUBDIVIDED") or runs past ROUGH_SPACING (twice that where ``rough`` is 0). The walls
    stand on the strip's edges with the rough leg's wobble (in by up to ``rough`` × the width;
    at a turn the outer wall of a rough passage cuts across the corner, ``_cut_corners``), the
    ceiling follows the strip and falls by up to ``rough`` × the height. ``line`` starts and ends on axis-aligned runs, so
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
    from ...geometry import (DOOR_TRIM_EPS, MAX_SEG_RISE, MOUTH_CLEAR, MOUTH_LEAST, Polygon, ROUGH_SPACING,
                             Vertex, _start_run, path_zs, strip_corners)
    from ...routing import line_run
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
    # A smooth passage's walls don't bend between turns, so its sections run twice as long.
    spacing = ROUGH_SPACING if rough > 0 else 2 * ROUGH_SPACING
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
        n = max(int(math.ceil(abs(zb - za) / MAX_SEG_RISE)), int(math.ceil(seg[j] / spacing)), 1)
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
    if rough > 0:       # a built wall keeps its corner
        # 2 H of a 3 H passage stay clear, as the wobble's share leaves them.
        _cut_corners(sections, corners[1:-1], (s_left, s_right), 2 * hw * 2 / 3)
    # Beside a frame the walls and the roof keep clear of it, whatever a bend moved.
    for f in passage.frames:
        _keep_clear(sections, (s_left, s_right), f.along_x, f.line, f.middle, f.reach, f.wall_in, hw,
                    fall, f.roof_in)
    # Across a frame or breach the walls come in no further than its jambs, as a rough leg's do,
    # or the two narrow it past the width the jambs leave (cave graph 14, seed 17: 11.8 u for 12 u).
    if passage.opening is not None:
        along_x, at_line, middle, reach, jamb = passage.opening
        _keep_clear(sections, (s_left, s_right), along_x, at_line, middle, reach, jamb, hw)
    # A mouth (S-392-Req-1): the square section on the wall plane splays out along it and
    # up, and a square section ``depth`` in brings the passage back to its width.
    splayed = set()     # the sections that are a door's mouth, its head raised
    # A cave's mouth (S-505-Req-2): the strip stops behind the door and ``close_mouths`` lays
    # the rest. Where it is too short for that, the door keeps the mouth it had before.
    from .mouth import Entry, end_strip
    found = [(first, planes_at.get(first), passage.mouths.get(planes_at.get(first)))
             for first in (True, False)]
    both = all(isinstance(mouth, Entry) for _f, _p, mouth in found)
    stopped = set()
    for first, door, mouth in found:
        if isinstance(mouth, Entry) and end_strip(mouth.site, sections, (s_left, s_right, fall),
                                                  first, both):
            passage.mouths_done.add(door)
            stopped.add(first)
    for first in (True, False):
        mouth = passage.mouths.get(planes_at.get(first))
        if mouth is None or first in stopped or (isinstance(mouth, Entry) and mouth.site.today is None):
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
            # Too short a run for its own section: the next one, square, ends the splay, unless
            # it is the other door's mouth, which keeps its own head (S-489).
            if j not in splayed:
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
        splayed.add(cut)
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
        # A wobbled wall stands in from the strip's edges, and in a bend the roof is creased
        # there: the wobbled end of a wall's top goes up to meet the crease (S-489).
        crease = (la, rb, ha, hb)
        right_i, right_j = _up_to_the_crease(walls_r[i], walls_r[i + 1], ha, hb, *crease)
        left_i, left_j = _up_to_the_crease(walls_l[i], walls_l[i + 1], ha, hb, *crease)
        along_r = wall(walls_r[i], walls_r[i + 1], za, zb, right_i, right_j, along_r)
        along_l = wall(walls_l[i + 1], walls_l[i], zb, za, left_j, left_i, along_l, back=True)
    return True
