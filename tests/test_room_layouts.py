"""Room layouts task 5 (Requirement 5; design F6): recipes are checked data, every room type has
one, and each failure names its file, table and field.
"""

import random
import subprocess
import sys
from pathlib import Path

import pytest

from generators.room_features import DAIS, PILLAR, SQUARE
from generators.room_layouts import LAYOUTS_FILE, load_layouts, place
from generators.semantics import ROOM_TYPES
from generators.topology.ruleset import RuleSetError
from generators.zone_spec import RoomSpec

ALL_TYPES = "\n".join(f"[types.{n}]\nfeatures = []" for n in sorted(ROOM_TYPES))
GOOD = '[default]\nfeatures = [ { kind = "pillar", at = "rows" } ]\n' + ALL_TYPES + "\n"


def _load(tmp_path, text):
    p = tmp_path / "layouts.toml"
    p.write_text(text, encoding="utf-8")
    return load_layouts(p)


def test_a_good_file_loads(tmp_path):
    rl = _load(tmp_path, GOOD)
    assert rl.default[0].kind == PILLAR and rl.types["throne"] == ()


@pytest.mark.parametrize("line, field, expected", [
    ('{ kind = "statue", at = "rows" }', "kind", "pillar, plinth, boulder, dais"),
    ('{ kind = "pillar", at = "nowhere" }', ".at", "centre, far_end"),
    ('{ kind = "pillar" }', ".at", "required"),
    ('{ kind = "pillar", at = "rows", count = -1 }', "count", "from 0 to 24"),
    ('{ kind = "pillar", at = "rows", count = [3, 1] }', "count", "from 0 to 24"),
    ('{ kind = "pillar", at = "rows", side_h = 99 }', "side_h", "from 0.5 to 8.0"),
    ('{ kind = "pillar", at = "rows", chance = 2 }', "chance", "from 0.0 to 1.0"),
    ('{ kind = "pillar", at = "rows", poi = "lunch" }', "poi", "boss, treasure"),
    ('{ kind = "pillar", at = "rows", colour = 1 }', "colour", "one of"),
])
def test_a_bad_line_is_named(tmp_path, line, field, expected):
    with pytest.raises(RuleSetError) as err:
        _load(tmp_path, GOOD.replace('{ kind = "pillar", at = "rows" }', line))
    text = [str(e) for e in err.value.errors]
    assert any(field in t and expected in t for t in text), text
    assert all(t.startswith("layouts.toml › ") for t in text)


def test_every_room_type_needs_a_recipe(tmp_path):
    with pytest.raises(RuleSetError) as err:
        _load(tmp_path, GOOD.replace("[types.throne]\nfeatures = []\n", ""))
    assert any("throne" in str(e) and "every room type" in str(e) for e in err.value.errors)


def test_an_unknown_type_or_kind_is_named(tmp_path):
    with pytest.raises(RuleSetError) as err:
        _load(tmp_path, GOOD + "[types.pantry]\nfeatures = []\n[kinds.attic]\nfeatures = []\n")
    fields = {e.field for e in err.value.errors}
    assert {"pantry", "attic"} <= fields


def test_the_shipped_file_covers_every_room_type_and_chooses_in_order():
    rl = load_layouts()
    assert set(rl.types) == set(ROOM_TYPES)
    assert rl.recipe_for("throne", "deep")[0] == "type:throne"
    assert rl.recipe_for("", "deep")[0] == "kind:deep"
    assert rl.recipe_for("", "passage")[0] == "default"
    assert any(a.kind == DAIS and a.poi == "boss" for a in rl.types["throne"])


@pytest.mark.parametrize("name", sorted(ROOM_TYPES))
def test_each_recipe_places_without_failing(name):
    rl = load_layouts()
    room = RoomSpec("r", 0.0, 0.0, width=120.0, depth=90.0, height=40.0)
    placed = place(room, [("E", -9.0, 9.0)], [], rl.types[name], 6.0, SQUARE, random.Random(3))
    assert isinstance(placed.dropped, list)


def _tool(*args):
    root = Path(__file__).resolve().parent.parent
    return subprocess.run([sys.executable, str(root / "scripts/topology_rules.py"), *args], capture_output=True,
                          text=True, encoding="utf-8", cwd=root)


def test_check_covers_the_file():
    r = _tool("check")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "ok    layouts.toml: room layouts" in r.stdout


def test_draw_rooms_writes_a_page(tmp_path):
    r = _tool("draw-rooms", "--out", str(tmp_path))
    assert r.returncode == 0, r.stdout + r.stderr
    page = (tmp_path / "rooms.html").read_text(encoding="utf-8")
    assert "<h2>type throne</h2>" in page and page.count("<svg") >= 60


