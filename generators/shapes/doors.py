"""Where a corridor cuts a room's wall: ``_corridor_openings``, ``_door_openings``,
``_strip_crossing``, ``_unit_xy``, ``_door_planes``, ``drop_end``, the hidden wall's doorway
(``hidden_ends``, ``hidden_door``, ``hidden_line``, ``HIDDEN_BACK_DOORS``), ``DOOR_TRIM_REACH``
and ``DOOR_FIT_TOL``.

Moved by S-468 task 6 from ``generators/geometry.py``, which imports every name back;
``MeshBuilder`` keeps ``_door_planes`` as an alias (``staticmethod(_doors._door_planes)``) until
phase 5's last re-export commit. Imports ``routes`` of ours.
"""

from __future__ import annotations

import math
from typing import Dict, List, Optional, Tuple

from ..zone_spec import CorridorSpec, RoomSpec, ZoneSpec
from ..routing import built_line, corridor_route, strip_corners, tunnel_for
from .routes import _leg_ends, _waypoint_zs

# A corridor's end is cut at its door's wall plane (``MeshBuilder._trim_door_ends``): the faces
# past it within this reach (u; the end stands 2 u in, an angled run-out's corner deeper).
DOOR_TRIM_REACH = 6.0
DOOR_FIT_TOL = 0.01     # a route line's strip fits its door within this (u)


#: Hidden-wall places that are a back door into a room (step 340): a loop shortcut, a second
#: way to the climax. The user, on step 329: "if it's a backdoor into the room it should be
#: disguised on both ends of the corridor". A secret room's, a District link's and a drop's
#: panel stays at its one end.
HIDDEN_BACK_DOORS = ("shortcut", "climax")


def _unit_xy(dx: float, dy: float) -> Tuple[float, float]:
    d = math.hypot(dx, dy)
    return dx / d, dy / d


def _strip_crossing(line, hw: float, first: bool, axis: int, plane: float):
    """Where the strip ``hw`` either side of ``line`` (``routing.strip_corners``) crosses a
    wall plane on its first run (``first``) or its last: (lesser, greater) along the wall, or
    None when it doesn't (or folds)."""
    corners = strip_corners(line, hw)
    if corners is None:
        return None
    j = 0 if first else len(corners) - 2
    cuts = []
    for a, b in ((corners[j][0], corners[j + 1][0]), (corners[j][1], corners[j + 1][1])):
        if abs(b[axis] - a[axis]) < 1e-9:
            return None
        t = (plane - a[axis]) / (b[axis] - a[axis])
        if not 0.0 <= t <= 1.0:
            return None
        cuts.append(a[1 - axis] + (b[1 - axis] - a[1 - axis]) * t)
    return min(cuts), max(cuts)


