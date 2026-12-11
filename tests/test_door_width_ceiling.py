"""Door width and ceiling by race (step 406, S-406-Req-1 and S-406-Req-2): a raced zone's
plain doors are cut its race's width and its passages splay out to them; its rooms take its
race's roof. Races with no row and un-raced zones keep their doors and roofs.
"""

import random

import numpy as np
import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators import geometry, semantics
from generators.outline import add_relief, draw_outline


def _spec(race, seed):
    plan = ZonePlan(name="dw", zone_type="dungeon", dungeon_race=race, room_count=12,
                    verticality="moderate").validate()
    return plan_to_spec(plan, seed=seed)


@pytest.mark.parametrize("race", ["", "dragon"])
def test_a_race_with_no_row_keeps_its_doors_and_roofs(race):
    assert semantics.door_width_h(race) is None
    assert semantics.ceiling_profile(race) == "flat"


def test_an_unraced_zone_cuts_no_door_wider():
    spec = _spec("", 1)
    for room in spec.rooms:
        assert geometry.door_flares(room, spec) == {}
        (x0, y0, _), (x1, y1, _) = room.bounds
        ext = {"S": (x0, x1), "N": (x0, x1), "W": (y0, y1), "E": (y0, y1)}
        plain = geometry._door_openings(room, spec)
        assert geometry.room_doors(room, spec) == [
            (side, c0, c1) for side in sorted(plain)
            for c0, c1, _t in geometry._merge_openings(plain[side], *ext[side])]


@pytest.mark.parametrize("race,seed", [("goblin", 2), ("sarnak", 3), ("giant", 1)])
def test_a_raced_door_is_its_race_width_and_its_mouth_meets_it(race, seed):
    """Each flared door is cut its race's width (within the jitter, and short only where a
    wall's end or another door stops it); its room's door is cut that wide, and the passage's
    mouth splays exactly to the cut."""
    spec = _spec(race, seed)
    h = semantics.body_height(race)
    want = semantics.door_width_h(race) * h
    widths = []
    for room in spec.rooms:
        flares = geometry.door_flares(room, spec)
        mouths = geometry.room_mouths(room, spec)
        doors = geometry.room_doors(room, spec)
        for cor, end, side, c0, c1, _top, _floor in geometry._corridor_openings(room, spec):
            if (cor.id, end) not in flares:
                continue
            lo, hi = flares[(cor.id, end)]
            assert cor.width == pytest.approx(semantics.CORRIDOR_WIDTH_H * h)
            assert lo <= (want - cor.width) / 2 * (1 + geometry.FLARE_JITTER) + 1e-6
            assert hi <= (want - cor.width) / 2 * (1 + geometry.FLARE_JITTER) + 1e-6
            assert any(s == side and d0 <= c0 - lo + 1e-6 and d1 >= c1 + hi - 1e-6 for s, d0, d1 in doors)
            if (cor.id, end) in mouths:
                assert mouths[(cor.id, end)][:2] == (lo, hi) or room.outline is not None
            widths.append((c1 - c0 + lo + hi) / h)
    assert widths
    assert abs(float(np.median(widths)) - semantics.door_width_h(race)) <= 0.5


def test_a_dome_lifts_the_middle_over_the_walls():
    box = (0.0, 0.0, 120.0, 100.0)
    rng = random.Random(4)
    o = draw_outline(box, [("S", 50.0, 70.0)], [], complex="voronoi", cell_size=24.0, shape="blob",
                     fill=0.8, rng=rng, wobble=4.0)
    flat = draw_outline(box, [("S", 50.0, 70.0)], [], complex="voronoi", cell_size=24.0, shape="blob",
                        fill=0.8, rng=random.Random(4), wobble=4.0)
    add_relief(o, 60.0, 0.0, 0.0, min_head=12.0, scale=30.0, rng=random.Random(1), dome=24.0)
    add_relief(flat, 60.0, 0.0, 0.0, min_head=12.0, scale=30.0, rng=random.Random(1))
    assert not flat.drop or max(flat.drop) == 0.0
    pts = np.array(o.verts)
    d = geometry_wall_distance(o, pts)
    drop = np.array(o.drop)
    assert drop.max() > 0
    assert drop[d >= 0.66 * d.max()].max() == pytest.approx(0.0)
    assert drop.max() <= 60.0 - 12.0 + 1e-6


def geometry_wall_distance(o, pts):
    from generators.outline import _wall_distance
    return _wall_distance(o, pts)


@pytest.mark.parametrize("race", sorted(semantics.CEILING))
def test_race_roofs_follow_the_profile(race):
    """Flat races draw no roof of their own; varied ones a fall in VARIED_FALL; domed ones a
    dome on about DOME_CHANCE of rooms."""
    from generators.wall_styles import _race_roof
    roofs = [_race_roof(race, 7, f"room_{i}")[:2] for i in range(200)]
    profile = semantics.ceiling_profile(race)
    if profile == "flat":
        assert set(roofs) == {(None, 0.0)}
    elif profile == "varied":
        assert all(semantics.VARIED_FALL[0] <= f <= semantics.VARIED_FALL[1] and d == 0 for f, d in roofs)
    else:
        domed = [d for f, d in roofs if d > 0]
        assert all(f is None for f, _d in roofs)
        assert abs(len(domed) / len(roofs) - semantics.DOME_CHANCE) < 0.1
        assert all(semantics.DOME_FALL[0] <= d <= semantics.DOME_FALL[1] for d in domed)


def test_a_ladder_keeps_the_door_its_outline_was_drawn_round():
    """S-411: froglok seed 65's corr_8. The room's Outline is drawn at plan time round a raced
    door's flare; the ladders are chosen at build, and a ladder up the ramp's leg then made the
    door not a plain passage's, so the wall stood unflared across it. Choosing the ladders
    changes no room's flares. Seed 229 since S-415 (the great hall's ways grow first): no
    seed from 65 to 228 puts a ladder up a ramp's leg, and 229 is the first from 65 that does."""
    from generators import ladders
    spec = _spec("froglok", 229)
    before = {room.id: geometry.door_flares(room, spec) for room in spec.rooms}
    picked = ladders.choose(spec)
    assert any(c.ladder and c.steps == 0 for c in spec.corridors if c.id in picked)
    assert {room.id: geometry.door_flares(room, spec) for room in spec.rooms} == before
