"""A pinned seed builds (S-505 task 11, P-5-426): the smallest build that shows each cause of a
refused zone among seven themes of rock and ruin, graph, 12 + seed % 5 rooms, seeds 1 to 40."""
from __future__ import annotations

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators import pipeline
from generators.geometry import _corridor_openings


def _spec(theme: str, seed: int):
    """The spec a generate with the seed pinned builds."""
    plan = ZonePlan.from_controls({"zone_type": "dungeon", "dungeon_theme": theme,
                                   "layout": "graph", "rooms": 12 + seed % 5})
    plan.name = f"pin_{theme}_{seed}"
    return pipeline._with_decor(plan_to_spec(plan, seed=seed))



def test_a_stair_replanned_after_a_room_floods_keeps_its_door_apart():
    """Sunken ruin seed 6: the flooded ``room_1`` sank after the conflicts pass, and the stair to
    ``room_5`` was planned again with its door in the door to ``room_4``."""
    spec = _spec("sunken_ruin", 6)
    room = next(room for room in spec.rooms if room.id == "room_1")
    openings = sorted((side, low, high)
                      for _cor, _end, side, low, high, *_rest in _corridor_openings(room, spec))
    for (side, _low, high), (next_side, next_low, _high) in zip(openings, openings[1:]):
        assert side != next_side or high <= next_low, openings