def test_the_file_is_where_the_loader_looks():
    assert LAYOUTS_FILE.is_file() and LAYOUTS_FILE.parent.name == "rooms"


def test_rows_with_no_count_fill_their_length():
    """A throne room's rows came out as one pillar: a recipe gives no count, and it meant 1."""
    rl = load_layouts()
    room = RoomSpec("r", 0.0, 0.0, width=200.0, depth=100.0, height=40.0)
    # The barracks' pillar line alone: its sunken aisle (S-427) raises the sides the rows stand on.
    placed = place(room, [("E", -9.0, 9.0), ("W", -9.0, 9.0)], [], [a for a in rl.types["barracks"] if a.kind == PILLAR],
                   6.0, SQUARE, random.Random(1))
    assert len(placed.features) >= 4


def _line(**over):
    from generators.room_layouts import Ask
    fields = {"kind": "boulder", "at": "scatter", "count": (2, 4), "chance": 0.5, "by": "clutter"}
    return Ask(**{**fields, **over})


def test_a_scale_moves_a_line_from_nothing_to_twice():
    from generators.room_layouts import _scaled
    line = _line()
    assert _scaled([line], "normal", {"clutter": 5})[0] == line
    assert _scaled([line], "normal", {"clutter": 0})[0].chance == 0
    twice = _scaled([line], "normal", {"clutter": 10})[0]
    assert twice.chance == 1.0 and twice.count == (4, 8)


def test_a_line_under_its_threshold_is_not_there():
    from generators.room_layouts import _scaled
    line = _line(at_least=5)
    assert _scaled([line], "normal", {"clutter": 4}) == []
    assert _scaled([line], "normal", {"clutter": 5}) == [line]


def test_a_line_with_no_drawn_scale_stands_as_written():
    from generators.room_layouts import _scaled
    assert _scaled([_line()], "normal") == [_line()]


@pytest.mark.parametrize("field, value", [("by", "shine"), ("from", 11), ("from", True)])
def test_a_bad_by_or_from_is_named(tmp_path, field, value):
    from generators.room_layouts import load_layouts
    from generators.topology.ruleset import RuleSetError
    src = (Path(__file__).resolve().parent.parent / "rules" / "rooms" / "layouts.toml").read_text(encoding="utf-8")
    shown = f'"{value}"' if isinstance(value, str) else str(value).lower()
    a = 'by = "clutter", from = 6 }'
    assert a in src
    p = tmp_path / "layouts.toml"
    p.write_text(src.replace(a, f'by = {shown}, from = 6 }}' if field == "by" else f'by = "clutter", from = {shown} }}'),
                 encoding="utf-8")
    with pytest.raises(RuleSetError) as exc:
        load_layouts(p)
    assert any(e.field.endswith(field) for e in exc.value.errors), str(exc.value)


def _clutter(spec):
    """The mean Clutter its rooms drew: how much lies about."""
    return sum(spec.layout["rooms"][r.id]["scales"]["clutter"] for r in spec.rooms) / len(spec.rooms)


@pytest.mark.slow
def test_a_temple_stands_clear_and_a_mine_is_a_mess():
    """A temple and a mine of raw rock have no boulder to lie about (S-505 task 7). A mine's
    mess is its loose debris, the Props the Clutter Scale moves (``rules/decor/rooms.toml``)."""
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan

    def plan(theme):
        return ZonePlan(name="rl", zone_type="dungeon", room_count=16, layout="graph", walls="hewn",
                        dungeon_theme=theme, verticality="flat").validate()
    temple = sum(_clutter(plan_to_spec(plan("temple"), seed=s)) for s in range(6)) / 6
    mine = sum(_clutter(plan_to_spec(plan("mine_delve"), seed=s)) for s in range(6)) / 6
    assert temple < 2.5 < 4.5 < mine


def test_a_rooms_draw_is_on_the_sidecar_for_step_11():
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    spec = plan_to_spec(ZonePlan(name="rl", zone_type="dungeon", room_count=8, layout="graph").validate(), seed=2)
    assert all("clutter" in spec.layout["rooms"][r.id]["scales"] for r in spec.rooms)


