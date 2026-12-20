"""S-456: Districts that keep their loops.

Spec-only builds (graph layout, moderate) of the same zone with Districts and without, over
seeds 0-39 at 16 and 30 rooms, for no theme, ``tomb`` and ``fortress``. The graph the layout
cuts is caught at ``districts.partition_districts``: a zone without Districts draws nothing
there (``k == 1``), so the graph it is handed is the zone without Districts' graph.

- Task 1 (S-456-Req-1): every cut keeps as many loops as any whole cut meeting the size floor
  (and the relationship's shape) can, so a loop some cut can spare is kept; and a zone with
  Districts keeps at least 0.85 of the loops the same zone without them has, where a cut can
  keep them (the size floor can't: a 16-room tomb's loop is mostly too long for any District
  of a three-way cut).
- Task 2 (S-456-Req-2): the cut takes the relationship's shape wherever one meeting the floor
  does (sequential a chain, factional wings off District 0 from a hub), and sequential and
  factional zones draw different graphs where both shapes fit.
- Task 3 (S-456-Req-2): an abandoned District collapses: fewer loops, more dead ends.
- Task 6 (S-456-Req-2): the relationship is laid into the graph before placement, so each
  relationship draws its own plan.
"""

import dataclasses
import itertools

import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators import districts as _districts
from tests.test_districts import most_loops_kept, shape_holds

SEEDS = range(40)
THEMES = ("", "tomb", "fortress")
SIZES = (16, 30)
#: The relationships whose cut is shaped (intrusion's is free, its breaches its own).
RELATIONSHIPS = ("sequential", "factional", "abandoned_vs_active")
#: A zone with Districts keeps at least this share of the loops the zone without them has
#: (of those a cut meeting the size floor can keep).
LOOP_SHARE = 0.85


def _loops(n, edges):
    """Independent loops of a connected graph: its distinct links less a tree's."""
    return len({frozenset(e) for e in edges if e[0] != e[1]}) - n + 1


def _build(theme, n, seed, relationship=None):
    """The spec, and the layout's cuts per pass as ``(rooms, edges, entrance, partition,
    kept edges)`` (the partition and kept edges copied as the cut returns them: later passes
    edit them)."""
    cuts = []
    real = _districts.partition_districts

    def spy(rooms, edges, entrance, k, rng, *a, **kw):
        part = real(rooms, edges, entrance, k, rng, *a, **kw)
        # The layout's, not climax_groups' (node ids) nor the engine's shaping cut
        # (room indices, ``districts.shape_graph``).
        if rooms and hasattr(rooms[0], "center_x"):
            # The cut's kept links: the collapse (task 3) drops some after it. The cut's
            # Thresholds as it drew them: a seat re-homes one after placement
            # (``layout._seat_links``) on the placed graph, not the graph it was cut from
            # (S-459 task 8: tomb, 16 rooms, factional, seed 30's cut (2, 3) leaves a hub;
            # its seat moves it to (5, 3), and 3 and 5 were not linked in the cut graph).
            cut = dataclasses.replace(part, assign=list(part.assign),
                                      thresholds=list(part.thresholds),
                                      notes=list(part.notes))
            cuts.append((len(rooms), [tuple(e) for e in edges], entrance, cut,
                         [tuple(e) for e in part.edges + part.collapsed]))
        return part

    ctl = {"zone_type": "dungeon", "room_count": n, "dungeon_theme": theme, "layout": "graph",
           "verticality": "moderate"}
    if relationship is not None:
        ctl["districts"] = True
        ctl["district_relationship"] = relationship
    plan = ZonePlan.from_controls(ctl, [])
    plan.name = f"shape_{seed}"
    _districts.partition_districts = spy
    try:
        spec = plan_to_spec(plan, seed=seed, warnings=[])
    finally:
        _districts.partition_districts = real
    return spec, cuts


def _builds(shared, cases):
    """``_build`` for each ``(theme, n, seed, relationship)``, each drawn once per test session
    and shared across the workers (``conftest.shared_results``): the sweeps below draw the same
    zones, and a per-worker cache drew each up to four times."""
    return shared.get_many([("district_shapes",) + tuple(c) for c in cases],
                           lambda key: _build(*key[1:]))


def _links(spec):
    ids = {r.id: k for k, r in enumerate(spec.rooms)}
    return [(ids[c.from_room], ids[c.to_room]) for c in spec.corridors
            if c.from_room in ids and c.to_room in ids]


def _spec_loops(spec):
    return _loops(len(spec.rooms), _links(spec))


