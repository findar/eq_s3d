"""Sunken floors and pits (step 328 task 2, S-328-Req-2; S-320 design "The build").

A sunken floor is cut 0.6 to 1.3 H into a room's floor with steps down its side facing the
doors; a pit 2 to 3 H deep with a ramp out up its side facing the doors. Each is a hole in the
floor with sides down to a bed (as a pool's, with no sheet), and the walk gate walks into
each one: a reached floor on its bed, inside its plan.
"""
from __future__ import annotations

import functools

import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from analyzer.traverse import AgentModel, build_walk_surface, check_features
from generators.geometry import MeshBuilder, _ensure_materials
from generators.pipeline import generate_validated
from generators.room_features import PIT, SUNKEN, Feature
from generators.room_layouts import PIT_DEPTH_H, SUNKEN_DEEPEST, SUNKEN_DEPTH_H
from generators.semantics import body_height, room_race
from generators.zone_spec import CorridorSpec, RoomSpec, ZoneSpec

AGENT = AgentModel()
H = 40.0

#: (theme, seed) builds holding a cut (graph 12 moderate): a tomb's pit, two of a tomb's
#: sunken floors, a cave's pits (seed 2's one until S-355, whose Outlines left it none; seed 6
#: until S-432, the climax at the deep end and the way down on the main path, which left seed 6
#: none; seed 2 is the first cave with one again, room_10's pit).
BUILDS = (("tomb", 6), ("tomb", 8), ("cave", 2))


def _hand(features):
    """Room ``a`` (100 x 60, doors E and W) between two others, holding ``features``."""
    a = RoomSpec("a", 0.0, 0.0, width=100.0, depth=60.0, height=H, open_walls=["E", "W"],
                 features=list(features))
    rooms, cors = [a], []
    for side, sign in (("E", 1), ("W", -1)):
        b = RoomSpec(f"b{side}", sign * 200.0, 0.0, width=100.0, depth=60.0, height=H,
                     open_walls=["W" if side == "E" else "E"])
        rooms.append(b)
        cors.append(CorridorSpec(f"c{side}", sign * 50.0, 0.0, sign * 150.0, 0.0, width=18.0, height=30.0,
                                 from_room="a", to_room=b.id))
    spec = ZoneSpec(name="cut", zone_type="dungeon", safe_point=(0.0, 0.0, 1.0))
    spec.rooms, spec.corridors = rooms, cors
    _ensure_materials(spec)
    return spec


def _verdict(spec, cut=True):
    """The gate's verdict on room ``a`` built with its cuts, or (``cut=False``) with its floor
    left whole under them."""
    mb = MeshBuilder()
    held = spec.rooms[0].features
    if not cut:
        spec.rooms[0].features = []
    for r in spec.rooms:
        mb.add_room(r, spec)
    spec.rooms[0].features = held
    for c in spec.corridors:
        mb.add_corridor(c, spec)
    return check_features(build_walk_surface(mb.to_ter("cut"), AGENT), spec.rooms[0], spec, AGENT)


