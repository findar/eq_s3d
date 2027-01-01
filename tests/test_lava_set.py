"""The lava set (step 328 task 3, S-328-Req-3; S-320 design "The build").

A forge's lava pool may carry a lavafall down a doorless wall (mesh only), an island reached
by a footbridge (read from its pool: ``semantics.lava_islands``), or, in a forge a corridor's
Bridge crosses, lie as a channel under the deck. The walk gate walks onto every island.
"""
from __future__ import annotations

import functools
import math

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
from tests.pbt_helpers import clear_advisory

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


def test_falls_and_islands_do_not_hang_on_the_rooms_type():
    """P-5-427: a room's type is a suggestion, so a build with every type cleared is the same
    build: its lava falls and islands come from its pools."""
    def faces(mb):
        return [tuple((v.x, v.y, v.z) for v in (mb.vertices[i] for i in (p.v1, p.v2, p.v3))) for p in mb.polygons]

    island, fall = _spec(*ISLAND_AT[:2]), _spec("lava_forge", 5)
    assert lava_islands(island, _room(island, ISLAND_AT[2]))
    rooms = {r.id: r for r in fall.rooms}
    assert any(lavafall_path(rooms[p.room], fall, p, body_height(room_race(fall, rooms[p.room])))
               for p in lava_pools(fall) if p.form == "lava")
    for spec in (island, fall):
        assert faces(build_mesh(clear_advisory(spec))) == faces(build_mesh(spec))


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


#: The lava forge of seed 2 on the graph-16 plan: falls on a straight wall (room_13) and on
#: two with a bend near 50 degrees (room_4, room_12).
FALL_ROOMS = ("room_4", "room_12", "room_13")


@functools.lru_cache(maxsize=None)
def _falls():
    """Each of ``FALL_ROOMS``'s built fall: (room id, the triangles of its lava on the wall,
    the wall's way into the room, the foot's and the top's heights, the rock's triangles)."""
    plan = ZonePlan(name="c", zone_type="dungeon", room_count=16, dungeon_theme="lava_forge",
                    layout="graph", verticality="moderate").validate()
    spec = plan_to_spec(plan, seed=2)
    mesh = build_mesh(spec)
    lava = next(i for i, m in enumerate(mesh.materials) if m.name == LAVA_MATERIAL)
    corners = np.array([[(mesh.vertices[i].x, mesh.vertices[i].y, mesh.vertices[i].z)
                         for i in (p.v1, p.v2, p.v3)] for p in mesh.polygons])
    is_lava = np.array([p.material == lava for p in mesh.polygons])
    rock = np.array([not p.flags & FLAG_PASSABLE for p in mesh.polygons])
    normal = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
    normal /= np.maximum(np.linalg.norm(normal, axis=1), 1e-12)[:, None]
    out = []
    for rid in FALL_ROOMS:
        room = _room(spec, rid)
        pool = next(p for p in lava_pools(spec) if p.room == rid and p.form == "lava")
        h = body_height(room_race(spec, room))
        run, _ = lavafall_path(room, spec, pool, h)
        low = np.min([p for p, _, _ in run], axis=0) - h
        high = np.max([p for p, _, _ in run], axis=0) + h
        near = np.all((corners[:, :, :2] >= low) & (corners[:, :, :2] <= high), axis=(1, 2))
        # A face of the fall on the wall stands, its middle within a body's width of the wall.
        middle = corners.mean(axis=1)[:, :2]
        gap = np.full(len(corners), np.inf)
        for (a, _, _), (b, _, _) in zip(run, run[1:]):
            a, b = np.array(a), np.array(b)
            t = np.clip((middle - a) @ (b - a) / max((b - a) @ (b - a), 1e-12), 0.0, 1.0)
            gap = np.minimum(gap, np.linalg.norm(middle - a - t[:, None] * (b - a), axis=1))
        on_wall = near & is_lava & (np.abs(normal[:, 2]) < 0.6) & (gap < 0.3 * h) \
            & (corners[:, :, 2].max(axis=1) > room.floor_z + 0.2)
        centre = np.mean([q for q in pool.rim], axis=0)
        ways = []
        for (a, _, _), (b, _, _) in zip(run, run[1:]):
            n = np.array((a[1] - b[1], b[0] - a[0])) / math.dist(a, b)
            ways.append(n if n @ (centre - a) > 0 else -n)
        out.append((rid, corners[on_wall], run, ways, corners[near & rock]))
    return out


