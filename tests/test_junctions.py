"""
tests/test_junctions.py
-----------------------
Junctions where links cross (step 430, S-430-Req-1, S-430-Req-2).

A link that would cross another corridor on its Level was dropped by the conflict pass
(``LayoutGenerator._resolve_conflicts``): the box builder had no corridor-to-corridor joint.
Two links crossing square through each other, their floors within a step there
(``routing.junction``), are now a junction: both are kept, each leg stops at the crossing
square, which takes one floor and one roof (``MeshBuilder.add_junction``), and the gate lets
the pair meet there as two corridors from one room do.
"""

from __future__ import annotations

import numpy as np
import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from analyzer.traverse import shell_report
from generators.backends import backend_for
from generators.geometry import _ensure_materials, build_mesh
from generators.routing import JUNCTION_STEP, junction, junctions
from generators.zone_spec import CorridorSpec, RoomSpec

# Seed 121's gnoll home zone (dungeon, moderate, 12 rooms): its room_4-room_8 link, a ramp
# east, crosses room_0-room_1 square, a level passage north. Dropped before step 430 (the
# conflict probe over seeds 1-160); a gnoll's and an ogre's seed 121 are the two junctions the
# straight cross builds there. A goblin's since S-432 (the climax at the deep end, the way down
# on the main path): the gnoll's and the ogre's seed 121 are laid anew with no junction (none in
# ogre or troll seeds 1-199), and the goblin's seed 121, the first goblin seed from 1 with one,
# crosses the same two links. Seed 1059 since step 439 (wings claim grown branches): goblin 121
# lost its junction, and 1059 is the first goblin seed from 121 with one (none in 122-1058, nor in
# gnoll, ogre or unraced seeds 1-150): room_0-room_2 crosses room_1-room_5. Seed 1610 since step
# 459 (themes set their hall length): 1059 lost its junction, and 1610 is the first goblin seed
# from 1059 with one and every link built: room_3-room_6 crosses room_1-room_4. Seed 2237 since
# step 459 (rooms adjoin): 1610 lost its junction; of goblin seeds 1610-2237 with one and every
# link built, 1815's flat passage stands a gap off its square (the ramp into it meets it 0.95 u
# low), and 2237 is the first the gate walks: room_0-room_1 crosses room_3-room_6. Seed 4081
# since S-459 task 7 (short halls keep their links and the way in): 2237 lost its junction, and
# 4081 is the first goblin seed from 2237 with one and every link built (none in 2238-4080), and
# the gate walks it: room_0-room_2 crosses room_4-room_9. Seed 4771 since warrens grow infested
# wings: 4081 lost its junction, and 4771 is the first goblin seed from 4081 with one and every
# link built (none in 4082-4770), and the gate walks it: room_5-room_10 crosses room_2-room_6. Seed 5619 since S-496 laid the warrens
# anew (the warren's own stone): 4771 lost its junction, and 5619 is the first goblin seed from
# 4771 with one and every link built that the gate walks: room_0-room_1 crosses room_2-room_7.
SEED, RACE = 5619, "goblin"     # "gnoll" until S-432, 121 until 439, 1059 until 459, 1610, 2237, 4081, 4771
LINKS = (frozenset(("room_1", "room_0")), frozenset(("room_2", "room_7")))


@pytest.fixture(scope="module")
def crossed():
    plan = ZonePlan(name="junction", zone_type="dungeon", dungeon_race=RACE, room_count=12,
                    verticality="moderate").validate()
    return plan_to_spec(plan, seed=SEED)


def test_crossing_links_build_a_junction(crossed):
    """Both crossing links are built, and they meet as one junction, flush within a step of
    each passage's floor."""
    spec = crossed
    built = {frozenset((c.from_room, c.to_room)): c for c in spec.corridors}
    assert all(link in built for link in LINKS)
    assert spec.layout["edge_fidelity"] == 1.0
    js = junctions(spec)
    assert len(js) == 1
    j = js[0]
    assert set(j.ids) == {built[link].id for link in LINKS}
    assert j.axes[0] != j.axes[1]


def _faces_at(surf, x, y, z):
    """Standable faces under the plan point (x, y), within a step of ``z``."""
    tri = surf.verts[surf.faces]
    a, b, c = tri[:, 0, :2], tri[:, 1, :2], tri[:, 2, :2]

    def side(p, q):
        return (q[:, 0] - p[:, 0]) * (y - p[:, 1]) - (q[:, 1] - p[:, 1]) * (x - p[:, 0])
    s1, s2, s3 = side(a, b), side(b, c), side(c, a)
    inside = ((s1 >= -1e-9) & (s2 >= -1e-9) & (s3 >= -1e-9)) | ((s1 <= 1e-9) & (s2 <= 1e-9) & (s3 <= 1e-9))
    near = np.abs(surf.centroids[:, 2] - z) < JUNCTION_STEP + 1.0
    return set(np.flatnonzero(surf.standable & inside & near).tolist())


