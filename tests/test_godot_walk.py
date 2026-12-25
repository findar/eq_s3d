"""The Godot walk (scripts/godot_walk.py, step 499) without Godot: which rooms it expects a body to
reach and where it asks for them, and how it reads what Godot and ``godot/check.gd`` said."""

from __future__ import annotations

import copy
import io
import json
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import godot_walk  # noqa: E402
from ai.expand import plan_to_spec  # noqa: E402
from ai.schema import ZonePlan  # noqa: E402
from analyzer import still  # noqa: E402
from analyzer.traverse import AgentModel  # noqa: E402
from generators.shapes.flights import RISER_CAP  # noqa: E402
from generators.pipeline import generate_validated  # noqa: E402
from generators.zone_spec import CorridorSpec, HiddenWall, RoomSpec, ZoneSpec  # noqa: E402


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    """The dungeon tests/test_export.py builds (the default plan, seed 3). Built again here: that
    file's fixture is its own, and no build is shared that keeps its mesh."""
    plan = ZonePlan(name="ex_dungeon", zone_type="dungeon").validate()
    made = generate_validated(lambda s: plan_to_spec(plan, seed=s), zone_type="dungeon",
                              zone_id="ex_dungeon", seed=3, write_glb=False,
                              output_dir=tmp_path_factory.mktemp("godot_walk"),
                              validate_enabled=False, failure_log=None)
    return made.spec, still.load(made.result.eqg_path)


# Which rooms, and where in them
# ---------------------------------------------------------------------------

def _spec(*corridors: CorridorSpec) -> ZoneSpec:
    """Four rooms in a row, the first the entrance and the third 30 u lower."""
    rooms = [RoomSpec(f"room_{k}", 100.0 * k, 0.0, floor_z=-30.0 if k == 2 else 0.0,
                      width=60.0, depth=60.0, role="entrance" if k == 0 else "standard")
             for k in range(4)]
    return ZoneSpec(name="row", rooms=rooms, corridors=list(corridors))


def _link(first: int, second: int, **more) -> CorridorSpec:
    return CorridorSpec(f"corr_{first}_{second}", 100.0 * first + 28, 0.0, 100.0 * second - 28, 0.0,
                        from_room=f"room_{first}", to_room=f"room_{second}", **more)


def test_a_ladder_a_shaft_and_a_drop_upward_are_not_walked():
    assert godot_walk.rooms_expected(_spec(_link(0, 1), _link(1, 2, ladder="ledge"))) == [
        "room_0", "room_1"]
    assert godot_walk.rooms_expected(_spec(_link(0, 1, shaft=True))) == ["room_0"]
    # room_2 is the lower: a drop is walked down into it, never up out of it.
    down = _spec(_link(0, 1), _link(1, 2, drop=30.0))
    assert godot_walk.rooms_expected(down) == ["room_0", "room_1", "room_2"]
    up = _spec(_link(0, 1), _link(2, 3), _link(1, 2, drop=30.0))
    up.corridors[0].ladder = "hatch"
    up.rooms[2].role, up.rooms[0].role = "entrance", "standard"
    assert godot_walk.rooms_expected(up) == ["room_2", "room_3"]


def test_a_wall_walked_one_way_counts_as_a_wall():
    both = _spec(_link(0, 1, hidden=HiddenWall("to")))
    one = _spec(_link(0, 1, hidden=HiddenWall("to", way="one_way")))
    assert godot_walk.rooms_expected(both) == ["room_0", "room_1"]
    assert godot_walk.rooms_expected(one) == ["room_0"]


def test_a_drops_lip_is_outside_its_lower_room_and_its_landing_inside():
    spec = _spec(_link(1, 2, drop=30.0))
    lip, landing = godot_walk.drop_points(spec.corridors[0], {r.id: r for r in spec.rooms})
    lower = spec.rooms[2]
    wall = lower.center_x - lower.width / 2
    assert lip[0] < wall < landing[0]
    assert (lip[2], landing[2]) == (0.0, -30.0)


def test_every_room_of_a_built_dungeon_is_expected_and_has_a_floor_to_stand_on(built):
    spec, zone = built
    expected = godot_walk.rooms_expected(spec)
    assert expected == [room.id for room in spec.rooms]
    task, nowhere = godot_walk.walk_task(spec, zone, "res://zones/x.glb")
    assert not nowhere and list(task["rooms"]) == expected
    for room in spec.rooms:
        x, y, z = godot_walk.room_point(zone, room)
        eye = still.stand(zone, x, y, z)
        assert eye is not None and eye[2] - still.EYE == pytest.approx(z, abs=0.1)
        assert abs(x - room.center_x) <= room.width / 2 and abs(y - room.center_y) <= room.depth / 2
        metres = godot_walk.METRES_PER_UNIT
        assert task["rooms"][room.id] == [x * metres, z * metres, -y * metres]


# Reading what was said
# ---------------------------------------------------------------------------

#: What check.gd prints of a zone with nothing wrong, cut to what is read.
_GOOD = {"lights": 3, "on_floor": True, "start": [0, 0, 0], "no_picture": [],
         "rooms": {"room_0": {"reached": True}, "room_1": {"reached": True}},
         "walk": {"room": "room_1", "arrived": True, "length": 30.0}}
_EXPECTED = ["room_0", "room_1"]


def _faults(change=None, said=()):
    found = copy.deepcopy(_GOOD)
    if change:
        change(found)
    text = "Godot Engine v4.8\n" + "".join(f"{line}\n" for line in said)
    text += "RESULT " + json.dumps(found)
    assert godot_walk.result_of(text) == found
    return godot_walk.faults_of(found, godot_walk.complaints(text), _EXPECTED)


