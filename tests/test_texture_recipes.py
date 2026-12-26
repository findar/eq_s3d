"""Texture recipes (interesting textures spec task 3, Req 3, property Y3).

Every dungeon and city Material_Name a build can produce resolves to a
family; names with no entry fall back by Surface and say so; themes with
different palettes get different recipes; a bad file fails naming the field.
The names come from the code that makes them, not a list written here.
"""

import copy
import json

import pytest

from ai import themes as theme_files
from generators import semantics
from generators.textures.recipes import (
    RECIPES_PATH, RecipeError, load_recipes, parse_recipes, parse_with_themes, resolve)
from packs.sheets import VARIANTS

SURFACES = ("floor", "wall", "ceiling")
THEMED_SURFACES = ("floor", "wall")   # semantics._apply_materials themes these
THEME_KEYS = sorted(set(semantics._THEME_PALETTES) | set(semantics._TINT_PALETTES))


def buildable_names():
    """{Material_Name: (zone_type, key or None, surface)} for every dungeon
    and city material the layout and semantics code can register."""
    names = {}
    for zone_type in ("dungeon", "city"):
        for race in [""] + sorted(semantics.RACE_HEIGHT):
            shared = semantics.texture_set(zone_type, race)
            for s in SURFACES:
                names[semantics.material_name(shared, s)] = (zone_type, None, s)
            for key in THEME_KEYS:
                tex_set = semantics.texture_set(zone_type, race, key)
                for s in THEMED_SURFACES:
                    names[semantics.material_name(tex_set, s)] = (zone_type, key, s)
    return names


def _palette(key, surface):
    pal = semantics._TINT_PALETTES.get(key) or semantics._THEME_PALETTES.get(key)
    return pal[surface][0] if pal and surface in pal else None


def test_y3_every_buildable_name_resolves():
    book = load_recipes()
    names = buildable_names()
    assert len(names) > 200   # 253 today: 10 races x (3 shared + 10 keys x 2) + city
    for name, (_, _, surface) in names.items():
        r = book.resolve(name)
        assert r is not None, name
        assert r.family in book.families
        assert r.source in ("set", "theme", "fallback")
        assert set(book.families[r.family]) <= set(r.params)


def test_every_theme_and_the_shared_sets_have_entries():
    """No buildable name needs the fallback today; the fallback is for names a
    future archetype adds before its recipe."""
    fallbacks = [n for n in buildable_names() if resolve(n).source == "fallback"]
    assert fallbacks == []


def test_unknown_names_fall_back_by_surface_and_say_so():
    book = load_recipes()
    for surface, family in book.fallback.items():
        r = book.resolve(f"orc_newtheme_{surface}")
        assert (r.family, r.source) == (family, "fallback")


@pytest.mark.parametrize("name", ["wild_plains", "liquid_water", "veg_conifer_leaf",
                                  "floor", "gnoll_temple_roof"])
def test_non_room_graph_names_resolve_to_none(name):
    assert resolve(name) is None


def test_most_specific_entry_wins():
    assert resolve("city_ceiling").source == "set"
    r = resolve("gnoll_wizard_lair_wall")
    assert (r.family, r.source) == ("brick", "theme")
    assert resolve("temple_wall") == resolve("ogre_temple_wall")


def test_themes_with_different_palettes_get_different_recipes():
    """Req 3.2: the same Surface under two themes (or the shared set) whose
    palette colours differ resolves to a different family or parameters."""
    for surface in THEMED_SURFACES:
        recipes = {}
        for key in THEME_KEYS:
            recipes[key] = (_palette(key, surface), resolve(f"{key}_{surface}"))
        recipes["dungeon"] = (None, resolve(f"dungeon_{surface}"))
        keys = sorted(recipes)
        for i, a in enumerate(keys):
            for b in keys[i + 1:]:
                (pa, ra), (pb, rb) = recipes[a], recipes[b]
                if pa != pb:
                    assert (ra.family, ra.params) != (rb.family, rb.params), (surface, a, b)


def _doc():
    return json.loads(RECIPES_PATH.read_text(encoding="utf-8"))


