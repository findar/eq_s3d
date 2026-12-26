"""Covered floors (S-281): a built floor takes a covered material (its picture with natural
ground drawn over it) where a cause put the ground there, laid in whole tiles on the floor's
texture grid, with hard seams (step 278's design; ``generators/covered.py``); a ruin's spill
and an abandoned floor's drifts fade instead, a per-vertex blend with no line (S-338)."""

import math
from collections import Counter

import pytest

from analyzer.floor_seams import OFF, floor_seams
from generators.builder import assign_texel_densities, surface_of
from generators.covered import (BAND_DEPTH, BAND_RANGE, BAND_TILES, HALF_TILE_H, ROW_TILES, WORLD, band_rect,
                                band_rows, band_step, breach_covers, floor_covers, floor_grids, laid_tile,
                                ruin_reach, roof_grids, tile_of, whole_tiles)
from core.ter import Vertex
from generators.geometry import MeshBuilder, Polygon, _split_convex, build_mesh
from generators.textures.library import kind
from generators.transitions import breach_hosts
from generators.outline import Outline
from generators.zone_spec import RoomSpec, ZoneSpec
from generators.layout import LayoutGenerator, class_band, room_links

PLAN = [{"purpose": "fortress", "race": "giant"}, {"purpose": "warren", "race": "goblin"}]
#: S-336 (the user at 331: "there should be no half giant tile"): a breach into the giants'
#: 74.5 u tiles lays no band, so the band's own shape is read on an ogre fortress's 38.1 u
#: tiles, the largest a band lays whole; it is breached at every seed these tests read.
BANDED = [{"purpose": "fortress", "race": "ogre"}, {"purpose": "warren", "race": "goblin"}]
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
    """On the tile grid: from the wall to the grid line nearest ``BAND_DEPTH``, and half a tile
    to a tile and a half past each end of the door. Small tiles (S-284): two rows, a tile and
    a half to two and a half tiles in and within ``BAND_RANGE``, the door row from the wall
    half a tile to a tile and a half deep and one whole tile behind it. Large tiles (S-288),
    where two rows would end outside ``BAND_RANGE``: the door row alone, at least half a tile
    deep, to the grid line nearest ``BAND_DEPTH``. A tile wider than ``BAND_RANGE`` (S-331:
    a giant's 74.5 u, here 100 u) lays its band on its own grid of halved tiles
    (``band_step``: 25 u), one row inside ``BAND_RANGE``, never one whole tile."""
    assert band_step(14.1) == 14.1 and band_step(28.1) == 28.1
    assert band_step(74.5) == pytest.approx(37.25) and band_step(100.0) == pytest.approx(25.0)
    for room in (RoomSpec(id="r", center_x=100.0, center_y=100.0, width=200.0, depth=200.0),
                 RoomSpec(id="r", center_x=107.3, center_y=93.9, width=203.0, depth=187.0)):
        (x0, y0, _), (x1, y1, _) = room.bounds
        for tile in (14.1, 28.1, 100.0):
            step = band_step(tile)
            for side in "SNWE":
                rect = band_rect(room, side, 90.0, 110.0, tile)
                lo, hi = (rect[0], rect[2]) if side in "SN" else (rect[1], rect[3])
                deep = {"S": rect[3] - y0, "N": y1 - rect[1], "W": rect[2] - x0, "E": x1 - rect[0]}[side]
                inner = {"S": rect[3], "N": rect[1], "W": rect[2], "E": rect[0]}[side]
                if step < tile:
                    # off the half-tile grid (room 2's west wall: lines 19.2 and 44.2 u in), the
                    # band takes the first halving with a line in range (12.5 u here)
                    step = band_step(tile)
                    while abs(inner / step - round(inner / step)) > 1e-6:
                        step /= 2
                    assert step >= (BAND_RANGE[1] - BAND_RANGE[0]) / 2, (tile, side, step)
                assert step / 2 - 1e-6 <= 90.0 - lo <= 1.5 * step + 1e-6
                assert step / 2 - 1e-6 <= hi - 110.0 <= 1.5 * step + 1e-6
                assert abs(inner / step - round(inner / step)) < 1e-6          # a grid line
                ends = (x0, x1) if side in "SN" else (y0, y1)
                for end in (lo, hi):                                           # a grid line or the room's end
                    assert abs(end / step - round(end / step)) < 1e-6 or end in ends
                if step < tile:
                    assert BAND_RANGE[0] - 1e-6 <= deep <= BAND_RANGE[1] + 1e-6, (tile, side, deep)
                rows = band_rows(room, side, 90.0, 110.0, tile)
                across = (1, 3) if side in "SN" else (0, 2)
                wall = {"S": y0, "N": y1, "W": x0, "E": x1}[side]
                door = rows[0][1]
                assert rows[0][0] == 0 and wall in (door[across[0]], door[across[1]])   # the door row at the wall
                if tile == 14.1:
                    assert BAND_TILES[0] * tile - 1e-6 <= deep <= BAND_TILES[1] * tile + 1e-6
                    assert BAND_RANGE[0] - 1e-6 <= deep <= BAND_RANGE[1] + 1e-6
                    assert abs(deep - BAND_DEPTH) <= tile / 2 + 1e-6
                    (r1, back), = rows[1:]
                    assert r1 == 1
                    spans = sorted([(door[across[0]], door[across[1]]), (back[across[0]], back[across[1]])])
                    assert spans[0][1] == spans[1][0]                                  # they meet
                    assert (spans[0][0], spans[1][1]) == (rect[across[0]], rect[across[1]])   # and make the band
                    assert tile / 2 - 1e-6 <= door[across[1]] - door[across[0]] <= 1.5 * tile + 1e-6
                    assert abs((back[across[1]] - back[across[0]]) - tile) < 1e-6      # one whole tile behind
                else:
                    assert len(rows) == 1 and door == rect                             # one row, the band
                    if step < tile:                                                    # S-331: in range, checked above
                        assert deep >= ROW_TILES[0] * step - 1e-6
                        continue
                    assert ROW_TILES[0] * step - 1e-6 <= deep <= ROW_TILES[1] * step + 1e-6
                    assert deep - step < max(ROW_TILES[0] * step, BAND_DEPTH)          # the first line past 29 at most


def _band_depths(spec):
    """``(room, door, rows, depth, tile)`` of every door band in *spec*."""
    rooms = {r.id: r for r in spec.rooms}
    bands = {}
    for rid, cs in floor_covers(spec).items():
        for c in cs:
            if c.rect is not None and c.door is not None:
                bands.setdefault((rid, c.corridor, c.door), []).append(c)
    for (rid, _cid, door), rows in bands.items():
        side = door[0]
        (x0, y0, _), (x1, y1, _) = rooms[rid].bounds
        deep = max({"S": r[3] - y0, "N": y1 - r[1], "W": r[2] - x0, "E": x1 - r[0]}[side]
                   for r in (c.rect for c in rows))
        yield rid, door, sorted(rows, key=lambda c: c.row), deep, tile_of(spec, rows[0].floor)


@pytest.mark.parametrize("rooms", [12, pytest.param(16, marks=pytest.mark.slow)])
def test_a_band_stays_near_stocks_depth(rooms):
    """S-288 (step 278's ~29 u drift): raced graph, moderate, seeds 2001-2010. A two-row band
    ends within ``BAND_RANGE``; where two whole rows cannot (28.1 u fortress tiles), the band
    is the door row alone at the heavier cover, to the grid line nearest ``BAND_DEPTH`` at
    least half a tile in: within half a tile of it. S-292: a built floor's grid starts at its
    wall corner toward its bands, so a band at that wall is whole tiles deep (one 28.1 u tile),
    and every band is 20-40 u deep or exactly one tile (step 288: 22 of 35). S-311: a built
    room is whole tiles across, so a band on the far wall is whole tiles too (s2006 room_6's
    north band was 37.9 u). S-331: a giant's 74.5 u tiles lay their band in 37.25 u half
    tiles (``band_step``), so every band is 20-40 u deep: none is one whole giant tile. S-336
    (the user at 331: "there should be no half giant tile"): a breach into the giants' 74.5 u
    tiles lays no band at all; the bands are read on an ogre fortress (``BANDED``). S-360: its
    spill fades from the hole instead (no rect, no line)."""
    from generators.textures.library import BAND_COVER, cover_share

    n = big = 0
    for seed in range(2001, 2011):
        giants = _spec(PLAN, seed, rooms)
        hosts = breach_hosts(giants)
        assert not [c for cs in floor_covers(giants).values() for c in cs if c.corridor in hosts and not c.second]
        spec = _spec(BANDED, seed, rooms)
        grids = floor_grids(spec)
        for rid, door, rows, deep, tile in _band_depths(spec):
            n += 1
            assert cover_share(rows[0].material) == BAND_COVER, (seed, rid, door)
            assert BAND_RANGE[0] - 1e-6 <= deep <= BAND_RANGE[1] + 1e-6, (seed, rid, deep, tile)
            (x0, y0, _), (x1, y1, _) = next(r for r in spec.rooms if r.id == rid).bounds
            wall, o = {"S": (y0, grids[rid][1]), "N": (y1, grids[rid][1]),
                       "W": (x0, grids[rid][0]), "E": (x1, grids[rid][0])}[door[0]]
            # S-311: the room is whole tiles across, so a band at either wall is whole steps
            # (whole tiles, or a big tile's halves: S-331)
            step = band_step(tile)
            big += step < tile
            assert abs(deep / step - round(deep / step)) < 1e-6, (seed, rid, door, deep, wall == o)
            if len(rows) == 2:
                assert BAND_RANGE[0] - 1e-6 <= deep <= BAND_RANGE[1] + 1e-6, (seed, rid, door, deep)
            else:
                assert len(rows) == 1, (seed, rid, door, rows)
                # two rows could miss BAND_RANGE: its overlap with BAND_TILES is under a tile
                lo, hi = max(BAND_RANGE[0], BAND_TILES[0] * step), min(BAND_RANGE[1], BAND_TILES[1] * step)
                assert hi - lo < step, (seed, rid, door, step)
                assert ROW_TILES[0] * step - 1e-6 <= deep <= ROW_TILES[1] * step + 1e-6, (seed, rid, door, deep)
                if step <= BAND_DEPTH:
                    assert abs(deep - BAND_DEPTH) <= step / 2 + 1e-6, (seed, rid, door, deep)
    assert n and not big        # the giants' fortress lays no breach band (above)


def test_a_band_on_a_grid_from_its_wall_is_whole_tiles():
    """S-292: on a grid set out from the band's own wall, a one-row band on 28.1 u tiles is
    exactly one tile deep and a two-row band on 14.1 u tiles exactly two, at any wall."""
    room = RoomSpec(id="r", center_x=107.3, center_y=93.9, width=203.0, depth=187.0)
    (x0, y0, _), (x1, y1, _) = room.bounds
    for side, origin in (("S", (x0, y0)), ("W", (x0, y0)), ("N", (x1, y1)), ("E", (x1, y1))):
        for tile, tiles in ((28.1, 1), (14.1, 2)):
            rows = band_rows(room, side, 90.0, 110.0, tile, origin)
            assert len(rows) == tiles
            for _row, r in rows:
                across = r[3] - r[1] if side in "SN" else r[2] - r[0]
                assert abs(across - tile) < 1e-6, (side, tile, r)


def test_whole_tiles_rounds_to_the_nearest_inside_the_band():
    """S-311: ``whole_tiles`` takes the nearest whole tile count, the other neighbour where
    the nearest leaves the band, and the side itself where neither fits."""
    assert whole_tiles(100.0, 28.1) == pytest.approx(4 * 28.1)
    assert whole_tiles(80.0, 28.1) == pytest.approx(3 * 28.1)
    assert whole_tiles(100.0, 28.1, hi=100.0) == pytest.approx(3 * 28.1)
    assert whole_tiles(80.0, 28.1, lo=80.0) == pytest.approx(3 * 28.1)
    assert whole_tiles(90.0, 28.1, lo=85.0, hi=95.0) == 90.0
    assert whole_tiles(10.0, 28.1) == pytest.approx(28.1)


