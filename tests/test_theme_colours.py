"""A theme's floor, walls and roof belong together (S-500-Req-4), as a build draws them, and
each floor the owner picked is drawn in the colour it was picked in.

Hue here is how far apart two mean colours are in Lab's a and b; lightness is Lab's L.
"""

from contextlib import nullcontext
from functools import lru_cache

import numpy as np
import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from ai.themes import themes
from generators import resize
from generators.textures.base import TextureSpec
from generators.textures.factory import (CUT_BLOCKS, dds_rgb, generate_with_mode, pack_found,
                                         pack_source, texture_packs)
from generators.textures.procedural import recipe_rgb
from generators.textures.recipes import plain_rock, resolve
from generators.transitions import DOORWAY_CUT, doorway_material, load_doorways

THEMES = sorted(theme.name for theme in themes())
#: The themes whose plans take 10 s and more to draw.
SLOW = ("cave", "mine_delve")
SEEDS = (1, 2, 3)        # a rarer wall shows in few rooms
ROOMS = 16

#: How far apart a room's floor or roof and its wall may be.
HUE_LIMIT, LIGHTNESS_LIMIT = 12.0, 41.0
#: A colour weaker than this is grey: it has no hue to hold.
GREY = 5.0
#: The themes let off the hue rule: the wizard's lair is the furthest apart in numbers, but two
#: judges who saw it beside real dungeons never marked it and scored it as they did the real ones
#: (S-500 decision 4).
ANY_HUE = ("wizard_lair",)
#: The roof over the sunken ruin's laid rooms is 14 to 15 from their wall. Nobody picked a roof,
#: and picking the floors changes none.
ANY_ROOF_HUE = (("water_ceiling", "water_wall"),)

#: The mean colour each picked floor is drawn in (S-500 decision 9).
PICKED = {"temple_floor": (112, 94, 68), "water_floor": (42, 53, 49),
          "lava_floor": (62, 49, 42), "ice_rock_floor": (161, 169, 179),
          # S-496: the mean of the picture the pack lays on a theme's picked floor.
          "mine_delve_floor": (46, 43, 41),
          "warren_floor": (74, 57, 43),
          "war_city_floor": (62, 59, 56),
          "corrupted_sanctum_floor": (50, 46, 45)}
#: A worn part's floor, and the picked floor it takes its colour from.
WORN = {"temple_ruined_floor": "temple_floor", "lava_forge_abandoned_floor": "lava_floor",
        "ice_keep_abandoned_rock_floor": "ice_rock_floor"}


def lab(rgb) -> np.ndarray:
    """An sRGB colour (0 to 255) as CIELAB, D65."""
    c = np.asarray(rgb, float) / 255
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    matrix = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750],
                       [0.0193339, 0.1191920, 0.9503041]])
    x = c @ matrix.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(x > 216 / 24389, np.cbrt(x), (24389 / 27 * x + 16) / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]),
                     200 * (f[..., 1] - f[..., 2])], -1)


def picture(name: str, colour=(128, 128, 128)) -> np.ndarray:
    """The picture a build draws material *name* with."""
    surface = name.rpartition("_")[2]
    data, _ = generate_with_mode(TextureSpec(name=name, base_color=tuple(colour),
                                             surface_class=surface))
    return dds_rgb(data)


def mean_colour(name: str, colour=(128, 128, 128)) -> np.ndarray:
    """The mean colour of the picture a build draws material *name* with."""
    return picture(name, colour).reshape(-1, 3).mean(axis=0)


def light_and_shade(rgb: np.ndarray) -> float:
    """How strong a picture's light and shade are: the spread of its pixels' light, 0 to 255."""
    return float((rgb @ np.array([0.2126, 0.7152, 0.0722])).std())


@lru_cache(maxsize=None)
def plans(theme: str):
    """The plans of *theme* the tests here read, one a seed."""
    return tuple(plan_to_spec(ZonePlan(name="colours", room_count=ROOMS, dungeon_theme=theme),
                              seed=seed) for seed in SEEDS)


@lru_cache(maxsize=None)
def drawn(theme: str):
    """The (floor, wall, roof) names the rooms and passages of *theme*'s plans wear, and each
    material's mean colour in Lab."""
    worn, colours = set(), {}
    for spec in plans(theme):
        for part in [*spec.rooms, *spec.corridors]:
            names = (part.floor_material, part.wall_material, part.ceiling_material)
            worn.add(names)
            for name in names:
                if name not in colours:
                    colours[name] = lab(mean_colour(name, spec.materials[name].color))
    return sorted(worn), colours


