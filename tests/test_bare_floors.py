"""No large room of a dungeon stands as one empty box: a floor still bare after its recipe is broken up
by pillars and fallen rocks (``room_layouts._break_up``). A room of raw rock has no fallen rock
(S-505 task 7), so the width is held only in rooms of laid walls: 17 of the 102 raw rock rooms of
the twelve themes at seed 1 are over it. And what stands in a room hides no doorway,
and a pillar in raw rock is no square box. Plans only, about 2 s each."""

from dataclasses import asdict

import numpy as np
import pytest
from scipy.ndimage import distance_transform_edt

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators import room_layouts
from generators.geometry import _bridge_slots, room_doors
from generators.room_features import BOULDER, DAIS, PILLAR, PLINTH, ROUGH
from generators.semantics import body_height, lava_slots, room_race
from generators.textures.recipes import NATURAL, resolve

THEMES = ("cave", "corrupted_sanctum", "fortress", "ice_keep", "lava_forge", "mine_delve", "sunken_ruin",
          "temple", "tomb", "war_city", "warren", "wizard_lair")


def _planned(theme="", seed=1, **controls):
    plan = ZonePlan(name="bare", zone_type="dungeon", layout="graph", room_count=16, dungeon_theme=theme,
                    **controls).validate()
    return plan_to_spec(plan, seed=seed)


@pytest.fixture
def planned(shared_results):
    """A theme's plan at seed 1, made once a session."""
    return lambda theme: shared_results.get(("s502-bare", theme), lambda key: _planned(theme))


def _natural_wall(room) -> bool:
    return resolve(room.wall_material).family in NATURAL


def _limit(spec, room) -> float:
    """The widest bare circle ``room`` may keep, in body heights: less in a rough room, one whose
    finish is rough or whose wall is raw rock, earth or ice."""
    complex_name = spec.layout["rooms"][room.id].get("complex", "")
    rough = room_layouts.FORM_OF_COMPLEX.get(complex_name) == ROUGH or _natural_wall(room)
    return 4.5 if rough else 5.0


def _widest_bare_circle(spec, room) -> float:
    """The radius, in body heights, of the widest circle of ``room``'s floor clear of walls, pools and
    Features, on the plan grid the generator places them on."""
    height = body_height(room_race(spec, room))
    slots = _bridge_slots(room, spec) + lava_slots(room, spec)
    grid = room_layouts.RoomGrid(room, room_doors(room, spec, None), slots, height,
                                 room_layouts.lava_rims(room, spec))
    bare = grid.floor.copy()
    for feature in room.features:
        bare &= ~grid.footprint(feature.plan)
    return distance_transform_edt(np.pad(bare, 1)).max() * room_layouts.CELL / height


@pytest.mark.parametrize("theme", THEMES)
def test_no_hall_stands_bare(planned, theme):
    """Over its limit a floor takes pillars, and none stands round the room's lamp, which hangs
    over its middle: it would light no side of that pillar. A lamp of another Level is no matter."""
    spec = planned(theme)
    for room in spec.rooms:
        record = spec.layout["rooms"][room.id]
        if "pillar at a bare floor" not in record["dropped"] and not _natural_wall(room):
            assert _widest_bare_circle(spec, room) <= _limit(spec, room), room.id
        lamps = [(lamp.x, lamp.y) for lamp in spec.lights
                 if room.floor_z <= lamp.z <= room.floor_z + room.height]
        for added in room.features[len(room.features) - record.get("bare_pillars", 0):]:
            (x0, y0), (x1, y1) = np.min(added.plan, axis=0), np.max(added.plan, axis=0)
            assert not any(x0 <= x <= x1 and y0 <= y <= y1 for x, y in lamps), room.id


def test_nearly_every_bare_hall_has_somewhere_for_a_pillar(planned):
    records = [r for theme in THEMES for r in planned(theme).layout["rooms"].values()]
    nowhere = [r for r in records if "pillar at a bare floor" in r["dropped"]]
    assert len(nowhere) <= 0.1 * len(records), (len(nowhere), len(records))


