"""Room walls task 10 (Requirement 9.1): a style's look reaches the materials. Rock styles
get rock in place of masonry, a theme's character is kept where it has one, and the
classic Look_Stats bands still hold.
"""

import pytest
from hypothesis import given, settings, strategies as st

from tests.pbt_helpers import scaled

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from ai.themes import themes
from generators import wall_styles
from generators.semantics import (FLOOD_MATERIAL, LAVA_MATERIAL, SLIME_MATERIAL, _THEME_PALETTES,
                                  lava_pools)
from generators.textures.conformance import grade, look_stats, out_of_band
from generators.textures.painters import paint
from generators.textures.recipes import NATURAL, load_recipes, resolve
from generators.transitions import DUG_LOOK
from generators.wall_styles import MASONRY


PALETTE_COLOURS = sorted({colour for palette in _THEME_PALETTES.values() for colour, _desc in palette.values()})


def _spec(theme="", walls="", race="", seed=4):
    return plan_to_spec(ZonePlan(name="w10", zone_type="dungeon", room_count=10, layout="graph", walls=walls,
                                 dungeon_theme=theme, dungeon_race=race).validate(), seed=seed)


def _families(spec, surface):
    holders = spec.rooms + spec.corridors
    return {resolve(getattr(h, f"{surface}_material")).family for h in holders}


def test_rough_is_rock_on_every_surface():
    spec = _spec(walls="rough")
    for surface in ("wall", "floor", "ceiling"):
        assert _families(spec, surface) == {"cave_rock"}, surface


def test_hewn_keeps_its_laid_floor():
    spec = _spec(walls="hewn")
    assert _families(spec, "wall") == {"cave_rock"}
    assert _families(spec, "floor") <= set(MASONRY)


def test_built_is_untouched_masonry():
    spec = _spec(walls="built")
    assert _families(spec, "wall") <= set(MASONRY)
    assert not any("_rock_" in name for name in spec.materials)


def test_a_themes_character_stays():
    """An ice keep's walls stay ice under Rough, a warren's scooped clay stays earth (S-496);
    a lava forge's basalt stays basalt."""
    assert _families(_spec("warren", "rough"), "wall") == {"earth"}
    assert _families(_spec("ice_keep", "rough"), "wall") == {"ice"}
    spec = _spec("lava_forge", "rough")
    assert _families(spec, "wall") == {"cave_rock"}
    assert not any("_rock_" in r.wall_material for r in spec.rooms), "its basalt, not generic rock"


def test_a_themes_colour_carries_over():
    plain, rough = _spec("temple", "built"), _spec("temple", "rough")
    colour = plain.materials[plain.rooms[0].wall_material].color
    assert rough.materials[rough.rooms[0].wall_material].color == colour


def test_names_stay_readable_and_nothing_unused_is_packed():
    spec = _spec("temple", "rough", race="gnoll")
    used = {getattr(h, f"{s}_material") for h in spec.rooms + spec.corridors for s in ("floor", "wall", "ceiling")}
    # A pool's liquid is used too (step 328: a temple's shrines take water pools).
    used |= {LAVA_MATERIAL if p.kind == "lava" else SLIME_MATERIAL if p.form == "slime" else FLOOD_MATERIAL
             for p in lava_pools(spec)}
    # A finished room's doorway surround is used too (S-453).
    used |= {r.door_surround for r in spec.rooms if getattr(r, "door_surround", "")}
    # So are the frames along a long passage (step 497).
    used |= {c.frames for c in spec.corridors if c.frames}
    assert set(spec.materials) == used
    assert "gnoll_temple_rock_wall" in used
    for name, material in spec.materials.items():
        assert material.texture == f"{name}.dds"


def test_rock_recipes_are_found_by_theme():
    for surface in ("wall", "floor", "ceiling"):
        recipe = resolve(f"dungeon_rock_{surface}")
        assert (recipe.family, recipe.source) == ("cave_rock", "theme")
    assert resolve("gnoll_temple_rock_floor").params["scale"] == 6


@settings(max_examples=scaled(20), deadline=None)
@given(surface=st.sampled_from(["wall", "floor", "ceiling"]), seed=st.integers(0, 2 ** 31 - 1),
       colour=st.sampled_from(PALETTE_COLOURS))
def test_rock_lies_in_the_classic_band(surface, seed, colour):
    """Over the colours materials really have (a neutral grey can't take on saturation)."""
    recipe = resolve(f"dungeon_rock_{surface}")
    stats = look_stats(grade(paint(recipe.family, recipe.params, colour, seed), "dungeon", recipe.family))
    assert list(out_of_band(stats, "dungeon", recipe.family)) == [], stats


def test_recipe_file_still_parses():
    assert "cave_rock" in load_recipes().families


@pytest.mark.parametrize("theme, walls", [("temple", "rough"), ("mine_delve", "hewn")])
def test_a_rock_style_gets_rock_walls_on_any_theme(theme, walls):
    assert _families(_spec(theme, walls), "wall") == {"cave_rock"}


def test_a_zone_of_mixed_styles_has_rock_and_stone_side_by_side():
    assert _families(_spec("temple"), "wall") >= {"cave_rock", "dressed_stone"} or \
        _families(_spec("temple", seed=5), "wall") >= {"cave_rock", "dressed_stone"}


# --- S-493: a natural wall brings its own roof ---------------------------------------------

#: Every theme, and a plan that names none.
ZONE_THEMES = [""] + sorted(t.name for t in themes())
SEEDS = range(1, 6)
_SURFACES = ("wall", "floor", "ceiling")