def test_junction_walks_every_arm(crossed):
    """The gate walks the zone with the junction in it: every room reached, both corridors
    continuous and no conflict; the square's one floor and each of its four arms just past it
    reached; no wall face stands inside the square."""
    spec = crossed
    _ensure_materials(spec)
    ter = backend_for(spec.zone_type).build(spec, "ter_junction", 2)
    shell = shell_report(ter, spec, check_corridors=True)
    assert shell.reachable_rooms == shell.total_rooms
    assert shell.conflicts == []
    j = junctions(spec)[0]
    ids = set(j.ids)
    assert all(cr.connected for cr in shell.corridors if cr.corridor_id in ids)
    x0, y0, x1, y1 = j.square
    mx, my, d = (x0 + x1) / 2, (y0 + y1) / 2, 1.0
    for x, y in ((mx, my), (x0 - d, my), (x1 + d, my), (mx, y0 - d), (mx, y1 + d)):
        faces = _faces_at(shell.surface, x, y, j.z)
        assert faces and faces <= set(shell.reachable), (x, y)
    mb = build_mesh(spec)
    for p in mb.polygons:
        vs = [mb.vertices[i] for i in (p.v1, p.v2, p.v3)]
        cx, cy = sum(v.x for v in vs) / 3, sum(v.y for v in vs) / 3
        cz = sum(v.z for v in vs) / 3
        if x0 + 1e-3 < cx < x1 - 1e-3 and y0 + 1e-3 < cy < y1 - 1e-3 and abs(cz - j.z) < 40:
            assert len({round(v.z, 6) for v in vs}) == 1, "a wall inside the square"


def _room(rid, cx, cy, w=40.0, d=40.0, z=0.0):
    return RoomSpec(id=rid, center_x=cx, center_y=cy, width=w, depth=d, height=30.0, floor_z=z)


def _cor(cid, a, b, fx, fy, tx, ty, fz=0.0, tz=0.0, width=10.0):
    return CorridorSpec(id=cid, from_x=fx, from_y=fy, to_x=tx, to_y=ty, from_z=fz, to_z=tz,
                        width=width, height=14.0, from_room=a, to_room=b)


def _cross(bz=0.0, cz=0.0):
    """Room A west and B east joined along y = 0; C south and D north along x = 0."""
    rooms = {r.id: r for r in (_room("A", -80, 0), _room("B", 80, 0, z=bz),
                                _room("C", 0, -80), _room("D", 0, 80, z=cz))}
    ab = _cor("ab", "A", "B", -62, 0, 62, 0, tz=bz)
    cd = _cor("cd", "C", "D", 0, -62, 0, 62, tz=cz)
    return rooms, ab, cd


def test_level_cross_is_a_junction():
    rooms, ab, cd = _cross()
    j = junction(ab, cd, rooms)
    assert j is not None
    assert j.square == pytest.approx((-5.0, -5.0, 5.0, 5.0))
    assert j.z == 0.0


@pytest.mark.parametrize("cz,ok", [(1.5, True), (2 * JUNCTION_STEP + 2.0, False)])
def test_cross_meets_within_a_step(cz, ok):
    """A passage ramping through the crossing makes a junction only where its floor there is
    within a step of the level one's."""
    rooms, ab, cd = _cross(cz=cz)
    assert (junction(ab, cd, rooms) is not None) == ok


def test_shared_room_stair_and_stub_are_not_junctions():
    rooms, ab, cd = _cross()
    # Two links out of one room meet at its door, not at a junction.
    assert junction(ab, _cor("ad", "A", "D", -62, 5, 0, 62), rooms) is None
    # A stair is no level passage.
    cd.steps = -1
    assert junction(ab, cd, rooms) is None
    cd.steps = 0
    # An arm a sliver past the square (D's wall 2 u off it) is no crossing.
    rooms["D"] = _room("D", 0, 17, w=20, d=20)
    assert junction(ab, _cor("cd", "C", "D", 0, -62, 0, 9), rooms) is None
    rooms["D"] = _room("D", 0, 25, w=20, d=20)
    assert junction(ab, _cor("cd", "C", "D", 0, -62, 0, 17), rooms) is not None
