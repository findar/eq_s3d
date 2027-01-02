"""A room whose walls are raw rock, earth or ice is never shaped as a mason's room (S-505-Req-1),
holds no cut block (S-507-Req-1; a throne's seat is a swell of its floor, S-509-Req-5)
and, where large, no wide bare stretch
(S-507-Req-2). A room of the mine's or the cave's own rock is large from 4,000 square units,
and none of those stands empty (S-508-Req-4).

Plans only: the twelve themes at three seeds each, planned and dressed, nothing built. Each
zone is dressed twice, as it is now and with every room keeping the style it drew (the rule
left out), so a room the rule should not touch can be held to what it was.

A level roof is not tested: a hewn room's roof can come out level (every point of a facet room
stands on a wall or a Throat), with or without this rule."""

import math
from typing import Tuple

import numpy as np
import pytest
from scipy.ndimage import distance_transform_edt

from ai.expand import plan_to_spec
from ai.schema import VALID_DUNGEON_THEMES, ZonePlan
from generators import room_layouts, wall_styles
from generators.builder import raw_rock_repeat
from generators.geometry import _bridge_slots, door_sills, room_doors, room_water_line
from generators.room_features import DAIS, HEAPED, PILLAR, PLINTH
from generators.semantics import body_height, lava_slots, room_race
from generators.textures.recipes import NATURAL, resolve

SEEDS = (1, 2, 3)
ROOMS = 16


def _spec(theme: str, seed: int, **fields):
    plan = ZonePlan(name="rock_rooms", zone_type="dungeon", room_count=ROOMS, size="medium",
                    layout="graph", dungeon_theme=theme, decor="none", **fields)
    return plan_to_spec(plan, seed=seed)


def _is_natural(material: str) -> bool:
    recipe = resolve(material)
    return recipe is not None and recipe.family in NATURAL


def _room(spec, room):
    """All that a room is: itself (its Outline, materials and features) and its record."""
    return next(r for r in spec.to_dict()["rooms"] if r["id"] == room.id), spec.layout["rooms"][room.id]


def _without_the_rule(patch):
    """Every room keeps the style it drew, as before the rule. ``raising=False`` so that on a
    tree with no rule the test fails on its rooms and not here."""
    patch.setattr(wall_styles, "geometry_style", lambda drawn, wall, styles: drawn, raising=False)


@pytest.mark.parametrize("theme", sorted(VALID_DUNGEON_THEMES))
def test_no_rock_room_is_a_box_and_laid_rooms_are_as_they_were(monkeypatch, theme):
    for seed in SEEDS:
        now = _spec(theme, seed)
        for room in now.rooms:
            if _is_natural(room.wall_material):
                where = f"{theme} seed {seed} {room.id}"
                assert now.layout["rooms"][room.id]["style"] != "built", f"{where}: a mason's room in rock"
                assert room.outline is not None, f"{where}: a plain rectangle"
        with monkeypatch.context() as patch:
            _without_the_rule(patch)
            before = _spec(theme, seed)
        for old, room in zip(before.rooms, now.rooms):
            where = f"{theme} seed {seed} {room.id}"
            if not _is_natural(room.wall_material):
                assert _room(now, room) == _room(before, old), where
                continue
            drawn = before.layout["rooms"][old.id]["style"]
            expected = "hewn" if drawn == "built" else drawn
            assert now.layout["rooms"][room.id]["style"] == expected, where
            if not _is_natural(room.floor_material):
                assert not room.outline.lift, f"{where}: a laid floor that rises"


def _widest_empty_circle(spec, room) -> Tuple[float, float]:
    """The floor of ``room`` (u2) and the widest circle (u across) of it with nothing standing
    in it, the way through counted as bare: a swell or a platform is floor."""
    grid = room_layouts.RoomGrid(room, room_doors(room, spec), _bridge_slots(room, spec) + lava_slots(room, spec),
                                 body_height(room_race(spec, room)), room_layouts.lava_rims(room, spec))
    bare = grid.floor.copy()
    for feature in room.features:
        if feature.kind != DAIS or feature.steps_side == HEAPED:
            bare &= ~room_layouts._cells_in(grid, feature.plan)
    widest = 2.0 * distance_transform_edt(np.pad(bare, 1)).max() * room_layouts.CELL
    return float(grid.floor.sum()) * room_layouts.CELL ** 2, float(widest)