def test_whole_tiles_rounds_toward_the_size_class():
    """S-412: with a class band, only a count inside it is taken: the one below first
    (*toward* < 0), above first (> 0) or the nearest; then a half count with *half*; else the
    side itself. A side already whole stays."""
    t = 28.1
    assert whole_tiles(63.0, t, 40.0, 130.0, -1, (40.0, 73.0)) == pytest.approx(2 * t)
    assert whole_tiles(63.0, t, 40.0, 130.0, 1, (63.0, math.inf)) == pytest.approx(3 * t)
    assert whole_tiles(46.5, t, 40.0, 130.0, -1, (0.0, 53.5)) == 46.5
    assert whole_tiles(46.5, t, 40.0, 130.0, -1, (0.0, 53.5), half=True) == pytest.approx(1.5 * t)
    assert whole_tiles(130.0, t, 40.0, 130.0, 1, (130.0, math.inf), half=True) == 130.0
    assert whole_tiles(3 * t, t, 40.0, 130.0, -1, (40.0, 90.0)) == pytest.approx(3 * t)
    assert whole_tiles(1.5 * t, t, 40.0, 130.0, -1, (0.0, 50.0), half=True) == pytest.approx(1.5 * t)


def test_a_room_rounds_toward_its_race_size_mix(monkeypatch):
    """S-412 (P-5-301, P-5-300): a kobold's small room is not rounded up past its class (a
    half tile, as stock's small races lay them), its medium room rounds down, its great
    hall keeps its drawn 26 H rather than rounding down, and both rooms of a stair round to
    the nearest whole count as before (its stair still lands)."""
    from types import SimpleNamespace

    import generators.covered as covered
    from generators import semantics
    from generators.zone_spec import ZoneSpec

    t = 28.1
    monkeypatch.setattr(covered, "laid_tile", lambda spec, floor: t)
    gen = LayoutGenerator("dungeon", seed=1)
    gen.race, gen._room_race = "kobold", None
    h = semantics.body_height("kobold")
    drawn = {"small": 9.3 * h, "medium": 12.26 * h, "huge": 26.0 * h, "stair": 12.65 * h,
             "low": 15.0 * h}
    rooms = [RoomSpec(id=k, center_x=0.0, center_y=0.0, width=v, depth=v, height=20.0)
             for k, v in drawn.items()]
    sizes = {"small": "small", "medium": "medium", "huge": "huge", "stair": "small", "low": "medium"}
    result = SimpleNamespace(record={"rooms": {k: {"size": v} for k, v in sizes.items()}},
                             levels=[0, 0, 0, 1, 0], edges=[(4, 3, "below")])
    gen._size_built_rooms(ZoneSpec(name="t", zone_type="dungeon"), rooms, ["floor"] * 5, 0, None, result)
    got = {r.id: r.width for r in rooms}
    assert got["small"] == pytest.approx(1.5 * t)
    assert got["small"] <= class_band("small", "kobold")[1]
    assert got["medium"] == pytest.approx(2 * t)
    assert got["huge"] == pytest.approx(26.0 * h)
    assert got["stair"] == pytest.approx(2 * t)
    assert got["low"] == pytest.approx(3 * t)     # a medium room would round down to 2


@pytest.mark.parametrize("seed", [2001, 2006])
def test_a_built_room_is_whole_tiles_across(seed):
    """S-311 (stock: guk, najena, akanon lay a whole tile at both opposite walls 82% of the
    times one wall has one): a built room's width and depth are whole tiles of its floor, so
    the grid set out from one wall (``floor_grids``) meets the opposite wall on a line. S-412:
    but where its size class holds no whole count: then a half tile for a race no taller than
    ``HALF_TILE_H`` (stock's small races), else the drawn side, and a great hall is never
    rounded down. Most sides stay whole."""
    from generators import semantics

    spec = _spec(PLAN, seed)
    built = whole = 0
    for room in spec.rooms:
        if kind(room.floor_material) != "built":
            continue
        tile = tile_of(spec, room.floor_material)
        assert tile == laid_tile(spec, room.floor_material)
        size = spec.layout["rooms"][room.id]["size"]
        race = semantics.room_race(spec, room)
        lo, hi = semantics.room_bands(race)[0]
        b0, b1 = class_band(size, race)
        for side in (room.width, room.depth):
            built += 1
            n = side / tile
            if abs(n - round(n)) < 1e-6:
                whole += 1
                continue
            if abs(n - 0.5 - round(n - 0.5)) < 1e-6:
                assert semantics.body_height(race) <= HALF_TILE_H, (room.id, side, tile)
                continue
            # kept: no whole count in reach the way it rounds
            above = math.ceil(n) * tile
            assert above > min(hi, max(b1, side)) + 1e-6, (room.id, size, side, tile)
            if size != "huge":
                below = math.floor(n) * tile
                assert below < max(lo, min(b0, side) if size not in ("tiny", "small") else lo) - 1e-6,                     (room.id, size, side, tile)
    assert built and whole >= 0.7 * built, (whole, built)


def test_a_built_floor_is_laid_from_its_wall_corner():
    """S-292: every up-facing face of a built room's floor (and its covered floor) maps its
    UVs from the room's grid corner (``floor_grids``, one of its wall corners), so a whole
    tile meets the walls there; a natural room's floor keeps the world's grid."""
    spec = _spec(BANDED, 2001)
    mb = build_mesh(spec)
    grids = floor_grids(spec)
    names = {m.index: m.name for m in mb.materials}
    scales = {m.name: mb._uv_scale[m.index] for m in mb.materials}
    built = natural = 0
    for room in spec.rooms:
        (x0, y0, _), (x1, y1, _) = room.bounds
        origin = grids.get(room.id)
        if kind(room.floor_material) == "built":
            assert origin is not None and origin[0] in (x0, x1) and origin[1] in (y0, y1)
            built += 1
        else:
            assert origin is None
            natural += 1
        ox, oy = origin or WORLD
        faces = list(_floor_faces(mb, room))
        assert faces, room.id
        for name, vs in faces:
            s = scales[name]
            for v in vs:
                assert (v.u, v.v) == pytest.approx(((v.x - ox) * s, -(v.y - oy) * s), abs=1e-6), (room.id, name)
    assert built and natural
    assert any("_covered_" in names[p.material] for p in mb.polygons)


def test_a_built_corridor_runs_on_its_rooms_grid():
    """S-296: a corridor whose floor at its from-door is its built room's floor material lays
    its tiles on that room's grid, so the grid lines meet across the door line: every floor face
    of that material touching the door's plane, the room's and the corridor's, is on one grid.
    Seed 2003 since S-440 (a climax trades draws with its District's biggest room before
    placement): seed 2001's room_0 has a dirt cover over its floor at the entryway's door, so the
    room's side of that door is no longer its plain floor; 2003 is the first seed from 2001 whose
    every such door meets on one grid (2002's corr_11 at room_1 does not)."""
    from generators.geometry import _corridor_openings

    spec = _spec(PLAN, 2003)        # 2001 until S-440
    mb = build_mesh(spec)
    rooms = {r.id: r for r in spec.rooms}
    grids = floor_grids(spec)
    met = 0
    for cor in spec.corridors:
        room = rooms[cor.from_room]
        if cor.floor_material != room.floor_material or room.id not in grids:
            continue
        mat = mb._material_index[room.floor_material]
        scale = mb._uv_scale[mat]
        tile = 1.0 / scale
        (x0, y0, _), (x1, y1, _) = room.bounds
        for _c, end, side, c0, c1, _top, _floor in _corridor_openings(room, spec, [cor]):
            if end != "from":
                continue
            axis = 0 if side in "EW" else 1
            plane = {"E": x1, "W": x0, "N": y1, "S": y0}[side]
            at, sides = [], set()
            for p in mb.polygons:
                if p.material != mat or not mb._faces_up(p):
                    continue
                vs = [mb.vertices[i] for i in (p.v1, p.v2, p.v3)]
                on = [(v.y if axis == 0 else v.x) for v in vs
                      if abs((v.x if axis == 0 else v.y) - plane) < 0.05 and abs(v.z - room.floor_z) < 1.0]
                if len(on) >= 2 and min(on) < c1 - 0.1 and max(on) > c0 + 0.1:
                    v = vs[0]
                    at.append(((v.x - v.u / scale) % tile, (v.y + v.v / scale) % tile))
                    sides.add(sum((w.x if axis == 0 else w.y) for w in vs) / 3 > plane)
            assert sides == {True, False}, (cor.id, room.id)       # the room's floor and the corridor's
            for a in at:
                for k in (0, 1):
                    d = abs(a[k] - at[0][k]) % tile
                    assert min(d, tile - d) < 0.01, (cor.id, room.id, at)
            met += 1
    assert met >= 4


def _doorway_strips(mb, spec, depth):
    """Each corridor's end at a room's door: ``(corridor, end, room, faces)``, the level faces
    of the mesh across the opening within ``depth(corridor, end)`` u out from the wall plane
    and at the door's floor (a ramp's foot with it)."""
    from generators.geometry import SILL_GRADE, _corridor_openings
    rooms = {r.id: r for r in spec.rooms}
    for cor in room_links(spec):
        for end, rid in (("from", cor.from_room), ("to", cor.to_room)):
            room = rooms[rid]
            (x0, y0, _), (x1, y1, _) = room.bounds
            for _c, e, side, c0, c1, _top, _floor in _corridor_openings(room, spec, [cor]):
                if e != end:
                    continue
                axis = 0 if side in "EW" else 1
                plane = {"E": x1, "W": x0, "N": y1, "S": y0}[side]
                out = 1.0 if side in "EN" else -1.0
                deep = depth(cor, end)
                faces = []
                for p in mb.polygons:
                    vs = [mb.vertices[i] for i in (p.v1, p.v2, p.v3)]
                    d = [out * ((v.x if axis == 0 else v.y) - plane) for v in vs]
                    across = sum((v.y if axis == 0 else v.x) for v in vs) / 3
                    if (mb._faces_up(p) and min(d) > -1e-6 and max(d) < deep + 1e-6 and c0 <= across <= c1
                            and all(abs(v.z - room.floor_z) <= deep * SILL_GRADE for v in vs)):
                        faces.append(p)
                yield cor, end, room, faces


def _threshold_depth(mb, cor, end):
    """How deep the threshold at this door is: its frame's head strip, else (no frame) the 8 u
    the strip is read over to see that nothing was laid."""
    frame = mb.ctx.reveals.get((cor.id, end))
    if frame is None:
        return 8.0
    y0, y1 = frame["strips"]["head"]
    return (y1 - y0) / 256.0 / mb._uv_scale[frame["mat"]]


