"""The stair planner the layout, the builder and the walk gate share: ``stair_layout``,
``_layout_stair``, ``is_auto_stair``, ``_room_rects``, ``tower_stairwells``, ``AUTO_STAIRS``.

Moved by S-468 task 10 from ``generators/geometry.py``, which imports every name back;
``_rail_line_at`` and ``tower_pieces`` stay there, read only by the mesh. Imports ``flights``,
``spirals``, ``pits`` and ``routes`` of ours at load, ``measures`` and ``passages`` inside a
body.
"""

from __future__ import annotations

from dataclasses import replace
from typing import List, Optional, Tuple

from ..routing import corridor_route
from ..zone_spec import CorridorSpec, ZoneSpec
from .flights import (FLIGHT_RISE_H, LANDING_H, SAFE_FALL, StairLayout, _fold_walk, _lane_runs,
                      _overlap_area, _part_open, _uv_rect, closed_well_pick, corridor_body_h,
                      flight_levels, least_lane, stair_plan, stair_walls, tower_clears,
                      well_drop, well_gaps, well_pick, wide_lane)
from .pits import _layout_dug_ramp, _layout_pit
from .routes import _leg_ends, _waypoint_zs
from .spirals import _layout_spiral, spiral_pick


# ``CorridorSpec.steps`` value asking for a planned stair.
AUTO_STAIRS = -1


def is_auto_stair(cor: CorridorSpec) -> bool:
    """True when ``cor`` asks for a planned stair and has a rise to climb."""
    return cor.steps < 0 and abs(cor.to_z - cor.from_z) > 0.01


def stair_layout(cor: CorridorSpec, rooms, bounds: bool = False) -> Optional[StairLayout]:
    """The planned stair of ``cor`` on its route, or None when ``cor`` isn't
    a planned stair (``steps`` >= 0, or no rise). ``rooms`` maps room id to
    RoomSpec, as for ``corridor_route``. A water column's (``cor.shaft``) stair
    is never a spiral: its column stands in a Switchback's stairwell (the layout
    keeps it only where that stairwell is clear, ``_choose_shafts``), two lanes
    with no dividing wall (``generators.shafts`` frames its shaft on them); where no
    Switchback's stairwell is clear of the rooms and its own legs and the layout
    planned a spiral, its stairwell is just the dry shaft it builds
    (``shafts.shaft_rect``, step 136). ``bounds`` (step 376): a pit ramp's layout is
    its square alone (``_layout_pit``), for a count that compares nothing else."""
    if not is_auto_stair(cor):
        return None
    route = corridor_route(cor, rooms)
    carry = None if route.carry < 0 else route.carry
    # A ladder (step 308, ``generators.ladders``) stands in a water column's dry shaft.
    shaft = bool(getattr(cor, "shaft", False)) or bool(getattr(cor, "ladder", ""))
    # Step 178: a Switchback's or tower's well, at stock's share (a water
    # column frames its shaft on bare lanes, walled).
    well = "walled" if shaft else well_pick(route.waypoints)
    # Step 218: a climb a digging race made is a pit ramp where one fits.
    return _layout_stair(list(route.waypoints), list(route.axes), carry,
                         cor.from_z, cor.to_z, cor.width / 2,
                         avoid=_room_rects(rooms.values()), height=cor.height,
                         spirals=not shaft, divider=not shaft, well=well,
                         pit=bool(getattr(cor, "pit", False)) and not shaft,
                         bounds=bounds)


def tower_stairwells(spec: ZoneSpec) -> List[Tuple[float, float, float, float]]:
    """The stairwell (x0, y0, x1, y1) of every stair tower ``spec`` builds (a
    water column takes its stair's place and stacks nothing): where its floors
    lie one over another, as the map's depth bands read them (step 118)."""
    from .passages import shaft_fits
    rooms = {r.id: r for r in spec.rooms}
    out = []
    for c in spec.corridors:
        lay = stair_layout(c, rooms)
        if lay is not None and lay.tower and not ((c.shaft or c.ladder) and shaft_fits(lay)):
            out.append(tuple(lay.stairwell))
    return out


def _room_rects(rooms):
    """Room footprints as (x0, y0, x1, y1): what a stairwell keeps off."""
    out = []
    for r in rooms:
        (x0, y0, _), (x1, y1, _) = r.bounds
        out.append((x0, y0, x1, y1))
    return out


