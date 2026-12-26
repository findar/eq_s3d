"""The frames that break up a long passage (step 497, S-497-Req-12): where they stand, what they
are made of, their shapes and what keeps out of their way."""

import copy
import json
import math
from dataclasses import replace
from functools import lru_cache

import numpy as np
import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from analyzer import still
from analyzer.closed import closed_report
from analyzer.traverse import AgentModel, build_walk_surface, check_transition
from core.ter import TerFile
from generators import stonework
from generators.builder import ZoneBuilder, assign_texel_densities
from generators.geometry import MeshBuilder, build_mesh
from generators.mapgeom import extract_outline
from generators.materials import passage_frame
from generators.pipeline import judge_walk
from generators.resize import redress, resize_room
from generators.routing import junctions
from generators.shapes.passage_frames import (HEADROOM_H, TIMBER, level_stretches,
                                              passage_frames)
from generators.textures.recipes import NATURAL, resolve
from generators.zone_spec import CorridorSpec, RoomSpec, Transition, ZoneSpec

#: (theme, seed) of the zones the card names, and what their frames are made of.
ZONES = {("fortress", 2): "fortress_doorframe_wall", ("tomb", 2): "tomb_doorframe_wall",
         ("ice_keep", 2): "doorway_ice_wall", ("war_city", 4): "craft_door_iron_wall",
         ("mine_delve", 3): TIMBER}


def _plan(theme, seed, race=""):
    asked = {"dungeon_race": race} if race else {}
    return plan_to_spec(ZonePlan(name="c", zone_type="dungeon", room_count=16, dungeon_theme=theme,
                                 layout="graph", verticality="moderate", **asked).validate(),
                        seed=seed)


@lru_cache(maxsize=None)
def _drawn(theme, seed, race=""):
    return _plan(theme, seed, race)


def _framed(spec):
    """(passage, its frames) of each passage of ``spec`` that has any."""
    out = [(cor, passage_frames(spec, cor)) for cor in spec.corridors]
    return [(cor, frames) for cor, frames in out if frames]


def _local(frame, points):
    """``points`` (n, 3) as (along, aside, up) of ``frame``."""
    d = np.asarray(points, float) - (frame.x, frame.y, frame.z)
    along, aside = (d[:, 0], d[:, 1]) if frame.along_x else (d[:, 1], -d[:, 0])
    return np.stack([along, aside, d[:, 2]], axis=1)


def _built_frames(spec):
    """The built mesh, and the (first, last) face of each passage's frames by passage id."""
    spans = {}
    lay = MeshBuilder._add_passage_frames

    def spy(mb, cor, spec, passage=None):
        start = len(mb.polygons)
        lay(mb, cor, spec, passage=passage)
        spans[cor.id] = (start, len(mb.polygons))

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(MeshBuilder, "_add_passage_frames", spy)
        assign_texel_densities(spec)
        mesh = build_mesh(spec)
    return mesh, spans


def _corners(mesh, first, last):
    """(n, 3, 3): the corners of the mesh's faces ``first`` to ``last``."""
    return np.array([[(mesh.vertices[i].x, mesh.vertices[i].y, mesh.vertices[i].z)
                      for i in (p.v1, p.v2, p.v3)] for p in mesh.polygons[first:last]])


# ---------------------------------------------------------------------------
# Where they stand
# ---------------------------------------------------------------------------

def _straight(clear, material="fortress_doorframe_wall", height=16.0):
    """Two rooms joined by one level passage whose clear stretch is ``clear`` u long."""
    door = 4.0 * _body_scale(height)
    run = clear + 2 * door
    spec = ZoneSpec(name="straight", zone_type="dungeon")
    spec.rooms = [RoomSpec("a", 0.0, 0.0, floor_z=0.0, width=40, depth=40, height=30),
                  RoomSpec("b", 40.0 + run, 0.0, floor_z=0.0, width=40, depth=40, height=30)]
    spec.corridors = [CorridorSpec("c", 20.0, 0.0, 20.0 + run, 0.0, from_z=0.0, to_z=0.0,
                                   width=12.0, height=height, from_room="a", to_room="b",
                                   frames=material)]
    return spec


def _body_scale(height):
    from generators.geometry import corridor_body_h
    return corridor_body_h(height) / 6.0


@pytest.mark.parametrize("clear, material, count", [
    (29.0, "fortress_doorframe_wall", 0), (31.0, "fortress_doorframe_wall", 1),
    (71.0, "fortress_doorframe_wall", 1), (88.0, "fortress_doorframe_wall", 2),
    (125.0, "fortress_doorframe_wall", 3), (31.0, TIMBER, 1), (59.0, TIMBER, 2),
    (61.0, TIMBER, 3), (88.0, TIMBER, 4)])
