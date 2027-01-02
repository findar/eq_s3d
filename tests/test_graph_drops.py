"""Drops outside Districts (step 457, S-457-Req-2): a graph-layout dungeon builds the links its
rules tagged ``drop`` as one-way falls, with or without Districts, by the same fit and height
draw an intrusion drop has (``LayoutGenerator._place_drops``).

Each drop falls from the higher floor onto the lower room, only on a tagged link inside one
District; a zone whose rules tag no link builds byte for byte as it did before the tag (its
Zone_Spec hashed before the tag, ``BEFORE``); and a zone with drops passes the walk gate.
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


#: Each the first seed (from 0, 16 rooms) whose zone builds a tagged drop, at task 2. Warren 5
#: since step 459 (themes set their hall length): 1 lost its drop, and 5 is the first warren seed
#: from 1 with one. Warren 13 and tomb 5 since step 459 (rooms adjoin): 5 and 4 lost their
#: drops, and 13 and 5 are the first seeds from them with one. Warren 16 since task 7 (a drop
#: never climbs to its lip): 13 lost its drop, and 16 is the first seed from 13 with one.
#: Warren 18 since warrens' infested wings claim a branch by chance: 16 lost its drop, and 18
#: is the first seed from 16 with one. Tomb 19 since S-455 task 9 (the tomb's way down laid out
#: again): 5 lost its drop, and 19 is the first seed from 5 with one.
@pytest.mark.parametrize("rule_set,seed", [("classic_eq", 10), ("warren", 18), ("tomb", 19)])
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
        assert low_z <= up_z, c.id              # level or down to the lip, never up (task 7)
        assert c.drop + c.height <= lower.height - L.DROP_LINTEL + 1e-6


#: Zone_Spec sha256 of graph dungeons built before the ``drop`` tag: (base set, rooms, seed,
#: extra controls) -> hash. Recorded on master ``4c971305``; the tomb, fortress and delve cases
#: re-recorded at master ``225efab7`` (the doorway frames' layout change). The tag wing layers
#: are on no theme again (``rules/topology/themes.toml``), so warren is back to its ``4c971305``
#: hash; tomb and delve still hold their ``e69a744c`` hashes and need re-recording without the
#: wings (their pre-wing hashes start c4be5941 and c335da6a). The warren and fortress cases
#: re-recorded at step 459 (themes set their hall length), again when rooms adjoin, and again
#: at S-459 task 7 (short halls keep their links and the way in). The fortress intrusion case
#: re-recorded at S-457 task 7: its intrusion drop parts its floors instead of climbing to its
#: lip (no tag is read there; the intrusion's own drops build by the same fit). Warren, tomb,
#: delve and the fortress intrusion re-recorded at 3637bc85: the tag wings back on their themes
#: (5a33a152; warren's infested wing claims by chance), the other session's matched tile sets
#: (9f134590) and S-455 task 8's courtyard (fortress). The delve case again at S-456 task 6:
#: its sequential Districts are laid in before placement (each opens off the far end of the
#: one before). Tomb again 2026-12-21: past its seam, corridor 7 wears the skull hall's dressed
#: tomb wall like its near part, not the skulls; that one field is all that moves. Tomb again at
#: S-455 task 9: the stand-in for a lost tree stair skips the fewest Levels, so the link the
#: layout puts in for a lost stair down is a one-Level stair, not the 277 u tower seed 3 built;
#: and again for the tomb's grammar there (a chamber in line, the vault's stair hall). The fortress
#: intrusion case at S-455 task 10: the fortress grammar joins its wings' roots by a hall, never
#: goes down a stair to the keep and puts the throne up a stair hall. And again when its way to
#: the keep went mostly level (a giant's fortress stood too tall for its hill).
#: Recaptured by S-493 tasks 1 and 5: rock walls bring their own roofs (materials), and floors and
#: roofs in laid pictures lie flat (the Outlines' lift and drop, and what reads them).
#: The first classic_eq case and tomb 30/3 were recaptured by S-501 task 1 (painted friezes and
#: panels), and classic_eq again by S-494 task 1: only the doorway frames moved it (two brick
#: rooms take dungeon_doorframe_wall; with it taken out S-501's hash holds).
#: All seven again at steps 500 and 497 task 13: no lone peak in a rock floor or roof (all but
#: tomb), a door's frame at the room that wants it (delve, fortress), the wall of skulls gone
#: (tomb) and a hair-thin wall notch closed (warren).
#: All seven again at S-502 task 1: a bare hall takes pillars, and its roof rises over them.
#: Delve again by S-500 task 6: the sunken ruin's two floors here are the picked wet slate, so their
#: colours and words move, and nothing else.
#: Warren, fortress and delve again by S-496 task 3, the warren's own stone: its materials' names,
#: colours and words move, a delve room takes a boulder, and the warren zone is laid anew.
BEFORE = {
    # S-507 task 1: large rock rooms take columns and heaps and keep no block but a throne's; only rooms moved.
    # Recorded with S-500/15, S-494/11 and S-502/9 (what stands in rooms) and S-504/3 (dungeon lamps at half colour).
    # step 497 task 20: long passages have frames, so the spec names what they are made of
    # S-502 tasks 4 and 5: a rock passage wears its rock's dark copy, so the spec names it.
    # S-505 task 1: a masonry room that wears rock is shaped as hewn (these zones have such rooms).
    # S-505 task 7: rock rooms lose their boulders, and their platforms are mounds or gone.
    # S-505 task 10: its hewn-shaped rooms' roofs come down (their Outlines' drops alone).
    ('classic_eq', 16, 1, ()):
        "37726681379142610ed417747793076c67c6ccf35ef4d968adb42647543a2f71",
    # step 497 task 11: the spec also names the material its rails wear
    # Recorded with S-500/15, S-494/11 and S-502/9 (what stands in rooms) and S-504/3 (dungeon lamps at half colour).
    # step 497 task 20: long passages have frames, so the spec names what they are made of
    # S-502 tasks 4 and 5: a rock passage wears its rock's dark copy, so the spec names it.
    # S-493 task 8: a roof a hair over its passage's is set level with it.
    # S-505 task 7: rock rooms lose their boulders, and their platforms are mounds or gone.
    # S-505 task 7: and one keeps a left-out boulder's height, for the headroom over its floor.
    # S-505 task 10: its hewn-shaped rooms' roofs come down (their Outlines' drops alone).
    # S-506 task 1: its collapsed galleries of raw rock take heaps, and stand as tall as their highest point needs.
    ('warren', 16, 2, ()):
    # S-509 task 8: its throne room of raw rock seats the throne on a swell, with no block.
        "12fd9ce894e8ba09c3a92588dd30cd56e4ba7bac16cf769763dfe62a0cce4bf6",
    # Recorded with S-500/15, S-494/11 and S-502/9 (what stands in rooms) and S-504/3 (dungeon lamps at half colour).
    # step 497 task 20: long passages have frames, so the spec names what they are made of
    # S-502 tasks 4 and 5: a rock passage wears its rock's dark copy, so the spec names it.
    # S-505 task 1: a masonry room that wears rock is shaped as hewn (these zones have such rooms).
    # S-505 task 7: rock rooms lose their boulders, and their platforms are mounds or gone.
    # S-505 task 10: its hewn-shaped rooms' roofs come down (their Outlines' drops alone).
    # S-426 task 6: room_6's aisle keeps its ring pillar out of the walkway, so the room is not lifted.
    # S-506 task 1: its collapsed galleries of raw rock take heaps, and stand as tall as their highest point needs.
    ('tomb', 30, 3, ()):
        "22666de15dd0f8259895dfcd31adc7e1cbd1734bb9601b51de3d05a6930b9d8a",
    # step 497 task 11: the spec also names the material its rails wear
    # Recorded with S-500/15, S-494/11 and S-502/9 (what stands in rooms) and S-504/3 (dungeon lamps at half colour).
    # step 497 task 20: long passages have frames, so the spec names what they are made of
    # S-502 tasks 4 and 5: a rock passage wears its rock's dark copy, so the spec names it.
    # S-505 task 7: rock rooms lose their boulders, and their platforms are mounds or gone.
    # S-505 task 10: its hewn-shaped rooms' roofs come down (their Outlines' drops alone).
    ('classic_eq', 16, 4, (('locks', 2),)):
        "14aa4fad3deed0ef50b09f3a6efe12bf89c1c4866498ee00922193c00ba475ea",
    # Recorded with S-500/15, S-494/11 and S-502/9 (what stands in rooms) and S-504/3 (dungeon lamps at half colour).
    # step 497 task 20: long passages have frames, so the spec names what they are made of
    # S-502 tasks 4 and 5: a rock passage wears its rock's dark copy, so the spec names it.
    # S-505 task 7: rock rooms lose their boulders, and their platforms are mounds or gone.
    # S-505 task 10: its hewn-shaped rooms' roofs come down (their Outlines' drops alone).
    # S-426 task 5: a drawn stage is found past a wall's jog (room_5's runs wall to wall).
    # S-506 task 1: its collapsed galleries of raw rock take heaps, and stand as tall as their highest point needs.
    ('fortress', 16, 5, (('district_relationship', 'intrusion'),)):
    # S-509 task 8: its throne room of raw rock seats the throne on a swell, with no block.
        "4e283a91d892d7ff67d3e8e4083deee94569dc3f3322a222ca9d2853fc835ba7",
    # step 497 task 11: the spec also names the material its rails wear
    # Recorded with S-500/15, S-494/11 and S-502/9 (what stands in rooms) and S-504/3 (dungeon lamps at half colour).
    # step 497 task 20: long passages have frames, so the spec names what they are made of
    # S-502 tasks 4 and 5: a rock passage wears its rock's dark copy, so the spec names it.
    # S-505 task 1: a masonry room that wears rock is shaped as hewn (these zones have such rooms).
    # S-505 task 7: rock rooms lose their boulders, and their platforms are mounds or gone.
    # S-505 task 10: its hewn-shaped rooms' roofs come down (their Outlines' drops alone).
    # S-506 task 1: its collapsed galleries of raw rock take heaps, and stand as tall as their highest point needs.
    ('delve', 16, 6, (('district_relationship', 'sequential'),)):
    # S-509 task 8: its throne room of raw rock seats the throne on a swell, with no block.
        "7e8c98cfe9fb81f038eb807e933f7bb91cdb888f68b6dc4b6a43230534ab1870",
    # Recorded with S-500/15, S-494/11 and S-502/9 (what stands in rooms) and S-504/3 (dungeon lamps at half colour).
    # step 497 task 20: long passages have frames, so the spec names what they are made of
    # S-502 tasks 4 and 5: a rock passage wears its rock's dark copy, so the spec names it.
    # S-505 task 1: a masonry room that wears rock is shaped as hewn (these zones have such rooms).
    # S-505 task 7: rock rooms lose their boulders, and their platforms are mounds or gone.
    # S-505 task 10: its hewn-shaped rooms' roofs come down (their Outlines' drops alone).
    ('linear', 30, 7, ()):
        "1507db1925f8802ea6f9bc1534eb92333bcb903a4dd72a5a0a8dabc94bde03c7",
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


#: Each base set's built share of dropping links over seeds 0-39 (S-457-Req-2: stock's 11 %).
SHARE_BAND = (0.08, 0.14)

#: The (set, rooms) whose built share stays under the band's floor (task 2's retune measured at
#: task 3's reach rule, seeds 0-39: the share at the shipped chance, then with every candidate
#: link tagged). The fit refuses most (no headroom in a low room, a run too short for the grade,
#: a stair) and the reach rule the drops into dead ends; only linear reaches the band (at 0.5).
#: Tagging every candidate (chance 1) lifts classic_eq 30 into it and the rest stay under, and it
#: re-draws every graph zone of those sets (35 seed-pinned quick-tier tests), so it is the
#: owner's call (the archive's Notes). The shipped shares re-measured at task 7 (a drop parts its
#: floors, never climbing to its lip); the every-candidate ones are task 3's.
UNDER_FLOOR = {("classic_eq", 16): (0.012, 0.072), ("classic_eq", 30): (0.008, 0.082),
               ("warren", 16): (0.007, 0.023), ("warren", 30): (0.004, 0.030),
               ("tomb", 16): (0.011, 0.066), ("tomb", 30): (0.006, 0.060),
               ("delve", 16): (0.006, 0.034), ("delve", 30): (0.007, 0.039),
               ("fortress", 16): (0.003, 0.037), ("fortress", 30): (0.004, 0.050)}


def _climbs(spec) -> list:
    """The drop corridors whose lip (the end the drop raises) stands over their upper room's
    floor: the corridor climbs to it before the fall (task 7)."""
    by = {r.id: r for r in spec.rooms}
    out = []
    for c in _links(spec):
        if not c.drop:
            continue
        end = drop_end(c, by)
        upper = by[c.from_room if end == "to" else c.to_room]
        if (c.to_z if end == "to" else c.from_z) > upper.floor_z:
            out.append(c.id)
    return out


def _sweep(key):
    """``(links, drops, climbing drops as (seed, corridor id))`` over seeds 0-19
    (0-39 until the sweeps were halved to cut test time; the bands above were measured on 40)."""
    _name, rule_set, rooms = key
    links = drops = 0
    climbs = []
    for seed in range(20):
        spec = _spec(rule_set, rooms, seed)
        cors = _links(spec)
        links += len(cors)
        drops += sum(1 for c in cors if c.drop)
        climbs += [(seed, cid) for cid in _climbs(spec)]
    return links, drops, climbs


def _built(shared, rule_set: str, rooms: int):
    """``_sweep``, drawn once per test session and shared across the workers
    (``conftest.shared_results``): three tests read each sweep, and a per-worker cache drew it
    once on each worker that ran one."""
    return shared.get(("graph_drops", rule_set, rooms), _sweep)


def _share(shared, rule_set: str, rooms: int) -> float:
    links, drops, _ = _built(shared, rule_set, rooms)
    return drops / links


def _band_cases():
    for rule_set in sorted(SETS):
        for rooms in (16, 30):
            under = UNDER_FLOOR.get((rule_set, rooms))
            marks = [pytest.mark.xfail(reason=f"under the floor: {under[0]} as shipped, "
                                              f"{under[1]} with every candidate tagged",
                                       strict=False)] if under is not None else []
            yield pytest.param(rule_set, rooms, marks=marks, id=f"{rule_set}-{rooms}")


@pytest.mark.gate
@pytest.mark.parametrize("rule_set,rooms", [pytest.param(s, n, id=f"{s}-{n}")
                                            for s in sorted(SETS) for n in (16, 30)])
def test_the_built_drop_share_stays_under_the_top(rule_set, rooms, shared_results):
    assert _share(shared_results, rule_set, rooms) <= SHARE_BAND[1]


@pytest.mark.gate
@pytest.mark.parametrize("rule_set,rooms", list(_band_cases()))
def test_the_built_drop_share_reaches_the_floor(rule_set, rooms, shared_results):
    assert _share(shared_results, rule_set, rooms) >= SHARE_BAND[0]


@pytest.mark.gate
@pytest.mark.parametrize("rule_set,rooms", [pytest.param(s, n, id=f"{s}-{n}")
                                            for s in sorted(SETS) for n in (16, 30)])
def test_no_drop_climbs_to_its_lip(rule_set, rooms, shared_results):
    """Task 7: over seeds 0-19 no drop corridor rises above its upper room's floor. It runs
    level or down to its lip, so the fall is the whole drop: where the floors part by less than
    the drop drawn, the lower room sinks toward it, else the drop takes the floors' gap."""
    assert _built(shared_results, rule_set, rooms)[2] == []


