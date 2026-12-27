"""
generators/resize.py
--------------------
The resize ops (zone-generator-edits Req 2.7, archive decisions 6 and 7): ``widen_room``,
``narrow_room``, ``taller_room`` and ``lower_room`` change one room's box in a saved spec and
redraw what hangs off it, built in full.

``resize_room(doc, room, op, by)``:

1. Scales the room's box about its centre by the op's factor (``1 + by`` for widen and taller,
   ``1 - by`` for narrow and lower): width and depth, or height. Its floor stays put, and
   elevation is never relaxed.
2. Moves each touching corridor's end on the room out or in by its wall's shift, keeping the
   end's position along the wall. The corridor's other end stays.
3. Clamps by bisection to the largest factor between 1 and the one asked for that passes
   ``_check``: no new 3D overlap between the room or its corridors and anything else; each door
   half a corridor and 1 u inside its wall; each touching corridor's route kind, axes and leg
   directions the same; a ramp's grade at most max(0.5, its old grade); every stair's
   ``stair_layout`` and every Bridge's ``bridge_layout`` still there, ``cramped`` unchanged;
   no bent hall too short for its bends (each bend's square 0.5 u clear of its room's wall,
   or as clear as it was before the resize, where that was less);
   the room as tall as each touching corridor at its door. When nothing fits, it is refused.
   Where a size meets another hall with one of the room's own (step 189), or leaves a door off
   its shortened wall (step 191), that hall's door on the room slides along its wall instead, to
   the nearest place that passes every check, every other hall kept where it is (``_slides``);
   the note says how far it went. A straight hall may slide both its ends together, its far
   room's door with it, so it stays straight, and when a slide leaves another hall's door off
   the wall, that door slides in turn (step 197). A Z or U hall slides whole too, keeping its
   legs and so its stair's fit (step 207). Where the far room's wall has no room for the far
   door to go as far, the far door slides as far as it can, a straight hall bending into a Z
   (step 209), and a straight ramp bent so far that its far door can go the other way, as far
   as the jog its grade needs (step 220). A hall whose Bridge no longer fits slides too (step
   220). The note names the check failed just past the clamp, and where a door off the wall
   is that check, what stops it sliding. Each try copies only what the size moves and reuses
   each hall's doors and layouts already worked out at that size and slide (step 213), so a
   deep search stays quick.
4. Re-dresses the rooms (``wall_styles.apply_walls`` / ``apply_walls_by_finish``, then
   ``room_layouts.apply_features``, at ``rooms_seed or seed``), keeping each corridor's saved
   Transition look where its form is the same. Every room draws from its own stream, so a room
   whose doors and Bridge slots didn't move draws exactly what it had.
5. Works out the Affected_Set from the spec alone: the room, its corridors, every room whose
   ``geometry._door_openings``, ``_bridge_slots`` or ``room_mouths`` changed, and every corridor
   whose ``bridge_layout``, ``stair_layout``, mouth or junction (``routing.junctions``, S-430)
   changed. Task 2 measured that prediction against the built triangles of 162 resizes.
6. Carries the room's regions with it (step 250, ``_carry``): a flood is fitted to the room
   again as ``semantics`` floods one, any other region in the room keeps its place in the
   room's box, and a lava pool is seated again (``semantics.place_lava``, after the walls and
   before the Features, as the build seats one) in the room and in every room whose doors
   moved or whose pit the size now reaches. A water column's region follows its stairwell
   (``layout.move_shaft_regions``). A size that leaves a pool no place clamps by bisection to
   the largest whole share under it that seats every pool, the note naming the pool (step
   255, ``_pool_clamp``); only when none does is it refused.

Pure: the input dict is never changed and nothing is built.
"""

from __future__ import annotations

import copy
import dataclasses
import json
import math
import re
from dataclasses import replace
from types import SimpleNamespace
from typing import Any, Callable, Dict, List, Mapping, NamedTuple, Optional, Sequence, Tuple

from generators import geometry as geo
from generators.routing import DOOR_INSET, corridor_route, junctions, route_footprint
from generators.zone_spec import ZoneSpec

__all__ = ["OPS", "ResizeResult", "factor", "fit", "redress", "resize_room"]

#: op -> (verb, past tense, what it scales).
OPS = {"widen_room": ("widen", "widened", "plan"), "narrow_room": ("narrow", "narrowed", "plan"),
       "taller_room": ("heighten", "heightened", "height"),
       "lower_room": ("lower", "lowered", "height")}

#: The steepest ramp a resize may make, unless the corridor was steeper already (the layout's
#: ``max_grade``).
MAX_GRADE = 0.5
#: How far a corridor end may sit in from its room's wall (the layout insets ends by 2 u).
_ON_WALL = 2.5
#: A door keeps this much wall each side of it.
_DOOR_MARGIN = 1.0
#: A bend stands this clear of its rooms' walls, as the layout leaves it (``_room_gap``).
_BEND_SPARE = 0.5
#: Bisection steps between 1 and the factor asked for.
_STEPS = 14
#: A clamp this close to 1 is no change at all: refused.
_NO_CHANGE = 0.01
#: How far apart the places a door may slide to are (step 189).
_SLIDE_STEP = 1.0
#: The check a moved hall that meets another hall fails (``_scaled``).
_OVERLAP = re.compile(r"(\S+) would overlap (\S+)")
#: The check a door left off its shortened wall fails (``_scaled``, step 191).
_OFF_WALL = re.compile(r"(\S+)'s door would come off the wall")
#: The check a hall whose Bridge's slot no longer fits fails (``_scaled``, step 220).
_NO_BRIDGE = re.compile(r"(\S+)'s bridge would no longer fit")
#: The route kinds whose two doors are on walls along one axis, so the hall may slide whole
#: (``_slides``): straight (step 197), Z and U (step 207). An L's far door is on a wall square
#: to its near one, so it slides its near end only, the bend going with it.
_WHOLE = ("straight", "z", "u")
#: A number in a check's words (``_fit``: a ramp's grade).
_NUM = re.compile(r"[\d.]+")
#: What a corridor's Transition keeps from the saved spec when re-dressing leaves its form.
_LOOK = ("floor_material", "wall_material", "ceiling_material", "rough", "material")
_EPS = 1e-6


