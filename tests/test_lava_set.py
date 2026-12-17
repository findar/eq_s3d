"""The lava set (step 328 task 3, S-328-Req-3; S-320 design "The build").

A forge's lava pool may carry a lavafall down a doorless wall (mesh only), an island reached
by a footbridge (read from its pool: ``semantics.lava_islands``), or, in a forge a corridor's
Bridge crosses, lie as a channel under the deck. The walk gate walks onto every island.
"""
from __future__ import annotations

import functools

import numpy as np
import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from analyzer.traverse import AgentModel, build_walk_surface, check_features
from core.ter import FLAG_PASSABLE
from generators import semantics
from generators.geometry import bridge_layout, build_mesh, lavafall_path
from generators.pipeline import generate_validated
from generators.room_features import FOOTBRIDGE, ISLAND, Feature
from generators.semantics import LAVA_MATERIAL, body_height, lava_islands, lava_pools, room_race

AGENT = AgentModel()
#: (theme, seed, room) builds (graph 12 moderate): an island, a channel under a Bridge (seed
#: 2's room_6 until step 339: its channel lay hidden under the deck, and one seen past the
#: deck doesn't fit there). Seed 5's room_7 until S-355, whose Outline change left it no island;
#: seed 10's room_7 until S-355's fix-forward (a collar cuts no Cells), which left that one none:
#: seed 0's room_10 until S-385 (a voronoi room's corner cut by its doors' floor left it none):
#: seed 22's room_7 until S-432 (the climax in the deepest room, descents on the main path),
#: whose layout left no room of seed 22 an island: seed 5's room_7 is the first from 0 with one.
#: Seed 10's room_7 since the lava forge's wings (forgeworks, workings) were laid out whole: seed 5
#: has no island now, and 10 is the first from 0 with one.
#: Seed 20's room_7 since step 439 (wings claim grown branches): seed 10 lost its island (no room
#: of it holds one), and 20 is the first seed from 10 with one.
ISLAND_AT = ("lava_forge", 20, "room_7")
#: Seed 64's room_1 for the channel since the wings were laid out whole: seed 28's room_2 lost its
#: channel under the Bridge, and 64 is the first from 0 with one.
#: Seed 146's room_6 since step 439 (wings claim grown branches): seed 64 lost its channel (no
#: Bridge crosses a lava room), and 146 is the first seed from 64 with a channel under a Bridge.
CHANNEL_AT = ("lava_forge", 146, "room_6")


def _plan(theme: str) -> ZonePlan:
    return ZonePlan(name="ls", zone_type="dungeon", room_count=12, layout="graph", dungeon_theme=theme,
                    verticality="moderate").validate()


@functools.lru_cache(maxsize=None)
def _spec(theme: str, seed: int):
    return plan_to_spec(_plan(theme), seed=seed)


def _room(spec, rid):
    return next(r for r in spec.rooms if r.id == rid)


def test_an_island_stands_in_its_pool_at_the_floor():
    """Its top at the room's floor, inside its pool's rim with lava round it; its footbridge
    from it to the rim, ending on the rim."""
    theme, seed, rid = ISLAND_AT
    spec = _spec(theme, seed)
    room = _room(spec, rid)
    (island, deck), = lava_islands(spec, room)
    pool = next(p for p in lava_pools(spec) if p.stem == island.steps_side)
    assert island.kind == ISLAND and deck.kind == FOOTBRIDGE and pool.form == "lava"
    assert abs(island.height) < 1.0
    h = body_height(room_race(spec, room))
    xs, ys = (np.array(v) for v in zip(*island.plan))
    inside = semantics._in_convex(pool.rim, xs, ys)
    assert inside.all()
    rim = list(pool.rim) + [pool.rim[0]]
    gaps = [semantics._seg_dist_2d(x, y, a, b) for x, y in island.plan for a, b in zip(rim, rim[1:])]
    assert min(gaps) >= semantics.ISLAND_MOAT_H * h - 1e-6
    on_rim = [min(semantics._seg_dist_2d(x, y, a, b) for a, b in zip(rim, rim[1:])) < 1e-6
              for x, y in deck.plan]
    assert sum(on_rim) >= 2, "the footbridge ends on the rim"


def _verdict(spec, room):
    return check_features(build_walk_surface(build_mesh(spec).to_ter("ls"), AGENT), room, spec, AGENT)


