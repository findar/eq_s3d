"""Covered floors (S-281): a built floor takes a covered material (its picture with natural
ground drawn over it) where a cause put the ground there, laid in whole tiles on the floor's
texture grid, with hard seams (step 278's design; ``generators/covered.py``)."""

import pytest

from generators.builder import assign_texel_densities, surface_of
from generators.covered import (BAND_DEPTH, BAND_RANGE, BAND_TILES, ROW_TILES, band_rect, band_rows, breach_covers,
                                floor_covers, tile_of)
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
    """On the tile grid: from the wall to the grid line nearest ``BAND_DEPTH``, and half a tile
    to a tile and a half past each end of the door. Small tiles (S-284): two rows, a tile and
    a half to two and a half tiles in and within ``BAND_RANGE``, the door row from the wall
    half a tile to a tile and a half deep and one whole tile behind it. Large tiles (S-288),
    where two rows would end outside ``BAND_RANGE``: the door row alone, at least half a tile
    deep, to the grid line nearest ``BAND_DEPTH``."""
    for room in (RoomSpec(id="r", center_x=100.0, center_y=100.0, width=200.0, depth=200.0),
                 RoomSpec(id="r", center_x=107.3, center_y=93.9, width=203.0, depth=187.0)):
        (x0, y0, _), (x1, y1, _) = room.bounds
        for tile in (14.1, 28.1, 100.0):
            for side in "SNWE":
                rect = band_rect(room, side, 90.0, 110.0, tile)
                lo, hi = (rect[0], rect[2]) if side in "SN" else (rect[1], rect[3])
                deep = {"S": rect[3] - y0, "N": y1 - rect[1], "W": rect[2] - x0, "E": x1 - rect[0]}[side]
                assert tile / 2 - 1e-6 <= 90.0 - lo <= 1.5 * tile + 1e-6
                assert tile / 2 - 1e-6 <= hi - 110.0 <= 1.5 * tile + 1e-6
                inner = {"S": rect[3], "N": rect[1], "W": rect[2], "E": rect[0]}[side]
                assert abs(inner / tile - round(inner / tile)) < 1e-6          # a grid line
                ends = (x0, x1) if side in "SN" else (y0, y1)
                for end in (lo, hi):                                           # a grid line or the room's end
                    assert abs(end / tile - round(end / tile)) < 1e-6 or end in ends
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
                    assert ROW_TILES[0] * tile - 1e-6 <= deep <= ROW_TILES[1] * tile + 1e-6
                    assert deep - tile < max(ROW_TILES[0] * tile, BAND_DEPTH)          # the first line past 29 at most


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
    least half a tile in: within half a tile of it (the tile grid is the world's, so 15-43 u
    on 28.1 u tiles)."""
    from generators.textures.library import BAND_COVER, cover_share

    n = 0
    for seed in range(2001, 2011):
        for rid, door, rows, deep, tile in _band_depths(_spec(PLAN, seed, rooms)):
            n += 1
            assert cover_share(rows[0].material) == BAND_COVER, (seed, rid, door)
            if len(rows) == 2:
                assert BAND_RANGE[0] - 1e-6 <= deep <= BAND_RANGE[1] + 1e-6, (seed, rid, door, deep)
            else:
                assert len(rows) == 1, (seed, rid, door, rows)
                # two rows could miss BAND_RANGE: its overlap with BAND_TILES is under a tile
                lo, hi = max(BAND_RANGE[0], BAND_TILES[0] * tile), min(BAND_RANGE[1], BAND_TILES[1] * tile)
                assert hi - lo < tile, (seed, rid, door, tile)
                assert ROW_TILES[0] * tile - 1e-6 <= deep <= ROW_TILES[1] * tile + 1e-6, (seed, rid, door, deep)
                if tile <= BAND_DEPTH:
                    assert abs(deep - BAND_DEPTH) <= tile / 2 + 1e-6, (seed, rid, door, deep)
    assert n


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
    face lies within the band's depth of its door, and the walk gate reads the build as before."""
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
            assert depth <= BAND_TILES[1] * tile + 1e-3 and max(c0 - along, along - c1) <= 2 * tile + 1e-3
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