def test_a_far_door_where_the_grid_jumps_has_a_sill():
    """S-301, S-494-Req-2: where a built corridor's floor runs on another room's grid at a
    framed door (``sill_ends``), the corridor's floor across the opening, one head strip of the
    frame deep, is a threshold in the frame's own picture: its faces where the floor's were
    (flat, or a ramp's foot), its stones along the opening as the head's are and one strip
    across. No other door gets one."""
    from generators.geometry import sill_ends

    spec = _spec(PLAN, 2001)
    mb = build_mesh(spec)
    grids = floor_grids(spec)
    names = {m.index: m.name for m in mb.materials}
    sills = 0
    for cor, end, room, faces in _doorway_strips(mb, spec, lambda c, e: _threshold_depth(mb, c, e)):
        jumps = {(e, rid) for e, rid, _m in sill_ends(cor, spec, grids)}
        frame = mb.ctx.reveals.get((cor.id, end))
        strip = {names[p.material] for p in faces}
        if (end, room.id) in jumps and frame is not None:
            assert end == "to" and strip == {names[frame["mat"]]}, (cor.id, end, strip)
            y0, y1 = frame["strips"]["head"]
            for p in faces:
                for v in (mb.vertices[i] for i in (p.v1, p.v2, p.v3)):
                    along = v.y if frame["axis"] == 0 else v.x
                    assert v.u == pytest.approx((along - frame["elo"]) / frame["run"])
                    assert y0 / 256 - 1e-6 <= v.v <= y1 / 256 + 1e-6, (cor.id, end)
            sills += 1
        else:
            assert not any("_doorframe_" in name for name in strip), (cor.id, end, strip)
    assert sills >= 4


def _picture_stretch(mb, face):
    """How far a level face's picture is drawn out: the larger of its two scales, picture
    against plan, over the smaller (1 is square); 1 for a face with no area in plan."""
    a, b, c = (mb.vertices[i] for i in (face.v1, face.v2, face.v3))
    x1, y1, x2, y2 = b.x - a.x, b.y - a.y, c.x - a.x, c.y - a.y
    area = x1 * y2 - x2 * y1
    if abs(area) < 1e-3:
        return 1.0
    ux, uy = ((b.u - a.u) * y2 - (c.u - a.u) * y1) / area, ((c.u - a.u) * x1 - (b.u - a.u) * x2) / area
    vx, vy = ((b.v - a.v) * y2 - (c.v - a.v) * y1) / area, ((c.v - a.v) * x1 - (b.v - a.v) * x2) / area
    total, det = ux * ux + uy * uy + vx * vx + vy * vy, ux * vy - uy * vx
    root = math.sqrt(max(total * total - 4 * det * det, 0.0))
    small, large = math.sqrt(max(total - root, 0.0) / 2), math.sqrt((total + root) / 2)
    return large / small if small > 0 else math.inf


@pytest.mark.parametrize("plan, seed", [(PLAN, 2001), (PLAN, 2003), (BANDED, 2001)])
def test_no_doorway_floor_wears_a_walls_picture(plan, seed):
    """S-494-Req-2: across no doorway, within 8 u of the wall, lies a level face in a wall's
    picture; a threshold is the frame's (``..._doorframe_wall``). Nor is any of those floors'
    pictures drawn out: a threshold that laid its picture on corners the floor beside it shared
    once smeared that floor (step 494 task 2). That was seen in 1 of 24 fresh dungeons; these
    three zones had no drawn-out face then either, so this holds the rule rather than replays
    the fault."""
    spec = _spec(plan, seed)
    mb = build_mesh(spec)
    names = {m.index: m.name for m in mb.materials}
    for cor, end, _room, faces in _doorway_strips(mb, spec, lambda c, e: 8.0):
        walls = {names[p.material] for p in faces
                 if names[p.material].endswith("_wall") and not names[p.material].endswith("_doorframe_wall")}
        assert not walls, (cor.id, end, walls)
        stretched = [round(_picture_stretch(mb, p), 2) for p in faces if _picture_stretch(mb, p) > 1.5]
        assert not stretched, (cor.id, end, stretched)


def _one_faced_edges(mb):
    """Every edge (its two ends rounded to 0.01 u) only one face uses."""
    count = Counter()
    for p in mb.polygons:
        ks = [(round(v.x, 2) + 0.0, round(v.y, 2) + 0.0, round(v.z, 2) + 0.0)
              for v in (mb.vertices[i] for i in (p.v1, p.v2, p.v3))]
        for a, b in zip(ks, ks[1:] + ks[:1]):
            count[tuple(sorted((a, b)))] += 1
    return {k for k, n in count.items() if n == 1}


@pytest.mark.parametrize("seed, corridor", [(242886304, "corr_6"), (242886349, "corr_5"),
                                            (242886391, "corr_2"), (242886438, "corr_2")])
def test_a_sill_opens_no_edge(seed, corridor, monkeypatch):
    """S-301: a sill's cut splits the corridor's walls and ceiling with its floor, and ends on a
    Seam's line when that lies within ``SILL_SNAP`` of its depth, so it leaves no edge with one
    face that the build without sills didn't have (each new one is a piece of an old one: an
    angled run-out's wall foot, apart from the floor before). Temple, 10 rooms, seed 242886303:
    corr_1's Seam stood 0.04 u past the sill's line, and the gate read the floor's edge there
    as an open seam (the batch's first-try regression). Seed 242886304 since step 439 (wings
    claim grown branches): 242886303 lost a sill ending on a Seam's line (its seamed corr_3 and
    corr_7 cut theirs at the full depth, their Seams 16-18 u off); 242886304 is the first seed
    from 242886303 whose seamed corridor (corr_4) has its sill snapped onto the Seam's line.
    Seed 242886307 since S-459 task 7 (short halls keep their links and the way in): 242886304's
    corr_4 lays no sill any more; 242886307 is the first seed from 242886304 (four searched)
    whose seamed corridor (corr_1) has its Seam within ``SILL_SNAP`` of its sill's depth (7.995 u
    from the door) and holds no new one-faced edge. Seed 242886320 since the temple's sacred wing
    (themes.toml): 242886307 lays no sill on a seamed corridor any more; 242886320 is the first
    seed from 242886307 whose seamed corridor (corr_1) has its Seam within ``SILL_SNAP`` of its
    sill's depth (7.46 u from the door) and its sill snapped onto the Seam's line. Seed 242886438
    since S-493 task 5 (242886320's corr_1 floor is rock now, so it lays no sill): the first seed
    from 242886320 whose build adds no one-faced edge and has a sill on a seamed corridor (corr_2).
    It no longer needs the snap (nor do 242886349 and 242886391): all three pass with
    ``SILL_SNAP`` 0. Seed 242886304 is the case that does: unsnapped, its corr_5, corr_6 and
    corr_8 cut at the full depth (8.1 u, 8.03 u on corr_6's Seam) and leave 4 new one-faced edges.

    Seeds 242886349 and 242886391 (S-494 task 2): the sill's line crosses a ceiling's long
    diagonal whose face reaches past the opening's side, so it wasn't cut and each opened 6
    edges; it now takes the cut's corners (``_close_cuts``)."""
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from generators.covered import floor_grids as grids_of
    from generators.geometry import sill_ends

    plan = ZonePlan(name="sweep", zone_type="dungeon", room_count=10, dungeon_theme="temple", layout="graph",
                    rule_set="classic_eq", verticality="moderate").validate()
    spec = plan_to_spec(plan, seed=seed)
    assign_texel_densities(spec)
    cor = next(c for c in spec.corridors if c.id == corridor)
    assert sill_ends(cor, spec, grids_of(spec))
    mb = build_mesh(spec)
    assert any((cor.id, end) in mb.ctx.reveals for end in ("from", "to")), "no frame, so no sill to test"
    on = _one_faced_edges(mb)
    monkeypatch.setattr(MeshBuilder, "_lay_door_sills", lambda self, c, s, start: None)
    off = _one_faced_edges(build_mesh(spec))
    old = [tuple(map(tuple, k)) for k in off - on]

    def on_old(edge):
        for p, q in old:
            d = [q[k] - p[k] for k in range(3)]
            length = sum(x * x for x in d)
            for x in edge:
                t = sum((x[k] - p[k]) * d[k] for k in range(3)) / length
                if not -1e-3 <= t <= 1 + 1e-3 or sum((p[k] + t * d[k] - x[k]) ** 2 for k in range(3)) > 4e-4:
                    break
            else:
                return True
        return False

    assert all(on_old(e) for e in on - off)


def test_a_cut_keeps_the_face_whole():
    tri = [(0.0, 0.0, 0.0), (10.0, 0.0, 1.0), (0.0, 10.0, 2.0)]
    assert _split_convex(tri, 0, 20.0) == [tri] and _split_convex(tri, 0, 0.0) == [tri]
    lo, hi = _split_convex(tri, 0, 4.0)
    assert all(p[0] <= 4.0 + 1e-9 for p in lo) and all(p[0] >= 4.0 - 1e-9 for p in hi)
    for p in lo + hi:          # on the face's plane: z = x / 10 + y / 5
        assert abs(p[2] - (p[0] / 10 + p[1] / 5)) < 1e-9


@pytest.mark.slow
@pytest.mark.parametrize("seed", [2001, 2002])
def test_every_dug_breach_into_a_built_room_has_its_band(seed, monkeypatch):
    """S-281 task 2: each breach from a natural-floored intruder into a built host has a
    band on the host's floor at its door, no other room's floor is covered, every covered
    face lies within the band's depth of its door, and the walk gate reads the build as before."""
    from analyzer.traverse import report_with_props, shell_report

    spec = _spec(BANDED, seed)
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
            assert depth <= BAND_TILES[1] * tile + 1e-3 and max(c0 - along, along - c1) <= 2 * tile + 1e-3
    assert seen == want

    def verdict(mesh):
        rep = report_with_props(shell_report(mesh.to_ter("t"), spec, check_corridors=True), spec, [])
        return (rep.reachable_rooms, [(r.room_id, r.reachable) for r in rep.rooms],
                [(c.corridor_id, c.connected, c.reason) for c in rep.corridors],
                [(o.room_id, o.ok, o.reason) for o in rep.outlines])

    assert verdict(mb) == verdict(_mesh(spec, False, monkeypatch))


@pytest.mark.parametrize("seed", [2001, 2002])
def test_a_breach_passage_is_the_intruders_all_the_way(seed):
    """S-314 task 1 (the user at 281.1: "if the goblins are intruding, the transition should
    only be at the entryway"): a breach's passage wears its intruder's floor, walls and
    ceiling (its set, in the breach's rough look), never its host's, so the only change of
    floor is the host's band at its entry."""
    spec = _spec(PLAN, seed)
    rooms = {r.id: r for r in spec.rooms}

    def set_of(name):
        return name.replace("_rock_", "_").rsplit("_", 1)[0]

    hosts = breach_hosts(spec)
    assert hosts
    for cid, host in hosts.items():
        cor = next(c for c in spec.corridors if c.id == cid)
        dug = rooms[cor.to_room if host == cor.from_room else cor.from_room]
        for surface in ("floor", "wall", "ceiling"):
            mine = getattr(cor, f"{surface}_material")
            assert set_of(mine) == set_of(getattr(dug, f"{surface}_material")), (cid, surface, mine)
            theirs = set_of(getattr(rooms[host], f"{surface}_material"))
            assert set_of(mine) != theirs or theirs == set_of(getattr(dug, f"{surface}_material")), (cid, surface)
        assert cor.transition is None or not cor.transition.floor_material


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


MINE_TEMPLE = ["mine_delve", "temple"]
WARREN_TEMPLE = [{"purpose": "warren", "race": "goblin"}, {"purpose": "temple", "race": "human"}]
#: The abandoned temple's tests read seed 2031 until S-432 (the climax in the deepest room, descents
#: on the main path), whose temple is no longer abandoned. Each now reads the first seed from 2001
#: whose abandoned temple has its case: 2049 a whole cover, its drifts and covered halls (2033's
#: source room has 4 small dirt or clean patches); 2060 two stair towers (2049's corr_5 is the first,
#: its lightest levels 0.08 against the 0.09 the test reads); 2077 one source room (room_4, room_5
#: at 2031) with a stair tower off it and room_9 three doors away; 2052 a basin (room_9; room_5 at
#: 2031) in a covered floor, with room_6 and room_7 (room_9 and room_11 at 2031) out of its reach.
#: S-456 task 6 (the relationship laid into the graph before placement) moved them again, each to the
#: first seed upward from its own with the case: 2054 a whole cover, its drifts and covered halls,
#: and a basin (room_10, rooms 6 and 7 out of its reach); 2128 two stair towers; 2156 one source
#: room (room_6) with a stair tower off it and room_11 three doors away. The ruined temple's spill
#: reads 2015 for 2009, and its lip 2015's room_8 for 2005's room_3 (most lips from 2006 fail the
#: lip test's height check, at the commit before too).


