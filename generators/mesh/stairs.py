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
from typing import TYPE_CHECKING, List, Optional, Tuple

import numpy as np

if TYPE_CHECKING:
    from ..geometry import StairLayout

#: The way a wall on each side of a piece faces, into the piece.
_INTO = {"S": (0.0, 1.0), "N": (0.0, -1.0), "W": (1.0, 0.0), "E": (-1.0, 0.0)}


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
    rec = mb.ctx.well_rec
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


def step_front(spec, floor: str, wall: str, frame: str, race: str):
    """What the fronts of steps on ``floor`` between walls of ``wall`` wear (step 497):
    whole cut stones on a laid floor, the ground itself on natural ground (:func:`_bare_ground`),
    so a flight is told from the wall behind it. None, the wall's picture, where the zone names
    no material for it."""
    from ..semantics import texture_scale
    from ..shapes.courses import StepFront
    from ..stonework import dressed_of, stone_size
    from ..textures.sheet import load_sheet
    name = dressed_of(floor, wall, frame)
    if not name:
        ground = _bare_ground(floor)
        return StepFront(spec.materials[ground]) if ground in spec.materials else None
    if name not in spec.materials:
        return None
    long_stone = load_sheet()["blocks"]["edge_stone"] * texture_scale(race)
    return StepFront(spec.materials[name], *stone_size(name), long_stone)


def _bare_ground(floor: str) -> str:
    """The material that shows ``floor``'s natural ground with nothing lying on it, which is what
    an upright face over it wears: ``floor`` itself, or its set's roof where the floor's picture
    shows things (``lying`` in the texture sheet: a warren's straw)."""
    from packs.sheets import VARIANTS
    from ..textures.sheet import load_sheet
    plain = "_".join(word for word in floor.split("_") if word not in VARIANTS)
    if any(plain == named or plain.endswith("_" + named) for named in load_sheet()["lying"]["floors"]):
        return floor.removesuffix("floor") + "ceiling"
    return floor


def passage_front(passage):
    """``step_front`` for the stairs of ``passage``'s corridor; None with no corridor, as the
    planner measures a stair."""
    from ..semantics import corridor_race
    if passage is None or passage.steps_of is None:
        return None
    cor, spec = passage.steps_of
    return step_front(spec, cor.floor_material, cor.wall_material, "", corridor_race(spec, cor))


def lay_step_front(mb, front, p, q, lo, hi, normal, step: Optional[int] = None) -> None:
    """The front of one step, from XY ``p`` to ``q`` and ``lo`` to ``hi`` in Z, facing the
    horizontal direction ``normal``, wearing ``front`` (``shapes.courses.StepFront``): one quad.
    ``step`` is its place in its flight, read from its height where not given, and sets the stone
    it begins with. Every flight's fronts are laid here."""
    if (q[0] - p[0]) * normal[1] - (q[1] - p[1]) * normal[0] < 0:
        p, q = q, p                                     # ``p`` stands at a viewer's right
    material = mb.material_id(front.material)
    wide = math.dist(p, q)
    left = (q[0] * (p[0] - q[0]) + q[1] * (p[1] - q[1])) / wide
    mb._add_face([(p[0], p[1], lo), (p[0], p[1], hi), (q[0], q[1], hi), (q[0], q[1], lo)],
                 front.places(wide, lo, hi, left, mb._uv_scale[material],
                              front.place_by_height(lo, hi) if step is None else step),
                 (normal[0], normal[1], 0.0), material)


def _stair_riser(mb, along_x, axis, p, a, b, lo, hi, lower_below,
                 wall_mat, front=None):
    """A riser on the plane ``axis`` = p ("u" or "v"), a..b along the other
    axis, lo..hi in Z, facing the lower tread: on the low-coordinate side
    when ``lower_below``. It wears ``front``, or with none the wall's picture."""
    edge = axis + ("1" if lower_below else "0")
    side = mb._EDGE_SIDE[along_x][edge]
    low, high = min(a, b), max(a, b)
    if front is None:
        mb._add_bend_wall(side, p, low, high, lo, hi, wall_mat)
        return
    ends = [(t, p) if side in "SN" else (p, t) for t in (low, high)]
    lay_step_front(mb, front, *ends, lo, hi, _INTO[side])


def _stair_flight(mb, along_x, axis, s0, d, z0, n, r, height, l0, l1,
                  floor_mat, wall_mat, ceiling_mat, walls=None, front=None):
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
                         wall_mat, ceiling_mat, walls, front)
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
                        z0 + (j + 1) * r, lower_below, wall_mat, front)