class ResizeResult(NamedTuple):
    """``doc``: the edited spec dict (the input unchanged when ``applied`` is False).
    ``affected``: ``{rooms, corridors}``, in the spec's order. ``notes``: one line, the size asked
    for and the size applied, or why nothing fits."""
    doc: Dict[str, Any]
    applied: bool
    affected: Dict[str, List[str]]
    notes: List[str]


def factor(op: str, by: float) -> float:
    """The scale factor of ``op`` for ``by`` (archive decision 7): ``1 + by`` grows, ``1 - by``
    shrinks."""
    return 1.0 + by if op in ("widen_room", "taller_room") else 1.0 - by


# ---------------------------------------------------------------------------
# The checks
# ---------------------------------------------------------------------------

def _wall_of(room, x: float, y: float) -> Optional[str]:
    (x0, y0, _), (x1, y1, _) = room.bounds
    d = {"W": abs(x - x0), "E": abs(x - x1), "S": abs(y - y0), "N": abs(y - y1)}
    side = min(d, key=d.get)
    return side if d[side] <= _ON_WALL else None


def _carry_run(cor, route) -> float:
    """The run the rise is spread over, as the layout caps it (``layout.slope_run``, step 260):
    a Z or U route's middle leg less the corridor's width, a straight route's leg between its
    rooms' wall planes, an L's longest leg less its door's run-out and its bend square."""
    from generators.layout import slope_run
    return slope_run(route, cor.width)


def _bend_room(cor, route) -> float:
    """How far a bent hall's bends stand clear of its two rooms' walls (u): a bend is a square
    as wide as the hall, and its end leg starts ``DOOR_INSET`` inside its room. Under 0 the
    square runs past the wall, which cuts the bend's own outer wall away."""
    ends = (route.waypoints[:2], route.waypoints[-2:])
    return min(math.dist(p, q) for p, q in ends) - DOOR_INSET - cor.width / 2


def _too_short_for_bends(cor, before, after) -> bool:
    """Whether a resize that turns route ``before`` into ``after`` leaves the hall bent with a
    bend nearer a wall than ``_BEND_SPARE``, and nearer than it was. A straight route has no
    bend, so one bent into a Z (step 209) is held to the whole spare."""
    if len(after.axes) == 1:
        return False
    least = _BEND_SPARE
    if len(before.axes) > 1:
        least = min(least, _bend_room(cor, before))
    return _bend_room(cor, after) < least - _EPS


def _boxes_hit(a, b) -> bool:
    return all(min(a[i + 3], b[i + 3]) - max(a[i], b[i]) > 0.01 for i in range(3))


def _boxes(spec: ZoneSpec, only: Optional[Sequence[str]] = None) -> Dict[str, list]:
    """Every room's and corridor's 3D boxes, by ``R:<id>`` / ``C:<id>`` (or only those of
    ``only``)."""
    rooms = {r.id: r for r in spec.rooms}
    out = {}
    for r in spec.rooms:
        if only is None or "R:" + r.id in only:
            (x0, y0, z0), (x1, y1, z1) = r.bounds
            out["R:" + r.id] = [(x0, y0, z0, x1, y1, z1)]
    for c in spec.corridors:
        if only is None or "C:" + c.id in only:
            zlo, zhi = min(c.from_z, c.to_z), max(c.from_z, c.to_z) + c.height
            out["C:" + c.id] = [(x0, y0, zlo, x1, y1, zhi) for x0, y0, x1, y1
                                in route_footprint(corridor_route(c, rooms), c.width / 2)]
    return out


def _clashes(spec: ZoneSpec, ids: Sequence[str], rest: Optional[Dict[tuple, Any]] = None) -> set:
    """The overlapping pairs that involve any element of ``ids``. With ``rest`` (``_scaled``'s)
    every other element's boxes are worked out once: a try changes only ``ids``."""
    if rest is None:
        els = _boxes(spec)
    else:
        if ("boxes",) not in rest:
            rest[("boxes",)] = {k: v for k, v in _boxes(spec).items() if k not in ids}
        els = {**rest[("boxes",)], **_boxes(spec, ids)}
    hull = {k: [min(x[i] for x in v) for i in range(3)] + [max(x[i] for x in v) for i in range(3, 6)]
            for k, v in els.items() if v}
    out = set()
    for a in ids:
        for b, bb in els.items():
            if (a != b and b in hull and a in hull and _boxes_hit(hull[a], hull[b])
                    and any(_boxes_hit(x, y) for x in els[a] for y in bb)):
                out.add(tuple(sorted((a, b))))
    return out


def _layouts(spec: ZoneSpec, cids=None) -> Dict[str, Tuple[Any, Any]]:
    """Each corridor's (stair_layout, bridge_layout), or only those of ``cids``."""
    rooms = {r.id: r for r in spec.rooms}
    return {c.id: (geo.stair_layout(c, rooms), geo.bridge_layout(c, rooms) if c.bridge else None)
            for c in spec.corridors if cids is None or c.id in cids}


class _Before(NamedTuple):
    ends: Dict[Tuple[str, str], str]     # (corridor id, "from"/"to") -> the wall it's on
    routes: Dict[str, Any]
    clashes: set
    layouts: Dict[str, Tuple[Any, Any]]
    ids: List[str]
    doors: Dict[Tuple[str, str], Tuple[str, str, float, float]]     # ``_doors``


def _doors(spec: ZoneSpec, cids: Sequence[str]) -> Dict[Tuple[str, str], Tuple[str, str, float, float]]:
    """The doors of corridors ``cids`` as built, on both their rooms (step 191):
    ``(corridor id, "from"/"to") -> (room id, side, c0, c1)``.

    Read without the halls' route lines (``CorridorSpec.path``): a size tried moves rooms
    under lines measured for the old ones, which the dressing measures again, and since step
    263 a door is cut where its line crosses the wall. A line runs opening to opening, so the
    route's own door stands for it here, before and after alike."""
    spec = SimpleNamespace(rooms=spec.rooms, winding=getattr(spec, "winding", 1.0),
                           corridors=[replace(c, path=[]) if c.path else c for c in spec.corridors])
    rooms = {r.id: r for r in spec.rooms}
    out = {}
    openings: Dict[str, list] = {}     # each room's, read once
    for c in spec.corridors:
        if c.id in cids:
            for end in ("from", "to"):
                room = rooms.get(getattr(c, f"{end}_room"))
                if room is None:
                    continue                    # the entryway's dead end (step 346)
                if room.id not in openings:
                    openings[room.id] = geo._corridor_openings(room, spec)
                for c2, end2, side, c0, c1, *_ in openings[room.id]:
                    if (c2.id, end2) == (c.id, end):
                        out[(c.id, end)] = (room.id, side, c0, c1)
    return out