@pytest.mark.slow
@pytest.mark.parametrize("theme, n, rel", list(itertools.product(THEMES, SIZES, RELATIONSHIPS)))
def test_the_cut_keeps_the_loops_it_can_in_its_shape(theme, n, rel, shared_results):
    # S-456-Req-1 and 2. Before step 456 the cut balanced sizes alone and dropped every loop
    # that ran across it: a 16-room tomb kept a loop in 7 of 40 zones (40 of 40 without
    # Districts), though a cut could spare one in 11; and it was the same cut whatever the
    # relationship.
    shape = _districts.cut_shape(rel)
    with_d = could = 0
    drawn = _builds(shared_results, [(theme, n, s, rel) for s in SEEDS])
    plain = _builds(shared_results, [(theme, n, s, None) for s in SEEDS])
    for seed, (spec, cuts), (bare, _) in zip(SEEDS, drawn, plain):
        assert cuts, seed
        best = None
        for rooms, edges, entrance, part, kept in cuts:      # every layout pass's cut
            if part.k < 2:
                continue
            most, shaped = most_loops_kept(rooms, edges, entrance, part.k, shape)
            assert _loops(rooms, kept) == most, (seed, _loops(rooms, kept), most)
            assert shaped == (not part.notes), (seed, part.notes)
            if shaped:
                assert shape_holds(shape, rooms, edges, part.assign, part.thresholds), (
                    seed, part.thresholds)
            best = most if best is None else min(best, most)
        # An abandoned District's collapse (task 3) drops loops on purpose: count them kept.
        with_d += _spec_loops(spec) + len(cuts[-1][3].collapsed)
        without = _spec_loops(bare)
        could += without if best is None else min(without, best)
    assert with_d >= LOOP_SHARE * could, (with_d, could)


def _district_graph(spec):
    """The room graph with each room's District: what a relationship's cut shapes."""
    return (frozenset(frozenset(e) for e in _links(spec)),
            tuple(r.district for r in spec.rooms))


@pytest.mark.slow
@pytest.mark.parametrize("n", SIZES)
def test_sequential_and_factional_draw_different_graphs(n, shared_results):
    # S-456-Req-2: the cut was the relationship's in no way, so sequential and factional zones
    # drew the very same graph in 29 to 40 of seeds 0-39 per theme and size. Where both
    # shapes fit the room graph in three Districts, the two now draw different Districts in
    # every seed. (The theme's grammar decides how often both fit: a fortress's hub-heavy
    # graph almost never holds a chain, a tomb's long one almost never a pair of wings; the
    # unthemed zone holds both in 5 of 40 seeds at 16 rooms, 16 at 30. With two Districts a
    # cut off a hub is a chain too.)
    both = differ = 0
    pairs = _builds(shared_results, [("", n, s, rel) for s in SEEDS
                                     for rel in ("sequential", "factional")])
    for seed in SEEDS:
        built = pairs[2 * seed:2 * seed + 2]
        parts = [part for (_spec, cuts) in built for *_x, part, _kept in cuts]
        if any(part.notes or part.k < 3 for part in parts):
            continue
        both += 1
        differ += _district_graph(built[0][0]) != _district_graph(built[1][0])
    assert both and differ == both, (both, differ)


#: Sequential and factional plans differ by at least this share of their links, on average
#: (task 6).
PLAN_SHARE = 0.2


def _node_links(spec):
    """The plan's links by the grown graph's room (the engine record's ``node``), which stays
    put however a relationship re-orders the room ids (they are numbered breadth first)."""
    node = {rid: rec["node"] for rid, rec in spec.layout["rooms"].items()}
    return {frozenset((node[c.from_room], node[c.to_room])) for c in spec.corridors
            if c.from_room in node and c.to_room in node and c.from_room != c.to_room}


@pytest.mark.slow
def test_each_relationship_draws_its_own_plan(shared_results):
    # S-456-Req-2 (task 6): the relationship moved only where a grown and placed graph was
    # cut, so over seeds 0-39 at 30 rooms (no theme) factional differed from sequential by
    # 3.3 links in 32 on average (1.1 over seeds 0-11), and 21 seeds drew the same links for
    # two of them. The graph engine now lays the relationship in before placement
    # (``districts.shape_graph``): no seed draws the same plan twice, and sequential and
    # factional differ by 7.12 links in 32.5 (a fifth is the bar).
    differ, links = 0, 0
    drawn = _builds(shared_results, [("", 30, s, rel) for s in SEEDS for rel in RELATIONSHIPS])
    for seed in SEEDS:
        plans = {rel: _node_links(drawn[len(RELATIONSHIPS) * seed + i][0])
                 for i, rel in enumerate(RELATIONSHIPS)}
        for a, b in itertools.combinations(RELATIONSHIPS, 2):
            assert plans[a] != plans[b], (seed, a, b)
        differ += len(plans["sequential"] ^ plans["factional"])
        links += len(plans["sequential"])
    assert differ >= PLAN_SHARE * links, (differ, links)


