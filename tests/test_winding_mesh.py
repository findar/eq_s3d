"""Winding tunnels task 3 (Requirement 3; design "The mesh"): a plain leg of a rough corridor
that ``routing.winding_legs`` lets wind is built along its centreline, and welds to its bend
squares and room openings as the straight leg did.
"""

import copy
import functools
import math

import numpy as np
import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from analyzer.traverse import OUTLINE_TOL, validate
from generators.builder import ZoneBuilder
from generators.geometry import MAX_SEG_RISE, MeshBuilder, build_mesh
from generators.routing import corridor_route, strip_corners, winding_legs

#: (theme, seed, rooms, verticality): 10 cave and 5 warren dungeons on the graph layout,
#: 8-30 rooms, each verticality.
ZONES = [("cave", s, r, v) for s, (r, v) in enumerate(
    [(8, "flat"), (12, "moderate"), (16, "dramatic"), (20, "flat"), (25, "moderate"),
     (30, "dramatic"), (10, "flat"), (14, "moderate"), (22, "dramatic"), (28, "flat")])] + \
    [("warren", s, r, v) for s, (r, v) in enumerate(
        [(8, "flat"), (14, "moderate"), (20, "dramatic"), (26, "flat"), (30, "moderate")])]


@functools.lru_cache(maxsize=None)
def _spec(theme, seed, rooms, verticality):
    plan = ZonePlan.from_controls({"zone_type": "dungeon", "dungeon_theme": theme, "layout": "graph",
                                   "room_count": rooms, "verticality": verticality}, [])
    plan.name = f"wm_{theme}{seed}"
    return plan_to_spec(plan, seed=seed, warnings=[])


def _winding_ends(spec):
    """(corridor, leg's polyline, end point, along_x) of each end of each winding leg."""
    rooms = {r.id: r for r in spec.rooms}
    out = []
    for cor in spec.corridors:
        route = corridor_route(cor, rooms)
        for k, line in enumerate(winding_legs(cor, rooms)):
            if line is not None:
                out += [(cor, line, line[0], route.axes[k]), (cor, line, line[-1], route.axes[k])]
    return out


def _winding_legs(spec):
    """(corridor, polyline, floor z at its start, at its end) of each winding leg."""
    rooms = {r.id: r for r in spec.rooms}
    out = []
    for cor in spec.corridors:
        route = corridor_route(cor, rooms)
        zs, _ = MeshBuilder._waypoint_zs(list(route.waypoints), None if route.carry < 0 else route.carry,
                                         cor.from_z, cor.to_z)
        out += [(cor, line, zs[k], zs[k + 1]) for k, line in enumerate(winding_legs(cor, rooms))
                if line is not None]
    return out


def _open_edges_in_line(mb, point, along_x, hw):
    """The edges only one face uses that lie in the section line through ``point`` (across the
    leg, within the strip): an open seam there is one of these."""
    ax = 0 if along_x else 1
    tri = np.array([[(mb.vertices[i].x, mb.vertices[i].y, mb.vertices[i].z) for i in (p.v1, p.v2, p.v3)]
                    for p in mb.polygons])
    keys = np.round(tri, 2)
    count = {}
    for k in keys:
        for i in range(3):
            a, b = tuple(k[i]), tuple(k[(i + 1) % 3])
            key = (a, b) if a < b else (b, a)
            count[key] = count.get(key, 0) + 1
    return {e for e, n in count.items() if n == 1 and all(
        abs(p[ax] - point[ax]) <= OUTLINE_TOL and abs(p[1 - ax] - point[1 - ax]) <= hw + 0.5 for p in e)}


def _straight(spec):
    """The same zone with no leg winding: the straight rough legs of before."""
    flat = copy.deepcopy(spec)
    for cor in flat.corridors:
        cor.wind = []
    return flat


def leg_walls(mb, first=0):
    """The two walls of the winding body whose polygons start at ``first``, (left, right): each
    its points in plan along the leg. Each section lays two triangles of the right wall, then
    two of the left (``_add_winding_leg``)."""
    quads = [p for p in mb.polygons[first:] if abs(mb.vertices[p.v1].nz) < 0.5][::2]
    out = []
    for side in (quads[1::2], quads[0::2]):
        ends = [list(dict.fromkeys((mb.vertices[i].x, mb.vertices[i].y) for i in (p.v1, p.v2, p.v3)))
                for p in side]
        line = [next(q for q in ends[0] if q not in ends[1])]
        for a, b in ends:
            line.append(b if a == line[-1] else a)
        out.append(line)
    return out


def _gap(p, a, b):
    """How far ``p`` stands from the segment a-b."""
    p, a, b = np.array(p), np.array(a), np.array(b)
    t = np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
    return float(np.hypot(*(p - a - (b - a) * t)))