@pytest.mark.parametrize("mutate, needle", [
    (lambda d: d.pop("families"), "families"),
    (lambda d: d["materials"][0].update(family="marble"), "materials[0].family"),
    (lambda d: d["materials"][1].update(surface="roof"), "materials[1].surface"),
    (lambda d: d["materials"][2].pop("theme"), "materials[2]"),
    (lambda d: d["materials"][0]["params"].update(sparkle=1), "materials[0].params"),
    (lambda d: d["materials"][0]["params"].update(mean=[1, 2]), "materials[0].params.mean"),
    (lambda d: d["materials"][0]["params"].update(mean=[1, 2, 256]), "materials[0].params.mean"),
    (lambda d: d["materials"][0]["params"].update(mean=[1.5, 2, 3]), "materials[0].params.mean"),
    (lambda d: d["fallback"].pop("ceiling"), "fallback.ceiling"),
])
def test_malformed_recipes_name_the_field(mutate, needle):
    doc = copy.deepcopy(_doc())
    mutate(doc)
    with pytest.raises(RecipeError, match=__import__("re").escape(needle)):
        parse_recipes(doc)


@pytest.mark.parametrize("row, needle", [
    ('family = "marble"', "surfaces[1].family"),
    ('family = "cave_rock"\nparams = { sparkle = 1 }', "surfaces[1].params"),
])
def test_a_theme_files_bad_row_names_the_theme(tmp_path, row, needle):
    """A theme file's rows go through the reader's own check (S-477 task 4): a family the
    recipe file doesn't have, or a parameter the family doesn't take, is refused by name."""
    from ai.themes import load_theme
    path = tmp_path / "made_up.toml"
    path.write_text('place = 1000\n\n[[surfaces]]\nsurface = "floor"\nfamily = "flagstone"\n\n'
                    f'[[surfaces]]\nsurface = "wall"\n{row}\n', encoding="utf-8")
    with pytest.raises(RecipeError, match=__import__("re").escape(needle)) as err:
        parse_with_themes(_doc(), [load_theme(path)])
    assert "theme made_up" in str(err.value) and str(path) in str(err.value)


def test_a_theme_files_rows_are_theme_entries(tmp_path):
    """A good theme file's rows resolve as its own, over the document's rows; with a path
    the reader takes that file alone."""
    from ai.themes import load_theme
    path = tmp_path / "made_up.toml"
    path.write_text('place = 1000\n\n[[surfaces]]\nsurface = "wall"\nfamily = "ice"\n', encoding="utf-8")
    book = parse_with_themes(_doc(), [load_theme(path)])
    got = book.resolve("gnoll_made_up_wall")
    assert (got.family, got.source) == ("ice", "theme")
    assert book.resolve("made_up_floor").source == "fallback"
    assert load_recipes(str(RECIPES_PATH)).resolve("fortress_wall").source == "fallback"
    assert load_recipes().resolve("fortress_wall").source == "theme"


def test_a_roof_with_no_entry_takes_its_walls_recipe_where_that_is_natural():
    """S-493: an ice wall's roof is ice and a lava wall's its rock; a set whose wall is laid
    stone resolves as before, and so does a roof with an entry of its own."""
    for name in ("ice_ceiling", "lava_ceiling", "gnoll_ice_ceiling"):
        assert resolve(name) == resolve(name.replace("_ceiling", "_wall")), name
    assert resolve("ice_ceiling").family == "ice"
    r = resolve("orc_newtheme_ceiling")          # its wall falls back to laid stone
    assert (r.family, r.source) == (load_recipes().fallback["ceiling"], "fallback")
    assert resolve("temple_ceiling").family == "vault"


@pytest.mark.parametrize("theme", [t.name for t in theme_files.themes()])
def test_a_worn_part_draws_its_themes_recipe(theme):
    """S-501-Req-6: ``<theme>_abandoned_wall`` and ``_ruined`` are no theme of their own."""
    for word in VARIANTS:
        for surface in SURFACES:
            worn, plain = resolve(f"{theme}_{word}_{surface}"), resolve(f"{theme}_{surface}")
            assert worn == plain, f"{theme}_{word}_{surface}"


def test_every_family_takes_a_mean_colour():
    """A picked colour (S-500) is given the same way whatever draws it."""
    doc = _doc()
    doc["materials"] = [{"set": family, "surface": "floor", "family": family,
                         "params": {"mean": [10, 20, 30]}} for family in doc["families"]]
    book = parse_recipes(doc)
    for family in doc["families"]:
        assert book.resolve(f"{family}_floor").params["mean"] == [10, 20, 30]
