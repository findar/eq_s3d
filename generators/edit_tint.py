"""
generators/edit_tint.py
-----------------------
The shapes an edit's tint is drawn over (S-50-Req-2): ``edit_tint(doc, rooms, corridors)`` turns
a version's spec dict (``<name>.spec.json``) and an edit's Affected_Set into each touched room's
and corridor's own floor, for the page to fill (``web/src/scene.ts`` ``highlightEdit``).

    {"rooms":     {id: {"z": floor_z, "rings": [[[x, y], ...], ...]}},
     "corridors": {id: {"strips": [[[[lx, ly, lz], [rx, ry, rz]], ...], ...]}}}

A room's rings are its wall rings where the layout traced some (a graph layout's
``layout.rooms[id].outline``: the largest is its edge, the rest pillars), else its box (a classic
layout's or a city's room is the box it is built as). A corridor's strips are the floor it is
built along: one strip down its built line (``routing.built_line``: a route line or an angled
corridor's), else one per leg of its route, a wound leg down its wound line
(``routing.winding_legs``), a straight one as the leg grown by half the width (the bends covered,
as ``routing.route_footprint``). A strip is its sections in order, each the floor's left and right
edge with its height, so a ramp's tint follows its slope.

Pure: nothing is built or written. An id the spec doesn't know is left out.
"""

from __future__ import annotations

from typing import Any, Dict, List, Mapping, Optional, Sequence

from generators.routing import (built_line, corridor_route, path_zs, strip_corners, tunnel_for,
                                winding_legs)
from generators.zone_spec import ZoneSpec

__all__ = ["edit_tint", "room_rings", "corridor_strips"]

Point = Sequence[float]


def _box(room: Mapping[str, Any]) -> List[List[float]]:
    cx, cy = float(room["center_x"]), float(room["center_y"])
    hw, hd = float(room["width"]) / 2, float(room["depth"]) / 2
    return [[cx - hw, cy - hd], [cx + hw, cy - hd], [cx + hw, cy + hd], [cx - hw, cy + hd]]


def room_rings(doc: Mapping[str, Any], room: Mapping[str, Any]) -> List[List[List[float]]]:
    """``room``'s rings: the layout's wall rings when it traced any, else its box."""
    layout = doc.get("layout") if isinstance(doc.get("layout"), Mapping) else {}
    traced = ((layout.get("rooms") or {}).get(str(room.get("id"))) or {}).get("outline") or []
    rings = [[[float(x), float(y)] for x, y in ring] for ring in traced if len(ring) >= 3]
    return rings or [_box(room)]


def _strip(line: Sequence[Point], zs: Sequence[float], hw: float) -> Optional[List[List[List[float]]]]:
    corners = strip_corners(line, hw)
    if corners is None:
        return None
    return [[[l[0], l[1], z], [r[0], r[1], z]] for (l, r), z in zip(corners, zs)]


def _leg(p: Point, q: Point, zp: float, zq: float, hw: float) -> List[List[List[float]]]:
    """A straight axis-aligned leg grown by ``hw`` on every side (``route_footprint``'s
    rectangle, so the bends between legs are covered), as a two-section strip."""
    (x0, y0), (x1, y1) = (float(p[0]), float(p[1])), (float(q[0]), float(q[1]))
    length = max(abs(x1 - x0) + abs(y1 - y0), 1e-9)
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    lx, ly = -uy, ux
    a = (x0 - ux * hw, y0 - uy * hw)
    b = (x1 + ux * hw, y1 + uy * hw)
    return [[[a[0] + lx * hw, a[1] + ly * hw, zp], [a[0] - lx * hw, a[1] - ly * hw, zp]],
            [[b[0] + lx * hw, b[1] + ly * hw, zq], [b[0] - lx * hw, b[1] - ly * hw, zq]]]


def corridor_strips(spec: ZoneSpec, cor) -> List[List[List[List[float]]]]:
    """The strips of ``cor``'s floor (a ``CorridorSpec`` of ``spec``)."""
    from generators.geometry import MeshBuilder     # geometry imports routing
    rooms = {r.id: r for r in spec.rooms}
    hw = cor.width / 2
    rules = tunnel_for(cor, spec)
    line = built_line(cor, rooms, rules)
    if len(line) >= 2:
        strip = _strip(line, path_zs(line, cor.from_z, cor.to_z, hw), hw)
        if strip is not None:
            return [strip]
    route = corridor_route(cor, rooms)
    wps = list(route.waypoints)
    zs, _ = MeshBuilder._waypoint_zs(wps, None if route.carry < 0 else route.carry,
                                     cor.from_z, cor.to_z)
    wound = winding_legs(cor, rooms, rules)
    out = []
    for k in range(len(wps) - 1):
        leg = wound[k] if k < len(wound) else None
        strip = None
        if leg:
            n = len(leg) - 1
            strip = _strip(leg, [zs[k] + (zs[k + 1] - zs[k]) * i / n for i in range(n + 1)], hw)
        out.append(strip or _leg(wps[k], wps[k + 1], zs[k], zs[k + 1], hw))
    return out


def edit_tint(doc: Mapping[str, Any], rooms: Sequence[str] = (),
              corridors: Sequence[str] = ()) -> Dict[str, Dict[str, Any]]:
    """The tint of ``rooms`` and ``corridors`` (ids) on the spec dict ``doc``."""
    out: Dict[str, Dict[str, Any]] = {"rooms": {}, "corridors": {}}
    want_rooms = set(rooms)
    for r in doc.get("rooms") or ():
        if isinstance(r, Mapping) and r.get("id") in want_rooms:
            out["rooms"][str(r["id"])] = {"z": float(r.get("floor_z") or 0.0),
                                          "rings": room_rings(doc, r)}
    if corridors:
        spec = ZoneSpec.from_dict(dict(doc))
        want = set(corridors)
        for c in spec.corridors:
            if c.id in want:
                out["corridors"][c.id] = {"strips": corridor_strips(spec, c)}
    return out
