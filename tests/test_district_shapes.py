"""S-456: Districts that keep their loops.

Spec-only builds (graph layout, moderate) of the same zone with Districts and without, over
seeds 0-39 at 16 and 30 rooms, for no theme, ``tomb`` and ``fortress``. The graph the layout
cuts is caught at ``districts.partition_districts``: a zone without Districts draws nothing
there (``k == 1``), so the graph it is handed is the zone without Districts' graph.

- Task 1 (S-456-Req-1): every cut keeps as many loops as any whole cut meeting the size floor
  can, so a loop some cut can spare is kept; and a zone with Districts keeps at least 0.85 of
  the loops the same zone without them has, where a cut can keep them (the size floor can't:
  a 16-room tomb's loop is mostly too long for any District of a three-way cut).
"""

import itertools

import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators import districts as _districts

SEEDS = range(40)
THEMES = ("", "tomb", "fortress")
SIZES = (16, 30)
#: A zone with Districts keeps at least this share of the loops the zone without them has
#: (of those a cut meeting the size floor can keep).
LOOP_SHARE = 0.85


def _loops(n, edges):
    """Independent loops of a connected graph: its distinct links less a tree's."""
    return len({frozenset(e) for e in edges if e[0] != e[1]}) - n + 1


def _most_loops_kept(n, edges, entrance, k):
    """By brute force: the most loops any whole cut of the sorted-BFS tree meeting the size
    floor keeps (the Thresholds and every link inside a District)."""
    parent, order, _adj = _districts._bfs_tree(n, edges, entrance)
    links = {frozenset(e) for e in edges if e[0] != e[1]}
    floor = _districts.min_district_size(n, k)
    best = None
    for cuts in itertools.combinations(order[1:], k - 1):
        if not _districts._sizes_ok(n, order, parent, list(cuts), floor):
            continue
        owner = _districts._assign(n, order, parent, list(cuts))
        doors = {frozenset((parent[c], c)) for c in cuts}
        kept = sum(1 for e in links if e in doors or len({owner[r] for r in e}) == 1)
        best = kept - n + 1 if best is None else max(best, kept - n + 1)
    return best


def _build(theme, n, seed, relationship=None, monkeypatch=None):
    """The spec, and the layout's cuts as ``(rooms, edges, entrance, k, kept edges)`` per
    pass (the kept edges copied as the cut returns them: later passes edit the list)."""
    cuts = []
    if monkeypatch is not None:
        real = _districts.partition_districts

        def spy(rooms, edges, entrance, k, rng, *a, **kw):
            part = real(rooms, edges, entrance, k, rng, *a, **kw)
            if rooms and not isinstance(rooms[0], str):      # the layout's, not climax_groups'
                cuts.append((len(rooms), [tuple(e) for e in edges], entrance, part.k,
                             [tuple(e) for e in part.edges]))
            return part
        monkeypatch.setattr(_districts, "partition_districts", spy)
    ctl = {"zone_type": "dungeon", "room_count": n, "dungeon_theme": theme, "layout": "graph",
           "verticality": "moderate"}
    if relationship is not None:
        ctl["districts"] = True
        if relationship:
            ctl["district_relationship"] = relationship
    plan = ZonePlan.from_controls(ctl, [])
    plan.name = f"shape_{seed}"
    spec = plan_to_spec(plan, seed=seed, warnings=[])
    if monkeypatch is not None:
        monkeypatch.undo()
    return spec, cuts


def _spec_loops(spec):
    ids = {r.id: k for k, r in enumerate(spec.rooms)}
    edges = [(ids[c.from_room], ids[c.to_room]) for c in spec.corridors
             if c.from_room in ids and c.to_room in ids]
    return _loops(len(spec.rooms), edges)


@pytest.mark.slow
@pytest.mark.parametrize("theme, n", list(itertools.product(THEMES, SIZES)))
def test_the_cut_keeps_the_loops_it_can(theme, n, monkeypatch):
    # S-456-Req-1. Before step 456 the cut balanced sizes alone and dropped every loop that
    # ran across it: a 16-room tomb kept a loop in 7 of 40 zones (40 of 40 without Districts),
    # though a cut could spare one in 11.
    with_d = could = 0
    for seed in SEEDS:
        spec, cuts = _build(theme, n, seed, "", monkeypatch)
        plain, _ = _build(theme, n, seed)
        assert cuts, seed
        best = None
        for rooms, edges, entrance, k, kept in cuts:      # every layout pass's cut
            if k >= 2:
                most = _most_loops_kept(rooms, edges, entrance, k)
                assert _loops(rooms, kept) == most, (seed, _loops(rooms, kept), most)
                best = most if best is None else min(best, most)
        with_d += _spec_loops(spec)
        without = _spec_loops(plain)
        could += without if best is None else min(without, best)
    assert with_d >= LOOP_SHARE * could, (with_d, could)