def _corridor_openings(room: RoomSpec, spec: ZoneSpec, corridors=None):
    """Each corridor end on ``room``'s open walls, as ``_door_openings`` reads it:
    ``(corridor, "from" or "to", side, c0, c1, top, floor)``, ``floor`` the corridor's floor
    height at the wall plane. ``corridors`` limits it to those (all of the spec's by default)."""
    rooms = {r.id: r for r in spec.rooms}
    (x0, y0, _), (x1, y1, _) = room.bounds
    out = []
    for cor in (spec.corridors if corridors is None else corridors):
        ends = []
        if cor.from_room == room.id:
            ends.append("from")
        if cor.to_room == room.id:
            ends.append("to")
        if not ends:
            continue
        route = corridor_route(cor, rooms)
        wps = list(route.waypoints)
        zs, _ = _waypoint_zs(
            wps, None if route.carry < 0 else route.carry,
            cor.from_z, cor.to_z)
        hw = cor.width / 2
        # The line the mesh builds a plain corridor along (``add_corridor``'s ``path``).
        line = built_line(cor, rooms, tunnel_for(cor, spec)) \
            if cor.steps == 0 and not cor.bridge else []
        line = line if len(line) >= 2 else None
        for end in ends:
            k = 0 if end == "from" else len(wps) - 2
            along_x = route.axes[k]
            # The leg as built: its bend end stops at the bend square. When the
            # squares swallow the whole leg, the floor there is the bend's.
            built = _leg_ends(wps, k, hw, zs)
            if built is None:
                zb_end = zs[k + 1] if end == "from" else zs[k]
                built, zs_k = (wps[k], wps[k + 1]), (zb_end, zb_end)
            else:
                zs_k = (zs[k], zs[k + 1])
            (ax, ay), (bx, by) = built
            ex, ey = wps[0] if end == "from" else wps[-1]
            if along_x:
                side = "E" if ex >= room.center_x else "W"
                plane, pa, pb, cross = (x1 if side == "E" else x0), ax, bx, ay
            else:
                side = "N" if ey >= room.center_y else "S"
                plane, pa, pb, cross = (y1 if side == "N" else y0), ay, by, ax
            if side not in room.open_walls:
                continue
            za, zb = zs_k
            if abs(pb - pa) > 1e-9:
                t = min(1.0, max(0.0, (plane - pa) / (pb - pa)))
            else:
                t = 0.0
            floor = za + (zb - za) * t
            if cor.steps >= 0:
                # A ramp, rough or winding leg, or a Bridge's (step 260), is flat from its door
                # point to the wall plane and starts its slope there (step 256): the door's
                # floor is the end's.
                floor = cor.from_z if end == "from" else cor.to_z
            top = floor + cor.height
            half = hw
            heading = route.heading[0 if end == "from" else 1]
            cuts = None
            if line is not None:
                # A plain corridor built along one line (a route line, an angled one's entry
                # line) is cut where its strip crosses the wall plane, as built (step 263):
                # the line needn't end on the route leg's line, nor at its planned heading.
                cuts = _strip_crossing(line, hw, end == "from", 0 if along_x else 1, plane)
            if cuts is not None:
                out.append((cor, end, side, cuts[0], cuts[1], top, floor))
                continue
            if heading:
                # An angled run-out (``CorridorSpec.entry``, random placement task 10): the
                # strip meets the wall plane wider, 2 hw / cos, and shifted along the wall by
                # the inset times the tangent, as the run-out leans.
                px, py = wps[0] if end == "from" else wps[-1]
                qx, qy = wps[1] if end == "from" else wps[-2]
                (nx, ny), c, s_ = _unit_xy(qx - px, qy - py), math.cos(heading), math.sin(heading)
                ux, uy = nx * c - ny * s_, nx * s_ + ny * c
                if along_x:
                    cross = py + uy * (plane - px) / ux
                else:
                    cross = px + ux * (plane - py) / uy
                half = hw / c
            out.append((cor, end, side, cross - half, cross + half, top, floor))
    return out


def _door_openings(room: RoomSpec, spec: ZoneSpec
                   ) -> Dict[str, List[Tuple[float, float, float]]]:
    """Where each corridor attached to *room* passes through its walls.

    Returns {side: [(c0, c1, top), ...]}: the corridor's end leg spans c0..c1
    along that wall (its own width, centred on the leg's cross coordinate as
    `_add_straight_leg` builds it) and its ceiling meets the wall plane at
    `top`. The ceiling of a ramp or staircase is linear along the leg, so it is
    interpolated at the wall plane; a lintel from there up stays clear of it.
    Only sides listed in room.open_walls are reported.
    """
    out: Dict[str, List[Tuple[float, float, float]]] = {}
    for _cor, _end, side, c0, c1, top, _floor in _corridor_openings(room, spec):
        out.setdefault(side, []).append((c0, c1, top))
    return out


