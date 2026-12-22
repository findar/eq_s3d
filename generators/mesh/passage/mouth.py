"""The mouth: a modifier per end.

Its functions: ``_corridor_mouths``, ``_room_mouths``, ``_room_flares``, ``_flared_door``,
``_close_mouth``, ``_leg_mouthed``, ``close_mouths`` and ``flared_mouths`` (task 5).

Each function takes the builder first, as ``mb``, and the corridor's ``passage`` where it reads
one. The module imports at load only the standard library, ``typing`` and ``..context``; it reads
``generators.geometry``'s names inside its bodies, when they run, so a test that patches one still
reaches it, and calls the builder's other methods through ``mb.``, so a patch on the class still
reaches them. ``MeshBuilder`` keeps each moved name as an alias of its function here.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from ..context import NO_PASSAGE

if TYPE_CHECKING:
    from ...zone_spec import CorridorSpec, RoomSpec, ZoneSpec


def _close_mouth(mb, axis: int, plane: float, lo: float, hi: float, _depth: float, head: float,
                 inward: float, c0: float, c1: float, floor: float, top: float, wall_mat: int) -> None:
    """The room's wall back across a mouth that didn't splay (``_corridor_mouths``): beside
    the door and over its head, on the wall plane, facing into the room."""
    normal = (inward, 0.0, 0.0) if axis == 0 else (0.0, inward, 0.0)
    scale = mb._uv_scale[wall_mat]

    def pt(a, z):
        return (plane, a, z) if axis == 0 else (a, plane, z)

    # The texture carries on the room's wall run on this plane (``add_outline_room``): the
    # wall's edge holding the door's middle. Without one, world-aligned as ``add_quad``
    # lays a wall, ``u`` growing to the right of a viewer facing into the room (step 439:
    # it counted along the plane's axis whichever way the wall faced, so half the mouths
    # were mirrored against the wall round them, and a shaped room's run was ignored).
    mid = (c0 + c1) / 2
    edge = next((e for e in mb.ctx.plane_runs.get((axis, round(plane, 3), inward), ())
                 if min(e[0], e[1]) - 1e-6 <= mid <= max(e[0], e[1]) + 1e-6
                 and e[3] < top + head and e[4] > floor), None)
    right = inward if axis == 0 else -inward

    def u_at(a):
        if edge is None:
            return right * a * scale
        ea, eb, along = edge[:3]
        return -(along + (a - ea) * (1.0 if eb >= ea else -1.0)) * scale

    for a0, a1, z0, z1 in ((c0 - lo, c0, floor, top + head), (c1, c1 + hi, floor, top + head),
                           (c0, c1, top, top + head)):
        if a1 - a0 < 1e-6 or z1 - z0 < 1e-6:
            continue
        corners = [pt(a0, z0), pt(a0, z1), pt(a1, z1), pt(a1, z0)]
        # Wound to face into the room.
        e1 = [corners[1][k] - corners[0][k] for k in range(3)]
        e2 = [corners[2][k] - corners[0][k] for k in range(3)]
        n = (e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0])
        if n[0] * normal[0] + n[1] * normal[1] + n[2] * normal[2] < 0:
            corners = corners[::-1]
        mb._add_face(corners, [(u_at(c[1 - axis]), -c[2] * scale) for c in corners], normal, wall_mat)


def _room_mouths(mb, room: RoomSpec, spec: ZoneSpec):
    """``room_mouths`` of ``room``, once per build."""
    from ...geometry import room_mouths
    key = (id(spec), room.id)
    if key not in mb.ctx.mouth_cache:
        mb.ctx.mouth_cache[key] = room_mouths(room, spec)
    return mb.ctx.mouth_cache[key]


def _flared_door(mb, cor: CorridorSpec, spec: ZoneSpec, key) -> bool:
    """Whether ``cor``'s door on the plane ``key`` (``(axis, plane)``) is a raced one cut
    wider than the corridor (``door_flares``)."""
    for end, rid in (("from", cor.from_room), ("to", cor.to_room)):
        room = next((r for r in spec.rooms if r.id == rid), None)
        if room is None or (cor.id, end) not in mb._room_flares(room, spec):
            continue
        (x0, y0, _), (x1, y1, _) = room.bounds
        if key in ((0, x0), (0, x1), (1, y0), (1, y1)):
            return True
    return False


def _room_flares(mb, room: RoomSpec, spec: ZoneSpec):
    """``door_flares`` of ``room``, once per build."""
    from ...geometry import door_flares
    key = (id(spec), room.id, "flares")
    if key not in mb.ctx.mouth_cache:
        mb.ctx.mouth_cache[key] = door_flares(room, spec)
    return mb.ctx.mouth_cache[key]


def _corridor_mouths(mb, cor: CorridorSpec, spec: ZoneSpec):
    """``cor``'s splayed mouths (``room_mouths``, S-392-Req-1): ``(axis, plane)`` of each
    door -> ``(lo, hi, depth, head, inward, c0, c1, floor, top, the room's wall material)``."""
    from ...geometry import _corridor_openings
    out = {}
    rooms = {r.id: r for r in spec.rooms}
    for end, rid in (("from", cor.from_room), ("to", cor.to_room)):
        room = rooms.get(rid)
        if room is None:
            continue
        m = mb._room_mouths(room, spec).get((cor.id, end))
        if m is None:
            continue
        (x0, y0, _), (x1, y1, _) = room.bounds
        for _c, e, side, c0, c1, top, floor in _corridor_openings(room, spec, [cor]):
            if e != end:
                continue
            axis = 0 if side in "EW" else 1
            plane = {"E": x1, "W": x0, "N": y1, "S": y0}[side]
            out[(axis, plane)] = (*m, -1.0 if side in "EN" else 1.0, c0, c1, floor, top,
                                  mb.material_id(spec.materials[room.wall_material]))
    return out


def _leg_mouthed(mb, x0, y0, x1, y1, along_x, passage=None) -> bool:
    """Whether a door at either end of the leg (x0, y0)..(x1, y1) has a mouth to splay
    (``_corridor_mouths``)."""
    if passage is None:
        passage = NO_PASSAGE
    mouths = passage.mouths
    if not mouths:
        return False
    axis = 0 if along_x else 1
    a, b = (x0, y0)[axis], (x1, y1)[axis]
    cross = y0 if along_x else x0
    return any(p is not None and (axis, p) in mouths
               for p in (mb._door_runout(axis, cross, a, b, passage=passage),
                         mb._door_runout(axis, cross, b, a, passage=passage)))


def close_mouths(mb, passage=None) -> None:
    """Each of the corridor's mouths that didn't splay (``passage.mouths`` not in
    ``passage.mouths_done``), closed on the room's wall plane (``_close_mouth``)."""
    if passage is None:
        passage = NO_PASSAGE
    for key, mouth in passage.mouths.items():
        if key not in passage.mouths_done:
            mb._close_mouth(*key, *mouth)


def flared_mouths(mb, cor: CorridorSpec, spec: ZoneSpec, passage=None) -> dict:
    """The corridor's splayed raced doors (``_flared_door``): ``(axis, plane)`` -> the mouth's
    ``(lo, hi)``, for ``_trim_door_ends``."""
    if passage is None:
        passage = NO_PASSAGE
    return {key: mouth[:2] for key, mouth in passage.mouths.items()
            if key in passage.mouths_done and mb._flared_door(cor, spec, key)}