@pytest.mark.parametrize("race, seed", [("goblin", 3), ("giant", 3), ("", 2)])
def test_a_room_with_a_dais_was_drawn_a_dais_room_at_the_top_of_its_bands(race, seed):
    """The dais is decided before a room's size (S-426-Req-1): every room that holds one was
    drawn a dais room, at least a large room's class, its height at its race's band top before
    the room types' ceilings; a recipe that may put one up sets its odds."""
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from generators.room_layouts import dais_odds
    spec = plan_to_spec(ZonePlan(name="rl", zone_type="dungeon", room_count=12, dungeon_race=race,
                                 verticality="moderate").validate(), seed=seed)
    recs = spec.layout["rooms"]
    # A heap of fallen rock is a dais to the walk, but no platform.
    holding = [r for r in spec.rooms if any(f.kind == DAIS and f.steps_side != "heap" for f in r.features)]
    assert holding
    for r in holding:
        rec = recs[r.id]
        assert rec["dais_room"] and rec["drawn"] in ("large", "huge")
        assert rec["dais_odds"] == pytest.approx(dais_odds(rec["kind"], spec.dungeon_theme, bool(race)), abs=1e-6)
    # An unthemed chamber takes its kind's recipe: the line's own chance.
    assert dais_odds("chamber", "", False) == pytest.approx(0.25)
    assert dais_odds("deep", "", False) == 1.0


def test_what_stands_on_a_stage_stands_on_its_floor():
    """An altar on a stage stands by the middle of the stage's floor, not by its corners' mean:
    a stage's corners crowd along a wandering wall, and lizardman seed 13's shrine altar stood
    through that wall, the gate finding an open seam at its foot (S-426). The wing layers
    (rules/topology/layers) changed that build; seed 1's room_5 is a shrine stage that spans
    its walls the same way. Seed 3's room_6 since S-505 task 7: seed 1's room_5 stands on raw
    rock, where the platform is a mound."""
    import numpy as np
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from generators.geometry import spans_walls
    spec = plan_to_spec(ZonePlan(name="rl", zone_type="dungeon", room_count=12, dungeon_race="lizardman",
                                 verticality="moderate").validate(), seed=3)
    room = next(r for r in spec.rooms if r.id == "room_6")
    stage, altar = room.features[:2]
    assert spans_walls(stage, room) and altar.kind == "plinth"
    assert room.outline.contains(np.array(altar.plan)).all()


def _aisle_room(doors):
    from generators.room_layouts import Ask
    room = RoomSpec("r", 0.0, 0.0, width=200.0, depth=100.0, height=40.0)
    placed = place(room, doors, [], [Ask(DAIS, "far_end", aisle=1.0, poi="boss")], 6.0, SQUARE, random.Random(1))
    return room, placed


def test_a_sunken_aisle_raises_both_long_sides_wall_to_wall():
    """A sunken aisle (S-427-Req-1): the walkway between the end doors stays at the floor, at
    least a third of the room across, and both sides along it rise as raised floor, wall to
    wall, their steps facing the walkway; the boss stands on the walkway's floor."""
    from generators.geometry import spans_walls
    room, placed = _aisle_room([("E", -9.0, 9.0), ("W", -9.0, 9.0)])
    sides = sorted((f for f in placed.features if f.kind == DAIS), key=lambda f: f.steps_side)
    assert [f.steps_side for f in sides] == ["N", "S"]
    assert all(spans_walls(f, room) and f.height > 0 for f in sides)
    south_top = max(p[1] for p in sides[0].plan)
    north_foot = min(p[1] for p in sides[1].plan)
    assert north_foot - south_top >= room.depth / 3
    boss = next(p for p in placed.pois if p.purpose == "boss")
    assert south_top < boss.y < north_foot and boss.z == room.floor_z


def test_a_side_door_keeps_its_way_through_the_raised_side():
    """A door in a side wall keeps its way down to the walkway at the floor: that side stands
    in two pieces either side of it, a cross passage (S-427-Req-1)."""
    room, placed = _aisle_room([("E", -9.0, 9.0), ("W", -9.0, 9.0), ("N", -9.0, 9.0)])
    north = [f for f in placed.features if f.kind == DAIS and f.steps_side == "S"]
    assert len(north) == 2
    west, east = sorted(north, key=lambda f: min(p[0] for p in f.plan))
    assert max(p[0] for p in west.plan) < -9.0 and min(p[0] for p in east.plan) > 9.0


def test_a_side_door_by_a_corner_takes_no_aisle():
    """The floor between a side door's way and the end wall is too short to raise: the side would
    stop short of its wall, so the room takes no aisle (S-427-Req-1)."""
    _room, placed = _aisle_room([("E", -9.0, 9.0), ("W", -9.0, 9.0), ("N", 60.0, 78.0)])
    assert sum(f.kind == DAIS for f in placed.features) <= 1     # a stage or a dais, never one side