def _door_planes(cor: CorridorSpec, spec: ZoneSpec):
    """Each of ``cor``'s doors on its rooms' open walls: ``(axis, plane, inward, c0, c1,
    floor, fits)``, ``axis`` 0 for an E or W wall (the plane an x) else 1, ``inward``
    the sign into the room, ``c0..c1`` the opening along the wall, ``floor`` the height the
    passage's floor ends on there (the room's floor, but ``cor.drop`` over it at a drop's
    lower end, so the drop's floor ends at the wall too and leaves no shelf in the room),
    ``fits`` whether the corridor as built meets the plane inside the opening.

    A route line (``CorridorSpec.path``) is built as its own strip, and since step 263
    its door is cut where that strip crosses the plane (``_corridor_openings``), so it
    fits. Should a strip still cross the plane outside the opening (none does in the
    sweeps), the end doesn't fit, and only its floor on the room's is cut there (step
    252), its walls and ceiling running on into the room as before step 256."""
    rooms = {r.id: r for r in spec.rooms}
    line = cor.path if len(cor.path or ()) >= 2 and cor.steps == 0 and not cor.bridge else None
    low_end = drop_end(cor, rooms)
    doors = []
    for end, rid in (("from", cor.from_room), ("to", cor.to_room)):
        room = rooms.get(rid)
        if room is None:
            continue
        (x0, y0, _), (x1, y1, _) = room.bounds
        # The room's floor, not the opening's: a path's strip is flat over its run-out
        # where the straight route's ramp would be (``_corridor_openings``).
        for _c, e, side, c0, c1, _top, _floor in _corridor_openings(room, spec, [cor]):
            if e != end:
                continue
            axis = 0 if side in "EW" else 1
            plane = {"E": x1, "W": x0, "N": y1, "S": y0}[side]
            inward = -1.0 if side in "EN" else 1.0
            fits = True
            if line is not None:
                cuts = _strip_crossing(line, cor.width / 2, end == "from", axis, plane)
                fits = cuts is None or (cuts[0] >= c0 - DOOR_FIT_TOL and cuts[1] <= c1 + DOOR_FIT_TOL)
            floor = room.floor_z + (cor.drop if end == low_end else 0.0)
            doors.append((axis, plane, inward, c0, c1, floor, fits))
    return doors


def drop_end(cor: CorridorSpec, rooms) -> Optional[str]:
    """The end (``"from"`` or ``"to"``) at which a drop corridor (``CorridorSpec.drop``,
    district races step 31) enters its LOWER room partway up the wall: the room with the lower
    ``floor_z``, the ``to`` end on equal floors (``layout.drop_arc``'s rule). None for a
    corridor with no drop, or one whose rooms aren't in ``rooms`` (id -> room)."""
    if not getattr(cor, "drop", 0) or cor.from_room not in rooms or cor.to_room not in rooms:
        return None
    return "to" if rooms[cor.from_room].floor_z >= rooms[cor.to_room].floor_z else "from"


def hidden_ends(cor) -> Tuple[str, ...]:
    """The doorways of ``cor`` its hidden wall fills (step 340): both (``"from"``, ``"to"``)
    for a back door (``HIDDEN_BACK_DOORS``), else its ``end`` alone; none without one."""
    h = getattr(cor, "hidden", None)
    if h is None:
        return ()
    if h.place in HIDDEN_BACK_DOORS:
        return ("from", "to")
    return (h.end,)


def hidden_door(cor: CorridorSpec, spec: ZoneSpec, end: Optional[str] = None):
    """A hidden wall's doorway (``CorridorSpec.hidden``): ``(room, side, c0, c1, floor, top)``,
    the doorway of ``cor`` at ``end`` (default its ``hidden.end``) in that room's wall as
    ``_corridor_openings`` reads it, or None (no panel, a room the spec lacks, or a doorway on
    no open wall)."""
    h = cor.hidden
    if h is None:
        return None
    end = end or h.end
    rid = cor.from_room if end == "from" else cor.to_room
    room = next((r for r in spec.rooms if r.id == rid), None)
    if room is None:
        return None
    for c, e, side, c0, c1, top, floor in _corridor_openings(room, spec, [cor]):
        if c is cor and e == end:
            return room, side, c0, c1, floor, top
    return None


def hidden_line(cor: CorridorSpec, spec: ZoneSpec, end: Optional[str] = None):
    """A hidden wall's line across its doorway at ``end`` (default its ``hidden.end``), in
    plan, on its room's wall plane: ``((x0, y0), (x1, y1), floor, top)``, or None
    (``hidden_door``)."""
    door = hidden_door(cor, spec, end)
    if door is None:
        return None
    room, side, c0, c1, floor, top = door
    (x0, y0, _), (x1, y1, _) = room.bounds
    plane = {"E": x1, "W": x0, "N": y1, "S": y0}[side]
    if side in ("E", "W"):
        return (plane, c0), (plane, c1), floor, top
    return (c0, plane), (c1, plane), floor, top
