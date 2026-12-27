"""A room whose walls are raw rock, earth or ice is never shaped as a mason's room (S-505-Req-1).

Plans only: the twelve themes at three seeds each, planned and dressed, nothing built. Each
zone is dressed twice, as it is now and with every room keeping the style it drew (the rule
left out), so a room the rule should not touch can be held to what it was.

A level roof is not tested: a hewn room's roof can come out level (every point of a facet room
stands on a wall or a Throat), with or without this rule."""

import pytest

from ai.expand import plan_to_spec
from ai.schema import VALID_DUNGEON_THEMES, ZonePlan
from generators import wall_styles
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
