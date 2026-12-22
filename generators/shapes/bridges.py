"""A Bridge's deck and the slot it cuts in the room below: ``BridgeLayout``,
``bridge_layout``, ``_bridge_slots``, ``RAIL_SHARE``, ``RAIL_MIN``, ``LEDGE``, ``MIN_MARGIN``.

Moved by S-468 task 8 from ``generators/geometry.py``, which imports every name back (the
Bridges' overview stays there, over ``DECK_THICKNESS``, which only the mesh reads). Imports
``routes``, ``flights`` and ``doors`` of ours, and ``measures`` (``SLAB``) inside
``bridge_layout``, as geometry did ``topology.embed``.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple

from ..zone_spec import CorridorSpec, RoomSpec, ZoneSpec
from ..routing import corridor_route
from .routes import _bend_square, _leg_ends, _waypoint_zs
from .flights import _overlap_area, _uv_rect
from .doors import DOOR_TRIM_REACH


#: A rail's height as a share of the corridor's height, and its least height.
RAIL_SHARE = 0.24
RAIL_MIN = 3.5
#: The lower room's ceiling kept either side of the slot, in corridor
#: half-widths; the slot's margin either side of the deck is one half-width,
#: never less than MIN_MARGIN of one (else no bridge).
LEDGE = 0.5
MIN_MARGIN = 0.5


@dataclass(frozen=True)
class BridgeLayout:
    """Where a Bridge's deck and slot sit (``bridge_layout``).

    The deck is leg ``leg`` of the corridor's route (along X when
    ``along_x``, on the cross line ``cross``) between ``s0`` and ``s1``
    along that axis (s0 < s1): the stretch over the bridged ``room``. Its
    floor is ``z0`` at s0 and ``z1`` at s1 (linear: a ramp's slope goes
    through). ``ends`` says what closes each end: ``"wall"`` (the room's
    wall, the corridor going on past it) or ``"door"`` (the doorway of the
    room the corridor ends in). ``ceiling`` is the bridged room's ceiling,
    ``margin`` the open slot either side of the deck, ``rail`` the rails'
    height and ``top`` the shaft's highest point (the corridor's ceiling).
    """
    room: str
    leg: int
    along_x: bool
    cross: float
    s0: float
    s1: float
    z0: float
    z1: float
    hw: float
    margin: float
    ceiling: float
    ends: Tuple[str, str]
    rail: float
    top: float
    #: The leg's floor (step 260): ``(pa, za, pb, zb)``, ``za`` up to ``pa`` along the leg's
    #: axis, ``zb`` from ``pb`` on, linear between. A door end's ``p`` is its room's wall
    #: plane, so the leg is flat from the door point to the plane, as a ramp's
    #: (``_add_straight_leg``, step 256); any other end's is the leg's end.
    slope: Tuple[float, float, float, float] = (0.0, 0.0, 1.0, 0.0)

    def leg_z(self, u: float) -> float:
        """The leg's floor height at ``u`` along its axis (``slope``)."""
        pa, za, pb, zb = self.slope
        if abs(pb - pa) <= 1e-9:
            return za
        return za + (zb - za) * min(max((u - pa) / (pb - pa), 0.0), 1.0)

    def share(self, ends) -> Tuple[float, float]:
        """``slope`` as shares of the leg from ``ends[0]`` to ``ends[1]`` (as
        ``slope_share``)."""
        (x0, y0), (x1, y1) = ends
        u0, u1 = (x0, x1) if self.along_x else (y0, y1)
        pa, _za, pb, _zb = self.slope
        if abs(u1 - u0) < 1e-9:
            return 0.0, 1.0
        fa, fb = sorted(((pa - u0) / (u1 - u0), (pb - u0) / (u1 - u0)))
        return (fa, fb) if fb - fa > 1e-6 else (0.0, 1.0)

    @property
    def slot(self) -> Tuple[float, float, float, float]:
        """The opening cut in the room's ceiling, (x0, y0, x1, y1)."""
        w = self.hw + self.margin
        return _uv_rect(self.along_x, self.s0, self.s1, self.cross - w, self.cross + w)

    def z_at(self, s: float) -> float:
        """The deck's floor height at ``s`` along the leg."""
        if self.s1 - self.s0 <= 1e-9:
            return self.z0
        return self.z0 + (self.z1 - self.z0) * (s - self.s0) / (self.s1 - self.s0)