def _hidden_doorways(spec, room):
    """The pillars, blocks and boulders of ``room`` that stand within 4.2 body heights straight
    ahead of a doorway and cover a quarter of its width or more. What stands on a platform is
    above the doorway's view and left out."""
    height = body_height(room_race(spec, room))
    (x0, y0, _), (x1, y1, _) = room.bounds
    walls = {"N": y1, "S": y0, "E": x1, "W": x0}
    platforms = [(np.min(f.plan, axis=0), np.max(f.plan, axis=0)) for f in room.features if f.kind == DAIS]
    for feature in room.features:
        lo, hi = np.min(feature.plan, axis=0), np.max(feature.plan, axis=0)
        middle = np.mean(feature.plan, axis=0)
        if feature.kind not in (PILLAR, PLINTH, BOULDER) or any(
                (a <= middle).all() and (middle <= b).all() for a, b in platforms):
            continue
        for side, c0, c1 in room_doors(room, spec, None):
            along, out = (0, 1) if side in "NS" else (1, 0)
            near = min(abs(lo[out] - walls[side]), abs(hi[out] - walls[side]))
            if near < 4.2 * height and min(hi[along], c1) - max(lo[along], c0) >= 0.25 * (c1 - c0):
                yield feature.kind, side


@pytest.mark.parametrize("theme", THEMES)
def test_nothing_stands_ahead_of_a_doorway(planned, theme):
    spec = planned(theme)
    assert not {room.id: found for room in spec.rooms if (found := list(_hidden_doorways(spec, room)))}


def _is_square_box(plan) -> bool:
    """Whether ``plan`` has four corners, each a right angle."""
    sides = np.roll(plan, -1, axis=0) - np.asarray(plan)
    return len(plan) == 4 and all(abs(np.dot(a, b)) < 1e-6 for a, b in zip(sides, np.roll(sides, -1, axis=0)))


@pytest.mark.parametrize("theme", THEMES)
def test_no_pillar_in_raw_rock_is_a_square_box(planned, theme):
    spec = planned(theme)
    boxes = [(room.id, f.plan) for room in spec.rooms if _natural_wall(room)
             for f in room.features if f.kind == PILLAR and _is_square_box(f.plan)]
    assert not boxes


@pytest.mark.parametrize("theme", ["", "fortress", "cave", "war_city"])
def test_structure_0_stays_bare(theme):
    """A room of laid walls drawn at Structure 0 has nothing built in it. The control at 0 only leans
    the draw. A large room of raw rock still keeps its columns: they are its rock, not a thing built
    in it (S-507-Req-2)."""
    records = [spec.layout["rooms"][room.id]
               for spec in (_planned(theme, seed, structure=0) for seed in (1, 2))
               for room in spec.rooms if not _natural_wall(room)]
    plain = [r for r in records if r["scales"]["structure"] == 0]
    assert not any("bare_pillars" in r for r in plain)
    assert plain or theme in ("", "cave")      # every room of these two can be raw rock


@pytest.mark.parametrize("theme, seed", [("fortress", 1), ("temple", 2), ("lava_forge", 1)])
def test_nothing_else_moves(monkeypatch, theme, seed):
    """The rule draws from a stream of its own and lists its pillars last: without it a plan has the same
    rooms, passages, lamps and first Features. Only the pillars and the roofs raised over them differ."""
    monkeypatch.setattr(room_layouts, "_hold_up", lambda *args: None)    # another rule: rock rooms
    with_rule = _planned(theme, seed)
    monkeypatch.setattr(room_layouts, "_break_up", lambda *args: [])
    without = _planned(theme, seed)
    assert [asdict(c) for c in with_rule.corridors] == [asdict(c) for c in without.corridors]
    assert [asdict(lamp) for lamp in with_rule.lights] == [asdict(lamp) for lamp in without.lights]
    added = 0
    for room, plain in zip(with_rule.rooms, without.rooms, strict=True):
        count = with_rule.layout["rooms"][room.id].get("bare_pillars", 0)
        added += count
        new, old = asdict(room), asdict(plain)
        new["features"] = new["features"][:len(new["features"]) - count]
        if count:
            new["height"], new["prop_hints"] = old["height"], old["prop_hints"]
        assert new == old, room.id
    assert added
