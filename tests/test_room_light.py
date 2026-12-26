"""
tests/test_room_light.py
------------------------
A dungeon room's lamp has the hue its kind of room had, half the colour, and is as bright to
the eye as before (S-504-Req-3, S-504-Req-4; ``semantics.soften_lamp``).
"""

from __future__ import annotations

import colorsys

import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators import semantics

#: Every lamp colour a kind of room or an elemental tint gives, each once.
COLOURS = sorted({rt.light for rt in semantics.ROOM_TYPES.values()}
                 | {rgb for _, rgb, _ in semantics._TINTS.values()})

#: A dungeon with no theme lights its rooms torch orange, its climax charged
#: (``LayoutGenerator._room_light_rgb``).
TORCH = (1.0, 0.55, 0.15)
CLIMAX = (1.0, 0.55 * 0.8, 0.15 * 1.3)


def _brightness(rgb) -> float:
    """How bright a colour is to the eye."""
    return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]


def _hue_degrees(rgb) -> float:
    return colorsys.rgb_to_hsv(*rgb)[0] * 360.0


def _saturation(rgb) -> float:
    return colorsys.rgb_to_hsv(*rgb)[1]


@pytest.mark.parametrize("colour", COLOURS)
def test_a_softened_colour_keeps_its_hue_and_brightness_at_half_the_colour(colour):
    soft = semantics.soften_lamp(colour)
    turn = abs(_hue_degrees(soft) - _hue_degrees(colour)) % 360.0
    assert min(turn, 360.0 - turn) < 0.5
    assert _saturation(soft) == pytest.approx(_saturation(colour) / 2.0)
    assert _brightness(soft) == pytest.approx(_brightness(colour), abs=0.001)
    assert max(soft) <= 1.0


def test_an_unlit_colour_stays_unlit():
    assert semantics.soften_lamp((0.0, 0.0, 0.0)) == (0.0, 0.0, 0.0)


def _rooms_and_lamps(theme: str):
    """A planned dungeon of eight rooms and, for each room, its own lamp's colour."""
    spec = plan_to_spec(ZonePlan(room_count=8, dungeon_theme=theme).validate(), seed=3)
    assert spec.zone_type == "dungeon" and spec.dungeon_theme == theme
    pairs = []
    for i, room in enumerate(spec.rooms):
        lamp = next(lt for lt in spec.lights if lt.id.startswith(f"light_{i}_"))
        pairs.append((room, (lamp.r, lamp.g, lamp.b)))
    return pairs


def test_each_room_of_a_themed_dungeon_has_half_the_colour_of_its_kind():
    for room, lamp in _rooms_and_lamps("warren"):
        kind = semantics._room_light(room, semantics.ROOM_TYPES[room.semantic_type])
        assert _saturation(lamp) == pytest.approx(_saturation(kind) / 2.0), room.id
        assert _hue_degrees(lamp) == pytest.approx(_hue_degrees(kind), abs=0.5), room.id


def test_each_room_of_a_dungeon_with_no_theme_has_half_the_colour_too():
    pairs = _rooms_and_lamps("")
    assert any(room.role == "climax" for room, _ in pairs)
    for room, lamp in pairs:
        was = CLIMAX if room.role == "climax" else TORCH
        assert _saturation(lamp) == pytest.approx(_saturation(was) / 2.0), room.id
        assert _hue_degrees(lamp) == pytest.approx(_hue_degrees(was), abs=0.5), room.id
