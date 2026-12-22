"""Stairs and spirals: planned stairs, their flights, pieces, walls and risers, and
spiral stairs.

The functions of ``geometry.MeshBuilder``'s stairs and spirals family (re-architecture phase 5,
step 1), each taking the builder first as ``mb``; ``MeshBuilder`` keeps each name as an alias.
They read ``generators.geometry``'s names inside their bodies, when they run, so a test that
patches one still reaches them, and call the builder's other methods through ``mb``. The
planner (``stair_layout``, ``_layout_stair`` and the rest) stays in ``geometry``: layout, the
builder and the walk gate share it.
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING, Tuple

if TYPE_CHECKING:
    from ..geometry import StairLayout


def _run_u(p, q, n, run_p: float, run_q: float) -> Tuple[float, float]:
    """A curved wall's ``u`` (world units) at XY ``p`` and ``q`` from its run there
    (:func:`_run_sign`)."""
    from ..geometry import _run_sign
    sign = _run_sign(p, q, n, run_p, run_q)
    return sign * run_p, sign * run_q


def _stair_piece(mb, along_x, u0, u1, v0, v1, fz, cz, edges,
                 floor_mat, wall_mat, ceiling_mat):
    """One flat-floored piece over u0..u1 × v0..v1 at floor height ``fz``.
    ``cz(u, v)`` is the ceiling height (linear in u or v); ``edges`` the
    (u, v) edges ("u0", "u1", "v0", "v1") to wall."""
    from ..geometry import _uv_rect
    ua, ub = min(u0, u1), max(u0, u1)
    va, vb = min(v0, v1), max(v0, v1)
    if ub - ua < 1e-6 or vb - va < 1e-6:
        return
    x0, y0, x1, y1 = _uv_rect(along_x, ua, ub, va, vb)
    rec = getattr(mb, "_well_rec", None)
    if rec is not None:             # a railed or open well's pieces (step 178)
        rec.append((ua, ub, va, vb, fz, cz))

    def ceil_at(x, y):
        return cz(x, y) if along_x else cz(y, x)

    mb.add_quad((x0, y0, fz), (x1, y0, fz), (x1, y1, fz), (x0, y1, fz),
                normal=(0, 0, 1), material=floor_mat)
    mb.add_quad((x0, y1, ceil_at(x0, y1)), (x1, y1, ceil_at(x1, y1)),
                (x1, y0, ceil_at(x1, y0)), (x0, y0, ceil_at(x0, y0)),
                normal=(0, 0, -1), material=ceiling_mat)
    sides = mb._EDGE_SIDE[along_x]
    for edge in edges:
        side = sides[edge]
        if side in "SN":
            y = y0 if side == "S" else y1
            mb._stair_wall(side, y, x0, x1, fz,
                           ceil_at(x0, y), ceil_at(x1, y), wall_mat)
        else:
            x = x0 if side == "W" else x1
            mb._stair_wall(side, x, y0, y1, fz,
                           ceil_at(x, y0), ceil_at(x, y1), wall_mat)


def _stair_wall(mb, side, plane, a, b, lo, hi_a, hi_b, wall_mat):
    """A wall on side ``side`` of a piece (facing into it), a..b along the
    side, from ``lo`` up to ``hi_a`` at a and ``hi_b`` at b. Corner order
    as ``_add_bend_wall``."""
    if side == "S":
        mb.add_quad((a, plane, lo), (a, plane, hi_a), (b, plane, hi_b),
                    (b, plane, lo), normal=(0, 1, 0), material=wall_mat)
    elif side == "N":
        mb.add_quad((b, plane, lo), (b, plane, hi_b), (a, plane, hi_a),
                    (a, plane, lo), normal=(0, -1, 0), material=wall_mat)
    elif side == "W":
        mb.add_quad((plane, b, lo), (plane, b, hi_b), (plane, a, hi_a),
                    (plane, a, lo), normal=(1, 0, 0), material=wall_mat)
    else:
        mb.add_quad((plane, a, lo), (plane, a, hi_a), (plane, b, hi_b),
                    (plane, b, lo), normal=(-1, 0, 0), material=wall_mat)


def _stair_riser(mb, along_x, axis, p, a, b, lo, hi, lower_below,
                 wall_mat):
    """A riser on the plane ``axis`` = p ("u" or "v"), a..b along the other
    axis, lo..hi in Z, facing the lower tread: on the low-coordinate side
    when ``lower_below``."""
    edge = axis + ("1" if lower_below else "0")
    side = mb._EDGE_SIDE[along_x][edge]
    mb._add_bend_wall(side, p, min(a, b), max(a, b), lo, hi, wall_mat)


def _stair_flight(mb, along_x, axis, s0, d, z0, n, r, height, l0, l1,
                  floor_mat, wall_mat, ceiling_mat, walls=None):
    """A flight of ``n`` treads of TREAD_DEPTH and ``n`` risers of ``r``
    (signed), starting at position ``s0`` on ``axis`` ("u" runs the flight
    along the leg, "v" across it) and walking in direction ``d`` (+1/-1).
    It leaves the floor at ``z0`` and reaches z0 + n·r at s0 +
    d·n·TREAD_DEPTH. Walked up, the first tread is at ``z0`` and each
    riser stands at a tread's far end. The other axis spans l0..l1, walled
    both sides.

    The ceiling slopes with the stair, ``height`` over the upper floor at
    every riser (step 126, S-126-Req-2): the pitch line through each
    tread's start, z0 + height at s0 to z0 + n·r + height at the flight's
    end, so each tread has ``height`` clear at its upper end and a riser
    more at its lower end. ``walls`` (default both) names the side edges
    walled ("v0"/"v1" along u, "u0"/"u1" across): a railed or open well's
    lane leaves its well edge open (step 178). A flight walked down (``r`` < 0) is the same
    stair as the flight walked up from its foot (step 131, S-131-Req-2):
    a riser at each tread's start, the last tread flush with the floor
    below, so its lid meets both floors' ceilings with no step and every
    tread, its edges too, has ``height`` clear. Step 126 kept the first
    tread flush with the floor above instead, and a lintel at the foot
    closed the lid down to the floor below's ceiling right over the last
    riser: a riser less headroom at the last tread's edge (P-2-53)."""
    from ..geometry import TREAD_DEPTH
    if r < 0:
        mb._stair_flight(along_x, axis, s0 + d * n * TREAD_DEPTH, -d,
                         z0 + n * r, n, -r, height, l0, l1, floor_mat,
                         wall_mat, ceiling_mat, walls)
        return
    T = TREAD_DEPTH

    def cz(u, v):
        s = d * ((u if axis == "u" else v) - s0)
        return z0 + height + r * min(float(n), max(0.0, s / T))

    lower_below = d > 0
    for j in range(n):
        a, b = s0 + d * j * T, s0 + d * (j + 1) * T
        if axis == "u":
            mb._stair_piece(along_x, a, b, l0, l1, z0 + j * r, cz,
                            walls or ("v0", "v1"), floor_mat, wall_mat,
                            ceiling_mat)
        else:
            mb._stair_piece(along_x, l0, l1, a, b, z0 + j * r, cz,
                            walls or ("u0", "u1"), floor_mat, wall_mat,
                            ceiling_mat)
        mb._stair_riser(along_x, axis, b, l0, l1, z0 + j * r,
                        z0 + (j + 1) * r, lower_below, wall_mat)