def test_a_clean_result_passes():
    assert _faults() == []
    row = godot_walk.row_of("cave", _GOOD, [], _EXPECTED, 9.4, [])
    assert row == ["cave", "0", "0", "3", "yes", "2/2", "arrived, 30 m", "9", "ok"]
    assert len(row) == len(godot_walk.HEADINGS)


@pytest.mark.parametrize("line", [
    "\x1b[1;31mERROR:\x1b[0m the file is broken", "WARNING: precision is lost",
    "SCRIPT ERROR: Invalid call."])
def test_an_error_or_a_warning_of_godots_fails_the_row(line):
    faults = _faults(said=[line, "   at: somewhere (core.cpp:1)"])
    assert len(faults) == 1 and faults[0].startswith("Godot: ") and "\x1b" not in faults[0]


def test_the_warning_godot_prints_of_itself_is_left_out():
    assert _faults(said=list(godot_walk.GODOT_OWN)) == []


@pytest.mark.parametrize("change, words", [
    (lambda f: f.update(no_picture=["world surface 0"]), "no picture on world surface 0"),
    (lambda f: f.update(lights=0), "no light"),
    (lambda f: f.update(on_floor=False), "no floor"),
    (lambda f: f["rooms"].update(room_1={"reached": False, "short_by": 4.0, "point": [1, 0, 1],
                                         "way_ends": [0, 0, 0]}), "room_1 not reached"),
    (lambda f: f["walk"].update(arrived=False, why="stuck"), "did not arrive: stuck"),
    (lambda f: f.pop("walk"), "no long walk"),
    (lambda f: f.update(fault="the zone did not open"), "did not open"),
])
def test_each_fault_fails_the_row(change, words):
    faults = _faults(change)
    assert len(faults) == 1 and words in faults[0]


def test_no_result_and_nowhere_to_stand_fail_the_row():
    assert godot_walk.result_of("Godot Engine v4.8\n") is None
    assert godot_walk.faults_of(None, [], _EXPECTED) == ["check.gd printed no result"]
    assert godot_walk.faults_of(_GOOD, [], _EXPECTED, ["room_1"]) == [
        "room_1: no place to stand was found"]


def test_the_godot_player_steps_as_high_as_the_walk_check_allows():
    script = (Path(__file__).resolve().parents[1] / "godot" / "player.gd").read_text("utf-8")
    step = float(re.search(r"^const STEP := ([0-9.]+)", script, re.MULTILINE).group(1))
    assert step > RISER_CAP * godot_walk.METRES_PER_UNIT
    # As high as the walk check lets a player up, so nothing it passes holds this one, and
    # hardly higher, so what it calls a wall stays a wall.
    walk_check = AgentModel().max_step_up * godot_walk.METRES_PER_UNIT
    assert walk_check <= step <= walk_check + 0.1


def test_the_walking_maps_edge_warning_fails_only_a_zone_not_walked_whole():
    edge = "WARNING: Navigation region synchronization had 4 edge error(s)."
    assert _faults(said=[edge]) == []
    assert godot_walk.row_of("cave", _GOOD, [edge], _EXPECTED, 9.0, [])[1] == "1"
    short = _faults(lambda f: f["walk"].update(arrived=False, why="stuck"), said=[edge])
    assert short[0] == f"Godot: {edge}" and len(short) == 2
    assert godot_walk.faults_of(_GOOD, [edge], _EXPECTED, ["room_1"])[0] == f"Godot: {edge}"


def test_a_refused_seed_is_built_again_from_the_next(monkeypatch, tmp_path, capsys):
    asked = []

    def run(command, seconds):
        asked.append(int(command[command.index("--seed") + 1]))
        if len(asked) == 1:
            return "open seam in room_1", "exit 1"
        (Path(command[command.index("--output") + 1]) / "walk_cave" / "v1").mkdir(parents=True)
        return "", None

    monkeypatch.setattr(godot_walk, "OUTPUT", tmp_path)
    monkeypatch.setattr(godot_walk, "run_quietly", run)
    build, why, seed = godot_walk.build_zone("r", "cave")
    first, second, _ = godot_walk.seeds_of("r", "cave")
    assert asked == [first, second] and seed == second and build is not None and not why
    assert f"cave: seed {first} refused" in capsys.readouterr().out


def test_three_refused_seeds_fail_the_theme_and_any_character_prints(monkeypatch, tmp_path):
    console = io.TextIOWrapper(io.BytesIO(), encoding="cp1252")
    monkeypatch.setattr(sys, "stdout", console)
    monkeypatch.setattr(godot_walk, "OUTPUT", tmp_path)
    monkeypatch.setattr(godot_walk, "run_quietly", lambda command, seconds: ("\ufffd", "exit 1"))
    assert godot_walk.main(["--name", "r", "--themes", "cave", "--godot", sys.executable]) == 1
    console.flush()
    said = console.buffer.getvalue().decode("cp1252")
    seeds = godot_walk.seeds_of("r", "cave")
    assert len(set(seeds)) == 3 and said.count(" refused, ") == 3
    assert f"cave (seed {seeds[-1]}): none of 3 seeds built" in said


def test_without_godot_it_says_where_to_get_it_and_exits_2(monkeypatch, capsys):
    monkeypatch.delenv("EQ_S3D_GODOT", raising=False)
    assert godot_walk.main(["--name", "none"]) == 2
    assert "godotengine.org/download" in capsys.readouterr().err
