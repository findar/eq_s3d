"""A passage dug in natural rock is dark inside (S-502-Req-2): its walls and roof wear their rock's
own picture with less light, under a name of its own (``inside_<the rock>``), so the opening shows
against the wall it is cut in."""

import copy
import types

import numpy as np
import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators.builder import ZoneBuilder, assign_texel_densities, hidden_base, surface_of
from generators.geometry import (HIDDEN_DEPTH, MeshBuilder, bridge_layout, build_mesh, hidden_door,
                                 hidden_ends)
from generators.textures import factory
from generators.textures.dds import dds_to_rgb
from generators.textures.recipes import INSIDE_PREFIX, NATURAL, plain_rock, resolve
from generators.textures.sheet import (SheetError, inside_shade, load_sheet, parse_sheet,
                                       slot_of)


def _plan(theme, seed, **fields):
    """The spec of a 16-room graph dungeon of *theme*, with *fields* over its controls."""
    controls = dict(zone_type="dungeon", layout="graph", room_count=16, verticality="moderate")
    if theme:
        controls["dungeon_theme"] = theme
    return plan_to_spec(ZonePlan.from_controls({**controls, **fields}, []), seed=seed, warnings=[])


#: A goblin warren broken into an ogre's fortress: frames, breaches, laid and dug passages.
MIXED = dict(districts=True, district_relationship="intrusion",
             district_plan=[dict(purpose="fortress", race="ogre"),
                            dict(purpose="warren", race="goblin")])


def _rock(name):
    """Whether material *name* is raw rock, earth or ice."""
    recipe = resolve(name) if name else None
    return recipe is not None and recipe.family in NATURAL


def _faces(mesh):
    """(corners, unit normals, material names) of every triangle of *mesh*."""
    points = np.array([(v.x, v.y, v.z) for v in mesh.vertices])
    corners = points[np.array([(p.v1, p.v2, p.v3) for p in mesh.polygons])]
    normals = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
    size = np.linalg.norm(normals, axis=1)
    keep = size > 1e-9
    names = np.array([m.name for m in mesh.materials])[[p.material for p in mesh.polygons]]
    return corners[keep], normals[keep] / size[keep][:, None], names[keep]


def _add_dark_copy(spec, rock):
    """Name *rock*'s dark copy in *spec* by hand, after its rock."""
    name = INSIDE_PREFIX + rock
    light = spec.materials[rock]
    spec.add_material(name, f"{name}.dds", color=light.color, description=light.description)
    return name


def test_an_inside_is_drawn_from_its_rock(monkeypatch):
    for rock in ("cave_wall", "cave_ceiling", "warren_rock_wall", "ice_wall", "giant_cave_wall"):
        dark = INSIDE_PREFIX + rock
        assert resolve(dark) == resolve(rock)
        assert plain_rock(dark) == rock == plain_rock(rock)
        assert hidden_base(dark) == rock and hidden_base(rock) is None
        assert surface_of(dark) == surface_of(rock)
        assert slot_of(dark)["kind"] == "inside"
    assert hidden_base("hidden_inside_cave_wall") == "inside_cave_wall"
    assert slot_of("hidden_inside_cave_wall")["kind"] == "surface"
    assert set(load_sheet()["inside"]["shade"]) == set(NATURAL)
    # A pack that paints the rock draws its dark copy too.
    painted = object()
    monkeypatch.setattr(factory, "pack_found",
                        lambda name: painted if name == "cave_wall" else None)
    assert factory.pack_source("inside_cave_wall") is painted


@pytest.mark.parametrize("inside", [
    None, {}, {"shade": {}}, {"shade": {"ice": 0}}, {"shade": {"ice": -0.5}},
    {"shade": {"ice": 1.2}}, {"shade": {"ice": [0.5]}}, {"shade": {"ice": [0.5, 0.6]}},
    {"shade": {"ice": [0.5, 0.6, 0.7, 0.8]}}, {"shade": {"ice": [0.5, 0.6, 0]}},
    {"shade": {"ice": "dark"}}])
