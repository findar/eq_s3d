"""
tests/test_stair_geometry.py
----------------------------
Planned staircases (verticality step 7 task 3, Requirement 3, property V2).

A corridor with ``steps = AUTO_STAIRS`` gets a stair the builder plans:
risers of at most ``RISER_CAP`` and treads of ``TREAD_DEPTH``, straight when
the carry leg holds the run, else a Switchback folded into a stairwell beside
the leg. The built mesh is probed directly along the stair's walk path
(``StairLayout.path``): every riser, every tread, both ends flush with the
room floors, the landing flush with both flights, headroom over every tread,
walls wherever a floor ends, and the wall UV convention.

Task 2's gate checks (``classify_corridor``, ``check_connector``,
``corridor_continuity``) judge every planned stair on the built mesh: the
gate reads ``steps == AUTO_STAIRS`` through ``stair_layout``, walks its
``path`` against its ``profile`` and includes its stairwell. A gap cut into
a built switchback's landing must fail it, and the crossing check's floor
height (``_route_floor_z_at``) must read the stair's real floors.
"""

import dataclasses
import math

import numpy as np
import pytest
from hypothesis import assume, example, given, settings, strategies as st

from tests.pbt_helpers import scaled

import analyzer.traverse as T
from analyzer.traverse import AgentModel, build_walk_surface
from core.ter import FLAG_PASSABLE
from generators.geometry import (AUTO_STAIRS, MIN_LANE, RAIL_COPING_W, RAIL_POST_W, RISER_CAP,
                                 TREAD_DEPTH, _overlap_area, _room_rects, build_mesh,
                                 corridor_body_h, lane_edges, stair_layout, stair_plan, spiral_lid, spiral_point)
from generators.semantics import DEFAULT_RACE_HEIGHT, corridor_size
from generators.zone_spec import CorridorSpec, RoomSpec, ZoneSpec

AGENT = AgentModel()
EPS = 1e-4


# ---------------------------------------------------------------------------
# Builders and probes
# ---------------------------------------------------------------------------

def stair_spec(rise, run, width=40.0, height=50.0, *, along_x=True,
               reverse=False, jog=0.0):
    """Rooms ``a`` (floor 0) and ``b`` (floor ``rise``) joined by a planned
    stair, ``run`` u of corridor between their facing walls (task 2's
    builder, with ``steps = AUTO_STAIRS``). ``jog`` makes it a Z-route whose
    middle jog carries the stair; ``reverse`` runs the corridor from b."""
    def xy(u, v):
        return (u, v) if along_x else (v, u)

    side_a, side_b = ("E", "W") if along_x else ("N", "S")
    spec = ZoneSpec(name="stair", zone_type="dungeon")
    a = RoomSpec("a", *xy(0.0, 0.0), floor_z=0.0, width=200, depth=200,
                 height=80)
    a.role = "entrance"
    a.open_walls = [side_a]
    b = RoomSpec("b", *xy(200.0 + run, jog), floor_z=rise, width=200,
                 depth=200, height=80)
    b.open_walls = [side_b]
    spec.rooms = [a, b]
    pa, pb = xy(100.0, 0.0), xy(100.0 + run, jog)
    if not reverse:
        cor = CorridorSpec("stair", *pa, *pb, from_z=0.0, to_z=rise,
                           width=width, height=height, steps=AUTO_STAIRS,
                           from_room="a", to_room="b")
    else:
        cor = CorridorSpec("stair", *pb, *pa, from_z=rise, to_z=0.0,
                           width=width, height=height, steps=AUTO_STAIRS,
                           from_room="b", to_room="a")
    spec.corridors = [cor]
    spec.safe_point = (*xy(0.0, 0.0), 5.0)
    return spec


def rail_half_width(cor):
    """The most a stairwell's rail reaches from the plane between its lanes, which is into
    the higher lane: it stands half a post in, on the higher floor, so its coping reaches
    that and half its own width (S-494-Req-8). Into the lower lane it reaches less, but which
    lane is the higher differs from rail to rail, so the bound holds on both sides of the
    plane. ``test_the_narrowest_railed_stair_keeps_its_free_width`` measures the built rail."""
    return (RAIL_POST_W + RAIL_COPING_W) / 2 * corridor_body_h(cor.height) / DEFAULT_RACE_HEIGHT


def test_the_narrowest_railed_stair_keeps_its_free_width(monkeypatch):
    """S-494-Req-8: the rail stands on the higher floor, so it takes more of that lane than a
    centred one did. On the narrowest railed stair the planner makes (the smallest race's
    corridor on a leg that only just holds two lanes, stock's narrowest), each lane keeps
    ``MIN_LANE`` beside the built rail."""
    import generators.geometry as geo
    import generators.shapes.stairs as stairs
    monkeypatch.setattr(geo, "well_pick", lambda waypoints: "railed")
    monkeypatch.setattr(stairs, "well_pick", lambda waypoints: "railed")    # stair_layout's own
    built = []
    draw = geo.MeshBuilder._well_rail

    def recorded(mb, *args):
        first = len(mb.polygons)
        draw(mb, *args)
        built.extend(mb.vertices[i] for p in mb.polygons[first:] for i in (p.v1, p.v2, p.v3))

    monkeypatch.setattr(geo.MeshBuilder, "_well_rail", recorded)
    width, height = corridor_size("kobold")
    spec = stair_spec(30.0, 16.7, width, height)
    cor = spec.corridors[0]
    lay = stair_layout(cor, {r.id: r for r in spec.rooms})
    assert lay.well == "railed" and not lay.cramped
    assert lay.lane == pytest.approx(geo.least_lane(width / 2, height), abs=0.05)
    build_mesh(spec)
    um = lane_edges(lay)[1]
    off = [(v.x if lay.along_x else v.y) - um for v in built]
    assert off and max(-min(off), max(off)) <= rail_half_width(cor) + 1e-6
    assert lay.lane - max(off) >= geo.MIN_LANE and lay.lane + min(off) >= geo.MIN_LANE


class Mesh:
    """The built mesh as triangles, split by geometric facing."""

    def __init__(self, spec):
        self.ter = build_mesh(spec).to_ter(spec.name)
        V = np.array([[v.x, v.y, v.z] for v in self.ter.vertices])
        F = np.array([[p.v1, p.v2, p.v3] for p in self.ter.polygons])
        self.tris = V[F]
        n = np.cross(self.tris[:, 1] - self.tris[:, 0],
                     self.tris[:, 2] - self.tris[:, 0])
        ln = np.linalg.norm(n, axis=1)
        self.solid = np.array([not p.flags & FLAG_PASSABLE for p in self.ter.polygons], bool)
        ok = ln > 1e-9
        self.normals = np.zeros_like(n)
        self.normals[ok] = n[ok] / ln[ok, None]
        self.ok = ok
        # A rail is neither floor nor ceiling: its clear ridge keeps everyone off its top.
        rail = self._on_a_rail(spec)
        self.floors = self.tris[ok & (self.normals[:, 2] > 0.5) & ~rail]
        self.ceils = self.tris[ok & (self.normals[:, 2] < -0.5) & ~rail]
        # Every down-facing face: a tight spiral's lid is steep by its newel.
        self.lids = self.tris[ok & (self.normals[:, 2] < -1e-6)]
        self.walls = self.tris[ok & (np.abs(self.normals[:, 2]) < 1e-6)]
        self.wall_n = self.normals[ok & (np.abs(self.normals[:, 2]) < 1e-6)]

    def _on_a_rail(self, spec):
        """Which triangles lie wholly within a rail's width of a bare well's plane."""
        rooms = {r.id: r for r in spec.rooms}
        on = np.zeros(len(self.tris), bool)
        for cor in spec.corridors:
            lay = stair_layout(cor, rooms)
            if lay is None or lay.well == "walled" or lay.spiral or lay.pit:
                continue
            half = rail_half_width(cor)
            off = np.abs(self.tris[:, :, 0 if lay.along_x else 1] - lane_edges(lay)[1])
            on |= off.max(axis=1) <= half + 1e-4
        return on

    def heights(self, P, tris):
        """For points P (N, 2): (inside (N, M), z (N, M)) against ``tris``."""
        return T._bary_z(np.asarray(P, dtype=np.float64), tris)


def walk(path, ds):
    """Points every ``ds`` along a polyline, with their arc lengths."""
    pts, arcs, s = [], [], 0.0
    for p, q in zip(path, path[1:]):
        p, q = np.asarray(p, float), np.asarray(q, float)
        L = float(np.hypot(*(q - p)))
        k = max(1, int(math.ceil(L / ds)))
        for i in range(k):
            pts.append(p + (q - p) * i / k)
            arcs.append(s + L * i / k)
        s += L
    pts.append(np.asarray(path[-1], float))
    arcs.append(s)
    return np.array(pts), np.array(arcs)


def point_on(path, s):
    """The point at arc length ``s`` along a polyline."""
    for p, q in zip(path, path[1:]):
        p, q = np.asarray(p, float), np.asarray(q, float)
        L = float(np.hypot(*(q - p)))
        if s <= L:
            return p + (q - p) * (s / L if L else 0.0)
        s -= L
    return np.asarray(path[-1], float)


def profile_z(lay, s):
    xs, zs = zip(*lay.profile)
    return np.interp(s, xs, zs)


def floor_profile(mesh, lay, ds=0.05):
    """The floor under the stair's walk path: (arc lengths, floor z), the
    floor nearest the planned pitch line at each point (NaN for none)."""
    P, S = walk(lay.path, ds)
    ins, z = mesh.heights(P, mesh.floors)
    zp = profile_z(lay, S)[:, None]
    d = np.where(ins, np.abs(z - zp), np.inf)
    k = d.argmin(axis=1)
    fz = z[np.arange(len(P)), k]
    fz[~np.isfinite(d.min(axis=1))] = np.nan
    return P, S, fz


