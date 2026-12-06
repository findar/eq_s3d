"""Covered floors (S-281): a built floor takes a covered material (its picture with natural
ground drawn over it) where a cause put the ground there, laid in whole tiles on the floor's
texture grid, with hard seams (step 278's design; ``generators/covered.py``)."""

import pytest

from generators.builder import assign_texel_densities, surface_of
from generators.covered import BAND_DEPTH, band_rect, breach_covers, floor_covers, tile_of
from generators.geometry import MeshBuilder, _split_convex, build_mesh
from generators.textures.library import kind
from generators.transitions import breach_hosts
from generators.zone_spec import RoomSpec

PLAN = [{"purpose": "fortress", "race": "giant"}, {"purpose": "warren", "race": "goblin"}]
_BUILT = {}


def _spec(plan, seed, rooms=12, relationship="intrusion", verticality="moderate"):
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan

    key = (repr(plan), seed, rooms, relationship, verticality)
    if key not in _BUILT:
        zp = ZonePlan.from_controls({"zone_type": "dungeon", "room_count": rooms, "verticality": verticality,
                                     "layout": "graph", "districts": True,
                                     "district_relationship": relationship, "district_plan": plan}, [])
        spec = plan_to_spec(zp, seed=seed, warnings=[])
        assign_texel_densities(spec)
        _BUILT[key] = spec
    return _BUILT[key]


def _mesh(spec, covers_on=True, monkeypatch=None):
    if not covers_on:
        monkeypatch.setattr(MeshBuilder, "_covers_of", lambda self, spec: {})
    mb = build_mesh(spec)
    if not covers_on:
        monkeypatch.undo()
    return mb


def _covered_faces(mb):
    names = {m.index: m.name for m in mb.materials}
    for p in mb.polygons:
        if "_covered_" in names[p.material]:
            yield names[p.material], [mb.vertices[i] for i in (p.v1, p.v2, p.v3)]


def test_a_covered_floor_is_a_floor_surface():
    assert surface_of("fortress_floor_covered_dirt") == ("fortress", "floor", "floor")
    assert surface_of("floor_covered_rubble") == ("", "floor", "floor")


def test_a_band_is_whole_tiles_at_its_door():
    """On the tile grid: from the wall to the grid line nearest ``BAND_DEPTH``, at most two
    tiles in, and half a tile to a tile and a half past each end of the door."""
    room = RoomSpec(id="r", center_x=100.0, center_y=100.0, width=200.0, depth=200.0)
    (x0, y0, _), (x1, y1, _) = room.bounds
    for tile in (14.1, 28.1, 100.0):
        for side in "SNWE":
            rect = band_rect(room, side, 90.0, 110.0, tile)
            lo, hi = (rect[0], rect[2]) if side in "SN" else (rect[1], rect[3])
            deep = {"S": rect[3] - y0, "N": y1 - rect[1], "W": rect[2] - x0, "E": x1 - rect[0]}[side]
            assert tile / 2 - 1e-6 <= deep <= 2 * tile + 1e-6
            assert tile / 2 - 1e-6 <= 90.0 - lo <= 1.5 * tile + 1e-6
            assert tile / 2 - 1e-6 <= hi - 110.0 <= 1.5 * tile + 1e-6
            inner = {"S": rect[3], "N": rect[1], "W": rect[2], "E": rect[0]}[side]
            assert abs(inner / tile - round(inner / tile)) < 1e-6          # a grid line
            assert abs(lo / tile - round(lo / tile)) < 1e-6 and abs(hi / tile - round(hi / tile)) < 1e-6
    rect = band_rect(room, "S", 90.0, 110.0, 28.1)
    assert abs((rect[3] - y0) - BAND_DEPTH) <= 28.1 / 2


def test_a_cut_keeps_the_face_whole():
    tri = [(0.0, 0.0, 0.0), (10.0, 0.0, 1.0), (0.0, 10.0, 2.0)]
    assert _split_convex(tri, 0, 20.0) == [tri] and _split_convex(tri, 0, 0.0) == [tri]
    lo, hi = _split_convex(tri, 0, 4.0)
    assert all(p[0] <= 4.0 + 1e-9 for p in lo) and all(p[0] >= 4.0 - 1e-9 for p in hi)
    for p in lo + hi:          # on the face's plane: z = x / 10 + y / 5
        assert abs(p[2] - (p[0] / 10 + p[1] / 5)) < 1e-9


@pytest.mark.parametrize("seed", [2001, 2002])
def test_every_dug_breach_into_a_built_room_has_its_band(seed, monkeypatch):
    """S-281 task 2: each breach from a natural-floored intruder into a built host has a
    band on the host's floor at its door, no other room's floor is covered, every covered
    face lies within two tiles of its door, and the walk gate reads the build as before."""
    from analyzer.traverse import report_with_props, shell_report

    spec = _spec(PLAN, seed)
    rooms = {r.id: r for r in spec.rooms}
    covers = floor_covers(spec)
    want = set()
    for cid, host in breach_hosts(spec).items():
        cor = next(c for c in spec.corridors if c.id == cid)
        other = cor.to_room if host == cor.from_room else cor.from_room
        if kind(rooms[host].floor_material) == "built" and kind(rooms[other].floor_material) == "natural":
            want.add((host, cid))
    assert want and {(r, c.corridor) for r, cs in covers.items() for c in cs} == want
    mb = _mesh(spec)
    seen = set()
    for name, vs in _covered_faces(mb):
        cx, cy = sum(v.x for v in vs) / 3, sum(v.y for v in vs) / 3
        hits = [(rid, c) for rid, cs in covers.items() for c in cs
                if c.material == name and c.rect[0] - 1e-3 <= cx <= c.rect[2] + 1e-3
                and c.rect[1] - 1e-3 <= cy <= c.rect[3] + 1e-3]
        assert hits, (name, cx, cy)
        rid, c = hits[0]
        seen.add((rid, c.corridor))
        side, c0, c1 = c.door
        tile = tile_of(spec, c.floor)
        (x0, y0, _), (x1, y1, _) = rooms[rid].bounds
        for v in vs:
            along, depth = {"S": (v.x, v.y - y0), "N": (v.x, y1 - v.y),
                            "W": (v.y, v.x - x0), "E": (v.y, x1 - v.x)}[side]
            assert depth <= 2 * tile + 1e-3 and max(c0 - along, along - c1) <= 2 * tile + 1e-3
    assert seen == want

    def verdict(mesh):
        rep = report_with_props(shell_report(mesh.to_ter("t"), spec, check_corridors=True), spec, [])
        return (rep.reachable_rooms, [(r.room_id, r.reachable) for r in rep.rooms],
                [(c.corridor_id, c.connected, c.reason) for c in rep.corridors],
                [(o.room_id, o.ok, o.reason) for o in rep.outlines])

    assert verdict(mb) == verdict(_mesh(spec, False, monkeypatch))


def test_a_breach_between_built_rooms_stays_hard():
    """A temple's breach into a fortress: both floors laid, so no band (a hard seam)."""
    spec = _spec([{"purpose": "fortress", "race": "giant"}, {"purpose": "temple", "race": "human"}], 2002)
    rooms = {r.id: r for r in spec.rooms}
    hosts = breach_hosts(spec)
    assert hosts and all(kind(rooms[r].floor_material) == "built"
                         for cid, h in hosts.items()
                         for c in spec.corridors if c.id == cid for r in (c.from_room, c.to_room))
    assert floor_covers(spec) == {}
    assert not list(_covered_faces(build_mesh(spec)))