def test_the_island_is_walked_onto_over_its_footbridge():
    theme, seed, rid = ISLAND_AT
    spec = _spec(theme, seed)
    v = _verdict(spec, _room(spec, rid))
    assert v.ok, v.reason


def test_an_island_with_no_footbridge_fails(monkeypatch):
    """The gate's check is real: with the footbridge drawn on the island itself, nothing joins
    it to the floor."""
    theme, seed, rid = ISLAND_AT
    spec = _spec(theme, seed)
    real = semantics.lava_islands

    def no_bridge(spec, room):
        return [(i, Feature(FOOTBRIDGE, i.plan, i.height, i.steps_side)) for i, _d in real(spec, room)]

    monkeypatch.setattr(semantics, "lava_islands", no_bridge)
    v = _verdict(spec, _room(spec, rid))
    assert not v.ok and v.reason == "island 0 can't be walked onto", v.reason


def test_a_lavafall_is_lava_and_changes_no_collision(monkeypatch):
    """A lavafall's strip is passable lava; with lavafalls off, every collidable face is the
    same."""
    spec = _spec("lava_forge", 5)
    rooms = {r.id: r for r in spec.rooms}
    falls = [p for p in lava_pools(spec) if p.form == "lava" and
             lavafall_path(rooms[p.room], spec, p, body_height(room_race(spec, rooms[p.room])))]
    assert falls

    def solid(mb):
        return sorted(tuple(sorted((round(mb.vertices[i].x, 3), round(mb.vertices[i].y, 3), round(mb.vertices[i].z, 3))
                                   for i in (p.v1, p.v2, p.v3)))
                      for p in mb.polygons if not p.flags & FLAG_PASSABLE)

    def lava(mb):
        mid = next(i for i, m in enumerate(mb.materials) if m.name == LAVA_MATERIAL)
        return [p for p in mb.polygons if p.material == mid]

    with_fall = build_mesh(spec)
    monkeypatch.setattr(semantics, "LAVAFALL_CHANCE", 0.0)
    without = build_mesh(spec)
    assert solid(with_fall) == solid(without)
    extra = len(lava(with_fall)) - len(lava(without))
    assert extra > 0
    assert all(p.flags & FLAG_PASSABLE for p in lava(with_fall))


def test_a_channel_lies_under_the_bridge():
    """In a forge a Bridge crosses, the pool lies long along the deck, on its line, under its
    slot, showing past the deck on both sides (step 339)."""
    theme, seed, rid = CHANNEL_AT
    spec = _spec(theme, seed)
    rooms = {r.id: r for r in spec.rooms}
    bl = next(b for b in (bridge_layout(c, rooms) for c in spec.corridors if c.bridge == rid) if b)
    pool = next(p for p in lava_pools(spec) if p.room == rid and p.form == "lava")
    xs, ys = [q[0] for q in pool.rim], [q[1] for q in pool.rim]
    along = (max(xs) - min(xs)) if bl.along_x else (max(ys) - min(ys))
    across = (max(ys) - min(ys)) if bl.along_x else (max(xs) - min(xs))
    assert along >= 2.0 * across
    mid = (sum(ys) / len(ys)) if bl.along_x else (sum(xs) / len(xs))
    assert abs(mid - bl.cross) <= 3.0
    sx0, sy0, sx1, sy1 = bl.slot
    assert min(xs) < sx1 and max(xs) > sx0 and min(ys) < sy1 and max(ys) > sy0
    lo, hi = (min(ys), max(ys)) if bl.along_x else (min(xs), max(xs))
    assert lo < bl.cross - bl.hw and hi > bl.cross + bl.hw


@pytest.mark.slow
@pytest.mark.parametrize("theme, seed", [ISLAND_AT[:2], CHANNEL_AT[:2]])
def test_lava_set_builds_pass_the_gate_first_try(tmp_path, theme, seed):
    """S-328-Req-3: a build holding an island, a channel and lavafalls passes the walk gate
    on its first try, every room reached and every outline and island whole."""
    vb = generate_validated(lambda s: plan_to_spec(_plan(theme), seed=s), zone_type="dungeon",
                            zone_id=f"ls_{theme}", seed=seed, output_dir=tmp_path, write_glb=False,
                            max_attempts=1, failure_log=None, verticality="moderate")
    assert all(r.reachable for r in vb.report.rooms)
    bad = [(o.room_id, o.reason) for o in vb.report.outlines if not o.ok]
    assert not bad, bad
