"""The funnel: one corridor built from its parts, in order.

Its functions: ``add_corridor``, ``_emit_route`` and ``_add_leg``. It keeps the call
order, the carry leg, the legs' looks and the bend squares' loop, and calls each part where it
acts.

Each function takes the builder first, as ``mb``, and the corridor's ``passage`` where it reads
one. The module imports at load only the standard library, ``typing`` and ``..context`` (and its
siblings in this package); it reads ``generators.geometry``'s names inside its bodies, when they
run, so a test that patches one still reaches it, and calls the builder's other methods through
``mb.``, so a patch on the class still reaches them. ``MeshBuilder`` keeps each moved name as an
alias of its function here.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from ..context import NO_PASSAGE, PassageContext
from . import corners as _part_corners
from . import junction as _part_junction
from . import mouth as _part_mouth
from . import opening as _part_opening
from . import seam as _part_seam
from . import stair as _part_stair

if TYPE_CHECKING:
    from ...zone_spec import CorridorSpec, ZoneSpec


def add_corridor(mb, cor: CorridorSpec, spec: ZoneSpec) -> None:
    """
    Build a corridor between two wall openings, picking one of three routes
    so the corridor meets BOTH openings perpendicularly and at the right
    floor height:

    * **Straight** — the openings are (near) collinear on the run axis: a
      single axis-aligned leg.
    * **Z-corridor** (3 segments) — both rooms face each other on PARALLEL
      walls (both E/W, or both N/S). This is the common layout case. A
      single-corner L cannot serve it: one of its legs would run *along* a
      wall face instead of out through the opening, so it meets that opening
      at the wrong XY and (for elevation) the wrong floor height, leaving a
      gap (seed 1955208177). Instead we emit a perpendicular stub straight
      out of wall A, a middle cross-jog, and a perpendicular stub into wall
      B. Each end stub stays flat at its own room's floor; the middle jog
      carries the entire elevation change.
    * **L-bend** (2 segments) — the genuine cross-axis case (one opening on
      an E/W wall, the other on an N/S wall). A single corner serves it: a
      perpendicular leg out of A, then a perpendicular leg into B.

    For every route the whole height change (ramp or staircase) is confined
    to ONE segment via the shared `_emit_route` helper, so that segment
    lands flush with its room while the flat segments sit exactly at the
    other room's floor — no gap at either opening, and ramp/stair behave
    identically regardless of route.
    """
    from ...geometry import (_room_rects, angled, bridge_layout, built_line, corridor_route,
                             drop_end, tunnel_for, winding_legs)
    from ...shapes.passage_frames import passage_frames
    floor_mat   = mb.material_id(spec.materials[cor.floor_material])
    wall_mat    = mb.material_id(spec.materials[cor.wall_material])
    ceiling_mat = mb.material_id(spec.materials[cor.ceiling_material])

    hw = cor.width / 2

    # The straight / Z / L decision (and which leg carries the rise) lives
    # in generators.routing.corridor_route, shared with the layout's leg
    # measurement and the continuity/terrain consumers. A Route's
    # carry == -1 means "carry the longest leg", which _emit_route spells
    # as carry=None.
    rooms = {r.id: r for r in spec.rooms}
    route = corridor_route(cor, rooms)
    z_carry = None if route.carry < 0 else route.carry

    # A frame's or breach's jambs leave the clear width the gate asks for; a rough leg's
    # walls stay within them across the opening (``_add_rough_leg``; step 120).
    start = len(mb.polygons)
    opening = _part_opening.opening_jambs(cor)
    # The doors' wall planes: a rough leg ends its wobble there (step 256), and
    # ``_trim_door_ends`` cuts the corridor's end at them.
    doors = mb._door_planes(cor, spec)
    # The corridor's values, passed down its funnel as ``passage``. Its fields are worked
    # out in this order: ``_corridor_mouths`` and ``_bridged_wall`` register materials.
    passage = PassageContext(
        opening=opening,
        doors=doors,
        # A rough passage's mouths (S-392-Req-1): its square ends at those doors splay.
        mouths=mb._corridor_mouths(cor, spec),
        mouths_done=set(),
        shaft_wall=mb._bridged_wall(cor, spec),
        # A junction's square (S-430-Req-2): the legs crossing there stop at its edges.
        cuts=mb._junction_cuts(cor, spec),
        rail=mb._rail_look(cor, spec, rooms),
        frames=passage_frames(spec, cor, rooms, mb._junctions(spec)),
        steps_of=(cor, spec))
    bridge = bridge_layout(cor, rooms) if cor.bridge else None
    mb._emit_route(
        list(route.waypoints), list(route.axes), carry=z_carry,
        from_z=cor.from_z, to_z=cor.to_z,
        hw=hw, height=cor.height, steps=cor.steps,
        floor_mat=floor_mat, wall_mat=wall_mat, ceiling_mat=ceiling_mat,
        avoid=_room_rects(spec.rooms) if cor.steps < 0 else (),
        bridge=bridge, rough=cor.rough,
        seam=mb._seam(cor, spec), winds=winding_legs(cor, rooms, tunnel_for(cor, spec)),
        path=built_line(cor, rooms, tunnel_for(cor, spec)) or None, angled=angled(cor),
        shaft=mb._shaft_water(cor, spec), pit=bool(getattr(cor, "pit", False)),
        ladder=mb._ladder_leg(cor, spec, rooms), passage=passage)
    # A mouth the passage couldn't splay (too short a run out of its door) is closed on
    # the room's wall plane, where the room's wall stood back for it.
    _part_mouth.close_mouths(mb, passage=passage)
    # A raced door's splay (S-406-Req-1) reaches past the trim's reach off the corridor's
    # edges: its jambs' pieces inside the room are trimmed across the whole cut.
    flared = _part_mouth.flared_mouths(mb, cor, spec, passage=passage)
    lower = drop_end(cor, rooms)
    ledge = None if lower is None else (cor.to_z if lower == "to" else cor.from_z)
    mb._trim_door_ends(doors, start, flared, ledge)
    mb._wrap_reveals(cor, start, wall_mat, ceiling_mat)
    # A passage dug in rock has no square corner under its roof (S-502, S-508). After the
    # reveals: their lining is stone, so the cut ends at it.
    _part_corners.cut_corners(mb, cor, spec, start, passage)
    mb._lay_corridor_grid(cor, spec, start)
    mb._lay_door_sills(cor, spec, start)
    # A bridge's rails only now: they stand past the deck's edges, and a floor-facing corner
    # out there beside a door would cut its threshold short.
    if bridge is not None:
        mb._bridge_rails(bridge, cor.height, wall_mat, passage=passage)
    mb._add_corridor_flood(cor, spec, start)
    mb._cover_hall(cor, spec, start)
    if cor.transition is not None and cor.transition.material:
        mb._trim_breach_head(cor, spec, start)
        mb._add_opening(cor, spec)
    # A rock roof's picture keeps its size where the roof slopes (S-502).
    _part_corners.keep_roof_picture(mb, cor, start)
    # A long passage's frames: after every pass that cuts its faces again.
    mb._add_passage_frames(cor, spec, passage=passage)
    # The joint, once both its passages stand: with the later of the two.
    for j in mb._junctions(spec):
        if j.ids[1] == cor.id:
            mb.add_junction(j, spec)


def _emit_route(mb, waypoints, axes, carry, from_z, to_z, hw, height,
                steps, floor_mat, wall_mat, ceiling_mat, avoid=(), bridge=None, rough=0.0, seam=None,
                winds=None, path=None, angled=False, shaft=None, pit=False, ladder=None,
                passage=None):
    """
    Shared multi-segment corridor builder. `waypoints` is an ordered list of
    (x, y) points (>= 2); each consecutive pair is one axis-aligned leg, and
    `axes[k]` is True when leg k runs along X.

    The ENTIRE elevation change (and the staircase, if any) is confined to
    leg `carry`: every leg before it stays flat at `from_z`, every leg after
    stays flat at `to_z`. This single rule keeps ramps and stairs behaving
    identically across the straight / Z / L routes — the carry leg lands
    flush with its room, the flat legs sit exactly at the other room's
    floor, so there is no gap at either opening — regardless of WHICH leg
    carries. We therefore default `carry` to the LONGEST leg, which gives
    the gentlest ramp grade / most room for stair treads without disturbing
    the flush landings (seed 481893615 verified both openings stay flush).
    Each bend is a flat corridor-wide square at the waypoint's height, and
    the legs stop at its edge (`_leg_ends`), so no ramp overlaps a flat
    bend floor and the carry leg's slope runs only between the squares.
    The square is walled on the two sides no leg leaves through: without
    those walls the outer corner of every bend was a hole (task 14).

    ``seam`` is ((x, y), materials, rough): the leg holding that point splits there, and
    the route takes that look past it. Both parts end square, so their sections meet. A
    point on no leg (too short a leg, say) leaves the corridor in one look.

    ``winds`` is ``routing.winding_legs``'s list: a plain rough leg with a polyline there
    is built along it (``_add_winding_leg``), its square ends where the straight leg's are.

    ``path`` is ``CorridorSpec.path`` (winding-routes task 2): a plain rough corridor with one
    is built as ONE winding strip from opening to opening, flat over both run-outs, the rise
    spread over the rest by span (``routing.path_zs``), with no legs and no bend squares; ``winds`` is then
    unused. Its ends are the straight legs' square doorway ends. A strip that would fold
    builds the legs instead. With a ``seam`` (winding-control Requirement 8) the path holds
    the seam's point on a straight run (``routing.hold_route``): it is cut there
    (``routing.split_path``) and each part built in its own look, at the path's heights
    (``routing.path_zs``), the two meeting square on one section.
    """
    if passage is None:
        passage = NO_PASSAGE
    if path and steps == 0 and bridge is None and seam is None and (rough > 0 or angled) and \
            mb._add_winding_leg(path, from_z, to_z, hw, height, rough, floor_mat, wall_mat,
                                ceiling_mat, flat_ends=True, passage=passage):
        return
    if path and steps == 0 and bridge is None and seam is not None and \
            _part_seam.seam_route(mb, path, seam, from_z, to_z, hw, height, rough, floor_mat,
                                  wall_mat, ceiling_mat, angled, passage=passage):
        return
    zs, carry = mb._waypoint_zs(waypoints, carry, from_z, to_z)
    seam_leg = mb._seam_leg(waypoints, seam, hw, zs) if seam else None

    def look(k):
        """(floor, wall, ceiling, rough) of leg k, or of the bend starting it."""
        if seam_leg is not None and k > seam_leg:
            return (*seam[1], seam[2])
        return (floor_mat, wall_mat, ceiling_mat, rough)

    for k in range(len(waypoints) - 1):
        if ladder is not None and k == carry:
            # A ramp a ladder takes (step 308): a ledge or a hatch, no climb in the mesh.
            from ...ladders import build_leg
            build_leg(mb, ladder[0], ladder[1], *look(k)[:3])
            continue
        # A planned stair (steps == AUTO_STAIRS) on the carry leg; one that doesn't fit
        # builds the leg below.
        if (steps < 0 and k == carry and abs(zs[k + 1] - zs[k]) > 0.01
                and _part_stair.build_stair(mb, waypoints, axes, carry, from_z, to_z, hw,
                                            height, avoid, shaft, pit, floor_mat, wall_mat,
                                            ceiling_mat, passage=passage)):
            continue
        ends = mb._leg_ends(waypoints, k, hw, zs)
        if ends is None:
            continue   # the bend squares already cover this short leg
        (x0, y0), (x1, y1) = ends
        if bridge is not None and k == bridge.leg:
            mb._add_bridge_leg(ends, zs[k], zs[k + 1], bridge, height,
                               floor_mat, wall_mat, ceiling_mat, passage=passage)
            continue
        leg_steps = steps if k == carry else 0
        if k == seam_leg:
            _part_seam.split_at_seam(mb, seam, ends, zs[k], zs[k + 1], axes[k], hw, height,
                                     leg_steps, rough, floor_mat, wall_mat, ceiling_mat,
                                     passage=passage)
            continue
        leg_floor, leg_wall, leg_ceiling, leg_rough = look(k)
        line = winds[k] if winds and k < len(winds) else None
        if line is not None and leg_steps == 0 and leg_rough > 0 and \
                mb._add_winding_leg(line, zs[k], zs[k + 1], hw, height, leg_rough,
                                    leg_floor, leg_wall, leg_ceiling, passage=passage):
            continue
        mb._add_leg(x0, y0, zs[k], x1, y1, zs[k + 1], axes[k], hw, height, leg_steps, leg_rough,
                    leg_floor, leg_wall, leg_ceiling, passage=passage)

    # Fill each interior corner flush with the shared floor height there.
    for i in range(1, len(waypoints) - 1):
        bend_floor, bend_wall, bend_ceiling, _ = look(i)
        mb._add_corner_fill(mb._bend_square(waypoints, i, hw), zs[i],
                            height, bend_floor, bend_ceiling)
        mb._add_corner_walls(waypoints, axes, i, zs[i], hw, height,
                             bend_wall)


def _add_leg(mb, x0, y0, z0, x1, y1, z1, along_x, hw, height, steps, rough,
             floor_mat, wall_mat, ceiling_mat, passage=None):
    """One leg, or one part of a leg split at a Seam: broken if it has a break. A leg
    through a junction's square (``_junction_cuts``) is built either side of it, each part
    ending square at its edge."""
    if passage is None:
        passage = NO_PASSAGE
    if _part_junction.split_at_junction(mb, x0, y0, z0, x1, y1, z1, along_x, hw, height, steps,
                                        rough, floor_mat, wall_mat, ceiling_mat,
                                        passage=passage):
        return
    if rough > 0 or (steps == 0 and mb._leg_mouthed(x0, y0, x1, y1, along_x,
                                                    passage=passage)):
        # A raced passage's square leg splays at its mouth too (S-406-Req-1), built as a
        # rough leg that comes in nowhere.
        mb._add_rough_leg(x0, y0, z0, x1, y1, z1, along_x, hw, height, rough,
                          floor_mat, wall_mat, ceiling_mat, flat_runout=steps >= 0,
                          passage=passage)
    else:
        mb._add_straight_leg(x0, y0, z0, x1, y1, z1, along_x, hw, height, steps,
                             floor_mat, wall_mat, ceiling_mat, passage=passage)