def _floor_faces(mb, room):
    """The up-facing faces of *room*'s own floor (inside its box, off its Features: a dais
    keeps its laid top)."""
    (x0, y0, z0), (x1, y1, _) = room.bounds
    names = {m.index: m.name for m in mb.materials}
    from generators.geometry import dais_steps, step_plans

    plans = [f.plan for f in room.features]
    plans += [q for f in room.features if f.kind == "dais" and f.steps_side
              for q in step_plans(f, dais_steps(f.height))]
    boxes = [(min(x for x, _ in q), min(y for _, y in q), max(x for x, _ in q), max(y for _, y in q))
             for q in plans]
    for p in mb.polygons:
        vs = [mb.vertices[i] for i in (p.v1, p.v2, p.v3)]
        cx, cy = sum(v.x for v in vs) / 3, sum(v.y for v in vs) / 3
        if any(a <= cx <= c and b <= cy <= d for a, b, c, d in boxes):
            continue
        if not all(z0 - 1.0 <= v.z <= z0 + room.height / 2 for v in vs):   # another storey's
            continue
        if (x0 < cx < x1 and y0 < cy < y1 and mb._faces_up(p)
                and names[p.material] in (room.floor_material,
                                          *(n for n in names.values() if n.startswith(room.floor_material + "_covered_")))):
            yield names[p.material], vs


@pytest.mark.parametrize("plan, relationship, seed", [(MINE_TEMPLE, "sequential", 2005),
                                                      (WARREN_TEMPLE, "intrusion", 2005)])
def test_a_ruined_districts_doors_to_natural_ground_have_a_spill(plan, relationship, seed):
    """S-281 task 3, S-338: each door of a ``ruined`` District's built room whose corridor
    floor is natural there has a spill: a fade of that corridor floor into the room's bare
    floor (its blend named ``<ground>2<floor>``); nothing else is covered, and every corner
    that shows it (its weight above nothing; the weight is per corner) lies in the room within
    its reach of a door."""
    from generators.covered import RUIN, _end_floor, _level, fade_name, ground_of

    spec = _spec(plan, seed, relationship=relationship)
    rooms = {r.id: r for r in spec.rooms}
    cors = {c.id: c for c in spec.corridors}
    want = {(r.id, c.id) for r in spec.rooms if _level(spec, r) == 2 and kind(r.floor_material) == "built"
            for c in spec.corridors if r.id in (c.from_room, c.to_room)
            and kind(_end_floor(c, r.id)) == "natural"}
    covers = floor_covers(spec)
    assert want and {(rid, c.corridor) for rid, cs in covers.items() for c in cs} == want
    for rid, cs in covers.items():
        for c in cs:
            ground = _end_floor(cors[c.corridor], rid)
            assert (c.cause, c.rect, c.second, c.ground) == (RUIN, None, ground, ground_of(ground))
            assert c.material == fade_name(ground, c.floor) and c.material not in spec.materials
    mb = build_mesh(spec)
    names = {m.index: m.name for m in mb.materials}
    blends = {c.material for cs in covers.values() for c in cs}
    seen = set()
    for p in mb.polygons:
        if names[p.material] not in blends:
            continue
        showing = [v for v in (mb.vertices[i] for i in (p.v1, p.v2, p.v3)) if v.sv > 1e-3]
        assert showing, names[p.material]          # a blend face shows its spill somewhere
        for v in showing:                          # and every corner showing it is near its door
            near = []
            for rid, cs in covers.items():
                (x0, y0, _), (x1, y1, _) = rooms[rid].bounds
                for c in cs:
                    side, c0, c1 = c.door
                    along, depth = {"S": (v.x, v.y - y0), "N": (v.x, y1 - v.y),
                                    "W": (v.y, v.x - x0), "E": (v.y, x1 - v.x)}[side]
                    gap = math.hypot(max(c0 - along, along - c1, 0.0), max(depth, 0.0))
                    if c.material == names[p.material] \
                            and x0 - 1e-3 <= v.x <= x1 + 1e-3 and y0 - 1e-3 <= v.y <= y1 + 1e-3 \
                            and gap <= ruin_reach(tile_of(spec, c.floor)) + 1e-3:
                        near.append((rid, c.corridor))
            assert near, (names[p.material], v.x, v.y, v.sv)
            seen.update(near)
    assert seen == want


def _lip_zones(mb, spec):
    """Each lip's footprint (x0, y0, x1, y1), a little grown: its door's span and bevels."""
    from generators.geometry import LIP_BEVEL, LIP_OVER, LIP_TOP

    out = []
    reach = 2 * LIP_BEVEL + LIP_TOP + 0.2
    for r in spec.rooms:
        (x0, y0, _), (x1, y1, _) = r.bounds
        for side, c0, c1 in mb.lip_doors(r, spec):
            lo, hi = c0 - LIP_OVER - LIP_BEVEL - 0.2, c1 + LIP_OVER + LIP_BEVEL + 0.2
            if side in "EW":
                w = x0 if side == "W" else x1
                out.append((r, side, (w - reach, lo, w + reach, hi)))
            else:
                w = y0 if side == "S" else y1
                out.append((r, side, (lo, w - reach, hi, w + reach)))
    return out


@pytest.mark.parametrize("seed", [2005, 2015])      # 2009 until S-456 task 6
def test_a_spill_falls_stark_then_fast_with_no_band(seed):
    """S-343 (the user at 338.2: "there still seems to be some banding ... i would expect the
    transition from dirt to clean floor to be logarithmic where it's stark at first and quickly
    fades"): the mine's spill into the ruined temple falls as an exponential from the door
    (``spill_fall``: whole at it, about a third left a fifth of the reach in, under a tenth
    half way, none at the reach), and the floor's grid is refined where it changes fast, so no
    two neighbouring corners of a faded face (off a lip) differ by more than ``FADE_STEP``
    unless their edge is already as short as the grid goes."""
    import numpy as np
    from generators.covered import SPILL_FALL, spill_fall
    from generators.geometry import FADE_MIN, FADE_STEP

    far = 60.0
    w = spill_fall(np.array([0.0, SPILL_FALL * far, far / 2, far]), far)
    assert w[0] == pytest.approx(1.0) and 0.3 < w[1] < 0.4 and w[2] < 0.1 and w[3] == 0.0
    spec = _spec(MINE_TEMPLE, seed, relationship="sequential")
    mb = build_mesh(spec)
    names = {m.index: m.name for m in mb.materials}
    blends = {c.material for cs in floor_covers(spec).values() for c in cs if c.second}
    zones = [z for _r, _s, z in _lip_zones(mb, spec)]

    def off_lip(v):
        return not any(a <= v.x <= c and b <= v.y <= d for a, b, c, d in zones)

    steps = []
    for p in mb.polygons:
        if names[p.material] not in blends:
            continue
        ids = (p.v1, p.v2, p.v3)
        for a, b in ((ids[0], ids[1]), (ids[1], ids[2]), (ids[2], ids[0])):
            va, vb = mb.vertices[a], mb.vertices[b]
            if off_lip(va) and off_lip(vb) and math.dist((va.x, va.y, va.z), (vb.x, vb.y, vb.z)) >= 2 * FADE_MIN:
                steps.append(abs(va.sv - vb.sv))
    assert steps and max(steps) <= FADE_STEP + 1e-9, max(steps)


def test_a_laid_floor_ends_against_natural_ground_with_a_lip():
    """S-343 (the user at 338.2: "could we just add a slight lip to the floor to indicate where
    the tiled floor ends and the dirt floor begins?"): seed 2005's ruined temple, room_3's door
    to the mine. The room's floor is lifted ``LIP_H`` over the lip's top across the door, its
    bevels no steeper than the walk agent climbs, its top the bare tiles (weight 1); the floor
    stays closed (every lifted edge has a face each side)."""
    import numpy as np
    from generators.geometry import LIP_BEVEL, LIP_H, LIP_TOP

    spec = _spec(MINE_TEMPLE, 2015, relationship="sequential")        # 2005 until S-456 task 6
    mb = build_mesh(spec)
    names = {m.index: m.name for m in mb.materials}
    lips = _lip_zones(mb, spec)
    assert any(r.id == "room_8" for r, _s, _z in lips)
    for r, side, (a, b, c, d) in lips:
        assert kind(r.floor_material) == "built"
        faces = [p for p in mb.polygons if mb._faces_up(p)
                 and any(a <= mb.vertices[i].x <= c and b <= mb.vertices[i].y <= d for i in (p.v1, p.v2, p.v3))
                 and names[p.material].endswith(r.floor_material)]
        (x0, y0, _), (x1, y1, _) = r.bounds
        wall, axis = {"W": (x0, 0), "E": (x1, 0), "S": (y0, 1), "N": (y1, 1)}[side]
        lo, hi = (b, d) if axis == 0 else (a, c)            # the zone's span along the wall

        def on_top(v):
            depth = abs((v.x, v.y)[axis] - wall)
            return (LIP_BEVEL + 1e-3 < depth < LIP_BEVEL + LIP_TOP - 1e-3
                    and lo + LIP_BEVEL + 0.3 < (v.y, v.x)[axis] < hi - LIP_BEVEL - 0.3)

        top = [mb.vertices[i] for p in faces for i in (p.v1, p.v2, p.v3) if on_top(mb.vertices[i])]
        assert top and all(abs(v.z - r.floor_z - LIP_H) < 0.1 for v in top), r.id
        assert all(v.su == pytest.approx(1.0) for v in top
                   for p in faces if names[p.material] != r.floor_material), r.id
        for p in faces:
            vs = [np.array([mb.vertices[i].x, mb.vertices[i].y, mb.vertices[i].z]) for i in (p.v1, p.v2, p.v3)]
            n = np.cross(vs[1] - vs[0], vs[2] - vs[0])
            assert n[2] / np.linalg.norm(n) >= math.cos(math.radians(40)), r.id      # walkable
        # Closed: every edge of the room's floor over half the lip's height has a face each
        # side. Counted over the room's whole floor, so an edge reads open only where it is
        # (counted over the faces by the lip alone, their outer edges read open, and a relief
        # floor stands over half the lip's height by itself: S-387, room_3's 0.2-0.5 u). The
        # floor's edge along the room's wall is open by design (the wall meets it): those edges
        # are left out, each shown to lie on the room's outline.
        floor = [p for p in mb.polygons if mb._faces_up(p) and names[p.material].endswith(r.floor_material)
                 and all(x0 - 1e-3 <= mb.vertices[i].x <= x1 + 1e-3 and y0 - 1e-3 <= mb.vertices[i].y <= y1 + 1e-3
                         and r.floor_z - 1.0 <= mb.vertices[i].z <= r.floor_z + r.height / 2
                         for i in (p.v1, p.v2, p.v3))]
        edges = Counter()
        for p in floor:
            for i, j in ((p.v1, p.v2), (p.v2, p.v3), (p.v3, p.v1)):
                vi, vj = mb.vertices[i], mb.vertices[j]
                edges[frozenset({(round(vi.x, 3), round(vi.y, 3), round(vi.z, 3)),
                                 (round(vj.x, 3), round(vj.y, 3), round(vj.z, 3))})] += 1
        o = r.outline
        # Each wall of the room's outline, with its floor's rise at each end.
        walls = ([(o.verts[k], o.verts[m], o.lift_at(k), o.lift_at(m))
                  for loop in o.wall_loops() for k, m in zip(loop, loop[1:] + loop[:1])]
                 if o is not None else [((x0, y0), (x1, y0), 0.0, 0.0), ((x1, y0), (x1, y1), 0.0, 0.0),
                                        ((x1, y1), (x0, y1), 0.0, 0.0), ((x0, y1), (x0, y0), 0.0, 0.0)])

        def on_wall(q):
            """The floor's rise where *q* lies on one of the walls, else None."""
            for (ax, ay), (bx, by), la, lb in walls:
                dx, dy = bx - ax, by - ay
                t = max(0.0, min(1.0, ((q[0] - ax) * dx + (q[1] - ay) * dy) / (dx * dx + dy * dy)))
                if math.hypot(ax + t * dx - q[0], ay + t * dy - q[1]) < 2e-3:
                    return la + t * (lb - la)
            return None
        from generators.room_layouts import _steps_run

        def on_feature_top(q):
            """Does *q* lie on a raised Feature's own walking surface (a dais's laid top or one
            of its steps' treads), whose edges meet the dais's and the steps' sides, not the
            floor?"""
            for f in r.features:
                if f.height <= 0:
                    continue
                xs, ys = [p[0] for p in f.plan], [p[1] for p in f.plan]
                run = _steps_run(f.height) if f.kind == "dais" else 0.0
                s = f.steps_side or ""
                lo_x, hi_x = min(xs) - (run if s == "W" else 0.0), max(xs) + (run if s == "E" else 0.0)
                lo_y, hi_y = min(ys) - (run if s == "S" else 0.0), max(ys) + (run if s == "N" else 0.0)
                if (lo_x - 1e-3 <= q[0] <= hi_x + 1e-3 and lo_y - 1e-3 <= q[1] <= hi_y + 1e-3
                        and q[2] <= r.floor_z + f.height + 0.05):
                    return True
            return False
        opened = [tuple(e) for e, k in edges.items() if k == 1 and any(q[2] > r.floor_z + LIP_H / 2 for q in e)
                  and not all(on_feature_top(q) for q in e)]
        lifted = [e for e in opened if any(on_wall(q) is None for q in e)]
        assert not lifted, (r.id, lifted[:3])                                         # closed
        # What is left out is the floor's own edge at the wall: at the relief's height there,
        # nothing the lip raised.
        at_wall = [q for e in opened for q in e if abs(q[2] - r.floor_z - on_wall(q)) > 0.01]
        assert not at_wall, (r.id, at_wall[:3])