def _before(spec: ZoneSpec, rid: str) -> _Before:
    rooms = {r.id: r for r in spec.rooms}
    room = rooms[rid]
    touching = [c for c in spec.corridors if rid in (c.from_room, c.to_room)
                and c.from_room != c.to_room]
    ends = {}
    for c in touching:
        for end in ("from", "to"):
            if getattr(c, f"{end}_room") == rid:
                side = _wall_of(room, getattr(c, f"{end}_x"), getattr(c, f"{end}_y"))
                if side is None:
                    raise ValueError(f"{c.id} doesn't end on a wall of {rid}")
                ends[(c.id, end)] = side
    ids = ["R:" + rid] + ["C:" + c.id for c in touching]
    return _Before(ends, {c.id: corridor_route(c, rooms) for c in touching},
                   _clashes(spec, ids), _layouts(spec), ids, _doors(spec, [c.id for c in touching]))


#: A door slid along its wall: ((corridor id, "from"/"to"), how far, + is east or north, and how
#: far the hall's far end slides along its own wall: 0 alone, as far for the hall slid whole
#: and kept to its shape (steps 197 and 207), less where its far door would come off the far
#: room's wall (step 209)).
Slide = Tuple[Tuple[str, str], float, float]


def _ramp_jog(cor, route) -> float:
    """The shortest jog a straight ramp bent into a Z keeps its grade on (step 220), or 0 for
    any other hall: a Z climbs on its jog less the hall's width (``_carry_run``), at most
    max(``MAX_GRADE``, the grade it had)."""
    dz = abs(cor.to_z - cor.from_z)
    if route.kind != "straight" or cor.steps != 0 or dz <= 0.01:
        return 0.0
    old = dz / max(_carry_run(cor, route), _EPS)
    return cor.width + dz / max(MAX_GRADE, old)


def _bent(off: float, far: float) -> bool:
    """Whether a slide moves the hall's far end only part of the way (step 209)."""
    return abs(far) > _EPS and abs(far - off) > _EPS


def _form(slide: Slide) -> int:
    """A slide's form: 0 the door alone, 1 the hall whole, 2 its far door part of the way."""
    _key, off, far = slide
    return 2 if _bent(off, far) else 1 if abs(far) > _EPS else 0


def _trial(base: ZoneSpec, rid: str, cids) -> ZoneSpec:
    """A copy of ``base`` to try one size on (step 213): room ``rid`` and corridors ``cids``, the
    only ones ``_scaled`` changes, are copies of their own; everything else is shared with
    ``base``, read and never changed. A full copy of the saved spec per try was nine tenths of a
    slide search's time."""
    spec = copy.copy(base)
    spec.rooms = [copy.copy(r) if r.id == rid else r for r in base.rooms]
    spec.corridors = [copy.copy(c) if c.id in cids else c for c in base.corridors]
    return spec


