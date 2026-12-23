"""Size mix and door places (step 401, S-401-Req-1 and S-401-Req-2): a raced zone's room
classes stretch to its race's size mix, and its doors leave their walls' middles at its
race's share, inside step 391's corner margins; un-raced zones and the dragon draw as before.
"""

import math
import statistics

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


def _graph(nodes):
    from generators.topology.graph import Edge, Node, TopologyGraph
    ids = [n[0] for n in nodes]
    return TopologyGraph([Node(*n) for n in nodes], [Edge("d", r) for r in ids if r != "d"])


def test_a_raced_zone_draws_a_second_hall_at_the_lead_share():
    """S-401 task 5: with no other room at HALL_LEAD of the great hall's floor, its large room
    (before the bigger small one) is drawn there, long side at the band's top; one already
    there keeps every size; a race with no size mix draws none."""
    from generators.topology import embed
    g = _graph([("d", "deep", "huge"), ("e", "entrance", "medium"), ("m", "chamber", "large"),
                ("s", "chamber", "small")])
    drawn = {"d": (234.0, 200.0, 80.0), "e": (80.0, 72.0, 40.0), "m": (90.0, 130.0, 50.0),
             "s": (100.0, 140.0, 30.0)}
    sizes = dict(drawn)
    assert embed.crown_hall(g, sizes, "ogre") == "d"
    top = semantics.room_bands("ogre")[0][1]
    cap = embed.HALL_LEAD * sizes["d"][0] * sizes["d"][1]
    w, d, h = sizes["m"]
    assert (d, h) == (top, 50.0) and w * d == pytest.approx(cap)      # its long axis kept
    assert sizes["s"] == drawn["s"] and sizes["e"] == drawn["e"]
    again = dict(sizes)
    assert embed.second_hall(g, again, "d", cap, top) is None and again == sizes
    plain = dict(drawn)
    assert embed.crown_hall(g, plain, "") is None and plain == drawn


@pytest.mark.parametrize("seed", range(20))
def test_an_ogre_warrens_biggest_room_under_its_hall_stands_out(seed):
    """S-401 task 5 (the 23 December look, 401.1): at the link's settings, the biggest room
    under the great hall has at least twice the median floor under it (stock Oggok's p90 room
    over its median, 2.66). Before the second hall, seeds 1, 2, 4, 8 and 9 read 1.36 to 1.99:
    the rooms under the hall bunched at the large class's size."""
    plan = ZonePlan(name="mix", zone_type="dungeon", dungeon_race="ogre", dungeon_theme="warren",
                    room_count=12, verticality="moderate").validate()
    spec = plan_to_spec(plan, seed=seed)
    floors = sorted((r.width * r.depth * (r.outline.fill((0, 0, r.width, r.depth))
                                          if r.outline else 1.0) for r in spec.rooms), reverse=True)
    under = floors[1:]
    assert under[0] >= 2.0 * statistics.median(under), (seed, [round(a) for a in floors])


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