def _add_planned_stair(mb, lay: StairLayout, hw, height, floor_mat,
                       wall_mat, ceiling_mat, shaft=None, passage=None):
    """Build a planned stair (``stair_layout``) on its carry leg. ``shaft``
    (``(water material or None,)``) builds it as a water column instead
    (``generators.shafts``, step 38 task 5), where its layout can hold one."""
    from ..geometry import RAIL_H, corridor_body_h, flight_levels, lane_edges
    from .. import shafts
    if shaft is not None and len(shaft) > 1 and shafts.shaft_fits(lay):
        from ..ladders import build_well           # a ladder's dry shaft (step 308)
        build_well(mb, lay, hw, height, floor_mat, wall_mat, ceiling_mat, shaft[1],
                   shaft[2])
        return
    if shaft is not None and shafts.shaft_fits(lay):
        shafts.build_shaft(mb, lay, hw, height, floor_mat, wall_mat,
                           ceiling_mat, shaft[0])
        return
    plan = lay.plan
    along_x = lay.along_x
    (sx, sy), (ex, ey) = lay.start, lay.end
    us, ue = (sx, ex) if along_x else (sy, ey)
    c = sy if along_x else sx
    z0, z1 = lay.from_z, lay.to_z
    mats = (floor_mat, wall_mat, ceiling_mat)
    length = abs(ue - us)
    d = 1.0 if ue > us else -1.0

    if lay.dug_ramp:
        # Step 304: a dug straight ramp, flat to each door's wall plane and
        # subdivided (``_add_straight_leg``'s ramp).
        mb._add_straight_leg(sx, sy, z0, ex, ey, z1, along_x, hw, height, 0, *mats,
                             passage=passage)
        return
    if lay.cramped:
        # No room for two lanes: the hand-count stair stretched over the
        # leg (its treads come out short; the gate names it).
        mb._add_straight_leg(sx, sy, z0, ex, ey, z1, along_x, hw,
                             height, plan.risers, *mats, passage=passage)
        return

    def level(z):
        return lambda u, v: z + height

    r = (z1 - z0) / plan.risers
    zk = flight_levels(plan, z0, z1)
    counts, T = plan.flight_counts, plan.tread
    if not plan.switchback:
        # The flights in a line centred on the leg, a landing between
        # each, level approaches either side.
        k = plan.flights
        gap = plan.landing if k > 1 else 0.0
        total = plan.risers * T + (k - 1) * gap
        fa = us + d * (length - total) / 2
        fb = fa + d * total
        mb._stair_piece(along_x, us, fa, c - hw, c + hw, z0, level(z0),
                        ("v0", "v1"), *mats)
        s = fa
        for i, n in enumerate(counts):
            mb._stair_flight(along_x, "u", s, d, zk[i], n, r, height,
                             c - hw, c + hw, *mats)
            s += d * n * T
            if i < k - 1:
                mb._stair_piece(along_x, s, s + d * gap, c - hw, c + hw,
                                zk[i + 1], level(zk[i + 1]),
                                ("v0", "v1"), *mats)
                s += d * gap
        mb._stair_piece(along_x, fb, ue, c - hw, c + hw, z1, level(z1),
                        ("v0", "v1"), *mats)
        return

    if lay.pit:
        mb._add_pit_ramp(lay, hw, height, *mats)
        return
    if lay.spiral:
        mb._add_spiral_stair(lay, hw, height, *mats)
        return

    # Switchback: lanes 1 and 2 side by side along the leg, flights out
    # across it into the stairwell and back, a landing at the far end;
    # with more than two, a tower turning at every landing, or each lane
    # holding its flights in a line, a landing between each.
    f = plan.flights
    side = lay.side
    # Lane 1 over a1..a2, the dividing wall over a2..b2 (step 140: as
    # thick as stock's, ``DIVIDER_H``), lane 2 over b2..a3.
    a1, a2, b2, a3 = lane_edges(lay)
    ve = c + side * hw                  # the leg's edge on the stairwell side
    vfar = c - side * hw                # its other edge

    # Lane 1's dividing-wall edge: its high-u edge when lane 1 is the
    # low-u lane (the walk runs toward +u).
    mid_u = "u1" if d > 0 else "u0"
    far_v = "v0" if vfar < ve else "v1"
    far_end = "v1" if side > 0 else "v0"
    near_end = "v0" if side > 0 else "v1"

    # The leg: a level approach, the two lane squares, a level approach.
    if lay.placement == "end":
        mb._stair_piece(along_x, us, a1, c - hw, c + hw, z0, level(z0),
                        ("v0", "v1"), *mats)
    mb._stair_piece(along_x, a1, a2, c - hw, c + hw, z0, level(z0),
                    (far_v, mid_u), *mats)
    mb._stair_piece(along_x, b2, a3, c - hw, c + hw, z1, level(z1),
                    (far_v, "u0" if mid_u == "u1" else "u1"), *mats)
    if lay.placement == "start":
        mb._stair_piece(along_x, a3, ue, c - hw, c + hw, z1, level(z1),
                        ("v0", "v1"), *mats)

    def v_at(t):                        # depth t into the stairwell
        return ve + side * t

    def cap(t, edge, z):
        """The dividing wall's end, at depth ``t``, facing the landing
        across both lanes whose ``edge`` it stands on (floor ``z``)."""
        if lay.divider <= 1e-9:
            return
        ua, ub = min(a2, b2), max(a2, b2)
        wside = mb._EDGE_SIDE[along_x][edge]
        mb._stair_wall(wside, v_at(t), ua, ub, z, z + height, z + height,
                       wall_mat)

    # Step 178: a railed or open well (``StairLayout.well``) leaves each
    # lane's well edge unwalled; its pieces are recorded, and the plane
    # between the lanes is closed after (``_well_walls``) wherever the two
    # lanes' spaces don't meet, a rail high over the higher floor where railed.
    bare = lay.well != "walled" and lay.divider <= 1e-9
    lane_out = {1: mid_u, 2: "u0" if mid_u == "u1" else "u1"}

    def walls(ln, extra=()):
        """Lane ``ln``'s walled edges: both sides, but a bare well's."""
        keep = tuple(e for e in ("u0", "u1")
                     if not (bare and ln in lane_out and e == lane_out[ln]))
        return keep + tuple(extra)

    if bare:
        mb._well_rec = []
    try:
        if lay.tower:
            mb._tower_lanes(lay, a1, a2, b2, a3, v_at, r, height, level,
                            walls, cap, far_end, near_end, mats)
        else:
            mb._switchback_lanes(lay, a1, a2, b2, a3, v_at, r, height,
                                 level, walls, cap, far_end, near_end,
                                 mats)
    finally:
        rec, mb._well_rec = getattr(mb, "_well_rec", None), None
    if bare:
        mb._well_last = (rec, a2)     # what ``well_drop`` reads (step 193)
        if getattr(mb, "_well_measure", False):
            return
        rail = RAIL_H * corridor_body_h(height)
        # Railed: every floor pair; open: those past ``rail_over`` (step 225).
        over = -math.inf if lay.well == "railed" else lay.rail_over
        mb._well_walls(rec, a2, along_x, rail, wall_mat, over)