def test_the_number_is_the_nearest_to_the_spacing(clear, material, count):
    """Stone about every 48 u, timber every 24 u, rounded to the nearest, from 30 u on; the
    first and the last half a step from the stretch's ends."""
    height = 16.0
    k = _body_scale(height)
    spec = _straight(clear * k, material, height)
    cor = spec.corridors[0]
    frames = passage_frames(spec, cor)
    assert len(frames) == count
    if count:
        stretch, = level_stretches(spec, cor)
        assert stretch.length == pytest.approx(clear * k)
        step = stretch.length / count
        assert [f.x for f in frames] == pytest.approx(
            [stretch.start[0] + step * (i + 0.5) for i in range(count)])
        assert all(f.timber == (material == TIMBER) for f in frames)


def test_a_passage_with_no_material_has_none():
    spec = _straight(100.0, material="")
    assert passage_frames(spec, spec.corridors[0]) == []


def test_none_on_a_ramp():
    spec = _straight(100.0)
    spec.corridors[0].to_z = spec.rooms[1].floor_z = 6.0
    assert passage_frames(spec, spec.corridors[0]) == []


def test_none_where_two_walls_meet():
    spec = _straight(100.0)
    cor = spec.corridors[0]
    at = (20.0 + 50.0 + 4.0, 0.0)
    cor.transition = Transition("frame", at[0], at[1], 0.0, True, 3.0)
    frames = passage_frames(spec, cor)
    assert frames and all(abs(f.x - at[0]) >= 3.5 + f.reach for f in frames)


def test_the_timber_is_the_rails():
    assert TIMBER == stonework.TIMBER


@pytest.mark.parametrize("theme, seed", ZONES)
def test_where_they_stand(theme, seed):
    """Each on a straight level run: 4 u or more from every room, off the squares where passages
    cross, off bridges' slots and off stairs' flights."""
    spec = _drawn(theme, seed)
    rooms = {r.id: r for r in spec.rooms}
    framed = _framed(spec)
    assert framed and {cor.frames for cor, _ in framed} == {ZONES[theme, seed]}
    crossings = junctions(spec)
    for cor, frames in framed:
        for f in frames:
            stretch = [s for s in level_stretches(spec, cor)
                       if s.z == f.z and _on(s, f.x, f.y)]
            assert len(stretch) == 1, (cor.id, f)
            assert stretch[0].length >= 30.0 * f.scale - 1e-6
            for room in rooms.values():
                (x0, y0, z0), (x1, y1, z1) = room.bounds
                if z0 < f.z + f.height - 0.01 and z1 > f.z + 0.01:
                    ex, ey = (4.0 * f.scale, f.half) if f.along_x else (f.half, 4.0 * f.scale)
                    assert not (x0 - ex + 0.01 < f.x < x1 + ex - 0.01
                                and y0 - ey + 0.01 < f.y < y1 + ey - 0.01), (cor.id, room.id)
            for joint in crossings:
                if cor.id in joint.ids:
                    x0, y0, x1, y1 = joint.square
                    assert not (x0 < f.x < x1 and y0 < f.y < y1), (cor.id, joint.ids)
            if cor.steps < 0:
                from generators.geometry import stair_layout
                lay = stair_layout(cor, rooms)
                if lay is not None and lay.stairwell:
                    x0, y0, x1, y1 = lay.stairwell
                    assert not (x0 < f.x < x1 and y0 < f.y < y1), (cor.id, "stairwell")


def _on(stretch, x, y):
    (x0, y0), (x1, y1) = stretch.start, stretch.end
    return (min(x0, x1) - 1e-6 <= x <= max(x0, x1) + 1e-6
            and min(y0, y1) - 1e-6 <= y <= max(y0, y1) + 1e-6)


# ---------------------------------------------------------------------------
# What they are made of
# ---------------------------------------------------------------------------

def test_what_they_are_made_of():
    """A laid wall its own door frame's stone, iron the black casing, rock and ice the theme's
    doorway, a natural cave nothing."""
    for theme, seed in ZONES:
        spec = _drawn(theme, seed)
        for cor, _frames in _framed(spec):
            assert cor.frames in spec.materials
            if resolve(cor.wall_material).family not in NATURAL:
                assert cor.frames != cor.wall_material
    cave = copy.deepcopy(_drawn("mine_delve", 3))
    rooms = {r.id: r for r in cave.rooms}
    rough = next(c for c in cave.corridors if resolve(c.wall_material).family in NATURAL)
    assert passage_frame(cave, rough, rooms) == TIMBER
    cave.dungeon_theme = "cave"
    for room in cave.rooms:
        room.room_theme = ""
    assert passage_frame(cave, rough, rooms) == ""


