"""Floor joins (step 252, S-252-Req-1) and door joins (step 256, S-256-Req-1).

A corridor's end stands 2 u inside its room (``LayoutGenerator._wall_point``'s inset), so at
a flush door its end floor used to lie on the room's floor, coplanar, over a strip that deep,
and where their materials differ the seam z-fought there. ``MeshBuilder._trim_door_ends``
now cuts the corridor's floor at the room's wall plane, and (step 256) its walls and ceiling,
which stood that far into the room past the door's jambs and lintel; a rising corridor's
slope starts at the plane, level with the room's floor there.
"""
from __future__ import annotations

import functools
import math
from unittest.mock import patch

import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from core.ter import FLAG_PASSABLE
from generators.geometry import MeshBuilder, _corridor_openings, _ensure_materials, room_mouths
from generators.mesh.passage import mouth as cave_mouth

#: The card's sweep (S-252 task 1): dungeon seeds 1-10, seed 9's stair landing among them.
SEEDS = list(range(1, 11))
EPS = 1e-4
#: A face's unit normal leans at least this far from level to be a floor or a ceiling. An upright
#: wall whose corners differ by a ten-millionth of a unit is still a wall (step 494: the doorway
#: frames cut a wall into such a sliver, and it was read as floor 14.8 u up at the door).
LEVEL = 1e-3


@functools.lru_cache(maxsize=None)
def _built(seed: int):
    """Build the default dungeon on ``seed``: per corridor, its collidable faces as
    (kind, corners), ``kind`` "up", "down" or "wall", and its doors as (room, axis, plane,
    inward, c0, c1, room floor, flush, top). A rough passage's splayed mouth (step 392,
    ``room_mouths``) is its door: wider by its splay each side and higher by its head, as the
    room's wall opening is."""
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
            if p.flags & FLAG_PASSABLE:
                continue
            a, b, c = (mb.vertices[i] for i in (p.v1, p.v2, p.v3))
            u, v = (b.x - a.x, b.y - a.y, b.z - a.z), (c.x - a.x, c.y - a.y, c.z - a.z)
            normal = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
            nz = normal[2] / (math.sqrt(sum(k * k for k in normal)) or 1.0)
            faces.append(("up" if nz > LEVEL else "down" if nz < -LEVEL else "wall", (a, b, c)))
        doors = []
        for end, rid in (("from", cor.from_room), ("to", cor.to_room)):
            room = rooms.get(rid)
            if room is None:
                continue
            (x0, y0, _), (x1, y1, _) = room.bounds
            mouth = room_mouths(room, spec).get((cor.id, end))
            for _c, e, side, c0, c1, top, floor in _corridor_openings(room, spec, [cor]):
                if e == end:
                    if mouth is not None:
                        c0, c1, top = c0 - mouth[0], c1 + mouth[1], top + mouth[3]
                    axis = 0 if side in "EW" else 1
                    doors.append((rid, axis, {"E": x1, "W": x0, "N": y1, "S": y0}[side],
                                  -1.0 if side in "EN" else 1.0, c0, c1, room.floor_z,
                                  abs(floor - room.floor_z) <= 0.01, top))
        out.append((cor.id, faces, doors))
    return out


#: These checks are of a passage that reaches its door's plane, as one without a cave's mouth does
#: (S-505-Req-2; a new mouth is tested in test_rock_mouths.py).
@functools.lru_cache(maxsize=None)
def _built_square(seed: int):
    with patch.object(cave_mouth, "plan_mouth", lambda *args, **kwargs: None):
        return _built.__wrapped__(seed)


def _doors(seed: int):
    """``_built``'s corridors with only their up-facing faces, and each door less its top."""
    return [(cid, [tri for kind, tri in faces if kind == "up"], [d[:-1] for d in doors])
            for cid, faces, doors in _built(seed)]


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