@pytest.mark.parametrize("theme", sorted(VALID_DUNGEON_THEMES))
def test_a_rock_room_holds_no_block_and_no_wide_bare_stretch(theme):
    """A large room's bare stretch stays only where no column fits, and its record says so."""
    for seed in SEEDS:
        spec = _spec(theme, seed)
        for room in (r for r in spec.rooms if _is_natural(r.wall_material)):
            where = f"{theme} seed {seed} {room.id} {room.semantic_type}"
            assert not [f for f in room.features if f.kind == PLINTH], where
            floor, widest = _widest_empty_circle(spec, room)
            large = 4000 if raw_rock_repeat(room.wall_material) else 6000
            if floor > large and room_layouts.NO_ROOM_TO_HOLD not in spec.layout["rooms"][room.id]["dropped"]:
                assert widest <= 60.0, f"{where}: {widest:.0f} u bare on {floor:.0f} u2"


@pytest.mark.parametrize("race", ("", "goblin", "kobold"))
def test_a_rock_thrones_seat_is_a_swell_of_its_floor(race):
    """S-509-Req-5: the ruler's POI names a swell (a platform with no steps) whose top has room for
    the seat, and stands before the seat."""
    for seed in (1, 2, 5, 6, 9):
        spec = _spec("warren", seed, **({"dungeon_race": race} if race else {}))
        room = next(r for r in spec.rooms if r.semantic_type == "throne")
        where = f"{race or 'no race'} seed {seed} {room.id}"
        assert _is_natural(room.wall_material), where
        boss = next(p for p in room.pois if p.purpose == "boss")
        under = room.features[boss.feature]
        assert under.kind == DAIS and not under.steps_side, where
        across = body_height(room_race(spec, room)) + room_layouts.SEAT_ACROSS_OVER
        assert min(np.ptp(np.array(under.plan), axis=0)) >= across - 0.01, where
        middle = room_layouts._middle(under.plan)
        assert math.dist((boss.x, boss.y), middle) >= across / 2 - 0.01, where


def _holds_nothing(spec, room) -> bool:
    """Whether a player sees nothing from ``room``'s floor: no Feature, pool, water or ledge."""
    water = room_water_line(room, spec)
    return not (room.features or room_layouts.lava_rims(room, spec) or door_sills(room, spec)
                or (water is not None and water > room.floor_z))


@pytest.mark.parametrize("theme", sorted(VALID_DUNGEON_THEMES))
def test_no_large_room_of_the_mine_s_or_cave_s_rock_holds_nothing(theme):
    """One that takes nothing by the rules stays empty, and its record says so."""
    for seed in SEEDS:
        spec = _spec(theme, seed)
        for room in (r for r in spec.rooms if raw_rock_repeat(r.wall_material)):
            floor, _widest = _widest_empty_circle(spec, room)
            if floor > 4000 and room_layouts.NO_ROOM_TO_FILL not in spec.layout["rooms"][room.id]["dropped"]:
                assert not _holds_nothing(spec, room), f"{theme} seed {seed} {room.id}: {floor:.0f} u2"


def test_the_marked_room_of_the_fifth_blind_look_holds_something():
    """A mine's passage of 5,180 u2, 48 u wide, too narrow to read as bare, held nothing."""
    spec = _spec("mine_delve", 1826322109)
    room = next(r for r in spec.rooms if r.id == "room_2")
    floor, _widest = _widest_empty_circle(spec, room)
    assert floor > 4000 and raw_rock_repeat(room.wall_material)
    assert len(room.features) > 1, "one piece in a room over 90 u long"


def test_the_columns_of_a_large_room_differ_in_width():
    widths = [round(float(np.ptp(np.asarray(f.plan)[:, 0])))
              for seed in SEEDS for room in _spec("mine_delve", seed).rooms
              if _is_natural(room.wall_material) for f in room.features if f.kind == PILLAR]
    assert len(set(widths)) > 3, widths


def test_leaving_the_rule_out_leaves_a_masons_room_in_rock(monkeypatch):
    """The zones compared against really are without the rule."""
    _without_the_rule(monkeypatch)
    spec = _spec("ice_keep", 1)
    assert any(_is_natural(room.wall_material) and spec.layout["rooms"][room.id]["style"] == "built"
               for room in spec.rooms)


def test_a_plan_that_names_a_style_keeps_it():
    """An ice keep's walls are ice, and a plan that asks for masonry still gets it."""
    spec = _spec("ice_keep", 1, walls="built")
    assert any(_is_natural(room.wall_material) for room in spec.rooms)
    assert {record["style"] for record in spec.layout["rooms"].values()} == {"built"}