def test_doors_on_every_wall_of_an_end_take_no_aisle():
    """The end doors' ways leave no side deep enough: a stage or a dais instead, never one side."""
    room, placed = _aisle_room([("E", -45.0, -27.0), ("W", 27.0, 45.0)])
    assert sum(f.kind == DAIS for f in placed.features) <= 1


def test_a_sunken_aisles_poi_stands_on_its_middle_line_with_no_pillar_in_it():
    """S-426 task 6: the walkway leads to its POI, on its middle line short of the far end; no
    pillar stands in it, and no block without a POI of its own (a throne's plinth)."""
    from generators.room_layouts import HEAD_BACK_H, Ask
    room = RoomSpec("r", 0.0, 0.0, width=200.0, depth=100.0, height=40.0)
    asks = [Ask(DAIS, "far_end", aisle=1.0, poi="boss"), Ask("plinth", "on_dais", height_h=1.0),
            Ask(PILLAR, "rows", spacing_h=8.0)]
    placed = place(room, [("W", -9.0, 9.0)], [], asks, 6.0, SQUARE, random.Random(1), break_up=True)
    south, north = sorted((f for f in placed.features if f.kind == DAIS), key=lambda f: f.steps_side)
    foot, head = max(p[1] for p in south.plan), min(p[1] for p in north.plan)
    boss = next(p for p in placed.pois if p.purpose == "boss")
    assert boss.y == pytest.approx((foot + head) / 2, abs=1.0)
    assert boss.x == pytest.approx(100.0 - HEAD_BACK_H * 6.0, abs=8.0), "short of the far (east) end"
    assert not [f for f in placed.features if f.kind == "plinth"]
    for pillar in (f for f in placed.features if f.kind == PILLAR):
        assert all(not (-15.0 < y < 15.0) for _x, y in pillar.plan), pillar.plan


def _sides_at_fault(grid, doors, sides):
    """What is wrong with each raised side of an aisle: (which side, the fault). Its floor past
    its own front line, but for the side doors' ways, is to be covered to within a step's tread
    (3 u), and its pieces between two doors are to be one height."""
    import numpy as np
    from scipy.ndimage import binary_opening
    from generators import room_layouts as R
    from generators.shapes.flights import TREAD_DEPTH
    reach = R.SPINE_HALF_H * grid.h + R.CELL
    gx, gy = np.meshgrid(np.arange(grid.x0 + 0.5, grid.x1), np.arange(grid.y0 + 0.5, grid.y1),
                         indexing="ij")
    o = grid.room.outline                       # None: the room is its box, all floor
    floor = np.ones(gx.shape, bool) if o is None else \
        o.contains(np.stack([gx.ravel(), gy.ravel()], 1)).reshape(gx.shape)
    patch = np.ones((int(TREAD_DEPTH) + 1,) * 2, bool)
    faults = []
    for steps in sorted({f.steps_side for f in sides}):
        far = {"N": "S", "S": "N", "E": "W", "W": "E"}[steps]
        k = 1 if far in "NS" else 0
        sign = 1.0 if far in "NE" else -1.0
        mine = [f for f in sides if f.steps_side == steps]
        front = min(sign * p[k] for f in mine for p in f.plan)
        across, along = (gy, gx) if k == 1 else (gx, gy)
        ways = [(c0 - reach, c1 + reach) for side, c0, c1 in doors if side == far]
        bare = floor & (sign * across > front)
        for f in mine:
            hit = np.zeros(gx.shape, bool)
            for (ax, ay), (bx, by) in zip(f.plan, list(f.plan[1:]) + list(f.plan[:1])):
                if ay != by:
                    hit ^= ((ay > gy) != (by > gy)) & (gx < ax + (gy - ay) * (bx - ax) / (by - ay))
            bare &= ~hit
        for b0, b1 in ways:
            bare &= ~((along > b0) & (along < b1))
        if binary_opening(bare, patch).any():
            faults.append((far, "gap"))
        runs = sorted((min(p[1 - k] for p in f.plan), max(p[1 - k] for p in f.plan), f.height) for f in mine)
        for (_a0, a1, high), (b0, _b1, other) in zip(runs, runs[1:]):
            if high != other and not any(a1 <= c0 + 1 and b0 >= c1 - 1 for c0, c1 in ways):
                faults.append((far, "two heights"))
    return faults