def _tower_lanes(mb, lay, a1, a2, b2, a3, v_at, r, height, level, walls,
                 cap, far_end, near_end, mats):
    """A tower's lanes (``_add_planned_stair``)."""
    from ..geometry import tower_pieces
    along_x = lay.along_x
    side = lay.side
    # Every floor of ``tower_pieces``: each a corridor height tall,
    # walled on its lanes' outer edges (and the dividing wall where it
    # holds one lane), on the stairwell's near or far wall at a
    # turning landing. Two flights in a row clear each other
    # (``tower_clears``), so each storey's lid is under the next. A
    # turning landing across both lanes meets the dividing wall's end.
    lanes = {1: (a1, a2), 2: (b2, a3), 3: (a1, a3)}
    for piece in tower_pieces(lay):
        if piece[0] == "flight":
            _, ln, t, way, z, n = piece
            u0, u1 = lanes[ln]
            mb._stair_flight(along_x, "v", v_at(t), side * way, z, n,
                             r, height, u0, u1, *mats, walls=walls(ln))
            continue
        _, ln, t0, t1, z, end = piece
        u0, u1 = lanes[ln]
        edges = walls(ln, (far_end,) if end == "far" else
                      (near_end,) if end == "near" else ())
        mb._stair_piece(along_x, u0, u1, v_at(t0), v_at(t1), z,
                        level(z), edges, *mats)
        if end == "far":
            cap(t0, near_end, z)
        elif end == "near":
            cap(t1, far_end, z)