def _picture_jumps(mb, faces):
    """The corners where *faces* (up-facing) beside one another show different pictures: at a
    corner a blend face shows its two by the corner's weight (su), a plain face its own. Corners
    are matched by position, as the faces may hold their own copies."""
    from core.ter import PROP_DIFFUSE, PROP_DIFFUSE1

    pics = {}
    for m in mb.materials:
        p = {q.name: q.value_s for q in m.properties}
        pics[m.index] = (p.get(PROP_DIFFUSE), p.get(PROP_DIFFUSE1))
    at = {}
    for p in faces:
        a, b = pics[p.material]
        for i in (p.v1, p.v2, p.v3):
            v = mb.vertices[i]
            show = {a: 1.0} if b is None else {a: v.su, b: 1.0 - v.su}
            at.setdefault((round(v.x, 3), round(v.y, 3), round(v.z, 2)), []).append(show)
    jumps = []
    for key, shows in at.items():
        for s in shows[1:]:
            if sum(abs(s.get(t, 0) - shows[0].get(t, 0)) for t in set(s) | set(shows[0])) / 2 > 0.05:
                jumps.append(key)
                break
    return jumps


@pytest.mark.parametrize("seed", [2005, 2015])      # 2009 until S-456 task 6
def test_a_ruins_spill_fades_from_its_door_with_no_line(seed):
    """S-338 (the user at 319: "still see a sharp line where texture breaks"): the mine and
    the ruined temple, seeds 2005 and 2009. At each ruin door the room's floor shows the
    corridor's own ground whole across the opening, so the corridor's floor runs on into the
    room; from there it thins to bare tiles by the reach, heavier nearer the door (each third
    of the reach less than the one nearer) and ragged (corners at one distance differ); no two
    floor faces show different pictures where they meet; the ``.ter`` carries the weights
    (version 3, stock's blend shader, the floor's and the ground's pictures)."""
    import numpy as np
    from core.ter import PROP_DIFFUSE, PROP_DIFFUSE1, SHADER_BLEND, TerFile
    from generators.covered import fade_distance, spill_fall

    spec = _spec(MINE_TEMPLE, seed, relationship="sequential")
    rooms = {r.id: r for r in spec.rooms}
    mb = build_mesh(spec)
    names = {m.index: m.name for m in mb.materials}
    doors = [(rid, c) for rid, cs in floor_covers(spec).items() for c in cs]
    assert doors
    for rid, c in doors:
        room = rooms[rid]
        (x0, y0, z0), (x1, y1, _) = room.bounds
        far = ruin_reach(tile_of(spec, c.floor))
        faces = [p for p in mb.polygons if mb._faces_up(p) and names[p.material] in (c.floor, c.material)
                 and all(abs(mb.vertices[i].z - z0) < 1.0 and x0 - 1e-3 <= mb.vertices[i].x <= x1 + 1e-3
                         and y0 - 1e-3 <= mb.vertices[i].y <= y1 + 1e-3 for i in (p.v1, p.v2, p.v3))]
        assert not _picture_jumps(mb, faces), (seed, rid)
        corners = {}
        for p in faces:
            for i in (p.v1, p.v2, p.v3):
                v = mb.vertices[i]
                show = 1.0 - v.su if names[p.material] == c.material else 0.0
                corners[(round(v.x, 3), round(v.y, 3))] = show
        pts = np.array(list(corners))
        show = np.array(list(corners.values()))
        d = fade_distance(c, pts[:, 0], pts[:, 1], room)
        side, c0, c1 = c.door
        along = pts[:, 0] if side in "SN" else pts[:, 1]
        at_door = (d < 1e-3) & (along > c0 + 1e-3) & (along < c1 - 1e-3)
        assert at_door.any() and (show[at_door] > 0.99).all(), (seed, rid)
        assert (show[d >= far] < 1e-3).all(), (seed, rid)
        thirds = [show[(d >= far * k / 3) & (d < far * (k + 1) / 3)].mean() for k in range(3)]
        assert thirds[0] > thirds[1] > thirds[2], (seed, rid, thirds)
        # ragged, not a ring: where the fall is half way (S-343: near the door, it falls fast)
        half = spill_fall(d, far)
        middle = show[(half > 0.35) & (half < 0.65)]
        assert middle.size and middle.std() > 0.05, (seed, rid)
    ter = TerFile.from_bytes(mb.to_ter("t").to_bytes())
    blend = next(m for m in ter.materials if m.name == doors[0][1].material)
    props = {q.name: q.value_s for q in blend.properties}
    assert ter.version >= 3 and blend.shader == SHADER_BLEND
    assert (props[PROP_DIFFUSE], props[PROP_DIFFUSE1]) == (spec.materials[doors[0][1].floor].texture,
                                                           spec.materials[doors[0][1].second].texture)
    su = ter.column("su")
    assert ((su > 1e-3) & (su < 1 - 1e-3)).any()


def test_an_abandoned_district_beside_a_natural_one_may_wear_the_cover_whole(monkeypatch):
    """S-281 task 3, S-338 (the user at 316: "all the texture is the same and it is missing any
    dirt in temple"): seed 2049's ``abandoned`` temple (beside the mine) drew its whole floor
    covered: every built-floored room of it wears drifts of dirt, its bare floor faded into its
    dirt-over-tiles picture (the heavier cover); each room shows bare and dirty floor both (S-343:
    nearly clean somewhere, dirty somewhere; S-356: more dirt than tile only near a source, the
    drifts at ``SOURCE_LOW`` past it), the rooms in different shares of the drifts (not one
    picture everywhere), every corner's weight the drift field's there, and no two floor faces show different pictures where they meet. With the
    draw at 0 nothing is covered, and seed 2001's abandoned temple drew none."""
    import numpy as np
    import generators.covered as cov
    from generators.covered import ABANDONED, SOURCE_LOW, fade_amount, fade_name, ruin_reach, source_distance
    from generators.textures.library import BAND_COVER, cover_share, covered_name

    spec = _spec(MINE_TEMPLE, 2054, relationship="sequential")        # 2049 until S-456 task 6
    rooms = {r.id: r for r in spec.rooms}
    temple = next(d for d in spec.districts if d.palette == "temple_abandoned")
    built = {i for i in temple.room_ids if kind(rooms[i].floor_material) == "built"}
    covers = floor_covers(spec)
    assert built and set(covers) == built
    for cs in covers.values():
        (c,) = cs
        assert (c.cause, c.rect, c.ground, c.second) == (ABANDONED, None, "dirt", covered_name(c.floor, "dirt"))
        assert c.material == fade_name(c.second, c.floor) and cover_share(c.second) == BAND_COVER
    mb = build_mesh(spec)
    names = {m.index: m.name for m in mb.materials}
    shares = []
    for rid in built:
        c = covers[rid][0]
        faces = [p for p in mb.polygons if mb._faces_up(p) and names[p.material] in (c.floor, c.material)
                 and all(abs(mb.vertices[i].z - rooms[rid].floor_z) < 1.0 for i in (p.v1, p.v2, p.v3))]
        # S-343: a small room its walked lines cross wears a little dirt nearly everywhere, so
        # "bare and dirty both" is read on the corners' weights: nearly clean somewhere, more
        # dirt than tile somewhere.
        own = {n for n, _ in _floor_faces(mb, rooms[rid])}
        assert c.material in own and own <= {c.floor, c.material}, rid
        seen = [0.0 if n == c.floor else 1.0 - v.su for n, vs_ in _floor_faces(mb, rooms[rid]) for v in vs_]
        sourced = source_distance(spec, *zip(*[(v.x, v.y) for _n, vs_ in _floor_faces(mb, rooms[rid])
                                               for v in vs_]), rooms[rid]).min() < ruin_reach(tile_of(spec, c.floor))
        assert min(seen) < 0.05 and (max(seen) > 0.5 if sourced else 0.1 < max(seen) <= SOURCE_LOW + 1e-6), (
            rid, min(seen), max(seen))
        assert not _picture_jumps(mb, faces), rid
        (x0, y0, _), (x1, y1, _) = rooms[rid].bounds
        vs = [mb.vertices[i] for p in faces if names[p.material] == c.material for i in (p.v1, p.v2, p.v3)]
        vs = [v for v in vs if x0 - 1e-3 <= v.x <= x1 + 1e-3 and y0 - 1e-3 <= v.y <= y1 + 1e-3   # its own,
              and v.z < rooms[rid].floor_z + 0.2]                       # off a lip's bare top (S-343)
        want = fade_amount(spec, c, np.array([v.x for v in vs]), np.array([v.y for v in vs]), rooms[rid])
        assert vs and np.allclose([1.0 - v.su for v in vs], want, atol=1e-6), rid
        X, Y = np.meshgrid(np.arange(x0 + 1, x1, 2.0), np.arange(y0 + 1, y1, 2.0))
        shares.append((fade_amount(spec, c, X.ravel(), Y.ravel(), rooms[rid]) > SOURCE_LOW / 2).mean())
    assert min(shares) > 0.05 and max(shares) < 0.95 and max(shares) - min(shares) > 0.2, shares
    assert all(n.startswith("temple_abandoned_floor") for n, _ in _covered_faces(mb))
    monkeypatch.setattr(cov, "ABANDONED_COVER", 0.0)
    assert floor_covers(spec) == {}
    monkeypatch.undo()
    assert floor_covers(_spec(MINE_TEMPLE, 2001, relationship="sequential")) == {}