def _materials_of(holder):
    return {s: getattr(holder, f"{s}_material") for s in _SURFACES}


def _draw(theme, seed, race=""):
    """One plan, planned and not built, as plain data: every room, corridor and transition with
    the materials it ends with, those the style's look left it with (before the roof rule),
    and its style's floor and wall looks."""
    seen = {}
    apply_look, race_roof = wall_styles._apply_look, wall_styles._race_roof
    race_roofed = set()

    def roof_spy(race, roof_seed, room_id):
        drawn_roof = race_roof(race, roof_seed, room_id)
        if drawn_roof[0] is not None or drawn_roof[1] > 0:
            race_roofed.add(room_id)
        return drawn_roof

    def spy(holders, spec):
        apply_look(holders, spec)
        seen["holders"] = [(h, style, _materials_of(h)) for h, style in holders]

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(wall_styles, "_apply_look", spy)
        patch.setattr(wall_styles, "_race_roof", roof_spy)
        spec = _spec(theme, race=race, seed=seed)
    holders = [{"now": _materials_of(h), "before": before, "floor_look": style.look["floor"],
                "wall_look": style.look["wall"]}
               for h, style, before in seen["holders"]]
    named = {getattr(h, key, "") or "" for h, _, _ in seen["holders"]
             for key in ("wall_base", "wall_trim", "wall_cap", "door_surround", "material")}
    rooms = [{"id": r.id, "floor": resolve(r.floor_material).family, "roof": resolve(r.ceiling_material).family,
              "rises": bool(r.outline and any(r.outline.lift)), "falls": bool(r.outline and any(r.outline.drop)),
              "race_roof": r.id in race_roofed} for r in spec.rooms]
    return {"holders": holders, "named": named, "rooms": rooms,
            "materials": {n: (tuple(m.color), m.shader) for n, m in spec.materials.items()}}


@pytest.fixture
def drawn(shared_results):
    """The five plans of a theme (S-493), drawn once a session."""
    def of(theme):
        return shared_results.get(("s493-walls", theme), lambda key: [_draw(theme, seed) for seed in SEEDS])
    return of


#: The themes whose own floor is too fine to lie under raw rock or ice (S-500-Req-11).
ROCK_GROUND = ("ice_keep", "tomb", "wizard_lair")


def test_the_themes_with_a_floor_too_fine_for_rock():
    assert tuple(sorted(t.name for t in themes() if t.rock_ground)) == ROCK_GROUND


@pytest.mark.parametrize("theme", ZONE_THEMES)
def test_a_natural_wall_brings_its_own_roof(drawn, theme):
    natural = 0
    for seed, plan in zip(SEEDS, drawn(theme)):
        materials = plan["materials"]
        for h in plan["holders"]:
            now, at = h["now"], (theme, seed, h["now"])
            wall = resolve(now["wall"])
            if h["floor_look"] in ("rock", DUG_LOOK):
                assert resolve(now["floor"]).family != "polished", at
            if wall.family not in NATURAL:
                assert now == h["before"], at
                continue
            natural += 1
            assert now["ceiling"] == now["wall"][: -len("wall")] + "ceiling", at
            assert resolve(now["ceiling"]).family == wall.family, at
            assert materials[now["ceiling"]] == materials[now["wall"]], at
            floor = resolve(now["floor"]).family
            if theme in ROCK_GROUND and h["wall_look"] in ("rock", DUG_LOOK):
                assert floor in NATURAL, at        # raw ground under raw rock or ice (S-500)
            elif now["floor"] != h["before"]["floor"]:
                # elsewhere only a polished floor gives way, where the style asks for rock
                assert resolve(h["before"]["floor"]).family == "polished", at
                assert h["floor_look"] in ("rock", DUG_LOOK), at
        used = {m for h in plan["holders"] for m in h["now"].values()} | plan["named"]
        dropped = {m for h in plan["holders"] for m in h["before"].values()} - used
        assert not dropped & set(materials), (theme, seed)
        assert used - {""} <= set(materials), (theme, seed)
    # the war city is iron plate all through (S-496): no wall of it is natural
    assert bool(natural) == (theme != "war_city"), (theme, natural)


# --- S-493-Req-4: laid stone lies flat -----------------------------------------------------

def _check_flat(theme, seed, plan):
    for r in plan["rooms"]:
        at = (theme, seed, r)
        assert not (r["rises"] and r["floor"] not in NATURAL), at
        assert not (r["falls"] and r["roof"] not in NATURAL and not r["race_roof"]), at


@pytest.mark.parametrize("theme", ZONE_THEMES)
def test_laid_stone_lies_flat(drawn, theme):
    for seed, plan in zip(SEEDS, drawn(theme)):
        _check_flat(theme, seed, plan)


def test_natural_floors_and_roofs_still_rise_and_fall(drawn):
    rooms = [r for theme in ("cave", "temple") for plan in drawn(theme) for r in plan["rooms"]]
    assert any(r["rises"] for r in rooms)
    assert any(r["falls"] and r["roof"] in NATURAL for r in rooms)


def test_a_races_own_laid_roof_keeps_its_fall():
    """An ogre hall's dome is a shape built on purpose, so it falls over laid stone."""
    plan = _draw("temple", 1, race="ogre")
    _check_flat("temple", 1, plan)
    assert any(r["falls"] and r["race_roof"] and r["roof"] not in NATURAL for r in plan["rooms"])
