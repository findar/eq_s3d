"""A rock roof's picture keeps its size where the roof slopes (step 493 task 7, S-493-Req-6).

A room's roof wore its picture laid from straight above, so it was drawn out into streaks
along every slope. Now each joined piece of natural roof is relaxed (``shapes.relax``).
"""

import numpy as np
import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators import geometry as G
from generators.covered import roof_grid
from generators.shapes.relax import relax
from generators.textures.recipes import NATURAL, resolve


def cave_spec(theme, seed=1):
    plan = ZonePlan(name="c", zone_type="dungeon", room_count=16, dungeon_theme=theme,
                    layout="graph", verticality="moderate").validate()
    return plan_to_spec(plan, seed=seed)


def room_roofs(theme):
    """Each room's rock roof as built: (triangles' corners in pictures, their places)."""
    spec = cave_spec(theme)
    real = G.MeshBuilder.add_room
    roofs = []

    def add_room(mb, room, *args, **kwargs):
        first = len(mb.polygons)
        real(mb, room, *args, **kwargs)
        recipe = resolve(room.ceiling_material)
        if recipe is None or recipe.family not in NATURAL or roof_grid(room, spec) is not None:
            return
        index = mb._material_index[room.ceiling_material]
        faces = [p for p in mb.polygons[first:] if p.material == index and mb._faces_down_for_test(p)]
        if faces:
            vs = [[mb.vertices[i] for i in (p.v1, p.v2, p.v3)] for p in faces]
            scale = mb._uv_scale[index]
            roofs.append((np.array([[(v.x, v.y, v.z) for v in tri] for tri in vs]) * scale,
                          np.array([[(v.u, v.v) for v in tri] for tri in vs])))

    from generators.mesh.floors import _faces_down
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(G.MeshBuilder, "add_room", add_room)
        patch.setattr(G.MeshBuilder, "_faces_down_for_test", _faces_down, raising=False)
        G.build_mesh(spec)
    return roofs


def stretches(corners, places):
    """Each triangle's area, and how far its picture is drawn out the longer way and the
    shorter: 1 is true size (the corners are given in pictures)."""
    e1, e2 = corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0]
    long = np.linalg.norm(e1, axis=1)
    along = e1 / long[:, None]
    normal = np.cross(e1, e2)
    area = np.linalg.norm(normal, axis=1) / 2
    across = np.cross(normal / (2 * area)[:, None], along)
    surface = np.stack([np.stack([long, 0 * long], 1),
                        np.stack([(e2 * along).sum(1), (e2 * across).sum(1)], 1)], 2)
    picture = np.stack([places[:, 1] - places[:, 0], places[:, 2] - places[:, 0]], 2)
    size = np.linalg.svd(picture @ np.linalg.inv(surface), compute_uv=False)
    return area, 1 / size[:, 1], 1 / size[:, 0]


@pytest.mark.parametrize("theme", ["warren", "mine_delve"])
def test_a_rock_roof_is_hardly_drawn_out(theme):
    """At most 0.1 of 100 parts of a dungeon's rooms' rock roofs is drawn out by more than
    half again, and at most 1 by more than a fifth (laid from above: 0.3 to 1.1, and 2 to 5)."""
    total = half = fifth = 0.0
    for corners, places in room_roofs(theme):
        sound = np.linalg.norm(np.cross(corners[:, 1] - corners[:, 0],
                                        corners[:, 2] - corners[:, 0]), axis=1) > 1e-8
        area, worst, _ = stretches(corners[sound], places[sound])
        total += area.sum()
        half += area[worst > 1.5].sum()
        fifth += area[worst > 1.2].sum()
    assert total > 0
    assert half <= 0.001 * total
    assert fifth <= 0.01 * total


def _bent_sheet():
    """A strip of triangles folded up at 60 degrees half way, its picture laid from above."""
    xs = [(0.0, 0.0), (1.0, 0.0), (1.5, np.sqrt(3) / 2)]
    corners, places = [], []
    for (x0, z0), (x1, z1) in zip(xs, xs[1:]):
        a, b, c, d = (x0, 0.0, z0), (x1, 0.0, z1), (x1, 1.0, z1), (x0, 1.0, z0)
        for tri in ((a, b, c), (a, c, d)):
            corners.append(tri)
            places.append([(x, y) for x, y, _ in tri])
    return np.array(corners), np.array(places)


def test_a_folded_sheet_unfolds_without_a_cut():
    corners, places = _bent_sheet()
    out = relax(corners, places)
    _, longer, shorter = stretches(corners, out)
    assert longer.max() < 1.02 and shorter.min() > 0.98
    at = {}
    for tri, new in zip(corners.tolist(), out.tolist()):
        for corner, place in zip(tri, new):
            assert at.setdefault(tuple(corner), place) == place
    assert (relax(corners, places) == out).all()


def test_a_flat_piece_keeps_its_places_to_the_last_digit():
    corners, places = _bent_sheet()
    flat = corners[:2] + (0.0, 5.0, 0.0)
    own = places[:2] * 1.234567891
    out = relax(np.concatenate([corners, flat]), np.concatenate([places, own]))
    assert (out[-2:] == own).all()
    assert (relax(flat, own) == own).all()


def test_the_picture_keeps_the_way_round_it_is_read():
    corners, places = _bent_sheet()
    for mirror in ((1.0, 1.0), (-1.0, 1.0)):
        out = relax(corners, places * mirror)
        turn = lambda p: np.sign(np.linalg.det(np.stack([p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]], 2)))
        assert (turn(out) == turn(places * mirror)).all()


def wall_over(tris, axis, plane, along, floor):
    """How tall the wall is that stands at ``along`` on a door's plane (``axis`` at
    ``plane``), 2 u or more over ``floor``: what shows between the doorway and the roof."""
    on = tris[np.all(np.abs(tris[:, :, axis] - plane) < 0.01, axis=1)]
    spans = []
    for tri in on:
        points = [(c[1 - axis], c[2]) for c in tri]
        heights = [za + (zb - za) * (along - a) / (b - a)
                   for (a, za), (b, zb) in zip(points, points[1:] + points[:1])
                   if min(a, b) <= along < max(a, b)]
        if heights and max(heights) - min(heights) > 1e-6 and max(heights) > floor + 2.0:
            spans.append((max(min(heights), floor + 2.0), max(heights)))
    return sum(hi - lo for lo, hi in spans)


@pytest.mark.parametrize("theme, seed", [("cave", 1783534785), ("warren", 327398529),
                                         ("mine_delve", 2038354559), ("lava_forge", 2077877826)])
def test_no_room_roof_stands_a_hair_over_its_passage(theme, seed):
    """S-493-Req-8: at every door the room's roof is level with the passage's or a u or more
    higher, so no sliver of wall crosses the ceiling."""
    spec = cave_spec(theme, seed)
    mb = G.build_mesh(spec)
    tris = np.array([[(v.x, v.y, v.z) for v in (mb.vertices[p.v1], mb.vertices[p.v2],
                                                mb.vertices[p.v3])] for p in mb.polygons])
    hairs, doors = [], 0
    for room in spec.rooms:
        (x0, y0, _), (x1, y1, _) = room.bounds
        for cor, end, side, c0, c1, _top, floor in G._corridor_openings(room, spec):
            plane = {"E": x1, "W": x0, "N": y1, "S": y0}[side]
            strip = wall_over(tris, 0 if side in "EW" else 1, plane, (c0 + c1) / 2 + 0.013, floor)
            doors += 1
            if 0.02 < strip < 1.0:
                hairs.append((room.id, cor.id, end, round(float(strip), 2)))
    assert doors > 20
    assert not hairs