def _switchback_lanes(mb, lay, a1, a2, b2, a3, v_at, r, height, level,
                      walls, cap, far_end, near_end, mats):
    """A Switchback's (not a tower's) lanes (``_add_planned_stair``)."""
    from ..geometry import _lane_runs, flight_levels
    along_x, side, plan = lay.along_x, lay.side, lay.plan
    f, counts, T = plan.flights, plan.flight_counts, plan.tread
    zk = flight_levels(plan, lay.from_z, lay.to_z)
    # Lane 1: flights out across the leg, a landing between each (a
    # shorter lane runs on level to the far landing); the far landing
    # across both lanes; lane 2: (a level start when it is shorter)
    # flights back, a landing between each, the last riser at the leg's
    # edge onto lane 2's square.
    out = lay.out
    gap = plan.landing if f > 2 else 0.0
    run1, run2 = _lane_runs(plan, out)
    depth = max(run1, run2)
    t = 0.0
    for i in range(out):
        mb._stair_flight(along_x, "v", v_at(t), side, zk[i], counts[i],
                         r, height, a1, a2, *mats, walls=walls(1))
        t += counts[i] * T
        if i < out - 1:
            mb._stair_piece(along_x, a1, a2, v_at(t), v_at(t + gap),
                            zk[i + 1], level(zk[i + 1]), walls(1),
                            *mats)
            t += gap
    if depth - run1 > 1e-9:
        mb._stair_piece(along_x, a1, a2, v_at(run1), v_at(depth),
                        zk[out], level(zk[out]), walls(1), *mats)
    mb._stair_piece(along_x, a1, a3, v_at(depth), v_at(depth + lay.far),
                    zk[out], level(zk[out]), ("u0", "u1", far_end), *mats)
    cap(depth, near_end, zk[out])
    if depth - run2 > 1e-9:
        mb._stair_piece(along_x, b2, a3, v_at(depth), v_at(run2),
                        zk[out], level(zk[out]), walls(2), *mats)
    t = run2
    for i in range(out, f):
        mb._stair_flight(along_x, "v", v_at(t), -side, zk[i], counts[i],
                         r, height, b2, a3, *mats, walls=walls(2))
        t -= counts[i] * T
        if i < f - 1:
            mb._stair_piece(along_x, b2, a3, v_at(t), v_at(t - gap),
                            zk[i + 1], level(zk[i + 1]), walls(2),
                            *mats)
            t -= gap


