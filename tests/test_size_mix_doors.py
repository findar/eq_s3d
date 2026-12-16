"""Size mix and door places (step 401, S-401-Req-1 and S-401-Req-2): a raced zone's room
classes stretch to its race's size mix, and its doors leave their walls' middles at its
race's share, inside step 391's corner margins; un-raced zones and the dragon draw as before.
"""

import math

import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators import layout, semantics

CLASSES = list(semantics.CLASS_POSITION)


@pytest.mark.parametrize("race", ["", "dragon"])
def test_a_race_with_no_row_keeps_the_class_band(race):
    for shift in semantics.SIZE_SHIFT.values():
        for size in CLASSES:
            assert semantics.class_side(size, race, shift) == pytest.approx(
                semantics.room_side(race, semantics.band_position(size, shift)))
    assert semantics.door_middle_chance(race) == 1.0


@pytest.mark.parametrize("race", sorted(semantics.SIZE_MIX))
def test_a_raced_great_hall_is_its_mix_over_the_medium(race):
    """Huge is the great hall, at the footprint band's top; the classes rise from the band
    floor; a medium room sits the mix under the hall in area unless that would sink it past
    SIZE_MIX_DEPTH."""
    h = semantics.body_height(race)
    s0, s1 = semantics.ROOM_SIDE_LIMIT
    mix = semantics.SIZE_MIX[race]
    sides = [semantics.class_side(c, race) / h for c in CLASSES]
    assert sides == sorted(sides)
    assert sides[0] == pytest.approx(s0)
    assert sides[-1] == pytest.approx(s1)
    ratio = (sides[-1] / sides[CLASSES.index("medium")]) ** 2
    if math.log(mix) / (2 * math.log(sides[-1] / s0)) <= semantics.SIZE_MIX_DEPTH:
        assert ratio == pytest.approx(mix)
    else:
        assert ratio < mix
        assert sides[CLASSES.index("medium")] == pytest.approx(
            s0 * (sides[-1] / s0) ** (1 - semantics.SIZE_MIX_DEPTH))
    for shift in semantics.SIZE_SHIFT.values():
        for c in CLASSES:
            assert s0 * h - 1e-6 <= semantics.class_side(c, race, shift) <= s1 * h + 1e-6


def _doors(spec):
    rooms = {r.id: r for r in spec.rooms}
    for c in spec.corridors:
        if c.steps or getattr(c, "side", ""):
            continue
        for rid, x, y in ((c.from_room, c.from_x, c.from_y), (c.to_room, c.to_x, c.to_y)):
            r = rooms.get(rid)
            if r is None:                             # the way in, or a corridor's end
                continue
            dx, dy = x - r.center_x, y - r.center_y
            if abs(abs(dx) - r.width / 2) <= abs(abs(dy) - r.depth / 2):
                yield c, r, abs(dy), r.depth / 2      # an E or W wall
            else:
                yield c, r, abs(dx), r.width / 2      # an N or S wall


def _spec(race, seed):
    plan = ZonePlan(name="mix", zone_type="dungeon", dungeon_race=race, room_count=12,
                    verticality="moderate").validate()
    return plan_to_spec(plan, seed=seed)


def test_raced_doors_leave_the_middle_within_the_corner_margin():
    """An ogre warren's doors: some off their walls' middles (past DOOR_OFF_MIDDLE), each
    corner_margin plus half its corridor in from the wall's ends. Seed 3 since the warren's den
    wing (laid out whole): seeds 1 and 2 put every door at its wall's middle now."""
    off = 0
    n = 0
    for seed in (1, 2, 3):
        for c, r, along, half in _doors(_spec("ogre", seed)):
            n += 1
            if along > 1e-6:
                off += along >= layout.DOOR_OFF_MIDDLE * half - 1e-6
                assert half - along >= layout.corner_margin(2 * half) + c.width / 2 - 1e-6, (
                    seed, c.id, r.id)
    assert 0 < off < n


def test_an_unraced_zone_keeps_its_doors_where_they_were():
    """No race: the door places draw nothing (the human's 0.39 waits for a human builder
    race, as step 397's finish did)."""
    spec = _spec("", 1)
    gen = layout.LayoutGenerator(seed=1)
    rooms = {r.id: r for r in spec.rooms}
    for c in spec.corridors[:4]:
        a, b = rooms[c.from_room], rooms[c.to_room]
        assert gen._race_door_across(a, b, gen._exit_axis_x(a, b)) is None