@pytest.mark.parametrize("turn", [-60, -30, -10, 15, 45, 60])
@pytest.mark.parametrize("rough", [0.05, 0.15, 0.165])
def test_a_bends_outer_corner_is_cut_inside_the_strip(turn, rough, monkeypatch):
    """S-488-Req-7: at a turn only the outer wall's own point moves, in from the strip's corner,
    never out; 2 H stay clear between the walls; and the floor and the ceiling are the uncut
    leg's."""
    hw, height = 9.0, 15.0
    a = math.radians(turn)

    def leg(x):
        line = [(x, 0.0), (x + 50, 0.0), (x + 50 + 40 * math.cos(a), 40 * math.sin(a))]
        line.append((line[-1][0] + 40, line[-1][1]))
        mb = MeshBuilder()
        mb._uv_scale = {0: 1.0, 1: 1.0, 2: 1.0}
        assert mb._add_winding_leg(line, 0.0, 6.0, hw, height, rough, 0, 1, 2)
        return line, mb
    cut = {x: leg(x) for x in range(0, 200, 10)}
    monkeypatch.setattr("generators.mesh.passage.winding._cut_corners", lambda *a: None)
    moved = 0
    for x, (line, mb) in cut.items():
        _, before = leg(x)
        for m in (0, 2):
            def shell(b):
                return [[(v.x, v.y, v.z) for v in (b.vertices[i] for i in (p.v1, p.v2, p.v3))]
                        for p in b.polygons if p.material == m]
            assert shell(mb) == shell(before)
        walls, was = leg_walls(mb), leg_walls(before)
        corners = strip_corners(line, hw)[1:-1]
        for k in (0, 1):
            for p, q in zip(walls[k], was[k]):
                if p == q:
                    continue
                moved += 1
                corner = min(corners, key=lambda c: math.dist(c[k], q))
                full = math.dist(*corner)
                # Along the section from the corner, further in than before.
                assert math.dist(p, corner[k]) > math.dist(q, corner[k])
                assert math.dist(p, corner[k]) + math.dist(p, corner[1 - k]) == pytest.approx(full)
        for one, other in (walls, walls[::-1]):     # 2 H of a 3 H passage
            assert min(_gap(p, *s) for p in one for s in zip(other, other[1:])) >= 12.0 - 1e-6
    assert moved >= 20


def test_a_smooth_winding_passage_is_left_alone():
    """S-488-Req-8: a built hall along a line has no natural wall: its corners stand on the
    strip's, and it takes no more sections than its turns and its 16 u pieces need."""
    line = [(0.0, 0.0), (48.0, 0.0), (76.0, 28.0), (124.0, 28.0)]
    mb = MeshBuilder()
    mb._uv_scale = {0: 1.0, 1: 1.0, 2: 1.0}
    assert mb._add_winding_leg(line, 0.0, 0.0, 9.0, 15.0, 0.0, 0, 1, 2)
    walls = leg_walls(mb)
    assert [len(w) for w in walls] == [10, 10]
    for k in (0, 1):
        assert all(any(math.dist(p, c[k]) < 1e-6 for p in walls[k]) for c in strip_corners(line, 9.0))


def test_a_smooth_square_passage_is_left_alone():
    """S-488-Req-8: a built leg laid as a rough one that comes in nowhere (a raced hall with a
    mouth) keeps its 16 u pieces; a rough one's are 8 u."""
    def pieces(rough):
        mb = MeshBuilder()
        mb._uv_scale = {0: 1.0, 1: 1.0, 2: 1.0}
        mb._add_rough_leg(0.0, 0.0, 0.0, 96.0, 0.0, 0.0, True, 9.0, 15.0, rough, 0, 1, 2)
        return sum(abs(mb.vertices[p.v1].nz) < 0.5 for p in mb.polygons) // 4
    assert (pieces(0.0), pieces(0.15)) == (6, 12)


@pytest.mark.slow
def test_caves_wind_and_warrens_mostly_do_not():
    # An angled cave corridor (random placement task 10) winds along its route line, its legs
    # never: its two ends count with the winding legs' (test_wind_route_mesh welds them).
    caves = sum(len(_winding_ends(_spec(*z))) + 2 * sum(1 for c in _spec(*z).corridors if c.entry and c.path)
                for z in ZONES if z[0] == "cave")
    assert caves > 50, "cave legs wind"


@pytest.mark.slow
@pytest.mark.parametrize("zone", ZONES, ids=lambda z: f"{z[0]}{z[1]}-{z[2]}-{z[3]}")
def test_winding_ends_weld_and_floor_steps_stay_small(zone):
    spec = _spec(*zone)
    ends = _winding_ends(spec)
    if not ends:
        pytest.skip("no leg winds here")
    mb, before = build_mesh(spec), build_mesh(_straight(spec))
    for cor, _, point, along_x in ends:
        hw = cor.width / 2
        # Where the leg meets its bend square or room: no edge left open that the straight
        # leg's square end closed.
        assert _open_edges_in_line(mb, point, along_x, hw) <= _open_edges_in_line(before, point, along_x, hw), \
            (cor.id, point)
    # Every floor triangle of a winding leg rises within the gate's step.
    leg = MeshBuilder()
    leg._uv_scale = mb._uv_scale
    for cor, line, z0, z1 in _winding_legs(spec):
        assert leg._add_winding_leg(line, z0, z1, cor.width / 2, cor.height, cor.rough, 0, 0, 0)
    for p in leg.polygons:
        zs = [leg.vertices[i].z for i in (p.v1, p.v2, p.v3)]
        if leg.vertices[p.v1].nz > 0.5:
            assert max(zs) - min(zs) <= MAX_SEG_RISE + 1e-6


@pytest.mark.slow
@pytest.mark.parametrize("zone", ZONES, ids=lambda z: f"{z[0]}{z[1]}-{z[2]}-{z[3]}")
def test_winding_zones_pass_the_gate(zone, tmp_path):
    spec = _spec(*zone)
    res = ZoneBuilder(spec).build(output_dir=tmp_path, write_glb=False)
    rep = validate(res.eqg_path, spec=spec, check_corridors=True)
    reasons = [r.room_id for r in rep.rooms if not r.reachable]
    reasons += [f"{o.room_id}: {o.reason}" for o in rep.outlines if not o.ok]
    reasons += [f"{c.corridor_id}: {c.reason}" for c in rep.corridors if not c.connected]
    reasons += [f"conflict {c}" for c in rep.conflicts]
    assert rep.passed and rep.corridors_passed, reasons
