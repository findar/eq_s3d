"""The floor seam measure (S-291, ``analyzer/floor_seams.py``): every class it names, on a
hand-made seam and on a real build. The sweep over step 284's seeds stays in
``tests/test_covered_floors.py``."""

import math

import pytest

from analyzer.floor_seams import (CLASSES, COVER, DOOR, OFF, SLOPE, FloorSeam, doorways, floor_seams, format_counts,
                                  ground_kinds, seam_counts, seam_mesh)
from generators.builder import assign_texel_densities
from generators.geometry import MeshBuilder, build_mesh
from generators.textures.library import kind
from generators.zone_spec import MaterialSpec

#: A raced plan with a cave District beside a laid one (S-291 task 1's hunt).
CAVE_PLAN = [{"purpose": "fortress", "race": "giant"}, {"purpose": "cave"}]


def _plan_spec(seed, rooms=12, relationship="", plan=None, verticality="moderate"):
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan

    controls = {"zone_type": "dungeon", "room_count": rooms, "verticality": verticality, "layout": "graph"}
    if plan:
        controls.update(districts=True, district_relationship=relationship, district_plan=plan)
    spec = plan_to_spec(ZonePlan.from_controls(controls, []), seed=seed, warnings=[])
    assign_texel_densities(spec)
    return spec


def _two_floors(tilt_deg):
    """A laid floor (x -20..0) meeting natural ground (x 0..20) on the line x = 0.5, the
    ground rising off it at *tilt_deg*; far from any room or door."""
    mb = MeshBuilder()
    built = mb.material_id(MaterialSpec(name="fortress_floor", texture="fortress_floor.dds"))
    rock = mb.material_id(MaterialSpec(name="fortress_rock_floor", texture="fortress_rock_floor.dds"))
    assert kind("fortress_floor") == "built" and kind("fortress_rock_floor") == "natural"
    x0, y0, z0, lip = 5000.0, 5000.0, 0.0, 0.5
    mb.add_quad((x0 - 20, y0, z0), (x0 + lip, y0, z0), (x0 + lip, y0 + 20, z0), (x0 - 20, y0 + 20, z0),
                (0, 0, 1), built)
    rise = 20 * math.tan(math.radians(tilt_deg))
    t = math.radians(tilt_deg)
    mb.add_quad((x0 + lip, y0, z0), (x0 + lip + 20, y0, z0 + rise), (x0 + lip + 20, y0 + 20, z0 + rise),
                (x0 + lip, y0 + 20, z0), (-math.sin(t), 0, math.cos(t)), rock)
    return mb


def test_natural_ground_tilting_up_off_a_laid_floor_is_a_slope_seam():
    """S-291-Req-1: ground rising 15 degrees off a laid floor away from every door is a
    ``slope`` seam, every cell on the break (judged per pair: a seam's edge cells hold one
    side only); the same ground lying level is ``off``."""
    spec = _plan_spec(1)
    (seam,) = floor_seams(spec, _two_floors(15.0))
    assert seam.kind == SLOPE and seam.sloped == seam.cells, seam
    (seam,) = floor_seams(spec, _two_floors(0.0))
    assert seam.kind == OFF and seam.sloped == 0, seam


@pytest.mark.slow
def test_a_cave_districts_ramp_meets_the_laid_floor_on_a_slope_break():
    """S-291-Req-1, on a real build: raced plan fortress (giant) and cave, intrusion, 20
    rooms, moderate, seed 3001. The cave's ramp rises off the fortress's laid floor: every
    cell of that seam is on the slope break, and as a ramp starts at its door's wall plane
    (step 256) the seam lies on the door line too, so it classes ``door``; no seam is ``off``.
    (Seed 3002 until step 311, whose whole-tile rooms moved its cave off the fortress. Since
    step 389 the intruding cave spills dirt onto the fortress floor it breaks into, so that
    side of the seam is the covered blend. Seed 3005 since S-393, giant Districts' halls no
    longer 3x: seed 3001's cave ramps start at the cave's doors, its one seam of the two floors
    flat; 3005 is the first seed from 3000 where a cave ramp rises off the fortress floor. Seed
    3010 since S-426, dais rooms drawn bigger and taller: 3005's ramp off the fortress floor is
    gone, its one such seam 59 cells with 21 sloped, and 3010 is the first seed from 3000 whose
    ramp rises off it, 78 of 78 cells sloped. Seed 3101 since S-427, every drawn dais room
    holding its dais: 3010's ramps off the fortress floor (59 of 59 and 86 of 86 sloped) now take
    in `cave_wall` too, so none is a seam of the two floors alone (P-5-360), and 3101 is the first
    seed from 3000 with one, 59 of 59. Seed 3005 again since S-432 with S-436: 3101's seam of the
    two floors is 41 of 66 cells sloped, and 3005 is the first seed from 3000 with one, 38 of 38.
    Seed 3017 since S-438, the climax relay re-laying intrusion zones: 3005's seam of the two
    floors is 28 of 59 cells sloped, and 3017 is the first seed from 3000 with one, 59 of 59. Seed
    3053 since step 440 task 1, the climax taking its District's big draw: 3017 holds two seams of
    the two floors (59 cells, 35 sloped, and 56, none), and 3053 is the first seed from 3000 with
    one, 56 of 56. Seed 3025 since step 440 task 7 (b60d8e13), the climax grown in place: 3053
    holds three seams of the two floors (59 cells, 28 sloped; 82, none; 44, 8), and 3025 is the
    first seed from 3000 with one, 78 of 78; with b60d8e13's layout_engine.py undone 3053 holds
    its one again.)"""
    spec = _plan_spec(3025, rooms=20, relationship="intrusion", plan=CAVE_PLAN)      # 3053 until S-440 task 7
    seams = floor_seams(spec, build_mesh(spec))
    assert not [s for s in seams if s.kind == OFF], seams
    ramp = [s for s in seams if s.materials == ["cave_floor", "giant_fortress_floor_covered_dirt2giant_fortress_floor"]]
    assert len(ramp) == 1 and ramp[0].kind == DOOR and ramp[0].sloped == ramp[0].cells, seams


