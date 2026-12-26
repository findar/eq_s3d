"""No large room of a dungeon stands as one empty box: a floor still bare after its recipe is broken up
by pillars (``room_layouts._break_up``). Plans only, about 2 s each."""

from dataclasses import asdict

import numpy as np
import pytest
from scipy.ndimage import distance_transform_edt

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators import room_layouts
from generators.geometry import _bridge_slots, room_doors
from generators.semantics import body_height, lava_slots, room_race

THEMES = ("cave", "corrupted_sanctum", "fortress", "ice_keep", "lava_forge", "mine_delve", "sunken_ruin",
          "temple", "tomb", "war_city", "warren", "wizard_lair")


def _planned(theme="", seed=1, **controls):
    plan = ZonePlan(name="bare", zone_type="dungeon", layout="graph", room_count=16, dungeon_theme=theme,
                    **controls).validate()
    return plan_to_spec(plan, seed=seed)


def _widest_bare_circle(spec, room) -> float:
    """The radius, in body heights, of the widest circle of ``room``'s floor clear of walls, pools and
    Features, on the plan grid the generator places them on."""
    height = body_height(room_race(spec, room))
    slots = _bridge_slots(room, spec) + lava_slots(room, spec)
    grid = room_layouts.RoomGrid(room, room_doors(room, spec, None), slots, height,
                                 room_layouts.lava_rims(room, spec))
    bare = grid.floor.copy()
    for cells in [grid.rect(s) for s in slots] + [grid.footprint(f.plan) for f in room.features]:
        bare &= ~cells
    return distance_transform_edt(np.pad(bare, 1)).max() * room_layouts.CELL / height


@pytest.mark.parametrize("theme", THEMES)
def test_no_hall_stands_bare(theme):
    """Over 6.5 body heights a floor takes pillars, and none stands round the room's one lamp, which
    hangs over its middle: it would light no side of that pillar."""
    spec = _planned(theme)
    lamps = [(lamp.x, lamp.y) for lamp in spec.lights]
    for room in spec.rooms:
        record = spec.layout["rooms"][room.id]
        if "pillar at a bare floor" not in record["dropped"]:
            assert _widest_bare_circle(spec, room) <= 6.5, room.id
        for pillar in room.features[len(room.features) - record.get("bare_pillars", 0):]:
            (x0, y0), (x1, y1) = np.min(pillar.plan, axis=0), np.max(pillar.plan, axis=0)
            assert not any(x0 <= x <= x1 and y0 <= y <= y1 for x, y in lamps), room.id


@pytest.mark.parametrize("theme", ["", "fortress", "cave", "war_city"])
def test_structure_0_stays_bare(theme):
    """A room drawn at Structure 0 has nothing built in it. The control at 0 only leans the draw."""
    records = [r for seed in (1, 2) for r in _planned(theme, seed, structure=0).layout["rooms"].values()]
    plain = [r for r in records if r["scales"]["structure"] == 0]
    assert plain and not any("bare_pillars" in r for r in plain)


@pytest.mark.parametrize("theme, seed", [("fortress", 1), ("temple", 2), ("lava_forge", 1)])
def test_nothing_else_moves(monkeypatch, theme, seed):
    """The rule draws from a stream of its own and lists its pillars last: without it a plan has the same
    rooms, passages, lamps and first Features. Only the pillars and the roofs raised over them differ."""
    with_rule = _planned(theme, seed)
    monkeypatch.setattr(room_layouts, "BARE_H", 1e9)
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