def test_drifts_lie_where_dirt_gathers():
    """S-343 (the user at 338.1: "the dirt looks patchy at time"): seed 2049's abandoned
    temple. Each room's drifts lie by cause: heavier along its walked lines between doors and
    against its walls than in its open middle; their edges are a few soft lobes (no dirt or
    clean patch under 64 u² on a 1 u raster, more than two in a room, read at half the drifts'
    weight, ``SOURCE_LOW``, S-356); and at a door the room's field is the hall's, so the drifts
    run on across it."""
    import numpy as np
    from scipy import ndimage
    from generators.covered import (SOURCE_LOW, WALK_REACH, WALL_REACH, abandoned_covers, drift_cause, fade_amount,
                                    walk_lines)

    spec = _spec(MINE_TEMPLE, 2054, relationship="sequential")        # 2049 until S-456 task 6
    rooms = {r.id: r for r in spec.rooms}
    whole = abandoned_covers(spec)
    assert whole
    for rid, (c,) in whole.items():
        room = rooms[rid]
        (x0, y0, _), (x1, y1, _) = room.bounds
        X, Y = np.meshgrid(np.arange(x0 + 0.5, x1, 1.0), np.arange(y0 + 0.5, y1, 1.0))
        cause, _lobe = drift_cause(spec, X, Y, room)
        edge = np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Y - y0, y1 - Y))
        lines = walk_lines(spec, room)
        assert lines, rid
        gap = np.full(X.shape, np.inf)                 # how far from the nearest walked line
        for (ax, ay), (bx, by), ha, hb in lines:
            t = np.clip(((X - ax) * (bx - ax) + (Y - ay) * (by - ay)) / max((bx - ax) ** 2 + (by - ay) ** 2, 1e-9), 0, 1)
            gap = np.minimum(gap, np.hypot(X - ax - t * (bx - ax), Y - ay - t * (by - ay)))
        on_line = gap < 2.0
        open_ = (edge > 3 * WALL_REACH) & (gap > 3 * WALK_REACH)
        if open_.any():
            assert cause[on_line & (edge > 3 * WALL_REACH)].mean() > cause[open_].mean() + 0.2, rid
            assert cause[edge < 2].mean() > cause[open_].mean() + 0.2, rid
        dirt = fade_amount(spec, c, X, Y, room) > SOURCE_LOW / 2
        small = 0
        for mask in (dirt, ~dirt):
            lab, n = ndimage.label(mask)
            small += int((np.asarray(ndimage.sum(mask, lab, range(1, n + 1))) < 64).sum()) if n else 0
        assert small <= 2, (rid, small)
        for (ax, ay), _b, ha, _hb in lines:
            if ha > 0:
                assert np.isclose(drift_cause(spec, ax, ay, room)[0], drift_cause(spec, ax, ay)[0]), rid


def test_every_level_of_a_covered_stair_has_its_dirt():
    """S-343 (the user at 338.1: "There is partial dirt in stair towers , only on one level"):
    seed 2060's abandoned temple has two stair towers; every level of each (every landing and
    flight, read in 4 u bands of height) wears dirt, the same field down the tower, none bare; at
    the drifts' low weight away from a source (S-356, ``SOURCE_LOW``). Seed 2101 since S-456 (the
    District cut keeps its loops): seed 2060's abandoned temple keeps one stair tower; 2101 is the
    first from it with two."""
    import numpy as np
    from generators import geometry as geo
    from generators.covered import SOURCE_LOW, hall_covers

    spec = _spec(MINE_TEMPLE, 2128, relationship="sequential")        # 2060 until S-456, 2101 until its task 6
    halls = hall_covers(spec)
    towers = [c for c in spec.corridors if c.id in halls and c.steps]
    assert len(towers) == 2
    spans = {}
    real = geo.MeshBuilder.add_corridor

    def spy(self, cor, spec_):
        a = len(self.polygons)
        real(self, cor, spec_)
        spans[cor.id] = (a, len(self.polygons))

    mp = pytest.MonkeyPatch()
    mp.setattr(geo.MeshBuilder, "add_corridor", spy)
    try:
        mb = build_mesh(spec)
    finally:
        mp.undo()
    names = {m.index: m.name for m in mb.materials}
    for cor in towers:
        cover = halls[cor.id]
        a, b = spans[cor.id]
        levels = {}
        for p in mb.polygons[a:b]:
            if not mb._faces_up(p) or names[p.material] not in (cover.floor, cover.material):
                continue
            vs = [mb.vertices[i] for i in (p.v1, p.v2, p.v3)]
            w = np.mean([v.sv for v in vs]) if names[p.material] == cover.material else 0.0
            levels.setdefault(round(np.mean([v.z for v in vs]) / 4), []).append(w)
        assert len(levels) > 10, cor.id
        assert min(np.mean(ws) for ws in levels.values()) > 0.3 * SOURCE_LOW, (cor.id, sorted(
            (k, round(float(np.mean(ws)), 2)) for k, ws in levels.items()))


def test_an_abandoned_floors_dirt_is_heaviest_at_its_source():
    """S-356 (the user at 343.1: "we need to blend so that the highest intensity is near sources
    of dirt, which would be unfinished caves, and then rapidly fade to significantly lower levels
    like a logarithmic curve"): seed 2077's abandoned temple takes its dirt from one source, room_4's
    door to the mine. Walked from it, the dirt is near whole at the door, down by half within
    16 u, and at most ``SOURCE_LOW`` (the drifts' low weight) past a ruin's reach; room_9, three
    doors away, is no longer evenly dark. The walked distance runs on through the doors and down
    a stair tower's flights (each lower flight farther), the same at a door from both sides."""
    import numpy as np
    from generators.covered import (SOURCE_LOW, abandoned_covers, fade_amount, hall_covers, ruin_reach, source_distance,
                                    source_doors)

    spec = _spec(MINE_TEMPLE, 2156, relationship="sequential")        # 2077 until S-456 task 6
    rooms = {r.id: r for r in spec.rooms}
    whole = abandoned_covers(spec)
    doors = source_doors(spec)
    assert [rid for (rid, cid), ds in doors.items() if rid and min(d for *_x, d, _z in ds) == 0] == ["room_6"]
    w, d = [], []
    for rid, (c,) in whole.items():
        (x0, y0, _), (x1, y1, _) = rooms[rid].bounds
        X, Y = np.meshgrid(np.arange(x0 + 0.5, x1, 1.0), np.arange(y0 + 0.5, y1, 1.0))
        w.append(fade_amount(spec, c, X, Y, rooms[rid]).ravel())
        d.append(source_distance(spec, X, Y, rooms[rid]).ravel())
        if rid == "room_11":
            assert w[-1].mean() < 0.25 and w[-1].max() <= SOURCE_LOW + 1e-9, w[-1].mean()
    w, d = np.concatenate(w), np.concatenate(d)
    reach = ruin_reach(tile_of(spec, next(iter(whole.values()))[0].floor))
    at = w[d < 4].mean()
    assert at > 0.75, at
    assert w[(d >= 12) & (d < 16)].mean() < at / 2
    assert w[d > reach].max() <= SOURCE_LOW + 1e-9
    # Down a stair tower from the source room: each lower level farther, its dirt no heavier.
    halls = hall_covers(spec, whole)
    tower = next(c for c in spec.corridors if c.id in halls and c.steps and "room_6" in (c.from_room, c.to_room))
    (a, b, top, z), = [e for e in doors[("", tower.id)] if e[2] < 100]
    mid = np.add(a, b) / 2
    zs = z - np.arange(0.0, 40.0, 4.0)
    far = source_distance(spec, np.full(zs.shape, mid[0]), np.full(zs.shape, mid[1]), None, tower.id, zs)
    assert np.isclose(far[0], top) and (np.diff(far) > 0).all(), far
    room = rooms["room_6"]
    assert np.isclose(source_distance(spec, mid[0], mid[1], room), top)


def _source_curve(w, d, reach):
    """S-356's fall, read in its own length (``SOURCE_FALL`` of a ruin's *reach*, so a giant's
    floor falls over a giant's steps): near whole within a quarter of it of the source, under half
    that by one and a half to two of it, under a quarter past four of it."""
    from generators.covered import SOURCE_FALL

    lam = SOURCE_FALL * reach
    at = w[d < lam / 4].mean()
    assert at > 0.75, at
    mid, far = w[(d >= 1.5 * lam) & (d < 2 * lam)], w[d >= 4 * lam]
    assert mid.size and mid.mean() < at / 2, (at, mid.mean())
    assert not far.size or far.mean() < at / 4, (at, far.mean())


@pytest.mark.parametrize("seed, verticality", [(2002, "moderate"), pytest.param(2009, "dramatic", marks=pytest.mark.slow)])
def test_a_breach_onto_giant_tiles_spills_dirt_from_its_hole(seed, verticality, monkeypatch):
    """S-360 (S-360-Req-1, after the user at 343.1: "the highest intensity is near sources of
    dirt"): a goblin breach into the giants' 74.5 u tiles lays no band (S-336, the user at 331:
    "there should be no half giant tile") but a fade of the intruder's ground from the hole, a dirt
    source: heaviest at the hole, falling fast (``SOURCE_FALL``), none past a ruin's reach. Only
    the host's floor wears it, the blend's faces within that reach of the hole, and the walk
    gate reads the build as before."""
    import numpy as np
    from analyzer.traverse import report_with_props, shell_report
    from generators.covered import BREACH, FADE_CELL, fade_amount, fade_distance

    spec = _spec(PLAN, seed, verticality=verticality)
    rooms = {r.id: r for r in spec.rooms}
    covers = floor_covers(spec)
    hosts = breach_hosts(spec)
    fades = [(rid, c) for rid, cs in covers.items() for c in cs if c.cause == BREACH]
    assert hosts and {(rid, c.corridor) for rid, c in fades} == {(h, cid) for cid, h in hosts.items()}
    for rid, c in fades:
        room = rooms[rid]
        assert c.second and c.rect is None and c.ground in ("dirt", "rubble")
        assert not [k for k in covers[rid] if not k.second]                       # no band
        (x0, y0, _), (x1, y1, _) = room.bounds
        X, Y = np.meshgrid(np.arange(x0 + 0.5, x1, 1.0), np.arange(y0 + 0.5, y1, 1.0))
        w, d = fade_amount(spec, c, X, Y, room).ravel(), fade_distance(c, X, Y, room).ravel()
        _source_curve(w, d, ruin_reach(tile_of(spec, c.floor)))
        assert w[d >= ruin_reach(tile_of(spec, c.floor))].max() < 1e-9
    mb = _mesh(spec)
    names = {m.index: m.name for m in mb.materials}
    blend = {c.material for _r, c in fades}
    for p in mb.polygons:
        if names[p.material] in blend:
            vs = [mb.vertices[i] for i in (p.v1, p.v2, p.v3)]
            cx, cy = sum(v.x for v in vs) / 3, sum(v.y for v in vs) / 3
            assert min(float(fade_distance(c, cx, cy, rooms[rid])) for rid, c in fades) <= ruin_reach(
                tile_of(spec, fades[0][1].floor)) + FADE_CELL

    def verdict(mesh):
        rep = report_with_props(shell_report(mesh.to_ter("t"), spec, check_corridors=True), spec, [])
        return (rep.reachable_rooms, [(r.room_id, r.reachable) for r in rep.rooms],
                [(c.corridor_id, c.connected, c.reason) for c in rep.corridors],
                [(o.room_id, o.ok, o.reason) for o in rep.outlines])

    assert verdict(mb) == verdict(_mesh(spec, False, monkeypatch))