def test_the_spec_writes_frames_only_where_it_has_them():
    spec = _drawn("fortress", 2)
    written = {c["id"]: c for c in spec.to_dict()["corridors"]}
    for cor in spec.corridors:
        assert written[cor.id].get("frames", "") == cor.frames
        assert ("frames" in written[cor.id]) == bool(cor.frames)
    again = ZoneSpec.from_dict(json.loads(json.dumps(spec.to_dict())))
    assert [c.frames for c in again.corridors] == [c.frames for c in spec.corridors]


# ---------------------------------------------------------------------------
# Their shapes
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("theme, seed", ZONES)
def test_a_frame_shows_no_face_past_the_passage(theme, seed):
    """Every face lies inside the passage at its frame: none runs on into what stands behind."""
    spec = copy.deepcopy(_drawn(theme, seed))
    mesh, spans = _built_frames(spec)
    for cor, frames in _framed(spec):
        triangles = _corners(mesh, *spans[cor.id])
        assert len(triangles)
        for triangle in triangles:
            f = min(frames, key=lambda f: math.dist((f.x, f.y, f.z), triangle[0]))
            along, aside, up = _local(f, triangle).T
            assert np.abs(along).max() <= f.reach + 0.01
            assert np.abs(aside).max() <= f.half + 0.01
            assert up.min() >= -0.01 and up.max() <= f.height + 0.01
            clear = HEADROOM_H * 6.0 * f.scale
            # under 12 u of a human's headroom it keeps to 1.5 u beside each wall, 3 u of 18
            if up.min() < clear - 0.01:
                assert np.abs(aside).min() >= f.half - 1.5 * f.scale - 0.01, (cor.id, triangle)
                assert aside.min() > 0 or aside.max() < 0, (cor.id, triangle)


@pytest.mark.parametrize("race", ["human", "froglok", "ogre", "giant", "dragon"])
def test_the_gate_passes_a_frame_for_every_race(race):
    """``traverse.check_transition``, the gate's rule for a frame, at each passage frame."""
    spec = copy.deepcopy(_drawn("fortress", 1, race))
    framed = _framed(spec)
    assert framed
    mesh, _spans = _built_frames(spec)
    surface = build_walk_surface(mesh.to_ter("c"), AgentModel(), spec=spec)
    for cor, frames in framed:
        for f in frames:
            as_door = Transition("frame", f.x, f.y, f.z, f.along_x, f.reach, jamb=f.jamb)
            result = check_transition(surface, replace(cor, transition=as_door), spec,
                                      AgentModel())
            assert not result.reason, (cor.id, result.reason)


def test_an_uneven_tunnel_keeps_back_beside_a_frame():
    """Beside a frame the walls stay within 0.4 of the jamb, so both jambs show, and the roof
    comes down no further than the head allows."""
    asked = 0
    for theme, seed in (("ice_keep", 2), ("war_city", 4), ("tomb", 2)):
        spec = copy.deepcopy(_drawn(theme, seed))
        with pytest.MonkeyPatch.context() as patch:
            patch.setattr(MeshBuilder, "_add_passage_frames", lambda *a, **k: None)
            assign_texel_densities(spec)
            zone = _zone(build_mesh(spec))
        for cor, frames in _framed(spec):
            if not cor.rough > 0:
                continue
            for f in frames:
                asked += 1
                _assert_passage_keeps_back(zone, f, cor.id)
    assert asked


def _zone(mesh):
    """``mesh`` as ``analyzer.still`` casts rays at it."""
    at = np.array([(v.x, v.y, v.z) for v in mesh.vertices])
    faces = np.array([(p.v1, p.v2, p.v3) for p in mesh.polygons])
    material = np.array([p.material for p in mesh.polygons])
    corners = at[faces]
    area = np.linalg.norm(np.cross(corners[:, 1] - corners[:, 0],
                                   corners[:, 2] - corners[:, 0]), axis=1)
    zone = still.Zone(corners, np.zeros_like(corners), np.zeros(corners.shape[:2] + (2,)), material,
                      (), tuple(m.name for m in mesh.materials))
    return zone.keep(area > 1e-6)


def _assert_passage_keeps_back(zone, f, where):
    reach = 25 + f.height + f.half
    centre = np.array([f.x, f.y, f.z])
    near = zone.keep(((zone.corners.min(axis=1) < centre + reach)
                      & (zone.corners.max(axis=1) > centre - reach)).all(axis=1))
    near = near.keep(~near.liquid)
    ahead = np.array([1.0, 0, 0]) if f.along_x else np.array([0, 1.0, 0])
    aside, up = np.array([-ahead[1], ahead[0], 0.0]), np.array([0, 0, 1.0])
    for along in (-f.reach, 0.0, f.reach):
        for height in (0.5, 6.0, 11.0):
            for side in (-1, 1):
                wall, _ = still.cast(near, centre + ahead * along + up * height * f.scale,
                                     aside * side)
                assert f.half - f.wall_in - 0.06 <= wall <= f.half + 0.06, (where, f, wall)
        for across in (-0.6, 0.0, 0.6):
            eye = centre + ahead * along + aside * across * f.half + up * 3.0 * f.scale
            roof, _ = still.cast(near, eye, up)
            top = f.height - 3.0 * f.scale
            assert top - f.roof_in - 0.06 <= roof <= top + 0.06, (where, f, roof)


