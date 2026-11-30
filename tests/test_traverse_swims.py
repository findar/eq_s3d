"""
tests/test_traverse_swims.py
----------------------------
The gate swims (vertical travel step 38, task 4): two floors a water volume joins,
where the player can climb out at each end within the step-up of the water line, are
linked both ways; dry-land rules are unchanged.

A hand-built flooded shaft: the entrance ``a`` (floor z 0) runs under a 40 x 40 shaft
whose walls rise to 80; the upper room ``b`` (floor z 60) opens onto the shaft's east
side at its top. The shaft's water volume (a ``RegionSpec(kind="water")``) runs from
just under ``a``'s floor to the water line.
"""

import pytest

from analyzer.traverse import (AgentModel, WaterVolume, build_walk_surface, find_swims,
                               shell_report, water_volumes)
from generators.zone_spec import RegionSpec, ZoneSpec
from tests.test_traverse_directed import _Mesh, _room, _verdict

AGENT = AgentModel()
NO_DROP = AgentModel(max_drop=0.0)
LEDGE = 60.0


def shaft_zone(water_line=58.0, railing=False, grate=False, entrance="a", water=True):
    """``a`` (z 0, x 0..140) under the shaft (x 100..140, y 30..70) and ``b`` (z 60,
    x 140..240) at its top. ``railing`` stands a rail on ``b``'s lip; ``grate`` shuts the
    shaft with a solid slab half way up."""
    m = _Mesh()
    m.floor(0, 0, 140, 100, 0.0)                     # a, the shaft's floor its east end
    m.floor(140, 30, 240, 70, LEDGE)                 # b
    m.wall_x(140, 30, 70, 0.0, LEDGE)                # the shaft's east wall, under b's lip
    m.wall_x(100, 30, 70, 10.0, 80.0)                # its west wall, open to a below 10
    m.wall_y(30, 100, 140, 0.0, 80.0)
    m.wall_y(70, 100, 140, 0.0, 80.0)
    if railing:
        m.wall_x(140, 30, 70, LEDGE, LEDGE + 6.0)
    if grate:
        m.quad((100, 30, 30.0), (140, 30, 30.0), (140, 70, 30.0), (100, 70, 30.0))
    spec = ZoneSpec(name="shaft", zone_type="dungeon")
    spec.rooms = [_room("a", 0, 0, 140, 100, 0.0, "entrance" if entrance == "a" else "normal"),
                  _room("b", 140, 30, 240, 70, LEDGE, "entrance" if entrance == "b" else "normal")]
    spec.safe_point = (50.0, 50.0, 5.0) if entrance == "a" else (200.0, 50.0, LEDGE + 5.0)
    if water:
        bottom = -1.0
        spec.regions = [RegionSpec("water_0", "water", 120.0, 50.0, (bottom + water_line) / 2,
                                   20.0, 20.0, (water_line - bottom) / 2)]
    return spec, m.ter()


def _reach(zone, agent=AGENT):
    spec, ter = zone
    shell = shell_report(ter, spec, agent)
    return {r.room_id: r.reachable for r in shell.rooms}, shell


def test_dry_shaft_is_no_way_up():
    rooms, shell = _reach(shaft_zone(water=False), NO_DROP)
    assert rooms == {"a": True, "b": False}, _verdict(shell)
    assert shell.swims == {}


def test_flooded_shaft_swims_up_when_both_ends_climb_out():
    rooms, shell = _reach(shaft_zone(), NO_DROP)
    assert rooms == {"a": True, "b": True}, _verdict(shell)
    # One link, both ways, between a's floor and b's.
    comps = {int(shell.surface.component[f]) for f in shell.swims}
    assert len(comps) == 2
    assert all(u in shell.swims[v] for u, vs in shell.swims.items() for v in vs)


def test_flooded_shaft_swims_down_too():
    rooms, shell = _reach(shaft_zone(entrance="b"), NO_DROP)
    assert rooms == {"a": True, "b": True}, _verdict(shell)


@pytest.mark.parametrize("water_line", [LEDGE - AGENT.max_step_up, LEDGE + AGENT.max_step_up])
def test_a_lip_at_the_step_up_climbs_out(water_line):
    rooms, shell = _reach(shaft_zone(water_line=water_line), NO_DROP)
    assert rooms["b"], _verdict(shell)


@pytest.mark.parametrize("case", ["lip too high", "railing", "grate"])
def test_no_link_when_one_end_cannot_climb_out(case):
    zone = {"lip too high": shaft_zone(water_line=LEDGE - 5.0),
            "railing": shaft_zone(railing=True),
            "grate": shaft_zone(grate=True)}[case]
    rooms, shell = _reach(zone, NO_DROP)
    assert rooms == {"a": True, "b": False}, _verdict(shell)
    # No link out of a's floor (the grate's own top is a floor the water above it joins
    # to b's lip, and it is linked to b: it is not a's).
    comp = shell.surface.component
    a = int(comp[shell.seed_face])
    assert not any(int(comp[f]) == a for f in shell.swims)


def test_drop_in_and_swim_back():
    """With drops on, ``b``'s lip drops into the shaft: without water ``a`` can't get
    back up, so ``b`` (the entrance) strands ``a``; the water is the way back."""
    rooms, shell = _reach(shaft_zone(entrance="b", water=False))
    assert rooms == {"a": False, "b": True}, _verdict(shell)
    rooms, shell = _reach(shaft_zone(entrance="b"))
    assert rooms == {"a": True, "b": True}, _verdict(shell)


def test_water_volumes_read_the_water_regions_only():
    spec, _ = shaft_zone()
    spec.regions.append(RegionSpec("lava_0", "lava", 0.0, 0.0, 0.0))
    vols = water_volumes(spec)
    assert vols == [WaterVolume((100.0, 30.0, -1.0), (140.0, 70.0, 58.0))]
    assert vols[0].top == 58.0


def test_one_component_has_no_swim():
    """A pool over one walk component (a flooded room's floor) links nothing."""
    spec, ter = shaft_zone(water_line=8.0)
    surf = build_walk_surface(ter, AGENT)
    assert find_swims(surf, AGENT, water_volumes(spec)) == {}