def test_a_dug_basin_in_an_abandoned_floor_is_a_dirt_source(monkeypatch):
    """S-360 (S-360-Req-1: a crack "that opens a built floor onto rock or earth"): seed 2052's
    abandoned temple has a basin in room_9's floor (step 339), laid in its built room (a regular
    outline), so no source: the temple's dirt is S-356's. Read as a dug pit (its room's outline
    rough), it is one, as its door to the mine is: the walked distance is 0 in it and the plain
    distance round it, a door of the room lies no farther than it is from the basin, and the dirt
    falls from its rim as from the door. A room with no source in reach keeps only the drifts at
    ``SOURCE_LOW``."""
    import numpy as np
    import generators.covered as cov
    import generators.semantics as sem
    from generators.covered import (SOURCE_LOW, _polygon_distance, abandoned_covers, fade_amount, floor_sources,
                                    source_distance, source_doors)

    spec = _spec(MINE_TEMPLE, 2054, relationship="sequential")        # 2052 until S-456 task 6
    rooms = {r.id: r for r in spec.rooms}
    assert floor_sources(spec) == {}
    assert [p.form for p in sem.lava_pools(spec) if p.room == "room_10"] == ["basin"]
    cov._INNER.clear(), cov._SOURCES.clear()
    monkeypatch.setattr(sem, "pool_outline", lambda spec, room: "rough" if room.id == "room_10" else "square")
    try:
        inner = floor_sources(spec)
        assert list(inner) == ["room_10"]
        (basin,) = inner["room_10"]
        room = rooms["room_10"]
        (x0, y0, _), (x1, y1, _) = room.bounds
        X, Y = np.meshgrid(np.arange(x0 + 0.5, x1, 1.0), np.arange(y0 + 0.5, y1, 1.0))
        to_basin = _polygon_distance(X, Y, basin)
        d = source_distance(spec, X, Y, room)
        assert (to_basin == 0).any() and (d[to_basin == 0] == 0).all()
        assert (d <= to_basin + 1e-9).all()
        for a, b, dist, _z in source_doors(spec)[("room_10", "")]:
            assert dist <= float(_polygon_distance(*np.add(a, b) / 2, basin)) + 1e-6
        (cover,) = abandoned_covers(spec)["room_10"]
        w = fade_amount(spec, cover, X, Y, room)
        assert w[(to_basin > 0) & (to_basin < 2)].mean() > 0.75
        _source_curve(w.ravel(), d.ravel(), ruin_reach(tile_of(spec, cover.floor)))
        for rid in ("room_6", "room_7"):
            r = rooms[rid]
            (x0, y0, _), (x1, y1, _) = r.bounds
            X, Y = np.meshgrid(np.arange(x0 + 0.5, x1, 1.0), np.arange(y0 + 0.5, y1, 1.0))
            assert fade_amount(spec, abandoned_covers(spec)[rid][0], X, Y, r).max() <= SOURCE_LOW + 1e-9
    finally:
        cov._INNER.clear(), cov._SOURCES.clear()


TOMB_WARREN = [{"purpose": "tomb", "race": "human"}, {"purpose": "warren", "race": "goblin"}]
LAVA_FORTRESS = [{"purpose": "lava_forge", "race": "dwarf"}, {"purpose": "fortress", "race": "giant"}]
ICE_TEMPLE = [{"purpose": "ice_keep", "race": "human"}, {"purpose": "temple", "race": "human"}]


# TOMB_WARREN 2017 for 2009 and LAVA_FORTRESS 2021 for 2003 since S-427 (a drawn dais room is typed
# to a kind with a dais): their galleries were drawn dais rooms, now a ritual chamber and storerooms; 2017 is the first from 2010 with
# a built gallery and a natural one, 2021 the first from 2004 with a built one. LAVA_FORTRESS 2086 for
# 2021 since S-432 (the climax in the deepest room, descents on the main path): 2021 has no built
# gallery with debris now; 2033 is the first from 2001 with one, but its fortress is abandoned, whose
# halls wear the cover outside any room's (S-316), which this test doesn't read; 2086 is the next.
@pytest.mark.parametrize("plan, seed", [(TOMB_WARREN, 2004), (TOMB_WARREN, 2007), (TOMB_WARREN, 2017),
                                        (LAVA_FORTRESS, 2086), (ICE_TEMPLE, 2003)])
def test_a_collapsed_gallery_in_a_built_district_has_rubble_round_its_debris(plan, seed, monkeypatch):
    """S-284 task 1: each ``boulder`` of a built-floored ``collapsed_gallery`` has a rubble
    patch on the tile grid round it; no other room has one (a warren's natural gallery,
    seed 2017's, keeps its rock); every rubble face of a gallery lies in its patches; the
    walk gate reads the build as before."""
    from analyzer.traverse import report_with_props, shell_report
    from generators.covered import COLLAPSE, COLLAPSED, PATCH_REACH

    spec = _spec(plan, seed)
    want = {(r.id, i) for r in spec.rooms if r.semantic_type == COLLAPSED and kind(r.floor_material) == "built"
            for i, f in enumerate(r.features) if f.kind == "boulder"}
    assert want
    covers = floor_covers(spec)
    patches = {rid: [c for c in cs if c.cause == COLLAPSE] for rid, cs in covers.items()}
    patches = {rid: ps for rid, ps in patches.items() if ps}
    assert set(patches) == {rid for rid, _ in want}
    rooms = {r.id: r for r in spec.rooms}
    for rid, ps in patches.items():
        room = rooms[rid]
        (x0, y0, _), (x1, y1, _) = room.bounds
        boulders = [f for f in room.features if f.kind == "boulder"]
        assert len(ps) == len(boulders)
        tile = tile_of(spec, room.floor_material)
        ox, oy = floor_grids(spec)[rid]                      # the floor's grid (S-292)
        for p, f in zip(ps, boulders):
            assert p.ground == "rubble" and p.material == room.floor_material + "_covered_rubble"
            bx = [q[0] for q in f.plan]
            by = [q[1] for q in f.plan]
            a, b, c, d = p.rect
            for edge, inner, wall, o in ((a, min(bx), x0, ox), (b, min(by), y0, oy),
                                         (c, max(bx), x1, ox), (d, max(by), y1, oy)):
                if abs(edge - wall) > 1e-6:          # an edge in the room is a grid line past the reach
                    assert abs((edge - o) / tile - round((edge - o) / tile)) < 1e-6
                    assert abs(edge - inner) >= PATCH_REACH - 1e-6
    if seed == 2017:
        assert any(r.semantic_type == COLLAPSED and kind(r.floor_material) == "natural"
                   and any(f.kind == "boulder" for f in r.features) for r in spec.rooms)
    mb = _mesh(spec)
    for name, vs in _covered_faces(mb):
        cx, cy = sum(v.x for v in vs) / 3, sum(v.y for v in vs) / 3
        # A fade has no rect (its faces are wherever it reaches, its own tests'): since S-389 a
        # link between two races of different sizes is the smaller one's breach into the larger, so
        # LAVA_FORTRESS seed 2003's lava forge (the zone's race) now breaks into the giants' room_2
        # and fades a dirt spill there.
        # A fade's face still lies in the room whose covers hold it.
        def inside(rect):
            return rect[0] - 1e-3 <= cx <= rect[2] + 1e-3 and rect[1] - 1e-3 <= cy <= rect[3] + 1e-3

        def box(rid):
            (bx0, by0, _), (bx1, by1, _) = rooms[rid].bounds
            return (bx0, by0, bx1, by1)

        hits = [c for rid, cs in covers.items() for c in cs if c.material == name
                and inside(box(rid) if c.second else c.rect)]
        assert hits, (name, cx, cy)

    def verdict(mesh):
        rep = report_with_props(shell_report(mesh.to_ter("t"), spec, check_corridors=True), spec, [])
        return (rep.reachable_rooms, [(r.room_id, r.reachable) for r in rep.rooms],
                [(c.corridor_id, c.connected, c.reason) for c in rep.corridors],
                [(o.room_id, o.ok, o.reason) for o in rep.outlines])

    assert verdict(mb) == verdict(_mesh(spec, False, monkeypatch))


@pytest.mark.parametrize("rooms, seed", [(12, s) for s in range(2001, 2011)]
                         + [pytest.param(16, s, marks=pytest.mark.slow) for s in range(2001, 2011)])
def test_a_bands_door_row_is_more_covered_than_the_row_behind(rooms, seed, monkeypatch):
    """S-284 task 2 (step 278's 0.6 / 0.3): raced graph, moderate, 12 and 16 rooms. The door row at
    the wall wears the heavier cover; a two-row band's row behind it (one tile, farther from
    the door) the lighter (a one-row band, S-288, is the door row alone); each floor face of
    the band carries its row's material; the walk gate reads the build as before."""
    from analyzer.traverse import report_with_props, shell_report
    from generators.textures.library import BAND_BACK_COVER, BAND_COVER, cover_share

    spec = _spec(BANDED, seed, rooms)
    rooms = {r.id: r for r in spec.rooms}
    covers = floor_covers(spec)
    bands = {}
    for rid, cs in covers.items():
        for c in cs:
            if c.rect is not None and c.door is not None:
                bands.setdefault((rid, c.corridor, c.door), []).append(c)
    assert bands
    for (rid, _cid, (side, _c0, _c1)), rows in bands.items():
        assert sorted(c.row for c in rows) in ([0], [0, 1]), rows
        door, *back = sorted(rows, key=lambda c: c.row)
        assert cover_share(door.material) == BAND_COVER
        (x0, y0, _), (x1, y1, _) = rooms[rid].bounds
        depth = {"S": lambda r: (r[1] - y0, r[3] - y0), "N": lambda r: (y1 - r[3], y1 - r[1]),
                 "W": lambda r: (r[0] - x0, r[2] - x0), "E": lambda r: (x1 - r[2], x1 - r[0])}[side]
        assert abs(depth(door.rect)[0]) < 1e-6                           # at the wall
        if not back:
            continue
        back, = back
        assert BAND_COVER > cover_share(back.material) == BAND_BACK_COVER
        assert abs(depth(back.rect)[0] - depth(door.rect)[1]) < 1e-6     # right behind it
        assert abs(depth(back.rect)[1] - depth(back.rect)[0] - tile_of(spec, door.floor)) < 1e-6
    mb = _mesh(spec)
    faces = 0
    for name, vs in _covered_faces(mb):
        cx, cy = sum(v.x for v in vs) / 3, sum(v.y for v in vs) / 3
        hits = [c for cs in covers.values() for c in cs if c.rect is not None
                and c.rect[0] - 1e-3 <= cx <= c.rect[2] + 1e-3 and c.rect[1] - 1e-3 <= cy <= c.rect[3] + 1e-3]
        assert hits and (name == hits[0].material or len(hits) > 1), (name, cx, cy)   # one rect: its row's
        faces += 1
    assert {c.material for cs in covers.values() for c in cs if c.rect is not None} <= {
        n for n, _ in _covered_faces(mb)}

    def verdict(mesh):
        rep = report_with_props(shell_report(mesh.to_ter("t"), spec, check_corridors=True), spec, [])
        return (rep.reachable_rooms, [(r.room_id, r.reachable) for r in rep.rooms],
                [(c.corridor_id, c.connected, c.reason) for c in rep.corridors],
                [(o.room_id, o.ok, o.reason) for o in rep.outlines])

    assert verdict(mb) == verdict(_mesh(spec, False, monkeypatch))


# ---------------------------------------------------------------------------
# S-284 task 3: the seam check (step 278's design, follow-up 5)
# ---------------------------------------------------------------------------