def risers_of(S, fz, tol=1e-3):
    """(position, signed rise) of each jump in the floor profile."""
    out = []
    for i in range(1, len(S)):
        dz = fz[i] - fz[i - 1]
        if abs(dz) > tol:
            out.append(((S[i] + S[i - 1]) / 2, dz))
    return out


# ---------------------------------------------------------------------------
# The plan
# ---------------------------------------------------------------------------

@settings(max_examples=scaled(200), deadline=None)
@given(rise=st.floats(0.05, 200.0), leg=st.floats(0.0, 600.0))
def test_plan_risers_under_cap_and_straight_iff_leg_holds_run(rise, leg):
    p = stair_plan(rise, leg)
    n = math.ceil(rise / RISER_CAP - 1e-9)
    assert p.run == pytest.approx(n * TREAD_DEPTH)
    assert p.riser <= RISER_CAP + 1e-9
    assert p.riser * p.risers == pytest.approx(rise)
    assert p.switchback == (leg + 1e-6 < p.run)
    if p.switchback:
        # Step 118: the risers shared out over the two flights, none empty.
        assert p.flights == 2 and p.risers == max(n, 2)
        assert sorted(p.flight_counts) == [p.risers // 2, p.risers - p.risers // 2]
    else:
        assert p.risers == n and p.flight_run == pytest.approx(p.run)


def test_plan_examples():
    C, D = RISER_CAP, TREAD_DEPTH
    p = stair_plan(4 * C, 4 * D)                # exactly fits: straight
    assert (p.risers, p.riser, p.switchback) == (4, C, False)
    p = stair_plan(-10 * C, 10 * D - 1)         # 10 risers, a bit short
    assert p.switchback and p.flight_risers == 5 and p.riser == pytest.approx(C)
    p = stair_plan(3 * C, D)                    # 3 risers -> flights of 1 and 2
    assert p.switchback and p.risers == 3 and p.flight_counts == (1, 2)
    assert p.riser == pytest.approx(C)
    p = stair_plan(C / 2, 0.0)                  # 1 riser -> 2 flights of 1
    assert p.switchback and p.flight_counts == (1, 1)


def test_risers_stay_at_stock_height_where_the_cap_allows():
    """Step 118 (P-2-41): the risers are shared out over the flights, so a
    102 u human climb is 51 risers of 2 u in ten flights of 5 and 6 (not 60
    of 1.7 u), the longer flights spread among the shorter; more risers only
    where a flight would climb over the cap (a 13 u cap: 26 u in two flights
    of 7 risers, 1.86 u, not 13 and 14 u flights of 2 u)."""
    p = stair_plan(102.0, 0.0, flight_cap=12.0, landing=13.0)
    assert (p.risers, p.riser, p.flights) == (51, 2.0, 10)
    assert sorted(set(p.flight_counts)) == [5, 6] and sum(p.flight_counts) == 51
    p = stair_plan(54.0, 0.0, flight_cap=12.0, landing=13.0)
    assert p.flight_counts == (4, 5, 4, 5, 4, 5)
    p = stair_plan(26.0, 0.0, flight_cap=13.0, landing=13.0)
    assert p.flight_counts == (7, 7) and p.flight_rise <= 13.0 + 1e-9


@settings(max_examples=scaled(200), deadline=None)
@given(rise=st.floats(0.05, 800.0), leg=st.floats(0.0, 1200.0),
       cap=st.floats(8.0, 100.0), landing=st.floats(0.0, 60.0))
def test_plan_rests_at_landings(rise, leg, cap, landing):
    """Step 38 task 2: the fewest flights each climbing at most ``cap``, in a
    line with ``landing`` between each when the leg holds them, else folded
    into a Switchback of as many flights rounded up to an even count (two at
    least; step 117: as many in each lane, no lane starting level)."""
    p = stair_plan(rise, leg, flight_cap=cap, landing=landing)
    k = max(1, math.ceil(rise / cap - 1e-9))
    assert p.riser <= RISER_CAP + 1e-9
    assert p.riser * p.risers == pytest.approx(rise)
    assert len(p.flight_counts) == p.flights and sum(p.flight_counts) == p.risers
    assert max(p.flight_counts) - min(p.flight_counts) <= 1 and min(p.flight_counts) >= 1
    assert p.flight_rise <= cap + 1e-6
    straight_run = p.risers * TREAD_DEPTH + (p.flights - 1) * landing
    if p.switchback:
        assert p.flights == max(2, k + k % 2) and p.flights % 2 == 0
        if k > 1:
            line = stair_plan(rise, math.inf, flight_cap=cap, landing=landing)
            assert leg + 1e-6 < line.risers * TREAD_DEPTH + (k - 1) * landing
    else:
        assert p.flights == k and leg + 1e-6 >= straight_run


def test_plan_without_a_cap_is_unchanged():
    """No cap: one straight flight or a two-flight Switchback, as before."""
    for rise, leg in ((8.0, 12.0), (20.0, 29.0), (150.0, 40.0), (6.0, 3.0)):
        p = stair_plan(rise, leg)
        assert p.flights == (2 if p.switchback else 1)


# Human-scale corridors (semantics.corridor_size: 3 H wide, 2.5 H tall) and a
# giant's: the climbs the layout makes (12-17 H between Levels).
HUMAN, GIANT = (18.0, 15.0), (66.0, 55.0)


@pytest.mark.parametrize("rise,run,size,kw,flights,shape", [
    (102.0, 60.0, HUMAN, {}, 10, "tower"),
    (-102.0, 60.0, HUMAN, dict(along_x=False, reverse=True), 10, "tower"),
    (72.0, 40.0, HUMAN, {}, 6, "tower"),
    (150.0, 40.0, HUMAN, dict(along_x=False), 14, "tower"),
    (50.0, 60.0, HUMAN, {}, 6, "short"),
    (-34.0, 40.0, HUMAN, dict(reverse=True), 4, "short"),
    (30.0, 40.0, HUMAN, {}, 4, "switchback"),
    (-30.0, 40.0, HUMAN, dict(along_x=False, reverse=True), 4, "switchback"),
    (72.0, 60.0, HUMAN, dict(jog=220.0), 6, "straight"),
    (72.0, 40.0, HUMAN, dict(jog=-220.0, reverse=True), 6, "straight"),
    (72.0, 300.0, HUMAN, {}, 6, "straight"),
    (262.0, 140.0, GIANT, {}, 6, "tower"),
], ids=["ten-up", "ten-down-y", "six-folded", "fourteen-150", "six-short-tower",
        "four-short-tower-down", "four-in-lanes", "four-in-lanes-down-y", "six-straight-z",
        "six-straight-z-down", "six-straight", "giant-six"])
def test_long_climb_rests_at_landings(rise, run, size, kw, flights, shape):
    """A long climb is built in real flights (step 117, S-117-Req-1): none
    taller than the cap (2 H), none under 1 H, a landing at least LANDING_H
    deep between each, and every gate check passes it. Folded, it is a stair
    tower (step 118, S-118-Req-1/2): every flight turns back at its landing, a
    lane deep at least, the stairwell one flight's run and its two turning
    landings deep. Where two flights in a row clear a corridor's headroom
    and the slab but not a riser more (a 50 u climb's flights of 8-10 u, a
    34 u climb's of 8-10 u), it is a short tower (step 126, S-126-Req-1): its
    storeys staggered a tread apart, its stairwell a tread deeper a storey.
    Where they clear less (a 30 u climb's flights of 6-8 u), each lane holds
    its flights in a line as step 117 built them, the far landing as deep as
    the stair is wide."""
    from generators.geometry import FLIGHT_RISE_H, LANDING_H, corridor_body_h
    spec = stair_spec(rise, run, *size, **kw)
    lay = check_stair(spec)
    plan, h = lay.plan, corridor_body_h(size[1])
    assert (plan.flights, plan.switchback) == (flights, shape != "straight")
    assert h - 1e-6 <= min(plan.flight_counts) * plan.riser
    assert plan.flight_rise <= FLIGHT_RISE_H * h + 1e-6
    lands = [b[0] - a[0] for a, b in zip(lay.profile[2:-1:2], lay.profile[3:-1:2])]
    assert len(lands) == flights - 1
    assert min(lands) >= LANDING_H * h - 1e-6
    assert lay.tower == (shape in ("tower", "short"))
    assert lay.stagger == pytest.approx((flights // 2 - 1) * TREAD_DEPTH if shape == "short"
                                        else 0.0)
    if lay.tower:
        assert lay.near == lay.far == max(lay.lane, plan.landing)
        x0, y0, x1, y1 = lay.stairwell
        deep = (y1 - y0) if lay.along_x else (x1 - x0)
        assert deep == pytest.approx(lay.near + plan.flight_run + lay.stagger + lay.far)
        assert len(lay.path) == 2 * flights + 2          # a turn at every landing
    elif shape == "switchback":
        assert lay.out == (flights + 1) // 2
        assert lay.far >= lay.lane - 1e-6
    assert_gate_passes(spec)


@pytest.mark.parametrize("spec", [
    stair_spec(102.0, 60.0, *HUMAN),
    stair_spec(-72.0, 40.0, *HUMAN, along_x=False, reverse=True),
    stair_spec(262.0, 140.0, *GIANT),
    stair_spec(34.0, 40.0, *HUMAN),
    stair_spec(-50.0, 40.0, *HUMAN, reverse=True)],
    ids=["ten-up", "six-down-y", "giant-six", "short-four-up", "short-six-down"])
def test_tower_has_headroom_over_every_floor(spec):
    """Step 118 (S-118-Req-1): a tower's flights and landings lie one over
    another, a storey apart (a short tower's staggered a tread, step 126). Read directly over a grid on the stairwell (not
    only along the walk): every floor has the corridor's height clear over it
    (walked down too, step 126), up to a ceiling under the next floor, and
    some points hold a floor for every second flight."""
    cor = spec.corridors[0]
    lay = stair_layout(cor, {r.id: r for r in spec.rooms})
    assert lay.tower
    mesh = Mesh(spec)
    x0, y0, x1, y1 = lay.stairwell
    G = np.array([(x, y) for x in np.arange(x0 + 0.37, x1, 1.5)
                  for y in np.arange(y0 + 0.41, y1, 1.5)])
    fin, fz = mesh.heights(G, mesh.floors)
    cin, cz = mesh.heights(G, mesh.ceils)
    # Step 140: the dividing wall between the lanes, from the near landing to
    # the far one, is solid; no floor stands in it.
    a1, a2, b2, a3 = lane_edges(lay)
    assert abs(b2 - a2) == pytest.approx(lay.divider)
    assert (lay.divider > 0) == (lay.well == "walled")
    ve = (lay.start[1] if lay.along_x else lay.start[0]) + lay.side * cor.width / 2
    back = lay.near + lay.plan.flight_run + lay.stagger
    most = 0
    for i in range(len(G)):
        floors = np.unique(np.round(fz[i][fin[i]], 6))
        u, v = (G[i][0], G[i][1]) if lay.along_x else (G[i][1], G[i][0])
        t = (v - ve) * lay.side
        if min(a2, b2) < u < max(a2, b2) and lay.near < t < back:
            assert not len(floors), G[i]
            continue
        if lay.well != "walled" and abs(u - a2) <= rail_half_width(cor):
            continue                    # under a rail's coping, or where one stands
        assert len(floors), G[i]
        most = max(most, len(floors))
        for lo, hi in zip(floors, list(floors[1:]) + [np.inf]):
            over = cz[i][cin[i] & (cz[i] > lo + 1e-6)]
            assert over.min() - lo >= cor.height - EPS, (G[i], lo)
            assert over.min() < hi, (G[i], lo, hi)        # a lid under the next floor
    assert most >= lay.plan.flights // 2


def test_only_auto_corridors_get_a_layout():
    spec = stair_spec(10.0, 60.0)
    rooms = {r.id: r for r in spec.rooms}
    cor = spec.corridors[0]
    assert stair_layout(cor, rooms) is not None
    for steps in (0, 4):
        assert stair_layout(dataclasses.replace(cor, steps=steps), rooms) is None
    flat = dataclasses.replace(cor, to_z=cor.from_z)
    assert stair_layout(flat, rooms) is None


# ---------------------------------------------------------------------------
# Property: every planned stair is built as planned (V2)
# ---------------------------------------------------------------------------

def check_stair(spec):
    """Probe the built stair; return its layout. Asserts V2 and the walls."""
    rooms = {r.id: r for r in spec.rooms}
    cor = spec.corridors[0]
    lay = stair_layout(cor, rooms)
    assert lay is not None and not lay.cramped
    plan = lay.plan
    mesh = Mesh(spec)

    # Winding agrees with each face's declared normal (the gate tells floor
    # from ceiling by winding; UVs come from the declared normal).
    for p in mesh.ter.polygons:
        v = mesh.ter.vertices[p.v1]
        A, B, C = (np.array([mesh.ter.vertices[i].x, mesh.ter.vertices[i].y,
                             mesh.ter.vertices[i].z]) for i in (p.v1, p.v2, p.v3))
        g = np.cross(B - A, C - A)
        if np.linalg.norm(g) > 1e-9:
            assert g @ np.array([v.nx, v.ny, v.nz]) > 0

    # The floor along the walk: no hole, level treads joined by risers.
    P, S, fz = floor_profile(mesh, lay)
    assert not np.isnan(fz).any(), "hole under the walk path"
    assert abs(fz[0] - lay.from_z) < EPS and abs(fz[-1] - lay.to_z) < EPS
    rs = risers_of(S, fz)
    assert len(rs) == plan.risers
    for _, dz in rs:
        assert abs(dz) <= RISER_CAP + EPS
        assert abs(abs(dz) - plan.riser) < EPS
        assert dz * (lay.to_z - lay.from_z) > 0      # always the same way
    # Treads: TREAD_DEPTH between the risers of each flight.
    pos = [s for s, _ in rs]
    k = 0
    for n in plan.flight_counts:
        fl = pos[k:k + n]
        k += n
        for a, b in zip(fl, fl[1:]):
            assert b - a == pytest.approx(TREAD_DEPTH, abs=0.06)
    # The floor never leaves the pitch line by more than a riser.
    assert np.all(np.abs(fz - profile_z(lay, S)) <= plan.riser + EPS)

    # Both ends flush: the floor just inside each room is the room's floor,
    # level with the corridor's end.
    for end, room_id, z in ((lay.path[0], cor.from_room, cor.from_z),
                            (lay.path[-1], cor.to_room, cor.to_z)):
        r = rooms[room_id]
        assert abs(r.floor_z - z) < EPS
        (x0, y0, _), (x1, y1, _) = r.bounds
        q = np.clip(np.asarray(end, float), [x0 + 2, y0 + 2], [x1 - 2, y1 - 2])
        ins, zz = mesh.heights(q[None], mesh.floors)
        assert np.any(ins[0] & (np.abs(zz[0] - r.floor_z) < EPS))
    # Every landing flush with both its flights: the floor halfway across it
    # (the profile's level span between two flights) is at the landing's height.
    for k in range(1, plan.flights):
        (s0, zl), (s1, _) = lay.profile[2 * k], lay.profile[2 * k + 1]
        mid = point_on(lay.path, (s0 + s1) / 2)
        ins, zz = mesh.heights(mid[None], mesh.floors)
        assert np.any(ins[0] & (np.abs(zz[0] - zl) < EPS)), f"landing {k} not flush"

    # Headroom over every tread and landing: the corridor's height, walked up
    # or down (step 126, S-126-Req-2; a riser less walked down before).
    ins, cz = mesh.heights(P, mesh.ceils)
    above = np.where(ins & (cz > fz[:, None] + 1e-6), cz - fz[:, None], np.inf)
    head = above.min(axis=1)
    assert np.all(head >= cor.height - EPS), head.min()

    # Walls wherever the stair's floor ends: from points on the floor, a step
    # out in each direction either lands on floor within the step-up or
    # crosses a wall face at knee height.
    check_walls(mesh, spec, lay)

    # And the global flood (room reachability) walks from one room to the other.
    surf = build_walk_surface(mesh.ter, AGENT)
    seed = T.seed_face_for(surf, spec.safe_point)
    reached = T.flood_reachable(surf, seed)
    for r in spec.rooms:
        assert {int(f) for f in T._faces_in_room(surf, r)} & reached, r.id
    return lay


def check_walls(mesh, spec, lay, step=0.75, grid=1.5):
    """No drop off the stair's floor without a wall: sample the corridor and
    stairwell floor, step ``step`` out along ±X/±Y; where no floor is within
    the step-up there, a wall triangle must cross the step at knee height. An
    open well (step 178) is the one drop allowed: a step across the plane
    between its lanes, in the stairwell; returns how many such steps fell."""
    cor = spec.corridors[0]
    well_u = None
    if lay.well == "open" and lay.stairwell is not None:
        well_u = lane_edges(lay)[1]
        sx0, sy0, sx1, sy1 = lay.stairwell
    fell = 0
    hw = cor.width / 2
    xs = [p[0] for p in lay.path] + ([lay.stairwell[0], lay.stairwell[2]]
                                     if lay.stairwell else [])
    ys = [p[1] for p in lay.path] + ([lay.stairwell[1], lay.stairwell[3]]
                                     if lay.stairwell else [])
    gx = np.arange(min(xs) - hw + 0.3, max(xs) + hw, grid)
    gy = np.arange(min(ys) - hw + 0.3, max(ys) + hw, grid)
    G = np.array([(x, y) for x in gx for y in gy])

    def in_room(P):
        m = np.zeros(len(P), bool)
        for r in spec.rooms:
            (x0, y0, _), (x1, y1, _) = r.bounds
            m |= ((P[:, 0] > x0 - 1) & (P[:, 0] < x1 + 1) &
                  (P[:, 1] > y0 - 1) & (P[:, 1] < y1 + 1))
        return m

    G = G[~in_room(G)]
    ins, z = mesh.heights(G, mesh.floors)
    has = ins.any(axis=1)
    G, ins, z = G[has], ins[has], z[has]
    # Each point's floors (a point may be over two stacked floors).
    for d in ((step, 0), (-step, 0), (0, step), (0, -step)):
        Q = G + np.array(d)
        qin, qz = mesh.heights(Q, mesh.floors)
        for i in range(len(G)):
            if in_room(Q[i:i + 1])[0]:
                continue
            for z0 in z[i][ins[i]]:
                near = qin[i] & (np.abs(qz[i] - z0) <= AGENT.max_step_up)
                if near.any():
                    continue
                if well_u is not None and sx0 < G[i][0] < sx1 and sy0 < G[i][1] < sy1:
                    a, b = (G[i][0], Q[i][0]) if lay.along_x else (G[i][1], Q[i][1])
                    if min(a, b) < well_u < max(a, b) and not crosses_wall(
                            mesh, G[i], Q[i], z0 + 1.0):
                        fell += 1
                        continue
                assert crosses_wall(mesh, G[i], Q[i], z0 + 1.0), \
                    f"drop without a wall at {G[i]} z={z0:.2f} toward {d}"
    return fell


def crosses_wall(mesh, p, q, z):
    """Does the segment p→q (XY) at height z cross a wall triangle?"""
    W = mesh.walls
    p3, q3 = np.array([p[0], p[1], z]), np.array([q[0], q[1], z])
    n = mesh.wall_n
    a = W[:, 0]
    dp = np.einsum("ij,ij->i", p3 - a, n)
    dq = np.einsum("ij,ij->i", q3 - a, n)
    hit = (dp * dq <= 0) & (np.abs(dp - dq) > 1e-12)
    for k in np.nonzero(hit)[0]:
        t = dp[k] / (dp[k] - dq[k])
        x = p3 + (q3 - p3) * t
        A, B, C = W[k]
        v0, v1, v2 = B - A, C - A, x - A
        d00, d01, d11 = v0 @ v0, v0 @ v1, v1 @ v1
        d20, d21 = v2 @ v0, v2 @ v1
        den = d00 * d11 - d01 * d01
        if abs(den) < 1e-12:
            continue
        b1 = (d11 * d20 - d01 * d21) / den
        b2 = (d00 * d21 - d01 * d20) / den
        if b1 >= -1e-6 and b2 >= -1e-6 and b1 + b2 <= 1 + 1e-6:
            return True
    return False


@pytest.mark.slow
@settings(max_examples=scaled(40), deadline=None)
@given(
    rise=st.floats(1.0, 60.0).flatmap(lambda m: st.sampled_from([m, -m])),
    run=st.floats(12.0, 240.0),
    width=st.floats(12.0, 50.0),
    along_x=st.booleans(),
    reverse=st.booleans(),
    jog=st.sampled_from([0.0, 0.0, 70.0, -90.0, 160.0]),
)
@example(rise=10.0, run=60.0, width=40.0, along_x=True, reverse=False, jog=0.0)
@example(rise=30.0, run=20.0, width=40.0, along_x=True, reverse=False, jog=0.0)
@example(rise=-30.0, run=20.0, width=24.0, along_x=False, reverse=True, jog=0.0)
@example(rise=40.0, run=100.0, width=30.0, along_x=True, reverse=False, jog=90.0)
@example(rise=60.0, run=100.0, width=20.0, along_x=False, reverse=True, jog=-90.0)
def test_planned_stairs_built_as_planned(rise, run, width, along_x, reverse,
                                         jog):
    spec = stair_spec(rise, run, width, along_x=along_x, reverse=reverse,
                      jog=jog)
    lay = stair_layout(spec.corridors[0], {r.id: r for r in spec.rooms})
    assume(lay is not None and not lay.cramped)
    # Keeping a stairwell clear of the rooms is the layout's job (task 5);
    # here only stairwells the builder could place clear are judged.
    if lay.stairwell:
        assume(not any(_overlap_area(lay.stairwell, r)
                       for r in _room_rects(spec.rooms)))
    check_stair(spec)


def test_both_shapes_and_both_routes_occur():
    """The pinned cases cover straight and switchback, straight and Z."""
    # Step 140: a Switchback's lanes are stock's width at least (``least_lane``), so
    # the folded case is a human's (a 40 u corridor's 10 u lanes of a 20 u leg fold no more).
    cases = [stair_spec(10.0, 60.0), stair_spec(30.0, 40.0, *HUMAN),
             stair_spec(40.0, 100.0, 30.0, jog=90.0),
             stair_spec(60.0, 100.0, 20.0, along_x=False, jog=-90.0)]
    kinds = set()
    for spec in cases:
        lay = check_stair(spec)
        kinds.add(("switchback" if lay.plan.switchback else "straight",
                   len(T.corridor_route(spec.corridors[0],
                                        {r.id: r for r in spec.rooms})
                       .waypoints)))
    assert {k for k, _ in kinds} == {"straight", "switchback"}
    assert {n for _, n in kinds} == {2, 4}


def test_switchback_stairwell_beside_the_carry_leg():
    """The stairwell box sits wholly beside the carry leg (outside its
    corridor band) and clear of the route's other legs; the rise stays on
    the carry leg (the other legs are level)."""
    spec = stair_spec(60.0, 100.0, 20.0, jog=90.0)
    rooms = {r.id: r for r in spec.rooms}
    cor = spec.corridors[0]
    lay = stair_layout(cor, rooms)
    assert lay.plan.switchback and lay.carry == 1
    route = T.corridor_route(cor, rooms)
    hw = cor.width / 2
    x0, y0, x1, y1 = lay.stairwell
    c = lay.start[1] if lay.along_x else lay.start[0]
    lo, hi = (y0, y1) if lay.along_x else (x0, x1)
    assert lo >= c + hw - EPS or hi <= c - hw + EPS
    for k, ((ax, ay), (bx, by)) in enumerate(zip(route.waypoints,
                                                 route.waypoints[1:])):
        if k == lay.carry:
            continue
        leg = (min(ax, bx) - hw, min(ay, by) - hw,
               max(ax, bx) + hw, max(ay, by) + hw)
        assert _overlap_area(lay.stairwell, leg) == 0.0


def test_cramped_leg_falls_back_to_stretched_stair():
    """A leg too short for two lanes builds the hand-count stair over it."""
    spec = stair_spec(30.0, 8.0, 40.0)
    lay = stair_layout(spec.corridors[0], {r.id: r for r in spec.rooms})
    assert lay.cramped and lay.lane < MIN_LANE
    ref = dataclasses.replace(spec, corridors=[
        dataclasses.replace(spec.corridors[0], steps=lay.plan.risers)])
    a = build_mesh(spec).to_ter("s")
    b = build_mesh(ref).to_ter("s")
    assert [(v.x, v.y, v.z) for v in a.vertices] == \
        [(v.x, v.y, v.z) for v in b.vertices]


# ---------------------------------------------------------------------------
# UVs: step 3's wall convention (tests/test_wall_uvs.py) on treads and risers
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("spec", [
    stair_spec(10.0, 60.0), stair_spec(-30.0, 40.0, *HUMAN, along_x=False),
    stair_spec(30.0, 40.0, *HUMAN, reverse=True),
    stair_spec(40.0, 100.0, 30.0, jog=90.0)],
    ids=["straight", "switchback-y-down", "switchback-reverse", "z-route"])
def test_stair_uvs_follow_the_wall_convention(spec):
    from generators.covered import WORLD, floor_grids

    ter = build_mesh(spec).to_ter(spec.name)
    scale = 0.01                         # the default materials' 100 u repeat
    # A floor's grid is the world's, or a built room's from its wall corner (S-292).
    origins = [np.array(o) for o in (WORLD, *floor_grids(spec).values())]
    for p in ter.polygons:
        vs = [ter.vertices[i] for i in (p.v1, p.v2, p.v3)]
        n = np.array([vs[0].nx, vs[0].ny, vs[0].nz])
        P = np.array([[v.x, v.y, v.z] for v in vs])
        UV = np.array([[v.u, v.v] for v in vs])
        if n[2] > 0.5:
            assert any(UV == pytest.approx(np.c_[P[:, 0] - ox, -(P[:, 1] - oy)] * scale)
                       for ox, oy in origins), (P, UV)
        elif n[2] < -0.5:
            assert UV == pytest.approx(P[:, :2] * scale)
        else:
            e1, e2 = P[1] - P[0], P[2] - P[0]
            G = np.array([[e1 @ e1, e1 @ e2], [e1 @ e2, e2 @ e2]])
            if abs(np.linalg.det(G)) < 1e-9:
                continue

            def grad(vals):
                k = np.linalg.solve(G, [vals[1] - vals[0], vals[2] - vals[0]])
                return k[0] * e1 + k[1] * e2

            right = np.cross(-n, [0.0, 0.0, 1.0])
            right /= np.linalg.norm(right)
            assert grad(UV[:, 1]) @ [0, 0, 1] == pytest.approx(-scale, abs=1e-6)
            assert grad(UV[:, 0]) @ right == pytest.approx(scale, abs=1e-6)


# ---------------------------------------------------------------------------
# Task 2's gate on the built mesh
# ---------------------------------------------------------------------------
#
# Every verdict is on the corridor as the layout asks for it (steps ==
# AUTO_STAIRS); the gate finds the stair through ``stair_layout``.

def gate_verdicts(spec, ter=None):
    rooms = {r.id: r for r in spec.rooms}
    cor = spec.corridors[0]
    ter = ter or build_mesh(spec).to_ter(spec.name)
    surf = build_walk_surface(ter, AGENT)
    oracle = T.classify_corridor(cor, AGENT, rooms)
    mesh = T.check_connector(surf, cor, rooms, AGENT)
    cont = T.corridor_continuity(surf, spec, AGENT)[0]
    return oracle, mesh, cont


def assert_gate_passes(spec):
    lay = stair_layout(spec.corridors[0], {x.id: x for x in spec.rooms})
    (ok, why), mesh, cont = gate_verdicts(spec)
    assert ok, why
    assert mesh.ok, mesh.reason
    assert mesh.kind == "stair"
    assert len(mesh.risers) == lay.plan.risers
    assert all(abs(abs(r) - lay.plan.riser) < 1e-3 for r in mesh.risers)
    assert cont.connected, cont.reason


@pytest.mark.parametrize("rise,reverse", [(50.0, False), (50.0, True)],
                         ids=["up", "down"])
def test_gate_asks_a_planned_stair_for_its_full_height(rise, reverse, monkeypatch):
    """The gate asks a planned stair for the corridor's full height over every
    tread, walked up or down, its edges too (step 131, S-131-Req-2; it asked
    only the player's before, so a stair walked down passed with a riser less
    at each flight's foot). The built stair has it to the float tolerance; a
    demand half a unit over it fails "no headroom", and the spec's oracle,
    which judges no mesh, still passes it."""
    spec = stair_spec(rise, 60.0, *HUMAN, reverse=reverse)
    cor = spec.corridors[0]
    (ok, why), mesh, _ = gate_verdicts(spec)
    assert ok and mesh.ok, (why, mesh.reason)
    assert mesh.min_headroom >= cor.height - T.HEAD_TOL
    monkeypatch.setattr(T, "HEAD_TOL", -0.5)
    _, mesh, _ = gate_verdicts(spec)
    assert not mesh.ok and mesh.reason.startswith("no headroom"), mesh.reason
    assert "corridor's height" in mesh.reason


@settings(max_examples=scaled(30), deadline=None)
@given(
    rise=st.floats(1.0, 60.0).flatmap(lambda m: st.sampled_from([m, -m])),
    run=st.floats(12.0, 240.0),
    width=st.floats(12.0, 50.0),
    along_x=st.booleans(),
    reverse=st.booleans(),
    jog=st.sampled_from([0.0, 0.0, 70.0, -90.0, 160.0]),
)
@example(rise=40.0, run=200.0, width=40.0, along_x=True, reverse=False, jog=0.0)
@example(rise=30.0, run=20.0, width=40.0, along_x=True, reverse=False, jog=0.0)
@example(rise=-30.0, run=20.0, width=40.0, along_x=False, reverse=True, jog=0.0)
@example(rise=60.0, run=100.0, width=20.0, along_x=True, reverse=False, jog=90.0)
def test_gate_passes_planned_stairs(rise, run, width, along_x, reverse, jog):
    """Straight (compact flight on any leg) and switchback, on straight and
    Z routes, up and down: all three gate checks pass the built stair."""
    spec = stair_spec(rise, run, width, along_x=along_x, reverse=reverse,
                      jog=jog)
    lay = stair_layout(spec.corridors[0], {r.id: r for r in spec.rooms})
    assume(lay is not None and not lay.cramped)
    if lay.stairwell:
        assume(not any(_overlap_area(lay.stairwell, r)
                       for r in _room_rects(spec.rooms)))
    assert_gate_passes(spec)


def test_gate_fails_a_switchback_with_no_landing():
    """The gate isn't vacuous: cut the landing out of a built switchback and
    the connector walk and continuity both report the gap."""
    spec = stair_spec(30.0, 40.0, *HUMAN)
    lay = stair_layout(spec.corridors[0], {r.id: r for r in spec.rooms})
    assert lay.plan.switchback and not lay.tower
    (lx, ly), (mx, my) = lay.path[2], lay.path[3]   # across the far landing
    s2 = sum(math.dist(p, q) for p, q in zip(lay.path[:2], lay.path[1:3]))
    zm = profile_z(lay, s2 + math.dist(lay.path[2], lay.path[3]) / 2)   # its height
    ter = build_mesh(spec).to_ter(spec.name)
    keep = []
    for p in ter.polygons:
        vs = [ter.vertices[i] for i in (p.v1, p.v2, p.v3)]
        cx = sum(v.x for v in vs) / 3
        cy = sum(v.y for v in vs) / 3
        landing = (all(abs(v.z - zm) < 1e-6 for v in vs) and vs[0].nz > 0.5
                   and min(lx, mx) - 6 <= cx <= max(lx, mx) + 6
                   and min(ly, my) - 6 <= cy <= max(ly, my) + 6)
        if not landing:
            keep.append(p)
    assert len(keep) < len(ter.polygons)
    ter.polygons = keep
    (ok, _), mesh, cont = gate_verdicts(spec, ter)
    assert ok                                   # the spec itself is fine
    assert not mesh.ok and "gap" in mesh.reason, mesh.reason
    assert not cont.connected


@pytest.mark.parametrize("spec", [
    stair_spec(40.0, 200.0), stair_spec(30.0, 40.0, *HUMAN),
    stair_spec(-60.0, 100.0, 20.0, along_x=False, jog=90.0),
    stair_spec(102.0, 60.0, *HUMAN), stair_spec(72.0, 300.0, *HUMAN)],
    ids=["compact-long-leg", "switchback", "switchback-z-down",
         "five-flights-folded", "three-flights-straight"])
def test_crossing_check_reads_the_stair_floor(spec):
    """``_route_floor_z_at`` (the corridor-crossing check's own-tube test)
    puts every floor face of the built stair within a riser of its height."""
    rooms = {r.id: r for r in spec.rooms}
    cor = spec.corridors[0]
    lay = stair_layout(cor, rooms)
    route = T.corridor_route(cor, rooms)
    mesh = Mesh(spec)
    rects = _room_rects(spec.rooms)
    checked = 0
    for tri in mesh.floors:
        c = tri.mean(axis=0)
        if any(x0 <= c[0] <= x1 and y0 <= c[1] <= y1
               for x0, y0, x1, y1 in rects):
            continue
        z = T._route_floor_z_at(route, cor, c[0], c[1], lay, c[2])
        assert abs(z - c[2]) <= lay.plan.riser + EPS, (c, z)
        checked += 1
    assert checked > 10


def test_two_stairs_out_of_one_wall_keep_a_pier_apart():
    """Cave graph dramatic 28 rooms, seed 1752055716 (task 2): the bigger stairwells moved
    two stairs onto room_24's east wall with abutting doors (378-396 and 396-414), and the
    floor's edge across both was an open seam in the gate. ``layout._clash_3d`` let two
    corridors sharing a room touch there; it now keeps their doors on one of its walls a
    width and a pier apart (``_doors_clash``), as the Bridge straightening does."""
    import itertools

    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from generators.layout import LayoutGenerator

    plan = ZonePlan.from_controls({"zone_type": "dungeon", "room_count": 28, "verticality": "dramatic",
                                   "layout": "graph", "dungeon_theme": "cave"}, [])
    plan.name = "dais"
    spec = plan_to_spec(plan, seed=1752055716, warnings=[])
    for r in spec.rooms:
        cs = [c for c in spec.corridors if r.id in (c.from_room, c.to_room)]
        for a, b in itertools.combinations(cs, 2):
            assert not LayoutGenerator._doors_clash(a, b, r), (r.id, a.id, b.id)


# ---------------------------------------------------------------------------
# Spiral stairs (step 38 task 3)
# ---------------------------------------------------------------------------

# A kobold's 44 u climb (six flights of 7-8 u under its 12.5 u corridor) on a
# Z-route whose middle jog carries it, the rooms 100 u apart: its (short)
# tower's stairwell would lie over a room, a spiral's square doesn't. Since
# step 126 a spiral turns more than once where every turn clears the one under
# it: this one twice; a human's 102 u climb four times.
KOBOLD = (15.0, 12.5)
SPIRALS = [stair_spec(44.0, 100.0, *KOBOLD, jog=60.0),
           stair_spec(44.0, 100.0, *KOBOLD, along_x=False, reverse=True, jog=60.0),
           stair_spec(44.0, 100.0, *KOBOLD, reverse=True, jog=-60.0),
           stair_spec(44.0, 100.0, *KOBOLD, along_x=False, jog=-60.0)]
TALL_SPIRALS = [stair_spec(102.0, 100.0, *HUMAN, jog=70.0),
                stair_spec(-102.0, 100.0, *HUMAN, along_x=False, reverse=True, jog=-70.0)]


@pytest.mark.parametrize("spec", SPIRALS, ids=["up", "down-y", "down-jog", "up-y-jog"])
def test_spiral_built_as_planned_and_passes_the_gate(spec):
    """A six-flight climb on a Z-route whose tower stairwell would lie over a
    room turns round a newel instead, twice round (step 126): built as planned
    (risers, treads, landings, headroom, walls: ``check_stair``), and all
    three gate checks pass it."""
    lay = check_stair(spec)
    assert lay.spiral and lay.plan.flights == 6
    assert lay.turns == 2 and lay.tower
    assert lay.plan.flight_rise <= 12.0 + EPS
    assert_gate_passes(spec)


@pytest.mark.slow
@pytest.mark.parametrize("spec", TALL_SPIRALS, ids=["up", "down-y"])
def test_a_tall_spiral_turns_four_times(spec):
    """A human's 102 u climb as a spiral turns four times round in a 42 u
    square (stock's spirals: 46 u at p50, 55 at p90), built as planned and
    through the gate."""
    lay = check_stair(spec)
    assert lay.spiral and lay.turns == 4 and 2 * lay.half == pytest.approx(42.0)
    assert_gate_passes(spec)


@pytest.mark.parametrize("spec", [SPIRALS[0], SPIRALS[1], TALL_SPIRALS[0]],
                         ids=["up", "down-y", "tall"])
def test_spiral_has_headroom_over_every_floor(spec):
    """Headroom, read directly over a grid on the stairwell (not only along
    the walk): every point of the stair's floor has the corridor's height
    clear over it, up to a ceiling under the floor a turn over it (step 126:
    a spiral of more than one turn is a tower), and some points hold a floor
    for every turn."""
    lay = stair_layout(spec.corridors[0], {r.id: r for r in spec.rooms})
    mesh = Mesh(spec)
    x0, y0, x1, y1 = lay.stairwell
    G = np.array([(x, y) for x in np.arange(x0 + 0.37, x1, 1.5)
                  for y in np.arange(y0 + 0.41, y1, 1.5)])
    fin, fz = mesh.heights(G, mesh.floors)
    cin, cz = mesh.heights(G, mesh.lids)
    seen = most = 0
    for i in range(len(G)):
        floors = np.unique(np.round(fz[i][fin[i]], 6))
        if not len(floors):
            continue                          # the newel
        most = max(most, len(floors))
        for lo, hi in zip(floors, list(floors[1:]) + [np.inf]):
            over = cz[i][cin[i] & (cz[i] > lo + 1e-6)]
            assert over.min() - lo >= spec.corridors[0].height - EPS, (G[i], lo)
            assert over.min() < hi, (G[i], lo, hi)        # a lid under the next floor
        seen += 1
    assert seen > 100 and most >= lay.turns


def test_spiral_where_the_switchback_overlaps_or_at_stock_share():
    """A spiral is chosen where every Switchback stairwell overlaps the rooms
    or the route's other legs, or where ``spiral_pick`` draws it (stock's
    share of stairs, step 126) and its square overlaps nothing: on a straight
    route nothing lies beside the leg, so a climb too long for it in a line
    is a spiral just where the draw falls. Over many routes the draw falls at
    its share, which with the overlap's spirals makes stock's (step 131: it
    took stock's share of the rest before, 9.8 % in all)."""
    from generators.geometry import (SPIRAL_DRAW, SPIRAL_FITS, SPIRAL_OVERLAP,
                                     SPIRAL_SHARE, spiral_pick)
    from generators.routing import corridor_route
    kinds = set()
    for rise, run in ((72.0, 100.0), (100.0, 60.0), (-50.0, 60.0), (72.0, 82.0),
                      (100.0, 95.0), (-50.0, 50.0), (72.0, 110.0), (-50.0, 66.0)):
        spec = stair_spec(rise, run, *HUMAN)
        rooms = {r.id: r for r in spec.rooms}
        lay = stair_layout(spec.corridors[0], rooms)
        pick = spiral_pick(corridor_route(spec.corridors[0], rooms).waypoints)
        assert lay.plan.switchback and lay.spiral == pick, (rise, run)
        kinds.add(lay.spiral)
    assert kinds == {True, False}
    draws = [spiral_pick([(0.0, 0.0), (x * 0.7, 3.0 * x)]) for x in range(4000)]
    assert abs(sum(draws) / len(draws) - SPIRAL_DRAW) < 0.015
    assert SPIRAL_DRAW < SPIRAL_SHARE
    total = SPIRAL_OVERLAP + (1 - SPIRAL_OVERLAP) * SPIRAL_FITS * SPIRAL_DRAW
    assert total == pytest.approx(SPIRAL_SHARE)


@pytest.mark.slow
def test_a_spiral_never_overlaps_its_own_legs():
    """The layout clears a stairwell of the rooms only, so a spiral's square over its own
    route's other legs rose through that leg's floor (warren, rough, 14 rooms, moderate,
    seed 8: corr_11's spiral under its first leg out of room_11, 0.2 u of headroom on the
    gate). Every spiral keeps off its own legs (a touch under ``LEG_TOUCH`` aside). Since
    step 117's real flights a spiral's walk is longer and its square bigger, so spirals are
    rarer (30 rooms, seeds 1-40: 4 of 217 stairs -> 1 of 213); the Z-route ``SPIRALS``
    join the sample."""
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from generators.geometry import LEG_TOUCH, _overlap_depth
    from generators.routing import corridor_route

    def specs():
        yield plan_to_spec(ZonePlan(name="w11", zone_type="dungeon", room_count=14, layout="graph",
                                    walls="rough", features="none", dungeon_theme="warren",
                                    verticality="moderate").validate(), seed=8)
        for seed in range(1, 21):
            plan = ZonePlan.from_controls({"zone_type": "dungeon", "room_count": 30}, [])
            yield plan_to_spec(plan, seed=seed, warnings=[])
        yield from SPIRALS

    spirals = 0
    for spec in specs():
        rooms = {r.id: r for r in spec.rooms}
        for cor in spec.corridors:
            lay = stair_layout(cor, rooms)
            if lay is None or not lay.spiral:
                continue
            spirals += 1
            wps = corridor_route(cor, rooms).waypoints
            hw = cor.width / 2
            for k in range(len(wps) - 1):
                if k == lay.carry:
                    continue
                (ax, ay), (bx, by) = wps[k], wps[k + 1]
                leg = (min(ax, bx) - hw, min(ay, by) - hw, max(ax, bx) + hw, max(ay, by) + hw)
                assert _overlap_depth(lay.stairwell, leg) <= LEG_TOUCH, (spec.seed, cor.id, k)
    assert spirals >= 3


def _stairs(spec):
    """Every planned stair of ``spec`` with a stairwell: (corridor, layout, route)."""
    from generators.routing import corridor_route
    rooms = {r.id: r for r in spec.rooms}
    for cor in spec.corridors:
        lay = stair_layout(cor, rooms)
        if lay is not None and lay.stairwell is not None:
            yield cor, lay, corridor_route(cor, rooms)


@pytest.mark.parametrize("kind,vert,n,seed", [
    ("raced", "dramatic", 16, 2035), ("raceless", "moderate", 16, 2022),
    ("raceless", "moderate", 24, 2035)])
def test_a_stacked_stairwell_keeps_off_its_own_legs(kind, vert, n, seed):
    """Step 130 (P-2-46): three intrusion Graph builds failed the gate's corridor continuity,
    each on a stair tower whose Z-route jog was too short to fold beside clear of the legs
    either end (raced dramatic 16 seed 2035 corr_16, race-less moderate 16 seed 2022 corr_14,
    race-less moderate 24 seed 2035 corr_27): the leg out of the jog ran beside the flights
    9 u into the stairwell, 3-5 u of headroom over them. A stacked build's stair route
    (``LayoutGenerator._make_shape``) is now blocked where its stairwell overlaps its own
    route's other legs, so another route is taken. Every stair keeps off its legs (a touch
    under ``LEG_TOUCH`` aside, as a spiral's square)."""
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from generators.geometry import LEG_TOUCH, _overlap_depth

    races = {"raced": [{"purpose": "fortress", "race": "giant"},
                       {"purpose": "warren", "race": "goblin"}],
             "raceless": [{"purpose": "fortress"}, {"purpose": "warren"}]}
    plan = ZonePlan.from_controls({"zone_type": "dungeon", "room_count": n, "verticality": vert,
                                   "layout": "graph", "districts": True,
                                   "district_relationship": "intrusion",
                                   "district_plan": races[kind]}, [])
    spec = plan_to_spec(plan, seed=seed, warnings=[])
    stairs = 0
    for cor, lay, route in _stairs(spec):
        stairs += 1
        wps, hw = route.waypoints, cor.width / 2
        for k in range(len(wps) - 1):
            if k == lay.carry:
                continue
            (ax, ay), (bx, by) = wps[k], wps[k + 1]
            leg = (min(ax, bx) - hw, min(ay, by) - hw, max(ax, bx) + hw, max(ay, by) + hw)
            assert _overlap_depth(lay.stairwell, leg) <= LEG_TOUCH, (cor.id, k)
    assert stairs


@pytest.mark.slow
def test_a_stairwell_keeps_off_its_own_rooms_walls():
    """Step 130 (P-2-49): cave dramatic 30 rooms seed 17 failed the gate with an open seam in
    room_10: corr_20's stair tower stood 0.007 u off room_10's west wall, and the gate reads
    faces within ``OUTLINE_TOL`` of a room's wall as the room's own, so the stairwell's side
    walls were seams in it. A stacked build's stairwell now keeps ``_ROOM_TOUCH`` off its own
    rooms' walls as every piece keeps off a third room's (``LayoutGenerator._make_shape``)."""
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from generators.layout import _ROOM_TOUCH

    plan = ZonePlan.from_controls({"zone_type": "dungeon", "room_count": 30,
                                   "verticality": "dramatic", "dungeon_theme": "cave"}, [])
    plan.name = "feeds"
    spec = plan_to_spec(plan, seed=17, warnings=[])
    for cor, lay, _route in _stairs(spec):
        x0, y0, x1, y1 = lay.stairwell
        for r in spec.rooms:
            (a, b, _), (c, d, _) = r.bounds
            ox, oy = min(x1, c) - max(x0, a), min(y1, d) - max(y0, b)
            for gap, lateral in ((-ox, oy), (-oy, ox)):
                assert not (lateral > 0 and -1e-6 <= gap < _ROOM_TOUCH), (cor.id, r.id, gap)


# ---------------------------------------------------------------------------
# Built wells (step 178, S-178-Req-1)
# ---------------------------------------------------------------------------

WELL_SPECS = [
    pytest.param((30.0, 40.0, *HUMAN), {}, id="switchback"),
    pytest.param((102.0, 60.0, *HUMAN), {}, id="tower"),
    pytest.param((-72.0, 40.0, *HUMAN), dict(along_x=False, reverse=True), id="tower-down-y"),
]


def _cross_lane_drops(spec, lay):
    """The gate's drops (``find_drops``, every face its own component, so no walk
    hides one) that fall across the plane between the stair's lanes, in its
    stairwell: (upper face, lower face, fall)."""
    mesh = Mesh(spec)
    surf = build_walk_surface(mesh.ter, AGENT)
    drops = T.find_drops(surf, AGENT, np.arange(len(surf.faces)))
    um = lane_edges(lay)[1]
    ax = 0 if lay.along_x else 1
    c = surf.centroids
    x0, y0, x1, y1 = lay.stairwell

    def inside(f):
        return x0 < c[f, 0] < x1 and y0 < c[f, 1] < y1

    return [(u, low, float(c[u, 2] - c[low, 2])) for u, lows in drops.items() for low in lows
            if inside(u) and inside(low) and (c[u, ax] - um) * (c[low, ax] - um) < 0]


@pytest.mark.parametrize("well", ["walled", "railed", "open"])
@pytest.mark.parametrize("args,kw", WELL_SPECS)
def test_each_well_builds_and_passes_the_gate(well, args, kw, monkeypatch):
    """Step 178 (S-178-Req-1): a Switchback or tower draws its well walled (step
    140's divider), railed or open. Each builds as planned (floors, risers,
    headroom, every drop walled but the open well's) and passes all three gate
    checks. Walled keeps the divider's thickness; railed and open lay the lanes
    side by side. Only the open well lets the player step off the upper lane
    onto the lower, and the gate's drop pass reads every such fall (each a
    corridor's height at most, the lanes one walk, so nothing is stranded)."""
    import generators.geometry as geo
    import generators.shapes.stairs as stairs
    monkeypatch.setattr(geo, "well_pick", lambda waypoints: well)
    monkeypatch.setattr(stairs, "well_pick", lambda waypoints: well)    # stair_layout reads its own
    spec = stair_spec(*args, **kw)
    cor = spec.corridors[0]
    lay = check_stair(spec)
    assert lay.well == well and lay.plan.switchback and not lay.spiral
    assert (lay.divider > 0) == (well == "walled")
    assert_gate_passes(spec)
    fell = check_walls(Mesh(spec), spec, lay)
    drops = _cross_lane_drops(spec, lay)
    if well == "open":
        assert fell and drops
        assert max(f for _, _, f in drops) < cor.height
    else:
        assert not fell and not drops


@pytest.mark.parametrize("args,kw", WELL_SPECS)
def test_a_railed_well_is_a_rail_over_the_higher_lane(args, kw, monkeypatch):
    """A railed well's rail stands ``RAIL_H`` (4.25 u for a human, stock's 4-4.5
    u) over the higher of the two floors it parts, no more than a riser higher
    (step 322: it slopes with the stair): across the plane
    between the lanes, a step at knee height over the higher floor meets it
    everywhere, and where the lanes' spaces meet, a step just over the rail
    crosses no wall. Two floors of one height are never railed (step 497), whether
    or not one face spans both lanes, so the walk turns from one lane to the other
    (a railed well railed its landing across the middle before step 322, which the
    client can't step over); the gate walks the stair from end to end."""
    import generators.geometry as geo
    import generators.shapes.stairs as stairs
    from generators.geometry import RAIL_H, corridor_body_h
    monkeypatch.setattr(geo, "well_pick", lambda waypoints: "railed")
    monkeypatch.setattr(stairs, "well_pick", lambda waypoints: "railed")    # stair_layout's own
    spec = stair_spec(*args, **kw)
    cor = spec.corridors[0]
    lay = stair_layout(cor, {r.id: r for r in spec.rooms})
    rail = RAIL_H * corridor_body_h(cor.height)
    assert 4.0 <= rail <= 4.5                   # a human's corridor
    mesh = Mesh(spec)
    um = lane_edges(lay)[1]
    x0, y0, x1, y1 = lay.stairwell
    lo_v, hi_v = (y0, y1) if lay.along_x else (x0, x1)
    over = blocked = turns = 0
    for v in np.arange(lo_v + 0.37, hi_v, 0.9):
        a = np.array(_uv(lay, um - 0.4, v))
        b = np.array(_uv(lay, um + 0.4, v))
        fa = mesh.heights(a[None], mesh.floors)
        fb = mesh.heights(b[None], mesh.floors)
        ca = mesh.heights(a[None], mesh.ceils)
        cb = mesh.heights(b[None], mesh.ceils)
        for za in fa[1][0][fa[0][0]]:
            for zb in fb[1][0][fb[0][0]]:
                top = max(za, zb)
                lid_a = ca[1][0][ca[0][0] & (ca[1][0] > za + 1e-6)].min()
                lid_b = cb[1][0][cb[0][0] & (cb[1][0] > zb + 1e-6)].min()
                if top + 1.0 >= min(lid_a, lid_b):
                    continue                # the lanes' spaces don't meet here
                if abs(za - zb) < 1e-6:
                    assert not crosses_wall(mesh, a, b, za + 1.0), (v, za)
                    turns += 1              # floors of one height: open
                    continue
                assert crosses_wall(mesh, a, b, top + 1.0), (v, za, zb)
                blocked += 1
                # Over a flight the rail slopes with the stair (step 322), up to a
                # riser over ``rail`` at a tread's far end.
                clear_z = top + rail + lay.plan.riser + 1.0
                if clear_z < min(lid_a, lid_b) - 1e-6:
                    assert not crosses_wall(mesh, a, b, clear_z), (v, za, zb)
                    over += 1
    assert blocked and over and turns
    assert_gate_passes(spec)


@pytest.mark.parametrize("args,kw", WELL_SPECS)
def test_a_real_rail_stands_on_its_panel_and_the_gate_cant_cross_it(args, kw, monkeypatch):
    """Step 322 (S-322-Req-1), step 497: a railed well's rail is drawn solid on the plane
    between the lanes, and the panel in it (``RAIL_CLEAR``) is solid and never drawn. The
    walk gate joins a floor of one lane to the other's only where the two are of one height,
    where no rail stands (its seams and its drops)."""
    import generators.geometry as geo
    import generators.shapes.stairs as stairs
    from generators.geometry import RAIL_CLEAR
    monkeypatch.setattr(geo, "well_pick", lambda waypoints: "railed")
    monkeypatch.setattr(stairs, "well_pick", lambda waypoints: "railed")    # stair_layout's own
    spec = stair_spec(*args, **kw)
    cor = spec.corridors[0]
    lay = stair_layout(cor, {r.id: r for r in spec.rooms})
    mesh = Mesh(spec)
    ter = mesh.ter
    um = lane_edges(lay)[1]
    ax = 0 if lay.along_x else 1
    clear = {m.index for m in ter.materials if m.name == RAIL_CLEAR}
    assert len(clear) == 1
    mat = np.array([p.material for p in ter.polygons])
    # The panel: solid, clear, on the plane where it is upright; the rest of it is the ridge.
    panel = np.isin(mat, list(clear))
    upright = panel & (np.abs(mesh.normals[:, 2]) < 1e-6)
    assert upright.any() and mesh.solid[panel].all()
    assert np.allclose(mesh.tris[upright][:, :, ax], um)
    # The rail as drawn: solid faces off the plane, within the coping's width of it.
    off = np.abs(mesh.tris[:, :, ax] - um)
    drawn = mesh.solid & ~panel & (off.max(axis=1) > 1e-6) \
        & (off.max(axis=1) <= rail_half_width(cor) + 1e-6)
    assert drawn.any()
    # The gate: no seam and no drop joins a floor of one lane to the other's at another height.
    surf = build_walk_surface(ter, AGENT)
    c = surf.centroids
    x0, y0, x1, y1 = lay.stairwell

    def lane(f):
        tri = surf.verts[surf.faces[f]]
        if not (x0 < c[f, 0] < x1 and y0 < c[f, 1] < y1):
            return 0
        if tri[:, ax].min() < um - 1e-6 and tri[:, ax].max() > um + 1e-6:
            return 0                    # one face on both lanes
        return -1 if c[f, ax] < um else 1

    def crosses(f, g):
        rise = abs(c[f, 2] - c[g, 2])
        if lane(f) * lane(g) >= 0 or rise <= 1e-3:
            return False
        # Two faces that only meet at a corner go round the end of the rail, through
        # the open part where the lanes are of one height: a step, not a way over it.
        along = [surf.verts[surf.faces[i]][:, 1 - ax] for i in (f, g)]
        shared = min(along[0].max(), along[1].max()) - max(along[0].min(), along[1].min())
        return shared > 1e-3 or rise > AGENT.max_step_up

    for f, nbrs in surf.adjacency.items():
        for g in nbrs:
            assert not crosses(f, g), (f, g)
    drops = T.find_drops(surf, AGENT, np.arange(len(surf.faces)))
    for f, lows in drops.items():
        for g in lows:
            assert not crosses(f, g), ("drop", f, g)


TROLL = (26.0, 22.0)


@pytest.mark.parametrize("args,kw", WELL_SPECS + [
    pytest.param((80.0, 60.0, *TROLL), {}, id="troll-tower"),
    pytest.param((110.0, 150.0, *GIANT), {}, id="giant-switchback"),
    pytest.param((380.0, 200.0, *GIANT), {}, id="giant-tower"),
])
def test_an_open_well_falls_no_further_than_a_safe_fall(args, kw, monkeypatch):
    """Step 193 (S-193-Req-1): an open well falls no further than ``SAFE_FALL``,
    the deepest fall the client charges nothing for whatever the load. A human's
    open well (``well_drop`` within it) stays open. Step 225 (S-225-Req-1): one
    that would fall past it opens only over the floor pairs within it and rails
    the rest (``rail_over``) where those are most of its opening (a troll's
    tower), and is walled or railed (``closed_well_pick``) where they are not (a
    giant's, up to 48 u). The gate's falls across the plane are never deeper
    than ``well_drop``, and as built never past ``SAFE_FALL``."""
    import generators.geometry as geo
    import generators.shapes.flights as flights
    import generators.shapes.stairs as stairs
    from generators.geometry import (SAFE_FALL, closed_well_pick, corridor_route,
                                     well_drop, well_gaps, well_opening)
    monkeypatch.setattr(geo, "well_pick", lambda waypoints: "open")
    monkeypatch.setattr(stairs, "well_pick", lambda waypoints: "open")    # stair_layout's own
    spec = stair_spec(*args, **kw)
    cor = spec.corridors[0]
    rooms = {r.id: r for r in spec.rooms}
    with monkeypatch.context() as m:                 # the same stair left open
        m.setattr(geo, "SAFE_FALL", float("inf"))
        m.setattr(flights, "SAFE_FALL", float("inf"))    # _part_open reads its own
        m.setattr(stairs, "SAFE_FALL", float("inf"))     # and _layout_stair its own
        open_lay = stair_layout(cor, rooms)
        assert open_lay.well == "open" and open_lay.rail_over == float("inf")
        drop = well_drop(open_lay, cor.width / 2, cor.height)
        gaps = well_gaps(open_lay, cor.width / 2, cor.height)
        falls = [f for _, _, f in _cross_lane_drops(spec, open_lay)]
        assert falls and max(falls) <= drop + 1e-6
    giant = cor.height > 2 * TROLL[1]
    part = not giant and drop > SAFE_FALL
    assert (drop > SAFE_FALL) == (giant or part) == (max(falls) > SAFE_FALL)
    assert part == (args[2:] == TROLL)
    safe = well_opening(gaps, SAFE_FALL)
    assert (safe >= well_opening(gaps) / 2) == (not giant)
    lay = stair_layout(cor, rooms)
    closed = closed_well_pick(corridor_route(cor, rooms).waypoints)
    assert lay.well == (closed if giant else "open")
    assert lay.rail_over == (SAFE_FALL if part else float("inf"))
    assert well_drop(lay, cor.width / 2, cor.height) <= SAFE_FALL
    assert_gate_passes(spec)
    falls = [f for _, _, f in _cross_lane_drops(spec, lay)]
    assert max(falls, default=0.0) <= SAFE_FALL
    assert bool(falls) == (not giant)
    if part:
        check_stair(spec)                            # every other drop walled


def _uv(lay, u, v):
    return (u, v) if lay.along_x else (v, u)


def test_wells_drawn_at_stock_share():
    """The draw (``well_pick``) falls at stock's share of walled, railed and open
    wells (step 177's survey, ``styles/dungeon.json`` ``stair_wells``), on its own
    key: it doesn't follow the spiral draw."""
    from generators.geometry import WELL_SHARE, spiral_pick, well_pick
    assert sum(WELL_SHARE.values()) == pytest.approx(1.0)
    assert WELL_SHARE["walled"] == pytest.approx(0.66, abs=0.02)
    assert WELL_SHARE["railed"] == pytest.approx(0.09, abs=0.02)
    assert WELL_SHARE["open"] == pytest.approx(0.26, abs=0.02)
    routes = [[(0.0, 0.0), (x * 0.7, 3.0 * x)] for x in range(6000)]
    draws = [well_pick(r) for r in routes]
    for kind, share in WELL_SHARE.items():
        assert abs(draws.count(kind) / len(draws) - share) < 0.015, kind
    spirals = [d for d, r in zip(draws, routes) if spiral_pick(r)]
    assert abs(spirals.count("walled") / len(spirals) - WELL_SHARE["walled"]) < 0.1


@pytest.mark.parametrize("spec", [SPIRALS[0], SPIRALS[1]], ids=["up", "down-y"])
def test_the_underside_of_a_spiral_is_the_walls_stone_and_unbroken(spec):
    """S-493-Req-7: the wedges' ceilings wear the wall's picture, relaxed from the foot to the
    top: no triangle's picture is cut from its neighbour's, none drawn out by over a fifth."""
    lay = stair_layout(spec.corridors[0], {r.id: r for r in spec.rooms})
    mb = build_mesh(spec)
    x0, y0, x1, y1 = lay.stairwell
    lids = []
    for p in mb.polygons:
        vs = [mb.vertices[i] for i in (p.v1, p.v2, p.v3)]
        c = np.array([(v.x, v.y, v.z) for v in vs])
        n = np.cross(c[1] - c[0], c[2] - c[0])
        mx, my = c[:, :2].mean(axis=0)
        if x0 < mx < x1 and y0 < my < y1 and n[2] < -1e-6 * np.linalg.norm(n):
            lids.append((p.material, c, np.array([(v.u, v.v) for v in vs])))
    wall = mb.material_id(spec.materials[spec.corridors[0].wall_material])
    assert lids and {m for m, _, _ in lids} == {wall}

    edges, joined = {}, 0
    for _, corners, places in lids:
        keys = [tuple(np.round(c, 2)) for c in corners]
        for i, j in ((0, 1), (1, 2), (2, 0)):
            if keys[i] == keys[j]:
                continue
            ends = sorted([(keys[i], tuple(places[i])), (keys[j], tuple(places[j]))])
            first = edges.setdefault((ends[0][0], ends[1][0]), ends)
            if first is not ends:
                joined += 1
                assert np.allclose([p for _, p in first], [p for _, p in ends], atol=2e-4)
    assert joined > len(lids) / 2

    scale = mb._uv_scale[wall]
    worst = 0.0
    for _, corners, places in lids:
        e1, e2 = (corners[1] - corners[0]) * scale, (corners[2] - corners[0]) * scale
        n = np.cross(e1, e2)
        # A needle narrower than 0.05 u shows no picture: where the newel's points all but meet.
        longest = max(np.linalg.norm(e1), np.linalg.norm(e2), np.linalg.norm(e2 - e1))
        if np.linalg.norm(n) < 0.05 * scale * longest:
            continue
        along = e1 / np.linalg.norm(e1)
        across = np.cross(n / np.linalg.norm(n), along)
        surface = np.array([[np.linalg.norm(e1), e2 @ along], [0.0, e2 @ across]])
        picture = np.stack([places[1] - places[0], places[2] - places[0]], axis=1)
        size = np.linalg.svd(picture @ np.linalg.inv(surface), compute_uv=False)
        worst = max(worst, 1 / size.min())
    assert worst <= 1.2


@pytest.mark.parametrize("spec", [SPIRALS[0], SPIRALS[1], TALL_SPIRALS[0], TALL_SPIRALS[1]],
                         ids=["up", "down-y", "tall", "tall-down"])
def test_the_underside_of_a_spiral_turns_gently(spec):
    """S-493-Req-8: two faces of the underside that share an edge turn by 25 degrees at
    most, and it stands nowhere lower than the lid its headroom was planned by
    (``spiral_lid``)."""
    lay = stair_layout(spec.corridors[0], {r.id: r for r in spec.rooms})
    mb = build_mesh(spec)
    x0, y0, x1, y1 = lay.stairwell
    lid = spiral_lid(lay, spec.corridors[0].height)
    centre = np.array(spiral_point(lay, 0.0, 0.0))
    first = math.atan2(lay.lane, lay.half)      # the angle each doorway spans
    zero = np.array(spiral_point(lay, 0.0, 1.0)) - centre
    quarter = np.array(spiral_point(lay, math.pi / 2, 1.0)) - centre
    edges, normals, low = {}, [], 0.0
    for p in mb.polygons:
        c = np.array([(v.x, v.y, v.z) for v in (mb.vertices[p.v1], mb.vertices[p.v2],
                                                mb.vertices[p.v3])])
        n = np.cross(c[1] - c[0], c[2] - c[0])
        mx, my = c[:, :2].mean(axis=0)
        if not (x0 < mx < x1 and y0 < my < y1 and n[2] < -1e-6 * np.linalg.norm(n)):
            continue
        normals.append(n / np.linalg.norm(n))
        keys = [tuple(np.round(q, 3)) for q in c]
        for i, j in ((0, 1), (1, 2), (2, 0)):
            edges.setdefault(frozenset((keys[i], keys[j])), []).append(len(normals) - 1)
        for q in c:
            off = q[:2] - centre
            phi = math.atan2(off @ quarter, off @ zero) % (2 * math.pi)
            # The doorways' ceilings are level, not the underside.
            height = spec.corridors[0].height
            if (min(phi, 2 * math.pi - phi) < first + 1e-3
                    and min(abs(q[2] - lay.from_z - height), abs(q[2] - lay.to_z - height)) < 1e-3):
                continue
            last = 2 * math.pi * lay.turns - first + 1e-3
            turns = [lid(a) for a in (phi + 2 * math.pi * k for k in range(lay.turns)) if a <= last]
            low = min(low, q[2] - min(turns, key=lambda z: abs(q[2] - z), default=q[2]))
    pairs = [f for f in edges.values() if len(f) == 2]
    worst = max(math.degrees(math.acos(min(1.0, float(normals[a] @ normals[b])))) for a, b in pairs)
    assert len(pairs) > len(normals) / 2
    assert worst <= 25.0
    assert low >= -1e-3


def test_a_dungeons_spiral_keeps_its_headroom():
    """S-493-Req-8: the eased underside is the slab of the turn above, so it may not rise
    through that turn's treads. Cave, seed 3: a three-turn spiral with little to spare."""
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan

    plan = ZonePlan(name="sw", zone_type="dungeon", layout="graph", room_count=16,
                    dungeon_theme="cave").validate()
    spec = plan_to_spec(plan, seed=3)
    cor = next(c for c in spec.corridors if c.id == "corr_11")
    lay = stair_layout(cor, {r.id: r for r in spec.rooms})
    assert lay.spiral and lay.turns > 1
    mb = build_mesh(spec)
    x0, y0, x1, y1 = lay.stairwell
    faces = np.array([[(v.x, v.y, v.z) for v in (mb.vertices[p.v1], mb.vertices[p.v2],
                                                 mb.vertices[p.v3])] for p in mb.polygons])
    centres = faces.mean(axis=1)
    faces = faces[(centres[:, 0] > x0) & (centres[:, 0] < x1)
                  & (centres[:, 1] > y0) & (centres[:, 1] < y1)]
    normals = np.cross(faces[:, 1] - faces[:, 0], faces[:, 2] - faces[:, 0])
    treads = faces[(normals[:, 2] > 0) & (np.ptp(faces[:, :, 2], axis=1) < 1e-6)]
    weights = np.array([(a, b, 8 - a - b) for a in range(1, 7) for b in range(1, 8 - a)]) / 8
    points = np.einsum("wc,tcx->twx", weights, treads).reshape(-1, 3)
    under = faces[normals[:, 2] < -1e-6]
    a, ab, ac = under[:, 0], under[:, 1] - under[:, 0], under[:, 2] - under[:, 0]
    area = ab[:, 0] * ac[:, 1] - ab[:, 1] * ac[:, 0]
    low = math.inf
    for point in points:
        off = point[:2] - a[:, :2]
        s = (off[:, 0] * ac[:, 1] - off[:, 1] * ac[:, 0]) / area
        t = (ab[:, 0] * off[:, 1] - ab[:, 1] * off[:, 0]) / area
        z = a[:, 2] + s * ab[:, 2] + t * ac[:, 2] - point[2]
        over = z[(s >= 0) & (t >= 0) & (s + t <= 1) & (z > 1e-6)]
        low = min(low, over.min(initial=math.inf))
    assert low >= AGENT.player_height

