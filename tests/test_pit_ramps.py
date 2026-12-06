"""
tests/test_pit_ramps.py
-----------------------
Pit ramps (step 218, S-218-Req-1/2): a digging race's climb is a dug pit with a
rough ramp round its wall (``geometry._layout_pit``, ``MeshBuilder._add_pit_ramp``).

Each digging race's pit at a low, a middle and a tall rise, walked up and down,
on a U-route whose square stands clear of the rooms: built as a pit, through the
gate's three checks (the spec's oracle, the connector walk on the mesh, floor
continuity), with a lap's floor and its slab clear over every floor under it, and
no edge a player can walk off into a fall past ``SAFE_FALL`` (a lip over the
step-up stands wherever the drop would be more). The draw varies the shaft, the
ledge and the grade from route to route and round every lap; since step 239 the
rim is an oval and the path narrows and widens along the climb.
"""

import dataclasses
import math

import numpy as np
import pytest

import analyzer.traverse as T
from analyzer.traverse import AgentModel
from generators import semantics
from generators.geometry import (AUTO_STAIRS, DUG_RAMP_GRADE, MAX_SEG_RISE, PIT_ASPECT, PIT_GRADE,
                                 PIT_BREATHE, PIT_PATH_H, PIT_PATH_LEAST,
                                 PIT_SHAFT_KEEP_H, PIT_SLOPE, PIT_VOID_H,
                                 PIT_WIDTH_H, SAFE_FALL, TOWER_SLAB_H, _pit_shape,
                                 _spiral_opening, build_mesh, corridor_body_h, digging_races,
                                 digs, least_lane, pit_drop, pit_point, stair_layout)
from generators.zone_spec import CorridorSpec, RoomSpec, ZoneSpec
from tests.test_stair_geometry import Mesh, gate_verdicts

AGENT = AgentModel()
EPS = 1e-4
#: The climbs, in H: one lap, about three, and about seven.
RISES = {"low": 5.0, "middle": 12.0, "tall": 30.0}


def pit_spec(race: str, rise_h: float, reverse: bool = False) -> ZoneSpec:
    """Rooms ``a`` (floor 0) and ``b`` (floor ``rise_h`` × the race's H) side by
    side, joined by a climb the race dug on a U-route out of their north walls:
    its middle leg four fifths of a straight flight's run (so it folds), two of a
    Switchback's narrowest lanes at least. ``reverse`` runs it from ``b``."""
    H = semantics.body_height(race)
    width, height = semantics.corridor_size(race)
    rise = rise_h * H
    run = 3.0 * math.ceil(rise / 2.0)
    leg = max(0.8 * run, 2 * least_lane(width / 2, height) + 1.0)
    side = 20 * H
    spec = ZoneSpec(name="pit", zone_type="dungeon")
    a = RoomSpec("a", 0.0, 0.0, floor_z=0.0, width=side, depth=side, height=4 * H)
    b = RoomSpec("b", side + leg, 0.0, floor_z=rise, width=side, depth=side, height=4 * H)
    a.role = "entrance"
    a.open_walls = ["N"]
    b.open_walls = ["N"]
    spec.rooms = [a, b]
    pa = (side / 2 - width / 2 - 1.0, side / 2 - 2.0)
    pb = (side / 2 + leg + width / 2 + 1.0, side / 2 - 2.0)
    ends = [(pa, 0.0, "a"), (pb, rise, "b")]
    if reverse:
        ends.reverse()
    (p0, z0, r0), (p1, z1, r1) = ends
    spec.corridors = [CorridorSpec("stair", *p0, *p1, from_z=z0, to_z=z1, width=width,
                                   height=height, steps=AUTO_STAIRS, from_room=r0,
                                   to_room=r1, side="N", pit=True)]
    spec.safe_point = (0.0, 0.0, 5.0)
    return spec


def layout_of(spec):
    return stair_layout(spec.corridors[0], {r.id: r for r in spec.rooms})


CASES = [(race, rise, rev) for race in sorted(digging_races()) for rise in RISES
         for rev in (False, True)]