def _vwall(mb, p, q, lo, hi, n, wall_mat):
    """A vertical wall from XY ``p`` to ``q``, ``lo`` to ``hi`` in Z,
    facing the horizontal direction ``n``."""
    if hi - lo < 1e-9:
        return
    if (q[0] - p[0]) * n[1] - (q[1] - p[1]) * n[0] < 0:
        p, q = q, p
    mb.add_quad((p[0], p[1], lo), (p[0], p[1], hi), (q[0], q[1], hi),
                (q[0], q[1], lo), normal=(n[0], n[1], 0.0),
                material=wall_mat)


def _vwall_sloped(mb, p, q, lo, hi_p, hi_q, n, wall_mat, run=None):
    """A vertical wall from XY ``p`` to ``q``, ``lo`` up to ``hi_p`` at p and
    ``hi_q`` at q, facing the horizontal direction ``n``. ``run`` (the distance along a
    curved wall at p and at q) gives its texture's ``u`` from that, so the facets of a
    curve read on as one wall (step 435), not each projected its own way."""
    from ..geometry import DEFAULT_UV_SCALE
    if max(hi_p, hi_q) - lo < 1e-9:
        return
    if (q[0] - p[0]) * n[1] - (q[1] - p[1]) * n[0] < 0:
        p, q, hi_p, hi_q = q, p, hi_q, hi_p
        run = run and (run[1], run[0])
    corners = [(p[0], p[1], lo), (p[0], p[1], hi_p), (q[0], q[1], hi_q), (q[0], q[1], lo)]
    if run is None:
        mb.add_quad(*corners, normal=(n[0], n[1], 0.0), material=wall_mat)
        return
    scale = mb._uv_scale.get(wall_mat, DEFAULT_UV_SCALE)
    u_p, u_q = _run_u(p, q, n, *run)
    mb._add_face(corners, [(u_p * scale, -lo * scale), (u_p * scale, -hi_p * scale),
                           (u_q * scale, -hi_q * scale), (u_q * scale, -lo * scale)],
                 (n[0], n[1], 0.0), wall_mat)