def _tower_lanes(mb, lay, a1, a2, b2, a3, v_at, r, height, level, walls,
                 cap, far_end, near_end, mats, front=None):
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
                             r, height, u0, u1, *mats, walls=walls(ln), front=front)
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
                      walls, cap, far_end, near_end, mats, front=None):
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
                         r, height, a1, a2, *mats, walls=walls(1), front=front)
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
                         r, height, b2, a3, *mats, walls=walls(2), front=front)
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


#: The most a spiral's underside may lean more at one band's inner edge than at its outer
#: (radians): a screw is steeper the nearer its middle, and one face from the newel to the
#: stairwell's square shows that as two faces leaning by turns (S-493-Req-8).
SOFFIT_BAND_TURN = math.radians(21.0)
#: The angle round the newel over which a spiral's underside eases from one lean into the
#: next: its planned lid turns sharply at each end of a flight. Bounded on both sides by
#: the underside's picture, which may be drawn out by a fifth at most
#: (``test_the_underside_of_a_spiral_is_the_walls_stone_and_unbroken``): at 56 degrees the
#: lean still changes fast enough to draw one face of the descending spiral out 1.26 times,
#: and at 70 the longer average needs more lift over the lid, which draws one face of each
#: spiral out past 1.2 (1.24, 1.21). 63 gives 1.20. Run that test before moving it.
SOFFIT_EASE = math.radians(63.0)
#: The least lintel (u) between a spiral's underside, which leans, and the level ceiling of
#: its doorway, so that the two never meet on an edge.
SOFFIT_LINTEL = 0.5
#: The least height (u) the eased underside is held below a tread of the turn above, where
#: the planned lid leaves that much: its flat triangles stand a little off its arc.
SOFFIT_UNDER_FLOOR = 0.6


def _spiral_soffit(lid, wedges, first: float, end: float, up: float):
    """The underside of a spiral over its stair: ``(under, steepest)``, its height at an
    angle and the most it falls or climbs a radian. It is ``spiral_lid`` averaged over
    ``SOFFIT_EASE``, so its lean changes a little from wedge to wedge and not all at once
    where a flight meets a landing, then raised to stand nowhere lower than the lid, and at
    each doorway at least ``SOFFIT_LINTEL`` over the level ceiling. It is held under the
    treads of the turn above (``up``, a turn the way the stair climbs), never below the lid."""
    angles = sorted({phi for a, b, _z in wedges if first - 1e-9 <= a and b <= end + 1e-9
                     for phi in (a, b)})
    planned = [lid(phi) for phi in angles]
    # Past each end the lid is carried straight on (turned about its end point), so the
    # average does not sag or swell there.
    at_angle, height = np.array(angles), np.array(planned)
    spread = np.concatenate([2 * at_angle[0] - at_angle[:0:-1], at_angle,
                             2 * at_angle[-1] - at_angle[-2::-1]])
    carried = np.concatenate([2 * height[0] - height[:0:-1], height,
                              2 * height[-1] - height[-2::-1]])
    around = np.linspace(-SOFFIT_EASE / 2, SOFFIT_EASE / 2, 65)
    eased = [float(np.interp(phi + around, spread, carried).mean()) for phi in angles]
    lift = max([p - e for p, e in zip(planned, eased)]
               + [planned[k] + SOFFIT_LINTEL - eased[k] for k in (0, -1)])
    at = {}
    for k, (phi, e, p) in enumerate(zip(angles, eased, planned)):
        near = angles[max(k - 1, 0)] + up, angles[min(k + 1, len(angles) - 1)] + up
        treads = [z for a, b, z in wedges if a < near[1] - 1e-9 and b > near[0] + 1e-9]
        cap = min(treads, default=math.inf) - SOFFIT_UNDER_FLOOR
        at[phi] = max(p, min(e + lift, cap))
    steepest = max(abs(at[b] - at[a]) / (b - a) for a, b in zip(angles, angles[1:]))
    return at.__getitem__, steepest


def _soffit_rings(steepest: float, newel: float, half: float) -> List[float]:
    """The radii between the newel and the stairwell's square where a spiral's underside is
    cut into bands, spaced so its lean turns evenly from band to band."""
    inner, outer = math.atan(steepest / newel), math.atan(steepest / half)
    bands = max(1, math.ceil((inner - outer) / SOFFIT_BAND_TURN))
    return [steepest / math.tan(inner - (inner - outer) * k / bands) for k in range(1, bands)]


