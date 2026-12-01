"""Step 62 task 2 (S-62-Req-2, P-7-13): each District gets its own boss room (a cave's is its
crystal grotto), and a boss room type never stands anywhere else (no stray grotto dead end)."""

import pytest

from generators import semantics
from generators.layout import LayoutGenerator

BOSS_TYPES = {a.climax_type for a in semantics.ARCHETYPES.values()}
SEEDS = list(range(1, 41)) + [1840275513]


def _check(spec):
    by_id = {r.id: r for r in spec.rooms}
    for d in spec.districts:
        bosses = [by_id[rid] for rid in d.room_ids if by_id[rid].boss]
        assert len(bosses) == 1, (d.id, d.purpose)
        assert bosses[0].semantic_type == semantics.ARCHETYPES[d.purpose].climax_type, \
            (d.id, d.purpose, bosses[0].id, bosses[0].semantic_type)
    stray = [(r.id, r.semantic_type, r.role) for r in spec.rooms
             if r.semantic_type in BOSS_TYPES and not r.boss]
    assert not stray


def test_seed_1840275513_grotto_is_the_boss():
    """The known case: graph, fortress then cave; room_5 was a crystal grotto dead end."""
    spec = LayoutGenerator("dungeon", seed=1840275513, engine="graph").generate(
        "grotto", room_count=12, districts=True, district_plan=["fortress", "cave"],
        dungeon_theme="fortress")
    _check(spec)
    cave = next(d for d in spec.districts if d.purpose == "cave")
    boss = next(r for r in spec.rooms if r.id in cave.room_ids and r.boss)
    assert boss.semantic_type == "crystal_grotto"


@pytest.mark.slow
@pytest.mark.parametrize("engine", ["graph", "classic"])
@pytest.mark.parametrize("plan", [["fortress", "cave"], ["cave", "fortress"],
                                  ["fortress", "cave", "warren"]])
def test_every_cave_district_has_its_grotto_boss(engine, plan):
    n = 16 if len(plan) == 3 else 12
    caves = 0
    for seed in SEEDS:
        spec = LayoutGenerator("dungeon", seed=seed, engine=engine).generate(
            f"boss_{seed}", room_count=n, districts=True, district_plan=plan,
            dungeon_theme=plan[0])
        if len(spec.districts) < 2:
            continue
        _check(spec)
        caves += sum(d.purpose == "cave" for d in spec.districts)
    assert caves >= 30