def _add_spiral_stair(mb, lay: StairLayout, hw, height, floor_mat,
                      wall_mat, ceiling_mat):
    """Build a spiral (``_layout_spiral``): the leg's two squares (a
    level approach either side, where the leg is longer), then each of ``spiral_steps``' wedges
    from the newel to the stairwell's square, its ceiling a corridor
    height over it, walled at the square (but where the entry and exit
    wedges open onto the leg) and at the newel; a riser and a ceiling
    step between wedges at two heights, and the dividing wall."""
    from ..geometry import (_spiral_axis, _spiral_opening, _uv_to_xy, spiral_lid, spiral_outer,
                            spiral_point, spiral_steps)
    along_x = lay.along_x
    (sx, sy), (ex, ey) = lay.start, lay.end
    us, ue = (sx, ex) if along_x else (sy, ey)
    c = sy if along_x else sx
    z0, z1 = lay.from_z, lay.to_z
    mats = (floor_mat, wall_mat, ceiling_mat)
    d = 1.0 if ue > us else -1.0
    side, lane = lay.side, lay.lane
    a2 = _spiral_axis(us, ue, lane, lay.half, lay.placement)
    a1, a3 = a2 - d * lane, a2 + d * lane
    ve, vfar = c + side * hw, c - side * hw
    mid_u = "u1" if d > 0 else "u0"
    far_v = "v0" if vfar < ve else "v1"

    def level(z):
        return lambda u, v: z + height

    # The leg: a level approach, the two squares, a level approach.
    mb._stair_piece(along_x, us, a1, c - hw, c + hw, z0, level(z0),
                    ("v0", "v1"), *mats)
    mb._stair_piece(along_x, a1, a2, c - hw, c + hw, z0, level(z0),
                    (far_v, mid_u), *mats)
    mb._stair_piece(along_x, a2, a3, c - hw, c + hw, z1, level(z1),
                    (far_v, "u0" if mid_u == "u1" else "u1"), *mats)
    mb._stair_piece(along_x, a3, ue, c - hw, c + hw, z1, level(z1),
                    ("v0", "v1"), *mats)

    centre = spiral_point(lay, 0.0, 0.0)

    def tangent(phi):           # +phi's horizontal direction, world XY
        return _uv_to_xy(along_x, -d * math.cos(phi), side * math.sin(phi))

    def facing(p, q, toward):   # the normal of p-q pointing at ``toward``
        nx, ny = q[1] - p[1], p[0] - q[0]
        k = math.hypot(nx, ny)
        nx, ny = nx / k, ny / k
        mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
        if (toward[0] - mx) * nx + (toward[1] - my) * ny < 0:
            nx, ny = -nx, -ny
        return nx, ny

    wedges, _ = spiral_steps(lay)
    first = _spiral_opening(lane, lay.half)
    end = 2 * math.pi * lay.turns - first
    lid = spiral_lid(lay, height)
    # The distance round the newel and round the well at each wedge's start (step 435):
    # each wall's texture runs on from wedge to wedge.
    n_run, o_run = [0.0], [0.0]
    for a, b, _z in wedges:
        n_run.append(n_run[-1] + math.dist(spiral_point(lay, a, lay.newel),
                                           spiral_point(lay, b, lay.newel)))
        o_run.append(o_run[-1] + math.dist(spiral_outer(lay, a), spiral_outer(lay, b)))
    for k, (a, b, z) in enumerate(wedges):
        na, nb = spiral_point(lay, a, lay.newel), spiral_point(lay, b, lay.newel)
        oa, ob = spiral_outer(lay, a), spiral_outer(lay, b)
        ring = [(na, a), (oa, a), (ob, b), (nb, b)]
        area = sum(p[0][0] * q[0][1] - q[0][0] * p[0][1]
                   for p, q in zip(ring, ring[1:] + ring[:1]))
        if area < 0:
            ring.reverse()
        stair = first - 1e-9 <= a and b <= end + 1e-9
        ca, cb = (lid(a), lid(b)) if stair else (lid(a, exit_=True), lid(b, exit_=True))
        ceil = {a: ca, b: cb}
        mb.add_quad(*[(x, y, z) for (x, y), _ in ring], normal=(0, 0, 1),
                    material=floor_mat)
        mb.add_quad(*[(x, y, ceil[p]) for (x, y), p in reversed(ring)],
                    normal=(0, 0, -1), material=ceiling_mat)
        if stair:
            mb._vwall_sloped(oa, ob, z, ca, cb, facing(oa, ob, centre), wall_mat,
                             run=(o_run[k], o_run[k + 1]))
        mid = spiral_point(lay, (a + b) / 2, lay.half)
        mb._vwall_sloped(na, nb, z, ca, cb, facing(na, nb, mid), wall_mat,
                         run=(n_run[k], n_run[k + 1]))
        if k + 1 < len(wedges):
            zn = wedges[k + 1][2]
            t = tangent(b)
            p, q = spiral_point(lay, b, lay.newel), spiral_outer(lay, b)
            if abs(zn - z) > 1e-9:          # a riser, facing the lower tread
                lo, hi = min(z, zn), max(z, zn)
                down = t if zn < z else (-t[0], -t[1])
                mb._vwall(p, q, lo, hi, down, wall_mat)
            # The lid is smooth (``spiral_lid``) but where it meets a level
            # doorway: a lintel down to the doorway's ceiling.
            nxt = wedges[k + 1]
            n_stair = first - 1e-9 <= nxt[0] and nxt[1] <= end + 1e-9
            cn = lid(b) if n_stair else lid(b, exit_=True)
            if abs(cn - cb) > 1e-9:
                lo, hi = min(cb, cn), max(cb, cn)
                away = t if cn > cb else (-t[0], -t[1])   # toward the lower lid
                mb._vwall(p, q, lo, hi, away, wall_mat)
    # The dividing wall, newel to leg: the entry's face and the exit's.
    p, q = spiral_point(lay, 0.0, lay.newel), spiral_outer(lay, 0.0)
    t = tangent(0.0)
    mb._vwall(p, q, z0, z0 + height, t, wall_mat)
    mb._vwall(p, q, z1, z1 + height, (-t[0], -t[1]), wall_mat)