def _aisles_of(monkeypatch, race, seed):
    """The sunken aisles a graph dungeon of ``race`` draws at ``seed``: each room's id and its
    sides' faults, read as each aisle is laid."""
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from generators import room_layouts as R
    found, lay = [], R._aisle

    def spy(grid, ask, doors, axes=()):
        sides = lay(grid, ask, doors, axes)
        if sides:
            found.append((grid.room.id, _sides_at_fault(grid, list(doors), sides)))
        return sides
    with monkeypatch.context() as patch:
        patch.setattr(R, "_aisle", spy)
        plan_to_spec(ZonePlan(name="rl", zone_type="dungeon", room_count=12, dungeon_race=race,
                              layout="graph", verticality="moderate").validate(), seed=seed)
    return found


def test_a_raised_side_goes_round_a_walls_jog_in_one_height(monkeypatch):
    """Sarnak seed 13's throne room (look 427.1): the north wall jogs in, and the raised side
    before it used to stop short of the jog and stand in two heights."""
    assert _aisles_of(monkeypatch, "sarnak", 13) == [("room_11", [])]


@pytest.mark.slow
def test_every_raised_side_reaches_its_wall_in_one_height(monkeypatch):
    """Over seeds 0-39 of the race that draws most aisles (S-427-Req-1)."""
    found = [(seed, room, faults) for seed in range(40)
             for room, faults in _aisles_of(monkeypatch, "sarnak", seed)]
    assert len(found) >= 15
    assert [f for f in found if f[2]] == []


def _drawn_stages(monkeypatch, seed):
    """The built rooms of the 426.2 link's sarnak dungeon at ``seed`` whose dais line drew a
    stage, each with whether its platform runs wall to wall. Rooms of raw rock are left out:
    their platform is a mound (S-505)."""
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from generators import room_layouts as R
    from generators.geometry import spans_walls
    drawn, lay = set(), R._stage

    def spy(grid, ask, axes=(), any_depth=False):
        if any_depth:                       # asked so only where a built room's line drew one
            drawn.add(grid.room.id)
        return lay(grid, ask, axes, any_depth)
    with monkeypatch.context() as patch:
        patch.setattr(R, "_stage", spy)
        spec = plan_to_spec(ZonePlan(name="rl", zone_type="dungeon", room_count=12, dungeon_race="sarnak",
                                     layout="graph", verticality="moderate", decor="normal").validate(),
                            seed=seed)
    found = []
    for room in spec.rooms:
        if room.id in drawn:
            found.append((room.id, [spans_walls(f, room) for f in room.features if f.kind == DAIS]))
    return found


def test_a_drawn_stage_is_found_past_a_walls_jog(monkeypatch):
    """Sarnak seed 6's throne room: at the depth its share gives, every end's front meets a jog in
    the wall, and it used to take an ordinary dais instead (S-426-Req-2)."""
    assert _drawn_stages(monkeypatch, 6) == [("room_11", [True])]


@pytest.mark.slow
def test_every_drawn_stage_runs_wall_to_wall(monkeypatch):
    """Over seeds 0-19 at the 426.2 link's settings (S-426-Req-2)."""
    found = [(seed, room, spans) for seed in range(20)
             for room, spans in _drawn_stages(monkeypatch, seed)]
    assert len(found) >= 4
    assert [f for f in found if f[2] != [True]] == []


def test_a_room_drawn_a_dais_room_takes_its_dais():
    """A room the layout drew a dais room (and sized for one) puts it up: its line's chance was
    the draw, so it rolls no second time (S-427-Req-2); a room drawn none takes none."""
    from generators.room_layouts import Ask
    room = RoomSpec("r", 0.0, 0.0, width=120.0, depth=120.0, height=40.0)
    line = [Ask(DAIS, "far_end", chance=0.3)]
    for seed in range(12):
        drawn = place(room, [("S", -9.0, 9.0)], [], line, 6.0, SQUARE, random.Random(seed), dais_room=(True, 0.1))
        bare = place(room, [("S", -9.0, 9.0)], [], line, 6.0, SQUARE, random.Random(seed), dais_room=(False, 0.1))
        assert [f.kind for f in drawn.features] == [DAIS] and bare.features == []


def test_a_dais_room_is_typed_to_a_kind_with_a_dais():
    """A drawn dais room whose depth pick has no dais line takes the nearest type that has one,
    the deeper on a tie; a pick with one stays (S-427-Req-2)."""
    from generators.semantics import _dais_typed
    temple = ("shrine", "sacrifice_chamber", "ossuary")
    assert _dais_typed(temple, "sacrifice_chamber", "chamber") == "ossuary"
    assert _dais_typed(temple, "shrine", "chamber") == "shrine"
    assert _dais_typed(("warren", "storeroom", "collapsed_gallery"), "warren", "chamber") == "storeroom"
    assert _dais_typed(("passage", "warren"), "warren", "passage") == "warren"