def _scaled(doc: Mapping[str, Any], rid: str, op: str, s: float, before: _Before,
            anchor: Optional[str] = None, slides: Sequence[Slide] = (),
            base: Optional[ZoneSpec] = None, rest: Optional[Dict[tuple, Any]] = None
            ) -> Tuple[ZoneSpec, str]:
    """The spec with room ``rid`` scaled by ``s`` and its corridor ends moved, and the first
    check it fails ("" when it passes). A plan scale grows or shrinks about the room's middle,
    or with ``anchor`` (a side, "N"/"E"/"S"/"W") keeps that wall where it stands: an outdoor
    dungeon's entrance room keeps the wall the Tunnel meets (step 175). ``slides`` move corridor
    ends along their walls as well (step 189), each on a hall of its own, the far end along the
    same axis by the slide's own ``far`` (steps 197 and 209). A straight hall whose far end
    slides only part of the way may bend into a Z, its two stubs running as its one leg did
    (step 209). With ``base`` (``doc`` as a spec, never changed) the spec is a ``_trial`` of it,
    sharing what the size doesn't change; else a copy of ``doc`` of its own. ``rest`` keeps each
    hall's doors and its stair and Bridge layouts by the size and that hall's own slide, all they
    hang on: each reads the hall's own ends and the rooms, and a slide moves only the hall it
    names."""
    spec = (_trial(base, rid, before.routes) if base is not None
            else ZoneSpec.from_dict(copy.deepcopy(dict(doc))))
    rooms = {r.id: r for r in spec.rooms}
    room = rooms[rid]
    old_top = room.floor_z + room.height
    hw0, hd0 = room.width / 2, room.depth / 2
    if OPS[op][2] == "plan":
        room.width, room.depth = room.width * s, room.depth * s
    else:
        room.height = room.height * s
    dw, dd = room.width / 2 - hw0, room.depth / 2 - hd0
    sx = {"W": dw, "E": -dw}.get(anchor, 0.0) if OPS[op][2] == "plan" else 0.0
    sy = {"S": dd, "N": -dd}.get(anchor, 0.0) if OPS[op][2] == "plan" else 0.0
    room.center_x, room.center_y = room.center_x + sx, room.center_y + sy
    by_id = {c.id: c for c in spec.corridors}
    moves = {key: (off, far) for key, off, far in slides}
    bent = {key[0] for key, off, far in slides if _bent(off, far)}
    for (cid, end), side in before.ends.items():
        c = by_id[cid]
        off, far_off = moves.get((cid, end), (0.0, 0.0))
        along = "y" if side in "EW" else "x"
        # The entryway (step 346) goes with its wall whole, its dead end with it.
        ends = (end, "to") if getattr(c, "entryway", "") and end == "from" else (end,)
        for e in ends:
            if side in "EW":
                setattr(c, f"{e}_x", getattr(c, f"{e}_x") + (dw if side == "E" else -dw) + sx)
            else:
                setattr(c, f"{e}_y", getattr(c, f"{e}_y") + (dd if side == "N" else -dd) + sy)
            setattr(c, f"{e}_{along}", getattr(c, f"{e}_{along}") + off)
        if far_off:
            far = "to" if end == "from" else "from"
            setattr(c, f"{far}_{along}", getattr(c, f"{far}_{along}") + far_off)
        need = getattr(c, f"{end}_z") + c.height
        if room.floor_z + room.height < min(need, old_top) - 0.01:
            return spec, f"the room would be lower than {cid}"
    # Each door as built (step 191), on its end leg's line: a straight route's one leg runs on
    # its from end's line, so a to end slid within the route's slack leaves the door in place,
    # and a from end slid moves the door on the far room too (judged only where it moved).
    if rest is None:
        doors = _doors(spec, list(before.routes))
    else:
        doors = {}
        for c in spec.corridors:
            if c.id in before.routes:
                key = ("doors", s, c.id, moves.get((c.id, "from")), moves.get((c.id, "to")))
                if key not in rest:
                    # A door reads its own hall and the rooms only.
                    rest[key] = _doors(SimpleNamespace(rooms=spec.rooms, corridors=[c]), [c.id])
                doors.update(rest[key])
    for (cid, end), (r, side, c0, c1) in doors.items():
        if r != rid and before.doors.get((cid, end)) == (r, side, c0, c1):
            continue
        (x0, y0, _), (x1, y1, _) = rooms[r].bounds
        lo, hi = (y0, y1) if side in "EW" else (x0, x1)
        if c0 - _DOOR_MARGIN < lo or c1 + _DOOR_MARGIN > hi:
            return spec, f"{cid}'s door would come off the wall"
    for cid, r0 in before.routes.items():
        c = by_id[cid]
        r1 = corridor_route(c, rooms)
        # A straight hall bent into a Z (step 209): each stub runs as its one leg did.
        legs = [(0, 0), (0, 2)] if (cid in bent and r0.kind == "straight" and r1.kind == "z"
                                    and r1.axes[0] == r0.axes[0]) else None
        if legs is None and (r0.kind, r0.axes) != (r1.kind, r1.axes):
            return spec, f"{cid} would route another way"
        for k0, k1 in legs or [(k, k) for k in range(len(r1.axes))]:
            for i in (0, 1):
                p = r0.waypoints[k0 + 1][i] - r0.waypoints[k0][i]
                q = r1.waypoints[k1 + 1][i] - r1.waypoints[k1][i]
                if abs(p) > 0.5 and p * q <= 0:
                    return spec, f"{cid} would turn round"
        # The layout keeps two rooms a hall's width and 1 u apart (``_room_gap``).
        if _too_short_for_bends(c, r0, r1):
            return spec, f"{cid} would be too short for its bends"
        dz = abs(c.to_z - c.from_z)
        if c.steps == 0 and dz > 0.01:
            old = dz / max(_carry_run(c, r0), _EPS)
            new = dz / max(_carry_run(c, r1), _EPS)
            if new > max(MAX_GRADE, old) + 1e-6:
                return spec, f"{cid}'s ramp would be too steep (grade {new:.2f})"
    if rest is None:
        after = _layouts(spec)
    else:
        after = {}
        for c in spec.corridors:
            key = (s, c.id, moves.get((c.id, "from")), moves.get((c.id, "to")))
            if key not in rest:
                rest[key] = _layouts(spec, (c.id,))[c.id]
            after[c.id] = rest[key]
    for cid, (st0, br0) in before.layouts.items():
        st1, br1 = after[cid]
        if st0 is not None and (st1 is None or st1.cramped != st0.cramped):
            return spec, f"{cid}'s stair would no longer fit"
        if br0 is not None and br1 is None:
            return spec, f"{cid}'s bridge would no longer fit"
    new = _clashes(spec, before.ids, rest) - before.clashes
    if new:
        a, b = sorted(new)[0]
        return spec, f"{a[2:]} would overlap {b[2:]}"
    return spec, ""