def test_the_meeting_filter_keeps_every_seam(monkeypatch):
    """S-300-Req-1: ``floor_seams`` rasters only the points where the two kinds can meet
    (``_ground_cells(meeting=True)``); judging every point instead gives the same seams, on a
    real build (dungeon, graph, 12 rooms, moderate, seed 6) and the hand-made slope. (Seed 1
    until S-436: its rooms now wear one look, the middle of their finishes (hewn, laid floors),
    so its build has no seam; 6 is the first seed from 1 whose build has one, 2 seams.)"""
    import analyzer.floor_seams as fs

    spec = _plan_spec(6)
    meshes = (build_mesh(spec), _two_floors(15.0))
    kept = [fs.floor_seams(spec, mb) for mb in meshes]
    every = fs._ground_cells
    monkeypatch.setattr(fs, "_ground_cells", lambda mb, meeting=False: every(mb))
    assert [fs.floor_seams(spec, mb) for mb in meshes] == kept
    assert kept[0] and kept[1], kept


def test_the_sweep_summary_counts_every_class_and_flags_an_off_seam():
    """S-294-Req-1: ``seam_counts`` names every class in report order, 0 where none, and
    ``format_counts`` flags a build with an ``off`` seam; on the hand-made seams above."""
    spec = _plan_spec(1)
    slope, off = floor_seams(spec, _two_floors(15.0)), floor_seams(spec, _two_floors(0.0))
    assert list(seam_counts([])) == list(CLASSES) == [DOOR, COVER, SLOPE, OFF]
    assert seam_counts(slope) == {DOOR: 0, COVER: 0, SLOPE: 1, OFF: 0}
    assert format_counts(seam_counts(slope)) == "door 0 cover 0 slope 1 off 0"
    two = off + [FloorSeam(COVER, 4, (0.0, 0.0, 0.0), [])]
    assert seam_counts(two) == {DOOR: 0, COVER: 1, SLOPE: 0, OFF: 1}
    assert format_counts(seam_counts(two)) == "door 0 cover 1 slope 0 off 1  OFF!"


def test_an_outdoor_dungeons_mouth_is_a_door_seam_and_the_host_blend_is_none():
    """S-297-Req-1: an outdoor dungeon (the ``--outdoor`` sweep's settings: classic, moderate,
    8 rooms, seed 1) is judged on the TER it ships. Its one seam is the Tunnel's laid floor
    meeting the Mouth's dirt at the portal, the Mouth's opening a doorway, so it is ``door``;
    the host ground's blend faces read natural, so no fade between grounds is a seam."""
    from ai.expand import plan_to_spec
    from ai.schema import ZonePlan
    from core.ter import TerFile

    controls = {"zone_type": "outdoor_dungeon", "room_count": 8, "verticality": "moderate",
                "layout": "classic", "decor": "none"}
    spec = plan_to_spec(ZonePlan.from_controls(controls, []), seed=1, warnings=[])
    ter = seam_mesh(spec)
    assert isinstance(ter, TerFile)
    blends = [m.name for m in ter.materials if "2wild_" in m.name]
    assert blends and all(ground_kinds(n) == "natural" for n in blends), blends
    portal = doorways(spec)[-1]
    (seam,) = floor_seams(spec, ter)
    assert seam.kind == DOOR and seam.materials == ["dungeon_floor", "wild_dirt"], seam
    assert abs(seam.middle[portal[2]] - portal[3]) <= 1.0, (seam, portal)