# ---------------------------------------------------------------------------
# The saved spec, a resize and the map
# ---------------------------------------------------------------------------

def test_a_spec_saved_without_frames_gets_none_when_dressed_again():
    old = copy.deepcopy(_drawn("fortress", 2))
    for cor in old.corridors:
        cor.frames = ""
    redress(old)
    assert not any(cor.frames for cor in old.corridors)


def test_a_new_spec_dressed_again_keeps_its_frames():
    spec = copy.deepcopy(_drawn("fortress", 2))
    had = [c.frames for c in spec.corridors]
    redress(spec)
    assert [c.frames for c in spec.corridors] == had


def test_after_a_room_is_widened_the_frames_follow():
    spec = _drawn("fortress", 2)
    doc = json.loads(json.dumps(spec.to_dict()))
    moved = 0
    for cor, frames in _framed(spec):
        result = resize_room(doc, cor.from_room, "widen_room", 0.2)
        if not result.applied:
            continue
        new = ZoneSpec.from_dict(copy.deepcopy(result.doc))
        for other in new.corridors:
            before = next(c for c in spec.corridors if c.id == other.id)
            if passage_frames(new, other) != passage_frames(spec, before):
                assert other.id in result.affected["corridors"]
                moved += 1
        if moved:
            break
    assert moved


@pytest.mark.parametrize("theme, seed", [("fortress", 2), ("mine_delve", 3)])
def test_the_map_draws_the_same_lines(theme, seed):
    def lines(framed):
        spec = copy.deepcopy(_drawn(theme, seed))
        with pytest.MonkeyPatch.context() as patch:
            if not framed:
                patch.setattr(MeshBuilder, "_add_passage_frames", lambda *a, **k: None)
            assign_texel_densities(spec)
            ter = TerFile.from_bytes(build_mesh(spec).to_ter("c").to_bytes())
        outline = extract_outline(ter, spec.safe_point, spec=spec)
        return sorted((line.kind, tuple(tuple(np.round(p, 2)) for p in line.points))
                      for line in outline.polylines)

    assert lines(True) == lines(False)


# ---------------------------------------------------------------------------
# Whole zones
# ---------------------------------------------------------------------------

def _build(theme, seed, framed, folder):
    """What one build of a zone, with its frames or without, holds."""
    spec = _plan(theme, seed)
    spec.decor = "normal"
    if not framed:
        for cor in spec.corridors:
            cor.frames = ""
    result = ZoneBuilder(spec).build(output_dir=str(folder), write_glb=False)
    holes = closed_report(result.scene, spec, result.shell) if framed else None
    walk = judge_walk(result, spec) if framed else None
    return {
        "walk": None if walk is None else bool(walk.passed),
        "gaps": None if holes is None else len(holes.gaps),
        "see_out": None if holes is None else len(holes.see_out),
        "props": [tuple(p.position) for p in result.scene.instances],
        "lamps": len(result.scene.lights),
    }


@pytest.mark.slow
@pytest.mark.parametrize("theme, seed", ZONES)
def test_a_built_zone_walks_and_is_closed(theme, seed, shared_results, tmp_path):
    """The walk passes, nothing is open and nothing is seen out of; no Prop stands within 2 u of
    a jamb and there are as many lamps as without frames."""
    made, bare = shared_results.get_many(
        [("passage_frames", theme, seed, True), ("passage_frames", theme, seed, False)],
        lambda key: _build(key[1], key[2], key[3], tmp_path / f"{key[3]}"))
    assert made["walk"] and made["gaps"] == 0 and made["see_out"] == 0
    assert made["lamps"] == bare["lamps"]
    spec = _drawn(theme, seed)
    for _cor, frames in _framed(spec):
        for f in frames:
            along, aside, up = _local(f, made["props"]).T
            off_along = np.maximum(np.abs(along) - f.reach, 0.0)
            off_aside = np.maximum(np.maximum(f.half - f.jamb - np.abs(aside),
                                              np.abs(aside) - f.half), 0.0)
            near = ((np.hypot(off_along, off_aside) < 2.0) & (up > -1.0) & (up < f.height))
            assert not near.any(), (theme, f, np.array(made["props"])[near])
