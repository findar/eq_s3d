"""Drops outside Districts (step 457, S-457-Req-2): a graph-layout dungeon builds the links its
rules tagged ``drop`` as one-way falls, with or without Districts, by the same fit and height
draw an intrusion drop has (``LayoutGenerator._place_drops``).

Each drop falls from the higher floor onto the lower room, only on a tagged link inside one
District; a zone whose rules tag no link builds byte for byte as it did before the tag (its
Zone_Spec hashed on master ``4c971305``); and a zone with drops passes the walk gate.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json

import pytest

from generators import layout as L
from generators.geometry import drop_end
from generators.layout_engine import GraphEngine

#: The base sets and a theme that grows each (``rules/topology/themes.toml``; "" the default).
SETS = {"classic_eq": "", "warren": "warren", "linear": "", "tomb": "tomb",
        "delve": "mine_delve", "fortress": "fortress"}


def _plan(rule_set: str, rooms: int, seed: int, **extra):
    from ai.schema import ZonePlan
    ctl = {"zone_type": "dungeon", "room_count": rooms, "verticality": "moderate",
           **{k: v for k, v in extra.items() if k == "locks"}}
    if SETS[rule_set]:
        ctl["dungeon_theme"] = SETS[rule_set]
    plan = ZonePlan.from_controls(ctl, [])
    plan.rule_set = rule_set
    if "district_relationship" in extra:
        plan.districts = True
        plan.district_plan = [{"purpose": "fortress", "race": "giant"},
                              {"purpose": "warren", "race": "goblin"}]
        plan.district_relationship = extra["district_relationship"]
    plan.name = f"gd_{rule_set}_{rooms}_{seed}"
    return plan


def _spec(rule_set: str, rooms: int, seed: int, **extra):
    from ai.expand import plan_to_spec
    return plan_to_spec(_plan(rule_set, rooms, seed, **extra), seed=seed, warnings=[])


def _links(spec):
    ids = {r.id for r in spec.rooms}
    return [c for c in spec.corridors if c.from_room in ids and c.to_room in ids]


@pytest.fixture
def tagged_pairs(monkeypatch):
    """The room pairs the engine handed the layout tagged ``drop``, per build."""
    gen = GraphEngine.generate
    seen = []

    def spy(self, ctx, n, envelope):
        res = gen(self, ctx, n, envelope)
        seen.append({frozenset(res.rooms[i].id for i in pair)
                     for pair, tags in res.edge_tags.items() if "drop" in tags})
        return res

    monkeypatch.setattr(GraphEngine, "generate", spy)
    return seen


@pytest.fixture
def untagged(monkeypatch):
    """The engine's ``drop`` tags taken off its result: the layout sees no tagged link."""
    gen = GraphEngine.generate

    def strip(self, ctx, n, envelope):
        res = gen(self, ctx, n, envelope)
        return dataclasses.replace(res, edge_tags={p: t - {"drop"} for p, t in res.edge_tags.items()
                                                   if t - {"drop"}})

    monkeypatch.setattr(GraphEngine, "generate", strip)


#: Each the first seed (from 0, 16 rooms) whose zone builds a tagged drop, at task 2.
@pytest.mark.parametrize("rule_set,seed", [("classic_eq", 10), ("warren", 1), ("tomb", 4)])
def test_a_tagged_link_falls_from_the_higher_floor(tagged_pairs, rule_set, seed):
    """Every drop is a tagged link's (no District here), its lower end its lower room's floor
    plus the drop, its upper end flush with the higher floor, within ``MIN_DROP``..``MAX_DROP``
    and under the lower room's lintel."""
    spec = _spec(rule_set, 16, seed)
    by = {r.id: r for r in spec.rooms}
    drops = [c for c in _links(spec) if c.drop]
    assert drops, "pick a seed whose zone builds a drop"
    for c in drops:
        assert frozenset((c.from_room, c.to_room)) in tagged_pairs[-1], c.id
        assert L.MIN_DROP <= c.drop <= L.MAX_DROP
        end = drop_end(c, by)
        lower, upper = (by[c.to_room], by[c.from_room]) if end == "to" else \
            (by[c.from_room], by[c.to_room])
        low_z, up_z = (c.to_z, c.from_z) if end == "to" else (c.from_z, c.to_z)
        assert lower.floor_z <= upper.floor_z
        assert low_z == pytest.approx(lower.floor_z + c.drop)
        assert up_z == pytest.approx(upper.floor_z)
        assert c.drop + c.height <= lower.height - L.DROP_LINTEL + 1e-6