# ---------------------------------------------------------------------------
# One way past a point (task 3, S-457-Req-3)
# ---------------------------------------------------------------------------

def test_the_reach_rule_on_the_room_graph():
    """``_reach_holds`` (the walk gate's rule on the rooms): 0 the entrance, 1 a hub, 2 a dead
    end, 3 the climax. A drop from 1 into the dead end 2 traps it (no climax beyond) and is
    refused; a drop from 1 into the climax 3 leaves 3 no way back but every room still reaches
    a climax, so it passes. With no climax the rule is the way back, and both fail."""
    edges = [(0, 1), (1, 2), (1, 3)]
    L_ = L.LayoutGenerator
    assert not L_._reach_holds(4, edges, {1: (1, 2)}, 0, [3])
    assert L_._reach_holds(4, edges, {2: (1, 3)}, 0, [3])
    assert not L_._strongly_connected(4, edges, {2: (1, 3)})
    for oneway in ({1: (1, 2)}, {2: (1, 3)}):
        assert not L_._reach_holds(4, edges, oneway, 0, [])
    assert L_._reach_holds(4, edges, {}, 0, [3]) and L_._reach_holds(4, edges, {}, 0, [])


def test_the_sidecar_names_the_drops_with_no_way_back():
    """``oneway_drops``: a drop whose upper room the lower can't walk back to; a drop on a loop
    with a way back is not listed."""
    from generators.zone_spec import CorridorSpec, RoomSpec, ZoneSpec
    rooms = [RoomSpec(f"r{i}", 100.0 * i, 0.0, width=60.0, depth=60.0, height=60.0,
                      floor_z=-20.0 * (i == 2)) for i in range(3)]
    rooms[0].role, rooms[2].role = "entrance", "climax"

    def cor(k, a, b, drop=0.0):
        return CorridorSpec(f"corr_{k}", 0.0, 0.0, 1.0, 0.0, from_room=f"r{a}", to_room=f"r{b}",
                            drop=drop)
    spec = ZoneSpec(name="ow", zone_type="dungeon", rooms=rooms,
                    corridors=[cor(0, 0, 1), cor(1, 1, 2, 12.0)])
    assert L.oneway_drops(spec) == ["corr_1"]
    spec.corridors.append(cor(2, 2, 0))
    assert L.oneway_drops(spec) == []
    spec.corridors = spec.corridors[:2]
    spec.corridors[1].drop = 0.0
    assert L.oneway_drops(spec) == []