def _layout_stair(waypoints, axes, carry, from_z, to_z, hw, avoid=(),
                  height: Optional[float] = None, spirals: bool = True,
                  divider: bool = True, well: str = "walled",
                  pit: bool = False, bounds: bool = False) -> Optional[StairLayout]:
    """``stair_layout`` on a route's waypoints (``carry`` None = longest).
    ``height`` is the corridor's: its H (``corridor_body_h``) sets the flight
    cap (FLIGHT_RISE_H) and the landing depth (LANDING_H); None plans with no
    cap. A Switchback's stairwell goes at the end and side of the leg that
    overlaps least of the route's other legs and the ``avoid`` rectangles
    (room footprints); the first of start/+, start/-, end/+, end/- on a tie.
    ``spirals`` False lays no spiral: a water column's stair, whose shaft
    stands in a Switchback's stairwell. ``divider`` False lays a Switchback's
    lanes with no dividing wall between them (``stair_walls``: a water column's
    stair, and where no ``height`` is given). ``well`` is the Switchback's
    or tower's well (``well_pick``, step 178): railed or open, its lanes abut.
    ``pit`` (step 218: a digging race's climb) lays a pit ramp (``_layout_pit``)
    in place of a turning stair where its square overlaps no more than the
    Switchback's stairwell would; with ``bounds``, its square alone (step 376)."""
    zs, carry = _waypoint_zs(waypoints, carry, from_z, to_z)
    ends = _leg_ends(waypoints, carry, hw, zs)
    if ends is None:
        return None
    (sx, sy), (ex, ey) = ends
    along_x = axes[carry]
    us, ue = (sx, ex) if along_x else (sy, ey)
    c = sy if along_x else sx
    length = abs(ue - us)
    if length < 1e-6:
        return None
    z0, z1 = zs[carry], zs[carry + 1]
    if height:
        h = corridor_body_h(height)
        plan = stair_plan(z1 - z0, length, flight_cap=FLIGHT_RISE_H * h,
                          landing=LANDING_H * h)
    else:
        plan = stair_plan(z1 - z0, length)
    base = dict(plan=plan, carry=carry, along_x=along_x, start=ends[0],
                end=ends[1], from_z=z0, to_z=z1)
    if not plan.switchback and pit and height:
        # Step 304: a digging race's climb that fits one flight is a dug ramp.
        dug = _layout_dug_ramp(base, length, hw, carry, len(waypoints) - 1)
        if dug is not None:
            return dug
    if not plan.switchback:
        k = plan.flights
        runs = [n * plan.tread for n in plan.flight_counts]
        gap = plan.landing if k > 1 else 0.0
        fa = (length - (sum(runs) + (k - 1) * gap)) / 2
        zk = flight_levels(plan, z0, z1)
        prof = [(0.0, z0)]
        s = fa
        for i in range(k):
            prof += [(s, zk[i]), (s + runs[i], zk[i + 1])]
            s += runs[i] + gap
        prof.append((length, z1))
        return StairLayout(lane=2 * hw, path=(ends[0], ends[1]),
                           profile=tuple(prof), **base)
    if not (height and divider):
        well = "walled"
    lane, wall = stair_walls(hw, length, height if divider else None, well)
    # Step 140: lanes under stock's p50 but no narrower than its narrowest fold,
    # with no wall (``narrow``): the layout takes such a stair only where no
    # route holds wider lanes (``_shape``), rather than drop it.
    narrow = lane < wide_lane(hw, height) - 1e-9
    if lane < least_lane(hw, height) - 1e-9:
        # No room for two lanes as wide as stock's narrowest: the hand-count
        # stair stretched over the leg, whatever its flights would have been
        # (no landing fits either). The layout keeps no such stair
        # (``_make_shape``).
        base["plan"] = stair_plan(z1 - z0, length)
        return StairLayout(lane=lane, path=(ends[0], ends[1]), cramped=True,
                           profile=((0.0, z0), (length, z1)), **base)

    d = 1.0 if ue > us else -1.0
    f = plan.flights
    # A tower (step 118) where its flights clear each other's headroom: one
    # flight's run deep between a near and a far turning landing, each as deep
    # as a landing and the lane. Else lane 1 takes the first half of the
    # flights out (the odd one), lane 2 the rest back, a landing between each
    # in a lane. Two flights: the far landing is a lane deep (as before step
    # 38); more: at least a landing.
    tower = bool(height) and tower_clears(plan, height)
    stagger = 0.0
    if bool(height) and not tower and tower_clears(plan, height, stagger=True):
        tower, stagger = True, (f // 2 - 1) * plan.tread      # a short tower
    # The route's other legs (bend squares included) and the rooms: the
    # stairwell keeps off them where it can.
    legs = []
    for k in range(len(waypoints) - 1):
        if k == carry:
            continue
        (ax, ay), (bx, by) = waypoints[k], waypoints[k + 1]
        legs.append((min(ax, bx) - hw, min(ay, by) - hw,
                     max(ax, bx) + hw, max(ay, by) + hw))
    others = list(avoid) + legs

    def place(lane, wall):
        """(out, near, far, depth, best) of the stairwell for lanes ``lane`` wide
        split by a ``wall``: ``best`` the (overlap, placement, side, a1, rect)
        overlapping ``others`` least."""
        if tower:
            out, near = 1, max(lane, plan.landing)
            far = near
            depth = near + plan.flight_run + stagger + far
        else:
            out, near = (f + 1) // 2, 0.0
            far = lane if f == 2 else max(lane, plan.landing)
            depth = max(_lane_runs(plan, out)) + far
        best = None
        span = 2 * lane + wall
        for placement in ("start", "end"):
            a1 = us if placement == "start" else ue - d * span
            for side in (1, -1):
                ve = c + side * hw
                rect = _uv_rect(along_x, a1, a1 + d * span, ve, ve + side * depth)
                cost = sum(_overlap_area(rect, o) for o in others)
                if best is None or cost < best[0] - 1e-9:
                    best = (cost, placement, side, a1, rect)
        return out, near, far, depth, best

    out, near, far, depth, best = place(lane, wall)
    if wall > 0 and best[0] > 1e-9:
        # Step 140: where the dividing wall's longer stairwell overlaps a room or
        # the route's other legs, a stairwell of lanes side by side with no wall
        # (the user's "go without") is laid where it overlaps less, lanes no
        # narrower than stock's still.
        bare = min(2 * hw, length / 2)
        if bare >= wide_lane(hw, height) - 1e-9:
            alt = place(bare, 0.0)
            if alt[4][0] < best[0] - 1e-9:
                lane, wall = bare, 0.0
                out, near, far, depth, best = alt
    if pit and height:
        dug = _layout_pit(plan, base, along_x, us, ue, c, hw, length,
                          corridor_body_h(height), others, best[0], legs, height, waypoints,
                          bounds=bounds)
        if dug is not None:
            return dug
    spiral = None
    if height and plan.flights >= 2 and (best[0] > 1e-9 or spiral_pick(waypoints)):
        spiral = _layout_spiral(plan, base, along_x, us, ue, c, hw, length,
                                corridor_body_h(height), others, best[0], legs,
                                height=height)
        if spirals and spiral is not None:
            return spiral
    if not spirals and spiral is not None and best[0] > 1e-9:
        # A water column where no Switchback's stairwell stands clear, so the layout planned
        # a spiral for the room it has (step 136): the column builds only its dry shaft, the
        # two lanes ``shafts.SHAFT_LANES`` deep (``shafts.shaft_rect``), so its stairwell is
        # that, at the end and side that overlap least (``_choose_shafts`` then asks it
        # clear). Where no spiral fitted, the layout planned this Switchback: it stays.
        from .measures import SHAFT_LANES
        sdepth = min(depth, SHAFT_LANES * lane)
        best = None
        for placement in ("start", "end"):
            a1 = us if placement == "start" else ue - 2 * d * lane
            for side in (1, -1):
                ve = c + side * hw
                rect = _uv_rect(along_x, a1, a1 + 2 * d * lane, ve, ve + side * sdepth)
                cost = sum(_overlap_area(rect, o) for o in others)
                if best is None or cost < best[0] - 1e-9:
                    best = (cost, placement, side, a1, rect)
    _, placement, side, a1, rect = best
    lay = StairLayout(lane=lane, side=side, placement=placement,
                      stairwell=rect, out=out, far=far, tower=tower,
                      near=near, stagger=stagger, divider=wall, narrow=narrow,
                      well=well, **base)
    path, profile = _fold_walk(lay, hw)
    lay = replace(lay, path=path, profile=profile)
    # The well's gaps are drawn once, for its fall and its partly open well both
    # (step 379: the seat's counts drew them twice a stair).
    gaps = well_gaps(lay, hw, height) if well == "open" else None
    if well == "open" and well_drop(lay, hw, height, gaps) > SAFE_FALL + 1e-9:
        # Step 225: an open well whose fall would hurt opens only over the floor
        # pairs within ``SAFE_FALL`` and rails the rest, where that is most of
        # its opening (stock's class is the one most of a well's edge takes).
        part = _part_open(lay, hw, height, gaps)
        if part is not None:
            return part
        # Step 193: else it is closed, walled or railed at stock's share
        # between the two (``closed_well_pick``).
        return _layout_stair(waypoints, axes, carry, from_z, to_z, hw, avoid,
                             height=height, spirals=spirals, divider=divider,
                             well=closed_well_pick(waypoints), pit=pit, bounds=bounds)
    return lay