#: Zone_Spec sha256 of graph dungeons built on master ``4c971305`` (before the ``drop`` tag):
#: (base set, rooms, seed, extra controls) -> hash.
BEFORE = {
    ('classic_eq', 16, 1, ()):
        "78c945217803edb803984778d608db81a9897f1e99af30f51e37093813f71ff8",
    ('warren', 16, 2, ()):
        "ff656ebac867eed9415c703f4a56c356c6a9d9ebc58a5a6b6fac59631b41fc12",
    ('tomb', 30, 3, ()):
        "d707e121d041724e200b9c4f9144ba94ed7f43cc7da51985775faf6cd69402e8",
    ('classic_eq', 16, 4, (('locks', 2),)):
        "af5fa2270579ea686db37c0783dd95896ed40b65d18725574ed03a9bd0c8e323",
    ('fortress', 16, 5, (('district_relationship', 'intrusion'),)):
        "fdf6165666700166b3dc6b0c7dff71804cca3e8852e7619282e44288413b0522",
    ('delve', 16, 6, (('district_relationship', 'sequential'),)):
        "5bb562378992f715d6d5b81a909b567664437edae4e29bb70a1c367e8cf94ff1",
    ('linear', 30, 7, ()):
        "8cdfb175575cf9339e4d09994537af9dc77e1ae0377d42a4f44c9ee55a512549",
}


def _hash(spec) -> str:
    return hashlib.sha256(json.dumps(spec.to_dict(), sort_keys=True).encode()).hexdigest()


@pytest.mark.parametrize("case", sorted(BEFORE), ids=str)
def test_a_zone_with_no_tag_builds_as_before(untagged, case):
    """With the engine's ``drop`` tags taken off, a graph dungeon's Zone_Spec is the one master
    built before the tag: the tagged drops draw from their own salted rng, after the
    intrusion's, and a zone with no tag never reaches ``_place_drops``."""
    rule_set, rooms, seed, extra = case
    assert _hash(_spec(rule_set, rooms, seed, **dict(extra))) == BEFORE[case]


def test_a_districted_zone_drops_only_inside_a_district(tagged_pairs):
    """With Districts, a tagged link drops only inside one District; a Threshold never does."""
    spec = _spec("classic_eq", 16, 4, district_relationship="sequential")
    by = {r.id: r for r in spec.rooms}
    for c in _links(spec):
        if c.drop:
            assert by[c.from_room].district == by[c.to_room].district, c.id
            assert frozenset((c.from_room, c.to_room)) in tagged_pairs[-1], c.id


@pytest.mark.slow
def test_a_zone_with_drops_passes_the_walk_gate():
    """A zone built with tagged drops passes the walk gate: every room reached, every
    corridor walked (a drop one way)."""
    from analyzer.traverse import AgentModel, shell_report
    from generators.geometry import build_mesh
    spec = _spec(*GATE_CASE)
    assert any(c.drop for c in _links(spec))
    shell = shell_report(build_mesh(spec).to_ter("gd"), spec, AgentModel(), check_corridors=True)
    assert shell.reachable_rooms == len(spec.rooms), [
        (r.room_id, r.reason) for r in shell.rooms if not r.reachable]
    assert all(c.connected for c in shell.corridors), [
        (c.corridor_id, c.reason) for c in shell.corridors if not c.connected]


#: A zone with a tagged drop the walk gate reads (task 2's first classic_eq seed with one).
GATE_CASE = ("classic_eq", 16, 10)