def test_the_races_that_dig():
    """The races whose home theme is a warren dig (``[races]``, themes.toml); the
    rest build stairs."""
    assert digging_races() == {"goblin", "kobold", "gnoll", "troll", "ogre"}
    assert digs("Goblin") and not digs("giant") and not digs("") and not digs("dragon")


def test_only_a_pit_flag_lays_a_pit():
    """The same climb with no ``pit`` flag is a built stair."""
    spec = pit_spec("goblin", RISES["middle"])
    assert layout_of(spec).pit
    spec.corridors[0] = dataclasses.replace(spec.corridors[0], pit=False)
    assert not layout_of(spec).pit


def _falls(spec, lay, mesh):
    """Every walkable edge of the pit a player can step off, as (where, drop):
    the ledge's edge by the shaft (just past its last walkable floor, the
    highest top of anything at the edge; the drop to the shaft's floor), and the
    high doorway's dividing edge (the drop to the lap under it). A drop with a
    top over the step-up between is not a fall."""
    knots = lay.pit_knots
    first = _spiral_opening(lay.lane, lay.half)
    top_t = 2 * math.pi * lay.turns
    lo = min(lay.from_z, lay.to_z)
    out = []
    ups = mesh.tris[mesh.ok & (mesh.normals[:, 2] > 1e-6)]
    for A, B in zip(knots, knots[1:]):
        if B[0] <= first + 1e-9:
            continue
        for s in (0.25, 0.5, 0.75):
            t = A[0] + (B[0] - A[0]) * s
            z = A[1] + (B[1] - A[1]) * s
            ri = A[2] + (B[2] - A[2]) * s
            edge = [pit_point(lay, t, ri + k) for k in (0.05, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0)]
            ins, zs = mesh.heights(edge, ups)
            tops = np.where(ins & (zs < z + 20.0), zs, -np.inf).max(axis=1)
            if tops.max() - z > AGENT.max_step_up:
                continue                      # a lip over the step-up
            ins, zs = mesh.heights([pit_point(lay, t, ri - 0.3)], mesh.floors)
            under = zs[0][ins[0] & (zs[0] < z - 1e-6)]
            out.append(((round(t, 3), "shaft"), z - (under.max() if len(under) else lo)))
    E = knots[-1]
    for r in np.linspace(E[2] + 0.3, E[3] - 0.3, 5):
        pin, pout = pit_point(lay, top_t - 0.02, r), pit_point(lay, top_t + 0.02, r)
        ins, zs = mesh.heights([pit_point(lay, top_t - 0.005, r)], ups)
        if zs[0][ins[0]].max() - E[1] > AGENT.max_step_up:
            continue
        ins, zs = mesh.heights([pout], mesh.floors)
        under = zs[0][ins[0] & (zs[0] < E[1] - 1e-6)]
        out.append((("door", round(r, 2)), E[1] - (under.max() if len(under) else lo)))
    return out


@pytest.mark.parametrize("race,rise,reverse", CASES,
                         ids=[f"{r}-{k}-{'down' if v else 'up'}" for r, k, v in CASES])
def test_pit_ramp_walks_and_never_drops_a_player_far(race, rise, reverse):
    """A digging race's pit at each rise, walked either way: a pit (laps by
    rise), through the gate's three checks with no riser on the walk, its
    sections each climbing under ``MAX_SEG_RISE`` and no floor triangle over
    ``PIT_SLOPE``, and no edge to step off into a fall past ``SAFE_FALL``."""
    spec = pit_spec(race, RISES[rise], reverse)
    lay = layout_of(spec)
    assert lay is not None and lay.pit and not lay.spiral
    assert lay.turns >= {"low": 1, "middle": 2, "tall": 4}[rise]
    (ok, why), conn, cont = gate_verdicts(spec)
    assert ok, why
    assert conn.ok and conn.kind == "stair", conn.reason
    assert conn.risers == []                       # a ramp: nothing to step up
    assert conn.min_headroom >= spec.corridors[0].height - T.HEAD_TOL
    assert cont.connected, cont.reason
    k = lay.pit_knots
    assert max(abs(b[1] - a[1]) for a, b in zip(k, k[1:])) <= MAX_SEG_RISE + EPS
    mesh = Mesh(spec)
    # The sloped floors (a lip's face leans at 57 deg and more, tan 1.5).
    up = mesh.tris[mesh.ok & (mesh.normals[:, 2] > 1e-6)]
    n = np.cross(up[:, 1] - up[:, 0], up[:, 2] - up[:, 0])
    slope = np.hypot(n[:, 0], n[:, 1]) / n[:, 2]
    assert slope[slope < 1.2].max() <= PIT_SLOPE + EPS
    assert pit_drop(lay) <= SAFE_FALL
    falls = _falls(spec, lay, mesh)
    assert falls and max(d for _, d in falls) <= SAFE_FALL + EPS, \
        max(falls, key=lambda f: f[1])