def hue_apart(one, other) -> float:
    """How far apart two Lab colours are in a and b; 0 where either is grey."""
    if min(np.hypot(*one[1:]), np.hypot(*other[1:])) < GREY:
        return 0.0
    return float(np.hypot(*(one[1:] - other[1:])))


@pytest.mark.parametrize("theme", [
    pytest.param(theme, marks=pytest.mark.slow) if theme in SLOW else theme for theme in THEMES])
def test_a_themes_floor_and_roof_belong_with_its_walls(theme):
    worn, colours = drawn(theme)
    faults = []
    for floor, wall, roof in worn:
        light = abs(colours[floor][0] - colours[wall][0])
        if light > LIGHTNESS_LIMIT:
            faults.append(f"{floor} on {wall}: {light:.1f} apart in lightness")
        if theme in ANY_HUE:
            continue
        for part in (floor, roof):
            apart = hue_apart(colours[part], colours[wall])
            if apart > HUE_LIMIT and (part, wall) not in ANY_ROOF_HUE:
                faults.append(f"{part} with {wall}: {apart:.1f} apart in hue")
    assert not faults


@pytest.mark.parametrize("name", sorted(PICKED))
def test_a_picked_floor_is_drawn_in_its_colour(name):
    assert np.abs(mean_colour(name) - PICKED[name]).max() <= 2


@pytest.mark.parametrize("name", sorted(WORN))
def test_a_worn_part_takes_its_themes_picked_floor(name):
    assert np.abs(mean_colour(name) - PICKED[WORN[name]]).max() <= 2


@pytest.mark.parametrize("tint, theme", [("lava", "lava_forge"), ("ice", "ice_keep"),
                                         ("water", "sunken_ruin")])
def test_a_tint_and_its_theme_are_drawn_alike(tint, theme):
    """Each surface has a row for the tint and one for the theme: change both or neither."""
    for surface in ("floor", "wall", "ceiling"):
        assert resolve(f"{tint}_{surface}") == resolve(f"{theme}_{surface}"), surface
    assert resolve(f"{tint}_rock_floor") == resolve(f"{theme}_rock_floor")


#: The themes whose frames are cut from the wall they stand in.
CUT_THEMES = sorted(theme for theme, words in load_doorways().items() if DOORWAY_CUT in words)
#: How far a cut frame's mean colour may be from its wall's (Lab).
FRAME_LIMIT = 3.0


@pytest.mark.parametrize("painted", [True, False], ids=["painted pack", "no pack"])
@pytest.mark.parametrize("theme", CUT_THEMES)
def test_a_cut_frame_is_the_colour_of_its_wall(theme, painted):
    """Every wall a frame of the theme can stand in (S-500-Req-4)."""
    faults, seen = [], set()
    with nullcontext() if painted else texture_packs(()):
        for spec in plans(theme):
            for part in [*spec.rooms, *spec.corridors]:
                wall = plain_rock(part.wall_material)    # a frame is of the light rock
                if wall in seen:
                    continue
                seen.add(wall)
                frame = doorway_material(spec, [], wall)
                assert frame == f"doorway_{wall}"
                assert (pack_source(frame) is not None) == painted
                apart = np.linalg.norm(
                    lab(mean_colour(frame, spec.materials[frame].color))
                    - lab(mean_colour(wall, spec.materials[wall].color)))
                if apart > FRAME_LIMIT:
                    faults.append(f"{frame}: {apart:.1f} from its wall")
                blocks = (pack_found(CUT_BLOCKS).picture.pixels[..., :3] if painted
                          else recipe_rgb(frame, spec.materials[frame].color))
                strength = light_and_shade(picture(frame, spec.materials[frame].color))
                if strength > light_and_shade(blocks) + 1:
                    faults.append(f"{frame}: light and shade {strength:.1f}, its blocks' "
                                  f"{light_and_shade(blocks):.1f}")
    assert seen and not faults


def test_dressing_an_iced_mine_again_renames_nothing():
    """A dug passage floored with rock under ice stays as it is when the zone is dressed again
    (every edit that adds, joins, drops or resizes a room does)."""
    plan = ZonePlan(name="colours", room_count=12, dungeon_theme="mine_delve",
                    elemental_tint="ice")
    spec = plan_to_spec(plan, seed=1)

    def names():
        return [(part.id, part.floor_material, part.wall_material, part.ceiling_material)
                for part in [*spec.rooms, *spec.corridors]]

    before = names()
    assert any(floor == "ice_rock_floor" for _, floor, _, _ in before)
    resize.redress(spec)
    assert names() == before
