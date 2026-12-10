"""Door width and ceiling by race (step 406, S-406-Req-1 and S-406-Req-2): a raced zone's
plain doors are cut its race's width and its passages splay out to them; its rooms take its
race's roof. Races with no row and un-raced zones keep their doors.
"""

import numpy as np
import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators import geometry, semantics


def _spec(race, seed):
    plan = ZonePlan(name="dw", zone_type="dungeon", dungeon_race=race, room_count=12,
                    verticality="moderate").validate()
    return plan_to_spec(plan, seed=seed)


@pytest.mark.parametrize("race", ["", "dragon"])
def test_a_race_with_no_row_keeps_its_doors(race):
    assert semantics.door_width_h(race) is None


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