MINE_TEMPLE = ["mine_delve", "temple"]
WARREN_TEMPLE = [{"purpose": "warren", "race": "goblin"}, {"purpose": "temple", "race": "human"}]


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
def test_a_ruined_districts_doors_to_natural_ground_have_rubble_bands(plan, relationship, seed):
    """S-281 task 3: each door of a ``ruined`` District's built room whose corridor floor is
    natural there has a rubble band within the band's depth of it; nothing else is covered."""
    from generators.covered import RUIN, _end_floor, _level

    spec = _spec(plan, seed, relationship=relationship)
    rooms = {r.id: r for r in spec.rooms}
    want = {(r.id, c.id) for r in spec.rooms if _level(spec, r) == 2 and kind(r.floor_material) == "built"
            for c in spec.corridors if r.id in (c.from_room, c.to_room)
            and kind(_end_floor(c, r.id)) == "natural"}
    covers = floor_covers(spec)
    assert want and {(rid, c.corridor) for rid, cs in covers.items() for c in cs} == want
    assert all(c.cause == RUIN and c.ground == "rubble"
               and c.material.endswith("_floor_covered_rubble" + ("_thin" if c.row else ""))
               for cs in covers.values() for c in cs)
    mb = build_mesh(spec)
    seen = set()
    for name, vs in _covered_faces(mb):
        cx, cy = sum(v.x for v in vs) / 3, sum(v.y for v in vs) / 3
        hit = [(rid, c) for rid, cs in covers.items() for c in cs if c.material == name
               and c.rect[0] - 1e-3 <= cx <= c.rect[2] + 1e-3 and c.rect[1] - 1e-3 <= cy <= c.rect[3] + 1e-3]
        assert hit
        rid, c = hit[0]
        seen.add((rid, c.corridor))
        side, c0, c1 = c.door
        tile = tile_of(spec, c.floor)
        (x0, y0, _), (x1, y1, _) = rooms[rid].bounds
        for v in vs:
            along, depth = {"S": (v.x, v.y - y0), "N": (v.x, y1 - v.y),
                            "W": (v.y, v.x - x0), "E": (v.y, x1 - v.x)}[side]
            assert depth <= BAND_TILES[1] * tile + 1e-3 and max(c0 - along, along - c1) <= 2 * tile + 1e-3
    assert seen == want


def test_an_abandoned_district_beside_a_natural_one_may_wear_the_cover_whole(monkeypatch):
    """S-281 task 3: seed 2031's ``abandoned`` temple (beside the mine) drew its whole floor
    covered: every built-floored room of it, each floor face, at a quarter cover; with the
    draw at 0 nothing is covered, and seed 2001's abandoned temple drew none."""
    import generators.covered as cov
    from generators.textures.library import WHOLE_COVER, cover_share

    spec = _spec(MINE_TEMPLE, 2031, relationship="sequential")
    rooms = {r.id: r for r in spec.rooms}
    temple = next(d for d in spec.districts if d.palette == "temple_abandoned")
    built = {i for i in temple.room_ids if kind(rooms[i].floor_material) == "built"}
    covers = floor_covers(spec)
    assert built and set(covers) == built
    assert all(len(cs) == 1 and cs[0].rect is None and cs[0].ground == "dirt"
               and cover_share(cs[0].material) == WHOLE_COVER for cs in covers.values())
    mb = build_mesh(spec)
    for rid in built:
        faces = list(_floor_faces(mb, rooms[rid]))
        assert faces and all(n == covers[rid][0].material for n, _ in faces), rid
    assert all(n.startswith("temple_abandoned_floor") for n, _ in _covered_faces(mb))
    monkeypatch.setattr(cov, "ABANDONED_COVER", 0.0)
    assert floor_covers(spec) == {}
    monkeypatch.undo()
    assert floor_covers(_spec(MINE_TEMPLE, 2001, relationship="sequential")) == {}


TOMB_WARREN = [{"purpose": "tomb", "race": "human"}, {"purpose": "warren", "race": "goblin"}]
LAVA_FORTRESS = [{"purpose": "lava_forge", "race": "dwarf"}, {"purpose": "fortress", "race": "giant"}]
ICE_TEMPLE = [{"purpose": "ice_keep", "race": "human"}, {"purpose": "temple", "race": "human"}]


@pytest.mark.parametrize("plan, seed", [(TOMB_WARREN, 2004), (TOMB_WARREN, 2007), (TOMB_WARREN, 2009),
                                        (LAVA_FORTRESS, 2003), (ICE_TEMPLE, 2003)])