def _box(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


SUNK = Feature(SUNKEN, _box(-20.0, -14.0, 20.0, 14.0), height=-6.0, steps_side="S")
PITTED = Feature(PIT, _box(-18.0, -15.0, 18.0, 15.0), height=-16.0, steps_side="SW")


@pytest.mark.parametrize("feat", [SUNK, PITTED], ids=["sunken", "pit"])
def test_a_cut_is_walked_into_and_out_of(feat):
    """Its steps or ramp reach its bed from the floor, and the doors stay joined."""
    v = _verdict(_hand([feat]))
    assert v.ok, v.reason


@pytest.mark.parametrize("feat, name", [(SUNK, "sunken floor 0"), (PITTED, "pit 0")], ids=["sunken", "pit"])
def test_a_cut_whose_bed_isnt_there_fails(feat, name):
    """The gate's check is real: with the floor left whole, no reached floor lies on the bed."""
    v = _verdict(_hand([feat]), cut=False)
    assert not v.ok and v.reason == f"{name} can't be walked into", v.reason


def test_a_pit_with_no_ramp_fails():
    """A pit's ramp is its way out: without one its bed is out of reach (16 u down)."""
    bare = Feature(PIT, PITTED.plan, height=PITTED.height, steps_side="")
    v = _verdict(_hand([bare]))
    assert not v.ok and v.reason == "pit 0 can't be walked into", v.reason


@pytest.mark.parametrize("steps_side", ["SW", "SE", "NW", "NE", "WS", "WN", "ES", "EN"])
def test_a_pit_ramps_side_is_turned_to_the_pit_in_every_place(steps_side):
    """S-489: in four of the eight places a ramp can stand its side faced into the ramp, so
    from the pit it wasn't drawn, and the ramp was a sheet with nothing under it."""
    ramped = Feature(PIT, PITTED.plan, height=PITTED.height, steps_side=steps_side)
    spec = _hand([ramped])
    mb = MeshBuilder()
    wall, floor = (mb.material_id(spec.materials[n]) for n in ("wall", "floor"))
    mb._add_cut_ramp(ramped, spec.rooms[0], spec, wall, floor)

    sides = tops = 0
    for p in mb.polygons:
        a, b, c = (mb.vertices[i] for i in (p.v1, p.v2, p.v3))
        nx = (b.y - a.y) * (c.z - a.z) - (b.z - a.z) * (c.y - a.y)
        ny = (b.z - a.z) * (c.x - a.x) - (b.x - a.x) * (c.z - a.z)
        nz = (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)
        if p.material == floor:
            tops += 1
            assert nz > 0, "the top is turned up"
        elif nx or ny:                                  # not the lowest side's empty triangle
            sides += 1
            middle_x, middle_y = (a.x + b.x + c.x) / 3, (a.y + b.y + c.y) / 3
            assert nx * -middle_x + ny * -middle_y > 0, "the side is turned to the pit's middle"
    assert sides and tops


@functools.lru_cache(maxsize=None)
def _spec(theme, seed):
    plan = ZonePlan(name="fc", zone_type="dungeon", room_count=12, layout="graph", dungeon_theme=theme,
                    verticality="moderate").validate()
    return plan, plan_to_spec(plan, seed=seed)


@pytest.mark.parametrize("theme, seed", BUILDS)
def test_cuts_lie_at_the_designed_depths(theme, seed):
    """A sunken floor 0.6 to 1.3 H down (never past ``SUNKEN_DEEPEST``), a pit 2 to 3 H; a
    sunken floor's steps on one side, a pit's ramp on a side and an end."""
    _plan, spec = _spec(theme, seed)
    cuts = [(r, f) for r in spec.rooms for f in r.features if f.kind in (SUNKEN, PIT)]
    assert cuts
    for room, f in cuts:
        h, depth = body_height(room_race(spec, room)), -f.height
        if f.kind == SUNKEN:
            assert SUNKEN_DEPTH_H[0] * h - 1e-3 <= depth <= min(SUNKEN_DEPTH_H[1] * h, SUNKEN_DEEPEST) + 1e-3
            assert len(f.steps_side) == 1
        else:
            assert PIT_DEPTH_H[0] * h - 1e-3 <= depth <= PIT_DEPTH_H[1] * h + 1e-3
            assert len(f.steps_side) == 2 and (f.steps_side[0] in "NS") != (f.steps_side[1] in "NS")


@pytest.mark.slow
@pytest.mark.parametrize("theme, seed", BUILDS)
def test_built_cuts_pass_the_gate_first_try(tmp_path, theme, seed):
    """S-328-Req-2: a build holding cuts passes the walk gate on its first try, every room
    holding one reached and walked into (``check_features``) with its outline whole."""
    plan, _spec_ = _spec(theme, seed)
    vb = generate_validated(lambda s: plan_to_spec(plan, seed=s), zone_type="dungeon", zone_id=f"fc_{theme}",
                            seed=seed, output_dir=tmp_path, write_glb=False, max_attempts=1, failure_log=None,
                            verticality="moderate")
    cut = {r.id for r in vb.spec.rooms if any(f.kind in (SUNKEN, PIT) for f in r.features)}
    assert cut
    assert all(r.reachable for r in vb.report.rooms if r.room_id in cut)
    bad = [(o.room_id, o.reason) for o in vb.report.outlines if not o.ok]
    assert not bad, bad