def test_the_sheet_refuses_a_wrong_share(inside):
    doc = load_sheet()
    parse_sheet(doc)
    wrong = {key: value for key, value in doc.items() if key != "inside"}
    if inside is not None:
        wrong["inside"] = inside
    with pytest.raises(SheetError, match="inside"):
        parse_sheet(wrong)


@pytest.mark.parametrize("theme, seed, rock, fields", [
    ("cave", 812, "cave_wall", {}),
    ("ice_keep", 831, "ice_wall", {}),
    ("cave", 812, "giant_cave_wall", {"dungeon_race": "giant"})])
def test_an_insides_picture_is_its_rocks_at_the_sheets_shade(theme, seed, rock, fields):
    spec = _plan(theme, seed, room_count=8, **fields)
    dark = _add_dark_copy(spec, rock)
    hidden = f"hidden_{dark}"
    spec.add_material(hidden, f"{hidden}.dds")
    with factory.texture_mode("procedural"):
        assign_texel_densities(spec)
        _files, modes, drawn = ZoneBuilder(spec)._draw_textures(
            "t", types.SimpleNamespace(materials=[]), None)
    want = np.rint(dds_to_rgb(drawn[rock]) * np.asarray(inside_shade(resolve(rock).family)))
    assert np.array_equal(dds_to_rgb(drawn[dark]), want)
    assert not np.array_equal(dds_to_rgb(drawn[dark]), dds_to_rgb(drawn[rock]))
    assert drawn[hidden] == drawn[dark]                # a panel seen from inside is as dark
    assert modes[dark] == modes[hidden] == modes[rock]
    assert spec.materials[dark].texel_density == spec.materials[rock].texel_density


@pytest.mark.parametrize("theme, seed, fields", [
    ("cave", 812, {}), ("lava_forge", 851, {}), ("", 932, MIXED)])
def test_rock_passages_are_dark_inside(theme, seed, fields):
    spec = _plan(theme, seed, **fields)
    dug = 0
    for cor in spec.corridors:
        for part in (cor, cor.transition):
            if part is None or not part.wall_material:
                continue
            rock = _rock(part.wall_material)
            dug += rock
            assert part.wall_material.startswith(INSIDE_PREFIX) == rock, cor.id
            assert part.ceiling_material.startswith(INSIDE_PREFIX) == (
                rock and _rock(part.ceiling_material)), cor.id
            assert not part.floor_material.startswith(INSIDE_PREFIX), cor.id
    assert dug
    for room in spec.rooms:
        surfaces = (room.floor_material, room.wall_material, room.ceiling_material)
        assert not any(str(name).startswith(INSIDE_PREFIX) for name in surfaces), room.id


def test_a_classic_layout_takes_no_dark_name():
    spec = _plan("cave", 812, layout="classic")
    assert not any(name.startswith(INSIDE_PREFIX) for name in spec.materials)


@pytest.mark.parametrize("theme, seed, fields", [("cave", 812, {}), ("", 932, MIXED)])
def test_a_second_dressing_changes_nothing(theme, seed, fields):
    from generators.resize import redress
    spec = _plan(theme, seed, **fields)
    before = copy.deepcopy(spec.to_dict())
    redress(spec)
    assert spec.to_dict() == before
    assert not any(name.startswith(2 * INSIDE_PREFIX) for name in spec.materials)


def test_a_breachs_rock_is_dark_and_its_rim_light(monkeypatch):
    """The broken rock across the passage is the passage's; the rim round the hole, in the
    room's wall, keeps the light rock."""
    spec = _plan("", 932, **MIXED)
    pieces, seen = [], []
    piece, rim = MeshBuilder._add_broken_piece, MeshBuilder._add_breach_rim

    def spy_piece(mesh, *args, **kwargs):
        pieces.append(mesh.materials[args[-1]].name)
        return piece(mesh, *args, **kwargs)

    def spy_rim(mesh, cor, *args, **kwargs):
        across = pieces[-1]                         # laid just before the rim
        rim(mesh, cor, *args, **kwargs)
        seen.append((cor, across, pieces[-1]))

    monkeypatch.setattr(MeshBuilder, "_add_broken_piece", spy_piece)
    monkeypatch.setattr(MeshBuilder, "_add_breach_rim", spy_rim)
    build_mesh(spec)
    assert seen
    for cor, across, round_it in seen:
        assert across == cor.wall_material, cor.id
        assert round_it == plain_rock(across) != across, cor.id