def test_a_collapsed_gallery_in_a_built_district_has_rubble_round_its_debris(plan, seed, monkeypatch):
    """S-284 task 1: each ``boulder`` of a built-floored ``collapsed_gallery`` has a rubble
    patch on the tile grid round it; no other room has one (a warren's natural gallery,
    seed 2009's, keeps its rock); every rubble face of a gallery lies in its patches; the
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
        for p, f in zip(ps, boulders):
            assert p.ground == "rubble" and p.material == room.floor_material + "_covered_rubble"
            bx = [q[0] for q in f.plan]
            by = [q[1] for q in f.plan]
            a, b, c, d = p.rect
            for edge, inner, wall in ((a, min(bx), x0), (b, min(by), y0), (c, max(bx), x1), (d, max(by), y1)):
                if abs(edge - wall) > 1e-6:          # an edge in the room is a grid line past the reach
                    assert abs(edge / tile - round(edge / tile)) < 1e-6
                    assert abs(edge - inner) >= PATCH_REACH - 1e-6
    if seed == 2009:
        assert any(r.semantic_type == COLLAPSED and kind(r.floor_material) == "natural"
                   and any(f.kind == "boulder" for f in r.features) for r in spec.rooms)
    mb = _mesh(spec)
    for name, vs in _covered_faces(mb):
        cx, cy = sum(v.x for v in vs) / 3, sum(v.y for v in vs) / 3
        hits = [c for cs in covers.values() for c in cs if c.material == name
                and c.rect[0] - 1e-3 <= cx <= c.rect[2] + 1e-3 and c.rect[1] - 1e-3 <= cy <= c.rect[3] + 1e-3]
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

    spec = _spec(PLAN, seed, rooms)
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

#: Raster cell (u) of the floor seam check, how far up two ground faces may sit and still meet
#: (a slope's rise over one cell stays under it), and the floor's steepest face (step 278's
#: survey: ground faces within 75 degrees of level).
SEAM_CELL = 1.0
SEAM_DZ = 1.5
SEAM_UP = 0.2588          # cos 75 degrees
SEAM_STOREY = 4.0
#: On a door line: no farther from a doorway's line (its span across) than a corridor's end
#: floor stands into the room (2 u) and half a cell.
ON_DOOR = 2.5
#: A slope break: the natural ground's face tilts this far from the laid floor's.
SLOPE_BREAK = 5.0
DOOR, SLOPE, COVER, OFF = "door", "slope", "cover", "off"


def _ground_cells(mb):
    """Every up-facing face of a built or natural material (no liquid) rastered into
    ``SEAM_CELL`` columns: (i, j) -> [(material, z, normal, x, y)], x, y a point of the face
    in the column."""
    import math

    import numpy as np

    kinds = {}
    for m in mb.materials:
        if not m.name.startswith("liquid_") and kind(m.name):
            kinds[m.index] = kind(m.name)
    V = np.array([(v.x, v.y, v.z) for v in mb.vertices])
    offs = ((0.5, 0.5), (0.05, 0.05), (0.95, 0.05), (0.05, 0.95), (0.95, 0.95))
    cells = {}
    for p in mb.polygons:
        if p.material not in kinds:
            continue
        a, b, c = V[p.v1], V[p.v2], V[p.v3]
        n = np.cross(b - a, c - a)
        size = float(np.linalg.norm(n))
        d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if size < 1e-9 or n[2] / size < SEAM_UP or abs(d) < 1e-12:
            continue
        n = n / size
        lo = np.floor(np.minimum(np.minimum(a, b), c)[:2] / SEAM_CELL).astype(int)
        hi = np.floor(np.maximum(np.maximum(a, b), c)[:2] / SEAM_CELL).astype(int)
        gx, gy = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1), indexing="ij")
        hit = np.zeros(gx.shape, bool)
        at = np.zeros(gx.shape + (3,))
        for ox, oy in offs:
            px, py = (gx + ox) * SEAM_CELL, (gy + oy) * SEAM_CELL
            l1 = ((b[1] - c[1]) * (px - c[0]) + (c[0] - b[0]) * (py - c[1])) / d
            l2 = ((c[1] - a[1]) * (px - c[0]) + (a[0] - c[0]) * (py - c[1])) / d
            inside = (l1 >= -1e-9) & (l2 >= -1e-9) & (1 - l1 - l2 >= -1e-9) & ~hit
            z = l1 * a[2] + l2 * b[2] + (1 - l1 - l2) * c[2]
            at[inside] = np.stack([px, py, z], axis=-1)[inside]
            hit |= inside
        for i, j, (x, y, z) in zip(gx[hit].tolist(), gy[hit].tolist(), at[hit].tolist()):
            cells.setdefault((i, j), []).append((p.material, z, n, x, y))
    return cells, kinds


def _walled(spec, ways, pa, pb):
    """Whether a wall stands between ground points *pa* and *pb*: one is in a room's box and
    the other out of it, and the line between them crosses the box's edge off its doors."""
    for r in spec.rooms:
        (x0, y0, z0), (x1, y1, z1) = r.bounds
        if not (z0 - SEAM_DZ <= min(pa[2], pb[2]) and max(pa[2], pb[2]) <= z1):
            continue
        ina = x0 <= pa[0] <= x1 and y0 <= pa[1] <= y1
        inb = x0 <= pb[0] <= x1 and y0 <= pb[1] <= y1
        if ina == inb:
            continue
        mx, my = (pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2
        through = any(rid == r.id and abs((mx if axis == 0 else my) - plane) <= SEAM_CELL + 1e-6
                      and c0 - SEAM_CELL <= (my if axis == 0 else mx) <= c1 + SEAM_CELL
                      for _cid, rid, axis, plane, c0, c1, _depth in ways)
        if not through:
            return True
    return False


def floor_seams(spec, mb):
    """Every floor seam between a built and a natural material in a build, by kind (step 278's
    design, follow-up 5): ``cover`` where the built side is a covered material in one of its
    room's covers (the cause put it there), ``door`` on a doorway's line, ``slope`` where the
    natural ground tilts up from the laid floor, ``off`` anywhere else. Ground faces are
    rastered into columns (as step 249 and step 280 rastered theirs); two faces of the two
    kinds in one column, or in neighbouring columns, within ``SEAM_DZ`` of each other and with
    no wall between, mark a seam cell; touching cells make one seam. Returns
    [(kind, cells, (x, y, z) of its middle, the materials)]."""
    import math

    import numpy as np

    from generators.textures.library import covered_parts
    from generators.transitions import _doorways

    cells, kinds = _ground_cells(mb)
    names = {m.index: m.name for m in mb.materials}
    ways = _doorways(spec)
    seam = {}           # (i, j, storey) -> {material: (normal, point)}
    for (i, j), items in cells.items():
        for nb in ((i, j), (i + 1, j), (i, j + 1)):
            for a in items:
                for b in cells.get(nb, ()):
                    if kinds[a[0]] == kinds[b[0]] or abs(a[1] - b[1]) > SEAM_DZ:
                        continue
                    pa, pb = (a[3], a[4], a[1]), (b[3], b[4], b[1])
                    if _walled(spec, ways, pa, pb):
                        continue
                    for (ci, cj), q in (((i, j), a), (nb, b)):
                        key = (ci, cj, int(math.floor(q[1] / SEAM_STOREY)))
                        seam.setdefault(key, {}).setdefault(q[0], (q[2], (q[3], q[4], q[1])))
    covers = [c for cs in floor_covers(spec).values() for c in cs]
    left, out = set(seam), []
    while left:
        stack, run = [left.pop()], []
        while stack:
            c = stack.pop()
            run.append(c)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        k = (c[0] + dx, c[1] + dy, c[2] + dz)
                        if k in left:
                            left.remove(k)
                            stack.append(k)
        mats = {m for c in run for m in seam[c]}
        built = {m for m in mats if kinds[m] == "built"}
        pts = np.array([p for c in run for _n, p in seam[c].values()])
        mid = tuple(round(float(v), 1) for v in pts.mean(axis=0))

        def in_cover(c):
            x, y = (c[0] + 0.5) * SEAM_CELL, (c[1] + 0.5) * SEAM_CELL
            return any(cv.material in {names[m] for m in seam[c]}
                       and (cv.rect is None or (cv.rect[0] - SEAM_CELL <= x <= cv.rect[2] + SEAM_CELL
                                                and cv.rect[1] - SEAM_CELL <= y <= cv.rect[3] + SEAM_CELL))
                       for cv in covers)

        def on_door(c):
            x, y = (c[0] + 0.5) * SEAM_CELL, (c[1] + 0.5) * SEAM_CELL
            for _cid, _rid, axis, plane, c0, c1, depth in ways:
                along = max(abs((x if axis == 0 else y) - plane) - depth, 0.0)
                across = y if axis == 0 else x
                if math.hypot(along, max(c0 - across, across - c1, 0.0)) <= ON_DOOR:
                    return True
            return False

        def sloped(c):
            ns = seam[c]
            return any(math.degrees(math.acos(min(1.0, float(ns[a][0] @ ns[b][0])))) >= SLOPE_BREAK
                       for a in ns if kinds[a] == "built" for b in ns if kinds[b] == "natural")

        if all(covered_parts(names[m]) for m in built) and all(in_cover(c) for c in run
                                                               if any(kinds[m] == "built" for m in seam[c])):
            what = COVER
        elif all(on_door(c) for c in run):
            what = DOOR
        elif all(sloped(c) for c in run):
            what = SLOPE
        else:
            what = OFF
        out.append((what, len(run), mid, sorted(names[m] for m in mats)))
    return out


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
