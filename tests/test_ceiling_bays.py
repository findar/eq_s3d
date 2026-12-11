"""Varied roofs (step 409, S-409-Req-1): a varied race's low room rises in bays where its head
room holds it from falling, and its Box rooms are panelled; every room keeps a player's head
room, and nothing over a room comes nearer than the Slab.
"""

import random

import numpy as np
import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators import geometry, semantics
from generators.outline import CEILING_GRADE, VARIED_BAY, add_relief, draw_outline
from generators.topology.embed import SLAB
from generators.wall_styles import MIN_HEAD, MIN_HEAD_H


def _outline(seed=4):
    return draw_outline((0.0, 0.0, 120.0, 100.0), [("S", 50.0, 70.0), ("E", 30.0, 45.0)], [],
                        complex="voronoi", cell_size=24.0, shape="blob", fill=0.8,
                        rng=random.Random(seed), wobble=4.0)


@pytest.fixture(scope="module")
def specs():
    out = {}
    for race in ("froglok", "sarnak", "goblin"):
        plan = ZonePlan(name="cb", zone_type="dungeon", dungeon_race=race, room_count=12,
                        verticality="moderate").validate()
        out[race] = [plan_to_spec(plan, seed=s) for s in (1, 2)]
    return out


def test_no_bay_draws_the_relief_as_before():
    a, b = _outline(), _outline()
    add_relief(a, 20.0, 2.0, 18.0, 12.0, 25.0, random.Random(1))
    add_relief(b, 20.0, 2.0, 18.0, 12.0, 25.0, random.Random(1), bay=0.0)
    assert a.drop == b.drop and a.lift == b.lift
    tall = _outline()
    add_relief(tall, 60.0, 0.0, 18.0, 12.0, 25.0, random.Random(1), bay=10.0)
    assert min(tall.drop) >= 0, "a room that may fall all the way draws no bay"


@pytest.mark.parametrize("seed", range(6))
def test_a_low_room_rises_in_bays_within_the_grade(seed):
    o = _outline(seed)
    height, min_head, bay = 18.0, 12.0, 6.0
    add_relief(o, height, 0.0, 16.0, min_head, 25.0, random.Random(seed), bay=bay)
    drop, pts = np.array(o.drop), np.array(o.verts)
    assert drop.min() < 0, "the roof rises somewhere"
    assert drop.min() >= -bay - 1e-3, "no higher than the clearance allows"
    assert (height - drop >= min_head - 1e-3).all(), "head room holds"
    for t in o.throats:
        inside = (pts[:, 0] >= t[0] - 1e-3) & (pts[:, 0] <= t[2] + 1e-3) & \
                 (pts[:, 1] >= t[1] - 1e-3) & (pts[:, 1] <= t[3] + 1e-3)
        assert (drop[inside] == 0).all(), "Throats keep the room's top"
    for c in o.cells:
        for a, b in zip(c, c[1:] + c[:1]):
            run = float(np.hypot(*(pts[a] - pts[b])))
            assert abs(drop[a] - drop[b]) <= run * CEILING_GRADE + 2e-3, "no edge is too steep"


def test_box_rooms_of_a_varied_race_are_panelled(specs):
    panelled = 0
    for race in ("froglok", "sarnak"):
        body = semantics.body_height(race)
        for spec in specs[race]:
            for room in spec.rooms:
                if room.outline is not None:
                    continue
                roof = geometry.box_roof(room, spec)
                if roof is None:
                    continue
                panelled += 1
                xs, ys, off = roof
                (x0, y0, _), (x1, y1, _) = room.bounds
                assert (xs[0], xs[-1], ys[0], ys[-1]) == (x0, x1, y0, y1)
                ring = [off[i][j] for i in range(len(xs) - 1) for j in range(len(ys) - 1)
                        if i in (0, len(xs) - 2) or j in (0, len(ys) - 2)]
                assert not any(ring), "the ring by the walls keeps the room's top"
                flat = [v for col in off for v in col]
                assert room.height + min(flat) >= max(MIN_HEAD_H * body, MIN_HEAD) - 1e-3, "head room holds"
                assert max(flat) <= min(VARIED_BAY * room.height, geometry.roof_clearance(room, spec)) + 1e-3
    assert panelled


def test_a_flat_race_keeps_its_roofs(specs):
    for spec in specs["goblin"]:
        assert all(geometry.box_roof(r, spec) is None for r in spec.rooms)
        assert all(min(r.outline.drop, default=0.0) >= 0 for r in spec.rooms if r.outline is not None)


def test_a_bay_keeps_the_slab_under_what_stands_over_it(specs):
    for race in ("froglok", "sarnak"):
        for spec in specs[race]:
            for room in spec.rooms:
                up = 0.0
                if room.outline is not None and room.outline.drop:
                    up = max(0.0, -min(room.outline.drop))
                elif room.outline is None and geometry.box_roof(room, spec):
                    up = max(v for col in geometry.box_roof(room, spec)[2] for v in col)
                if up <= 0:
                    continue
                (x0, y0, _), (x1, y1, top) = room.bounds
                for other in spec.rooms:
                    (a0, b0, z0), (a1, b1, _) = other.bounds
                    if other is room or z0 <= top or a0 >= x1 or a1 <= x0 or b0 >= y1 or b1 <= y0:
                        continue
                    assert z0 - (top + up) >= SLAB - 1e-6, (room.id, other.id)


def test_a_panelled_box_room_stays_low_poly(specs):
    spec = specs["sarnak"][0]
    room = next(r for r in spec.rooms if r.outline is None and geometry.box_roof(r, spec))
    xs, ys, _off = geometry.box_roof(room, spec)
    builder = geometry.MeshBuilder()
    before = len(builder.polygons)
    builder._add_box_roof(*geometry.box_roof(room, spec), room.bounds[1][2], 0)
    cells = (len(xs) - 1) * (len(ys) - 1)
    steps = 2 * cells
    assert len(builder.polygons) - before <= 2 * (cells + steps)
    assert cells <= 64