#: The seam check itself moved to ``analyzer/floor_seams.py`` (S-291 task 1), so a sweep can
#: report it.


def _graph_spec(controls, seed):
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan

    zp = ZonePlan.from_controls(dict(controls, zone_type="dungeon", room_count=12, verticality="moderate",
                                     layout="graph"), [])
    spec = plan_to_spec(zp, seed=seed, warnings=[])
    assign_texel_densities(spec)
    return spec


SEAM_SETS = {"dungeon": {}, "cave": {"dungeon_theme": "cave"}, "warren": {"rule_set": "warren"}}


@pytest.mark.parametrize("build, seed", [(b, s) for b in SEAM_SETS for s in range(1, 11)]
                         + [pytest.param("raced", s, marks=pytest.mark.slow) for s in range(2001, 2011)])
def test_every_built_to_natural_floor_seam_has_its_cause(build, seed):
    """S-284 task 3 (S-284-Req-1): over dungeon, cave and warren graph seeds 1-10 and raced
    graph seeds 2001-2010 (12 rooms, moderate), every floor seam between a built and a
    natural material is on a door line, on a slope break, or on a covered material at its
    cause; none is anywhere else."""
    spec = _spec(PLAN, seed) if build == "raced" else _graph_spec(SEAM_SETS[build], seed)
    seams = floor_seams(spec, build_mesh(spec))
    assert not [s for s in seams if s[0] == OFF], seams


def test_a_seam_in_a_rooms_middle_fails_the_check():
    """A hand-made seam: the floor faces of a built room's east half (by their middles)
    turned natural, a seam through the room's middle off every door, fails the check; the
    build without it has none."""
    spec = _graph_spec({}, 1)
    mb = build_mesh(spec)
    assert not [s for s in floor_seams(spec, mb) if s[0] == OFF]
    natural = next(m.index for m in mb.materials if not m.name.startswith("liquid_") and kind(m.name) == "natural")
    room = max((r for r in spec.rooms if kind(r.floor_material) == "built"), key=lambda r: r.width * r.depth)
    (x0, y0, z0), (x1, y1, _) = room.bounds
    floor = next(m.index for m in mb.materials if m.name == room.floor_material)
    turned = 0
    for p in mb.polygons:
        vs = [mb.vertices[i] for i in (p.v1, p.v2, p.v3)]
        cx, cy = sum(v.x for v in vs) / 3, sum(v.y for v in vs) / 3
        if (p.material == floor and room.center_x < cx < x1 and y0 < cy < y1
                and all(abs(v.z - z0) < 1.0 for v in vs)):
            p.material = natural
            turned += 1
    assert turned
    off = [s for s in floor_seams(spec, mb) if s[0] == OFF]
    assert any(x0 + 10 < s[2][0] < x1 - 10 and y0 + 10 < s[2][1] < y1 - 10 for s in off), off


def test_a_covered_districts_corridors_and_stairs_wear_its_cover():
    """S-316 (the user at 281.3: "keeping that same style flooring in the corridors and
    stairs"): seed 2049's abandoned temple wears dirt over its whole floor; every corridor and
    stair whose floor at one of its doors is that floor wears the same cover over each laid face
    of it (none bare), runs and stairs alike, and a corridor in rock (the mine's link) keeps
    it. Every seam where a covered hall meets natural ground has its cause."""
    from generators import geometry as geo
    from generators.covered import _end_floor, abandoned_covers, hall_covers

    spec = _spec(MINE_TEMPLE, 2054, relationship="sequential")        # 2049 until S-456 task 6
    whole = abandoned_covers(spec)
    halls = hall_covers(spec)
    rooms = {r.id: r for r in spec.rooms}
    want = {c.id for c in spec.corridors
            if any(rid in whole and mat == rooms[rid].floor_material
                   for rid, mat in ((c.from_room, c.floor_material), (c.to_room, _end_floor(c, c.to_room))))}
    assert want and set(halls) == want
    assert any(c.steps for c in spec.corridors if c.id in halls)                 # a stair among them
    assert all(c.id not in halls for c in spec.corridors
               if kind(c.floor_material) == kind(_end_floor(c, c.to_room)) == "natural")   # rock keeps its rock
    spans = {}
    real = geo.MeshBuilder.add_corridor

    def spy(self, cor, spec_):
        a = len(self.polygons)
        real(self, cor, spec_)
        spans[cor.id] = (a, len(self.polygons))

    import pytest as _pt
    mp = _pt.MonkeyPatch()
    mp.setattr(geo.MeshBuilder, "add_corridor", spy)
    try:
        mb = build_mesh(spec)
    finally:
        mp.undo()
    import numpy as np
    from generators.covered import fade_amount

    names = {m.index: m.name for m in mb.materials}
    drift = {cs[0].material: cs[0] for cs in whole.values()}
    for cid, cover in halls.items():
        a, b = spans[cid]
        ups = [p for p in mb.polygons[a:b] if mb._faces_up(p)]
        up = {names[p.material] for p in ups}
        # S-338: the hall wears its rooms' drifts (the same blend, the same field over the world,
        # so they run on across the door), each corner's weight the field's there.
        assert cover.material in drift and cover.material in up, cid
        vs =[mb.vertices[i] for p in ups if names[p.material] == cover.material for i in (p.v1, p.v2, p.v3)]
        want = fade_amount(spec, cover, np.array([v.x for v in vs]), np.array([v.y for v in vs]), None,
                           np.array([v.z for v in vs]))                 # a hall reads heights (S-356)
        assert np.allclose([1.0 - v.su for v in vs], want, atol=1e-6), cid
    assert not [s for s in floor_seams(spec, mb) if s.kind == OFF]


#: A bay of the test roof, a rib vault (u): its picture repeats every 28 u and holds two a side.
BAY = 14.0


def _roofed(width, depth, ceiling="fortress_ceiling", outlined=False):
    """One room ``width`` by ``depth`` u, built under a ``ceiling`` whose picture repeats
    every 28 u; ``outlined``, an eight-sided Outline that reaches all four of its Box's sides.
    Returns its spec and its built mesh."""
    spec = ZoneSpec(name="roof", zone_type="dungeon", seed=1)
    for name in ("fortress_floor", "fortress_wall", ceiling):
        spec.add_material(name, f"{name}.dds").texel_density = 28.0
    room = RoomSpec(id="r", center_x=3.7, center_y=-5.1, width=width, depth=depth, height=30.0)
    room.floor_material, room.wall_material = "fortress_floor", "fortress_wall"
    room.ceiling_material = ceiling
    if outlined:
        (x0, y0, _), (x1, y1, _) = room.bounds
        cut = 8.0
        verts = [(x0 + cut, y0), (x1 - cut, y0), (x1, y0 + cut), (x1, y1 - cut),
                 (x1 - cut, y1), (x0 + cut, y1), (x0, y1 - cut), (x0, y0 + cut)]
        room.outline = Outline(verts=verts, cells=[list(range(8))], core=(x0 + cut, y0 + cut, x1 - cut, y1 - cut))
    spec.rooms.append(room)
    return spec, build_mesh(spec)


def _roof_origins(spec, mb):
    """The points the roof's UVs map from, ``(x - u / scale, y - v / scale)`` of every corner of
    the down-facing faces of the room's ceiling."""
    index = mb._material_index[spec.rooms[0].ceiling_material]
    scale = mb._uv_scale[index]
    out = []
    for p in mb.polygons:
        if p.material == index and mb._faces_up(Polygon(p.v1, p.v3, p.v2, p.material, p.flags)):
            out += [(v.x - v.u / scale, v.y - v.v / scale)
                    for v in (mb.vertices[i] for i in (p.v1, p.v2, p.v3))]
    assert out
    return out


def _panel_at_walls(spec, origin):
    """Where each of the room's walls falls in the roof's panels: how far into a panel the grid
    from ``origin`` is at the low and the high wall, per axis (0 is a panel's edge)."""
    (x0, y0, _), (x1, y1, _) = spec.rooms[0].bounds
    return [(((lo - o) / BAY) % 1.0, ((hi - o) / BAY) % 1.0)
            for lo, hi, o in ((x0, x1, origin[0]), (y0, y1, origin[1]))]


def _off_an_edge(at):
    return min(at, 1.0 - at)


@pytest.mark.parametrize("outlined", [False, True])
def test_a_roof_of_whole_panels_starts_one_on_each_wall(outlined):
    """An odd number of bays each way, so a grid of whole pictures (two bays) would cut one."""
    spec, mb = _roofed(7 * BAY, 5 * BAY, outlined=outlined)
    origin = roof_grids(spec)["r"]
    for low, high in _panel_at_walls(spec, origin):
        assert _off_an_edge(low) < 0.01 and _off_an_edge(high) < 0.01
    for at in _roof_origins(spec, mb):
        assert at == pytest.approx(origin, abs=0.01)


def test_a_roof_a_little_off_whole_shares_the_difference():
    spec, mb = _roofed(8.03 * BAY, 5.96 * BAY)
    (x_low, x_high), (y_low, y_high) = _panel_at_walls(spec, _roof_origins(spec, mb)[0])
    assert x_low == pytest.approx(1 - 0.015, abs=1e-3) and x_high == pytest.approx(0.015, abs=1e-3)
    assert y_low == pytest.approx(0.02, abs=1e-3) and y_high == pytest.approx(1 - 0.02, abs=1e-3)


def test_a_roof_that_cannot_be_whole_is_cut_the_same_at_both_walls():
    spec, mb = _roofed(11.14 * BAY, 9.5 * BAY)
    for (low, high), cut in zip(_panel_at_walls(spec, _roof_origins(spec, mb)[0]), (0.57, 0.75)):
        assert 1 - low == pytest.approx(cut, abs=0.01) and high == pytest.approx(cut, abs=0.01)


@pytest.mark.parametrize("ceiling", ["cave_ceiling", "city_ceiling", "nothing_painted"])
def test_a_roof_that_is_not_laid_keeps_the_worlds_grid(ceiling):
    """Rock, a city's sky and a material with no recipe."""
    spec, mb = _roofed(11.14 * BAY, 9.5 * BAY, ceiling=ceiling)
    assert roof_grids(spec) == {}
    for at in _roof_origins(spec, mb):
        assert at == pytest.approx((0.0, 0.0), abs=0.01)


def test_a_steep_roof_face_is_set_out_with_the_flat_one_beside_it():
    """Two down-facing faces of the ceiling share an edge, one flat and one at 70 degrees, each
    with its own two corners there as a room's shell makes them: both take the room's grid, so
    the picture runs across the edge."""
    spec, mb = _roofed(11.14 * BAY, 9.5 * BAY)
    room = spec.rooms[0]
    index = mb._material_index[room.ceiling_material]
    scale = mb._uv_scale[index]
    first = len(mb.polygons)

    def face(*points):
        at = len(mb.vertices)
        mb.vertices += [Vertex(x, y, z, u=x * scale, v=y * scale) for x, y, z in points]
        mb.polygons.append(Polygon(at, at + 1, at + 2, index, 0))

    face((0.0, 0.0, 30.0), (0.0, 4.0, 30.0), (4.0, 0.0, 30.0))       # flat
    face((0.0, 0.0, 30.0), (4.0, 0.0, 30.0), (0.0, -1.0, 27.25))     # 70 degrees
    mb._lay_roof_grid(room, spec, first)
    flat, steep = [{(v.x, v.y, v.z): (v.u, v.v) for v in (mb.vertices[i] for i in (p.v1, p.v2, p.v3))}
                   for p in mb.polygons[first:]]
    for end in [(0.0, 0.0, 30.0), (4.0, 0.0, 30.0)]:
        assert steep[end] == pytest.approx(flat[end]), end
