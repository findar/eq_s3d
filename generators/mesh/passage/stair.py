"""The planned stair: a body, on the route's carry leg.

Its functions: ``_add_planned_stair``, ``_shaft_water`` and ``build_stair`` (task 8). Its pieces
stay where they are: the flights, lanes and spiral in ``mesh/stairs.py``, the pit ramp in
``mesh/pits.py``, the water column in ``generators.shafts``, the ladder well in
``generators.ladders``.

Each function takes the builder first, as ``mb``, and the corridor's ``passage`` where it reads
one. The module imports at load only the standard library, ``typing`` and ``..context``; it reads
``generators.geometry``'s names inside its bodies, when they run, so a test that patches one still
reaches it, and calls the builder's other methods through ``mb.``, so a patch on the class still
reaches them. ``MeshBuilder`` keeps each moved name as an alias of its function here.
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ...geometry import StairLayout
    from ...zone_spec import CorridorSpec, ZoneSpec


def _add_planned_stair(mb, lay: StairLayout, hw, height, floor_mat,
                       wall_mat, ceiling_mat, shaft=None, passage=None):
    """Build a planned stair (``stair_layout``) on its carry leg. ``shaft``
    (``(water material or None,)``) builds it as a water column instead
    (``generators.shafts``, step 38 task 5), where its layout can hold one."""
    from ...geometry import RAIL_H, corridor_body_h, flight_levels, lane_edges
    from ... import shafts
    from ..stairs import passage_front
    if shaft is not None and len(shaft) > 1 and shafts.shaft_fits(lay):
        from ...ladders import build_well           # a ladder's dry shaft (step 308)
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
    front = passage_front(passage)          # what each step's front wears (step 497)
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
                             c - hw, c + hw, *mats, front=front)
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
        mb._add_spiral_stair(lay, hw, height, *mats, front=front)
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
        mb.ctx.well_rec = []
    try:
        if lay.tower:
            mb._tower_lanes(lay, a1, a2, b2, a3, v_at, r, height, level,
                            walls, cap, far_end, near_end, mats, front=front)
        else:
            mb._switchback_lanes(lay, a1, a2, b2, a3, v_at, r, height,
                                 level, walls, cap, far_end, near_end,
                                 mats, front=front)
    finally:
        rec, mb.ctx.well_rec = mb.ctx.well_rec, None
    if bare:
        mb.ctx.well_last = (rec, a2)     # what ``well_drop`` reads (step 193)
        if mb.ctx.well_measure:
            return
        rail = RAIL_H * corridor_body_h(height)
        # Railed: every floor pair; open: those past ``rail_over`` (step 225).
        over = -math.inf if lay.well == "railed" else lay.rail_over
        mb._well_walls(rec, a2, along_x, rail, wall_mat, over,
                       passage.rail if passage is not None else None)


def _shaft_water(mb, cor: CorridorSpec, spec: ZoneSpec):
    """For a water column (``cor.shaft``): ``(water material or None,)``; for a ladder
    (``cor.ladder``, step 308): ``(None, its end, its race)``, its dry shaft; else None."""
    if getattr(cor, "ladder", "") and cor.steps < 0:
        from ...ladders import ladder_race
        return (None, cor.ladder, ladder_race(spec, cor))
    if not getattr(cor, "shaft", False):
        return None
    from ...liquid_looks import fall_material
    from ...semantics import FLOOD_MATERIAL
    water = spec.materials.get(FLOOD_MATERIAL)
    if water is None:
        return (None,)
    wid = mb.material_id(water)
    # Step 420: the column's falling water is its liquid's falling form.
    fall = fall_material(spec)
    if fall is not None:
        mb.ctx.fall_of[wid] = mb.material_id(fall)
    return (wid,)


def build_stair(mb, waypoints, axes, carry, from_z, to_z, hw, height, avoid, shaft, pit,
                floor_mat, wall_mat, ceiling_mat, passage=None) -> bool:
    """The funnel's planned stair on its carry leg ``carry`` (``_waypoint_zs``'s): True when the
    stair fits and was built (the funnel goes to the next leg); False builds the carry leg as a
    plain leg, as when ``_layout_stair`` gives None. ``geometry.well_pick`` is read when it runs,
    so a test's patch on it reaches here."""
    from ...geometry import _layout_stair, well_pick
    lay = _layout_stair(waypoints, axes, carry, from_z, to_z, hw,
                        avoid, height=height, spirals=shaft is None,
                        # A water column's lanes have no dividing wall, as
                        # ``stair_layout`` lays them (step 391).
                        divider=shaft is None,
                        well="walled" if shaft is not None
                        else well_pick(waypoints),
                        pit=pit and shaft is None)
    if lay is None:
        return False
    mb._add_planned_stair(lay, hw, height, floor_mat,
                          wall_mat, ceiling_mat, shaft=shaft, passage=passage)
    return True
