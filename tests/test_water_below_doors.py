"""Water below doors (S-318, S-318-Req-1): a flooded room's water stands over no floor it
touches. Each door is either a ledge over the water, or under it, the corridor then flooded to
the same line (entered by water) up to a shore before its far end, or through to another pool
at the same line (``semantics.flood_levels``, ``geometry.corridor_water_line``).

Before step 318 every flooded room's water (0.6 H over its floor) stood over the floor of the
doors that met it flush: 178 of 178 water rooms over graph builds seeds 1-10 and 2001-2040.
A room that can't keep a whole-room flood under its doors keeps its water as a deep pool with a
ledge at each door (``semantics.place_lava``, kind "water"), so every water room keeps water."""

import functools

import numpy as np
import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from core.ter import FLAG_PASSABLE
from generators.geometry import _corridor_openings, build_mesh, corridor_water_line, room_water_line
from generators.semantics import FLOOD_FREEBOARD, FLOOD_MATERIAL, ROOM_TYPES, lava_pools

SETS = {"dungeon": {}, "cave": {"dungeon_theme": "cave"},
        "raced": {"districts": True, "district_relationship": "intrusion",
                  "district_plan": [{"purpose": "fortress", "race": "giant"},
                                    {"purpose": "warren", "race": "goblin"}]},
        "mine_temple": {"districts": True, "district_relationship": "sequential",
                        "district_plan": ["mine_delve", "temple"]}}
SEEDS = list(range(1, 11)) + list(range(2001, 2041))


@functools.lru_cache(maxsize=None)
def _spec(build, seed):
    zp = ZonePlan.from_controls(dict(SETS[build], zone_type="dungeon", room_count=12, verticality="moderate",
                                     layout="graph"), [])
    return plan_to_spec(zp, seed=seed, warnings=[])


def water_over_dry_floor(spec):
    """Each (room, corridor) where a room's water stands over a dry floor it touches: the
    door's floor under the water with the corridor not flooded, or flooded past its far end
    into a room not at the same line; or a ledge door less than ``FLOOD_FREEBOARD`` over it."""
    rooms = {r.id: r for r in spec.rooms}
    out = []
    for room in spec.rooms:
        level = room_water_line(room, spec)
        if level is None:
            continue
        for cor, end, *_rest, floor in _corridor_openings(room, spec):
            far = cor.to_z if end == "from" else cor.from_z
            other = rooms.get(cor.to_room if end == "from" else cor.from_room)
            if floor >= level:
                if floor < level + FLOOD_FREEBOARD - 1e-6:
                    out.append((room.id, cor.id, "ledge too low"))
                continue
            if corridor_water_line(cor, spec) is None:
                out.append((room.id, cor.id, "corridor not flooded"))
            elif far < level - 1e-6:
                pool = room_water_line(other, spec) if other is not None else None
                if pool is None or abs(pool - level) > 1e-6:
                    out.append((room.id, cor.id, "water over the far door"))
    return out


def _quick(build, seed):
    return pytest.param(build, seed, marks=() if seed <= 10 and build in ("cave", "mine_temple")
                        else pytest.mark.slow)


@pytest.mark.parametrize("build, seed", [_quick(b, s) for b in SETS for s in SEEDS])
def test_no_water_stands_over_a_floor_it_touches(build, seed):
    """S-318 task 1 (S-318-Req-1): over graph and raced builds, seeds 1-10 and 2001-2040, no
    room's water stands over a dry floor it touches."""
    spec = _spec(build, seed)
    assert water_over_dry_floor(spec) == []


def dry_water_rooms(spec):
    """Each water room with neither a flood nor a pool."""
    pooled = {p.room for p in lava_pools(spec) if p.kind == "water"}
    return [r.id for r in spec.rooms
            if getattr(ROOM_TYPES.get(r.semantic_type), "region", None) == "water"
            and room_water_line(r, spec) is None and r.id not in pooled]


@pytest.mark.parametrize("build, seed", [_quick(b, s) for b in SETS for s in SEEDS])
def test_every_water_room_keeps_its_water(build, seed):
    """S-318 task 1 (lead review): a water room keeps water, a flood or a pool, as often as
    before step 318 (every one)."""
    assert dry_water_rooms(_spec(build, seed)) == []


def test_seed_2082_room_2_is_entered_by_water():
    """The user's room (2026-12-06, mine_delve then temple, sequential, graph moderate 12, seed
    2031): its sump's water ran 3.6 u up the ramp from room_2 and stopped in a wall at the door.
    Now its corridor is flooded to the room's line, which stands under room_2's door. Seed 2031's
    room_4 and corr_2 until S-432 (the climax in the deepest room, descents on the main path): its
    mine has no sump now (no mine_temple seed from 2001 to 2081 has one); seed 2082's sump room_3,
    entered by corr_4, is the first. Its sump is room_2 since S-456 task 6 (Districts laid in
    before placement), still entered by corr_4, and its water draws slime (step 328), so the
    flood is read in the sump's own liquid (no mine_temple seed from 2083 to 2442 has a
    sump of plain water that its corridor floods)."""
    from generators.semantics import SLIME_MATERIAL, sump_slime
    spec = _spec("mine_temple", 2082)
    room = next(r for r in spec.rooms if r.id == "room_2")
    cor = next(c for c in spec.corridors if c.id == "corr_4")
    level = room_water_line(room, spec)
    assert level is not None and level > room.floor_z
    assert corridor_water_line(cor, spec) == pytest.approx(level)
    assert max(cor.from_z, cor.to_z) >= level + FLOOD_FREEBOARD - 1e-6
    ter = build_mesh(spec).to_ter("s318")
    liquid = SLIME_MATERIAL if sump_slime(spec, room) else FLOOD_MATERIAL
    mat = next(m.index for m in ter.materials if m.name == liquid)
    V = np.array([(v.x, v.y, v.z) for v in ter.vertices])
    (x0, y0, _), (x1, y1, _) = room.bounds
    water = [p for p in ter.polygons if p.material == mat]
    assert all(p.flags & FLAG_PASSABLE for p in water)
    outside = [p for p in water
               if np.isclose(V[[p.v1, p.v2, p.v3], 2], level, atol=1e-3).all()
               and not all(x0 - 0.01 <= V[i, 0] <= x1 + 0.01 and y0 - 0.01 <= V[i, 1] <= y1 + 0.01
                           for i in (p.v1, p.v2, p.v3))]
    assert outside, "the corridor into room_2 has no water"