def _reached(n, edges, start):
    """How many rooms *edges* reach from *start*."""
    adj = {i: set() for i in range(n)}
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    seen, todo = {start}, [start]
    while todo:
        for nxt in adj[todo.pop()] - seen:
            seen.add(nxt)
            todo.append(nxt)
    return len(seen)


def _district_measures(spec):
    """For the Districts past 0: their loops (links inside one less its rooms, plus one per
    District) and the share of their rooms that are dead ends (one link in all)."""
    links = {frozenset(e) for e in _links(spec) if e[0] != e[1]}
    district = [r.district for r in spec.rooms]
    degree = [0] * len(spec.rooms)
    for e in links:
        for r in e:
            degree[r] += 1
    loops = rooms = dead = 0
    for d in {x for x in district if x}:
        members = [i for i, x in enumerate(district) if x == d]
        inside = sum(1 for e in links if all(district[r] == d for r in e))
        loops += inside - len(members) + 1
        rooms += len(members)
        dead += sum(degree[i] == 1 for i in members)
    return loops, dead, rooms


@pytest.mark.slow
@pytest.mark.parametrize("theme, n", list(itertools.product(THEMES, SIZES)))
def test_an_abandoned_district_is_collapsed(theme, n, shared_results):
    # S-456-Req-2 (task 3): abandoned_vs_active cuts as sequential, then each abandoned District
    # (every one past 0) loses about half its loop-closing links. Over seeds 0-39 its Districts
    # hold fewer loops and a higher share of dead ends than the same zone drawn sequential; every
    # room stays reachable, and each District whole from its own way in (its climax, the deepest
    # room, is read on the collapsed graph: ``districts.district_climaxes`` on ``part.edges``).
    seq = [0, 0, 0]
    gone = [0, 0, 0]
    gone_d = _builds(shared_results, [(theme, n, s, "abandoned_vs_active") for s in SEEDS])
    seq_d = _builds(shared_results, [(theme, n, s, "sequential") for s in SEEDS])
    for seed, (a, cuts), (s, _) in zip(SEEDS, gone_d, seq_d):
        for total, spec in ((gone, a), (seq, s)):
            for i, v in enumerate(_district_measures(spec)):
                total[i] += v
        for rooms, edges, entrance, part, _kept in cuts:
            if part.k < 2:
                continue
            assert all(part.assign[x] == part.assign[y] != 0 for x, y in part.collapsed), seed
            assert _reached(rooms, part.edges, entrance) == rooms, seed      # all still reachable
            for d, start in enumerate(_districts.district_entrances(part, entrance)):
                members = [i for i, x in enumerate(part.assign) if x == d]
                inside = [e for e in part.edges if part.assign[e[0]] == part.assign[e[1]] == d]
                assert _reached(rooms, inside, start) == len(members), (
                    seed, d)                                # each District whole from its door
    assert gone[0] < seq[0], (gone, seq)
    assert gone[1] / gone[2] > seq[1] / seq[2], (gone, seq)


def test_collapsed_passages_reach_the_sidecar(monkeypatch):
    # S-456-Req-2 (task 3): the links an abandoned District lost ride in its DistrictSpec's
    # ``collapsed`` (room-id pairs inside that District, no corridor between them) and so in
    # the sidecar's ``districts``; a sequential zone writes no ``collapsed`` key.
    from generators.builder import district_sidecar
    from generators.zone_spec import ZoneSpec
    spec, cuts = _build("", 30, 0, "abandoned_vs_active")
    part = cuts[-1][3]
    assert part.collapsed                      # seed 0 at 30 rooms collapses some
    by_room = {r.id: r.district for r in spec.rooms}
    joined = {frozenset((c.from_room, c.to_room)) for c in spec.corridors}
    got = [tuple(p) for d in spec.districts for p in d.collapsed]
    assert len(got) == len(part.collapsed)
    for d in spec.districts:
        for a, b in d.collapsed:
            assert by_room[a] == by_room[b] == d.id != 0
            assert frozenset((a, b)) not in joined
    side = district_sidecar(spec, None)
    assert [x.get("collapsed", []) for x in side["districts"]] == [
        d.collapsed for d in spec.districts]
    again = ZoneSpec.from_dict(spec.to_dict())
    assert [d.collapsed for d in again.districts] == [d.collapsed for d in spec.districts]
    seq, _ = _build("", 30, 0, "sequential")
    assert all("collapsed" not in x for x in district_sidecar(seq, None)["districts"])