def bridge_layout(cor: CorridorSpec, rooms) -> Optional[BridgeLayout]:
    """The Bridge ``cor`` makes over the room ``cor.bridge`` names, or None
    when it can't make one: not a bridge, a stair (``steps`` != 0), the room
    missing or one of its own, a route that doesn't cross the room on exactly
    one leg (or turns inside it), a slot that doesn't fit (``MIN_MARGIN``
    within the room's ``LEDGE``, and at a doorway within that room's wall), a
    deck shorter than it is wide, or a deck less than the Slab over the
    room's ceiling. ``rooms`` maps room id
    to RoomSpec, as for ``corridor_route``. The builder builds from it and
    the layout plans with it, so the two agree."""
    if not cor.bridge or cor.steps != 0 or cor.bridge in (cor.from_room, cor.to_room):
        return None
    room = rooms.get(cor.bridge)
    if room is None:
        return None
    from .measures import SLAB
    route = corridor_route(cor, rooms)
    wps = list(route.waypoints)
    axes = list(route.axes)
    zs, _carry = _waypoint_zs(wps, None if route.carry < 0 else route.carry,
                              cor.from_z, cor.to_z)
    hw = cor.width / 2
    (rx0, ry0, _), (rx1, ry1, _) = room.bounds
    fp = (rx0, ry0, rx1, ry1)
    for i in range(1, len(wps) - 1):
        if _overlap_area(_bend_square(wps, i, hw), fp) > 0:
            return None
    hits = []
    for k in range(len(wps) - 1):
        ends = _leg_ends(wps, k, hw, zs)
        if ends is None:
            continue
        (ax, ay), (bx, by) = ends
        if axes[k]:
            rect = (min(ax, bx), ay - hw, max(ax, bx), ay + hw)
        else:
            rect = (ax - hw, min(ay, by), ax + hw, max(ay, by))
        if _overlap_area(rect, fp) > 0:
            hits.append((k, ends))
    if len(hits) != 1:
        return None
    k, ((ax, ay), (bx, by)) = hits[0]
    along_x = axes[k]
    ua, ub = (ax, bx) if along_x else (ay, by)
    c = ay if along_x else ax
    h_lo, h_hi = (rx0, rx1) if along_x else (ry0, ry1)
    c_lo, c_hi = (ry0, ry1) if along_x else (rx0, rx1)
    lo, hi = min(ua, ub), max(ua, ub)
    s0, s1 = max(lo, h_lo), min(hi, h_hi)

    # The leg's slope (step 260): from a door end's wall plane, not its door point
    # (``_wall_point``'s inset inside the room), as a ramp's (step 256), so the deck meets
    # the room's floor at a doorway; the grade caps (``layout.slope_run``) measure that run.
    pa, pb = ua, ub
    for wp, u, other in ((k, ua, ub), (k + 1, ub, ua)):
        if wp not in (0, len(wps) - 1):
            continue
        end = rooms.get(cor.from_room if wp == 0 else cor.to_room)
        if end is None:
            continue
        (ex0, ey0, _), (ex1, ey1, _) = end.bounds
        e_lo, e_hi = (ex0, ex1) if along_x else (ey0, ey1)
        plane = e_hi if other > u else e_lo
        if 0.0 < (plane - u) * (1.0 if other > u else -1.0) <= DOOR_TRIM_REACH:
            if wp == k:
                pa = plane
            else:
                pb = plane
    if (pb - pa) * (ub - ua) <= 1e-9:
        pa, pb = ua, ub
    slope = (pa, zs[k], pb, zs[k + 1])

    def z_leg(u):
        if abs(pb - pa) <= 1e-9:
            return zs[k]
        return zs[k] + (zs[k + 1] - zs[k]) * min(max((u - pa) / (pb - pa), 0.0), 1.0)

    margin = min(hw, (c - hw) - (c_lo + LEDGE * hw), (c_hi - LEDGE * hw) - (c + hw))
    end_kind = []
    for low, s, past in ((True, s0, h_lo > lo + 1e-6), (False, s1, h_hi < hi - 1e-6)):
        if past:
            end_kind.append("wall")
            continue
        # The deck ends at the leg's own end there: a doorway, or no bridge.
        wp = k if abs(s - ua) <= 1e-6 else k + 1
        if wp not in (0, len(wps) - 1):
            return None
        door = rooms.get(cor.from_room if wp == 0 else cor.to_room)
        if door is None:
            return None
        (dx0, dy0, _), (dx1, dy1, _) = door.bounds
        d_lo, d_hi = (dy0, dy1) if along_x else (dx0, dx1)
        margin = min(margin, (c - hw) - d_lo, d_hi - (c + hw))
        # The doorway sits a little inside its room's wall: the slot starts
        # at the wall, so the room's own floor stays whole.
        a_lo, a_hi = (dx0, dx1) if along_x else (dy0, dy1)
        if low:
            s0 = max(s0, a_hi)
        else:
            s1 = min(s1, a_lo)
        end_kind.append("door")
    if margin < MIN_MARGIN * hw - 1e-9 or s1 - s0 < 2 * hw - 1e-9:
        return None
    z0, z1 = z_leg(s0), z_leg(s1)
    ceiling = room.floor_z + room.height
    if min(z0, z1) - ceiling < SLAB - 1e-6:
        return None
    rail = min(max(RAIL_MIN, RAIL_SHARE * cor.height), cor.height / 2)
    return BridgeLayout(room=room.id, leg=k, along_x=along_x, cross=c, s0=s0, s1=s1,
                        z0=z0, z1=z1, hw=hw, margin=margin, ceiling=ceiling,
                        ends=(end_kind[0], end_kind[1]), rail=rail,
                        top=max(z0, z1) + cor.height, slope=slope)


def _bridge_slots(room: RoomSpec, spec: ZoneSpec):
    """The slots Bridges cut in ``room``'s ceiling (none for every room no
    corridor bridges, so those build exactly as before)."""
    bridging = [c for c in spec.corridors if c.bridge == room.id]
    if not bridging:
        return []
    rooms = {r.id: r for r in spec.rooms}
    out = []
    for c in bridging:
        bl = bridge_layout(c, rooms)
        if bl is not None:
            out.append(bl.slot)
    return out