@pytest.mark.parametrize("race", ["kobold", "ogre"])
def test_every_lap_clears_the_one_under_it(race):
    """Headroom read over a grid on the pit (not only on the walk line): over
    every floor the lowest face over it is a corridor's height up at least,
    and under the next floor up (a lap's slab), so laps stack (step 218: as a
    stair tower's storeys); some points hold a floor for every lap."""
    spec = pit_spec(race, RISES["tall"])
    lay = layout_of(spec)
    height = spec.corridors[0].height
    mesh = Mesh(spec)
    x0, y0, x1, y1 = lay.stairwell
    G = np.array([(x, y) for x in np.arange(x0 + 0.37, x1, 1.7)
                  for y in np.arange(y0 + 0.41, y1, 1.7)])
    # Floors a player stands on (a lip's faces lean too steep to).
    stand = mesh.tris[mesh.ok & (mesh.normals[:, 2] >= AGENT.min_up_normal)]
    fin, fz = mesh.heights(G, stand)
    cin, cz = mesh.heights(G, mesh.lids)
    seen = most = 0
    for i in range(len(G)):
        floors = np.unique(np.round(fz[i][fin[i]], 6))
        if not len(floors):
            continue
        most = max(most, len(floors))
        for lo, hi in zip(floors, list(floors[1:]) + [np.inf]):
            over = cz[i][cin[i] & (cz[i] > lo + 1e-6)]
            assert over.min() - lo >= height - EPS, (G[i], lo)
            assert over.min() < hi, (G[i], lo, hi)
        seen += 1
    assert seen > 100 and most >= lay.turns


def test_a_pit_reads_dug():
    """The draw (``_pit_shape``, per route) spreads the shaft's radius, the
    ledge's width and the grade over their bands from route to route, and round
    every lap the wall's radius, the ledge's width and the climb per radian
    wander (no two sections alike): a rough pit, not a turned one."""
    h = 6.0
    width, height = semantics.corridor_size("goblin")
    voids, widths, grades = [], [], []
    for k in range(40):
        draw, half, first, n_lap, turns, knots, run, sections = _pit_shape(
            (k + 0.5) / 40, 12 * h, width, h, height)
        lap = knots[:n_lap + 1]
        voids.append(min(x[2] for x in lap) / h)
        widths.append(sum(x[4] - x[2] for x in lap) / len(lap) / h)
        grades.append(12 * h / run)
        rough = [x[4] for x in lap]
        ledge = [x[4] - x[2] for x in lap]
        assert max(rough) - min(rough) > 0.2 * h
        assert max(ledge) - min(ledge) > 0.1 * h
        climb = [(b[1] - a[1]) / (b[0] - a[0]) for a, b in zip(knots, knots[1:])
                 if first < a[0] and b[0] < 2 * math.pi * turns - first]
        assert max(climb) / min(climb) > 1.2
    assert max(voids) - min(voids) > 0.4 * (PIT_VOID_H[1] - PIT_VOID_H[0])
    assert max(widths) - min(widths) > 0.4 * (PIT_WIDTH_H[1] - PIT_WIDTH_H[0])
    assert max(grades) - min(grades) > 0.3 * (PIT_GRADE[1] - PIT_GRADE[0])
    assert min(grades) >= 0.15 and max(grades) <= 0.5


