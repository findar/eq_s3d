"""The rooms -> decor hand-off (roadmap step 11, Req 13; task 18).

The fast tests read the recorded corpus (``tests/fixtures/rooms/``) and build nothing but a
small city. The ``slow`` contract test re-records a sample of the corpus from its seeds and
compares: when room generation changes on purpose, re-record with
``python scripts/record_rooms.py``.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np
import pytest

from generators.room_context import OPENING_CLEAR, RoomContext, _Mesh, _walls, contexts, dumps, load

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("record_rooms", ROOT / "scripts" / "record_rooms.py")
record_rooms = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(record_rooms)

FILES = sorted(record_rooms.FIXTURES.glob("*.json"))
# S-346 task 2's entryways took the corpus to 5.48 MB (6.0 for a step); S-352 writes a mask
# that is exactly the floor's cells (a corridor's Spine, a room reached all over) once, 4.69 MB.
CORPUS_MB = 5.0


def _corpus():
    return [(path, *load(path)) for path in FILES]


CORPUS = _corpus()
ROOMS = [c for _p, _r, rooms in CORPUS for c in rooms]


def test_every_recording_is_on_disk_and_nothing_else():
    assert sorted(p.stem for p in FILES) == sorted(r["name"] for r in record_rooms.RECORDINGS)


@pytest.mark.parametrize("path", FILES, ids=lambda p: p.stem)
def test_a_recording_reads_back_to_the_same_text(path, tmp_path):
    recipe, rooms = load(path)
    assert recipe == record_rooms.recipe_named(path.stem)
    out = tmp_path / path.name
    record_rooms.save(out, recipe, rooms)
    assert out.read_bytes() == path.read_bytes()


def test_each_context_round_trips_through_json():
    for c in ROOMS:
        text = c.to_json()
        back = RoomContext.from_json(text)
        assert back.to_json() == text
        np.testing.assert_array_equal(back.floor, c.floor)
        if c.ceiling is not None:
            np.testing.assert_array_equal(back.ceiling, c.ceiling)      # NaNs where they were
        assert back.reached.dtype == bool and back.reached.shape == c.floor.shape


def test_a_context_from_another_version_is_refused():
    d = ROOMS[0].to_dict()
    d["version"] += 1
    with pytest.raises(ValueError, match="version"):
        RoomContext.from_dict(d)


def test_the_corpus_covers_every_room_type_wall_style_and_race():
    assert record_rooms.missing(ROOMS) == {}
    have = record_rooms.coverage(ROOMS)
    assert have["zone_type"] == {"dungeon", "city", "outdoor_dungeon", "wilderness"}
    assert have["site"], "no Sites recorded"
    assert {c.zone_type for c in ROOMS if c.source == "corridor"} >= {"dungeon", "city", "outdoor_dungeon"}


def test_the_corpus_is_small():
    size = sum(p.stat().st_size for p in FILES) / 1024 / 1024
    assert size < CORPUS_MB, f"corpus is {size:.2f} MB"


@pytest.mark.slow
def test_a_corridor_under_a_room_on_another_level_keeps_its_floor():
    """Random placement task 3: outdoor_cave's corr_2 runs on Level -1 under room_1, which
    stands on Level 0 over it in plan. A corridor's cells under a room are that room's
    doorway only when the room is at the corridor's heights; dropped under any room, corr_2
    had no floor at all. Since S-397 (each race's own room height: lower rooms) no room of
    outdoor_cave stands over a corridor; temple_human_hewn's corr_4 runs under room_5. corr_2
    since S-440 (a climax trades draws with its District's biggest room before placement): the
    temple is laid anew and its corridor under room_5 is corr_2 (corr_4
    no longer runs under a room). corr_1 since S-459 task 7 (short halls keep their links and
    the way in): the temple is laid anew, no room stands over corr_2, and corr_1, corr_4, corr_5
    and corr_6 run under room_7; corr_1 is the first of them. war_city_troll's corr_2 since
    5a33a152 (the sacred wing back on the temple): the temple is laid anew and none of its
    corridors runs under a room; war_city_troll is the first recording (in RECORDINGS order)
    that has one, corr_2 under room_2."""
    name, cid = "war_city_troll", "corr_2"   # temple corr_4 until S-440, corr_2, corr_1 until 5a33a152
    now = {c.id: c for c in record_rooms.record(record_rooms.recipe_named(name))}
    cor = now[cid]
    x0, y0, z0, x1, y1, z1 = cor.box
    over = [c for c in now.values() if c.source == "room" and c.box[2] >= z1
            and c.box[0] < x1 and c.box[3] > x0 and c.box[1] < y1 and c.box[4] > y0]
    assert over, f"no room stands over {name} {cid} in plan any more: re-pin the case"
    floor = ~np.isnan(cor.floor)
    assert floor.mean() > 0.5 and cor.reached.any()
    _recipe, saved = load(record_rooms.path_for(name))
    assert next(c for c in saved if c.id == cid).to_json() == cor.to_json()


def _frames(c):
    """A corridor's frame (or breach) lines as (along axis, line, depth), read off its jamb
    Features: each jamb's plan spans ``line +- depth`` along the corridor (``room_context``'s
    frames). The axis is the one its doors face along (N/S doors: y)."""
    axis = 1 if c.doors and c.doors[0].side in "NS" else 0
    out = []
    for f in c.features:
        if f.get("kind") != "opening":
            continue
        vals = [pt[axis] for pt in f["plan"]]
        out.append((axis, (min(vals) + max(vals)) / 2, (max(vals) - min(vals)) / 2))
    return out


def _all_in_frame_clear(c) -> bool:
    """Does every wall face the corridor could have lie within ``depth + OPENING_CLEAR`` of
    one of its frame lines (the frame filter's own band, ``room_context.corridor_contexts``)?
    Then it has no wall a Prop may stand on: a short framed corridor (step 39 task 3, cave_graph
    corr_3: 12 u long, every face inside its frame's 6.8 u band)."""
    x0, y0, _z0, x1, y1, _z1 = c.box
    for axis, line, depth in _frames(c):
        lo, hi = (y0, y1) if axis else (x0, x1)
        if line - (depth + OPENING_CLEAR) <= lo and hi <= line + (depth + OPENING_CLEAR):
            return True
    return False


def test_a_framed_corridor_past_its_frame_keeps_walls():
    """The exception above is exact: a framed corridor longer than its frame's band has walls.
    The corpus has such corridors, so this check is never empty."""
    framed = [c for c in ROOMS if c.source == "corridor" and _frames(c)]
    longer = [c for c in framed if not _all_in_frame_clear(c)]
    assert longer, "no framed corridor past its frame's band in the corpus"
    assert all(c.walls for c in longer), [c.id for c in longer if not c.walls]


@pytest.mark.parametrize("path", FILES, ids=lambda p: p.stem)
def test_contexts_are_consistent(path):
    """What every decor test leans on: the grid's parts agree, walls face into the room,
    doors and POIs sit in the room."""
    for c in load(path)[1]:
        where = f"{c.zone_type}/{c.id}"
        floor = ~np.isnan(c.floor)
        assert floor.any(), where
        assert not (c.reached & ~floor).any(), where
        assert c.reached.any(), where
        x0, y0, z0, x1, y1, z1 = c.box
        if c.source == "site":
            assert c.ceiling is None and not c.walls and not c.doors, where
            assert c.features and c.pois and c.clear, where
            continue
        assert not (c.spine & ~floor).any(), where
        if c.source == "corridor":      # its whole floor is its way through
            assert (c.spine == floor).all() and len(c.doors) == 2, where
        lid = ~np.isnan(c.ceiling)
        assert (c.ceiling[lid] > c.floor[lid]).all(), where
        assert c.doors, where
        # Walls are where a wall Prop may stand: a corridor all inside its frame's band has none.
        assert c.walls or (c.source == "corridor" and _all_in_frame_clear(c)), where
        for w in c.walls:
            assert abs(np.hypot(w.nx, w.ny) - 1) < 0.02 and w.top > w.bottom, where
            assert x0 - 0.02 <= w.x <= x1 + 0.02 and y0 - 0.02 <= w.y <= y1 + 0.02, where
        # Walls face the floor: a step off most walls, along the normal, is floor.
        into = 0
        for w in c.walls:
            i = int(round((w.x + 3 * w.nx - c.origin[0]) / c.cell))
            j = int(round((w.y + 3 * w.ny - c.origin[1]) / c.cell))
            into += 0 <= i < floor.shape[0] and 0 <= j < floor.shape[1] and floor[i, j]
        assert into >= 0.9 * len(c.walls), where
        for d in c.doors:
            assert d.side in "NSEW" and d.c1 > d.c0 and (d.throats or c.source == "corridor"), where
            cx0, cy0, cx1, cy1 = d.clear
            assert x0 - 0.01 <= cx0 < cx1 <= x1 + 0.01 and y0 - 0.01 <= cy0 < cy1 <= y1 + 0.01, where
        for p in c.pois:
            assert x0 <= p["x"] <= x1 and y0 <= p["y"] <= y1, where


def test_rough_walls_follow_the_mesh_not_a_flat_box():
    """On a rough room the walls' feet lift with the floor: their bottoms aren't all the floor."""
    rough = [c for c in ROOMS if c.style == "rough"]
    assert rough
    assert any(len({w.bottom for w in c.walls}) > 1 for c in rough)


def _corner_wall(knees):
    """The west and south walls of a box room 20 u high, in two rows, with a point partway up
    each upright edge: at ``knees[edge]`` = (height, how far in x, how far in y). The rows'
    own points stay on the wall."""
    feet = [(0.0, 24.0), (0.0, 10.0), (0.0, 0.0), (9.0, 0.0), (30.0, 0.0)]
    tris, normals = [], []
    for i, (a, b) in enumerate(zip(feet, feet[1:])):
        ups = []
        for j, (x, y) in ((i, a), (i + 1, b)):
            h, dx, dy = knees[j]
            ups.append([(x, y, 0.0), (x + dx, y + dy, h), (x, y, 10.0), (x, y, 20.0)])
        for (a0, a1), (b0, b1) in zip(zip(ups[0], ups[0][1:]), zip(ups[1], ups[1][1:])):
            tris += [(a0, b0, b1), (a0, b1, a1)]
    mesh = object.__new__(_Mesh)
    mesh.tri = np.array(tris)
    n = np.cross(mesh.tri[:, 2] - mesh.tri[:, 0], mesh.tri[:, 1] - mesh.tri[:, 0])       # into the room
    mesh.normal = n / np.linalg.norm(n, axis=1)[:, None]
    return mesh


def test_a_leaning_wall_gives_the_upright_walls_faces():
    """S-488-Req-6: a wall whose knee comes in 2 u stands where its foot does, so decor finds
    the same faces on it. One edge moves in alone, the corner's along both walls."""
    from types import SimpleNamespace
    room = SimpleNamespace(bounds=((0.0, 0.0, 0.0), (30.0, 24.0, 20.0)), outline=None)

    def faces(knees):
        mesh = _corner_wall(knees)
        return [w.to_list() for w in _walls(mesh, room, np.ones(len(mesh.tri), bool))]

    still = [(5.0, 0.0, 0.0)] * 5
    upright = faces(still)
    assert len(upright) == 4 + 3 + 3 + 6 and all(w[4:] == [0.0, 20.0] for w in upright)
    alone = [still[0], (4.5, 2.0, 0.0)] + still[2:]
    assert faces(alone) == upright
    assert faces([(4.0, 2.0, 0.0), (6.0, 2.0, 0.0), (5.0, 1.4, 1.4), (4.5, 0.0, 2.0), (5.5, 0.0, 0.8)]) == upright


def test_reading_contexts_changes_nothing_about_the_build():
    """Every room, then every corridor but a stair or Bridge (world-sockets task 14); the
    spec and mesh untouched."""
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from generators.backends import backend_for
    from generators.room_context import _corridor_left_out

    spec = plan_to_spec(ZonePlan(name="rc_still", zone_type="city", room_count=4), seed=5)
    ter = backend_for(spec.zone_type).build(spec, "ter_rc_still", 2)
    before = (dumps(spec.to_dict()), ter.to_bytes())
    rooms = contexts(spec, ter)
    assert [c.id for c in rooms] == [r.id for r in spec.rooms] +         [c.id for c in spec.corridors if not _corridor_left_out(c)]
    assert {c.source for c in rooms[len(spec.rooms):]} == {"corridor"}
    assert (dumps(spec.to_dict()), ter.to_bytes()) == before


# A sample, cheap to build, over every zone type and wall style.
SAMPLE = ["fortress_goblin_built", "warren_kobold_rough", "temple_human_hewn", "city_plain",
          "outdoor_tomb_goblin", "wilderness_sites"]


@pytest.mark.slow
@pytest.mark.parametrize("name", SAMPLE)
def test_the_corpus_still_matches_the_room_stage(name):
    """The contract: re-recorded from its seed, a recording is what's saved. If room
    generation changed on purpose, re-record: ``python scripts/record_rooms.py``."""
    _recipe, saved = load(record_rooms.path_for(name))
    now = record_rooms.record(record_rooms.recipe_named(name))
    assert [c.to_json() for c in now] == [c.to_json() for c in saved], \
        f"{name} differs from the room stage: re-record with scripts/record_rooms.py"


def test_a_reached_floor_steps_and_drops_by_the_gates_limits():
    """S-401 task 5: a room's reached floor climbs by the walk gate's step and goes down by any
    drop the gate takes (war_city_troll's throne room, entered by a one-way drop, read as
    reached only on the drop's ledge). The limits are the gate's agent's, not a copy."""
    from analyzer.traverse import AgentModel
    from generators import layout, room_context
    agent = AgentModel()
    assert room_context.STEP_UP == agent.max_step_up and layout.MAX_DROP == agent.max_drop
    ledge = 120.0
    floor = np.array([[ledge, ledge - 13.5, ledge - 13.5],
                      [ledge, ledge - agent.max_drop, ledge - agent.max_drop - 1.0],
                      [ledge + agent.max_drop + 1.0, np.nan, np.nan]])
    none = np.zeros(floor.shape, bool)
    seen = room_context._reached(floor, none, [(0, 0)])
    assert seen[0, 1] and seen[0, 2] and seen[1, 1]       # down 13.5, then on; down the deepest
    assert seen[1, 2]                                     # then a step down from there
    assert not room_context._reached(floor, none, [(2, 0)])[1, 0]     # past the deepest drop
    assert not room_context._reached(floor, none, [(0, 2)])[0, 0]     # 13.5 back up is no step