def _slides(spec: ZoneSpec, rid: str, op: str, s: float, before: _Before, why: str,
            anchor: Optional[str], taken: Sequence[str] = (), jogs: bool = False) -> List[Slide]:
    """The slides to try when size ``s`` fails ``why``: where one of the room's own halls would
    meet another hall (step 189), its door would come off the shortened wall (step 191), or its
    Bridge would no longer fit (step 220), that
    hall's door on the room moved along its wall by whole ``_SLIDE_STEP`` s, nearest first, as
    far as the wall at that size has room for the door. A straight hall also slides both its
    ends together at each place, after its one end (step 197): its built door runs on its
    ``from`` end's line, so a ``to`` end slid alone leaves that door where it was, and past the
    route's slack it turns into a Z. A Z or U hall does too (step 207): its doors are on walls
    along one axis, so both slid together keep every leg as it was, where one end alone
    lengthens or shortens its middle leg, which carries its stair (a stair tower's two lanes
    fill that leg exactly). Where the whole hall slid that far would take its far door off the
    far room's wall, its far end slides as far as that wall has room for, by whole
    ``_SLIDE_STEP`` s, after the slide of both (step 209): a straight hall bends into a Z, and a
    Z or U hall's middle leg grows or shrinks, the checks holding each to its stair's fit and
    its ramp's grade. A straight ramp bent into a Z climbs on its jog, so its far end also
    slides the nearest whole step that leaves the jog as long as its grade needs, the other way
    where it must (step 220): those slides alone with ``jogs``, the rest without, so a search
    tries them last. Halls in ``taken`` have slid already and slide no more."""
    ids = {c.id for c in spec.corridors}
    m = _OVERLAP.fullmatch(why)
    if m is not None and m[1] in ids and m[2] in ids:
        halls = tuple(h for h in (m[1], m[2]) if h not in taken)
    elif ((m := _OFF_WALL.fullmatch(why) or _NO_BRIDGE.fullmatch(why)) is not None
          and m[1] in ids and m[1] not in taken):
        halls = (m[1],)
    else:
        return []
    room = {r.id: r for r in spec.rooms}[rid]
    by_id = {c.id: c for c in spec.corridors}
    plan = OPS[op][2] == "plan"
    w, d = (room.width * s, room.depth * s) if plan else (room.width, room.depth)
    sx = {"W": (w - room.width) / 2, "E": -(w - room.width) / 2}.get(anchor, 0.0) if plan else 0.0
    sy = {"S": (d - room.depth) / 2, "N": -(d - room.depth) / 2}.get(anchor, 0.0) if plan else 0.0
    out = []
    for (cid, end), side in before.ends.items():
        if cid not in halls:
            continue
        c = by_id[cid]
        whole = before.routes[cid].kind in _WHOLE
        far_lo = far_hi = 0.0
        far_door = before.doors.get((cid, "to" if end == "from" else "from"))
        if whole and far_door is not None:
            r, fside, f0, f1 = far_door
            (x0, y0, _), (x1, y1, _) = {q.id: q for q in spec.rooms}[r].bounds
            wlo, whi = (y0, y1) if fside in "EW" else (x0, x1)
            far_lo, far_hi = wlo + _DOOR_MARGIN - f0, whi - _DOOR_MARGIN - f1
        if side in "EW":
            cross, centre, half = getattr(c, f"{end}_y"), room.center_y + sy, d / 2
        else:
            cross, centre, half = getattr(c, f"{end}_x"), room.center_x + sx, w / 2
        room_for = half - c.width / 2 - _DOOR_MARGIN
        lo, hi = centre - room_for - cross, centre + room_for - cross
        jog = _ramp_jog(c, before.routes[cid])
        far_at = getattr(c, ("to" if end == "from" else "from") + ("_y" if side in "EW" else "_x"))
        k = 1
        while k * _SLIDE_STEP <= max(-lo, hi):
            for o in (k * _SLIDE_STEP, -k * _SLIDE_STEP):
                if not lo <= o <= hi:
                    continue
                if not jogs:
                    out.append(((cid, end), o, 0.0))
                if whole:
                    if not jogs:
                        out.append(((cid, end), o, o))
                    if not far_lo <= o <= far_hi:
                        room_far = far_hi if o > 0 else far_lo
                        far = (1 if o > 0 else -1) * (abs(room_far) // _SLIDE_STEP) * _SLIDE_STEP
                        if far * o > 0 and not jogs:
                            out.append(((cid, end), o, far))
                        if jog and jogs:
                            # A straight ramp bent into a Z climbs on its jog (step 220): its
                            # far door goes the nearest whole step that leaves the jog long
                            # enough for the ramp's grade, the other way where it must.
                            gap = cross + o - far_at
                            fits = [f for f in (math.floor((gap - jog) / _SLIDE_STEP) * _SLIDE_STEP,
                                                math.ceil((gap + jog) / _SLIDE_STEP) * _SLIDE_STEP)
                                    if far_lo <= f <= far_hi and abs(f) > _EPS
                                    and abs(f - o) > _EPS and (far * o <= 0 or abs(f - far) > _EPS)]
                            if fits:
                                out.append(((cid, end), o, min(fits, key=abs)))
            k += 1
    return sorted(out, key=lambda sl: abs(sl[1]))


def _fit(doc: Mapping[str, Any], rid: str, op: str, want: float,
         check: Optional[Callable[[ZoneSpec], str]] = None, anchor: Optional[str] = None
         ) -> Tuple[Optional[ZoneSpec], float, str, Tuple[Slide, ...]]:
    """``fit``, and the doors slid to pass, in turn (none when none was)."""
    base = ZoneSpec.from_dict(copy.deepcopy(dict(doc)))
    before = _before(base, rid)
    rest: Dict[tuple, Any] = {}

    def scaled(s: float, slides: Tuple[Slide, ...] = ()) -> Tuple[ZoneSpec, str]:
        spec, why = _scaled(doc, rid, op, s, before, anchor, slides, base, rest)
        if not why and check is not None:
            why = check(spec)
        return spec, why

    def slides_for(s: float, why: str, taken: Sequence[str], jogs: bool = False) -> List[Slide]:
        # The same failure at the same size offers the same slides, whatever slid before.
        key = ("slides", s, why, frozenset(taken), jogs)
        if key not in rest:
            rest[key] = _slides(base, rid, op, s, before, why, anchor, taken, jogs)
        return rest[key]

    def own(s: float, slides: Tuple[Slide, ...]) -> ZoneSpec:
        # The size kept, as a spec of its own (a try shares most of ``base``).
        return _scaled(doc, rid, op, s, before, anchor, slides)[0]

    def turn(s: float, done: Tuple[Slide, ...], why: str
             ) -> Tuple[Optional[Tuple[ZoneSpec, Tuple[Slide, ...]]], str]:
        # The nearest slide of the hall ``why`` names that passes; failing that, the nearest one
        # that leaves only another hall to slide, and that hall's slide in turn (step 197). The
        # nearest such slide of each form (the door alone, the hall whole, its far door part of
        # the way: step 209) is followed, nearest first, till one passes. Last, a straight
        # ramp's far door slid as far as its jog's grade needs (step 220). When none passes, the
        # check that stops the slides (step 220): the nearest slide's that hands nothing on and
        # isn't ``why`` again, else the first followed slide's own.
        taken = [sl[0][0] for sl in done]
        onward: Dict[int, Tuple[Slide, str]] = {}
        stop = ""
        for slide in slides_for(s, why, taken):
            cand, fails = scaled(s, done + (slide,))
            if not fails:
                return (cand, done + (slide,)), ""
            form = _form(slide)
            if form in onward and stop:
                continue
            if slides_for(s, fails, taken + [slide[0][0]]):
                onward.setdefault(form, (slide, fails))
            elif not stop and fails != why:
                stop = fails
        deep = ""
        for slide, fails in sorted(onward.values(), key=lambda o: (abs(o[0][1]), _form(o[0]))):
            got, deeper = turn(s, done + (slide,), fails)
            if got is not None:
                return got, ""
            deep = deep or deeper
        for slide in slides_for(s, why, taken, jogs=True):
            cand, fails = scaled(s, done + (slide,))
            if not fails:
                return (cand, done + (slide,)), ""
        return None, stop or deep

    def slid(s: float) -> Tuple[ZoneSpec, str, Tuple[Slide, ...]]:
        spec, why = scaled(s)
        if why:
            got, stop = turn(s, (), why)
            if got is not None:
                return got[0], "", got[1]
            if stop and _OFF_WALL.fullmatch(why):
                # A door off the wall says what stops it sliding (step 220).
                why = f"{why}, and no slide frees it: {stop}"
        return spec, why, ()

    spec, why, slides = slid(want)
    if not why:
        return own(want, slides), want, "", slides
    lo, hi, best, best_slide, stop = 1.0, want, None, (), why
    for _ in range(_STEPS):
        mid = (lo + hi) / 2
        cand, fails, sl = slid(mid)
        if fails:
            hi, stop = mid, fails
        else:
            lo, best, best_slide = mid, cand, sl
    # The check that stops it is the one failed just past the clamp (step 209: a Bridge that no
    # longer fits past 4%, where ``want`` fails on a door), worded as ``want``'s where it is the
    # same check.
    if _NUM.sub("", stop) == _NUM.sub("", why):
        stop = why
    if best is None or abs(lo - 1.0) < _NO_CHANGE:
        return None, 1.0, stop, ()
    return own(lo, best_slide), lo, stop, best_slide


def fit(doc: Mapping[str, Any], rid: str, op: str, want: float,
        check: Optional[Callable[[ZoneSpec], str]] = None, anchor: Optional[str] = None
        ) -> Tuple[Optional[ZoneSpec], float, str]:
    """``(spec, factor, why)``: the spec at the largest factor between 1 and ``want`` that passes
    every check (``factor == want`` and ``why == ""`` when ``want`` does), or ``(None, 1.0, why)``
    when nothing does. ``why`` is the check failed just past the clamp (``want``'s words where
    it is the same check). ``check`` (the scaled spec -> why it fails, "" when it passes) is one
    more, after the others: an outdoor dungeon's hill.
    ``anchor``: the wall a plan scale keeps in place (``_scaled``). A size whose moved hall
    would meet another, or whose door would come off the wall, slides that hall's door along its
    wall (``_slides``, steps 189 and 191)."""
    return _fit(doc, rid, op, want, check, anchor)[:3]


# ---------------------------------------------------------------------------
# Re-dressing and the Affected_Set
# ---------------------------------------------------------------------------

def redress(spec: ZoneSpec) -> None:
    """Draw every room's walls and features again, as the plan did (a spec with no grown layout
    has none to draw). Each corridor keeps its saved Transition look where its form is the same,
    so re-dressing an unchanged spec changes nothing."""
    if spec.layout is None or "walls" not in spec.layout:
        return
    from generators.room_layouts import apply_features
    from generators.stonework import add_stone_materials
    from generators.wall_styles import PLAN_RULES, apply_walls, apply_walls_by_finish, load_styles
    old = {c.id: c.transition for c in spec.corridors}
    seed = spec.rooms_seed if spec.rooms_seed is not None else spec.seed
    if spec.layout["walls"] == PLAN_RULES:
        apply_walls_by_finish(spec, seed)
    else:
        apply_walls(spec, load_styles()[spec.layout["walls"]], seed)
    apply_features(spec, "", seed, spec.layout.get("features", "normal"))
    add_stone_materials(spec)
    for c in spec.corridors:
        t0, t1 = old.get(c.id), c.transition
        if t0 is not None and t1 is not None and t0.form == t1.form:
            for k in _LOOK:
                setattr(t1, k, getattr(t0, k))


def _affected(old: ZoneSpec, new: ZoneSpec, rid: str) -> Dict[str, List[str]]:
    from .textures.recipes import plain_rock
    rooms_new = {r.id: r for r in new.rooms}
    # A rough passage's mouth splays into its room's wall (S-392-Req-1): where a room's new
    # walls change it, the passage is rebuilt with them, and where a passage's new form gives
    # or takes one (S-416: graph16 seed 2, widening room_9 shortens corr_6 past its Seam, and
    # the passage, rough end to end now, splays into room_6's wall), the room is too.
    room_mouths_old = {r.id: geo.room_mouths(r, old) for r in old.rooms}
    room_mouths_new = {r.id: geo.room_mouths(r, new) for r in new.rooms}
    # A room whose own spec the dressing changed is rebuilt too: a pillared room's roof stands
    # a SLAB under what stands over it (S-436's lift, ``semantics.pillar_lift``), so a room
    # widened over it lowers it (tomb seed 4 since S-455 task 9: widening room_1 over the
    # entrance, room_0, took room_0's lift away, its doors and walls unchanged).
    rooms = [r.id for r in old.rooms
             if r.id == rid
             or dataclasses.asdict(r) != dataclasses.asdict(rooms_new[r.id])
             or geo._door_openings(r, old) != geo._door_openings(rooms_new[r.id], new)
             or geo._bridge_slots(r, old) != geo._bridge_slots(rooms_new[r.id], new)
             or room_mouths_old[r.id] != room_mouths_new[r.id]]
    before, after = _layouts(old), _layouts(new)
    mouths_old, mouths_new = ({k: v for m in ms.values() for k, v in m.items()}
                              for ms in (room_mouths_old, room_mouths_new))
    # A junction (S-430-Req-2) is built from both its passages: where one moves, the square
    # moves on the other too, whose legs stop at its edges (S-432 task 10: narrowing graph16
    # seed 2's room_2 moved corr_14, and with it the square where corr_3 crosses it).
    joints_old, joints_new = _joints(old), _joints(new)
    corridors = [c.id for c in old.corridors
                 if rid in (c.from_room, c.to_room) or before[c.id] != after[c.id]
                 or any(mouths_old.get((c.id, e)) != mouths_new.get((c.id, e)) for e in ("from", "to"))
                 or joints_old.get(c.id) != joints_new.get(c.id)
                 # A dark passage's cut corners lie in its rooms' walls and carry their
                 # pictures on (S-502-Req-3), so they move where such a wall is rebuilt.
                 or (plain_rock(c.wall_material) != c.wall_material
                     and any(end in rooms for end in (c.from_room, c.to_room)))]
    return {"rooms": rooms, "corridors": corridors}


def _joints(spec: ZoneSpec) -> Dict[str, List[Any]]:
    """Each corridor's junctions in ``spec`` (``routing.junctions``): corridor id -> the
    junctions it takes part in, as built (partner, square, floor, legs, axes)."""
    out: Dict[str, List[Any]] = {}
    for j in junctions(spec):
        for cid in j.ids:
            out.setdefault(cid, []).append((j.ids, tuple(round(v, 6) for v in j.square),
                                            round(j.z, 6), j.legs, j.axes))
    return out


# ---------------------------------------------------------------------------
# The room's regions (step 250)
# ---------------------------------------------------------------------------

def _flood_of(rg, room) -> bool:
    """Whether region ``rg`` is ``room``'s flood: water over its whole plan, as
    ``semantics._flood_region`` fits it (``geometry.room_water_line``'s test)."""
    return (rg.kind == "water" and abs(rg.center_x - room.center_x) < 1e-3
            and abs(rg.center_y - room.center_y) < 1e-3
            and abs(rg.extent_x - room.width / 2) < 1e-3
            and abs(rg.extent_y - room.depth / 2) < 1e-3)


def _carry(old: ZoneSpec, spec: ZoneSpec, rid: str) -> list:
    """Carry room ``rid``'s regions from ``old`` to its size in ``spec`` (in place), and return
    ``old``'s lava pools (``semantics.lava_pools``), which ``_hosts`` judges once the walls are
    drawn.

    A flood is fitted to the room's new plan, its water line where it was (the floor never
    moves). Any other region in the room (its middle inside the room's box, from a flood's foot
    under the floor to the ceiling) keeps its place in the box: its middle and its size scaled
    with the room's. A water column's region follows its stairwell."""
    from generators.layout import move_shaft_regions
    from generators.semantics import FLOOD_FOOT, has_pools, is_pool, lava_pools, lava_stem
    r0 = next(r for r in old.rooms if r.id == rid)
    r1 = next(r for r in spec.rooms if r.id == rid)
    (ox0, oy0, _), _ = r0.bounds
    (nx0, ny0, _), _ = r1.bounds
    kx, ky, kz = r1.width / r0.width, r1.depth / r0.depth, r1.height / r0.height
    pools = lava_pools(old) if has_pools(old) else []
    stems = {p.stem for p in pools}
    for rg in spec.regions:
        if is_pool(rg) and lava_stem(rg.id) in stems:
            continue
        if rg.id.startswith(("shaft_", "feed_")):
            continue        # a corridor's, not a room's (``move_shaft_regions``)
        if _flood_of(rg, r0) and r0.floor_z - FLOOD_FOOT - 1e-6 <= rg.center_z <= r0.floor_z + r0.height:
            rg.center_x, rg.center_y = r1.center_x, r1.center_y
            rg.extent_x, rg.extent_y = r1.width / 2, r1.depth / 2
            continue
        if not (abs(rg.center_x - r0.center_x) <= r0.width / 2 + _EPS
                and abs(rg.center_y - r0.center_y) <= r0.depth / 2 + _EPS
                and r0.floor_z - FLOOD_FOOT - _EPS <= rg.center_z <= r0.floor_z + r0.height + _EPS):
            continue
        rg.center_x = nx0 + (rg.center_x - ox0) * kx
        rg.center_y = ny0 + (rg.center_y - oy0) * ky
        rg.center_z = r1.floor_z + (rg.center_z - r0.floor_z) * kz
        rg.extent_x, rg.extent_y, rg.extent_z = rg.extent_x * kx, rg.extent_y * ky, rg.extent_z * kz
    move_shaft_regions(old, spec)
    return pools


def _hosts(spec: ZoneSpec, rid: str, pools: list, affected: Sequence[str]) -> Dict[str, List[str]]:
    """The lava pools (``_carry``'s) to seat again: room id -> the pools' stems. A pool is
    seated again in its room as it stands (``_reseat``) where that room is ``rid`` or in
    ``affected`` (its doors moved), or where a room or corridor now reaches its pit's
    clearance."""
    from generators.semantics import _below_limit
    hosts: Dict[str, List[str]] = {}
    rooms = {r.id: r for r in spec.rooms}
    for p in pools:
        reseat = p.room == rid or p.room in affected
        if not reseat:
            xs, ys = [q[0] for q in p.rim], [q[1] for q in p.rim]
            limit = _below_limit(spec, rooms[p.room], (min(xs), min(ys), max(xs), max(ys)))
            reseat = p.bed < limit - 1e-6
        if reseat and p.stem not in hosts.get(p.room, ()):
            hosts.setdefault(p.room, []).append(p.stem)     # a crack's pieces share one (step 339)
    return hosts


def _reseat(spec: ZoneSpec, hosts: Mapping[str, Sequence[str]]) -> str:
    """Seat each pool of ``hosts`` (room id -> stems) again in its room as it stands, as the
    build does (``semantics.settle_lava``: after the walls, with none of the room's Features
    standing), each pool's regions where its old ones were in the list. The id of the first
    room with no room left for its pool ("" when every pool fits)."""
    from generators.semantics import is_pool, lava_stem, place_lava
    extra: Dict[str, Any] = {}
    if spec.zone_type == "outdoor_dungeon":
        from generators.outdoor_dungeon import tunnel_doors
        extra = tunnel_doors(spec)
    for room in spec.rooms:
        if room.id not in hosts:
            continue
        room.features, room.pois = [], []
        stems = list(dict.fromkeys(hosts[room.id]))
        # Every pool of the room comes up before any is seated again, as the build seats them
        # into a room with none (S-355: seated one by one, a pool's first went down beside its
        # later ones still standing, so the last no longer fitted in a room it fitted before).
        ats, kinds = {}, {}
        for stem in stems:
            at = next(i for i, rg in enumerate(spec.regions)
                      if is_pool(rg) and lava_stem(rg.id) == stem)
            ats[stem] = at - sum(1 for rg in spec.regions[:at] if is_pool(rg) and lava_stem(rg.id) in stems)
            kinds[stem] = spec.regions[at].kind
        spec.regions = [rg for rg in spec.regions if not (is_pool(rg) and lava_stem(rg.id) in stems)]
        kept, placed = len(spec.regions), {}
        for stem in stems:
            n = len(spec.regions)
            if not place_lava(spec, room, stem, extra.get(room.id), kinds[stem]):
                return room.id
            placed[stem] = spec.regions[n:]
        rest = spec.regions[:kept]
        for stem in reversed(sorted(stems, key=lambda t: ats[t])):     # last first, so the indices hold
            rest[ats[stem]:ats[stem]] = placed[stem]
        spec.regions = rest
    return ""


def _note(op: str, rid: str, want: float, got: float, why: str = "",
          slides: Sequence[Slide] = (), sides: Sequence[str] = ()) -> str:
    """The applied resize's note. It reads as cut short only when the share applied prints
    differently from the share asked: a bisection stopping a hair under the ask is a full resize.
    Each door slid along its wall (``sides``, step 189) is named in turn, with how far and which
    way, and a hall slid whole says its far door went with it (steps 197 and 207), or how far
    it went where it went only part of the way (step 209), or the other way (step 220)."""
    verb = OPS[op][1]
    moved = ""
    for (key, off, far), side in zip(slides, sides):
        way = ("north" if off > 0 else "south") if side in "EW" else ("east" if off > 0 else "west")
        moved += f", {key[0]}'s door slid {abs(off):.0f} u {way} along the {side} wall"
        if _bent(off, far):
            moved += f" with its far door {abs(far):.0f} u" + (" the other way" if far * off < 0 else "")
        elif far:
            moved += " with its far door"
    if _pct(got) == _pct(want):
        return f"{verb} {rid} by {_pct(want)}{moved}"
    note = f"{verb} {rid} by {_pct(got)} of the {_pct(want)} asked{moved}"
    return f"{note}; any more and {why}" if why else note


def _pct(s: float) -> str:
    """A factor as the share of the room's size added or taken away (``by``)."""
    return f"{abs(s - 1.0) * 100:.0f}%"


def _seated(doc: Mapping[str, Any], old: ZoneSpec, room: str, op: str, want: float,
            check, dress, anchor) -> tuple:
    """``_fit`` at ``want``, the room's regions carried and the rooms dressed:
    ``(spec, factor, why, slides, affected, lost)``, ``lost`` the id of the first room whose lava
    pool has no place left ("" when every pool seats); ``spec`` None, and ``why`` the check that
    stops it, when no size fits."""
    spec, got, why, slides = _fit(doc, room, op, want, check, anchor)
    if spec is None:
        return None, got, why, slides, {}, ""
    pools = _carry(old, spec, room)
    (dress or redress)(spec)
    # After the walls: a door is cut where its hall's route line crosses the wall (step 263),
    # and the dressing measures those lines again, so a door moves only as it is built.
    affected = _affected(old, spec, room)
    hosts = _hosts(spec, room, pools, affected["rooms"])
    lost = ""
    if hosts:
        # The pools sit in the rooms' new Outlines, before their Features stand (step 246):
        # seated after the walls, then the Features drawn again round them.
        lost = _reseat(spec, hosts)
        if not lost:
            (dress or redress)(spec)
            affected["rooms"] = [r.id for r in old.rooms
                                 if r.id in affected["rooms"] or r.id in hosts]
    return spec, got, why, slides, affected, lost


def _pool_clamp(doc: Mapping[str, Any], old: ZoneSpec, room: str, op: str, tried: tuple,
                check, dress, anchor) -> tuple:
    """Step 255: a size at which a lava pool no longer seats steps back to the largest whole
    share of the one ``tried`` that still seats every pool (the note prints whole shares), by
    bisection, each try fitted and dressed as ``_seated`` does. Its ``why`` names the pool;
    ``tried`` itself, its pool lost, when no share does."""
    got, lost = tried[1], tried[5]
    way = 1.0 if got > 1.0 else -1.0
    top = math.ceil(abs(got - 1.0) * 100 - _EPS) - 1      # the largest whole share under it
    lo, hi, best = 0, top + 1, None
    while hi - lo > 1:
        mid = (lo + hi) // 2
        cand = _seated(doc, old, room, op, 1.0 + way * mid / 100, check, dress, anchor)
        if cand[0] is None or cand[5]:
            hi = mid
            lost = cand[5] or lost
        else:
            lo, best = mid, cand
    if best is None:
        return tried
    spec, at, _why, slides, affected, _ = best
    return spec, at, f"{lost}'s lava pool would no longer fit", slides, affected, ""


def resize_room(doc: Mapping[str, Any], room: str, op: str, by: float,
                check: Optional[Callable[[ZoneSpec], str]] = None,
                dress: Optional[Callable[[ZoneSpec], None]] = None,
                anchor: Optional[str] = None) -> ResizeResult:
    """Resize ``room`` of the saved spec ``doc`` (``ZoneSpec.to_dict`` plus any extra keys, such
    as ``decor_layers``, which are kept). ``by`` is decision 7's fraction. Returns a
    ``ResizeResult``; when nothing fits, ``applied`` is False, ``doc`` is an unchanged copy and
    the note says why. ``check`` is one more check on each size tried (``fit``) and ``dress``
    draws the walls and features again in place of ``redress``: an outdoor dungeon takes both
    (``generators.edits``: its hill, and the Tunnel's door), and without a ``check`` it is
    refused. ``anchor`` keeps one wall in place in a plan resize (``_scaled``): the entrance
    room's, where the Tunnel meets it."""
    want = factor(op, by)
    nothing = {"rooms": [], "corridors": []}
    verb = OPS[op][0]
    if doc.get("zone_type") == "outdoor_dungeon" and check is None:
        return ResizeResult(copy.deepcopy(dict(doc)), False, nothing,
                            [f"{op}: rooms under a hill can't be resized without the hill"])
    old = ZoneSpec.from_dict(copy.deepcopy(dict(doc)))
    try:
        tried = _seated(doc, old, room, op, want, check, dress, anchor)
        if tried[5]:
            tried = _pool_clamp(doc, old, room, op, tried, check, dress, anchor)
    except ValueError as exc:
        return ResizeResult(copy.deepcopy(dict(doc)), False, nothing,
                            [f"{op}: can't {verb} {room}: {exc}"])
    spec, got, why, slides, affected, lost = tried
    if spec is None:
        return ResizeResult(copy.deepcopy(dict(doc)), False, nothing,
                            [f"{op}: can't {verb} {room} at all ({_pct(want)} asked): {why}"])
    if lost:
        return ResizeResult(copy.deepcopy(dict(doc)), False, nothing,
                            [f"{op}: can't {verb} {room}: {lost}'s lava pool would no "
                             f"longer fit"])
    out = copy.deepcopy(dict(doc))
    out.update(json.loads(json.dumps(spec.to_dict())))     # as saved: lists, not tuples
    before = _before(old, room)
    sides = [before.ends[key] for key, _, _ in slides]
    # A straight hall's built door runs on its from end's line: a from end slid alone takes the
    # far door with it too, and the note says so.
    named = [(key, off, far or (off if key[1] == "from" and before.routes[key[0]].kind == "straight"
                                else 0.0))
             for key, off, far in slides]
    return ResizeResult(out, True, affected, [_note(op, room, want, got, why, named, sides)])