@pytest.mark.parametrize("seed", SEEDS)
def test_a_corridor_wall_and_ceiling_end_at_the_wall_plane(seed):
    """Step 256 (S-256-Req-1): no corridor wall or ceiling face stands inside its room past a
    door's plane, and at the plane the corridor's walls stand on the door's jambs (c0, c1)
    and its ceiling at the door's top (the lintel's foot), so the door stays closed round
    its frame."""
    joins = _built_square(seed)
    for cid, faces, doors in joins:
        for rid, axis, plane, inward, c0, c1, _floor, _flush, top in doors:
            for kind, tri in faces:
                if kind == "up":
                    continue
                across = [(v.y if axis == 0 else v.x) for v in tri]
                if max(across) < c0 - 6.0 or min(across) > c1 + 6.0:
                    continue
                d = [inward * ((v.x if axis == 0 else v.y) - plane) for v in tri]
                assert max(d) <= EPS or max(d) > 30.0, (seed, cid, rid, kind)
                for v, dk, a in zip(tri, d, across):
                    if abs(dk) > EPS or not c0 - 1.0 <= a <= c1 + 1.0:
                        continue
                    # On a jamb or on the door's top: a rock door's cut corner (S-502) meets
                    # both, and its faces lean too much to tell a wall from a roof.
                    assert min(abs(a - c0), abs(a - c1)) <= 1e-3 or abs(v.z - top) <= 0.01, (
                        seed, cid, rid, kind, a, v.z, c0, c1, top)


@pytest.mark.parametrize("seed", SEEDS)
def test_a_corridor_floor_meets_the_rooms_floor_at_the_wall_plane(seed):
    """Step 256 (S-256-Req-1): a ramp or rough corridor starts its slope at the wall plane,
    not at the door point 2 u inside the room, so across the door's whole width its floor
    meets the room's floor there (within 0.05 u), no step up or down. Seed 3 for 2 since S-440 (a
    climax trades draws with its District's biggest room before placement): seed 2's two sloped
    corridors are flat now; 3 is the first seed from 2 with one (7 keeps its two)."""
    stepped = 0
    for cid, faces, doors in _built(seed):
        ups = [tri for kind, tri in faces if kind == "up"]
        for rid, axis, plane, inward, c0, c1, floor, _flush, _top in doors:
            zs = [v.z for tri in ups for v in tri
                  if abs((v.x if axis == 0 else v.y) - plane) <= EPS
                  and c0 - 1e-3 <= (v.y if axis == 0 else v.x) <= c1 + 1e-3]
            assert zs, (seed, cid, rid)
            assert max(abs(z - floor) for z in zs) <= 0.05, (seed, cid, rid, zs, floor)
            stepped += any(abs(tri[0].z - tri[1].z) > 0.01 or abs(tri[0].z - tri[2].z) > 0.01
                           for tri in ups)
    assert stepped or seed not in (3, 7), seed       # (2, 7) until S-440


@pytest.mark.slow
@pytest.mark.parametrize("race, seed", [("kobold", 14), ("ogre", 9), ("froglok", 18)])
def test_a_frame_by_a_door_has_floor_right_through(race, seed, tmp_path):
    """Step 403 (S-403-Req-1): a room's floor edge at a door is the corridor's end plane to the
    bit, so the walk gate's line through a Transition finds floor all the way. A room Outline
    rounded to ``PLACES`` left a gap of up to half a thousandth beside the corridor's floor,
    cut at the exact plane, and these home-theme draws (12 rooms, moderate) failed their one
    attempt with "no floor through the frame" (ogre 9 corr_8: a sample at -274.874, the room's
    edge -274.87399 in float32, the corridor's -274.87433)."""
    from generators.pipeline import GenerationFailed, generate_validated
    name = f"frame_{race}{seed}"
    plan = ZonePlan(name=name, zone_type="dungeon", dungeon_race=race, room_count=12,
                    verticality="moderate").validate()
    log = tmp_path / "fail.jsonl"
    try:
        generate_validated(lambda s: plan_to_spec(plan, seed=s), zone_type="dungeon", zone_id=name,
                           seed=seed, output_dir=tmp_path, write_glb=False, failure_log=log,
                           max_attempts=1, verticality="moderate")
    except GenerationFailed:
        pytest.fail(log.read_text() if log.exists() else "rejected")