def _add_spiral_stair(mb, lay: StairLayout, hw, height, floor_mat,
                      wall_mat, ceiling_mat, front=None):
    """Build a spiral (``_layout_spiral``): the leg's two squares (a
    level approach either side, where the leg is longer), then each of ``spiral_steps``' wedges
    from the newel to the stairwell's square, its ceiling a corridor
    height over it, walled at the square (but where the entry and exit
    wedges open onto the leg) and at the newel; a riser and a ceiling
    step between wedges at two heights, and the dividing wall. The wedges' ceilings, the
    underside of the turn above, wear the wall's stone, their picture relaxed as one piece
    from the foot to the top (S-493-Req-7). Over the stair that underside is eased
    (``_spiral_soffit``) and cut into bands round the newel, so no two of its faces turn
    sharply (S-493-Req-8); it stops at a lintel over each doorway."""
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
    under, steepest = _spiral_soffit(lid, wedges, first, end,
                                    math.copysign(2 * math.pi, z1 - z0))
    rings = _soffit_rings(steepest, lay.newel, lay.half)

    def spoke(phi):             # the points from the newel to the square at ``phi``
        return [spiral_point(lay, phi, r) for r in (lay.newel, *rings)] + [spiral_outer(lay, phi)]

    def spoke_wall(phi, lo, hi, n):     # a wall along a spoke, cut where the underside is
        points = spoke(phi)
        for p, q in zip(points, points[1:]):
            mb._vwall(p, q, lo, hi, n, wall_mat)

    # The distance round the newel and round the well at each wedge's start (step 435):
    # each wall's texture runs on from wedge to wedge.
    n_run, o_run = [0.0], [0.0]
    for a, b, _z in wedges:
        n_run.append(n_run[-1] + math.dist(spiral_point(lay, a, lay.newel),
                                           spiral_point(lay, b, lay.newel)))
        o_run.append(o_run[-1] + math.dist(spiral_outer(lay, a), spiral_outer(lay, b)))
    first_face, lid_faces = len(mb.polygons), []
    for k, (a, b, z) in enumerate(wedges):
        na, nb = spiral_point(lay, a, lay.newel), spiral_point(lay, b, lay.newel)
        oa, ob = spiral_outer(lay, a), spiral_outer(lay, b)
        ring = [(na, a), (oa, a), (ob, b), (nb, b)]
        area = sum(p[0][0] * q[0][1] - q[0][0] * p[0][1]
                   for p, q in zip(ring, ring[1:] + ring[:1]))
        if area < 0:
            ring.reverse()
        stair = first - 1e-9 <= a and b <= end + 1e-9
        ca, cb = (under(a), under(b)) if stair else (lid(a, exit_=True), lid(b, exit_=True))
        mb.add_quad(*[(x, y, z) for (x, y), _ in ring], normal=(0, 0, 1),
                    material=floor_mat)
        start = len(mb.polygons)
        spokes = spoke(a), spoke(b)
        for k_in in range(len(rings) + 1):
            corners = [(*spokes[0][k_in], ca), (*spokes[0][k_in + 1], ca),
                       (*spokes[1][k_in + 1], cb), (*spokes[1][k_in], cb)]
            if area >= 0:
                corners.reverse()
            # The diagonal turns over from wedge to wedge, so two triangles that meet on a
            # spoke both run along the same arc and lean alike.
            corners = corners[k % 2:] + corners[:k % 2]
            mb.add_quad(*corners, normal=(0, 0, -1), material=wall_mat)
        lid_faces += range(start, len(mb.polygons))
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
                if front is None:
                    mb._vwall(p, q, lo, hi, down, wall_mat)
                else:
                    lay_step_front(mb, front, p, q, lo, hi, down)
            # The lid is smooth (``spiral_lid``) but where it meets a level
            # doorway: a lintel down to the doorway's ceiling.
            nxt = wedges[k + 1]
            n_stair = first - 1e-9 <= nxt[0] and nxt[1] <= end + 1e-9
            cn = under(b) if n_stair else lid(b, exit_=True)
            if abs(cn - cb) > 1e-9:
                lo, hi = min(cb, cn), max(cb, cn)
                away = t if cn > cb else (-t[0], -t[1])   # toward the lower lid
                spoke_wall(b, lo, hi, away)
    # The dividing wall, newel to leg: the entry's face and the exit's.
    t = tangent(0.0)
    spoke_wall(0.0, z0, z0 + height, t)
    spoke_wall(0.0, z1, z1 + height, (-t[0], -t[1]))
    chosen = set(lid_faces)
    mb._relax_pictures(first_face, [k in chosen for k in range(first_face, len(mb.polygons))])