def test_a_pit_is_oval_and_its_path_narrows_along_the_climb():
    """Step 239 (S-239-Req-1): a pit's rim is an oval along a drawn axis, its
    aspect in ``PIT_ASPECT``, its short radius the round pit's; its path narrows
    and widens along the climb, not lap by lap, never under a body height of the
    corridor's race nor 6 u (wall to the lip's foot); since step 259
    (S-259-Req-1) it also widens past the lap-periodic draw where the narrowing
    ebbs, toward ``PIT_BREATHE`` times the floor's walkable, the shaft kept
    ``PIT_SHAFT_KEEP_H`` wide, so a kobold's path (its draw near the floor)
    varies too: its widest at least 1.3 times its narrowest. Every lap still
    rises the same."""
    aspects, axes = [], []
    for race in ("kobold", "goblin", "ogre"):
        h = semantics.body_height(race)
        width, height = semantics.corridor_size(race)
        least = max(PIT_PATH_H * h, PIT_PATH_LEAST)
        for k in range(24):
            draw, half, first, n_lap, turns, knots, run, sections = _pit_shape(
                (k + 0.5) / 24, 30 * h, width, h, height)
            aspects.append(draw.aspect)
            axes.append(draw.axis)
            assert PIT_ASPECT[0] <= draw.aspect <= PIT_ASPECT[1]
            assert draw.oval(draw.axis) == pytest.approx(draw.aspect)
            assert draw.oval(draw.axis + math.pi / 2) == pytest.approx(1.0)
            end = 2 * math.pi * turns - first
            ramp = [x for x in knots if first < x[0] < end]
            walks = []
            for t, z, ri, ro, rr, lip in ramp:
                ledge = rr - ri
                walks.append(ledge - draw.lip_base)
                assert ledge <= draw.ledge0(t) + max(
                    0.0, draw.lip_base + PIT_BREATHE * least - draw.width) + EPS
                assert ri >= PIT_SHAFT_KEEP_H * h - EPS
                assert ledge - (draw.lip_base if lip > 0 else 0.0) >= min(
                    least, draw.ledge0(t) - draw.lip_base) - EPS
            assert max(walks) / min(walks) >= 1.3
            # Over the climb, not round a lap: the same angle a lap apart differs.
            if race != "kobold":
                assert max(abs((ramp[i + n_lap][4] - ramp[i + n_lap][2]) - (x[4] - x[2]))
                           for i, x in enumerate(ramp[:-n_lap])) > 0.25 * h
                assert min(x[4] - x[2] - draw.lip_base for x in ramp if x[5] > 0) < least + 0.3 * h
            rises = [b[1] - a[1] for a, b in zip(knots, knots[n_lap:])
                     if first < a[0] and b[0] < end]
            assert max(rises) - min(rises) < 1e-6
    assert max(aspects) - min(aspects) > 0.5 * (PIT_ASPECT[1] - PIT_ASPECT[0])
    assert max(axes) - min(axes) > 0.5 * math.pi


def test_same_seed_same_pit():
    """A pit's draw is fixed by its route: laid again from scratch, the same."""
    spec = pit_spec("goblin", RISES["tall"])
    one = layout_of(spec)
    _pit_shape.cache_clear()
    two = layout_of(spec)
    assert one.pit and one.pit_knots == two.pit_knots and one.path == two.path


def test_a_pit_lap_rises_a_corridor_and_a_slab_or_more():
    """Every pit's laps (any race, any rise from one lap to many) clear the one
    under it by a corridor's height and the slab, at every section."""
    for race in sorted(digging_races()):
        h = semantics.body_height(race)
        width, height = semantics.corridor_size(race)
        slab = TOWER_SLAB_H * corridor_body_h(height)
        for rise_h in (4.0, 9.0, 20.0, 43.0):
            shape = _pit_shape(0.37, rise_h * h, width, h, height)
            assert shape is not None
            knots, n_lap = shape[5], shape[3]
            for a, b in zip(knots, knots[n_lap:]):
                assert b[1] - slab - a[1] >= height - 1e-6