@pytest.mark.parametrize("laid", [False, True], ids=["over rock", "over a laid hall"])
def test_a_bridges_shaft_is_dark_but_over_the_rooms_own_wall(laid):
    """A shaft's end over the crossed room's wall lies in that wall's plane (step 290): dark, it
    drew a straight line across a flat wall at the room's roof. Over a laid hall the whole
    shaft stays the hall's masonry."""
    spec = _plan("lava_forge", 851)
    rooms = {r.id: r for r in spec.rooms}
    bridged = [c for c in spec.corridors if c.bridge and _rock(c.wall_material)]
    assert bridged
    if laid:
        rock = plain_rock(bridged[0].wall_material)
        spec.add_material("fortress_wall", "fortress_wall.dds",
                          color=spec.materials[rock].color)
        for cor in bridged:
            rooms[cor.bridge].wall_material = "fortress_wall"
    corners, normals, names = _faces(build_mesh(spec))
    seen = set()
    for cor in bridged:
        lay, light = bridge_layout(cor, rooms), rooms[cor.bridge].wall_material
        along = 0 if lay.along_x else 1
        lo, hi = lay.cross - lay.hw - lay.margin, lay.cross + lay.hw + lay.margin
        middle = corners.mean(axis=1)
        over = (corners[:, :, 2].min(axis=1) > lay.ceiling - 0.01) & (np.abs(normals[:, 2]) < 0.05)
        across = (middle[:, 1 - along] > lo - 0.01) & (middle[:, 1 - along] < hi + 0.01)
        for s, end, inward in ((lay.s0, lay.ends[0], 1.0), (lay.s1, lay.ends[1], -1.0)):
            flat = ((np.abs(corners[:, :, along] - s).max(axis=1) < 0.01)
                    & (normals[:, along] * inward > 0.99))
            got = set(names[flat & over & across])
            want = light if laid or end == "wall" else cor.wall_material
            assert got == {want}, (cor.id, end, got)
            seen.add(end)
        for side in (lo, hi):
            flat = ((np.abs(corners[:, :, 1 - along] - side).max(axis=1) < 0.01) & over
                    & (middle[:, along] > lay.s0) & (middle[:, along] < lay.s1))
            assert set(names[flat]) == {light if laid else cor.wall_material}, (cor.id, side)
    assert seen == {"wall", "door"}


def test_a_hidden_panel_is_dark_from_inside():
    """A light panel at the end of a dark passage told where the secret door was."""
    spec = _plan("cave", 926, hidden_walls="many")
    hiding = [c for c in spec.corridors if c.hidden is not None and _rock(c.wall_material)]
    assert hiding
    corners, _normals, names = _faces(build_mesh(spec))
    panel = np.char.startswith(names.astype(str), "hidden_")
    for cor in hiding:
        for end in hidden_ends(cor):
            room, side, c0, c1, _floor, _top = hidden_door(cor, spec, end)
            along = 0 if side in "EW" else 1
            plane = room.bounds[1 if side in "EN" else 0][along]
            out = 1.0 if side in "EN" else -1.0
            near = (panel & (corners[:, :, 1 - along].min(axis=1) > c0 - 0.01)
                    & (corners[:, :, 1 - along].max(axis=1) < c1 + 0.01))
            for at, want in ((plane, room.wall_material),
                             (plane + out * HIDDEN_DEPTH, cor.wall_material)):
                got = set(names[near & (np.abs(corners[:, :, along] - at).max(axis=1) < 0.01)])
                assert got == {"hidden_" + want}, (cor.id, end, got)


def test_the_brief_asks_for_no_dark_copy():
    from generators.textures.brief import collect
    spec = _plan("cave", 812)
    assert any(name.startswith(INSIDE_PREFIX) for name in spec.materials)
    assert not any(entry.name.startswith(INSIDE_PREFIX) for entry in collect([spec]))
