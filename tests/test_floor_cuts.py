"""Sunken floors and pits (step 328 task 2, S-328-Req-2; S-320 design "The build").

A sunken floor is cut 0.6 to 1.3 H into a room's floor with steps down its side facing the
doors; a pit 2 to 3 H deep with a ramp out up its side facing the doors. Each is a hole in the
floor with sides down to a bed (as a pool's, with no sheet), and the walk gate walks into
each one: a reached floor on its bed, inside its plan.
"""
from __future__ import annotations

import functools
import math
import random

import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from analyzer.traverse import AgentModel, build_walk_surface, check_features
from generators.geometry import TREAD_DEPTH, MeshBuilder, _ensure_materials, dais_steps
from generators.pipeline import generate_validated
from generators.room_features import FORMS, PIT, SUNKEN, Feature, dais_plan
from generators.room_layouts import PIT_DEPTH_H, SUNKEN_DEEPEST, SUNKEN_DEPTH_H
from generators.semantics import body_height, room_race
from generators.stonework import add_stone_materials, dressed_of
from generators.textures.recipes import resolve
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


def laid_cut(side, form=None):
    """A sunken floor in a fortress's laid floor, its steps on ``side``: (spec, the Feature, the
    room's mesh)."""
    plan = (dais_plan(form, (-20.0, -14.0, 20.0, 14.0), side, random.Random(494)) if form
            else _box(-20.0, -14.0, 20.0, 14.0))
    feat = Feature(SUNKEN, plan, height=-6.0, steps_side=side)
    spec = _hand([feat])
    room = spec.rooms[0]
    room.floor_material, room.wall_material = "fortress_floor", "fortress_wall"
    for name in (room.floor_material, room.wall_material):
        spec.add_material(name, f"{name}.dds")
    add_stone_materials(spec)
    mb = MeshBuilder()
    mb.add_room(room, spec)
    return spec, feat, mb


def upright_faces(mb):
    """Each upright face of ``mb``: (its three vertices, its material's name)."""
    for p in mb.polygons:
        a, b, c = vs = [mb.vertices[i] for i in (p.v1, p.v2, p.v3)]
        nx = (b.y - a.y) * (c.z - a.z) - (b.z - a.z) * (c.y - a.y)
        ny = (b.z - a.z) * (c.x - a.x) - (b.x - a.x) * (c.z - a.z)
        nz = (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)
        if math.hypot(nx, ny) > 1e-6 and abs(nz) < 1e-3 * math.hypot(nx, ny):
            yield vs, mb.materials[p.material].name


def rim_sides(mb, rim):
    """The upright faces standing on an edge of the counter-clockwise ``rim`` and looking
    into the pit: its sides (a step's back against the rim looks the other way)."""
    edges = list(zip(rim, list(rim[1:]) + list(rim[:1])))
    for vs, _name in upright_faces(mb):
        for (ax, ay), (bx, by) in edges:
            run = math.hypot(bx - ax, by - ay)
            if run < 1e-9:
                continue
            nx, ny = -(by - ay) / run, (bx - ax) / run
            if (all(abs((v.x - ax) * nx + (v.y - ay) * ny) < 1e-3 for v in vs)
                    and all(-1e-3 < (v.x - ax) * ny - (v.y - ay) * nx for v in vs)
                    and all((v.x - ax) * ny - (v.y - ay) * nx < run + 1e-3 for v in vs)
                    and vs[0].nx * nx + vs[0].ny * ny > 0.9):
                yield vs
                break


def _same_picture(u, other) -> bool:
    """Whether two places along a repeating picture show the same column of it."""
    return abs((u - other) - round(u - other)) < 0.01


def picture_breaks(mb, rim):
    """The places round ``rim`` where the sides' picture doesn't run on from one face to the
    next: the plan points at which two faces show different columns of it."""
    at = {}
    for vs in rim_sides(mb, rim):
        for v in vs:
            at.setdefault((round(v.x, 3), round(v.y, 3)), []).append(v.u)
    assert at, "the pit has sides"
    return [point for point, us in at.items() if not all(_same_picture(us[0], u) for u in us)]


def floor_pictures_on_upright_faces(mb, spec, room, rim):
    """The upright faces under ``room``'s floor, on or inside ``rim``, that wear a floor's
    picture."""
    floors = {r.floor_material for r in spec.rooms} | {c.floor_material for c in spec.corridors}
    edges = list(zip(rim, list(rim[1:]) + list(rim[:1])))

    def inside(x, y):
        return all((bx - ax) * (y - ay) - (by - ay) * (x - ax) > -1e-3 for (ax, ay), (bx, by) in edges)

    return [(name, [(v.x, v.y, v.z) for v in vs]) for vs, name in upright_faces(mb)
            if name in floors and min(v.z for v in vs) < room.floor_z - 0.5
            and max(v.z for v in vs) < room.floor_z + 1e-3
            and inside(sum(v.x for v in vs) / 3, sum(v.y for v in vs) / 3)]


@pytest.mark.parametrize("form", FORMS)
@pytest.mark.parametrize("feat", [SUNK, PITTED], ids=["sunken", "pit"])
def test_a_cuts_sides_are_stone_with_one_break_in_their_picture(feat, form):
    """S-494: the sides of a sunken floor or a pit, its steps and its ramp wear no floor's
    picture, and the sides' picture runs on round the rim but at one corner."""
    plan = dais_plan(form, (-20.0, -14.0, 20.0, 14.0), feat.steps_side[0], random.Random(494))
    cut = Feature(feat.kind, plan, height=feat.height, steps_side=feat.steps_side)
    spec = _hand([cut])
    mb = MeshBuilder()
    mb.add_room(spec.rooms[0], spec)

    assert not floor_pictures_on_upright_faces(mb, spec, spec.rooms[0], plan)
    assert len(picture_breaks(mb, plan)) <= 1


@pytest.mark.parametrize("form", FORMS)
@pytest.mark.parametrize("side", ["N", "S", "E", "W"])
def test_a_sunken_floors_top_step_shows_whole_stones_under_an_unbroken_side(side, form):
    """Step 497: the riser of the top step is one course of whole cut stones, and the rim's side
    behind it runs on in the wall's picture (it breaks at one corner at most, as S-494 laid it)."""
    spec, feat, mb = laid_cut(side, form)
    stone = dressed_of("fortress_floor", "fortress_wall")
    frame = resolve(stone).params["frame"]

    # ``across`` is the axis from the steps' edge into the pit.
    across = "y" if side in "NS" else "x"
    inward = -1 if side in "NE" else 1
    edge = {"N": 14.0, "S": -14.0, "E": 20.0, "W": -20.0}[side]
    riser = 6.0 / (dais_steps(6.0) + 1)
    top = [(vs, name) for vs, name in upright_faces(mb)
           if all(abs(getattr(v, across) - (edge + inward * TREAD_DEPTH)) < 1e-3 for v in vs)
           and getattr(vs[0], "n" + across) * inward > 0.9
           and abs(max(v.z for v in vs) + riser) < 1e-3 and min(v.z for v in vs) > -2 * riser - 1e-3]

    assert top and {name for _vs, name in top} == {stone}
    for vs, _name in top:
        for v in vs:
            along, down = v.u * 256 / frame["along"], v.v * 256 / frame["band"]
            assert abs(along - round(along)) < 1e-4 and min(abs(down), abs(down - 1)) < 1e-4
    assert len(picture_breaks(mb, feat.plan)) <= 1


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
