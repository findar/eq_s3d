"""Varied roofs (step 409, S-409-Req-1): a varied race's rooms, Box and Outline, fall in flat
panels to the head room a player needs, a ring by the walls keeping the room's top; the roof
stays closed to the walk gate. Flat and domed races keep their roofs.
"""

import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from analyzer.traverse import AgentModel, build_walk_surface, check_outline
from generators import geometry, semantics
from generators.outline import _wall_edges
from generators.wall_styles import MIN_HEAD, MIN_HEAD_H


def _spec(race, seed):
    plan = ZonePlan(name="cp", zone_type="dungeon", dungeon_race=race, room_count=12,
                    verticality="moderate").validate()
    return plan_to_spec(plan, seed=seed)


@pytest.fixture(scope="module")
def varied():
    return {race: _spec(race, 1) for race in ("froglok", "sarnak")}


def _head(race):
    return max(MIN_HEAD_H * semantics.body_height(race), MIN_HEAD)


@pytest.mark.parametrize("race", ["goblin", "troll"])
def test_a_race_whose_roof_isnt_varied_draws_no_panels(race):
    spec = _spec(race, 1)
    assert all(geometry.box_roof(r, spec) is None and geometry.outline_roof(r, spec) is None
               for r in spec.rooms)


def test_outline_panels_keep_the_ring_and_the_head_room(varied):
    panelled = 0
    for race, spec in varied.items():
        for room in spec.rooms:
            falls = geometry.outline_roof(room, spec) if room.outline is not None else None
            if falls is None:
                continue
            panelled += 1
            o = room.outline
            walls = {(min(a, b), max(a, b)) for a, b in _wall_edges(o.cells)}
            assert not any(o.drop), "a varied room draws no sloped fall of its own"
            for cell, fall in zip(o.cells, falls):
                if any((min(a, b), max(a, b)) in walls for a, b in zip(cell, cell[1:] + cell[:1])):
                    assert fall == 0, "a Cell on a wall keeps the room's top"
                lift = max(o.lift_at(i) for i in cell)
                assert room.height - lift - fall >= _head(race) - 1e-3, (room.id, "head room holds")
    assert panelled


def test_box_panels_keep_the_ring_and_the_head_room(varied):
    panelled = 0
    for race, spec in varied.items():
        for room in spec.rooms:
            roof = geometry.box_roof(room, spec) if room.outline is None else None
            if roof is None:
                continue
            panelled += 1
            xs, ys, off = roof
            ring = [off[i][j] for i in range(len(xs) - 1) for j in range(len(ys) - 1)
                    if i in (0, len(xs) - 2) or j in (0, len(ys) - 2)]
            assert not any(ring), "the ring by the walls keeps the room's top"
            flat = [v for col in off for v in col]
            assert max(flat) == 0, "a panel only falls"
            assert room.height + min(flat) >= _head(race) - 1e-3, (room.id, "head room holds")
    assert panelled


@pytest.mark.parametrize("race", ["froglok", "sarnak"])
def test_a_panelled_roof_is_closed_and_walkable(varied, race):
    spec = varied[race]
    agent = AgentModel()
    surf = build_walk_surface(geometry.build_mesh(spec).to_ter("cp"), agent)
    for room in spec.rooms:
        if room.outline is not None and geometry.outline_roof(room, spec):
            v = check_outline(surf, room, spec, agent)
            assert v.ok, (room.id, v.reason)