def dug_spec(race: str, rise_h: float, leg_h: float, reverse: bool = False) -> ZoneSpec:
    """Rooms ``a`` (floor 0) and ``b`` (floor ``rise_h`` × the race's H) facing each
    other across ``leg_h`` H, joined by a climb the race dug on a straight route from
    ``a``'s east door to ``b``'s west one (each end ``_wall_point``'s 2 u inside its
    room). ``reverse`` runs it from ``b``."""
    H = semantics.body_height(race)
    width, height = semantics.corridor_size(race)
    rise, leg, side = rise_h * H, leg_h * H, 20 * H
    spec = ZoneSpec(name="dug", zone_type="dungeon")
    a = RoomSpec("a", 0.0, 0.0, floor_z=0.0, width=side, depth=side, height=4 * H)
    b = RoomSpec("b", side + leg, 0.0, floor_z=rise, width=side, depth=side, height=4 * H)
    a.role = "entrance"
    a.open_walls = ["E"]
    b.open_walls = ["W"]
    spec.rooms = [a, b]
    ends = [((side / 2 - 2.0, 0.0), 0.0, "a"), ((side / 2 + leg + 2.0, 0.0), rise, "b")]
    if reverse:
        ends.reverse()
    (p0, z0, r0), (p1, z1, r1) = ends
    spec.corridors = [CorridorSpec("dug", *p0, *p1, from_z=z0, to_z=z1, width=width,
                                   height=height, steps=AUTO_STAIRS, from_room=r0,
                                   to_room=r1, pit=True)]
    spec.safe_point = (0.0, 0.0, 5.0)
    return spec


DUG = [(race, rev) for race in sorted(digging_races()) for rev in (False, True)]


@pytest.mark.parametrize("race,reverse", DUG,
                         ids=[f"{r}-{'down' if v else 'up'}" for r, v in DUG])
def test_a_short_dug_climb_is_a_straight_ramp(race, reverse):
    """Step 304 (S-304-Req-1): a digging race's climb that fits one straight flight
    is a dug ramp on the leg, not a built flight: level to each door's wall plane,
    sloped at most ``DUG_RAMP_GRADE`` between, every floor section climbing under
    ``MAX_SEG_RISE``, through the gate's three checks with no riser on the walk.
    The same climb with no ``pit`` flag is the built flight."""
    spec = dug_spec(race, 2.0, 8.0, reverse)
    lay = layout_of(spec)
    assert lay is not None and lay.dug_ramp and lay.pit and not lay.plan.switchback
    (ok, why), conn, cont = gate_verdicts(spec)
    assert ok, why
    assert conn.ok and conn.kind == "stair", conn.reason
    assert conn.risers == []
    assert conn.min_headroom >= spec.corridors[0].height - T.HEAD_TOL
    assert cont.connected, cont.reason
    mesh = Mesh(spec)
    up = mesh.tris[mesh.ok & (mesh.normals[:, 2] > 1e-6)]
    n = np.cross(up[:, 1] - up[:, 0], up[:, 2] - up[:, 0])
    slope = np.hypot(n[:, 0], n[:, 1]) / n[:, 2]
    assert slope.max() <= DUG_RAMP_GRADE + EPS
    sloped = up[slope > 1e-6]
    assert len(sloped) and (sloped[:, :, 2].max(axis=1) - sloped[:, :, 2].min(axis=1)).max()         <= MAX_SEG_RISE + EPS
    assert pit_drop(lay) == 0.0
    spec.corridors[0] = dataclasses.replace(spec.corridors[0], pit=False)
    built = layout_of(spec)
    assert not built.pit and not built.dug_ramp and not built.plan.switchback


def test_a_dug_climb_too_steep_for_a_ramp_stays_a_flight():
    """A one-flight climb whose ramp between the wall planes would pass
    ``DUG_RAMP_GRADE`` keeps the built flight (step 304)."""
    H = semantics.body_height("goblin")
    rise = 2.0 * H
    leg = 3.0 * math.ceil(rise / 2.0) + 1.0          # holds the flight, not the ramp
    spec = dug_spec("goblin", 2.0, leg / H)
    lay = layout_of(spec)
    assert rise > DUG_RAMP_GRADE * leg             # its slope between the wall planes
    assert lay is not None and not lay.dug_ramp and not lay.plan.switchback
