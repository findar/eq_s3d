"""Floor joins (step 252, S-252-Req-1).

A corridor's end stands 2 u inside its room (``LayoutGenerator._wall_point``'s inset), so at
a flush door its end floor used to lie on the room's floor, coplanar, over a strip that deep,
and where their materials differ the seam z-fought there. ``MeshBuilder._trim_door_floors``
now cuts the corridor's floor at the room's wall plane.
"""
from __future__ import annotations

import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from core.ter import FLAG_PASSABLE
from generators.geometry import MeshBuilder, _corridor_openings, _ensure_materials

#: The card's sweep (S-252 task 1): dungeon seeds 1-10, seed 9's stair landing among them.
SEEDS = list(range(1, 11))
EPS = 1e-4


def _doors(seed: int):
    """Build the default dungeon on ``seed``: per corridor, the up-facing collidable faces it
    added and its flush doors as (room, axis, plane, inward, c0, c1, floor)."""
    spec = plan_to_spec(ZonePlan(name="joins", zone_type="dungeon").validate(), seed=seed)
    _ensure_materials(spec)
    mb = MeshBuilder()
    for room in spec.rooms:
        mb.add_room(room, spec)
    rooms = {r.id: r for r in spec.rooms}
    out = []
    for cor in spec.corridors:
        n = len(mb.polygons)
        mb.add_corridor(cor, spec)
        faces = []
        for p in mb.polygons[n:]:
            a, b, c = (mb.vertices[i] for i in (p.v1, p.v2, p.v3))
            if p.flags & FLAG_PASSABLE or (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x) <= 1e-9:
                continue
            faces.append((a, b, c))
        doors = []
        for end, rid in (("from", cor.from_room), ("to", cor.to_room)):
            room = rooms.get(rid)
            if room is None:
                continue
            (x0, y0, _), (x1, y1, _) = room.bounds
            for _c, e, side, c0, c1, _t, floor in _corridor_openings(room, spec, [cor]):
                if e == end:
                    axis = 0 if side in "EW" else 1
                    doors.append((rid, axis, {"E": x1, "W": x0, "N": y1, "S": y0}[side],
                                  -1.0 if side in "EN" else 1.0, c0, c1, room.floor_z,
                                  abs(floor - room.floor_z) <= 0.01))
        out.append((cor.id, faces, doors))
    return out


@pytest.mark.parametrize("seed", SEEDS)
def test_a_corridor_floor_ends_at_a_flush_doors_wall_plane(seed):
    """No corridor floor face lies on its room's floor past a door's plane (coplanar,
    overlapping), and at a flush door the corridor's floor still meets the plane across the
    door's whole width, so the opening stays flush."""
    joins = _doors(seed)
    assert any(doors for _id, _f, doors in joins), seed
    for cid, faces, doors in joins:
        for rid, axis, plane, inward, c0, c1, floor, flush in doors:
            on_plane = []
            for tri in faces:
                across = sum((v.y if axis == 0 else v.x) for v in tri) / 3
                if not c0 - EPS <= across <= c1 + EPS:
                    continue
                past = [v for v in tri if inward * ((v.x if axis == 0 else v.y) - plane) > EPS]
                assert not (past and all(abs(v.z - floor) <= 0.01 for v in tri)), (seed, cid, rid)
                on_plane += [(v.y if axis == 0 else v.x) for v in tri
                             if abs((v.x if axis == 0 else v.y) - plane) <= EPS and abs(v.z - floor) <= 0.01]
            assert not flush or on_plane and min(on_plane) <= c0 + EPS and max(on_plane) >= c1 - EPS, (seed, cid, rid)