def _width_at(faces, z):
    """How much of the plan the faces cross at height ``z``: their cuts there, summed."""
    total = 0.0
    for tri in faces:
        cuts = []
        for a, b in zip(tri, np.roll(tri, -1, axis=0)):
            if (a[2] - z) * (b[2] - z) < 0:
                cuts.append(a + (b - a) * (z - a[2]) / (b[2] - a[2]))
        if len(cuts) == 2:
            total += float(np.linalg.norm(cuts[1][:2] - cuts[0][:2]))
    return total


def _top_at(run, point):
    """The top of a fall's wall beside ``point``: between the two places of ``run`` it stands by."""
    spans = []
    for (a, _, top_a), (b, _, top_b) in zip(run, run[1:]):
        a, b = np.array(a), np.array(b)
        t = float(np.clip((point[:2] - a) @ (b - a) / max((b - a) @ (b - a), 1e-12), 0.0, 1.0))
        spans.append((float(np.linalg.norm(point[:2] - a - t * (b - a))), top_a + t * (top_b - top_a)))
    return min(spans)[1]


def test_no_lava_on_a_wall_reaches_the_walls_top():
    """The wall's top where the lava is: a roof comes down along a wall (S-505-Req-1)."""
    for rid, lava, run, _, _ in _falls():
        assert len(lava), rid
        assert max(v[2] - _top_at(run, v) for tri in lava for v in tri) < -0.2, rid


def test_a_fall_widens_as_it_runs_down():
    """Half way up, the flow is under half as wide as at its foot."""
    for rid, lava, run, _, _ in _falls():
        foot = max(lo for _, lo, _ in run)
        top = min(hi for _, _, hi in run)
        assert _width_at(lava, (foot + top) / 2) < 0.5 * _width_at(lava, foot + 0.3), rid


def test_a_fall_lies_on_its_wall_not_in_it():
    """At most a twentieth of the lava on the wall lies behind the rock: a ray back to each
    piece from 2 u out meets none on the way."""
    for rid, lava, run, ways, rock in _falls():
        total = hidden = 0.0
        for tri in lava:
            area = np.linalg.norm(np.cross(tri[1] - tri[0], tri[2] - tri[0])) / 2
            point = tri.mean(axis=0)
            k = int(np.argmin([semantics._seg_dist_2d(point[0], point[1], a[0], b[0])
                               for a, b in zip(run, run[1:])]))
            start = point + 2.0 * np.array((*ways[k], 0.0))
            total += area
            hidden += area * _blocked(start, point, rock)
        assert hidden <= 0.05 * total, rid


def _blocked(start, end, faces) -> bool:
    """Whether any of ``faces`` stands between ``start`` and ``end``."""
    way = end - start
    e1, e2 = faces[:, 1] - faces[:, 0], faces[:, 2] - faces[:, 0]
    p = np.cross(way, e2)
    det = (e1 * p).sum(axis=1)
    sound = np.abs(det) > 1e-12
    inverse = np.where(sound, 1.0 / np.where(sound, det, 1.0), 0.0)
    s = start - faces[:, 0]
    u = (s * p).sum(axis=1) * inverse
    q = np.cross(s, e1)
    v = (q @ way) * inverse
    t = (e2 * q).sum(axis=1) * inverse
    return bool(np.any(sound & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0) & (t < 1 - 1e-4)))
