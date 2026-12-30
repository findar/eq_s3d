"""A pinned seed builds (S-505 task 11, P-5-426): the smallest build that shows each cause of a
refused zone among seven themes of rock and ruin, graph, 12 + seed % 5 rooms, seeds 1 to 40."""
from __future__ import annotations

import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators import pipeline
from generators.builder import ZoneBuilder
from generators.geometry import _corridor_openings, room_mouths


def _spec(theme: str, seed: int):
    """The spec a generate with the seed pinned builds."""
    plan = ZonePlan.from_controls({"zone_type": "dungeon", "dungeon_theme": theme,
                                   "layout": "graph", "rooms": 12 + seed % 5})
    plan.name = f"pin_{theme}_{seed}"
    return pipeline._with_decor(plan_to_spec(plan, seed=seed))


def _mouth_reach(spec, room_id: str, corridor_id: str, end: str):
    """Where along its wall the mouth of ``corridor_id``'s door in ``room_id`` ends."""
    room = next(room for room in spec.rooms if room.id == room_id)
    plan = room_mouths(room, spec)[corridor_id, end].plan
    return plan.a, plan.b


def test_a_stair_replanned_after_a_room_floods_keeps_its_door_apart():
    """Sunken ruin seed 6: the flooded ``room_1`` sank after the conflicts pass, and the stair to
    ``room_5`` was planned again with its door in the door to ``room_4``."""
    spec = _spec("sunken_ruin", 6)
    room = next(room for room in spec.rooms if room.id == "room_1")
    openings = sorted((side, low, high)
                      for _cor, _end, side, low, high, *_rest in _corridor_openings(room, spec))
    for (side, _low, high), (next_side, next_low, _high) in zip(openings, openings[1:]):
        assert side != next_side or high <= next_low, openings


def test_a_mouth_stops_short_of_a_bridge_shaft():
    """Sunken ruin seed 13: the shaft of the Bridge next door starts at x 218.82, and a jamb of
    the mouth in ``room_2`` ran to 220.45, from where a player saw out."""
    _low, high = _mouth_reach(_spec("sunken_ruin", 13), "room_2", "corr_13", "from")
    assert high <= 218.82 + 0.3          # a jamb is judged 0.3 u in from its foot


def test_a_mouth_stops_short_of_its_own_stair_well():
    """Tomb seed 40: the well of the stair out of ``room_9`` ends at y 270.4, the door's edge,
    and the mouth's jamb ran 6.4 u on into it."""
    low, _high = _mouth_reach(_spec("tomb", 40), "room_9", "corr_1", "from")
    assert low >= 270.3


@pytest.mark.parametrize("theme, seed", [
    ("tomb", 17),   # a surround's corner and the roof's fell either side of a hundredth
    ("cave", 17),   # a winding leg came in past a breach's jambs: 11.8 u clear for 12
])
def test_the_walk_gate_passes_the_mesh(theme, seed, tmp_path):
    spec = _spec(theme, seed)
    result = ZoneBuilder(spec).build(output_dir=tmp_path, write_glb=False)
    report = pipeline.judge_walk(result, spec)
    assert [(found.room_id, found.reason) for found in report.outlines if not found.ok] == []
    assert report.passed and report.corridors_passed
