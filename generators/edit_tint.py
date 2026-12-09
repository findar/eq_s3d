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
as ``routing.route_footprint``) less every room's box on its level, so the tint is the hall's own
floor between the rooms and never a slab on a room's floor past a doorway (S-373-Req-2: the user,
2026-12-08, of the slabs a short hall's tint drew in the doorway, "this teal box"). A strip is its
sections in order, each the floor's left and right edge with its height, so a ramp's tint follows
its slope.

Pure: nothing is built or written. An id the spec doesn't know is left out.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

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


#: A room's box takes a leg's floor out where the room's floor is within this of the leg's (u).
LEVEL = 2.0
#: A piece of a leg thinner than this (u), left between two rooms' boxes, is dropped.
SLIVER = 0.5

Rect = Tuple[float, float, float, float]


def _minus(r: Rect, b: Rect) -> List[Rect]:
    """The rectangle ``r`` less ``b`` (both ``(x0, y0, x1, y1)``), as up to four rectangles."""
    x0, y0, x1, y1 = r
    bx0, by0, bx1, by1 = max(b[0], x0), max(b[1], y0), min(b[2], x1), min(b[3], y1)
    if bx0 >= bx1 or by0 >= by1:
        return [r]
    out = [(x0, y0, bx0, y1), (bx1, y0, x1, y1), (bx0, y0, bx1, by0), (bx0, by1, bx1, y1)]
    return [q for q in out if q[2] - q[0] > 1e-9 and q[3] - q[1] > 1e-9]


def _leg(p: Point, q: Point, zp: float, zq: float, hw: float,
         boxes: Sequence[Tuple[Rect, float]] = ()) -> List[List[List[List[float]]]]:
    """A straight axis-aligned leg grown by ``hw`` on every side (``route_footprint``'s
    rectangle, so the bends between legs are covered), less each room box in ``boxes``
    (``(rect, floor_z)``) whose floor is on the leg's level, as two-section strips (one per
    piece left, none when the rooms cover it); the height runs ``zp`` to ``zq`` along it."""
    (x0, y0), (x1, y1) = (float(p[0]), float(p[1])), (float(q[0]), float(q[1]))
    along_x = abs(x1 - x0) >= abs(y1 - y0)
    s0, s1 = (x0, x1) if along_x else (y0, y1)
    sign = 1.0 if s1 >= s0 else -1.0
    a, b = s0 - sign * hw, s1 + sign * hw          # the leg's ends along its axis, grown

    def z_at(s: float) -> float:
        span = b - a
        return zp if abs(span) < 1e-9 else zp + (zq - zp) * (s - a) / span

    pieces = [(min(x0, x1) - hw, min(y0, y1) - hw, max(x0, x1) + hw, max(y0, y1) + hw)]
    for rect, floor in boxes:
        # Where along the axis the leg's floor is within LEVEL of the room's: all of a flat
        # leg on its level, the stretch of a ramp that reaches it, else none.
        if abs(zq - zp) < 1e-9:
            if abs(zp - floor) > LEVEL:
                continue
            band = (-math.inf, math.inf)
        else:
            ends = sorted(a + (b - a) * (f - zp) / (zq - zp) for f in (floor - LEVEL, floor + LEVEL))
            band = (max(ends[0], min(a, b)), min(ends[1], max(a, b)))
            if band[0] >= band[1]:
                continue
        cut = ((max(rect[0], band[0]), rect[1], min(rect[2], band[1]), rect[3]) if along_x
               else (rect[0], max(rect[1], band[0]), rect[2], min(rect[3], band[1])))
        pieces = [piece for kept in pieces for piece in _minus(kept, cut)]
    out = []
    for px0, py0, px1, py1 in pieces:
        if min(px1 - px0, py1 - py0) < SLIVER:
            continue
        # Sections across the axis at the piece's two ends, in the leg's direction; left is the
        # side the axis turns to counter-clockwise (as before the cut).
        if along_x:
            ends = (px0, px1) if sign > 0 else (px1, px0)
            left, right = (py1, py0) if sign > 0 else (py0, py1)
            out.append([[[e, left, z_at(e)], [e, right, z_at(e)]] for e in ends])
        else:
            ends = (py0, py1) if sign > 0 else (py1, py0)
            left, right = (px0, px1) if sign > 0 else (px1, px0)
            out.append([[[left, e, z_at(e)], [right, e, z_at(e)]] for e in ends])
    return out


def _room_boxes(doc: Mapping[str, Any]) -> List[Tuple[Rect, float]]:
    """Each box room's box (``(x0, y0, x1, y1)``) with its floor height: a room whose tint is
    its box (``room_rings``: a classic layout's, a city's). A room the layout traced rings for
    (a graph layout's) isn't a box, so it cuts no leg."""
    layout = doc.get("layout") if isinstance(doc.get("layout"), Mapping) else {}
    traced = layout.get("rooms") or {}
    out = []
    for r in doc.get("rooms") or ():
        if not isinstance(r, Mapping) or (traced.get(str(r.get("id"))) or {}).get("outline"):
            continue
        (x0, y0), _, (x1, y1), _ = _box(r)
        out.append(((x0, y0, x1, y1), float(r.get("floor_z") or 0.0)))
    return out


def corridor_strips(spec: ZoneSpec, cor, boxes: Sequence[Tuple[Rect, float]] = ()
                    ) -> List[List[List[List[float]]]]:
    """The strips of ``cor``'s floor (a ``CorridorSpec`` of ``spec``); a straight leg less the
    room ``boxes`` on its level (``_room_boxes``)."""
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
        if strip:
            out.append(strip)
        else:
            out.extend(_leg(wps[k], wps[k + 1], zs[k], zs[k + 1], hw, boxes))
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
        boxes = _room_boxes(doc)
        for c in spec.corridors:
            if c.id in want:
                out["corridors"][c.id] = {"strips": corridor_strips(spec, c, boxes)}
    return out
