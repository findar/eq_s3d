"""A passage dug in natural rock is dark inside (S-502-Req-2): its walls and roof wear their rock's
own picture with less light, under a name of its own (``inside_<the rock>``), so the opening shows
against the wall it is cut in."""

import types

import numpy as np
import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators.builder import ZoneBuilder, assign_texel_densities, hidden_base, surface_of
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
